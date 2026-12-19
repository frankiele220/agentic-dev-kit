#!/usr/bin/env python3
"""Verify a .drawio file against Frankie's diagram rules.

Checks, in the order the script runs them:
  1. LINE THRU NODE   - no routed edge segment passes through a node that is not its endpoint.
  2. TEXT ON ...      - no standalone caption overlaps a segment, a node, or another caption;
                        no edge segment overlaps a LANE'S OWN inline label either (a band's
                        "1 - CONTRACT STAGE ..." text is not a caption cell, so it is invisible
                        to every other check - an edge routed near a lane's top-left corner can
                        still draw its line straight across that label, and did, in production).
  3. TEXT TOO WIDE/TALL - no line of text overflows its box, no node text block exceeds its height.
  4. LOW CONTRAST     - WCAG 2.1 contrast of every text run against the fill it sits on.
  5. CAPTION ORPHANED / CAPTION AMBIGUOUS - every caption belongs to exactly one connector.
  6. PROSE MISMATCH   - note text of the form "... only from A, B, C" must match the real graph.
  7. ORPHAN NODE / DEAD END / UNREACHABLE / DUPLICATE EDGE - graph completeness.
  8. STYLE DRIFT      - Monaco, approved palette tokens, stroke widths, rounded corners.
  9. OFF PAGE         - nothing may extend outside pageWidth/pageHeight (+ margin warning).

Usage: python3 verify_drawio.py <file.drawio> [flags]
Exit code 0 = clean, 1 = problems found. Advisory WARNINGS never change the exit code.
"""
import sys, re, html, math, argparse
import xml.etree.ElementTree as ET

# ---------------------------------------------------------------- house tokens
# The approved palette. A colour outside this set is almost always a shape that
# was dragged in from the draw.io shape library instead of copied from the
# template. Edit this dict when the house palette genuinely changes.
TOKENS = {
    'fill': {'#D9E8FB', '#E6F5EA', '#FCEBD8', '#FDECEC', '#F2F2F2',
             '#FAFAFA', '#FFFDF5', '#FFFFFF', 'NONE'},
    'stroke': {'#3A7BC8', '#3C9E58', '#E8792B', '#D9534F', '#9E9E9E',
               '#E4E4E4', '#E0D6B8', '#333333', '#0F7F8C', '#BDBDBD', 'NONE'},
    # every font token clears 4.5:1 on the fills it is used on. #C05A17 #A9662B
    # #B4534F #8A8A8A and #9E9E9E-as-text were removed because they do not;
    # #9E9E9E remains a legal strokeColor (VOIDED's border).
    'font': {'#1A4F8A', '#4A6785', '#2E7D46', '#3C7A4B', '#C0392B', '#6E6E6E',
             '#7A6A3E', '#111111', '#333333', '#0F7F8C',
             '#B35314', '#8F5116', '#A33F3B'},
}
CALLOUT_FILL = '#FFFDF5'                     # the note / legend box token
TERMINAL_PALETTE = {'#E6F5EA', '#3C9E58',    # success terminal
                    '#F2F2F2', '#9E9E9E',    # inert / voided terminal
                    '#FDECEC', '#D9534F'}    # failure terminal

ap = argparse.ArgumentParser()
ap.add_argument('file')
ap.add_argument('--pad', type=float, default=3.0, help='clearance required around text (px)')
ap.add_argument('--char', type=float, default=0.62, help='advance width factor (Monaco ~0.62 em)')
ap.add_argument('--line', type=float, default=1.38, help='line-height factor')
ap.add_argument('--caption-near', type=float, default=60.0,
                help='a caption further than this from any segment is orphaned (px). 60, not 40: '
                     'a caption in the strip above a row of 80px boxes sits a fixed ~52px from a '
                     'connector running at mid-box height, which is the idiomatic placement')
ap.add_argument('--caption-ambig', type=float, default=1.5,
                help='a rival edge within this multiple of the nearest distance is ambiguous')
