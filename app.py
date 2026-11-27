import os
import secrets
import sqlite3
from functools import wraps
from datetime import timedelta
from dotenv import load_dotenv
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from flask import (
    Flask, abort, g, redirect, render_template,
    request, session, url_for
)
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import (
    check_password_hash, generate_password_hash
)

from database import get_db, close_db, init_db



load_dotenv()

app = Flask(__name__)

IS_PRODUCTION = os.getenv("APP_ENV") == "production"

secret_key = os.getenv("SECRET_KEY")

if IS_PRODUCTION and (
    not secret_key or len(secret_key) < 32
):
    raise RuntimeError(
        "A strong SECRET_KEY is required in production."
    )

app.config.update(

    SECRET_KEY=secret_key or secrets.token_hex(32),

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SAMESITE="Lax",

    SESSION_COOKIE_SECURE=IS_PRODUCTION,

    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),

    SESSION_REFRESH_EACH_REQUEST=False,

    WTF_CSRF_TIME_LIMIT=3600,

    MAX_CONTENT_LENGTH=64 * 1024

)

CSRFProtect(app)

def get_client_ip():
    if IS_PRODUCTION and os.getenv("TRUST_PROXY") == "1":
        return (
            request.headers.get("X-Real-IP")
            or get_remote_address()
        )

    return get_remote_address()

limiter = Limiter(
    get_client_ip,
    app=app,
    default_limits=[],
    storage_uri=os.getenv(
        "RATELIMIT_STORAGE_URI",
        "memory://"
    )
)

app.teardown_appcontext(close_db)
init_db()

PROGRAMMES = (
    "B.Tech.",
    "BCA",
    "B.Sc.",
    "B.Com.",
    "BBA",
    "BA",
)
STATUSES = (
    "Submitted",
    "Under review",
    "Approved",
    "Rejected",
    "Withdrawn",
)

STATUS_TRANSITIONS = {
    "Submitted": ("Under review",),
    "Under review": ("Approved", "Rejected"),
    "Approved": (),
    "Rejected": (),
    "Withdrawn": (),
}
# Authentication helpers

@app.before_request
def load_user():
    user_id = session.get("user_id")
    g.user = None

    if user_id is not None:
        g.user = get_db().execute(
            "SELECT id, username, role FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if g.user is None:
            session.clear()


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("login"))

            if g.user["role"] != role:
                abort(403)

            return view(*args, **kwargs)

        return wrapped_view

    return decorator

def validate_application(form):
    full_name = form.get("full_name", "").strip()
    programme = form.get("programme", "").strip()
    percentage = form.get("percentage", "").strip()

    if not 2 <= len(full_name) <= 100:
        return None, "Enter a valid full name."

    if programme not in PROGRAMMES:
        return None, "Select a valid programme."

    try:
        percentage = float(percentage)

        if not 0 <= percentage <= 100:
            raise ValueError

    except ValueError:
        return None, "Percentage must be between 0 and 100."

    return (full_name, programme, percentage), None

# Public pages

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")

# Account registration

@app.route("/register", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
@limiter.limit("20 per hour", methods=["POST"])
def register():
    if g.user:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        error = None

        if not 3 <= len(username) <= 40:
            error = "Username must contain 3–40 characters."

        elif not username.isascii() or not username.replace("_", "").isalnum():
            error = "Use only letters, numbers and underscores."

        elif username.startswith("demo_student_"):
            error = "This username is reserved. Choose another username."

        elif not 8 <= len(password) <= 128:
            error = "Password must contain 8–128 characters."

        if error:
            return render_template("register.html", error=error)

        db = get_db()

        try:
            db.execute(
                """
                INSERT INTO users (username, password, role)
                VALUES (?, ?, 'student')
                """,
                (username, generate_password_hash(password))
            )
            db.commit()

        except sqlite3.IntegrityError:
            db.rollback()
            return render_template(
                "register.html",
                error="That username is already taken."
            )

        return redirect(url_for("login", registered=1))

    return render_template("register.html")


# Login

@app.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute", methods=["POST"])
@limiter.limit("50 per hour", methods=["POST"])
def login():
    if g.user:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        if (
            not user
            or len(password) > 128
            or not check_password_hash(user["password"], password)
        ):
            return render_template(
                "login.html",
                error="Invalid username or password."
            )

        session.clear()
        session["user_id"] = user["id"]
        session.permanent = True

        return redirect(url_for("dashboard"))

    return render_template(
        "login.html",
        registered=request.args.get("registered")
    )


# Logout

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("home"))


