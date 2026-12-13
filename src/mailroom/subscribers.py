from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

PATH: str = "data/subscribers.csv"


class Subscriber(BaseModel, frozen=True):
    first_name: str = Field(min_length=1)
    last_name: str
    email: EmailStr
    group: Literal["new-boiler-enquiry", "landlord", "annual-service"]
    joined_on: date
    consent: Literal["waitlist form"]

    @field_validator("first_name", "consent", mode="before")
    @classmethod
    def trim_spaces(cls, value: str) -> str:
        return value.strip()

    @field_validator("joined_on", mode="before")
    @classmethod
    def check_joined_on(cls, value: str) -> str:
        if len(value) != 10 or value[4] != "-" or value[7] != "-":
            raise ValueError("must be written as YYYY-MM-DD")
        return value


@dataclass(frozen=True)
class RowResult:
    name: str
    problems: list[str]
    subscriber: Subscriber | None


def read_rows(path: str) -> list[dict[str, str]]:
    text: str = Path(path).read_text(encoding="utf-8")
    lines: list[str] = text.split("\n")
    columns: list[str] = lines[0].strip().split(",")
    rows: list[dict[str, str]] = []
    is_header: bool = True
    for line in lines:
        if is_header:
            is_header = False
            continue
        if line.strip() == "":
            continue
        parts: list[str] = line.strip().split(",")
        row: dict[str, str] = {}
        position: int = 0
        for column in columns:
            if position < len(parts):
                row[column] = parts[position].strip()
            position = position + 1
        rows.append(row)
    return rows


def read_subscribers(path: str) -> list[Subscriber]:
    subscribers: list[Subscriber] = []
    for row in read_rows(path):
        subscribers.append(Subscriber.model_validate(row))
    return subscribers


def check_rows(path: str, run_date: str) -> list[RowResult]:
    run: date = date.fromisoformat(run_date)
    results: list[RowResult] = []
    for row in read_rows(path):
        name: str = row.get("first_name", "") + " " + row.get("last_name", "")
        problems: list[str] = []
        accepted: Subscriber | None = None
        try:
            subscriber: Subscriber = Subscriber.model_validate(row)
            if subscriber.joined_on > run:
                problems.append("joined_on: date is in the future")
            else:
                accepted = subscriber
        except ValidationError as error:
            for problem in error.errors():
                problems.append(str(problem["loc"][0]) + ": " + problem["msg"])
        results.append(RowResult(name=name, problems=problems, subscriber=accepted))
    return results


def csv_line(subscriber: Subscriber) -> str:
    return subscriber.first_name + "," + subscriber.last_name + "," + subscriber.email + "," + subscriber.group + "," + str(subscriber.joined_on) + "," + subscriber.consent


def save_signups(signups_path: str, list_path: str, run_date: str) -> list[RowResult]:
    emails: list[str] = []
    for listed in read_subscribers(list_path):
        emails.append(listed.email)
    results: list[RowResult] = []
    new_lines: str = ""
    for result in check_rows(signups_path, run_date):
        subscriber: Subscriber | None = result.subscriber
        if subscriber is None:
            results.append(result)
            continue
        if subscriber.email in emails:
            results.append(RowResult(name=result.name, problems=["email: already on the list"], subscriber=None))
            continue
        emails.append(subscriber.email)
        new_lines = new_lines + csv_line(subscriber) + "\n"
        results.append(result)
    if new_lines != "":
        text: str = Path(list_path).read_text(encoding="utf-8")
        Path(list_path).write_text(text.strip() + "\n" + new_lines, encoding="utf-8")
    return results


def count_subscribers(path: str) -> int:
    subscribers: list[Subscriber] = read_subscribers(path)
    return len(subscribers)


def count_by_group(path: str) -> dict[str, int]:
    groups: dict[str, int] = {}
    for subscriber in read_subscribers(path):
        groups[subscriber.group] = groups.get(subscriber.group, 0) + 1
    return groups


def count_joined_since(path: str, run_date: str, days: int) -> int:
    run: date = date.fromisoformat(run_date)
    start: date = run - timedelta(days=days)
    count: int = 0
    for subscriber in read_subscribers(path):
        if subscriber.joined_on >= start and subscriber.joined_on <= run:
            count = count + 1
    return count


def next_send(run_date: str) -> str:
    parts: list[str] = run_date.split("-")
    year: int = int(parts[0])
    month: int = int(parts[1]) + 1
    if month == 13:
        month = 1
        year = year + 1
    day: date = date(year, month, 1)
    while day.weekday() != 0:
        day = day + timedelta(days=1)
    return str(day)
