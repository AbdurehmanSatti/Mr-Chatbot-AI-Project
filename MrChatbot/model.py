"""
model.py
--------
Intent classifier using an ensemble of:
  1. Multinomial Naive Bayes
  2. K-Nearest Neighbors
Whichever has higher confidence wins.
Includes smart rejection of out-of-domain queries.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from preprocess import clean

TRAINING_DATA = [
    # greeting
    ("hello", "greeting"), ("hi", "greeting"), ("hey", "greeting"),
    ("hey there", "greeting"), ("hi chatbot", "greeting"),
    ("good morning", "greeting"), ("good afternoon", "greeting"),
    ("good evening", "greeting"), ("how are you", "greeting"),
    ("how are you doing", "greeting"), ("whats up", "greeting"),
    ("greetings", "greeting"), ("can you help me", "greeting"),
    ("i need help", "greeting"), ("are you there", "greeting"),
    ("hello bot", "greeting"), ("hi mr chatbot", "greeting"),
    ("hey mister chatbot", "greeting"),

    # goodbye
    ("bye", "goodbye"), ("goodbye", "goodbye"), ("see you later", "goodbye"),
    ("take care", "goodbye"), ("exit", "goodbye"), ("quit", "goodbye"),
    ("im done", "goodbye"), ("see ya", "goodbye"),
    ("have a good day", "goodbye"), ("thanks bye", "goodbye"),
    ("ok bye", "goodbye"), ("signing off", "goodbye"),
    ("talk to you later", "goodbye"), ("good night", "goodbye"),
    ("logging out", "goodbye"),

    # thanks
    ("thank you", "thanks"), ("thanks", "thanks"),
    ("thanks a lot", "thanks"), ("that was helpful", "thanks"),
    ("appreciate it", "thanks"), ("you are helpful", "thanks"),
    ("great help", "thanks"), ("perfect", "thanks"),
    ("got it thanks", "thanks"), ("awesome", "thanks"),
    ("thank you so much", "thanks"), ("thanks for your help", "thanks"),

    # gpa
    ("calculate my gpa", "gpa"), ("what is my gpa", "gpa"),
    ("gpa calculator", "gpa"), ("how to find gpa", "gpa"),
    ("grade point average", "gpa"), ("cgpa calculator", "gpa"),
    ("help with gpa", "gpa"), ("compute my grades", "gpa"),
    ("my semester grade", "gpa"), ("how is gpa calculated", "gpa"),
    ("grading system", "gpa"), ("i want to know my gpa", "gpa"),
    ("gpa formula", "gpa"), ("calculate semester result", "gpa"),
    ("open gpa calculator", "gpa"), ("find my grade point", "gpa"),

    # gpa history
    ("show my gpa history", "gpa_history"),
    ("previous gpa", "gpa_history"),
    ("past gpa", "gpa_history"),
    ("gpa trend", "gpa_history"),
    ("my gpa over time", "gpa_history"),
    ("cgpa progress", "gpa_history"),
    ("semester wise gpa", "gpa_history"),
    ("what was my last gpa", "gpa_history"),
    ("my gpa records", "gpa_history"),
    ("show gpa history", "gpa_history"),
    ("all my gpas", "gpa_history"),
    ("gpa of previous semesters", "gpa_history"),
    ("how has my gpa changed", "gpa_history"),
    ("gpa each semester", "gpa_history"),
    ("gpa last semester", "gpa_history"),
    ("my cgpa history", "gpa_history"),

    # attendance
    ("my attendance", "attendance"), ("show attendance", "attendance"),
    ("attendance percentage", "attendance"),
    ("how many classes attended", "attendance"),
    ("attendance summary", "attendance"),
    ("am i short of attendance", "attendance"),
    ("attendance status", "attendance"),
    ("show my attendance", "attendance"),
    ("attendance report", "attendance"),
    ("how is my attendance", "attendance"),
    ("total attendance", "attendance"),
    ("attendance record", "attendance"),
    ("classes i missed", "attendance"),
    ("how many absents", "attendance"),
    ("am i below 75 percent", "attendance"),
    ("check my attendance", "attendance"),
    ("present absent record", "attendance"),
    ("my attendance percentage", "attendance"),
    ("mark me present", "attendance_mark"),
    ("mark me absent", "attendance_mark"),
    ("mark attendance", "attendance_mark"),
    ("log attendance", "attendance_mark"),
    ("mark todays attendance", "attendance_mark"),
    ("log me as present", "attendance_mark"),
    ("record my attendance", "attendance_mark"),

    # timetable
    ("what is my timetable", "timetable"), ("show my schedule", "timetable"),
    ("class schedule", "timetable"), ("when is my class", "timetable"),
    ("lecture timing", "timetable"), ("monday schedule", "timetable"),
    ("tuesday timetable", "timetable"), ("wednesday classes", "timetable"),
    ("thursday lecture", "timetable"), ("friday schedule", "timetable"),
    ("todays classes", "timetable"), ("weekly routine", "timetable"),
    ("class time today", "timetable"), ("show me timetable", "timetable"),
    ("what room is my class", "timetable"), ("time table", "timetable"),
    ("daily schedule", "timetable"), ("what time is ai class", "timetable"),
    ("when is big data class", "timetable"), ("when is coal class", "timetable"),
    ("mad lab timing", "timetable"), ("it infrastructure timing", "timetable"),
    ("my classes today", "timetable"), ("classes for tomorrow", "timetable"),

    # assignment
    ("when is my assignment due", "assignment"),
    ("assignment deadline", "assignment"), ("pending assignments", "assignment"),
    ("what are my assignments", "assignment"), ("homework deadline", "assignment"),
    ("project submission date", "assignment"), ("submit assignment", "assignment"),
    ("assignment list", "assignment"), ("show assignments", "assignment"),
    ("overdue assignment", "assignment"), ("assignment marks", "assignment"),
    ("how many assignments", "assignment"), ("remaining assignments", "assignment"),
    ("assignment for ai", "assignment"), ("ai assignment", "assignment"),
    ("big data assignment", "assignment"), ("coal assignment", "assignment"),
    ("mad assignment", "assignment"), ("any homework", "assignment"),

    # exam
    ("when is the exam", "exam"), ("exam schedule", "exam"),
    ("exam date", "exam"), ("midterm date", "exam"),
    ("final exam", "exam"), ("upcoming exams", "exam"),
    ("exam timetable", "exam"), ("when is my test", "exam"),
    ("examination schedule", "exam"), ("exam hall", "exam"),
    ("where is exam held", "exam"), ("midterm schedule", "exam"),
    ("ai exam date", "exam"), ("big data exam", "exam"),
    ("coal exam date", "exam"), ("mad exam", "exam"),
    ("it infrastructure exam", "exam"),
    ("when is artificial intelligence exam", "exam"),
    ("when is big data analytics exam", "exam"),

    # courses
    ("what courses do i have", "courses"), ("list of courses", "courses"),
    ("show me courses", "courses"), ("available subjects", "courses"),
    ("what subjects am i studying", "courses"), ("course list", "courses"),
    ("which courses", "courses"), ("my courses this semester", "courses"),
    ("tell me about courses", "courses"), ("course credit hours", "courses"),
    ("show my courses", "courses"), ("all courses", "courses"),
    ("artificial intelligence course", "courses"),
    ("who teaches ai", "courses"), ("who teaches big data", "courses"),
    ("teacher for ai", "courses"), ("teacher for coal", "courses"),
    ("teacher for mad", "courses"),

    # fees
    ("how much are the fees", "fees"), ("fee structure", "fees"),
    ("tuition fee", "fees"), ("semester fee", "fees"),
    ("scholarship information", "fees"), ("fee payment", "fees"),
    ("fee deadline", "fees"), ("how to pay fee", "fees"),
    ("financial aid", "fees"), ("fee challan", "fees"),
    ("per credit hour fee", "fees"), ("total fee", "fees"),
    ("bank alfalah fee", "fees"), ("hbl quickpay", "fees"),
    ("askari bank payment", "fees"), ("miscellaneous fee", "fees"),

    # library
    ("where is the library", "library"), ("library hours", "library"),
    ("library timing", "library"), ("how to borrow book", "library"),
    ("library location", "library"), ("is library open", "library"),
    ("library fine", "library"), ("digital library", "library"),
    ("business school library", "library"), ("library open time", "library"),
    ("library close time", "library"), ("how many books can i borrow", "library"),
    ("library book return", "library"), ("ieee access", "library"),
    ("acm digital library", "library"),

    # admission
    ("how to get admission", "admission"),
    ("admission requirements", "admission"),
    ("apply for admission", "admission"), ("entry test", "admission"),
    ("documents for admission", "admission"),
    ("admission deadline", "admission"), ("merit list", "admission"),
    ("how to enroll", "admission"), ("eligibility for admission", "admission"),
    ("last date for admission", "admission"),

]


def train_model():
    X = [clean(s) for s, _ in TRAINING_DATA]
    y = [label for _, label in TRAINING_DATA]

    nb = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
        ("nb",    MultinomialNB(alpha=0.3)),
    ])
    nb.fit(X, y)

    knn = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
        ("knn",   KNeighborsClassifier(n_neighbors=3, metric="cosine")),
    ])
    knn.fit(X, y)
    return {"nb": nb, "knn": knn}

def predict(models, text):
    """
    Run BOTH classifiers. Only reject if confidence is very low
    AND models disagree. Be generous — let keyword fallback handle
    borderline cases.
    """
    cleaned = clean(text)

    if not cleaned.strip() or len(cleaned.strip()) < 2:
        return "out_of_domain", 0.0

    nb_intent = models["nb"].predict([cleaned])[0]
    nb_proba  = models["nb"].predict_proba([cleaned])[0]
    nb_conf   = max(nb_proba)

    knn_intent = models["knn"].predict([cleaned])[0]
    knn_proba  = models["knn"].predict_proba([cleaned])[0]
    knn_conf   = max(knn_proba)

    # Pick the more confident model
    if nb_conf >= knn_conf:
        winner_intent, winner_conf = nb_intent, nb_conf
    else:
        winner_intent, winner_conf = knn_intent, knn_conf

    # If BOTH models agree, trust it even at low confidence
    if nb_intent == knn_intent:
        return winner_intent, winner_conf

    # If they disagree, only trust if winner is reasonably confident
    if winner_conf >= 0.30:
        return winner_intent, winner_conf

    # Very low confidence AND disagreement — let fallback handle it
    return "uncertain", winner_conf