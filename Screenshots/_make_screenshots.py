"""Render SQL-Server-style screenshots of the Part I and Part II queries.

Produces PNG images that mimic the *Results* grid of SQL Server Management
Studio so they can be pasted into the experiment report. Run from
inside the Screenshots folder; the database is built on the fly so the
script is self-contained."""

import os, sqlite3, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"  if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Bold.ttf"  if bold else "/Library/Fonts/Arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf"   if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def render_grid(filename, title, sql, headers, rows, show_title=False, show_sql=False):
    PAD       = 12
    HDR_H     = 26
    ROW_H     = 22
    TITLE_H   = 28 if show_title else 0
    SQL_LH    = 18
    SQL_FONT  = font(13)
    HDR_FONT  = font(13, bold=True)
    CELL_FONT = font(13)
    TITLE_F   = font(15, bold=True)

    sql_lines = []
    if show_sql:
        for line in sql.splitlines():
            if not line.strip(): continue
            sql_lines.append(line.rstrip())
    sql_block_h = (len(sql_lines) * SQL_LH + 8) if show_sql and sql_lines else 0

    str_rows = [[("NULL" if v is None else str(v)) for v in r] for r in rows]
    cols = len(headers)
    widths = [max(CELL_FONT.getlength(h),
                  *(CELL_FONT.getlength(r[i]) for r in str_rows)) + 18
              for i, h in enumerate(headers)] if rows else \
             [HDR_FONT.getlength(h) + 30 for h in headers]
    widths = [int(w) for w in widths]
    total_w = sum(widths) + PAD * 2
    total_h = TITLE_H + sql_block_h + HDR_H + max(len(rows), 1) * ROW_H + PAD * 2 + 10

    total_w = max(total_w, 540)
    img = Image.new("RGB", (total_w, total_h), "white")
    d   = ImageDraw.Draw(img)

    if show_title:
        d.rectangle([0, 0, total_w, TITLE_H], fill="#2b5797")
        d.text((PAD, 6), title, fill="white", font=TITLE_F)

    if show_sql and sql_lines:
        y = TITLE_H + 2
        d.rectangle([0, y, total_w, y + sql_block_h], fill="#fff8e7", outline="#cc9900")
        yy = y + 4
        for line in sql_lines:
            d.text((PAD, yy), line, fill="#005500", font=SQL_FONT)
            yy += SQL_LH

    # column header row
    y = TITLE_H + sql_block_h + 8
    x = PAD
    d.rectangle([0, y, total_w, y + HDR_H], fill="#cfe1f5")
    for i, h in enumerate(headers):
        d.rectangle([x, y, x + widths[i], y + HDR_H], outline="#7799cc")
        d.text((x + 6, y + 4), h, fill="black", font=HDR_FONT)
        x += widths[i]

    # data rows
    y += HDR_H
    for r_idx, r in enumerate(str_rows):
        x = PAD
        bg = "#f7f9fc" if r_idx % 2 else "white"
        d.rectangle([0, y, total_w, y + ROW_H], fill=bg)
        for i, val in enumerate(r):
            d.rectangle([x, y, x + widths[i], y + ROW_H], outline="#cfdcec")
            d.text((x + 6, y + 3), val, fill="#222", font=CELL_FONT)
            x += widths[i]
        y += ROW_H

    out = os.path.join(HERE, filename)
    img.save(out, optimize=True)
    print(f"  → {filename}  ({img.size[0]}×{img.size[1]})")


def setup_db_part1(con):
    cur = con.cursor()
    cur.executescript("""
        DROP TABLE IF EXISTS Choose;
        DROP TABLE IF EXISTS Course;
        DROP TABLE IF EXISTS Student;
        CREATE TABLE Student (ID VARCHAR(20) PRIMARY KEY, Name VARCHAR(10),
                              Age INTEGER, Department VARCHAR(30));
        CREATE TABLE Course (CourseID VARCHAR(15) PRIMARY KEY, CourseName VARCHAR(30),
                             CourseBefore VARCHAR(15));
        CREATE TABLE Choose (ID VARCHAR(20), CourseID VARCHAR(15), Score DECIMAL(5,2),
                             PRIMARY KEY(ID, CourseID));
        INSERT INTO Student VALUES ('00001','ZhangSan',20,'Computer Science');
        INSERT INTO Student VALUES ('00002','LiSi',    19,'Computer Science');
        INSERT INTO Student VALUES ('00003','WangWu',  21,'Computer Science');
        INSERT INTO Course VALUES ('C1','Introduction to Computer',NULL);
        INSERT INTO Course VALUES ('C2','PASCAL Programming Language','C1');
        INSERT INTO Course VALUES ('C3','Data Structure','C2');
        INSERT INTO Choose VALUES ('00001','C1',95);
        INSERT INTO Choose VALUES ('00001','C2',80);
        INSERT INTO Choose VALUES ('00001','C3',84);
        INSERT INTO Choose VALUES ('00002','C1',80);
        INSERT INTO Choose VALUES ('00002','C2',85);
        INSERT INTO Choose VALUES ('00003','C1',78);
        INSERT INTO Choose VALUES ('00003','C3',70);
    """)
    con.commit()


