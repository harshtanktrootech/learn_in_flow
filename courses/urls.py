from django.urls import path

from courses.views import course_views, lessons_views

urlpatterns = [
    path("", course_views.course_list, name="course_list"),
    path("create/", course_views.CourseCreateView.as_view(), name="course_create"),
    path("<int:course_id>/", course_views.course_detail, name="course_detail"),
    path("<int:course_id>/edit/", course_views.CourseUpdateView.as_view(), name="course_edit"),
    path("<int:course_id>/toggle-status/", course_views.course_toggle_status, name="course_toggle_status"),
    path("<int:course_id>/delete/", course_views.course_delete, name="course_delete"),

    path("<int:course_id>/lessons/create/", lessons_views.lesson_create, name="lesson_create"),
    path("<int:course_id>/lessons/<int:lesson_id>/edit/", lessons_views.lesson_edit, name="lesson_edit"),
    path("<int:course_id>/lessons/<int:lesson_id>/delete/", lessons_views.lesson_delete, name="lesson_delete"),
]