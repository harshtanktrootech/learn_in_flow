from rest_framework import serializers

from courses.models import Category, Course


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