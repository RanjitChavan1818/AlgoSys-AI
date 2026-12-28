from collections import Counter
from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Chapter, Lesson, LessonProgress, User
from .course_runner import Monty,run_case


class CourseTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_course")
        cls.a=User.objects.create(username="one",email="one@example.org")
        cls.b=User.objects.create(username="two",email="two@example.org")
        cls.lesson=Lesson.objects.get(chapter__slug="loops",position=1)
        cls.url="/api/course/loops/"+cls.lesson.slug+"/"

    def setUp(self):
        self.client.force_authenticate(self.a)

    def post(self, action,**params):
        return self.client.post(self.url,dict(action=action,**params),format="json")

    def test_seed_is_repeatable_and_progress_is_private(self):
        self.assertEqual(self.client.get("/api/topics/").json()[0]["progress"],0)
        self.post("visit")
        self.post("bookmark",value=True)
        self.post("complete")
        self.post("complete")
        call_command("seed_course")
        self.assertEqual((Chapter.objects.count(),Lesson.objects.count()),(14,32))
        self.assertEqual(LessonProgress.objects.count(),1)
        data=self.client.get("/api/course/").json()["chapters"][5]
        self.assertEqual(data["progress"],50)
        self.assertEqual(data["mastery"],0)
        self.assertTrue(data["lessons"][0]["bookmarked"])
        self.assertEqual(self.client.get("/api/topics/").json()[0]["progress"],3)
        self.client.force_authenticate(self.b)
        self.assertEqual(self.client.get("/api/course/").json()["chapters"][5]["progress"],0)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code,401)

    def test_quiz(self):
        data=self.client.get(self.url).json()
        self.assertNotIn("answer",data["questions"][0])
        self.assertNotIn("tests",data["problems"][0])
        self.assertNotIn("solution",data["problems"][0])
        self.assertEqual(self.post("quiz",answers=[]).status_code,400)
        answers=[q["answer"] for q in self.lesson.questions]
        self.assertEqual(self.post("quiz",answers=answers).json()["score"],100)
        self.post("quiz",answers=[0 for q in answers])
        self.assertEqual(LessonProgress.objects.get().best,len(answers))
        self.assertFalse(LessonProgress.objects.get().completed)

    def test_hidden_and_boundary_cases(self):
        task=self.lesson.problems[0]
        def submit(code):
            return self.post("submit",language="Python",task=task["id"],code=code).json()
        self.assertFalse(submit('print("4 3 2 1")')["accepted"])
        self.assertFalse(submit('print(1/0)')["accepted"])
        self.assertTrue(submit(task["solution"])["accepted"])
        self.assertTrue(submit(task["solution"])["accepted"])
        self.assertEqual(LessonProgress.objects.get().solved,[task["id"]])

    def test_final(self):
        url="/api/course/final/"
        self.assertEqual(self.client.get(url).status_code,403)
        LessonProgress.objects.bulk_create([LessonProgress(user=self.a,lesson=l,completed=True)
                                            for l in Lesson.objects.all()])
        test=self.client.get(url).json()
        self.assertEqual(Counter(q["kind"] for q in test["questions"]),{"Concept":30,"Predict":10,"Debug":5})
        self.assertEqual(len(test["problems"]),5)
        self.assertEqual(test["problems"][2]["id"], "tile-the-floor")
        self.assertEqual(test["problems"][3]["id"], "recursive-search")
        self.assertEqual([p["id"] for p in test["problems"][:2]], ["classify-three-sides", "count-target-occurrences"])
        result=self.client.post(url,{"answers":[0]*45},format="json").json()
        self.assertEqual(len(result["analysis"]),14)
        self.assertEqual(result["total"],45)

    def test_introduction_refresh_preserves_work(self):
        lessons = Lesson.objects.filter(chapter__slug="introduction").order_by("position")
        self.assertEqual(lessons.count(), 4)
        progress = LessonProgress.objects.create(user=self.a, lesson=lessons.first(), completed=True)
        before = list(lessons.values("pk", "content", "questions", "problems"))
        for _ in range(2):
            call_command("seed_course", introduction_only=True)
        self.assertEqual(before, list(lessons.values("pk", "content", "questions", "problems")))
        progress.refresh_from_db()
        self.assertTrue(progress.completed)
        for lesson in lessons:
            content = lesson.content
            self.assertTrue(content["reading"]["blocks"])
            self.assertEqual(content["translations"]["output"], content["examples"][0]["output"])

    def test_variables_import_updates_readings_in_place(self):
        lessons = Lesson.objects.filter(chapter__slug="variables-data-types").order_by("position")
        self.assertEqual(list(lessons.values_list("title", flat=True)), [
            "Variables and Constants", "Data Types", "Type Conversion and Type Casting",
            "Variable Scope and Mutability",
        ])
        progress = LessonProgress.objects.create(user=self.a, lesson=lessons.first(),
                                                 completed=True, bookmarked=True)
        before = list(lessons.values("pk", "slug", "title", "content", "questions", "problems"))
        lessons.update(title="Previous title")
        for _ in range(2):
            call_command("seed_course", variables_only=True)
        self.assertEqual(before, list(lessons.values("pk", "slug", "title", "content", "questions", "problems")))
        progress.refresh_from_db()
        self.assertTrue(progress.completed and progress.bookmarked)
        with Monty(max_processes=1) as engine:
            for lesson in lessons:
                pages = self.client.get(f"/api/course/variables-data-types/{lesson.slug}/").json()["readings"]
                self.assertEqual(set(pages), {"Python", "Java", "C", "C++"})
                page = pages["Python"]
                result = run_case(engine, page["code"], "")
                self.assertEqual(result["exitCode"], 0, result)
                self.assertEqual(result["stdout"].strip(), page["output"])

    def test_operator_consolidation(self):
        from django.utils import timezone
        from .management.operators import GROUPS
        chapter = Chapter.objects.get(module="fundamentals", slug="operators")
        before = list(chapter.lessons.values("pk", "questions", "problems"))
        visited = timezone.now()
        for i, (keep, retire, _) in enumerate(GROUPS):
            target = chapter.lessons.get(slug=keep)
            old = chapter.lessons.create(slug=retire, title=retire, position=4-i, minutes=5,
                                         content={}, questions=target.questions[-2:], problems=target.problems[-1:])
            target.questions = target.questions[:-2]
            target.problems = target.problems[:-1]
            target.save()
            LessonProgress.objects.create(user=self.a, lesson=old, bookmarked=True, completed=i==0,
                                          visited=visited, best=1, solved=[old.problems[0]["id"]])
            LessonProgress.objects.create(user=self.b, lesson=old, completed=True)
            LessonProgress.objects.create(user=self.a, lesson=target, best=2, solved=[target.problems[0]["id"]])
        for _ in range(2):
            call_command("seed_course", operators_only=True)
        self.assertEqual(before, list(chapter.lessons.values("pk", "questions", "problems")))
        self.assertFalse(self.a.activity_set.exists())
        self.assertEqual(self.b.lessonprogress_set.filter(completed=True).count(), 2)
        outline = self.client.get("/api/course/").json()["chapters"][2]
        self.assertEqual(outline["progress"], 50)
        with Monty(max_processes=1) as engine:
            for lesson in chapter.lessons.all():
                p = self.a.lessonprogress_set.get(lesson=lesson)
                self.assertTrue(p.bookmarked)
                self.assertEqual((p.best, len(p.solved), p.visited), (3, 2, visited))
                page = lesson.content["readings"]["Python"]
                for block in [page, *page["blocks"]]:
                    if "output" in block:
                        result = run_case(engine, block.get("snippet", page["code"]), "")
                        self.assertEqual(result["stdout"].strip(), block["output"], result)

    def test_input_output_consolidation(self):
        from .management.input_output import SLUGS
        from django.utils import timezone
        chapter = Chapter.objects.get(module="fundamentals", slug="input-output")
        first = chapter.lessons.get()
        self.assertEqual(first.title, "Input and Output Basics")
        questions, problems = first.questions, first.problems
        visited = timezone.now()
        for i, slug in enumerate(SLUGS):
            lesson = first if not i else Lesson(chapter=chapter, slug=slug, title=slug,
                                                position=i+1, minutes=5, content={})
            lesson.questions = questions[i:i+1] if i < 3 else questions[i:]
            lesson.problems = problems[i:i+1] if i < 3 else problems[i:]
            lesson.save()
            LessonProgress.objects.create(user=self.a, lesson=lesson, completed=i==1, bookmarked=i==2,
                                          best=1, solved=[lesson.problems[0]["id"]], visited=visited if i==3 else None)
        LessonProgress.objects.create(user=self.b, lesson=lesson, bookmarked=True)
        for _ in range(2):
            call_command("seed_course", input_output_only=True)
        merged = chapter.lessons.get()
        self.assertEqual((merged.pk, merged.questions, merged.problems), (first.pk, questions, problems))
        state = self.a.lessonprogress_set.get()
        self.assertTrue(state.completed and state.bookmarked)
        self.assertEqual((state.best, len(state.solved), state.visited), (4, 4, visited))
        self.assertFalse(self.a.activity_set.exists())
        other = self.b.lessonprogress_set.get()
        self.assertTrue(other.bookmarked and not other.completed)
        self.assertEqual(self.client.get("/api/course/").json()["chapters"][3]["progress"], 100)
        page = merged.content["readings"]["Python"]
        with Monty(max_processes=1) as engine:
            for part in [page, *page["blocks"]]:
                if "stdin" in part:
                    result = run_case(engine, part.get("snippet", page["code"]), part["stdin"])
                    self.assertEqual(result["exitCode"], 0, result)
                    self.assertEqual(result["stdout"].rstrip("\n"), part["output"])

    def test_control_flow_merge(self):
        from .management.control_flow import GROUPS
        from django.utils import timezone
        visited = timezone.now()
        lessons = Lesson.objects.filter(chapter__slug__in=GROUPS, chapter__module="fundamentals")
        before = list(lessons.order_by("pk").values("pk", "questions", "problems"))
        self.assertEqual(len(before), 5)
        for slug, groups in GROUPS.items():
            for _, _, keys in groups:
                target = lessons.get(chapter__slug=slug, slug=keys[0])
                questions, problems = target.questions, target.problems
                for i, key in enumerate(keys):
                    src = target if not i else Lesson(chapter=target.chapter, slug=key, title=key,
                                                      position=i+5, minutes=1, content={})
                    end = i+1 if i+1 < len(keys) else None
                    src.questions, src.problems = questions[i:end], problems[i:end]
                    src.save()
                    LessonProgress.objects.create(user=self.a, lesson=src, completed=True,
                        bookmarked=i==1, best=1, solved=[src.problems[0]["id"]], visited=visited if i else None)
                    if i==1:
                        LessonProgress.objects.create(user=self.b, lesson=src, completed=True, bookmarked=True)
        for _ in range(2):
            call_command("seed_course", control_flow_only=True)
        self.assertEqual(before, list(lessons.order_by("pk").values("pk", "questions", "problems")))
        self.assertEqual(self.a.lessonprogress_set.filter(completed=True, bookmarked=True, visited=visited).count(), 5)
        self.assertEqual(self.b.lessonprogress_set.filter(completed=False, bookmarked=True).count(), 5)
        self.assertFalse(self.a.activity_set.exists() or self.b.activity_set.exists())
        for p in self.a.lessonprogress_set.all():
            self.assertEqual(p.best, len(p.lesson.content["aliases"])+1)
            self.assertEqual(len(p.solved), p.best)

    def test_control_flow_examples(self):
        with Monty(max_processes=1) as engine:
            for lesson in Lesson.objects.filter(chapter__slug__in=["conditions","loops","functions"]):
                page = lesson.content["readings"]["Python"]
                for part in [page, *page["blocks"]]:
                    if "output" in part:
                        result = run_case(engine, part.get("snippet", page["code"]), "")
                        self.assertEqual(result["exitCode"], 0, result)
                        self.assertEqual(result["stdout"].rstrip("\n"), part["output"])

    def test_math_migration(self):
        from .management.commands.seed_course import build
        from django.utils import timezone
        chapter = Chapter.objects.get(module="fundamentals", slug="mathematics")
        chapter.lessons.all().delete()
        old = [chapter.lessons.create(position=i, **row)
               for i, row in enumerate(build(legacy_math=True)[7][3], 1)]
        now = timezone.now()
        task = "print-gcd-and-lcm-of-n-and-12"
        LessonProgress.objects.create(user=self.a, lesson=old[0], completed=True, best=3)
        LessonProgress.objects.create(user=self.a, lesson=old[4], completed=True, bookmarked=True, best=5, visited=now)
        LessonProgress.objects.create(user=self.a, lesson=old[1], solved=[task])
        LessonProgress.objects.create(user=self.b, lesson=old[4], completed=True, bookmarked=True)
        for _ in range(2):
            call_command("seed_course", mathematics_only=True)
        self.assertEqual(list(chapter.lessons.values_list("pk", flat=True)), [old[i].pk for i in (0,1,3,2)])
        first = self.a.lessonprogress_set.get(lesson_id=old[0].pk)
        self.assertTrue(first.completed and first.bookmarked)
        self.assertEqual((first.visited, first.best, first.solved), (now, 8, [task]))
        self.assertFalse(self.a.lessonprogress_set.get(lesson_id=old[1].pk).solved)
        partial = self.b.lessonprogress_set.get()
        self.assertTrue(partial.bookmarked and not partial.completed)
        self.assertFalse(self.a.activity_set.exists() or self.b.activity_set.exists())
        data = self.client.get("/api/course/").json()["chapters"][7]
        self.assertEqual(data["progress"], 25)
        self.assertEqual(sum(x["tasks"] for x in data["lessons"]), 30)

    def test_math_programs(self):
        with Monty(max_processes=1) as engine:
            for lesson in Lesson.objects.filter(chapter__slug="mathematics"):
                page = lesson.content["readings"]["Python"]
                for part in [page, *page["blocks"]]:
                    if "output" in part:
                        result = run_case(engine, part.get("snippet",page["code"]), "")
                        self.assertEqual(result["exitCode"], 0, result)
                        self.assertEqual(result["stdout"].rstrip("\n"), part["output"])

    def test_pattern_recursion_import(self):
        from .management.commands.seed_course import build, PAIR_GROUPS
        from django.utils import timezone
        visited = timezone.now()
        old_ids = []
        for slug, _, _, rows in build(legacy_pairs=True):
            if slug not in PAIR_GROUPS:
                continue
            chapter = Chapter.objects.get(module="fundamentals", slug=slug)
            chapter.lessons.all().delete()
            for i, row in enumerate(rows):
                src = chapter.lessons.create(position=i+1, **row)
                if i % 2 == 0:
                    old_ids.append(src.pk)
                LessonProgress.objects.create(user=self.a, lesson=src, completed=True, bookmarked=bool(i%2),
                    best=1, solved=[src.problems[0]["id"]], visited=visited if i%2 else None)
                if i%2:
                    LessonProgress.objects.create(user=self.b, lesson=src, completed=True, bookmarked=True)
        for _ in range(2):
            call_command("seed_course", patterns_recursion_only=True)
        self.assertEqual(self.a.lessonprogress_set.filter(completed=True, bookmarked=True, best=2, visited=visited).count(),4)
        self.assertEqual(self.b.lessonprogress_set.filter(completed=False, bookmarked=True).count(),4)
        self.assertFalse(self.a.activity_set.exists() or self.b.activity_set.exists())
        for row in self.a.lessonprogress_set.all():
            self.assertIn(row.lesson_id,old_ids)
            self.assertEqual(len(row.solved),2)
        chapters = self.client.get("/api/course/").json()["chapters"][8:10]
        self.assertEqual([len(c["lessons"]) for c in chapters], [2,2])
        self.assertEqual([c["progress"] for c in chapters], [100,100])

    def test_pattern_recursion_programs(self):
        lessons = Lesson.objects.filter(chapter__slug__in=["patterns","recursion"]).order_by("chapter__position","position")
        with Monty(max_processes=1) as engine:
            for lesson,count in zip(lessons,[9,9,1,10],strict=True):
                pages=lesson.content["readings"]
                self.assertEqual(len(pages["Python"]["cases"]),count)
                for case in pages["Python"]["cases"]:
                    result = run_case(engine, case["code"], "")
                    self.assertEqual(result["exitCode"], 0, (case["key"],result))
                    self.assertEqual(result["stdout"].rstrip("\n"), case["output"], case["key"])

    def test_complexity_import(self):
        from .management.commands.seed_course import build
        from .management.complexity import GROUPS
        from django.utils import timezone
        now = timezone.now()
        for slug, _, _, rows in build(legacy_complexity=True):
            if slug not in GROUPS:
                continue
            chapter = Chapter.objects.get(module="fundamentals", slug=slug)
            chapter.lessons.all().delete()
            for i, row in enumerate(rows):
                src = chapter.lessons.create(position=i+1, **row)
                LessonProgress.objects.create(user=self.a, lesson=src, completed=True,
                    bookmarked=i>=2, best=2, solved=[src.problems[0]["id"]], visited=now if i>=2 else None)
                if i>=2:
                    LessonProgress.objects.create(user=self.b, lesson=src, completed=True, bookmarked=True)
        for _ in range(2):
            call_command("seed_course", complexity_only=True)
        self.assertEqual(self.a.lessonprogress_set.filter(completed=True, bookmarked=True, best=4, visited=now).count(),4)
        self.assertEqual(self.b.lessonprogress_set.filter(completed=False, bookmarked=True).count(),4)
        self.assertFalse(self.a.activity_set.exists() or self.b.activity_set.exists())
        for state in self.a.lessonprogress_set.all():
            self.assertEqual(len(state.solved),2)
        chapters = self.client.get("/api/course/").json()["chapters"][10:12]
        self.assertEqual([len(c["lessons"]) for c in chapters], [2,2])
        self.assertEqual([c["progress"] for c in chapters], [100,100])
        self.client.force_authenticate(self.b)
        for _ in range(2):
            self.client.post("/api/course/time-complexity/input-size-and-bounds/", {"action":"complete"},format="json")
        self.assertEqual(self.b.activity_set.filter(kind="course_lesson").count(),1)

    def test_complexity_programs(self):
        from .management.complexity import GROUPS
        lessons = Lesson.objects.filter(chapter__slug__in=GROUPS).order_by("chapter__position","position")
        with Monty(max_processes=1) as engine:
            for lesson,count in zip(lessons,[1,12,2,6],strict=True):
                pages=lesson.content["readings"]
                self.assertEqual(len(pages["Python"]["cases"]),count)
                for case in pages["Python"]["cases"]:
                    result = run_case(engine, case["code"], "")
                    self.assertEqual(result["exitCode"], 0, (case["key"],result))
                    self.assertEqual(result["stdout"].rstrip("\n"), case["output"], case["key"])

    def test_workshops_import(self):
        from .management.commands.seed_course import build
        from .management.workshops import GROUPS
        from django.utils import timezone
        now = timezone.now()
        for slug, _, _, rows in build(legacy_workshops=True):
            if slug not in GROUPS:
                continue
            chapter = Chapter.objects.get(module="fundamentals", slug=slug)
            chapter.lessons.all().delete()
            for i, row in enumerate(rows):
                src = chapter.lessons.create(position=i+1, **row)
                LessonProgress.objects.create(user=self.a, lesson=src, completed=True,
                    bookmarked=i in (1,3) if slug=="debugging" else i>=2, best=2, solved=[src.problems[0]["id"]], visited=now)
                if i in ((1,3) if slug=="debugging" else (2,3)):
                    LessonProgress.objects.create(user=self.b, lesson=src, completed=True, bookmarked=True)
        for _ in range(2):
            call_command("seed_course", workshops_only=True)
        self.assertEqual(self.a.lessonprogress_set.filter(completed=True, bookmarked=True, best=4, visited=now).count(),4)
        self.assertEqual(self.b.lessonprogress_set.filter(completed=False, bookmarked=True).count(),4)
        self.assertFalse(self.a.activity_set.exists() or self.b.activity_set.exists())
        for state in self.a.lessonprogress_set.all():
            self.assertEqual(len(state.solved),2)
        chapters = self.client.get("/api/course/").json()["chapters"][12:14]
        self.assertEqual([len(c["lessons"]) for c in chapters], [2,2])
        self.assertEqual([c["progress"] for c in chapters], [100,100])
        self.client.force_authenticate(self.b)
        for _ in range(2):
            self.client.post("/api/course/problem-solving/contracts-and-decomposition/", {"action":"complete"},format="json")
        self.assertEqual(self.b.activity_set.filter(kind="course_lesson").count(),1)

    def test_workshops_programs(self):
        from .management.workshops import GROUPS
        lessons = Lesson.objects.filter(chapter__slug__in=GROUPS).order_by("chapter__position","position")
        with Monty(max_processes=1) as engine:
            for lesson,count in zip(lessons,[2,4,7,2],strict=True):
                pages=lesson.content["readings"]
                self.assertEqual(len(pages["Python"]["cases"]),count)
                for case in pages["Python"]["cases"]:
                    result = run_case(engine, case["code"], "")
                    self.assertEqual(result["exitCode"], 0, (case["key"],result))
                    self.assertEqual(result["stdout"].rstrip("\n"), case["output"], case["key"])

    def test_workshop_results(self):
        lesson=Lesson.objects.get(slug="classifying-errors")
        task=lesson.problems[0]
        for code, accepted, visible in [('print(10)',False,True),('print(1/0)',False,False),(task["solution"],True,True)]:
            result=self.client.post("/api/course/debugging/classifying-errors/",
                dict(action="submit",language="Python",task=task["id"],code=code),format="json").json()
            self.assertEqual(result["accepted"],accepted)
            self.assertEqual(len(result["visible"]),1)
            self.assertEqual(result["visible"][0]["passed"],visible)
            self.assertEqual(result["visible"][0]["input"],task["sample"]["input"])
            self.assertEqual(result["visible"][0]["exitCode"],int(not visible))

    def test_workshop_boundary(self):
        task = Lesson.objects.get(slug="assertions-and-test-design").problems[0]
        for code, correct in [("print(int(input()) > 18)", False), (task["solution"], True)]:
            result = self.client.post("/api/course/debugging/assertions-and-test-design/",
                dict(action="submit", language="Python", task=task["id"], code=code), format="json").json()
            self.assertTrue(result["visible"][0]["passed"])
            self.assertEqual(result["accepted"], correct)
            self.assertEqual(result["total"] - result["passed"], int(not correct))

    def test_all_sources(self):
        with Monty(max_processes=1) as engine:
            for lesson in Lesson.objects.all():
                for example in lesson.content["examples"]:
                    self.assertTrue(example["steps"])
                    result=run_case(engine,example["code"],example["stdin"])
                    self.assertEqual(result["exitCode"],0,result)
                    self.assertEqual(result["stdout"].rstrip(),example["output"])
                for task in lesson.problems:
                    self.assertGreaterEqual(len(task["tests"]),5)
                    for case in [task["sample"],*task["tests"]]:
                        result=run_case(engine,task["solution"],case["input"])
                        self.assertEqual(result["exitCode"],0,result)
                        self.assertEqual(result["stdout"].rstrip(),case["output"])

