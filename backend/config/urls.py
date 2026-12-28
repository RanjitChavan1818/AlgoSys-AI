from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.urls import path
from django.contrib import admin
from api import course, code_mentor, adaptive
from api.agent import activities
from rest_framework_simplejwt.views import TokenRefreshView

from api import practice, developer, auth, views, ai, chat, learning_memory


@require_GET
def health(request):
    return JsonResponse({"status": "ok", "service": "AlgoSys API"})


urlpatterns = [
    path("api/health/", health),
    path("api/ai/adaptive/",adaptive.AdaptiveView.as_view()),
    path("api/ai/code-mentor/",code_mentor.Mentor.as_view()),
    path("api/ai/code-mentor/<int:pk>/",code_mentor.Mentor.as_view()),
    path("api/ai/code-mentor/handoff/",code_mentor.Handoff.as_view()),
    path("api/ai/activities/<int:pk>/", activities.Action.as_view()),
    path("api/ai/plans/", activities.Plans.as_view()),
    path("api/ai/plans/<int:pk>/", activities.Plans.as_view()),
    path("api/ai/memory/", learning_memory.Memory.as_view()),
    path("api/ai/memory/<slug:category>/", learning_memory.Memory.as_view()),
    path("api/ai/tutor/", ai.Assistant.as_view(), {"task":"tutor"}),
    path("api/ai/conversations/", chat.Conversations.as_view()),
    path("api/ai/conversations/<uuid:pk>/", chat.Conversation.as_view()),
    path("admin/", admin.site.urls),
    path("api/course/arrays/", course.overview, {"module":"arrays"}),
    path("api/course/arrays/<slug:chapter>/<slug:slug>/", course.detail, {"module":"arrays"}),
    path("api/course/strings/", course.overview, {"module":"strings"}),
    path("api/course/strings/<slug:chapter>/<slug:slug>/", course.detail, {"module":"strings"}),
    path("api/course/searching/", course.overview, {"module":"searching"}),
    path("api/course/searching/<slug:chapter>/<slug:slug>/", course.detail, {"module":"searching"}),
    path("api/course/sorting/", course.overview, {"module":"sorting"}),
    path("api/course/sorting/<slug:chapter>/<slug:slug>/", course.detail, {"module":"sorting"}),
    path("api/course/linked-lists/", course.overview, {"module":"linked-lists"}),
    path("api/course/linked-lists/<slug:chapter>/<slug:slug>/", course.detail, {"module":"linked-lists"}),
    path("api/course/dp/", course.overview, {"module":"dp"}),
    path("api/course/dp/<slug:chapter>/<slug:slug>/", course.detail, {"module":"dp"}),
    path("api/course/hashing/", course.overview, {"module":"hashing"}),
    path("api/course/hashing/<slug:chapter>/<slug:slug>/", course.detail, {"module":"hashing"}),
    path("api/course/graphs/", course.overview, {"module":"graphs"}),
    path("api/course/graphs/<slug:chapter>/<slug:slug>/", course.detail, {"module":"graphs"}),
    path("api/course/trees/", course.overview, {"module":"trees"}),
    path("api/course/trees/<slug:chapter>/<slug:slug>/", course.detail, {"module":"trees"}),
    path("api/course/queue/", course.overview, {"module":"queue"}),
    path("api/course/queue/<slug:chapter>/<slug:slug>/", course.detail, {"module":"queue"}),
    path("api/course/stack/", course.overview, {"module":"stack"}),
    path("api/course/stack/<slug:chapter>/<slug:slug>/", course.detail, {"module":"stack"}),
    path("api/course/", course.overview),
    path("api/course/final/", course.final),
    path("api/course/<slug:chapter>/<slug:slug>/", course.detail),
    path("api/auth/verify-email-otp/", auth.Codes.as_view(operation="verify", purpose="EMAIL_VERIFICATION")),
    path("api/auth/resend-verification-otp/", auth.Codes.as_view(operation="resend", purpose="EMAIL_VERIFICATION")),
    path("api/auth/forgot-password/", auth.Codes.as_view(operation="send", purpose="PASSWORD_RESET")),
    path("api/auth/verify-reset-otp/", auth.Codes.as_view(operation="verify", purpose="PASSWORD_RESET")),
    path("api/auth/resend-reset-otp/", auth.Codes.as_view(operation="resend", purpose="PASSWORD_RESET")),
    path("api/auth/reset-password/", auth.Codes.as_view(operation="reset", purpose="PASSWORD_RESET")),
    path("api/auth/otp-status/", auth.Codes.as_view(operation="status", purpose="EMAIL_VERIFICATION")),
    path("api/auth/register/", auth.Register.as_view()),
    path("api/auth/verify-email/<str:token>/", auth.verify),
    path("api/auth/token/", auth.Login.as_view()),
    path("api/auth/token/refresh/", TokenRefreshView.as_view()),
    path("api/users/me/summary/", developer.Summary.as_view()),
    path("api/users/me/email/", developer.EmailChange.as_view()),
    path("api/users/me/media/<str:kind>/", developer.Picture.as_view()),
    path("api/profiles/<slug:handle>/", developer.Public.as_view()),
    path("api/profiles/<slug:handle>/media/<str:kind>/", developer.PublicImage.as_view()),
    path("api/users/me/", auth.Me.as_view()),
    path("api/dashboard/", views.overview, {"page": "dashboard"}),
    path("api/progress/", views.overview, {"page": "progress"}),
    path("api/assessments/<str:key>/results/", views.results),
    path("api/problems/<str:key>/submissions/", practice.history),
    path("api/problems/<str:key>/run/", practice.judge, {"submit": False}),
    path("api/problems/<str:key>/submit/", practice.judge, {"submit": True}),
    path("api/ai/roadmap/", views.overview, {"page": "roadmap"}),
    path("api/ai/quizzes/<int:pk>/complete/", ai.FinishQuiz.as_view()),
]
for kind in ("topics", "assessments", "problems"):
    urlpatterns.append(path(f"api/{kind}/", views.listing, {"kind": kind}))
    if kind != "problems":
        urlpatterns.append(path(f"api/{kind}/<str:key>/complete/", views.complete, {"kind": kind}))
for task in ai.instructions:
    urlpatterns.append(path(f"api/ai/{task}/", ai.Assistant.as_view(), {"task": task}))

for action in ("send", "regenerate", "stop", "clear"):
    view = chat.Send if action in ("send", "regenerate") else chat.Control
    urlpatterns.append(path(f"api/ai/conversations/<uuid:pk>/{action}/", view.as_view(), {"action":action}))
