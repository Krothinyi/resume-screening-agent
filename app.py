import uuid
from src.agents import extract_job_roles
from src.workflow import screen, resume_screening
import streamlit as st

from src.document_parser import extract_text
from src.workflow import screen, resume_screening
from src import config


    
st.set_page_config(
    page_title="AI Resume Screening Agent",
    layout="wide"
)

st.title("AI Resume Screening Agent")
st.caption(
    "LangGraph multi-agent pipeline: parsing, skill matching, "
    "experience evaluation, decision synthesis and recruiter review."
)


# --------------------------------------------------
# API key validation
# --------------------------------------------------

key_ok = (
    config.GEMINI_API_KEY
    if config.LLM_PROVIDER == "gemini"
    else config.GROQ_API_KEY
)

if not key_ok:
    st.error(
        "No API key found. Add it to your .env file "
        "and restart the application."
    )
    st.stop()

if "job_options" not in st.session_state:
    st.session_state.job_options = []

if "analyzed_jd" not in st.session_state:
    st.session_state.analyzed_jd = ""

# --------------------------------------------------
# Session state
# --------------------------------------------------

if "screening_results" not in st.session_state:
    st.session_state.screening_results = {}


# --------------------------------------------------
# Input section
# --------------------------------------------------

st.header("Candidate screening")

left, right = st.columns(2)

with left:
    files = st.file_uploader(
        "Upload resume(s)",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True
    )

with right:
    jd = st.text_area(
        "Paste the job description",
        height=220
    )
# --------------------------------------------------
# Job description analysis
# --------------------------------------------------

if st.button("Analyze Job Description"):

    if not jd.strip():
        st.warning("Please enter a job description.")

    else:
        try:
            with st.spinner("Identifying available job roles..."):
                roles = extract_job_roles(jd)

            if not roles:
                st.warning("No job roles could be identified.")

            else:
                st.session_state.job_options = roles
                st.session_state.analyzed_jd = jd.strip()

                st.success(f"Identified {len(roles)} job roles.")

        except Exception as e:
            st.error(f"Job analysis failed: {e}")


# --------------------------------------------------
# Job role selection
# --------------------------------------------------

selected_job = None

if st.session_state.job_options:

    st.subheader("Select Job Role")

    role_index = st.selectbox(
        "Choose the position for candidate screening",
        options=range(len(st.session_state.job_options)),
        format_func=lambda i: st.session_state.job_options[i].title
    )

    selected_job = st.session_state.job_options[role_index]

    with st.expander("View selected role requirements"):

        st.write("**Required skills**")
        st.write(", ".join(selected_job.required_skills) or "None")

        st.write("**Preferred skills**")
        st.write(", ".join(selected_job.preferred_skills) or "None")

        st.write("**Responsibilities**")

        for responsibility in selected_job.responsibilities:
            st.write(f"- {responsibility}")


# --------------------------------------------------
# Start candidate screening
# --------------------------------------------------
# --------------------------------------------------
# Run screening
# --------------------------------------------------

if st.button(
    "Screen candidates",
    type="primary",
    disabled=selected_job is None
):

    if not files:
        st.warning("Upload at least one resume.")
        st.stop()

    if not jd.strip():
        st.warning("Paste a job description.")
        st.stop()

    if jd.strip() != st.session_state.analyzed_jd.strip():
        st.warning("Job description changed. Please analyze it again.")
        st.stop()

    # Start a fresh screening batch.
    st.session_state.screening_results = {}

    progress = st.progress(0.0)

    for i, file in enumerate(files):

        resume_text = extract_text(
            file.name,
            file.getvalue()
        )

        if not resume_text:
            st.warning(f"Could not read {file.name}")
            progress.progress((i + 1) / len(files))
            continue

        thread_id = f"candidate_{uuid.uuid4().hex}"

        with st.spinner(f"Screening {file.name}..."):

            try:
                state = screen(
                    resume_text=resume_text,
                    job_text=jd,
                    thread_id=thread_id,
                    selected_job=selected_job
                )

                st.session_state.screening_results[thread_id] = {
                    "name": file.name,
                    "thread_id": thread_id,
                    "state": state,
                }

            except Exception as e:
                st.error(f"Error screening {file.name}: {e}")

        progress.progress((i + 1) / len(files))


# --------------------------------------------------
# Display screening results
# --------------------------------------------------

