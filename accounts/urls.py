from django.urls import path

from accounts.views import (
    LoginAPIView,
    MeAPIView,
    RefreshTokenAPIView,
    RegisterAPIView,
)


urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("login/", LoginAPIView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", RefreshTokenAPIView.as_view(), name="token_refresh"),
    path("me/", MeAPIView.as_view(), name="me"),
]