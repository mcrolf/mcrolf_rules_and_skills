#!/usr/bin/env bash
# Copy shared rules and the clean-code and web-security skills into each skill that bundles them,
# so every skill folder works on its own.
#   scripts/sync-skill-references.sh          copy sources over the bundled files
#   scripts/sync-skill-references.sh --check  exit 1 if any bundled file is out of date
set -euo pipefail
cd "$(dirname "$0")/.."

check=false
[[ "${1:-}" == "--check" ]] && check=true

# source file -> bundled copy
copies=(
  "rules/domain-language.md      skills/clean-code/references/domain-language.md"
  "rules/domain-language.md      skills/knowledge-bank/references/domain-language.md"
  "rules/domain-language.md      skills/pull-request/references/domain-language.md"
  "rules/domain-language.md      skills/react-best-practices/references/domain-language.md"
  "rules/domain-language.md      skills/tough-critic/references/domain-language.md"
  "rules/writing.md              skills/knowledge-bank/references/writing.md"
  "rules/writing.md              skills/pull-request/references/writing.md"
  "rules/writing.md              skills/project-inventory/references/writing.md"
  "rules/writing.md              skills/tough-critic/references/writing.md"
  "rules/token-efficiency.md     skills/knowledge-bank/references/token-efficiency.md"
  "rules/ongoing-development.md  skills/pull-request/references/ongoing-development.md"
)

# source directory -> bundled mirror (copied after the files above, so the mirror
# carries the freshly synced domain-language.md)
mirrors=(
  "skills/clean-code  skills/react-best-practices/references/clean-code"
  "skills/clean-code  skills/tough-critic/references/clean-code"
  "skills/web-security  skills/tough-critic/references/web-security"
)

stale=0
for pair in "${copies[@]}"; do
  read -r source copy <<<"$pair"
  if $check; then
    if ! cmp -s "$source" "$copy"; then
      echo "out of date: $copy (source: $source)"
      stale=1
    fi
  else
    mkdir -p "$(dirname "$copy")"
    cp "$source" "$copy"
  fi
done

for pair in "${mirrors[@]}"; do
  read -r source mirror <<<"$pair"
  if $check; then
    if ! diff -rq "$source" "$mirror" >/dev/null 2>&1; then
      echo "out of date: $mirror/ (source: $source/)"
      stale=1
    fi
  else
    rm -rf "$mirror"
    mkdir -p "$mirror"
    cp -R "$source/." "$mirror/"
  fi
done
exit "$stale"
