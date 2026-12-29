# AI Resume Screening Agent (LangGraph)

Reads resumes, extracts skills, compares them with a job description, scores candidates, and explains each decision.

## Pipeline
START -> resume_parser, skill_extractor, job_analyzer (parallel)
skill_extractor + job_analyzer -> skills_matcher
resume_parser + job_analyzer -> experience_evaluator
both -> decision_synthesizer -> END

Score = 0.65 x skill score + 0.35 x experience score. Borderline scores or low confidence set `requires_human`.

## Run
    pip install -r requirements.txt
    copy .env.example .env     (add your API key)
    streamlit run app.py
CLI: python run.py --resume sample_data/resumes/senior_python_dev.txt --job-file sample_data/job_descriptions/backend_engineer.txt --json
