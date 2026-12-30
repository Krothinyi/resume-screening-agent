
from typing import List, Optional
from pydantic import BaseModel, Field

from typing import List, Optional
from pydantic import BaseModel, Field


class WorkExperience(BaseModel):
    company: Optional[str] = None
    designation: str = ""

    # Preserve original date text for reliable parsing.
    start_date: str = ""
    end_date: str = ""

    responsibilities: List[str] = Field(
        default_factory=list
    )

    technologies: List[str] = Field(
        default_factory=list
    )

    employment_type: str = "Unknown"


class SkillSet(BaseModel):
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)


class JobRequirements(BaseModel):
    title: str = ""
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    min_years_experience: float = Field(0, ge=0)
    responsibilities: List[str] = Field(default_factory=list)

class JobRoleList(BaseModel):
    roles: List[JobRequirements] = Field(default_factory=list)


# Evidence requested from the LLM.
class RequirementEvidence(BaseModel):
    requirement: str
    evidence_quote: str
    source_section: str = "Unknown"
    evidence_type: str = "Unknown"


# LLM output: requirement-to-evidence mapping.
class SkillMatchExtraction(BaseModel):
    required_evidence: List[RequirementEvidence] = Field(
        default_factory=list
    )
    preferred_evidence: List[RequirementEvidence] = Field(
        default_factory=list
    )
    explanation: str = ""


# Verified evidence stored in the final result.
class VerifiedEvidence(BaseModel):
    requirement: str
    evidence_quote: str
    source_section: str
    evidence_type: str

class ResumeProfile(BaseModel):
    name: Optional[str] = None
    summary: str = ""

    # Retained for backward compatibility.
    # Python will calculate actual experience separately.
    total_years_experience: float = Field(0, ge=0)

    education: List[str] = Field(default_factory=list)
    roles: List[str] = Field(default_factory=list)

    # New structured employment history.
    employment_history: List[WorkExperience] = Field(
        default_factory=list
    )


class SkillMatch(BaseModel):
    matched_required: List[str] = Field(default_factory=list)
    missing_required: List[str] = Field(default_factory=list)

    matched_preferred: List[str] = Field(default_factory=list)
    missing_preferred: List[str] = Field(default_factory=list)

    required_score: float = Field(ge=0, le=1)
    preferred_score: float = Field(ge=0, le=1)
    skill_score: float = Field(ge=0, le=1)

    required_evidence: List[VerifiedEvidence] = Field(
        default_factory=list
    )
    preferred_evidence: List[VerifiedEvidence] = Field(
        default_factory=list
    )

    explanation: str = ""

class ResponsibilityMatch(BaseModel):
    resume_responsibility: str
    matched_job_responsibility: str = ""
    is_relevant: bool
    explanation: str = ""


class RoleRelevanceExtraction(BaseModel):
    matches: List[ResponsibilityMatch] = Field(
        default_factory=list
    )

class ExperienceEval(BaseModel):
    total_years: float = Field(ge=0)
    relevant_years: float = Field(ge=0)

    experience_score: float = Field(ge=0, le=1)

    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)

    # Flag incomplete or problematic employment dates.
    requires_review: bool = False
    date_issues: List[str] = Field(default_factory=list)

    explanation: str = ""

class DecisionNarrative(BaseModel):
    reasoning_summary: str
    confidence: float = Field(..., ge=0, le=1)


class FinalDecision(BaseModel):
    match_score: float = Field(ge=0, le=1)
    recommendation: str
    requires_human: bool
    confidence: float = Field(ge=0, le=1)
    reasoning_summary: str
    skill_breakdown: dict = Field(default_factory=dict)
    experience_breakdown: dict = Field(default_factory=dict)
