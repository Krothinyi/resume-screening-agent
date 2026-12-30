from src.agents import evaluate_role_relevance
from src.models import WorkExperience, JobRequirements

role = WorkExperience(
    designation="Software Engineer",
    responsibilities=[
        "Developed backend APIs using Python",
        "Designed PostgreSQL database schemas",
        "Managed employee attendance records"
    ],
    technologies=["Python", "PostgreSQL"]
)

job = JobRequirements(
    title="Backend Developer",
    required_skills=["Python", "Django", "REST APIs"],
    preferred_skills=["PostgreSQL"],
    responsibilities=[
        "Develop and maintain backend REST APIs",
        "Design and optimize relational databases"
    ],
    min_years_experience=3
)

result = evaluate_role_relevance(role, job)

print("Status:", result[0])
print("Matched:", result[1])
print("Unmatched:", result[2])