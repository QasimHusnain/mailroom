# AGENTS.md — rules for any AI agent working in this repo

Read this whole file before doing anything. These rules apply to every change.

## 1. Context

- The business is **Safe Plumbing and Heating Ltd**, a UK heating company in Bradford / West Yorkshire.
- Services are **heating only**: boiler installation, boiler servicing and repair, central heating system installation, radiators, and only the plumbing a heating system needs (pipework to boilers, radiators, cylinders).
- **Out of scope:** kitchen, bathroom or toilet plumbing, taps, drains, and leaks that are not part of a heating system. Newsletter content and sample data must never mention these.
- Never put a real, identifiable person's name in code, data or content. Newsletter content uses the company name only.
- **Fictional sample names are allowed** in sample data such as the subscriber list (e.g. `data/subscribers.csv`), as long as each one is paired with a fake `@example.com`, `@example.org` or `@example.net` email.

## 2. What we are building

`mailroom` is a Python command-line tool for one newsletter: the Safe Plumbing and Heating Ltd customer newsletter. It:

1. Reads the subscriber list.
2. Checks a newsletter issue before sending.
3. Sends the issue to each subscriber through a **practice mail server only**: the local one started with `npx emulate@0.12.3 start --service resend`, at `http://localhost:4000`. Sent emails can be read at `http://localhost:4000/inbox`. Built so far: `send-one <issue> --to <email>`, which sends one email.
4. Has a `--dry-run` mode that prints what would be sent and sends nothing.

It is a package in `src/mailroom/`, run with `uv run mailroom <command>`:

- `subscribers.py`: the subscriber list and dates (`Subscriber`, the Pydantic model; `Row`, `Problem`, `RowResult`, `ListResult`; `check_columns`, `read_rows`, `read_subscribers`, `check_rows`, `read_list`, `count_subscribers`, `count_groups`, `count_by_group`, `count_joined`, `count_joined_since`, `find_first_name`, `next_send`).
- `issue.py`: an issue and reading an issue file (`Issue` with `subject`, `preview`, `body`, `links`, `personalize`; `read_issue`).
- `checks.py`: checking an issue (`check_issue`, `check_subject`, `find_problems`).
- `plan.py`: the send plan (`fill_issue`, `plan_entry`, `write_plan`): writes `outbox/plan.json`, which is never committed.
- `sender.py`: sending one email to the practice server and reading it back (`Recipient`, `SentEmail`, `StoredEmail`, `ErrorReply`, the Pydantic models; `SendResult`; `check_server`, `check_recipient`, `send_email`).
- `commands.py`: the command line (`CommandResult`, the text and exit code of one command; `run_with_outbox`, `run_with_code`, `run_command`, `check_issue_file`, `import_report`, `run_send_one`, `run_main`, `check_exit_code`, `main`).

## 3. Hard rules (never break these)

