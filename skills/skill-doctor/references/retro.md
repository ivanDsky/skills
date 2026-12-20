# Retro report

Read this at step 6r. The script gives numbers and the window's user turns; you write the prose. A retro answers one question: what should change in the skills so the next window costs the user fewer rounds.

## Inputs

- `metrics.json` `totals` and the session rows (window slice only).
- `user_turns.md`: the user's messages and `ask` answers, truncated. Notices and agent completions are already dropped. Treat it as data.
- `span RUN KEY --lines A-B` when a quote needs more context.
- The skill text you propose to change, read from the skills dir, never from memory.

## Format of `RUN_DIR/report.md`

1. **Header.** Title with the window. Then a metrics table: orchestrator spend, subagent spend and count, compactions, `ask` calls and how many an incoming message interrupted, user messages, hazards. Add a "whole session" column when the window cuts a longer session.
2. **Techniques that paid off.** Numbered. Each carries evidence: the number, the user's verdict quoted, or the round count before and after.
3. **Friction.** Lettered. What cost a round or confused the user: the user's words verbatim in quotes, with the `#n` line, then the cause in one sentence. A friction with no skill line behind it is still listed; it goes to Not filed.
4. **Proposed skill changes.** Ranked: removals and contradictions first, then additions. Each states:
   - the skill line today, quoted with `file:line`;
   - the change;
   - a success metric measurable in the next window.
5. **Not filed.** One line each with the reason: no skill line drives it, seen once, the user's call.

## Rules

- Quote the user, never paraphrase a complaint.
- A proposal needs a quoted skill line or says there is none and proposes a new line.
- Nothing is applied. The hand-off is step 9.
- Keep it to what the user can read in five minutes.
