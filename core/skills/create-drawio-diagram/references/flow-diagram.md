# Flow Diagram — the rules that are specific to this type

Read this whole file before laying anything out. The shared house style — the five corrected rules,
type scale, box sizing, the standalone-caption pattern, corridor packing, contrast, the verifier and
its flags, the editing discipline and the output location — is in `SKILL.md` and still binds.

Covers: state models, flow charts, swimlane band diagrams, architecture maps and sequence maps.

## Extra questions for this type

None beyond the shared **"Flow animation on the connectors?"**. Unlike an ERD, a flow diagram is a
sequence, so "yes, on one story only" is often the right answer — offer it.

## Palette — fill carries the *kind of state*

| Role | Fill | Stroke | Title text (17px bold) | Body text (13px) |
|---|---|---|---|---|
| Normal / forward state | `#D9E8FB` | `#3A7BC8` | `#1A4F8A` | `#4A6785` |
| Success terminal | `#E6F5EA` | `#3C9E58` | `#2E7D46` | `#3C7A4B` |
| Hold / warning state | `#FCEBD8` | `#E8792B` | `#B35314` | `#8F5116` |
| Failure state | `#FDECEC` | `#D9534F` | `#C0392B` | `#A33F3B` |
| Inert / voided | `#F2F2F2` | `#9E9E9E` | `#6E6E6E` | `#6E6E6E` |
| Lane band | `#FAFAFA` | `#E4E4E4` | label `#6E6E6E` | — |
| Callout note | `#FFFDF5` | `#E0D6B8` dashed | `#7A6A3E` | `#7A6A3E` |
| Connector caption | none | none | — | `#333333` human · `#0F7F8C` system · `#B35314` exception |

Nodes: `rounded=1;arcSize=14;strokeWidth=2;whiteSpace=wrap;html=1`.
Lanes: `rounded=1;arcSize=4;align=left;verticalAlign=top;spacingLeft=14;spacingTop=4`.

Every text/fill pair must clear the contrast bar in `SKILL.md`. `#9E9E9E` is a legal
**strokeColor** only (VOIDED's border), never a font colour.

## Edges — colour by *who acts*, not by importance

All edges use `edgeStyle=orthogonalEdgeStyle;rounded=0;strokeWidth=1.5;endArrow=block;endFill=1`
plus:

| Meaning | Stroke | Dash |
|---|---|---|
| Human action / CTA | `#333333` | solid |
| External system or payer event | `#0F7F8C` | `dashed=1;dashPattern=6 6` |
| Exception / correction path | `#E8792B` | solid, or dashed when it is a system upsert not a click |
| Terminal / void | `#BDBDBD` | `dashed=1;dashPattern=4 4` |

State that mapping in a note box on the canvas so the reader does not have to infer it.

## Where the captions go

Standalone text vertices with no edge `value` (see `SKILL.md`), placed in bands of genuinely clear
space, in this order of preference:

1. The strip **above a row of boxes** — inside the lane, below the lane label. Best for the
   left-to-right captions of a horizontal flow.
2. The **gap between two lanes** — best for captions on the vertical edges that cross lanes.
3. The strip **below a row of boxes** — for return / loop edges routed underneath.

Routing a row's edges at `exitY/entryY=0.25` pulls the connector up towards its strip caption,
closing the gap to ~32px and making the caption-to-edge pairing unmistakable to the verifier. The
template does this.

## Verify

`verify_drawio.py` only — the nine checks and flags are in `SKILL.md`. Ship on `CLEAN`.

Dead ends are auto-allowed for the success, inert and failure palettes, so a well-coloured state
model usually needs no `--terminals` at all.

## Worked example

`assets/state-model-template.drawio` is a two-lane state model with the corridor discipline already
applied — a forward lane, an off-path lane, a fanned-in terminal node, standalone captions, a
callout note, and a `terminalNote` prose claim the verifier checks against the graph. It passes all
nine checks with default flags. Copy it and replace the content rather than starting from an empty
canvas.

A full instance of this style is a claim status model, saved as
`diagrams/billing-claim-status-model.drawio`.
