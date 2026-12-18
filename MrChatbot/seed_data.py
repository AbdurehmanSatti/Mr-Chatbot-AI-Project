"""
seed_data.py
------------
Populates the database with default Bahria University data
ONLY if the tables are empty. Safe to run multiple times.
"""

from database import get_conn

COURSES = [
    ("CS-301",  "Artificial Intelligence",                       2, "Maam Zainab Iftikhar"),
    ("CS-302",  "Artificial Intelligence Lab",                   1, "Maam Zainab Iftikhar"),
    ("CS-201",  "Big Data Analytics",                            2, "Maam Ameena Saeed"),
    ("CS-202",  "Big Data Analytics Lab",                        1, "Mr Ubaid ur Rehman"),
    ("CS-401",  "Computer Organization and Assembly Language",   2, "Sir Adnan Jelani"),
    ("CS-403",  "COAL Lab",                                      1, "Sir Adnan Jelani"),
    ("CS-101",  "Mobile Application Development",                2, "Sir Jawwad Ijaz"),
    ("CS-99",   "Mobile Application Development Lab",            1, "Sir Jawwad Ijaz"),
    ("ENG-101", "IT Infrastructure",                             3, "Sir Usman Shafique"),
]

TIMETABLE = [
    ("CS-99",   "Monday",    "08:30 - 10:00", "NC LAB 3"),
    ("ENG-101", "Monday",    "11:30 - 01:00", "HL-19"),
    ("CS-301",  "Tuesday",   "11:30 - 01:30", "HL-17"),
    ("CS-202",  "Tuesday",   "02:30 - 05:30", "NC LAB 4"),
    ("CS-302",  "Wednesday", "11:30 - 02:30", "OC LAB 1"),
    ("CS-403",  "Wednesday", "02:30 - 05:30", "OC LAB 4"),
    ("CS-201",  "Thursday",  "08:30 - 10:30", "HL-16"),
    ("CS-101",  "Thursday",  "10:30 - 12:30", "NC-16"),
    ("ENG-101", "Friday",    "08:30 - 10:00", "HL-16"),
    ("CS-401",  "Friday",    "10:00 - 12:00", "HL-19"),
]

ASSIGNMENTS = [
    ("CS-301", "Create a Chatbot",            "20-May-2026", 10, "Pending"),
    ("CS-302", "Open ended Lab",              "13-May-2026",  6, "On spot"),
    ("CS-201", "Project Decided by MAAM",     "19-May-2026", 10, "Pending"),
    ("CS-202", "Open ended Lab",              "12-May-2026",  6, "On spot"),
    ("CS-401", "Bingo Game",                  "20-May-2026",  6, "Pending"),
    ("CS-403", "Grouped Open ended Lab",      "13-May-2026",  6, "On spot"),
    ("CS-101", "Build a Mobile App",          "14-May-2026", 10, "Pending"),
]

EXAMS = [
    ("ENG-101", "06 Jun 2026", "Session I", "Check Portal", "Final"),
    ("CS-101",  "10 Jun 2026", "Session I", "Check Portal", "Final"),
    ("CS-401",  "11 Jun 2026", "Session I", "Check Portal", "Final"),
    ("CS-201",  "13 Jun 2026", "Session I", "Check Portal", "Final"),
    ("CS-301",  "14 Jun 2026", "Session I", "Check Portal", "Final"),
]


def seed():
    conn = get_conn()
    c = conn.cursor()
    if c.execute("SELECT COUNT(*) FROM courses").fetchone()[0] == 0:
        c.executemany(
            "INSERT INTO courses (code, name, credit, teacher) VALUES (?, ?, ?, ?)",
            COURSES
        )
        c.executemany(
            "INSERT INTO timetable (course_code, day, time_slot, room) "
            "VALUES (?, ?, ?, ?)", TIMETABLE
        )
        c.executemany(
            "INSERT INTO assignments (course_code, task, due_date, marks, status) "
            "VALUES (?, ?, ?, ?, ?)", ASSIGNMENTS
        )
        c.executemany(
            "INSERT INTO exams (course_code, exam_date, session, room, exam_type) "
            "VALUES (?, ?, ?, ?, ?)", EXAMS
        )
        conn.commit()
        print("✓ Database seeded with default Bahria data.")

        # Seed sample attendance & GPA for any existing users
        _seed_user_activity(conn)

    else:
        print("✓ Database already has data, skipping seed.")
    conn.close()


