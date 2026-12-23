---
name: start
description: >-
  Triage an ask (quick task / prototype / feature / bug / unmapped codebase)
  and print the run plan — stages x effort level x HITL/AFK gates — then fire
  the matching chain: this session plans with the user, a feature owner
  builds AFK. Use when the user says /start or /build, when work starts in a
  project that has PROFILE.md, when an ask needs classifying and routing
  to the right flow, or when the user is only discussing or musing.
interaction: mixed
requires: []
---

> **TL;DR** Triages an ask — quick task, prototype, feature, bug, unmapped codebase — prints the run plan, and fires the matching chain: this session orchestrates and asks, feature owners build AFK; use on /start.
> **Related**: skill://init-profile (prerequisite setup), skill://plan-feature (feature planning: one question batch, one approval), skill://map-codebase (unmapped triage), skill://goldfish-review (blind lenses during planning), skill://implement (the feature owner's build loop), skill://review-change (one blind range review), skill://user-check (the check session), skill://deliver (build, deploy, PR), skill://ship-to-trunk (delivery = trunk: dark slices, merge authority, release PR), skill://structure-checks (Konsist/detekt or ESLint/dependency-cruiser structure evidence), skill://prototype (quick one-page prototypes and the prototype loop), skill://deepr (deep research on an open question), skill://lenslp (blind lens rounds with fixes before the user sees it), skill://paseo (owner launch tools), skill://caveman (external: terse voice for chat, briefs, reports, ledgers)

# Start

Classify the ask, read project state, print the run plan, fire the chain.
One run = one classification; the chain skills own everything after the plan.
Setup is part of this run: an unset project gets configured here, inside the
first `/start` — never via a separate command the user had to remember.

## Topology

The user talks to one session: this one, the **orchestrator** (omp in Paseo,
launched through the "Omp Dev" profile, Opus). It triages, plans with the
user (`plan-feature`, the prototype loop, goldfish lenses), files feedback
(`file-tickets`), runs check sessions (`user-check`) and asks the release
question. It never builds a feature itself.

Each frozen plan goes to one **feature owner**: an AFK agent in its own
worktree that builds the plan's checklist in order in one context, lands its
own dark slices through the lane, runs the one blind range review and reports
`ready for check`. At most **2 owners and 1 backlog worker** (`work-tickets`
packs) run at once. Owners and workers never ask the user: an open decision
takes a default into `.scratch/<slug>/decisions.md` and comes back in the
check session; check feedback goes back to the same owner word for word.
Inside a feature, subagents run only for scout/research, the blind range
review and the teardown architect; parallelism runs across features, not
inside one. Launch, brief, AFK rules, decisions log, resume file, feedback
relay, board labels: [Lifecycle](references/lifecycle.md).

## Policy homes

Every cross-cutting policy lives in one file; every other skill links to it
in one line and never restates it.

| Policy | Home |
|---|---|
| Voice | this file § Voice |
| Asks, digests, consent ledger | this file § Waiting on the user |
| Question queue, the one agent that opens forms | `ask-agent` |
| Pictures: opening one (hard rule: only through `scripts/look.sh`), showing one in a reply | [Pictures in chat](references/chat-images.md) |
| AFK defaults, decisions log, owner launch, board labels | [Lifecycle](references/lifecycle.md) |
| Model routing, effort, review tiers | [Effort mapping](references/effort-mapping.md) |
| Merge authority (what an agent merges, what the user approves) | `ship-to-trunk` § Merge authority |
| Emulator-minimal, evidence ladder, fix-of-fix tripwire | `diagnose-bug` |
| Test policy: what to test, data-shape table tests, flake quarantine, no tracked goldens | `tdd` |
| Render matrix (review captures) | `review-change`/references/render-matrix.md |
| Build identity (versionCode, versionName, APK name) | `deliver` |
| Evidence (DoD + Evidence per slice) | `plan-feature` |
| Hard rules for every agent | `implement`/references/hard-rules.md |

## Voice (every chain skill)

