import json
from datetime import date
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from mailroom.subscribers import Subscriber, count_subscribers, count_by_group, count_joined_since, next_send, read_list, read_subscribers
from mailroom.checks import check_issue, check_subject, find_problems
from mailroom.issue import Issue
from mailroom.commands import CommandResult, run_command, run_with_code, run_with_outbox, check_exit_code, run_send_one

PATH: str = "data/subscribers.csv"


# Expected answers from the user (own count of the CSV)
def test_counts_24_subscribers() -> None:
    assert count_subscribers(PATH) == 24


def test_new_boiler_enquiry_group_has_8() -> None:
    groups: dict[str, int] = count_by_group(PATH)
    assert groups["new-boiler-enquiry"] == 8


def test_landlord_group_has_8() -> None:
    groups: dict[str, int] = count_by_group(PATH)
    assert groups["landlord"] == 8


def test_annual_service_group_has_8() -> None:
    groups: dict[str, int] = count_by_group(PATH)
    assert groups["annual-service"] == 8


# Step 3 rule (from the user):
# "subscribers" prints "Total subscribers: 24".
# No word after the file name prints nothing.
# Any other word prints "Unknown command".
# run_command gets the command-line words (like sys.argv) and returns the text to print.
def test_subscribers_command_shows_total() -> None:
    assert run_command(["mailroom.py", "subscribers"]) == "Total subscribers: 24"


def test_no_command_prints_nothing() -> None:
    assert run_command(["mailroom.py"]) == ""


def test_unknown_word_says_unknown_command() -> None:
    assert run_command(["mailroom.py", "hello"]) == "Unknown command"


# Step 3 Make rule (from the user):
# "groups" prints every group with its member count, one line each, in CSV order.
def test_groups_command_lists_each_group_in_csv_order() -> None:
    assert run_command(["mailroom.py", "groups"]) == "new-boiler-enquiry: 8\nlandlord: 8\nannual-service: 8"


# Step 4 rule (from the user):
# A subscriber joined "in the last N days" if joined_on is from (run date - N days) up to the run date.
# The day exactly N days back counts.
# The run date is passed in; the logic never reads today's date.
def test_7_joined_in_last_30_days() -> None:
    assert count_joined_since(PATH, date(2026, 11, 20), 30) == 7


# Step 4 rule (from the user):
# The next send is the first Monday of the month after the run date.
def test_next_send_is_first_monday_of_next_month() -> None:
    assert next_send(date(2026, 11, 20)) == date(2026, 12, 7)


def test_next_send_from_december_rolls_into_next_year() -> None:
    assert next_send(date(2026, 12, 7)) == date(2027, 1, 4)


# Step 5 rule (from the user):
# "next_send" returns "Next send: " + the next newsletter send date (first Monday of the month after the run date).
# The run date comes from "--run-date YYYY-MM-DD" on the command line.
# If "--run-date" is not given, it uses today's date from the machine.
def test_next_send_command_with_december_run_date() -> None:
    assert run_command(["mailroom.py", "next_send", "--run-date", "2026-12-04"]) == "Next send: 2027-01-04"


def test_next_send_command_with_november_run_date() -> None:
    assert run_command(["mailroom.py", "next_send", "--run-date", "2026-11-20"]) == "Next send: 2026-12-07"


# Step 6 rule (from the user):
# "subscribers --since-days N" returns "Joined in last N days: " + how many subscribers joined in the last N days.
# The run date comes from "--run-date YYYY-MM-DD"; if it is not given, it counts back from today's date.
# Plain "subscribers" with no "--since-days" stays "Total subscribers: 24".
def test_since_days_30_counts_7() -> None:
    assert run_command(["mailroom.py", "subscribers", "--since-days", "30", "--run-date", "2026-11-20"]) == "Joined in last 30 days: 7"


def test_since_days_60_counts_14() -> None:
    assert run_command(["mailroom.py", "subscribers", "--since-days", "60", "--run-date", "2026-11-20"]) == "Joined in last 60 days: 14"


# Step 7 rule (from the user):
# An issue is "Subject: ..." line, a blank line, then the body.
# It is OK unless, checking in this order and stopping at the first problem:
#   1. there is no "Subject:" line              -> "Not OK: subject missing"
#   2. the "Subject:" line has nothing after it -> "Not OK: subject empty"
#   3. the subject or body contains toilet, tap or drain, ignoring capitals,
#      even inside another word (mixtape)       -> "Not OK: out-of-scope word: <word in small letters>"
# Otherwise -> "OK"
def test_good_issue_is_ok() -> None:
    assert check_issue(Issue("Subject: Winter boiler check\n\nBook your boiler service before the cold.")) == "OK"


def test_issue_without_subject_line_is_subject_missing() -> None:
    assert check_issue(Issue("Winter boiler check\n\nBook your boiler service.")) == "Not OK: subject missing"


def test_issue_with_empty_subject_is_subject_empty() -> None:
    assert check_issue(Issue("Subject:\n\nBook your boiler service.")) == "Not OK: subject empty"


def test_capital_tap_in_body_is_out_of_scope() -> None:
    assert check_issue(Issue("Subject: Radiator tips\n\nWe also fix a leaking TAP.")) == "Not OK: out-of-scope word: tap"


def test_drain_in_subject_is_out_of_scope() -> None:
    assert check_issue(Issue("Subject: Drain your radiators?\n\nBleed them first.")) == "Not OK: out-of-scope word: drain"


def test_tap_inside_another_word_is_out_of_scope() -> None:
    assert check_issue(Issue("Subject: Tips\n\nOur winter mixtape for engineers.")) == "Not OK: out-of-scope word: tap"


# Step 8 rule (from the user):
# "check FILE" reads the file named after "check" and returns what find_problems finds in it (see the Step 12 rule).
# "check" with no file name returns "Missing file name".
def test_check_command_good_file_is_ok() -> None:
    assert run_command(["mailroom.py", "check", "issues/issue-01.md"]) == "OK"


def test_check_command_without_file_name_says_missing_file_name() -> None:
    assert run_command(["mailroom.py", "check"]) == "Missing file name"


# Step 9 rule (from the user):
# "send FILE --dry-run" checks the issue file first.
# If the check is not OK, it returns the "Not OK" message.
# Then it runs find_problems; any problems are returned one per line and nothing is sent.
# Otherwise it returns "Would send to N subscribers on DATE": N is the subscriber count,
# DATE is the next send date (first Monday of the month after the run date). Nothing is sent.
# "send FILE" without "--dry-run" returns "Sending is not built so use dry-run".
# "send --dry-run" with no file name returns "Missing file name".
def test_send_dry_run_with_november_run_date() -> None:
    assert run_command(["mailroom.py", "send", "issues/issue-01.md", "--dry-run", "--run-date", "2026-11-20"]) == "Would send to 24 subscribers on 2026-12-07"


