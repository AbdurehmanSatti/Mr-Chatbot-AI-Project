"""
gui.py
------
Main chat window for normal users.
Receives (user_id, user_name) from auth and personalizes everything.
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import datetime

from model     import train_model, predict
from responses import (get_response, keyword_fallback,
                       general_chat, OUT_OF_DOMAIN)
from database  import (save_chat, get_user_courses, mark_attendance,
                       save_gpa)
from seed_data import GPA_SCALE

# ── Colors ──────────────────────────────────────────────────
BG         = "#f7f9fc"
CHAT_BG    = "#f0f6fc"
BANNER_BG  = "#e8f4fd"
BANNER_FG  = "#1a3a5c"
HDR_BG     = "#1a3a5c"
HDR_FG     = "#ffffff"
HDR_SUB    = "#a8c4e0"
FOOTER_BG  = "#eaf4fb"
CHIPS_BG   = "#e0eff9"
CHIPS_BDR  = "#c8dff2"
CHIP_BG    = "#ffffff"
CHIP_BDR   = "#aecde8"
CHIP_FG    = "#2471a3"
INP_BG     = "#ffffff"
INP_BDR    = "#aecde8"
INP_FG     = "#1a3a5c"
PH_CLR     = "#9fb8d0"
USER_BUB   = "#2980b9"
USER_TXT   = "#ffffff"
BOT_BUB    = "#ffffff"
BOT_TXT    = "#1a3a5c"
BOT_BDR    = "#c8dff2"
BTN_SEND   = "#2980b9"
BTN_SEND_H = "#1f6695"
BTN_GPA    = "#27ae60"
BTN_GPA_H  = "#1e8449"
SYS_CLR    = "#9fb8d0"
TS_CLR     = "#aac4d8"
ORANGE     = "#ff8c1a"

# Inline status colors for GPA / attendance dialogs
STATUS_OK_BG  = "#d4f5e2"
STATUS_OK_FG  = "#1e8449"
STATUS_ERR_BG = "#fde2e2"
STATUS_ERR_FG = "#922b21"
STATUS_INFO_BG = "#e8f4fd"
STATUS_INFO_FG = "#1a5276"


# ─────────────────────────────────────────────────────────────
#  GPA CALCULATOR
# ─────────────────────────────────────────────────────────────
def open_gpa(user_id, on_result):
    win = tk.Toplevel()
    win.title("GPA Calculator")
    win.configure(bg=BG)
    win.geometry("500x680")
    win.resizable(False, False)
    win.grab_set()

    hdr = tk.Frame(win, bg=HDR_BG, height=50)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)
    tk.Label(hdr, text="🧮  GPA Calculator",
             font=("Segoe UI", 13, "bold"),
             bg=HDR_BG, fg=HDR_FG).pack(side="left", padx=16, pady=10)

    tk.Label(win, text="Select grade and credit hours for each subject",
             font=("Segoe UI", 9), bg=BG, fg=SYS_CLR).pack(pady=(12, 4))

    frame = tk.Frame(win, bg=BG)
    frame.pack(pady=4, padx=24, fill="x")
    for col, txt in enumerate(["Grade", "Credits", "Points"]):
        tk.Label(frame, text=txt, width=9,
                 font=("Segoe UI", 9, "bold"),
                 bg=CHIPS_BG, fg=BTN_SEND
                 ).grid(row=0, column=col, padx=3, pady=4)

    entries = []
    for i in range(1, 7):
        gv = tk.StringVar(value="A")
        cv = tk.StringVar(value="3")
        ttk.Combobox(frame, textvariable=gv,
                     values=list(GPA_SCALE.keys()),
                     width=7, state="readonly",
                     font=("Segoe UI", 9)
                     ).grid(row=i, column=0, padx=3, pady=3)
        tk.Entry(frame, textvariable=cv, width=9,
                 font=("Segoe UI", 9),
                 bg="#ffffff", fg=INP_FG,
                 insertbackground=BTN_SEND,
                 relief="flat", bd=1
                 ).grid(row=i, column=1, padx=3, pady=3)
        pts = tk.Label(frame, text="—", width=9,
                       font=("Segoe UI", 9),
                       bg="#ffffff", fg=BTN_SEND)
        pts.grid(row=i, column=2, padx=3, pady=3)
        entries.append((gv, cv, pts))

    sem_row = tk.Frame(win, bg=BG)
    sem_row.pack(pady=(10, 0), padx=24, fill="x")
    tk.Label(sem_row, text="Semester label:",
             font=("Segoe UI", 9), bg=BG, fg=SYS_CLR).pack(side="left")
    sem_var = tk.StringVar(value="Current")
    tk.Entry(sem_row, textvariable=sem_var, width=22,
             font=("Segoe UI", 9), relief="flat", bd=1
             ).pack(side="left", padx=8)

    res_var = tk.StringVar(value="")
    res_lbl = tk.Label(win, textvariable=res_var,
                       font=("Segoe UI", 12, "bold"),
                       bg=BG, fg=INP_FG,
                       wraplength=400, justify="center")
    res_lbl.pack(pady=10)

    # Inline status bar (replaces messagebox)
    status_lbl = tk.Label(win, text="", font=("Segoe UI", 9),
                          bg=BG, fg=SYS_CLR, anchor="center",
                          padx=10, pady=6, wraplength=400)
    status_lbl.pack(fill="x", padx=24)

    def set_status(msg, kind="info"):
        if kind == "ok":
            status_lbl.configure(text=f"✅  {msg}",
                                 bg=STATUS_OK_BG, fg=STATUS_OK_FG)
        elif kind == "error":
            status_lbl.configure(text=f"⚠️  {msg}",
                                 bg=STATUS_ERR_BG, fg=STATUS_ERR_FG)
        else:
            status_lbl.configure(text=msg, bg=BG, fg=SYS_CLR)

    last_gpa = [None]

    def calculate():
        total_pts = total_cr = 0.0
        for gv, cv, pts_lbl in entries:
            grade = gv.get().upper().strip()
            try:
                cr = float(cv.get())
            except ValueError:
                res_var.set("⚠️  Enter valid numbers for credits!")
                res_lbl.configure(fg="#c0392b")
                return
            if cr <= 0:
                continue
            pts = GPA_SCALE.get(grade, 0.0)
            total_pts += pts * cr
            total_cr  += cr
            pts_lbl.configure(text=f"{pts * cr:.1f}")

        if total_cr == 0:
            res_var.set("Please fill in at least one subject.")
            return

        gpa = total_pts / total_cr
        last_gpa[0] = gpa
        if gpa >= 3.7:   emoji, msg = "🏆", "Outstanding!"
        elif gpa >= 3.3: emoji, msg = "🎉", "Excellent!"
        elif gpa >= 3.0: emoji, msg = "👏", "Good job!"
        elif gpa >= 2.0: emoji, msg = "💪", "Average — keep pushing!"
        else:            emoji, msg = "📚", "Below average — focus up!"
        res_var.set(f"{emoji}  Your GPA: {gpa:.2f} / 4.00\n{msg}")
        res_lbl.configure(fg=BTN_GPA)

    def save_and_close():
        if last_gpa[0] is None:
            set_status("Calculate first before saving.", "error")
            return
        save_gpa(user_id, sem_var.get().strip() or "Unnamed", last_gpa[0])
        on_result(f"GPA: {last_gpa[0]:.2f} saved to your history! 📊")
        win.destroy()

    def just_close():
        if last_gpa[0] is not None:
            on_result(f"GPA Calculated: {last_gpa[0]:.2f} / 4.00")
        win.destroy()

    btn_row = tk.Frame(win, bg=BG)
    btn_row.pack(pady=10)
    tk.Button(btn_row, text="Calculate",
              font=("Segoe UI", 11, "bold"),
              bg=BTN_GPA, fg="white", relief="flat",
              padx=18, pady=8, cursor="hand2",
              command=calculate).pack(side="left", padx=4)
    tk.Button(btn_row, text="💾 Save to History",
              font=("Segoe UI", 11, "bold"),
              bg=BTN_SEND, fg="white", relief="flat",
              padx=18, pady=8, cursor="hand2",
              command=save_and_close).pack(side="left", padx=4)
    tk.Button(btn_row, text="Close",
              font=("Segoe UI", 11),
              bg="#95a5a6", fg="white", relief="flat",
              padx=18, pady=8, cursor="hand2",
              command=just_close).pack(side="left", padx=4)


# ─────────────────────────────────────────────────────────────
#  ATTENDANCE MARK
# ─────────────────────────────────────────────────────────────
def open_attendance(user_id, on_result):
    win = tk.Toplevel()
    win.title("Mark Attendance")
    win.configure(bg=BG)
    win.geometry("440x360")
    win.resizable(False, False)
    win.grab_set()

    tk.Label(win, text="📋  Mark Attendance",
             font=("Segoe UI", 14, "bold"),
             bg=BG, fg=HDR_BG).pack(pady=15)

    courses = get_user_courses(user_id)
    if not courses:
        tk.Label(win, text="No courses enrolled.",
                 bg=BG, fg="red").pack(pady=20)
        return

    tk.Label(win, text="Course:", font=("Segoe UI", 10),
             bg=BG, fg=INP_FG).pack(pady=(10, 4))
    course_var = tk.StringVar(value=f"{courses[0]['code']} - {courses[0]['name']}")
    ttk.Combobox(win, textvariable=course_var,
                 values=[f"{c['code']} - {c['name']}" for c in courses],
                 width=42, state="readonly",
                 font=("Segoe UI", 10)).pack()

    tk.Label(win, text="Status:", font=("Segoe UI", 10),
             bg=BG, fg=INP_FG).pack(pady=(15, 4))
    status_var = tk.StringVar(value="Present")
    for opt in ["Present", "Absent"]:
        tk.Radiobutton(win, text=opt, variable=status_var, value=opt,
                       font=("Segoe UI", 10), bg=BG, fg=INP_FG,
                       selectcolor=BG).pack()

    status_lbl = tk.Label(win, text="", font=("Segoe UI", 9),
                          bg=BG, fg=SYS_CLR, padx=10, pady=6)
    status_lbl.pack(fill="x", padx=24, pady=(10, 0))

    def submit():
        chosen = course_var.get().split(" - ")[0]
        mark_attendance(user_id, chosen, status_var.get())
        on_result(f"✅  Marked {status_var.get()} for {chosen}")
        status_lbl.configure(text=f"✅  Saved! {status_var.get()} for {chosen}",
                             bg=STATUS_OK_BG, fg=STATUS_OK_FG)
        win.after(900, win.destroy)

    tk.Button(win, text="Save",
              font=("Segoe UI", 11, "bold"),
              bg=BTN_SEND, fg="white", relief="flat",
              padx=20, pady=8, cursor="hand2",
              command=submit).pack(pady=15)


# ─────────────────────────────────────────────────────────────
#  MAIN CHAT WINDOW
# ─────────────────────────────────────────────────────────────
def run_chat(user_id, user_name, on_logout=None):
    root = tk.Tk()
    root.title(f"Mr.Chatbot — {user_name}")
    root.geometry("900x700")
    root.minsize(640, 480)
    root.configure(bg=BG)

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Vertical.TScrollbar",
                    background=CHIPS_BG, troughcolor=CHAT_BG,
                    arrowcolor=SYS_CLR, relief="flat", borderwidth=0)
    style.configure("TCombobox",
                    fieldbackground="#ffffff", background="#ffffff",
                    foreground=INP_FG, selectbackground=BTN_SEND)

    ml_model = [None]

    # ── Header ──────────────────────────────────────────────
    hdr = tk.Frame(root, bg=HDR_BG, height=70)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)

    left = tk.Frame(hdr, bg=HDR_BG)
    left.pack(side="left", padx=18, pady=10)
    tk.Label(left, text="🤖", font=("Segoe UI Emoji", 22),
             bg=HDR_BG).pack(side="left")
    tf = tk.Frame(left, bg=HDR_BG)
    tf.pack(side="left", padx=10)
    tk.Label(tf, text="Mr.Chatbot",
             font=("Segoe UI", 16, "bold"),
             bg=HDR_BG, fg=ORANGE).pack(anchor="w")
    tk.Label(tf, text="By Abdur Rehman & Ehsan",
             font=("Segoe UI", 8),
             bg=HDR_BG, fg=HDR_SUB).pack(anchor="w")

    right = tk.Frame(hdr, bg=HDR_BG)
    right.pack(side="right", padx=18)

    # Logout button
    def do_logout():
        root.destroy()
        if on_logout:
            on_logout()

    logout_btn = tk.Button(right, text="↩ Logout",
                           font=("Segoe UI", 9, "bold"),
                           bg="#e74c3c", fg="white", relief="flat",
                           padx=10, pady=4, cursor="hand2", bd=0,
                           command=do_logout)
    logout_btn.pack(side="right", padx=(10, 0))
    logout_btn.bind("<Enter>", lambda e: logout_btn.configure(bg="#c0392b"))
    logout_btn.bind("<Leave>", lambda e: logout_btn.configure(bg="#e74c3c"))

    user_lbl = tk.Label(right, text=f"👤  {user_name}",
                        font=("Segoe UI", 10),
                        bg=HDR_BG, fg=HDR_SUB)
    user_lbl.pack(side="right", padx=10)
    dot = tk.Label(right, text="●", font=("Segoe UI", 11),
                   bg=HDR_BG, fg="#f0a500")
    dot.pack(side="right")
    status_lbl = tk.Label(right, text="Loading...",
                          font=("Segoe UI", 9),
                          bg=HDR_BG, fg=HDR_SUB)
    status_lbl.pack(side="right", padx=5)

    # ── Banner ──────────────────────────────────────────────
    banner = tk.Frame(root, bg=BANNER_BG, height=38)
    banner.pack(fill="x")
    banner.pack_propagate(False)
    tk.Label(banner, text=f"Welcome, {user_name}! How can I help you today?",
             font=("Segoe UI", 12, "bold"),
             bg=BANNER_BG, fg=BANNER_FG).pack(expand=True)

    # ── Chat area ───────────────────────────────────────────
    chat_outer = tk.Frame(root, bg=CHAT_BG)
    chat_outer.pack(fill="both", expand=True)
    canvas = tk.Canvas(chat_outer, bg=CHAT_BG, highlightthickness=0)
    vsb = ttk.Scrollbar(chat_outer, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    msgs = tk.Frame(canvas, bg=CHAT_BG)
    canvas.create_window((0, 0), window=msgs, anchor="nw")
    msgs.bind("<Configure>",
              lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>",
                lambda e: canvas.itemconfig(canvas.find_all()[0],
                                            width=e.width))
    canvas.bind_all("<MouseWheel>",
                    lambda e: canvas.yview_scroll(
                        int(-1 * e.delta / 120), "units"))

    typing_lbl = tk.Label(msgs, text="",
                          font=("Segoe UI", 9, "italic"),
                          bg=CHAT_BG, fg=SYS_CLR, anchor="w")

    def scroll_bottom():
        root.after(60, lambda: canvas.yview_moveto(1.0))

    # ── Bubble renderer ─────────────────────────────────────
    def add_bubble(text, who="bot"):
        ts = datetime.datetime.now().strftime("%I:%M %p")
        bcolor = USER_BUB if who == "user" else BOT_BUB
        tcolor = USER_TXT if who == "user" else BOT_TXT
        avatar = "🧑" if who == "user" else "🤖"

        row = tk.Frame(msgs, bg=CHAT_BG)
        row.pack(fill="x", padx=16, pady=5,
                 anchor="e" if who == "user" else "w")
        wrap = tk.Frame(row, bg=CHAT_BG)
        wrap.pack(side="right" if who == "user" else "left")

        av = tk.Label(wrap, text=avatar,
                      font=("Segoe UI Emoji", 13), bg=CHAT_BG)
        if who == "user":
            av.pack(side="right", padx=(6, 0), anchor="n", pady=(4, 0))
        else:
            av.pack(side="left", padx=(0, 6), anchor="n", pady=(4, 0))

        inner = tk.Frame(wrap, bg=CHAT_BG)
        inner.pack(side="right" if who == "user" else "left")

        if who == "bot":
            bdr = tk.Frame(inner, bg=BOT_BDR, padx=1, pady=1)
            bdr.pack(anchor="w")
            tk.Label(bdr, text=text, font=("Segoe UI", 11),
                     bg=bcolor, fg=tcolor,
                     wraplength=520, justify="left",
                     padx=14, pady=10).pack()
        else:
            tk.Label(inner, text=text, font=("Segoe UI", 11),
                     bg=bcolor, fg=tcolor,
                     wraplength=520, justify="left",
                     padx=14, pady=10).pack(anchor="e")

        tk.Label(inner, text=ts, font=("Segoe UI", 7),
                 bg=CHAT_BG, fg=TS_CLR
                 ).pack(anchor="e" if who == "user" else "w", padx=4)

        save_chat(user_id, who, text)
        scroll_bottom()

    def add_system(text):
        tk.Label(msgs, text=text,
                 font=("Segoe UI", 8, "italic"),
                 bg=CHAT_BG, fg=SYS_CLR, pady=3).pack()
        scroll_bottom()

    def show_typing():
        typing_lbl.configure(text="  🤖  Mr.Chatbot is typing...")
        typing_lbl.pack(anchor="w", padx=24, pady=2)
        scroll_bottom()

    def hide_typing():
        typing_lbl.pack_forget()

    # ── Footer ──────────────────────────────────────────────
    footer = tk.Frame(root, bg=FOOTER_BG)
    footer.pack(fill="x", side="bottom")

    chip_row = tk.Frame(footer, bg=CHIPS_BG)
    chip_row.pack(fill="x")
    tk.Frame(footer, bg=CHIPS_BDR, height=1).pack(fill="x", before=chip_row)

    chip_inner = tk.Frame(chip_row, bg=CHIPS_BG)
    chip_inner.pack(padx=14, pady=8, anchor="w")
    tk.Label(chip_inner, text="Try:",
             font=("Segoe UI", 9, "bold"),
             bg=CHIPS_BG, fg=BTN_SEND).pack(side="left", padx=(0, 8))

    chips = [
        ("📅 Timetable",     "show my timetable"),
        ("📝 Assignments",   "pending assignments"),
        ("📖 Exams",         "final exam schedule"),
        ("📋 Attendance",    "show my attendance"),
        ("📊 GPA History",   "show my gpa history"),
        ("💰 Fees",          "fee structure"),
        ("🎓 Courses",       "show my courses"),
    ]

    def quick_send(msg):
        inp_var.set(msg)
        inp.configure(fg=INP_FG)
        do_send()

    for label, msg in chips:
        b = tk.Button(chip_inner, text=label,
                      font=("Segoe UI", 9),
                      bg=CHIP_BG, fg=CHIP_FG,
                      relief="flat", bd=0,
                      padx=10, pady=4, cursor="hand2",
                      highlightbackground=CHIP_BDR,
                      highlightthickness=1,
                      command=lambda m=msg: quick_send(m))
        b.pack(side="left", padx=3)
        b.bind("<Enter>", lambda e, btn=b:
               btn.configure(bg=CHIPS_BG, fg=BTN_SEND))
        b.bind("<Leave>", lambda e, btn=b:
               btn.configure(bg=CHIP_BG,  fg=CHIP_FG))

    tk.Frame(footer, bg=CHIPS_BDR, height=1).pack(fill="x")

    inp_row = tk.Frame(footer, bg=FOOTER_BG, pady=10)
    inp_row.pack(fill="x", padx=14)

    inp_border = tk.Frame(inp_row, bg=INP_BDR, padx=1, pady=1)
    inp_border.pack(side="left", fill="x", expand=True)
    inp_inside = tk.Frame(inp_border, bg=INP_BG)
    inp_inside.pack(fill="both")

    PH = "Type your question here..."
    inp_var = tk.StringVar()
    inp = tk.Entry(inp_inside, textvariable=inp_var,
                   font=("Segoe UI", 12),
                   bg=INP_BG, fg=INP_FG,
                   insertbackground=BTN_SEND, relief="flat")
    inp.pack(fill="both", ipady=11, ipadx=14)

    def set_ph(e=None):
        if not inp_var.get():
            inp.configure(fg=PH_CLR)
            inp_var.set(PH)

    def clear_ph(e=None):
        if inp_var.get() == PH:
            inp_var.set("")
            inp.configure(fg=INP_FG)

    inp.bind("<FocusIn>",  clear_ph)
    inp.bind("<FocusOut>", set_ph)
    inp.bind("<Return>",   lambda e: do_send())
    set_ph()

    tk.Frame(inp_row, bg=FOOTER_BG, width=6).pack(side="left")

    gpa_btn = tk.Button(inp_row, text="🧮 GPA",
                        font=("Segoe UI", 10, "bold"),
                        bg=BTN_GPA, fg="white",
                        relief="flat", padx=12, pady=11,
                        cursor="hand2",
                        command=lambda: open_gpa(
                            user_id, lambda t: add_bubble(t, "bot")))
    gpa_btn.pack(side="left", padx=(0, 4))
    gpa_btn.bind("<Enter>", lambda e: gpa_btn.configure(bg=BTN_GPA_H))
    gpa_btn.bind("<Leave>", lambda e: gpa_btn.configure(bg=BTN_GPA))

    send_btn = tk.Button(inp_row, text="Send  ➤",
                         font=("Segoe UI", 10, "bold"),
                         bg=BTN_SEND, fg="white",
                         relief="flat", padx=16, pady=11,
                         cursor="hand2",
                         command=lambda: do_send())
    send_btn.pack(side="left")
    send_btn.bind("<Enter>", lambda e: send_btn.configure(bg=BTN_SEND_H))
    send_btn.bind("<Leave>", lambda e: send_btn.configure(bg=BTN_SEND))

    # ── Send / respond ──────────────────────────────────────
    def do_send():
        text = inp_var.get().strip()
        if not text or text == PH:
            return
        inp_var.set("")
        inp.configure(fg=INP_FG)
        add_bubble(text, who="user")
        send_btn.configure(state="disabled", bg=BTN_SEND_H)
        threading.Thread(target=lambda: respond(text), daemon=True).start()

    def respond(user_text):
        root.after(0, show_typing)
        time.sleep(random.uniform(0.6, 1.1))

        # ── Build response ──────────────────────────────────
        response = None

        # STEP 1: Try keyword fallback FIRST (most reliable)
        response = keyword_fallback(user_text, user_id)

        # STEP 2: If keywords didn't match, try ML model
        if not response and ml_model[0]:
            intent, conf = predict(ml_model[0], user_text)
            if intent not in ("out_of_domain", "uncertain"):
                response = get_response(intent, user_text, user_id, user_name)

        # STEP 3: If ML also failed, try general chitchat
        if not response:
            response = general_chat(user_text)

        # STEP 4: Nothing worked — it's truly out of domain
        if not response:
            response = OUT_OF_DOMAIN

        if response == "GPA_OPEN":
            root.after(0, lambda: add_bubble(
                "Let's calculate your GPA! 🧮 Opening calculator...", "bot"))
            root.after(300, lambda: open_gpa(
                user_id, lambda t: add_bubble(t, "bot")))
        elif response == "ATTENDANCE_OPEN":
            root.after(0, lambda: add_bubble(
                "Opening attendance marker... 📋", "bot"))
            root.after(300, lambda: open_attendance(
                user_id, lambda t: add_bubble(t, "bot")))
        else:
            root.after(0, lambda r=response: add_bubble(r, "bot"))

        root.after(0, lambda: send_btn.configure(state="normal", bg=BTN_SEND))

    def load_model():
        ml_model[0] = train_model()
        root.after(0, on_ready)

    def on_ready():
        dot.configure(fg="#4cd97b")
        status_lbl.configure(text="Online ✓")
        add_system("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        h = datetime.datetime.now().hour
        greet = ("Good morning" if 5 <= h < 12
                 else "Good afternoon" if 12 <= h < 17
                 else "Good evening" if 17 <= h < 21
                 else "Good night")
        add_bubble(
            f"{greet}, {user_name}! 👋\n\n"
            "I'm Mr.Chatbot, your university assistant. "
            "Try one of the chips below or just ask me anything!",
            who="bot")

    add_system("Welcome to Mr.Chatbot")
    threading.Thread(target=load_model, daemon=True).start()

    root.mainloop()
