from __future__ import annotations

import os
from typing import List

from openai import OpenAI

from app.models import InterviewContext


DEFAULT_QUESTIONS = [
    "Describe a project where you solved a difficult production issue.",
    "How would you design a scalable API for high-traffic workloads?",
    "What trade-offs do you evaluate when choosing architecture patterns?",
    "Tell me about a time you improved model performance with limited data.",
]


class AdaptiveInterviewEngine:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=api_key) if api_key else None

    def generate_question(self, context: InterviewContext, prior_answers: List[str]) -> dict:
        if not self.client:
            return self._fallback_question(context, prior_answers)

        prompt = (
            "You are an adaptive technical interviewer. Return JSON with keys "
            "question, intent, follow_up_hint. Adapt difficulty based on prior answers.\n\n"
            f"Role: {context.role}\n"
            f"Skills: {', '.join(context.skills)}\n"
            f"Experience: {context.experience_years} years\n"
            f"Focus Areas: {', '.join(context.focus_areas)}\n"
            f"Prior Answers: {prior_answers[-3:]}"
        )

        try:
            response = self.client.responses.create(
                model="gpt-4o-mini",
                input=prompt,
                temperature=0.6,
            )
            text = response.output_text.strip()
            import json

            parsed = json.loads(text)
            return {
                "question": parsed.get("question", DEFAULT_QUESTIONS[0]),
                "intent": parsed.get("intent", "Evaluate problem-solving depth"),
                "follow_up_hint": parsed.get("follow_up_hint", "Ask candidate to quantify impact."),
            }
        except Exception:
            return self._fallback_question(context, prior_answers)

    def _fallback_question(self, context: InterviewContext, prior_answers: List[str]) -> dict:
        difficulty = "advanced" if len(prior_answers) >= 2 else "foundational"
        seed = (len(prior_answers) + len(context.skills)) % len(DEFAULT_QUESTIONS)

        question = DEFAULT_QUESTIONS[seed]
        if context.skills:
            skill = context.skills[seed % len(context.skills)]
            question = f"[{difficulty.title()} - {skill}] {question}"

        return {
            "question": question,
            "intent": f"Measure {difficulty} competency for {context.role}",
            "follow_up_hint": "Probe on metrics, constraints, and lessons learned.",
        }
