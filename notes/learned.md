# What I have learned

Baseline: the Agent Factory course up to and including lesson 14.5 (What a schema holds, and what it lets through). Updated from 13.8 to 13.10, then to 13.11, on 2026-12-05, to 13.12 on 2026-12-09, to 14.2 on 2026-12-10, to 14.3 later on 2026-12-10, to 14.4 on 2026-12-12, and to 14.5 later on 2026-12-12; rows below learned in Steps 1–5 were added when the baseline was still 13.8, and Step 6–7 rows when it was 13.10. The package and `uv add` rows were learned here before 14.1 covered them.
This file tracks what this project has added on top of that. The agent updates it at the moments listed in `AGENTS.md` (section 4, "Learning log").

Status:
- **confirmed**: you showed it, for example with a correct guess, or by fixing a wrong guess (see `prediction.md`).
- **used, not confirmed**: it is in the project code, but no guess or check has tested it yet.

## Learned

| Concept | One-line meaning | Step | Status |
| ------- | ---------------- | ---- | ------ |
| `assert` | Does nothing if true, stops with `AssertionError` if false; a passing assert prints nothing (no `True`) | 2 | confirmed (prediction.md, Step 2, Step 2 rewrite, and Step 4 checks after the code, Modify run) |
| Checks in `checks.py` | The asserts live in their own file and run with `uv run python checks.py`; every check must pass before the next step. Replaced by pytest (`test_mailroom.py`) after Step 8 | 2 checks move | confirmed (prediction.md, Step 2 checks move) |
| Importing from your own file | Every `.py` file is a module; `from mailroom import ...` runs `mailroom.py` once and takes out the names listed; a missing file gives `ModuleNotFoundError` | 2 checks move | confirmed (taught; guessed both runs right) |
| A file with only functions prints nothing | `def` only defines a function; nothing runs until something calls it | 2 checks move | confirmed (guessed `mailroom.py` prints nothing) |
| Return type `-> None` | The function returns nothing; it can still `print` | 2 fix | confirmed (prediction.md, Step 2 fix) |
| Type hints | Labels for the kind of data (`int`, `str`, `dict[str, int]`); they do not change what the code does | 2 fix | confirmed (prediction.md, Step 2 fix) |
| `from pathlib import Path` | Takes the `Path` tool out of the `pathlib` module so the file can use it | 2 rewrite | confirmed (pathlib demo) |
| `.split("\n")` on file text | Cuts the text at every newline, so each line becomes one list item; `[0]` is the header | 2 rewrite | confirmed (pathlib demo) |
| Empty last item after `.split("\n")` | The file ends with a newline, so the list has one extra `""` item at the end (26 items, not 25) | 2 rewrite | confirmed (guessed `lines[25]` is empty) |
| `NameError` | Using a name Python doesn't know, e.g. `Path` without its import | 2 rewrite | confirmed (pathlib demo) |
| `.split(",")` and `parts[3]` | Cuts one CSV line into fields; index 3 is the `group` column | 2 rewrite | confirmed (prediction.md, Step 2 rewrite) |
| `import sys` and `sys.argv` | `sys.argv` is the list of words on the command line; `[0]` is the file, `[1]` the first word after it; lets one program do different jobs | 3 | confirmed (argv demo) |
| `IndexError` | Asking for a list position that doesn't exist, e.g. `sys.argv[1]` with no word typed | 3 | confirmed (argv demo, corrected at Investigate) |
| `ImportError` (cannot import name) | The file exists but doesn't have the name you asked for, so `from mailroom import run_command` stops at line 1 | 3 | confirmed (guessed the Step 3 failing run exactly) |
| `len(args) < 2` guard | Checks there is a word after the file name before using `args[1]`, so no word means no `IndexError` | 3 | confirmed (guessed `uv run mailroom.py` prints nothing) |
| A message is not an error | `return "Unknown command"` is ordinary text that gets printed; the program still finishes normally. Only a traceback means an error | 3 | confirmed (corrected at Investigate, `hello` run) |
| `==` on text is case-sensitive | `"Subscribers" == "subscribers"` is `False`, so a capital S gives `Unknown command` | 3 | confirmed (Modify run, `Subscribers`) |
| Joining text with `+` | `"Unknown command: " + word` sticks two strings together | 3 | confirmed (Modify run, `hello`) |
| Looping over a dict | `for key in d:` visits each key in the order they were added; `d[key]` gets its value | 3 Make | confirmed (dict loop demo, corrected at Investigate) |
| A second input catches a faked answer | One check can pass with code that just returns 24; a different input (the 6-row copy) shows the code really counts | 3 test | confirmed (subscriber count retest, Question 1) |
| A mismatch means recheck both | If code and check disagree, redo your own count first, then look at the code; never change the check to make it pass | 3 test | confirmed (subscriber count retest, Question 2) |
| Expected answers before code | A check must use a number found without the code (e.g. counting the CSV yourself); copying the code's output into the check would pass even if the code is wrong | 3 | confirmed (subscriber count test, answered both questions) |
| `from datetime import date, timedelta` (13.9) | Brings in the calendar-day type and the "number of days" type | 4 | used, not confirmed |
| `date.fromisoformat(text)` | Turns ISO text like `"2026-11-20"` into a real date | 4 | confirmed (prediction.md, Step 4 date demo) |
| `date ± timedelta(days=N)` | Moves a date by N days, crossing month and year ends correctly | 4 | confirmed (prediction.md, Step 4 date demo) |
| Comparing dates with `<=` / `>=` | Earlier dates are "smaller"; the answer is `True` or `False` | 4 | confirmed (Step 4 date demo, corrected at Investigate) |
| `.weekday()` | Day of the week as a number: Monday 0 … Sunday 6 | 4 | confirmed (Step 4 date demo, corrected at Investigate) |
| `date(y, m, d)` and `str(d)` | Builds a date from numbers; `str` turns it back into `"YYYY-MM-DD"` text | 4 | confirmed (Step 4 date demo, corrected at Investigate) |
| `date.today()` | Reads today's date from the computer's clock; allowed only in the command-line code, never in the logic | 5 | confirmed (prediction.md, Step 5 `date.today()` demo) |
| Reading a flag from `sys.argv` | `"--run-date" in args` checks it's there, `args.index(...)` finds its position, `args[position + 1]` is the value after it | 5 | confirmed (prediction.md, Step 5 `--run-date` flag demo) |
| `TypeError` (wrong arguments) | Calling a function with arguments it doesn't take, e.g. `date.today("saturday")` gives `takes no arguments (1 given)` | 5 | confirmed (prediction.md, Step 5 Modify run) |
| Checks stop at the first failing `assert` | The run stops at the first `AssertionError`; the checks below it never run | 5 | confirmed (prediction.md, Step 5 checks before the code, corrected at Investigate) |
| `return` does not print | `run_command` only hands text back; the assert compares it silently, and only `mailroom.py`'s `print(output)` shows it | 5 | confirmed (prediction.md, Step 5 checks after the code, corrected at Investigate) |
| `--run-date` with a today fallback | `next_send` uses `--run-date` if given, otherwise `str(date.today())`; only `run_command` reads today's date | 5 | confirmed (prediction.md, Step 5 Modify run, no `--run-date`) |
| `while day.weekday() != 0:` | Keeps adding a day until it reaches Monday; used in `next_send` | 4 | used, not confirmed |
| Rolling month 12 to 13 | `if month == 13:` sets the month to 1 and adds 1 to the year | 4 | used, not confirmed |
| `dict.get(key, default)` (13.7) | Gets the value for a key, or `default` if the key is missing | 2 rewrite | used, not confirmed |
| Skipping with `continue` and a `bool` flag | `is_header` skips the first line once; `line.strip() == ""` skips empty lines | 2 rewrite | used, not confirmed |
| `int(text)` for a flag value | Turns the word after `--since-days` (text like `"30"`) into a number | 6 | used, not confirmed |
| Two flags in one command | `subscribers --since-days N --run-date DATE` reads both flags the same way; `--run-date` falls back to today | 6 | confirmed (prediction.md, Step 6 checks after the code, rerun) |
| `not` with `.startswith()` | `if not first.startswith("Subject:")` is true when the first line does NOT begin with `Subject:` | 7 | used, not confirmed |
| Reading a traceback (13.10) | Read the last line first (error type and message); just above it are the failing code line and its `File ..., line N`; then trace the bad value back to where it was made (e.g. typed on the command line) | quiz after Step 6 | confirmed (prediction.md, Reading a traceback quiz; origin of the bad value corrected at Investigate) |
| `.lower()` | Gives a small-letter copy of the text; the original variable is unchanged | 7 | confirmed (prediction.md, Step 7 string tools demo) |
| `in` on text | `"tap" in text` is `True` if the piece appears anywhere, even inside another word (`mixtape`) | 7 | confirmed (prediction.md, Step 7 string tools demo, corrected at Investigate) |
| `.startswith("...")` | `True` if the text begins with exactly that; case-sensitive like `==` | 7 | confirmed (prediction.md, Step 7 string tools demo) |
| `ImportError` vs `AssertionError` | `ImportError` only when a name in the import line is missing; if every name exists but a function gives the wrong answer (e.g. no `check` branch, so `Unknown command`), the run stops at that `assert` with `AssertionError` | 8 | confirmed (prediction.md, Step 8 checks before the code, corrected at Investigate) |
| A file name as a command-line word | `check FILE` takes the path from `args[2]`; `len(args) < 3` guards against no file name | 8 | used, not confirmed |
| pytest (13.11) | `uv run pytest` finds every `test_...` function in `test_*.py` files, runs each one separately and reports a pass/fail count; one dot per passing test | pytest move | confirmed (prediction.md, pytest move, first run) |
| One test per behaviour, named for it | Each `assert` gets its own `def test_<behaviour>() -> None:`; a failing test shows its name, and the other tests still run (in `checks.py` the first failure hid every assert below it) | pytest move | confirmed (prediction.md, pytest move, Modify 1 and Modify 2, and Why one test per behaviour quiz Q1, corrected at Investigate) |
| Each test builds its own data | A test makes what it needs inside itself (e.g. calls `count_by_group(PATH)`) instead of sharing a variable at the top of the file: it can run alone (`-k`), a crash stays in that test, and no test can change another's data | pytest quiz | confirmed (prediction.md, Why one test per behaviour quiz Q2, corrected at Investigate) |
| A missing branch fails every test that needs it | With no `send` branch, every `send` test falls to the last line and gets `Unknown command`, so all 5 new tests fail, not some; count the total first (24 + 5 = 29) | 9 | confirmed (prediction.md, Step 9 tests before the code, corrected at Investigate) |
| `--dry-run` flag | `send FILE --dry-run` checks the issue, then returns "Would send to N subscribers on DATE" and sends nothing; `not "--dry-run" in args` is true when the flag is missing | 9 | used, not confirmed |
| A flag where the file name should be | `send --dry-run` has 3 words, so `len(args) < 3` is not enough; `args[2].startswith("--")` catches a flag sitting in the file-name place | 9 | used, not confirmed |
| Slicing `text[8:]` | Gives a copy of the text from position 8 (counting from 0) to the end; `first[8:]` is everything after `Subject:`, including the space at position 8 | 10 | confirmed (prediction.md, Step 10 slicing demo, corrected at Investigate) |
| An import error stops every test | With pytest, a missing name in the import line stops the whole test file loading: `collected 0 items / 1 error`, so old tests do not run either (not "33 pass, 9 fail") | 10, 11 | confirmed (prediction.md, Step 11 tests before the code, corrected at Investigate) |
| `len()` on text counts characters | `len(preview)` counts every character, spaces too, not words; the issue_01 preview is 81 characters | 11 | confirmed (prediction.md, Step 11 Modify run, corrected at Investigate) |
| Counting with `.split()` | `len(text.split("](http://")) - 1` is how many times the piece appears: n pieces cut the text into n + 1 parts | 11 | used, not confirmed |
| `or` with `not` | `if not has_footer_line or not has_unsubscribe:` is true when either footer line is missing | 11 | used, not confirmed |
| Exit codes and `sys.exit(n)` | Every program ends with a number: 0 means it worked, any other number means something went wrong; `sys.exit(n)` stops the program on that line with exit code `n`. PowerShell shows the last one with `$LASTEXITCODE` | 12 (learn) | confirmed (prediction.md, Step 12 exit code demo, corrected at Investigate) |
| Building a report line by line | `report = report + "\n"` before each problem except the first, so `check FILE` prints one problem per line with no blank line at the top | 12 | used, not confirmed |
| Exit code only for `check` | `if len(sys.argv) > 1 and sys.argv[1] == "check":` runs `sys.exit(check_exit_code(output))`: exit 0 for `OK`, 1 for anything else | 12 | used, not confirmed |
| Remembering a position with a counter | `position` goes up by 1 for every line; `last_index = position` runs only on non-blank lines, so after the loop it holds the last non-blank line (15 in issue_01.md, not the `""` item at 16) | 13 | confirmed (prediction.md, Step 13 tests after the code) |
| Index arithmetic `lines[last_index - 1]` | The line just before the last non-blank one; `if last_index >= 1:` keeps it from going below 0 | 13 | used, not confirmed |
| `while` with `and` to scan lines | `while index < len(lines) and greeting == "":` walks forward to the greeting line; `while index >= 0 and lines[index].strip() == "":` walks back past blank lines to the sign-off. The first half stops it running off the list | 14 | used, not confirmed |
| A `bool` from a comparison | `has_sign_off = index >= 0 and lines[index].strip() == "..."` stores `True` or `False` directly, no `if` needed | 14 | used, not confirmed |
| Package (`src/mailroom/`) | A folder of modules with an `__init__.py`; you import a module inside it with a dot: `from mailroom.checks import find_problems`. The empty `__init__.py` holds no names, so `from mailroom import find_problems` no longer works; adding `from mailroom.checks import find_problems` to `__init__.py` makes it work again | package move (learn) | confirmed (prediction.md, Package move Modify 2) |
| `[project.scripts]` | `mailroom = "mailroom.commands:main"` in `pyproject.toml` means: the command `mailroom` calls `main()` in `mailroom/commands.py`; `uv run mailroom groups` replaces `uv run mailroom.py groups` | package move (learn) | confirmed (prediction.md, Package move Modify 1) |
| Code points vs graphemes | `len()` counts code points (pieces); some emoji are several pieces shown as one symbol: 👍🏽 is 👍 + skin tone (2), 👨‍👩‍👧 is 3 people + 2 joiners (5). A grapheme is one symbol the reader sees | 15 (learn) | confirmed (prediction.md, Step 15 `len()` emoji demo and Modify run) |
| `grapheme.length(text)` | Counts graphemes (symbols the reader sees), so 👨‍👩‍👧 is 1; `check_subject` and `find_problems` use it for the 50 and 90 limits instead of `len()` | 15 | confirmed (prediction.md, Step 15 tests after the code) |
| `uv add` a library | `uv add grapheme` downloads someone else's package into `.venv` and lists it under `dependencies` in `pyproject.toml` (exact version in `uv.lock`); then `import grapheme` works | 15 | used, not confirmed |
| `.replace(old, new)` | Gives a copy of the text with every `old` swapped for `new`; the original is unchanged, and if `old` is not there the copy is the same text | Subscriber/Issue (learn) | confirmed (prediction.md, `.replace()` demo, corrected at Investigate) |
| A record from a CSV line | `read_subscribers` builds one frozen `Subscriber` per line with named fields (`first_name=parts[0]`, ..., `joined_on=date.fromisoformat(parts[4])`), so the column numbers live in one place and the rest of the code reads `subscriber.group` | 16 | used, not confirmed |
| `Issue` cuts the text once | `Issue(text)` runs `__init__`, which fills `subject`, `preview` (`None` if the line is missing), `body` (lines from position 2) and `links`; other code reads `issue.subject` instead of cutting the text again | 17 | used, not confirmed |
| URLs by cutting at `"]("` | `text.split("](")` skips the first piece (before any link); each later piece starts with a URL, and `piece.split(")")[0]` keeps just the URL | 17 | used, not confirmed |
| `personalize` leaves the object unchanged | It returns `self._text.replace(...)`, a new text; `issue._text` still holds `{{first_name}}` afterwards | 17 | confirmed (prediction.md, Step 17 Modify run) |
| A leading `_` is a marker, not a lock | Code outside the class can still read `issue._text` and Python runs it with no error; the `_` only tells people (and Pyright strict) it is meant for the class's own methods | 17 | confirmed (prediction.md, Step 17 Modify run) |
| `AttributeError` | Asking an object for something it does not have: `check_issue` still ran `text.split(...)`, but `text` was now an `Issue`, which has no `.split`, so every check test stopped with `'Issue' object has no attribute 'split'` | 18 | confirmed (prediction.md, Step 18 tests before the code, corrected at Investigate) |
| Pass objects, not raw data | Checks take `issue: Issue` and read `issue.subject`, `issue.body`, `issue.links`; counts loop over `read_subscribers(path)` and read `subscriber.group`, `subscriber.joined_on`. Text is cut up only once, in `Issue(text)` and `read_subscribers` | 18 | used, not confirmed |
| `is None` / `is not None` with `str \| None` | `if issue.subject is None:` handles the missing case first; after that Pyright knows `issue.subject` is a `str` | 18 | used, not confirmed |
| `send` checks more | `send FILE --dry-run` runs `check_issue`, then `find_problems`; any problems come back one per line and nothing is sent, so an issue with no `Preview:` line is stopped with `preview missing` | 19 | used, not confirmed |
| One helper for one repeated job | `problems_report(problems)` builds the one-per-line report; `check` and `send` both call it instead of each having the same loop | 19 | used, not confirmed |
| What `@dataclass` writes for you | `__init__` (fills the fields), `__repr__` (`print` shows `Subscriber(first_name='Ayesha', ...)`), `__eq__` (`==` is `True` when every field matches, even for two separate objects); `frozen=True` adds a guard, so `first.group = "landlord"` stops with `FrozenInstanceError: cannot assign to field 'group'` | dataclass demo (asked) | confirmed (prediction.md, `@dataclass` demo, frozen guard corrected at Investigate) |
| Field or method? | Same answer every time and no input needed: work it out once in `__init__` and store it as a field (`issue.links`). The answer depends on an input passed in: make it a method with a parameter (`issue.personalize("Ayesha")`, a different answer per subscriber). `links` is a field, not a `@property` (a separate Python feature, not taught) | field vs method (asked) | used, not confirmed |
| `.strip()` is not `.split()` | `.strip()` removes spaces from the two ends and gives back one text; `.split()` cuts text into a list | 10 | confirmed (prediction.md, Step 10 slicing demo, corrected at Investigate) |
| Shallow vs deep module (Ousterhout) | Shallow: the interface is about as big as the body, so calling it hides almost nothing (`read_issue` is a one-line wrapper). Deep: a small interface hiding a lot of work (`find_problems` takes one text and hides every issue rule). One shallow piece is fine; many add names without hiding work | after package move (asked) | used, not confirmed |
| Pyright | A type checker: `uv run pyright` reads the code without running it and reports every value that does not match its type hint (file:line:column, then `N errors`, exit code 1 if any). Installed with `uv add --dev pyright`; `uv run python` ignores hints entirely | pyright (learn) | confirmed (prediction.md, Pyright demo, its Modify run, and Pyright on the mailroom project) |
| Pyright strict mode | `typeCheckingMode = "strict"` under `[tool.pyright]` in `pyproject.toml` turns on more rules: it also reports missing hints and any value whose type is `Unknown`, such as from a library with no hints (`grapheme`) | pyright strict | confirmed (prediction.md, Pyright strict mode, corrected at Investigate) |
| `# pyright: ignore[rule]` | A comment at the end of one line that makes Pyright skip that one named rule on that line only; Python treats it as an ordinary comment. The rule name is the word in brackets at the end of Pyright's error | pyright ignore (learn) | confirmed (prediction.md, `# pyright: ignore[rule]` demo) |
| Dev dependencies (`--dev`) | `uv add --dev X` puts X under `[dependency-groups] dev`: tools only the builder uses (pytest, pyright). Plain `uv add` puts it under `dependencies`: what the program needs to run (grapheme) | pyright (asked) | used, not confirmed |
| Text times a number | `"4" * 2` is `"44"`: it repeats the text, no error, so a wrong type can run silently | pyright demo | confirmed (prediction.md, Pyright demo, corrected at Investigate) |
| `pytest -k NAME` | Runs only the tests whose name matches; pytest still collects every test (61) and reports the rest as deselected (60), so the summary is `1 passed, 60 deselected` | 30-day test rerun | confirmed (prediction.md, Running one test with `-k`) |
| Reading a container type in words | The outer word is the container, the word in brackets is the type of each item: `list[str]` is "a list where every item is text" (`check_subject` returns `["too long"]` or `[]`); `dict[str, int]` is "a dictionary with text keys and whole-number values" (`count_by_group` returns `{"landlord": 8}`) | type in words (asked) | used, not confirmed |
| What a type checker catches and cannot | Pyright catches a value of the wrong type (`"30"` where `days: int` is expected) without running anything; it cannot catch a value of the right type that is wrong (`"2026-02-30"` is a valid `str` but not a real date); that needs a test or a check in the code | type check quiz | confirmed (prediction.md, Quiz: what a type checker catches and what it cannot) |
| One module per job | Each rule lives in one module, so a change touches only that module: the subject limit only `checks.py`, the subscriber file only `subscribers.py` (`commands.py` imports `PATH` from it) | package check (quiz) | confirmed (prediction.md, Package check: why each module has one job) |
| Class fields vs dictionary keys | A class writes its field names down, so Pyright reports `subscriber.gruop` before the program runs; with `dict[str, str]` it only knows the keys are text, so `row["gruop"]` shows up only when that line runs, as a `KeyError` | class check (quiz) | used, not confirmed |
| A method lives with its data | `issue.personalize("Ayesha")` works because the replacing code is inside `Issue`, next to the text it uses; a plain dictionary only holds data, so the `.replace(...)` code has to live outside it | class check (quiz) | confirmed (prediction.md, Class check: what a class gives that a dictionary does not, Question 2) |
| `try` / `except ValidationError as error` | `try` runs the check; if the model refuses the row, Python jumps to `except` instead of stopping the program. `error.errors()` is a list with one item per broken field: `["loc"][0]` is the field, `["msg"]` is the reason | 20 (learn) | confirmed (prediction.md, Step 20 `try` / `except` demo) |
| `EmailStr` | A Pydantic field type: text that must be shaped like an email address. It checks the shape only, not that the inbox exists. Needs the `email-validator` package (`uv add "pydantic[email]"`) | 20 (learn) | confirmed (prediction.md, Step 20 `try` / `except` demo) |
| `Subscriber` as a Pydantic model (14.4) | One class holds the fields and their rules: `EmailStr`, `Literal[...]` for the three groups, `date`, `Field(min_length=1)` for first_name (consent became `Literal["waitlist form"]` in Step 22d). `read_subscribers` and `import FILE` both send rows through `Subscriber.model_validate(row)` | 20 | confirmed (prediction.md, Step 20 import, all 8 rows) |
| A rule the model cannot hold alone | "Not in the future" needs the run date, which is not in the row. So `check_rows` compares `subscriber.joined_on > run` after the model has handed back the checked `Subscriber` | 21 | confirmed (prediction.md, Import test quiz, Question 1) |
| `@field_validator("field", mode="before")` | Your own check inside a Pydantic model for one field. `mode="before"` gives it the raw text before Pydantic converts it; `return value` passes the text on, `raise ValueError("reason")` refuses it, and the reason arrives in the `ValidationError` | 22 (learn) | confirmed (prediction.md, Step 22 `@field_validator` demo, `"04"` answered at Investigate) |
| A new test can pass before the code | If the program already behaves as the test expects, the test passes straight away (Bilal: a blank last name was already accepted). It stays as a guard against a later change | 22b | confirmed (prediction.md, Step 22b tests before the code, corrected at Investigate) |
| `pytest.raises(SomeError)` | `with pytest.raises(ValidationError):` with the call indented under it: the test passes only if that code stops with that error. No error gives `DID NOT RAISE`; a different error also fails the test. Used to test that the model refuses a row | 22c (learn) | confirmed (prediction.md, Step 22c `pytest.raises` demo) |
| A validator that changes the value | `trim_spaces` returns `value.strip()` with `mode="before"`, so Pydantic checks and holds the trimmed text; `"   "` becomes `""` and `Field(min_length=1)` refuses it. One `@field_validator` can name two fields | 22c | confirmed (prediction.md, Step 22c tests after the code) |
| Not blank is not the same as valid | `Field(min_length=1)` only checks that there is some text, so consent `no` was accepted. `Literal["waitlist form"]` is a list of allowed values: anything not on it is refused, capitals included | 22d | confirmed (prediction.md, Import test quiz, Question 2) |
| `Path(...).write_text(text)` | Puts text into a file and replaces everything that was there; makes the file if it is missing. To add to a file: read the old text, join the new text on the end, write it all back | 23 (learn) | confirmed (prediction.md, Step 23 tests after the code) |
| `tmp_path` | A parameter name pytest fills in: an empty temporary folder, a new one for each test. `tmp_path / "list.csv"` is a file path inside it, so a test that saves never touches the real list | 23 (learn) | used, not confirmed |
| `Field(pattern=...)` on a field (14.5) | `email: EmailStr = Field(pattern=r"@example\.(com\|org\|net)$")`: the text must end with one of our three endings (`$` is the end of the text), or the model refuses the row and names `email` | fix 1 | used, not confirmed |
| Dates travel as `date` (14.2) | `count_joined_since`, `next_send` and `check_rows` take a `date`; `--run-date` text becomes a `date` only in `commands.py`, so Pyright reports `"2026-11-20"` passed to the logic before anything runs | fix 2 | used, not confirmed |
| `check` and `send` agree | `check` runs `check_issue` first and stops if it is not `OK`, then `find_problems`, the same order as `send`; an out-of-scope word now fails `check` too | fix 3 | used, not confirmed |
| Shape vs meaning (14.5) | Shape: is the value written the right way, which the model can tell from the row alone (`21/10/2026` is refused). Meaning: is a well-written value right, which needs other data (`2027-01-15` is refused only because `check_rows` compares it with the run date). A wrong date in the right shape is accepted. `2026-11-31` is a shape problem, because it is not a real date; "in the future" is always meaning, because it needs the run date | direction check (quiz) | confirmed (prediction.md, Quiz: shape and meaning, Question 2; in the second round I called a future date a shape problem, corrected by the agent) |
| The model reports every broken field (14.5) | It does not stop at the first problem: a row with a wrong group and a blank consent gets both reasons, joined with `; ` by `import_report` | import test (quiz) | confirmed (prediction.md, Quiz: two problems in one row, Question 2, corrected at Investigate) |
| Our own rule runs only after the model accepts the row | With a blank email and a future date, only the email is reported: `model_validate` refuses the row, so `check_rows` never compares the date. Fix the email and the next import reports the date | import test (quiz) | used, not confirmed |
| A test at the edge value | `>` and `>=` differ only when the two dates are equal, so only a test where `joined_on` is the run date can tell them apart; the other 95 tests passed with either one | fix 4 | confirmed (prediction.md, Quiz: `>` and `>=` on the run date, Question 2) |
| `raise` in ordinary code (14.6) | `raise ValueError("reason")` makes your own function stop on that line with an error; nothing after it in the function runs, and the error travels up to whoever called it until an `except` catches it | lab 13 (learn) | confirmed (prediction.md, Lab step 13 demo, corrected at Investigate) |
| `except FileNotFoundError` (14.6) | Catches only the error Python raises when a file is not there, so the program can say one plain sentence; any other kind of error still gets through | lab 13 (learn) | confirmed (prediction.md, Lab step 13 demo) |
| Collect, do not stop at the first (14.6) | `read_list` checks every row and gives back the good subscribers plus a list of problems, each with its line and field, so the owner can fix the whole file in one go | lab 13 | confirmed (prediction.md, Lab step 13 result) |
| What exit codes 0, 1 and 2 mean here | 0: everything is fine; 1: the file was read but something in it has a problem; 2: the file could not be used at all. One number for the whole run, so the messages say which line | lab 13 | confirmed (prediction.md, Lab step 13 result) |

