#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import lzma
import re
import tempfile
from pathlib import Path

from context_common import codex_home, redact_text, sha256_file, utc_now, write_json


UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


def infer_thread_id(path: Path, fallback: str | None = None) -> str:
    if fallback:
        return fallback
    match = UUID_RE.search(path.name)
    if match:
        return match.group(0)
    return path.stem


def find_session_file(home: Path, thread_id: str | None) -> Path:
    sessions_dir = home / "sessions"
    if not sessions_dir.exists():
        raise SystemExit(f"Codex sessions directory not found: {sessions_dir}")
    files = sorted(sessions_dir.rglob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not files:
        raise SystemExit(f"No session jsonl files found under {sessions_dir}")
    if not thread_id:
        return files[0]
    for path in files:
        if thread_id in path.name:
            return path
    for path in files:
        try:
            with path.open("r", encoding="utf-8", errors="ignore") as f:
                for _ in range(200):
                    line = f.readline()
                    if not line:
                        break
                    if thread_id in line:
                        return path
        except OSError:
            continue
    raise SystemExit(f"No session file found for thread id: {thread_id}")


def compress_redacted(src: Path, dst: Path) -> tuple[str, int, dict[str, int]]:
    dst.parent.mkdir(parents=True, exist_ok=True)
    counts_total: dict[str, int] = {}
    line_count = 0
    with src.open("r", encoding="utf-8", errors="ignore") as inp, lzma.open(dst, "wt", encoding="utf-8", preset=9) as out:
        for line in inp:
            line_count += 1
            redacted, counts = redact_text(line)
            for key, value in counts.items():
                counts_total[key] = counts_total.get(key, 0) + value
            out.write(redacted)
    return sha256_file(dst), line_count, counts_total


def split_if_needed(path: Path, max_bytes: int) -> list[str]:
    if path.stat().st_size <= max_bytes:
        return [path.name]
    parts: list[str] = []
    stem = path.name
    with path.open("rb") as f:
        index = 1
        while True:
            chunk = f.read(max_bytes)
            if not chunk:
                break
            part = path.with_name(f"{stem}.part{index:03d}")
            part.write_bytes(chunk)
            parts.append(part.name)
            index += 1
    path.unlink()
    return parts


def main() -> None:
    parser = argparse.ArgumentParser(description="Export a redacted Codex session archive.")
    parser.add_argument("--thread-id", help="Codex thread id to export. Defaults to latest session.")
    parser.add_argument("--codex-home", type=Path, default=codex_home())
    parser.add_argument("--output", type=Path, default=Path.cwd() / "codex-session")
    parser.add_argument("--max-part-mib", type=int, default=45)
    args = parser.parse_args()

    home = args.codex_home.expanduser().resolve()
    src = find_session_file(home, args.thread_id)
    thread_id = infer_thread_id(src, args.thread_id)
    output = args.output.expanduser().resolve()
    archive = output / f"{src.stem}.{thread_id}.redacted.jsonl.xz"

    compressed_sha, line_count, redactions = compress_redacted(src, archive)
    archive_parts = split_if_needed(archive, args.max_part_mib * 1024 * 1024)

    try:
        relpath = src.relative_to(home / "sessions")
    except ValueError:
        relpath = Path(src.name)

    manifest = {
        "schema_version": 1,
        "created_at": utc_now(),
        "thread_id": thread_id,
        "source_session_file": str(src),
        "target_relative_session_path": str(relpath),
        "archive_parts": archive_parts,
        "compressed_sha256": compressed_sha,
        "line_count": line_count,
        "redactions": redactions,
        "resume_command": f"codex resume --all {thread_id}",
        "note": "Redacted session archive only. Auth files, connector state, browser state, and plugin caches are not included.",
    }
    write_json(output / "manifest.json", manifest)

    print(f"Exported redacted session for {thread_id}")
    print(f"Manifest: {output / 'manifest.json'}")
    print(f"Archive parts: {', '.join(archive_parts)}")


if __name__ == "__main__":
    main()
