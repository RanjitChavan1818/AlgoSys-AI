from collections import Counter
from django.core.cache import cache
from django.core.management import call_command
from rest_framework.test import APITestCase
from .course_runner import Monty, run_case
from .models import Chapter, Lesson, LessonProgress, User


class ArrayCourseTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_arrays")
        cls.student = User.objects.create(username="arrays-a",email="a@example.org")
        cls.other = User.objects.create(username="arrays-b",email="b@example.org")
        cls.lessons = Lesson.objects.filter(chapter__module="arrays")
        cls.lesson = cls.lessons.get(chapter__slug="introduction",position=1)
        cls.path = "/api/course/arrays/introduction/"+cls.lesson.slug+"/"

    def setUp(self):
        cache.clear()
        self.client.force_authenticate(self.student)

    def submit(self, action, **kwargs):
        return self.client.post(self.path,dict(action=action,**kwargs),format="json")

    def test_coverage(self):
        rows = self.client.get("/api/course/arrays/").json()["chapters"]
        self.assertEqual(len(rows),9)
        self.assertEqual(self.lessons.count(),16)
        self.assertEqual(Counter(p["difficulty"] for l in self.lessons for p in l.problems),
                         {"Easy":33,"Medium":34,"Hard":15})
        self.assertEqual(Counter(q["kind"] for l in self.lessons for q in l.questions),
                         {"Concept":100,"Predict":30,"Complexity":20})
        self.assertEqual(len({p["id"] for l in self.lessons for p in l.problems}),82)
        for row in rows:
            self.assertEqual(row["progress"],0)
            for l in row["lessons"]:
                url=f"/api/course/arrays/{row['slug']}/{l['slug']}/"
                detail=self.client.get(url).json()
                self.assertTrue(detail["theory"] and detail["readings"] and detail["lab"])
                self.assertEqual(len(detail["questions"]),l["questions"])
                self.assertEqual(len(detail["problems"]),l["tasks"])
                self.assertTrue(l["tasks"])
                self.assertNotIn("answer",detail["questions"][0])
                self.assertNotIn("tests",detail["problems"][0])
                self.assertNotIn("solution",detail["problems"][0])

    def test_isolation_and_reimport(self):
        self.assertEqual(self.client.get(self.path.replace("/arrays/","/")).status_code,404)
        self.assertEqual(self.client.post("/api/topics/arrays/complete/").status_code,400)
        self.submit("visit")
        self.submit("complete")
        self.submit("bookmark",value=True)
        call_command("seed_arrays")
        self.assertEqual(Chapter.objects.filter(module="arrays").count(),9)
        self.assertEqual(LessonProgress.objects.get().lesson_id,self.lesson.pk)
        row=self.client.get("/api/course/arrays/").json()["chapters"][0]
        self.assertEqual((row["progress"],row["mastery"]),(50,0))
        self.assertTrue(row["lessons"][0]["bookmarked"])
        self.assertTrue(row["lessons"][0]["current"])
        self.assertEqual(self.client.get("/api/course/").json()["chapters"],[])
        topic=next(t for t in self.client.get("/api/topics/").json() if t["id"]=="arrays")
        self.assertTrue(topic["started"])
        self.assertEqual((topic["lessonCount"],topic["taskCount"]),(16,82))
        self.assertEqual((topic["questions"],topic["progress"]),(232,6))
        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get("/api/course/arrays/").json()["chapters"][0]["lessons"][0]["completed"])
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
        row=self.client.get("/api/course/arrays/").json()["chapters"][0]
        self.assertGreater(row["mastery"],0)
        self.assertEqual(row["progress"],0)
        self.assertEqual(self.client.get("/api/users/me/").json()["xp"],0)

    def test_all_examples_and_hidden_cases(self):
        with Monty(max_processes=1) as runner:
            for lesson in self.lessons:
                for page in [lesson.content["readings"]["Python"]]:
                    result=run_case(runner,page["code"],"")
                    self.assertEqual(result["stdout"].rstrip(),page["output"],lesson.slug)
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


    def test_archive_and_partial_progress(self):
        from .management.commands.seed_arrays import original_arrays
        Chapter.objects.filter(module="arrays").update(module="temporary")
        for meta,rows in original_arrays():
            ch=Chapter.objects.create(module="arrays",**meta)
            for row in rows:
                lesson=ch.lessons.create(**row)
                if ch.position==1:
                    LessonProgress.objects.create(user=self.student,lesson=lesson,completed=True,best=1)
                    if lesson.position==2:
                        LessonProgress.objects.create(user=self.other,lesson=lesson,completed=True,
                            bookmarked=True,solved=[lesson.problems[0]["id"]])
        for _ in range(2):
            call_command("seed_arrays")
        self.assertEqual(Lesson.objects.filter(chapter__module="arrays-v1").count(),48)
        self.assertEqual(LessonProgress.objects.filter(lesson__chapter__module="arrays-v1").count(),4)
        self.assertFalse(self.student.activity_set.exists())
        self.assertEqual(self.client.get("/api/course/arrays/").json()["chapters"][0]["progress"],50)
        self.client.force_authenticate(self.other)
        first=self.client.get("/api/course/arrays/").json()["chapters"][0]["lessons"][0]
        self.assertFalse(first["completed"])
        self.assertEqual(first["previousParts"],1)
        self.assertTrue(first["bookmarked"])
        self.assertEqual(len(first["solved"]),1)
        self.assertIn("introduction/addresses-and-locality",first["aliases"])

    def test_bank(self):
        lessons=list(self.lessons)
        aliases=[a for l in lessons for a in l.content["aliases"]]
        self.assertEqual(len(set(aliases)),48)
        titles=[q["title"] for l in lessons for q in l.questions]
        self.assertEqual(len(set(titles)),len(titles))
        for lesson in lessons:
            for task in lesson.problems:
                self.assertTrue(any(c["output"]!=task["sample"]["output"] for c in task["tests"]))
                self.assertTrue(all(task[k] for k in ("statement","bounds","hint","solution")))
            for q in lesson.questions:
                self.assertTrue(q["reason"])
                self.assertLess(q["answer"],len(q["options"]))
