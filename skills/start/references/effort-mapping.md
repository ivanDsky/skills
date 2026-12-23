# Effort mapping

The one table: effort level → gates and knobs. `start` reads it to build the
run plan; `plan-feature`, the feature owner (`implement`) and `review-change`
read it at their own steps. *Tier → agent and model* below is the only place
model IDs appear; every other skill points here.

| effort | helper thinking (spawn `effort`) | research fan-out | goldfish lenses (`goldfish-review`, during `plan-feature`) | review tier (`review-change`) |
|---|---|---|---|---|
| fast | low | skip (only when a slice is blocked) | none | **fast**: mechanical gates only — lint, structure, the affected tests once, render matrix captures when UI changed |
| standard | omitted (agent default) | 1 per unknown, cap 3 | stage A: 0–2 lenses by risk, not asked; stage B only if architecture-heavy | **standard**: fast + ONE blind dual-verdict range review (Standards + Spec + design rows) over the feature range |
| thorough | high | full parallel fan-out | stage A: 0–2 lenses by risk; stage B always | **thorough**: standard + a visual lens over the render captures in the same blind review |

One rule for every delivery style, `trunk` included: the range review runs
once per feature range (`pr`/`main`: once per change) at the run's review
tier, after the last slice merged and before "ready for check" — never per
slice, never a second time before the release PR. Check-round fixes re-run
the mechanical gates and the fix-of-fix tripwire (`diagnose-bug`); the blind
review re-runs on the delta only when the fixes exceed ~150 changed lines or
touch a module the range did not. Intake gear, the one approval and slice
count rules live in `plan-feature`.

## Tier → agent and model

Two independent axes per slice: `effort:` decides gates and quality work
(table above); `tier:` decides how much judgment the work needs. Inside a
feature the owner builds every slice itself, so `tier:` no longer picks a
per-slice implementer: it picks the owner's model at launch (fallback rule
below) and the model of the backlog worker's tickets.

| tier | work |
|---|---|
| `mechanical` | fully specified edits: renames, DI/nav registration, strings/resources, gradle deps, fixtures, moving code with no behavior change, call-site migration batches |
| `standard` | ordinary feature/fix work with local decisions |
| `deep` | an open design for a new module or boundary, concurrency, or a state machine |
| `open` | a big open question the spec left open on purpose (competing architectures, no prior art, the choice reshapes several modules), or a `deep` attempt failed twice |

Who runs on what:

