#!/bin/sh
# Update the skills and hooks of omp, which Paseo runs. Run it after `git pull`; idempotent.
# Never touches Claude Code (~/.claude): that is scripts/update_claude.py.
#   1. `npx skills add ivanDsky/skills` installs this repo's skills from GitHub main into
#      ~/.agents/skills, new skills included (`skills update` skips skills that are not installed
#      yet while still reporting success). `-a universal` keeps it to that directory; `-a '*'`
#      would link every skill into ~/.claude/skills too.
#   2. `npx skills update -g` refreshes the skills of other repos.
#   3. Skills this repo retired (the `gone` list) are removed; neither command deletes them.
#   4. hooks/pre/*.ts are copied to ~/.omp/agent/hooks/pre (not a symlink).
# It stops before changing anything when an installed skill of this repo holds an edit that is
# not on GitHub main: step 1 would erase it.
set -eu
repo=$(dirname "$(cd "$(dirname "$0")" && pwd)")
installed="$HOME/.agents/skills"

git -C "$repo" fetch -q origin main
known=$(mktemp)
trap 'rm -f "$known"' EXIT
git -C "$repo" rev-list --objects origin/main -- skills | cut -d' ' -f1 | sort -u > "$known"
edited=$(git -C "$repo" ls-tree --name-only origin/main:skills | while read -r name; do
  [ -d "$installed/$name" ] || continue
  find "$installed/$name" \( -name __pycache__ -o -name .pytest_cache \) -prune -o -type f ! -name .DS_Store -print
done | while read -r file; do
  grep -qxF "$(git hash-object --no-filters "$file")" "$known" || echo "  $file"
done)
if [ -n "$edited" ]; then
  echo "Nothing changed. These installed files hold edits that are not on GitHub main:"
  echo "$edited"
  echo "Move them into this repo and merge, or delete the files, then run this again."
  exit 1
fi

npx -y skills add ivanDsky/skills -g -y -a universal
npx -y skills update -g -y
for gone in run-intake draft-spec write-tickets open-pr; do
  if [ -d "$installed/$gone" ] && [ ! -d "$repo/skills/$gone" ]; then
    rm -rf "${installed:?}/$gone"
  fi
done
mkdir -p "$HOME/.omp/agent/hooks/pre"
cp "$repo"/hooks/pre/*.ts "$HOME/.omp/agent/hooks/pre/"