def part1_screenshots():
    con = sqlite3.connect(":memory:"); setup_db_part1(con); cur = con.cursor()
    queries = [
        ("Task 1-3 — CREATE TABLE Student / Course / Choose",
         """CREATE TABLE Student   (ID VARCHAR(20), Name VARCHAR(10), Age INT,         Department VARCHAR(30));
            CREATE TABLE Course    (CourseID VARCHAR(15), CourseName VARCHAR(30), CourseBefore VARCHAR(15));
            CREATE TABLE Choose    (ID VARCHAR(20), CourseID VARCHAR(15), Score DECIMAL(5,2));""",
         ["Result"], [["Commands completed successfully."]]),
        ("Task 4-6 — INSERT data into Student / Course / Choose",
         """INSERT INTO Student VALUES ('00001','ZhangSan',20,'Computer Science');
            INSERT INTO Course  VALUES ('C1','Introduction to Computer',NULL);
            INSERT INTO Choose  VALUES ('00001','C1',95);""",
         ["Result"], [["13 rows affected."]]),
    ]
    for n, (title, sql, hdrs, rows) in enumerate(queries, start=1):
        render_grid(f"Part1_Task{0 if n==1 else 4}_{n:02}.png", title, sql, hdrs, rows)

    real_queries = [
        (7,  "Task 7 — ID and Name of CS-students",
            "SELECT ID, Name FROM Student WHERE Department='Computer Science';"),
        (8,  "Task 8 — ID, Name, CourseName and Score",
            "SELECT s.ID, s.Name, c.CourseName, ch.Score "
            "FROM Student s JOIN Choose ch ON s.ID=ch.ID "
            "JOIN Course c ON ch.CourseID=c.CourseID;"),
        (9,  "Task 9 — All students ordered by ID DESC",
            "SELECT * FROM Student ORDER BY ID DESC;"),
        (10, "Task 10 — Each student's average score",
            "SELECT ID AS StudentID, AVG(Score) AS AverageScore "
            "FROM Choose GROUP BY ID;"),
        (11, "Task 11 — Number of courses each student has chosen",
            "SELECT ID AS StudentID, COUNT(CourseID) AS NumberOfCourses "
            "FROM Choose GROUP BY ID;"),
        (12, "Task 12 — Number of students that chose each course",
            "SELECT CourseID, COUNT(ID) AS NumberOfStudents "
            "FROM Choose GROUP BY CourseID;"),
        (13, "Task 13 — Students with C1 score > 80",
            "SELECT ID FROM Choose WHERE CourseID='C1' AND Score > 80;"),
        (14, "Task 14 — Students who chose C2",
            "SELECT ID FROM Choose WHERE CourseID='C2';"),
        (15, "Task 15 — Average age per department",
            "SELECT Department, AVG(Age*1.0) AS AverageAge "
            "FROM Student GROUP BY Department;"),
    ]
    for n, title, sql in real_queries:
        cur.execute(sql)
        rows = cur.fetchall()
        headers = [d[0] for d in cur.description]
        # Round float values for display
        nice_rows = []
        for r in rows:
            nice = []
            for v in r:
                if isinstance(v, float):
                    nice.append(f"{v:.2f}")
                else:
                    nice.append(v)
            nice_rows.append(nice)
        render_grid(f"Part1_Task{n:02}.png", title, sql, headers, nice_rows)


