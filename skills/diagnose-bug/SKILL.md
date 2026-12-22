---
name: diagnose-bug
description: >-
  Diagnose a reported bug through an evidence ladder that spends the user's
  time last: one batch of assumption questions, then remote evidence from the
  user's own device (wireless adb, Crashlytics, user screenshots) before any
  emulator repro, and screen-recording frame analysis only as the last
  resort. Use when the user reports broken behavior - "this is broken", "X
  doesn't work", "it flickers/crashes/shows the wrong result", a crash, a
  visual glitch, a regression after an update, or a test keeps failing for
  unclear reasons - even mid-conversation with no /start, before any fix is
  attempted.
interaction: hitl
requires: []
---

> **TL;DR** Diagnoses a reported bug via an evidence ladder — questions, device evidence, repro, recording analysis; fires on any broken-behavior report before fixing; owns the fix-of-fix tripwire (a fix for a fix stops for a root-cause note).
> **Related**: skill://tdd (repro as test), skill://assess-teardown (twice-failed module), skill://implement (fix execution; carries the tripwire), skill://review-change (reviewer checks the tripwire note), skill://work-tickets (backlog worker runs bugs through here)

# Diagnose a bug

The expensive mistake this skill exists to prevent: an agent screen-recording
an emulator and analyzing video frame by frame while the user waits 20 minutes
for a half-fix. Evidence is pulled toward the user's real device and toward
questions that take seconds to answer. Emulator repro is the last rung, and
frame-by-frame video analysis is below it.

## 0. Fix-of-fix tripwire

Check before any code, on every bug and every check-round fix. It trips when
the fix would touch code that a fix PR changed within the last 4 weeks
(`git log --since='4 weeks ago' --grep='^fix' -- <paths>` or the lane's
merged-PR list for those files), or when the ticket, PR or `user-check` item
links an earlier fix ("still broken", "again", a reopened ticket). Tripped →
stop. Before code, write a root-cause note into the ledger (and the ticket):

- why the first fix missed (wrong cause, partial class, untested shape,
  regression of a neighbor);
- **which gate should have caught it and did not**, named: a missing test
  layer (`tdd`), a missing render matrix cell, no data-shape row, a review
  mandate, a device-only item;
- the new fix's cause in one line, and the test or capture that now closes
  that gate.

No gate named → the note is incomplete and the worker does not proceed. The
reviewer (`review-change`) checks the note when present. A backlog worker in a
pack stops that ticket (ledgered `Ruling:`, `set <id> --state
ready-for-human`) and continues with the next; in a `lenslp` loop it writes
the note and fixes, unless the ticket says the same fault came back; a
feature owner logs it and continues only after the note exists. Skipping the
ladder below because "it is obviously the same bug" is the failure this wire
exists to catch.

## 1. Question batch first (one batch, intake format)

Before touching any device, send ONE batch through the ask tool (Claude Code: `AskUserQuestion`; one call,
`plan-feature` question-batch rules; the screenshot request rides along as a note in the
message before it):

- Expected vs actual, in one line each.
- Always, or sometimes? If sometimes: after which action / on which data?
- Started after which change (ticket, commit, dependency, OS update)?
- A screenshot from your phone says more than a paragraph — ask for one
  (they can share it over the same channel as the build; see deploy-tailscale
  for the reverse path).
- What would you accept as fixed? (this becomes the fix's DoD)

The user was THERE when it broke - their answers eliminate more hypotheses
than ten shell commands. Only reproduce what remains unexplained.

## 2. Evidence ladder — cheapest first, emulator near the end

1. **User's answers + screenshot** (rung 0, from the batch).
2. **Crash + telemetry you already have**: Crashlytics dashboard (stack
   traces, breadcrumbs, affected users), existing analytics events around the
   reported action — or `android signals` (Android CLI) to query Crashlytics
   stability straight from the terminal. Zero user time. If the project has no
   Crashlytics and the bug is a crash, adding it is the first fix ticket.
3. **Wireless adb to the user's physical device** - the user keeps testing on
   their phone; you read logs over Wi-Fi:
   - One-time pairing: Developer options -> Wireless debugging -> pair with
     code; `adb pair <phone-ip>:<pair-port>` (code prompt), then
     `adb connect <phone-ip>:<debug-port>` (PATH/`local.properties`/connect
     recipes live in `android-env` — read it, don't re-derive).
   - Then: `adb -s <device> logcat` filtered by package/tag;
     `adb bugreport bugreport.zip` (logs + dumps in one file) when the picture
     is murky.
   - Prefer Android CLI where it covers the action: `android layout --output
     hierarchy.json` (UI tree as JSON), `android screen capture --annotate`
     (element-labeled capture), `android install`/`android run` for deploys.
   - Note in PROFILE.md so the next run skips discovery.
4. **Temporary in-app instrumentation** - when remote logs are too thin:
   add a debug-only event ring buffer (file or logcat tag) around the
   suspected path, ship a debug build with `deliver`'s `ship_apk.py`
   (allocated identity, so it never collides with a parallel worktree's
   install; `--adb` over adb, on the PROFILE.local.md `- adb:` device only), have the user reproduce once, pull the log
   file back. Which branch is on the phone right now:
   `build_identity.py which`. Cheap, targeted, disposable.
5. **Emulator repro** - only for what rungs 1-4 cannot explain, typically
   only-input behaviors. Never as the first look. On-device verification is
   done by the USER on their phone (or only when they explicitly ask) —
   agents burning tap/screencap cycles on the device produced screenshots
   that were discarded in every audited session.
6. **Screen recording + frame analysis** - LAST and with the user in the
   loop: ask the USER (ask tool) to record the phone (they see it live) and, if frame
   analysis is truly needed, to mark the moment ("it flickers right after the
   card leaves the stack"). An agent scrubbing unmarked video is the
   costliest path in the codebase. Read any recording (the user's, a ticket
   attachment, your own capture) with `scripts/frames.py <video> --from <s> --to <s>`:
   timestamped frames plus one labelled contact sheet; never hand-build ffmpeg filters.

## 3. Diagnose, then hand off

1. State the hypothesis in one line with the evidence that supports it and
   the evidence that ruled out the top alternative. A root cause in the
   layout or flow itself (the fix moves or adds UI) → `start`'s redesign
   check before the ticket: on "Prototype first? yes", the prototype loop
   runs and the frozen contract joins the ticket.
2. The fix becomes a ticket with the DoD from step 1 (the user's own
   acceptance test) and the evidence channel for verifying it
   (Crashlytics clean / logcat clean / user reproduces once more).
3. Confirm the fix through the same channel that reported it - user
   reproduces on their phone, not on the emulator. A fix that depends on
   how it feels or looks on one device iterates on the branch with check
   APKs until the user confirms, then lands as one PR (`work-tickets`
   § 3, Device-tuned bugs).

Footer: authored for ivanDsky/skills; adb wireless debugging per
developer.android.com/studio/command-line/adb and
developer.android.com/studio/debug/wireless-debugging (verify pair/connect
flags against `adb --help` on first use).
