import math, time, urllib.request, os
LAT0, LON0, HALF = 39.7458, -104.9922, 900
dlat = HALF / 111320.0; dlon = HALF / (111320.0 * math.cos(math.radians(LAT0)))
S, N, W, E = LAT0 - dlat, LAT0 + dlat, LON0 - dlon, LON0 + dlon
n = 6
for i in range(n):
    for j in range(n):
        f = 't_%d_%d.osm' % (i, j)
        if os.path.exists(f) and os.path.getsize(f) > 500: continue
        w = W + (E - W) * i / n; e = W + (E - W) * (i + 1) / n; s = S + (N - S) * j / n; nn = S + (N - S) * (j + 1) / n
        url = 'https://api.openstreetmap.org/api/0.6/map?bbox=%.6f,%.6f,%.6f,%.6f' % (w, s, e, nn)
        for a in range(4):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'RebirthGame-mapbuild/0.1 (one-off downtown Denver extract)'})
                d = urllib.request.urlopen(req, timeout=60).read(); open(f, 'wb').write(d); print(f, len(d)); break
            except Exception as ex: print('retry', f, ex); time.sleep(5)
        time.sleep(1.5)
print('bbox', W, S, E, N)
