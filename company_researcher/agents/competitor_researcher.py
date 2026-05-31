"""
Competitor Researcher Agent
===========================
What: Researches competitors of a company using Tavily
Why: Gets real competitive intelligence
When: Runs in parallel with other researchers
"""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

from company_researcher.prompts.render_prompts import render_prompt
from company_researcher.state import CompanyResearchState

# ============================================================
# SETUP MODEL AND TOOLS
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)

search_tool = TavilySearch(max_results=5)


# ============================================================
# COMPETITOR RESEARCHER NODE
# ============================================================
def competitor_researcher(state: CompanyResearchState) -> dict:
    """
    Competitor Researcher Node - researches company competitors

    What: Searches for competitor information using Tavily
    Why: Gets real competitive intelligence
    When: Runs in parallel with other researchers
    """
    company = state["company"]

    # search for competitors
    search_results = search_tool.invoke(f"{company} competitors market share 2025")

    # format search results
    raw_competitors = "\n".join(
        [
            f"- {r}" if isinstance(r, str) else f"- {r.get('content', r)}"
            for r in search_results
        ]
    )

    # summarize with LLM
    response = model.invoke(
        [
            SystemMessage(content=render_prompt("competitor_researcher")),
            HumanMessage(
                content=f"""
Company: {company}

Search results:
{raw_competitors}

Summarize the competitive landscape.
        """
            ),
        ]
    )

    return {
        "research_results": [f"[COMPETITORS]\n{response.content}"],
    }
