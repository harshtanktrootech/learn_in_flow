from pathlib import Path

from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django_extensions.db.models import TimeStampedModel


class Category(TimeStampedModel):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    class Meta:
        db_table = "category"
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Course(TimeStampedModel):

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="courses"
    )

    instructor = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="courses",
        limit_choices_to={"profile__role": "instructor"}
    )

    name = models.CharField(
        max_length=100
    )

    thumbnail_photo = models.ImageField(
        upload_to="course_thumbnails/",
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    course_type = models.CharField(
        max_length=20,
        choices=[
            ("free", "Free"),
            ("paid", "Paid"),
        ]
    )

    status = models.CharField(
        max_length=20,
        choices=[
            ("draft", "Draft"),
            ("published", "Published"),
            ("unpublished", "Unpublished"),
        ],
        default="draft"
    )

    class Meta:
        db_table = "course"

    def __str__(self):
        return self.name


class Lesson(TimeStampedModel):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="lessons"
    )

    title = models.CharField(
        max_length=100
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    content_type = models.CharField(
        max_length=25,
        choices=[
            ("video", "Video"),
            ("image", "Image"),
            ("document", "Document"),
        ]
    )

    content_file = models.FileField(
        upload_to="course_lessons/"
    )

    lesson_order = models.PositiveIntegerField()

    ALLOWED_EXTENSIONS = {
        "video": {".mp4"},
        "image": {".jpg", ".jpeg", ".png"},
        "document": {".pdf", ".doc", ".docx", ".txt"},
    }

    def clean(self):
        super().clean()

        if self.content_file and self.content_type in self.ALLOWED_EXTENSIONS:
            extension = Path(self.content_file.name).suffix.lower()

            allowed_extensions = self.ALLOWED_EXTENSIONS[self.content_type]

            if extension not in allowed_extensions:
                raise ValidationError({
                    "content_file": (
                        f"Invalid file type for {self.content_type}. "
                        f"Allowed types: "
                        f"{', '.join(sorted(allowed_extensions))}"
                    )
                })

    class Meta:
        db_table = "lesson"
        ordering = ["lesson_order"]

        constraints = [
            models.UniqueConstraint(
                fields=["course", "lesson_order"],
                name="unique_lesson_order_per_course",
            ),

            models.CheckConstraint(
                condition=models.Q(lesson_order__gte=1),
                name="lesson_order_gte_1",
                violation_error_message="Lesson order must be at least 1.",
            ),
        ]

    def __str__(self):
        return self.title


class Enrollment(TimeStampedModel):

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    access_type = models.CharField(
        max_length=30,
        choices=[
            ("free", "Free"),
            ("individual_purchase", "Individual Purchase"),
            ("subscription", "Subscription"),
        ]
    )

    access_start_date = models.DateTimeField()

    access_end_date = models.DateTimeField(
        blank=True,
        null=True
    )

    completed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    class Meta:
        db_table = "enrollment"

        constraints = [
            models.UniqueConstraint(
                fields=["user", "course"],
                name="unique_user_course_enrollment",
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(access_end_date__isnull=True)
                    | models.Q(access_end_date__gt=models.F("access_start_date"))
                ),
                name="enrollment_end_after_start",
                violation_error_message="Access end date must be after access start date.",
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.course.name}"



class LessonProgress(TimeStampedModel):

    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="lesson_progress"
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="progress"
    )

    is_completed = models.BooleanField(
        default=False
    )

    completed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def clean(self):
        super().clean()

        if (
            self.enrollment_id
            and self.lesson_id
            and self.lesson.course_id != self.enrollment.course_id
        ):
            raise ValidationError({
                "lesson": "This lesson does not belong to the enrolled course."
            })

    class Meta:
        db_table = "lesson_progress"

        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "lesson"],
                name="unique_enrollment_lesson_progress",
            ),
        ]

    def __str__(self):
        return (
            f"{self.enrollment.user.username} - "
            f"{self.lesson.title}"
        )