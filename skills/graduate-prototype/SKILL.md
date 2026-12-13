---
name: graduate-prototype
description: >-
  Cherry-pick working prototype modules into a plan.md checklist that re-enters
  the standard flow at the owner hand-off with full gates, or end the prototype in a
  clean discard with a findings file. Use when a prototype answered its question
  or its demo was approved, when the user says graduate it, keep it, promote it,
  or throw it away, or when a finished prototype run needs its exit.
interaction: hitl
requires: []
---

> **TL;DR** Cherry-picks working prototype modules into a plan.md checklist for an owner or ends in clean discard; fires when a prototype answered its question.
> **Related**: skill://implement (the owner runs the checklist), skill://plan-feature (checklist format, tracker issue, owner launch), skill://start (prototype runs), skill://prototype (quick pages; their handoff files feed big ports here)

# Graduate a prototype

Every prototype ends in graduate or discard — never in limbo. Graduation is a
human-in-the-loop cherry-pick: the user picks the modules worth keeping, the
picks become checklist slices that re-enter the FULL gates, and the prototype
branch merges only through those slices.

## The flag being exited (prototype run contract)

One flow, reduced gates — the prototype flag bends stages, it never branches
the chain:

- **Spec**: lightweight — one page max, assumptions marked inline, deep intake
  off, grilling only for irreversible forks.
- **Review**: fast tier only (lint + typecheck/compile + screenshots + the
  demo) at any effort level; dual-verdict review happens after graduation,
  never before.
- **DoD**: the question answered or the demo runs. No DoD, no close.
- **Deploy**: one line on the prototype — `deploy: main | standalone | none`.
- The flag stays on until this skill decides graduate or discard.

## 1. Trigger

The user answers the prototype's question or approves the demo. Also fires on
"graduate it", "keep the good parts", "promote this prototype", "throw it
away", or whenever a prototype run is done and needs its exit.

Quick prototypes (`prototype` skill) arrive here only when the port is big:
the inputs are the `<NN>-<task>.handoff.md` files, each becoming a rewrite
slice (design notes, never the HTML). Small ports skip this skill.

## 2. Inventory

1. List the prototype's modules from the diff on the prototype branch.
2. Classify each — **keep** (passing tests cover its behavior), **rewrite**
   (the direction is validated but the code is demo-only glue), **discard**
   (the question was answered without it). Passing tests are evidence; a
   running demo is not — a demo-only module that looks shippable classifies
   as rewrite.
3. Write `.scratch/<slug>/graduation.md`: one line per module — name,
   classification, why. Show the list.

## 3. The user picks (the HITL gate)

Present the inventory and wait. The user rules per module — keep as-is,
rewrite, discard, or split; their picks override the classification.
Graduation is never autonomous: no picks, no slices.

## 4. Cherry-pick into a checklist

One checklist slice per picked module, written into
`.scratch/<slug>/plan.md` in the `plan-feature` format
(`plan-feature`/references/plan-md.md), ordered so interfaces come before
their users (the walking skeleton first), with every mandatory field:

- Title / **DoD** — one checkable condition / **Evidence** / `tier:` /
  `files:`. No DoD, no slice.
- Keep slices cite the prototype branch + commit to lift the code from;
  their DoD adds what the prototype run skipped (tests, the never-cut list).
- Rewrite slices carry design notes from the prototype findings — never the
  code — each citing branch + commit for the archaeologist.
- Unknowns and the device-only list carry over from the prototype findings.

The user's picks are the approval: freeze the plan (`Frozen:` line) without a
second ask, file the one tracker issue per feature (`plan-feature` § 8) and
hand the plan to an owner (`start`/references/lifecycle.md § Owner launch).
Full gates apply from there: the owner builds the checklist with `implement`
and the blind range review runs. `deploy: main` delivers like a feature;
`deploy: standalone` keeps its own branch on the test target the user tries.
Either way the prototype branch merges ONLY via these slices — never
directly.

## 5. Discard path

An all-discard pick, or any `deploy: none` ending: write
`.scratch/<slug>/findings.md` — what was learned (the answer to the
question), what is worth reusing, links to the demo — then archive the
branch (rename or tag, kept out of main). No plan or issue is created.

## 6. Close

Append the ledger line (`.scratch/<slug>/ledger.md`,
`Ruling: graduate — N slices | discard — reason`), clear the prototype
flag, launch the owner, and report: picks, checklist, issue id, branch
disposition. Debug on → one ≤4-line entry in
`.scratch/run-log.md`.

Adapted from mattpocock/skills (`prototype` — capture-the-validated-decision
mechanics only), MIT.
