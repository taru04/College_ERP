# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from modules import student, attendance, report
import sqlite3

app = Flask(__name__)
app.secret_key = 'erp_secret_key'

# Initialize DB and preload sample students (only if empty)
@app.before_request
def initialize_db():
    student.init_db()
    attendance.init_db()
    existing = student.get_all_students()
    if not existing:
        student.add_student(101, "Alice", "BTech", "CSE", "A", "alice@gmail.com")
        student.add_student(102, "Bob", "BTech", "CSE", "A", "bob@gmail.com")
        student.add_student(103, "Charlie", "BTech", "CSE", "B", "charlie@gmail.com")
        student.add_student(104, "David", "BTech", "ECE", "A", "david@gmail.com")

# --------- Login / Register / Forgot ----------
@app.route('/', methods=['GET','POST'])
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username and password:
            return redirect(url_for('dashboard'))
        flash("Enter valid credentials", "danger")
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        flash("Registered (demo)", "success")
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/forgot_password', methods=['GET','POST'])
def forgot_password():
    if request.method=='POST':
        flash("Reset link sent (demo)", "info")
        return redirect(url_for('login'))
    return render_template('forgot_password.html')

# --------- Dashboard (has sidebar) ----------
@app.route('/dashboard')
def dashboard():
    # summary counts (example)
    students = student.get_all_students()
    conn = sqlite3.connect('erp.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM attendance")
    total_att = c.fetchone()[0]
    conn.close()
    return render_template('dashboard.html', total_students=len(students), total_attendance=total_att)

# --------- Add / Remove Students ----------
@app.route('/add_student', methods=['GET','POST'])
def add_student_route():
    if request.method=='POST':
        roll = request.form.get('roll')
        name = request.form.get('name')
        course = request.form.get('course')
        branch = request.form.get('branch')
        section = request.form.get('section')
        email = request.form.get('email')
        try:
            student.add_student(int(roll), name, course, branch, section, email)
            flash("Student added", "success")
        except Exception as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for('add_student_route'))
    return render_template('add_student.html')

@app.route('/remove_student', methods=['GET','POST'])
def remove_student_route():
    students_list = student.get_all_students()
    if request.method=='POST':
        roll = request.form.get('roll')
        student.remove_student(int(roll))
        flash("Student removed", "success")
        return redirect(url_for('remove_student_route'))
    return render_template('remove_student.html', students=students_list)

# --------- Mark Attendance ----------
@app.route('/mark_attendance', methods=['GET','POST'])
def mark_attendance_route():
    courses = ["BTech","MTech"]
    branches = ["CSE","ECE"]
    sections = ["A","B"]
    students_list = []

    # get filters from form (POST) or query (GET)
    selected_course = request.form.get('course') or request.args.get('course')
    selected_branch = request.form.get('branch') or request.args.get('branch')
    selected_section = request.form.get('section') or request.args.get('section')
    selected_date = request.form.get('date') or request.args.get('date')

    if selected_course and selected_branch and selected_section:
        students_list = student.get_students_filtered(selected_course, selected_branch, selected_section)

    if request.method=='POST' and request.form.get('submit_attendance'):
        updates = {}
        for key, val in request.form.items():
            if key.startswith('present_'):
                try:
                    r = int(key.split('_',1)[1])
                    updates[r] = 'Present'
                except:
                    pass
        rolls_text = request.form.get('rolls')
        if rolls_text:
            for x in rolls_text.split(','):
                x = x.strip()
                if x.isdigit():
                    updates[int(x)] = 'Present'
        if selected_date and updates:
            attendance.update_attendance_batch(selected_date, updates,
                                               course=selected_course,
                                               branch=selected_branch,
                                               section=selected_section)
            flash(f"Attendance saved for {len(updates)} students on {selected_date}", "success")
            return redirect(url_for('mark_attendance_route'))
    return render_template('mark_attendance.html',
                           courses=courses, branches=branches, sections=sections,
                           students=students_list,
                           selected_course=selected_course, selected_branch=selected_branch,
                           selected_section=selected_section, selected_date=selected_date)

