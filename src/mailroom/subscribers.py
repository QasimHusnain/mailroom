from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

PATH: str = "data/subscribers.csv"


@dataclass(frozen=True)
class Subscriber:
    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: date
    consent: str


def read_subscribers(path: str) -> list[Subscriber]:
    text: str = Path(path).read_text(encoding="utf-8")
    lines: list[str] = text.split("\n")
    subscribers: list[Subscriber] = []
    is_header: bool = True
    for line in lines:
        if is_header:
            is_header = False
            continue
        if line.strip() == "":
            continue
        parts: list[str] = line.strip().split(",")
        subscriber: Subscriber = Subscriber(
            first_name=parts[0],
            last_name=parts[1],
            email=parts[2],
            group=parts[3],
            joined_on=date.fromisoformat(parts[4]),
            consent=parts[5],
        )
        subscribers.append(subscriber)
    return subscribers


def count_subscribers(path: str) -> int:
    text: str = Path(path).read_text(encoding="utf-8")
    lines: list[str] = text.split("\n")
    count: int = 0
    is_header: bool = True
    for line in lines:
        if is_header:
            is_header = False
            continue
        if line.strip() == "":
            continue
        count = count + 1
    return count


def count_by_group(path: str) -> dict[str, int]:
    text: str = Path(path).read_text(encoding="utf-8")
    lines: list[str] = text.split("\n")
    groups: dict[str, int] = {}
    is_header: bool = True
    for line in lines:
        if is_header:
            is_header = False
            continue
        if line.strip() == "":
            continue
        parts: list[str] = line.strip().split(",")
        group: str = parts[3]
        groups[group] = groups.get(group, 0) + 1
    return groups


def count_joined_since(path: str, run_date: str, days: int) -> int:
    run: date = date.fromisoformat(run_date)
    start: date = run - timedelta(days=days)
    text: str = Path(path).read_text(encoding="utf-8")
    lines: list[str] = text.split("\n")
    count: int = 0
    is_header: bool = True
    for line in lines:
        if is_header:
            is_header = False
            continue
        if line.strip() == "":
            continue
        parts: list[str] = line.strip().split(",")
        joined: date = date.fromisoformat(parts[4])
        if joined >= start and joined <= run:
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
