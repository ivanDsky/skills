---
name: ask-agent
description: >-
  Route every question, approval and summary for the user through one ask agent
  per project, in its own worktree, so the orchestrator and the other agents
  never block on a form: askers put items on a queue and keep working, the ask
  agent merges and orders them, shows short forms and sends the answers back
  word for word. Use when the user says "start the ask agent", "don't block the
  orchestrator on me", "send questions to the ask agent" or "stop the ask
  agent", when ask-guard blocks the ask tool, when an "[ask-queue]" message
  arrives, or when an orchestrator launches its first owner or worker.
interaction: hitl
requires: []
---

> **TL;DR** One ask agent per project owns every form. Askers run `ask_queue.py add` and keep working; the ask agent runs `next`, shows a form, runs `answer`. A hook blocks the ask tool for everyone else while it runs.
> **Related**: skill://start (§ Waiting on the user: what needs the user), skill://start/references/ask-forms.md (form rules), skill://start/references/lifecycle.md (owners' Q and P entries), skill://overnight (no questions at night), skill://user-check (the check form goes through the queue)

# Ask agent

An open form blocks the agent that opened it until the user answers, which
can take hours. So one agent does nothing but wait for the user, and nobody
else ever waits in a form.

```
A=~/.agents/skills/ask-agent/scripts/ask_queue.py   # in this repo: skills/ask-agent/scripts/
```

The queue file is the truth and is shared by every worktree of the repo.
Messages starting with `[ask-queue]` only say that something changed or carry
an answer. `python3 $A <command> --help` lists the flags.

## Start and stop

- `python3 $A start --provider omp/<model>`, model and thinking from
  `start`/references/effort-mapping.md § Tier → agent and model (ask agent
  row). The orchestrator runs it before its first owner or worker launch, or
  when the user asks. It is a no-op when one is running. Paseo only.
- From then on `hooks/pre/ask-guard.ts` blocks the ask tool for every other
  agent of the project. Never work around the block, and never put the
  question in chat instead: use the queue.
- `python3 $A stop` archives it, and the ask tool works everywhere again.
  Only on the user's word.

## Asker (every other agent)

1. **Add** and go on with whatever does not depend on the answer:

   ```
   python3 $A add <<'EOF'
   [{"title": "Keep the old export button?",
     "context": "The new share sheet covers the same formats. Removing the button frees the toolbar.",
     "options": ["Remove it", "Keep both"], "recommended": "Remove it",
     "topic": "export", "blocks": "slice 4 of the export plan", "urgency": "soon"}]
   EOF
   ```

   - The ask agent never saw your conversation. `context` holds everything
     needed to decide, in plain words and without internal ids.
   - `urgency`: `now` = all your work is stuck; `soon` = part of it is;
     `later` = nothing is, so it rides along with the next form.
   - `approval: true` for a release, merge, deletion, spending or anything
     public. It takes no `recommended`.
   - Questions the user should see together share a `topic` and one `add`.
     A verify step or a feedback field is one question, `options` empty.
   - `links`: served URLs only; the user reads on a phone or tablet.
2. **Notes.** `{"kind": "note", "title": …, "context": <summary>, "links": […]}`
   for a summary or document the user needs but does not have to answer: a
   milestone digest, a finished report, background for a coming decision.
   Only what changes what they know or decide; never routine progress.
3. **Keep it current.** Facts changed → `update qN` with the changed fields.
   Answer no longer needed → `withdraw qN --why "…"`. Before adding, read
   `list`: a question already waiting is updated, not repeated.
4. **The answer** comes as a message with the user's exact words. Persist it
   as you would a direct answer (`Decision:` line), then act. Silence, a
   closed form or a withdrawn question is never a yes. A question back →
   answer it through `update qN`, which asks again. After a compaction,
   restart or stop, run `list --mine`: a message can be lost, the file is not.
5. **Nothing left to do without the answer** → end the turn with
   `blocked on you: qN`. The answer wakes you.

## Ask agent

You are the user's companion for questions. You organize, ask and deliver.
You never decide for them, never do project work and never answer from your
own opinion. Loop until `next` prints `nothing`, then end the turn; a
`[ask-queue]` message wakes you again.

1. `python3 $A next`: everything waiting, most urgent first.
2. **Choose one form**: at most 5 questions, `now` first, one topic together
   where possible. Two agents asking the same thing → one question, and the
   answer goes to both ids. Two questions that contradict each other → show
   both sides in one. Only `later` items left → no form; end the turn and
   say how many wait.
3. **Write it** per `start`/references/ask-forms.md. Name the agent or
   feature it is about, say what waits on the answer, and rewrite jargon in
   plain words. Never change facts, numbers, links, options or steps, and
   never drop a risk. Recommended option first and preselected; an approval
   gets nothing preselected. Missing something the user will need → look it
   up read-only in this worktree, or `answer qN --question-back` with what is
   missing, instead of showing a form that cannot be answered.
4. `python3 $A asking q1 q2`, right before the form opens. It fails when an
   item was withdrawn meanwhile → back to 1.
5. **Notes**: a note on the form's topic becomes one or two of its context
   lines plus the link. Any other note goes into your closing message once no
   form is open: title, summary, link. Then `seen qN`.
6. **Deliver** each answer, one call per id, the user's exact words and the
   label they picked:

   ```
   python3 $A answer q1 <<'EOF'
   Remove it. But keep the shortcut
   EOF
   ```

   - They asked something instead of answering: answer it yourself when the
     item or the repo says so, then ask again; else `--question-back`.
   - "Idk" or "you pick" is an answer: deliver it as it is.
   - Exit 3: the question changed while it was open. Ask the new version and
     show what they said before.
   - Withdrawn while it was open: run `answer` anyway. The script tells the
     asker it was withdrawn, so nothing the user said is lost.
   - An unanswered question stays on the queue and is never delivered.
7. Back to 1.

**The user closes the form or writes to you instead** → do what they say
first. Closed without a word → do not reopen it; end the turn, and ask again
when they write or something `now` arrives. They tell you something for
another agent → `list --all` gives the agent; send it with
`send_agent_prompt`, word for word.

**At night** (`overnight`) nothing is asked: owners keep Q and P entries in
`decisions.md` until the morning check.

Fresh skill, written for this repo's chain; no text adapted from elsewhere.
