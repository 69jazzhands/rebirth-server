#!/usr/bin/env python3
"""Rebirth map tiles: turns OpenStreetMap data (a .osm.pbf, e.g. Geofabrik's Colorado extract) into the
300 m tiles the game streams around players. Map data (c) OpenStreetMap contributors, ODbL.

  python3 build_tiles.py SOURCE.osm.pbf OUT_DIR [REGION]      REGION: metro (63 km, version 1), colorado (default) or us

Version 1 (metro) writes OUT_DIR/index.json listing every tile and OUT_DIR/<tx>_<tz>.json. Version 2 (colorado, us) writes
OUT_DIR/index.json (no list: a missing tile is empty) and bundles of 4 x 4 tiles (1.2 km), gzipped:
OUT_DIR/<bx>/<bz>.json.gz = {"tx,tz": tile, ...} with bx = floor(tx / 4), bz = floor(tz / 4). Coordinates are
decimetres from downtown Denver (x east, z south), the same as content/world/denver-osm.js. Downtown itself
(the 1.8 km square the game always has) is left out, so the tiles fit round it like a frame. At the edge of
the map a ring road (the Perimeter) is added and nothing else is kept, so the map can wrap round.
Needs pyosmium (apt install python3-pyosmium, or pip install osmium)."""
import sys, os, math, json, re, time
import osmium

LAT0, LON0 = 39.7458, -104.9922          # downtown Denver: the game's (0, 0)
TILE = 300                               # metres; downtown (CORE) is exactly 6 x 6 tiles
BUNDLE = 4                               # version 2: tiles per bundle file, each way
CORE = 900                               # half-size of downtown, which the game builds by itself
BELT = 14                                # the Perimeter's width on each side of the map's edge
KX = 111320.0 * math.cos(math.radians(LAT0)); KZ = 111320.0
# regions: half-size of the (square, wrapping) map in metres, a multiple of TILE. Version 1 is the flat projection the
# game's downtown uses (fine for 30 km); version 2 is Mercator scaled to Denver, so shapes stay true across a state
# or a country (sizes drift a little far north or south: +/-5% across Colorado, up to about 17% across the US).
REGIONS = {'metro': (1, 31500), 'colorado': (2, 350100), 'us': (2, 3000000)}
REGION = sys.argv[3] if len(sys.argv) > 3 else 'colorado'
VERSION, WORLD = REGIONS[REGION]
LIM = WORLD - BELT                       # nothing past this but the Perimeter
ROADW = {'motorway': 15, 'motorway_link': 7, 'trunk': 14, 'trunk_link': 7, 'primary': 13, 'primary_link': 7, 'secondary': 11, 'secondary_link': 7,
         'tertiary': 9.5, 'tertiary_link': 6, 'residential': 8, 'unclassified': 8, 'living_street': 6.5, 'busway': 7, 'service': 4.5, 'pedestrian': 7}
SKIPB = {'roof', 'carport', 'construction', 'canopy', 'ruins', 'no'}
LON_W = LON0 - (WORLD + 200) / KX; LON_E = LON0 + (WORLD + 200) / KX

def merc(lat): return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
M0 = merc(LAT0); KM = KX * 180 / math.pi
def xz(lon, lat):
    if VERSION == 1: return ((lon - LON0) * KX, -(lat - LAT0) * KZ)
    return ((lon - LON0) * KX, -(merc(max(-85, min(85, lat))) - M0) * KM)
def lat_of(z): return math.degrees(2 * math.atan(math.exp(-z / KM + M0)) - math.pi / 2) if VERSION > 1 else LAT0 - z / KZ
LAT_S = lat_of(WORLD + 200); LAT_N = lat_of(-WORLD - 200)
if REGION == 'us':   # the lower 48 (Alaska and Hawaii are too far off for one flat map)
    LAT_N = min(LAT_N, 49.6); LAT_S = max(LAT_S, 24.0); LON_W = max(LON_W, -125.5); LON_E = min(LON_E, -66.5)
def in_box(lon, lat): return LON_W <= lon <= LON_E and LAT_S <= lat <= LAT_N
def tkey(x, z): return (math.floor(x / TILE), math.floor(z / TILE))
def core_tile(tx, tz): return -CORE <= tx * TILE and (tx + 1) * TILE <= CORE and -CORE <= tz * TILE and (tz + 1) * TILE <= CORE
def num(s):
    try: return float(re.findall(r'[\d.]+', s)[0])
    except Exception: return None
