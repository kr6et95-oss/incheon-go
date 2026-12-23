"""걸어 보기 장면 둘레의 동네를 실제 지도(OpenStreetMap)의 길·건물로 이어 만듭니다. (AI 생성 아님, 2026-12-24)

자료: tools/data/harbor_osm.json (OpenStreetMap 기여자, ODbL) — 길·건물·공원·주차장 자리
      tools/data/harbor_dsm.npz  (Copernicus GLO-30 DSM) — 땅 높이와 건물의 어림 높이
      tools/data/town_edge_<장면>.json — 원래 장면 가장자리의 바닥 높이(이어 붙이는 자리의 높이를 맞춤)
지도에 건물 윤곽이 없는 구역은 필지를 나눠 이 동네에 흔한 건물(가게·빌라·단독주택)을 세워요: 자리는 어림이고, 높이는 위성 높이 자료를 따릅니다.
간판은 업종 이름만 써요(실제 상호 아님).
사용: python -B tools/make_town.py <장면> [out.glb]      예) python -B tools/make_town.py dapdong assets/walk/dapdong-town.glb
"""
import json, math, os, sys, time
os.environ.setdefault("FOLIAGE", "1")
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, MultiLineString, box as sbox, shape
from shapely.ops import unary_union, linemerge, polygonize
from shapely.prepared import prep
from shapely.strtree import STRtree
from shapely import set_precision, affinity, union_all
import triangle as TRI
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import townkit as K
from townkit import Town, Sky, V, M, H, Fr, ST, out_n, ring_cw, obb, PL, pack_facades, pack_mesh, shade, tint, cap
from glbkit import Mesh, _write_packed, take_foliage, FOLIAGE, tree_mark, bush_mark
T00 = time.time()
def log(*a): print(f"[{time.time() - T00:6.1f}s]", *a, flush=True)
def polys(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [p for q in getattr(g, "geoms", []) for p in polys(q)]
def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == "LineString": return [g]
    return [p for q in getattr(g, "geoms", []) for p in lines_of(q)]
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ── 항구 자료 ─────────────────────────────────────────────────────────────────
class Harbor:
    def __init__(s):
        s.D = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8")); Z = np.load(os.path.join(HERE, "data", "harbor_dsm.npz")); s.lon0, s.lat0 = float(Z["lon0"]), float(Z["lat0"]); s.dsm = Z["h2"].astype(float) / 2 - 6.0
        f = lambda A, r, g: (lambda P: g([P[r + a:r + a + A.shape[0], r + b:r + b + A.shape[1]] for a in range(-r, r + 1) for b in range(-r, r + 1)]))(np.pad(A, r, mode="edge"))
        s.gnd = f(f(s.dsm, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))
    def val(s, A, x, z):
        u = ((126.618 + np.asarray(x, float) / 88330) - s.lon0) * 3600 - .5; v = (s.lat0 - (37.4755 - np.asarray(z, float) / 110980)) * 3600 - .5
        u = np.clip(u, 0, A.shape[1] - 1.001); v = np.clip(v, 0, A.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); u = u - i; v = v - j
        return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v


# ── 장면 설정 ─────────────────────────────────────────────────────────────────
def cfg_dapdong():
    O = np.array([1031.6, 486.8]); A = np.array([.9933, .1155]); A /= np.linalg.norm(A); B = np.array([-A[1], A[0]]); Y0 = 24.73
    G = lambda u, v: (O[0] + np.asarray(u) * A[0] + np.asarray(v) * B[0], O[1] + np.asarray(u) * A[1] + np.asarray(v) * B[1]); L = lambda x, z: ((np.asarray(x) - O[0]) * A[0] + (np.asarray(z) - O[1]) * A[1], (np.asarray(x) - O[0]) * B[0] + (np.asarray(z) - O[1]) * B[1])
    gp = lambda P: [tuple(float(q) for q in L(*p)) for p in P]
    Q0 = np.array([-125.4, 0.]); DS = np.array([-.3432, .9393]); NE = np.array([.9393, .3432]); es = lambda e, s: tuple(float(q) for q in Q0 + e * NE + s * DS)
    return dict(name="dapdong", seed=1897, movers="dapdong-movers.glb", to_global=G, to_local=L, y0=Y0,
        keep=[(-125.25, -82.0), (64.0, -82.0), (64.0, 62.0), (-88.0, 62.0), (-163.07, 21.5)],
        out=gp([(655, 250), (700, 120), (930, 80), (1190, 80), (1330, 260), (1330, 620), (1240, 760), (960, 790), (700, 690), (640, 560)]),
        walk=gp([(700, 330), (760, 215), (930, 185), (1120, 190), (1215, 300), (1230, 560), (1150, 655), (960, 640), (740, 600), (690, 470)]),
        wide=[dict(line=[(-420, 471), (-358.5, 383), (-291, 293.4), (-240, 217.6), (-206.7, 168), (-183, 131), es(0, 100), es(0, 60), es(0, 20), es(0, -40), es(0, -92), es(0, -130), (-61.5, -173.5), (-47.2, -212.5), (-32.9, -264), (18.4, -363), (65.5, -453)], tol=15, w=20.0, sw=3.6, lanes=6, name="우현로")],
        strips=[[es(-14.25, -91.8), es(-14.25, -58.4), es(-26.5, -58.4), es(-26.5, -91.8)], [es(-14.25, 5.2), es(-14.25, 41.5), es(-26.5, 41.5), es(-26.5, 5.2)]],
        skins=[(es(-28.12, -58.0), es(-28.12, -48.8), 13.4, "rib"), (es(-24.1, -41.0), es(-24.1, -33.8), 7.0, "brick"), (es(-27.1, -33.5), es(-27.1, -18.7), 13.6, "panel"), (es(-23.1, -18.3), es(-23.1, -10.5), 4.9, "stucco"), (es(-23.1, -10.1), es(-23.1, -2.0), 6.4, "brick")],
        market=dict(arc=[[es(-14.8, -45.0), (-137.5, -47.0), (-163.5, -42.9), (-210.2, -34.6), (-224.1, -31.3), (-251.7, -24.7), (-290.6, -14.6)], [es(-14.2, 1.5), (-150.5, -1.9), (-216.9, 9.8), (-306.2, 23.5)], [(-224.1, -31.3), (-216.9, 9.8)]], hw=3.3),
        drive="dapdong-movers.glb", spots={"mk-gate": (-166.0, .6), "mk-green": (-214.0, -33.2), "mk-name": (-220.6, -11.0), "mk-street": (-262.0, 16.6)},
        roadw={"tertiary": (9.5, 2.6, 2), "secondary": (16.5, 3.6, 4), "primary": (21, 4, 6), "residential": (5.6, 0, 1), "service": (3.8, 0, 1), "unclassified": (6.5, 0, 1), "living_street": (5, 0, 1)},
        hints=[(*es(e, s), None) for e in (-9, 0, 9) for s in range(44, 122, 6)] + [(*es(e, s), None) for e in (-9, 0, 9) for s in range(-190, -92, 6)])
CFG = {"dapdong": cfg_dapdong}
name = sys.argv[1]; S = CFG[name](); OUTF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "walk", f"{name}-town.glb"); FAST = os.environ.get("TOWN_FAST") == "1"
HB = Harbor(); D = HB.D; Lp = lambda R: [tuple(float(q) for q in S["to_local"](*p)) for p in R]
KEEP, OUT, WALK = Polygon(S["keep"]), Polygon(S["out"]), Polygon(S["walk"]); R_ = K.Rnd(S["seed"])

