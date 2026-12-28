---
name: prototype
description: >-
  Fast throwaway prototype of ONE task as a single self-contained HTML page:
  2-3 switchable design variants judged by senior-ux method, or a clickable
  state/logic demo, opened on the user's own phone over the LAN, then ported
  into the app; also runs the chain's prototype loop (user rounds, blind lens
  rounds before the user sees round 2 onward or any integrated prototype,
  freeze) called from plan-feature before the checklist, or before a fix.
  Several tasks → one subagent per task, one page each, plus an index
  page. Component prototypes get an isolated page, a gallery of every kind
  and state, and an in-app integration view. Use when the user says prototype, quick sketch, mock it up, "show me
  options", "would this work?", wants to see a screen or flow before it is
  built into the app, or a feature or bug fix needs a redesign first.
interaction: mixed
requires: [python3 (serves the page on the LAN), Chromium-family browser (render smoke, lens screenshots, contract freeze capture)]
---

> **TL;DR** One task → one throwaway HTML file in `.scratch/`, built in minutes: design questions get 2-3 structurally different variants on a switcher (senior-ux decides the method, the user picks on their phone); logic questions get buttons that drive the state with the state always visible. A first round ships fast (syntax + render smoke); round 2 onward and integrated component prototypes get blind lens rounds first. Small picks are ported straight into the app; big ones go through `graduate-prototype`. In the chain it runs the prototype loop (§ 5).
> **Related**: ~/.claude/skills/senior-ux/SKILL.md (method for every design prototype), ~/.claude/skills/emil-design-eng/SKILL.md, ~/.claude/skills/apple-design/SKILL.md, ~/.claude/skills/animation-vocabulary/SKILL.md (taste and motion names), ~/.claude/skills/graduate-prototype/SKILL.md (exit for big ports), ~/.claude/skills/start/SKILL.md (quick vs big triage, redesign check), ~/.claude/skills/goldfish-review/SKILL.md (stage P lens catalog), ~/.claude/skills/lenslp/SKILL.md (runs the lens rounds and their fixes), ~/.claude/skills/deepr/SKILL.md (what good looks like, before a round after a second rejection), ~/.claude/skills/preview-compose/SKILL.md (the Compose port's previews), ~/.claude/skills/wire-dev-settings/SKILL.md (motion playground the contract needs when HTML cannot prove it)

# Prototype

The point is speed: a page the user can judge today instead of a feature
built to find out it was wrong. Everything that does not help the user decide
is cut.

## 0. Is this the right path?

This skill is the **quick** prototype: one question, answerable on a page,
nothing real touched. Use the chain + prototype flag in `start` instead when
the prototype needs real app code, real persisted data, several modules, or
is meant to ship. Close call → quick: a page costs minutes, and its answer
tells you whether the big one is worth running. Fired by `start`'s
redesign check or a feature's prototype stage instead → § 5.

## 1. One task per page

- One task = one question = one HTML file. Never two questions in a page.
- Several tasks → **one fresh subagent per task** (Claude Code: `Agent`, `subagent_type: general-purpose`), all dispatched at once,
  each with the brief in [references/page-brief.md](references/page-brief.md)
  and its own absolute output path. The parent writes nothing but the index.
- Output lives in `.scratch/<slug>/prototype/` (gitignored, throwaway by
  construction): `<NN>-<task>.html` per task and `index.html` linking every
  page with its question and status. One task → still write the index (one
  link), so the URL is always the same.

## 2. Build the page

Read [references/page-rules.md](references/page-rules.md) first (full rules,
anti-patterns); subagents get them via the brief's checklist.

- One self-contained offline file that looks like the app (its theme
  tokens), fake data shaped like the real models; no tests, no abstractions
  — the code is deleted.
- **Design question** → `senior-ux` method, 2-3 structurally different
  variants on a compact bottom switcher with a state row; contrast, targets
  and motion measured, not eyeballed.
- **Feel-only property** (hover, haptics, motion curve, swipe friction; a
  render cannot judge it) → 2-3 variants behind a live switch or bench, never
  one guessed value: on a page, the variant switcher; in the app, a
  gallery page or `wire-dev-settings` playground with the same switch (a
  haptics bench lists the waveform ids and an intensity control), so the user
  picks by feel on the real device and the losers are deleted. Example: hover
  A/B/C on "Row on Mac".
- **Logic question** → a button per event, guided scenarios, the full state
  rendered after every action.
- **Component that will be integrated** → three served parts: an isolated
  component page, a gallery of every kind and state, one in-app integration
  view ([references/checks.md](references/checks.md)).

## 3. Check, serve, ask

1. Check by mode ([references/checks.md](references/checks.md)); the
   orchestrator picks from context and states it in the message to the user.
   **Speed**, the first round of a new question: `node --check -` per inline
   `<script>` plus one real-browser render smoke at each target width, no
   lens round. **Checked**, round 2 onward and any component or feature
   prototype that will be integrated: speed checks, then `lenslp` (one blind
   round by default, count per its § 1, with the `goldfish-review` stage P lenses, findings fixed) BEFORE
   the page is served. User findings beat lens findings. The user rejected
   the same thing twice and nobody knows why → `deepr` first, then a structurally different
   version, then `lenslp`.
2. Serve — the rule every skill that shows the user something visual points
   to. The user looks on a tablet or phone, never at this machine.
   - Everything they should see lives in the served directory
     (`.scratch/<slug>/prototype`): HTML pages and any PNG/SVG option
     drawings, with an `index.html` that links or embeds the images when
     there is no page.
   - The server outlives the turn: `nohup python3 -m http.server 8766 --bind
     0.0.0.0 --directory .scratch/<slug>/prototype >/dev/null 2>&1 &` —
     never a one-shot command that dies with the turn. A server already
     listening on that port for that directory
     (`lsof -nP -iTCP:8766 -sTCP:LISTEN`) is reused.
   - URLs: tailnet first (`tailscale ip -4`, or the PROFILE `Environment
     facts` address), LAN second (`ipconfig getifaddr en0` on macOS,
     `hostname -I | awk '{print $1}'` on Linux). Never localhost, never a
     local file path, never "I'll send it next" — a page still being built
     waits for the next batch.
   - Right before the ask, check every page URL in the form with the
     tailnet/LAN address, not localhost:
     `for i in 1 2 3 4 5; do curl -fsS -o /dev/null -m 5 <url> && break;
     sleep 2; done`. Retry, not one shot: a freshly started server can stall
     non-loopback connects for a few seconds (observed on macOS) while
     localhost answers at once. Still failing → restart the server and check
     again; an unchecked link is never sent.
3. Ask one ask-tool form per batch (`start` § Waiting on the user,
   `start`/references/ask-forms.md): the mode line, the checked URLs, per
   page the question, the variants in one line each, and "which one, or which
   parts of each?" The verdict is the user's (senior-ux HITL gate); never
   pick for them, never preselect one.
4. The user says they cannot see the page → check the server process is
   alive, restart it if not, re-run the curl check, and send a new ask with
   the URLs. Never argue about the old link.

## 4. After the verdict — port it

Write `.scratch/<slug>/prototype/<NN>-<task>.handoff.md`: the question and
the verdict, the chosen variant (and parts taken from others), tokens used →
app theme tokens (new ones named), every state shown, interactions and motion
(named with `animation-vocabulary` terms), copy strings, and what was faked.
This is the port's spec.

- **Small port → straight into the app**, no plan or tracker issue: the port passes
  `start`'s quick-task checklist (contained files, no new public interface,
  no persisted data change, no new module). It is real code now: normal
  rules apply — `tdd`, `preview-compose` previews/screenshot tests for every
  state in the handoff, `structure-checks` when configured — and it gets the
  fast-tier `review-change`. The prototype HTML is never copied into the app.
- **Big port → full flow**: hand the handoff files to `graduate-prototype`,
  which turns them into a plan.md checklist for an owner.
- Rejected or discarded → one line in the handoff (what was learned), done.

## 5. Prototype loop (chain stage)

`start`'s redesign check fires it when the work changes what the user sees
and nothing approved fixes the look yet: a feature's new or redesigned
screen, flow or motion (called from `plan-feature` § 4, after the spec and before the checklist), or a bug or quick fix
whose real fix is a redesign (before any code). One opt-out question
first, "Prototype first? ➡️ yes"; no visible design change → no question
and no prototype.
[references/contract.md](references/contract.md) owns the steps — read it
first: pages for every screen × state at phone and tablet plus a motion
page; the loop (checked mode: lens rounds before every user round, user
round → revision → lens round → user round); exit on the user's OK, "let's
go" or "lens feedback irrelevant"; freeze to `.scratch/<slug>/contract/`
(`scripts/capture_reference.py`), then an AFK build with no taste asks.

Adapted from mattpocock/skills (`prototype` — throwaway-answers-a-question,
variant switcher, visible state), MIT. Single-file page, senior-ux method,
per-task fan-out, and the port paths are ours.