def test_send_dry_run_with_december_run_date() -> None:
    assert run_command(["mailroom.py", "send", "issues/issue-01.md", "--dry-run", "--run-date", "2026-12-07"]) == "Would send to 24 subscribers on 2027-01-04"


def test_send_without_dry_run_says_not_built() -> None:
    assert run_command(["mailroom.py", "send", "issues/issue-01.md"]) == "Sending is not built so use dry-run"


def test_send_dry_run_without_file_name_says_missing_file_name() -> None:
    assert run_command(["mailroom.py", "send", "--dry-run"]) == "Missing file name"


# Step 10 cases (from the user):
# check_subject(issue_text) returns a list of problems, empty when the subject is fine.
#   a subject of 50 characters or fewer -> no problems
#   a subject of 51 characters          -> one problem, too long
#   an empty subject                    -> one problem, empty
#   a subject of only spaces            -> one problem, empty
#   no Subject line at all              -> one problem, missing
def test_short_subject_has_no_problems() -> None:
    assert check_subject(Issue("Subject: Safe Plumbing and Heating Ltd opens Monday\n\nBook your boiler service.")) == []


def test_subject_of_50_characters_has_no_problems() -> None:
    assert check_subject(Issue("Subject: Your boiler service is booked for Monday at 10 am.\n\nBook your boiler service.")) == []


def test_subject_of_51_characters_is_too_long() -> None:
    assert check_subject(Issue("Subject: Your boiler service is booked for Tuesday at 10 am.\n\nBook your boiler service.")) == ["too long"]


def test_empty_subject_is_empty() -> None:
    assert check_subject(Issue("Subject:\n\nBook your boiler service.")) == ["empty"]


def test_subject_of_only_spaces_is_empty() -> None:
    assert check_subject(Issue("Subject:    \n\nBook your boiler service.")) == ["empty"]


def test_no_subject_line_is_missing() -> None:
    assert check_subject(Issue("Book your boiler service.")) == ["missing"]


# Step 11 cases (from the user):
# find_problems(issue_text) checks the rules in docs/email-rules.md and returns
# a list of every problem, empty when the issue follows the rules.
# Each problem is a few short words, e.g. "preview too long".
# The footer is one check: any footer line missing is one problem.
# Links are two checks: not exactly one link is one problem, and a link that
# starts http:// (not https://) is another. An http:// link still counts as a link.
#   issues/issue-01.md                                 -> no problems
#   a preview of 91 characters                         -> one problem
#   no {{first_name}} in the body                      -> one problem
#   two links, one https:// and one http://            -> two problems
#   no footer, and no greeting                         -> two problems
#   no Preview line                                    -> one problem
#   no link at all                                     -> one problem
#   exactly one link, starting http://                 -> one problem
#   no sign-off line before the footer                 -> one problem
def test_issue_01_has_no_problems() -> None:
    text: str = Path("issues/issue-01.md").read_text(encoding="utf-8")
    assert find_problems(Issue(text)) == []


def test_preview_of_91_characters_is_one_problem() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold sets in. Early bookings get first choice of dates.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 1


def test_no_first_name_in_body_is_one_problem() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi there,\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 1


def test_two_links_one_of_them_http_is_two_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "[Book a radiator check](http://safeplumbingandheating.example/radiators)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 2


def test_no_footer_and_no_greeting_is_two_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    assert len(find_problems(Issue(text))) == 2


def test_no_preview_line_is_one_problem() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 1


def test_no_link_is_one_problem() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "Call us to book your boiler service.\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 1


