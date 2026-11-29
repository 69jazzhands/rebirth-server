import glob, math, json, re, xml.etree.ElementTree as ET
LAT0, LON0, WH = 39.7458, -104.9922, 900.0
KX = 111320.0 * math.cos(math.radians(LAT0)); KZ = 111320.0
nodes, ntags, ways, rels = {}, {}, {}, {}
for f in sorted(glob.glob('t_*.osm')):
    r = ET.parse(f).getroot()
    for n in r.iter('node'):
        nodes[n.get('id')] = ((float(n.get('lon')) - LON0) * KX, -(float(n.get('lat')) - LAT0) * KZ)
        t = {x.get('k'): x.get('v') for x in n.iter('tag')}
        if t: ntags[n.get('id')] = t
    for w in r.iter('way'): ways[w.get('id')] = ([nd.get('ref') for nd in w.iter('nd')], {t.get('k'): t.get('v') for t in w.iter('tag')})
    for rl in r.iter('relation'): rels[rl.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in rl.iter('member')], {t.get('k'): t.get('v') for t in rl.iter('tag')})
def pts(ids): return [nodes[i] for i in ids if i in nodes]
def rdp(p, eps):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) or 1e-9; best, bi = -1, 0
    for i in range(1, len(p) - 1):
        d = abs(dz * (p[i][0] - a[0]) - dx * (p[i][1] - a[1])) / L
        if d > best: best, bi = d, i
    if best > eps: return rdp(p[:bi + 1], eps)[:-1] + rdp(p[bi:], eps)
    return [a, b]
def rdp_ring(p, eps):   # p: open ring (first point not repeated)
    if len(p) < 4: return p
    k = max(range(len(p)), key=lambda i: math.dist(p[0], p[i]))
    a = rdp(p[:k + 1], eps); b = rdp(p[k:] + [p[0]], eps)
    return a[:-1] + b[:-1]
def clip_poly(poly):   # Sutherland-Hodgman against the square
    def clip(p, inside, cut):
        out = []
        for i in range(len(p)):
            cur, prev = p[i], p[i - 1]
            if inside(cur):
                if not inside(prev): out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev): out.append(cut(prev, cur))
        return out
    def cx(v):
        return lambda a, b: (v, a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0]))
    def cz(v):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v)
    p = poly
    for ins, cut in [(lambda q: q[0] >= -WH, cx(-WH)), (lambda q: q[0] <= WH, cx(WH)), (lambda q: q[1] >= -WH, cz(-WH)), (lambda q: q[1] <= WH, cz(WH))]:
        if not p: break
        p = clip(p, ins, cut)
    return p
def clip_line(p):   # split a polyline into the parts inside the square
    out, cur = [], []
    inside = lambda q: abs(q[0]) <= WH and abs(q[1]) <= WH
    for i, q in enumerate(p):
        if inside(q): cur.append(q)
        else:
            if len(cur) >= 2: out.append(cur)
            cur = []
    if len(cur) >= 2: out.append(cur)
    return out
def area(p): return 0.5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
def enc(p): return [v for q in p for v in (int(round(q[0] * 10)), int(round(q[1] * 10)))]
def num(s):
    try: return float(re.findall(r'[\d.]+', s)[0])
    except Exception: return None

ROADW = {'primary': 13, 'primary_link': 7, 'secondary': 11, 'secondary_link': 7, 'tertiary': 9.5, 'tertiary_link': 6, 'residential': 8, 'unclassified': 8, 'living_street': 6.5, 'busway': 7, 'service': 4.5, 'pedestrian': 7}
roads, blds, areas, rails, trees = [], [], [], [], []
def outer_rings(rel_members):
    segs = [pts(ways[r][0]) for t, r, role in rel_members if t == 'way' and role == 'outer' and r in ways]
    rings = []
    while segs:   # join open pieces into rings
        ring = segs.pop(0)
        changed = True
        while changed and math.dist(ring[0], ring[-1]) > 0.01:
            changed = False
            for i, s in enumerate(segs):
                if math.dist(ring[-1], s[0]) < 0.01: ring += s[1:]
                elif math.dist(ring[-1], s[-1]) < 0.01: ring += s[::-1][1:]
                elif math.dist(ring[0], s[-1]) < 0.01: ring = s + ring[1:]
                elif math.dist(ring[0], s[0]) < 0.01: ring = s[::-1] + ring[1:]
                else: continue
                segs.pop(i); changed = True; break
        rings.append(ring)
    return rings
def add_building(p, t, name=None):
    if len(p) > 1 and math.dist(p[0], p[-1]) < 0.01: p = p[:-1]
    p = clip_poly(rdp_ring(p, 0.35))
    if len(p) < 3: return
    a = area(p)
    if abs(a) < 12: return
    if a < 0: p = p[::-1]   # counter-clockwise in (x, z) maths terms
    h = num(t.get('height', '') or '') or None
    lv = num(t.get('building:levels', '') or '')
    if not h and lv: h = lv * 3.4 + 1
    if not h: h = 7 if abs(a) < 400 else 11
    h = max(3.5, min(h, 230))
    kind = t.get('amenity') or t.get('shop') or t.get('building') or 'yes'
    blds.append({'p': enc(p), 'h': round(h, 1), 'n': name or t.get('name'), 'k': kind})
