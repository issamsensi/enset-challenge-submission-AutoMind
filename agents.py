"""Agent definitions for StudyMate Agent."""

from __future__ import annotations

import os

from crewai import Agent, LLM

from tools import GroqSummaryTool


def _build_llm() -> LLM:
    """Create the shared Groq-backed LLM used by CrewAI agents."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Please set it in your environment.")

    # Keep model configurable to handle Groq deprecations without code changes.
    model_name = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    return LLM(
        model=f"groq/{model_name}",
        api_key=api_key,
        temperature=0.3,
    )


def create_research_agent() -> Agent:
    """Create the research agent that gathers and structures topic knowledge."""
    return Agent(
        role="ResearchAgent",
        goal=(
            "Transform any study topic into a clear, structured, and accurate summary "
            "with key concepts and practical tips."
        ),
        backstory=(
            "You are an academic research specialist who converts complex topics into "
            "student-friendly breakdowns. You always organize information logically."
        ),
        tools=[GroqSummaryTool()],
        llm=_build_llm(),
        allow_delegation=False,
        verbose=True,
    )


def create_quiz_agent() -> Agent:
    """Create the quiz agent that converts summaries into assessment questions."""
    return Agent(
        role="QuizAgent",
        goal=(
            "Create high-quality multiple-choice questions that test conceptual understanding "
            "and not just memorization."
        ),
        backstory=(
            "You are a seasoned exam designer who builds balanced quizzes with clear choices, "
            "one correct answer, and plausible distractors."
        ),
        llm=_build_llm(),
        allow_delegation=False,
        verbose=True,
    )


def create_feedback_agent() -> Agent:
    """Create the feedback agent that evaluates answers and coaches the student."""
    return Agent(
        role="FeedbackAgent",
        goal=(
            "Evaluate a student's quiz responses accurately, compute a score, and provide "
            "constructive personalized feedback with next-step study advice."
        ),
        backstory=(
            "You are an empathetic learning coach who combines strict grading with encouraging, "
            "actionable guidance tailored to student mistakes."
        ),
        llm=_build_llm(),
        allow_delegation=False,
        verbose=True,
    )
