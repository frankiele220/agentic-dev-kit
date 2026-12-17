---
name: doodle-this-idea-blackboard
description: Doodle this idea on a BLACKBOARD — turn any concept into a hand-drawn chalk-on-blackboard explainer graphic (white chalk lettering and sketches on a dark slate board, like a business-doodle chalkboard illustration), delivered as an SVG plus a rendered 1920x1080 PNG. White chalk marker lines, stick figures, doodle icons (banks, government buildings, tables, coins, speech bubbles), hand-lettered white labels, color reserved for a bright green checkmark / red cross. Trigger whenever the user says "doodle this on a blackboard", "chalkboard", "blackboard doodle", "chalk style", "white on black doodle", "dark doodle", "sketch this on a blackboard", or shows a chalkboard/blackboard reference image and wants something similar. Same composition discipline as doodle-this-idea, but inverted to chalk-on-dark. Use doodle-this-idea (whiteboard) instead when the user wants black-on-white.
---

# Blackboard Chalk Doodle Infographics

Create one-page, hand-drawn chalk explainer graphics: the look of white chalk sketched on a dark slate blackboard — business-doodle chalkboard art. The deliverable is always **both** an editable `.svg` and a rendered `.png`.

This is the dark/chalk twin of the `doodle-this-idea` skill. The **composition rules are identical** — only the palette inverts (chalk-white on a dark board). Everything about layout, snippets, arrows, collision-checking, and the render/view/fix loop carries over unchanged.

## Locked visual style

Intentionally fixed so every board looks like the same hand with the same chalk. Do not deviate unless the user explicitly overrides.

- Canvas: `viewBox="0 0 1920 1080"` (16:9). **Dark board background**: `<rect fill="#16181a">` (near-black slate). Optionally add a second, very-faintly-lighter rounded rect inset ~24px (`fill="#1b1e21"`) to suggest a board frame.
- Chalk ink: `#eceae2` strokes (warm chalk white), `fill="none"`, `stroke-linecap="round"`, `stroke-linejoin="round"`. Never pure `#ffffff` — chalk is slightly off-white.
- Stroke widths: 5 default; 3–4 for detail lines (faces, paper lines); 6–9 for main arrows; 8–13 for emphasis (big checkmarks, thick flow arrows). Same as whiteboard.
- Lettering: font-family `Patrick Hand, Comic Sans MS, cursive`, fill `#eceae2`, `text-anchor="middle"`. Add `stroke="#eceae2" stroke-width="1–3"` on titles to fake bold.
- Color: **only** bright chalk green `#63d471` (checkmarks, success) and chalk red `#ff6b6b` (crosses, failure) — brightened so they read on the dark board. Everything else stays chalk-white. Secondary annotations use `#9a9a92` (dim chalk / "gray").
- Chalk feel: same hand feel as whiteboard — slight rotations on rectangles (`transform="rotate(±2..6 cx cy)"`), gentle quadratic curves for arrows, sketchy double outlines on badges. Optionally set `opacity="0.9"` on a few strokes to fake uneven chalk pressure (use sparingly; skip if it muddies the read).

Palette remap vs. `doodle-this-idea` (apply to every snippet in `references/doodle-library.md`):

| Whiteboard | Blackboard |
|---|---|
| background `#ffffff` | `#16181a` |
| ink / lettering `#1a1a1a` | `#eceae2` |
| green `#2f9e44` | `#63d471` |
| red `#d43a3a` | `#ff6b6b` |
| secondary `#444` | `#9a9a92` |
| filled dots (eyes) `#1a1a1a` | `#eceae2` |

Note: filled shapes that used `fill="#1a1a1a"` (eyes, dots) must become `fill="#eceae2"`, and any `stroke="none"` filled dot too. The background rect is the only large fill.

### Chalk texture (required)

Flat vector lines look like a marker, not chalk. Give strokes grainy, slightly-rough chalk edges with an SVG filter, and dust the board. Put this in `<defs>` and apply `filter="url(#chalk)"` to the ink `<g>` and `filter="url(#chalkText)"` to the lettering `<g>`; add a faint dust overlay rect over the board. cairosvg renders `feTurbulence` / `feDisplacementMap` / `feComponentTransfer` / `feColorMatrix`, so this works in the bundled renderer.

```xml
<defs>
  <!-- grainy, rough chalk edges for drawings -->
  <filter id="chalk" x="-6%" y="-6%" width="112%" height="112%">
    <feTurbulence type="fractalNoise" baseFrequency="0.75 0.85" numOctaves="3" seed="7" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feComponentTransfer in="d">
      <feFuncA type="discrete" tableValues="0 0.55 0.8 0.7 0.9 0.65 0.85 1 0.75"/>
    </feComponentTransfer>
  </filter>
  <!-- lighter roughening for lettering (keep legible) -->
  <filter id="chalkText" x="-6%" y="-6%" width="112%" height="112%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6"/>
  </filter>
  <!-- faint chalk dust for the board surface -->
  <filter id="boardDust">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="11" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 .93  0 0 0 0 .93  0 0 0 0 .9  0 0 0 0.5 0"/>
  </filter>
</defs>
<!-- after the board rect(s): -->
<rect x="22" y="22" width="1876" height="1036" filter="url(#boardDust)" opacity="0.06"/>
<!-- groups: -->
<g stroke="#eceae2" ... filter="url(#chalk)" opacity="0.92"> ...drawings... </g>
<g fill="#eceae2" ... filter="url(#chalkText)" opacity="0.95"> ...lettering... </g>
```

