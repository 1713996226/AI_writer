#!/usr/bin/env python3
"""Initialize a novel project from the AI-writer-helper framework.

Usage:
    python tools/init.py [project-path] [--genre <number>]

The initializer copies runtime agents, workflow skills, tools, templates,
knowledge, and memory placeholders into a concrete novel project. It is safe
to run against an existing project: framework runtime files are refreshed, but
novel content files are not deleted.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


for stream in (sys.stdin, sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


GENRES = [
    "xianxia",
    "xuanhuan",
    "urban",
    "urban-romance",
    "urban-daily",
    "urban-farming",
    "urban-brained",
    "western-fantasy",
    "ancient-politics",
    "historical",
    "anti-japanese-war",
    "scifi-apocalypse",
    "war-god",
    "suspense-crime",
    "suspense-paranormal",
    "anime-derivative",
    "derivative",
    "fanqie",
]


SKILL_HOME = Path(os.environ.get("NOVEL_SKILL_HOME", Path(__file__).parent.parent)).resolve()
SOURCE_AGENTS = SKILL_HOME / "agents"
SOURCE_SKILLS = SKILL_HOME / "skills"
SOURCE_KNOWLEDGE = SKILL_HOME / "knowledge"
SOURCE_TEMPLATES = SKILL_HOME / "templates"
SOURCE_MEMORY = SKILL_HOME / "memory"
SOURCE_TOOLS = SKILL_HOME / "tools"
SOURCE_ANTI_AI = SOURCE_MEMORY / "anti-ai"
SOURCE_WRITER_STYLE = SOURCE_MEMORY / "writer-style"
SOURCE_GENRE_EXAMPLE = SOURCE_KNOWLEDGE / "genre-example"
SOURCE_FORMAT_SPECS = SOURCE_KNOWLEDGE / "format-specs"


def main() -> int:
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__.strip())
        return 0

    project_path = Path.cwd()
    if len(sys.argv) >= 2 and not sys.argv[1].startswith("--"):
        project_path = Path(sys.argv[1]).resolve()

    genre = parse_genre()
    if genre is None:
        genre = select_genre()
    else:
        print(f"题材: {genre}")

    project_path.mkdir(parents=True, exist_ok=True)
    print(f"初始化小说项目: {project_path}")
    print(f"框架目录: {SKILL_HOME}")

    create_skeleton(project_path)
    deploy_agents(project_path)
    deploy_skills(project_path)
    deploy_tools(project_path)
    copy_skill_metadata(project_path)
    deploy_memory(project_path, genre)
    deploy_knowledge(project_path, genre)
    write_claude_md(project_path)
    write_memory_index(project_path)
    init_memory_files(project_path)
    init_character_tier_files(project_path)
    write_status(project_path)

    print("\n初始化完成")
    print(f"项目路径: {project_path}")
    print("进入项目目录后输入 @novel-agent 开始写作。")
    return 0


def parse_genre() -> str | None:
    if "--genre" not in sys.argv:
        return None
    idx = sys.argv.index("--genre")
    if idx + 1 >= len(sys.argv):
        print(f"无效题材编号，可选 1-{len(GENRES)}")
        raise SystemExit(1)
    try:
        return GENRES[int(sys.argv[idx + 1]) - 1]
    except (IndexError, ValueError):
        print(f"无效题材编号，可选 1-{len(GENRES)}")
        raise SystemExit(1)


def select_genre() -> str:
    print("\n可选题材:")
    for i, genre in enumerate(GENRES, 1):
        print(f"  {i:2d}. {genre}")

    while True:
        try:
            choice = input("\n选择题材编号: ").strip()
            idx = int(choice) - 1
            if 0 <= idx < len(GENRES):
                return GENRES[idx]
        except ValueError:
            pass
        print("无效选择，请重试")


def create_skeleton(project_path: Path) -> None:
    dirs = [
        "settings/character-setting",
        "settings/character-setting/background",
        "settings/character-setting/crowd",
        "settings/world-setting/factions",
        "settings/world-setting/geography",
        "settings/world-setting/power-system",
        "settings/world-setting/history",
        "settings/world-setting/culture",
        "settings/world-setting/laws-and-taboos",
        "settings/world-setting/items-and-resources",
        "settings/world-setting/mysteries",
        "settings/world-setting/pending",
        "volumes",
        "chapters",
        "chapters/nodes",
        "prompts/content",
        "prompts/polish",
        "contents",
        "drafts",
        "archives",
        "reviews/setup",
        "reviews/archive",
        "reviews/audit",
        "tools",
        "skills",
        ".agent/task",
        ".agent/revision-notes",
        ".claude/agents",
        ".claude/memory",
        ".claude/knowledge",
        "legacy",
    ]
    for directory in dirs:
        (project_path / directory).mkdir(parents=True, exist_ok=True)

    if SOURCE_TEMPLATES.exists():
        count = 0
        for item in SOURCE_TEMPLATES.rglob("*"):
            if not item.is_file() or item.name == ".gitkeep":
                continue
            rel_path = item.relative_to(SOURCE_TEMPLATES)
            if rel_path.parts and rel_path.parts[0] == "migration":
                continue
            target = project_path / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                shutil.copy2(item, target)
                count += 1
        print(f"  已复制 {count} 个项目模板文件")


def copy_markdown_tree(source: Path, target: Path, label: str) -> None:
    if not source.exists():
        print(f"  跳过：{label} 源目录不存在")
        return
    count = 0
    for item in source.rglob("*.md"):
        if item.is_file():
            rel_path = item.relative_to(source)
            dest = target / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
            count += 1
    print(f"  已部署 {count} 个 {label} 文件")


def deploy_agents(project_path: Path) -> None:
    copy_markdown_tree(SOURCE_AGENTS, project_path / ".claude" / "agents", "agent")


def deploy_skills(project_path: Path) -> None:
    copy_markdown_tree(SOURCE_SKILLS, project_path / "skills", "workflow skill")


def deploy_tools(project_path: Path) -> None:
    target = project_path / "tools"
    target.mkdir(parents=True, exist_ok=True)
    count = 0
    if SOURCE_TOOLS.exists():
        for item in SOURCE_TOOLS.iterdir():
            if item.is_file() and item.name != ".gitkeep" and item.suffix in {".py", ".txt"}:
                shutil.copy2(item, target / item.name)
                count += 1
    print(f"  已部署 {count} 个项目工具")


def copy_skill_metadata(project_path: Path) -> None:
    for name in ("SKILL.md", "skill.json"):
        source = SKILL_HOME / name
        if source.exists():
            shutil.copy2(source, project_path / name)


def deploy_memory(project_path: Path, genre: str) -> None:
    _ = genre


def deploy_knowledge(project_path: Path, genre: str) -> None:
    knowledge_dir = project_path / ".claude" / "knowledge"
    knowledge_dir.mkdir(parents=True, exist_ok=True)
    count = 0

    if SOURCE_FORMAT_SPECS.exists():
        for file in SOURCE_FORMAT_SPECS.glob("*.md"):
            shutil.copy2(file, knowledge_dir / file.name)
            count += 1

    genre_example_src = SOURCE_GENRE_EXAMPLE / f"{genre}.md"
    if genre_example_src.exists():
        shutil.copy2(genre_example_src, knowledge_dir / "genre-example.md")
        count += 1

    anti_ai_content: list[str] = ["# 反 AI 规则\n\n[community-defaults]\n"]
    common_rules = SOURCE_ANTI_AI / "common-rules.md"
    if common_rules.exists():
        anti_ai_content.append(common_rules.read_text(encoding="utf-8"))

    genre_rules = SOURCE_ANTI_AI / f"{genre}.md"
    if genre_rules.exists():
        anti_ai_content.append(f"\n[community-defaults] 题材: {genre}\n")
        anti_ai_content.append(genre_rules.read_text(encoding="utf-8"))

    if len(anti_ai_content) > 1:
        (knowledge_dir / "anti-ai.md").write_text("\n".join(anti_ai_content), encoding="utf-8")
        count += 1

    style_dir = SOURCE_WRITER_STYLE / genre
    if style_dir.exists():
        style_content = [file.read_text(encoding="utf-8") for file in style_dir.glob("*.md")]
        if style_content:
            (knowledge_dir / "writer-style.md").write_text(
                f"# 文风偏好\n\n[community-defaults] 题材: {genre}\n\n" + "\n".join(style_content),
                encoding="utf-8",
            )
            count += 1

    permanent_memory = knowledge_dir / "permanent-memory.md"
    if not permanent_memory.exists():
        permanent_memory.write_text(
            "# 永久记忆\n\n> 从 .claude/memory/ 晋升的高频条目。\n\n---\n\n## 条目列表\n",
            encoding="utf-8",
        )
        count += 1

    print(f"  已部署 {count} 个知识文件")


def write_claude_md(project_path: Path) -> None:
    claude_md = f"""# {project_path.name}

