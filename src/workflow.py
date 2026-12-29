from langgraph.graph import StateGraph, START, END
from .agents import (
    State, resume_parser, skill_extractor, job_analyzer,
    skills_matcher, experience_evaluator, decision_synthesizer,
)


def build_graph():
    g = StateGraph(State)
    g.add_node("resume_parser", resume_parser)
    g.add_node("skill_extractor", skill_extractor)
    g.add_node("job_analyzer", job_analyzer)
    g.add_node("skills_matcher", skills_matcher)
    g.add_node("experience_evaluator", experience_evaluator)
    g.add_node("decision_synthesizer", decision_synthesizer)

    g.add_edge(START, "resume_parser")
    g.add_edge(START, "skill_extractor")
    g.add_edge(START, "job_analyzer")

    g.add_edge(["skill_extractor", "job_analyzer"], "skills_matcher")
    g.add_edge(["resume_parser", "job_analyzer"], "experience_evaluator")
    g.add_edge(["skills_matcher", "experience_evaluator"], "decision_synthesizer")
    g.add_edge("decision_synthesizer", END)
    return g.compile()


_graph = None


def screen(resume_text: str, job_text: str):
    global _graph
    if _graph is None:
        _graph = build_graph()
    result = _graph.invoke({"resume_text": resume_text, "job_text": job_text})
    return result
