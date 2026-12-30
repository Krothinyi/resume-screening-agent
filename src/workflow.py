from .models import JobRequirements
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from .models import JobRequirements

from .agents import (
    State,
    resume_parser,
    skill_extractor,
    job_analyzer,
    skills_matcher,
    experience_evaluator,
    decision_synthesizer,
)


# Decide which path to follow
def route_after_decision(state: State) -> str:
    decision = state["decision"]

    if decision.requires_human:
        return "human_review"

    return "complete"


# Actual human-in-the-loop node
def human_review_node(state: State):

    # Pause execution and wait for recruiter input
    recruiter_response = interrupt({
        "message": "Recruiter review required",
        "decision": str(state["decision"]),
        "resume_summary": str(state["profile"]),
        "job_requirements": str(state["job"]),
    })

    # This code executes after the graph resumes
    if recruiter_response["approved"]:
        status = "approved"
    else:
        status = "rejected"

    return {
        "workflow_status": status,
        "review_notes": recruiter_response.get("notes", "")
    }


# Automatic completion node
def screening_complete_node(state: State):
    return {
        "workflow_status": "completed"
    }


def build_graph():

    g = StateGraph(State)

    # Register nodes
    g.add_node("resume_parser", resume_parser)
    g.add_node("skill_extractor", skill_extractor)
    g.add_node("job_analyzer", job_analyzer)
    g.add_node("skills_matcher", skills_matcher)
    g.add_node("experience_evaluator", experience_evaluator)
    g.add_node("decision_synthesizer", decision_synthesizer)

    g.add_node("human_review", human_review_node)
    g.add_node("complete", screening_complete_node)

    # Parallel execution
    g.add_edge(START, "resume_parser")
    g.add_edge(START, "skill_extractor")
    g.add_edge(START, "job_analyzer")

    # Synchronization
    g.add_edge(
        ["skill_extractor", "job_analyzer"],
        "skills_matcher"
    )

    g.add_edge(
        ["resume_parser", "job_analyzer"],
        "experience_evaluator"
    )

    g.add_edge(
        ["skills_matcher", "experience_evaluator"],
        "decision_synthesizer"
    )

    # Conditional routing
    g.add_conditional_edges(
        "decision_synthesizer",
        route_after_decision,
        {
            "human_review": "human_review",
            "complete": "complete"
        }
    )

    g.add_edge("human_review", END)
    g.add_edge("complete", END)

    # Add checkpointing
    serde = JsonPlusSerializer(
    allowed_msgpack_modules=[
        ("src.models", "SkillSet"),
        ("src.models", "ExperienceEval"),
        ("src.models", "SkillMatch"),
        ("src.models", "FinalDecision"),
        ("src.models", "JobRequirements"),
        ("src.models", "ResumeProfile"),
        ]
    )

    memory = MemorySaver(serde=serde)


    

    return g.compile(checkpointer=memory)


_graph = None


def get_graph():
    global _graph

    if _graph is None:
        _graph = build_graph()

    return _graph


# Start screening
def screen(
    resume_text: str,
    job_text: str,
    thread_id: str = "candidate_1",
    selected_job: JobRequirements = None
):
    graph = get_graph()

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "resume_text": resume_text,
        "job_text": job_text
    }

    if selected_job:
        initial_state["job"] = selected_job

    result = graph.invoke(
        initial_state,
        config=config
    )

    return result


# Resume after recruiter review
def resume_screening(
    thread_id: str,
    approved: bool,
    notes: str = ""
):

    graph = get_graph()

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = graph.invoke(
        Command(
            resume={
                "approved": approved,
                "notes": notes
            }
        ),
        config=config
    )

    return result
