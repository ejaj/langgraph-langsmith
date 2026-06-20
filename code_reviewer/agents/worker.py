"""
Worker Agent
============
What: Reviews code for one specific aspect
Why: Specialized review for each area
When: Runs in parallel for each review task
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq

from code_reviewer.prompts.render_prompts import render_prompt
from code_reviewer.state import CodeReviewState

# ============================================================
# SETUP MODEL
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)


# ============================================================
# WORKER NODE
# ============================================================
def worker(state: CodeReviewState) -> dict:
    """
    Worker Node - reviews code for one specific aspect

    What: Reviews code for a specific task
    Why: Specialized review for each area
    When: Runs in parallel for each review task
    """
    code = state["code"]
    language = state["language"]
    task = state["task"]  # current review task

    # review code for this specific task
    response = model.invoke(
        [
            SystemMessage(
                content=render_prompt(
                    "worker",
                    code=code,
                    language=language,
                    task=task,
                )
            ),
        ]
    )

    return {"reviews": [f"## {task.upper()} REVIEW\n{response.content}"]}
