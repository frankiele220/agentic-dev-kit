# Architecture diagram style

A style sample, not a layout: choose the layout that best explains the subject, then apply this visual language.

## Visual language

- **Moderate detail.** Each box is a bold title plus 1 to 3 short body lines. Product names are small grey pill chips, not prose.
- **One big bordered container** for the main system. Inside it, a single highlighted focal box (light-blue fill, blue border) with supporting boxes around it.
- **One frame color per object type.** Every object of the same kind shares its own border and fill color; a color key (legend) names each one.
- **Annotations.** A short title sits right on the object. Anything longer gets a small blue numbered circle badge (1-9) on the object and its explanation in a numbered legend under the diagram (about 3 columns).
- **Arrows.** Main path: red, double-headed where it is a loop. Everything else: thin grey. Red pill tags on key boxes carry stage or role words.
- **Planned (not built yet):** same color as its type, dashed border.
- **Optional devices, only when they fit the subject:** a cross-cutting concern as a pale-yellow vertical band with rotated text; logging as a light-grey wide box with chips.
- White background, clean sans-serif, consistent spacing.

## Basic rules (never broken)

1. **Padding.** Every child box sits at least 20px inside its parent on all sides (no child flush with a container border). Text sits at least 20px from its box's left/right edges and at least 14-16px from top/bottom.
2. **Spacing.** Equal gaps between siblings, at least 12px, the same value within a row; equal widths for boxes in one row.
3. **Alignment.** Shared left edges, baselines and centers; rows and columns on one grid.
4. **No collisions.** No box overlaps another (badges and pills may sit on a border by design). No line passes through a box it does not connect. No label sits on a line.
5. **Text fits.** No clipped or crowded text. Widen the box; never shrink text below 12px and never abbreviate names.
6. **Arrows.** Start and end on box edges, short straight runs, few bends; main path red, rest grey.
7. **Hierarchy.** One focal box; titles bold, bodies short; the legend explains colors and numbers.
8. **Balance.** No large empty areas; content fills the canvas evenly.

## Suggested colors per object type

Dark text `#1F2937` on every fill below passes WCAG AA (4.5:1). Borders are mid-tone; use them for the frame and pills.

| Object type | Fill | Border |
|---|---|---|
| Code (ours) | `#DBEAFE` | `#2563EB` |
| Host platform | `#E5E7EB` | `#6B7280` |
| Frontend | `#DCFCE7` | `#16A34A` |
| Third party | `#FFEDD5` | `#EA580C` |
| People / callers | `#F3E8FF` | `#9333EA` |
| Pipeline | `#CFFAFE` | `#0891B2` |
| Security | `#FEE2E2` | `#DC2626` |
| Logs | `#F3F4F6` | `#9CA3AF` |
| Cross-cutting band (optional) | `#FEF9C3` | `#CA8A04` |

Main-path arrows and pill tags: red `#DC2626`. Secondary arrows: grey `#9CA3AF`, 1px.
