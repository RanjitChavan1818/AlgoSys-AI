from django.contrib import admin
from .models import Chapter, Lesson


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ("title", "module", "position", "level")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "chapter", "position", "minutes")
    list_filter = ("chapter",)
    search_fields = ("title",)

