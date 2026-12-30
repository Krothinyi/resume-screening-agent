
from src.agents import (
    verify_evidence,
    calculate_skill_score,
)
from src.models import (
    JobRequirements,
    SkillMatchExtraction,
    RequirementEvidence,
)

resume = """
Developed backend applications using Python and Django.
Designed REST APIs and managed PostgreSQL databases.
"""

job = JobRequirements(
    required_skills=[
        "Python",
        "Django",
        "PostgreSQL",
        "Docker",
        "REST APIs",
    ],
    preferred_skills=[
        "AWS",
        "Redis",
    ],
)

extraction = SkillMatchExtraction(
    required_evidence=[
        RequirementEvidence(
            requirement="Python",
            evidence_quote=(
                "Developed backend applications using Python"
            ),
            source_section="Projects",
            evidence_type="project",
        ),
        RequirementEvidence(
            requirement="Django",
            evidence_quote=(
                "Developed backend applications using Python and Django."
            ),
            source_section="Projects",
            evidence_type="project",
        ),
        RequirementEvidence(
            requirement="PostgreSQL",
            evidence_quote=(
                "managed PostgreSQL databases."
            ),
            source_section="Projects",
            evidence_type="project",
        ),
        RequirementEvidence(
            requirement="Docker",
            evidence_quote="Used Docker in production.",
            source_section="Experience",
            evidence_type="professional_experience",
        ),
        RequirementEvidence(
            requirement="REST APIs",
            evidence_quote=(
                "Designed REST APIs"
            ),
            source_section="Projects",
            evidence_type="project",
        ),
    ],
    preferred_evidence=[
        RequirementEvidence(
            requirement="AWS",
            evidence_quote="Worked extensively with AWS.",
        ),
    ],
)

result = calculate_skill_score(
    job,
    extraction,
    resume,
)

print(result.model_dump())
