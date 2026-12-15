from .schema import WorksheetReport


def to_markdown(r: WorksheetReport) -> str:
    out = [f"# Worksheet report: {r.audit.topic} ({r.audit.grade_level})",
           f"**Quality score:** {r.audit.overall_score}/10", "", r.audit.summary, "", "## Issues found"]
    out += [f"- Q{i.question_no}: {i.problem} -> *{i.fix}*" for i in r.audit.issues] or ["- None"]
    for lv in r.levels:
        out += ["", f"## {lv.name.title()} version"]
        for n, q in enumerate(lv.questions, 1):
            out.append(f"{n}. {q.text}  _[{q.bloom}]_")
            out += [f"   - {chr(97 + k)}) {o}" for k, o in enumerate(q.options)]
    out += ["", "## Answer key"]
    for lv in r.levels:
        out.append(f"**{lv.name.title()}**")
        out += [f"{n}. {q.answer}" + (f" - {q.explanation}" if q.explanation else "")
                for n, q in enumerate(lv.questions, 1)]
    return "\n".join(out)


def bloom_counts(r: WorksheetReport) -> dict[str, dict[str, int]]:
    return {lv.name: {b: sum(q.bloom == b for q in lv.questions) for b in
            ("remember", "understand", "apply", "analyze", "evaluate", "create")} for lv in r.levels}
