/* =====================================================================
   Part II - SCUT Computer Science College MIS
   Database schema (SQLite syntax, equivalent SQL Server / MySQL DDL is
   given in the design document).

   Tables
       Student            students enrolled in the college
       Teacher            teachers who can give lectures
       Course             catalogue of courses
       TeacherCourse      M:N link table between Teacher and Course
                          (a course can be taught by several teachers,
                          a teacher can teach several courses)
       Choose             course choosing / enrollment of a student
       Users              login accounts (student / teacher / admin)
   ===================================================================== */

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS Choose;
DROP TABLE IF EXISTS TeacherCourse;
DROP TABLE IF EXISTS Course;
DROP TABLE IF EXISTS Teacher;
DROP TABLE IF EXISTS Student;
DROP TABLE IF EXISTS Users;

/* ---------- Student ------------------------------------------------- */
CREATE TABLE Student (
    SID         CHAR(10)    PRIMARY KEY                              -- length is 10
                            CHECK (length(SID) = 10),
    Name        VARCHAR(30) NOT NULL,
    Sex         VARCHAR(6)  NOT NULL CHECK (Sex IN ('male','female')),
    EntranceAge INTEGER     NOT NULL CHECK (EntranceAge BETWEEN 10 AND 50),
    EntranceYear INTEGER    NOT NULL,
    Class       VARCHAR(20) NOT NULL
);

/* ---------- Teacher ------------------------------------------------- */
CREATE TABLE Teacher (
    TID  CHAR(5)     PRIMARY KEY CHECK (length(TID) = 5),            -- length is 5
    Name VARCHAR(30) NOT NULL
);

/* ---------- Course -------------------------------------------------- */
CREATE TABLE Course (
    CID          CHAR(7)     PRIMARY KEY CHECK (length(CID) = 7),    -- length is 7
    Name         VARCHAR(60) NOT NULL,
    PrimaryTID   CHAR(5)     NOT NULL,                               -- main teacher
    Credit       DECIMAL(4,1) NOT NULL CHECK (Credit > 0),
    Grade        INTEGER     NOT NULL CHECK (Grade BETWEEN 1 AND 4), -- which grade can take it
    CanceledYear INTEGER     NULL,                                   -- can be NULL
    FOREIGN KEY (PrimaryTID) REFERENCES Teacher(TID)
);

/* ---------- TeacherCourse  (which teachers can teach which course) -- */
CREATE TABLE TeacherCourse (
    TID CHAR(5) NOT NULL,
    CID CHAR(7) NOT NULL,
    PRIMARY KEY (TID, CID),
    FOREIGN KEY (TID) REFERENCES Teacher(TID) ON DELETE CASCADE,
    FOREIGN KEY (CID) REFERENCES Course(CID)  ON DELETE CASCADE
);

/* ---------- Choose -------------------------------------------------- */
CREATE TABLE Choose (
    SID        CHAR(10) NOT NULL,
    CID        CHAR(7)  NOT NULL,
    TID        CHAR(5)  NOT NULL,
    ChosenYear INTEGER  NOT NULL,
    Score      DECIMAL(5,2) NULL CHECK (Score IS NULL OR (Score BETWEEN 0 AND 100)),
    PRIMARY KEY (SID, CID),
    FOREIGN KEY (SID) REFERENCES Student(SID) ON DELETE CASCADE,    -- drop-out cleans Choose
    FOREIGN KEY (CID) REFERENCES Course(CID),
    FOREIGN KEY (TID) REFERENCES Teacher(TID)
);

/* ---------- Users (login) ------------------------------------------- */
CREATE TABLE Users (
    Username VARCHAR(30) PRIMARY KEY,
    Password VARCHAR(60) NOT NULL,                                   -- stored as sha256 hex
    Role     VARCHAR(15) NOT NULL CHECK (Role IN ('admin','teacher','student')),
    LinkedID VARCHAR(15) NULL                                        -- TID or SID for teacher / student
);
