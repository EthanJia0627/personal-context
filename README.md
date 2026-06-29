# Personal Context

Reusable Codex skill project for private personal databases, materials indexes, GitHub-backed context sync, and redacted Codex session migration.

The installable skill lives at:

```text
skills/personal-context
```

Typical local install:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R skills/personal-context "${CODEX_HOME:-$HOME/.codex}/skills/personal-context"
```

Then ask Codex to use `$personal-context` to initialize a private personal context repo.

Security defaults:

- generated repos are private by default;
- raw Codex sessions are never committed;
- session archives are redacted and compressed;
- auth files, browser profiles, plugin caches, and token-like files are blocked by validation.
