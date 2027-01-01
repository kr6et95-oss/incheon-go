"""동인천역·배다리 걸어 보기 장면의 움직이는 것(찻길의 차·버스)과 자리 이름, 헌책방 앞 작은 물건을 만듭니다. (AI 생성 아님, 2026-12-27)

건물·길·땅·철길은 make_town.py baedari(+ bd_landmarks.py)가 만들어요. 여기서는 그 땅 높이를 그대로 빌려 와요.
사용: python -B tools/make_walk_baedari.py            → assets/walk/baedari.glb, assets/walk/baedari-movers.glb
"""
import json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); av = sys.argv; sys.argv = ["make_town.py", "baedari"]
src = open(os.path.join(HERE, "make_town.py"), encoding="utf-8").read(); g = {"__file__": os.path.join(HERE, "make_town.py")}; exec(compile(src[:src.index("# ── 장면 설정")], "make_town.py", "exec"), g); sys.argv = av
import bd_landmarks as BD
import dongin_station as DS
from glbkit import Mesh, hexcol, save_parts
from walkkit import car, Rand
HB = g["Harbor"](); HB.detrend(); W = BD.Site(HB, HB.D); H = lambda x, z: float(W.base(x, z)); rnd = Rand(1899); PARTS = []
OUTD = os.environ.get("OUTD") or os.path.join(HERE, "..", "assets", "walk")
def build(fn, *a, **k): m = Mesh(); fn(m, *a, **k); return m
# ── 차: 참외전로 양쪽, 중앙로·금곡로 ─────────────────────────────────────────────
CAR = {n: build(car, k, hexcol(c)) for n, k, c in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "suv", "#3d5a78"), ("taxi", "taxi", "#d98a3a"), ("bus_b", "bus", "#2f6fc0"), ("bus_g", "bus", "#4f9a46"))}
def lane(P, off):
    l = LineString(P); n = max(2, int(l.length / 6)); out = []
    for i in range(n + 1): s = l.length * i / n; p, q = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t); c = l.interpolate(s); x, z = c.x - t[1] * off, c.y + t[0] * off; out.append([round(x, 2), round(H(x, z) + .02, 2), round(z, 2)])
    return out
R1 = [(1168, 30), (1186, 57), (1218, 91), (1259, 128), (1302, 166), (1334, 194), (1366, 213), (1413, 237), (1462, 258), (1483, 269), (1508, 294), (1524, 305), (1548, 333), (1588, 377), (1626, 419), (1656, 450), (1703, 489)]
R2 = [(1703, 489), (1656, 450), (1626, 419), (1588, 377), (1548, 333), (1524, 305), (1506, 274), (1482, 255), (1427, 234), (1391, 215), (1351, 193), (1318, 167), (1245, 102)]
R3 = [(1524, 305), (1567, 293), (1641, 258), (1676, 242)]; R4 = [(1600, 320), (1640, 327), (1665, 324), (1689, 317), (1757, 296), (1814, 279), (1842, 269)]
for li, (P, off, names, spd) in enumerate(((R1, 1.7, ["car_w", "bus_b", "taxi", "car_k", "car_s"], 9.5), (R2, 1.7, ["taxi", "car_s", "bus_b", "car_w", "car_b"], 10.0), (R3, 2.0, ["car_k", "bus_g", "car_w"], 8.5), (R4, 1.6, ["car_s", "car_w"], 6.5), (R4[::-1], 1.6, ["car_b", "taxi"], 6.5))):
    p = lane(P, off)
    for j, nm in enumerate(names): PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(p[0]), 0.0, {"kind": "drive", "path": p, "speed": spd, "phase": (j + .37 * li) / len(names), "lane": li, "half": 5.6 if nm.startswith("bus") else 2.4}))
