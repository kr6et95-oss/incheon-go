"""월미바다열차 '타 보기' 장면을 코드로 만듭니다. (AI 생성 아님)

걸어 보기(walk-3d.js)에서 월미공원역 승강장에 서서 열차를 불러 타고, 높은 철길 위로 월미도를 한 바퀴 돌아요.
  - 걷는 곳: 월미공원역·월미문화의거리역·박물관역 승강장 (지도 모형보다 승강장을 넓히고 지붕을 높였어요 — 미추가 열차 지붕 위에 타요)
  - 보기만 하는 곳(이름에 -nowalk): 6.1 km 철길·기둥·월미바다역, 섬 땅(OSM 해안선·내항 물), 월미산(숲 덮인 산), 둘레 건물(OSM)
  - 움직이는 조각: 두 칸 열차 세 편성(railcar, 철길을 따라 달리고 역마다 서요), 갈매기
  - extras.rail: 철길 선(4 m 마다 [x, 바닥판 높이, z])과 정차역 — 게임이 열차를 움직이고 타고 내리게 해요.
철길·역 모양과 높이는 tools/make_wolmi_sea_train.py 를 그대로 씁니다. 좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 원점은 월미공원역.
참고 자료(모두 © OpenStreetMap contributors, ODbL): tools/ref/wolmi-osm.json(철길·역), wolmi-coast-osm.json(월미산공원·길),
  wolmi-water-osm.json(해안선·인천항 내항 물), wolmi-buildings-osm.json(건물 자리). 산 높이(월미산 약 108 m)와 건물 높이는 어림값이에요.
사용: python tools/make_walk_seatrain.py assets/walk/seatrain.glb   (움직이는 조각은 같은 폴더의 seatrain-movers.glb)
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import make_wolmi_sea_train as W                     # 철길 선·높이·역·열차 모양 (불러오기만, 지도 모형은 저장하지 않아요)
sys.argv = _argv
from glbkit import Mesh, hexcol, mix, save_parts, save_tile_groups
from walkkit import Rand, crowd_person, bench, blob, gull_body, gull_wing, scaled
import shapely
from shapely.geometry import LineString, Polygon, Point, box as sbox
from shapely.ops import polygonize, unary_union
from shapely.prepared import prep
from shapely.geometry.polygon import orient

import time
_T = time.time()
def tick(msg): print(f"[{time.time() - _T:6.1f}s] {msg}", flush=True)
rnd = Rand(20261208)
C = W.C
def H(c): return hexcol(c)
def ld(name): return json.load(open(os.path.join(HERE, "ref", name), encoding="utf-8"))["elements"]
def geo(e): return [W.P(q["lon"], q["lat"]) for q in e["geometry"]]
def sub(mesh, i0, i1):
    out = Mesh(); idx = mesh.i[i0:i1]; used = sorted(set(idx)); rm = {u: k for k, u in enumerate(used)}
    out.p = [mesh.p[u] for u in used]; out.c = [mesh.c[u] for u in used]; out.i = [rm[u] for u in idx]; return out
def append(dst, src):
    n0 = len(dst.p); dst.p += src.p; dst.c += src.c; dst.i += [i + n0 for i in src.i]
def noise(x, z, s=1.0):
    return (math.sin(x * 0.013 * s + z * 0.007 * s + 1.3) + math.sin(z * 0.019 * s - x * 0.011 * s + 0.4) + 0.6 * math.sin((x + z) * 0.041 * s)) / 2.6

ws = Mesh()      # 걷는 곳: 승강장 역 세 곳
wp = Mesh()      # 걷는 곳 소품: 기다리는 사람·의자 (가까이서만 그려요)
rl = Mesh()      # 보기만: 철길·기둥·월미바다역 (가까이 보여서 그늘을 구워요)
sc = Mesh()      # 보기만: 둘레 건물
land = Mesh()    # 보기만: 섬 땅·길·물가 축대 (평평해서 그늘을 굽지 않아요)
hill = Mesh()    # 보기만: 월미산과 숲

# ── 역: 승강장을 넓히고(pw 6.2 m) 지붕을 높여요(roof_h 7.4 m) ─────────────────
ROOF = 7.4
W.platform_station("park", W.ST["park"], 40, 24, -14.5 if W.V2 > 0 else 14.5, 3, C["station"], C["station2"], roof_green=True, v2=W.V2, mm=ws, pw=6.2, roof_h=ROOF)
# 문화의거리역: 지도 모형의 노을 데크는 철길 바로 밑에 놓여 걷기 지도의 높이 칸(4층)을 넘쳐서 지붕이 빠져요 → 걸어 보기에서는 빼요
W.platform_station("culture", W.ST["culture"], 32, 15, 9.5, 2, C["beige3"], C["beige"], deck=False, mm=ws, pw=6.2, roof_h=ROOF)
W.platform_station("museum", W.ST["museum"], 34, 18, 11.0, 3, C["brown2"], C["brown"], lighthouse=True, mm=ws, pw=6.2, roof_h=ROOF)
# 철길·기둥(지도 모형과 같음) + 월미바다역 건물
append(rl, sub(W.m, 0, W.N_TRACK)); append(rl, sub(W.m, W.N_STATIONS, len(W.m.i)))

def plat(s, u, v):
    Wf, t, sd, p = W.frame_at(s); h = W.h_at(s); return Wf(u, v, h + 0.75)
def sp(a): return [round(float(a[0]), 2), round(float(a[1]), 2), round(float(a[2]), 2)]
IV = (W.V2 + 0.0) / 2 if abs(W.V2) > 3.9 else 3.9            # 월미공원역 섬 승강장 가운데 (두 철길 사이)
SPOTS = {
    "start": sp(plat(W.ST["park"], -11.0, IV)),
    "f-park": sp(plat(W.ST["park"], 11.0, IV)),
    "land-park": sp(plat(W.ST["park"], 0.0, IV + 1.9 * np.sign(-W.V2))),
    "land-park2": sp(plat(W.ST["park"], 0.0, IV - 1.9 * np.sign(-W.V2))),
    "land-culture": sp(plat(W.ST["culture"], 0.0, 3.9)), "f-culture": sp(plat(W.ST["culture"], 9.0, 3.9)),
    "land-museum": sp(plat(W.ST["museum"], 0.0, 3.9)), "f-museum": sp(plat(W.ST["museum"], -9.0, 3.9)),
}
# 타고 가며 줍는 조각: 철길 옆 2.7 m, 열차 지붕 위 미추 높이
for key, s in (("f-mountain", 1600.0), ("f-landing", 2200.0), ("f-lock", 3650.0), ("f-galaxy", 4350.0)):
    p, t, sd = W.at(s); q = p + sd * 2.7; SPOTS[key] = sp([q[0], W.h_at(s) + 3.78 - 0.4, q[1]])

# 승강장 소품: 의자와 기다리는 사람
def deco_station(s, vs, n_people):
    Wf, t, sd, p = W.frame_at(s); h = W.h_at(s) + 0.75; yaw_t = math.atan2(-t[1], t[0])
    for u in (-14.0, -4.0, 6.0):
        for v in vs[:1]:
            a = Wf(u, v, h); bench(wp, a[0], a[2], yaw_t + (math.pi / 2 if v > 0 else -math.pi / 2), y=h)
    for k in range(n_people):
        u = rnd.u(-15, 15); v = rnd.pick(vs) + rnd.u(-0.5, 0.5); a = Wf(u, v, h)
        crowd_person(wp, a[0], a[2], yaw_t + rnd.pick([-math.pi / 2, math.pi / 2]) + rnd.u(-0.4, 0.4), rnd, y=h)
deco_station(W.ST["park"], [IV - 2.6 * np.sign(-W.V2), 4.6], 7)
deco_station(W.ST["culture"], [5.2, -4.6], 5)
deco_station(W.ST["museum"], [5.2, -4.6], 5)

# ── 섬 땅과 바다: OSM 해안선(뭍은 선의 왼쪽)으로 땅 조각을 나누고, 내항 같은 물은 빼요 ─────────
WE = ld("wolmi-water-osm.json")
CLIP = sbox(-2600, -2300, 2600, 3200)
coast = [LineString(geo(e)) for e in WE if e.get("tags", {}).get("natural") == "coastline"]
faces = list(polygonize(unary_union([c.intersection(CLIP) for c in coast] + [CLIP.exterior])))
land_pts, sea_pts = [], []
for c in coast:
    a = np.array(c.coords)
    for i in range(0, len(a) - 1):
        d = a[i + 1] - a[i]; L = np.linalg.norm(d)
        if L < 1: continue
        mid = (a[i] + a[i + 1]) / 2; n = np.array([d[1], -d[0]]) / L            # x 동쪽·z 남쪽에서 진행 방향 왼쪽 = (dz, -dx)
        land_pts.append(Point(*(mid + n * 0.6))); sea_pts.append(Point(*(mid - n * 0.6)))
land_faces = []
for f in faces:
    pf = prep(f); nl = sum(1 for q in land_pts if pf.contains(q)); ns = sum(1 for q in sea_pts if pf.contains(q))
    if nl > ns: land_faces.append(f)
water = unary_union([Polygon(geo(e)).buffer(0) for e in WE if e.get("tags", {}).get("natural") == "water" and len(e["geometry"]) > 3])
LAND = unary_union(land_faces).difference(water)
PARK = Polygon(geo({e["id"]: e for e in ld("wolmi-coast-osm.json")}[231020891])).buffer(0)
PEAK = W.P(126.60532, 37.4696)                                                      # 월미전망대 = 월미산 꼭대기
LAND = LAND.difference(PARK)
tick("land polygon"); print("land area km2", round(LAND.area / 1e6, 2), "park", round(PARK.area / 1e4, 1), "ha")
TL = LineString(W.T)
LY = -0.1                                                                            # 땅 높이 (이웃 놀이공원 바닥판보다 살짝 아래)
FOREST = [H("#4c7537"), H("#5b8441"), H("#3f6632"), H("#6b8f4a")]
TPARK0 = W.P(126.596567, 37.471462)                                                 # 월미테마파크 (둘레 랜드마크 모형이 따로 서요)

def fill(mm, geom, cell, yfun, colfun):
    polys = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
    for poly in polys:
        if poly.is_empty or poly.geom_type != "Polygon": continue
        pp = prep(poly); x0, z0, x1, z1 = poly.bounds
        for gx in np.arange(math.floor(x0 / cell) * cell, x1, cell):
            for gz in np.arange(math.floor(z0 / cell) * cell, z1, cell):
                cb = sbox(gx, gz, gx + cell, gz + cell)
                if not pp.intersects(cb): continue
                if pp.contains(cb): pieces = [cb]
                else:
                    g = poly.intersection(cb); pieces = [q for q in (g.geoms if hasattr(g, "geoms") else [g]) if q.geom_type == "Polygon" and q.area > 0.05]
                for pc in pieces:
                    if pc is cb: tris = [Polygon([(gx, gz), (gx + cell, gz), (gx + cell, gz + cell)]), Polygon([(gx, gz), (gx + cell, gz + cell), (gx, gz + cell)])]
                    elif len(pc.exterior.coords) == 4: tris = [pc]
                    else: tris = list(shapely.constrained_delaunay_triangles(pc).geoms)
                    for tr in tris:
                        q = list(tr.exterior.coords)[:3]
                        v = [np.array([x, yfun(x, z), z]) for x, z in q]
                        mm.p += v; mm.c += [colfun(x, z, vv[1]) for (x, z), vv in zip(q, v)]; n = len(mm.p); mm.i += [n - 3, n - 2, n - 1]

LANDC = [H("#a9a59b"), H("#8f8f8b"), H("#bdb7aa"), H("#86a062")]               # 시멘트 마당, 아스팔트, 밝은 바닥, 풀밭
def land_col(x, z, y):
    k = noise(x, z, 1.7) * 0.5 + 0.5; c = mix(LANDC[0], LANDC[1], k)
    c = mix(c, LANDC[2], max(0.0, noise(z, x, 3.1)) * 0.7)
    g = max(0.0, noise(x * 0.8 + 300, z * 0.8 - 200, 2.2) - 0.25) * 1.6                 # 군데군데 풀밭·화단
    d = PARK.distance(Point(x, z))                                                     # 월미산 둘레는 숲 가장자리처럼 푸르게
    g = max(g, 1.0 - d / 45.0)
    return mix(c, LANDC[3], min(1.0, g))
fill(land, LAND, 50.0, lambda x, z: LY, land_col); tick("land fill")
# 물가 축대: 땅 가장자리를 따라 물 아래로
STONE, STONE2 = H("#8c8a83"), H("#77756f")
for pg in (LAND.geoms if hasattr(LAND, "geoms") else [LAND]):
    for ring in [pg.exterior] + list(pg.interiors):
        a = list(ring.coords)
        for k in range(len(a) - 1):
            (x0, z0), (x1, z1) = a[k], a[k + 1]
            if abs(x0) > 2590 or abs(x1) > 2590 or z0 < -2290 or z1 > 3190 or z0 > 3190 or z1 < -2290: continue
            land.quad(np.array([x0, LY, z0]), np.array([x1, LY, z1]), np.array([x1, -2.2, z1]), np.array([x0, -2.2, z0]), STONE if k % 2 else STONE2)

# ── 길: 월미로·월미문화로 등 (땅보다 3 cm 위 짙은 띠) ───────────────────────
ROADW = {"secondary": 9.0, "tertiary": 7.0, "residential": 5.0, "pedestrian": 6.0, "service": 4.0}
ROADC = {"secondary": H("#6f7176"), "tertiary": H("#76787c"), "residential": H("#7d7e80"), "pedestrian": H("#b9a98f"), "service": H("#85857f")}
for e in ld("wolmi-coast-osm.json"):
    hw = e.get("tags", {}).get("highway")
    if hw not in ROADW or "geometry" not in e: continue
    a = np.array(geo(e)); w = ROADW[hw] / 2
    for k in range(len(a) - 1):
        d = a[k + 1] - a[k]; L = np.linalg.norm(d)
        if L < 0.5: continue
        n = np.array([-d[1], d[0]]) / L * w; ext = d / L * w * 0.5
        A, B = a[k] - ext, a[k + 1] + ext
        if PARK.contains(Point(*A)) and PARK.contains(Point(*B)): continue
        land.quad(np.r_[A + n, 0][[0, 2, 1]] + [0, LY + 0.03, 0], np.r_[B + n, 0][[0, 2, 1]] + [0, LY + 0.03, 0],
                np.r_[B - n, 0][[0, 2, 1]] + [0, LY + 0.03, 0], np.r_[A - n, 0][[0, 2, 1]] + [0, LY + 0.03, 0], ROADC[hw])

# 큰길 가로수 (길 양쪽 14 m 마다)
for e in ld("wolmi-coast-osm.json"):
    hw = e.get("tags", {}).get("highway")
    if hw not in ("secondary", "tertiary", "pedestrian") or "geometry" not in e: continue
    ls = LineString(geo(e)); off = ROADW[hw] / 2 + 2.2
    for side in (-1, 1):
        try: ol = ls.offset_curve(side * off)
        except Exception: continue
        if ol.is_empty or ol.geom_type != "LineString": continue
        for dd in np.arange(7.0, ol.length, 14.0):
            q = ol.interpolate(dd); x, z = q.x, q.y
            if PARK.contains(q) or TL.distance(q) < 7 or not LAND.contains(q) or math.hypot(x - TPARK0[0], z - TPARK0[1]) < 90: continue
            r = rnd.u(1.9, 2.6); sc.cyl((x, z), 0.16, 0.13, LY, LY + 1.6, H("#6b5040"), seg=5)
            blob(sc, x, LY + 1.6 + r * 0.8, z, r, mix(FOREST[rnd.i(4)], H("#7aa04f"), rnd.u(0, 0.3)), seg=5)
# ── 월미산: 꼭대기(전망대)로 갈수록 높아지는 숲 덮인 산. 철길 둘레는 낮게 깎아 기둥이 묻히지 않게 ─────
HM = 98.0
PB = PARK.exterior
def hill_h(x, z):
    pt = Point(x, z); dE = PB.distance(pt) if PARK.contains(pt) else 0.0
    dP = math.hypot(x - PEAK[0], z - PEAK[1])
    if dP < 20: return LY + HM
    f = dE / (dE + dP - 20 + 1e-6)
    h = HM * (f ** 0.85) * (1 + 0.07 * noise(x, z, 1.3))
    h = min(h, max(0.0, (TL.distance(pt) - 9.0) * 0.75))
    return LY + max(0.0, min(HM, h))
def hill_col(x, z, y):
    k = noise(x, z, 2.3) * 0.5 + 0.5; c = mix(FOREST[0], FOREST[2], k)
    c = mix(c, FOREST[1], max(0.0, noise(z, x, 4.7)) * 0.7)
    if y < LY + 3: c = mix(c, FOREST[3], 0.5)
    return c
tick("roads"); fill(hill, PARK, 12.0, hill_h, hill_col); tick("hill")
# 전망대 마당 (산꼭대기 평평한 곳)
hill.cyl((PEAK[0], PEAK[1]), 19.0, 21.0, LY + HM - 1.0, LY + HM + 0.05, H("#a99f8a"), seg=24, top=H("#c9c1ad"))
# 숲: 둥근 나무 덩어리
tp = prep(PARK.buffer(-6)); n_tree = 0; tries = 0
x0, z0, x1, z1 = PARK.bounds
while n_tree < 950 and tries < 20000:
    tries += 1; x, z = rnd.u(x0, x1), rnd.u(z0, z1)
    if not tp.contains(Point(x, z)) or math.hypot(x - PEAK[0], z - PEAK[1]) < 24 or TL.distance(Point(x, z)) < 13: continue
    y = hill_h(x, z); r = rnd.u(3.2, 5.6)
    blob(hill, x, y + r * 0.55, z, r, mix(FOREST[rnd.i(3)], H("#2f5a2a"), rnd.u(0, 0.35)), seg=5); n_tree += 1
tick("trees"); print("trees", n_tree)

# ── 둘레 건물 (OSM 건물 자리, 높이는 층수·쓰임새로 어림) ───────────────────────
TPARK = W.P(126.596567, 37.471462)
SUN = np.array([-0.55, 0.62])
WALLS = {"industrial": ["#aab4b8", "#c7c2b3", "#b4b8ad", "#a3adb0", "#d2cdbf"], "storage_tank": ["#e9ebe7", "#dfe3e1"],
         "apartments": ["#e8e2d6", "#ddd6c8"], "default": ["#d9d0c1", "#cfc6b6", "#e3dccd", "#c9beac", "#bfc6c9"]}
ROOFC = {"industrial": ["#868f92", "#8a8f86", "#7c8689"], "default": ["#8c8a84", "#9a8f80", "#7f8a8c"]}
GLASSW = H("#46667c")                                                               # 창: 살짝 반짝이는 유리
track_buf = prep(TL.buffer(5.0)); landp = prep(LAND.buffer(3.0))
nb = 0
for e in ld("wolmi-buildings-osm.json"):
    t = e.get("tags", {}); kind = t.get("building", "yes")
    if kind in ("train_station",) or len(e.get("geometry", [])) < 4: continue
    pts = geo(e)
    try: poly = orient(Polygon(pts).buffer(0), 1.0)
    except Exception: continue
    if poly.geom_type != "Polygon" or poly.area < 15 or poly.area > 60000: continue
    cx, cz = poly.centroid.x, poly.centroid.y
    if track_buf.intersects(poly) or PARK.contains(poly.centroid) or math.hypot(cx - TPARK[0], cz - TPARK[1]) < 80 or not landp.contains(poly.centroid): continue
    lv = t.get("building:levels"); hg = t.get("height")
    try: Hb = float(hg) if hg else float(lv) * 3.3 + 0.6 if lv else None
    except ValueError: Hb = None
    if Hb is None:
        Hb = {"industrial": rnd.u(8, 15), "storage_tank": rnd.u(12, 19), "apartments": rnd.u(28, 45), "roof": 5.0, "warehouse": rnd.u(9, 13),
              "school": 14.0, "hotel": 24.0, "office": 20.0, "retail": 9.0}.get(kind, rnd.u(6, 13) if poly.area < 400 else rnd.u(9, 16))
    fam = kind if kind in WALLS else "default"
    wall = H(rnd.pick(WALLS[fam])); roof = H(rnd.pick(ROOFC.get(fam, ROOFC["default"]))) if kind != "storage_tank" else mix(wall, H("#9aa0a2"), 0.25)
    if kind == "storage_tank":
        r = math.sqrt(poly.area / math.pi); sc.cyl((cx, cz), r, r, LY, LY + Hb, wall, seg=16, top=roof)
        sc.cyl((cx, cz), r * 1.002, r * 1.002, LY + Hb * 0.35, LY + Hb * 0.38, H("#c9cfd0"), seg=16, cap=False); nb += 1; continue
    y0, y1 = LY, LY + Hb
    if kind == "roof": y0 = LY + Hb - 0.4
    a = list(poly.exterior.coords)
    for k in range(len(a) - 1):
        (xa, za), (xb, zb) = a[k], a[k + 1]; d = np.array([xb - xa, zb - za]); L = np.linalg.norm(d)
        if L < 0.2: continue
        nrm = np.array([d[1], -d[0]]) / L; lit = 0.86 + 0.14 * float(nrm @ SUN)
        col = mix(H("#000000"), wall, lit) if lit < 1 else wall
        sc.quad(np.array([xa, y0, za]), np.array([xb, y0, zb]), np.array([xb, y1, zb]), np.array([xa, y1, za]), col)
        if kind in ("roof",) or L < 4.5: continue
        o = nrm * 0.05; u = d / L
        if fam == "industrial":                                                            # 공장·창고: 높은 띠 창 한 줄과 셔터 색 띠
            sc.quad(np.array([xa + u[0] * 0.8 + o[0], y1 - 2.0, za + u[1] * 0.8 + o[1]]), np.array([xb - u[0] * 0.8 + o[0], y1 - 2.0, zb - u[1] * 0.8 + o[1]]),
                    np.array([xb - u[0] * 0.8 + o[0], y1 - 1.2, zb - u[1] * 0.8 + o[1]]), np.array([xa + u[0] * 0.8 + o[0], y1 - 1.2, za + u[1] * 0.8 + o[1]]), mix(wall, GLASSW, 0.55))
        else:                                                                              # 층마다 창 띠
            for f in range(int((Hb - 1.0) // 3.3)):
                yb = LY + f * 3.3 + 1.1
                sc.quad(np.array([xa + u[0] * 0.7 + o[0], yb, za + u[1] * 0.7 + o[1]]), np.array([xb - u[0] * 0.7 + o[0], yb, zb - u[1] * 0.7 + o[1]]),
                        np.array([xb - u[0] * 0.7 + o[0], yb + 1.3, zb - u[1] * 0.7 + o[1]]), np.array([xa + u[0] * 0.7 + o[0], yb + 1.3, za + u[1] * 0.7 + o[1]]), GLASSW)
    simple = poly.simplify(0.3)
    try: tris = list(shapely.constrained_delaunay_triangles(simple).geoms)
    except Exception: tris = []
    for tr in tris:
        q = list(tr.exterior.coords)[:3]; sc.tri(*[np.array([x, y1, z]) for x, z in q], roof)
    if kind == "roof":
        for (x, z) in a[:-1:max(1, len(a) // 4)]: sc.beam(np.array([x, LY, z]), np.array([x, y0, z]), 0.25, 0.25, H("#9a9b97"))
    nb += 1
tick("buildings"); print("buildings", nb)

# ── 움직이는 조각: 열차 세 편성(두 칸씩), 갈매기 ─────────────────────────────
def car_local(front, back):
    mm = Mesh(); W.car_mesh(mm, lambda u, v, y: np.array([u, 0.16 + y, v]), front, back); return mm
CF, CR = car_local(True, False), car_local(False, True)
# 두 칸 사이 이음 막(뒤 칸 앞에 붙여요)
GANG = Mesh(); GANG.box((W.CAR_L / 2 + W.GAP / 2, 0.16 + 0.7, 0.0), (W.GAP + 0.1, 2.4, 1.9), C["dark"])
append(CR, GANG)
PARTS = []
OFF = W.CAR_L / 2 + W.GAP / 2
for k in range(3):
    s0 = (W.ST["bada"] + k * W.LEN / 3.0) % W.LEN
    for nm, mesh, off in (("a", CF, OFF), ("b", CR, -OFF)):
        p, t, sd = W.at(s0 + off); yaw = math.atan2(-t[1], t[0])
        PARTS.append((f"train{k}{nm}", "car" + nm, mesh, (float(p[0]), W.h_at(s0 + off), float(p[1])), yaw, {"kind": "railcar", "train": k, "off": round(off, 3), "s0": round(s0, 1)}))
def build(fn, *a):
    g = Mesh(); fn(g, *a); return g
GB = scaled(build(gull_body), 1.4); GW = {s: scaled(build(gull_wing, s), 1.4) for s in (-1, 1)}
for k, (s, r, hh) in enumerate([(1350, 16, 16), (1800, 12, 14), (2100, 18, 18), (2600, 14, 15), (3000, 20, 17), (3400, 15, 14), (4100, 13, 18)]):
    p, t, sd = W.at(s); q = p + sd * rnd.u(-30, 30)
    PARTS.append((f"gull{k}", "gull", GB, (float(q[0]), 0.0, float(q[1])), 0.0, {"kind": "fly", "r": r, "h": hh, "speed": 0.26 + 0.04 * (k % 3), "phase": k * 0.41}))
    for sgn in (-1, 1):
        PARTS.append((f"gull{k}w{sgn}", f"wing{sgn}", GW[sgn], (float(q[0]), 0.0, float(q[1])), 0.0,
                      {"kind": "flap", "boat": f"gull{k}", "pivot": [0.03, 0.06, 0.1 * sgn], "phase": k + (np.pi if sgn < 0 else 0)}))

# ── 철길 자료: 4 m 마다 [x, 바닥판 높이, z] 와 정차역 ──────────────────────────
STEP = 4.0
ss = np.arange(0, W.LEN, STEP)
RAIL = [[round(float(W.at(s)[0][0]), 2), round(W.h_at(s), 2), round(float(W.at(s)[0][1]), 2)] for s in ss]
STOPS = [
    {"s": W.ST["bada"], "name": "월미바다역"},
    {"s": W.ST["park"], "name": "월미공원역", "land": "land-park", "board": True},
    {"s": W.ST["culture"], "name": "월미문화의거리역", "land": "land-culture", "board": True},
    {"s": W.ST["museum"], "name": "박물관역", "land": "land-museum", "board": True},
    {"s": W.ST["park2"], "name": "월미공원역", "land": "land-park2", "last": True},
    {"s": round(float(W.LEN - 32.0), 1), "name": "월미바다역", "end": True},
]
extras = {
    "water": -0.75, "cell": 0.5, "spots": SPOTS, "ground": False,
    "sea": {"rect": [-7000.0, -7000.0, 7000.0, 7000.0], "y": -0.75, "color": "#5f8796"},
    "backdrop": "hills", "backdropArc": [1.9, 4.6],
    "rail": {"pts": RAIL, "step": STEP, "len": round(float((len(ss) - 1) * STEP), 1), "stops": STOPS, "roof": 3.78},
}
out = sys.argv[1] if len(sys.argv) > 1 else "seatrain.glb"
tick("parts"); print("tris: stations", len(ws.i) // 3, "props", len(wp.i) // 3, "rail", len(rl.i) // 3, "city", len(sc.i) // 3, "land", len(land.i) // 3, "hill", len(hill.i) // 3)
# 칸마다 그늘 굽기: 넓은 장면이라 칸이 많아서, 멀리 보이기만 하는 땅·건물은 굽지 않고(빛 방향 음영만), 철길·산은 점 수를 줄여 구워요.
import glbkit
BAKE = {"seatrain-walk": ("1", "1200000"), "seatrain-props": ("1", "600000"), "seatrain-nowalk-rail": ("1", "350000"),
        "seatrain-nowalk-hill": ("1", "300000"), "seatrain-nowalk-city": ("0", None), "seatrain-nowalk-land": ("0", None)}
_pack0 = glbkit._pack
def _pack_tuned(mesh, name):
    b, pts = BAKE.get(name.rsplit(" ", 1)[0], ("1", None)); os.environ["GLB_BAKE"] = b
    if pts: os.environ["GLB_AO_POINTS"] = pts
    else: os.environ.pop("GLB_AO_POINTS", None)
    return _pack0(mesh, name)
glbkit._pack = _pack_tuned
save_tile_groups([(ws, "seatrain-walk", 200.0), (wp, "seatrain-props", 120.0), (rl, "seatrain-nowalk-rail", 300.0), (hill, "seatrain-nowalk-hill", 400.0),
                  (sc, "seatrain-nowalk-city", 400.0), (land, "seatrain-nowalk-land", 700.0)], out, "seatrain-walk")
os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None); tick("saved walk model")
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "seatrain-movers.glb"), "seatrain movers", extras)
print("spots", SPOTS)
