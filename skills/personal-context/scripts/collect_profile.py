#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from context_common import append_log, find_repo_root, utc_now


def update_simple_yaml(path: Path, updates: dict[str, str]) -> None:
    lines = path.read_text(encoding="utf-8").splitlines()
    seen = set()
    new_lines = []
    for line in lines:
        key = line.split(":", 1)[0].strip() if ":" in line else None
        if key in updates:
            new_lines.append(f"{key}: {updates[key]}")
            seen.add(key)
        else:
            new_lines.append(line)
    for key, value in updates.items():
        if key not in seen:
            new_lines.append(f"{key}: {value}")
    path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Update basic profile fields in a personal context repo.")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--preferred-name")
    parser.add_argument("--legal-name")
    parser.add_argument("--primary-language")
    parser.add_argument("--timezone")
    parser.add_argument("--current-location")
    args = parser.parse_args()

    repo = find_repo_root(args.repo)
    updates = {
        "preferred_name": args.preferred_name,
        "legal_name": args.legal_name,
        "primary_language": args.primary_language,
        "timezone": args.timezone,
        "current_location": args.current_location,
    }
    updates = {key: value for key, value in updates.items() if value is not None}
    if not updates:
        raise SystemExit("No profile fields provided.")

    update_simple_yaml(repo / "Personal_DB" / "profile.yaml", updates)
    append_log(repo / "Personal_DB" / "update_log.md", f"- {utc_now()}: Updated profile fields: {', '.join(updates)}.")
    print(f"Updated profile fields in {repo / 'Personal_DB' / 'profile.yaml'}")


if __name__ == "__main__":
    main()