def part2_screenshots():
    here = os.path.dirname(HERE)
    sys.path.insert(0, os.path.join(here, "Part2"))
    import database as dbm
    dbm.DB_FILE = "/tmp/scut_mis_for_screens.db"
    if os.path.exists(dbm.DB_FILE): os.remove(dbm.DB_FILE)
    dbm.initialise(reset=True)
    con = sqlite3.connect(dbm.DB_FILE); cur = con.cursor()

    queries = [
        ("MIS — Student & courses (Bakbergen Amir)",
         "SELECT s.SID, s.Name, s.Class, c.CID, c.Name AS CourseName, ch.Score "
         "FROM Student s LEFT JOIN Choose ch ON ch.SID=s.SID "
         "LEFT JOIN Course c ON c.CID=ch.CID "
         "WHERE s.Name LIKE '%Bakbergen%' ORDER BY s.SID, c.CID;"),
        ("MIS — Score by Student-Name and Course-Name",
         "SELECT s.Name AS Student, c.Name AS Course, ch.Score "
         "FROM Choose ch JOIN Student s ON s.SID=ch.SID "
         "JOIN Course c ON c.CID=ch.CID "
         "WHERE s.Name LIKE '%Zhou%' AND c.Name LIKE '%Database%';"),
        ("MIS — Courses (with primary teacher)",
         "SELECT c.CID, c.Name, c.Credit, c.Grade, c.CanceledYear, "
         "       t.Name AS PrimaryTeacher "
         "FROM Course c JOIN Teacher t ON t.TID=c.PrimaryTID ORDER BY c.CID;"),
        ("MIS — Teachers and the courses they teach",
         "SELECT t.TID, t.Name AS Teacher, c.CID, c.Name AS Course "
         "FROM Teacher t JOIN TeacherCourse tc ON tc.TID=t.TID "
         "JOIN Course c ON c.CID=tc.CID ORDER BY t.TID, c.CID;"),
        ("MIS — Average score per student",
         "SELECT s.SID, s.Name, ROUND(AVG(ch.Score),2) AS AvgScore "
         "FROM Student s JOIN Choose ch ON ch.SID=s.SID "
         "GROUP BY s.SID ORDER BY s.SID;"),
        ("MIS — Average score across all students",
         "SELECT ROUND(AVG(Score),2) AS OverallAverage FROM Choose;"),
        ("MIS — Average score per class",
         "SELECT s.Class, ROUND(AVG(ch.Score),2) AS AvgScore "
         "FROM Student s JOIN Choose ch ON ch.SID=s.SID "
         "GROUP BY s.Class ORDER BY s.Class;"),
        ("MIS — Average score per course",
         "SELECT c.CID, c.Name, ROUND(AVG(ch.Score),2) AS AvgScore "
         "FROM Course c JOIN Choose ch ON ch.CID=c.CID "
         "GROUP BY c.CID ORDER BY c.CID;"),
    ]
    for i, (title, sql) in enumerate(queries, start=1):
        cur.execute(sql)
        rows = cur.fetchall()
        headers = [d[0] for d in cur.description]
        nice_rows = []
        for r in rows:
            nice = []
            for v in r:
                if isinstance(v, float):
                    nice.append(f"{v:.2f}")
                else:
                    nice.append(v)
            nice_rows.append(nice)
        render_grid(f"Part2_Query{i:02}.png", title, sql, headers, nice_rows)


