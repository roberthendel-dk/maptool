#!/usr/bin/env python3
"""Bygger konturerne til miniaturekortet og skriver dem ind i Kortvaerk-Sjaellandske.html.

    python3 tools/byg_minidata.py sti/til/denmark-latest.osm.pbf sti/til/countries-10m.json

Danmark: de 98 kommuner fra OpenStreetMap, forenklet samlet, så fælles grænser bliver ved med at passe.
Nabolande: Natural Earth 1:10 mio. (public domain) i npm-pakken world-atlas ("npm pack world-atlas").
"""
import base64, collections, json, sys
import numpy as np, osmium, pyproj, shapely, shapely.wkb
from shapely import Polygon, box
import kortformat as kf

TOL, ENHED, MIN_OE = 130, 25, 2.5e5       # meter, meter, m2
NAVN = {"Københavns Kommune": "København", "Bornholms Regionskommune": "Bornholm"}
STEDER = ["København", "Aarhus", "Odense", "Aalborg", "Esbjerg", "Næstved", "Slagelse", "Roskilde", "Vordingborg", "Kalundborg", "Holbæk",
          "Helsingør", "Køge", "Sorø", "Faxe", "Nakskov", "Nykøbing Falster", "Rønne", "Korsør", "Haslev", "Ringsted", "Stege", "Præstø", "Skælskør"]
frem = pyproj.Transformer.from_crs(4326, kf.PROJ, always_xy=True).transform
proj = lambda g: shapely.transform(g, lambda c: np.column_stack(frem(c[:, 0], c[:, 1])))


def naboer(sti):
    t = json.load(open(sti)); (sx, sy), (tx, ty) = t["transform"]["scale"], t["transform"]["translate"]
    buer = [np.cumsum(np.array(a), axis=0) * [sx, sy] + [tx, ty] for a in t["arcs"]]
    def ring(r):
        ud = []
        for i in r: b = buer[i] if i >= 0 else buer[~i][::-1]; ud += list(map(tuple, b if not ud else b[1:]))
        return ud
    ud = []
    for g in t["objects"]["countries"]["geometries"]:
        if g["properties"]["name"] not in ("Sweden", "Germany", "Norway", "Poland"): continue
        for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            q = shapely.make_valid(Polygon(ring(p[0]))).intersection(box(5.5, 52.9, 17.5, 59.2))
            if not q.is_empty: ud.append(shapely.segmentize(q, .1))
    return ud


def main():
    pbf, atlas = sys.argv[1:3]; kom, sted = {}, {}; wkb = osmium.geom.WKBFactory()
    for o in osmium.FileProcessor(pbf).with_areas(osmium.filter.TagFilter(("admin_level", "7"))).with_filter(osmium.filter.KeyFilter("admin_level", "place")):
        t = o.tags
        if o.is_area() and t.get("admin_level") == "7" and (t.get("name") or "").lower().endswith("kommune"):
            kom[NAVN.get(t["name"], t["name"].removesuffix(" Kommune"))] = shapely.make_valid(proj(shapely.wkb.loads(wkb.create_multipolygon(o), hex=True)))
        elif o.is_node() and t.get("place") in ("city", "town", "village") and t.get("name") in STEDER:
            k = {"city": 2, "town": 1}.get(t["place"], 0)
            if k >= sted.get(t["name"], (-1,))[0]: sted[t["name"]] = (k, frem(o.location.lon, o.location.lat))
    navne = sorted(kom); print(len(navne), "kommuner,", round(sum(g.area for g in kom.values()) / 1e6), "km2; steder mangler:", set(STEDER) - set(sted))
    if len(navne) != 98: sys.exit("Forventede 98 kommuner: " + ", ".join(navne))
    g = [shapely.union_all([p for p in shapely.get_parts(kom[n]) if p.geom_type == "Polygon" and (p.area > MIN_OE)]) for n in navne]
    g = [shapely.set_precision(p, .01) for p in g]
    simp = list(shapely.coverage_simplify(np.array(g, dtype=object), TOL)); dk = shapely.union_all(simp)
    dk = shapely.union_all([Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > 1e6]) for p in shapely.get_parts(dk)])
    ne = shapely.union_all([shapely.make_valid(proj(p)) for p in naboer(atlas)])
    ne = ne.union(ne.buffer(1500).intersection(dk.buffer(1500))).difference(dk.buffer(1)).simplify(350)    # luk sprækken ved den tysk-danske grænse
    b = dk.bounds; ramme = box(b[0] - 90000, b[1] - 70000, b[2] + 60000, b[3] + 60000); ne = ne.intersection(ramme); o = [round(v) for v in ramme.bounds[:2]]
    q = lambda c: [(round((x - o[0]) / ENHED), round((y - o[1]) / ENHED)) for x, y in c]; flader = []
    def til(k, v, geom, mind):
        for p in shapely.get_parts(geom):
            if p.geom_type != "Polygon" or p.area < mind: continue
            rr = []
            for r in (p.exterior, *p.interiors):
                r = q(r.coords[:-1]); r = [a for a, f in zip(r, r[-1:] + r[:-1]) if a != f]
                if len(r) > 2: rr.append(r)
            if rr: flader.append((k, v, rr))
    til(0, 0, dk, MIN_OE); til(1, 0, ne, 2e6)
    for i, p in enumerate(simp): til(4, i + 1, p, MIN_OE)
    N = ["", *STEDER]
    raa, _ = kf.pak({"meta": {"v": 1, "o": o, "e": ENHED, "wh": [round(ramme.bounds[2] - o[0]), round(ramme.bounds[3] - o[1])], "kommuner": ["", *navne]}, "navne": N, "grupper": [],
                     "steder": [(i + 1, 1, len(STEDER) - i, 0, *q([sted[n][1]])[0]) for i, n in enumerate(STEDER) if n in sted], "linjer": [], "flader": flader})
    b64 = base64.b64encode(raa).decode(); print("Miniaturekort: %.0f kB i HTML," % (len(b64) / 1000), collections.Counter(f[0] for f in flader))
    if len(b64) > 3e5: sys.exit("Over målet på 300 kB")
    html = kf.HTML.read_text("utf-8")
    if not kf.MINI_RE.search(html): html = html.replace('<script id="kortdata"', '<script id="minidata" type="text/plain"></script>\n<script id="kortdata"', 1)
    kf.HTML.write_text(kf.MINI_RE.sub(lambda m: m[1] + b64 + m[3], html, count=1), "utf-8")


if __name__ == "__main__": main()
