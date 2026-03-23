from flask import Flask,request, jsonify
from flask_cors import CORS 
import mysql.connector
from mysql.connector import Error

app = Flask (__name__)
CORS(app)

#database configuration
db_config = {
    'host':'localhost',
    'user':'root',
    'password':'alij',
    'database':'EliteEC'
}

def get_db_connection():
    #here is the connection 
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Error connectint to MYSQL: {e}")
        return None

# SHOW CONNECTION
@app.route('/')
def test_connection():
    return 'Database connecton succesfully!'

#Dashborad stats API
@app.route('/api/dashboard/stats')
def dashborad_stats():
    connection = get_db_connection()
    if not connection:
        return jsonify({'Error':'Database connection failed'}),500
    
    try:
        cursor  = connection.cursor(dictionary=True)

        #get the total students
        cursor.execute('SELECT COUNT(*) AS total FROM student')
        students = cursor.fetchone()['total']

        #get total teachers
        cursor.execute('SELECT COUNT(*) AS Total_Teachers FROM teacher')
        teachers = cursor.fetchone()['Total_Teachers']

        #get total courses
        cursor.execute('SELECT COUNT(courseID) AS Active_course FROM course;')
        courses = cursor.fetchone()['Active_course']

        #get Revenue and current month
        cursor.execute('SELECT COALESCE(SUM(amount_paid), 0) as revenue FROM student_fee')
        # cursor.execute(
        #     'SELECT SUM(amount_paid) AS revenue '
        #     'FROM student_fee '
        #     'WHERE MONTH(paid_date) = MONTH(CURRENT_DATE()) '
        #     'AND YEAR(paid_date) = YEAR(CURRENT_DATE());'
        # )
        revenues = cursor.fetchone()['revenue']

        return jsonify({
            'students':students,
            'teachers':teachers,
            'courses':courses,
            'revenues':float(revenues)
        })
    
    except Error as e:
        return jsonify({'error':str(e)}),500
    
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#Recent enrollments API - Dashboard
@app.route('/api/enrollment/recent')
def recent_enrollments():
    connection = get_db_connection()
    if not connection:
        return jsonify({'Error':'Database connection failed'}),500
    
    try:
        cursor  = connection.cursor(dictionary=True)

        #get the recent enrollments
        cursor.execute("""
            SELECT 	CONCAT(s.firstName,' ',s.lastName) as Name,c.course_name,DATE_FORMAT(e.enroll_date, '%Y-%m-%d') AS enroll_date
            FROM enrollment e
            JOIN student s ON e.studentID = s.studentID
            JOIN course c ON e.courseID = c.courseID
            ORDER BY e.enroll_date DESC 
            LIMIT 4
        """)
        enrollments = cursor.fetchall()
        return jsonify(enrollments)
    
    except Error as e:
        return jsonify({'error':str(e)}),500
    
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#upcoming exams API - Dashboard
@app.route('/api/exams/upcoming')
def upcoming_exams():
    connection = get_db_connection()
    if not connection:
        return jsonify({'Error':'Database connection failed'}),500
    
    try:
        cursor  = connection.cursor(dictionary=True)

        #get the upcomming exams
        cursor.execute("""
           SELECT c.course_name,x.exam_type,x.total_marks,DATE_FORMAT(x.exam_date,'%Y-%M-%D') AS exam_date
            FROM exam x
            JOIN course c ON x.courseID = c.courseID
            WHERE x.exam_date>=CURRENT_DATE()
            GROUP BY x.examID, c.course_name, x.exam_type, x.exam_date, x.total_marks
            ORDER BY x.exam_date DESC
            LIMIT 4;
        """)
        exams = cursor.fetchall()

        # if not any upcomming exam, get the most recent one
        if not exams:
            cursor.execute("""
                SELECT 
                    e.examID,
                    c.course_name,
                    e.exam_type,
                    DATE_FORMAT(e.exam_date, '%Y-%m-%d') as exam_date,
                    e.total_marks
                FROM exam e
                JOIN course c ON e.courseID = c.courseID
                LEFT JOIN result r ON e.examID = r.examID
                GROUP BY e.examID, c.course_name, e.exam_type, e.exam_date, e.total_marks
                ORDER BY e.exam_date DESC
                LIMIT 3;
            """)
            exams = cursor.fetchall()

        return jsonify(exams)
    
    except Error as e:
        return jsonify({'error':str(e)}),500
    
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#STUDENTS API
@app.route('/api/students')
def get_students():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection failed!'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT studentID,
            CONCAT(firstName,' ',lastName) AS Name,
            fatherName,
            gender,
            DATE_FORMAT(dob, '%Y-%m-%d') as dob,
            nicNumber,
            email,
            phonNo,
            school,
            sch_class
            FROM student
            ORDER BY studentID;
        """)
        students =cursor.fetchall()
        return jsonify(students)
    except Error as e:
        return jsonify({'error':str(e)}),500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# STUDENT search API
@app.route('/api/students/search')
def search_students():

    search_term = request.args.get('q', '')
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Search in multiple fields
        query = """
            SELECT 
                studentID,
                CONCAT(firstName,' ',lastName) AS Name,
                fatherName,
                gender,
                DATE_FORMAT(dob, '%Y-%m-%d') as dob,
                nicNumber,
                email,
                phonNo,
                school,
                sch_class,
                address
            FROM student 
            WHERE 
                firstName LIKE %s OR 
                lastName LIKE %s OR 
                fatherName LIKE %s OR
                nicNumber LIKE %s OR
                email LIKE %s
            ORDER BY studentID DESC
        """
        
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern, search_pattern))
        
        students = cursor.fetchall()
        return jsonify(students)
        
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#API for the Add new Students & (edit/delete)
@app.route('/api/students/<int:student_id>')
def get_student(student_id):     #get single student bt ID
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection is failed'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                studentID,
                firstName,
                lastName,
                fatherName,
                gender,
                Date_FORMAT(dob,'%Y-%M-%D') AS dob,
                nicNumber,
                email,
                phonNo,
                school,
                sch_class,
                address
            FROM student
            WHERE studentID =%s
        """,(student_id,))
        student = cursor.fetchone()
        if student:
            return jsonify(student)
        else:
            return jsonify({'error':'Student not found'}),404
    
    except Error as e:
        return jsonify({'error':str(e)})
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#Add a new student-IN THE STUDENT PAGE
@app.route('/api/students',methods=['POST'])
def add_student():
    data = request.get_json()

    #validate required field
    required_fields =['firstName','lastName','gender','dob','nicNumber']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error':'Database connection failed'}),500
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':f'{field} is required'}),400
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()

        #write our  query to insert new student
        cursor.execute("""
            INSERT INTO student 
            (firstName, lastName, fatherName, gender, dob, nicNumber, email, phonNo, school, sch_class, address)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,(
            data['firstName'],
            data.get('lastName', ''),
            data['fatherName'],
            data['gender'],
            data['dob'],
            data['nicNumber'],
            data['email'],
            data['phonNo'],
            data['school'],
            data['sch_class'],
            data['address'],
        ))

        connection.commit()
        new_student_id = cursor.lastrowid

        return jsonify({
            'success': True,
            'message': 'Student added successfully',
            'studentID': new_student_id
        })
    
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#update a student
@app.route('/api/students/<int:student_id>',methods=['PUT'])
def update_student(student_id):
    
    #update a student
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = connection.cursor()

        #check if student exists
        cursor.execute("SELECT studentID FROM student WHERE studentID =%s",(student_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Student not found'}), 404
        

        cursor.execute("""
            UPDATE student SET 
                firstName = %s,
                lastName = %s,
                fatherName = %s,
                gender = %s,
                dob = %s,
                nicNumber = %s,
                email = %s,
                phonNo = %s,
                school = %s,
                sch_class = %s,
                address = %s
            WHERE studentID = %s
        """,(
             data.get('firstName', ''),
            data.get('lastName', ''),
            data.get('fatherName', ''),
            data.get('gender', ''),
            data.get('dob', ''),
            data.get('nicNumber', ''),
            data.get('email', ''),
            data.get('phonNo', ''),
            data.get('school', ''),
            data.get('sch_class', ''),
            data.get('address', ''),
            student_id
        ))

        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Student updated successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#delete a student
@app.route('/api/students/<int:student_id>',methods=['DELETE'])
def delete_student(student_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT studentID FROM student WHERE studentID =%s",(student_id,)) #check if student exists

        if not cursor.fetchone():
             return jsonify({'error': 'Student not found'}), 404
        
        cursor.execute("DELETE FROM student WHERE studentID =%s",(student_id,))
        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Student deleted successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


#TEACHERS API
@app.route('/api/teachers')
def get_teachers():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection failed!'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        #teacher_info view relation in the Database
        cursor.execute(""" 
           SELECT* FROM teacher_info; 
        """)
        teachers =cursor.fetchall()
        return jsonify(teachers)
    except Error as e:
        return jsonify({'error':str(e)}),500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# TEACHER search API
@app.route('/api/teachers/search')
def search_teachers():

    search_term = request.args.get('q', '')
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Search in multiple fields
        query = """
             SELECT 
                teacherID,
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
            WHERE 
                firstName LIKE %s OR 
                lastName LIKE %s OR 
                fatherName LIKE %s OR
                nicNumber LIKE %s OR
                email LIKE %s
            ORDER BY teacherID DESC;
        """
        
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern, search_pattern))
        
        teachers = cursor.fetchall()
        return jsonify(teachers)
        
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#API for the Add new Teacher & (edit/delete)
@app.route('/api/teachers/<int:teacher_id>')
def get_teacher(teacher_id):     #get single teacher bt ID
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection is failed'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                teacherID,
                firstName,
                lastName,
                fatherName,
                gender,
                Date_FORMAT(dob,'%Y-%M-%D') AS dob,
                nicNumber,
                email,
                phonNo,
                degree,
                major,
                jobtype,
                address
            FROM teacher
            WHERE teacherID =%s
        """,(teacher_id,))
        teacher = cursor.fetchone()
        if teacher:
            return jsonify(teacher)
        else:
            return jsonify({'error':'Teacher not found'}),404
    
    except Error as e:
        return jsonify({'error':str(e)})
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#Add a new Teacher
@app.route('/api/teachers',methods=['POST'])
def add_teacher():
    data = request.get_json()

    #validate required field
    required_fields =['firstName','lastName','gender','dob','nicNumber']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({'error':'Database connection failed'}),500
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':f'{field} is required'}),400
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()

        #write our  query to insert new teacher
        cursor.execute("""
            INSERT INTO teacher 
            (firstName, lastName, fatherName, gender, dob, nicNumber, email, phonNo, degree, major, jobtype,address)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,(
            data['firstName'],
            data.get('lastName', ''),
            data['fatherName'],
            data['gender'],
            data['dob'],
            data['nicNumber'],
            data['email'],
            data['phonNo'],
            data['degree'],
            data['major'],
            data['jobtype'],
            data['address'],
        ))

        connection.commit()
        new_teacher_id = cursor.lastrowid

        return jsonify({
            'success': True,
            'message': 'Teacher added successfully',
            'teacherID': new_teacher_id
        })
    
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#UPDATE a teacher
@app.route('/api/teachers/<int:teacher_id>',methods=['PUT'])
def update_teacher(teacher_id):
    
    #update a teacher
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = connection.cursor()

        #check if teacher exists
        cursor.execute("SELECT teacherID FROM teacher WHERE teacherID =%s",(teacher_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Teacher not found'}), 404
        

        cursor.execute("""
            UPDATE teacher SET 
                firstName = %s,
                lastName = %s,
                fatherName = %s,
                gender = %s,
                dob = %s,
                nicNumber = %s,
                email = %s,
                phonNo = %s,
                degree = %s,
                major = %s,
                jobtype = %s,
                address = %s
            WHERE teacherID = %s
        """,(
             data.get('firstName', ''),
            data.get('lastName', ''),
            data.get('fatherName', ''),
            data.get('gender', ''),
            data.get('dob', ''),
            data.get('nicNumber', ''),
            data.get('email', ''),
            data.get('phonNo', ''),
            data.get('degree', ''),
            data.get('major', ''),
            data.get('jobtype', ''),
            data.get('address', ''),
            teacher_id
        ))

        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Teacher updated successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#DELETE a teacher
@app.route('/api/teachers/<int:teacher_id>',methods=['DELETE'])
def delete_teacher(teacher_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT teacherID FROM teacher WHERE teacherID =%s",(teacher_id,)) #check if teacher exists

        if not cursor.fetchone():
             return jsonify({'error': 'Teacher not found'}), 404
        
        cursor.execute("DELETE FROM teacher WHERE teacherID =%s",(teacher_id,))
        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Teacher deleted successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#COURSES API
@app.route('/api/courses')
def get_courses():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection failed!'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        # ALL COURSES
        cursor.execute(""" 
           SELECT* FROM course_info; 
        """)
        courses =cursor.fetchall()
        return jsonify(courses)
    except Error as e:
        return jsonify({'error':str(e)}),500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# COURSE search API
@app.route('/api/courses/search')
def search_courses():

    search_term = request.args.get('q', '')
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Search in multiple fields
        query = """
             SELECT 
                courseID,
                course_name,
                duration,
                fee,
                created_at
            FROM course
            WHERE 
                course_name LIKE %s OR 
                duration LIKE %s OR
                fee LIKE %s OR 
                created_at LIKE %s OR
            ORDER BY courseID DESC;
        """
        
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
        
        courses = cursor.fetchall()
        return jsonify(courses)
        
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#API for the Add new Teacher & (edit/delete)
@app.route('/api/courses/<int:course_id>')
def get_course(course_id):     #get single course bt ID
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection is failed'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                courseID,
                course_name,
                duration,
                fee
            FROM course
            WHERE courseID =%s
        """,(course_id,))
        course = cursor.fetchone()
        if course:
            return jsonify(course)
        else:
            return jsonify({'error':'Course not found'}),404
    
    except Error as e:
        return jsonify({'error':str(e)})
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#Add a new Course
@app.route('/api/courses',methods=['POST'])
def add_course():
    data = request.get_json()

    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()

        #query to add new course
        cursor.execute("""
            INSERT INTO course 
            (course_name, duration, fee)
            VALUES (%s,%s,%s)
        """,(
            data['course_name'],
            data['duration'],
            data['fee'],
        ))

        connection.commit()
        new_course_id = cursor.lastrowid

        return jsonify({
            'success': True,
            'message': 'Course added successfully',
            'courseID': new_course_id
        })
    
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#UPDATE a course
@app.route('/api/courses/<int:course_id>',methods=['PUT'])
def update_course(course_id):
    
    #update a course
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = connection.cursor()

        #check if course exists
        cursor.execute("SELECT courseID FROM course WHERE courseID =%s",(course_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Course not found'}), 404
        

        cursor.execute("""
            UPDATE course SET 
                course_name = %s,
                duration = %s,
                fee = %s,
            WHERE courseID = %s
        """,(
             data.get('course_name', ''),
            data.get('duration', ''),
            data.get('fee', ''),
            course_id
        ))

        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Course updated successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#DELETE a course
@app.route('/api/courses/<int:course_id>',methods=['DELETE'])
def delete_course(course_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT courseID FROM course WHERE courseID =%s",(course_id,)) #check if course exists

        if not cursor.fetchone():
             return jsonify({'error': 'Course not found'}), 404
        
        cursor.execute("DELETE FROM course WHERE courseID =%s",(course_id,))
        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Course deleted successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#ENROLLMENTS API
@app.route('/api/enrollments')
def get_enrollments():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection failed!'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
             SELECT 
                enrollID,
                student_name,
                course_name,
                enroll_date,
                courseID
                FROM get_enrollments 
                ORDER BY enrollID;
        """)
        enrollments =cursor.fetchall()
        return jsonify(enrollments)
    except Error as e:
        return jsonify({'error':str(e)}),500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# ENROLLMENTS search API
@app.route('/api/enrollments/search')
def search_enrollments():

    search_term = request.args.get('q', '')
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Search in multiple fields
        query = """
            SELECT 
                enrollID,
                student_name,
                course_name,
                enroll_date,
                courseID
            FROM get_enrollments 
            WHERE 
                student_name LIKE %s OR 
                course_name LIKE %s OR 
                enroll_date LIKE %s OR
                courseID LIKE %s
            ORDER BY enrollID DESC
        """
        
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
        
        enrollments = cursor.fetchall()
        return jsonify(enrollments)
        
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#Add a new enrollment-IN THE ENROLLMENT PAGE
@app.route('/api/enrollments',methods=['POST'])
def add_enrollment():
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()

        #add new enrollment
        cursor.execute("""
            INSERT INTO enrollment 
            (studentID, courseID, enroll_date)
            VALUES (%s,%s,%s)
        """,(
            data['studentID'],
            data.get('courseID', ''),
            data['enroll_date'],
        ))

        connection.commit()
        new_enrollment_id = cursor.lastrowid

        return jsonify({
            'success': True,
            'message': 'Enrollment added successfully',
            'enrollID': new_enrollment_id
        })
    
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


#UPDATE an enrollments
@app.route('/api/enrollments/<int:enrollment_id>',methods=['PUT'])
def update_enrollment(enrollment_id):
    
    #update a enrollment
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = connection.cursor()

        #check if enrollment exists
        cursor.execute("SELECT enrollID FROM enrollment WHERE enrollID =%s",(enrollment_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Enrollment not found'}), 404
        

        cursor.execute("""
            UPDATE enrollment SET 
                studentID = %s,
                courseID = %s,
                enroll_date = %s
            WHERE enrollID = %s
        """,(
             data.get('studentID'),
            data.get('courseID', ''),
            data.get('enroll_date', ''),
            enrollment_id
        ))

        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Enrollment updated successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


#DELETE an enrollment
@app.route('/api/enrollments/<int:enrollment_id>',methods=['DELETE'])
def delete_enrollment(enrollment_id):
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT enrollID FROM enrollment WHERE enrollID =%s",(enrollment_id,)) #check if enrollment exists

        if not cursor.fetchone():
             return jsonify({'error': 'Enrollment not found'}), 404
        
        cursor.execute("DELETE FROM enrollment WHERE enrollID =%s",(enrollment_id,))
        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Enrollment deleted successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#STUDENT_FEE API
@app.route('/api/fees')
def get_fees():
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection failed!'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        #fee_info
        cursor.execute(""" 
           SELECT 
                f.feeID,
                CONCAT(s.firstname,' ',s.lastname) AS student_name,
                c.course_name,
                c.fee,
                f.amount_paid,
                (c.fee - f.amount_paid) AS due,
                f.paid_date,
                f.fee_status
                FROM student_fee f
                JOIN student s ON f.studentID = s.studentID
                JOIN course c ON f.courseID = c.courseID; 
        """)
        fees =cursor.fetchall()
        return jsonify(fees)
    except Error as e:
        return jsonify({'error':str(e)}),500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# FEE search API
@app.route('/api/fees/search')
def search_fees():

    search_term = request.args.get('q', '')
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor(dictionary=True)
        
        # Search in multiple fields
        query = """
            SELECT 
                f.feeID,
                CONCAT(s.firstname,' ',s.lastname) AS student_name,
                c.course_name,
                c.fee,
                f.amount_paid,
                (c.fee - f.amount_paid) AS due,
                f.paid_date,
                f.fee_status
            FROM student_fee f
                JOIN student s ON f.studentID = s.studentID
                JOIN course c ON f.courseID = c.courseID 
            WHERE 
                f.feeID LIKE %s OR 
                CONCAT(s.firstname,' ',s.lastname) LIKE %s OR 
                c.course_name LIKE %s OR
                f.fee_status LIKE %s
            ORDER BY f.feeID DESC;
        """
        
        search_pattern = f"%{search_term}%"
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
        
        fees = cursor.fetchall()
        return jsonify(fees)
        
    except Error as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#API for Record Fee & (edit)
@app.route('/api/fees/<int:fee_id>')
def get_fee(fee_id):     #get single fee bt ID
    connection = get_db_connection()
    if not connection:
        return jsonify({'error':'Database connection is failed'}),500
    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT 
                feeID,
                studentID,
                courseID,
                amount_paid,
                fee_status
            FROM student_fee
            WHERE feeID =%s
        """,(fee_id,))
        fee = cursor.fetchone()
        if fee:
            return jsonify(fee)
        else:
            return jsonify({'error':'Fee not found'}),404
    
    except Error as e:
        return jsonify({'error':str(e)})
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#Record a new Fee
@app.route('/api/fees',methods=['POST'])
def record_fee():
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = connection.cursor()

        #write our  query to insert new teacher
        cursor.execute("""
            INSERT INTO student_fee 
            (studentID, courseID,amount_paid, fee_status)
            VALUES (%s,%s,%s,%s)
        """,(
            data['studentID'],
            data['courseID'],
            data['amount_paid'],
            data['fee_status'],
        ))

        connection.commit()
        new_fee_id = cursor.lastrowid

        return jsonify({
            'success': True,
            'message': 'Payment added successfully',
            'feeID': new_fee_id
        })
    
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

#UPDATE a Payment
@app.route('/api/fees/<int:fee_id>',methods=['PUT'])
def update_fee(fee_id):
    
    #update a payment
    data = request.get_json()
    
    connection = get_db_connection()
    if not connection:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = connection.cursor()

        #check if payment exists
        cursor.execute("SELECT feeID FROM student_fee WHERE feeID =%s",(fee_id,))
        if not cursor.fetchone():
            return jsonify({'error': 'Payment not found'}), 404
        

        cursor.execute("""
            UPDATE student_fee SET 
                studentID = %s,
                courseID = %s,
                amount_paid = %s,
                fee_status = %s
            WHERE feeID = %s
        """,(
             data.get('studentID'),
            data.get('courseID'),
            data.get('amount_paid'),
            data.get('fee_status'),
            fee_id
        ))

        connection.commit()

        return jsonify({
            'success': True,
            'message': 'Payment updated successfully'
        })
        
    except Error as e:
        connection.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


#run the system in the browser in live_time
if __name__ == '__main__':
    app.run(debug=True, port=5000)