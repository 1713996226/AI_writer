#!/usr/bin/env python3
"""Count manuscript length deterministically for Chinese web-novel drafts.

The default "cn_chars" mode counts CJK characters as one character each,
ASCII words/digit groups as one unit each, and ignores whitespace,
punctuation, Markdown markup, and common YAML/frontmatter lines.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
ASCII_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[-_'][A-Za-z0-9]+)*")
PUNCT_OR_SPACE_RE = re.compile(r"[\s\W_]+", re.UNICODE)


def strip_markdown_noise(text: str) -> str:
    """Remove common non-manuscript markup without touching prose lines."""
    lines = text.splitlines()
    cleaned: list[str] = []
    in_frontmatter = False
    fence = False

    for index, line in enumerate(lines):
        stripped = line.strip()

        if index == 0 and stripped == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped == "---":
                in_frontmatter = False
            continue

        if stripped.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue

        if stripped.startswith("#"):
            continue
        if stripped in {"---", "***"}:
            continue

        cleaned.append(line)

    return "\n".join(cleaned)


def count_text(text: str) -> dict[str, int]:
    body = strip_markdown_noise(text)
    cjk_count = len(CJK_RE.findall(body))

    without_cjk = CJK_RE.sub(" ", body)
    ascii_words = ASCII_WORD_RE.findall(without_cjk)
    ascii_word_count = len(ascii_words)

    visible_no_punct = PUNCT_OR_SPACE_RE.sub("", body)

    return {
        "cn_chars": cjk_count + ascii_word_count,
        "cjk_chars": cjk_count,
        "ascii_words": ascii_word_count,
        "visible_no_punct": len(visible_no_punct),
        "lines": len(text.splitlines()),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Count Chinese manuscript length.")
    parser.add_argument("paths", nargs="+", help="Markdown/text files to count")
    parser.add_argument("--json", action="store_true", help="Print JSON output")
    parser.add_argument(
        "--min",
        type=int,
        default=None,
        help="Fail with exit code 2 if any file has cn_chars below this value",
    )
    args = parser.parse_args(argv)

    results = []
    failed = False

    for raw_path in args.paths:
        path = Path(raw_path)
        text = path.read_text(encoding="utf-8")
        counts = count_text(text)
        item = {"path": str(path), **counts}
        if args.min is not None:
            item["min"] = args.min
            item["pass"] = counts["cn_chars"] >= args.min
            failed = failed or not item["pass"]
        results.append(item)

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for item in results:
            status = ""
            if "pass" in item:
                status = " PASS" if item["pass"] else " FAIL"
                status += f" min={item['min']}"
            print(
                f"{item['path']}: cn_chars={item['cn_chars']} "
                f"cjk={item['cjk_chars']} ascii_words={item['ascii_words']} "
                f"visible_no_punct={item['visible_no_punct']} lines={item['lines']}{status}"
            )

    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
