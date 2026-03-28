"""
extractor.py — PDF text extraction.
Tries pdfplumber first, falls back to pypdf.
"""

from __future__ import annotations
from pathlib import Path


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    text = _extract_with_pdfplumber(path)

    if not text.strip():
        text = _extract_with_pypdf(path)

    if not text.strip():
        raise ValueError(
            f"No extractable text found in '{path.name}'. "
            "The file may be a scanned image PDF."
        )

    return text


def _extract_with_pdfplumber(path: Path) -> str:
    try:
        import pdfplumber
        pages = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
                if page_text:
                    pages.append(page_text)
        return "\f".join(pages)
    except Exception:
        return ""


def _extract_with_pypdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\f".join(pages)
    except ImportError:
        raise ImportError("Run: pip install pdfplumber pypdf")
    except Exception as exc:
        raise ValueError(f"Could not read '{path.name}': {exc}") from exc