Text that only the user reads in chat, or only agents read, uses the
caveman voice (`skill://caveman`, installed from JuliusBrussee/caveman):
chat replies and status lines, owner briefs and helper prompts, owner,
worker, scout and reviewer reports, the ledger, findings files (`review.md`,
`decisions.md`, research findings). Not installed → the floor: answer
first; no greeting, hedging, recap or closer; fragments fine, but every
not/never/no/only stays; code, paths, numbers and errors verbatim; ≤20
words per sentence. Every brief and spawn prompt carries one voice line —
"think in short notes: fact, decision, next step; report and reply in
caveman voice; values, paths, errors verbatim; never ask the user — log
the question in decisions.md (lifecycle.md § AFK rules) or report it" —
because agents do not inherit the session's mode and only the orchestrator
talks to the user. Plain full sentences instead: questions to the user (ask
tool), security or irreversible-action warnings, and anything persisted for
humans — code, comments, commits, PR bodies, plans, tickets, check docs,
`REPORT.md`. The thinking half is best effort; the real thinking budget is
the spawn `effort` (references/effort-mapping.md).

## Waiting on the user (every chain skill)

This rule binds the orchestrator — the top-level agent in the user's
session. Owners, workers and helpers never talk to the user: they never call
the ask tool; owners and workers log open decisions (lifecycle.md § AFK
rules), helpers report BLOCKED or NEEDS_CONTEXT to whoever spawned them.

**Ask agent running** (`skill://ask-agent`; the orchestrator starts it before
its first owner or worker launch in Paseo) → no agent but that one opens a
form, and a hook blocks the attempt. Wherever a chain skill says "ask tool",
"one form" or "ask the user", put it on the queue instead (`ask_queue.py
add`), keep working on what does not depend on it, and act on the answer
when it arrives as a message. Digests, summaries and documents the user
needs go the same way, as notes. The rules below still decide what is asked
and what never counts as a yes.

The user gets a notification only when the orchestrator calls the harness's
ask tool (`ask`, `AskUserQuestion` or equivalent); a chat message that ends
the turn reaches nobody. So every point where the run needs the user ends in
one ask-tool call, never in chat text: a question or decision; an approval
(a PR only the user may merge, a destructive or public action, a downgrade
of review rigor); the plan approval; a hands-on step (`user-check`'s check
form, recording the phone, a console log); a parked `P` entry only the user
can clear.

- The context goes inside the form (digest, verify steps, PR link, options);
  the chat reply holds no second copy. Every form follows
  references/ask-forms.md (text only, size caps, standard named, "idk"
  answers, interrupted asks); a diagram goes in a served page linked from it.
- Visual context (a prototype, design options, drawings, screenshots, a
  review page) reaches the user only as a served, checked URL — they are on
  a tablet or phone (`prototype` § 3 Serve, before the ask). Exception: a few
  still pictures only to look at, as `VP8X` WebP, in the final message of the
  turn (references/chat-images.md).