def _seed_user_activity(conn):
    """Add sample attendance and GPA data for all registered users."""
    c = conn.cursor()
    users = c.execute(
        "SELECT user_id FROM users WHERE role='user'"
    ).fetchall()

    for row in users:
        uid = row[0]

        # Skip if this user already has attendance data
        existing = c.execute(
            "SELECT COUNT(*) FROM attendance WHERE user_id=?", (uid,)
        ).fetchone()[0]
        if existing > 0:
            continue

        # Sample attendance records
        attendance_data = [
            (uid, "CS-301", "2026-05-01", "Present"),
            (uid, "CS-301", "2026-05-06", "Present"),
            (uid, "CS-301", "2026-05-08", "Present"),
            (uid, "CS-301", "2026-05-13", "Absent"),
            (uid, "CS-201", "2026-05-01", "Present"),
            (uid, "CS-201", "2026-05-08", "Present"),
            (uid, "CS-201", "2026-05-15", "Absent"),
            (uid, "CS-201", "2026-05-17", "Absent"),
            (uid, "CS-401", "2026-05-02", "Present"),
            (uid, "CS-401", "2026-05-09", "Present"),
            (uid, "CS-401", "2026-05-16", "Present"),
            (uid, "CS-101", "2026-05-01", "Present"),
            (uid, "CS-101", "2026-05-08", "Absent"),
            (uid, "CS-101", "2026-05-15", "Present"),
            (uid, "ENG-101", "2026-05-02", "Present"),
            (uid, "ENG-101", "2026-05-09", "Present"),
            (uid, "ENG-101", "2026-05-16", "Present"),
            (uid, "ENG-101", "2026-05-19", "Present"),
        ]
        c.executemany(
            "INSERT INTO attendance (user_id, course_code, date, status) "
            "VALUES (?, ?, ?, ?)", attendance_data
        )

        # Sample GPA history
        gpa_data = [
            (uid, "Fall 2024", 3.21),
            (uid, "Spring 2025", 3.45),
            (uid, "Fall 2025", 3.67),
        ]
        c.executemany(
            "INSERT INTO gpa_history (user_id, semester, gpa) "
            "VALUES (?, ?, ?)", gpa_data
        )

    conn.commit()
    print("✓ Sample attendance & GPA data seeded for users.")


FEES = {
    "per_credit_hour":  "PKR 7,100",
    "total_credits":    "15 credit hours",
    "tuition":          "PKR 1,06,500  (15 X 7,100)",
    "miscellaneous":    "PKR 15,000",
    "total":            "PKR 1,21,500",
    "payment":          "Bank Alfalah | HBL QuickPay | Askari Bank",
    "deadline":         "Pay within 15 days of semester start (PKR 100/day late fine)",
    "scholarships":     "Merit 50% | Need-based | Sports | Hafiz-e-Quran",
}

LIBRARY = {
    "location": "Business School",
    "hours":    "Mon - Fri: 8 AM - 6 PM  |  Sat - Sun: Closed",
    "books":    "50,000+ books + IEEE / ACM digital access",
    "borrow":   "3 books per student, 14-day period",
    "fine":     "PKR 5 per day for late return",
}

ADMISSION = {
    "last_date":  "August 30",
    "test":       "Bahria University Aptitude Test (Math + English + IQ)",
    "min_marks":  "50% marks in Intermediate / A-Levels",
    "documents":  "Matric cert, Inter cert, CNIC copy, 4 photos, Character cert",
    "helpline":   "051-111-111-028",
    "email":      "admissions@bahria.edu.pk",
}

GPA_SCALE = {
    "A+": 4.0, "A": 4.0, "A-": 3.7,
    "B+": 3.3, "B": 3.0, "B-": 2.7,
    "C+": 2.3, "C": 2.0, "C-": 1.7,
    "D+": 1.3, "D": 1.0, "F":  0.0,
}

DOMAIN_WORDS = {
    "assignment", "timetable", "schedule", "class", "lecture", "exam", "test",
    "midterm", "final", "gpa", "cgpa", "grade", "result", "fee", "fees",
    "tuition", "scholarship", "admission", "apply", "library", "book", "borrow",
    "course", "subject", "teacher", "professor", "semester", "university",
    "bahria", "campus", "submit", "deadline", "due", "project", "marks",
    "credit", "lms", "portal", "session", "attendance", "present", "absent",
    "ai", "artificial", "intelligence", "big", "data", "analytics",
    "coal", "assembly", "organization", "mad", "mobile", "application",
    "development", "infrastructure", "it", "quran", "islamic", "lab",
    "practical", "nc", "oc", "hl", "room", "hall",
    "zainab", "iftikhar", "ameena", "saeed", "ubaid", "rehman",
    "adnan", "jelani", "jawwad", "ijaz", "usman", "shafique",
    "alfalah", "hbl", "quickpay", "askari", "bank", "challan", "payment",
}
