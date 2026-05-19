# Database Design Document
## SCUT Computer Science College – Management Information System

**Authors**
* Bakbergen Amir – 202469990559
* Bakbergen Alen – 202469990562

---

## 1. Purpose

This document describes the database schema used by the Computer Science
College Management Information System (MIS) that is delivered as
Part II of the *Database System Concepts* experiment. The system records,
modifies, queries and reports on the information of students, courses,
teachers and course choosing.

## 2. Conceptual model (ER description)

Four entities and one weak (associative) entity participate in the model:

| Entity / Relation | Role |
|---|---|
| **Student**     | a person enrolled in the college |
| **Course**      | one course in the college's catalogue |
| **Teacher**     | a person able to teach one or more courses |
| **TeacherCourse** | M : N relationship – which teachers can teach which course |
| **Choose**      | the act of a student enrolling in a course given by a teacher in a particular year (M : N : N relationship between Student, Course, Teacher) |

Relationships
* Student `1 — N` Choose `N — 1` Course
* Teacher `1 — N` Choose `N — 1` Course
* Teacher `M — N` Course (via *TeacherCourse*)

Cardinalities and business rules
1. `Student.SID` is exactly **10 characters**.
2. `Teacher.TID` is exactly **5 characters**.
3. `Course.CID` is exactly **7 characters**.
4. `Student.Sex` ∈ {`male`, `female`}.
5. `Student.EntranceAge` ∈ [10, 50].
6. `Course.CanceledYear` may be NULL (course is still active).
7. A student may only choose a course when *student-grade > Course.Grade*
   AND *Choose.ChosenYear < Course.CanceledYear* (if set).
8. If a student leaves the college, every related Choose record is
   removed (`ON DELETE CASCADE` on Choose.SID).

## 3. Logical schema (relations)

```
Student     ( SID  PK , Name, Sex, EntranceAge, EntranceYear, Class )
Teacher     ( TID  PK , Name )
Course      ( CID  PK , Name, PrimaryTID FK→Teacher,
              Credit, Grade, CanceledYear )
TeacherCourse ( TID FK , CID FK , PK(TID,CID) )
Choose      ( SID FK , CID FK , TID FK ,
              ChosenYear, Score , PK(SID,CID) )
Users       ( Username PK , Password , Role , LinkedID )
```

The schema is in **3NF**:
* every non-key attribute depends only on the whole primary key of its
  table (Choose has a composite key SID + CID);
* there are no transitive dependencies (e.g. *teacher name* is not stored
  in Choose, only the teacher ID).

## 4. SQL DDL

The complete DDL is in `Project/Part2/schema.sql`. Below is an excerpt
showing the central tables.

```sql
CREATE TABLE Student (
    SID         CHAR(10)    PRIMARY KEY CHECK (length(SID) = 10),
    Name        VARCHAR(30) NOT NULL,
    Sex         VARCHAR(6)  NOT NULL CHECK (Sex IN ('male','female')),
    EntranceAge INTEGER     NOT NULL CHECK (EntranceAge BETWEEN 10 AND 50),
    EntranceYear INTEGER    NOT NULL,
    Class       VARCHAR(20) NOT NULL
);

CREATE TABLE Teacher (
    TID  CHAR(5)     PRIMARY KEY CHECK (length(TID) = 5),
    Name VARCHAR(30) NOT NULL
);

CREATE TABLE Course (
    CID          CHAR(7)     PRIMARY KEY CHECK (length(CID) = 7),
    Name         VARCHAR(60) NOT NULL,
    PrimaryTID   CHAR(5)     NOT NULL,
    Credit       DECIMAL(4,1) NOT NULL CHECK (Credit > 0),
    Grade        INTEGER     NOT NULL CHECK (Grade BETWEEN 1 AND 4),
    CanceledYear INTEGER,
    FOREIGN KEY (PrimaryTID) REFERENCES Teacher(TID)
);

CREATE TABLE TeacherCourse (
    TID CHAR(5), CID CHAR(7),
    PRIMARY KEY (TID, CID),
    FOREIGN KEY (TID) REFERENCES Teacher(TID) ON DELETE CASCADE,
    FOREIGN KEY (CID) REFERENCES Course(CID)  ON DELETE CASCADE
);

CREATE TABLE Choose (
    SID        CHAR(10), CID CHAR(7), TID CHAR(5),
    ChosenYear INTEGER, Score DECIMAL(5,2),
    PRIMARY KEY (SID, CID),
    FOREIGN KEY (SID) REFERENCES Student(SID) ON DELETE CASCADE,
    FOREIGN KEY (CID) REFERENCES Course(CID),
    FOREIGN KEY (TID) REFERENCES Teacher(TID),
    CHECK (Score IS NULL OR (Score BETWEEN 0 AND 100))
);

CREATE TABLE Users (
    Username VARCHAR(30) PRIMARY KEY,
    Password VARCHAR(60) NOT NULL,
    Role     VARCHAR(15) NOT NULL CHECK (Role IN ('admin','teacher','student')),
    LinkedID VARCHAR(15)
);
```

## 5. Useful views

```sql
-- v_StudentCourses : every student joined with the courses they chose
CREATE VIEW v_StudentCourses AS
SELECT  s.SID, s.Name AS StudentName, s.Class,
        c.CID, c.Name AS CourseName, t.Name AS Teacher,
        ch.ChosenYear, ch.Score
FROM    Student s
LEFT JOIN Choose ch ON ch.SID = s.SID
LEFT JOIN Course c  ON c.CID  = ch.CID
LEFT JOIN Teacher t ON t.TID  = ch.TID;

-- v_AverageByStudent
CREATE VIEW v_AverageByStudent AS
SELECT  s.SID, s.Name, ROUND(AVG(ch.Score),2) AS AverageScore
FROM    Student s
LEFT JOIN Choose ch ON ch.SID = s.SID
GROUP BY s.SID, s.Name;
```

## 6. Authority model

Three roles are defined in the `Users` table:

| Role      | Capabilities                                                             |
|-----------|--------------------------------------------------------------------------|
| `student` | read-only – browse student / course / teacher information               |
| `admin`   | can INSERT / UPDATE / DELETE on Student, Course, Choose **except** Score|
| `teacher` | can UPDATE the `Score` of records of courses *they themselves teach*    |

In the application this is enforced in two layers:

1. The login screen establishes `(role, linked_id)` for the session.
2. The main window only shows the editing tabs that are appropriate for
   the role; SQL UPDATE statements that target the `Score` column of
   `Choose` always include a `TID = :session_tid` predicate so that even
   a malicious client cannot modify scores belonging to other teachers.

## 7. Sample data overview

The seed data in `database.py` populates the database with:

* 5 teachers, 7 courses (one cancelled in 2024), 3 student classes,
  8 students and 14 course-choosing rows.
* 9 demo users (`admin / admin123`, `liuwei / teacher123`,
  `amir / student123`, …).

## 8. Notes on portability

The DDL is written in plain SQL. The same script runs on
**SQL Server**, **MySQL** and **SQLite** with only minor changes
(`AUTO_INCREMENT` is not needed because all IDs are natural keys; the
`CHECK` constraints are honoured by all three engines from version
8.0 / 2014 / 3.37 respectively).
