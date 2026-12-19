# Check surface and findings

Read before every form (§ 3 of `user-check`), every round. Round 1 was lost to
a gallery sidebar that did not scroll on either target and to review findings
the user could not read ("I dont get 3,4,7"); this keeps both off the form.

## 1. Smoke the surface, without the user's devices

The user is using their device: never adb onto it, install on it, query it or
ask whether it is available for this. Smoke on the cheapest surface the agent
owns:

1. Desktop run of the app or gallery (from the packaged build when the
   feature needs an OS permission, `deliver`/references/deploy-targets.md
   § local), an emulator the agent started itself, or renders of the app
   shell at device sizes (phone 360dp, tablet) from the render matrix.
2. Every page, screen and entry point the verify steps and the device-only
   list name: reach it by the path the user will take (nav, deep link, tap
   path), check that it renders and that every list, sidebar and sheet
   scrolls to its end.
3. Red → back to the owner, no form. Green → ledger
   `smoke: <surface>, <n> pages reachable and scrolling @ <sha7>`.

No emulator, no desktop target and no renders → ledger
`smoke: not run, no device-free surface`, one line of that limit on the form,
no question to the user.

## 2. Findings on the form

Every review finding the form offers (an open Critical or Important, a
deferred Minor) carries a concrete before and after taken from the review's
code evidence, never rewritten from its summary line:

```
review-F4 — <title>
Before: <what the code does now: the cited `file:line` and the input that hits it>
After: <what it does after the fix: the same input, the new result>
```

Open the cited code before writing the pair. No code evidence in the finding
and none found in the code → do not offer it; ledger
`deferred: review-F4 — unexplainable, not offered`.

## 3. Ids

Namespaced from round 1, so a review id and a user id never collide: user
points `uc<round>-F<n>` (`uc1-F1`), review findings `review-F<n>` as written in
`review.md`. A bare `F3` in the reply is resolved to the current round's id.
Ids go in commit body trailers, never in the subject (Names rule,
`skill://implement/references/hard-rules.md`): `Refs: uc2-F11, review-F4`.