- Read PROFILE.md `## Consent ledger` before every ask: what it
  pre-approves is done, not asked. The user delegates a class of asks ("do
  it yourself", "deploy it yourself", "you pick") → append it as a
  `pre-approved:` line the same turn and name it in the next status.
  Never pre-approvable, however delegated: the release (flags on and
  removed, version bump; only an explicit Yes to "Release <X.Y.Z>?" counts) or any flag
  flip, a production deploy, data deletion, anything public.
- Approvals for several PRs share one form; a question that blocks nothing
  waits for the next checkpoint form instead of its own ask.
- Reversible decision with a recommended default → preselect it. An answer
  that comes back as the untouched default (the harness submits preselected
  values on timeout) is taken: ledger `assumed: <decision> — default` and
  keep going; the next milestone digest lists every assumption so the user
  overturns them in one place.
- Approvals and irreversible actions never preselect the approving option:
  an omitted or unchecked answer means not approved, so the run keeps
  waiting or asks again once — it never acts on silence — and every lane
  that does not depend on the answer keeps moving.
- Progress reaches the user once per milestone — plan frozen and owner
  launched, ready for check, shipped — as one digest of ≤10 lines: what
  landed, `assumed:` lines and decisions-log entries since the last digest,
  what is next. A milestone that needs an answer puts the digest in its form
  instead. No chat per merge, slice or verdict: between milestones the
  ledger, `decisions.md` and the Paseo board hold the state, and a turn that
  ends with nothing new for the user is the status line alone.
- Harness without an ask tool → one plain message whose last line is the
  question (`plan-feature` fallback).
- Every chat message that ends a turn closes with one line:
  `blocked on you: <what>` or `not blocked: <next step>`.
- User rules and corrections → § Decisions and waiting.

## Decisions and waiting (orchestrator)

Compaction drops what the user said (one audited run restated a scope rule
three times), so user statements persist the same turn, before acting:

- A rule, preference, scope ruling or correction scoped to this run → one
  append-only ledger line, `Decision: <scope> — <rule>`
  (`Decision: friends mode — leaderboards rank among friends only; global
  untouched`). A correction appends a new line ending `(supersedes <old>)`;
  the latest line per scope wins. `Ruling:` lines stay the agent's calls.
- Project-wide → PROFILE.md, never the ledger: standing facts to
  `## Environment facts`, delegated asks to `## Consent ledger`, a visual
  rejection to one `## Taste rules` line phrased as the rule (`no large
  empty space below content`). UI briefs and visual reviewers get the whole
  `## Taste rules` section pasted.
- After every compaction or resume, `grep '^Decision:'
  .scratch/<slug>/ledger.md` first; an owner brief carries every
  `Decision:` line of its feature verbatim, and a `Decision:` made while the
  owner runs reaches it through the feedback relay (lifecycle.md).
- Never poll owners, CI or PRs (`gh run watch`, `sleep` loops, status
  reads): owners report when done and the `merge_lane.py wait` and
  `main_health.py watch` background jobs push their result lines. Idle →
  harness wait.

## Read first

Triage 0a → skip this list, `init-profile` included.

1. `PROFILE.md` (care-axes, effort level, deploy targets, testing style,
   debug flag). Missing file → run `init-profile` first (one batch →
   PROFILE.md + `.scratch/` seed + the "/start" entry line), then re-triage
   the original ask.
2. `docs/agents/AGENTS.md` when present — project-local overrides. A missing
   file is normal; defaults hold.
3. Backlog: PROFILE `## Tracker`, then `backlog.py list --frontier` and the
   tickets claimed by this worktree (`work-tickets`/references/backlog.md).
4. Running owners and workers: the Paseo board (`skills.role` labels) and
   `.scratch/*/resume.md`.
5. A missing PROFILE.md section → ask once, write the answer back, move on.

## Triage — first match wins, in this order

**Discussion** — the user muses, asks "what if" or says they are only
talking → no class fires. Nothing becomes a plan, ticket, prototype or build
until a form confirms it; log it `Discussion (not plan): <topic> — <their
words>`. Their statements stay open to correction: push back with a
reference (the app or platform default that does it differently); on "idk"
propose the standard with the reason (ask-forms.md § Answers). After each
confirmed decision batch run `goldfish-review` stage B before any prototype.

**Overnight wrapper** — the user hands a big chunk off for an unattended
session ("overnight", "while I sleep", "check it in the morning") →
`overnight` wraps whatever class the list below picks: its grill replaces
the question batch, its night brief replaces the plan approval, owners run
in their normal AFK mode, and its morning check is a `user-check` session.

0a. **Named loop or research** — "deepr" or "deep research" → `deepr`;
   "lenslp", "lens loop" or "iterate with lenses" → `lenslp`. The name wins
   over Discussion and every class below, whatever the size. Runs by itself in this session:
   no PROFILE.md, plan or owner. `lenslp` includes its own fixes; a `deepr`
   result comes back through this list only when the user wants it built.
   `lenslp` through the night → `overnight`, with its grill.
0. **Backlog session** — the ask is feedback, bugs or ideas to file for
   later, or a request to check what merged → `file-tickets`. The ask is
   to pick up backlog work ("pick up tickets in leaderboard", "take #42")
   → `work-tickets`, in this session, or launched as the AFK backlog worker
   when the user hands it off (lifecycle.md § Owner launch). Nothing else
   fires.
1. **Quick task** — ALL true: ≤3 files touched, no new public interface, no
   irreversible op, no deploy → this session codes it (ponytail) →
   `user-check` (build or demo, one form) → on OK `review-change` at the
   fast tier (mechanical gates, the affected tests once) → land. No plan, no
   owner; the reply ends with `skipped:` and `residual risk:` lines.
1b. **Bug report or one-shot fix** — broken behavior (crash, glitch, wrong
   result), or one contained change with no design question → one backlog
   ticket, never the feature chain. Bug: `diagnose-bug` gathers evidence
   first, and its diagnosis becomes the ticket's brief (filed as in
   `file-tickets` § 2). Then `work-tickets --ids <id>` lands it here as one
   PR. "File it" or "later" → stop after filing; the backlog worker picks
   it up.
