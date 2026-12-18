"""
admin_dashboard.py
------------------
Admin-only window. Shows:
- Top stats bar (total users, chats, attendance, GPA records)
- Left panel: list of registered users (click to select)
- Right panel: that user's activity (chats, attendance, GPA history)
- Delete user button
- Refresh button

Only opened when role == 'admin' after login.
"""

import tkinter as tk
from tkinter import ttk
from database import (admin_list_users, admin_stats, admin_delete_user,
                      get_chat_history, get_attendance_summary,
                      get_gpa_history)

# Aliases so we don't have to rename everywhere
get_all_users    = admin_list_users
get_global_stats = admin_stats
delete_user      = admin_delete_user

BG          = "#f7f9fc"
HDR_BG      = "#1a3a5c"
HDR_FG      = "#ffffff"
ORANGE      = "#ff8c1a"
CARD_BG     = "#ffffff"
BORDER      = "#c8dff2"
TEXT_DARK   = "#1a3a5c"
TEXT_MUTED  = "#6c8aa8"
ACCENT      = "#2980b9"
DANGER      = "#c0392b"
DANGER_H    = "#922b21"
STAT_BG     = "#e8f4fd"

STATUS_OK_BG  = "#d4f5e2"
STATUS_OK_FG  = "#1e8449"
STATUS_ERR_BG = "#fde2e2"
STATUS_ERR_FG = "#922b21"

