# Render matrix

Home of the review-capture policy. Reviewers read diffs, not renders, and
render-level bugs (overflow, clipped long strings, dark-theme breakage,
tablet layout) kept escaping. So every UI slice leaves captures in a fixed
matrix, and the blind range reviewer reads them.

## The matrix

Per touched screen or component state:

| Axis | Values |
|---|---|
| Width | 360dp phone and one tablet (≈ 800dp expanded) |
| Theme | light and dark |
| Font scale | 1.3 (the default 1.0 is the base capture) |
| Content | long strings: the longest realistic title, name and number, and a unicode/RTL sample where text is user-supplied |

Not every cell is a separate capture. Minimum set per state: phone light 1.0,
phone dark 1.0, phone light 1.3 with long strings, tablet light and tablet
dark. Add the 1.3 + dark corner when the screen has custom colors on text. A
state the layout does not branch on (no tablet layout) still gets the tablet
capture once, to prove it does not break.

## Which changes need it

- Needs it: new or changed screen, composable/component, theme token, list or
  empty/error/loading state, any string shown to the user, spacing or layout
  edit, icon or motion keyframe.
- Does not: logic with no UI effect, data layer, build config, docs, tests.
  State "no UI surface touched" in the ledger line instead.
- Flag-backed UI: capture the flag-on state (the flag is forced on for
  review); a flag-off capture only when the off state changed.

## Producing captures

Use the project's own screenshot tooling, cheapest rung first
(`tdd` references/android-testing.md § UI verification ladder,
references/web-testing.md rungs 3–4). Never boot an emulator for this.

- **Android**: the module's JVM screenshot suite (Roborazzi or AGP Compose
  Preview Screenshot Test) with the matrix as parameters (`@PreviewParameter`
  or multipreview annotations from `preview-compose`: `@Preview(widthDp = 360)`,
  a tablet `@Preview(widthDp = 800)`, `uiMode = UI_MODE_NIGHT_YES`,
  `fontScale = 1.3f`, a long-string `PreviewParameterProvider`). No suite →
  `android preview render` over the same previews.
- **Web**: the project's capture command (`pnpm capture`, rung 3) over
  Storybook/Ladle stories or Playwright component tests, with viewport 360
  and 820 wide, `colorScheme` light and dark, and a font-size/zoom override
  for 1.3.

Output goes to `.scratch/<slug>/renders/<slice>/<screen>__<state>__<phone|tablet>__<light|dark>[__fs13][__long].png`
(the naming `user-check`'s `visual_gate.py` already groups by). The owner
opens every PNG itself and fixes what it sees before the review.

## Page filter

Iterate on the touched pages only: the project's page filter renders just
the pages whose slug matches a glob (PROFILE `renders:`, e.g.
`-Pshots=<glob>[,<glob>]`; a page's slug is its lowercased title with spaces
as `-`). The full matrix runs once before the slice merges and once more over
the range before the review. A project whose renders take over ~30% of slice
time and that has no filter files one ticket (`work-tickets`'
`backlog.py new --type task`): the filter, an early settle instead of a fixed
sleep per image, and parallel pages. Measure against `docs/engineering.md`
§ Budgets (full matrix ≤ 30 s, one page ≤ 5 s).

## Rules

- Review captures only. Never committed: `.scratch/` is untracked, and no new
  golden images enter git (user ruling 2026-12-12). Existing golden suites stay
  as they are; do not re-record them.
- No pixel comparison against a previous run is required; the point is a
  person-or-model reading the picture. A pair with a prototype contract
  reference is compared by eye or with `visual_gate.py`.
- The reviewer's brief lists the renders directory; a UI finding graded
  without having opened the captures is `cannot-verify`.
- Touch targets under 48dp and text overflow are not readable from pixels:
  they stay a semantics JVM test (`tdd` references/android-testing.md rung 2).
