from typing import TypedDict


class State(TypedDict):
    job_description: str
    user_info: str
    job_analysis: str
    resume_draft: str
    tailored_resume: str
    quality_score: int
    feedback: str
    final_resume: str
    iteration_count: int
