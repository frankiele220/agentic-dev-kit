---
name: create-drawio-diagram
description: Generate a draw.io / diagrams.net (.drawio) diagram in Frankie's house style — either a FLOW DIAGRAM (state models, flow charts, swimlane band diagrams, architecture and sequence maps) or an ERD (entity-relationship diagram of real database tables, their keys, cardinality, status lifecycle and the traps a query author will walk into). Asks which of the two is wanted, then applies that type's drawing rules. Trigger whenever Frankie says "draw me a diagram", "draw this in draw.io", "make a .drawio", "diagram the status model", "flow chart for X", "swimlane diagram", "draw the ERD", "diagram these tables", "make an ERD for X", "map the schema", "show me how these tables relate", "diagram the data model", "entity relationship diagram", "draw the table structure", "redraw this diagram", "same style as the one I shared", or hands over a diagram screenshot — or two or three table names — and asks for a draw.io version of it. Also trigger on casual phrasing like "map this out", "chart these states", "chart the schema", "help me understand these tables visually", or "turn this into a diagram" when the wanted output is an editable draw.io file rather than Excalidraw or HTML. Use create-workflow-document instead when the output should be an interactive HTML page, and the Excalidraw conventions when he asks for a hand-drawn .excalidraw sketch.
---

# Create draw.io Diagram

Produces a single self-contained `.drawio` file that opens in draw.io / diagrams.net or the VS Code
extension.

This skill draws **two types**, and they share one house style. What they share is in this file.
What differs — palette semantics, layout, the extra checks — is in `references/`, and you must read
the whole reference for the chosen type before laying anything out.

Everything needed is inside this skill folder. Nothing outside it is required.

Every rule below exists because Frankie corrected it once already. Do not re-learn them on his time.

---

## Step 1 — settle the diagram type

| Signal in the request | Type |
|---|---|
| "the ERD", "these tables", "the schema", "the data model", "how these tables relate", table names | **ERD** |
| "state model", "status model", "flow chart", "swimlane", "the journey", "the process", "architecture" | **Flow** |
| A screenshot of boxes-and-arrows with no table names | **Flow** |
| A screenshot of tables with column lists | **ERD** |

If the request names one unambiguously, take it and **say which you took** in one line. If it does
not, ask before drawing — exactly two options, no third:

> **Flow Diagram** — states, steps, swimlanes, a process or a sequence.
> **ERD Diagram** — real database tables, their keys, cardinality and traps.

Then read the whole matching reference and follow it:

- **Flow Diagram** → `references/flow-diagram.md`
- **ERD Diagram** → `references/erd-diagram.md`

Never blend the two. The palettes mean different things in each (in a flow, fill = *state kind*; in
an ERD, border = *is it a real table*), so a diagram that borrows from both is unreadable.

## Step 2 — batch the questions, then draw

Ask everything in one go, before laying anything out. Do not draw first and offer changes after.

**Both types — "Flow animation on the connectors?"** draw.io can animate an edge's dash along its
path (`Style → Effects → Flow Animation`). Three answers:

- **No** — static. The default, and always the default for an ERD: a schema is not a sequence, and
  these get exported.
- **Yes, on every connector** — the whole graph pulses.
- **Yes, on one story only** — animate a single path (the happy path, or the exception loop) and
  leave the rest static, so the eye is led along the sequence that matters.

Apply it by adding `flowAnimation=1;` to the edge's style — nothing else changes, and it composes
with `dashed=1;dashPattern=…` (a dashed edge is where it reads best; on a solid line draw.io
animates a travelling dash over the stroke):

```
edgeStyle=orthogonalEdgeStyle;…;dashed=1;dashPattern=6 6;flowAnimation=1;
```

**Say this when handing over an animated diagram:** the animation lives in the viewer. It plays in
draw.io / diagrams.net and in an exported **SVG or HTML** embed, but a **PNG or PDF export is a
still frame** — so an animated-only cue must never be the sole carrier of meaning. Keep the colour
and dash semantics doing the real work, and let animation be emphasis on top. The verifier ignores
`flowAnimation`; it changes no geometry, so checks pass either way.

The chosen reference lists any further questions for that type. Nothing else needs asking — brand,
type scale, palette and layout discipline are all fixed.

---

## The rules both types obey

1. **No text may overlap a connector.** Never put a caption in the edge's `value`. draw.io centres
   edge labels *on the line*, and `labelBackgroundColor` merely masks the line behind the text,
   which still reads as overlap.
