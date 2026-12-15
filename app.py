import os
import streamlit as st
from worksheet_studio.extract import extract_text
from worksheet_studio.llm import analyze
from worksheet_studio.export import to_markdown, bloom_counts

st.set_page_config(page_title="Worksheet Studio", page_icon="📝", layout="wide")
st.title("📝 Worksheet Studio")
st.caption("Upload a worksheet (PDF, scanned image or text). Get a quality audit, "
           "better questions, three differentiated versions and an answer key.")

if not os.getenv("GEMINI_API_KEY"):
    st.warning("Set the GEMINI_API_KEY environment variable to enable analysis.")

f = st.file_uploader("Worksheet", type=["pdf", "png", "jpg", "jpeg", "txt"])
n = st.slider("Questions per level", 3, 10, 5)
if f and st.button("Improve worksheet", type="primary"):
    with st.spinner("Reading worksheet..."):
        text = extract_text(f.getvalue(), f.name)
    if len(text) < 30:
        st.error("Could not read enough text from this file.")
        st.stop()
    with st.expander("Extracted text"):
        st.text(text)
    with st.spinner("Auditing and rewriting..."):
        try:
            report = analyze(text, n)
        except Exception as e:
            st.error(f"Analysis failed: {e}")
            st.stop()
    a = report.audit
    c1, c2, c3 = st.columns(3)
    c1.metric("Quality score", f"{a.overall_score}/10")
    c2.metric("Topic", a.topic)
    c3.metric("Grade level", a.grade_level)
    st.write(a.summary)
    st.subheader("Issues in the original")
    for i in a.issues:
        st.markdown(f"- **Q{i.question_no}:** {i.problem} → _{i.fix}_")
    st.subheader("Cognitive-level mix (Bloom)")
    st.bar_chart(bloom_counts(report))
    tabs = st.tabs([lv.name.title() for lv in report.levels])
    for tab, lv in zip(tabs, report.levels):
        with tab:
            for k, q in enumerate(lv.questions, 1):
                st.markdown(f"**{k}. {q.text}**  `{q.bloom}`")
                for j, o in enumerate(q.options):
                    st.write(f"{chr(97 + j)}) {o}")
                with st.expander("Answer"):
                    st.write(q.answer + (f" — {q.explanation}" if q.explanation else ""))
    st.download_button("Download as Markdown", to_markdown(report), "worksheet_report.md")
