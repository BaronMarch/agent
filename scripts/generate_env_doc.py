#!/usr/bin/env python3
"""Regenerate the backend dependency section in docs/ENVIRONMENT.md from requirements.txt.

Usage:
    python3 scripts/generate_env_doc.py \
        --requirements backend/requirements.txt \
        --doc docs/ENVIRONMENT.md

The script locates the markers `<!-- BEGIN_BACKEND_DEPENDENCIES -->` and
`<!-- END_BACKEND_DEPENDENCIES -->` in the target document and replaces the
content between them with an up-to-date dependency list derived from
`requirements.txt`.
"""
from __future__ import annotations

import argparse
import re
from collections import OrderedDict, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

START_MARKER = "<!-- BEGIN_BACKEND_DEPENDENCIES -->"
END_MARKER = "<!-- END_BACKEND_DEPENDENCIES -->"

CATEGORY_ORDER = [
    "核心框架",
    "数据处理",
    "数据库与配置",
    "其他",
]

PACKAGE_CATEGORY: Dict[str, str] = {
    "django": "核心框架",
    "djangorestframework": "核心框架",
    "asgiref": "核心框架",
    "pandas": "数据处理",
    "numpy": "数据处理",
    "python-dateutil": "数据处理",
    "pytz": "数据处理",
    "tzdata": "数据处理",
    "psycopg2-binary": "数据库与配置",
    "python-decouple": "数据库与配置",
    "sqlparse": "数据库与配置",
    "pillow": "其他",
    "uv": "其他",
    "django-cors-headers": "其他",
    "six": "其他",
}

PACKAGE_NOTES: Dict[str, str] = {
    "pandas": "（`cms.views` 导出功能需要）",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Regenerate dependency list in docs/ENVIRONMENT.md")
    parser.add_argument("--requirements", required=True, help="Path to backend requirements.txt")
    parser.add_argument("--doc", required=True, help="Path to docs/ENVIRONMENT.md")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Do not modify files; exit with non-zero status if the doc is out of sync.",
    )
    return parser.parse_args()


def resolve_path(path_str: str, script_root: Path) -> Path:
    path = Path(path_str)
    if path.exists():
        return path.resolve()
    # try relative to repo root (script_root's parent)
    alt = (script_root.parent / path).resolve()
    if alt.exists():
        return alt
    raise FileNotFoundError(f"Cannot find path: {path_str}")


def parse_requirements(requirements_path: Path) -> List[str]:
    pattern = re.compile(r"^\s*([^#\s]+)")
    entries: List[str] = []
    for line in requirements_path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        match = pattern.match(stripped)
        if match:
            entries.append(stripped)
    return entries


def split_name_version(entry: str) -> Tuple[str, str]:
    # supports package==version or package[extra]==version style
    match = re.match(r"([A-Za-z0-9_.\-]+)(?:\[.*?\])?([=<>!~].+)?", entry)
    if not match:
        return entry, entry
    name = match.group(1)
    return name, entry


def categorize(entries: List[str]) -> OrderedDict[str, List[str]]:
    categorized: Dict[str, List[str]] = defaultdict(list)
    for entry in entries:
        name, display = split_name_version(entry)
        key = PACKAGE_CATEGORY.get(name.lower(), "其他")
        categorized[key].append((name, display))
    ordered: "OrderedDict[str, List[str]]" = OrderedDict()
    for category in CATEGORY_ORDER:
        if category in categorized:
            ordered[category] = categorized[category]
    # include any unexpected categories
    for category, items in categorized.items():
        if category not in ordered:
            ordered[category] = items
    return ordered


def render_dependency_lines(categorized: OrderedDict[str, List[Tuple[str, str]]]) -> List[str]:
    lines: List[str] = []
    for category, items in categorized.items():
        if not items:
            continue
        display_parts: List[str] = []
        notes: List[str] = []
        for name, display in items:
            display_parts.append(f"`{display}`")
            note = PACKAGE_NOTES.get(name.lower())
            if note and note not in notes:
                notes.append(note)
        note_suffix = "" if not notes else "".join(notes)
        if note_suffix:
            lines.append(f"- {category}：{('、'.join(display_parts))}{note_suffix}")
        else:
            lines.append(f"- {category}：{('、'.join(display_parts))}")
    return lines


def compose_document(doc_text: str, new_lines: List[str]) -> str:
    if START_MARKER not in doc_text or END_MARKER not in doc_text:
        raise ValueError("Markers not found in document. Ensure BEGIN/END markers exist.")
    before, remainder = doc_text.split(START_MARKER, 1)
    _, after = remainder.split(END_MARKER, 1)
    replacement = "\n".join([START_MARKER, *new_lines, END_MARKER])
    updated = before + replacement + after
    if not updated.endswith("\n"):
        updated += "\n"
    return updated


def main() -> None:
    args = parse_args()
    script_root = Path(__file__).resolve().parent
    requirements_path = resolve_path(args.requirements, script_root)
    doc_path = resolve_path(args.doc, script_root)

    entries = parse_requirements(requirements_path)
    categorized = categorize(entries)
    new_lines = render_dependency_lines(categorized)
    original_text = doc_path.read_text()
    updated_text = compose_document(original_text, new_lines)

    if args.check:
        if original_text != updated_text:
            doc_rel = doc_path.resolve().relative_to(script_root.parent.resolve())
            print(f"Dependency section out of sync in {doc_rel}. Run without --check to update.")
            raise SystemExit(1)
        doc_rel = doc_path.resolve().relative_to(script_root.parent.resolve())
        print(f"Dependency section up to date in {doc_rel}.")
        return

    doc_path.write_text(updated_text)
    doc_rel = doc_path.resolve().relative_to(script_root.parent.resolve())
    print(f"Updated backend dependencies in {doc_rel}")


if __name__ == "__main__":
    main()
