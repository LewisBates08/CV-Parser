"""
entity_extractor.py — Extracts structured entities from CV section text.
Imports schema directly (flat structure): from schema import CandidateCV
"""

from __future__ import annotations
import re

# ── Flat import — works because all files are in the same directory ───────────
from schema import CandidateCV, ExperienceEntry, EducationEntry


_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(r"(?:\+?\d[\d\s\-().]{7,14}\d)")
_LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-]+")
_GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[\w\-]+")
_SKILL_SPLIT_RE = re.compile(r"[,|•·●▪▸►\n]+")

_DATE_RANGE_RE = re.compile(
    r"""
    (?P<start>
        (?:(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|
               Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|
               Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)[ ])?
        \d{4}
    )
    [ ]*[-–—to]+[ ]*
    (?P<end>
        (?:Present|Current|Now|Ongoing)|
        (?:(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|
               Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|
               Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)[ ])?
        \d{4}
    )
    """,
    re.VERBOSE | re.IGNORECASE,
)


def extract_all(sections: dict[str, str]) -> CandidateCV:
    cv = CandidateCV(raw_sections=sections)
    header_text = sections.get("header", "")
    full_text = "\n".join(sections.values())

    cv.email    = _extract_email(full_text)
    cv.phone    = _extract_phone(full_text)
    cv.linkedin = _extract_linkedin(full_text)
    cv.github   = _extract_github(full_text)
    cv.name     = _extract_name(header_text, email=cv.email)
    cv.location = _extract_location(header_text)

    if "summary" in sections:
        cv.summary = sections["summary"].strip()
    if "experience" in sections:
        cv.experience = _extract_experience(sections["experience"])
    if "education" in sections:
        cv.education = _extract_education(sections["education"])
    if "skills" in sections:
        cv.skills = _extract_skills(sections["skills"])
    if "certifications" in sections:
        cv.certifications = [
            l.strip() for l in sections["certifications"].splitlines()
            if l.strip() and len(l.strip()) > 3
        ]
    if "languages" in sections:
        cv.languages = [
            s.strip() for s in _SKILL_SPLIT_RE.split(sections["languages"])
            if s.strip() and len(s.strip()) > 1
        ]

    return cv


def _extract_email(text: str) -> str | None:
    m = _EMAIL_RE.search(text)
    return m.group(0).lower() if m else None


def _extract_phone(text: str) -> str | None:
    m = _PHONE_RE.search(text)
    return re.sub(r"\s+", " ", m.group(0)).strip() if m else None


def _extract_linkedin(text: str) -> str | None:
    m = _LINKEDIN_RE.search(text)
    return m.group(0) if m else None


def _extract_github(text: str) -> str | None:
    m = _GITHUB_RE.search(text)
    return m.group(0) if m else None


def _extract_name(header_text: str, email: str | None = None) -> str | None:
    lines = [l.strip() for l in header_text.splitlines() if l.strip()]
    email_words: set[str] = set()
    if email:
        email_words = set(re.split(r"[.\-_]", email.split("@")[0].lower()))

    for line in lines:
        if any(c in line for c in ["@", "http", "www.", "/"]):
            continue
        if re.search(r"\d{4,}", line):
            continue
        if re.search(r"[|•·,]", line):
            continue
        words = line.split()
        if not (2 <= len(words) <= 5):
            continue
        if all(_looks_like_name_word(w) for w in words):
            if not all(w.lower() in email_words for w in words):
                return line
    return None


def _looks_like_name_word(word: str) -> bool:
    cleaned = re.sub(r"[-']", "", word)
    return cleaned.isalpha() and (cleaned[0].isupper() or cleaned.isupper())


def _extract_location(header_text: str) -> str | None:
    pattern = re.compile(
        r"^[A-Z][a-zA-Z\s]+,\s*(?:UK|US|USA|United Kingdom|United States|"
        r"England|Scotland|Wales|Ireland|[A-Z]{2})$",
        re.MULTILINE,
    )
    m = pattern.search(header_text)
    return m.group(0).strip() if m else None


def _extract_skills(skills_text: str) -> list[str]:
    items = _SKILL_SPLIT_RE.split(skills_text)
    skills = []
    for item in items:
        item = re.sub(r"^[-–•*>]+\s*", "", item).strip()
        if 1 < len(item) <= 60:
            skills.append(item)
    return skills


def _extract_experience(exp_text: str) -> list[ExperienceEntry]:
    return [e for e in (_parse_experience_block(b) for b in _split_blocks(exp_text)) if e]


def _parse_experience_block(lines: list[str]) -> ExperienceEntry | None:
    if not lines:
        return None
    start_date = end_date = None
    company = role = ""
    desc_lines: list[str] = []

    for line in lines:
        dm = _DATE_RANGE_RE.search(line)
        if dm:
            start_date = dm.group("start").strip()
            end_date = dm.group("end").strip()
            remainder = (line[:dm.start()] + line[dm.end():]).strip()
            if remainder:
                if not company: company = remainder
                elif not role:  role = remainder
            continue
        if not company:    company = line
        elif not role:     role = line
        else:              desc_lines.append(line)

    if not company:
        return None

    if not role:
        parts = re.split(r"\s+(?:at|@|–|-)\s+", company, maxsplit=1)
        if len(parts) == 2:
            role, company = parts[0].strip(), parts[1].strip()

    return ExperienceEntry(
        company=company,
        role=role or "Unknown Role",
        start_date=start_date,
        end_date=end_date,
        description=" ".join(desc_lines).strip() or None,
    )


def _extract_education(edu_text: str) -> list[EducationEntry]:
    return [e for e in (_parse_education_block(b) for b in _split_blocks(edu_text)) if e]


def _parse_education_block(lines: list[str]) -> EducationEntry | None:
    if not lines:
        return None
    institution = degree = ""
    start_date = end_date = grade = None

    for line in lines:
        dm = _DATE_RANGE_RE.search(line)
        if dm:
            start_date = dm.group("start").strip()
            end_date = dm.group("end").strip()
            continue
        gm = re.search(r"(?:grade|result|classification)[:\s]+(.+)", line, re.IGNORECASE)
        if gm:
            grade = gm.group(1).strip()
            continue
        if not institution: institution = line
        elif not degree:    degree = line

    if not institution:
        return None

    return EducationEntry(
        institution=institution,
        degree=degree or None,
        start_date=start_date,
        end_date=end_date,
        grade=grade,
    )


def _split_blocks(text: str) -> list[list[str]]:
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if s:
            current.append(s)
        elif current:
            blocks.append(current)
            current = []
    if current:
        blocks.append(current)
    return blocks