2. **No text may clip.** Every box must be wide and tall enough for its own content.
3. **Boxes must not be mostly empty.** Tight padding, generous type. If a box has more than ~25px of
   vertical slack around its text, it is too big.
4. **Monaco, not Courier New.** Monaco's larger x-height is what makes the labels legible.
5. **No connector may pass through a box it does not connect.** A line that tunnels through a
   neighbouring box is as wrong as text sitting on a line. Choose the **endpoint side** so the
   natural orthogonal route goes *around* the obstacle, and drop a waypoint in the corridor between
   boxes. In Frankie's words: "always try to select the endpoint so that the connector will not overlap
   the other step."

## Type scale (Monaco throughout: `fontFamily=Monaco`)

| Element | Size | Weight |
|---|---|---|
| Page title | 26 | bold |
| Node title line | 17 | bold |
| Node body lines | 13 | regular |
| Connector captions | 13 | regular |
| Band / lane labels | 13 | regular |
| Callout note title / body | 15 / 13 | bold / regular |
| Lowest-priority micro-label | 12 | regular |

Monaco advance width ≈ **0.62 em**. Estimate a line's pixel width as `len(text) * 0.62 * fontSize`
and a text block's height as `sum(fontSize * 1.38)` per line.

## Box sizing

- `width = longest_line_px + 20` (min 200), and keep node widths uniform per row.
- `height = text_block_height + ~20`. In practice: **flow — 3 lines → 80px, 4 lines → 96px**;
  **ERD — 3 lines → 84px, 4 lines → 100px** (the double border insets the text area, so ERD boxes
  run 4px taller).
- Aim for **min box slack ≥ 6px**. A 0–2px slack satisfies the verifier's arithmetic but risks real
  clipping. Widen the box.
- Add `spacing=2` to node styles so the lines sit tightly instead of drifting apart.
- Node value pattern — title bold, body in a smaller inline font:

```
value="&lt;b&gt;DRAFT&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size:13px;color:#4A6785&quot;&gt;From the order service.&lt;br&gt;Reviewer checks the totals.&lt;/font&gt;"
```

## Captions: standalone text vertices, placed in reserved space

Give every edge **no `value`**. Add each caption as its own vertex:

```
style="text;html=1;strokeColor=none;fillColor=none;align=center;verticalAlign=middle;fontFamily=Monaco;fontSize=13;fontColor=#333333;"
```

Always set `align=center` so the glyphs also centre inside their own box. Where the caption goes
differs by type — the reference says. Both types prefer, in order: the strip between two lanes /
bands, the gap between two adjacent boxes in a row, then the margin outside the lanes.

## Layout is a packing problem — work in this order

1. **Place the nodes.**
2. **Reserve the routing corridors** — decide the exact x of each vertical run and the exact y of
   each horizontal run, and give every edge an explicit `<Array as="points">` so draw.io cannot
   re-route through a caption or a box later. Fan multi-edge convergences into distinct entry
   fractions (e.g. four dashed lines into one terminal node at `entryX` 0.31 / 0.48 / 0.66 / 0.855).

   A corridor must be clear of **boxes as well as captions**. The reliable ones are: the **gap
   between two adjacent boxes** in a row (a vertical corridor), the **strip between two lanes or
   bands** (a horizontal corridor), and the **margin outside the lanes**. Default orthogonal routing
   loves to cut the diagonal — straight through whatever sits between the two endpoints — so a long
   edge that skips over a neighbour needs three waypoints, not one: out to the corridor, along it,
   then in to the target. Worked example, REJECTED back to SUBMITTED past a box at x 610–910:

   ```
   exit (0,0.5) → (1010,444) → (1010,300) → (878,300) → entry (0.5,1)
   ```
3. **Place captions in what is left over.**
4. **Verify with the scripts.** Iterate until clean.

## Contrast — non-negotiable, both types

**Every text/fill pair must clear 4.5:1 (3:1 at ≥18px, or ≥14px bold).** The old palette did not.
`#C05A17`, `#A9662B`, `#B4534F`, `#8A8A8A` and `#9E9E9E`-as-text are gone: at 13px they land at
2.57–4.28:1 on their own fills. `#9E9E9E` remains legal as a **strokeColor**. `#B35314` is the only
orange for a caption or a title, `#8F5116` the only orange for body text.

Shared style attributes:

- Nodes: `rounded=1;arcSize=14;strokeWidth=2;whiteSpace=wrap;html=1`
- Lanes / bands: `rounded=1;arcSize=4;align=left;verticalAlign=top;spacingLeft=14;spacingTop=4`
- Edges: `edgeStyle=orthogonalEdgeStyle;rounded=0;strokeWidth=1.5;endArrow=block;endFill=1`

