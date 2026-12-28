#!/usr/bin/env python3
"""Udvælger, forenkler og pakker OpenStreetMap-data til Kort-værksted.

    pip install osmium shapely pyproj numpy
    python3 tools/byg_kortdata.py sti/til/denmark-latest.osm.pbf

Resultatet skrives direkte ind i index.html, og en dækningsrapport
skrives til tools/daekning.json. Selve appen afhænger ikke af scriptet.
Uden filnavn forsøger scriptet at hente filen fra Geofabrik.
"""
import base64, collections, datetime, json, math, sys, urllib.request
from pathlib import Path
import numpy as np, osmium, pyproj, shapely, shapely.wkb
from shapely import STRtree, LineString, Point, Polygon, box
import kortformat as kf

KILDE = "https://download.geofabrik.de/europe/denmark-latest.osm.pbf"
KOMMUNER = {"330": "Slagelse", "340": "Sorø", "370": "Næstved", "320": "Faxe", "390": "Vordingborg"}
KODER = list(KOMMUNER)
GEO = (10.4, 54.5, 13.1, 55.9)          # grov forfiltrering i grader
BRAEMME, KANT, KANT_NORD = 5000, 6500, 14500   # meter. Mod nord er kanten større, så København H kommer med
STATIONSNAVNE = {"Københavns Hovedbanegård": "København H"}
TOL = {"vej": 0.8, "kyst": 2.5, "skov": 4, "soe": 3, "by": 6, "graense": 3}
ENHED = 0.5                             # meter pr. koordinatenhed
KL = {"motorway": 0, "trunk": 1, "primary": 2, "secondary": 3, "tertiary": 4, "unclassified": 5, "road": 5,
      "residential": 6, "living_street": 6, "service": 7, "pedestrian": 7, "busway": 7, "track": 8,
      "path": 9, "footway": 9, "cycleway": 9, "bridleway": 9, "steps": 9,
      "motorway_link": 12, "trunk_link": 13, "primary_link": 13, "secondary_link": 13, "tertiary_link": 13}
SMAA = {"driveway", "parking_aisle", "drive-through", "emergency_access", "parking", "slipway"}
STEDTYPER = {"city": 0, "town": 1, "village": 2, "hamlet": 3, "suburb": 4, "island": 5, "vand": 6, "station": 7}

frem = pyproj.Transformer.from_crs(4326, kf.PROJ, always_xy=True).transform
transform = lambda f, g: shapely.transform(g, lambda c: np.column_stack(f(c[:, 0], c[:, 1])))
log = lambda *a: print(*a, flush=True)


