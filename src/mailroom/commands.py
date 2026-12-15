import sys
from dataclasses import dataclass
from datetime import date

from mailroom.checks import check_issue, find_problems
from mailroom.issue import Issue, read_issue
from mailroom.plan import PLAN_FILE, write_plan
from mailroom.subscribers import PATH, ListResult, Problem, RowResult, count_groups, count_joined, next_send, read_list

MAX_SINCE_DAYS: int = 365
OUTBOX: str = "outbox"
CANNOT_OPEN: str = "File cannot be opened: "
NOT_UTF_8: str = "File is not UTF-8 text, save it again as UTF-8: "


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


def problem_text(problem: Problem) -> str:
    return "line " + str(problem.line) + ", " + problem.field + ": " + problem.message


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
                reasons = reasons + problem.field + ": " + problem.message
            report = report + "line " + str(result.problems[0].line) + ", rejected: " + result.name + " (" + reasons + ")"
    return report


def read_run_date(args: list[str]) -> date:
    if not "--run-date" in args:
        return date.today()
    position: int = args.index("--run-date") + 1
    if position >= len(args):
        raise ValueError("--run-date: date is missing")
    try:
        return date.fromisoformat(args[position])
    except ValueError:
        raise ValueError("--run-date: not a real date, use YYYY-MM-DD: " + args[position])


def read_since_days(args: list[str]) -> int | None:
    if not "--since-days" in args:
        return None
    position: int = args.index("--since-days") + 1
    if position >= len(args):
        raise ValueError("--since-days: number is missing")
    try:
        days: int = int(args[position])
    except ValueError:
        raise ValueError("--since-days: not a whole number: " + args[position])
    if days < 0:
        raise ValueError("--since-days: must be 0 or more: " + str(days))
    if days > MAX_SINCE_DAYS:
        raise ValueError("--since-days: must be " + str(MAX_SINCE_DAYS) + " or less: " + str(days))
    return days


def check_issue_file(path: str) -> CommandResult:
    try:
        issue: Issue = read_issue(path)
    except FileNotFoundError:
        return CommandResult(text="File is missing: " + path, exit_code=2)
    except PermissionError:
        return CommandResult(text=CANNOT_OPEN + path, exit_code=2)
    except IsADirectoryError:
        return CommandResult(text=CANNOT_OPEN + path, exit_code=2)
    except UnicodeDecodeError:
        return CommandResult(text=NOT_UTF_8 + path, exit_code=2)
    text: str = check_issue(issue)
    if text == "OK":
        problems: list[str] = find_problems(issue)
        if problems != []:
            text = problems_report(problems)
    return CommandResult(text=text, exit_code=check_exit_code(text))


def list_text(word: str, result: ListResult, run_date: date, days: int | None) -> str:
    if word == "groups":
        groups: dict[str, int] = count_groups(result.subscribers)
        text: str = ""
        for group in groups:
            if text != "":
                text = text + "\n"
            text = text + group + ": " + str(groups[group])
        return text
    if word == "send":
        return "Would send to " + str(len(result.subscribers)) + " subscribers on " + str(next_send(run_date))
    if days is not None:
        return "Joined in last " + str(days) + " days: " + str(count_joined(result.subscribers, run_date, days))
    return "Total subscribers: " + str(len(result.subscribers))


# outbox is the folder for the send plan; None means write no plan file.
def run_with_outbox(args: list[str], list_path: str, outbox: str | None) -> CommandResult:
    if len(args) < 2:
        return CommandResult(text="", exit_code=0)
    word: str = args[1]
    if word == "next_send":
        try:
            send_from: date = read_run_date(args)
        except ValueError as error:
            return CommandResult(text=str(error), exit_code=2)
        return CommandResult(text="Next send: " + str(next_send(send_from)), exit_code=0)
    if word == "check":
        if len(args) < 3:
            return CommandResult(text="Missing file name", exit_code=1)
        return check_issue_file(args[2])
    if not word in ["subscribers", "groups", "send", "import"]:
        return CommandResult(text="Unknown command", exit_code=0)

    path: str = list_path
    if word == "send" or word == "import":
        if len(args) < 3 or args[2].startswith("--"):
            return CommandResult(text="Missing file name", exit_code=0)
    if word == "import":
        path = args[2]
    if word == "send":
        if not "--dry-run" in args:
            return CommandResult(text="Sending is not built so use dry-run", exit_code=0)
        issue_result: CommandResult = check_issue_file(args[2])
        if issue_result.exit_code != 0:
            return issue_result

    days: int | None = None
    try:
        run_date: date = read_run_date(args)
        if word == "subscribers":
            days = read_since_days(args)
        result: ListResult = read_list(path, run_date)
    except FileNotFoundError:
        return CommandResult(text="File is missing: " + path, exit_code=2)
    except PermissionError:
        return CommandResult(text=CANNOT_OPEN + path, exit_code=2)
    except IsADirectoryError:
        return CommandResult(text=CANNOT_OPEN + path, exit_code=2)
    except UnicodeDecodeError:
        return CommandResult(text=NOT_UTF_8 + path, exit_code=2)
    except ValueError as error:
        return CommandResult(text=str(error), exit_code=2)

    exit_code: int = 0
    if result.problems != []:
        exit_code = 1
    if word == "import":
        return CommandResult(text=import_report(result.rows), exit_code=exit_code)
    lines: list[str] = []
    for problem in result.problems:
        lines.append(problem_text(problem))
    if word != "send" or exit_code == 0:
        lines.append(list_text(word, result, run_date, days))
    if word == "send" and exit_code == 0 and outbox is not None:
        try:
            write_plan(read_issue(args[2]), result.subscribers, run_date, outbox)
        except PermissionError:
            return CommandResult(text=CANNOT_OPEN + outbox + "/" + PLAN_FILE, exit_code=2)
        except FileExistsError:
            return CommandResult(text="Not a folder: " + outbox, exit_code=2)
    return CommandResult(text=problems_report(lines), exit_code=exit_code)


def run_with_code(args: list[str], list_path: str) -> CommandResult:
    return run_with_outbox(args, list_path, None)


def run_command(args: list[str]) -> str:
    return run_with_code(args, PATH).text


def main() -> None:
    result: CommandResult = run_with_outbox(sys.argv, PATH, OUTBOX)
    if result.text != "":
        print(result.text)
    sys.exit(result.exit_code)
