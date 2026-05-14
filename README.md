# 📄 Resumetrix — AI Resume Analyzer

🚀 **Live demo:** [resumetrix-by-shivani.streamlit.app](https://resumetrix-by-shivani.streamlit.app)

A Streamlit app that compares your resume against a job description, scores the match, runs an ATS compatibility check, and generates an optimized PDF / Word resume tailored to the JD.

**Fully local — no API keys, no external LLM calls, no data leaves your machine.**

## 🎯 Features

- **PDF resume upload** with safe extraction (size and page caps)
- **Skill match score** — percentage of JD skills present in your resume
- **ATS compatibility score** — keyword match, formatting, structure, readability
- **Skill gap analysis** — matched vs missing keywords with suggestions
- **JD red-flag detection** — surfaces unrealistic requirements in the posting
- **Resume honesty check** — flags vague or unverifiable claims
- **JD-Perfect resume generator** — rebuilds your resume in a clean LaTeX-style layout that fits one page
- **Multi-format export** — PDF (ReportLab) and Word (.docx)

## 🛠️ Tech Stack

- **Python 3.8+**
- **Streamlit** — UI
- **PyPDF2** — PDF text extraction
- **ReportLab** — PDF generation
- **python-docx** — Word document generation

No paid APIs. No telemetry.

## 🚀 Installation

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd "Resume analyser"

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## ▶️ Running the App

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## 📖 How to Use

1. **Upload Resume** — drop your PDF resume into the uploader
2. **Paste Job Description** — copy the full JD into the text area
3. **Click Analyze** — review match score, ATS score, skill analysis, and red flags
4. **Click Generate** — produce a JD-tuned resume and download as PDF or Word

## 📊 Score Interpretation

### Match Score
- 🟢 **80–100%** — strong alignment
- 🟡 **60–79%** — good, room to highlight more skills
- 🟠 **40–59%** — moderate, several gaps to address
- 🔴 **< 40%** — significant gaps

### ATS Score (out of 100)
- **Keyword Match** — 40 pts
- **Formatting Quality** — 20 pts
- **Resume Structure** — 20 pts
- **Readability** — 20 pts

## 📁 Project Structure

```
Resume analyser/
├── app.py                          # Streamlit entry point
├── requirements.txt
├── .streamlit/config.toml
├── README.md
└── utils/
    ├── pdf_parser.py               # Safe PDF text extraction
    ├── scorer.py                   # Skill matching
    ├── ats_scorer.py               # ATS compatibility scoring
    ├── jd_redflags.py              # JD red-flag detector
    ├── resume_honesty.py           # Resume honesty checks
    ├── optimal_resume_builder.py   # JD-Perfect resume builder
    ├── resume_generator.py         # PDF / DOCX rendering
    └── ui_components.py            # Streamlit UI helpers and CSS
```

## 🐛 Troubleshooting

- **PDF extraction failed** — the file may be a scanned image; try a text-based PDF.
- **Streamlit won't start** — confirm `pip install -r requirements.txt` completed cleanly inside the venv.

## 📝 License

Open source — personal and commercial use permitted.

## ⚠️ Disclaimer

This tool gives algorithmic suggestions; it doesn't replace a human resume reviewer or career coach. Always proofread the generated resume before submitting.
