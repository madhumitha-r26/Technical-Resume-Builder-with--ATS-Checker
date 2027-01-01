# Technical Resume Builder with ATS Checker Application

A multi-page Streamlit application for building technical resumes and checking how well a resume matches a job description.

The app has two pages:

- **Resume Builder** — create, preview, customize, and download a resume.
- **ATS Score Checker** — analyze a PDF resume against a job description and get a match score with suggestions.

## Features

### Resume Builder

- Personal and contact information, including LinkedIn, GitHub, and portfolio links
- Professional summary
- Repeatable work experience and education sections
- Skills picker with common skills and custom skills
- Projects, certifications, and achievements
- Theme color, font, and optional profile photo customization
- Live resume preview
- HTML and PDF downloads

### ATS Score Checker

- PDF resume upload and job description input
- Technical skill extraction
- Keyword, contextual phrase, and semantic matching
- Matched and missing technology lists
- Score-based application recommendation
- Resume improvement suggestions

## Tech Stack

| Technology | Purpose |
|---|---|
| [Streamlit](https://streamlit.io/) | Multi-page web interface |
| [spaCy](https://spacy.io/) | NLP processing |
| [PyPDF](https://pypdf.readthedocs.io/) | Extracting text from PDF resumes |
| [xhtml2pdf](https://github.com/xhtml2pdf/xhtml2pdf) | Generating PDF resumes |
| Pillow | Profile photo support |

## Project Structure

```text
.
├── app.py              # Streamlit page navigation
├── resume_builder.py   # Resume form, preview, and downloads
├── ats_checker.py      # PDF parsing and ATS match analysis
├── logo.png            # App logo
├── requirements.txt    # Python dependencies
└── README.md
```

## Getting Started

### Requirements

- Python 3.10 or later
- pip

### Install

Clone the repository and move into the project directory:

```bash
git clone https://github.com/madhumitha-r26/Streamlit-Resume-Builder.git
cd Streamlit-Resume-Builder
```

Create and activate a virtual environment.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

The requirements file includes the spaCy English model used by the ATS checker. If model loading fails, the checker attempts to use `en_core_web_sm` and then spaCy's blank English model.

### Run

From the project directory, start the app:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, usually <http://localhost:8501>.

## How to Use

### Build a Resume

1. Select **Resume Builder** from the app navigation.
2. Fill in your personal information and professional summary.
3. Add experience, education, skills, projects, certifications, and achievements as needed.
4. Choose a theme color and font in the sidebar. Upload a profile photo if desired.
5. Open **Live Preview & Download** to review your resume.
6. Download it as HTML or PDF.

### Check an ATS Match

1. Select **ATS Score Checker** from the app navigation.
2. Upload a text-based PDF resume.
3. Paste the job description.
4. Select **Calculate Resume Score**.
5. Review the score, matched and missing technologies, recommendation, and suggestions.

The score combines four weighted signals: lemmatized keyword matching (15%), technical skills matching (40%), contextual phrase matching (20%), and semantic similarity (25%). When semantic vectors are unavailable, the checker uses a basic text-similarity fallback. The score is an estimate, not a guarantee of how an employer's ATS will rank an application.

## Data and Privacy

Resume builder inputs are held in Streamlit session state and are not intentionally saved to a database or file by the app. ATS analysis extracts text from the uploaded PDF and compares it with the provided job description. When hosted remotely, inputs and uploaded files are processed by that hosting server; review its data handling and retention policies before entering sensitive information.

## Limitations

- PDF output can differ from the HTML preview because `xhtml2pdf` supports a limited subset of CSS.
- ATS text extraction works best with text-based PDFs; scanned documents may not yield usable text.
- ATS results are heuristic and should be treated as guidance, not a hiring decision.
- Resume text fields are currently inserted into generated HTML without escaping.
- Resume entries and uploaded photos are session-based; download your resume before the session ends.

## Contributing

Contributions are welcome. Fork the repository, create a feature branch, make and test your changes, then open a pull request.

