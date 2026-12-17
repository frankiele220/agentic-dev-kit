---
name: create-gap-analysis
description: >-
  Generate a polished, brand-styled HTML gap-analysis page that compares TWO
  documents side by side — section by section, field by field — classifying
  every section as Identical, Differs, A-only, or B-only with a score strip and
  red-arrow style "DIFF / IDENTICAL" badges down the middle. Accepts two inputs
  that can each be a file (PDF / HTML / image / text / DOCX) OR a folder; when
  folders are given it pairs files across them and renders one tab per pair.
  Asks which brand to use (the neutral Default kit or your own) and applies that
  brand's color scheme + logo + favicon. Trigger whenever the user wants to
  "compare these two documents", "do a gap analysis", "side-by-side comparison",
  "diff these forms / specs / contracts", "compare v1 vs v2", "what changed
  between these", "make a side-by-side comparison page", or pastes /
  points at two files (or two folders of files) and asks to compare them. Also
  trigger on casual phrasings like "what's different between these two" or
  "lay these out side by side" when two documents are involved.
---

# Create Gap Analysis

Turn **two documents** (or two folders of documents) into a **self-contained,
brand-styled HTML gap-analysis page**.

The page is a single `.html` file (inline CSS + JS, no build step) that deploys
and reads well on mobile; host it anywhere static. It shows, per pair:

- a one-line **callout** stating the headline difference,
- a **score strip** (Identical / Differs / A-only / B-only counts),
- two sticky **column headers** (Source A left = amber, Source B right = blue),
- one **row per section**: source-A content on the left, a vertical
  **status badge** in the middle, source-B content on the right,
- field **chips** color-coded — green = covered/identical, amber = changed
  (`≠`), blue-bold = added (`+`), red = removed (`—`).

When more than one pair is compared, a **sticky tab bar** switches between pairs
(one tab per pair). With a single pair the tab bar auto-hides.

## When to use this skill

Trigger when the user wants two things compared and laid out side by side:

- "Compare these 2 documents / forms / specs / PDFs."
- "Do a gap analysis between A and B."
- "What changed from v1 to v2?" / "diff these two."
- "Side-by-side comparison page like a form-vs-form comparison."
- Two folders: "compare everything in folder X against folder Y."

Do **not** trigger for: a quick chat-only "what's different" with no HTML output
(just answer inline and offer to build the page), reviewing a single document,
or workflow/evidence/weekly pages (other skills).

## Inputs

The skill takes **exactly two inputs, `A` and `B`**. Each may be:

1. **A single file** — `.pdf`, `.html`, `.png`/`.jpg` (read visually), `.md`,
   `.txt`, `.docx`. → one comparison pair → one tab (tab bar hidden).
2. **A folder** — when **both** inputs are folders, list the files in each and
   **pair them up**:
   - first by matching / closest filename (ignore case, extension, version
     suffixes, separators),
   - else by sorted order,
   - if counts differ, pair what matches and **list the unpaired files in the
     footer** so nothing is silently dropped.
   → one tab per pair.

