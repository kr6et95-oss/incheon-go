"""차이나타운·자유공원 장면에서 멀리 보이는 풍경(인천항·월미도·영종도·인천대교·원도심)을 실제 자료로 만듭니다.

자료: tools/data/harbor_osm.json  (OpenStreetMap 기여자, ODbL — 해안선·물·건물·길·숲)
      tools/data/harbor_dsm.npz   (Copernicus GLO-30 DSM, © DLR e.V. 2010-2014 · Airbus Defence and Space GmbH 2014-2018)
결과: assets/walk/harbor.glb       (땅·부두벽·건물·배·크레인·먼 산·인천대교, 꼭짓점 색. 알파 0 = 창문을 그릴 벽)
      assets/walk/harbor-map.webp  (땅 무늬. 투명한 곳 = 바다 — 게임의 물결치는 바다가 비쳐요)

먼 곳(5 km 밖)은 보는 각도를 지키면서 가까이 당겨 놓아요: 카메라가 20 km 를 다 그리지 않아도 영종도 산줄기와 인천대교가 제 크기로 보여요.
쓰는 법: python -B tools/make_harbor_view.py
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import LineString, Polygon, Point, box as sbox
from shapely.ops import polygonize, unary_union
from shapely.prepared import prep
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbkit import hexcol, _write_packed
OUT = os.path.join(HERE, "..", "assets", "walk")
D = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8"))
Z = np.load(os.path.join(HERE, "data", "harbor_dsm.npz")); DSM = Z["h2"].astype(float) / 2 - 6.0          # 인천역 앞 = 0
X0, X1, Z0, Z1 = -2720.0, 2320.0, -2320.0, 2620.0                                                        # 가까운 지도 범위
SX0, SX1, SZ0, SZ1 = -160.0, 560.0, -160.0, 380.0                                                        # 걷는 장면 자리
EYE = np.array([330.0, 50.0, 10.0]); SEA = -1.8; rng = np.random.default_rng(1883)
C = hexcol
def mixc(a, b, t): return np.asarray(a) * (1 - t) + np.asarray(b) * t

# ── 땅 높이 ──────────────────────────────────────────────────────────
def gridval(A, x, z):
    u = ((126.618 + np.asarray(x, float) / 88330) - float(Z["lon0"])) * 3600 - .5; v = (float(Z["lat0"]) - (37.4755 - np.asarray(z, float) / 110980)) * 3600 - .5
    u = np.clip(u, 0, A.shape[1] - 1.001); v = np.clip(v, 0, A.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); u = u - i; v = v - j
    return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
def filt(A, r, f):
    P = np.pad(A, r, mode="edge"); return f([P[r + a:r + a + A.shape[0], r + b:r + b + A.shape[1]] for a in range(-r, r + 1) for b in range(-r, r + 1)])
GND = filt(filt(DSM, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))                             # 건물·나무를 걷어 낸 땅
SOFT = filt(DSM, 1, lambda L: np.mean(L, 0))
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ── 바다와 땅 ─────────────────────────────────────────────────────────
B = sbox(X0, Z0, X1, Z1)
land = [p for p in polygonize(unary_union([B.exterior] + [LineString(c).intersection(B.buffer(1)) for c in D["coast"]])) if gridval(DSM, p.representative_point().x, p.representative_point().y) > -3]
water = unary_union([Polygon(w).buffer(0) for w in D["water"] if len(w) > 3 and Polygon(w).buffer(0).area > 1500])
LAND = unary_union(land).difference(water).buffer(0); PL = prep(LAND)
def polys(g): return [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
WOOD = unary_union([Polygon(a).buffer(0) for k, a in D["areas"] if k in ("wood", "forest")]); PW = prep(WOOD)
SCENE = sbox(SX0, SZ0, SX1, SZ1)
# 걷는 장면 가장자리의 땅 높이 (장면 생성 코드의 앞부분만 실행)
src = open(os.path.join(HERE, "make_walk_chinatown.py"), encoding="utf-8").read(); n = src.index("\ndef H1(x, z)"); n = src.index("\n", n + 1)
G = {"__file__": os.path.join(HERE, "make_walk_chinatown.py"), "__name__": "gen"}; argv = sys.argv; sys.argv = ["x", "nul"]
exec(compile(src[:n + 1], "gen", "exec"), G); sys.argv = argv; H1 = G["H1"]
COAST = LAND.boundary
def ground(x, z, near=True):
    h = float(gridval(GND, x, z)); d = COAST.distance(Point(x, z)); h = max(.3, h * float(sstep(0, 90, d)))
    q = math.hypot(x - min(max(x, SX0), SX1), z - min(max(z, SZ0), SZ1))
    if near and q < 150: h = mixc(float(H1(min(max(x, SX0 + .5), SX1 - .5), min(max(z, SZ0 + .5), SZ1 - .5))) - .12, h, float(sstep(0, 150, q)))
    return float(h)

# ── 모형 담기 ─────────────────────────────────────────────────────────
def squeeze(P):
    """5 km 밖은 눈높이에서 본 각도를 지키며 당겨요."""
    P = np.asarray(P, float); v = P - EYE; d = np.hypot(v[..., 0], v[..., 2]); k = np.where(d > 5000, (5000 + (d - 5000) * .1) / np.maximum(d, 1), 1.0); return EYE + v * k[..., None]
class Bag:
    def __init__(s): s.t, s.c, s.w = [], [], []
    def tri(s, a, b, c, col, w=0): s.t.append((a, b, c)); s.c.append(col); s.w.append(w)
    def quad(s, a, b, c, d, col, w=0): s.tri(a, b, c, col, w); s.tri(a, c, d, col, w)
    def ring(s, R, y0, y1, wall, top, w=0, cap=True):
        """바닥 모양 R(반시계 아니어도 됨)을 세워요. w=1 이면 벽에 창문."""
        R = np.asarray(R, float); a2 = np.sum(R[:, 0] * np.roll(R[:, 1], -1) - np.roll(R[:, 0], -1) * R[:, 1]); R = R if a2 > 0 else R[::-1]; n = len(R)
        for k in range(n):
            a, b = R[k], R[(k + 1) % n]; s.quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), wall, w)
        if cap:
            for t in earcut(R): s.tri(*[(R[i][0], y1, R[i][1]) for i in t[::-1]], top)
    def box(s, x, y, z, w, h, d, yaw, col, top=None, win=0):
        co, si = math.cos(yaw), math.sin(yaw); R = [(x + u * co + v * si, z - u * si + v * co) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]; s.ring(R, y, y + h, col, top if top is not None else col, win); return R
    def beam(s, a, b, w, col):
        a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; t /= np.linalg.norm(t) + 1e-9; u = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0)); u = u / np.linalg.norm(u) * w / 2; v = np.cross(u, t); v = v / np.linalg.norm(v) * w / 2
        q = [u + v, u - v, -u - v, -u + v]
        for k in range(4): s.quad(a + q[k], a + q[(k + 1) % 4], b + q[(k + 1) % 4], b + q[k], col)
    def hip(s, R, y, h, col):
        """네모 지붕: 긴 쪽으로 용마루"""
        R = [np.asarray(r) for r in R]; L1, L2 = np.hypot(*(R[1] - R[0])), np.hypot(*(R[2] - R[1])); R = R if L1 >= L2 else R[1:] + R[:1]; m = [(R[0] + R[3]) / 2, (R[1] + R[2]) / 2]; ax = m[1] - m[0]; m = [m[0] + ax * .22, m[1] - ax * .22]
        P = lambda r, yy: (r[0], yy, r[1]); s.quad(P(R[1], y), P(R[0], y), P(m[0], y + h), P(m[1], y + h), col); s.quad(P(R[3], y), P(R[2], y), P(m[1], y + h), P(m[0], y + h), col); s.tri(P(R[0], y), P(R[3], y), P(m[0], y + h), col); s.tri(P(R[2], y), P(R[1], y), P(m[1], y + h), col)
def earcut(R):
    """작은 다각형 삼각형 나누기(귀 자르기). R 은 a2>0 방향."""
    idx = list(range(len(R))); out = []
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 400:
        guard += 1
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]; a, b, c = R[i], R[j], R[l]
            if cr(a, b, c) <= 1e-9: continue
            if any(cr(a, b, R[q]) >= 0 and cr(b, c, R[q]) >= 0 and cr(c, a, R[q]) >= 0 for q in idx if q not in (i, j, l)): continue
            out.append((i, j, l)); idx.pop(k); break
        else: break
    if len(idx) == 3: out.append(tuple(idx))
    return out
def pack(bag, smooth=False):
    T = squeeze(np.asarray(bag.t, float)); K = np.repeat(np.clip(np.asarray(bag.c, float), 0, 1)[:, None], 3, 1) if np.asarray(bag.c).ndim == 2 else np.clip(np.asarray(bag.c, float), 0, 1)
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ok = np.linalg.norm(N, axis=1) > 1e-7; T, K, N, W = T[ok], K[ok], N[ok], np.asarray(bag.w)[ok]; N /= np.linalg.norm(N, axis=1)[:, None]
    P = T.reshape(-1, 3); Nv = np.repeat(N, 3, 0)
    if smooth:
        _, inv = np.unique(np.round(P, 1), axis=0, return_inverse=True); inv = inv.reshape(-1); S = np.zeros((inv.max() + 1, 3)); np.add.at(S, inv, Nv); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; Nv = S[inv]
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; step = (hi - lo).max() / 2 / 32767; Q = np.round((P - c) / step).astype(np.int16)
    Cb = np.concatenate([np.round(K.reshape(-1, 3) ** 2.2 * 255).astype(np.uint8), np.where(np.repeat(W, 3) > 0, 0, 255).astype(np.uint8)[:, None]], 1)
    Nb = np.concatenate([np.round(Nv * 127).astype(np.int8), np.zeros((len(P), 1), np.int8)], 1)
    _, first, inv = np.unique(np.concatenate([Q, Cb, Nb], 1).astype(np.int32), axis=0, return_index=True, return_inverse=True)
    return Q[first], Cb[first], [inv.reshape(-1, 3)], [0], c, float(step), hi - lo, Nb[first]
town, marks, hills, ships, gnd, lod, yard = Bag(), Bag(), Bag(), Bag(), Bag(), Bag(), Bag()

# ── 땅판 (무늬는 harbor-map.webp) ─────────────────────────────────────────
gx = np.arange(X0, X1 + 1, 40.0); gz = np.concatenate([np.arange(Z0, SZ0, 40.0), np.linspace(SZ0, SZ1, 14), np.arange(420.0, Z1 + 1, 40.0)])
hg = {}
def gh(i, j):
    if (i, j) not in hg: hg[i, j] = ground(gx[i], gz[j])
    return hg[i, j]
for i in range(len(gx) - 1):
    for j in range(len(gz) - 1):
        a, b, c, d = gx[i], gx[i + 1], gz[j], gz[j + 1]
        if a >= SX0 - 1 and b <= SX1 + 1 and c >= SZ0 - 1 and d <= SZ1 + 1: continue
        if not PL.intersects(sbox(a, c, b, d)): continue
        q = [(a, gh(i, j), c), (a, gh(i, j + 1), d), (b, gh(i + 1, j + 1), d), (b, gh(i + 1, j), c)]
        gnd.quad(*q, (1, 1, 1))
for p in polys(LAND):                                                                                    # 부두 벽
    for ring in [p.exterior] + list(p.interiors):
        R = np.array(ring.simplify(3).coords)
        for a, b in zip(R[:-1], R[1:]):
            if min(a[0], b[0]) <= X0 + 1 or max(a[0], b[0]) >= X1 - 1 or min(a[1], b[1]) <= Z0 + 1 or max(a[1], b[1]) >= Z1 - 1: continue
            marks.quad((a[0], SEA - .4, a[1]), (b[0], SEA - .4, b[1]), (b[0], .42, b[1]), (a[0], .42, a[1]), C("#8d8c86"))

# ── 땅 무늬 ──────────────────────────────────────────────────────────
W = 2048; H = int(round(W * (Z1 - Z0) / (X1 - X0))); K2 = 2; sc = W * K2 / (X1 - X0)
px = lambda R: [((x - X0) * sc, (z - Z0) * sc) for x, z in R]
hexi = lambda h: tuple(int(h[k:k + 2], 16) for k in (1, 3, 5))
im = Image.new("RGB", (W * K2, H * K2), hexi("#aaa79b")); d = ImageDraw.Draw(im)
AC = {"industrial": "#a3a29c", "harbour": "#a3a29c", "railway": "#938b80", "residential": "#b1a99c", "commercial": "#b3ada2", "retail": "#b3ada2", "grass": "#86a35c", "meadow": "#8ba660", "park": "#7f9d57", "garden": "#7f9d57", "grassland": "#8ba660",
      "farmland": "#8f9a62", "pitch": "#5f9a6a", "playground": "#c08f6a", "parking": "#8e9092", "wood": "#4f7440", "forest": "#4f7440", "scrub": "#6d8a50", "flowerbed": "#b77f94", "military": "#9aa07d", "construction": "#b09a7c", "brownfield": "#ab9c83", "school": "#c5ab86", "beach": "#d6c8a0"}
for k in ("industrial", "harbour", "residential", "commercial", "retail", "construction", "brownfield", "military", "railway", "school", "grass", "meadow", "grassland", "farmland", "park", "garden", "parking", "pitch", "playground", "flowerbed", "scrub", "beach", "wood", "forest"):
    for kk, a in D["areas"]:
        if kk == k: d.polygon(px(a), fill=hexi(AC[k]))
pier = unary_union([Polygon(q) for q in ([(-160, 560), (60, 520), (780, 1050), (900, 1900), (300, 2100), (-1100, 1700), (-1000, 1500), (-100, 1150)], [(-700, -300), (-330, -420), (-60, 320), (-200, 560), (-420, 0)])]).intersection(LAND)
for p in polys(pier): d.polygon(px(p.exterior.coords), fill=hexi("#9d9c97"))
RW = {"trunk": 22, "primary": 20, "secondary": 15, "tertiary": 11, "residential": 7, "unclassified": 8, "living_street": 6, "service": 5}
for pas in (0, 1):
    for k, r in D["roads"]:
        w = RW.get(k.replace("_link", ""), 6); d.line(px(r), fill=hexi("#c9c5b9" if pas == 0 else "#6f7376"), width=int(round((w + (3.5 if pas == 0 else 0)) * sc)), joint="curve")
    if pas:
        for k, r in D["roads"]:
            if k in ("trunk", "primary", "secondary"): d.line(px(r), fill=hexi("#d8b455"), width=1)
for r in D["rail"]: d.line(px(r), fill=hexi("#7d7166"), width=int(4 * sc))
for p in polys(WOOD):                                                                                    # 숲 얼룩
    x0, z0, x1, z1 = p.bounds; pp = prep(p)
    for _ in range(int(p.area / 90)):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if pp.contains(Point(x, z)): u, v = px([(x, z)])[0]; r = rng.uniform(2, 5) * sc; d.ellipse((u - r, v - r, u + r, v + r), fill=hexi(["#45683a", "#5d8549", "#6b9350", "#3f6036"][rng.integers(4)]))
im = im.resize((W, H), Image.LANCZOS); noise = Image.fromarray(rng.normal(128, 16, (H // 2, W // 2)).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
arr = np.asarray(im, float) * (np.asarray(noise, float)[..., None] / 128 * .35 + .65)
al = Image.new("L", (W * K2, H * K2), 0); da = ImageDraw.Draw(al)
for p in polys(LAND):
    da.polygon(px(p.exterior.coords), fill=255)
    for r in p.interiors: da.polygon(px(r.coords), fill=0)
al = np.asarray(al.resize((W, H), Image.LANCZOS))
edge = np.asarray(Image.fromarray(al).filter(ImageFilter.MinFilter(3)), float) / 255
arr = arr * (edge[..., None] * .18 + .82)
Image.fromarray(np.dstack([arr.clip(0, 255).astype(np.uint8), al])).save(os.path.join(OUT, "harbor-map.webp"), quality=80, method=6, exact=True)

# ── 건물 ────────────────────────────────────────────────────────────
OCC = Image.new("L", (W, H), 0); do = ImageDraw.Draw(OCC); s1 = sc / K2; p1 = lambda R: [((x - X0) * s1, (z - Z0) * s1) for x, z in R]
for k, r in D["roads"]: do.line(p1(r), fill=1, width=max(2, int(RW.get(k.replace("_link", ""), 6) * s1 + 1.2)))
for r in D["rail"]: do.line(p1(r), fill=1, width=4)
for k, a in D["areas"]:
    if k in ("wood", "forest", "park", "pitch", "grass", "school", "industrial", "railway", "military", "parking", "harbour"): do.polygon(p1(a), fill=1)
for p in polys(pier): do.polygon(p1(p.exterior.coords), fill=1)
do.rectangle(p1([(SX0 - 3, SZ0 - 3), (SX1 + 3, SZ1 + 3)])[0] + p1([(SX0 - 3, SZ0 - 3), (SX1 + 3, SZ1 + 3)])[1], fill=1)
APT = ["#efeae0", "#e9e4da", "#f2efe8", "#dfe2e0"]; LOW = ["#d9cbb5", "#c9b9a4", "#b98268", "#a9644c", "#e6dfd2", "#cfd2cf", "#bfa58b", "#d7b7a0", "#9fb0b5"]; IND = ["#d7d9d6", "#c3cbd0", "#e3dfd5", "#b9c3c4"]
ROOF_I = ["#4f7fa6", "#7a8b95", "#a9b0ae", "#b7b3a6", "#3f6f95", "#8fa0a4"]; ROOF_L = ["#6c9a76", "#5f8f6b", "#9b9a93", "#8b8b86", "#a7a297", "#7c9f85"]; ROOF_H = ["#a4523f", "#8d4536", "#4d6f93", "#5f6468", "#7a4a3c", "#3f5f7d"]
pick = lambda L: C(L[rng.integers(len(L))])
nb = 0
_rf = os.path.join(HERE, "data", "real_harbor.json"); REAL = os.path.exists(_rf)
if REAL:                                                                                                 # 실제 건물 자료(국토교통부 GIS건물통합정보)로 바꾸고, 지도에만 있는 건물은 남겨요
    from shapely import STRtree
    RB = [b for b in json.load(open(_rf, encoding="utf-8"))["b"]]; RP = [Polygon(b[7]).buffer(0) for b in RB]; RT = STRtree(RP); KD = {"공동주택": "apartments", "공장": "industrial", "창고시설": "warehouse", "위험물저장및처리시설": "industrial", "자동차관련시설": "warehouse"}
    keep_ = [b for b in D["buildings"] if len(b[4]) > 3 and (lambda P: P.is_valid and P.area > 0 and sum(RP[int(i)].intersection(P).area for i in RT.query(P)) < P.area * .15)(Polygon(b[4]).buffer(0))]
    kind_ = lambda b: "industrial" if b[0] not in ("공동주택", "단독주택") and KD.get(b[0]) != "apartments" and KD.get(b[0]) else ("apartments" if b[0] == "공동주택" and b[3] > 5 else "house")
    D["buildings"] = keep_ + [[kind_(b), b[5], str(b[4]) if b[4] > 2.4 else "", str(b[3]) if b[3] else "", [list(q) for q in b[7]] + [list(b[7][0])]] for b in RB]; print("real buildings", len(RB), "osm kept", len(keep_))
for kind, name, hh, lv, R in D["buildings"]:
    P = Polygon(R).buffer(0)
    if P.is_empty or P.geom_type != "Polygon": continue
    c = P.centroid
    if SCENE.buffer(2).intersects(P) or name in ("월미전망대",): continue
    far = math.hypot(c.x - 330, c.y - 10)
    if P.area < ((36 if far < 700 else 60 if far < 1100 else 110 if far < 1700 else 220) if REAL else 60 if far < 900 else 140 if far < 1600 else 260): continue
    g = ground(c.x, c.y); obs = float(gridval(DSM, c.x, c.y)) - float(gridval(GND, c.x, c.y))
    try: h = float(hh)
    except ValueError: h = float(lv) * 3.1 + 1 if lv.isdigit() else float(np.clip(obs * 1.1, 5, 46))
    S = P.simplify(1.2 if far < 900 else 3.0); S = S if S.geom_type == "Polygon" and len(S.exterior.coords) > 3 else P; Q = np.array(S.exterior.coords)[:-1]; y0 = g - 3
    if kind == "storage_tank":
        r = math.sqrt(P.area / math.pi); Q = [(c.x + r * math.cos(t), c.y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]; h = max(h, r * 1.3); town.ring(Q, y0, g + h, C("#e9ebe8"), C("#d4d8d6")); nb += 1; continue
    if kind in ("industrial", "warehouse", "roof") or P.area > 2600 and h < 20:
        town.ring(Q, y0, g + h, pick(IND), pick(ROOF_I)); nb += 1; continue
    apt = kind == "apartments" or h > 32; wall = pick(APT) if apt else C("#b4664c") if rng.random() < .16 else pick(LOW)
    town.ring(Q, y0, g + h, wall, C("#b9bcb6") if apt else pick(ROOF_L), 1); nb += 1
    if apt and far < 1900: town.box(c.x, g + h, c.y, 7, 4, 5, math.atan2(-(Q[1][1] - Q[0][1]), Q[1][0] - Q[0][0]), C("#d9d6cd"))
for e in D["buildings"]: do.polygon(p1(Polygon(e[4]).buffer(2).exterior.coords) if Polygon(e[4]).buffer(2).geom_type == "Polygon" else p1(e[4]), fill=1)
# 지도에 건물이 없는 골목: 길을 따라 낮은 집을 채워요 (자리는 어림, 높이는 위성 높이 자료를 따름)
OA = np.array(OCC); hc = 0
for k, r in D["roads"]:
    if k not in ("residential", "tertiary", "unclassified", "living_street", "secondary", "primary"): continue
    if REAL: break                                                                                       # 실제 자료가 있으면 지어내지 않아요
    L = LineString(r); n = int(L.length / 13)
    for s in range(n):
        p = L.interpolate(s * 13 + 6); q = L.interpolate(min(L.length, s * 13 + 7)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t) + 1e-9; nn = np.array([-t[1], t[0]])
        for side in (-1, 1):
            for row in (0, 1):
                w, dd = rng.uniform(8.5, 12), rng.uniform(8, 11); o = RW[k] / 2 + 2 + dd / 2 + row * 11.5; x, z = p.x + nn[0] * side * o, p.y + nn[1] * side * o; far = math.hypot(x - 330, z - 10)
                if far > 1250 or not (X0 + 20 < x < X1 - 20 and Z0 + 20 < z < Z1 - 20): continue
                u, v = int((x - X0) * s1), int((z - Z0) * s1); m = int(max(w, dd) / 2 * s1 * .85) + 1
                if OA[v - m:v + m + 1, u - m:u + m + 1].any() or not PL.contains(Point(x, z)): continue
                OA[v - m:v + m + 1, u - m:u + m + 1] = 1; g = ground(x, z); obs = float(gridval(DSM, x, z)) - float(gridval(GND, x, z))
                h = float(np.clip(obs * rng.uniform(.7, 1.25), 3.6, 17)); R = town.box(x, g - 3, z, w, h + 3, dd, math.atan2(-t[1], t[0]), C("#b4664c") if rng.random() < .2 else pick(LOW), pick(ROOF_L), 1); hc += 1
                if h < 8 and rng.random() < .62: town.hip([(a[0] + (a[0] - x) * .08, a[1] + (a[1] - z) * .08) for a in R], g + h, 2.2, pick(ROOF_H))
print("buildings", nb, "houses", hc, "tris", len(town.t))

# ── 먼 도시 윤곽: 위성 높이 자료에서 높은 건물만 골라 상자로 ───────────────────────
far_t = []
H_ = DSM - filt(DSM, 3, lambda L: np.min(L, 0))
pk = (H_ > 24) & (H_ >= filt(H_, 1, lambda L: np.max(L, 0)) - .01); J, I = np.nonzero(pk)
xs = ((I + .5) / 3600 + float(Z["lon0"]) - 126.618) * 88330; zs = -((float(Z["lat0"]) - (J + .5) / 3600) - 37.4755) * 110980
for x, z, i, j in zip(xs, zs, I, J):
    if X0 < x < X1 and Z0 < z < Z1: continue
    dd = math.hypot(x - 330, z - 10); hgt = H_[j, i]; base = DSM[j, i] - hgt
    if dd > 14000 or base > 60: continue
    rough = np.std(H_[max(0, j - 2):j + 3, max(0, i - 2):i + 3])
    if base > 25 and rough < 9: continue                                                                # 산비탈
    far_t.append((hgt / dd, x, z, base, hgt))
far_t.sort(reverse=True)
for _, x, z, base, hgt in far_t[:950]:
    town.box(x, base - 4, z, rng.uniform(22, 44), hgt * 1.12 + 4, rng.uniform(14, 18), rng.integers(4) * .4, C(APT[rng.integers(4)]) if hgt < 90 else C("#b8cbd6"), C("#c4c8c4"), 1)
print("skyline", len(far_t), "->", min(950, len(far_t)))

# ── 월미산(나무 덮인 언덕)과 먼 산줄기 ──────────────────────────────────────────
GR = ["#4d7440", "#5b8448", "#456a3b", "#668f4f"]
for p in polys(WOOD):
    if p.area < 20000: continue
    x0, z0, x1, z1 = p.bounds; st = 13.0 if math.hypot(p.centroid.x - 330, p.centroid.y) < 2400 else 28.0; pp = prep(p.buffer(6)); vv = {}; kk = {}
    def V(i, j):
        if (i, j) not in vv:
            x, z = x0 + i * st, z0 + j * st; e = p.exterior.distance(Point(x, z)) if pp.contains(Point(x, z)) else 0; g0 = ground(x, z)
            vv[i, j] = (x + rng.uniform(-4, 4), g0 + float(sstep(0, 22, e)) * max(5.5, float(gridval(SOFT, x, z)) - g0) + (rng.uniform(-2.2, 3) if e > 3 else -1.5), z + rng.uniform(-4, 4)); kk[i, j] = np.array(pick(GR)) * (1 + float(np.clip((vv[i, j][1] - g0 - 9) / 60, -.12, .14)))   # 봉우리 쪽은 밝게, 골은 어둡게
        return vv[i, j]
    for i in range(int((x1 - x0) / st) + 1):
        for j in range(int((z1 - z0) / st) + 1):
            cx, cz = x0 + (i + .5) * st, z0 + (j + .5) * st
            if not pp.contains(Point(cx, cz)) or SCENE.contains(Point(cx, cz)) or not B.contains(Point(cx, cz)): continue
            a, b, c, e = V(i, j), V(i, j + 1), V(i + 1, j + 1), V(i + 1, j); ka, kb, kc, ke = kk[i, j], kk[i, j + 1], kk[i + 1, j + 1], kk[i + 1, j]; hills.tri(a, b, c, np.array([ka, kb, kc])); hills.tri(a, c, e, np.array([ka, kc, ke]))
print("wood tris", len(hills.t))
def wide(R0, R1, st):
    n = int(R1 / st); xs = np.arange(-n, n + 1) * st + 330; zs = np.arange(-n, n + 1) * st
    XX, ZZ = np.meshgrid(xs, zs); inside = (126.618 + XX / 88330 > 126.365) & (126.618 + XX / 88330 < 126.795) & (37.4755 - ZZ / 110980 > 37.335) & (37.4755 - ZZ / 110980 < 37.595)
    E = np.where(inside, gridval(SOFT, XX, ZZ), -6.); lnd = E > -4.6; Y = np.where(lnd, np.maximum(E, .5), SEA - 1.2)
    R = np.hypot(XX - 330, ZZ)
    for j in range(2 * n):
        for i in range(2 * n):
            r = R[j, i]
            if r < R0 - st or r > R1: continue
            cx, cz = xs[i] + st / 2, zs[j] + st / 2
            if X0 < cx < X1 and Z0 < cz < Z1: continue
            if not (lnd[j, i] or lnd[j + 1, i] or lnd[j, i + 1] or lnd[j + 1, i + 1]): continue
            q = [(xs[i + a], Y[j + b, i + a], zs[j + b]) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))]; k4 = [mixc(C("#a7a898"), C("#5b7f52"), float(sstep(14, 45, v[1]))) for v in q]
            hills.tri(q[0], q[1], q[2], np.array(k4[:3])); hills.tri(q[0], q[2], q[3], np.array([k4[0], k4[2], k4[3]]))
wide(0, 7000, 175); n1 = len(hills.t); wide(7000, 16500, 420); print("wide", n1, len(hills.t))

# ── 눈에 띄는 것들 ─────────────────────────────────────────────────────
WH, RD, GN, ST = C("#eceeec"), C("#c5412f"), C("#3f9277"), C("#8b979c")
# 월미전망대: 월미산 꼭대기의 유리 전망대
tx, tz = -1127.0, 656.0; ty = ground(tx, tz) + max(4., float(gridval(SOFT, tx, tz)) - ground(tx, tz)) - 6
for a in np.linspace(0, 2 * np.pi, 7)[:-1]: marks.beam((tx + 5 * math.cos(a), ty, tz + 5 * math.sin(a)), (tx + 5 * math.cos(a), ty + 21, tz + 5 * math.sin(a)), .9, WH)
marks.ring([(tx + 3 * math.cos(a), tz + 3 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], ty, ty + 24, C("#9fb7bd"), WH)
for y, r, h in ((15, 10, 4.4), (21, 8, 3.6)): marks.ring([(tx + r * math.cos(a), tz + r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)[:-1]], ty + y, ty + y + h, C("#6f979f"), WH)
def luff(x, z, yaw, s=1.0, col=GN):
    """부두의 초록 지브 크레인: 문틀 다리 + 기둥 + 비스듬한 팔"""
    g = .4; co, si = math.cos(yaw), math.sin(yaw); P = lambda u, y, v: (x + (u * co + v * si) * s, g + y * s, z + (-u * si + v * co) * s)
    for u in (-5, 5):
        for v in (-5, 5): marks.beam(P(u, 0, v), P(u * .55, 14, v * .55), 1.3 * s, col)
    for v in (-5, 5): marks.beam(P(-5, 5, v), P(5, 5, v), .8 * s, col)
    marks.box(*P(0, 14, 0), 9 * s, 6 * s, 8 * s, yaw, col); marks.box(*P(0, 20, 0), 4.5 * s, 14 * s, 4.5 * s, yaw, col); marks.box(*P(3, 15, 5), 3 * s, 3 * s, 3 * s, yaw, WH)
    tip = P(30, 45, 0); marks.beam(P(3, 19, 2), tip, 1.3 * s, col); marks.beam(P(3, 19, -2), tip, 1.3 * s, col); marks.beam(P(0, 34, 0), P(13, 36, 0), .8 * s, col); marks.beam(P(13, 36, 0), tip, .7 * s, col); marks.beam(P(0, 34, 0), P(-8, 24, 0), 1.6 * s, col); marks.box(*P(-8, 20, 0), 4 * s, 5 * s, 5 * s, yaw, ST); marks.beam(tip, P(30, 20, 0), .35 * s, ST)
def gantry(x, z, yaw, s=1.0):
    """남항 컨테이너 크레인: 붉고 흰 다리와 바다로 내민 붐"""
    g = .4; co, si = math.cos(yaw), math.sin(yaw); P = lambda u, y, v: (x + (u * co + v * si) * s, g + y * s, z + (-u * si + v * co) * s)
    for u in (-9, 9):
        for v, c in ((-8, RD), (8, WH)): marks.beam(P(u, 0, v), P(u, 44, v), 1.8 * s, c)
        marks.beam(P(u, 14, -8), P(u, 14, 8), 1.4 * s, RD); marks.beam(P(u, 44, -8), P(u, 44, 8), 1.6 * s, RD)
    for u in (-5, 5): marks.beam(P(u, 45, 22), P(u, 45, -48), 1.7 * s, RD)
    marks.beam(P(-9, 44, 0), P(9, 44, 0), 1.6 * s, RD)
    for u in (-4, 4): marks.beam(P(u, 44, -4), P(0, 64, 0), 1.2 * s, WH); marks.beam(P(0, 64, 0), P(u, 45, -44), .7 * s, RD); marks.beam(P(0, 64, 0), P(u, 45, 20), .7 * s, RD)
    marks.box(*P(0, 46, 12), 9 * s, 6 * s, 11 * s, yaw, WH)
quay = lambda a, b, t, off: (np.array(a) * (1 - t) + np.array(b) * t + off)
for x, z, yw, s in ((-262, 270, 2.8, 1), (-206, 420, 2.8, 1), (-40, 585, 4.2, .95), (175, 690, 4.2, .95), (-560, -170, .2, .9), (-880, 90, -.2, .9), (-100, 835, 1.2, .95), (330, 1035, 1.2, .95)):
    luff(x, z, yw, s)
for k in range(5): gantry(-1180 + k * 95, 2330 + k * 22, math.pi * .03, 1.05)
for k in range(4): gantry(-330 + k * 120, 1290 + k * 62, -.46, .8)
# 컨테이너 더미
CT = ["#2f6f9f", "#b5432f", "#d8d3c6", "#3f8a5f", "#c98a2e", "#7d8790"]
for x0, z0, yw, nx, nz in ((-150, 1250, -.46, 16, 5), (330, 1480, -.46, 14, 5), (-700, 1560, -.46, 18, 6), (-1080, 2230, .03, 20, 6), (560, 880, -.46, 8, 4)):
    for i in range(nx):
        for j in range(nz):
            x = x0 + i * 14 * math.cos(yw) + j * 8 * math.sin(yw); z = z0 - i * 14 * math.sin(yw) + j * 8 * math.cos(yw)
            if rng.random() < .2 or not PL.contains(Point(x, z).buffer(8)) or water.distance(Point(x, z)) < 10: continue
            marks.box(x, .4, z, 12.4, 2.6 * rng.integers(1, 5), 6.2, yw, C(CT[rng.integers(6)]))
# 내항 마당: 실어 보낼 새 차가 줄지어 서 있고(위성 높이로 보면 낮은 마당이에요), 철길 쪽에는 가로수
CAR = [C(h) for h in ("#e8e9e7", "#f1f1ee", "#3a3f45", "#8d949a", "#a83a30", "#2f567f", "#c9ccc9")]; cars = 0; NO = unary_union([LineString(r).buffer(6) for r in D["rail"]] + [Polygon(b[4]).buffer(5) for b in D["buildings"]]); PNO = prep(NO)
for x0, z0, yw, nx, nz in ((-120, 520, -.66, 9, 5), (40, 560, -.46, 14, 5), (190, 600, -.46, 10, 4), (-215, 300, -1.2, 10, 3), (60, 690, -.46, 10, 3)):
    co, si = math.cos(yw), math.sin(yw)
    for a in range(nx):
        if a % 5 == 4: continue
        for b in range(nz * 2):
            u, v = a * 5.4 * 1.6, b * 5.6 + (b // 2) * 5.5; x, z = x0 + u * co + v * si, z0 - u * si + v * co
            for g_ in (0, 2.6, 5.2):
                xx, zz = x + g_ * co, z - g_ * si
                if rng.random() < .14 or not PL.contains(Point(xx, zz).buffer(6)) or PNO.contains(Point(xx, zz)) or sbox(SX0 - 4, SZ0, SX1 + 4, SZ1 + 4).contains(Point(xx, zz)): continue
                k = CAR[rng.integers(7)]; y = ground(xx, zz); yard.box(xx, y + .25, zz, 1.8, .75, 4.4, yw, k); yard.box(xx, y + 1.0, zz, 1.6, .5, 2.3, yw, C("#39424a"), k); cars += 1
def blob(x, z, r, h, col):
    col = np.array(col)
    y = ground(x, z); R = [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 6)[:-1]]; m_ = y + h * .55
    for k in range(5):
        a, b = R[k], R[(k + 1) % 5]; yard.tri((b[0], m_, b[1]), (a[0], m_, a[1]), (x, y + h, z), col * 1.08); yard.tri((a[0], m_, a[1]), (b[0], m_, b[1]), (x, y + h * .12, z), col * .78)
trees = 0
for k, r in D["roads"]:
    if k not in ("primary", "secondary", "tertiary"): continue
    L = LineString(r); o = RW[k] / 2 + 3
    for s in np.arange(5, L.length - 3, 13.0):
        p, q = L.interpolate(s), L.interpolate(s + 1); t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t) + 1e-9
        for side in (-1, 1):
            x, z = p.x - t[1] * side * o, p.y + t[0] * side * o
            if math.hypot(x - 330, z - 10) > 820 or SCENE.buffer(6).contains(Point(x, z)) or not PL.contains(Point(x, z)) or PNO.contains(Point(x, z)) or rng.random() < .25: continue
            blob(x, z, rng.uniform(2.2, 3.2), rng.uniform(6, 9), pick(GR)); trees += 1
# 철길·항만 울타리를 따라 이어진 짙은 솔숲 띠와 흰 지붕 창고(전망 사진 020·021·039~041). 자리는 어림이에요.
DK = ["#3d5f3a", "#466b40", "#35553a", "#52764a"]; BU = prep(unary_union([Polygon(b[4]).buffer(3) for b in D["buildings"]] + [LineString(r).buffer(RW.get(k.replace("_link", ""), 6) / 2 + 1.5) for k, r in D["roads"]])); PLi = prep(LAND.buffer(-14)); pines = wh = 0
def pine_row(L, off, st):
    global pines
    for s in np.arange(4, L.length - 2, st):
        p, q = L.interpolate(s), L.interpolate(min(L.length, s + 1)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t) + 1e-9; x, z = p.x - t[1] * off + rng.uniform(-2, 2), p.y + t[0] * off + rng.uniform(-2, 2); P_ = Point(x, z)
        if math.hypot(x - 330, z - 10) > 1150 or SCENE.buffer(6).contains(P_) or not PLi.contains(P_) or BU.contains(P_) or rng.random() < .14: continue
        blob(x, z, rng.uniform(2.6, 4.0), rng.uniform(7.5, 11.5), pick(DK)); pines += 1
for p_ in polys(pier):
    R_ = LineString(p_.exterior.simplify(2).coords)
    for o_ in (-5, 3, 11): pine_row(R_, o_, 6.5)
for r in D["rail"]:
    if len(r) > 1 and min(math.hypot(x - 330, z - 10) for x, z in r) < 1000: [pine_row(LineString(r), o_, 9.0) for o_ in (-13, 13)]
for k, a in D["areas"]:                                                                                  # 녹지·항만 빈 땅의 나무 무리
    if k not in ("grass", "meadow", "grassland", "scrub", "park"): continue
    A_ = Polygon(a).buffer(0)
    if A_.is_empty or math.hypot(A_.centroid.x - 330, A_.centroid.y - 10) > 1000 or A_.intersects(SCENE): continue
    x0, z0, x1, z1 = A_.bounds; pa = prep(A_)
    for _ in range(int(min(A_.area, 30000) / 75)):
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1); P_ = Point(x, z)
        if pa.contains(P_) and PLi.contains(P_) and not BU.contains(P_): blob(x, z, rng.uniform(2.6, 3.8), rng.uniform(6.5, 10.5), pick(DK)); pines += 1
for x0, z0, yw, nx, nz in ((-215, 250, -1.2, 5, 3), (-520, -150, .33, 6, 3), (-120, 640, -.46, 9, 3), (250, 760, -.46, 8, 3), (-420, -330, .33, 5, 2)):
    co, si = math.cos(yw), math.sin(yw)
    for a in range(nx):
        for b in range(nz):
            x, z = x0 + a * 58 * co + b * 40 * si, z0 - a * 58 * si + b * 40 * co; w_, d_ = rng.uniform(34, 48), rng.uniform(17, 24); rc = lambda e: [(x + u * w_ / 2 * e * co + v * d_ / 2 * e * si, z - u * w_ / 2 * e * si + v * d_ / 2 * e * co) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; S_ = Polygon(rc(1))
            if not PLi.contains(S_) or SCENE.buffer(8).intersects(S_) or BU.intersects(S_) or PNO.intersects(S_) or math.hypot(x - 330, z - 10) > 1300 or rng.random() < .12: continue
            g_ = ground(x, z); h_ = rng.uniform(7, 10); R = town.box(x, g_ - 1, z, w_, h_ + 1, d_, yw, C(("#dfe2e0", "#cfd6da", "#e9e6dc")[wh % 3]), C("#e8ebea")); town.hip([(p[0] + (p[0] - x) * .03, p[1] + (p[1] - z) * .03) for p in R], g_ + h_, 2.6, C(("#eef0ee", "#e4e8e9", "#5f8fb5", "#f2f2ee")[wh % 4])); wh += 1
print("pines", pines, "white sheds", wh)
print("cars", cars, "trees", trees)
# ── 배 ──────────────────────────────────────────────────────────────
def hull(x, z, yaw, L, Wd, h, col, deck, stripe=None):
    co, si = math.cos(yaw), math.sin(yaw); f = lambda u, v: (x + u * co + v * si, z - u * si + v * co)
    R = [f(-L / 2, -Wd * .42), f(L * .3, -Wd / 2), f(L * .43, -Wd * .3), f(L / 2, 0), f(L * .43, Wd * .3), f(L * .3, Wd / 2), f(-L / 2, Wd * .42)]
    ships.ring(R, SEA - .5, SEA + h, col, deck)
    if stripe is not None: ships.ring([(x + (a - x) * 1.004, z + (b - z) * 1.02) for a, b in R], SEA + h * .62, SEA + h * .74, stripe, stripe, cap=False)
    return f
def ferry(x, z, yaw, L=168, stripe="#2f62a8"):
    f = hull(x, z, yaw, L, 25, 13, WH, C("#cfd4d2"), C(stripe)); y = SEA + 13
    for u0, u1, w, h in ((-.42, .33, 23, 3.4), (-.40, .30, 21, 3.4), (-.36, .26, 19, 3.2)):
        p = f((u0 + u1) / 2 * L, 0); ships.box(p[0], y, p[1], (u1 - u0) * L, h, w, yaw, WH, C("#dfe3e1"), 1); y += h
    p = f(.25 * L, 0); ships.box(p[0], y, p[1], 12, 4, 20, yaw, WH, None, 1); p = f(-.22 * L, 0); ships.box(p[0], y, p[1], 10, 10, 7, yaw, C(stripe), C("#22262a"))
    for u in (-.1, 0, .1):
        for s in (-1, 1): p = f(u * L, s * 10.6); ships.box(p[0], y - 5, p[1], 8, 2.4, 2, yaw, C("#e57a2c"))
def bulk(x, z, yaw, L=190, col="#7d2f2a"):
    f = hull(x, z, yaw, L, 29, 11, C(col), C("#8f5a48")); y = SEA + 11
    for k in range(5): p = f((-.2 + k * .135) * L, 0); ships.box(p[0], y, p[1], L * .1, 2.2, 18, yaw, C("#a8a59a"))
    for k in range(4): p = f((-.135 + k * .135) * L, 0); ships.beam((p[0], y, p[1]), (p[0], y + 17, p[1]), 1.8, C("#d9c27a")); q = f((-.075 + k * .135) * L, 0); ships.beam((p[0], y + 15, p[1]), (q[0], y + 20, q[1]), 1.0, C("#d9c27a"))
    p = f(-.4 * L, 0); ships.box(p[0], y, p[1], 16, 17, 25, yaw, WH, None, 1); p = f(-.46 * L, 0); ships.box(p[0], y, p[1], 7, 20, 7, yaw, C("#2c5c86"))
def boat(x, z, yaw, L=34, col="#eceeec"):
    f = hull(x, z, yaw, L, L * .26, L * .09, C(col), C("#b7b9b4")); p = f(-.08 * L, 0); ships.box(p[0], SEA + L * .09, p[1], L * .42, L * .12, L * .18, yaw, WH, None, 1)
ferry(-62, 655, -.66); ferry(-1270, 1890, .9, 120, "#1f8f7a")
bulk(-345, 265, -1.19); bulk(-560, 1015, -.46, 200, "#27445f"); bulk(210, 1160, -.46, 170, "#7d2f2a"); bulk(-700, 20, .33, 150, "#2f3b44"); bulk(420, 1640, -.46, 160, "#355d4a")
bulk(-3300, 900, 1.1, 210, "#7d2f2a"); bulk(-4100, 2600, 1.4, 220, "#27445f"); bulk(-3600, -900, .8, 180, "#2f3b44"); bulk(-2500, 3600, 1.9, 200, "#5b2c2c")
for x, z, yw in ((-2350, 200, .6), (-2550, -650, 2.2), (-1900, -1150, .2), (-2900, 1500, 1.7), (-900, -1250, 2.6), (-1500, 1950, .5), (-1560, 2060, .5), (-1620, 2180, .5), (-2350, 1700, 1.2), (-350, -1250, .4)): boat(x, z, yw, rng.uniform(26, 48))
# 천천히 도는 배: 게임이 움직여요 (가운데가 원점, 뱃머리는 +x)
sail = []; keep = ships
for mk in (lambda: ferry(0, 0, 0, 70, "#d0502e"), lambda: boat(0, 0, 0, 40), lambda: bulk(0, 0, 0, 170, "#27445f")):
    ships = Bag(); mk(); ships.w = [0] * len(ships.w); sail.append(ships)
ships = keep
# ── 인천대교: 실제 노선(지도)과 주탑 238 m ─────────────────────────────────────────
wp = np.array([(-9192.9, 763.4), (-8000, 2450), (-6600, 4440), (-5157.7, 6480.2), (-4890, 6690), (-4527, 6866), (-4130, 7110), (-3896.3, 7252.9), (-2900, 7600), (-1800, 7800), (-709.2, 7691.1), (729.8, 7376.4)])
for b in D["bridge"]:
    if b[0] == [-9192.9, 763.4]: wp = np.array([tuple(q) for q in LineString(b).simplify(25).coords] + [(-4527., 6866.), (-3896.3, 7252.9), (-2900, 7600), (-1800, 7800), (-709.2, 7691.1), (729.8, 7376.4)])
LB = LineString(wp); mid = LB.project(Point(-4527, 6866)); deck = lambda s: 16 + 60 * math.exp(-((s - mid) / 1500) ** 2); GY = C("#c3cad0")
for s in np.arange(0, LB.length - 50, 100.0):
    a, b = LB.interpolate(s), LB.interpolate(s + 100); t = np.array([b.x - a.x, b.y - a.y]); t /= np.hypot(*t); nn = np.array([-t[1], t[0]]) * 16; ya, yb = deck(s), deck(s + 100)
    for q in (-1, 1): marks.quad((a.x + nn[0] * q, ya - 5, a.y + nn[1] * q), (b.x + nn[0] * q, yb - 5, b.y + nn[1] * q), (b.x + nn[0] * q, yb + 1.5, b.y + nn[1] * q), (a.x + nn[0] * q, ya + 1.5, a.y + nn[1] * q), GY)
    marks.quad((a.x - nn[0], ya, a.y - nn[1]), (b.x - nn[0], yb, b.y - nn[1]), (b.x + nn[0], yb, b.y + nn[1]), (a.x + nn[0], ya, a.y + nn[1]), C("#8f979c"))
    if abs(s - mid) > 420: marks.box(a.x, SEA - 2, a.y, 5, ya - 3 - SEA, 22, math.atan2(-t[1], t[0]), GY)
for sg in (-1, 1):
    s = mid + sg * 400; p = LB.interpolate(s); q = LB.interpolate(s + 5); t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t); nn = np.array([-t[1], t[0]]); dk = deck(s); F = lambda v, y: (p.x + nn[0] * v, y, p.y + nn[1] * v)
    for v in (-1, 1): marks.beam(F(14 * v, SEA - 2), F(21 * v, dk), 9, GY); marks.beam(F(21 * v, dk), F(2 * v, 170), 8, GY)
    marks.beam(F(0, 165), F(0, 236), 9, GY)
    for k in range(1, 10):
        for g in (-1, 1):
            e = LB.interpolate(s + g * k * 42); marks.beam(F(0, 168 + k * 6.6), (e.x, deck(s + g * k * 42) + 1, e.y), 1.1, C("#dfe4e6"))
# ── 휴대폰: 걷는 장면의 먼 칸을 숨길 때 대신 보일 낮은 품질 모형 (진짜보다 조금 작고 낮아서 겹치지 않아요) ──────────
LF = os.path.join(HERE, "data", "chinatown_lod.json")
if os.path.exists(LF):
    for R, y1, col in json.load(open(LF, encoding="utf-8")):
        R = np.array(R); c = R.mean(0); Q = c + (R - c) * .94; y0 = float(min(H1(*q) for q in R)) - 2
        if y1 - y0 > 2: lod.ring(Q, y0, y1 - .7, np.array(col), np.array(col) * .86, 1)
st = 20.0
for i in range(36):
    for j in range(27):
        a, b = SX0 + i * st, SZ0 + j * st; q = [(x, float(min(H1(np.clip(x + u, SX0, SX1), np.clip(z + v, SZ0, SZ1)) for u in (-7, 0, 7) for v in (-7, 0, 7))) - 1.6, z) for x, z in ((a, b), (a, b + st), (a + st, b + st), (a + st, b))]; grn = 205 < a < 520 and -150 < b < 95; lod.quad(*q, C("#6f8f4e") if grn else C("#a39f95"))
# ── 저장: 화면 밖은 건너뛰게 건물은 방향별로 나눠요 ─────────────────────────────────────
def split(bag, n):
    T = np.asarray(bag.t, float); c = T.mean(1); k = np.floor((np.arctan2(c[:, 2] - 110, c[:, 0] - 200) / (2 * np.pi) % 1.0) * n).astype(int); out = []
    for q in range(n):
        s = np.nonzero(k == q)[0]
        if not len(s): continue
        b = Bag(); b.t = [bag.t[i] for i in s]; b.c = [bag.c[i] for i in s]; b.w = [bag.w[i] for i in s]; out.append(b)
    return out
parts = [("harbor-ground", gnd, True)] + [(f"harbor-town-{k}", b, False) for k, b in enumerate(split(town, 8))] + [("harbor-marks", marks, False), ("harbor-ships", ships, False), ("harbor-hills", hills, True), ("harbor-lod", lod, False), ("harbor-yard", yard, False)] + [(f"harbor-sail-{k}", b, False) for k, b in enumerate(sail)]
# 밤 항구 불빛: 부두 가장자리 조명탑, 안쪽 마당의 높은 등, 크레인 꼭대기
LAMPS, _lr = [], np.random.default_rng(1918)
for p_ in polys(pier):
    L_ = p_.exterior.length
    for s_ in np.arange(0, L_, 62):
        q_ = p_.exterior.interpolate(s_ + float(_lr.uniform(-9, 9))); LAMPS.append([round(float(q_.x), 1), round(float(_lr.uniform(11, 24)) + 2, 1), round(float(q_.y), 1)])
    x0_, z0_, x1_, z1_ = p_.bounds
    for _ in range(int(p_.area / 14000)):
        q_ = Point(_lr.uniform(x0_, x1_), _lr.uniform(z0_, z1_))
        if p_.contains(q_): LAMPS.append([round(float(q_.x), 1), round(float(_lr.uniform(20, 34)), 1), round(float(q_.y), 1)])
LAMPS += [[-1180 + k * 95, 62, 2330 + k * 22] for k in range(5)] + [[-330 + k * 120, 48, 1290 + k * 62] for k in range(4)]
print("port lamps", len(LAMPS))
packs, nodes = [], []
for name, bag, sm in parts:
    pk_ = pack(bag, sm); packs.append(pk_); nodes.append({"name": name, "mesh": len(packs) - 1, "translation": [float(v) for v in pk_[4]], "scale": [pk_[5]] * 3}); print(name, "tris", len(pk_[2][0]), "verts", len(pk_[0]))
_write_packed(os.path.join(OUT, "harbor.glb"), "harbor", packs, nodes, list(range(len(nodes))), {"map": [X0, Z0, X1, Z1], "sea": SEA, "lamps": LAMPS})
print("bytes", os.path.getsize(os.path.join(OUT, "harbor.glb")), os.path.getsize(os.path.join(OUT, "harbor-map.webp")))
