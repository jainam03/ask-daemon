import re
from typing import Iterator

# ANSI escape codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
UNDERLINE = "\033[4m"
CYAN = "\033[36m"
BLUE = "\033[34m"
YELLOW = "\033[33m"
GREEN = "\033[32m"
BRIGHT_CYAN = "\033[96m"


def _format_inline(text: str) -> str:
    # 1. Protect inline `code` spans before applying bold/italic rules
    code_spans: list[str] = []

    def _stash_code(match: re.Match) -> str:
        code_spans.append(f"{YELLOW}{match.group(1)}{RESET}")
        return f"\x00CODE{len(code_spans) - 1}\x00"

    text = re.sub(r"`([^`]+)`", _stash_code, text)

    # 2. Markdown links: [label](url)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f"{UNDERLINE}{BLUE}{m.group(1)}{RESET} {DIM}({m.group(2)}){RESET}",
        text,
    )

    # 3. Bold: **text** or __text__
    text = re.sub(r"\*\*(.+?)\*\*", rf"{BOLD}\1{RESET}", text)
    text = re.sub(r"__(.+?)__", rf"{BOLD}\1{RESET}", text)

    # 4. Italic: *text* (avoids matching math like 2 * 3 * 4)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", rf"{ITALIC}\1{RESET}", text)

    # 5. Restore protected inline code spans
    for i, span in enumerate(code_spans):
        text = text.replace(f"\x00CODE{i}\x00", span)

    return text


def format_stream(chunks: Iterator[str]) -> Iterator[str]:
    buffer = ""
    in_code_block = False

    def _format_line(line: str) -> str:
        nonlocal in_code_block
        stripped = line.strip()

        # Fenced code blocks (``` or ```python)
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            lang = stripped[3:].strip()
            if in_code_block:
                label = f" {lang} " if lang else ""
                return f"{DIM}┌──{label}{'─' * max(2, 36 - len(label))}{RESET}"
            return f"{DIM}└{'─' * 38}{RESET}"

        if in_code_block:
            return f"{DIM}│{RESET} {GREEN}{line}{RESET}"

        # Horizontal rules (--- or ***)
        if re.match(r"^([-*_])\1{2,}$", stripped):
            return f"{DIM}{'─' * 40}{RESET}"

        # Headers (#, ##, ###, ...)
        header_match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if header_match:
            level = len(header_match.group(1))
            content = _format_inline(header_match.group(2).strip())
            if level == 1:
                return f"{BOLD}{BRIGHT_CYAN}{UNDERLINE}{content}{RESET}"
            return f"{BOLD}{CYAN}{content}{RESET}"

        # Blockquotes (> ...)
        quote_match = re.match(r"^(\s*)>\s?(.*)$", line)
        if quote_match:
            indent, content = quote_match.groups()
            return f"{indent}{DIM}│ {ITALIC}{_format_inline(content)}{RESET}"

        # Unordered list items (* or - )
        bullet_match = re.match(r"^(\s*)[*-]\s+(.*)$", line)
        if bullet_match:
            indent, content = bullet_match.groups()
            return f"{indent}{CYAN}•{RESET} {_format_inline(content)}"

        # Ordered list items (1. )
        num_match = re.match(r"^(\s*)(\d+\.)\s+(.*)$", line)
        if num_match:
            indent, num, content = num_match.groups()
            return f"{indent}{CYAN}{num}{RESET} {_format_inline(content)}"

        return _format_inline(line)

    for chunk in chunks:
        buffer += chunk
        while "\n" in buffer:
            line, buffer = buffer.split("\n", 1)
            yield _format_line(line) + "\n"

    if buffer:
        yield _format_line(buffer)