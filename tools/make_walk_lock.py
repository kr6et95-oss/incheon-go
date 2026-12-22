"""인천항 갑문 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님)

걸어 보기(walk-3d.js)에서 갑문 둘레 콘크리트 마당을 걷고, 큰 배가 '물 엘리베이터'를 지나는 모습을 보거나 직접 타 봐요.
  - 배치: OpenStreetMap(© OpenStreetMap contributors, ODbL) 갑문 선분 8개(way 124095639~124095648)와 관제타워 자리.
    큰 갑거(폭 약 36 m)는 관제타워 남쪽, 작은 갑거(폭 약 17 m)는 북쪽, 갑거마다 바다 쪽·항구 쪽에 문이 두 겹씩 있어요.
  - 모양: 사진(위키미디어 공용 'USS Pinckney … pulls into a lock gate'(미 해군, 퍼블릭 도메인)·'인천항 갑문.jpg')을 보고 따랐어요 —
    젖은 아랫부분이 짙은 갑거 벽, 검은 방충재, 계선주, 섬 가운데 흰 관제타워(위가 넓은 여러 층 관제실), 옆으로 미끄러져 벽 속 문집으로 들어가는
    롤링 게이트(미닫이 문), 문 기계실(초록 지붕), 옅은 초록 울타리.
  - 물 높이: 안쪽 항구(내항)는 늘 높게, 바깥 바다는 썰물이라 낮게(약 5.75 m 차이). 갑거 물이 오르내리며 배를 올리고 내려요.
  - 둘레(월미도 섬·월미산·건물·바다열차·내항의 배와 크레인)는 tools/make_walk_seatrain.py 와 같은 자료·같은 좌표 (보기만).
    갑문 마당 안의 지도 땅·건물은 이 장면이 새로 그려요. 바깥 바닷가에는 썰물 갯벌을 깔았어요.
치수(문 두께·벽 높이·배 크기)와 갑문 한 바퀴 시간표는 어림값이에요.
좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 원점은 바다열차 장면과 같은 월미공원역.
사용: python tools/make_walk_lock.py assets/walk/lock.glb   (움직이는 조각은 같은 폴더의 lock-movers.glb)
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import make_walk_seatrain as E
sys.argv = _argv
from glbkit import Mesh, hexcol, blob, tree as _tree
from harbor_props import Local, car_carrier, tug
import harbor_props as HP
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep

H = hexcol
TH = math.radians(12.7)                                   # 갑거 방향: 동쪽에서 남쪽으로 약 13°
CT, ST = math.cos(TH), math.sin(TH)
OX, OZ = (float(v) for v in E.W.P(126.602122, 37.465636))  # 관제타워 (OSM)
def L(u, v): return (OX + u * CT - v * ST, OZ + u * ST + v * CT)
def Lp(u0, v0, u1, v1): return Polygon([L(u0, v0), L(u1, v0), L(u1, v1), L(u0, v1)])
TOP, IN, OUT, FLOOR = 1.2, -0.75, -6.5, -13.0             # 갑문 마당 · 내항 물 · 바깥 바다(썰물) · 갑거 바닥
BIG = dict(v0=5.5, v1=41.5, gates=(-138.2, -109.3, 169.4, 235.9), dirn=1)     # 큰 갑거: 문은 남쪽 문집으로
SMALL = dict(v0=-34.0, v1=-17.0, gates=(-135.5, -109.4, 71.6, 123.9), dirn=-1)  # 작은 갑거: 문은 북쪽 문집으로
GT = 6.0                                                  # 문 두께
for C_ in (BIG, SMALL):
    C_["w"] = C_["v1"] - C_["v0"]; C_["vc"] = (C_["v0"] + C_["v1"]) / 2; C_["gl"] = C_["w"] + 4.0
    C_["pit"] = [(g - GT / 2 - 1.0, g + GT / 2 + 1.0) for g in C_["gates"]]
    C_["pv"] = (C_["v1"], C_["v1"] + C_["gl"] + 2.0) if C_["dirn"] > 0 else (C_["v0"] - C_["gl"] - 2.0, C_["v0"])
ZONE = Lp(-190, -80, 290, 150)
K = {k: H(v) for k, v in dict(con="#9e9c94", con2="#8f8d85", con3="#aeaca3", wet="#5d655b", wet2="#3e4741", line="#e8c33a", white="#f4f3ee",
     fence="#9cc8b6", steel="#41474d", steel2="#5b6167", grate="#72777b", fender="#26282a", bollard="#3d4448", green="#4f9a6a",
     house="#e7e2d6", glass="#2f4f5f", water="#3f7f8e", mud="#6e6656", mud2="#5b5547", red="#c8463a").items()}

# ── 둘레: 갑문 마당 안의 지도 땅·건물은 빼요 ────────────────────────────────
def cut(mesh, poly):
    pp = prep(poly); out = Mesh()
    for t in range(0, len(mesh.i), 3):
        q = [np.asarray(mesh.p[mesh.i[t + j]], float) for j in range(3)]; c = (q[0] + q[1] + q[2]) / 3
        if pp.contains(Point(float(c[0]), float(c[2]))): continue
        n = len(out.p); out.p += q; out.c += [mesh.c[mesh.i[t + j]] for j in range(3)]; out.i += [n, n + 1, n + 2]
    return out
land_cut = cut(E.land, ZONE); sc_cut = cut(E.sc, ZONE)
E.tick("cut env")

# ── 갑문 마당(걷는 곳) ─────────────────────────────────────────────────────
strips = [Lp(-185, -17, 252, 5.5), Lp(-185, 41.5, 252, 60), Lp(-185, -60, 140, -34)]
holes = [Lp(-400, BIG["v0"], 400, BIG["v1"]), Lp(-400, SMALL["v0"], 400, SMALL["v1"])]
for C_ in (BIG, SMALL):
    for a, b in C_["pit"]: holes.append(Lp(a, C_["pv"][0], b, C_["pv"][1]))
DECK = unary_union([E.LAND.intersection(ZONE)] + strips).difference(unary_union(holes)).buffer(0)
DECK = unary_union([g for g in getattr(DECK, "geoms", [DECK]) if g.area > 400])
W, V = Mesh(), Mesh()
def deck_col(x, z, y):
    n = 0.5 + 0.5 * math.sin(x * 0.21 + z * 0.17) * math.sin(x * 0.05 - z * 0.08)
    return HP_mix(K["con"], K["con3"], n)
def HP_mix(a, b, t): return tuple(float(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))
E.fill(W, DECK, 12.0, lambda x, z: TOP, deck_col)
# 벽: 마당 가장자리마다 갑거 바닥까지 (위는 마른 콘크리트, 물이 오르내리는 곳은 젖어 짙고, 아래는 더 짙게)
BANDS = [(TOP, IN + 0.4, K["con2"]), (IN + 0.4, OUT - 0.2, K["wet"]), (OUT - 0.2, FLOOR, K["wet2"])]
EDGES = []
for pg in getattr(DECK, "geoms", [DECK]):
    for ring in [pg.exterior] + list(pg.interiors):
        cs = list(ring.coords)
        for (x0, z0), (x1, z1) in zip(cs[:-1], cs[1:]):
            if math.hypot(x1 - x0, z1 - z0) < 0.05: continue
            EDGES.append(((x0, z0), (x1, z1)))
            for ya, yb, col in BANDS:
                V.quad(np.array([x0, ya, z0]), np.array([x1, ya, z1]), np.array([x1, yb, z1]), np.array([x0, yb, z0]), col)
            V.beam((x0, TOP - 0.05, z0), (x1, TOP - 0.05, z1), 0.35, 0.12, K["con3"])          # 갓돌
V.quad(np.array([*L(-200, -90)][:1] + [FLOOR] + [L(-200, -90)[1]]), np.array([L(300, -90)[0], FLOOR, L(300, -90)[1]]),
       np.array([L(300, 160)[0], FLOOR, L(300, 160)[1]]), np.array([L(-200, 160)[0], FLOOR, L(-200, 160)[1]]), K["wet2"])
E.tick("deck")

S = Local(V, OX, OZ, -TH)                                  # 갑문 좌표(u = 갑거 방향, v = 가로)로 그려요
SW = Local(W, OX, OZ, -TH)                                 # 걷는 쪽(부딪히는 벽)
# 갑거 가장자리: 방충재·계선주·난간·사다리
def chamber_edge(v, sgn, u0, u1, skip):
    for u in np.arange(u0 + 6, u1 - 4, 11.0):
        if any(a - 2 < u < b + 2 for a, b in skip): continue
        c = (u, v + sgn * 0.45)
        for k in range(3): S.box(u, TOP - 3.4 + k * 1.05, v + sgn * 0.45, 0.9, 0.95, 0.8, K["fender"])          # 고무 방충재
    for u in np.arange(u0 + 10, u1 - 6, 24.0):
        if any(a - 3 < u < b + 3 for a, b in skip): continue
        S.box(u, TOP, v - sgn * 1.4, 0.7, 0.55, 0.7, K["bollard"]); S.box(u, TOP + 0.55, v - sgn * 1.4, 1.0, 0.2, 1.0, K["bollard"])   # 계선주
    posts = [u for u in np.arange(u0 + 2, u1 - 1, 3.0) if not any(a - 1.5 < u < b + 1.5 for a, b in skip)]
    for u in posts: S.box(u, TOP, v - sgn * 0.7, 0.09, 1.05, 0.09, K["line"])
    for a, b in zip(posts[:-1], posts[1:]):
        if b - a > 3.5: continue
        for y in (0.55, 1.05): S.beam((a, TOP + y, v - sgn * 0.7), (b, TOP + y, v - sgn * 0.7), 0.05, 0.05, K["line"])
    for u in np.arange(u0 + 30, u1 - 10, 45.0):                                                   # 사다리
        if any(a - 3 < u < b + 3 for a, b in skip): continue
        for du in (-0.3, 0.3): S.beam((u + du, TOP, v + sgn * 0.05), (u + du, FLOOR + 2, v + sgn * 0.05), 0.07, 0.07, K["line"])
    S.box((u0 + u1) / 2, TOP + 0.005, v - sgn * 1.0, u1 - u0 - 4, 0.01, 0.18, K["line"])               # 노란 안전선
for C_, ue in ((BIG, 252.0), (SMALL, 252.0)):
    for v, sgn in ((C_["v0"], -1), (C_["v1"], 1)):
        on_pit = (C_["dirn"] > 0 and v == C_["v1"]) or (C_["dirn"] < 0 and v == C_["v0"])
        u_end = 140.0 if (C_ is SMALL and v == SMALL["v0"]) else ue
        chamber_edge(v, sgn, -185.0, u_end, C_["pit"] if on_pit else [])
# 문집(구덩이) 둘레 난간
for C_ in (BIG, SMALL):
    for a, b in C_["pit"]:
        v0, v1 = C_["pv"]; far = v1 if C_["dirn"] > 0 else v0
        for (ua, va), (ub, vb) in (((a - 0.6, v0), (a - 0.6, v1)), ((b + 0.6, v0), (b + 0.6, v1)), ((a - 0.6, far + 0.6 * C_["dirn"]), (b + 0.6, far + 0.6 * C_["dirn"]))):
            n = max(1, int(math.hypot(ub - ua, vb - va) / 2.5))
            for k in range(n + 1):
                p = (ua + (ub - ua) * k / n, vb * 0 + va + (vb - va) * k / n); S.box(p[0], TOP, p[1], 0.09, 1.1, 0.09, K["line"])
            for y in (0.55, 1.1): S.beam((ua, TOP + y, va), (ub, TOP + y, vb), 0.05, 0.05, K["line"])
        for k in range(int(C_["gl"] / 2)):                                                     # 문 레일
            vv = v0 + 1 + k * 2
            for uu in (a + 0.8, b - 0.8): S.box(uu, FLOOR + 0.2, vv, 0.4, 0.3, 1.8, K["steel2"])
# 물 높이 눈금판 (섬 벽, 큰 갑거 쪽): 1 m 마다 흰·검, 5 m 마다 빨강
for k, y in enumerate(np.arange(FLOOR + 1, TOP, 1.0)):
    S.box(32.0, y, BIG["v0"] + 0.06, 1.2, 1.0, 0.1, K["red"] if k % 5 == 4 else (K["white"] if k % 2 else K["fender"]))
E.tick("edges")

# ── 관제타워(섬 가운데)·사무동·문 기계실 ───────────────────────────────────
def octa(ss, cx, cz, r, y0, y1, col, top=None, n=8):
    ring = [(cx + r * math.cos(2 * math.pi * (k + 0.5) / n), cz + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    ss.prism(ring, y0, y1, col, top=top)
def octa_band(ss, cx, cz, r0, y0, r1, y1, col, n=8):
    for k in range(n):
        a0, a1 = 2 * math.pi * (k + 0.5) / n, 2 * math.pi * (k + 1.5) / n
        ss.quad((cx + r0 * math.cos(a0), y0, cz + r0 * math.sin(a0)), (cx + r0 * math.cos(a1), y0, cz + r0 * math.sin(a1)),
                (cx + r1 * math.cos(a1), y1, cz + r1 * math.sin(a1)), (cx + r1 * math.cos(a0), y1, cz + r1 * math.sin(a0)), col)
TX, TV = 0.0, -5.75
SW.box(TX, TOP, TV, 6.0, 22.0, 6.0, K["white"])                                                        # 기둥
for k in range(6): S.box(TX + 3.02, TOP + 3 + k * 3.2, TV, 0.06, 1.6, 1.0, K["glass"])                # 계단 창
S.box(TX - 3.02, TOP + 2, TV, 0.06, 2.4, 1.6, K["glass"])
octa(S, TX, TV, 6.2, TOP + 22.0, TOP + 25.4, K["white"], top=K["con3"])                             # 아래 관제층
octa_band(S, TX, TV, 6.24, TOP + 23.2, 6.24, TOP + 24.6, K["glass"])
octa(S, TX, TV, 6.6, TOP + 25.4, TOP + 25.8, K["white"])
octa_band(S, TX, TV, 6.3, TOP + 25.8, 7.1, TOP + 29.0, K["glass"])                                   # 비스듬한 유리 관제실
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8; S.beam((TX + 6.3 * math.cos(a), TOP + 25.8, TV + 6.3 * math.sin(a)), (TX + 7.1 * math.cos(a), TOP + 29.0, TV + 7.1 * math.sin(a)), 0.18, 0.18, K["white"])
octa(S, TX, TV, 7.7, TOP + 29.0, TOP + 29.9, K["white"], top=K["con3"])                             # 지붕
octa(S, TX, TV, 3.0, TOP + 29.9, TOP + 32.0, K["white"])
S.beam((TX, TOP + 32.0, TV), (TX, TOP + 38.0, TV), 0.22, 0.22, K["steel2"]); S.beam((TX - 1.5, TOP + 34.5, TV), (TX + 1.5, TOP + 34.5, TV), 0.1, 0.1, K["steel2"])
S.box(TX + 1.6, TOP + 32.0, TV + 1.0, 1.2, 0.6, 1.2, K["red"])                                       # 경고등
SW.box(TX - 14.0, TOP, TV, 18.0, 7.0, 12.0, K["house"], top=K["con2"])                               # 사무동
for f in range(2): S.box(TX - 14.0, TOP + 1.2 + f * 3.3, TV - 6.03, 16.0, 1.4, 0.06, K["glass"])
for f in range(2):                                                                                    # 사무동: 나머지 세 면에도 창 (밋밋한 상자처럼 보이지 않게)
    S.box(TX - 14.0, TOP + 1.2 + f * 3.3, TV + 6.03, 16.0, 1.4, 0.06, K["glass"])
    S.box(TX - 23.03, TOP + 1.2 + f * 3.3, TV, 0.06, 1.4, 9.6, K["glass"])
S.box(TX - 14.0, TOP + 3.05, TV + 6.05, 18.1, 0.25, 0.1, K["con2"]); S.box(TX - 23.05, TOP + 3.05, TV, 0.1, 0.25, 12.1, K["con2"])   # 층 사이 띠
S.box(TX - 20.0, TOP, TV + 6.04, 1.3, 2.2, 0.08, K["steel2"])                                          # 출입문
def gate_house(u, v):
    SW.box(u, TOP, v, 12.0, 4.6, 7.0, K["house"], top=K["con2"])
    for f in range(3): S.box(u - 5.4 + f * 5.4, TOP + 1.6, v - 3.53, 2.4, 1.4, 0.06, K["glass"])
    S.prism([(u - 2.6, v - 1.8), (u + 2.6, v - 1.8), (u + 2.6, v + 1.8), (u - 2.6, v + 1.8)], TOP + 4.6, TOP + 4.7, K["green"])
    for (a, b) in (((u - 2.6, v - 1.8), (u + 2.6, v - 1.8)), ((u + 2.6, v - 1.8), (u + 2.6, v + 1.8)), ((u + 2.6, v + 1.8), (u - 2.6, v + 1.8)), ((u - 2.6, v + 1.8), (u - 2.6, v - 1.8))):
        S.tri((a[0], TOP + 4.7, a[1]), (b[0], TOP + 4.7, b[1]), (u, TOP + 6.2, v), K["green"])            # 초록 피라미드 채광창
for C_ in (BIG, SMALL):
    for g in (C_["gates"][1], C_["gates"][2]):
        gate_house(g + 12.0, C_["v1"] + 9.0 if C_["dirn"] > 0 else C_["v0"] - 9.0)
# 울타리: 갑문 마당이 둘레 땅과 만나는 곳 (옅은 초록 철망 울타리)
ZB = ZONE.exterior
for (x0, z0), (x1, z1) in EDGES:
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    if ZB.distance(Point(mx, mz)) > 1.5: continue
    n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.5))
    for k in range(n + 1):
        x, z = x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n
        W.beam((x, TOP, z), (x, TOP + (2.2 if k % 5 == 0 else 2.0), z), 0.06 if k % 5 else 0.12, 0.06 if k % 5 else 0.12, K["fence"])
    for y in (0.3, 1.9): W.beam((x0, TOP + y, z0), (x1, TOP + y, z1), 0.06, 0.06, K["fence"])
# 가로등·나무·자동차·일하는 사람
def lamp(u, v):
    S.beam((u, TOP, v), (u, TOP + 9, v), 0.18, 0.18, K["steel2"]); S.beam((u, TOP + 9, v), (u + 1.6, TOP + 9.2, v), 0.12, 0.12, K["steel2"])
    S.box(u + 1.6, TOP + 8.85, v, 0.8, 0.3, 0.4, H("#fff3c8"))
for u in np.arange(-170, 250, 32.0):
    lamp(u, -12.5)
    if u < 240: lamp(u, 50.0)
rng = np.random.default_rng(11)
for u in np.arange(-160, 240, 21.0):
    if abs(u - TX) < 26: continue
    x, z = L(u + rng.uniform(-3, 3), 1.2 + rng.uniform(-0.8, 0.8)); _tree(V, x, z, rng, kind=rng.choice(["round", "korpine"]), h=rng.uniform(5, 7.5), y0=TOP)
for k in range(9):
    u, v = -60 + k * 6.5, -50.0
    S.box(u, TOP + 0.3, v, 4.3, 1.0, 1.8, H(["#e9e9e9", "#2b2f33", "#9aa3ab", "#7a1f1f", "#1f4f8f"][k % 5])); S.box(u - 0.3, TOP + 1.3, v, 2.4, 0.7, 1.6, H("#3d5566"))
def worker(u, v, vest="#ff8a1f"):
    x, z = L(u, v); V.cyl((x, z), 0.24, 0.2, TOP, TOP + 1.0, H(vest), seg=7); blob(V, x, TOP + 1.3, z, 0.22, H("#f1c9a5"), seg=6)
    V.cyl((x, z), 0.25, 0.2, TOP + 1.45, TOP + 1.6, H("#ffffff"), seg=7)
for u, v in ((-100, -12), (-95, 47), (60, 1.5), (178, 47), (180, -14), (-60, -40), (20, -14), (120, -38)): worker(u, v)
E.tick("buildings")

# ── 물: 내항(늘 높게)·썰물 갯벌 ────────────────────────────────────────────
inner = max(E.water.geoms, key=lambda g: g.area)
INNER_W = inner.difference(Lp(-600, -200, 239.5, 260)).buffer(0)
WATER = Mesh(); E.fill(WATER, INNER_W, 60.0, lambda x, z: IN, lambda x, z, y: H("#4f8fa6"))
near = Point(OX, OZ).buffer(2600)
FLAT = E.LAND.buffer(85).difference(E.LAND).difference(inner.buffer(4)).difference(ZONE).intersection(near).buffer(0)
_lb = E.LAND.boundary.intersection(near.buffer(200)); _fc = {}
def flat_y(x, z):
    k = (round(x, 1), round(z, 1))
    if k not in _fc: _fc[k] = -2.2 - min(6.0, _lb.distance(Point(x, z)) / 85.0 * 6.0)
    return _fc[k]
def flat_col(x, z, y):
    k = min(1.0, (-2.2 - y) / 4.3); return HP_mix(K["mud"], K["mud2"], k)
MUD = Mesh(); E.fill(MUD, FLAT, 14.0, flat_y, flat_col)
E.tick("water · mudflat")

# ── 움직이는 조각: 문 8개, 갑거 물 2개, 큰 배(자동차 운반선), 작은 배(예인선) ────────
PARTS = list(E.PARTS)
T = 150.0
def wpos(u, v, y=0.0): x, z = L(u, v); return [round(x, 2), round(y, 2), round(z, 2)]
def gate_mesh(C_):
    g = Mesh(); s = Local(g, 0, 0, -TH); hl = C_["gl"] / 2; yt = TOP - 0.25
    s.box(0, FLOOR + 0.3, 0, GT, yt - FLOOR - 0.3, C_["gl"], K["steel"], top=K["grate"])
    for y in np.arange(FLOOR + 2.0, yt - 0.5, 2.2):                                                     # 가로 뼈대
        for su in (-1, 1): s.box(su * (GT / 2 + 0.08), y, 0, 0.16, 0.35, C_["gl"] - 0.6, K["steel2"])
    for su in (-1, 1): s.box(su * (GT / 2 + 0.05), yt - 1.0, 0, 0.1, 0.5, C_["gl"], K["red"])          # 빨간 띠
    for su in (-1, 1):
        for k in range(int(C_["gl"] / 2.0) + 1): s.box(su * (GT / 2 - 0.3), yt, -hl + k * 2.0, 0.07, 1.05, 0.07, K["line"])
        for y in (0.5, 1.05): s.box(su * (GT / 2 - 0.3), yt + y, 0, 0.05, 0.05, C_["gl"], K["line"])
    s.box(0, yt, C_["dirn"] * (hl - 1.5), 3.0, 2.4, 2.4, K["house"])                                       # 문 끝 기계함
    return g
def keys_gate(C_, g, plan):
    vc, open_v = C_["vc"], C_["vc"] + C_["dirn"] * C_["gl"]
    return [[t, *wpos(g, vc if st == "c" else open_v)] for t, st in plan]
BIGW = [(0, "c"), (72, "c"), (79, "o"), (110, "o"), (117, "c"), (150, "c")]
BIGE = [(0, "o"), (35, "o"), (42, "c"), (135, "c"), (142, "o"), (150, "o")]
SMW = [(0, "o"), (30, "o"), (37, "c"), (137, "c"), (144, "o"), (150, "o")]
SME = [(0, "c"), (67, "c"), (74, "o"), (100, "o"), (107, "c"), (150, "c")]
for C_, nm, plans in ((BIG, "big", (BIGW, BIGW, BIGE, BIGE)), (SMALL, "small", (SMW, SMW, SME, SME))):
    gm = gate_mesh(C_)
    for k, (g, plan) in enumerate(zip(C_["gates"], plans)):
        ks = keys_gate(C_, g, plan); p0 = ks[0][1:]
        PARTS.append((f"lk-gate-{nm}{k}", f"lk-gate-{nm}{k}", gm, tuple(p0), 0.0, {"kind": "keys", "T": T, "keys": ks}))
def chamber_water(C_):
    m = Mesh(); s = Local(m, 0, 0, -TH); a, b = C_["gates"][0] + GT / 2, C_["gates"][3] - GT / 2
    um = (a + b) / 2; s.quad((a - um, 0, C_["v0"] - C_["vc"]), (b - um, 0, C_["v0"] - C_["vc"]), (b - um, 0, C_["v1"] - C_["vc"]), (a - um, 0, C_["v1"] - C_["vc"]), K["water"])
    for pa, pb in C_["pit"]:
        v0, v1 = C_["pv"]; s.quad((pa - um, 0, v0 - C_["vc"]), (pb - um, 0, v0 - C_["vc"]), (pb - um, 0, v1 - C_["vc"]), (pa - um, 0, v1 - C_["vc"]), K["water"])
    return m, um
LO = OUT + 0.03                                           # 바깥 바다 판과 겹쳐 깜빡이지 않게 살짝 위
for C_, nm, lv in ((BIG, "big", [(0, IN), (42, IN), (72, LO), (117, LO), (135, IN), (150, IN)]),
                   (SMALL, "small", [(0, LO), (37, LO), (67, IN), (107, IN), (137, LO), (150, LO)])):
    m, um = chamber_water(C_)
    ks = [[t, *wpos(um, C_["vc"], y)] for t, y in lv]
    PARTS.append((f"lk-water-{nm}", f"lk-water-{nm}", m, tuple(ks[0][1:]), 0.0, {"kind": "keys", "T": T, "keys": ks, "water": True}))
# 큰 배: 내항에서 기다렸다가(0~10초) 들어와 물이 빠지는 동안 내려가고, 바다로 나가요. 멀리 나가면 내항 쪽에서 다시 와요
ship = Mesh(); car_carrier(ship, 0.0, 0.0, math.pi - TH, L=172.0, B=30.0, rng=rng)
DY = OUT - IN
SHIP_KEYS = [[0, 300, 0], [10, 300, 0], [35, 30, 0], [42, 30, 0], [72, 30, DY], [79, 30, DY], [110, -480, DY], [110.02, 900, 0], [140, 300, 0], [150, 300, 0]]
ks = [[t, *wpos(u, BIG["vc"], y)] for t, u, y in SHIP_KEYS]
PARTS.append(("lk-ship", "lk-ship", ship, tuple(ks[0][1:]), 0.0, {"kind": "keys", "T": T, "keys": ks}))
boat = Mesh(); tug(boat, 0.0, 0.0, -TH)
BOAT_KEYS = [[0, -260, DY], [8, -260, DY], [30, -20, DY], [37, -20, DY], [67, -20, 0], [74, -20, 0], [100, 400, 0], [100.02, -700, DY], [137, -260, DY], [150, -260, DY]]
ks = [[t, *wpos(u, SMALL["vc"], y)] for t, u, y in BOAT_KEYS]
PARTS.append(("lk-boat", "lk-boat", boat, tuple(ks[0][1:]), 0.0, {"kind": "keys", "T": T, "keys": ks}))

# ── 자리·기억 조각·배 타기 ──────────────────────────────────────────────────
def sp(u, v, y=TOP): x, z = L(u, v); return [round(x, 2), round(y, 2), round(z, 2)]
SPOTS = {
    "start": sp(-40.0, -9.0),
    "f-elevator": sp(40.0, -4.0),
    "f-tide": sp(28.0, 2.5),
    "f-gate": sp(-92.0, 49.0),
    "f-1974": sp(-24.0, -14.0),
    "f-1918": sp(-170.0, -45.0),
    "f-mud": sp(-178.0, -6.0),
    "board-ship": sp(246.0, 0.0),
    "ship-off": sp(-172.0, 49.0),
}
SEATS = [{"id": "lockship", "label": "🚢 배 타고 갑문 지나기", "board": "board-ship", "parts": ["lk-ship"],
          # 지붕 가장자리(관제탑 쪽)에 앉아 앞쪽 아래로 갑거 벽과 물을 내려다봐요
          "local": [round(-38 * CT + 13.6 * ST, 3), 31.0, round(-38 * ST - 13.6 * CT, 3)],
          "look": [round(-CT * 0.82 + ST * 0.57, 3), 0.0, round(-ST * 0.82 - CT * 0.57, 3)], "tilt": -0.32,
          "T": T, "window": [138, 160], "offAt": 90, "off": "ship-off", "waitText": "배가 내항에서 들어오고 있어!",
          "hint": "자동차 운반선 꼭대기에 탔어! 곧 갑거로 들어가. 물이 빠지면 배가 얼마나 내려가는지 봐!",
          "says": [[36, "뒤쪽(항구 쪽) 문이 미끄러져 닫혀요. 이제 갑거 물을 바다 쪽으로 빼요."], [48, "물이 빠지고 있어… 배가 천천히 내려가! 벽의 젖은 자국을 봐."],
                   [70, "바깥 바다 높이까지 다 내려왔어! 이제 바다 쪽 문이 열려요."], [80, "출발! 넓은 바다로 나가자."]],
          "done": "갑문을 다 지났어! 배는 바다로 나가고, 나는 벽 위로 폴짝!", "near": 18}]
extras = E.base_extras(SPOTS, boardable=False)
extras.update({"water": IN, "water2": OUT, "seats": SEATS})
extras["sea"] = dict(extras["sea"], y=OUT)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "lock.glb"
    E.tick("parts"); print("tris: walk", len(W.i) // 3, "view", len(V.i) // 3, "water", len(WATER.i) // 3, "mud", len(MUD.i) // 3)
    E.save_scene(out, "lock", [(W, "walk", 200.0), (V, "nowalk-lock", 200.0), (WATER, "nowalk-water", 700.0), (MUD, "nowalk-mud", 500.0),
                               (E.rl, "nowalk-rail", 300.0), (E.hill, "nowalk-hill", 400.0), (sc_cut, "nowalk-city", 400.0), (land_cut, "nowalk-land", 700.0),
                               (E.harbor_m, "nowalk-harbor", 500.0)] + E.ENV_VIEW_STATIONS, PARTS, extras,
                 bake={"nowalk-lock": ("1", "700000"), "nowalk-water": ("0", None), "nowalk-mud": ("0", None)})
    print("spots", SPOTS)