def test_one_http_link_is_one_problem() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](http://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 1


def test_no_sign_off_is_one_problem() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert len(find_problems(Issue(text))) == 1


# Step 12 rule (from the user):
# "check FILE" prints every problem on its own line and exits 1,
# or prints "OK" and exits 0.
# "check" with no file name prints "Missing file name" and exits 1.
# check_exit_code(output) gives the exit code: 0 for "OK", 1 for anything else.
# issues/broken_issue.md is issue_01 with "Hi there," and an http:// link.
def test_check_command_broken_file_lists_each_problem() -> None:
    assert run_command(["mailroom.py", "check", "issues/broken_issue.md"]) == "no first_name\nlink not https"


def test_exit_code_for_ok_is_0() -> None:
    assert check_exit_code("OK") == 0


def test_exit_code_for_problems_is_1() -> None:
    assert check_exit_code("no first_name\nlink not https") == 1


def test_exit_code_for_missing_file_name_is_1() -> None:
    assert check_exit_code("Missing file name") == 1


# Footer position rule (from the user):
# Rule: the footer comes last. Ignoring blank lines at the end of the file,
# the last two lines must be, in this order:
#   1. a line that starts "You're getting this because you are a Safe Plumbing and Heating Ltd customer"
#   2. a line that contains "Unsubscribe: {{unsubscribe_url}}"
# No blank line between them. If not, the problem is "footer missing".
# A line holding only spaces counts as blank.
#   footer moved to the top, before the greeting   -> ["footer missing"]
#   a blank line between the two footer lines      -> ["footer missing"]
#   the two footer lines swapped                   -> ["footer missing"]
#   three blank lines after the footer             -> []
#   "Thanks for reading!" after the footer         -> ["footer missing"]
#   a spaces-only line after the footer            -> []
def test_footer_at_top_is_footer_missing() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    assert find_problems(Issue(text)) == ["footer missing"]


def test_blank_line_between_footer_lines_is_footer_missing() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == ["footer missing"]


def test_footer_lines_swapped_is_footer_missing() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    assert find_problems(Issue(text)) == ["footer missing"]


def test_blank_lines_after_footer_have_no_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    text = text + "\n"
    text = text + "\n"
    text = text + "\n"
    assert find_problems(Issue(text)) == []


def test_text_after_footer_is_footer_missing() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    text = text + "Thanks for reading!\n"
    assert find_problems(Issue(text)) == ["footer missing"]


def test_spaces_only_line_after_footer_has_no_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    text = text + "   \n"
    assert find_problems(Issue(text)) == []


# Sign-off position rule (from the user, after the issue-check test):
# Rule: when the footer is in place, the last non-blank line before the footer
# must be the sign-off "Safe Plumbing and Heating Ltd" (only blank lines between them).
# If not, the problem is "no sign-off". When the footer is missing, only the
# footer problem is reported for the end of the file.
#   sign-off near the top, link line just before the footer -> ["no sign-off"]
#   another line between the sign-off and the footer        -> ["no sign-off"]
#   two blank lines between the sign-off and the footer     -> []
def test_sign_off_near_top_is_no_sign_off() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == ["no sign-off"]


def test_line_between_sign_off_and_footer_is_no_sign_off() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "Call us any time.\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == ["no sign-off"]


def test_blank_lines_between_sign_off_and_footer_have_no_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == []


# Greeting line rule (from the user, after the issue-check test):
# Rule: the greeting line is the first non-blank line after the Preview line,
# skipping the two footer lines, and it must contain {{first_name}}.
# If not, the problem is "no first_name".
#   "Hi there," as greeting, {{first_name}} later in the body -> ["no first_name"]
#   "Hello {{first_name}}," as greeting                       -> []
def test_first_name_only_in_body_is_no_first_name() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hi there,\n"
    text = text + "\n"
    text = text + "Thanks {{first_name}} for staying with us.\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == ["no first_name"]


def test_hello_first_name_greeting_has_no_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold.\n"
    text = text + "\n"
    text = text + "Hello {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == []


# Emoji rule (from the user):
# Rule: In the subject limit (50) and the preview limit (90), every symbol
# the reader sees counts as 1 character. An emoji counts as 1, even if it's
# built from several pieces, such as 👍🏽 or 👨‍👩‍👧.
#   49 characters + 🔥 subject     -> no problems
#   49 characters + 👨‍👩‍👧 subject  -> no problems
#   50 characters + 🔥 subject     -> too long
#   89 characters + 👍🏽 preview   -> no problems
def test_subject_of_49_characters_and_fire_emoji_has_no_problems() -> None:
    assert check_subject(Issue("Subject: Book your winter boiler service before the cold. 🔥\n\nBook your boiler service.")) == []


def test_subject_of_49_characters_and_family_emoji_has_no_problems() -> None:
    assert check_subject(Issue("Subject: Book your winter boiler service before the cold. 👨‍👩‍👧\n\nBook your boiler service.")) == []


def test_subject_of_50_characters_and_fire_emoji_is_too_long() -> None:
    assert check_subject(Issue("Subject: Book your winter boiler service before the frost. 🔥\n\nBook your boiler service.")) == ["too long"]


def test_preview_of_89_characters_and_thumbs_up_emoji_has_no_problems() -> None:
    text: str = "Subject: Boiler service booking opens Monday\n"
    text = text + "Preview: Book your boiler service before the cold sets in. Early bookings get first choice of day 👍🏽\n"
    text = text + "\n"
    text = text + "Hi {{first_name}},\n"
    text = text + "\n"
    text = text + "[Book your boiler service](https://safeplumbingandheating.example/boiler-service)\n"
    text = text + "\n"
    text = text + "Safe Plumbing and Heating Ltd\n"
    text = text + "\n"
    text = text + "You're getting this because you are a Safe Plumbing and Heating Ltd customer.\n"
    text = text + "Unsubscribe: {{unsubscribe_url}}\n"
    assert find_problems(Issue(text)) == []


# Subscriber rule (from the user):
# A Subscriber is one non-empty line after the header in data/subscribers.csv.
# It holds all six columns: first_name, last_name, email, group and consent are text,
# joined_on is a date. It is frozen, so it cannot change after it is built.
# read_subscribers(path) gives back a list[Subscriber], one per non-empty line, in file order.
def test_read_subscribers_gives_24() -> None:
    subscribers: list[Subscriber] = read_subscribers(PATH)
    assert len(subscribers) == 24


def test_first_subscriber_first_name_is_ayesha() -> None:
    subscribers: list[Subscriber] = read_subscribers(PATH)
    assert subscribers[0].first_name == "Ayesha"


def test_first_subscriber_group_is_new_boiler_enquiry() -> None:
    subscribers: list[Subscriber] = read_subscribers(PATH)
    assert subscribers[0].group == "new-boiler-enquiry"


def test_first_subscriber_joined_on_is_a_date() -> None:
    subscribers: list[Subscriber] = read_subscribers(PATH)
    assert subscribers[0].joined_on == date(2026, 9, 14)


# Issue rule (from the user):
# An Issue is built from the whole text of an issue file: Issue(text).
# subject is the first line after "Subject:", trimmed, or None if the first line does not start with "Subject:".
# preview is the second line after "Preview:", trimmed, or None if that line does not start with "Preview:".
# body is every line after the Preview: line, to the end, footer included.
# links is a list[str] of every URL inside ](...), in order, without the brackets.
# personalize(first_name) gives back the whole issue text with every {{first_name}} swapped for the name;
# {{unsubscribe_url}} is left as it is, and the Issue itself does not change.
def test_issue_01_has_one_boiler_service_link() -> None:
    issue: Issue = Issue(Path("issues/issue-01.md").read_text(encoding="utf-8"))
    assert issue.links == ["https://safeplumbingandheating.example/boiler-service"]


def test_personalize_puts_name_where_first_name_was() -> None:
    issue: Issue = Issue(Path("issues/issue-01.md").read_text(encoding="utf-8"))
    assert "Hi Ayesha," in issue.personalize("Ayesha")


def test_personalize_leaves_unsubscribe_url() -> None:
    issue: Issue = Issue(Path("issues/issue-01.md").read_text(encoding="utf-8"))
    assert "{{unsubscribe_url}}" in issue.personalize("Ayesha")


# Send checks more (from the user): send --dry-run also runs find_problems.
# issues/no_preview_issue.md is issue-01 with "Preview: " removed from the start of line 2.
def test_send_dry_run_broken_file_lists_each_problem() -> None:
    assert run_command(["mailroom.py", "send", "issues/broken_issue.md", "--dry-run", "--run-date", "2026-11-20"]) == "no first_name\nlink not https"


def test_send_dry_run_no_preview_file_is_preview_missing() -> None:
    assert run_command(["mailroom.py", "send", "issues/no_preview_issue.md", "--dry-run", "--run-date", "2026-11-20"]) == "preview missing"


# Import rule (from the user):
# A row is accepted only if it has an email address, one of our three groups
# (new-boiler-enquiry, landlord, annual-service), a real date, and consent that is not empty.
# "import FILE" prints each row as accepted or rejected, with the reason.
# The user's predictions for data/new-signups.csv:
#   accepted: Maria, Sara, Ines
#   rejected: Omar, Lena, Kofi, Hana, Tom
# Future date rule (from the user, 2026-12-12): a joined_on after the run date is rejected.
# This changed Tom (2027-01-15) from accepted to rejected.
# The run date comes from "--run-date YYYY-MM-DD"; if it is not given, it is today's date.
# Email rule (from the user, 2026-12-13): the email must be one of ours (see the end of this file).
# This changed Sara (sara.ali@gmail.example) from accepted to rejected.
def test_import_accepts_maria() -> None:
    assert "accepted: Maria" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


def test_import_rejects_sara() -> None:
    assert "rejected: Sara" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


def test_import_rejects_tom_for_future_date() -> None:
    assert "rejected: Tom" in run_command(["mailroom.py", "import", "data/new-signups.csv", "--run-date", "2026-12-12"])


def test_import_accepts_ines() -> None:
    assert "accepted: Ines" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


def test_import_rejects_omar() -> None:
    assert "rejected: Omar" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


def test_import_rejects_lena() -> None:
    assert "rejected: Lena" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


def test_import_rejects_kofi() -> None:
    assert "rejected: Kofi" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


def test_import_rejects_hana() -> None:
    assert "rejected: Hana" in run_command(["mailroom.py", "import", "data/new-signups.csv"])


# Date format rule (from the user): joined_on must be written as YYYY-MM-DD, or the row is rejected.
# data/number-date-signup.csv has one row, with joined_on written as 0.
def test_import_rejects_joined_on_written_as_a_number() -> None:
    assert "rejected: Nadia" in run_command(["mailroom.py", "import", "data/number-date-signup.csv", "--run-date", "2026-12-12"])


# First name rule (written by the agent at the user's request, 2026-12-12):
# a subscriber's first name must have at least one character that is not a space,
# or the row is rejected. The last name may be blank, because the newsletter greets
# the reader by first name only.
# data/blank-name-signups.csv has three rows: Khan (first name empty), Bilal (last name
# empty), Malik (first name is three spaces). The report prints first name, a space, then
# last name, so a blank first name leaves two spaces before the last name.
def test_import_rejects_empty_first_name() -> None:
    assert "rejected:  Khan (first_name:" in run_command(["mailroom.py", "import", "data/blank-name-signups.csv", "--run-date", "2026-12-12"])


def test_import_accepts_empty_last_name() -> None:
    assert "accepted: Bilal" in run_command(["mailroom.py", "import", "data/blank-name-signups.csv", "--run-date", "2026-12-12"])


def test_import_rejects_first_name_of_only_spaces() -> None:
    assert "rejected:  Malik (first_name:" in run_command(["mailroom.py", "import", "data/blank-name-signups.csv", "--run-date", "2026-12-12"])


# Spaces rule (first name rule extended to consent by the user, 2026-12-12):
# first_name and consent must each have at least one character that is not a space,
# or the Subscriber model itself refuses the row. Spaces around a first name are
# removed, so " Sara " is held as "Sara".
# These tests give the row straight to the model, without read_rows.
def test_model_refuses_first_name_of_only_spaces() -> None:
    row: dict[str, str] = {"first_name": "   ", "last_name": "Malik", "email": "malik@example.com", "group": "landlord", "joined_on": "2026-11-10", "consent": "waitlist form"}
    with pytest.raises(ValidationError):
        Subscriber.model_validate(row)


def test_model_refuses_consent_of_only_spaces() -> None:
    row: dict[str, str] = {"first_name": "Bilal", "last_name": "Malik", "email": "malik@example.com", "group": "landlord", "joined_on": "2026-11-10", "consent": "   "}
    with pytest.raises(ValidationError):
        Subscriber.model_validate(row)


def test_model_trims_spaces_around_first_name() -> None:
    row: dict[str, str] = {"first_name": " Sara ", "last_name": "Ali", "email": "sara.ali@example.com", "group": "landlord", "joined_on": "2026-11-10", "consent": "waitlist form"}
    assert Subscriber.model_validate(row).first_name == "Sara"


# Consent rule (from the user, 2026-12-12): consent is valid only when it is exactly
# "waitlist form". Capitals count, so "Waitlist Form" is rejected.
# This is stricter than the import rule above, which only said "not empty".
def test_model_accepts_consent_waitlist_form() -> None:
    row: dict[str, str] = {"first_name": "Nadia", "last_name": "Khan", "email": "nadia.khan@example.com", "group": "landlord", "joined_on": "2026-11-08", "consent": "waitlist form"}
    assert Subscriber.model_validate(row).consent == "waitlist form"


def test_model_refuses_consent_no() -> None:
    row: dict[str, str] = {"first_name": "Nadia", "last_name": "Khan", "email": "nadia.khan@example.com", "group": "landlord", "joined_on": "2026-11-08", "consent": "no"}
    with pytest.raises(ValidationError):
        Subscriber.model_validate(row)


def test_model_refuses_consent_yes() -> None:
    row: dict[str, str] = {"first_name": "Nadia", "last_name": "Khan", "email": "nadia.khan@example.com", "group": "landlord", "joined_on": "2026-11-08", "consent": "yes"}
    with pytest.raises(ValidationError):
        Subscriber.model_validate(row)


def test_model_refuses_consent_phone_call() -> None:
    row: dict[str, str] = {"first_name": "Nadia", "last_name": "Khan", "email": "nadia.khan@example.com", "group": "landlord", "joined_on": "2026-11-08", "consent": "phone call"}
    with pytest.raises(ValidationError):
        Subscriber.model_validate(row)


def test_model_refuses_consent_with_capitals() -> None:
    row: dict[str, str] = {"first_name": "Nadia", "last_name": "Khan", "email": "nadia.khan@example.com", "group": "landlord", "joined_on": "2026-11-08", "consent": "Waitlist Form"}
    with pytest.raises(ValidationError):
        Subscriber.model_validate(row)


# Email rule (from the user, 2026-12-13): a subscriber's email must end with
# @example.com, @example.org or @example.net. The rule looks at one field of one record,
# so the Subscriber model itself refuses any other email, and the error names the email field.
def test_model_accepts_email_at_example_com() -> None:
    row: dict[str, str] = {"first_name": "Maria", "last_name": "Lopez", "email": "maria.lopez@example.com", "group": "landlord", "joined_on": "2026-11-02", "consent": "waitlist form"}
    assert Subscriber.model_validate(row).email == "maria.lopez@example.com"


def test_model_accepts_email_at_example_org() -> None:
    row: dict[str, str] = {"first_name": "Nadia", "last_name": "Khan", "email": "nadia.khan@example.org", "group": "landlord", "joined_on": "2026-11-09", "consent": "waitlist form"}
    assert Subscriber.model_validate(row).email == "nadia.khan@example.org"


def test_model_accepts_email_at_example_net() -> None:
    row: dict[str, str] = {"first_name": "Ines", "last_name": "Costa", "email": "ines.costa@example.net", "group": "annual-service", "joined_on": "2026-11-07", "consent": "waitlist form"}
    assert Subscriber.model_validate(row).email == "ines.costa@example.net"


def test_model_refuses_email_that_is_not_ours() -> None:
    row: dict[str, str] = {"first_name": "Sara", "last_name": "Ali", "email": "sara.ali@gmail.example", "group": "new-boiler-enquiry", "joined_on": "2026-11-06", "consent": "waitlist form"}
    fields: list[str] = []
    try:
        Subscriber.model_validate(row)
    except ValidationError as error:
        for problem in error.errors():
            fields.append(str(problem["loc"][0]))
    assert fields == ["email"]


# Check and send agree (rule from the user, 2026-12-13): "check" refuses every issue that
# "send --dry-run" refuses, with the same text.
# The case is issues/issue-01.md with one line about a tap added right after the greeting line.
# Each test builds that file in tmp_path, so nothing new goes in issues/.
def test_check_finds_out_of_scope_word(tmp_path: Path) -> None:
    text: str = Path("issues/issue-01.md").read_text(encoding="utf-8")
    tap_issue: Path = tmp_path / "tap_issue.md"
    tap_issue.write_text(text.replace("Hi {{first_name}},\n", "Hi {{first_name}},\nWe can also fix the tap in your kitchen.\n"), encoding="utf-8")
    assert run_command(["mailroom.py", "check", str(tap_issue)]) == "Not OK: out-of-scope word: tap"


def test_check_out_of_scope_word_exits_1(tmp_path: Path) -> None:
    text: str = Path("issues/issue-01.md").read_text(encoding="utf-8")
    tap_issue: Path = tmp_path / "tap_issue.md"
    tap_issue.write_text(text.replace("Hi {{first_name}},\n", "Hi {{first_name}},\nWe can also fix the tap in your kitchen.\n"), encoding="utf-8")
    assert check_exit_code(run_command(["mailroom.py", "check", str(tap_issue)])) == 1


# Same-day rule (from the user, 2026-12-13): a joined_on equal to the run date is accepted.
# Only a joined_on after the run date is rejected. Ines joined on 2026-11-07.
def test_import_accepts_joined_on_equal_to_run_date() -> None:
    assert "accepted: Ines" in run_command(["mailroom.py", "import", "data/new-signups.csv", "--run-date", "2026-11-07"])


# Errors as design (rules from the user, 2026-12-14, lab step 13):
# - Reading the list gives the good subscribers plus every problem, each with its line
#   number in the file (the header is line 1) and its field.
# - A row with a problem: the command prints every problem and ends with exit code 1.
#   "subscribers" and "groups" then print the count of the good rows; "send --dry-run" stops.
# - A joined_on after the run date is a problem for every command that reads the list.
# - A missing file, a missing column or an extra column: one plain sentence, exit code 2.
#   The six columns may be in any order.
# run_with_code(args, list_path) gives the text and the exit code of one command. list_path is
# the subscriber list, so a test can use a copy in tmp_path.
def write_list_without_toms_email(tmp_path: Path) -> str:
    text: str = Path(PATH).read_text(encoding="utf-8")
    bad_list: Path = tmp_path / "bad_list.csv"
    bad_list.write_text(text.replace("tom.becker@example.com", ""), encoding="utf-8")
    return str(bad_list)


BLANK_EMAIL: str = "line 3, email: value is not a valid email address: An email address must have an @-sign."


def test_read_list_gives_the_2_good_subscribers() -> None:
    names: list[str] = []
    for subscriber in read_list("data/new-signups.csv", date(2026, 11, 20)).subscribers:
        names.append(subscriber.first_name)
    assert names == ["Maria", "Ines"]


def test_read_list_gives_6_problems_with_line_and_field() -> None:
    found: list[str] = []
    for problem in read_list("data/new-signups.csv", date(2026, 11, 20)).problems:
        found.append(str(problem.line) + " " + problem.field)
    assert found == ["3 email", "4 consent", "5 group", "6 joined_on", "7 email", "8 joined_on"]


def test_line_number_counts_blank_lines(tmp_path: Path) -> None:
    gap_list: Path = tmp_path / "gap_list.csv"
    gap_list.write_text("first_name,last_name,email,group,joined_on,consent\n\nTom,Becker,,landlord,2026-09-22,waitlist form\n", encoding="utf-8")
    assert read_list(str(gap_list), date(2026, 11, 20)).problems[0].line == 3


def test_import_shows_kofis_line_and_field() -> None:
    result: CommandResult = run_with_code(["mailroom.py", "import", "data/new-signups.csv", "--run-date", "2026-11-20"], PATH)
    assert "line 5, rejected: Kofi Mensah (group: Input should be 'new-boiler-enquiry', 'landlord' or 'annual-service')" in result.text


def test_import_shows_toms_line_and_field() -> None:
    result: CommandResult = run_with_code(["mailroom.py", "import", "data/new-signups.csv", "--run-date", "2026-11-20"], PATH)
    assert "line 8, rejected: Tom Lee (joined_on: date is in the future)" in result.text


def test_import_with_problems_exits_1() -> None:
    assert run_with_code(["mailroom.py", "import", "data/new-signups.csv", "--run-date", "2026-11-20"], PATH).exit_code == 1


def test_import_with_no_problems_exits_0() -> None:
    assert run_with_code(["mailroom.py", "import", PATH, "--run-date", "2026-11-20"], PATH).exit_code == 0


def test_import_missing_file_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "import", "data/nope.csv"], PATH) == CommandResult(text="File is missing: data/nope.csv", exit_code=2)


