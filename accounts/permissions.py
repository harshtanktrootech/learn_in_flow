from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


def instructor_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile = getattr(request.user, "profile", None)
        if profile is None or profile.role != "instructor":
            return HttpResponseForbidden("Only instructors can access this page.")
        return view_func(request, *args, **kwargs)

    return wrapper


def learner_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        profile = getattr(request.user, "profile", None)
        if profile is None or profile.role != "learner":
            return HttpResponseForbidden("Only learners can access this page.")
        return view_func(request, *args, **kwargs)

    return wrapper