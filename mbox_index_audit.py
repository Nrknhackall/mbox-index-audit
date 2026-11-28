"""Inspect mbox message boundaries without changing the mailbox."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SEPARATOR = re.compile(r"^From [^\r\n]+(?:\r?\n|$)")


def audit(text: str) -> list[str]:
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if SEPARATOR.match(line)]
    issues: list[str] = []
    if not starts:
        return ["file: no mbox From_ separator found"]
    if any(line.strip() for line in lines[:starts[0]]):
        issues.append("line 1: content appears before first From_ separator")
    for index, start in enumerate(starts):
        end = starts[index + 1] if index + 1 < len(starts) else len(lines)
        message = lines[start + 1:end]
        boundary = next((offset for offset, line in enumerate(message) if not line.strip()), None)
        number = start + 1
        if boundary is None:
            issues.append(f"message {index + 1} (line {number}): missing header/body separator")
            continue
        headers = message[:boundary]
        if not headers:
            issues.append(f"message {index + 1} (line {number}): empty header block")
            continue
        if headers[0].startswith((" ", "\t")):
            issues.append(f"message {index + 1} (line {number + 1}): header continuation has no preceding field")
        for offset, line in enumerate(headers):
            if line.startswith((" ", "\t")):
                continue
            if ":" not in line:
                issues.append(f"message {index + 1} (line {number + offset + 1}): malformed header field")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit message boundaries in a local mbox file")
    parser.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        content = args.file.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    issues = audit(content)
    if issues:
        print("\n".join(issues))
        return 1
    print("mbox audit passed: message separators and header/body boundaries are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
