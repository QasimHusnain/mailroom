import sys
from datetime import date, timedelta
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


def check_issue(text: str) -> str:
    lines: list[str] = text.split("\n")
    first: str = lines[0]
    if not first.startswith("Subject:"):
        return "Not OK: subject missing"
    if first.strip() == "Subject:":
        return "Not OK: subject empty"
    small: str = text.lower()
    words: list[str] = ["toilet", "tap", "drain"]
    for word in words:
        if word in small:
            return "Not OK: out-of-scope word: " + word
    return "OK"


def check_subject(issue_text: str) -> list[str]:
    problems: list[str] = []
    lines: list[str] = issue_text.split("\n")
    first: str = lines[0]
    if not first.startswith("Subject:"):
        problems.append("missing")
        return problems
    subject: str = first[8:].strip()
    if subject == "":
        problems.append("empty")
    if len(subject) > 50:
        problems.append("too long")
    return problems


def find_problems(issue_text: str) -> list[str]:
    problems: list[str] = []
    for subject_problem in check_subject(issue_text):
        problems.append("subject " + subject_problem)
    lines: list[str] = issue_text.split("\n")

    second: str = ""
    if len(lines) > 1:
        second = lines[1]
    if not second.startswith("Preview:"):
        problems.append("preview missing")
    else:
        preview: str = second[8:].strip()
        if len(preview) > 90:
            problems.append("preview too long")

    greeting: str = ""
    greeting_index: int = 2
    while greeting_index < len(lines) and greeting == "":
        line_text: str = lines[greeting_index].strip()
        is_footer: bool = line_text.startswith("You're getting this because you are a Safe Plumbing and Heating Ltd customer") or "Unsubscribe: {{unsubscribe_url}}" in line_text
        if not is_footer:
            greeting = line_text
        greeting_index = greeting_index + 1
    if not "{{first_name}}" in greeting:
        problems.append("no first_name")

    http_links: int = len(issue_text.split("](http://")) - 1
    https_links: int = len(issue_text.split("](https://")) - 1
    if http_links + https_links != 1:
        problems.append("not exactly one link")
    if http_links > 0:
        problems.append("link not https")

    has_sign_off: bool = False
    last_index: int = -1
    position: int = 0
    for line in lines:
        if line.strip() == "Safe Plumbing and Heating Ltd":
            has_sign_off = True
        if line.strip() != "":
            last_index = position
        position = position + 1

    has_footer_line: bool = False
    has_unsubscribe: bool = False
    if last_index >= 1:
        has_footer_line = lines[last_index - 1].startswith("You're getting this because you are a Safe Plumbing and Heating Ltd customer")
        has_unsubscribe = "Unsubscribe: {{unsubscribe_url}}" in lines[last_index]

    if has_footer_line and has_unsubscribe:
        sign_off_index: int = last_index - 2
        while sign_off_index >= 0 and lines[sign_off_index].strip() == "":
            sign_off_index = sign_off_index - 1
        has_sign_off = sign_off_index >= 0 and lines[sign_off_index].strip() == "Safe Plumbing and Heating Ltd"
    if not has_sign_off:
        problems.append("no sign-off")
    if not has_footer_line or not has_unsubscribe:
        problems.append("footer missing")
    return problems


def check_exit_code(output: str) -> int:
    if output == "OK":
        return 0
    return 1


def run_command(args: list[str]) -> str:
    if len(args) < 2:
        return ""
    word: str = args[1]
    if word == "subscribers":
        if "--since-days" in args:
            days_position: int = args.index("--since-days")
            days: int = int(args[days_position + 1])
            if "--run-date" in args:
                date_position: int = args.index("--run-date")
                since_run_date: str = args[date_position + 1]
            else:
                since_run_date = str(date.today())
            joined: int = count_joined_since(PATH, since_run_date, days)
            return "Joined in last " + str(days) + " days: " + str(joined)
        total: int = count_subscribers(PATH)
        return "Total subscribers: " + str(total)
    if word == "groups":
        groups: dict[str, int] = count_by_group(PATH)
        text: str = ""
        for group in groups:
            if text != "":
                text = text + "\n"
            text = text + group + ": " + str(groups[group])
        return text
    if word == "next_send":
        if "--run-date" in args:
            position: int = args.index("--run-date")
            run_date: str = args[position + 1]
        else:
            run_date = str(date.today())
        return "Next send: " + next_send(run_date)
    if word == "check":
        if len(args) < 3:
            return "Missing file name"
        issue_path: str = args[2]
        issue_text: str = Path(issue_path).read_text(encoding="utf-8")
        problems: list[str] = find_problems(issue_text)
        if problems == []:
            return "OK"
        report: str = ""
        for problem in problems:
            if report != "":
                report = report + "\n"
            report = report + problem
        return report
    if word == "send":
        if len(args) < 3:
            return "Missing file name"
        send_path: str = args[2]
        if send_path.startswith("--"):
            return "Missing file name"
        if not "--dry-run" in args:
            return "Sending is not built so use dry-run"
        send_text: str = Path(send_path).read_text(encoding="utf-8")
        result: str = check_issue(send_text)
        if result != "OK":
            return result
        if "--run-date" in args:
            send_position: int = args.index("--run-date")
            send_run_date: str = args[send_position + 1]
        else:
            send_run_date = str(date.today())
        send_total: int = count_subscribers(PATH)
        return "Would send to " + str(send_total) + " subscribers on " + next_send(send_run_date)
    return "Unknown command"


if __name__ == "__main__":
    output: str = run_command(sys.argv)
    if output != "":
        print(output)
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        sys.exit(check_exit_code(output))
