# Personal Context

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Codex Skill](https://img.shields.io/badge/Codex-skill-111827.svg)](skills/personal-context)
[![Privacy Model](https://img.shields.io/badge/generated%20repos-private%20by%20default-0f766e.svg)](#security-model)

Personal Context is a reusable Codex skill for building a private, portable personal context capsule.

It helps Codex initialize and maintain a compact personal database, index reusable materials, generate a user-specific `personal-db` skill, and sync selected context across devices through a private GitHub repository. The skill itself is designed to be public and reusable; the personal repositories it creates are private by default.

## Why This Exists

Codex is more useful when it can work from durable context: names, addresses, preferences, recurring form answers, project pointers, and prior decisions. That context is also sensitive, so it should not live in random chat fragments or public repositories.

Personal Context separates the two concerns:

- public skill code, templates, and validation logic live in this repository;
- private user data lives only in generated personal context repositories.

## What It Creates

A generated context repository follows this shape:

```text
my-private-context/
  .personal-context/
    config.json
    manifest.json
  Personal_DB/
    profile.yaml
    memory.md
    reusable_form_data.md
    contacts.md
    projects.md
    materials_index.md
    update_log.md
  Personal_Materials/
    00_Index_and_Rules/
  codex-skills/
    personal-db/
      SKILL.md
  codex-session/
    manifest.json
    *.redacted.jsonl.xz
```

`Personal_DB` is intentionally compact. Raw files, scans, photos, certificates, and project-specific documents belong outside the core database, with pointers added only when useful.

## Install

Clone this repository and install the skill into your Codex skills directory:

```bash
git clone https://github.com/EthanJia0627/personal-context.git
cd personal-context
./scripts/install_skill.sh
```

The install script copies:

```text
skills/personal-context -> ${CODEX_HOME:-$HOME/.codex}/skills/personal-context
```

You can also copy that folder manually if you prefer.

## Quick Start

After installing the skill, ask Codex:

```text
Use $personal-context to initialize my private personal context repo.
```

Or run the initializer directly:

```bash
python3 skills/personal-context/scripts/init_context.py \
  --root "$HOME/Documents/my-private-context"
```

To create and push a private GitHub repository during initialization, authenticate with GitHub CLI first:

```bash
gh auth login
```

Then initialize with:

```bash
python3 skills/personal-context/scripts/init_context.py \
  --root "$HOME/Documents/my-private-context" \
  --repo-name my-private-context \
  --create-github
```

## Core Workflows

### Initialize

Creates the local context repo, default database files, materials folder, generated `personal-db` skill, config files, and optional private GitHub remote.

```bash
python3 skills/personal-context/scripts/init_context.py --root ./my-private-context
```

### Validate

Checks repo structure and blocks common secret or session mistakes before commit or push.

```bash
python3 skills/personal-context/scripts/validate_context.py ./my-private-context
```

### Sync

Validates the context repo, optionally exports a selected Codex session, and can commit or push changes.

```bash
python3 skills/personal-context/scripts/sync_context.py \
  --repo ./my-private-context \
  --commit \
  --push
```

### Restore

Installs the generated `personal-db` skill on a new machine and points it at the restored database.

```bash
python3 skills/personal-context/scripts/restore_context.py \
  --repo ./my-private-context
```

### Export A Codex Session

Exports a redacted, compressed session archive plus manifest. This is opt-in because session logs can contain sensitive personal information.

```bash
python3 skills/personal-context/scripts/export_session.py \
  --thread-id <codex-thread-id> \
  --output ./my-private-context/codex-session
```

### Restore A Codex Session

Restores a previously exported session archive into the local Codex sessions directory.

```bash
python3 skills/personal-context/scripts/restore_session.py \
  --session-dir ./my-private-context/codex-session
```

The script prints the corresponding `codex resume --all <thread-id>` command.

## Security Model

Personal Context is built around a strict public/private boundary.

- This repository is public and contains only generic skill logic, scripts, templates, and documentation.
- Generated personal context repositories are private by default.
- User data, personal materials, and real session archives should never be committed to this public repository.
- Raw Codex session `.jsonl` files are blocked by validation.
- Redacted session archives are compressed and accompanied by manifests.
- Auth files, browser profiles, plugin caches, cookies, and token-like filenames are blocked by default.

Session portability is best-effort. Restoring a session restores conversation context, not external connector logins, browser state, Gmail state, GitHub auth, or local app sessions.

## Requirements

- Python 3.10+
- Git
- GitHub CLI (`gh`) for private repository creation and push workflows
- Codex with local skills support

The scripts use the Python standard library only.

## Project Layout

```text
personal-context/
  README.md
  LICENSE
  scripts/
    install_skill.sh
  skills/
    personal-context/
      SKILL.md
      agents/openai.yaml
      assets/templates/
      references/
      scripts/
```

## Development

Validate the skill structure:

```bash
python3 /path/to/skill-creator/scripts/quick_validate.py skills/personal-context
```

Run Python syntax checks:

```bash
python3 -m py_compile skills/personal-context/scripts/*.py
```

Run a local initialization smoke test:

```bash
tmpdir="$(mktemp -d)"
python3 skills/personal-context/scripts/init_context.py \
  --root "$tmpdir" \
  --repo-name test-private-context \
  --preferred-name Test \
  --legal-name "Test User" \
  --language English \
  --timezone UTC \
  --include-session-sync \
  --non-interactive
python3 skills/personal-context/scripts/validate_context.py "$tmpdir"
```

## License

MIT. See [LICENSE](LICENSE).
