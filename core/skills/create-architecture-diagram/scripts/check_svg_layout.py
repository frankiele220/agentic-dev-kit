#!/usr/bin/env python3
"""Geometry lint for hand-written SVG diagrams (rects, text, straight lines and paths).

Checks (each finding is a FAIL; exit 1 when any):
  PADDING   a rect inside another rect sits closer than --pad px to its parent's border
  OVERLAP   two rects partly overlap (neither contains the other)
  GAP       two sibling rects (same smallest parent) are closer than --gap px
  TEXT      a text line runs past its box's right edge, or sits closer than --text-pad-v to its top/bottom
  CROSS     a straight line / path segment passes through a box, chip/pill or text line it neither starts nor ends in
Ignored: the full-canvas background rect, rects smaller than --min-box (pills, chips, badges are
checked for overlap only), and anything with data-lint="skip".
Usage: check_svg_layout.py diagram.svg [--pad 16] [--gap 12] [--char 0.56]
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/2000/svg}"


def num(v, d=0.0):
    try:
        return float(re.sub(r"[a-z%]+$", "", str(v)))
    except (TypeError, ValueError):
        return d


def parse(path):
    root = ET.parse(path).getroot()
    W = num(root.get("width"))
    H = num(root.get("height"))
    rects, texts, segs = [], [], []

    def walk(el, dx=0.0, dy=0.0, fs=14.0):
        if el.get("data-lint") == "skip":
            return
        tr = el.get("transform") or ""
        m = re.search(r"translate\(\s*([-\d.]+)[ ,]+([-\d.]+)", tr)
        if m:
            dx, dy = dx + float(m.group(1)), dy + float(m.group(2))
        if "rotate" in tr:
            return  # rotated text/bands: not checked geometrically
        fs = num(el.get("font-size"), fs)
        tag = el.tag.replace(NS, "")
        if tag == "rect":
            x, y, w, h = num(el.get("x")) + dx, num(el.get("y")) + dy, num(el.get("width")), num(el.get("height"))
            if not (w >= W - 1 and h >= H - 1):
                rects.append((x, y, w, h))
        elif tag == "text":
            content = "".join(el.itertext()).strip()
            if content:
                anchor = el.get("text-anchor") or "start"
                texts.append((num(el.get("x")) + dx, num(el.get("y")) + dy, fs, content, anchor, bool(el.get("font-weight"))))
        elif tag == "line":
            segs.append(((num(el.get("x1")) + dx, num(el.get("y1")) + dy), (num(el.get("x2")) + dx, num(el.get("y2")) + dy)))
        elif tag in ("path", "polyline"):
            d = el.get("d") or el.get("points") or ""
            pts = [(float(a) + dx, float(b) + dy) for a, b in re.findall(r"(-?[\d.]+)[ ,]+(-?[\d.]+)", d)]
            if tag == "path" and re.search(r"[CcQqAaSsTt]", d):
                pts = pts[:1] + pts[-1:]  # curves: only check the chord
            segs.extend(zip(pts, pts[1:]))
        for ch in el:
            walk(ch, dx, dy, fs)

    walk(root)
    return rects, texts, segs


def contains(a, b, eps=0.5):
    return a[0] - eps <= b[0] and a[1] - eps <= b[1] and b[0] + b[2] <= a[0] + a[2] + eps and b[1] + b[3] <= a[1] + a[3] + eps


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def seg_hits_rect(p, q, r, shrink=2):
    x0, y0, x1, y1 = r[0] + shrink, r[1] + shrink, r[0] + r[2] - shrink, r[1] + r[3] - shrink
    for t in [i / 60 for i in range(61)]:
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if x0 < x < x1 and y0 < y < y1:
            return True
    return False


def inside(pt, r):
    return r[0] - 3 <= pt[0] <= r[0] + r[2] + 3 and r[1] - 3 <= pt[1] <= r[1] + r[3] + 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--pad", type=float, default=16)
    ap.add_argument("--gap", type=float, default=12)
    ap.add_argument("--char", type=float, default=0.56)
    ap.add_argument("--text-pad-v", type=float, default=14, help="min px between a text line and its box top/bottom")
    ap.add_argument("--min-box", type=float, default=40, help="rects shorter than this are pills/badges")
    a = ap.parse_args()
    rects, texts, segs = parse(a.svg)
    boxes = [r for r in rects if r[3] >= a.min_box and r[2] >= a.min_box]
    probs = []

    def parent(b):
        cands = [r for r in boxes if r is not b and contains(r, b) and not contains(b, r)]
        return min(cands, key=lambda r: r[2] * r[3]) if cands else None

    for b in boxes:
        p = parent(b)
        if p:
            pad = min(b[0] - p[0], b[1] - p[1], p[0] + p[2] - b[0] - b[2], p[1] + p[3] - b[1] - b[3])
            if pad < a.pad:
                probs.append(f"PADDING {pad:.0f}px: box {fmt(b)} inside {fmt(p)}")
    small = [r for r in rects if r not in boxes]
    # badges and pills may sit on a box border by design; check box-box and pill-pill overlap only
    for group in (boxes, small):
      for i, b in enumerate(group):
        for c in group[i + 1:]:
            if overlap(b, c) and not contains(b, c) and not contains(c, b):
                probs.append(f"OVERLAP: {fmt(b)} and {fmt(c)}")
    for i, b in enumerate(boxes):
        for c in boxes[i + 1:]:
            if parent(b) == parent(c) and not overlap(b, c):
                gx = max(c[0] - (b[0] + b[2]), b[0] - (c[0] + c[2]))
                gy = max(c[1] - (b[1] + b[3]), b[1] - (c[1] + c[3]))
                g = max(gx, gy)
                if 0 <= g < a.gap:
                    probs.append(f"GAP {g:.0f}px: {fmt(b)} and {fmt(c)}")
    for x, y, fs, s, anchor, bold in texts:
        w = len(s) * fs * (a.char + (0.04 if bold else 0))
        x0 = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
        holders = [r for r in rects if r[0] <= x0 + 1 <= r[0] + r[2] and r[1] <= y <= r[1] + r[3]]
        if holders:
            r = min(holders, key=lambda r: r[2] * r[3])
            if x0 + w > r[0] + r[2] - 6 or x0 < r[0] + 4:
                probs.append(f"TEXT may overflow ({w:.0f}px est.): '{s[:50]}' in {fmt(r)}")
            if r[3] >= a.min_box:  # vertical padding inside real boxes (not pills/badges)
                top, bottom = y - 0.8 * fs, y + 0.25 * fs
                if top - r[1] < a.text_pad_v or (r[1] + r[3]) - bottom < a.text_pad_v:
                    probs.append(f"TEXT too close to top/bottom edge (top {top - r[1]:.0f}px, bottom {(r[1] + r[3]) - bottom:.0f}px): '{s[:50]}' in {fmt(r)}")
    for p, q in segs:
        for r in boxes:
            if inside(p, r) or inside(q, r):
                continue
            if seg_hits_rect(p, q, r):
                probs.append(f"CROSS: segment {p}->{q} passes through {fmt(r)}")
        # Rule 4 also covers chips, pills and text: a line may not run through any of them.
        for r in small:
            if inside(p, r) or inside(q, r):
                continue
            if seg_hits_rect(p, q, r, shrink=0):
                probs.append(f"CROSS: segment {p}->{q} passes through chip/pill {fmt(r)}")
        for x, y, fs, s, anchor, bold in texts:
            # Narrower than the overflow estimate: --char deliberately over-estimates widths
            # (safe for "text fits"), which would flag lines that pass beside short text.
            w = len(s) * fs * (a.char * 0.9 + (0.03 if bold else 0))
            x0 = x if anchor == "start" else x - w / 2 if anchor == "middle" else x - w
            tb = (x0, y - 0.8 * fs, w, 1.05 * fs)
            if inside(p, tb) or inside(q, tb):
                continue
            if seg_hits_rect(p, q, tb, shrink=0):
                probs.append(f"CROSS: segment {p}->{q} runs through text '{s[:40]}'")
    if probs:
        print("PROBLEMS:")
        print("\n".join("  " + x for x in sorted(set(probs))))
        sys.exit(1)
    print(f"CLEAN: {len(boxes)} boxes, {len(texts)} text lines, {len(segs)} segments; padding >= {a.pad}px, gaps >= {a.gap}px, no overlap, no crossing, text fits")


def fmt(r):
    return f"[{r[0]:.0f},{r[1]:.0f} {r[2]:.0f}x{r[3]:.0f}]"


if __name__ == "__main__":
    main()