def show_admin_dashboard(admin_name, on_logout=None):
    root = tk.Tk()
    root.title(f"Mr.Chatbot - Admin Dashboard ({admin_name})")
    root.geometry("1100x720")
    root.minsize(900, 600)
    root.configure(bg=BG)

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview",
                    background=CARD_BG, foreground=TEXT_DARK,
                    rowheight=28, fieldbackground=CARD_BG,
                    font=("Segoe UI", 10))
    style.configure("Treeview.Heading",
                    background=STAT_BG, foreground=TEXT_DARK,
                    font=("Segoe UI", 10, "bold"))
    style.map("Treeview", background=[("selected", ORANGE)])

    selected_user = [None]

    # Header
    hdr = tk.Frame(root, bg=HDR_BG, height=70)
    hdr.pack(fill="x")
    hdr.pack_propagate(False)

    left = tk.Frame(hdr, bg=HDR_BG)
    left.pack(side="left", padx=20, pady=10)
    tk.Label(left, text="🛡️", font=("Segoe UI Emoji", 24),
             bg=HDR_BG).pack(side="left")
    tf = tk.Frame(left, bg=HDR_BG)
    tf.pack(side="left", padx=10)
    tk.Label(tf, text="Admin Dashboard",
             font=("Segoe UI", 16, "bold"),
             bg=HDR_BG, fg=ORANGE).pack(anchor="w")
    tk.Label(tf, text=f"Signed in as: {admin_name}",
             font=("Segoe UI", 9),
             bg=HDR_BG, fg="#a8c4e0").pack(anchor="w")

    # Stats strip
    stats_row = tk.Frame(root, bg=BG)
    stats_row.pack(fill="x", padx=20, pady=15)

    stat_labels = {}
    for key, label in [("users", "👥 Users"),
                       ("messages", "💬 Total Chats"),
                       ("attendance", "📋 Attendance Records"),
                       ("gpa_records", "📊 GPA Records")]:
        card = tk.Frame(stats_row, bg=STAT_BG,
                        highlightbackground=BORDER,
                        highlightthickness=1)
        card.pack(side="left", expand=True, fill="both", padx=5)
        tk.Label(card, text=label, font=("Segoe UI", 9),
                 bg=STAT_BG, fg=TEXT_MUTED).pack(pady=(10, 0))
        lbl = tk.Label(card, text="—", font=("Segoe UI", 22, "bold"),
                       bg=STAT_BG, fg=ACCENT)
        lbl.pack(pady=(2, 10))
        stat_labels[key] = lbl

    # Body split
    body = tk.Frame(root, bg=BG)
    body.pack(fill="both", expand=True, padx=20, pady=(0, 15))

    left_panel = tk.Frame(body, bg=CARD_BG,
                          highlightbackground=BORDER,
                          highlightthickness=1)
    left_panel.pack(side="left", fill="both", expand=False, padx=(0, 10))
    left_panel.configure(width=480)
    left_panel.pack_propagate(False)

    tk.Label(left_panel, text="Registered Users",
             font=("Segoe UI", 11, "bold"),
             bg=CARD_BG, fg=TEXT_DARK).pack(anchor="w", padx=12, pady=10)

    tree_frame = tk.Frame(left_panel, bg=CARD_BG)
    tree_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    cols = ("username", "name", "chats", "joined")
    tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=18)
    tree.heading("username", text="Username")
    tree.heading("name",     text="Full Name")
    tree.heading("chats",    text="Chats")
    tree.heading("joined",   text="Joined")
    tree.column("username", width=110)
    tree.column("name",     width=160)
    tree.column("chats",    width=60, anchor="center")
    tree.column("joined",   width=110)

    tsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tsb.set)
    tree.pack(side="left", fill="both", expand=True)
    tsb.pack(side="right", fill="y")

    right_panel = tk.Frame(body, bg=CARD_BG,
                           highlightbackground=BORDER,
                           highlightthickness=1)
    right_panel.pack(side="left", fill="both", expand=True)

    detail_hdr = tk.Frame(right_panel, bg=STAT_BG, height=44)
    detail_hdr.pack(fill="x")
    detail_hdr.pack_propagate(False)
    detail_title = tk.Label(detail_hdr,
                            text="Select a user to view their activity",
                            font=("Segoe UI", 11, "bold"),
                            bg=STAT_BG, fg=TEXT_DARK)
    detail_title.pack(side="left", padx=14, pady=10)

    nb = ttk.Notebook(right_panel)
    nb.pack(fill="both", expand=True, padx=10, pady=10)

    def make_text_tab(name):
        frame = tk.Frame(nb, bg=CARD_BG)
        nb.add(frame, text=name)
        txt = tk.Text(frame, bg=CARD_BG, fg=TEXT_DARK,
                      font=("Consolas", 10),
                      relief="flat", wrap="word",
                      padx=10, pady=10)
        sb = ttk.Scrollbar(frame, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)
        return txt

    chat_box = make_text_tab("💬  Chat History")
    att_box  = make_text_tab("📋  Attendance")
    gpa_box  = make_text_tab("📊  GPA Records")

    action_row = tk.Frame(right_panel, bg=CARD_BG)
    action_row.pack(fill="x", padx=10, pady=(0, 10))

    status_bar = tk.Label(action_row, text="", font=("Segoe UI", 9),
                          bg=CARD_BG, fg=TEXT_MUTED, anchor="w",
                          padx=10, pady=6)
    status_bar.pack(side="left", fill="x", expand=True)

    def set_status(msg, kind="info"):
        if kind == "ok":
            status_bar.configure(text=f"✅  {msg}",
                                 bg=STATUS_OK_BG, fg=STATUS_OK_FG)
        elif kind == "error":
            status_bar.configure(text=f"⚠️  {msg}",
                                 bg=STATUS_ERR_BG, fg=STATUS_ERR_FG)
        else:
            status_bar.configure(text=msg, bg=CARD_BG, fg=TEXT_MUTED)

    del_btn = tk.Button(action_row, text="🗑  Delete User",
                        font=("Segoe UI", 10, "bold"),
                        bg=DANGER, fg="white", relief="flat",
                        padx=14, pady=6, cursor="hand2", bd=0,
                        state="disabled")
    del_btn.pack(side="right", padx=4)

    def refresh_user_list():
        for row in tree.get_children():
            tree.delete(row)
        users = get_all_users()
        for u in users:
            tree.insert("", "end", iid=str(u["user_id"]),
                        values=(u["username"],
                                u["full_name"] or "—",
                                u["chat_count"],
                                u["created_at"][:10] if u["created_at"] else "—"))
        stats = get_global_stats()
        for key, lbl in stat_labels.items():
            lbl.configure(text=str(stats.get(key, 0)))
        set_status(f"Loaded {len(users)} users.")

    def load_user_details(uid):
        users = get_all_users()
        u = next((x for x in users if x["user_id"] == uid), None)
        if not u:
            return
        detail_title.configure(
            text=f"{u['full_name'] or u['username']}  ({u['username']})"
        )

        chat_box.configure(state="normal")
        chat_box.delete("1.0", "end")
        chats = get_chat_history(uid, limit=200)
        if not chats:
            chat_box.insert("end", "(No chat history yet.)\n")
        else:
            for c in chats:
                ts = c["timestamp"][:16] if c["timestamp"] else ""
                who = "🧑 User" if c["sender"] == "user" else "🤖 Bot"
                chat_box.insert("end", f"[{ts}]  {who}\n")
                chat_box.insert("end", f"    {c['message']}\n\n")
        chat_box.configure(state="disabled")

        att_box.configure(state="normal")
        att_box.delete("1.0", "end")
        summary = get_attendance_summary(uid)
        if not summary or all(s["total"] == 0 for s in summary):
            att_box.insert("end", "(No attendance records yet.)\n")
        else:
            att_box.insert("end", f"{'Course':10s}  {'Present/Total':18s}  Percent\n")
            att_box.insert("end", "─" * 50 + "\n")
            for s in summary:
                if s["total"] > 0:
                    att_box.insert("end",
                        f"{s['code']:10s}  "
                        f"{s['present']}/{s['total']:<12d}  "
                        f"{s['percent']:.0f}%\n")
        att_box.configure(state="disabled")

        gpa_box.configure(state="normal")
        gpa_box.delete("1.0", "end")
        gpa = get_gpa_history(uid)
        if not gpa:
            gpa_box.insert("end", "(No GPA records yet.)\n")
        else:
            gpa_box.insert("end", f"{'Semester':20s}  GPA      Recorded\n")
            gpa_box.insert("end", "─" * 50 + "\n")
            for g in gpa:
                ts = g["recorded_at"][:10] if g["recorded_at"] else "—"
                gpa_box.insert("end",
                    f"{g['semester']:20s}  {g['gpa']:.2f}     {ts}\n")
            avg = sum(g["gpa"] for g in gpa) / len(gpa)
            gpa_box.insert("end", "─" * 50 + "\n")
            gpa_box.insert("end", f"{'Average CGPA':20s}  {avg:.2f}\n")
        gpa_box.configure(state="disabled")

    def on_select(event):
        sel = tree.selection()
        if not sel:
            return
        uid = int(sel[0])
        selected_user[0] = uid
        del_btn.configure(state="normal", bg=DANGER)
        load_user_details(uid)
        set_status(f"Viewing user #{uid}")

    tree.bind("<<TreeviewSelect>>", on_select)

    pending_delete = [False]

    def on_delete():
        uid = selected_user[0]
        if not uid:
            return
        if not pending_delete[0]:
            pending_delete[0] = True
            set_status("Click Delete again to confirm permanent removal.",
                       "error")
            del_btn.configure(text="🗑  Confirm Delete")
            root.after(4000, reset_delete)
            return
        delete_user(uid)
        reset_delete()
        selected_user[0] = None
        del_btn.configure(state="disabled", bg=DANGER)
        detail_title.configure(text="Select a user to view their activity")
        for box in (chat_box, att_box, gpa_box):
            box.configure(state="normal")
            box.delete("1.0", "end")
            box.configure(state="disabled")
        refresh_user_list()
        set_status(f"User #{uid} deleted permanently.", "ok")

    def reset_delete():
        pending_delete[0] = False
        del_btn.configure(text="🗑  Delete User")

    del_btn.configure(command=on_delete)

    right_btns = tk.Frame(hdr, bg=HDR_BG)
    right_btns.pack(side="right", padx=20)

    refresh_btn = tk.Button(right_btns, text="🔄  Refresh",
                            font=("Segoe UI", 10, "bold"),
                            bg=ACCENT, fg="white", relief="flat",
                            padx=12, pady=6, cursor="hand2", bd=0,
                            command=refresh_user_list)
    refresh_btn.pack(side="left", padx=4)

    def logout():
        root.destroy()
        if on_logout:
            on_logout()

    logout_btn = tk.Button(right_btns, text="↩  Logout",
                           font=("Segoe UI", 10),
                           bg="#34495e", fg="white", relief="flat",
                           padx=12, pady=6, cursor="hand2", bd=0,
                           command=logout)
    logout_btn.pack(side="left", padx=4)

    refresh_user_list()
    root.mainloop()
