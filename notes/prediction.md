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

**My prediction:** checks.py prints "All checks passed." `def main() -> None:` means mailroom.py returns None, so it prints nothing.

**Actual result:** checks.py printed `All checks passed.` mailroom.py printed the same four lines as before: `Total subscribers: 24` and 8 for each group.

**Was I right?** Checks: yes. mailroom.py: no. `-> None` only says main() gives no value back to whoever calls it. The `print()` calls inside it still show text on the screen. Type hints don't change what the code does.
