import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch

from django.core import mail
from django.core.cache import cache
from django.db import connection, connections, IntegrityError, transaction
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient, APITransactionTestCase

from .models import OTPChallenge as C, User
from . import otp


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
                   PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])
class OTPTests(APITransactionTestCase):
    def setUp(self):
        cache.clear()
        self.account=dict(email="student@example.org",name="Ada",password="Snow-Peak-5739")
        self.new="River.875.Study"
        self.email=self.account["email"]

    def call(self,path,**data):
        return self.client.post("/api/auth/"+path+"/",{"email":self.email,**data},format="json")

    def start(self,reset=False):
        result=self.call("forgot-password") if reset else self.call("register",**self.account)
        self.assertEqual(result.status_code,202)
        letter=mail.outbox[-1]
        self.assertIn("Algosys AI",letter.from_email)
        self.assertIn("Ada",letter.body)
        self.assertEqual(letter.alternatives[0].mimetype,"text/html")
        self.assertIn("10 minutes",letter.body)
        self.assertNotIn("http",letter.body)
        code=re.search(r"(?m)^([0-9]{6})$",letter.body)[1]
        self.assertNotIn(code,letter.subject)
        self.assertNotIn("code",result.json())
        self.assertEqual(len(C.objects.get(pk=result.json()["challenge"]).digest),64)
        return dict(challenge=result.json()["challenge"],code=code)

    def active(self):
        return User.objects.create_user(username="ada",email=self.email,first_name="Ada",password=self.account["password"])

    def grant(self,body):
        result=self.call("verify-reset-otp",**body)
        self.assertEqual(result.status_code,200)
        return dict(challenge=body["challenge"],authorization=result.json()["authorization"],password=self.new,confirm=self.new)

    def test_signup(self):
        with patch("api.otp.secrets.randbelow",return_value=42):
            body=self.start()
        self.assertTrue(body["code"].startswith("0000"))
        self.assertFalse(User.objects.get().is_active)
        self.assertEqual(self.call("token",**self.account).json()["challenge"],body["challenge"])
        self.assertEqual(self.call("verify-reset-otp",**body).status_code,400)
        self.assertEqual(self.call("verify-email-otp",**body,email="other@example.org").status_code,400)
        self.assertEqual(self.call("verify-email-otp",**body).status_code,200)
        self.assertEqual(self.call("verify-email-otp",**body).status_code,400)
        tokens=self.call("token",**self.account).json()
        self.client.credentials(HTTP_AUTHORIZATION="Bearer "+tokens["access"])
        self.assertEqual(self.client.patch("/api/users/me/",{"xp":99,"bio":"Hi"},format="json").status_code,400)
        self.assertEqual(self.client.patch("/api/users/me/",{"bio":"Hi"},format="json").json()["xp"],0)
        self.assertEqual(self.client.get("/api/users/me/").json()["bio"],"Hi")
        self.assertEqual(self.call("token/refresh",refresh=tokens["refresh"]).status_code,200)

    def test_existing_user_and_legacy(self):
        u=self.active()
        original=(u.password,u.first_name,u.pending,u.is_active)
        for email in (self.email,"  STUDENT@Example.org  "):
            result=self.call("register",email=email,name="Another",password=self.new)
            self.assertEqual(result.status_code,409)
            self.assertEqual(result.json(),dict(reason="registered",detail=otp.DUPLICATE))
        u.refresh_from_db()
        self.assertEqual((u.password,u.first_name,u.pending,u.is_active),original)
        self.assertFalse(C.objects.exists())
        self.assertFalse(mail.outbox)
        self.assertEqual(self.call("token",**self.account).status_code,200)
        self.email=self.account["email"]="legacy@example.org"
        u.email=self.email
        u.is_active=False
        u.pending=True
        u.save()
        self.assertEqual(self.client.get("/api/auth/verify-email/old/").status_code,302)
        self.assertFalse(User.objects.get().is_active)
        self.assertEqual(self.call("token",**self.account).status_code,202)

    def test_change_and_expiry(self):
        body=self.start()
        User.objects.update(email="changed@example.org")
        self.assertEqual(self.call("verify-email-otp",**body).status_code,400)
        User.objects.update(email=self.email)
        C.objects.update(expires_at=timezone.now())
        self.assertIn("expired",self.call("verify-email-otp",**body).json()["detail"])
        self.assertFalse(User.objects.get().is_active)

    def test_recovery_supersedes_previous_grant(self):
        self.active()
        first=self.grant(self.start(True))
        C.objects.update(last_sent_at=timezone.now()-timedelta(minutes=2))
        second=self.grant(self.start(True))
        self.assertEqual(self.call("reset-password",**first).status_code,403)
        User.objects.update(email="changed@example.org")
        self.assertEqual(self.call("reset-password",**second).status_code,403)

    def test_ip_send_budget_across_addresses(self):
        for i in range(30):
            self.assertEqual(self.call("forgot-password",email=f"unknown{i}@example.org").status_code,202)
        self.assertEqual(self.call("forgot-password").status_code,429)
        self.assertFalse(User.objects.exists())
        self.assertFalse(mail.outbox)

    def test_lock_and_replacement(self):
        body=self.start()
        wrong=str((int(body["code"])+1)%1000000).zfill(6)
        for _ in range(5):
            self.assertEqual(self.call("verify-email-otp",challenge=body["challenge"],code=wrong).status_code,400)
        self.assertEqual(C.objects.get().status,"locked")
        self.assertEqual(self.call("verify-email-otp",**body).status_code,400)
        self.assertEqual(self.call("resend-verification-otp",**body).status_code,429)
        C.objects.update(last_sent_at=timezone.now()-timedelta(minutes=2))
        self.assertEqual(self.call("resend-verification-otp",**body).status_code,202)
        self.assertIn("newer",self.call("verify-email-otp",**body).json()["detail"])
        self.assertEqual(User.objects.count(),1)

    def test_pending_uses_original_credentials(self):
        first=self.start()
        original=User.objects.get().password
        self.assertEqual(self.call("register",**self.account).json()["challenge"],first["challenge"])
        self.assertEqual(len(mail.outbox),1)
        C.objects.update(last_sent_at=timezone.now()-timedelta(minutes=2))
        rejected=self.call("register",email=self.email.upper(),name="Another",password=self.new)
        self.assertEqual(rejected.status_code,409)
        self.assertEqual(rejected.json()["reason"],"pending")
        self.assertEqual(len(mail.outbox),1)
        self.account["name"]="Another"
        second=self.start()
        self.assertEqual(self.call("verify-email-otp",**first).status_code,400)
        self.assertEqual(self.call("verify-email-otp",**second).status_code,200)
        self.assertEqual(User.objects.get().password,original)
        self.assertEqual(User.objects.get().first_name,"Ada")

    def test_unique_normalized_identity_and_legacy_case(self):
        user=self.active()
        User.objects.filter(pk=user.pk).update(email=self.email.upper())
        self.assertEqual(self.call("register",**self.account).status_code,409)
        self.assertEqual(self.call("token",**self.account).status_code,200)
        self.assertFalse(mail.outbox)
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.bulk_create([User(username="collision",email=" "+self.email+" ")])
        self.grant(self.start(True))

    def test_concurrent_signup(self):
        if connection.vendor!="postgresql":
            self.skipTest("Requires PostgreSQL row locks")
        barrier=Barrier(2)
        def signup(email):
            try:
                barrier.wait(timeout=10)
                return APIClient().post("/api/auth/register/",{**self.account,"email":email},format="json")
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            responses=list(pool.map(signup,[self.email,self.email.upper()]))
        self.assertEqual([r.status_code for r in responses],[202,202])
        self.assertEqual(len({r.json()["challenge"] for r in responses}),1)
        self.assertEqual((User.objects.count(),C.objects.count(),len(mail.outbox)),(1,1,1))

    def test_live_code_after_wrong_attempt_and_resend(self):
        body=self.start()
        C.objects.update(last_sent_at=timezone.now()-timedelta(minutes=2))
        receipt=self.call("resend-verification-otp",challenge=body["challenge"]).json()
        self.assertIn("newer",self.call("verify-email-otp",**body).json()["detail"])
        code=re.search(r"(?m)^([0-9]{6})$",mail.outbox[-1].body)[1]
        c=C.objects.get(pk=receipt["challenge"])
        self.assertTrue(code in mail.outbox[-1].alternatives[0].content)
        self.assertTrue(c.digest==otp.proof(c,"otp",code))
        self.assertEqual(self.call("verify-email-otp",challenge=str(c.pk),code=123456).status_code,400)
        wrong=str((int(code)+1)%1000000).zfill(6)
        self.assertEqual(self.call("verify-email-otp",challenge=str(c.pk),code=wrong).status_code,400)
        c.refresh_from_db()
        self.assertEqual((c.status,c.attempts,c.consumed_at),("active",1,None))
        self.assertEqual(self.call("verify-email-otp",challenge=str(c.pk),code=code).status_code,200)

    def test_public_requests(self):
        self.active()
        real=self.call("forgot-password")
        fake=self.call("forgot-password",email="unknown@example.org")
        self.assertEqual(real.status_code,fake.status_code)
        for key in ["detail","resendIn","expiresIn"]:
            self.assertEqual(real.json()[key],fake.json()[key])
        self.assertEqual(len(mail.outbox),1)
        self.assertEqual(User.objects.count(),1)
        for _ in range(4):
            self.assertEqual(self.call("forgot-password").status_code,429)
        C.objects.update(last_sent_at=timezone.now()-timedelta(minutes=2))
        self.assertEqual(self.call("resend-reset-otp",challenge=real.json()["challenge"]).status_code,429)

    def test_recovery(self):
        self.active()
        tokens=self.call("token",**self.account).json()
        self.client.login(username="ada",password=self.account["password"])
        session=self.client.session.session_key
        body=self.start(True)
        self.assertTrue(User.objects.get().check_password(self.account["password"]))
        self.assertEqual(self.call("verify-email-otp",**body).status_code,400)
        self.assertEqual(self.call("reset-password",**body).status_code,400)
        self.assertEqual(self.call("verify-reset-otp",challenge=body["challenge"],code=str((int(body["code"])+1)%1000000).zfill(6)).status_code,400)
        grant=self.grant(body)
        self.assertEqual(self.call("verify-reset-otp",**body).status_code,400)
        for fields in [dict(confirm="different"),dict(password="12345678",confirm="12345678"),dict(authorization="wrong")]:
            self.assertIn(self.call("reset-password",**{**grant,**fields}).status_code,[400,403])
        self.assertEqual(self.call("reset-password",**grant).status_code,200)
        self.assertEqual(self.call("reset-password",**grant).status_code,403)
        self.assertEqual(self.call("token",**self.account).status_code,401)
        self.assertEqual(self.call("token",password=self.new).status_code,200)
        self.assertEqual(self.call("token/refresh",refresh=tokens["refresh"]).status_code,401)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer "+tokens["access"])
        self.assertEqual(self.client.get("/api/users/me/").status_code,401)
        self.client.get("/admin/")
        self.assertNotIn("_auth_user_id",self.client.session)
        self.assertTrue(session)
        letter=mail.outbox[-1]
        self.assertIn("has been changed",letter.subject)
        for secret in [body["code"],grant["authorization"],self.new]:
            self.assertNotIn(secret,letter.body)

    def test_expiry(self):
        self.active()
        body=self.start(True)
        grant=self.grant(body)
        C.objects.update(reset_expires=timezone.now(),last_sent_at=timezone.now()-timedelta(minutes=2))
        self.assertEqual(self.call("reset-password",**grant).status_code,403)
        body=self.start(True)
        C.objects.update(expires_at=timezone.now())
        self.assertEqual(self.call("verify-reset-otp",**body).status_code,400)

    def test_delivery_errors(self):
        self.active()
        with patch("api.otp_mail.message",side_effect=OSError()):
            result=self.call("forgot-password")
        self.assertTrue(self.call("otp-status",challenge=result.json()["challenge"]).json()["deliveryFailed"])
        C.objects.update(last_sent_at=timezone.now()-timedelta(minutes=2))
        grant=self.grant(self.start(True))
        with patch("api.otp_mail.message",side_effect=OSError()):
            self.assertEqual(self.call("reset-password",**grant).status_code,200)
        self.assertTrue(User.objects.get().check_password(self.new))

    def test_parallel_consumption(self):
        if connection.vendor!="postgresql":
            self.skipTest("Requires PostgreSQL row locks")
        def race(path,body):
            barrier=Barrier(2)
            def post(_):
                try:
                    barrier.wait(timeout=10)
                    return APIClient().post("/api/auth/"+path+"/",dict(email=self.email,**body),format="json").status_code
                finally:
                    connections.close_all()
            with ThreadPoolExecutor(max_workers=2) as pool:
                results=list(pool.map(post,range(2)))
            self.assertEqual(results.count(200),1)
            self.assertTrue(all(x in (200,400,403) for x in results))
        race("verify-email-otp",self.start())
        race("reset-password",self.grant(self.start(True)))
