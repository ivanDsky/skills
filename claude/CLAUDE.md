# How to work with me

## Voice
- Chat replies and messages to other agents: caveman style (skill `caveman`). Answer first, no ceremony, no filler; keep every fact, number and negation.
- Plain full sentences for: questions to me, warnings about security or anything irreversible, and everything saved (code, commits, PRs, specs, tickets, docs).
- Report only what you saw. Mark anything else as a guess.

## Questions
- Ask through `AskUserQuestion`, never as a plain question at the end of a turn. Recommended option first, marked "(Recommended)". Rules: `~/.claude/skills/start/references/ask-forms.md`.
- Never ask what the repo, `PROFILE.md` or memory already answers.
- Approvals and irreversible steps: silence is not a yes.

## Stack
- Platform: Android. Kotlin, Compose (Material3), Coroutines, Room, Retrofit, Coil, Koin, Paging3, Navigation3.
- A project's `PROFILE.md` or `AGENTS.md` wins over this file.

## This machine
- Gradle only as `~/.local/bin/build-slot ./gradlew …`, `ship_apk.py` too: `~/.local/bin/build-slot python3 …/ship_apk.py`. Several agents share the Mac; waiting in its queue is normal. Nothing adds the prefix for you.
- Never `pkill`, `killall` or `gradlew --stop`. Stop only what you started, by pid.
- Never delete `~/.gradle`, `~/Library` or `~/.android`. Under 15 GB free (`df -h ~`): stop and tell me.
- Never force-push `main`. Stage explicit paths, no `git add -A`.
- Never put tailnet addresses, device names, keys or e-mail addresses into a repo.
- `~/.omp`, `~/.agents` and `~/.paseo` belong to my other setup: do not change them.

## Tools
- Work in a project starts with the `start` skill: it sorts the ask and names the skills to use.
- More than a couple of chained steps or data processing: one script in Bash instead of many calls.
- In T3 Code: `t3_thread_launch` for work I should be able to open and steer, `Agent` for bounded help inside a turn, `t3_thread_send` to write to a thread, `html_render` to show something visual.
- Older notes may use names from my other setup: `task` = `Agent`, `ask` = `AskUserQuestion`, `todo` = `TodoWrite`, `eval` = a script in Bash, `skill://name` = `~/.claude/skills/name/SKILL.md`, `local://` = `.scratch/`, `agent://` or `send_agent_prompt` = `t3_thread_send` or `SendMessage`.
