# Worksheet Studio

LLM-powered tool that audits a worksheet and makes it better: it flags ambiguous or weak questions,
rewrites them, and generates **support / core / challenge** versions with an answer key and a
Bloom's-taxonomy breakdown. Accepts PDF, scanned images (OCR fallback) and text.

## How it works
`extract` (pdfplumber, Tesseract OCR fallback) -> `llm` (Gemini, JSON mode) -> `schema` (Pydantic validation,
MCQ answer-in-options check, automatic repair retry that feeds the error back to the model) -> Streamlit UI + Markdown export.

## Run
    pip install -r requirements.txt
    export GEMINI_API_KEY=...   # PowerShell: $env:GEMINI_API_KEY="..."
    streamlit run app.py
    pytest            # LLM is mocked, no key needed

Docker: `docker build -t worksheet-studio . && docker run -p 8501:8501 -e GEMINI_API_KEY=... worksheet-studio`
