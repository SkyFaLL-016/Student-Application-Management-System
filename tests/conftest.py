
import sys
import sqlite3
from pathlib import Path

import pytest
from werkzeug.security import generate_password_hash


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture
def app(tmp_path, monkeypatch):

    import database

    test_database = tmp_path / "test.db"

    monkeypatch.setattr(
        database,
        "DATABASE",
        test_database
    )

    from app import app as flask_app, limiter

    database.init_db()

    monkeypatch.setitem(
        flask_app.config, "TESTING", True
    )

    monkeypatch.setitem(
        flask_app.config, "SECRET_KEY", "testing-only-secret"
    )

    monkeypatch.setitem(
        flask_app.config, "WTF_CSRF_ENABLED", False
    )

    monkeypatch.setitem(
        flask_app.config, "SESSION_COOKIE_SECURE", False
    )

    monkeypatch.setattr(limiter, "enabled", False)

    with sqlite3.connect(test_database) as db:

        db.execute("PRAGMA foreign_keys = ON")

        password = generate_password_hash(
            "TestPassword123"
        )

        db.executemany(
            """
            INSERT INTO users
                (username, password, role)
            VALUES (?, ?, ?)
            """,
            [
                ("student_one", password, "student"),
                ("student_two", password, "student"),
                ("test_admin", password, "admin")
            ]
        )

        db.commit()

    yield flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login(client):

    def login_user(username="student_one"):

        return client.post(
            "/login",
            data={
                "username": username,
                "password": "TestPassword123"
            },
            follow_redirects=True
        )

    return login_user
