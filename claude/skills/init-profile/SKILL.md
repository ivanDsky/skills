---
name: init-profile
description: >-
  Interview once in one batch with recommended one-word defaults, then write
  PROFILE.md (project deltas only), check the global user layer at
  ~/.claude/CLAUDE.md, seed .scratch/ and the tracker, and add the one /start
  entry line to the harness config. Use on the first /start in a project
  without PROFILE.md, after installing the skillset (the skills CLI fires no
  hooks), when a session starts in a repo whose config is missing, or when the
  user says /setup or wants to set project defaults.
interaction: hitl
requires: []
---

> **TL;DR** Interviews once with recommended one-word defaults, then writes PROFILE.md and seeds tracker and scratch; fires on a project's first start.
> **Related**: ~/.claude/skills/start/SKILL.md (first run), ~/.claude/skills/structure-checks/SKILL.md (opt-in question 8; writes the `structure:` line), ~/.claude/skills/ship-to-trunk/SKILL.md (`changes: trunk`, the `merge dark slices on green` consent line)

# Init profile

One-time per-project setup. `npx skills add ivanDsky/skills` places files and
fires nothing — no hooks exist — so this ritual is the entire integration, and
its whole product is one line: "Work in this repo starts with /start."
Alias: `/setup`.

## Triggers

| Trigger | What happens |
|---|---|
| Install (`npx skills add`) | Files placed, nothing fires. Nothing runs until `/start` or `/setup` — never invent an install hook. |
| First `/start`, no PROFILE.md | `start` delegates here; after setup, re-triage the original ask. |
| New session, config missing | Same as first `/start`. |
| `/setup` | Manual re-run — idempotent, diff-first (step 5). |

## 1. Read state

1. `PROFILE.md` at project root: present → skip to the idempotent path (step 5).
2. `~/.claude/CLAUDE.md`: present, and does it cover the user layer (step 2)?
3. Harness config to host the entry line: append to whichever of project
   `AGENTS.md` / `CLAUDE.md` exists — never create both, never create the
   other; neither exists → create `AGENTS.md`; a harness with neither (e.g.
   prime-agent) → the session's prompt note.

## 2. Check the global user layer (once, ever)

`~/.claude/CLAUDE.md` holds the USER-level defaults every project inherits:
preferred stack, default platform, UI taste, hard style rules. Missing or thin
→ offer to create or extend it with a second small batch, same one-word
format. Never write project facts there. The project `PROFILE.md` holds only
deltas: deploy targets, testing style, effort default, and a platform override
only when the project differs from the user default. Precedence everywhere:
session override > project config > global layer > skill body > skill defaults.
An optional delivery default lives there as one line,
`- delivery: <default|trunk|trunk-local> for <project kind>` (e.g.
`- delivery: trunk-local for pet projects`); question 9 pre-selects from the
line that fits the project. Read it, never write it unless the user asks.

## 3. Ask ONE batch (intake style)

One ask-tool call carries the whole batch (`plan-feature` § 2: one entry per
question, recommendation first and marked; plain-text numbered questions
with arrow lines only when the harness has no ask tool). Lookups are never
questions: ask only what the repo and the global layer do not already
answer.

1. Care-axes rank — 3, most important first, each optionally with up to 2
   hard-rule sub-bullets. The rank order is the review priority order,
   selects the `references/rules-*.md` payloads, and picks which hard rules
   ride in each brief's Standards block.
2. Effort level: `fast | standard | thorough` — recommend `standard`.
3. Deploy targets, in order — recommend build-only (`- local: <run command>`).
4. Testing style: `tdd-fakes | tdd-real | smoke-only`, runner, seams.
5. Tracker backend for the shared backlog (`work-tickets`/references/backlog.md):
   `github | local`. `github` = GitHub Issues, visible from the web and
   phone; `local` = files in the clone's git dir, shared by every worktree
   on this machine, never committed. Recommend `github` when `origin` is
   on GitHub and `gh auth status` passes; otherwise `local`.
6. Platform override — only when the project differs from the user default.
7. Product frame — the agent proposes from the ask, the user confirms or
   edits: purpose in one line (what the app is for, what it says), who it is
   for, and the core loop (the main flow a user repeats). Understanding pain
   points and what users care about starts here — every later spec builds on
   this frame instead of re-asking it.
8. Structure checks — Kotlin/Android and web (SvelteKit/TypeScript)
   projects: opt in to `structure-checks` (Kotlin: Konsist tests plus
   detekt; web: ESLint plus dependency-cruiser — one class per file, size
   caps, layer dependencies, no agent comments, no mocking APIs)? Recommend
   yes; it adds dev dependencies and config. `yes` records the command under
   Testing style after `structure-checks` setup runs; `no` records
   `structure: none`.
