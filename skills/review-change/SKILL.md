---
name: review-change
description: >-
  Run the one review pass per feature range — mechanical gates (scripted
  checks, structure, affected tests once, render matrix captures), then ONE
  blind dual-verdict range review in a fresh context — and own the fix loop,
  the ledger and the teardown escalation. Use when a feature owner's last slice
  has merged and before it reports ready for check, when a finished diff or
  branch needs its review gate, or when the user says review the change, run
  the review gate, or check this before shipping.
interaction: afk
requires: []
---

> **TL;DR** One review pass per feature range, run by the owner after the last slice merged and before "ready for check": mechanical gates (lint, structure, affected tests once, render matrix), then ONE blind dual-verdict range review (Standards + Spec + design questions) that reads the render captures; owner fixes Critical/Important, Minors go to a deferred list.
> **Related**: skill://implement (owner loop, upstream), skill://user-check (downstream check session; delta re-review rule), skill://deliver (downstream ship), skill://assess-teardown (teardown escalation), skill://design-architecture (dependency-rule payload the blind review grades), skill://senior-dev (design questions), skill://scope-creep-detector (drift catch), skill://structure-checks (mechanical gate), skill://tdd (data-shape tests, testing ladder), skill://diagnose-bug (fix-of-fix tripwire), skill://goldfish-review (earlier blind lenses; shares triage rules), skill://micro-architecture (ui-components payload grades component API), skill://ship-to-trunk (flip precondition)

# Review change

One pass per feature range. The owner runs it after the last slice has merged
and before it reports "ready for check"; it also works on any branch or diff
(`pr`/`main` runs, a backlog fix pack). There is no per-slice reviewer and no
review after the user's check: the blind range review replaces both, and
absorbs the design-level questions the old post-check re-gate asked (spec vs
code, dependency direction, senior-dev). Findings and verdicts live in
`.scratch/<slug>/review.md`; chat carries only the report. Reviewer reports and
`review.md` use caveman voice (`start` § Voice).

Slices still go through the lane script's checks when they land
(`ship-to-trunk`); this skill is what happens once per range.

## Tiers

Picked by the plan's/ticket's `effort:` (run default when absent). Tiers
accumulate; table home is `start`/references/effort-mapping.md.

| Tier | Runs |
|---|---|
| fast | mechanical gates only (step 2) |
| standard | + ONE blind dual-verdict range review (step 3) |
| thorough | standard + a visual lens over the render captures (step 4) |

Never a review per slice or per ticket. A prototype run stops at fast plus
the demo, at any effort. Model/agent for each reviewer: `start`/references/
effort-mapping.md § Tier → agent and model.

## 1. Pin the inputs

The range diff (`git diff <base>..<tip>`, scoped to the feature's slice PRs;
verify the base resolves and the diff is non-empty before dispatching
anything), `plan.md` (goal, numbered assumptions, scope matrix, checklist with
DoD), `ledger.md` (`Decision:`/`Ruling:` lines), PROFILE.md, and, when present,
`decisions.md`, so open Q/P items are not graded as breaches. Care-axes are
ranked: the rank is the review priority and picks which `rules-*.md` payloads
load. Findings go to `.scratch/<slug>/review.md`.

## 2. Mechanical gates (every tier, owner runs them)

1. Lint + typecheck/compile. Android: `android studio analyze-file` on touched
   Kotlin/Java files when the IDE is open (project-open protocol in
   `android-cli`); unresolvable → lint-only, said out loud.
2. PROFILE `structure:` command on Kotlin and web diffs
   (`structure-checks`): red is ❌ Important; not configured on such a diff is
   `cannot-verify`.
3. Secret scan over the diff and new fixtures (keys, tokens, session IDs,
   connection strings) before anything is pushed.
4. Each plan DoD and verify step has a persisted test, watched failing by
   reverting the change; code that arrived without one has it now. Missing is
   ❌ Important. Policy: `tdd`.
5. UI in the range → render matrix captures per
   [render-matrix.md](references/render-matrix.md) (full matrix once; page
   filter while iterating); the owner opens every PNG and fixes what it sees
   first, then runs the interaction-details self-check
   (`senior-ux`/references/interaction-details.md) and ledgers it. UI ladder: JVM screenshot tests /
   `android preview render` / Playwright captures; never an emulator in a fix
   round.
