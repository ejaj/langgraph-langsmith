"""
Calculator Agent
=======================================
What: A calculator agent that uses LangGraph Graph API
Why: Learn how to build a multi-step agent with tools
When to use: When you need an AI that can use tools and make decisions
"""

# ============================================================
# ALL IMPORTS AT TOP
# ============================================================
import operator
from typing import Literal

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import AnyMessage, SystemMessage, ToolMessage
from langchain.tools import tool
from langgraph.graph import START, StateGraph
from typing_extensions import Annotated, TypedDict

# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================
load_dotenv()

# ============================================================
# STEP 1: DEFINE TOOLS AND MODEL
# ============================================================
SYSTEM_PROMPT = (
    "You are a helpful assistant tasked with performing arithmetic on a set of inputs."
)

model = init_chat_model(
    "claude-haiku-4-5",
    model_provider="anthropic",
    temperature=0,
)


@tool
def multiply(a: int, b: int) -> int:
    """Multiply `a` and `b`.

    Args:
        a: First int
        b: Second int
    """
    return a * b


@tool
def add(a: int, b: int) -> int:
    """Adds `a` and `b`.

    Args:
        a: First int
        b: Second int
    """
    return a + b


@tool
def divide(a: int, b: int) -> float:
    """Divide `a` and `b`.

    Args:
        a: First int
        b: Second int
    """
    return a / b


tools = [add, multiply, divide]
tools_by_name = {tool.name: tool for tool in tools}
model_with_tools = model.bind_tools(tools)


# ============================================================
# STEP 2: DEFINE STATE
# ============================================================
class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int


# ============================================================
# STEP 3: DEFINE MODEL NODE
# ============================================================
def llm_call(state: dict) -> dict:
    """LLM Node - decides whether to call a tool or give final answer"""
    return {
        "messages": [
            model_with_tools.invoke(
                [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
            )
        ],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# ============================================================
# STEP 4: DEFINE TOOL NODE
# ============================================================
def tool_node(state: dict) -> dict:
    """Tool Node - executes the tool the LLM requested"""
    result = []
    for tool_call in state["messages"][-1].tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append(
            ToolMessage(content=str(observation), tool_call_id=tool_call["id"])
        )
    return {"messages": result}


# ============================================================
# STEP 5: DEFINE ROUTING LOGIC
# ============================================================
def should_continue(state: MessagesState) -> Literal["tool_node", "__end__"]:
    """Router - decides next step after LLM responds"""
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tool_node"
    return "__end__"


# ============================================================
# STEP 6: BUILD AND COMPILE THE GRAPH
# ============================================================
agent_builder = StateGraph(MessagesState)

agent_builder.add_node("llm_call", llm_call)
agent_builder.add_node("tool_node", tool_node)

agent_builder.add_edge(START, "llm_call")
agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    ["tool_node", "__end__"],
)
agent_builder.add_edge("tool_node", "llm_call")

agent = agent_builder.compile()


# ============================================================
# RUN FOR TESTING ONLY
# ============================================================
if __name__ == "__main__":
    from langchain.messages import HumanMessage

    messages = [HumanMessage(content="Add 3 and 4.")]
    result = agent.invoke({"messages": messages, "llm_calls": 0})

    for m in result["messages"]:
        m.pretty_print()