2. **Unmapped codebase** — chain work ahead + no orientation artifacts →
   run `map-codebase`, fill PROFILE.md care-axes from the map, re-triage.
3. **Prototype** — user flag ("prototype", "quick sketch", "just a demo",
   "show me options") or the ask is really a question ("would X work?").
   Two sizes:
   - **Quick** (default) — one question answerable on a page, nothing real
     touched → `prototype` directly: one throwaway page per task, no plan,
     no owner.
   - **Big** — needs real app code or persisted data, spans modules, or is
     meant to ship → feature chain + prototype flag: fast-tier gates, DoD =
     question answered or demoable, the last slice carries
     `deploy: main | standalone | none`.
   Close call → quick; its answer decides whether the big one is worth it.
4. **Feature** — default → the feature chain:
   1. `plan-feature` (this session): prior art, one question batch, the
      prototype loop when the redesign check fires, goldfish lenses, then
      ONE approval of the digest, assumptions and checklist → frozen
      `.scratch/<slug>/plan.md` + one tracker issue.
   2. Owner handoff (lifecycle.md § Owner launch): one AFK owner per plan,
      its own worktree.
   3. `implement` (owner): the checklist in order in one context, TDD,
      render matrix captures for UI, each dark slice landed through the
      lane (`ship-to-trunk`).
   4. `review-change` (owner): mechanical gates, then one blind range
      review at the run's review tier; findings fixed → `ready for check`
      with the decisions log.
   5. `user-check` (this session): one build from `main`, one form — verify
      steps, the plan's device-only list, the decisions log to confirm or
      overturn. Feedback goes verbatim to the same owner, who fixes and
      reports again.
   6. `deliver` (owner): build identity, deploy targets, the release PR
      (trunk) or the run's PR (`pr`), opened unmerged.
   7. This session asks "Release <X.Y.Z>?" (trunk) or for the PR merge, apart
      from the check. The user reviews code last, in the PR.

**Redesign check** — for classes 1, 1b and 4: does the work change what the
user sees (a new or redesigned screen, flow or motion) with no approved
prototype or contract fixing the look? Bugs count: a root cause in the
layout or flow itself, or a fix that cannot land without moving or adding
UI, is a redesign even when the user only reported the symptom. Yes → say
so in one line and ask "Prototype first? ➡️ yes"; on yes the prototype loop
(`prototype` § 5) runs before the plan approval or any fix code, and the
frozen contract feeds the plan. No visible design change → no question, no
prototype. Small UI fixes (spacing, copy, colour) never count.

Plans with a running owner, or tickets still claimed by this worktree → the
run plan lists them and offers resume (owner: relaunch from its
`resume.md`; otherwise `work-tickets`); the new ask is still classified
normally either way.

## Effort level

