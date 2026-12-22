---
name: deepr
description: >-
  Deep research (code name deepr): splits one open question into 2 to 5 angles,
  measures the own product first, sends one fresh subagent per angle to primary
  sources, real products and studies, adds blind root-cause diagnosis, and
  merges everything into one ranked recommendation with evidence. Use when the
  user says "deepr", "deep research", "research this properly", "how do the
  best apps do this", or when something was judged not good twice and nobody
  knows why.
interaction: afk
requires: []
---

> **TL;DR** One open question → measure first, 2-5 fresh researchers on different angles, one merged and ranked recommendation on disk. Runs alone (`/deepr <question>`) or inside `start`, `prototype` and `overnight`.
> **Related**: skill://research (one narrow question, one agent), skill://fan-out-research (declared `Unknowns:` lines of a plan), skill://lenslp (iterate on what gets built from the result), skill://goldfish-review (blind lenses on a concept or design), skill://start (model routing, voice)

# Deep research

Turns "this is not good, find out what good is" into one page with a ranked
recommendation. Findings live in files; chat replies are status.

**Run alone:** needs only the question. No PROFILE.md, plan or ticket
required; no slug yet → take one from the question, files go to
`.scratch/<slug>/deepr-<n>/`. Asks nothing; an unclear scope becomes a stated
assumption in the brief.

## 1. Frame (parent, before any agent)

1. Copy the user's words verbatim, all rounds of them. They are the
   standard, not a summary of them.
2. List what is settled; agents do not reopen it.
3. Measure the own thing where it can be measured: font sizes on one screen,
   seconds, counts, errors. The number often confirms the complaint before
   research starts.
4. Earlier research on disk (`.scratch/**/research*`, `docs/`) → named in the
   brief as "read, do not repeat".
5. Visual or runnable subject → freeze a copy for the agents; the original
   may change meanwhile.

Done when: every angle in step 2 can be written as one question.

## 2. Split into angles

2-5 agents, each with a different question and different evidence:

| Angle | Brings back |
|---|---|
| outside structure | how the best products and published studies solve it: 3-4 structurally different models, not styles |
| own system vs outside | what the code or tokens really contain (file:line), what others use, a proposal in numbers |
| one hard part | rules, sizes, limits, edge cases in depth |
| blind diagnosis (1-2) | the THREE root causes by weight and the principle that repairs each; never a bug list |

Two angles that would open the same sources are one angle. Only one angle
left → `research` instead. After a second rejection by the user, blind
diagnosis is mandatory.

## 3. Brief and dispatch

Write `brief.md` once: the product in 3 lines, pages or files to open, the
user's words, measured facts, settled points, taste rules, and these rules:

- A claim has a URL that was opened, a file:line or a screenshot. Inference
  is marked; "not found" is said plainly.
- Primary sources first: makers' docs, changelogs, source, guidelines,
  published studies. Product pictures go to `refs/` with their page.
- File: short answer of 10 lines first, ≤180 lines, ends with a ranking and
  what would change it. Reply: ≤5 lines, status only.
- Write only the own file and `refs/`; close own browser tabs; kill no
  processes.

Dispatch all angles in one batch, fresh contexts, no shared state. The task
holds only its question, what to cover and its absolute file path — never the
conversation, never the parent's favourite. Web angles need a web-capable
agent. Models per `start`/references/effort-mapping.md; without it, the
stronger model for structure and diagnosis, the medium one for reading and
measuring.

## 4. Merge (parent, never delegated)

1. No file → not run; one re-dispatch, then report the gap.
2. Open the 2-3 citations that carry the recommendation. Dead or wrong → that
   claim is dropped.
3. Write `merge.md`: agreement · disagreements with a ruling and its reason ·
   dropped because it contradicts the user's words · recommendation in
   numbers · still unknown. At most 3 root causes; a long list hides them.
4. Inside a run: settled facts go into the plan with a link, one ledger line.

## 5. Hand over

- To the user, plain words: the cause, the recommendation, the one or two
  choices only they can make, the path. Sources on request.
- Something gets built from it → `merge.md` is the builder's brief and the
  result goes through `lenslp` before the user sees it.

Stop when the recommendation can be built without another guess. A second
research round only for a named open question.

Fresh skill, distilled from real prototype and redesign runs.
