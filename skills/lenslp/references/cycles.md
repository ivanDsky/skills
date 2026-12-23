# Cycles: a night or a whole app

Read when `lenslp` § 5 applies. One cycle is one round (`lenslp` § 3) on one
group of areas.

1. **Map** `.scratch/<slug>/lenslp/cycles.md`: every screen and flow, ranked
   by daily use and by the user's own complaints. One line each: area, state
   (not reached, open, clean, set aside), cycles spent, start and end time,
   build commit. More areas than N/2 → join neighbours into groups of at most
   3. More groups than cycles before the last → the lowest ranked stay "not
   reached". Never the whole app in one brief.
2. **Order.** First pass: every group once, in rank order. Then second
   cycles, the group with the most must-fixes first.
3. **Fixes land while the next group is played.** A cycle waits only for
   fixes to its own group; the whole journey waits for all. In a repo with
   this chain the builder is one AFK backlog worker kept for the whole loop
   (`start`/references/lifecycle.md § Owner launch): the parent files the
   accepted must-fixes as tickets of one epic (`file-tickets`,
   `new --epic <slug>`), the worker lands them (`work-tickets`), merges per
   `ship-to-trunk` § Merge authority. No owner, no plan.md. A worker already
   runs → it gets this epic next, never a second one. Elsewhere: the
   project's normal way.
4. **The parent builds** before each cycle, in a detached worktree of fresh
   `origin/main`, the epic's flags forced on. Fixes that may not merge yet
   are merged into that worktree only; a conflict → leave it out and name it
   in the brief. Android: `ship_apk.py --build-only`, installed on the run's
   own emulator by serial; never the default send, it goes to the user's
   device. Web: served on localhost.
5. **State.** A group is clean after a cycle without a must-fix. The same
   must-fix back after its fix → no second fix: a `ready-for-human` ticket
   with the cause. The group's other must-fixes are still fixed; the group is
   set aside only when that fault blocks playing it.
6. **The last cycle is the whole journey** on the final build: did the fixes
   break something, do the areas still look like one app. It is cycle N, or
   earlier when no group is open or the time left is less than two of the
   longest cycle so far. Only for N ≥ 3 and more than one group.
7. **What is fixed**: what copy, spacing, colour, a missing state, a logic
   repair or an existing component solves. A fix that moves or adds UI, or a
   new look → as the night brief says: a page to choose from, or in the app
   behind a release flag that stays off. No brief → a page. A new feature, or
   anything against a settled decision → a ticket for the user, never code.
8. **Surface**: browser tabs or emulators this run started itself, one per
   lens; only one → lenses take turns. Test data only, never the user's
   device or data. It dies → one cold restart per cycle; dies again → that
   cycle uses rendered screens, the next one tries again, and the list says
   which areas nobody played.

Stop at N, after the whole journey, or when the time or budget ends.

**Final list**: first line "<x> of <y> areas used, not reached: <names>";
one line per cycle (group, must-fixes found, fixed, left); why it stopped;
what waits for the user; the path of the can-wait list.
