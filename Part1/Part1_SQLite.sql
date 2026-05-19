/* =====================================================================
   Part I - SQLite-compatible version of the script (used to verify
   that every query produces the expected output during development).
   The logic is identical to the SQL Server script.
   ===================================================================== */

DROP TABLE IF EXISTS Choose;
DROP TABLE IF EXISTS Course;
DROP TABLE IF EXISTS Student;

CREATE TABLE Student (
    ID         VARCHAR(20)  PRIMARY KEY,
    Name       VARCHAR(10)  NOT NULL,
    Age        INTEGER,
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
);

INSERT INTO Student VALUES ('00001','ZhangSan',20,'Computer Science');
INSERT INTO Student VALUES ('00002','LiSi',    19,'Computer Science');
INSERT INTO Student VALUES ('00003','WangWu',  21,'Computer Science');

INSERT INTO Course VALUES ('C1','Introduction to Computer',    NULL);
INSERT INTO Course VALUES ('C2','PASCAL Programming Language', 'C1');
INSERT INTO Course VALUES ('C3','Data Structure',              'C2');

INSERT INTO Choose VALUES ('00001','C1',95);
INSERT INTO Choose VALUES ('00001','C2',80);
INSERT INTO Choose VALUES ('00001','C3',84);
INSERT INTO Choose VALUES ('00002','C1',80);
INSERT INTO Choose VALUES ('00002','C2',85);
INSERT INTO Choose VALUES ('00003','C1',78);
INSERT INTO Choose VALUES ('00003','C3',70);

.headers on
.mode column

SELECT '--- Task 7  ---' AS task;
SELECT ID, Name FROM Student WHERE Department='Computer Science';

SELECT '--- Task 8  ---' AS task;
SELECT s.ID, s.Name, c.CourseName, ch.Score
FROM   Student s
JOIN   Choose  ch ON s.ID = ch.ID
JOIN   Course  c  ON ch.CourseID = c.CourseID;

SELECT '--- Task 9  ---' AS task;
SELECT * FROM Student ORDER BY ID DESC;

SELECT '--- Task 10 ---' AS task;
SELECT ID AS StudentID, AVG(Score) AS AverageScore
FROM   Choose GROUP BY ID;

SELECT '--- Task 11 ---' AS task;
SELECT ID AS StudentID, COUNT(CourseID) AS NumberOfCourses
FROM   Choose GROUP BY ID;

SELECT '--- Task 12 ---' AS task;
SELECT CourseID, COUNT(ID) AS NumberOfStudents
FROM   Choose GROUP BY CourseID;

SELECT '--- Task 13 ---' AS task;
SELECT ID FROM Choose WHERE CourseID='C1' AND Score > 80;

SELECT '--- Task 14 ---' AS task;
SELECT ID FROM Choose WHERE CourseID='C2';

SELECT '--- Task 15 ---' AS task;
SELECT Department, AVG(Age*1.0) AS AverageAge
FROM   Student GROUP BY Department;
