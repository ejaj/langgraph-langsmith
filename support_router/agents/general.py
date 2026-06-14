"""
General Agent
=============
What: Handles general questions
Why: Specialized agent for general support
When: Runs when router decides category is "general"
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq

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
# GENERAL NODE
# ============================================================
def general(state: SupportState) -> dict:
    """
    General Node - handles general questions

    What: Responds to general questions
    Why: Specialized general support
    When: Runs when category is "general"
    """
    message = state["message"]

    response = model.invoke(
        [
            SystemMessage(content=render_prompt("general", message=message)),
        ]
    )

    return {"response": response.content}
