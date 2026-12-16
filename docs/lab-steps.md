# Mailroom Lab: what every step must meet

My class follows the Mailroom Lab (27 steps, 0 to 26). This file is the only copy you can see.
My own commit "step" numbers differ: my steps 1–23 cover lab steps 0–12. Judge by lab step.

## Rules for every step
- G1 Level: "How I learn" in AGENTS.md shows at least the step's level. Levels per step: 0 = where I was (no fixed number); 1 = 13.8; 2 = 13.9; 3 = 13.10; 4, 5, 6 = 13.11; 7 = 13.12; 8 = 14.1; 9 = 14.2; 10 = 14.3; 11 = 14.4; 12 = 14.5; 13 = 14.6; 14, 15, 16 = 14.7; 17 = 14.8; 18 = 14.9; 19 = 15.1; 20 = 15.4; 21 = 15.8; 22 = 15.6; 23 = 15.9; 24 = 15.10; 25, 26 = no change.
- G2 Prediction, strict: a prediction is never changed afterwards.
  - Before the step's first run, my "You decide first" answer is added to the END of notes/prediction.md (the lab calls it predictions.md), and committed on its own, before any test or code commit of the step.
  - The file is append-only. Nothing already in it is ever edited, reworded, moved or deleted, by me or by any agent.
  - The actual result is added as a new entry at the end, and never written into the old entry.
  - Check: from the commit that added docs/lab-steps.md onward, git log -p -- notes/prediction.md shows only added lines (no line starting with "-"), and each prediction's commit comes before the step's test and code commits. Entries from before that commit: report, don't fail.
- G3 Tests first: the failing tests were committed before the code (git log), and no expected answer changed after the code was written (git log -p test_mailroom.py).
- G4 uv run pytest: everything passes.
- G5 uv run pyright: 0 errors.
- G6 print and sys.exit appear only in src/mailroom/commands.py.
- G7 date.today() appears only in commands.py.
- G8 Data from a file or an API becomes an object only through its model.
- G9 No real email addresses: only @example.com, @example.org, @example.net and @resend.dev, in code, data and docs.
- G10 No secrets: .env is not tracked, and no API key is in any tracked file.
- G11 Saved: git status is clean, and main is not ahead of origin.
- G12 Only learned tools: every import and Python feature is in the lessons up to the G1 level, or was answered "learn" in notes/learned.md.
- G13 In scope: no command, flag, file or rule beyond what the step asks. List anything extra: it is a time cost, not a fail.
- G14 AGENTS.md has the step's "Adds" rule, when the step has one.
- G15 From step 19: the change came in through a pull request, not straight to main.
- G16 From step 15: sending works only against localhost, and refuses any recipient not at @example.com or @resend.dev before any request is made.
- G17 PRIMM-AI+: the step went through Predict, Make (my own prompt, covering everything the step says the prompt must say), Run, Investigate, one Modify, and a Check in a fresh session. Evidence: notes/prediction.md and the step's commits. If a Modify or Check cannot be seen, report "Not shown", not Fail.
If a later step changed an earlier result on purpose (for example, step 12 rejects rows that step 11 accepted), judge the earlier step by its tests and its rule still existing.

