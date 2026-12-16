# Predictions

Before running any code, write your guess here. After running it, add what actually happened.

<!-- Copy this block for each new prediction:

## Step N: short title

**Command:**

**My prediction:**

**Actual result:**

**Was I right?**

-->

## Step 2: count the subscribers

**Command:** `uv run mailroom.py subscribers` (and `uv run checks.py`)

**Checks run before mailroom.py existed:** I guessed every assert would be false and then "All checks passed." would print. Actual: it stopped at line 1 with `ModuleNotFoundError: No module named 'mailroom'`. No assert ran and nothing was printed. Right that it fails, wrong about how.

**My prediction:** 24 subscribers in total, and 8 in each of the three groups (new-boiler-enquiry, landlord, annual-service).

**Guess after mailroom.py was written:** checks.py prints "true true true" and then "All checks passed."; `mailroom.py subscribers` prints nothing because main() only runs on import; not sure what the `subscribers` word does.

**Actual result:**
- `uv run checks.py` printed only `All checks passed.` (an assert that passes prints nothing).
- `uv run mailroom.py subscribers` printed `Total subscribers: 24` and then one line per group: `new-boiler-enquiry: 8`, `landlord: 8`, `annual-service: 8`.

**Was I right?** Counts: yes, 24 in total and 8 per group. Checks passing: yes. Wrong that asserts print "true", and wrong that mailroom.py prints nothing. Run directly, `__name__` is `"__main__"`, so main() runs. It is on import that main() does not run.

## Step 2 fix: add type hints

**Command:** `uv run checks.py` and `uv run mailroom.py subscribers`

**My prediction:** checks.py prints "All checks passed."; mailroom.py prints nothing, because `def main() -> None` returns nothing.

**Actual result:** checks.py printed `All checks passed.` and mailroom.py printed the same four lines as before (total 24, then 8 per group).

**Was I right?** Checks: yes. mailroom.py: no. `-> None` means main() *returns* nothing, not that it *prints* nothing. `print` still shows text. Type hints don't change what the code does.

## Step 2 rewrite: count with book tools (lesson 13.8)

**Pathlib demo:** guessed `lines[0]` prints the header line. Right. Guessed `len(lines)` is 25: it was 26, because the file ends with a newline and `split("\n")` leaves an empty `""` last item (guessed correctly that `lines[25]` is empty). Guessed that removing `from pathlib import Path` gives "Path is not defined" on line 3: right error (`NameError`), but line 2, because deleting line 1 moved every line up.

**Command:** `uv run python mailroom.py`

**Checks with placeholder functions:** guessed it stops at line 15 with an error. Right: `AssertionError` at line 15, `assert count_subscribers(PATH) == 24`.

**My prediction (real code):** it finishes and prints `All checks passed.`; `parts[3]` is the group column.

**Actual result:** `All checks passed.`

**Was I right?** Yes, all of it.

## Step 2 checks move: checks back in checks.py

**Command:** `uv run python checks.py`, then `uv run python mailroom.py`

**My prediction:** checks.py prints `All checks passed.`; mailroom.py prints nothing.

**Actual result:** checks.py printed `All checks passed.`; mailroom.py printed nothing. Both finished with no error.

**Was I right?** Yes. mailroom.py now holds only `PATH` and two functions, and nothing calls them, so it prints nothing. No `__name__` guard is needed yet.

## Step 4: checks before the code

**Command:** `uv run python checks.py` (Step 4 checks written, `count_joined_since` and `next_send` not in `mailroom.py` yet)

**My prediction:** error at line 1; "not defined" for `count_joined_since` and `next_send`.

**Actual result:** stopped at line 1 with `ImportError: cannot import name 'count_joined_since' from 'mailroom'`.

**Was I right?** Line: yes. Error type: no, it is `ImportError`, not a "not defined" (`NameError`). Python stops at the first missing name, so only `count_joined_since` is named, not `next_send`.

## Step 4: date demo (lesson 13.9 tools)

**My prediction:** `2026-10-21`, `True`, `True`, `0` (thought 1 Dec 2026 is a Monday), `2026, 12, 7`.

**Actual result:** `2026-10-21`, `True`, `False`, `1`, `2026-12-07`.

**Was I right?** `back` and the first comparison: yes. `2026-10-20 >= 2026-10-21` is `False`, because the 20th is one day before the cut-off. `1` means Tuesday, so 1 Dec 2026 is a Tuesday. `str(date)` gives ISO text with dashes, `2026-12-07`, not the numbers you pass to `date(...)`.

**Modify run:** run date `2026-11-30`, back 20 days; compare `2026-11-10` and `2026-11-11`; `first = date(2026, 12, 5)`.

**My prediction:** `2026-11-10`, `True`, `False`, `0`, `2026-12-11`.

**Actual result:** `2026-11-10`, `True`, `True`, `5`, `2026-12-11`.

**Was I right?** Lines 1, 2 and 5: yes (ISO dashes right this time). Line 3: no. The 11th is after the 10th, so `>=` is `True`, which I saw at Investigate. Line 4: 5 December 2026 is a Saturday (`5`), four days after Tuesday the 1st.

## Step 4: checks after the code

**Command:** `uv run python checks.py` (`count_joined_since` and `next_send` now in `mailroom.py`)

**My prediction:** finishes; prints `True` three times, and no other line prints.

**Actual result:** printed only `All checks passed.`, no error (exit code 0). Ran twice, same output both times.

**Was I right?** "No print statement": fair, because the agent showed only part of `checks.py` and left out line 37, `print("All checks passed.")`. That was the agent's mistake. "`True` three times": no. A passing `assert` prints nothing.

**Modify run:** line 37 removed for one run, then put back.

**My prediction:** nothing will print.

**Actual result:** no output, exit code 0.

**Was I right?** Yes. Passing asserts print nothing, so the only output ever came from line 37.

## Step 5: `date.today()` demo

**My prediction:** `2026-12-04`, `2026-12-04`, `Friday`.

**Actual result:** `2026-12-04`, `Run date: 2026-12-04`, `4` (run on 2026-12-04).

**Was I right?** Line 1: yes, `date.today()` gives today's date as ISO text when printed. Line 2: no, I left out the `"Run date: "` text joined in front. Line 3: no, `.weekday()` gives a number, and Friday is `4` (Monday is 0).

**Modify run:** `date.today("saturday")`

**My prediction:** an error, because `today()` takes no argument and I gave one.

**Actual result:** stopped at line 3 with `TypeError: date.today() takes no arguments (1 given)`.

**Was I right?** Yes. `today()` only reads the machine's clock and accepts no input. To use a date of my choice, pass it as text and use `date.fromisoformat()`, which is what `--run-date` will do.

## Step 5: `--run-date` flag demo

**Command:** `uv run python flag_demo.py next_send --run-date 2026-12-04`

**My prediction:** line 1 not guessed; `Position: 2`; `Run date: 2026-12-04`; with no date given, the `else` block runs.

**Actual result:** `['next_send', '--run-date', '2026-12-04']`, `Position: 2`, `Run date: 2026-12-04`.

**Was I right?** Lines 2 and 3: yes. `args.index("--run-date")` is 2 because `args[0]` is the file name, and `args[position + 1]` is the date. Line 1 was skipped: `args[1:]` is the list without the file name.

**Modify run:** same command without `--run-date 2026-12-04`.

**My prediction:** the `else` block runs.

**Actual result:** `['next_send']`, `No --run-date given`.

**Was I right?** Yes. `"--run-date" in args` is `False`, so the `else` block runs.

## Step 5: checks before the code

**Command:** `uv run python checks.py` (Step 5 checks added, `mailroom.py` unchanged)

**My prediction:** the first Step 5 check passes; the second gives an error because the date doesn't match the 30-day interval.

**Actual result:** stopped at line 41 (the first Step 5 check) with `AssertionError`. `All checks passed.` was not printed.

**Was I right?** No. The first check failed, not the second, and the second never ran because the run stops at the first failing assert. Corrected at Investigate: `run_command` has no `next_send` branch yet, so it returns `"Unknown command"`, which is not `"Next send: 2027-01-04"`. The 30-day interval belongs to `count_joined_since`, not to this check.

## Step 5: checks after the code

**Command:** `uv run python checks.py` (with the `next_send` branch in `run_command`)

**My prediction:** `Next send:` with a date 30 days from today; the `else` (today) block runs; nothing else appears because there is no print for passing checks.

**Actual result:** `All checks passed.`, exit code 0.

**Was I right?** Partly. Corrected at Investigate: both checks pass `--run-date`, so the `if` branch ran, not the `else` (today) branch. `run_command` only returns `"Next send: ..."`; it prints nothing, and the assert compares the text silently. `All checks passed.` comes from the `print` on the last line of `checks.py`, which runs only when every assert above it passes.

**Modify run:** `uv run mailroom.py next_send` (no `--run-date`, run on 2026-12-05)

**My prediction:** `Next send: 2027-01-04`

**Actual result:** `Next send: 2027-01-04`

**Was I right?** Yes. No `--run-date`, so the `else` branch used today's date (2026-12-05), and the first Monday of January 2027 is 2027-01-04.

## Checks after restoring Jonas's date

