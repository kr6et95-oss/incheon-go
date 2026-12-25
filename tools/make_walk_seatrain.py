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
from glbkit import Mesh, hexcol, mix, save_parts, save_tile_groups, foliage_on, tree_mark, bush_mark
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
    p, t, sd = W.at(s); q = p + sd * 2.7; SPOTS[key] = sp([q[0], W.h_at(s) + 0.95, q[1]])   # 창밖 눈높이에 떠 있어요(열차 안에서 주워요)

# 승강장 소품: 의자와 기다리는 사람
def plat_bench(mm, x, z, yaw, y):
    """(다듬기) 승강장 의자: 은색 다리 두 개 위 가로대에 파란 의자 넷(등받이 둥글게) — walkkit.bench 와 같은 방향(앉으면 +v 를 봐요)."""
    c, s_ = math.cos(yaw), math.sin(yaw)
    def P(u, v, yy): return np.array([x + u * c + v * s_, y + yy, z - u * s_ + v * c])
    def ob(u0, u1, v0, v1, y0, y1, col):
        A = [P(u0, v0, y0), P(u1, v0, y0), P(u1, v1, y0), P(u0, v1, y0)]; B = [P(u0, v0, y1), P(u1, v0, y1), P(u1, v1, y1), P(u0, v1, y1)]
        for j in range(4): mm.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], col)
        mm.quad(*B, col); mm.quad(*A, col)
    steel, seat, seat2 = H("#c9ced2"), H("#2f7fc4"), H("#246aa8")
    for u in (-0.7, 0.7): ob(u - 0.04, u + 0.04, -0.2, 0.2, 0.0, 0.36, steel); ob(u - 0.06, u + 0.06, -0.24, 0.24, 0.0, 0.03, steel)
    ob(-0.95, 0.95, -0.05, 0.05, 0.33, 0.39, steel)
    for k in range(4):
        u0 = -0.92 + k * 0.47; u1 = u0 + 0.42
        ob(u0, u1, -0.2, 0.22, 0.39, 0.45, seat); ob(u0, u1, -0.25, -0.2, 0.45, 0.82, seat2)
def deco_station(s, vs, n_people):
    Wf, t, sd, p = W.frame_at(s); h = W.h_at(s) + 0.75; yaw_t = math.atan2(-t[1], t[0])
    for u in (-14.0, -4.0, 6.0):
        for v in vs[:1]:
            a = Wf(u, v, h); plat_bench(wp, a[0], a[2], yaw_t + (math.pi / 2 if v > 0 else -math.pi / 2), y=h)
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

LANDC = [H("#8b8a86"), H("#747675"), H("#93918b"), H("#7f9a58")]               # 시멘트 마당, 아스팔트, 밝은 바닥, 풀밭
def land_col(x, z, y):
    k = noise(x, z, 1.7) * 0.5 + 0.5; c = mix(LANDC[0], LANDC[1], k)
    c = mix(c, LANDC[2], max(0.0, noise(z, x, 3.1)) * 0.7)
    g = max(0.0, noise(x * 0.8 + 300, z * 0.8 - 200, 2.2) - 0.45) * 1.6                 # 군데군데 풀밭·화단
    d = PARK.distance(Point(x, z))                                                     # 월미산 둘레는 숲 가장자리처럼 푸르게
    g = max(g, 1.0 - d / 45.0)
    return mix(c, LANDC[3], min(1.0, g))