9. Development style: `default | trunk | trunk-local`.
   - `default`: each run lands as one PR from its run branch, or a
     `gh stack` for big runs, merged after user-check and review. Records
     `changes: pr`.
   - `trunk`: every ticket is its own small PR into main, unfinished
     behavior merged dark behind a release flag, and the feature released
     by one release PR (`ship-to-trunk`). Records `changes: trunk` plus the
     consent line `merge dark slices on green`; `trunk-ask` records trunk
     without it, so every PR waits for the user.
   - `trunk-local`: trunk with local checks on the dev machine and no PR CI:
     the merge gate is the local suite on the branch rebased onto fresh
     `origin/main`. Records `changes: trunk`, `pr-check: none`,
     `main-check: local` with `main-check-cmd:` (the full check command), and
     the consent line `merge dark slices on green` worded "on green LOCAL
     suite (rebased onto fresh origin/main) + clean fast review; a red main
     stops merges".
   - Recommend, first match wins: the global layer's `delivery:` line for
     this kind of project (step 2); `trunk-local` when the project is solo
     (one committer, no collaborators on the remote) or a pet project and
     has no PR check that main requires; `trunk` when the repo already has
     such a check; else `default` (trunk's first run starts with the
     check-setup ticket).
   - `main` (straight to the default branch) and `ask` (start asks every
     run) stay available as typed answers.
10. Budgets: one question, `yes` accepts the recommended defaults (build ≤ 3
    min per slice, thinking/coding ≥ 60–70% of slice time, whole suite <
    60 s, full render matrix ≤ 30 s, one page render ≤ 5 s; the render rows
    only for projects with captures); rule: at 80% of a budget rework the
    slow part, never raise the limit. Writes the PROFILE `build budget:` line
    and a `docs/engineering.md` § Budgets table
    ([references/budgets.md](references/budgets.md)).

Send the batch and stop. Never a second batch.

## 4. Write everything

`PROFILE.md` at the project root, exactly this shape:

```markdown
# PROFILE.md — written by init-profile, read by /start

## Product (frame)
# purpose: <one line — what this app is for and says>
# users: <who it is for>
# core loop: <the main flow a user repeats>
# pain points: <what users struggle with that this addresses>

## Care-axes (ranked: what quality means here)
1. architecture/SOLID
   - one public type per file; part N+1 is a new file    # hard rules, ≤2 per axis: the rank picks which ride in each brief's Standards block
2. UI/UX                     # premium | standard
3. readability

## Effort
- level: standard            # fast | standard | thorough; override: /start <level>
- debug: off

## Platform & stack (deltas only)
# Preferred stack + default platform live in ~/.claude/CLAUDE.md.
# platform: <only when this project differs from the user default>
# stack: <only when this project diverges from the preferred stack>

## Version
- version: 0.1.0             # semver major.minor.patch; bumped ONLY when cutting a release on main (minor default), never per install or per landed change
- app-id: <applicationId>    # build-identity allocator (deliver): device versionCode lookup
- app-name: <AppName>        # APK prefix: <app_name>-<version_name>-<code>-<variant>.apk

## Review site
- publish: ask               # ask (default: start asks each run) | always | off

## Delivery
- changes: pr               # from question 9 (development style): pr (= default) | trunk (small PRs into main, ship-to-trunk) | main | ask (start asks each run)
# - pr-check: none   # written on a `trunk-local` answer: merge gate is local: `<suite>` green on the PR branch rebased onto fresh origin/main; CI on main only. Absent (default) → trunk waits on main's required PR check
# - main-check: <workflow file> | local   # optional, `pr-check: none` only: main's post-merge workflow watched by ship-to-trunk's main_health.py; absent → the `release:` workflow. `local` for a project with GitHub Actions off: the machine runs `main-check-cmd:` on each new origin/main tip and records main green or red
# - main-check-cmd: `<full check command>`   # `main-check: local` only: the project's full check, run by the ship-to-trunk watcher after each merge (it installs what it needs; log in `<git-common-dir>/agent-builds/main-check-<sha7>.log`); lane batches keep running only `affected-check:`
# - e2e: <command>   # when: <module globs, comma-separated>; optional, `pr-check: none` only: a slow end-to-end tier the ship-to-trunk lane appends to a batch's suite only when the batch touches a matching module or the shared build setup; `none`/`off` or absent → never
# - affected-check: <command with {files} and/or {modules:<task>}>   # full when: <globs, comma-separated>; the tests a change can break, run by review-change's step 8 and the ship-to-trunk lane instead of the suite. {files} = changed files, {modules:test} = touched modules + their dependents. Web: `pnpm lint && pnpm check && pnpm exec vitest related --run --passWithNoTests {files}`, full when lockfiles, tool configs, gate scripts. Gradle: `./gradlew assembleDebug {modules:test}`. Absent → the suite every time; main always gets the full check (CI, or `main-check: local`)

## Tracker                   # shared backlog: file-tickets files, work-tickets claims
- backend: github            # from question 5: github (GitHub Issues) | local (<git-common-dir>/backlog/)
# - repo: owner/name         # github only; absent → the origin remote

## Consent ledger            # what the agent may do without asking
- pre-approved: merge to main after green review; lint fixes; dependency bumps; secret-free fixture redaction; commit+push to the project repo
# - pre-approved: merge dark slices on green   # written on a `trunk` answer (not `trunk-ask`): agent merges dark/non-behavioral slice PRs on green check + clean fast review; release PRs and live changes still ask. `trunk-local`: "on green LOCAL suite + clean fast review"
# - pre-approved: versionCode allocation; merge order; re-record goldens in the ticket's own module; delete build dirs and the worktree's own outputs   # candidates, written when the user delegates them (start § Waiting on the user); never ~/.gradle or ~/Library caches
- always ask: public pushes; publish/delete; runs longer than ~30 min of dispatch; anything touching user data

## Taste rules               # optional: one line per visual rejection, written the same turn (start § Decisions and waiting); pasted into UI briefs and visual reviewers

## Environment facts         # stated once, never re-derived
- (device topology, e.g. tablet on LAN via tailscale, has no terminal)
- (review site must be LAN-exposed, not localhost)
- (artifact naming, theming defaults, version policy — project specifics)

## Deploy targets (in order; empty list = build-only)
- local: <run command>
# - firebase: <project id>
# - tailscale: <host>   # host only; the test device (name, address) lives in the gitignored PROFILE.local.md, never here (~/.claude/skills/deploy-tailscale/SKILL.md §2)

## Testing style
- runner: <command>
- approach: tdd-fakes        # tdd-fakes | tdd-real | smoke-only
- seams: <where tests attach>
- structure: <command | none>  # Gradle task or lint script running the structure-checks suite; set by structure-checks setup
- build budget: <one line>     # from question 10, text in references/budgets.md; the table lives in docs/engineering.md § Budgets
```

