#!/bin/bash
# look.sh IN [OUT.webp]: turn any picture into one that opens in the user's chat, print its path.
# Extended WebP (VP8X), longest side at most 1568 px. OUT defaults to a new file in /tmp/look/.
# Why: a picture an agent opens is copied into the chat, and plain WebP opens there as a black screen.
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: look.sh IN [OUT.webp]" >&2; exit 2; }
[ -f "$1" ] || { echo "look.sh: no such file: $1" >&2; exit 1; }
if [ $# -ge 2 ]; then out=$2; else mkdir -p /tmp/look; out=$(mktemp /tmp/look/XXXXXXXX).webp; rm -f "${out%.webp}"; fi
case $out in *.webp) ;; *) echo "look.sh: OUT must end in .webp" >&2; exit 2 ;; esac
py=(python3)
python3 -c "import PIL" 2>/dev/null || py=(uv run -q --with pillow python)
"${py[@]}" - "$1" "$out" <<'PY'
import sys
from PIL import Image
src, out = sys.argv[1:]
exif = Image.Exif()
exif[270] = "chat"  # metadata makes the encoder write VP8X
image = Image.open(src)
image = image.convert("RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB")
image.thumbnail((1568, 1568))
image.save(out, "WEBP", quality=85, exif=exif)
if open(out, "rb").read(16)[12:] != b"VP8X":
    sys.exit("look.sh: not VP8X: " + out)
PY
echo "$out"
