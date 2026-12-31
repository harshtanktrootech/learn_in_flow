from django import forms

from courses.models import Course, Lesson


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            "category",
            "name",
            "thumbnail_photo",
            "description",
            "course_type",
        ]


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = [
            "title",
            "description",
            "content_type",
            "content_file",
            "lesson_order",
        ]