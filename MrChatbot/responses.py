"""
responses.py
------------
Builds replies for each intent. All data comes from the DB
so each logged-in user sees THEIR own info.
"""

import random
from database import (
    get_user_courses, get_user_timetable, get_user_assignments,
    get_user_exams, get_attendance_summary, get_gpa_history
)
from seed_data import FEES, LIBRARY, ADMISSION, DOMAIN_WORDS


def reply_greeting(name=""):
    n = f", {name.title()}" if name else ""
    return random.choice([
        f"Hello{n}! 👋 Mr.Chatbot at your service. What can I help you with?",
        f"Hi{n}! 😊 Ready to make your day easier. Ask me anything!",
        f"Hey{n}! 🌟 I'm here and listening. What do you need?",
    ])


def reply_goodbye(name=""):
    n = f", {name.title()}" if name else ""
    return random.choice([
        f"Goodbye{n}! 👋 Good luck with your studies!",
        f"See you later{n}! 📚 Come back anytime!",
        f"Bye{n}! 😊 Take care!",
    ])


def reply_thanks():
    return random.choice([
        "You're welcome! 😄 Happy to help!",
        "My pleasure! 🌟 Anything else?",
        "Anytime! 🙏 Best of luck!",
        "Glad I could help! 😊",
    ])


def reply_gpa():
    return "GPA_OPEN"


def reply_gpa_history(user_id):
    history = get_gpa_history(user_id)
    if not history:
        return ("📊  No GPA records yet!\n\n"
                "Calculate your GPA first and I'll save it for you. 🧮")
    lines = ["📊  Your GPA History:\n"]
    for h in history:
        lines.append(f"  • {h['semester']:12s}  →  {h['gpa']:.2f}")
    avg = sum(h["gpa"] for h in history) / len(history)
    lines.append(f"\n  📈  Average CGPA: {avg:.2f}")
    return "\n".join(lines)


def reply_timetable(user_id, user_text):
    days = ["monday", "tuesday", "wednesday", "thursday", "friday"]
    q = user_text.lower()
    target_day = None
    for d in days:
        if d in q:
            target_day = d.capitalize()
            break

    rows = get_user_timetable(user_id, target_day)
    if not rows:
        if target_day:
            return f"📅  No classes on {target_day}! Enjoy your day off. 😊"
        return "📅  Your timetable looks empty. Contact admin?"

    if target_day:
        lines = [f"📅  {target_day} Timetable:\n"]
    else:
        lines = ["📅  Your Weekly Timetable:\n"]

    current_day = None
    for r in rows:
        if not target_day and r["day"] != current_day:
            lines.append(f"\n  📌 {r['day']}")
            current_day = r["day"]
        lines.append(f"  🕐  {r['time_slot']}  {r['code']}  "
                     f"{r['name'][:30]}  →  {r['room']}")
    return "\n".join(lines)


def reply_assignment(user_id, user_text):
    q = user_text.lower()
    pending_only = any(w in q for w in
                       ["pending", "remaining", "due", "not done"])
    rows = get_user_assignments(user_id, only_pending=pending_only)

    if not rows:
        return ("🎉  No assignments found!" if not pending_only
                else "🎉  No pending assignments! You're all caught up!")

    title = "Pending Assignments" if pending_only else "All Assignments"
    lines = [f"📝  {title}:\n"]
    for a in rows:
        icon = "⏳" if a["status"] == "Pending" else "✅"
        lines.append(f"  {icon}  [{a['code']}]  {a['task']}")
        lines.append(f"       Due: {a['due_date']}  |  "
                     f"Marks: {a['marks']}  |  {a['status']}\n")
    return "\n".join(lines)


def reply_exam(user_id, user_text):
    q = user_text.lower()
    kind = "Midterm" if any(w in q for w in ["midterm", "mid"]) else "Final"
    rows = get_user_exams(user_id, kind)
    if not rows:
        return f"📖  No {kind} exams scheduled yet."

    lines = [f"📖  {kind} Exam Schedule:\n"]
    for e in rows:
        lines.append(f"  📌  {e['name']} ({e['code']})")
        lines.append(f"       📅 {e['exam_date']}   🕐 {e['session']}   "
                     f"📍 {e['room']}\n")
    return "\n".join(lines)


