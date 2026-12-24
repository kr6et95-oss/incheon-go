"""경인아라뱃길 정서진 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-23)

사진과 하늘에서 본 사진 지도를 눈으로 보고 모양·배치를 맞춘 어림 모형이에요(사진은 넣지 않았어요).
- 정서진 광장: 조약돌 모양 노을종(가로 21 m, 높이 13.5 m, 속은 종 모양), 소원 종을 거는 노을벽, 바다 피아노, 해를 얹은 표지석, 노을 계단
- 633 광장: 국토종주 자전거길 출발점(0 m 바닥판·출발 아치·빨간 인증 부스), 소나무, 바다 울타리와 바람개비
- 계단식 광장과 연못(아라빛섬), 물 위 둥근 데크, 갈대, 풍력발전기
- 아라인천여객터미널(고리 건물 + 돛 모양 지붕), 경인항 통합운영센터와 아라타워(높이 약 76 m, 23층 전망대)
- 아라뱃길 물길, 유람선·요트, 건너편 아라서해갑문과 배수문, 서쪽 갯벌과 바다, 영종대교(다른 랜드마크 모형을 실제 방향·거리에 세움)
좌표: 원점 = 아라타워 둘레(지도 모형과 같은 원점), x = 동쪽, z = 남쪽, y = 위(m). 찻길·부두 = 0, 아라뱃길 물 = -2.9, 바깥 바다 = -4.6.
배치는 하늘 사진의 한 점(0.5 m)을 Pw() 로 옮겨 적었어요.
사용: FOLIAGE=1 python make_walk_ara.py ../assets/walk/ara.glb
"""
import os, sys, math, numpy as np
os.environ.setdefault("FOLIAGE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, save_tile_groups, tree_mark, bush_mark, smooth_path, tagged
from figures import ellipsoid, tube, sphere, lathe, torso, head, limb, arm, shoe, SHOE, SKIN, HAIR
from walkkit import (Rand, shade, tint, soft_t, crowd_person, gull_body, gull_wing, place, scaled, cloth_flag, hangul_text, reeds, tuft, wildflower,
                     bicycle, add_walkers, car, _GLYPHS)
from harbor_props import hull_ring

rnd = Rand(2012); hx = hexcol; PARTS = []; SIGNS = []; FENCES = []
W = Mesh()          # 걷는 곳과 그 둘레
V = Mesh()          # 보기만 하는 가까운 것(지붕·탑 등)
F = Mesh()          # 보기만 하는 먼 것(갑문·주차장 지붕 등): 그늘을 굽지 않아요
L_ = Mesh()         # 아주 넓은 땅·물·갯벌
P_ = Mesh()         # 비치는 유리(전망대 창)
NIGHT = Mesh()      # 밤에만 켜지는 불빛
Y1, Y2 = -2.9, -4.6 # 아라뱃길 물, 바깥 바다
def T3(x, y, z): return np.array([x, y, z], float)
def Pw(px, py): return ((px - 702) * .5, (py - 142) * .5)
def build(fn, *a, **kw): out = Mesh(); fn(out, *a, **kw); return out
def sstep(a, b, t): t = float(np.clip((t - a) / (b - a), 0, 1)); return t * t * (3 - 2 * t)
def yaw_of(dx, dz): return math.atan2(-dz, dx)
def off_line(P, d):
    """꺾은선을 옆으로 d m 옮겨요(가는 쪽의 오른쪽 = 남동으로 갈 때 남서쪽이 +)."""
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); return [tuple(p) for p in P + np.c_[-T[:, 1], T[:, 0]] * d]
def resample(P, n):
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
def along(P, step):
    P = np.array(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); return resample(P, max(2, int(round(L / step)) + 1))
def fill(m, g, y, col, cell=6.0):
    """다각형 땅을 칸으로 나눠 채워요. y·col 은 값이거나 (x, z) 함수."""
    yf = y if callable(y) else (lambda x, z: y); cf = col if callable(col) else (lambda x, z: col)
    for poly in ([g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]):
        if poly.area < .02: continue
        x0, z0, x1, z1 = poly.bounds; xs = np.arange(math.floor(x0 / cell), math.ceil(x1 / cell)) * cell; zs = np.arange(math.floor(z0 / cell), math.ceil(z1 / cell)) * cell; shapely.prepare(poly)
        X, Z = np.meshgrid(xs, zs); B = shapely.box(X.ravel(), Z.ravel(), X.ravel() + cell, Z.ravel() + cell); inside = shapely.contains(poly, B); part = shapely.intersects(poly, B) & ~inside
        for (a, b) in zip(X.ravel()[inside], Z.ravel()[inside]):
            q = [(a, b), (a + cell, b), (a + cell, b + cell), (a, b + cell)]; n = len(m.p); m.p += [T3(u, yf(u, v), v) for u, v in q]; m.c += [cf(u, v) for u, v in q]; m.i += [n, n + 2, n + 1, n, n + 3, n + 2]
        for q in shapely.intersection(poly, B[part]):
            if q.is_empty or q.area < 1e-4: continue
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                c = list(t.exterior.coords)[:3]
                if t.area < 1e-5: continue
                n = len(m.p); m.p += [T3(u, yf(u, v), v) for u, v in c]; m.c += [cf(u, v) for u, v in c]; m.i += [n, n + 1, n + 2]
def soft(c1, c2, sc=1.0): c1, c2 = hx(c1), hx(c2); return lambda x, z: mix(c1, c2, soft_t(x, z, sc))
def ribbon_poly(P, w): return LineString(P).buffer(w / 2, cap_style="flat", join_style="mitre")
def box_line(m, P, w, h, y, col, step=4.0, top=None):
    """선을 따라 놓은 긴 상자(갓돌·낮은 벽)."""
    P = np.array(P, float)
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a); k = max(1, int(round(L / step)))
        for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; c = (p + q) / 2; m.box((c[0], y, c[1]), (L / k + .02, h, w), col, yaw=yaw_of(*(b - a)), top=top)
def sign(t, x, y, z, yaw, w, h, s="", bg="#2f5f7f", fg="#ffffff", edge="#9fc4d8", off=.05):
    d = {"t": t, "s": s, "at": [round(float(x + math.sin(yaw) * off), 3), round(float(y), 3), round(float(z + math.cos(yaw) * off), 3)], "yaw": round(float(yaw), 3), "w": w, "h": h, "bg": bg, "fg": fg, "edge": edge}
    if not s: d.pop("s")
    SIGNS.append(d)
BUSH_EX = {}
def bushx(m, x, y, z, r, kind, ratio=.85, hue=0, yaw=None):
    """꽃 색(hue)과 방향(yaw)을 정한 덤불 자리."""
    bush_mark(m, x, y, z, r, kind, ratio); BUSH_EX[(round(float(x), 2), round(float(z), 2))] = [hue, None if yaw is None else round(float(yaw), 3)]
_wf0 = glbkit._with_foliage
def _with_foliage(extras):
    glbkit.FOLIAGE["bushes"] = [b + BUSH_EX.get((b[0], b[2]), []) for b in glbkit.FOLIAGE["bushes"]]; return _wf0(extras)
glbkit._with_foliage = _with_foliage
PINKS = ["#e2568f", "#f08fb8", "#d8447f", "#f2a0c0", "#e86a6a"]
WHITE, STEEL, GRAY, DARK = hx("#f1f2f0"), hx("#b9bfc3"), hx("#8d9296"), hx("#3c4146")
WOOD, WOOD2, WOOD3 = hx("#8b6243"), hx("#6f4c32"), hx("#a1774f")
GRAN, GRAN2, GRAN3 = hx("#cfcdc9"), hx("#bcbab7"), hx("#e4e2de")
GLASS, GLASS2 = hx("#6fa6c6"), hx("#86b8d2")
GRASS, GRASS2 = "#739a4a", "#5f8840"

# ── 하늘 사진에서 옮긴 선 ─────────────────────────────────────────────────
SEAWALL = [Pw(-215, 268), Pw(60, 540), Pw(300, 765), Pw(405, 868), Pw(560, 1010), Pw(640, 1085)]                                       # 서쪽 바다 둑 마루
ROAD_S = smooth_path([Pw(-250, 146), Pw(-20, 350), Pw(86.8, 473), Pw(186.8, 583), Pw(350, 740), Pw(460, 840), Pw(555, 922), Pw(690, 1040)], 56)   # 정서진남로
ROAD_N = smooth_path([(-297, 157), (-251, 116.5), (-220, 85), (-201, 73), (-181, 70.5), (-151, 79), (-131, 91), (-112, 90), (-71, 74), (-20, 55.5), (36, 36.5), (72, 24)], 60)
ROAD_B = smooth_path([(-114, 91), (-96, 122), (-81, 139), (-62, 146), (-20, 136), (60, 111), (118, 92)], 40)
QUAY = [(-303.5, 52), (-291, 49), (-158, 9), (51, -64)]                                                                                  # 부두 끝
BANK = [(-470, 4), (-411, 26), (-381, 58), (-350, 86), (-342, 70), (-322, 60), (-303.5, 52)]                                              # 부두 서쪽 둑
BC, BR = np.array([-265.0, 172.0]), 23.0                                                                                               # 노을종 둥근 마당
BELL = (-259.5, 172.5)
road_s, road_n, road_b = ribbon_poly(ROAD_S, 9.4), ribbon_poly(ROAD_N, 8.0), ribbon_poly(ROAD_B, 7.6)
ROADS = unary_union([road_s, road_n, road_b, Point(-298, 158).buffer(9.0)])
bell_disc = Point(*BC).buffer(BR, 48).difference(road_s.buffer(.35))

# ── 계단식 광장: 바깥 선(찻길 높이) → 안쪽 선(연못 데크) 사이를 층층이 ─────────────────────
TO = [(-238.5, 197), (-241.6, 185), (-242.2, 172), (-241.2, 158), (-236, 145), (-224.5, 118), (-202.5, 93), (-186.5, 82.5), (-171, 83.5), (-151, 94), (-129, 112), (-113, 131), (-103, 150)]
TI = [(-214, 197), (-212, 186), (-211.5, 172), (-211.5, 159), (-207.5, 152), (-202.5, 147.5), (-190, 141.5), (-178, 138), (-166, 138.5), (-156.5, 142), (-145, 141.5), (-132, 141), (-122, 149)]
YD = -2.24; YP = .12; NSEG = 8
def dense(P):
    P = np.array(P, float); out = []
    for k in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
        for t in np.linspace(0, 1, NSEG, endpoint=False): out.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3) * .5 + .5 * (p1 + (p2 - p1) * t))
    return np.array(out + [P[-1]])
dTO, dTI = dense(TO), dense(TI); NS = len(dTO)
terrace = Polygon([tuple(p) for p in dTO] + [tuple(p) for p in dTI[::-1]]).buffer(0)
RIS = [(.10 + .80 * k / 8 + j * .026) for k in range(8) for j in (0, 1)]                                                                # 디딤턱 자리(안 0 → 밖 1), 둘씩 붙은 낮은 턱
def terr_pt(s, r): i = min(int(s), NS - 2); f = s - i; a, b = dTI[i] + (dTI[i + 1] - dTI[i]) * f, dTO[i] + (dTO[i + 1] - dTO[i]) * f; return a + (b - a) * r
def terr_y(r): return YD + (YP - YD) * sum(1 for q in RIS if r >= q) / 16
CD = np.array([-160.0, 184.0])
TD = [tuple(p + (CD - p) / np.linalg.norm(CD - p) * 5.2) for p in dTI]                                                                    # 연못가 나무 데크의 물 쪽 선
deck_poly = Polygon([tuple(p) for p in dTI] + TD[::-1]).buffer(0)
POND = Polygon(TD + [(-119, 152), (-107, 160), (-98, 172), (-97, 188), (-104, 205), (-111, 222), (-118, 236), (-130, 233), (-144, 227), (-160, 223), (-174, 223), (-188, 217), (-200, 208), (-209, 199)]).buffer(0)
POND2 = Polygon([(-111, 240), (-94, 262), (-74, 285), (-56, 305), (-40, 318), (12, 322), (44, 302), (66, 262), (58, 232), (40, 226), (36, 250), (30, 272), (10, 290), (-30, 288), (-62, 266), (-86, 240), (-100, 226)]).buffer(0)
WATERS = unary_union([POND, POND2])
def pond_d(x, z): return float(WATERS.distance(Point(x, z)))
MOUND = (0.0, 254.0)
def GY(x, z):
    """풀밭·흙땅 높이: 찻길 옆은 .12, 연못 가까이는 낮고, 가운데 섬은 살짝 솟아요."""
    e = ((x - MOUND[0]) / 46) ** 2 + ((z - MOUND[1]) / 36) ** 2; h = 5.2 * max(0.0, 1 - e) ** 1.3
    if x < -330 or z < 40: return .12 + h
    d = pond_d(x, z); return -2.75 + 2.87 * sstep(0, 17, d) + h

# ── 땅 나누기 ────────────────────────────────────────────────────────────
LAND = Polygon(SEAWALL + [(60, 545), (430, 500), (430, -248), (300, -205), (41, -118), (60, -72), (51, -64)] + QUAY[::-1][1:] + BANK[::-1][1:]).buffer(0)
CORE = Polygon([(-400, 128), (-352, 82), (-342, 66), (-304, 46), (-291, 43), (-158, 3), (60, -73), (76, -60), (92, 30), (70, 62), (-60, 180), (-80, 225), (-120, 246), (-190, 262), (-215, 312), (-244, 283)]).intersection(LAND)
# 자전거길과 633 광장(바다 쪽 넓은 길)
def side(P, d0, d1): return Polygon(off_line(P, d0) + off_line(P, d1)[::-1]).buffer(0)
def cut(P, x0, x1): return [p for p in P if x0 <= p[0] <= x1]
PROM = cut(ROAD_S, -345, -253); MC = np.array([-318.6, 171.2]); prom = unary_union([side(PROM, 5.3, 19.5), Point(*MC).buffer(9.4, 24)])
BIKE1, BIKE2 = cut(ROAD_S, -470, -340), cut(ROAD_S, -258, 40)
bike = unary_union([side(BIKE1, 5.6, 9.6), side(BIKE2, 5.6, 9.6)]).difference(prom)
PLAZA = Polygon(QUAY + [(62, -58), (74, 24)] + [tuple(p) for p in ROAD_N[::-1]] + [(-306, 160), (-318, 150), (-338, 128), (-328, 78)]).buffer(0)
COPSE = Polygon([(-350, 104), (-333, 106), (-318, 110), (-308, 121), (-292, 141), (-294, 150), (-312, 150), (-346, 118)]).buffer(0); PLAZA = PLAZA.difference(COPSE)                 # 찻길 모퉁이의 작은 숲
WALK_S = Polygon(off_line(ROAD_N, 3.0)[8:44] + [(-112, 98), (-98, 124), (-84, 142), (-64, 151), (-66, 158), (-88, 166), (-100, 156), (-118, 156)] + [tuple(p) for p in dTO[::-1]] + [(-250, 153), (-262, 146), (-282, 152), (-292, 160)]).buffer(.5)
LAWNS = [Polygon(q) for q in ([(-281.5, 86.8), (-265, 54), (-238, 54), (-268, 88)], [(-251.6, 89.5), (-228.5, 51.4), (-200, 47.9), (-242, 92)], [(-281.5, 95), (-275.5, 102.3), (-266.6, 90.9)], [(-268, 111.3), (-253, 92.3), (-244.8, 93.6), (-264, 113)],
                              [(-213.5, 69), (-200, 51.5), (-196.5, 55.5), (-205, 69)], [(-162, 20), (-120, 6), (-118, 11), (-160, 25.5)])]
lawns = unary_union(LAWNS); g_pave = unary_union([PLAZA, WALK_S]).difference(unary_union([ROADS, terrace, bell_disc, lawns, deck_poly, POND])); prom = prom.difference(ROADS)
bell_ring = Point(*BC).buffer(BR + 4.0, 48).difference(unary_union([bell_disc, terrace, ROADS, prom])); g_pave = unary_union([g_pave, bell_ring])
PARK = Polygon([(-108, 98), (-66, 83), (30, 52), (54, 104), (-52, 137), (-78, 131)]).difference(ROADS)
hard = unary_union([ROADS, g_pave, terrace, bell_disc, lawns, deck_poly, prom, bike, PARK, WATERS])
grn = LAND.difference(hard)
ASPH = soft("#53565a", "#5d6064", .8); PAVE = soft("#cdc8bd", "#b9b4a9", .9); WARM = soft("#c9b49c", "#b89f86", .8); GR = soft(GRASS, GRASS2, .55)
def GRN(x, z):
    d = pond_d(x, z) if z > 90 and x > -250 else 99; c = GR(x, z); c = mix(c, hx("#98a05c"), float(np.clip(soft_t(x + 70, z - 30, .45) * 2.2 - .85, 0, .8))) if z > 160 and x > -235 else c; return mix(hx("#8a8a55"), c, float(np.clip(d / 9, 0, 1)))
turf_ = lambda f: lambda x, z: tagged(f(x, z), 123)                          # 풀밭이라고 적어 둬요: 철마다 같은 빛깔로 물들고 결도 새 동네 잔디와 이어져요(연못가에 형광 풀 조각이 남던 것)
def split(poly, y, col, cell, far_cell=14.0):
    fill(W, poly.intersection(CORE), y, col, cell); fill(F, poly.difference(CORE), y, col, far_cell)
split(ROADS, 0.0, ASPH, 6.0); split(g_pave, YP, PAVE, 5.0); split(prom, YP, WARM, 5.0); split(bike, YP, soft("#a8594b", "#99503f", .8), 5.0); split(lawns, YP + .04, turf_(GR), 5.0); split(PARK, .02, ASPH, 7.0); split(grn, GY, turf_(GRN), 6.0, 12.0); fill(F, CORE.boundary.buffer(1.2).intersection(grn), lambda x, z: GY(x, z) - .10, turf_(GRN), 6.0)   # 촘촘한 풀밭과 성긴 풀밭이 만나는 금 아래를 받쳐요
fill(W, bell_disc, YP + .30, soft("#c4c2be", "#aca9a4", .8), 4.0)
def edge(g, y, col, dn=.55):
    """땅 조각의 옆면: 높이가 다른 조각이 만나는 자리(보도와 찻길, 잔디와 찻길) 사이로 밑의 물이 비치지 않게 아래로 내린 턱"""
    yf = y if callable(y) else (lambda x, z: y); core = CORE.buffer(.01); shapely.prepare(core)
    for p in ([g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]):
        if p.area < .02: continue
        for r in [p.exterior] + list(p.interiors):
            c = np.array(r.segmentize(6.0).coords)
            for a, b in zip(c[:-1], c[1:]):
                if np.hypot(*(b - a)) < .02: continue
                ya, yb = yf(*a), yf(*b); m = W if core.contains(Point(*((a + b) / 2))) else F; m.quad(T3(a[0], ya - dn, a[1]), T3(b[0], yb - dn, b[1]), T3(b[0], yb, b[1]), T3(a[0], ya, a[1]), col)
KERB_ = hx("#a39e93"); edge(g_pave, YP, KERB_); edge(prom, YP, KERB_); edge(bike, YP, KERB_); edge(lawns, YP + .04, KERB_); edge(PARK, .02, hx("#5a5c60")); edge(ROADS, 0.0, hx("#5a5c60")); edge(grn, GY, hx("#6f7345"), .7)
print("ground", len(W.i) // 3, len(F.i) // 3)

# 계단식 광장
def terraces(m):
    lo, hi = hx("#c7c4be"), hx("#b4b1ab"); nose = hx("#e8e6e2"); R = [0.0] + RIS + [1.0]
    for i in range(NS - 1):
        red = 5 <= i < 9                                                                                                     # '세계의 노을' 계단: 디딤판 앞을 노을빛으로 칠했어요
        for k in range(len(R) - 1):
            y = YD + (YP - YD) * k / 16; q = [terr_pt(i, R[k]), terr_pt(i + 1, R[k]), terr_pt(i + 1, R[k + 1]), terr_pt(i, R[k + 1])]; n = len(m.p)
            m.p += [T3(a[0], y, a[1]) for a in q]; m.c += [mix(lo, hi, soft_t(a[0], a[1], .7)) for a in q]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
            if k:
                y0 = YD + (YP - YD) * (k - 1) / 16; c = mix(hx("#d92f22"), hx("#ffb43c"), (k / 16) ** 1.2) if red else shade(nose, .08); a, b = q[0], q[1]; d = (terr_pt(i, R[k] + .01) - a); d = d / np.linalg.norm(d) * .30
                m.quad(T3(a[0], y0, a[1]), T3(b[0], y0, b[1]), T3(b[0], y, b[1]), T3(a[0], y, a[1]), c)
                if red: continue
                m.quad(T3(a[0], y + .035, a[1]), T3(b[0], y + .035, b[1]), T3(b[0] + d[0], y + .035, b[1] + d[1]), T3(a[0] + d[0], y + .035, a[1] + d[1]), nose); m.quad(T3(a[0], y - .02, a[1]), T3(b[0], y - .02, b[1]), T3(b[0], y + .035, b[1]), T3(a[0], y + .035, a[1]), nose)
    for i, s in ((0, -1), (NS - 1, 1)):                                                                                      # 양 끝 옆벽
        a, b = dTI[i], dTO[i]; m.quad(T3(a[0], -3.2, a[1]), T3(b[0], -3.2, b[1]), T3(b[0], YP + .4, b[1]), T3(a[0], YD + .5, a[1]), hx("#cbbfa8")); d = (b - a) / np.linalg.norm(b - a); n = np.array([d[1], -d[0]]) * (1 if i == 0 else -1); m.beam(T3(a[0], YD + .5, a[1]), T3(b[0], YP + .4, b[1]), .30, .16, GRAN3)
        for t in np.arange(.06, 1.0, .055): p = a + (b - a) * t + n * (-1.1 if i == 0 else -1.1); bush_mark(m, p[0], GY(*p) - .1, p[1], .85 + .3 * math.sin(t * 40), "shrub" if int(t * 40) % 3 else "azalea")
    for i, sd in ((5, -1), (9, 1)):                                                                                          # 노을 계단 옆 낮은 벽: 세계 여러 곳의 노을 그림판(어림)
        for j in range(8):
            r0, r1 = .10 + .80 * j / 8, .10 + .80 * (j + 1) / 8; a, b = terr_pt(i, r0), terr_pt(i, r1); y0, y1 = terr_y(r0 - .001), terr_y(r1 - .001); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); L = np.linalg.norm(b - a); c = (a + b) / 2
            m.box((c[0], y0 - .1, c[1]), (L, .74 + y1 - y0, .22), hx("#c9c7c3"), yaw=yaw_of(*d), top=GRAN3)
            for f, col in enumerate(("#2c3f7a", "#b8456a", "#f0803a", "#ffcf5a")):
                for s in (-1, 1): p, q = a + d * .25 + n * s * .125, b - d * .25 + n * s * .125; h0, h1 = y0 + .56 - f * .10, y0 + .56 - (f + 1) * .10; m.quad(T3(p[0], h0 + y1 - y0, p[1]), T3(q[0], h0 + y1 - y0, q[1]), T3(q[0], h1 + y1 - y0, q[1]), T3(p[0], h1 + y1 - y0, p[1]), hx(col))
    # 띠 화단: 낮은 돌턱 안에 풀과 억새
    for k, (s0, s1) in ((1, (20, 30)), (1, (36, 46)), (3, (24, 40)), (3, (58, 80)), (5, (30, 62)), (5, (68, 88)), (6, (40, 74))):
        r0, r1 = RIS[2 * k + 1] + .030, RIS[2 * k + 2] - .012 if 2 * k + 2 < 16 else .985; r1 = min(r1, r0 + .034); y = terr_y(r0 + .001)
        for i in range(s0, s1):
            q = [terr_pt(i, r0), terr_pt(i + 1, r0), terr_pt(i + 1, r1), terr_pt(i, r1)]; qa = [T3(p[0], y, p[1]) for p in q]; up = T3(0, .34, 0)
            for j in range(4):
                if j in (1, 3) and s0 < i + (j == 1) < s1 and not (j == 1 and i == s1 - 1): continue
                m.quad(qa[j], qa[(j + 1) % 4], qa[(j + 1) % 4] + up, qa[j] + up, GRAN3)
            n = len(m.p); m.p += [a + up * .9 for a in qa]; m.c += [hx("#6e8f45"), hx("#7f9b4c"), hx("#64863e"), hx("#7f9b4c")]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
            if i % 2 == 0: c = terr_pt(i + .5, (r0 + r1) / 2); bush_mark(m, c[0], y + .26, c[1], .62, "grass" if i % 4 else "shrub")
            else:
                for _ in range(3): c = terr_pt(i + rnd.u(.1, .9), r0 + (r1 - r0) * rnd.u(.2, .8)); tuft(m, c[0], y + .30, c[1], rnd, rnd.pick([hx("#8fae55"), hx("#a9b765"), hx("#7a9a46")]), h=.3)
    # 긴 돌걸상(물가 무대 쪽)
    for k, s0, s1 in ((2, 64, 71), (2, 74, 81), (4, 66, 73), (4, 76, 82), (1, 27, 31)):
        r = RIS[2 * k + 1] + .045; y = terr_y(r); a, b = terr_pt(s0, r), terr_pt(s1, r); c = (a + b) / 2; L = np.linalg.norm(b - a); yw = yaw_of(*(b - a))
        m.box((c[0], y, c[1]), (L, .40, .62), GRAN3, yaw=yw, top=hx("#d9b98a"));
        for j in range(4): m.box((c[0] + math.sin(yw) * (-.24 + j * .16), y + .40, c[1] + math.cos(yw) * (-.24 + j * .16)), (L - .1, .05, .12), WOOD3 if j % 2 else hx("#b58a5c"), yaw=yw)