ap.add_argument('--exempt', default='title,note,terminalNote',
                help='comma list of cell ids that are annotations, not captions or graph nodes')
ap.add_argument('--terminals', default='',
                help='comma list of node ids allowed to have no outbound edge')
ap.add_argument('--start', default='',
                help='node id allowed to have no inbound edge (auto-detected when unique)')
ap.add_argument('--contrast-normal', type=float, default=4.5, help='WCAG ratio for normal text')
ap.add_argument('--contrast-large', type=float, default=3.0, help='WCAG ratio for large text')
ap.add_argument('--margin', type=float, default=120.0,
                help='warn when the content leaves more empty page margin than this (px)')
ap.add_argument('--lane-min-width', type=float, default=250.0,
                help='a rounded top-aligned container wider than this (px) is a lane/band, not an ordinary box')
ap.add_argument('--no-contrast', action='store_true', help='skip check 4')
ap.add_argument('--no-caption-assoc', action='store_true', help='skip check 5')
ap.add_argument('--no-prose', action='store_true', help='skip check 6')
ap.add_argument('--no-completeness', action='store_true', help='skip check 7')
ap.add_argument('--no-style', action='store_true', help='skip check 8')
ap.add_argument('--no-page', action='store_true', help='skip check 9')
a = ap.parse_args()

root = ET.parse(a.file).getroot()
cells = root.findall('.//mxCell')
model = root.find('.//mxGraphModel')
page_w = float(model.get('pageWidth') or 0) if model is not None else 0.0
page_h = float(model.get('pageHeight') or 0) if model is not None else 0.0

EXEMPT = {s.strip() for s in a.exempt.split(',') if s.strip()}
TERMS_CLI = {s.strip() for s in a.terminals.split(',') if s.strip()}

def style_of(c):
    return c.get('style') or ''

def styledict(st):
    return dict(p.split('=', 1) for p in st.split(';') if '=' in p)

box, captions, nodes, lanes = {}, {}, {}, set()
cell_by_id, sd = {}, {}
for c in cells:
    g = c.find('mxGeometry')
    if c.get('vertex') != '1' or g is None or not g.get('x'):
        continue
    cid = c.get('id')
    rect = tuple(float(g.get(k)) for k in ('x', 'y', 'width', 'height'))
    box[cid] = rect
    cell_by_id[cid] = c
    st = style_of(c)
    sd[cid] = styledict(st)
    # a lane/band is a big rounded container other shapes sit inside
    if 'verticalAlign=top' in st and 'rounded=1' in st and rect[2] > a.lane_min_width:
        lanes.add(cid)
    elif st.startswith('text;'):
        captions[cid] = rect
    else:
        nodes[cid] = rect

def fill_of(cid):
    f = (sd.get(cid, {}).get('fillColor') or '').strip()
    return f.upper() if f else ''

# annotations are notes / legends / the page title: not captions, not graph nodes
annotations = {cid for cid in box
               if cid in EXEMPT or fill_of(cid) == CALLOUT_FILL.upper()}
graph_nodes = {cid: r for cid, r in nodes.items() if cid not in annotations}
graph_captions = {cid: r for cid, r in captions.items() if cid not in annotations
                  and fill_of(cid) in ('', 'NONE')}

def anchor(nid, other, st, pref):
    d = styledict(st)
    x, y, w, h = box[nid]
    if pref + 'X' in d:
        return (x + float(d[pref + 'X']) * w, y + float(d[pref + 'Y']) * h)
    ox = box[other][0]
    return (x + w, y + h / 2) if ox > x else (x, y + h / 2)

