#!/usr/bin/env python3
"""Render a house-style .drawio (the style subset this repo uses) to standalone SVG."""
import re, io, sys, html, xml.etree.ElementTree as ET

CH, LINE = 0.62, 1.38
f_in, f_out = sys.argv[1], sys.argv[2]
root = ET.fromstring(io.open(f_in, encoding='utf-8').read())
gm = root.iter('mxGraphModel').__next__()
PW, PH = float(gm.get('pageWidth')), float(gm.get('pageHeight'))
DIAG = next((d.get('name') for d in root.iter('diagram') if d.get('name')), 'Diagram')

C, order = {}, []
for c in root.iter('mxCell'):
    g = c.find('mxGeometry')
    cid = c.get('id')
    C[cid] = dict(style=c.get('style') or '', value=c.get('value') or '',
        edge=c.get('edge'), source=c.get('source'), target=c.get('target'),
        x=float(g.get('x')) if g is not None and g.get('x') else None,
        y=float(g.get('y')) if g is not None and g.get('y') else None,
        w=float(g.get('width')) if g is not None and g.get('width') else None,
        h=float(g.get('height')) if g is not None and g.get('height') else None,
        pts=[(float(p.get('x')), float(p.get('y')))
             for a in (g.findall('Array') if g is not None else []) for p in a.findall('mxPoint')])
    order.append(cid)

def sv(st, n, d=None):
    m = re.search(n + r'=([^;]+)', st); return m.group(1) if m else d
def nf(st, n, d):
    v = sv(st, n); 
    try: return float(v)
    except (TypeError, ValueError): return d

def lines(val, st):
    """-> [(text, size, bold, colour)] following the <b>title</b><br><font ...>body</font> pattern."""
    base = nf(st, 'fontSize', 12)
    basec = sv(st, 'fontColor', '#000000')
    out = []
    # split on top-level <br>, tracking an open <font> for size/colour
    parts = re.split(r'<br\s*/?>', val)
    cur_size, cur_col, in_font = base, basec, False
    for part in parts:
        fm = re.search(r'<font[^>]*style="([^"]*)"', part)
        if fm:
            css = fm.group(1)
            fs = re.search(r'font-size:\s*([\d.]+)px', css)
            fc = re.search(r'color:\s*(#[0-9A-Fa-f]{3,6})', css)
            if fs: cur_size = float(fs.group(1))
            if fc: cur_col = fc.group(1)
            in_font = True
        bold = bool(re.search(r'<b>', part)) or nf(st, 'fontStyle', 0) == 1
        txt = html.unescape(re.sub(r'<[^>]*>', '', part)).strip()
        if '</font>' in part: in_font = False
        size = base if (bold and not in_font) else cur_size
        if bold: size = base
        out.append((txt, size, bold, basec if bold else cur_col))
    return [o for o in out if o[0] != '']

def frac(cid, fx, fy):
    c = C[cid]; return (c['x'] + fx*c['w'], c['y'] + fy*c['h'])
def segs(eid):
    e = C[eid]; st = e['style']
    pts = [frac(e['source'], nf(st,'exitX',.5), nf(st,'exitY',.5))] + e['pts'] + \
          [frac(e['target'], nf(st,'entryX',.5), nf(st,'entryY',.5))]
    out, cur = [], pts[0]
    for n in pts[1:]:
        if abs(cur[0]-n[0]) > .5 and abs(cur[1]-n[1]) > .5:
            m = (n[0], cur[1]); out += [(cur,m),(m,n)]
        else: out.append((cur,n))
        cur = n
    return [s for s in out if s[0] != s[1]]

S = []
S.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW:.0f} {PH:.0f}" '
         f'width="100%" role="img" aria-label="{html.escape(DIAG)}" '
         f'style="max-width:{PW:.0f}px;height:auto;display:block;margin:0 auto;font-family:Monaco,\'JetBrains Mono\',monospace">')
S.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         'orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="context-stroke"/></marker></defs>')
S.append(f'<rect x="0" y="0" width="{PW:.0f}" height="{PH:.0f}" fill="#ffffff"/>')

# ---- vertices: bands first (they are declared first), then boxes, then captions
for cid in order:
    c = C[cid]
    if c['edge'] == '1' or c['x'] is None: continue
    st = c['style']
    is_text = 'text;html=1' in st
    fill   = sv(st, 'fillColor', 'none')
    stroke = sv(st, 'strokeColor', 'none')
    sw     = nf(st, 'strokeWidth', 1)
    arc    = nf(st, 'arcSize', 0)
    dashed = 'dashed=1' in st
    dp     = sv(st, 'dashPattern', '4 4').replace(' ', ',') if dashed else None
    x, y, w, h = c['x'], c['y'], c['w'], c['h']
    if not is_text and fill != 'none':
        rx = min(14, arc if arc else 0)
        da = f' stroke-dasharray="{dp}"' if dashed else ''
        S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{da}/>')
        if 'double=1' in st:   # inner rule of the double border
            S.append(f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" rx="{max(0,rx-3)}" '
                     f'fill="none" stroke="{stroke}" stroke-width="1"/>')
    # text
    ls = lines(c['value'], st)
    if not ls: continue
    align = sv(st, 'align', 'center')
    valign = sv(st, 'verticalAlign', 'middle')
    total = sum(sz*LINE for _, sz, _, _ in ls)
    if valign == 'top':
        ty = y + nf(st, 'spacingTop', 0)
    else:
        ty = y + (h - total)/2
    for txt, sz, bold, col in ls:
        ty += sz*LINE
        if align == 'center':
            tx, anchor = x + w/2, 'middle'
        elif align == 'left':
            tx, anchor = x + nf(st, 'spacingLeft', 0), 'start'
        else:
            tx, anchor = x + w, 'end'
        fw = ' font-weight="700"' if bold else ''
        S.append(f'<text x="{tx:.1f}" y="{ty - sz*0.32:.1f}" font-size="{sz}" fill="{col}" '
                 f'text-anchor="{anchor}"{fw}>{html.escape(txt)}</text>')

# ---- edges on top
for cid in order:
    c = C[cid]
    if c['edge'] != '1': continue
    st = c['style']
    stroke = sv(st, 'strokeColor', '#333333')
    sw = nf(st, 'strokeWidth', 1.5)
    da = ''
    if 'dashed=1' in st:
        da = f' stroke-dasharray="{sv(st, "dashPattern", "4 4").replace(" ", ",")}"'
    sg = segs(cid)
    pts = [sg[0][0]] + [s[1] for s in sg]
    d = 'M ' + ' L '.join(f'{px:.1f},{py:.1f}' for px, py in pts)
    S.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}"{da} marker-end="url(#ah)"/>')

S.append('</svg>')
io.open(f_out, 'w', encoding='utf-8').write('\n'.join(S))
print(f'wrote {f_out}  ({len("".join(S))} bytes, {PW:.0f}x{PH:.0f})')
