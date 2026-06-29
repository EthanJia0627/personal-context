#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from context_common import find_repo_root, load_json, run


def git_commit_push(repo: Path, message: str, push: bool) -> None:
    run(["git", "add", "."], cwd=repo)
    diff = run(["git", "diff", "--cached", "--quiet"], cwd=repo, check=False)
    if diff.returncode == 0:
        print("No git changes to commit.")
        return
    run(["git", "commit", "-m", message], cwd=repo)
    if push:
        run(["git", "push"], cwd=repo)


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and optionally commit/push a personal context repo.")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--export-session", action="store_true")
    parser.add_argument("--thread-id")
    parser.add_argument("--commit", action="store_true")
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--message", default="Update personal context")
    args = parser.parse_args()

    repo = find_repo_root(args.repo)
    config = load_json(repo / ".personal-context" / "config.json")

    if args.export_session:
        cmd = [
            "python3",
            str(Path(__file__).with_name("export_session.py")),
            "--output",
            str(repo / "codex-session"),
        ]
        if args.thread_id:
            cmd.extend(["--thread-id", args.thread_id])
        subprocess.run(cmd, check=True)
    elif config.get("include_session_sync"):
        print("Session sync is enabled, but no session was exported because --export-session was not provided.")

    subprocess.run(["python3", str(Path(__file__).with_name("validate_context.py")), str(repo)], check=True)

    if args.commit or args.push:
        git_commit_push(repo, args.message, args.push)
    else:
        print("Validation complete. Use --commit or --push to update git.")


if __name__ == "__main__":
    main()
