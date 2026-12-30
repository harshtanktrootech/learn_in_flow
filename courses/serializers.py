from pathlib import Path
from rest_framework import serializers

from courses.models import Category, Course, Lesson


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
        ]


class CourseSerializer(serializers.ModelSerializer):

    class Meta:
        model = Course
        fields = [
            "id",
            "category",
            "instructor",
            "name",
            "thumbnail_photo",
            "description",
            "course_type",
            "status",
            "created",
            "modified",
        ]
        
        read_only_fields = [
            "instructor",
        ]


class LessonSerializer(serializers.ModelSerializer):

    class Meta:
        model = Lesson
        fields = [
            "id",
            "course",
            "title",
            "description",
            "content_type",
            "content_file",
            "lesson_order",
            "created",
            "modified",
        ]
        extra_kwargs = {
            "lesson_order": {"min_value": 1},
        }

    def validate_course(self, course):
        user = self.context["request"].user
        if course.instructor_id != user.id:
            raise serializers.ValidationError(
                "You can only add lessons to your own courses."
            )
        return course

    def validate(self, attrs):
        content_type = attrs.get(
            "content_type",
            getattr(self.instance, "content_type", None),
        )
        content_file = attrs.get(
            "content_file",
            getattr(self.instance, "content_file", None),
        )

        if content_file and content_type in Lesson.ALLOWED_EXTENSIONS:
            extension = Path(content_file.name).suffix.lower()
            allowed_extensions = Lesson.ALLOWED_EXTENSIONS[content_type]

            if extension not in allowed_extensions:
                raise serializers.ValidationError({
                    "content_file": (
                        f"Invalid file type for {content_type}. "
                        f"Allowed types: {', '.join(sorted(allowed_extensions))}"
                    )
                })

        return attrs