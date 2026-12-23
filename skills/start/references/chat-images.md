# Pictures in chat

Read before putting a picture in a chat reply. Chat fits a few still pictures
the user only needs to look at. Options to choose from, a prototype, motion or
a larger set goes to a served page (`prototype` § 3 Serve).

## Rules

- **WebP in its extended form, `VP8X`.** Encoders write plain `VP8` or `VP8L`
  by default, which shows in the reply but opens as a black screen. Metadata
  in the file makes the encoder write `VP8X`. Convert any picture, a plain
  WebP included (needs Pillow; without it, `uv run --with pillow python -c …`):

  ```bash
  python3 -c "import sys; from PIL import Image as I; e = I.Exif(); e[270] = 'chat'; I.open(sys.argv[1]).save(sys.argv[2], quality=85, exif=e)" in.png out.webp
  head -c 16 out.webp | tail -c 4    # must print VP8X
  ```

  PNG, JPG and GIF also open and need no conversion. Never AVIF or BMP.
- **Under 3 MB each.** Better Paseo does not draw a larger file.
- **Inside the project**, for example `.scratch/<slug>/shots/`, linked by
  absolute path: `![what it shows](/abs/path/shot.webp)`. The plugin refuses to
  open a tool row's image from outside the project.
- **In the final message of the turn, with no tool call after it.** Text
  written before a tool call, an ask form included, can reach the user only as
  a thinking summary, without its pictures.
- **A decision about pictures** → served page linked from the ask form. Never
  pictures in chat followed by a form.
- **Post the original yourself.** The copy that appears on its own when an
  agent reads an image can be re-encoded as plain WebP.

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