def test_check_missing_issue_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "check", "issues/nope.md"], PATH) == CommandResult(text="File is missing: issues/nope.md", exit_code=2)


def test_send_missing_issue_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "send", "issues/nope.md", "--dry-run"], PATH) == CommandResult(text="File is missing: issues/nope.md", exit_code=2)


def test_subscribers_missing_list_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers"], "data/nope.csv") == CommandResult(text="File is missing: data/nope.csv", exit_code=2)


def test_import_missing_column_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    no_email: Path = tmp_path / "no_email.csv"
    no_email.write_text("first_name,last_name,group,joined_on,consent\nMaria,Lopez,landlord,2026-11-02,waitlist form\n", encoding="utf-8")
    assert run_with_code(["mailroom.py", "import", str(no_email)], PATH) == CommandResult(text="Column is missing: email", exit_code=2)


def test_import_extra_column_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    with_phone: Path = tmp_path / "with_phone.csv"
    with_phone.write_text("first_name,last_name,email,group,joined_on,consent,phone\nMaria,Lopez,maria.lopez@example.com,landlord,2026-11-02,waitlist form,none\n", encoding="utf-8")
    assert run_with_code(["mailroom.py", "import", str(with_phone)], PATH) == CommandResult(text="No extra column: phone", exit_code=2)


