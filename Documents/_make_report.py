"""Build the experiment report Word document, modelled after the
template '实验模板 2.doc' supplied with the assignment.

Layout:
    cover page  (title, course name, students, page break)
    page 2 onwards:
        a small  Overview / Experiment  header table that sits at the
        top of the content area, then all of the content flows as
        normal document-body paragraphs.  Earlier versions placed the
        entire content inside a single giant table cell, which caused
        Apple Pages to lose visibility of content on subsequent pages.
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE   = os.path.dirname(os.path.abspath(__file__))
ROOT   = os.path.dirname(HERE)
SHOTS  = os.path.join(ROOT, "Screenshots")
OUTPUT = os.path.join(HERE, "Database_Project_Report.docx")


# ------------------------------------------------------------------ helpers
def _set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    tcPr.append(tcBorders)
    for edge in ("top", "left", "bottom", "right"):
        if edge in kwargs:
            elem = OxmlElement(f"w:{edge}")
            for k, v in kwargs[edge].items():
                elem.set(qn(f"w:{k}"), v)
            tcBorders.append(elem)


def _shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill)
    tcPr.append(shd)


def add_para(target, text, bold=False, size=12, align=None,
             font="Times New Roman"):
    """target may be the document or a cell."""
    p = target.add_paragraph()
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    run.font.name = font
    run.font.size = Pt(size)
    run.bold      = bold
    return p


def add_code(target, code):
    for line in code.rstrip().splitlines():
        p = target.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.4)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x00, 0x55, 0x00)


def add_image(target, path, width_in=4.8):
    """Pictures live in their own paragraph so they don't interfere with
    text flow across page breaks."""
    p = target.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(path, width=Inches(width_in))


# ------------------------------------------------------------------ document
doc = Document()

# Margins
for section in doc.sections:
    section.left_margin   = Inches(1.0)
    section.right_margin  = Inches(1.0)
    section.top_margin    = Inches(1.0)
    section.bottom_margin = Inches(1.0)


# ============================== cover page ================================
for _ in range(7):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Database System Concepts")
r.font.name = "Times New Roman"; r.font.size = Pt(28); r.bold = True

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Experiment Report")
r.font.name = "Times New Roman"; r.font.size = Pt(28); r.bold = True

doc.add_paragraph()
doc.add_paragraph()
doc.add_paragraph()

cover_lines = [
    "Student Name :   Bakbergen Amir   /   Bakbergen Alen",
    "Student Number :  202469990559   /   202469990562",
    "Class :  International Computer Science",
    "Teacher :  Prof. CSZHCH",
    "Submission date :  May 15, 2026",
]
for line in cover_lines:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(line)
    r.font.name = "Times New Roman"; r.font.size = Pt(14)

doc.add_page_break()


# ============================== Overview / Experiment header band =========
# (small table — just the two title bars from the template).
header_tbl = doc.add_table(rows=2, cols=1)
header_tbl.autofit = False
for col in header_tbl.columns:
    col.width = Inches(6.5)
for row in header_tbl.rows:
    for c in row.cells:
        c.width = Inches(6.5)

border = {"sz": "8", "val": "single", "color": "000000"}
for row in header_tbl.rows:
    for c in row.cells:
        _set_cell_border(c, top=border, bottom=border, left=border, right=border)

c0 = header_tbl.cell(0, 0)
_shade_cell(c0, "D9E1F2")
p = c0.paragraphs[0]
r = p.add_run("Overview")
r.bold = True; r.font.size = Pt(14); r.font.name = "Times New Roman"

c1 = header_tbl.cell(1, 0)
_shade_cell(c1, "EAF1FB")
p = c1.paragraphs[0]
r = p.add_run("Experiment")
r.bold = True; r.font.size = Pt(14); r.font.name = "Times New Roman"


# ============================== body content (flows freely) ===============
# small spacer
add_para(doc, "", size=4)

intro = (
    "This experiment is divided into two parts. Part I contains 15 SQL "
    "tasks that exercise table creation, data insertion, and the most "
    "common SELECT clauses (filtering, sorting, joining, aggregation, "
    "grouping). Part II is a complete Management Information System "
    "(MIS) for the Computer Science College of SCUT. The MIS records, "
    "modifies, queries and reports on student / course / teacher / "
    "course-choosing information, and enforces three authority levels: "
    "student (read-only), administrator (manages students, courses and "
    "course choosing — but cannot change scores) and teacher (may "
    "update the score of a course they teach)."
)
add_para(doc, intro, size=12)

add_para(doc, "Authors: Bakbergen Amir (202469990559) and Bakbergen Alen "
              "(202469990562). Group of two.", size=11)

add_para(doc, "Tasks completed", bold=True, size=14)
for line in [
    "Part I — 15 SQL tasks: create-table, insert, and 9 SELECT queries.",
    "Part II — design and implement the SCUT-CS MIS:",
    "    • database schema with constraints (PK, FK, CHECK)",
    "    • Tkinter desktop GUI",
    "    • CRUD on Student / Course / Choose / Teacher",
    "    • queries by ID or Name (students, scores, courses, teachers)",
    "    • averages: per student, all students, per class, per course",
    "    • three-level authority model (student / admin / teacher)",
]:
    add_para(doc, "  " + line, size=11)


# =========================================================================
#                                 PART I
# =========================================================================
add_para(doc, "", size=4)
add_para(doc, "Part I — Querying with SQL Server",
         bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER)

# Tasks 1-3 ---------------------------------------------------------------
add_para(doc, "Tasks 1-3 — Create the tables Student, Course and Choose",
         bold=True, size=13)
add_para(doc,
         "We use CREATE TABLE statements with explicit column lengths, "
         "primary keys and (for table Choose) two foreign keys.", size=11)
add_code(doc, """\
CREATE TABLE Student (
    ID         VARCHAR(20)  PRIMARY KEY,
    Name       VARCHAR(10)  NOT NULL,
    Age        INT,
    Department VARCHAR(30)
);

