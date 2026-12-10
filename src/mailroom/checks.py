import grapheme  # pyright: ignore[reportMissingTypeStubs]


def check_issue(text: str) -> str:
    lines: list[str] = text.split("\n")
    first: str = lines[0]
    if not first.startswith("Subject:"):
        return "Not OK: subject missing"
    if first.strip() == "Subject:":
        return "Not OK: subject empty"
    small: str = text.lower()
    words: list[str] = ["toilet", "tap", "drain"]
    for word in words:
        if word in small:
            return "Not OK: out-of-scope word: " + word
    return "OK"


def check_subject(issue_text: str) -> list[str]:
    problems: list[str] = []
    lines: list[str] = issue_text.split("\n")
    first: str = lines[0]
    if not first.startswith("Subject:"):
        problems.append("missing")
        return problems
    subject: str = first[8:].strip()
    if subject == "":
        problems.append("empty")
    if grapheme.length(subject) > 50:  # pyright: ignore[reportUnknownMemberType]
        problems.append("too long")
    return problems


def find_problems(issue_text: str) -> list[str]:
    problems: list[str] = []
    for subject_problem in check_subject(issue_text):
        problems.append("subject " + subject_problem)
    lines: list[str] = issue_text.split("\n")

    second: str = ""
    if len(lines) > 1:
        second = lines[1]
    if not second.startswith("Preview:"):
        problems.append("preview missing")
    else:
        preview: str = second[8:].strip()
        if grapheme.length(preview) > 90:  # pyright: ignore[reportUnknownMemberType]
            problems.append("preview too long")

    greeting: str = ""
    greeting_index: int = 2
    while greeting_index < len(lines) and greeting == "":
        line_text: str = lines[greeting_index].strip()
        is_footer: bool = line_text.startswith("You're getting this because you are a Safe Plumbing and Heating Ltd customer") or "Unsubscribe: {{unsubscribe_url}}" in line_text
        if not is_footer:
            greeting = line_text
        greeting_index = greeting_index + 1
    if not "{{first_name}}" in greeting:
        problems.append("no first_name")

    http_links: int = len(issue_text.split("](http://")) - 1
    https_links: int = len(issue_text.split("](https://")) - 1
    if http_links + https_links != 1:
        problems.append("not exactly one link")
    if http_links > 0:
        problems.append("link not https")

    has_sign_off: bool = False
    last_index: int = -1
    position: int = 0
    for line in lines:
        if line.strip() == "Safe Plumbing and Heating Ltd":
            has_sign_off = True
        if line.strip() != "":
            last_index = position
        position = position + 1

    has_footer_line: bool = False
    has_unsubscribe: bool = False
    if last_index >= 1:
        has_footer_line = lines[last_index - 1].startswith("You're getting this because you are a Safe Plumbing and Heating Ltd customer")
        has_unsubscribe = "Unsubscribe: {{unsubscribe_url}}" in lines[last_index]

    if has_footer_line and has_unsubscribe:
        sign_off_index: int = last_index - 2
        while sign_off_index >= 0 and lines[sign_off_index].strip() == "":
            sign_off_index = sign_off_index - 1
        has_sign_off = sign_off_index >= 0 and lines[sign_off_index].strip() == "Safe Plumbing and Heating Ltd"
    if not has_sign_off:
        problems.append("no sign-off")
    if not has_footer_line or not has_unsubscribe:
        problems.append("footer missing")
    return problems
