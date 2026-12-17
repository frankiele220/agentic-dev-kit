# Doodle snippet library

Proven SVG snippets at 1080p proportions. All assume the standard ink group:

```xml
<g stroke="#1a1a1a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round">
```

and a separate lettering group:

```xml
<g fill="#1a1a1a" text-anchor="middle">
```

Translate coordinates as needed — proportions are what matter. `(cx, cy)` notes each snippet's anchor.

## Contents

1. Title + underline, caption
2. Stick figures (plain, with clipboard, receiving money, patient)
3. Data table grid
4. Buildings (capitol, bank)
5. Papers, clipboard, dollar bill, coin stack
6. Speech bubble, check, cross, star
7. Bar-chart scorecard
8. Arrows (curved, thick fan, vertical, dashed exception)
9. Split layout: jagged divider + VS badge
10. Text width & collision rules

---

## 1. Title, underline, caption

```xml
<!-- title, fake-bold via stroke -->
<text x="960" y="90" font-size="58" stroke="#1a1a1a" stroke-width="1.5">PAY FROM ENCOUNTERS — LEARN FROM CLAIMS</text>
<!-- squiggly underline (ink group) -->
<path d="M 450 116 Q 960 132 1470 118" stroke-width="6"/>
<!-- bottom caption -->
<text x="960" y="1032" font-size="40">One-sentence takeaway goes here.</text>
```

Section headers (size 46) get their own shorter underline: `M 190 636 Q 430 650 670 638`.

## 2. Stick figures — anchor: head center (hx, hy), radius 26–30

```xml
<!-- head + face -->
<circle cx="985" cy="600" r="26"/>
<circle cx="977" cy="595" r="2.6" fill="#1a1a1a" stroke="none"/>
<circle cx="994" cy="595" r="2.6" fill="#1a1a1a" stroke="none"/>
<path d="M 975 609 Q 985 617 995 609" stroke-width="3"/>
<!-- body: head bottom to hips, ~85 px -->
<path d="M 985 626 L 987 710"/>
<!-- arms: from ~1/4 down the body, curve to what they touch -->
<path d="M 986 648 Q 958 642 938 650"/>
<path d="M 986 652 Q 1010 668 1022 686"/>
<!-- legs: splay ~26 px each side, ~58 px down -->
<path d="M 987 710 L 963 768"/>
<path d="M 987 710 L 1013 768"/>
```

Variants:
- **Doctor**: small medical cross floating at chest height, offset ~15 px from the body line toward the viewer: `M 962 676 L 978 676 M 970 668 L 970 684` (stroke-width 4)
- **Holding clipboard**: point one arm at the clipboard (snippet 5); tilt the clipboard `rotate(4 cx cy)`
- **Receiving money**: arm curves to a dollar bill placed between two figures
- **Patient**: r=24 head, arms reaching toward the doctor

Two figures interacting: heads ~90 px apart works well.

## 3. Data table grid — anchor: top-left (x, y), ~210x215

```xml
<rect x="550" y="185" width="210" height="215" rx="6" stroke-width="6"/>
<path d="M 550 230 L 760 230" stroke-width="5"/>                  <!-- header row -->
<path d="M 620 185 L 620 400 M 690 185 L 690 400" stroke-width="4"/> <!-- columns -->
<path d="M 550 285 L 760 285 M 550 340 L 760 340" stroke-width="4"/> <!-- rows -->
<!-- cell content: short dashes, stroke-width 3, one per cell -->
<path d="M 562 260 L 606 260 M 632 260 L 676 260 M 702 260 L 746 260" stroke-width="3"/>
```

Label the table below its bottom edge (size 34, ~38 px below). Put a short word (e.g. "CPT") in a header cell to distinguish twin tables.

## 4. Buildings

**Capitol / government / CMS** — anchor: center column x. Dome, flag, colonnade, base, step:

```xml
<path d="M 1200 258 Q 1200 213 1240 213 Q 1280 213 1280 258"/>   <!-- dome -->
<path d="M 1240 213 L 1240 190"/>                                 <!-- flagpole -->
<path d="M 1240 190 L 1262 196 L 1240 204 Z" stroke-width="3.5"/> <!-- flag -->
<path d="M 1160 258 L 1320 258" stroke-width="5"/>                <!-- entablature -->
<path d="M 1175 263 L 1175 343 M 1207 263 L 1207 343 M 1239 263 L 1239 343
         M 1271 263 L 1271 343 M 1303 263 L 1303 343" stroke-width="6"/>
<rect x="1163" y="343" width="154" height="13"/>
<path d="M 1150 366 L 1330 366"/>
```

**Bank (triangular pediment, name inside)** — anchor: apex x:

```xml
<path d="M 550 612 L 655 562 L 760 612 Z"/>
<path d="M 550 618 L 760 618" stroke-width="5"/>
<path d="M 572 624 L 572 700 M 606 624 L 606 700 M 640 624 L 640 700
         M 674 624 L 674 700 M 708 624 L 708 700 M 742 624 L 742 700" stroke-width="6"/>
<rect x="556" y="700" width="200" height="13"/>
<path d="M 544 724 L 768 724"/>
<!-- lettering group: -->
<text x="655" y="606" font-size="32" stroke="#1a1a1a" stroke-width="1">BANK</text>
```

## 5. Papers & money

