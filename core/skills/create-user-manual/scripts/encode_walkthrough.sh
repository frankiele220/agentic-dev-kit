#!/usr/bin/env bash
# Retime the source recording per the plan, composite the annotation overlays,
# and bookend it with the title / end cards.
#
#   ./encode_walkthrough.sh <source.mp4> <build-dir> <out.mp4> [420|444]
#
# Three ffmpeg traps are handled here; changing them will silently break things:
#
#  1. -ss/-to must be INPUT options (before -i). As output options they cap the
#     output duration instead of trimming the input, so setpts speed-ups get
#     clamped back to the original length.
#  2. ffmpeg reads stdin, so inside a `while read` loop it eats the remaining
#     plan lines. -nostdin prevents that.
#  3. CFR rounding makes each encoded clip a frame or two longer than the float
#     duration asked for. Over dozens of clips that drift desynchronises the
#     captions, so the overlay list is built from the ACTUAL encoded durations.
set -euo pipefail

SRC="$1"; BUILD="$2"; OUT="$3"; CHROMA="${4:-420}"
SEGS="$BUILD/segs"; mkdir -p "$SEGS"; rm -f "$SEGS"/*.mp4

echo "→ retiming segments"
while read -r i t0 t1 rate; do
  ffmpeg -nostdin -v error -ss "$t0" -to "$t1" -i "$SRC" -an \
    -vf "setpts=(PTS-STARTPTS)/$rate,fps=30" \
    -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p \
    -video_track_timescale 15360 "$SEGS/s$(printf '%02d' "$i").mp4" -y
done < "$BUILD/retime_plan.txt"

for f in "$SEGS"/*.mp4; do echo "file '$(cd "$(dirname "$f")" && pwd)/$(basename "$f")'"; done > "$BUILD/segs_list.txt"
ffmpeg -nostdin -v error -f concat -safe 0 -i "$BUILD/segs_list.txt" -c copy "$BUILD/retimed.mp4" -y

echo "→ timing the overlay track to the encoded clips"
python3 - "$BUILD" <<'PY'
import pathlib, subprocess, sys
b = pathlib.Path(sys.argv[1]); ov = (b / "overlays").resolve()
durs = [float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
        "-of","default=noprint_wrappers=1:nokey=1",str(f)],capture_output=True,text=True).stdout)
        for f in sorted((b/"segs").glob("*.mp4"))]
lines = []
for i, d in enumerate(durs, 1):
    lines += [f"file '{ov}/ov_{i:02d}.png'", f"duration {d:.4f}"]
lines.append(f"file '{ov}/ov_{len(durs):02d}.png'")
(b / "overlay_list.txt").write_text("\n".join(lines) + "\n")
print(f"   base video {sum(durs):.1f}s across {len(durs)} clips")
PY

W=$(ffprobe -v error -select_streams v -show_entries stream=width  -of default=nw=1:nk=1 "$BUILD/retimed.mp4")
H=$(python3 -c "import subprocess;print(int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=height','-of','default=nw=1:nk=1','$BUILD/retimed.mp4'],capture_output=True,text=True).stdout))")
CH=$(python3 -c "from PIL import Image;print(Image.open('$BUILD/overlays/ov_01.png').size[1])")

if [ "$CHROMA" = "444" ]; then PIXFMT=yuv444p; PROF=(-profile:v high444); CRF=18
else PIXFMT=yuv420p; PROF=(); CRF=20; fi

echo "→ compositing (${W}x${CH}, $PIXFMT, crf $CRF)"
ffmpeg -nostdin -v error -y \
  -i "$BUILD/retimed.mp4" \
  -f concat -safe 0 -i "$BUILD/overlay_list.txt" \
  -loop 1 -t 5 -i "$BUILD/card_title.png" \
  -loop 1 -t 4 -i "$BUILD/card_end.png" \
  -filter_complex "\
[0:v]fps=30,pad=$W:$CH:0:0:color=0x0B1F4B,setsar=1[base];\
[1:v]fps=30,format=rgba,scale=$W:$CH[ov];\
[base][ov]overlay=0:0:eof_action=pass:shortest=1,format=$PIXFMT,setsar=1[main];\
[2:v]fps=30,scale=$W:$CH,setsar=1,format=$PIXFMT[t];\
[3:v]fps=30,scale=$W:$CH,setsar=1,format=$PIXFMT[e];\
[t][main][e]concat=n=3:v=1:a=0[out]" \
  -map "[out]" -an -c:v libx264 -preset medium -crf "$CRF" -pix_fmt "$PIXFMT" "${PROF[@]}" \
  -movflags +faststart "$OUT"

ffprobe -v error -show_entries format=duration,size \
        -show_entries stream=codec_name,profile,pix_fmt,width,height \
        -of default=noprint_wrappers=1 "$OUT"