def laes(pbf):
    veje, kyst, steder, flader, kommuner, stationer = [], [], [], collections.defaultdict(list), {}, []
    wkb = osmium.geom.WKBFactory()
    fp = osmium.FileProcessor(pbf).with_areas(osmium.filter.KeyFilter("natural", "landuse", "admin_level", "place")) \
        .with_filter(osmium.filter.KeyFilter("highway", "natural", "landuse", "railway", "waterway", "place", "admin_level"))
    for o in fp:
        t = o.tags
        if o.is_node():
            if t.get("railway") in ("station", "halt") and "name" in t and t.get("station") not in ("subway", "light_rail") and o.location.valid():
                stationer.append((STATIONSNAVNE.get(t["name"], t["name"]), t["railway"] == "station", frem(o.location.lon, o.location.lat)))
            if GEO[0] < o.location.lon < GEO[2] and GEO[1] < o.location.lat < GEO[3] and "name" in t:
                k = t.get("place") or ("vand" if t.get("natural") in ("bay", "strait") else None)
                if k in STEDTYPER: steder.append((k, t["name"], t.get("population"), frem(o.location.lon, o.location.lat), 0))
        elif o.is_way():
            h, r = t.get("highway"), t.get("railway")
            kystl = t.get("natural") == "coastline"
            vand = t.get("waterway") in ("river", "canal", "stream") and "name" in t and t.get("tunnel") in (None, "no")
            if not (h in KL or r in ("rail", "light_rail") or vand or kystl): continue
            n = [(q.ref, q.lon, q.lat) for q in o.nodes if q.location.valid()]
            if len(n) < 2 or not any(GEO[0] < q[1] < GEO[2] and GEO[1] < q[2] < GEO[3] for q in n): continue
            if kystl: kyst.append(n)
            elif h in KL and t.get("area") != "yes": veje.append((KL[h], dict(t), n))
            elif r and t.get("service") is None: veje.append((10, dict(t), n))
            elif vand: veje.append((11, dict(t), n))
        elif o.is_area():
            nat, lu, pl = t.get("natural"), t.get("landuse"), t.get("place")
            k = "skov" if lu == "forest" or nat == "wood" else "soe" if nat == "water" else \
                "by" if lu in ("residential", "industrial", "commercial", "retail") else None
            kom = t.get("admin_level") == "7" and t.get("ref") in KOMMUNER
            navn = "name" in t and (pl in ("island", "city", "town", "village", "hamlet", "suburb") or nat in ("bay", "strait"))
            if not (k or kom or navn): continue
            try: g = shapely.wkb.loads(wkb.create_multipolygon(o), hex=True)
            except RuntimeError: continue
            b = g.bounds
            if b[2] < GEO[0] or b[0] > GEO[2] or b[3] < GEO[1] or b[1] > GEO[3]: continue
            g = shapely.make_valid(transform(frem, g))
            if kom: kommuner[t["ref"]] = g
            if k: flader[k].append(g)
            if k == "soe" and "name" in t and g.area > 2e5: steder.append(("vand", t["name"], None, g.representative_point().coords[0], g.area))
            if navn: steder.append((pl if pl in STEDTYPER else "vand", t["name"], t.get("population"), g.representative_point().coords[0], g.area))
    return veje, kyst, steder, flader, kommuner, stationer


def land_af_kyst(kyst, ramme):
    """Land ligger altid til venstre for kystlinjen i OpenStreetMap."""
    linjer = [LineString(c) for c in kyst]
    net = shapely.unary_union([*linjer, ramme.boundary])
    net = shapely.intersection(net, ramme)
    faces = list(shapely.get_parts(shapely.polygonize([g for g in shapely.get_parts(shapely.node(net)) if g.geom_type == "LineString"])))
    tr = STRtree(faces); stem = collections.Counter()
    for l in linjer:
        c = np.array(l.coords)
        for a, b in list(zip(c, c[1:]))[::3]:
            d = b - a; L = math.hypot(*d)
            if L < 1: continue
            m = (a + b) / 2; nv = np.array([-d[1], d[0]]) / L * .3
            for fortegn in (1, -1):
                p = Point(m + nv * fortegn)
                for i in tr.query(p, "within"): stem[int(i)] += fortegn
    return [f for i, f in enumerate(faces) if stem[i] > 0]


def forenkl_linje(c, faste, tol):
    """Forenkler mellem vejkryds, så veje altid mødes i nøjagtig samme punkt."""
    ud, start = [c[0]], 0
    for i in range(1, len(c)):
        if i == len(c) - 1 or c[i] in faste:
            ud += list(LineString(c[start:i + 1]).simplify(tol, preserve_topology=False).coords)[1:] if i - start > 1 else [c[i]]
            start = i
    return ud


