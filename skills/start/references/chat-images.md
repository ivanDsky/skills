# Pictures in chat

Read before opening a picture or putting one in a chat reply. Chat fits a few
still pictures the user only needs to look at. Options to choose from, a
prototype, motion or a larger set goes to a served page (`prototype` § 3
Serve).

## Hard rule: one way to open a picture

Every picture an agent opens is copied into the user's chat, and plain WebP
opens there as a black screen. So open pictures only through the script, no
exception for a quick look, a subagent or a browser screenshot:

- **File** (screenshot, render, frame, download):
  `bash ~/.agents/skills/start/scripts/look.sh in.png [out.webp]`, then read
  the path it prints. It converts any format and fails when the result is not
  `VP8X`.
- **Browser tab in omp**: `%load` the absolute path of
  `start`/scripts/look.js once per eval js kernel, then `await look(tab)` or
  `await look("/path/pic.png")`.
- **Never** `tab.screenshot()` without `{silent: true}`, and never read a
  `.png`, `.jpg` or `.webp` directly. Another tool shows a picture by itself →
  make it write a file instead, then use the script.
- **Every prompt for a subagent or worker that may see pictures** carries this
  rule; it is in the hard rules block (`implement`/references/hard-rules.md).

## Pictures in a reply

- **WebP in its extended form, `VP8X`.** Encoders write plain `VP8` or `VP8L`
  by default, which shows in the reply but opens as a black screen. Make the
  file with `look.sh in.png <project>/.scratch/<slug>/shots/out.webp`. PNG, JPG
  and GIF also open. Never AVIF or BMP.
- **Under 3 MB each.** Better Paseo does not draw a larger file.
- **Inside the project**, for example `.scratch/<slug>/shots/`, linked by
  absolute path: `![what it shows](/abs/path/shot.webp)`. The plugin refuses to
  open a tool row's image from outside the project.
- **In the final message of the turn, with no tool call after it.** Text
  written before a tool call, an ask form included, can reach the user only as
  a thinking summary, without its pictures.
- **A decision about pictures** → served page linked from the ask form. Never
  pictures in chat followed by a form.
- **Post the picture yourself.** The copy of an opened picture sits in a tool
  row, which the user may never unfold.

## Evidence

Tapped on the user's tablet, 2026-12-23: Paseo app 0.22.4, Better Paseo 1.10.0.
"Plugin" and "Paseo" are the setting Messages → Plugin markdown for replies,
on and off.

| Format | Plugin | Paseo |
|---|---|---|
| PNG, JPG | opens | opens |
| GIF, extended WebP (`VP8X`) | opens | opens |
| WebP, plain (`VP8`) or lossless (`VP8L`) | black screen | opens |
| BMP | opens | broken |
| AVIF | black screen | broken |

The 3 MB cap and the project-folder limit come from the plugin's source, not
from this test. Recheck the table after a Paseo or Better Paseo update before
loosening a rule.

Same day, 60 minutes of one session's copies: every picture opened through the
script arrived as `VP8X`; every bare `tab.screenshot()` arrived as `VP8` or PNG,
and the user reported a black one among them.