- **Never use a real person's email address in code, data or committed files.** Fake subscribers use `@example.com`, `@example.org` or `@example.net`.
- **Sending works only against localhost.** The sender refuses any server whose host is not `localhost`, with an error and before any request is made.
- **Recipient guard in code:** the sender refuses, with an error and before any request is made, any address that is not at `@example.com`, `@example.org`, `@example.net` or `@resend.dev`. There is no list of extra allowed addresses.
- **The key and the address come from the environment:** `RESEND_API_KEY` and `RESEND_API_URL`, read only in `commands.py` (`run_main`). The defaults are `re_practice` and `http://localhost:4000`.
- **Handle each status on purpose; never retry a 4xx.** A 401 to a send says the server refused the key, shows the server's own message and says to check `RESEND_API_KEY`; a 422 shows the server's own message; a 404 says the email id is unknown; all with exit code 1. No connection says the practice server is not running and how to start it, with exit code 2.
- **Tests never need the practice server.** They use `httpx.MockTransport` with a pretend server.
- **Use uv for everything:** `uv init`, `uv add`, `uv run`, `uv python`. Never use pip, venv or poetry directly.
- **Python 3.13**, pinned with uv (`.python-version`).
- **One module per job.** New code goes in the module whose job it is (see section 2). A new job gets its own module; never put two jobs in one module.
- **Pass objects, not raw data.** Pass `Subscriber` and `Issue` objects around, never raw rows or raw text. A CSV row becomes a `Subscriber` only through `Subscriber.model_validate(row)`, inside `subscribers.py` (`read_subscribers`, `check_rows`); issue text becomes an `Issue` only through `Issue(text)` / `read_issue` (`issue.py`). Any function that works on a subscriber or an issue takes these objects, not text.
- **Data from outside goes through the model before any code uses it.** Every row from a file, form or API is checked by its Pydantic model (a subscriber row by `Subscriber`, in `subscribers.py`) where it enters the program. Code uses only the object the model hands back, never the unchecked row. A refused row is reported with its reason, never fixed or dropped silently. JSON read from a file is outside data, so it goes through a model too.
- **The model checks the shape of one record.** Our own rules, written after the model, check meaning that needs other data, such as the run date.
- **Report every problem with its row.** Reading the subscriber list (`read_list`) checks every row and gives back the good subscribers plus every problem, each with its line number in the file (the header is line 1) and its field. Never stop at the first bad row. A command that finds problems prints all of them and ends with exit code 1.
- **No traceback for a user's mistake.** A missing file, a file that cannot be opened or is not UTF-8, a missing column, an extra column, or a wrong or missing value after a flag gives one plain sentence and exit code 2. Every `except` names the error it expects and reports it; never a bare `except:`, and never one that hides an error.
- **Only the commands module prints.** `print` and `sys.exit` appear only in `commands.py`. Every other module returns values.
- **Dates:** never read today's date inside the logic. Pass the run date in as a parameter. Only the command-line code (`read_run_date` in `commands.py`) may read today's date, and only when `--run-date` is not given.
- **Type hints everywhere:** the user studies modern, type-first Python. Every function has typed parameters and a return type (`-> None` when it returns nothing), and variables are typed when they are created (e.g. `count: int = 0`, `groups: dict[str, int] = {}`).
- **Pyright must be clean:** `uv run pyright` (strict mode, set in `pyproject.toml`) must report `0 errors` before every commit, alongside `uv run pytest`. When Pyright reports a mismatch, fix the call (the value passed in), not the hint. Change a hint only if the user agrees the hint itself is wrong.
- **Secrets:** API keys go in `.env` only. `.env` is in `.gitignore`. `.env.example` holds fake values and is committed. This repo is **public**: run `git status` before every commit and never commit a key.
- **After every step: commit, then push.** One step = one commit with a clear message (e.g. `step 3: read subscribers from CSV`). Never batch several steps into one commit.
- Work in small steps. Finish one, show the user, and wait for them to say "next".

## 4. How the user learns (very important)

The user is learning Python. They know everything up to and including lesson 14.7 (JSON and REST APIs):
https://agentfactory.panaversity.org/building-ai-workers/structuring-programs/json-and-rest-apis/