def test_import_accepts_columns_in_another_order(tmp_path: Path) -> None:
    other_order: Path = tmp_path / "other_order.csv"
    other_order.write_text("email,first_name,last_name,consent,group,joined_on\nmaria.lopez@example.com,Maria,Lopez,waitlist form,landlord,2026-11-02\n", encoding="utf-8")
    assert run_with_code(["mailroom.py", "import", str(other_order), "--run-date", "2026-11-20"], PATH) == CommandResult(text="accepted: Maria Lopez", exit_code=0)


def test_subscribers_with_all_rows_good_exits_0() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-11-20"], PATH) == CommandResult(text="Total subscribers: 24", exit_code=0)


def test_subscribers_with_a_bad_row_shows_problem_then_total(tmp_path: Path) -> None:
    bad_list: str = write_list_without_toms_email(tmp_path)
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-11-20"], bad_list) == CommandResult(text=BLANK_EMAIL + "\nTotal subscribers: 23", exit_code=1)


def test_since_days_with_a_bad_row_shows_problem_then_count(tmp_path: Path) -> None:
    bad_list: str = write_list_without_toms_email(tmp_path)
    assert run_with_code(["mailroom.py", "subscribers", "--since-days", "30", "--run-date", "2026-11-20"], bad_list) == CommandResult(text=BLANK_EMAIL + "\nJoined in last 30 days: 7", exit_code=1)


