---
name: create-user-manual
description: Build a polished, brand-styled HTML user-manual slide deck for an app or portal — numbered red badges burned onto every step screenshot, callouts down the side, keyboard/swipe navigation, all self-contained in one file. Optionally also produces a captioned, annotated walkthrough VIDEO from the same screen recording, and embeds a smooth animated recap of it on the deck's last slide. Use this skill whenever the user wants a user manual, a "how to use X" guide, training material, an onboarding deck for a tool, a "manual like a product help center", or hands over a screen recording of a portal and asks to document it, turn it into slides, or make a walkthrough. Trigger even on casual phrasing — "document this flow", "make a guide for the team", "turn this recording into a manual", "show people how to use this" — and especially whenever a screen-recording video (.mp4/.mov) is supplied alongside any request to explain or document an application. Prefer this over create-guideline-slide or create-screen-capture when the output should be a multi-step MANUAL covering a whole app area rather than a single step or card.
---

# Create User Manual

Turn a screen recording of an application into two deliverables:

1. **A slide deck** (`index.html`) — one self-contained file, one slide per step, every screenshot
   carrying numbered red badges that point at the exact control the callout text is describing.
2. **Optionally, a walkthrough video** — the same recording with burned-in captions, numbered
   badges and arrows, dead time compressed away — plus a looping, cross-fading animated recap that
   becomes the deck's final slide.

The deck is the reference people come back to; the video is what you send someone who has never
seen the app. They share the same screenshots, the same numbering and the same wording, so a
viewer moving between them is never re-learning the material.

## Before building anything, settle four things

The recording tells you what the app does but not who it is for or how it will be used, so ask.
Batch these into one question round rather than drip-feeding them.

1. **Brand** — `default` (neutral slate/blue kit, text wordmark) or your own: give a name, colors and optional logo and favicon files and pass them as `brand_def` in the spec (see `references/spec-format.md`). Sets the palette, logo and favicon.
2. **Walkthrough video** — *only ask this when the source is a screen recording*: "Do you also want
   the captioned walkthrough video, or just the slide deck?" Ask it explicitly rather than
   assuming; the video roughly doubles the work and is not always wanted. If yes, say that you'll
   also drop an animated recap of it onto the deck's last slide.
3. **Password** — generated HTML in this repo is often gated. Ask; if yes, apply `protect-html` at
   the very end, after all verification.
4. **Who the reader is** — the job title of the person following the manual. This is the single
   highest-leverage answer: it decides whether a step reads "click Send" or "confirm the order has
   physically left the building before you tick this". Name the role in the cover and use it
   consistently — a manual that says "you" without ever saying who "you" are ages badly.

Do not ask about slide count or structure. Derive that from the recording and propose it.

## Step 1 — Read the recording before you write a word

Everything downstream depends on knowing exactly what happens and when. Budget real effort here;
guessing timings produces captions that describe the wrong screen, which is the single most
common way this deliverable fails.

```bash
# duration, resolution, and whether there is any narration to work with
ffprobe -v error -show_entries format=duration -show_entries stream=width,height,codec_name \
        -of default=noprint_wrappers=1 recording.mp4
ffmpeg -i recording.mp4 -af volumedetect -f null - 2>&1 | grep mean_volume

# every visual transition — this becomes your segment boundary table
ffmpeg -i recording.mp4 -filter:v "select='gt(scene,0.02)',metadata=print:file=-" \
       -an -f null - 2>&1 | grep -oE "pts_time:[0-9.]+"
```

A screen recording is usually silent (`mean_volume` around −91 dB). That means captions carry all
the narration — plan for text that stands alone.

Then actually **look** at the frames. Extract at the scene changes plus a sample in between, and
read them. You are looking for: what screen is this, what did the user just click, what changed.
Where two readings disagree, extract another frame between them — a boundary that is off by a
second will put a caption over the wrong screen and you will not notice until you review the
finished video.

```bash
for t in 2 6 10 15 20; do ffmpeg -v error -ss $t -i recording.mp4 -frames:v 1 -q:v 3 f$t.jpg -y; done
```

Write the flow down as a table (tab → sub-tab → actions) before building. If the recording shows
the same control twice, or the user backtracks, decide now which occurrence you will document.

## Step 2 — Pull the step screenshots

Pick the moment each step is most legible — usually a form fully filled in rather than mid-typing,
and a menu while it is open. Full resolution, no scaling.

```bash
ffmpeg -v error -ss 58.6 -i recording.mp4 -frames:v 1 -q:v 2 shots/s05_send_kit.jpg -y
```

Name them by step so the deck spec stays readable.

## Step 3 — Build the deck

Write a `deck.json` (schema: `references/spec-format.md`) and run:

```bash
python3 scripts/build_deck.py deck.json
```

Badge coordinates are in the screenshot's own pixel space, so read them straight off the frame.
Two placement rules earn their keep:

- **Put the badge in empty space and let the arrow travel.** A badge sitting on top of the page
  title hides the thing the reader is trying to orient by. Wide empty margins to the right of a
  heading, or the white space below a short table, are ideal — a long arrow is perfectly readable.
- **Aim at the control, not near it.** Land the arrow tip on the button, not on the modal edge
  next to it.
- **In the video, beware moving targets.** A deck screenshot is frozen, but a video segment is not
  — wide tables scroll horizontally mid-segment, drawers slide, modals animate in. An arrow aimed
  at a column that scrolls away ends up pointing at the wrong cell. Aim at something that cannot
  move (a tab, a frozen action column, the results counter), or split the segment.

