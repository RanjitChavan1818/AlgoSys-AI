from collections import Counter
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APITestCase
from .course_runner import Monty, run_case
from .models import Chapter, Lesson, LessonProgress, User


class LinkedListCourseTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_linked_lists")
        cls.student = User.objects.create(username="linked-lists-a",email="a@example.org")
        cls.other = User.objects.create(username="linked-lists-b",email="b@example.org")
        cls.lessons = Lesson.objects.filter(chapter__module="linked-lists")
        cls.lesson = cls.lessons.get(chapter__slug="fundamentals",position=1)
        cls.path = "/api/course/linked-lists/fundamentals/"+cls.lesson.slug+"/"

    def setUp(self):
        cache.clear()
        self.client.force_authenticate(self.student)

    def submit(self, action, **kwargs):
        return self.client.post(self.path,dict(action=action,**kwargs),format="json")

    def test_catalog(self):
        rows=self.client.get("/api/course/linked-lists/").json()["chapters"]
        self.assertEqual(len(rows),5)
        self.assertEqual(rows[-1]["level"],"Medium to Advanced")
        for chapter in Chapter.objects.filter(module="linked-lists"):
            self.assertLessEqual(len(chapter.level),Chapter._meta.get_field("level").max_length)
        self.assertEqual([len(r["lessons"]) for r in rows],[3,4,3,3,7])
        self.assertEqual([sum(l["tasks"] for l in r["lessons"]) for r in rows],[5,13,6,6,20])
        self.assertEqual(Counter(q["kind"] for l in self.lessons for q in l.questions),
                         {"Concept":60,"Dry run":20})
        self.assertEqual(len({q["title"] for l in self.lessons for q in l.questions}),80)
        self.assertEqual(len({p["id"] for l in self.lessons for p in l.problems}),50)
        for lesson in self.lessons:
            response=self.client.get(f"/api/course/linked-lists/{lesson.chapter.slug}/{lesson.slug}/").json()
            self.assertTrue(response["lab"].startswith("linked-"))
            self.assertNotIn("answer",response["questions"][0])
            self.assertNotIn("tests",response["problems"][0])

    def test_reimport(self):
        self.submit("visit")
        self.submit("complete")
        self.submit("bookmark",value=True)
        call_command("seed_linked_lists")
        self.assertEqual(Chapter.objects.filter(module="linked-lists").count(),5)
        self.assertEqual(LessonProgress.objects.get().lesson_id,self.lesson.pk)
        row=self.client.get("/api/course/linked-lists/").json()["chapters"][0]
        self.assertEqual((row["progress"],row["mastery"]),(33,0))
        self.assertTrue(row["lessons"][0]["bookmarked"])
        self.assertTrue(row["lessons"][0]["current"])
        self.assertEqual(self.client.get("/api/course/").json()["chapters"],[])
        topic=next(t for t in self.client.get("/api/topics/").json() if t["id"]=="linked-lists")
        self.assertEqual((topic["questions"],topic["progress"]),(130,5))
        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get("/api/course/linked-lists/").json()["chapters"][0]["lessons"][0]["completed"])
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.path).status_code,401)

    def test_server_grading(self):
        p=self.lesson.problems[0]
        def check(code):
            return self.submit("submit",task=p["id"],language="Python",code=code).json()
        self.assertFalse(check("print("+repr(p["sample"]["output"])+")")["accepted"])
        self.assertTrue(check(p["solution"])["accepted"])
        self.assertTrue(check(p["solution"])["accepted"])
        self.assertEqual(LessonProgress.objects.get().solved,[p["id"]])
        self.assertEqual(self.submit("quiz",answers=[]).status_code,400)
        correct=[q["answer"] for q in self.lesson.questions]
        self.assertEqual(self.submit("quiz",answers=correct).json()["score"],100)
        row=self.client.get("/api/course/linked-lists/").json()["chapters"][0]
        self.assertGreater(row["mastery"],0)
        self.assertEqual(row["progress"],0)
        self.assertEqual(self.client.get("/api/users/me/").json()["xp"],0)

    def test_all_examples_and_hidden_cases(self):
        with Monty(max_processes=1) as runner:
            for lesson in self.lessons:
                for ex in lesson.content["examples"]:
                    self.assertTrue(ex["steps"])
                    self.assertEqual(len(ex["lines"]),len(ex["code"].splitlines()))
                    result=run_case(runner,ex["code"],ex["stdin"])
                    self.assertEqual(result["exitCode"],0,result)
                    self.assertEqual(result["stdout"].rstrip(),ex["output"])
                for task in lesson.problems:
                    self.assertGreaterEqual(len(task["tests"]),5)
                    for case in [task["sample"],*task["tests"]]:
                        result=run_case(runner,task["solution"],case["input"])
                        self.assertEqual(result["exitCode"],0,result)
                        self.assertEqual(result["stdout"].rstrip("\n"),case["output"],task["title"])