## Adapted to my project (judge these by my version)
- Data: Safe Plumbing and Heating Ltd; groups new-boiler-enquiry, landlord, annual-service.
- Step 1: the lab's subscribers command prints the total and one line per group. Mine prints the total, and a separate groups command prints the groups.
- Step 2: the lab's command is next-send. Mine is next_send.
- Step 7: length counts graphemes (my decision; the lab's sample used len()).
- Step 12: the lab allows @example.com. I also allow @example.org and @example.net.
- Step 15 and G16: the lab allows recipients at @example.com or @resend.dev. I also allow @example.org and @example.net, as in step 12. send-one greets a subscriber by first name, and anyone else as Dear Customer.
- Files: notes/prediction.md (lab: predictions.md); tests in test_mailroom.py at the root (lab: tests/).

## Steps (lesson. Must have. Done when. Adds)
0. 15.2 Git through the agent. A uv project, Python 3.12+. AGENTS.md with the project's rules and a "How I learn" section. A CLAUDE.md that only imports AGENTS.md. A public GitHub repo. notes/prediction.md exists from the start. Done when: a fresh session lists the rules and names AGENTS.md without opening it, and gh repo view shows the repo is public.
1. 13.8 Text from a file. Count the subscribers in data/subscribers.csv. Done when: 24 in total, and 8 in each group; a 6-row copy counts 6. Adds: behaviors first. I give the expected answers, you write them as tests, show them failing, then write the code.
2. 13.9 Dates. --since-days and next send, both with an optional --run-date. The next send is the first Monday of the next month. Done when: with run date 2026-11-20, 7 joined in the last 30 days (2026-10-21 counts); next send is 2026-12-07 from 2026-11-20, 2027-01-04 from 2026-12-07, and 2027-01-04 from 2026-12-31; today's date is read only on the command line. Adds: never read today's date inside the logic; pass the run date in.
3. 13.10 Reading an error. A hand-typed date 2026-02-30 is shown as the full error, then the data is restored from git. Done when: I named the error type and the function before Claude explained; the data is back as git had it; the checks pass. Adds: when something breaks, show me the full error before changing anything.
4. 13.11 Tests first. pytest replaces checks.py: one test per behavior, named for that behavior. AGENTS.md says the checks are now tests. Done when: every old assert is a test with the same answer, and checks.py is gone.
5. 13.11. check_subject: the subject is 50 characters or fewer. Six cases: a fine subject; exactly 50 (fine); 51 (too long); empty; only spaces (empty); no Subject line (missing). Done when: the tests failed first and passed after, with no answer changed; a check that always returns [] fails most of them. Adds: I decide the test cases and their answers; never change an expected answer to make a test pass.
6. 13.11. The other rules in docs/email-rules.md: a preview of 90 or fewer; a greeting with {{first_name}}; exactly one main link written [text](https://...), where an http:// link still counts as a link; a sign-off, then the two-line footer (a line starting "You're getting this because", and a line containing "Unsubscribe: {{unsubscribe_url}}"). My cases: two per rule, including one issue with two problems. Plus mailroom check <issue>: every problem on its own line and exit 1, or OK and exit 0. Done when: issue-01.md is OK, and each broken copy gets exactly its own problem.
7. 13.12 Judgment. Decide what a "character" is for subject and preview length. Done when: the decision is in AGENTS.md and in a test that uses an emoji. Adds: the length decision.
8. 14.1 Modules. A package under src/mailroom, one module per job. uv run mailroom works. Code was moved only: only the imports changed in the tests, and the unused main.py was deleted. Done when: the output is the same before and after the move. Adds: one module per job; only the commands module prints.
9. 14.2 Types. Break it first: a test calls the 30-day function with the run date as the text "2026-11-20". See what happens. Then type hints on every function, and pyright. Fix the call, not the hint, so the run date parameter is typed date. Done when: pyright names the text-for-a-date mistake, and pyright and pytest are both clean. Report, but do not fail: any function without full hints, any Any, any ignore comment. Adds: every function has type hints, and pyright must be clean.
10. 14.3 Classes. Subscriber, and Issue (subject, preview, body, links, personalize(first_name)), used everywhere. Done when: issue-01 has one link; personalize("Ayesha") fills {{first_name}} and leaves {{unsubscribe_url}} as it is; no row["..."] outside the reading code. Adds: pass Subscriber and Issue objects around, never raw rows or raw text.
11. 14.4 Data models. Subscriber is a Pydantic model: an email, one of the three groups, a real date, consent not empty. mailroom import <file> prints accepted or rejected for each row, with the reason. Done when: before step 12's rules, 4 were accepted (Maria, Sara, Tom, Ines) and 4 rejected (Omar, Lena, Kofi, Hana), each with its real reason. Adds: data from outside goes through the model before any code uses it.
12. 14.5 Schema rules. The email must be ours. A joined_on after the run date is rejected, by our own rule after the model. Claude told me why the date rule cannot live inside the model. Done when: import data/new-signups.csv --run-date 2026-11-20 accepts only Maria and Ines. Adds: the model checks the shape; our own rules check the meaning.
13. 14.6 Errors as design. Reading returns the good subscribers plus every problem, with its row and field. Commands print all the problems and exit 1. No file, or wrong columns: one plain sentence, no traceback, exit 2. Done when: new-signups.csv gives 2 good subscribers and 6 problems with exit 1; a missing file gives exit 2 with no traceback; no except hides an error. Adds: report every problem with its row; no traceback for a user's mistake.
14. 14.7 JSON. send <issue> --dry-run --run-date <date> writes outbox/plan.json: one entry per subscriber (to, subject, and the text with every placeholder filled: first name, a fake company address, a fake unsubscribe link), plus the run date. The check runs first. outbox/ is in .gitignore. Done when: 24 entries, the first to Ayesha with "Hi Ayesha"; no {{...}} left; a failing issue writes no plan. Adds: JSON read from a file is outside data, so it goes through a model too.
15. 14.7 REST. send-one <issue> --to delivered@resend.dev sends to the practice server with httpx (start it with npx emulate@0.12.3 start --service resend; it runs at http://localhost:4000): POST /emails from onboarding@resend.dev, with a Bearer key. RESEND_API_URL and RESEND_API_KEY come from the environment, defaulting to http://localhost:4000 and re_practice. It prints the status and the id, then GETs the email back and prints its status. Two guards: refuse an address that is not localhost, and refuse any recipient not at @example.com or @resend.dev, before any request. Tests do not need the server. Done when: the server lists the email; a gmail recipient and https://api.resend.com are both refused before any request. Adds: the key and the address come from the environment; sending works only against localhost.
16. 14.7. Each failure is handled on purpose: a 422 shows the server's message and is never retried; a 404 says the id is unknown; no connection says the practice server is not running and how to start it. Done when: each failure gets its own plain message, and nothing is retried. Adds: handle each status on purpose; never retry a 4xx.
17. 14.8 Async. send <issue> --run-date <date> --latency 0.3 sends one by one and prints the time taken. --at-once 5 does the same with asyncio, at most 5 at a time, with results in the plan's order. Done when: about 7 s one by one and about 1.5 s five at a time; one email per subscriber; tests prove the order is kept and that never more than 5 run at once. Adds: send with a limit on how many at once.
18. 14.9 SDK. The same send with the resend package, pointed at the practice server. In its source, find where it builds the request, where an error becomes an exception, its timeout, and that it does not retry. Then our own retry: only after no connection, a timeout, a 429 or a 5xx; at most 3 tries, with growing waits; never a 4xx. Each email gets an idempotency key made from the issue and the recipient. Done when: the same key twice sends one email, and the same key with another subject gets a 409. Adds: retry only what can succeed later; every send has an idempotency key; which client we keep, and why.
19. 15.1 and 15.3 Pull requests. On a branch: the send writes outbox/sent.json (id, recipient, status), and mailroom report prints how many each group got and any failures. The pull request says what changed, why, and how it was tested, and is merged after I read Files changed. Done when: the report says 8 per group and no failures, and the change came in through the merge. Adds: every change goes on a branch and arrives as a pull request.
20. 15.4 and 15.5 Evidence. A pull request template with What changed, Why, Evidence (the real output of pytest, pyright and mailroom check) and Risk. A new rule, tests first: the preview must not repeat the subject. Done when: a fresh session re-runs the evidence and gets the same results. Adds: a pull request shows its evidence.
21. 15.8 Checks that block. A GitHub Actions workflow on every pull request: uv sync, pytest, pyright, and mailroom check on every issue. main is protected: it needs a pull request and the passing check. Done when: a pull request with a 56-character subject is blocked. Adds: the checks must pass before a merge.
22. 15.6 and 15.7 Reviewer. I run /install-github-app myself first. REVIEW.md, taken from AGENTS.md, with the rules no test can catch first. Claude reviews every pull request against it. Done when: a review cites a rule from REVIEW.md. Adds: reviewers read REVIEW.md.
23. 15.9 Approval by risk. .github/CODEOWNERS: the sending code needs a classmate's approval, and main requires a code owner's review. Done when: a change to the sending code waits for the classmate, and a change to an issue does not.
24. 15.10 After the merge. Tag v1.0 and create a GitHub release. A bad merge is undone by a revert pull request. Then, tests first, the test that would have caught it; release v1.0.1. Done when: v1.0 and v1.0.1 exist, and a test stops that bad change. Adds: undo a bad merge with a revert pull request, then add the test that would have caught it. Warning for my project: the lab's bad change is an issue with an http:// link, but my check already reports http:// links (since my step 6), so it will be blocked. Ask me for another bad change the checks let through, and keep the lesson.
25. Email Studio. mailroom guard reads a Claude Code hook's tool call as JSON on standard input. For send-email and send-batch-emails, it checks every to, cc and bcc address: if one is refused, it prints the reason to standard error and exits 2; otherwise it exits 0. Every command that reads subscribers gets --subscribers. Release v1.1. Done when: a gmail address exits 2 with a reason, delivered@resend.dev exits 0, and another tool exits 0.
26. Email Studio. In my studio project: uv tool install git+https://github.com/<me>/mailroom@v1.1. A PostToolUse hook on Write and Edit runs mailroom check on emails under campaigns/, printing problems to standard error and exiting 2. send-guard calls mailroom guard. The studio's CLAUDE.md says practice sends go only to @example.com and @resend.dev, and that Mailroom's guard decides. Done when: a 56-character subject is caught the moment the file is saved, even when I insisted on it, and Claude stopped and asked me instead of going around the hook.

## When the lab is finished
- A fresh clone runs uv run mailroom --help.
- pytest and pyright pass on main.
- The GitHub checks are green, and a bad issue fails them.
- At least 3 merged pull requests, each with evidence.
- Releases v1.0, v1.0.1 and v1.1.
- A prediction for every step, never changed afterwards.
- Step 26 passes in the studio.

## Hand in
- Steps 0–18: my repository's address after each class. My commits and predictions show the work.
- Steps 19–25: the address of each pull request.
- Step 26: a screenshot of Mailroom's message in my studio, and the studio's commit.
