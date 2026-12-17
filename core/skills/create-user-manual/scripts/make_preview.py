#!/usr/bin/env python3
"""Turn a finished walkthrough video into a small looping recap for the deck's last slide.

One representative frame per annotated step, held for a beat, optionally cross-dissolving
into the next. Format comes from the output extension:

    .webp   animated WebP  — recommended. 24-bit, so no dithering, and lossy compression
                             makes crossfades affordable (~2.5 MB for 37 steps at 800px).
    .png    animated PNG   — lossless and crisp, but every crossfade frame is stored in
                             full, so fades roughly quadruple the size. Fine without fades.
    .gif    animated GIF   — 256-colour ceiling. Flat UI greys dither visibly and text
                             edges band. Only worth it for maximum compatibility.

    python3 make_preview.py walkthrough.mp4 --times "$(cat build/step_times.txt)" \
            --out out/recap.webp --fade 3

Held frames are identical, so the hold itself compresses to almost nothing — that is what
makes a whole walkthrough small enough to base64 into a slide deck.
"""
import argparse, pathlib, shutil, subprocess, sys, tempfile

from PIL import Image


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed:\n{' '.join(cmd)}\n{r.stderr[-2000:]}")


def grab(video, times, width, tmp):
    frames = []
    for i, t in enumerate(times):
        p = tmp / f"k{i:03d}.png"
        run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1", "-vf", f"scale={width}:-2:flags=lanczos", str(p), "-y"])
        frames.append(Image.open(p).convert("RGB"))
    return frames


def sequence(keys, hold_ms, fade, fade_ms):
    """Interleave held keyframes with cross-dissolve frames.

    hold_ms may be a single value or one per keyframe. Holding a frame costs almost
    nothing in file size — it is one image with a long duration — so pacing for
    readability is effectively free.
    """
    if not isinstance(hold_ms, (list, tuple)):
        hold_ms = [hold_ms] * len(keys)
    seq, durs = [], []
    for i, k in enumerate(keys):
        seq.append(k); durs.append(int(hold_ms[i]))
        if fade and i < len(keys) - 1:
            for j in range(1, fade + 1):
                seq.append(Image.blend(k, keys[i + 1], j / (fade + 1)))
                durs.append(max(20, fade_ms // fade))
    return seq, durs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--times", required=True, help="comma-separated timestamps, one per step")
    ap.add_argument("--out", required=True, help="output .webp / .png (APNG) / .gif")
    ap.add_argument("--hold", type=float, default=1.0, help="seconds each step is held")
    ap.add_argument("--holds", help="comma-separated per-step holds (overrides --hold); "
                                    "render_overlays.py writes step_holds.txt for this")
    ap.add_argument("--fade", type=int, default=0, help="cross-dissolve frames between steps")
    ap.add_argument("--fade-ms", type=int, default=300, help="total ms per transition")
    ap.add_argument("--width", type=int, default=800)
    ap.add_argument("--quality", type=int, default=82, help="WebP quality")
    ap.add_argument("--colors", type=int, default=96, help="GIF palette size")
    a = ap.parse_args()

    times = [float(t) for t in a.times.split(",") if t.strip()]
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    ext = out.suffix.lower()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="recap_"))

    try:
        keys = grab(a.video, times, a.width, tmp)
        if a.holds:
            per = [float(x) for x in a.holds.split(",") if x.strip()]
            if len(per) != len(times):
                sys.exit(f"--holds has {len(per)} values but --times has {len(times)}")
            hold_ms = [int(x * 1000) for x in per]
            hold_total = sum(per)
        else:
            hold_ms = int(a.hold * 1000)
            hold_total = len(times) * a.hold

        if ext == ".gif":
            if a.fade:
                print("note: skipping crossfades — GIF's 256-colour palette makes blended "
                      "frames dither badly. Use .webp for smooth transitions.", file=sys.stderr)
            per_gif = ([m / 1000 for m in hold_ms] if isinstance(hold_ms, list)
                       else [a.hold] * len(keys))
            lines = []
            for i in range(len(keys)):
                lines += [f"file '{tmp}/k{i:03d}.png'", f"duration {per_gif[i]:.3f}"]
            lines.append(f"file '{tmp}/k{len(keys)-1:03d}.png'")
            (tmp / "list.txt").write_text("\n".join(lines) + "\n")
            pal = tmp / "pal.png"
            run(["ffmpeg", "-nostdin", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", str(tmp / "list.txt"),
                 "-vf", f"palettegen=max_colors={a.colors}:stats_mode=diff", str(pal), "-y"])
            run(["ffmpeg", "-nostdin", "-v", "error", "-f", "concat", "-safe", "0",
                 "-i", str(tmp / "list.txt"), "-i", str(pal),
                 "-lavfi", "paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                 "-gifflags", "+transdiff", "-loop", "0", str(out), "-y"])
            n = len(keys)
        else:
            seq, durs = sequence(keys, hold_ms, a.fade, a.fade_ms)
            if ext == ".webp":
                seq[0].save(out, save_all=True, append_images=seq[1:], duration=durs,
                            loop=0, quality=a.quality, method=6)
            elif ext in (".png", ".apng"):
                seq[0].save(out, save_all=True, append_images=seq[1:], duration=durs,
                            loop=0, format="PNG")
            else:
                sys.exit(f"unsupported output extension: {ext}")
            n = len(seq)

        fades = (len(times) - 1) * a.fade_ms / 1000 if (a.fade and ext != ".gif") else 0
        total = hold_total + fades
        print(f"{out}  {len(times)} steps / {n} frames  "
              f"{out.stat().st_size/1024/1024:.2f} MB  "
              f"({a.width}px, {total:.0f}s loop"
              f"{', crossfaded' if fades else ''})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
