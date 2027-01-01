from django.contrib import messages
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, UpdateView

from accounts.permissions import instructor_required
from courses.forms import CourseForm
from courses.models import Course, Enrollment


def course_list(request):
    courses = Course.objects.select_related("category", "instructor").order_by("-created")

    if request.user.is_authenticated:
        courses = courses.filter(Q(status="published") | Q(instructor=request.user))
    else:
        courses = courses.filter(status="published")

    return render(request, "courses/course_list.html", {"courses": courses})


def course_detail(request, course_id):
    courses = Course.objects.select_related("category", "instructor")

    if request.user.is_authenticated:
        courses = courses.filter(Q(status="published") | Q(instructor=request.user))
    else:
        courses = courses.filter(status="published")

    course = get_object_or_404(courses, id=course_id)
    lessons = course.lessons.all()
    is_owner = request.user.is_authenticated and course.instructor_id == request.user.id
    now = timezone.now()
    is_enrolled = False
    if request.user.is_authenticated and not is_owner:
        is_enrolled = Enrollment.objects.filter(
            Q(access_end_date__isnull=True) | Q(access_end_date__gt=now),
            course=course,
            user=request.user,
            access_start_date__lte=now,
        ).exists()

    can_access_lessons = is_owner or is_enrolled

    return render(
        request,
        "courses/course_detail.html",
        {
            "course": course,
            "lessons": lessons,
            "is_owner": is_owner,
            "is_enrolled": is_enrolled,
            "can_access_lessons": can_access_lessons,
        },
    )


@method_decorator(instructor_required, name="dispatch")
class CourseCreateView(CreateView):
    model = Course
    form_class = CourseForm
    template_name = "courses/course_form.html"

    def form_valid(self, form):
        form.instance.instructor = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, "Course created as draft.")
        return response

    def get_success_url(self):
        return reverse("course_detail", kwargs={"course_id": self.object.id})


@method_decorator(instructor_required, name="dispatch")
class CourseUpdateView(UpdateView):
    model = Course
    form_class = CourseForm
    template_name = "courses/course_form.html"
    pk_url_kwarg = "course_id"

    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Course updated.")
        return response

    def get_success_url(self):
        return reverse("course_detail", kwargs={"course_id": self.object.id})


@instructor_required
@require_POST
def course_toggle_status(request, course_id):
    course = get_object_or_404(Course, id=course_id, instructor=request.user)

    if course.status == "published":
        course.status = "unpublished"
        course.save()
        messages.success(request, "Course unpublished.")
    else:
        if not course.lessons.exists():
            messages.error(request, "Add at least one lesson before publishing.")
            return redirect("course_detail", course_id=course.id)
        course.status = "published"
        course.save()
        messages.success(request, "Course published.")

    return redirect("course_detail", course_id=course.id)


@instructor_required
def course_delete(request, course_id):
    course = get_object_or_404(Course, id=course_id, instructor=request.user)

    if request.method == "POST":
        try:
            course.delete()
            messages.success(request, "Course deleted.")
            return redirect("course_list")
        except ProtectedError:
            messages.error(
                request,
                "Cannot delete a course with enrollments. Unpublish it instead.",
            )
            return redirect("course_detail", course_id=course.id)

    return render(request, "courses/course_confirm_delete.html", {"course": course})