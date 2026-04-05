"""CLI entry point for StudyMate Agent."""

from __future__ import annotations

from typing import Dict

from dotenv import load_dotenv

from workflow import run_feedback, run_research_and_quiz


def _collect_student_answers(quiz_json: Dict[str, object]) -> Dict[str, str]:
    """Display quiz and collect student answers from terminal input."""
    questions = quiz_json.get("questions", [])
    answers: Dict[str, str] = {}

    print("\n" + "=" * 60)
    print("StudyMate Quiz")
    print("=" * 60)

    for question in questions:
        q_id = str(question["id"])
        print(f"\nQ{q_id}. {question['question']}")
        options = question.get("options", {})
        for option_label in ["A", "B", "C", "D"]:
            print(f"  {option_label}. {options.get(option_label, '')}")

        while True:
            answer = input("Your answer (A/B/C/D): ").strip().upper()
            if answer in {"A", "B", "C", "D"}:
                answers[q_id] = answer
                break
            print("Please enter one of: A, B, C, D")

    return answers


def _print_feedback(feedback_json: Dict[str, object]) -> None:
    """Render grading and feedback in a friendly CLI format."""
    score = feedback_json.get("score", {})
    print("\n" + "=" * 60)
    print("StudyMate Feedback")
    print("=" * 60)
    print(
        f"Score: {score.get('correct', 0)}/{score.get('total', 5)} "
        f"({score.get('percentage', 0)}%)"
    )

    print("\nPer-question feedback:")
    for item in feedback_json.get("question_feedback", []):
        status = "Correct" if item.get("is_correct") else "Incorrect"
        print(
            f"- Q{item.get('id')}: {status} | Your answer: {item.get('student_answer')} | "
            f"Correct: {item.get('correct_answer')}"
        )
        print(f"  {item.get('feedback')}")

    print("\nOverall feedback:")
    print(feedback_json.get("overall_feedback", "No overall feedback generated."))

    print("\nRecommended next steps:")
    for step in feedback_json.get("next_steps", []):
        print(f"- {step}")


def main() -> None:
    """Run the full StudyMate Agent CLI application."""
    load_dotenv()

    print("=" * 60)
    print("Welcome to StudyMate Agent")
    print("=" * 60)
    topic = input("Enter a study topic: ").strip()

    if not topic:
        raise ValueError("Topic cannot be empty.")

    print("\nRunning ResearchAgent and QuizAgent...\n")
    quiz_json = run_research_and_quiz(topic)

    student_answers = _collect_student_answers(quiz_json)

    print("\nRunning FeedbackAgent...\n")
    feedback_json = run_feedback(quiz_json, student_answers)

    _print_feedback(feedback_json)


if __name__ == "__main__":
    main()
