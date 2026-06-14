"""
Technical Agent
===============
What: Handles technical issues
Why: Specialized agent for technical support
When: Runs when router decides category is "technical"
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
# TECHNICAL NODE
# ============================================================
def technical(state: SupportState) -> dict:
    """
    Technical Node - handles technical issues

    What: Responds to technical questions
    Why: Specialized technical support
    When: Runs when category is "technical"
    """
    message = state["message"]

    response = model.invoke(
        [
            SystemMessage(content=render_prompt("technical", message=message)),
        ]
    )

    return {"response": response.content}
