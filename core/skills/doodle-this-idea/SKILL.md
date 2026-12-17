---
name: doodle-this-idea
description: Doodle this idea — turn any concept into a hand-drawn whiteboard-doodle infographic (RSA Animate / explainer-sketch style), delivered as an SVG plus a rendered 1920x1080 PNG. Rough black marker lines, stick figures, doodle icons (banks, government buildings, tables, coins, speech bubbles), hand-lettered labels, color reserved for a green checkmark / red cross. Trigger whenever the user says "doodle this idea", "doodle this", "sketch this", "illustrate this idea/concept/flow", "whiteboard this", "draw this concept", "make this hand-drawn", "explainer graphic", or shows a hand-drawn reference image and wants something similar. Also use it whenever the user wants a business or system concept (billing flows, payment models, org processes, before/after comparisons, data flows) visualized as a memorable one-page sketch rather than a formal diagram.
---

# Whiteboard Doodle Infographics

Create one-page, hand-drawn-style explainer graphics: the look of a marker sketch on a whiteboard, like RSA Animate videos or napkin drawings in a pitch. The deliverable is always **both** an editable `.svg` and a rendered `.png`.

## Locked visual style

This style is intentionally fixed so every illustration looks like it came from the same hand. Do not deviate unless the user explicitly overrides.

- Canvas: `viewBox="0 0 1920 1080"` (16:9), plain white background (`<rect fill="#ffffff">`)
- Ink: `#1a1a1a` strokes, `fill="none"`, `stroke-linecap="round"`, `stroke-linejoin="round"`
- Stroke widths: 5 default; 3–4 for detail lines (faces, paper lines); 6–9 for main arrows; 8–13 for emphasis (big checkmarks, thick flow arrows)
- Lettering: font-family `Patrick Hand, Comic Sans MS, cursive`, fill `#1a1a1a`, `text-anchor="middle"`. Add `stroke-width="1–3"` with the same color on titles to fake bold (the font has one weight)
- Color: **only** green `#2f9e44` (checkmarks, success) and red `#d43a3a` (crosses, failure). Everything else stays black. Secondary annotations may use `#444`
- Hand feel: slight rotations on rectangles (`transform="rotate(±2..6 cx cy)"`), gentle quadratic curves instead of straight arrows (`M x1 y1 Q mx my-8 x2 y2`), sketchy double outline on badges

## Readability is non-negotiable: text must never overlap the drawing

The single most important quality bar: **every label must be fully readable and every drawing fully visible.** A doodle has FAILED if any text overlaps another element — even when the content and composition are correct. Overlapping text is the #1 reason a viewer can't read it and "get the picture," so treat zero-overlap as a hard requirement, not a nicety.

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

### 1. Understand the idea before drawing

The drawing succeeds when the *composition* carries the argument, not the labels. Before writing SVG, decide what the one-sentence takeaway is and pick a composition that embodies it:

- **Comparison / contrast** → split layout with jagged divider + circled "VS" badge
- **One source, multiple consequences** → central object with fan-out arrows (this beats a VS split whenever both sides share an origin — it shows the relationship instead of hiding it)
- **Process with a payoff** → left-to-right pipeline of doodles connected by arrows, ending in an outcome icon
- **Fast path vs slow path** → main pipeline across the top, a short "drop-down" lane for the fast path, a feedback/roll-up lane for the slow one
- **Exception or caveat** → dashed curved line between the two things it connects, with a small gray label

If the user's request is ambiguous about audience, emphasis, or which metaphor fits, ask 1–2 questions (or offer 2–4 composition options) before drawing — a wrong composition costs a full redraw.

### 2. Plan the layout on a grid

Sketch coordinates before writing any SVG. Reserve bands:

- Title: y 40–130 (size 58–68, squiggly underline below)
- Content: y 150–960
- Caption: y 1000–1075 (size 37–42, the one-sentence takeaway)

Give every element a center point and estimated extents *first*, and keep 30+ px of white space between neighbors. Estimate text width as `0.42 × font-size × character count` — Patrick Hand is narrow. Long labels are the #1 source of collisions; check every label against nearby shapes, arrows, and other labels before writing the file.

### 3. Build the SVG from the snippet library

Read `references/doodle-library.md` for battle-tested snippets: stick figures (plain, doctor, patient, receiving money), clipboard, data-table grid, government/capitol building, bank with pediment, speech bubble with tail, dollar bill, coin stack, big green check, red cross, bar-chart scorecard with star, arrows (curved, thick fan-out, dashed exception), jagged divider + VS badge, and title/underline patterns. Adapt coordinates; don't reinvent shapes — these proportions are known to read well at 1080p.

Structure the file as two groups: one `<g>` for all ink strokes, one `<g>` for all lettering. Comment sections (`<!-- LEFT: ... -->`) so later edits are easy.

Arrowheads are two short strokes from the tip, ~20 px long, ~30° apart — never filled polygons.

### 4. Render and actually look at it

Render with the bundled script (installs the font on first run):

```bash
python <skill-path>/scripts/render.py drawing.svg drawing.png
```

Then **view the PNG** (Read the image file). Every first render has at least one flaw. Check specifically, in priority order:

- **ANY text overlapping a drawing, line, box border, or other text** — the non-negotiable rule above. Read every single label in the render: if a word touches a shape, an arrow, or another word, it fails. This is the most common and most damaging flaw — fix it before anything else.
- Dashed/curved connector lines passing *through* buildings or figures — reroute above or below the obstacle, don't just nudge
- Text overflowing its bubble or box
- Elements touching the canvas edge

Fix, re-render, re-view. Two or three passes is normal; don't deliver an unviewed render, and don't deliver one with a single overlap.

### 5. Deliver

Save both files to the outputs folder and present them (PNG first). One or two sentences on what the composition says — the user can see the rest.

## Compatibility

Needs Python with `cairosvg` (`pip install cairosvg --break-system-packages`) and `fontconfig` (standard on Linux). The Patrick Hand font is bundled in `assets/` and installed automatically by the render script.
