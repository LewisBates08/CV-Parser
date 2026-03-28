"""
section_parser.py — Splits raw CV text into labelled sections.
"""

from __future__ import annotations
import re

SECTION_KEYWORDS: dict[str, str] = {
    r"work\s+experience": "experience",
    r"professional\s+experience": "experience",
    r"employment\s+history": "experience",
    r"career\s+history": "experience",
    r"^experience$": "experience",
    r"education": "education",
    r"academic\s+background": "education",
    r"qualifications": "education",
    r"skills": "skills",
    r"technical\s+skills": "skills",
    r"core\s+competencies": "skills",
    r"competencies": "skills",
    r"technologies": "skills",
    r"professional\s+summary": "summary",
    r"personal\s+profile": "summary",
    r"^profile$": "summary",
    r"^summary$": "summary",
    r"^objective$": "summary",
    r"about\s+me": "summary",
    r"certifications?": "certifications",
    r"certificates?": "certifications",
    r"languages?": "languages",
    r"projects?": "projects",
    r"awards?": "achievements",
    r"achievements?": "achievements",
    r"interests?": "interests",
    r"hobbies": "interests",
}

_COMPILED_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(pattern, re.IGNORECASE), canonical)
    for pattern, canonical in SECTION_KEYWORDS.items()
]


def detect_sections(raw_text: str) -> dict[str, str]:
    lines = raw_text.splitlines()
    sections: dict[str, list[str]] = {"header": []}
    current_section = "header"

    for line in lines:
        stripped = line.strip()
        if not stripped:
            sections.setdefault(current_section, []).append("")
            continue

        heading = _classify_as_heading(stripped)
        if heading:
            current_section = heading
            sections.setdefault(current_section, [])
        else:
            sections.setdefault(current_section, []).append(stripped)

    return {
        name: "\n".join(lines).strip()
        for name, lines in sections.items()
        if "\n".join(lines).strip()
    }


def _classify_as_heading(line: str) -> str | None:
    if len(line.split()) > 6:
        return None
    cleaned = re.sub(r"[:\-_=•]+$", "", line).strip()
    for pattern, canonical in _COMPILED_PATTERNS:
        if pattern.search(cleaned):
            return canonical
    return None
