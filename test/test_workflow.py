
from src.workflow import screen, resume_screening

resume_text = """
Python Developer with 3 years of experience.
Skills: Python, SQL, FastAPI.
"""

job_text = """
Python Developer required.
Skills: Python, SQL, FastAPI.
Minimum experience: 2 years.
"""

# Start screening
result = screen(
    resume_text,
    job_text,
    thread_id="candidate_101"
)

print("\nInitial screening result:")
print(result.get("decision"))

# Check whether execution paused
if "__interrupt__" in result:

    print("\nWorkflow paused!")
    print("Recruiter review required.")

    print("\nInterrupt information:")
    print(result["__interrupt__"])

    # Simulate recruiter approval
    final_result = resume_screening(
        thread_id="candidate_101",
        approved=True,
        notes="Reviewed candidate. Approved for next interview round."
    )

    print("\nAfter recruiter review:")
    print("Workflow status:", final_result["workflow_status"])
    print("Review notes:", final_result["review_notes"])

else:
    print("\nWorkflow completed automatically.")
    print("Status:", result["workflow_status"])
