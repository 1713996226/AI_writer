#!/usr/bin/env python3
"""
External orchestrator for AI-writer-helper long-serial workflows.

Examples:
  python tools/orchestrator.py --project ..\\my-novel --agent volume-planner --task "Plan volume 1" --dry-run
  python tools/orchestrator.py --project ..\\my-novel --agent volume-planner --order .agent\\task\\volume-order.md --response-out reviews\\volume-1-response.md
  python tools/orchestrator.py --project ..\\my-novel --agent updater --order .agent\\task\\setting-update-order.md --apply
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import textwrap
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_BASE_URL = "https://api.deepseek.com/anthropic"
DEFAULT_MODEL = "deepseek-chat"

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
    "\ufffd",
)

AGENT_INPUTS = {
    "novel-agent": [
        ".agent/status.md",
        "story.md",
        "settings/world-setting.md",
        "settings/genre-setting.md",
        "settings/writing-style.md",
    ],
    "volume-planner": [
        ".agent/status.md",
        "story.md",
        "settings/world-setting.md",
        "settings/genre-setting.md",
        "settings/writing-style.md",
        ".claude/knowledge/anti-ai.md",
        ".claude/knowledge/writer-style.md",
        ".claude/memory/volume-memory.md",
    ],
    "chapter-planner": [
        ".agent/status.md",
        "story.md",
        "settings/world-setting.md",
        "settings/genre-setting.md",
        "settings/writing-style.md",
        ".claude/memory/chapter-memory.md",
    ],
    "prompt-crafter": [
        ".agent/status.md",
        "settings/writing-style.md",
        ".claude/knowledge/anti-ai.md",
        ".claude/knowledge/writer-style.md",
        ".claude/memory/prompt-memory.md",
    ],
    "writer": [
        ".agent/status.md",
        ".claude/knowledge/chapter-quality-checklist.md",
    ],
    "reader": [
        ".agent/status.md",
        "story.md",
        "settings/genre-setting.md",
        ".claude/knowledge/chapter-quality-checklist.md",
    ],
    "updater": [
        ".agent/status.md",
        "story.md",
        "settings/world-setting.md",
        "settings/genre-setting.md",
        "settings/writing-style.md",
        "settings/timeline.md",
        ".claude/knowledge/anti-ai.md",
        ".claude/knowledge/writer-style.md",
        ".claude/memory/volume-memory.md",
        ".claude/memory/chapter-memory.md",
        ".claude/memory/prompt-memory.md",
        ".claude/memory/writing-memory.md",
    ],
}

AGENT_QUALITY_RULES = {
    "volume-planner": """
Volume-planner quality bar:
- Do not output a generic chapter function table only.
- Every chapter row must contain: concrete event, protagonist pressure, information delta, foreshadowing/hook, and continuity note.
- Use named entities already present in the context when available: Chen A, Xiao Bai, Void Realm, operator, workplace transfer, contract, awakened NPC, government investigation.
- If a supporting character is unnamed, assign a temporary stable ID such as `rich-friend` or `enemy-guild-lead` and mark it as pending name.
- Separate reality-line and game-line causality. A chapter is weak if the reality event can be removed without changing the game event.
- Track the emotional rhythm: pressure, relief, comedy beat, reveal, fight, aftermath.
- Add a "risk and fix" section listing the top 5 risks that could make this volume feel generic, plus concrete fixes.
- Add a "next-agent handoff" section for chapter-planner: required files, unresolved choices, and must-not-break constraints.
""",
    "chapter-planner": """
Chapter-planner quality bar:
- Every scene must include goal, obstacle, turn, cost, and hook.
- Preserve current character state and do not invent power-ups without setup.
- Explicitly mark foreshadowing operations: plant, advance, misdirect, payoff, defer.
""",
    "prompt-crafter": """
Prompt-crafter quality bar:
- Produce a usable writing prompt, not advice.
- Include hard bans, required beats, viewpoint, style pressure, and continuity constraints.
""",
    "writer": """
Writer quality bar:
- Write prose, not outline.
- Avoid summary voice, abstract emotion labels, and generic web-novel filler.
- Use concrete actions, dialogue, objects, spatial movement, and sensory details.
""",
    "reader": """
Reader quality bar:
- Review with evidence. Quote short snippets and explain concrete failure modes.
- Prioritize continuity, pacing, payoff, expectation, and AI-like prose.
""",
    "updater": """
