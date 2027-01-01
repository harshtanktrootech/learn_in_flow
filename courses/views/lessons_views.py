from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.permissions import instructor_required
from courses.forms import LessonForm
from courses.models import Course, Lesson


@instructor_required
def lesson_create(request, course_id):
    
    course = get_object_or_404(Course, id=course_id, instructor=request.user)
    lesson = Lesson(course=course)

    if request.method == "POST":
        form = LessonForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, "Lesson added.")
            return redirect("course_detail", course_id=course.id)
    else:
        form = LessonForm(instance=lesson)

    return render(
        request,
        "courses/lesson_form.html",
        {"form": form, "course": course},
    )


@instructor_required
def lesson_edit(request, course_id, lesson_id):
    
    lesson = get_object_or_404(
        Lesson.objects.select_related("course"),
        id=lesson_id,
        course_id=course_id,
        course__instructor=request.user,
    )
    course = lesson.course

    if request.method == "POST":
        form = LessonForm(request.POST, request.FILES, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, "Lesson updated.")
            return redirect("course_detail", course_id=course.id)
    else:
        form = LessonForm(instance=lesson)

    return render(
        request,
        "courses/lesson_form.html",
        {"form": form, "course": course, "lesson": lesson},
    )


@instructor_required
def lesson_delete(request, course_id, lesson_id):
    lesson = get_object_or_404(
        Lesson.objects.select_related("course"),
        id=lesson_id,
        course_id=course_id,
        course__instructor=request.user,
    )

    if request.method == "POST":
        lesson.delete()
        messages.success(request, "Lesson deleted.")
        return redirect("course_detail", course_id=course_id)

    return render(
        request,
        "courses/lesson_confirm_delete.html",
        {"lesson": lesson},
    )