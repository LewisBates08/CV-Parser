"""
main.py — CV Parser Pipeline entry point.

Usage:
  python3 main.py path/to/cv.pdf
  python3 main.py path/to/cv.pdf --output-dir ./results
  python3 main.py path/to/cv.pdf --output-dir ./results --format json html pdf

Why this works without PYTHONPATH tricks:
  Python automatically adds the directory containing the script being run
  to sys.path. Since all modules live in the same directory as main.py,
  every import just works.
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

# ── All imports are simple flat imports — no sub-packages, no path hacks ──────
from extractor      import extract_text_from_pdf
from section_parser import detect_sections
from entity_extractor import extract_all
from normaliser     import normalise
from formatter      import save_json, save_html, save_pdf


def parse_cv(pdf_path: str | Path):
    pdf_path = Path(pdf_path)

    print(f"\n[1/4] Extracting text  →  {pdf_path.name}")
    raw_text = extract_text_from_pdf(pdf_path)

    print("[2/4] Detecting sections...")
    sections = detect_sections(raw_text)
    found = [s for s in sections if s != "header"]
    print(f"      Sections found: {', '.join(found) if found else 'none'}")

    print("[3/4] Extracting entities...")
    cv = extract_all(sections)

    print("[4/4] Normalising data...")
    cv = normalise(cv)

    return cv


def run(pdf_path: str | Path,
        output_dir: str | Path = "./output",
        formats: list[str] | None = None):

    if formats is None:
        formats = ["json", "html"]

    pdf_path   = Path(pdf_path)
    output_dir = Path(output_dir)
    stem       = pdf_path.stem

    cv = parse_cv(pdf_path)

    _print_summary(cv.to_dict())

    if "json" in formats:
        p = save_json(cv, output_dir / f"{stem}.json")
        print(f"✓  JSON  →  {p}")

    if "html" in formats:
        p = save_html(cv, output_dir / f"{stem}.html")
        print(f"✓  HTML  →  {p}")

    if "pdf" in formats:
        try:
            p = save_pdf(cv, output_dir / f"{stem}_parsed.pdf")
            print(f"✓  PDF   →  {p}")
        except ImportError as e:
            print(f"⚠  PDF skipped: {e}")

    return cv.to_dict()


def _print_summary(data: dict) -> None:
    print("\n" + "=" * 56)
    print("  PARSED CV SUMMARY")
    print("=" * 56)
    print(f"  Name     : {data.get('name', 'N/A')}")
    print(f"  Email    : {data.get('email', 'N/A')}")
    print(f"  Phone    : {data.get('phone', 'N/A')}")
    print(f"  Location : {data.get('location', 'N/A')}")

    exp = data.get("experience", [])
    print(f"\n  Experience : {len(exp)} role(s)")
    for e in exp:
        dates = f"  [{e.get('start_date','?')} – {e.get('end_date','?')}]"
        print(f"    • {e.get('role','?')}  @  {e.get('company','?')}{dates}")

    edu = data.get("education", [])
    print(f"\n  Education  : {len(edu)} entry/entries")
    for e in edu:
        print(f"    • {e.get('degree','?')}  —  {e.get('institution','?')}")

    skills = data.get("skills", [])
    print(f"\n  Skills     : {len(skills)} detected")
    if skills:
        print("    " + "  ·  ".join(skills[:10]))
        if len(skills) > 10:
            print(f"    ... and {len(skills) - 10} more")
    print("=" * 56 + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Parse a CV PDF into structured JSON / HTML output."
    )
    parser.add_argument("pdf", help="Path to the CV PDF file")
    parser.add_argument(
        "--output-dir", "-o",
        default="./output",
        help="Directory to save output files (default: ./output)",
    )
    parser.add_argument(
        "--format", "-f",
        nargs="+",
        choices=["json", "html", "pdf"],
        default=["json", "html"],
        help="Output format(s) — json, html, pdf (default: json html)",
    )

    args = parser.parse_args()
    run(pdf_path=args.pdf, output_dir=args.output_dir, formats=args.format)


if __name__ == "__main__":
    main()
