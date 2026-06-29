# GitHub Workflow

Use the GitHub CLI when available.

Initialize a private repo:

```bash
git init
git add .
git commit -m "Initial personal context"
gh repo create <repo-name> --private --source=. --remote=origin --push
gh repo view --json isPrivate,nameWithOwner
```

Rules:

- Private is the default.
- Do not create public repos for personal context unless the user explicitly requests it after being warned.
- Run validation before `git add`.
- Keep commit messages boring and factual.
- If `gh auth status` fails, ask the user to run `gh auth login`.

For existing repos:

```bash
git status --short
git add .
git commit -m "Update personal context"
git push
```