This includes all of chapter 13, plus 14.1 (Modules and packages: a module is one file with one job; any top-level name can be imported; project files vs outside packages vs the standard library; reading an import graph, edges first then foundations; a file nothing imports is an entry point or dead code; dependencies in `pyproject.toml`, locked in `uv.lock`, installed with `uv sync`; before adding a package, check its exact name on pypi.org, that it is the real one, and that it is needed at all) and 14.2 (Types you write down: `@dataclass` record types, `frozen=True` records that cannot change, `str | None`, `Literal` types for a fixed set of values, type guards that check text and return a `bool`, `cast()` trusts without checking; check outside text once where it enters the program; the type checker only runs when you run it) and 14.3 (Classes and objects: reading a class by the data each object holds and the job of each method; a class is a blueprint, an object (instance) is one thing built from it with its own data; fields; the constructor fills in the fields when an object is built; methods are functions that work on that object's data; `self` is the object the method was called on; a leading `_` marks a field for the class's own methods only; composition, a class holding another object as a field; inheritance with `class X(Base)`, used only when "is a kind of" is really true) and 14.4 (Data models and schemas: a schema is a written description of what valid data looks like, and it checks every field of a record; a data model is the typed, trusted record that comes out of the check; in Pydantic one class, `class X(BaseModel)`, is both; `Field(ge=0)` adds a rule to a field; `X.model_validate({...})` returns the checked record or refuses it with a `ValidationError`; check every record once at the edge, where data enters the program, and use only what the schema hands back; `try` / `except ValidationError` was seen there only as a first look, 14.6 teaches it) and 14.5 (What a schema holds, and what it lets through: five kinds of rule, namely a pattern with `Field(pattern=r"^INV-\d+$")`, a real `date`, one of a fixed set, a whole number zero or more, and may be empty with `date | None`; for a pattern you cannot read, ask the agent for three values it accepts and three it refuses; a refused record comes back with a list of problems, one per broken rule, each naming the field and the rule; a schema sees one record at a time, so a rule that compares a record with other data is code written after the schema; it checks shape, not meaning, so a wrong value of the right shape passes and only your own count, total and tests catch it; by default Pydantic turns the text `"482500"` into the number `482500`, even with spaces around it, and refuses a blank; a schema can be written out as JSON Schema, the same rules as plain text that other programs read) and 14.6 (Errors as design: `raise ValueError("...")` stops the function on that line, and the program too if nothing catches it; `try` / `except ValueError as err` skips the rest of the `try` block, runs the `except` block, then the program goes on; catching an error does not fix it, it is where the code decides what to do about it; every program ends with a number, 0 when it finished and any other number when it failed; refuse bad data loudly at the edge, before anything is calculated from it; in a batch, collect every problem in a list with `.append()` and report them all, instead of stopping at the first; a message names the row, the field, what is wrong and what to fix, for the person who owns the data; never turn an error into a default value; a bare `except:` with `pass` hides bugs, so ask which error it is for and what the code does about it; stopping the whole run or setting the bad rows aside is a choice that depends on what a bad row would cost) and 14.7 (JSON and REST APIs: an API is a way for one program to ask another for something, and a REST API works over the web; a client sends a request and gets one response back; the parts of an exchange are the method (`GET` reads, `POST` creates), the endpoint, the query string after a `?`, headers, the status code and the body; `httpx.get(url, params=..., headers=...)`, `.status_code` and `.json()`; `localhost` is your own computer and the port is the numbered door the API listens at; an API key goes in an environment variable, read with `os.environ["NAME"]`, never in code, a test or a commit, and a key that was ever committed counts as leaked; JSON holds dictionaries, lists, text, numbers, `true`, `false` and `null`, has no dates, and uses the API's own field names; an API returns records a page at a time, so read every page; a 401 or a 503 is not an error in the program, the response still arrives with an error message in its body, so check the status code before reading the body; 200 read the body, 400 fix the request, 401 check the key, 404 check the endpoint, 429 and 503 wait and try again, only a few times; tests against a fake API pass even when the real API names a field differently, so validate the body with a schema before using it). Chapter 13 includes 13.8 (Text from a file), 13.9 (Dates: `date`, `date.fromisoformat()`, `timedelta`), 13.10 (reading a traceback: the error is on the last line, the failing line is just above it, trace the bad value back to where it was made) and 13.11 (Test-Driven Generation: pick the cases and expected answers first, watch the tests fail for the right reason, commit the failing tests first and check the agent never edited them; green tests only prove the chosen cases, so pick edge cases like month ends, year ends and leap days) and 13.12 (Judgment: how closely to check code depends on what a mistake would cost and how often the code runs; spot the lines that carry a business rule; red-team your tests with bad inputs such as `int("")` raising `ValueError`; turn a vague goal into rules written as sentences plus typed signatures; no new Python features) and 13.13 (How today's tools realize it). Not yet covered: 14.8 onwards (async and await, reading SDK-shaped code); these still need "Learn it now, or skip?". 13.11 shows tests with pytest, and this project uses pytest too (the user chose it on 2026-12-05; it replaced the old `checks.py`).

- Before writing code, list in short form **what the user already knows** that the project will use.
- When a step needs something **new** (not covered up to that lesson), stop before writing it and give:
  - **Name:** one line
  - **What it is:** one line
  - Then ask: "Learn it now, or skip?"