def main():
    pbf = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "raadata/denmark-latest.osm.pbf")
    if not pbf.exists():
        log("Henter", KILDE); pbf.parent.mkdir(exist_ok=True); urllib.request.urlretrieve(KILDE, pbf)
    dato = osmium.io.Reader(str(pbf)).header().get("osmosis_replication_timestamp")[:10]
    veje, kyst, steder, flader, kommuner, stationer = laes(str(pbf))
    if set(kommuner) != set(KOMMUNER): sys.exit("Mangler kommunegrænser for: " + str(set(KOMMUNER) - set(kommuner)))
    log("Læst:", len(veje), "linjer,", len(kyst), "kystlinjer", {k: len(v) for k, v in flader.items()})
    kpoly = [kommuner[k] for k in KODER]; alle = shapely.unary_union(kpoly)
    b = alle.bounds; ramme = box(*(math.floor(b[i] / 100) * 100 + (-KANT if i < 2 else KANT if i == 2 else KANT_NORD) for i in range(4)))
    o = (ramme.bounds[0], ramme.bounds[1]); B, H = ramme.bounds[2] - o[0], ramme.bounds[3] - o[1]
    baelte = alle.simplify(50).buffer(BRAEMME).intersection(ramme)
    for g in (baelte, ramme): shapely.prepare(g)
    for g in kpoly: shapely.prepare(g)
    kommune = lambda p: next((i + 1 for i, g in enumerate(kpoly) if g.contains(p)), 0)
    def fordel(l):
        """Længde i km pr. kommune, også for veje der krydser en kommunegrænse."""
        for i, g in enumerate(kpoly):
            if g.contains(l): return [(i, l.length / 1e3)]
        return [(i, l.intersection(g).length / 1e3) for i, g in enumerate(kpoly) if g.intersects(l)]
    q = lambda c: [(round((x - o[0]) / ENHED), round((y - o[1]) / ENHED)) for x, y in c]

    # ---- Land, skov, by, søer ----
    land = [g for g in land_af_kyst([[frem(x, y) for _, x, y in n] for n in kyst], ramme) if g.area > 1500]
    landu = shapely.unary_union(land); shapely.prepare(landu)
    log("Land: %d flader, %.0f km2" % (len(land), landu.area / 1e6))
    ud_flader = []
    def tilfoej(kl, g, tol, minareal, hul, vaerdi=0):
        for p in shapely.get_parts(g):
            if p.geom_type != "Polygon" or p.area < minareal: continue
            p = Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > hul])
            for p in shapely.get_parts(p.simplify(tol)):
                rr = []
                for r in (p.exterior, *p.interiors):
                    r = q(r.coords[:-1]); r = [a for a, f in zip(r, r[-1:] + r[:-1]) if a != f]
                    if len(r) > 2: rr.append(r)
                    elif not rr: break
                if rr: ud_flader.append((kl, vaerdi, rr))
    tilfoej(0, landu, TOL["kyst"], 1500, 1500)
    for kl, k, tol, mind, hul, luk in ((1, "skov", TOL["skov"], 1e4, 8e3, 6), (2, "by", TOL["by"], 1.5e4, 1.5e4, 20), (3, "soe", TOL["soe"], 2500, 2500, 0)):
        gs = [g for g in flader[k] if g.intersects(ramme) and g.area > 300]
        gs = [g for g in gs if g.area > 1e5 or g.intersects(baelte)]
        u = shapely.unary_union(gs)
        if luk: u = u.buffer(luk, join_style="mitre").buffer(-luk, join_style="mitre")
        u = shapely.make_valid(shapely.intersection(u, ramme))
        if k == "skov": u = u.intersection(landu)
        tilfoej(kl, u, tol, mind, hul)
    forenklet = shapely.coverage_simplify(np.array(kpoly, dtype=object), TOL["graense"])
    for i, g in enumerate(forenklet): tilfoej(4, g, 0, 1500, 1e9, i + 1)
    kystzone = landu.boundary.buffer(25)
    gr = shapely.unary_union([g.boundary for g in kpoly]).difference(kystzone).intersection(landu)
    graenser = [l.simplify(TOL["graense"]) for l in shapely.get_parts(shapely.line_merge(gr)) if l.length > 60]

    # ---- Vejudvalg ----
    stat = [{"foer_antal": 0, "foer_km": 0.0, "efter_antal": 0, "efter_km": 0.0, "pakket_km": 0.0, "udeladt_km": collections.Counter()} for _ in KOMMUNER]
    valgt, reserve, stier = [], [], []
    for kl, t, n in veje:
        c = [frem(x, y) for _, x, y in n]; l = LineString(c)
        if not l.intersects(ramme): continue
        mid = l.interpolate(.5, normalized=True); km = kommune(mid)
        navn = (t.get("name") or t.get("bridge:name") or "").strip(); vej = kl not in (10, 11)
        s = fordel(l) if vej else []
        if vej and km: stat[km - 1]["foer_antal"] += 1
        for i, L in s: stat[i]["foer_km"] += L
        def drop(aarsag):
            for i, L in s: stat[i]["udeladt_km"][aarsag] += L
        inde = km or alle.dwithin(l, 100)     # hele vejen, også når kun en del ligger i kommunerne
        if vej and not inde:
            if kl > 4 and kl < 12 or kl == 13 and not l.intersects(baelte): continue
            if kl in (3, 4) and not l.intersects(baelte): continue
        if kl == 11 and not l.intersects(baelte): continue
        nr = t.get("ref", "") if kl in (0, 1, 2, 3, 4, 12, 13) else ""
        nr = ";".join(sorted({x.strip().replace("E ", "E") for x in nr.split(";") if x.strip()}))
        if kl == 10 and t.get("railway") == "light_rail": nr = "S-bane"     # S-tog og letbane: tegnes, men bruges ikke til togstrækninger
        rec = (kl, navn, nr, [tuple(p) for p in c], km, l)
        if kl in (7, 8, 9):
            if not navn: drop({7: "indkørsler, parkering og adgangsveje uden navn", 8: "mark- og skovveje uden navn", 9: "stier uden navn"}[kl]); continue
            if t.get("service") in SMAA: reserve.append((rec, s)); continue
            if t.get("footway") in ("sidewalk", "crossing") or t.get("cycleway") == "crossing": drop("fortove og stier langs vej med samme navn"); continue
            if kl == 9: stier.append((rec, s)); continue
        elif 4 < kl < 7 and not navn and t.get("access") in ("private", "no"): drop("private veje uden navn"); continue
        valgt.append((rec, s))
    def naer(navn, l, afst, grund, andel=0):
        if navn not in grund: return False
        u = shapely.union_all(grund[navn])
        return l.intersection(u.buffer(afst)).length > andel * l.length if andel else l.dwithin(u, afst)
    grund = collections.defaultdict(list)
    for r, _ in valgt:
        if r[1] and r[0] not in (10, 11): grund[r[1]].append(r[5])
    for r, s in stier:                                  # sti langs vej med samme navn er en dublet
        if naer(r[1], r[5], 40, grund, .8):
            for i, L in s: stat[i]["udeladt_km"]["fortove og stier langs vej med samme navn"] += L
        else: valgt.append((r, s))
    for r, s in reserve:                                # indkørsel beholdes kun, hvis vejnavnet ellers ville mangle
        if naer(r[1], r[5], 400, grund):
            for i, L in s: stat[i]["udeladt_km"]["navngivne indkørsler og parkering"] += L
        else: valgt.append((r, s))
    for r, s in valgt:
        for i, L in s: stat[i]["efter_km"] += L
        if s and r[4]: stat[r[4] - 1]["efter_antal"] += 1
    log("Valgt", len(valgt), "veje/linjer")

    # ---- Samme vejnavn deles i selvstændige veje, når der er langt imellem ----
    pr_navn = collections.defaultdict(list)
    for i, (r, _) in enumerate(valgt):
        if r[1] and r[0] != 10: pr_navn[(r[1], r[0] == 11)].append(i)
    gruppe_af, grupper = {}, []
    for (navn, vand), ix in pr_navn.items():
        gs = [valgt[i][0][5] for i in ix]; tr = STRtree(gs); far = list(range(len(gs)))
        def rod(a):
            while far[a] != a: far[a] = far[far[a]]; a = far[a]
            return a
        for a, g in enumerate(gs):
            for b_ in tr.query(g, "dwithin", 150 if not vand else 600): far[rod(a)] = rod(int(b_))
        saml = collections.defaultdict(list)
        for a in range(len(gs)): saml[rod(a)].append(a)
        for m in saml.values():
            if vand: grupper.append((navn, None, 0, gs[m[0]].centroid))
            else:
                u = shapely.union_all([gs[a] for a in m])
                p = shapely.shortest_line(u, u.centroid).coords[0]; p = Point(p)
                ks = collections.Counter()
                for a in m: ks[valgt[ix[a]][0][4]] += gs[a].length
                grupper.append((navn, p, ks.most_common(1)[0][0], p))
            for a in m: gruppe_af[ix[a]] = len(grupper) - 1

    # ---- Steder ----
    set_, st = {}, []
    for k, navn, bef, p, areal in sorted(steder, key=lambda s: (STEDTYPER[s[0]], -s[4])):
        P_ = Point(p)
        if not P_.within(ramme): continue
        if k in ("village", "hamlet", "suburb") and not baelte.contains(P_): continue
        if k == "island" and areal < 1e5: continue
        if any(P_.distance(x) < 3000 for x in set_.get((navn, k in ("island", "vand")), [])): continue
        set_.setdefault((navn, k in ("island", "vand")), []).append(P_)
        try: n = int(str(bef).replace(".", "").split()[0])
        except ValueError: n = 0
        rang = int(math.log2(max(1, areal / 1e4))) if k in ("island", "vand") else int(math.log2(n) * 2) if n else 0
        st.append((navn, STEDTYPER[k], rang, kommune(P_), P_))
    # Stationer på jernbaner i almindelig drift. Metro, letbane, S-tog alene og veteranbaner er ikke med. Lægges sidst, så andre numre ikke rykker
    spor = shapely.STRtree([LineString([frem(x, y) for _, x, y in n]) for kl, t, n in veje if kl == 10 and t.get("railway") == "rail" and t.get("usage") in ("main", "branch")])
    fundet = {}
    for navn, stor, pkt in sorted(stationer, key=lambda q: not q[1]):
        P_ = Point(pkt)
        if P_.within(ramme) and len(spor.query(P_, "dwithin", 60)) and not any(P_.distance(x) < 2000 for x in fundet.get(navn, [])):
            fundet.setdefault(navn, []).append(P_); st.append((navn, STEDTYPER["station"], 0, kommune(P_), P_))
    log("Steder", collections.Counter(s[1] for s in st))
    beb = [(i, s) for i, s in enumerate(st) if s[1] < 5]; radius = {0: 2500, 1: 1800, 2: 500, 3: 100, 4: 400}
    btr = np.array([[s[4].x, s[4].y, radius[s[1]]] for _, s in beb]); bix = [i for i, _ in beb]; bkom = np.array([s[3] for _, s in beb])
    def sted(p, km):
        d = np.hypot(btr[:, 0] - p.x, btr[:, 1] - p.y) - btr[:, 2] + (bkom != km) * 3000
        return bix[int(d.argmin())] + 1

    # ---- Flet, forenkl og sortér linjer ----
    taeller = collections.Counter()
    for r, _ in valgt: taeller.update(set(r[3]))
    faste = {p for p, n in taeller.items() if n > 1}
    bundt = collections.defaultdict(list)
    for i, (r, _) in enumerate(valgt): bundt[(r[0], gruppe_af.get(i, -1), r[2])].append(r[5])
    linjer, foer, efter = [], 0, 0
    for (kl, g, nr), ls in bundt.items():
        m = shapely.line_merge(shapely.multilinestrings(ls)) if len(ls) > 1 else ls[0]
        for l in shapely.get_parts(m):
            foer += len(l.coords); c = forenkl_linje(list(l.coords), faste, TOL["vej"]); efter += len(c)
            for d in shapely.get_parts(shapely.intersection(LineString(c), ramme)):
                if d.geom_type != "LineString": continue
                p = q(d.coords); p = [p[0]] + [y for x, y in zip(p, p[1:]) if x != y]
                if len(p) > 1: linjer.append((kl, g, nr, p))
    for l in graenser: linjer.append((14, -1, "", q(l.coords)))
    log("Vejpunkter før/efter forenkling:", foer, efter)

    brugt = sorted({l[1] for l in linjer if l[1] >= 0}, key=lambda g: (int(grupper[g][3].x // 4000), int(grupper[g][3].y) * (-1) ** int(grupper[g][3].x // 4000)))
    ny = {g: i + 1 for i, g in enumerate(brugt)}
    navne = [""] + sorted({grupper[g][0] for g in brugt} | {s[0] for s in st} | {l[2] for l in linjer if l[2]}); nix = {n: i for i, n in enumerate(navne)}
    linjer = sorted(((kl, ny.get(g, 0), nix[nr], p) for kl, g, nr, p in linjer), key=lambda l: (l[1], l[0], l[3][0][0] // 6000, l[3][0][1]))
    data = {"meta": {"v": 1, "o": [round(o[0]), round(o[1])], "e": ENHED, "wh": [round(B), round(H)], "dato": dato,
                     "kommuner": ["", *KOMMUNER.values()], "kilde": "© OpenStreetMap-bidragydere"},
            "navne": navne,
            "grupper": [(nix[grupper[g][0]], sted(grupper[g][1], grupper[g][2]) if grupper[g][1] else 0, grupper[g][2]) for g in brugt],
            "steder": [(nix[n], k, r, km, *q([(p.x, p.y)])[0]) for n, k, r, km, p in st],
            "linjer": linjer, "flader": ud_flader}
    raa, dele = kf.pak(data)
    b64 = base64.b64encode(raa).decode()
    if len(b64) > 5e6: sys.exit("Kortdata fylder %.1f MB - over grænsen på 5 MB" % (len(b64) / 1e6))
    log("Strømme (kB):", {k: len(v) // 1000 for k, v in dele.items()})
    log("Pakket %.2f MB, som tekst i HTML %.2f MB" % (len(raa) / 1e6, len(b64) / 1e6))
    log({kf.VEJKLASSER[k]: n for k, n in sorted(collections.Counter(l[0] for l in linjer).items())}, {kf.FLADEKLASSER[k]: n for k, n in collections.Counter(f[0] for f in ud_flader).items()})
    # færdig længde, målt på de pakkede data
    for l in linjer:
        if l[0] in (10, 11, 14): continue
        for i, L in fordel(LineString([(x * ENHED + o[0], y * ENHED + o[1]) for x, y in l[3]])): stat[i]["pakket_km"] += L
    for s in stat:
        s["udeladt_km"] = {k: round(v, 1) for k, v in s["udeladt_km"].most_common()}
        for k in ("foer_km", "efter_km", "pakket_km"): s[k] = round(s[k], 1)
    rap = {"osm_dato": dato, "bygget": str(datetime.date.today()), "kortdata_mb": round(len(b64) / 1e6, 2), "kommuner": dict(zip(KOMMUNER.values(), stat))}
    (Path(__file__).parent / "daekning.json").write_text(json.dumps(rap, ensure_ascii=False, indent=1), "utf-8")
    html = kf.HTML.read_text("utf-8")
    if not kf.DATA_RE.search(html): Path("/tmp/kortdata.b64").write_text(b64); sys.exit("HTML-filen har intet kortdata-felt; gemt i /tmp/kortdata.b64")
    kf.HTML.write_text(kf.DATA_RE.sub(lambda m: m[1] + b64 + m[3], html, count=1), "utf-8")
    log("Skrevet til", kf.HTML.name)


if __name__ == "__main__": main()