Per slice, not per run: triage sets the *run default*; `plan-feature` gives
each slice its own level from its shape — `thorough` only for architecture,
planning and other big-view work, `standard` for ordinary features, `fast`
for contained fixes. Precedence: session override (`/start
fast|standard|thorough`) > `docs/agents/AGENTS.md` > PROFILE.md; default
`standard`. A prototype caps gates at the fast tier at any effort. Knobs,
review tiers and models: [Effort mapping](references/effort-mapping.md).

## Run plan, then fire

Print one line per stage: fires/skips · HITL or AFK (read each skill's
`interaction` frontmatter, effort overrides applied) · gate · artifact path.
Ask at most one question, only if triage is genuinely ambiguous — then fire.
Three decisions bundle into the plan, never a separate round trip (rules
and question wording: [Run plan](references/run-plan.md)):
- Review-site publish (PROFILE `Review site publish:`): `always` → plan
  lists `review-site` after deliver; `off` → skip; `ask` (default) → one
  yes/no for this run.
- Delivery (PROFILE `## Delivery` `changes:`): `trunk` → `ship-to-trunk`
  (needs a required PR check or `pr-check: none`); `pr` → `deliver` opens
  one PR or a `gh stack`, run branch cut before the first commit; `main` →
  default branch; `ask` → one question for this run, before the owner
  launches. Start never switches the style on its own.
- UI tier: the ask builds or changes a reusable composable → ledger
  `Ruling: ui-tier <module> = library|app — <why>`; ambiguous → one
  question.

## Debug run log

PROFILE.md `debug: on`, or "debug on" said this session → every chain skill
appends one ≤4-line entry to `.scratch/run-log.md`; format and `depth`
rules: [Run plan](references/run-plan.md) § Debug run log. Off = no log.

## Hats — one per agent, per work product

**Designer** (the orchestrator in `plan-feature`: decides what the thing
should be, before code), **implementer** (the owner building its checklist,
optimistic), **reviewer** (the blind range review: grades a range it didn't
write, no chat history), **diagnostician** (`diagnose-bug`: finds cause,
fixes nothing yet), **challenger** (a `goldfish-review` lens: fresh context,
one angle, finds what is wrong with a concept or design, fixes and decides
nothing). The owner never grades its own range: that is the audited source
of "all done" → full-rework incidents, which is why the range review runs in
a fresh context. Agents and models per hat: references/effort-mapping.md,
*Tier → agent and model*.

## Stage → skill dispatch

