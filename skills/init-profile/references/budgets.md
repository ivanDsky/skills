# Budgets

Read when question 10 (budgets) is answered, and when `implement` re-measures.
A budget is a named limit every change meets or improves. The rule is the
same for all of them: at 80% of a budget, rework the slow part (the build, the
test, the design); never raise the limit. Numbers are re-measured after each
feature, so a drift shows up as a row, not as a complaint.

## Defaults (one question, `yes` accepts)

| Metric | Budget | Applies to |
|---|---|---|
| Build time per slice (compile, tests, checks, renders) | ≤ 3 min | every project |
| Thinking and coding share of slice wall time | ≥ 60–70% | every project |
| Whole local test suite | < 60 s | every project |
| Full render matrix | ≤ 30 s | projects with render captures |
| One page render (with a page filter) | ≤ 5 s | projects with render captures |

A project without renders drops the last two rows. The user may edit any
number in the answer; a typed number replaces the default, nothing else
changes.

## What init-profile writes

1. PROFILE `## Testing style`, one line:

   `- build budget: build ≤ ~3 min per slice (compile, tests, checks, renders); thinking/coding 60–70% of slice time; over budget → fix the build, never skip checks; at 80% of any budget in docs/engineering.md § Budgets → rework the slow part; re-measure after each feature and update that table`

2. `docs/engineering.md` § Budgets (create the file or the section when
   missing, never touch other sections):

   ```markdown
   ## Budgets
   Limits every change must meet or improve. Reaching 80% of one is the signal
   to rework the slow part, not to raise the limit. Re-measure after every
   feature and record the numbers.

   | Metric | Budget | Last measured |
   |---|---|---|
   | Build time per slice | ≤ 3 min | not measured |
   | Thinking and coding share of slice time | ≥ 60–70% | not measured |
   | Whole local test suite | < 60 s | not measured |
   ```

   plus the two render rows when they apply. "Last measured" carries the date,
   the machine and the numbers (`19 Dec 2026, M1 Pro: 31–56 s`).

## Re-measure (after each feature)

`implement` § 3 does it: take the timings from the lane and build logs
(`<git-common-dir>/agent-builds/`, `~/.gradle/build-slots/runs.jsonl` when
`build-slot` runs the builds), compute the slice-time shares from the ledger,
update the "Last measured" cells, and at ≥ 80% of any budget file one ticket
that reworks the slow part (a filter, fewer or faster tests, parallel pages).
An unmeasurable row stays `not measured`; never invent a number.
