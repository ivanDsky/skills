# Finding format

Templates for `fan-out-research`: the dispatch brief and the findings file.
Subagents run fresh and may sit in a different cwd, so briefs carry absolute
paths only and stay self-contained — paste the finding template into the
brief; the child cannot read this file.

## Dispatch brief (one per unknown)

```markdown
Research brief — <NN> of <slug>
Question (verbatim): "<unknown line>"
Constraints: answer from code, docs, or primary sources only; follow every
claim to the source that owns it. If the answer is user preference, reply
BLOCKED — a preference has no primary source.
Write findings to: <abs>/.scratch/<slug>/research/<NN>-<topic>.md
Think in short notes: fact, decision, next step. Use the finding template
below exactly, in caveman voice: fragments fine, every not/never/only,
path, number and quote verbatim. Cite only sources you actually
opened — an absolute file path with line refs, or a URL. A claim without a
citation does not belong in the file.
Reply ≤5 lines, status only: DONE + the findings path, or BLOCKED + reason.
Your reply is never read as a finding; the file is the deliverable.
Do not edit any file except your findings file.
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
<finding template>
```

## Finding file template

```markdown
# <NN> — <topic> (<slug>)

## Answer
<the resolution in a few sentences, or "not answerable from available
sources" + what was tried>

## Evidence
| Claim | Source |
|---|---|
| <claim> | `<abs/path>:L12-L40` or <url> |

## Fork
<no | yes — what this answer changes in the design>
```

## Citation rules

- Primary sources only: source code, official docs, specs, first-party APIs —
  not a write-up of them.
- Every claim traces to its owner: absolute file path with line refs or a
  URL.
- Verify on disk: a finding counts only when the file exists at its absolute
  path and every citation resolves. Dead citations void the finding — the
  unknown stays open.
- One file per unknown, never a shared mega-report: a failed unknown costs
  one file, not the batch.
