CREATE DATABASE IF NOT EXISTS EliteEC;
USE EliteEC;


-- Students Table
CREATE TABLE student(
    studentID INT PRIMARY KEY AUTO_INCREMENT,
    firstName VARCHAR(50) NOT NULL,
    lastName VARCHAR(50),
    fatherName VARCHAR(50) NOT NULL,
    gender VARCHAR(1) NOT NULL,
    dob DATE NOT NULL,
    nicNumber VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    phonNo VARCHAR(20) NOT NULL,
    school VARCHAR(100),
    sch_class VARCHAR(20),
    address VARCHAR(200) NOT NULL,
    CHECK (email LIKE '%_@__%.__%' OR email IS NULL)  -- Email validation
);	

-- Teachers Table
CREATE TABLE teacher(
	teacherID INT PRIMARY KEY AUTO_INCREMENT,
	firstName VARCHAR(50) NOT NULL,
	lastName VARCHAR(50),
	fatherName VARCHAR(50) NOT NULL,
    gender VARCHAR(1) NOT NULL,
	dob DATE NOT NULL,
	nicNumber VARCHAR(20) UNIQUE NOT NULL,
	email VARCHAR(100) UNIQUE,
	phonNo VARCHAR(20),
	degree VARCHAR(50),
	major VARCHAR(50),
	jobtype VARCHAR(50),
	address VARCHAR(200)
);