6. Release flag about to flip → data-shape table tests exist for every new
   parser, mapper and list/UI state (`tdd` § Data-shape table tests;
   `ship-to-trunk`'s flip precondition); both flag states tested, release
   default still off until the release PR. Missing → ❌ Important.
7. Affected tests **once**, after the fix loop converges (step 6).

## 3. The blind range review (standard and up)

ONE reviewer, fresh context, **no chat history, no process narrative**: it
judges the work product. Dispatch per effort-mapping § Tier → agent and model.
Brief = [review-prompts.md](references/review-prompts.md) § Blind range
brief: `plan.md`, the range diff command and commit list, the renders
directory, the ledger `Decision:` lines the diff touches, care-axes with their
payloads. Two verdicts, never merged:

- **Standards** (quality): Approved / Needs-fixes against the rules payloads
  and care-axes.
- **Spec**: ✅ / ❌ / ⚠️ cannot-verify per numbered assumption and checklist
  DoD, each with quoted evidence.

Design-level questions (formerly the post-check re-gate), answered inside the
same report: does the code still do what `plan.md` says, and is every plan
item met or explicitly dropped (spec vs code); the `senior-dev` questions;
file split and patterns per `micro-architecture`; dependency direction per
`design-architecture`'s `rules-architecture.md` (Critical when the rule
breaks); component API per `micro-architecture`/references/ui-components.md at
the ledgered `ui-tier`; UX axis ([review-ux.md](references/review-ux.md)) when
UI is in the range.

Reviewer mandates (skipping one makes that row `cannot-verify`, never ✅):

- **Read the render captures**, not only diffs: open every PNG in
  `.scratch/<slug>/renders/` and grade overflow, long strings, dark theme,
  tablet, font 1.3. Missing captures for a UI range is a finding.
- **Data-shape tests**: for a flag flip in the range, confirm the table tests
  exist and name the shapes covered.
- **Fix-of-fix**: when the ledger/ticket carries a tripwire root-cause note
  (`diagnose-bug` § Fix-of-fix tripwire), check the second fix addresses the
  named cause and the named gate now catches it.
- Android: run the Android CLI checks itself (`android-cli`): `analyze-file`
  first, `android preview render` for preview claims, `android layout` for
  touch-target/density, `version-lookup` before accepting a dependency change.
  Graded without the applicable CLI check → `cannot-verify`.
- Coverage proof: one row per axis — spec, architecture, component API, file
  structure, patterns, UI, data-shape tests, renders — with what was checked
  and a count. A row without evidence is `cannot-verify`.

Severity: Critical (breaks a spec criterion, a PROFILE hard rule or the
dependency rule; crash or data loss), Important (a rule break that will cost
later, a missing test or capture), Minor (naming, style, polish). **Critical
and Important → the owner fixes before the check. Minor → a `## Deferred`
list in `review.md`**, never fixed in-round; the check form offers it once.

## 4. Thorough: visual lens

A second fresh-context reviewer that sees only the render captures (plus
`prototype` contract references): layout, icons, motion, microinteractions
graded against `apple-design` / `emil-design-eng` / `animation-vocabulary` /
`ui-ux-pro-max`; check against `design-taste-frontend` when installed. It
proposes; taste the user owns is not policed.

## 5. Findings back to the owner

The owner is the author: it fixes in its own context (no fresh fixer). Triage
and rounds: [fix-loop.md](references/fix-loop.md). Route each fix before it
starts: a fix that changes behavior the plan's verify steps exercise gets a
line in `decisions.md`/ledger (`Ruling:`) so the check form lists it; a
refactor-only or test-only fix says why it is behavior-neutral.

## 6. Converge, then affected tests once

When the loop converges run the tests the change can break **once** over the
range tip: PROFILE `affected-check:` with `{files}` = `git diff --name-only
--diff-filter=d <base>..<tip>` and `{modules:<task>}` = `:<m>:<task>` for each
touched module and each module depending on one. The PROFILE full runner
instead when there is no `affected-check:` key, the diff touches shared build
setup or a `full when:` glob, or a placeholder expands to nothing. Log to
`.scratch/<slug>/suite.log`, ledger `suite: green @ <sha> (affected|full)`;
`deliver` reuses it. Fix rounds run only the touched module's tests. Red → one
more fix round, then rerun. Under `trunk`, step 6 runs nothing when main's
post-merge check is green at the tip (`suite: green @ <sha> (full, main
check)`).

## 7. Teardown gate

2 failed fix rounds on one module (fire before round 3), a failed re-check
judged structural, or reviewer discretion once with a logged reason →
`assess-teardown` (unchanged: it decides fix-forward vs clean redesign; a
redesign keeps only root cause, interface contracts and surviving tests).

## 8. Report

Verdicts, findings by grade, what was skipped (name any lens or CLI check not
run), residual risk. Append the ledger line (`review: <tier> @ <sha>,
standards <v>, spec <v>`). Owner then reports "ready for check + decisions
log". Debug on → the ≤4-line run-log entry (`depth: not ok` when fix rounds
were exceeded or a gate re-ran, with the cause).

## After the check

User feedback arrives verbatim at the same owner (`user-check`). Check-round
fixes re-run the mechanical gates (renders for UI) and the fix-of-fix
tripwire. The blind review re-runs on the delta only when the fixes exceed
~150 changed lines or touch a new module; otherwise it does not.

Read [review-prompts.md](references/review-prompts.md) before dispatching a
reviewer; [fix-loop.md](references/fix-loop.md) when a fix round starts or
the teardown gate fires; [render-matrix.md](references/render-matrix.md) for
any UI range.

Adapted from superpowers (`requesting-code-review`, `receiving-code-review`) and
mattpocock/skills (`code-review`), both MIT.
