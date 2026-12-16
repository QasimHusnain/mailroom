from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, ValidationError, field_validator

PATH: str = "data/subscribers.csv"
COLUMNS: list[str] = ["first_name", "last_name", "email", "group", "joined_on", "consent"]
NO_NAME: str = "Dear Customer"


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
class Row:
    line: int
    values: dict[str, str]
    value_count: int


@dataclass(frozen=True)
class Problem:
    line: int
    field: str
    message: str


@dataclass(frozen=True)
class RowResult:
    name: str
    subscriber: Subscriber | None
    problems: list[Problem]


@dataclass(frozen=True)
class ListResult:
    rows: list[RowResult]
    subscribers: list[Subscriber]
    problems: list[Problem]


def check_columns(columns: list[str]) -> None:
    for column in COLUMNS:
        if not column in columns:
            raise ValueError("Column is missing: " + column)
    for column in columns:
        if not column in COLUMNS:
            raise ValueError("No extra column: " + column)


def read_rows(path: str) -> list[Row]:
    text: str = Path(path).read_text(encoding="utf-8-sig")
    lines: list[str] = text.split("\n")
    columns: list[str] = lines[0].strip().split(",")
    check_columns(columns)
    rows: list[Row] = []
    line_number: int = 0
    for line in lines:
        line_number = line_number + 1
        if line_number == 1:
            continue
        if line.strip() == "":
            continue
        parts: list[str] = line.strip().split(",")
        values: dict[str, str] = {}
        position: int = 0
        for column in columns:
            if position < len(parts):
                values[column] = parts[position].strip()
            position = position + 1
        rows.append(Row(line=line_number, values=values, value_count=len(parts)))
    return rows


def read_subscribers(path: str) -> list[Subscriber]:
    subscribers: list[Subscriber] = []
    for row in read_rows(path):
        subscribers.append(Subscriber.model_validate(row.values))
    return subscribers


def check_rows(path: str, run_date: date) -> list[RowResult]:
    results: list[RowResult] = []
    for row in read_rows(path):
        name: str = row.values.get("first_name", "") + " " + row.values.get("last_name", "")
        subscriber: Subscriber | None = None
        problems: list[Problem] = []
        if row.value_count > len(COLUMNS):
            message: str = str(row.value_count) + " values, expected " + str(len(COLUMNS)) + ", check for an extra comma"
            problems.append(Problem(line=row.line, field="row", message=message))
            results.append(RowResult(name=name, subscriber=None, problems=problems))
            continue
        try:
            checked: Subscriber = Subscriber.model_validate(row.values)
            if checked.joined_on > run_date:
                problems.append(Problem(line=row.line, field="joined_on", message="date is in the future"))
            else:
                subscriber = checked
        except ValidationError as error:
            for problem in error.errors():
                problems.append(Problem(line=row.line, field=str(problem["loc"][0]), message=problem["msg"]))
        results.append(RowResult(name=name, subscriber=subscriber, problems=problems))
    return results


def read_list(path: str, run_date: date) -> ListResult:
    rows: list[RowResult] = check_rows(path, run_date)
    subscribers: list[Subscriber] = []
    problems: list[Problem] = []
    for row in rows:
        if row.subscriber is not None:
            subscribers.append(row.subscriber)
        for problem in row.problems:
            problems.append(problem)
    return ListResult(rows=rows, subscribers=subscribers, problems=problems)


def find_first_name(subscribers: list[Subscriber], email: str) -> str:
    for subscriber in subscribers:
        if subscriber.email == email:
            return subscriber.first_name
    return NO_NAME


def count_subscribers(path: str) -> int:
    subscribers: list[Subscriber] = read_subscribers(path)
    return len(subscribers)


def count_groups(subscribers: list[Subscriber]) -> dict[str, int]:
    groups: dict[str, int] = {}
    for subscriber in subscribers:
        groups[subscriber.group] = groups.get(subscriber.group, 0) + 1
    return groups


def count_by_group(path: str) -> dict[str, int]:
    return count_groups(read_subscribers(path))


def count_joined(subscribers: list[Subscriber], run_date: date, days: int) -> int:
    start: date = run_date - timedelta(days=days)
    count: int = 0
    for subscriber in subscribers:
        if subscriber.joined_on >= start and subscriber.joined_on <= run_date:
            count = count + 1
    return count


def count_joined_since(path: str, run_date: date, days: int) -> int:
    return count_joined(read_subscribers(path), run_date, days)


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
