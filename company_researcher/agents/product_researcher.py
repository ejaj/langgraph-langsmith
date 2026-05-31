"""
Product Researcher Agent
========================
What: Researches products and services of a company using Tavily
Why: Gets real product information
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
# PRODUCT RESEARCHER NODE
# ============================================================
def product_researcher(state: CompanyResearchState) -> dict:
    """
    Product Researcher Node - researches company products

    What: Searches for product information using Tavily
    Why: Gets real product data
    When: Runs in parallel with other researchers
    """
    company = state["company"]

    # search for products
    search_results = search_tool.invoke(f"{company} products services 2025")

    # format search results
    raw_products = "\n".join(
        [
            f"- {r}" if isinstance(r, str) else f"- {r.get('content', r)}"
            for r in search_results
        ]
    )

    # summarize with LLM
    response = model.invoke(
        [
            SystemMessage(content=render_prompt("product_researcher")),
            HumanMessage(
                content=f"""
Company: {company}

Search results:
{raw_products}

Summarize the products and services.
        """
            ),
        ]
    )

    return {
        "research_results": [f"[PRODUCTS]\n{response.content}"],
    }
