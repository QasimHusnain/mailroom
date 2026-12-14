from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

PATH: str = "data/subscribers.csv"


class Subscriber(BaseModel, frozen=True):
    first_name: str = Field(min_length=1)
    last_name: str
    email: EmailStr = Field(pattern=r"@example\.(com|org|net)$")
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


@dataclass(frozen=True)
class Problem:
    line: int
    field: str
    message: str


@dataclass(frozen=True)
class ListResult:
    subscribers: list[Subscriber]
    problems: list[Problem]


# Placeholder: gives back nothing until the tests have failed.
def read_list(path: str, run_date: date) -> ListResult:
    return ListResult(subscribers=[], problems=[])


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


def check_rows(path: str, run_date: date) -> list[RowResult]:
    results: list[RowResult] = []
    for row in read_rows(path):
        name: str = row.get("first_name", "") + " " + row.get("last_name", "")
        problems: list[str] = []
        try:
            subscriber: Subscriber = Subscriber.model_validate(row)
            if subscriber.joined_on > run_date:
                problems.append("joined_on: date is in the future")
        except ValidationError as error:
            for problem in error.errors():
                problems.append(str(problem["loc"][0]) + ": " + problem["msg"])
        results.append(RowResult(name=name, problems=problems))
    return results


def count_subscribers(path: str) -> int:
    subscribers: list[Subscriber] = read_subscribers(path)
    return len(subscribers)


def count_by_group(path: str) -> dict[str, int]:
    groups: dict[str, int] = {}
    for subscriber in read_subscribers(path):
        groups[subscriber.group] = groups.get(subscriber.group, 0) + 1
    return groups


def count_joined_since(path: str, run_date: date, days: int) -> int:
    start: date = run_date - timedelta(days=days)
    count: int = 0
    for subscriber in read_subscribers(path):
        if subscriber.joined_on >= start and subscriber.joined_on <= run_date:
            count = count + 1
    return count


def next_send(run_date: date) -> date:
    parts: list[str] = str(run_date).split("-")
    year: int = int(parts[0])
    month: int = int(parts[1]) + 1
    if month == 13:
        month = 1
        year = year + 1
    day: date = date(year, month, 1)
    while day.weekday() != 0:
        day = day + timedelta(days=1)
    return day
