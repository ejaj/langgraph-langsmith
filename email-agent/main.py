from gmail import get_gmail_service, get_unread_emails
from graph import app

# def run_agent_on_email(email_id):
#     config = {"configurable": {"thread_id": email_id}}
#     initial_state = {
#         "email_id": email_id,
#         "email_content": "",
#         "sender_email": "",
#         "classification": None,
#         "search_results": None,
#         "customer_history": None,
#         "draft_response": None,
#         "messages": None
#     }
#     result = app.invoke(initial_state, config)
#     return result


def run_agent_on_email(email_id):
    config = {"configurable": {"thread_id": email_id}}
    initial_state = {
        "email_id": email_id,
        "email_content": "",
        "sender_email": "",
        "email_subject": None,
        "classification": None,
        "search_results": None,
        "customer_history": None,
        "draft_response": None,
        "messages": None,
    }

    result = app.invoke(initial_state, config)

    state = app.get_state(config)

    if state.next and "human_review" in state.next:
        interrupt_data = state.tasks[0].interrupts[0].value
        print("\n--- HUMAN REVIEW NEEDED ---")
        print(f"Email: {interrupt_data['original_email'][:200]}")
        print(f"Draft: {interrupt_data['draft_response'][:200]}")
        print(f"Urgency: {interrupt_data['urgency']}")

        approve = input("\nApprove? (y/n): ")

        if approve.lower() == "y":
            from langgraph.types import Command

            app.invoke(
                Command(resume={"approved": True, "edited_response": None}), config
            )
            print("Reply sent")
        else:
            print("Rejected - you handle it manually")


# def main():
#     service = get_gmail_service()
#     print("Watching Gmail inbox...")
#     while True:
#         unread = get_unread_emails(service)
#         for email in unread:
#             print(f"Processing email: {email['id']}")
#             run_agent_on_email(email['id'])
#         time.sleep(60)


def main():
    service = get_gmail_service()
    print("Watching Gmail inbox...")

    unread = get_unread_emails(service)

    if unread:
        email = unread[0]  # only first one
        print(f"Processing email: {email['id']}")
        run_agent_on_email(email["id"])
    else:
        print("No unread emails found")


if __name__ == "__main__":
    main()