# The groups stay in CSV order of the good rows. Without Tom, the first annual-service row comes before the first landlord row.
def test_groups_with_a_bad_row_shows_problem_then_groups(tmp_path: Path) -> None:
    bad_list: str = write_list_without_toms_email(tmp_path)
    assert run_with_code(["mailroom.py", "groups", "--run-date", "2026-11-20"], bad_list) == CommandResult(text=BLANK_EMAIL + "\nnew-boiler-enquiry: 8\nannual-service: 8\nlandlord: 7", exit_code=1)


def test_send_with_a_bad_row_shows_only_the_problem(tmp_path: Path) -> None:
    bad_list: str = write_list_without_toms_email(tmp_path)
    assert run_with_code(["mailroom.py", "send", "issues/issue-01.md", "--dry-run", "--run-date", "2026-11-20"], bad_list) == CommandResult(text=BLANK_EMAIL, exit_code=1)


# With run date 2026-11-18, only Kwame (line 16, joined 2026-11-19) is in the future.
def test_subscribers_reports_a_future_date() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-11-18"], PATH) == CommandResult(text="line 16, joined_on: date is in the future\nTotal subscribers: 23", exit_code=1)


# A mistyped flag (rule from the user, 2026-12-14, fix 5):
# Rule: a wrong or missing value after --run-date or --since-days gives one plain sentence
# that starts with the flag, and exit code 2. This holds for every command that reads the flag.
def test_run_date_that_is_not_real_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-02-30"], PATH) == CommandResult(text="--run-date: not a real date, use YYYY-MM-DD: 2026-02-30", exit_code=2)


def test_run_date_with_nothing_after_it_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--run-date"], PATH) == CommandResult(text="--run-date: date is missing", exit_code=2)


def test_since_days_that_is_not_a_number_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-11-20", "--since-days", "abc"], PATH) == CommandResult(text="--since-days: not a whole number: abc", exit_code=2)


def test_since_days_with_nothing_after_it_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-11-20", "--since-days"], PATH) == CommandResult(text="--since-days: number is missing", exit_code=2)


def test_next_send_run_date_that_is_not_real_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "next_send", "--run-date", "2026-02-30"], PATH) == CommandResult(text="--run-date: not a real date, use YYYY-MM-DD: 2026-02-30", exit_code=2)


# The range of --since-days (rule from the user, 2026-12-14, fix 6):
# Rule: --since-days allows 0 to 365. 0 means joined on the run date. A number outside that
# range gives one plain sentence that says what to use, and exit code 2.
def test_since_days_below_0_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--since-days", "-5", "--run-date", "2026-11-20"], PATH) == CommandResult(text="--since-days: must be 0 or more: -5", exit_code=2)


def test_since_days_far_above_365_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--since-days", "999999", "--run-date", "2026-11-20"], PATH) == CommandResult(text="--since-days: must be 365 or less: 999999", exit_code=2)


def test_since_days_366_is_one_sentence_and_exit_2() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--since-days", "366", "--run-date", "2026-11-20"], PATH) == CommandResult(text="--since-days: must be 365 or less: 366", exit_code=2)


def test_since_days_365_is_allowed() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--since-days", "365", "--run-date", "2026-11-20"], PATH) == CommandResult(text="Joined in last 365 days: 24", exit_code=0)


# Only Kwame joined on 2026-11-19.
def test_since_days_0_counts_who_joined_on_the_run_date() -> None:
    assert run_with_code(["mailroom.py", "subscribers", "--since-days", "0", "--run-date", "2026-11-19"], PATH) == CommandResult(text="Joined in last 0 days: 1", exit_code=0)


# A row with too many values (rule from the user, 2026-12-14, fix 7):
# Rule: a row with more than 6 values is refused with one problem that gives the count and
# what to fix. Its other fields are not checked, because a stray comma moves every value
# after it into the wrong column. The exit code is 1.
def write_signups(tmp_path: Path, rows: str) -> str:
    signups: Path = tmp_path / "signups.csv"
    signups.write_text("first_name,last_name,email,group,joined_on,consent\n" + rows, encoding="utf-8")
    return str(signups)


def test_import_refuses_a_row_with_an_extra_value(tmp_path: Path) -> None:
    path: str = write_signups(tmp_path, "Maria,Lopez,maria.lopez@example.com,landlord,2026-11-02,waitlist form,surprise\n")
    assert run_with_code(["mailroom.py", "import", path, "--run-date", "2026-11-20"], PATH) == CommandResult(text="line 2, rejected: Maria Lopez (row: 7 values, expected 6, check for an extra comma)", exit_code=1)


def test_import_refuses_a_row_that_ends_with_a_comma(tmp_path: Path) -> None:
    path: str = write_signups(tmp_path, "Maria,Lopez,maria.lopez@example.com,landlord,2026-11-02,waitlist form,\nInes,Costa,ines.costa@example.com,annual-service,2026-11-07,waitlist form\n")
    assert run_with_code(["mailroom.py", "import", path, "--run-date", "2026-11-20"], PATH) == CommandResult(text="line 2, rejected: Maria Lopez (row: 7 values, expected 6, check for an extra comma)\naccepted: Ines Costa", exit_code=1)


# The comma inside the last name moves every later value one column along.
def test_a_row_with_a_stray_comma_has_only_the_count_problem(tmp_path: Path) -> None:
    path: str = write_signups(tmp_path, "Maria,Lopez,Garcia,maria.lopez@example.com,landlord,2026-11-02,waitlist form\n")
    assert run_with_code(["mailroom.py", "import", path, "--run-date", "2026-11-20"], PATH) == CommandResult(text="line 2, rejected: Maria Lopez (row: 7 values, expected 6, check for an extra comma)", exit_code=1)


