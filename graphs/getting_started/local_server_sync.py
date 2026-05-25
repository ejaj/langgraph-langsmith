"""
Local Server - Sync Client
===========================
What: Sends messages to LangGraph server using sync
Why: Simpler code - good for scripts and testing
When: Run AFTER langgraph dev is running!

Run:
    poetry run python examples/local_server_sync.py
"""

from langgraph_sdk import get_sync_client

# Connect to running server
client = get_sync_client(url="http://localhost:2024")

print("Sending message to agent (sync)...")
print("-" * 40)

for chunk in client.runs.stream(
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
    stream_mode="messages-tuple",
):
    print(f"Event: {chunk.event}")
    print(f"Data:  {chunk.data}")
    print("-" * 40)
