from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from .db import audit_event, get_db

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=("GET", "POST"))
def login():
    if g.get("user") is not None:
        return redirect(url_for("inventory.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT id, username, password_hash, role, is_active FROM users WHERE username = ?",
            (username,),
        ).fetchone()
        if len(username) <= 80 and len(password) <= 256 and user is not None and user["is_active"] and check_password_hash(
            user["password_hash"], password
        ):
            session.clear()
            session["user_id"] = user["id"]
            audit_event("login_success", user_id=user["id"])
            flash("Login berhasil.", "success")
            return redirect(url_for("inventory.dashboard"))

        audit_event("login_failed")
        flash("Username atau password tidak benar.", "danger")

    return render_template("login.html")


@bp.post("/logout")
def logout():
    user = g.get("user")
    if user is not None:
        audit_event("logout", user_id=user["id"])
    session.clear()
    flash("Kamu sudah logout.", "info")
    return redirect(url_for("auth.login"))
