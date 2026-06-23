"""
Code Runner - Example Run
==========================
What: Test the code runner agent
Why: Run from terminal to test the agent
When: Run after setting up the project

Usage:
    poetry run python code_runner/code_runner_run.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from langchain_core.messages import HumanMessage  # noqa: E402

from code_runner.graph import CodeRunnerContext, agent  # noqa: E402


def main() -> None:
    print("\n Python Code Runner Agent")
    print("=" * 40)
    print("Type 'quit' to exit\n")

    while True:
        task = input("Task: ")

        if task.lower() == "quit":
            print("Goodbye!")
            break

        print("\n  Running...")
        print("-" * 40)

        result = agent.invoke(
            {
                "messages": [HumanMessage(content=task)],
                "working_dir": ".",
                "executed_files": [],
            },
            context=CodeRunnerContext(
                python_version="3.11",
                max_timeout=10,
            ),
        )

        for message in result["messages"]:
            message.pretty_print()

        print("-" * 40 + "\n")


if __name__ == "__main__":
    main()
