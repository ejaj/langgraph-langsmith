"""
Company Researcher - Example Run
==================================
What: Test the company researcher agent
Why: Run from terminal to test the agent
When: Run after langgraph dev is NOT running

Usage:
    poetry run python company_researcher_run.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from company_researcher.graph import agent  # noqa: E402


def main() -> None:
    company = input("Enter company name: ")

    print(f"\nResearching {company}...")
    print("-" * 40)

    result = agent.invoke({"company": company})

    print("\n📊 RESEARCH REPORT")
    print("=" * 40)
    print(result["summary"])
    print("=" * 40)
    print(f"\n✅ LLM calls: {result.get('retry_count', 0)}")


if __name__ == "__main__":
    main()