Step 23 parked on branch parked/save-signups (not in the lab).

## Seen before the rewrite (no longer in the code)

The first Step 2 used these before you had been asked "Learn it now, or skip?". They were removed in the Step 2 rewrite. When a step needs one again, it gets the learn-or-skip question first.

| Concept | What you saw | Status |
| ------- | ------------ | ------ |
| `if __name__ == "__main__":` | Runs `main()` when the file is run directly, not when it is imported | confirmed (prediction.md, Step 2) |
| `csv.DictReader`, `with open(...)` | Another way to read the CSV | not taught |
| `.items()` on a dict | Loops over a dict as (key, value) pairs | not taught |

## Skipped (come back later)

Nothing yet.

## Next to learn

Likely concepts for the coming steps. Confirm each one when its step starts.

| Concept | Why it will be needed | Step |
| ------- | --------------------- | ---- |
| Reading a real traceback from bad data | A hand-typed `2026-02-30` now reaches `date.fromisoformat` through `subscribers --since-days`; Step 6 Modify was skipped, so this is still to try | later |
| `isinstance()` | Checking a value's data type in an `assert` (not in the book up to 13.11) | later |
| `mode="after"` in `@field_validator` | The check would get the value after Pydantic converts it; Step 22 Modify was skipped, so this is still to try | later |
| Reading `.env` values | `ALLOWED_RECIPIENTS` and the API key live in `.env` | sender |
| Sending through a practice mail server | Resend test addresses or Mailpit (you choose before building) | sender |
| Real `send` without `--dry-run` | It returns "Sending is not built so use dry-run" for now; Step 9 Modify was skipped, so no change to the `send` code has been tried yet | sender |
