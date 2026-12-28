"""Præcisionstest: python3 tools/tjek_praecision.py denmark-latest.osm.pbf [proj.json fra tests/test.js]
1) kildens adresser mod uafhængige koordinater  2) pakkede veje mod kildens veje  3) appens projektion mod PROJ"""
import sys, json, collections, numpy as np, osmium, pyproj, shapely
import kortformat as kf
frem = pyproj.Transformer.from_crs(4326, kf.PROJ, always_xy=True).transform
# Fredede bygninger, en.wikipedia.org "Listed buildings in ... Municipality" (kulturarvsregistrets punkter)
REF = {"Slagelse": [("Rosengade", "4B", 55.4036056, 11.35389), ("Havnevej", "3", 55.2540889, 11.2921361)],
       "Sorø": [("Storgade", "19A", 55.433419, 11.556564), ("Alstedvej", "30", 55.404428, 11.664639), ("Alstedvej", "32", 55.404650, 11.665881)],
       "Næstved": [("Kompagnistræde", "3", 55.2291472, 11.7578944), ("Riddergade", "3", 55.2292389, 11.7599028), ("Møllegade", "7A", 55.2308778, 11.7545028)],
       "Faxe": [("Nørregade", "9", 55.2608167, 12.1177972), ("Blåbækvej", "5", 55.237811, 12.116744), ("Kildevej", "1A", 55.305781, 12.209253)],
       "Vordingborg": [("Grønnegade", "9", 55.1233417, 12.0425472), ("Storegade", "35A", 54.9848861, 12.2849528), ("Storegade", "48", 54.9851167, 12.2861222)]}
hus = collections.defaultdict(list); navne = {(r[0], r[1]) for l in REF.values() for r in l}; veje = []
for o in osmium.FileProcessor(sys.argv[1]).with_locations().with_filter(osmium.filter.KeyFilter("addr:street", "highway")):
    t = o.tags
    if o.is_node():
        k = (t.get("addr:street"), t.get("addr:housenumber"))
        if k in navne: hus[k].append(frem(o.location.lon, o.location.lat))
    elif o.is_way() and t.get("highway") in ("motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential") and o.nodes[0].location.valid() and 11 < o.nodes[0].lon < 12.6 and 54.85 < o.nodes[0].lat < 55.6:
        veje.append([frem(n.lon, n.lat) for n in o.nodes if n.location.valid()])
stoerst = 0
for k, l in REF.items():
    for v, nr, la, lo in l:
        p = frem(lo, la); d = min((np.hypot(p[0] - x, p[1] - y) for x, y in hus[(v, nr)]), default=None)
        print("%-12s %-20s %s" % (k, v + " " + nr, "adresse findes ikke i kilden" if d is None else "%.0f m" % d)); stoerst = max(stoerst, d or 0)
print("Største afvigelse mod uafhængige koordinater: %.0f m" % stoerst)
d = kf.fra_html(); (ox, oy), e, (B, H) = d["meta"]["o"], d["meta"]["e"], d["meta"]["wh"]
ls = [shapely.LineString([(x * e + ox, y * e + oy) for x, y in l[3]]) for l in d["linjer"] if l[0] not in (10, 11, 14)]; tr = shapely.STRtree(ls)
komm = shapely.union_all([shapely.Polygon([(x * e + ox, y * e + oy) for x, y in f[2][0]]) for f in d["flader"] if f[0] == 4]); shapely.prepare(komm)
pts = np.array([p for v in veje for p in v]); pts = shapely.points(pts); pts = pts[komm.contains(pts)]
i, a = tr.query_nearest(pts, return_distance=True, all_matches=False)
print("Kildens vejpunkter: %d. Afstand til pakket vej: median %.2f, 99 %% %.2f, største %.2f m; over 2 m: %d" % (len(pts), np.median(a), np.percentile(a, 99), a.max(), (a > 2).sum()))
if len(sys.argv) > 2:
    q = json.load(open(sys.argv[2])); f = max(np.hypot(*np.subtract(q[1], frem(11, 55.4))), np.hypot(*np.subtract(q[2], frem(12.5, 54.95)))); print("Appens projektion mod PROJ: %.6f m" % f)
g = pyproj.Geod(ellps="GRS80"); m = 0
for lo, la in ((10.95, 54.83), (12.55, 55.55), (12.5, 54.95), (11.05, 55.6)):
    for D in ((.02, 0), (0, .01)):
        A, C = frem(lo, la), frem(lo + D[0], la + D[1]); m = max(m, abs(np.hypot(C[0] - A[0], C[1] - A[1]) / g.inv(lo, la, lo + D[0], la + D[1])[2] - 1))
print("Største målestoksfejl i området: %.4f %%" % (m * 100))
