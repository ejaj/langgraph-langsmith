from langgraph.graph import END, START, StateGraph
from nodes import build_search_query, generate_answer, retrieve
from state import State

workflow = StateGraph(State)

workflow.add_node("build_search_query", build_search_query)
workflow.add_node("retrieve", retrieve)
workflow.add_node("generate_answer", generate_answer)

workflow.add_edge(START, "build_search_query")
workflow.add_edge("build_search_query", "retrieve")
workflow.add_edge("retrieve", "generate_answer")
workflow.add_edge("generate_answer", END)

app = workflow.compile()
