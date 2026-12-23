# ivandsky-skills

My personal skillset for AI coding agents — one flow, small composable skills
in the open [Agent Skills](https://agentskills.io/specification) format.
Install it, run `/start`, and the right stages fire: you plan a feature with
one orchestrator session (one question batch, prototypes when the look
changes, one approval), an AFK feature owner builds it in its own worktree,
one blind review grades the whole range, and you check it on your phone
before anything ships.

## The flow

```
you ──> orchestrator (one session, the only chat)
          plan-feature: questions ──> [prototype loop] ──> lenses ──> ONE approval ──> plan.md
          ──> feature owner (AFK, own worktree, ≤2 at once)
                implement: checklist in order, TDD, render captures, dark slices landed via the lane
                review-change: mechanical gates + one blind range review
                ──> ready for check + decisions log
          user-check: one build from main, one form ──> feedback verbatim to the same owner
          deliver: release PR ──> "Release X.Y.Z?"
conditional: map-codebase (unmapped repo) · prototype mode · teardown gate · backlog worker (≤1)
```

In Paseo, an **ask agent** (`ask-agent`) sits beside the orchestrator while
owners run. Every question, approval and summary for you goes on its queue; it
shows you short forms and sends your answers back, so the orchestrator never
waits in a form.

Owners never ask you: an open decision takes a default, is logged in the
plan's `decisions.md` with what it would cost to undo, and comes back to you
in the check session, where you confirm or overturn it. Inside a feature the
owner works sequentially in one context; subagents run only for research,
the blind range review and the teardown architect. Parallelism runs across
features. The review runs only the tests the change can break; the full
suite runs as main's post-merge check. You read code last, in the PR.

Stages are conditional and effort-scaled: the effort level (fast / standard /
thorough, set per project in `PROFILE.md`, overridable per session) maps to
helper thinking, review tier, and which gates block. Prototypes are a flag
on the same flow, not a second process. When a module fails its second fix
round, an independent architect decides fix-forward vs teardown.

**Shared backlog.** Features take the chain above. Bugs and one-shot fixes go
through a shared backlog instead: GitHub Issues, or files in the clone's git
dir, chosen per project at `init-profile`. A feedback session
(`file-tickets`) turns whatever you say into deduplicated tickets and never
implements. The backlog worker (`work-tickets`) claims packs of up to 5
matching tickets atomically and lands each as its own small PR, merged
dark. Tickets that need your eyes wait in `needs-check` until one batched
build. A release cuts `main` as it stands, and unfinished tickets roll over.

```
feedback session ──file──> backlog ──claim pack──> backlog worker ──PR merged──> done | needs-check
     └────────── check batch: one build, your replies ──────────────────────────────────┘
```

## Skills

**Flow (fresh, authored):**
`start` (triage, topology, policy homes) ·
`plan-feature` (the orchestrator's planning: prior-art scan, one question batch, spec with numbered assumptions and a scope matrix, prototype loop and goldfish lenses before ONE approval, a frozen `plan.md` checklist with DoD and evidence per slice, one tracker issue per feature, owner handoff) ·
`implement` (the feature owner's build loop: checklist in order in one context, TDD, render captures, each dark slice landed through the lane) ·
`user-check` (the check session: one build from main, one form with the owner's decisions log; feedback relayed verbatim) ·
`review-change` (mechanical gates + one blind dual-verdict range review per feature) ·
`deliver` (build identity, deploy targets, PR bodies as a 2-minute read, per-slice `gh stack`, the release PR) · `map-codebase` · `fan-out-research` ·
`deepr` (deep research: one open question → measure first, 2-5 angles with fresh researchers plus blind root-cause diagnosis, one ranked recommendation; runs alone) ·
`lenslp` (lens loop: blind lenses with real tasks, fixed by one builder, before you see it; 1 round by default, up to N overnight or on a whole app; runs alone) ·
`graduate-prototype` · `assess-teardown` · `init-profile` · `integrate-skill` ·
`diagnose-bug` (bug reports: evidence ladder, user-time-last) ·
`file-tickets` (feedback session: deduplicated backlog tickets, batched hands-on checks; never implements) ·
`work-tickets` (backlog worker: atomic pack claims, tickets one at a time in one context, one dark PR each; GitHub Issues or local backend) ·
`ask-agent` (one agent per project opens every form: the others queue questions and summaries and keep working, answers come back word for word; a hook blocks the ask tool for everyone else) ·
`overnight` (unattended session: evening grill until every decision and contingency sits in a night brief, owners run in their normal AFK mode overnight, then one morning check) ·
`design-architecture` (SOLID payload, wired into spec/implement/review) ·
`preview-compose` (previews + animation preview verification) ·
`deploy-firebase` (test users + APK distribution) ·
`deploy-tailscale` (device registry + APK sharing)
`wire-dev-settings` (reactive Firebase flags, dev menu, Showkase playground) ·
`review-site` (one-file localhost review dashboard: changes, screenshots, diagrams, test report) ·
`android-cli` (Android CLI routing: device-free preview renders, Studio analysis, docs, emulator/device control, Journeys, Crashlytics signals) ·
`android-env` (session bootstrap: PATH, local.properties, worktree git, device connect, Gradle triage, Studio modal handling) ·
`web-env` (web/Node session bootstrap: runtime + package-manager resolution, env files, ports, lockfiles, dev-server triage, Playwright evidence) ·
`svelte-kit3` (SvelteKit 3 / Svelte 5 rules: removed Kit 2 APIs, `#lib` imports, runes-only logic classes testable without a DOM, SSR-safe construction, UI SDK beta gotchas; uses the third-party `svelte-core-bestpractices`, `svelte-code-writer`, `ui-sdk` skills, installed with `npx skills add sveltejs/ai-tools` and `vercel-labs/ui`) ·
`deploy-cloudflare` (Worker + static assets, D1, Rate Limiting, Turnstile, secrets; a public deploy only on the user's explicit go in the session; needs the third-party `wrangler` skill from `cloudflare/skills`) ·
`senior-ux` (UX engineering method: framework-judged pixels, measured references, A/B on user hardware, tokens with computed floors, walk-every-state) ·
`micro-architecture` (feature-level file split: small files, open/closed one-file extension with auto-discovered registries, single responsibility per file; parallelism allowed, not required; reusable Compose and Svelte 5 component API — library/app tier, slots/snippets vs params, Modifier vs component, state owner ladder, `XxxDefaults`, with a compiled Compose sample) ·
`senior-dev` (judgment defaults: verify before trusting, smallest correct change, reproduce before fixing, own mistakes) ·
`adopt-tool` (one-pass capability adoption checklist: verify → route → wire → mandate → navigate → eval → demo → ship from repo) ·
`goldfish-review` (fresh-context lenses on a concept, design or prototype before code: reuse, persona flows, data, failure, best version, verifiability; architecture, patterns, file structure; spec fit, persona walk, UX and taste — concept and design lenses run inside `plan-feature` before the one approval, picked by risk; prototype lenses run through `lenslp` before you see a checked round) ·
`structure-checks` (two engines, one rule set: Konsist + detekt on Kotlin, ESLint + dependency-cruiser on SvelteKit/TypeScript — one class per file, hard size and complexity caps, layer dependencies, no agent-written comments, no mocking APIs, shrink-only ratchet, opt-in component-API check — the mechanical backstop for file structure, readability and fakes over mocks) ·
`ship-to-trunk` (trunk-based delivery: every checklist slice a small PR the owner lands through the lane within hours behind a release flag; the one home of merge authority; live changes backward compatible and user-approved, one release PR per epic turns the flags on, removes them and bumps the version on one explicit user Yes to "Release <X.Y.Z>?"; a leftover ticket removes any the release left) ·
`prototype` (quick throwaway prototype: one task → one self-contained HTML page, 2-3 switchable variants judged with senior-ux on your phone, one subagent per task + an index page; small picks ported straight into the app, big ones through graduate-prototype; in the chain, the prototype loop whenever a feature or bug fix needs a redesign: your rounds until you say go, a `lenslp` round before each checked round, then a frozen contract)

**Adapted (owned text, credited sources):**
`ponytail` (smallest-change governor) · `plan-feature` question mechanics from
mattpocock/skills · `tdd` (fakes-over-mocks payload) from obra/superpowers ·
`scope-creep-detector` from awesome-llm-apps · `goldfish-review` from
google/elephant-goldfish-model (Apache-2.0) · `prototype` from
mattpocock/skills (MIT) · `skill-doctor` (session audit: omp transcript
metrics, graded scores, verified skill-line findings, ranked change proposals
it never applies) from warpdotdev/common-skills skill-doctor (MIT)

**Installed as-is (vendored, attributed — see skills/ATTRIBUTION.md):**
`design-taste-frontend` · `archify` · `ponytail-review` / `-audit` / `-debt` ·
`ui-ux-pro-max`

Design knowledge ships here too — `apple-design`, `emil-design-eng`,
`animation-vocabulary` (vendored from emilkowalski/skills, MIT), plus
`ui-ux-pro-max` for stack-specific guidelines. Every skill carries routing
trigger cases in `evals/` (one file per skill). Flow skills name the moment to
reach for expertise and descriptions route the rest; the repo is
self-sufficient — no other skills need to be installed.

## Configuration

- **Global user layer** (`~/.agents/AGENTS.md`): preferred stack, default
  platform, UI taste, hard style rules — written once, checked by `init-profile`.
  One optional line sets the delivery default per kind of project, which
  `init-profile` question 9 pre-selects:
  `- delivery: trunk-local for pet projects` (`default`, `trunk` or
  `trunk-local`).
- **Project** (`PROFILE.md` + `docs/agents/*.md`): deltas only — deploy
  targets, testing style, effort default, tracker config.
- **Feedback loop**: corrections end with `Save this? [p]roject config |
  [s]kill update | [n]o` — project-local exceptions or durable skill fixes
  (which land only through `integrate-skill`'s lint + trigger-case gate).
- **Debug run log**: `debug: on` makes every skill append a ≤4-line entry to
  `.scratch/run-log.md` — what fired, what it contributed, what went too deep
  and why.
- **Voice**: chat, briefs, worker/reviewer reports, ledgers and findings
  files use the caveman voice (`start` § Voice; install upstream once:
  `npx skills add JuliusBrussee/caveman --skill caveman -g`). Questions,
  warnings and persisted human docs (PRs, specs, tickets) stay plain prose.
- **Model routing**: each ticket's `tier:` picks agent, model and spawn
  effort from one table (`start`/references/effort-mapping.md).

Precedence: session > project > global user > skill defaults.
Vocabulary: [GLOSSARY.md](GLOSSARY.md).

## Layout

```
skills/<name>/          # one directory per skill
├── SKILL.md            # required: YAML frontmatter + instructions
├── references/         # optional: detail docs, loaded only when needed
└── scripts/            # optional: helper scripts the instructions call
    └── tests/          # pytest suites + fixtures from real inputs; lint runs them
evals/<name>.json       # routing trigger cases (>=3 positive, >=2 near-miss)
hooks/pre/*.ts          # versioned omp guard hooks (install: § Hooks)
hooks/claude/*.ts       # Claude Code PreToolUse entries running the same hooks (§ Claude Code)
hooks/test/             # bun tests for the hooks
claude/agents/*.md      # Claude Code subagents: reviewer, goldfish, scout, security-reviewer, sonic
claude/CLAUDE.md        # omp → Claude Code term map, installed into ~/.claude/CLAUDE.md
docs/skill-template/    # copy to skills/<name>/ to start a new skill
scripts/lint_skills.py  # ported from awesome-llm-apps (Apache-2.0); no argument = every skill
scripts/test_skills.py  # runs every skills/*/scripts/tests with pytest (lint calls it)
scripts/claude_install.py # installs the Claude Code pieces (tests: scripts/tests/)
scripts/update.sh        # one command after git pull: omp skills, then Claude Code
```

## Writing a skill

1. `cp -r docs/skill-template skills/my-skill` — the `name` must match the directory.
2. Frontmatter rules:

   | Field | Rules |
   |---|---|
   | `name` | required; lowercase `a-z`, `0-9`, hyphens; matches the directory |
   | `description` | required; say what it does **and** when to use it ("Use when..."). Empty description = the skill silently never loads. |
   | `interaction` | our extension: `hitl` (stops for the human), `afk` (runs alone), `mixed` |
   | `requires` | our extension: external tools the skill needs; `/start` checks before routing |

3. Keep `SKILL.md` small (≤ ~1.5k tokens): decision rules, not prose. Push
   detail into `references/*.md` behind "read X when Y" pointers.
4. Every skill gets `evals/<name>.json` trigger cases; routing failures are
   fixed by editing the description, never the eval.
5. New and changed skills land through `integrate-skill` — lint PASS required.
6. Every script ships with pytest tests under `scripts/tests/`, with fixtures
   captured from real inputs (real PROFILE wording, real `gh`/`adb` output;
   identifiers scrubbed). `python3 scripts/lint_skills.py [skills/<name>]`
   runs them, so a failing script test fails lint. Uses `pytest` when
   importable, else `uv run --with pytest`; neither available fails lint.

## Distribution

```bash
npx skills add ivanDsky/skills
```

## Hooks

Hooks block only irreversible or cross-lane damage and warn on everything
else; they are versioned here instead of living only in `~/.omp`. A warning
lets the call run and adds a notice to the agent's context.

| Hook | Blocks | Warns |
|---|---|---|
| `hooks/pre/worker-guard.ts` | `pkill`/`killall` of Gradle/Java/Kotlin/build-slot, `gradlew --stop`, `rm` or `find -delete` of `~/.gradle`, `~/Library`, `~/.android` or an ancestor, force-push to `main`/`master` (`--force*`, `-f`, `+main` refspecs) | `git add -A`/`--all`/`.`, any `yes` pipe (use the command's `--yes`/`-y` flag), a commit subject, PR title or new branch name that breaks the Names rule (`type(module): what changed`, `<type>/<feature>-<short>`) |
| `hooks/pre/ask-guard.ts` | the ask tool, for every agent except the project's ask agent while one is registered (`ask-agent`) | — |
| `hooks/pre/tailnet-leak-guard.ts` | a `git push` whose added lines carry a Tailscale address (100.64.0.0/10) or a `*.ts.net` name | the same on `git commit`; device data belongs in the gitignored `PROFILE.local.md` (deploy-tailscale § 2) |
| `hooks/pre/apk-ship-guard.ts` | — | raw Taildrop copies and `adb install` of APKs without a canonical build-identity name (deliver); real command positions only, never prose or heredocs |
| `hooks/pre/build-queue.ts` | — | rewrites agent `gradlew` and `ship_apk.py` calls, and `bash <abs path>.sh` scripts that run gradlew, through `~/.local/bin/build-slot` (a machine-wide build queue outside this repo; without it the hook does nothing) |

Install (omp loads every `.ts` in that directory) and test:

```bash
mkdir -p ~/.omp/agent/hooks/pre && cp hooks/pre/*.ts ~/.omp/agent/hooks/pre/
bun test hooks/
```

`scripts/update.sh` re-runs the `cp`; the installed copy is not a symlink. Limits are listed at the top of each hook.

## Claude Code

The skills are written for omp; the same checkout also runs under plain
Claude Code. `scripts/claude_install.py` writes only `~/.claude` and its store;
omp never reads those, and `~/.agents/skills` stays the omp install.

Claude Code sees a small shared set (`SHARED_SKILLS` in the script), nothing
else. A skill list costs context at every session start, so scoping matters.

- Store: `install` copies `skills/`, `hooks/` and `claude/` to
  `~/.local/share/ivandsky-skills`, and links every other skill in
  `~/.agents/skills` (caveman, mattpocock, orchestration, …) into its `skills/`.
  All links and hook commands point there, so deleting or moving this checkout
  breaks nothing, and `skill://<name>` resolves there for every skill, installed
  or not.
- `~/.claude/skills`: the shared set only. Other symlinks are removed (their
  original targets are kept in `~/.claude/.skills-bots-install.json`, a name from
  before the bot layer was removed); real directories are reported and left.
- Settings: one `PreToolUse` group (matcher `Bash`) in `~/.claude/settings.json`
  runs `hooks/claude/<hook>.ts` with bun. Each entry imports the omp hook from
  `hooks/pre/` unchanged through `hooks/claude/adapter.ts`: a block becomes
  `permissionDecision: "deny"`, a warning becomes `additionalContext`, a rewrite
  becomes `updatedInput`. `USER_SETTINGS`
  in the script turns off claude.ai synced skills (`syncClaudeAiSkills`),
  bundled skills (`disableBundledSkills`) and the built-in `plugin-authoring`
  skill (`skillOverrides`). Other keys and hook groups are left as they are,
  and every write backs the file up to `settings.json.pre-bots-<timestamp>`.
- Subagents: `claude/agents/*.md` symlinked into `~/.claude/agents/`.
- Note: `claude/CLAUDE.md` goes into a marked block of `~/.claude/CLAUDE.md`. It
  maps `skill://` paths and the omp tools (`task`, `todo`, `ask`, `eval`,
  `local://`, …) to their Claude Code equivalents, so the skill text keeps one
  wording for both harnesses.

Update everything after a `git pull` (idempotent):

```bash
scripts/update.sh            # npx skills add + update (omp), hook copies, then claude_install.py install + status
SKIP_OMP=1 scripts/update.sh # Claude Code only
```

New machine: install Claude Code and bun, clone this repo, install omp's skills
once (`install` refuses a shared skill that exists neither here nor in
`~/.agents/skills`), then run `scripts/update.sh`:

```bash
for s in ivanDsky/skills mattpocock/skills JuliusBrussee/caveman emilkowalski/skill vercel-labs/skills tw93/Mole; do
  npx skills add "$s" -g
done
```

```bash
python3 scripts/claude_install.py install
python3 scripts/claude_install.py status      # drift: missing/extra skills, hooks, note
python3 scripts/claude_install.py uninstall   # restores settings, links and CLAUDE.md; removes the store
python3 -m pytest scripts/tests/test_claude_install.py
```

The store is a copy: changes in this checkout reach Claude Code only after
`install`. Limits: the hooks see Bash calls only; skills with
`disable-model-invocation: true` (pick-ui-library, review-animations, handoff)
are installed but only typable as `/name`, never listed to the model; a
subagent always gets Claude Code's git status snapshot (goldfish lenses are
told not to use it).

## Planning

This repo plans its own evolution with the **wayfinder** skill: a shared map
plus decision tickets on a private local markdown tracker (`.scratch/`, kept
out of the repo). Conventions: `docs/agents/issue-tracker.md`.
