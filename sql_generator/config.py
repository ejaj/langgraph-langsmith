"""
SQL Generator Config
====================
What: Configuration for all experiments
Why: Change model, temperature, prompt in one place
When: Import in generator.py and experiment.py
"""

from pydantic import BaseModel


class Config(BaseModel):
    # ============================================================
    # MODEL SETTINGS
    # ============================================================
    model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.0
    max_iterations: int = 3

    # ============================================================
    # PROMPT SETTINGS
    # ============================================================
    prompt_version: str = "v1"

    # ============================================================
    # EXPERIMENT NAME (auto generated)
    # ============================================================
    @property
    def experiment_name(self) -> str:
        return (
            f"model-{self.model}-temp-{self.temperature}-prompt-{self.prompt_version}"
        )


# ============================================================
# PREDEFINED CONFIGS TO COMPARE
# ============================================================
CONFIGS = [
    Config(
        model="llama-3.3-70b-versatile",
        temperature=0.0,
        prompt_version="v1",
    ),
    Config(
        model="llama-3.3-70b-versatile",
        temperature=0.5,
        prompt_version="v1",
    ),
    Config(
        model="llama-3.3-70b-versatile",
        temperature=0.0,
        prompt_version="v2",
    ),
]
