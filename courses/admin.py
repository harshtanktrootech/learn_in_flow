from django.contrib import admin
from .models import Category, Course, Lesson, Enrollment, LessonProgress


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "created", "modified")
    search_fields = ("name",)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "instructor",
        "category",
        "course_type",
        "status",
        "created",
        "modified",
    )

    list_filter = (
        "category",
        "course_type",
        "status",
    )

    search_fields = (
        "name",
        "instructor__username",
        "category__name",
    )


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "course",
        "title",
        "content_type",
        "lesson_order",
        "created",
        "modified",
    )

    list_filter = (
        "content_type",
    )

    search_fields = (
        "title",
        "course__name",
    )


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "course",
        "access_type",
        "access_start_date",
        "access_end_date",
        "completed_at",
        "created",
        "modified",
    )

    list_filter = (
        "access_type",
    )

    search_fields = (
        "user__username",
        "course__name",
    )

    list_select_related = (
        "user",
        "course",
    )


@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "enrollment",
        "lesson",
        "is_completed",
        "completed_at",
        "created",
        "modified",
    )

    list_filter = (
        "is_completed",
    )

    search_fields = (
        "enrollment__user__username",
        "enrollment__course__name",
        "lesson__title",
    )

    list_select_related = (
        "enrollment",
        "lesson",
    )