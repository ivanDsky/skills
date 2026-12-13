# Slicing — an ordered checklist for one owner

Read when sizing the checklist (SKILL.md step 9), when the plan nears ~25
slices, or when writing UI slices under a frozen contract. One owner builds the
checklist in order, in one context. A slice costs a TDD cycle, a render
capture and a lane merge, so cut fewer, bigger slices that each demo on their
own. Slices are not tracker tickets: they are lines in `plan.md`.

## Tracer-bullet order

Slice S1 is the thinnest end-to-end walking skeleton: every layer touched,
demoable on its own. Then narrow complete slices, earlier ones unblocking later
ones. A horizontal slice (all schema, then all API, then all UI) is never a
slice set; thin the slices instead. Prefactoring goes before S1.

`trunk` runs (PROFILE `changes: trunk`): every slice merges to main alone and
dark. S1 is the flag slice (release flag, off in release) and the walking
skeleton follows it; a shared-file edit (registry, DI module, nav graph,
`when` entry) is its own slice merged first; the one release step
(`Release <X.Y.Z>: turn on and remove <feature> flags`) is the last
checklist line, written up front, and needs the user's approval at the check.
Rules: `ship-to-trunk`/references/slicing.md.

## Default slice

One user-visible capability, end to end through one module chain (data →
domain → ViewModel → UI), demoable on its own. Never one layer. A capability
too big for one slice splits into a thinner capability (one state, one
variant, one entry point), never into layers.

## Merge the mechanical pieces

DI and nav registration, strings and resources, a gradle dependency, and the
call-site migration of the slice's own callers belong to the slice that needs
them. The merged slice takes the tier of its judgment core
(`start`/references/effort-mapping.md, *Tier → agent and model*) and keeps one
checkable DoD.

Stay separate only when:

- a shared file would be edited by several slices (registry, DI module, nav
  graph, `when` entry): one shared-wiring slice first, or the extension slot
  from `micro-architecture`; `trunk` runs always do this;
- a repo-wide migration would break the size ceiling: expand–contract batches,
  each `tier: mechanical`, old form deleted last;
- the change is a dependency or SDK bump, a persisted-format migration or a
  manifest/permission change: its own slice, user-approved
  (`ship-to-trunk`/references/slicing.md).

## Size

- Target: ≤ ~12 slices per plan. More → split the feature into milestones,
  each frozen and handed over on its own.
- Ceiling: ~600 changed production lines per slice. Tests, resources and
  generated files do not count. Split above it before freezing, into a
  thinner capability. `trunk` runs keep the tighter ~400-line cap, one concern.
- Floor: a piece under ~100 lines with no DoD of its own merges into the
  neighboring slice.
- Files: small files per `micro-architecture` still apply. Parallel-safe file
  scopes are no longer a goal; the owner works sequentially. The `files:`
  scope on a slice tells the owner and the blind reviewer where the slice
  lives, nothing more.

## Slice count gate

A plan over ~25 slices for a design the user has not validated is split.
Validated means one of: a frozen contract under `.scratch/<slug>/contract/`, an
approved and graduated prototype, or a change inside an existing shipped
design. When the gate fires:

1. Freeze only the prototype or contract milestone (`prototype`; the contract
   it produces is the freeze); deferred slices stay an outline under
   `## Later` in plan.md, not checklist lines.
2. The checklist for the rest is written after the freeze, against the frozen
   contract.
3. Say so in the approval ask; the reversible default is the split.

A validated design over ~25 slices is not split by this gate; it is cut into
milestones of ≤ ~12.

## UI contract lines

A slice that changes a screen under a frozen contract carries, after its
`files:` field:

```
Contract: .scratch/<slug>/contract/
Reference: <test name or capture> = reference/<screen>__<state>__<phone|tablet>__<light|dark>.png
```

One `Reference:` line per pair, paths relative to the contract directory. The
contract holds `contract.md` (prototype URL, freeze date, rulings),
`acceptance.md` (one line per screen × state), `motion.md` (confirmed motion
values) and the reference screenshots. Rules:

- Required for every slice under a frozen contract that renders UI; absent
  otherwise, never an empty placeholder.
- The slice's `acceptance.md` lines become its DoD material; motion values
  come from `motion.md` and are never re-tuned in the slice.
- A state with no reference screenshot has no `Reference:` line; say so in the
  slice instead of inventing a pair.
- The owner's render captures and the blind range review compare against
  these lines.

## Device-only list

Device and emulator checks are not slice DoDs. A slice whose DoD needs a device
either loses that DoD to a device-free equivalent (JVM screenshot suite,
`android preview render`, unit test; the testing ladder), or the item goes on
the plan's **Device-only list**. That list goes straight into the check form;
nothing waits on it during the build.
