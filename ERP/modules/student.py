# modules/student.py
import sqlite3
DB_FILE = 'erp.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            roll INTEGER PRIMARY KEY,
            name TEXT,
            course TEXT,
            branch TEXT,
            section TEXT,
            email TEXT
        )
    ''')
    conn.commit()
    conn.close()

def add_student(roll, name, course, branch, section, email):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO students (roll,name,course,branch,section,email) VALUES (?,?,?,?,?,?)",
              (int(roll), name, course, branch, section, email))
    conn.commit()
    conn.close()

def remove_student(roll):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM students WHERE roll=?", (int(roll),))
    conn.commit()
    conn.close()

def get_all_students():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT roll,name,course,branch,section,email FROM students ORDER BY roll")
    rows = c.fetchall()
    conn.close()
    students = []
    for r in rows:
        students.append({
            'roll': r[0],
            'name': r[1],
            'course': r[2],
            'branch': r[3],
            'section': r[4],
            'email': r[5]
        })
    return students

def get_students_filtered(course, branch, section):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT roll,name FROM students WHERE course=? AND branch=? AND section=? ORDER BY roll",
              (course, branch, section))
    rows = c.fetchall()
    conn.close()
    return [{'roll': r[0], 'name': r[1]} for r in rows]