# Land: the PR as a two-minute read

Read from `deliver` step 7 when delivery is `pr` or `trunk`, when the user
says "open a PR", "PR this" or "stack the PRs per ticket", or when a
finished branch needs a PR description. Needs: `gh` logged in to the
project's remote; the `gh-stack` extension for stacked runs.

The PR is a view over artifacts the run already produced, built for a reader
with two minutes. Screenshots come first because they are the fastest proof;
everything else is short. Template and budgets:
[pr-body.md](pr-body.md). Stacks: [stacks.md](stacks.md).

## 1. Gate and branch

1. The ledger carries `user-check: ok` (or `skipped`) and `suite: green @
   <sha>` with `<sha>` equal to HEAD (`deliver` step 1). Review not green or
   not run → open as **draft**, never merge. `trunk` runs: this gate binds
   the release PR only; slices follow [Trunk runs](#trunk-runs).
2. Branch = the run slug (kebab-case), cut before the run's first commit so
   `implement` commits on it. Run already committed on local `main`,
   unpushed → `git switch -c <slug>` and reset local `main` to `origin/main`.
   Pushed `main` is never rewritten unless the user says so; push own run
   branches with `--force-with-lease` only.
3. Over ~20 changed files or several tickets → a stack, one layer per ticket
   ([stacks.md](stacks.md)). `implement` normally cut it already; a run that
   arrived as one branch is split at the ticket commits now. Two unrelated
   concerns in one ticket → propose a split in a `Ruling:` line. A layer
   that cannot be read in two minutes is too big.

## 2. Gather (before writing a word)

- **Top 3 checks**: rank by what a reviewer could get wrong — review findings
  and `Ruling:` lines first, then one-way doors (migration, deletion, public
  API), shared contracts, and the densest logic in the diff. Exactly three or
  fewer; each is one line: what to check, why, a line link.
- **Line links point into the PR's "Files changed" view, never the code
  browser** — the reviewer must land on the diff, not the file. Form:
  `https://github.com/<owner>/<repo>/pull/<N>/files#diff-<H>R<a>-R<b>`
  where `<H>` = `printf '%s' <path> | shasum -a 256` (hex of the repo-relative
  path) and `R<a>-R<b>` are new-side line numbers from `git diff -U0
  <base>..<head>` (`L` instead of `R` for removed code). Needs the PR number:
  open the PR first, then fill the links with `gh pr edit <N> --body-file`.
  Whole-file or unlinkable line → anchor on `#diff-<H>` alone.
- **Screenshots** (UI diff only): pair each changed screen/state by capture
  name. Source is the render captures under `.scratch/<slug>/renders/`
  (`review-change`/references/render-matrix.md) or the screenshot test suite
  (`preview-compose`), never a device. *Before* = a base-ref render already
  on disk (render the touched screens before editing) or the capture at the
  base ref; never a base-ref worktree built only for the PR body. *After* =
  the capture at head. No before → after only. New screen → after only,
  labelled "new". Changed UI with no capture on either side → say so in one
  line and open as draft; do not substitute a device screenshot.
- **Diagram**: only when modules, dependencies or a flow changed. One
  `mermaid` block, ≤8 nodes, changed parts marked; use `archify` for anything
  bigger and link it. No structural change → no diagram.

## 3. Host the images

GitHub has no API for PR image upload. Commit the PNGs to an orphan branch
`pr-assets` (created once) under `<slug>/before/` and `<slug>/after/`; link by
sha: `https://github.com/<owner>/<repo>/blob/<assets-sha>/<slug>/after/<name>.png?raw=true`.
`main` stays free of binaries and the links survive branch deletion. Never
commit screenshots to the run branch.

## 4. Write and create

1. Title: imperative, ≤70 chars, behavior not files.
2. Body to `.scratch/<slug>/pr.md` from the template. Budget: **≤~350 words
   of prose**; images and the diagram are not counted. Over budget → cut the
   Changes list first, never the screenshots or the top 3.
3. `gh pr create --base main --head <slug> --title "<t>"
   --body-file .scratch/<slug>/pr.md` (add `--draft` per step 1; use the
   repo's default branch if it is not `main`). Then rewrite the top-3 links
   with the real `<N>` and run `gh pr edit <N> --body-file
   .scratch/<slug>/pr.md`. Print the URL.
4. Stack: `gh stack submit --auto` (one draft PR per layer), then one body
   per layer to `.scratch/<slug>/pr-<NN>.md` and `gh pr edit` each. The
   bottom PR carries Summary, Before/after and Diagram; each layer ≤ ~150
   words (shape in [stacks.md](stacks.md)). Print `gh stack view --short`.

## 5. Merge (`pr` delivery)

Only when the PROFILE consent ledger pre-approves merge-to-main AND review is
green AND, if checks exist, `gh pr checks` is green (no CI → say "no CI";
it is not a pass). Exception: PROFILE `pr-check: none` → the lane's local
check on the branch rebased onto fresh `origin/main` is the pass, and the
summary says so ("local suite|affected check green on <sha>; no PR CI by
design"). Then `gh pr merge <n> --squash --match-head-commit <sha>`, then
`git push origin --delete <branch>` — never `--delete-branch`, which checks
out main locally and fails in a worktree after a good merge (non-zero merge
exit → `gh pr view <n> --json state` decides); the squash body is the
Summary. Stack: mark layers ready (`gh stack submit --open`), then `gh stack
merge --yes --merge` (atomic) and `gh stack sync --prune`. Pending/red
checks → leave open and report. After merge: `git fetch origin` (the main
checkout: `git switch main && git pull`; a worktree never switches to main),
then any post-merge step in PROFILE `Environment facts` (skills repo:
re-install with `npx skills add`).

## Trunk runs

`changes: trunk` → one PR per slice, merged by the feature owner through the
merge lane; rules and commands in `ship-to-trunk`
(`ship-to-trunk`/references/merge-loop.md, § Merge authority). What changes
here:

1. **Slice PR** (dark or non-behavioral): no user-check precondition. The
   gate is the owner's mechanical gates (local runner, `structure:`, lint,
   affected tests) plus the PR check green (`pr-check: none`: the lane's
   local check green on the rebased head, or on a batch top it is part of).
   There is no per-slice review; the one blind range review runs before the
   check (`review-change`). `pr-check: none`: the owner writes the body
   once, after its gates (with a `**check:**` line), and pushes the branch
   only; the repository's merge lane (`merge_lane.py`) fills the check line
   (`local suite|affected check green on batch top <sha7> (tickets
   <slug>/<NN>,<slug>/<NN>); no PR CI by design`), runs `gh pr create` and
   merges, ticket by ticket. Body to `.scratch/<slug>/pr-<NN>.md`,
   **≤ ~120 words**, no screenshots or diagram:
   ```markdown
   <what-this-slice-does>
   **Flag:** dark behind `<Key>` | no behavior change | live: <what> — <why-backward-compatible>
   **Changes:** ≤3 bullets
   **check:** <workflow-name> green @ <sha>
   **Not verified:** <one-line-or-none>
   ```
2. **Release PR** (flags removed, one commit per flag, + version bump +
   changelog) is the release: full body from steps 2–4 (summary,
   before/after, top-3 checks over the feature's merged range), the flags
   removed and any kept on by a red suite, and step 1's gate (`user-check:
   ok`, the range review green at the run's review tier). The owner builds
   and opens it unmerged (enqueued `--no-merge --full`); it stays open until
   the orchestrator asks "Release <X.Y.Z>?" and the user answers Yes.
3. **Merge** per `ship-to-trunk` § Merge authority, never step 5's blanket
   consent: slices through `merge_lane.py` only (never `gh pr merge` by
   hand); the release PR only after the user's Yes. Squash title = the PR
   title, named per the Names rule (`skill://implement/references/hard-rules.md`). Ledger: `slice: <NN> PR #<n> merged @ <sha>`.
4. Stacks only as `ship-to-trunk`'s exception; layers merge as soon as
   green, never `gh stack merge` atomically.

## 6. Report

One line for `deliver`: `PR: <url> — merged | open (<why>) | draft (<why>)`.

## Anti-patterns

- Prose where a before/after pair would show it.
- More than three "must check" items — that is a list nobody follows.
- Device screenshots, or "after" images with no "before".
- A diagram of something that did not change.
- Implying verification that did not run (see the one-line Not verified rule
  in the template).
