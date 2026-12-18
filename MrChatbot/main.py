"""
main.py
-------
Entry point for Mr.Chatbot.

Flow:
  1. Initialize database (creates tables + default admin)
  2. Seed default Bahria data
  3. Animated welcome screen
  4. Login / Register
  5a. If admin  → open Admin Dashboard
  5b. If user   → open Chat Window
  Logout from either → back to step 4
"""

from database       import init_db, ensure_admin
from seed_data      import seed
from welcome_screen import show_welcome
from auth_screen    import show_auth
from gui            import run_chat
from admin_dashboard import show_admin_dashboard


def main():
    init_db()
    ensure_admin()
    seed()

    def open_auth():
        def after_auth(user_id, name, role):
            if role == "admin":
                show_admin_dashboard(name, on_logout=open_auth)
            else:
                run_chat(user_id, name, on_logout=open_auth)
        show_auth(after_auth)

    def after_welcome():
        open_auth()

    show_welcome(after_welcome)


if __name__ == "__main__":
    main()