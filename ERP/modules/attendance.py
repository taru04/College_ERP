# modules/attendance.py
import sqlite3
DB_FILE = 'erp.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # ensure students table exists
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
    # attendance table
    c.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll INTEGER,
            name TEXT,
            course TEXT,
            branch TEXT,
            section TEXT,
            date TEXT,
            status TEXT,
            UNIQUE(roll, date)
        )
    ''')
    conn.commit()
    conn.close()

def update_attendance_batch(date, updates, course=None, branch=None, section=None):
    """updates: dict roll -> status (Present/Absent)"""
    if not date:
        return
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    for roll, status in updates.items():
        c.execute("SELECT name FROM students WHERE roll=?", (roll,))
        row = c.fetchone()
        if not row:
            continue
        name = row[0]
        c.execute("SELECT id FROM attendance WHERE roll=? AND date=?", (roll, date))
        existing = c.fetchone()
        if existing:
            c.execute("UPDATE attendance SET status=?, course=?, branch=?, section=? WHERE id=?",
                      (status, course, branch, section, existing[0]))
        else:
            c.execute("INSERT OR REPLACE INTO attendance (roll,name,course,branch,section,date,status) VALUES (?,?,?,?,?,?,?)",
                      (roll, name, course, branch, section, date, status))
    conn.commit()
    conn.close()

# Edit helpers
def get_attendance(date=None, course=None, branch=None, section=None):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    query = "SELECT id, roll, name, course, branch, section, date, status FROM attendance WHERE 1=1"
    params = []
    if date:
        query += " AND date=?"
        params.append(date)
    if course:
        query += " AND course=?"
        params.append(course)
    if branch:
        query += " AND branch=?"
        params.append(branch)
    if section:
        query += " AND section=?"
        params.append(section)
    query += " ORDER BY roll"
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    return [{'id': r[0], 'roll': r[1], 'name': r[2], 'course': r[3], 'branch': r[4], 'section': r[5], 'date': r[6], 'status': r[7]} for r in rows]

def update_attendance(att_id, status):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE attendance SET status=? WHERE id=?", (status, int(att_id)))
    conn.commit()
    conn.close()