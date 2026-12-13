# Workflow v2: one orchestrator, vertical feature owners

Status: agreed 2026-12-12 in a grilling retro. This file is the next milestone.
It is carried out later, in a fresh session, from top to bottom; nothing here is
implemented yet. Work the checklist in order, one ticket at a time, and tick each
box only when its acceptance line holds.

## Why

The question was whether to keep the Paseo bot team (8 role bots that hand work
to each other), go back to one omp session with subagents, collapse pipeline
stages, and whether parallelism pays off at all.

The guiding source is Anthropic's
[Building agents: When to fold subagents into your main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)
(Diane Sarkis, 2026-10-22):

- Fold subagents into the main loop by default.
- Keep a subagent only for measurable context bloat, independent work that
  benefits from a throwaway fresh context, or a tool or instruction conflict.
- Split by context, never by role. An org chart of agents is the named
  anti-pattern: every handoff is a game of telephone.
- Merge stages that chain together, touch the same data, or are always called
  together. Fold one stage at a time and measure.

### Evidence (PuzzleBox, measured from transcripts, GitHub and the merge lane)

| | omp era (Nov 2–21) | bots era (Nov 21 – Dec 12) |
|---|---|---|
| Spend per week | ~$2.7k | ~$1.1k (estimated, ±20%) |
| Merged PRs per week | ~520 (tiny) | ~22 (PuzzleBox) |
| Cost per PR | $5.2 | $8.4–11.6 |
| Share of cost in subagents | 75–80% | 80% |
| Fix PRs as a share of all PRs | 17% | 39% (54–59% in the latest weeks) |

- A standard 6-ticket trunk feature opens about 38 context windows. About 24 of
  them exist only because of role splits. Context is compressed three times on
  the way from you to a worker (main, captain, worker), and the user is stopped
  at five gates.
- The bots made 805 `ask_bot` calls. 86% of bot sessions were spawned by another
  bot. Each handoff paid a ~32k-token cold start. Claude Code's auto-mode
  classifier refused the Lander's `merge_lane.py land` in 214 transcripts.
- The merge lane is not the bottleneck: enqueue to merge p50 is 3.5 min, the
  affected check 2.9 min. In the bots era it was starved (work arrived on 6 of 21
  days). Its real costs are re-enqueue churn after a red suite and flaky tests;
  in the omp era, 4–10 parallel lanes queued ≥1,418 build-slot minutes.