def reply_courses(user_id):
    rows = get_user_courses(user_id)
    if not rows:
        return "🎓  No courses enrolled yet."
    lines = ["🎓  Your Courses This Semester:\n"]
    for c in rows:
        lines.append(f"  📘  {c['code']}  —  {c['name']}")
        lines.append(f"       Credit: {c['credit']} hrs  |  "
                     f"Teacher: {c['teacher']}\n")
    return "\n".join(lines)


def reply_fees():
    f = FEES
    return (
        "💰  Fee Structure:\n\n"
        f"  📌  Per Credit Hour  :  {f['per_credit_hour']}\n"
        f"  📌  Total Credits    :  {f['total_credits']}\n"
        f"  📌  Tuition Total    :  {f['tuition']}\n"
        f"  📌  Miscellaneous    :  {f['miscellaneous']}\n"
        f"  📌  Grand Total      :  {f['total']}\n\n"
        f"  💳  Payment         :  {f['payment']}\n"
        f"  ⚠️   Note             :  {f['deadline']}\n\n"
        f"  🎁  Scholarships    :  {f['scholarships']}"
    )


def reply_library():
    l = LIBRARY
    return (
        "📚  Library Info:\n\n"
        f"  📍  Location  :  {l['location']}\n"
        f"  ⏰  Hours     :  {l['hours']}\n"
        f"  📖  Books     :  {l['books']}\n"
        f"  📌  Borrow    :  {l['borrow']}\n"
        f"  ⚠️   Fine      :  {l['fine']}"
    )


def reply_admission():
    a = ADMISSION
    return (
        "🎓  Admission Info:\n\n"
        f"  📅  Last Date   :  {a['last_date']}\n"
        f"  📝  Entry Test  :  {a['test']}\n"
        f"  📊  Min Marks   :  {a['min_marks']}\n"
        f"  📎  Documents   :  {a['documents']}\n\n"
        f"  📞  Helpline    :  {a['helpline']}\n"
        f"  📧  Email       :  {a['email']}"
    )


def reply_attendance(user_id):
    summary = get_attendance_summary(user_id)
    if not summary:
        return "📋  No courses found to show attendance for."

    lines = ["📋  Your Attendance Summary:\n"]
    warnings = []
    for s in summary:
        if s["total"] == 0:
            icon = "—"
            pct_str = "no records"
        else:
            icon = "✅" if s["percent"] >= 75 else "⚠️"
            pct_str = f"{s['percent']:.0f}%  ({s['present']}/{s['total']})"
            if s["percent"] < 75 and s["total"] > 0:
                warnings.append(s["code"])
        lines.append(f"  {icon}  {s['code']:8s}  →  {pct_str}")

    if warnings:
        lines.append(f"\n⚠️  Short of 75% in: {', '.join(warnings)}")
        lines.append("    Attend more classes to avoid being dropped!")
    else:
        lines.append("\n✅  All courses are above 75%. Well done!")
    return "\n".join(lines)


def reply_attendance_mark():
    return "ATTENDANCE_OPEN"


def get_response(intent, user_text, user_id, name=""):
    if intent == "greeting":         return reply_greeting(name)
    if intent == "goodbye":          return reply_goodbye(name)
    if intent == "thanks":           return reply_thanks()
    if intent == "gpa":              return reply_gpa()
    if intent == "gpa_history":      return reply_gpa_history(user_id)
    if intent == "timetable":        return reply_timetable(user_id, user_text)
    if intent == "assignment":       return reply_assignment(user_id, user_text)
    if intent == "exam":             return reply_exam(user_id, user_text)
    if intent == "courses":          return reply_courses(user_id)
    if intent == "fees":             return reply_fees()
    if intent == "library":          return reply_library()
    if intent == "admission":        return reply_admission()
    if intent == "attendance":       return reply_attendance(user_id)
    if intent == "attendance_mark":  return reply_attendance_mark()
    return None

