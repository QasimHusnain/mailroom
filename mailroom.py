import csv
import sys

PATH: str = "data/subscribers.csv"


def count_subscribers(path: str) -> int:
    count: int = 0
    with open(path) as f:
        for row in csv.DictReader(f):
            count = count + 1
    return count


def count_by_group(path: str) -> dict[str, int]:
    groups: dict[str, int] = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            group: str = row["group"]
            groups[group] = groups.get(group, 0) + 1
    return groups


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: uv run mailroom.py subscribers")
        return

    command: str = sys.argv[1]
    if command == "subscribers":
        print(f"Total subscribers: {count_subscribers(PATH)}")
        for group, count in count_by_group(PATH).items():
            print(f"{group}: {count}")
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
