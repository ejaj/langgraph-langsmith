"""
Code Reviewer Graph
===================
What: Connects all agents into a complete workflow
Why: Defines the flow between agents
When: Entry point for langgraph.json
"""

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

from code_reviewer.agents.orchestrator import orchestrator
from code_reviewer.agents.synthesizer import synthesizer
from code_reviewer.agents.worker import worker
from code_reviewer.state import CodeReviewState


# ============================================================
# ROUTING FUNCTION
# ============================================================
def route_to_workers(state: CodeReviewState) -> list[Send]:
    """
    Router - sends each review task to a worker in parallel

    What: Creates a Send for each review task
    Why: Runs all workers in parallel
    When: Runs after orchestrator
    """
    return [Send("worker", {**state, "task": task}) for task in state["review_tasks"]]


# ============================================================
# BUILD GRAPH
# ============================================================
builder = StateGraph(CodeReviewState)

# add nodes
builder.add_node("orchestrator", orchestrator)
builder.add_node("worker", worker)
builder.add_node("synthesizer", synthesizer)

# add edges
builder.add_edge(START, "orchestrator")

# orchestrator → workers (parallel!)
builder.add_conditional_edges(
    "orchestrator",
    route_to_workers,
    ["worker"],
)

# all workers → synthesizer
builder.add_edge("worker", "synthesizer")

# synthesizer → END
builder.add_edge("synthesizer", END)

# compile
agent = builder.compile()
