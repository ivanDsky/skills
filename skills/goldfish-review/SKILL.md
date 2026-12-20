---
name: goldfish-review
description: >-
  Challenge a feature concept (stage A, after the question batch fixed scope), a
  design (stage B, before the plan is frozen, or after a confirmed decision
  batch in a grilling run) or a served prototype before the user sees it
  (stage P) with fresh-context subagents that never saw the conversation —
  one lens each: reuse, persona flows, data and migration, failure and
  resources, best version, verifiability, agent output realism; architecture,
  patterns, file structure; spec fit, persona walk, UX and taste, in-app
  integration. Use when the user asks for fresh eyes, a blind review, a
  devil's advocate, red flags or second opinion on a plan or decisions, when
  plan-feature reaches its lens step, a decision batch was just confirmed, or
  the prototype loop calls a lens round.
interaction: mixed
requires: []
---

> **TL;DR** Fresh subagents that only know the hypothesis and hard constraints each attack one angle of a feature before code exists; the parent merges their findings into numbered assumptions and shows the user where lenses disagree. No fresh subagent, no review — never a same-context stand-in.
> **Related**: skill://plan-feature (stages A and B run inside it, before its one approval; prior-art step), skill://prototype (stage P inside its loop, § 5), skill://review-change (stage C — the diff — and shared triage rules), skill://fan-out-research (same one-file-per-subagent contract), skill://grilling (irreversible forks), skill://micro-architecture, skill://design-architecture, skill://structure-checks, skill://ship-to-trunk (file-structure lens: `trunk` slices merge alone and dark)

# Goldfish review

The agent that wrote the plan has read the whole conversation, so it
rationalizes the plan. A goldfish has read none of it: it gets a short
statement of what is being built and what is non-negotiable, and finds what
the author cannot see. Each lens is one angle with its own objective and its
own evidence — lenses that merely restate each other are merged, not
multiplied.

## 1. Stages and who picks the lenses

| Stage | When | Input | Lenses (catalog: [references/lenses.md](references/lenses.md)) |
|---|---|---|---|
| **A — concept** | `plan-feature` § 5, after the question batch fixed scope, before the approval | hypothesis + hard constraints + Out of scope | reuse, persona flows, data & migration, failure & resources, best version, verifiability, agent output realism |
| **B — design** | `plan-feature` § 5, before the approval; also a discussion or grilling run, after each confirmed decision batch and before any prototype | spec + module map + file maps; discussion run: the confirmed decisions + hard constraints | architecture, patterns, file structure; discussion run: 2–3 lenses from any section by what the batch decided |
| **P — prototype** | prototype loop (`prototype` § 5) in checked mode: before the user sees the page (`prototype`/references/checks.md) | served index URL + `frames.tsv` + success criteria + A-items + hard constraints + taste rules + the user's notes verbatim | spec fit, persona walk, UX & taste, in-app integration — all every round |
| **C — diff** | `review-change` | the diff | owned by `review-change` (axes + visual reviewer); not a mode here |

**Stage A — the orchestrator picks; the user is not asked.** Never before
scope is fixed (the batch answered, the spec drafted), and a fast or
prototype run → no stage A. Then at most 2 lenses, the top 2
rows below by cost if wrong; no row matches → 0 lenses, and the next digest
says `stage A: skipped — low risk`. More than 2 only when the user asks.
Ledger `Ruling: stage A lenses <a>, <b> — <risk>`.

| The change … | Lens |
|---|---|
| stores, migrates or syncs data | data & migration |
| touches network, background work, permissions or an external integration | failure & resources |
| adds a screen, flow or authoring flow | persona flows |
| has success criteria that need a device or elapsed time to prove | verifiability |
| shows agent-generated UI (genUI blocks, ask forms, agent replies) | agent output realism |
| builds something sizable and the prior-art step did not run | reuse |

Best version only when the user asks: it adds scope a confirmed spec cut.

**Stage B — the orchestrator picks.** In `plan-feature`, only for
architecture-heavy plans (the plan adds a module or boundary, or the run is
thorough): up to 3 lenses, all of them at thorough (blind review column:
`start`/references/effort-mapping.md). Nothing architectural, or fast → no
stage B there. In a **discussion or grilling run**, after each confirmed
decision batch and before any prototype: 2–3 lenses by what the batch
decided (data → data & migration; agent-generated UI → agent output realism;
screens or flows → persona flows; boundaries → architecture), at any effort
level. The brief holds the confirmed decisions and hard constraints, no
rationale. The user is not asked; the findings show as red flags in the next
form (`start`/references/ask-forms.md), one line each, a question or an
`assumed:` line.

