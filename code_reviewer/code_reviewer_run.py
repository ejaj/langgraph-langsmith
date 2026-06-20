"""
Code Reviewer - Example Run
============================
What: Test the code reviewer agent
Why: Run from terminal to test the agent
When: Run after setting up the project

Usage:
    poetry run python code_reviewer/code_reviewer_run.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from code_reviewer.graph import agent  # noqa: E402

SAMPLE_CODE = """
def get_user(user_id):
    query = "SELECT * FROM users WHERE id = " + user_id
    result = db.execute(query)
    password = "admin123"
    return result
"""


def main() -> None:
    print("\n🔍 Code Reviewer Agent")
    print("=" * 40)
    print("1. Use sample code")
    print("2. Paste your own code")
    choice = input("\nChoice (1/2): ")

    if choice == "1":
        code = SAMPLE_CODE
        language = "python"
    else:
        print("\nPaste your code (type 'END' on a new line when done):")
        lines = []
        while True:
            line = input()
            if line == "END":
                break
            lines.append(line)
        code = "\n".join(lines)
        language = input("Language (python/javascript/sql): ")

    print(f"\n⚙️  Reviewing {language} code...")
    print("-" * 40)

    result = agent.invoke(
        {
            "code": code,
            "language": language,
        }
    )

    print(f"\nReview Tasks: {result['review_tasks']}")
    print("\nFINAL CODE REVIEW")
    print("=" * 40)
    print(result["final_review"])
    print("=" * 40)


if __name__ == "__main__":
    main()
