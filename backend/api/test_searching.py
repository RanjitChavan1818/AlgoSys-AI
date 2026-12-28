from collections import Counter
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APITestCase
from .course_runner import Monty, run_case
from .models import Chapter, Lesson, LessonProgress, User


class SearchingCourseTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_searching")
        cls.student = User.objects.create(username="searching-a",email="a@example.org")
        cls.other = User.objects.create(username="searching-b",email="b@example.org")
        cls.lessons = Lesson.objects.filter(chapter__module="searching")
        cls.lesson = cls.lessons.get(chapter__slug="linear-search",position=1)
        cls.path = "/api/course/searching/linear-search/"+cls.lesson.slug+"/"

    def setUp(self):
        cache.clear()
        self.client.force_authenticate(self.student)

    def submit(self, action, **kwargs):
        return self.client.post(self.path,dict(action=action,**kwargs),format="json")

    def test_catalog(self):
        rows=self.client.get("/api/course/searching/").json()["chapters"]
        self.assertEqual(len(rows),2)
        self.assertEqual([len(r["lessons"]) for r in rows],[1,3])
        self.assertEqual([sum(l["tasks"] for l in r["lessons"]) for r in rows],[10,25])
        self.assertEqual(Counter(q["kind"] for l in self.lessons for q in l.questions),
                         {"Concept":40,"Dry run":15})
        self.assertEqual(len({q["title"] for l in self.lessons for q in l.questions}),55)
        self.assertEqual(len({p["id"] for l in self.lessons for p in l.problems}),35)
        self.assertEqual(sum(len(l.content["interviews"]) for l in self.lessons),20)
        for lesson in self.lessons:
            for page in lesson.content["readings"].values():
                for block in page["blocks"]:
                    for title in block.get("practice") or []:
                        self.assertIn(title,{t["title"] for t in lesson.problems})
            response=self.client.get(f"/api/course/searching/{lesson.chapter.slug}/{lesson.slug}/").json()
            self.assertTrue(response["lab"].startswith("search-"))
            self.assertNotIn("answer",response["questions"][0])
            self.assertNotIn("tests",response["problems"][0])

    def test_reimport(self):
        self.submit("visit")
        self.submit("complete")
        self.submit("bookmark",value=True)
        call_command("seed_searching")
        self.assertEqual(Chapter.objects.filter(module="searching").count(),2)
        self.assertEqual(LessonProgress.objects.get().lesson_id,self.lesson.pk)
        row=self.client.get("/api/course/searching/").json()["chapters"][0]
        self.assertEqual((row["progress"],row["mastery"]),(100,0))
        self.assertTrue(row["lessons"][0]["bookmarked"])
        self.assertTrue(row["lessons"][0]["current"])
        self.assertEqual(self.client.get("/api/course/").json()["chapters"],[])
        topic=next(t for t in self.client.get("/api/topics/").json() if t["id"]=="searching")
        self.assertEqual((topic["questions"],topic["progress"]),(90,25))
        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get("/api/course/searching/").json()["chapters"][0]["lessons"][0]["completed"])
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
        row=self.client.get("/api/course/searching/").json()["chapters"][0]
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


    def test_import_progress_and_revision(self):
        from .management.commands.seed_searching import original_searching
        Chapter.objects.filter(module="searching").update(module="temp")
        for meta,rows in original_searching():
            chapter=Chapter.objects.create(module="searching",**meta)
            for row in rows:
                old=Lesson.objects.create(chapter=chapter,**row)
                if old.slug=="scan" or chapter.slug=="binary-search":
                    LessonProgress.objects.create(user=self.student,lesson=old,best=1,completed=True,
                        bookmarked=True,solved=[task["id"] for task in old.problems])
        call_command("seed_searching")
        call_command("seed_searching")
        states=LessonProgress.objects.filter(lesson__chapter__module="searching")
        self.assertEqual(states.filter(completed=True).count(),3)
        self.assertEqual(states.filter(bookmarked=True).count(),4)
        self.assertEqual(sum(len(s.solved) for s in states),21)
        self.assertEqual(sum(s.best for s in states),11)
        self.assertFalse(self.student.activity_set.exists())
        task=self.lesson.problems[0]
        self.assertEqual(self.submit("solution",task=task["id"]).json()["code"],task["solution"])
        self.assertTrue(self.submit("revision",task=task["id"],value=True).json()["saved"])
        item=self.client.get("/api/course/searching/").json()["chapters"][0]["lessons"][0]
        self.assertEqual(item["revision"],[task["id"]])
        self.assertEqual(item["previousParts"],1)
        self.assertFalse(item["completed"])
