---
name: create-architecture-diagram
description: Draw an architecture / system diagram as a hand-written SVG that renders on GitHub (README-ready), then lint and visually check it. Use when asked for an "architecture diagram", "system diagram", "high-level diagram", "overview diagram", "how X works with Y", "diagram for the README", or to explain how components, hosts, frontends and third parties fit together. For state models, flow charts, swimlanes and ERDs use create-drawio-diagram instead.
---

# Create Architecture Diagram

Output: one `.svg` (the source of truth, committed next to the docs) that GitHub renders through `<img>`. The visual language and the eight non-negotiable rules are in [`references/style.md`](references/style.md); read it before drawing. [`assets/example-architecture.svg`](assets/example-architecture.svg) shows the style. It is a sample: copy the look, never its content or layout.

## Procedure

1. **List the subject's objects and group them by type** (our code, host platform, frontends, third parties, people/callers, pipeline, security, logs). Done when every object belongs to exactly one type; the types become the color key.
2. **Pick a layout that explains THIS subject** (layers, a left-to-right pipeline, a hub with spokes). A reference image the user supplies is a style sample, never a layout to copy. Name the single focal box and the main path before drawing.
3. **Write the SVG by hand.** White background; `font-family="Google Sans, Roboto, 'Helvetica Neue', Arial, sans-serif"`; no web fonts, no external images, no scripts, so GitHub's `<img>` renders it. Lay boxes on one grid with the numbers in `style.md`.
4. **Lint until CLEAN:** `python3 scripts/check_svg_layout.py <file.svg>`. Fix every reported line and rerun; ship only on the `CLEAN:` line.
5. **Look at it.** Run `scripts/render_crops.sh <file.svg>`, open every PNG it prints (left, right, top, bottom halves), and fix anything clipped, crowded, crossing or unbalanced; then rerun steps 4 and 5. Done when every crop has been viewed and nothing needs fixing.
6. **Hand off.** For a README embed `<img src="docs/assets/<name>.svg" alt="<one-sentence description>" width="100%">`; keep the SVG committed as the source.

## Files

| Path | Purpose |
|---|---|
| `references/style.md` | Visual language, eight rules, color table |
| `scripts/check_svg_layout.py` | Layout lint (padding, gaps, overlaps, crossings, text fit) |
| `scripts/render_crops.sh` | Cropped PNG renders for visual review |
| `assets/example-architecture.svg` | Style example (sample content) |
