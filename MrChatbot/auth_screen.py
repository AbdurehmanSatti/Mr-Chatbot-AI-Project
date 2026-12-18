"""
auth_screen.py
--------------
Two-tab interface:
  - Login
  - Register

All feedback shown INLINE below the button (no popup dialogs).
On success -> calls on_success(user_id, full_name, role).
"""

import tkinter as tk
from database import register_user, login_user

BG         = "#0f1a2e"
CARD_BG    = "#1a2942"
ORANGE     = "#ff8c1a"
WHITE      = "#ffffff"
MUTED      = "#a8c4e0"
INPUT_BG   = "#243657"
INPUT_FG   = "#ffffff"
INPUT_BDR  = "#324a73"
BTN_BG     = "#ff8c1a"
BTN_HOVER  = "#e67a0a"

ERR_BG     = "#3d1f1f"
ERR_FG     = "#ff6b6b"
OK_BG      = "#1f3d2f"
OK_FG      = "#5dd39e"
INFO_BG    = "#1f2f3d"
INFO_FG    = "#5dadff"


def show_auth(on_success):
    """Show register/login screen. Calls on_success(user_id, name, role)."""
    win = tk.Tk()
    win.title("Mr.Chatbot - Sign In")
    win.geometry("520x680")
    win.configure(bg=BG)
    win.resizable(False, False)

    win.update_idletasks()
    w, h = 520, 680
    x = (win.winfo_screenwidth()  - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")

    tk.Label(win, text="Mr.Chatbot", font=("Segoe UI", 32, "bold"),
             bg=BG, fg=ORANGE).pack(pady=(30, 5))
    tk.Label(win, text="By Abdur Rehman & Ehsan",
             font=("Segoe UI", 10, "italic"),
             bg=BG, fg=MUTED).pack(pady=(0, 25))

    card = tk.Frame(win, bg=CARD_BG)
    card.pack(padx=40, pady=10, fill="both", expand=True)

    tab_row = tk.Frame(card, bg=CARD_BG)
    tab_row.pack(fill="x", pady=(20, 10), padx=20)

    login_tab_btn = tk.Button(tab_row, text="Login",
                              font=("Segoe UI", 11, "bold"),
                              bg=ORANGE, fg=WHITE, relief="flat",
                              padx=20, pady=8, cursor="hand2", bd=0)
    login_tab_btn.pack(side="left", expand=True, fill="x", padx=(0, 4))

    reg_tab_btn = tk.Button(tab_row, text="Register",
                            font=("Segoe UI", 11, "bold"),
                            bg=INPUT_BG, fg=MUTED, relief="flat",
                            padx=20, pady=8, cursor="hand2", bd=0)
    reg_tab_btn.pack(side="left", expand=True, fill="x", padx=(4, 0))

    form = tk.Frame(card, bg=CARD_BG)
    form.pack(fill="both", expand=True, padx=20, pady=20)

    def make_input(parent, label):
        tk.Label(parent, text=label, font=("Segoe UI", 9),
                 bg=CARD_BG, fg=MUTED).pack(anchor="w", pady=(8, 4))
        var = tk.StringVar()
        ent = tk.Entry(parent, textvariable=var, font=("Segoe UI", 12),
                       bg=INPUT_BG, fg=INPUT_FG,
                       insertbackground=ORANGE, relief="flat",
                       bd=0, highlightthickness=1,
                       highlightbackground=INPUT_BDR,
                       highlightcolor=ORANGE)
        ent.pack(fill="x", ipady=8, ipadx=10)
        return var, ent

    def clear_form():
        for w in form.winfo_children():
            w.destroy()

    def make_status_bar(parent):
        bar = tk.Label(parent, text="", font=("Segoe UI", 10),
                       bg=CARD_BG, fg=MUTED,
                       padx=12, pady=8, anchor="w",
                       wraplength=380, justify="left")
        bar.pack(fill="x", pady=(8, 0))
        return bar

    def set_status(bar, msg, kind="info"):
        if kind == "error":
            bar.configure(text=f"⚠️  {msg}", bg=ERR_BG, fg=ERR_FG)
        elif kind == "ok":
            bar.configure(text=f"✅  {msg}", bg=OK_BG, fg=OK_FG)
        else:
            bar.configure(text=f"ℹ️  {msg}", bg=INFO_BG, fg=INFO_FG)

    def show_login():
        clear_form()
        login_tab_btn.configure(bg=ORANGE, fg=WHITE)
        reg_tab_btn.configure(bg=INPUT_BG, fg=MUTED)

        tk.Label(form, text="Welcome back! 👋",
                 font=("Segoe UI", 14, "bold"),
                 bg=CARD_BG, fg=WHITE).pack(anchor="w")
        tk.Label(form, text="Login to continue",
                 font=("Segoe UI", 9), bg=CARD_BG, fg=MUTED
                 ).pack(anchor="w", pady=(0, 10))

        user_var, _      = make_input(form, "Username")
        pwd_var, pwd_ent = make_input(form, "Password")
        pwd_ent.configure(show="•")

        btn = tk.Button(form, text="Sign In",
                        font=("Segoe UI", 11, "bold"),
                        bg=BTN_BG, fg=WHITE, relief="flat",
                        padx=20, pady=10, cursor="hand2", bd=0)
        btn.pack(fill="x", pady=(18, 0))
        btn.bind("<Enter>", lambda e: btn.configure(bg=BTN_HOVER))
        btn.bind("<Leave>", lambda e: btn.configure(bg=BTN_BG))

        status = make_status_bar(form)

        tk.Label(form,
                 text="Admin?  Username: admin   Password: admin@123",
                 font=("Segoe UI", 8, "italic"),
                 bg=CARD_BG, fg=MUTED).pack(pady=(10, 0))

        def do_login():
            uid, name, role = login_user(user_var.get(), pwd_var.get())
            if uid:
                set_status(status,
                           f"Login successful! Opening "
                           f"{'admin dashboard' if role == 'admin' else 'chat'}...",
                           "ok")
                win.after(800, lambda: (win.destroy(),
                                        on_success(uid, name or user_var.get(), role)))
            else:
                set_status(status,
                           "Invalid username or password. "
                           "Not registered? Click Register tab.",
                           "error")

        btn.configure(command=do_login)
        pwd_ent.bind("<Return>", lambda e: do_login())

    def show_register():
        clear_form()
        reg_tab_btn.configure(bg=ORANGE, fg=WHITE)
        login_tab_btn.configure(bg=INPUT_BG, fg=MUTED)

        tk.Label(form, text="Create account ✨",
                 font=("Segoe UI", 14, "bold"),
                 bg=CARD_BG, fg=WHITE).pack(anchor="w")
        tk.Label(form, text="Fill in the details to register",
                 font=("Segoe UI", 9), bg=CARD_BG, fg=MUTED
                 ).pack(anchor="w", pady=(0, 6))

        name_var, _      = make_input(form, "Full Name")
        user_var, _      = make_input(form, "Username")
        pwd_var, pwd_ent = make_input(form, "Password (min 4 chars)")
        pwd_ent.configure(show="•")

        btn = tk.Button(form, text="Create Account",
                        font=("Segoe UI", 11, "bold"),
                        bg=BTN_BG, fg=WHITE, relief="flat",
                        padx=20, pady=10, cursor="hand2", bd=0)
        btn.pack(fill="x", pady=(12, 0))
        btn.bind("<Enter>", lambda e: btn.configure(bg=BTN_HOVER))
        btn.bind("<Leave>", lambda e: btn.configure(bg=BTN_BG))

        status = make_status_bar(form)

        def do_register():
            ok, msg = register_user(user_var.get(), pwd_var.get(), name_var.get())
            if ok:
                set_status(status,
                           "Registered! Switching to login...", "ok")
                win.after(1000, show_login)
            else:
                set_status(status, msg, "error")

        btn.configure(command=do_register)
        pwd_ent.bind("<Return>", lambda e: do_register())

    login_tab_btn.configure(command=show_login)
    reg_tab_btn.configure(command=show_register)
    show_login()

    win.mainloop()