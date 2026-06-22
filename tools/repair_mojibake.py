#!/usr/bin/env python3
"""Repair common UTF-8-as-GBK mojibake in Markdown/text files.

The common failure pattern on Windows is:
  original Chinese text -> UTF-8 bytes -> decoded as GBK/CP936 -> mojibake text

This script detects likely mojibake and reverses it with:
  mojibake_text.encode("gb18030").decode("utf-8")

It only rewrites files whose repaired text scores better than the original.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


TEXT_EXTENSIONS = {
    ".md",
    ".txt",
    ".json",
    ".yml",
    ".yaml",
    ".ps1",
    ".sh",
    ".py",
}

MOJIBAKE_MARKERS = (
    "鈥",
    "鈫",
    "銆",
    "锛",
    "鏄",
    "涓",
    "鍗",
    "绗",
    "瑙",
    "璁",
    "浣",
    "濂",
    "鐨",
    "�",
)

COMMON_CHINESE = (
    "的",
    "一",
    "是",
    "了",
    "和",
    "在",
    "写",
    "章",
    "卷",
    "角色",
    "世界",
    "设定",
    "故事",
    "情节",
    "主角",
)

SKIP_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
}


def configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def score(text: str) -> int:
    mojibake = sum(text.count(marker) for marker in MOJIBAKE_MARKERS)
    chinese = sum(text.count(marker) for marker in COMMON_CHINESE)
    replacement = text.count("\ufffd")
    return chinese * 4 - mojibake * 6 - replacement * 10


def should_consider(text: str) -> bool:
    return any(marker in text for marker in MOJIBAKE_MARKERS)


def repair_once(text: str) -> str | None:
    try:
        return text.encode("gb18030").decode("utf-8")
    except UnicodeError:
        return None


def iter_files(root: Path):
    if root.is_file():
        yield root
        return

    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
            yield path


def repair_file(path: Path, dry_run: bool) -> bool:
    try:
        original = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return False

    if not should_consider(original):
        return False

    repaired = repair_once(original)
    if repaired is None:
        return False

    if score(repaired) <= score(original):
        return False

    if not dry_run:
        path.write_text(repaired, encoding="utf-8")
    print(f"repair: {path}")
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Repair likely UTF-8-as-GBK mojibake text files.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def main() -> int:
    configure_stdio()
    args = parse_args()
    count = 0
    for root in args.paths:
        for path in iter_files(root.resolve()):
            if repair_file(path, args.dry_run):
                count += 1
    print(f"{'Would repair' if args.dry_run else 'Repaired'} {count} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