def keyword_fallback(user_text, user_id):
    """
    Catches queries by looking for domain keywords.
    This is the SAFETY NET — if the ML model is confused,
    this will still give the right answer based on keywords.
    """
    q = user_text.lower()

    # Day names are a strong signal for timetable
    days = ["monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday", "today", "tomorrow"]
    if any(d in q for d in days):
        return reply_timetable(user_id, user_text)

    # Check for domain keywords — order matters (most specific first)
    if any(w in q for w in ["timetable", "time table", "schedule",
                            "routine", "lecture", "class time",
                            "class timing", "when is my class",
                            "which room", "room number"]):
        return reply_timetable(user_id, user_text)

    if any(w in q for w in ["assignment", "assignments", "homework",
                            "due date", "deadline", "pending",
                            "submission", "submit", "project due"]):
        return reply_assignment(user_id, user_text)

    if any(w in q for w in ["exam", "exams", "test", "midterm",
                            "mid term", "final", "finals",
                            "examination", "quiz", "paper date"]):
        return reply_exam(user_id, user_text)

    if any(w in q for w in ["course", "courses", "subject", "subjects",
                            "credit", "credits", "teacher", "teaches",
                            "professor", "instructor", "who teaches",
                            "enrolled", "studying"]):
        return reply_courses(user_id)

    if any(w in q for w in ["attendance", "absent", "present",
                            "classes attended", "classes missed",
                            "shortage", "75%", "75 percent"]):
        if any(w in q for w in ["mark", "log", "record"]):
            return reply_attendance_mark()
        return reply_attendance(user_id)

    if any(w in q for w in ["gpa history", "previous gpa", "past gpa",
                            "gpa trend", "gpa record", "cgpa history",
                            "semester wise gpa", "all my gpa",
                            "gpa over time", "last semester gpa",
                            "my gpa records"]):
        return reply_gpa_history(user_id)

    if any(w in q for w in ["gpa", "cgpa", "grade point", "calculate gpa",
                            "gpa calculator", "grading"]):
        return reply_gpa()

    if any(w in q for w in ["fee", "fees", "tuition", "challan",
                            "scholarship", "payment", "per credit",
                            "how much", "cost", "price"]):
        return reply_fees()

    if any(w in q for w in ["library", "borrow", "book", "ieee",
                            "digital library", "reading room"]):
        return reply_library()

    if any(w in q for w in ["admission", "admissions", "apply",
                            "enroll", "enrollment", "entry test",
                            "merit", "eligibility", "documents required"]):
        return reply_admission()

    return None

def general_chat(user_text):
    q = user_text.lower()
    if any(w in q for w in ["how are you", "how r u", "you ok"]):
        return "I'm running smooth and ready! 😊 What do you need?"
    if any(w in q for w in ["who are you", "your name", "introduce",
                            "who made you"]):
        return ("I'm Mr.Chatbot 🤖 — your Bahria University Assistant!\n"
                "Built by Abdur Rehman & Ehsan using Python, SQLite, "
                "and a Naive Bayes + KNN ensemble.\n"
                "Ask me about courses, timetable, exams, attendance, "
                "GPA, and more!")
    if any(w in q for w in ["joke", "funny"]):
        return random.choice([
            "😂 Why do programmers prefer dark mode?\nBecause light attracts bugs! 🐛",
            "😄 Why did the student bring a ladder to school?\nTo go to high school! 🎒",
            "🤣 What do computers eat?\nMicrochips! 💻",
        ])
    if any(w in q for w in ["motivate", "stressed", "tired", "give up"]):
        return ("Hey, you've got this! 💪\n"
                "Break work into 25-min sessions. "
                "Every expert was once a beginner. 🚀")
    if any(w in q for w in ["ok", "okay", "alright", "got it", "sure", "cool"]):
        return random.choice([
            "Great! 😊 Anything else?",
            "Awesome! 👍 What's next?",
            "Perfect! 🌟",
        ])
    return None


OUT_OF_DOMAIN = (
    "Hmm, that seems outside my domain 🤔\n"
    "I can help with courses, timetable, assignments, exams, attendance, "
    "GPA, fees, library, and admission. What would you like to know?"
)


def is_domain(text):
    words = set(text.lower().replace("?", "").replace("!", "").split())
    return bool(words & DOMAIN_WORDS)
