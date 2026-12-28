import uuid
from datetime import timedelta
from unittest.mock import patch
from django.utils import timezone
from django.core.cache import cache
from rest_framework.test import APITransactionTestCase
from .models import User,Chapter,Lesson,LessonProgress,Activity,StudyPlan,AIConversation,DailyAssignment,CodeAnalysis
from .adaptive import Engine, mastery, schedule, difficulty
from .agent.adaptation import detect,DAILY,REPORT,MASTERY,DUE,NEXT


class PhaseFive(APITransactionTestCase):
    def setUp(self):
        cache.clear()
        self.user=User.objects.create(username="alpha",email="alpha@example.org")
        self.other=User.objects.create(username="beta",email="beta@example.org")
        self.client.force_authenticate(self.user)
        ch=Chapter.objects.create(module="arrays",title="Arrays",slug="basics",position=1,level="Easy")
        self.lessons=[Lesson.objects.create(chapter=ch,title=f"Lesson {i}",slug=f"l{i}",position=i,
            minutes=20,questions=[],content={},problems=[dict(id=str(k),title=f"Task {i}-{k}",difficulty="Easy") for k in range(5)]) for i in range(3)]
        self.path="/api/ai/code-mentor/"

    def quiz(self,i,score,days=0):
        event=self.user.activity_set.create(kind="course_quiz",key=str(self.lessons[i].pk),data={"module":"arrays","score":score})
        Activity.objects.filter(pk=event.pk).update(created=timezone.now()-timedelta(days=days))

    def report(self):
        r=self.client.get("/api/ai/adaptive/")
        self.assertEqual(r.status_code,200)
        return r.json()

    def test_new_and_partial(self):
        self.assertIsNone(self.report()["topics"][0]["score"])
        l=self.lessons[0]
        LessonProgress.objects.create(lesson=l,user=self.user,completed=True,visited=timezone.now())
        self.quiz(0,100)
        result=self.report()
        self.assertIsNone(result["topics"][0]["score"])
        self.assertEqual(result["topics"][0]["completion"],33)
        self.assertEqual(result["next"]["title"],"Lesson 1")
        self.assertEqual(result["current"]["title"],"Lesson 0")
        self.assertTrue(result["daily"]["items"][0]["done"])
        self.assertEqual(DailyAssignment.objects.count(),1)
        self.client.force_authenticate(self.other)
        self.assertFalse(self.report()["revisions"])

    def test_strong_and_difficulty(self):
        for l in self.lessons:
            LessonProgress.objects.create(user=self.user,lesson=l,completed=True)
        self.quiz(0,100)
        self.quiz(1,90)
        for i in range(5):
            self.user.activity_set.create(kind="course_code",key=str(i),data=dict(lesson=self.lessons[0].pk,accepted=True))
        self.user.activity_set.create(kind="course_code",key="4",data=dict(lesson=self.lessons[1].pk,accepted=False,simulated=True))
        r=self.report()
        self.assertEqual(r["topics"][0]["category"],"Strong")
        self.assertEqual(r["topics"][0]["difficulty"],"Medium")
        self.assertEqual(r["levels"][0]["attempted"],5)
        self.assertEqual(difficulty({"Easy":{0:True}})[0],"Easy")
        self.assertEqual(difficulty({"Easy":dict.fromkeys(range(5),True),"Medium":dict.fromkeys(range(5),True)})[0],"Hard")
        self.assertEqual(mastery(dict(assessment=None,quiz=90,completion=0),2)["score"],60)

    def test_revisions(self):
        self.quiz(0,10,7)
        self.quiz(1,20,3)
        self.quiz(0,90,6)
        self.quiz(0,95,6)
        r=self.report()
        self.assertEqual(r["topics"][0]["category"],"Needs Revision")
        self.assertEqual(r["due"],2)
        self.assertEqual(sum(row["count"] for row in r["revisions"]),1)
        self.assertEqual(self.report()["daily"],r["daily"])
        today=timezone.localdate()
        events=[(today+timedelta(days=d),g) for d,g in [(0,30),(1,95),(4,95),(11,65),(14,20)]]
        self.assertEqual([schedule(events[:n],today)[0]["interval"] for n in range(1,6)],[1,3,7,3,1])

    def test_saved_plan(self):
        link=Engine(self.user).course.link(self.lessons[2])
        StudyPlan.objects.create(user=self.user,payload={"minutes":25,"days":[{"lessons":[link],"checked":True}]})
        r=self.report()
        self.assertEqual(r["daily"]["items"][0]["title"],link["title"])
        self.assertFalse(r["daily"]["items"][0]["done"])
        self.assertLessEqual(sum(x["minutes"] for x in r["daily"]["items"]),25)
        self.assertEqual(r["preparation"]["title"],"Lesson 1")

    def test_multilingual(self):
        for q,tool in [("aaj me kay shiku?",DAILY),("आज क्या पढ़ूँ",DAILY),("आज काय शिकू",DAILY),
                       ("am i ready for medium array problems?",MASTERY),("how much have i improved?",REPORT),
                       ("which topic should i revise?",DUE),("recommend next topic",NEXT)]:
            self.assertEqual(detect(q),tool)
        chat=AIConversation.objects.create(user=self.user)
        for q in ("Aaj me kay shiku?","Am I ready for medium Array problems?","How much have I improved?","Which topic should I revise?","Recommend next topic"):
            r=self.client.post(f"/api/ai/conversations/{chat.pk}/send/",dict(message=q,requestId=str(uuid.uuid4())),format="json")
            list(r.streaming_content)
            self.assertEqual(chat.messages.last().usage["tools"],[detect(q.lower())])

    @patch("api.code_mentor.provider.request")
    def test_mentor(self,model):
        model.return_value=dict(summary="Index risk",issues=[dict(title="Check index",severity="high",line=8,certainty="suspected",
            explanation="Bounds",correction="Check")],edge_cases=[],complexity=None,suggestions=[],corrected_code="a[0]",limitations=[])
        data=dict(request_id=str(uuid.uuid4()),mode="review",programming_language="python",code="a[1]")
        def post(**extra):
            return self.client.post(self.path,dict(data,**extra),format="json")
        self.assertEqual(post(code="").status_code,400)
        self.assertEqual(post(code="password='dummy'").status_code,400)
        model.assert_not_called()
        self.assertFalse(post(code="",mode="debug",error_message="IndexError").json()["result"]["execution_verified"])
        self.assertFalse(CodeAnalysis.objects.exists())
        a=post(save=True).json()
        self.assertIsNone(a["result"]["issues"][0]["line"])
        self.assertEqual(post(save=True).json()["id"],a["id"])
        self.assertEqual(len(self.client.get(self.path).json()),1)
        self.assertFalse(AIConversation.objects.exists())
        self.assertFalse(Activity.objects.exists())
        for _ in range(2):
            self.client.post(self.path+"handoff/",dict(data,notes="Check the index"),format="json")
        self.assertEqual(AIConversation.objects.get().messages.count(),2)
        url=self.path+str(a["id"])+"/"
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).status_code,404)
        self.assertEqual(self.client.delete(url).status_code,404)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.delete(self.path).status_code,400)
        self.assertEqual(self.client.delete(url).status_code,200)
        self.assertFalse(CodeAnalysis.objects.exists())

    def test_assessment_scoping_and_trend(self):
        self.lessons[0].chapter.module="sorting"
        self.lessons[0].chapter.save()
        for i,score in enumerate([30,40,50,60,70,80]):
            self.quiz(i%3,score)
        for key in ("core-dsa","sorting-sprint"):
            self.user.activity_set.create(kind="assessment",key=key,data=dict(score=100))
        report=self.report()
        self.assertEqual(report["insight"]["change"],30)
        self.assertEqual(report["topics"][0]["checks"],4)
        self.assertEqual(report["topics"][0]["score"],76)
        self.assertEqual(report["topics"][0]["evidence"][0]["weight"],60)

    def test_no_revision_award_for_visits(self):
        l=self.lessons[0]
        LessonProgress.objects.create(user=self.user,lesson=l,visited=timezone.now())
        self.assertEqual(self.report()["revisions"],[])
        self.quiz(0,60,1)
        self.assertEqual(self.report()["revisions"][0]["status"],"today")
        self.assertEqual(self.user.activity_set.count(),1)

    def test_difficulty_hysteresis(self):
        easy=dict(enumerate([True,True,True,True,False,False]))
        self.assertEqual(difficulty({"Easy":easy})[0],"Medium")
        easy[6]=False
        self.assertEqual(difficulty({"Easy":easy})[0],"Easy")
