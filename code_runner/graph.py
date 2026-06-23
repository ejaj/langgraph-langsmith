"""
Code Runner Graph
=================
What: Agent that writes and runs Python code
Why: Executes code tasks using tools
When: Entry point for the agent
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from code_runner.tools.code_tools import TOOLS

# ============================================================
# SETUP MODEL
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)

# bind tools to model
model_with_tools = model.bind_tools(TOOLS)

SYSTEM_MESSAGE = SystemMessage(
    content="""You are a helpful Python coding assistant.
You can write and execute Python code to solve problems.

Available tools:
- run_python: execute Python code
- write_code: save code to a file
- read_file: read a file

Always use print() to show output in your code.
If code has errors, fix and try again.
"""
)


# ============================================================
# NODES
# ============================================================
def llm_call(state: MessagesState) -> dict:
    """LLM decides which tool to use or gives final answer"""
    return {"messages": [model_with_tools.invoke([SYSTEM_MESSAGE] + state["messages"])]}


# use prebuilt ToolNode - handles all tool calls automatically!
tool_node = ToolNode(TOOLS)


# ============================================================
# ROUTING
# ============================================================
def should_continue(state: MessagesState) -> str:
    """Route to tool_node or END"""
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tool_node"

    return END


# ============================================================
# BUILD GRAPH
# ============================================================
builder = StateGraph(MessagesState)

builder.add_node("llm_call", llm_call)
builder.add_node("tool_node", tool_node)

builder.add_edge(START, "llm_call")
builder.add_conditional_edges(
    "llm_call",
    should_continue,
    ["tool_node", END],
)
builder.add_edge("tool_node", "llm_call")

agent = builder.compile()
