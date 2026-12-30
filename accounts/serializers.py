from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction

from rest_framework import serializers

from accounts.models import UserProfile


class RegisterSerializer(serializers.ModelSerializer):

    role = serializers.ChoiceField(
        choices=UserProfile._meta.get_field("role").choices,
        source="profile.role",
    )

    phone = serializers.CharField(
        max_length=10,
        required=False,
        allow_blank=True,
        validators=UserProfile._meta.get_field("phone").validators,
        source="profile.phone",
    )

    email = serializers.EmailField(
        required=True
    )

    password = serializers.CharField(
        write_only=True,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "role",
            "phone",
        ]

    def validate_email(self, value):
        value = value.lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )

        return value

    def validate(self, attrs):
        user_data = {
            key: value
            for key, value in attrs.items()
            if key not in ("password", "profile")
        }
        try:
            validate_password(attrs["password"], user=User(**user_data))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated_data):
        profile_data = validated_data.pop("profile")

        with transaction.atomic():

            user = User.objects.create_user(
                **validated_data
            )

            UserProfile.objects.create(
                user=user,
                **profile_data,
            )

        return user