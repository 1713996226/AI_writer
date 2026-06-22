#!/usr/bin/env python3
"""Search setting Markdown files by file names, aliases, and heading blocks.

This tool intentionally does not search normal body text. It is a lightweight
index lookup helper for long-form writing settings: find the right file or
heading block first, then let the AI read only the relevant source text.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable


HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
ALIAS_RE = re.compile(r"^\s*(?:别名|aliases?)\s*[:：]\s*(.+?)\s*$", re.IGNORECASE)


@dataclass
class Frontmatter:
    aliases: list[str] = field(default_factory=list)
    links: list[str] = field(default_factory=list)
    see_also: list[str] = field(default_factory=list)


@dataclass
class HeadingBlock:
    level: int
    title: str
    line: int
    end_line: int = 0
    direct_lines: list[str] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)
    parent: int | None = None
    children: list[int] = field(default_factory=list)

    @property
    def marker(self) -> str:
        return "#" * self.level

    @property
    def display_title(self) -> str:
        return f"{self.marker} {self.title}"


@dataclass
class MarkdownFile:
    path: Path
    rel_path: str
    frontmatter: Frontmatter
    file_direct_lines: list[str]
    headings: list[HeadingBlock]

    @property
    def file_title(self) -> str:
        return self.path.stem


@dataclass
class Match:
    kind: str
    file: MarkdownFile
    reason: str
    priority: int
    heading_index: int | None = None


def configure_utf8() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def split_list_value(value: str) -> list[str]:
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    parts = re.split(r"[,，]", value)
    return [p.strip().strip("'\"") for p in parts if p.strip().strip("'\"")]


def parse_frontmatter(lines: list[str]) -> tuple[Frontmatter, int]:
    if lines:
        lines[0] = lines[0].lstrip("\ufeff")
    if not lines or lines[0].strip() != "---":
        return Frontmatter(), 0

    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return Frontmatter(), 0

    data = Frontmatter()
    current_key: str | None = None
    for raw in lines[1:end]:
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        if line.lstrip().startswith("-") and current_key:
            item = line.split("-", 1)[1].strip().strip("'\"")
            if item and current_key in {"aliases", "links", "see_also"}:
                getattr(data, current_key).append(item)
            continue

        if ":" not in line:
            current_key = None
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        current_key = key if key in {"aliases", "links", "see_also"} else None
        if key in {"aliases", "links", "see_also"} and value:
            getattr(data, key).extend(split_list_value(value))

    return data, end + 1


def parse_block_alias(line: str) -> list[str]:
    match = ALIAS_RE.match(line)
    if not match:
        return []
    return split_list_value(match.group(1))


def parse_markdown(path: Path, root: Path) -> MarkdownFile:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    frontmatter, content_start = parse_frontmatter(lines)

    heading_positions: list[tuple[int, int, str]] = []
    for idx in range(content_start, len(lines)):
        match = HEADING_RE.match(lines[idx])
        if match:
            heading_positions.append((idx, len(match.group(1)), match.group(2).strip()))

    first_heading = heading_positions[0][0] if heading_positions else len(lines)
    file_direct_lines = lines[content_start:first_heading]

    headings: list[HeadingBlock] = []
    stack: list[int] = []
    for pos, level, title in heading_positions:
        while stack and headings[stack[-1]].level >= level:
            stack.pop()
        parent = stack[-1] if stack else None
        block = HeadingBlock(level=level, title=title, line=pos + 1, parent=parent)
        if pos + 1 < len(lines):
            block.aliases = parse_block_alias(lines[pos + 1])
        headings.append(block)
        block_index = len(headings) - 1
        if parent is not None:
            headings[parent].children.append(block_index)
        stack.append(block_index)

    for i, block in enumerate(headings):
        start = heading_positions[i][0] + 1
        end = heading_positions[i + 1][0] if i + 1 < len(heading_positions) else len(lines)
        block.end_line = end
        block.direct_lines = lines[start:end]

    rel_path = path.relative_to(root).as_posix()
    return MarkdownFile(path, rel_path, frontmatter, file_direct_lines, headings)


def iter_markdown_files(root: Path) -> Iterable[Path]:
    ignored_parts = {".git", "__pycache__"}
    for path in root.rglob("*.md"):
        if any(part in ignored_parts for part in path.parts):
            continue
        yield path


def normalize_query(query: str) -> list[str]:
    tokens = [t.strip().lower() for t in re.split(r"\s+", query) if t.strip()]
    return tokens or [query.strip().lower()]


def term_match(terms: list[str], candidates: list[str]) -> tuple[bool, str, int]:
    normalized = [(c, c.lower()) for c in candidates if c]
    for term in terms:
        for original, candidate in normalized:
            if term == candidate:
                return True, original, 0
    for term in terms:
        for original, candidate in normalized:
            if term in candidate or candidate in term:
                return True, original, 1
    return False, "", 99


def heading_path(file: MarkdownFile, heading_index: int) -> list[HeadingBlock]:
    path: list[HeadingBlock] = []
    current: int | None = heading_index
    while current is not None:
        block = file.headings[current]
        path.append(block)
        current = block.parent
    return list(reversed(path))


def direct_text(lines: list[str]) -> str:
    text = "\n".join(lines).strip()
    return text if text else "（无直接从属内容）"


def search(files: list[MarkdownFile], query: str) -> list[Match]:
    terms = normalize_query(query)
    matches: list[Match] = []
    seen: set[tuple[str, str, int | None]] = set()

    for file in files:
        ok, hit, partial = term_match(terms, [file.file_title])
        if ok:
            key = ("file", file.rel_path, None)
            if key not in seen:
                seen.add(key)
                matches.append(Match("file", file, f'文件名命中 "{hit}"', 10 + partial))

        ok, hit, partial = term_match(terms, file.frontmatter.aliases)
        if ok:
            key = ("file", file.rel_path, None)
            if key not in seen:
                seen.add(key)
                matches.append(Match("file", file, f'文件别名命中 "{hit}"', 20 + partial))

        for idx, block in enumerate(file.headings):
            ok, hit, partial = term_match(terms, [block.title])
            if ok:
                key = ("block", file.rel_path, idx)
                if key not in seen:
                    seen.add(key)
                    matches.append(Match("block", file, f'标题命中 "{hit}"', 30 + partial, idx))

            ok, hit, partial = term_match(terms, block.aliases)
            if ok:
                key = ("block", file.rel_path, idx)
                if key not in seen:
                    seen.add(key)
                    matches.append(Match("block", file, f'标题别名命中 "{hit}"', 40 + partial, idx))

    return sorted(matches, key=lambda m: (m.priority, m.file.rel_path, m.heading_index or -1))


def print_links(file: MarkdownFile) -> None:
    if file.frontmatter.links:
        print("- links:")
        for link in file.frontmatter.links:
            print(f"  - {link}")
    if file.frontmatter.see_also:
        print("- see_also:")
        for link in file.frontmatter.see_also:
            print(f"  - {link}")


def print_file_match(match: Match) -> None:
    file = match.file
    print(f"## FILE MATCH: {file.rel_path}")
    print(f"- reason: {match.reason}")
    print("- action: 建议 AI 读取整个文件")
    if file.frontmatter.links or file.frontmatter.see_also:
        print_links(file)
    print("\n### 文件直接从属内容")
    print(direct_text(file.file_direct_lines))
    print()


def print_block_match(match: Match) -> None:
    file = match.file
    assert match.heading_index is not None
    block = file.headings[match.heading_index]
    path = heading_path(file, match.heading_index)

    print(f"## BLOCK MATCH: {file.rel_path}:{block.line}")
    print(f"- reason: {match.reason}")
    print("- heading_path: " + " > ".join(p.title for p in path))
    if file.frontmatter.links or file.frontmatter.see_also:
        print_links(file)

    print("\n### 文件直接从属内容")
    print(direct_text(file.file_direct_lines))

    for ancestor in path:
        print(f"\n{ancestor.display_title}")
        print(direct_text(ancestor.direct_lines))

    print("\n### 直接下一级子块")
    if not block.children:
        print("（无）")
    else:
        for child_index in block.children:
            child = file.headings[child_index]
            print(f"- {child.display_title} (line {child.line})")
    print()


def normalize_link(value: str) -> str:
    return value.replace("\\", "/").lstrip("./")


def print_backlinks(files: list[MarkdownFile], target: Path, root: Path) -> None:
    target_abs = target.resolve()
    try:
        target_rel = target_abs.relative_to(root.resolve()).as_posix()
    except ValueError:
        target_rel = normalize_link(str(target))
    target_name = target_abs.name

    print(f"# Backlinks for {target_rel}")
    found = False
    for file in files:
        links = [("links", v) for v in file.frontmatter.links]
        links += [("see_also", v) for v in file.frontmatter.see_also]
        for key, raw in links:
            link = normalize_link(raw)
            if link == target_rel or Path(link).name == target_name:
                print(f"- {file.rel_path} ({key}: {raw})")
                found = True
    if not found:
        print("（无反向链接）")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search setting Markdown files by file names, aliases, and heading blocks."
    )
    parser.add_argument("--root", default=".", help="Project root to scan. Default: current directory.")
    parser.add_argument("--query", help="Search query. Matches only file names, aliases, and headings.")
    parser.add_argument("--limit", type=int, default=50, help="Maximum matches to print. Default: 50.")
    parser.add_argument("--all", action="store_true", help="Print all matches.")
    parser.add_argument("--file", help="Target file for --backlinks.")
    parser.add_argument("--backlinks", action="store_true", help="List files linking to --file.")
    return parser


def main() -> int:
    configure_utf8()
    parser = build_parser()
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        parser.error(f"root does not exist: {root}")

    files = [parse_markdown(path, root) for path in sorted(iter_markdown_files(root))]

    if args.backlinks:
        if not args.file:
            parser.error("--backlinks requires --file")
        target = Path(args.file)
        if not target.is_absolute():
            target = root / target
        print_backlinks(files, target, root)
        return 0

    if not args.query:
        parser.error("--query is required unless --backlinks is used")

    matches = search(files, args.query)
    if not matches:
        print("未找到文件名、文件别名、标题或标题别名命中。")
        return 1

    selected = matches if args.all else matches[: max(args.limit, 0)]
    print(f"# Setting Search: {args.query}")
    print(f"matches: {len(matches)}")
    if not args.all and len(matches) > len(selected):
        print(f"showing: {len(selected)}（使用 --all 输出全部，或 --limit N 调整数量）")
    print()

    for match in selected:
        if match.kind == "file":
            print_file_match(match)
        else:
            print_block_match(match)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
