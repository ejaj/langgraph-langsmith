from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

from company_researcher.prompts.render_prompts import render_prompt
from company_researcher.state import CompanyResearchState

model = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
search_tool = TavilySearch(max_results=5)


def financial_researcher(state: CompanyResearchState) -> dict:
    company = state["company"]

    # use Tavily instead of yfinance
    search_results = search_tool.invoke(
        f"{company} financial performance revenue profit 2025"
    )

    raw_financials = "\n".join(
        [
            f"- {r}" if isinstance(r, str) else f"- {r.get('content', str(r))}"
            for r in search_results
        ]
    )

    response = model.invoke(
        [
            SystemMessage(content=render_prompt("financial_researcher")),
            HumanMessage(
                content=f"""
Company: {company}

Search results:
{raw_financials}

Analyze and summarize the financial performance.
        """
            ),
        ]
    )

    return {
        "research_results": [f"[FINANCIALS]\n{response.content}"],
    }
