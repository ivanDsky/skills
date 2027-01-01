---
name: user-check
description: >-
  The check session, run by the orchestrator once a feature owner reports
  ready for check: one APK built from main (trunk: debug build, release flag
  forced on), ONE form carrying the verify steps, the plan's device-only list
  and the owner's decisions-log Q entries to confirm or overturn; the user's
  feedback goes verbatim to the same owner and loops until OK, with a visual
  gate before any UI APK leaves. Use when an owner reports ready for check,
  when a quick task's code is written, when the user says "let me try it
  first", "send me the build" or "I want to check it on my phone", or gives
  feedback on a running change.
interaction: hitl
requires: []
---

> **TL;DR** Orchestrator-run check session after the owner's review pass: one APK from main, one form (verify steps + device-only list + decisions-log Q entries to confirm/overturn), feedback relayed verbatim to the same owner, loop until OK; UI gets the visual gate first; then the release question.
> **Related**: ~/.claude/skills/implement/SKILL.md (the owner's loop; runs the fixes), ~/.claude/skills/review-change/SKILL.md (runs BEFORE this; blind range review, delta rule after check fixes), ~/.claude/skills/deliver/SKILL.md (owns build identity; reuses this build; release PR), ~/.claude/skills/deploy-tailscale/SKILL.md (device install), ~/.claude/skills/web-env/SKILL.md (LAN dev server), ~/.claude/skills/review-site/SKILL.md (publishes the check doc and the visual-gate gallery), ~/.claude/skills/prototype/SKILL.md (prototype-first for layout and motion feedback), ~/.claude/skills/wire-dev-settings/SKILL.md (motion playground), ~/.claude/skills/preview-compose/SKILL.md (captures), ~/.claude/skills/assess-teardown/SKILL.md (stuck feedback loop), ~/.claude/skills/diagnose-bug/SKILL.md (fix-of-fix tripwire), ~/.claude/skills/file-tickets/SKILL.md (backlog check batches; "Save this?" capture), ~/.claude/skills/ship-to-trunk/SKILL.md (trunk runs: flip and release PR), ~/.claude/skills/tdd/SKILL.md (test policy for fixes), ~/.claude/skills/plan-feature/SKILL.md (device-only list source)

# User check

The user can only say what is wrong once they hold the thing. The owner has
already run its mechanical gates and the one blind range review
(`review-change`), so the build that reaches the user is design-checked; this
session is about feel, device-only facts and the owner's open decisions. One
check per feature, not per slice. The orchestrator runs it; owners never ask
the user.

```
owner: review-change done ─> "ready for check + decisions log"
orchestrator: build ─> one form ─┬─ feedback (verbatim) ─> same owner fixes ─> build ...
                                 └─ OK ─> "Release X.Y.Z?"
```

**`trunk` runs** (`ship-to-trunk`): the check runs once, after the feature's
last slice merged, on a debug build from `main` with the release flag forced
on (the first verify step says how). Fix slices are new PRs off fresh `main`,
still dark, landed by the owner through the lane script. The ledger
`user-check: ok <versionName> @ <sha>` is what the release PR requires. This
ask stays "does it feel right?"; the release is its own later "Release
<X.Y.Z>?" (`ship-to-trunk` lifecycle); "looks good" here is not that Yes.

**Backlog tickets** (filed by `file-tickets`, landed by `work-tickets`) have
no owner and never come here one at a time. A hands-on ticket merges and waits
in `needs-check`, and the feedback session builds one batch for all of them
(`file-tickets` § 3, reusing § 2 below). Each reply sets `done` or sends the
ticket back.

## 1. Gate in (cheap)

The build compiles and the owner's ledger carries `review: … @ <sha>` plus
`suite: green`. No review line on a feature → the owner has not finished;
send it back, do not build. Nothing to rerun here: no full suite, no reviewer.

**UI change** (a UI module changed: goldens in the diff, or render captures in
`.scratch/<slug>/renders/`): run the visual gate, open its gallery yourself
and fix every blocking finding before building, per
[visual-gate.md](references/visual-gate.md). A UI change that fails the gate
never ships an APK.

## 2. Put it in their hands

- **Android**: `deliver`'s `ship_apk.py`
  (`deliver`/references/build-identity.md): builds from main with an
  allocated identity, verifies it, names it `$APK_NAME` and puts it into the
  user's store app Updates with `--news` in plain words (no store on this
  machine: Taildrop to the PROFILE device). Updates is the default; the form
  says "open Updates and press Update". adb only when PROFILE.local.md has
  a `- adb:` line for that device and it is attached: `ship_apk.py --adb`
  installs on that serial or model only and refuses any other attached
  device. Never a bare `adb install`. Confirm with `build_identity.py which`.
  Environment friction → `android-env` checklist.
