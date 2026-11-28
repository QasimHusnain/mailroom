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

**Actual result:**

**Was I right?**
