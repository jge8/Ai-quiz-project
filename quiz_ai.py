import json
from typing import Any, Dict

from openai import OpenAI
from schemas import QuizPayload


def _build_json_prompt(notes: str, num_questions: int, difficulty: str) -> str:
    # We instruct the model to output ONLY JSON. No markdown, no extra text.
    return f"""
You are a quiz generator.

Return ONLY valid JSON that matches this exact schema:

{{
  "title": string,
  "difficulty": "easy" | "medium" | "hard",
  "num_questions": integer,
  "questions": [
    {{
      "id": integer (starting at 1),
      "question": string,
      "options": {{
        "A": string,
        "B": string,
        "C": string,
        "D": string
      }},
      "correct_answer": "A" | "B" | "C" | "D",
      "explanation": string
    }}
  ]
}}

Rules:
- Generate exactly {num_questions} questions.
- Difficulty must be "{difficulty}".
- Keep all content grounded ONLY in the notes.
- No markdown, no triple backticks, no extra keys, no commentary.

NOTES:
{notes}
""".strip()


def generate_quiz_json(client: OpenAI, notes: str, num_questions: int, difficulty: str) -> QuizPayload:
    prompt = _build_json_prompt(notes, num_questions, difficulty)

    # 1) Ask model for JSON
    resp = client.responses.create(
        model="gpt-4o-mini",
        input=prompt,
    )

    text = resp.output_text.strip()

    # 2) Parse JSON
    try:
        data: Dict[str, Any] = json.loads(text)
    except json.JSONDecodeError:
        # "Repair" attempt: tell model to fix into valid JSON only
        repair_prompt = f"""
Fix the following into valid JSON ONLY that matches the schema exactly.
Return ONLY JSON. No markdown. No commentary.

BAD OUTPUT:
{text}
""".strip()

        resp2 = client.responses.create(
            model="gpt-4o-mini",
            input=repair_prompt,
        )
        text2 = resp2.output_text.strip()
        data = json.loads(text2)

    # 3) Validate with Pydantic (this is the reliability part)
    quiz = QuizPayload.model_validate(data)

    # Extra safety: ensure count matches
    if len(quiz.questions) != quiz.num_questions:
        raise ValueError(f"Model returned {len(quiz.questions)} questions, expected {quiz.num_questions}")

    return quiz
