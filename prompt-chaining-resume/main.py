from dotenv import load_dotenv
from graph import app

load_dotenv()

job_description = """
We are looking for a Senior Python Developer to join our team.

Requirements:
- 5+ years of Python development experience
- Strong knowledge of FastAPI or Django
- Experience with PostgreSQL and Redis
- Knowledge of Docker and Kubernetes
- Experience with REST APIs and microservices
- Familiarity with AWS or GCP
- Strong problem solving skills
- Good communication and teamwork

Responsibilities:
- Build and maintain backend services
- Design and implement REST APIs
- Optimize database queries
- Collaborate with frontend team
- Write clean testable code
- Participate in code reviews
"""

user_info = """
Name: Kazi Ejajul

Experience:
- 3 years Python development at a startup
- Built REST APIs using FastAPI
- Worked with PostgreSQL databases
- Used Docker for containerization
- Basic AWS experience (EC2, S3)
- Worked in agile teams

Skills:
- Python, FastAPI, Django basics
- PostgreSQL, SQLite
- Docker, basic Kubernetes
- Git, GitHub
- REST APIs
- Problem solving

Education:
- BSc Computer Science
"""

print("=" * 60)
print("Resume Writer — Prompt Chaining")
print("=" * 60)

result = app.invoke(
    {
        "job_description": job_description,
        "user_info": user_info,
        "job_analysis": "",
        "resume_draft": "",
        "tailored_resume": "",
        "quality_score": 0,
        "feedback": "",
        "final_resume": "",
        "iteration_count": 0,
    }
)

print("\n" + "=" * 60)
print("FINAL RESUME")
print("=" * 60)
print(result["final_resume"])
print("\n" + "=" * 60)
print(f"Quality score achieved: {result['quality_score']}/10")
print(f"Iterations needed: {result['iteration_count']}")
