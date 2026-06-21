"""
SQL Generator Graph
===================
What: Connects all agents into a complete workflow
Why: Defines the flow between agents
When: Entry point for langgraph.json
"""

from typing import Literal

from langgraph.graph import START, StateGraph

from sql_generator.agents.evaluator import evaluator
from sql_generator.agents.generator import generator
from sql_generator.state import SQLGeneratorState

MAX_ITERATIONS = 3


# ============================================================
# ROUTING FUNCTION
# ============================================================
def route_after_evaluation(
    state: SQLGeneratorState,
) -> Literal["generator", "__end__"]:
    """
    Router - decides to retry or end after evaluation

    correct → END
    incorrect → retry generator
    max iterations → END (force stop)
    """
    # force stop if max iterations reached
    if state.get("iteration", 0) >= MAX_ITERATIONS:
        return "__end__"

    if state.get("is_correct"):
        return "__end__"

    return "generator"


# ============================================================
# BUILD GRAPH
# ============================================================
builder = StateGraph(SQLGeneratorState)

# add nodes
builder.add_node("generator", generator)
builder.add_node("evaluator", evaluator)

# add edges
builder.add_edge(START, "generator")
builder.add_edge("generator", "evaluator")

# evaluator decides to retry or end
builder.add_conditional_edges(
    "evaluator",
    route_after_evaluation,
    ["generator", "__end__"],
)

# compile
agent = builder.compile()
