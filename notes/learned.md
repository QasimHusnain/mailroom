# What I have learned

Baseline: the Agent Factory course up to and including lesson 13.8 (Text from a file).
This file tracks what this project has added on top of that. The agent updates it at the moments listed in `AGENTS.md` (section 4, "Learning log").

Status:
- **confirmed**: you showed it, for example with a correct guess, or by fixing a wrong guess (see `prediction.md`).
- **used, not confirmed**: it is in the project code, but no guess or check has tested it yet.

## Learned

| Concept | One-line meaning | Step | Status |
| ------- | ---------------- | ---- | ------ |
| `assert` | Does nothing if true, stops with an error if false; a passing assert prints nothing | 2 | confirmed (prediction.md, Step 2) |
| Importing from your own file | `from mailroom import ...` needs `mailroom.py` to exist, or you get `ModuleNotFoundError` on that line | 2 | confirmed (prediction.md, Step 2) |
| `if __name__ == "__main__":` | Runs `main()` when the file is run directly, not when it is imported | 2 | confirmed (prediction.md, Step 2) |
| Return type `-> None` | The function returns nothing; it can still `print` | 2 fix | confirmed (prediction.md, Step 2 fix) |
| Type hints | Labels for the kind of data (`int`, `str`, `dict[str, int]`); they do not change what the code does | 2 fix | confirmed (prediction.md, Step 2 fix) |
| `csv.DictReader` | Reads a CSV file row by row, each row as a dict keyed by the header names | 2 | used, not confirmed |
| `sys.argv` | The list of words typed after `uv run mailroom.py` on the command line | 2 | used, not confirmed |
| `dict.get(key, default)` | Gets the value for a key, or `default` if the key is missing | 2 | used, not confirmed |
| `.items()` on a dict | Loops over a dict as (key, value) pairs | 2 | used, not confirmed |

## Skipped (come back later)

Nothing yet.

## Next to learn

Likely concepts for the coming steps. Confirm each one when its step starts.

| Concept | Why it will be needed | Step |
| ------- | --------------------- | ---- |
| `isinstance()` | Checking a value's data type in an `assert` (not in the book up to 13.8) | later |
| Raising errors (`raise`) | Recipient guard must stop with an error before sending | sender |
| Reading `.env` values | `ALLOWED_RECIPIENTS` and the API key live in `.env` | sender |
| Sending through a practice mail server | Resend test addresses or Mailpit (you choose before building) | sender |
| Command-line flags | `--dry-run` mode | dry run |
