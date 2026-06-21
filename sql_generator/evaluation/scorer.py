"""
SQL Generator Scorer
====================
What: Scorers for SQL generator evaluation
Why: Measure query quality from different angles
When: Used by experiment.py to score results

Scorers:
    Deterministic (no LLM):
        1. is_valid_sql      - checks if output is valid SQL
        2. contains_keywords - checks if query has expected keywords
        3. contains_tables   - checks if query uses correct tables
        4. combined_score    - combines deterministic scorers

    LLM-as-Judge:
        5. llm_judge         - LLM evaluates query quality
"""

import sqlparse
from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from typing_extensions import Literal

from sql_generator.config import Config
from sql_generator.prompts.render_prompts import render_prompt

# ============================================================
# SETUP CONFIG
# ============================================================
config = Config()


# ============================================================
# DETERMINISTIC SCORER 1 - VALID SQL
# ============================================================
def is_valid_sql(run, example) -> dict:
    """
    Check if generated query is valid SQL

    What: Parses SQL and checks if it is valid
    Why: Most basic check - must be valid SQL!
    Type: Deterministic - no LLM needed
    """
    try:
        query = run.outputs.get("query", "")

        if not query:
            return {"key": "is_valid_sql", "score": 0}

        parsed = sqlparse.parse(query)
        is_valid = (
            len(parsed) > 0
            and len(parsed[0].tokens) > 0
            and parsed[0].get_type() is not None
        )

        return {"key": "is_valid_sql", "score": int(is_valid)}

    except Exception:
        return {"key": "is_valid_sql", "score": 0}


# ============================================================
# DETERMINISTIC SCORER 2 - CONTAINS KEYWORDS
# ============================================================
def contains_keywords(run, example) -> dict:
    """
    Check if query contains expected keywords

    What: Checks if query has all expected SQL keywords
    Why: Verifies query logic is correct
    Type: Deterministic - no LLM needed
    """
    try:
        query = run.outputs.get("query", "").upper()
        expected_keywords = example.outputs.get("expected_keywords", [])

        if not query or not expected_keywords:
            return {"key": "contains_keywords", "score": 0}

        found = sum(1 for kw in expected_keywords if kw.upper() in query)
        score = found / len(expected_keywords)

        return {"key": "contains_keywords", "score": score}

    except Exception:
        return {"key": "contains_keywords", "score": 0}


# ============================================================
# DETERMINISTIC SCORER 3 - CONTAINS TABLES
# ============================================================
def contains_tables(run, example) -> dict:
    """
    Check if query uses correct tables

    What: Checks if query references expected tables
    Why: Verifies query uses correct schema
    Type: Deterministic - no LLM needed
    """
    try:
        query = run.outputs.get("query", "").upper()
        expected_tables = example.outputs.get("expected_tables", [])

        if not query or not expected_tables:
            return {"key": "contains_tables", "score": 0}

        found = sum(1 for table in expected_tables if table.upper() in query)
        score = found / len(expected_tables)

        return {"key": "contains_tables", "score": score}

    except Exception:
        return {"key": "contains_tables", "score": 0}


# ============================================================
# DETERMINISTIC SCORER 4 - COMBINED SCORE
# ============================================================
def combined_score(run, example) -> dict:
    """
    Combined score from all deterministic scorers

    What: Weighted average of all deterministic scorers
    Why: Single overall deterministic score
    Type: Deterministic - no LLM needed
    """
    sql_score = is_valid_sql(run, example)["score"]
    keyword_score = contains_keywords(run, example)["score"]
    table_score = contains_tables(run, example)["score"]

    final_score = sql_score * 0.4 + keyword_score * 0.4 + table_score * 0.2

    return {"key": "combined_score", "score": final_score}


# ============================================================
# LLM-AS-JUDGE SCORER 5
# ============================================================
class JudgeResult(BaseModel):
    """Schema for LLM judge result"""

    verdict: Literal["correct", "incorrect"] = Field(
        description="Whether the SQL query correctly answers the request"
    )
    reasoning: str = Field(description="Why the query is correct or incorrect")
    score: float = Field(
        description="Score between 0 and 1",
        ge=0,
        le=1,
    )


def llm_judge(run, example) -> dict:
    """
    LLM evaluates query quality

    What: Uses LLM to judge if query is correct
    Why: Understands context better than string matching
    Type: LLM-as-Judge
    """
    try:
        query = run.outputs.get("query", "")
        description = example.inputs.get("description", "")
        schema = example.inputs.get("schema", "")

        if not query:
            return {"key": "llm_judge", "score": 0}

        # setup judge model using config
        judge_model = ChatGroq(
            model=config.model,
            temperature=config.temperature,
        ).with_structured_output(JudgeResult)

        # ask LLM to judge using md prompt
        result = judge_model.invoke(
            [
                SystemMessage(
                    content=render_prompt(
                        "judge",
                        schema=schema,
                        description=description,
                        query=query,
                    )
                ),
            ]
        )

        return {"key": "llm_judge", "score": result.score}

    except Exception:
        return {"key": "llm_judge", "score": 0}


# ============================================================
# ALL SCORERS
# ============================================================
DETERMINISTIC_SCORERS = [
    is_valid_sql,
    contains_keywords,
    contains_tables,
    combined_score,
]

LLM_SCORERS = [
    llm_judge,
]

# combine both
SCORERS = DETERMINISTIC_SCORERS + LLM_SCORERS
