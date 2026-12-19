---
name: implement
description: >-
  The feature owner's build loop: work a frozen plan.md checklist slice by
  slice in one context (TDD, render matrix captures, data-shape fixtures),
  land each dark slice through the merge lane, then dispatch one blind range
  review, fix its findings and report ready for check, keeping the append-only
  ledger current with a Ruling line for every deviation. Use when an owner
  starts or resumes a plan, when a plan.md checklist has open slices, or after
  plan-feature freezes a plan.
interaction: afk
requires: []
---

> **TL;DR** The owner works plan.md's checklist in order in one context, lands each dark slice through the lane, runs one blind range review at the end and reports `ready for check` plus its decisions log. Never asks the user, never spawns per slice.
> **Related**: skill://plan-feature (upstream: frozen plan.md), skill://tdd (per slice, data-shape tests), skill://review-change (render matrix, blind range review), skill://ship-to-trunk (lane script, merge authority), skill://fan-out-research (Unknowns helper), skill://assess-teardown (stuck-slice helper), skill://diagnose-bug (fix-of-fix tripwire home), skill://user-check (downstream check session), skill://graduate-prototype (prototype re-entry), skill://structure-checks (`structure:`); lifecycle and AFK rules: skill://start/references/lifecycle.md

# Implement

You are the feature owner. The plan is frozen; you build it in one context,
slice by slice. No implementer subagents, no per-slice reviewers, no
middle layer. The ledger plus git log beat recollection after any
interruption or compaction.

## 1. Start

1. Read `resume.md` (if present), the plan (`.scratch/<slug>/plan.md`, main
   checkout, absolute path), `grep '^Decision:'` on the ledger, and
   PROFILE.md (effort level, delivery, `pr-check`, structure command).
   Resuming: trust ledger, git log, and `plan.md` ticks over memory.
2. Delivery `trunk`: every slice gets its own worktree from freshly
   fetched `origin/main` and one small PR (cap and rules:
   `ship-to-trunk`). Other delivery modes follow PROFILE's `## Delivery`
   section (`deliver`).
3. Unknowns in the plan → `fan-out-research` first (helper subagents, one
   per unknown; findings linked into plan.md before the dependent slice).
   Fan-out per effort level: fast = none unless a slice is blocked,
   standard = cap 3, thorough = full parallel.
4. Claim nothing in the backlog: the feature is one tracker issue linking
   plan.md. Tick boxes in plan.md as slices land.

Questions that only the user can answer: AFK rules in
`start`/references/lifecycle.md § AFK rules (Qn default, Pn park, never ask).

## 2. The slice loop

For each unchecked `S<n>` in order (the walking skeleton first):

1. **Scope**: skills/ponytail governs — understand → reuse → adapt →
   extend → new code last; smallest change that fully solves; never cut
   validation, security, accessibility or data-loss handling. Creating a
   file → write its one-sentence responsibility first; adding a variant by
   editing a shared `when`/registry/factory → stop, `Ruling:`; introducing
   a pattern → state its forcing function in the commit body.
2. **Test first**: `skill://tdd` at the seams, one failing test, minimal
   code. What to test and what not: `tdd` § What to test, what not to.
   Data shapes: a slice that reads or writes real data gets table tests over
   real shapes (`tdd` policy) before any release flag flips.
3. **Knowledge**, only what the slice names:
   - UI: `preview-compose` before any composable; method `senior-ux`;
     taste `emil-design-eng`, `ui-ux-pro-max`, `apple-design`; motion named
     via `animation-vocabulary`. Interaction decisions default to the
     reference-app behavior (`senior-ux`/references/interaction-details.md):
     a reversible one is a `Qn` entry citing 2 apps. A property only feel
     can judge (hover, haptics, motion curve, swipe friction) ships as 2–3
     variants behind a live switch or bench in the gallery or playground
     (`prototype` § 2, `wire-dev-settings`), never one guessed value. Reusable composables follow
     `micro-architecture`/references/ui-components.md. With a plan Contract
     and references: read `acceptance.md` and `motion.md`, open every
     reference PNG, match them; no taste calls (nearest contract ruling or
     reversible default, `assumed:`; unavoidable deviation = `Ruling:`).
   - Flags, remote config, dev settings: `wire-dev-settings`.
   - Architecture-heavy slice: `design-architecture` first; feature split
     per `micro-architecture`; conduct per `senior-dev`.
   - Android CLI where it beats raw tooling (`android-cli`: find-usages,
     version-lookup, docs search, preview render).
   - Style while writing: `design-architecture`'s `rules-code-style.md`
     (no comments by default). `structure:` from PROFILE is green before
     the slice lands: fix by splitting, never by editing rules.
