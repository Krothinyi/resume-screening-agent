import streamlit as st
from src.document_parser import extract_text
from src.workflow import screen
from src import config

st.set_page_config(page_title="AI Resume Screening Agent", page_icon="🤖", layout="wide")
st.title("🤖 AI Resume Screening Agent")
st.caption("LangGraph multi-agent pipeline: parse, extract skills, match, score, explain.")

key_ok = config.GEMINI_API_KEY if config.LLM_PROVIDER == "gemini" else config.GROQ_API_KEY
if not key_ok:
    st.error("No API key found. Add it to your .env file (or Streamlit secrets) and restart.")
    st.stop()

left, right = st.columns(2)
with left:
    files = st.file_uploader("Upload resume(s)", type=["pdf", "docx", "txt"], accept_multiple_files=True)
with right:
    jd = st.text_area("Paste the job description", height=220)

if st.button("Screen candidates", type="primary"):
    if not files or not jd.strip():
        st.warning("Upload at least one resume and paste a job description.")
        st.stop()

    results = []
    bar = st.progress(0.0)
    for i, f in enumerate(files):
        text = extract_text(f.name, f.getvalue())
        if not text:
            st.warning(f"Could not read text from {f.name}")
            continue
        with st.spinner(f"Agents are reviewing {f.name}..."):
            try:
                state = screen(text, jd)
                results.append((f.name, state))
            except Exception as e:
                st.error(f"{f.name}: {e}")
        bar.progress((i + 1) / len(files))

    results.sort(key=lambda r: r[1]["decision"].match_score, reverse=True)

    if len(results) > 1:
        st.subheader("Ranking")
        st.table([
            {"Rank": n + 1, "Candidate": name,
             "Score": f"{s['decision'].match_score:.0%}",
             "Recommendation": s["decision"].recommendation}
            for n, (name, s) in enumerate(results)
        ])

    for name, s in results:
        d = s["decision"]
        with st.expander(f"{name}  -  {d.match_score:.0%}  -  {d.recommendation}", expanded=len(results) == 1):
            c1, c2, c3 = st.columns(3)
            c1.metric("Match score", f"{d.match_score:.0%}")
            c2.metric("Confidence", f"{d.confidence:.0%}")
            c3.metric("Human review", "Yes" if d.requires_human else "No")
            st.markdown("**Why this decision**")
            st.write(d.reasoning_summary)

            sb, eb = d.skill_breakdown, d.experience_breakdown
            a, b = st.columns(2)
            with a:
                st.markdown("**Skills matched**")
                st.write(", ".join(sb.get("matched_required", [])) or "None")
                st.markdown("**Skills missing**")
                st.write(", ".join(sb.get("missing_required", [])) or "None")
            with b:
                st.markdown("**Experience strengths**")
                for x in eb.get("strengths", []):
                    st.write(f"- {x}")
                st.markdown("**Experience gaps**")
                for x in eb.get("gaps", []):
                    st.write(f"- {x}")
            with st.expander("Raw JSON"):
                st.json(d.model_dump())