if st.session_state.screening_results:

    candidates = list(
        st.session_state.screening_results.values()
    )

    # Sort candidates by match score.
    candidates.sort(
        key=lambda item: item["state"]["decision"].match_score,
        reverse=True
    )

    # Ranking table.
    if len(candidates) > 1:

        st.header("Candidate ranking")

        ranking = []

        for rank, candidate in enumerate(candidates, start=1):

            decision = candidate["state"]["decision"]

            ranking.append({
                "Rank": rank,
                "Candidate": candidate["name"],
                "Score": f"{decision.match_score:.0%}",
                "Recommendation": decision.recommendation,
                "Review required": (
                    "Yes" if decision.requires_human else "No"
                )
            })

        st.table(ranking)


    # --------------------------------------------------
    # Individual candidate details
    # --------------------------------------------------

    st.header("Screening details")

    for candidate in candidates:

        name = candidate["name"]
        thread_id = candidate["thread_id"]
        state = candidate["state"]

        decision = state["decision"]

        with st.expander(
            f"{name} | {decision.match_score:.0%} | "
            f"{decision.recommendation}",
            expanded=len(candidates) == 1
        ):

            # Score metrics.
            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Match score",
                f"{decision.match_score:.0%}"
            )

            c2.metric(
                "Confidence",
                f"{decision.confidence:.0%}"
            )

            c3.metric(
                "Human review",
                "Required" if decision.requires_human else "Not required"
            )


            # Decision explanation.
            st.markdown("### Decision explanation")
            st.write(decision.reasoning_summary)


            # Skill and experience breakdown.
            sb = decision.skill_breakdown
            eb = decision.experience_breakdown

            a, b = st.columns(2)

            with a:

                st.markdown("### Skills")

                st.markdown("**Matched required skills**")
                st.write(
                    ", ".join(sb.get("matched_required", []))
                    or "None"
                )

                st.markdown("**Missing required skills**")
                st.write(
                    ", ".join(sb.get("missing_required", []))
                    or "None"
                )

                st.markdown("**Skill score**")
                st.write(
                    f"{sb.get('skill_score', 0):.0%}"
                )

            with b:

                st.markdown("### Experience")

                st.markdown("**Total experience**")
                st.write(
                    f"{eb.get('total_years', 0)} years"
                )

                st.markdown("**Relevant experience**")
                st.write(
                    f"{eb.get('relevant_years', 0)} years"
                )

                st.markdown("**Experience score**")
                st.write(
                    f"{eb.get('experience_score', 0):.0%}"
                )

                st.markdown("**Experience gaps**")

                for gap in eb.get("gaps", []):
                    st.write(f"- {gap}")


            # --------------------------------------------------
            # Recruiter review section
            # --------------------------------------------------

            interrupts = state.get("__interrupt__", [])

            if interrupts:

                st.divider()

                st.subheader("Recruiter review required")

                st.warning(
                    "The LangGraph workflow is paused and waiting "
                    "for a recruiter decision."
                )

                # Display the interrupt payload.
                interrupt_item = interrupts[0]

                payload = (
                    interrupt_item.value
                    if hasattr(interrupt_item, "value")
                    else interrupt_item
                )

                with st.expander("Review information", expanded=True):
                    st.json(payload)

                st.markdown("### Recruiter decision")

                with st.form(key=f"review_form_{thread_id}"):

                    notes = st.text_area(
                        "Review notes",
                        placeholder="Explain your decision...",
                        key=f"notes_{thread_id}"
                    )

                    approve_col, reject_col = st.columns(2)

                    with approve_col:
                        approve = st.form_submit_button(
                            "Approve candidate",
                            type="primary",
                            use_container_width=True
                        )

                    with reject_col:
                        reject = st.form_submit_button(
                            "Reject candidate",
                            use_container_width=True
                        )


                    if approve or reject:

                        approved = approve

                        with st.spinner(
                            "Resuming LangGraph workflow..."
                        ):

                            try:

                                final_state = resume_screening(
                                    thread_id=thread_id,
                                    approved=approved,
                                    notes=notes
                                )

                                # Save the resumed state.
                                candidate["state"] = final_state

                                st.session_state.screening_results[
                                    thread_id
                                ] = candidate

                                st.success(
                                    "Recruiter decision submitted successfully."
                                )

                                st.rerun()

                            except Exception as e:
                                st.error(
                                    f"Could not resume workflow: {e}"
                                )


            # --------------------------------------------------
            # Final recruiter decision
            # --------------------------------------------------

            elif state.get("workflow_status") in (
                "approved",
                "rejected"
            ):

                st.divider()
                st.subheader("Recruiter decision")

                if state["workflow_status"] == "approved":
                    st.success("Candidate approved by recruiter.")
                else:
                    st.error("Candidate rejected by recruiter.")

                st.write(
                    "**Review notes:**",
                    state.get("review_notes", "No notes provided.")
                )


            elif state.get("workflow_status") == "completed":

                st.success(
                    "Automatic screening completed. "
                    "Recruiter review was not required."
                )


            # Raw decision JSON.
            with st.expander("Raw decision JSON"):
                st.json(decision.model_dump())
