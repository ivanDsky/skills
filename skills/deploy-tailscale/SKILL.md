---
name: deploy-tailscale
description: >-
  Deliver a built Android app to the user's own phone and tablet: by default
  into Updates, their own app store, where they install or update any of their
  apps (deliver's `ship_apk.py` → `app-updates`); over Taildrop or a
  tailnet-only `tailscale serve` link when asked or when there is no store;
  `funnel` only on explicit ask. Use when deliver dispatches on the PROFILE.md
  tailscale target, when user-check hands the build to the user's phone, or the
  user asks to put an app into Updates, or to send or share an APK or build to
  their device over Tailscale.
interaction: afk
requires: [tailscale]
---

> **TL;DR** Puts every built APK into Updates, the user's own store app; Taildrop or serve when asked or without a store; fires on the PROFILE.md tailscale target; device data stays in gitignored PROFILE.local.md.
> **Related**: skill://deliver (dispatches targets), skill://user-check (pre-review hand-off build), skill://deploy-firebase (sibling target)

# Deploy Tailscale

The APK comes from `deliver`'s `ship_apk.py`
(`deliver`/references/build-identity.md), the only path an APK takes to a
device: it allocates the build identity, builds, verifies the real
versionCode/versionName/package with `aapt2 dump badging`, and names it
`<app_name>-<version_name>-<code>-<debug|release>.apk`, e.g.
`Habits-1.3.0-reminders.2-1042-debug.apk` (Gradle's `app-<variant>.apk`
never reaches this skill). The name is what the device's Downloads list
shows: no two installs ever share one, so parallel worktrees never collide.
Tailnet-only by default: this skill never exposes anything to the public
internet unless the user explicitly asks for funnel.

## 1. Preconditions

1. Updates needs only `app-updates` (§3.1). For the other channels
   `tailscale status` answers → installed and logged in. Command missing or
   errors → stop and hand the pointer: https://tailscale.com/download. Never
   improvise another transfer path or swap in another target.
2. Updates and Taildrop build and send in one step (§3). Serve needs the named APK
   from `ship_apk.py --build-only` (`$APK_PATH`); never a hand-built one.

## 2. Resolve the device (Taildrop and serve only; persist once, locally)

Device data — machine names, Tailscale addresses, adb ports, serials, tailnet
names — never enters a tracked file: a public repo publishes it. It lives in
`PROFILE.local.md` at the repo root, gitignored. PROFILE.md keeps only
`- tailscale: <host>` and a note that device data lives in PROFILE.local.md.

1. `git check-ignore -q PROFILE.local.md` fails → add `/PROFILE.local.md` to
   `.gitignore` in the same change, before writing the file.
2. Look for a `- device:` line in PROFILE.local.md first, then PROFILE.md
   (legacy). Found → trust it, skip discovery, but verify it still answers:
   `tailscale status | grep <name>`. Gone or renamed → rediscover and rewrite
   the line. Found only in PROFILE.md → move it to PROFILE.local.md and delete
   it from PROFILE.md in the same change; it is already in git history, so
   tell the user if the repo is public.
3. No `device:` line → run `tailscale status`. Columns: Tailscale IP, machine
   name, owner, OS, connection state. Pick the user's test device: Android OS,
   owner is this tailnet user. Exactly one candidate → take it. Two or more →
   one question to the user, then stop asking.
4. Persist immediately after first discovery, in PROFILE.local.md:

   ```markdown
   - device: <machine-name> @ <tailscale-ip>  # verified YYYY-MM-DD
   - adb: <serial-or-model>  # optional; only when the device has adb connected
   ```

   Future runs skip discovery and only grep. A new worktree has no copy of the
   gitignored file; `ship_apk.py` falls back to the main checkout's. Address
   forms: machine name (MagicDNS) or `100.x.y.z` IP; `tailscale file cp
   --targets` lists valid copy targets when in doubt.
5. Never stage or commit such a line, nor `adb connect <ip>:<port>` strings,
   in scripts or docs; the harness hook `tailnet-leak-guard` blocks a push and
   warns on a commit that adds a `100.64.0.0/10` address or `*.ts.net` name.

## 3. Deliver the APK — pick one channel

1. **Updates — the default.** `python3
   ~/.agents/skills/deliver/scripts/ship_apk.py` (from the worktree root)
   builds and runs `app-updates add`, which puts the APK into the user's own
   store app, Updates. The phone and the tablet see every app there, with an
   Update or Get button, and keep the newest build of each package. It needs
   no device line and no §2. `--news "<one plain line>"` says what is new for
   the person who uses the app; without it the last commit subject stands
   there. Then tell the user: "<App> <version> is in Updates". Nothing rings on
   the device, so that line is the only notice. A built APK is offered again with
   `ship_apk.py --apk "$APK_PATH"`.
   - The command is `~/.local/bin/app-updates` (`$APP_UPDATES_CMD` overrides).
     Missing on this machine → the script Taildrops by itself (next channel).
   - Exit 3 = stored, but the store's server on this computer is not running:
     start it with the command it prints, then `--apk` again. Any other
     refusal (older versionCode, unsigned, `testOnly`) names its own fix. Never
     switch to Taildrop to get around a refusal.
   - Same package, same key: an install over an app signed with another key is
     impossible without removing it and its data. The script warns when the key
     changed; pass the warning on to the user, never decide it for them.
   - `app-updates list` shows what is offered; `app-updates remove <package>`
     only when the user asks for it.
   - A device without the Updates app gets that app once over Taildrop.
2. **Taildrop push.** `ship_apk.py --taildrop` runs `tailscale file cp <apk>
   <device>:` itself, with the §2 device name and the IP as fallback;
   `--device D` picks another device and implies `--taildrop`. Use it when the
   user asks for the file itself, for a device without Updates, or for an
   older build. Raw `tailscale file cp` from an agent is flagged by the
   harness hook (`apk-ship-guard`); `--targets` stays allowed. On Android the file arrives as a notification in
   Downloads — the phone runs no CLI, so `tailscale file get` never applies
   to it; `file get` is for CLI receivers (desktop, server). Taildrop
   limits: own personal devices only, tagged nodes cannot receive, both
   ends need Tailscale running.
3. **Serve pull — the alternative.** `ship_apk.py --build-only`, then
   `tailscale serve <absolute path of .scratch/<slug>>` renders a directory listing over HTTPS on
   the tailnet (`--https` is the default listener); send the
   `https://<device>.<tailnet>.ts.net` URL. Best for several variants to pick
   from, Taildrop unavailable, or the device pulls later. Foreground serving
   ends on Ctrl+C; `--bg` keeps it up; `tailscale serve status` inspects,
   `tailscale serve reset` clears. macOS App Store/Standalone clients cannot
   serve files or directories (sandbox) — only ports; fall back to Taildrop.
4. **Funnel — one-way door.** `tailscale funnel` exposes the URL to the whole
   internet (allowed ports: 443, 8443, 10000). Only on an explicit user ask,
   and name the exposure in the delivery summary. Never self-initiate.
5. Conflict rule: an app for the user's own phone or tablet → Updates; the
   user names Taildrop or one device → Taildrop; several variants to pick
   from, or someone else's device on the tailnet → serve.

## 4. Evidence — deployed means verified

1. Updates: the script's ledger line with `device=updates`. `app-updates`
   has already asked the store for its list and compared the sha256, so this
   proves it is offered, not that it is installed: say "is in Updates", never
   "is on your phone".
2. Taildrop: the script's ledger line in `.scratch/<slug>/ledger.md`
   (name, versionName, versionCode, sha, device, sha256, bytes) plus the
   on-device size: `adb shell stat -c '%s' /sdcard/Download/$APK_NAME` when
   adb is connected, otherwise the user's confirmation from Downloads.
   Record both sizes at minimum.
3. Serve: `curl -fsSI <url>` must return 200 with a Content-Length matching
   the local file, or download and compare `shasum -a 256` hashes.
4. Append serve evidence to `.scratch/<slug>/ledger.md` (Taildrop's line is
   written by the script) so deliver can close
   the ticket with it. No evidence → not deployed; say so in the summary and
   leave the ticket open.

Read [references/channel-and-verify.md](references/channel-and-verify.md)
when choosing between channels on an edge case, when a `file cp` target fails
to resolve, or when building the verify command for an odd device. Official
doc URLs live in [references/sources.md](references/sources.md) — check there
before inventing any flag.

Grounded in official Tailscale documentation and CLI reference; see
[references/sources.md](references/sources.md) for every cited URL.
