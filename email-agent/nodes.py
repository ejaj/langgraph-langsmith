from typing import Literal

from dotenv import load_dotenv
from gmail import get_email_content, get_gmail_service, mark_as_read, send_email
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph import END
from langgraph.types import Command, interrupt
from state import EmailAgentState, EmailClassification

# llm = ChatOpenAI(model="gpt-4o-mini")
load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")


def read_email(state: EmailAgentState) -> dict:
    service = get_gmail_service()
    email_data = get_email_content(service, state["email_id"])
    mark_as_read(service, state["email_id"])
    return {
        "email_content": email_data["body"],
        "sender_email": email_data["sender"],
        "email_subject": email_data["subject"],
        "messages": [HumanMessage(content=f"Processing email: {email_data['body']}")],
    }


def classify_intent(
    state: EmailAgentState,
) -> Command[
    Literal["search_documentation", "human_review", "draft_response", "bug_tracking"]
]:
    structured_llm = llm.with_structured_output(EmailClassification)

    classification_prompt = f"""
    Analyze this customer email and classify it:
    Email: {state["email_content"]}
    From: {state["sender_email"]}
    
    You MUST classify intent as one of these exact values only:
    - "question" - customer asking for help or information
    - "bug" - customer reporting a technical problem
    - "billing" - customer asking about payments or charges
    - "feature" - customer requesting a new feature
    - "complex" - anything else or unclear
    
    Provide classification including intent, urgency, topic, and summary.
    """
    classification = structured_llm.invoke(classification_prompt)

    if classification["intent"] == "billing" or classification["urgency"] == "critical":
        goto = "human_review"
    elif classification["intent"] in ["question", "feature"]:
        goto = "search_documentation"
    elif classification["intent"] == "bug":
        goto = "bug_tracking"
    else:
        goto = "draft_response"

    return Command(update={"classification": classification}, goto=goto)


def documentation_search(query: str):

    docs = {
        "password_reset": ["Go to Settings > Security", "Click Change Password"],
        "billing": ["Invoices are under Billing > History"],
    }

    if "password_reset" in query:
        return docs["password_reset"]

    if "billing" in query:
        return docs["billing"]

    return ["No documentation found"]


def search_documentation(state: EmailAgentState) -> Command[Literal["draft_response"]]:
    classification = state.get("classification", {})

    query = f"{classification.get('intent', '')} {classification.get('topic', '')}"
    try:
        search_results = documentation_search(query)
    except Exception as e:
        search_results = [f"Search temporarily unavailable: {str(e)}"]

    return Command(update={"search_results": search_results}, goto="draft_response")


def bug_tracking(state: EmailAgentState) -> Command[Literal["draft_response"]]:
    ticket_id = "BUG-12345"
    return Command(
        update={"search_results": [f"Bug ticket {ticket_id} created"]},
        goto="draft_response",
    )


def draft_response(
    state: EmailAgentState,
) -> Command[Literal["human_review", "send_reply"]]:
    classification = state.get("classification", {})
    context_sections = []

    if state.get("search_results"):
        formatted_docs = "\n".join([f"- {doc}" for doc in state["search_results"]])
        context_sections.append(f"Relevant documentation:\n{formatted_docs}")

    if state.get("customer_history"):
        context_sections.append(
            f"Customer tier: {state['customer_history'].get('tier', 'standard')}"
        )

    draft_prompt = f"""
    Draft a response to this customer email:
    {state["email_content"]}
    Email intent: {classification.get("intent", "unknown")}
    Urgency level: {classification.get("urgency", "medium")}
    {chr(10).join(context_sections)}
    Guidelines:
    - Be professional and helpful
    - Address their specific concern
    - Use the provided documentation when relevant
    - Sign off with: Best regards, Kazi
    """
    response = llm.invoke(draft_prompt)
    needs_review = (
        classification.get("urgency") in ["high", "critical"]
        or classification.get("intent") == "complex"
    )
    goto = "human_review" if needs_review else "send_reply"
    return Command(update={"draft_response": response.content}, goto=goto)


def human_review(state: EmailAgentState) -> Command[Literal["send_reply"]]:
    classification = state.get("classification", {})
    human_decision = interrupt(
        {
            "email_id": state.get("email_id", ""),
            "original_email": state.get("email_content", ""),
            "draft_response": state.get("draft_response", ""),
            "urgency": classification.get("urgency"),
            "intent": classification.get("intent"),
            "action": "Please review and approve/edit this response",
        }
    )
    if human_decision.get("approved"):
        edited = human_decision.get("edited_response")
        draft = edited if edited else state.get("draft_response", "")
        return Command(update={"draft_response": draft}, goto="send_reply")
    else:
        return Command(update={}, goto=END)


def send_reply(state: EmailAgentState) -> dict:
    service = get_gmail_service()
    send_email(
        service,
        to=state["sender_email"],
        subject=state.get("email_subject", "Re: Your email"),
        body=state["draft_response"],
    )
    print(f"Reply sent to {state['sender_email']}")
    return {}
