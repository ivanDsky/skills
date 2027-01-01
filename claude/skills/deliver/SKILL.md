---
name: deliver
description: >-
  Build the change and deploy to the PROFILE.md deploy targets — build-only,
  firebase, tailscale, local, or web-preview — then attach the build/deploy output as
  evidence so the final tickets close. Owns build identity across parallel
  worktrees: a shared versionCode ledger (never below the device), branch
  slug in versionName and APK name. Use when review passes and the run is
  ready to ship, when the user says /deliver, "ship it", "wrap up the run",
  or "build and deploy", when a feature or prototype run needs its delivery
  summary, or when asked which build is on the device or about versionCode
  or APK-name collisions.
interaction: afk
requires: [firebase CLI when target=firebase, tailscale CLI when target=tailscale]
---

> **TL;DR** Builds the change and deploys to PROFILE.md targets with output attached as evidence; never reruns tests; fires when review passes and the run ships. Its land step opens the PR (human-readable body, or a `gh stack`) or, in trunk runs, the unmerged release PR. The feature owner builds; the orchestrator asks "Release <X.Y.Z>?".
> **Related**: ~/.claude/skills/review-change/SKILL.md (gate before delivery; owns the one affected-tests run), ~/.claude/skills/user-check/SKILL.md (approved build; reuses build identity), ~/.claude/skills/deploy-firebase/SKILL.md (firebase target), ~/.claude/skills/deploy-tailscale/SKILL.md (tailscale target), ~/.claude/skills/deploy-cloudflare/SKILL.md (public Cloudflare deploy; web-preview never goes public), ~/.claude/skills/implement/SKILL.md (tickets to close; the feature owner runs deliver), ~/.claude/skills/preview-compose/SKILL.md (screenshot captures for PR bodies), ~/.claude/skills/archify/SKILL.md (diagram when structure changed), ~/.claude/skills/android-env/SKILL.md (worktrees share the build ledger), ~/.claude/skills/ship-to-trunk/SKILL.md (trunk runs: deliver ships the flip)

# Deliver

Produce the evidence that closes the run: a green build, a deploy when a
target is set, closed tickets, and an honest delivery summary. Review has
passed; this stage adds no code.

1. Verify the gate on the tree you ship — never rerun tests. The ledger
   needs `user-check: ok` (or `skipped`) and `suite: green @ <sha>
   (affected|full)` from `review-change`, with `<sha>` equal to HEAD. HEAD moved since → back to
   `review-change` (it reruns its check once); missing user check → back to
   `user-check`. Fixes go back through `implement` + `review-change`.
   `trunk` run: the feature owner opens the release PR unmerged once the
   gate holds (`user-check: ok`, the range review green at the run's review
   tier, `effort-mapping.md`); deliver's build and ship fire after the
   orchestrator's "Release <X.Y.Z>?" got a Yes and the PR merged (ledger
   `release: <X.Y.Z> approved by user <date> (PR #<n>)`), shipping `main`
   at that merge sha. Slices never fire deliver (`ship-to-trunk`).

2. Pick the delivery mode, in precedence order (session override > project
   config > global defaults):
   - **Prototype run**: the ticket's `deploy:` flag decides. `main` = the
     project's deploy targets below, in listed order. `standalone` = a
     separate deploy that never touches the main target (own site, channel,
     or path). `none` = build-only.
   - **Feature run**: PROFILE.md `Deploy targets`, in listed order. Section
     empty or missing → deploy-target defaults from `~/.claude/CLAUDE.md`
     (firebase / tailscale / local). Neither defines a target → build-only,
     and say so in the summary.

3. Build first, always. On Android, run the `android-env` checklist once
   before the first build (PATH, `local.properties`, stale-incremental
   triage) — deliver has no time to rediscover environment fixes. The
   `user-check` build is reused when its sha equals HEAD and the variant
   matches the target; `build_identity.py which` names it, and
   `ship_apk.py --apk .scratch/<slug>/$APK_NAME` re-sends it. Otherwise:
   - **Every installable build is `scripts/ship_apk.py`**, per
     [Build identity](references/build-identity.md): one command allocates
     the identity, builds with it, checks the APK's real versionCode,
     versionName and package with `aapt2 dump badging`, copies it to
     `.scratch/<slug>/$APK_NAME`, offers it in the user's store app Updates
     (no store on this machine, or `--taildrop`: to the PROFILE.local.md device;
     `--build-only` skips the send for serve or Firebase; `--adb` installs
     on the PROFILE.local.md `- adb:` device only) and appends
     sha256 and size to `.scratch/<slug>/ledger.md`. A manual
     allocate → gradlew → cp sequence is never shipped, nor
     raw `tailscale file cp` and `adb install` of a non-canonical name.
     The allocator takes a unique versionCode from the ledger shared by all
     worktrees, never lower than what is on the device (nor, for a release
     variant, than the CI release code: PROFILE `release-code-offset`); its code stands and
     is never a question to the user, device reachable or not; versionName is
     `<semver>-<branch-slug>.<n>` (`1.3.0-reminders.2`, `n` = that branch's
     install count, `main.<n>` on main; `--slug S` overrides the slug), so
     no two installs ever share a name. Gradle wiring missing (the script
     refuses on a version mismatch) → stop and ask for it to land on main
     first; never add it in a worktree. Branches are named per the Names rule
     (`~/.claude/skills/implement/references/hard-rules.md`): the last segment is the build-identity slug.
   - A UI change ships no APK before `user-check`'s visual gate passed
     (`user-check`/references/visual-gate.md); a failing gate stops here.
   - A failed build stops everything — a deploy never starts on a red
     build. The script prints the log tail and `.scratch/<slug>/build.log`.
   - Deploy targets and evidence lines reference `$APK_NAME`
     (`<app_name>-<version_name>-<code>-<debug|release>.apk`), never Gradle's
     `app-<variant>.apk`.
   - Semver is NOT bumped by installs or by landing on main. Only a release
     the user asks for bumps it (minor by default, once for all its
     features), on main, then builds with `ship_apk.py --release` for the
     plain `1.4.0` name; see [Build identity](references/build-identity.md).
     `trunk`: the release PR is that release and carries the bump; slices
     never bump, so a release workflow on push to main publishes nothing
     for them.

