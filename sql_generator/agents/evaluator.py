"""
Evaluator Agent
===============
What: Evaluates if SQL query is correct
Why: Ensures query is correct before returning to user
When: Runs after every generator call
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from typing_extensions import Literal

from sql_generator.config import Config
from sql_generator.prompts.render_prompts import render_prompt
from sql_generator.state import SQLGeneratorState

# ============================================================
# SETUP MODEL
# ============================================================
config = Config()

model = ChatGroq(
    model=config.model,
    temperature=config.temperature,
)


# ============================================================
# STRUCTURED OUTPUT SCHEMA
# ============================================================
class Evaluation(BaseModel):
    """Schema for evaluation result"""

    verdict: Literal["correct", "incorrect"] = Field(
        description="Whether the SQL query is correct or not"
    )
    feedback: str = Field(
        description="Detailed feedback if incorrect, empty string if correct"
    )


# Augment LLM with structured output
evaluator_llm = model.with_structured_output(Evaluation)


# ============================================================
# EVALUATOR NODE
# ============================================================
def evaluator(state: SQLGeneratorState) -> dict:
    """
    Evaluator Node - checks if SQL query is correct

    What: Evaluates query correctness
    Why: Ensures quality before returning to user
    When: Runs after every generator call
    """
    description = state["description"]
    schema = state["schema"]
    query = state["query"]

    # evaluate the query
    result = evaluator_llm.invoke(
        [
            SystemMessage(
                content=render_prompt(
                    "evaluator",
                    schema=schema,
                    description=description,
                    query=query,
                )
            ),
        ]
    )

    return {
        "is_correct": result.verdict == "correct",
        "feedback": result.feedback,
    }
