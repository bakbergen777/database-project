"""Database initialisation and connection helpers for the SCUT-CS MIS.

The application uses SQLite so it can be run anywhere that has Python
installed - no external server is needed. The schema is defined in
``schema.sql`` and is loaded once when the database file does not yet
exist. Foreign keys are enabled on every connection.
"""

from __future__ import annotations

import hashlib
import os
import sqlite3
from contextlib import contextmanager

DB_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scut_mis.db")
SCHEMA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")


def _hash(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


def get_connection() -> sqlite3.Connection:
    """Return a connection with foreign-key support enabled."""
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


@contextmanager
def cursor():
    """Convenience context manager: ``with cursor() as cur: ...``."""
    con = get_connection()
    try:
        yield con.cursor()
        con.commit()
    finally:
        con.close()


# --------------------------------------------------------------------------- #
#  Initialisation                                                             #
# --------------------------------------------------------------------------- #

def initialise(reset: bool = False) -> None:
    """Create tables (running ``schema.sql``) and insert sample data."""
    if reset and os.path.exists(DB_FILE):
        os.remove(DB_FILE)

    is_new = not os.path.exists(DB_FILE)
    con = get_connection()
    cur = con.cursor()

    if is_new:
        with open(SCHEMA_FILE, "r", encoding="utf-8") as fh:
            cur.executescript(fh.read())
        _populate_sample_data(cur)
        con.commit()
    con.close()


def _populate_sample_data(cur: sqlite3.Cursor) -> None:
    """Seed the database with realistic sample data for demonstration."""

    # ------------------------------------------------------------ Teachers
    teachers = [
        ("T0001", "Prof. Liu Wei"),
        ("T0002", "Dr. Chen Mei"),
        ("T0003", "Prof. Wang Lei"),
        ("T0004", "Dr. Zhang Hua"),
        ("T0005", "Prof. Li Ming"),
    ]
    cur.executemany("INSERT INTO Teacher VALUES (?, ?)", teachers)

    # ------------------------------------------------------------ Courses
    courses = [
        ("CS00001", "Introduction to Computer Science", "T0001", 3.0, 1, None),
        ("CS00002", "Data Structures",                  "T0002", 4.0, 2, None),
        ("CS00003", "Database System Concepts",         "T0003", 3.5, 3, None),
        ("CS00004", "Operating Systems",                "T0004", 4.0, 3, None),
        ("CS00005", "Computer Networks",                "T0005", 3.0, 3, None),
        ("CS00006", "Pascal Programming",               "T0001", 2.0, 1, 2024),     # cancelled
        ("CS00007", "Software Engineering",             "T0003", 3.0, 4, None),
    ]
    cur.executemany("INSERT INTO Course VALUES (?, ?, ?, ?, ?, ?)", courses)

    # ------------------------------------------------------------ TeacherCourse
    teacher_courses = [
        ("T0001", "CS00001"), ("T0002", "CS00001"),                     # multiple teachers
        ("T0002", "CS00002"),
        ("T0003", "CS00003"), ("T0004", "CS00003"),
        ("T0004", "CS00004"),
        ("T0005", "CS00005"),
        ("T0001", "CS00006"),
        ("T0003", "CS00007"), ("T0005", "CS00007"),
    ]
    cur.executemany("INSERT INTO TeacherCourse VALUES (?, ?)", teacher_courses)

    # ------------------------------------------------------------ Students
    students = [
        ("2024699901", "Bakbergen Amir",  "male",   18, 2024, "CS-2024-1"),
        ("2024699902", "Bakbergen Alen",  "male",   18, 2024, "CS-2024-1"),
        ("2024699903", "Zhang San",       "male",   19, 2024, "CS-2024-1"),
        ("2024699904", "Li Si",           "female", 18, 2024, "CS-2024-2"),
        ("2024699905", "Wang Wu",         "male",   20, 2024, "CS-2024-2"),
        ("2023699901", "Zhao Liu",        "female", 19, 2023, "CS-2023-1"),
        ("2023699902", "Sun Qi",          "male",   20, 2023, "CS-2023-1"),
        ("2022699901", "Zhou Ba",         "female", 21, 2022, "CS-2022-1"),
    ]
    cur.executemany("INSERT INTO Student VALUES (?, ?, ?, ?, ?, ?)", students)

    # ------------------------------------------------------------ Choose
    choose_rows = [
        # Year-1 students taking the year-1 course
        ("2024699901", "CS00001", "T0001", 2024, 92.0),
        ("2024699902", "CS00001", "T0001", 2024, 88.5),
        ("2024699903", "CS00001", "T0002", 2024, 79.0),
        ("2024699904", "CS00001", "T0001", 2024, 85.0),
        ("2024699905", "CS00001", "T0002", 2024, 71.0),
        # Year-2 students taking year-2 course (already passed CS00001 in 2023)
        ("2023699901", "CS00001", "T0001", 2023, 90.0),
        ("2023699902", "CS00001", "T0001", 2023, 76.0),
        ("2023699901", "CS00002", "T0002", 2024, 87.5),
        ("2023699902", "CS00002", "T0002", 2024, 82.0),
        # Year-3 student
        ("2022699901", "CS00001", "T0001", 2022, 95.0),
        ("2022699901", "CS00002", "T0002", 2023, 93.0),
        ("2022699901", "CS00003", "T0003", 2024, 89.0),
        ("2022699901", "CS00004", "T0004", 2024, 81.0),
        ("2022699901", "CS00005", "T0005", 2024, None),     # not graded yet
    ]
    cur.executemany("INSERT INTO Choose VALUES (?, ?, ?, ?, ?)", choose_rows)

    # ------------------------------------------------------------ Users
    users = [
        ("admin",    _hash("admin123"),   "admin",   None),
        ("liuwei",   _hash("teacher123"), "teacher", "T0001"),
        ("chenmei",  _hash("teacher123"), "teacher", "T0002"),
        ("wanglei",  _hash("teacher123"), "teacher", "T0003"),
        ("zhanghua", _hash("teacher123"), "teacher", "T0004"),
        ("liming",   _hash("teacher123"), "teacher", "T0005"),
        ("amir",     _hash("student123"), "student", "2024699901"),
        ("alen",     _hash("student123"), "student", "2024699902"),
        ("zhangsan", _hash("student123"), "student", "2024699903"),
    ]
    cur.executemany("INSERT INTO Users VALUES (?, ?, ?, ?)", users)


# --------------------------------------------------------------------------- #
#  Authentication                                                              #
# --------------------------------------------------------------------------- #

def authenticate(username: str, password: str):
    """Return a dict ``{username, role, linked_id}`` or None on failure."""
    con = get_connection()
    cur = con.cursor()
    cur.execute("SELECT * FROM Users WHERE Username = ? AND Password = ?",
                (username, _hash(password)))
    row = cur.fetchone()
    con.close()
    if row is None:
        return None
    return {"username": row["Username"], "role": row["Role"],
            "linked_id": row["LinkedID"]}


if __name__ == "__main__":
    initialise(reset=True)
    print(f"Database initialised at {DB_FILE}")
