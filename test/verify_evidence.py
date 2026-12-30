from src.agents import verify_evidence
from src.models import RequirementEvidence

resume = """
Skills:
Python, SQL

Project:
Developed a REST API using FastAPI.
"""

fake_evidence = RequirementEvidence(
    requirement="LangGraph",
    evidence_quote="Developed an AI agent using LangGraph.",
    evidence_type="project",
    source_section="Projects",
)

print(verify_evidence(resume, fake_evidence))