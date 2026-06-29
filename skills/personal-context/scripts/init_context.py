#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path

from context_common import TEMPLATE_DIR, copy_file_replace, copytree_replace, render_personal_db_skill, run, utc_now, write_json


def ask(prompt: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{prompt}{suffix}: ").strip()
    return value or (default or "")


def yes_no(prompt: str, default: bool = False) -> bool:
    marker = "Y/n" if default else "y/N"
    value = input(f"{prompt} [{marker}]: ").strip().lower()
    if not value:
        return default
    return value in {"y", "yes", "true", "1"}


def safe_mkdir_root(root: Path, force: bool) -> None:
    if root.exists() and any(root.iterdir()) and not force:
        raise SystemExit(f"Target root exists and is not empty: {root}. Use --force to initialize anyway.")
    root.mkdir(parents=True, exist_ok=True)


def git_available() -> bool:
    return shutil.which("git") is not None


def gh_available() -> bool:
    return shutil.which("gh") is not None


def init_git(repo_root: Path) -> None:
    if not git_available():
        print("git not found; skipped git init")
        return
    if not (repo_root / ".git").exists():
        run(["git", "init"], cwd=repo_root)


def create_private_github_repo(repo_root: Path, repo_name: str) -> None:
    if not gh_available():
        raise SystemExit("gh CLI not found. Install GitHub CLI or rerun without --create-github.")
    status = run(["gh", "auth", "status"], check=False)
    if status.returncode != 0:
        raise SystemExit("gh is not authenticated. Run `gh auth login` first.")
    run(["git", "add", "."], cwd=repo_root)
    diff = run(["git", "diff", "--cached", "--quiet"], cwd=repo_root, check=False)
    if diff.returncode != 0:
        run(["git", "commit", "-m", "Initial personal context"], cwd=repo_root)
    existing_remote = run(["git", "remote", "get-url", "origin"], cwd=repo_root, check=False)
    if existing_remote.returncode == 0:
        print("origin remote already exists; skipped gh repo create")
        return
    run(["gh", "repo", "create", repo_name, "--private", "--source=.", "--remote=origin", "--push"], cwd=repo_root)
    view = run(["gh", "repo", "view", "--json", "isPrivate,nameWithOwner"], cwd=repo_root)
    print(view.stdout.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize a private personal context repo.")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Context repo root to create or initialize.")
    parser.add_argument("--repo-name", help="GitHub/local repo name.")
    parser.add_argument("--preferred-name", help="Preferred name.")
    parser.add_argument("--legal-name", help="Legal name, optional.")
    parser.add_argument("--language", default="English", help="Primary language.")
    parser.add_argument("--timezone", default=os.environ.get("TZ", ""), help="Timezone.")
    parser.add_argument("--assistant-style", default="Concise, practical, and explicit.", help="Assistant style preference.")
    parser.add_argument("--include-session-sync", action="store_true", help="Enable Codex session sync metadata.")
    parser.add_argument("--create-github", action="store_true", help="Create and push to a private GitHub repo using gh.")
    parser.add_argument("--force", action="store_true", help="Allow initializing a non-empty target root.")
    parser.add_argument("--non-interactive", action="store_true", help="Do not prompt; require provided/default values.")
    args = parser.parse_args()

    root = args.root.expanduser().resolve()
    repo_name = args.repo_name
    preferred_name = args.preferred_name
    legal_name = args.legal_name or ""
    language = args.language
    timezone = args.timezone
    assistant_style = args.assistant_style
    include_session_sync = args.include_session_sync
    create_github = args.create_github

    if not args.non_interactive:
        repo_name = repo_name or ask("Context repo name", root.name or "my-private-context")
        preferred_name = preferred_name or ask("Preferred name")
        legal_name = legal_name or ask("Legal name (optional)", "")
        language = ask("Primary language", language)
        timezone = ask("Timezone", timezone or "UTC")
        assistant_style = ask("Assistant collaboration style", assistant_style)
        include_session_sync = yes_no("Enable Codex session sync support", include_session_sync)
        create_github = yes_no("Create private GitHub repo now", create_github)
    else:
        repo_name = repo_name or root.name
        preferred_name = preferred_name or ""

    safe_mkdir_root(root, args.force)

    copytree_replace(TEMPLATE_DIR / "Personal_DB", root / "Personal_DB")
    copytree_replace(TEMPLATE_DIR / "Personal_Materials", root / "Personal_Materials")
    copy_file_replace(TEMPLATE_DIR / "gitignore", root / ".gitignore")
    (root / ".personal-context").mkdir(parents=True, exist_ok=True)
    (root / "codex-session").mkdir(exist_ok=True)

    profile = root / "Personal_DB" / "profile.yaml"
    profile.write_text(
        "\n".join(
            [
                "schema_version: 1",
                f"preferred_name: {preferred_name}",
                f"legal_name: {legal_name}",
                f"primary_language: {language}",
                f"timezone: {timezone}",
                "current_location:",
                "contacts: []",
                "education: []",
                "work: []",
                "addresses: []",
                "notes: []",
                "",
            ]
        ),
        encoding="utf-8",
    )

    memory = root / "Personal_DB" / "memory.md"
    memory.write_text(
        f"# Collaboration Memory\n\n## Assistant Style\n\n- {assistant_style}\n\n## Durable Preferences\n\n- Ask before storing ambiguous or sensitive details.\n",
        encoding="utf-8",
    )

    update_log = root / "Personal_DB" / "update_log.md"
    update_log.write_text(f"# Update Log\n\n- {utc_now()}: Initialized personal context capsule.\n", encoding="utf-8")

    render_personal_db_skill(root, root / "Personal_DB", root / "Personal_Materials")

    config = {
        "schema_version": 1,
        "context_name": repo_name,
        "preferred_name": preferred_name,
        "personal_db_dir": "Personal_DB",
        "personal_materials_dir": "Personal_Materials",
        "generated_skill_dir": "codex-skills/personal-db",
        "include_session_sync": include_session_sync,
        "created_at": utc_now(),
        "github": {"repo": repo_name, "private": True},
    }
    write_json(root / ".personal-context" / "config.json", config)
    write_json(root / ".personal-context" / "manifest.json", {"schema_version": 1, "created_at": utc_now(), "events": []})

    init_git(root)

    if create_github:
        subprocess.run(
            ["python3", str(Path(__file__).with_name("validate_context.py")), str(root)],
            check=True,
        )
        create_private_github_repo(root, repo_name)

    print(f"Initialized personal context repo at {root}")
    print(f"Generated user skill at {root / 'codex-skills' / 'personal-db'}")


if __name__ == "__main__":
    main()
