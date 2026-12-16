from dataclasses import dataclass

import httpx
from pydantic import BaseModel, EmailStr, Field, ValidationError

from mailroom.issue import Issue

DEFAULT_URL: str = "http://localhost:4000"
DEFAULT_KEY: str = "re_practice"
FROM_EMAIL: str = "onboarding@resend.dev"


class Recipient(BaseModel, frozen=True):
    email: EmailStr = Field(pattern=r"@(example\.(com|org|net)|resend\.dev)$")


# The server's reply to POST /emails.
class SentEmail(BaseModel, frozen=True):
    id: str


# The server's reply to GET /emails/<id>.
class StoredEmail(BaseModel, frozen=True):
    last_event: str


# The server's reply when it refuses a request.
class ErrorReply(BaseModel, frozen=True):
    message: str


@dataclass(frozen=True)
class SendResult:
    status_code: int
    email_id: str
    last_event: str


def check_server(url: str) -> None:
    message: str = "Server is not localhost: " + url
    try:
        host: str = httpx.URL(url).host
    except httpx.InvalidURL:
        raise ValueError(message)
    if host != "localhost":
        raise ValueError(message)


def check_recipient(email: str) -> Recipient:
    try:
        return Recipient.model_validate({"email": email})
    except ValidationError:
        raise ValueError("Recipient is not allowed: " + email)


# issue is already filled in for this recipient. Both guards run before any request is made.
# A 401, a 422 or a 404 raises ValueError. Each request is made once, never again after a failure.
def send_email(issue: Issue, to: str, url: str, key: str, client: httpx.Client) -> SendResult:
    check_server(url)
    recipient: Recipient = check_recipient(to)
    if issue.subject is None:
        raise ValueError("Subject line is missing")
    headers: dict[str, str] = {"Authorization": "Bearer " + key}
    email: dict[str, str] = {"from": FROM_EMAIL, "to": recipient.email, "subject": issue.subject, "text": issue.body}
    sent: httpx.Response = client.post(url + "/emails", headers=headers, json=email)
    if sent.status_code == 401:
        raise ValueError("Server refused the key: " + ErrorReply.model_validate(sent.json()).message + ". Check RESEND_API_KEY")
    if sent.status_code == 422:
        raise ValueError("Server refused the email: " + ErrorReply.model_validate(sent.json()).message)
    email_id: str = SentEmail.model_validate(sent.json()).id
    back: httpx.Response = client.get(url + "/emails/" + email_id, headers=headers)
    if back.status_code == 404:
        raise ValueError("Unknown email id: " + email_id)
    stored: StoredEmail = StoredEmail.model_validate(back.json())
    return SendResult(status_code=sent.status_code, email_id=email_id, last_event=stored.last_event)
