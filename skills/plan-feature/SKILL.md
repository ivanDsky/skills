---
name: plan-feature
description: >-
  Plan a feature with the user in one flow run by the orchestrator: prior-art
  scan, ONE batch of questions with recommended answers, a spec with numbered
  assumptions and a scope matrix, the prototype loop for UI redesigns, blind
  goldfish lenses, an ordered checklist of tracer-bullet slices in plan.md and
  ONE approval that freezes it, then one tracker issue per feature and the
  hand-off to a feature owner. Use when feature or prototype work starts, when
  requirements are gathered or an ask is scoped, when the user says intake,
  "ask me what you need", plan this feature, draft the spec, write the spec,
  spec it up, write tickets, break it into tickets or slices, or when a spec
  or plan must become an ordered, trackable checklist.
interaction: hitl
requires: []
---

> **TL;DR** One planning flow, one question batch, one approval: ask with defaults, spec with assumptions, optional prototype and lenses, a frozen `plan.md` checklist, one tracker issue, owner hand-off.
> **Related**: skill://start (chain entry, redesign check, § Waiting on the user), skill://prototype (loop, § 5), skill://goldfish-review (stages A and B run here, before the approval), skill://design-architecture (architecture section), skill://micro-architecture (extension question, small-file rule), skill://fan-out-research (Unknowns), skill://structure-checks (file-map evidence), skill://tdd (§ What to test, what not to), skill://ship-to-trunk (`changes: trunk` slice rules), skill://implement (the owner runs the checklist), skill://work-tickets (backlog.md, the tracker), skill://animation-vocabulary (feel-words), skill://grilling (irreversible forks)

# Plan a feature

The orchestrator plans with the user once and buys the rest of the run:
the user answers one batch, approves one plan, and the owner works AFK from a
frozen `plan.md`. Everything not asked becomes a numbered assumption the user
can correct at the approval. Never a second interview, never a silent gap.

Flow: prior art → ask batch → spec → redesign check → lenses → checklist →
approval → freeze → tracker issue → owner hand-off.

**Discussion mode.** The user is musing, debating or says "I'm discussing"
("not plan anything") → this flow does not start. Nothing becomes a spec,
ticket, prototype or build until a form confirms it; log the musing as
"discussion, not plan" (`start` § Triage). Every user
statement stays open to correction: push back with a reference, and on "idk"
propose the standard with the reason. Each confirmed decision batch gets
stage B lenses before any prototype (§ 5).

## 1. Read and scan

