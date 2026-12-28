"""KORTVÆRKs kompakte kortformat (KV1): læs, skriv og find data i HTML-filen.

Formatet er gzip af en række strømme: antal strømme, og for hver strøm længde + bytes.
Alle tal er varints (7 bit pr. byte); tal med fortegn er zigzag-kodet.
Koordinater er heltal a meta["e"] meter i projektionen nedenfor, forskudt med meta["o"], og delta-kodet.
JavaScript-udgaven af samme format ligger i Kortvaerk-Sjaellandske.html (afkod/indkod).

Kør "python3 tools/kortformat.py ud.geojson" for at pakke databasen i HTML-filen ud som GeoJSON.
"""
import base64, gzip, json, re, sys
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "Kortvaerk-Sjaellandske.html"
# Lokal transversal Mercator midt i området: nord er op, og målestoksfejlen er under 0,01 %.
PROJ = "+proj=tmerc +lat_0=55.2 +lon_0=11.75 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
STROEMME = ["meta", "navne", "gruppe", "sted", "linje", "lx", "ly", "flade", "fx", "fy"]
VEJKLASSER = ["motorvej", "motortrafikvej", "primaer", "sekundaer", "tertiaer", "mindre vej", "boligvej",
              "navngiven privat vej/gade", "navngiven markvej", "navngiven sti", "jernbane", "vandloeb",
              "motorvejsrampe", "rampe", "kommunegraense"]
FLADEKLASSER = ["land", "skov", "by", "soe", "kommune"]
felt = lambda navn: re.compile(r'(<script id="' + navn + r'" type="text/plain">)(.*?)(</script>)', re.S)
DATA_RE, MINI_RE = felt("kortdata"), felt("minidata")


def zz(n): return n * 2 if n >= 0 else -n * 2 - 1
def uz(n): return n >> 1 if not n & 1 else -((n + 1) >> 1)


def varints(tal):
    ud = bytearray()
    for n in tal:
        while n > 127:
            ud.append(n & 127 | 128); n >>= 7
        ud.append(n)
    return bytes(ud)


def laes_varints(b):
    ud, n, s = [], 0, 0
    for c in b:
        n |= (c & 127) << s
        if c > 127: s += 7
        else: ud.append(n); n = s = 0
    return ud


def _punkter(ringe):
    xs, ys, px, py = [], [], 0, 0
    for r in ringe:
        sx, sy = px, py
        for i, (x, y) in enumerate(r):
            xs.append(zz(x - px)); ys.append(zz(y - py)); px, py = x, y
        px, py = r[0]
    return varints(xs), varints(ys)


def _laes_punkter(antal, xs, ys):
    ud, i, px, py = [], 0, 0, 0
    for n in antal:
        r = []
        for _ in range(n):
            px += uz(xs[i]); py += uz(ys[i]); i += 1; r.append((px, py))
        px, py = r[0]; ud.append(r)
    return ud


def pak(d):
    """d: meta, navne[], grupper[(navn,sted,kommune)], steder[(navn,type,rang,kommune,x,y)],
    linjer[(klasse,gruppe,nummer,[(x,y)])], flader[(klasse,vaerdi,[ring,...])]"""
    lx, ly = _punkter([l[3] for l in d["linjer"]])
    fx, fy = _punkter([r for f in d["flader"] for r in f[2]])
    g = d["grupper"]; s = d["steder"]; l = d["linjer"]; f = d["flader"]
    st = [json.dumps(d["meta"], ensure_ascii=False, separators=(",", ":")).encode(),
          "\n".join(d["navne"]).encode(),
          varints([v[k] for k in range(3) for v in g]),
          varints([v[k] for k in range(6) for v in s]),
          varints([l_[0] for l_ in l] + [zz(b[1] - a[1]) for a, b in zip([(0, 0)] + l, l)] + [l_[2] for l_ in l] + [len(l_[3]) for l_ in l]),
          lx, ly,
          varints([v for x in f for v in (x[0], x[1], len(x[2]), *map(len, x[2]))]), fx, fy]
    return gzip.compress(varints([len(st)]) + b"".join(varints([len(b)]) + b for b in st), 9, mtime=0), dict(zip(STROEMME, st))


def udpak(raa):
    b = gzip.decompress(raa); i = 0
    def et():
        nonlocal i
        n = s = 0
        while True:
            c = b[i]; i += 1; n |= (c & 127) << s; s += 7
            if c < 128: return n
    st = []
    for _ in range(et()):
        n = et(); st.append(b[i:i + n]); i += n
    d = {"meta": json.loads(st[0]), "navne": st[1].decode().split("\n")}
    kol = lambda v, k: list(zip(*[v[j * (len(v) // k):(j + 1) * (len(v) // k)] for j in range(k)]))
    d["grupper"] = kol(laes_varints(st[2]), 3); d["steder"] = kol(laes_varints(st[3]), 6)
    q = kol(laes_varints(st[4]), 4)
    pts = _laes_punkter([r[3] for r in q], laes_varints(st[5]), laes_varints(st[6]))
    d["linjer"] = []; g = 0
    for (k, dg, nr, _), p in zip(q, pts):
        g += uz(dg); d["linjer"].append((k, g, nr, p))
    v = laes_varints(st[7]); j = 0; h = []; ant = []
    while j < len(v):
        k, val, n = v[j:j + 3]; ant += v[j + 3:j + 3 + n]; h.append((k, val, n)); j += 3 + n
    ringe = iter(_laes_punkter(ant, laes_varints(st[8]), laes_varints(st[9])))
    d["flader"] = [(k, val, [next(ringe) for _ in range(n)]) for k, val, n in h]
    return d


def fra_html(sti=HTML): return udpak(base64.b64decode(DATA_RE.search(Path(sti).read_text("utf-8"))[2]))


if __name__ == "__main__":
    from pyproj import Transformer
    d = fra_html(); ox, oy = d["meta"]["o"]; e = d["meta"]["e"]; N = d["navne"]
    til = Transformer.from_crs(PROJ, 4326, always_xy=True).transform
    ko = lambda r: [[round(c, 6) for c in til(x * e + ox, y * e + oy)] for x, y in r]
    F = []
    for k, g, nr, p in d["linjer"]:
        F.append({"type": "Feature", "properties": {"klasse": VEJKLASSER[k], "navn": N[d["grupper"][g - 1][0]] if g else None, "nummer": N[nr] or None},
                  "geometry": {"type": "LineString", "coordinates": ko(p)}})
    for k, v, r in d["flader"]:
        F.append({"type": "Feature", "properties": {"klasse": FLADEKLASSER[k], "kommune": d["meta"]["kommuner"][v] if k == 4 else None},
                  "geometry": {"type": "Polygon", "coordinates": [ko(x + x[:1]) for x in r]}})
    for n, t, rang, kom, x, y in d["steder"]:
        F.append({"type": "Feature", "properties": {"klasse": "sted", "navn": N[n]}, "geometry": {"type": "Point", "coordinates": ko([(x, y)])[0]}})
    Path(sys.argv[1]).write_text(json.dumps({"type": "FeatureCollection", "license": "ODbL 1.0, © OpenStreetMap-bidragydere", "features": F}, ensure_ascii=False), "utf-8")
    print(len(F), "objekter skrevet til", sys.argv[1])
