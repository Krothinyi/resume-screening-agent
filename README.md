# AI-Powered Resume Screening Agent

An AI-powered resume screening application built with **LangGraph, Python, and Streamlit** that evaluates candidates against job descriptions using structured information extraction, evidence-based skill matching, experience evaluation, and human-in-the-loop decision-making.

The application supports multiple job roles within a single job description and allows recruiters to review uncertain or borderline candidate assessments before making a final decision.

try the app link : https://resume-screening-agent-5eurg5bpe9vbsv2amztjhe.streamlit.app/

## Key Features

- **Automated Resume Parsing:** Extracts candidate information, education, employment history, technologies, and responsibilities from resumes.
- **Multi-Role Job Description Analysis:** Identifies multiple positions in a job description and extracts requirements independently.
- **Role-Based Candidate Screening:** Allows recruiters to select a specific position before screening candidates.
- **Parallel Workflow Execution:** Uses LangGraph to execute independent resume and job analysis tasks concurrently.
- **Evidence-Based Skill Matching:** Matches candidate skills against job requirements and verifies supporting evidence against the original resume.
- **Experience Evaluation:** Evaluates total and relevant professional experience against job requirements.
- **Weighted Candidate Scoring:** Calculates final candidate scores using deterministic Python logic.
- **Human-in-the-Loop:** Pauses the workflow when recruiter intervention is required and allows recruiters to approve or reject candidates.
- **Structured LLM Outputs:** Uses Pydantic schemas to maintain consistent extraction and evaluation results.
- **Interactive Dashboard:** Provides candidate rankings, screening results, assessment breakdowns, and recruiter review controls.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Workflow Orchestration | LangGraph |
| LLM Integration | LangChain |
| LLM Providers | Google Gemini / Groq |
| Data Validation | Pydantic |
| User Interface | Streamlit |
| Document Processing | PDF extraction utilities |
| Version Control | Git, GitHub |

## System Architecture

The application uses a graph-based workflow where independent tasks execute in parallel before their results are combined for candidate evaluation.

```mermaid
flowchart TD
    A[Resume + Job Description] --> B{LangGraph Workflow}

    B --> C[Resume Parser]
    B --> D[Skill Extractor]
    B --> E[Job Analyzer]

    C --> F[Experience Evaluator]
    E --> F

    D --> G[Skills Matcher]
    E --> G

    F --> H[Decision Synthesizer]
    G --> H

    H --> I{Human Review Required?}

    I -->|Yes| J[Recruiter Review]
    I -->|No| K[Screening Complete]

    J --> L{Recruiter Decision}
    L -->|Approve| K
    L -->|Reject| M[Candidate Rejected]

    K --> N[Final Screening Result]
    M --> N
```

## Screening Workflow

### 1. Resume and Job Description Input

Recruiters upload multiple candidate resumes and provide a job description through the Streamlit interface.

### 2. Job Role Identification

The application identifies distinct positions in the job description and extracts role-specific requirements, including:

- Required skills
- Preferred skills
- Minimum experience
- Job responsibilities

Recruiters select the position they want to screen candidates against.

### 3. Parallel Resume Analysis

LangGraph executes independent processing nodes:

- **Resume Parser:** Extracts candidate profile and employment information.
- **Skill Extractor:** Identifies technical skills, tools, and soft skills.
- **Job Analyzer:** Extracts job requirements.

### 4. Candidate Evaluation

The extracted information is passed to two evaluation nodes:

- **Skills Matcher:** Matches candidate skills against required and preferred job skills using supporting resume evidence.
- **Experience Evaluator:** Evaluates candidate experience and its relevance to the selected position.

### 5. Candidate Scoring

The final score is calculated using a weighted combination of skill and experience scores.

\[
\text{Final Score} =
(W_s \times S_s) + (W_e \times S_e)
\]

Where:

- \(W_s\) = Skill weight
- \(S_s\) = Skill score
- \(W_e\) = Experience weight
- \(S_e\) = Experience score

The current configuration uses:

- Skill weight: 65%
- Experience weight: 35%

The scoring calculation is performed using Python rather than delegated to the LLM.

### 6. Human-in-the-Loop Review

The workflow uses LangGraph conditional edges and interrupts to determine whether recruiter intervention is required.

Recruiter review can be triggered by:

- Missing required skills
- Borderline candidate scores
- Uncertain experience evaluation
- Low assessment confidence

The workflow pauses until the recruiter approves or rejects the candidate.

## Project Structure

```text
resume-screening-agent/
│
├── app.py
├── run.py
├── requirements.txt
├── README.md
│
├── src/
│   ├── __init__.py
│   ├── agents.py
│   ├── config.py
│   ├── document_parser.py
│   ├── llm.py
│   ├── models.py
│   └── workflow.py
│
├── test/
│   ├── sample_jd.txt
│   ├── test_evidence.py
│   ├── test_experience.py
│   ├── test_job_roles.py
│   ├── test_prompt_injection.py
│   ├── test_relevance.py
│   ├── test_resume_injection.py
│   ├── test_workflow.py
│   └── verify_evidence.py
│
└── .gitignore
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Gemini or Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Krothinyi/resume-screening-agent.git

cd resume-screening-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate.ps1
```

On Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

For Google Gemini:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key
```

For Groq:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key
```

Check `src/config.py` for the model names and any additional configuration required by your installation.

**Never commit your `.env` file or API keys to GitHub.**

### 5. Run the application

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in your terminal.

## Testing

The project includes tests for individual components and workflow behaviour.

Run individual tests:

```bash
python -m pytest test/
```

Or execute individual test files:

```bash
python test/test_job_roles.py
python test/test_experience.py
python test/test_evidence.py
python test/test_prompt_injection.py
python test/test_resume_injection.py
python test/test_workflow.py
```

Some tests call the configured LLM provider and therefore require valid API credentials.

## LangGraph Concepts Demonstrated

This project demonstrates practical use of LangGraph features:

| LangGraph Concept | Implementation |
|---|---|
| StateGraph | Defines the candidate screening workflow |
| Typed State | Maintains shared workflow state |
| Nodes | Resume parsing, skill extraction, and evaluation |
| Parallel Execution | Runs independent analysis tasks concurrently |
| Conditional Edges | Routes candidates based on review requirements |
| Interrupts | Pauses execution for recruiter intervention |
| Checkpointing | Uses in-memory workflow state |
| Thread IDs | Maintains separate candidate screening workflows |
| Command Resume | Resumes interrupted workflows after recruiter decisions |

## Limitations and Future Improvements

- Persistent checkpointing using SQLite or another database.
- More comprehensive evaluation using larger and diverse resume datasets.
- Improved evidence validation and handling of ambiguous resume information.
- Authentication and role-based access control for recruiters.
- Deployment with persistent storage.
- Screening analytics and reporting dashboard.
- Automated evaluation of extraction accuracy and candidate ranking quality.

## Disclaimer

This project is an experimental AI-assisted recruitment screening application developed for demonstration and learning purposes.

Its outputs should not be used as the sole basis for real hiring decisions. Recruiters should independently review candidate qualifications and supporting evidence.

## Author

**Krothinyi Medeo**

M.Tech – Data and Computational Science  
Indian Institute of Technology Jodhpur

[GitHub Repository](https://github.com/Krothinyi/resume-screening-agent)
