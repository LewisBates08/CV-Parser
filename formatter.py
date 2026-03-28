"""
formatter.py — Output rendering: JSON, HTML, and optional PDF.
"""

from __future__ import annotations
import json
from pathlib import Path

from schema import CandidateCV


def to_json(cv: CandidateCV, indent: int = 2) -> str:
    return json.dumps(cv.to_dict(), indent=indent, ensure_ascii=False)


def save_json(cv: CandidateCV, output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_json(cv), encoding="utf-8")
    return path


def to_html(cv: CandidateCV, template_path: str | Path | None = None) -> str:
    try:
        from jinja2 import Environment, FileSystemLoader, select_autoescape
    except ImportError:
        raise ImportError("Run: pip install jinja2")

    if template_path is None:
        # Templates folder lives next to formatter.py
        template_path = Path(__file__).parent / "templates" / "cv_template.html"

    template_path = Path(template_path)
    env = Environment(
        loader=FileSystemLoader(str(template_path.parent)),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template(template_path.name)
    return template.render(cv=cv, data=cv.to_dict())


def save_html(cv: CandidateCV, output_path: str | Path,
              template_path: str | Path | None = None) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(to_html(cv, template_path), encoding="utf-8")
    return path


def save_pdf(cv: CandidateCV, output_path: str | Path,
             template_path: str | Path | None = None) -> Path:
    try:
        from weasyprint import HTML
    except ImportError:
        raise ImportError("Run: pip install weasyprint")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=to_html(cv, template_path)).write_pdf(str(path))
    return path