def rdp(p, eps):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) or 1e-9; best, bi = -1, 0
    for i in range(1, len(p) - 1):
        d = abs(dz * (p[i][0] - a[0]) - dx * (p[i][1] - a[1])) / L
        if d > best: best, bi = d, i
    if best > eps: return rdp(p[:bi + 1], eps)[:-1] + rdp(p[bi:], eps)
    return [a, b]
def rdp_ring(p, eps):
    if len(p) < 4: return p
    k = max(range(len(p)), key=lambda i: math.dist(p[0], p[i]))
    a = rdp(p[:k + 1], eps); b = rdp(p[k:] + [p[0]], eps)
    return a[:-1] + b[:-1]
def area(p): return 0.5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
def enc(p): return [v for q in p for v in (int(round(q[0] * 10)), int(round(q[1] * 10)))]
def clip_box(p, x0, z0, x1, z1):   # Sutherland-Hodgman: polygon cut to a rectangle
    def clip(p, inside, cut):
        out = []
        for i in range(len(p)):
            cur, prev = p[i], p[i - 1]
            if inside(cur):
                if not inside(prev): out.append(cut(prev, cur))
                out.append(cur)
            elif inside(prev): out.append(cut(prev, cur))
        return out
    cx = lambda v: (lambda a, b: (v, a[1] + (b[1] - a[1]) * (v - a[0]) / (b[0] - a[0])))
    cz = lambda v: (lambda a, b: (a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]), v))
    for ins, cut in [(lambda q: q[0] >= x0, cx(x0)), (lambda q: q[0] <= x1, cx(x1)), (lambda q: q[1] >= z0, cz(z0)), (lambda q: q[1] <= z1, cz(z1))]:
        if not p: break
        p = clip(p, ins, cut)
    return p
def split_line(p, lim):
    """Cut a polyline at tile edges and at downtown's edge; returns {tile: [polyline, ...]} without the parts in
    downtown or past lim (lim lets streets run a little onto the Perimeter so they join it)."""
    out = {}
    def put(k, a, b):
        L = out.setdefault(k, [])
        if L and math.dist(L[-1][-1], a) < 1e-6: L[-1].append(b)
        else: L.append([a, b])
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; dx, dz = b[0] - a[0], b[1] - a[1]; ts = [0.0, 1.0]
        for d, s in ((dx, a[0]), (dz, a[1])):
            if abs(d) < 1e-9: continue
            lo, hi = min(s, s + d), max(s, s + d)
            for g in range(math.ceil(lo / TILE), math.floor(hi / TILE) + 1):
                t = (g * TILE - s) / d
                if 0 < t < 1: ts.append(t)
            for g in (-CORE, CORE, -lim, lim):
                t = (g - s) / d
                if 0 < t < 1: ts.append(t)
        ts.sort()
        for j in range(len(ts) - 1):
            t0, t1 = ts[j], ts[j + 1]
            if t1 - t0 < 1e-9: continue
            q0 = (a[0] + dx * t0, a[1] + dz * t0); q1 = (a[0] + dx * t1, a[1] + dz * t1); m = ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
            if abs(m[0]) < CORE and abs(m[1]) < CORE: continue
            if abs(m[0]) > lim or abs(m[1]) > lim: continue
            put(tkey(*m), q0, q1)
    return out

class Store:
    """Keeps tile contents; spills to disk now and then so a big region doesn't need much memory."""
    def __init__(self, tmp):
        self.tmp = tmp; os.makedirs(tmp, exist_ok=True); self.mem = {}; self.n = 0; self.spilled = set()
    def add(self, k, cat, item):
        self.mem.setdefault(k, []).append((cat, item)); self.n += 1
        if self.n >= 250000: self.spill()
    def spill(self):
        for k, L in self.mem.items():
            d = os.path.join(self.tmp, str(k[0])); os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, '%d.jl' % k[1]), 'a') as f:
                for cat, item in L: f.write(cat + '\t' + json.dumps(item, separators=(',', ':'), ensure_ascii=False) + '\n')
            self.spilled.add(k)
        self.mem = {}; self.n = 0
    def tiles(self):
        self.spill()
        for k in sorted(self.spilled):
            t = {'roads': [], 'buildings': [], 'areas': [], 'rails': [], 'trees': []}
            fn = os.path.join(self.tmp, str(k[0]), '%d.jl' % k[1])
            with open(fn) as f:
                for line in f:
                    cat, s = line.rstrip('\n').split('\t', 1); t[cat].append(json.loads(s))
            os.remove(fn)
            yield k, t

