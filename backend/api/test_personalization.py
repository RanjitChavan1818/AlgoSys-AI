import json
import uuid
from unittest.mock import patch
from django.core.cache import cache
from django.utils import timezone
from rest_framework.test import APITransactionTestCase, APIRequestFactory, force_authenticate
from .models import User, Chapter, Lesson, LessonProgress, AIConversation, AIUserMemory, AIMessage
from .views import overview
from .mentor_intent import classify
from .mentor_summary import advance


class AccountTurns(APITransactionTestCase):
    def setUp(self):
        cache.clear()
        self.user=User.objects.create(username="learner",email="one@example.org",first_name="Test Learner",college="Uni",year="SY")
        self.other=User.objects.create(username="two",email="two@example.org",first_name="Other")
        self.client.force_authenticate(self.user)
        self.chat=AIConversation.objects.create(user=self.user)
        self.url=f"/api/ai/conversations/{self.chat.pk}/send/"
        self.chapter=Chapter.objects.create(module="arrays",slug="intro",position=1,title="Array basics")
        self.lesson=Lesson.objects.create(chapter=self.chapter,slug="first",title="First",position=1,
            minutes=1,content={},questions=[],problems=[dict(id=str(i),title=f"Task {i}",difficulty="Easy") for i in range(4)])

    def ask(self,q):
        result=self.client.post(self.url,dict(message=q,requestId=str(uuid.uuid4())),format="json")
        self.assertEqual(result.status_code,200)
        events=[json.loads(x) for x in result.streaming_content]
        self.assertTrue(events[-1].get("done"),events)
        return "".join(x.get("delta","") for x in events)

    def test_routes(self):
        for field,questions in {
            "name":["Maze nav kay aahe","Maza naav kay ahe","माझं नाव काय आहे?","Who am I?","Do you know me?","मेरा नाम क्या है"],
            "modules":["Mi kiti modules kele","Me kiti module complete kele aahe","How many modules have I completed?","मी किती मॉड्यूल पूर्ण केले?"],
            "topics":["Kiti topics zale maze?"],
            "lessons":["Majhe kiti lessons zale"],
            "problems":["Mi kiti problems solve kele","Abhi tak kitne questions solve kiye","How many coding problems have I solved?"],
            "overall":["Maza progress dakhav","What have I completed so far"],
            "current":["Which module am I currently learning?"],
            "next":["Ata me kay shiku?","Ata pudhe kay karu?","What should I learn next?"],
        }.items():
            for q in questions:
                with self.subTest(q=q):
                    self.assertEqual(classify(AIMessage(conversation=self.chat,content=q)).field,field)

    @patch("api.mentor.stream",return_value=["Hello!"])
    def test_privacy(self,stream):
        for enabled in (False,True):
            self.user.ai_memory_enabled=enabled
            self.user.save()
            self.assertIn("Test Learner",self.ask("Maze nav kay aahe?"))
            self.assertIn("0/1",self.ask("Me kiti modules complete kele aahe?"))
        self.assertIn("Uni",self.ask("Which college am I studying in?"))
        self.assertIn("SY",self.ask("What is my class?"))
        self.assertIn("unavailable",self.ask("What is my stream?"))
        self.assertFalse(AIUserMemory.objects.exists())
        self.assertIsNone(advance(self.chat,self.chat.messages.last().pk))
        stream.assert_not_called()
        self.ask("Hello")
        self.assertEqual(stream.call_args.args[0],[("user","Hello")])
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post(self.url,{},format="json").status_code,404)

    def test_dashboard_parity(self):
        self.assertIn("0/1",self.ask("How many modules have I completed?"))
        self.assertIn("0/1",self.ask("Konte konte?"))
        LessonProgress.objects.create(user=self.user,lesson=self.lesson,visited=timezone.now(),completed=True,solved=["0"])
        for key,accepted in [("0",True),("1",False),("1",False)]:
            self.user.activity_set.create(kind="course_code",key=key,data=dict(accepted=accepted,lesson=self.lesson.pk))
        self.user.activity_set.create(kind="course_code",key="2",data=dict(accepted=True,lesson=self.lesson.pk,simulated=True))
        for score in (50,100):
            self.user.activity_set.create(kind="course_quiz",key=str(self.lesson.pk),data=dict(module="arrays",score=score))
        self.assertIn("1/1",self.ask("Me kiti modules complete kele aahe?"))
        self.assertIn("Arrays",self.ask("Konte konte?"))
        self.assertIn("1 / 2",self.ask("Me kiti problems solve kele?"))
        self.assertIn("75%",self.ask("What is my quiz accuracy?"))
        self.assertIn("Arrays",self.ask("Which module am I currently learning?"))
        self.ask("Based on my progress, suggest three Array problems.")
        saved=self.client.get(f"/api/ai/conversations/{self.chat.pk}/").json()["items"][-1]
        picks=saved["cards"][0]["items"]
        self.assertEqual([p["title"] for p in picks],["Task 1","Task 2","Task 3"])
        self.assertTrue(all(not p["solved"] for p in picks))
        req=APIRequestFactory().get("/")
        force_authenticate(req,user=self.user)
        self.assertEqual([s["value"] for s in overview(req,page="dashboard").data["stats"]][:3],["1","75%","1"])
        self.chapter.module="archived"
        self.chapter.save()
        self.assertIn("0 / 0",self.ask("Me kiti problems solve kele?"))
        self.assertIn("no attempts",self.ask("What is my quiz accuracy?"))
