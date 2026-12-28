import json
import os
import uuid
from types import SimpleNamespace
from unittest.mock import patch

from django.core.cache import cache
from rest_framework.test import APITransactionTestCase

from . import mentor
from .mentor_context import context, cost
from .mentor_tokens import input_limit, estimate
from .models import AIConversation, AIMessage, User


class ChatTests(APITransactionTestCase):
    root = "/api/ai/conversations/"

    def setUp(self):
        cache.clear()
        self.owner = User.objects.create(username="reader",email="reader@example.org")
        self.other = User.objects.create(username="other",email="other@example.org")
        self.client.force_authenticate(self.owner)
        self.chat = self.client.post(self.root).json()["id"]
        self.url = self.root + self.chat + "/"

    def send(self, text, rid=None, action="send", **extra):
        response = self.client.post(self.url+action+"/", dict(message=text,requestId=str(rid or uuid.uuid4()),**extra),format="json")
        self.assertEqual(response.status_code,200)
        return [json.loads(line) for line in response.streaming_content]

    @patch("api.mentor.stream",return_value=["one"," two"])
    def test_context_and_relogin(self, stream):
        prompts = ["Hello","Mala recursion samjat nahi.","Python madhe example de.","How are you?","Explain graphs."]
        turns = []
        for prompt in prompts:
            turns.append(("user",prompt))
            result=self.send(prompt)
            self.assertEqual(result[1:],[{"delta":"one"},{"delta":" two"},{"done":True}])
            self.assertEqual(stream.call_args.args[0],turns)
            turns.append(("assistant","one two"))
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code,401)
        self.client.force_authenticate(self.owner)
        saved=self.client.get(self.url).json()
        self.assertEqual(saved["chat"]["title"],"Hello")
        self.assertEqual([i["content"] for i in saved["items"]],[t[1] for t in turns])
        self.url=self.root+self.client.post(self.root).json()["id"]+"/"
        self.send("नमस्कार")
        self.assertEqual(stream.call_args.args[0],[("user","नमस्कार")])

    def test_private(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.root).json()["items"],[])
        for action in ["send","regenerate","clear","stop"]:
            self.assertEqual(self.client.post(self.url+action+"/",{}).status_code,404)
        for fn in [self.client.get,self.client.patch,self.client.delete]:
            self.assertEqual(fn(self.url).status_code,404)

    @patch("api.mentor.stream",return_value=["ok"])
    def test_retry_regenerate_and_manage(self, stream):
        rid=uuid.uuid4()
        self.send("test",rid)
        self.send("test",rid)
        self.assertEqual(stream.call_count,1)
        prompt=AIMessage.objects.get(role="user")
        self.send("",action="regenerate",prompt=prompt.pk)
        self.assertEqual(stream.call_args.args[0],[("user","test")])
        self.send("next")
        self.assertEqual(stream.call_args.args[0],[("user","test"),("assistant","ok"),("user","next")])
        self.assertEqual(self.client.patch(self.url,{"title":"Trees"},format="json").json()["title"],"Trees")
        self.assertEqual(len(self.client.get(self.root+"?search=tre").json()["items"]),1)
        self.client.post(self.url+"clear/")
        self.assertFalse(AIMessage.objects.exists())
        self.client.delete(self.url)
        self.assertFalse(AIConversation.objects.exists())

    def test_disconnect_and_stop(self):
        rid=str(uuid.uuid4())
        response=self.client.post(self.url+"send/",dict(requestId=rid,message="hi"))
        with patch("api.mentor.stream",return_value=["part","end"]):
            chunks=iter(response.streaming_content)
            next(chunks)
            next(chunks)
            self.assertEqual(self.client.post(self.url+"send/",dict(requestId=rid,message="hi")).status_code,409)
            self.client.post(self.url+"stop/",dict(requestId=rid))
            self.assertEqual(list(chunks),[])
            response.close()
        self.assertEqual(AIMessage.objects.get(role="assistant").status,"stopped")

    def test_history_window(self):
        chat=AIConversation.objects.get()
        for _ in range(20):
            p=chat.messages.create(role="user",content="a"*5000)
            chat.messages.create(role="assistant",prompt=p,content="ok")
        latest=chat.messages.create(role="user",content="last")
        self.assertLessEqual(cost(context(latest))+estimate(mentor.SYSTEM)+16,input_limit())
        page=self.client.get(self.url).json()
        self.assertTrue(page["more"])
        old=self.client.get(self.url+"?before="+str(page["items"][0]["id"])).json()
        self.assertEqual(len(old["items"]),11)
        self.assertEqual(page["items"][-1]["content"],"last")

    def test_failure_retry(self):
        rid=uuid.uuid4()
        for error in (TimeoutError(),OSError("private"),mentor.TutorError("quota",429)):
            with patch("api.mentor.stream",side_effect=error):
                self.assertNotIn("private",self.send("Hi",rid)[-1]["error"])
        with patch("api.mentor.stream",return_value=[]):
            self.assertIn("empty",self.send("Hi",rid)[-1]["error"])
        with patch("api.mentor.stream",return_value=["hello"]):
            self.send("Hi",rid)
        self.assertEqual(AIMessage.objects.count(),2)

    @patch.dict(os.environ,{"AI_TUTOR_PROVIDER":"gemini","GEMINI_API_KEY":"test-only","GEMINI_MODEL":""})
    @patch("api.mentor.client")
    def test_sdk_contract(self, client):
        mentor.verify.cache_clear()
        models=client.return_value.__enter__.return_value.models
        models.list.return_value=[SimpleNamespace(name="models/"+mentor.DEFAULT_MODEL,supported_actions=["generateContent"])]
        models.generate_content_stream.return_value=[mentor.types.GenerateContentResponse(
            usage_metadata=mentor.types.GenerateContentResponseUsageMetadata(prompt_token_count=50,candidates_token_count=5,total_token_count=55),
            candidates=[mentor.types.Candidate(content=mentor.types.Content(parts=[mentor.types.Part(text="hello")]))])]
        self.send("Hello")
        self.send("follow up")
        usage=AIMessage.objects.filter(role="assistant").last().usage
        self.assertEqual([usage[k] for k in ["prompt_token_count","candidates_token_count","total_token_count"]],[50,5,55])
        self.assertGreater(usage["estimated_input_tokens"],0)
        args=models.generate_content_stream.call_args.kwargs
        self.assertEqual([c.role for c in args["contents"]],["user","model","user"])
        self.assertEqual(args["config"].system_instruction,mentor.SYSTEM)
        self.assertEqual(self.client.post("/api/ai/tutor/",dict(message="lesson")).json(),"hello")
        mentor.verify.cache_clear()

    def test_configuration_errors(self):
        for provider in ["gemini","unknown"]:
            with patch.dict(os.environ,{"AI_TUTOR_PROVIDER":provider,"GEMINI_API_KEY":""}):
                self.assertIn("error",self.send("Hello")[-1])
        for code,status in [(401,503),(403,503),(429,429),(504,504)]:
            exc=Exception("private")
            exc.code=code
            self.assertEqual(mentor.failure(exc).status,status)
            self.assertNotIn("private",str(mentor.failure(exc)))

    @patch.dict(os.environ,{"LOVABLE_API_KEY":"mock-only"})
    @patch("api.ai.generate")
    def test_other_features_keep_gateway(self, generate):
        generate.return_value = dict(sections=[dict(title="Time",body="Linear")],
                                     improvedCode="print(1)",explanation="constant")
        self.assertEqual(self.client.post("/api/ai/review/",dict(code="print(1)")).status_code,200)
        self.assertEqual(generate.call_args.args[0],"review")
        generate.return_value = dict(meaning="error",cause="typo",section="line 1",fix="remove",
                                     correctedCode="print(1)",tips=["Check syntax"])
        self.assertEqual(self.client.post("/api/ai/explain-error/",dict(code="print(1")).status_code,200)
        self.assertEqual(generate.call_args.args[0],"explain-error")
        self.assertEqual(self.client.get("/api/ai/roadmap/").status_code,200)
        self.assertEqual(generate.call_count,2)
