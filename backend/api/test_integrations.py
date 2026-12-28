import json
from io import BytesIO, StringIO
from unittest.mock import Mock, patch

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError
from django.test import SimpleTestCase, override_settings
from PIL import Image
from rest_framework.test import APITransactionTestCase

from .brevo import BrevoBackend, Rejected, Unconfirmed
from .media import NeonStorage
from .models import User
from .otp import VERIFY
from .otp_mail import message


@override_settings(BREVO_API_KEY="offline", BREVO_SENDER_NAME="AlgoSys AI",
                   BREVO_SENDER_EMAIL="sender@example.invalid", EMAIL_PROVIDER="brevo")
@patch("api.brevo.HTTPSConnection")
class BrevoTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.backend = BrevoBackend()
        self.mail = message("private", "recipient@example.invalid", VERIFY, "fixture")

    def test_accept_once(self, https):
        conn = https.return_value
        response = conn.getresponse.return_value
        response.status = 201
        response.read.return_value = b'{"messageId":"accepted"}'
        self.assertEqual(self.backend.send_messages([self.mail]), 1)
        self.assertEqual(self.mail.provider_message_id, "accepted")
        with self.assertRaises(Unconfirmed):
            self.backend.send_messages([self.mail])
        conn.request.assert_called_once()
        data = json.loads(conn.request.call_args.args[2])
        self.assertNotIn("private", data["htmlContent"])
        self.assertIn("fixture", data["textContent"])
        self.assertIn("fixture", data["htmlContent"])

    def test_rejections(self, https):
        conn = https.return_value
        for status in [401, 403, 429]:
            conn.getresponse.return_value.status = status
            conn.getresponse.return_value.getheader.return_value = "60"
            with self.assertRaises(Rejected):
                self.backend.submit(message("", "test@example.invalid", VERIFY))
        with self.assertRaises(Rejected):
            self.backend.submit(self.mail)
        self.assertEqual(conn.request.call_count, 3)

    def test_timeout(self, https):
        conn = https.return_value
        conn.getresponse.side_effect = TimeoutError("private")
        for _ in range(2):
            with self.assertRaises(Unconfirmed):
                self.backend.submit(self.mail)
        conn.request.assert_called_once()

    def test_command_sender_only(self, https):
        conn = https.return_value
        conn.getresponse.return_value.status = 201
        conn.getresponse.return_value.read.return_value = b'{"messageId":"test"}'
        call_command("test_brevo", stdout=StringIO())
        conn.request.assert_called_once()
        data = json.loads(conn.request.call_args.args[2])
        self.assertEqual(data["to"], [{"email":"sender@example.invalid"}])

@override_settings(MEDIA_STORAGE_PROVIDER="neon", AWS_STORAGE_BUCKET_NAME="algosys-media",
                   STORAGES={"default":{"BACKEND":"api.media.NeonStorage"},
                             "staticfiles":{"BACKEND":"django.contrib.staticfiles.storage.StaticFilesStorage"}})
class PrivateMediaTests(APITransactionTestCase):
    path = "/api/users/me/media/avatar/"

    def setUp(self):
        self.user = User.objects.create(username="owner", email="owner@example.invalid")
        self.client.force_authenticate(self.user)
        self.objects = {}
        self.sdk = Mock()
        def save(**args):
            self.objects[args["Key"]] = args["Body"]
        self.sdk.put_object.side_effect = save
        self.sdk.delete_object.side_effect = lambda **args: self.objects.pop(args["Key"], None)
        self.sdk.generate_presigned_url.side_effect = lambda op, Params, ExpiresIn: Params["Key"]
        self.start_patch = patch.object(NeonStorage, "client", self.sdk)
        self.start_patch.start()
        self.addCleanup(self.start_patch.stop)
        read = patch("api.media.read_url", side_effect=lambda key: (200, self.objects[key]))
        read.start()
        self.addCleanup(read.stop)

    def upload(self):
        image = BytesIO()
        Image.new("RGB", (1200, 1200), "red").save(image, "JPEG", exif=Image.Exif())
        with patch.object(NeonStorage, "exists", return_value=False):
            return self.client.post(self.path, dict(x=0, y=0, width=100, height=100,
                image=SimpleUploadedFile("untrusted.exe", image.getvalue(), "text/plain")))

    def test_replace_remove_and_isolation(self):
        self.assertEqual(self.upload().status_code, 200)
        key = next(iter(self.objects))
        self.assertTrue(key.startswith(f"profile-images/{self.user.pk}/"))
        self.user.refresh_from_db()
        response = self.client.get(self.path)
        self.assertEqual(Image.open(BytesIO(response.content)).size, (512,512))
        self.assertEqual(self.sdk.generate_presigned_url.call_args.kwargs["ExpiresIn"], 60)
        other = User.objects.create(username="other",email="other@example.invalid",avatar=key)
        self.client.force_authenticate(other)
        self.assertEqual(self.client.get(self.path).status_code,404)
        self.client.delete(self.path)
        self.assertIn(key,self.objects)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.upload().status_code,200)
        self.assertNotIn(key,self.objects)
        self.client.delete(self.path)
        self.assertFalse(self.objects)

    def test_failure_preserves_old(self):
        self.assertEqual(self.upload().status_code,200)
        before = dict(self.objects)
        with patch.object(User, "save", side_effect=IntegrityError()):
            self.assertEqual(self.upload().status_code,503)
        self.assertEqual(before,self.objects)
        self.sdk.put_object.side_effect = TimeoutError()
        self.assertEqual(self.upload().status_code,503)
        self.assertEqual(before,self.objects)
        self.user.refresh_from_db()
        self.assertIn(self.user.avatar.name,before)

    def test_refresh_expired_signature(self):
        key = "cover-images/1/" + "a"*32 + ".webp"
        with patch("api.media.read_url", side_effect=[(403,b""),(200,b"fresh")]):
            self.assertEqual(NeonStorage().open(key).read(), b"fresh")
        self.assertEqual(self.sdk.generate_presigned_url.call_count,2)

    def test_cover_orientation_metadata_and_reopen(self):
        path = "/api/users/me/media/cover/"
        frame = dict(x=0, y=0, width=100, height=100)
        photo = BytesIO()
        exif = Image.Exif()
        exif[274] = 6
        exif[315] = "private"
        Image.new("RGB", (500, 2000)).save(photo, "JPEG", exif=exif)
        with patch.object(NeonStorage, "exists", return_value=False):
            response = self.client.post(path, dict(frame, image=SimpleUploadedFile("x.jpg",photo.getvalue())))
        self.assertEqual(response.status_code, 200)
        self.client.force_authenticate(None)
        self.assertIn(self.client.get(path).status_code, (401,403))
        owner = User.objects.get(pk=self.user.pk)
        self.assertTrue(owner.cover.name.startswith(f"cover-images/{owner.pk}/"))
        self.client.force_authenticate(owner)
        output = Image.open(BytesIO(self.client.get(path).content))
        self.assertEqual(output.size, (1600,400))
        self.assertFalse(output.getexif())
        self.assertEqual(output.format, "WEBP")
        self.client.delete(path)
        self.assertFalse(self.objects)
