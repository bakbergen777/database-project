/* =====================================================================
   Database System Concepts - Experiment Report
   Part I: Query database with SQL Server (15 tasks)

   Authors:
       Bakbergen Amir   202469990559
       Bakbergen Alen   202469990562
   ===================================================================== */

/* If the tables exist already, drop them so the script is re-runnable */
IF OBJECT_ID('Choose',  'U') IS NOT NULL DROP TABLE Choose;
IF OBJECT_ID('Course',  'U') IS NOT NULL DROP TABLE Course;
IF OBJECT_ID('Student', 'U') IS NOT NULL DROP TABLE Student;
GO

/* ---------------------------------------------------------------------
   Task 1.  Create table Student
   --------------------------------------------------------------------- */
CREATE TABLE Student (
    ID         VARCHAR(20)  NOT NULL PRIMARY KEY,   -- Student's ID
    Name       VARCHAR(10)  NOT NULL,               -- Student's Name
    Age        INT          NULL,                   -- Student's Age
    Department VARCHAR(30)  NULL                    -- Student's Department
);
GO

/* ---------------------------------------------------------------------
   Task 2.  Create table Course
   --------------------------------------------------------------------- */
CREATE TABLE Course (
    CourseID     VARCHAR(15) NOT NULL PRIMARY KEY,  -- Course's ID
    CourseName   VARCHAR(30) NOT NULL,              -- Course's Name
    CourseBefore VARCHAR(15) NULL                   -- Previous Course
);
GO

/* ---------------------------------------------------------------------
   Task 3.  Create table Choose
   --------------------------------------------------------------------- */
CREATE TABLE Choose (
    ID       VARCHAR(20)  NOT NULL,                 -- Student's ID
    CourseID VARCHAR(15)  NOT NULL,                 -- Course's ID
    Score    DECIMAL(5,2) NULL,                     -- Student's Score
    PRIMARY KEY (ID, CourseID),
    FOREIGN KEY (ID)       REFERENCES Student(ID),
    FOREIGN KEY (CourseID) REFERENCES Course(CourseID)
);
GO

/* ---------------------------------------------------------------------
   Task 4.  Insert 3 records into Student
   --------------------------------------------------------------------- */
INSERT INTO Student (ID, Name, Age, Department) VALUES
    ('00001', 'ZhangSan', 20, 'Computer Science'),
    ('00002', 'LiSi',     19, 'Computer Science'),
    ('00003', 'WangWu',   21, 'Computer Science');
GO

/* ---------------------------------------------------------------------
   Task 5.  Insert 3 records into Course
   --------------------------------------------------------------------- */
INSERT INTO Course (CourseID, CourseName, CourseBefore) VALUES
    ('C1', 'Introduction to Computer',    NULL),
    ('C2', 'PASCAL Programming Language', 'C1'),
    ('C3', 'Data Structure',              'C2');
GO

/* ---------------------------------------------------------------------
   Task 6.  Insert 7 records into Choose
   --------------------------------------------------------------------- */
INSERT INTO Choose (ID, CourseID, Score) VALUES
    ('00001', 'C1', 95),
    ('00001', 'C2', 80),
    ('00001', 'C3', 84),
    ('00002', 'C1', 80),
    ('00002', 'C2', 85),
    ('00003', 'C1', 78),
    ('00003', 'C3', 70);
GO

/* =====================================================================
   QUERY TASKS 7 - 15
   ===================================================================== */

/* Task 7.  ID and Name of students in the Computer Science department */
SELECT ID, Name
FROM   Student
WHERE  Department = 'Computer Science';
GO

/* Task 8.  ID, Name, CourseName and Score of every student-course pair */
SELECT  s.ID,
        s.Name,
        c.CourseName,
        ch.Score
FROM    Student s
JOIN    Choose  ch ON s.ID       = ch.ID
JOIN    Course  c  ON ch.CourseID = c.CourseID;
GO

/* Task 9.  All students' information ordered by ID descending */
SELECT *
FROM   Student
ORDER BY ID DESC;
GO

/* Task 10. Average score of every student */
SELECT  ID                AS StudentID,
        AVG(Score)        AS AverageScore
FROM    Choose
GROUP BY ID;
GO

/* Task 11. Number of courses each student has chosen */
SELECT  ID                AS StudentID,
        COUNT(CourseID)   AS NumberOfCourses
FROM    Choose
GROUP BY ID;
GO

/* Task 12. Number of students that chose each course */
SELECT  CourseID,
        COUNT(ID)         AS NumberOfStudents
FROM    Choose
GROUP BY CourseID;
GO

/* Task 13. IDs of students who chose course C1 with a score over 80 */
SELECT  ID
FROM    Choose
WHERE   CourseID = 'C1'
  AND   Score    > 80;
GO

/* Task 14. IDs of students who chose course C2 */
SELECT  ID
FROM    Choose
WHERE   CourseID = 'C2';
GO

/* Task 15. Average age of students in every department */
SELECT  Department,
        AVG(Age * 1.0)    AS AverageAge
FROM    Student
GROUP BY Department;
GO
