---
name: overnight
description: >-
  Hand a big chunk of work to AFK feature owners for one unattended session:
  grill the user up front until every load-bearing decision, contingency and
  approval sits in a night brief, let the owners run in AFK mode (questions
  are logged, defaulted, isolated and work continues), and end with one
  morning check of everything that landed. Use when the user says
  overnight, "while I sleep", "hand this whole chunk to the owners", "work on it
  all night", "long unattended run" or "set me up for a big check in the
  morning".
interaction: mixed
requires: []
---

> **TL;DR** Evening grill → night brief + go → owners run in AFK mode (lifecycle.md) → one morning check doc and build; Q and P entries reach the user only in the morning. Fires on "overnight" or any long unattended handoff; a `lenslp` night is grilled the same way (§ 1, last part).
> **Related**: ~/.claude/skills/grilling/SKILL.md (round format), ~/.claude/skills/start/SKILL.md (chain), ~/.claude/skills/start/references/lifecycle.md (AFK rules, owner launch, decisions.md: the night run itself), ~/.claude/skills/plan-feature/SKILL.md (the brief replaces its question batch), ~/.claude/skills/user-check/SKILL.md (the morning check is its check session), ~/.claude/skills/goldfish-review/SKILL.md (night gates), ~/.claude/skills/deepr/SKILL.md (open questions researched at night), ~/.claude/skills/lenslp/SKILL.md (night iterations on a look), ~/.claude/skills/assess-teardown/SKILL.md (stuck slices park), ~/.claude/skills/review-site/SKILL.md (morning doc)

# Overnight

The user is asked twice: in the evening, a lot, and in the morning, once.
Everything between runs on the brief. Every question a worker would ask at
3 a.m. is either answered at 10 p.m. or has a written default it can take
without waiting.

```
grill ─rounds─> brief ─preflight─> go ─> owners AFK ──────────> morning check ─> user-check
                                         Q: default + continue    one doc, one build, one reply
                                         P: park slice, continue
```

## 1. Grill (evening, HITL)

1. Read first: PROFILE.md, the backlog frontier, `grep '^Decision:'` on the
   ledger, the ask. Facts are lookups (scouts in parallel), never
   questions. Done when every question left is a decision only the user can
   make.
2. Size the chunk against the night: the brief's hours at the run's effort
   level. Too big → the first question proposes the cut ("tonight: A and B;
   next night: C").
3. Grill in rounds, `grilling`'s format (whole frontier per round,
   numbered, recommendation on the arrow line, worded so "yes" accepts),
   walking every branch of [grill-tree.md](references/grill-tree.md). The
   ask tool when it works, else plain text. ≤8 questions per round. Done
   when the frontier is empty, not when the user tires; a branch the user
   waves off becomes an `assumed:` line they see in the digest.
4. Last round is the pre-mortem: "It is 8 a.m. and the night was wasted.
   Why?" Offer the 3-5 likeliest causes from what you saw (environment
   down, missing secret, an open design fork, a flaky suite, scope creep);
   each gets a contingency answer.
5. Preflight while the user is still awake: main builds and its last check
   is green (read it, never rerun the suite); every tool, device, server, token and auth the night needs
   answers; the morning delivery path (build → device or served URL) works
   once as a dry run. A failure is fixed now or becomes a grill question.
6. Write the brief per [brief.md](references/brief.md) to
   `.scratch/<slug>/overnight/brief.md`, mirror every decision as a
   `Decision: overnight <slug> — …` ledger line, then one ask with the
   ≤15-line digest: "Start the night run? Morning check at <time>." Only an
   explicit yes starts it; silence, "ok" to another question or a timeout
   default never does (one exception: an ordered lens loop, below).

### A lens loop as the night's work

"Run lenslp through the night on the whole app, up to 10 cycles" is a normal
night with one more tool: grill, brief, preflight, morning check as above.
The differences:

- **Look before asking.** Play the app once and write the map
  (`lenslp`/references/cycles.md, point 1). The grill then goes screen by
  screen: what bothers the user, what good is, the open choices you saw.
- **Asked every night**: the cap on cycles (their number preselected), the
  end time and limits, how far the night may change the app (grill-tree § 7).
- **`cycles.md` is the plan** and names the builder: no plan.md, no stage A
  or B lenses, no stretch list, no owners.
