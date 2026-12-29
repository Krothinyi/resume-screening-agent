from typing import List, Optional
from pydantic import BaseModel, Field


class ResumeProfile(BaseModel):
    name: Optional[str] = Field(None, description="Candidate name if present")
    summary: str = Field("", description="Two sentence summary of the candidate")
    total_years_experience: float = Field(0, description="Total years of professional experience")
    education: List[str] = Field(default_factory=list)
    roles: List[str] = Field(default_factory=list, description="Past job titles with company")


class SkillSet(BaseModel):
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)


class JobRequirements(BaseModel):
    title: str = ""
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    min_years_experience: float = 0
    responsibilities: List[str] = Field(default_factory=list)


class SkillMatch(BaseModel):
    matched_required: List[str] = Field(default_factory=list)
    missing_required: List[str] = Field(default_factory=list)
    matched_preferred: List[str] = Field(default_factory=list)
    skill_score: float = Field(..., ge=0, le=1)
    explanation: str


class ExperienceEval(BaseModel):
    experience_score: float = Field(..., ge=0, le=1)
    relevant_years: float = 0
    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)
    explanation: str


class DecisionNarrative(BaseModel):
    reasoning_summary: str
    confidence: float = Field(..., ge=0, le=1, description="Your confidence in this assessment")


class FinalDecision(BaseModel):
    match_score: float
    recommendation: str
    requires_human: bool
    confidence: float
    reasoning_summary: str
    skill_breakdown: dict = {}
    experience_breakdown: dict = {}