# ── 땅 높이: 위성 높이 + 장면 가장자리 높이에 맞춘 고침 ───────────────────────────────────
def gnd0(x, z): X, Z = S["to_global"](x, z); return HB.val(HB.gnd, X, Z) - S["y0"]
E = json.load(open(os.path.join(HERE, "data", f"town_edge_{name}.json"))); ctl = np.array(E["pts"], float)                        # [x, z, 바닥 높이]
from scipy.spatial import cKDTree
b_ = OUT.bounds; GX = np.arange(b_[0] - 20, b_[2] + 24, 4.0); GZ = np.arange(b_[1] - 20, b_[3] + 24, 4.0); XX, ZZ = np.meshgrid(GX, GZ)
dl = ctl[:, 2] - gnd0(ctl[:, 0], ctl[:, 1]); tr = cKDTree(ctl[:, :2]); dd, ii = tr.query(np.stack([XX, ZZ], -1), k=min(16, len(ctl))); w_ = 1 / np.maximum(dd, .6) ** 2.2; COR = (w_ * dl[ii]).sum(-1) / w_.sum(-1) * (1 - sstep(8, 95, dd[..., 0]))
BASE = gnd0(XX, ZZ) + COR
def HF(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); u = np.clip((x - GX[0]) / 4, 0, len(GX) - 1.001); v = np.clip((z - GZ[0]) / 4, 0, len(GZ) - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
    return BASE[j, i] * (1 - u) * (1 - v) + BASE[j, i + 1] * u * (1 - v) + BASE[j + 1, i] * (1 - u) * v + BASE[j + 1, i + 1] * u * v
hf = lambda x, z: float(HF(x, z))
log("edge", len(ctl), "delta", np.round(np.percentile(dl, [0, 25, 50, 75, 100]), 2))

# ── 길 ────────────────────────────────────────────────────────────────────────
WD = [(LineString(w["line"]), w) for w in S["wide"]]
class Road: pass
roads = []
for k, r in D["roads"]:
    ln = LineString(Lp(r))
    if len(r) < 2 or not ln.intersects(OUT.buffer(30)): continue
    kk = k.replace("_link", ""); o = Road(); o.k = kk; o.ln = ln; o.w, o.sw, o.lanes = S["roadw"].get(kk, (5, 0, 1)); o.main = kk in ("tertiary", "secondary", "primary", "trunk"); o.spec = None; o.name = kk
    for wl, w in WD:
        if o.main and all(wl.distance(Point(p)) < w["tol"] for p in ln.coords): o.w, o.sw, o.lanes, o.spec, o.name = w["w"], w["sw"], w["lanes"], w, w["name"]
    if o.spec: continue                                                      # 두 줄로 그려진 넓은 길은 아래에서 한 줄로 다시 놓아요
    roads.append(o)
for w in S["wide"]: o = Road(); o.k = "wide"; o.ln = LineString(w["line"]); o.w, o.sw, o.lanes, o.spec, o.name, o.main = w["w"], w["sw"], w["lanes"], w, w["name"], True; roads.append(o)
def buf(ln, w): return ln.buffer(w, cap_style=2, join_style=1, resolution=4)
mains = [o for o in roads if o.main]; alleys = [o for o in roads if not o.main]
MAINC = unary_union([o.ln.buffer(o.w / 2, resolution=4) for o in mains]); MAINC = MAINC.buffer(4, resolution=4).buffer(-4, resolution=4)                       # 길모퉁이를 둥글게
ALC = unary_union([o.ln.buffer(o.w / 2, resolution=3) for o in alleys]).buffer(1.6, resolution=3).buffer(-1.6, resolution=3)
SIDE = unary_union([o.ln.buffer(o.w / 2 + o.sw, resolution=4) for o in mains]).buffer(2.5, resolution=3).buffer(-2.5, resolution=3).difference(MAINC)
MKT = S.get("market"); ARC = unary_union([LineString(a).buffer(MKT["hw"], cap_style=2, join_style=2) for a in MKT["arc"]]) if MKT else Polygon()
MAINC = MAINC.difference(ARC); ALC = ALC.difference(ARC); FM, FA_, FS_ = MAINC, ALC, SIDE.difference(ALC).difference(ARC)                          # 자르기 전 모양: 원래 장면 안쪽 가게도 길을 알아보게
LAND = OUT.difference(KEEP); MAINC, ALC, SIDE = (g.intersection(LAND) for g in (MAINC, ALC, SIDE)); ALC = ALC.difference(MAINC); SIDE = SIDE.difference(ALC)
CAR = unary_union([MAINC, ALC]); ARCL = ARC.intersection(LAND); SIDE = SIDE.difference(ARC); WAY = unary_union([MAINC, ALC, SIDE, ARCL]).buffer(.01)
log("roads", len(roads), "main", len(mains))
PM, PA, PS = prep(MAINC.buffer(.3)), prep(ALC.buffer(.3)), prep(SIDE.buffer(.3)); QM, QA, QS, QR = prep(FM.buffer(.3)), prep(FA_.buffer(.3)), prep(FS_.buffer(.3)), prep(ARC.buffer(.3))
walkd = lambda p: 0.0 if WALK.contains(p) else WALK.distance(p)

# ── 구역: 공원·학교·주차장·종교 시설 ─────────────────────────────────────────────────────
BLOCKS = LAND.difference(WAY); used = []
areas = []
for k, a in D["areas"]:
    if len(a) < 4: continue
    p = Polygon(Lp(a)).buffer(0)
    if not p.intersects(OUT): continue
    kind = {"park": "park", "garden": "park", "grass": "grass", "grassland": "grass", "meadow": "grass", "parking": "parking", "school": "school", "pitch": "pitch", "playground": "play", "religious": "relig", "wood": "wood", "forest": "wood", "retail": "market"}.get(k)
    if kind: areas.append((["play", "pitch", "parking", "park", "grass", "wood", "relig", "school", "market"].index(kind), kind, p))
areas.sort(key=lambda t: t[0]); taken = Polygon(); zones_a = []; MARKET = unary_union([p for _, k, p in areas if k == "market"])
for _, kind, p in areas:
    if kind == "market": continue
    q = p.intersection(BLOCKS).difference(taken)
    for g in polys(q):
        if g.area > 25: zones_a.append((kind, g))
    taken = taken.union(p.intersection(BLOCKS))
FREE = BLOCKS.difference(taken.buffer(.01)); log("areas", len(zones_a))

# ── 건물(지도) ─────────────────────────────────────────────────────────────────
BL = []; KB = {"apartments": "apt", "school": "school", "kindergarten": "school", "church": "church", "industrial": "ware", "warehouse": "ware", "roof": "roof", "hospital": "public", "public": "public", "townhall": "public", "office": "public", "train_station": "public"}
KP = KEEP.buffer(-1.5); keepb = []
for kind, nm, hh, lv, r in D["buildings"]:
    p = Polygon(Lp(r)).buffer(0)
    if p.geom_type != "Polygon" or not OUT.buffer(-2).contains(p) or p.area < 14: continue
    if KP.intersects(p):
        if not KEEP.contains(p): keepb.append(p)
        continue
    p = p.simplify(.35 if p.area < 400 else .6); c = p.centroid; X, Z = S["to_global"](c.x, c.y); obs = float(HB.val(HB.dsm, X, Z) - HB.val(HB.gnd, X, Z))
    try: h = float(hh)
    except ValueError: h = float(lv) * 3 if lv.isdigit() else obs * 1.15
    k = KB.get(kind) or ("shop" if kind in ("commercial", "retail", "hotel") else None)
    if k is None: k = "public" if nm and any(t in nm for t in ("구의회", "행정복지", "극장", "의료원", "병원", "회관", "도서관", "센터")) else ("shop" if p.area < 900 else "public")
    if any(q[0] == "school" and q[1].contains(c) for q in zones_a): k = "school"
    if "교회" in nm: k = "church"
    BL.append([p, k, max(1, int(round(h / (2.85 if k == "apt" else 3.3)))), nm])
OB = unary_union([b[0] for b in BL] + keepb) if BL else Polygon(); log("osm buildings", len(BL), "at keep edge", len(keepb))

# ── 필지 나누기 ─────────────────────────────────────────────────────────────────
MB = unary_union([o.ln.buffer(o.w / 2 + o.sw + 17) for o in mains]); PMB = prep(MB); PMK = prep(MARKET.buffer(6)) if not MARKET.is_empty else None
lots = []; ROWS = []
if MKT:                                                                      # 아케이드 양쪽: 좁고 깊은 가게 줄
    done = ARC
    for a in MKT["arc"]:
        ln = LineString(a)
        for sd in (-1, 1):
            c = list(ln.coords)
            for p, q in zip(c[:-1], c[1:]):
                p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); t = (q - p) / L; n = np.array([-t[1], t[0]]) * sd; x = .3
                while x < L - 2.6:
                    w = min(R_.u(3.6, 6.2), L - x); w = L - x if L - x - w < 2.8 else w; dp = R_.u(7.5, 11); f = lambda u, v: tuple(p + t * u + n * (MKT["hw"] + v)); g = Polygon([f(x, .02), f(x + w - .06, .02), f(x + w - .06, dp), f(x, dp)]); x += w
                    g = g.intersection(FREE).difference(done.buffer(.05)).difference(OB.buffer(.3)); g = max(polys(g), key=lambda z: z.area) if polys(g) else None
                    if g is None or g.area < 13 or obb(g)[3] < 2.4: continue
                    g = g.simplify(.2); ROWS.append(g); done = done.union(g)
    FREE = FREE.difference(unary_union([g.buffer(.12, join_style=2) for g in ROWS]))
