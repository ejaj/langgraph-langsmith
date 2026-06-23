"""
Code Runner Graph
=================
What: Agent that writes and runs Python code
Why: Executes code tasks using tools
When: Entry point for the agent
"""

from langchain_core.messages import SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from code_runner.tools.code_tools import (
    TOOLS,
    CodeRunnerContext,
    CodeRunnerState,
)

# ============================================================
# SETUP MODEL
# ============================================================
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
)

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
def llm_call(state: CodeRunnerState) -> dict:
    """LLM decides which tool to use or gives final answer"""
    return {"messages": [model_with_tools.invoke([SYSTEM_MESSAGE] + state["messages"])]}


# ToolNode with state injection!
tool_node = ToolNode(TOOLS)


# ============================================================
# ROUTING
# ============================================================
def should_continue(state: CodeRunnerState) -> str:
    """Route to tool_node or END"""
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tool_node"

    return END


# ============================================================
# BUILD GRAPH
# ============================================================
builder = StateGraph(
    CodeRunnerState,
    context_schema=CodeRunnerContext,
)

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
