from flask import Flask, render_template, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'corvit.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ──────────────────────────────────────────────
# MAIN DASHBOARD
# ──────────────────────────────────────────────
@app.route('/')
def dashboard():
    return render_template('dashboard.html')


# ──────────────────────────────────────────────
# STUDENTS PAGE
# ──────────────────────────────────────────────
@app.route('/students')
def students():
    return render_template('students.html')


# ──────────────────────────────────────────────
# STAFF PAGE
# ──────────────────────────────────────────────
@app.route('/staff')
def staff():
    return render_template('staff.html')


# ──────────────────────────────────────────────
# FEES PAGE
# ──────────────────────────────────────────────
@app.route('/fees')
def fees():
    return render_template('fees.html')


# ──────────────────────────────────────────────
# RESULTS PAGE
# ──────────────────────────────────────────────
@app.route('/results')
def results():
    return render_template('results.html')


# ──────────────────────────────────────────────
# PLACEMENTS PAGE
# ──────────────────────────────────────────────
@app.route('/placements')
def placements():
    return render_template('placements.html')


# ──────────────────────────────────────────────
# EVENTS PAGE
# ──────────────────────────────────────────────
@app.route('/events')
def events():
    return render_template('events.html')


# ══════════════════════════════════════════════
# API ENDPOINTS
# ══════════════════════════════════════════════

@app.route('/api/summary')
def api_summary():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM students WHERE status='Active'")
    active_students = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM students WHERE status='Graduated'")
    graduated = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM staff WHERE is_active=1")
    active_staff = c.fetchone()[0]

    c.execute("SELECT SUM(amount_due), SUM(amount_paid) FROM fees")
    row = c.fetchone()
    total_due = row[0] or 0
    total_paid = row[1] or 0
    fee_pending = total_due - total_paid

    c.execute("SELECT COUNT(*) FROM placements")
    placements_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM programs WHERE is_active=1")
    programs_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM certifications")
    certs_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM events")
    events_count = c.fetchone()[0]

    # Attendance rate
    c.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'")
    present = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM attendance")
    total_att = c.fetchone()[0]
    att_rate = round((present / total_att * 100) if total_att else 0, 1)

    conn.close()
    return jsonify({
        'active_students': active_students,
        'graduated': graduated,
        'active_staff': active_staff,
        'total_due': total_due,
        'total_paid': total_paid,
        'fee_pending': fee_pending,
        'placements': placements_count,
        'programs': programs_count,
        'certifications': certs_count,
        'events': events_count,
        'attendance_rate': att_rate,
    })


@app.route('/api/students_by_dept')
def api_students_by_dept():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT d.dept_name, COUNT(s.student_id) as cnt
        FROM departments d
        LEFT JOIN programs p ON d.dept_id = p.dept_id
        LEFT JOIN students s ON p.program_id = s.program_id
        GROUP BY d.dept_name
        ORDER BY cnt DESC
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([{'dept': r['dept_name'], 'count': r['cnt']} for r in rows])


@app.route('/api/grade_distribution')
def api_grade_distribution():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT grade, COUNT(*) as cnt FROM results GROUP BY grade ORDER BY grade")
    rows = c.fetchall()
    conn.close()
    return jsonify([{'grade': r['grade'], 'count': r['cnt']} for r in rows])


@app.route('/api/attendance_summary')
def api_attendance_summary():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT status, COUNT(*) as cnt FROM attendance GROUP BY status")
    rows = c.fetchall()
    conn.close()
    return jsonify([{'status': r['status'], 'count': r['cnt']} for r in rows])


@app.route('/api/fee_summary')
def api_fee_summary():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT payment_method, COUNT(*) as cnt, SUM(amount_paid) as total FROM fees WHERE payment_method IS NOT NULL GROUP BY payment_method")
    rows = c.fetchall()
    conn.close()
    return jsonify([{'method': r['payment_method'], 'count': r['cnt'], 'total': r['total']} for r in rows])


@app.route('/api/admissions_trend')
def api_admissions_trend():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT strftime('%Y-%m', admission_date) as month, COUNT(*) as cnt
        FROM students
        GROUP BY strftime('%Y-%m', admission_date)
        ORDER BY month
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([{'month': r['month'], 'count': r['cnt']} for r in rows])


@app.route('/api/placements_list')
def api_placements_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT s.full_name, s.reg_no, p.company_name, p.job_title,
               p.salary_pkr, p.city, p.placement_date, p.placement_type
        FROM placements p
        JOIN students s ON p.student_id = s.student_id
        ORDER BY p.salary_pkr DESC
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/students_list')
def api_students_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT s.student_id, s.reg_no, s.full_name, s.gender, s.email,
               s.phone, s.admission_date, s.status, pr.program_name,
               d.dept_name
        FROM students s
        JOIN programs pr ON s.program_id = pr.program_id
        JOIN departments d ON pr.dept_id = d.dept_id
        ORDER BY s.admission_date DESC
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/staff_list')
def api_staff_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT st.staff_id, st.full_name, st.designation, st.qualification,
               st.specialization, st.email, st.phone, st.join_date,
               st.is_active, d.dept_name
        FROM staff st
        JOIN departments d ON st.dept_id = d.dept_id
        ORDER BY st.join_date
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/fees_list')
def api_fees_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT s.full_name, s.reg_no, f.semester_no, f.amount_due,
               f.amount_paid, f.due_date, f.paid_date, f.payment_method, f.status
        FROM fees f
        JOIN students s ON f.student_id = s.student_id
        ORDER BY f.due_date DESC
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/results_list')
def api_results_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT s.full_name, s.reg_no, sub.subject_name, sub.subject_code,
               r.mid_marks, r.final_marks, r.assignment, r.grade, r.status
        FROM results r
        JOIN enrollments e ON r.enroll_id = e.enroll_id
        JOIN students s ON e.student_id = s.student_id
        JOIN subjects sub ON e.subject_id = sub.subject_id
        ORDER BY r.grade
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/events_list')
def api_events_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM events ORDER BY event_date")
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/certifications_summary')
def api_certifications_summary():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT c.cert_name, c.provider, c.duration_hrs, c.fee, c.instructor,
               COUNT(ce.ce_id) as enrolled,
               SUM(CASE WHEN ce.completion_status='Completed' THEN 1 ELSE 0 END) as completed
        FROM certifications c
        LEFT JOIN cert_enrollments ce ON c.cert_id = ce.cert_id
        GROUP BY c.cert_id
        ORDER BY enrolled DESC
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route('/api/top_performers')
def api_top_performers():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        SELECT s.full_name, s.reg_no, AVG(r.grade) as avg_grade,
               COUNT(r.result_id) as subjects
        FROM results r
        JOIN enrollments e ON r.enroll_id = e.enroll_id
        JOIN students s ON e.student_id = s.student_id
        WHERE r.status = 'Pass'
        GROUP BY s.student_id
        ORDER BY avg_grade DESC
        LIMIT 5
    """)
    rows = c.fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
