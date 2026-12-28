#!/usr/bin/env python3
"""Pakker husnumre fra OpenStreetMap og skriver dem ind i Kortvaerk-Sjaellandske.html.

    python3 tools/byg_adresser.py sti/til/denmark-latest.osm.pbf

Skal køres EFTER byg_kortdata.py, fordi adresserne peger på vejene i kortdata.
Strømme: meta (json), vej (id-spring, antal), numre, bogstaver, x, y. Koordinater er hele meter, delta-kodet pr. vej.
"""
import base64, collections, gzip, json, re, sys
import numpy as np, osmium, pyproj, shapely
import kortformat as kf

d = kf.fra_html(); (ox, oy), e, N, G = d["meta"]["o"], d["meta"]["e"], d["navne"], d["grupper"]
ml = lambda c: [(x * e + ox, y * e + oy) for x, y in c]
kom = [(f[1], shapely.Polygon(ml(f[2][0]))) for f in d["flader"] if f[0] == 4]
omr = shapely.union_all([g for _, g in kom]).buffer(30); shapely.prepare(omr)
raa = [(o.tags.get("addr:street", "").strip(), o.tags["addr:housenumber"].strip(), o.location.lon, o.location.lat)
       for o in osmium.FileProcessor(sys.argv[1], osmium.osm.NODE).with_filter(osmium.filter.KeyFilter("addr:housenumber"))
       if 10.9 < o.location.lon < 12.7 and 54.8 < o.location.lat < 55.7]
X, Y = pyproj.Transformer.from_crs(4326, kf.PROJ, always_xy=True).transform([a[2] for a in raa], [a[3] for a in raa])
inde = np.flatnonzero(omr.contains(shapely.points(X, Y)))
veje = collections.defaultdict(list)
for k, g, _, p in d["linjer"]:
    if g and G[g - 1][1]: veje[N[G[g - 1][0]]].append((g, shapely.LineString(ml(p))))
sted = np.array([[x * e + ox, y * e + oy] for _, t, _, _, x, y in d["steder"] if t < 5]); six = [i + 1 for i, s in enumerate(d["steder"]) if s[1] < 5]
pr, ekstra, udenvej, skip = collections.defaultdict(set), [], collections.defaultdict(list), 0
for i in inde:
    v, h, _, _ = raa[i]; m = re.fullmatch(r"(\d{1,4})\s*([A-Za-zÆØÅæøå]?)", h)
    if not v or not m: skip += 1; continue
    p = shapely.Point(X[i], Y[i]); r = (int(m[1]), m[2].upper(), round(X[i] - ox), round(Y[i] - oy))
    g, afst = min(((g, l.distance(p)) for g, l in veje.get(v, ())), key=lambda t: t[1], default=(0, 1e9))
    if afst <= 1500: pr[g].add(r)
    else: udenvej[(v, next((k for k, q in kom if q.distance(p) < 30), 0))].append((p, r))
# Adresser, hvis vej ikke findes under samme navn i kortdata, får deres eget opslag med navn og nærmeste by
for (v, k), l in sorted(udenvej.items()):
    c = np.mean([[p.x, p.y] for p, _ in l], axis=0); s = six[int(np.hypot(*(sted - c).T).argmin())]
    ekstra.append([v, s, k]); pr[len(G) + len(ekstra)].update(r for _, r in l)
bog = sorted({r[1] for v in pr.values() for r in v}); vej, num, b, xs, ys, pg = [], [], [], [], [], 0
for g in sorted(pr):
    q = sorted(pr[g]); vej += [g - pg, len(q)]; pg = g; pn = px = py = 0
    for n, t, x, y in q: num.append(n - pn); b.append(bog.index(t)); xs.append(kf.zz(x - px)); ys.append(kf.zz(y - py)); pn, px, py = n, x, y
meta = {"v": 1, "g": len(G), "bog": bog, "ekstra": ekstra}
st = [json.dumps(meta, ensure_ascii=False, separators=(",", ":")).encode(), *map(kf.varints, (vej, num, b, xs, ys))]
b64 = base64.b64encode(gzip.compress(kf.varints([len(st)]) + b"".join(kf.varints([len(q)]) + q for q in st), 9, mtime=0)).decode()
print("%d adresser i området, %d pakket på %d veje (%d uden vej i kortdata), %d udeladt (intet vejnavn eller usædvanligt nummer), %.2f MB" % (len(inde), len(num), len(pr), sum(map(len, udenvej.values())), skip, len(b64) / 1e6))
RE = kf.felt("adresser"); html = kf.HTML.read_text("utf-8")
if not RE.search(html): html = html.replace('<script id="kortdata"', '<script id="adresser" type="text/plain"></script>\n<script id="kortdata"', 1)
kf.HTML.write_text(RE.sub(lambda m: m[1] + b64 + m[3], html, count=1), "utf-8")
