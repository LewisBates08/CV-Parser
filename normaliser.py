"""
normaliser.py — Cleans and standardises all extracted CV data.
"""

from __future__ import annotations
import re

from schema import CandidateCV, ExperienceEntry, EducationEntry

_MONTH_MAP: dict[str, str] = {
    "jan": "01", "january": "01", "feb": "02", "february": "02",
    "mar": "03", "march": "03",   "apr": "04", "april": "04",
    "may": "05", "jun": "06",     "june": "06", "jul": "07",
    "july": "07", "aug": "08",    "august": "08", "sep": "09",
    "sept": "09", "september": "09", "oct": "10", "october": "10",
    "nov": "11", "november": "11", "dec": "12", "december": "12",
}


def normalise(cv: CandidateCV) -> CandidateCV:
    cv.name  = _normalise_name(cv.name)
    cv.phone = _normalise_phone(cv.phone)
    cv.email = cv.email.lower().strip() if cv.email else None

    cv.experience     = [_normalise_experience(e) for e in cv.experience]
    cv.education      = [_normalise_education(e)  for e in cv.education]
    cv.skills         = _normalise_skills(cv.skills)
    cv.certifications = [_clean(c) for c in cv.certifications if c]
    cv.languages      = [_clean(l) for l in cv.languages if l]

    if cv.summary:
        cv.summary = _clean(cv.summary)

    return cv


def _normalise_name(name: str | None) -> str | None:
    if not name:
        return None
    parts = name.strip().split()
    return " ".join(
        "-".join(w.capitalize() for w in part.split("-"))
        for part in parts
    )


def _normalise_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    cleaned = re.sub(r"[^\d+\s()\-]", "", phone).strip()
    return re.sub(r"\s{2,}", " ", cleaned)


def _normalise_date(date_str: str | None) -> str | None:
    if not date_str:
        return None
    s = date_str.strip()

    if re.fullmatch(r"\d{4}-\d{2}", s): return s
    if re.fullmatch(r"\d{4}", s):       return s
    if re.fullmatch(r"present|current|now|ongoing", s, re.IGNORECASE):
        return "Present"

    m = re.fullmatch(r"([A-Za-z]+)\s+(\d{4})", s)
    if m:
        month_num = _MONTH_MAP.get(m.group(1).lower())
        return f"{m.group(2)}-{month_num}" if month_num else s

    m = re.fullmatch(r"(\d{1,2})[/\-](\d{4})", s)
    if m: return f"{m.group(2)}-{m.group(1).zfill(2)}"

    m = re.fullmatch(r"(\d{4})[/\-](\d{1,2})", s)
    if m: return f"{m.group(1)}-{m.group(2).zfill(2)}"

    return s


def _normalise_experience(e: ExperienceEntry) -> ExperienceEntry:
    e.start_date = _normalise_date(e.start_date)
    e.end_date   = _normalise_date(e.end_date)
    e.company    = _clean(e.company)
    e.role       = _clean(e.role)
    return e


def _normalise_education(e: EducationEntry) -> EducationEntry:
    e.start_date  = _normalise_date(e.start_date)
    e.end_date    = _normalise_date(e.end_date)
    e.institution = _clean(e.institution)
    if e.degree:
        e.degree = _clean(e.degree)
    return e


def _normalise_skills(skills: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for skill in skills:
        key = _clean(skill).lower()
        if key and key not in seen:
            seen.add(key)
            result.append(_clean(skill))
    return result


def _clean(s: str) -> str:
    if not s:
        return s
    s = re.sub(r"^[\-–—•*·▪▸►\s]+", "", s)
    s = re.sub(r"[\s,;:]+$", "", s)
    return re.sub(r"\s{2,}", " ", s).strip()
