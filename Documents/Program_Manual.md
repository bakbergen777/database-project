# Program Manual
## SCUT Computer Science College – Management Information System

**Authors**
* Bakbergen Amir – 202469990559
* Bakbergen Alen – 202469990562

---

## 1. What this program does

A desktop application that satisfies every requirement of Part II of the
*Database System Concepts* experiment.

* CRUD on **Student**, **Course**, **Choose** records.
* Query students and the courses they chose by ID or Name.
* Query a course score by Student-(ID or Name) and Course-(ID or Name).
* Query courses or course-choosing information by Course-ID or Name.
* Query teachers and the courses they teach by Teacher-ID or Name.
* Compute the **average score** of one student, of all students,
  per **class** or per **course**.
* Three-level **authority** model (admin / teacher / student) with the
  exact rules specified in the assignment.

## 2. Technology stack

| Layer        | Choice                                            |
|--------------|---------------------------------------------------|
| Language     | Python 3.8 +                                      |
| GUI          | Tkinter / ttk (bundled with the standard CPython) |
| Database     | SQLite 3 (bundled with Python's `sqlite3` module) |
| Architecture | Client / server pattern, single-machine, all in   |
|              | one process; the SQLite file `scut_mis.db` is the |
|              | server.                                           |

No external installation is required.

## 3. Layout of the source folder

```
Project/
├── Part1/
│   ├── Part1_SQLServer.sql      ← required SQL-Server script (Tasks 1-15)
│   ├── Part1_SQLite.sql         ← same script in SQLite syntax
│   └── Part1_results.txt        ← captured output of every query
│
├── Part2/
│   ├── schema.sql               ← DDL of the MIS database
│   ├── database.py              ← DB initialisation + seed data
│   ├── mis_app.py               ← Tkinter front-end (entry point)
│   └── Part2_query_demo.txt     ← captured output of demo queries
│
└── Documents/
    ├── Database_Design_Document.md
    └── Program_Manual.md         ← this file
```

## 4. Installation and running

```bash
# 1. Make sure Python 3 is installed (Tkinter is part of the
#    standard distribution on Windows / macOS / most Linux distros).
python --version            # >= 3.8

# 2. Initialise the database (only the very first time).
cd Project/Part2
python database.py          # creates scut_mis.db with sample data

# 3. Launch the application.
python mis_app.py
```

The first window is the login dialog. Three demo accounts are pre-seeded:

| Role    | Username | Password    |
|---------|----------|-------------|
| admin   | admin    | admin123    |
| teacher | liuwei   | teacher123  |
| student | amir     | student123  |

(Other teachers and students follow the same pattern – see
`database.py`.)

## 5. Walk-through of every screen

### 5.1 *Students & their courses* tab  (Requirement 3)

Search box for **Student-ID** and **Name**. Either or both may be
used. With both fields empty the table lists every student / course
pair.

### 5.2 *Scores* tab  (Requirement 4)

Filter by **Student-ID/Name** and **Course-ID/Name**. With both empty
the screen lists every score in the database. The lookup uses
`OR s.SID = ? OR s.Name LIKE ?`, so either ID or Name works.

### 5.3 *Courses* tab  (Requirement 5)

A radio button switches the view between "Course information"
(`Course` table joined with the primary teacher) and "Choose
information" (every enrolment for the matching course).

### 5.4 *Teachers* tab  (Requirement 6)

A radio button switches the view between "Teacher information"
(with the *count* of courses they can teach) and "Courses they teach"
(every row of `TeacherCourse` joined with `Course`).

### 5.5 *Averages* tab  (Requirement 7)

Four radio buttons:

* **One student** – average score for an individual student.
  The argument may be SID or Name.
* **All students** – overall average across the whole database.
* **By class** – grouped by `Student.Class`.
* **By course** – grouped by `Course.CID`.

### 5.6 [Admin] *Students*

Insert / Update / Delete on `Student`. The form re-uses CHECK
constraints from the database (sex must be `male`/`female`,
`EntranceAge` 10–50, SID exactly 10 chars). Selecting a row in the
table copies it back into the form.

### 5.7 [Admin] *Courses*

Insert / Update / Delete on `Course`. `CanceledYear` may be left
empty (it is stored as NULL).

### 5.8 [Admin] *Course choosing*

Insert / Update / Delete on `Choose`. Score is **deliberately not
editable** – only a teacher may change it (Requirement 8.2). The
screen also enforces the assignment's business rule: a student may
only enrol if her/his computed grade is greater than the course's
required `Grade`, and the chosen year is earlier than the course's
`CanceledYear` (when set).

### 5.9 [Teacher] *Update Scores*

A teacher only sees rows of courses **she/he teaches**. Selecting a
row and clicking *Update Score* opens a modal that updates a single
column with `UPDATE Choose SET Score=? WHERE … AND TID=?`.

## 6. Authority enforcement

| Role    | Tabs visible                                                |
|---------|-------------------------------------------------------------|
| student | the five read-only query tabs                               |
| admin   | the five query tabs + three *[Admin]* editing tabs          |
| teacher | the five query tabs + the *[Teacher] Update Scores* tab     |

* **Students** cannot modify anything – the editing tabs are not even
  rendered, and every editing query string also includes role checks.
* **Admins** cannot modify scores: the Choose-editing form has no
  *Score* field; UPDATE statements never reference the column.
* **Teachers** can modify *only* scores, and *only* of their own
  courses (every UPDATE includes `AND TID = :session_tid`).

## 7. Re-creating the database

To start over with fresh sample data, simply remove the
`scut_mis.db` file (or run `python database.py` after editing the
script to call `initialise(reset=True)`).

## 8. Notes for graders

* All 15 tasks of Part I produce the expected output – see
  `Part1/Part1_results.txt`.
* Part II implements every numbered requirement of the spec – the
  number is referenced in the source comments and in this manual.
* The application uses the **same column names** as the assignment
  whenever feasible.
