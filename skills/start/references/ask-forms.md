# Ask-form rules

Read before writing any ask-tool form, in any skill (planning batch, check
form, prototype verdict, lens findings, approvals). The user reads forms on a
phone or tablet in a client that renders only a subset of HTML; a form that
is hard to read costs a round ("still hard to read on this amount of
points", "I forgot what block is", "what are industry standards"). While the
project has an ask agent (`ask-agent`), only it writes forms; everyone else
gives it the content these rules need: plain context, options, the standard.

## Render

- Text only. No `<table>` (rows show as `a | b | c`), no `<b>` or `<code>`
  carrying meaning (some clients render them invisibly), no nested lists. A
  diagram or table goes in an opened page or in chat, linked from the form.
- Pictures the question is about go in a served page linked from the form.
  Pictures in chat text before the form may never reach the user
  ([chat-images.md](chat-images.md)).
- Toggle controls (booldeck) can come back empty: use checkboxes or radios.
- Plain prose, no internal ids; explain through the user's own domain.

## Size

- At most 5 questions per form, at most 4 context lines above the controls,
  each one plain sentence of about 12 words; a line that wraps counts as 2.
- One idea per question. To confirm a summary, give each piece its own
  fieldset (1-line legend, "Yes" / "Not quite"), never one big list above a
  single "agree?".
- More detail → write a file (`.scratch/<slug>/grill.md`) and show only the
  path.

## Options

- Recommended option first, marked ➡️ and preselected. Approvals, verdicts
  and anything irreversible get no preselect.
- The recommended option names the standard: which well-known app or
  platform default does it this way ("Things and Todoist: swipe to
  complete"). No standard exists → say so in one line.
- A new term gets a one-line definition the first time it appears, in the
  question that uses it.

## Answers

- "Idk", "what's the standard", "what's this about" → the user wants the
  decision made, not a lecture. Research it (reference apps, platform
  docs), pick the standard, log it `assumed: <decision> — <standard and
  why>`, and state it in one line at the top of the next form so it can be
  overturned there.
- An ask "interrupted by message" is not an answer: handle the message,
  then send the same form again, updated.
- Findings from blind lenses ride in the next form, one line each, as a
  question or an `assumed:` line, never as a wall of context.
