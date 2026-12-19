# ERD Diagram — the rules that are specific to this type

Read this whole file before laying anything out. The shared house style — the five corrected rules,
type scale, box sizing, the standalone-caption pattern, corridor packing, contrast, `verify_drawio.py`
and its flags, the SVG renderer, the editing discipline and the output location — is in `SKILL.md`
and still binds.

Shows how a set of **real database tables** actually relate: their keys, their cardinality, the
status lifecycle of a child table, the lookup path that resolves a role, and the traps a query
author will otherwise walk into.

## The five rules Frankie has corrected on ERDs specifically

1. **Profile before you draw.** Every claim in a box must come from a query, not from a column name.
   `direction` sounds like it means connect-vs-reconnect; it does not. `total_number` sounds like a
   count; it is seconds. `attempt_number_miss_call` sounds approximate; it is exact on every row. A
   box that repeats the schema's own optimism is worse than no box. See **Profiling pass**.
2. **Borders carry the meaning, not just colour.**
   **Double line = a real database table. Dashed = a fact, a trap, or an outcome — not a table.**
   State the rule in a note box on the canvas so nobody has to infer it.
3. **No statistics inside the boxes.** No counts, no percentages, no timings. They go stale the
   moment the reporting window rolls, and they crowd out the model. Row counts, null rates and
   answer rates belong in the written companion; the diagram gets the *structure*. Close the note
   with a pointer: "Counts and rates live in the reference page, deliberately not on this diagram."
4. **Centre every connector caption on the run it describes.** A caption floating off to one side
   reads as belonging to whatever box it happens to sit near. Horizontal run → centre the caption
   box on the run's midpoint **x**. Vertical run → centre on the midpoint **y**. Always set
   `align=center` so the glyphs also centre inside their own box. When a midpoint is blocked by a
   box, put the caption in the nearest clear corridor and say so — never leave it stranded at one
   end.
5. **A band label is text, and the geometric verifier cannot see it.** `verify_drawio.py` treats a
   lane band as a container fill, so a riser or caption crossing the band's own label passes every
   check and still looks broken. This is the most common ERD failure. See **The band-label trap**.

## The band-label trap

A band label renders at the band's top-left, occupying roughly
`x = band.x + spacingLeft` for `len(text) * 0.62 * fontSize` px, and
`y = band.y + spacingTop` for `fontSize * 1.38` px.

Every vertical connector entering that band from above crosses that strip. So:

- **Keep band labels short.** `2 · THE ATTEMPTS` (129px) not
  `2 · THE ATTEMPTS · one row per person rung` (339px). The long version guarantees a collision.
- **Then check the arithmetic:** the label's right edge must be left of the x of every riser
  crossing its y-range. Leave 15px+.
- The top band is usually free — no riser crosses its label strip — so it can keep a full label.
- Never solve it by right-aligning the label: risers live at many x positions and you will just hit
  a different one.

`scripts/verify_erd.py` checks this. Run it as well as `scripts/verify_drawio.py`, always.

## Extra questions for this type

Batch these with the shared flow-animation question, before laying anything out:

1. **"Flow animation on the connectors?"** — default **no** for an ERD. A schema is not a sequence,
   and these get exported.
2. **"Which of these are real tables, and which are views?"** — a view that joins six tables is not
   a table and must not get the double border. Say so in its box.

Do not ask about statistics — rule 3 settles it.

## Profiling pass (before laying anything out)

Row count per table, then per column the null rate and distinct count. Classify every column:

| Class | Meaning | Show it? |
|---|---|---|
| **key** | PK, or the FK another table points at | Yes — the skeleton |
| **live** | populated and load-bearing | Yes, the few that matter |
| **care** | usable with a caveat (sparse, needs a filter) | Only if the caveat matters |
| **trap** | name implies the wrong thing, or the units surprise | **Yes — as a dashed trap box** |
| **dead** | 100% null, a single constant, or a duplicate of another column | No — list it in the companion |

Then prove the relationships instead of assuming them:

- **Cardinality:** `count(*)` vs `count(distinct fk)` on both sides. "1:1 with the row" and "1:1
  with the parent entity" are wildly different claims.
- **Orphans:** `LEFT JOIN` and count the misses. A FK that fails on even 34 rows means every inner
  join silently drops them, and that belongs on the diagram.
- **Derived columns:** if a parent column looks like a tally of children, test the equality on every
  row. When it holds exactly, that is the most valuable thing on the diagram — it lets people skip
  the join entirely.
- **Redundant columns:** two columns that always agree are one fact. Say so, or readers
  double-count.

## Layout

Bands run top to bottom as the **grain gets finer** — the natural reading order for a schema:

```
1 · PARENT       the coarse entity, its 1:1 lookups, its derived-column facts
2 · CHILD        the fine entity, plus trap boxes for colliding column names
3 · OUTCOME      the child's status lifecycle, one box per status value
4 · LOOKUP       the chain that turns an id into a name and a role
```

- Parent at the **left of band 1**, child at the **left of band 2**, vertically aligned, so the 1:N
  riser is a short straight line with a centred `1 : N` caption beside it.
- Fact and trap boxes sit to the **right** of the table they describe, same row.
- Status boxes in one evenly spaced row; the gaps between them are the reserved vertical corridors
  for anything crossing the band.
- Fan parent→status edges into **staggered corridors** (y = 578, 586, 594, 602) so four long
  horizontals do not stack on one line.

