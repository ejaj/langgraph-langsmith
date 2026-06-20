"""
Orchestrator Agent
==================
What: Analyzes code and decides which review tasks are needed
Why: Dynamically decides what to review based on code
When: First agent to run in the graph
"""

import json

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
# ORCHESTRATOR NODE
# ============================================================
def orchestrator(state: CodeReviewState) -> dict:
    """
    Orchestrator Node - decides which review tasks are needed

    What: Analyzes code and decides review areas dynamically
    Why: Different code needs different reviews
    When: Runs first in the graph
    """
    code = state["code"]
    language = state["language"]

    # ask LLM to decide review tasks
    response = model.invoke(
        [
            SystemMessage(
                content=render_prompt(
                    "orchestrator",
                    code=code,
                    language=language,
                )
            ),
        ]
    )

    # parse review tasks from response
    review_tasks = json.loads(response.content)

    return {"review_tasks": review_tasks}
