"""
Support Router Graph
====================
What: Connects all agents into a complete workflow
Why: Defines the flow between agents
When: Entry point for langgraph.json
"""

from typing import Literal

from langgraph.graph import END, START, StateGraph

from support_router.agents.billing import billing
from support_router.agents.general import general
from support_router.agents.router import router
from support_router.agents.technical import technical
from support_router.state import SupportState


# ============================================================
# ROUTING FUNCTION
# ============================================================
def route_to_agent(
    state: SupportState,
) -> Literal["billing", "technical", "general"]:
    """
    Router - decides which agent to run

    billing   → billing agent
    technical → technical agent
    general   → general agent
    """
    category = state["category"]
    if category == "billing":
        return "billing"
    elif category == "technical":
        return "technical"
    else:
        return "general"


# ============================================================
# BUILD GRAPH
# ============================================================
builder = StateGraph(SupportState)

# add nodes
builder.add_node("router", router)
builder.add_node("billing", billing)
builder.add_node("technical", technical)
builder.add_node("general", general)

# add edges
builder.add_edge(START, "router")

# router decides which agent to run
builder.add_conditional_edges(
    "router",
    route_to_agent,
    {
        "billing": "billing",
        "technical": "technical",
        "general": "general",
    },
)

# all agents go to END
builder.add_edge("billing", END)
builder.add_edge("technical", END)
builder.add_edge("general", END)

# compile
agent = builder.compile()
