---
name: micro-architecture
description: >-
  Feature- and task-level architecture — not app architecture. Splits work
  into small files/classes: open/closed extension (new behavior = new file, not edits to
  existing ones), single responsibility at the smallest useful grain (one
  interaction, one decision per file); file-disjoint scopes keep parallel work
  possible but are not required. Use when designing a feature, before cutting
  the plan checklist, when shared files keep colliding, or
  when designing a reusable Compose or Svelte 5 component or design-system
  API (slots/snippets vs params, Modifier vs component, where component state
  lives, XxxDefaults, library vs app tier).
interaction: afk
requires: [design-architecture for cross-app structure]
---

> **TL;DR** Design the feature so that adding part N+1 is a new file and part N is untouched; every file owns one small thing; small disjoint files keep merges clean and leave parallel work possible.
> **Related**: skill://plan-feature (the checklist's `files:` scopes and extension question), skill://implement (the owner builds the checklist sequentially), skill://design-architecture (cross-app structure — this skill stops where that one starts), skill://senior-dev (the judgment defaults), skill://structure-checks (mechanical enforcement of one responsibility per file; S6 component API), skill://goldfish-review (patterns and file-structure lenses at stage B), skill://user-check (check-round fixes keep this file split), skill://review-change (grades the component-API axis against references/ui-components.md), skill://preview-compose (components preview from parameters alone), skill://ship-to-trunk (`trunk` runs: additive slices, branch by abstraction, gate at the entry)

# Micro-architecture — the shape of one feature

App architecture decides where modules live and how they talk. Micro-
architecture decides how ONE feature (or one slice) decomposes into
files — optimized for three goals in order: extension without
modification, the smallest honest responsibility per file, and file-disjoint
scopes (so parallel work across features or inside one stays possible; an
owner works sequentially and does not need it).

## 1. File split

The file is the unit of change and of merge conflict. Before any code exists,
draw the file map:

- **File-disjoint units**: list the files each unit of work touches; units
  that touch the same file are ordered one after the other. Disjoint scopes
  let two features (or two workers) move at once without conflict; inside
  one feature the owner builds in order, so this is a bonus, not a rule
  (audited: five tickets serialized on one shared screen file — 107 minutes
  of pure wait that a different split would have avoided).
- **Interfaces cross slices only as exact signatures**: written once,
  verbatim, in the producing and the consuming slice. The producer owns the
  file; the consumer codes against the signature.
- **Shared surface is designed first**: the one file everyone would touch (a
  screen, a registry, DI wiring) is either built first in a tracer-bullet
  slice, or split so each unit owns a distinct slice (extension point + its
  own file). In `trunk` runs that shared edit (registry, DI module, nav
  graph, `when` entry) is its own tiny slice, merged first, inert or gated.
