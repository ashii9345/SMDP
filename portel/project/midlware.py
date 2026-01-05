from django.shortcuts import redirect
from functools import wraps

from django.contrib import messages
from .models import student

def redirect_if_logged_in(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):

        if request.session.get("user_id"):
            role = request.session.get("user_role")

            if role == "admin":
                return redirect("new_admin")
            return redirect("home")

        response = view_func(request, *args, **kwargs)

        
        response["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response["Pragma"] = "no-cache"
        response["Expires"] = "0"

        return response

    return _wrapped_view



def block_check(view_func):
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get("user_id")

        if user_id:
            try:
                user = student.objects.get(id=user_id)

                if user.status == "blocked":
                    request.session.flush()  
                    messages.error(
                        request,
                        "Your account has been blocked by admin"
                    )
                    return redirect("Login")

            except student.DoesNotExist:
                request.session.flush()
                return redirect("Login")

        return view_func(request, *args, **kwargs)
    return wrapper
