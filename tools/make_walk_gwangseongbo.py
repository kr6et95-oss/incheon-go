"""강화 광성보 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-25 실제 크기로 다시 만듦)

자리와 크기는 OpenStreetMap 의 성곽 윤곽·산책로·해안선(tools/data/gwangseong_osm.json, gwangseong_land.json)을 1:1 로 따랐어요.
- 안해루(문 방향 약 31도 틀어짐), 바로 북쪽에 붙은 D 자 모양 광성돈대(동서 35 · 남북 51 m, 둘레 143 m, 문 1 · 포좌 4),
  언덕 위 손돌목돈대(둘레 108 m, 문 1 · 포좌 3), 바다로 튀어나온 바위 위 용두돈대(동서 28 · 남북 11 m, 문·포좌 없음)와 성벽길
- 산책로: 안해루 오른쪽 오르막 → 신미순의총 · 쌍충비각 → 손돌목돈대 → 용두돈대. 남쪽 바닷가 낮은 곳에 광성포대(세 곳, 포좌 16)
어림인 것: 땅 높이(가까운 표고 자료가 없음), 순의총·비각·포대의 정확한 자리, 광성돈대 문·포좌의 방향, 나무 자리.
움직이는 것(gwangseongbo-movers.glb): 수자기·깃발, 배 2척, 갈매기.
좌표: 안해루가 (-95, 0). x = 동쪽(바다 쪽), z = 남쪽, 미터. 바다 높이 WY = 0.
사용: python make_walk_gwangseongbo.py ../assets/walk/gwangseongbo.glb
"""
import os, sys, json, numpy as np
os.environ.setdefault("FOLIAGE", "1"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, ribbon, smooth_path, foliage_on, bush_mark
from figures import standing_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR
from walkkit import (Rand, shade, tint, soft_t, tree, reeds, crowd_person, fishing_boat, gull_body, gull_wing, place, scaled,
                     cloth_flag, hanok_roof, hangul_text, tuft, wildflower, pavilion, castle_piece, castle_wall, cannon_big, cannon_small, chain_fence,
                     plaque, stele, mound, sujagi, GRANITE, PILLAR, DAN_G)
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union

from dapdong_kit import M
import hanok_kit as K
import fortkit as FK
from hanok_kit import C, Face, box as hbox, put as hput, hall, tile_wall
rnd = Rand(21); SIGNS, TWODECK, NEARC, FENCES = [], [], [], []
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
def sign(t, x, y, z, yaw, w, h, s=None, **kw): SIGNS.append({"t": t, "at": sp(x, y, z), "yaw": round(float(yaw), 4), "w": w, "h": h, "bg": "#f1ead6", "fg": "#2a2a2a", **({"s": s} if s else {}), **kw})
def near_cam(o, d, half, a, b, dist, hold, both=True): NEARC.append({"at": [round(float(v), 2) for v in o], "dir": [round(float(v), 4) for v in d], "half": half, "from": a, "to": b, "dist": dist, "hold": hold, "grow": .5, **({"both": 1} if both else {})})
def info_board(x, z, yaw, t, s_, y=None, w=1.5, h=.95):
    """나무 안내판: 두 다리와 작은 지붕. yaw = 읽는 쪽(0 = +z)."""
    y = H(x, z) if y is None else y; q = Mesh(); W_, W2 = M("#6d4f35", "wood"), M("#7d5d40", "hwood")
    for a in (-w / 2 - .04, w / 2 + .04): hbox(q, a - .06, a + .06, -.4, 1.02 + h, -.06, .06, W_)
    hbox(q, -w / 2, w / 2, .78, .82 + h, -.04, .03, M("#5b4636", "plain"))
    for k_ in (-1, 1): FK.Q(q, V(-w / 2 - .22, .98 + h, k_ * .24), V(w / 2 + .22, .98 + h, k_ * .24), V(w / 2 + .22, 1.12 + h, 0), V(-w / 2 - .22, 1.12 + h, 0), C["tile2"], (0, 1, k_ * .3))
    hbox(q, -w / 2 - .2, w / 2 + .2, .94 + h, .99 + h, -.22, .22, W2); hput(m, q, x, y, z, -yaw)
    sign(t, x + .05 * math.sin(yaw), y + .80 + h / 2, z + .05 * math.cos(yaw), yaw, w - .04, h - .06, s_, bg="#f4efe2", fg="#4a3324", edge="#8a6a4a")
m = Mesh(); PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

WY = 0.0; STEP = 2.0
V = lambda x, y, z: np.array([x, y, z], float)
def sstep(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
R_ = lambda x, z: (float(x) - 95.0, float(z))                                     # 실제 자리(안해루 가운데에서 동쪽·남쪽 m) → 장면
RL = lambda L: [R_(*p) for p in L]
_DATA = os.path.join(os.path.dirname(os.path.abspath(glbkit.__file__)), "data")
OSM = json.load(open(os.path.join(_DATA, "gwangseong_osm.json"))); LAND = Polygon(RL(json.load(open(os.path.join(_DATA, "gwangseong_land.json"))))).buffer(0)
SHORE = LAND.boundary.intersection(sbox(LAND.bounds[0] + 5, LAND.bounds[1] - 9, LAND.bounds[2] + 9, LAND.bounds[3] - 5)); shapely.prepare(LAND); shapely.prepare(SHORE)
WOOD = unary_union([Polygon(RL(a[-1])).buffer(0) for a in OSM["areas"] if a[0] == "wood"]).intersection(LAND)      # 솔숲 자리(지도)
# 사람이 만든 세 구역만 이 파일이 만들고, 사이의 솔숲·들판·주차장은 tools/make_town.py(cfg_gwangseong)가 같은 땅 식 H 로 이어요
KEEP = [(-150.0, -84.0, -44.0, 60.0), (-22.0, 206.0, 52.0, 290.0), (-82.0, 272.0, 2.0, 352.0), (-14.0, 432.0, 206.0, 520.0)]
KEEPU = unary_union([sbox(*b) for b in KEEP]); X0, Z0, X1, Z1 = KEEPU.bounds
# 산책로(지도의 발길): 이름, 너비, 점들
TR_MAIN = RL([(-15.5, 7.5), (-6, 15), (1.5, 26), (6.5, 35), (22, 71), (39.5, 105.5), (48, 132), (61.5, 157.5), (84.5, 185.5), (106.5, 199), (119.5, 212.5), (129, 230), (132, 241.5), (131, 247.5), (128.5, 253), (116, 269), (112, 280.5), (106, 305), (107, 311.5), (108.5, 315.5), (121.5, 335.5), (128, 380.5), (133.5, 393.5), (150, 419), (164.5, 438.5), (171, 445), (178, 447.6)])
TRAILS = [(TR_MAIN, 3.8), (RL([(8.5, -4.2), (21, -9), (28.5, 3), (45, 19.5), (52.5, 23.5), (68.5, 30), (74.5, 34.5), (99, 59.5)]), 3.2), (RL([(3.6, -27.4), (11.0, -25.5), (18, -17), (22.2, -8)]), 2.6),
          (RL([(74.5, 34.5), (96, 34.5), (99, 51), (99, 59.5)]), 2.4), (RL([(96, 34.5), (98, 29.5), (103.5, 25), (111, 21), (118, 18.5), (133, 18), (145, 11.5)]), 2.2),
          (RL([(99, 59.5), (107, 54.5), (112.5, 49.5), (120.5, 39.5), (127.5, 38.5), (152.5, 46), (152.5, 50), (145.5, 59), (145, 62), (149.5, 69.5), (153.5, 91.5), (155.5, 113.5), (151.5, 117), (136, 113), (113.5, 113), (104.5, 109.5), (78, 83), (77, 79), (78, 75), (99, 59.5)]), 2.4),
          (RL([(87, 46.5), (68.5, 60.5), (63, 69.5), (59.5, 90), (60.5, 94), (81, 116), (97.5, 145.5), (101.5, 154), (106, 177.5), (109.5, 181.5), (116, 182), (136.5, 173.5), (141.5, 164), (144.5, 115)]), 2.2),
          (RL([(136.5, 173.5), (135.5, 183.5), (137.5, 203), (136, 211), (129.5, 216), (124, 219)]), 2.2),
          (RL([(119.5, 212.5), (107.5, 217.5), (103, 228.5), (100.5, 238), (99, 248.5), (100.5, 254), (109, 260.5), (112, 266.5), (109, 272), (98.5, 280), (78.5, 292.5), (65.5, 298.8)]), 2.6), (RL([(108.5, 317), (105, 320), (98, 319.5), (91, 315.5), (84.5, 308.5), (70, 297.6)]), 2.6),
          (RL([(137.5, 399.5), (129, 410.5), (121.5, 413.5), (113.5, 416.5), (102.5, 427.5), (101.5, 431.5), (97, 440), (94.5, 448.5)]), 2.4), (RL([(113.5, 416.5), (118.5, 421.5), (130, 431), (140.5, 437), (150, 438.5), (164.5, 438.5)]), 2.4),
          (RL([(94.5, 448.5), (110, 448.2), (132, 447.4), (150, 447.2), (157, 447.4)]), 2.2)]                          # 마지막 줄은 포대를 잇는 길(어림)
# 땅 높이 어림: (동, 남, 높이 m)
HP = [(-600, 300, 8), (-600, 0, 3), (-450, 100, 4), (-450, 400, 14), (-330, 140, 5), (-281, 131, 5.5), (-178, 80, 6.2), (-131, 61, 6.6), (-76, 37, 7.4), (-40, 14, 8.6), (-20, 6, 9.1), (0, 0, 9.2), (21, -9, 9.7), (-100, -10, 7), (-150, -20, 5), (-220, -30, 4), (-15, -40, 11.4), (12, -55, 8), (-60, -50, 7),
      (1.5, 26, 11.2), (22, 71, 15), (39, 105, 18), (48, 132, 20), (61, 157, 22.4), (84, 185, 25.2), (106, 199, 26.8), (119, 212, 27.6), (129, 230, 28.4), (131, 247, 29), (116, 269, 30.4), (107, 305, 32.4), (121, 335, 30.2), (128, 380, 24.8), (133, 393, 22.4), (150, 419, 15.8), (164, 438, 11), (173, 446, 9.2), (178, 448, 9),
      (47, 314, 36.4), (70, 297, 34.6), (85, 308, 33.6), (100, 238, 28.8), (99, 250, 29.2), (91, 236, 29), (115, 245, 28.8), (28, 3, 9.7), (52, 23, 10), (99, 55, 11), (80, 80, 12.4), (110, 110, 14), (120, 150, 17), (136, 173, 20), (137, 203, 25), (150, 60, 9.5), (153, 110, 12), (143, 12, 7),
      (185, 110, 7), (200, 180, 9), (205, 230, 11), (200, 290, 12), (190, 340, 12), (205, 390, 8), (228, 425, 6), (0, 130, 13.5), (-25, 147, 10), (-40, 148, 9.5), (-100, 180, 9), (-130, 90, 7.4), (-64, 232, 13), (-20, 250, 20), (0, 200, 18), (30, 180, 20.5), (-40, 330, 20), (-100, 320, 14), (0, 380, 26), (-30, 440, 17), (55, 415, 19),
      (101, 430, 10.4), (113, 416, 12.6), (94, 442, 7), (95, 452, 4.7), (131, 451, 5.0), (152, 450, 5.4), (60, 455, 5), (-40, 500, 8), (-120, 480, 16), (-200, 420, 20), (-230, 330, 12), (-297, 345, 10), (-300, 280, 8), (-200, 220, 8), (-300, 480, 16), (-450, 560, 10), (-600, 650, 8)]
from scipy.interpolate import RBFInterpolator
_pp = [SHORE.interpolate(u) for u in np.arange(0, SHORE.length, 26.0)]
_hp = np.array([(*R_(x, z), h) for x, z, h in HP] + [(p.x, p.y, 2.5) for p in _pp]); _RBF = RBFInterpolator(_hp[:, :2], _hp[:, 2], kernel="thin_plate_spline", smoothing=2.0)
def sd(x, z):
    """바닷가까지 거리: 뭍은 +, 바다는 -"""
    p = shapely.points(np.asarray(x, float), np.asarray(z, float)); return shapely.distance(SHORE, p) * np.where(shapely.contains(LAND, p), 1.0, -1.0)
def raw(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); h = _RBF(np.stack([x.ravel(), z.ravel()], 1)).reshape(x.shape)
    return np.clip(h, 2.2, 40.0) + .28 * np.sin(x / 9.0 + 1.3 * np.sin(z / 14.0)) * np.cos(z / 11.0)
def smooth_ring(P, n=3):
    P = np.array(P, float)
    for _ in range(n): Q_ = np.roll(P, -1, 0); P = np.stack([P * .75 + Q_ * .25, P * .25 + Q_ * .75], 1).reshape(-1, 2)
    return P
def radial(P, c, soft=2):
    """터 윤곽 → 가운데 c 에서 본 거리 함수 rf(각도)"""
    P = smooth_ring(P, soft) - np.array(c); a = np.arctan2(P[:, 1], P[:, 0]); r = np.hypot(*P.T); o = np.argsort(a); a, r = a[o], r[o]; A = np.r_[a - 2 * np.pi, a, a + 2 * np.pi]; R3 = np.r_[r, r, r]; g = np.linspace(-np.pi, np.pi, 361)[:-1]; v = np.interp(g, A, R3); ker = np.array([1, 2, 3, 2, 1]) / 9; v = np.convolve(np.r_[v[-2:], v, v[:2]], ker, "valid")
    return lambda t: float(np.interp((t + np.pi) % (2 * np.pi) - np.pi, np.r_[g, np.pi], np.r_[v, v[0]]))
ring_of = lambda c, rf, o=0.0, n=90: [(c[0] + (rf(t) + o) * math.cos(t), c[1] + (rf(t) + o) * math.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
GA = math.radians(59.5); GX, GZ = R_(-.75, -1.25); GY = 9.2                         # 안해루: 바깥(서남서)을 보는 방향
C1 = R_(-15.5, -37.5); RF1 = radial(RL([(-36, -19.5), (-24, -16), (-13, -13.0), (-3.0, -12.5), (1.5, -20.5), (3.5, -35.5), (2, -47.5), (-2, -57.5), (-5, -60.5), (-13.5, -62.5), (-18, -61.5), (-22.5, -58.5), (-31, -46.5)]), C1); HC1 = 11.4; G1 = math.radians(28)
C2 = R_(47, 314.5); RF2 = radial(RL([(63, 305), (60, 300), (53.5, 297), (47, 296.8), (40, 297.5), (34.5, 302), (32, 308), (29.5, 316), (32, 322.5), (38, 328.5), (46, 332.4), (53, 331), (57, 327.5), (61, 321.5), (64, 313.5)]), C2); HC2 = 36.6; G2 = math.radians(-40)
SX, SZ = R_(115, 247); SY = 28.9; BX_, BZ_ = R_(90.5, 236); BY_ = 29.1; BA_ = -math.pi / 2
BATT = [(R_(75, 459.5), R_(103, 459), 6, 4.7), (R_(111, 458), R_(131, 456.5), 5, 5.0), (R_(139, 456), R_(158, 456), 5, 5.4)]                # 광성포대 세 곳(왼쪽 끝, 오른쪽 끝, 포좌 수, 바닥 높이)
def _gate(c, rf, a): r = rf(a); return (c[0] + r * math.cos(a), c[1] + r * math.sin(a)), (math.cos(a), math.sin(a))
FLAT = [(Point(GX, GZ).buffer(11.5), GY, 5.0, ()), (Polygon(ring_of(C1, RF1, .8)), HC1, 7.0, (_gate(C1, RF1, G1),)), (Polygon(ring_of(C2, RF2, .8)), HC2, 5.0, (_gate(C2, RF2, G2),)),
        (sbox(SX - 9.5, SZ - 5.5, SX + 9.5, SZ + 8.5), SY, 4.0, ()), (Point(BX_, BZ_).buffer(4.6), BY_, 3.0, ())] + [(LineString([a, b]).buffer(7.5, cap_style=2), h, 3.0, ()) for a, b, n, h in BATT]
for f_ in FLAT: shapely.prepare(f_[0])
def H(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); h = raw(x, z); P = shapely.points(x, z)
    for g_, hc, band, gates in FLAT:
        d = shapely.distance(g_, P); w = 1 - sstep(0, band, d)
        for (gx_, gz_), (ox, oz) in gates:                                        # 문 앞은 완만하게 비탈져 걸어 들어갈 수 있어요
            u, v = (x - gx_) * ox + (z - gz_) * oz, -(x - gx_) * oz + (z - gz_) * ox; w = np.where((u > 0) & (d > 0), np.maximum(w, np.clip(1 - u / 13.0, 0, 1) * (1 - sstep(2.6, 7.0, np.abs(v)))), w)
        h = h * (1 - w) + hc * w
    f = sstep(-3.0, 9.0, sd(x, z)); r_ = WY - 1.6 + (h - WY + 1.6) * f; return r_ if np.ndim(r_) else float(r_)

# ── 땅 (높낮이 있는 풀밭 · 바닷가 바위) ───────────────────────────────────
ROCK, ROCK2, SAND, MUD = glbkit.tagged(hexcol("#8a7f66"), 96), glbkit.tagged(hexcol("#7a705a"), 96), hexcol("#b8a98a"), hexcol("#6b5d4c")
gx = np.arange(X0, X1 + .01, STEP); gz = np.arange(Z0, Z1 + .01, STEP); _X, _Z = np.meshgrid(gx, gz); HG = H(_X, _Z); SG = sd(_X, _Z)
INK_ = np.zeros((len(gz), len(gx)), bool)                                         # 이 파일이 만드는 칸
for a, b, c, d in KEEP: INK_[int((b - Z0) / STEP):int((d - Z0) / STEP), int((a - X0) / STEP):int((c - X0) / STEP)] = True
def ground_col(x, y, z, s):
    """땅 색: 갯벌 · 바위 · 모래 · 풀밭. 자리마다 정해져서 칸 경계 없이 부드럽게 이어져요."""
    if y < WY + .15: return MUD
    if s < 6.0: return glbkit.tagged(mix(ROCK, ROCK2, soft_t(x, z, .35)), 96)
    w_ = float(np.clip((_dw(x, z) + 7) / 14, 0, 1)); w_ = w_ * w_ * (3 - 2 * w_)       # 둘레 동네(make_town)와 같은 빛깔: 숲 바닥 ↔ 잔디
    return glbkit.tagged(shade(mix(hexcol("#78804b"), hexcol("#829a4b"), w_), .03 + .03 * math.sin(x * .11 + 1.3 * math.cos(z * .09))), 123)
def _dw(x, z): p = Point(x, z); return p.distance(WOOD) if not WOOD.contains(p) else -p.distance(WOOD.boundary)
shapely.prepare(WOOD)
EDGE_Y = .3
for j in range(len(gz) - 1):
    for i in range(len(gx) - 1):
        if not INK_[j, i]: continue
        q = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)); ys = [HG[k] for k in q]
        if max(ys) < WY - 1.0: continue
        P_ = [np.array((gx[b], HG[a, b], gz[a])) for a, b in q]; n = len(m.p); m.p += P_; m.c += [ground_col(p[0], p[1], p[2], SG[k]) for p, k in zip(P_, q)]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
        for (dj, di), (k0, k1) in (((-1, 0), (0, 1)), ((0, 1), (1, 2)), ((1, 0), (2, 3)), ((0, -1), (3, 0))):             # 구역 끝 흙벽
            if 0 <= j + dj < INK_.shape[0] and 0 <= i + di < INK_.shape[1] and INK_[j + dj, i + di]: continue
            a, b = P_[k1], P_[k0]
            if max(a[1], b[1]) > EDGE_Y: m.quad(a, b, (b[0], min(b[1], EDGE_Y) - .4 if b[1] < EDGE_Y else b[1] - 2.4, b[2]), (a[0], min(a[1], EDGE_Y) - .4 if a[1] < EDGE_Y else a[1] - 2.4, a[2]), hexcol("#6a5a46"))
inkeep = lambda x, z, d=0.0: KEEPU.buffer(-d).contains(Point(x, z)) if d else any(a <= x <= c and b <= z <= e for a, b, c, e in KEEP)
for u in np.arange(0, SHORE.length, 3.4):                                          # 바닷가 바위
    p = SHORE.interpolate(u); x, z = p.x + rnd.u(-5, 5), p.y + rnd.u(-5, 5)
    if not inkeep(x, z): continue
    r = rnd.u(.6, 2.0); ellipsoid(m, (x, H(x, z) - r * .2, z), (r * rnd.u(.8, 1.4), r * rnd.u(.45, .8), r), rnd.u(0, 3), rnd.pick([ROCK, ROCK2, hexcol("#958a6e")]), n=8, k=5)

# ── 길 ──────────────────────────────────────────────────────────────
PATH, PATH2, FLAG_STONE = M("#c9b892", "stucco"), M("#b9a67c", "stucco"), M("#b4ae9f", "slab")
def GM(x, z):
    """땅 모형(세모 칸)의 진짜 높이: 길이 땅에 묻히거나 뜨지 않게 여기에 맞춰요"""
    u, v = np.clip((x - X0) / STEP, 0, len(gx) - 1.001), np.clip((z - Z0) / STEP, 0, len(gz) - 1.001); i, j = int(u), int(v); u, v = u - i, v - j; a, b, c, d = HG[j, i], HG[j, i + 1], HG[j + 1, i + 1], HG[j + 1, i]
    return float(a + (b - a) * u + (c - b) * v if u >= v else a + (d - a) * v + (c - d) * u)
RP = [np.array([LineString(L_).interpolate(u).coords[0] for u in np.arange(0, LineString(L_).length, 1.0)]) for L_, w_ in TRAILS]      # 나무·풀이 길을 피할 때 쓰는 점들
def road(pts, w=3.0, col=PATH, col2=PATH2, lift=0.09):
    """땅 높이를 따라가는 흙길: 가로로 네 줄, 옆은 땅속까지 내린 얇은 턱"""
    P = np.array(smooth_path(pts, n=max(8, int(sum(np.hypot(*(np.subtract(b, a))) for a, b in zip(pts[:-1], pts[1:])) / 0.9)))); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .05]]; RP.append(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; N = np.stack([-D[:, 1], D[:, 0]], 1); us = (-.5, -.17, .17, .5); b0 = len(m.p)
    for p, n in zip(P, N):
        for u in us: q = p + n * w * u; m.p.append(np.array([q[0], max(GM(*q), GM(*(q + D[0] * .4)), GM(*(q - D[0] * .4))) + lift - (.04 if abs(u) > .4 else 0), q[1]])); m.c.append(glbkit.tagged(mix(col, col2, soft_t(q[0], q[1], 0.4)), 111))
        for u in (-.5, .5): q = p + n * (w * u + .10 * np.sign(u)); m.p.append(np.array([q[0], GM(*q) - .25, q[1]])); m.c.append(shade(col, .25))
    for k in range(len(P) - 1):
        a, b = b0 + k * 6, b0 + k * 6 + 6
        for x0, x1 in ((0, 1), (1, 2), (2, 3), (4, 0), (3, 5)): m.i += [a + x0, a + x1, b + x1, a + x0, b + x1, b + x0]
    return P
g2w = lambda u, v: (GX + u * math.cos(GA) - v * math.sin(GA), GZ + u * math.sin(GA) + v * math.cos(GA))      # 안해루 자기 좌표(가로 u, 바깥 v) → 장면
road([g2w(0, 18.6), g2w(0, 9), g2w(0, 0), g2w(0, -9), R_(12.5, -5.4)], w=3.1, col=FLAG_STONE, col2=M("#a8a293", "slab"))        # 성문 앞뒤 돌길
# ── 안해루 (성문 + 누각) ─────────────────────────────────────────────────
GW, GD, GH = 15.4, 8.4, 5.4                     # 폭, 깊이, 높이 (지도의 건물 자리 15.7 × 9.9 m 는 아랫단까지)
def anhaeru():
    """자기 좌표: u = 가로(바깥에서 볼 때 왼→오른), v = 바깥(+)·안(-). 바깥은 서남서."""
    g = Mesh(); ring = [M("#c4bcab", "stone"), M("#b4ac9a", "stone"), M("#bcb4a2", "stone")]
    FK.arch_block(g, GW, GD, -1.2, GH, 3.2, 1.9, FK.S["wall"], ring, ringw=.5, vault=FK.S["core"])
    e = GD / 2; hw = GW / 2
    for k_ in (-1, 1): FK.slab(g, (-hw - .08, k_ * e), (hw + .08, k_ * e), (0, k_), -.02, .10, GH - .17, GH + .02, FK.S["trim"])        # 미석
    for k_ in (-1, 1): FK.slab(g, (k_ * hw, -e), (k_ * hw, e), (k_, 0), -.02, .10, GH - .17, GH + .02, FK.S["trim"], ends=False)
    nu = 5; wu = GW / nu
    for k in range(nu): FK.merlon(g, (hw - wu * (nu - 1 - k), e), (hw - wu * (nu - k), e), (0, 1), GH + .02, 1.05, .62, 3, k)            # 앞쪽 여장
    for k_ in (-1, 1): [FK.merlon(g, *( ((k_ * hw, a), (k_ * hw, b)) if k_ > 0 else ((k_ * hw, b), (k_ * hw, a)) ), (k_, 0), GH + .02, 1.05, .62, 1, k) for k, (a, b) in enumerate(((-e + .02, -.02), (.02, e - .66)))]
    for a, b in ((-hw + .66, 1.86),(3.3, hw - .66)): FK.slab(g, (a, -e), (b, -e), (0, -1), -.42, 0, GH + .02, GH + .52, FK.S["para"], FK.S["cap"])   # 안쪽 낮은 턱(계단 자리는 비워 둠)
    for sg in (-1, 1):                                                                                      # 활짝 연 문짝: 쇠못과 쇠띠
        q = Mesh(); hbox(q, -.06, .06, .05, 2.95, 0, 1.52, C["red2"]); [hbox(q, -.10, .10, y, y + .10, .02, 1.50, C["iron"]) for y in (.45, 1.2, 1.95, 2.65)]
        for y in (.75, 1.0, 1.5, 1.75, 2.25, 2.45):
            for z in (.25, .65, 1.05, 1.35): hbox(q, -.095, .095, y - .035, y + .035, z - .035, z + .035, C["iron"])
        hput(g, q, sg * 1.52, 0, -1.0, sg * .10)
    n = int(math.ceil(GH / .2)); rs = GH / n; run = .285; u_ = 2.0 + 1.3 + run * n                             # 안쪽 돌계단: 성문 몸체에 붙어 올라가요
    for k in range(n): hbox(g, u_ - run * (k + 1) - .02, u_ - run * k, -1.2, rs * (k + 1), -e - 1.5, -e - .01, FK.S["wall2"] if k % 2 else FK.S["wall"], FK.S["trim"])
    hbox(g, 1.9, u_ - run * n, -1.2, GH + .02, -e - 1.5, -e + .02, FK.S["wall"], FK.S["trim"])
    for a, b, ya, yb in ((u_, u_ - run * n, 0, GH), (u_ - run * n, 1.9, GH, GH)): g.beam(V(a, ya + .28, -e - 1.62), V(b, yb + .28, -e - 1.62), .24, .5, FK.S["trim2"])   # 옆막이 돌
    g.beam(V(1.86, GH + .28, -e - 1.7), V(1.86, GH + .28, -e), .24, .5, FK.S["trim2"])
    hput(m, g, GX, GY, GZ, GA)
    p = Mesh(); xs, zs = (-4.8, -1.7, 1.7, 4.8), (-2.4, 0, 2.4)
    hall(p, xs, zs, .30, 2.85, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", rh=2.8, E=1.4, base=.28, pr=.18, baseout=.42, steps=(), lift=.66, step=.32)
    for a, b in (((-4.8, 2.4), (4.8, 2.4)), ((-4.8, -2.4), (-4.8, 2.4)), ((4.8, -2.4), (4.8, 2.4)), ((-4.8, -2.4), (-1.7, -2.4)), ((1.7, -2.4), (4.8, -2.4))):      # 붉은 난간
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n_ = int(L / .5); at = lambda k, y: (lambda q: V(q[0], .3 + y, q[1]))(a + (b - a) * k / n_)
        for y, t_ in ((.80, .09), (.42, .06), (.12, .09)): p.beam(at(0, y), at(n_, y), .07, t_, C["red"])
        for k in range(1, n_): p.beam(at(k, .04), at(k, .78), .05, .05, C["red2"])
        for k in range(n_): c_ = at(k + .5, .27); p.box((c_[0], c_[1] - .11, c_[2]), (.30, .22, .035) if a[1] == b[1] else (.035, .22, .30), C["teal"])
    hput(m, p, GX, GY + GH, GZ, GA)
    bx = GX - 2.4 - .30; hq = Mesh(); hbox(hq, -.98, .98, 3.05, 3.78, 2.43, 2.51, M("#1f2225", "plain")); hput(m, hq, GX, GY + GH, GZ, GA)
    x_, z_ = g2w(0, 2.52); sign("樓海按", x_, GY + GH + 3.415, z_, -GA, 1.9, .68, bg="#1e2226", fg="#f3efe4", edge="#8d2f28", brush=1)      # 옛 현판: 오른쪽부터 읽어요(按海樓)
    TWODECK.append([GX, GZ, 13.0]); near_cam((GX, GZ), (-math.sin(GA), math.cos(GA)), 3.4, -10, 10, 3.2, 3.2)
anhaeru()
def resample(pts, step=3.2, curve=True):
    P = np.array(smooth_path(pts, n=240) if curve else pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; k = max(2, int(round(d[-1] / step))); return np.array([[np.interp(t, d, P[:, i]) for i in (0, 1)] for t in np.linspace(0, d[-1], k + 1)])
# 성벽: 북쪽은 바로 붙어 있는 광성돈대 담까지, 남쪽은 언덕 쪽으로 조금 이어지다 낮아져요(남쪽 길이는 어림)
WN = [g2w(-GW / 2 + .05, .9), R_(-9.6, -13.6)]; FK.wall(m, resample(WN, 2.4, False), H, lambda x, z: GY + 4.6, t=1.8, side=-1)
WS = [g2w(GW / 2 - .05, .9), R_(8.2, 13.2), R_(12.6, 21.5)]; P_ = resample(WS, 2.8); FK.wall(m, P_, H, lambda x, z: H(x, z) + 2.9, t=1.8, side=1)
e_ = P_[-1]; u_ = P_[-1] - P_[-2]; u_ /= np.linalg.norm(u_)
for j_, h_ in enumerate((2.6, 1.9, 1.2, .6)): a_, b_ = e_ + u_ * 1.35 * j_, e_ + u_ * 1.35 * (j_ + 1); FK.slab(m, a_, b_, np.array([-u_[1], u_[0]]), -1.8 + .12 * j_, .1 - .14 * j_, min(H(*a_), H(*b_)) - .8, H(*a_) + h_, FK.S["wall2"], FK.S["core"])     # 끝은 허물어진 성벽처럼 층층이

# ── 광성돈대 ──────────────────────────────────────────────────────────
DT_ = 2.8                                                                                 # 돈대 담 두께
def fort(c, rf, R, hc, gates, ports, stair, h):
    FK.dondae(m, c, R, H, hc, t=DT_, h=h, gates=gates, ports=ports, stair=stair, rf=rf); TWODECK.append([c[0], c[1], round(max(rf(t) for t in np.linspace(0, 6.28, 60)) + 1.0, 2)])
    for g in gates: r = rf(g) - DT_ / 2; near_cam((c[0] + r * np.cos(g), c[1] + r * np.sin(g)), (np.cos(g), np.sin(g)), 2.6, -6.5, 6.5, 3.0, 3.0)
rdeg = math.radians; c1 = C1; fort(C1, RF1, 21.0, HC1, [G1], [rdeg(a) for a in (-18, -52, -88, -122)], rdeg(118), 2.6)         # 포좌 넷은 바다(북동쪽)를 봐요
in1 = lambda dx, dz: (C1[0] + dx, C1[1] + dz)
road([(C1[0] + (RF1(G1) + 1.0) * math.cos(G1), C1[1] + (RF1(G1) + 1.0) * math.sin(G1)), in1(9.0, 4.6), in1(2.0, 1.5), in1(-1.0, -6.0), in1(-2.0, -13.0)], w=2.2, col=FLAG_STONE, col2=M("#a8a293", "slab"), lift=.05)
for (dx, dz, yaw_, w, d, t_, s_, kind) in ((7.6, -9.6, 48, 4.4, 3.2, "홍이포", "무거운 쇠 대포 · 포구에 화약과 포탄을 넣어 쏴요", "big"), (10.6, 0.0, 14, 3.4, 2.6, "불랑기", "뒤쪽에 화약통을 갈아 끼워 빨리 쏘는 대포", "small"), (-9.4, -9.0, 122, 3.2, 2.6, "소포", "작은 대포 · 가까운 적을 막을 때 써요", "mini")):
    cx, cz = in1(dx, dz); (cannon_big if kind != "small" else cannon_small)(m, cx, HC1, cz, rdeg(yaw_), **({"scale": .62} if kind == "mini" else {"scale": 1.05} if kind == "small" else {}))
    a_ = rdeg(yaw_); q_ = lambda u, v: (cx + u * math.cos(a_) + v * math.sin(a_), cz - u * math.sin(a_) + v * math.cos(a_)); L_ = [q_(*k) for k in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]; chain_fence(m, L_, lambda x, z: HC1)
    v_ = np.array(C1) - np.array([cx, cz]); v_ /= np.linalg.norm(v_); b_ = np.array([cx, cz]) + v_ * (w / 2 + .9); info_board(b_[0], b_[1], math.atan2(v_[0], v_[1]), t_, s_, HC1, 1.1, .7)
p_ = np.array(_gate(C1, RF1, G1)[0]) + np.array([3.2, 5.0]); info_board(p_[0], p_[1], rdeg(60), "광성돈대", "동서 35 m · 남북 51 m · 둘레 143 m")
# ── 쌍충비각 (홍살 비각) ─────────────────────────────────────────────────
def bigak():
    g = Mesh(); xs, zs = (-2.2, 0, 2.2), (-1.35, 1.35)
    hall(g, xs, zs, .46, 2.35, ("sal",) * 2, ("sal",) * 2, ("sal",), ("sal",), "palace", rh=1.75, E=1.05, base=.45, pr=.15, baseout=.75, steps=((0, 2.2),), lift=.42, step=.30); st_ = Mesh()
    for k_ in (-1, 1):                                                                                      # 쌍충비 두 기
        hbox(st_, k_ * 1.05 - .52, k_ * 1.05 + .52, .46, .80, -.42, .42, M("#a7a197", "stone")); hbox(st_, k_ * 1.05 - .31, k_ * 1.05 + .31, .80, 2.18, -.13, .13, M("#6f6d69", "stone")); hbox(st_, k_ * 1.05 - .40, k_ * 1.05 + .40, 2.18, 2.42, -.20, .20, M("#96928a", "stone"))
    hput(m, g, BX_, BY_, BZ_, BA_); hput(m, st_, BX_, BY_, BZ_, BA_)
    q = lambda u, v: (BX_ + u * math.cos(BA_) - v * math.sin(BA_), BZ_ + u * math.sin(BA_) + v * math.cos(BA_)); x_, z_ = q(0, 1.42); hb = Mesh(); hbox(hb, -.74, .74, 2.44, 2.92, 1.62, 1.70, M("#1f2225", "plain")); hb.beam(V(-.6, 2.92, 1.62), V(-.6, 2.98, 1.3), .05, .05, C["iron"]); hb.beam(V(.6, 2.92, 1.62), V(.6, 2.98, 1.3), .05, .05, C["iron"]); hput(m, hb, BX_, BY_, BZ_, BA_)
    sign("閣碑忠雙", *(lambda p: (p[0], BY_ + 2.68, p[1]))(q(0, 1.712)), -BA_, 1.38, .42, bg="#1e2226", fg="#f3efe4", edge="#8d2f28", brush=1); x_, z_ = q(3.9, 2.2); info_board(x_, z_, -BA_, "쌍충비각", "어재연·어재순 형제를 기리는 비석 두 기", None, 1.3, .9)
bigak()


# ── 신미순의총 (봉분 일곱 기 · 곡장 · 비석) ──────────────────────────────
FK.slab(m, (SX - 7.6, SZ - 2.7), (SX + 7.6, SZ - 2.7), (0, -1), -.34, 0, SY - .6, SY + .17, FK.S["trim2"], FK.S["trim"])                 # 묘역 앞 장대석
for k in range(7):
    a = np.pi * (0.2 + 0.6 * k / 6); px, pz = SX - np.cos(a) * 6.0, SZ + 4.4 - np.sin(a) * 2.6
    FK.mound(m, px, SY, pz, 1.22, 1.0)
arc = [(SX + 8.5 * np.cos(a), SZ + 2.0 + 5.5 * np.sin(a)) for a in np.linspace(0.05 * np.pi, 0.95 * np.pi, 12)]
tile_wall(m, arc, lambda x, z: SY + .02, 1.05, .42, body=C["rubble"], step=1.8, capw=.34)              # 곡장 (기와 얹은 낮은 담)
FK.bi(m, SX, SY, SZ - 1.5, math.pi, h=1.75, w=.78); sign("辛未殉義塚", SX, SY + 1.36, SZ - 1.5 - .14, math.pi, .52, 1.5, bg="#74716c", fg="#e9e4d8", edge="#6b6863", vertical=1, brush=1); info_board(SX + 5.6, SZ - 3.6, math.pi, "신미순의총", "1871년 신미양요 때 숨진 병사들의 무덤 일곱 기")
hbx = lambda w_, y0_, y1_, d_, zc_, c_: FK.slab(m, (SX - w_ / 2, zc_), (SX + w_ / 2, zc_), (0, -1), -d_ / 2, d_ / 2, SY + y0_, SY + y1_, c_)
hbx(1.7, -.1, .14, 1.0, SZ + .1, M("#a19b8e", "stone")); hbx(1.5, .14, .42, .82, SZ + .1, M("#b3ad9f", "stone")); hbx(.5, -.1, .34, .42, SZ - .72, M("#a7a194", "stone"))          # 상석과 향로석
ribbon(m, [(SX, SZ - 4.6), (SX, SZ - 3.0)], 2.2, SY + .05, FLAG_STONE, M("#a8a293", "slab")); FK.slab(m, (SX - 1.1, SZ - 3.04), (SX + 1.1, SZ - 3.04), (0, -1), -.34, 0, SY - .4, SY + .09, FK.S["trim"])
for s in (-1, 1): FK.mangju(m, SX + s * 2.5, SY, SZ - 1.4)

# ── 손돌목돈대 · 수자기 ──────────────────────────────────────────────────
c2 = C2; fort(C2, RF2, 17.0, HC2, [G2], [rdeg(a) for a in (12, 48, 86)], rdeg(200), 2.45)
in2 = lambda dx, dz: (C2[0] + dx, C2[1] + dz); (g2x, g2z), g2d = _gate(C2, RF2, G2)
road([(g2x + g2d[0] * 1.0, g2z + g2d[1] * 1.0), in2(7.0, -5.6), in2(0, 0)], w=2.2, col=FLAG_STONE, col2=M("#a8a293", "slab"), lift=.05)
info_board(g2x + g2d[0] * 3.0 + 3.4, g2z + g2d[1] * 3.0 + 2.6, rdeg(130), "손돌목돈대", "둘레 108 m · 신미양요의 마지막 싸움터")
FPX, FPZ = in2(-2.6, 2.4)
m.box((FPX, HC2, FPZ), (1.2, .5, 1.2), GRANITE[1]); m.cyl((FPX, FPZ), .11, .08, HC2 + .5, HC2 + 11.0, hexcol("#6b4a32"), seg=8); sphere(m, FPX, HC2 + 11.1, FPZ, .16, hexcol("#c9a24a"), seg=8, rings=4)
SUJA = build(sujagi, 4.0, 4.4); PARTS.append(("sujagi", "sujagi", SUJA, (FPX, HC2 + 10.8, FPZ), .5, {"kind": "flag", "len": 4.0, "phase": .3}))
info_board(FPX + 1.6, FPZ - 2.6, rdeg(140), "수자기", "장수를 뜻하는 帥(수) 자를 쓴 깃발", HC2, 1.2, .8)
BAN = {c: build(cloth_flag, 1.0, 1.6, [hexcol(c)] * 3, cols=4) for c in ("#c8312c", "#2f5f8f", "#e0b23a", "#f2efe6", "#2a2a2a")}      # 담 위 오방색 깃발
for k, (ang, col) in enumerate(zip(np.linspace(-.1, 2.2, 5), BAN)):
    r = RF2(ang) - 1.9; px, pz = C2[0] + r * np.cos(ang), C2[1] + r * np.sin(ang); m.cyl((px, pz), .05, .05, HC2 + 2.4, HC2 + 6.2, hexcol("#6b4a32"), seg=6)
    PARTS.append((f"ban{k}", f"ban{col}", BAN[col], (px, HC2 + 6.1, pz), rnd.u(-.5, .5), {"kind": "flag", "len": 1.0, "phase": k * 1.1}))
for k, col in enumerate(("#c8312c", "#e0b23a")):                                         # 안해루 위 깃발
    px, pz = g2w((-1 if k else 1) * 6.6, 3.0); m.cyl((px, pz), .05, .05, GY + GH, GY + GH + 4.5, hexcol("#6b4a32"), seg=6)
    PARTS.append((f"gban{k}", f"ban{col}", BAN[col], (px, GY + GH + 4.4, pz), .4, {"kind": "flag", "len": 1.0, "phase": k * 2.0}))

# ── 광성포대: 남쪽 바닷가 낮은 터의 흙둑 포대 세 곳, 포좌 열여섯 (모양·자리는 어림) ───────────────────
def battery(a, b, n, y):
    """왼쪽 끝 a → 오른쪽 끝 b (바다를 보고 섰을 때). 돌로 쌓은 안벽 위에 흙을 덮은 둑, 사이사이 돌로 짠 포구와 대포"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; o = np.array([-d[1], d[0]]); o = o if sd(*((a + b) / 2 + o * 6)) < sd(*((a + b) / 2 - o * 6)) else -o; P = lambda u, v, h: V(*(lambda q: (q[0], y + h, q[1]))(a + d * u + o * v)); TF = M("#7a9a58", "turf"); OO, DD = V(o[0], 0, o[1]), V(d[0], 0, d[1]); gap = .62; sp_ = L / n; T_ = 1.85
    lo = lambda u, v: float(H(*(a + d * u + o * v))) - y - .25
    for k in range(n + 1):
        u0 = 0.0 if k == 0 else sp_ * (k - .5) + gap; u1 = L if k == n else sp_ * (k + .5) - gap; e0, e1 = k == 0, k == n; w0, w1 = (u0 - (2.6 if e0 else 0)), (u1 + (2.6 if e1 else 0))
        FK.Q(m, P(u0, 0, -.6), P(u1, 0, -.6), P(u1, .12, T_), P(u0, .12, T_), FK.S["wall"], -OO); FK.Q(m, P(u0, .12, T_), P(u1, .12, T_), P(u1, .50, T_), P(u0, .50, T_), FK.S["trim"], (0, 1, 0)); FK.Q(m, P(u0, .50, T_), P(u1, .50, T_), P(u1, 2.7, T_ - .05), P(u0, 2.7, T_ - .05), TF, (0, 1, 0))
        FK.Q(m, P(u0, 2.7, T_ - .05), P(u1, 2.7, T_ - .05), P(w1, 6.6, lo(w1, 6.6)), P(w0, 6.6, lo(w0, 6.6)), TF, (o[0], .8, o[1]))
        for u, on, s in ((u0, e0, -1), (u1, e1, 1)):
            if on: FK.Q(m, P(u, .06, T_), P(u, 2.7, T_ - .05), P(u + s * 2.6, 6.6, lo(u + s * 2.6, 6.6)), P(u + s * 2.6, -.4, -.4), TF, DD * s + V(0, .5, 0)); FK.Q(m, P(u, 0, -.6), P(u, .12, T_), P(u + s * 2.6, -.4, -.4), P(u + s * 2.6, -.4, -.6), TF, -OO)
            else: FK.Q(m, P(u, 0, -.6), P(u, 2.7, -.1), P(u, 2.7, T_ - .05), P(u, .12, T_), FK.S["wall2"], DD * s); FK.Q(m, P(u, 2.7, T_ - .05), P(u, 2.7, -.3), P(u, 6.6, lo(u, 6.6)), P(u, 5.0, .2), TF, DD * s)
        if k < n:
            uc = sp_ * (k + .5); FK.Q(m, P(uc - gap, .7, .55), P(uc + gap, .7, .55), P(uc + gap, 3.4, .42), P(uc - gap, 3.4, .42), FK.S["trim"], (0, 1, 0)); FK.Q(m, P(uc - gap, .7, -.4), P(uc + gap, .7, -.4), P(uc + gap, .7, .55), P(uc - gap, .7, .55), FK.S["wall2"], -OO); FK.Q(m, P(uc - gap, 3.4, .42), P(uc + gap, 3.4, .42), P(uc + gap, 6.6, lo(uc, 6.6)), P(uc - gap, 6.6, lo(uc, 6.6)), TF, (o[0], .8, o[1]))
            FK.Q(m, P(uc - 1.0, -2.9, .05), P(uc + 1.0, -2.9, .05), P(uc + 1.0, .7, .05), P(uc - 1.0, .7, .05), FK.S["walk"], (0, 1, 0)); c_ = P(uc, -1.0, .05); cannon_small(m, c_[0], c_[1], c_[2], math.atan2(-o[1], o[0]), scale=.95)
for b_ in BATT: battery(*b_)
info_board(*R_(98.5, 451.0), rdeg(200), "광성포대", "바닷가 낮은 터에 만든 포대 · 대포 자리가 모두 16곳", None, 1.5, .85)

# ── 용두돈대: 바다로 뻗은 바위 능선 위 성벽길과 끝의 돈대 (문·포좌 없음) ──────────────────────
SP = RL([(174.5, 446.9), (184, 448.3), (200, 446.6), (213.5, 445.6), (224, 446.2), (232.5, 448.8), (241, 455.6), (249, 464.8), (256, 474.6), (262.5, 482)]); SPS = smooth_path(SP, n=70); Y_END = 7.4; YS0 = H(*SP[0])
def spine_y(t): return YS0 * (1 - t) + Y_END * t
TOPW, WH_ = 4.9, 2.9; rings = []                                                       # 성벽길 너비, 바깥 담 높이
for k, p in enumerate(SPS):
    t = k / (len(SPS) - 1); q = SPS[min(k + 1, len(SPS) - 1)]; o = SPS[max(k - 1, 0)]; d = np.subtract(q, o); d = d / np.linalg.norm(d); nrm = np.array([-d[1], d[0]]); y = spine_y(t); jj = lambda s_: .8 * math.sin(k * 1.7 + s_ * 2.0) + .5 * math.sin(k * .63 + s_)
    prof = [(-TOPW / 2 - 10.0, WY - 1.6), (-TOPW / 2 - 6.2 + jj(1), WY + .7), (-TOPW / 2 - 3.0 + .5 * jj(2), y - WH_ - .9), (-TOPW / 2 - .35, y - WH_ + .2), (-TOPW / 2, y), (TOPW / 2, y), (TOPW / 2 + .35, y - WH_ + .2), (TOPW / 2 + 3.0 + .5 * jj(3), y - WH_ - .9), (TOPW / 2 + 6.2 + jj(4), WY + .7), (TOPW / 2 + 10.0, WY - 1.6)]
    rings.append(np.array([(p[0] + nrm[0] * v, h, p[1] + nrm[1] * v) for v, h in prof]))
RC = [ROCK2, ROCK, ROCK2, ROCK, PATH, ROCK, ROCK2, ROCK, ROCK2]
from figures import loft
loft(m, rings, lambda s, j: RC[j], closed=False)
BO = smooth_ring(RL([(256.5, 482.5), (251.8, 488.6), (254.5, 491.4), (263, 491.6), (272.5, 490.6), (278, 486), (280.8, 481.6), (279.2, 477.8), (275.6, 476.6), (269.5, 479.2), (264.5, 477.2), (260.5, 479.0)]), 2); c3 = tuple(np.mean(BO, 0))
SE_ = []
for side in (-1, 1):                                                                      # 능선 위 성벽길 담
    Pw_ = np.array([(r_[4 if side < 0 else 5][0], r_[4 if side < 0 else 5][2]) for r_ in rings]); Yw_ = np.array([r_[4][1] for r_ in rings]); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Pw_, axis=0).T))]; ok = np.array([not Polygon(BO).buffer(.6).contains(Point(q)) for q in Pw_]); e = d_[ok][-1]; n_ = int(round((e - 7.5) / 3.0)); ts = np.linspace(7.5, e, n_ + 1)
    Q_ = np.array([[np.interp(t, d_, Pw_[:, i]) for i in (0, 1)] for t in ts]); Yq = np.interp(ts, d_, Yw_); fy_ = lambda x, z, Q_=Q_, Yq=Yq: float(Yq[np.argmin(np.hypot(Q_[:, 0] - x, Q_[:, 1] - z))])
    SE_.append(tuple(Q_[-1]))
    FK.wall(m, Q_, lambda x, z: fy_(x, z) - WH_, fy_, t=.72, para=1.0, pt=.6, batter=.05, side=side, unit=3.0, ibase=lambda x, z: fy_(x, z) + .3)
def grow(o_, seed):
    P = np.array(BO); n = len(P); D_ = np.roll(P, -1, 0) - np.roll(P, 1, 0); N_ = np.stack([D_[:, 1], -D_[:, 0]], 1); N_ /= np.linalg.norm(N_, axis=1)[:, None]; N_ *= 1 if np.sum((P + N_ - np.array(c3)) ** 2) > np.sum((P - np.array(c3)) ** 2) else -1
    return [tuple(p + v * (o_ + .22 * o_ * math.sin(k * 1.9 + seed) + .15 * o_ * math.sin(k * .7 + seed * 2))) for k, (p, v) in enumerate(zip(P, N_))]
FK.ring_loft(m, [[(x, y, z) for x, z in grow(o_, s_)] for o_, y, s_ in ((10.0, WY - 1.6, 1), (6.4, WY + .8, 2), (2.6, Y_END - WH_ - 1.0, 3), (.7, Y_END - WH_ + .1, 4))] + [[(x, Y_END, z) for x, z in BO]], lambda i: ROCK if i % 3 else ROCK2, cap=True, cap_col=FLAG_STONE)
nk = R_(258.4, 479.6); ang = lambda p: math.atan2(p[1] - c3[1], p[0] - c3[0]); BL = LineString(list(map(tuple, BO)) + [tuple(BO[0])]); keep_ = [p for p in (BL.interpolate(u).coords[0] for u in np.arange(0, BL.length, 1.6)) if math.hypot(p[0] - nk[0], p[1] - nk[1]) > 3.3]
i0 = max(range(len(keep_)), key=lambda i: math.hypot(keep_[i][0] - keep_[i - 1][0], keep_[i][1] - keep_[i - 1][1])); W_ = keep_[i0:] + keep_[:i0]; cr = sum((a[0] - c3[0]) * (b[1] - c3[1]) - (b[0] - c3[0]) * (a[1] - c3[1]) for a, b in zip(W_, W_[1:]))
FK.wall(m, W_, lambda x, z: Y_END - WH_, lambda x, z: Y_END, t=.95, para=1.0, pt=.62, batter=.05, side=-1 if cr > 0 else 1, unit=2.0, ibase=lambda x, z: Y_END + .3)
for p_ in SE_:                                                                             # 목: 성벽길 담 끝과 돈대 담 끝을 이어 틈으로 떨어지지 않게
    q_ = min((W_[0], W_[-1]), key=lambda w: math.hypot(w[0] - p_[0], w[1] - p_[1])); L_ = [p_, q_]; d_ = np.array(q_) - np.array(p_)
    if np.hypot(*d_) > .5: out_ = 1 if np.dot([-d_[1], d_[0]], np.array(p_) - np.array(nk)) > 0 else -1; FK.wall(m, resample(L_, 1.6, False), lambda x, z: Y_END - WH_, lambda x, z: Y_END, t=.72, para=1.0, pt=.6, batter=.05, side=out_, unit=2.0, ibase=lambda x, z: Y_END + .3)
for _ in range(26):
    a = rnd.u(0, 2 * np.pi); rr = rnd.u(3.2, 7.5); q_ = Polygon(BO).buffer(rr).exterior.interpolate(rnd.u(0, 1), normalized=True)
    ellipsoid(m, (q_.x, WY + rnd.u(-.1, 1.4) * (1 - rr / 11), q_.y), (rnd.u(.8, 2.0), rnd.u(.5, 1.1), rnd.u(.8, 1.7)), a, rnd.pick([ROCK, ROCK2]), n=8, k=5)
mx_, mz_ = R_(269.5, 484.8); stele(m, mx_, Y_END, mz_, np.pi / 2, h=3.2, w=1.1, cap=False, col=M("#9a968e", "stone")); sign("강화전적지정화기념비", mx_ - .15, Y_END + 1.98, mz_, -np.pi / 2, .72, 2.9, bg="#9a968e", fg="#2c2a27", edge="#8c8880", vertical=1, brush=1, noedge=1)
info_board(*R_(264.6, 488.4), rdeg(-60), "용두돈대", "용머리처럼 바다로 뻗은 바위 위의 돈대", Y_END, 1.3, .85)

# ── 소나무 숲 · 풀 ─────────────────────────────────────────────────────
_RP = np.concatenate(RP); SPL = LineString(SP).buffer(8).union(Polygon(BO).buffer(9)); BTU = unary_union([LineString([a, b]).buffer(9) for a, b, n, h in BATT]); OFF = unary_union([Point(GX, GZ).buffer(14.5), Polygon(ring_of(C1, RF1, 3.0)), Polygon(ring_of(C2, RF2, 3.2)), sbox(SX - 11, SZ - 9, SX + 11, SZ + 9), Point(BX_, BZ_).buffer(6), LineString(WS + [tuple(e_ + u_ * 6)]).buffer(3.4), SPL, BTU, LineString([_gate(C1, RF1, G1)[0], R_(12, -25)]).buffer(4), LineString(RL([(-60, 26), (-40, 14), (-28, 9.5), (-13, 5)])).buffer(6.5)]); shapely.prepare(OFF)
def near_road(x, z, d=3.5): return bool(np.hypot(_RP[:, 0] - x, _RP[:, 1] - z).min() < d)
def blocked(x, z, d=3.4): return OFF.contains(Point(x, z)) or near_road(x, z, d) or sd(x, z) < 5.0
WD = WOOD.intersection(KEEPU.buffer(-1.6)); trees = []; fail = 0
while fail < 900:                                                                          # 숲: 소나무가 많고 넓은잎나무가 드문드문
    a, b, c, d = KEEP[min(3, int(rnd.u(0, 4)))]; x, z = rnd.u(a, c), rnd.u(b, d)
    if not WD.contains(Point(x, z)) or blocked(x, z) or any(abs(x - p) < 6.0 and np.hypot(x - p, z - q) < 6.0 for p, q in trees): fail += 1; continue
    fail = 0; trees.append((x, z)); tree(m, x, z, rnd, kind="pine" if rnd.chance(.84) else "round", y=H(x, z) - .1, scale=rnd.u(.9, 1.3))
for x, z in RL([(-50, -8), (-46, -22), (-52, -40), (-44, -58), (-22, 24), (-10, 34), (14, -40), (18, 14), (30, -30)]):          # 숲 밖 풀밭의 홀로 선 나무
    if not blocked(x, z, 2.6): tree(m, x, z, rnd, kind="pine", y=H(x, z) - .1, scale=rnd.u(1.0, 1.35)); trees.append((x, z))
print("trees", len(trees))
for t_, s_ in ((.24, 1), (.42, -1), (.55, 1), (.70, -1)):                                 # 용두 능선 옆 바위 위 소나무
    p = rings[int(t_ * (len(SPS) - 1))][7 if s_ > 0 else 2]; tree(m, p[0], p[2], rnd, kind="pine", y=p[1] - .2, scale=.62)
for _ in range(90):
    a, b, c, d = KEEP[rnd.i(4)]; x, z = rnd.u(a + 2, c - 2), rnd.u(b + 2, d - 2)
    if blocked(x, z, 2.6) or not foliage_on(): continue
    q = (rnd.u(.6, 1.2), rnd.pick(["a", "b", "c"])); bush_mark(m, x, H(x, z) - .08, z, q[0] * .95, "azalea" if q[1] == "a" else "shrub", .8)
GT = [hexcol(c) for c in ("#6f9a48", "#86ad5c", "#5f8a3f", "#93b86a")]; FL = [hexcol(c) for c in ("#f4f1e6", "#f0d23a", "#c99ad8", "#f4f1e6")]; n_t = 0; go = 0
while n_t < 2600 and go < 30000:
    go += 1; a, b, c, d = KEEP[rnd.i(4)]; x, z = rnd.u(a + 1, c - 1), rnd.u(b + 1, d - 1)
    if np.sin(x * .13 + 1) + np.cos(z * .11) + .7 * np.sin((x - z) * .3) < rnd.u(-1.2, 2.2) or OFF.contains(Point(x, z)) and not Point(x, z).distance(OFF.boundary) < 2.0 or near_road(x, z, 2.3) or sd(x, z) < 6: continue
    n_t += 1; y = GM(x, z) - .02
    if rnd.chance(.12): wildflower(m, x, y, z, rnd, FL[rnd.i(4)], n=2 + rnd.i(3))
    else:
        for _ in range(1 + rnd.i(3)): tuft(m, x + rnd.u(-.3, .3), y, z + rnd.u(-.3, .3), rnd, GT[rnd.i(4)])

# ── 입구: 매표소 · '광성보' 표지석 ───────────────────────────────────────
def ticket_booth(x, z, A=math.pi / 2):
    """매표소: 흰 회벽에 나무 기둥, 앞에 작은 창, 기와 맞배지붕."""
    y = H(x, z); g = Mesh(); hall(g, (-2.1, 0, 2.1), (-1.5, 1.5), .30, 2.35, ("win4", "win4"), ("wall", "wall"), ("wall",), ("door2",), "house", roof="matbae", rh=1.35, E=.9, base=.28, pr=.13, round_=False, dan=False, ends=None, baseout=.55, steps=(), lift=.22, step=.32); hput(m, g, x, y, z, A)
    hb = Mesh(); hbox(hb, -.62, .62, 2.42, 2.80, 1.58, 1.64, M("#3a2a22", "plain")); hput(m, hb, x, y, z, A); sign("매 표 소", x - 1.66 * math.sin(A), y + 2.61, z + 1.66 * math.cos(A), -A, 1.18, .34, bg="#f1ead6", fg="#3a2a22", edge="#6b4a32")
ticket_booth(*R_(-33.5, 1.6), rdeg(28)); 
def name_stone(x, z):
    y = H(x, z)
    ellipsoid(m, (x + 0.2, y + 0.9, z), (0.7, 1.25, 2.1), 0.0, hexcol("#a39d92"), n=10, k=6, under=hexcol("#8a8478"))
    sign("광성보", x - .62, y + 1.02, z, -math.pi / 2, 2.5, .86, bg="#a39d92", fg="#2a2624", brush=1, noedge=1)
    for k in range(5): ellipsoid(m, (x + rnd.u(-1, 1.2), y, z + rnd.u(-2.6, 2.6)), (0.5, 0.3, 0.5), rnd.u(0, 3), hexcol("#7f9a5a"), n=7, k=4)
name_stone(*R_(-25.0, 17.5))

# ── 사람들 ────────────────────────────────────────────────────────────
for L_, w_ in TRAILS:                                                                      # 산책길을 걷는 사람
    q_ = LineString(L_).intersection(KEEPU.buffer(-3)); 
    for g_ in (list(q_.geoms) if hasattr(q_, "geoms") else [q_]):
        if g_.is_empty or g_.length < 12: continue
        for k in range(max(1, int(g_.length / 26))):
            u = rnd.u(3, g_.length - 3); p, q = np.array(g_.interpolate(u).coords[0]), np.array(g_.interpolate(u + .5).coords[0]); d = (q - p) / .5; yaw = -np.arctan2(d[1], d[0]) + (np.pi if rnd.chance(.5) else 0); p = p + np.array([-d[1], d[0]]) * rnd.u(-.9, .9)
            if Point(p).distance(Point(GX, GZ)) < 9: continue
            crowd_person(m, p[0], p[1], yaw, rnd, y=GM(*p) + .10)
for dx, dz in ((3, -4), (4.2, -4.6), (-4, 6), (8, 7), (-8, -2)): crowd_person(m, C1[0] + dx, C1[1] + dz, rnd.u(0, 6), rnd, y=HC1 + .02)
for dx, dz in ((4, 3), (5.1, 3.6), (-7, -3), (1, -8)): crowd_person(m, C2[0] + dx, C2[1] + dz, rnd.u(0, 6), rnd, y=HC2 + .02)
crowd_person(m, *R_(272.4, 482.6), .4, rnd, y=Y_END, pose=1); crowd_person(m, *R_(262.0, 486.4), 2.0, rnd, y=Y_END)
for t_ in (.42, .66): k = int(t_ * (len(SPS) - 1)); crowd_person(m, SPS[k][0] + .8, SPS[k][1], rnd.u(0, 6), rnd, y=spine_y(k / (len(SPS) - 1)))

out = sys.argv[1] if len(sys.argv) > 1 else "gwangseongbo.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
print("tris", len(m.i) // 3); m.save(out, "gwangseongbo-walk")
from retile_glb import retile; retile(out)   # 120 m 칸으로 나눠 화면 밖 칸은 안 그리게 (tools/retile_glb.py)

# ── 움직이는 것: 해협을 오가는 배, 갈매기 ──────────────────────────────────
B1 = build(lambda mm: fishing_boat(mm, 0.0, stripe=hexcol("#2c5fa8"), rnd=rnd))
B2 = build(lambda mm: fishing_boat(mm, 0.0, stripe=hexcol("#b8322a"), rnd=rnd, flags=False))
PARTS.append(("ship0", "ship0", B1, (320.0, WY, -120.0), -np.pi / 2, {"kind": "cruise", "len": 700.0, "speed": 3.0, "phase": 0.3}))
PARTS.append(("ship1", "ship1", B2, (400.0, WY, 640.0), np.pi / 2, {"kind": "cruise", "len": 760.0, "speed": 2.4, "phase": 1.1}))
GB = scaled(build(gull_body), 1.4); GW = {s: scaled(build(gull_wing, s), 1.4) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(196, 505, 16, 14), (120, 505, 20, 14), (-60, -96, 14, 16), (205, 440, 18, 17)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, WY, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": 0.25 + 0.05 * (k % 2), "phase": k * 0.41}))
    for s in (-1, 1):
        PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, WY, z), 0.0, {"kind": "flap", "boat": f"gull{k}", "pivot": [0.03, 0.06, 0.1 * s], "phase": k + (np.pi if s < 0 else 0)}))

def spot(x, z, up=.12): x, z = R_(x, z); return sp(x, GM(x, z) + up, z)
SPOTS = {
    "start": spot(-46.5, 19.5), "stone": spot(-24.0, 12.6), "gate": sp(g2w(0, 9.5)[0], GM(*g2w(0, 9.5)) + .14, g2w(0, 9.5)[1]),
    "cannon": sp(C1[0] + 2.5, HC1 + .08, C1[1] - 2.0), "graves": sp(SX, GM(SX, SZ - 4.2) + .12, SZ - 4.2), "ssangchung": sp(BX_ + 4.4, GM(BX_ + 4.4, BZ_) + .12, BZ_),
    "battle": spot(73.4, 295.0), "flag": sp(C2[0] + 1.6, HC2 + .08, C2[1] - .6), "sondol": spot(95.6, 446.6), "yongdu": sp(*R_(265.5, 484.0)[:1], Y_END + .04, R_(265.5, 484.0)[1]),
}
hole = [[-500.0, -150.0], [-330.0, -150.0], [-330.0, -2200.0], [2900.0, -2200.0], [2900.0, 2600.0], [-500.0, 2600.0]]
# 염하 건너 김포(덕포진 쪽) 물가와 낮은 산줄기: 물가 거리(약 600 m)는 지도, 산 모양과 높이는 어림
IS = lambda x, z, rx, rz, h, yaw=0.0, c="#5e7a50": {"x": x, "z": z, "rx": rx, "rz": rz, "h": h, "yaw": yaw, "color": c}
FAR = {"from": [0, 0], "seaY": WY, "mist": .10, "islands": [IS(1010, 60, 270, 300, 40), IS(1060, -420, 300, 330, 34, .3), IS(960, 470, 220, 260, 46, -.2), IS(1240, 260, 420, 460, 72), IS(690, -900, 360, 200, 30, -.4), IS(180, -1130, 420, 190, 24, -.1), IS(-330, -1260, 330, 200, 26), IS(1500, -260, 620, 700, 96), IS(800, 1040, 240, 330, 38, .3), IS(1750, 700, 700, 800, 118, .2), IS(-160, 1500, 420, 300, 44, .2, "#62794f")]}
extras = {"signs": SIGNS, "twoDeck": [[round(float(a), 2) for a in t] for t in TWODECK], "camNear": NEARC, "water": WY, "minWalkY": .3, "spots": SPOTS, "backdrop": "hills", "backdropArc": [2.3, 4.0], "hillsGap": 150.0, "fogAt": [420, 3600], "camFar": 3600, "farView": FAR,
          "ground": {"y": EDGE_Y - .05, "color": "#6f9450", "hole": hole}, "sea": {"rect": [-900.0, -2200.0, 2900.0, 2600.0], "y": WY, "color": "#5d8597"}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "gwangseongbo-movers.glb"), "gwangseongbo movers", extras)
print("spots", SPOTS)
