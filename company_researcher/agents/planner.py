"""
Planner Agent
=============
What: Breaks company research request into specific topics
Why: Organizes research into structured topics
When: First agent to run in the graph
"""

import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from company_researcher.agents.rag import check_topics
from company_researcher.prompts.render_prompts import render_prompt
from company_researcher.state import CompanyResearchState

# ============================================================
# SETUP MODEL
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)


# ============================================================
# PLANNER NODE
# ============================================================
def planner(state: CompanyResearchState) -> dict:
    """
    Planner Node - breaks company into research topics

    What: Decides what topics to research
    Why: Organizes research into structured topics
    When: Runs first in the graph
    """
    company = state["company"]

    # get topics from LLM
    response = model.invoke(
        [
            SystemMessage(content=render_prompt("planner")),
            HumanMessage(content=f"Create research topics for: {company}"),
        ]
    )

    # parse topics from response
    topics = json.loads(response.content)

    # check which topics are already in memory
    topics_from_memory, topics_to_research = check_topics(company, topics)

    return {
        "topics": topics,
        "topics_from_memory": topics_from_memory,
        "topics_to_research": topics_to_research,
    }
