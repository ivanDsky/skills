# Fix loop and teardown

Read this when range-review findings go back to the owner, or when the
teardown gate fires.

## Fix round

1. The owner that wrote the code fixes the findings in its own context
   (`.scratch/<slug>/review.md`); never spawn a fresh fixer, which re-reads
   everything the author already holds. Critical and Important findings
   only — Minors are never fixed in-round; ledger each as
   `Ruling: minor <what> deferred — <why>`.
2. Re-check only the fix diff (`git diff <pre-fix-sha>...HEAD`), at most
   once per finding: did each finding actually close, and did the fix break
   anything inside the already-reviewed surface? The owner checks it itself
   against the finding text; a second blind reviewer is dispatched only when
   the fix diff is structural (new module, moved boundary) or the finding was
   Critical. Never a full re-review. A fix whose diff touches only comments,
   KDoc or docs closes without re-check. UI fixes re-capture the affected
   render matrix cells.
3. A round fails when any Critical/Important finding survives or a new one of
   the same grade appears. Count failed rounds per module in the ledger.
4. A finding still open after its one re-check is its second failure: the
   owner stops fixing it, never a third round, and picks one, ledgered as
   `Ruling:`: the teardown gate below, a tier up for the next attempt
   (`start`/references/effort-mapping.md escalation), or a parked decision
   (`Pn` in `decisions.md`) when the fix needs a spec decision. The owner
   never asks the user; the parked item returns at the check session.
5. A fix for something that was itself a fix trips the fix-of-fix wire
   (`diagnose-bug` § Fix-of-fix tripwire): root-cause note before code.

## Triage — what the owner may do with a finding

Each finding gets exactly one response, recorded in the findings file:

- **FIX** — change the code; the default.
- **CONTEST** — only with evidence the reviewer could have read (a spec
  assumption number, a ledger Ruling, a test, a line in the diff). "I wrote
  it that way" is not evidence. A finding that says the work is hard to
  understand is never contestable — fix the unclear part.
- **ESCALATE** — the finding is right but the fix changes a spec decision or
  an interface other slices rely on: ledger a `Ruling:`. Reversible →
  take a default and log a `Qn` in `decisions.md`, dependent work in its own
  commit; irreversible or on the never-list → park it as `Pn` and continue.
  The owner never asks the user; the log returns at the check session
  (`start`/references/lifecycle.md).
- **DECLINE** — out of scope for this change; allowed only for a Minor, with
  the ledger line `Ruling: minor <what> deferred — <why>`.

A contest the reviewer cannot refute from the cited evidence closes the
finding; one it can refute makes it a FIX.

## Convergence

- Findings keep stable ids across rounds, so a fix is checked against the
  same id, not a reworded copy.
- Keep a settled list (closed, contested-and-accepted, declined): a re-review
  does not re-raise a settled id without new evidence.
- A reviewer or lens that failed, timed out, or could not be dispatched is
  **not run** — never counted as a clean pass. Report it as not run and name
  the missing coverage.
- Churn: the same location flips between findings across rounds, or fixes
  keep reopening each other → stop looping and feed the teardown gate below.

## Teardown gate

Fire `assess-teardown` when a module hits 2 failed fix rounds (before round 3),
or once at reviewer discretion with a logged reason. The brief carries only:
module path, spec excerpt, fix-round history from the ledger, open findings —
never the transcript, never the full fix diffs.

On `fix-forward`, the bounded plan re-enters the fix loop. On `clean redesign`,
the rebuild inherits only root cause, interface contracts, and surviving tests;
old fix diffs are not reused. Either way the verdict is reported to the user.
