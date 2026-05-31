"""
Reflector Agent (LLM Judge)
============================
What: Evaluates quality of research report
Why: Ensures report is complete, accurate and well structured
When: Runs after summarizer - decides to save or retry
"""

import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from company_researcher.agents.rag import save_research
from company_researcher.prompts.render_prompts import render_prompt
from company_researcher.state import CompanyResearchState

# ============================================================
# SETUP MODEL
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)

MAX_RETRIES = 3


# ============================================================
# REFLECTOR NODE
# ============================================================
def reflector(state: CompanyResearchState) -> dict:
    """
    Reflector Node - LLM judge that evaluates report quality

    What: Evaluates if report is good enough
    Why: Ensures quality before saving to memory
    When: Runs after summarizer
    """
    company = state["company"]
    summary = state["summary"]
    retry_count = state.get("retry_count", 0)

    # max retries reached - force save
    if retry_count >= MAX_RETRIES:
        _save_all_results(state)
        return {
            "is_good": True,
            "feedback": "Max retries reached - saving as is",
        }

    # ask LLM to evaluate
    response = model.invoke(
        [
            SystemMessage(content=render_prompt("reflector")),
            HumanMessage(
                content=render_prompt(
                    "reflector",
                    company=company,
                    summary=summary,
                )
            ),
        ]
    )

    # parse verdict
    result = json.loads(response.content)
    verdict = result.get("verdict", "retry")
    feedback = result.get("feedback", "")

    is_good = verdict == "good"

    # save to memory if good
    if is_good:
        _save_all_results(state)

    return {
        "is_good": is_good,
        "feedback": feedback,
        "retry_count": retry_count + 1,
    }


# ============================================================
# HELPER - SAVE ALL RESULTS TO MEMORY
# ============================================================
def _save_all_results(state: CompanyResearchState) -> None:
    """Save all research results to RAG memory"""
    company = state["company"]
    topics = state.get("topics_to_research", [])
    results = state.get("research_results", [])

    for topic, result in zip(topics, results):
        save_research(company, topic, result)
