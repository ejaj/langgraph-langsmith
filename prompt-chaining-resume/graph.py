from langgraph.graph import END, START, StateGraph
from nodes import (
    analyze_job,
    check_quality,
    draft_resume,
    polish_resume,
    quality_gate,
    tailor_resume,
)
from state import State

workflow = StateGraph(State)

# Add nodes
workflow.add_node("analyze_job", analyze_job)
workflow.add_node("draft_resume", draft_resume)
workflow.add_node("tailor_resume", tailor_resume)
workflow.add_node("check_quality", check_quality)
workflow.add_node("polish_resume", polish_resume)

# Fixed edges
workflow.add_edge(START, "analyze_job")
workflow.add_edge("analyze_job", "draft_resume")
workflow.add_edge("draft_resume", "tailor_resume")
workflow.add_edge("tailor_resume", "check_quality")
workflow.add_edge("polish_resume", END)

# Gate — conditional edge
workflow.add_conditional_edges(
    "check_quality",
    quality_gate,
    {
        "Pass": "polish_resume",
        "Fail": "tailor_resume",
    },
)

app = workflow.compile()
