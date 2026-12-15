import json
from datetime import date
from pathlib import Path

from mailroom.issue import Issue
from mailroom.subscribers import Subscriber

PLAN_FILE: str = "plan.json"
COMPANY_ADDRESS: str = "12 Heating Lane, Bradford"
UNSUBSCRIBE_URL: str = "https://safeplumbingandheating.example/unsubscribe"


def fill_issue(issue: Issue, subscriber: Subscriber) -> Issue:
    text: str = issue.personalize(subscriber.first_name)
    text = text.replace("{{company_address}}", COMPANY_ADDRESS)
    text = text.replace("{{unsubscribe_url}}", UNSUBSCRIBE_URL)
    return Issue(text)


def plan_entry(issue: Issue, subscriber: Subscriber) -> dict[str, str]:
    filled: Issue = fill_issue(issue, subscriber)
    if filled.subject is None:
        raise ValueError("Subject line is missing")
    return {"to": subscriber.email, "subject": filled.subject, "text": filled.body}


def write_plan(issue: Issue, subscribers: list[Subscriber], run_date: date, outbox: str) -> None:
    entries: list[dict[str, str]] = []
    for subscriber in subscribers:
        entries.append(plan_entry(issue, subscriber))
    plan: dict[str, str | list[dict[str, str]]] = {"run_date": str(run_date), "entries": entries}
    Path(outbox).mkdir(exist_ok=True)
    Path(outbox + "/" + PLAN_FILE).write_text(json.dumps(plan), encoding="utf-8")