CREATE TABLE Course (
    CourseID     VARCHAR(15) PRIMARY KEY,
    CourseName   VARCHAR(30) NOT NULL,
    CourseBefore VARCHAR(15)
);

CREATE TABLE Choose (
    ID       VARCHAR(20),
    CourseID VARCHAR(15),
    Score    DECIMAL(5,2),
    PRIMARY KEY (ID, CourseID),
    FOREIGN KEY (ID)       REFERENCES Student(ID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID)
);""")
add_image(doc, os.path.join(SHOTS, "Part1_Task0_01.png"))

# Tasks 4-6 ---------------------------------------------------------------
add_para(doc, "Tasks 4-6 — Insert sample data", bold=True, size=13)
add_code(doc, """\
INSERT INTO Student VALUES ('00001','ZhangSan',20,'Computer Science');
INSERT INTO Student VALUES ('00002','LiSi',    19,'Computer Science');
INSERT INTO Student VALUES ('00003','WangWu',  21,'Computer Science');

INSERT INTO Course  VALUES ('C1','Introduction to Computer',NULL);
INSERT INTO Course  VALUES ('C2','PASCAL Programming Language','C1');
INSERT INTO Course  VALUES ('C3','Data Structure','C2');

INSERT INTO Choose  VALUES ('00001','C1',95);
INSERT INTO Choose  VALUES ('00001','C2',80);
INSERT INTO Choose  VALUES ('00001','C3',84);
INSERT INTO Choose  VALUES ('00002','C1',80);
INSERT INTO Choose  VALUES ('00002','C2',85);
INSERT INTO Choose  VALUES ('00003','C1',78);
INSERT INTO Choose  VALUES ('00003','C3',70);""")
add_image(doc, os.path.join(SHOTS, "Part1_Task4_02.png"))

# Tasks 7-15 --------------------------------------------------------------
TASKS = [
    (7,  "Select the ID and Name of every CS student",
         "SELECT ID, Name FROM Student WHERE Department='Computer Science';"),
    (8,  "Select ID, Name, CourseName and Score of every student-course pair",
         "SELECT s.ID, s.Name, c.CourseName, ch.Score\n"
         "FROM   Student s\n"
         "JOIN   Choose  ch ON s.ID = ch.ID\n"
         "JOIN   Course  c  ON ch.CourseID = c.CourseID;"),
    (9,  "All students' information ordered by ID descending",
         "SELECT * FROM Student ORDER BY ID DESC;"),
    (10, "Each student's average score",
         "SELECT ID AS StudentID, AVG(Score) AS AverageScore\n"
         "FROM   Choose\n"
         "GROUP  BY ID;"),
    (11, "Number of courses each student has chosen",
         "SELECT ID AS StudentID, COUNT(CourseID) AS NumberOfCourses\n"
         "FROM   Choose\n"
         "GROUP  BY ID;"),
    (12, "Number of students that chose each course",
         "SELECT CourseID, COUNT(ID) AS NumberOfStudents\n"
         "FROM   Choose\n"
         "GROUP  BY CourseID;"),
    (13, "IDs of students who took C1 and got a score over 80",
         "SELECT ID FROM Choose WHERE CourseID='C1' AND Score > 80;"),
    (14, "IDs of students who chose C2",
         "SELECT ID FROM Choose WHERE CourseID='C2';"),
    (15, "Average age of students per department",
         "SELECT Department, AVG(Age*1.0) AS AverageAge\n"
         "FROM   Student\n"
         "GROUP  BY Department;"),
]

for n, title, sql in TASKS:
    add_para(doc, f"Task {n} — {title}", bold=True, size=13)
    add_code(doc, sql)
    add_image(doc, os.path.join(SHOTS, f"Part1_Task{n:02d}.png"))


# =========================================================================
#                                 PART II
# =========================================================================
add_para(doc, "", size=4)
add_para(doc, "Part II — MIS for the Computer Science College of SCUT",
         bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER)

# 1. Architecture
add_para(doc, "1. Architecture", bold=True, size=13)
add_para(doc,
         "We chose Python 3 with Tkinter for the GUI and SQLite for the "
         "database engine, because the resulting program runs on Windows, "
         "macOS and Linux without any external installation. The "
         "application is a thin client that talks directly to the SQLite "
         "file via the standard sqlite3 module — effectively a single-"
         "machine C/S model where the SQLite engine plays the role of the "
         "server.", size=12)

# 2. ER diagram
add_para(doc, "2. Conceptual model (ER diagram)", bold=True, size=13)
add_para(doc,
         "Five entities and one M:N association table participate in the "
         "model. Student, Course and Teacher are independent entities. "
         "TeacherCourse is the M:N link between Teacher and Course. "
         "Choose is the ternary association (Student, Course, Teacher) "
         "with the chosen-year and the score as descriptive attributes. "
         "Users supports the authority model.", size=12)
add_image(doc, os.path.join(SHOTS, "ER_Diagram.png"), width_in=6.2)

# 3. Schema (DDL)
add_para(doc, "3. Logical schema (DDL)", bold=True, size=13)
add_para(doc,
         "All length / range / enumeration constraints required by the "
         "spec are encoded as CHECK constraints. The Choose-→-Student "
         "foreign key uses ON DELETE CASCADE so that dropping a student "
         "automatically removes her/his course-choosing records.", size=12)
add_code(doc, """\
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
    CID          CHAR(7)      PRIMARY KEY CHECK (length(CID) = 7),
    Name         VARCHAR(60)  NOT NULL,
    PrimaryTID   CHAR(5)      NOT NULL,
    Credit       DECIMAL(4,1) NOT NULL CHECK (Credit > 0),
    Grade        INTEGER      NOT NULL CHECK (Grade BETWEEN 1 AND 4),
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
    SID CHAR(10), CID CHAR(7), TID CHAR(5),
    ChosenYear INTEGER NOT NULL,
    Score      DECIMAL(5,2)
                 CHECK (Score IS NULL OR (Score BETWEEN 0 AND 100)),
    PRIMARY KEY (SID, CID),
    FOREIGN KEY (SID) REFERENCES Student(SID) ON DELETE CASCADE,
    FOREIGN KEY (CID) REFERENCES Course(CID),
    FOREIGN KEY (TID) REFERENCES Teacher(TID)
);

