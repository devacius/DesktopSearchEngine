from pathlib import Path

from PyPDF2 import PdfReader
from docx import Document


def extract(path):
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        with path.open("rb") as stream:
            return "\n".join(page.extract_text() or "" for page in PdfReader(stream).pages)
    if path.suffix.lower() == ".docx":
        return "\n".join(p.text for p in Document(path).paragraphs)
    return path.read_text(encoding="utf-8-sig")


def PDF_Reader(path):
    return extract(path).lower().split()


Docx_Reader = txt_Reader = PDF_Reader