skipb = {'roof', 'carport', 'construction', 'canopy', 'ruins', 'no'}
for wid, (ids, t) in ways.items():
    p = pts(ids)
    if len(p) < 2: continue
    hwy = t.get('highway')
    if hwy in ROADW and t.get('tunnel') not in ('yes', 'building_passage') and t.get('area') != 'yes' and t.get('access') != 'private' and t.get('service') not in ('parking_aisle', 'drive-through'):
        w = ROADW[hwy]; ln = num(t.get('lanes', '') or '')
        if ln and hwy not in ('service', 'pedestrian'): w = max(w * 0.6, min(ln * 3.3 + 1.5, 24))
        for part in clip_line(rdp(p, 0.4)):
            roads.append({'p': enc(part), 'w': round(w, 1), 'c': hwy, 'n': t.get('name'), 'o': 1 if t.get('oneway') == 'yes' else 0})
        continue
    if 'building' in t and t['building'] not in skipb and t.get('layer', '0') not in ('-1', '-2') and t.get('location') != 'underground':
        add_building(p, t); continue
    rw = t.get('railway')
    if rw in ('rail', 'light_rail') and t.get('tunnel') != 'yes':
        for part in clip_line(rdp(p, 0.4)): rails.append(enc(part))
        continue
    cls = None
    if t.get('landuse') in ('grass', 'recreation_ground', 'village_green') or t.get('leisure') in ('park', 'garden', 'dog_park', 'playground', 'pitch') or t.get('natural') in ('scrub', 'grassland'): cls = 'g'
    elif t.get('amenity') == 'parking' and t.get('parking', 'surface') == 'surface': cls = 'p'
    elif t.get('natural') == 'water' or t.get('waterway') in ('riverbank',) or t.get('water'): cls = 'w'
    elif t.get('highway') == 'pedestrian' or t.get('area:highway') in ('footway', 'pedestrian'): cls = 's'
    if cls and len(p) >= 4 and math.dist(p[0], p[-1]) < 0.01:
        q = clip_poly(rdp_ring(p[:-1], 0.5))
        if len(q) >= 3 and abs(area(q)) > 15:
            if area(q) < 0: q = q[::-1]
            areas.append({'p': enc(q), 'c': cls, 'n': t.get('name')})
    if t.get('waterway') in ('canal', 'river', 'stream') and t.get('tunnel') != 'yes':
        for part in clip_line(rdp(p, 0.5)): areas.append({'l': enc(part), 'c': 'wl', 'w': 6 if t.get('waterway') != 'stream' else 3, 'n': t.get('name')})
for rid, (mem, t) in rels.items():
    if t.get('type') == 'multipolygon' and 'building' in t and t['building'] not in skipb:
        for ring in outer_rings(mem): add_building(ring, t, t.get('name'))
    elif t.get('type') == 'multipolygon' and (t.get('leisure') in ('park', 'garden') or t.get('landuse') == 'grass'):
        for ring in outer_rings(mem):
            q = clip_poly(rdp_ring(ring[:-1] if math.dist(ring[0], ring[-1]) < 0.01 else ring, 0.5))
            if len(q) >= 3 and abs(area(q)) > 15:
                if area(q) < 0: q = q[::-1]
                areas.append({'p': enc(q), 'c': 'g', 'n': t.get('name')})
for nid, t in ntags.items():
    if t.get('natural') == 'tree' and nid in nodes:
        x, z = nodes[nid]
        if abs(x) < WH and abs(z) < WH: trees.append([int(round(x * 10)), int(round(z * 10))])
named = {b['n']: b for b in blds if b['n']}
lm = {}
for key, pat in [('capitol', r'State Capitol'), ('union', r'^Union Station|Denver Union Station'), ('cityhall', r'City and County Building')]:
    for n, b in named.items():
        if re.search(pat, n):
            xs, zs = b['p'][0::2], b['p'][1::2]; lm[key] = [round(sum(xs) / len(xs) / 10, 1), round(sum(zs) / len(zs) / 10, 1), n]; break
for a in areas:
    if a.get('n') and re.search(r'Civic Center Park', a['n']) and 'p' in a: xs, zs = a['p'][0::2], a['p'][1::2]; lm['civic'] = [round(sum(xs) / len(xs) / 10, 1), round(sum(zs) / len(zs) / 10, 1), a['n']]
out = {'ver': 1, 'src': 'OpenStreetMap contributors (ODbL)', 'lat0': LAT0, 'lon0': LON0, 'wh': WH, 'roads': roads, 'buildings': blds, 'areas': areas, 'rails': rails, 'trees': trees, 'landmarks': lm}
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
open('denver-osm.json', 'w').write(s)
print('roads', len(roads), 'buildings', len(blds), 'areas', len(areas), 'rails', len(rails), 'trees', len(trees), 'bytes', len(s))
print('landmarks', lm)
import collections; print(collections.Counter(r['c'] for r in roads)); print('tallest', sorted([(b['h'], b['n'] or '') for b in blds], reverse=True)[:8]); print('areas', collections.Counter(a['c'] for a in areas))
