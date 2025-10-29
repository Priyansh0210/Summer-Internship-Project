from flask import Flask, render_template, url_for, make_response, request, redirect
from auth import verify_token, generate_token
from models import init_db
import sqlite3 as sql

app = Flask(__name__)
init_db()

# Home Page
@app.route('/')
def home():
    return redirect('/login')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        con = sql.connect('database.db')
        cur = con.cursor()
        cur.execute('''
            SELECT id, email, role FROM users WHERE email = ? AND password = ?
        ''', (email, password))
        user = cur.fetchone()
        con.close()

        if user:
            user_id, email, role = user
            token = generate_token(email, role, user_id)
            res = make_response(redirect('/dashboard'))
            res.set_cookie('jwt', token)
            return res

        return 'Invalid Credentials...'
    return render_template('login.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if user['role'] == 'student':
        return render_template('student_dashboard.html')
    
    elif user['role'] == 'teacher':
        return render_template('teacher_dashboard.html')

    return 'Unauthorized', 404

# Complete Student/Teacher Profile
@app.route('/complete-profile', methods=['GET', 'POST'])
def complete_profile():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user:
        return 'Unauthorized', 403

    user_id = user['id']
    email = user['email']
    role = user['role']

    if request.method == 'POST':
        con = sql.connect('database.db')
        cur = con.cursor()

        if role == 'student':
            name = request.form['name']
            class_ = request.form['class']
            section = request.form['section']
            roll = request.form['roll']
            dob = request.form['dob']
            admission = request.form['enroll_date']

            cur.execute('''
                INSERT INTO students (user_id, name, class, section, roll_number, dob, admission_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, name, class_, section, roll, dob, admission))

        elif role == 'teacher':
            name = request.form['name']
            assigned_class = request.form['assigned_class']
            subject = request.form['subject']
            qualification = request.form['qualification']
            dob = request.form['dob']
            enrollment = request.form['enroll_date']

            cur.execute('''
                INSERT INTO teachers (user_id, name, assigned_class, subject, qualification, dob, enrollment_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, name, assigned_class, subject, qualification, dob, enrollment))

        con.commit()
        con.close()

        return redirect('/dashboard')  # Changed from /login to /dashboard for better UX

    if role == 'student':
        return render_template('complete_student.html', email=email)
    elif role == 'teacher':
        return render_template('complete_teacher.html', email=email)
    else:
        return "Only teachers and students can complete profiles", 403

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        role = request.form['role']
        password = request.form['password']
        checkbox = request.form.get('checkbox') 

        con = sql.connect('database.db')
        cur = con.cursor()
        cur.execute('''
            INSERT INTO users (email, role, password) VALUES (?, ?, ?)
        ''', (email, role, password))
        con.commit()

        cur.execute('SELECT id FROM users WHERE email = ?', (email,))
        user = cur.fetchone()
        con.close()

        if user:
            user_id = user[0]
            token = generate_token(email, role, user_id)
            res = make_response(redirect('/complete-profile' if checkbox else '/dashboard'))
            res.set_cookie('jwt', token) 
            return res

    return render_template('register.html')

# Display Student/Teacher Information
@app.route('/display-information', methods=['GET'])
def display_information():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user:
        return 'User not found', 404

    user_id = user['id']
    email = user['email']
    role = user['role']

    con = sql.connect('database.db')
    cur = con.cursor()

    if role == 'student':
        cur.execute('''
            SELECT name, class, section, roll_number, dob, admission_date 
            FROM students 
            WHERE user_id = ?
        ''', (user_id,))
        info = cur.fetchone()
        con.close()

        return render_template('display_student.html', info=info, email=email)

    elif role == 'teacher':
        cur.execute('''
            SELECT name, assigned_class, subject, qualification, dob, enrollment_date 
            FROM teachers 
            WHERE user_id = ?
        ''', (user_id,))
        info = cur.fetchone()
        con.close()

        return render_template('display_teacher.html', info=info, email=email)

    con.close()
    return f"{role.capitalize()} profile viewing not supported yet."

# Record Attendance 
@app.route('/record-attendance', methods=['GET', 'POST'])
def record_attendance ():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user or user['role'] == 'student':
        return 'Unauthorized', 403
    
    con = sql.connect('database.db')
    cur = con.cursor()
    
    cur.execute('''
        SELECT id, assigned_class, subject FROM teachers WHERE user_id = ?
    ''', (user['id'],))

    teacher = cur.fetchone()

    if not teacher:
        con.close()
        return 'Teacher Not Found', 404

    teacher_id, teacher_class, subject = teacher

    # Get Student Details
    cur.execute('''
        SELECT user_id, roll_number, name, class, section FROM students WHERE class = ?
    ''', (teacher_class,))

    students = cur.fetchall()
    
    if request.method == 'POST':
        present_id = request.form.getlist('present_student') 
        date = request.form['date']

        for student in students:
            student_id = str(student[0])
            status = 'P' if student_id in present_id else 'A'

            cur.execute('''
                INSERT INTO attendance (student_id, teacher_id, subject, date, status)
                    VALUES (?, ?, ?, ?, ?)
            ''', (student_id, teacher_id, subject, date, status))
        
        con.commit()
        con.close()

        return redirect('/dashboard')
    
    con.close()
    return render_template('record_attendance.html', students=students)

# View Attendance By Teachers
@app.route('/view-teacher-attendance', methods=['GET'])
def teacher_attendance_form ():
    return render_template('teacher_attendance.html')

# Route to display reocords
@app.route('/show-teacher-attendance', methods=['GET'])
def show_teacher_attendance ():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user or user['role'] == 'student':
        return 'Unauthorized', 

    date = request.args.get('date')

    con = sql.connect('database.db')
    cur = con.cursor()

    cur.execute('''
        SELECT s.roll_number, s.name, a.subject, a.date, a.status 
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        WHERE a.date = ?
    ''', (date,))

    records = cur.fetchall()
    records.sort()

    return render_template('show_teacher_attendance.html', records=records, date=date)

# View Attendance By Students
@app.route('/view-student-attendance', methods=['GET'])
def student_attendance_form ():
    return render_template('student_attendance.html')  

# Route to display records
@app.route('/show-student-attendance', methods=['GET'])
def show_student_attendance ():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user or user['role'] == 'teacher':
        return 'Unauthorized', 403

    date = request.args.get('date')
    subject = request.args.get('subject')

    con = sql.connect('database.db')
    cur = con.cursor()

    cur.execute('''
        SELECT s.roll_number, s.name, a.subject, a.date, status 
        FROM attendance a
        JOIN students s ON a.student_id = s.id
        WHERE a.date = ? AND a.subject = ?
    ''', (date, subject))

    records = cur.fetchall()
    records.sort()

    con.close()

    return render_template('show_student_attendance.html', records=records, date=date, subject=subject)

# Record Gradebook and Progress Report
@app.route('/record-grades', methods=['GET', 'POST'])
def record_grades ():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user or user['role'] != 'teacher':
        return 'Unauthorized', 403
    
    con = sql.connect('database.db')
    cur = con.cursor()

    cur.execute('''
        SELECT id, assigned_class, subject FROM teachers WHERE user_id = ?
    ''', (user['id'],))

    teacher = cur.fetchone()

    if not teacher:
        con.close()
        return 'Teacher Not Found', 404
    
    teacher_id, teacher_class, teacher_subject = teacher

    cur.execute('''
        SELECT id, roll_number, name, class, section FROM students 
        WHERE class = ?
    ''', (teacher_class,))

    students = cur.fetchall()

    if not students:
        return 'No Student Found.', 404

    if request.method == 'POST':
        subject = teacher_subject
        total = 100
        date = request.form['date']

        con = sql.connect('database.db')
        cur = con.cursor()

        for s in students:
            student_id = s[0]
            score = request.form.get(f'score_{student_id}')

            cur.execute('''
                INSERT INTO grades (student_id, teacher_id, subject, score, total, date)
                    VALUES (?, ?, ?, ?, ?, ?)
            ''', (student_id, teacher_id, subject, score, total, date))

        con.commit()
        con.close()

        return redirect('/dashboard')
    
    con.close()
    return render_template('record_grades.html', students=students)

# View Grades According to Date
@app.route('/enter-date', methods=['GET'])
def enter_date ():
    return render_template('enter_date.html')

# View Gradebook and Progress Report
@app.route('/view-grades', methods=['GET'])
def view_grade ():
    token = request.cookies.get('jwt')
    user = verify_token(token)

    if not user or user['role'] != 'student':
        return 'Unauthorized', 403
    
    con = sql.connect('database.db')
    cur = con.cursor()

    date = request.args.get('date')
    subject = request.args.get('subject')
    
    cur.execute('''
        SELECT s.roll_number, s.name, g.subject, s.class, s.section, g.score, g.total
        FROM students s 
        JOIN grades g ON s.id = g.student_id
        WHERE g.date = ? AND g.subject = ?
        ORDER BY g.score desc
    ''', (date, subject))

    records = cur.fetchall()
    con.close()

    return render_template('view_student_grades.html', records=records, date=date, subject=subject)

# Logout
@app.route('/logout')
def logout():
    res = make_response(redirect('/login'))  
    res.set_cookie('jwt', '', expires=0)     

    return res

if __name__ == "__main__":
    app.run(debug=True)