"""
Local Server - Async Client
============================
What: Sends messages to LangGraph server using async
Why: Non-blocking - good for production apps
When: Run AFTER langgraph dev is running!

Run:
    poetry run python local_server_async.py
"""

import asyncio

from langgraph_sdk import get_client

# Connect to running server
client = get_client(url="http://localhost:2024")


async def main():
    print("Sending message to agent (async)...")
    print("-" * 40)

    async for chunk in client.runs.stream(
        None,  # no thread = fresh conversation
        "agent",  # agent name from langgraph.json
        input={
            "messages": [
                {
                    "role": "human",
                    "content": "Add 3 and 4.",
                }
            ],
            "llm_calls": 0,
        },
    ):
        print(f"Event: {chunk.event}")
        print(f"Data:  {chunk.data}")
        print("-" * 40)


asyncio.run(main())
