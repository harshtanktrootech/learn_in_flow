"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import RedirectView

from accounts import views as account_views
from courses import views as course_views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", RedirectView.as_view(pattern_name="course_list")),
    path("accounts/register/", account_views.register, name="web_register"),
    path("accounts/login/", LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path("accounts/logout/", LogoutView.as_view(), name="logout"),
    path("accounts/profile/", account_views.profile, name="profile"),
    path("courses/", course_views.course_list, name="course_list"),
    path("courses/create/", course_views.CourseCreateView.as_view(), name="course_create"),
    path("courses/<int:course_id>/", course_views.course_detail, name="course_detail"),
    path("courses/<int:course_id>/edit/", course_views.CourseUpdateView.as_view(), name="course_edit"),
    path("courses/<int:course_id>/toggle-status/", course_views.course_toggle_status, name="course_toggle_status"),
    path("courses/<int:course_id>/delete/", course_views.course_delete, name="course_delete"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
