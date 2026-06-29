#!/usr/bin/env python3
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = SKILL_DIR / "assets" / "templates"

SECRET_PATTERNS = [
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "REDACTED_OPENAI_API_KEY"),
    (re.compile(r"gh[opusr]_[A-Za-z0-9_]{20,}"), "REDACTED_GITHUB_TOKEN"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{20,}"), "REDACTED_GITHUB_PAT"),
    (re.compile(r"Bearer\s+[A-Za-z0-9._~+/-]{20,}"), "Bearer REDACTED_TOKEN"),
    (
        re.compile(
            r"(?i)\b(api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|password)\b"
            r"\s*[:=]\s*['\"]?[^'\"\s]{12,}"
        ),
        "REDACTED_SECRET_ASSIGNMENT",
    ),
]

BLOCKED_NAME_PATTERNS = [
    re.compile(r"^\.env($|\.)"),
    re.compile(r"^auth\.json$"),
    re.compile(r"^credentials\.json$"),
    re.compile(r"^cookies\.sqlite$"),
    re.compile(r"^Login Data$"),
    re.compile(r"^Local State$"),
    re.compile(r"^ghp_"),
    re.compile(r"^github_pat_"),
    re.compile(r"^sk-"),
]


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, text=True, capture_output=True, check=check)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def find_repo_root(start: Path) -> Path:
    path = start.resolve()
    if path.is_file():
        path = path.parent
    for candidate in [path, *path.parents]:
        if (candidate / ".personal-context" / "config.json").exists():
            return candidate
    raise SystemExit(f"No .personal-context/config.json found from {start}")


def copytree_replace(src: Path, dst: Path) -> None:
    if not src.exists():
        raise SystemExit(f"Missing source: {src}")
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".DS_Store", "__pycache__", "*.pyc"))


def copy_file_replace(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def render_template(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def render_personal_db_skill(repo_root: Path, personal_db: Path, personal_materials: Path) -> Path:
    template = TEMPLATE_DIR / "personal-db-skill" / "SKILL.md.tpl"
    target_dir = repo_root / "codex-skills" / "personal-db"
    target_dir.mkdir(parents=True, exist_ok=True)
    rendered = render_template(
        template.read_text(encoding="utf-8"),
        {
            "personal_db_path": str(personal_db.resolve()),
            "personal_materials_path": str(personal_materials.resolve()),
        },
    )
    (target_dir / "SKILL.md").write_text(rendered, encoding="utf-8")
    return target_dir


def redact_text(text: str) -> tuple[str, dict[str, int]]:
    counts = {replacement: 0 for _, replacement in SECRET_PATTERNS}
    redacted = text
    for pattern, replacement in SECRET_PATTERNS:
        redacted, count = pattern.subn(replacement, redacted)
        counts[replacement] += count
    return redacted, counts


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_probably_text(path: Path, max_bytes: int = 8192) -> bool:
    try:
        sample = path.read_bytes()[:max_bytes]
    except OSError:
        return False
    if b"\x00" in sample:
        return False
    try:
        sample.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()


def should_block_name(path: Path) -> bool:
    name = path.name
    return any(pattern.search(name) for pattern in BLOCKED_NAME_PATTERNS)


def append_log(path: Path, line: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(line.rstrip() + "\n")
