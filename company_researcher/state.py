"""
Company Researcher State
========================
What: Shared state that flows through all agents
Why: All agents read from and write to this state
When: Defined first before building any agents
"""

import operator
from typing import Annotated

from typing_extensions import TypedDict


class CompanyResearchState(TypedDict):
    company: str  # "Tesla" ← user input
    topics: list[str]  # ["news", "financials", "products", "competitors"]
    topics_to_research: list[str]  # topics not found in memory
    topics_from_memory: list[str]  # topics found in memory
    research_results: Annotated[list[str], operator.add]
    summary: str
    feedback: str  # reflector feedback
    retry_count: int  # how many times retried
    is_good: bool  # True = save to memory, False = retry
