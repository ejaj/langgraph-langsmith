from dotenv import load_dotenv
from graph import app

load_dotenv()

questions = [
    "My wifi keeps disconnecting, how do I fix it?",
    "My computer is running very slow, what should I do?",
    "I forgot my password, how do I reset it?",
    "My laptop battery drains very fast, what can I do?",
    "I keep getting blue screen of death, how do I fix it?",
]

for question in questions:
    print(f"\n{'=' * 60}")
    print(f"Question: {question}")
    print("=" * 60)

    result = app.invoke(
        {
            "question": question,
            "messages": [],
            "search_query": "",
            "justification": "",
            "retrieved_docs": "",
            "answer": "",
        }
    )

    print(f"\nFinal Answer:\n{result['answer']}")
