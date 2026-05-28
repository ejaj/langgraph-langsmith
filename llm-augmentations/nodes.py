from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field
from rag import retrieve_docs
from state import State
from tools import tools, tools_by_name

load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")
llm_with_tools = llm.bind_tools(tools)


# --- Augmentation 1: Structured output ---
class SearchQuery(BaseModel):
    search_query: str = Field(
        description="Query optimized for searching tech support docs"
    )
    justification: str = Field(
        description="Why this query is relevant to the user question"
    )


structured_llm = llm.with_structured_output(SearchQuery)


# Node 1 - Structured output: build optimized search query
def build_search_query(state: State) -> dict:
    print("\n--- Augmentation 1: Structured Output ---")
    print(f"Original question: {state['question']}")

    result = structured_llm.invoke(state["question"])

    print(f"Optimized search query: {result.search_query}")
    print(f"Justification: {result.justification}")

    return {"search_query": result.search_query, "justification": result.justification}


# Node 2 - Retrieval: fetch relevant docs
def retrieve(state: State) -> dict:
    print("\n--- Augmentation 2: Retrieval ---")
    print(f"Searching for: {state['search_query']}")

    doc = retrieve_docs(state["search_query"])
    print(f"Retrieved: {doc[:100]}...")

    return {
        "retrieved_docs": doc,
        "messages": [
            HumanMessage(
                content=f"""
            Context from docs: {doc}
            User question: {state["question"]}
            """
            )
        ],
    }


# Node 3 - Tool calling: generate answer using tools
def generate_answer(state: State) -> dict:
    print("\n--- Augmentation 3: Tool Calling ---")

    messages = [
        SystemMessage(
            content="""You are a helpful tech support assistant.
        Use the available tools to get accurate step by step instructions.
        Give clear and simple answers.
        Always use a tool if one is relevant."""
        ),
    ] + state["messages"]

    response = llm_with_tools.invoke(messages)

    if response.tool_calls:
        messages.append(response)
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]

            if tool_name not in tools_by_name:
                print(f"Tool not found: {tool_name}")
                messages.append(
                    ToolMessage(
                        content=f"Tool '{tool_name}' does not exist."
                        "Please answer without it.",
                        tool_call_id=tool_call["id"],
                    )
                )
                continue

            tool = tools_by_name[tool_name]
            result = tool.invoke(tool_call["args"])
            print(f"Tool called: {tool_name}")
            print(f"Tool result: {result}")
            messages.append(ToolMessage(content=result, tool_call_id=tool_call["id"]))

        final = llm.invoke(messages)
        answer = final.content
    else:
        answer = response.content

    return {"answer": answer}