- **Web**: dev server on the LAN URL (`web-env`).
- **No runtime** (library, docs, skills repo): diff summary plus one demo
  command's real output.

## 3. One form, then stop

Before the form, smoke the check surface without the user's devices: every
page the verify steps name is reachable and scrolls, never adb onto or a
question about the user's device
([check-surface.md](references/check-surface.md) § 1). Then one ask-tool call
(`start` § Waiting on the user — a chat message sends no notification). It
carries, in this order:

1. Build name (`versionName`) and how to open it.
2. **Verify steps**, 2–4 numbered, exact entry points (deep link,
   `adb shell am start`, tap path) and expected result each.
3. **Device-only list**: every item of `plan.md`'s Device-only list (what only
   a device can prove: haptics, real input, insets, perf feel, text shaping),
   each a numbered step with its expected result.
4. **Decisions to confirm or overturn**: each `Qn` entry from the owner's
   `decisions.md` as one line (the question, the default taken, what changes
   if overturned). Parked `Pn` items appear as real questions with the
   owner's recommended answer. The review's `## Deferred` Minors are offered
   once so the user can promote any. Each review finding on the form is
   `review-F<n>` with a before/after example from the review's code evidence
   ([check-surface.md](references/check-surface.md) § 2).
5. The vetoable plan assumptions and, for UI, the gallery link (one link,
   with the build).
6. One free-text field "`ok`, or feedback by id", nothing prefilled.

The ask tool has no free-text field and takes 4 questions per call: items
1–3 go in a message or the check doc, items 4–6 become questions.

The form follows `start`/references/ask-forms.md (text only, no tables, size
caps, recommended option first, terms defined, an "idk" answer researched and
stated in the next form). Steps past the size caps go to the check doc as a
served URL and the form shows the link; diagrams go to an opened archify
page or to chat.
Feature runs also write `.scratch/<slug>/review/REVIEW.md` per
[check-doc.md](references/check-doc.md) and publish it via `review-site` when
the run's publish decision is yes. Quick tasks get the form only. An empty
answer is silence — ask again, never continue on it.

## 4. Feedback → same owner → rebuild

- The user's reply is the whole round; never wait for more items. Number every
  point (`uc<round>-F1`, `uc<round>-F2`, …, round 1 first) in
  `.scratch/<slug>/user-check.md` with the build it was given against, quoted
  in the user's words. Widen an instance-level point
  to its class on the same surface (one 43dp target → check every target on
  that screen).
- **Relay verbatim** to the same owner, with the F-ids, per
  `start`/references/lifecycle.md § Check feedback relay. Never paraphrase,
  summarize or merge; the owner holds the context and the words are the
  evidence. An overturned `Qn` goes the same way: the owner reverts its Qn-tagged
  commit(s) and takes the user's answer; a `Pn` answer unparks that work.
- Layout, spacing or motion points are not code fixes yet: prototype or
  dev-settings playground round first, values confirmed there, then applied
  (visual-gate.md § Feedback rounds).
- The owner fixes with the smallest change that does what the user asked, tests
  only for changed logic (`tdd` Exceptions). Never cut validation, security,
  accessibility or data-loss handling. Commits `fix(<module>): <what>` with an
  `Refs: uc<round>-F2` trailer (Names rule,
  `~/.claude/skills/implement/references/hard-rules.md`); ledger `fix: uc2-F2 @ <sha>`.
- After the fixes: mechanical gates (lint, structure, affected tests, render
  matrix for UI) and the fix-of-fix tripwire (`diagnose-bug` § 0). The blind
  range review re-runs on the delta only when the fixes exceed ~150 changed
  lines or touch a new module (`review-change`); otherwise it does not.
- A point that contradicts the plan is still done — the user outranks it.
  Record `Ruling: uc2-F3 overrides A4 — <why>` and amend `plan.md`.
- Rebuild and hand back (steps 1–3); the message lists which ids changed.
- The same surface failing two rounds → `assess-teardown` before round 3.

## 5. OK

Ledger `user-check: ok <versionName> @ <sha>`; that build's behavior is the
acceptance baseline. Then, in the same session, "Save this?": offer to capture
anything learned (preferences, rulings) per the repo's capture convention, and
ask the release question as its own ask (`ship-to-trunk`, `deliver`).

## Decision rules

- A check fix that must change approved behavior → say the delta in the next
  form; never silently.
- Nothing to hold (pure refactor, no behavior change) → skip this skill and
  ledger `user-check: skipped — no behavior change`.
- The user asks for code review before trying it → honor it: run
  `review-change` first if it has not run, ledger the order.

Fresh skill, written for this repo's chain; no text adapted from elsewhere.