def split(p, zone, depth=0):
    if p.area < 26: return
    c, t, L, W = obb(p); amax = {"main": 250, "market": 95, "res": 165}[zone] * R_.u(.75, 1.3)
    if (p.area <= amax and L < 2.6 * W + 4) or depth > 9 or L < 7.5: lots.append((p, zone)); return
    f = R_.u(.42, .58) if L < 34 else .5; n = np.array([-t[1], t[0]]); o = c + t * (f - .5) * L; far = 400
    h1 = Polygon([tuple(o + n * far), tuple(o - n * far), tuple(o - n * far - t * far), tuple(o + n * far - t * far)])
    for q in polys(p.intersection(h1)) + polys(p.difference(h1)): split(q, zone, depth + 1)
for b in polys(FREE.difference(OB.buffer(.9, join_style=2))):
    b = b.buffer(-.02).buffer(.02)
    for g in polys(b):
        if g.area < 26: continue
        mk = PMK is not None and PMK.contains(g.representative_point()); inner = g.intersection(MB) if not mk else g; zone = "market" if mk else "main"
        if mk: split(g, "market"); continue
        for q in polys(inner): split(q, "main")
        for q in polys(g.difference(MB)): split(q, "res")
log("lots", len(lots))

# ── 건물 세우기 ─────────────────────────────────────────────────────────────────
W = Town(S["seed"]); W.hf = hf; G, GN, DT = W.G, W.GN, W.D; cx_, cz_ = WALK.centroid.x, WALK.centroid.y
def det_of(p):
    d = walkd(p.centroid if hasattr(p, "centroid") else p); return 0 if d < 6 else 1 if d < 32 else 2 if d < 70 else 3
def front_of(poly, market=False):
    r = ring_cw(poly); out = []
    for k in range(len(r)):
        a, b = r[k], r[(k + 1) % len(r)]; nn, t = out_n(a, b); L = math.hypot(*(b - a)); f = 0
        if L > 1.6:
            for q in (.5, .2, .8):
                for d in (.9, 2.2, 3.4):
                    P = Point(*(a + (b - a) * q + nn * d))
                    if QR.contains(P): f = 3
                    elif QS.contains(P) or QM.contains(P): f = max(f, 2)
                    elif QA.contains(P): f = max(f, 1)
                if f: break
        out.append(f)
    return out
def hmm(poly):
    h = HF(np.array(poly.exterior.coords)[:, 0], np.array(poly.exterior.coords)[:, 1]); return float(h.min()), float(h.max())
def base_y(poly, fr, lift):
    r = ring_cw(poly); n = len(r); k = max(range(n), key=lambda k: (fr[k], math.hypot(*(r[(k + 1) % n] - r[k])))); a, b = r[k], r[(k + 1) % n]
    return max(hf(*a), hf(*b)) + lift if fr[k] else hmm(poly)[1] + .05
yards = []; sid = 0
for st in S.get("strips", []):                                               # 원래 장면 안쪽에 새로 세우는 가게 줄(바닥은 원래 장면 것)
    n0 = len(lots); split(Polygon(st), "main"); lots[n0:] = [(q, "strip") for q, _ in lots[n0:]]
for g in ROWS:
    sid += 1; fr = [3 if f == 3 else 0 for f in front_of(g)]; lo, hi = hmm(g); W.building(g, base_y(g, fr, .03), "shop", 2, fr, 17 * sid, det_of(g), lo, zone="market")
for p, k, fl, nm in BL:
    fr = front_of(p, PMK is not None and PMK.contains(p.centroid)); lo, hi = hmm(p); y0 = base_y(p, fr, .16 if max(fr) == 2 else .06); y0 = max(y0, lo + (hi - lo) * .5); fl = min(fl, 25 if k == "apt" else 12); sid += 1
    if k == "shop": fl = int(np.clip(fl, 1, 7)); fl = max(fl, 2) if p.area > 60 else fl
    if k == "school": fl = int(np.clip(fl, 2, 4))
    if k == "public": fl = int(np.clip(fl, 2, 6))
    W.building(p, y0, k, fl, fr, 17 * sid, det_of(p), lo)
def rectish(q):
    """필지에 맞는 네모난 집 자리: 둘러싼 네모를 줄여 필지 안에 들어가게"""
    c, t, L, Wd = obb(q); base = q.minimum_rotated_rectangle
    for s_ in (.98, .92, .86, .8, .72, .64, .55):
        r = affinity.scale(base, s_, s_)
        if q.buffer(.05).contains(r): return r
        o = q.representative_point(); r2 = affinity.translate(r, (o.x - r.centroid.x) * .5, (o.y - r.centroid.y) * .5)
        if q.buffer(.05).contains(r2): return r2
    return None
for q, zone in lots:
    sid += 1; det = det_of(q); fq = front_of(q); acc = max(fq); c = q.centroid; X, Z = S["to_global"](c.x, c.y); obs = float(HB.val(HB.dsm, X, Z) - HB.val(HB.gnd, X, Z)); q_ = q.buffer(-.02)
    if zone in ("main", "market", "strip"):
        b = q.buffer(-(.18 if zone == "market" else .3), join_style=2).simplify(.4); b = max(polys(b), key=lambda g: g.area) if polys(b) else None
        if b is None or b.area < 22 or obb(b)[3] < 3.2: yards.append((q, "conc")); continue
        if len(b.exterior.coords) > 8 or b.area / b.convex_hull.area < .86: b = rectish(q.buffer(-.3, join_style=2)) or b
        fr = front_of(b, zone == "market"); fl = int(np.clip(round(obs * R_.u(.75, 1.3) / 3.2), 2, 6)) if zone != "market" else R_.pick((1, 2, 2, 2, 3)); fl = min(fl, 3) if b.area < 60 else fl
        if max(fr) == 0 and R_.ch(.5): kind = "house"
        else: kind = "shop"
        if R_.ch(.05) and zone == "main" and det > 0: yards.append((q, "lot")); continue
        lo, hi = hmm(b); W.building(b, base_y(b, fr, .16 if max(fr) == 2 else .06), kind, fl, fr, 17 * sid, det, lo); (zone != "strip" and yards.append((q, "conc"))); continue
    r = R_.u(); big = q.area > 105 and acc
    if big and r < .42 or obs > 9 and acc and q.area > 90:
        b = q.buffer(-.8, join_style=2).simplify(.5); b = max(polys(b), key=lambda g: g.area) if polys(b) else None
        if b is not None and (len(b.exterior.coords) > 7 or b.area / max(b.convex_hull.area, 1) < .88): b = rectish(q.buffer(-.7, join_style=2)) or b
        if b is not None and b.area > 55 and obb(b)[3] > 6: fr = front_of(b); lo, hi = hmm(b); W.building(b, base_y(b, fr, .06), "villa", int(np.clip(round(obs * R_.u(.8, 1.3) / 2.8), 3, 5)), fr, 17 * sid, det, lo); yards.append((q, "conc")); continue
    ins = q.buffer(-.75, join_style=2); b = rectish(max(polys(ins), key=lambda g: g.area)) if polys(ins) else None
    if b is None or b.area < 20 or obb(b)[3] < 3.4: yards.append((q, R_.pick(("dirt", "conc", "green")))); (q.area > 30 and det < 2 and R_.ch(.5) and tree_mark(G, q.centroid.x, hf(q.centroid.x, q.centroid.y), q.centroid.y, R_.u(4, 6), R_.pick(("zelkova", "maple", "cherry")))); continue
    if b.area > 70 and acc: b = affinity.scale(b, R_.u(.74, .9), R_.u(.74, .92))                                                      # 마당 자리
    fr = front_of(b); fl = R_.u(); kind = "shack" if fl < .16 else "house2" if fl < .66 and b.area > 42 else "house"; lo, hi = hmm(b); y0 = lo + (hi - lo) * .6 + .1; W.building(b, y0, kind, 1, fr, 17 * sid, det, lo); yards.append((q, R_.pick(("conc", "conc", "dirt", "green"))))
    if det < 2 and acc:                                                       # 담과 대문, 마당 나무
        rr = ring_cw(q.buffer(-.12, join_style=2)) if q.buffer(-.12, join_style=2).geom_type == "Polygon" else None
        if rr is not None and len(rr) < 9:
            fq2 = front_of(Polygon(rr)); gk = max(range(len(rr)), key=lambda k: (fq2[k], math.hypot(*(rr[(k + 1) % len(rr)] - rr[k])))); wc = R_.pick((K.BRICK[1], K.BRICK2[1], M("#b5b1a6", "stucco"), M("#a9a59a", "gtile"), K.STUC[3])); hh = R_.u(1.35, 1.8)
            for k in range(len(rr)):
                if fq2[k] or R_.ch(.35): W.lot_wall([rr[k], rr[(k + 1) % len(rr)]], hf, hh, wc, det, gate=(0, R_.u(.2, .8), 1.7) if k == gk else None, seed=sid)
        for g in polys(q.buffer(-.7).difference(b.buffer(.9))):
            if g.area > 4 and R_.ch(.6): P = g.representative_point(); tree_mark(G, P.x, hf(P.x, P.y), P.y, R_.u(3.2, 5.6), R_.pick(("maple", "cherry", "zelkova", "redmaple"))) if R_.ch(.6) else bush_mark(G, P.x, hf(P.x, P.y), P.y, R_.u(.4, .8), "shrub", 1.0)