class H(osmium.SimpleHandler):
    def __init__(self, store):
        super().__init__(); self.S = store; self.stats = {'roads': 0, 'buildings': 0, 'areas': 0, 'rails': 0, 'trees': 0}
    def node(self, n):
        if n.tags.get('natural') != 'tree' or not n.location.valid() or not in_box(n.location.lon, n.location.lat): return
        x, z = xz(n.location.lon, n.location.lat)
        if (abs(x) < CORE and abs(z) < CORE) or abs(x) > LIM - 1 or abs(z) > LIM - 1: return
        self.S.add(tkey(x, z), 'trees', [int(round(x * 10)), int(round(z * 10))]); self.stats['trees'] += 1
    def way(self, w):
        t = w.tags; hwy = t.get('highway'); rw = t.get('railway'); ww = t.get('waterway')
        road = hwy in ROADW and t.get('tunnel') not in ('yes', 'building_passage') and t.get('area') != 'yes' and t.get('access') != 'private' and t.get('service') not in ('parking_aisle', 'drive-through')
        rail = rw in ('rail', 'light_rail') and t.get('tunnel') != 'yes'
        water = ww in ('canal', 'river', 'stream') and t.get('tunnel') != 'yes'
        if not (road or rail or water): return
        try: ll = [(nd.lon, nd.lat) for nd in w.nodes]
        except osmium.InvalidLocationError: return
        if not any(in_box(*q) for q in ll): return
        p = rdp([xz(*q) for q in ll], 0.4)
        if road:
            wd = ROADW[hwy]; ln = num(t.get('lanes', '') or '')
            if ln and hwy not in ('service', 'pedestrian'): wd = max(wd * 0.6, min(ln * 3.3 + 1.5, 24))
            for k, parts in split_line(p, LIM + 2.5).items():
                for part in parts: self.S.add(k, 'roads', {'p': enc(part), 'w': round(wd, 1), 'c': hwy, 'n': t.get('name'), 'o': 1 if t.get('oneway') == 'yes' else 0}); self.stats['roads'] += 1
        elif rail:
            for k, parts in split_line(p, LIM).items():
                for part in parts: self.S.add(k, 'rails', enc(part)); self.stats['rails'] += 1
        else:
            for k, parts in split_line(p, LIM).items():
                for part in parts: self.S.add(k, 'areas', {'l': enc(part), 'c': 'wl', 'w': 6 if ww != 'stream' else 3, 'n': t.get('name')}); self.stats['areas'] += 1
    def area(self, a):
        t = a.tags; b = t.get('building')
        isb = b is not None and b not in SKIPB and t.get('layer', '0') not in ('-1', '-2') and t.get('location') != 'underground'
        cls = None
        if not isb:
            if t.get('landuse') in ('grass', 'recreation_ground', 'village_green', 'meadow', 'cemetery') or t.get('leisure') in ('park', 'garden', 'dog_park', 'playground', 'pitch', 'golf_course') or t.get('natural') in ('scrub', 'grassland', 'wood') or t.get('landuse') == 'forest': cls = 'g'
            elif t.get('amenity') == 'parking' and t.get('parking', 'surface') == 'surface': cls = 'p'
            elif t.get('natural') == 'water' or t.get('water') or t.get('landuse') == 'reservoir': cls = 'w'
            elif t.get('highway') == 'pedestrian' or t.get('area:highway') in ('footway', 'pedestrian'): cls = 's'
            if not cls: return
        for ring in a.outer_rings():
            try: ll = [(nd.lon, nd.lat) for nd in ring]
            except osmium.InvalidLocationError: continue
            if len(ll) < 4 or not any(in_box(*q) for q in ll): continue
            p = [xz(*q) for q in ll]
            if math.dist(p[0], p[-1]) < 0.01: p = p[:-1]
            if isb: self.building(p, t)
            else: self.ground(p, cls, t.get('name'))
    def building(self, p, t):
        p = rdp_ring(p, 0.35)
        if len(p) < 3: return
        ar = area(p)
        if abs(ar) < 12: return
        if ar < 0: p = p[::-1]
        if all(abs(q[0]) < CORE and abs(q[1]) < CORE for q in p): return            # downtown builds its own
        if any(abs(q[0]) > LIM or abs(q[1]) > LIM for q in p): return              # keep the Perimeter clear
        h = num(t.get('height', '') or '') or None; lv = num(t.get('building:levels', '') or '')
        if not h and lv: h = lv * 3.4 + 1
        if not h: h = (4.5 if t.get('building') in ('garage', 'garages', 'shed') else 6.5) if abs(ar) < 250 else 7 if abs(ar) < 400 else 11
        h = max(3, min(h, 230))
        cx = sum(q[0] for q in p) / len(p); cz = sum(q[1] for q in p) / len(p)
        if abs(cx) < CORE and abs(cz) < CORE:   # straddles downtown's edge: it belongs to the tile its outside part is in
            q = next(q for q in p if abs(q[0]) >= CORE or abs(q[1]) >= CORE); cx, cz = q
        kind = t.get('amenity') or t.get('shop') or t.get('building') or 'yes'
        self.S.add(tkey(cx, cz), 'buildings', {'p': enc(p), 'h': round(h, 1), 'n': t.get('name'), 'k': kind}); self.stats['buildings'] += 1
    def ground(self, p, cls, name):
        p = rdp_ring(p, 0.5)
        if len(p) < 3 or abs(area(p)) < 15: return
        if area(p) < 0: p = p[::-1]
        xs = [q[0] for q in p]; zs = [q[1] for q in p]
        for tx in range(math.floor(min(xs) / TILE), math.floor(max(xs) / TILE) + 1):
            for tz in range(math.floor(min(zs) / TILE), math.floor(max(zs) / TILE) + 1):
                if core_tile(tx, tz) or abs(tx) * TILE > WORLD + TILE or abs(tz) * TILE > WORLD + TILE: continue
                x0, z0 = max(tx * TILE, -LIM), max(tz * TILE, -LIM); x1, z1 = min((tx + 1) * TILE, LIM), min((tz + 1) * TILE, LIM)
                if x1 <= x0 or z1 <= z0: continue
                q = clip_box(p, x0, z0, x1, z1)
                if len(q) >= 3 and abs(area(q)) > 4:
                    self.S.add((tx, tz), 'areas', {'p': enc(q), 'c': cls, 'n': name}); self.stats['areas'] += 1

