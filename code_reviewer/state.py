"""
Code Reviewer State
===================
What: Shared state that flows through all agents
Why: All agents read from and write to this state
When: Defined first before building any agents
"""

import operator
from typing import Annotated

from typing_extensions import TypedDict


class CodeReviewState(TypedDict):
    code: str
    language: str
    review_tasks: list[str]
    task: str
    reviews: Annotated[list[str], operator.add]
    final_review: str
