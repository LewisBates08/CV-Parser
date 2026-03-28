# CV-Parser
A Python tool that ingests unstructured CVs in PDF format, extracts key candidate information, and outputs the data as clean structured JSON

Built to solve a real problem in recruitment: the manual effort of reading and reformatting CVs into a consistent structure.

---

## What it does

1. Reads a CV from a PDF file
2. Detects sections such as Experience, Education, and Skills
3. Extracts key data — name, contact details, roles, dates, and skills
4. Normalises the data into a consistent format
5. Outputs a structured JSON file

---

## Example output

**Input:** An unstructured PDF CV in any format

**JSON output:**
```json
{
  "name": "Jane Smith",
  "email": "jane.smith@email.com",
  "phone": "07123 456789",
  "location": "London, UK",
  "experience": [
    {
      "company": "Acme Ltd",
      "role": "Software Developer",
      "start_date": "2022-06",
      "end_date": "Present"
    }
  ],
  "education": [
    {
      "institution": "University of Manchester",
      "degree": "BSc Computer Science",
      "end_date": "2022"
    }
  ],
  "skills": ["Python", "SQL", "FastAPI", "Git"]
}
```
## Tech stack

| Tool | Purpose |
|---|---|
| Python 3.10+ | Core language |
| pdfplumber | PDF text extraction |
| pypdf | Fallback PDF extraction |
| Pydantic | Data modelling and validation |
| Jinja2 | HTML templating |
| Regex | Entity extraction |

---

## How to run it

**1. Clone the repository**
```bash
git clone https://github.com/LewisBates08/CV-Parser.git
cd CV-Parser
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the parser**
```bash
python3 main.py path/to/cv.pdf
```

**With custom output location:**
```bash
python3 main.py path/to/cv.pdf --output-dir ./results
```

**Choosing output formats:**
```bash
python3 main.py path/to/cv.pdf --format json html
```

---

## Project structure

```
cv-parser/
├── main.py               # Entry point and pipeline orchestration
├── schema.py             # Pydantic data models
├── extractor.py          # PDF text extraction
├── section_parser.py     # CV section detection
├── entity_extractor.py   # Name, email, skills extraction
├── normaliser.py         # Data cleaning and standardisation
├── formatter.py          # JSON and HTML output
└── requirements.txt
```

---

## How it was built

This project was developed using an AI-assisted workflow. I used Claude to accelerate development — writing prompts, reviewing generated code, debugging import errors, and iterating on the architecture. 

## Author

Lewis Bates — [github.com/LewisBates08](https://github.com/LewisBates08)

