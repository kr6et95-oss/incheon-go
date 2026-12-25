"""문학산 꼭대기에서 보이는 먼 풍경(미추홀·연수·남동 시내, 송도, 인천대교)을 실제 자료로 만듭니다.

자료: 땅 높이 — tools/data/harbor_dsm.npz (Copernicus GLO-30 DSM, © DLR e.V. 2010-2014 · Airbus Defence and Space GmbH 2014-2018)
      건물 — 국토교통부 GIS건물통합정보(브이월드, CC BY): 자리·모양·층수·높이·용도·구조. 벽 빛깔은 구조와 용도로 어림해요.
결과: assets/walk/munhak-far.glb · munhak-far-map.webp (make_harbor_view.py 와 같은 짜임: 땅 무늬의 투명한 곳 = 바다)
쓰는 법: python -B tools/make_munhak_view.py <건물 shp>
"""
import math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import LineString, Polygon, Point, box as sbox
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbkit import hexcol, _write_packed
import realfar as RF
OUT = os.path.join(HERE, "..", "assets", "walk"); C = hexcol; rng = np.random.default_rng(217); EYE = np.array([0.0, 64.0, -10.0]); T = RF.munhak_terrain(); SEA = float(T.sea); R0 = 3000.0; X0, X1, Z0, Z1 = -R0, R0, -R0, R0; HOLE = (-600.0, -350.0, 600.0, 350.0)
def sstep(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixc(a, b, t): return np.asarray(a) * (1 - t) + np.asarray(b) * t
src = open(os.path.join(HERE, "make_harbor_view.py"), encoding="utf-8").read(); a = src.index("def squeeze(P):"); b = src.index("town, marks, hills, ships, gnd, lod, yard = "); exec(compile(src[a:b], "harbor-kit", "exec"))      # 모형 담기(squeeze·Bag·earcut·pack)는 항구 풍경과 같은 것
town, marks, hills, gnd = Bag(), Bag(), Bag(), Bag()

# ── 건물 자료 ────────────────────────────────────────────────────────
import shapefile
from pyproj import Transformer
lo, la, kx, kz = RF.MUNHAK; la0 = la - 10 / kz; r = shapefile.Reader(sys.argv[1], encoding="cp949", encodingErrors="replace"); ix = {f[0]: i for i, f in enumerate(r.fields[1:])}; TR = Transformer.from_crs(5186, 4326, always_xy=True); cx, cy = Transformer.from_crs(4326, 5186, always_xy=True).transform(lo, la0); BL = []; seen = set()
for i in range(len(r)):
    sh = r.shape(i); bb = sh.bbox; x, y = (bb[0] + bb[2]) / 2 - cx, (bb[1] + bb[3]) / 2 - cy; d = math.hypot(x, y); s = max(bb[2] - bb[0], bb[3] - bb[1])
    if d > 8200 or s < 5 or d > 3300 and s < d * .006: continue
    ky = (round(bb[0]), round(bb[1]), round(bb[2]))
    if ky in seen: continue
    seen.add(ky); rec = r.record(i); num = lambda k: (lambda v: float(v) if v.replace(".", "", 1).isdigit() else 0.0)(str(rec[ix[k]] or "").strip()); pt = sh.points[:(sh.parts[1] if len(sh.parts) > 1 else None)]; ln, lt = TR.transform(*np.array(pt, float)[:, :2].T)
    P = Polygon(np.stack([(np.array(ln) - lo) * kx, (la0 - np.array(lt)) * kz], 1)).buffer(0)
    if P.is_empty: continue
    P = max(getattr(P, "geoms", [P]), key=lambda g: g.area); use = str(rec[ix["A9"]] or "").strip(); fl, h = int(num("A26")), num("A16"); ty = RF.kind(use, fl, P.area, h); fl = fl or (1 if ty == 4 else 2); h = h if h > 2.5 else fl * (2.9 if ty in (0, 4) else 3.5) + .6
    BL.append((P, ty, h, str(rec[ix["A11"]] or "")))
print("buildings read", len(BL))

# ── 땅 무늬: 산은 숲, 시내는 포장 바탕에 건물 지붕을 그 자리에 ───────────────────────────────
W = 2400; K2 = 2; sc = W * K2 / (X1 - X0); hexi = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); px = lambda P: [((x - X0) * sc, (z - Z0) * sc) for x, z in P]
n = 600; u = (np.arange(n) + .5) / n * (X1 - X0) + X0; XX, ZZ = np.meshgrid(u, u); H = T(XX, ZZ); gz_, gx_ = np.gradient(H, (X1 - X0) / n); slope = np.hypot(gx_, gz_); alt = H - SEA
wood = np.clip(sstep(26, 48, alt) * .75 + sstep(.10, .20, slope) * .8, 0, 1); wood = np.asarray(Image.fromarray((wood * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), float) / 255; wood = np.clip((wood - .38) * 4, 0, 1); seaM = alt < 1.6
base = np.array(hexi("#a4a199"), float) * (1 - wood[..., None]) + np.array(hexi("#5c7f47"), float) * wood[..., None]; im = Image.fromarray(base.astype(np.uint8)).resize((W * K2, W * K2), Image.BICUBIC); d = ImageDraw.Draw(im); wm = Image.fromarray((wood * 255).astype(np.uint8)).resize((W, W), Image.BICUBIC); WM = np.asarray(wm)
ROOF = {0: ["#b9bcb6", "#a9ada8", "#c4c3bb"], 1: ["#a7abab", "#8f979b", "#b8b7b0"], 2: ["#8b9a86", "#7c9f85", "#a7a297", "#9b9a93"], 4: ["#8f7f70", "#7c9f85", "#9b9a93", "#a07a66", "#8a8f94"], 5: ["#7a8b95", "#a9b0ae", "#6f8ba0", "#b7b3a6"]}
for P, ty, h, st in BL:
    c = P.centroid
    if not (X0 < c.x < X1 and Z0 < c.y < Z1): continue
    d.polygon(px(P.buffer(1.6, join_style=2).exterior.coords), fill=hexi("#8d8b84")); d.polygon(px(P.exterior.coords), fill=hexi(ROOF[ty][rng.integers(len(ROOF[ty]))]))
for _ in range(90000):
    x, z = rng.uniform(X0, X1), rng.uniform(Z0, Z1)
    if WM[min(W - 1, int((z - Z0) / (Z1 - Z0) * W)), min(W - 1, int((x - X0) / (X1 - X0) * W))] > 150: q = px([(x, z)])[0]; rr = rng.uniform(2.4, 6) * sc; d.ellipse((q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr), fill=hexi(["#4c6d3c", "#64874c", "#6f9553", "#456539"][rng.integers(4)]))
im = im.resize((W, W), Image.LANCZOS); noise = np.asarray(Image.fromarray(rng.normal(128, 14, (W // 2, W // 2)).clip(0, 255).astype(np.uint8)).resize((W, W), Image.BILINEAR), float); arr = np.asarray(im, float) * (noise[..., None] / 128 * .3 + .7)
al = np.asarray(Image.fromarray(np.where(seaM, 0, 255).astype(np.uint8)).resize((W, W), Image.BICUBIC)); Image.fromarray(np.dstack([arr.clip(0, 255).astype(np.uint8), al])).save(os.path.join(OUT, "munhak-far-map.webp"), quality=78, method=6, exact=True)

# ── 땅판: 가까이(3 km)는 무늬, 그 밖은 꼭짓점 색 ─────────────────────────────────────
def grid(x0, x1, z0, z1, st, put, skip):
    xs, zs = np.arange(x0, x1 + .1, st), np.arange(z0, z1 + .1, st); GX, GZ = np.meshgrid(xs, zs); Y = T(GX, GZ)
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            a, b, c, e = xs[i], xs[i + 1], zs[j], zs[j + 1]
            if skip(a, b, c, e): continue
            ys = (Y[j, i], Y[j + 1, i], Y[j + 1, i + 1], Y[j, i + 1])
            if max(ys) < SEA + 1.2: continue
            put([(a, ys[0], c), (a, ys[1], e), (b, ys[2], e), (b, ys[3], c)])
st = 50.0; ins = 30.0; low = lambda q: [(x, y - 1.6 * float(HOLE[0] - 1 < x < HOLE[2] + 1 and HOLE[1] - 1 < z < HOLE[3] + 1), z) for x, y, z in q]
grid(X0, X1, Z0, Z1, st, lambda q: gnd.quad(*low(q), (1, 1, 1)), lambda a, b, c, e: a >= HOLE[0] + st - 1 and b <= HOLE[2] - st + 1 and c >= HOLE[1] + st - 1 and e <= HOLE[3] - st + 1)
def col(x, y, z): return mixc(mixc(C("#a7a59c"), C("#9a9a94"), rng.random()), C("#5b7f4a"), float(sstep(24, 50, y - SEA)))
def far(q): k = [col(*v) for v in q]; hills.tri(q[0], q[1], q[2], np.array(k[:3])); hills.tri(q[0], q[2], q[3], np.array([k[0], k[2], k[3]]))
grid(-8100, 8100, -8100, 8100, 150.0, far, lambda a, b, c, e: a >= X0 - 1 and b <= X1 + 1 and c >= Z0 - 1 and e <= Z1 + 1 or math.hypot((a + b) / 2, (c + e) / 2) > 8200)

# ── 건물: 크게 보이는 차례로. 가까운 것은 모양 그대로, 먼 것은 네모로 ─────────────────────────────
APT = ["#efeae0", "#e9e4da", "#f2efe8", "#dfe2e0"]; LOW = ["#d9cbb5", "#c9b9a4", "#b98268", "#a9644c", "#e6dfd2", "#cfd2cf"]; IND = ["#d7d9d6", "#c3cbd0", "#e3dfd5"]; OFF = ["#a9b4ba", "#c9ccc8", "#8fa3ad", "#d8d5cb"]; pick = lambda L: C(L[rng.integers(len(L))]); hole = sbox(*HOLE).buffer(-6)
def rank(b): c = b[0].centroid; d = math.hypot(c.x, c.y); return -(math.sqrt(b[0].area) * .45 * min(1, b[2] / 9) + b[2]) / (d + 90)
BL.sort(key=rank); nb = 0; done = 0
for P, ty, h, stt in BL:
    c = P.centroid; dist = math.hypot(c.x, c.y)
    if hole.contains(c) or math.hypot(c.x - 1180, c.y + 474) < 140: continue                              # 문학경기장 자리는 랜드마크 모형이 서요
    if nb >= 10500: break
    y = float(T(c.x, c.y)); nb += 1; brick = any(w in stt for w in ("벽돌", "연와", "조적")); wall = pick(APT) if ty == 0 else pick(OFF) if ty == 1 else pick(IND) if ty == 5 else C(["#b4664c", "#a9573c", "#b97a5e"][rng.integers(3)]) if brick and rng.random() < .75 else pick(LOW); top = C(ROOF[ty][rng.integers(len(ROOF[ty]))])
    if dist < 1500: S = P.simplify(1.2 if dist < 900 else 2.2); S = S if S.geom_type == "Polygon" and len(S.exterior.coords) > 3 else P; town.ring(np.array(S.exterior.coords)[:-1], y - 4, y + h, wall, top, 0 if ty == 5 else 1)
    else:
        b = RF.box_of(P)
        if b: town.box(b[0], y - 5, b[1], b[2], h + 5, b[3], math.radians(b[4]), wall, top, 0 if ty == 5 else 1)
print("buildings", nb, "tris", len(town.t))

# ── 인천대교(지도 노선, 주탑 238 m) ─────────────────────────────────────────────
wp = [(126.618 + x / 88330, 37.4755 - z / 110980) for x, z in ((-9192.9, 763.4), (-8000, 2450), (-6600, 4440), (-5157.7, 6480.2), (-4890, 6690), (-4527, 6866), (-4130, 7110), (-3896.3, 7252.9), (-2900, 7600), (-1800, 7800), (-709.2, 7691.1), (729.8, 7376.4))]; G2 = lambda q: ((q[0] - lo) * kx, (la0 - q[1]) * kz)
LB = LineString([G2(q) for q in wp]); mid = LB.project(Point(G2((126.618 - 4527 / 88330, 37.4755 - 6866 / 110980)))); deck = lambda s: SEA + 18 + 60 * math.exp(-((s - mid) / 1500) ** 2); GY = C("#c3cad0")
for s in np.arange(0, LB.length - 50, 150.0):
    a, b = LB.interpolate(s), LB.interpolate(min(LB.length, s + 150)); t = np.array([b.x - a.x, b.y - a.y]); t /= np.hypot(*t); nn = np.array([-t[1], t[0]]) * 16
    for q in (-1, 1): marks.quad((a.x + nn[0] * q, deck(s) - 5, a.y + nn[1] * q), (b.x + nn[0] * q, deck(s + 150) - 5, b.y + nn[1] * q), (b.x + nn[0] * q, deck(s + 150) + 1.5, b.y + nn[1] * q), (a.x + nn[0] * q, deck(s) + 1.5, a.y + nn[1] * q), GY)
    if abs(s - mid) > 420: marks.box(a.x, SEA - 2, a.y, 6, deck(s) - 3 - SEA, 22, math.atan2(-t[1], t[0]), GY)
for sg in (-1, 1):
    s = mid + sg * 400; p = LB.interpolate(s); q = LB.interpolate(s + 5); t = np.array([q.x - p.x, q.y - p.y]); t /= np.hypot(*t); nn = np.array([-t[1], t[0]]); dk = deck(s); F = lambda v, y: (p.x + nn[0] * v, SEA + y, p.y + nn[1] * v)
    for v in (-1, 1): marks.beam(F(14 * v, -2), F(21 * v, 78), 10, GY); marks.beam(F(21 * v, 78), F(2 * v, 172), 9, GY)
    marks.beam(F(0, 167), F(0, 238), 10, GY)
    for k in range(1, 10):
        for g in (-1, 1): e = LB.interpolate(s + g * k * 42); marks.beam(F(0, 170 + k * 6.6), (e.x, deck(s + g * k * 42) + 1, e.y), 1.4, C("#dfe4e6"))
def split(bag, n):
    T_ = np.asarray(bag.t, float); c = T_.mean(1); k = np.floor((np.arctan2(c[:, 2], c[:, 0]) / (2 * np.pi) % 1.0) * n).astype(int); out = []
    for q in range(n):
        s = np.nonzero(k == q)[0]
        if len(s): b = Bag(); b.t = [bag.t[i] for i in s]; b.c = [bag.c[i] for i in s]; b.w = [bag.w[i] for i in s]; out.append(b)
    return out
parts = [("harbor-ground", gnd, True)] + [(f"harbor-town-{k}", b, False) for k, b in enumerate(split(town, 8))] + [("harbor-marks", marks, False), ("harbor-hills", hills, True)]; packs, nodes = [], []
for name, bag, sm in parts: pk_ = pack(bag, sm); packs.append(pk_); nodes.append({"name": name, "mesh": len(packs) - 1, "translation": [float(v) for v in pk_[4]], "scale": [pk_[5]] * 3}); print(name, "tris", len(pk_[2][0]), "verts", len(pk_[0]))
_write_packed(os.path.join(OUT, "munhak-far.glb"), "munhak-far", packs, nodes, list(range(len(nodes))), {"map": [X0, Z0, X1, Z1], "sea": SEA})
print("bytes", os.path.getsize(os.path.join(OUT, "munhak-far.glb")), os.path.getsize(os.path.join(OUT, "munhak-far-map.webp")))
