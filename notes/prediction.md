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
