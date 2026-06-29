#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from context_common import SECRET_PATTERNS, find_repo_root, is_probably_text, should_block_name


SKIP_SUFFIXES = {".xz", ".zip", ".png", ".jpg", ".jpeg", ".heic", ".pdf", ".docx", ".xlsx", ".pptx", ".pyc"}
SKIP_DIRS = {".git", "__pycache__"}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file():
            yield path


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a personal context repo before commit/push.")
    parser.add_argument("repo", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument("--allow-sensitive", action="store_true", help="Report warnings but exit 0.")
    args = parser.parse_args()

    root = find_repo_root(args.repo)
    errors: list[str] = []
    warnings: list[str] = []

    config_path = root / ".personal-context" / "config.json"
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid config: {config_path}: {exc}")
        config = {}

    if config.get("github", {}).get("private") is not True:
        warnings.append("Config does not mark GitHub repo as private.")

    for required in ["Personal_DB", "Personal_Materials", "codex-skills/personal-db/SKILL.md"]:
        if not (root / required).exists():
            errors.append(f"Missing required path: {required}")

    for path in iter_files(root):
        rel = path.relative_to(root)
        if should_block_name(path):
            errors.append(f"Blocked sensitive filename: {rel}")
        if path.suffix in SKIP_SUFFIXES:
            continue
        if rel.parts[:1] == ("codex-session",) and path.suffix == ".jsonl":
            errors.append(f"Raw session file must not be committed: {rel}")
        if not is_probably_text(path):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"Possible secret ({label}) in {rel}")

    if warnings:
        print("Warnings:")
        for item in warnings:
            print(f"  - {item}")

    if errors:
        print("Validation failed:")
        for item in errors:
            print(f"  - {item}")
        if not args.allow_sensitive:
            raise SystemExit(1)

    print(f"Validation passed: {root}")


if __name__ == "__main__":
    main()
