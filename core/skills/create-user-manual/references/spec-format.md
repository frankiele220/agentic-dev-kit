# Spec formats

Two JSON files drive the pipeline. Both live wherever you like; paths inside them are resolved
relative to the spec file, except `out` and `assets_root` which are used as given.

- [deck.json](#deckjson) — the slide deck
- [segments.json](#segmentsjson) — the walkthrough video

---

## deck.json

```jsonc
{
  "out": "user-manuals/order-portal/index.html",
  "brand": "default",                   // built-in neutral kit
  "brand_def": { "label": "Acme", "banner": "#1B3A8C", "logo": "acme-logo.png", "favicon": "acme-favicon.png" }, // optional: override any BRANDS key
  "assets_root": "/path/to/assets",     // where your brand logo + favicon live (optional)
  "product": "Order Portal",// appears in every banner and footer
  "title": "Order Portal — User Manual",   // <title>, optional
  "version": "v1.0",
  "date": "05 Aug 2026",
  "shots_dir": "shots",                 // relative to this spec file
  "anchors": { "overview": 2, "reference": 22 },  // #name deep-links, optional
  "preview": {                          // only needed if a preview slide is used
    "file": "walkthrough-recap.webp",   // resolved next to "out"; .webp recommended
    "steps": 37, "loop_s": 48,
    "mp4": "order-walkthrough.mp4"
  },
  "slides": [ /* see below */ ]
}
```

### Slide types

**cover** — full-bleed gradient title slide.
```jsonc
{ "type": "cover",
  "kicker": "Order Portal",
  "title": "User Manual",
  "sub": "A step-by-step guide for the operator …",
  "org": "Acme Inc." }   // optional, defaults to the brand label
```

**section** — a divider between parts of the manual.
```jsonc
{ "type": "section", "kicker": "Part one", "title": "Ready to Send",
  "sub": "The queue of approved orders waiting to ship." }
```

**step** — a screenshot with numbered badges and matching callouts. This is the workhorse.
```jsonc
{ "type": "step",
  "heading": "Step 6: Ship the Order",
  "instruction": "Back on <strong>Ready to Send</strong>, click <strong>Send</strong> …",
  "warn": "<strong>Only tick the affirmation once the order has physically shipped.</strong> …",
  "shot": "s05_send_kit",               // filename in shots_dir, extension optional
  "callouts": [
    { "badge": [1210, 250], "target": [1108, 292],
      "text": "<strong>Test Details</strong> are read-only …" }
  ] }
```
- `badge` / `target` are **[x, y] in the screenshot's own pixel space** — read them straight off
  the frame. The builder reads the image's real dimensions, so any resolution works.
- Badges are numbered by position in the array, and the same number is emitted next to the callout
  text. They cannot drift apart.
- `instruction` and callout `text` accept inline HTML.

**html** — free-form slide for overviews, lifecycle diagrams, quick-reference grids.
```jsonc
{ "type": "html", "heading": "Quick Reference", "lead": "The eight things people ask most.",
  "body": "<div class=\"qr-grid\"><div class=\"qr-card\"><h4>Q</h4><p>A</p></div></div>" }
```
Useful classes already in the stylesheet: `flow` / `flow-card` / `flow-num` / `flow-arrow`
(numbered horizontal flow), `lc-flow` / `lc-card` / `lc-chip` / `lc-trigger` / `lc-exc`
(lifecycle with exception branches), `qr-grid` / `qr-card` (two-column Q&A), `rt-flow` / `rt-card`.

**preview** — the animated recap. Put it last; requires the `preview` block above.
```jsonc
{ "type": "preview" }   // heading / instruction optional overrides
```

---

## segments.json

One entry per caption. Segments must be in order and should tile the recording without gaps.

```jsonc
{
  "brand": "default",
  "assets_root": "/path/to/assets",
  "frame": [1512, 804],        // source recording dimensions
  "band": 116,                 // caption band height added BELOW the frame
  "title_seconds": 5,          // title card length, used to offset step_times.txt

  // pacing — defaults shown; "retime": false disables speed-ups entirely
  "retime": true,
  "words_per_sec": 4.0,
  "caption_lead": 0.6,
  "min_segment": 2.2,
  "max_rate": 4.0,

  "cards": {
    "title": { "kicker": "ORDER PORTAL", "title": "Walkthrough",
               "sub": "How the operator works the queue …",
               "meta": "v1.0 · 05 Aug 2026 · 37 annotated steps" },
    "end":   { "kicker": "THAT'S THE FLOW", "title": "One case, end to end",
               "sub": "No stage advances on its own …",
               "chain": ["Ready to Ship", "In Transit", "Delivered"],
               "meta": "Full manual · user-manuals/…/index.html" }
  },

  "segments": [
    { "t0": 9.35, "t1": 15.0,
      "section": "Ready to Send · Send back",
      "text": "Choose a *Reason* for the send-back. Both fields are required.",
      "badges": [ { "at": [1070, 429], "to": [976, 429] } ] }
  ]
}
```

- `t0` / `t1` are timestamps in the **source** recording. The renderer converts to the retimed
  timeline itself.
- `text` uses `*asterisks*` for bold. Keep captions to two lines — anything longer is truncated.
- `badges[].at` is the badge centre, `badges[].to` the arrow tip. Omit `to` for a badge with no
  arrow. Coordinates are in source-frame space; the band below the frame starts at `frame[1]`.
- Badge numbers come from the segment's position, so segment 5 draws a "5" and the caption bullet
  shows "5" too.

### Outputs

`render_overlays.py --outdir build` writes:

| File | Purpose |
|---|---|
| `overlays/ov_NN.png` | one transparent RGBA frame per segment |
| `card_title.png`, `card_end.png` | bookend cards |
| `retime_plan.txt` | `<i> <src_start> <src_end> <rate>` — consumed by `encode_walkthrough.sh` |
| `step_times.txt` | comma-separated midpoints on the **final** timeline — feed to `make_preview.py --times` |
| `step_holds.txt` | per-step readable hold in seconds — feed to `make_preview.py --holds` |
| `overlay_list.txt` | written by the encoder, from the real encoded clip durations |
