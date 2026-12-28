import uuid
from unittest.mock import patch
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITransactionTestCase
from .models import AIConversation, AIConversationSummary, AIUserMemory, Chapter, Lesson, LessonProgress, User
from .learning_memory import parse
from .mentor_context import context, cost
from .mentor_tokens import estimate
from .mentor import SYSTEM
from .student_snapshot import snapshot


class MemoryTests(APITransactionTestCase):
    path="/api/ai/memory/"
    root="/api/ai/conversations/"

    def setUp(self):
        cache.clear()
        self.user=User.objects.create(username="student",email="one@example.org")
        self.other=User.objects.create(username="other",email="two@example.org")
        self.client.force_authenticate(self.user)
        self.new()

    def new(self):
        self.chat=AIConversation.objects.create(user=self.user)
        self.url=self.root+str(self.chat.pk)+"/"

    def enable(self,value=True):
        self.assertEqual(self.client.patch(self.path,{"enabled":value},format="json").json()["enabled"],value)

    def ask(self,text):
        response=self.client.post(self.url+"send/",dict(message=text,requestId=str(uuid.uuid4())),format="json")
        self.assertEqual(response.status_code,200)
        return b"".join(response.streaming_content).decode()

    @patch("api.mentor.stream",return_value=["answer"])
    def test_lifecycle(self,provider):
        self.assertIn("Enable",self.ask("Remember that I prefer Python."))
        self.assertFalse(AIUserMemory.objects.exists())
        self.enable()
        self.ask("Remember that I prefer Python.")
        self.ask("Remember Python")
        provider.assert_not_called()
        self.assertEqual(self.user.ai_memories.get().value,"Python")
        self.new()
        self.ask("Explain Stack.")
        self.assertIn("Python",provider.call_args.args[0][0][1])
        self.ask("Explain this particular example in Java.")
        self.assertEqual(self.user.ai_memories.get().value,"Python")
        self.ask("From now on, use Java instead of Python.")
        self.assertEqual(self.user.ai_memories.get().value,"Java")
        self.enable(False)
        self.new()
        self.ask("Explain Stack.")
        self.assertEqual(provider.call_args.args[0],[("user","Explain Stack.")])
        self.ask("Remember Python")
        self.assertEqual(self.user.ai_memories.get().value,"Java")
        self.ask("Forget my programming language preference.")
        self.assertFalse(self.user.ai_memories.exists())

    def test_language_rules(self):
        for text,category,value in [
            ("Mala Marathi madhe concepts explain karat ja.","language","Marathi"),
            ("नेहमी मराठीत समजावून सांग","language","Marathi"),
            ("याद रखो मुझे हिंदी पसंद है","language","Hindi"),
            ("Lakshat thev mala recursion samjat nahi","difficulty","Recursion"),
            ("Always explain step by step","style","Step by step"),
            ("Remember I am a beginner","experience","Beginner"),
            ("Remember I am preparing for coding interviews","goal","Coding interviews"),
            ("Remember my campus placement goal","placement","Campus placements"),
            ("From now on use C++","programming","C++")]:
            self.assertEqual(parse(text),("save",category,value),text)
        for text in ["Use Java this time","I am preparing for coding interviews.","Example in C", "Don't remember Python"]:
            self.assertIsNone(parse(text))
        self.assertEqual(parse("माझी प्रोग्रामिंग भाषा विसर")[0],"forget")
        self.assertEqual(parse("मेरी प्रोग्रामिंग भाषा भूल जाओ")[0],"forget")

    def test_user_isolation_and_crud(self):
        self.enable()
        self.ask("Remember Python")
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.path).status_code,401)
        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get(self.path).json()["enabled"])
        self.enable()
        self.client.put(self.path,dict(category="programming",value="Java"),format="json")
        self.assertEqual(self.other.ai_memories.get().value,"Java")
        self.assertEqual(self.client.put(self.path,dict(category="goal",value="secret string"),format="json").status_code,400)
        self.client.delete(self.path+"programming/")
        self.assertFalse(self.other.ai_memories.exists())
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.get(self.path).json()["items"][0]["value"],"Python")
        self.ask("Remember that my password is Java")
        self.assertEqual(self.user.ai_memories.get().value,"Python")
        self.ask("Remember I am a beginner")
        self.client.delete(self.path)
        self.assertFalse(AIUserMemory.objects.exists())

    def fill(self):
        for i in range(10):
            p=self.chat.messages.create(role="user",content=f"Explain Trees {i}")
            self.chat.messages.create(role="assistant",prompt=p,content="Use recursion. "+("traverse "*50))
        return self.chat.messages.create(role="user",content="What is its complexity?")

    @override_settings(AI_INPUT_TOKENS=1600)
    def test_incremental_summary(self):
        prompt=self.fill()
        meta={}
        turns=context(prompt,meta)
        summary=AIConversationSummary.objects.get()
        self.assertIn("Trees",summary.text)
        self.assertIn("Trees 9",str(turns))
        self.assertEqual(str(turns).count(prompt.content),1)
        self.assertLessEqual(cost(turns)+estimate(SYSTEM)+16,1600)
        self.assertLessEqual(meta["usage"]["estimated_input_tokens"],1600)
        context(prompt)
        self.assertEqual(AIConversationSummary.objects.get().updated,summary.updated)
        self.assertEqual(self.chat.messages.count(),21)
        newer=self.fill()
        context(newer)
        self.assertGreater(AIConversationSummary.objects.get().last_message_id,summary.last_message_id)
        self.client.post(self.url+"clear/")
        self.assertFalse(AIConversationSummary.objects.exists())

    @override_settings(AI_INPUT_TOKENS=1600)
    @patch("api.mentor_summary.advance",side_effect=RuntimeError)
    def test_summary_failure(self,_):
        turns=context(self.fill())
        self.assertEqual(turns[-1][1],"What is its complexity?")
        self.assertLessEqual(cost(turns)+estimate(SYSTEM)+16,1600)

    @patch("api.mentor.stream",return_value=["response"])
    def test_summary_regenerate_delete(self,_):
        p=self.chat.messages.create(role="user",content="question")
        a=self.chat.messages.create(role="assistant",prompt=p,content="previous")
        AIConversationSummary.objects.create(conversation=self.chat,text="stale",last_message_id=a.id)
        r=self.client.post(self.url+"regenerate/",dict(requestId=str(uuid.uuid4()),prompt=p.pk),format="json")
        list(r.streaming_content)
        self.assertFalse(AIConversationSummary.objects.exists())
        AIConversationSummary.objects.create(conversation=self.chat,text="notes",last_message_id=a.id)
        self.client.delete(self.url)
        self.assertFalse(AIConversationSummary.objects.exists())

    def test_progress(self):
        q="What is my current learning progress?"
        self.assertEqual(snapshot(self.user,q)["completed_lessons"],0)
        self.assertEqual(snapshot(self.user,"Hey, how are you?"),{})
        ch=Chapter.objects.create(module="arrays",position=1,title="Arrays",slug="array")
        for i in range(2):
            l=Lesson.objects.create(chapter=ch,position=i+1,title="Test",slug=str(i),minutes=0,content={},questions=[],problems=[])
            LessonProgress.objects.create(lesson=l,user=self.user,completed=True,solved=["shared"])
            self.user.activity_set.create(kind="course_quiz",key=str(l.pk),data=dict(score=40,module="arrays"))
            facts=snapshot(self.user,"How is my performance in Arrays?")
            self.assertEqual(bool(facts["revision_candidates_below_60_on_average_with_at_least_two_distinct_checks"]),bool(i))
        self.assertEqual(facts["completed_topics"],["Arrays"])
        self.assertEqual(facts["verified_distinct_problems"],1)
        self.assertFalse(snapshot(self.other,q)["completed_topics"])
        self.assertEqual(snapshot(self.user,"How many coding problems have I solved?")["verified_distinct_problems"],1)
        self.assertIn("suggested_next_in_course_order",snapshot(self.other,"Which topic should I learn next?"))

    @patch("api.mentor.stream",return_value=["ok"])
    def test_progress_only_on_request(self,provider):
        self.enable()
        self.ask("Remember Python")
        self.ask("Hey, how are you?")
        self.assertEqual(provider.call_args.args[0],[("user","Hey, how are you?")])
        self.ask("Which DSA topic am I struggling with?")
        self.assertIn("recorded learning data",str(provider.call_args.args[0]))
        self.assertNotIn(self.user.email,str(provider.call_args.args[0]))
