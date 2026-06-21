"""
Generator Agent
===============
What: Generates SQL query based on user description
Why: Creates SQL from natural language
When: Runs first and after every failed evaluation
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq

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

MAX_ITERATIONS = 3


# ============================================================
# GENERATOR NODE
# ============================================================
def generator(state: SQLGeneratorState) -> dict:
    """
    Generator Node - writes SQL query

    What: Generates SQL from natural language description
    Why: Converts user request to SQL
    When: Runs first and after every failed evaluation
    """
    description = state["description"]
    schema = state["schema"]
    feedback = state.get("feedback", "")
    iteration = state.get("iteration", 0)

    # add feedback section if we have feedback
    feedback_section = ""
    if feedback:
        feedback_section = f"""
Previous query was incorrect. Here is the feedback:
{feedback}

Please fix the query based on this feedback.
"""

    # generate SQL query
    response = model.invoke(
        [
            SystemMessage(
                content=render_prompt(
                    "generator",
                    schema=schema,
                    description=description,
                    feedback_section=feedback_section,
                )
            ),
        ]
    )

    return {
        "query": response.content,
        "iteration": iteration + 1,
    }