def test_subscribers_reports_a_row_with_an_extra_value(tmp_path: Path) -> None:
    path: str = write_signups(tmp_path, "Maria,Lopez,maria.lopez@example.com,landlord,2026-11-02,waitlist form,surprise\nInes,Costa,ines.costa@example.com,annual-service,2026-11-07,waitlist form\n")
    assert run_with_code(["mailroom.py", "subscribers", "--run-date", "2026-11-20"], path) == CommandResult(text="line 2, row: 7 values, expected 6, check for an extra comma\nTotal subscribers: 1", exit_code=1)


# A file saved by Excel (rule from the user, 2026-12-15, fix 8):
# Rule: a file that starts with the invisible mark (BOM) is read exactly like the same file
# without it. This holds for subscriber lists and issue files.
def test_import_reads_a_list_that_starts_with_the_mark(tmp_path: Path) -> None:
    excel_list: Path = tmp_path / "excel_list.csv"
    excel_list.write_text("first_name,last_name,email,group,joined_on,consent\nMaria,Lopez,maria.lopez@example.com,landlord,2026-11-02,waitlist form\n", encoding="utf-8-sig")
    assert run_with_code(["mailroom.py", "import", str(excel_list), "--run-date", "2026-11-20"], PATH) == CommandResult(text="accepted: Maria Lopez", exit_code=0)


def test_check_reads_an_issue_that_starts_with_the_mark(tmp_path: Path) -> None:
    excel_issue: Path = tmp_path / "excel_issue.md"
    excel_issue.write_text(Path("issues/issue-01.md").read_text(encoding="utf-8"), encoding="utf-8-sig")
    assert run_with_code(["mailroom.py", "check", str(excel_issue)], PATH) == CommandResult(text="OK", exit_code=0)


# A file that cannot be read (rule from the user, 2026-12-15, fix 9):
# Rule: a list or issue file that is not UTF-8 gives "File is not UTF-8 text, save it again
# as UTF-8: PATH". A path that cannot be opened (a folder, no right to read it, or a file
# another program has locked) gives "File cannot be opened: PATH". Both end with exit code 2.
# "cp1252" is what Excel uses for a plain "CSV" on Windows; its é is not valid UTF-8.
def test_import_list_that_is_not_utf_8_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    old_list: Path = tmp_path / "old_list.csv"
    old_list.write_text("first_name,last_name,email,group,joined_on,consent\nZoé,Lopez,zoe.lopez@example.com,landlord,2026-11-02,waitlist form\n", encoding="cp1252")
    assert run_with_code(["mailroom.py", "import", str(old_list)], PATH) == CommandResult(text="File is not UTF-8 text, save it again as UTF-8: " + str(old_list), exit_code=2)


def test_check_issue_that_is_not_utf_8_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    old_issue: Path = tmp_path / "old_issue.md"
    old_issue.write_text("Subject: Café news\n", encoding="cp1252")
    assert run_with_code(["mailroom.py", "check", str(old_issue)], PATH) == CommandResult(text="File is not UTF-8 text, save it again as UTF-8: " + str(old_issue), exit_code=2)


def test_import_folder_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    assert run_with_code(["mailroom.py", "import", str(tmp_path)], PATH) == CommandResult(text="File cannot be opened: " + str(tmp_path), exit_code=2)


def test_subscribers_with_a_folder_as_the_list_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    assert run_with_code(["mailroom.py", "subscribers"], str(tmp_path)) == CommandResult(text="File cannot be opened: " + str(tmp_path), exit_code=2)


def test_check_folder_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    assert run_with_code(["mailroom.py", "check", str(tmp_path)], PATH) == CommandResult(text="File cannot be opened: " + str(tmp_path), exit_code=2)


def test_send_folder_is_one_sentence_and_exit_2(tmp_path: Path) -> None:
    assert run_with_code(["mailroom.py", "send", str(tmp_path), "--dry-run"], PATH) == CommandResult(text="File cannot be opened: " + str(tmp_path), exit_code=2)


# Send plan rule (from the user):
# "send FILE --dry-run" checks the issue first, then writes plan.json in the outbox folder:
# the run date, and one entry per subscriber with to, subject and the text with every placeholder filled
# (first name, company address, unsubscribe link). An issue that fails the check writes no plan.
# Each test uses its own temporary outbox, so it never touches the real one.
def read_plan_entries(outbox: str) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = json.loads(Path(outbox + "/plan.json").read_text(encoding="utf-8"))["entries"]
    return entries


def test_send_plan_has_24_entries(tmp_path: Path) -> None:
    outbox: str = str(tmp_path / "outbox")
    run_with_outbox(["mailroom.py", "send", "issues/issue-01.md", "--dry-run", "--run-date", "2026-12-07"], PATH, outbox)
    assert len(read_plan_entries(outbox)) == 24


def test_send_plan_first_entry_is_to_ayesha(tmp_path: Path) -> None:
    outbox: str = str(tmp_path / "outbox")
    run_with_outbox(["mailroom.py", "send", "issues/issue-01.md", "--dry-run", "--run-date", "2026-12-07"], PATH, outbox)
    assert read_plan_entries(outbox)[0]["to"] == "ayesha.khan@example.com"


def test_send_plan_first_text_says_hi_ayesha(tmp_path: Path) -> None:
    outbox: str = str(tmp_path / "outbox")
    run_with_outbox(["mailroom.py", "send", "issues/issue-01.md", "--dry-run", "--run-date", "2026-12-07"], PATH, outbox)
    assert "Hi Ayesha" in read_plan_entries(outbox)[0]["text"]


def test_send_issue_that_fails_the_check_writes_no_plan(tmp_path: Path) -> None:
    outbox: str = str(tmp_path / "outbox")
    run_with_outbox(["mailroom.py", "send", "issues/broken_issue.md", "--dry-run", "--run-date", "2026-12-07"], PATH, outbox)
    with pytest.raises(FileNotFoundError):
        Path(outbox + "/plan.json").read_text(encoding="utf-8")


# Sending one email (rule from the user, 2026-12-16, lab step 15):
# "send-one FILE --to EMAIL" sends one email to the practice server, then reads it back. It prints
# the status code, the id and the email's own status, one per line.
# Rule: the server must be localhost, and the recipient must be at @example.com, @example.org,
# @example.net or @resend.dev. Anything else is refused with one sentence and exit code 2,
# before any request is made.
# Rule: the greeting uses the subscriber's first name. An address that is not on the subscriber
# list gets "Dear Customer" in its place.
# Rule: an issue that fails the check, or a list with a bad row, sends nothing.
# These tests never need the practice server: each pretend server below answers instead.
LOCAL_URL: str = "http://localhost:4000"
SENT: CommandResult = CommandResult(text="200\nabc\nemail.delivered", exit_code=0)


def pretend_server(request: httpx.Request) -> httpx.Response:
    if request.method == "POST":
        return httpx.Response(200, json={"id": "abc"})
    return httpx.Response(200, json={"id": "abc", "last_event": "email.delivered"})


