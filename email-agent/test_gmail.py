from gmail import get_email_content, get_gmail_service, get_unread_emails

service = get_gmail_service()
print("Connected to Gmail successfully")

emails = get_unread_emails(service)
print(f"Found {len(emails)} unread emails")

if emails:
    first_email = emails[0]
    content = get_email_content(service, first_email["id"])
    print(f"Subject: {content['subject']}")
    print(f"From: {content['sender']}")
    print(f"Body: {content['body'][:200]}")
else:
    print("No unread emails found. Send yourself a test email first then run again.")
