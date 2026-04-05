"""Shared StudyMate workflow logic for CLI and Flask interfaces."""

from __future__ import annotations

import json
from typing import Any, Dict

from crewai import Crew, Process

from agents import create_feedback_agent, create_quiz_agent, create_research_agent
from tasks import create_feedback_task, create_quiz_task, create_research_task


def _normalize_option(value: Any) -> str:
    """Normalize selected options to A/B/C/D strings."""
    if value is None:
        return ""
    text = str(value).strip().upper()
    return text[:1] if text else ""


def _deterministic_grade(
    quiz_json: Dict[str, Any], student_answers: Dict[str, str]
) -> Dict[str, Any]:
    """Grade answers deterministically so score and correctness are always consistent."""
    questions = quiz_json.get("questions", [])
    question_feedback = []
    correct_count = 0

    for question in questions:
        q_id = question.get("id")
        q_key = str(q_id)
        student_answer = _normalize_option(student_answers.get(q_key, ""))
        correct_answer = _normalize_option(question.get("correct_answer", ""))
        explanation = str(question.get("explanation", "")).strip()
        is_correct = student_answer == correct_answer and bool(correct_answer)

        if is_correct:
            correct_count += 1
            feedback_text = "Correct."
        else:
            feedback_text = f"Incorrect. The correct answer is {correct_answer}."

        if explanation:
            feedback_text = f"{feedback_text} {explanation}"

        question_feedback.append(
            {
                "id": q_id,
                "is_correct": is_correct,
                "student_answer": student_answer,
                "correct_answer": correct_answer,
                "feedback": feedback_text,
            }
        )

    total = len(questions)
    percentage = int((correct_count / total) * 100) if total else 0

    return {
        "score": {
            "correct": correct_count,
            "total": total,
            "percentage": percentage,
        },
        "question_feedback": question_feedback,
    }


def _default_overall_feedback(score: Dict[str, int]) -> str:
    """Provide fallback coaching when model coaching is unavailable."""
    percentage = score.get("percentage", 0)
    if percentage >= 80:
        return "Great work. You have a strong grasp of this topic; keep practicing mixed-difficulty questions to reinforce retention."
    if percentage >= 50:
        return "Good progress. You understand the basics, but you should review weak areas and practice more applied questions."
    return "You are building the foundation. Revisit core concepts first, then retry a short quiz to confirm understanding."


def extract_json(text: str) -> Dict[str, Any]:
    """Extract and parse JSON from plain text or fenced markdown text."""
    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json", "", 1).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


def run_research_and_quiz(topic: str) -> Dict[str, Any]:
    """Run the first crew flow: research then quiz generation."""
    research_agent = create_research_agent()
    quiz_agent = create_quiz_agent()

    research_task = create_research_task(research_agent)
    quiz_task = create_quiz_task(quiz_agent, research_task)

    crew = Crew(
        agents=[research_agent, quiz_agent],
        tasks=[research_task, quiz_task],
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff(inputs={"topic": topic})
    return extract_json(str(result))


def run_feedback(quiz_json: Dict[str, Any], student_answers: Dict[str, str]) -> Dict[str, Any]:
    """Run feedback flow with deterministic grading and agent-generated coaching."""
    graded = _deterministic_grade(quiz_json, student_answers)

    feedback_agent = create_feedback_agent()
    feedback_task = create_feedback_task(feedback_agent)

    crew = Crew(
        agents=[feedback_agent],
        tasks=[feedback_task],
        process=Process.sequential,
        verbose=True,
    )

    coaching_json: Dict[str, Any] = {}
    try:
        result = crew.kickoff(
            inputs={
                "quiz_json": json.dumps(quiz_json, ensure_ascii=True),
                "student_answers_json": json.dumps(student_answers, ensure_ascii=True),
            }
        )
        coaching_json = extract_json(str(result))
    except Exception:
        # Keep deterministic grading result even when coaching generation fails.
        coaching_json = {}

    overall_feedback = coaching_json.get("overall_feedback")
    if not isinstance(overall_feedback, str) or not overall_feedback.strip():
        overall_feedback = _default_overall_feedback(graded["score"])

    next_steps = coaching_json.get("next_steps")
    if not isinstance(next_steps, list) or not next_steps:
        next_steps = [
            "Review questions you got wrong and write one sentence explaining each correct answer.",
            "Retake the quiz and aim for at least 80%.",
        ]

    return {
        "score": graded["score"],
        "question_feedback": graded["question_feedback"],
        "overall_feedback": overall_feedback,
        "next_steps": [str(step) for step in next_steps],
    }
