# Lens catalog

Each lens is a fresh subagent with one objective. The dispatch prompt names
the lens and points here; the subagent reads only its own section, the brief
file, and the repo. Knowledge skill = the existing skill whose method the
lens follows (the subagent reads that skill's SKILL.md). Every finding needs
evidence; "no findings" must list what was checked.

Hard rules: skill://implement/references/hard-rules.md.

Common ask for every lens: *find what is wrong, missing, or expensive from
your angle; cite evidence; propose one disposition; do not redesign the
feature.*

## Findings format

Per finding, in the findings file: id (`<lens>-1`), the claim in one
sentence, the evidence (repo path, doc URL, quoted brief line — a claim
without evidence is dropped), what changes if it is true, and one proposed
disposition: assumption · non-goal · success criterion · question.

## Parent anti-patterns

- Pasting conversation, rationale, or the author's preferred design into a
  brief — the lens then reviews the argument, not the idea.
- Showing one lens another's findings (they converge instead of covering).
- Treating the result as approval. It is input to the spec; the user's
  approval stays the gate.
- A lens with nothing new to say still reports "no findings, checked: …" with
  what it looked at; an empty file is not run.
- Running stage A before scope is confirmed, or more than 2 lenses unasked:
  one audited run produced 76 findings across 6 lenses on a scope that then
  collapsed to an MVP.

## Stage A — concept (input: hypothesis + hard constraints + out of scope)

Runs only after the user confirmed scope, at most 2 lenses (SKILL.md § 1).
A finding that re-adds an Out-of-scope item is declined, so spend the
effort inside the confirmed scope.

### reuse
- Objective: what already exists (in this repo, the platform, the stdlib, an
  installed library) that does part of this, and which part of the
  hypothesis can be cut without losing the point.
- Knowledge skill: `ponytail` (understand → reuse → adapt → extend → new code
  last). Evidence: repo search, project map, dependency list.
- Tension partner: best version (cut vs add).

### persona flows
- Objective: walk each persona through the first use, the happy path, and an
  interrupted path (back, kill, no network); name every point they stall,
  misread, or need something the hypothesis does not give.
- Personas come only from PROFILE.md's Product frame or ones the user named in
  the brief — never invented. At most 3; none available → lens is skipped and
  reported as not run (reason: no personas).
- Knowledge skill: `senior-ux`. Evidence: existing screens and flows in the
  repo the new flow must sit beside.

### data and migration
- Objective: what is stored, where, and what the change does to data that
  already exists — schema changes, migration and rollback, defaults for old
  rows, backup/restore, export/delete obligations, size growth.
- Knowledge skill: `senior-dev` (Room migrations are the usual case).
  Evidence: current schema, existing migrations, DAO/entity files.
- Skip-with-reason when the hypothesis stores nothing: report "no persistent
  data touched — checked: <where>", not silence.

### failure and resources
- Objective: how it behaves under process death, configuration change,
  permission denial, no/slow/flaky network, background limits, battery,
  rate limits or quotas, very large or empty inputs, and concurrent use.
- Knowledge skill: `senior-dev`; `android-env` for platform facts. Evidence:
  how comparable existing features in the repo handle the same failures.

### best version
- Objective: the generative counterweight. What would make this feel great
  rather than merely done — what small, adjacent additions give outsized
  clarity or delight, what the best comparable products do. Every suggestion
  carries a rough cost (cheap / moderate / costly) and is marked optional.
  It proposes; it never demands, and it never reopens a hard constraint.
- Knowledge skill: `apple-design`, `emil-design-eng`, `ui-ux-pro-max` for UI;
  `animation-vocabulary` to name any motion. Evidence: references the user
  gave in the brief, existing app style.
- Tension partner: reuse (add vs cut) — the parent records the tension; this
  lens does not self-censor to avoid it.

### verifiability
- Objective: for each likely success criterion, can it be proven without a
  device — JVM unit/semantic test, preview render, screenshot test — and what
  seam would make that possible (injectable clock/dispatcher, fake data
  source, stable test tags)? List what cannot, and the minimum human
  acceptance step for it.
- Knowledge skill: `tdd` (`references/android-testing.md` ladder). Evidence:
  existing test setup in the repo.

### agent output realism
- Objective: for any UI an agent fills (genUI blocks, ask forms, agent
  replies), what a real LLM will actually emit into it. Inject 3 realistic
  bad outputs: verbose or markdown-heavy (headings, pipe table, fence,
  nested list), too many or junk options ("Other", "Skip", "Not sure"),
  reasoning stuffed into the question, plus one long-label case. Render each
  at phone width and record what is cut, leaks raw, or buries the decision.
- Pass = hard numeric caps live in the schema and validator (question
  length, label length, option count, reserved labels, markdown allowlist or
  none), and an over-cap output is rejected at the tool boundary with an
  error naming field, cap, measured value and fix, so the model repairs it
  (about 2 repairs, then no render). Fail = limits only in the renderer
  (ellipsis, clamp, hidden scroll) or only as prose in the tool description:
  that is silent truncation, and the decision is lost. Reasoning needs a
  legal sink (a `note` field), label and stored value are separate fields.
- Knowledge skill: `senior-ux`. Evidence: the schema or spec text, the
  injected outputs and their renders (screenshots), one reference tool
  (Claude Code `AskUserQuestion`, Codex `request_user_input`, MCP
  elicitation) for how it enforces caps.
- Runs at stage A, in discussion-run stage B and in stage P, wherever agent
  output reaches the screen.

## Stage B — design (input: spec + module map + file maps)

### architecture
- Objective: module boundaries, dependency direction, and whether the file
  maps respect them; one-adapter seams with no forcing function; missing
  boundaries.
- Knowledge skill: `design-architecture` with
  `references/rules-architecture.md` (its scope gate: reusable UI components
  are graded against `micro-architecture`'s `ui-components.md` at the
  ledgered `ui-tier`, never handed a domain layer or ViewModel). Evidence:
  module map, imports in the files the slices touch.

### patterns
- Objective: does the design make part N+1 a new file where the spec's
  **Extension points** assumption says it should, and no further? Is every
  introduced pattern one the repo already uses (consistency) or has a named
  forcing function? Is the simplest pattern chosen (sealed/enum before
  Factory, registry before Abstract Factory)?
- Knowledge skill: `micro-architecture` (its pattern table).
  Evidence: existing variation points in the repo, the Extension points
  assumption.
- Tension partner: reuse (seam vs YAGNI) — the parent records it.

### file structure
- Objective: read each slice's file map: any line whose responsibility
  needs "and"; several public types in one file (rules-architecture 20,
  `structure-checks` exceptions list); a shared `when`/registry that several slices
  must edit; file scopes that overlap between slices;
  files that will exceed the size tripwire. In `trunk` runs: can each
  slice merge alone and dark — `flag:` named, live changes identified
  (`live:`), shared-file edits first-merged (`ship-to-trunk`/references/slicing.md)?
- Knowledge skill: `micro-architecture`, `structure-checks`
  (`references/rules-structure.md`). Evidence: the file maps and the files
  that exist today.

## Stage P — prototype (input: served pages + criteria + the user's notes)

Runs inside the prototype loop in checked mode, before the user sees the
page (SKILL.md § 1; none on a speed round). Disposition for every finding: a
page fix (name the frame id and the change) or a question for the user's
next round. A finding that contradicts a user note or `Decision:` line is
reported as a tension, never as a fix: user findings beat lens findings.

### spec fit
- Objective: does every frame meet every success criterion and A-item, and
  does any frame contradict one, re-add Out-of-scope work, or leave a
  criterion with no frame that shows it? Then: does each fix for the user's
  notes actually answer the note, or move the problem elsewhere?
- Knowledge skill: `senior-ux` (question 1: what decision is this screen
  for). Evidence: the criterion or note quoted beside the frame id.

### persona walk
- Objective: click through the served pages as each persona: first use, the
  happy path, and an interrupted path (back, empty data, error state); name
  every point they stall, misread, or cannot find the next step.
- Personas come only from PROFILE.md's Product frame — never invented. At
  most 3; none → not run (reason: no personas).
- Knowledge skill: `senior-ux`. Evidence: the click path as frame ids, and
  the existing app screens the flow must sit beside.

### UX and taste
- Objective: hierarchy, spacing rhythm, legibility, touch targets,
  contrast, phone vs tablet adaptation, motion values, and every PROFILE
  `## Taste rules` line; name what makes the frame feel off and the
  smallest change that fixes it.
- Knowledge skill: `senior-ux`, `ui-ux-pro-max`, `apple-design`,
  `emil-design-eng`; `animation-vocabulary` to name motion. Evidence: the
  frame id, the rule or heuristic broken, measured values where they apply.

### in-app integration
- Objective: does the page survive contact with the real app? Compare it
  with the existing screens: theme tokens, components that already exist,
  the navigation entry and back behavior, data the real models can supply
  (longest value, empty list, missing field), and states the page leaves
  out. A component prototype: is the in-app integration view present, and
  does the isolated page plus gallery cover every kind and state?
- Knowledge skill: `senior-ux`, `micro-architecture` (`ui-components.md`).
  Evidence: the app file or screen the page must sit beside, with the
  frame id and a screenshot of both.
