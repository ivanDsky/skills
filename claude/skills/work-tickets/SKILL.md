---
name: work-tickets
description: >-
  Worker session for the shared backlog: atomically claim a pack of up to 5
  ready tickets matching a filter (area, type, epic, ids or words), work them
  one at a time in one context, each as its own small PR landed through the
  merge lane, move each to done or needs-check, then claim the next pack
  until nothing matches. AFK when the orchestrator launches it (Q and P log,
  no asks). Use when the user says
  "pick up tickets", "work the leaderboard bugs", "take #42", "grab what's
  ready in sync", or starts a worktree to drain backlog tickets.
interaction: mixed
requires: []
---

> **TL;DR** The backlog worker: claims packs of up to 5 matching ready tickets atomically, works them one at a time in one context (bugs through diagnose-bug), lands each as its own small PR through the lane, and never leaves a ticket claimed. AFK under the orchestrator (Q/P log); asks once after the claim only when the user runs it directly.
> **Related**: ~/.claude/skills/file-tickets/SKILL.md (upstream: files the tickets, runs the check batch), ~/.claude/skills/implement/SKILL.md (the owner's slice loop, reused per ticket), ~/.claude/skills/ship-to-trunk/SKILL.md (lane script, one PR per ticket, merge authority), ~/.claude/skills/diagnose-bug/SKILL.md (evidence ladder, fix-of-fix tripwire), ~/.claude/skills/review-change/SKILL.md (mechanical gates per ticket), ~/.claude/skills/start/references/lifecycle.md (AFK rules, decisions.md)

# Work tickets

You drain the shared backlog in this worktree. Other sessions do the same in
theirs, so every ticket you touch goes through the claim script. Tickets land
one at a time: the release cut never waits for you.

```
B=~/.claude/skills/work-tickets/scripts/backlog.py   # in this repo: skills/work-tickets/scripts/
ME=wt-$(basename "$(git rev-parse --show-toplevel)")
```

The backlog contract (backends, fields, states, commands):
[backlog.md](references/backlog.md).

## 1. Resolve the filter

The ask names an area, a type, an epic, ids, or plain words.
- Area, type, epic, ids → pass them to `claim` as `--area`, `--type`,
  `--epic`, `--ids`.
- Words ("the rotation bug") → `python3 $B list --frontier --search "…"`,
  then claim the matching ids. No match → `list --all --search` and report
  what state the ticket is in, for example `needs-info`, or claimed by
  another session.
- Nothing named → the whole frontier, highest priority first.

Before claiming anything, run `python3 $B list --state claimed`. Tickets still
claimed as `$ME` are from an interrupted run: resume them first (the ledger
and `git log` show how far each got).

## 2. Claim a pack

`python3 $B claim --as $ME --max 5 <filter>`. Exit 3 means nothing is left:
go to § 5. The claim is atomic between sessions on this machine. Never edit a
ticket's state by hand to claim it. A move or refactor series (tickets that
share `--series`) holds its area: while one of its tickets is claimed,
`claim` skips other tickets in that area and prints why on stderr
(`skipped <id>: area <A> held by series <S> (<ids>)`), so feature work
waits until the series lands instead of conflicting with it. The tickets
of one series are claimed and enqueued together (`ship-to-trunk` §
Decision rules).

A release ticket (`ship-to-trunk` lifecycle step 5) or leftover removal
ticket (step 6) is claimed as the whole batch: re-check fresh `origin/main`
for every other shipped-on flag and every open removal ticket, fold them
into the claimed ticket, and close each with a pointer. Never land one
flag's removal alone.

Then read every ticket of the pack and collect what only the user can
answer: a product or design choice, scope, a behavior the ticket leaves
open.
- Launched by the orchestrator (AFK, `start`/references/lifecycle.md § AFK
  rules): never ask. Reversible with a sane default → a `Qn` entry in
  `.scratch/backlog-$ME/decisions.md` (path absolute, main checkout), take
  the default, tag the dependent commit `Qn`. No safe default → the ticket
  goes `needs-info` (§ 4), the rest of the pack runs.
- Run directly by the user in their own session: ask them all once, right
  after the claim, at most 5 questions, recommended answer first and
  preselected. Answers go into the ticket note. An unanswered question makes
  its ticket `needs-info`; the rest of the pack runs. No questions → no form.
  The user says they are leaving → ask before they go; once they are away,
  every question becomes a `needs-info` note.

## 3. Land each ticket