| role | launch | model |
|---|---|---|
| orchestrator (the user's session: triage, `plan-feature`, `file-tickets`, check sessions, release ask) | Paseo "Omp Dev" profile | `anthropic/claude-opus-5-6` (`anthropic/claude-fable-5-2` when the user launches it for thorough design); the agent never switches it |
| feature owner (one per feature, AFK) | Paseo agent per `lifecycle.md` § Owner launch; fallback `agent: task` | `anthropic/claude-opus-5-6`, thinking `high` |
| backlog worker (`work-tickets` packs, AFK) | same as the owner | `anthropic/claude-opus-5-6`, thinking `high` |
| ask agent (`ask-agent`, one per project) | `ask_queue.py start --provider omp/anthropic/claude-sonnet-5-6 --thinking medium` | `anthropic/claude-sonnet-5-6`, thinking `medium` |
| blind range review (standard and thorough tier, once per range) | `agent: reviewer` | `anthropic/claude-opus-5-6:high`, spawn `effort: hi` |
| goldfish lens (orchestrator, during `plan-feature`; stage P in the prototype loop); `lenslp` lens | `agent: reviewer`; a lens that plays a page or app → `agent: task`, `hi` (needs browser or device tools) | no `model` (Sonnet) |
| `deepr` angle | `agent: task` | no `model`; `hi` for structure and diagnosis, omitted for reading and measuring |
| `assess-teardown` architect | `agent: task` | `anthropic/claude-fable-5-2:high`, `hi`: fix-forward vs redesign is an open question by definition |
| `open`-tier design question an owner hits | `agent: task`, findings back to the owner | `anthropic/claude-fable-5-2:high`, `hi` |
| fan-out-research, code/repo questions; brief context gathering | `agent: scout` | no `model` (harness-pinned Haiku) |
| fan-out-research, web/primary-source questions | `agent: task` | effort `fast` → `anthropic/claude-haiku-5-5:low`, spawn `effort: lo`; standard → no `model`, omit `effort`; thorough → no `model`, `hi` |
| `skill-doctor` session grader | `agent: task` or a stateless completion | `anthropic/claude-sonnet-5-6:high`; `anthropic/claude-opus-5-6:high` when most of the graded session's own turns ran on Sonnet, so the grader is not the model under test |

**Cost fallback.** Baseline spend is ~$1.1k a week (bots era, week 0 of
the weekly `skill-doctor` yardstick). When the last weekly yardstick shows
spend more than 50% over it (> ~$1.65k), owners and backlog workers launch
by the plan's highest slice tier instead: `mechanical`/`standard` →
`anthropic/claude-sonnet-5-6` thinking `medium`; `deep` →
`anthropic/claude-opus-5-6` thinking `high`; `open` → `deep` plus the
`open`-tier helper above. The orchestrator and the blind range review stay
on Opus. The run plan names the fallback in one line; back to Opus owners
after one week under the line.

- Fable (`anthropic/claude-fable-5-2`) runs only where this table names it.
  Any other Fable spawn is a defect: dispatch per the table instead, or ask.
- Never pass `model` to `scout` or `sonic`: the harness pins them to Haiku,
  and a per-call `model` on a pinned agent is a preflight conflict error.
- Spawn `effort` is `lo`, omitted or `hi`. Never pass `med`: measured
  2026-11-07, `med` ran at high thinking, same as `hi`; omitting it keeps
  the agent's default. Never request above `hi`.
- A live omp `task` subagent's model cannot be switched to an arbitrary
  model ID after spawn (only to a permitted agent kind): pass `model` in
  the spawn itself.
- Escalation (pay only on failure): a Sonnet owner (cost fallback) that
  fails a slice's DoD after one fix round, or reports the same blocker
  twice, is relaunched on Opus from its `resume.md`; an Opus attempt that
  fails twice on the same design question dispatches the `open`-tier
  helper. Ledger: `Ruling: escalated <from>→<to> — <why> — <cost if wrong>`.
  Never escalate pre-emptively.

## Rules

- **The orchestrator plans, routes and asks; it never builds a feature.**
  Owners build; the orchestrator never reads files to build a brief that a
  `scout` could gather.
- **Per-slice effort is the rule; run-wide effort is the default.** Every
  slice gets its own effort level, chosen in `plan-feature` from its shape:
  - `thorough` only for big-view work: architecture, new module design,
    cross-cutting refactors, planning, irreversible or data-loss-risk changes.
  - `standard` for ordinary feature slices.
  - `fast` for contained fixes, config, copy, single-file changes, quick tasks.
  The range review runs at the highest effort among the range's slices.
- Downgrade note: a slice below the run default says so in one line of the
  plan's checklist ("S3 fast: single-file fix"); if a different level would
  clearly speed things up, the orchestrator asks instead of deciding.
- Per-session override (`/start fast|standard|thorough`) wins for the run
  default; per-slice effort overrides the run default unless the user set the
  override explicitly.
- A prototype flag caps gates at the fast tier at any effort.
- Tests: the owner runs touched-module tests per slice (`tdd`); the lane runs
  the PROFILE `affected-check:` per merge; `review-change` runs the affected
  tests once over the range; main's post-merge check (`ship-to-trunk`
  `main-check`) runs the full suite. Policy home: `tdd`.
- Review-site publish: `thorough` defaults to yes; fast/standard follow the
  run's decision (PROFILE `Review site publish:` or the session answer in
  start's plan). An explicit user no always wins.
