---
name: tdd
description: Implement every feature and bug fix test-first — write one failing test, watch it fail, add the minimal code that passes, refactor while green — and own the test policy of what to test and what not to. Use when building or changing behavior in code, when the user says TDD, test-driven, red-green-refactor, test first, or failing test, when writing tests before implementation, when deciding which tests, goldens or flake fixes a change needs and which are redundant, when a red test may be flaky and needs measuring before quarantine, or when reproducing a bug as a test.
interaction: afk
requires: []
---

> **TL;DR** Implements every change test-first — failing test, minimal passing code, refactor while green — and owns the what-to-test policy including data-shape table tests before a flag flip; fires on TDD, red-green-refactor, bug repro as test, or "which tests does this need".
> **Related**: skill://review-change (render matrix, data-shape gate), skill://ship-to-trunk (flip precondition), skill://implement (owner execution), skill://diagnose-bug (bug repro), skill://preview-compose (screenshot tests), skill://structure-checks (structure suite or web lint as evidence), skill://goldfish-review (verifiability lens)

# TDD

No production code without a failing test you have watched fail. A test written after the code passes immediately, which proves nothing.

## Cycle

For each behavior, in order:

1. **Red.** Write one minimal test for one behavior — "and" in the name means two tests. Clear name, real code, literal expected value, assertion on real behavior (never on a stub).
2. **Watch it fail.** Run that test. It must fail because the feature is missing — not error on a typo, import, or fixture. Fix and re-run until the failure is the expected one.
3. **Green.** Write the smallest code that passes. No extra options, no early generalizing.
4. **Watch it pass.** Run the touched module's (or file's) tests, not only the new one. Report and fix every failure they show, including ones you did not cause. Never the full suite: `review-change` runs the affected tests once per feature range after its fix loop converges, main's CI runs the full suite after merge, and only an unexpected red main brings it back locally.
5. **Refactor.** Remove duplication, improve names, extract helpers. Tests stay green; add no behavior.
6. Repeat from 1 for the next behavior.

## Decision rules

- Test passes on the first run → it tests existing behavior. Rewrite it for the new one.
- Code got written before its test anyway → delete it and implement fresh from the test. Keep no "reference" copy. The code-first cases under Exceptions are the only way around this.
- Need to explore first → explore freely, throw the exploration away, start the cycle on what you learned.
- Bug report → the first failing test reproduces it; the fix follows the cycle. A fix without its test is not done.
- Test is hard to write → the design is hard to use. Simplify the interface; do not force the test.

## Exceptions

Only discarded throwaway prototypes, generated code, and pure config changes skip the cycle. If a throwaway turns into something kept, restart it test-first.

Code-first by design: a quick task's code and check-round fixes (`user-check`) are written before their tests so the user can try them sooner. Tests then go only to logic those fixes changed — rules, state machines, data, persistence — in the same owner context before the fix lands, or in `review-change`'s mechanical gates. A purely visual fix is covered by its render captures and gets no pin test. Each test is watched failing by temporarily reverting the change it guards. A test that still passes with the change reverted proves nothing; rewrite it.

## What to test, what not to

The one test policy for every skill; `plan-feature`, `implement`, `review-change` and `user-check` link here and never restate it.

**Admission.** Every new test names, in one line in the PR body or the ledger, the bug it catches. No answer → the test is not written.

**Keep writing:**
- pure-rule tests — merges, state machines, rankers, parsers, hint deductions;
- ViewModel state-transition tests with fakes;
- one e2e spec per user journey, each listed as one line in the project's `tests/e2e/JOURNEYS.md`: a new spec needs a new journey line, and the budget check in `structure-checks` fails a spec count or `test()` count that grows without one;
- sync conflict and idempotency cases;
- corpus and property tests for solvers;
- codec fuzz for share and import formats;
- one regression test per logic bug found by review or the user, at the lowest layer that can catch it.

**Stop writing:**
- flag-off tests for a flag headed for removal — at most one flag-off smoke test per flag;
- retro pin tests of approved visual behavior;
- echo, forwarding and constant tests;
- hex or dp assertions where a screenshot capture covers the screen;
- a UI test that repeats a ViewModel assertion;
- DI-resolves tests beyond one graph check;
- replay e2e tests that duplicate an existing journey;
- an e2e spec per UI ticket: behavior a component test in jsdom can see (keys, focus, typed text, state, rendered copy) goes to rung 2, pixels go to the capture command (rung 3), and e2e keeps only the journey (rung 4).

**Data-shape table tests** (the policy home; `ship-to-trunk`'s flip precondition and `review-change` link here). Before a release flag flips, every new parser, mapper and list/UI state has one table test over real data shapes, one row per shape:
- empty, one item, many items, max length;
- unicode, RTL and very long strings;
- nulls and missing optional fields;
- legacy persisted shapes: every older format version the app may still read, and rows written by the previous release.
Fixtures come from real data, not invented values: an anonymized export or a captured API/response sample from the user's device or prod-like data checked into the module's test resources (secret-scanned), the persisted-format fixtures kept from earlier releases, and a minimal hand-written row only for a shape no sample covers (max length, null). The expected value in each row is a literal derived by hand (testing-rules 2). Table tests are pure JVM/jsdom tests; they replace, not add to, per-shape one-off tests.

**Screenshot captures** (rung 3 of the testing ladder). No new tracked golden images (user ruling 2026-12-12): captures are untracked review renders under `.scratch/<slug>/renders/`, in the matrix of `review-change` render-matrix reference. Existing golden suites and their screenshot tests stay as they are; do not re-record or delete them.
- One hero state per composable in the render matrix: phone and tablet, light and dark, font 1.3, long strings.
- A UI change renders the screens it touched and opens every PNG itself. Nothing compares pixels, nothing is re-recorded and nothing is proven on a clean main.
- Where goldens already exist, shared and design-system goldens (component browser, theme) have one owner; feature workers never re-record them. One record job per milestone, followed by an md5 duplicate check.

**Flakes.**
- Measure before calling a red test flaky: `scripts/flake_rate.py --tests '<filter>'` runs it 10 times (through `build-slot`) and prints `pass P/N fail F abort A` per test plus a verdict. Never hand-roll a run-N-times loop.
- A test with 2 or more non-pass runs out of 10 is quarantined at once (disabled with a tag naming its tracking issue) and the tracking issue is filed in the same step; 10 of 10 is broken, not flaky. Never carried red, never re-run until green.
- A known-failing test is fixed or deleted in the run that meets it, never carried.
- A wall-clock sleep in a test becomes a test clock.

## Done when

- Every new behavior the policy above admits has a test that was watched failing for the right reason; each test passes the admission line.
- Minimal implementation, touched-module tests green, output clean.
- Each test would fail under a realistic mutation: wrong branch, missing side effect, missing input validation.

Read [testing-rules](references/testing-rules.md) when writing or changing tests, choosing fakes over mocks, or checking what a test really catches.
Read [android-testing](references/android-testing.md) when testing Android or Compose apps — choosing JVM-unit vs Robolectric vs instrumented tests, or mapping what to test at each layer.
Read [web-testing](references/web-testing.md) when testing web, React or Svelte/SvelteKit apps — the six-rung ladder (types → lint → component logic → pixel captures → scripted browser flows → human), browser-as-emulator rule, coverage mapping, and Svelte 5 test tools.

---

Adapted from [obra/superpowers](https://github.com/obra/superpowers) (`test-driven-development`), MIT License.
