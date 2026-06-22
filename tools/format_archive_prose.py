#!/usr/bin/env python3
"""Archive prose formatting helpers.

The main archive flow uses `md-to-docx`: it keeps the archived Markdown file
unchanged, normalizes a temporary Markdown copy, and asks Pandoc to generate a
DOCX file for reading, word-counting, and manual polishing.

`docx-to-md` is intentionally a manual helper. It creates a Markdown candidate
from a DOCX file, but it never replaces the official archived Markdown file.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}


def w_tag(name: str) -> str:
    return f"{{{W_NS}}}{name}"


def configure_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except AttributeError:
            pass


def require_pandoc() -> str:
    pandoc = shutil.which("pandoc")
    if not pandoc:
        raise RuntimeError("pandoc not found on PATH; cannot generate or import DOCX.")
    return pandoc


def normalize_quotes_line(line: str, start_open: bool) -> tuple[str, bool, int]:
    output: list[str] = []
    is_open = start_open
    replacements = 0

    for char in line:
        if char == '"':
            output.append("“" if is_open else "”")
            is_open = not is_open
            replacements += 1
        else:
            output.append(char)

    return "".join(output), is_open, replacements


def normalize_markdown(text: str) -> tuple[str, dict[str, object]]:
    lines = text.splitlines(keepends=True)
    output: list[str] = []
    in_fence = False
    total_replacements = 0
    odd_quote_lines: list[int] = []

    for line_number, line in enumerate(lines, start=1):
        newline = ""
        body = line
        if body.endswith("\r\n"):
            body, newline = body[:-2], "\n"
        elif body.endswith("\n"):
            body, newline = body[:-1], "\n"

        stripped_right = body.rstrip()
        stripped_left = stripped_right.lstrip()

        if stripped_left.startswith("```"):
            in_fence = not in_fence
            output.append(stripped_right + newline)
            continue

        if in_fence or '"' not in stripped_right:
            output.append(stripped_right + newline)
            continue

        if stripped_right.count('"') % 2 == 1:
            odd_quote_lines.append(line_number)

        normalized, is_open, replacements = normalize_quotes_line(stripped_right, True)
        output.append(normalized + newline)
        total_replacements += replacements

        if not is_open and line_number not in odd_quote_lines:
            odd_quote_lines.append(line_number)

    collapsed: list[str] = []
    blank_run = 0
    collapsed_blank_lines = 0
    for line in output:
        if line.strip() == "":
            blank_run += 1
            if blank_run <= 2:
                collapsed.append("\n")
            else:
                collapsed_blank_lines += 1
        else:
            blank_run = 0
            collapsed.append(line)

    normalized_text = "".join(collapsed)
    if text.endswith("\n") and not normalized_text.endswith("\n"):
        normalized_text += "\n"

    report = {
        "quote_replacements": total_replacements,
        "odd_quote_lines": odd_quote_lines,
        "collapsed_extra_blank_lines": collapsed_blank_lines,
    }
    return normalized_text, report


def default_docx_output(input_path: Path) -> Path:
    return input_path.with_suffix(".docx")


def default_md_output(input_path: Path) -> Path:
    return Path("temp") / f"{input_path.stem}-from-docx.md"


def ensure_output_allowed(path: Path, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"output exists, use --force to overwrite: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)


def run_command(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, encoding="utf-8", capture_output=True)


def set_attr(element: ET.Element, name: str, value: str) -> None:
    element.set(w_tag(name), value)


def get_or_add(parent: ET.Element, name: str) -> ET.Element:
    child = parent.find(f"w:{name}", NS)
    if child is None:
        child = ET.Element(w_tag(name))
        parent.insert(0, child)
    return child


def apply_chinese_docx_style(docx_path: Path) -> None:
    tmp_path = docx_path.with_suffix(docx_path.suffix + ".tmp")
    ET.register_namespace("w", W_NS)

    with zipfile.ZipFile(docx_path, "r") as source, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as target:
        for item in source.infolist():
            data = source.read(item.filename)

            if item.filename == "word/styles.xml":
                root = ET.fromstring(data)
                normal = root.find(".//w:style[@w:styleId='Normal']", NS)
                if normal is not None:
                    p_pr = get_or_add(normal, "pPr")
                    spacing = get_or_add(p_pr, "spacing")
                    set_attr(spacing, "before", "0")
                    set_attr(spacing, "after", "120")
                    set_attr(spacing, "line", "276")
                    set_attr(spacing, "lineRule", "auto")
                    ind = get_or_add(p_pr, "ind")
                    set_attr(ind, "firstLineChars", "200")
                    set_attr(ind, "firstLine", "480")

                    r_pr = get_or_add(normal, "rPr")
                    r_fonts = get_or_add(r_pr, "rFonts")
                    set_attr(r_fonts, "ascii", "Calibri")
                    set_attr(r_fonts, "hAnsi", "Calibri")
                    set_attr(r_fonts, "eastAsia", "SimSun")

                data = ET.tostring(root, encoding="utf-8", xml_declaration=True)

            target.writestr(item, data)

    tmp_path.replace(docx_path)


def md_to_docx(args: argparse.Namespace) -> int:
    source = args.input.resolve()
    if not source.exists() or source.suffix.lower() != ".md":
        raise ValueError(f"expected an existing .md file: {source}")

    output = (args.output or default_docx_output(source)).resolve()
    ensure_output_allowed(output, args.force)

    original = source.read_text(encoding="utf-8")
    normalized, report = normalize_markdown(original)
    report.update(
        {
            "mode": "md-to-docx",
            "source": str(source),
            "output": str(output),
            "source_md_changed": False,
        }
    )

    if args.dry_run:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    pandoc = require_pandoc()
    temp_file: Path | None = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False) as handle:
            handle.write(normalized)
            temp_file = Path(handle.name)

        command = [
            pandoc,
            str(temp_file),
            "-o",
            str(output),
            "--standalone",
            "--wrap=none",
            "--resource-path",
            str(source.parent),
        ]
        if args.reference_doc:
            command.extend(["--reference-doc", str(args.reference_doc.resolve())])

        result = run_command(command)
        report["pandoc_returncode"] = result.returncode
        if result.stderr.strip():
            report["pandoc_stderr"] = result.stderr.strip()
        if result.returncode != 0:
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return result.returncode

        if not args.reference_doc:
            apply_chinese_docx_style(output)
            report["docx_style"] = "built-in Chinese prose style"
        else:
            report["docx_style"] = f"reference-doc: {args.reference_doc}"

        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    finally:
        if temp_file and temp_file.exists() and not args.keep_temp:
            temp_file.unlink()


def docx_to_md(args: argparse.Namespace) -> int:
    source = args.input.resolve()
    if not source.exists() or source.suffix.lower() != ".docx":
        raise ValueError(f"expected an existing .docx file: {source}")

    output = (args.output or default_md_output(source)).resolve()
    ensure_output_allowed(output, args.force)

    pandoc = require_pandoc()
    command = [
        pandoc,
        str(source),
        "-o",
        str(output),
        "--to",
        "gfm",
        "--wrap=none",
    ]
    result = run_command(command)
    report = {
        "mode": "docx-to-md",
        "source": str(source),
        "output": str(output),
        "pandoc_returncode": result.returncode,
        "official_archive_replaced": False,
    }
    if result.stderr.strip():
        report["pandoc_stderr"] = result.stderr.strip()

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return result.returncode


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Format archived prose and convert between Markdown and DOCX.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    md_parser = subparsers.add_parser("md-to-docx", help="Generate a formatted DOCX from an archived Markdown file.")
    md_parser.add_argument("input", type=Path, help="Archived Markdown file")
    md_parser.add_argument("--output", type=Path, help="DOCX output path; defaults to input path with .docx")
    md_parser.add_argument("--force", action="store_true", help="Overwrite existing DOCX output")
    md_parser.add_argument("--dry-run", action="store_true", help="Report planned changes without writing a DOCX")
    md_parser.add_argument("--reference-doc", type=Path, help="Optional Pandoc reference DOCX")
    md_parser.add_argument("--keep-temp", action="store_true", help="Keep temporary normalized Markdown")
    md_parser.set_defaults(func=md_to_docx)

    back_parser = subparsers.add_parser("docx-to-md", help="Create a Markdown candidate from a DOCX file.")
    back_parser.add_argument("input", type=Path, help="DOCX file")
    back_parser.add_argument("--output", type=Path, help="Markdown output path; defaults to temp/{name}-from-docx.md")
    back_parser.add_argument("--force", action="store_true", help="Overwrite existing Markdown output")
    back_parser.set_defaults(func=docx_to_md)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    args = parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:  # noqa: BLE001 - CLI should print clear operational errors.
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
