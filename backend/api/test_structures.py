from collections import Counter
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APITestCase
from .course_runner import Monty,run_case
from .models import Chapter,Lesson,LessonProgress,User


class StructureTests(APITestCase):
    def exercise(self,module,n,tasks):
        cache.clear()
        call_command("seed_structures",module)
        user=User.objects.create(username="learner",email="learner@example.org")
        base=f"/api/course/{module}/"
        self.assertEqual(self.client.get(base).status_code,401)
        self.client.force_authenticate(user)
        outline=self.client.get(base).json()["chapters"]
        self.assertEqual(len(outline),n)
        lessons=list(Lesson.objects.filter(chapter__module=module).select_related("chapter"))
        self.assertEqual(len({p["id"] for l in lessons for p in l.problems}),tasks)
        self.assertEqual(len({q["title"] for l in lessons for q in l.questions}),10*n)
        with Monty(max_processes=1) as engine:
            for l in lessons:
                path=base+l.chapter.slug+"/"+l.slug+"/"
                response=self.client.get(path).json()
                self.assertNotIn("answer",response["questions"][0])
                self.assertNotIn("tests",response["problems"][0])
                for p in l.problems:
                    self.assertEqual(p["extraSample"],p["tests"][0])
                    self.assertGreaterEqual(len(p["tests"]),5)
                    for case in [p["sample"],*p["tests"]]:
                        r=run_case(engine,p["solution"],case["input"])
                        self.assertEqual((r["exitCode"],r["stdout"].rstrip("\n")),(0,case["output"]),p["title"]+" "+str(r))
        p=l.problems[0]
        def check(code):
            return self.client.post(path,dict(action="submit",language="Python",task=p["id"],code=code),format="json").json()
        self.assertFalse(check("print("+repr(p["sample"]["output"])+")")["accepted"])
        self.assertTrue(check(p["solution"])["accepted"])
        self.client.post(path,dict(action="complete"),format="json")
        call_command("seed_structures",module)
        self.assertEqual(Chapter.objects.filter(module=module).count(),n)
        state=LessonProgress.objects.get()
        self.assertEqual((state.lesson_id,state.completed,state.solved),(l.id,True,[p["id"]]))
        self.assertEqual(self.client.get("/api/users/me/").json()["xp"],0)
        self.assertEqual(next(t for t in self.client.get("/api/topics/").json() if t["id"]==module)["questions"],10*n+tasks)

    def test_stack(self):
        self.exercise("stack",3,20)

    def test_greeting(self):
        self.client.force_authenticate(User.objects.create(username="hello",email="hello@example.org"))
        from unittest.mock import patch
        with patch("api.mentor.stream", return_value=["Welcome!"]) as provider:
            result=self.client.post("/api/ai/tutor/",{"message":"Hi!"},format="json")
            self.assertEqual(provider.call_args.args[0], [("user","Hi!")])
        self.assertEqual(result.status_code,200)
        self.assertNotIn("stack",result.json().lower())

    def test_queue(self):
        self.exercise("queue",3,20)

    def test_trees(self):
        self.exercise("trees",5,35)

    def test_graphs(self):
        self.exercise("graphs",5,35)

    def test_hashing(self):
        self.exercise("hashing",3,25)

    def test_dp(self):
        self.exercise("dp",5,40)