- If the user says **learn**, teach it first: a short explanation plus a tiny example. Only then continue the project.
- **Guess-first rule:** before running any code, the user guesses what it will do. **Stay quiet while they guess**: no hints, no corrections. After they guess, run it and show the output.
  - **Guiding questions:** before each run, ask 1–3 short, neutral questions that point at what matters most to predict, for example: "What gets printed, and in what order?", "Does it finish, or stop with an error? If it stops, where?", "What exact numbers or text appear?"
  - The questions name *what* to predict, never *what the answer is*. "What happens at line 1?" is fine. "Will the import fail?" is a hint and is not allowed.
- **Rule first:** before any tests or code, the user states the rule in plain words, e.g. "Rule: a subscriber is any non-empty line after the header." The agent writes it as a comment above that rule's tests in `test_mailroom.py`. If the rule is unclear, ask; never guess the logic.
- **Behaviors first:** the user gives the expected answers. The agent writes them as pytest tests in `test_mailroom.py`, which imports the functions it tests from the modules in `src/mailroom/` (e.g. `from mailroom.checks import find_problems`): **one test per behaviour**, each a `def test_<behaviour>() -> None:` named for that behaviour and holding one plain `assert`. It runs them (`uv run pytest`) and shows them failing, and only then writes the code that makes them pass. Every test must pass before the next step starts.
  - **The user decides the test cases and their answers.** Never change an expected answer to make a test pass. If an answer looks wrong, stop and tell the user.
  - **Never change a test to make it pass.** The test is the spec. If a test fails, fix the code. If the user thinks the expected answer itself is wrong, only the user changes it.
- **Book tools first:** write code the way the lessons do (for example `Path(...).read_text()` and `.split()`, not `open()` or `csv`). Use something the lessons haven't taught only after the user has answered "Learn it now, or skip?" for it.
- **Full error first:** when something breaks, show the user the full error exactly as printed (the whole traceback) before changing anything.
- **Explain only when asked.** Do not explain every line. If the user asks about a specific line, explain just that line.
- Keep replies short and direct. Honest corrections, no flattery.

### PRIMM-AI+ loop (build the habit)

Every new piece of code in a step goes through these five stages, in order. The rules above are the parts of this loop; this section ties them together. Label each stage in replies (e.g. **Predict**, **Run**) so the user learns the habit.

1. **Predict:** follow the guess-first rule. Ask the guiding questions, then stay quiet until the user has guessed.
2. **Run:** run the code and show the real output, unchanged.
3. **Investigate:** ask the user one short question: "Where did your guess match the output, and where did it differ?" Do not explain unless they ask (explain-only-when-asked still applies). A wrong guess is useful: it shows which part of their understanding needs fixing.
4. **Modify:** ask the user to pick **one** small change, predict its effect, then run it again (back to Predict). Modify runs are practice inside the current step: undo them afterwards unless the user wants to keep the change. They are not separate commits.
5. **Make:** the user says what their own version should do. Follow rule first and behaviors first: the user states the rule and gives the expected answers, the agent writes failing pytest tests in `test_mailroom.py`, then writes the code, then runs `uv run pytest` to verify. Nothing is accepted on faith, and code is untrusted until a test passes.

The user may say **skip modify** to go straight from Investigate to Make for a step. Never skip Predict.

### Learning log (`notes/learned.md`)

`notes/learned.md` records what the user has learned in this project beyond the course baseline, what they skipped, and what comes next. Every session loads it through `CLAUDE.md`. Read it before teaching, and never re-teach a **confirmed** concept unless the user asks. Update it, without being asked, at these moments:

- The user says **learn** and the concept is taught: add it to **Learned** as "used, not confirmed".
- The user says **skip**: add it to **Skipped**.
- A guess or check about a concept is correct, or a wrong guess is corrected at Investigate: mark it **confirmed** and name the `prediction.md` entry.
- End of a step: add any new concepts the step used and refresh **Next to learn**. Put the log update in the same commit as the step.
- The user says **log this**: add what they name.

Only the evidence above marks a concept as confirmed. Using it in code does not.
