# Hard rules

The one canonical block. Owner and backlog-worker launch prompts and every
helper spawn carry it verbatim; every other template points here. Agents
broke these in prose more than once, and in Claude Code no hook blocks them:
before a command that kills, deletes, pushes, stages or builds, check it
against this list.

```
Hard rules (no hook backs them; keeping them is on you):
- Never pkill, killall, or `gradlew --stop` (other lanes' builds share the machine): stop only processes you started, by pid. Never `yes | cmd`; use its flag (`--yes`, `-y`).
- Gradle always as `~/.local/bin/build-slot ./gradlew …`, and `~/.local/bin/build-slot python3 …/ship_apk.py …`; nothing adds the prefix for you. It queues builds, so a wait is normal: never cancel, kill or script around it, and never nest it.
- Write only inside your worktree, plus the .scratch/<slug>/ paths your brief names.
- Stage explicit paths; never `git add -A`, `git add .` or `--all`.
- Never delete caches (~/.gradle, ~/Library, ~/.android); run `df -h ~` before a build; under 15 GB free means BLOCKED.
- Land a slice only through `merge_lane.py` (owners and backlog workers); never `gh pr merge` by hand, never force-push. Helpers never merge.
- Never call the ask tool (`AskUserQuestion`); owners log open questions in decisions.md (Qn default taken, Pn parked) and keep going, helpers put them in the report.
- Names: commit subject = PR title = `type(module): what changed` (type feat|fix|refactor|build|test|docs|chore; module = the code area, never a feedback or review id; imperative, lowercase after the colon, no trailing period, ≤72 chars); ids go in a body trailer `Refs: uc2-F11, review-F4, #2`; branch `<type>/<feature>-<short>`, no numbers.
```

## Maintaining it

- Change the block here first, then paste the same text into each template
  that is sent as a spawn prompt: `dispatch.md` (research and teardown helpers),
  `prototype`/references/page-brief.md, `fan-out-research`/references/finding-format.md.
  The four copies stay identical.
- Templates that are only files or catalog pages (architect brief, goldfish
  lenses) carry the one-line pointer
  `Hard rules: ~/.claude/skills/implement/references/hard-rules.md` instead.
- The owner brief (`start`/references/lifecycle.md § Owner brief) carries the block verbatim.
- The disk floor is 15 GB free unless `PROFILE.md` names another; the agent
  states the number it saw in its BLOCKED report.
