"""
loader.py - turns a file (PDF, DOCX, TXT) into plain text.

LLMs read text, not files, so this is always step one.
"""
from pathlib import Path

SUPPORTED = {".pdf", ".docx", ".txt", ".md"}


def load_text(path: str | Path) -> str:
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(path)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix == ".docx":
        import docx
        document = docx.Document(path)
        text = "\n".join(p.text for p in document.paragraphs)
    elif suffix in (".txt", ".md"):
        text = path.read_text(encoding="utf-8")
    else:
        raise ValueError(f"Unsupported file type: {suffix} (use {', '.join(sorted(SUPPORTED))})")

    if not text.strip():
        # A PDF that is just a scanned photo has no text layer.
        raise ValueError(f"No text found in {path.name}. It may be a scanned image (needs OCR).")
    return text
