"""Enforce Mailchimp's 150-character preview text limit."""

import html
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional, Tuple

# Mailchimp enforces a 150-character maximum for campaign preview text.
MAX_PREVIEW_TEXT_LENGTH = 150

_DISPLAY_NONE_RE = re.compile(r"display\s*:\s*none", re.IGNORECASE)


class PreviewTextLengthError(ValueError):
    """Raised when campaign preview text or an HTML preheader exceeds 150 characters."""


class _PreheaderParser(HTMLParser):
    """Extract the first hidden preheader div (display: none) and its line number."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._depth = 0
        self._parts: list[str] = []
        self.line: Optional[int] = None
        self.found = False

    def handle_starttag(self, tag: str, attrs) -> None:
        if self.found:
            return
        if self._depth > 0:
            self._depth += 1
            return
        if tag.lower() == "div":
            style = dict(attrs).get("style") or ""
            if _DISPLAY_NONE_RE.search(style):
                self._depth = 1
                self.line = self.getpos()[0]

    def handle_endtag(self, tag: str) -> None:
        if self.found or self._depth == 0:
            return
        self._depth -= 1
        if self._depth == 0:
            self.found = True

    def handle_data(self, data: str) -> None:
        if self._depth > 0:
            self._parts.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._depth > 0:
            self._parts.append(html.unescape(f"&{name};"))

    def handle_charref(self, name: str) -> None:
        if self._depth > 0:
            self._parts.append(html.unescape(f"&#{name};"))

    @property
    def text(self) -> str:
        return re.sub(r"\s+", " ", "".join(self._parts)).strip()


def extract_preheader(html_content: str) -> Optional[Tuple[int, str]]:
    """Return ``(line_number, text)`` for the first hidden preheader div, if any."""
    parser = _PreheaderParser()
    parser.feed(html_content)
    parser.close()
    if parser.line is None:
        return None
    return parser.line, parser.text


def check_preview_text_length(
    preview_text: str,
    *,
    source: str = "The preview text",
) -> None:
    """Raise PreviewTextLengthError if ``preview_text`` exceeds 150 characters."""
    length = len(preview_text)
    if length > MAX_PREVIEW_TEXT_LENGTH:
        raise PreviewTextLengthError(
            f"{source} is {length} characters, exceeding Mailchimp's "
            f"{MAX_PREVIEW_TEXT_LENGTH}-character preview text limit."
        )


def check_html_preheader_length(
    html_content: str,
    *,
    source: str = "The HTML preheader",
) -> None:
    """Raise PreviewTextLengthError if the HTML preheader exceeds 150 characters."""
    extracted = extract_preheader(html_content)
    if extracted is None:
        return
    line, text = extracted
    if len(text) > MAX_PREVIEW_TEXT_LENGTH:
        raise PreviewTextLengthError(
            f"{source} (line {line}) is {len(text)} characters, exceeding Mailchimp's "
            f"{MAX_PREVIEW_TEXT_LENGTH}-character preview text limit."
        )


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(
            "Usage: python -m newsletter_uploader.preview_text <file>",
            file=sys.stderr,
        )
        return 2
    path = Path(argv[1])
    extracted = extract_preheader(path.read_text(encoding="utf-8"))
    if extracted is None:
        return 0
    line, text = extracted
    if len(text) > MAX_PREVIEW_TEXT_LENGTH:
        print(f"{line}:{len(text)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
