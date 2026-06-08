import os
from pypdf import PdfReader
from app.utils.exceptions import ValidationException


def parse_resume(file_storage):
    filename = file_storage.filename.lower()
    if filename.endswith(".pdf"):
        reader = PdfReader(file_storage)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        return text.strip()

    if filename.endswith(".txt"):
        return file_storage.read().decode("utf-8", errors="ignore").strip()

    raise ValidationException("Unsupported resume format. Use PDF or TXT")
