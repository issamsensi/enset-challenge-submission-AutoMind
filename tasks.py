"""Task definitions for StudyMate Agent."""

from __future__ import annotations

from crewai import Task


def create_research_task(agent) -> Task:
    """Task for building a structured summary from a topic."""
    return Task(
        description=(
            "Study the topic '{topic}'. Use the available summary tool to produce a structured "
            "JSON summary. Ensure the summary includes key concepts with explanations and "
            "examples, plus practical study tips."
        ),
        expected_output=(
            "Valid JSON string with keys: topic, key_concepts, study_tips."
        ),
        agent=agent,
    )


def create_quiz_task(agent, research_task: Task) -> Task:
    """Task for generating quiz questions from the research summary."""
    return Task(
        description=(
            "Using the research summary from the previous task, generate exactly 5 MCQ questions. "
            "Each question must have 4 options labeled A, B, C, D and one correct answer label. "
            "Return valid JSON only with this structure:\n"
            "{\n"
            '  "topic": "string",\n'
            '  "questions": [\n'
            "    {\n"
            '      "id": 1,\n'
            '      "question": "string",\n'
            '      "options": {"A": "...", "B": "...", "C": "...", "D": "..."},\n'
            '      "correct_answer": "A",\n'
            '      "explanation": "string"\n'
            "    }\n"
            "  ]\n"
            "}"
        ),
        expected_output=(
            "Valid JSON containing 5 MCQs with options, correct answers, and explanations."
        ),
        context=[research_task],
        agent=agent,
    )


def create_feedback_task(agent) -> Task:
    """Task for grading user responses and producing personalized feedback."""
    return Task(
        description=(
            "You are given quiz questions and a student's selected answers. Compare them against "
            "correct answers, then grade strictly.\n"
            "Quiz JSON:\n{quiz_json}\n\n"
            "Student answers JSON:\n{student_answers_json}\n\n"
            "Return valid JSON only with this structure:\n"
            "{\n"
            '  "score": {"correct": 0, "total": 5, "percentage": 0},\n'
            '  "question_feedback": [\n'
            "    {\n"
            '      "id": 1,\n'
            '      "is_correct": true,\n'
            '      "student_answer": "A",\n'
            '      "correct_answer": "B",\n'
            '      "feedback": "string"\n'
            "    }\n"
            "  ],\n"
            '  "overall_feedback": "string",\n'
            '  "next_steps": ["string", "string"]\n'
            "}"
        ),
        expected_output=(
            "Valid JSON grading report with score, per-question feedback, overall advice, and next steps."
        ),
        agent=agent,
    )
