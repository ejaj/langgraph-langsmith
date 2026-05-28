from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from state import State

load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")


# --- Structured output for quality check ---
class QualityCheck(BaseModel):
    score: int = Field(description="Score from 1 to 10 rating resume quality")
    feedback: str = Field(description="Specific feedback on what needs improvement")


quality_llm = llm.with_structured_output(QualityCheck)


# Node 1 — analyze job description
def analyze_job(state: State) -> dict:
    print("\n--- Node 1: Analyzing job description ---")

    prompt = f"""
    Analyze this job description and extract:
    1. Required technical skills
    2. Required soft skills
    3. Years of experience needed
    4. Key responsibilities
    5. Important keywords to include in resume
    6. Tone of the company (formal, startup, creative)

    Job description:
    {state["job_description"]}

    Provide a clear structured analysis.
    """

    response = llm.invoke([HumanMessage(content=prompt)])
    print(f"Analysis done: {response.content[:100]}...")

    return {"job_analysis": response.content}


# Node 2 — draft resume
def draft_resume(state: State) -> dict:
    print("\n--- Node 2: Drafting resume ---")

    prompt = f"""
    Create a professional resume based on:

    JOB ANALYSIS:
    {state["job_analysis"]}

    USER INFORMATION:
    {state["user_info"]}

    Write a complete resume with these sections:
    - Professional summary
    - Work experience
    - Skills
    - Education

    Make it relevant to the job analysis.
    """

    response = llm.invoke([HumanMessage(content=prompt)])
    print(f"Draft done: {response.content[:100]}...")

    return {"resume_draft": response.content}


# Node 3 — tailor resume to job
def tailor_resume(state: State) -> dict:
    iteration = state.get("iteration_count", 0)
    print(f"\n--- Node 3: Tailoring resume (iteration {iteration + 1}) ---")

    feedback_section = ""
    if state.get("feedback"):
        feedback_section = f"""
    PREVIOUS FEEDBACK TO ADDRESS:
    {state["feedback"]}

    Make sure to fix these specific issues.
    """

    prompt = f"""
    Tailor this resume to better match the job description.

    CURRENT RESUME:
    {state.get("tailored_resume") or state["resume_draft"]}

    JOB DESCRIPTION:
    {state["job_description"]}

    JOB ANALYSIS:
    {state["job_analysis"]}

    {feedback_section}

    Instructions:
    - Use exact keywords from the job description
    - Quantify achievements where possible
    - Match the tone of the company
    - Make every bullet point relevant to the job
    """

    response = llm.invoke([HumanMessage(content=prompt)])
    print(f"Tailoring done: {response.content[:100]}...")

    return {
        "tailored_resume": response.content,
        "iteration_count": iteration + 1,
    }


# Node 4 — quality check gate
def check_quality(state: State) -> dict:
    print("\n--- Node 4: Checking quality ---")

    prompt = f"""
    Evaluate this resume against the job description.

    RESUME:
    {state["tailored_resume"]}

    JOB DESCRIPTION:
    {state["job_description"]}

    Score from 1 to 10 where:
    - 1-4: Poor match, major improvements needed
    - 5-6: Decent but missing important elements
    - 7-8: Good match, minor improvements possible
    - 9-10: Excellent match, ready to submit

    Be strict. Only give 7+ if the resume truly matches the job well.
    """

    result = quality_llm.invoke([HumanMessage(content=prompt)])
    print(f"Quality score: {result.score}/10")
    print(f"Feedback: {result.feedback[:100]}...")

    return {
        "quality_score": result.score,
        "feedback": result.feedback,
    }


# Gate function — decides whether to loop back or continue
def quality_gate(state: State) -> str:
    score = state["quality_score"]
    iteration = state.get("iteration_count", 0)

    print(f"\n--- Gate: score={score}, iteration={iteration} ---")

    if score >= 7:
        print("Gate: PASS — moving to polish")
        return "Pass"
    elif iteration >= 3:
        print("Gate: MAX iterations reached — moving to polish anyway")
        return "Pass"
    else:
        print("Gate: FAIL — looping back to tailor")
        return "Fail"


# Node 5 — polish final resume
def polish_resume(state: State) -> dict:
    print("\n--- Node 5: Polishing final resume ---")

    prompt = f"""
    Give this resume a final professional polish.

    RESUME:
    {state["tailored_resume"]}

    Instructions:
    - Fix any grammar or spelling errors
    - Improve sentence flow and readability
    - Make the professional summary compelling
    - Ensure consistent formatting throughout
    - Make it ready to submit to an employer

    Return the complete polished resume.
    """

    response = llm.invoke([HumanMessage(content=prompt)])
    print(f"Polishing done: {response.content[:100]}...")

    return {"final_resume": response.content}
