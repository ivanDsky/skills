# Effort mapping

The one table: effort level → gates and knobs. `start` reads it to build the
run plan; `plan-feature`, the feature owner (`implement`) and `review-change`
read it at their own steps. *Tier → agent and model* below is the only place
model IDs appear; every other skill points here.

| effort | helper `effort` | research fan-out | goldfish lenses (`goldfish-review`, during `plan-feature`) | review tier (`review-change`) |
|---|---|---|---|---|
| fast | low | skip (only when a slice is blocked) | none | **fast**: mechanical gates only — lint, structure, the affected tests once, render matrix captures when UI changed |
| standard | medium | 1 per unknown, cap 3 | stage A: 0–2 lenses by risk, not asked; stage B only if architecture-heavy | **standard**: fast + ONE blind dual-verdict range review (Standards + Spec + design rows) over the feature range |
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
| orchestrator (the user's session: triage, `plan-feature`, `file-tickets`, check sessions, release ask) | the user opens the thread | `claude-opus-5-6`, effort `high` (`claude-fable-5-2` when the user picks it for thorough design); the agent never switches it |
| feature owner (one per feature, AFK) | `t3_thread_launch` per `lifecycle.md` § Owner launch; fallback `Agent`, `general-purpose` | `claude-opus-5-6`, effort `high` |
| backlog worker (`work-tickets` packs, AFK) | same as the owner | `claude-opus-5-6`, effort `high` |
| blind range review (standard and thorough tier, once per range) | `Agent`, `reviewer` | `model: opus`, `effort: high` |
| goldfish lens (orchestrator, during `plan-feature`; stage P in the prototype loop); `lenslp` lens | `Agent`, `goldfish`; a lens that plays a page or app → `general-purpose` (needs browser or device tools) | `goldfish`: no `model` (Sonnet); `general-purpose`: `model: sonnet`, `effort: high` |
| `deepr` angle | `Agent`, `general-purpose` | `model: sonnet`; `effort: high` for structure and diagnosis, `medium` for reading and measuring |
| `assess-teardown` architect | `Agent`, `general-purpose` | `model: fable`, `effort: high`: fix-forward vs redesign is an open question by definition |
| `open`-tier design question an owner hits | `Agent`, `general-purpose`, findings back to the owner | `model: fable`, `effort: high` |
| fan-out-research, code/repo questions; brief context gathering | `Agent`, `scout` | no `model` (Haiku) |
| fan-out-research, web/primary-source questions | `Agent`, `general-purpose` | effort `fast` → `model: haiku`; standard → `model: sonnet`, `effort: medium`; thorough → `model: sonnet`, `effort: high` |
| mechanical edits with a full spec | `Agent`, `sonic` | no `model` (Haiku) |

**Cost fallback.** Baseline spend is ~$1.1k a week (measured before
the move to Claude Code). When the user says the week is more than 50% over it
(> ~$1.65k), owners and backlog workers launch
by the plan's highest slice tier instead: `mechanical`/`standard` →
`claude-sonnet-5-6` effort `medium`; `deep` →
`claude-opus-5-6` effort `high`; `open` → `deep` plus the
`open`-tier helper above. The orchestrator and the blind range review stay
on Opus. The run plan names the fallback in one line; back to Opus owners
after one week under the line.

- Fable (`claude-fable-5-2`) runs only where this table names it.
  Any other Fable spawn is a defect: dispatch per the table instead, or ask.
- An `Agent` call without `model` runs on the agent file's model, and
  `general-purpose` on the caller's own (Opus): always pass `model` to
  `general-purpose`. `Agent` takes the short names `haiku`, `sonnet`, `opus`,
  `fable`; T3 thread tools take the full IDs.
- A project rule on models (PROFILE.md, memory, e.g. "no Sonnet for app code")
  beats this table.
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