segs, edges = [], []
for c in cells:
    if c.get('edge') != '1':
        continue
    st, s_id, t_id = style_of(c), c.get('source'), c.get('target')
    if s_id not in box or t_id not in box:
        print(f'  !! edge {c.get("id")} has a dangling endpoint')
        continue
    edges.append((c.get('id'), s_id, t_id, c))
    pts = [anchor(s_id, t_id, st, 'exit')]
    g = c.find('mxGeometry')
    arr = g.find('Array') if g is not None else None
    if arr is not None:
        pts += [(float(p.get('x')), float(p.get('y'))) for p in arr.findall('mxPoint')]
    pts.append(anchor(t_id, s_id, st, 'entry'))
    for p, q in zip(pts, pts[1:]):
        if abs(p[0] - q[0]) > 0.5 and abs(p[1] - q[1]) > 0.5:   # orthogonal L: across then down
            segs.append((c.get('id'), p, (q[0], p[1]), s_id, t_id))
            segs.append((c.get('id'), (q[0], p[1]), q, s_id, t_id))
        else:
            segs.append((c.get('id'), p, q, s_id, t_id))

def touches(rect, p, q, pad):
    x, y, w, h = rect
    x, y, w, h = x - pad, y - pad, w + 2 * pad, h + 2 * pad
    x0, x1 = sorted((p[0], q[0]))
    y0, y1 = sorted((p[1], q[1]))
    return not (x1 < x or x0 > x + w or y1 < y or y0 > y + h)

def overlap(r1, r2):
    x, y, w, h = r1; X, Y, W, H = r2
    return not (x + w < X or X + W < x or y + h < Y or Y + H < y)

problems, warnings, notes = [], [], []

# ---------------------------------------------------- 1. connector vs foreign node
for eid, p, q, s_id, t_id in segs:
    for nid, nr in nodes.items():
        if nid in (s_id, t_id):
            continue          # a line legitimately meets its own endpoints
        if touches(nr, p, q, -2):   # negative pad: only flag real penetration, not a graze
            problems.append(f'LINE THRU NODE · edge {eid} crosses node {nid} at {p}->{q}')

# ---------------------------------------------------- 2. caption vs segment / node / caption
for cid, rect in captions.items():
    for eid, p, q, s_id, t_id in segs:
        if touches(rect, p, q, a.pad):
            problems.append(f'TEXT ON LINE   · caption {cid} sits on edge {eid} segment {p}->{q}')
    for nid, nr in nodes.items():
        if overlap(rect, nr):
            problems.append(f'TEXT ON NODE   · caption {cid} overlaps node {nid}')
items = list(captions.items())
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        if overlap(items[i][1], items[j][1]):
            problems.append(f'TEXT ON TEXT   · {items[i][0]} overlaps {items[j][0]}')

# ---------------------------------------------------- 2b. lane's own inline label vs segment
# A lane's descriptive text ("4 - QC LOOP ...") is part of the lane cell's own
# `value`, rendered at (x+spacingLeft, y+spacingTop) - it is not a caption cell,
# so nothing above saw it as an obstacle. Estimate its box the same way check 3
# estimates any text block, then hold it to the same segment-clearance rule a
# caption gets. This is what would have caught the two lane-label collisions
# found by opening a "clean" diagram in real draw.io - the SVG renderer used to
# eyeball a diagram before shipping does not reliably surface this the way the
# real editor does, so the geometry check is the only reliable catch.
lane_label_rects = {}
for cid in lanes:
    c = cell_by_id[cid]
    val = c.get('value')
    if not val:
        continue
    d = sd.get(cid, {})
    fs = float(d.get('fontSize') or 12)
    sp_left = float(d.get('spacingLeft') or 0)
    sp_top = float(d.get('spacingTop') or 0)
    x, y, _w, _h = box[cid]
    lines = [re.sub(r'<[^>]+>', '', part) for part in re.split(r'<br\s*/?>', html.unescape(val))]
    label_w = max((len(t) * a.char * fs for t in lines), default=0.0)
    label_h = len(lines) * fs * a.line
    lane_label_rects[cid] = (x + sp_left, y + sp_top, label_w, label_h)

for cid, rect in lane_label_rects.items():
    for eid, p, q, s_id, t_id in segs:
        if touches(rect, p, q, a.pad):
            problems.append(f'TEXT ON LINE   · lane {cid} label sits on edge {eid} segment {p}->{q}')

