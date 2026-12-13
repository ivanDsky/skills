#!/bin/sh
# Update every installed skill in one go; idempotent. Run it after `git pull` in this checkout.
#   1. omp: `npx skills add ivanDsky/skills -g -y -a '*'` installs this repo's skills from GitHub
#      main into ~/.agents/skills, new skills included (`skills update` skips skills that are not
#      installed yet while still reporting success); `npx skills update -g` then refreshes the rest
#      from their own repos. Skills this repo retired (the `gone` list) are removed from
#      ~/.agents/skills, since neither command deletes them.
#   2. omp hooks: hooks/pre/*.ts are copied to ~/.omp/agent/hooks/pre (not a symlink).
#   3. Claude Code: claude_install.py install re-copies this checkout into
#      ~/.local/share/ivandsky-skills and re-applies it to ~/.claude. Extra arguments go to it.
# SKIP_OMP=1 skips steps 1 and 2.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
repo=$(dirname "$here")
if [ "${SKIP_OMP:-0}" != 1 ]; then
  npx -y skills add ivanDsky/skills -g -y -a '*'
  npx -y skills update -g -y
  for gone in run-intake draft-spec write-tickets open-pr; do
    if [ -d "$HOME/.agents/skills/$gone" ] && [ ! -d "$repo/skills/$gone" ]; then
      rm -rf "$HOME/.agents/skills/$gone"
    fi
  done
  mkdir -p "$HOME/.omp/agent/hooks/pre"
  cp "$repo"/hooks/pre/*.ts "$HOME/.omp/agent/hooks/pre/"
fi
python3 "$here/claude_install.py" install "$@"
python3 "$here/claude_install.py" status