terraces(W)
# 가운데 계단 옆 큰 화분 벽과 모양 잡은 소나무
for s0, s1 in ((11.0, 14.2), (17.8, 21.0)):
    for r0, r1 in ((.60, .74), (.78, .94)):
        q = [terr_pt(s0, r0), terr_pt(s1, r0), terr_pt(s1, r1), terr_pt(s0, r1)]; yb, yt = terr_y(r0), terr_y(r1) + .62; g = Polygon([tuple(a) for a in q]); c = np.mean(q, axis=0)
        for a, b in zip(q, q[1:] + q[:1]): W.quad(T3(a[0], yb - .1, a[1]), T3(b[0], yb - .1, b[1]), T3(b[0], yt, b[1]), T3(a[0], yt, a[1]), hx("#8b877e"))
        fill(W, g, yt - .03, hx("#6b8f43"), 3.0); tree_mark(W, c[0], yt - .1, c[1], 3.6, "bonsai", post=False)
        for _ in range(7): p = q[0] + (q[1] - q[0]) * rnd.u(.12, .88) + (q[3] - q[0]) * rnd.u(.12, .88); bush_mark(W, p[0], yt - .1, p[1], rnd.u(.4, .6), rnd.pick(["shrub", "azalea", "grass"]))
print("terrace", len(W.i) // 3)

# 연못가 나무 데크와 난간, 물 위 둥근 데크로 가는 다리
def planks(m, a0, a1, b0, b1, ya, yb, step=.32, col=WOOD3, under=True):
    """네 모서리(a0→a1 이 한쪽, b0→b1 이 맞은쪽) 사이를 널로 채워요."""
    a0, a1, b0, b1 = (np.array(q, float) for q in (a0, a1, b0, b1)); k = max(1, int(round(max(np.linalg.norm(a1 - a0), np.linalg.norm(b1 - b0)) / step)))
    if under: m.quad(T3(a0[0], ya - .05, a0[1]), T3(a1[0], yb - .05, a1[1]), T3(b1[0], yb - .05, b1[1]), T3(b0[0], ya - .05, b0[1]), shade(WOOD2, -.3))      # 널 틈으로 발이 빠지지 않게 받침을 깔아요
    for i in range(k):
        t0, t1 = i / k, (i + .94) / k; q = [a0 + (a1 - a0) * t0, a0 + (a1 - a0) * t1, b0 + (b1 - b0) * t1, b0 + (b1 - b0) * t0]; y0, y1 = ya + (yb - ya) * t0, ya + (yb - ya) * t1; c = shade(col, .10 * ((i * 7) % 5) / 4)
        m.quad(T3(q[0][0], y0, q[0][1]), T3(q[1][0], y1, q[1][1]), T3(q[2][0], y1, q[2][1]), T3(q[3][0], y0, q[3][1]), c)
def wood_rail(m, P, yf, h=1.08, post=1.9, bars=True, col=WOOD2, cap=WOOD):
    P = along(P, post)
    for p in P: y = yf(*p); m.box((p[0], y - .3, p[1]), (.11, h + .34, .11), col)
    for a, b in zip(P, P[1:]):
        ya, yb = yf(*a), yf(*b); m.beam(T3(a[0], ya + h, a[1]), T3(b[0], yb + h, b[1]), .15, .07, cap); m.beam(T3(a[0], ya + .16, a[1]), T3(b[0], yb + .16, b[1]), .06, .06, col)
        if bars:
            for t in np.arange(.14, .99, .145): p = a + (b - a) * t; y = ya + (yb - ya) * t; m.beam(T3(p[0], y + .16, p[1]), T3(p[0], y + h - .02, p[1]), .035, .035, col)
for i in range(0, NS - 1, 1): planks(W, dTI[i], TD[i], dTI[i + 1], TD[i + 1], YD + .005, YD + .005, .34, under=False)
for i in range(NS - 1): a, b = np.array(TD[i]), np.array(TD[i + 1]); W.quad(T3(a[0], YD, a[1]), T3(b[0], YD, b[1]), T3(b[0], Y1 - .4, b[1]), T3(a[0], Y1 - .4, a[1]), WOOD2)
wood_rail(W, TD[2:-1], lambda x, z: YD)
RD = np.array([-121.0, 207.5]); BA = np.array([-86.5, 163.0]); bdir = (RD - BA) / np.linalg.norm(RD - BA); bn = np.array([-bdir[1], bdir[0]]); BE = RD - bdir * 7.6; blen = np.linalg.norm(BE - BA)
B1 = BA + bdir * 3.6; YB1 = YP + .075                                                                                                      # 다리는 광장 바닥 높이에서 시작해 못 위 데크로 완만하게 내려가요
def by(x, z): t = float(np.clip(((np.array([x, z]) - B1) @ bdir) / (blen - 3.6), 0, 1)); return YB1 + (-1.75 - YB1) * t
planks(W, BA + bn * 1.6, B1 + bn * 1.6, BA - bn * 1.6, B1 - bn * 1.6, YB1, YB1, .34); planks(W, B1 + bn * 1.6, BE + bn * 1.6, B1 - bn * 1.6, BE - bn * 1.6, YB1, -1.75, .34)
for s in (-1, 1):
    a, b = B1 + bn * s * 1.5, BE + bn * s * 1.5; W.beam(T3(a[0], YB1 - .19, a[1]), T3(b[0], -1.94, b[1]), .16, .28, WOOD2); wood_rail(W, [BA + bn * s * 1.6, B1 + bn * s * 1.6, BE + bn * s * 1.6], by)
for t in np.linspace(.12, .95, 10):
    for s in (-1, 1): p = BA + (BE - BA) * t + bn * s * 1.4; W.cyl(tuple(p), .13, .13, Y1 - 1.2, by(*p) - .1, WOOD2, seg=7, cap=False)
# 둘레 풀밭이 더 낮은 곳의 바닥 옆면(돌 턱): 틈으로 물이 비치지 않게
def skirt(poly, y, col):
    for g in getattr(poly, "geoms", [poly]):
        for ring in [g.exterior, *g.interiors]:
            q = np.array(ring.coords)
            for a, b in zip(q, q[1:]):
                L = float(np.linalg.norm(b - a)); k = max(1, int(L / 3))
                for t in range(k):
                    u, v = a + (b - a) * t / k, a + (b - a) * (t + 1) / k; m_ = (u + v) / 2
                    if L < .05 or min(GY(*u), GY(*v)) > y - .10 or grn.distance(Point(*m_)) > .3: continue
                    W.quad(T3(u[0], min(GY(*u), GY(*v)) - .3, u[1]), T3(v[0], min(GY(*u), GY(*v)) - .3, v[1]), T3(v[0], y, v[1]), T3(u[0], y, u[1]), col)
skirt(g_pave, YP, hx("#a9a59c")); skirt(PARK, .02, hx("#8f8d88")); skirt(ROADS, 0.0, hx("#8f8d88")); skirt(bike, YP, hx("#a9a59c"))
for g in LAWNS:                                                                                                                            # 잔디판의 얇은 옆면
    q = list(g.exterior.coords)
    for a, b in zip(q, q[1:]): W.quad(T3(a[0], YP - .12, a[1]), T3(b[0], YP - .12, b[1]), T3(b[0], YP + .04, b[1]), T3(a[0], YP + .04, a[1]), hx("#a9a59c")); W.quad(T3(b[0], YP - .12, b[1]), T3(a[0], YP - .12, a[1]), T3(a[0], YP + .04, a[1]), T3(b[0], YP + .04, b[1]), hx("#a9a59c"))
for a, b in ((dTI[0], TD[0]), (dTI[-1], TD[-1])): W.quad(T3(a[0], YD, a[1]), T3(b[0], YD, b[1]), T3(b[0], -3.2, b[1]), T3(a[0], -3.2, a[1]), WOOD2)
disk = Point(*RD).buffer(8.0, 40); by_ = math.degrees(math.atan2(bdir[1], bdir[0]))
fill(W, disk, -1.80, shade(WOOD2, -.3), 40.0)
for i in range(-24, 24):                                                                                                                  # 나란한 널을 둥글게 잘라 깔아요
    p = RD + bdir * (i * .34); st_ = Polygon([tuple(p + bdir * a + bn * b) for a, b in ((0, -9), (.315, -9), (.315, 9), (0, 9))]).intersection(disk)
    if st_.area > .01: fill(W, st_, -1.75, shade(WOOD3, .10 * ((i * 7) % 5) / 4), 40.0)
for i in range(40):
    a, b = 2 * np.pi * i / 40, 2 * np.pi * (i + 1) / 40; W.quad(T3(RD[0] + 8 * np.cos(a), -1.75, RD[1] + 8 * np.sin(a)), T3(RD[0] + 8 * np.cos(b), -1.75, RD[1] + 8 * np.sin(b)), T3(RD[0] + 8 * np.cos(b), -2.2, RD[1] + 8 * np.sin(b)), T3(RD[0] + 8 * np.cos(a), -2.2, RD[1] + 8 * np.sin(a)), WOOD2)
ga = math.atan2(-bdir[1], -bdir[0]); wood_rail(W, [RD + 7.85 * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(ga + .24, ga + 2 * np.pi - .24, 26)], lambda x, z: -1.75)
for a in np.arange(9) * 2 * np.pi / 9: W.cyl(tuple(RD + 6.4 * np.array([np.cos(a), np.sin(a)])), .16, .16, Y1 - 1.2, -1.9, WOOD2, seg=7, cap=False)
for a in np.linspace(ga + 1.2, ga + 5.1, 5): p = RD + 5.6 * np.array([np.cos(a), np.sin(a)]); W.box((p[0], -1.75, p[1]), (.55, .43, 2.0), WOOD3, yaw=-a)
WATER_C = hx("#4d7f8f")
fill(F, POND, Y1, WATER_C, 18.0); fill(F, POND2, Y1, WATER_C, 22.0)

# ── 노을종: 조약돌 겉(희고 매끈) + 종 모양 속(짙은 판) ──────────────────────────────
OUT = np.array([(.9, 0), (.2, 2.4), (0, 4.6), (.7, 7.0), (2.6, 9.6), (6.0, 11.9), (10.2, 13.2), (13.8, 13.5), (17.0, 13.1), (19.4, 11.6), (20.8, 9.2), (21.1, 6.8), (20.6, 4.2), (19.4, 1.8), (18.0, 0)], float)   # (남→북 m, 높이 m)
INN = np.array([(5.0, 0), (5.12, 3.0), (5.35, 5.5), (5.6, 6.5), (6.1, 7.0), (6.9, 7.12), (7.3, 7.4), (7.45, 7.95), (8.15, 8.2), (8.45, 8.75), (9.2, 9.1), (10.1, 8.9), (11.0, 9.1), (11.75, 8.75), (12.05, 8.2), (12.75, 7.95), (12.9, 7.4), (13.3, 7.12), (14.1, 7.0), (14.7, 6.5), (15.0, 5.4), (15.2, 2.8), (15.3, 0)], float)
def piece(P, cuts, n):
    """꺾은선을 세 토막(왼 기둥·지붕·오른 기둥)으로 나눠 같은 수로 다시 뽑아요."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = [0] + [s[int(np.argmin(np.linalg.norm(P - np.array(c), axis=1)))] for c in cuts] + [s[-1]]; t = np.concatenate([np.linspace(at[j], at[j + 1], n[j], endpoint=j == 2) for j in range(3)]); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
OUTs = np.array(smooth_path([tuple(q) for q in OUT], 140)); nn = (22, 60, 22); bo = piece(OUTs, [(3.4, 10.3), (18.7, 12.2)], nn); bi = piece(INN, [(6.1, 7.0), (14.1, 7.0)], nn)
HW_ = 4.5; TH = np.linspace(0, np.pi, 15)
def bell_ring_pts(j, grow=0.0):
    o, q = bo[j], bi[j]; d = o - q; L = np.linalg.norm(d); d = d / L; out = []
    for t in TH: f = np.sin(t) ** .72; x = HW_ * np.cos(t) * (1 + .13 * np.sin(t)); p = q + d * (L * f + grow * f); out.append(T3(BELL[0] + x + math.copysign(grow, x), YP + .30 + p[1], BELL[1] + 10.55 - p[0]))
    return out
def bell(m):
    A = bell_ring_pts(0); w0, w1 = hx("#f4f4f1"), hx("#dfe2e2")
    for j in range(1, len(bo)):
        B = bell_ring_pts(j)
        for k in range(len(TH) - 1): n = len(m.p); q = [A[k], A[k + 1], B[k + 1], B[k]]; m.p += q; m.c += [mix(w1, w0, float(np.clip((a[1] - .3) / 5, 0, 1))) for a in q]; m.i += [n, n + 2, n + 1, n, n + 3, n + 2]
        A = B
    g0, g1 = hx("#b4b3b0"), hx("#a09f9c"); X = np.linspace(-HW_, HW_, 7)                                                       # 속: 짙은 회색 판을 이어 붙였어요
    for j in range(len(bi) - 1):
        a, b = bi[j], bi[j + 1]
        for k in range(6): c = mix(g0, g1, .5 + .5 * math.sin((j // 5) * 2.1 + k * 1.7)); m.quad(*[T3(BELL[0] + x, YP + .30 + p[1], BELL[1] + 10.55 - p[0]) for x, p in ((X[k], a), (X[k + 1], a), (X[k + 1], b), (X[k], b))], c)
    yc = YP + .30; m.beam(T3(BELL[0], yc + 8.9, BELL[1] + .45), T3(BELL[0], yc + 6.6, BELL[1] + .45), .07, .07, hx("#8b9196")); m.cyl((BELL[0], BELL[1] + .45), .17, .17, yc + 4.7, yc + 6.6, hx("#a7adb1"), seg=14); m.cyl((BELL[0], BELL[1] + .45), .19, .19, yc + 4.62, yc + 4.78, hx("#6d7378"), seg=14)
    for s in (-1, 1): m.box((BELL[0] + 1.6, yc + 7.0, BELL[1] + .45 + s * 2.9), (.9, .55, .6), hx("#33373b")); m.box((BELL[0] - 1.9, yc + 7.2, BELL[1] + .45 + s * 2.4), (.5, .4, .5), hx("#33373b"))
bell(W)
def bell_glow(m):
    """밤: 겉은 보라·파랑·분홍, 속은 노을빛으로 물드는 조명."""
    for a_, col_ in ((0, None),):
        A = bell_ring_pts(0, .05)
        for j in range(1, len(bo)):
            B = bell_ring_pts(j, .05)
            for k in range(len(TH) - 1):
                n = len(m.p); q = [A[k], A[k + 1], B[k + 1], B[k]]; m.p += q
                for a in q: u = float(np.clip((BELL[1] + 10.55 - a[2]) / 21.1, 0, 1)); m.c.append([v * (.30 + .10 * math.sin(a[1] * .8)) for v in mix(mix(hx("#5a6cff"), hx("#c04cff"), min(1, u * 2)), hx("#ff5c9a"), max(0, u * 2 - 1))])
                m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
            A = B
        for j in range(len(bi) - 1):
            a, b = bi[j], bi[j + 1]; f = (a[1] / 9.1); c = [v * .42 for v in mix(hx("#ffd24a"), hx("#ff7a2c"), f)]; m.quad(*[T3(BELL[0] + x, YP + .30 + p[1] * .995 - (.03 if p[1] > 1 else 0), BELL[1] + 10.55 - (p[0] + (.05 if p[0] < 7 else -.05 if p[0] > 13.4 else 0))) for x, p in ((-HW_, a), (HW_, a), (HW_, b), (-HW_, b))], c)
bell_glow(NIGHT)
YB = YP + .30
for r0, r1, c in ((9.2, 9.9, "#8f8a80"), (12.6, 13.3, "#e6e4e0"), (17.4, 18.0, "#8f8a80"), (21.0, 22.9, "#e2e0dc")):                       # 둥근 바닥 무늬
    for i in range(72): a, b = 2 * np.pi * i / 72, 2 * np.pi * (i + 1) / 72; W.quad(*[T3(BC[0] + r * np.cos(t), YB + .032, BC[1] + r * np.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], hx(c))
for i in range(96): a, b = 2 * np.pi * i / 96, 2 * np.pi * (i + 1) / 96; W.quad(T3(BC[0] + BR * np.cos(a), YB, BC[1] + BR * np.sin(a)), T3(BC[0] + BR * np.cos(b), YB, BC[1] + BR * np.sin(b)), T3(BC[0] + BR * np.cos(b), YP - 2.4 if False else YP - .05, BC[1] + BR * np.sin(b)), T3(BC[0] + BR * np.cos(a), YP - .05, BC[1] + BR * np.sin(a)), GRAN3)
for m_ in range(12):                                                                                                                  # 달마다 노을을 보는 자리(바닥 표시)
    a = math.radians(-46 + m_ * 7.6); p = BC + 15.4 * np.array([math.cos(a), math.sin(a)]); W.cyl(tuple(p), .34, .34, YB, YB + .045, hx("#d98a3a") if m_ % 2 else hx("#c8653a"), seg=16)

# 노을벽: 둥근 마당 가장자리의 흰 굽은 난간. 가로 막대마다 작은 소원 종이 걸려 있어요
BELLC = [hx(c) for c in ("#d9b24a", "#c9ced2", "#e2c878", "#9a86c8", "#d6a03c", "#e8e8e6")]
def tiny_bell(m, x, y, z, c, k=1.0): m.cyl((x, z), .085 * k, .045 * k, y - .17 * k, y - .03 * k, c, seg=7, cap=False); m.cyl((x, z), .045 * k, .02 * k, y - .03 * k, y + .01 * k, shade(c, .15), seg=6, cap=False)
def noeul_wall(m, a0, a1, name, eng, R=21.9, panel=True):
    n = max(6, int(abs(a1 - a0) * R / .8)); A = np.linspace(a0, a1, n + 1); P = [BC + R * np.array([math.cos(a), math.sin(a)]) for a in A]; mid = len(P) // 2
    for i in range(n):
        p, q = P[i], P[i + 1]; top0, top1 = 1.18 + .16 * math.sin(np.pi * i / n), 1.18 + .16 * math.sin(np.pi * (i + 1) / n); yb = YB
        m.beam(T3(p[0], yb + .14, p[1]), T3(q[0], yb + .14, q[1]), .34, .28, WHITE); m.beam(T3(p[0], yb + top0, p[1]), T3(q[0], yb + top1, q[1]), .40, .17, WHITE)
        for h in (.52, .80, 1.04): m.beam(T3(p[0], yb + h, p[1]), T3(q[0], yb + h, q[1]), .035, .035, hx("#c9a24a"))
        if i % 3 == 0: m.beam(T3(p[0], yb + .26, p[1]), T3(p[0], yb + top0 - .06, p[1]), .08, .16, STEEL)
        if panel and mid - 2 <= i < mid + 1: m.quad(T3(p[0], yb + .30, p[1]), T3(q[0], yb + .30, q[1]), T3(q[0], yb + 1.08, q[1]), T3(p[0], yb + 1.08, p[1]), hx("#3b3f45")); continue
        for h in (.52, .80, 1.04):
            for t in (.18, .42, .66, .90):
                if rnd.chance(.52): w = p + (q - p) * t; tiny_bell(m, w[0], yb + h - .01, w[1], BELLC[rnd.i(6)], rnd.u(.75, 1.1))
    m.beam(T3(P[-1][0], YB + .1, P[-1][1]), T3(P[-1][0], YB + 1.2, P[-1][1]), .30, .30, WHITE); m.beam(T3(P[0][0], YB + .1, P[0][1]), T3(P[0][0], YB + 1.2, P[0][1]), .30, .30, WHITE)
    am = (A[mid - 1] + A[mid]) / 2 if False else (A[mid - 2] + A[mid + 1]) / 2; c = BC + (R - .24) * np.array([math.cos(am), math.sin(am)]); yaw = math.atan2(-math.cos(am), -math.sin(am)); w = round(float(np.linalg.norm(P[mid + 1] - P[mid - 2])) - .16, 2)
    sign(name, c[0], YB + .69, c[1], yaw, w, .70, s=eng, bg="#3b3f45", fg="#f0c860", edge="#c9a24a", off=.02)
    # 금빛 사람 그림자 장식
    for t in (-.36, .36): e = BC + (R - .16) * np.array([math.cos(am + t * .0), math.sin(am + t * .0)])
for (a0, a1), nm in zip(((-72, -44), (-42, -14), (14, 42), (44, 72), (104, 132), (134, 160)), (("사랑의 노을벽", "Love"), ("행복의 노을벽", "Happiness"), ("소망의 노을벽", "Hope"), ("설렘의 노을벽", "Flutter"), ("우정의 노을벽", "Friendship"), ("낭만의 노을벽", "Romance"))): noeul_wall(W, math.radians(a0), math.radians(a1), *nm)

# 바다 피아노: 종 모양 구멍이 난 하늘색 굽은 벽과 바닥 건반
def sea_piano(m, x, z, yaw):
    t = Mesh(); R = 6.2; AS = math.radians(37); BL, BL2 = hx("#38b7d5"), hx("#2ea6c6"); L = R * AS * 2; H = lambda s: .98 + .80 * math.sin(np.pi * np.clip(s / L, 0, 1)) ** .8
    P = lambda s, y, r: T3(r * math.sin(s / R - AS), y, r * math.cos(s / R - AS) - R); S = np.linspace(0, L, 41); wall = Polygon([(s, .05) for s in S] + [(s, H(s)) for s in S[::-1]]); holes = []
    for i in range(9):
        c = .75 + i * (L - 1.5) / 8; k = .55 + .5 * i / 8; y = .62 + .16 * math.sin(np.pi * i / 8) + .04 * i; pts = [(-.24, 0), (.24, 0), (.19, .08), (.15, .30), (.09, .42), (.05, .50), (-.05, .50), (-.09, .42), (-.15, .30), (-.19, .08)]; holes.append(Polygon([(c + u * k, y + v * k) for u, v in pts]))
    g = wall.difference(unary_union(holes)); yf = lambda s, y: 0
    for cx0 in np.arange(0, L, .5):
        q = g.intersection(sbox(cx0, 0, cx0 + .5, 3))
        for poly in ([q] if q.geom_type == "Polygon" else list(q.geoms)):
            if poly.area < 1e-4: continue
            for tr in shapely.constrained_delaunay_triangles(poly).geoms:
                c = list(tr.exterior.coords)[:3]
                for r in (R + .14, R - .14): t.tri(*[P(s, y, r) for s, y in c], BL if r > R else BL2)
    for hol in holes:
        c = list(hol.exterior.coords)
        for a, b in zip(c, c[1:]): t.quad(P(a[0], a[1], R + .14), P(b[0], b[1], R + .14), P(b[0], b[1], R - .14), P(a[0], a[1], R - .14), hx("#7fd4e6"))
    for a, b in zip(S, S[1:]): t.quad(P(a, H(a), R + .17), P(b, H(b), R + .17), P(b, H(b), R - .17), P(a, H(a), R - .17), hx("#5fc8df")); t.quad(P(a, H(a), R + .17), P(b, H(b), R + .17), P(b, H(b) - .07, R + .17), P(a, H(a) - .07, R + .17), hx("#5fc8df"))
    for s in (0, L): t.quad(P(s, .05, R + .14), P(s, .05, R - .14), P(s, H(s), R - .14), P(s, H(s), R + .14), BL2)
    for h in (.30, .52):
        for a, b in zip(S, S[1:]): t.beam(P(a, h, R + .15), P(b, h, R + .15), .02, .02, shade(BL2, .25))
    N = 15
    for i in range(N):
        a0, a1 = -AS + 2 * AS * (i + .03) / N, -AS + 2 * AS * (i + .97) / N; q = lambda a, r, y: T3(r * math.sin(a), y, r * math.cos(a) - R); t.quad(q(a0, R + .2, .05), q(a1, R + .2, .05), q(a1, R + 2.7, .05), q(a0, R + 2.7, .05), hx("#def3ec"))
        if i and i % 7 not in (0, 3): e = .30 * AS / N * 2; a = -AS + 2 * AS * i / N; t.quad(q(a - e, R + .2, .085), q(a + e, R + .2, .085), q(a + e, R + 1.7, .085), q(a - e, R + 1.7, .085), hx("#17191c"))
    for i in range(24): a0, a1 = -AS + 2 * AS * i / 24, -AS + 2 * AS * (i + 1) / 24; q = lambda a, r, y: T3(r * math.sin(a), y, r * math.cos(a) - R); t.quad(q(a0, R + .1, .018), q(a1, R + .1, .018), q(a1, R + 2.8, .018), q(a0, R + 2.8, .018), hx("#2f7f92"))
    place(m, t, x, YB, z, yaw=yaw); c, s = math.cos(yaw), math.sin(yaw); o = lambda X, Z: (x + X * c + Z * s, z - X * s + Z * c); q = o(0, .15); sign("바다 피아노", q[0], YB + 1.60, q[1], yaw, 1.3, .24, bg="#38b7d5", fg="#114252", edge="#38b7d5", off=.05)
pa = math.radians(222); pc = BC + 17.6 * np.array([math.cos(pa), math.sin(pa)]); sea_piano(W, pc[0], pc[1], math.atan2(-math.cos(pa), -math.sin(pa)))

# 정서진 표지석: 해를 뜻하는 은빛 공을 얹은 자연석
def name_stone(x, z, yaw):
    t = Mesh(); t.box((0, 0, 0), (2.5, .22, 1.7), GRAN2); prof = [(1.05, .22), (.98, .55), (.93, .95)]
    for (w0, y0), (w1, y1) in zip(prof, prof[1:]):
        for a, b in (((-1, -.62), (1, -.62)), ((1, -.62), (1, .62)), ((1, .62), (-1, .62)), ((-1, .62), (-1, -.62))): t.quad(T3(a[0] * w0, y0, a[1] * w0), T3(b[0] * w0, y0, b[1] * w0), T3(b[0] * w1, y1, b[1] * w1), T3(a[0] * w1, y1, a[1] * w1), hx("#d6d4d0"))
    t.quad(T3(-.93, .95, -.577), T3(.93, .95, -.577), T3(.93, .95, .577), T3(-.93, .95, .577), hx("#e2e0dc"))
    ring = [(-.62, .95), (-.60, 1.5), (-.55, 2.2), (-.44, 2.85), (-.30, 3.22), (.12, 3.05), (.42, 2.92), (.50, 2.3), (.55, 1.6), (.60, .95)]; ST = [hx(c) for c in ("#6e7275", "#5f6366", "#7c7f80", "#686b6c")]; d = lambda y: .30 - .05 * (y - .95) / 2.3
    f0 = [T3(a, y, d(y)) for a, y in ring]; b0 = [T3(a * .96, y, -d(y) * .9) for a, y in ring]; cf, cb = T3(0, 2.0, .315), T3(0, 2.0, -.30)
    for i in range(len(ring) - 1): t.quad(f0[i], f0[i + 1], b0[i + 1], b0[i], ST[i % 4]); t.tri(cf, f0[i], f0[i + 1], hx("#4c5053")); t.tri(cb, b0[i], b0[i + 1], ST[(i + 1) % 4])
    t.tri(cf, f0[-1], f0[0], hx("#4c5053")); sphere(t, -.02, 3.42, 0, .46, hx("#d3d8db"), seg=22, rings=14); place(m := W, t, x, YB, z, yaw=yaw); c, s = math.cos(yaw), math.sin(yaw)
    SIGNS.append({"t": "正西津", "vertical": True, "brush": True, "at": [round(x + s * .345, 3), round(YB + 2.0, 3), round(z + c * .345, 3)], "yaw": round(yaw, 3), "w": .62, "h": 1.9, "fg": "#f4f2ea", "bg": "#4c5053", "edge": "#4c5053"})
    sign("정서진", x + s * .6, YB + .62, z + c * .6, yaw, 1.3, .34, bg="#d6d4d0", fg="#38424a", edge="#d6d4d0", off=.02)
NS_ = BC + 18.6 * np.array([math.cos(math.radians(172)), math.sin(math.radians(172))]); name_stone(NS_[0], NS_[1], math.radians(-62))
print("bell plaza", len(W.i) // 3)

# ── 633 광장: 국토종주 자전거길 출발점 ──────────────────────────────────────────
for r0, r1, c in ((2.7, 3.1, "#e4e2de"), (4.6, 5.0, "#8d7a68"), (6.4, 6.8, "#e4e2de")):
    for i in range(48): a, b = 2 * np.pi * i / 48, 2 * np.pi * (i + 1) / 48; W.quad(*[T3(MC[0] + r * np.cos(t), YP + .032, MC[1] + r * np.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], hx(c))
W.cyl(tuple(MC), 2.3, 2.3, YP, YP + .16, GRAN3, seg=40); W.cyl(tuple(MC), 1.45, 1.40, YP + .16, YP + .58, hx("#3e4347"), seg=40, top=hx("#2f3337")); W.cyl(tuple(MC), 1.25, 1.25, YP + .58, YP + .62, hx("#454b50"), seg=36, top=hx("#3a4045"))
PT = np.gradient(np.array(ROAD_S), axis=0); RS = np.array(ROAD_S)
def road_at(x):
    """찻길에서 x 에 가장 가까운 점과 가는 방향(남동), 바다 쪽 방향."""
    k = int(np.abs(RS[:, 0] - x).argmin()); d = PT[k] / np.linalg.norm(PT[k]); return RS[k], d, np.array([-d[1], d[0]])
LAT = {"S": [(.9, .85, .7, 1), (.7, 1, .3, 1), (.3, 1, .1, .85), (.1, .85, .1, .65), (.1, .65, .3, .52), (.3, .52, .7, .48), (.7, .48, .9, .35), (.9, .35, .9, .15), (.9, .15, .7, 0), (.7, 0, .3, 0), (.3, 0, .1, .15)], "T": [(.05, 1, .95, 1), (.5, 1, .5, 0)],
       "A": [(.05, 0, .5, 1), (.5, 1, .95, 0), (.22, .38, .78, .38)], "R": [(.12, 0, .12, 1), (.12, 1, .7, 1), (.7, 1, .88, .85), (.88, .85, .88, .65), (.88, .65, .7, .5), (.7, .5, .12, .5), (.5, .5, .9, 0)], "m": [(.08, 0, .08, .62), (.08, .55, .3, .62), (.3, .62, .5, .5), (.5, .5, .5, 0), (.5, .5, .72, .62), (.72, .62, .92, .5), (.92, .5, .92, 0)],
       "F": [(.12, 0, .12, 1), (.12, 1, .88, 1), (.12, .52, .72, .52)], "I": [(.5, 0, .5, 1)], "N": [(.12, 0, .12, 1), (.12, 1, .88, 0), (.88, 0, .88, 1)], "H": [(.12, 0, .12, 1), (.88, 0, .88, 1), (.12, .52, .88, .52)],
       "0": [(.3, 1, .7, 1), (.7, 1, .9, .8), (.9, .8, .9, .2), (.9, .2, .7, 0), (.7, 0, .3, 0), (.3, 0, .1, .2), (.1, .2, .1, .8), (.1, .8, .3, 1)]}
def floor_text(m, txt, x, z, yaw, size, y, col, w=.12):
    """바닥에 눕힌 글자(yaw 쪽에서 읽어요: 글자 위쪽이 yaw 의 반대편)."""
    c, s = math.cos(yaw), math.sin(yaw); L = len(txt) * size * .95; T = lambda u, v: T3(x + u * c + v * s, y, z - u * s + v * c)
    for i, ch in enumerate(txt):
        for a, b, e, f in LAT[ch]:
            p, q = np.array([-L / 2 + i * size * .95 + a * size * .72, -b * size]), np.array([-L / 2 + i * size * .95 + e * size * .72, -f * size]); d = (q - p) / max(1e-6, np.linalg.norm(q - p)); n = np.array([-d[1], d[0]]) * w / 2; p, q = p - d * w * .4, q + d * w * .4; m.quad(T(*(p - n)), T(*(q - n)), T(*(q + n)), T(*(p + n)), col)
q, d, n = road_at(-311); c0 = MC + d * 5.6 - n * 1.2; a_ = math.atan2(-d[0], -d[1]); s_, c_ = math.sin(a_), math.cos(a_)                                                    # 0 m 출발 바닥판: 떠나는 쪽(남동)을 보고 읽어요
W.box((c0[0], YP + .004, c0[1]), (4.0, .04, 3.3), hx("#2d4a6e"), yaw=a_)
floor_text(W, "0m", c0[0] - s_ * .10, c0[1] - c_ * .10, a_, .95, YP + .08, hx("#f2f4f6"), .13); floor_text(W, "START", c0[0] + s_ * 1.15, c0[1] + c_ * 1.15, a_, .72, YP + .08, hx("#f2f4f6"), .10)
def start_arch(x, z, yaw, L=7.6, H=4.7):
    """출발 아치: 남색 → 하늘색으로 옅어지는 굽은 문, 위에 자전거 둘과 둥근 표지. 문은 X 축(가로)으로 서요."""
    t = Mesh(); A = np.linspace(0, np.pi, 33); R = lambda a: (L / 2 + .15, H) ; pt = lambda a, k: (math.cos(a) * (L / 2 + k), max(0.0, math.sin(a)) ** .92 * (H + k * .8))
    for a, b in zip(A, A[1:]):
        f = math.sin((a + b) / 2); col = mix(hx("#1f3f66"), hx("#8fb0c6"), f ** 1.4); w0, w1 = .62 - .30 * math.sin(a), .62 - .30 * math.sin(b)
        q = [pt(a, -w0), pt(b, -w1), pt(b, w1 * .4), pt(a, w0 * .4)]; F0 = [T3(u, v, .22) for u, v in q]; B0 = [T3(u, v, -.22) for u, v in q]; t.quad(*F0, col); t.quad(*B0, col); t.quad(F0[2], F0[3], B0[3], B0[2], shade(col, .15)); t.quad(F0[0], F0[1], B0[1], B0[0], shade(col, .25))
    for sd, word in ((1, "START"), (-1, "FINISH")):                                                                                                           # 나갈 때는 START, 돌아올 때는 FINISH
        for i, ch in enumerate(word):
            a = np.pi * (.83 - i * .072 * (1 if sd > 0 else .93)); u, v = pt(a, -.08); rot = a - np.pi / 2; k = .42
            for e in LAT[ch]:
                p = [np.array([(e[0] - .5) * k * .8, (e[1] - .5) * k]), np.array([(e[2] - .5) * k * .8, (e[3] - .5) * k])]; g = [np.array([u + q_[0] * math.cos(rot) - q_[1] * math.sin(rot), v + q_[0] * math.sin(rot) + q_[1] * math.cos(rot)]) for q_ in p]; t.beam(T3(g[0][0] * sd, g[0][1], .245 * sd), T3(g[1][0] * sd, g[1][1], .245 * sd), .075, .085, hx("#ffffff"))
    for s in (-1, 1): b = Mesh(); bicycle(b, 0, 0, 0 if s > 0 else 0, col=hx("#dfe6ea")); place(t, scaled(b, .95), s * 1.15, H - .02 - .10, 0, yaw=0); t.cyl((s * .32, 0), .02, .02, H, H + .1, STEEL, seg=5)
    for s, c in ((-1, "#e0a33a"), (1, "#28508a")):
        for r, z0, cc in ((.40, .10, c), (.33, .125, "#f3f1e8" if s < 0 else "#3b6cad")):
            P = [T3(s * .02 + r * math.cos(a), H + .95 + r * math.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 21)]; o = T3(s * .55 - s * .02 * 0, 0, 0)
            for zz in (z0, -z0):
                for p, q in zip(P, P[1:]): t.tri(T3(s * .55, H + .95, zz), p + T3(s * .53, 0, zz), q + T3(s * .53, 0, zz), hx(cc))
        t.beam(T3(s * .55, H + .1, 0), T3(s * .55, H + .6, 0), .05, .05, STEEL)
    for s in (-1, 1): t.box((s * (L / 2 - .12), 0, 0), (1.15, .30, .95), GRAN2)
    place(W, t, x, YP, z, yaw=yaw)
q, d, n = road_at(-262); ac = q + n * 9.6; start_arch(ac[0], ac[1], yaw_of(*n))
sign("부산 낙동강 하굿둑까지 633km", ac[0] - d[0] * .3, YP + 3.72, ac[1] - d[1] * .3, math.atan2(-d[0], -d[1]), 2.7, .30, bg="#1f3f66", edge="#8fb0c6", off=.0)
def booth(x, z, yaw):
    """빨간 인증 부스: 공중전화 칸 모양. 안에 도장 받는 판."""
    t = Mesh(); R1, R2 = hx("#c62a22"), hx("#a31f1a"); t.box((0, 0, 0), (1.12, .14, 1.12), GRAN2); y = .14
    for u in (-.46, .46):
        for v in (-.46, .46): t.box((u, y, v), (.12, 2.25, .12), R1)
    for v, w in ((-.46, 1), (.46, 0)):
        for h in (.0, .34, .72, 1.10, 1.48, 1.86):
            if w: t.box((0, y + h, v), (.84, .05, .05), R2)
    for u in (-.46, .46):
        for h in (.0, .34, .72, 1.10, 1.48, 1.86): t.box((u, y + h, 0), (.05, .05, .84), R2)
        for q in (-.15, .15): t.box((u, y, q), (.04, 1.9, .04), R2)
    for q in (-.15, .15): t.box((q, y, -.46), (.04, 1.9, .04), R2)
    t.box((0, y + 1.92, 0), (1.10, .36, 1.10), R1); t.box((0, y + 2.28, 0), (1.18, .09, 1.18), R2)
    for i in range(6): r0, r1 = .56 * math.cos(i * .2618), .56 * math.cos((i + 1) * .2618); t.cyl((0, 0), r0 + .02, r1 + .02, y + 2.37 + .24 * math.sin(i * .2618), y + 2.37 + .24 * math.sin((i + 1) * .2618), R1, seg=20, cap=False)
    t.box((0, y, -.28), (.70, 1.0, .34), hx("#d9d4c8"), top=hx("#6f7a80")); t.box((0, y + 1.0, -.30), (.24, .12, .16), hx("#2f3337")); t.box((0, y + 1.18, -.40), (.66, .62, .04), hx("#e8eef0")); t.box((0, y + 1.22, -.375), (.58, .50, .03), hx("#6fae6a"))
    place(W, t, x, YP, z, yaw=yaw); s, c = math.sin(yaw), math.cos(yaw); sign("아라서해갑문 인증센터", x + s * .55, YP + .14 + 2.10, z + c * .55, yaw, .98, .24, bg="#2b2f33", fg="#f6f4ee", edge="#c62a22", off=.03)
q, d, n = road_at(-322); BO = q + n * 18.2 + d * -3.0; booth(BO[0], BO[1], math.atan2(-n[0], -n[1]))
def board(x, z, yaw, t1, s1, w=2.0, h=1.15, y=YP, post=WOOD2, back=WOOD, bg="#efe6cd", fg="#3b2a1c", edge="#8a5f3e", roof=True, m=W):
    c, s = math.cos(yaw), math.sin(yaw)
    for q in (-w / 2, w / 2): m.box((x + q * c, y - .1, z - q * s), (.12, h + 1.05, .12), post, yaw=yaw)
    m.box((x, y + .72, z), (w + .1, h, .08), back, yaw=yaw)
    if roof: m.box((x, y + .72 + h + .10, z), (w + .5, .07, .46), shade(post, .2), yaw=yaw)
    sign(t1, x, y + .72 + h / 2, z, yaw, round(w - .1, 2), round(h - .1, 2), s=s1, bg=bg, fg=fg, edge=edge); sign(t1, x, y + .72 + h / 2, z, yaw + np.pi, round(w - .1, 2), round(h - .1, 2), s=s1, bg=bg, fg=fg, edge=edge)
q, d, n = road_at(-327); p = q + n * 17.0; board(p[0], p[1], math.atan2(-n[0], -n[1]) , "633 광장", "인천에서 부산까지 국토종주 자전거길", 2.1, 1.0)
q, d, n = road_at(-287); p = q + n * 18.2; board(p[0], p[1], math.atan2(-n[0], -n[1]), "아라자전거길 안내", "아라서해갑문 → 아라한강갑문 21km", 2.4, 1.3, bg="#2f4a3c", fg="#f2ead0", edge="#c8a35a")
# 정호승 시비 자리(글은 옮기지 않아요)
q, d, n = road_at(-279); PS = q + n * 21.5
def poem_stone(x, z, yaw):
    t = Mesh(); t.box((0, 0, 0), (2.0, .45, 1.1), hx("#d6d4d0")); t.box((0, .45, 0), (1.75, .16, .9), hx("#e2e0dc")); ring = [(-.60, .6), (-.62, 1.3), (-.5, 2.0), (-.28, 2.5), (.05, 2.62), (.40, 2.2), (.58, 1.5), (.60, .6)]
    f0, b0 = [T3(a, y, .22) for a, y in ring], [T3(a * .97, y, -.22) for a, y in ring]
    for i in range(len(ring)): j = (i + 1) % len(ring); t.quad(f0[i], f0[j], b0[j], b0[i], hx("#8c8a84")); t.tri(T3(0, 1.5, .24), f0[i], f0[j], hx("#7d7b75")); t.tri(T3(0, 1.5, -.23), b0[i], b0[j], hx("#96938c"))
    t.box((0, .85, .235), (.86, 1.15, .03), hx("#2f3337")); place(W, t, x, GY(x, z), z, yaw=yaw); s, c = math.sin(yaw), math.cos(yaw); sign("정서진", x + s * .265, GY(x, z) + 1.55, z + c * .265, yaw, .78, .62, s="정호승 시비", bg="#2f3337", fg="#e9e6dc", edge="#5a5f63", off=.0)
poem_stone(PS[0], PS[1], math.atan2(-n[0], -n[1]))
# 꽃 상자, 걸상, 자전거 거치대
for x in np.arange(-341, -262, 6.6):
    q, d, n = road_at(x); p = q + n * 6.7; yw = yaw_of(*d)
    W.box((p[0], YP, p[1]), (1.9, .56, .72), WOOD3, yaw=yw, top=hx("#5a4632"));
    for i_, t in enumerate((-.55, 0, .55)): bushx(W, p[0] + d[0] * t, YP + .46, p[1] + d[1] * t, .42, "azalea", .85, PINKS[(i_ + int(-x)) % 5])
def bench2(x, z, yaw, y=YP, m=W):
    R = lambda u, v: (x + u * math.cos(yaw) + v * math.sin(yaw), z - u * math.sin(yaw) + v * math.cos(yaw))
    for v in (-.18, 0, .18): m.box((R(0, v)[0], y + .42, R(0, v)[1]), (1.8, .05, .15), WOOD3, yaw=yaw)
    for h in (.58, .76): m.box((R(0, -.27)[0], y + h, R(0, -.27)[1]), (1.8, .12, .045), WOOD3, yaw=yaw)
    for u in (-.72, .72): m.box((R(u, 0)[0], y, R(u, 0)[1]), (.07, .42, .50), DARK, yaw=yaw); m.box((R(u, -.27)[0], y + .4, R(u, -.27)[1]), (.06, .5, .05), DARK, yaw=yaw)
for x in (-336, -300, -292, -274): q, d, n = road_at(x); p = q + n * 18.4; bench2(p[0], p[1], math.atan2(-n[0], -n[1]) + (np.pi if x in (-300, -292) else 0))
q, d, n = road_at(-276)
for i in range(6): p = q + n * 15.6 + d * (i * .95); W.beam(T3(p[0] - n[0] * .5, YP + .55, p[1] - n[1] * .5), T3(p[0] + n[0] * .5, YP + .55, p[1] + n[1] * .5), .05, .05, STEEL); [W.beam(T3(*(p + n * s_ * .5).tolist()[:1], YP, (p + n * s_ * .5)[1]), T3((p + n * s_ * .5)[0], YP + .55, (p + n * s_ * .5)[1]), .05, .05, STEEL) for s_ in (-1, 1)]; (bicycle(W, p[0] + d[0] * .3, p[1] + d[1] * .3, yaw_of(*n), col=hx(["#c8432f", "#2f6db5", "#3a3f44", "#e0a33a", "#4a9a6a", "#d9dcde"][i]), y=YP) if i != 3 else None)

# ── 바다 둑: 비스듬한 돌, 낮은 담, 울타리, 바람개비, 소나무, 흙길 ─────────────────────────
SW = along(SEAWALL, 5.0); RC = [hx(c) for c in ("#8b8880", "#9a968c", "#7b7871", "#a5a196")]
def slope_stones(P, y0, y1, run, sgn, m, detail):
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]] * sgn
    for i in range(len(P) - 1):
        for k in range(4 if detail(P[i]) else 1):
            K = 4 if detail(P[i]) else 1; f0, f1 = k / K, (k + 1) / K
            q = [P[i] + N[i] * run * f0, P[i + 1] + N[i + 1] * run * f0, P[i + 1] + N[i + 1] * run * f1, P[i] + N[i] * run * f1]; ys = [y0 + (y1 - y0) * f for f in (f0, f0, f1, f1)]; n = len(m.p); m.p += [T3(a[0], y, a[1]) for a, y in zip(q, ys)]; m.c += [shade(mix(RC[1], RC[2], .5 + .5 * math.sin(i * 2.7 + k * 4.1) * .5), .1 + .25 * f) for f in (f0, f0, f1, f1)]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
        if detail(P[i]):
            for _ in range(5): f = rnd.u(.05, .95); a = P[i] + (P[i + 1] - P[i]) * rnd.u(0, 1) + N[i] * run * f; y = y0 + (y1 - y0) * f; r = rnd.u(.35, .75); m.box((a[0], y - .22, a[1]), (r * 1.5, .42, r * 1.1), rnd.pick(RC), yaw=rnd.u(0, 3))
near = lambda p: -372 < p[0] < -205
slope_stones(SW, .05, -4.75, 8.0, 1, F, near)
box_line(W, cut([tuple(p) for p in SW], -390, -190), .45, .62, -.1, GRAN2, 5.0, top=GRAN3)
def sea_fence(P, m, dense_):
    P = along(P, 2.0)
    for p in P: m.box((p[0], .45, p[1]), (.09, 1.25, .09), hx("#d3d8da"))
    for a, b in zip(P, P[1:]):
        for h in (.62, 1.58): m.beam(T3(a[0], h, a[1]), T3(b[0], h, b[1]), .045, .05, hx("#d3d8da"))
        if dense_(a):
            for t in np.arange(.08, .99, .085): p = a + (b - a) * t; m.beam(T3(p[0], .62, p[1]), T3(p[0], 1.66, p[1]), .022, .022, hx("#dfe3e4"))
sea_fence(cut([tuple(p) for p in SW], -390, -190), W, lambda p: -385 < p[0] < -215)
def pinwheel(m, c, r=.42):
    """바람개비 날개(축 = x): 색색 날개 넉 장."""
    cols = [hx(q) for q in c]
    for k in range(4):
        a = k * np.pi / 2; d0, d1 = np.array([0, math.cos(a), math.sin(a)]), np.array([0, math.cos(a + 1.1), math.sin(a + 1.1)]); m.tri(T3(0, 0, 0), d0 * r, d0 * r * .5 + d1 * r * .55 + T3(.10, 0, 0), cols[k % len(cols)]); m.tri(T3(0, 0, 0), d0 * r * .5 + d1 * r * .55 + T3(.10, 0, 0), d1 * r * .32 + T3(.05, 0, 0), shade(cols[k % len(cols)], .12))
    m.cyl((0, 0), .05, .05, -.05, .05, hx("#f4f1e6"), seg=8)
PWM = [build(pinwheel, c) for c in (("#e2473a", "#f3c23a"), ("#e86aa0", "#f6f2e8"), ("#3f8fd0", "#f3c23a"), ("#4aa860", "#f6f2e8"))]
for i, p in enumerate(along(cut([tuple(p) for p in SW], -346, -262), 2.6)):
    k = int(np.linalg.norm(np.array([tuple(q) for q in SW]) - p, axis=1).argmin()); T = SW[min(k + 1, len(SW) - 1)] - SW[max(k - 1, 0)]; T /= np.linalg.norm(T); N = np.array([T[1], -T[0]]); b = p + N * .55; h = 1.05 + .35 * ((i * 5) % 3) / 2
    W.beam(T3(b[0], .1, b[1]), T3(b[0], .1 + h, b[1]), .03, .03, hx("#f0ede4")); PARTS.append((f"pin{i}", f"pin{i % 4}", PWM[i % 4], (b[0] + N[0] * .06, .1 + h, b[1] + N[1] * .06), yaw_of(*N), {"kind": "spin", "speed": 1.6 + (i * 37 % 10) / 7, "phase": i * .7}))
# 소나무: 바다 쪽에 줄지어, 633 광장 앞은 드문드문(사진처럼 키 크고 성긴 해송)
def pine(x, z, h, m=W): tree_mark(m, x, GY(x, z) - .1, z, h, "oldpine")
for i, x in enumerate(np.arange(-392, -190, 4.6)):
    q, d, n = road_at(x)
    if -333 < x < -283 and i % 2: continue
    o = 23.5 + 2.6 * math.sin(i * 2.4); p = q + n * o
    if np.linalg.norm(p - BO) < 3.2 or np.linalg.norm(p - PS) < 3.4: continue
    pine(p[0], p[1], 7.0 + 2.0 * ((i * 7) % 5) / 4)
for i, x in enumerate(np.arange(-186, -30, 7.0)): q, d, n = road_at(x); p = q + n * (21 + 3 * math.sin(i * 1.9)); tree_mark(F, p[0], GY(*p) - .1, p[1], 7.5, "oldpine", post=False)
PATH = [tuple(road_at(x)[0] + road_at(x)[2] * (26.0 + 1.8 * math.sin(x * .09))) for x in np.arange(-392, -200, 5.0)]
for a, b in zip(PATH, PATH[1:]):
    a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * .8; W.quad(T3((a - n)[0], .17, (a - n)[1]), T3((b - n)[0], .17, (b - n)[1]), T3((b + n)[0], .17, (b + n)[1]), T3((a + n)[0], .17, (a + n)[1]), hx("#c5ad80"))
print("seaside", len(W.i) // 3)

# ── 찻길: 갓돌, 차선, 건널목, 가로등 ──────────────────────────────────────────────
def stripe(P, off, w, col, dash=None, m=W, y=.032):
    P = along(off_line(P, off) if off else P, 1.0);
    for i, (a, b) in enumerate(zip(P, P[1:])):
        if dash and i % (dash[0] + dash[1]) >= dash[0]: continue
        if not CORE.contains(Point(*a)): continue
        d = (b - a) / max(1e-6, np.linalg.norm(b - a)); n = np.array([-d[1], d[0]]) * w / 2; m.quad(T3((a - n)[0], y, (a - n)[1]), T3((b - n)[0], y, (b - n)[1]), T3((b + n)[0], y, (b + n)[1]), T3((a + n)[0], y, (a + n)[1]), col)
LN, YL_ = hx("#f0efe8"), hx("#e2b93a")
stripe(ROAD_S, 0, .16, YL_); stripe(ROAD_S, 4.2, .12, LN); stripe(ROAD_S, -4.2, .12, LN); stripe(ROAD_N[4:], 0, .14, YL_); stripe(ROAD_B[4:], 0, .14, YL_)
def crosswalk(x, z, yaw, w, L=4.0):
    """건널목: yaw 쪽으로 건너요. w = 찻길 너비."""
    c, s = math.cos(yaw), math.sin(yaw)
    for u in np.arange(-w / 2 + .5, w / 2 - .2, .95):
        q = [(u - .24, -L / 2), (u + .24, -L / 2), (u + .24, L / 2), (u - .24, L / 2)]; W.quad(*[T3(x + a * c + b * s, .036, z - a * s + b * c) for a, b in q], LN)
CROSS = []
for P, x, w in ((ROAD_S, -321, 9.0), (ROAD_S, -272, 9.0), (ROAD_N, -243, 7.6), (ROAD_N, -196, 7.6), (ROAD_N, -140, 7.6), (ROAD_N, -50, 7.6)):
    A = np.array(P); k = int(np.abs(A[:, 0] - x).argmin()); d = A[min(k + 1, len(A) - 1)] - A[max(k - 1, 0)]; d /= np.linalg.norm(d); crosswalk(A[k][0], A[k][1], yaw_of(-d[1], d[0]), w); CROSS.append(A[k])
edge = ROADS.boundary
for ln in (edge.geoms if edge.geom_type == "MultiLineString" else [edge]):
    for p, q in zip(*(lambda P: (P[:-1], P[1:]))(along(list(ln.simplify(.05).coords), 2.0))):
        c = (p + q) / 2
        if not CORE.contains(Point(*c)) or min(np.linalg.norm(c - k) for k in CROSS) < 6.4: continue
        W.box((c[0], -.05, c[1]), (np.linalg.norm(q - p) + .02, .215, .2), GRAN3, yaw=yaw_of(*(q - p)))
def tall_lamp(x, z, yaw, y=YP, h=7.6, two=False, m=W):
    """가로등: 검은 기둥, 앞으로 굽은 팔, 연노랑 등."""
    m.cyl((x, z), .16, .12, y, y + .5, DARK, seg=8); m.cyl((x, z), .085, .055, y + .5, y + h, DARK, seg=8, cap=False)
    for s in ((1, -1) if two else (1,)):
        dx, dz = math.cos(yaw) * s, -math.sin(yaw) * s; m.beam(T3(x, y + h - .25, z), T3(x + dx * 1.5, y + h + .1, z + dz * 1.5), .06, .06, DARK); m.box((x + dx * 1.6, y + h, z + dz * 1.6), (.62, .10, .26), DARK, yaw=yaw); m.box((x + dx * 1.6, y + h - .07, z + dz * 1.6), (.52, .07, .20), hx("#fff2b0"), yaw=yaw)
def post_lamp(x, z, y=YP, h=3.7, m=W):
    """마당 등: 가는 기둥 위 둥근 등롱."""
    m.cyl((x, z), .14, .10, y, y + .3, DARK, seg=8); m.cyl((x, z), .06, .05, y + .3, y + h, DARK, seg=8, cap=False); m.cyl((x, z), .10, .20, y + h, y + h + .10, DARK, seg=10); m.cyl((x, z), .19, .16, y + h + .10, y + h + .46, hx("#fff2b0"), seg=10); m.cyl((x, z), .26, .05, y + h + .46, y + h + .60, DARK, seg=10)
for x in np.arange(-388, -200, 23.0): q, d, n = road_at(x); p = q - n * 5.7; tall_lamp(p[0], p[1], yaw_of(*n))
AN = np.array(ROAD_N)
for k in range(9, 56, 7): d = AN[k + 1] - AN[k - 1]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); p = AN[k] - n * 5.0; tall_lamp(p[0], p[1], yaw_of(*n))
for a in (-88, -52, 88, 118, 205, 250): p = BC + 20.4 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); post_lamp(p[0], p[1], YB)
for s in (4, 26, 46, 66, 86): p = terr_pt(s, .97); post_lamp(p[0], p[1])
for s in (30, 60, 80): p = terr_pt(s, .02); post_lamp(p[0], p[1], YD)
for x, z in ((-255, 30.5 + 12), (-222, 32), (-190, 23), (-100, -3), (-60, -17), (-20, -31), (20, -45), (-288, 62), (-300, 78), (-232, 63), (-172, 58), (-72, 40), (-60, 8)): post_lamp(x, z)

# ── 부두: 안벽, 계선주, 배, 뜬 선착장 ────────────────────────────────────────────
for P, m in ((QUAY + [(60, -72)], W),):
    for a, b in zip(P, P[1:]): a, b = np.array(a), np.array(b); k = max(1, int(np.linalg.norm(b - a) / 8)); [m.quad(T3(*(a + (b - a) * i / k).tolist()[:1], YP + .02, (a + (b - a) * i / k)[1]), T3((a + (b - a) * (i + 1) / k)[0], YP + .02, (a + (b - a) * (i + 1) / k)[1]), T3((a + (b - a) * (i + 1) / k)[0], Y1 - .6, (a + (b - a) * (i + 1) / k)[1]), T3((a + (b - a) * i / k)[0], Y1 - .6, (a + (b - a) * i / k)[1]), hx("#a19d94")) for i in range(k)]
qd = np.array([51 + 158, -64 - 9.0]); qd /= np.linalg.norm(qd); qn = np.array([qd[1], -qd[0]]); QY = yaw_of(*qd)                                       # 부두 방향(동북동)과 물 쪽
QP = along(QUAY, 1.0)
box_line(W, [np.array(p) - qn * .32 for p in QUAY], .5, .26, YP, GRAN2, 4.0, top=hx("#d9c86a"))
for p in along(QUAY, 12.0)[1:-1]: c = p - qn * 1.1; W.cyl(tuple(c), .20, .16, YP, YP + .42, hx("#2f3337"), seg=10); W.cyl(tuple(c), .27, .27, YP + .42, YP + .52, hx("#2f3337"), seg=10)
for p in along(QUAY, 7.0)[1:]:                                                                                                                       # 고무 방충재
    for h in (-.9, -1.9): c = p + qn * .14; W.box((c[0], h, c[1]), (.5, .62, .22), hx("#1f2124"), yaw=QY)
CHK = PLAZA.difference(unary_union([ROADS, lawns])); shapely.prepare(CHK)
def quay_pt(t, off): return np.array([-158.0, 9.0]) + qd * t - qn * off
for i in range(-34, 52):                                                                                                                             # 부둣길 바둑무늬 돌판
    for j in range(5):
        if (i + j) % 2 == 0 or (i * 7 + j * 5) % 11 == 0: continue
        c = quay_pt(i * 4.0, 6.5 + j * 2.0); q = [c + qd * a + qn * b for a, b in ((-.95, -.95), (.95, -.95), (.95, .95), (-.95, .95))]
        if all(CHK.contains(Point(*p)) for p in q) and c[0] > -296: W.quad(*[T3(p[0], YP + .032, p[1]) for p in q], hx("#e9e5dc") if (i + 2 * j) % 3 else hx("#8f8b82"))
for P, w, c in (([(-300, 100), (-270, 72), (-246, 44), (-236, 30)], 1.6, "#e9e5dc"), ([(-288, 104), (-262, 80), (-236, 46), (-224, 27)], .8, "#8f8b82"), ([(-206, 60), (-196, 44), (-186, 24), (-182, 12)], 1.6, "#e9e5dc"), ([(-92, -18), (-84, 4), (-62, 18), (-44, 12), (-30, -4), (-22, -30)], 2.2, "#e9e5dc"), ([(-80, -24), (-72, -4), (-58, 6), (-46, 0), (-36, -20)], 1.2, "#8f8b82"),
                ([(-100, 70), (-84, 60), (-62, 58), (-40, 50), (-24, 46), (0, 42), (24, 32)], 1.4, "#e9e5dc"), ([(-10, -30), (4, -30), (24, -36), (44, -46)], 1.8, "#e9e5dc")): fill(W, ribbon_poly(smooth_path(P, 40), w).intersection(CHK.buffer(-.4)), YP + .032, hx(c), 6.0)
for i in range(4):
    for j in range(7):                                                                                                                                 # 뱃놀이터 앞 흰 돌판 무늬
        if (i * 3 + j) % 4 == 3: continue
        c = np.array([-313.0, 98.0]) + np.array([.707, -.707]) * (j * 5.0) + np.array([.707, .707]) * (i * 4.6); q = [c + np.array(a) for a in ((-1.5, 0), (0, -1.5), (1.5, 0), (0, 1.5))]
        if all(CHK.contains(Point(*p)) for p in q): W.quad(*[T3(p[0], YP + .032, p[1]) for p in q], hx("#ece8df"))
AN = np.array(ROAD_N)
for sd, o in ((-1, 9.6), (1, 8.4)):                                                                                                                      # 찻길 옆 네모 울타리 화단
    for k in range(5, 50, 3):
        d = AN[k + 1] - AN[k - 1]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]) * sd; p = AN[k] + n * o; yw = yaw_of(*d); q = [p + d * a + n * b for a, b in ((-3.4, -1.4), (3.4, -1.4), (3.4, 1.4), (-3.4, 1.4))]
        if min(np.linalg.norm(p - np.array(c)) for c in ((-243, 109), (-196, 72), (-140, 86), (-50, 66))) < 8 or np.linalg.norm(p - np.array([-289, 117.5])) < 18 or np.linalg.norm(p - np.array([-231.7, 135.5])) < 9 or not all(g_pave.contains(Point(*a)) for a in q): continue
        W.box((p[0], YP, p[1]), (6.6, .34, 2.6), GRAN2, yaw=yw, top=hx("#66803f")); [bushx(W, (p + d * a)[0], YP + .22, (p + d * a)[1], .78, "hedge", .78, 0, yw) for a in (-2.3, -.77, .77, 2.3)]
WS, BLU = hx("#f4f5f3"), hx("#2f6fb0")
def ferry(t, L=46.0, B=10.0):
    """3층 유람선(앞 = +x, 물높이 = 0). 회사 이름·상표는 넣지 않았어요."""
    t.prism(hull_ring(L, B, bow=.24, n=9), -.8, .5, hx("#7a2f2a")); t.prism(hull_ring(L, B * 1.005, bow=.24, n=9), .5, 1.55, hx("#24406e")); t.prism(hull_ring(L, B * 1.01, bow=.24, n=9), 1.55, 1.85, hx("#d9483a")); t.prism(hull_ring(L, B * 1.0, bow=.24, n=9), 1.85, 2.7, WS, top=hx("#b9a98c"))
    WN = hx("#33506a")
    for k, (x0, x1, y, b) in enumerate(((-21, 12.5, 2.7, 8.6), (-20.5, 9.5, 5.4, 8.2), (-6, 7.0, 8.1, 6.2))):
        t.box(((x0 + x1) / 2, y, 0), (x1 - x0, 2.5, b), WS); t.box(((x0 + x1) / 2 + .2, y + 2.5, 0), (x1 - x0 + 1.4, .2, b + 1.0), WS, top=hx("#c9d2d6") if k < 2 else WS)
        for s in (-1, 1):
            for u in np.arange(x0 + 1.4, x1 - .9, 2.1): t.box((u, y + .85, s * (b / 2 + .02)), (1.65, 1.15, .06), WN); t.box((u, y + .80, s * (b / 2 + .035)), (1.75, .06, .05), STEEL)
            t.box(((x0 + x1) / 2, y + .34, s * (b / 2 + .03)), (x1 - x0 - .4, .16, .05), BLU)
        t.box((x1 + .03, y + .95, 0), (.06, 1.15, b - 1.0), WN)
    def rail(P, y):
        for a, b in zip(P, P[1:]):
            a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.linalg.norm(b - a) / 1.6)); [t.beam(T3(a[0], y + h, a[1]), T3(b[0], y + h, b[1]), .05, .05, hx("#e6eaec")) for h in (.45, .9)]; [t.beam(T3(*(a + (b - a) * i / n).tolist()[:1], y, (a + (b - a) * i / n)[1]), T3((a + (b - a) * i / n)[0], y + .9, (a + (b - a) * i / n)[1]), .05, .05, hx("#e6eaec")) for i in range(n + 1)]
    rail([(12.5, 4.6), (17, 3.5), (21.5, 1.0), (21.5, -1.0), (17, -3.5), (12.5, -4.6)], 2.7); rail([(-20.8, -4.3), (-20.8, 4.3), (-7, 4.3)], 8.1); rail([(-20.8, -4.3), (-7, -4.3)], 8.1); rail([(9.8, -4.3), (13, -4.3), (13, 4.3), (9.8, 4.3)], 5.4)
    for x in (-18, -13.5, -9): [t.cyl((x, s * 3.4), .06, .06, 8.1, 10.4, STEEL, seg=6) for s in (-1, 1)]
    t.box((-13.5, 10.4, 0), (11.5, .14, 8.0), hx("#3f86c4")); t.box((3.2, 10.8, 0), (4.4, 1.9, 4.6), WS, top=hx("#d9dcdf")); t.box((5.42, 11.4, 0), (.06, .95, 4.2), hx("#2a3d52")); [t.box((3.6, 11.4, s * 2.32), (3.2, .95, .06), hx("#2a3d52")) for s in (-1, 1)]
    t.beam(T3(1.6, 12.7, 0), T3(1.0, 17.0, 0), .22, .22, WS); t.beam(T3(1.2, 15.2, -1.6), T3(1.2, 15.2, 1.6), .1, .1, WS); t.box((1.9, 14.0, 0), (1.5, .18, .3), hx("#2f3337")); t.cyl((-3.6, 0), .9, .75, 10.8, 13.2, hx("#24406e"), seg=14); t.cyl((-3.6, 0), .93, .90, 12.0, 12.45, hx("#d9483a"), seg=14)
    for u in range(-16, 10, 5):
        for s in (-1, 1): lathe(t, u, s * 5.25, [(.0, 3.1), (.33, 3.1)], hx("#e8642f"), seg=8) if False else t.box((u, 3.0, s * 4.38), (.7, .7, .10), hx("#ee7a34"))
FER = build(ferry); c = quay_pt(22, -6.2); FB = c; PARTS.append(("ferry-dock", "ferry", FER, (c[0], Y1, c[1]), QY, {"kind": "bob", "phase": .4}))
def gangway(p, q, y0, y1, w=1.6, m=W):
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0]]); m.beam(T3(p[0], y0, p[1]), T3(q[0], y1, q[1]), w, .12, hx("#9aa3a8"))
    for s in (-1, 1):
        a, b = p + n * s * w / 2, q + n * s * w / 2
        for h in (.5, 1.0): m.beam(T3(a[0], y0 + h, a[1]), T3(b[0], y1 + h, b[1]), .05, .05, WS)
        for t in np.linspace(0, 1, 6): e = a + (b - a) * t; y = y0 + (y1 - y0) * t; m.beam(T3(e[0], y, e[1]), T3(e[0], y + 1.0, e[1]), .05, .05, WS)
gangway(quay_pt(16, .6), quay_pt(16, -2.2), YP + .3, YP + .05)
def ticket(x, z, yaw):
    t = Mesh(); t.box((0, 0, 0), (5.0, 2.7, 3.0), WS); t.box((0, 2.7, 0), (5.8, .22, 4.0), hx("#2f6fb0")); t.box((0, 1.0, 1.52), (3.6, 1.1, .05), hx("#33506a")); t.box((0, .92, 1.62), (3.8, .07, .34), STEEL); [t.box((s_ * 2.52, .9, .2), (.05, 1.3, 1.5), hx("#33506a")) for s_ in (-1, 1)]; t.box((-1.2, 0, -1.52), (.95, 2.1, .05), hx("#6a7076")); t.box((1.0, .9, -1.53), (1.7, 1.2, .05), hx("#e6f1f6")); t.box((1.0, 1.5, -1.56), (1.5, .4, .04), BLU); place(W, t, x, YP, z, yaw=yaw); s, c = math.sin(yaw), math.cos(yaw); sign("아라뱃길 유람선 타는 곳", x + s * 1.98, YP + 2.81, z + c * 1.98, yaw, 3.6, .22, bg="#2f6fb0", edge="#2f6fb0", off=.04)
tc = quay_pt(29, 11.5); ticket(tc[0], tc[1], QY)
# 흰 뜬 선착장과 하늘색 작은 배 대는 곳, 요트
def pontoon(x, z, yaw, L, w, col, m=F): t = Mesh(); t.box((0, -.35, 0), (L, .85, w), col, top=tint(col, .25)); place(m, t, x, Y1, z, yaw=yaw)
c = quay_pt(-86, -15); pontoon(c[0], c[1], QY + np.pi / 2, 17, 4.2, hx("#dfe3e4"), W); gangway(quay_pt(-86, .4), quay_pt(-86, -7), YP + .1, Y1 + .6)
c = quay_pt(-86, -15); t = Mesh(); [t.box((u, .5, v), (.12, 2.3, .12), STEEL) for u in (-6.5, 0, 6.5) for v in (-1.7, 1.7)]; t.box((0, 2.8, 0), (15.5, .16, 4.4), hx("#eef1f2")); place(W, t, c[0], Y1, c[1], yaw=QY + np.pi / 2)
c = quay_pt(-118, -7.2); pontoon(c[0], c[1], QY, 25, 2.2, hx("#2f7fc8")); [pontoon(*(quay_pt(-128 + 5.2 * i, -10.6)), QY + np.pi / 2, 5.0, 1.6, hx("#2f7fc8")) for i in range(5)]
def yacht(t, L=11.0, mast=False):
    B = L * .30; t.prism(hull_ring(L, B, bow=.42, n=7), -.35, 1.05, WS, top=hx("#d8cbb0")); t.prism(hull_ring(L * 1.002, B * 1.01, bow=.42, n=7), .45, .62, BLU); t.box((-L * .08, 1.05, 0), (L * .46, .95, B * .66), WS); t.box((-L * .06, 1.35, 0), (L * .47, .42, B * .68), hx("#2f4458")); t.box((-L * .10, 2.0, 0), (L * .40, .10, B * .70), WS)
    for s in (-1, 1): t.beam(T3(L * .15, 1.75, s * B * .30), T3(L * .44, 1.70, s * .15), .04, .04, STEEL)
    if mast: t.cyl((L * .06, 0), .07, .05, 2.0, L * 1.25, hx("#e6eaec"), seg=6); t.beam(T3(L * .05, 2.6, 0), T3(-L * .38, 2.6, 0), .16, .20, hx("#2f6fb0")); t.beam(T3(L * .06, L * 1.2, 0), T3(L * .48, 1.2, 0), .03, .03, STEEL); t.beam(T3(L * .06, L * 1.2, 0), T3(-L * .48, 1.2, 0), .03, .03, STEEL)
    else: t.box((-L * .10, 2.1, 0), (L * .2, .75, B * .55), WS); t.box((-L * .02, 2.3, 0), (.05, .45, B * .5), hx("#2f4458"))
YA, YM = build(yacht), build(yacht, 10.0, True)
for i, (a, b, k) in enumerate(((158, -13, 1), (171, -16, 0), (184, -17, 1), (-143, -9, 0), (-139, -16, 1), (195, -15, 0))):
    c = quay_pt(a, b); PARTS.append((f"yacht{i}", "yachtm" if k else "yacht", YM if k else YA, (c[0], Y1, c[1]), QY + np.pi / 2 * (1 if i < 3 or i == 5 else .9), {"kind": "bob", "phase": i * 1.1}))
for a in (152, 165, 178, 191): c = quay_pt(a, -13); pontoon(c[0], c[1], QY + np.pi / 2, 24, 1.8, hx("#c9c2b4"))
for i in range(4): c = quay_pt(-60 + i * 1.6, 3.0); W.box((c[0], YP, c[1]), (.5, .5, .5), hx("#e8642f") if i % 2 else WS, yaw=QY)

# ── 아라인천여객터미널: 고리 건물과 돛 모양 지붕 ─────────────────────────────────────
TC = np.array([-122.0, 46.0]); E1, E2 = np.array([.956, -.292]), np.array([.292, .956]); RA, RB = 37.0, 22.0; ORG, ORG2 = hx("#c8762f"), hx("#b5662a")
def rp(a, k=0.0, ra=None): ra = RA if ra is None else ra; return TC + E1 * (ra + k) * math.cos(a) + E2 * (ra * RB / RA + k) * math.sin(a)                       # a=0 동쪽 끝, 90° 남쪽, 180° 서쪽
def rh(a): return 5.4 + 5.6 * ((1 + math.cos(a - np.pi)) / 2) ** 1.15                                                                                          # 서쪽이 높고 동쪽으로 낮아져요
def terminal(m, v):
    n = 88; A = np.linspace(0, 2 * np.pi, n + 1); pan = [hx("#d3d7d9"), hx("#cbd0d2"), hx("#dbdedf")]; IN = 26.0
    for i in range(n):
        a, b = A[i], A[i + 1]; p, q = rp(a), rp(b); h0, h1 = rh(a), rh(b); y = YP; band0, band1 = h0 - 2.5, h1 - 2.5; door = abs(a - 1.75) < .10 or abs(a - 4.45) < .10; f = (i * 5) % 7
        low = hx("#e8e9e8") if f in (0, 4) else ORG if f in (1, 2, 5) else None
        P, Q = [T3(p[0], y + k, p[1]) for k in (0, band0, h0)], [T3(q[0], y + k, q[1]) for k in (0, band1, h1)]
        if door: m.quad(P[0], Q[0], Q[1], P[1], hx("#6d9fbd"))
        elif low is None: m.quad(P[0], Q[0], T3(q[0], y + .5, q[1]), T3(p[0], y + .5, p[1]), GRAY); m.quad(T3(p[0], y + .5, p[1]), T3(q[0], y + .5, q[1]), Q[1], P[1], hx("#74a6c2"))
        else: m.quad(P[0], Q[0], Q[1], P[1], low)
        m.quad(P[1], Q[1], Q[2], P[2], pan[i % 3])                                                                                                               # 위 띠: 회색 골판
        o0, o1 = rp(a, .16), rp(b, .16); m.beam(T3(o0[0], y + band0, o0[1]), T3(o1[0], y + band1, o1[1]), .30, .16, hx("#8d9296")); m.beam(T3(o0[0], y + h0, o0[1]), T3(o1[0], y + h1, o1[1]), .46, .18, hx("#e4e7e8")); m.beam(T3(o0[0], y + .02, o0[1]), T3(o0[0], y + band0, o0[1]), .10, .14, hx("#7f858a"))
        if low is None and not door:
            for t in (1.9, 3.4): (m.beam(T3(p[0], y + t, p[1]), T3(q[0], y + t, q[1]), .06, .06, hx("#dfe4e6")) if t < band0 - .3 else None)
        a0, b0 = rp(a, 0, IN), rp(b, 0, IN); hi0, hi1 = h0 - .7, h1 - .7                                                                                          # 지붕과 안쪽 벽
        v.quad(T3(p[0], y + h0 - .2, p[1]), T3(q[0], y + h1 - .2, q[1]), T3(b0[0], y + hi1, b0[1]), T3(a0[0], y + hi0, a0[1]), hx("#cfd3d2") if i % 2 else hx("#c6cbca")); v.quad(T3(a0[0], y, a0[1]), T3(b0[0], y, b0[1]), T3(b0[0], y + hi1, b0[1]), T3(a0[0], y + hi0, a0[1]), hx("#7ba6bf") if i % 4 else hx("#d9dcda")); v.beam(T3(a0[0], y + hi0 + .5, a0[1]), T3(b0[0], y + hi1 + .5, b0[1]), .08, .08, STEEL); v.beam(T3(a0[0], y + hi0, a0[1]), T3(a0[0], y + hi0 + .5, a0[1]), .06, .06, STEEL)
    lawn = Polygon([tuple(rp(a, -1, IN)) for a in A[:-1]]); fill(v, lawn, YP + .05, turf_(GR), 6.0); fill(v, lawn.buffer(1.0).difference(lawn), YP + .04, hx("#b06a45"), 6.0)
    # 출입문 처마와 이름
    for ac, ty in ((1.75, 1), (4.45, -1)):
        c = rp(ac, 2.4); d = rp(ac + .05) - rp(ac - .05); yw = yaw_of(*d); m.box((c[0], YP + 3.5, c[1]), (9.0, .26, 4.6), hx("#eceeed"), yaw=yw, top=hx("#d5d8d8"))
        for s in (-1, 1): e = c + d / np.linalg.norm(d) * s * 4.0 + (c - TC) / np.linalg.norm(c - TC) * 1.7; m.cyl(tuple(e), .12, .12, YP, YP + 3.5, WS, seg=10)
    ac = 1.42; c = rp(ac, .20); nr = rp(ac, 1) - rp(ac); yw = math.atan2(nr[0], nr[1]); sign("경인아라뱃길 여객터미널", c[0], YP + rh(ac) - 1.25, c[1], yw, 12.5, 1.15, bg="#d8dcde", fg="#23456b", edge="#d8dcde", off=.14)
    ac = 4.78; c = rp(ac, .20); nr = rp(ac, 1) - rp(ac); yw = math.atan2(nr[0], nr[1]); sign("아라인천여객터미널", c[0], YP + rh(ac) - 1.25, c[1], yw, 10.5, 1.15, bg="#d8dcde", fg="#23456b", edge="#d8dcde", off=.14)
    # 돛 모양 지붕: 고리 서쪽 테두리에서 서쪽 끝(높이 약 31 m)으로 치솟는 흰 강관 그물
    tip = np.array([-183.5, 51.5]); H = 31.0; BA_ = np.linspace(math.radians(122), math.radians(236), 13); K = 14; WT, WT2 = hx("#f0f2f2"), hx("#dfe3e4")
    def S(i, t): a = BA_[i]; r = rp(a, -.6); y0 = YP + rh(a) - .1; e = tip + (r - TC) / np.linalg.norm(r - TC) * .9; p = r + (e - r) * t; bow = math.sin(np.pi * t) * 2.2 * (abs(i - 6) / 6) ** 2; return T3(p[0], y0 + (H - y0) * (t ** 1.55), p[1])
    G = [[S(i, k / K) for k in range(K + 1)] for i in range(13)]
    for i in range(13):
        for k in range(K): v.beam(G[i][k], G[i][k + 1], .34 if i in (0, 12) else .17, .42 if i in (0, 12) else .17, WT)
    for k in range(K + 1):
        for i in range(12): v.beam(G[i][k], G[i + 1][k], .14, .14, WT2)
    for k in range(K):
        for i in range(12): v.beam(G[i + (k + i) % 2][k], G[i + 1 - (k + i) % 2][k + 1], .09, .09, WT2)
    lowr = lambda q: q - T3(0, 1.15, 0)                                                                                                                          # 아래쪽 한 겹(두께 있는 트러스)
    for i in (0, 4, 8, 12):
        for k in range(K): v.beam(lowr(G[i][k]), lowr(G[i][k + 1]), .13, .13, WT2); v.beam(G[i][k], lowr(G[i][k + 1]), .08, .08, WT2)
    for i, bs in ((0, 1), (12, -1)):                                                                                                                             # 하프 줄처럼 늘어선 흰 기둥
        ra = rp(BA_[i], .3); out = E2 * bs
        for j in range(24):
            t = .06 + .94 * j / 23; k = t * K; k0 = min(K - 1, int(k)); p = G[i][k0] + (G[i][k0 + 1] - G[i][k0]) * (k - k0); f = ra + (tip - ra) * (t * .80) + out * (1.2 + 1.6 * t)
            m.beam(T3(f[0], YP - .1, f[1]), p, .15, .15, WT)
        f0, f1 = ra + out * 1.2, ra + (tip - ra) * .80 + out * 2.8; box_line(m, [f0, f1], .55, .34, YP, GRAN2, 5.0)
    for j in range(9):                                                                                                                                            # 돛 아래 주황 벽
        a0, a1 = BA_[0] + (BA_[12] - BA_[0]) * j / 9, BA_[0] + (BA_[12] - BA_[0]) * (j + 1) / 9; p, q = rp(a0, .05), rp(a1, .05); y0, y1 = YP + rh(a0), YP + rh(a1); e0, e1 = 1 - abs(j - 4.5) / 4.5, 1 - abs(j + 1 - 4.5) / 4.5
        v.quad(T3(p[0], y0, p[1]), T3(q[0], y1, q[1]), T3(q[0], y1 + 3.6 * max(0, e1) ** .6, q[1]), T3(p[0], y0 + 3.6 * max(0, e0) ** .6, p[1]), ORG if j % 2 else ORG2)
    # 고리와 통합운영센터를 잇는 흰 지붕(비스듬한 판)
    R0 = [T3(-88, YP + 1.0, 50), T3(-64.5, YP + 5.6, 31.5), T3(-41, YP + 5.2, 32.5), T3(-34, YP + 5.0, 21), T3(-60, YP + 6.2, 22.5), T3(-84, YP + 5.0, 33)]; cc = sum(R0) / 6; up = T3(0, .30, 0)
    for a, b in zip(R0, R0[1:] + R0[:1]): v.tri(cc, a, b, hx("#eceeee")); v.tri(cc - up, a - up, b - up, hx("#c9cdce")); v.quad(a, b, b - up, a - up, hx("#dfe2e2"))
    for x, z in ((-66, 30), (-52, 30.8), (-42, 31), (-60, 23.6), (-46, 22.2), (-78, 33)): W.cyl((x, z), .16, .16, YP, YP + 5.0, WS, seg=10)
terminal(W, V)
for i in range(7):                                                                                                                                                 # 초록·흰 천막 줄
    c = np.array([-71.0, 47.5]) + np.array([4.3, -1.75]) * i; t = Mesh(); [t.beam(T3(a, 0, b), T3(a, 2.2, b), .06, .06, STEEL) for a in (-1.9, 1.9) for b in (-1.9, 1.9)]
    for a, b in (((-2, -2), (2, -2)), ((2, -2), (2, 2)), ((2, 2), (-2, 2)), ((-2, 2), (-2, -2))):
        P0, P1 = T3(a[0], 2.2, a[1]), T3(b[0], 2.2, b[1]); tp = T3(0, 4.0, 0); M0, M1 = P0 * .45 + tp * .55 - T3(0, .22, 0), P1 * .45 + tp * .55 - T3(0, .22, 0); t.quad(P0, P1, M1, M0, hx("#2f9a5a") if i % 2 else WS); t.tri(M0, M1, tp, WS if i % 2 else hx("#2f9a5a")); t.quad(P0, P1, P1 - T3(0, .28, 0), P0 - T3(0, .28, 0), WS)
    place(W, t, c[0], YP, c[1], yaw=.385)
print("terminal", len(W.i) // 3, len(V.i) // 3)

# ── 경인항 통합운영센터(굽은 유리·돌 건물)와 아라타워 ──────────────────────────────────
STN, STN2 = hx("#dad1bd"), hx("#cfc6b1")
def facade(m, P, y0, y1, floors, kind, col, step=3.2):
    """바깥 꺾은선 P(바깥이 오른쪽)를 따라 벽과 창. kind: glass(통유리) · stone(작은 창) · mix(가운데 통유리)."""
    P = along(P, step); n = len(P) - 1; fh = (y1 - y0) / floors
    for i in range(n):
        p, q = P[i], P[i + 1]; d = (q - p) / np.linalg.norm(q - p); o = np.array([-d[1], d[0]]) * 1.0; m.quad(T3(p[0], y0, p[1]), T3(q[0], y0, q[1]), T3(q[0], y1, q[1]), T3(p[0], y1, p[1]), col); big = kind == "glass" or (kind == "mix" and .17 < (i + .5) / n < .97)
        for f in range(floors):
            a0, a1, h0, h1 = (.03, .97, .10, .97) if big else (.24, .66, .34, .80); e = o * .07; u, w = p + (q - p) * a0 + e, p + (q - p) * a1 + e; ya, yb = y0 + fh * (f + h0), y0 + fh * (f + h1); m.quad(T3(u[0], ya, u[1]), T3(w[0], ya, w[1]), T3(w[0], yb, w[1]), T3(u[0], yb, u[1]), [hx("#6ba2c3"), hx("#7aafcd"), hx("#5f97ba")][(i * 3 + f * 5) % 3])
            if big: c = (p + q) / 2 + o * .10; m.beam(T3(c[0], ya, c[1]), T3(c[0], yb, c[1]), .06, .05, hx("#cfd8dd")); mm = (ya + yb) / 2; m.beam(T3(*(p + o * .10).tolist()[:1], mm, (p + o * .10)[1]), T3((q + o * .10)[0], mm, (q + o * .10)[1]), .05, .05, hx("#cfd8dd"))
        m.beam(T3(*(p + o * .1).tolist()[:1], y0, (p + o * .1)[1]), T3((p + o * .1)[0], y1, (p + o * .1)[1]), .10, .12, hx("#e3e6e6") if big else shade(col, .08))
def flat_roof(m, P, y, col, rim, h=.9):
    g = Polygon(P).buffer(0); fill(m, g, y, col, 8.0)
    for a, b in zip(P, P[1:] + P[:1]): a, b = np.array(a, float), np.array(b, float); m.beam(T3(a[0], y + h / 2, a[1]), T3(b[0], y + h / 2, b[1]), .4, h + .2, rim)
SF = smooth_path([(-47.8, 28.8), (-31.5, 31.5), (-12.8, 34)], 10); SG = smooth_path([(-12.8, 34), (3.5, 31.5), (21, 24), (36, 9), (46, -6), (50, -21)], 20)
NG = [(50, -21), (36, -24), (16, -21), (-1.5, -8), (-12.8, -5)]; NF = [(-12.8, -5), (-31.5, 0), (-43, 16), (-47.8, 28.8)]; YG = 19.0
facade(W, SF, YP, 9.4, 2, "glass", hx("#c9cfd2")); facade(W, SG, YP, YG, 5, "mix", STN); facade(W, NG, YP, YG, 5, "stone", STN2, 3.6); facade(W, NF, YP, 9.4, 2, "stone", STN2, 3.6); facade(W, [(-12.8, 34), (-12.8, -5)][::-1] if False else [(-12.8, -5), (-12.8, 34)], 9.4, YG, 3, "stone", STN2, 3.6)
flat_roof(V, [tuple(p) for p in SF] + [tuple(p) for p in NF[:-1]], 9.4, hx("#c4c8c7"), hx("#dfe2e2")); flat_roof(V, [tuple(p) for p in SG] + [tuple(p) for p in NG[1:]], YG, hx("#b9bdbc"), hx("#a9afb2"), 1.7)
V.box((-30, 9.45, 15), (19, .10, 11), hx("#3f8f55"), yaw=.35); [V.box((-30 + a * .94 + b * .34, 9.56, 15 - a * .34 + b * .94), s, hx("#e9efe6"), yaw=.35) for a, b, s in ((0, 0, (.12, .03, 9.6)), (-8.8, 0, (.12, .03, 9.6)), (8.8, 0, (.12, .03, 9.6)), (0, 4.8, (17.6, .03, .12)), (0, -4.8, (17.6, .03, .12)))]     # 옥상 풋살장
for x, z, w, h, d in ((22, -8, 9, 2.6, 7), (34, -12, 6, 1.8, 5), (30, 2, 5, 1.4, 4)): V.box((x, YG, z), (w, h, d), hx("#cfd3d3"), yaw=.3)
# 정문(남쪽 유리 날개와 돌 벽 사이)
DO = np.array([-19.5, 33.2]); W.box((DO[0], YP + 3.3, DO[1] + 1.8), (9.5, .30, 4.2), hx("#e9ebea"), yaw=-.12); W.box((DO[0], YP, DO[1] + .15), (6.4, 3.0, .30), hx("#dfe4e6"), yaw=-.12); [W.box((DO[0] + u, YP + .05, DO[1] + .15 + u * .12 + .05), (1.35, 2.75, .30), hx("#74a6c2"), yaw=-.12) for u in (-2.25, -.75, .75, 2.25)]; [W.cyl((DO[0] + s * 4.2, DO[1] + 3.3 + s * .5), .12, .12, YP, YP + 3.3, WS, seg=10) for s in (-1, 1)]
sign("경인항 통합운영센터", DO[0], YP + 3.46, DO[1] + 3.95, -.12 + 0.0, 7.2, .52, bg="#e9ebea", fg="#23456b", edge="#e9ebea", off=.05)
sign("아라타워 전망대 · 아라리움", DO[0] - 7.6, YP + 2.2, DO[1] - .35, -.10, 3.6, .8, s="1층 전시관 · 23층 전망대", bg="#ffffff", fg="#23456b", edge="#3f7eb2", off=.35)
TW = np.array([2.0, 13.0]); TY = .296
def tower(m, pane):
    w = Mesh(); B, G = hx("#dfe1df"), hx("#3f7eb2"); SX, SZ, YS = 6.6, 5.2, 57.0
    w.box((0, 0, 0), (SX * 2 - .3, YS, SZ * 2 - .3), hx("#6aa0c0"))                                                                                   # 창 띠(파랑)를 속에, 흰 판을 겉에
    for k in range(11): w.box((0, .4 + k * 5.15, 0), (SX * 2, 4.35, SZ * 2), B if k % 2 else hx("#e8e9e7")); [w.box((0, .4 + k * 5.15 + h, 0), (SX * 2 + .05, .06, SZ * 2 + .05), hx("#b9bdbc")) for h in (1.45, 2.9)]
    w.box((-SX + 1.8, 0, SZ - 1.2), (4.2, YS, 3.0), hx("#6099bd"))                                                                                     # 남서쪽 모서리: 위아래로 이어진 푸른 유리
    for h in np.arange(1.5, YS, 1.72): w.box((-SX + 1.8, h, SZ - 1.2), (4.26, .07, 3.06), hx("#cfdbe2"))
    for u in (-SX - .28, -SX + 1.1, -SX + 2.5, -SX + 3.9): w.box((u, 0, SZ + .28), (.09, YS, .09), hx("#cfdbe2"))
    X0, X1, Z0, Z1, YH = -17.0, 13.0, -8.4, 9.4, 63.2; lo = [(-SX, -SZ), (SX, -SZ), (SX, SZ), (-SX, SZ)]; hi = [(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)]             # 넓어지는 밑면(회색 판)
    for i in range(4):
        a, b, c, d = lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]
        for k in range(6):
            t0, t1 = k / 6, (k + 1) / 6; q = lambda p, r, t: (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t); p0, p1, p2, p3 = q(a, d, t0), q(b, c, t0), q(b, c, t1), q(a, d, t1); y0, y1 = YS - .3 + (YH - YS + .3) * t0, YS - .3 + (YH - YS + .3) * t1; w.quad(T3(p0[0], y0, p0[1]), T3(p1[0], y0, p1[1]), T3(p2[0], y1, p2[1]), T3(p3[0], y1, p3[1]), hx("#9ba1a5") if k % 2 else hx("#a8aeb1"))
    def level(y0, y1, x0, x1, z0, z1, see, open_=()):
        """한 층: 바닥판·유리·세로 창살·비스듬한 흰 기둥. see 쪽 창은 비치는 유리."""
        w.box(((x0 + x1) / 2, y0 - .45, (z0 + z1) / 2), (x1 - x0 + 1.2, .5, z1 - z0 + 1.2), hx("#eceeed"), top=hx("#c8c4ba")); sd = {"S": ((x0, z1), (x1, z1)), "E": ((x1, z1), (x1, z0)), "N": ((x1, z0), (x0, z0)), "W": ((x0, z0), (x0, z1))}
        for k, (a, b) in sd.items():
            a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = int(round(L / 1.7))
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; ctr = (p + q) / 2; op = k in open_ and (k == "S" and ctr[0] > x1 - 8 or k == "E" and ctr[1] > z1 - 8)
                if not op:
                    if k in see: pane.quad(*[T3(*v) for v in ((p[0], y0 + .05, p[1]), (q[0], y0 + .05, q[1]), (q[0], y1 - .5, q[1]), (p[0], y1 - .5, p[1]))], tagged(hx("#8fc0d8"), 58))
                    else: w.quad(T3(p[0], y0 + .05, p[1]), T3(q[0], y0 + .05, q[1]), T3(q[0], y1 - .5, q[1]), T3(p[0], y1 - .5, p[1]), [hx("#6aa5c6"), hx("#79b2cf"), hx("#5d99bc")][i % 3])
                    w.beam(T3(p[0], y0, p[1]), T3(p[0], y1 - .4, p[1]), .09, .12, hx("#dfe5e8")); w.beam(T3(p[0], y0 + 1.1, p[1]), T3(q[0], y0 + 1.1, q[1]), .05, .06, hx("#dfe5e8"))
                else: [w.beam(T3(p[0], y0 + h, p[1]), T3(q[0], y0 + h, q[1]), .06, .06, WS) for h in (.55, 1.1)]; w.beam(T3(p[0], y0, p[1]), T3(p[0], y0 + 1.1, p[1]), .06, .06, WS)
    level(63.6, 67.6, X0 + .8, X1 - .8, Z0 + .6, Z1 - .8, ("W", "S", "N")); level(67.9, 71.9, X0 - .4, X1 + 1.6, Z0 - .2, Z1 + .4, ("W", "S", "N", "E"), ("S", "E"))
    w.box((-1.4, 71.6, .6), (33.6, .7, 20.0), hx("#eceeed"), top=hx("#b8a88c")); [w.beam(T3(a[0], 73.1, a[1]), T3(b[0], 73.1, b[1]), .3, 2.0, hx("#dfe2e2")) for a, b in (((-18, -9.2), (15.2, -9.2)), ((-18, 10.4), (15.2, 10.4)), ((-18, -9.2), (-18, 10.4)), ((15.2, -9.2), (15.2, 10.4)))]
    w.box((-1, 63.65, .2), (12.5, 8.0, 7.6), hx("#b98a4e"))                                                                                              # 가운데 나무벽 심지
    for u in (-15.2, -9.5, -4): w.beam(T3(u, 63.6, 8.2), T3(u + 2.6, 67.2, 7.6), .38, .38, WS); w.beam(T3(u, 63.6, -7.2), T3(u + 2.6, 67.2, -6.6), .38, .38, WS)
    for v_ in (-6.2, 8.6): w.beam(T3(-15.6, 67.9, v_), T3(-15.0, 71.5, v_ - 2.0), .26, .26, WS)
    for u, v_ in ((13.6, 9.0), (6.4, 9.2), (13.8, 2.0)): w.beam(T3(u, 67.9, v_), T3(u - 2.0, 71.6, v_ - 1.2), .42, .42, WS)
    P0 = [T3(4, 72.3, -6), T3(13, 72.3, -6), T3(13, 72.3, 5), T3(4, 72.3, 5)]; tp = T3(12, 78.6, -.5); [w.tri(P0[i], P0[(i + 1) % 4], tp, hx("#4fa7a4")) for i in range(4)]; [w.beam(P0[i], tp, .22, .22, WS) for i in range(4)]                      # 옥상 유리 지붕
    [w.beam(P0[i] + (tp - P0[i]) * t, P0[(i + 1) % 4] + (tp - P0[(i + 1) % 4]) * t, .10, .10, WS) for i in range(4) for t in (.33, .66)]; w.cyl((-9, -4), .10, .05, 72.3, 82.0, hx("#d8dbdc"), seg=6)
    for x, z_ in ((-16.0, 5.0), (-16.0, -4.4)): w.box((x, 67.92, z_), (.62, .55, .62), hx("#e2b33a")); w.cyl((x, z_), .06, .06, 68.4, 69.0, DARK, seg=8); w.beam(T3(x + .3, 69.05, z_), T3(x - .42, 69.12, z_), .20, .20, hx("#5b6267"))                               # 망원경
    w.box((-12.0, 67.92, -.2), (.6, .46, 3.2), hx("#6a5a4c"))
    c, s = math.cos(TY), math.sin(TY); o = lambda X, Z: (TW[0] + X * c + Z * s, TW[1] - X * s + Z * c); place(m, w, TW[0], 0, TW[1], yaw=TY); return o
_p = Mesh(); TO_ = tower(V, _p); place(P_, _p, TW[0], 0, TW[1], yaw=TY)
q = TO_(-4, 10.4); sign("경인아라뱃길", q[0], 73.1, q[1], TY, 16.0, 1.9, bg="#dfe2e2", fg="#23456b", edge="#dfe2e2", off=.25); q = TO_(-18, .6); sign("경인아라뱃길", q[0], 73.1, q[1], TY - np.pi / 2, 14.5, 1.9, bg="#dfe2e2", fg="#23456b", edge="#dfe2e2", off=.25)
q = TO_(-1, 10.6);
print("tower", len(W.i) // 3, len(V.i) // 3)

# ── 태양광 지붕 주차장, 정류장, 관리동, 배 빌리는 곳 ───────────────────────────────────
CARS = []; RB_ = [hx(c) for c in ("#e2473a", "#f08a3a", "#f3cf3a", "#5ab35a", "#3f9fd0", "#5a62b8", "#a05ab8")]
def stall_(p, d, n, k):
    """차 한 대씩 서는 흰 주차선(2.55 m 간격)"""
    c = hx("#e4e3dc"); q = lambda s, t: T3((p + d * s + n * t)[0], .052, (p + d * s + n * t)[1])
    for i in range(k + 1): s_ = (i - .5) * 2.55; v = [q(s_ - .055, -2.45), q(s_ + .055, -2.45), q(s_ + .055, 2.45), q(s_ - .055, 2.45)]; W.quad(*(v if np.cross(v[1] - v[0], v[3] - v[0])[1] > 0 else v[::-1]), c)
def solar(a, b, w=11.0, m=F):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); L = np.linalg.norm(b - a); k = int(L / 2.6); yw = yaw_of(*d); H = lambda i: 3.7 + .32 * math.sin(i * .9)
    for i in range(k):
        p, q = a + d * L * i / k, a + d * L * (i + 1) / k; h0, h1 = H(i), H(i + 1); e = [T3(*(p - n * w / 2).tolist()[:1], h0 + .7, (p - n * w / 2)[1]), T3((q - n * w / 2)[0], h1 + .7, (q - n * w / 2)[1]), T3((q + n * w / 2)[0], h1, (q + n * w / 2)[1]), T3((p + n * w / 2)[0], h0, (p + n * w / 2)[1])]
        m.quad(*e, hx("#22344a")); o_ = T3(0, .10, 0); m.quad(e[3] - o_, e[2] - o_, e[1] - o_, e[0] - o_, tagged(hx("#c3c9cc"), 116))       # 밑면: 밝은 회색 뒤판과 가로·세로 뼈대(짙은 판 한 겹이라 주차장 지붕 밑이 새까맣던 것)
        for t in (.14, .38, .62, .86): m.beam(e[0] + (e[3] - e[0]) * t - T3(0, .17, 0), e[1] + (e[2] - e[1]) * t - T3(0, .17, 0), .08, .14, STEEL)
        m.beam(e[0] - T3(0, .26, 0), e[3] - T3(0, .26, 0), .10, .16, STEEL); [m.beam(e[0] + (e[3] - e[0]) * t + T3(0, .03, 0), e[1] + (e[2] - e[1]) * t + T3(0, .03, 0), .07, .04, hx("#8fa3b2")) for t in (.02, .25, .5, .75, .98)]; m.beam(e[3] - T3(0, .12, 0), e[2] - T3(0, .12, 0), .12, .30, RB_[i % 7])
        if i % 3 == 0: c = p; m.box((c[0], 0, c[1]), (.28, h0 + .3, .28), STEEL, yaw=yw)
    for s in (-1, 1): p = a + d * 2.0 + n * s * 2.75; CARS.append([round(p[0], 1), round(p[1], 1), round(math.degrees(yw), 1), int(L / 2.55) - 2, int(rnd.i(7)), .02]); stall_(p, d, n * s, int(L / 2.55) - 2)
for a, b in (((-76, 97), (14, 67)), ((-61, 110), (21, 82)), ((-44.5, 123.5), (26, 98)), ((40, 57), (82, 43)), ((45, 73), (90, 58)), ((50, 88.5), (96, 73))): solar(a, b)
def shelter(x, z, yaw):
    t = Mesh(); t.box((0, 2.5, 0), (9.0, .12, 2.2), hx("#5fa8c8") if False else hx("#e6eaea")); [t.box((u, 0, -.8), (.10, 2.5, .10), DARK) for u in (-4.2, -1.4, 1.4, 4.2)]; t.box((0, .9, -.85), (8.6, 1.3, .05), hx("#8fb8c8")); t.box((0, .42, -.4), (5.6, .07, .42), WOOD3); [t.box((u, 0, -.4), (.08, .42, .36), DARK) for u in (-2.4, 0, 2.4)]; place(W, t, x, YP, z, yaw=yaw); s, c = math.sin(yaw), math.cos(yaw); sign("아라인천여객터미널 정류장", x + s * 1.1, YP + 2.56, z + c * 1.1, yaw, 4.2, .26, bg="#2f6fb0", edge="#2f6fb0", off=.03)
shelter(-86, 71.5, .33)
def service(x, z, yaw):
    """광장 관리동(화장실·편의시설): 회색 돌 단층."""
    t = Mesh(); t.box((0, 0, 0), (25, 3.7, 8.6), hx("#9a9b96")); t.box((0, 3.7, 0), (26.4, .5, 10.0), hx("#d5d6d2"), top=hx("#b9bbb8")); [t.box((u, 4.2, -.5), (3.2, .9, 2.6), hx("#c9cccb")) for u in (-8, 0, 7)]
    for u in np.arange(-10.5, 11, 3.0): t.box((u, .9, 4.33), (2.2, 1.9, .06), hx("#5b8fae")); t.box((u, 1.8, 4.38), (2.2, .05, .05), STEEL)
    for u in (-6, 6): t.box((u, 0, 4.36), (1.6, 2.4, .07), hx("#e2ddcf")); t.box((u, .05, 4.42), (1.3, 2.25, .06), hx("#6d5a48"))
    place(W, t, x, YP, z, yaw=yaw); s, c = math.sin(yaw), math.cos(yaw); sign("정서진 편의시설", x + s * 5.0, YP + 3.95, z + c * 5.0, yaw, 4.6, .42, bg="#d5d6d2", fg="#3d4a52", edge="#d5d6d2", off=.03)
service(-289, 117.5, math.radians(38))
sv = np.array([-289.0, 117.5]); su, sn = np.array([math.cos(math.radians(38)), -math.sin(math.radians(38))]), np.array([math.sin(math.radians(38)), math.cos(math.radians(38))])      # 건물 길이 방향, 앞(남동)쪽
for i in range(7): p = sv + su * (-10.5 + i * 1.05) + sn * 7.0; W.beam(T3(*(p - sn * .5).tolist()[:1], YP + .5, (p - sn * .5)[1]), T3((p + sn * .5)[0], YP + .5, (p + sn * .5)[1]), .05, .05, STEEL); (bicycle(W, p[0] + su[0] * .35, p[1] + su[1] * .35, yaw_of(*sn), col=hx(["#3f9a5a", "#f3c23a", "#3f8fd0"][i % 3]), y=YP, basket=True) if i != 4 else None)
p = sv + su * -1.6 + sn * 7.4; board(p[0], p[1], math.radians(38), "자전거 빌리는 곳", "아라자전거길 · 헬멧을 꼭 써요", 2.0, 1.0, bg="#eaf4e6", fg="#2f5a3a", edge="#3f9a5a")
for a in (3.0, 6.5, 10.0): p = sv + su * a + sn * 7.6; W.box((p[0], YP, p[1]), (1.9, .5, .8), GRAN2, yaw=math.radians(38), top=hx("#5a4632")); [bushx(W, *(lambda q: (q[0], YP + .42, q[1]))(p + su * t), .42, "azalea", .85, PINKS[i_]) for i_, t in enumerate((-.55, 0, .55))]
for a in (-8, -2, 4, 10): p = sv + su * a + sn * 13.0; W.box((p[0], YP, p[1]), (2.6, .42, 2.6), GRAN2, yaw=math.radians(38), top=hx("#66803f")); tree_mark(W, p[0], YP + .36, p[1], 5.2, ["cherry", "maple", "zelkova", "cherry"][int(a + 8) // 6]); [bush_mark(W, *(lambda q: (q[0], YP + .36, q[1]))(p + su * u + sn * v), .45, "shrub") for u, v in ((.8, .8), (-.8, .8), (.8, -.8), (-.8, -.8))]
for t in (0, 1):
    p = sv + su * (13.4 + t * 1.0) + sn * 1.0; W.box((p[0], YP, p[1]), (.95, 1.9, .8), hx(["#c8433a", "#3f7fb8"][t]) if t == 0 else hx("#3b6f9f"), yaw=math.radians(38)); f = p + sn * .42; W.box((f[0], YP + .75, f[1]), (.7, .95, .04), hx("#e6eaea"), yaw=math.radians(38))                                                                                          # 음료 자판기
for i, (x, z, c) in enumerate(((-322, 84, "#f0f1ee"), (-315, 91, "#dfe4e6"), (-331, 97, "#e9e6dc"), (-322, 103, "#cfd6d8"))): t = Mesh(); t.box((0, 0, 0), (7.4, 2.8, 4.6), hx(c)); t.box((0, 2.8, 0), (8.0, .16, 5.2), hx(["#2f7fc8", "#8f989c", "#2f7fc8", "#8f989c"][i])); t.box((0, .9, 2.32), (3.4, 1.2, .05), hx("#41637a")); t.box((2.8, .05, 2.33), (1.0, 2.1, .05), hx("#6a7076")); place(W, t, x, YP, z, yaw=.78)
def boat_rack(x, z, yaw):
    t = Mesh(); [t.box((u, 0, v), (.10, 1.9, .10), STEEL) for u in (-1.6, 1.6) for v in (-.5, .5)]; [t.beam(T3(u, h, -.6), T3(u, h, .6), .08, .06, STEEL) for u in (-1.6, 1.6) for h in (.35, 1.0, 1.65)]
    for i, h in enumerate((.42, 1.07, 1.72)):
        for j, v in enumerate((-.30, .30)): ellipsoid(t, (0, h + .14, v), (1.95, .16, .27), 0.0, hx(["#f08a3a", "#3f8fd0", "#f3cf3a", "#e2473a", "#4aa860", "#38b7d5"][i * 2 + j]), n=10, k=9); t.box((0, h + .22, v), (.8, .06, .32), hx("#2f3337"))
    place(W, t, x, YP, z, yaw=yaw)
boat_rack(-312, 78, .78); boat_rack(-307.5, 73.4, .78)
for x, z, k in ((-304, 92, "cherry"), (-296, 100, "zelkova"), (-286, 57.5, "cherry"), (-270, 50.5, "cherry"), (-250, 42.5, "zelkova")): W.box((x, YP, z), (2.6, .44, 2.6), GRAN2, yaw=.3, top=hx("#66803f")); tree_mark(W, x, YP + .38, z, 5.0, k); [bushx(W, x + a, YP + .38, z + b, .46, "azalea", .8, PINKS[int(abs(x + a)) % 5]) for a, b in ((.8, .7), (-.8, .7), (.7, -.8), (-.7, -.8))]
p = (-297, 75); board(p[0], p[1], .53, "아라뱃길 뱃놀이", "수상 자전거 · 작은 배 타는 곳", 2.4, 1.2, bg="#e6f1f6", fg="#27506b", edge="#3f7eb2")
for i, (x, z) in enumerate(((-292, 67), (-284, 72), (-296, 84), (-280, 64))):                                                                                    # 파라솔 자리
    W.cyl((x, z), .04, .04, YP, YP + 2.5, STEEL, seg=6); W.cyl((x, z), 1.6, .05, YP + 2.05, YP + 2.6, hx(["#2f7fc8", "#f0ede4", "#2f7fc8", "#f0ede4"][i]), seg=8, cap=False); W.cyl((x, z), .55, .55, YP + .70, YP + .75, WS, seg=14); W.cyl((x, z), .05, .05, YP, YP + .7, STEEL, seg=6)
    for a in (0, 2.1, 4.2): W.box((x + 1.0 * math.cos(a), YP, z + 1.0 * math.sin(a)), (.42, .45, .42), WS, yaw=-a)
def flag_poles():
    for i, (x, c) in enumerate(((-93, ["#f4f4f2", "#f4f4f2"]), (-89.5, ["#2f6fb3", "#4aa0c8"]), (-86, ["#3f9a5a", "#f0c23a"]))):
        z = 14 - i * 1.1; W.cyl((x, z), .08, .05, YP, YP + 10, hx("#e4e7e8"), seg=8); W.cyl((x, z), .10, .10, YP + 10, YP + 10.14, hx("#e0b23a"), seg=8); W.box((x, YP, z), (1.0, .3, 1.0), GRAN2)
        PARTS.append((f"flag{i}", f"flag{i}", build(lambda t: cloth_flag(t, 2.6, 1.7, [hx(q) for q in c])), (x + .06, YP + 9.7, z), 0.0, {"kind": "flag", "phase": i * 1.3}))
flag_poles()

# ── 풍력발전기: 기둥 약 70 m, 날개 약 37 m ─────────────────────────────────────────
WT0 = np.array([-51.0, 355.0]); ty = 135.0
def turbine():
    x, z = WT0; y = GY(x, z); F.cyl((x, z), 4.6, 4.4, y - .3, y + .5, GRAN2, seg=24); K = [(2.15, 0), (1.95, 18), (1.7, 38), (1.45, 56), (1.3, 69)]
    for (r0, h0), (r1, h1) in zip(K, K[1:]): F.cyl((x, z), r0, r1, y + .4 + h0, y + .4 + h1, hx("#eef0ef"), seg=20, cap=False)
    yw = math.radians(ty); d = np.array([math.cos(yw), -math.sin(yw)]); t = Mesh(); tube(t, [T3(-6.0, 0, 0), T3(-5.4, 0, 0), T3(2.0, 0, 0), T3(2.9, 0, 0)], [1.0, 1.75, 1.75, 1.35], hx("#e8ebeb"), n=16); place(F, t, x, y + 71, z, yaw=yw)
    r = Mesh(); tube(r, [T3(0, 0, 0), T3(1.2, 0, 0), T3(2.0, 0, 0), T3(2.5, 0, 0)], [1.45, 1.4, .95, .15], hx("#eef0ef"), n=16)
    for k in range(3):
        a = k * 2 * np.pi / 3; u, s = np.array([0, math.cos(a), math.sin(a)]), np.array([0, -math.sin(a), math.cos(a)]); prof = [(1.0, .55, .55, .5), (4, .8, 1.5, .35), (8, .7, 1.9, .26), (16, .55, 1.4, .18), (26, .4, .95, .12), (35, .22, .45, .06), (37.2, .02, .05, .02)]; R_ = []
        for (l, lead, trail, th) in prof: c = T3(1.0, 0, 0) + u * l; R_.append([c + s * lead, c + T3(th, 0, 0) - s * .1, c - s * trail, c - T3(th, 0, 0) - s * .1])
        for A, B in zip(R_, R_[1:]): [r.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], hx("#f3f5f4")) for j in range(4)]
    h = np.array([x, z]) + d * 3.0; PARTS.append(("rotor-clear", "rotor", r, (h[0], y + 71, h[1]), yw, {"kind": "spin", "speed": .75}))
turbine()

# ── 먼 땅과 물: 아라뱃길, 갯벌, 건너편 갑문·배수문, 창고 ────────────────────────────────────
CANAL = Polygon([(-484, 22), (-470, 4)] + BANK[1:] + QUAY[1:] + [(60, -72), (41, -118), (300, -205), (900, -405), (1420, -575), (1660, -610), (3600, -900), (3600, -985), (1660, -700), (1500, -1015), (900, -823), (71, -549), (-343, -412), (-254, -189), (-484, -121), (-500, -106), (-566, -66), (-552, -44)]).buffer(0)
fill(L_, CANAL, Y1, WATER_C, 60.0)
NLAND = Polygon([(-343, -412), (71, -549), (900, -823), (1500, -1015), (1660, -700), (3600, -985), (3600, -3200), (-1700, -3200), (-1900, -900), (-1250, -339), (-657, -342), (-600, -330)]); SLAND = Polygon([(430, 500), (430, -248), (900, -405), (1420, -575), (1660, -610), (3600, -900), (3600, 4200), (-900, 4200), (-900, 1040), (-446, 850), (-206, 752), (60, 660), (60, 545)])
FG = lambda x, z: mix(hx("#8b9a68"), hx("#a39c86"), soft_t(x, z, 6)); fill(L_, NLAND, -.1, turf_(FG), 110.0); fill(L_, SLAND, -.1, turf_(FG), 110.0)
HWY = [(1500, 170), (794, 380), (434, 490), (144, 600), (-206, 712), (-446, 806), (-790, 938)]; hw = ribbon_poly(HWY, 46); fill(L_, hw.buffer(16), -.05, hx("#7f8a62"), 60.0)
for a, b in zip(HWY, HWY[1:]): a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); [F.quad(T3((a + n * o0)[0], 2.6 + h, (a + n * o0)[1]), T3((b + n * o0)[0], 2.6 + h, (b + n * o0)[1]), T3((b + n * o1)[0], 2.6 + h2, (b + n * o1)[1]), T3((a + n * o1)[0], 2.6 + h2, (a + n * o1)[1]), c) for o0, o1, h, h2, c in ((-34, -20, -2.7, 0, hx("#7f8a62")), (-20, 20, 0, 0, hx("#66696c")), (20, 34, 0, -2.7, hx("#7f8a62")), (-.8, .8, .1, .1, hx("#d8d6cc")))]
# 갯벌: 회갈색, 둑에서 멀어지며 낮아져 바다에 잠겨요
MUD = Polygon([(-505, 60), (-462, 68)] + [tuple(p) for p in np.array(SEAWALL) + np.array([-3.6, 3.6])] + [(60, 560), (60, 640), (-206, 730), (-446, 826), (-900, 1010), (-1150, 900), (-900, 640), (-760, 470), (-640, 300), (-560, 150)]).buffer(0)
def mud_y(x, z): return -4.05 - .62 * sstep(200, 520, float(LineString(SEAWALL).distance(Point(x, z)))) - .08 * soft_t(x, z, 3)
fill(L_, MUD, mud_y, lambda x, z: mix(hx("#766d58"), hx("#5e5746"), soft_t(x, z, 2.2)), 16.0)
def creek(P, w0, w1):
    P = np.array(smooth_path(P, 44)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.c_[-T[:, 1], T[:, 0]]
    for i in range(len(P) - 1):
        for o0, o1, c, dy in ((-1.7, -.6, "#4b473e", .05), (-.6, .6, "#5f7d86", .08), (.6, 1.7, "#4b473e", .05)):
            wa, wb = w0 + (w1 - w0) * i / len(P), w0 + (w1 - w0) * (i + 1) / len(P); q = [P[i] + N[i] * o0 * wa, P[i + 1] + N[i + 1] * o0 * wb, P[i + 1] + N[i + 1] * o1 * wb, P[i] + N[i] * o1 * wa]; F.quad(*[T3(a[0], mud_y(*a) + dy, a[1]) for a in q], hx(c))
creek([(-600, 330), (-500, 390), (-430, 410), (-360, 370), (-320, 330), (-280, 330), (-240, 350), (-190, 400)], 5.0, .6); creek([(-430, 410), (-380, 460), (-310, 480), (-250, 520), (-180, 540)], 2.6, .4); creek([(-360, 370), (-370, 310), (-400, 260), (-420, 200), (-450, 150)], 2.4, .35); creek([(-320, 330), (-330, 280), (-345, 240)], 1.4, .3); creek([(-500, 390), (-520, 320), (-505, 240)], 2.0, .4); creek([(-640, 560), (-520, 600), (-400, 620), (-300, 610), (-200, 640)], 4.2, .6); creek([(-280, 330), (-262, 300), (-262, 285)], 1.0, .25)
for i in range(46): x, z = rnd.u(-560, -200), rnd.u(210, 520); (MUD.contains(Point(x, z)) and [F.cyl((x + a, z + b), .12, .03, mud_y(x, z), mud_y(x, z) + .5, hx("#f4f4f0") if i % 3 else hx("#7f8a92"), seg=5) for a, b in ((0, 0), (1.2, .8), (-.7, 1.4))])                    # 쉬는 물새(어림)
# 물길 쪽 비탈: 둑과 부두 서쪽
slope_stones(along(BANK, 5.0), .05, -3.3, 5.0, -1, F, lambda p: p[0] > -360)
for P, y0 in (([(41, -118), (300, -205), (900, -405), (1420, -575)], 1.0), ([(-343, -412), (71, -549), (900, -823), (1500, -1015)], 1.0), ([(-1250, -339), (-657, -342), (-600, -330)], 1.0)):
    for a, b in zip(P, P[1:]): F.quad(T3(a[0], .2, a[1]), T3(b[0], .2, b[1]), T3(b[0], -5, b[1]), T3(a[0], -5, a[1]), hx("#a39f95"))
def lock():
    """아라서해갑문: 나란한 갑거 둘, 문집의 유리 지붕, 가운데 황포돛배 모양 통제소. 뒤쪽 배수문."""
    o = np.array([-412.0, -266.0]); u = np.array([.951, -.309]); v = np.array([.309, .951]); yw = yaw_of(*u); X = lambda a, b: o + u * a + v * b; t = Mesh(); Hx, Hz = 118.0, 119.0; ch = [(-34, -5.5), (12, 40.5)]                                                                             # 섬(콘크리트) 네모에서 물 두 줄을 뺀 모양
    for z0, z1, c in ((-119, -34, "#a9b079"), (-5.5, 12, "#b8b5ab"), (40.5, 119, "#a9b079")): t.box((0, -6, (z0 + z1) / 2), (236, 6.9, z1 - z0), hx("#a9a59b"), top=hx("#c2beb4")); (t.box((0, .9, (z0 + z1) / 2), (196, .3, z1 - z0 - 22), hx("#8f9a5c")) if z1 - z0 > 40 else None)
    for z0, z1 in ch:
        t.quad(T3(-118, Y1 + .02, z0), T3(118, Y1 + .02, z0), T3(118, Y1 + .02, z1), T3(-118, Y1 + .02, z1), WATER_C)
        for a in (-96, 96): t.box((a, -5.5, (z0 + z1) / 2), (5.0, 7.2, z1 - z0), hx("#2f5f8a"), top=hx("#9aa3a8")); [t.box((a + s * 2.55, -5, (z0 + z1) / 2 + q), (.2, 6.4, .6), hx("#24486a")) for s in (-1, 1) for q in np.arange(-12, 13, 4)]; t.box((a, 1.7, (z0 + z1) / 2), (5.2, .15, z1 - z0), hx("#8b9296"))
    for a in (-100, 100):
        for b in (-62, 70): P0 = [T3(a - 9, 1.0, b - 9), T3(a + 9, 1.0, b - 9), T3(a + 9, 1.0, b + 9), T3(a - 9, 1.0, b + 9)]; t.box((a, .9, b), (19, 3.0, 19), hx("#d5d8d6")); tp = T3(a, 13.0, b); [t.tri(P0[i] + T3(0, 2.8, 0), P0[(i + 1) % 4] + T3(0, 2.8, 0), tp, hx("#cfd8dc") if i % 2 else hx("#b9c6cc")) for i in range(4)]
    t.box((8, .9, 3.2), (40, 4.6, 13), hx("#d8d3c6")); t.box((8, 2.2, 3.2), (40.2, 1.6, 13.2), hx("#3f6f93"))                                                                 # 통제소: 뱃전 위에 부푼 돛
    for k in range(9):
        y0, y1 = 5.5 + k * 3.7, 5.5 + (k + 1) * 3.7; f0, f1 = k / 9, (k + 1) / 9; w = lambda f: 8.5 * (1 - .55 * f ** 1.8); b = lambda f: 6.0 * math.sin(np.pi * (.15 + .8 * f)); q = [T3(4 - w(f0) + 2 * f0, y0, 3.2), T3(4 + b(f0) + 3, y0, 3.2), T3(4 + b(f1) + 3, y1, 3.2), T3(4 - w(f1) + 2 * f1, y1, 3.2)]
        for s, c in ((-5, "#4b86a8"), (5, "#5b97b8")): t.quad(*[a + T3(0, 0, s * (1 - .3 * f0)) for a in q], hx(c))
        t.quad(q[1] + T3(0, 0, -5 * (1 - .3 * f0)), q[1] + T3(0, 0, 5 * (1 - .3 * f0)), q[2] + T3(0, 0, 5 * (1 - .3 * f0)), q[2] + T3(0, 0, -5 * (1 - .3 * f0)), hx("#e2c98a") if k % 2 else hx("#d9bd78")); t.quad(q[0] + T3(0, 0, -5), q[0] + T3(0, 0, 5), q[3] + T3(0, 0, 5), q[3] + T3(0, 0, -5), hx("#eceae2")); t.box((4, y0 - .12, 3.2), (15 * (1 - .3 * f0), .3, 10.4 * (1 - .28 * f0)), hx("#eceae2"))
    t.cyl((2, 3.2), .3, .12, 38, 50, hx("#d8dbdc"), seg=8); t.box((2, 38.6, 3.2), (4, .4, 6), hx("#eceae2"))
    for b in (-36, -4, 14, 42):
        for a in np.arange(-90, 91, 22): t.cyl((a, b), .12, .08, .9, 9.0, DARK, seg=6); t.box((a, 9.0, b), (.8, .16, .4), hx("#fff2b0"))
    place(F, t, o[0], 0, o[1], yaw=yw)
    # 배수문(물 빼는 문): 파란 문틀 다섯 칸과 흰 다리, 끝의 하얀 집
    a, b = np.array([-552.0, -46.0]), np.array([-486.0, 18.0]); d = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); yq = yaw_of(*d); t = Mesh()
    for k in range(6): x = k * L / 5; t.box((x, -6, 0), (3.2, 8.2, 14), hx("#c9c5ba")); [t.box((x, 2.2, s * 4.0), (2.0, 11.0, 1.8), hx("#3f77ad")) for s in (-1, 1)]; t.box((x, 13.2, 0), (3.6, 2.4, 11.5), hx("#eceeed"), top=hx("#4a86c0"))
    for k in range(5): x = (k + .5) * L / 5; t.box((x, -3.6, 0), (L / 5 - 3.2, 5.4, .7), hx("#5b87a8")); t.box((x, 12.2, 0), (L / 5 - 2, 1.1, 5.0), hx("#d6dadb")); t.box((x, 2.0, 5.6), (L / 5, .5, 4.0), hx("#b8b5ab"))
    place(F, t, a[0], 0, a[1], yaw=yq); isl = Polygon([(-600, -30), (-584, -64), (-545, -84), (-498, -114), (-484, -121), (-540, -112), (-568, -66)]).buffer(14); fill(F, isl.difference(CANAL), .6, hx("#93a05e"), 24.0); c = list(isl.exterior.coords); [F.quad(T3(p[0], .6, p[1]), T3(q[0], .6, q[1]), T3(q[0], -5, q[1]), T3(p[0], -5, p[1]), hx("#9a968c")) for p, q in zip(c, c[1:])]
    F.cyl((-487, 36), 21, 20, -5, .3, hx("#a39f95"), seg=30, top=hx("#c2beb4")); t = Mesh(); t.box((0, 0, 0), (19, 8.0, 14), hx("#e6e4dc")); t.box((0, 8.0, 0), (20, .8, 15), hx("#2f7fc0")); [t.box((q, 2.0 + f * 3.2, 7.03), (2.4, 1.6, .06), hx("#3f6f93")) for q in (-7, -3.5, 0, 3.5, 7) for f in (0, 1)]; place(F, t, -489, .3, 35, yaw=.55)
    for i in range(46): a_ = rnd.u(-2.6, 1.0); r = rnd.u(6, 62) ; x, z = -545 + r * math.cos(2.45 + a_ * .42) * 1.0, 18 + r * math.sin(2.2 + a_ * .5); F.cyl((x, z), rnd.u(1.5, 5.5), .5, Y2 + .10, Y2 + .16, hx("#dfe8e8"), seg=9)                        # 물이 빠져나가며 이는 거품
lock()
# 둘레 창고·공장·컨테이너(상자), 청라 아파트
BLK = []; SHED = ["cfd3d2", "b9c2c4", "d8d2c2", "a9b4ba", "c4bfae", "5f9fcc", "dfe0da"]; g = np.random.default_rng(9)
def blk(x, z, w, d, h, ty, c, yaw): BLK.append([round(float(x), 1), round(float(z), 1), round(float(w), 1), round(float(d), 1), round(float(h), 1), ty, int(g.integers(1, 98)), c, yaw])
for x, z, w, d, c in ((112, -46, 30, 70, "dfe0da"), (146, -57, 30, 70, "dfe0da"), (180, -68, 30, 70, "d8d2c2"), (128, 24, 62, 34, "5f9fcc"), (196, 2, 62, 40, "5f9fcc"), (150, 78, 60, 34, "cfd3d2"), (226, 54, 70, 40, "a9b4ba"), (170, 128, 70, 38, "c4bfae"), (260, 104, 80, 44, "dfe0da")): blk(x, z, w, d, 11, 5, c, 17)
quay_free = unary_union([CANAL.buffer(26), LAND, hw.buffer(40)])
for i in range(-20, 46):
    for j in range(-26, 30):
        x, z = 300 + i * 92 * .956 + j * 70 * .292, -60 - i * 92 * .292 + j * 70 * .956; q = Point(x, z)
        if (NLAND.contains(q) or SLAND.contains(q)) and quay_free.distance(q) > 34 and x < 2300 and abs(z) < 1700 and g.random() < .62: blk(x, z, g.uniform(48, 76), g.uniform(26, 46), g.uniform(8, 15), 5, SHED[int(g.integers(0, 7))], 17)
for i in range(6):
    for j in range(3): (blk(-1180 + i * 88, -410 - j * 34, 73.2, 12.5, 2.6 * int(g.integers(1, 5)), 6, "ffffff", 0) if g.random() < .85 else None)
for x0, z0 in ((900, 1250), (1300, 1500), (700, 1650), (1150, 1950), (1600, 1850)):
    for k in range(7): blk(x0 + g.uniform(-160, 160), z0 + g.uniform(-160, 160), g.uniform(34, 52), 14, g.uniform(70, 105), 0, ["e9e4d8", "dfe1e0", "e6ddcc", "f0eee8"][k % 4], float(g.integers(-30, 30)))
print("far", len(F.i) // 3, "blocks", len(BLK))

# ── 나무·풀·갈대·꽃 ──────────────────────────────────────────────────────────
TREES = []
def tree(x, z, h, k, m=W, y=None): tree_mark(m, x, (GY(x, z) if y is None else y) - .1, z, h, k); TREES.append((x, z))
for k in range(7, len(AN) - 1, 4):                                                                                                                                        # 찻길 북쪽 가로수
    d = AN[k + 1] - AN[k - 1]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); p = AN[k] - n * 7.4
    if min(np.linalg.norm(p - c) for c in CROSS) > 5 and np.linalg.norm(p - np.array([-289, 117.5])) > 17: tree(p[0], p[1], 5.6 + (k % 3) * .5, ["cherry", "zelkova", "cherry"][k % 3], y=YP); W.box((p[0], YP, p[1]), (1.5, .06, 1.5), hx("#7a6a52"), yaw=yaw_of(*d))
for x, z in ((-222, 101), (-229, 108), (-236, 116), (-214, 93), (-243, 128), (-126, 99), (-119, 104)): W.box((x, YP, z), (2.4, .46, 2.4), GRAN2, yaw=.75, top=hx("#66803f")); tree(x, z, 5.0, "cherry", y=YP + .46); [bush_mark(W, x + a, YP + .40, z + b, .42, "shrub") for a, b in ((.6, .6), (-.6, .5), (.5, -.6), (-.6, -.6))]
for x, z in ((-100, 12), (-94, 4), (-88, 18), (-82, 8), (-104, 2), (-76, 22), (-70, 6), (-64, -6), (-4, -34), (8, -38), (22, -44), (-18, -30), (34, -50), (-50, -12)): tree(x, z, 6.2, "plane" if x > -60 else "zelkova", y=YP); W.cyl((x, z), 1.0, 1.0, YP, YP + .05, hx("#7a6a52"), seg=12)
for x in np.arange(-66, -28, 4.2): tree(x, 47.6 - (x + 66) * .33, 4.8, "oldpine" if int(x) % 2 else "zelkova", y=YP)                                                    # 통합운영센터 앞 줄나무
for x, z, r in [(-262, 60, 0), (-246, 76, 0), (-214, 58, 0), (-230, 80, 0), (-258, 101, 0), (-272, 80, 0), (-222, 54, 0)]: tree(x, z, 5.4, rnd.pick(["cherry", "maple", "zelkova"]), y=YP + .04)
def scatter(poly, n, fn, gap=0.0):
    x0, z0, x1, z1 = poly.bounds; got = []; shapely.prepare(poly)
    for _ in range(n * 60):
        if len(got) >= n: break
        x, z = rnd.u(x0, x1), rnd.u(z0, z1)
        if poly.contains(Point(x, z)) and all((x - a) ** 2 + (z - b) ** 2 > gap * gap for a, b in got): got.append((x, z)); fn(x, z)
gw = Polygon([(-392, 118), (-352, 88), (-341, 74), (-328, 78), (-338, 126), (-362, 96)]).buffer(0); WD = Polygon([(-470, 12), (-411, 33), (-383, 64), (-352, 92), (-346, 116), (-366, 92), (-420, 44)]).buffer(0)
scatter(WD.difference(ROADS.buffer(4)), 40, lambda x, z: tree(x, z, rnd.u(5, 8), rnd.pick(["zelkova", "oldpine", "plane", "zelkova"]), F, .1), 3.6); scatter(COPSE.difference(ROADS.buffer(2.5)), 26, lambda x, z: tree(x, z, rnd.u(5.5, 8), rnd.pick(["zelkova", "oldpine", "plane", "cherry"])), 3.4); scatter(COPSE.difference(ROADS.buffer(2)), 30, lambda x, z: bush_mark(W, x, YP - .05, z, rnd.u(.6, 1.1), rnd.pick(["shrub", "azalea", "grass"])), 1.4); scatter(gw.difference(ROADS.buffer(3)), 16, lambda x, z: tree(x, z, rnd.u(5, 7.5), rnd.pick(["zelkova", "oldpine", "cherry"])), 3.6)
# 노을종 남쪽 숲(하늘 사진의 짙은 나무 무리)
GV = Polygon([(-240, 201), (-216, 200), (-210, 214), (-204, 232), (-196, 256), (-206, 262), (-232, 222), (-246, 208)]); scatter(GV, 26, lambda x, z: tree(x, z, rnd.u(5, 7.5), rnd.pick(["zelkova", "oldpine", "plane"])), 3.2)
GG = CORE.intersection(grn).difference(unary_union([ribbon_poly(PATH, 3.4)])); scatter(GG, 1500, lambda x, z: tuft(W, x, GY(x, z) - .02, z, rnd, rnd.pick([hx("#8aa552"), hx("#77953f"), hx("#a3a052")]), h=rnd.u(.16, .3), n=3)); scatter(GG, 150, lambda x, z: wildflower(W, x, GY(x, z), z, rnd, rnd.pick([hx("#f0d25a"), hx("#f4f1f6"), hx("#d98ab0")]), 2)); scatter(GG.difference(prom.buffer(2)), 90, lambda x, z: bush_mark(W, x, GY(x, z) - .05, z, rnd.u(.5, 1.0), rnd.pick(["shrub", "grass", "shrub"])))
for i, x in enumerate(np.arange(-372, -226, 3.4)):                                                                                                                 # 울타리 안쪽 꽃덤불(해당화처럼 분홍·흰빛)
    q, d, n = road_at(x); k = int(np.linalg.norm(SW - (q + n * 31), axis=1).argmin()); t_ = SW[min(k + 1, len(SW) - 1)] - SW[max(k - 1, 0)]; t_ /= np.linalg.norm(t_); N_ = np.array([t_[1], -t_[0]]); p = SW[k] + N_ * (1.7 + .5 * (i % 3))
    if i % 4 != 3 and np.linalg.norm(p - (road_at(-313)[0] + road_at(-313)[2] * 28.2)) > 5: bushx(W, p[0], .05, p[1], .55 + .12 * (i % 3), "azalea" if i % 2 else "shrub", .8, ["#e86aa0", "#f6e9f0", "#e2568f"][i % 3] if i % 2 else 0)
scatter(lawns, 420, lambda x, z: tuft(W, x, YP + .03, z, rnd, rnd.pick([hx("#8aa552"), hx("#77953f")]), h=.14, n=3))
# 갈대밭: 연못 남쪽·서쪽 물가(사진에서 은빛으로 보이던 곳)
RB1 = POND.intersection(unary_union([Polygon([(-215, 196), (-196, 200), (-180, 208), (-160, 212), (-140, 214), (-126, 219), (-100, 214), (-96, 240), (-215, 240)]), Polygon([(-122, 150), (-96, 150), (-96, 200), (-103, 196), (-110, 176), (-114, 160)])])).difference(ribbon_poly([tuple(BA - bdir * 3), tuple(BE)], 5.5)).difference(Point(*RD).buffer(10))
BANK_R = POND.buffer(5.5).difference(POND).difference(unary_union([terrace.buffer(1), deck_poly.buffer(2), g_pave, ribbon_poly([tuple(BA - bdir * 10), tuple(BE)], 5.0)]))
def plume(m, x, z, n, y, h, m_col):
    """억새·갈대 포기: 휜 가는 잎과 한쪽으로 처진 은빛 이삭."""
    for _ in range(n):
        a = rnd.u(0, 6.283); r = rnd.u(0, .45); b = np.array([x + math.cos(a) * r, z + math.sin(a) * r]); hh = h * rnd.u(.72, 1.15); l = np.array([math.cos(a), math.sin(a)]) * rnd.u(.05, .28); q = np.array([-math.sin(a), math.cos(a)]); g = mix(hx("#8f9355"), hx("#b3a868"), rnd.u(0, 1)); T = b + l
        m.tri(T3(b[0] - q[0] * .022, y, b[1] - q[1] * .022), T3(b[0] + q[0] * .022, y, b[1] + q[1] * .022), T3(T[0], y + hh, T[1]), g); d = l / max(1e-6, np.linalg.norm(l)); E1_ = T + d * .13; E2_ = T + d * .30
        for w, c in ((q, m_col), (d * .4 + q * .3, tint(m_col, .15))): m.quad(T3(T[0], y + hh - .02, T[1]), T3(E1_[0] + w[0] * .05, y + hh + .20, E1_[1] + w[1] * .05), T3(E2_[0], y + hh + .36, E2_[1]), T3(E1_[0] - w[0] * .05, y + hh + .15, E1_[1] - w[1] * .05), c)
    for _ in range(3): a = rnd.u(0, 6.283); q = np.array([-math.sin(a), math.cos(a)]) * .03; e = np.array([x + math.cos(a) * .55, z + math.sin(a) * .55]); m.tri(T3(x - q[0], y, z - q[1]), T3(x + q[0], y, z + q[1]), T3(e[0], y + h * rnd.u(.45, .7), e[1]), hx("#7f9148"))
RC2 = [hx("#e6dcc6"), hx("#d8cbb3"), hx("#efe8d8")]                                                  # (등불 빛깔과 겹치지 않게: 밤에 이삭이 전등처럼 빛나지 않아요)
scatter(RB1, 420, lambda x, z: plume(W, x, z, 7, Y1 - .1, 1.75, RC2[rnd.i(3)]), .75); scatter(BANK_R, 330, lambda x, z: plume(W, x, z, 6, GY(x, z) - .1, 1.45, RC2[rnd.i(3)]), .8); scatter(BANK_R, 90, lambda x, z: bush_mark(W, x, GY(x, z) - .1, z, rnd.u(.9, 1.5), "grass"), 1.5); scatter(RB1, 150, lambda x, z: bush_mark(W, x, Y1 - .15, z, rnd.u(.9, 1.6), "grass"), 1.5)
scatter(POND2.difference(POND2.buffer(-9)), 420, lambda x, z: plume(F, x, z, 6, Y1 - .1, 1.9, RC2[rnd.i(3)]), 1.6); scatter(POND2.buffer(6).difference(POND2), 120, lambda x, z: bush_mark(F, x, GY(x, z) - .1, z, rnd.u(.9, 1.6), "grass"), 2.4)
isl = Point(*MOUND).buffer(1); scatter(Polygon([(MOUND[0] + 40 * math.cos(a), MOUND[1] + 30 * math.sin(a)) for a in np.linspace(0, 6.28, 24)]), 16, lambda x, z: tree(x, z, rnd.u(4, 6), rnd.pick(["cherry", "zelkova", "maple"]), F), 7)
TR = smooth_path([(-34, 238), (-16, 226), (14, 228), (34, 244), (30, 266), (4, 276), (-24, 268), (-34, 250), (-34, 238)], 60)
for a, b in zip(TR, TR[1:]): a, b = np.array(a), np.array(b); d = (b - a) / max(1e-6, np.linalg.norm(b - a)); n = np.array([-d[1], d[0]]) * 1.3; F.quad(*[T3(q[0], GY(*q) + .12, q[1]) for q in (a - n, b - n, b + n, a + n)], hx("#c5ad80"))
for x, z in ((-300, 430), (-340, 460)): pass
E_ = Polygon([(-60, 176), (60, 135), (120, 118), (190, 330), (60, 420), (-60, 400), (-110, 300), (-60, 330), (20, 335), (75, 290), (82, 235), (40, 205), (-40, 215)]); scatter(E_, 60, lambda x, z: tree(x, z, rnd.u(5, 8), rnd.pick(["zelkova", "plane", "oldpine", "cherry"]), F), 7)

# ── 안내판, 걸상, 망원경 ──────────────────────────────────────────────────────
SP = {}
def scope(x, z, y, yaw, m=W):
    """망원경(보는 쪽 = yaw 의 +x)."""
    d = np.array([math.cos(yaw), -math.sin(yaw)]); m.cyl((x, z), .24, .11, y, y + 1.0, hx("#5f6a72"), seg=12); m.cyl((x, z), .05, .05, y + 1.0, y + 1.22, hx("#5f6a72"), seg=8); m.beam(T3(x - d[0] * .34, y + 1.28, z - d[1] * .34), T3(x + d[0] * .36, y + 1.36, z + d[1] * .36), .22, .22, hx("#56636b")); m.beam(T3(x - d[0] * .46, y + 1.26, z - d[1] * .46), T3(x - d[0] * .32, y + 1.28, z - d[1] * .32), .27, .14, hx("#2a2f33"))
def view_board(x, z, y, yaw, t1, s1, w=2.3):
    """비스듬히 누운 풍경 안내판: yaw 쪽을 보고 읽어요."""
    c, s = math.cos(yaw), math.sin(yaw); [W.box((x + q * w * .36 * c, y, z - q * w * .36 * s), (.10, .8, .10), hx("#4a4f52"), yaw=yaw) for q in (-1, 1)]; W.box((x, y + .78, z), (w, .60, .10), hx("#4a5358"), yaw=yaw); sign(t1, x, y + 1.08, z, yaw, round(w - .1, 2), .52, s=s1, off=.07)
LV = quay_pt(-132, 3.2); lk = np.array([-412.0, -266.0]) - LV; lk /= np.linalg.norm(lk); scope(LV[0], LV[1], YP, yaw_of(*lk)); c = quay_pt(-125, 2.6); view_board(c[0], c[1], YP, QY, "물길 건너 풍경", "아라서해갑문 · 갑문 통제소 · 배수문")
c = quay_pt(-139, 5.4); board(c[0], c[1], QY + .3, "아라서해갑문", "바다와 뱃길의 물높이를 맞추는 문", 2.2, 1.2, bg="#e6f1f6", fg="#27506b", edge="#3f7eb2")
q, d, n = road_at(-313); BV = q + n * 28.2; lk = np.array([-2295.0, 1565.0]) - BV; lk /= np.linalg.norm(lk); scope(BV[0], BV[1], .12, yaw_of(*lk)); p = q + n * 28.4 + d * 4.2; view_board(p[0], p[1], .12, math.atan2(-n[0], -n[1]), "서쪽 바다 풍경", "영종대교 · 영종도 · 서해 갯벌")
c = terr_pt(47, .90); board(c[0], c[1], math.atan2(dTI[47][0] - c[0], dTI[47][1] - c[1]) + np.pi, "800년 뱃길의 꿈", "고려와 조선 사람들이 바랐던 물길", 2.4, 1.25, y=terr_y(.90)); DR = c
c = RD + 6.6 * np.array([math.cos(ga + np.pi * .72), math.sin(ga + np.pi * .72)]); board(c[0], c[1], math.atan2(RD[0] - c[0], RD[1] - c[1]), "아라빛섬", "갈대와 물새가 사는 연못", 1.7, .9, y=-1.75)
c = quay_pt(4, 9.5); board(c[0], c[1], QY, "2012년, 뱃길이 열렸어요", "한강과 서해를 잇는 약 18km", 2.6, 1.3, bg="#e6f1f6", fg="#27506b", edge="#3f7eb2"); OP = c
c = DO + np.array([7.4, 6.2]); board(c[0], c[1], -.1, "아라타워", "전망대 23층 · 누구나 무료", 1.9, 1.1, bg="#e6f1f6", fg="#27506b", edge="#3f7eb2", post=DARK, back=GRAY)
for s in (24, 34, 54, 78):
    c = terr_pt(s, .93); a = dTI[min(s, NS - 1)] - c; bench2(c[0], c[1], math.atan2(a[0], a[1]), y=terr_y(.93))
for t_ in (-110, -70, -46, 40, 60, 84, 110, 136): c = quay_pt(t_, 5.0); bench2(c[0], c[1], QY + np.pi)
for x, z in ((-205, 62), (-176, 60), (-270, 74), (-78, 58), (-58, -4)): W.cyl((x, z), .28, .30, YP, YP + .85, hx("#5a6167"), seg=12, top=hx("#33373b"))                       # 쓰레기통
p = BC + 21.0 * np.array([math.cos(math.radians(186)), math.sin(math.radians(186))])

# ── 사람들 ────────────────────────────────────────────────────────────────
_RL = LineString([tuple(q) for q in ROAD_S])
def person(x, z, a, y, **k):
    if y == YP and _RL.distance(Point(x, z)) < 6.3: q_ = _RL.interpolate(_RL.project(Point(x, z))); v_ = np.array([x - q_.x, z - q_.y]); v_ /= max(1e-6, np.linalg.norm(v_)); print("moved off road", x, z); x, z = float(q_.x + v_[0] * 6.4), float(q_.y + v_[1] * 6.4)   # 찻길 위에는 서지 않아요
    crowd_person(W, x, z, a, rnd, y=y, **k)
for x, z, a in ((BELL[0] + 7.5, BELL[1] + 1.2, np.pi), (BELL[0] + 9, BELL[1] - 1.4, np.pi), (BELL[0] - 1.5, BELL[1] + 2.6, np.pi - .3), (-276.8, 166.6, 2.2), (-275.2, 168.6, 2.6), (-246, 183.6, .2), (-247.8, 162.0, -.2), (-277.6, 185.4, -1.2), (-270, 191.6, -1.6)): person(x, z, a, YB)
for t in ((-322.0, 176.6, -2.6), (-315.0, 168.4, .4), (-300.6, 176.0, -.8), (-303.0, 186.0, -2.4), (-331.0, 163.0, 2.8)): person(*t, YP)
for s, r, a in ((30, .52, -1.2), (32, .52, -1.0), (50, .7, -1.6), (69, .34, -1.7), (72, .34, -1.6), (78, .55, -1.9), (41, .06, -1.4), (62, .04, -1.6)): c = terr_pt(s, r); person(c[0], c[1], a, terr_y(r) if r > .05 else YD)
for t_, o, a in ((20, 5.5, 1.3), (21.6, 5.9, 1.5), (26, 6.4, 1.9), (-6, 7, .4), (-84, 4, 1.2), (-128, 4.6, 1.9), (62, 6, 1.4), (100, 4.5, 1.0), (33, 8.6, 1.9), (35, 8.8, 1.7)): c = quay_pt(t_, o); person(c[0], c[1], QY + a, YP)
for x, z, a in ((-27, 40.5, 1.0), (-13, 42.5, 2.0), (-62, 55, .4), (-88, 73.6, -1.3), (-85.6, 73.0, -1.6), (-140, 73, -1.2), (-118, 80, -1.4), (RD[0] - 5.4, RD[1] + 2.2, 3.0), (RD[0] - 4.8, RD[1] - 3.2, 2.6)): person(x, z, a, YP if z < 150 else -1.75)
RID = [("#e2473a", "#2f3b4c"), ("#3f8fd0", "#2f3b4c"), ("#f3c23a", "#2b2f33")]
def cyclist(t, shirt, pants, col):
    """자전거 타는 사람: 안장에 앉아 손잡이를 잡고 발판을 밟아요."""
    bicycle(t, 0, 0, 0, col=hx(col)); sh, pa, sk = hx(shirt), hx(pants), SKIN[0]; y = .95; torso(t, -.17, 0, y, 1.0, sh, pa); t.cyl((-.16, 0), .055, .055, y + .56, y + .66, sk, seg=8, cap=False); head(t, -.12, y + .77, 0, 0.0, sk, HAIR[0], r=.12, cap=hx("#f4f1e6"), style="short")
    for v, kn, ft in ((.10, (.20, .82), (.10, .44)), (-.10, (.12, .62), (-.02, .17))):
        limb(t, T3(-.15, y + .06, v), T3(kn[0], kn[1], v * 1.1), .13, pa, joint=pa); limb(t, T3(kn[0], kn[1], v * 1.1), T3(ft[0], ft[1], v * 1.1), .11, pa); shoe(t, ft[0] + .05, ft[1] - .08, v * 1.1, 0.0, 1.0, SHOE)
    for v in (-1, 1): arm(t, T3(-.13, y + .50, .21 * v), T3(.09, y + .28, .25 * v), T3(.32, 1.06, .24 * v), 1.0, sh, sk, "short")
try: CYC = [build(cyclist, a, b, c) for (a, b), c in zip(RID, ("#d9dcde", "#c8432f", "#2f6db5"))]
except Exception as e: print("cyclist", e); CYC = [build(lambda t: bicycle(t, 0, 0, 0))] * 3
q, d, n = road_at(-265); c = q + n * 7.6 - d * 3.2; place(W, CYC[0], c[0], YP, c[1], yaw=yaw_of(*d)); c = q + n * 10.6 - d * 6.0; place(W, CYC[1], c[0], YP, c[1], yaw=yaw_of(*d) - .1)

# ── 움직이는 것 ─────────────────────────────────────────────────────────────
def lane(P, off, y, rev=False): P = along(off_line(P, off), 5.0); P = P[::-1] if rev else P; return [[round(float(a), 2), y, round(float(b), 2)] for a, b in P]
RSX = cut(ROAD_S, -465, 30)
for i, (kd, c, off, rev, sp, ph) in enumerate((("sedan", "#d9dcde", 2.2, False, 9, .1), ("suv", "#3d5a78", -2.2, True, 9.5, .55), ("sedan", "#b5342c", 2.2, False, 9, .6), ("suv", "#f0efe9", -2.2, True, 9.5, .05))): PARTS.append((f"car{i}", f"car{i}", build(car, kd, hx(c)), (-300, .02, 160), 0.0, {"kind": "drive", "path": lane(RSX, off, .02, rev), "speed": sp, "phase": ph, "lane": int(rev), "half": 2.4}))
PARTS.append(("bus0", "bus0", build(car, "bus", hx("#3f8fc8")), (-150, .02, 80), 0.0, {"kind": "drive", "path": lane(cut(ROAD_S, -465, -309) + [tuple(q) for q in ROAD_N[2:]], 2.0, .02, False), "speed": 6.0, "phase": .3, "lane": 5, "half": 5.6}))
for i, (off, rev, ph) in enumerate(((7.0, False, .15), (8.3, True, .55), (7.1, False, .7))): PARTS.append((f"cyc{i}", f"cyc{i}", CYC[i], (-260, YP, 210), 0.0, {"kind": "drive", "path": lane(cut(ROAD_S, -352, 30), off, YP + .02, rev), "speed": 4.6 + .4 * i, "phase": ph, "lane": 10 + i, "half": 1.0}))
c = np.array([210.0, -238.0]); PARTS.append(("ferry-run", "ferry", FER, (c[0], Y1, c[1]), yaw_of(-.951, .309), {"kind": "cruise", "len": 430, "speed": 3.2, "phase": .35}))
c = quay_pt(-60, -58); PARTS.append(("yacht-run", "yachtm", YM, (c[0], Y1, c[1]), QY, {"kind": "cruise", "len": 170, "speed": 1.8, "phase": 1.2}))
GB = scaled(build(gull_body), 1.25); GW = {s: scaled(build(gull_wing, s), 1.25) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(-345, 215, 24, 13), (-300, 250, 34, 20), (-200, -10, 26, 15), (-90, -50, 30, 18), (-160, 190, 20, 11)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, 0, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": .22 + .03 * k, "phase": k * .5})); [PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, 0, z), 0.0, {"kind": "flap", "boat": f"gull{k}", "pivot": [.03, .06, .1 * s], "phase": k + (np.pi if s < 0 else 0)})) for s in (-1, 1)]
q, d, n = road_at(-333); w0 = q + n * 13.6; add_walkers(PARTS, [(w0[0], w0[1], yaw_of(*d), 46), (*quay_pt(-110, 7.5), QY, 60), (*quay_pt(40, 10.6), QY, 60), (*quay_pt(-30, 13), QY, 40)], rnd, y=YP + .02); add_walkers(PARTS, [(-240, 170.5, np.pi, 3.0)], rnd, y=YB + .02, prefix="wb") if False else None
# 밤 불빛: 아라타워 전망층과 푸른 모서리, 돛 지붕을 비추는 등, 갑문 통제소, 영종대교 주탑의 붉은 등
def glow(c, k): return [v * k for v in hx(c)]
def tower_glow(m):
    w = Mesh()
    for y0, y1, x0, x1, z0, z1, c in ((63.7, 67.0, -16.3, 12.3, -7.9, 8.7, glow("#ffd9a0", .50)), (68.0, 71.3, -17.5, 14.7, -8.7, 9.9, glow("#ffe2b4", .55))):
        for a, b in (((x0, z1), (x1, z1)), ((x1, z1), (x1, z0)), ((x1, z0), (x0, z0)), ((x0, z0), (x0, z1))):
            a, b = np.array(a, float), np.array(b, float); n = int(round(np.linalg.norm(b - a) / 1.7))
            for i in range(n): p, q = a + (b - a) * (i + .06) / n, a + (b - a) * (i + .94) / n; w.quad(T3(p[0], y0, p[1]), T3(q[0], y0, q[1]), T3(q[0], y1, q[1]), T3(p[0], y1, p[1]), [v * (.75 + .25 * ((i * 7) % 5) / 4) for v in c])
    for h in np.arange(20, 56.5, 1.72): w.quad(T3(-6.86, h + .1, 5.62), T3(-2.7, h + .1, 5.62), T3(-2.7, h + 1.6, 5.62), T3(-6.86, h + 1.6, 5.62), glow("#4f9ff0", .42)); w.quad(T3(-6.98, h + .1, 2.4), T3(-6.98, h + .1, 5.4), T3(-6.98, h + 1.6, 5.4), T3(-6.98, h + 1.6, 2.4), glow("#4f9ff0", .42))
    place(m, w, TW[0], 0, TW[1], yaw=TY)
tower_glow(NIGHT)
for i in range(88):                                                                                                                                       # 여객터미널 위 띠를 따라 도는 불빛
    a, b = 2 * np.pi * i / 88, 2 * np.pi * (i + 1) / 88; p, q = rp(a, .45), rp(b, .45); NIGHT.quad(T3(p[0], YP + rh(a) - 2.75, p[1]), T3(q[0], YP + rh(b) - 2.75, q[1]), T3(q[0], YP + rh(b) - 2.55, q[1]), T3(p[0], YP + rh(a) - 2.55, p[1]), glow("#9fd0ff", .9))
for k in range(9):
    o_ = np.array([-412.0, -266.0]); u_, v_ = np.array([.951, -.309]), np.array([.309, .951]); y = 5.8 + k * 3.7
    for s in (-1, 1): a, b = o_ + u_ * -3 + v_ * (3.2 + s * 5.4 * (1 - .3 * k / 9)), o_ + u_ * 9 + v_ * (3.2 + s * 5.4 * (1 - .3 * k / 9)); NIGHT.quad(T3(a[0], y, a[1]), T3(b[0], y, b[1]), T3(b[0], y + 2.6, b[1]), T3(a[0], y + 2.6, a[1]), glow("#8fe0c0" if k % 2 else "#ffe2a0", .38))
PARTS.append(("bell-nightlit", "bellNight", NIGHT, (0., 0., 0.), 0., {}))

# ── 자리·저장 ────────────────────────────────────────────────────────────────
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
st = terr_pt(16, .40); c1 = terr_pt(44, .86); nf = np.array([math.sin(math.radians(-62)), math.cos(math.radians(-62))]); ns = NS_ + nf * 1.9 + np.array([nf[1], -nf[0]]) * 2.1; dk = TO_(-15.9, .6)
SPOTS = {"start": sp(st[0], terr_y(.40) + .05, st[1]), "f-tower": sp(DO[0] + 1.5, YP + .05, DO[1] + 7.6), "f-open": sp(*(lambda q: (q[0], YP + .05, q[1]))(quay_pt(6, 5.6))), "f-lock": sp(*(lambda q: (q[0], YP + .05, q[1]))(quay_pt(-131, 6.0))), "f-dream": sp(c1[0], terr_y(.86) + .05, c1[1]), "f-gulpo": sp(RD[0], -1.70, RD[1]),
         "f-bell": sp(BELL[0] + 8.6, YB + .05, BELL[1] + .4), "f-name": sp(ns[0], YB + .05, ns[1]), "f-bike": sp(*(lambda q: (q[0], YP + .10, q[1]))(road_at(-303)[0] + road_at(-303)[2] * 14.6)), "f-bridge": sp(*(lambda q: (q[0], .15, q[1]))(road_at(-309)[0] + road_at(-309)[2] * 27.0)),
         "tower-door": sp(DO[0] - 2.2, YP + .05, DO[1] + 6.4), "tower-deck": sp(dk[0], 67.95, dk[1]), "scope-lock": sp(*(lambda q: (q[0], YP + .05, q[1]))(LV + (LV - np.array([-412., -266.])) / np.linalg.norm(LV - np.array([-412., -266.])) * .9)), "scope-bridge": sp(*(lambda q: (q[0], .15, q[1]))(BV - lk * .9))}
lkw = np.array([-412.0, -266.0]) - LV; lkw /= np.linalg.norm(lkw)
SEATS = [{"id": "tower", "label": "🔭 아라타워 전망대 오르기", "board": "tower-door", "at": "tower-deck", "near": 11, "look": [-.835, 0.0, .55], "zoom": 1.0, "dur": 75, "tilt": -.13, "go": "아라타워 승강기를 타러 가자!",
          "hint": "아라타워 전망대에 올라왔어! 노을종, 영종대교, 서해갑문이 보여. 화면을 끌면 둘러볼 수 있어.", "leave": "🛗 승강기로 내려오기", "done": "전망대 구경 끝! 승강기를 타고 내려왔어."},
         {"id": "scope-lock", "label": "🔭 망원경으로 갑문 보기", "board": "scope-lock", "at": "scope-lock", "near": 2.8, "look": [round(float(lkw[0]), 3), 0.0, round(float(lkw[1]), 3)], "zoom": 3.0, "dur": 22, "tilt": -.02, "hint": "망원경으로 아라서해갑문을 봐! 돛처럼 생긴 건물이 갑문 통제소야.", "done": "망원경 시간이 다 됐어! 다른 곳도 보러 가자."},
         {"id": "scope-bridge", "label": "🔭 망원경으로 영종대교 보기", "board": "scope-bridge", "at": "scope-bridge", "near": 2.8, "look": [round(float(lk[0]), 3), 0.0, round(float(lk[1]), 3)], "zoom": 3.4, "dur": 22, "tilt": -.012, "hint": "망원경으로 영종대교를 봐! 주탑 두 개가 굵은 줄로 다리를 매달고 있어.", "done": "망원경 시간이 다 됐어! 다른 곳도 보러 가자."}]
sw = [tuple(p) for p in SW]; f = lambda *P: [[round(float(a[0]), 1), round(float(a[1]), 1), round(float(b[0]), 1), round(float(b[1]), 1), -6.0, 9.0] for a, b in zip(P, P[1:])]
FENCES += f((-379, 141), (-350, 90), (-342, 74), (-322, 64), (-303.5, 53)) + f(*[tuple(np.array(p) - qn * .7) for p in QUAY]) + f((51, -63), (62, -40), (72, 22), (72, 30), (30, 44), (-20, 62), (-71, 80.5), (-108, 97), (-98, 118), (-82, 134), (-62, 141), (-64, 158), (-76, 166), tuple(BA + bdir * 1.2 - bn * 1.66)) + f(tuple(BA + bdir * 1.2 + bn * 1.66), (-94, 160.2), (-100, 157), (-112, 157), (-121, 153.5), tuple(TD[-2])) + f(tuple(TD[2]), tuple(TD[0]), (-214, 199), (-238, 199), (-246, 204), (-262, 207), (-278, 203), (-262, 222), (-250, 232), (-262, 250), (-232, 285), (-226, 288)) + f(*[p for p in sw if -385 < p[0] < -222])
extras = {"spots": SPOTS, "seats": SEATS, "signs": SIGNS, "fences": FENCES, "water": Y1, "water2": Y2, "sea": {"rect": [-7000.0, -7000.0, 7000.0, 7000.0], "y": Y2, "color": "#6d8b92"}, "ground": False, "backdrop": [], "blocks": BLK, "cars": CARS, "minWalkY": -2.45, "cell": .5, "fogAt": [360, 3200], "viewFar": 1.9, "camFar": 9000,
          "groves": [[-250, 500, 40, 5, 26], [180, 420, 60, 9, 40], [320, 330, 70, 10, 46], [90, 480, 50, 8, 36], [700, 700, 120, 14, 80], [1100, 300, 140, 16, 90]],
          # 먼 풍경(방향은 실제, 먼 산은 보이게 당겨 놓은 어림): 서남서 영종도와 백운산, 북서 세어도, 서북서 강화도, 동쪽 계양산, 남쪽 청라하늘대교
          "farView": {"from": [-150, 100], "seaY": Y2, "mist": .22, "far": True, "sea": [],
                      "islands": [{"x": -1780, "z": 930, "rx": 165, "rz": 95, "h": 38, "yaw": .3, "color": "#5b7a4e"}, {"x": -1950, "z": 1010, "rx": 90, "rz": 70, "h": 22, "yaw": .1, "color": "#5b7a4e"},
                                  {"x": -5100, "z": 3000, "rx": 1500, "rz": 520, "h": 95, "yaw": -.5}, {"x": -5000, "z": 4700, "rx": 900, "rz": 620, "h": 235, "yaw": -.4}, {"x": -6100, "z": 1900, "rx": 900, "rz": 420, "h": 120, "yaw": -.2}, {"x": -4200, "z": 4300, "rx": 1100, "rz": 500, "h": 80, "yaw": -.7},
                                  {"x": -3080, "z": -2070, "rx": 430, "rz": 180, "h": 42, "yaw": .3, "color": "#5b7a4e"}, {"x": -6900, "z": 700, "rx": 900, "rz": 300, "h": 120, "yaw": .1}, {"x": -6300, "z": -2400, "rx": 700, "rz": 480, "h": 230, "yaw": .2}, {"x": -5600, "z": -3300, "rx": 1300, "rz": 420, "h": 130, "yaw": .5}, {"x": -3500, "z": -4900, "rx": 1700, "rz": 420, "h": 90, "yaw": .3},
                                  {"x": 6100, "z": 280, "rx": 900, "rz": 620, "h": 262, "yaw": .2}, {"x": 5300, "z": 900, "rx": 700, "rz": 380, "h": 120, "yaw": -.3}, {"x": 6000, "z": -1300, "rx": 900, "rz": 420, "h": 95, "yaw": .2}, {"x": 5200, "z": 2600, "rx": 1000, "rz": 520, "h": 150, "yaw": -.5}, {"x": 2600, "z": -4400, "rx": 1800, "rz": 500, "h": 110, "yaw": .1}],
                      "towers": [[round(1300 + 1500 * float(g.random())), round(2300 + 1500 * float(g.random())), 34, 26, round(70 + 90 * float(g.random()))] for _ in range(34)],
                      "bridge": {"line": [[1500, 3300], [-300, 4050], [-1500, 4550], [-3300, 5250]], "y": 42, "pylons": [[-120, 3975, 184, .39], [-900, 4300, 184, .39]]},
                      "cranes": [[-830, -352, 0], [-1010, -352, 0]]}}
print("tris: walk", len(W.i) // 3, "view", len(V.i) // 3, "far", len(F.i) // 3, "land", len(L_.i) // 3, "pane", len(P_.i) // 3, "night", len(NIGHT.i) // 3, "signs", len(SIGNS))

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "walk", "ara.glb"); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    BK = {"ara": ("1", "420000"), "ara-nowalk-view": ("1", "420000"), "ara-nowalk-far": ("0", None), "ara-nowalk-land": ("0", None), "ara-nowalk-pane": ("0", None)}; pack0 = glbkit._pack
    def pack(mesh, name):
        b, pts = BK.get(name.rsplit(" ", 1)[0], ("1", "300000")); os.environ["GLB_BAKE"] = b; (os.environ.__setitem__("GLB_AO_POINTS", pts) if pts else os.environ.pop("GLB_AO_POINTS", None)); return pack0(mesh, name)
    glbkit._pack = pack
    try: save_tile_groups([(W, "ara", 80.0), (V, "ara-nowalk-view", 120.0), (F, "ara-nowalk-far", 300.0), (L_, "ara-nowalk-land", 2600.0), (P_, "ara-nowalk-pane", 200.0)], out, "ara-walk")
    finally: glbkit._pack = pack0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "ara-movers.glb"), "ara movers", extras); print("spots", SPOTS)
