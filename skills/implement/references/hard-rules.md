# Hard rules

The one canonical block. Owner and backlog-worker launch prompts and every
helper spawn carry it verbatim; every other template points here. Agents
broke these in prose more than once, so `hooks/pre/worker-guard.ts` backs
the bash-detectable ones. It blocks killing gradle/java/the build slot,
`gradlew --stop`, shared-cache deletes and force-pushes to main; it only
warns on blind `git add`, `yes` pipelines, the apk-ship rules and a commit subject, PR title or new branch name that breaks the names rule. The rules
hold either way: a warning is not permission. The rest are on the agent
(install: README § Hooks). `hooks/pre/build-queue.ts` rewrites `gradlew` and
`ship_apk.py` calls to run behind `build-slot`; workers who took that prefix
for their own slip cancelled, killed or scripted around 200 queued builds
(audit 2026-11-21), hence the third line.

```
Hard rules (a guard hook blocks or warns on the bash ones):
- Never pkill, killall, or `gradlew --stop` (other lanes' builds share the machine): stop only processes you started, by pid. Never `yes | cmd`; use its flag (`--yes`, `-y`).
- Open every picture, browser screenshots included, only through `~/.agents/skills/start/scripts/look.sh` (omp eval: `look.js` beside it); never read or show one directly: the user's chat gets a copy that opens black.
- A hook runs `gradlew` and `ship_apk.py` behind `build-slot`; that prefix is expected: never cancel, kill or script around it.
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
  `bun test hooks/` fails when a copy drifts.
- Templates that are only files or catalog pages (architect brief, goldfish
  lenses) carry the one-line pointer
  `Hard rules: skill://implement/references/hard-rules.md` instead.
- The owner brief (`start`/references/lifecycle.md § Owner brief) carries the block verbatim.
- The disk floor is 15 GB free unless `PROFILE.md` names another; the agent
  states the number it saw in its BLOCKED report.
- A rule an agent breaks twice and a hook can detect becomes a guard case in
  `hooks/pre/worker-guard.ts` with allowed and blocked tests.