**Command:** `uv run python checks.py` (Jonas's `joined_on` restored from git to `2026-10-15` after testing a hand-typed `2026-02-30`)

**My prediction:** it finishes and prints that all checks pass.

**Actual result:** `All checks passed.`, exit code 0.

**Was I right?** Yes, exactly.

## Step 6: checks before the code

**Command:** `uv run python checks.py` (Step 6 checks added, `mailroom.py` unchanged)

**My prediction:** don't know.

**Actual result:** stopped at line 48 (the first Step 6 check) with `AssertionError`. `All checks passed.` was not printed.

**Was I right?** No guess to compare. `run_command` still returned `Total subscribers: 24` for every `subscribers` command, so the first Step 6 assert was false and the run stopped there.

## Step 6: checks after the code

**Command:** `uv run python checks.py` (with the `--since-days` branch in `run_command`)

**My prediction:** it finishes and prints `All checks passed.`

**Actual result:** the 30-day check passed; stopped at line 49 (the 60-day check) with `AssertionError`.

**Was I right?** No. The code and my expected answer (8) disagreed. I recounted the CSV myself and got 14, so I changed the check from 8 to 14. The code was not changed.

**Rerun:** same command, with the 60-day check expecting 14.

**My prediction:** it finishes and prints `All checks passed.`

**Actual result:** `All checks passed.`, exit code 0.

**Was I right?** Yes, exactly.

## Reading a traceback (quiz)

**Traceback:** a made-up one from `uv run mailroom.py subscribers --since-days thirty`, ending in `ValueError: invalid literal for int() with base 10: 'thirty'`, with line 58 (`days: int = int(args[position + 1])`) just above it.

**Q1, which line first?** My answer: the line that names the error type (`TypeError`, `AssertionError`). Right idea, but it is always the **last** line, not "line 3".

**Q2, where next?** My answer: the line just above it, with the file and line number. Correct.

**Q3, error type and failing line?** My answer: `ValueError`, line 58. Correct.

**Q4, where was the bad value made?** My answer: the bad value is `'thirty'` (should be `30`). Half right: the value was made on the command line (`--since-days thirty`) and came in through `sys.argv`; line 58 is only where it broke. Fix the input, not line 58.

## Step 7: string tools demo (`.lower()`, `in` on text, `.startswith()`)

**Code:** `subject = "Subject: Fix the TAP"`, then printed `subject.lower()`, `subject`, `"tap" in subject`, `"tap" in subject.lower()`, `subject.startswith("Subject:")`, `subject.startswith("subject:")`, `"tap" in "Our winter mixtape"`.

**My prediction:** `subject: fix the tap`, `Subject: Fix the TAP` (`.lower()` does not change `subject`), `False`, `True`, `True`, `False`, `False`.

**Actual result:** `subject: fix the tap`, `Subject: Fix the TAP`, `False`, `True`, `True`, `False`, `True`.

**Was I right?** Six of seven. The last one is `True`: `in` matches a piece of text, and `tap` is inside `mixtape`.

## Step 7: checks before the code

**Command:** `uv run python checks.py` (Step 7 checks added, no `check_issue` in `mailroom.py` yet)

**My prediction:** stops at line 1 with `ImportError: cannot import name 'check_issue'`.

**Actual result:** stopped at line 1 with `ImportError: cannot import name 'check_issue' from 'mailroom'`.

**Was I right?** Yes, exactly.

## Step 7: checks after the code

**Command:** `uv run python checks.py` (with `check_issue` in `mailroom.py`)

**My prediction:** it finishes and prints `All checks passed.`

**Actual result:** `All checks passed.`, exit code 0.

**Was I right?** Yes, exactly.

## Step 7: Modify run, no `.lower()`

**Change:** `small: str = text` instead of `small: str = text.lower()` (undone afterwards).

**My prediction:** the `tap` check fails.

**Actual result:** stopped at line 62 (the `TAP` check) with `AssertionError`.

**Was I right?** Yes. Without `.lower()`, `"tap"` is not inside `"TAP"`, so `check_issue` returned `OK`.

## Before Step 8: running the existing checks

**Command:** `uv run python checks.py` (21 checks, nothing changed)

**My prediction:** it finishes and prints `All checks passed.`

**Actual result:** `All checks passed.`

**Was I right?** Yes, exactly.

## Step 8: checks before the code

**Command:** `uv run python checks.py` (Step 8 `check` checks added, no `check` branch in `run_command` yet)

**My prediction:** an import error.

**Actual result:** stopped at line 69 (`check data/issue.txt`) with `AssertionError`.

**Was I right?** No. The import line only names `check_issue` and `run_command`, and both already exist, so the import works. `run_command` had no `check` branch, so it returned `Unknown command`, which is not `OK`. An `ImportError` comes only when a name in the `from mailroom import ...` line is missing.

## Step 8: checks after the code

**Command:** `uv run python checks.py` (with the `check` branch in `run_command`)

**My prediction:** it finishes and prints `All checks passed.`

**Actual result:** `All checks passed.`

**Was I right?** Yes, exactly.

## pytest move: first run

**Command:** `uv run pytest` (24 tests in `test_mailroom.py`, one per assert in `checks.py`)

**My prediction:** 24 tests found, all 24 pass, the last line says `24 passed`.

**Actual result:** `collected 24 items`, 24 dots, `24 passed in 0.63s`.

**Was I right?** Yes, exactly.

## pytest move: Modify 1, no `.lower()`

**Change:** `small: str = text` instead of `small: str = text.lower()` in `check_issue` (undone afterwards).

**My prediction:** 23 pass, 1 fails: `test_capital_tap_in_body_is_out_of_scope`.

**Actual result:** `2 failed, 22 passed`. Failed: `test_capital_tap_in_body_is_out_of_scope` and `test_drain_in_subject_is_out_of_scope`, each showing `assert 'OK' == 'Not OK: ...'`.

**Was I right?** Partly. I missed the drain test: `Drain` has a capital D, so without `.lower()` `"drain"` is not found either. pytest kept running after the first failure and listed both.

## pytest move: Modify 2, `if month == 12:`

**Change:** `if month == 12:` instead of `if month == 13:` in `next_send` (undone afterwards).

**My prediction:** only `test_next_send_from_december_rolls_into_next_year` fails; all the others pass.

**Actual result:** `4 failed, 20 passed`. Two failed with `AssertionError` (November run date now gives `2027-01-04` instead of `2026-12-07`): `test_next_send_is_first_monday_of_next_month`, `test_next_send_command_with_november_run_date`. Two failed with `ValueError: month must be in 1..12` (December run date makes month 13, which never rolls over): `test_next_send_from_december_rolls_into_next_year`, `test_next_send_command_with_december_run_date`.

**Was I right?** Partly. I missed the November test and both command tests: `run_command` calls `next_send`, so a bug in `next_send` breaks the command tests too. Two kinds of failure: a wrong answer (`AssertionError`) and a crash inside the code (`ValueError`).

## Why one test per behaviour (quiz)

**Q1, if the landlord assert (3rd) failed in the old `checks.py`, what would you learn about the 21 asserts below it?** My answer: it prints `1 failed, 23 passed` with the failing test's name. That is what pytest does, not `checks.py`. In `checks.py` the run stops at the first `AssertionError`, so the 21 below never run and you learn nothing about them, and you get no behaviour name, only a line number.

**Q2, why does each group test call `count_by_group(PATH)` itself instead of sharing one `groups` variable at the top?** My answer: each group may have different values. No: all three get the same dict (all values 8); the separate `assert` and name already cover the different groups. The reason is that each test builds what it needs by itself: it can run alone (`uv run pytest -k landlord`), a crash in `count_by_group` fails only those 3 tests (at the top of the file it would stop pytest loading the file, so all 24 would error), and no test can change data another test uses.

## Step 9: tests before the code

**Command:** `uv run pytest` (5 new `send` tests added, no `send` branch in `run_command` yet)

**My prediction:** 27 pass, 2 fail.

**Actual result:** `5 failed, 24 passed`. All five new tests failed with `AssertionError`, each showing `'Unknown command'` against the expected text.

**Was I right?** Partly. The 24 old tests passed and the new ones failed, but all 5 failed, not 2: every new test starts with the word `send`, `run_command` has no `send` branch, so each one falls to the last line and gets `Unknown command`. The total is 29 (24 + 5), so 27 + 2 could only be right if 3 new tests passed with no code.

## Step 9: tests after the code

**Command:** `uv run pytest` (with the `send` branch in `run_command`)

**My prediction:** 29 pass.

**Actual result:** `collected 29 items`, 29 dots, `29 passed in 0.26s`.

**Was I right?** Yes. (The agent had shown "29 pass" on a button before I guessed, so this guess was not fully my own.)

## Step 10: tests before the code

**Command:** `uv run pytest` (6 new `check_subject` tests added, `check_subject` in the import line, no `check_subject` in `mailroom.py` yet)

**My prediction:** first 24 pass, 6 fail. Then changed to: it stops at line 1 with `ImportError`, no tests run.

**Actual result:** `collected 0 items / 1 error`. `ImportError: cannot import name 'check_subject' from 'mailroom'` at `test_mailroom.py:1`. No test ran.

**Was I right?** The second guess, yes. The first guess was wrong: a missing name in the import line stops the whole file loading, so none of the 30 tests run. (The run had already started when I changed my guess.)

## Step 10: slicing demo

**Code:** `first: str = "Subject: Boiler"`, then five prints.

**My prediction:** `first[8]` an empty space; `first[8:]` `Boiler`; `first[8:].strip()` `B,o,i,l,e,r`; `len(first[8:].strip())` `6`; `first` `Subject: Boiler`.

**Actual result:** a space; ` Boiler` (with a space in front); `Boiler`; `6`; `Subject: Boiler`.

**Was I right?** Partly. Lines 1, 4 and 5 matched. Line 2: the slice starts AT position 8, and position 8 is the space, so the space is included. Line 3: `.strip()` only removes spaces from the two ends and gives back one text; it is `.split()` that cuts text into a list.

## Step 11: tests before the code

**Command:** `uv run pytest` (9 new `find_problems` tests added, `find_problems` in the import line, no `find_problems` in `mailroom.py` yet)

**My prediction:** 33 pass and 9 fail, with an import error for `find_problems` at line 3.

**Actual result:** `collected 0 items / 1 error`. `ImportError: cannot import name 'find_problems' from 'mailroom'` at `test_mailroom.py:3`. No test ran.

**Was I right?** Partly. The `ImportError` at line 3 matched. But no tests ran at all: a missing name in the import line stops the whole test file loading, so the 33 old tests never ran either.

## Step 11: tests after the code

**Command:** `uv run pytest` (with `find_problems` in `mailroom.py`)

**My prediction:** 42 tests run, all 42 pass.

**Actual result:** `collected 42 items`, 42 dots, `42 passed in 0.53s`.

**Was I right?** Yes.

## Step 11: Modify run (preview limit 90 changed to 80)

**Command:** `uv run pytest` (practice change: `if len(preview) > 80:`; undone afterwards)

**My prediction:** 1 fails, all others pass; if the preview is greater than 80 words the test will fail.

**Actual result:** `1 failed, 41 passed`. `test_issue_01_has_no_problems` failed: `assert ['preview too long'] == []`. The issue_01 preview is 81 characters.

**Was I right?** Partly. 1 fail matched. But `len()` on text counts characters, not words, so the 81-character preview is over the 80 limit.

## Step 12: exit code demo

**Code:** `print("checking the issue")`, then `sys.exit(1)`, then `print("all done")`; then `echo $LASTEXITCODE` in PowerShell.

**My prediction:** `all done` will be printed.

**Actual result:** `checking the issue`, then `1`. `all done` was not printed.

**Was I right?** No. `sys.exit(1)` stops the program on that line, so `all done` never printed. The exit code was 1.

## Step 12: tests before the code

**Command:** `uv run pytest` (4 new tests, `check_exit_code` in the import line, not in `mailroom.py` yet)

**My prediction:** import error on `check_exit_code`, no tests run.

**Actual result:** `collected 0 items / 1 error`. `ImportError: cannot import name 'check_exit_code' from 'mailroom'` at `test_mailroom.py:3`.

**Was I right?** Yes.

## Step 12: tests after the code (with the 6 footer position tests added)

**Command:** `uv run pytest` (Step 12 code in `mailroom.py`; 6 footer position tests in `test_mailroom.py`, no footer position code yet)

**My prediction:** the 6 footer tests fail, all the others pass.

**Actual result:** `collected 52 items`, `4 failed, 48 passed`. Failed: footer at top, blank line between footer lines, footer lines swapped, text after footer. Passed: blank lines after footer, spaces-only line after footer. Each failure: `assert [] == ['footer missing']`.

**Was I right?** Partly. The Step 12 tests all passed, but only 4 of the 6 footer tests failed, not 6.

## Step 13: tests after the code

**Command:** `uv run pytest` (footer position code in `find_problems`), then a small script printing `last_index` for `issues/issue_01.md`

**My prediction:** all 52 pass; `last_index` is the position of the `Unsubscribe` line, not the empty `""` item at the end.

**Actual result:** `52 passed`. `issue_01.md` splits into 17 items; `last_index` is 15, the line `Safe Plumbing and Heating Ltd, {{company_address}} · Unsubscribe: {{unsubscribe_url}}`; the last item (16) is `""`.

**Was I right?** Yes.

## Rename issue_01.md to issue-01.md

**Command:** `uv run pytest` (file renamed with `git mv`, the 5 test paths changed to `issues/issue-01.md`)

**My prediction:** all 52 pass.

**Actual result:** `52 passed`.

**Was I right?** Yes.

## Package move Modify 1: rename the command

**Command:** `uv sync`, `uv run mailroom groups`, `uv run mail groups` (in `pyproject.toml`, `[project.scripts]` changed to `mail = "mailroom.commands:main"`)

**My prediction:** `uv sync` runs; `uv run mailroom groups` breaks; `uv run mail groups` runs.

**Actual result:** `uv sync` exit 0. `uv run mailroom groups`: `error: Failed to spawn: mailroom` / `Caused by: program not found`, exit 2. `uv run mail groups` printed the three groups (8 each), exit 0. Change undone afterwards.

**Was I right?** Yes.

## Package move Modify 2: a name in `__init__.py`

**Command:** `uv run python -c "from mailroom import find_problems; print(find_problems('Subject: Hi'))"` (one line added to `src/mailroom/__init__.py`: `from mailroom.checks import find_problems`)

**My prediction:** it runs and prints the problems list.

**Actual result:** `['preview missing', 'no first_name', 'not exactly one link', 'no sign-off', 'footer missing']`, exit 0. Change undone afterwards.

**Was I right?** Yes (did not name the exact items).

## Package move Modify 3: command points at a missing function

**Command:** `uv sync`, `uv run mailroom groups` (in `pyproject.toml`, `[project.scripts]` changed to `mailroom = "mailroom.commands:start"`; `commands.py` has no `start`)

**My prediction:** `uv sync` runs; `uv run mailroom groups` breaks because there is no `start`.

**Actual result:** `uv sync` exit 0 (it does not check the function exists). `uv run mailroom groups`: `ImportError: cannot import name 'start' from 'mailroom.commands'`, exit 1. Change undone afterwards.

**Was I right?** Yes (did not name the error type on the last line).

## Step 15: `len()` emoji demo

**Command:** a small script printing `len("👍🏽")`, `len("Hi 👍🏽!")`, `len("👍")`

**My prediction:** 2, 6, 1, and it finishes.

**Actual result:** `2`, `6`, `1`, exit 0.

**Was I right?** Yes.

## Step 15: `len()` emoji demo, Modify run

**Command:** `print(len("👨‍👩‍👧‍👦"))` and `print(len("👍🏽👍🏽"))`

**My prediction:** 7 and 4, and it finishes.

**Actual result:** `7`, `4`, exit 0. The family is 4 people + 3 invisible joiners; each 👍🏽 is 2 pieces.

**Was I right?** Yes.

## Step 15: tests after the code

**Command:** `uv run pytest` (`grapheme` added with `uv add`; `check_subject` and `find_problems` use `grapheme.length()` instead of `len()`)

**My prediction:** 61 pass, 0 fail.

**Actual result:** `collected 61 items`, `61 passed`.

**Was I right?** Yes.

## Package check: why each module has one job

**Command:** none (a quiz after checking the package: 61 tests pass, all 12 commands give the same output and exit codes as `b5bab6e`, the commit before the move, and only `commands.py` prints)

**Question 1:** To change the rule for how long a subject line may be, how many modules do you open, and which?
**My answer:** Just `checks.py`, because it holds the subject rule.
**Actual:** Right. `check_subject` and the 50 limit live in `checks.py`; `commands.py` only calls `find_problems` and prints the result.

**Question 2:** If the subscriber list moves to another file or format, which module changes, and why does `checks.py` not change?
**My answer:** `subscribers.py`, because `checks.py` never reads the subscriber list.
**Actual:** Right. All reading of the list and `PATH` live in `subscribers.py`; `commands.py` imports `PATH` from it, so a new location changes only `subscribers.py`.

**Was I right?** Yes, both.

## Pyright demo

**Command:** `uv run python demo.py` and `uv run pyright demo.py`, where `demo.py` is `def double(n: int) -> int: return n * 2`, then `result: int = double("4")` and `print(result)`

**My prediction:** Python stops with a wrong-type error, because a `str` cannot be multiplied by an `int`. Pyright does not run the code; it reports 1 error, on line 5.

**Actual result:** Python printed `44` and finished: `"4" * 2` repeats the text, so there was no error. Pyright reported `demo.py:5:22 - error: Argument of type "Literal['4']" cannot be assigned to parameter "n" of type "int"`, then `1 error, 0 warnings, 0 informations`, exit code 1.

**Was I right?** Pyright part yes. Python part no, corrected at Investigate: Python ignores the hints, and `str * int` works.

## Pyright demo, Modify run: `double(4)`

**Command:** the same two runs after changing `double("4")` to `double(4)`

**My prediction:** Python prints `8`; Pyright says 0 errors.

**Actual result:** `8`, then `0 errors, 0 warnings, 0 informations`, exit code 0.

**Was I right?** Yes, both.

## Pyright on the mailroom project

**Command:** `uv run pyright` (checks `src/mailroom/` and `test_mailroom.py`)

**My prediction:** 0 errors, because all hints are already correct.

**Actual result:** `0 errors, 0 warnings, 0 informations`, exit code 0.

**Was I right?** Yes.

## Pyright strict mode on the mailroom project

**Command:** `uv run pyright` after adding `[tool.pyright]` `typeCheckingMode = "strict"` to `pyproject.toml`

**My prediction:** some errors in `test_mailroom.py` about missing hints.

**Actual result:** 3 errors, all in `src/mailroom/checks.py`, all about `grapheme`: line 1 `Stub file not found for "grapheme"`, lines 29 and 47 `Type of "length" is partially unknown`. Exit code 1. No missing hints anywhere in our own code.

**Was I right?** No, corrected at Investigate: the errors were in `checks.py`, about the `grapheme` library, not `test_mailroom.py`.

## `# pyright: ignore[rule]` demo

**Command:** `uv run python demo.py` and `uv run pyright demo.py`, with `# pyright: ignore[reportArgumentType]` added to the end of line 5 (`result: int = double("4")`)

**My prediction:** Python prints `44`; Pyright says 0 errors, exit code 0.

**Actual result:** `44`, then `0 errors, 0 warnings, 0 informations`, exit code 0.

**Was I right?** Yes, all three.

## Strict mode kept, `grapheme` lines ignored

**Command:** `uv run pyright` and `uv run pytest`, with strict mode on and `# pyright: ignore[...]` on `checks.py` lines 1 (`reportMissingTypeStubs`), 29 and 47 (`reportUnknownMemberType`)

**My prediction:** Pyright 0 errors, exit code 0; all tests pass.

**Actual result:** `0 errors, 0 warnings, 0 informations`, exit code 0; `collected 61 items`, `61 passed`, exit code 0.

**Was I right?** Yes.

## Running one test with `-k`

**Command:** `uv run pytest -k test_7_joined_in_last_30_days` (the existing Step 4 test: `count_joined_since(PATH, "2026-11-20", 30) == 7`)

**My prediction:** it passes; 1 passed and the rest deselected.

**Actual result:** `collected 61 items / 60 deselected / 1 selected`, then `1 passed, 60 deselected in 0.79s`.

**Was I right?** Yes.

## Pyright clean rule added to AGENTS.md

**Command:** `uv run pyright` (strict mode), after adding the rule "Pyright must be clean" to `AGENTS.md`; no code changed, every function already had hints

**My prediction:** 0 errors, exit code 0.

**Actual result:** `0 errors, 0 warnings, 0 informations`, exit code 0.

**Was I right?** Yes.

## Type check: pyright and pytest (no files changed)

**Command:** `uv run pyright` and `uv run pytest`; also searched for functions without full hints, `Any`, and `type: ignore`

**My prediction:** Pyright 0 errors, exit code 0; 61 passed, 0 failed.

**Actual result:** `0 errors, 0 warnings, 0 informations`, exit code 0; `61 passed`, exit code 0. No missing hints, no `Any`, no `type: ignore`; 3 `pyright: ignore` comments on the `grapheme` lines in `checks.py`.

**Was I right?** Yes.

## Quiz: what a type checker catches and what it cannot

**Question 1:** Does Pyright flag `count_joined_since(PATH, "2026-02-30", 30)`? (February has no 30th.)

**My answer:** No. Both are `str`, so it passes; Pyright checks the type, not the logic.

**Actual:** Correct. `"2026-02-30"` is a valid `str`; the bad date only appears when the code runs, as a `ValueError` from `date.fromisoformat`.

**Question 2:** Does Pyright flag `count_joined_since(PATH, "2026-11-20", "30")`?

**My answer:** Yes, it flags `"30"` because `days` expects `int`.

**Actual:** Correct. Pyright points at the `"30"` argument without running anything; at run time it would fail later, inside the function, with a `TypeError` from `timedelta(days="30")`.

**Was I right?** Yes, both.

## `.replace()` demo

**Command:** `uv run python replace_demo.py` (scratch file: `text.replace("{{first_name}}", "Ayesha")` stored in `new`, then print `new`, print `text`, print `text.replace("radiator", "boiler")`)

**My prediction:**
1. `Hi Ayesha, your boiler service is due. Thanks, Ayesha!`
2. `Hi Ayesha, your boiler service is due. Thanks, Ayesha!`
3. `Hi Ayesha, your radiator service is due. Thanks, Ayesha!`

**Actual result:**
1. `Hi Ayesha, your boiler service is due. Thanks, Ayesha!`
2. `Hi {{first_name}}, your boiler service is due. Thanks, {{first_name}}!`
3. `Hi {{first_name}}, your boiler service is due. Thanks, {{first_name}}!`

**Was I right?** Line 1 yes (both placeholders swapped). Lines 2 and 3 no.

**Investigate:** `.replace()` gives back a new copy and never changes the original, so `text` still holds `{{first_name}}` (line 2). In `.replace(old, new)` the first value is what it looks for and the second is what it puts in; `"radiator"` is not in `text`, so line 3 is the same text unchanged.

## Step 16 (Subscriber): tests before the code

**Command:** `uv run pytest` (4 new `Subscriber` tests; `Subscriber` and `read_subscribers` not written yet)

**My prediction:** `ImportError` at line 4, 0 tests run.

**Actual result:** `collected 0 items / 1 error`. `test_mailroom.py:4`: `ImportError: cannot import name 'Subscriber' from 'mailroom.subscribers'`. Summary: `1 error in 1.42s`.

**Was I right?** Yes.

## Step 16 tests before the code (Subscriber)

**Command:** `uv run pytest` (4 new tests for `Subscriber` and `read_subscribers`; neither exists in `subscribers.py` yet)

**My prediction:** `ImportError` at line 4, 0 tests run.

**Actual result:** `collected 0 items / 1 error`; `test_mailroom.py:4`: `ImportError: cannot import name 'Subscriber' from 'mailroom.subscribers'`; last line `1 error in 0.90s`.

**Was I right?** Yes. The missing name in the import line stopped the whole file loading, so no test ran.

## Step 16 tests after the code (Subscriber)

**Command:** `uv run pytest`, then `uv run pyright` (`Subscriber` dataclass and `read_subscribers` added to `subscribers.py`)

**My prediction:** 65 collected, all pass; Pyright 0 errors.

**Actual result:** `collected 65 items`, `65 passed in 0.63s`; Pyright `0 errors, 0 warnings, 0 informations`.

**Was I right?** Yes.

## Step 17 tests before the code (Issue)

**Command:** `uv run pytest` (3 new tests for `Issue`; the class does not exist in `issue.py` yet)

**My prediction:** `ImportError` at line 5, 0 tests run.

**Actual result:** `collected 0 items / 1 error`; `test_mailroom.py:6`: `ImportError: cannot import name 'Issue' from 'mailroom.issue'`; last line `1 error in 0.83s`.

**Was I right?** `ImportError` yes; line no. It was line 6, not 5: step 16 added `from datetime import date` at the top, so every import line moved down one.

## Step 17 tests after the code (Issue)

**Command:** `uv run pytest`, then `uv run pyright` (`Issue` class added to `issue.py`)

**My prediction:** 68 collected, all pass; Pyright 0 errors.

**Actual result:** `collected 68 items`, `68 passed in 0.40s`; Pyright `0 errors, 0 warnings, 0 informations`.

**Was I right?** Yes.

## Step 17 Modify run (original text after `personalize`)

**Command:** `uv run python modify_personalize.py` (scratch file: build an `Issue` from issue-01, `new = issue.personalize("Ayesha")`, print `"Hi Ayesha," in new`, then print `"{{first_name}}" in issue._text`)

**My prediction:** `True`, `True`, finishes with no error.

**Actual result:** `True`, `True`, no error.

**Was I right?** Yes. `personalize` gives back a new text and leaves `_text` unchanged; reading `issue._text` from outside the class still runs, because the leading `_` is only a marker for people (Pyright strict would flag it).

## Step 18 tests before the code (checks take an Issue)

**Command:** `uv run pytest` (36 check calls in `test_mailroom.py` wrapped in `Issue(...)`, expected answers unchanged; `checks.py` still expects text)

**My prediction:** all pass.

**Actual result:** `collected 68 items`, `36 failed, 32 passed`. Every failure: `AttributeError: 'Issue' object has no attribute 'split'` at `checks.py:5` (`lines: list[str] = text.split("\n")`).

**Was I right?** No. Corrected at Investigate: `text` inside `check_issue` is now an `Issue` object, and `Issue` has no `.split`, so every check call stops with `AttributeError`; the 32 tests that do not call a check still pass.

## Step 18 tests after the code (pass objects, not raw data)

**Command:** `uv run pytest`, then `uv run pyright` (checks take an `Issue`, `read_issue` returns an `Issue`, counts loop over `Subscriber` objects)

**My prediction:** all pass; Pyright 0 errors.

**Actual result:** `collected 68 items`, `68 passed in 0.57s`; Pyright `0 errors, 0 warnings, 0 informations`. (Pyright was run once before the guess by mistake; its result was not shown until after.)

**Was I right?** Yes.

## Step 19 tests before the code (send checks more)

**Command:** `uv run pytest` (2 new `send --dry-run` tests: `broken_issue.md` and the new `no_preview_issue.md`; `send` does not run `find_problems` yet)

**My prediction:** 70 collected, 68 pass, 2 fail, both say "Would send".

**Actual result:** `collected 70 items`, `2 failed, 68 passed`; both failures got `Would send to 24 subscribers on 2026-12-07` (expected `no first_name\nlink not https` and `preview missing`).

**Was I right?** Yes.

## Step 19 tests after the code (send checks more)

**Command:** `uv run pytest`, then `uv run pyright` (`send` runs `find_problems` after `check_issue`; the report loop moved into `problems_report`, shared by `check` and `send`)

**My prediction:** all pass; Pyright 0 errors.

**Actual result:** `collected 70 items`, `70 passed in 0.96s`; Pyright `0 errors, 0 warnings, 0 informations`.

**Was I right?** Yes.

## `@dataclass` demo (what it writes)

**Command:** `uv run python dataclass_demo.py` (scratch file: `first = read_subscribers(PATH)[0]`, `copy` built by hand with the same six values; print `first`, print `first == copy`, then `first.group = "landlord"` and print `"changed"`)

**My prediction:** `print(first)` shows the first customer's details; `first == copy` is `True`; `"changed"` gets printed.

**Actual result:**
- `Subscriber(first_name='Ayesha', last_name='Khan', email='ayesha.khan@example.com', group='new-boiler-enquiry', joined_on=datetime.date(2026, 9, 14), consent='waitlist form')`
- `True`
- stopped at line 15 `first.group = "landlord"` with `dataclasses.FrozenInstanceError: cannot assign to field 'group'`; `"changed"` was not printed; exit code 1.

**Was I right?** Lines 1 and 2 yes, with one detail: `print(first)` shows the `Subscriber(...)` form that `__repr__` builds (field names, and `joined_on` as `datetime.date(...)`), not the raw CSV line. Line 3 no, corrected at Investigate: `frozen=True` stopped the change with `FrozenInstanceError`, so `"changed"` never printed.

## Class check: what a class gives that a dictionary does not

**Question 1:** "group" is misspelled as `row["gruop"]` (dictionary) and `subscriber.gruop` (class). For each one, what tells you about the mistake, and when?

**My answer:** it won't work, it needs the correct spelling.

**Actual result:** (run in a scratch file)
- `row["gruop"]`: Pyright reports nothing; when the line runs, `KeyError: 'gruop'`.
- `subscriber.gruop`: Pyright reports `Cannot access attribute "gruop" for class "Subscriber"` before running; when the line runs, `AttributeError: 'Subscriber' object has no attribute 'gruop'. Did you mean: 'group'?`

**Was I right?** Partly: neither works. I did not say what reports it or when, which is the difference; the agent explained it.

**Question 2:** The same issue is a dictionary `issue_dict = {"text": "Hi {{first_name}},"}` and an `Issue`. What would you write to fill in "Ayesha", and where does the replacing code live?

**My answer:** `issue.personalize("Ayesha")`; the replace lives inside the class.

**Actual answer:** the same for the `Issue`. For the dictionary: `issue_dict["text"].replace("{{first_name}}", "Ayesha")`, with the replacing code outside the dictionary.

**Was I right?** Yes for the class. I left out the dictionary half; the agent supplied it.

## Step 20 `try` / `except` demo (`EmailStr`, `error.errors()`)

**Command:** `uv run python booking_demo.py` (scratch file: a `Booking` model with `email: EmailStr` and `radiators: int = Field(ge=1)`; three rows, the second with a bad email and 0 radiators)

**My prediction:** ok amy, refused email, refused radiators, ok cat, done.

**Actual result:** `ok amy@example.com`, `refused email`, `refused radiators`, `ok cat@example.com`, `done`; exit code 0.

**Was I right?** Yes.

## Step 20 import (`Subscriber` as a Pydantic model)

**Command:** `uv run mailroom import data/new-signups.csv`

**My prediction:** accepted: Maria, Sara, Tom, Ines. Rejected: Omar, Lena, Kofi, Hana.

**Actual result:** accepted: Maria, Sara, Tom, Ines. Rejected: Omar (email), Lena (consent), Kofi (group), Hana (joined_on).

**Was I right?** Yes, all 8.

## Step 21 import rejects a future date

**Command:** `uv run mailroom import data/new-signups.csv --run-date 2026-12-12`

**My decision:** a `joined_on` in the future must be rejected, so Tom (2027-01-15) changes from accepted to rejected.

**Actual result:** `rejected: Tom Lee (joined_on: date is in the future)`; the other 7 rows did not change.

## Step 22 `@field_validator` demo

**Command:** `uv run python radiator_demo.py` (scratch file: a `Job` model with `radiators: int` and a `mode="before"` check that refuses text starting with `0`; the texts are `"4"`, `"04"`, `"four"`)

**My prediction:** Pydantic changes the value into an int and adds 1; on the last value, `four`, the `try` block fails and `ValidationError` happens. `check_radiators` runs, and the `int` enforces the type.

**Actual result:** `ok 5`, `refused 04`, `refused four`; exit code 0.

**Was I right?** Yes for `"4"` and `"four"`. I did not say what happens to `"04"`.

**Investigate:** which check refused `"04"`, and what would print without `check_radiators`? My answer: `check_radiators` refused it; without it, `ok 5`. Run without the check: `ok 5`, `ok 5`, `refused four`. Right on both.

## Step 22b blank first name, tests before the code

**Command:** `uv run pytest` (82 tests, 3 of them new: empty first name, empty last name, first name of only spaces)

**My prediction:** all pass except the three new ones, because their behaviours are not written yet.

**Actual result:** `2 failed, 80 passed`. Failed: empty first name (Khan) and first name of only spaces (Malik), both `AssertionError` because the report said `accepted`. Passed: empty last name (Bilal).

**Was I right?** Yes for the two rejections and the old tests. No for Bilal.

**Investigate:** Bilal passed because a blank last name is already accepted.

## Step 22b blank first name, tests after the code

**Command:** `uv run pytest`, then `uv run mailroom import data/blank-name-signups.csv --run-date 2026-12-12`

**My prediction:** Khan and Malik both fail and all the others pass.

**Actual result:** `82 passed`. The import rejected Khan and Malik (`first_name: String should have at least 1 character`) and accepted Bilal.

**Was I right?** Yes for the three rows. I did not say how many tests pass, or how many characters the model sees for Malik.

**Investigate:** why was Malik rejected when three spaces are three characters? My answer: `.strip()` removes the spaces, so the name becomes empty. Right (`read_rows` strips the line and each field).

## Step 22b Modify run (three spaces straight to the model)

**Command:** `uv run python spaces_demo.py` (scratch file: a row with `"first_name": "   "` given to `Subscriber.model_validate(row)`, without `read_rows`)

**My prediction:** it will accept it, as no `.strip()` runs.

**Actual result:** `first_name='   ' last_name='Malik' ...`, accepted; exit code 0.

**Was I right?** Yes. `min_length=1` counts spaces as characters, so the "only spaces" part of the rule is held by `read_rows`, not by the model.

## Step 22c `pytest.raises` demo

**Command:** `uv run pytest test_raises_demo.py` (scratch file: three tests, each expecting `ValueError`, around `int("four")`, `int("4")` and `prices["radiator"]` on a dictionary without that key)

**My prediction:** one passes, two and three fail.

**Actual result:** `2 failed, 1 passed`. Two: `DID NOT RAISE ValueError`. Three: `KeyError: 'radiator'`.

**Was I right?** Yes, all three.

## Step 22c spaces rule inside the model, tests before the code

**Command:** `uv run pytest` (85 tests, 3 of them new: the model refuses a first name of only spaces, refuses consent of only spaces, and holds `" Sara "` as `"Sara"`)

**My prediction:** the three new ones fail, because the behaviour is not written yet, and all the others pass.

**Actual result:** `3 failed, 82 passed`. The first two: `DID NOT RAISE ValidationError`. The third: `AssertionError: assert ' Sara ' == 'Sara'`.

**Was I right?** Yes.

**Investigate:** why does the third test say `AssertionError`? My answer: Sara still has spaces, and the test wants it without spaces, so they are not equal. Right.

## Step 22c spaces rule inside the model, tests after the code

**Command:** `uv run pytest`

**My prediction:** all pass; `.strip()` makes the name empty, so `min_length` refuses it.

**Actual result:** `85 passed`.

**Was I right?** Yes, the count and the reason.

## Step 22d consent rule, tests before the code

**Command:** `uv run pytest` (90 tests, 5 of them new: the model accepts consent `waitlist form`, and refuses `no`, `yes`, `phone call` and `Waitlist Form`)

**My prediction:** 88 pass, 2 fail.

**Actual result:** `4 failed, 86 passed`. The four refusing tests fail with `DID NOT RAISE ValidationError`. The accepting test passes.

**Was I right?** Not the count: I said 2 would fail, and 4 did.

**Investigate:** I asked the agent to compare for me. Its answer: the old rule, `min_length=1`, only looks for one character. `no`, `yes`, `phone call` and `Waitlist Form` all have that, so the model accepted all four and all four tests failed.

## Import test quiz (what the model checks)

**Question 1:** which part of the program refused Tom's row (`2027-01-15`), and what does it need that is not in the row? **My answer:** first only the reason (the date is in the future); then, shown the code, `check_rows`, which compares `subscriber.joined_on > run` using the run date. Right.

**Question 2:** is a row with consent `no` accepted? **My answer:** accepted, because consent has at least 1 character, but I think it is a design gap. Right: `uv run mailroom import` printed `accepted: Nadia Khan`.

## Step 22d consent rule, tests after the code

**Command:** `uv run pytest` (consent is now `Literal["waitlist form"]`)

**My prediction:** 86 pass, 4 fail.

**Actual result:** `90 passed`.

**Was I right?** No. That was the result before the code changed.

**Investigate:** what changed, and why did all four tests pass? My answer: consent now only allows `waitlist form`, so others are refused. Right.

**Modify:** skipped.

## Step 23 saving signups, tests before the code

**Command:** `uv run pytest` (98 tests, 8 of them new: 7 call `save_signups` on a list in `tmp_path`, 1 checks that `import` without `--save` leaves the real list unchanged)

**My prediction:** an import error, because the behaviour is not written yet; 8 fail and 90 pass.

**Actual result:** `collected 0 items / 1 error`. `test_mailroom.py:7`: `ImportError: cannot import name 'save_signups' from 'mailroom.subscribers'`. Last line `1 error in 1.99s`.

**Was I right?** The error type and the reason: yes. The counts: no.

**Investigate:** why did the counts differ? My answer: the import error makes the whole test file fail to run. Right: no test ran, not even the 90 old ones.

## Step 23 saving signups, tests with a placeholder

**Command:** `uv run pytest` (98 tests; `save_signups` now exists, but its body is only `return []`)

**My prediction:** all pass.

**Actual result:** `6 failed, 92 passed`. Five tests fail with `AssertionError: assert 1 == 2`. `test_save_reports_an_email_already_on_the_list` fails with `IndexError: list index out of range`. `test_save_does_not_add_an_email_already_on_the_list` and the no `--save` test pass.

**Was I right?** No. I worked out the counts the rule wants correctly, but not what the code gives now.

**Investigate:** why is the count 1 and not 2 in the first test? My answer: maybe it counted before Maria was included, or Ayesha is already there so only Maria was added. Not right: the count runs after `save_signups`, and the 1 is Ayesha. Maria was never added, because the body was only `return []`, which does not touch the file.

## Step 23 saving signups, tests after the code

**Command:** `uv run pytest` (after asking the agent to walk through the code with a different example)

**My prediction:** Maria reaches the last three lines of the loop, the count is 2, and all 98 pass.

**Actual result:** `98 passed`.

**Was I right?** Yes, all three.

## Fix 1: the email must be one of ours, tests before the code

**Command:** `uv run pytest` (93 tests: 3 new ones on the model, and Sara's import test now expects `rejected`)

**My prediction:** none. I told the agent to skip predictions for these fixes, because I have already covered everything they use.

**Actual result:** `2 failed, 91 passed`. `test_import_rejects_sara` got `accepted: Sara Ali`, and `test_model_refuses_email_that_is_not_ours` got `[]` instead of `["email"]`. After the pattern was added to the model: `93 passed`.

**Was I right?** No prediction to check.

## Fix 2: dates travel as date, tests before the code

**Command:** `uv run pytest`, then `uv run pyright` on a temporary file holding `count_joined_since(PATH, "2026-11-20", 30)`

**My prediction:** none (I told the agent to skip predictions for these fixes).

**Actual result:** before the code, `3 failed, 90 passed`: one `TypeError: fromisoformat: argument must be str` and two `AttributeError: 'datetime.date' object has no attribute 'split'`. After the code, `93 passed`, and Pyright says about the temporary file: `Argument of type "Literal['2026-11-20']" cannot be assigned to parameter "run_date" of type "date" in function "count_joined_since"`.

**Was I right?** No prediction to check.

## Fix 3: check and send must agree, tests before the code

**Command:** `uv run pytest` (95 tests, 2 new: the text `check` prints for the tap issue, and its exit code)

**My prediction:** none (I told the agent to skip predictions for these fixes).

**Actual result:** before the code, `2 failed, 93 passed`: `check` gave `OK`, and the exit code was 0. After the code, `95 passed`.

**Was I right?** No prediction to check.

## Quiz: shape and meaning

**Question 1:** Ines's row says `2026-11-07`, but suppose she really joined on `2026-10-07`. What does `import` print for her row, and is the mistake in the shape or the meaning?

**My answer:** it goes by the given date.

**Was I right?** Yes about the row: it prints `accepted: Ines Costa`. I did not say shape or meaning; the agent told me it is the meaning.

**Question 2:** Hana's `21/10/2026` and Tom's `2027-01-15` were both refused. Was each one refused for its shape or its meaning, and which code refused it?

**My answer:** Hana's for its shape, because it is not in the required format. Tom's for its meaning, because it is a future date.

**Was I right?** Yes, both. I did not say which code; the agent told me the `Subscriber` model refused Hana, and our own rule in `check_rows` refused Tom.

## Quiz: two problems in one row

**Question 1:** Suppose Tom Lee's row also had a blank email, and his date stayed `2027-01-15`. What exactly would the import print for Tom, and why?

**My answer:** it is rejected because of the missing email.

**Actual result:** `rejected: Tom Lee (email: value is not a valid email address: An email address must have an @-sign.)`

**Was I right?** Yes about the email. I did not say what happens to the date; the agent told me it is not reported, because the model refuses the row before `check_rows` can compare the date with the run date.

**Question 2:** Suppose Kofi's row kept the group `New Boiler Enquiry` and also had a blank consent. What exactly would the import print for Kofi, and why?

**My answer:** rejected, consent is missing.

**Actual result:** `rejected: Kofi Mensah (group: Input should be 'new-boiler-enquiry', 'landlord' or 'annual-service'; consent: Input should be 'waitlist form')`

**Was I right?** Partly. Consent is one reason, but I missed the group. The model checks every field and lists every broken rule; it does not stop at the first one.

## Fix 4: joining on the run date is accepted, prediction before the test

**Command:** `uv run pytest` twice (the 95 tests plus one new one: Ines joined on `2026-11-07`, and the run date is `2026-11-07`). Run 1 has the code as it is, `if subscriber.joined_on > run_date:`. Run 2 has that line changed for a moment to `>=`.

**My prediction:** "All will pass first say greater than and the second say greater than and equal to"

## Fix 4: joining on the run date is accepted, result

**Actual result:** run 1 (`>`): `96 passed`. Run 2 (`>=`): `1 failed, 95 passed`. The failing test is `test_import_accepts_joined_on_equal_to_run_date`, because the import printed `rejected: Ines Costa (joined_on: date is in the future)`. The line was then changed back to `>`: `96 passed`.

**Was I right?** The agent read my prediction as "all pass in both runs". Run 1: yes. Run 2: no, the new test failed.

## Quiz: `>` and `>=` on the run date

**Question 1:** Maria joined on `2026-11-02`, the run date is `2026-11-05`, and the line uses `>=`. Is she accepted or rejected?

**My answer:** `False`, because the 02 is not greater than or equal to 05.

**Was I right?** Yes, the comparison is `False`. I did not say accepted or rejected; the agent told me `False` means no problem goes into her list, so she is accepted.

**Question 2:** Maria joined on `2026-11-02` and the run date is also `2026-11-02`. Is she accepted or rejected with `>`, and with `>=`?

**My answer:** with `>` she is accepted, because the condition is false. With `>=` she is rejected, because the condition is true.

**Actual result:** with `>`: `accepted: Maria Lopez`. With `>=` (changed for one run, then changed back): `rejected: Maria Lopez (joined_on: date is in the future)`.

**Was I right?** Yes, both, with the right reasons.

## Lab step 13: `raise` and `except FileNotFoundError` demo, prediction before the run

**Demo:**

```python
from pathlib import Path


def check_days(days: int) -> int:
    if days < 0:
        raise ValueError("days must be zero or more")
    return days


try:
    print(check_days(30))
    print(check_days(-5))
    print("days checked")
except ValueError as error:
    print("refused: " + str(error))

try:
    text: str = Path("data/nope.csv").read_text(encoding="utf-8")
    print("file read")
    print(check_days(-1))
except FileNotFoundError:
    print("no file at data/nope.csv")

print(check_days(-1))
print("the end")
```

**Questions:** What gets printed, and in what order? Does it finish, or stop with an error, and where? What exit code does it end with?

**My prediction (as typed):**

- `print(check_days(30))`: 30
- `print(check_days(-5))`: value error
- `print("days checked")`: value error, except block will run - refused: valueerror
- in second except block run and give - no file at data/nope.csv
- `print(check_days(-1))`: value error
- `print("the end")`: the end
- last two lines out of the block. second last print calls the check days function and the last line just prints
- exit code: not answered

## Lab step 13: `raise` and `except FileNotFoundError` demo, result

**Actual result:** exit code 1, and this output:

```
30
refused: days must be zero or more
no file at data/nope.csv
Traceback (most recent call last):
  ...
    print(check_days(-1))
  ...
    raise ValueError("days must be zero or more")
ValueError: days must be zero or more
```

**Was I right?** Mostly. I asked the agent to compare for me.

- Right: `30`; the `-5` call raises `ValueError` and the `except` block runs; `no file at data/nope.csv`; the second last line is outside any `try`, so it raises `ValueError`.
- Partly: I wrote "value error" for `print("days checked")`. That line never runs; the error came from the line above it.
- Wrong: I said `refused: valueerror`. `str(error)` is the message written in the `raise`, not the name of the error.
- Wrong: I said `the end` is printed. Nothing catches the last `ValueError`, so the program stops there.
- Not answered: the exit code. It is 1, because an uncaught error stopped the program.

## Lab step 13: one blank email in the list, today's code, prediction before the run

**Command:** `uv run mailroom subscribers`, on a copy of `data/subscribers.csv` where one of the 24 people has a blank email. The code is unchanged.

**Question:** what does `mailroom subscribers` do?

**My prediction (as typed):** "it will give the total subsciber 24. and exit code 1 missing value"

## Lab step 13: one blank email in the list, today's code, result

**Actual result:** no total was printed. The program stopped with a traceback, ending in `ValidationError: 1 validation error for Subscriber`, `email`, `value is not a valid email address: An email address must have an @-sign.` Exit code 1.

**Was I right?** My answer: "exit code 1 was right, total 24 was wrong". Yes, both. The agent added why: `read_subscribers` stopped at the bad row, so `count_subscribers` never reached `len(subscribers)`.

## Lab step 13: errors as design, my rules and prediction before any test or code

**Rules I decided:**

- A problem shows its line number in the file, counting the header line.
- Messages keep Pydantic's words, for example `line 5, group: Input should be 'new-boiler-enquiry', 'landlord' or 'annual-service'`.
- `subscribers` and `groups` print the problems, then the count of the good rows. Exit code 1.
- `send --dry-run` prints the problems and stops. Exit code 1.
- A `joined_on` after the run date is a problem for every command that reads the list.
- A missing file: `File is missing: data/nope.csv`, exit code 2. The same for a missing issue file in `check` and `send`.
- A missing column: the file is refused with `Column is missing: email`, exit code 2.
- An extra column: the file is refused with `No extra column: phone`, exit code 2.
- All six columns in a different order: accepted.

**My prediction (as typed):**

```
1. mailroom import data/new-signups.csv --run-date 2026-11-20
   Accepted: _1___
   Omar: line _3_, field __email__is missing
   Lena: line 4__, field _consent is missing___
   Kofi: line _5_, field _wrong group___
   Hana: line _6_, field _wrong daet format___
   Sara: line _7_, field _ wrong format___
   Tom:  line _8_, field _future date___
   Exit code: 1__

2. mailroom import data/nope.csv
   Prints: _no file exist___
   Exit code: _2_

3. mailroom subscribers (our real list, all 24 rows good)
   Prints: subscribers 24____
   Exit code: 0__
```

## Lab step 13: errors as design, result

**Actual result:**

- `import data/new-signups.csv --run-date 2026-11-20`: accepted Maria and Ines; rejected Omar (line 3, email), Lena (line 4, consent), Kofi (line 5, group), Hana (line 6, joined_on), Sara (line 7, email), Tom (line 8, joined_on). Exit code 1.
- `import data/nope.csv`: `File is missing: data/nope.csv`. Exit code 2.
- `subscribers`: `Total subscribers: 24`. Exit code 0.

**Was I right?** Mostly. I asked the agent to compare for me.

- Right: all six line numbers, what was wrong with Omar, Lena, Kofi, Hana and Tom, and all three exit codes.
- Wrong: I said 1 accepted. It is 2, Maria and Ines.
- Partly: I said Sara's email has the wrong format. It is shaped like a real email address; it is refused because it does not end in one of our three endings.
- Different words: "no file exist" for `File is missing: data/nope.csv`, and "subscribers 24" for `Total subscribers: 24`.

## Quiz: shape and meaning, second round

**Question 1:** Maria's row says `landlord`, but suppose she really belongs in `annual-service`. What does `import` print for her row, and is the mistake in the shape or the meaning?

**My answer (as typed):** "the mistake in the meaning so it would not catch by the code"

**Was I right?** Yes. It prints `accepted: Maria Lopez`, because `landlord` is one of the three allowed groups.

**Question 2:** Ines's `joined_on` is changed to A: `2026-11-31`, then to B: `2026-12-07`. The run date is `2026-11-20`. Is each one accepted or refused, for its shape or its meaning, and by which code?

**My answer (as typed):** "refused both due to its shape because the both dates are in future"

**Actual result:**

```
line 2, rejected: Ines Costa (joined_on: Input should be a valid date or datetime, day value is outside expected range)
line 3, rejected: Ines Costa (joined_on: date is in the future)
```

**Was I right?** Partly. Both are refused, and A is refused for its shape. The rest the agent told me:

- A is refused because November has 30 days, so it is not a real date. The `Subscriber` model refuses it, so the future check never runs.
- B is refused for its meaning, not its shape. It is a real date, and only `check_rows`, which has the run date, can tell it is in the future.

## Fix 5: a mistyped flag is one plain sentence, prediction before the tests

**Command:** `uv run mailroom import data/nope.csv --run-date 2026-02-30`, after the fix. It has two mistakes: the file does not exist, and the date is not a real date.

**Questions:** What gets printed? What is the exit code?

**My prediction:** `File is missing: data/nope.csv`, exit code 2.

## Fix 5: a mistyped flag is one plain sentence, result

**Actual result:** `--run-date: not a real date, use YYYY-MM-DD: 2026-02-30`. Exit code 2.

**Was I right?** Half. The exit code 2 was right. The sentence was wrong: I said `File is missing: data/nope.csv`.

## Fix 6: `--since-days` allows 0 to 365, prediction before the tests

**Command:** `uv run mailroom subscribers --since-days 0 --run-date 2026-11-19`, after the fix. The latest joining dates in the list are Mateo `2026-11-09`, Elif `2026-11-14`, Yusuf `2026-11-17` and Kwame `2026-11-19`.

**Questions:** What gets printed? What is the exit code?

**My prediction:** `Kwame,2026-11-19`, exit code 1. The count starts from 0, so any person who joined from 0 onward will be printed. Kwame is the only person who joined on the 19th.

## Fix 6: `--since-days` allows 0 to 365, result

**Actual result:** `Joined in last 0 days: 1`. Exit code 0.

**Was I right?** Partly. The agent compared for me.

- Right: only Kwame counts, because Kwame is the only person who joined on the 19th.
- Wrong: I said Kwame's name and date are printed. The command prints how many people joined, not who they are.
- Wrong: I said exit code 1. It is 0, because the command worked and found no problem.

## Fix 7: a row with too many values is refused, prediction before the tests

**Command:** `uv run mailroom import signups.csv --run-date 2026-11-20`, after the fix, on this file:

```
first_name,last_name,email,group,joined_on,consent
Maria,Lopez,maria.lopez@example.com,landlord,2026-11-02,waitlist form,
Ines,Costa,ines.costa@example.com,annual-service,2026-11-07,waitlist form
```

**Questions:** What is printed for Maria? What is printed for Ines? What is the exit code?

**My prediction:** Maria is rejected, as it has seven rows, the seventh one an empty row. Maria's row has an extra value. Ines wouldn't print anything, just silently accepted. Exit code for Maria: 1.

## Fix 7: a row with too many values is refused, result

**Actual result:** exit code 1, and this output:

```
line 2, rejected: Maria Lopez (row: 7 values, expected 6, check for an extra comma)
accepted: Ines Costa
```

**Was I right?** Mostly. The agent compared for me.

- Right: Maria is rejected, because the comma at the end makes a seventh, empty value.
- Right: Ines is accepted, and the exit code is 1.
- Wrong: I said nothing is printed for Ines. `import` prints one line for every row, accepted or rejected.
- Words: Maria's line is one row with seven values, not seven rows.
- The exit code is for the whole run, not for Maria alone.

## Fix 8: `utf-8-sig` demo, prediction before the run

**Demo:**

```python
from pathlib import Path

Path("excel.csv").write_text("email", encoding="utf-8-sig")
Path("plain.csv").write_text("email", encoding="utf-8")

print(len(Path("excel.csv").read_text(encoding="utf-8")))
print(len(Path("excel.csv").read_text(encoding="utf-8-sig")))
print(len(Path("plain.csv").read_text(encoding="utf-8-sig")))
```

**Questions:** What three numbers are printed, in order? Does it finish, or stop with an error? If it stops, where?

**My prediction:** 5, 6, 5. I am unsure about the last line: would it count the mark, when the file was written without it? I think it stays 5. Finish or error: not answered.

## Fix 8: `utf-8-sig` demo, result

**Actual result:** `6`, `5`, `5`, and it finished with exit code 0.

**Was I right?** Partly. The last number was right; the first two were the wrong way round.

- At Investigate I fixed the first two myself: reading `excel.csv` with `utf-8` keeps the mark, so it is 6; with `utf-8-sig` the mark is taken off, so it is 5.
- Last line: 5 was right, but I said `plain.csv` was written with the mark. It was written with `utf-8`, so it has no mark; `utf-8-sig` finds no mark to take off and the text stays 5.

## Fix 9: a file that cannot be read is one plain sentence, prediction before the tests

Before this prediction I ran `uv run mailroom check data/new-signups.csv` myself and saw `Not OK: subject missing`. The agent explained that `check` reads any file as an issue, so the first line without `Subject:` is the first problem it finds, and gave me a new command to predict.

**Command:** `uv run mailroom send data --dry-run`, after the fix. `data` is a folder, not a file.

**Questions:** What exactly gets printed? What is the exit code?

**My prediction:** `File cannot be opened: data`, exit code 2.

## Fix 9: a file that cannot be read is one plain sentence, result

**Actual result:** `File cannot be opened: data`. Exit code 2.

**Was I right?** Yes, both the sentence and the exit code.

## Lab step 14: JSON demo, prediction before the run

**Demo:**

```python
import json
from datetime import date
from pathlib import Path

entries: list[dict[str, str]] = [
    {"to": "tom.becker@example.com", "subject": "Boiler service"},
    {"to": "priya.nair@example.com", "subject": "Boiler service"},
]
text: str = json.dumps(entries)
Path("demo").mkdir(exist_ok=True)
Path("demo/list.json").write_text(text, encoding="utf-8")

back: list[dict[str, str]] = json.loads(Path("demo/list.json").read_text(encoding="utf-8"))
print(text[0])
print(len(back))
print(back[1]["to"])
print(json.dumps({"run_date": date(2026, 12, 7)}))
```

**Questions:** What does each of the four `print` lines show, in order? Does it finish, or stop with an error? If it stops, where?

**My prediction:**

1. `print(text[0])`: `{"to": "tom.becker@example.com", "subject": "Boiler service"}`
2. `print(len(back))`: `2`
3. `print(back[1]["to"])`: `priya.nair@example.com`
4. `print(json.dumps({"run_date": date(2026, 12, 7)}))`: I am confused about this line, as `dumps` turns the JSON into text. It would be `run_date:2026 -12 - 7`.

Finish or error: not answered.

## Lab step 14: JSON demo, result

**Actual result:** `[`, `2`, `priya.nair@example.com`, then it stopped on line 17 with `TypeError: Object of type date is not JSON serializable`. Exit code 1.

**Was I right?** Lines 2 and 3 yes, lines 1 and 4 no. I asked the agent to compare my guess with the output, so the agent explained the differences:

- Line 1: `text` is one long piece of text, not a list, so `text[0]` is its first character, `[`. My answer is what `back[0]` holds.
- Line 4: JSON has no date type, so `dumps` refuses a `date` and the program stops. Nothing is printed for this line.

## Lab step 14: JSON demo, Modify, prediction before the run

**Change:** the last line becomes `print(json.dumps({"run_date": str(date(2026, 12, 7))}))`.

**Question:** What exactly does this line print?

**My prediction:** `{"run_date": "2026-12-07"}`

## Lab step 14: JSON demo, Modify, result

**Actual result:** `{"run_date": "2026-12-07"}`, and the program finished with exit code 0.

**Was I right?** Yes, character for character.

## Lab step 14: `send` writes `outbox/plan.json`, prediction before the tests

**Commands, in this order, after the code is written:**

1. `uv run mailroom send issues/issue-01.md --dry-run --run-date 2026-12-07`
2. `uv run mailroom send issues/broken_issue.md --dry-run --run-date 2026-12-07`

**Questions:**

1. What does each command print, and what is its exit code?
2. After the first command, how many entries are in `outbox/plan.json`, and what are the first entry's `to` and the start of its `text`?
3. After the second command, what is in the `outbox` folder?

**My prediction:**

1. `Sending is not built so use dry-run`, exit code 0. I gave one answer, not one per command.
2. All the subscribers, 24. The first is to Ayesha Khan, `ayesha.khan@example.com`, new-boiler-enquiry. Start of the `text`: not answered.
3. In the outbox there will be 24 entries.

## Lab step 14: `send` writes `outbox/plan.json`, result

**Actual result:**

1. The first command printed `Would send to 24 subscribers on 2027-01-04`, exit code 0. The second printed `no first_name` and `link not https`, one per line, exit code 1.
2. `outbox/plan.json` has 24 entries. The first is to `ayesha.khan@example.com`, and its `text` starts with a blank line, then `Hi Ayesha,`.
3. After the second command the `outbox` folder still holds one file, `plan.json`, with the same 24 entries from the first command. The broken issue did not write or change it.

**Was I right?** Partly.

- Question 1: no. `Sending is not built so use dry-run` is printed only when `--dry-run` is missing. Exit code 0 was right for the first command, not for the second.
- Question 2: yes, 24 entries and Ayesha first. The entry holds only `to`, `subject` and `text`, so her group is not in it.
- Question 3: yes, the 24 entries are still there.

## Fix 10: Bradford address and our own unsubscribe link, prediction before the run

**Change:** in `plan.py`, `COMPANY_ADDRESS` becomes `12 Heating Lane, Bradford` and `UNSUBSCRIBE_URL` becomes `https://safeplumbingandheating.example/unsubscribe`.

**Question:** Which address does `outbox/plan.json` show right now, and which will it show after the dry run is run again?

**My prediction:** It will show the old address now, and change to the new one after the dry run.

## Fix 10: Bradford address and our own unsubscribe link, result

**Actual result:** before the run, all 24 entries showed `12 heating Lane, Portland, OR 97201`. After the dry run, all 24 show `12 Heating Lane, Bradford` and `https://safeplumbingandheating.example/unsubscribe`. All 143 tests passed and Pyright reported 0 errors.

**Was I right?** Yes, both parts. Changing the code does not change a file the program wrote earlier; the file changes only when the program writes it again.

## Quiz: why JSON from a file is checked again

**Question 1:** Our program wrote `plan.json` from subscribers that `Subscriber` had already checked. Later, the sender will read that file back. Why should it check the entries again?

**My answer:** to ensure that the correct subscribers, with the correct group, are being sent an email.

**Was I right?** Partly. Sending to the correct subscribers is the goal. The reason is that the first check was on the `Subscriber` objects in memory, not on the file: someone could edit or damage `plan.json` before it is read, so it is outside data again. The plan has no group, only `to`, `subject` and `text`, and a model cannot tell that a well-formed address belongs to the wrong person.

**Question 2:** Someone opens `plan.json` and changes one entry's `to` from `ayesha.khan@example.com` to `ayesha.khan@example`. `python -m json.tool` still reads the file with no error. Why doesn't it catch this, and what would?

**My answer:** because the subscribers had already been checked by the model, and now they are in the JSON from which they will be sent, so the changes that happened in the JSON will not be checked again.

**Actual result:** `json.tool` accepted `{"to": "ayesha.khan@example"}` with exit code 0. `Subscriber` refused the same address: `email: value is not a valid email address: The part after the @-sign is not valid. It should have a period.`

**Was I right?** Partly. Yes, the model's check came before the change, so it does not cover it. I did not say why `json.tool` misses it, or what would catch it; the agent told me: `json.tool` checks only that the text is proper JSON, and a model run when the file is read would refuse the address.

## Lab step 15: `httpx` demo, prediction before the run

**Demo:** `DEMO_KEY` is not set, and the real practice server is running with no emails in it.

```python
import os

import httpx


def pretend_server(request: httpx.Request) -> httpx.Response:
    if request.method == "POST":
        return httpx.Response(200, json={"id": "abc"})
    return httpx.Response(404, json={"message": "not found"})


key: str = os.environ.get("DEMO_KEY", "re_practice")
headers: dict[str, str] = {"Authorization": "Bearer " + key}
client: httpx.Client = httpx.Client(transport=httpx.MockTransport(pretend_server))

sent: httpx.Response = client.post("http://localhost:4000/emails", headers=headers, json={"to": "delivered@resend.dev"})
print(sent.status_code)
print(sent.json()["id"])

back: httpx.Response = client.get("http://localhost:4000/emails/abc", headers=headers)
print(back.status_code)
print(headers["Authorization"])
```

**Questions:**

1. What does each of the four `print` lines show, in order?
2. Does it finish, or stop with an error? If it stops, where?
3. How many emails does the real practice server hold afterwards?

**My prediction:**

1. `200`, `abc`, `200`, `Bearer re_practice`
2. Not answered.
3. Not answered.

## Lab step 15: `httpx` demo, result

**Actual result:** `200`, `abc`, `404`, `Bearer re_practice`, and the program finished with exit code 0. The practice server was off during the first run, so the demo was run again with it on: the same output, and the server held 0 emails before and 0 after.

**Was I right?** Lines 1, 2 and 4 yes, line 3 no. I asked the agent to explain each `print`, so the agent explained the difference: `back` came from `client.get(...)`, so `request.method` was `"GET"`, the `if` was false, and `pretend_server` returned its last line, the 404. Questions 2 and 3 I did not answer.

## Lab step 15: `send-one`, prediction before the tests

**Commands, in this order:**

1. `uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev`
2. `uv run mailroom send-one issues/broken_issue.md --to delivered@resend.dev`
3. `uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev`, with `RESEND_API_URL` set to `https://api.resend.com`

**Questions:**

1. What does each command print, and what is its exit code?
2. After all three, how many emails does the practice server hold?
3. What is the first line of text in the stored email or emails?

**My prediction:** this is for the program as it is now, before `send-one` is built.

1. `Unknown command` for all three, as nothing is built. Exit code 2.
2. Not answered.
3. Not answered.

## Lab step 15: `send-one`, result before the code

**Actual result:** `Unknown command` for all three, exit code 0 each time.

**Was I right?** The text yes, the exit code no. Our code gives an unknown command exit code 0. Exit code 2 is for a file or a flag value that cannot be used.

## Lab step 15: `send-one`, prediction before the real run

**Commands, in this order, now that the code is built:** the practice server is on, with no emails in it.

1. `uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev`
2. `uv run mailroom send-one issues/broken_issue.md --to delivered@resend.dev`
3. The first command again, with `RESEND_API_URL` set to `https://api.resend.com`

**Questions:**

1. What does each command print now, and what is its exit code?
2. How many emails does the practice server hold after all three?
3. What greeting is in the stored email or emails?

**My prediction:**

1. First command: delivered successfully, exit code 0. Second: exit code 1, as some values are missing, a `ValueError`. Third: no, there is no real API key. Exit code not answered.
2. Not answered.
3. Not answered.

## Lab step 15: `send-one`, result of the real run

**Actual result:**

1. `200`, `963d1b19-251c-41fa-a2e5-23aa27fc1612`, `email.delivered`, one per line, exit code 0.
2. `no first_name` and `link not https`, one per line, exit code 1.
3. `Server is not localhost: https://api.resend.com`, exit code 2.

The practice server held 1 email after all three, and its greeting is `Hi Dear Customer,`. A made-up gmail recipient was refused too, with exit code 2, and the server still held 1 email.

**Was I right?** Partly.

- First command: yes, delivered, exit code 0.
- Second command: exit code 1 was right, but there is no `ValueError`, as I said at Investigate. The check gives back a list of problems and the command prints them.
- Third command: refused, but not because of the key. As I said at Investigate, it was refused because the address is not localhost. That guard runs before any request, so the key was never used.

## Quiz: where the key comes from, and why

Asked after three sending tests, with no project files changed: the email to `delivered@resend.dev` was in the practice server's list, and a gmail recipient and the server `https://api.resend.com` were each refused with exit code 2 and 0 network attempts.

**Question 1:** When you run `send-one`, where does the program get the key from? Name the place it looks first, and what it uses if nothing is there.

**My answer:** It takes it from the environment. I also gave three lines from `sender.py`: `DEFAULT_URL`, `DEFAULT_KEY` and `FROM_EMAIL`.

**Was I right?** Yes: the environment first, then `DEFAULT_KEY`, which is `re_practice`. The agent added that only `DEFAULT_KEY` is about the key: `DEFAULT_URL` is the fallback for the server address, and `FROM_EMAIL` is the sender's address, fixed in the code.

**Question 2:** Why does the program read the key from the environment, instead of having a real key written in the code?

**My answer:** Keys are always written in the environment to keep them safe and out of reach of others. The program looks in the environment first, and when the key is not found there it uses the key written in `sender.py`.

**Was I right?** Yes. The agent added two things: this repo is public and git history keeps a key even after it is deleted, and the fallback is safe in the code only because `re_practice` is a fake key.

**Then I asked** which line looks in the environment first. It is in `run_main`, in `commands.py`: `key: str = os.environ.get("RESEND_API_KEY", DEFAULT_KEY)`.

## Lab step 16: what the server sends on a failure, prediction

**Runs, in this order:**

1. `POST /emails` to the practice server, with no `subject`. Prints `first.status_code`, then `first.text`.
2. `GET /emails/does-not-exist`. Prints `second.status_code`, then `second.text`.
3. After I stop the server: `uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev`

**Questions:**

1. Run 1: what status code comes back, and what does the body say?
2. Run 2: what status code comes back, and what does the body say?
3. Run 3: what gets printed, and what is the exit code?

**My prediction,** written next to each `print`:

- `print(first.status_code)`: 200
- `print(first.text)`: `Hello`, exit code 0
- `print(second.status_code)`: 404, exit code 1
- `print(second.text)`: not connected to the server, exit code 2

I gave no separate answer labelled run 3.

## Lab step 16: run 3, prediction made clear before the run

"Not connected to the server, exit code 2" was my guess for run 3, `send-one` with the server stopped. It was not for `print(second.text)`, so I gave no guess for the body of run 2. I said this after seeing runs 1 and 2, and before run 3.

## Lab step 16: what the server sends on a failure, result

**Actual result:**

1. `POST /emails` with no `subject`: `422`, `{"statusCode":422,"name":"validation_error","message":"Missing required field: subject"}`
2. `GET /emails/does-not-exist`: `404`, `{"statusCode":404,"name":"not_found","message":"Email not found"}`
3. `send-one` with the server stopped: a traceback ending in `httpx.ConnectError: [WinError 10061] No connection could be made because the target machine actively refused it`, exit code 1.

Runs 1 and 2 were one script, which finished with exit code 0.

**Was I right?** Partly. At Investigate I said: 404 matched, 422 and exit code 1 differed. I had guessed 200 for the missing subject, and exit code 2 for the stopped server.

## Lab step 16: my rule, decided before the tests

I skipped Modify. I asked the agent for questions and a recommended answer to each, and chose the recommended answer for all five:

1. The server answers 422: print `Server refused the email: ` and the server's own message. Exit code 1.
2. The server answers 404: print `Unknown email id: ` and the id. Exit code 1.
3. No connection: print `Practice server is not running. Start it with: npx emulate@0.12.3 start --service resend`. Exit code 2.
4. Exit codes: 1 when the server was reached and reported a problem, 2 when the server could not be used at all.
5. A failed request is sent once. Nothing is retried.

## Lab step 16: `send-one`, prediction before the real run

**Command, run twice now that the code is built:** `uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev`

1. With the practice server off.
2. After the server is started again.

**Questions:**

1. What does each run print, and what is its exit code?
2. After both runs, how many emails does the practice server hold?

**My prediction:**

1. Server off: `Practice server is not running. Start it with: npx emulate@0.12.3 start --service resend`, exit code 2. Server on: the command runs successfully, exit code 0.
2. It holds one email.

## Lab step 16: `send-one`, result of the real run

**Actual result:**

1. Server off: `Practice server is not running. Start it with: npx emulate@0.12.3 start --service resend`, exit code 2.
2. Server on: `200`, `68999b6f-9c6b-4a1f-bbb3-bbc821dd7d43`, `email.delivered`, one per line, exit code 0.

The practice server held 0 emails before the second run and 1 after it.

**Was I right?** Yes, on all of it: the message and both exit codes, and one email.

## Lab step 16: a 401, my rule, decided before the tests

I asked what Mailroom would do with a 401 from the real service. It never gets one, because `send_email` refuses any server that is not `localhost` before a request is made. If a 401 did arrive, it would print Pydantic's own error text, because nothing handles a 401 yet. Resend's documentation lists `API key is invalid` as a 401 when sending.

I chose the agent's recommended message: when the server answers a send with 401, print `Server refused the key: `, the server's own message, then `. Check RESEND_API_KEY`. Exit code 1 and sent once, from my earlier rules.

## Lab step 16: the 401 tests, prediction before the code

**Command:** `uv run pytest`, with two new tests added (`test_send_one_401_says_to_check_the_key` and `test_send_one_401_is_sent_once`) and `sender.py` unchanged. Before them there are 164 tests, all passing.

**Question:** How many pass, how many fail, and which ones?

**My prediction:** 164 pass and 2 fail, because the tests are written but there is no code for them to test yet. I also asked what the two tests are for: I think the first checks the key and the second sends the email.

## Lab step 16: the 401 tests, result

**Actual result:** before the code, 1 failed and 165 passed. `test_send_one_401_says_to_check_the_key` failed, because the text was Pydantic's `1 validation error for SentEmail...`. `test_send_one_401_is_sent_once` passed. After the code, 166 passed.

**Was I right?** Partly. I guessed 2 failures and there was 1. The second test passed before the code because Mailroom already sent one `POST` and stopped. It is there to catch a retry added later.

**What the two tests are for, corrected by the agent:** neither checks a real key or sends a real email. Both use the pretend server, which always answers 401. The first checks the message and the exit code; the second counts the requests.

## Quiz: which failures are worth retrying

Asked after testing the failures on the practice server, with no project files changed: an empty subject got a 422, an unknown id got a 404, and port 4999, where nothing runs, gave `Practice server is not running...` with exit code 2.

**Question 1:** The server answered 422 because the subject was missing. If Mailroom sent exactly the same request again, what would happen, and is it worth retrying? Why?

**My answer:** Not worth it, because a retry brings the same error again: 422, with exit code 1.

**Was I right?** Yes.

**Question 2:** Nothing was running at port 4999, so no server answered at all. If Mailroom sent exactly the same request again a little later, what could happen, and is it worth retrying? Why?

**My answer:** No, it is still not worth trying, as the server is not running and the exit code will be 2. If the real server is out of service for a moment, a retry may send 2 emails, so it is worth doing carefully.

**Was I right?** Partly. An immediate retry does fail again with exit code 2. Corrected by the agent: when the connection is refused, nothing was sent, so a later retry cannot send twice, and it can work if the server is back. The risk of 2 emails belongs to a different failure: the server was reached, but its reply never came back.

## Quiz: what `sent` and `back` hold

Asked after I had thought that `sent` was the sending itself, and that `GET` was the server's reply.

**Question:** When the server refuses an email with a 422, which variable holds that 422, `sent` or `back`, and what is in the other one at that moment?

**My answer:** `sent` holds the reply from the server: 422, `Server refused the email: Missing required field: subject`, or anything else the Pydantic model makes sure the issue has. `back` holds something only when the email was sent successfully: status code 200 and `email.delivered`.

**Was I right?** Yes on the main point: `sent` holds the 422, and `back` is only filled after a successful `POST`. Corrected by the agent: `sent` holds the server's own words, `Missing required field: subject`, and Mailroom adds `Server refused the email: ` in front. The server decides that a subject is required, not our Pydantic model; `ErrorReply` only checks that the reply has a `message`. At that moment `back` does not exist yet, because `raise` stops `send_email` before that line. `back` can also hold a 404.
