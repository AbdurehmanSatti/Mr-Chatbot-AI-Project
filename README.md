# Mr.Chatbot: An Intelligent University Assistant

A domain-specific chatbot for Bahria University students. It answers questions about timetable, assignments, exams, attendance, courses and GPA, plus fees, library and admission information. It runs as a desktop app with a **Tkinter** GUI and an **SQLite** database.

Course project for **Artificial Intelligence (CS-301)**, BS-IT 6A, Bahria University Islamabad.

The full write-up is in [AI_Project_Report.pdf](AI_Project_Report.pdf).

## How it works

```
Welcome screen -> Login / Register -> Admin dashboard (role = admin)
                                   -> Chat window     (role = user)

Chat -> Preprocess -> Ensemble classifier -> Response router <-> SQLite
```

1. **Preprocessing:** lowercase, remove non-letters, spell correction against a domain vocabulary (`difflib`), and stop-word filtering. Question words such as *when* and *where* are kept because they carry intent.
2. **Features:** TF-IDF with unigrams and bigrams.
3. **Classifiers:** Multinomial Naive Bayes and k-Nearest Neighbours (k = 3, cosine similarity), trained on a custom dataset of **200 labelled samples across 14 intents**.
4. **Ensemble with three-gate rejection:** the more confident model wins, but the query is rejected as out-of-domain if confidence is below 40%, if the models disagree below 55% confidence, or if the gap between the top two classes is under 0.08. This stops the bot from giving confident wrong answers.
5. **Personalised answers:** once the intent is known, the reply is built from a database query filtered by the logged-in user.

## Features

**Students**
- Enrolled courses with teachers, weekly timetable and exam schedule
- Assignment tracker (all or pending)
- Attendance tracker with a 75% shortage warning
- GPA calculator, saved GPA history and CGPA
- Fee structure, library information and admission details
- Chat history saved per user, and tolerance for common misspellings

**Administrators**
- Dashboard with total users, chats, attendance records and GPA records
- Per-user activity viewer (chat history, attendance, GPA)
- Delete a user and their data (two-click confirmation)

Passwords are stored as SHA-256 hashes, and the database has nine normalised tables with foreign keys.

## Results

| Model | Accuracy on 40 held-out samples |
|---|---:|
| Multinomial Naive Bayes | 70.0% |
| k-Nearest Neighbours (k = 3) | 45.0% |

The ensemble classified 12 of 13 realistic student queries correctly (92.3%) and rejected the out-of-domain queries it was tested with ("Make me a CV", "What's the weather", "Tell me about football" and "Write me an essay"). Both test sets are small, so treat these numbers as a demonstration, not a benchmark. The report discusses the limitations: a small dataset, no multi-turn memory, static seeded data, and English only.

## Project structure

```
AI_Project_Report.pdf     Project report
requirements.txt          Python packages
MrChatbot/
  main.py                 Entry point
  gui.py                  Chat window
  welcome_screen.py       Animated welcome screen
  auth_screen.py          Login and register
  admin_dashboard.py      Admin window
  model.py                Ensemble classifier and three-gate rejection
  preprocess.py           Text cleaning and spell correction
  responses.py            Reply generation from the database
  database.py             SQLite schema, queries, authentication
  seed_data.py            Default university data
```

## How to run

1. Install Python 3.13 (earlier 3.x versions should also work). Tkinter comes with the standard Python installer.
2. Install the packages:

```bash
pip install -r requirements.txt
```

3. Start the app:

```bash
cd MrChatbot
python main.py
```

The database `university.db` is **created automatically on the first run** and filled with sample course data, so there is nothing to set up. It is not included in this repository because it stores registered users and chat logs.

On the first run, NLTK downloads its stop-word list, so an internet connection is needed once. If the download fails, the app falls back to a built-in word list.

**Default admin account** (created on the first run, for demo use only):

| Username | Password |
|---|---|
| `admin` | `admin@123` |

Register a new account from the login screen to try the student side.

## Tech

Python, Tkinter, SQLite, scikit-learn, NLTK, difflib.

## Team

- Raja Abdurrehman Momin Satti
- Muhammad Ehsan

Course: Artificial Intelligence (CS-301), BS-IT 6A, Bahria University, Islamabad.
