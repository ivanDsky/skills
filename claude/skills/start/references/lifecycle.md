# Lifecycle: orchestrator, owners, backlog worker

Read when a plan is frozen and needs an owner, when an owner or backlog
worker reports back, when check feedback must reach an owner, when a long
run needs an AFK launch, or when the orchestrator session has been compacted
a third time.

Why: fold work into one context by default; split only for context bloat,
throwaway parallel work or a tool conflict, never by role. A feature owner
keeps the whole feature in one head, so there is no handoff between a
planner, a dispatcher, an implementer and a reviewer. The user talks to one
session only.

## Roles

- **Orchestrator**: the user's session (Claude Code in T3 Code, Opus). Triage,
  `plan-feature`, prototype loop, goldfish lenses, `file-tickets`, check
  sessions (`user-check`), the release question, every ask, every approval.
  Only the orchestrator talks to the user (start § Waiting on the user).
  It never builds a feature slice itself.
- **Feature owner**: one agent per frozen plan, its own worktree, AFK. Builds
  `plan.md`'s checklist in order in one context (`implement`), lands each
  dark slice through the lane, dispatches the one blind range review,
  reports `ready for check`. At most 2 at once.
- **Backlog worker**: one agent, AFK, drains bug packs (`work-tickets`).
  At most 1 at once.
- **Helpers** (owner or worker spawns, fresh context): `scout`/research
  (`fan-out-research`), the blind range review (`review-change`), the
  teardown architect (`assess-teardown`), one `open`-tier design question
  (`effort-mapping.md`). Nothing else spawns.
- Quick task, quick prototype, bug diagnosis, no plan: the orchestrator runs
  it directly, no owner.

Models and tiers: effort-mapping.md § Tier → agent and model.

## Owner launch

Preferred, in T3 Code (the `t3_*` tools; load them with ToolSearch when they
are deferred):

1. `t3_thread_launch` with
   - `title`: `[owner #<issue>] <slug>` (backlog worker: `[backlog] <filter>`);
   - `message`: § Owner brief, filled in;
   - `workspaceStrategy`: `worktree` with `baseRef: origin/main` and
     `startFromOrigin: true`; an owner that takes over a worktree that exists
     gets `existing_worktree` with its `worktreePath`;
   - `modelSelection`: effort-mapping.md § Tier → agent and model;
   - `runtimeMode`: `full-access` (it cannot exceed this thread's own mode);
     in a lower mode an AFK owner stops at the first permission question;
   - `clientRequestId`: `<slug>-owner-<n>`, so a retry starts no second one;
   - `notifyOnCompletion: true`: wakes this thread once, when the owner's
     first run ends.
2. Write the thread id into `.scratch/<slug>/resume.md`.
3. Later messages go through `t3_thread_send`: `auto` for normal ones,
   `queue` to wait for the end of the turn, `steer` to correct a running
   owner. It is refused while the owner waits on a question; look at that
   with `t3_pending_request`.

Read the schema of a tool before its first call; where it differs from this
list, the schema wins.

Fallback outside T3 Code: one `Agent` call (`general-purpose`, isolation
`worktree`, in the background) with the same brief; later messages via
`SendMessage`. Never launch a third owner or a second backlog worker: queue
the plan and say so in the next user message.

The owner runs on Opus thinking high; under the cost fallback its model
comes from the plan's highest slice tier (effort-mapping.md § Tier → agent
and model). There is no per-slice dispatch.

## Owner brief

Paste into the launch prompt, filled in:

```
Owner for <slug>. Plan (frozen, binding): <abs>/.scratch/<slug>/plan.md
Paths (main checkout, absolute): resume <abs>/.scratch/<slug>/resume.md; decisions <abs>/.scratch/<slug>/decisions.md; ledger <abs>/.scratch/<slug>/ledger.md; renders <abs>/.scratch/<slug>/renders/
Read first: resume.md if it exists; the plan; `grep '^Decision:'` on the ledger; PROFILE.md.
Method: ~/.claude/skills/implement/SKILL.md (your whole loop). You are AFK: never ask the user, never post chat.
Open decision: reversible → default + Q entry; irreversible or never-list → P entry, other work continues
(lifecycle.md § AFK rules). Keep going until the checklist is done or every remaining slice is parked.
<hard-rules block, verbatim>
Orchestrator thread: <id>. From the second report on, also send the report there with `t3_thread_send`.
Done: reply ≤10 lines: `ready for check` | `blocked`; slices landed (PR numbers); the decisions-log summary
(Q and P ids, one line each); device-only items; next. Overwrite resume.md before replying.
<voice line from start § Voice>
```

The block is ~/.claude/skills/implement/references/hard-rules.md. A backlog worker's
brief is the same with `work-tickets` as the method and the claim filter in
place of the plan.

## AFK rules

An owner or backlog worker launched by the orchestrator never calls the ask
tool and never posts chat. For each question that comes up, first match
wins:

1. The plan, a `Decision:` line, PROFILE or the ledger answers it → apply
   it; no entry.