# ---------------------------------------------------- 3. text fits its box
fits = []
for c in cells:
    if c.get('vertex') != '1' or not c.get('value'):
        continue
    cid = c.get('id')
    if cid in lanes or cid not in box:
        continue
    st = style_of(c)
    _, _, w, h = box[cid]
    m = re.search(r'fontSize=([\d.]+)', st)
    base = float(m.group(1)) if m else 12.0
    cur, lines = base, []
    for part in re.split(r'<br\s*/?>', html.unescape(c.get('value'))):
        fs = re.search(r'font-size:([\d.]+)px', part)
        if fs:
            cur = float(fs.group(1))
        lines.append((re.sub(r'<[^>]+>', '', part), cur))
    is_text = st.startswith('text;')
    inner = w - (8 if is_text else 20)
    for t, fs in lines:
        est = len(t) * a.char * fs
        if est > inner:
            problems.append(f'TEXT TOO WIDE  · {cid}: "{t[:44]}..." needs {est:.0f}px, has {inner:.0f}px')
    th = sum(fs * a.line for _, fs in lines)
    if not is_text and th > h - 8:
        problems.append(f'TEXT TOO TALL  · {cid}: text {th:.0f}px vs box {h:.0f}px')
    fits.append((cid, int(w), int(h), round(th), round(h - th)))

# ---------------------------------------------------- text-run extraction (shared by 4 and 8)
def text_runs(cid):
    """Every distinct (colour, size, bold) run of real text in a cell's value.

    A node body uses an inline <font style="...color:#..."> span whose colour differs
    from the title, so each span is its own text/fill pair to test."""
    c = cell_by_id.get(cid)
    val = c.get('value') if c is not None else None
    if not val:
        return []
    d = sd.get(cid, {})
    base_col = (d.get('fontColor') or '#000000').upper()
    base_size = float(d.get('fontSize') or 12)
    base_bold = d.get('fontStyle', '') in ('1', '3', '5', '7')
    col, size, bold, inline = base_col, base_size, base_bold, False
    stack, out, cur = [], {}, []

    def flush():
        t = ''.join(cur).strip()
        if t:
            key = (col, size, bold, inline)
            out.setdefault(key, '')
            out[key] = (out[key] + ' ' + t).strip()
        cur.clear()

    txt = html.unescape(val)
    for tok in re.split(r'(<[^>]+>)', txt):
        if not tok:
            continue
        if tok.startswith('<'):
            low = tok.lower()
            if low.startswith('<br'):
                flush()
            elif low.startswith('<b>') or low.startswith('<strong>'):
                flush(); stack.append(('b', col, size, bold, inline)); bold = True
            elif low.startswith('</b') or low.startswith('</strong'):
                flush()
                while stack:
                    k, col, size, bold, inline = stack.pop()
                    if k == 'b':
                        break
            elif low.startswith('<font') or low.startswith('<span'):
                flush(); stack.append(('f', col, size, bold, inline))
                mc = re.search(r'(?<!background-)color:\s*(#[0-9A-Fa-f]{3,6})', tok)
                ms = re.search(r'font-size:\s*([\d.]+)px', tok)
                mw = re.search(r'font-weight:\s*(bold|[6-9]00)', tok, re.I)
                if mc:
                    col, inline = mc.group(1).upper(), True
                if ms:
                    size = float(ms.group(1))
                if mw:
                    bold = True
            elif low.startswith('</font') or low.startswith('</span'):
                flush()
                while stack:
                    k, col, size, bold, inline = stack.pop()
                    if k == 'f':
                        break
        else:
            cur.append(tok)
    flush()
    return [(k[0], k[1], k[2], k[3], v) for k, v in out.items()]

def plain_text(cid):
    c = cell_by_id.get(cid)
    if c is None or not c.get('value'):
        return ''
    t = re.sub(r'<br\s*/?>', ' ', html.unescape(c.get('value')))
    t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'\s+', ' ', t).strip()