Every badge must have a matching numbered callout, in the same order. The builder emits both from
one list, so they cannot drift apart.

Slide arc that works: cover → overview of the app's main areas → lifecycle/state diagram →
section divider → steps → section divider → steps → quick-reference. Use `warn` on any step where
getting it wrong costs real money or time; used sparingly it carries weight.

## Step 4 — Only if they said yes: the walkthrough video

Write a `segments.json` (schema in `references/spec-format.md`) with one entry per caption. Each
segment names a span of the source recording, the caption, and the badges to draw.

```bash
python3 scripts/render_overlays.py segments.json --outdir build
bash    scripts/encode_walkthrough.sh recording.mp4 build out/walkthrough.mp4 444
```

`render_overlays.py` also decides the pacing. Any span that outlives its caption is sped up — the
rate comes from the caption's own word count, so idle time and slow typing compress hard while a
long caption still gets enough time to be read. Nothing is ever slowed down. Expect roughly a
third off the running time.

Design choices baked into the renderer, and why:

- **Numbered badge and arrow, no highlight rectangle.** A thin saturated-red stroke is almost pure
  chroma detail, which is exactly what video compression destroys; it also adds visual noise. The
  badge and arrow say the same thing more clearly.
- **Shapes are drawn at 3× and downsampled.** Pillow does not antialias ellipses, lines or
  polygons — draw a circle at final size and you get a visible staircase. Text is left at 1× since
  FreeType already antialiases it, and it is composited *after* the shape layer so nothing buries
  a numeral.
- **The caption band sits below the frame, not over it.** Overlaying costs you the bottom rows of
  the app, which is often where the table you are describing lives.

Pass `444` for `yuv444p` (full-resolution colour, so red edges stay crisp — modern macOS and
Chrome decode it, but check with `qlmanage -t` if it must play everywhere) or `420` for
`yuv420p`, which plays literally anywhere at the cost of some fringing on saturated red.

## Step 5 — The animated recap slide

This is what makes the deck and the video one artefact instead of two. Sample one frame per step
from the finished video and hold each for about a second:

```bash
python3 scripts/make_preview.py out/walkthrough.mp4 \
        --times "$(cat build/step_times.txt)" \
        --holds "$(cat build/step_holds.txt)" \
        --out out/walkthrough-recap.webp --width 800 --fade 3 --fade-ms 350
```

**Pace it by the caption, not by a fixed hold.** A still frame gives the reader none of the
motion cues a video does, so a flat one-second hold is unreadable no matter how good the image
is. `render_overlays.py` writes `step_holds.txt` — one duration per step, derived from that
caption's word count — and `--holds` consumes it directly. Holding a frame costs essentially
nothing in file size (it is one image with a long duration), so readability here is free; the
only thing that grows is the loop length, and since it loops that barely matters.

`render_overlays.py` writes `step_times.txt` already positioned on the final timeline, so the
frames land mid-caption. Held frames are identical and compress to almost nothing, which is what
makes a whole walkthrough small enough to base64 into a deck when a full-motion export never
would be.

**Use `.webp`.** It is 24-bit, so flat UI greys stay flat instead of dithering, and lossy
compression makes cross-dissolves affordable. Measured on a 37-step manual at 800 px:

| Format | Transitions | Size | Looks like |
|---|---|---|---|
| animated WebP | 3-frame crossfade | **2.5 MB** | crisp, smooth |
| animated WebP | hard cuts | 0.7 MB | crisp |
| APNG | hard cuts | 4.3 MB | crisp |
| APNG | 2-frame crossfade @560px | 8.0 MB | soft, and still large |
| GIF | hard cuts | 1.1 MB | visibly dithered, mushy text |

GIF caps at 256 colours, and a dimmed modal backdrop alone eats most of them — the result is
dither noise across every flat surface. Reach for it only if something in the chain genuinely
cannot render WebP. APNG is lossless so each crossfade frame is stored in full; without fades it
is fine, with them it is the worst of both worlds.

Then add `{"type": "preview"}` as the last slide in `deck.json`, fill in the `preview` block, and
rebuild. Put the animation next to `index.html`; the builder inlines it.

## Verify before you hand anything over

Claims about a deliverable you have not looked at are worthless. Check, and say what you checked.

**Deck** — screenshot every slide and actually read them:

```bash
for n in $(seq 1 23); do
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
    --hide-scrollbars --window-size=1512,900 --virtual-time-budget=5000 \
    --screenshot=v/s$n.png "file://$PWD/out/index.html#$n"
done
```

Look for: badges landing on the right control, no badge covering a heading, no clipped text, every
screenshot present. A quick scripted check that badge count equals callout count per slide catches
mismatches you would otherwise miss.

**Video** — grab frames *inside* several segments, including near the edges of late ones, and
confirm the caption matches what is on screen. Drift accumulates, so late segments are where it
shows. Also confirm a highlight never outlives the thing it points at.

## Finally

Re-index the new page into the repo's root `index.html` knowledge base. That file is AES-encrypted;
if the plaintext source is missing or stale, say so and hand over the card snippet rather than
silently skipping it or re-encrypting a stale copy.

## Reference files

- `references/spec-format.md` — full schema for `deck.json` and `segments.json`
- `references/pipeline-notes.md` — ffmpeg and Pillow traps that cost real debugging time. Read
  this before changing anything in `encode_walkthrough.sh` or `render_overlays.py`.
