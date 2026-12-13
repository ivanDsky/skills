# Helper briefs and ledger lines

The owner builds in its own context; it spawns only helpers. Every helper
prompt carries one line on where it fits, the brief or output path, the
report contract, the voice line from `start` § Voice (short-note thinking,
caveman report) and the hard-rules block below, pasted verbatim. Never paste
session history.

## Research helper (`fan-out-research`)

Brief and findings templates: `fan-out-research`/references/finding-format.md
(carries the block itself). Agent and model: `start`/references/
effort-mapping.md § Tier → agent and model (research row): `scout` for code
questions, `task` for web or primary sources.

## Teardown architect (`assess-teardown`)

Brief, verdict and memo templates: `assess-teardown`/references/
architect-brief.md. Fresh context, effort high, verdict file at an absolute
path.

## Blind range review (`review-change`)

Prompt and verdict format: `review-change`/references/review-prompts.md.
The helper gets the plan path, the range (`<base>..<head>`), the renders
directory and the block below; no chat history.

### Hard-rules block

Canonical copy: [hard-rules.md](hard-rules.md). Paste exactly this:

```
Hard rules (a guard hook blocks or warns on the bash ones):
- Never pkill, killall, or `gradlew --stop`; other lanes' builds share the machine.
- Never pipe `yes` into a command (`yes | cmd`); use its non-interactive flag (`--yes`, `-y`), and stop only processes you started, by pid.
- A hook runs `gradlew` and `ship_apk.py` behind `build-slot`; that prefix is expected: never cancel, kill or script around it.
- Write only inside your worktree, plus the .scratch/<slug>/ paths your brief names.
- Stage explicit paths; never `git add -A`, `git add .` or `--all`.
- Never delete caches (~/.gradle, ~/Library, ~/.android); run `df -h ~` before a build; under 15 GB free means BLOCKED.
- Land a slice only through `merge_lane.py` (owners and backlog workers); never `gh pr merge` by hand, never force-push. Helpers never merge.
- Never call the ask tool (`AskUserQuestion`); owners log open questions in decisions.md (Qn default taken, Pn parked) and keep going, helpers put them in the report.
```

## Ledger lines (`.scratch/<slug>/ledger.md`, append-only)

- Slice close: `slice: S<n> PR #<n> merged @ <sha7> (evidence <path>)`;
  `ship-to-trunk` adds its own `flag:` and `live:` lines.
- Deviation: `Ruling: <what> — <why> — <cost if wrong>`
- Default taken: `assumed: Qn — <default>` (details in decisions.md)
- Root cause before a fix-of-fix: `root-cause: <slice> — <cause>`
- Deferred finding: `deferred: <concern> (mirrors review.md ## Deferred)`
