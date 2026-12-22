# Checks before the page reaches the user

Read at `prototype` § 3 step 1, every time a page is about to be served. The
orchestrator picks the mode from context and says it in the message to the
user (`Mode: speed, smoke only` or `Mode: checked, <n> blind lens rounds`).
Speed matters most on a first proto and less on later rounds: a page that
reaches the user unreviewed costs the user a round (ask v1: clipped chips, a
signal fired 5 times, expiry eating typed text).

## Speed mode: first round of a new question

- `node --check -` on each page's inline script.
- One real-browser render smoke at each target width (phone and tablet;
  headless Chromium is fine; a render, not a screenshot review): no clipped
  or overflowing controls, no console error, every switcher and button
  handler fires once.
- No lens round. The user judges the rest.

## Checked mode: round 2 onward, and any component or feature prototype that will be integrated

1. The speed-mode checks pass first.
2. Screenshots at every target width and every state in `frames.tsv`, saved
   beside the pages.
3. `lenslp` on the served pages and the screenshots, with the
   `goldfish-review` stage P lenses (spec fit, persona walk, UX & taste,
   in-app integration; agent output realism when an agent fills the UI).
   Its § 1 table sets the rounds: 1–3, more only when really needed.
4. Findings fixed BEFORE the page goes to the user. The user's findings
   beat lens findings: a lens finding that contradicts a user note or a
   `Decision:` is dropped.
5. The message to the user lists what the lens rounds changed, one line each.

## Component prototypes

Three parts, all served:

- an isolated component page (one component, its variants on the switcher);
- a gallery of every kind and every state (default, empty, loading, error,
  longest content, disabled, dark), each addressable by `?s=`;
- one in-app integration view: the component placed inside a real-looking
  screen of the app, with real tokens and neighbours.

Missing any of the three → the in-app integration lens reports it as a
blocking finding.
