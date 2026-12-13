# GLOSSARY

Motion effects are named with canonical animation terms — `animation-vocabulary` resolves vague descriptions to names; do not invent adjectives.

Canonical vocabulary for this skillset. Use these terms in tickets, specs, and replies; the Avoid column lists words NOT to use (they mean something else or blur distinctions). Source: T006 spec §6.

Repo-root GLOSSARY.md (T008: yes), format per term: one-line definition + `_Avoid:_` synonyms. Seed:

| Term | Definition | Avoid |
|---|---|---|
| Stage | One named step of the /start flow (orientation, plan, prototype loop, build, review, check, deliver). | phase |
| Effort level | fast / standard / thorough; quality-vs-speed setting. Per task by default (`thorough` = architecture/planning/big-view only); run default comes from PROFILE.md, per-session override wins for the default. | dial (retired, T005), mode |
| Tier | Per-slice `tier: mechanical / standard / deep / open`: how much judgment the work needs. The plan's highest slice tier picks the owner model at launch under the cost fallback, and the tier of helpers (`start`/references/effort-mapping.md, *Tier → agent and model*). `open` (Fable) is only for a big open design question the plan left open. Independent of effort level. | model tier, difficulty, size |
| Caveman voice | Terse register for chat, briefs, agent reports, ledgers and findings files: answer first, no ceremony, every negation and code/path/number verbatim (`start` § Voice, upstream `caveman` skill). Questions, warnings and persisted human docs stay plain prose. | brief mode, compressed style |
| Gear | `plan-feature` question batch size: focused (5–8) or deep (20–30). | mode |
| Care-axes | Ranked quality priorities in PROFILE.md; drive review order + rules-payload selection. | preferences |
| Run plan | start's output: stages × fires/skips × HITL/AFK × gates for one run. | agenda |
| Frontier | Backlog tickets in `ready-for-agent` whose `blocked-by` tickets are all `done` (`backlog.py list --frontier`); claims take only from it. | queue, todo list |
| Backlog | The one shared ticket store per repo, GitHub Issues or `<git-common-dir>/backlog/` (PROFILE `## Tracker`), read and written only through `work-tickets`' `backlog.py`; every worktree and session sees the same tickets. | tracker folder, `.scratch` tickets, issue list |
| Feedback session | A `file-tickets` session: the user talks, the agent files deduplicated tickets and runs the check batch; it never implements. | triage session, inbox |
| Backlog worker | At most one AFK `work-tickets` session in its own worktree: claims packs matching a filter, builds tickets one at a time in one context, lands each as its own PR; never asks, logs Q/P entries the orchestrator relays. Run directly by the user, it asks once. | worker session, ralph loop |
| Night brief | `overnight`'s frozen record of one unattended session: outcome, scope, acceptance, decisions, contingencies, envelope, environment, budget; amended only by appending. The owners know the user's night intent only through it. | handoff doc, plan |
| Ask-and-continue | The AFK question rule for owners and the backlog worker (`start`/references/lifecycle.md § AFK rules): a reversible question takes its default as a Q entry in `decisions.md` and the work continues, isolated so a "no" reverts it alone; an irreversible one parks as a P entry and the owner builds what does not depend on it. Never the blocking ask tool. | async ask, deferred question |
| Claim | Atomic move of a frontier ticket to `claimed` with `claimed-by`, made only by `backlog.py claim` under the backlog lock; released by `unclaim` or a state change. | assign, grab, take |
| Pack | Up to 5 tickets one `claim` call returns for a worker's filter; the next pack is claimed only when every ticket of the current one has an outcome. | batch (batch = the check batch), sprint |
| Agent brief | The body of a ticket filed by `file-tickets`: the user's words, expected behavior, acceptance, out of scope; behavior and contracts only, never file paths (a feature issue from `plan-feature` links its `plan.md` instead). | description, spec |
| needs-check | Backlog state of a merged hands-on ticket that waits for the user's check batch; ends in `done` or back to `ready-for-agent`. | in review, QA, awaiting verification |
| Check batch | One build from `main` covering every `needs-check` ticket, handed over in one message by the feedback session (`file-tickets` § 3). | UAT round, test build |
| Area | A ticket's kebab-case product surface label (`area:<name>`) that workers filter on. | component, module, epic |
| Tracer bullet | Slice cutting a narrow but complete path through every layer; demoable alone; S1 = thinnest walking path. | spike (spike = throwaway, different thing) |
| DoD | Per-slice checkable completion condition in `plan.md` (or per ticket in the backlog); no DoD, no slice. | acceptance criteria |
| Evidence | Artifact proving a DoD: command output, screenshot path, deploy output. | proof |
| Unknown | A declared open question on a slice or ticket that triggers research fan-out. | risk |
| Assumption | Unresolved point the agent decided, numbered (A1…) in the spec for review. | guess |
| Checkpoint | The one plan approval in `plan-feature`: spec, assumptions, scope matrix and slices in one message; the user's OK freezes `plan.md`. The only blocking gate before the build besides the question batch and the prototype loop. | correct-me-or-I-go |
| User check | The orchestrator's check session (`user-check`) after an owner says "ready for check": one build from main, one form with verify steps, the device-only list and the owner's decisions log; answers are `ok` or feedback by id. One per feature range, never per slice. | UAT, manual QA, demo |
| F-id | One numbered point of check feedback (`F1`…), quoted in the user's words and relayed verbatim to the same owner; outranks the plan and amends it. | comment, note |
| Fast fix | Retired in v2: the owner fixes check feedback at its normal quality bar, then the mechanical gates and the fix-of-fix tripwire run. | hotfix, quick fix |
| Stack layer | One branch + PR in a `gh stack` (one per slice, tracer bullet at the bottom); fixes land in the layer that owns the code, then `gh stack rebase --upstack` (`deliver`/references/stacks.md). | sub-PR, child PR |
| Teardown gate | 2 failed fix rounds or reviewer discretion → independent architect decides fix-forward vs redesign; carries only root cause, contracts, surviving tests. | rewrite, pivot |
| Dual-verdict review | Reviewer returns two separate verdicts: spec compliance + code quality; never merged. In v2 it runs once per feature range as the blind range review. | sign-off |
| Ledger | Append-only run log (`.scratch/<slug>/ledger.md`): rulings, slice closes; beats memory after compaction. | progress file |
| Resume file | `.scratch/<slug>/resume.md`, overwritten at each slice boundary: ledger pointer, live `Decision:` lines, open slices, next step, how to resume. Feeds each owner session and a relaunch after a stop. | checkpoint file (Checkpoint is the plan approval), handoff (omp `/handoff` compacts in place) |
| Orchestrator | The user's one omp session (Opus): plans with `plan-feature`, files feedback, launches owners, runs check sessions and asks the release question; the only session that talks to the user (`start`/references/lifecycle.md). | main agent, manager |
| Feature owner | One AFK agent per frozen `plan.md`, in its own worktree (at most 2 at once): builds the checklist in order in one context, lands slices through the lane, runs the range review, says "ready for check"; never asks the user. | captain, implementer, sub-orchestrator |
| plan.md | `.scratch/<slug>/plan.md`: the frozen plan of one feature: spec, assumptions, scope matrix, device-only list, checklist slices with DoD and evidence; `plan-feature` writes it, the owner works from it. | spec file, ticket set |
| Checklist slice | One `- [ ] S<n>` item of `plan.md`: one end-to-end capability with DoD, evidence and tier; one slice PR in trunk runs. Replaces per-feature tickets. | ticket, task |
| Frozen | `plan.md` after the user's approval (`Frozen: <date>` line); later changes come only from check feedback or a decision overturn, appended. | locked, final |
| Device-only list | The plan's list of checks only a real device can answer (haptics, camera, performance feel); the check form carries them; everything else is proven device-free. | manual test plan |
| decisions.md | `.scratch/<slug>/decisions.md`, the owner's AFK decision log: `Qn` entries (default taken, cost to undo) and `Pn` entries (parked, needs the user); read out in the check session. | question log |
| Blind range review | `review-change`'s one dual-verdict review of a whole feature range in a fresh context with no chat history, reading the diff, `plan.md` and the render captures; runs before "ready for check", never per slice. | final review, PR review |
| Render matrix | The device-free screenshot set every UI slice produces: phone 360dp and tablet, light and dark, font scale 1.3, long strings; captures stay untracked (`review-change`/references/render-matrix.md). | golden set |
| Data-shape table test | A table test over every persisted or remote data shape a flag flip reads, required before a release PR (`tdd`). | migration test |
| Fix-of-fix tripwire | A fix to code fixed within the last 4 weeks requires a root-cause note naming the missing gate before any code (`diagnose-bug` § 0). | regression rule |
| Ruling | Autonomous decision recorded as `Ruling: what — why — cost if wrong`. | decision log |
| HITL / AFK | Human-in-the-loop vs autonomous stage marking; declared in `interaction` frontmatter. | interactive / automatic |
| Prototype flag | Big-prototype triage outcome; same flow, reduced gates, DoD = question answered/demoable, carries `deploy: main/standalone/none`. | spike |
| Quick prototype | `prototype` skill output: one question → one throwaway self-contained HTML page in `.scratch/<slug>/prototype/`; no plan, no owner; ends in a handoff file and a direct port or `graduate-prototype`. | mockup, spike |
| Handoff | `<NN>-<task>.handoff.md`: verdict, chosen variant, tokens → theme, states, motion, copy, what was faked; the port's spec. | notes |
| UI contract | Frozen `.scratch/<slug>/contract/` of a UI feature: reference PNGs per screen × state × phone/tablet × theme, `acceptance.md`, `motion.md`, rulings in `contract.md`; UI slices carry `Contract:` and `Reference:` lines and the owner implements to it (`prototype`/references/contract.md). | mockup, design spec, golden |
| Prototype loop | The chain stage `start`'s redesign check opens (feature, bug or quick fix whose fix changes the look; opt-out "Prototype first?"): user rounds on contract pages, a stage P lens round after any round that is still off, exit only on the user's OK, "let's go" or "lens feedback irrelevant"; ends in the freeze (`prototype`/references/contract.md). | contract sitting, design review |
| Redesign check | `start`'s test for classes 1, 1b and 4: does the work change a screen, flow or motion with no approved contract fixing the look? Bugs count when the root cause is the layout or flow. Small UI fixes never count. | design gate |
| Stage P | `goldfish-review`'s prototype stage: spec fit, persona walk and UX & taste lenses on the served pages plus the user's notes; runs only inside the prototype loop after a not-OK user round; output is page fixes. | design QA |
| Deploy target | build-only (default), firebase, tailscale, local, or web-preview (tailnet-only build served for the user to try, never public); ordered list in PROFILE.md. | environment |
| Build identity | Per-install versionCode/versionName/APK name from deliver's allocator: one ledger in the git common dir shared by all worktrees, code never below the device's, no name ever reused. versionName `<semver>-<slug>.<n>` (plain `<semver>` only for a release); APK `<app>-<version_name>-<code>-<variant>.apk`. Semver bumps only on a release. | build number |
| Rules payload | Swappable `references/rules-*.md` carrying style/architecture rules; procedures stay generic (T008). | config |
| Component tier | Requirement level of the UI component rules for one module: `library` (design-system, shared by ≥2 features, or published; MUST) or `app` (feature-local; SHOULD). Inferred per module; ambiguous → `start` asks once, ledgered as `Ruling: ui-tier`. | strictness, mode |
| State holder (plain) | `@Stable class XxxState` + `rememberXxxState()` owning a component's UI state and UI logic; lives in composition, unit-tested headless. Not a ViewModel. | controller, presenter |
| Slot | A `@Composable` lambda parameter for a caller-varying region (`label`, `leadingIcon`); nullable with a `null` default when optional. | render prop, content param |
| `XxxDefaults` | The public object holding a component's default values and `colors()` factories, so wrappers can reproduce them. | style class, config |
| Development style | Per-project choice in `init-profile` question 9, recorded as PROFILE `changes:`: `default` (= `pr`: one PR or `gh stack` per run) or `trunk` (`ship-to-trunk`). Only the user switches it. | workflow mode, branching strategy |
| Trunk | `main`, kept releasable after every merge; in `changes: trunk` runs every slice merges into it as its own PR within hours (`ship-to-trunk`). | integration branch, develop |
| PR check | The CI workflow on `pull_request` that main's branch protection requires; the merge judge in trunk runs. PROFILE `pr-check: none` (opt-in, `init-profile` answer `trunk-local`) replaces it with the lane's local check on the branch rebased onto fresh `origin/main`; main's post-merge workflow is then the safety net. Absent → the required check. | CI gate, status check |
| Affected check | PROFILE `affected-check:`: the tests a change can break (`{files}` changed files, `{modules:<task>}` touched modules plus their dependents), run by `review-change` step 8 and the trunk lane instead of the full suite. The full suite runs on main's post-merge CI, for `--full`/`--red-fix` lane tickets, when a `full when:` file changed, and on an unexpected red main. | related tests, impacted tests, smart suite |
| Slice PR | One checklist slice's small PR (one concern, ≤ ~400 changed lines) branched from fresh `origin/main` and landed by the owner through the lane on a green check; never bumps the release version. | stack layer, partial PR |
| Release flag | Typed flag that keeps unfinished behavior dark: off in release builds, forced-on toggle in debug; added by the feature's first slice, turned on and deleted by the feature's release PR (one commit per flag); only flags a red suite kept, or flipped outside a release PR, wait for the batched leftover-removal ticket. Owned by `wire-dev-settings`. | feature toggle (ambiguous), kill switch (= ops flag) |
| Release PR | One per feature: removes the feature's release flags (on becomes the only behavior, old path deleted, one commit per flag) and bumps the version in its last commit; opened through the lane without merging, then merged only on the user's explicit Yes to "Release <X.Y.Z>?" after the check session. The range review already ran; there is no second review. | flip PR, launch PR, release branch |
| Live change | A change no flag can hide (schema migration, persisted format, manifest/permission, dependency bump); ships backward compatible in its own PR with user approval. | breaking change |
| Goldfish | Fresh-context subagent that has not seen the conversation; gets a brief file (hypothesis + hard constraints, or spec + file maps) and reviews one angle. | reviewer (reviewer = diff grader) |
| Lens | One goldfish angle with its own objective and evidence (reuse, persona flows, data & migration, failure & resources, best version, verifiability; architecture, patterns, file structure). Stages A and B run inside `plan-feature` before the approval, picked by the orchestrator by risk. | persona, checklist |
| Tension | Two lenses pulling opposite ways, kept visible with the parent's pick and why; never averaged. | conflict |
| Not run | A lens that produced no findings file; reported as missing coverage, never as clean. | skipped, passed |
| Standards block | ≤5 lines in a helper brief naming the rules the work must satisfy, picked by care-axes rank and slice shape. | rules dump |
| File map | Per-slice list of path — one-sentence responsibility in `plan.md`; "and" in a line means two files. | file list |
| Session audit | A `skill-doctor` run: one window of omp session transcripts turned into metrics, graded scores, verified findings and proposals. | retro (= one run's `retrospect`), review |
| Condensed transcript | The per-session digest `skill-doctor` writes for graders: user turns, asks, spawns, errors, compactions and replies kept, routine tool calls folded into counts, every line addressed by its JSONL line `#n`. | summary, log |
| Change unit | One delivered change inside a session (a merged slice or ticket, or a quick-task fix); the denominator for per-change cost and ask rates. | task, PR |
| Skills hash | Hash of the skills dir recorded per audit run; two runs with the same hash measure drift, not a skill change. | version |
| Proposal | A ranked, verified skill change from a session audit with `token_delta` and `success_metric`; lands only through `integrate-skill` path B after the user picks it. | suggestion, fix |
