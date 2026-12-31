from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import transaction

from accounts.models import UserProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    role = forms.ChoiceField(
        choices=UserProfile._meta.get_field("role").choices,
    )

    phone = forms.CharField(
        max_length=10,
        required=False,
        validators=UserProfile._meta.get_field("phone").validators,
    )

    profile_image = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            with transaction.atomic():
                user.save()
                UserProfile.objects.create(
                    user=user,
                    role=self.cleaned_data["role"],
                    phone=self.cleaned_data["phone"],
                    profile_image=self.cleaned_data.get("profile_image"),
                )

        return user