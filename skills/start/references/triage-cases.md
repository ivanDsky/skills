# Triage cases

Worked examples per branch. Read when the branch call is close; the tree in
SKILL.md stays the contract.

| Ask | Branch | Why |
|---|---|---|
| "/start fix the typo in the settings footer" | Quick task | 1 file, no interface, no irreversible op, no deploy → this session codes it, `user-check` (build + one step), on OK fast-tier review; no plan, no owner. |
| "/start add a settings page with toggles for notifications" | Feature | New public interface (new page + persisted settings) → `plan-feature` here, then one AFK owner builds it. |
| "/start could we render the timeline as one big canvas? sketch it" | Prototype (big) | The question is about real rendering performance on real data — a fake page cannot answer it → feature chain + prototype flag, fast-tier gates. |
| "/start prototype the reminders screen, show me a few options" | Prototype (quick) | A look-and-feel question answerable on a page → `prototype`: 2-3 variants in one HTML file, judged on the phone via a served, checked URL (`prototype` § 3); no plan, no owner. |
| "/start mock up settings, profile and paywall before we build them" | Prototype (quick, 3 tasks) | Three questions → three subagents, one page each, plus the index page. |
| "/start build the billing export" (first chain-worthy ask in a repo with no orientation map) | Unmapped codebase → re-triage | Run `map-codebase`, fill PROFILE.md care-axes, then classify again — often the map reveals the ask is smaller or bigger than it looked. |
| "/start continue" with a running plan or claimed tickets | Resume offer | List running owners (board labels, `.scratch/*/resume.md`) and claimed tickets, offer resume (owner relaunch from `resume.md`, or `work-tickets`); classify nothing new. |
| "/start streaks and /start leaderboard, both today" | Two features, two owners | Plan each with the user here, one at a time; each frozen plan gets its own owner and worktree (max 2 owners); a third waits for a free slot. |
| "/start take the three timer bugs while I plan streaks" | Backlog worker + feature | The bugs go to the AFK backlog worker (`work-tickets`, one pack); this session keeps planning. |
| "/start quick patch" that adds a public API endpoint | Feature (override rejected) | The quick-task test is a checklist, not a label; a new public interface fails it regardless of what the ask calls itself. |
| "/start prototype the importer — and we WILL ship it to prod" | Prototype, deploy question | Prototype flag holds, but the `plan-feature` question batch must carry the deploy question (`deploy: main | standalone | none`) so shipping is explicit, not silent. |
| "/start competitions: new reveal animation and a tablet results screen" | Feature + prototype loop | New screen and new motion → redesign check fires, "Prototype first?" rides the question batch; `prototype` § 5 loops with the user (phone and tablet frames, motion page, playground if HTML cannot prove the motion); the plan approval waits for the freeze; the owner asks no taste questions. |
| "/start the timer overlaps the board on tablet" | Bug + redesign check | `diagnose-bug` finds the layout itself is the cause and the fix moves the timer → one line "this fix is a redesign", "Prototype first? ➡️ yes"; the loop freezes the new layout before the fix's code. |
| "/start fix these five spacing and copy nits on the results screen" | Quick task or fixes path, no prototype | Existing screen, no redesign and no new motion → the redesign check does not fire; no question. |

Near-miss pattern: a user says "quick" but the checklist says feature — the
checklist wins; say so in one line in the run plan.
