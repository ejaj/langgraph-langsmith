"""
Prompt Renderer
===============
What: Loads and renders markdown prompt files with variables
Why: Keeps prompts as documents, easy to edit without touching code
When: Import render_prompt in any agent

Usage:
    from graphs.company_researcher.prompts import render_prompt

    prompt = render_prompt("planner", company="Tesla")
"""

import re
from pathlib import Path
from typing import Any

_PROMPT_VAR_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def render_prompt(prompt_name: str, **variables: Any) -> str:
    """
    Read a MD prompt file and substitute {{variables}}.
    Missing variables are replaced with an empty string.

    Args:
        prompt_name: Name of prompt file (without .md)
        **variables: {{variable}} placeholders

    Returns:
        Rendered prompt string

    Example:
        render_prompt("planner", company="Tesla")
    """
    prompts_dir = Path(__file__).parent
    prompt_file = prompts_dir / f"{prompt_name}.md"

    if not prompt_file.exists():
        raise ValueError(f"Prompt file not found: {prompt_file}")

    content = prompt_file.read_text(encoding="utf-8")

    def replace(match: re.Match) -> str:
        var_name = match.group(1)
        return str(variables.get(var_name, ""))

    return _PROMPT_VAR_PATTERN.sub(replace, content)


def list_available_prompts() -> list[str]:
    """List all available prompt files."""
    prompts_dir = Path(__file__).parent
    return [p.stem for p in prompts_dir.glob("*.md")]
