from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden


def role_required(allowed_role):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            profile = getattr(request.user, "profile", None)
            if profile is None or profile.role != allowed_role:
                return HttpResponseForbidden(
                    f"Only {allowed_role}s can access this page."
                )
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


instructor_required = role_required("instructor")
learner_required = role_required("learner")