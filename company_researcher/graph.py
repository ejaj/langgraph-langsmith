"""
Company Researcher Graph
========================
What: Connects all agents into a complete workflow
Why: Defines the flow between agents
When: Entry point for langgraph.json
"""

from typing import Literal

from langgraph.graph import START, StateGraph
from langgraph.types import Send

from company_researcher.agents.competitor_researcher import competitor_researcher
from company_researcher.agents.financial_researcher import financial_researcher
from company_researcher.agents.news_researcher import news_researcher
from company_researcher.agents.planner import planner
from company_researcher.agents.product_researcher import product_researcher
from company_researcher.agents.reflector import reflector
from company_researcher.agents.summarizer import summarizer
from company_researcher.state import CompanyResearchState


# ============================================================
# ROUTING FUNCTIONS
# ============================================================
def route_research(
    state: CompanyResearchState,
) -> list[Send] | Literal["summarizer"]:
    """
    Router - decides which researchers to run in parallel

    If all topics in memory → go straight to summarizer
    If topics need research → run researchers in parallel
    """
    topics_to_research = state.get("topics_to_research", [])

    # all topics in memory → skip research!
    if not topics_to_research:
        return "summarizer"

    # run researchers in parallel!
    sends = []
    for topic in topics_to_research:
        if topic == "news":
            sends.append(Send("news_researcher", state))
        elif topic == "financials":
            sends.append(Send("financial_researcher", state))
        elif topic == "products":
            sends.append(Send("product_researcher", state))
        elif topic == "competitors":
            sends.append(Send("competitor_researcher", state))

    return sends


def route_after_reflection(
    state: CompanyResearchState,
) -> Literal["planner", "__end__"]:
    """
    Router - decides to retry or end after reflection

    good  → END
    bad   → retry from planner
    """
    if state.get("is_good"):
        return "__end__"
    return "planner"


# ============================================================
# BUILD GRAPH
# ============================================================
builder = StateGraph(CompanyResearchState)

# add nodes
builder.add_node("planner", planner)
builder.add_node("news_researcher", news_researcher)
builder.add_node("financial_researcher", financial_researcher)
builder.add_node("product_researcher", product_researcher)
builder.add_node("competitor_researcher", competitor_researcher)
builder.add_node("summarizer", summarizer)
builder.add_node("reflector", reflector)

# add edges
builder.add_edge(START, "planner")

# parallel research or skip to summarizer
builder.add_conditional_edges(
    "planner",
    route_research,
    [
        "news_researcher",
        "financial_researcher",
        "product_researcher",
        "competitor_researcher",
        "summarizer",
    ],
)

# all researchers go to summarizer
builder.add_edge("news_researcher", "summarizer")
builder.add_edge("financial_researcher", "summarizer")
builder.add_edge("product_researcher", "summarizer")
builder.add_edge("competitor_researcher", "summarizer")

# summarizer goes to reflector
builder.add_edge("summarizer", "reflector")

# reflector decides to retry or end
builder.add_conditional_edges(
    "reflector",
    route_after_reflection,
    ["planner", "__end__"],
)

# compile
agent = builder.compile()