# ---------------------------------------------------- 4. text contrast (WCAG 2.1)
def srgb(v):
    c = v / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

def lum(hexcol):
    h = hexcol.lstrip('#')
    if len(h) == 3:
        h = ''.join(ch * 2 for ch in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * srgb(r) + 0.7152 * srgb(g) + 0.0722 * srgb(b)

def ratio(c1, c2):
    l1, l2 = lum(c1), lum(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

def bg_of(cid):
    """The fill the text actually sits on: the cell's own fill, else the smallest
    real-filled vertex whose rect contains it (lane bands qualify), else white."""
    own = fill_of(cid)
    if own and own != 'NONE':
        return own
    x, y, w, h = box[cid]
    best, best_area = '#FFFFFF', None
    for oid, (X, Y, W, H) in box.items():
        if oid == cid:
            continue
        f = fill_of(oid)
        if not f or f == 'NONE':
            continue
        if X <= x and Y <= y and X + W >= x + w and Y + H >= y + h:
            if best_area is None or W * H < best_area:
                best, best_area = f, W * H
    return best

if not a.no_contrast:
    for cid in box:
        runs = text_runs(cid)
        if not runs:
            continue
        bg = bg_of(cid)
        has_inline = any(r[3] for r in runs)
        for col, size, bold, inline, sample in runs:
            if not re.search(r'[0-9A-Za-z]', sample):
                continue                     # decoration (a lone star, bullet, middot)
            large = size >= 18 or (size >= 14 and bold)
            need = a.contrast_large if large else a.contrast_normal
            try:
                r = ratio(col, bg)
            except ValueError:
                continue
            if r + 1e-9 < need:
                role = 'body' if inline else ('title' if has_inline else 'text')
                problems.append(
                    f'LOW CONTRAST   · {cid} {role} {col} on {bg} = {r:.2f}:1, needs {need}:1'
                    f'  ("{sample[:32]}", {size:.0f}px{" bold" if bold else ""})')

# ---------------------------------------------------- 5. caption <-> edge association
def pt_seg_dist(p, s, t):
    dx, dy = t[0] - s[0], t[1] - s[1]
    L = dx * dx + dy * dy
    if L == 0:
        return math.hypot(p[0] - s[0], p[1] - s[1])
    u = max(0.0, min(1.0, ((p[0] - s[0]) * dx + (p[1] - s[1]) * dy) / L))
    return math.hypot(p[0] - (s[0] + u * dx), p[1] - (s[1] + u * dy))

def pt_rect_dist(p, rect):
    x, y, w, h = rect
    dx = max(x - p[0], 0.0, p[0] - (x + w))
    dy = max(y - p[1], 0.0, p[1] - (y + h))
    return math.hypot(dx, dy)

def seg_hits_rect(rect, s, t):
    """Liang-Barsky clip: does the segment enter the rect at all?"""
    x, y, w, h = rect
    x0, y0, x1, y1 = s[0], s[1], t[0], t[1]
    dx, dy = x1 - x0, y1 - y0
    u0, u1 = 0.0, 1.0
    for p_, q_ in ((-dx, x0 - x), (dx, x + w - x0), (-dy, y0 - y), (dy, y + h - y0)):
        if p_ == 0:
            if q_ < 0:
                return False
        else:
            r = q_ / p_
            if p_ < 0:
                u0 = max(u0, r)
            else:
                u1 = min(u1, r)
            if u0 > u1:
                return False
    return True

def seg_rect_dist(rect, s, t):
    if seg_hits_rect(rect, s, t):
        return 0.0
    x, y, w, h = rect
    d = min(pt_rect_dist(s, rect), pt_rect_dist(t, rect))
    for corner in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):
        d = min(d, pt_seg_dist(corner, s, t))
    return d

if not a.no_caption_assoc and segs:
    for cid, rect in sorted(graph_captions.items()):
        per_edge = {}
        for eid, p, q, _s, _t in segs:
            d = seg_rect_dist(rect, p, q)
            per_edge[eid] = min(per_edge.get(eid, 1e18), d)
        ranked = sorted(per_edge.items(), key=lambda kv: kv[1])
        near_id, near_d = ranked[0]
        if near_d > a.caption_near:
            problems.append(f'CAPTION ORPHANED  · caption {cid} is {near_d:.0f}px from its nearest '
                            f'segment (edge {near_id}), limit {a.caption_near:.0f}px')
        elif len(ranked) > 1 and ranked[1][1] <= near_d * a.caption_ambig:
            problems.append(f'CAPTION AMBIGUOUS · caption {cid} is {near_d:.0f}px from edge {near_id} '
                            f'but {ranked[1][1]:.0f}px from edge {ranked[1][0]} '
                            f'(within {a.caption_ambig}x) - the reader cannot tell which arrow it labels')

# ---------------------------------------------------- 6. prose vs graph
def node_title(cid):
    t = plain_text(cid)
    if not t:
        return ''
    first = re.split(r'<br\s*/?>', html.unescape(cell_by_id[cid].get('value') or ''))[0]
    first = re.sub(r'<[^>]+>', '', first)
    first = re.sub(r'\s+', ' ', html.unescape(first)).strip().strip('*  ')
    return first.upper()

titles = {cid: node_title(cid) for cid in graph_nodes}
inbound = {cid: set() for cid in graph_nodes}
outbound = {cid: set() for cid in graph_nodes}
for eid, s_id, t_id, _c in edges:
    if t_id in inbound and s_id in graph_nodes:
        inbound[t_id].add(s_id)
    if s_id in outbound and t_id in graph_nodes:
        outbound[s_id].add(t_id)

CLAIM_RE = re.compile(r'([A-Za-z][A-Za-z \-]{0,30}?)\s+only\s+from\s+([^.;]+)', re.I)

def resolve_claim(item):
    """Node ids whose title equals the claimed name, or starts with it (sub-states)."""
    it = item.upper().strip().strip('.,')
    if not it:
        return set()
    exact = {cid for cid, t in titles.items() if t == it}
    return exact or {cid for cid, t in titles.items() if t.startswith(it)}

if not a.no_prose:
    claims_found = 0
    for cid in box:
        text = plain_text(cid)
        if not text:
            continue
        for m in CLAIM_RE.finditer(text):
            verb, listing = m.group(1), m.group(2)
            raw = [s for s in re.split(r',|\band\b', listing, flags=re.I) if s.strip()]
            claimed, unresolved = set(), []
            for itm in raw:
                hit = resolve_claim(itm)
                if hit:
                    claimed |= hit
                elif re.search(r'[A-Za-z]', itm):
                    unresolved.append(itm.strip())
            if not claimed:
                continue                       # not a graph claim, do not guess
            claims_found += 1
            # the node the claim is about: a title named in the sentence, else a
            # verb stem matching a title, else the node whose inbound set it describes
            sentence = text[max(0, m.start() - 120): m.end() + 40].upper()
            target, why = None, ''
            for ncid, t in titles.items():
                if ncid not in claimed and t and t in sentence:
                    target, why = ncid, f'title "{t}" in the sentence'
                    break
            if target is None:
                stem = re.sub(r'[^A-Z]', '', verb.upper().split()[-1] if verb.split() else '')
                for ncid, t in titles.items():
                    tw = re.sub(r'[^A-Z]', '', t.split()[0] if t.split() else '')
                    if ncid not in claimed and len(stem) >= 4 and tw.startswith(stem[:len(stem)]):
                        target, why = ncid, f'verb "{verb.strip()}" matches title "{t}"'
                        break
            if target is None:
                scored = sorted(((len(claimed & inbound[n]), n) for n in graph_nodes
                                 if n not in claimed), reverse=True)
                if scored and scored[0][0] > 0:
                    target, why = scored[0][1], 'best inbound-set match'
            if target is None:
                warnings.append(f'PROSE UNRESOLVED · {cid} claims "only from '
                                f'{", ".join(sorted(t.strip() for t in raw))}" but no node could be '
                                f'identified as the subject - claim not verified')
                continue
            actual = inbound[target]
            if unresolved:
                problems.append(f'PROSE MISMATCH · {cid} names {unresolved} which is not a node '
                                f'in this diagram (subject {titles[target]}, {why})')
            if actual != claimed:
                cs = '{' + ', '.join(sorted(titles[n] for n in claimed)) + '}'
                as_ = '{' + ', '.join(sorted(titles[n] for n in actual)) + '}'
                problems.append(f'PROSE MISMATCH · {cid} claims {verb.strip()} only from {cs} '
                                f'but {titles[target]} has inbound from {as_}')
            else:
                notes.append(f'prose claim in {cid} ("{verb.strip()} only from ...") matches '
                             f'{titles[target]} inbound ({why})')
    if not claims_found:
        notes.append('no prose claims found')

# ---------------------------------------------------- 7. graph completeness
if not a.no_completeness:
    def terminal_ok(cid):
        if cid in TERMS_CLI:
            return True
        d = sd.get(cid, {})
        return (d.get('fillColor', '').upper() in TERMINAL_PALETTE
                or d.get('strokeColor', '').upper() in TERMINAL_PALETTE)

    terminals = sorted(n for n in graph_nodes if terminal_ok(n))
    no_in = sorted(n for n in graph_nodes if not inbound[n])
    starts = set()
    if a.start:
        starts = {s.strip() for s in a.start.split(',') if s.strip()}
    elif len(no_in) == 1:
        starts = set(no_in)
    for n in sorted(graph_nodes):
        deg = len(inbound[n]) + len(outbound[n])
        if deg == 0:
            problems.append(f'ORPHAN NODE    · {n} ({titles[n]}) has no edges at all')
            continue
        if not outbound[n] and n not in terminals:
            problems.append(f'DEAD END       · {n} ({titles[n]}) has no outbound edge and is not '
                            f'a terminal (pass --terminals {n} if it is)')
        if not inbound[n] and n not in starts:
            problems.append(f'UNREACHABLE    · {n} ({titles[n]}) has no inbound edge and is not '
                            f'the declared start (--start)')
    seen = {}
    for eid, s_id, t_id, _c in edges:
        seen.setdefault((s_id, t_id), []).append(eid)
    for (s_id, t_id), ids in sorted(seen.items()):
        if len(ids) > 1:
            problems.append(f'DUPLICATE EDGE · {" + ".join(ids)} all run {s_id} -> {t_id}; '
                            f'model it as one edge or distinguish them')
    notes.append('terminals (dead end allowed): ' + (', '.join(terminals) or 'none'))
    notes.append('start node(s) (no inbound allowed): ' + (', '.join(sorted(starts)) or 'none'))

# ---------------------------------------------------- 8. style drift (grouped)
drift = {}
def drift_add(kind, detail):
    drift.setdefault(kind, []).append(detail)

if not a.no_style:
    for cid in box:
        d = sd.get(cid, {})
        if cell_by_id[cid].get('value'):
            if d.get('fontFamily') != 'Monaco':
                drift_add('fontFamily is not Monaco', f'{cid} (={d.get("fontFamily") or "unset"})')
        for key, kind in (('fillColor', 'fill'), ('strokeColor', 'stroke'), ('fontColor', 'font')):
            v = (d.get(key) or '').strip()
            if v and v.upper() not in TOKENS[kind]:
                drift_add(f'{key} outside the approved tokens', f'{cid} (={v})')
        for col, _s, _b, inline, _t in text_runs(cid):
            if inline and col not in TOKENS['font']:
                drift_add('inline text colour outside the approved tokens', f'{cid} (={col})')
        if cid in graph_nodes:
            if d.get('strokeWidth') != '2':
                drift_add('node strokeWidth is not 2', f'{cid} (={d.get("strokeWidth") or "unset"})')
            if d.get('rounded') != '1' or d.get('arcSize') != '14':
                drift_add('node is not rounded=1;arcSize=14',
                          f'{cid} (rounded={d.get("rounded") or "unset"},'
                          f'arcSize={d.get("arcSize") or "unset"})')
    for eid, _s, _t, c in edges:
        d = styledict(style_of(c))
        if d.get('strokeWidth') != '1.5':
            drift_add('edge strokeWidth is not 1.5', f'{eid} (={d.get("strokeWidth") or "unset"})')
        v = (d.get('strokeColor') or '').strip()
        if v and v.upper() not in TOKENS['stroke']:
            drift_add('strokeColor outside the approved tokens', f'{eid} (={v})')
    if drift:
        n = sum(len(v) for v in drift.values())
        problems.append(f'STYLE DRIFT    · {n} deviations from the house tokens '
                        f'(see the STYLE DRIFT section below)')

# ---------------------------------------------------- 9. clipped on export
if not a.no_page and box:
    xs0 = min(r[0] for r in box.values());  ys0 = min(r[1] for r in box.values())
    xs1 = max(r[0] + r[2] for r in box.values());  ys1 = max(r[1] + r[3] for r in box.values())
    if page_w and page_h:
        for cid, (x, y, w, h) in sorted(box.items()):
            if x < 0 or y < 0 or x + w > page_w or y + h > page_h:
                problems.append(f'OFF PAGE       · {cid} at ({x:.0f},{y:.0f},{w:.0f}x{h:.0f}) '
                                f'leaves the {page_w:.0f}x{page_h:.0f} page; content bbox is '
                                f'({xs0:.0f},{ys0:.0f})-({xs1:.0f},{ys1:.0f})')
        slack = {'left': xs0, 'top': ys0, 'right': page_w - xs1, 'bottom': page_h - ys1}
        fat = {k: v for k, v in slack.items() if v > a.margin}
        if fat:
            problems_free = ', '.join(f'{k} {v:.0f}px' for k, v in sorted(fat.items()))
            warnings.append(f'PAGE TOO BIG   · empty margin {problems_free} (limit '
                            f'{a.margin:.0f}px) - shrink pageWidth/pageHeight to the content bbox '
                            f'({xs1 - xs0:.0f}x{ys1 - ys0:.0f})')
    else:
        warnings.append('PAGE UNKNOWN   · mxGraphModel has no pageWidth/pageHeight to check against')

# ---------------------------------------------------- report
print(f'{len(captions)} captions · {len(graph_nodes)} graph nodes · {len(edges)} edges · '
      f'{len(segs)} routed segments · page {page_w:.0f}x{page_h:.0f} · pad {a.pad}px')
print(f'box slack: min {min((r[4] for r in fits), default=0)}px, max {max((r[4] for r in fits), default=0)}px'
      '   (>25px on a node means the box is too empty)')
print('annotations exempt from caption + graph checks: '
      + (', '.join(sorted(annotations)) or 'none'))
for n in notes:
    print('  · ' + n)
if drift:
    print('\nSTYLE DRIFT:   (a stray colour usually means a shape was dragged in from the '
          'draw.io library instead of copied from the template)')
    for kind, who in sorted(drift.items()):
        print(f'  {kind} ({len(who)}): ' + ', '.join(who))
if warnings:
    print('\nWARNINGS:   (advisory only, exit code unaffected)')
    for w in warnings:
        print('  ' + w)
if problems:
    print('\nPROBLEMS:')
    for p in problems:
        print('  ' + p)
    sys.exit(1)
print('\nCLEAN · no connector crosses a foreign box · no text on any line, box, or other text · '
      'ALL TEXT FITS · CONTRAST PASSES WCAG AA · EVERY CAPTION BINDS TO ONE EDGE · '
      'PROSE MATCHES THE GRAPH · GRAPH COMPLETE · HOUSE TOKENS ONLY · NOTHING OFF PAGE')