Updater quality bar:
- Treat files as source of truth.
- Write concise state changes, timeline events, foreshadowing updates, and memory entries.
- Do not rewrite prose unless explicitly ordered.
""",
}


@dataclass
class FileBlock:
    path: str
    content: str


def configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def mojibake_score(text: str) -> int:
    return sum(text.count(marker) for marker in MOJIBAKE_MARKERS)


def assert_clean_context(blocks: list[FileBlock], allow_mojibake: bool) -> None:
    if allow_mojibake:
        return

    dirty = []
    for block in blocks:
        score = mojibake_score(block.content)
        if score >= 5:
            dirty.append((block.path, score))

    if dirty:
        lines = ["Likely mojibake detected in context files. Refusing to call the API."]
        lines.extend(f"  - {path}: score={score}" for path, score in dirty)
        lines.append("Fix encoding/content first, or pass --allow-mojibake to override.")
        raise RuntimeError("\n".join(lines))


def safe_join(project: Path, relative_path: str) -> Path:
    candidate = (project / relative_path).resolve()
    root = project.resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"Refusing to access path outside project: {relative_path}")
    return candidate


def existing_files(project: Path, relative_paths: Iterable[str]) -> list[FileBlock]:
    files: list[FileBlock] = []
    for rel in relative_paths:
        path = safe_join(project, rel)
        if path.exists() and path.is_file():
            files.append(FileBlock(rel.replace("\\", "/"), read_text(path)))
    return files


def find_agent_file(project: Path, skill_home: Path, agent: str) -> Path:
    candidates = [
        project / ".claude" / "agents" / f"{agent}.md",
        skill_home / "agents" / f"{agent}.md",
    ]
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError(f"Agent definition not found: {agent}")


def collect_context(args: argparse.Namespace, skill_home: Path) -> tuple[str, list[FileBlock]]:
    project = args.project.resolve()
    agent_file = find_agent_file(project, skill_home, args.agent)
    blocks = [FileBlock(str(agent_file), read_text(agent_file))]

    rels = list(AGENT_INPUTS.get(args.agent, []))
    rels.extend(args.context or [])

    if args.order:
        order_path = safe_join(project, args.order)
        if not order_path.exists():
            raise FileNotFoundError(f"Order file not found: {args.order}")
        blocks.append(FileBlock(args.order.replace("\\", "/"), read_text(order_path)))

    blocks.extend(existing_files(project, rels))
    return read_text(agent_file), blocks


def build_prompt(args: argparse.Namespace, blocks: list[FileBlock]) -> str:
    task = args.task or "Execute the task described in the order file."
    mode = "APPLY_JSON" if args.apply else "RESPONSE_ONLY"

    instructions = f"""
You are the external orchestrator for a long-form novel production system.
Run the requested agent role using the supplied project files.

Agent: {args.agent}
Mode: {mode}
Project root: {args.project.resolve()}

Task:
{task}

Rules:
- Stay within the project workflow and the target agent responsibility.
- Preserve long-serial continuity: character state, timeline, foreshadowing, pacing, and anti-AI prose constraints.
- Do not invent file contents you have not been asked to produce.
- Do not mention unavailable tools.
- Do not include API parameters such as thinking or reasoning_effort.
{AGENT_QUALITY_RULES.get(args.agent, "").strip()}
"""

    if args.apply:
        instructions += """

Return JSON only, with this exact top-level shape:
{
  "summary": "short human-readable summary",
  "writes": [
    {"path": "relative/path.md", "mode": "overwrite", "content": "full file content"},
    {"path": "relative/path.md", "mode": "append", "content": "text to append"}
  ]
}

Allowed write modes: overwrite, append.
Every path must be relative to the project root.
"""
    else:
        instructions += """

