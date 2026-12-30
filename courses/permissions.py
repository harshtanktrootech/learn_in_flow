from rest_framework.permissions import BasePermission


class IsCourseInstructor(BasePermission):
    message = "You can only modify your own courses."

    def has_object_permission(self, request, view, obj):
        return obj.instructor_id == request.user.id
