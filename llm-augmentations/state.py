from typing import TypedDict

from langchain_core.messages import BaseMessage


class State(TypedDict):
    question: str
    messages: list[BaseMessage]
    search_query: str
    justification: str
    retrieved_docs: str
    answer: str
