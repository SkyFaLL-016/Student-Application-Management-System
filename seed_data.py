
import random
import sqlite3
from datetime import datetime, timedelta, timezone

from werkzeug.security import generate_password_hash
from database import DATABASE, init_db


random.seed(42)

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Ishaan",
    "Rohan", "Kabir", "Dhruv", "Aryan", "Kunal",
    "Ananya", "Diya", "Isha", "Meera", "Kavya",
    "Riya", "Sara", "Aditi", "Naina", "Avni"
]

LAST_NAMES = [
    "Sharma", "Verma", "Singh", "Gupta", "Patel",
    "Mehta", "Das", "Roy", "Sinha", "Kapoor",
    "Joshi", "Mishra", "Kumar", "Rao", "Malhotra"
]

PROGRAMMES = [
    "B.Tech.", "BCA", "B.Sc.",
    "B.Com.", "BBA", "BA"
]

STATUSES = [
    "Submitted",
    "Under review",
    "Approved",
    "Rejected",
    "Withdrawn"
]

STATUS_WEIGHTS = [30, 25, 30, 10, 5]

DEMO_PASSWORD = "DemoStudent@123"


def seed_database():
    init_db()

    with sqlite3.connect(DATABASE) as db:

        db.execute("PRAGMA foreign_keys = ON")

        existing = db.execute(
            """
            SELECT COUNT(*)
            FROM users
            WHERE username = 'demo_student_001'
            """
        ).fetchone()[0]

        if existing:
            print("Demo data already exists.")
            return

        students = []

        # Create 30 fictional student accounts

        for i in range(1, 31):

            first_name = random.choice(FIRST_NAMES)
            last_name = random.choice(LAST_NAMES)

            full_name = f"{first_name} {last_name}"
            username = f"demo_student_{i:03d}"

            result = db.execute(
                """
                INSERT INTO users
                    (username, password, role)
                VALUES (?, ?, 'student')
                """,
                (
                    username,
                    generate_password_hash(DEMO_PASSWORD)
                )
            )

            students.append(
                (result.lastrowid, full_name)
            )

        # Every student gets at least one application

        applicants = students + random.choices(
            students, k=20
        )

        now = datetime.now(timezone.utc)

        for user_id, full_name in applicants:

            programme = random.choice(PROGRAMMES)

            percentage = round(
                random.uniform(55, 98.5), 2
            )

            status = random.choices(
                STATUSES,
                weights=STATUS_WEIGHTS,
                k=1
            )[0]

            created_at = now - timedelta(
                days=random.randint(1, 60),
                hours=random.randint(0, 23)
            )

            if status == "Submitted":
                updated_at = created_at
            else:
                updated_at = created_at + (
                    now - created_at
                ) * random.random()

            db.execute(
                """
                INSERT INTO applications (
                    user_id,
                    full_name,
                    programme,
                    percentage,
                    status,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    full_name,
                    programme,
                    percentage,
                    status,
                    created_at.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    updated_at.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                )
            )

        db.commit()

    print("Demo data generated successfully.")
    print("30 student accounts created.")
    print("50 applications created.")
    print()
    print("Demo login:")
    print("Username: demo_student_001")
    print(f"Password: {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed_database()