# ── 자리 이름 ──────────────────────────────────────────────────────────────────
sp = lambda x, z, d=.05: [round(x, 2), round(H(x, z) + d, 2), round(z, 2)]
SPOTS = {"s-station": sp(1183.0, -14.0), "k-station": sp(1199.0, -16.0, .85), "s-book": sp(1612.4, 319.6), "k-book": sp(1622.0, 316.5), "s-school": sp(1846.5, 424.6), "k-school": sp(1866.0, 420.0)}
for n, x, z in (("f-clock", 1199.5, 37.5), ("f-loco", *(round(v, 1) for v in DS.FS.uv(33.5, -87.0))), ("f-old", 1212.0, 20.0), ("f-arch", 1292.0, -45.0), ("f-under", 1583.5, 301.5), ("f-hanbok", 1501.4, 209.5), ("f-road", 1770.0, 300.0), ("f-uturn", 1836.5, 341.0), ("f-gate", 1834.0, 432.0), ("f-shade", 1826.5, 478.5),
                ("n-station", 1190.0, -20.0), ("n-market", 1411.0, 87.7), ("n-books", 1629.0, 321.2), ("n-school", 1841.5, 415.2), ("y-1899", 1203.0, -8.0), ("y-bridge", 1572.0, 306.0), ("y-1917", 1755.0, 297.0), ("y-1919", 1842.0, 392.0), ("y-1950", 1599.6, 315.4), ("y-1973", 1641.0, 323.0),
                ("c-book", 1634.0, 321.8), ("c-book-to", 1834.6, 428.0), ("c-match", 1672.1, 378.0), ("c-match-to", 1739.5, 297.5), ("p-hanmi", 1648.0, 327.2), ("p-bridge", 1548.0, 306.0), ("p-clock", 1194.5, 33.5), ("p-school", 1858.0, 428.0)): SPOTS[n] = sp(x, z)
import bd_rooms as RM, glbkit
from glbkit import save_tile_groups
RS = [RM.museum(H), RM.bookshop(H)]
for r in RS:
    for n, q in r.spots.items(): SPOTS[n] = [round(float(q[0]), 2), round(float(r.y) + .05, 2), round(float(q[1]), 2)]
SPOTS["mus-door"] = sp(*RM.FM.uv(5.8, 4.2)); SPOTS["n-match"] = sp(*RM.FM.uv(10.8, 3.4)); SPOTS["book-door"] = sp(*RM.FA.uv(11.1, 3.2))
ST = DS.station(); RS.append(ST); SPOTS.update(ST.spots)
extras = {"water": -60.0, "minWalkY": -5.5, "hall": DS.BOX, "ground": {"holes": [[[round(float(v), 2) for v in DS.FS.uv(*q)] for q in ((2.45, -7.3), (28.8, -7.3), (28.8, -81.2), (2.45, -81.2))]]}, "spots": SPOTS, "backdrop": "town", "signs": [q for r in RS for q in r.signs], "camCollide": True, "camMax": 14.0, "night": {"glow": {"lamp": [q for r in RS for q in r.glow]}}}
S_, D_, C_ = Mesh(), Mesh(), Mesh()
def join(m, o):
    b = len(m.p); [getattr(m, a).extend(getattr(o, a)) for a in ("p", "c", "n", "uv") if isinstance(getattr(o, a, None), list)]; m.i.extend([i + b for i in o.i])
for r in RS: join(S_, r.S); join(D_, r.D); join(C_, r.C)
def save_all(out):
    groups = [(S_, "baedari-walkin", "1"), (D_, "baedari-nowalk-detail", "0"), (C_, "baedari-nowalk-ceil", "0"), (ST.P, "baedari-nowalk-pane", "0")]; bake = {n: b for _, n, b in groups}; p0 = glbkit._pack
    def tuned(mesh, name): os.environ["GLB_BAKE"] = "0" if os.environ.get("DD_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, 200.0) for m, n, _ in groups if len(m.i)], out, "baedari-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"
save_all(os.path.join(OUTD, "baedari.glb")); save_parts(PARTS, os.path.join(OUTD, "baedari-movers.glb"), "baedari movers", extras); print("spots", SPOTS, "parts", len(PARTS)); print("rooms tris", len(S_.i) // 3, len(D_.i) // 3, len(C_.i) // 3)
