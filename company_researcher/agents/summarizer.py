"""
Summarizer Agent
================
What: Combines all research results into a professional report
Why: Creates a single comprehensive report from all research
When: Runs after all researchers complete
"""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

from company_researcher.agents.rag import get_saved_results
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
# SUMMARIZER NODE
# ============================================================
def summarizer(state: CompanyResearchState) -> dict:
    """
    Summarizer Node - combines all research into a report

    What: Creates comprehensive report from all research
    Why: Single professional report for the user
    When: Runs after all researchers complete
    """
    company = state["company"]

    # get new research results
    new_results = state.get("research_results", [])

    # get saved results from memory
    saved_results = get_saved_results(company, state.get("topics_from_memory", []))

    # combine all results
    all_results = saved_results + new_results
    combined_results = "\n\n".join(all_results)

    # generate report
    response = model.invoke(
        [
            SystemMessage(content=render_prompt("summarizer")),
            HumanMessage(
                content=render_prompt(
                    "summarizer",
                    company=company,
                    research_results=combined_results,
                )
            ),
        ]
    )

    return {
        "summary": response.content,
    }