def perimeter(store):
    """The ring road round the map's edge, cut into tiles."""
    W, h = WORLD, BELT / 2; n = WORLD // TILE
    for g in range(-n, n):
        a, b = g * TILE, (g + 1) * TILE
        for (x0, z0, x1, z1) in ((W - h, a, W - h, b), (-W + h, a, -W + h, b), (a, W - h, b, W - h), (a, -W + h, b, -W + h)):
            k = tkey((x0 + x1) / 2, (z0 + z1) / 2)
            store.add(k, 'roads', {'p': enc([(x0, z0), (x1, z1)]), 'w': BELT, 'c': 'perimeter', 'n': 'Perimeter Road', 'o': 0})

def main():
    src, out = sys.argv[1], sys.argv[2]
    import gzip, shutil
    tmp = out.rstrip('/') + '.parts'; os.makedirs(out, exist_ok=True)
    S = Store(tmp); h = H(S); t0 = time.time()
    big = os.path.getsize(src) > 150e6
    h.apply_file(src, locations=True, idx=('sparse_file_array,' + tmp + '/nodes.idx') if big else 'flex_mem')
    perimeter(S)
    keys = []; total = 0; files = 0; col = {}; colx = None
    def flush_col():   # one column of bundles (same bx) at a time: tiles come sorted by tx
        nonlocal files
        for (bx, bz), B in col.items():
            d = os.path.join(out, str(bx)); os.makedirs(d, exist_ok=True)
            with gzip.open(os.path.join(d, '%d.json.gz' % bz), 'wt', compresslevel=6) as f: f.write('{' + ','.join('"%s":%s' % kv for kv in B.items()) + '}')
            files += 1
        col.clear()
    for k, t in S.tiles():
        if core_tile(*k): continue
        s = json.dumps(t, separators=(',', ':'), ensure_ascii=False); total += len(s)
        if VERSION == 1:
            with open(os.path.join(out, '%d_%d.json' % k), 'w') as f: f.write(s)
        else:
            bx, bz = k[0] // BUNDLE, k[1] // BUNDLE
            if colx is not None and bx != colx: flush_col()
            colx = bx; col.setdefault((bx, bz), {})['%d,%d' % k] = s
        keys.append('%d,%d' % k)
    flush_col()
    idx = {'v': VERSION, 'tile': TILE, 'core': CORE, 'world': WORLD, 'belt': BELT, 'lat0': LAT0, 'lon0': LON0, 'region': REGION,
           'built': time.strftime('%Y-%m-%d'), 'src': 'OpenStreetMap contributors (ODbL)', 'count': len(keys)}
    if VERSION > 1: idx['bundle'] = BUNDLE
    if VERSION == 1: idx['tiles'] = keys
    with open(os.path.join(out, 'index.json'), 'w') as f: json.dump(idx, f, separators=(',', ':'))
    shutil.rmtree(tmp, ignore_errors=True)
    print('tiles', len(keys), 'files', files, 'bytes', total, 'stats', h.stats, 'seconds', round(time.time() - t0))

if __name__ == '__main__': main()