# Dashboard

@app.route("/dashboard")
@login_required
def dashboard():
    if g.user["role"] == "admin":
        return redirect(url_for("admin_dashboard"))

    return redirect(url_for("student_dashboard"))



@app.route("/student/dashboard")
@role_required("student")
def student_dashboard():

    db = get_db()

    applications = db.execute(
        """
        SELECT *
        FROM applications
        WHERE user_id = ?
        ORDER BY created_at DESC, id DESC
        """,
        (g.user["id"],)
    ).fetchall()

    stats = {
        "total": len(applications),

        "pending": sum(
            app["status"] in (
                "Submitted", "Under review"
            )
            for app in applications
        ),

        "approved": sum(
            app["status"] == "Approved"
            for app in applications
        ),

        "rejected": sum(
            app["status"] == "Rejected"
            for app in applications
        ),

        "withdrawn": sum(
            app["status"] == "Withdrawn"
            for app in applications
        ),
    }

    return render_template(
        "student_dashboard.html",
        applications=applications,
        stats=stats
    )

@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    db = get_db()

    search = request.args.get("search", "").strip()
    status = request.args.get("status", "")
    programme = request.args.get("programme", "")

    # Application statistics

    stats = db.execute(
        """
        SELECT
            COUNT(*) AS total,

            COUNT(CASE
                WHEN status IN ('Submitted', 'Under review')
                THEN 1
            END) AS pending,

            COUNT(CASE
                WHEN status = 'Approved'
                THEN 1
            END) AS approved,

            COUNT(CASE
                WHEN status = 'Rejected'
                THEN 1
            END) AS rejected,

            COUNT(CASE
                WHEN status = 'Withdrawn'
                THEN 1
            END) AS withdrawn

        FROM applications
        """
    ).fetchone()

    # Search and filtering

    query = """
        SELECT applications.*, users.username
        FROM applications
        JOIN users ON applications.user_id = users.id
        WHERE 1 = 1
    """

    params = []

    if search:
        query += """
            AND (
                applications.full_name LIKE ?
                OR users.username LIKE ?
                OR printf(
                    'APP-%06d', applications.id
                ) LIKE ?
            )
        """

        term = f"%{search}%"
        params.extend([term, term, term])

    if status in STATUSES:
        query += " AND applications.status = ?"
        params.append(status)

    if programme in PROGRAMMES:
        query += " AND applications.programme = ?"
        params.append(programme)

    query += """
        ORDER BY applications.created_at DESC,
                 applications.id DESC
    """

    applications = db.execute(
        query, params
    ).fetchall()

    return render_template(
        "admin_dashboard.html",
        applications=applications,
        stats=stats,
        statuses=STATUSES,
        programmes=PROGRAMMES,
        search=search,
        selected_status=status,
        selected_programme=programme
    )


@app.route(
    "/admin/applications/<int:application_id>",
    methods=["GET", "POST"]
)
@role_required("admin")
def review_application(application_id):
    db = get_db()

    application = db.execute(
        """
        SELECT applications.*, users.username
        FROM applications
        JOIN users ON applications.user_id = users.id
        WHERE applications.id = ?
        """,
        (application_id,)
    ).fetchone()

    if application is None:
        abort(404)

    allowed_statuses = STATUS_TRANSITIONS.get(
        application["status"], ()
    )

    if request.method == "POST":
        new_status = request.form.get("status", "")

        if new_status not in allowed_statuses:
            abort(400)

        result = db.execute(
            """
            UPDATE applications
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
              AND status = ?
            """,
            (
                new_status,
                application_id,
                application["status"]
            )
        )

        if result.rowcount != 1:
            db.rollback()
            abort(409)

        db.commit()

        return redirect(
            url_for(
                "review_application",
                application_id=application_id,
                updated=1
            )
        )

    return render_template(
        "review_application.html",
        application=application,
        allowed_statuses=allowed_statuses,
        updated=request.args.get("updated") == "1"
    )

# Submit an application

@app.route("/applications/new", methods=["GET", "POST"])
@role_required("student")
def new_application():
    if request.method == "POST":
        data, error = validate_application(request.form)

        if error:
            return render_template(
                "application_form.html",
                programmes=PROGRAMMES,
                application=request.form,
                error=error,
                editing=False
            )

        db = get_db()

        db.execute(
            """
            INSERT INTO applications
                (user_id, full_name, programme, percentage)
            VALUES (?, ?, ?, ?)
            """,
            (g.user["id"], *data)
        )

        db.commit()

        return redirect(url_for("student_dashboard"))

    return render_template(
        "application_form.html",
        programmes=PROGRAMMES,
        application={},
        editing=False
    )


