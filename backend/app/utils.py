# utils.py
import io
import pdfplumber
import fitz  # PyMuPDF
from PIL import Image 
import pytesseract
import re

def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """
    Try to extract text from a PDF:
    1) Use pdfplumber (works for digital PDFs)
    2) If that yields little/no text, render pages to images via PyMuPDF and OCR with pytesseract.
    """
    text_parts = []

    # Try pdfplumber first (digital text)
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            for p in pdf.pages:
                page_text = p.extract_text() or ""
                text_parts.append(page_text)
    except Exception:
        # pdfplumber can fail on some files; ignore and proceed to OCR fallback
        text_parts = []

    joined = "\n".join([t for t in text_parts if t and t.strip()])
    common_headers = [
        "SKILLS", "EXPERIENCE", "EDUCATION", "PROJECTS",
        "CERTIFICATIONS", "SUMMARY", "PROFILE"
    ]

    for h in common_headers:
        joined = re.sub(rf"({h})", r"\n\1\n", joined, flags=re.IGNORECASE)

    if len(joined.strip()) > 30:  # heuristic: if we got reasonable text, return it
        return joined
    # Auto-insert newlines before common section headings
    

    # Fallback: render pages and OCR
    ocr_texts = []
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            # render at higher resolution for better OCR
            pix = page.get_pixmap(dpi=150)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            text = pytesseract.image_to_string(img)
            ocr_texts.append(text)
    except Exception as e:
        # if even PyMuPDF fails, return whatever we have
        print("OCR fallback error:", e)

    return "\n".join(ocr_texts).strip() or joined or ""

def clean_text(text: str) -> str:
    if not text:
        return ""
    # collapse extra spaces but KEEP line breaks
    lines = text.split("\n")
    cleaned = [ " ".join(line.split()) for line in lines ]
    return "\n".join(cleaned)
