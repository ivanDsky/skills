# Reviewer prompts and verdict templates

Read this before dispatching the blind range reviewer or the visual lens.

## Blind range brief (minimal, never session history)

The reviewer starts cold: no chat, no process narrative, no author
explanations. It gets only:

- The voice line from `start` § Voice (short-note thinking, caveman report),
  hunks, spec quotes and file:line refs verbatim.
- `plan.md` path (goal, numbered assumptions, scope matrix, checklist DoD).
- Range diff command + commit list (`git diff <base>..<tip>`,
  `git log <base>..<tip> --oneline`).
- The renders directory `.scratch/<slug>/renders/` (UI ranges).
- Ledger `Decision:` lines whose scope the diff touches, and any fix-of-fix
  root-cause note.
- Care-axes (ranked) + the payloads they select: `design-architecture`'s
  `rules-architecture.md`, `rules-code-style.md` (a comment-slop or
  swallowing-catch finding is Important by default), and, when the diff adds
  or changes a public composable, `micro-architecture`'s `ui-components.md`
  with the module's tier.

## Questions, in care-axes order (one report, each axis ≤ 400 words)

- (a) spec breaches: quote the plan line each finding violates; every checklist
  DoD met / partial / missing / not asked for, with the proving hunk or render
  path;
- (b) quality against the rules payloads and care-axes;
- (c) scope creep: behavior in the diff nobody asked for;
- (d) file structure and patterns: real files vs the checklist file scopes,
  `structure:` result, Extension points assumption, forcing function per
  introduced pattern;
- (e) component API per public composable/state holder/`XxxDefaults`, findings
  tagged `[library]`/`[app]` plus rule number;
- (f) architecture and dependency direction (Critical on a break);
- (g) senior-dev design questions (what happens on the second caller, the empty
  case, the failure path; what would be hard to delete);
- (h) renders: open every capture; overflow, long strings, dark, tablet, font
  1.3;
- (i) data-shape table tests exist where a flag flips; fix-of-fix note honored.

## Verdict template

```
## Spec compliance
Verdict: ✅ | ❌ | ⚠️ cannot-verify
Per numbered assumption and checklist DoD: met / partial / missing /
not asked for — each with the proving diff hunk or capture path.

## Standards
Verdict: Approved | Needs-fixes
Findings by grade (Critical / Important / Minor), each with the owning diff
hunk, the care-axis it threatens, and a stable id (R1, R2 ...).

## Coverage
axis — what was checked — count (`structure: 14 new/moved files vs file
scope, 0 findings`). No evidence → cannot-verify.
```

Rules: the axes are never merged or reranked; a verdict without quoted
evidence is cannot-verify, not ✅; no plan → skip the spec axis and say so; a
UI finding graded without opening the captures is cannot-verify; Android
findings without the applicable CLI check are cannot-verify. Findings land in
`.scratch/<slug>/review.md`.

## Visual lens (thorough)

Fresh context again. Sees only the render captures and prototype references
(no diff). Reports per screen/state: what is wrong, where, which matrix cell;
motion and microinteraction notes proposed against the named design skills.
Same finding ids and grades.
