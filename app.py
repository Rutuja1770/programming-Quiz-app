# app.py
# Flask backend for Programming Quiz Web App
# Run: python app.py

from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

# Path to questions file (assumes same folder as app.py)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(BASE_DIR, "questions.json")

def load_questions():
    """Load all questions from the JSON file."""
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def get_questions_for(language, level):
    """Filter questions by language and level."""
    all_q = load_questions()
    filtered = [q for q in all_q if q["language"].lower() == language.lower() and q["level"].lower() == level.lower()]
    return filtered

@app.route("/", methods=["GET"])
def index():
    """Home page - choose language and level."""
    # Languages and levels shown on the UI
    languages = ["Python", "Java", "C", "C++", "MySQL"]
    levels = ["Basic", "Intermediate", "Advanced"]
    return render_template("index.html", languages=languages, levels=levels)

@app.route("/quiz", methods=["POST"])
def quiz():
    """
    Receive language & level from form,
    fetch relevant questions, and render quiz page.
    """
    language = request.form.get("language")
    level = request.form.get("level")
    if not language or not level:
        # If missing, go back home
        return redirect(url_for("index"))

    questions = get_questions_for(language, level)
    if not questions:
        # No questions found — show message on quiz page (template handles empty)
        return render_template("quiz.html", language=language, level=level, questions=[])

    # Pass questions to template (we do NOT include correct answers in template)
    # Template will render questions and radio buttons named by question id.
    return render_template("quiz.html", language=language, level=level, questions=questions)

@app.route("/result", methods=["POST"])
def result():
    """
    Process submitted answers, compute score, show detailed results.
    We use question IDs submitted in the POST to look up correct answers from questions.json.
    """
    # Collect submitted answers
    submitted = {}
    for key, val in request.form.items():
        # we'll receive q_<id> fields for answers, plus possibly other fields
        if key.startswith("q_"):
            submitted[key[2:]] = val  # store as {question_id: selected_option_index}

    # Load questions and build a map by id
    all_questions = load_questions()
    id_map = {q["id"]: q for q in all_questions}

    total = len(submitted)
    correct_count = 0
    details = []  # list of {question, selected, correct, is_correct, options}

    for qid, sel in submitted.items():
        q = id_map.get(qid)
        if not q:
            # skip unknown ids (defensive)
            continue
        try:
            selected_index = int(sel)
        except ValueError:
            selected_index = None

        correct_index = int(q["answer"])
        is_correct = (selected_index == correct_index)
        if is_correct:
            correct_count += 1

        details.append({
            "id": qid,
            "question": q["question"],
            "options": q["options"],
            "selected_index": selected_index,
            "correct_index": correct_index,
            "is_correct": is_correct
        })

    # Calculate percentage
    percent = (correct_count / total * 100) if total > 0 else 0

    # Performance message thresholds (tweak as desired)
    if percent >= 80:
        performance = "Excellent"
    elif percent >= 50:
        performance = "Good"
    else:
        performance = "Try Again"

    return render_template("result.html",
                           language=request.form.get("language", "Unknown"),
                           level=request.form.get("level", "Unknown"),
                           total_questions=total,
                           correct_count=correct_count,
                           percent=round(percent, 2),
                           performance=performance,
                           details=details)

if __name__ == "__main__":
    # Run development server
    app.run(debug=True)