- **The user falls asleep.** 30 minutes without an answer (§ 2 Clock) → the
  order itself is the yes for a safe night: preflight, then start, fixing
  clear faults only (something broken, cut off, unreadable, or against a
  written rule). Answers given so far hold; every other open point goes to
  the morning list. A form that came back by timeout with its defaults is no
  answer. A late answer → `## Amendments`.

## 2. Night run (AFK, no blocking ask)

The night run is `start`/references/lifecycle.md in AFK mode: the
orchestrator freezes `plan.md` from the brief (the brief is `plan-feature`'s
question-batch output), launches at most 2 feature owners and 1 backlog
worker per lifecycle.md § Owner launch, and every owner brief carries the
brief's absolute path (fresh worktrees do not see `.scratch/`) plus the
`Decision:` lines its work touches. Q entries, P entries, defaults, tagged
commits and the never-list are lifecycle.md § AFK rules and § decisions.md;
this skill adds only the night's overlay:

| Daytime gate | At night |
|---|---|
| question batch, plan approval | the brief; the plan freezes when it meets the brief's acceptance; `goldfish-review` stage A, ≤2 lenses by risk; a finding that changes scope → Q entry, default = the brief |
| design review | stage B lenses as the brief lists (default: architecture) |
| prototype loop (redesign check fired) | owners build the prototype pages, then the orchestrator runs `lenslp` on them (up to the brief's cap, default 5, its § 5); the morning check is the first user round; slices that depend on the look wait for the morning freeze, every other slice keeps moving. Night code for the look → the grill runs the loop to its freeze before go |
| open "what does good look like" question | `deepr` as the brief lists; its `merge.md` feeds the night's prototype; a choice only the user can make → Q entry, default = its recommendation |
| `user-check` try-it | the morning check |
| merges | per the brief's delivery line: dark slices merge through the lane, PRs only the user may merge stay open and listed |
| release, flag flip, prod deploy, anything public, data deletion | never; park as P |

Overlay rules:
- No night pings: Q and P entries reach the user only in the morning check,
  and the ask tool is not used at night. The orchestrator ends no turn
  waiting on the user.
- The user answers during the night → persist it as a `Decision:` line
  first; a "no" to Qn reverts and redoes the Qn work before anything else.
- Brief's DoD met early → the stretch list, in order; then hardening of what
  landed (tests at seams, `structure:` clean). Never new scope.
- All lanes parked, budget spent, or 1 hour before the morning time → stop
  dispatching, owners report, build the morning check.
- No message to the user until the morning check; state lives in the ledger,
  `decisions.md` and `resume.md`, for a lens loop also `cycles.md`, updated
  after every step. After every compaction read them, the brief and the
  running skill again, then go on; the third one at night → no rollover.
- Clock: a wake-up is one background `sleep <seconds>` shell, in T3 Code held
  with `t3_background_wait` (`schedule_task` only when the user asked for it). Finished early → build the morning check,
  set a wake-up for the morning time, send the ask then.

## 3. Morning check

Ready before the brief's morning time, per [morning.md](references/morning.md):
1. `user-check`'s build step: mechanical gates green, build delivered or
   served, URL opened once by you.
2. `.scratch/<slug>/review/REVIEW.md` in `user-check`'s check-doc shape
   plus the night sections: acceptance scorecard, Q and P lists (from each
   owner's decisions.md), landed, parked, next night. Published via `review-site` when served URLs exist.
3. One ask: build, link, "`ok`, or
   reply by id: T2 … · Q3 no · P1 yes". The answer enters `user-check`'s feedback
   loop (F-ids, relayed verbatim to the owner); Q "no" answers revert the tagged
   work; P "yes" answers run now. OK → the release question.

## Decision rules

- Brief vs a later artifact (spec, ticket) → the brief wins; the user said it.
- A user message mid-night supersedes the brief through its `Decision:`
  line; the brief file only gains an `## Amendments` section.
- Chunk unfinished → the morning doc says partial, `resume.md` names the
  next night's first step; nothing is rushed to look done.
- Never act on a default for anything irreversible, however confident.

Fresh skill, written for this repo's chain; grill rounds reuse mattpocock/skills
`grilling` mechanics (MIT).
