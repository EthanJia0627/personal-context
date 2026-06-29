# Context Repo Schema

Default generated layout:

```text
<context-repo>/
  .personal-context/
    config.json
    manifest.json
  Personal_DB/
    README.md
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
    *.redacted.jsonl.xz or *.partNNN.xz
```

`Personal_DB` is the compact source of truth for stable facts and reusable wording. `Personal_Materials` stores reusable files or pointers to files. Project-specific details belong in project folders, with only concise pointers in `Personal_DB`.

Configuration file:

```json
{
  "schema_version": 1,
  "context_name": "my-private-context",
  "preferred_name": "Name",
  "personal_db_dir": "Personal_DB",
  "personal_materials_dir": "Personal_Materials",
  "generated_skill_dir": "codex-skills/personal-db",
  "include_session_sync": true,
  "github": {
    "repo": "owner/repo-or-repo-name",
    "private": true
  }
}
```