- 113 bug issues since Nov 17: 30 visual/layout, 27 logic, 19 motion/haptics,
  14 flaky, 12 state, 7 copy, 4 perf. Reviewers read diffs, not renders
  (PuzzleBox#2092 passed the design reviewer).
- Your experience: the bots felt slower with more stops; quality was on par;
  many bugs still reached you after review.

## Decisions

1. **Retire the bots.** Tag the `bots` branch tip as `bots-final` and freeze it.
   Bot files leave `main`. The Claude Code adapter stays on `main`
   (`claude/CLAUDE.md`, `claude/agents/`, `hooks/claude/`,
   `scripts/claude_install.py` without its Orca bot part), so the skills still
   run under Claude Code.
2. **Topology.** You talk to one orchestrator only: an omp session in Paseo, on
   Opus. It plans with you (intake, spec, prototypes, lens rounds), files your
   feedback (`file-tickets`), runs check sessions (one APK from `main`, one
   form) and asks the release question. At most two feature owners and one
   backlog worker run at once, each in its own worktree, all AFK. Owners never
   ask you: an open decision takes a default, goes into the decisions log, and
   comes back to you in the check session. Your check feedback goes to the same
   owner word for word.
3. **Sequential inside a feature.** The owner builds the plan checklist in order
   in one context. Subagents only for scout and research, goldfish lenses
   (concept, design, architecture) and one blind dual-verdict range review.
   `micro-architecture` stays the rule for small files; parallelism is
   something it allows, not something it requires. Parallelism now runs across
   features, not inside one.
4. **Skill merges.** Skills that always fire together in one context merge,
   with their depth kept in reference files. Skills used at other moments or in
   fresh contexts stay separate. Concretely:
   - `run-intake` + `draft-spec` + `write-tickets` become one planning skill: one
     question batch, one approval, a checklist in `plan.md`, one tracker issue
     per feature. Name it `plan-feature`, because the babysitter plugin already
     installs a global skill called `plan`.
   - The captain layer goes: a fresh owner session starts per milestone from a
     checkpoint file.
   - The per-slice reviewer and the separate re-gate fold into one
     `review-change` pass: mechanical gates plus one blind range review.
   - `deliver` absorbs `open-pr`.
   - Every policy has one canonical home; other skills link to it.
5. **Verification aimed at what escapes.**
   - Render matrix captures: 360dp phone and a tablet, light and dark, font
     scale 1.3, long strings. These are review captures read by the owner and
     the blind reviewer; they are not tracked in git.
   - Table tests over real data shapes before a release flag flips.
   - A device-only list: items that only a device can prove go straight into
     the check form.
   - A fix-of-fix tripwire: a fix PR for a fix PR stops the owner and forces a
     root-cause note.
   - No tracked golden images, now or later, unless you ask for them.
6. **Landing.** Small dark slice PRs on trunk. The owner lands its own slices
   through the lane script; there is no Lander agent. A red result is fixed in
   the same context and a flaky test is quarantined at once. PuzzleBox switches
   to `main-check: local`, as DueLight-preview already does.
7. **Permissions and hooks.** Every session and subagent runs with full
   permission. Hard blocks stay only for irreversible or cross-lane damage:
   killing Gradle, Java or the build slot; `gradlew --stop`; deleting shared
   caches; pushing tailnet addresses; force-pushing `main`. Everything else
   warns. The `build-queue` rewrite stays.
8. **Board.** The better-paseo Tasks board as it is, with no plugin code. Main
   sessions start through the "Omp Dev" profile so their subagents nest as child
   cards. Labels: `skills.role`, `skills.ticket`; titles like `[owner #42]`.
9. **Models.** Orchestrator, feature owners and the blind review run on Opus.
   If the weekly cost runs more than 50% over the cap, owners fall back to the
   tier table: Sonnet for standard features, Opus for deep ones.
10. **Kept on purpose.** The prototype loop, the feedback loop (`file-tickets`,
    check sessions, "Save this?"), architecture reviews (`design-architecture`,
    goldfish stage B, the blind range review), goldfish blind lenses, `tdd`,
    `diagnose-bug`, and overnight-style AFK defaults (now the owner's normal
    mode).

## Diagrams

- [Workflow v2: vertical feature owners](2026-12-workflow-v2/workflow-v2-topology.html):
  who talks to whom. Open it locally in a browser.
- [One feature, start to finish](2026-12-workflow-v2/workflow-v2-feature.html):
  19 steps and three user gates.

```mermaid
flowchart LR
  You -- the only chat --> Orch[Orchestrator<br/>Opus, Paseo]
  Orch -- frozen plan.md --> A[Feature owner A]
  Orch -- frozen plan.md --> B[Feature owner B]
  Orch -- bug pack --> W[Backlog worker]
  A & B -- ready for check + decisions log --> Orch
  A & B & W -- dark slice PRs --> Lane[Lane script<br/>main-check: local]
  Lane -- merge when green --> Main[(main)]
  Orch -- one APK, one form --> Device
  A & B -. research, lenses, final review .-> H[Fresh-context helpers]
```

Your gates per feature: (1) one question batch and one spec approval, (2) one
device check form, (3) the release question.

## Yardstick

The baseline is the bots era: ~$1.1k a week.

| Metric | Pass | Fail |
|---|---|---|
| Spend per week | ≤ +20% ($1.35k); up to +50% ($1.65k) is a stretch | > +50% |
| Tickets you accept on device per week | above the bots era | not above |
| Your stops per feature | ≤ 3 gates plus the check rounds | more |
| Fix PRs as a share of all PRs | below 39% | not below |

A weekly `skill-doctor` run on a Paseo schedule replaces the Coach bot and
reports these numbers. Judge after two full weeks. When a metric fails, roll
back the change that caused it, one change at a time, and measure again.

## Milestone checklist

Work in order. Every skill change follows `adopt-tool`: route it, wire every
skill that references it, update evals, `scripts/lint_skills.py` passes. Ship
skills with commit, push, then `npx skills add ivanDsky/skills -g -y -a '*'`.

### Retire the bots

- [x] **1. Archive.** Tag `bots-final` at the `bots` branch tip and push the tag.
  Disable the `paseo-bots` plugin. Retire the PuzzleBox `pipeline:bots` label
  (relabel open issues or close them with a pointer to this plan).
  *Acceptance:* `git ls-remote --tags origin bots-final` resolves; the plugin is
  disabled in Paseo; no open PuzzleBox issue carries `pipeline:bots`.
- [x] **2. Strip the bot layer from `main`.** Delete `claude/bots/` and
  `claude/bots.json`; remove the Orca bot part of `scripts/claude_install.py`
  (`install_bots`, `desired_files`, `sync_bot_skills`, manifest loading, state
  keys) and its tests; drop the bot lines from `scripts/update.sh` and the bots
  sections of `README.md`. Keep `claude/CLAUDE.md`, `claude/agents/`,
  `hooks/claude/` and the "Claude Code subagent" wording in skills.
  *Acceptance:* `rg -i "bots\.json|SOUL|orca/bots|ask_bot" -g '!skills/ui-ux-pro-max/data/**'`
  across the repo matches only this plan; `scripts/test_skills.py` and the hook tests pass;
  `claude_install.py` installs and uninstalls cleanly into a temp home.
- [x] **3. Port or close the unmerged branches.** For each, rebase onto `main`
  and open a PR, or close it with a reason:
  `skills/release-code-floor` (4e7196d), `skills/main-health-lock` (192d0fa),
  `bots-fixer/2097-no-yes-pipes` (cd82bc0, 8768eb9; check overlap with b473f76),
  `health/red-test-names`, `lane/event-log`, `overnight` (77c5f09, 1f5f65b:
  skill part only, drop the `bots.json` part).
  *Acceptance:* `git cherry origin/main <branch>` shows no `+` for any of the
  six, or the branch is deleted with its reason in the PR log.

### Fold the pipeline

- [x] **4. `plan-feature`.** Merge `run-intake`, `draft-spec` and `write-tickets`
  into `skills/plan-feature`, keeping their depth in `references/`. One ask
  batch with recommended answers, one approval, a checklist in `plan.md` (not N
  ticket issues) and one tracker issue per feature. The prototype loop and
  goldfish stages A and B are called from here. Delete the three old skills and
  migrate every caller, eval and README entry.
  *Acceptance:* `rg "run-intake|draft-spec|write-tickets" skills evals README.md`
  is empty; the routing evals for the old triggers now fire `plan-feature`.
- [x] **5. Remove the captain layer; owner lifecycle.** Rewrite
  `skills/start/references/lifecycle.md` around the orchestrator and AFK owners:
  a fresh owner session per milestone from a checkpoint file; at most two owners
  plus one backlog worker; owners never ask; a decisions log returned at the
  check session; feedback relayed verbatim to the same owner. Fold the
  defaults-logged, isolate-and-continue mechanics of `overnight` into this mode,
  and reduce `overnight` to the up-front grilling and the morning check.
  *Acceptance:* `rg -i captain skills` is empty; `start` triage routes a feature
  to orchestrator planning followed by an owner handoff.
- [x] **6. Owner implements sequentially.** Change `implement` from one fresh
  subagent per ticket to the owner working the `plan.md` checklist in its own
  context. Subagents only for `fan-out-research`/scout, goldfish lenses and the
  final review. `work-tickets` becomes the backlog worker: packs of up to 5, one
  at a time in one context, through `diagnose-bug`.
  *Acceptance:* `implement` and `work-tickets` contain no per-ticket implementer
  dispatch; their evals pass.
- [x] **7. One review pass.** Fold the per-slice reviewer
  (`review-change` lines ~30–35) and the `user-check` design re-gate into one
  `review-change` pass: mechanical gates, then one blind dual-verdict range
  review that reads the render captures. `user-check` keeps the hands-on loop and
  the check form. Fix the inconsistency where `effort-mapping.md` gives the
  standard effort one reviewer but `review-change` and `ship-to-trunk` force a
  thorough range review before every trunk release: one rule, written in
  `effort-mapping.md`.
  *Acceptance:* one reviewer dispatch per feature range; no "re-gate" section in
  `user-check`; the effort table and `ship-to-trunk` agree.
- [x] **8. `deliver` absorbs `open-pr`.** Move the PR body, stack and release-PR
  parts into `deliver/references/`. Owners land dark slices through the
  `ship-to-trunk` lane script; delete every Lander reference. Merge authority
  (what the agent may merge, what you approve) lives only in `ship-to-trunk`.
  *Acceptance:* `rg -i "open-pr|lander" skills evals README.md` is empty except
  for historical notes; the merge-authority rules appear in one file.
- [x] **9. One home per policy.** List the cross-cutting policies (voice, asks,
  merge authority, model routing, emulator-minimal, build identity, test
  policy, evidence) with their single owning file; replace copies elsewhere
  with a one-line link. Item 12 of the 2026-11-14 audit.
  *Acceptance:* the list lives in `start/SKILL.md` § Policy homes; a grep for
  each policy's key sentence finds it in one file.

### Gates, models, hooks, board

- [x] **10. Verification gates.** Render matrix captures (360dp, tablet, light
  and dark, font 1.3, long strings) as review evidence that is not tracked in
  git; data-shape table tests before a flag flip (`tdd` policy, `ship-to-trunk`
  flip precondition); a device-only list going into the `user-check` form; a
  fix-of-fix tripwire (`implement`, `diagnose-bug`).
  *Acceptance:* each gate has one home and a reviewer mandate in
  `review-change`; evals cover the tripwire trigger.
- [x] **11. Model routing.** `effort-mapping.md` "Tier → agent and model": the
  orchestrator, owners and blind range review on Opus; the fallback rule (more
  than 50% over the cap → owners on the tier table) written next to it. Model
  IDs stay in that one file.
  *Acceptance:* `rg "claude-(haiku|sonnet|opus)" skills` lists only
  `effort-mapping.md` (brand data in archify and design-taste excepted).
- [x] **12. Soften hooks.** Hard blocks stay for: worker-guard kill and
  `gradlew --stop`, worker-guard rm of shared caches, tailnet-leak on push, and a
  new force-push-to-`main` rule. Warn instead of block on: worker-guard
  `git add -A`, `yes` pipes, both apk-ship-guard rules (and stop matching
  prose), and tailnet-leak on commit. `build-queue` stays a rewrite. Unknown:
  whether omp's hook API has a warn result; research it before coding, and fall
  back to allowing the call while printing a notice in the tool result.
  *Acceptance:* the hook tests cover every block and warn path; the Claude
  adapter maps warn to allow plus a message.
- [ ] **13. Paseo conventions.** Document in `start` (or the `paseo` routing
  entry): main sessions start through the "Omp Dev" profile, labels
  `skills.role` and `skills.ticket`, title format `[owner #42]`, max two owners
  plus one backlog worker. Note the daemon 0.18.2 vs CLI 0.20.3 skew as an
  environment fact.
  *Acceptance:* a test launch shows owner cards with nested subagent cards on
  the Tasks board.

### PuzzleBox and measurement

- [x] **14. PuzzleBox landing.** Set `main-check: local` in
  `~/Projects/Android/PuzzleBox/PROFILE.md`; GitHub Main CI stops being the
  gate (release.yml stays). Quarantine the known flakes
  (`LinkedInPostBoardReadTest`, `TestSolveImmersiveE2ETest`) with tracking
  issues.
  *Acceptance:* one dark slice lands through the lane script with the local
  check only.
- [x] **15. Weekly measurement.** A Paseo schedule runs `skill-doctor` weekly
  and writes the yardstick table (spend, accepted tickets, stops per feature,
  fix share) to `docs/audits/` (untracked; it may contain device data). Record
  the bots-era baseline as week 0.
  *Acceptance:* the schedule exists and its first run produced the table.
- [ ] **16. First feature on v2, then judge.** Run the next PuzzleBox feature
  end to end on v2. After two full weeks, compare against the yardstick and roll
  back any change that fails it, one at a time.
  *Acceptance:* a judgement note with the numbers is appended to this file.

## Out of scope

- Tracked golden images.
- New Paseo plugin code.
- A daily digest.
- Per-role permission scoping. Messages between agents cannot prove that they
  come from you, so role scoping protected nothing.

## Progress

2026-12-12. Items 1–12, 14 and 15 landed on branch `workflow-v2`:
- Item 3. The six branches were closed, not ported. `main` already had newer versions of their content, or they were cherry-picked earlier (`5b9a5af`, `f315ba5`). Four superseded `audit/2026-11-18-*` branches and their worktrees were removed too.
- Item 13. The conventions are in `start/references/lifecycle.md` § Board conventions, with owner titles `[owner #<issue>] <slug>`. The board acceptance (owner cards with nested subagent cards) still needs a real owner launch.
- Item 14. PuzzleBox PR #2134 landed through `merge_lane.py` with the local check. Flakes were quarantined as #2132 and #2133.
- Item 15. Schedule `weekly-skill-doctor-yardstick` runs Mondays at 09:00 America/Toronto. Its first run wrote `docs/audits/2026-12-12-weekly-yardstick.md` as week 0: $181/week, fix share 56%.
- Item 16 is open until two weeks of v2 features have run.
