# Ask-form rules

Read before every `AskUserQuestion` call, in any skill (planning batch, check
form, prototype verdict, lens findings, approvals). The user often answers on
a phone or tablet; a form that is hard to read costs a round ("still hard to
read on this amount of points", "I forgot what block is", "what are industry
standards").

## What the tool takes

1 to 4 questions per call. Each has a short header, the question, and 2 to 4
options with a label and a description; `multiSelect` when several may be
true. The user can always type an own answer, so never add an "Other" option.
There is no HTML, no preselection and no free-text field:

- A skill says "preselect" or "➡️" → put that option first and end its label
  with "(Recommended)".
- A skill says "one free-text field" → ask with two options ("OK, go on",
  "I have feedback") and say in the question that feedback can be typed as
  the own answer.
- A skill's form holds more than 4 questions → split it by topic into
  several calls, the most important first. Anything that does not need an
  answer goes in the message before the call.

## Order

- One topic per call. Never mix topics to fill the 4 questions.
- Before the first call write a short message: the topics in order, one line
  each, plus any link the first call needs.
- Text written before a tool call may show folded. What the user must know to
  answer stands in the question itself.

## Text

- Labels short: a name plus a few words. The explanation goes in the option's
  description, one or two plain sentences.
- One idea per question. To confirm a summary, ask about each piece
  ("Yes" / "Not quite"), never one big list above a single "agree?".
- At most 4 short lines of context per question. More detail → a file
  (`.scratch/<slug>/grill.md`) or a page, and only its path or link.
- Links as the full visible URL, checked with `curl` right before the call,
  never hidden behind words.
- Plain prose, no internal ids. Explain through the user's own domain
  (Android, Kotlin, Compose: "Container = composable + ViewModel").
- A new term gets a one-line definition where it first appears.
- Pictures and diagrams the question is about go on a served page linked from
  the question ([chat-images.md](chat-images.md)).

## Options

- The recommended option names the standard: which well-known app or platform
  default does it this way ("Things and Todoist: swipe to complete"). No
  standard → say so in one line.
- Approvals, taste verdicts and anything irreversible: no option is marked
  recommended.

## Answers

- "Idk", "what's the standard", "what's this about" → the user wants the
  decision made, not a lecture. Research it (reference apps, platform docs),
  pick the standard, log it `assumed: <decision> — <standard and why>`, and
  state it in one line before the next form so it can be overturned there.
- A form the user dismissed or answered with an unrelated message is not
  answered: handle the message, then ask again, updated.
- An own answer can carry files or pictures: read them before acting.
- Findings from blind lenses ride in the next form, one line each, as a
  question or an `assumed:` line, never as a wall of context.
