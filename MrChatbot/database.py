"""
database.py
-----------
SQLite database layer for Mr.Chatbot.
- Creates all tables on first run
- Provides helper functions for every other file to use
- Includes admin queries for the admin dashboard
"""

import sqlite3
import hashlib
from datetime import datetime

import os as _os
DB_FILE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "university.db")

def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create every table if it doesn't already exist."""
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        username    TEXT UNIQUE NOT NULL,
        password    TEXT NOT NULL,
        full_name   TEXT,
        role        TEXT DEFAULT 'user',
        created_at  TEXT DEFAULT CURRENT_TIMESTAMP,
        last_login  TEXT
    );
    CREATE TABLE IF NOT EXISTS courses (
        code        TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        credit      INTEGER,
        teacher     TEXT
    );
    CREATE TABLE IF NOT EXISTS enrollments (
        user_id     INTEGER,
        course_code TEXT,
        PRIMARY KEY (user_id, course_code),
        FOREIGN KEY (user_id)     REFERENCES users(user_id),
        FOREIGN KEY (course_code) REFERENCES courses(code)
    );
    CREATE TABLE IF NOT EXISTS timetable (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT,
        day         TEXT,
        time_slot   TEXT,
        room        TEXT,
        FOREIGN KEY (course_code) REFERENCES courses(code)
    );
    CREATE TABLE IF NOT EXISTS assignments (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT,
        task        TEXT,
        due_date    TEXT,
        marks       INTEGER,
        status      TEXT DEFAULT 'Pending',
        FOREIGN KEY (course_code) REFERENCES courses(code)
    );
    CREATE TABLE IF NOT EXISTS exams (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        course_code TEXT,
        exam_date   TEXT,
        session     TEXT,
        room        TEXT,
        exam_type   TEXT,
        FOREIGN KEY (course_code) REFERENCES courses(code)
    );
    CREATE TABLE IF NOT EXISTS attendance (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER,
        course_code TEXT,
        date        TEXT,
        status      TEXT,
        FOREIGN KEY (user_id)     REFERENCES users(user_id),
        FOREIGN KEY (course_code) REFERENCES courses(code)
    );
    CREATE TABLE IF NOT EXISTS gpa_history (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER,
        semester    TEXT,
        gpa         REAL,
        recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    );
    CREATE TABLE IF NOT EXISTS chat_history (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER,
        sender      TEXT,
        message     TEXT,
        timestamp   TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    );
    """)
    conn.commit()
    conn.close()


def ensure_admin():
    """Create the default admin account if it doesn't exist.
    Default credentials:  admin / admin@123
    """
    conn = get_conn()
    row = conn.execute(
        "SELECT user_id FROM users WHERE role='admin'"
    ).fetchone()
    if not row:
        conn.execute(
            "INSERT INTO users (username, password, full_name, role) "
            "VALUES (?, ?, ?, ?)",
            ("admin", _hash("admin@123"),
             "Abdur Rehman (Admin)", "admin")
        )
        conn.commit()
        print("✓ Default admin created  →  username: admin  |  password: admin@123")
    conn.close()


def _hash(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username, password, full_name=""):
    if not username or not password:
        return False, "Username and password required."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."

    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (username, password, full_name, role) "
            "VALUES (?, ?, ?, 'user')",
            (username.strip().lower(), _hash(password), full_name.strip())
        )
        conn.commit()
        user_id = conn.execute(
            "SELECT user_id FROM users WHERE username=?",
            (username.strip().lower(),)
        ).fetchone()["user_id"]
        for row in conn.execute("SELECT code FROM courses").fetchall():
            conn.execute(
                "INSERT OR IGNORE INTO enrollments (user_id, course_code) "
                "VALUES (?, ?)", (user_id, row["code"])
            )
        conn.commit()
        return True, "Registered successfully! You can now login."
    except sqlite3.IntegrityError:
        return False, "Username already exists. Try logging in."
    finally:
        conn.close()


def login_user(username, password):
    """Returns (user_id, full_name, role) on success, else (None, None, None)."""
    conn = get_conn()
    row = conn.execute(
        "SELECT user_id, full_name, role FROM users "
        "WHERE username=? AND password=?",
        (username.strip().lower(), _hash(password))
    ).fetchone()
    if row:
        conn.execute(
            "UPDATE users SET last_login=? WHERE user_id=?",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), row["user_id"])
        )
        conn.commit()
        conn.close()
        return row["user_id"], row["full_name"], row["role"]
    conn.close()
    return None, None, None


# ───────────────────────────────────────────────────────────
#  USER DATA FETCHERS
# ───────────────────────────────────────────────────────────
def get_user_courses(user_id):
    conn = get_conn()
    rows = conn.execute("""
        SELECT c.code, c.name, c.credit, c.teacher
        FROM courses c
        JOIN enrollments e ON c.code = e.course_code
        WHERE e.user_id = ? ORDER BY c.code
    """, (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_timetable(user_id, day=None):
    conn = get_conn()
    sql = """
        SELECT t.day, t.time_slot, t.room, c.code, c.name
        FROM timetable t
        JOIN courses c     ON t.course_code = c.code
        JOIN enrollments e ON e.course_code = c.code
        WHERE e.user_id = ?
    """
    params = [user_id]
    if day:
        sql += " AND LOWER(t.day) = LOWER(?)"
        params.append(day)
    sql += " ORDER BY t.day, t.time_slot"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_assignments(user_id, only_pending=False):
    conn = get_conn()
    sql = """
        SELECT a.id, a.task, a.due_date, a.marks, a.status, c.code, c.name
        FROM assignments a
        JOIN courses c     ON a.course_code = c.code
        JOIN enrollments e ON e.course_code = c.code
        WHERE e.user_id = ?
    """
    params = [user_id]
    if only_pending:
        sql += " AND a.status = 'Pending'"
    sql += " ORDER BY a.due_date"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_exams(user_id, exam_type="Final"):
    conn = get_conn()
    rows = conn.execute("""
        SELECT e.exam_date, e.session, e.room, e.exam_type, c.code, c.name
        FROM exams e
        JOIN courses c      ON e.course_code = c.code
        JOIN enrollments en ON en.course_code = c.code
        WHERE en.user_id = ? AND e.exam_type = ?
        ORDER BY e.exam_date
    """, (user_id, exam_type)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ───────────────────────────────────────────────────────────
#  ATTENDANCE
# ───────────────────────────────────────────────────────────
def mark_attendance(user_id, course_code, status):
    conn = get_conn()
    conn.execute(
        "INSERT INTO attendance (user_id, course_code, date, status) "
        "VALUES (?, ?, ?, ?)",
        (user_id, course_code, datetime.now().strftime("%Y-%m-%d"), status)
    )
    conn.commit()
    conn.close()


def get_attendance_summary(user_id):
    conn = get_conn()
    rows = conn.execute("""
        SELECT c.code, c.name,
               SUM(CASE WHEN a.status='Present' THEN 1 ELSE 0 END) AS present,
               COUNT(a.id) AS total
        FROM courses c
        JOIN enrollments e ON e.course_code = c.code
        LEFT JOIN attendance a
            ON a.course_code = c.code AND a.user_id = e.user_id
        WHERE e.user_id = ?
        GROUP BY c.code
    """, (user_id,)).fetchall()
    conn.close()
    result = []
    for r in rows:
        total = r["total"] or 0
        present = r["present"] or 0
        pct = (present / total * 100) if total else 0
        result.append({
            "code": r["code"], "name": r["name"],
            "present": present, "total": total, "percent": pct
        })
    return result


# ───────────────────────────────────────────────────────────
#  GPA HISTORY
# ───────────────────────────────────────────────────────────
def save_gpa(user_id, semester, gpa):
    conn = get_conn()
    conn.execute(
        "INSERT INTO gpa_history (user_id, semester, gpa) VALUES (?, ?, ?)",
        (user_id, semester, gpa)
    )
    conn.commit()
    conn.close()


def get_gpa_history(user_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT semester, gpa, recorded_at FROM gpa_history "
        "WHERE user_id=? ORDER BY recorded_at",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ───────────────────────────────────────────────────────────
#  CHAT HISTORY
# ───────────────────────────────────────────────────────────
def save_chat(user_id, sender, message):
    conn = get_conn()
    conn.execute(
        "INSERT INTO chat_history (user_id, sender, message) "
        "VALUES (?, ?, ?)",
        (user_id, sender, message)
    )
    conn.commit()
    conn.close()


def get_chat_history(user_id, limit=200):
    conn = get_conn()
    rows = conn.execute(
        "SELECT sender, message, timestamp FROM chat_history "
        "WHERE user_id=? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return list(reversed([dict(r) for r in rows]))


# ───────────────────────────────────────────────────────────
#  ADMIN QUERIES
# ───────────────────────────────────────────────────────────
def admin_list_users():
    """Return all non-admin users with activity stats."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT u.user_id, u.username, u.full_name, u.role,
               u.created_at, u.last_login,
               (SELECT COUNT(*) FROM chat_history WHERE user_id=u.user_id) AS chat_count,
               (SELECT COUNT(*) FROM attendance   WHERE user_id=u.user_id) AS att_count,
               (SELECT COUNT(*) FROM gpa_history  WHERE user_id=u.user_id) AS gpa_count
        FROM users u
        WHERE u.role = 'user'
        ORDER BY u.created_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def admin_stats():
    conn = get_conn()
    total_users = conn.execute(
        "SELECT COUNT(*) FROM users WHERE role='user'"
    ).fetchone()[0]
    total_chats = conn.execute("SELECT COUNT(*) FROM chat_history").fetchone()[0]
    total_atts  = conn.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
    total_gpas  = conn.execute("SELECT COUNT(*) FROM gpa_history").fetchone()[0]
    conn.close()
    return {
        "users": total_users, "messages": total_chats,
        "attendance": total_atts, "gpa_records": total_gpas,
    }


def admin_delete_user(user_id):
    conn = get_conn()
    for tbl in ("chat_history", "attendance", "gpa_history",
                "enrollments", "users"):
        conn.execute(f"DELETE FROM {tbl} WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()
