"""
RAG - Retrieval Augmented Generation
=====================================
What: Saves and retrieves company research using LangChain + ChromaDB
Why: Standard LangChain pattern - works natively with LangGraph
When: Called before research (retrieve) and after (save)

Embeddings: HuggingFace all-MiniLM-L6-v2 (free, local, fast!)

Search types:
    - Exact search: find by company + topic ID (fast!)
    - Similarity search: find by meaning using retriever (flexible!)
    - Hybrid search: exact first, fallback to similarity (best!)
"""

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

# ============================================================
# SETUP EMBEDDINGS (free, local, no API key needed!)
# ============================================================
embeddings = HuggingFaceEmbeddings(
    model_name="all-MiniLM-L6-v2",  # small, fast, free!
    model_kwargs={"device": "cpu"},  # runs on CPU
    encode_kwargs={"normalize_embeddings": True},
)


# ============================================================
# SETUP VECTORSTORE AND RETRIEVER
# ============================================================
vectorstore = Chroma(
    collection_name="company_research",
    embedding_function=embeddings,
    persist_directory=".chromadb",  # saves to disk permanently!
)

retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3},  # return top 3 results
)


# ============================================================
# SAVE TO MEMORY
# ============================================================
def save_research(company: str, topic: str, result: str) -> None:
    """
    Save research result to ChromaDB permanently

    Args:
        company: company name e.g. "Tesla"
        topic: research topic e.g. "news"
        result: research result text
    """
    doc = Document(
        page_content=result,
        metadata={
            "company": company,
            "topic": topic,
            "id": f"{company.lower()}_{topic.lower()}",
        },
    )
    vectorstore.add_documents([doc])


# ============================================================
# EXACT SEARCH
# ============================================================
def exact_search(company: str, topic: str) -> str | None:
    """
    Find research by exact company + topic

    Args:
        company: company name e.g. "Tesla"
        topic: research topic e.g. "news"

    Returns:
        research result if found, None if not found
    """
    results = vectorstore.get(
        where={
            "$and": [
                {"company": {"$eq": company}},
                {"topic": {"$eq": topic}},
            ]
        }
    )

    if results["documents"]:
        return results["documents"][0]
    return None


# ============================================================
# SIMILARITY SEARCH
# ============================================================
def similarity_search(company: str, query: str) -> str | None:
    """
    Find research by meaning using LangChain retriever

    Args:
        company: company name e.g. "Tesla"
        query: free text query e.g. "Tesla latest cars"

    Returns:
        most similar research result if found, None if not found
    """
    results = retriever.invoke(f"{company} {query}")

    # filter by company
    company_results = [doc for doc in results if doc.metadata.get("company") == company]

    if company_results:
        return company_results[0].page_content
    return None


# ============================================================
# HYBRID SEARCH (best of both!)
# ============================================================
def hybrid_search(company: str, query: str) -> str | None:
    """
    Hybrid search - exact first, fallback to similarity

    Args:
        company: company name e.g. "Tesla"
        query: topic or free text

    Returns:
        research result if found, None if not found
    """
    # 1. try exact match first (fast!)
    exact = exact_search(company, query)
    if exact:
        return exact  # found! ⚡

    # 2. fallback to similarity search (flexible!)
    return similarity_search(company, query)


# ============================================================
# CHECK WHICH TOPICS ARE IN MEMORY
# ============================================================
def check_topics(company: str, topics: list[str]) -> tuple[list[str], list[str]]:
    """
    Check which topics are already in memory

    Args:
        company: company name
        topics: list of topics to check

    Returns:
        tuple of (topics_from_memory, topics_to_research)
    """
    topics_from_memory = []
    topics_to_research = []

    for topic in topics:
        result = hybrid_search(company, topic)
        if result:
            topics_from_memory.append(topic)
        else:
            topics_to_research.append(topic)

    return topics_from_memory, topics_to_research


# ============================================================
# GET SAVED RESULTS
# ============================================================
def get_saved_results(company: str, topics: list[str]) -> list[str]:
    """
    Get all saved research results for given topics

    Args:
        company: company name
        topics: list of topics already in memory

    Returns:
        list of research results
    """
    results = []
    for topic in topics:
        result = hybrid_search(company, topic)
        if result:
            results.append(f"[{topic.upper()}]\n{result}")
    return results
