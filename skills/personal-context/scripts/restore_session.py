#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import lzma
import tempfile
from pathlib import Path

from context_common import codex_home, utc_now


def materialize_archive(session_dir: Path, parts: list[str]) -> Path:
    if not parts:
        raise SystemExit("Session manifest has no archive_parts")
    if len(parts) == 1:
        return session_dir / parts[0]
    tmp = Path(tempfile.mkstemp(prefix="personal-context-session-", suffix=".xz")[1])
    with tmp.open("wb") as out:
        for name in parts:
            part = session_dir / name
            if not part.exists():
                raise SystemExit(f"Missing session archive part: {part}")
            out.write(part.read_bytes())
    return tmp


def append_index(index_file: Path, thread_id: str) -> None:
    index_file.parent.mkdir(parents=True, exist_ok=True)
    if index_file.exists() and thread_id in index_file.read_text(encoding="utf-8", errors="ignore"):
        return
    entry = {"id": thread_id, "thread_name": thread_id, "updated_at": utc_now()}
    with index_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Restore a redacted Codex session archive.")
    parser.add_argument("--session-dir", type=Path, default=Path.cwd() / "codex-session")
    parser.add_argument("--codex-home", type=Path, default=codex_home())
    args = parser.parse_args()

    session_dir = args.session_dir.expanduser().resolve()
    manifest = json.loads((session_dir / "manifest.json").read_text(encoding="utf-8"))
    home = args.codex_home.expanduser().resolve()
    target_rel = Path(manifest["target_relative_session_path"])
    target = home / "sessions" / target_rel
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        backup = target.with_suffix(target.suffix + f".backup.{utc_now().replace(':', '-')}")
        target.rename(backup)
        print(f"Backed up existing session to {backup}")

    archive = materialize_archive(session_dir, manifest["archive_parts"])
    sha = hashlib.sha256()
    with lzma.open(archive, "rb") as src, target.open("wb") as out:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            sha.update(chunk)
            out.write(chunk)

    if target.stat().st_size == 0:
        raise SystemExit(f"Restored session is empty: {target}")

    append_index(home / "session_index.jsonl", manifest["thread_id"])

    if archive.parent == Path(tempfile.gettempdir()):
        archive.unlink(missing_ok=True)

    print(f"Restored session: {target}")
    print(f"Run: {manifest.get('resume_command', 'codex resume --all ' + manifest['thread_id'])}")


if __name__ == "__main__":
    main()
