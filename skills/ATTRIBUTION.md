# Attribution

Installed-as-is skills keep upstream frontmatter; our additions live in the central `evals/` dir so upstream dirs stay re-vendorable.

| Skill | Upstream | Commit | License |
|---|---|---|---|
| design-taste-frontend | Leonxlnx/taste-skill | 12af471 | MIT |
| archify | tt-a1i/archify | e392089 | Apache-2.0 (+NOTICE, vendored in-dir) |
| ponytail-review / -audit / -debt | DietrichGebert/ponytail | 96608e0 | MIT |
| apple-design / emil-design-eng / animation-vocabulary | emilkowalski/skills | a81dbca | MIT |
| ui-ux-pro-max | nextlevelbuilder/ui-ux-pro-max-skill | 28b3b8d | MIT (Basic version) |

Adapt-tier skills (ponytail core mode, plan-feature question mechanics, tdd, scope-creep-detector, prototype) are ours; sources credited in each SKILL.md footer. `prototype` replaces the vendored mattpocock/skills `prototype` (MIT), keeping its throwaway-answers-a-question idea and variant switcher.

Adapt-tier, Apache-2.0: `goldfish-review`, `lenslp` (blind lens rounds) and the triage/convergence sections of `review-change/references/fix-loop.md` adapt concepts from google/elephant-goldfish-model (commit not pinned; fresh-context reviewers, anchored hypothesis, not-run rule). No upstream text is copied; lens prompts are ours.

Adapt-tier, Apache-2.0: `micro-architecture/references/ui-components.md` paraphrases the androidx Compose Component API Guidelines and Compose API Guidelines (androidx/androidx, `compose/docs/`, commit not pinned; requirement levels kept), and adapts ideas from chrisbanes/skills `compose-component-design` and `compose-state-and-effects` (commit not pinned). No upstream text is copied. Cited only, not adapted: Android developer docs (state hoisting, state holders), Bumble Tech "Refining Compose API for design systems" and Stream "Composition patterns in Jetpack Compose".

MIT: `design-architecture/references/rules-architecture.md` uses the five-part rule template and bias list of ciembor/agent-rules-books, Copyright (c) 2026 Maciej Ciemborowicz.

Ours: `ship-to-trunk` is authored for ivanDsky/skills. Cited only, not adapted: Ian Johnson "Trunk-Based Development with Short-Lived Branches" (dev.to/tacoda) and Igor Grieder "Agentic Git Workflow" (dev.to/igor_grieder). No text is copied.

Apache-2.0, external dependency (not vendored): `start` § Voice points at the `caveman` skill from JuliusBrussee/caveman (Copyright 2026 Julius Brussee), installed separately; its five-rule fallback floor paraphrases that skill's rules. No upstream text is copied.

Adapt-tier, MIT: `skill-doctor` adapts warpdotdev/common-skills `.agents/skills/skill-doctor` (commit 8792394), Copyright (c) 2026 Denver Technologies, Inc. Derived files: `references/scorer-{efficiency,code-quality,procedure-compliance,verbosity}.md` (close to verbatim, changes listed in each footer), the warp_compat formula section of `references/grading.md`, the filing bar in `references/root-cause.md`, and the SKILL.md scope/scratch-dir step. License text in `skill-doctor/LICENSE-warp-skill-doctor`. `scripts/omp_sessions.py` is written fresh; the upstream collector, renderer, icon and assets are not taken. Ideas only, no text: failure categories from skilljack-evals, the causation check from Anthropic skill-creator's analyzer, removal-first findings from SkillsBench. Not affiliated with or endorsed by Warp.
