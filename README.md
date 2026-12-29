# AI Resume Screening Agent

An LLM-powered screening assistant built with **LangGraph**. It reads resumes, extracts skills, compares them with a job description, scores each candidate, and explains every decision.

**Live Demo:** https://resume-screening-agent-5eurg5bpe9vbsv2amztjhe.streamlit.app/

---

## Features

- Upload one or more resumes (PDF, DOCX or TXT) and paste a job description
- Semantic skill matching (for example, "Postgres" is matched with "PostgreSQL")
- Separate evaluation of skills and experience
- A match score, recommendation and plain-language reasoning for each candidate
- Candidate ranking when several resumes are screened together
- Human-review flag for borderline or low-confidence cases
- Web interface (Streamlit) and command-line interface
- Choice of LLM provider: Groq or Google Gemini

## How It Works

The workflow is a LangGraph state graph of six nodes. Independent steps run in parallel, and dependent steps wait for their inputs.

```mermaid
flowchart TD
    IN([Resume and Job Description]) --> RP[Resume Parser]
    IN --> SE[Skill Extractor]
    IN --> JA[Job Analyzer]
    SE --> SM[Skills Matcher]
    JA --> SM
    RP --> EE[Experience Evaluator]
    JA --> EE
    SM --> DS[Decision Synthesizer]
    EE --> DS
    DS --> OUT([Score, Recommendation, Reasoning])
```

| Node | Responsibility |
|------|----------------|
| Resume Parser | Extracts name, summary, years of experience, education and roles |
| Skill Extractor | Identifies technical skills, tools and soft skills |
| Job Analyzer | Separates required skills, preferred skills, minimum experience and responsibilities |
| Skills Matcher | Matches candidate skills against the job and produces a skill score |
| Experience Evaluator | Scores experience relevance and lists strengths and gaps |
| Decision Synthesizer | Combines the scores, assigns a recommendation and writes the reasoning |

Every LLM response is validated against a Pydantic schema, so each node passes structured data to the next.

## Scoring Logic

```
Match Score = 0.65 × Skill Score + 0.35 × Experience Score
```

| Match Score | Recommendation |
|-------------|----------------|
| 70% and above | Proceed to interview |
| 40% to below 70% | Borderline - recruiter review recommended |
| Below 40% | Do not proceed |

A candidate is flagged for human review if the score falls in the borderline range or the model's self-reported confidence is below 60%.

## Tech Stack

- **Orchestration:** LangGraph
- **LLM integration:** LangChain (Groq, Google Gemini)
- **Data validation:** Pydantic
- **Document parsing:** pypdf, python-docx
- **Interface:** Streamlit

## Project Structure

```
resume-screening-agent/
├── app.py                  # Streamlit web app
├── run.py                  # Command-line interface
├── requirements.txt
├── .env.example            # Environment variable template
├── sample_data/            # Sample resume and job description
└── src/
    ├── agents.py           # Graph state and node functions
    ├── workflow.py         # LangGraph definition
    ├── models.py           # Pydantic schemas
    ├── llm.py              # LLM provider setup
    ├── document_parser.py  # PDF, DOCX and TXT text extraction
    └── config.py           # Settings, weights and thresholds
```

## Getting Started

### Prerequisites

- Python 3.10 or newer
- An API key for [Groq](https://console.groq.com/keys) or [Google Gemini](https://aistudio.google.com/apikey)

### Installation

```bash
git clone https://github.com/<your-username>/resume-screening-agent.git
cd resume-screening-agent

python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
```

### Configuration

Create your environment file and add your API key:

```bash
copy .env.example .env         # Windows
cp .env.example .env           # macOS / Linux
```

| Variable | Description | Example |
|----------|-------------|---------|
| `LLM_PROVIDER` | `groq` or `gemini` | `groq` |
| `GROQ_API_KEY` | Required when using Groq | |
| `GROQ_MODEL` | Groq model ID | `openai/gpt-oss-120b` |
| `GEMINI_API_KEY` | Required when using Gemini | |
| `GEMINI_MODEL` | Gemini model ID | `gemini-3.8-flash` |
| `TEMPERATURE` | Sampling temperature (some models ignore it) | `0.2` |
| `CONFIDENCE_THRESHOLD_LOW` | Confidence below this triggers human review | `0.6` |
| `AMBIGUOUS_LOW` | Lower bound of the borderline range | `0.4` |
| `AMBIGUOUS_HIGH` | Upper bound of the borderline range | `0.7` |

Model availability changes over time. If a request fails with a "model not found" error, set a currently supported model ID.

## Usage

### Web app

```bash
streamlit run app.py
```

Upload the resumes, paste the job description and click **Screen candidates**.

### Command line

```bash
python run.py --resume sample_data/resumes/senior_python_dev.txt \
              --job-file sample_data/job_descriptions/backend_engineer.txt \
              --json
```

On Windows, write the command on a single line. Omit `--json` for a short text summary.

## Deployment (Streamlit Community Cloud)

1. Push the repository to GitHub. Do not commit your `.env` file.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and set the main file to `app.py`.
3. Add your settings under **Secrets**:

```toml
LLM_PROVIDER = "groq"
GROQ_API_KEY = "your_key_here"
GROQ_MODEL = "openai/gpt-oss-120b"
```

## Limitations

- Scanned or image-only PDFs are not supported (no OCR).
- Text inside DOCX tables, headers and footers is not read.
- Only the first 12,000 characters of a resume and 8,000 of a job description are analyzed.
- Resumes are processed one at a time, with six LLM calls per resume.
- Scores are LLM judgments and may vary between runs.

## Responsible Use

This tool is meant to assist recruiters, not replace them. Review its recommendations before making hiring decisions. Resume text is sent to the selected LLM provider, so upload candidate data only with appropriate permission.

## Author

**Akro**, M.Tech in Data and Computational Science, IIT Jodhpur
