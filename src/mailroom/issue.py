from pathlib import Path


class Issue:
    def __init__(self, text: str) -> None:
        self._text: str = text
        lines: list[str] = text.split("\n")

        self.subject: str | None = None
        if lines[0].startswith("Subject:"):
            self.subject = lines[0][8:].strip()

        self.preview: str | None = None
        if len(lines) > 1 and lines[1].startswith("Preview:"):
            self.preview = lines[1][8:].strip()

        self.body: str = ""
        position: int = 0
        for line in lines:
            if position >= 2:
                if position > 2:
                    self.body = self.body + "\n"
                self.body = self.body + line
            position = position + 1

        self.links: list[str] = []
        is_first: bool = True
        for piece in text.split("]("):
            if is_first:
                is_first = False
                continue
            url: str = piece.split(")")[0]
            self.links.append(url)

    def personalize(self, first_name: str) -> str:
        return self._text.replace("{{first_name}}", first_name)


def read_issue(path: str) -> Issue:
    return Issue(Path(path).read_text(encoding="utf-8-sig"))
