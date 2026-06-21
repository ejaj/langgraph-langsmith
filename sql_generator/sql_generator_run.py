"""
SQL Generator - Example Run
============================
What: Test the SQL generator agent
Why: Run from terminal to test the agent
When: Run after setting up the project

Usage:
    poetry run python sql_generator/sql_generator_run.py
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from sql_generator.graph import agent  # noqa: E402

# Sample database schema
SAMPLE_SCHEMA = """
users (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100),
    age INT,
    created_at TIMESTAMP
)

orders (
    id INT PRIMARY KEY,
    user_id INT FOREIGN KEY REFERENCES users(id),
    product VARCHAR(100),
    amount DECIMAL(10,2),
    status VARCHAR(20),
    created_at TIMESTAMP
)

products (
    id INT PRIMARY KEY,
    name VARCHAR(100),
    price DECIMAL(10,2),
    stock INT,
    category VARCHAR(50)
)
"""


def main() -> None:
    print("\n🔍 SQL Query Generator")
    print("=" * 40)
    print("\nSample Schema:")
    print(SAMPLE_SCHEMA)
    print("-" * 40)

    description = input("Describe the query you need: ")

    print("\n⚙️  Generating SQL query...")
    print("-" * 40)

    result = agent.invoke(
        {
            "description": description,
            "schema": SAMPLE_SCHEMA,
        }
    )

    print(f"\n Correct: {result['is_correct']}")
    print(f" Iterations: {result['iteration']}")
    print("\n Generated SQL Query:")
    print("=" * 40)
    print(result["query"])
    print("=" * 40)

    if not result["is_correct"]:
        print(f"\n⚠️  Final Feedback: {result['feedback']}")


if __name__ == "__main__":
    main()
