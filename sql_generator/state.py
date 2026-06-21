"""
SQL Generator State
===================
What: Shared state that flows through all agents
Why: All agents read from and write to this state
When: Defined first before building any agents
"""

from typing_extensions import TypedDict


class SQLGeneratorState(TypedDict):
    description: str  # what user wants e.g. "get all users over 18"
    schema: str  # database schema e.g. "users(id, name, age)"
    query: str  # generated SQL query
    feedback: str  # evaluator feedback if wrong
    is_correct: bool  # True = save, False = retry
    iteration: int  # how many times tried
