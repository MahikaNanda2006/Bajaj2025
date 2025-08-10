import io
import pdfplumber
import re

from docx import Document
from email import message_from_bytes
from PyPDF2 import PdfReader  # <-- ADD THIS
from io import BytesIO


def process_document(filename: str, content: bytes) -> dict:
    """
    Determines the file type and processes the document accordingly.
    Returns raw text from the document.
    """
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(content)
    elif filename.endswith(".docx"):
        text = extract_text_from_docx(content)
    elif filename.endswith(".eml"):
        text = extract_text_from_email(content)
    else:
        return {"error": f"Unsupported file type: {filename}"}

    return {"filename": filename, "content": text}


def extract_text_from_pdf(content: bytes) -> str:
    text = ""
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text


def extract_text_from_docx(content: bytes) -> str:
    doc = Document(io.BytesIO(content))
    return "\n".join([para.text for para in doc.paragraphs])


def extract_text_from_email(content: bytes) -> str:
    msg = message_from_bytes(content)
    body = []

    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            if ctype == 'text/plain':
                body.append(part.get_payload(decode=True).decode(errors='ignore'))
    else:
        body.append(msg.get_payload(decode=True).decode(errors='ignore'))

    return "\n".join(body)

import re
from PyPDF2 import PdfReader
from io import BytesIO

def extract_clauses_from_pdf(file_bytes: bytes):
    reader = PdfReader(BytesIO(file_bytes))
    full_text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            full_text += page_text + "\n"

    # Remove common headers/footers like page numbers or company names (customize regex as needed)
    full_text = re.sub(r'Bajaj Allianz.*\n', '', full_text, flags=re.IGNORECASE)
    full_text = re.sub(r'Page \d+\n', '', full_text, flags=re.IGNORECASE)

    # Split on numbered sections or bullet points typical in insurance docs
    raw_clauses = re.split(r'\n\d+[\.\)]\s+|•|-\s+', full_text)

    # Further split long clauses on double newlines to get paragraphs
    smaller_clauses = []
    for clause in raw_clauses:
        smaller_clauses.extend(re.split(r'\n{2,}', clause))

    # Clean and filter out very short or empty clauses
    clauses = [c.strip() for c in smaller_clauses if len(c.strip()) > 80]

    return clauses