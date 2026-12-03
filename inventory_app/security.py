from functools import wraps

from flask import abort, g, redirect, url_for

from .db import audit_event


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.get("user") is None:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped_view


def admin_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        user = g.get("user")
        if user is None:
            return redirect(url_for("auth.login"))
        if user["role"] != "admin":
            audit_event("access_denied", user_id=user["id"])
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view