Return a normal Markdown response. If you propose file changes, include exact target paths.
"""

    file_sections = []
    for block in blocks:
        file_sections.append(
            f"\n--- FILE: {block.path} ---\n{block.content}\n--- END FILE ---"
        )
    return textwrap.dedent(instructions).strip() + "\n\n" + "\n".join(file_sections)


def request_messages(prompt: str, args: argparse.Namespace) -> str:
    api_key = (
        args.api_key
        or os.environ.get("NOVEL_ORCH_API_KEY")
        or os.environ.get("ANTHROPIC_API_KEY")
        or os.environ.get("DEEPSEEK_API_KEY")
    )
    if not api_key:
        raise RuntimeError(
            "Missing API key. Set NOVEL_ORCH_API_KEY, ANTHROPIC_API_KEY, or DEEPSEEK_API_KEY."
        )

    base_url = (
        args.base_url
        or os.environ.get("NOVEL_ORCH_BASE_URL")
        or os.environ.get("ANTHROPIC_BASE_URL")
        or DEFAULT_BASE_URL
    ).rstrip("/")
    endpoint = base_url if base_url.endswith("/messages") else f"{base_url}/v1/messages"
    model = args.model or os.environ.get("NOVEL_ORCH_MODEL") or os.environ.get("ANTHROPIC_MODEL") or DEFAULT_MODEL

    payload = {
        "model": model,
        "max_tokens": args.max_tokens,
        "temperature": args.temperature,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API error {exc.code}: {body}") from exc

    content = data.get("content", [])
    parts = []
    for item in content:
        if isinstance(item, dict) and item.get("type") == "text":
            parts.append(item.get("text", ""))
    if not parts:
        return json.dumps(data, ensure_ascii=False, indent=2)
    return "\n".join(parts)


def strip_json_fence(text: str) -> str:
    text = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, flags=re.DOTALL)
    return fence.group(1).strip() if fence else text


def apply_writes(project: Path, response_text: str) -> None:
    data = json.loads(strip_json_fence(response_text))
    writes = data.get("writes")
    if not isinstance(writes, list):
        raise ValueError("JSON response must include a writes list")

    print(data.get("summary", "Applying orchestrator writes."))
    for item in writes:
        rel = item["path"]
        mode = item.get("mode", "overwrite")
        content = item.get("content", "")
        target = safe_join(project, rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        if mode == "overwrite":
            target.write_text(content, encoding="utf-8")
        elif mode == "append":
            with target.open("a", encoding="utf-8") as handle:
                handle.write(content)
        else:
            raise ValueError(f"Unsupported write mode for {rel}: {mode}")
        print(f"{mode}: {rel}")


def write_response(project: Path, rel_path: str, text: str) -> None:
    target = safe_join(project, rel_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    print(f"Wrote response: {rel_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run AI-writer-helper agents through an external API orchestrator.")
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="Novel project root.")
    parser.add_argument("--skill-home", type=Path, default=Path(__file__).resolve().parent.parent, help="Skill repository root.")
    parser.add_argument("--agent", required=True, choices=sorted(AGENT_INPUTS.keys()), help="Agent role to run.")
    parser.add_argument("--task", help="Task text. Optional when --order is provided.")
    parser.add_argument("--order", help="Relative path to an order file under the project.")
    parser.add_argument("--context", action="append", help="Extra project-relative context file. Can be repeated.")
    parser.add_argument("--response-out", help="Write raw model response to this project-relative file.")
    parser.add_argument("--apply", action="store_true", help="Ask for JSON writes and apply them to project files.")
    parser.add_argument("--dry-run", action="store_true", help="Print prompt summary without calling the API.")
    parser.add_argument("--base-url", help="Anthropic-compatible base URL. Defaults to NOVEL_ORCH_BASE_URL or DeepSeek Anthropic endpoint.")
    parser.add_argument("--api-key", help="API key. Prefer environment variables instead of this flag.")
    parser.add_argument("--model", help=f"Model name. Defaults to NOVEL_ORCH_MODEL or {DEFAULT_MODEL}.")
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--allow-mojibake", action="store_true", help="Allow API calls even if context looks mojibaked.")
    return parser.parse_args()


def main() -> int:
    configure_stdio()
    args = parse_args()
    args.project = args.project.resolve()
    skill_home = args.skill_home.resolve()

    _, blocks = collect_context(args, skill_home)
    assert_clean_context(blocks, args.allow_mojibake)
    prompt = build_prompt(args, blocks)

    print(f"Project: {args.project}")
    print(f"Skill: {skill_home}")
    print(f"Agent: {args.agent}")
    print("Context files:")
    for block in blocks:
        print(f"  - {block.path}")

    if args.dry_run:
        print("\nDry run only. No API call, no file writes.")
        print(f"Prompt characters: {len(prompt)}")
        return 0

    response_text = request_messages(prompt, args)
    if args.response_out:
        write_response(args.project, args.response_out, response_text)
    else:
        print(response_text)

    if args.apply:
        apply_writes(args.project, response_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
