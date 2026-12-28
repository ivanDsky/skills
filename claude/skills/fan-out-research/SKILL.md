---
name: fan-out-research
description: >-
  Spawns one research subagent per declared unknown and clears the slice blocker only when the findings file exists on disk with citations. Use when
  plan.md carries an Unknowns: block.
interaction: afk
requires: []
---

> **TL;DR** Spawns one research subagent per declared unknown until cited findings exist on disk; fires when plan.md carries an Unknowns block.
> **Related**: ~/.claude/skills/plan-feature/SKILL.md (declares Unknowns in plan.md), ~/.claude/skills/implement/SKILL.md (the owner fans research out as helpers)

# Fan out research

Resolve declared Unknowns with parallel fresh-context helper subagents, spawned by the feature owner (`start`/references/lifecycle.md § Roles). One file per
unknown; findings live on disk — chat replies are status, never findings.

## 1. Collect and triage

1. Gather every `Unknowns:` line in plan.md (and the spec, when separate).
   One line = one question = one subagent.
2. Contract: an unknown must be answerable from code, docs, or primary
   sources. Answerable only by user preference → that is an intake question,
   not an unknown: log it as a Q entry (reversible, default taken) or a P entry (irreversible) per `lifecycle.md` § AFK rules, and leave it out of the fan-out.
3. Cap the fan-out by effort level: fast → none (research only when a slice is actually blocked); standard → 1 per unknown, at most 3 in flight;
   thorough → full parallel. Over the cap → unknowns blocking the next slice go first, the rest queue; ledger a `Ruling:` line naming the queue.

## 2. Dispatch

1. One subagent per unknown, all dispatched at once, no shared state — a
   failed unknown costs one file, not the batch. Agent per
   `start`/references/effort-mapping.md's reviewer/research table: `scout`
   for code/repo questions, `general-purpose` for web/primary-source questions.
   Subagent thinking (spawn `effort`) follows the effort level (low /
   medium / high for fast / standard / thorough).
2. The brief is minimal — follow the template in
   [finding-format.md](references/finding-format.md): the question verbatim
   with its plan.md backlink, the ABSOLUTE findings path
   `.scratch/<slug>/research/<NN>-<topic>.md`, the citation rule (primary
   sources; every claim traces to its owner), and the reply contract
   (≤5 lines, status only). Never paste session history.

## 3. Verify on disk

1. A finding counts only when its file exists at the absolute path AND every
   citation in it resolves to a real file or URL. No file → the unknown is
   still open. Never accept a chat reply as a finding.
2. Missing file or dead citations → one re-dispatch; still nothing → the
   unknown stays open and the ledger carries the `Ruling:`.

## 4. Feed back

1. Answer resolves the unknown → edit plan.md: a resolution line under the unknown plus a link to the findings file. That clears the blocker. Every findings file is linked into plan.md before the dependent slice starts.
2. Answer forks the design → log a Q entry with the default taken (P when irreversible); never silently edit the plan toward a new design.
3. Answer kills the slice → strike it in plan.md with the reason and the findings link, and ledger a `Ruling:`.

## 5. Close out

1. Do not poll: hand back to `implement` and re-check blockers at each slice boundary.
2. Report one line per unknown — resolved / open / forked / killed + file
   path.
3. Debug on (PROFILE.md) → append the ≤4-line `.scratch/run-log.md` entry;
   `depth: not ok` when the fan-out topped the effort cap — always with the
   cause.

Adapted from mattpocock/skills (`research`), MIT.