log("buildings", W.nb, "facade quads", len(W.F.P), len(W.FN.P), "tris", len(G.i) // 3, len(DT.i) // 3)

# ── 시장 아케이드: 반원 지붕(젖빛 판·흰 갈비)·분홍 기둥·둥근 등·간판 ───────────────────────────────
PN = Mesh()
def arcade(m, a, first):
    from glbkit import tagged
    hw = MKT["hw"]; ys = 6.35; ln = LineString(a); WH_, PK, GT = PL("#eef0ec"), PL("#d98fa5"), PL("#e3e6e2"); pane = tagged(H("#e9efec"), 150); arch = [(hw * math.cos(t), hw * .86 * math.sin(t)) for t in np.linspace(0, math.pi, 10)]
    c = list(ln.coords); tot = 0.
    for k, (p, q) in enumerate(zip(c[:-1], c[1:])):
        p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); t = (q - p) / L; n = np.array([-t[1], t[0]]); fr = Fr(p, t, n); y0, y1 = hf(*p), hf(*q); Y = lambda x: y0 + (y1 - y0) * x / L; nb = max(1, int(round(L / 4.0)))
        for i in range(nb):
            xa, xb = L * i / nb, L * (i + 1) / nb
            for (z0, h0), (z1, h1) in zip(arch[:-1], arch[1:]): PN.quad(fr.p(xa, Y(xa) + ys + h0, z0), fr.p(xb, Y(xb) + ys + h0, z0), fr.p(xb, Y(xb) + ys + h1, z1), fr.p(xa, Y(xa) + ys + h1, z1), pane)
        for i in range(nb + 1):
            x = L * i / nb; yy = Y(x) + ys
            for (z0, h0), (z1, h1) in zip(arch[:-1], arch[1:]):
                r0, r1 = .955, 1.0; f = lambda z, h, r, d: fr.p(x + d, yy + h * r, z * r)
                m.quad(f(z0, h0, r0, .05), f(z1, h1, r0, .05), f(z1, h1, r0, -.05), f(z0, h0, r0, -.05), WH_); m.quad(f(z0, h0, r0, .05), f(z0, h0, r1, .05), f(z1, h1, r1, .05), f(z1, h1, r0, .05), WH_); m.quad(f(z0, h0, r1, -.05), f(z0, h0, r0, -.05), f(z1, h1, r0, -.05), f(z1, h1, r1, -.05), WH_)
            fr.box(m, x - .04, x + .04, yy - .02, yy + .06, -hw, hw, WH_, skip="")
            if i % 2 == 0:
                for sg in (-1, 1): z = sg * (hw - .22); u = fr.uv(x, z); K.cone_(m, u[0], u[1], Y(x) - .2, .12, .12, ys + .1, PK, n=8); K.cone_(m, u[0], u[1], Y(x) - .1, .19, .14, .5, PL("#c97d93"), n=8); W.fences.append([round(u[0], 2), round(u[1], 2), .2, round(Y(x) - 1, 2), round(Y(x) + 4, 2)])
                u = fr.p(x + 1.6, Y(x) + 5.35, 0); K.cone_(m, u[0], u[2], u[1] - .16, .05, .2, .16, PL("#fff4cf"), n=8); K.cone_(m, u[0], u[2], u[1], .2, .05, .16, PL("#fff4cf"), n=8); fr.box(W.D, x + 1.585, x + 1.615, Y(x) + 5.5, yy + .02, -.015, .015, PL("#7d8180")); W.balls.append([round(float(v), 2) for v in u])
        for z, h in ((-hw + .05, 0), (hw - .05, 0), (0, hw * .86 - .1), (-hw * .7, hw * .6), (hw * .7, hw * .6)):                 # 길이 방향 띠·처마 물받이
            A = [fr.p(0, y0 + ys + h - .06, z), fr.p(L, y1 + ys + h - .06, z), fr.p(L, y1 + ys + h + .06, z), fr.p(0, y0 + ys + h + .06, z)]; m.quad(*A, GT)
        for x in np.arange(11 - tot % 22, L - 3, 22.0):                      # 천장에 매단 안내판
            if x < 4: continue
            yy = Y(x) + 4.25; tx = MKT_T[len(W.hang) % len(MKT_T)]; W.hang.append(1); f2 = Fr(fr.uv(x, 0), n, -t); f2.box(W.D, -1.9, 1.9, yy - .36, yy + .36, -.05, .05, PL("#e9e6dc"), skip=""); W.sign(f2, 0, yy, .06, 3.7, .66, tx, ("#1f5fa8", "#ffffff")); W.sign(f2, 0, yy, -.06, 3.7, .66, tx, ("#1f5fa8", "#ffffff"), back=True); [f2.box(W.D, z - .015, z + .015, yy + .36, Y(x) + ys, -.015, .015, PL("#8d9190")) for z in (-1.6, 1.6)]
        tot += L
    return c
def gate_(m, o, t, w, y, txt, sub):
    """시장 정문: 짙은 초록 기둥 둘과 큰 베이지 간판, 흰 불 막대. o = 가운데, t = 간판을 읽는 오른쪽"""
    fr = Fr(o, t); G1 = PL("#2f4a3a")
    for sg in (-1, 1): u = fr.uv(sg * (w / 2 - .3), 0); K.cone_(m, u[0], u[1], y - .3, .24, .24, 5.1, G1, n=10); K.cone_(m, u[0], u[1], y + 4.8, .3, .06, .3, PL("#24392d"), n=10); fr.box(m, sg * (w / 2 - .3) - .34, sg * (w / 2 - .3) + .34, y - .2, y + .45, -.34, .34, PL("#24392d")); W.fences.append([round(u[0], 2), round(u[1], 2), .32, round(y - 1, 2), round(y + 4, 2)])
    fr.box(m, -w / 2, w / 2, y + 4.55, y + 6.9, -.35, .2, PL("#e7dcc4"), skip=""); fr.box(m, -w / 2 - .06, w / 2 + .06, y + 4.35, y + 4.6, -.4, .26, PL("#3b2f28"), skip=""); fr.box(m, -w / 2 - .06, w / 2 + .06, y + 6.9, y + 7.05, -.4, .26, PL("#3b2f28"), skip="")
    W.sign(fr, 0, y + 5.95, .21, w * .86, 1.05, txt, ("#e7dcc4", "#3a2a20")); W.sign(fr, 0, y + 5.0, .21, w * .7, .5, sub, ("#e7dcc4", "#7a5a3a")); W.sign(fr, 0, y + 5.75, -.36, w * .86, 1.2, txt, ("#e7dcc4", "#3a2a20"), back=True)
