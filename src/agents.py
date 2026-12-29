from typing import TypedDict, Optional
from . import config
from .llm import structured
from .models import (
    ResumeProfile, SkillSet, JobRequirements, SkillMatch,
    ExperienceEval, DecisionNarrative, FinalDecision,
)


class State(TypedDict, total=False):
    resume_text: str
    job_text: str
    profile: ResumeProfile
    skills: SkillSet
    job: JobRequirements
    skill_match: SkillMatch
    experience: ExperienceEval
    decision: FinalDecision


def resume_parser(state: State):
    profile = structured(
        ResumeProfile,
        "You are an expert resume parser. Extract only facts present in the resume. Never invent details.",
        state["resume_text"][:12000],
    )
    return {"profile": profile}


def skill_extractor(state: State):
    skills = structured(
        SkillSet,
        "Extract every skill the candidate demonstrates. Use short canonical names, for example 'Python', 'PostgreSQL'.",
        state["resume_text"][:12000],
    )
    return {"skills": skills}


def job_analyzer(state: State):
    job = structured(
        JobRequirements,
        "Analyze this job description. Separate must-have skills from nice-to-have skills. Use short canonical skill names.",
        state["job_text"][:8000],
    )
    return {"job": job}


def skills_matcher(state: State):
    job, skills = state["job"], state["skills"]
    cand = skills.technical_skills + skills.tools + skills.soft_skills
    prompt = (
        f"REQUIRED SKILLS: {job.required_skills}\n"
        f"PREFERRED SKILLS: {job.preferred_skills}\n"
        f"CANDIDATE SKILLS: {cand}\n\n"
        "Match semantically (for example 'Postgres' equals 'PostgreSQL'). "
        "skill_score is 0 to 1, weighting required skills about 80% and preferred about 20%. "
        "Explain which skills matched and which are missing."
    )
    match = structured(SkillMatch, "You are a strict, fair technical recruiter.", prompt)
    return {"skill_match": match}


def experience_evaluator(state: State):
    job, profile = state["job"], state["profile"]
    prompt = (
        f"JOB TITLE: {job.title}\n"
        f"MINIMUM YEARS: {job.min_years_experience}\n"
        f"RESPONSIBILITIES: {job.responsibilities}\n\n"
        f"CANDIDATE SUMMARY: {profile.summary}\n"
        f"TOTAL YEARS: {profile.total_years_experience}\n"
        f"ROLES: {profile.roles}\n"
        f"EDUCATION: {profile.education}\n\n"
        "Score how relevant and sufficient the experience is (0 to 1). List strengths and gaps."
    )
    exp = structured(ExperienceEval, "You are a strict, fair hiring manager.", prompt)
    return {"experience": exp}


def decision_synthesizer(state: State):
    sm, ex, job = state["skill_match"], state["experience"], state["job"]
    score = round(config.SKILL_WEIGHT * sm.skill_score + config.EXPERIENCE_WEIGHT * ex.experience_score, 2)

    prompt = (
        f"ROLE: {job.title}\nFINAL SCORE: {score}\n\n"
        f"SKILLS: {sm.explanation}\nMissing required: {sm.missing_required}\n\n"
        f"EXPERIENCE: {ex.explanation}\nStrengths: {ex.strengths}\nGaps: {ex.gaps}\n\n"
        "Write a concise 3 to 4 sentence reasoning summary a recruiter can act on, "
        "and give your confidence (0 to 1) in this assessment."
    )
    narrative = structured(DecisionNarrative, "You explain hiring recommendations clearly and honestly.", prompt)

    if score >= config.AMBIGUOUS_HIGH:
        rec = "Proceed to interview"
    elif score >= config.AMBIGUOUS_LOW:
        rec = "Borderline - recruiter review recommended"
    else:
        rec = "Do not proceed"

    requires_human = (
        narrative.confidence < config.CONFIDENCE_THRESHOLD_LOW
        or config.AMBIGUOUS_LOW <= score < config.AMBIGUOUS_HIGH
    )

    decision = FinalDecision(
        match_score=score,
        recommendation=rec,
        requires_human=requires_human,
        confidence=narrative.confidence,
        reasoning_summary=narrative.reasoning_summary,
        skill_breakdown=sm.model_dump(),
        experience_breakdown=ex.model_dump(),
    )
    return {"decision": decision}
