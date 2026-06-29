# Personal Context

Reusable Codex skill project for private personal databases, materials indexes, GitHub-backed context sync, and redacted Codex session migration.

Distribution model:

- This `personal-context` skill project is designed to be public and reusable.
- Every generated user context repo is private by default and should remain private.
- Public code contains workflows, scripts, templates, and validation rules only; private repos contain user data.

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
- generated private repos are the only place where user data should be committed;
- raw Codex sessions are never committed;
- session archives are redacted and compressed;
- auth files, browser profiles, plugin caches, and token-like files are blocked by validation.

License: MIT.
