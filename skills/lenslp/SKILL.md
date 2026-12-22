---
name: lenslp
description: >-
  Lens loop (code name lenslp): fresh blind reviewers with different lenses
  use a thing, the parent merges and rules, one builder fixes, then look
  again. One round by default, 2 for a hard task, 3 rarely, up to N overnight
  or when asked, also over a whole app. Use when the user says "lenslp",
  "lens loop", "iterate with lenses", "run lenslp through the night on the
  whole app, up to 10 cycles", or before a prototype, screen or text the user
  rejected once goes back to them (rejected
  twice and nobody knows why → deepr first).
interaction: afk
requires: []
---

> **TL;DR** Look → freeze a copy → 2-4 blind lenses with real tasks → merge and rule → fix → look again. 1 round by default, 2 for a hard task, 3 rarely, up to N overnight or when asked. Runs alone (`/lenslp <thing> [rounds]`) or inside `start`, `prototype` and `overnight`.
> **Related**: skill://goldfish-review (one blind round; lens catalog), skill://prototype (pages, checks, serving), skill://deepr (find the cause when polishing does not help), skill://overnight (wraps a night run), skill://review-change (code diffs)

# Lens loop

**Run alone:** needs only the thing (URL, file, screen, text) and, when there
is one, the complaint. No PROFILE.md, plan or ticket required; no slug yet →
take one from the thing, files go to `.scratch/<slug>/lenslp/`. No builder
exists → spawn one, or the parent fixes a small text or page itself.

## 1. How many rounds

| Rounds | When |
|---|---|
| **1** (default) | everything that is not listed below |
| **2** | a hard task: a whole new screen or flow with many linked states, or a thing the user rejected as a whole. Variants or single notes alone do not make it hard |
| **3** (rare) | a big thing whose rounds 1 and 2 both brought a lot of must-fixes (about 5 or more each, counted after the merge) |
| **N** | the user names a number or a cap: § 3 repeated on the same thing; "until it is clean" → cap 5. Overnight or a whole app → § 5 |

Say 1 or 2 before starting; a third is earned by the findings, never
planned. A number from the user wins and is a cap: a round without a must-fix
ends the loop. The last round ends with its fixes and step 8; fixes alone
never buy another round. Exception: round 1 forced a new structure → it was a
hard task, run round 2 and say so.

New faults in other places are normal, fresh lenses look elsewhere. The same
fault back after its fix, or lenses agreeing that the structure is wrong →
stop polishing: fix what is safe, hand over with the cause and propose
`deepr` or another structure. Rejected twice by the user and nobody knows
why → `deepr`, a structurally different version, then this loop.

## 2. Roles

- **Parent**: briefs, merges, rules, looks. May fix a text or a single page
  itself; its own look never replaces a lens.
- **Builder**: one agent, kept over all rounds.
- **Lenses**: fresh agents every round; they never see the conversation, each
  other's findings or the builder's favourite. Models:
  `start`/references/effort-mapping.md. Each prompt: brief path, one absolute
  findings path, write nothing else, kill no processes you did not start.

## 3. One round

1. **Look yourself** at every target size on the hardest state (longest,
   fullest, empty). Obvious faults are fixed before the lenses start.
2. **Freeze a copy** when anyone keeps building meanwhile.
3. **Brief** `brief-<round>.md`: what it is in 3 lines · how to open every
   state · what differs between variants · settled points · the user's words
   verbatim, all rounds · taste rules · known faults · findings format.
4. **2-4 lenses at once**, each with tasks to carry out, never "have a look":
   - *look*: order, sizes, distances, targets, dark; timed find-it tasks.
   - *use*: plays the whole story, then breaks it by hand: back, leave, come
     back, change an answer, ignore the offer, write something unrelated.
   - *fits*: real components, real data, longest values.
   - *agent output*: what a real model would put into it.
   A prototype page: the `goldfish-review` stage P lenses, still 2-4, one of
   them always plays the page. A plan: the lenses of
   `goldfish-review`/references/lenses.md. A text: *reader* (reads once as
   the real addressee; writes what it says, what to do next, where they
   stopped) and *sceptic* (claims without proof, gaps, every sentence that
   can go).
   Each file opens with a verdict: is this good compared with the best the
   lens knows, and, with variants, its pick and what would change it.
5. **Findings**: ≤5 "must fix before the user sees it", ≤5 "can wait"; each
   with steps or frame, what the user would conclude, the exact fix. No
   evidence → dropped. No file, or tasks not carried out → not run: one
   re-dispatch; a round with a lens not run is never clean.
6. **Merge** `merge-<round>.md`: accept, drop or rule on each. The user's
   words beat any lens. Rules for the real product go to a "for the spec"
   list.
7. **Fix**: file paths plus rulings in one message. The builder checks by
   script (whole story, every variant and size, no errors, no overlap) and
   reports fixed · not fixed and why · weak.
8. **Look again** yourself; what is served is what was built.

With a complaint, one lens in every round gets the task "is this complaint
gone?" with the user's words. Without one, from round 2 one lens gets last
round's must-fixes as neutral tasks.

## 4. Hand over

- Interactive: link or the text itself, what changed because of the user's words, what the
  lenses changed in one line each, where they disagree, what is still weak.
  Never preselect a taste verdict. The answer goes verbatim into the run's
  log (alone: `lenslp/log.md`) and the next brief.
- Unattended: no ask; the same list goes into the morning check.
- Rounds that ran and why it stopped: one line.

## 5. Overnight or a whole app: up to N cycles

"Run lenslp through the night on the whole app, up to 10 cycles" is a full
order. Read [cycles.md](references/cycles.md) and follow it: a map of the
app, one round per group of areas, fixes landing between cycles, the whole
journey last. Through the night, or the user is leaving → `overnight`
§ Short path wraps it. Otherwise → this section alone, handed over by § 4.
No cap named → 5.

Lens idea from google/elephant-goldfish-model (Apache-2.0) via
`goldfish-review`; the loop is ours, distilled from real prototype runs.
