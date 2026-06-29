# Security Rules

Defaults:

- The reusable skill project may be public, but it must contain only generic code, templates, and docs.
- Generated personal context repos contain user data and must be private by default.
- Create GitHub repos as private.
- Validate repo privacy before pushing sensitive context.
- Never commit auth files, connector state, browser profiles, plugin caches, raw sessions, cookies, or credentials.
- Redact session logs before archiving.
- Confirm before exporting session logs because they can contain sensitive personal information.

Blocked paths and names include:

- `.codex/auth.json`
- `.codex/plugins/cache`
- browser profile directories
- `cookies.sqlite`
- `Login Data`
- `credentials.json`
- `.env`
- raw `*.jsonl` session files
- token-like filenames such as `ghp_*`, `github_pat_*`, and `sk-*`

Secret patterns to scan:

- OpenAI-style keys: `sk-...`
- GitHub tokens: `ghp_...`, `gho_...`, `ghu_...`, `ghs_...`, `ghr_...`, `github_pat_...`
- Bearer tokens
- Generic `api_key`, `access_token`, `refresh_token`, `client_secret`, or `password` assignments

When validation finds a possible secret, stop before commit/push and ask the user how to handle it.