- **Shared append points are the conflict hotspot**: a hand-edited
  registry or barrel, an import list, a changelog, a `when`/`switch` ladder.
  Two parallel branches each appending one entry land on adjacent lines and
  conflict, and a clean merge can still break the build. Evidence: two agent
  PRs were open at once in 40.2% of 2,807 repos, and those co-active pairs
  cover 79.4% of agent PRs ([Xu et al.](https://arxiv.org/abs/2607.04697));
  a replay of 733 agent PR pairs conflicted on 179 (24.4%; 43.3% for pairs
  from different agents), with changelogs, CI workflows and import lines
  common overlaps, and one clean merge in 44 testable pairs broke the build
  with a duplicated object key
  ([gitta replay](https://gitta.io/research/replay-agent-pull-requests) —
  its authors sell a related product, so an interested party); 84.57% of
  human merge conflicts were edits to the same or consecutive lines, and
  members added in one text area conflict under line-based merge
  ([Accioly et al.](https://pauloborba.cin.ufpe.br/publication/2018understanding_semi-structured_merge_conflict_characteristics_in_open-source_java_projects/2018ESESemistructuredMergeConflictCharacteristics.pdf)).
  Remove the append point (§2) instead of scheduling around it.

## 2. Open/closed at file granularity

Adding part N+1 must mean: a new file and zero registration lines
(auto-discovery). A one-line registration is allowed only where discovery is
unavailable. Never modifying part N's logic.

- Prefer **registries, maps, and sealed hierarchies with per-entry files**
  over `when`/`if` ladders inside shared files. A new variant, provider,
  tool, or screen = a new class/file implementing the interface; the engine
  (the dispatcher that iterates the registry) does not change.
- The **engine/plugin seam**: common, stable core owns iteration and
  dispatch; each variant is a self-contained validating/behaving unit.
  Rules-as-self-contained-classes is the canonical shape — swappable,
  testable in isolation, O(n) to verify.
- If adding a feature requires editing two existing files, the split is
  wrong: extract the variation point first (that refactor is its own
  slice, done first).

### Auto-discovery recipe (removes the append point)

Web (Vite, SvelteKit): the plugin contract and an identity function live in
`core` (`src/lib/core/plugin.ts`); each plugin is a folder
(`src/lib/plugins/alpha/plugin.ts`) that default-exports the identity call;
the registry (`src/lib/plugins/registry.ts`) is one glob line.

```ts
export interface Plugin { id: string; title: string }
export const definePlugin = (plugin: Plugin): Plugin => plugin;
```

```ts
import { definePlugin } from '$lib/core/plugin';
export default definePlugin({ id: 'alpha', title: 'Alpha' });
```

```ts
import type { Plugin } from '$lib/core/plugin';
const modules = import.meta.glob<Plugin>('./*/plugin.ts', { eager: true, import: 'default' });
export const plugins: readonly Plugin[] = Object.values(modules);
```

A unit test beside the registry, with its own copy of the same glob, is
mandatory: ids are unique and each id equals its folder name
(`path.split('/')[1]` over `Object.entries`). Adding a plugin is then one new
folder.

- **Cost.** dependency-cruiser sees no edge from the registry to the plugin
  files (the registry has zero dependencies, each plugin zero dependents);
  layer rules still apply to the plugin files, which are in the cruised tree.
  The glob generic is an unchecked cast, which is why `definePlugin` types
  each file when authored. A lazy glob (the default) is async and splits
  chunks, so keep `eager: true` unless per-plugin chunks matter. Vite
  documents the glob as a compile-time transform
  ([glob import](https://vite.dev/guide/features#glob-import)); in Vitest 5.1
  it returned every match in sorted key order, SvelteKit prerender and build
  were not run `[unverified]`.
- **Measured.** In a scratch repo two branches each appending an import and
  an array entry conflicted; two branches each adding a plugin folder under
  the glob merged cleanly.
- **Kotlin.** A sealed hierarchy with one file per top-level variant, or a
  registration contributed from the variant's own file (a DI multibinding
  declared beside the variant) `[unverified]`. Not a hand-edited
  `META-INF/services` list: that is itself a shared append point.
- **Changelogs and lockfiles.** One fragment file per change instead of one
  shared file ([towncrier](https://towncrier.readthedocs.io/)); pnpm merges
  `pnpm-lock.yaml` conflicts itself when both sides are valid lockfiles
  ([pnpm](https://pnpm.io/git)). Keep other shared append-only files out of
  slices.

### Patterns that buy this (reach for these first)

| Pattern | Use it when | Why it simplifies agent work |
|---|---|---|
| **Strategy** | one behavior, many interchangeable implementations (validators, sorters, pricing rules) | each strategy is one file, parallel-writable; swap without touching callers |
| **Factory / Abstract Factory** | object creation scatters `if`-branches by type or platform | creation lives in one file; adding a type touches only the factory's registry |
| **Registry (plugin map)** | many self-contained units discovered by key | the canonical OCP shape: part N+1 = a new file and no registration line (auto-discovery); a hand-edited map line only where discovery is unavailable |
| **Command** | user actions / undoable operations / queued work | each command is one file with one `execute`; history, undo, queue come free |
| **Facade** | a subsystem with many parts behind one call site | consumers code to the facade; you can rewrite the subsystem without breaking agents working on consumers |
| **Adapter** | third-party or legacy API doesn't match your interface | the mismatch is quarantined in one file; swapping the dependency = new adapter |
| **Observer / Flow** | state changes must reach several unrelated listeners | producers and consumers are file-disjoint; new listener = new file, zero producer edits |
| **Template Method** | several variants share a skeleton but differ in steps | skeleton owned once; each variant overrides only its steps in its own file |
| **Chain of Responsibility** | a request passes through optional stages (middleware, interceptors, validation steps) | each stage is one file; insert/reorder without touching stages |
| **Specification** | business rules as composable predicates | rules are one-line-testable files; combine instead of nesting ifs |
| **Repository** | data access behind an interface | UI/domain code never touches the data source; fakes for tests are one file |

Rules of use: pick the **simplest pattern that makes part N+1 a new file** —
a registry beats Abstract Factory when one map line suffices; don't stack
patterns (Facade over Repository is common and fine; Factory inside
Strategy inside Command is a smell). In Kotlin, sealed classes + enums often
replace Factory/Registry entirely — one file, compiler-checked coverage.

## 3. Single responsibility — small enough to state as one sentence

Every file/class gets a one-sentence job description. If the sentence
contains "and", split it. The right grain is usually smaller than feels
natural:

- one **interaction** (drag-to-dismiss) per handler,
- one **decision** (which variant applies) per resolver,
- one **state machine** per owner — never two state enums in one file.

Why it matters beyond taste: small files are (a) trivially reviewable, so
the reviewer's diff read is real reading; (b) merge-trivial under parallel
agents; (c) testable without scaffolding for unrelated concerns.

## 4. Design order for a feature

1. Name the stable core (what part N+1 will NOT touch) — this is the
   engine/seam.
2. Define the extension interface (exact signatures, in one file).
3. List the variants/units; one file each; check they are mutually
   file-disjoint.
4. Build the core + one variant as a tracer bullet — end-to-end, tested —
   before the rest.
5. The remaining variants follow in order (or in parallel across owners);
   each adds files only.
6. Registration/wiring: none with auto-discovery (the glob finds the new
   file). Otherwise it lands in one closing slice (or was a one-line slot
   from step 2). `trunk` runs: the slot lands first instead, inert or behind
   the release flag.

### Trunk runs — every slice merges dark

- **Additive first**: new class/file/module beside the old one; callers
  switch in a later slice behind the flag.
- **Replacements**: branch by abstraction (seam over the old
  implementation → new implementation behind it → flag selects → old one
  deleted in the release PR); expand/contract for data and APIs.
- **Gate at the entry** (route, menu item, DI choice), never scattered
  checks. Rules: `ship-to-trunk`/references/slicing.md.

## 5. UI components — decompose by layer, not by Clean Architecture

A reusable composable has no business rules, so it never gets a use case,
mapper, domain model, or a ViewModel for its own state. Its seams are
building-block layers (`BasicTag` → `Tag`), hoisted state (`value` +
`onValueChange`, or a plain `@Stable` `XxxState` holder), slots, and
`XxxDefaults`. The rules, the state-owner and API-shape tables, and the
per-component file map are in
[references/ui-components.md](references/ui-components.md); a compiled
sample (Tag, TagGroup, headless holder test) is in
[examples/ui-component/](examples/ui-component/).

- **Tier first.** A design-system, shared or published module is the
  *library* tier (rules at MUST); feature-local components are the *app*
  tier (SHOULD). Infer it per module; `start` asks once when ambiguous.
- **One component, several files.** `Tag.kt` (composable + previews),
  `TagDefaults.kt`, `TagColors.kt`, `TagGroupState.kt` (+
  `rememberTagGroupState`). These files are disjoint, which keeps merges clean; create only the files
  the component needs.
- **Ask before building**: if callers compose it from public blocks in a few
  readable lines, it is not a component.
- **Svelte 5.** The same layering holds: one `.svelte` file is one
  component, snippets replace slots, callback props replace events, and the
  state-owner ladder ends in a plain class holder in a `.svelte.ts` file. The
  rules (W1–W10) and which of them the web engine enforces are in
  [references/ui-components.md](references/ui-components.md#svelte-5-components).

## Anti-patterns

- **Hot file**: every slice touches the same screen/viewmodel — split the
  screen into per-feature composable files.
- **Breadth-first prototypes**: many variants of every axis built before a
  narrow-down gate (audited: ~7 tickets of churn, user kept two). Build
  one variant per axis, let the user pick, then fill.
- **Interface by conversation**: signatures negotiated in agent messages
  instead of written in a file both slices cite — the audited source of
  merge conflicts and stale handoffs.
- **expect/actual by reflex** (KMP): platform-gating chosen without
  checking the KMP constraint actually applies — cost a dead-end detour.
  Check the constraint first, then choose the mechanism.
- **Clean Architecture inside a component**: a use case or ViewModel for
  expanded/selected state. UI-only state belongs to the composition or a
  plain holder (`references/ui-components.md` rule 6).
- **Hand-edited append point**: every new variant adds an import and a list
  entry to the same registry, barrel, changelog or `when` ladder. Adjacent
  insertions conflict, and a clean merge can still break the build.
  Auto-discover (§2) or give each change its own fragment file.