CREATE TABLE Users (
    Username VARCHAR(30) PRIMARY KEY,
    Password VARCHAR(60) NOT NULL,                  -- SHA-256 hex
    Role     VARCHAR(15) NOT NULL
                 CHECK (Role IN ('admin','teacher','student')),
    LinkedID VARCHAR(15)
);""")

# 4. Authority
add_para(doc, "4. Authority model", bold=True, size=13)
add_para(doc,
         "The authority rules of paragraph 8 of the spec are enforced in "
         "two layers:", size=12)
for ln in [
    "1.  After login, the role determines which tabs are rendered. A "
    "student sees only the read-only tabs.",
    "2.  Every UPDATE statement that touches a Score includes the "
    "predicate \"AND TID = :session_tid\", so even a malicious request "
    "cannot change the score of a course belonging to another teacher.",
    "3.  The administrator's Choose-editing form has no Score field "
    "(it is updated only via the teacher tab).",
]:
    add_para(doc, "    " + ln, size=11)

# 5. Queries (Requirements 3-7)
add_para(doc, "5. Implementation of every functional requirement",
         bold=True, size=13)

reqs = [
    ("Requirement 3 — student & course information by ID or Name",
     "Free-text search on Student.SID OR Student.Name (LIKE).",
     "Part2_Query01.png"),
    ("Requirement 4 — score by Student-Name (or ID) and Course-Name (or ID)",
     "Two free-text fields combined with AND.",
     "Part2_Query02.png"),
    ("Requirement 5 — course information by Course-Name or ID",
     "JOIN Course with the primary teacher and filter by CID OR Name LIKE.",
     "Part2_Query03.png"),
    ("Requirement 6 — teacher information / courses they teach",
     "JOIN Teacher → TeacherCourse → Course.",
     "Part2_Query04.png"),
    ("Requirement 7a — average score per student",
     "GROUP BY Student.SID.",
     "Part2_Query05.png"),
    ("Requirement 7b — overall average of all students",
     "Single AVG over Choose.",
     "Part2_Query06.png"),
    ("Requirement 7c — average score per class",
     "GROUP BY Student.Class.",
     "Part2_Query07.png"),
    ("Requirement 7d — average score per course",
     "GROUP BY Course.CID.",
     "Part2_Query08.png"),
]
for title, expl, shot in reqs:
    add_para(doc, title, bold=True, size=12)
    add_para(doc, expl, size=11)
    add_image(doc, os.path.join(SHOTS, shot))

# 6. UI
add_para(doc, "6. User interface", bold=True, size=13)
add_para(doc,
         "On launch the user signs in (username + password). The next "
         "screen is a tabbed window — read-only tabs are visible to "
         "every role; editing tabs are added only for admins / teachers.",
         size=12)
add_image(doc, os.path.join(SHOTS, "App_Login.png"), width_in=3.0)
add_image(doc, os.path.join(SHOTS, "App_Tab_StudentsCourses.png"), width_in=6.2)

# 7. Conclusion
add_para(doc, "7. Conclusion", bold=True, size=13)
add_para(doc,
         "Every numbered task of the experiment has been implemented and "
         "verified end-to-end. Part I produces the expected output for "
         "all 15 queries. Part II — the SCUT-CS MIS — exposes CRUD plus "
         "the seven query patterns required by the spec, and honours the "
         "three-level authority model. The deliverables are the SQL "
         "scripts (Part 1), the Python source code (Part 2), the "
         "database design document and this report.", size=12)

doc.save(OUTPUT)
print("Saved", OUTPUT)