W.balls, W.hang = [], []; MKT_T = ["신포국제시장", "닭강정 · 만두 · 쫄면", "우현로 나가는 길", "과일 · 채소 · 생선", "신포국제시장", "공갈빵 · 찹쌀떡", "의류 · 신발 · 잡화"]
if MKT:
    for i, a in enumerate(MKT["arc"]): arcade(G, a, i)
    for a, tx, sb in ((MKT["arc"][1], "신포국제시장", "SINPO INTERNATIONAL MARKET"),): p, q = np.array(a[0]), np.array(a[1]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); gate_(G, p + t * .4, np.array([t[1], -t[0]]) * -1 if False else n * 1.0, 2 * MKT["hw"] + .3, hf(*p), tx, sb)
    for a in MKT["arc"][:2]: p, q = np.array(a[-1]), np.array(a[-2]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]); gate_(G, p + t * .3, n, 2 * MKT["hw"] + .3, hf(*p), "신포국제시장", "SINPO INTERNATIONAL MARKET")
    log("arcade", len(ROWS), "shops")
for a, b, h, mt in S.get("skins", []):                                       # 원래 장면 건물의 밋밋한 뒷벽에 창을 달아요
    y = hf(*a); yb = min(hf(*a), hf(*b)); W.F.quad(b, a, yb - .5, y + h - .3, {"rib": M("#5c5450", "rib"), "brick": M("#834a3e", "brick"), "panel": M("#857d78", "panel"), "stucco": M("#e4e3de", "stucco")}[mt], "home", cw=3.1, ch=2.9 if h > 5.5 else h, seed=int(h * 7), sash="white")

# ── 공원·주차장·학교 마당 채우기 ──────────────────────────────────────────────────────
PB = prep(OB.buffer(1.2))
def scatter(poly, step, jitter, fn, inset=1.5):
    p = poly.buffer(-inset)
    if p.is_empty: return
    x0, z0, x1, z1 = p.bounds; pp = prep(p)
    for x in np.arange(x0, x1, step):
        for z in np.arange(z0, z1, step):
            a, b = x + R_.u(-jitter, jitter), z + R_.u(-jitter, jitter)
            if pp.contains(Point(a, b)) and not PB.contains(Point(a, b)): fn(a, b)
def stall_rows(poly, y=.03):
    """주차장: 긴 쪽을 따라 칸과 세워 둔 차"""
    c, t, L, Wd = obb(poly); fr = Fr(c, t); pp = prep(poly.buffer(-.3)); n = max(1, int(Wd // 8.2))
    for j in range(n):
        zc = -Wd / 2 + Wd * (j + .5) / n
        for x in np.arange(-L / 2 + 1.6, L / 2 - 1.4, 2.5):
            q = [fr.uv(x - 1.2, zc - 2.5), fr.uv(x + 1.2, zc - 2.5), fr.uv(x + 1.2, zc + 2.5), fr.uv(x - 1.2, zc + 2.5)]
            if not pp.contains(Polygon(q)) or PB.intersects(Polygon(q)): continue
            for sx in (-1.25, 1.25): a, b = fr.uv(x + sx, zc - 2.5), fr.uv(x + sx, zc + 2.5); strip(a, b, .1, WHITE_)
            if R_.ch(.62): p = fr.uv(x, zc + R_.u(-.3, .3)); W.cars.append([p[0], hf(*p) + .02, p[1], fr.yaw() + math.pi / 2 * R_.pick((-1, 1)) + R_.u(-.03, .03)])
WHITE_ = H("#e6e5de"); YEL = H("#d9a93a")
def strip(a, b, w, col, lift=.028, dash=None, MM=None):
    """바닥에 붙는 띠(차선): a → b"""
    MM = MM or G; a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a)
    if L < .15: return
    t = (b - a) / L; n = np.array([-t[1], t[0]]) * w / 2; segs = [(s, min(L, s + dash[0])) for s in np.arange(0, L, sum(dash))] if dash else [(0, L)]
    for s0, s1 in segs:
        k = max(1, int(math.ceil((s1 - s0) / 5)))
        for j in range(k):
            p, q = a + t * (s0 + (s1 - s0) * j / k), a + t * (s0 + (s1 - s0) * (j + 1) / k); e = [p - n, q - n, q + n, p + n]; yy = HF([x[0] for x in e], [x[1] for x in e]) + lift
            P = [V(x[0], y, x[1]) for x, y in zip(e, yy)]; MM.quad(P[3], P[2], P[1], P[0], col)
for kind, g in zones_a:
    d = det_of(g)
    if kind in ("park", "wood", "relig", "grass"):
        dens = {"park": 8.5, "wood": 5.5, "relig": 11, "grass": 10}[kind]
        scatter(g, dens, dens * .38, lambda x, z: (tree_mark(G, x, hf(x, z), z, R_.u(5, 9), R_.pick(("zelkova", "pine", "cherry", "maple", "ginkgo", "zelkova"))) if R_.ch(.8) else bush_mark(G, x, hf(x, z), z, R_.u(.5, .9), "shrub", .9)), 2.0)
        if kind == "park" and d < 2: scatter(g, 15, 4, lambda x, z: bench(x, z), 2.5)
    elif kind == "parking": stall_rows(g)
    elif kind == "school": scatter(g.boundary.buffer(3.5).intersection(g), 6.5, 1.2, lambda x, z: tree_mark(G, x, hf(x, z), z, R_.u(5, 8.5), R_.pick(("ginkgo", "plane", "zelkova"))), .8)
def bench(x, z):
    yaw = R_.u(0, 6.28); fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); y = hf(x, z); c = PL("#9a6b43"); fr.box(G, -.8, .8, y + .40, y + .46, -.22, .22, c); fr.box(G, -.8, .8, y + .55, y + .85, -.26, -.20, c); [fr.box(G, s_ * .65 - .03, s_ * .65 + .03, y, y + .85 if False else y + .42, -.2, .2, PL("#4a4d4f")) for s_ in (-1, 1)]

# ── 차선·횡단보도 ───────────────────────────────────────────────────────────────
nodes_ = {}
for o in mains:
    for e in (0, -1): nodes_.setdefault(tuple(np.round(o.ln.coords[e], 1)), []).append((o, e))
def merged():
    """이어지는 큰길 토막을 한 줄로(같은 이름·너비끼리)"""
    out = []; by = {}
    for o in mains: by.setdefault((o.name, o.w), []).append(o)
    for k, L in by.items():
        g = linemerge(MultiLineString([o.ln for o in L])) if len(L) > 1 else L[0].ln
        for ln in lines_of(g): out.append((ln, L[0]))
    return out
ML = merged(); JX = []; arms = []                                            # 교차로: 큰길끼리 겹친 자리를 묶고, 둘레를 두른 선이 길을 가로지르는 토막 = 들어오는 길 하나
for i in range(len(ML)):
    for j in range(i + 1, len(ML)):
        g = ML[i][0].buffer(ML[i][1].w / 2, cap_style=2).intersection(ML[j][0].buffer(ML[j][1].w / 2, cap_style=2))
        for p in polys(g):
            if p.area > 30: JX.append(p)
JCL = [p.buffer(-2.5).convex_hull for p in polys(unary_union([p.buffer(2.5) for p in JX]))] if JX else []; JH = []
for J in JCL:
    H_ = J.buffer(2.6, join_style=1); JH.append(H_); c0 = np.array(H_.centroid.coords[0])
    for ln, o in ML:
        X_ = ln.intersection(H_.exterior)
        for P in ([X_] if X_.geom_type == "Point" else [g for g in getattr(X_, "geoms", []) if g.geom_type == "Point"]):
            u = ln.project(P); p = np.array(P.coords[0]); fw, bk = np.array(ln.interpolate(min(ln.length, u + 4)).coords[0]), np.array(ln.interpolate(max(0, u - 4)).coords[0]); n = fw - bk if not H_.contains(Point(fw)) else bk - fw; n = n / (np.linalg.norm(n) + 1e-9); t = np.array([-n[1], n[0]])
            if not MAINC.contains(Point(p + n * 10)) or any(np.linalg.norm(q[5] - p) < 7 for q in arms): continue
            arms.append((p - t * o.w / 2, p + t * o.w / 2, t, n, o.w, p))
JU = unary_union(JH) if JH else Polygon(); JB = JU.buffer(8.5) if not JU.is_empty else JU; zebra = 0
def off(ln, d):
    try: g = ln.parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1) if abs(d) > .01 else ln
    except Exception: return []
    return lines_of(g)