## AI 指引

本项目的写作流程由多个 agent 协作完成，定义在 `.claude/agents/` 下。

**开始写作：** 输入 `@novel-agent` 进入写作循环。

**项目结构：**
- `story.md` — 项目索引 + 主线拆纲
- `settings/` — 世界观、角色、写作风格、时间线
- `settings/character-setting/` — 常驻/核心角色
- `settings/character-setting/background/` — 背景板角色
- `settings/character-setting/crowd/群众角色.md` — 群众角色块管理
- `settings/world-setting.md` — 世界观总索引
- `settings/world-setting/` — 世界观分类设定文件
- `skills/` — workflow SOP 文件
- `tools/` — 本地校验与检索工具
- `.agent/` — 状态追踪 + agent 通信
- `.claude/agents/` — Claude Code agent 定义
- `.claude/knowledge/` — 反 AI 规则、文风偏好、题材参考材料
- `.claude/memory/` — 写作动态记忆
"""
    target = project_path / "CLAUDE.md"
    if not target.exists():
        target.write_text(claude_md, encoding="utf-8")


def write_status(project_path: Path) -> None:
    status_path = project_path / ".agent" / "status.md"
    if status_path.exists():
        return
    status = """# 项目状态
- **skill_version:** 4.0
- **phase:** setup
- **current_volume:**
- **current_chapter:**
- **last_archived:**
- **next_task:** 填写基础设定（世界观/角色/写作风格）
"""
    status_path.write_text(status, encoding="utf-8")


def write_memory_index(project_path: Path) -> None:
    memory_dir = project_path / ".claude" / "memory"
    memory_dir.mkdir(parents=True, exist_ok=True)
    target = memory_dir / "MEMORY.md"
    if not target.exists():
        target.write_text(
            "# 写作记忆库\n\n"
            "- [内容填充技巧白名单](content-fill-techniques.md) — 内容填充阶段专用规则；content-filler 读取后完整应用，不读取 polish-techniques.md\n",
            encoding="utf-8",
        )


MEMORY_FILES = {
    "volume-memory.md": "# 卷纲写作记忆\n\n---\n\n## 条目列表\n",
    "chapter-memory.md": "# 章纲写作记忆\n\n---\n\n## 条目列表\n",
    "prompt-memory.md": "# 提示词写作记忆\n\n---\n\n## 条目列表\n",
    "writing-memory.md": "# 正文写作记忆\n\n---\n\n## 条目列表\n",
    "content-fill-techniques.md": "# 内容填充技巧白名单\n\n> 内容填充阶段专用规则。content-filler 读取本文件后，应完整应用全部规则。\n>\n> 这里只收会影响叙事大方向的技巧：场面搭建、信息组织、动作链、情绪触发、任务道具化、调查流程、战斗逻辑、机制呈现。\n>\n> 不收句式润色、段落节奏、反 AI 腔、最终正文表达等正文润色规则。\n\n---\n\n## 生效边界\n\n- 内容填充稿仍是扩展事实稿/场面填充稿，不是最终正文。\n- 必须严格执行章纲画面顺序，不新增、不删除、不提前、不延后、不合并关键画面。\n- 如规则与章纲事实冲突，以章纲为准，并把问题写入事件修改建议。\n\n---\n\n## 条目列表\n",
}


def init_memory_files(project_path: Path) -> None:
    memory_dir = project_path / ".claude" / "memory"
    for filename, content in MEMORY_FILES.items():
        filepath = memory_dir / filename
        if not filepath.exists():
            filepath.write_text(content, encoding="utf-8")
    print("  已初始化写作记忆文件")


def init_character_tier_files(project_path: Path) -> None:
    background_dir = project_path / "settings" / "character-setting" / "background"
    crowd_dir = project_path / "settings" / "character-setting" / "crowd"
    background_dir.mkdir(parents=True, exist_ok=True)
    crowd_dir.mkdir(parents=True, exist_ok=True)
    (background_dir / ".gitkeep").touch(exist_ok=True)

    crowd_file = crowd_dir / "群众角色.md"
    if not crowd_file.exists():
        crowd_file.write_text(
            """---
aliases: [群众角色, 路人, 临时角色]
status: draft
role_tier: crowd
links: []
see_also: []
---

# 群众角色

## 待补充

别名：待补充
- 功能：待补充
- 出现/提及：待补充
- 状态：待确认
- 来源：待补充
""",
            encoding="utf-8",
        )


if __name__ == "__main__":
    raise SystemExit(main())
