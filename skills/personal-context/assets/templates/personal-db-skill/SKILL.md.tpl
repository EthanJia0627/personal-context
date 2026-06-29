---
name: personal-db
description: Maintain this user's compact local personal database at {{personal_db_path}} and reusable materials library at {{personal_materials_path}}. Use when the user asks to create, save, remember, update, organize, or look up core personal facts, reusable form data, personal materials, contacts, high-level project pointers, or database/memory entries; use proactively only for durable information that belongs in the core database, while routing project-specific details into the relevant project folder.
---

# Personal DB

## Overview

Maintain a compact local source of truth for stable personal facts, reusable form fields, material pointers, contacts, high-level project pointers, and update history.

## Database Location

Primary database:

`{{personal_db_path}}`

Personal materials library:

`{{personal_materials_path}}`

Expected files:

- `README.md`: purpose and rules.
- `profile.yaml`: structured stable facts.
- `memory.md`: durable collaboration memory.
- `reusable_form_data.md`: form-ready wording.
- `materials_index.md`: paths to important assets and project folders.
- `contacts.md`: important contacts and usage notes.
- `projects.md`: project summaries, status, and next actions.
- `update_log.md`: chronological record of edits.

## Workflow

1. Read `README.md` and whichever database files are relevant to the user's request.
2. Classify the information before writing:
   - Core personal fact: store in the personal database.
   - Reusable form value: store in the personal database.
   - Personal asset or general reusable material: store in the personal materials library and index it when useful.
   - Project status or pointer: keep one concise line in `projects.md` or `materials_index.md`.
   - Project detail, checklist, source research, appointment instruction, or operational note: store under the relevant project folder, not in the personal database.
   - Ambiguous placement: ask the user before choosing a category or project folder.
3. Prefer updating existing fields over appending duplicates.
4. Use absolute paths for local file pointers.
5. Add a dated entry to `update_log.md` for every meaningful edit.
6. Tell the user exactly which database files and project files changed.

## Sensitive Information

It is acceptable to store sensitive details that the user explicitly provided for repeated admin or form use, but keep them contained and labeled. Do not repeat sensitive values in final responses unless needed for the immediate task.
