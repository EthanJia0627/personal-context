#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
codex_home="${CODEX_HOME:-${HOME}/.codex}"
target="${codex_home}/skills/personal-context"

mkdir -p "$(dirname "${target}")"
rm -rf "${target}"
cp -R "${repo_root}/skills/personal-context" "${target}"

echo "Installed personal-context skill to ${target}"
