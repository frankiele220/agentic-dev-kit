#!/usr/bin/env bash
# Usage: render_crops.sh <file.svg>
# Writes viewBox-cropped copies (left/right/top/bottom halves) to a temp dir, renders each to PNG,
# and prints the PNG paths. QuickLook (qlmanage) squares its output, which is why we crop.
set -euo pipefail
svg="${1:?usage: render_crops.sh <file.svg>}"
out="$(mktemp -d)"
python3 - "$svg" "$out" <<'PY'
import re, sys, os
src, out = sys.argv[1:3]
s = open(src, encoding="utf-8").read()
m = re.search(r'viewBox="\s*([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)[ ,]+([-\d.]+)\s*"', s)
if not m:
    sys.exit("no viewBox in " + src)
x, y, w, h = map(float, m.groups())
crops = {"left": (x, y, w/2, h), "right": (x + w/2, y, w/2, h),
         "top": (x, y, w, h/2), "bottom": (x, y + h/2, w, h/2)}
for name, (cx, cy, cw, ch) in crops.items():
    vb = f'viewBox="{cx:g} {cy:g} {cw:g} {ch:g}"'
    t = s.replace(m.group(0), vb, 1)
    t = re.sub(r'(<svg\b[^>]*?)\swidth="[^"]*"', r'\1', t, count=1)
    t = re.sub(r'(<svg\b[^>]*?)\sheight="[^"]*"', r'\1', t, count=1)
    t = t.replace("<svg", f'<svg width="{cw:g}" height="{ch:g}"', 1)
    open(os.path.join(out, name + ".svg"), "w", encoding="utf-8").write(t)
PY
if command -v qlmanage >/dev/null 2>&1; then
  for f in left right top bottom; do
    qlmanage -t -s 1600 -o "$out" "$out/$f.svg" >/dev/null 2>&1
    echo "$out/$f.svg.png"
  done
elif command -v rsvg-convert >/dev/null 2>&1; then
  for f in left right top bottom; do
    rsvg-convert -w 1600 "$out/$f.svg" -o "$out/$f.png"
    echo "$out/$f.png"
  done
else
  echo "No renderer found (need qlmanage on macOS or rsvg-convert); cropped SVGs are in $out" >&2
  exit 1
fi
