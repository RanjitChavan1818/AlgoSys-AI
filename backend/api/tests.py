from unittest.mock import patch

from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from .models import User


class Accounts(APITestCase):
    @override_settings(EMAIL_HOST="", EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend")
    def test_missing_email_configuration(self):
        response = self.client.post("/api/auth/register/", self.data, format="json")
        self.assertEqual(response.status_code, 503)
        self.assertFalse(User.objects.exists())

    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True)
        self.data = dict(name="Learner", email="Person@example.org", password="test123456")

    def test_learning(self):
        self.client.force_authenticate(User.objects.create(username="a", email="a@example.org"))
        for path in ["dashboard", "progress", "ai/roadmap", "topics", "problems"]:
            self.assertEqual(self.client.get(f"/api/{path}/").status_code, 200)
        quiz = self.client.get("/api/assessments/").json()[0]
        base = "/api/assessments/" + quiz["id"]
        answers = {q["id"]: q["answer"] for q in quiz["questions"]}
        self.client.post(base + "/complete/", {"answers": answers}, format="json")
        self.assertEqual(self.client.get(base + "/results/").json()["score"], 100)
        self.client.force_authenticate(User.objects.create(username="b", email="b@example.org"))
        self.assertIsNone(self.client.get(base + "/results/").json())

    @patch.dict("os.environ", LOVABLE_API_KEY="test")
    @patch("api.ai.generate")
    def test_quiz(self, generate):
        self.client.force_authenticate(User.objects.create(username="a", email="a@example.org"))
        generate.return_value = {"questions": [dict(question="Q", answer=0,
            options=list("abcd"), explanation="A")] * 3}
        quiz = self.client.post("/api/ai/quizzes/", dict(topic="DSA", difficulty="Easy", count=3)).json()
        url = f"/api/ai/quizzes/{quiz['id']}/complete/"
        for answers in [{"1": 0}, {}]:
            self.assertEqual(self.client.post(url, {"answers": answers}, format="json").json()["correct"], 1)