def draw(ln, d, w, col, dash=None):
    for g in off(ln, d):
        for h in lines_of(g.intersection(LAND).difference(JB)):
            c = list(h.coords)
            for a, b in zip(c[:-1], c[1:]): strip(a, b, w, col, dash=dash)
if not FAST:
    for ln, o in ML:
        hw = o.w / 2
        if o.lanes >= 4:
            for d in (-.2, .2): draw(ln, d, .13, YEL)
            n = o.lanes // 2; lw = (hw - .7) / n
            for k in range(1, n): [draw(ln, s_ * lw * k, .12, WHITE_, (3, 5)) for s_ in (-1, 1)]
        else: draw(ln, 0, .13, YEL)
        for s_ in (-1, 1): draw(ln, s_ * (hw - .35), .11, YEL); draw(ln, s_ * (hw - .58), .11, YEL)
    for A, B, t, n, L, _ in arms:                                                # 횡단보도와 정지선
        c0 = (A + B) / 2 + n * .4; k = int((L - .8) // 1.0)
        for q in range(k): u = (q - (k - 1) / 2) * 1.0; a = c0 + t * u; strip(a, a + n * 4.4, .5, WHITE_)
        zebra += 1; rt_ = np.array([n[1], -n[0]]) * -1; rt_ = np.array([-(-n)[1], (-n)[0]]); s_ = c0 + n * 6.6; strip(s_ + rt_ * .35, s_ + rt_ * (L / 2 - .7), .4, WHITE_)
    for io, o in enumerate(alleys):
        if o.w >= 5.4 and WALK.buffer(30).intersects(o.ln):
            oth = unary_union([q.ln.buffer(q.w / 2 + .5) for q in alleys if q is not o and q.ln.distance(o.ln) < 1] + [MAINC.buffer(2)])
            for s_ in (-1, 1):
                for g in off(o.ln, s_ * (o.w / 2 - .3)):
                    for h in lines_of(g.intersection(LAND).difference(oth)):
                        c = list(h.coords); [strip(a, b, .1, WHITE_) for a, b in zip(c[:-1], c[1:]) if WALK.buffer(30).contains(Point(a))]
def road_text(p, t, w, h, txt, fg="#eceae2"):
    """길바닥 글씨: 차가 가는 쪽 t 로 h 만큼 길게"""
    p, t = np.array(p, float), np.array(t, float); t /= np.linalg.norm(t); r = np.array([-t[1], t[0]]); q = [p - r * w / 2 - t * h / 2, p + r * w / 2 - t * h / 2, p + r * w / 2 + t * h / 2, p - r * w / 2 + t * h / 2]
    W.signs.append({"at": [round(float(p[0]), 2), 0, round(float(p[1]), 2)], "yaw": 0, "w": round(w, 2), "h": round(h, 2), "t": txt, "fg": fg, "bg": "#000", "atlas": 1, "road": [[round(float(a[0]), 2), round(hf(*a) + .035, 2), round(float(a[1]), 2)] for a in q], "k": f"road|{txt}|{fg}"})
RL = prep(LAND.buffer(-2)); ntx = 0
if not FAST:
    for o in alleys:                                                          # 골목: 과속 방지턱·'천천히'·맨홀
        L = o.ln.length
        if o.w < 5 or L < 40 or not WALK.contains(o.ln.interpolate(L / 2)): continue
        for u, kd in ((.33, "txt"), (.6, "hump")):
            p = np.array(o.ln.interpolate(L * u).coords[0]); q = np.array(o.ln.interpolate(L * u + .5).coords[0]); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]])
            if not RL.contains(Point(p)) or not PA.contains(Point(p)) or PM.contains(Point(p)): continue
            if kd == "txt" and R_.ch(.6): road_text(p + n * 1.1, -t if R_.ch(.5) else t, 1.7, 3.0, R_.pick(("천천히", "천천히", "30", "서행"))); ntx += 1
            elif kd == "hump" and R_.ch(.5):
                k = 7
                for j in range(k): a = p + n * (-o.w / 2 + .35 + (o.w - .7) * (j + .5) / k); strip(a - t * .9, a + t * .9, (o.w - .7) / k, (YEL if j % 2 else WHITE_), lift=.045)
    for o in alleys + mains:
        for s_ in np.arange(R_.u(6, 20), o.ln.length, 34.0):
            p = np.array(o.ln.interpolate(s_).coords[0]); q = np.array(o.ln.interpolate(min(o.ln.length, s_ + .5)).coords[0]); t = q - p; t /= np.linalg.norm(t) + 1e-9; p = p + np.array([-t[1], t[0]]) * R_.u(-.7, .7)
            if not WALK.contains(Point(p)) or not RL.contains(Point(p)): continue
            y = hf(*p) + .03; b = len(DT.p); DT.p += [V(p[0], y, p[1])] + [V(p[0] + .33 * math.cos(a), hf(p[0] + .33 * math.cos(a), p[1] + .33 * math.sin(a)) + .03, p[1] + .33 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]; DT.c += [PL("#4a4d50")] * 11; [DT.i.extend([b, b + 1 + (i + 1) % 10, b + 1 + i]) for i in range(10)]
log("crosswalks", zebra, "road text", ntx)

# ── 길거리: 가로수·가로등·전봇대·전깃줄·세워 둔 차 ─────────────────────────────────────────
JM = prep(JU.buffer(11)) if not JU.is_empty else None; near_w = prep(WALK.buffer(45)); NOTREE = prep(ALC.buffer(1.6))
def along(ln, step, start=0.):
    s_ = start
    while s_ < ln.length: p = ln.interpolate(s_); q = ln.interpolate(min(ln.length, s_ + .5)); p0 = ln.interpolate(max(0, s_ - .5)); yield s_, np.array([p.x, p.y]), (lambda t: t / (np.linalg.norm(t) + 1e-9))(np.array([q.x - p0.x, q.y - p0.y])); s_ += step
OKW = prep(LAND.buffer(-1.0)); lampn = 0
for ln, o in ML:
    kind = R_.pick(("plane", "ginkgo", "zelkova")) if not o.spec else "plane"
    for side in (-1, 1):
        for i, (s_, p, t) in enumerate(along(ln, 8.0, 3 + side)):
            n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 + .85); P = Point(q)
            if not OKW.contains(P) or not near_w.contains(P) or (JM and JM.contains(P)) or NOTREE.contains(P) or not PS.contains(P): continue
            y = hf(*q) + .15
            if i % 4 == 2: W.street_lamp(q[0], q[1], y, math.atan2(n[1], -n[0])); lampn += 1; continue
            if o.sw >= 2.4 and R_.ch(.86): fr = Fr(q, t); fr.box(G, -.55, .55, y - .02, y + .012, -.55, .55, PL("#5b4a3c")); tree_mark(G, q[0], y, q[1], R_.u(5.2, 7.6), kind)
poles = 0
for o in alleys:
    if o.ln.length < 24 or not o.ln.intersects(WALK.buffer(30)): continue
    side = R_.pick((-1, 1)); prev = None; n_ = max(1, int(round(o.ln.length / 30)))
    for i in range(n_ + 1):
        s_ = min(o.ln.length - 2.2, max(2.2, o.ln.length * i / n_)); p = np.array(o.ln.interpolate(s_).coords[0]); q0 = np.array(o.ln.interpolate(max(0, s_ - .5)).coords[0]); q1 = np.array(o.ln.interpolate(min(o.ln.length, s_ + .5)).coords[0]); t = q1 - q0; t /= np.linalg.norm(t) + 1e-9; n = np.array([-t[1], t[0]]) * side; q = p + n * (o.w / 2 - .28); P = Point(q)
        if not OKW.contains(P) or PM.contains(P) or PS.contains(P) or not WALK.buffer(30).contains(P): prev = None; continue
        y = hf(*q); W.pole(q[0], q[1], y, math.atan2(-n[1], n[0]), lamp=i % 2 == 0); poles += 1; cur = (V(q[0], y, q[1]), n)
        if prev is not None and np.linalg.norm(prev[0] - cur[0]) < 46:
            for h, d, sg in ((9.45, -.85, .35), (9.45, 0, .38), (9.45, .85, .33), (8.75, -.6, .4), (8.75, .6, .42)): W.wire(prev[0] + V(prev[1][0] * d, h, prev[1][1] * d), cur[0] + V(n[0] * d, h, n[1] * d), sg)
            W.wire(prev[0] + V(0, 6.3, 0), cur[0] + V(0, 6.3, 0), .55, .045); W.wire(prev[0] + V(0, 5.95, 0), cur[0] + V(0, 5.95, 0), .62, .03)
        for _ in range(2):                                                    # 집으로 들어가는 줄
            a = R_.u(0, 6.28); L_ = R_.u(5, 10); e = q - n * L_ * abs(math.sin(a)) + t * L_ * math.cos(a) if R_.ch(.5) else q + n * L_ * .6 + t * L_ * math.cos(a) * .6; W.wire(V(q[0], y + 8.6, q[1]), V(e[0], y + R_.u(5.2, 7), e[1]), .25, .014)
        prev = cur
    if o.w >= 5.0:                                                          # 골목에 세워 둔 차
        for s_, p, t in along(o.ln, 6.2, R_.u(2, 8)):
            n = np.array([-t[1], t[0]]) * -side; q = p + n * (o.w / 2 - 1.05); P = Point(q)
            if R_.ch(.24) and OKW.contains(P) and WALK.buffer(12).contains(P) and not PM.contains(P) and not PS.contains(P) and ALC.buffer(-.6).contains(P) and s_ > 7 and s_ < o.ln.length - 7: W.cars.append([q[0], hf(*q) + .02, q[1], math.atan2(-t[1], t[0]) + (math.pi if R_.ch(.5) else 0)])
