# Codex Session Portability

Session sync is best-effort and version-sensitive. It restores conversation context, not external authentication.

Export rules:

- Export only the current or explicitly selected thread.
- Redact before compression.
- Store a manifest with thread id, source relative path, archive parts, SHA-256, creation time, and redaction counts.
- Split large archives into chunks below GitHub's large-file warning threshold.

Restore rules:

- Restore into `${CODEX_HOME:-$HOME/.codex}/sessions/...`.
- Back up any existing target file before overwrite.
- Verify SHA-256 after decompression.
- Add or repair `session_index.jsonl` best-effort.
- Tell the user to run `codex resume --all <thread_id>`.

Limitations:

- Connector logins, Gmail/Chrome/GitHub app state, browser cookies, and local app state are not restored.
- Future Codex versions may change session paths or index formats; use diagnose/validation output rather than assuming success.