# Stops the test if any request is made.
def no_request_allowed(request: httpx.Request) -> httpx.Response:
    raise AssertionError("a request was made: " + request.method + " " + str(request.url))


# Gives back the greeting of the email it was sent as the id, so a test can read it in the output.
def greeting_server(request: httpx.Request) -> httpx.Response:
    if request.method == "POST":
        email: dict[str, str] = json.loads(request.content)
        return httpx.Response(200, json={"id": email["text"].strip().split("\n")[0]})
    return pretend_server(request)


# Gives back the key and the sender it was sent as the id.
def key_and_sender_server(request: httpx.Request) -> httpx.Response:
    if request.method == "POST":
        email: dict[str, str] = json.loads(request.content)
        return httpx.Response(200, json={"id": request.headers["Authorization"] + " " + email["from"]})
    return pretend_server(request)


def send_one_args(issue_path: str, to: str) -> list[str]:
    return ["mailroom.py", "send-one", issue_path, "--to", to, "--run-date", "2026-12-07"]


def test_send_one_prints_status_code_id_and_email_status() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(pretend_server))) == SENT


def test_send_one_accepts_example_com() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "ayesha.khan@example.com"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(pretend_server))) == SENT


def test_send_one_accepts_example_org() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "ayesha.khan@example.org"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(pretend_server))) == SENT


def test_send_one_accepts_example_net() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "ayesha.khan@example.net"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(pretend_server))) == SENT


def test_send_one_refuses_the_real_resend_server() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, "https://api.resend.com", "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="Server is not localhost: https://api.resend.com", exit_code=2)


def test_send_one_refuses_a_server_that_only_starts_with_localhost() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, "http://localhost.example.com:4000", "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="Server is not localhost: http://localhost.example.com:4000", exit_code=2)


def test_send_one_refuses_127_0_0_1() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, "http://127.0.0.1:4000", "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="Server is not localhost: http://127.0.0.1:4000", exit_code=2)


def test_send_one_refuses_a_recipient_that_only_ends_like_ours() -> None:
    assert run_send_one(send_one_args("issues/issue-01.md", "someone@notexample.com"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="Recipient is not allowed: someone@notexample.com", exit_code=2)


def test_send_one_without_to_says_email_is_missing() -> None:
    assert run_send_one(["mailroom.py", "send-one", "issues/issue-01.md"], PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="--to: email is missing", exit_code=2)


def test_send_one_with_nothing_after_to_says_email_is_missing() -> None:
    assert run_send_one(["mailroom.py", "send-one", "issues/issue-01.md", "--to"], PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="--to: email is missing", exit_code=2)


def test_send_one_greets_a_subscriber_by_first_name() -> None:
    assert "\nHi Ayesha,\n" in run_send_one(send_one_args("issues/issue-01.md", "ayesha.khan@example.com"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(greeting_server))).text


def test_send_one_greets_an_address_not_on_the_list_as_dear_customer() -> None:
    assert "\nHi Dear Customer,\n" in run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(greeting_server))).text


def test_send_one_sends_the_key_as_bearer_and_comes_from_onboarding() -> None:
    assert "\nBearer re_practice onboarding@resend.dev\n" in run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(key_and_sender_server))).text


def test_send_one_issue_that_fails_the_check_sends_nothing() -> None:
    assert run_send_one(send_one_args("issues/broken_issue.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text="no first_name\nlink not https", exit_code=1)


def test_send_one_list_with_a_bad_row_sends_nothing(tmp_path: Path) -> None:
    bad_list: str = write_list_without_toms_email(tmp_path)
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), bad_list, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(no_request_allowed))) == CommandResult(text=BLANK_EMAIL, exit_code=1)


# When a send fails (rule from the user, 2026-12-16, lab step 16):
# Rule: when the server answers 422, send-one prints the server's own message, exit code 1.
# Rule: when the server answers a send with 401, send-one says the server refused the key, shows
# the server's own message and says to check RESEND_API_KEY, exit code 1.
# Rule: when the server answers 404, send-one says the email id is unknown, exit code 1.
# Rule: when there is no connection, send-one says the practice server is not running and how to
# start it, exit code 2.
# Rule: a failed request is sent once. Nothing is retried.
NOT_RUNNING: str = "Practice server is not running. Start it with: npx emulate@0.12.3 start --service resend"


# A pretend server that fails. It writes down the method of every request it gets.
class FailingServer:
    def __init__(self) -> None:
        self.requests: list[str] = []

    def missing_subject(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request.method)
        return httpx.Response(422, json={"statusCode": 422, "name": "validation_error", "message": "Missing required field: subject"})

    def invalid_key(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request.method)
        return httpx.Response(401, json={"statusCode": 401, "name": "validation_error", "message": "API key is invalid"})

    # Accepts the email, then does not know its id.
    def unknown_id(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request.method)
        if request.method == "POST":
            return httpx.Response(200, json={"id": "does-not-exist"})
        return httpx.Response(404, json={"statusCode": 404, "name": "not_found", "message": "Email not found"})

    def not_running(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request.method)
        raise httpx.ConnectError("No connection could be made")


def test_send_one_422_shows_the_servers_message() -> None:
    server: FailingServer = FailingServer()
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.missing_subject))) == CommandResult(text="Server refused the email: Missing required field: subject", exit_code=1)


def test_send_one_422_is_sent_once() -> None:
    server: FailingServer = FailingServer()
    run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.missing_subject)))
    assert server.requests == ["POST"]


def test_send_one_401_says_to_check_the_key() -> None:
    server: FailingServer = FailingServer()
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.invalid_key))) == CommandResult(text="Server refused the key: API key is invalid. Check RESEND_API_KEY", exit_code=1)


def test_send_one_401_is_sent_once() -> None:
    server: FailingServer = FailingServer()
    run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.invalid_key)))
    assert server.requests == ["POST"]


def test_send_one_404_says_the_id_is_unknown() -> None:
    server: FailingServer = FailingServer()
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.unknown_id))) == CommandResult(text="Unknown email id: does-not-exist", exit_code=1)


def test_send_one_404_is_asked_once() -> None:
    server: FailingServer = FailingServer()
    run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.unknown_id)))
    assert server.requests == ["POST", "GET"]


def test_send_one_no_connection_says_how_to_start_the_server() -> None:
    server: FailingServer = FailingServer()
    assert run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.not_running))) == CommandResult(text=NOT_RUNNING, exit_code=2)


def test_send_one_no_connection_is_tried_once() -> None:
    server: FailingServer = FailingServer()
    run_send_one(send_one_args("issues/issue-01.md", "delivered@resend.dev"), PATH, LOCAL_URL, "re_practice", httpx.Client(transport=httpx.MockTransport(server.not_running)))
    assert server.requests == ["POST"]
