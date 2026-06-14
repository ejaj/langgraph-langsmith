"""
Support Router State
====================
What: Shared state that flows through all agents
Why: All agents read from and write to this state
When: Defined first before building any agents
"""

from typing_extensions import TypedDict


class SupportState(TypedDict):
    message: str  # user message e.g. "I can't login"
    category: str  # "billing", "technical", "general"
    response: str  # final response to user
