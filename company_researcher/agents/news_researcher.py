"""
News Researcher Agent
=====================
What: Researches latest news about a company using Tavily
Why: Gets real-time news data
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
# NEWS RESEARCHER NODE
# ============================================================
def news_researcher(state: CompanyResearchState) -> dict:
    """
    News Researcher Node - finds latest company news

    What: Searches for latest news using Tavily
    Why: Gets real-time news data
    When: Runs in parallel with other researchers
    """
    company = state["company"]

    # search for news
    search_results = search_tool.invoke(f"{company} latest news 2025")

    # format search results
    raw_news = "\n".join(
        [
            f"- {r}" if isinstance(r, str) else f"- {r.get('content', r)}"
            for r in search_results
        ]
    )

    # summarize with LLM
    response = model.invoke(
        [
            SystemMessage(content=render_prompt("news_researcher")),
            HumanMessage(
                content=f"""
Company: {company}

Search results:
{raw_news}

Summarize the latest news.
        """
            ),
        ]
    )

    return {
        "research_results": [f"[NEWS]\n{response.content}"],
    }
