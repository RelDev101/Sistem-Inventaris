import os
from datetime import timedelta

from flask import Flask, abort, g, jsonify, redirect, render_template, session
from flask_wtf.csrf import CSRFProtect

from .db import close_db, get_db, init_db, seed_initial_users

csrf = CSRFProtect()


def _as_bool(value, default=False):
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    secret_key = os.environ.get("SECRET_KEY", "")
    if len(secret_key) < 32:
        raise RuntimeError(
            "SECRET_KEY belum diatur atau terlalu pendek. Ikuti langkah setup pada README.md."
        )

    database_path = os.environ.get(
        "DATABASE_PATH", os.path.join(app.instance_path, "inventory.db")
    )
    if not os.path.isabs(database_path):
        database_path = os.path.abspath(database_path)

    app.config.from_mapping(
        SECRET_KEY=secret_key,
        DATABASE_PATH=database_path,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=_as_bool(os.environ.get("SESSION_COOKIE_SECURE"), False),
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        WTF_CSRF_ENABLED=True,
        WTF_CSRF_TIME_LIMIT=3600,
        MAX_CONTENT_LENGTH=1024 * 1024,
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(os.path.dirname(app.config["DATABASE_PATH"]), exist_ok=True)
    csrf.init_app(app)

    from .auth import bp as auth_bp
    from .inventory import bp as inventory_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(inventory_bp)

    @app.before_request
    def load_current_user():
        g.user = None
        user_id = session.get("user_id")
        if user_id is not None:
            g.user = get_db().execute(
                "SELECT id, username, role, is_active FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            if g.user is None or not g.user["is_active"]:
                session.clear()
                g.user = None

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self'; "
            "img-src 'self' data:; script-src 'self'; object-src 'none'; "
            "base-uri 'self'; frame-ancestors 'none'; form-action 'self'",
        )
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    @app.get("/healthz")
    def healthz():
        try:
            get_db().execute("SELECT 1").fetchone()
        except Exception:
            abort(503)
        return jsonify(status="ok"), 200

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("access_denied.html"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("not_found.html"), 404

    @app.errorhandler(413)
    def payload_too_large(_error):
        return "Permintaan terlalu besar.", 413

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()
        seed_initial_users()

    return app
