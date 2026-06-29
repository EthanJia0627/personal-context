#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from context_common import codex_home, find_repo_root, render_personal_db_skill


def copytree_backup(src: Path, dst: Path) -> None:
    if dst.exists() and not dst.is_symlink():
        backup = dst.with_name(dst.name + ".backup")
        index = 1
        while backup.exists():
            backup = dst.with_name(f"{dst.name}.backup.{index}")
            index += 1
        shutil.copytree(dst, backup)
        print(f"Backed up existing {dst} to {backup}")
        shutil.rmtree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst)


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore/install a personal context repo on this machine.")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--codex-home", type=Path, default=codex_home())
    parser.add_argument("--copy-to-documents", action="store_true", help="Copy DB/materials to ~/Documents instead of using repo paths.")
    args = parser.parse_args()

    repo = find_repo_root(args.repo)
    personal_db = repo / "Personal_DB"
    personal_materials = repo / "Personal_Materials"

    if args.copy_to_documents:
        docs = Path.home() / "Documents"
        copytree_backup(personal_db, docs / "Personal_DB")
        copytree_backup(personal_materials, docs / "Personal_Materials")
        personal_db = docs / "Personal_DB"
        personal_materials = docs / "Personal_Materials"

    generated = render_personal_db_skill(repo, personal_db, personal_materials)
    target = args.codex_home.expanduser().resolve() / "skills" / "personal-db"
    if target.exists():
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(generated, target)

    print(f"Installed generated personal-db skill to {target}")
    print(f"Personal DB path: {personal_db}")
    print(f"Personal materials path: {personal_materials}")


if __name__ == "__main__":
    main()
