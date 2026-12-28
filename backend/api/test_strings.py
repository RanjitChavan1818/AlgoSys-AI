from collections import Counter
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APITestCase
from .course_runner import Monty, run_case
from .models import Chapter, Lesson, LessonProgress, User


class StringCourseTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_strings")
        cls.student = User.objects.create(username="strings-a",email="a@example.org")
        cls.other = User.objects.create(username="strings-b",email="b@example.org")
        cls.lessons = Lesson.objects.filter(chapter__module="strings")
        cls.lesson = cls.lessons.get(chapter__slug="fundamentals",position=1)
        cls.path = "/api/course/strings/fundamentals/"+cls.lesson.slug+"/"

    def setUp(self):
        cache.clear()
        self.client.force_authenticate(self.student)

    def submit(self, action, **kwargs):
        return self.client.post(self.path,dict(action=action,**kwargs),format="json")

    def test_catalog(self):
        rows=self.client.get("/api/course/strings/").json()["chapters"]
        self.assertEqual(len(rows),3)
        self.assertEqual([len(r["lessons"]) for r in rows],[1,1,1])
        self.assertEqual([sum(l["tasks"] for l in r["lessons"]) for r in rows],[6,13,31])
        self.assertEqual(Counter(q["kind"] for l in self.lessons for q in l.questions),
                         {"Concept":70,"Predict":5,"Dry run":10,"Analysis":10})
        self.assertEqual(len({q["title"] for l in self.lessons for q in l.questions}),95)
        self.assertEqual(len({p["id"] for l in self.lessons for p in l.problems}),50)
        for lesson in self.lessons:
            response=self.client.get(f"/api/course/strings/{lesson.chapter.slug}/{lesson.slug}/").json()
            self.assertTrue(response["lab"].startswith("str-"))
            self.assertNotIn("answer",response["questions"][0])
            self.assertNotIn("tests",response["problems"][0])

    def test_reimport(self):
        self.submit("visit")
        self.submit("complete")
        self.submit("bookmark",value=True)
        call_command("seed_strings")
        self.assertEqual(Chapter.objects.filter(module="strings").count(),3)
        self.assertEqual(LessonProgress.objects.get().lesson_id,self.lesson.pk)
        row=self.client.get("/api/course/strings/").json()["chapters"][0]
        self.assertEqual((row["progress"],row["mastery"]),(100,0))
        self.assertTrue(row["lessons"][0]["bookmarked"])
        self.assertTrue(row["lessons"][0]["current"])
        self.assertEqual(self.client.get("/api/course/").json()["chapters"],[])
        topic=next(t for t in self.client.get("/api/topics/").json() if t["id"]=="strings")
        self.assertEqual((topic["questions"],topic["progress"]),(145,33))
        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get("/api/course/strings/").json()["chapters"][0]["lessons"][0]["completed"])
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
        row=self.client.get("/api/course/strings/").json()["chapters"][0]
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


    def test_practice_revision_and_solution(self):
        task=self.lesson.problems[0]
        key=task["id"]
        for _ in range(2):
            self.assertTrue(self.submit("revision",task=key,value=True).json()["saved"])
        self.assertEqual(self.student.activity_set.filter(kind="string_revision").count(),1)
        self.assertEqual(self.submit("solution",task=key).json()["code"],task["solution"])
        self.assertEqual(self.submit("solution",task="not-in-lesson").status_code,404)
        self.assertFalse(LessonProgress.objects.exists())
        def first():
            return self.client.get("/api/course/strings/").json()["chapters"][0]["lessons"][0]
        self.assertEqual(first()["revision"],[key])
        self.client.force_authenticate(self.other)
        self.assertEqual(first()["revision"],[])
        self.client.force_authenticate(self.student)
        wrong=self.submit("submit",task=key,language="Python",code="print('Hello')").json()
        self.assertFalse(wrong["accepted"])
        self.assertTrue(wrong["visible"][0]["passed"])
        self.assertEqual(len(wrong["visible"]),1)
        self.assertFalse(first()["solved"])
        self.submit("submit",task=key,language="Python",code=task["solution"])
        self.submit("revision",task=key,value=False)
        self.assertEqual(first()["solved"],[key])
        self.assertEqual(first()["revision"],[])
        self.assertFalse(first()["completed"])

    def test_legacy_import(self):
        from .management.commands.seed_strings import original_strings
        Chapter.objects.filter(module="strings").update(module="temporary")
        for meta,rows in original_strings():
            ch=Chapter.objects.create(module="strings",**meta)
            for row in rows:
                old=ch.lessons.create(**row)
                LessonProgress.objects.create(lesson=old,user=self.student,completed=True,best=1)
                if row["position"]==1:
                    LessonProgress.objects.create(lesson=old,user=self.other,completed=True,bookmarked=True,
                                                  solved=[old.problems[0]["id"]],best=1)
        for _ in range(2):
            call_command("seed_strings")
        self.assertEqual(Lesson.objects.filter(chapter__module="strings-v1").count(),21)
        self.assertEqual(self.student.lessonprogress_set.filter(lesson__chapter__module="strings",completed=True).count(),3)
        self.assertFalse(self.student.activity_set.exists())
        self.client.force_authenticate(self.other)
        topics=self.client.get("/api/course/strings/").json()["chapters"]
        rows=[t["lessons"][0] for t in topics]
        self.assertEqual(len(set(a for r in rows for a in r["aliases"])),21)
        self.assertEqual(sum(len(r["solved"]) for r in rows),3)
        self.assertEqual(sum(r["previousParts"] for r in rows),3)
        self.assertTrue(all(not r["completed"] for r in rows))
        self.assertEqual(sum(r["best"] or 0 for r in rows),3)
        self.assertTrue(rows[0]["bookmarked"])
        self.assertFalse(self.other.activity_set.exists())
