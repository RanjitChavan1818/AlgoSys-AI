from collections import Counter
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APITestCase
from .course_runner import Monty, run_case
from .models import Chapter, Lesson, LessonProgress, User


class SortingCourseTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_sorting")
        cls.student = User.objects.create(username="sorting-a",email="a@example.org")
        cls.other = User.objects.create(username="sorting-b",email="b@example.org")
        cls.lessons = Lesson.objects.filter(chapter__module="sorting")
        cls.lesson = cls.lessons.get(chapter__slug="bubble-sort",position=1)
        cls.path = "/api/course/sorting/bubble-sort/"+cls.lesson.slug+"/"

    def setUp(self):
        cache.clear()
        self.client.force_authenticate(self.student)

    def submit(self, action, **kwargs):
        return self.client.post(self.path,dict(action=action,**kwargs),format="json")

    def test_catalog(self):
        rows=self.client.get("/api/course/sorting/").json()["chapters"]
        self.assertEqual(len(rows),6)
        self.assertEqual([len(r["lessons"]) for r in rows],[2]*6)
        self.assertEqual([sum(l["tasks"] for l in r["lessons"]) for r in rows],[5]*6)
        self.assertEqual(Counter(q["kind"] for l in self.lessons for q in l.questions),
                         {"Concept":60,"Dry run":18})
        self.assertEqual(len({q["title"] for l in self.lessons for q in l.questions}),78)
        self.assertEqual(len({p["id"] for l in self.lessons for p in l.problems}),30)
        for lesson in self.lessons:
            response=self.client.get(f"/api/course/sorting/{lesson.chapter.slug}/{lesson.slug}/").json()
            self.assertTrue(response["lab"].startswith("sort-"))
            self.assertNotIn("answer",response["questions"][0])
            self.assertNotIn("tests",response["problems"][0])

    def test_reimport(self):
        self.submit("visit")
        self.submit("complete")
        self.submit("bookmark",value=True)
        call_command("seed_sorting")
        self.assertEqual(Chapter.objects.filter(module="sorting").count(),6)
        self.assertEqual(LessonProgress.objects.get().lesson_id,self.lesson.pk)
        row=self.client.get("/api/course/sorting/").json()["chapters"][0]
        self.assertEqual((row["progress"],row["mastery"]),(50,0))
        self.assertTrue(row["lessons"][0]["bookmarked"])
        self.assertTrue(row["lessons"][0]["current"])
        self.assertEqual(self.client.get("/api/course/").json()["chapters"],[])
        topic=next(t for t in self.client.get("/api/topics/").json() if t["id"]=="sorting")
        self.assertEqual((topic["questions"],topic["progress"]),(108,8))
        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get("/api/course/sorting/").json()["chapters"][0]["lessons"][0]["completed"])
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
        row=self.client.get("/api/course/sorting/").json()["chapters"][0]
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


    def test_sorting_reference(self):
        from itertools import product
        cases=[[],[3],[-2,3,-1,0],[4,3,2,1],list(range(20)),list(range(20,0,-1))]
        cases.extend(list(a) for a in product((-1,0,1),repeat=4))
        with Monty(max_processes=1) as runner:
            for lesson in self.lessons.filter(position=1):
                task=lesson.problems[0]
                for values in cases:
                    raw=" ".join(map(str,values))+"\n"
                    result=run_case(runner,task["solution"],raw)
                    self.assertEqual(result["exitCode"],0,(task["title"],result))
                    self.assertEqual(result["stdout"].split(),list(map(str,sorted(values))))
                guide=lesson.content["sorting"]
                for demo in guide["portable"]:
                    self.assertEqual(demo["output"],"1 2 3 4")
                    for code in demo["code"].values():
                        self.assertEqual(len(code.splitlines()),len(demo["notes"]))