```xml
<!-- document with lines, slight tilt -->
<g transform="rotate(-2 195 750)">
  <rect x="130" y="665" width="130" height="170" rx="5"/>
  <path d="M 145 728 L 245 728 M 145 752 L 228 752 M 145 776 L 240 776 M 145 800 L 220 800" stroke-width="3.5"/>
</g>

<!-- clipboard (goes with a stick figure's hand) -->
<g transform="rotate(4 428 285)">
  <rect x="402" y="250" width="52" height="72" rx="5"/>
  <rect x="418" y="243" width="20" height="12" rx="3" stroke-width="4"/>
  <path d="M 412 274 L 444 274 M 412 290 L 444 290 M 412 306 L 436 306" stroke-width="3"/>
</g>

<!-- dollar bill; put the $ text in the lettering group with the SAME transform -->
<g transform="rotate(-6 899 617)"><rect x="866" y="598" width="66" height="38" rx="4"/></g>
<text x="899" y="626" font-size="26" transform="rotate(-6 899 617)">$</text>

<!-- coin stack: 4 ellipses, $ floating above -->
<ellipse cx="1392" cy="908" rx="58" ry="15"/>
<ellipse cx="1392" cy="886" rx="58" ry="15"/>
<ellipse cx="1392" cy="864" rx="58" ry="15"/>
<ellipse cx="1392" cy="842" rx="58" ry="15"/>
<text x="1392" y="820" font-size="32">$</text>
```

## 6. Speech bubble, check, cross, star

```xml
<!-- bubble: rounded rect + open tail -->
<rect x="655" y="662" width="210" height="178" rx="26"/>
<path d="M 685 840 L 672 870 L 726 839"/>

<!-- green check (only allowed green) -->
<path d="M 690 722 L 706 742 L 738 698" stroke="#2f9e44" stroke-width="9"/>
<!-- big emphasis check: stroke-width 12-13, ~100 px wide -->
<path d="M 1065 660 L 1096 694 L 1160 614" stroke="#2f9e44" stroke-width="12"/>

<!-- red cross (only allowed red) -->
<path d="M 770 703 L 800 740 M 800 703 L 770 740" stroke="#d43a3a" stroke-width="9"/>

<!-- hand-drawn star, ~28 px tall -->
<path d="M 1576 578 L 1581 590 L 1594 590 L 1584 598 L 1588 611 L 1576 603
         L 1564 611 L 1568 598 L 1558 590 L 1571 590 Z" stroke-width="3"/>
```

Bubble sizing: text inside at size 28–36, two short lines max; icons in the top half, words in the bottom half.

## 7. Bar-chart scorecard — anchor: board top-left

```xml
<rect x="1380" y="560" width="290" height="260" rx="10" stroke-width="6"/>
<path d="M 1412 775 L 1638 775" stroke-width="4"/>            <!-- axis -->
<rect x="1425" y="705" width="42" height="70" stroke-width="5"/>
<rect x="1490" y="665" width="42" height="110" stroke-width="5"/>
<rect x="1555" y="615" width="42" height="160" stroke-width="5"/>
<!-- star (snippet 6) above the tallest bar; names under bars, size 20 -->
<text x="1446" y="800" font-size="20">Dr A</text>
```

## 8. Arrows

Arrowheads are always two strokes from the tip, ~20 px, ~30° apart. Match head stroke-width to shaft.

```xml
<!-- horizontal connector, slight upward bow -->
<path d="M 772 292 Q 810 284 848 292" stroke-width="6"/>
<path d="M 848 292 L 828 280 M 848 292 L 830 304" stroke-width="6"/>

<!-- thick vertical "drop" arrow (fast lane / roll-up) -->
<path d="M 655 452 L 655 545" stroke-width="9"/>
<path d="M 655 545 L 643 523 M 655 545 L 667 523" stroke-width="9"/>

<!-- thick fan-out from a central object (mirror for the other side) -->
<path d="M 875 432 Q 715 505 522 556" stroke-width="9"/>
<path d="M 522 556 L 548 540 M 522 556 L 543 570" stroke-width="9"/>

<!-- dashed exception/caveat link: cubic curve, gray label above midpoint -->
<path d="M 872 812 C 1120 915 1390 900 1455 755" stroke-width="5" stroke-dasharray="15 13"/>
<path d="M 1455 755 L 1436 772 M 1455 755 L 1462 781" stroke-width="5"/>
<text x="1030" y="845" font-size="30" fill="#444">revenue-share only</text>
```

Small verb labels on connectors: size 22–26, fill `#444`, placed in the *gap* between shapes (shrink the font before letting the label touch a neighbor). Route dashed links **around** buildings and figures — through open floor space, never through a shape.

## 9. Split layout (comparisons)

```xml
<!-- jagged divider, interrupted by the badge -->
<path d="M 972 25 L 935 140 L 1000 255 L 938 360 L 982 432" stroke-width="10"/>
<path d="M 950 655 L 998 745 L 930 855 L 985 935 L 962 985" stroke-width="10"/>
<!-- VS badge: two offset circles = sketchy double line -->
<circle cx="960" cy="542" r="92" stroke-width="8"/>
<ellipse cx="962" cy="540" rx="97" ry="87" stroke-width="4" transform="rotate(-7 962 540)"/>
<text x="960" y="577" font-size="102" stroke="#1a1a1a" stroke-width="3">VS</text>
```

Side titles at x=480 and x=1440, y=96, size 68.

## 10. Text width & collision rules

- Patrick Hand width ≈ **0.42 × font-size per character** (so a 20-char label at size 34 spans ~285 px). Compute extents for every label and check against neighbors before rendering.
- Keep ≥30 px clearance between a label's box and any stroke that isn't its own.
- Labels under an icon: ~38–45 px below its lowest stroke, centered on the icon.
- If a connector must pass near a label, move the **label**, shrink it, or reroute the connector below/above the whole row — nudging by 5 px rarely survives the render.
- Em dash (—) and middle dot (·) render fine; arrows like → do NOT exist in the font — write "=" or words instead.