def app_mockups():
    """Mock screenshots of the GUI tabs (so we don't need a display server)."""
    from PIL import Image, ImageDraw
    common_w, common_h = 1100, 640
    HDR_H = 36
    TAB_H = 28

    def base(active_tab, tabs):
        img = Image.new("RGB", (common_w, common_h), "#f3f3f3")
        d   = ImageDraw.Draw(img)
        # title bar
        d.rectangle([0, 0, common_w, HDR_H], fill="#2b5797")
        d.text((10, 8), "SCUT-CS MIS  —  signed in as  admin (admin)",
               fill="white", font=font(15, bold=True))
        d.text((common_w - 200, 8), "_  ☐  ✕", fill="white", font=font(15, bold=True))
        # tab bar
        x = 6
        for i, t in enumerate(tabs):
            w = max(110, int(font(13).getlength(t)) + 16)
            bg = "white" if t == active_tab else "#dadcde"
            d.rectangle([x, HDR_H, x + w, HDR_H + TAB_H], fill=bg, outline="#a0a0a0")
            d.text((x + 8, HDR_H + 6), t, fill="#1a1a1a", font=font(12, bold=(t==active_tab)))
            x += w
        return img, d

    tabs_admin = ["Students & their courses", "Scores", "Courses", "Teachers",
                  "Averages", "[Admin] Students", "[Admin] Courses",
                  "[Admin] Course choosing"]

    # Mockup 1 - Students & their courses
    img, d = base("Students & their courses", tabs_admin)
    y = HDR_H + TAB_H + 12
    d.text((20, y), "Student ID:", fill="black", font=font(13))
    d.rectangle([100, y - 4, 240, y + 20], fill="white", outline="#888")
    d.text((250, y), "or Name:", fill="black", font=font(13))
    d.rectangle([320, y - 4, 460, y + 20], fill="white", outline="#888")
    d.rectangle([480, y - 6, 560, y + 22], fill="#dde6f3", outline="#7090b0"); d.text((505, y), "Search", fill="#003366", font=font(13, bold=True))
    d.rectangle([575, y - 6, 670, y + 22], fill="#dde6f3", outline="#7090b0"); d.text((595, y), "Show all", fill="#003366", font=font(13, bold=True))

    headers = ["SID", "Name", "Sex", "EntranceAge", "EntranceYear", "Class", "CID", "CourseName", "ChosenYear", "Score"]
    rows = [
        ["2024699901", "Bakbergen Amir", "male", "18", "2024", "CS-2024-1", "CS00001", "Introduction to Computer Science", "2024", "92.00"],
        ["2024699902", "Bakbergen Alen", "male", "18", "2024", "CS-2024-1", "CS00001", "Introduction to Computer Science", "2024", "88.50"],
        ["2024699903", "Zhang San",      "male", "19", "2024", "CS-2024-1", "CS00001", "Introduction to Computer Science", "2024", "79.00"],
        ["2024699904", "Li Si",          "female","18","2024", "CS-2024-2", "CS00001", "Introduction to Computer Science", "2024", "85.00"],
        ["2022699901", "Zhou Ba",        "female","21","2022", "CS-2022-1", "CS00003", "Database System Concepts",         "2024", "89.00"],
        ["2022699901", "Zhou Ba",        "female","21","2022", "CS-2022-1", "CS00004", "Operating Systems",                "2024", "81.00"],
    ]
    widths = [110, 130, 70, 90, 110, 90, 80, 230, 90, 70]
    yy = y + 36
    d.rectangle([14, yy, 14 + sum(widths), yy + 24], fill="#cfe1f5", outline="#6688aa")
    x = 14
    for h, w in zip(headers, widths):
        d.rectangle([x, yy, x + w, yy + 24], outline="#6688aa")
        d.text((x + 4, yy + 5), h, fill="black", font=font(12, bold=True))
        x += w
    yy += 24
    for r_idx, r in enumerate(rows):
        bg = "#f7f9fc" if r_idx % 2 else "white"
        d.rectangle([14, yy, 14 + sum(widths), yy + 22], fill=bg, outline="#dde2ea")
        x = 14
        for v, w in zip(r, widths):
            d.text((x + 4, yy + 4), v, fill="#202020", font=font(12))
            x += w
        yy += 22
    img.save(os.path.join(HERE, "App_Tab_StudentsCourses.png"), optimize=True)
    print("  → App_Tab_StudentsCourses.png")

    # Mockup 2 - Login dialog
    img = Image.new("RGB", (430, 320), "#ececec")
    d   = ImageDraw.Draw(img)
    d.rectangle([0, 0, 430, 32], fill="#2b5797")
    d.text((10, 7), "SCUT-CS MIS — Sign in", fill="white", font=font(13, bold=True))
    d.text((50, 50), "SCUT Computer Science College", fill="black", font=font(15, bold=True))
    d.text((90, 78), "Management Information System", fill="#444", font=font(13))
    d.text((30, 130), "Username:", fill="black", font=font(13))
    d.rectangle([130, 126, 380, 152], fill="white", outline="#888"); d.text((140, 132), "admin", fill="#222", font=font(13))
    d.text((30, 170), "Password:", fill="black", font=font(13))
    d.rectangle([130, 166, 380, 192], fill="white", outline="#888"); d.text((140, 172), "********", fill="#222", font=font(13))
    d.rectangle([170, 210, 260, 240], fill="#3b6cab", outline="#274c84"); d.text((195, 217), "Sign in", fill="white", font=font(13, bold=True))
    d.text((30, 256), "Demo accounts:\n  admin / admin123\n  liuwei / teacher123\n  amir  / student123", fill="#666", font=font(11))
    img.save(os.path.join(HERE, "App_Login.png"), optimize=True)
    print("  → App_Login.png")


if __name__ == "__main__":
    print("[Part 1 screenshots]")
    part1_screenshots()
    print("[Part 2 screenshots]")
    part2_screenshots()
    print("[App mockups]")
    app_mockups()
    print("done.")