One ticket at a time, in claim order (priority first), each through
`implement`'s slice loop (§ 2) in this same context, ledger
`.scratch/backlog-$ME/ledger.md`. No per-ticket subagents. Delivery is
always one ticket = one PR off fresh `origin/main`, whatever the run default: merged dark behind its flag, or live when it is a pure bug fix.
Who merges is `ship-to-trunk` § Merge authority, never a rule of this skill.
The gate is the required PR check, or under `pr-check: none` the
lane's local check (affected tests, or the suite) on the branch rebased onto fresh `origin/main`. Only a missing
consent line, a live change (invariant 7) or a release PR waits for the user.

Per ticket, before coding, note the plan from the ticket
([pack-loop.md](references/pack-loop.md) § Slice note):
- the DoD and its evidence command;
- the file scope;
- the flag: a user-visible change ships behind a release flag, off in
  release.

A `bug` ticket starts with `diagnose-bug`'s evidence ladder in this context,
minus its question batch: the ticket's repro steps stand in for the answers.
`diagnose-bug` § 0 Fix-of-fix tripwire applies before any code.

**Device-tuned bugs** (the fix depends on how it feels or looks on one
particular device: haptics, timing, rendering on a given model) iterate on
the branch before any PR, because each merged guess costs a PR and a lane
check:
1. You fix on your branch, build one check APK with `deliver`'s
   `ship_apk.py` (slug = ticket id), reports `device-check` with the build
   and the one thing to feel or look at, and stops. It opens no PR and
   enqueues nothing.
2. Run directly by the user: ask through the ask tool (Claude Code:
   `AskUserQuestion`; `start` § Waiting on the user); work the pack's other
   tickets first so the wait costs nothing. Launched by the orchestrator: no
   ask; the ticket goes `ready-for-human` with a note naming the APK, the
   branch and what to feel (not `needs-check`: that state means merged, and
   the check batch builds from main). The orchestrator hands the user that
   APK, and the user's words come back as `ready-for-agent` with the branch
   named in the note; whoever claims it next resumes on that branch. The
   pack moves on.
3. Not right yet: another round on the same branch with the user's words.
   Confirmed: finish the gates and push, and the ticket enters the lane as
   usual.
One ticket gives one PR. A further round after the merge needs a new user
report, which becomes a new ticket.

Overlapping scopes with another session's claim: finish yours; the lane's
rebase handles the rest.

## 4. Close every claim

No ticket stays `claimed` once its outcome is known.

| Outcome | Command |
|---|---|
| merged, logic proven by evidence | `set ID --state done --note "PR #N merged @ <sha>; <evidence>"` |
| merged, `hands-on` | `set ID --state needs-check --note "PR #N merged @ <sha>; flag: <Key\|none>; verify: <one line>"` |
| merged, device-tuned and confirmed on its check APK | `set ID --state done --note "PR #N merged @ <sha>; confirmed by the user on check APK <identity>"` |
| PR waits for the user (no consent line, or a live change) | `set ID --state needs-check --note "PR #N awaits your merge: <why>"` |
| an open question with no safe default, or the user is away | `set ID --state needs-info --note "<the question, with a recommended answer>"` |
| needs credentials, a device or a product decision | `set ID --state ready-for-human --note "<what and why>"` |
| blocked, failed twice, or out of time | `unclaim ID --note "<what was tried, where it stopped>"` |

Branch, commit subject and PR title follow the Names rule (`~/.claude/skills/implement/references/hard-rules.md`); the ticket id goes in the `Refs:` trailer, never the subject. GitHub backend: the PR body carries `Refs #N`. The ticket closes through
`set`, never through the PR keyword, because a hands-on ticket stays open in
`needs-check`.

## 5. Next pack, then stop

When every ticket of the pack has an outcome, claim again with the same
filter (§ 2). Exit 3 → stop and post one digest: per ticket its id, title,
outcome, PR, plus the `needs-check` count, so the user knows a check batch
is waiting in the feedback session (`file-tickets` § 3).

## Rules

- Only the orchestrator (or the user's own session) calls the ask tool. A
  backlog worker launched AFK logs Q and P entries (`lifecycle.md` § AFK
  rules) and keeps moving. Stop the run only for an irreversible or
  destructive operation: park it as a `Pn` and take the next ticket.
- Never claim beyond the filter, never steal another session's claim, and
  never work a ticket you did not claim.
- A ticket that turns out to be feature-sized (needs a spec): `set
  ready-for-human` with "feature: needs the /start chain", then move on.
- New problems found while working become tickets (`new`, filed the
  `file-tickets` way), never scope creep in the current PR.

Fresh skill for this repo's shared backlog; the pick-up loop follows
mattpocock's AFK agent loop (`ready-for-agent` lane), no text adapted.