nc = 0
for x, y, z, yaw in W.cars:
    if walkd(Point(x, z)) < 25 and nc < 130: W.car(x, y, z, yaw); nc += 1
log("lamps", lampn, "poles", poles, "cars", nc, len(W.cars))

# ── 걷는 곳의 끝: 공사 가림대 ─────────────────────────────────────────────────────────
WB = LineString(list(WALK.exterior.coords)); ends = 0
rw = list(WALK.exterior.coords); W.fences += [[round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), -80.0, 80.0] for a, b in zip(rw[:-1], rw[1:])]
for g in lines_of(WB.intersection(unary_union([CAR, SIDE]).buffer(.05))):
    if g.length < 1.5: continue
    n = max(1, int(round(g.length / 2.1))); a, b = np.array(g.coords[0]), np.array(g.coords[-1]); t = (b - a) / (np.linalg.norm(b - a) + 1e-9); ends += 1; ins = np.array([-t[1], t[0]]); ins = ins if WALK.contains(Point((a + b) / 2 + ins * 2)) else -ins
    for i in range(n): p = np.array(g.interpolate(g.length * (i + .5) / n).coords[0]) + ins * .5; W.barricade(p[0], p[1], hf(*p) + (.15 if PS.contains(Point(p)) else 0), math.atan2(-t[1], t[0]), min(1.9, g.length / n - .1))
    for i in range(n + 1): p = np.array(g.interpolate(g.length * i / n).coords[0]) + ins * .9; W.cone(p[0], p[1], hf(*p) + (.15 if PS.contains(Point(p)) else 0))
log("ends", ends)

# ── 산책객 줄 ──────────────────────────────────────────────────────────────────
for ln, o in ML:
    for side in (-1, 1):
        for g in off(ln, side * (o.w / 2 + o.sw * .68)):
            for h in lines_of(g.intersection(WALK.buffer(-6)).difference(KEEP.buffer(2)).difference(CAR.buffer(.6))):
                c = h.simplify(.6).coords
                for a, b in zip(c[:-1], c[1:]):
                    L = math.dist(a, b)
                    if L > 14:
                        for k in range(int(L // 26) or 1): l_ = min(26, L - 1); s0 = k * 26; t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); W.lines.append([round(a[0] + t[0] * s0, 2), round(a[1] + t[1] * s0, 2), round(math.atan2(-t[1], t[0]), 3), round(min(l_, L - s0 - .5), 1)]) if L - s0 > 8 else None
for o in alleys:
    c = o.ln.intersection(WALK.buffer(-5)).difference(KEEP.buffer(1))
    for h in lines_of(c):
        q = h.simplify(.5).coords
        for a, b in zip(q[:-1], q[1:]):
            L = math.dist(a, b)
            if L > 16 and R_.ch(.7): t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); W.lines.append([round(a[0] + t[0] * 3, 2), round(a[1] + t[1] * 3, 2), round(math.atan2(-t[1], t[0]), 3), round(min(30, L - 6), 1)])

# ── 땅판: 구역 경계를 지키며 삼각형으로 나누기 ──────────────────────────────────────────────
Z = []                                                                       # (모양, 종류, 높이, 최대 넓이)
FP = unary_union([Polygon(r).buffer(-.05) for r, _ in W.raster if Polygon(r).is_valid]); PFP = None
def addz(g, kind, lift):
    for p in polys(g):
        if p.area > .6: Z.append((p, kind, lift))
addz(MAINC, "road", 0); addz(ALC, "alley", 0); addz(SIDE, "side", .15); addz(ARCL, "arcade", .03)
for kind, g in zones_a: addz(g, kind, .1 if kind in ("park", "relig", "wood", "grass") else .03)
YD = {}
for q, k in yards: YD.setdefault(k, []).append(q)
rest = FREE
for k, L in YD.items(): u = unary_union([q.buffer(.005) for q in L]).intersection(rest); rest = rest.difference(u); [addz(p, "y_" + k, .1 if p.distance(SIDE) < .1 else .04) for p in polys(u)]
addz(rest, "y_gap", .05)
segs = union_all([p.boundary for p, _, _ in Z] + [WALK.boundary.intersection(LAND)], grid_size=.05); segs = union_all([segs], grid_size=.05)
idx = {}; pts = []; sg = []
def vid(p):
    k = (round(p[0], 6), round(p[1], 6))
    if k not in idx: idx[k] = len(pts); pts.append((p[0], p[1]))
    return idx[k]
for ln in lines_of(segs):
    c = list(ln.coords)
    for a, b in zip(c[:-1], c[1:]):
        L = math.dist(a, b); n = max(1, int(math.ceil(L / (5.0 if walkd(Point(a)) < 20 else 14)))); P = [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]
        for u, v in zip(P[:-1], P[1:]):
            i, j = vid(u), vid(v)
            if i != j: sg.append((i, j))
regs = []
for i, (p, k, l) in enumerate(Z):
    q = p.representative_point(); d = walkd(q); near = d < 25; regs.append([q.x, q.y, i + 1, (9 if k in ("road", "alley", "side") else 14) if near else 60 if d < 80 else 160])
log("pslg", len(pts), len(sg), "zones", len(Z)); T = TRI.triangulate(dict(vertices=np.array(pts), segments=np.array(sg), regions=np.array(regs)), "pAa"); log("tri", len(T["triangles"]))
Vt, It, At = T["vertices"], T["triangles"], T["triangle_attributes"][:, 0].astype(int); cen = Vt[It].mean(1)
# 영역 번호가 새는 곳(아주 가는 틈)은 가운데 점으로 다시 찾아요
stz = STRtree([p for p, _, _ in Z]); bad = np.nonzero(At == 0)[0]
for i in bad:
    P = Point(*cen[i]); c_ = [j for j in stz.query(P) if Z[j][0].contains(P)]; At[i] = c_[0] + 1 if c_ else 0
RP = [Polygon(r).buffer(-.08) for r, _ in W.raster]; rt = STRtree(RP); inb = np.zeros(len(cen), bool)
from shapely import points as _pts
qi = rt.query(_pts(Vt[It].reshape(-1, 2)), predicate="within"); cnt = np.bincount(qi[0], minlength=len(It) * 3).reshape(-1, 3).astype(bool); inb = cnt.all(1)
Yv = HF(Vt[:, 0], Vt[:, 1]); nz = K.Rnd(5)
def nse(x, z, s_): return .5 + .5 * np.sin(x * s_ + 1.3 * np.sin(z * s_ * .7)) * np.sin(z * s_ * 1.1 + 2.0 * np.sin(x * s_ * .45 + 1))
CZ = dict(road=("#7c8085", None), alley=("#83868a", None), arcade=("#c9c4b8", "slab"), side=("#c3beb3", "slab"), park=("#7f9a4a", "turf"), grass=("#86a04e", "turf"), wood=("#6b8440", "turf"), relig=("#7d984a", "turf"), parking=("#7f8286", None), school=("#cbb189", "plain"), pitch=("#6f9a63", "turf"), play=("#b9785a", "stucco"),
          y_conc=("#a8a59c", "stucco"), y_dirt=("#a08a6c", "plain"), y_green=("#84974f", "turf"), y_gap=("#9c9a92", "stucco"), y_lot=("#7f8286", None))
S2 = ["#b7a08f", "#c3beb3", "#b9b2a4"]
Pa, Pn = prep(WALK), None; lift = np.array([0] + [l for _, _, l in Z])
def ground(M_, sel):
    base = len(M_.p); key = {}; 
    for t in sel:
        zi = At[t]
        if zi == 0 or inb[t]: continue
        k = Z[zi - 1][1]; hx, mt = CZ[k]; ids = []
        for v in It[t]:
            kk = (zi, v)
            if kk not in key:
                x, z = Vt[v]; n1 = float(nse(x, z, .11)); n2 = float(nse(x + 40, z, .037)); c = H(hx); f = (.90 + .14 * n1) * (.95 + .1 * n2) if k != "side" else .97 + .05 * n1; c = [min(1, q * f) for q in c]
                key[kk] = len(M_.p); M_.p.append(V(x, Yv[v] + lift[zi], z)); M_.c.append(M(c, mt) if mt else c)
            ids.append(key[kk])
        a, b, c = (M_.p[i] for i in ids); up = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); M_.i += ids if up > 0 else [ids[0], ids[2], ids[1]]
