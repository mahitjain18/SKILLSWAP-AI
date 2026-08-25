from functools import wraps
from flask import session, redirect, url_for
from models.db import query


def current_user():
    """Return the logged-in user's full row, or None if nobody is logged in."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    return query("SELECT * FROM users WHERE id = ?", (user_id,), one=True)


def login_required(view_func):
    """Decorator: redirect to /login if nobody is logged in."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)
    return wrapped