If one input is a file and the other a folder, ask the user how to pair them (or
treat the folder's single best-matching file as the counterpart).

## Steps

### 0 · Ask for the brand (always)

Ask: **"Which brand — the neutral Default kit, or your own (name, colors, logo)?"** Then look up its
row in the **Brand table** below and keep the `HERO1/HERO2/HEROTEXT/HEROSUB/
TABON_BG/TABON_FG`, `LOGO_URL`, `FAVICON_URL`, `BRAND_NAME`, `PROD_LINE` values.

Also confirm the **comparison framing** so the labels read correctly:
- **Redesign / versions** (same source, before→after): A-only = "Removed",
  B-only = "New".
- **Two distinct sources** (e.g. two labs/vendors): A-only / B-only stay as the
  two source names.

If the user doesn't answer the brand, default to the **Default** kit and note the
assumption. (In a background/non-interactive run, proceed with the Default kit.)

### 1 · Read & decompose each document

For every pair, read **both documents fully** (every page of a PDF, the whole
HTML/DOCX). Then for each document build an **ordered list of sections** and, in
each section, its **fields / items / options / list members**. Keep the
document's own section order. Capture lab/company identity, headers, instructions,
checklists, form fields, option groups, long enumerations (code lists, SKU/part
codes, checklists), consent/legal blocks, and any appendices.

### 2 · Align sections across A and B

Match each A-section to its B-counterpart by name and purpose (not just exact
title — "Sample Draw Date" ↔ "Specimen Collection Date" is the same field
renamed). Produce an ordered set of **rows**, one per aligned section, plus rows
for sections that exist on only one side.

### 3 · Classify each row → `status`

- `match` — section present in both; fields and content effectively identical.
- `partial` — present in both but differs (renamed, restructured, added/removed
  fields, reworded). Mark the specific deltas with chip prefixes (Step 4).
- `gap` — A-only (no B counterpart). Right side = `{empty:true}`.
- `extra` — B-only (not in A). Left side = `{empty:true}`.

Be honest and specific — a "differs" row should show *what* differs, not just
flag it. When the two documents are genuinely the same form re-skinned, most
rows are `match`; lean on `match` only when truly identical.

### 4 · Encode rows as the `TABS` data structure

Each row object:

```js
{ status:"match|partial|gap|extra",
  topic:"Human-readable section name",
  n:{ sec:"SOURCE-A SECTION LABEL", fields:[ ...A items... ] },   // left
  d:{ sec:"SOURCE-B SECTION LABEL", fields:[ ...B items... ] } }  // right
```

- `fields` is **either** a flat array of strings, **or** an array of
  `[groupLabel, [items]]` tuples when the section is long (group codes, items,
  option sets). Use groups generously for readability.
- **Chip prefixes** (drive the color):
  - on the **right (`d`)** side: `"≠ …"` = changed vs A (amber), `"+ …"` =
    added in B (blue-bold), `"— …"` = removed/dropped (red-italic). Plain text
    on a `match`/`partial` row renders green (covered).
  - on the **left (`n`)** side: `"— …"` marks an item removed in B (red).
- For a `gap` row set `d:{sec:"(removed / no counterpart)", empty:true}`.
- For an `extra` row set `n:{sec:"(not present in A)", empty:true}`.

Then assemble the `TABS` array (one entry per pair):

```js
const TABS = [
  { id:"pair1", label:"Short tab label", match:true /* false → red tab */,
    data:[ ...row objects... ],
    callout:{ cls:"warn" /* ok | warn | bad | (default blue) */,
              html:"<b>HEADLINE.</b> One or two sentences on the key delta." } },
  // ...more pairs...
];
```

`match:false` paints the tab red — use it when a pair has no real counterpart.
Pick `callout.cls`: `ok` (mostly identical), `warn` (same but materially
changed), `bad` (no equivalent / major divergence).

### 5 · Fill the template

Read `assets/template.html` from this skill directory (copy the `<style>` and
the render engine **verbatim** — the format is the deliverable). Replace the
`{{...}}` placeholders:

| Placeholder | Value |
|---|---|
| `{{PAGE_TITLE}}` | `<Brand> — <A> vs <B>` |
| `{{FAVICON_URL}}` / `{{LOGO_URL}}` / `{{BRAND_NAME}}` / `{{PROD_LINE}}` | from Brand table |
| `{{HERO1}} {{HERO2}} {{HEROTEXT}} {{HEROSUB}} {{TABON_BG}} {{TABON_FG}}` | from Brand table |
| `{{H1}}` | headline, e.g. "Order form — original vs restructured version" |
| `{{SUB}}` | one sentence on what's being compared (use `<b>` for emphasis) |
| `{{LEGEND_MATCH/PARTIAL/GAP/EXTRA}}` | legend text, e.g. `Identical` / `Differs` / `Removed in v2` / `New in v2` |
| `{{LBL_*}}` | short badge labels: `Identical` / `Differs` / `Removed`(or A name) / `New`(or B name) |
| `{{SCL_*}}` | score-strip labels (slightly longer than LBL) |
| `{{COL_A}}` / `{{COL_B}}` | column headers, e.g. source/form names |
| `{{FOOTER}}` | sources, brand, date (use the real date), unpaired-file notes, and a "structural comparison; legal/compliance sign-off remains with the owner" caveat |
| `{{DATA_JS}}` | the entire `const TABS = […]` block from Step 4 |

### 6 · Save, verify, deliver

- **Output dir & name:** default to the same folder as the inputs or
  `docs/comparisons/`. Name `‹topic›-comparison.html` (kebab-case).
  Ask the user if unsure where it should live.
- **Verify before claiming done:** extract the `<script>` and run
  `node --check` on it; ideally also render it against a tiny mock DOM to
  confirm every row renders and the status counts look right (see the existing
  comparison pages for the pattern). Report the row/status counts.
- **Ask whether the page needs a password** before handing it over; if yes,
  apply the `protect-html` skill.
- Follow the repo HTML conventions: `~88%` width / `1400px` cap, mobile
  responsive (the template already does this), and a **square** brand favicon
  (never the wide wordmark).

## Brand table

Status colors (green/amber/red/blue) are **constant** — they encode
match/differ/A-only/B-only, not brand. Only the hero, tabs, logo and favicon are
brand-specific.

| Brand | HERO1 | HERO2 | HEROTEXT | HEROSUB | TABON_BG | TABON_FG |
|---|---|---|---|---|---|---|
| **Default** | `#0F172A` | `#1E293B` | `#ffffff` | `#CBD5E1` | `#0F172A` | `#ffffff` |
| **Your brand** | _(hex)_ | _(hex)_ | _(hex)_ | _(hex)_ | _(hex)_ | _(hex)_ |

| Brand | BRAND_NAME | PROD_LINE (edit the middle part) |
|---|---|---|
| Default | `Your Product` | `Your Product · <context>` |
| Your brand | _(brand name)_ | `<brand name> · <context>` |

### Logos & favicons

- **Default** — no image files. Use a square inline SVG data URI for
  `{{FAVICON_URL}}` (for example a rounded square in `#0F172A` with the first
  letter in white) and a small text-wordmark SVG data URI for `{{LOGO_URL}}`.
- **Your brand** — supply two small PNGs (a wordmark and a **square** favicon)
  and **base64-embed them as `data:` URIs** to keep the page self-contained
  wherever it is hosted:

  ```bash
  echo "data:image/png;base64,$(base64 -i path/to/favicon.png | tr -d '\n')"
  echo "data:image/png;base64,$(base64 -i path/to/wordmark.png | tr -d '\n')"
  ```

  Use the favicon PNG for `{{FAVICON_URL}}` and the wordmark PNG for
  `{{LOGO_URL}}`. The favicon must be the **square** mark, never the wide logo.

## Notes & gotchas

- The chip-prefix characters are literal `—` (em dash), `≠`, `+` at the **start**
  of a string — the render engine strips them and applies the color class.
- Keep code/item lists faithful: when a list is huge, group it and note the
  count (e.g. `"… ~165 items total"`) rather than dropping members silently.
- `match` on a tab object → green tab; `match:false` → red tab. The per-row
  `status` is separate from the per-tab `match` flag.
- The comparison is **structural** (sections, fields, list membership, grouping).
  Legal, compliance, or financial sign-off on the deltas stays with the document
  owner — say so in the footer.