4. Deploy per target, in listed order. Mobile distribution has dedicated
   playbooks — dispatch, don't improvise: `firebase` target on an Android
   build -> `deploy-firebase` (test users, tester groups, APK/AAB
   distribution); `tailscale` target -> `deploy-tailscale` (Updates,
   the user's own store app; Taildrop or serve). Everything else follows the checklist in
   [Deploy targets](references/deploy-targets.md) (local run, including the
   packaged, stably signed `.app` for a macOS permission feature, never
   `gradlew run`; web hosting; `web-preview`: a tailnet-only build for the
   user to try; never public).
   Decision rules:
   - Target CLI missing or not logged in → stop with the install pointer
     from the checklist. Never improvise a deploy path or swap in another
     target.
   - A failed target stops the list; later targets wait. Record the partial
     state as a ledger line.
   - Deploying over production or migrating data is a one-way door — name it
     in the summary.

5. DoD-final check, before any summary: every ticket's DoD is checkable
   against evidence in hand (command output, screenshot path, deploy
   output), and each spec success criterion has a green answer. Close each
   final ticket only now: `backlog.py set <id> --state done --note
   "<evidence>"` (`work-tickets`/references/backlog.md), add the ledger
   line. A ticket without evidence stays open, and the summary names it.

   **Release cut** (a semver bump, step 3): cut from `main` as it stands.
   Never wait for open tickets or another session's run; anything not
   `done` rolls to the next release. Release notes = `backlog.py list
   --state done --closed-since` the previous release's tag date, one
   behavior line per ticket. `needs-check` tickets merged dark stay out of
   the notes until the user's check marks them done.

6. Write the user-facing report — `.scratch/<slug>/report/REPORT.md`, small
   (≈1 screen), so the user never reverse-engineers what happened:
   - **What changed & how**: per ticket, one or two sentences, behavior level.
   - **Screenshots**: embed the JVM capture images (`preview-compose`
     suites / check doc assets) — reuse existing captures, never re-shoot.
   - **User check**: the approved build name, its verdict line from the
     ledger (`user-check: ok <versionName> @ <sha>`), and the F-ids that
     changed the spec. Never re-list verify steps the user already ran.
   - **Architecture changes** (new/boundary-crossing modules, dependency
     direction): replace prose with a diagram via `archify` (the matching
     diagram type), linked inline, plus ≤5 bullets of high-level decisions.
   Read the referenced skills for their output formats; do not improvise a
   new report shape.

7. Land the change, per the run's delivery mode (PROFILE `## Delivery`
   `changes:`, or the session answer from start's plan; precedence
   session > project, default `ask` = start already asked):
   - `pr` → follow [references/land.md](references/land.md): PR body for a
     human (summary, before/after screenshots, major changes, top-3 review
     checks with line links, a small diagram when structure changed; one
     PR, or a `gh stack` layer per ticket for big runs); its URL(s) and
     merged/open state go in the summary.
   - `main` → the commit(s) go to the default branch per the consent ledger
     (`commit+push to the project repo`); report the commit id.
   - `trunk` → slices already landed by the owner through the merge lane
     (`ship-to-trunk` § Merge authority); the release PR (body per
     references/land.md § Trunk runs) is opened unmerged and merged only on
     the user's explicit Yes to "Release <X.Y.Z>?", asked by the
     orchestrator; report the release PR url + merge sha and the `slice:`
     ledger lines.
   `pr`/`main` never bump semver; that waits for a release (step 3).
   Missing delivery answer on a standalone run → ask once, never infer `main`.

8. Post the delivery summary — the run's last message, always this shape:

   - **Shipped**: one line per ticket, behavior only, no paths.
   - **Report**: path to `REPORT.md` (the user-facing evidence write-up).
     Publishing follows the run's review-site decision (start's plan; PROFILE.md
     `Review site publish:`): yes → run `review-site` and give the LAN URL;
     no → file path only.
   - **Evidence**: build log path, `suite.log` + its sha, deploy URL or
     output, closed ticket ids, and the check doc path
     (`.scratch/<slug>/review/REVIEW.md`) when one exists.
   - **Landed**: PR url + state, or the commit id on `main`.
   - **Test on the deploy target**: only when the target build differs from
     the one the user checked (release variant, new commits) — 1-3 checks,
     with the URL or start command. Same build → omit.
   - **Skipped**: what was deferred or left unbuilt.
   - **Residual risk**: what could break, one line.

Done when evidence exists, tickets are closed or named as blocked, and the
summary is posted. Standalone: same steps — read PROFILE.md first; no
PROFILE.md → build-only plus a one-line pointer to /start.

Adapted from obra/superpowers (`finishing-a-development-branch`) and mattpocock/skills (`pr`), MIT.
