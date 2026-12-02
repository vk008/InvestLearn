
# gemini_learning.py

import time
import json
import streamlit as st
from google import genai


QUESTION_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "question": {"type": "STRING"},
                    "options": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"}
                    },
                    "correct_answer": {
                        "type": "STRING",
                        "enum": ["A", "B", "C", "D"]
                    },
                    "explanation": {"type": "STRING"},
                    "source_module_id": {"type": "STRING"}
                },
                "required": [
                    "question",
                    "options",
                    "correct_answer",
                    "explanation",
                    "source_module_id"
                ]
            }
        }
    },
    "required": ["questions"]
}


def generate_questions(
    course_material,
    number_of_questions,
    assessment_type
):
    """
    Generate questions only from supplied course material.
    Automatically retries temporary Gemini service errors.
    """

    if not course_material:
        raise ValueError("Course material is empty.")

    if number_of_questions <= 0:
        raise ValueError("Number of questions must be positive.")

    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key is missing from Streamlit secrets."
        )

    model_name = st.secrets.get(
        "GEMINI_MODEL",
        "gemini-3.8-flash"
    )

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are the examination question generator for InvestLearn,
an investment education platform.

ASSESSMENT TYPE:
{assessment_type}

NUMBER OF QUESTIONS:
{number_of_questions}

COURSE MATERIAL:
{course_material}

STRICT RULES:

1. Generate questions only from the supplied course material.
2. Do not test concepts not explained in the material.
3. Generate exactly the requested number of questions.
4. Each question must have exactly four options.
5. Only one option must be correct.
6. Make questions clear and educational.
7. Include conceptual and practical questions where appropriate.
8. Do not make questions unnecessarily difficult.
9. Provide a short explanation for the correct answer.
10. Identify the source course module.
11. Do not reveal the correct answer in the question text.
12. Avoid duplicate or substantially similar questions.

For the final exam, distribute questions across the supplied
completed course material as evenly as possible.

Return valid JSON matching the supplied response schema.
"""

    try:

        response = None
        last_error = None

        # Retry temporary service errors up to three times.
        for attempt in range(3):

            try:

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "response_json_schema": QUESTION_SCHEMA,
                        "temperature": 0.4,
                        "max_output_tokens": 6000
                    }
                )

                break

            except Exception as exc:

                last_error = exc
                error_text = str(exc).upper()

                temporary_error = any(
                    marker in error_text
                    for marker in [
                        "503",
                        "UNAVAILABLE",
                        "429",
                        "RESOURCE_EXHAUSTED",
                        "500",
                        "INTERNAL"
                    ]
                )

                if temporary_error and attempt < 2:

                    wait_seconds = 2 ** (attempt + 1)

                    time.sleep(wait_seconds)

                elif temporary_error:

                    raise RuntimeError(
                        "Gemini is temporarily busy. "
                        "Please try again in a few minutes."
                    ) from last_error

                else:
                    raise RuntimeError(
                        f"Gemini API error: {exc}"
                    ) from exc

        if response is None or not response.text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        try:
            result = json.loads(response.text)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Gemini returned invalid JSON. Please try again."
            ) from exc

        questions = result.get("questions", [])

        if len(questions) != number_of_questions:
            raise ValueError(
                f"Expected {number_of_questions} questions, "
                f"but Gemini generated {len(questions)}."
            )

        # Validate every generated question.
        for index, question in enumerate(questions):

            options = question.get("options", [])

            if len(options) != 4:
                raise ValueError(
                    f"Question {index + 1} does not have "
                    "exactly four options."
                )

            if question.get("correct_answer") not in [
                "A", "B", "C", "D"
            ]:
                raise ValueError(
                    f"Question {index + 1} has an invalid answer."
                )

            if not question.get("question"):
                raise ValueError(
                    f"Question {index + 1} is missing its text."
                )

            if not question.get("explanation"):
                raise ValueError(
                    f"Question {index + 1} is missing its explanation."
                )

            if not question.get("source_module_id"):
                raise ValueError(
                    f"Question {index + 1} is missing its source module."
                )

        return questions

    finally:
        client.close()