| Stage | Skill | Fires when |
|---|---|---|
| plan | `plan-feature` | feature, big prototype: one question batch, prototype loop when the redesign check fires, goldfish lenses, one approval, frozen `plan.md`, one tracker issue |
| orientation | `map-codebase` | unmapped codebase + chain work |
| plan | `goldfish-review` | stage A after the user confirms scope (0–2 lenses by risk); stage B before the approval when architecture-heavy, and after each confirmed decision batch in a discussion run; stage P inside the prototype loop (internal rounds before the user from round 2 and for integrated prototypes) |
| plan | `micro-architecture` | designing a feature's file split: small files, OCP extension points; parallelism allowed, not required |
| owner | `implement` | a frozen plan handed to an owner (lifecycle.md § Owner launch); check-round feedback relayed to the same owner |
| research | `fan-out-research` | a plan or slice declares an Unknown (owner helper) |
| research | `deepr` | triage 0a; an open "what does good look like" question before a plan or prototype; the user rejected the same thing twice and the cause is unknown |
| plan/prototype | `lenslp` | triage 0a; every checked-mode prototype round, and a rejected prototype, screen or text, before it goes back to them (not an owner's check-feedback fixes); rounds per its § 1, 1 by default |
| backlog | `file-tickets` | triage 0: feedback, bugs or ideas to file; the batched hands-on check of `needs-check` tickets; triage 1b filing |
| backlog | `work-tickets` | triage 0: pick up backlog tickets by area, type, epic or ids (here, or as the AFK backlog worker); triage 1b: land the one filed ticket |
| review | `review-change` | the owner's last slice merged: mechanical gates + one blind range review before `ready for check`; quick task after the user's OK |
| user check | `user-check` | an owner reports `ready for check`, or quick-task code is written: one build from `main`, one form with the decisions log; feedback relayed verbatim |
| deliver | `deliver` | the check is OK and `suite: green @ HEAD (affected\|full)` is ledgered: build identity, deploy targets, PR body, stacks, release PR |
| land | `ship-to-trunk` | delivery = trunk: slice size, fresh-base worktree per slice, the lane, merge authority, live changes, flag lifecycle through the release PR |
| support | `android-env` | first Android command of a session fails, or before the first build/device action (bootstrap checklist) |
| support | `web-env` | first web/Node command of a session fails, or before the first dev-server/build action (bootstrap checklist) |
| support | `svelte-kit3` | writing or editing `.svelte`, `.svelte.ts`, `+page`/`+layout`/`+server` files, vite config or `package.json` imports in a SvelteKit 3 project |
| support | `deploy-cloudflare` | `wrangler.jsonc`, D1, rate limits, Turnstile, Worker secrets or any Cloudflare deploy; a public deploy needs the user's explicit go in the session |
| support | `adopt-tool` | a new tool/capability is being adopted into the workflow |
| plan/review | `senior-ux` | UI/UX design or review work — evaluation framework, A/B-on-hardware, tokens-with-floors method |
| always-on | `senior-dev` | every coding session — judgment defaults alongside the stage skills |
| implement/review | `structure-checks` | Kotlin, Android or web slice adds or moves files, or the diff touches Kotlin or web sources — the PROFILE `structure:` command is Evidence and a mechanical review gate |
| report | `review-site` | run's publish decision = yes (PROFILE `Review site publish:` or session answer) |
| support | `graduate-prototype` | prototype promoted to feature work: re-enters at `plan-feature`'s checklist and the owner handoff |
| prototype | `prototype` | quick prototype (one page per question; big ports via `graduate-prototype`); prototype loop when the redesign check fires (§ 5) |
| support | `assess-teardown` | teardown gate: 2 failed fix rounds or reviewer discretion (owner helper) |
| support | `diagnose-bug` | bug report (triage 1b) or a `bug` ticket in `work-tickets`: evidence ladder, user-time-last, fix-of-fix tripwire |
| support | `skill-doctor` | the user asks for a session or workflow audit, or to re-measure after skill changes; the weekly schedule; never fired by the chain itself |
| support | `overnight` | the user hands a big chunk off for one unattended session: evening grill → night brief → owners AFK → one morning check |
| support | `ask-agent` | before the first owner or worker launch in Paseo, on "don't block the orchestrator on me", when ask-guard blocks the ask tool, or on an `[ask-queue]` message: one agent per project opens every form, answers come back as messages |

`map-codebase`, `fan-out-research`, `graduate-prototype`, `assess-teardown`
are the chain contract and land separately — when one fires and the skill is
absent, say so and stop that branch instead of improvising.

Direct paths the chain mandates mid-run beyond the table (do not wait to be
asked): "let me try it first" / hands-on check → `user-check`; Compose UI →
`preview-compose`; flags/dev settings → `wire-dev-settings`; animations →
`animation-vocabulary` + `apple-design`; principles → `emil-design-eng`,
`ui-ux-pro-max`; diagrams → `archify`; architecture → `design-architecture`;
screenshots/tests → `tdd` (`tdd`/references/android-testing.md; web testing
ladder, React-first, browser as the emulator of web:
`tdd`/references/web-testing.md); Android tooling (renders, analysis, docs,
emulators, deploys, signals) → `android-cli`; owner launch, labels, relay →
`paseo`; stacked PRs per slice (`gh stack`, fixes into the owning layer) →
`deliver`/references/stacks.md.

Close calls (quick vs feature vs prototype): read
[Triage cases](references/triage-cases.md).

Adapted from mattpocock/skills (`triage`, `wayfinder` — triage/routing
mechanics only), MIT.
