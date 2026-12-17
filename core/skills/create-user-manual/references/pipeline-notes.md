# Pipeline notes — traps that cost real debugging time

Everything here was hit while building an actual manual. Each one fails *quietly*: the command
succeeds, the file is produced, and the output is subtly wrong. Read before editing
`encode_walkthrough.sh` or `render_overlays.py`.

## ffmpeg

### `-ss` / `-to` must be input options for speed-ups to work
```bash
ffmpeg -ss 15 -i src.mp4 -t 13.7 -vf "setpts=(PTS-STARTPTS)/3,fps=30" out.mp4   # WRONG
ffmpeg -ss 15 -to 28.7 -i src.mp4 -vf "setpts=(PTS-STARTPTS)/3,fps=30" out.mp4  # RIGHT
```
As an *output* option, `-t` caps the output duration rather than trimming the input, so a 3×
speed-up produces a clip that is still the original length. It looks like `setpts` was ignored.
Before `-i`, `-to` is an absolute timestamp in the source timeline (not relative to `-ss`).

### ffmpeg eats stdin inside `while read` loops
A loop reading a plan file line by line will process only some lines, because ffmpeg consumes the
rest of stdin. Always pass `-nostdin` in loops.

### CFR rounding drifts across concatenated clips
Each encoded clip lands on a whole frame boundary, so it is a frame or two longer than the float
duration requested. Across ~37 clips that accumulated **+0.39 s** — enough to slide captions off
their content by the end. Fix: build the overlay concat list from the **actual** durations
(`ffprobe` each encoded clip) rather than the durations you asked for.

### Not every build has `drawtext`
The Homebrew ffmpeg here is compiled without libfreetype, so `drawtext` does not exist. All text is
rendered with Pillow into transparent PNGs and composited with `overlay`. Check with
`ffmpeg -filters | grep drawtext` before assuming otherwise.

### 4:2:0 destroys saturated red
`yuv420p` stores colour at quarter resolution. Red-on-light is the worst case — thin red strokes
get blocky pink halos. Options, in order of preference:
1. Drop thin red strokes entirely; a badge plus arrow reads better anyway.
2. Antialias everything (see below) — soft edges give the subsampler far less to mangle.
3. `-pix_fmt yuv444p -profile:v high444` for full-resolution colour. Modern macOS/AVFoundation and
   Chrome decode it; verify with `qlmanage -t -s 600 -o /tmp file.mp4`, which uses the system
   decoder. If a thumbnail appears, QuickTime will play it.
4. Or render the whole video at 2× and keep 4:2:0 — chroma then lands at 1:1 for the intended
   viewing size, with universal compatibility. Bigger file.

### `shortest=1` truncates to whichever stream ends first
If the overlay track is shorter than the base video, the tail is silently cut. Usually harmless,
but check the last segment survived.

## Pillow

### Shapes are not antialiased. Text is.
`ellipse`, `line`, `polygon` and `rounded_rectangle` draw with hard pixel edges — there is no
antialiasing flag. A badge circle drawn at final size has a visible staircase. Text goes through
FreeType and *is* smooth, which is why numerals look fine inside an ugly circle.

Fix: draw every shape into a canvas `SS`× larger, then `layer.resize((W, H), Image.LANCZOS)` and
composite. `SS = 3` is plenty.

**Order matters.** Composite the downsampled shape layer *before* drawing text, or the shapes bury
the glyphs — an opaque badge circle will erase its own numeral. The sequence that works:

1. flat axis-aligned backgrounds (no AA needed) onto the base
2. every curved/diagonal shape onto the supersampled layer
3. composite the layer down
4. all text last

### Helvetica Neue has no arrow or kebab glyph
`→ ← ↑ ↓ ⋮ ✓ ✗ ⋯` render as tofu boxes. Arial Unicode has them. Split each string into runs of
"needs fallback" vs not and draw each run with the appropriate font, advancing x by the measured
width of each run. Measuring per-character instead loses kerning and visibly widens the text.

### Bold spans must be tokenised into whole words
Splitting `"*Send back*, or *Report*"` on the asterisks and re-joining with spaces produces
`Send back , or Report`. Build a per-character (text, bold) list, group into whitespace-delimited
words where a word may contain several runs, then join words with single spaces.

## Aim points move

In a still screenshot an arrow target is fixed. In a video segment it is not — wide tables scroll
horizontally partway through, drawers slide, modals settle into place a beat after opening. An
arrow aimed at a column that later scrolls away silently ends up pointing at a different cell, and
a highlight can outlive the panel it surrounds. Aim at something structurally fixed (a tab, a
frozen action column, a results counter), or split the segment at the moment the layout changes.

## Retiming

Rate per caption segment, not per hand-picked dead zone:

```
need = max(2.2, 0.6 + words / 4)          # seconds a caption needs to be readable
rate = clamp(segment_length / need, 1, 4) # never slow anything down
```

Deriving the rate from the caption keeps pacing and readability coupled — a long caption
automatically gets more screen time. Typical result: ~204 s of raw recording becomes ~128 s with
every caption still comfortably readable.

Give each caption segment its own clip and its own rate. Then caption *i* covers clip *i* exactly,
and no amount of speeding up can desynchronise them.

## Recap animation format

Measured on a real 37-step manual at 800 px wide:

| Format | Transitions | Size | Quality |
|---|---|---|---|
| animated WebP | 3-frame crossfade | **2.5 MB** | crisp, smooth — use this |
| animated WebP | hard cuts | 0.7 MB | crisp |
| APNG | hard cuts | 4.3 MB | crisp |
| APNG | 2-frame crossfade @560 px | 8.0 MB | soft *and* large |
| GIF | hard cuts | 1.1 MB | dithered, mushy text |

GIF's 256-colour ceiling is the problem: a single dimmed-modal backdrop eats most of the palette,
so flat greys turn to dither noise. APNG is lossless, so every crossfade frame is stored in full —
fades roughly quadruple it. WebP is 24-bit *and* lossy, which is exactly the combination a
screen-recording recap wants.

Pillow writes animated WebP and APNG directly (`save_all=True`, per-frame `duration` list); no
ffmpeg needed, and this ffmpeg build has no `libwebp` encoder anyway. GIF still goes through
ffmpeg for `palettegen`/`paletteuse`.

## GIF recap

Sampling one frame per step and holding each ~1 s is far smaller than a full-motion export,
because the held frames are identical and delta-compress to almost nothing. That is what makes a
whole walkthrough inlineable.

### Pace the recap by caption length
A flat hold is the wrong model: a still frame offers no motion to carry the eye, so it needs
*more* time per word than the video does, not less. Derive the hold from the caption
(`max(2.6, 0.8 + words/3.4)` reads comfortably) and pass it per step. Held frames are single
images with long durations, so this costs nothing in bytes.

### Animated-WebP durations are hard to read back
Pillow's WebP reader does not surface per-frame `duration` on `seek()`, and ffprobe cannot parse
animated WebP at all — both will happily report nothing while the file is fine. To verify pacing,
walk the RIFF chunks and read the 24-bit little-endian duration at offset 12 of each `ANMF`
payload.

Generate one shared palette across all frames (`palettegen` with `stats_mode=diff`) rather than
per-frame palettes, or the colours shimmer between steps.

The concat demuxer needs the final file repeated after the last `duration` line, which adds one
duplicate frame — harmless, the last step just holds slightly longer.
