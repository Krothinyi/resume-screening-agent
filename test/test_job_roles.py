from src.agents import extract_job_roles

with open("sample_jd.txt", "r", encoding="utf-8") as file:
    job_text = file.read()

roles = extract_job_roles(job_text)

print("\nExtracted Job Roles:")

for index, role in enumerate(roles, start=1):
    print(f"\nRole {index}: {role.title}")
    print("Required skills:", role.required_skills)
    print("Preferred skills:", role.preferred_skills)
    print("Minimum experience:", role.min_years_experience)
    print("Responsibilities:", role.responsibilities)