# --------- Edit Attendance ----------
@app.route('/edit_attendance', methods=['GET','POST'])
def edit_attendance_route():
    attendance_list = []
    selected_course = None
    selected_branch = None
    selected_section = None
    selected_date = None

    if request.method=='POST':
        if 'filter' in request.form:
            selected_date = request.form.get('date')
            selected_course = request.form.get('course')
            selected_branch = request.form.get('branch')
            selected_section = request.form.get('section')
            attendance_list = attendance.get_attendance(date=selected_date, course=selected_course,
                                                        branch=selected_branch, section=selected_section)
        elif 'update' in request.form:
            for key, val in request.form.items():
                if key.startswith('status_'):
                    try:
                        att_id = int(key.split('_',1)[1])
                        attendance.update_attendance(att_id, val)
                    except:
                        pass
            flash("Attendance updated", "success")
            return redirect(url_for('edit_attendance_route'))

    courses = ["BTech","MTech"]
    branches = ["CSE","ECE"]
    sections = ["A","B"]
    return render_template('edit_attendance.html', attendance_list=attendance_list,
                           courses=courses, branches=branches, sections=sections,
                           selected_course=selected_course, selected_branch=selected_branch,
                           selected_section=selected_section, selected_date=selected_date)

# --------- Student Report ----------
@app.route('/student_report', methods=['GET','POST'])
def student_report_route():
    courses = ["BTech","MTech"]
    branches = ["CSE","ECE"]
    sections = ["A","B"]
    report_data = []
    if request.method=='POST':
        course = request.form.get('course')
        branch = request.form.get('branch')
        section = request.form.get('section')
        date = request.form.get('date')
        report_data = report.get_student_attendance_report(course, branch, section, date)
        return render_template('student_report.html', courses=courses, branches=branches, sections=sections,
                               report_data=report_data, selected_course=course, selected_branch=branch,
                               selected_section=section, selected_date=date)
    return render_template('student_report.html', courses=courses, branches=branches, sections=sections, report_data=report_data)

# --------- Attendance Report (all rows) ----------
@app.route('/attendance_report')
def attendance_report_route():
    conn = sqlite3.connect('erp.db')
    c = conn.cursor()
    c.execute("SELECT roll,name,course,branch,section,date,status FROM attendance ORDER BY date DESC, roll")
    rows = c.fetchall()
    conn.close()
    return render_template('attendance_report.html', attendance=rows)

# --------- View Students (reuses student_report template for list) ----------
@app.route('/view_students')
def view_students_route():
    students_list = student.get_all_students()
    return render_template('student_report.html', students=students_list)
# ---------- API: student branch counts ----------
@app.route('/api/student_branch_counts')
def api_student_branch_counts():
    conn = sqlite3.connect('erp.db')
    c = conn.cursor()
    c.execute("SELECT branch, COUNT(*) FROM students GROUP BY branch ORDER BY branch")
    rows = c.fetchall()
    conn.close()
    labels = [r[0] for r in rows]
    data = [r[1] for r in rows]
    return jsonify({'labels': labels, 'data': data})

# ---------- API: student section counts (overall) ----------
@app.route('/api/student_section_counts')
def api_student_section_counts():
    conn = sqlite3.connect('erp.db')
    c = conn.cursor()
    c.execute("SELECT section, COUNT(*) FROM students GROUP BY section ORDER BY section")
    rows = c.fetchall()
    conn.close()
    labels = [r[0] for r in rows]
    data = [r[1] for r in rows]
    return jsonify({'labels': labels, 'data': data})

# ---------- API: attendance trend (last N days) ----------
@app.route('/api/attendance_trend')
def api_attendance_trend():
    # optional ?limit=10
    limit = int(request.args.get('limit', 10))
    conn = sqlite3.connect('erp.db')
    c = conn.cursor()
    # Get per-date counts (present and total)
    c.execute("""
        SELECT date,
               SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present_count,
               COUNT(*) as total_count
        FROM attendance
        GROUP BY date
        ORDER BY date DESC
        LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()
    # rows are newest first — reverse for chronological line chart
    rows = rows[::-1]
    labels = [r[0] for r in rows]
    percents = []
    for r in rows:
        total = r[2] if r[2] else 0
        present = r[1] if r[1] else 0
        perc = round((present / total * 100), 2) if total > 0 else 0
        percents.append(perc)
    return jsonify({'labels': labels, 'data': percents})

# ---------- API: present vs absent summary (for a date or overall) ----------
@app.route('/api/present_absent')
def api_present_absent():
    # optional ?date=YYYY-MM-DD
    date = request.args.get('date')
    conn = sqlite3.connect('erp.db')
    c = conn.cursor()
    if date:
        c.execute("""
            SELECT SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                   SUM(CASE WHEN status!='Present' THEN 1 ELSE 0 END) as absent
            FROM attendance WHERE date=?
        """, (date,))
    else:
        c.execute("""
            SELECT SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                   SUM(CASE WHEN status!='Present' THEN 1 ELSE 0 END) as absent
            FROM attendance
        """)
    row = c.fetchone()
    conn.close()
    present = int(row[0] or 0)
    absent = int(row[1] or 0)
    return jsonify({'present': present, 'absent': absent})

if __name__=='__main__':
    app.run(debug=True)