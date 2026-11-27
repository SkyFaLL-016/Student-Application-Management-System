
import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

from database import DATABASE, init_db


def main():
    init_db()

    username = input("Admin username: ").strip().lower()
    password = getpass("Admin password: ")

    if not 3 <= len(username) <= 40:
        print("Username must contain 3–40 characters.")
        return

    if not username.isascii() or not username.replace("_", "").isalnum():
        print("Use only letters, numbers and underscores.")
        return

    if not 8 <= len(password) <= 128:
        print("Password must contain 8–128 characters.")
        return

    try:
        with sqlite3.connect(DATABASE) as db:
            db.execute(
                """
                INSERT INTO users (username, password, role)
                VALUES (?, ?, 'admin')
                """,
                (username, generate_password_hash(password))
            )

        print("Administrator created successfully.")

    except sqlite3.IntegrityError:
        print("That username already exists.")


if __name__ == "__main__":
    main()
