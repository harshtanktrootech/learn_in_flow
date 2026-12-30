from django.db.models import Q
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from accounts.permissions import IsInstructor
from courses.models import Course
from courses.permissions import IsCourseInstructor
from courses.serializers import CourseSerializer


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