-- Course Table
CREATE TABLE course(
	courseID INT PRIMARY KEY AUTO_INCREMENT,
	course_name VARCHAR(50) NOT NULL,
	duration VARCHAR(50),
	fee DECIMAL(10,2),
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Enrollment Table (junction)
CREATE TABLE enrollment(
   enrollID INT PRIMARY KEY AUTO_INCREMENT,
   studentID INT NOT NULL,
   courseID INT NOT NULL,
   enroll_date DATE NOT NULL,
   FOREIGN KEY (studentID) REFERENCES student(studentID) ON DELETE CASCADE,
   FOREIGN KEY (courseID) REFERENCES course(courseID) ON DELETE CASCADE,
   UNIQUE(studentID, courseID)  -- Prevents duplicate enrollments
   );

-- Student_fee
CREATE TABLE student_fee(
    feeID INT PRIMARY KEY AUTO_INCREMENT,
    studentID INT NOT NULL,
    courseID INT NOT NULL,
    amount_paid DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    paid_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fee_status ENUM('Paid', 'Partial', 'Pending', 'Overdue') NOT NULL DEFAULT 'Pending',
    FOREIGN KEY(studentID) REFERENCES student(studentID) ON DELETE CASCADE,
    FOREIGN KEY(courseID) REFERENCES course(courseID) ON DELETE CASCADE,
    UNIQUE(studentID, courseID)  -- Prevents duplicate fee records for same student-course
);

-- Salary Table
CREATE TABLE salary(
    salaryID INT PRIMARY KEY AUTO_INCREMENT,
    teacherID INT NOT NULL,
    month TINYINT NOT NULL CHECK (month BETWEEN 1 AND 12),
    year SMALLINT NOT NULL CHECK (year >= 2000),
    amount DECIMAL(10,2) NOT NULL,
    paid_date DATE,
    payment_status ENUM('Pending', 'Paid', 'Cancelled') NOT NULL DEFAULT 'Pending',
    slip_path VARCHAR(200),
    FOREIGN KEY (teacherID) REFERENCES teacher(teacherID) ON DELETE CASCADE,
    UNIQUE(teacherID, month, year)
);

-- timetable Table
CREATE TABLE timetable(
    timetableID INT PRIMARY KEY AUTO_INCREMENT,
    courseID INT NOT NULL,
    teacherID INT,
    day ENUM('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday') NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    class_room VARCHAR(10) NOT NULL,
    FOREIGN KEY (courseID) REFERENCES course(courseID) ON DELETE CASCADE,
    FOREIGN KEY (teacherID) REFERENCES teacher(teacherID) ON DELETE SET NULL,
    UNIQUE(day, start_time, class_room),  -- No room conflicts
    UNIQUE(teacherID, day, start_time),   -- No teacher double-booking
    CHECK(end_time > start_time)          -- End must be after start
);

-- attendance Table
CREATE TABLE attendance(
    attendanceID INT PRIMARY KEY AUTO_INCREMENT,
    studentID INT NOT NULL,
    courseID INT NOT NULL,
    status ENUM('Present', 'Absent', 'Late', 'Excused') NOT NULL,
    attendance_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    FOREIGN KEY (studentID) REFERENCES student(studentID) ON DELETE CASCADE,
    FOREIGN KEY (courseID) REFERENCES course(courseID) ON DELETE CASCADE,
    UNIQUE(studentID, courseID, attendance_date)
);

-- Exam Table
CREATE TABLE exam(
    examID INT PRIMARY KEY AUTO_INCREMENT,
    courseID INT NOT NULL,
    exam_type ENUM('Midterm', 'Final', 'Quiz', 'Assignment', 'Project', 'Presentaion') NOT NULL,
    exam_date DATE NOT NULL,
    total_marks INT NOT NULL CHECK (total_marks > 0),
    FOREIGN KEY (courseID) REFERENCES course(courseID) ON DELETE CASCADE,
    UNIQUE(courseID, exam_type, exam_date)
);

-- Result Table
CREATE TABLE result(
    resultID INT PRIMARY KEY AUTO_INCREMENT,
    examID INT NOT NULL,
    studentID INT NOT NULL,
    marks_obtained DECIMAL(5,2) NOT NULL CHECK (marks_obtained >= 0),
    status ENUM('Pass', 'Fail', 'Absent', 'Pending') NOT NULL,
    FOREIGN KEY (examID) REFERENCES exam(examID) ON DELETE CASCADE,
    FOREIGN KEY (studentID) REFERENCES student(studentID) ON DELETE CASCADE,
    UNIQUE(examID, studentID)
);



-- ========================================
-- SAMPLE DATA FOR EliteEC DATABASE
-- ========================================

-- Students (10 records with gender)
INSERT INTO student (firstName, lastName, fatherName, gender, dob, nicNumber, email, phonNo, school, sch_class, address) VALUES
('Ahmed', 'Khan', 'Muhammad Khan', 'M', '2005-03-15', '61101-1234567-1', 'ahmed.khan@email.com', '0300-1234567', 'City School', 'O-Level', 'Satellite Town, RWP'),
('Fatima', 'Ali', 'Ali Hassan', 'F', '2006-07-22', '61101-2345678-2', 'fatima.ali@email.com', '0301-2345678', 'Beaconhouse', 'A-Level', 'Bahria Town, RWP'),
('Usman', 'Malik', 'Rashid Malik', 'M', '2005-11-10', '61101-3456789-3', 'usman.malik@email.com', '0302-3456789', 'Roots School', 'Matric', 'Saddar, RWP'),
('Ayesha', 'Hussain', 'Hussain Ahmed', 'F', '2006-01-30', '61101-4567890-4', 'ayesha.h@email.com', '0303-4567890', 'LGS', 'O-Level', 'DHA Phase 1, RWP'),
('Hassan', 'Raza', 'Raza Khan', 'M', '2005-09-05', '61101-5678901-5', 'hassan.raza@email.com', '0304-5678901', 'Army Public School', 'FSc', 'Westridge, RWP'),
('Zainab', 'Sheikh', 'Sheikh Tariq', 'F', '2006-04-18', '61101-6789012-6', 'zainab.sheikh@email.com', '0305-6789012', 'Convent School', 'A-Level', 'Chaklala, RWP'),
('Bilal', 'Ahmed', 'Ahmed Saeed', 'M', '2005-12-25', '61101-7890123-7', 'bilal.ahmed@email.com', '0306-7890123', 'Fazaia School', 'Matric', 'Satellite Town, RWP'),
('Maryam', 'Iqbal', 'Iqbal Mahmood', 'F', '2006-08-14', '61101-8901234-8', 'maryam.iqbal@email.com', '0307-8901234', 'City School', 'O-Level', 'Bahria Town, RWP'),
('Ali', 'Haider', 'Haider Shah', 'M', '2005-06-20', '61101-9012345-9', 'ali.haider@email.com', '0308-9012345', 'Beaconhouse', 'FSc', 'DHA Phase 2, RWP'),
('Sana', 'Yousaf', 'Yousaf Ali', 'F', '2006-02-28', '61101-0123456-0', 'sana.yousaf@email.com', '0309-0123456', 'Roots School', 'A-Level', 'Saddar, RWP');

-- Teachers (8 records with gender)
INSERT INTO teacher (firstName, lastName, fatherName, gender, dob, nicNumber, email, phonNo, degree, major, jobtype, address) VALUES
('Dr. Hamza', 'Farooq', 'Farooq Ahmed', 'M', '1985-05-12', '61101-1111111-1', 'hamza.farooq@eliteec.com', '0321-1111111', 'PhD', 'Mathematics', 'Full-time', 'Saddar, RWP'),
('Sarah', 'Nawaz', 'Nawaz Khan', 'F', '1990-08-20', '61101-2222222-2', 'sarah.nawaz@eliteec.com', '0321-2222222', 'MS', 'Physics', 'Full-time', 'Bahria Town, RWP'),
('Imran', 'Siddiqui', 'Siddiqui Hassan', 'M', '1988-03-15', '61101-3333333-3', 'imran.siddiqui@eliteec.com', '0321-3333333', 'MS', 'Chemistry', 'Full-time', 'Westridge, RWP'),
('Nida', 'Zahra', 'Zahra Ali', 'F', '1992-11-10', '61101-4444444-4', 'nida.zahra@eliteec.com', '0321-4444444', 'BS', 'English', 'Part-time', 'Satellite Town, RWP'),
('Kamran', 'Malik', 'Malik Rashid', 'M', '1987-07-25', '61101-5555555-5', 'kamran.malik@eliteec.com', '0321-5555555', 'MS', 'Computer Science', 'Full-time', 'DHA Phase 1, RWP'),
('Amina', 'Shahid', 'Shahid Iqbal', 'F', '1991-09-18', '61101-6666666-6', 'amina.shahid@eliteec.com', '0321-6666666', 'BS', 'Biology', 'Full-time', 'Chaklala, RWP'),
('Tariq', 'Aziz', 'Aziz Ahmed', 'M', '1986-12-05', '61101-7777777-7', 'tariq.aziz@eliteec.com', '0321-7777777', 'PhD', 'Economics', 'Part-time', 'Bahria Town, RWP'),
('Hina', 'Rafiq', 'Rafiq Mahmood', 'F', '1993-04-22', '61101-8888888-8', 'hina.rafiq@eliteec.com', '0321-8888888', 'BS', 'Urdu', 'Part-time', 'Saddar, RWP');

-- Courses (10 records)
INSERT INTO course (course_name, duration, fee) VALUES
('Mathematics O-Level', '2 years', 15000.00),
('Physics A-Level', '2 years', 18000.00),
('Chemistry FSc', '2 years', 16000.00),
('English Language', '1 year', 12000.00),
('Computer Science', '1 year', 20000.00),
('Biology O-Level', '2 years', 15000.00),
('Economics A-Level', '2 years', 17000.00),
('Urdu Literature', '1 year', 10000.00),
('Advanced Mathematics', '1 year', 22000.00),
('General Science', '6 months', 8000.00);

-- Enrollments (15 records)
INSERT INTO enrollment (studentID, courseID, enroll_date) VALUES
(1, 1, '2025-01-01'),
(1, 4, '2025-01-01'),
(2, 2, '2025-01-02'),
(2, 7, '2025-01-02'),
(3, 3, '2025-01-03'),
(3, 10, '2025-01-03'),
(4, 1, '2025-01-04'),
(4, 6, '2025-01-04'),
(5, 3, '2025-01-05'),
(6, 2, '2025-01-06'),
(6, 7, '2025-01-06'),
(7, 5, '2025-01-07'),
(8, 1, '2025-01-08'),
(9, 9, '2025-01-09'),
(10, 2, '2025-01-10');

-- Student Fees (15 records matching enrollments)
INSERT INTO student_fee (studentID, courseID, amount_paid, fee_status) VALUES
(1, 1, 15000.00, 'Paid'),
(1, 4, 6000.00, 'Partial'),
(2, 2, 18000.00, 'Paid'),
(2, 7, 0.00, 'Pending'),
(3, 3, 8000.00, 'Partial'),
(3, 10, 8000.00, 'Paid'),
(4, 1,15000.00, 'Paid'),
(4, 6, 5000.00, 'Partial'),
(5, 3, 0.00, 'Overdue'),
(6, 2, 9000.00, 'Partial'),
(6, 7, 17000.00, 'Paid'),
(7, 5, 10000.00, 'Partial'),
(8, 1, 15000.00, 'Paid'),
(9, 9, 0.00, 'Pending'),
(10, 2,  6000.00, 'Partial');

-- Salary (12 records - last 3 months for some teachers)
INSERT INTO salary (teacherID, month, year, amount, paid_date, payment_status, slip_path) VALUES
(1, 11, 2024, 75000.00, '2024-11-30', 'Paid', '/slips/2024/11/teacher_1.pdf'),
(1, 12, 2024, 75000.00, '2024-12-31', 'Paid', '/slips/2024/12/teacher_1.pdf'),
(1, 1, 2025, 75000.00, NULL, 'Pending', NULL),
(2, 11, 2024, 70000.00, '2024-11-30', 'Paid', '/slips/2024/11/teacher_2.pdf'),
(2, 12, 2024, 70000.00, '2024-12-31', 'Paid', '/slips/2024/12/teacher_2.pdf'),
(3, 12, 2024, 72000.00, '2024-12-31', 'Paid', '/slips/2024/12/teacher_3.pdf'),
(3, 1, 2025, 72000.00, NULL, 'Pending', NULL),
(4, 12, 2024, 45000.00, '2024-12-31', 'Paid', '/slips/2024/12/teacher_4.pdf'),
(5, 11, 2024, 80000.00, '2024-11-30', 'Paid', '/slips/2024/11/teacher_5.pdf'),
(5, 12, 2024, 80000.00, '2024-12-31', 'Paid', '/slips/2024/12/teacher_5.pdf'),
(6, 12, 2024, 68000.00, '2024-12-31', 'Paid', '/slips/2024/12/teacher_6.pdf'),
(7, 12, 2024, 50000.00, NULL, 'Pending', NULL);

-- Timetable (12 records)
INSERT INTO timetable (courseID, teacherID, day, start_time, end_time, class_room) VALUES
(1, 1, 'Monday', '09:00:00', '11:00:00', 'Room-101'),
(1, 1, 'Wednesday', '09:00:00', '11:00:00', 'Room-101'),
(2, 2, 'Tuesday', '10:00:00', '12:00:00', 'Room-102'),
(2, 2, 'Thursday', '10:00:00', '12:00:00', 'Room-102'),
(3, 3, 'Monday', '13:00:00', '15:00:00', 'Room-103'),
(3, 3, 'Friday', '13:00:00', '15:00:00', 'Room-103'),
(4, 4, 'Tuesday', '14:00:00', '16:00:00', 'Room-104'),
(5, 5, 'Wednesday', '11:00:00', '13:00:00', 'Room-105'),
(6, 6, 'Thursday', '09:00:00', '11:00:00', 'Room-106'),
(7, 7, 'Friday', '10:00:00', '12:00:00', 'Room-107'),
(9, 1, 'Saturday', '09:00:00', '11:00:00', 'Room-101'),
(10, 6, 'Saturday', '11:00:00', '13:00:00', 'Room-106');

-- Attendance (20 records - sample for last few days)
INSERT INTO attendance (studentID, courseID, status, attendance_date) VALUES
(1, 1, 'Present', '2025-01-13'),
(1, 4, 'Present', '2025-01-13'),
(2, 2, 'Present', '2025-01-13'),
(3, 3, 'Absent', '2025-01-13'),
(4, 1, 'Present', '2025-01-13'),
(5, 3, 'Late', '2025-01-13'),
(1, 1, 'Present', '2025-01-14'),
(1, 4, 'Present', '2025-01-14'),
(2, 2, 'Present', '2025-01-14'),
(3, 3, 'Present', '2025-01-14'),
(4, 1, 'Absent', '2025-01-14'),
(4, 6, 'Absent', '2025-01-14'),
(6, 2, 'Present', '2025-01-14'),
(7, 5, 'Present', '2025-01-14'),
(8, 1, 'Present', '2025-01-14'),
(9, 9, 'Late', '2025-01-14'),
(10, 2, 'Present', '2025-01-14'),
(5, 3, 'Present', '2025-01-14'),
(6, 7, 'Excused', '2025-01-13'),
(7, 5, 'Present', '2025-01-13');

-- Exams (10 records)
INSERT INTO exam (courseID, exam_type, exam_date, total_marks) VALUES
(1, 'Midterm', '2025-02-15', 100),
(1, 'Final', '2025-05-20', 100),
(2, 'Midterm', '2025-02-18', 100),
(3, 'Quiz', '2025-01-25', 50),
(3, 'Midterm', '2025-02-20', 100),
(4, 'Assignment', '2025-01-30', 30),
(5, 'Project', '2025-03-15', 50),
(6, 'Midterm', '2025-02-22', 100),
(7, 'Final', '2025-05-25', 100),
(9, 'Quiz', '2025-02-10', 50);

-- Results (15 records - for past exams)
INSERT INTO result (examID, studentID, marks_obtained, status) VALUES
(4, 3, 42.00, 'Pass'),
(4, 5, 35.00, 'Pass'),
(6, 1, 25.00, 'Pass'),
(6, 8, 22.00, 'Pass'),
(1, 1, 0.00, 'Pending'),
(1, 4, 0.00, 'Pending'),
(1, 8, 0.00, 'Pending'),
(3, 2, 0.00, 'Pending'),
(5, 3, 0.00, 'Pending'),
(5, 5, 0.00, 'Pending'),
(8, 4, 0.00, 'Pending'),
(10, 9, 0.00, 'Pending'),
(7, 7, 0.00, 'Pending'),
(2, 1, 0.00, 'Pending'),
(9, 2, 0.00, 'Pending');


-- ===============================================
-- QUERIES

-- CREATE A VEIW ON TEACHER TABLE
CREATE VIEW teacher_info AS
	SELECT teacherID,
		CONCAT(firstName,' ',lastName) AS Name,
		fatherName,
		gender,
		nicNumber,
		email,
		phonNo,
		degree,
		major,
		jobtype
		FROM teacher
		ORDER BY teacherID;

-- CREATE A VIEW TO GET COURSE INFO WITH STUDENTS ENROLLED
CREATE VIEW course_info AS
    SELECT 
        c.courseID,
        c.course_name,
        c.duration,
        c.fee,
        COUNT(e.studentID) AS student_enrolled,
        c.created_at
    FROM course c
    LEFT JOIN enrollment e ON c.courseID = e.courseID
    GROUP BY c.courseID, c.course_name, c.duration, c.fee, c.created_at;

-- CREATE A VIEW TO GET ENROLLMENTS INFO
CREATE VIEW get_enrollments AS
	SELECT 
		e.enrollID,
		CONCAT(s.firstname,' ',s.lastname) AS student_name,
		c.course_name,
		e.enroll_date,
		e.courseID
    FROM enrollment e
    JOIN course c ON e.courseID = c.courseID
    JOIN student s ON e.studentID = s.studentID;


    
    
    