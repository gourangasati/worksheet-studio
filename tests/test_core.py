import json
import pytest
from worksheet_studio.extract import clean, extract_text
from worksheet_studio.llm import analyze
from worksheet_studio.export import to_markdown, bloom_counts


def q(text="2+2?", qtype="mcq", opts=("3", "4", "5"), ans="4", bloom="remember"):
    return {"text": text, "qtype": qtype, "options": list(opts), "answer": ans,
            "explanation": "", "bloom": bloom}


def report(bad=False):
    mk = lambda n: {"name": n, "questions": [q(ans="9" if bad else "4")]}
    return json.dumps({"audit": {"grade_level": "5", "topic": "Addition", "overall_score": 6,
                                 "summary": "ok", "issues": [{"question_no": 1, "problem": "p", "fix": "f"}]},
                       "levels": [mk("support"), mk("core"), mk("challenge")]})


def test_clean_collapses_whitespace():
    assert clean("a   b\n\n\n\nc\x00") == "a b\n\nc"


def test_text_file_extraction():
    assert extract_text(b"Q1.  Add   2+2", "w.txt") == "Q1. Add 2+2"


def test_valid_output_parses():
    r = analyze("worksheet", 1, call=lambda p: report())
    assert len(r.levels) == 3 and r.audit.overall_score == 6


def test_fenced_json_is_accepted():
    r = analyze("w", 1, call=lambda p: "```json\n" + report() + "\n```")
    assert r.audit.topic == "Addition"


def test_retry_repairs_bad_output_and_passes_feedback():
    calls = []

    def fake(prompt):
        calls.append(prompt)
        return "not json" if len(calls) == 1 else report()

    assert analyze("w", 1, call=fake).audit.topic == "Addition"
    assert len(calls) == 2 and "previous output was invalid" in calls[1]


def test_inconsistent_mcq_answer_is_rejected():
    with pytest.raises(RuntimeError):
        analyze("w", 1, call=lambda p: report(bad=True), max_retries=1)


def test_export_and_bloom():
    r = analyze("w", 1, call=lambda p: report())
    assert "Answer key" in to_markdown(r)
    assert bloom_counts(r)["core"]["remember"] == 1
