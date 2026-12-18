"""
welcome_screen.py
-----------------
Splash screen shown first. Features:
- Time-based greeting (Good Morning / Afternoon / Evening / Night)
- Typing animation (letters appear one by one)
- "Mr.Chatbot" name in ORANGE
- Subtitle credits Abdur Rehman & Ehsan
"""

import tkinter as tk
from datetime import datetime

BG          = "#0f1a2e"
WELCOME_FG  = "#ffffff"
ORANGE      = "#ff8c1a"
SUB_FG      = "#a8c4e0"


def get_greeting():
    h = datetime.now().hour
    if 5 <= h < 12:  return "Good Morning"
    if 12 <= h < 17: return "Good Afternoon"
    if 17 <= h < 21: return "Good Evening"
    return "Good Night"


def show_welcome(on_done):
    win = tk.Tk()
    win.title("Mr.Chatbot")
    win.geometry("860x660")
    win.configure(bg=BG)
    win.resizable(False, False)

    win.update_idletasks()
    w, h = 860, 660
    x = (win.winfo_screenwidth()  - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")

    frame = tk.Frame(win, bg=BG)
    frame.place(relx=0.5, rely=0.5, anchor="center")

    greeting_lbl = tk.Label(frame, text="",
                            font=("Segoe UI", 28, "bold"),
                            bg=BG, fg=WELCOME_FG)
    greeting_lbl.pack(pady=(0, 10))

    welcome_lbl = tk.Label(frame, text="",
                           font=("Segoe UI", 22),
                           bg=BG, fg=SUB_FG)
    welcome_lbl.pack(pady=(0, 20))

    name_lbl = tk.Label(frame, text="",
                        font=("Segoe UI", 44, "bold"),
                        bg=BG, fg=ORANGE)
    name_lbl.pack()

    sub_lbl = tk.Label(frame, text="",
                       font=("Segoe UI", 11, "italic"),
                       bg=BG, fg=SUB_FG)
    sub_lbl.pack(pady=(25, 0))

    credit_lbl = tk.Label(frame, text="",
                          font=("Segoe UI", 10),
                          bg=BG, fg=ORANGE)
    credit_lbl.pack(pady=(8, 0))

    greeting_text = get_greeting() + "!"
    welcome_text  = "Welcome to"
    name_text     = "Mr.Chatbot"
    sub_text      = "Your Bahria University Assistant"
    credit_text   = "Built by Abdur Rehman  &  Ehsan"

    def type_text(label, text, delay, after_done):
        def step(i=0):
            label.config(text=text[:i])
            if i < len(text):
                win.after(delay, step, i + 1)
            else:
                win.after(300, after_done)
        step()

    def stage1(): type_text(greeting_lbl, greeting_text, 60, stage2)
    def stage2(): type_text(welcome_lbl,  welcome_text,  50, stage3)
    def stage3(): type_text(name_lbl,     name_text,     80, stage4)
    def stage4(): type_text(sub_lbl,      sub_text,      25, stage5)
    def stage5(): type_text(credit_lbl,   credit_text,   30, finish)

    def finish():
        win.after(800, close_and_continue)

    def close_and_continue():
        win.destroy()
        on_done()

    win.after(400, stage1)
    win.mainloop()
