"""
Unit tests for Pydantic schemas. No external services required.
"""

from src.schemas import EmailPayload


def test_email_payload_parses_gmail_from_alias():
    raw = {
        "message_id": "abc123",
        "thread_id": "thread1",
        "from": "recruiter@google.com",
        "subject": "Interview invite",
        "body": "Let's schedule a call.",
    }
    payload = EmailPayload.parse_obj(raw)
    assert payload.from_address == "recruiter@google.com"
    assert payload.message_id == "abc123"
    assert payload.snippet is None
