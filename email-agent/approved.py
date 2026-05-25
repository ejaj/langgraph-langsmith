from dotenv import load_dotenv

load_dotenv()
from graph import app
from langgraph.types import Command

config = {"configurable": {"thread_id": "19e5ba65c294f3ff"}}

result = app.invoke(Command(resume={"approved": True, "edited_response": None}), config)
print("Done - reply sent")
