import csv
import sys

PATH = "data/subscribers.csv"


def count_subscribers(path):
    count = 0
    with open(path) as f:
        for row in csv.DictReader(f):
            count = count + 1
    return count


def count_by_group(path):
    groups = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            group = row["group"]
            groups[group] = groups.get(group, 0) + 1
    return groups


def main():
    if len(sys.argv) < 2:
        print("Usage: uv run mailroom.py subscribers")
        return

    command = sys.argv[1]
    if command == "subscribers":
        print(f"Total subscribers: {count_subscribers(PATH)}")
        for group, count in count_by_group(PATH).items():
            print(f"{group}: {count}")
    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