Then follow the shared packing order in `SKILL.md`: nodes, corridors, captions, verify.

## Entity box content

Four lines, no more:

```
<b>table_name</b>                       ← 17px bold, the real snake_case name
<font 13px>THE ROLE · one row per X     ← what one row actually is
id · fk · the 2-3 columns that matter
the one thing people get wrong
```

Snake_case in the title plus a double border makes a table unmistakable. Never invent a friendly
name for a table — the reader has to type the real one.

## Palette — the border carries "is this a real table"

| Box | Fill | Stroke | Title (17 bold) | Body (13) | Border |
|---|---|---|---|---|---|
| A real table | `#D9E8FB` | `#3A7BC8` | `#1A4F8A` | `#4A6785` | `shape=ext;double=1;` solid |
| A fact about a table | `#FFFDF5` | `#E0D6B8` | `#7A6A3E` | `#7A6A3E` | `dashed=1;dashPattern=6 6` |
| A trap (collision, units) | `#FCEBD8` | `#E8792B` | `#B35314` | `#8F5116` | `dashed=1;dashPattern=6 6` |
| Success outcome | `#E6F5EA` | `#3C9E58` | `#2E7D46` | `#3C7A4B` | `dashed=1;dashPattern=6 6` |
| Failure outcome | `#FDECEC` | `#D9534F` | `#C0392B` | `#A33F3B` | `dashed=1;dashPattern=6 6` |
| Inert outcome | `#F2F2F2` | `#9E9E9E` | `#6E6E6E` | `#6E6E6E` | `dashed=1;dashPattern=6 6` |
| Band | `#FAFAFA` | `#E4E4E4` | label `#6E6E6E` | — | solid |
| Note / legend | `#FFFDF5` | `#E0D6B8` dashed | `#7A6A3E` | `#7A6A3E` | `arcSize=8` |

`shape=ext;double=1` is draw.io's Double Rectangle. It may render with square corners despite
`rounded=1` — expected, and a feature: tables read squarer, notes rounder. Keep
`rounded=1;arcSize=14;strokeWidth=2` on every node anyway or the STYLE DRIFT check fails.

Bands carry `rounded=1;arcSize=4;align=left;verticalAlign=top;spacingLeft=14;spacingTop=4`.

Every text/fill pair must clear the contrast bar in `SKILL.md`. `#9E9E9E` is legal as a
**strokeColor** only.

## Edges

All use `edgeStyle=orthogonalEdgeStyle;rounded=0;strokeWidth=1.5;endArrow=block;endFill=1` plus:

| Meaning | Stroke | Dash |
|---|---|---|
| Structural relationship (FK, 1:N, derives-from) | `#333333` | solid |
| Join into another system's table, or a lookup hop | `#0F7F8C` | `dashed=1;dashPattern=6 6` |
| Leads to a failure / exception outcome | `#E8792B` | solid |
| Leads to an inert outcome | `#BDBDBD` | `dashed=1;dashPattern=4 4` |

## Verify — two scripts, both required

```
python3 $SKILL/scripts/verify_drawio.py <file.drawio> --terminals <every,dead,end,box>
python3 $SKILL/scripts/verify_erd.py    <file.drawio>
```

An ERD has many legitimate dead ends (every fact, trap and outcome box), so `--terminals` is
normally needed. The nine `verify_drawio.py` checks and its flags are documented in `SKILL.md`.

`verify_erd.py` adds the three it cannot do:

1. **BAND LABEL HIT** — no connector segment and no caption may touch any band's own label text.
   Failure.
2. **BOX OVERLAP** — no two content boxes may overlap. Failure. (`verify_drawio.py` only checks
   lines against boxes, never boxes against each other, so a bad paste goes unnoticed.)
3. **CAPTION NOT CENTRED** — binds each caption to its nearest run and reports the offset from that
   run's midpoint. Warning, not a failure, since a blocked midpoint is sometimes unavoidable — but
   the offset is printed so every one can be justified or fixed.

Ship only when `verify_drawio.py` prints `CLEAN` and `verify_erd.py` prints
`CLEAN · band labels clear · no box overlaps`, with every caption centred or its reason stated.

## Pair the diagram with a written companion

Split them deliberately: **the diagram carries the model, the page carries the numbers.** Render the
`.drawio` to inline SVG with `scripts/drawio2svg.py` (see `SKILL.md`) and embed it in the page — the
picture then cannot drift from the source.

A typical pairing is `diagrams/call-tracking-data-model.drawio` plus a
`call-performance-data-model/index.html` page that renders the same tables.

## Worked example

`assets/erd-template.drawio` is a three-band ERD with all the rules already applied — double-border
parent and child, a dashed fact box, a dashed trap box, two dashed outcome boxes, a centred `1 : N`
caption on a vertical riser, a centred `1:1` caption on a horizontal run, and the border legend in
the note. Copy it and replace the content rather than starting from an empty canvas. It ships clean
under:

```
python3 $SKILL/scripts/verify_drawio.py assets/erd-template.drawio --terminals lookup,trap
python3 $SKILL/scripts/verify_erd.py    assets/erd-template.drawio
```

`--terminals lookup,trap` is not optional there: the lookup table and the trap box are legitimate
dead ends, and without the flag `verify_drawio.py` exits 1 on both. Expect to extend that list with
every fact, trap and outcome box you add.