The four contract sections are Care-axes, Effort, Deploy targets, Testing
style — extra sections are allowed, never required. `## Version` is seeded
(`0.1.0`, plus `app-id`/`app-name` read from the app module) when missing
so every project ships named artifacts
(`<app_name>-<version_name>-<code>-<debug|release>.apk`). Setup on main
also lands the one-time Gradle wiring from
`deliver`/references/build-identity.md (versionCode/versionName read from
`-PagentVersionCode`/`-PagentVersionName`), so worktrees never edit build
files; `## Review site` is seeded
(`ask`) so each run can opt into the localhost review dashboard; `##
Delivery` is written from question 9 (`default` → `pr`, `trunk` and `trunk-local` →
`trunk`; `ask` only when the user typed it), so start never has to ask a decided
project PR-vs-trunk; `## Consent
ledger` is seeded with the defaults above (merge-to-main after green review
is the standard stop point — the agent never infers consent from silence;
the `merge dark slices on green` line is written only on a `trunk` or
`trunk-local` answer; `pr-check: none`, `main-check: local` and `main-check-cmd:` only on `trunk-local`)
and `## Environment facts` is seeded empty so one-time facts (device
topology, LAN exposure, naming) are captured instead of re-derived every
session; missing
sections are asked
about once. The effective platform
(override, else user default) routes the UI rules payload
(`rules-ui-<platform>.md`), the platform review axes, and the screenshot
source for fast-tier review — the UI verification ladder
(`tdd`/references/android-testing.md): JVM screenshot suites
(Roborazzi / AGP preview tests) first; emulator/device only at acceptance.

Then, in order:

1. Android project → `android init` (Android CLI: env setup + official
   android-cli skill) once, and note the CLI in PROFILE.md; skip on
   non-Android platforms.

1. `.scratch/` seed: create the directory if absent (run specs, ledgers,
   briefs; never tickets). Then the backlog:
   `python3 ~/.claude/skills/work-tickets/scripts/backlog.py init` (labels
   on GitHub, or the backlog directory).
2. The entry line: append exactly one line to the harness config from step 1 —
   `Work in this repo starts with /start.` No heading, no section, no hooks,
   no injection budget; ~0 tokens until `/start` runs.
3. Report in ≤5 lines: what was written where (PROFILE.md, global layer,
   entry line, `.scratch/`). Debug answered `on` → create
   `.scratch/run-log.md` (chain skills append one ≤4-line entry each).

## 5. Idempotent re-run (/setup)

Existing PROFILE.md → show the proposed edits as a diff and apply only
accepted lines; never overwrite care-axes silently. Missing pieces elsewhere —
global layer, entry line, `.scratch/` — get one offer each. Nothing to change
→ say so in one line. A PROFILE with `changes: ask` or no `## Delivery`
section gets question 9 offered once (development style), and one without
`build budget:` gets question 10; each answer is written back as a diff line
like any other edit.

## Decision rules

- **Missing section heals**: a chain skill that finds a missing PROFILE.md
  section asks once, writes the answer back, and moves on — it degrades
  silently and never points at `/setup`. This skill is the only place in the
  skillset with an explicit "run /setup" pointer; every other skill treats
  setup as a soft dependency.
- Effort default `standard`; the per-session `/start <level>` override always
  wins over PROFILE.md.
- A batch answer edits one file, never starts a re-interview: corrections to
  setup go through the same diff in step 5.

Adapted from mattpocock/skills (`grilling` — one-batch, yes-accepts-default
questioning; config-as-files) and obra/superpowers ("the bootstrap is the
entire integration"), both MIT.
