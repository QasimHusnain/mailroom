from pathlib import Path

PATH: str = "data/subscribers.csv"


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


# Checks (lesson 13.6): expected answers from the user
assert count_subscribers(PATH) == 24

groups: dict[str, int] = count_by_group(PATH)
assert groups["new-boiler-enquiry"] == 8
assert groups["landlord"] == 8
assert groups["annual-service"] == 8

print("All checks passed.")
