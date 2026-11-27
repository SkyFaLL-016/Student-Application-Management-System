
from database import get_db


def create_application(client):

    return client.post(
        "/applications/new",
        data={
            "full_name": "Test Student",
            "programme": "BCA",
            "percentage": "85.5"
        },
        follow_redirects=True
    )


# =========================
# Public pages
# =========================

def test_home(client):
    assert client.get("/").status_code == 200


def test_about(client):
    assert client.get("/about").status_code == 200


def test_login_page(client):
    assert client.get("/login").status_code == 200


def test_register_page(client):
    assert client.get("/register").status_code == 200


def test_custom_404(client):

    response = client.get("/nonexistent")

    assert response.status_code == 404
    assert b"Page not found" in response.data


# =========================
# Authentication
# =========================

def test_registration(client):

    response = client.post(
        "/register",
        data={
            "username": "new_student",
            "password": "SecurePassword123"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Account created successfully" in response.data


def test_reserved_username(client, app):

    client.post(
        "/register",
        data={
            "username": "demo_student_999",
            "password": "SecurePassword123"
        }
    )

    with app.app_context():

        user = get_db().execute(
            "SELECT id FROM users WHERE username = ?",
            ("demo_student_999",)
        ).fetchone()

        assert user is None


def test_student_login(login):

    response = login()

    assert response.status_code == 200
    assert b"STUDENT WORKSPACE" in response.data


def test_admin_login(login):

    response = login("test_admin")

    assert response.status_code == 200
    assert b"ADMIN" in response.data.upper()


def test_invalid_login(client):

    client.post(
        "/login",
        data={
            "username": "student_one",
            "password": "incorrect"
        }
    )

    with client.session_transaction() as session:
        assert "user_id" not in session


def test_logout(client, login):

    login()

    client.post("/logout")

    with client.session_transaction() as session:
        assert "user_id" not in session


# =========================
# Authorization
# =========================

def test_guest_cannot_access_dashboard(client):

    response = client.get("/student/dashboard")

    assert response.status_code == 302


def test_student_cannot_access_admin(client, login):

    login()

    response = client.get("/admin/dashboard")

    assert response.status_code == 403


def test_admin_cannot_submit_application(client, login):

    login("test_admin")

    response = client.get("/applications/new")

    assert response.status_code == 403


# =========================
# Student applications
# =========================

def test_application_submission(client, login):

    login()

    response = create_application(client)

    assert response.status_code == 200
    assert b"Test Student" in response.data
    assert b"Submitted" in response.data


def test_invalid_percentage(client, login, app):

    login()

    client.post(
        "/applications/new",
        data={
            "full_name": "Test Student",
            "programme": "BCA",
            "percentage": "150"
        }
    )

    with app.app_context():

        count = get_db().execute(
            "SELECT COUNT(*) FROM applications"
        ).fetchone()[0]

        assert count == 0


def test_application_edit(client, login):

    login()
    create_application(client)

    response = client.post(
        "/applications/1/edit",
        data={
            "full_name": "Updated Student",
            "programme": "BBA",
            "percentage": "90"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Updated Student" in response.data


def test_application_withdrawal(client, login, app):

    login()
    create_application(client)

    client.post("/applications/1/withdraw")

    with app.app_context():

        application = get_db().execute(
            "SELECT status FROM applications WHERE id = 1"
        ).fetchone()

        assert application["status"] == "Withdrawn"


def test_application_ownership(client, login):

    login("student_one")
    create_application(client)

    client.post("/logout")

    login("student_two")

    response = client.get("/applications/1/edit")

    assert response.status_code == 404


def test_student_data_isolation(client, login):

    login("student_one")
    create_application(client)

    client.post("/logout")

    response = login("student_two")

    assert b"Test Student" not in response.data


# =========================
# Administrator workflow
# =========================

def test_admin_review_workflow(client, login, app):

    login()
    create_application(client)

    client.post("/logout")
    login("test_admin")

    response = client.post(
        "/admin/applications/1",
        data={"status": "Under review"}
    )

    assert response.status_code == 302

    response = client.post(
        "/admin/applications/1",
        data={"status": "Approved"}
    )

    assert response.status_code == 302

    with app.app_context():

        application = get_db().execute(
            "SELECT status FROM applications WHERE id = 1"
        ).fetchone()

        assert application["status"] == "Approved"


def test_invalid_status_transition(client, login):

    login()
    create_application(client)

    client.post("/logout")
    login("test_admin")

    response = client.post(
        "/admin/applications/1",
        data={"status": "Approved"}
    )

    assert response.status_code == 400


def test_reviewed_application_cannot_be_edited(
    client, login
):

    login()
    create_application(client)

    client.post("/logout")
    login("test_admin")

    client.post(
        "/admin/applications/1",
        data={"status": "Under review"}
    )

    client.post("/logout")
    login("student_one")

    response = client.get("/applications/1/edit")

    assert response.status_code == 403


# =========================
# Security
# =========================

def test_security_headers(client):

    response = client.get("/")

    assert response.headers["X-Frame-Options"] == "DENY"

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"

    assert "Content-Security-Policy" in response.headers


def test_csrf_protection(client, app, monkeypatch):

    monkeypatch.setitem(
        app.config,
        "WTF_CSRF_ENABLED",
        True
    )

    response = client.post(
        "/login",
        data={
            "username": "student_one",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 400