Tuning: raise the `chalk` displacement `scale` (3 → 5) for rougher, dustier lines; lower it toward 2 if detail icons smear. Keep `chalkText` scale ≤ ~1.8 so small labels stay readable. Don't over-dust the board (opacity ≤ 0.08) or it muddies contrast.

## Readability is non-negotiable: text must never overlap the drawing

The single most important quality bar: **every label must be fully readable and every drawing fully visible.** A board has FAILED if any text overlaps another element — even when the content and composition are correct. Overlapping text is the #1 reason a viewer can't read it and "get the picture," so treat zero-overlap as a hard requirement, not a nicety. (On the dark board this matters even more — chalk texture already softens edges, so a label sitting on a line becomes unreadable fast.)

No piece of text may ever sit on top of, or touch, any other element:
- **text over a drawing** — a label crossing an icon, stick figure, building, table, calculator, or badge
- **text over a line** — a label sitting on an arrow, connector, or box edge (a `$` bill / amount on the payment arrow is a common victim)
- **text over text** — two labels, or a label and its sub-note, colliding
- **text over a box border** — a label bleeding out of, or straddling, the box that contains it

Rules that guarantee it:
- Give every text element **≥30px of clear whitespace on all sides**. Put labels in empty space — never across a shape or a line.
- A label that annotates an arrow goes **beside** the arrow (above or below, with a gap), never on it. An icon that must sit on a line (e.g. a `$` bill on the payment arrow) sits in an **empty stretch** of that line, with no text near it.
- When two items must share a region, **spread them apart** along the available space and align them cleanly (same baseline / same lane).
- If there isn't room, **make room**: move the element, move the label, shrink the label, shorten or reroute the arrow, or push a whole row down. Do not accept an overlap.
- Where two *lines* must cross, add a small "hop" so it reads as crossing rather than joining — and keep all text away from the crossing.

Design for this from step 2 (layout planning), because fixing an overlap after the fact usually means relocating several neighbors. It is verified again against the rendered PNG in step 4.

## Workflow

Identical to `doodle-this-idea`. In brief:

### 1. Understand the idea before drawing
Decide the one-sentence takeaway and pick a composition that embodies it: comparison → split + VS badge; one source → fan-out; process with a payoff → left-to-right pipeline ending in an outcome; fast vs slow path → main lane + drop-down/roll-up lanes; exception → dashed curved connector. Ask 1–2 questions if audience/emphasis/metaphor is ambiguous.

### 2. Plan the layout on a grid
Reserve bands: Title y 40–130 (size 58–68, squiggly chalk underline below); Content y 150–960; Caption y 1000–1075 (size 37–42, the takeaway). Give every element a center + extents first, keep 30+px of whitespace. Estimate text width as `0.42 × font-size × character count` (Patrick Hand is narrow). Check every label against neighbors before writing the file.

### 3. Build the SVG from the snippet library
Read `references/doodle-library.md` for battle-tested snippets (stick figures, clipboard, table grid, capitol/bank buildings, papers, coins, speech bubble, check, cross, star, scorecard, arrows, VS split, title/underline). **Apply the palette remap above** to every snippet. Adapt coordinates; don't reinvent shapes. Structure the file as two `<g>` groups — one for chalk strokes, one for lettering — on top of the dark background rect. Arrowheads are two short strokes from the tip (~20px, ~30° apart), never filled polygons.

### 4. Render and actually look at it
Render with the bundled script (see Compatibility). Then **view the PNG** (Read the image). Every first render has a flaw — check for, in priority order: **any text overlapping a drawing, line, box border, or other text** (the non-negotiable rule above — read every single label; if a word touches a shape, arrow, or another word, it fails; fix this before anything else); connectors passing through buildings/figures (reroute, don't nudge); text overflowing a box; elements touching the edge; and — specific to blackboard — any element left as `#1a1a1a`/`#ffffff` (it will vanish or glare) or green/red left at the dim whiteboard values (they'll look muddy on dark). Fix, re-render, re-view. Two or three passes is normal; never deliver an unviewed render, and never one with a single overlap.

### 5. Deliver
Save both files to the outputs folder and present them (PNG first). One or two sentences on what the composition says.

## Compatibility

Same renderer as `doodle-this-idea` — `scripts/render.py` (needs `cairosvg` + `fontconfig`; Patrick Hand font bundled in `assets/`). On this Mac the working invocation is:

```
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib <venv>/bin/python <skill-path>/scripts/render.py drawing.svg drawing.png
```

(Create a venv with `python3 -m venv <dir> && <dir>/bin/pip install cairosvg`; `brew install cairo`; copy `assets/PatrickHand.ttf` to `~/Library/Fonts/` and `~/.fonts/`.) The dark board comes entirely from the SVG background rect — the renderer is unchanged.