_c, _s = math.cos(math.radians(12.7)), math.sin(math.radians(12.7)); _o = W.P(126.602122, 37.465636)      # 갑문 관제타워 자리와 갑거 방향
def lock_rect(u0, v0, u1, v1): return Polygon([(_o[0] + u * _c - v * _s, _o[1] + u * _s + v * _c) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
LAND_FILL = LAND.difference(lock_rect(-256, -74, 296, 88))                             # 갑문 자리의 땅은 비워요: 갑문 모형(둘레 랜드마크)·갑문 장면이 그 자리에 앉아요
fill(land, LAND_FILL, 50.0, lambda x, z: LY, land_col); tick("land fill")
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
            r = rnd.u(1.9, 2.6)
            if foliage_on(): rnd.i(4); rnd.u(0, 0.3); tree_mark(sc, x, LY, z, 2.4 + r * 1.9, ("zelkova", "ginkgo", "plane")[int(abs(x + z)) % 3]); continue
            sc.cyl((x, z), 0.16, 0.13, LY, LY + 1.6, H("#6b5040"), seg=5)
            blob(sc, x, LY + 1.6 + r * 0.8, z, r, mix(FOREST[rnd.i(4)], H("#7aa04f"), rnd.u(0, 0.3)), seg=5)
# ── 월미산: 꼭대기(전망대)로 갈수록 높아지는 숲 덮인 산. 철길 둘레는 낮게 깎아 기둥이 묻히지 않게 ─────
HM = 98.0
PB = PARK.exterior
def hill_h(x, z):
    pt = Point(x, z); dE = PB.distance(pt) if PARK.contains(pt) else 0.0
    dP = math.hypot(x - PEAK[0], z - PEAK[1])
    if dP < 20: return LY + HM
    dq = dP - 20; f = dE / (dE + dq * dq / (dq + 30) + 1e-6)                                     # 꼭대기 마당 가장자리는 둥글게(바로 벼랑이 되지 않게) 이어져요
    nw = min(1.0, (dP - 20) / 60.0); h = HM * (f ** 0.85) * (1 + 0.07 * noise(x, z, 1.3) * nw * nw * (3 - 2 * nw))      # 꼭대기 마당 둘레는 울퉁불퉁함을 줄여 길이 매끈하게 이어져요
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
    if foliage_on():                                                                       # 월미산 숲: 갈잎나무와 소나무·벚나무가 섞여 자라요
        rnd.i(3); rnd.u(0, 0.35); q = int(abs(x * 3 + z * 7)) % 10; tree_mark(hill, x, y - 0.3, z, 4.5 + r * 1.35, "zelkova" if q < 4 else "pine" if q < 7 else "cherry" if q < 8 else "maple" if q < 9 else "blossom", post=False); n_tree += 1; continue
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
import wolmi_env as ENV
BLOCKS, OSM_POLYS = [], []                                                       # 네모난 건물은 상자 자료로(창·셔터·간판·지붕은 엔진이 그려요)
# (다듬기) 월미도 문화의거리(월미문화로) 가게 건물: 길 쪽 벽에 가게 유리·줄무늬 차양·테 두른 색 간판, 지붕 둘레 갓돌.
# 새 장식은 따로 만든 난수(drng)만 써서 원래 rnd 뽑는 순서(건물 높이·색)는 그대로예요.
drng = np.random.default_rng(1234)
CULT = LineString(geo({e["id"]: e for e in ld("wolmi-coast-osm.json")}[231020887]))
SIGNC = [H(c) for c in ("#e2413b", "#2f7fe0", "#ffd23a", "#7ccf3a", "#ff5f9e", "#8a5fd1", "#ff8a2a", "#1f9e8f")]
AWNC = [H(c) for c in ("#e2413b", "#2f7fe0", "#ff8a2a", "#1f9e8f", "#ff5f9e")]
n_shop = 0
GLYPH_BLOCKS = [[(0.05, 0.15, 0.55, 0.27), (0.05, 0.73, 0.55, 0.85), (0.05, 0.15, 0.17, 0.85), (0.43, 0.15, 0.55, 0.85), (0.72, 0.05, 0.84, 0.95), (0.84, 0.44, 0.97, 0.56)],
                [(0.05, 0.05, 0.95, 0.17), (0.44, 0.17, 0.56, 0.4), (0.2, 0.55, 0.8, 0.67), (0.44, 0.67, 0.56, 0.95)],
                [(0.05, 0.83, 0.55, 0.95), (0.43, 0.3, 0.55, 0.95), (0.74, 0.05, 0.86, 0.95)],
                [(0.1, 0.45, 0.22, 0.95), (0.1, 0.45, 0.9, 0.57), (0.05, 0.08, 0.95, 0.2)]]
def shop_front(xa, za, xb, zb, nrm, y_top, wall):
    """길을 보는 벽 한 면(a→b, 바깥 법선 nrm)에 1층 가게 유리·차양·간판을 붙여요."""
    d = np.array([xb - xa, zb - za]); L = float(np.linalg.norm(d)); u = d / L
    def Q(s_, o_, y): q = np.array([xa, za]) + u * s_ + nrm * o_; return np.array([q[0], y, q[1]])
    nseg = max(1, int(L // 7.0)); segL = L / nseg
    for k in range(nseg):
        s0, s1 = k * segL + 0.35, (k + 1) * segL - 0.35
        if s1 - s0 < 2.0: continue
        sc.quad(Q(s0, 0.04, LY + 0.3), Q(s1, 0.04, LY + 0.3), Q(s1, 0.04, LY + 2.7), Q(s0, 0.04, LY + 2.7), GLASSW)            # 가게 유리
        for s_ in np.linspace(s0, s1, max(2, int((s1 - s0) / 1.6) + 1)):                                                      # 유리 문살
            sc.quad(Q(s_ - 0.04, 0.07, LY + 0.3), Q(s_ + 0.04, 0.07, LY + 0.3), Q(s_ + 0.04, 0.07, LY + 2.7), Q(s_ - 0.04, 0.07, LY + 2.7), H("#e9ecec"))
        if y_top < 5.0: continue
        ca, cb = AWNC[int(drng.integers(len(AWNC)))], H("#f6f6f2"); n_ = max(3, int((s1 - s0) / 0.55))     # 줄무늬 차양 + 물결 띠
        for j in range(n_):
            sa, sb = s0 + (s1 - s0) * j / n_, s0 + (s1 - s0) * (j + 1) / n_; c = ca if j % 2 else cb
            sc.quad(Q(sa, 0.05, LY + 3.05), Q(sb, 0.05, LY + 3.05), Q(sb, 1.1, LY + 2.65), Q(sa, 1.1, LY + 2.65), c)
            sc.quad(Q(sa, 1.1, LY + 2.65), Q(sb, 1.1, LY + 2.65), Q(sb, 1.1, LY + 2.45), Q(sa, 1.1, LY + 2.45), c)
            sc.tri(Q(sa, 1.1, LY + 2.45), Q(sb, 1.1, LY + 2.45), Q((sa + sb) / 2, 1.1, LY + 2.3), c)
        sg = SIGNC[int(drng.integers(len(SIGNC)))]; y0, y1 = LY + 3.3, LY + min(4.6, y_top - 0.4)                              # 테 두른 간판 + 글자 덩이
        if y1 - y0 < 0.6: continue
        sc.quad(Q(s0, 0.12, y0), Q(s1, 0.12, y0), Q(s1, 0.12, y1), Q(s0, 0.12, y1), H("#f6f6f2"))
        sc.quad(Q(s0, 0.0, y1), Q(s1, 0.0, y1), Q(s1, 0.12, y1), Q(s0, 0.12, y1), H("#f6f6f2"))
        sc.quad(Q(s0, 0.0, y0), Q(s1, 0.0, y0), Q(s1, 0.12, y0), Q(s0, 0.12, y0), H("#f6f6f2"))
        sc.quad(Q(s0 + 0.12, 0.135, y0 + 0.12), Q(s1 - 0.12, 0.135, y0 + 0.12), Q(s1 - 0.12, 0.135, y1 - 0.12), Q(s0 + 0.12, 0.135, y1 - 0.12), sg)
        tc = H("#ffffff") if sg[0] + sg[1] + sg[2] < 2.0 else H("#2e3338"); nl = int(drng.integers(2, 5)); gw = min(0.75, (s1 - s0 - 0.6) / nl)
        hh = (y1 - y0) * 0.5; ym = (y0 + y1) / 2; sx = (s0 + s1) / 2 - gw * nl / 2
        for g in range(nl):                                                                                                   # 한글처럼 보이는 획 덩이 (ㅁㅏ·소·기·느 꼴)
            ga = sx + g * gw + gw * 0.1; cw = gw * 0.8; yb_ = ym - hh / 2
            for (rx0, ry0, rx1, ry1) in GLYPH_BLOCKS[int(drng.integers(len(GLYPH_BLOCKS)))]:
                sc.quad(Q(ga + rx0 * cw, 0.15, yb_ + ry0 * hh), Q(ga + rx1 * cw, 0.15, yb_ + ry0 * hh), Q(ga + rx1 * cw, 0.15, yb_ + ry1 * hh), Q(ga + rx0 * cw, 0.15, yb_ + ry1 * hh), tc)
def maritime_museum(poly):
    """국립인천해양박물관(2024년 12월 개관): 물결처럼 겹친 흰 띠 지붕과 통유리, 바다 쪽 계단 마당. 사진을 눈으로 보고 큰 짜임만 어림했어요."""
    WH, WH2, GL, GL2, DK = H("#f3f4f1"), H("#dfe3e2"), H("#5b8296"), H("#48697c"), H("#c9c4b6")
    def ring(pg, n=96):
        r = pg.exterior; return [np.array(r.interpolate(k / n, normalized=True).coords[0]) for k in range(n)]
    def band(pg0, y0, pg1, y1, col, alt=None):
        a, b = ring(pg0), ring(pg1); s = min(range(len(b)), key=lambda q: np.hypot(*(b[q] - a[0]))); b = b[s:] + b[:s]
        for k in range(len(a)):
            j = (k + 1) % len(a); sc.quad(np.array([a[k][0], y0, a[k][1]]), np.array([a[j][0], y0, a[j][1]]), np.array([b[j][0], y1, b[j][1]]), np.array([b[k][0], y1, b[k][1]]), alt if alt and k % 3 == 0 else col)
    def cap(pg, y, col):
        for tr in shapely.constrained_delaunay_triangles(pg.simplify(0.4)).geoms: sc.tri(*[np.array([x, y, z]) for x, z in list(tr.exterior.coords)[:3]], col)
    base = orient(Polygon(poly.buffer(6).simplify(.5).exterior), 1.0).buffer(3).buffer(-3); band(base, LY, base, LY + 1.4, DK); cap(base, LY + 1.4, H("#d8d2c4"))
    body = orient(Polygon(poly.simplify(.5).exterior), 1.0).buffer(4).buffer(-4); y = LY + 1.4
    for f, (out_, hgt) in enumerate(((0.0, 5.2), (2.4, 4.8), (4.2, 4.6), (1.0, 4.4))):
        g_in = body.buffer(out_ - 2.2 - (4 if f == 3 else 0)); g_out = body.buffer(out_ - (4 if f == 3 else 0))
        if g_in.geom_type != "Polygon" or g_out.geom_type != "Polygon": continue
        band(g_in, y, g_in, y + hgt - 1.3, GL, GL2); band(g_in, y + hgt - 1.3, g_out, y + hgt - 1.1, WH2); band(g_out, y + hgt - 1.1, g_out.buffer(.3), y + hgt - .1, WH); cap(g_out.buffer(.3), y + hgt - .1, WH2 if f < 3 else WH); y += hgt
    c = body.centroid
    for k in range(-2, 3): sc.box((c.x + k * 9, y - .1, c.y), (6.5, .25, 12), H("#2c3f55"))                                  # 지붕 태양광 판
for e in ld("wolmi-buildings-osm.json"):
    if e.get("id") == 1185563286: _mm = Polygon(geo(e)).buffer(0); OSM_POLYS.append(_mm); maritime_museum(_mm); nb += 1; continue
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
    OSM_POLYS.append(poly); box_ = ENV.rect_of(poly) if kind not in ("roof", "school") else None
    if box_:
        ty = 5 if fam == "industrial" or kind == "warehouse" else 0 if kind == "apartments" else 1 if kind in ("office", "hotel") else 2 if Hb < 22 else 1
        pal = ENV.SHED if ty == 5 else ENV.APT if ty == 0 else ENV.OFF if ty == 1 else ENV.LOW; k_ = int(abs(cx * 3.1 + cz * 5.7)); x_, z_, w_, d_, a_ = box_
        BLOCKS.append([x_, z_, w_, d_, round(Hb, 1), ty, 1 + k_ % 97, pal[k_ % len(pal)], a_]); nb += 1
        if fam != "industrial" and CULT.distance(poly) < 30.0:                                                # 문화의거리 가게: 길 쪽 벽에 차양·간판을 덧붙여요
            rr = math.radians(a_); cc, ss_ = math.cos(rr), math.sin(rr); cn = [(x_ + u * cc + v * ss_, z_ - u * ss_ + v * cc) for u, v in ((-w_ / 2, -d_ / 2), (w_ / 2, -d_ / 2), (w_ / 2, d_ / 2), (-w_ / 2, d_ / 2))]
            for (xa, za), (xb, zb) in zip(cn, cn[1:] + cn[:1]):
                d = np.array([xb - xa, zb - za]); L = float(np.linalg.norm(d)); nrm = np.array([d[1], -d[0]]) / L
                mid_ = Point((xa + xb) / 2 + nrm[0] * 0.5, (za + zb) / 2 + nrm[1] * 0.5); q_ = CULT.interpolate(CULT.project(mid_)); to = np.array([q_.x - mid_.x, q_.y - mid_.y]); dd = float(np.linalg.norm(to))
                if L > 4.0 and dd < 30 and (dd < 1e-6 or float(nrm @ (to / dd)) > 0.55): shop_front(xa, za, xb, zb, nrm, Hb, wall); n_shop += 1
        continue
    a = list(poly.exterior.coords)
    near_track = TL.distance(poly.centroid) < 160.0; is_shop = kind != "roof" and fam != "industrial" and CULT.distance(poly) < 30.0
    for k in range(len(a) - 1):
        (xa, za), (xb, zb) = a[k], a[k + 1]; d = np.array([xb - xa, zb - za]); L = np.linalg.norm(d)
        if L < 0.2: continue
        nrm = np.array([d[1], -d[0]]) / L; lit = 0.86 + 0.14 * float(nrm @ SUN)
        col = mix(H("#000000"), wall, lit) if lit < 1 else wall
        sc.quad(np.array([xa, y0, za]), np.array([xb, y0, zb]), np.array([xb, y1, zb]), np.array([xa, y1, za]), col)
        if kind != "roof" and fam != "industrial" and L > 2.0 and near_track:                                     # (다듬기) 지붕 둘레 갓돌 (철길에서 보이는 건물만)
            o2 = nrm * 0.18; cap = mix(wall, H("#ffffff"), 0.35)
            sc.quad(np.array([xa + o2[0], y1 - 0.45, za + o2[1]]), np.array([xb + o2[0], y1 - 0.45, zb + o2[1]]), np.array([xb + o2[0], y1 + 0.12, zb + o2[1]]), np.array([xa + o2[0], y1 + 0.12, za + o2[1]]), cap)
            sc.quad(np.array([xa, y1 + 0.12, za]), np.array([xb, y1 + 0.12, zb]), np.array([xb + o2[0], y1 + 0.12, zb + o2[1]]), np.array([xa + o2[0], y1 + 0.12, za + o2[1]]), cap)
        if is_shop and L > 4.0:
            mid_ = Point((xa + xb) / 2 + nrm[0] * 0.5, (za + zb) / 2 + nrm[1] * 0.5); q_ = CULT.interpolate(CULT.project(mid_))
            to = np.array([q_.x - mid_.x, q_.y - mid_.y]); dd = float(np.linalg.norm(to))
            if dd < 30 and (dd < 1e-6 or float(nrm @ (to / dd)) > 0.55): shop_front(xa, za, xb, zb, nrm, Hb, wall); n_shop += 1
        if kind in ("roof",) or L < 4.5: continue
        o = nrm * 0.05; u = d / L
        if fam == "industrial":                                                            # 공장·창고: 높은 띠 창 한 줄과 셔터 색 띠
            sc.quad(np.array([xa + u[0] * 0.8 + o[0], y1 - 2.0, za + u[1] * 0.8 + o[1]]), np.array([xb - u[0] * 0.8 + o[0], y1 - 2.0, zb - u[1] * 0.8 + o[1]]),
                    np.array([xb - u[0] * 0.8 + o[0], y1 - 1.2, zb - u[1] * 0.8 + o[1]]), np.array([xa + u[0] * 0.8 + o[0], y1 - 1.2, za + u[1] * 0.8 + o[1]]), mix(wall, GLASSW, 0.55))
        elif near_track or poly.area > 300:                                                # 층마다 창을 하나씩
            nw = max(1, int(L / 3.1)); GW = [GLASSW, H("#5d7d90"), H("#39566a"), H("#7c97a4")]
            for f in range(int((Hb - 1.0) // 3.3)):
                yb = LY + f * 3.3 + 1.1
                for w_i in range(nw):
                    s0 = (w_i + .5) * L / nw - .95; A_, B_ = np.array([xa, za]) + u * s0 + o, np.array([xa, za]) + u * (s0 + 1.9) + o; g_ = GW[int(abs(cx * 3 + f * 7 + w_i * 5 + k * 11)) % 4]
                    sc.quad(np.array([A_[0], yb, A_[1]]), np.array([B_[0], yb, B_[1]]), np.array([B_[0], yb + 1.45, B_[1]]), np.array([A_[0], yb + 1.45, A_[1]]), g_)
    simple = poly.simplify(0.3)
    try: tris = list(shapely.constrained_delaunay_triangles(simple).geoms)
    except Exception: tris = []
    for tr in tris:
        q = list(tr.exterior.coords)[:3]; sc.tri(*[np.array([x, y1, z]) for x, z in q], roof)
    if kind == "roof":
        for (x, z) in a[:-1:max(1, len(a) // 4)]: sc.beam(np.array([x, LY, z]), np.array([x, y0, z]), 0.25, 0.25, H("#9a9b97"))
    nb += 1
tick("buildings"); print("buildings", nb, "shop fronts", n_shop)

# ── 움직이는 조각: 열차 세 편성(두 칸씩), 갈매기 ─────────────────────────────
from figures import flat, superellipse
FLOOR = 0.75                                                                      # 칸 바닥(레일 위 기준 높이, 0.16 더하기 전)
IN = dict(wall=hexcol("#eef0ec"), low=hexcol("#a9bccb"), ceil=hexcol("#f7f7f3"), floor=hexcol("#6c737a"), seat=hexcol("#2f7fc4"),
          seat2=hexcol("#246aa8"), frame=hexcol("#c2c8cc"), dash=hexcol("#4a5058"), dash2=hexcol("#3a3f46"), screen=hexcol("#7fd0ff"), glass=hexcol("#3d5a6b"), glass2=hexcol("#46616f"), base=hexcol("#c9ced2"), pole=hexcol("#dfe3e6"), ad=hexcol("#ffb347"))
def car_walk(front, back):
    """걸어 보기용 한 칸: 지도용(W.car_mesh)과 같은 겉모양에, 창은 뚫어 유리(따로)로 끼우고, 안쪽 벽·바닥·의자·손잡이를 넣어요.
    사진(Wolmi Sea Train Car.jpg): 옆은 가운데 문 양쪽으로 큰 창, 앞뒤 끝은 큰 앞유리와 주황 테두리."""
    C = W.C; L = W.CAR_L; mm, gl = Mesh(), Mesh()
    def Wl(u, v, y): return np.array([u, 0.16 + y, v])
    xs, ys, ph = superellipse(W.CAR_W / 2, 1.45, n=28, p=5.0); y_c = 1.95
    us = np.linspace(-L / 2, L / 2, 31)
    def scl(u):
        k = 1.0
        for end, on in ((L / 2, front), (-L / 2, back)):
            d = abs(end - u)
            if on and d < 1.0: k = min(k, 0.80 + 0.20 * math.sqrt(max(0.0, 1 - ((1.0 - d) / 1.0) ** 2)))
        return k
    rings = [[(u, xs[j] * scl(u), y_c + ys[j] * (0.9 + 0.1 * scl(u))) for j in range(len(xs))] for u in us]
    def col(u, y, j):
        su = abs(u); side = abs(math.cos(ph[j])) > 0.55
        if y > 3.2: return C["white"], None
        if y < 0.62: return C["under"], None
        end_band = L / 2 - 0.55 < su < L / 2 - 0.25 or su > L / 2 - 0.12
        if end_band and side: return C["orange"], None
        if not side: return (C["white"] if y > 1.0 else C["under"]), None
        if abs(u) < 0.7 and y < 3.0: return (None, IN["glass2"]) if abs(u) > 0.05 else (C["frame"], None)        # 가운데 유리문
        if 1.55 < y < 3.05 and 0.85 < su < L / 2 - 0.65: return None, IN["glass"]                         # 큰 옆창
        if y < 1.7: return (C["sky"] if (int((u + 10) / 0.9) % 5) else C["sky2"]), None
        return C["white"], None
    def inner(y): return IN["ceil"] if y > 3.1 else (IN["wall"] if y > 1.25 else IN["low"])
    for a in range(len(rings) - 1):
        A, B = rings[a], rings[a + 1]; n = len(A)
        for j in range(n):
            j2 = (j + 1) % n; cu = (A[j][0] + B[j][0]) / 2; cy = (A[j][2] + A[j2][2]) / 2
            q = (Wl(*A[j]), Wl(*B[j]), Wl(*B[j2]), Wl(*A[j2]))
            c, g = col(cu, cy, j)
            if g is not None: gl.quad(*q, g); continue
            mm.quad(*q, c)
            if cy > FLOOR - 0.05:                                                                   # 안쪽 면: 조금 안으로 들여 겉면과 겹쳐 깜박이지 않게
                qi = [Wl(P[0], P[1] * 0.95, y_c + (P[2] - y_c) * 0.96) for P in (A[j], B[j], B[j2], A[j2])]
                mm.quad(qi[3], qi[2], qi[1], qi[0], inner(cy))
    for end, on, sg in ((L / 2, front, 1), (-L / 2, back, -1)):
        R = rings[-1] if sg > 0 else rings[0]
        if not on:
            flat(mm, [Wl(*q) for q in R], C["white"]); flat(mm, [Wl(q[0] - sg * 0.04, q[1] * 0.95, y_c + (q[2] - y_c) * 0.96) for q in R[::-1]], IN["wall"]); continue
        # 앞(뒤) 얼굴: 큰 앞유리(유리) + 주황 테두리 + 흰 둘레 — 가운데를 뚫어 밖이 보여요
        cyR = y_c
        def outline(half, y0, y1):
            out = []
            for (u, v, y) in R:
                q = math.atan2(y - cyR, v)
                cx = half * math.copysign(abs(math.cos(q)) ** 0.5, math.cos(q))
                cy = (y0 + y1) / 2 + (y1 - y0) / 2 * math.copysign(abs(math.sin(q)) ** 0.5, math.sin(q))
                out.append((end, cx, cy))
            return out
        rim, win = outline(0.9, 1.5, 3.15), outline(0.78, 1.68, 3.02)
        n = len(R)
        for j in range(n):
            j2 = (j + 1) % n
            for P_, Q_, cc in ((R, rim, C["white"]), (rim, win, C["orange"])):
                a, b, c2, d = Wl(*P_[j]), Wl(*P_[j2]), Wl(*Q_[j2]), Wl(*Q_[j])
                mm.quad(a, b, c2, d, cc)
                ins = lambda P: Wl(P[0] - sg * 0.04, P[1] * 0.95, y_c + (P[2] - y_c) * 0.96)
                mm.quad(ins(Q_[j]), ins(Q_[j2]), ins(P_[j2]), ins(P_[j]), IN["wall"] if cc == C["white"] else IN["frame"])
        flat(gl, [Wl(*q) for q in win], IN["glass"])
        for v in (-0.75, 0.75):
            c0 = Wl(end + sg * 0.12, v, 1.3); mm.box((c0[0], c0[1] - 0.1, c0[2]), (0.22, 0.2, 0.28), C["lamp"])
        mm.quad(Wl(end + sg * 0.03, -0.9, 0.7), Wl(end + sg * 0.03, 0.9, 0.7), Wl(end + sg * 0.03, 0.9, 1.05), Wl(end + sg * 0.03, -0.9, 1.05), C["frame"])
        mm.box((end - sg * 0.32, 0.16 + FLOOR, 0.0), (0.5, 0.78, 1.7), IN["dash"], top=IN["dash2"])                   # 앞유리 아래 운전대(무인 열차라 계기판만)
        for v in (-0.35, 0.35): mm.box((end - sg * 0.38, 0.16 + FLOOR + 0.78, v), (0.22, 0.03, 0.3), IN["screen"])
    # 지붕 위 주황 상자, 바퀴 덮개 (지도용과 같아요)
    for u0 in (-L / 4 - 0.6, L / 4 - 0.6):
        mm.box((u0 + 0.7, 0.16 + 3.42, 0.0), (1.4, 0.3, 1.24), C["orange2"], top=C["orange"])
    for u0 in (-L / 2 + 1.0, L / 2 - 2.6):
        mm.box((u0 + 0.8, 0.16 + 0.12, 0.0), (1.6, 0.5, 2.0), C["dark"])
    # 안: 바닥, 창을 등진 긴 의자(양쪽), 문 옆 손잡이 기둥, 천장 손잡이 봉, 창 위 안내판
    fy = 0.16 + FLOOR; hw = W.CAR_W / 2 - 0.12
    mm.quad((-L / 2 + 0.15, fy, hw), (L / 2 - 0.15, fy, hw), (L / 2 - 0.15, fy, -hw), (-L / 2 + 0.15, fy, -hw), IN["floor"])
    u_end = L / 2 - (1.0 if front or back else 0.35)
    for sv in (-1, 1):
        for ua, ub in ((-u_end, -0.85), (0.85, u_end)):
            if (front and ub == u_end) or (back and ua == -u_end):                                  # 운전석 쪽 끝은 비워 앞을 보게
                if front and ub == u_end: ub -= 1.25
                if back and ua == -u_end: ua += 0.6
            uc, ln = (ua + ub) / 2, ub - ua
            mm.box((uc, fy, sv * (hw - 0.27)), (ln, 0.44, 0.5), IN["base"])
            mm.box((uc, fy + 0.44, sv * (hw - 0.27)), (ln - 0.06, 0.12, 0.54), IN["seat2"], top=IN["seat"])
            mm.box((uc, fy + 0.56, sv * (hw - 0.04)), (ln - 0.06, 0.62, 0.1), IN["seat"])
        for u in (-0.75, 0.75): mm.cyl((u, sv * 0.62), 0.035, 0.035, fy, 0.16 + 3.15, IN["pole"], seg=8, cap=False)
        mm.beam(np.array([-L / 2 + 0.6, 0.16 + 3.0, sv * 0.6]), np.array([L / 2 - 0.6, 0.16 + 3.0, sv * 0.6]), 0.05, 0.05, IN["pole"])
        mm.box((0.0, 0.16 + 3.04, sv * (hw - 0.05)), (1.3, 0.16, 0.04), IN["ad"])
    return mm, gl
(CF, GF), (CR, GR) = car_walk(True, False), car_walk(False, True)
# 두 칸 사이 이음 막(뒤 칸 앞에 붙여요)
GANG = Mesh(); GANG.box((W.CAR_L / 2 + W.GAP / 2, 0.16 + 0.7, 0.0), (W.GAP + 0.1, 2.4, 1.9), C["dark"])
append(CR, GANG)
PARTS = []
OFF = W.CAR_L / 2 + W.GAP / 2
for k in range(3):
    s0 = (W.ST["bada"] + k * W.LEN / 3.0) % W.LEN
    for nm, mesh, gmesh, off in (("a", CF, GF, OFF), ("b", CR, GR, -OFF)):
        p, t, sd = W.at(s0 + off); yaw = math.atan2(-t[1], t[0]); pos = (float(p[0]), W.h_at(s0 + off), float(p[1]))
        PARTS.append((f"train{k}{nm}", "car" + nm, mesh, pos, yaw, {"kind": "railcar", "train": k, "off": round(off, 3), "s0": round(s0, 1)}))
        PARTS.append((f"train{k}{nm}glass", "glass" + nm, gmesh, pos, yaw, {"kind": "glass", "boat": f"train{k}{nm}", "pivot": [0, 0, 0]}))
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
    {"s": W.ST["bada"], "name": "월미바다역", "en": "Wolmi Bada"},
    {"s": W.ST["park"], "name": "월미공원역", "land": "land-park", "en": "Wolmi Park", "board": True},
    {"s": W.ST["culture"], "name": "월미문화의거리역", "en": "Wolmi Culture Street", "land": "land-culture", "board": True},
    {"s": W.ST["museum"], "name": "박물관역", "en": "Museum", "land": "land-museum", "board": True},
    {"s": W.ST["park2"], "name": "월미공원역", "land": "land-park2", "en": "Wolmi Park", "last": True},
    {"s": round(float(W.LEN - 32.0), 1), "name": "월미바다역", "en": "Wolmi Bada", "end": True},
]
def rail_extras(boardable=True):
    """게임이 열차를 움직이는 자료. boardable=False 면 승강장 없이 지나가기만 해요(다른 월미도 장면)."""
    stops = STOPS if boardable else [{k: v for k, v in st.items() if k in ("s", "name", "en", "end")} for st in STOPS]
    return {"pts": RAIL, "step": STEP, "len": round(float((len(ss) - 1) * STEP), 1), "stops": stops, "roof": 3.78, "seat": [round(OFF + 2.2, 2), round(0.16 + FLOOR, 2)]}
# 바다 건너 풍경(보이게 당겨 놓은 어림 배치): 서쪽의 영종도(백운산 능선과 하늘도시 아파트), 북서쪽의 작은 섬 물치도, 남서쪽 멀리 인천대교
FAR_VIEW = {"from": [0, 0], "seaY": -1.2, "mist": .32, "far": True,
            "islands": [{"x": -5300, "z": -700, "rx": 1500, "rz": 620, "h": 215, "yaw": .2}, {"x": -4300, "z": -1300, "rx": 1500, "rz": 420, "h": 62, "yaw": .25}, {"x": -4900, "z": 900, "rx": 1500, "rz": 430, "h": 74, "yaw": -.25}, {"x": -1500, "z": -2900, "rx": 270, "rz": 190, "h": 58}],
            "towers": [[-3827, -719, 28, 21, 93], [-3778, -1125, 40, 21, 73], [-4180, -1297, 38, 24, 79], [-4581, -1311, 36, 19, 79], [-3943, -1116, 32, 26, 74], [-4667, -1090, 27, 28, 64], [-3454, -971, 36, 27, 72], [-3861, -1113, 31, 29, 53], [-4428, -1146, 30, 27, 57], [-4272, -1282, 25, 25, 92], [-3674, -765, 42, 25, 94], [-4259, -1243, 41, 23, 75], [-3579, -933, 27, 26, 92], [-4071, -1003, 44, 25, 80], [-4152, -1253, 35, 26, 66], [-4077, -1154, 40, 29, 82], [-3904, -1025, 24, 22, 69], [-3934, -1106, 32, 24, 67], [-3599, -1459, 29, 28, 73], [-3379, -887, 24, 21, 58], [-3967, -1124, 36, 23, 58], [-4600, -1305, 28, 24, 84]],
            "bridge": {"line": [[-5000, 2300], [-3600, 3350], [-2700, 3950], [-900, 4700]], "y": 38, "pylons": [[-3500, 3420, 150, -.62], [-2800, 3890, 150, -.60]]}}
def base_extras(spots, boardable=True):
    return {"water": -0.75, "cell": 0.5, "spots": spots, "ground": False,
            "sea": {"rect": [-7000.0, -7000.0, 7000.0, 7000.0], "y": -0.75, "color": "#5f8796"},
            "backdrop": "hills", "backdropArc": [1.9, 4.6], "rail": rail_extras(boardable), "farView": FAR_VIEW, "blocks": BLOCKS, "cars": CARS, "groves": GROVES}

# 칸마다 그늘 굽기: 넓은 장면이라 칸이 많아서, 멀리 보이기만 하는 땅·건물은 굽지 않고(빛 방향 음영만), 철길·산은 점 수를 줄여 구워요.
ENV_BAKE = {"walk": ("1", "1200000"), "props": ("1", "600000"), "nowalk-rail": ("1", "350000"), "nowalk-stations": ("1", "350000"),
            "nowalk-props": ("1", "200000"), "nowalk-hill": ("1", "300000"), "nowalk-city": ("0", None), "nowalk-land": ("0", None)}
def save_scene(out, base, groups, parts, extras, bake=None):
    """groups: [(mesh, 이름 뒤쪽(walk·props·nowalk-…), 칸 크기)]. 움직이는 조각은 같은 폴더의 {base}-movers.glb 로 저장해요."""
    import glbkit
    bk = dict(ENV_BAKE); bk.update(bake or {})
    _pack0 = glbkit._pack
    def _pack_tuned(mesh, name):
        b, pts = bk.get(name.rsplit(" ", 1)[0][len(base) + 1:], ("1", None)); os.environ["GLB_BAKE"] = b
        if pts: os.environ["GLB_AO_POINTS"] = pts
        else: os.environ.pop("GLB_AO_POINTS", None)
        return _pack0(mesh, name)
    glbkit._pack = _pack_tuned
    try: save_tile_groups([(mm, f"{base}-{suf}", tile) for mm, suf, tile in groups if len(mm.i)], out, f"{base}-walk")
    finally: glbkit._pack = _pack0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    tick("saved walk model")
    save_parts(parts, os.path.join(os.path.dirname(out) or ".", f"{base}-movers.glb"), f"{base} movers", extras)
# 다른 월미도 장면(테마파크·전망대·갑문)이 같은 섬을 쓸 때: 역은 보기만, 승강장 소품도 보기만
# 인천항 내항에 댄 배와 부두 크레인 (tools/harbor_props.py — 갑문 둘레는 갑문 장면이 따로 그려요)
from harbor_props import harbor as _harbor
LOCK_AT = (-352.2, 1184.7)
harbor_m, BERTHS = _harbor(max(water.geoms, key=lambda g: g.area), LAND, np.random.default_rng(5), avoid=[LOCK_AT])
tick("harbor")
# 자료에 건물이 없는 넓은 땅과 부두 마당 채우기 (tools/wolmi_env.py)
_inner = max(water.geoms, key=lambda g: g.area)
_lock = lock_rect(-215, -92, 340, 160)                                              # 갑문 마당은 갑문 장면이 그려요
_b, CARS, GROVES = ENV.fill_env(LAND, PARK, TL, _inner, OSM_POLYS, [_lock, Point(*TPARK0).buffer(95)] + [Point(x, z).buffer(26) for x, z, _y, _L in []])
import realfar as RFAR                                                              # 실제 건물 자료(국토교통부)가 있으면 어림으로 채운 집·공장 대신 실제 자리·모양·높이로
_o = np.array(W.P(126.618, 37.4755)); _real = RFAR.real_blocks("harbor", to=lambda R: [(x * 88344.0548 / 88330 + _o[0], z * 110540.0 / 110980 + _o[1]) for x, z in R], eye=(0, 200))
if _real:
    from shapely import STRtree
    _rt = STRtree(_real[1]); _bx = lambda b: Polygon([(b[0] + u * math.cos(math.radians(b[8])) + v * math.sin(math.radians(b[8])), b[1] - u * math.sin(math.radians(b[8])) + v * math.cos(math.radians(b[8]))) for u, v in ((-b[2] / 2, -b[3] / 2), (b[2] / 2, -b[3] / 2), (b[2] / 2, b[3] / 2), (-b[2] / 2, b[3] / 2))]); _boxes = [_bx(b) for b in BLOCKS]; _bu = STRtree(_boxes) if _boxes else None
    _mesh = [q for q in OSM_POLYS if not (_boxes and any(_boxes[i].intersection(q).area > q.area * .5 for i in _bu.query(q)))]; _mt = STRtree(_mesh)      # 모형으로 세운 이름난 건물 자리는 비워요
    _new = [b for b in _real[0] if (lambda g: not any(_mesh[i].intersection(g).area > g.area * .12 for i in _mt.query(g)))(_bx(b))]
    BLOCKS[:] = [b for b, g in zip(BLOCKS, _boxes) if sum(_real[1][i].intersection(g).area for i in _rt.query(g)) < g.area * .15]; _yd = STRtree([_bx(b) for b in _new]); _b = [b for b in _b if b[5] == 6 and not len(_yd.query(_bx(b), predicate="intersects"))]; tick(f"real blocks {len(_new)} osm kept {len(BLOCKS)} yards {len(_b)}"); BLOCKS += _new
_lp = prep(_lock); BLOCKS[:] = [b for b in BLOCKS + _b if not _lp.contains(Point(b[0], b[1]))]; tick(f"env blocks {len(BLOCKS)} (+{len(_b)}) cars {len(CARS)} groves {len(GROVES)}")
ENV_BAKE["nowalk-harbor"] = ("1", "250000")
ENV_GROUPS = [(rl, "nowalk-rail", 300.0), (hill, "nowalk-hill", 400.0), (sc, "nowalk-city", 400.0), (land, "nowalk-land", 700.0), (harbor_m, "nowalk-harbor", 500.0)]
ENV_VIEW_STATIONS = [(ws, "nowalk-stations", 300.0), (wp, "nowalk-props", 300.0)]

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "seatrain.glb"
    tick("parts"); print("tris: stations", len(ws.i) // 3, "props", len(wp.i) // 3, "rail", len(rl.i) // 3, "city", len(sc.i) // 3, "land", len(land.i) // 3, "hill", len(hill.i) // 3)
    save_scene(out, "seatrain", [(ws, "walk", 200.0), (wp, "props", 120.0)] + ENV_GROUPS, PARTS, dict(base_extras(SPOTS), minWalkY=9.5))                     # minWalkY: 역 아래층은 걷는 층으로 적지 않아요(승강장만 걸어요)
    print("spots", SPOTS)
