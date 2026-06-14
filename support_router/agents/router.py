"""
Router Agent
============
What: Classifies customer message into a category
Why: Routes to the right support agent
When: First agent to run in the graph
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from typing_extensions import Literal

from support_router.prompts.render_prompts import render_prompt
from support_router.state import SupportState

# ============================================================
# SETUP MODEL
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)


# ============================================================
# STRUCTURED OUTPUT SCHEMA
# ============================================================
class Route(BaseModel):
    """Schema for routing decision"""

    category: Literal["billing", "technical", "general"] = Field(
        description="The category of the customer message"
    )


# Augment LLM with structured output
router_llm = model.with_structured_output(Route)


# ============================================================
# ROUTER NODE
# ============================================================
def router(state: SupportState) -> dict:
    """
    Router Node - classifies customer message

    What: Decides which support agent to use
    Why: Routes to the right specialist
    When: Runs first in the graph
    """
    message = state["message"]

    # ask LLM to classify with variables filled
    decision = router_llm.invoke(
        [
            SystemMessage(content=render_prompt("router", message=message)),
        ]
    )

    return {"category": decision.category}