2. Reversible with a sane default → `Qn` entry in `decisions.md`, ledger
   `assumed: Qn — <default>`, then keep going. The dependent work lands in
   its own commit (or PR) tagged `Qn`, so a "no" later reverts only that.
3. Irreversible, on the never list (release, flag flip, production deploy,
   anything public, data deletion, force-push to `main`, money, live
   changes per `ship-to-trunk` § Merge authority) or outside the plan's
   envelope → `Pn` park entry. That slice stops; every other slice that
   does not depend on it continues.

Further rules: every slice lands in the lane or is parked; all slices
parked → report `blocked` at once. A slice failing two fix rounds →
`assess-teardown`; an unresolved verdict parks it as a Pn. Main red → fix
first (`ship-to-trunk`). A message from the orchestrator that carries a
user's answer is persisted as a `Decision:` line first; a "no" to Qn
reverts and redoes the Qn work before anything else. Run directly by the
user in their own session (no orchestrator), the skill's own ask rules
stand instead.

## decisions.md

`.scratch/<slug>/decisions.md`, in the MAIN checkout, append-only, plain
prose (it reaches the user):

```
## Q3 — <question in one line>
Options: <A | B | C>
Default taken: <B> — <why, one clause>
Depends on: <slice ids, commits tagged Q3>
Cost to undo: <what a "no" reverts and redoes>
Status: open | confirmed | reverted (<date>)

## P1 — <what needs the user>
Why parked: <irreversible | never-list item | outside envelope>
Blocked: <slices and what waits>
On yes: <what runs>
Status: parked | released (<date>)
```

Ids never repeat inside a feature. The orchestrator turns open Q and P
entries into the check form (`user-check`): `Qn no` reverts the tagged work,
`Pn yes` releases the parked slice.

## Resume file

`.scratch/<slug>/resume.md` is overwritten by the owner at each slice or
milestone boundary, before compaction-heavy work (a long review fix round, a
large capture run) and before reporting. A fresh owner session per
milestone resumes from it. Format:

```
# Resume — <slug> — after <slice|milestone> — <date>
Ledger: .scratch/<slug>/ledger.md (ledger wins over the copies below)
Plan: <path>. Contract: <path> | none. Decisions log: <path>. Issue: #<n>
## Decisions
<every live Decision: line, verbatim, latest per scope>
## Checklist
<S<n> title — done (PR #<n> @ <sha7>) | in flight: <branch, worktree> | parked P<n> | open>
## Waiting
<background jobs (merge lane, main health), reviews in flight, open Q/P>
## Next
Next: <slice or step> — first step: <one line> — done when: <checkable>
Resume: orchestrator launches a fresh owner (lifecycle.md § Owner launch) with this file as its first read;
fresh orchestrator: new thread, then "Resume <slug> from .scratch/<slug>/resume.md".
```

The orchestrator writes it at plan freeze (checklist all open) and before an
orchestrator rollover. History lives in the ledger.

## Check feedback relay

An owner reporting `ready for check` is followed by a check session
(`user-check`: one APK from `main`, one form). The user's replies go to
the SAME owner, verbatim: the orchestrator pastes the user's words with
their F-ids and the Q/P answers, adds nothing and summarizes nothing, via
`t3_thread_send` (outside T3 Code: `SendMessage`). A finished owner thread
wakes with its transcript; a lost one is replaced by a fresh
owner started from resume.md plus the pasted feedback. The owner fixes the
feedback itself (no fast-fix worker), runs the mechanical gates and the
fix-of-fix tripwire, and reports again. The orchestrator then asks the
release question.

## Orchestrator rollover

The third compaction of the orchestrator session (not at night: `overnight` § 2) → at the next boundary
(owner report in, or plan freeze), update the resume file, then end the turn
with `blocked on you: fresh session — open a new thread in this project and
send "Resume <slug> from .scratch/<slug>/resume.md"`. Once per boundary at
most. A session whose first ask names a resume file reads
it, `grep '^Decision:'` the ledger, and continues at its `Next:` line; no
re-triage, no planning. The owners keep running meanwhile; the new session
finds them by title with `t3_thread_list`. It becomes their contact: tell each
owner once with `t3_thread_send` that reports now go to this thread.

## Thread conventions

Titles carry the role: `[owner #42] <slug>`, `[backlog] <filter>`. An owner's
report is its last message: read it with `t3_thread_read` when it wakes you,
never poll. Helpers run inside their owner through the `Agent` tool and do
not show up as threads. A thread the user should be able to open and steer is
a `t3_thread_launch`; a bounded piece of work whose result comes back here is
an `Agent` call.

## Harness facts

- Subagents cannot ask the user. An owner thread could, but the user would
  have to find that thread, so owners put questions in their log or report.
- `notifyOnCompletion` fires once, for the first run. For later rounds the
  owner brief's `Done:` line applies: the owner sends its report itself with
  `t3_thread_send` to the orchestrator's thread, named in the brief.
- Background shells started in a turn: `t3_background_wait` keeps the thread
  working until they finish.
- After a compaction only the start of each used skill comes back. Read the
  running skill, `resume.md` and the `Decision:` lines again before going on.
- The agent does not switch its own session's model: that is the user's
  choice in the composer.
