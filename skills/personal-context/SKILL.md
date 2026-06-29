---
name: personal-context
description: Initialize, maintain, sync, validate, and restore a private personal context capsule for Codex, including a compact personal database, reusable materials index, user-specific personal-db skill, private GitHub repository setup, and redacted Codex session migration across devices. Use when the user asks to create or organize a personal database, remember durable personal facts, sync private context to GitHub, restore context on another machine, or migrate Codex sessions/skills.
---

# Personal Context

## Overview

Manage a private, user-owned context capsule. Keep durable personal facts compact, keep raw materials separate, and use private GitHub plus redacted session archives only when the user explicitly wants cross-device sync.

The reusable `personal-context` skill project may be public. Any generated personal context repository must be private by default because it contains user data.

## Workflow

1. **Initialize a new context repo**
   - Read `references/questionnaire.md`, `references/schema.md`, `references/security.md`, and `references/github.md`.
   - Run `scripts/init_context.py` with the chosen root directory.
   - Create GitHub repos as private by default; verify privacy before pushing.

2. **Maintain an existing personal database**
   - Read `references/maintenance-rules.md`.
   - Classify new information before writing: core fact, reusable form data, reusable material, project pointer, project detail, or temporary note.
   - Update existing entries instead of duplicating them.
   - Add a concise dated entry to `update_log.md` for meaningful edits.

3. **Sync context across devices**
   - Read `references/security.md`; if sessions are involved, also read `references/session-portability.md`.
   - Run `scripts/sync_context.py` from the context repo.
   - Run `scripts/validate_context.py` before committing or pushing.

4. **Export or restore Codex sessions**
   - Read `references/session-portability.md`.
   - Export only selected sessions, never all sessions by default.
   - Use redacted compressed archives and manifests.
   - Tell the user that restoring a session does not restore connector logins, browser state, or auth files.

5. **Restore on a new machine**
   - Clone the private context repo.
   - Run `scripts/restore_context.py` to install the generated personal-db skill and optional materials.
   - Run `scripts/restore_session.py` only if the user wants a previous Codex thread restored.

## Rules

- Do not upload secrets, auth files, browser profiles, plugin caches, or raw unredacted sessions.
- Keep the reusable skill code/data model separate from generated private user data.
- Ask before storing ambiguous, highly sensitive, or project-specific information in the core database.
- Prefer scripts for filesystem sync, redaction, GitHub setup, validation, and session restore.
- Keep generated user-specific `personal-db` skills path-based and explicit; the reusable `personal-context` skill must not hardcode any user's identity or paths.
- When a task only needs ordinary database maintenance inside an already-initialized capsule, use the generated `personal-db` skill if present.

## Script Quick Start

```bash
python3 skills/personal-context/scripts/init_context.py --root ./my-private-context
python3 skills/personal-context/scripts/sync_context.py --repo ./my-private-context --commit
python3 skills/personal-context/scripts/validate_context.py ./my-private-context
python3 skills/personal-context/scripts/restore_context.py --repo ./my-private-context
```
