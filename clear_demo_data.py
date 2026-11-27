
import sqlite3
from database import DATABASE


def clear_demo_data():

    confirmation = input(
        "Delete all demo accounts and applications? (y/n): "
    )

    if confirmation.strip().lower() != "y":
        print("Operation cancelled.")
        return

    with sqlite3.connect(DATABASE) as db:

        db.execute("PRAGMA foreign_keys = ON")

        applications = db.execute(
            """
            DELETE FROM applications
            WHERE user_id IN (
                SELECT id FROM users
                WHERE username GLOB
                    'demo_student_[0-9][0-9][0-9]'
                AND role = 'student'
            )
            """
        )

        users = db.execute(
            """
            DELETE FROM users
            WHERE username GLOB
                'demo_student_[0-9][0-9][0-9]'
            AND role = 'student'
            """
        )

        db.commit()

        print(
            f"{applications.rowcount} applications deleted."
        )

        print(
            f"{users.rowcount} demo accounts deleted."
        )


if __name__ == "__main__":
    clear_demo_data()