1. Read PROFILE.md (care-axes, effort, deploy targets, `changes:`), the
   tracker frontier and the ask. Facts are your job, decisions the user's:
   look up whatever the repo answers (stack, patterns, test setup). Lookups
   are never questions. Vague feel-words in a UI ask ("smooth", "the bouncy
   thing") resolve to canonical names via `animation-vocabulary`; confirm the
   name inside the batch.
2. An ask with a creation or authoring flow, an external integration or a rule
   catalog runs the [prior-art step](references/prior-art.md) first: the
   user's other projects, this app's conventions, the complete catalog, and
   for authoring flows a "how does a user create one" walkthrough. Answered
   questions drop out; exposed gaps join the batch.

## 2. One ask batch

Pick the gear and say so in one line: **focused** (default, ≤5 questions per
form) or **deep** (20–30 questions in several forms of ≤5, only when the user
asks or an irreversible fork is on the table: production deploy, data
migration, money, deletions).

Build the batch in frontier order: a question joins only if nothing else in
it must be answered first. Always-join rules:

- **DoD**: one definition-of-done question, recommended default = review
  passes, build green, happy path demos. Seeds success criteria and slice DoDs.
- **UI surface**: asks that touch screens get a visual-direction question:
  references, theme constraints, feel words. Build on the PROFILE.md Product
  frame; never re-ask purpose it answers.
- **Extension direction** (features, not fixes): look up the repo's variation
  points, then ask once which this feature has and which pattern makes part
  N+1 a new file (`micro-architecture`'s table). Default: **no seam**. Also
  ask whether a part N+1 is on the roadmap. The answer becomes an
  `Extension points` assumption.
- **Authoring walkthrough**: the prior-art walkthrough goes in the message
  before the ask call; one question confirms or corrects it.
- **Prototype**: when `start`'s redesign check fired, "Prototype first? ➡️ yes"
  joins this batch instead of a separate ask. In a prototype run the batch
  also carries `deploy: main | standalone | none`.

Ask through the harness ask tool in ONE call per form: short header, 2–4
options, recommendation first and marked recommended; open questions list the
likely answers. Every form follows `start`/references/ask-forms.md (text
only, size caps, the recommended option names the well-known-app standard, a
new term gets a one-line definition, an "idk" answer is researched and
decided, not re-asked). Context the user needs goes in the message before
the call; diagrams go in chat or an opened HTML. Plain-text fallback only
when no ask tool exists: numbered
questions where "yes" accepts the recommendation, "1-4 yes, 5: no" a complete
answer. Never ask what the repo or PROFILE.md answers, never re-ask a settled
decision, and a technical choice the user cannot see is an `assumed:` line,
not a question. Wording and the deep sweep:
[question craft](references/question-craft.md).

Irreversible forks found mid-flight get the `grilling` treatment, round by
round, never buried in a default.

## 3. Spec

Everything the batch left open becomes an assumption, split by the test in
[assumptions and scope matrix](references/assumptions-and-scope-matrix.md):
UX-visible items are numbered **A1..An** shown to the user; internal ones are
`assumed: <decision> — <why>` lines. Draft the spec content as the
[plan.md](references/plan-md.md) sections Goal, Assumptions, Scope matrix:

- **Goal**: problem from the user's side, solution as behavior (durability
  rule: no file paths or line numbers), checkable success criteria, visual
  direction for UI work (or the assumption "no direction given: house style +
  design-skill judgment"), Out of scope, `deploy:` for prototype runs.
- **Assumptions**: the A-items from the batch plus your own fills, the
  `assumed:` lines, a **Hard constraints** list (facts, no rationale; a blind
  reviewer later sees only these, the hypothesis and Out of scope), and the
  Extension points line.
- **Scope matrix**: features that add or change a setting or mode get every
  surface × every setting, no empty cell.
- Use GLOSSARY.md terms, respect ADRs. Consult installed design skills for UI
  surfaces; name motion with canonical terms. An architecture decision runs
  `design-architecture`; its module boundaries land as interface contracts,
  with a diagram (archify, else mermaid) shown in chat.

Standalone with no ask answers: synthesize from the ask and the repo, and
write down every default you filled in; a default the user never saw is one
they could not reject.

## 4. Redesign check → prototype loop

When the change alters a screen, flow or motion and no approved contract
exists (the user said prototype, or `start`'s redesign check fired), run the
prototype loop now: `prototype` § 5 (blind lens rounds before the user sees
each round, user rounds, freeze). Its output is the frozen contract under
`.scratch/<slug>/contract/`, which the checklist then cites. A bug or quick
fix needing a redesign takes the same loop before its fix. No redesign → skip.

## 5. Goldfish lenses, before the approval

Run `goldfish-review` inside this flow so findings fold into the plan the user
approves once:

- **Stage A, concept** (hypothesis + hard constraints + Out of scope):
  0–2 lenses picked by risk (`goldfish-review` § stage A), agent output
  realism first when the feature shows agent-generated UI. fast → skip. Edit
  the spec in place from the findings.
- **Stage B, design** (spec + module map + file maps): when the plan adds
  a module or boundary or the run is thorough. Findings become slice or
  file-map edits. In a discussion or grilling run it also runs after each
  confirmed decision batch, before any prototype: 2–3 lenses, findings shown
  in the next form as red flags.

Orchestrator-run subagents; the owner never runs them. Findings never trigger a
second interview; irreversible ones go to `grilling`.

## 6. Checklist

Cut the plan into an ordered checklist in `plan.md`, tracer-bullet order,
read [slicing](references/slicing.md) before sizing:

- S1 is the thinnest end-to-end walking skeleton; then narrow complete slices
  in dependency order. Never layer slices. ≤ ~12 slices; over ~25 for an
  unvalidated design fires the count gate (split the milestone).
- Sequential by default: slices are ordered for ONE owner. File-disjointness
  is no longer a ticketing goal; `micro-architecture`'s small files and
  extension slots still shape each slice.
- Every slice carries ALL of: DoD (ONE checkable condition), Evidence (a
  re-runnable command with an exit code; render captures for UI), `tier:
  mechanical | standard | deep | open` (picks agent and model per
  `start`/references/effort-mapping.md), `files:` scope. No DoD → not a slice.
- A slice that adds or moves files adds "structure checks green" (the
  `structure:` command). A UI slice names the capture command (render matrix,
  `review-change`/references/render-matrix.md) and, under a frozen contract,
  the `Contract:`/`Reference:` lines. `trunk` runs add `flag:`/`live:` fields
  and the release step last.
- Tests follow `tdd` § What to test, what not to; data-shape table tests come
  before any flag flip.
- **Device-only list**: items only a device can prove leave the DoDs and go on
  the list; the check form takes them verbatim.
- **Unknowns**: one open question per line; at the owner's start each becomes
  one `fan-out-research` run, or a default logged in decisions.md. If an answer
  could change the build, write a DoD that survives both answers.

## 7. One approval, then freeze

Post ONE message through the ask tool (`start` § Waiting on the user): a
digest ≤30 lines (problem, solution in a sentence, success criteria, the FULL
A1..An list and the line `N internal decisions assumed (plan.md §
Assumptions)`), the numbered checklist (title, tier, DoD), the device-only
list and the lens findings that changed the plan. The form text is the
digest; one free-text field "Corrections (empty = go)". Any answer that is not
a correction counts as go. No menu, no second question.

Before posting, diff the draft against the batch answers: every answer
reflected, none contradicted, no Out-of-scope item re-added, no empty scope
cell, every visible `unaffected` cell an A-item. Granularity is asked only
when the count gate fires.

A correction edits plan.md in place, assumption line included; a newly
surfaced irreversible fork goes to `grilling`. Calls made later without the
user are `Ruling:` lines in `ledger.md`, never plan edits. Log the approval
in `.scratch/<slug>/ledger.md`.

Approval = freeze: write `Frozen: <date>` in plan.md. Both assumption lists
become decisions; the blind range review grades the build against them.

## 8. Tracker issue and hand-off

1. One tracker issue per feature, not per slice. Body = the feature's goal
   in three lines plus the link to `.scratch/<slug>/plan.md`:
   `backlog.py new --title "<feature>" --type enhancement --area <area>
   --epic <slug> --body-file <draft>`
   (`work-tickets`/references/backlog.md). The owner ticks boxes in plan.md;
   the issue moves with the feature. Prototype runs carry the `deploy:` flag
   in the body. Follow-up bugs file with `--type bug`.
2. Write the first `resume.md` and launch the owner per
   `start`/references/lifecycle.md § Owner launch. Owners never ask the user;
   open decisions come back through decisions.md at the check session.
3. Report in one line: plan.md path, issue id, owner launched.

Adapted from mattpocock/skills (`grilling`, `grill-with-docs`, `to-spec`,
`to-tickets`), obra/superpowers (brainstorming, writing-plans), MIT.
