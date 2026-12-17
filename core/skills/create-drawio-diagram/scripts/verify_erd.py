#!/usr/bin/env python3
"""Checks verify_drawio.py does NOT do: band-label collisions, box overlaps, caption centring."""
import re, io, sys, xml.etree.ElementTree as ET
CH, LINE = 0.62, 1.38
f = sys.argv[1]
root = ET.fromstring(io.open(f, encoding='utf-8').read())
C = {}
for c in root.iter('mxCell'):
    g = c.find('mxGeometry')
    C[c.get('id')] = dict(style=c.get('style') or '', value=c.get('value') or '',
        edge=c.get('edge'), source=c.get('source'), target=c.get('target'),
        x=float(g.get('x')) if g is not None and g.get('x') else None,
        y=float(g.get('y')) if g is not None and g.get('y') else None,
        w=float(g.get('width')) if g is not None and g.get('width') else None,
        h=float(g.get('height')) if g is not None and g.get('height') else None,
        pts=[(float(p.get('x')), float(p.get('y')))
             for a in (g.findall('Array') if g is not None else []) for p in a.findall('mxPoint')])
def sf(st, n, d):
    m = re.search(n + r'=([\d.]+)', st); return float(m.group(1)) if m else d
def frac(cid, fx, fy): c = C[cid]; return (c['x'] + fx*c['w'], c['y'] + fy*c['h'])
def segs(eid):
    e = C[eid]
    pts = [frac(e['source'], sf(e['style'],'exitX',.5), sf(e['style'],'exitY',.5))] + e['pts'] + \
          [frac(e['target'], sf(e['style'],'entryX',.5), sf(e['style'],'entryY',.5))]
    out, cur = [], pts[0]
    for n in pts[1:]:
        if abs(cur[0]-n[0]) > .5 and abs(cur[1]-n[1]) > .5:
            m = (n[0], cur[1]); out += [(cur,m),(m,n)]
        else: out.append((cur,n))
        cur = n
    return out
def rect_seg(sg, r):
    (x1,y1),(x2,y2) = sg; rx,ry,rw,rh = r
    return not (max(x1,x2) < rx or min(x1,x2) > rx+rw or max(y1,y2) < ry or min(y1,y2) > ry+rh)
def d_pt_seg(px, py, sg):
    (x1,y1),(x2,y2) = sg; dx,dy = x2-x1, y2-y1
    if dx == 0 and dy == 0: return ((px-x1)**2+(py-y1)**2)**.5
    t = max(0, min(1, ((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return ((px-(x1+t*dx))**2 + (py-(y1+t*dy))**2)**.5

bands = [k for k in C if k.startswith('band')]
edges = [k for k in C if C[k]['edge'] == '1']
caps  = [k for k in C if 'text;html=1' in C[k]['style'] and k != 'title']
boxes = [k for k in C if C[k]['edge'] is None and k not in ('0','1','title')
         and not k.startswith('band') and 'text;html=1' not in C[k]['style']]
prob, warn = [], []

# 1 · band label text must be clear of every connector and caption
for b in bands:
    st = C[b]['style']
    bx = C[b]['x'] + sf(st,'spacingLeft',0); by = C[b]['y'] + sf(st,'spacingTop',0)
    fs = sf(st,'fontSize',13); t = re.sub('<[^>]*>','',C[b]['value'])
    r = (bx, by, len(t)*CH*fs, fs*LINE)
    for e in edges:
        for sg in segs(e):
            if rect_seg(sg, r): prob.append(f"BAND LABEL HIT · connector {e} crosses {b} label '{t[:34]}'")
    for cp in caps:
        c = C[cp]; cr = (c['x'],c['y'],c['w'],c['h'])
        if not (cr[0]+cr[2] < bx or cr[0] > r[0]+r[2] or cr[1]+cr[3] < by or cr[1] > r[1]+r[3]):
            prob.append(f"BAND LABEL HIT · caption {cp} overlaps {b} label")

# 2 · no two boxes may overlap
for i,a in enumerate(boxes):
    for b2 in boxes[i+1:]:
        A,B = C[a],C[b2]
        if not (A['x']+A['w'] <= B['x'] or B['x']+B['w'] <= A['x']
                or A['y']+A['h'] <= B['y'] or B['y']+B['h'] <= A['y']):
            prob.append(f"BOX OVERLAP · {a} overlaps {b2}")

# 3 · a caption should sit centred on the connector run it describes
for cp in caps:
    c = C[cp]; cx, cy = c['x']+c['w']/2, c['y']+c['h']/2
    best = min(((d_pt_seg(cx,cy,sg), e, sg) for e in edges for sg in segs(e)), key=lambda z: z[0])
    dist, eid, sg = best
    (x1,y1),(x2,y2) = sg
    if abs(y2-y1) < .5:                       # horizontal run -> centre on x
        off = abs(cx - (x1+x2)/2); axis, span = 'x', abs(x2-x1)
    else:                                     # vertical run -> centre on y
        off = abs(cy - (y1+y2)/2); axis, span = 'y', abs(y2-y1)
    tag = 'OK ' if off <= max(20, span*0.20) else 'OFF'
    line = f"  {tag} {cp:<6} binds {eid:<4} d={dist:5.1f}px  {axis}-offset from run centre {off:6.1f}px (run {span:.0f}px)"
    print(line)
    if tag == 'OFF': warn.append(f"CAPTION NOT CENTRED · {cp} sits {off:.0f}px off the centre of {eid}")

print()
for x in prob: print("PROBLEM: " + x)
for x in warn: print("WARNING: " + x)
if not prob:
    print("CLEAN · band labels clear · no box overlaps" + ("" if warn else " · captions centred"))
sys.exit(1 if prob else 0)
