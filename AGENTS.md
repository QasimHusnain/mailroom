# AGENTS.md — rules for any AI agent working in this repo

Read this whole file before doing anything. These rules apply to every change.

## 1. Context

- The business is **Safe Plumbing and Heating Ltd**, a UK heating company in Bradford / West Yorkshire.
- Services are **heating only**: boiler installation, boiler servicing and repair, central heating system installation, radiators, and only the plumbing a heating system needs (pipework to boilers, radiators, cylinders).
- **Out of scope:** kitchen, bathroom or toilet plumbing, taps, drains, and leaks that are not part of a heating system. Newsletter content and sample data must never mention these.
- Never put a real person's name in code, data or content. Use the company name only.

## 2. What we are building

`mailroom` is a Python command-line tool for one newsletter: the Safe Plumbing and Heating Ltd customer newsletter. It:

1. Reads the subscriber list.
2. Checks a newsletter issue before sending.
3. Sends the issue to each subscriber through a **practice mail server only**: Resend's test recipients (`delivered@resend.dev`, `bounced@resend.dev`, `complained@resend.dev`) or a local catcher such as Mailpit. Ask the user which one before building the sender.
4. Has a `--dry-run` mode that prints what would be sent and sends nothing.

## 3. Hard rules (never break these)

- **Never use a real person's email address.** Fake subscribers use `@example.com`, `@example.org` or `@example.net`. Real sends go only to `@resend.dev` test addresses.
- **Use uv for everything:** `uv init`, `uv add`, `uv run`, `uv python`. Never use pip, venv or poetry directly.
- **Python 3.13**, pinned with uv (`.python-version`).
- **Secrets:** API keys go in `.env` only. `.env` is in `.gitignore`. `.env.example` holds fake values and is committed. This repo is **public**: run `git status` before every commit and never commit a key.
- **After every step: commit, then push.** One step = one commit with a clear message (e.g. `step 3: read subscribers from CSV`). Never batch several steps into one commit.
- Work in small steps. Finish one, show the user, and wait for them to say "next".

## 5. How the user learns (very important)

The user is learning Python. They know everything up to and including this lesson:
https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/lists-and-dictionaries/

- Before writing code, list in short form **what the user already knows** that the project will use.
- When a step needs something **new** (not covered up to that lesson), stop before writing it and give:
  - **Name:** one line
  - **What it is:** one line
  - Then ask: "Learn it now, or skip?"
- If the user says **learn**, teach it first: a short explanation plus a tiny example. Only then continue the project.
- **Guess-first rule:** before running any code, the user guesses what it will do. **Stay quiet while they guess**: no hints, no corrections. After they guess, run it and show the output.
- **Explain only when asked.** Do not explain every line. If the user asks about a specific line, explain just that line.
- Keep replies short and direct. Honest corrections, no flattery.
