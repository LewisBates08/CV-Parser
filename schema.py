"""
schema.py — Pydantic data models for a parsed CV.
All other modules import directly from this file: from schema import CandidateCV
"""

from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, field_validator


class ExperienceEntry(BaseModel):
    company: str
    role: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None

    @field_validator("company", "role", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip() if v else v


class EducationEntry(BaseModel):
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    grade: Optional[str] = None

    @field_validator("institution", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip() if v else v


class CandidateCV(BaseModel):
    """Top-level model representing a fully parsed and normalised CV."""

    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    website: Optional[str] = None
    summary: Optional[str] = None

    experience: list[ExperienceEntry] = []
    education: list[EducationEntry] = []
    skills: list[str] = []
    certifications: list[str] = []
    languages: list[str] = []

    raw_sections: dict[str, str] = {}

    def to_dict(self) -> dict:
        data = self.model_dump(exclude_none=True, exclude={"raw_sections"})
        return {k: v for k, v in data.items() if v not in ([], {})}
