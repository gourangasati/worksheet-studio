"""Gemini client with structured output, validation and bounded retries."""
import json
import os
import re
from typing import Callable

from pydantic import ValidationError

from .schema import WorksheetReport

PROMPT = """You are an expert teacher and assessment designer.
Analyze the worksheet below and return ONLY JSON matching this shape:
{{"audit": {{"grade_level": str, "topic": str, "overall_score": 1-10, "summary": str,
  "issues": [{{"question_no": int, "problem": str, "fix": str}}]}},
 "levels": [{{"name": "support"|"core"|"challenge", "questions": [
  {{"text": str, "qtype": "mcq"|"short_answer"|"true_false"|"fill_blank"|"open_ended",
    "options": [str], "answer": str, "explanation": str,
    "bloom": "remember"|"understand"|"apply"|"analyze"|"evaluate"|"create"}}]}}]}}
Rules:
- Audit for ambiguity, wrong or missing answers, weak distractors, and only-recall questions.
- Produce exactly 3 levels (support, core, challenge) with {n} improved questions each, same topic.
- Challenge level must reach analyze/evaluate/create. MCQ answer must equal one option.
- Do not invent content outside the worksheet's topic.
{feedback}
WORKSHEET:
\"\"\"
{text}
\"\"\"
"""


def _parse(raw: str) -> WorksheetReport:
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    report = WorksheetReport.model_validate(json.loads(raw))
    bad = [q.text for lv in report.levels for q in lv.questions if not q.is_consistent()]
    if bad:
        raise ValueError(f"{len(bad)} MCQ(s) have an answer that is not among the options")
    return report


def _gemini(prompt: str) -> str:
    from google import genai
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=prompt,
        config={"response_mime_type": "application/json", "temperature": 0.4},
    )
    return resp.text


def analyze(text: str, n: int = 5, call: Callable[[str], str] = _gemini,
            max_retries: int = 2) -> WorksheetReport:
    text = text[:12000]  # cap tokens
    feedback = ""
    for attempt in range(max_retries + 1):
        raw = call(PROMPT.format(n=n, text=text, feedback=feedback))
        try:
            return _parse(raw)
        except (json.JSONDecodeError, ValidationError, ValueError) as e:
            # feed the error back so the model can repair its own output
            feedback = f"\nYour previous output was invalid: {str(e)[:300]}. Fix it.\n"
    raise RuntimeError("Model failed to return a valid report after retries")
