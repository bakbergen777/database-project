# SCUT-CS MIS — College Management Information System

> A full-stack database project: relational schema in 3NF, 15 SQL queries, and a desktop app with three-tier role-based access control.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-orange)
![SQL Server](https://img.shields.io/badge/Also%20tested%20on-SQL%20Server-CC2927?logo=microsoftsqlserver)

---

## What It Does

A Management Information System for a university Computer Science college. Students, courses, teachers and enrolments can be browsed, edited and reported on through a login-protected desktop UI. The schema is designed in **3NF**, tested with 15 SQL queries, and runs unchanged on SQLite, SQL Server and MySQL.

---

## Screenshots

| Login | Students & Courses | ER Diagram |
|---|---|---|
| ![Login](Screenshots/App_Login.png) | ![Tab](Screenshots/App_Tab_StudentsCourses.png) | ![ER](Screenshots/ER_Diagram.png) |

### Query Results (Part 1 — SQL Server)

| Task 7 | Task 8 | Task 12 |
|---|---|---|
| ![T7](Screenshots/Part1_Task07.png) | ![T8](Screenshots/Part1_Task08.png) | ![T12](Screenshots/Part1_Task12.png) |

---

## Features

- **Full CRUD** for Students, Courses, Teachers and enrolment (Choose) records
- **Flexible search** — look up by student ID or name, course ID or name, teacher ID or name
- **Grade reports** — average score per student, per class, per course, or across all students
- **Role-based access control** — three authority levels enforced in both the UI and SQL layer
- **Portable SQL** — the same DDL runs on SQLite 3.37+, SQL Server 2014+, and MySQL 8+
- **Views** — `v_StudentCourses` and `v_AverageByStudent` simplify reporting queries
- **Referential integrity** — `ON DELETE CASCADE` on enrolments when a student leaves
- **Check constraints** — `Sex IN ('male','female')`, `EntranceAge BETWEEN 10 AND 50`, `Score BETWEEN 0 AND 100`

---

## Role Permissions

| Role | Can do |
|---|---|
| `student` | Read-only — browse students, courses, teachers |
| `admin` | INSERT / UPDATE / DELETE on Student, Course, Choose — **cannot** edit scores |
| `teacher` | UPDATE `Score` for courses **they teach only** (enforced by SQL predicate `TID = :session_tid`) |

---

## Schema (3NF)

```
Student      ( SID PK · Name · Sex · EntranceAge · EntranceYear · Class )
Teacher      ( TID PK · Name )
Course       ( CID PK · Name · PrimaryTID FK→Teacher · Credit · Grade · CanceledYear )
TeacherCourse( TID FK · CID FK · PK(TID,CID) )
Choose       ( SID FK · CID FK · TID FK · ChosenYear · Score · PK(SID,CID) )
Users        ( Username PK · Password · Role · LinkedID )
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10 |
| Database | SQLite (primary) · SQL Server (Part 1 testing) |
| GUI | Tkinter + ttk |
| DB driver | `sqlite3` (stdlib) |
| Report generation | Python + docx |

---

## How to Run

```bash
# 1. Create the database and seed sample data
python Part2/database.py

# 2. Launch the desktop app
python Part2/mis_app.py
```

**Demo credentials:**

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | admin |
| `liuwei` | `teacher123` | teacher |
| `amir` | `student123` | student |

---

## Project Layout

```
Project/
  Part1/
    Part1_SQLServer.sql    # 15 queries (SQL Server dialect)
    Part1_SQLite.sql       # same queries, SQLite dialect
    Part1_results.txt      # captured output
  Part2/
    schema.sql             # DDL — creates all tables + views + triggers
    database.py            # seed data + DB helper functions
    mis_app.py             # Tkinter application (login + tabbed main window)
    scut_mis.db            # SQLite database (auto-created)
  Documents/
    Database_Design_Document.md   # ER description, 3NF proof, schema commentary
    Program_Manual.md             # how to run, screenshots guide
  Screenshots/             # ER diagram + Part1 query results + Part2 app screens
```

---

## Part 1 — SQL Queries Covered

15 tasks across join, aggregation, subquery, set operation, view, and trigger categories including:

- Students who have chosen every course taught by a given teacher
- Courses with average score above the overall average
- Students ranked by GPA within their class
- Trigger to prevent enrolment after a course is cancelled

Full query list and captured results: [`Part1/Part1_results.txt`](Part1/Part1_results.txt)

---

## What I Learned

- **3NF design** — eliminating transitive dependencies across five related entities with composite primary keys
- **Role enforcement at two layers** — hiding UI tabs is cosmetic; the real guard is the SQL `WHERE TID = :session_tid` predicate that makes score tampering impossible even via raw SQL
- **Portability** — writing SQL that survives three engines by avoiding engine-specific functions (no `GETDATE()`, no `NOW()`, natural primary keys everywhere)
- **Cascade delete** — understanding when `ON DELETE CASCADE` is the right choice vs. soft-delete flags

---

## My Role

Database schema design, full DDL, all 15 SQL queries (Part 1), `database.py` seed module, `mis_app.py` Tkinter application, role-based access logic, screenshots.

---

## Team

| Member | Student ID |
|---|---|
| Bakbergen Amir | 202469990559 |
| Bakbergen Alen | 202469990562 |

*Part II experiment — Database System Concepts course*