# Retrieve an application owned by the current student

def get_student_application(application_id):
    application = get_db().execute(
        """
        SELECT * FROM applications
        WHERE id = ? AND user_id = ?
        """,
        (application_id, g.user["id"])
    ).fetchone()

    if application is None:
        abort(404)

    return application


# Edit an application

@app.route(
    "/applications/<int:application_id>/edit",
    methods=["GET", "POST"]
)
@role_required("student")
def edit_application(application_id):
    application = get_student_application(application_id)

    if application["status"] != "Submitted":
        abort(403)

    if request.method == "POST":
        data, error = validate_application(request.form)

        if error:
            return render_template(
                "application_form.html",
                programmes=PROGRAMMES,
                application=request.form,
                error=error,
                editing=True
            )

        db = get_db()

        result = db.execute(
            """
            UPDATE applications
            SET full_name = ?,
                programme = ?,
                percentage = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
              AND user_id = ?
              AND status = 'Submitted'
            """,
            (*data, application_id, g.user["id"])
        )

        if result.rowcount != 1:
            db.rollback()
            abort(409)

        db.commit()

        return redirect(url_for("student_dashboard"))

    return render_template(
        "application_form.html",
        programmes=PROGRAMMES,
        application=application,
        editing=True
    )


# Withdraw an application

@app.route(
    "/applications/<int:application_id>/withdraw",
    methods=["POST"]
)
@role_required("student")
def withdraw_application(application_id):
    application = get_student_application(application_id)

    if application["status"] != "Submitted":
        abort(403)

    db = get_db()

    result = db.execute(
        """
        UPDATE applications
        SET status = 'Withdrawn',
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
          AND user_id = ?
          AND status = 'Submitted'
        """,
        (application_id, g.user["id"])
    )

    if result.rowcount != 1:
        db.rollback()
        abort(409)

    db.commit()

    return redirect(url_for("student_dashboard"))


# =========================
# HTTP security headers
# =========================

@app.after_request
def add_security_headers(response):

    response.headers["X-Content-Type-Options"] = (
        "nosniff"
    )

    response.headers["X-Frame-Options"] = (
        "DENY"
    )

    response.headers["Referrer-Policy"] = (
        "strict-origin-when-cross-origin"
    )

    response.headers["Permissions-Policy"] = (
        "camera=(), microphone=(), geolocation=()"
    )

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "img-src 'self' data:; "
        "object-src 'none'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self';"
    )

    if g.get("user"):
        response.headers["Cache-Control"] = (
            "no-store"
        )

    if IS_PRODUCTION:
        response.headers["Strict-Transport-Security"] = (
            "max-age=31536000"
        )

    return response

# =========================
# Custom error handlers
# =========================

@app.errorhandler(400)
def bad_request(error):
    return render_template(
        "error.html",
        code=400,
        heading="Bad request",
        description=(
            "The request could not be processed. "
            "Please check your information and try again."
        )
    ), 400


@app.errorhandler(403)
def forbidden(error):
    return render_template(
        "error.html",
        code=403,
        heading="Access denied",
        description=(
            "You don't have permission "
            "to access this page."
        )
    ), 403


@app.errorhandler(404)
def page_not_found(error):
    return render_template(
        "error.html",
        code=404,
        heading="Page not found",
        description=(
            "The page you're looking for doesn't "
            "exist or may have been moved."
        )
    ), 404


@app.errorhandler(409)
def conflict(error):
    return render_template(
        "error.html",
        code=409,
        heading="Application updated",
        description=(
            "This application has changed since "
            "you opened it. Please return to your "
            "dashboard and try again."
        )
    ), 409


@app.errorhandler(500)
def internal_server_error(error):
    return render_template(
        "error.html",
        code=500,
        heading="Something went wrong",
        description=(
            "An unexpected error occurred. "
            "Please try again later."
        )
    ), 500

@app.errorhandler(429)
def too_many_requests(error):
    return render_template(
        "error.html",
        code=429,
        heading="Too many requests",
        description=(
            "You have made too many attempts. "
            "Please wait before trying again."
        )
    ), 429


@app.errorhandler(413)
def request_too_large(error):
    return render_template(
        "error.html",
        code=413,
        heading="Request too large",
        description=(
            "Your request exceeds the permitted size. "
            "Please reduce its size and try again."
        )
    ), 413

if __name__ == "__main__":
    app.run()
