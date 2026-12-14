import sys
from dataclasses import dataclass
from datetime import date

from mailroom.checks import check_issue, find_problems
from mailroom.issue import Issue, read_issue
from mailroom.subscribers import PATH, RowResult, check_rows, count_by_group, count_joined_since, count_subscribers, next_send


@dataclass(frozen=True)
class CommandResult:
    text: str
    exit_code: int


def check_exit_code(output: str) -> int:
    if output == "OK":
        return 0
    return 1


def problems_report(problems: list[str]) -> str:
    report: str = ""
    for problem in problems:
        if report != "":
            report = report + "\n"
        report = report + problem
    return report


def import_report(results: list[RowResult]) -> str:
    report: str = ""
    for result in results:
        if report != "":
            report = report + "\n"
        if result.problems == []:
            report = report + "accepted: " + result.name
        else:
            reasons: str = ""
            for problem in result.problems:
                if reasons != "":
                    reasons = reasons + "; "
                reasons = reasons + problem
            report = report + "rejected: " + result.name + " (" + reasons + ")"
    return report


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
                since_run_date: date = date.fromisoformat(args[date_position + 1])
            else:
                since_run_date = date.today()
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
            run_date: date = date.fromisoformat(args[position + 1])
        else:
            run_date = date.today()
        return "Next send: " + str(next_send(run_date))
    if word == "check":
        if len(args) < 3:
            return "Missing file name"
        issue_path: str = args[2]
        issue: Issue = read_issue(issue_path)
        check_result: str = check_issue(issue)
        if check_result != "OK":
            return check_result
        problems: list[str] = find_problems(issue)
        if problems == []:
            return "OK"
        return problems_report(problems)
    if word == "send":
        if len(args) < 3:
            return "Missing file name"
        send_path: str = args[2]
        if send_path.startswith("--"):
            return "Missing file name"
        if not "--dry-run" in args:
            return "Sending is not built so use dry-run"
        send_issue: Issue = read_issue(send_path)
        result: str = check_issue(send_issue)
        if result != "OK":
            return result
        send_problems: list[str] = find_problems(send_issue)
        if send_problems != []:
            return problems_report(send_problems)
        if "--run-date" in args:
            send_position: int = args.index("--run-date")
            send_run_date: date = date.fromisoformat(args[send_position + 1])
        else:
            send_run_date = date.today()
        send_total: int = count_subscribers(PATH)
        return "Would send to " + str(send_total) + " subscribers on " + str(next_send(send_run_date))
    if word == "import":
        if len(args) < 3:
            return "Missing file name"
        import_path: str = args[2]
        if import_path.startswith("--"):
            return "Missing file name"
        if "--run-date" in args:
            import_position: int = args.index("--run-date")
            import_run_date: date = date.fromisoformat(args[import_position + 1])
        else:
            import_run_date = date.today()
        return import_report(check_rows(import_path, import_run_date))
    return "Unknown command"


# Placeholder: today's behaviour, always exit code 0, until the tests have failed.
def run_with_code(args: list[str], list_path: str) -> CommandResult:
    return CommandResult(text=run_command(args), exit_code=0)


def main() -> None:
    output: str = run_command(sys.argv)
    if output != "":
        print(output)
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        sys.exit(check_exit_code(output))
