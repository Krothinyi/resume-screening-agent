
from src.agents import calculate_experience_score
from src.models import (
    JobRequirements,
    ResumeProfile,
    WorkExperience,
)

profile = ResumeProfile(
    employment_history=[
        WorkExperience(
            company="Company A",
            designation="Backend Developer",
            start_date="Jan 2021",
            end_date="Dec 2023",
            technologies=["Python", "Django"],
            responsibilities=[
                "Developed Python backend applications"
            ],
            employment_type="Full-time",
        ),
        WorkExperience(
            company="Company B",
            designation="Software Engineer",
            start_date="Jan 2023",
            end_date="Dec 2024",
            technologies=["Python", "PostgreSQL"],
            responsibilities=[
                "Developed backend services"
            ],
            employment_type="Full-time",
        ),
        WorkExperience(
            company="Company C",
            designation="Web Developer",
            start_date="Jan 2025",
            end_date="Dec 2025",
            technologies=["HTML", "CSS"],
            responsibilities=[
                "Developed frontend websites"
            ],
            employment_type="Full-time",
        ),
    ]
)

job = JobRequirements(
    title="Python Backend Developer",
    min_years_experience=3,
    required_skills=[
        "Python",
        "Django",
        "REST API",
    ],
    preferred_skills=[
        "PostgreSQL",
    ],
)

result = calculate_experience_score(profile, job)

print(result.model_dump())