The fill/stroke/edge **semantics** are per type — see the reference.

---

## Verify before hand-off (required)

There is **no draw.io CLI on this Mac**, so no PNG can be rendered to eyeball. Geometric
verification is the only check, and it is not optional. `$SKILL` below is this skill's folder
(normally `~/.claude/skills/create-drawio-diagram`).

```
python3 $SKILL/scripts/verify_drawio.py <file.drawio>        # both types
python3 $SKILL/scripts/verify_erd.py    <file.drawio>        # ERD only, as well as the above
```

`verify_drawio.py` reconstructs every edge from its `exitX/exitY`, `entryX/entryY` fractions and
waypoint array, then runs nine checks **in this order**. Every finding fails the run (exit 1) unless
marked advisory:

1. `LINE THRU NODE` — no segment crosses a node it does not connect to (its own source and target
   are exempt).
2. `TEXT ON LINE` / `TEXT ON NODE` / `TEXT ON TEXT` — no caption rect (`--pad` clearance) intersects
   any routed segment, any node, or another caption.
3. `TEXT TOO WIDE` / `TEXT TOO TALL` — no line of text overflows its own box width; no boxed node's
   text block exceeds its height. Prints the box-slack range.
4. `LOW CONTRAST` — WCAG 2.1 ratio of every text run against the fill it sits on: **4.5:1** normal,
   **3:1** large (`fontSize>=18`, or `>=14` with `<b>` / `fontStyle=1`). Each inline
   `<font style="…color:#…">` span is tested on its own, because a node body is a different colour
   from its title. A borderless `text;` cell inherits the fill of the smallest filled box that fully
   contains it (a lane band qualifies), else `#FFFFFF`. Runs of pure punctuation (a lone `★`) are
   skipped.
5. `CAPTION ORPHANED` / `CAPTION AMBIGUOUS` — a standalone caption must sit within `--caption-near`
   (60px) of one connector, and no segment of a *different* edge may be within `--caption-ambig`×
   (1.5) that distance. **60px, not 40 — do not tighten it back:** the house style puts a row's
   captions in the strip *above* the boxes, and a caption above a row of 80px boxes is a fixed ~52px
   from a connector running at mid-box height, so 40px condemns five perfectly idiomatic captions.
   60px still catches genuinely stranded text. Routing a row's edges at `exitY/entryY=0.25` (the
   flow template does) closes the gap to ~32px and makes the pairing unmistakable.
6. `PROSE MISMATCH` — a note of the form "… only from A, B, C" is checked against the real inbound
   source set of the node it describes (subject found by a title in the same sentence, else a verb
   stem matching a title, else the best inbound-set match). Sub-states satisfy a claim by prefix:
   `NEEDS CORRECTION` covers both `(AWAITING PROVIDER)` and `(RETURNED)`. A named state that is not
   a node in the file also fails. No parseable claim prints `no prose claims found` and passes — it
   does not guess. **Advisory:** `PROSE UNRESOLVED` when a claim parses but its subject cannot be
   pinned.
7. `ORPHAN NODE` / `DEAD END` / `UNREACHABLE` / `DUPLICATE EDGE` — graph completeness. Dead ends are
   auto-allowed for the success, inert and failure palettes (`#E6F5EA/#3C9E58`, `#F2F2F2/#9E9E9E`,
   `#FDECEC/#D9534F`) or anything in `--terminals`; a single node with no inbound edge is
   auto-treated as the start, otherwise name it with `--start`. Both lists are printed. An ERD has
   many legitimate dead ends — pass `--terminals <every,dead,end,box>`.
8. `STYLE DRIFT` — reported as **one grouped section**, not dozens of lines: non-Monaco
   `fontFamily`, any `fillColor` / `strokeColor` / `fontColor` outside the `TOKENS` dict at the top
   of the script, node `strokeWidth != 2`, edge `strokeWidth != 1.5`, node missing
   `rounded=1;arcSize=14`. A stray colour almost always means a shape was dragged in from the
   draw.io shape library instead of copied from the template.
9. `OFF PAGE` — no cell may extend outside `pageWidth`/`pageHeight`; the content bbox is printed
   next to the page size. **Advisory:** `PAGE TOO BIG` when the content leaves more than `--margin`
   of empty page on any side.

