from django.db.models import ProtectedError, Q
from django.utils import timezone
from rest_framework import status, viewsets , mixins
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsInstructor, IsLearner
from courses.models import Category, Course, Enrollment, Lesson
from courses.permissions import IsCourseInstructor, IsLessonCourseInstructor
from courses.serializers import CategorySerializer, CourseSerializer, LessonSerializer, EnrollmentSerializer

class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer

    def get_queryset(self):
        qs = Course.objects.select_related("category", "instructor")
        if self.request.user.is_authenticated:
            return qs.filter(Q(status="published") | Q(instructor=self.request.user))
        return qs.filter(status="published")

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action == "create":
            return [IsInstructor()]
        return [IsInstructor(), IsCourseInstructor()]

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Cannot delete a course with enrollments. Unpublish it instead."},
                status=status.HTTP_409_CONFLICT,
            )



class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]



class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer

    def get_queryset(self):
        user = self.request.user
        now = timezone.now()

        enrolled_course_ids = Enrollment.objects.filter(
            Q(access_end_date__isnull=True) | Q(access_end_date__gt=now),
            user=user,
            access_start_date__lte=now,
        ).values("course_id")

        qs = Lesson.objects.select_related("course").filter(
            Q(course__instructor=user) | Q(course_id__in=enrolled_course_ids)
        )

        course_id = self.request.query_params.get("course")
        if course_id:
            return qs.filter(course_id=course_id) if course_id.isdigit() else qs.none()

        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        if self.action == "create":
            return [IsInstructor()]
        return [IsInstructor(), IsLessonCourseInstructor()]



class EnrollmentViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet):
    
    serializer_class = EnrollmentSerializer

    def get_queryset(self):
        return Enrollment.objects.select_related("course").filter(
            user=self.request.user
        )

    def get_permissions(self):
        if self.action == "create":
            return [IsLearner()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user,
            access_type="free",
            access_start_date=timezone.now(),
        )

