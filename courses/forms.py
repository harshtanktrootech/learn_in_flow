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
    lesson_order = forms.IntegerField(min_value=1)

    class Meta:
        model = Lesson
        fields = [
            "title",
            "description",
            "content_type",
            "content_file",
            "lesson_order",
        ]

    def clean_lesson_order(self):
        order = self.cleaned_data["lesson_order"]
        
        if self.instance.course_id:
            qs = Lesson.objects.filter(
                course_id=self.instance.course_id,
                lesson_order=order,
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError(
                    "A lesson with this order already exists in this course."
                )
        return order