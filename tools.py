"""Custom tools used by StudyMate Agent."""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from crewai.tools import BaseTool
from groq import Groq


class GroqSummaryTool(BaseTool):
    """Generate a structured study summary for a topic using Groq."""

    name: str = "groq_structured_summary"
    description: str = (
        "Use this tool to generate a structured educational summary for a study topic. "
        "Input should be a topic string and output is JSON with key concepts, explanations, "
        "examples, and study tips."
    )

    def _build_prompt(self, topic: str) -> str:
        return (
            "You are an expert educational researcher. "
            "Create a concise but rich structured summary for the given topic.\n\n"
            f"Topic: {topic}\n\n"
            "Return valid JSON only (no markdown fences) with this exact schema:\n"
            "{\n"
            '  "topic": "string",\n'
            '  "key_concepts": [\n'
            "    {\n"
            '      "name": "string",\n'
            '      "explanation": "string",\n'
            '      "example": "string"\n'
            "    }\n"
            "  ],\n"
            '  "study_tips": ["string", "string", "..."]\n'
            "}\n"
            "Include 4 to 6 key concepts and 4 to 6 practical study tips."
        )

    def _safe_load_json(self, text: str) -> Dict[str, Any]:
        """Best-effort parse for JSON responses that may include extra text."""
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

    def _run(self, topic: str) -> str:
        """Execute the tool and return a validated JSON summary string."""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing. Add it to your environment or .env file."
            )
        model_name = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model_name,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": "You return strict JSON only.",
                },
                {
                    "role": "user",
                    "content": self._build_prompt(topic),
                },
            ],
        )

        raw_text = response.choices[0].message.content or "{}"
        parsed = self._safe_load_json(raw_text)

        required_keys = {"topic", "key_concepts", "study_tips"}
        missing = required_keys - set(parsed.keys())
        if missing:
            raise ValueError(f"Summary JSON is missing required keys: {sorted(missing)}")

        return json.dumps(parsed, ensure_ascii=True, indent=2)
