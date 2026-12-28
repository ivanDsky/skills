# Pictures in chat

Read before putting a picture in a reply. Chat fits a few still pictures the
user only needs to look at. Options to choose from, a prototype, motion or a
larger set goes to a served page (`prototype` § 3 Serve).

## Opening one

Read PNG and JPG files directly. A browser or device screenshot is written to
a file first (`.scratch/<slug>/shots/`), so it can be linked later. A very
large picture is scaled down first (`sips -Z 1600 in.png --out out.png`): it
costs less and shows the same.

## Showing one

- **T3 Code**: `html_render` when it is there; it draws HTML and local images
  in the thread, good for before/after pairs and small diagrams.
- **Otherwise** a link with an absolute path:
  `![what it shows](/abs/path/shot.png)`.
- PNG or JPG, under 3 MB. Not AVIF or BMP. For a smaller file
  `bash ~/.claude/skills/start/scripts/look.sh in.png out.webp` writes an
  extended WebP; whether other WebP forms open in T3 Code is not tested.
- In the final message of the turn, not before a tool call.
- A decision about pictures → a served page linked from the question, never
  pictures in chat followed by a form.
