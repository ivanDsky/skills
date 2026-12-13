# plan.md format

The one artifact `plan-feature` produces. Lives in the MAIN checkout at
`.scratch/<slug>/plan.md`; an owner in a worktree addresses it by absolute
path and ticks its boxes. Plain prose, no file paths in Goal or Assumptions
(they rot). Frozen by the user's one approval; after the freeze only boxes
tick and `Ruling:` lines go to `ledger.md`; a change of scope is a new
approval.

```
# <Feature title>
Frozen: <YYYY-MM-DD>
Effort: fast | standard | thorough
Tracker: <issue id> <title>

## Goal
Problem from the user's side, the solution as behavior, success criteria
(checkable), visual direction for UI work, Out of scope, deploy flag for
prototype runs.

## Assumptions
Shown: A1.. UX-visible, concrete, checkable.
Assumed: `assumed: <decision> — <why>` internal lines. Features add an
`Extension points` line.
Hard constraints: stack, deadlines, "must not" statements; facts only.

## Scope matrix
Surface × setting table, no empty cell (omit when no setting or mode changes).

## Contract
.scratch/<slug>/contract/ | none

## Checklist
- [ ] S1 <title> — DoD: <one checkable condition> — Evidence: <re-runnable
  command with exit code, or the render captures> — tier: mechanical|standard|deep
  — files: <scope>
- [ ] S2 ...

## Device-only list
- <item only a device can prove>

## Unknowns
- <one open question per line; each becomes one research subagent at the
  owner's start, or a default logged in decisions.md>

## Later
Deferred slices outline (count gate only).
```

Slice rules: ordered, S1 the walking skeleton, ≤ ~12; DoD and Evidence
mandatory (no DoD → thin or split until one exists); a slice that adds or
moves files also carries "structure checks green" with the `structure:`
command as Evidence; UI slices carry the capture command (render matrix) and
`Contract:`/`Reference:` lines under a frozen contract; `trunk` runs add
`flag: <Key> | none` and `live: <what> — <why backward compatible>`. Tests
follow `tdd` § What to test, what not to. A `tier: open` slice names its
unresolved design question. Fields in full: SKILL.md step 9 and
references/slicing.md.