4. **Render matrix** for UI slices: capture the matrix
   (`review-change`/references/render-matrix.md: 360dp phone + a tablet,
   light + dark, font scale 1.3, long strings) into
   `.scratch/<slug>/renders/<S<n>>/`, read the captures yourself, fix what
   you see. Captures are never committed and are not golden images. While
   iterating, render only the touched pages with the project's page filter
   (`render-matrix.md` § Page filter); the full matrix runs once before the
   slice merges.
5. **Verification stops at the device-free rung** (`tdd`/references/
   android-testing.md ≤3): unit tests and JVM captures. No emulator, no
   device, no tapping through screens. A flow you would verify by hand
   becomes a persisted semantic JVM test. Anything only a device can prove
   goes to plan.md's Device-only list for the check form. Environment
   friction → `android-env` before believing a red.
6. **Scope-creep check inline**: the moment the diff touches files the
   slice's `files:` scope never named, apply `scope-creep-detector`
   (keep / split / justify).
7. **Land** through the lane, never by hand (branch, commit subject and PR
   title follow the Names rule, `skill://implement/references/hard-rules.md`): merge authority is
   `ship-to-trunk` § Merge authority. Dark and no-behavior slices merge on
   green through `merge_lane.py`; a release PR, a live change (migrations,
   persisted formats, manifest/permissions, dependency bumps) or a flag flip
   is a P entry, not a merge. A series of independent slices is enqueued
   together (one check per batch), never one at a time. Run
   `main_health.py watch` after the first merge
   (`ship-to-trunk`/references/merge-loop.md).
8. **Red** → fix in this same context, re-enqueue. **Flaky** test →
   measure once with `tdd`'s `flake_rate.py`, quarantine at once with a
   tracking ticket, never retry in a loop. **Fix-of-fix tripwire**: `diagnose-bug` § 0 decides when it
   trips; when it does, a root-cause note goes in the ledger before any code.
9. **Close the slice**: DoD evidence exists, tick the box in plan.md,
   ledger `slice: S<n> PR #<n> merged @ <sha7>`, overwrite `resume.md`
   (format: `start`/references/lifecycle.md § Resume file). Every deviation
   from the plan lands as `Ruling: what — why — cost if wrong`.

A slice that fails two fix rounds → `assess-teardown` (fresh architect).
Slice that turns out far bigger than the plan → `Ruling:`, split it in
plan.md (never silently), continue.

## 3. After the last slice

1. Mechanical gates for the range: lint, `structure:`, affected tests, render
   matrix for UI (`review-change` fast tier), and the interaction-details
   self-check for UI (`senior-ux`/references/interaction-details.md), run
   before any check build.
2. Unless the effort level is fast, dispatch review-change's ONE blind
   dual-verdict range review over the whole feature range (fresh context,
   no chat history, reads `plan.md`, the range diff and the render captures;
   model: effort-mapping.md). Thorough adds the visual lens.
3. Fix findings yourself: `review-change`/references/fix-loop.md § Fix
   round. Critical and Important are fixed; Minor go on `review.md`'s
   `## Deferred` list (`review-change`).
4. Re-measure the budgets (`init-profile`/references/budgets.md
   § Re-measure): update `docs/engineering.md` § Budgets and file one rework
   ticket when any row reaches 80%. No `build budget:` in PROFILE → skip.
5. Overwrite `resume.md`, then report (≤10 lines): `ready for check` or
   `blocked`; PRs landed; the decisions-log summary (Q and P ids);
   device-only items. Then stop: the orchestrator runs the check session.

## 4. Check-round feedback

The orchestrator relays the user's words verbatim with F-ids
(`lifecycle.md` § Check feedback relay). You fix them yourself, each fix a
small slice through the same lane (quality bar stays on: tests for what you
change). Then mechanical gates plus the tripwire; re-run the blind review on
the fix delta only when the fixes exceed ~150 changed lines or touch a new
module. Report again.

## Ledger and voice

`.scratch/<slug>/ledger.md`, append-only: `Decision:` (user), `Ruling:`,
`assumed:`, `slice:` lines; templates in
[references/dispatch.md](references/dispatch.md). Ledger, resume and decisions
files are caveman voice except `decisions.md`, which reaches the user and
stays plain prose. Debug on (PROFILE.md): one ≤4-line entry per slice in
`.scratch/run-log.md`.

Helpers (research, teardown, an `open`-tier design question) use the briefs
in [references/dispatch.md](references/dispatch.md); no other subagent spawns.

Adapted from mattpocock/skills (`implement`) and obra/superpowers
(`executing-plans`), MIT.
