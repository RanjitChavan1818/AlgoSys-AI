import json
import uuid
from unittest.mock import patch
from django.core.cache import cache
from rest_framework.test import APITransactionTestCase
from .agent.registry import validate,TOOLS
from .agent.routing import tools
from .mentor_intent import Route
from .models import User,AIConversation,Lesson,Chapter,LessonProgress,Quiz,StudyPlan,ChatActivity


class AgentTests(APITransactionTestCase):
    def setUp(self):
        cache.clear()
        self.user=User.objects.create(username="owner",first_name="Learner",email="owner@example.org")
        self.other=User.objects.create(username="other",email="other@example.org")
        self.client.force_authenticate(self.user)
        self.chat=AIConversation.objects.create(user=self.user)
        self.path=f"/api/ai/conversations/{self.chat.pk}/"
        chapter=Chapter.objects.create(module="arrays",title="Arrays",position=1,slug="arrays",level="Easy")
        self.lessons=[Lesson.objects.create(chapter=chapter,slug=f"lesson-{i}",position=i,title=f"Array {i}",minutes=10,
            questions=[],content={},problems=[dict(id=str(k),title=f"Task {i}-{k}",difficulty="Easy") for k in range(4)]) for i in range(2)]
        LessonProgress.objects.create(user=self.user,lesson=self.lessons[0],completed=True,solved=["0"])
        self.questions=[dict(question=f"Q{i}",options=list("abcd"),answer=1,explanation="Only after") for i in range(3)]

    def send(self,text,rid=None,regenerate=None):
        body=dict(message=text,requestId=str(rid or uuid.uuid4()))
        if regenerate:
            body["prompt"]=regenerate
        r=self.client.post(self.path+("regenerate/" if regenerate else "send/"),body,format="json")
        self.assertEqual(r.status_code,200)
        events=[json.loads(x) for x in r.streaming_content]
        self.assertTrue(events[-1].get("done"),events)
        return self.client.get(self.path).json()["items"][-1]

    def act(self,c,action,status=200,**fields):
        r=self.client.post(f"/api/ai/activities/{c['id']}/",dict(version=c["version"],action=action,**fields),format="json")
        self.assertEqual(r.status_code,status,r.content[:90])
        return r.json()

    def test_policy(self):
        for name in TOOLS:
            with self.assertRaises(ValueError):
                validate(name,dict(user_id=self.other.pk))
        for name,args in [("shell",{}),("generate_quiz",{"count":-1}),("recommend_problems",{"count":6})]:
            with self.assertRaises(ValueError):
                validate(name,args)
        self.assertFalse(tools("Hello",Route("CASUAL_CHAT")))
        with patch("api.agent.provider.choose",return_value=[("get_user_profile",{"field":"college"})]):
            self.assertIn("specify",self.send("Drill me on Arrays")["content"])
        with patch("api.agent.provider.choose",return_value=[("generate_quiz",{"user_id":23})]):
            self.assertIn("values",self.send("Drill me on Arrays")["content"])
        self.assertFalse(ChatActivity.objects.exists())

    def test_recommendation_and_analysis(self):
        result=self.send("Mala Arrays che 5 easy problems de je me solve kele nahit.")
        items=result["cards"][0]["items"]
        self.assertEqual(len(items),5)
        self.assertTrue(all(x["route"].startswith("/learn/arrays/") and not x["solved"] and x["title"]!="Task 0-0" for x in items))
        q="Analyze my progress and give me five problems from my weakest topic."
        self.assertFalse(self.send(q)["cards"][0]["topics"])
        for l in self.lessons:
            self.user.activity_set.create(kind="course_quiz",key=str(l.pk),data={"score":40,"module":"arrays"})
        cards=self.send(q)["cards"]
        self.assertEqual(cards[0]["topics"][0]["accuracy"],40)
        self.assertEqual(len(cards[1]["items"]),5)
        self.assertEqual(self.send("Visualize Binary Search")["cards"][0]["route"],"/visualizer")
        self.assertFalse(self.send("Visualize Merge Sort")["cards"])
        self.assertIn("Learner",self.send("Maze nav kay aahe")["content"])
        self.assertIn("1/2",self.send("Maza progress kay aahe")["content"])

    @patch("api.agent.provider.request")
    def test_quiz(self,provider):
        provider.return_value=dict(questions=self.questions)
        rid=uuid.uuid4()
        row=self.send("Mala Stack var 3 MCQs de",rid)
        card=row["cards"][0]
        self.assertNotIn("answer",card["questions"][0])
        self.assertNotIn("Only after",str(row))
        self.send("retry",rid)
        self.send("retry",regenerate=row["prompt"])
        self.assertEqual(provider.call_count,1)
        self.assertEqual(Quiz.objects.count(),1)
        self.client.force_authenticate(self.other)
        self.act(card,"submit",404)
        self.client.force_authenticate(self.user)
        self.act(card,"submit",400,answers={"1":1})
        card=self.act(card,"draft",answers={"1":1},index=1)
        self.assertEqual(self.client.get(self.path).json()["items"][-1]["cards"][0]["index"],1)
        result=self.act(card,"submit",answers={"1":1,"2":1,"3":0})
        self.assertEqual(result["result"]["correct"],2)
        self.assertIn("Only after",str(result))
        self.act(card,"submit",400,answers={})
        self.assertEqual(self.user.activity_set.count(),1)
        self.assertFalse(self.act(result,"retake")["result"])

    @patch("api.agent.provider.choose",return_value=[("create_study_plan",dict(topic="Arrays",days=7))])
    @patch("api.agent.execution.grounding.references",return_value=[])
    def test_plan(self,refs,choose):
        card=self.send("Create a 7-day study plan based on my remaining Arrays topics.")["cards"][0]
        self.assertEqual(len(card["days"]),7)
        self.assertNotIn("Array 0",str(card["days"]))
        self.act(card,"save")
        self.act(card,"save",400)
        url="/api/ai/plans/"
        plan=self.client.get(url).json()[0]
        self.assertEqual(StudyPlan.objects.count(),1)
        path=url+str(plan["id"])+"/"
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).json(),[])
        self.assertEqual(self.client.post(path,dict(action="delete",version=1),format="json").status_code,404)
        self.client.force_authenticate(self.user)
        r=self.client.post(path,dict(action="update",version=1,day=1,checked=True),format="json")
        self.assertTrue(r.json()["days"][1]["checked"])
        self.assertEqual(self.user.lessonprogress_set.count(),1)
        self.client.post(path,dict(action="delete",version=2),format="json")
        self.assertFalse(StudyPlan.objects.exists())

    @patch("api.agent.provider.request")
    def test_interview_details(self,provider):
        self.assertIn("Which topic",self.send("Take my interview")["content"])
        provider.return_value={"question":"How does a queue work?"}
        card=self.send("Queue Medium")["cards"][0]
        self.assertEqual(card["difficulty"],"Medium")
        self.assertEqual(self.act(card,"end")["report"]["attempted"],0)

    @patch("api.agent.provider.request")
    def test_interview(self,provider):
        provider.side_effect=[{"question":"First?"},dict(score=8,concept="Index",feedback="Clear."),
                              {"question":"Second?"},dict(score=0,concept="Search",feedback="Check bounds.")]
        c=self.send("Take my Arrays interview with 2 questions")["cards"][0]
        self.assertNotIn("Second",str(c))
        c=self.act(self.act(c,"pause"),"resume")
        c=self.act(c,"answer",answer="Use the index.")
        self.assertEqual(c["question"],"Second?")
        c=self.act(c,"skip")
        self.assertEqual(c["report"]["attempted"],1)
        self.assertEqual(c["report"]["revise"],["Search"])
        self.act(c,"end",400)

    @patch("api.agent.provider.request")
    def test_code(self,provider):
        provider.side_effect=[dict(sections=[dict(title="Logic",body="Division")],improvedCode="print(2)",explanation="Avoid zero"),
            dict(meaning="Division",cause="Zero",section="1",fix="Check",correctedCode="print(1)",tips=["Guard"])]
        result=self.send("Review my code and explain the error\nprint(8/0)")
        self.assertEqual([c["kind"] for c in result["cards"]],["review_code","explain_error"])
        self.assertIn("not executed",result["content"])

    @patch("api.agent.provider.choose",return_value=[("generate_quiz",dict(count=3))])
    @patch("api.agent.execution.grounding.references",return_value=[])
    @patch("api.agent.provider.request")
    def test_partial(self,provider,refs,choose):
        provider.return_value=dict(questions=self.questions)
        result=self.send("Explain Binary Search and then take my quiz with 3 questions.")
        self.assertIn("verify",result["content"])
        self.assertEqual(result["cards"][0]["topic"],"Binary Search")
        refs.assert_called_once()

    @patch("api.agent.execution.grounding.references",return_value=[])
    @patch("api.agent.provider.request")
    def test_independent_handlers(self,provider,refs):
        from .agent.execution import run
        from .agent.learning import Curriculum
        prompt=self.chat.messages.create(role="user",content="Arrays")
        answer=self.chat.messages.create(role="assistant",prompt=prompt)
        fixtures={
            "generate_quiz":dict(questions=self.questions),
            "mock_interview":dict(question="What is an index?"),
            "review_code":dict(sections=[dict(title="Logic",body="Division")],improvedCode="print(2)",explanation="Avoid zero"),
            "explain_error":dict(meaning="Division",cause="Zero",section="1",fix="Check",correctedCode="print(1)",tips=["Guard"]),
        }
        course=Curriculum(self.user)
        for name in TOOLS:
            with self.subTest(tool=name):
                provider.return_value=fixtures.get(name)
                args={"get_user_profile":dict(field="name"),"generate_quiz":dict(count=3),
                      "mock_interview":dict(topic="Arrays")}.get(name,{})
                state=dict(user=self.user,answer=answer,text="Visualize Binary Search\nprint(1/0)",
                           course=course,active=[],history=[],refs=[],names=[name],rounds=0)
                reply,data=run(state,name,validate(name,args))
                self.assertTrue(reply)
                self.assertLessEqual(state["rounds"],1)
                if name in fixtures:
                    self.assertIsInstance(data,dict)
        self.assertFalse(Quiz.objects.exists())

    @patch("api.agent.provider.request")
    def test_stop_before_generation(self,provider):
        rid=str(uuid.uuid4())
        result=self.client.post(self.path+"send/",dict(message="Quiz me on Trees",requestId=rid),format="json")
        stream=iter(result.streaming_content)
        self.assertIn("start",json.loads(next(stream)))
        self.assertIn("status",json.loads(next(stream)))
        self.client.post(self.path+"stop/",dict(requestId=rid),format="json")
        list(stream)
        self.assertFalse(Quiz.objects.exists())
        provider.assert_not_called()