**Stage P — no pick; the prototype mode sets the timing**
(`prototype`/references/checks.md). **Speed** mode (first round of a new
question): no lens round. **Checked** mode (round 2 onward, and any
component or feature prototype that will be integrated): 1–2 lens rounds on
screenshots BEFORE the page goes to the user, findings fixed first; a second
round only when the first fixed a blocking finding. All four lenses run each
round (persona walk is not run when PROFILE names no personas), plus agent
output realism when the UI shows agent-generated content. User findings beat
lens findings: one that contradicts a user note or `Decision:` is dropped.

## 2. Run a stage

1. **Write the brief file** `.scratch/<slug>/goldfish/brief.md`:
   - Stage A: the **hypothesis** — 2-3 sentences on what is being built and
     for whom, written from the confirmed spec's Problem and Solution — plus
     the **Hard constraints** list copied from plan.md's Assumptions and its
     **Out of scope** list (a lens never re-adds cut scope). Nothing else:
     no discussion, no rationale, no assumptions the lens could anchor on,
     no other lens's findings.
   - Stage B: plan.md Goal/Assumptions, the module map, the checklist's file
     maps (discussion run: the confirmed decisions and hard constraints).
     Still no conversation.
   - Stage P: the checked index URL, `frames.tsv`, the spec's success
     criteria and A-items (a bug or quick fix: its expected behavior and
     DoD), hard constraints, PROFILE `## Taste rules`, the loop's
     `Decision:` lines, and the user's notes verbatim (none on a first
     round). Lenses open the pages in a browser tool when one exists, else
     read the HTML; the screenshots at each target width are attached.
2. **One fresh-context subagent per chosen lens**, all dispatched at once, no
   shared state. The dispatch prompt is: the lens name, the brief path, the
   lens file section to follow, the ABSOLUTE findings path
   `.scratch/<slug>/goldfish/<stage>-<lens>.md`, and the reply contract
   (≤5 lines, status only), and the voice line from `start` § Voice.
   Spawn `effort` per `start`/references/effort-mapping.md (subagent
   thinking column).
3. **Findings format** (in the file): [lenses.md](references/lenses.md)
   § Findings format — a claim without evidence is dropped. Findings the
   user sees ride the next form (`start`/references/ask-forms.md).
4. **Not run ≠ clean.** A lens that could not be dispatched (no fresh
   subagent available), returned no file, or failed twice is **not run**. Say
   so in the digest, name the missing coverage, and never count it as zero
   findings. There is no same-context fallback: a review in the author's own
   context is not a goldfish review. No subagents at all → report "goldfish
   not run" and continue the flow.
5. **Merge (the parent does it — no extra synthesizer agent).** Dedupe only
   identical findings. Where two lenses pull opposite ways — reuse says cut
   it, best version says add it; patterns says a seam, reuse says YAGNI —
   keep BOTH positions and record a **tension** with your pick and why.
   Never average a tension away and never hide it.
6. **Triage** every finding with the rules in
   `review-change/references/fix-loop.md` (accepted → assumption /
   non-goal / success criterion; contested only with evidence a lens could have
   read; comprehension complaints are never contestable). Irreversible forks
   (deploy, data migration, money, deletion) go to `grilling`, never into an
   assumption. Stage A output edits the spec without a second interview:
   internal → `assumed:` lines; UX-visible → a new A-item applied as a
   reversible default and listed in the approval digest; a finding that adds scope beyond the confirmed
   Solution → declined, reason `scope confirmed`, unless the user reopens
   it. Stage B output lands as slice edits or file-map changes — never a
   second interview batch. Stage P output lands as page fixes, never as
   spec scope; the loop owns what the user sees next.

## 3. Anti-patterns

Read [lenses.md](references/lenses.md) § Parent anti-patterns before writing
a brief or merging. The result is input to the spec, never approval: the
user's one approval stays the gate.

Adapted from the Elephant-Goldfish Model, github.com/google/elephant-goldfish-model
(Apache-2.0): the fresh-context-reviewer idea, concept-stage lenses, the
anchored hypothesis, and the not-run rule. Lens prompts, the merge/tension
rule, and the staging are ours.
