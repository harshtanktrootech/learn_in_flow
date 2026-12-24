from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django_extensions.db.models import TimeStampedModel


class UserProfile(TimeStampedModel):

    user = models.OneToOneField(
        User,
        on_delete=models.PROTECT,
        related_name="profile"
    )

    role = models.CharField(
        max_length=20,
        choices=[
            ("learner", "Learner"),
            ("instructor", "Instructor"),
        ]
    )

    phone = models.CharField(
        max_length=10,
        blank=True,
        validators=[
            RegexValidator(
                regex=r"^[0-9]{10}$",
                message="Enter a valid 10-digit phone number."
            )
        ]
    )

    profile_image = models.ImageField(
        upload_to="profile_images/",
        blank=True,
        null=True
    )


    class Meta:
        db_table = "user_profile"

    def __str__(self):
        return self.user.username