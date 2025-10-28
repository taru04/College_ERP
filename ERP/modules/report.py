# modules/report.py
import sqlite3
DB_FILE = 'erp.db'

def get_student_attendance_report(course, branch, section, date):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    query = """
        SELECT s.roll, s.name, s.course, s.branch, s.section,
               IFNULL(a.status,'Absent') as status
        FROM students s
        LEFT JOIN attendance a
            ON s.roll = a.roll AND a.date = ?
        WHERE s.course = ? AND s.branch = ? AND s.section = ?
        ORDER BY s.roll
    """
    c.execute(query, (date, course, branch, section))
    rows = c.fetchall()
    conn.close()
    return rows