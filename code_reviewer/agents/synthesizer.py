"""
Synthesizer Agent
=================
What: Combines all reviews into a final report
Why: Creates one comprehensive review from all workers
When: Runs after all workers complete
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
# SYNTHESIZER NODE
# ============================================================
def synthesizer(state: CodeReviewState) -> dict:
    """
    Synthesizer Node - combines all reviews into final report

    What: Creates comprehensive review from all worker outputs
    Why: Single professional report for the user
    When: Runs after all workers complete
    """
    code = state["code"]
    language = state["language"]
    reviews = state["reviews"]

    # combine all reviews
    combined_reviews = "\n\n".join(reviews)

    # generate final report
    response = model.invoke(
        [
            SystemMessage(
                content=render_prompt(
                    "synthesizer",
                    code=code,
                    language=language,
                    reviews=combined_reviews,
                )
            ),
        ]
    )

    return {"final_review": response.content}
