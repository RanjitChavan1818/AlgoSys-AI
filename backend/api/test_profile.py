import tempfile
from datetime import timedelta
from io import BytesIO
from unittest.mock import patch
from PIL import Image
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework.test import APITransactionTestCase
from .models import User, Chapter, Lesson, Activity, LessonProgress

ME="/api/users/me/"
PUBLIC="/api/profiles/student/"

@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ProfileTests(APITransactionTestCase):
    def login_as(self,user):
        if user:
            self.client.credentials(HTTP_AUTHORIZATION="Bearer "+str(AccessToken.for_user(user)))
        else:
            self.client.credentials()

    def setUp(self):
        self.user=User.objects.create(username="student",first_name="Student",email="student@example.org")
        self.other=User.objects.create(username="other",email="other@example.org")
        self.login_as(self.user)
        self.assertEqual(self.client.get(ME).json()["username"],"student")

    def test_privacy(self):
        for f in ("username","password","id","xp","level","verified","is_staff","email","handle","streak","badges"):
            self.assertEqual(self.client.patch(ME,{f:"other"},format="json").status_code,400)
        for bad in [{"skills":["Git"," git "]},{"socials":{"github":"https://github.com.evil.com/x"}},
                    {"socials":{"portfolio":"javascript:alert(1)"}},{"bio":"a"*501}]:
            self.assertEqual(self.client.patch(ME,bad,format="json").status_code,400)
        data=dict(name="New Name",headline="Developer",bio="Hi",college="College",degree="BSc",branch="CS",
                  graduation=2027,phone="123456789",birthday="2000-01-01",roll="ABC",location="Mumbai",
                  skills=["React"],languages=["Java"],socials={"github":"https://github.com/student"})
        self.assertEqual(self.client.patch(ME,data,format="json").status_code,200)
        self.user.refresh_from_db()
        saved=self.client.get(ME).json()
        self.assertEqual({k:saved[k] for k in data},data)
        self.assertEqual(self.client.get(PUBLIC).status_code,404)
        self.client.patch(ME,dict(published=True,sections=["about","skills"]),format="json")
        self.assertEqual(set(self.client.get(PUBLIC).json()),{"username","name","joined","headline","bio","languages","skills"})
        self.login_as(self.other)
        self.client.patch(ME,dict(bio="Other"),format="json")
        self.assertEqual(self.client.get(PUBLIC).json()["bio"],"Hi")
        self.login_as(self.user)
        self.client.patch(ME,dict(published=False,skills=[],socials={},bio="",birthday=None),format="json")
        self.assertEqual(self.client.get(PUBLIC).status_code,404)
        self.assertEqual(self.client.get(ME).json()["skills"],[])

    @patch("api.developer.secrets.randbelow",return_value=123456)
    def test_email(self,_):
        path=ME+"email/"
        self.assertEqual(self.client.post(path,{"email":self.other.email}).status_code,409)
        data={"email":"changed@example.org"}
        data["challenge"]=self.client.post(path,data).json()["challenge"]
        self.assertIn("123456",mail.outbox[-1].body)
        self.assertEqual(self.client.post(path,dict(data,code="111111")).status_code,400)
        self.assertEqual(self.client.get(ME).json()["email"],self.user.email)
        self.login_as(self.other)
        self.assertEqual(self.client.post(path,dict(data,code="123456")).status_code,400)
        self.login_as(self.user)
        self.assertEqual(self.client.post(path,dict(data,code="123456")).status_code,200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email,data["email"])

    def test_images(self):
        with tempfile.TemporaryDirectory() as root,override_settings(MEDIA_ROOT=root):
            self.client.patch(ME,dict(published=True),format="json")
            for kind in ("avatar","cover"):
                path=ME+"media/"+kind+"/"
                public=PUBLIC+"media/"+kind+"/"
                frame=dict(x=0,y=0,width=25 if kind=="avatar" else 100,height=100)
                for raw in [b"bad",b"x"*((5 if kind=="avatar" else 10)*1048576+1)]:
                    self.assertEqual(self.client.post(path,dict(frame,image=SimpleUploadedFile("x.jpg",raw))).status_code,400)
                for fmt in ("JPEG","PNG","WEBP"):
                    image=BytesIO()
                    Image.new("RGB",(800,200),"red").save(image,fmt)
                    r=self.client.post(path,dict(frame,image=SimpleUploadedFile("x.jpg",image.getvalue())))
                    self.assertEqual(r.status_code,200)
                self.assertEqual(self.client.post(path,dict(x=10,y=10,width=frame["width"]/2,height=50,zoom=2)).status_code,200)
                self.assertEqual(self.client.get(public).status_code,404)
                self.client.patch(ME,dict(sections=["images"]),format="json")
                self.login_as(None)
                self.assertIn(self.client.get(path).status_code,[401,403])
                self.assertEqual(Image.open(BytesIO(self.client.get(public+"?original=1").content)).height,100)
                self.login_as(self.user)
                self.user.refresh_from_db()
                self.assertEqual(Image.open(BytesIO(self.client.get(path+"?original=1").content)).height,200)
                self.client.delete(path)
                self.assertEqual(self.client.get(public).status_code,404)
                self.client.patch(ME,dict(sections=[]),format="json")

    def test_statistics(self):
        ch=Chapter.objects.create(module="arrays",slug="sample",position=300)
        l=Lesson.objects.create(chapter=ch,position=1,minutes=1,slug="sample",content={},questions=[],
                                problems=[dict(id="item",difficulty="Easy"),dict(id="item2",difficulty="Hard")])
        LessonProgress.objects.create(lesson=l,user=self.user,completed=True,solved=["item"])
        def report():
            return self.client.get(ME+"summary/").json()
        self.assertIsNone(report()["stats"]["accuracy"])
        for n in range(7):
            a=Activity.objects.create(user=self.user,kind="course_quiz",key=str(l.pk),data={"score":100})
            Activity.objects.filter(pk=a.pk).update(created=timezone.now()-timedelta(days=n))
        for key in ("item","item","item2"):
            Activity.objects.create(user=self.user,kind="course_code",key=key,data=dict(lesson=l.pk,accepted=True,simulated=key=="item2"))
        r=report()
        self.assertEqual(r,report())
        self.assertEqual(r["stats"]["solved"],dict(total=1,easy=1,medium=0,hard=0))
        self.assertEqual(r["stats"]["accuracy"],100)
        self.assertEqual(r["stats"]["streak"],7)
        self.assertEqual(r["activity"]["days"][r["activity"]["today"]]["Coding"],1)
        self.assertTrue({"First Step","Consistent Learner","Quiz Master"}<={b["name"] for b in r["badges"] if b["earned"]})
