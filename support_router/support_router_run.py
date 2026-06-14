"""
Support Router - Example Run
=============================
What: Test the support router agent
Why: Run from terminal to test the agent
When: Run after setting up the project

Usage:
    poetry run python support_router/support_router_run.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from support_router.graph import agent  # noqa: E402


def main() -> None:
    print("\n Customer Support Router")
    print("=" * 40)
    print("Type 'quit' to exit\n")

    while True:
        message = input("You: ")

        if message.lower() == "quit":
            print("Goodbye!")
            break

        result = agent.invoke({"message": message})

        print(f"\n Category: {result['category']}")
        print(f"\n Response: {result['response']}")
        print("-" * 40 + "\n")


if __name__ == "__main__":
    main()