Annotations — the page title, note boxes, legends — are exempt from checks 5 and 7: any id in
`--exempt`, plus any box filled with the callout token `#FFFDF5`. The exempt list, the terminals and
the start node are all printed, so no exemption is silent.

| Flag | Default | Controls |
|---|---|---|
| `--pad` | 3.0 | clearance required around caption text (px) |
| `--char` | 0.62 | Monaco advance width factor |
| `--line` | 1.38 | line-height factor |
| `--caption-near` | 60 | max px from a caption to its connector before it is orphaned (60 because a strip caption sits ~52px from a mid-box connector) |
| `--caption-ambig` | 1.5 | rival-edge distance multiple that counts as ambiguous |
| `--exempt` | `title,note,terminalNote` | ids that are annotations, not captions or graph nodes |
| `--terminals` | *(empty)* | node ids allowed to have no outbound edge |
| `--start` | *(empty)* | node id allowed to have no inbound edge (auto when unique) |
| `--contrast-normal` | 4.5 | WCAG ratio for normal text |
| `--contrast-large` | 3.0 | WCAG ratio for large text |
| `--lane-min-width` | 250 | rounded top-aligned containers wider than this (px) count as lanes/bands; narrower ones are ordinary boxes, so lower it only if a real lane is narrower |
| `--margin` | 120 | empty-page margin that triggers the advisory warning |
| `--no-contrast` `--no-caption-assoc` `--no-prose` `--no-completeness` `--no-style` `--no-page` | off | skip checks 4–9 |

Advisory findings print under `WARNINGS:` and **never** change the exit code. Failures print under
`PROBLEMS:` and exit 1.

Line-on-line crossings are tolerated — they are unavoidable in a dense graph and read fine. Lines
through *boxes* and lines through *text* are not.

Ship only on the `CLEAN` line, which names every check that passed. **An ERD must additionally pass
`verify_erd.py`** — see `references/erd-diagram.md` for its three extra checks and why the geometric
verifier cannot see a band label. If the user offers, `brew install drawio` enables real PNG export
and is worth taking.

## Rendering to SVG (for an HTML companion)

No draw.io CLI means no screenshot and no PNG export. Render the `.drawio` straight to **inline SVG**
with the bundled renderer instead:

```
python3 $SKILL/scripts/drawio2svg.py <file.drawio> <out.svg>
```

It reads the same XML the verifiers read and emits a standalone SVG covering the style subset this
skill produces: rounded rects, the `double=1` inner rule, dashed borders, multi-line `<b>`/`<font>`
labels with per-line size and colour, band labels, and orthogonal edges with waypoints, dash
patterns and arrowheads. Paste the SVG straight into the page inside a scroll container:

```html
<div class="figure" style="overflow-x:auto"> ...svg... </div>
```

Inline SVG beats a screenshot here: it is crisp at any zoom, needs no separate asset, and because it
is generated from the diagram file the picture **cannot drift from the source**. Give the `<svg>` a
`min-width` so it scrolls rather than squashing on mobile, and put the legend and an "editable
source: `diagrams/<name>.drawio`" caption underneath.

## Editing a file the user has already opened

Once Frankie opens the file in draw.io and saves, **the file on disk is authoritative and his edits must
survive.** draw.io re-serialises it, so:

- Attribute **order changes** (`<mxGeometry height=… width=… x=… y=…>`), which breaks whole-string
  matching. Patch by attribute regex on the geometry line, not by matching the element text.
- Hand-dragged edges gain **fractional waypoints** (`x="934.73"`). Treat those as intentional
  reroutes: keep the line where he put it and move the *caption* clear of it.
- Never regenerate the whole file after he has edited it. Re-read, patch the minimum, re-verify with
  every script that type requires.

## Output location

Write to the project's `diagrams/` folder, never the repo root. See the repo's folder conventions.
Name it descriptively in kebab-case — `billing-claim-status-model.drawio`,
`call-tracking-data-model.drawio`.

## Templates

Copy the template for the chosen type and replace its content rather than starting from an empty
canvas. Both ship clean:

| Template | Type | Verifies clean under |
|---|---|---|
| `assets/state-model-template.drawio` | Flow — two-lane state model, corridor discipline applied | `verify_drawio.py` with default flags |
| `assets/erd-template.drawio` | ERD — three bands, double-border tables, dashed fact/trap/outcomes | `verify_drawio.py --terminals lookup,trap` **and** `verify_erd.py` |

The ERD template's `--terminals` flag is not optional: its lookup table and trap box are legitimate
dead ends and the run exits 1 without it.
