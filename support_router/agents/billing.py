"""
Billing Agent
=============
What: Handles billing and payment issues
Why: Specialized agent for billing support
When: Runs when router decides category is "billing"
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
# BILLING NODE
# ============================================================
def billing(state: SupportState) -> dict:
    """
    Billing Node - handles billing issues

    What: Responds to billing and payment questions
    Why: Specialized billing support
    When: Runs when category is "billing"
    """
    message = state["message"]

    response = model.invoke(
        [
            SystemMessage(content=render_prompt("billing", message=message)),
        ]
    )

    return {"response": response.content}
