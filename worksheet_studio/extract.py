"""Turn an uploaded worksheet (PDF, image or text) into clean text, with an OCR fallback."""
import io
import re


def clean(text: str) -> str:
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _ocr(image) -> str:
    import pytesseract
    return pytesseract.image_to_string(image)


def extract_text(data: bytes, filename: str) -> str:
    name = filename.lower()
    if name.endswith(".txt") or name.endswith(".md"):
        return clean(data.decode("utf-8", errors="ignore"))
    if name.endswith(".pdf"):
        import pdfplumber
        pages, scanned = [], []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for p in pdf.pages:
                t = p.extract_text() or ""
                if len(t.strip()) < 20:  # likely a scanned page -> OCR it
                    scanned.append(p)
                else:
                    pages.append(t)
            for p in scanned:
                pages.append(_ocr(p.to_image(resolution=200).original))
        return clean("\n\n".join(pages))
    from PIL import Image
    return clean(_ocr(Image.open(io.BytesIO(data))))