inw = np.array([WALK.buffer(.05).contains(Point(*c)) for c in cen]); GF = Mesh(); ground(GF, np.nonzero(inw)[0]); GO = Mesh(); ground(GO, np.nonzero(~inw)[0])
# 턱(경계석): 높이가 다른 두 구역이 맞닿은 변
ed = {}
for t in range(len(It)):
    if At[t] == 0: continue
    for a, b in ((0, 1), (1, 2), (2, 0)): u, v = It[t][a], It[t][b]; ed.setdefault((min(u, v), max(u, v)), []).append(t)
CB = M("#c9c5ba", "stone"); CB2 = M("#a19e95", "stucco"); nk = 0
for (u, v), L in ed.items():
    if len(L) == 1:
        a = lift[At[L[0]]]; b = a - 2.5                                      # 바깥 가장자리: 아래로 내린 옷자락
        P, Q = Vt[u], Vt[v]; (GF if inw[L[0]] else GO).quad(V(P[0], Yv[u] + a, P[1]), V(Q[0], Yv[v] + a, Q[1]), V(Q[0], Yv[v] + b, Q[1]), V(P[0], Yv[u] + b, P[1]), CB2); continue
    a, b = lift[At[L[0]]], lift[At[L[1]]]
    if abs(a - b) < .025 or (inb[L[0]] and inb[L[1]]): continue
    hi, lo = max(a, b), min(a, b); P, Q = Vt[u], Vt[v]; MM = GF if inw[L[0]] else GO; side = "side" in (Z[At[L[0]] - 1][1], Z[At[L[1]] - 1][1]); MM.quad(V(P[0], Yv[u] + hi, P[1]), V(Q[0], Yv[v] + hi, Q[1]), V(Q[0], Yv[v] + lo - .02, Q[1]), V(P[0], Yv[u] + lo - .02, P[1]), CB if side else CB2); nk += 1
log("ground tris", len(GF.i) // 3, len(GO.i) // 3, "curbs", nk)

# ── 저장 ──────────────────────────────────────────────────────────────────────
def glb_json(fn): f = open(fn, "rb").read(); n = int.from_bytes(f[12:16], "little"); return json.loads(f[20:20 + n])
FOFF = []
if S.get("movers"):                                                          # 원래 장면 끝을 막던 보이지 않는 울타리는 걷어 내요
    ex = glb_json(os.path.join(HERE, "..", "assets", "walk", S["movers"]))["scenes"][0].get("extras", {}); kb = KEEP.exterior; ins_ = S.get("edge_inset", 2.5)
    FOFF = [f[:4] for f in ex.get("fences", []) if len(f) == 6 and all(abs(kb.distance(Point(f[i], f[i + 1])) - ins_) < .12 for i in (0, 2)) and KEEP.contains(Point(f[0], f[1]))]
    log("fences off", len(FOFF))
DRV = {}
if S.get("drive"):                                                           # 큰길을 달리는 차: 새로 이어진 길 끝까지
    seen = {}; ax = LineString(S["wide"][0]["line"][::-1])                       # 북 → 남
    for nd in glb_json(os.path.join(HERE, "..", "assets", "walk", S["drive"]))["nodes"]:
        x = nd.get("extras", {})
        if x.get("kind") == "drive" and x["lane"] not in seen: seen[x["lane"]] = np.array(x["path"], float)
    for ln_, P in seen.items():
        c = P[len(P) // 2]; pr = ax.project(Point(c[0], c[2])); q = np.array(ax.interpolate(pr).coords[0]); q2 = np.array(ax.interpolate(pr + 1).coords[0]); t = q2 - q; e = (np.array([c[0], c[2]]) - q) @ np.array([t[1], -t[0]]); fwd = (P[-1] - P[0])[[0, 2]] @ t > 0; g = ax.parallel_offset(abs(e), "left" if e > 0 else "right", join_style=1); g = g.intersection(OUT.buffer(-3)); g = max(lines_of(g), key=lambda z: z.length); a = np.array(g.coords); a = a if ((a[-1] - a[0]) @ t > 0) == fwd else a[::-1]; g = LineString(a); pts_ = []
        for s_ in np.arange(0, g.length, 6.0):
            p = np.array(g.interpolate(s_).coords[0]); d = np.hypot(P[:, 0] - p[0], P[:, 2] - p[1]); k = int(d.argmin()); ye = P[k, 1]; yh = hf(*p) + .03; w_ = 1.0 if KEEP.contains(Point(p)) else 0.0; pts_.append([round(float(p[0]), 2), round(float(ye * w_ + yh * (1 - w_)), 2), round(float(p[1]), 2)])
        DRV[ln_] = pts_
    log("drive lanes", {k: len(v) for k, v in DRV.items()})
sky = Sky(b_[0] - 5, b_[1] - 5, b_[2] + 5, b_[3] + 5, .6); sky.ground(HF)
for r, top in W.raster: sky.add(r, top)
for r in keepb: pass
if "ring" in E: [sky.add(r, t) for r, t in E["ring"]]
packs, nodes = [], []; tile = 90.0
G2 = take_foliage(G); D2 = take_foliage(DT); GN2 = take_foliage(GN)
n1 = pack_mesh(GF, sky, tile, "town-land", packs, nodes); n2 = pack_mesh(GO, sky, 180, "town-nowalk-land", packs, nodes); n3 = pack_mesh(G2, sky, tile, "town-solid", packs, nodes); n4 = pack_mesh(GN2, sky, 180, "town-nowalk-far", packs, nodes); n5 = pack_mesh(D2, sky, 60, "town-nowalk-fine", packs, nodes); pack_mesh(PN, sky, tile, "town-nowalk-pane", packs, nodes)
n6 = pack_facades(W.F, sky, tile, "town-wall", packs, nodes); n7 = pack_facades(W.FN, sky, 180, "town-nowalk-farwall", packs, nodes)
fol = {k: list(v) for k, v in FOLIAGE.items() if v}; rnd2 = lambda L: [[round(float(q), 2) for q in p] for p in L]
SP = {k: [round(q[0], 2), round(hf(*q) + .04, 2), round(q[1], 2)] for k, q in S.get("spots", {}).items()}
extras = {"fencesOff": FOFF, "spots": SP, "foliage": fol, "signs": W.signs, "fences": [f for f in W.fences], "night": {"glow": {"lamp": W.lamps, "shop": W.shopglow, "ball": W.balls, "red": rnd2(getattr(W, "lamps_red", []))}}, "lines": W.lines, "drive": DRV, "cut": [[round(a, 2), round(b, 2)] for a, b in list(OUT.exterior.coords)[:-1]], "drop": [[round(a, 2), round(b, 2)] for a, b in list(OUT.buffer(-1, join_style=2).exterior.coords)[:-1]]}
_write_packed(OUTF, f"{name} town", packs, nodes, list(range(len(nodes))), extras)
log("tris land", n1, n2, "solid", n3, "far", n4, "fine", n5, "walls", n6, n7, "signs", len(W.signs), "trees", len(fol.get("trees", [])), "size", os.path.getsize(OUTF) // 1024, "KB")
