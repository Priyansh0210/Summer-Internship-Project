import sqlite3

def init_db():
    con = sqlite3.connect('database.db')
    cur = con.cursor()

    # Users Table (for login purposes)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT CHECK(role IN ('admin', 'teacher', 'student'))
        )
    ''')

    # Students Table (linked to users)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            name TEXT,
            class TEXT,
            section TEXT,
            roll_number TEXT,
            dob TEXT,
            admission_date TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    # Teachers Table (linked to users)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            name TEXT,
            assigned_class TEXT,
            subject TEXT,
            qualification TEXT,
            dob TEXT,
            enrollment_date TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    # Attendance Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            teacher_id INTEGER,
            subject TEXT,
            date TEXT,
            status TEXT CHECK(status IN ('P', 'A')),
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(teacher_id) REFERENCES teachers(id)
        )
    ''')

    # Grades Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            teacher_id INTEGER,
            subject TEXT,
            score INTEGER,
            total INTEGER,
            date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(teacher_id) REFERENCES teachers(id)
        )
    ''')

    # Email Logs Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS email_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT,
            event_type TEXT,
            timestamp TEXT
        )
    ''')

    con.commit()
    con.close()
