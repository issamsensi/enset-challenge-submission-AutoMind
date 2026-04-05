"""Flask frontend for StudyMate Agent."""

from __future__ import annotations

import os
from typing import Any, Dict

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for

from workflow import run_feedback, run_research_and_quiz

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "studymate-dev-secret-key")


def _get_quiz_from_session() -> Dict[str, Any] | None:
    """Read quiz JSON safely from session storage."""
    quiz_json = session.get("quiz_json")
    if isinstance(quiz_json, dict):
        return quiz_json
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    """Landing page where user submits the study topic."""
    if request.method == "POST":
        topic = request.form.get("topic", "").strip()
        if not topic:
            return render_template("index.html", error="Please enter a study topic.")

        try:
            quiz_json = run_research_and_quiz(topic)
        except Exception as exc:
            return render_template("index.html", error=f"Generation failed: {exc}")

        session["topic"] = topic
        session["quiz_json"] = quiz_json
        session.pop("feedback_json", None)
        return redirect(url_for("quiz"))

    return render_template("index.html")


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    """Quiz page for answering generated MCQs."""
    quiz_json = _get_quiz_from_session()
    if not quiz_json:
        return redirect(url_for("index"))

    questions = quiz_json.get("questions", [])

    if request.method == "POST":
        student_answers: Dict[str, str] = {}

        for question in questions:
            question_id = str(question.get("id"))
            selected = request.form.get(f"q_{question_id}", "").strip().upper()
            if selected not in {"A", "B", "C", "D"}:
                return render_template(
                    "quiz.html",
                    topic=quiz_json.get("topic", session.get("topic", "")),
                    questions=questions,
                    error="Please answer every question before submitting.",
                )
            student_answers[question_id] = selected

        try:
            feedback_json = run_feedback(quiz_json, student_answers)
        except Exception as exc:
            return render_template(
                "quiz.html",
                topic=quiz_json.get("topic", session.get("topic", "")),
                questions=questions,
                error=f"Feedback generation failed: {exc}",
            )

        session["student_answers"] = student_answers
        session["feedback_json"] = feedback_json
        return redirect(url_for("feedback"))

    return render_template(
        "quiz.html",
        topic=quiz_json.get("topic", session.get("topic", "")),
        questions=questions,
    )


@app.route("/feedback", methods=["GET"])
def feedback():
    """Feedback page with score and personalized guidance."""
    feedback_json = session.get("feedback_json")
    if not isinstance(feedback_json, dict):
        return redirect(url_for("index"))

    return render_template("feedback.html", feedback=feedback_json)


@app.route("/reset", methods=["POST"])
def reset():
    """Reset session and start a new study run."""
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
