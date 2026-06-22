#!/usr/bin/env python3
"""Lint setting Markdown file structure without reading semantic content."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
NAME_FIELD_RE = re.compile(r"(?:\*\*)?(?:名称|姓名|name)(?:\*\*)?\s*[:：]\s*(.+)", re.IGNORECASE)
CHINESE_RE = re.compile(r"[\u4e00-\u9fff]")


@dataclass
class Issue:
    severity: str
    path: str
    message: str
    suggestion: str


def configure_utf8() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def split_list_value(value: str) -> list[str]:
    inner = value[1:-1].strip() if value.startswith("[") and value.endswith("]") else value
    return [v.strip().strip("'\"") for v in re.split(r"[,，]", inner) if v.strip()]


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, object], int, bool]:
    if lines:
        lines[0] = lines[0].lstrip("\ufeff")
    if not lines or lines[0].strip() != "---":
        return {}, 0, False

    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, 0, False

    data: dict[str, object] = {}
    current_key: str | None = None
    for raw in lines[1:end]:
        line = raw.rstrip("\n")
        if not line.strip():
            continue
        if line.lstrip().startswith("-") and current_key:
            value = line.split("-", 1)[1].strip()
            data.setdefault(current_key, [])
            if isinstance(data[current_key], list):
                data[current_key].append(value)
            continue
        if ":" not in line and "：" not in line:
            current_key = None
            continue
        if ":" in line:
            key, value = line.split(":", 1)
        else:
            key, value = line.split("：", 1)
        key = key.strip()
        value = value.strip()
        current_key = key
        if value.startswith("[") and value.endswith("]"):
            data[key] = split_list_value(value)
        elif value:
            data[key] = value
        else:
            data[key] = []
    return data, end + 1, True


def headings(lines: list[str], start: int) -> list[str]:
    return [match.group(2).strip() for line in lines[start:] if (match := HEADING_RE.match(line))]


def normalize_heading(value: str) -> str:
    return re.sub(r"\s+", "", value).lower()


def contains_heading(all_headings: list[str], expected: str | tuple[str, ...]) -> bool:
    candidates = expected if isinstance(expected, tuple) else (expected,)
    normalized = [normalize_heading(h) for h in all_headings]
    for candidate in candidates:
        needle = normalize_heading(candidate)
        if any(h == needle or needle in h for h in normalized):
            return True
    return False


def extract_character_name(lines: list[str]) -> str | None:
    for line in lines:
        match = NAME_FIELD_RE.search(line)
        if not match:
            continue
        value = match.group(1).strip().strip("*`-_ ")
        value = re.split(r"\s{2,}|[|#]", value)[0].strip()
        if value and value not in {"_____", "待补充"}:
            return value
    return None


def add_issue(issues: list[Issue], severity: str, path: Path, root: Path, message: str, suggestion: str) -> None:
    issues.append(Issue(severity, path.relative_to(root).as_posix(), message, suggestion))


def check_frontmatter(
    issues: list[Issue],
    path: Path,
    root: Path,
    frontmatter: dict[str, object],
    has_frontmatter: bool,
    required: list[str],
) -> None:
    if not has_frontmatter:
        add_issue(issues, "error", path, root, "缺少 frontmatter", "补充 aliases/status/links/see_also 等字段。")
        return
    for key in required:
        if key not in frontmatter:
            add_issue(issues, "error", path, root, f"frontmatter 缺少 `{key}`", f"在 frontmatter 中补充 `{key}`。")


def check_aliases(issues: list[Issue], path: Path, root: Path, frontmatter: dict[str, object], has_frontmatter: bool) -> None:
    if has_frontmatter and "aliases" in frontmatter:
        aliases = frontmatter.get("aliases")
        if isinstance(aliases, list) and not aliases:
            add_issue(issues, "warning", path, root, "`aliases` 为空", "至少加入旧 id、拼音名、中文名或常用称呼。")


def warn_non_chinese_filename(issues: list[Issue], path: Path, root: Path, target_dir: str) -> None:
    if CHINESE_RE.search(path.stem):
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    name = extract_character_name(text.splitlines())
    target_prefix = "settings/character-setting"
    if target_dir:
        target_prefix = f"{target_prefix}/{target_dir}"
    suggestion = (
        f"重命名为 `{target_prefix}/{name}.md`，并把旧文件名 `{path.stem}` 放入 aliases。"
        if name
        else "从正文无法确定中文名；请让用户确认中文角色名。"
    )
    add_issue(issues, "warning", path, root, "角色文件名不是中文角色名", suggestion)


def check_required_headings(
    issues: list[Issue],
    path: Path,
    root: Path,
    all_headings: list[str],
    required: list[tuple[str, str | tuple[str, ...]]],
) -> None:
    for label, accepted in required:
        if not contains_heading(all_headings, accepted):
            add_issue(issues, "error", path, root, f"缺少 `{label}` 标题", f"补充 `## {label}`，未知事实写“待补充”。")


def check_regular_character(path: Path, root: Path) -> list[Issue]:
    issues: list[Issue] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    frontmatter, start, has_frontmatter = parse_frontmatter(lines)
    all_headings = headings(lines, start)

    check_frontmatter(issues, path, root, frontmatter, has_frontmatter, ["aliases", "status", "links", "see_also"])
    warn_non_chinese_filename(issues, path, root, "")
    check_required_headings(
        issues,
        path,
        root,
        all_headings,
        [
            ("基础信息", ("基础信息", "基本信息")),
            ("认知 6 层模型", ("认知 6 层模型", "认知6层模型")),
            ("关系", "关系"),
            ("能力/技能边界", ("能力/技能边界", "能力边界", "技能边界")),
            ("状态历史", ("状态历史", "剧情履历", "状态变化")),
            ("情绪弧线", ("情绪弧线", "情绪弧", "情绪变化")),
            ("来源记录", "来源记录"),
        ],
    )
    check_aliases(issues, path, root, frontmatter, has_frontmatter)
    return issues


def check_background_character(path: Path, root: Path) -> list[Issue]:
    issues: list[Issue] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    frontmatter, start, has_frontmatter = parse_frontmatter(lines)
    all_headings = headings(lines, start)

    check_frontmatter(issues, path, root, frontmatter, has_frontmatter, ["aliases", "status", "role_tier", "links", "see_also"])
    if has_frontmatter and frontmatter.get("role_tier") != "background":
        add_issue(issues, "warning", path, root, "`role_tier` 不是 `background`", "背景板角色文件应标记 `role_tier: background`。")
    warn_non_chinese_filename(issues, path, root, "background")
    check_required_headings(
        issues,
        path,
        root,
        all_headings,
        [
            ("基础信息", ("基础信息", "基本信息")),
            ("叙事功能", ("叙事功能", "功能")),
            ("关系", "关系"),
            ("已知事实", "已知事实"),
            ("出场/提及记录", ("出场/提及记录", "提及记录", "出场记录")),
            ("来源记录", "来源记录"),
        ],
    )
    check_aliases(issues, path, root, frontmatter, has_frontmatter)
    return issues


def check_crowd_character_file(path: Path, root: Path) -> list[Issue]:
    issues: list[Issue] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    frontmatter, start, has_frontmatter = parse_frontmatter(lines)
    all_headings = headings(lines, start)

    check_frontmatter(issues, path, root, frontmatter, has_frontmatter, ["aliases", "status", "role_tier", "links", "see_also"])
    if has_frontmatter and frontmatter.get("role_tier") != "crowd":
        add_issue(issues, "warning", path, root, "`role_tier` 不是 `crowd`", "群众角色文件应标记 `role_tier: crowd`。")
    if not contains_heading(all_headings, "群众角色"):
        add_issue(issues, "error", path, root, "缺少 `# 群众角色` 标题", "群众角色集中写入 `# 群众角色` 下。")
    block_count = sum(1 for h in all_headings if h != "群众角色")
    if block_count == 0:
        add_issue(issues, "warning", path, root, "没有群众角色标题块", "每个群众角色使用 `## 角色名` 标题块，未知事实写“待补充”。")
    return issues


def check_character(path: Path, root: Path) -> list[Issue]:
    rel = path.relative_to(root).as_posix()
    if rel.startswith("settings/character-setting/background/"):
        return check_background_character(path, root)
    if rel.startswith("settings/character-setting/crowd/"):
        return check_crowd_character_file(path, root)
    return check_regular_character(path, root)


def check_world(path: Path, root: Path) -> list[Issue]:
    issues: list[Issue] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    frontmatter, start, has_frontmatter = parse_frontmatter(lines)
    all_headings = headings(lines, start)

    if path.name == "world-setting.md":
        if not any("索引" in h for h in all_headings):
            add_issue(issues, "warning", path, root, "`world-setting.md` 未明确标注为总索引", "将该文件改为世界观总索引和文件地图。")
        return issues

    if path.parent.name == "world-setting":
        add_issue(issues, "warning", path, root, "世界观文件位于 world-setting 根目录", "移动到 `settings/world-setting/{english-category}/{中文主题}.md`。")

    if not CHINESE_RE.search(path.stem):
        add_issue(issues, "warning", path, root, "世界观文件名不是中文主题", "改为中文主题文件名，目录保持英文。")

    check_frontmatter(issues, path, root, frontmatter, has_frontmatter, ["aliases", "status", "source", "links", "see_also"])

    if not all_headings:
        add_issue(issues, "error", path, root, "缺少 `# 主题名`", "补充一级标题 `# {中文主题}`。")
    if not (contains_heading(all_headings, "已确认设定") or contains_heading(all_headings, "待验证设定")):
        add_issue(issues, "error", path, root, "缺少确认/待验证设定区", "补充 `## 已确认设定` 或 `## 待验证设定`。")
    if not contains_heading(all_headings, "来源记录"):
        add_issue(issues, "error", path, root, "缺少 `## 来源记录`", "补充来源记录，未知来源写“待补充”。")
    return issues


def iter_files(root: Path, scope: str) -> list[Path]:
    files: list[Path] = []
    if scope in {"all", "character"}:
        base = root / "settings" / "character-setting"
        if base.exists():
            files.extend(p for p in base.rglob("*.md") if p.is_file())
    if scope in {"all", "world"}:
        index = root / "settings" / "world-setting.md"
        if index.exists():
            files.append(index)
        base = root / "settings" / "world-setting"
        if base.exists():
            files.extend(p for p in base.rglob("*.md") if p.is_file())
    return sorted(set(files))


def print_markdown(issues: list[Issue]) -> None:
    if not issues:
        print("# Setting Lint Report\n\n未发现结构问题。")
        return
    print("# Setting Lint Report\n")
    current = None
    for issue in issues:
        if issue.path != current:
            current = issue.path
            print(f"\n## {current}")
        print(f"- **{issue.severity}**: {issue.message}")
        print(f"  - 建议: {issue.suggestion}")


def print_text(issues: list[Issue]) -> None:
    if not issues:
        print("Setting lint: no structural issues found.")
        return
    for issue in issues:
        print(f"[{issue.severity}] {issue.path}: {issue.message}")
        print(f"  suggestion: {issue.suggestion}")


def main() -> int:
    configure_utf8()
    parser = argparse.ArgumentParser(description="Lint setting Markdown file structure.")
    parser.add_argument("--root", default=".", help="Project root. Default: current directory.")
    parser.add_argument("--scope", choices=["all", "character", "world"], default="all")
    parser.add_argument("--format", choices=["text", "markdown"], default="text")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    issues: list[Issue] = []
    for path in iter_files(root, args.scope):
        rel = path.relative_to(root).as_posix()
        if rel.startswith("settings/character-setting/"):
            issues.extend(check_character(path, root))
        elif rel == "settings/world-setting.md" or rel.startswith("settings/world-setting/"):
            issues.extend(check_world(path, root))

    if args.format == "markdown":
        print_markdown(issues)
    else:
        print_text(issues)
    return 1 if any(i.severity == "error" for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
