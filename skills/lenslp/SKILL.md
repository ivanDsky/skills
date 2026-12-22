---
name: lenslp
description: >-
  Lens loop (code name lenslp): one builder improves a thing over 1 to 3 rounds
  while fresh blind reviewers with different lenses use it each round; the
  parent merges, rules, gets it fixed and looks again before the user sees it.
  Use when the user says "lenslp", "lens loop", "iterate with lenses", "a
  couple of iterations on this", or before a prototype, screen or text the
  user already rejected goes back to them.
interaction: afk
requires: []
---

> **TL;DR** Look → freeze a copy → 2-4 blind lenses with real tasks → merge and rule → fix → look again; 1-3 rounds, more only when it is really needed. Runs alone (`/lenslp <thing> [rounds]`) or inside `start`, `prototype` and `overnight`.
> **Related**: skill://goldfish-review (one blind round; lens catalog), skill://prototype (pages, checks, serving), skill://deepr (find the cause when polishing does not help), skill://review-change (code diffs)

# Lens loop

The user sees a thing only after strangers have used it and their findings
are fixed.

**Run alone:** needs only the thing (URL, file, screen, text) and, when there
is one, the complaint. No PROFILE.md, plan or ticket required; no slug yet →
take one from the thing, files go to `.scratch/<slug>/lenslp/`. No builder
exists → spawn one, or the parent fixes a small text or page itself.

## 1. How many rounds

| Case | Rounds |
|---|---|
| small or contained; first look at something never rejected | 1 |
| the user rejected it, or a must-fix changed the structure | 2 |
| new kind of screen, several variants, or main deliverable | up to 3 |
| more than 3 | only while a must-fix is open AND the last round had clearly fewer; log one line why |

A number from the user wins. Stop early when a round brings no must-fix.
Must-fixes do not shrink from one round to the next → the approach is wrong,
not the details: `deepr` or another structure, never a further polish round.

## 2. Roles

- **Parent**: briefs, merges, rules, looks. Never builds and reviews the same
  round.
- **Builder**: one agent, kept over all rounds.
- **Lenses**: fresh agents every round; they never see the conversation, each
  other's findings or the builder's favourite.

## 3. One round

1. **Look yourself** at every target size on the hardest state (longest,
   fullest, empty). Obvious faults go to the builder at once and into the
   brief as "known, do not report".
2. **Freeze a copy** for the lenses; the builder continues in the original.
3. **Brief** `brief-<round>.md`: what it is in 3 lines · how to open every
   state · what differs between variants · settled points · the user's words
   verbatim, all rounds · taste rules · known faults · findings format.
4. **2-4 lenses at once**, each with tasks to carry out, never "have a look":
   - *look*: order, sizes, distances, targets, dark; timed find-it tasks.
   - *use*: plays the whole story, then breaks it by hand: back, leave, come
     back, change an answer, ignore the offer, write something unrelated.
   - *fits*: real components, real data, longest values.
   - *agent output*: what a real model would put into it.
   For plans and texts take the lenses of `goldfish-review`/references/lenses.md.
   Each file opens with a verdict: is this good compared with the best the
   lens knows, and, with variants, its pick and what would change it.
5. **Findings**: ≤5 "must fix before the user sees it", ≤5 "can wait"; each
   with steps or frame, what the user would conclude, the exact fix. No
   evidence → dropped.
6. **Merge** `merge-<round>.md`: accept, drop or rule on each. The user's
   words beat any lens. Rules for the real product go to a "for the spec"
   list.
7. **Fix**: file paths plus rulings in one message. The builder checks by
   script (whole story, every variant and size, no errors, no overlap) and
   reports fixed · not fixed and why · weak.
8. **Look again** yourself; what is served is what was built.

From round 2 one lens always gets the task "is this complaint gone?" with
the user's words. Copy-only or spacing-only fixes need step 8, no new round.

## 4. Hand over

- Interactive: link, what changed because of the user's words, what the
  lenses changed in one line each, where they disagree, what is still weak.
  Never preselect a taste verdict. The answer goes verbatim into the log and
  the next brief.
- Unattended: no ask; the same list goes into the morning check.
- Rounds that ran and why it stopped: one line.

## Traps

- A lens told to "review" finds small bugs; a lens given a task finds the
  wrong structure.
- "Variant 2 is better" does not mean "variant 2 is good".
- Demo states set by hand hide faults: one lens reaches the state by playing.

Lens idea from google/elephant-goldfish-model (Apache-2.0) via
`goldfish-review`; the loop is ours, distilled from real prototype runs.
