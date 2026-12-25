"""강화 전등사(삼랑성) '걸어 보기' 장면을 코드로 만듭니다: 남문 종해루 – 숲길·은행나무 – 대조루 – 대웅전 – 약사전·명부전 – 철종각 – 정족산사고 – 동문·양헌수 승전비. (AI 생성 아님, 2026-12-23)

실제 사진·배치도·지도를 눈으로 보고 자리와 방향을 맞춘 어림 모형이에요. 사진은 넣지 않았어요.
- 좌표: 원점 = 동경 126.48465, 북위 37.63197 (대웅전 한가운데). x = 동쪽, z = 남쪽, y = 위(m). 자리와 방위는 지도와 같아요. 높이는 어림이에요(남문 문턱 = 2, 대웅전 마당 = 21.2, 정족산사고 = 51, 서쪽 봉우리 = 144).
- 남문(종해루): 다듬은 돌 무지개문과 문루, 양옆 막돌 성벽 / 동문: 문루 없는 벽돌 테 무지개문 / 산등성이를 두른 삼랑성
- 대조루(누각 밑으로 들어가는 길), 대웅전(3칸×3칸 다포 팔작, 배흘림기둥, 네 귀퉁이 나무 조각, 닫집과 불상), 향로전, 약사전, 명부전, 삼성각, 강설당, 적묵당, 종루, 철종각, 연못, 윤장대, 찻집, 무설전
- 정족산사고(장사각·선원보각)와 정족산성진 터, 양헌수 승전비
사용: FOLIAGE=1 python make_walk_jeondeung.py ../assets/walk/jeondeung.glb      (JD_FAST=1 이면 그늘 굽기를 건너뛰어 빨라요)
"""
import os, sys, math
import shapely
import numpy as np
os.environ.setdefault("FOLIAGE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union, triangulate
from shapely.prepared import prep
from scipy.interpolate import RBFInterpolator
import glbkit
from glbkit import Mesh, hexcol, save_parts, save_tile_groups, tree_mark, bush_mark, smooth_path
from walkkit import Rand, add_walkers, crowd_person, car, bench, tuft, wildflower, soft_t, gull_body, gull_wing, scaled
from figures import ellipsoid, standing_person
from dapdong_kit import M, mix, shade, tint
import hanok_kit as K
from hanok_kit import V, C, Face, box, put, hall, bay, leaf, plaque, tile_wall, PAL

R = Rand(381); W, B, IN, DT, FAR = (Mesh() for _ in range(5)); PARTS, SIGNS, FENCES, TWODECK = [], [], [], []
GLOW = {"lamp": [], "ball": [], "red": []}; WARM = []; SPOTS = {}
H_ = hexcol
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
def sstep(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Fr:
    """돌린 자리: (u, v) → (x, z). deg = 위에서 볼 때 시계 방향(도). u = 가로(정면을 마주 볼 때 왼→오른), v = 앞쪽."""
    def __init__(s, x, z, deg): s.x, s.z, s.deg, s.a = x, z, deg, math.radians(deg); s.c, s.s = math.cos(s.a), math.sin(s.a)
    def __call__(s, u, v): return (s.x + u * s.c - v * s.s, s.z + u * s.s + v * s.c)
    def inv(s, x, z): dx, dz = x - s.x, z - s.z; return dx * s.c + dz * s.s, -dx * s.s + dz * s.c
    def rect(s, u0, u1, v0, v1): return Polygon([s(u0, v0), s(u1, v0), s(u1, v1), s(u0, v1)])
    def poly(s, P): return Polygon([s(*p) for p in P])
    def yaw(s, n=(0, 1)): d = np.array(s(*n)) - np.array(s(0, 0)); return math.atan2(d[0], d[1])                      # 글자판·사람이 보는 쪽(0 = +z)
    def sub(s, u, v, deg=0.0): return Fr(*s(u, v), s.deg + deg)

# ════════════ 자리 (배치도·지도에서 읽은 값) ════════════
DJ = Fr(0, 0, -15)                                             # 대웅전: 남남동을 보고 있어요
DR = DJ.sub(0, 26); JR = DJ.sub(-13.6, 20.6, 180); HR = DJ.sub(-15.6, -2.6); YK = DJ.sub(-31, -19, 6); MB = DJ.sub(-46.5, -20.5, -72); SS = DJ.sub(-20.5, -43); CJ = DJ.sub(-44.5, 8.5, -8)
GS = DJ.sub(22.6, 8.5, 90); JM = DJ.sub(-68, 20, -72)          # 강설당(마당 동쪽) · 적묵당(서쪽)
SG = Fr(-188, -3, -4); NG = Fr(184, 47, -75.5); EG = Fr(209, -81, -113.6); MN = Fr(177, -87.5, 14)
YJ = Fr(-9.5, 43.5, -15); DW = Fr(27, 62, 172); TS = Fr(52, 47, 200); MS = Fr(-42, 72, -15); YO = Fr(52, -34, 48); WC = Fr(134, -41.5, 20)
Y_YD, Y_HP, Y_UN, Y_PL, Y_YT, Y_SS, Y_SG, Y_NG, Y_EG, Y_NT = 21.2, 22.45, 19.4, 17.2, 24.0, 31.6, 51.0, 2.0, 11.0, 6.9
SP = smooth_path([(262, 74), (241, 68), (222, 58.5), (204, 52.2), (184, 47), (164, 41.8), (142, 42), (120, 39.5), (102, 36), (84, 32.5), (68, 30), (52, 30.5), (38, 33.5), (24, 37), (10, 38.5)], 90)        # 남문 길
EP = smooth_path([(262, -103.6), (236, -92.4), (209, -81), (190, -73), (172, -68), (153, -65), (130, -61), (107, -54), (88, -37), (70, -16), (55, 4), (44, 20), (34, 32)], 80)                               # 동문 길
GP = smooth_path([(-52.6, 4.6), (-60, 3.4), (-70, 1.2), (-82, -.8), (-95, .2), (-106, 3.5), (-120, 8), (-136, 9.5), (-150, 11), (-165, 13), (-176, 15.5), (-187.0, 16.6)], 60)                                      # 사고 가는 산길
WP = smooth_path([(-6, 40), (-20, 42), (-27, 50), (-29, 62), (-32, 79), (-44, 92), (-66, 103), (-84, 122), (-103, 146), (-140, 176), (-180, 200), (-212, 218)], 60)                                    # 서쪽 작은 문 쪽 숲길
RING = [(198, -128), (152, -167), (80, -190), (0, -197), (-90, -207), (-190, -197), (-280, -160), (-352, -95), (-391, 7), (-320, 47), (-253, 116), (-212, 167), (-216, 219), (-193, 236), (-139, 261), (1, 256), (111, 231), (192, 224), (231, 184), (194, 138), (160, 106), (146, 86)]

# ════════════ 땅 높이 ════════════
_ctl = [(300, 84, -8), (262, 74, -3.6), (241, 68, -1.6), (222, 59, .3), (204, 52, 1.5), (184, 47, 2), (170, 43.5, 2.9), (159, 42, 4.0), (142, 42, 6.2), (120, 39.5, 8.6), (102, 36, 10.7), (84, 32.5, 12.7), (68, 30, 14.3), (52, 30, 15.7), (38, 33, 16.8), (10, 38, 17.2), (-10, 40, 17.3), (24, 36, 17.1),
        (307, -124, 0), (280, -112, 3), (250, -99, 7), (228, -89, 9.7), (209, -81, 11), (190, -73, 12.0), (172, -68, 13.0), (153, -65, 14), (130, -61, 15.6), (107, -54, 17.2), (88, -37, 18.4), (70, -16, 19.2), (55, 4, 18.8), (44, 20, 17.6), (178, -92, 13.6),
        (150, 0, 9.5), (180, 10, 5.4), (204, 12, 4.6), (170, -30, 11.4), (120, -10, 14.6), (90, 6, 16), (214, -40, 8.8), (196, 30, 3.0), (110, 15, 12.6), (70, 12, 16.6), (134, -40, 15.0),
        (168, 66, 6.4), (146, 86, 12.5), (120, 72, 12), (100, 58, 12.4), (75, 58, 13.8), (50, 60, 14.8), (30, 62, 15.2), (10, 62, 15.6), (-10, 62, 16.4), (-42, 72, 17.6), (-30, 42, 18.2), (-29, 62, 17.4),
        (160, 106, 16), (194, 138, 20), (231, 184, 24), (192, 224, 30), (111, 231, 42), (1, 256, 55), (-139, 261, 62), (-193, 236, 52), (-216, 219, 46), (-212, 167, 64), (-253, 116, 88), (-320, 47, 120), (-391, 7, 144), (-352, -95, 138), (-280, -160, 116), (-190, -197, 96), (-90, -207, 80), (0, -197, 67), (80, -190, 50), (152, -167, 34), (198, -128, 20),
        (-32, 79, 18.8), (-66, 103, 24), (-103, 146, 31), (-160, 188, 39), (60, 120, 24), (100, 150, 28), (0, 130, 27), (-60, 150, 33), (20, 190, 39), (-100, 200, 43), (120, 190, 33),
        (0, 0, 21.0), (15, 8, 20.8), (-20, 20, 20.8), (-40, 20, 21.0), (0, -14, 22.8), (5, -30, 28.0), (30, -30, 24.4), (52, -36, 21.8), (40, -60, 30), (0, -60, 38), (20, -100, 47), (80, -80, 27), (60, -130, 42), (-32, -8, 23.8), (-50, -10, 24), (-24, -24, 27.0), (-31, -36, 31.0), (-50, -42, 34), (-57.5, 4.2, 23.9), (-70, 1.2, 26.7), (-82, -.8, 29.4), (-95, .2, 32.2), (-106, 3.5, 34.4), (-76, -14, 30.4), (-120, 8, 37.4), (-136, 9.5, 41), (-150, 11, 44.2), (-165, 13, 47.0), (-178, 15.5, 49.2), (-188, 17, 49.3), (-188, -3, 50.8), (-200, -30, 60), (-160, -40, 57), (-100, -40, 42.5), (-60, -90, 52), (-100, -130, 66), (-160, -110, 74), (-240, -60, 86), (-260, 20, 74), (-215, 40, 58), (-180, 60, 51), (-122, 36, 37.4), (-118, 60, 37.6), (-80, 40, 27.6), (-90, 90, 31), (-170, 110, 52), (-300, -30, 112), (-62, 30, 22.4), (-60, 14, 22.9), (-49.5, 29.5, 21.2), (-49, 37.5, 21.1), (-52, 24, 21.3),
        (330, 60, -12), (420, 0, -20), (420, -200, -14), (330, -200, 4), (420, 200, -26), (300, 250, -8), (250, 310, 0), (120, 330, 10), (0, 338, 24), (-140, 338, 32), (-260, 300, 30), (-330, 200, 44), (-466, 100, 84), (-470, 0, 100), (-466, -150, 84), (-360, -260, 68), (-200, -288, 54), (-60, -288, 46), (60, -288, 24), (200, -260, 10), (420, -288, -22), (420, 338, -34)]
_a = np.array(_ctl, float); _rbf = RBFInterpolator(_a[:, :2], _a[:, 2], kernel="thin_plate_spline", smoothing=1.2)
GX0, GX1, GZ0, GZ1, GSTEP = -470.0, 420.0, -290.0, 340.0, 2.5
_gx, _gz = np.arange(GX0, GX1 + .1, GSTEP), np.arange(GZ0, GZ1 + .1, GSTEP); _XX, _ZZ = np.meshgrid(_gx, _gz); _HH = _rbf(np.c_[_XX.ravel(), _ZZ.ravel()]).reshape(_XX.shape)
def N(x, z):
    """길과 비탈의 바탕 땅 높이."""
    i = min(max((x - GX0) / GSTEP, 0), len(_gx) - 1.001); j = min(max((z - GZ0) / GSTEP, 0), len(_gz) - 1.001); a, b = int(i), int(j); s, t = i - a, j - b
    return float((_HH[b, a] * (1 - s) + _HH[b, a + 1] * s) * (1 - t) + (_HH[b + 1, a] * (1 - s) + _HH[b + 1, a + 1] * s) * t)

# ════════════ 색 ════════════
E = dict(dirt=M("#cdb387", "stucco"), dirt2=M("#bfa276", "stucco"), path=M("#c0a274", "stucco"), path2=M("#ae9061", "stucco"), slab=M("#bcb7ab", "slab"), slab2=M("#aaa498", "slab"), step=M("#c6bfae", "stone"), step2=M("#b8b1a0", "stone"), curb=M("#a8a192", "stone"),
         grass=M("#7f9148", "turf"), grass2=M("#6c803c", "turf"), grass3=M("#96994f", "turf"), leaf=M("#8a7a50", "turf"), leaf2=M("#7a6b45", "turf"), soil=H_("#94805f"), soil2=H_("#7d6a4d"), log=M("#6d4f35", "wood"), log2=M("#7d5d40", "hwood"), iron=M("#3a3d40", "plain"), asph=H_("#7c8085"), lane=H_("#dcdcd6"),
         fort=M("#a89c84", "rubble"), fort2=M("#9a8f79", "rubble"), ash=M("#b9b4a8", "ashlar"), ash2=M("#aaa598", "stone"), pond=M("#4d6a5c", "plain"))
STONES = [M(c, "stone") for c in ("#a59c8a", "#b3a994", "#958c7b", "#bdb39d", "#8c8474", "#a99c80")]
# 빛바랜 단청(대웅전·약사전): 누런 초록이 도는 오래된 색
A_ = dict(beam=M("#6e7650", "plain"), beam2=M("#5f6b4c", "plain"), red=M("#8d4435", "plain"), red2=M("#74392d", "plain"), green=M("#667a58", "plain"), green2=M("#7d8f68", "plain"), teal=M("#5a7f70", "plain"), lt=M("#93a07a", "plain"), blue=M("#4a5f78", "plain"), orange=M("#a8643f", "plain"), cream=M("#c3c0a6", "plain"),
          wall=M("#cfa767", "stucco"), panel=M("#7b7a58", "plain"), door=M("#7b5a3e", "wood"), door2=M("#694a33", "hwood"), paper=M("#c8c2b4", "plain"), tile=M("#756f66", "plain"), tile2=M("#5f5a52", "plain"), pan=M("#4b4740", "plain"), ridge=M("#4b4a47", "plain"), board=M("#b9b9a0", "plain"))
GOLD, GOLD2 = M("#c39a34", "plain"), M("#a97f27", "plain")

def Q(m, a, b, c, d, col, out):
    """바깥쪽(out)을 보게 방향을 맞춘 네모."""
    a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d)); n = np.cross(b - a, c - a) + np.cross(c - a, d - a)
    m.quad(a, b, c, d, col) if np.dot(n, np.asarray(out, float)) >= 0 else m.quad(d, c, b, a, col)
def Qc(m, a, b, c, d, ca, cb, cc, cd, out):
    """꼭짓점마다 빛깔이 다른 네모(토막마다 빛깔이 뚝 끊기지 않게)."""
    k = len(m.c); Q(m, a, b, c, d, ca, out); P_ = [np.asarray(p, float) for p in (a, b, c, d)]
    for i in range(k, len(m.c)): m.c[i] = (ca, cb, cc, cd)[int(np.argmin([np.abs(m.p[i] - p).sum() for p in P_]))]
def bbox(m, u0, u1, y0, y1, v0, v1, col, bot=None):
    """밑면까지 있는 상자."""
    box(m, u0, u1, y0, y1, v0, v1, col)
    if y0 <= .3 or bot is not None: Q(m, V(u0, y0 - .001, v0), V(u1, y0 - .001, v0), V(u1, y0 - .001, v1), V(u0, y0 - .001, v1), bot if bot is not None else col, (0, -1, 0))

# ════════════ 바닥면 만들기 ════════════
def _pieces(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon" and q.area > 1e-4]
def _tris(p):
    e = list(p.exterior.coords)[:-1]
    if len(e) < 3: return []
    if p.convex_hull.area - p.area < 1e-6 and not p.interiors: return [(e[0], e[k], e[k + 1]) for k in range(1, len(e) - 1)]
    return [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms if t.area > 1e-7]                  # 오목한 조각도 변을 지켜 나눠요(세모꼴 구멍이 나지 않게)
def surface(m, poly, hf, cf, step=2.0, skirt=.0):
    """다각형을 칸으로 나눠 땅을 그려요. skirt: 가장자리를 아래로 조금 내려 이음새 틈으로 하늘이 비치지 않게."""
    if poly.is_empty: return
    x0, z0, x1, z1 = poly.bounds; PP = prep(poly); idx = {}; edges = {}
    def vert(x, z):
        k = (round(x, 3), round(z, 3))
        if k not in idx: idx[k] = len(m.p); m.p.append(V(x, hf(x, z), z)); m.c.append(cf(x, z))
        return idx[k]
    for i in range(int(math.floor(x0 / step)), int(math.ceil(x1 / step))):
        for j in range(int(math.floor(z0 / step)), int(math.ceil(z1 / step))):
            cell = sbox(i * step, j * step, (i + 1) * step, (j + 1) * step)
            if PP.contains(cell): pcs = [cell]
            elif PP.intersects(cell): pcs = _pieces(cell.intersection(poly))
            else: continue
            for pc in pcs:
                for t in _tris(pc):
                    a = [vert(*q[:2]) for q in t]; s = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0])
                    a = a if s < 0 else [a[0], a[2], a[1]]; m.i += a
                    if skirt:
                        for p, q in ((a[0], a[1]), (a[1], a[2]), (a[2], a[0])): edges[(q, p)] = 0 if edges.pop((p, q), None) is not None else edges.pop((q, p), None) or 1
    for (q, p), v in edges.items():
        if v and p != q: k = len(m.p); m.p += [m.p[p], m.p[q], m.p[q] - V(0, skirt, 0), m.p[p] - V(0, skirt, 0)]; m.c += [m.c[p], m.c[q], m.c[q], m.c[p]]; m.i += [k, k + 2, k + 1, k, k + 3, k + 2]
ZONES = []                                                                    # [이름, 다각형, 높이 함수, 색 함수, 옆면 색, 칸 크기, 그리기, 갓돌] — 앞에 넣은 것이 위
def zone(name, poly, hf, cf, wall=None, step=2.0, draw=True, cap=False):
    hf_ = hf if callable(hf) else (lambda x, z, h=hf: h); cf_ = cf if callable(cf) else (lambda x, z, c=cf: c); ZONES.append([name, poly.buffer(0), hf_, cf_, wall, step, draw, cap])
_PZ = {}
def GY(x, z):
    """그 자리에서 (지금까지 넣은 것 가운데) 맨 위 바닥의 높이."""
    q = Point(x, z)
    for z_ in ZONES:
        k = id(z_)
        if k not in _PZ: _PZ[k] = (prep(z_[1]), z_[1].bounds)
        b = _PZ[k][1]
        if b[0] <= x <= b[2] and b[1] <= z <= b[3] and _PZ[k][0].contains(q): return z_[2](x, z)
    return N(x, z)
def soft(c, c2, k=1.0): return lambda x, z: mix(c, c2, soft_t(x, z, k))
def road(P, w): return LineString(P).buffer(w / 2, cap_style=2, join_style=1)
def forest_c(x, z):
    """숲 바닥: 풀과 마른 잎이 얼룩덜룩."""
    t = float(np.clip(soft_t(x, z, .55) * 1.5 - .3, 0, 1)); return mix(mix(E["grass"], E["grass2"], soft_t(x + 50, z, .3)), mix(E["leaf"], E["leaf2"], soft_t(x, z + 30, .9)), t * .85)
def lawn_c(x, z): return mix(mix(E["grass"], E["grass2"], soft_t(x, z, .5)), E["grass3"], .6 * soft_t(x + 70, z, .22))

def stairs(m, F, u0, u1, v_top, y_top, y_bot, run, col=None, cheeks=True, name="stair", land=(), rough=False, rail=None):
    """F 자리에서 v_top(위 끝)부터 앞(+v)으로 내려가는 돌계단. 돌려주는 값: 아래 끝 v."""
    n = max(2, int(math.ceil((y_top - y_bot) / .176))); r = (y_top - y_bot) / n; t = Mesh(); v = v_top; tops = [(v_top, y_top)]
    for k in range(n):
        y = y_top - r * (k + 1); d = run + (1.5 if k in land else 0)
        if k < n - 1:
            lo_ = min(y - 2.0, y_bot - 1.2, *(N(*F(u_, v_)) - 1.5 for u_ in (u0, u1) for v_ in (v, v + d))); e_ = .31
            box(t, u0 - e_, u1 + e_, lo_, y - .14, v, v + d, C["stone2"] if not rough else E["fort"])
            if rough:                                                          # 막돌 계단: 디딤돌 두세 장을 어긋나게
                q = np.linspace(u0, u1, 3 + k % 2); q[1:-1] += np.array([R.u(-.25, .25) for _ in q[1:-1]])
                for a, b in zip(q, q[1:]): box(t, a + .012, b - .012, y - .17, y, v, v + d, R.pick(STONES))
            else: box(t, u0, u1, y - .16, y, v, v + d, col or (E["step"] if k % 2 else E["step2"]))
        v += d if k < n - 1 else 0; tops.append((v, y))
    if cheeks:
        for u in (u0 - .17, u1 + .17):
            K_ = [tops[0]] + [q_ for i_ in range(1, len(tops) - 1) for q_ in ([tops[i_], tops[i_ + 1]] if abs((tops[i_ + 1][0] - tops[i_][0]) - run) > .3 else [])] + [tops[-1]]
            for a, b in zip(K_, K_[1:]):
                if b[0] - a[0] > 1e-6: t.beam(V(u, a[1] - .02, a[0] - .02), V(u, b[1] - .02 + (r if b is K_[-1] else 0), b[0] + .02), .34, .62, C["stone"])
    if rail:
        for u in rail:
            a, b = tops[0], tops[-1]; L = b[0] - a[0]; q = max(2, int(L / 1.8)); pts = [V(u, float(np.interp(a[0] + L * i / q, [p[0] for p in tops], [p[1] for p in tops])), a[0] + L * i / q) for i in range(q + 1)]
            for p in pts: t.beam(p, p + V(0, .95, 0), .07, .07, E["log"])
            for p, q_ in zip(pts, pts[1:]): t.beam(p + V(0, .95, 0), q_ + V(0, .95, 0), .08, .08, E["log2"]); t.beam(p + V(0, .5, 0), q_ + V(0, .5, 0), .05, .05, E["log"])
    put(m, t, F.x, 0, F.z, F.a); zone(name, F.rect(u0 - .3, u1 + .3, v_top, v + .02), lambda x, z: float(np.interp(F.inv(x, z)[1], [p[0] for p in tops], [p[1] for p in tops])) - .75, E["soil"], None, 2.0, False)
    return v

# ── 소품 ──
def person(F, u, v, y, look=0.0, **kw): x, z = F(u, v); crowd_person(DT, x, z, F.yaw() + look - math.pi / 2, R, y=y, **kw)
def sign(t, F, u, y, v, w, h, look=0.0, s=None, **kw): x, z = F(u, v); d = {"t": t, "at": sp(x, y, z), "yaw": round(F.yaw() + look, 4), "w": w, "h": h, "bg": "#f1ead6", "fg": "#2a2a2a"}; (d.update(s=s) if s else None); d.update(kw); SIGNS.append(d)
def info_board(F, u, v, t, s, look=0.0, w=1.5, h=.95, y=None):
    """나무 안내판: 두 다리와 작은 지붕."""
    x, z = F(u, v); g = GY(x, z) if y is None else y; G = Fr(x, z, F.deg - math.degrees(look)); q = Mesh(); lo = min(GY(*G(-w * .4, 0)), GY(*G(w * .4, 0)), g) - .3
    for a in (-w / 2 - .04, w / 2 + .04): box(q, a - .06, a + .06, lo - g, 1.02 + h, -.06, .06, E["log"])
    bbox(q, -w / 2, w / 2, .78, .82 + h, -.04, .03, M("#5b4636", "plain")); [Q(q, V(-w / 2 - .22, .98 + h, s_ * .24), V(w / 2 + .22, .98 + h, s_ * .24), V(w / 2 + .22, 1.12 + h, 0), V(-w / 2 - .22, 1.12 + h, 0), C["tile2"], (0, 1, s_ * .3)) for s_ in (-1, 1)]; bbox(q, -w / 2 - .2, w / 2 + .2, .94 + h, .99 + h, -.22, .22, E["log2"])
    put(W, q, x, g, z, G.a); sign(t, G, 0, g + .80 + h / 2, .05, w - .04, h - .06, 0.0, s, bg="#f4efe2", fg="#4a3324", edge="#8a6a4a")
def named(t, F, u, y, v, w, h, look=0.0, bg="#1e2226", fg="#f3efe4", edge="#c9a24a"): sign(t[::-1], F, u, y, v, w, h, look, None, bg=bg, fg=fg, edge=edge, brush=1)      # 옛 현판: 오른쪽부터 읽어요
def path_lamp(x, z):
    """길가의 나무 등: 한지 등갓."""
    y = GY(x, z); W.box((x, y - .3, z), (.13, 2.55, .13), E["log"]); W.box((x, y + 2.22, z), (.40, .46, .40), H_("#fff2b0")); W.box((x, y + 2.68, z), (.62, .09, .62), C["tile2"]); W.box((x, y + 2.16, z), (.46, .06, .46), E["log"])
    for a in (-.19, .19):
        for b in (-.19, .19): W.box((x + a, y + 2.2, z + b), (.045, .5, .045), E["log"])
    GLOW["lamp"].append(sp(x, y + 2.45, z))
def rock(m, x, z, r, y=None, c=None, sink=.15): ellipsoid(m, (x, (GY(x, z) if y is None else y) + r * .55 - r * sink * 2, z), (r, r * R.u(.6, .85), r * R.u(.7, 1.0)), R.u(0, 3), c if c is not None else R.pick(STONES), n=8, k=5)
def shrubs(F, us, v, y, r=.55, kind="shrub"):
    for u in us: x, z = F(u, v); bush_mark(W, x, (y if y is not None else GY(x, z)) - .04, z, r * R.u(.85, 1.15), kind)

# ── 네모뿔 지붕(사모지붕)도 hall 로 지을 수 있게 ──
_Roof = K.Roof
def _samo(L, D, ye, h, E=1.35, S=None, kind="paljak", lift=.55, q=None, **kw): return _Roof(L, D, ye, h, E=E, kind="ring", lift=lift, inner=(.17, .17)) if kind == "samo" else _Roof(L, D, ye, h, E=E, S=S, kind=kind, lift=lift, q=q, **kw)
class _Lite(_Roof):
    """멀리 있는 살림집 지붕: 기왓골을 조금 성기게 그려 가볍게."""
    def build(s, *a, **k): k.setdefault("seg", 3); return _Roof.build(s, *a, **k)
LITE_ = [False]
def _pick(L, D, ye, h, **k): r = _samo(L, D, ye, h, **k); r.__class__ = _Roof if L * D > 60 and not LITE_[0] else _Lite; return r
K.Roof = _pick
def finial(m, y, r=.24):
    """절병통: 네모뿔 지붕 꼭대기의 항아리 장식."""
    for r0, r1, a, b in ((.95, .8, -.12, .06), (.55, .85, .06, .22), (.85, 1.0, .22, .46), (1.0, .55, .46, .72), (.55, .7, .72, .84), (.7, .12, .84, 1.35)): m.cyl((0, 0), r * r0, r * r1, y + a, y + b, C["ridge"], seg=12, cap=False)

# ════════════ 다포 집(대웅전·약사전): 배흘림기둥, 층층이 내민 공포, 크게 휘어 오른 처마 ════════════
def column(m, x, z, r, y0, y1, col):
    """배흘림기둥: 아래에서 1/3 자리가 가장 굵고 위로 갈수록 가늘어요."""
    H = y1 - y0; prof = [(0, .92), (.18, .985), (.36, 1.0), (.58, .95), (.80, .87), (1.0, .78)]
    for (a, k0), (b, k1) in zip(prof, prof[1:]): m.cyl((x, z), r * k0, r * k1, y0 + H * a, y0 + H * b, col, seg=12, cap=False)
def lattice(m, F, a, b, c, d, o, col, step=.135, w=.017, flower=None):
    """빗살: 45도로 엇갈린 살대. flower 를 주면 만나는 곳마다 꽃잎 조각."""
    Wd, Hh = b - a, d - c; out = V(F.n[0], 0, F.n[1]) * (1 if o >= 0 else -1)
    for sg in (1, -1):
        k = -Hh
        while k < Wd:
            p0, p1 = max(0, k), min(Wd, k + Hh)
            if p1 - p0 > .03:
                f = (lambda t, k=k: t - k) if sg > 0 else (lambda t, k=k: Hh - (t - k)); lo, hi = lambda y: max(c, y), lambda y: min(d, y)
                Q(m, F.p(a + p0, lo(c + f(p0) - w), o), F.p(a + p1, lo(c + f(p1) - w), o), F.p(a + p1, hi(c + f(p1) + w), o), F.p(a + p0, hi(c + f(p0) + w), o), col, out)
            k += step
    if flower is not None:
        for i in range(1, int(Wd / step * 2)):
            for j in range(1, int(Hh / step * 2)):
                if (i + j) % 2 == 0: x, y = a + i * step / 2, c + j * step / 2; Q(m, *[F.p(x + dx, y + dy, o * 1.25) for dx, dy in ((-.03, 0), (0, -.03), (.03, 0), (0, .03))], flower, out)
def leafx(m, F, t0, t1, y0, y1, col=None, bar=None, paper=None, panel=None, flower=None, o=0.0):
    """빗살문 한 짝(안팎 두 면): 위는 빗살, 아래는 궁판."""
    col, bar, paper, panel = col or A_["door"], bar or A_["door2"], paper or A_["paper"], panel or A_["panel"]; f = .075; yp = y0 + (y1 - y0) * .27; F.bar(m, t0, t1, y0, y1, o - .022, o + .022, paper, True)
    for s in (1, -1):
        e = o + s * .026; nn = V(F.n[0], 0, F.n[1]) * s
        for a, b, c, d in ((t0, t0 + f, y0, y1), (t1 - f, t1, y0, y1), (t0 + f, t1 - f, y0, y0 + f), (t0 + f, t1 - f, y1 - f, y1), (t0 + f, t1 - f, yp, yp + f)): Q(m, F.p(a, c, e + s * .012), F.p(b, c, e + s * .012), F.p(b, d, e + s * .012), F.p(a, d, e + s * .012), col, nn)
        Q(m, F.p(t0 + f, y0 + f, e), F.p(t1 - f, y0 + f, e), F.p(t1 - f, yp, e), F.p(t0 + f, yp, e), panel, nn); G_ = Face(F.a, F.b, F.n * s); lattice(m, F, t0 + f, t1 - f, yp + f, y1 - f, e, bar, flower=flower if s > 0 else None) if o == 0 else lattice(m, G_, t0 + f, t1 - f, yp + f, y1 - f, s * e, bar, flower=None)
def bset(m, x, z, n, y0, tiers, rise=.235, out=.33, scale=1.0, side=1.0, corner=False):
    """공포 한 짝: 주두, 앞으로 내민 살미(끝이 위로 휜 혀 모양), 가로 첨차와 작은 받침(소로)."""
    n = np.array([n[0], 0, n[1]], float); n /= np.linalg.norm(n); t = np.array([-n[2], 0, n[0]]); P = V(x, y0, z); k = scale
    m.box((x, y0, z), (.36 * k, .15, .36 * k), A_["green"])
    for i in range(tiers):
        y = .15 + i * rise; e = out * (i + 1) + .10; a, b = P + V(0, y + .085, 0) - n * .25, P + V(0, y + .085, 0) + n * e; m.beam(a, b, .125 * k, .17, A_["green"] if i % 2 == 0 else A_["green2"])
        tip = b + n * .24 + V(0, .15 if i < tiers - 1 else -.15, 0); w = t * .06 * k; w2 = t * .03 * k; hi, lo = V(0, .085, 0), V(0, -.085, 0)
        for s in (-1, 1): q = [b + w * s + hi, b + w * s + lo, tip + w2 * s]; nn = np.cross(q[1] - q[0], q[2] - q[0]); m.tri(*(q if np.dot(nn, t * s) > 0 else q[::-1]), A_["lt"])
        Q(m, b + w + hi, b - w + hi, tip - w2, tip + w2, A_["lt"], (0, 1, 0)); Q(m, b + w + lo, b - w + lo, tip - w2, tip + w2, A_["orange"], (0, -1, 0))
        if corner: continue
        for j in range(i + 1):                                                    # 첨차: 벽 줄과 내민 줄마다
            q = P + n * out * j + V(0, y + rise * .5 + .02, 0); L = (.34 + .13 * (i - j)) * side; m.beam(q - t * L, q + t * L, .10, .13, A_["teal"] if (i + j) % 2 else A_["green2"])
            for s in (-1, 0, 1): c = q + t * s * (L - .06) + V(0, .065, 0); m.box((c[0], c[1], c[2]), (.13, .07, .13), A_["beam"] if s else A_["orange"], yaw=-math.atan2(t[2], t[0]))
def nabu(m, p, d, top, hands=2):
    """네 귀퉁이의 나무 조각: 웅크리고 앉아 머리로 지붕을 이고 있는 단순한 나무 인형. p = 엉덩이 자리, d = 바라보는 쪽, top = 머리 꼭대기 높이."""
    d = np.array([d[0], 0, d[1]], float); d /= np.linalg.norm(d); s = np.array([-d[2], 0, d[0]]); yaw = -math.atan2(d[2], d[0]); p = np.asarray(p, float); k = (top - p[1]) / .66; T, T2, BL, WH = M("#a5604a", "hwood"), M("#8f4f3c", "hwood"), M("#3f5f80", "plain"), M("#eee8da", "plain")
    e = lambda c, r, col, n=10, q=7: ellipsoid(m, tuple(c), tuple(np.array(r) * k), yaw, col, n=n, k=q)
    U = lambda f, h, r=0.0: p + (d * f + s * r) * k + V(0, h * k, 0)
    e(U(-.02, .20), (.155, .17, .17), T); e(U(.0, .115), (.17, .055, .182), BL); e(U(.045, .50), (.125, .125, .125), T, 12, 8)                    # 몸통, 허리띠, 머리
    for r in (-1, 1):
        e(U(.155, .51, r * .05), (.022, .028, .028), WH, 6, 5); e(U(.174, .51, r * .05), (.012, .014, .014), C["black"], 5, 4); e(U(.03, .50, r * .125), (.03, .045, .025), T2, 6, 5)       # 눈, 귀
        kn, hp, ft = U(.21, .24, r * .15), U(.0, .09, r * .10), U(.17, .015, r * .12); m.beam(hp, kn, .10 * k, .10 * k, T); m.beam(kn, ft, .085 * k, .085 * k, T); e(U(.20, .02, r * .12), (.07, .028, .04), T2, 7, 4)      # 접은 다리
        sh = U(.0, .34, r * .15); el, ha = (U(.06, .42, r * .26), U(.06, .63, r * .17)) if r > 0 or hands == 2 else (U(.10, .24, r * .23), U(.20, .30, r * .15))
        m.beam(sh, el, .072 * k, .072 * k, T); m.beam(el, ha, .062 * k, .062 * k, T); e(ha, (.042, .036, .042), T2, 7, 5)
    Q(m, U(.158, .438, -.045), U(.158, .438, .045), U(.168, .460, .05), U(.168, .460, -.05), WH, d); c = U(.045, .615); m.box((c[0], c[1], c[2]), (.20 * k, .05 * k, .20 * k), A_["green"], yaw=yaw)              # 웃는 입, 머리 위 받침
def chime(m, p):
    """풍경: 처마 끝에 달린 작은 종과 물고기."""
    x, y, z = p; m.beam(V(x, y, z), V(x, y - .16, z), .012, .012, C["iron"]); m.cyl((x, z), .075, .05, y - .32, y - .16, M("#6f7a5c", "plain"), seg=8); m.beam(V(x, y - .32, z), V(x, y - .44, z), .01, .01, C["iron"]); [Q(m, V(x - .08, y - .49, z), V(x + .08, y - .53, z), V(x + .08, y - .43, z), V(x - .08, y - .47, z), GOLD2, (0, 0, s)) for s in (-1, 1)]

def dapo_hall(m, xs, zs, Hc, front, sides, back, nf, ns, nb, tiers, ex, rh, q, lift, r=.2, scale=1.0, E_=2.6, roof_step=.34, nab=False, pyeong=True):
    """front: 앞 칸을 그리는 함수들, sides·back: 칸마다 벽 종류. nf·ns·nb: 칸마다 사이 공포 수. 돌려주는 값: (지붕, 기둥 위 높이, 공포 위 높이)."""
    L, D = xs[-1] - xs[0], zs[-1] - zs[0]; yt = Hc; rise = .235; pal = dict(frame=A_["door"], bar=A_["door2"], paper=A_["paper"], beam=A_["red"], wall=A_["wall"], panel=A_["panel"], panel2=A_["red2"], plank=A_["red2"], style="tti", leafmax=.62)
    for x in xs:
        for z in zs:
            if x not in (xs[0], xs[-1]) and z not in (zs[0], zs[-1]): continue
            ellipsoid(m, (x, .02, z), (r * 2.0, .11, r * 1.8), R.u(0, 3), R.pick(STONES), n=9, k=4); column(m, x, z, r, .06, yt, A_["red"])
    for i in range(len(xs) - 1):
        front[i](m, Face((xs[i], zs[-1]), (xs[i + 1], zs[-1]), (0, 1)), yt - .44); bay(m, Face((xs[i + 1], zs[0]), (xs[i], zs[0]), (0, -1)), .10, yt - .44, back[len(xs) - 2 - i], pal, r=r)
    for j in range(len(zs) - 1):
        bay(m, Face((xs[0], zs[j]), (xs[0], zs[j + 1]), (-1, 0)), .10, yt - .44, sides[j], pal, r=r); bay(m, Face((xs[-1], zs[j + 1]), (xs[-1], zs[j]), (1, 0)), .10, yt - .44, sides[j], pal, r=r)
    yb = yt + .17; yk = yb + .15 + tiers * rise
    for (a, b, K_, n, cnt) in (((xs[0], zs[-1]), (xs[-1], zs[-1]), xs, (0, 1), nf), ((xs[0], zs[0]), (xs[-1], zs[0]), xs, (0, -1), nb), ((xs[0], zs[0]), (xs[0], zs[-1]), zs, (-1, 0), ns), ((xs[-1], zs[0]), (xs[-1], zs[-1]), zs, (1, 0), ns)):
        A, Bb = V(a[0], 0, a[1]), V(b[0], 0, b[1]); nn = V(n[0], 0, n[1]); d = (Bb - A) / np.linalg.norm(Bb - A); at = lambda u, y, o: (V(u, y, a[1]) if n[0] == 0 else V(a[0], y, u)) + nn * o
        m.beam(A + V(0, yt - .27, 0) - d * .34, Bb + V(0, yt - .27, 0) + d * .34, .22, .32, A_["beam"]); m.beam(A + V(0, yt + .04, 0) - d * (.42 if pyeong else .34), Bb + V(0, yt + .04, 0) + d * (.42 if pyeong else .34), .40 if pyeong else .20, .15, A_["beam2"] if pyeong else A_["beam"])                       # 창방, 평방
        for k0, k1 in zip(K_, K_[1:]):                                                                                                                         # 바랜 단청 무늬(머리초)
            w = k1 - k0
            for f0, f1, col in ((.09, .17, A_["orange"]), (.17, .20, A_["cream"]), (.20, .27, A_["blue"]), (.83, .91, A_["orange"]), (.80, .83, A_["cream"]), (.73, .80, A_["blue"]), (.36, .64, A_["green2"])): u0, u1 = k0 + w * f0, k0 + w * f1; Q(m, at(u0, yt - .40, .122), at(u1, yt - .40, .122), at(u1, yt - .14, .122), at(u0, yt - .14, .122), col, nn)
        U = []
        for i, (k0, k1) in enumerate(zip(K_, K_[1:])): U += [k0] + [k0 + (k1 - k0) * (j + 1) / (cnt[i] + 1) for j in range(cnt[i])]
        U.append(K_[-1])
        for u in U: bset(m, *((u, a[1]) if n[0] == 0 else (a[0], u)), n, yb, tiers, rise, .33 * scale, scale, .72 if u in (K_[0], K_[-1]) else 1.0)
        for u0, u1 in zip(U, U[1:]):                                                                                    # 공포 사이 벽(포벽)
            Q(m, at(u0, yb - .02, .0), at(u1, yb - .02, .0), at(u1, yk + .34, .0), at(u0, yk + .34, .0), A_["board"], nn); c = (u0 + u1) / 2; w = min((u1 - u0) * .17, .2)
            Q(m, at(c - w, yb + .20, .012), at(c, yb + .12, .012), at(c + w, yb + .20, .012), at(c, yb + .30, .012), A_["orange"], nn); Q(m, at(c - w * .8, yb + .36, .012), at(c, yb + .30, .012), at(c + w * .8, yb + .36, .012), at(c, yb + .50, .012), A_["green"], nn)
            if not sum(cnt): q_ = at(c, yb, .02); m.box((q_[0], q_[1], q_[2]), (.34, .3, .12) if n[0] == 0 else (.12, .3, .34), A_["teal"])
        o = .33 * scale * tiers; a0, b0 = A + nn * o - d * o, Bb + nn * o + d * o; m.beam(a0 + V(0, yk + .10, 0), b0 + V(0, yk + .10, 0), .17, .17, A_["beam"]); m.beam(A + V(0, yk + .28, 0), Bb + V(0, yk + .28, 0), .2, .2, A_["beam2"])        # 외목도리
    ye = yk - .06; RF = _Roof(L, D, ye, rh, E=E_, S=ex, kind="paljak", lift=lift, q=q); cx, cz = (xs[0] + xs[-1]) / 2, (zs[0] + zs[-1]) / 2
    T = Mesh(); RF.build(T, rafter=A_["green"], rafter_end=A_["lt"], board=A_["board"], step=roof_step, fly=True, col=(A_["tile"], A_["pan"], A_["ridge"]), gable=A_["red"], dan=True, seg=5 if nab else 4); put(m, T, cx, 0, cz, 0)
    Q(m, V(xs[0], yk + .3, zs[0]), V(xs[-1], yk + .3, zs[0]), V(xs[-1], yk + .3, zs[-1]), V(xs[0], yk + .3, zs[-1]), A_["green"], (0, -1, 0))                                            # 천장
    for sx in (-1, 1):
        for sz in (-1, 1):
            dg = np.array([sx, sz]) / math.sqrt(2); G3 = V(dg[0], 0, dg[1]); bset(m, cx + sx * L / 2, cz + sz * D / 2, dg, yb, tiers - (1 if nab else 0), rise, .47 * scale, scale, corner=True)
            pt = lambda s_, dn: V(cx + sx * (L / 2 + s_), RF.y(sx * (L / 2 + s_), sz * (D / 2 + s_)) - dn, cz + sz * (D / 2 + s_)); lim = min(E_, ex) - .10; P = [pt(s_, .40) for s_ in np.linspace(-.35, lim, 7)]
            for p0, p1 in zip(P, P[1:]): m.beam(p0, p1, .24, .27, A_["beam"])                                                                                    # 추녀
            m.box((P[-1][0], P[-1][1] - .14, P[-1][2]), (.27, .30, .27), A_["orange"], yaw=-math.atan2(dg[1], dg[0])); chime(m, P[-1] - V(0, .16, 0) + G3 * .05)
            if nab:                                                                                                                              # 외목도리가 만나는 모서리 바깥, 추녀 바로 밑
                f = pt(1.30, .53); pp = f - V(0, .84, 0); m.beam(V(pp[0], pp[1] - .07, pp[2]) - G3 * 1.7, V(pp[0], pp[1] - .07, pp[2]) + G3 * .36, .30, .14, A_["beam2"]); m.beam(V(pp[0], pp[1] - .07, pp[2]) + G3 * .34, V(pp[0], pp[1] + .06, pp[2]) + G3 * .58, .16, .10, A_["lt"]); nabu(m, pp, dg, f[1], 1 if (sx, sz) == (-1, 1) else 2)
    return RF, yt, yk

# ════════════ 문과 성벽 ════════════
def arch_block(m, W_, D, y0, H, w, hs, col, ring, u0=None, u1=None, ringw=.42, n=14, vault=None):
    """무지개문이 뚫린 돌 몸체. 자기 좌표: 가운데 u = 0, 앞뒤 v = ±D/2, 문 폭 w, 반원이 시작하는 높이 hs, 전체 높이 H."""
    u0 = -W_ / 2 if u0 is None else u0; u1 = W_ / 2 if u1 is None else u1; r = w / 2; A = [math.pi * k / n for k in range(n + 1)]; vault = vault or col
    for s in (1, -1):
        v = s * D / 2; o = (0, 0, s); us = [u0, -r, r, u1]
        Q(m, V(u0, y0, v), V(-r, y0, v), V(-r, H, v), V(u0, H, v), col, o); Q(m, V(r, y0, v), V(u1, y0, v), V(u1, H, v), V(r, H, v), col, o)
        for a, b in zip(A, A[1:]): p, q = (r * math.cos(a), hs + r * math.sin(a)), (r * math.cos(b), hs + r * math.sin(b)); Q(m, V(p[0], p[1], v), V(q[0], q[1], v), V(q[0], H, v), V(p[0], H, v), col, o)
        vo = v + s * .05; k_ = 11
        for i in range(k_):                                                    # 홍예석: 부챗살로 짠 돌
            a, b = math.pi * (i + .02) / k_, math.pi * (i + .98) / k_; pt = lambda a_, R_: V(R_ * math.cos(a_), hs + R_ * math.sin(a_), vo); c = ring[i % len(ring)] if isinstance(ring, list) else ring; e = r + ringw * (1 + .10 * (i % 2))
            Q(m, pt(a, r - .01), pt(b, r - .01), pt(b, e), pt(a, e), c, o); [Q(m, pt(a_, r - .01), pt(a_, e), pt(a_, e) - V(0, 0, s * .06), pt(a_, r - .01) - V(0, 0, s * .06), c, (math.sin(a_) * g_, -math.cos(a_) * g_, 0)) for a_, g_ in ((a, 1), (b, -1))]; Q(m, pt(a, e), pt(b, e), pt(b, e) - V(0, 0, s * .06), pt(a, e) - V(0, 0, s * .06), c, (math.cos(a), math.sin(a), 0))
        for sg in (-1, 1):
            for i in range(4): ya = y0 + (hs - y0) * i / 4; yb = y0 + (hs - y0) * (i + 1) / 4 - .02; e = ringw * (1 + .14 * (i % 2)); a, b = sorted((sg * (r - .01), sg * (r + e))); c = ring[(i * 2 + (sg > 0)) % len(ring)] if isinstance(ring, list) else ring; Q(m, V(a, ya, vo), V(b, ya, vo), V(b, yb, vo), V(a, yb, vo), c, o); Q(m, V(sg * (r + e), ya, vo), V(sg * (r + e), yb, vo), V(sg * (r + e), yb, vo - s * .06), V(sg * (r + e), ya, vo - s * .06), c, (sg, 0, 0))
    for sg in (-1, 1): Q(m, V(sg * r, y0, -D / 2), V(sg * r, y0, D / 2), V(sg * r, hs, D / 2), V(sg * r, hs, -D / 2), vault, (-sg, 0, 0))
    for a, b in zip(A, A[1:]): p, q = (r * math.cos(a), hs + r * math.sin(a)), (r * math.cos(b), hs + r * math.sin(b)); Q(m, V(p[0], p[1], -D / 2), V(p[0], p[1], D / 2), V(q[0], q[1], D / 2), V(q[0], q[1], -D / 2), vault, (-math.cos((a + b) / 2), -math.sin((a + b) / 2), 0))
    for u, sg in ((u0, -1), (u1, 1)): Q(m, V(u, y0, -D / 2), V(u, y0, D / 2), V(u, H, D / 2), V(u, H, -D / 2), col, (sg, 0, 0))
    Q(m, V(u0, H, -D / 2), V(u1, H, -D / 2), V(u1, H, D / 2), V(u0, H, D / 2), E["slab2"], (0, 1, 0))

def coping(m, pts, yf, out, w=.42, h=.17, step=(.45, .95), up=.06, cols=STONES):
    """담·축대 윗줄의 갓돌: 길이가 제각각인 돌을 나란히."""
    L = LineString(pts); s = 0.0
    while s < L.length - .2:
        e = min(L.length, s + R.u(*step)); a, b = np.array(L.interpolate(s).coords[0]), np.array(L.interpolate(e).coords[0]); d = b - a; l = np.linalg.norm(d)
        if l > .1: c = (a + b) / 2; m.box((c[0], yf(*c) + up - h, c[1]), (l - .03, h + R.u(-.02, .03), w * R.u(.85, 1.1)), R.pick(cols), yaw=-math.atan2(d[1], d[0]))
        s = e

NGO, NGI = 9.6, -6.6                                            # 남문 몸체의 북쪽 끝·남쪽 끝(u)
def nammun():
    """남문: 다듬은 돌 무지개문(높이 3.36 m, 폭 2.85 m)과 그 위의 문루 종해루."""
    g = Mesh(); y0 = -1.4; H = Y_NT - Y_NG; arch_block(g, 0, 6.0, y0, H, 2.85, 3.36 - 1.425, E["ash"], [E["ash2"], M("#c2bdb0", "stone"), M("#b2ada0", "stone")], u0=NGI, u1=NGO, vault=M("#a09b8f", "ashlar"))
    for k in range(1, 5):                                                       # 몸체 가로 줄눈 턱
        y = H * k / 5; [box(g, a, b, y - .02, y + .02, s * 3.0 - .03, s * 3.0 + .03, M("#8f8a7e", "stone")) for s in (-1, 1) for a, b in ((NGI, -1.85 if y < 3.4 else 0), (1.85 if y < 3.4 else 0, NGO))]
    for s, h in ((1, .95), (-1, .42)):                                          # 여장(앞 담)과 안쪽 낮은 턱
        us = np.arange(NGI, NGO + .01, 1.62)
        for a, b in zip(us, us[1:]):
            if s < 0 and a > 6.0: continue
            box(g, a + .015, b - .015, H, H + h, s * 3.0 - (.42 if s > 0 else 0), s * 3.0 + (0 if s > 0 else .42), E["ash"], R.pick(STONES))
            if s > 0: c = (a + b) / 2; box(g, c - .1, c + .1, H + .34, H + .58, 2.985, 3.006, C["black"])
    box(g, NGI, NGI + .42, H, H + .95, -3.0, 3.0, E["ash"], STONES[1]); box(g, NGO - .42, NGO, H, H + .95, -.4, 3.0, E["ash"], STONES[1])
    for sg in (-1, 1): q = Mesh(); box(q, -.05, .05, .06, 2.62, 0, 1.36, C["red2"]); [box(q, -.09, .09, y, y + .09, .02, 1.34, C["iron"]) for y in (.5, 1.2, 1.9)]; put(g, q, sg * 1.36, 0, -.6, sg * .10)     # 활짝 연 문짝
    put(W, g, NG.x, Y_NG, NG.z, NG.a)
    p = Mesh(); xs, zs = (-4.35, -1.55, 1.55, 4.35), (-2.1, 0, 2.1); hall(p, xs, zs, .30, 2.75, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", rh=2.7, E=1.35, base=.28, pr=.175, baseout=.42, steps=(), lift=.62, step=.34)
    for a, b in (((-4.35, 2.1), (4.35, 2.1)), ((-4.35, -2.1), (-4.35, 2.1)), ((4.35, 0), (4.35, 2.1)), ((-4.35, -2.1), (1.55, -2.1))):                  # 붉은 난간
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); n_ = int(L / .55); [p.beam(V(a[0], .3 + y, a[1]), V(b[0], .3 + y, b[1]), .07, t_, C["red"]) for y, t_ in ((.80, .09), (.42, .06), (.12, .09))]; [p.beam(V(*(lambda q: (q[0], .32, q[1]))(a + (b - a) * k / n_)), V(*(lambda q: (q[0], 1.08, q[1]))(a + (b - a) * k / n_)), .05, .05, C["red2"]) for k in range(1, n_)]
        for k in range(n_): c = a + (b - a) * (k + .5) / n_; p.box((c[0], .46, c[1]), (.30, .22, .035) if a[1] == b[1] else (.035, .22, .30), C["teal"])
    put(B, p, NG.x, Y_NT, NG.z, NG.a); TWODECK.append([NG.x, NG.z, 12.5]); named("宗海樓", NG, 0, Y_NT + 3.10, 2.42, 1.75, .62, bg="#6d3327", fg="#f3efe4", edge="#4a241c")
nammun()
def dongmun():
    """동문: 문루 없이 막돌 성벽에 벽돌로 테를 두른 작은 무지개문."""
    g = Mesh(); arch_block(g, 8.4, 4.2, -1.6, 4.5, 2.0, 1.75, E["fort"], [M("#9b6a50", "brick"), M("#8c5d46", "brick"), M("#a6755a", "brick")], ringw=.34, vault=M("#93806a", "rubble")); put(W, g, EG.x, Y_EG, EG.z, EG.a); TWODECK.append([EG.x, EG.z, 7.0])
    for s in (-1, 1): coping(W, [EG(-4.2, s * 1.95), EG(4.2, s * 1.95)], lambda x, z: Y_EG + 4.5, None, .5, .24)
dongmun()

def ring_path():
    """성벽이 지나는 줄: 남문 북쪽 → 동문 → 산등성이를 한 바퀴 → 남문 남쪽 (바깥쪽 = 진행 방향의 오른쪽)."""
    a = [tuple(q) for q in smooth_path([NG(NGO - 1.2, 0), NG(NGO + 3, 0), (195, 22), (207, 2), (214, -32), EG(-7, 0)], 50)] + [EG(-3.2, 0)]      # 문에 닿는 짧은 토막은 곧게 (곡선으로 이으면 선이 되돌아가 비탈이 통로를 막아요)
    b = [EG(3.2, 0)] + [tuple(q) for q in smooth_path([EG(7, 0), *RING, (158, 68), (170, 61), NG(NGI - 3, 0), NG(NGI + 1.2, 0)], 420)]; return a, b
def fort_wall(P, near_f):
    """막돌 성벽: 바깥은 곧은 돌담, 안쪽은 흙을 채운 비탈. near_f 안은 돌을 하나하나 얹어요."""
    L = LineString(P); s = 0.0; prev = None; Lm = L.length
    while s < Lm + 1e-6:
        q = np.array(L.interpolate(s).coords[0]); near = near_f.contains(Point(q)); step = 2.6 if near else 9.0; t0, t1 = np.array(L.interpolate(max(0, s - 1.5)).coords[0]), np.array(L.interpolate(min(Lm, s + 1.5)).coords[0]); d = (t1 - t0) / np.linalg.norm(t1 - t0); n = np.array([-d[1], d[0]])
        g = N(*q); h = 3.3 + .35 * math.sin(s * .05) + (.22 * math.sin(s * .9) if near else 0); top = g + h
        for (gx, gz, gy) in ((*NG(NGO, 0), Y_NT), (*NG(NGI, 0), Y_NT), (*EG(-4.2, 0), Y_EG + 4.4), (*EG(4.2, 0), Y_EG + 4.4)): w = 1 - float(sstep(1.0, 15.0, math.hypot(q[0] - gx, q[1] - gz))); top = top * (1 - w) + gy * w
        o0, o1, i1, i2 = q + n * 1.55, q + n * 1.25, q - n * 1.1, q - n * 4.4; cur = (V(o0[0], N(*(q + n * 1.8)) - .7, o0[1]), V(o1[0], top, o1[1]), V(i1[0], top, i1[1]), V(i2[0], N(*i2) - .05, i2[1]), near, n, mix(E["leaf"], E["grass3"], soft_t(*q, .6)), mix(E["grass"], E["leaf"], soft_t(*q, .5)), forest_c(*i2))
        if prev is not None:
            m = W if near and prev[4] else FAR; o = V(n[0], 0, n[1])
            Q(m, prev[0], cur[0], cur[1], prev[1], E["fort"] if int(s / 17) % 3 else E["fort2"], o); Qc(m, prev[1], cur[1], cur[2], prev[2], prev[6], cur[6], cur[6], prev[6], (0, 1, 0)); Qc(m, prev[2], cur[2], cur[3], prev[3], prev[7], cur[7], cur[8], prev[8], (0, 1, 0))
            if m is W:                                                               # 가까운 곳: 갓돌과 튀어나온 큰 돌
                c0, c1 = prev[1], cur[1]; coping(W, [(c0[0], c0[2]), (c1[0], c1[2])], lambda x, z, c0=c0, c1=c1: float(c0[1] + (c1[1] - c0[1]) * np.clip(np.hypot(x - c0[0], z - c0[2]) / max(.01, np.hypot(c1[0] - c0[0], c1[2] - c0[2])), 0, 1)), None, .48, .22, (.4, .85), .06)
                for _ in range(0):
                    a, b_ = R.u(0, 1), R.u(.08, .92); p = (prev[0] * (1 - a) + cur[0] * a) * (1 - b_) + (prev[1] * (1 - a) + cur[1] * a) * b_; W.box((p[0], p[1] - .15, p[2]), (R.u(.4, .85), R.u(.22, .42), .16), R.pick(STONES), yaw=-math.atan2(d[1], d[0]))
        if prev is None or s >= Lm:                                                 # 성문 옆 끝: 흙 비탈의 속이 비어 보이지 않게 세모꼴 돌 마구리로 막아요
            a_, b_ = cur[2], cur[3]; f_ = V(a_[0], N(a_[0], a_[2]) - .6, a_[2]); f2_ = V(b_[0], b_[1] - .5, b_[2])
            for T_ in ((a_, b_, f_), (b_, f2_, f_)): W.tri(*T_, E["fort"]); W.tri(T_[0], T_[2], T_[1], E["fort"])
        prev = cur
        if s >= Lm: break
        s = min(Lm, s + step)
NEARW = unary_union([Point(NG.x, NG.z).buffer(46), Point(EG.x, EG.z).buffer(36), LineString([(195, 22), (214, -32)]).buffer(8)]); RA, RB = ring_path(); fort_wall(RA, NEARW); fort_wall(RB, NEARW)

# ════════════ 터 닦기 (앞에 넣은 것이 위) ════════════
Y_SGF = N(*SG(0, 13)) + .03; Y_MN = N(*MN(0, 6.6)) + .16; Y_DW, Y_TS, Y_YO, Y_WC, Y_JM, Y_CP, Y_MS = 15.6, 15.0, 21.6, 15.05, 22.3, 36.6, 14.0
fl_dirt = soft(E["dirt"], E["dirt2"], .7)
NGi = NG.sub(0, 0, 180); stairs(W, NGi, -9.2, -7.3, 3.0, Y_NT, N(*NGi(-8.2, 11.6)) + .03, .32, name="ngstair", rough=True, rail=(-9.5, -7.0))
zone("hallP", DJ.rect(-7.1, 7.1, -6.3, 6.1), Y_HP, soft(E["slab"], E["slab2"], .8), E["fort"], 1.6, cap=True); vH = stairs(W, DJ, -1.55, 1.55, 6.1, Y_HP, Y_YD, .34, name="hstair")
vD0 = stairs(W, DR, -1.5, 1.5, -5.45, Y_YD, Y_UN, .325, name="dstairN"); zone("djunder", DR.rect(-7.8, 7.8, -2.25, 3.7), Y_UN, soft(E["slab2"], E["slab"], .9), E["fort"], 1.6, cap=True)
vD1 = stairs(W, DR, -3.3, 3.3, 3.7, Y_UN, N(*DR(0, 8.0)) + .03, .35, name="dstairS")
POND = Polygon([DJ(-27.5 + 5.4 * math.cos(a) * (1 + .12 * math.sin(a * 3)), 17.6 + 3.3 * math.sin(a) * (1 + .10 * math.cos(a * 2))) for a in np.linspace(0, 2 * math.pi, 29)[:-1]]); zone("pond", POND, Y_YD - .42, soft(E["pond"], M("#5d7a66", "plain"), .8), None, 1.6)
YARD = DJ.poly([(-21.5, -10.4), (36, -10.4), (36, 23.75), (-20.5, 23.75), (-35, 27.5), (-53, 25), (-57, 3), (-57, .4), (-21.5, .4)])
stairs(W, DJ, -34.8, -31.9, -5, Y_YT, Y_YD, .34, name="ystair"); stairs(W, SS, -4.0, -2.3, 4.4, Y_SS, Y_YT, .33, name="sstair", land=(14, 28), rough=True, cheeks=False, rail=(-4.25, -2.05))
zone("yard", YARD, Y_YD, fl_dirt, E["fort"], 2.0, cap=True); zone("ss", SS.rect(-5.2, 5.2, -3.8, 4.4), Y_SS, fl_dirt, E["fort"], 1.8, cap=True)
YTP = DJ.poly([(-21.8, -28), (-21.8, -5), (-56.5, -5), (-56.5, -31), (-40, -29.5)]); zone("yt", YTP, Y_YT, fl_dirt, E["fort"], 2.0, cap=True)
zone("bank", DJ.rect(-57, -21.5, -5, .4), lambda x, z: Y_YT - .35 - (DJ.inv(x, z)[1] + 5) / 5.4 * 2.2, lawn_c, E["fort"], 1.4)
vS = stairs(W, SG, -1.7, 1.7, 8.8, Y_SG, Y_SGF, .34, name="sgstair", rough=True); zone("sg", SG.rect(-14, 14, -8.4, 8.8), Y_SG, soft(E["grass3"], E["dirt2"], .9), E["fort"], 2.0, cap=True)
zone("cp", Fr(-120, 33, 8).rect(-12, 12, -8, 9), Y_CP, soft(E["grass3"], E["grass"], .8), E["fort"], 2.0, cap=True); CP = Fr(-120, 33, 8)
zone("mn", MN.rect(-5.4, 5.4, -4.4, 6.0), Y_MN, fl_dirt, E["fort"], 1.6, cap=True)
SW_ = Fr(23.5, 43.5, -8); vW = stairs(W, SW_, -1.4, 1.4, 0, N(23.5, 43.5) + .03, Y_DW, .34, name="dwstair"); zone("dw", DW.poly([(-13, -6), (9.5, -6), (9.5, 15.2), (6.0, 15.2), (6.0, 17.0), (-3.2, 17.0), (-3.2, 15.2), (-13, 15.2)]), Y_DW, fl_dirt, E["fort"], 2.0, cap=True)
stairs(W, JM, -1.3, 1.3, 8.5, Y_JM, N(*JM(0, 10.7)) + .03, .34, name="jmstair", rough=True, cheeks=False); zone("ts", TS.rect(-9.5, 9.5, -4.5, 7), Y_TS, fl_dirt, E["fort"], 2.0); zone("yo", YO.rect(-9.5, 9.5, -5, 7), Y_YO, fl_dirt, E["fort"], 2.0); zone("wc", WC.rect(-6, 6, -4, 5.5), Y_WC, fl_dirt, E["fort"], 2.0); zone("jm", JM.rect(-11, 11, -5, 8.5), Y_JM, fl_dirt, E["fort"], 2.0)
zone("msf", MS.rect(-5.5, 5.5, -4.5, 4.5), Y_MS, E["slab"], M("#b9b8b2", "panel"), 2.0); zone("msrim", MS.rect(-8.4, 8.4, -7.4, 7.4), lambda x, z: N(MS.x, MS.z) + .35, lawn_c, E["fort"], 2.0, cap=True)
NP = lambda x, z: N(x, z) + .03
rnd_ = lambda g, r=1.4: g.buffer(-.6).buffer(.6 + r).buffer(-r)
PLAZA = DR.poly([(-17, 7.0), (-9, 5.6), (9, 5.6), (21, 8), (27, 13), (22, 19.5), (4, 20.5), (-14, 22), (-26, 18)]); GKO = [(92.5, 45.5), (71, 18.6)]
P_SP, P_EP = road(SP, 5.0), road(EP, 4.0); P_GP, P_WP = road(GP, 2.6), road(WP, 2.4)
P_X = unary_union([road([MN(0, 5.6), MN(-1.0, 11), (173, -68)], 2.6), road([(66, 31), (70, 22.5)], 2.6), road([(94, 34.5), (93, 41.5)], 2.6), road([SG(0, 11.4), SG(0, 20)], 5.0), SG.rect(-6, 6, vS - .1, 20.4), road([(TS(0, 6.8)), (55, 32)], 2.4), road([DJ(-50, -9.0), (-57, 4.0), (-62, 3.0)], 3.0), road([JM(0, 11.9), DJ(-55, 16), DJ(-52, 15)], 2.6), road([YO(0, 6.9), (52, -20), (60, -3)], 2.6), road([WC(0, 5.4), (131, -56), (130, -60)], 2.0), road([(-118, 9), CP(2, -7.9)], 2.2)])
Y_YJ = max(float(NP(*YJ(u, v))) for u in (-2.7, 0, 2.7) for v in (-2.7, 0, 2.7)) + .02; zone("yj", YJ.rect(-2.75, 2.75, -2.75, 2.75), Y_YJ, soft(E["slab"], E["slab2"], .7), E["fort"], 2.0, cap=True)      # 윤장대 자리: 비탈진 박석에 기단이 비스듬히 묻히지 않게 평평한 단
zone("plaza", unary_union([PLAZA, SW_.rect(-2.4, 2.4, -6, 0), Fr(YJ.x, YJ.z, YJ.deg).rect(-6, 6, -5, 6)]), NP, soft(E["slab"], E["slab2"], .7), None, 2.0); zone("paths", rnd_(unary_union([P_SP, P_EP, P_X])), NP, soft(E["path"], E["path2"], .7), None, 2.0); zone("gpath", unary_union([P_GP, P_WP]), NP, soft(mix(E["path"], E["leaf"], .35), E["path2"], .9), None, 1.6)
zone("ngin", unary_union([rnd_(NG.rect(-4, 11.5, -13, 0), 2.0), NG.rect(-3, 3, -4, 4), NG.poly([(-7, 3), (9, 3), (10.5, 14), (9, 27), (3, 33), (-6, 32), (-9.5, 22), (-8.5, 10)]).buffer(1.5)]), NP, soft(E["path"], E["path2"], .7), None, 2.0)
FLATS = unary_union([z_[1] for z_ in ZONES if z_[0] in ("yard", "yt", "ss", "sg", "cp", "mn", "dw", "ts", "yo", "wc", "jm", "bank", "djunder", "msrim")])
zone("rim", FLATS.buffer(1.1, join_style=2).difference(FLATS), N, forest_c, E["fort2"], 1.6)
LIM = sbox(-465, -285, 415, 335); CLOSE = unary_union([g_.buffer(58) for g_ in (P_SP, P_EP, P_GP, P_WP, FLATS)] + [LineString(RA).buffer(16), LineString(RB).buffer(16)]).simplify(1.5)
zone("rest", LIM.intersection(CLOSE), N, forest_c, None, 5.0); zone("rest2", LIM, lambda x, z: N(x, z) - .05, forest_c, None, 15.0)                                 # 숲 지붕에 가려지는 먼 비탈은 성기게

# ════════════ 대웅전 ════════════
def verse_board(m, u, v, y0, h=2.0, w=.27):
    """기둥의 주련: 흰 판에 붓 자국 느낌의 획(실제 글자가 아니에요)."""
    box(m, u - w / 2 - .02, u + w / 2 + .02, y0 - .02, y0 + h + .02, v, v + .035, A_["door2"]); box(m, u - w / 2, u + w / 2, y0, y0 + h, v + .03, v + .045, M("#dcdad2", "plain")); ink = M("#23221f", "plain")
    for k in range(7):
        c = y0 + h * (k + .5) / 7
        k0 = w / .27
        for q in range(8): x, y, a, l = u + R.u(-.045, .045) * k0, c + (-.075 + .15 * ((q * 3) % 8) / 7) * h / 2.0, R.pick([0, .1, 1.57, 1.5, .8, -.8]), R.u(.045, .10) * k0; dx, dy = l * math.cos(a), l * math.sin(a); t_ = R.u(.005, .010); nx, ny = -math.sin(a) * t_, math.cos(a) * t_; Q(m, V(x - dx / 2 + nx, y - dy / 2 + ny, v + .05), V(x + dx / 2 + nx, y + dy / 2 + ny, v + .05), V(x + dx / 2 - nx, y + dy / 2 - ny, v + .05), V(x - dx / 2 - nx, y - dy / 2 - ny, v + .05), ink, (0, 0, 1))
def d_open(m, F, y1, flower=A_["lt"], wd=.60):
    """활짝 연 칸: 문짝을 바깥으로 젖혀 두었어요."""
    a, b = .17, F.w - .17; F.bar(m, a, b, .10, .24, -.08, .08, A_["red"], True); F.bar(m, a, b, y1 - .16, y1, -.08, .08, A_["red"], True)
    for t, s in ((a + .05, 1), (b - .05, -1)):
        p, q = F.p(t, 0, .06), F.p(t, 0, .06 + wd); f = Face((p[0], p[2]), (q[0], q[2]), (F.d[0] * s, F.d[1] * s)); leafx(m, f, 0, wd, .26, y1 - .18, flower=flower)
def d_shut(m, F, y1, n=4, flower=A_["lt"]):
    a, b = .17, F.w - .17; F.bar(m, a, b, .10, .24, -.08, .08, A_["red"], True); F.bar(m, a, b, y1 - .16, y1, -.08, .08, A_["red"], True)
    for k in range(n): leafx(m, F, a + (b - a) * k / n + .008, a + (b - a) * (k + 1) / n - .008, .26, y1 - .18, flower=flower)
def buddha(m, u, v, y, k=1.0, col=GOLD, dark=GOLD2):
    """연꽃 자리에 앉은 불상: 얼굴을 자세히 그리지 않은 단순하고 공손한 모습."""
    e = lambda x, h, w, r, c, n=14, q=9: ellipsoid(m, (u + x * k, y + h * k, v + w * k), tuple(np.array(r) * k), 0.0, c, n=n, k=q)
    m.cyl((u, v), .50 * k, .58 * k, y, y + .10 * k, M("#7c3a30", "plain"), seg=16); m.cyl((u, v), .42 * k, .56 * k, y + .10 * k, y + .26 * k, M("#b5705c", "plain"), seg=16)
    for i in range(12): a = i * math.pi / 6; ellipsoid(m, (u + .50 * k * math.cos(a), y + .20 * k, v + .50 * k * math.sin(a)), (.11 * k, .10 * k, .13 * k), -a, M("#c4826c", "plain"), n=7, k=5)
    y += .26 * k; e(0, .11, .02, (.50, .13, .36), col); e(0, .40, -.04, (.25, .34, .19), col); e(0, .60, -.05, (.31, .14, .17), col)
    for s in (-1, 1): m.beam(V(u + s * .29 * k, y + .60 * k, v - .04 * k), V(u + s * .34 * k, y + .32 * k, v + .06 * k), .13 * k, .13 * k, col); m.beam(V(u + s * .34 * k, y + .32 * k, v + .06 * k), V(u + s * .08 * k, y + .24 * k, v + .24 * k), .11 * k, .11 * k, dark)
    m.cyl((u, v - .03 * k), .075 * k, .07 * k, y + .70 * k, y + .80 * k, col, seg=10); e(0, .92, -.02, (.135, .165, .145), col); e(0, .99, -.045, (.142, .125, .140), M("#33414c", "plain")); e(0, 1.10, -.05, (.06, .055, .06), M("#33414c", "plain"), 8, 6); [e(s * .137, .90, -.03, (.018, .07, .03), col, 6, 5) for s in (-1, 1)]
def hall_inside():
    """대웅전 안: 수미단(불단), 세 불상, 丁자 모양 닫집, 뒤 그림, 촛불과 방석."""
    m = Mesh(); RD, GR, OC = M("#7c3a30", "plain"), M("#5d7a62", "plain"), M("#a8643f", "plain"); bbox(m, -4.1, 4.1, -.05, .12, -3.7, 3.7, M("#86603f", "hwood"))
    for a, b, c, col in ((.12, .30, 0, RD), (.30, .46, .06, GR), (.46, .98, .14, OC), (.98, 1.12, .06, GR), (1.12, 1.26, -.02, RD)): box(m, -3.3 + c, 3.3 - c, a, b, -3.2, -1.55 - c, col)
    for i in range(9):                                                              # 불단 앞면의 꽃 조각
        u = -2.8 + i * .7; F = Face((-3.2, -1.69), (3.2, -1.69), (0, 1)); F.rect(m, u + 3.2 - .28, u + 3.2 + .28, .50, .94, .012, [GR, RD, M("#4f6a7e", "plain")][i % 3]); [Q(m, *[F.p(u + 3.2 + r_ * math.cos(a + d_), .72 + r_ * math.sin(a + d_), .024) for r_, d_ in ((.03, 0), (.12, -.35), (.17, 0), (.12, .35))], [M("#c98a6e", "plain"), GOLD][i % 2], (0, 0, 1)) for a in np.arange(6) * math.pi / 3]
    for u, k in ((-2.0, .92), (0, 1.08), (2.0, .92)): buddha(m, u, -2.45, 1.26, k)
    F = Face((-3.3, -3.35), (3.3, -3.35), (0, 1)); F.bar(m, 0, 6.6, 1.1, 3.7, -.05, .0, RD); F.rect(m, .25, 6.35, 1.3, 3.5, .02, M("#4a5b50", "plain"))
    for u in (-2.0, 0, 2.0):                                                        # 뒤 그림: 둥근 빛 무늬
        for r_, c in ((.80, M("#8a4a38", "plain")), (.70, M("#5d7a62", "plain")), (.60, M("#9c6b3c", "plain"))): m.p += [F.p(u + 3.3, 2.45, .03 + .012 * (.9 - r_) * 8)] + [F.p(u + 3.3 + r_ * math.cos(a), 2.45 + r_ * math.sin(a), .03 + .012 * (.9 - r_) * 8) for a in np.linspace(0, 2 * math.pi, 21)]; n_ = len(m.p) - 22; m.c += [c] * 22; m.i += [q for i in range(1, 21) for q in (n_, n_ + i, n_ + i + 1)]
    for a, b, v0, v1, y0 in ((-3.2, 3.2, -3.2, -1.5, 3.02), (-1.15, 1.15, -1.5, -.75, 3.02)):                      # 닫집(丁자)
        bbox(m, a, b, y0, y0 + .14, v0, v1, RD, GR); bbox(m, a + .08, b - .08, y0 + .14, y0 + .50, v0 + .05, v1 - .06, GR); bbox(m, a - .14, b + .14, y0 + .50, y0 + .60, v0, v1 + .12, RD); n_ = int((b - a) / .24)
        for i in range(n_): u = a + (b - a) * (i + .5) / n_; m.beam(V(u, y0 + .20, v1 - .08), V(u, y0 + .46, v1 + .10), .08, .11, [OC, M("#93a07a", "plain")][i % 2]); m.box((u, y0 - .10, v1 - .05), (.10, .12, .05), [GOLD, M("#b5705c", "plain")][i % 2])
        for u in (a, b): m.cyl((u, v1 - .04), .05, .02, y0 - .38, y0 + .05, GOLD, seg=8)
    box(m, -1.5, 1.5, .12, .78, -1.0, -.45, RD, M("#8f5a3a", "hwood")); m.cyl((0, -.72), .12, .15, .78, .98, GOLD2, seg=12)                                               # 불전함 앞 상과 향로
    for s in (-1, 1): m.cyl((s * .7, -.72), .07, .05, .78, 1.02, GOLD2, seg=10); m.cyl((s * .7, -.72), .028, .028, 1.02, 1.28, M("#e8e4d8", "plain"), seg=8); m.cyl((s * 1.15, -.72), .10, .13, .78, .92, M("#e6e2d8", "plain"), seg=12); ellipsoid(m, (s * 1.15, .94, -.72), (.12, .07, .12), 0, M("#c4826c", "plain"), n=8, k=5)
    for i in range(4):
        for j in range(2): u, v = -1.9 + i * 1.27, .55 + j * 1.05; m.box((u, .12, v), (.62, .09, .62), M(["#7a6a58", "#6b5a4c"][(i + j) % 2], "stucco"))
    for u in (-2.2, 2.2): m.cyl((u, .4), .20, .24, 2.55, 2.95, M("#c98a6e", "plain"), seg=12); m.beam(V(u, 2.95, .4), V(u, 4.0, .4), .015, .015, C["black"])
    return m
def daeungjeon():
    g = Mesh(); w = 8.45 / 2; xs, zs = (-w, -w / 3, w / 3, w), (-3.8, -1.9, 1.9, 3.8)
    RF, yt, yk = dapo_hall(g, xs, zs, 3.02, (d_open, d_open, d_shut), ("wall", "wall", "door2"), ("wall", "door2", "wall"), (2, 2, 2), (1, 3, 1), (2, 2, 2), 3, 2.75, 3.85, 3.35, 1.18, r=.225, E_=2.62, nab=True)
    for u in xs: verse_board(g, u, 4.03, .72)
    plaque(g, Face((-1.4, 3.8), (1.4, 3.8), (0, 1)), 1.4, yt + .06, 2.1, .74, 1.40, M("#6f675a", "wood"), M("#7d7362", "wood"), .05); named("大雄寶殿", DJ, 0, Y_HP + yt + .43, 3.8 + 1.40 + .11, 1.96, .62, bg="#6f675a", fg="#c9b06a", edge="#7d7362")
    put(B, g, DJ.x, Y_HP, DJ.z, DJ.a); put(IN, hall_inside(), DJ.x, Y_HP, DJ.z, DJ.a)
    FENCES.append([*[round(q, 2) for q in DJ(-4.4, 3.92)], *[round(q, 2) for q in DJ(4.4, 3.92)], Y_HP - .2, Y_HP + 2.6])      # 법당 안은 문밖에서 들여다봐요
    WARM.append(sp(*(lambda p: (p[0], Y_HP + 2.2, p[1]))(DJ(0, .6)))); return RF
RF_DJ = daeungjeon()

# ════════════ 약사전 · 명부전 · 향로전 · 삼성각 ════════════
def yaksajeon():
    """약사전: 작고 낮은 보물 불전. 초록 문짝(칸마다 두 짝), 흰 주련, 앞의 넓은 돌계단."""
    g = Mesh(); w = 5.68 / 2; yb = .88; box(g, -w - 1.15, w + 1.15, -.5, yb, -3.1, 3.15, E["fort"], E["slab2"]); u_ = Mesh(); GN, GN2 = M("#5f7f62", "wood"), M("#4a6650", "hwood")
    def two(op):
        def f(m, F, y1):
            a, b = .17, F.w - .17; F.bar(m, a, b, .10, .24, -.08, .08, A_["red"], True); F.bar(m, a, b, y1 - .12, y1, -.08, .08, A_["red"], True)
            if op:
                for t, s in ((a + .05, 1), (b - .05, -1)): p, q = F.p(t, 0, .06), F.p(t, 0, .80); leafx(m, Face((p[0], p[2]), (q[0], q[2]), (F.d[0] * s, F.d[1] * s)), 0, .74, .26, y1 - .14, GN, GN2, panel=GN)
            else: [leafx(m, F, a + (b - a) * k / 2 + .008, a + (b - a) * (k + 1) / 2 - .008, .26, y1 - .14, GN, GN2, panel=GN) for k in range(2)]
        return f
    dapo_hall(u_, (-w, -w / 3, w / 3, w), (-2.05, 0, 2.05), 2.42, (two(False), two(True), two(False)), ("wall", "wall"), ("wall",) * 3, (1, 1, 1), (0, 0), (0, 0, 0), 2, 1.75, 2.45, 2.0, .80, r=.17, scale=.82, E_=1.72, roof_step=.30, pyeong=False)                  # 약사전은 평방 없이 창방만 있어요(한국민족문화대백과)
    for u in (-w, -w / 3, w / 3, w): verse_board(u_, u, 2.23, .62, 1.55, .21)
    bbox(u_, -2.7, 2.7, -.02, .12, -1.95, 1.95, M("#86603f", "hwood")); box(u_, -1.7, 1.7, .12, 1.0, -1.7, -.7, M("#7c3a30", "plain"), M("#5d7a62", "plain")); buddha(u_, 0, -1.25, 1.0, .86, M("#cfccc2", "stone"), M("#bdbab0", "stone"))
    n = len(g.p); g.p += [p + V(0, yb, 0) for p in u_.p]; g.c += u_.c; g.i += [n + k for k in u_.i]
    for k in range(4): box(g, -1.9, 1.9, -.4, yb * (4 - k) / 5, 3.15 + .33 * k, 3.15 + .33 * (k + 1), E["step"] if k % 2 else E["step2"])
    put(B, g, YK.x, Y_YT, YK.z, YK.a); FENCES.append([*[round(q, 2) for q in YK(-2.9, 2.2)], *[round(q, 2) for q in YK(2.9, 2.2)], Y_YT, Y_YT + 3.4]); WARM.append(sp(*(lambda p: (p[0], Y_YT + 2.4, p[1]))(YK(0, .8))))
    F = Face((-1, 2.05), (1, 2.05), (0, 1)); q = Mesh(); y = yb + 2.60; plaque(q, F, 1.0, y - .22, 1.15, .44, .34, C["black"], M("#5f8f7a", "plain"), .10); put(B, q, YK.x, Y_YT, YK.z, YK.a); named("藥師殿", YK, 0, Y_YT + y, 2.05 + .34 + .13, 1.05, .36, bg="#1e1d1b", fg="#d8c79a", edge="#2f7a64")
yaksajeon()
g = Mesh(); hall(g, (-4.2, -1.45, 1.45, 4.2), (-2.6, 0, 2.6), .80, 2.7, ("door4", "door4", "door4"), ("wallY",) * 3, ("wallY",) * 2, ("wallY",) * 2, "palace", rh=2.9, E=1.55, base=.70, bcol=E["fort"], pr=.18, steps=((0, 2.0),), lift=.72); put(B, g, MB.x, Y_YT, MB.z, MB.a)       # 명부전
g = Mesh(); hall(g, (-3.6, -1.25, 1.25, 3.6), (-2.1, 0, 2.1), .70, 2.5, ("door2", "door4", "door2"), ("wall",) * 3, ("wall",) * 2, ("wall",) * 2, "palace", rh=2.4, E=1.35, base=.60, bcol=E["fort"], pr=.16, steps=((0, 1.7),), lift=.6, brackets=False); put(B, g, HR.x, Y_YD, HR.z, HR.a)       # 향로전
g = Mesh(); hall(g, (-3.0, -1.05, 1.05, 3.0), (-1.7, 1.7), .55, 2.4, ("door2", "door4", "door2"), ("wallY",) * 3, ("wallY",), ("wallY",), "palace", rh=2.1, E=1.25, base=.45, bcol=E["fort"], pr=.15, steps=((0, 1.6),), lift=.55, brackets=False); put(B, g, SS.x, Y_SS, SS.z, SS.a)       # 삼성각

TWODECK += [[0, 0, 10.5], [YK.x, YK.z, 7.6], [MB.x, MB.z, 7.4], [HR.x, HR.z, 6.4], [SS.x, SS.z, 5.8]]                 # 처마 밑 계단과 기단: 발밑 턱과 머리 위 처마를 따로 재요

# ════════════ 대조루 ════════════
def daejoru():
    """대조루: 바깥(남쪽)에서는 2층 누각, 마당에서는 낮은 단층으로 보여요. 가운데 칸 밑으로 걸어 들어가요."""
    g = Mesh(); xs, zs = (-6.9, -4.25, -1.6, 1.6, 4.25, 6.9), (-2.7, 0, 2.7); y0 = Y_YD + 1.0
    hall(g, xs, zs, 0, 2.62, ("plank",) * 5, ("door4", "door4", "plank", "door4", "door4"), ("plank", "plank"), ("plank", "plank"), "palace", rh=3.25, E=1.55, base=0, pr=.17, floor=False, steps=(), lift=.80, step=.34)
    for a, b, v in ((-6.9, 6.9, 2.6), (-1.6, 1.6, -2.62)): box(g, a, b, .1, 2.25, v - .015, v + .015, C["red2"])                                                      # 널문 틈으로 하늘이 비치지 않게
    for u in (-6.82, 6.82): box(g, u - .015, u + .015, .1, 2.25, -2.6, 2.6, C["red2"])
    bbox(g, -7.25, 7.25, -.27, -.06, -3.05, 3.05, C["red2"], C["hwood_dk"]); bbox(g, -7.1, 7.1, -.06, .02, -2.9, 2.9, C["floor"])
    for u in np.arange(-6.9, 6.91, .92): g.beam(V(u, -.36, -2.95), V(u, -.36, 2.95), .12, .18, C["hwood_dk"])                                                  # 마루 밑 장선
    for v in zs: g.beam(V(-7.1, -.42, v), V(7.1, -.42, v), .22, .26, C["red"])
    for u in xs:
        for v in zs:
            lo = (Y_YD if v < -1 else Y_UN) - y0
            if v < 0 and abs(u) < 2: lo = Y_YD - y0
            if v > -1: g.cyl((u, v), .30, .24, lo - .05, lo + (.95 if v > 1 else .5), C["stone2"], seg=10); g.cyl((u, v), .19, .18, lo + (.95 if v > 1 else .5), -.30, C["red"], seg=10, cap=False)                      # 돌기둥 위 나무 기둥
            else: g.cyl((u, v), .26, .23, lo - .05, lo + .22, C["stone2"], seg=10); g.cyl((u, v), .17, .17, lo + .2, -.30, C["red"], seg=10, cap=False)
    a, b, n_ = (-7.0, 2.98), (7.0, 2.98), 26                                                                          # 앞쪽 쪽난간
    [g.beam(V(a[0], y, a[1]), V(b[0], y, b[1]), .07, .08, C["red"]) for y in (.62, .10)]; [g.beam(V(a[0] + (b[0] - a[0]) * k / n_, .1, a[1]), V(a[0] + (b[0] - a[0]) * k / n_, .62, a[1]), .05, .05, C["red2"]) for k in range(n_ + 1)]
    put(B, g, DR.x, y0, DR.z, DR.a); TWODECK.append([DR.x, DR.z, 9.5]); named("傳燈寺", DR, 0, y0 + 2.86, 3.06, 2.0, .68, bg="#20262a"); named("對潮樓", DR, 0, y0 + 2.48, -3.06, 1.9, .64, look=math.pi, bg="#20262a")
    q = Mesh()                                                                                                       # 마당 쪽 계단 구멍 둘레의 낮은 돌난간
    for s in (-1, 1): box(q, s * 1.98 - .13, s * 1.98 + .13, -.2, .72, -5.7, -2.95, C["stone2"], C["stone"])
    put(W, q, DR.x, Y_YD, DR.z, DR.a)
daejoru()
for u, v in ((-4.2, 1.2), (0, 1.2), (4.2, 1.2)): WARM.append(sp(*(lambda p: (p[0], Y_UN + 1.9, p[1]))(DR(u, v))))

# ════════════ 종루 · 철종각 ════════════
def bell_house(F, y, w, fy_, Hc, rh, base, E_=1.35):
    g = Mesh(); hall(g, (-w, w), (-w, w), fy_, Hc, ("open",), ("open",), ("open",), ("open",), "palace", roof="samo", rh=rh, E=E_, base=base, bcol=E["fort"], pr=.19, steps=((0, 1.7),), lift=.72, step=.32, baseout=.75); ye = fy_ + Hc + .42 - E_ * .10; finial(g, ye + rh + .05); return g
g = bell_house(JR, Y_YD, 1.95, .62, 3.0, 2.3, .55); BR = M("#5c5a44", "dome")                                          # 종루: 새로 만든 큰 범종
prof = [(.02, 2.42), (.30, 2.38), (.46, 2.22), (.53, 1.9), (.58, 1.45), (.63, 1.12), (.65, .98), (.62, .92)]
for (r0, y0_), (r1, y1_) in zip(prof, prof[1:]):
    for k in range(20): a, b = 2 * np.pi * k / 20, 2 * np.pi * (k + 1) / 20; Q(g, V(r0 * np.cos(a), y0_, r0 * np.sin(a)), V(r0 * np.cos(b), y0_, r0 * np.sin(b)), V(r1 * np.cos(b), y1_, r1 * np.sin(b)), V(r1 * np.cos(a), y1_, r1 * np.sin(a)), BR, (np.cos((a + b) / 2), .1, np.sin((a + b) / 2)))
for y_, r_ in ((1.04, .655), (2.02, .53), (2.14, .50)): g.cyl((0, 0), r_, r_, y_, y_ + .06, shade(BR, .2), seg=20)
g.beam(V(0, 2.42, 0), V(0, 3.4, 0), .09, .09, shade(BR, .3)); g.beam(V(-1.95, 3.42, 0), V(1.95, 3.42, 0), .22, .24, C["red2"]); g.beam(V(.95, 1.25, 0), V(2.3, 1.25, 0), .18, .18, C["wood_dk"]); [g.beam(V(u, 1.32, 0), V(u, 3.5, 0), .022, .022, C["black"]) for u in (1.1, 2.1)]
put(B, g, JR.x, Y_YD, JR.z, JR.a); TWODECK.append([JR.x, JR.z, 4.0])
def iron_bell(m, y):
    """철종(1097년, 중국 송나라): 몸통의 가로 띠와 네모 칸, 팔괘 무늬, 여덟 번 물결치는 입, 두 마리 용이 등을 맞댄 고리."""
    I1, I2, I3 = M("#565550", "dome"), M("#464541", "dome"), M("#6b6a63", "dome"); n = 48; lip = lambda a: abs(math.cos(a * 4)) ** .7
    pr = [(.05, 1.36), (.24, 1.335), (.36, 1.27), (.405, 1.17), (.425, .98), (.435, .70), (.450, .46), (.475, .26), (.505, .13)]
    for (r0, y0_), (r1, y1_) in zip(pr, pr[1:]):
        for k in range(n): a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; Q(m, V(r0 * np.cos(a), y + y0_, r0 * np.sin(a)), V(r0 * np.cos(b), y + y0_, r0 * np.sin(b)), V(r1 * np.cos(b), y + y1_, r1 * np.sin(b)), V(r1 * np.cos(a), y + y1_, r1 * np.sin(a)), I1 if y0_ > .3 else I3, (np.cos((a + b) / 2), .1, np.sin((a + b) / 2)))
    for k in range(n):                                                              # 물결 모양 입
        a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n; ya, yb = y + .13 - .13 * lip(a), y + .13 - .13 * lip(b); o = (np.cos((a + b) / 2), 0, np.sin((a + b) / 2)); Q(m, V(.505 * np.cos(a), y + .13, .505 * np.sin(a)), V(.505 * np.cos(b), y + .13, .505 * np.sin(b)), V(.52 * np.cos(b), yb, .52 * np.sin(b)), V(.52 * np.cos(a), ya, .52 * np.sin(a)), I3, o); Q(m, V(.47 * np.cos(a), y + .16, .47 * np.sin(a)), V(.47 * np.cos(b), y + .16, .47 * np.sin(b)), V(.52 * np.cos(b), yb, .52 * np.sin(b)), V(.52 * np.cos(a), ya, .52 * np.sin(a)), I2, -np.array(o))
    rad = lambda h: float(np.interp(-h, [-p[1] for p in pr], [p[0] for p in pr]))
    for h, t in ((1.18, .035), (1.10, .02), (.93, .02), (.72, .03), (.66, .03), (.40, .03), (.33, .02)): m.cyl((0, 0), rad(h) + .014, rad(h) + .012, y + h - t / 2, y + h + t / 2, I3, seg=32)
    for k in range(8):
        a = k * np.pi / 4 + .39
        for h0, h1 in ((.735, .92), (.42, .64)): c = np.array([np.cos(a), np.sin(a)]); m.beam(V(c[0] * (rad(h0) + .008), y + h0, c[1] * (rad(h0) + .008)), V(c[0] * (rad(h1) + .008), y + h1, c[1] * (rad(h1) + .008)), .03, .018, I3)
        a -= np.pi / 8; tg = V(-np.sin(a), 0, np.cos(a))                                # 팔괘: 이어진 줄과 끊어진 줄 셋
        for j in range(3):
            h = .97 + j * .043; c = V(np.cos(a) * (rad(h) + .012), y + h, np.sin(a) * (rad(h) + .012)); seg_ = [(-.10, .10)] if (k >> j) & 1 else [(-.10, -.02), (.02, .10)]; [m.beam(c + tg * p, c + tg * q_, .018, .022, I3) for p, q_ in seg_]
    for s in (-1, 1): P = [V(s * .02, y + 1.60, 0), V(s * .10, y + 1.62, 0), V(s * .17, y + 1.54, 0), V(s * .19, y + 1.43, 0), V(s * .15, y + 1.33, 0)]; [m.beam(a, b, .075, .075, I2) for a, b in zip(P, P[1:])]; ellipsoid(m, tuple(P[-1] + V(s * .03, .02, 0)), (.07, .05, .06), 0, I1, n=8, k=5)
g = bell_house(CJ, Y_YD, 1.75, .55, 2.75, 2.1, .48, 1.25); iron_bell(g, .92); g.beam(V(-1.75, 3.17, 0), V(1.75, 3.17, 0), .22, .22, C["red2"]); g.beam(V(0, 2.52, 0), V(0, 3.1, 0), .05, .05, C["iron"])
for a, b in (((-1.75, 1.75), (1.75, 1.75)), ((-1.75, -1.75), (-1.75, 1.75)), ((1.75, -1.75), (1.75, 1.75)), ((-1.75, -1.75), (1.75, -1.75))):      # 붉은 살 난간
    a, b = np.array(a), np.array(b); [g.beam(V(a[0], .55 + y, a[1]), V(b[0], .55 + y, b[1]), .06, .07, C["red"]) for y in (.72, .10)]; [g.beam(V(*(lambda q: (q[0], .62, q[1]))(a + (b - a) * k / 16)), V(*(lambda q: (q[0], 1.26, q[1]))(a + (b - a) * k / 16)), .035, .035, C["red2"]) for k in range(1, 16)]
put(B, g, CJ.x, Y_YD, CJ.z, CJ.a); WARM.append(sp(CJ.x, Y_YD + 2.6, CJ.z))

# ════════════ 살림채와 새 건물들 (겉모습은 어림) ════════════
ph = dict(PAL["house"]); ph.update(wall=C["white"])
def house(F, y, xs, zs, front, back, fy_=.62, Hc=2.45, rh=2.2, E_=1.15, base=.42, steps=((0, 1.6),), toe=None, roof="paljak", left=("wall",), right=("wall",), step=.42, bcol=None, lite=False):
    LITE_[0] = True; K.LITE = lite; g = Mesh(); hall(g, xs, zs, fy_, Hc, front, back, left, right, ph, roof=roof, rh=rh, E=E_, base=base, bcol=bcol or E["fort"], pr=.135, round_=False, dan=False, steps=steps, ends=True, lift=.40, toe=toe, step=step, baseout=.75); put(B, g, F.x, y, F.z, F.a); LITE_[0] = K.LITE = False
eq = lambda n, w: tuple(-n * w / 2 + w * i for i in range(n + 1))
house(GS, Y_YD, eq(7, 2.35), (-2.7, 0, 2.7), ("win2", "door4", "door4", "door4", "door4", "door4", "win2"), ("wall", "win2", "wall", "win2", "wall", "win2", "wall"), rh=2.7, E_=1.3, steps=((-2.35, 1.6), (2.35, 1.6)))                       # 강설당(마당 쪽을 봐요)
for s, fr in ((-1, ("door4", "win2", "door4", "wall")), (1, ("wall", "door4", "win2", "door4"))): F = GS.sub(s * 6.6, -8.6, 90 * s); house(F, Y_YD, eq(4, 2.3), (-2.3, 0, 2.3), fr, ("wall", "win2", "win2", "wall"), rh=2.3, step=.30, lite=True)
house(JM, Y_JM, eq(7, 2.35), (-2.5, 0, 2.5), ("win2", "door4", "door4", "open", "door4", "door4", "win2"), ("wall", "win2") * 3 + ("wall",), rh=2.6, toe=1.1, steps=((0, 1.6),), step=.30, lite=True)                                            # 적묵당
house(YO, Y_YO, eq(5, 2.35), (-2.3, 0, 2.3), ("win2", "door4", "open", "door4", "win2"), ("wall", "win2", "wall", "win2", "wall"), toe=1.05, step=.30, lite=True); house(TS, Y_TS, eq(5, 2.3), (-2.2, 0, 2.2), ("win2", "door4", "door4", "door4", "win2"), ("wall", "win2", "wall", "win2", "wall"), toe=1.0, step=.30, lite=True)
house(WC, Y_WC, eq(3, 2.3), (-2.0, 2.0), ("wall", "wall", "wall"), ("win2",) * 3, fy_=.25, base=.2, steps=(), step=.30, lite=True)
house(DW, Y_DW, eq(5, 2.4), (-2.4, 0, 2.4), ("win4", "door4", "door4", "door4", "win4"), ("wall", "win2", "win2", "win2", "wall"), rh=2.4, steps=((0, 2.0),), step=.40); F = DW.sub(-9.0, 2.6, 90); house(F, Y_DW, eq(3, 2.3), (-2.0, 2.0), ("win4", "door4", "win2"), ("wall", "win2", "wall"), rh=2.0, steps=(), step=.30, lite=True)          # 찻집
# 무설전: 땅속 법당의 네모난 안마당
g = Mesh(); yb_ = Y_MS; yr = N(MS.x, MS.z) + .35
for a, b in (((-5.6, 4.6), (5.6, 4.6)), ((-5.6, -4.6), (5.6, -4.6)), ((-5.6, -4.6), (-5.6, 4.6)), ((5.6, -4.6), (5.6, 4.6))): g.beam(V(a[0], yr + .5, a[1]), V(b[0], yr + .5, b[1]), .28, 1.0, M("#c4c2ba", "panel"))
for v, s in ((4.42, -1), (-4.42, 1)):
    for k in range(6): u = -4.6 + k * 1.84; box(g, u - .84, u + .84, yb_ + .1, yb_ + 2.7, min(v, v + s * .05), max(v, v + s * .05), hexcol("#5f737d")); box(g, u + .88, u + .96, yb_, yb_ + 2.9, v - .06, v + .06, M("#7d6148", "hwood"))
put(W, g, MS.x, 0, MS.z, MS.a)

# ════════════ 정족산사고 ════════════
ps = dict(PAL["house"]); ps.update(wall=C["white"], frame=M("#7a5a40", "wood"), beam=M("#6b4a33", "hwood"), plank=M("#85634a", "wood"), panel=M("#7a5a40", "wood"))
for s in (-1, 1):                                                               # 왼쪽(서) 장사각 · 오른쪽(동) 선원보각: 단청 없는 나무빛 집
    g = Mesh(); hall(g, (-3.3, -1.15, 1.15, 3.3), (-2.2, 0, 2.2), .72, 2.6, ("plank",) * 3, ("wall",) * 3, ("wall",) * 2, ("wall",) * 2, ps, rh=2.6, E=1.15, base=.55, bcol=E["fort"], pr=.15, round_=True, dan=False, steps=((0, 1.8),), ends=True, lift=.45, step=.36, baseout=.8); F = SG.sub(s * 5.75, -2.6); put(B, g, F.x, Y_SG, F.z, F.a)
    named("藏史閣" if s < 0 else "璿源寶閣", F, 0, Y_SG + 3.22, 2.46, 1.55 if s < 0 else 1.85, .50, bg="#1f2022" if s < 0 else "#ece7da", fg="#f3efe4" if s < 0 else "#22211e", edge="#8f3527" if s < 0 else "#5d4433")
tile_wall(W, [SG(-3.7, 7.6), SG(-13.0, 7.6), SG(-13.0, -7.6), SG(13.0, -7.6), SG(13.0, 7.6), SG(3.7, 7.6)], lambda x, z: Y_SG, 1.15, .44, body=E["fort"], step=2.0, capw=.36)
g = Mesh()                                                                       # 문간: 가운데가 높은 세 칸
for a, b in ((-3.7, -1.3), (1.3, 3.7)): hall(g, (a, b), (-1.0, 1.0), .22, 2.05, ("wall",), ("wall",), ("wall",), ("wall",), ps, roof="matbae", rh=1.1, E=.65, S=.35, base=.14, bcol=E["fort"], pr=.11, round_=False, dan=False, baseout=.22, steps=(), brackets=False, ends=True, lift=.14, step=.38)
hall(g, (-1.3, 1.3), (-1.0, 1.0), .06, 2.75, ("open",), ("open",), ("wall",), ("wall",), ps, roof="matbae", rh=1.25, E=.8, S=.5, base=.04, bcol=E["fort"], pr=.13, round_=False, dan=False, baseout=.12, steps=(), brackets=False, ends=True, lift=.2, step=.38)
for s in (-1, 1): q = Mesh(); box(q, -.04, .04, .10, 2.2, 0, 1.02, C["old"]); [box(q, -.075, .075, y, y + .09, .03, .99, C["wood_dk"]) for y in (.45, 1.15, 1.85)]; put(g, q, s * 1.12, 0, -.98, 0)
F = SG.sub(0, 7.6); put(B, g, F.x, Y_SG, F.z, F.a); TWODECK.append([F.x, F.z, 3.4])
# 정족산성진 터: 주춧돌만 남은 집터
for i in range(6):
    for j in range(4): x, z = CP(-8.0 + i * 2.5 + R.u(-.1, .1), -4.4 + j * 2.5 + R.u(-.1, .1)); W.box((x, Y_CP - .1, z), (R.u(.5, .7), R.u(.18, .27), R.u(.5, .7)), R.pick(STONES), yaw=R.u(-.2, .2))
for a, b in (((-9.4, -5.8), (6.0, -5.8)), ((-9.4, 4.6), (6.0, 4.6)), ((-9.4, -5.8), (-9.4, 4.6)), ((6.0, -5.8), (6.0, 1.6))): coping(W, [CP(*a), CP(*b)], lambda x, z: Y_CP + .10, None, .42, .24, up=0)

# ════════════ 양헌수 승전비 ════════════
def picket(g, a, b, y0, h, n_, w=.045):
    """붉은 살 울타리."""
    a, b = np.array(a, float), np.array(b, float); [g.beam(V(a[0], y0 + y, a[1]), V(b[0], y0 + y, b[1]), .07, .09, C["red"]) for y in (.10, h * .82)]
    for k in range(1, n_): q = a + (b - a) * k / n_; g.beam(V(q[0], y0 + .06, q[1]), V(q[0], y0 + h, q[1]), w, w, C["red2"])
g = Mesh(); hall(g, (-1.65, 1.65), (-1.65, 1.65), .42, 2.75, ("open",), ("open",), ("open",), ("open",), "palace", rh=2.05, E=1.2, base=.36, bcol=E["ash"], pr=.165, steps=((0, 1.3),), lift=.58, step=.32, baseout=.6)
SQ = [(-1.65, 1.65), (1.65, 1.65), (1.65, -1.65), (-1.65, -1.65)]; [picket(g, SQ[k], SQ[(k + 1) % 4], .42, 1.2, 17) for k in range(4)]
box(g, -.62, .62, .42, .66, -.42, .42, C["stone2"]); box(g, -.30, .30, .66, 2.29, -.135, .135, M("#c7c3b8", "stone")); box(g, -.38, .38, 2.29, 2.36, -.2, .2, C["stone2"])
put(B, g, MN.x, Y_MN, MN.z, MN.a); sign("巡撫千摠梁公憲洙勝戰碑", MN, 0, Y_MN + 1.52, .148, .34, 1.45, bg="#c7c3b8", fg="#3a3833", edge="#c7c3b8", vertical=1, brush=1); TWODECK.append([MN.x, MN.z, 3.0])
def stele(F, u, v, y, h=1.3, w=.5, d=.22):
    q = Mesh(); box(q, -w * .85, w * .85, -.2, .26, -.34, .34, C["stone2"]); box(q, -w / 2, w / 2, .26, .26 + h, -d / 2, d / 2, C["stone"]); box(q, -w * .66, w * .66, .26 + h, .38 + h, -d, d, C["stone2"]); [Q(q, V(-w * .68, .38 + h, s * d * 1.05), V(w * .68, .38 + h, s * d * 1.05), V(w * .3, .58 + h, 0), V(-w * .3, .58 + h, 0), C["stone2"], (0, 1, s)) for s in (-1, 1)]; x, z = F(u, v); put(W, q, x, y, z, F.a)
for k, (u, v) in enumerate(((3.6, -2.4), (3.9, -1.0), (4.1, .5))): stele(MN, u, v, Y_MN, 1.05 + .16 * k)
for k in range(26): a, r_ = R.u(0, 6.28), R.u(0, .8); x, z = MN(-4.0 + r_ * math.cos(a), -2.6 + r_ * math.sin(a)); W.box((x, Y_MN - .06 + max(0, .8 - r_) * R.u(.2, .8), z), (R.u(.25, .5), R.u(.16, .28), R.u(.25, .45)), R.pick(STONES), yaw=R.u(0, 3))                      # 돌무더기
for P in ([(-4.9, 5.4), (-4.9, -4.0), (4.9, -4.0), (4.9, 5.4)], [(-4.9, 5.4), (-1.7, 5.7)], [(1.7, 5.7), (4.9, 5.4)]): coping(W, [MN(*p) for p in P], lambda x, z: Y_MN + .42, None, .42, .55, up=0)

# ════════════ 윤장대 · 은행나무 · 연등 · 마당 소품 ════════════
def yunjangdae():
    """윤장대: 불경을 넣어 두고 손잡이를 잡아 돌리는 팔각 책장."""
    y = Y_YJ; g = Mesh(); hall(g, (-1.9, 1.9), (-1.9, 1.9), .30, 2.75, ("open",), ("open",), ("open",), ("open",), "palace", roof="samo", rh=2.0, E=1.2, base=.24, bcol=E["fort"], pr=.15, steps=(), lift=.55, step=.32, baseout=.55); finial(g, 5.4, .20)
    O = lambda r_, y_: [V(r_ * math.cos(math.pi / 8 + k * math.pi / 4), y_, r_ * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    for (r0, a), (r1, b), c in (((.45, .32), (.62, .52), C["red2"]), ((.86, .52), (.86, .66), C["red"]), ((.78, .66), (.78, 1.95), C["wood"]), ((.92, 1.95), (.92, 2.10), C["red"]), ((1.02, 2.10), (.30, 2.55), C["tile"])):
        p, q = O(r0, a), O(r1, b); mid = V(0, b, 0)
        for k in range(8): j = (k + 1) % 8; o = p[k] + p[j]; Q(g, p[k], p[j], q[j], q[k], c, V(o[0], .2 if r1 < .5 else 0, o[2])); g.tri(mid, q[j], q[k], c)
    for k in range(8):                                                          # 여덟 면의 문살, 손잡이
        a, b = O(.785, 0)[k], O(.785, 0)[(k + 1) % 8]; m_ = a + b; n_ = m_ / np.linalg.norm(m_); F = Face((a[0], a[2]), (b[0], b[2]), (n_[0], n_[2])); F.rect(g, .07, F.w - .07, .80, 1.12, .01, [C["teal"], C["orange"]][k % 2]); F.rect(g, .07, F.w - .07, 1.18, 1.86, .008, C["paper"]); lattice(g, F, .07, F.w - .07, 1.18, 1.86, .016, C["teal"], .15, .014); g.beam(n_ * .78 + V(0, 1.14, 0), n_ * 1.18 + V(0, 1.14, 0), .055, .055, C["wood_dk"])
    put(B, g, YJ.x, y, YJ.z, YJ.a); TWODECK.append([YJ.x, YJ.z, 3.4])
yunjangdae()
def big_ginkgo(x, z, h):
    y = N(x, z); tree_mark(W, x, y - .15, z, h, "ginkgo"); bk = H_("#6a5b4c"); W.cyl((x, z), 1.0, .74, y - .5, y + .5, bk, seg=12, cap=False); W.cyl((x, z), .74, .60, y + .5, y + 1.7, bk, seg=12, cap=False); W.cyl((x, z), .60, .30, y + 1.7, y + 5.2, bk, seg=12, cap=False); [W.beam(V(x + .55 * math.cos(a), y + .55, z + .55 * math.sin(a)), V(x + 1.45 * math.cos(a), y - .25, z + 1.45 * math.sin(a)), .32, .28, bk) for a in np.arange(6) * 1.05 + .3]
    P = [(x + 3.3 * math.cos(a), z + 3.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    for a, b in zip(P, P[1:]): ya, yb_ = N(*a), N(*b); W.cyl(a, .06, .055, ya - .3, ya + .78, E["log"], seg=7); [W.beam(V(a[0], ya + k, a[1]), V(b[0], yb_ + k, b[1]), .045, .045, M("#b9a982", "plain")) for k in (.70, .38)]
for (x, z), h in zip(GKO, (20.0, 17.0)): big_ginkgo(x, z, h)
LANC = ["#ffe9b0", "#d8607f", "#5f9f6a", "#ffe9b0", "#c95a44", "#4f86b5"]
def lantern(m, x, y, z, c, r=.20):
    """연등: 둥근 종이 등과 아래 꼬리."""
    ellipsoid(m, (x, y, z), (r, r * .86, r), 0, H_(c) if c == "#ffe9b0" else M(c, "plain"), n=10, k=6); m.cyl((x, z), .055, .055, y + r * .8, y + r * .95, C["cream"], seg=8); [Q(m, V(x - .05, y - r * 1.7, z), V(x + .05, y - r * 1.7, z), V(x + .05, y - r * .8, z), V(x - .05, y - r * .8, z), H_("#8aa552"), (0, 0, s)) for s in (-1, 1)]; GLOW["red"].append(sp(x, y, z))
def lantern_line(P, n_, sag=.28, h=2.75):
    """기둥 사이에 줄지어 단 연등."""
    L = LineString(P); pts = [np.array(L.interpolate(L.length * k / n_).coords[0]) for k in range(n_ + 1)]; q3 = [V(p[0], GY(*p) + h, p[1]) for p in pts]; c0 = R.i(6)
    for k, p in enumerate(q3):
        DT.cyl((p[0], p[2]), .055, .045, p[1] - h - .2, p[1] + .12, E["log"], seg=6)
        if k == n_: break
        f = lambda t, p=p, q=q3[k + 1]: p + (q - p) * t - V(0, sag * 4 * t * (1 - t), 0)
        for i in range(4): a, b = i / 4, (i + 1) / 4; DT.beam(f(a), f(b), .018, .018, C["black"]); c = f((a + b) / 2); lantern(DT, c[0], c[1] - .26, c[2], LANC[(c0 + k * 4 + i) % 6])
def off(P, d):
    P = [np.array(p) for p in P]; out = []
    for a, b in zip(P, P[1:]): t = (b - a) / np.linalg.norm(b - a); out.append(tuple(a + d * np.array([-t[1], t[0]])))
    return out
lantern_line([p for p in off(SP, -2.9) if 27 < p[0] < 64], 7); lantern_line([p for p in off(SP, 2.9) if 34 < p[0] < 60], 5)
lantern_line([DR(-9.5, 9.0), DR(-3.9, 9.0)], 2); lantern_line([DR(3.9, 9.0), DR(9.5, 9.0)], 2)
# 청동 수조: 대웅전 옆 커다란 청동 그릇(지름 1.12 m, 높이 0.72 m)
x, z = DJ(9.2, 5.4); W.box((x, Y_YD - .05, z), (1.5, .30, 1.5), C["stone2"], yaw=.26); BZ = M("#5d6350", "dome"); W.cyl((x, z), .40, .55, Y_YD + .25, Y_YD + .60, BZ, seg=20, cap=False); W.cyl((x, z), .55, .56, Y_YD + .60, Y_YD + .97, BZ, seg=20, top=M("#3f4f4a", "plain")); W.cyl((x, z), .59, .59, Y_YD + .90, Y_YD + .95, BZ, seg=20, cap=False)
# 대웅전 앞 화단: 동그란 회양목과 꽃
for s in (-1, 1):
    a, b = sorted((s * 2.25, s * 7.0)); q = Mesh(); box(q, a, b, -.1, .26, 6.35, 8.0, E["fort"], E["soil2"]); put(W, q, DJ.x, Y_YD, DJ.z, DJ.a); coping(W, [DJ(a, 8.0), DJ(b, 8.0)], lambda x, z: Y_YD + .30, None, .24, .2, (.35, .6), 0)
    for k in range(4): x, z = DJ(a + .65 + k * 1.15, 7.05 + .2 * (k % 2)); bush_mark(W, x, Y_YD + .20, z, .50 + .06 * (k % 2), "shrub", 1.0)
    for k in range(16): x, z = DJ(R.u(a + .3, b - .3), 7.72 + R.u(-.1, .1)); wildflower(DT, x, Y_YD + .26, z, R, R.pick([H_("#c8385a"), H_("#8a5fb0"), H_("#d06a8c"), H_("#e6e2ea")]))
# 연못: 둘레 돌, 연잎과 연꽃
for a in np.linspace(0, 1, 34)[:-1]: x, z = POND.exterior.interpolate(a, normalized=True).coords[0]; rock(W, x, z, R.u(.34, .55), Y_YD - .20, sink=.0)
for _ in range(60):
    x, z = POND.centroid.x + R.u(-5.6, 5.6), POND.centroid.y + R.u(-4.0, 4.0)
    if not POND.buffer(-.7).contains(Point(x, z)): continue
    r_ = R.u(.18, .34); W.cyl((x, z), r_, r_, Y_YD - .40, Y_YD - .375, M(R.pick(["#5f8a52", "#6f9a5a", "#527a4a"]), "plain"), seg=9)
    if R.chance(.22): [ellipsoid(W, (x + .06 * math.cos(a), Y_YD - .27, z + .06 * math.sin(a)), (.05, .10, .05), 0, M("#d98aa5", "plain"), n=6, k=4) for a in np.arange(5) * 1.257]
# 찻집 마당: 나무 탁자, 장독, 대나무
for u, v in ((-3.6, 6.4), (.2, 8.2), (4.0, 6.0), (5.8, 9.6), (-4.4, 10.8)):
    x, z = DW(u, v); W.cyl((x, z), .10, .10, Y_DW, Y_DW + .62, E["log"], seg=8); W.cyl((x, z), .62, .62, Y_DW + .62, Y_DW + .70, E["log2"], seg=14)
    for k in range(3): a = k * 2.1 + u; W.cyl((x + 1.05 * math.cos(a), z + 1.05 * math.sin(a)), .20, .22, Y_DW, Y_DW + .40, E["log"], seg=9, top=E["log2"])
    W.cyl((x + .15, z), .05, .035, Y_DW + .70, Y_DW + .77, M("#dfe3dc", "plain"), seg=8); W.cyl((x - .18, z + .1), .07, .06, Y_DW + .70, Y_DW + .82, M("#7f8f7c", "plain"), seg=8)
for k in range(11): u, v = 6.3 + (k % 4) * .74, 11.6 + (k // 4) * .74; x, z = DW(u, v); r_ = R.u(.26, .38); W.cyl((x, z), r_ * .7, r_, Y_DW, Y_DW + r_ * 1.2, M("#5f3a26", "plain"), seg=10, cap=False); W.cyl((x, z), r_, r_ * .55, Y_DW + r_ * 1.2, Y_DW + r_ * 2.0, M("#6b4129", "plain"), seg=10); W.cyl((x, z), r_ * .66, r_ * .5, Y_DW + r_ * 2.0, Y_DW + r_ * 2.25, M("#4a2c1c", "plain"), seg=10)
def bamboo(m, x, z, y, h):
    lx, lz = R.u(-.25, .25), R.u(-.25, .25); c = M(R.pick(["#7f9a4c", "#8aa354", "#6f8a42"]), "plain"); at = lambda t: V(x + lx * t * t * 2, y + h * t, z + lz * t * t * 2); T_ = (0, .35, .7, 1); [m.beam(at(a), at(b), .055 - .012 * i, .055 - .012 * i, c) for i, (a, b) in enumerate(zip(T_, T_[1:]))]
    for _ in range(26):
        p = at(R.u(.35, 1.0)); a = R.u(0, 6.28); e = V(math.cos(a), -.35, math.sin(a)); s = V(-math.sin(a), 0, math.cos(a)) * .05; L = R.u(.35, .7); c2 = mix(H_("#6f9440"), H_("#92ab5a"), R.u(0, 1)); m.tri(p + e * .1 - s, p + e * .1 + s, p + e * L, c2); m.tri(p + e * .1 + s, p + e * .1 - s, p + e * L, c2)
for k in range(34): x, z = DW(R.u(-12, 9), R.u(-5.6, -4.3)); bamboo(DT, x, z, Y_DW - .1, R.u(3.6, 5.6))
for F, u, v, a in ((DR, -11.5, 12.5, 180), (DR, 15, 12.2, 180), (DJ, 13.6, 14.0, 90), (DJ, -19, 12.0, 0), (YK, 6.2, 5.2, 180), (SG, -10, 6.0, 180)): x, z = F(u, v); bench(W, x, z, -math.radians(F.deg + a), GY(x, z))
for k in (34, 52): x, z = off(SP, 3.6)[k]; bench(W, x, z, math.pi, GY(x, z))
# 산길 전망 자리: 사고 문 앞에서 동쪽으로 들과 바다가 열려요
x, z = SG(5.4, 14.8); bench(W, x, z, math.pi / 2 - .1, GY(x, z))
def rail(P, h=.95):
    q3 = [V(p[0], GY(*p), p[1]) for p in P]
    for a in q3: W.box((a[0], a[1] - .4, a[2]), (.11, h + .4, .11), E["log"])
    for a, b in zip(q3, q3[1:]): [W.beam(a + V(0, y, 0), b + V(0, y, 0), .07, .07, E["log2"]) for y in (h - .06, .5)]
rail([SG(7.6, 11.6), SG(8.4, 13.8), SG(8.4, 16.4), SG(7.4, 18.6)])
for k in range(4, 56, 2):                                                         # 산길 흙막이 통나무
    a, b = np.array(GP[k]), np.array(GP[k + 1]); d = (b - a) / np.linalg.norm(b - a); n_ = np.array([-d[1], d[0]])
    if (N(*b) - N(*a)) / np.linalg.norm(b - a) > .16: p, q = a - n_ * 1.3, a + n_ * 1.3; W.beam(V(p[0], N(*p) + .02, p[1]), V(q[0], N(*q) + .02, q[1]), .15, .15, E["log"])
rail([p for p in off(GP, -1.75)[12:47:3] if p[0] > -113], .8); rail([p for p in off(GP, -1.75)[12:50:3] if p[0] < -123], .8)

# ════════════ 안내판 · 등 ════════════
info_board(NG, 4.6, 12.6, "강화 삼랑성", "정족산성이라고도 불러요 · 국가 사적", 0.0, 2.0, 1.15); info_board(DR, -11.2, 9.6, "전등사", "산성 안에 있는 오래된 절", .25, 1.7, 1.05); info_board(DJ, 9.0, 10.4, "대웅전", "1621년에 다시 지은 보물", -.2, 1.3, .9)
info_board(HR, 4.3, 5.4, "향로전", "향 피우는 일을 맡은 스님의 집", 0.0, 1.05, .75); info_board(YK, -5.2, 5.4, "약사전", "작고 단정한 보물 불전", .15, 1.15, .8); info_board(MB, 5.0, 5.2, "명부전", "돌아가신 분을 위해 비는 곳", 0.0, 1.15, .8); info_board(SS, 4.0, 3.2, "삼성각", "산 위쪽의 작은 집", 0.0, 1.0, .7)
info_board(CJ, 3.4, 4.0, "전등사 철종", "1097년 중국 송나라에서 만든 종 · 보물", 0.0, 1.5, .95); info_board(JR, -3.3, 3.0, "종루", "큰 종을 달아 둔 누각", 0.0, 1.05, .75); info_board(YJ, 3.6, 2.6, "윤장대", "돌리면 책을 읽은 것과 같대요", 0.0, 1.25, .8)
info_board(SG, 5.6, 11.6, "정족산사고", "조선왕조실록을 지킨 책 창고", 0.0, 1.5, .95); info_board(SG, 7.7, 15.2, "동쪽 풍경", "강화 들판 · 염하(강화 해협) · 김포", -math.pi / 2, 1.5, .8); info_board(WC, 4.6, 4.4, "화장실", "", 0.0, .8, .45); info_board(CP, -9.8, -6.8, "정족산성진 터", "사고를 지키던 군사들이 머문 자리", math.pi, 1.4, .9); info_board(MN, 3.0, 5.0 + 1.4, "양헌수 승전비", "1873년에 세웠어요", 0.0, 1.4, .9)
info_board(DW, -8.6, 13.6, "찻집", "차 한 잔 쉬어 가는 마당", 0.0, 1.0, .7); info_board(MS, 6.6, 8.2, "무설전", "땅속에 지은 새 법당", 0.0, 1.1, .75); x, z = GKO[0]; info_board(Fr(x, z, 180), 3.4, 4.4, "은행나무", "수백 년을 산 큰 나무", 0.0, 1.2, .85)
info_board(EG, 3.0, -4.6, "삼랑성 동문", "벽돌로 테를 두른 무지개문", math.pi, 1.2, .8)
LAMPS = [off(SP, 3.2)[k] for k in (4, 12, 32, 40, 48, 56, 64)] + [off(EP, -2.7)[k] for k in (14, 28, 36, 44, 52, 60, 68)] + [DR(-14.5, 11), DR(17.5, 10), DJ(-18.6, 9.6), DJ(14.0, 5.0), DJ(12.6, 21.4), DJ(-37, 24.4), YK(7.4, 3.0), DJ(-53, -11), DW(-10, 12.0)] + [off(GP, 1.6)[k] for k in (8, 20, 32, 44)] + [SG(-4.8, 13.6)]
for p in LAMPS: path_lamp(*p)

# ════════════ 바깥: 주차장과 차 ════════════
PKF = Fr(276, 96, -72); zone_i = len(ZONES) - 2; ZONES.insert(zone_i, ["park", PKF.rect(-20, 20, -9, 9), lambda x, z: N(x, z) + .05, lambda x, z: E["asph"], None, 2.5, True, False]); CARM = {}
for nm, kd, c in (("w", "sedan", "#e8eaea"), ("k", "sedan", "#33363a"), ("s", "suv", "#8f979c"), ("b", "suv", "#3f5a7a"), ("r", "sedan", "#9a3a34")): CARM[nm] = Mesh(); car(CARM[nm], kd, H_(c))
for k in range(7):
    u = -15 + k * 5.0; a = [PKF(u - 2.45, 2.2), PKF(u - 2.33, 2.2), PKF(u - 2.33, 7.6), PKF(u - 2.45, 7.6)]; FAR.quad(*[V(p[0], N(*p) + .09, p[1]) for p in a], E["lane"])
    if k in (1, 2, 4, 5): x, z = PKF(u, 5.0); put(FAR, CARM["wksbr"[k % 5]], x, N(x, z) + .07, z, PKF.a + math.pi / 2)

# ════════════ 바닥 그리기 ════════════
acc = None
for z_ in ZONES:
    poly = z_[1]; p = poly if acc is None else poly.difference(acc.buffer(1e-4)); acc = poly if acc is None else acc.union(poly); z_.append(p)
STZ = [z_ for z_ in ZONES if "stair" in z_[0]]
for name, poly, hf, cf, wall, step, draw, cap, p in ZONES:
    if draw:
        for q in _pieces(p): surface(FAR if name in ("rest", "rest2", "park") else W, q, hf, cf, step, .4 if name in ("rest", "rest2", "park", "paths", "gpath", "plaza", "ngin") else .10 if name == "rim" else .0)
    if wall is None or not draw: continue
    for q in _pieces(p):
        for ring in [q.exterior] + list(q.interiors):
            L = ring.length; n_ = max(3, int(L / 1.4)); cs = sorted(set([L * k / n_ for k in range(n_)] + [ring.project(Point(c)) for c in ring.coords[:-1]])); pts = [np.array(ring.interpolate(s).coords[0]) for s in cs]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                d = b - a; l = np.linalg.norm(d)
                if l < .02: continue
                nr = np.array([d[1], -d[0]]) / l; m_ = (a + b) / 2 + nr * .06
                if q.contains(Point(m_)): nr = -nr
                hi = [hf(*a), hf(*b)]; lo = [GY(*(a + nr * .06 + (b - a) * .02)), GY(*(b + nr * .06 - (b - a) * .02))]; lw_ = min(GY(*(a + nr * .06 + (b - a) * t_)) for t_ in (.02, .2, .5, .8, .98))      # 벽 밑은 가장 낮은 땅까지(한쪽 끝이 계단 밑에 닿으면 비스듬히 들려 세모 구멍이 나요)
                if max(hi[0] - lo[0], hi[1] - lo[1]) < .03: continue
                STQ = Point(*((a + b) / 2 + nr * .2)); in_st = any(z_[1].contains(STQ) for z_ in STZ)
                if in_st: hi = [h_ - .19 for h_ in hi]                                          # 계단 맨 윗단에 벽이 솟아 발이 걸리지 않게
                Q(W, V(a[0], min(lw_, lo[0], hi[0]) - .3, a[1]), V(b[0], min(lw_, lo[1], hi[1]) - .3, b[1]), V(b[0], hi[1], b[1]), V(a[0], hi[0], a[1]), wall, V(nr[0], 0, nr[1]))
                if cap and not in_st and max(hi[0] - lo[0], hi[1] - lo[1]) > .18 and l > .25: coping(W, [a - nr * .16, b - nr * .16], lambda x, z, h=hi[0]: h, None, .46, .2, (.4, .8), .07)

# 칸 이음새 받침: 모형을 나누는 줄(110 m 마다) 밑에 같은 색 띠를 깔아 점선 같은 틈이 보이지 않게
SEAM = prep(unary_union([z_[1] for z_ in ZONES if z_[0] in ("yard", "yt", "plaza", "paths", "gpath", "ngin", "dw", "mn", "sg", "cp", "ts", "yo", "wc", "jm")])); SK = [z_ for z_ in ZONES if "stair" in z_[0] or z_[0] in ("hallP", "djunder", "pond", "msf", "bank")]
def seam(ax, k):
    for t in np.arange(-216, 262, 1.3):
        P = [(k + a, t + b) if ax == 0 else (t + b, k + a) for a, b in ((-1.1, 0), (1.1, 0), (1.1, 1.3), (-1.1, 1.3))]; q = Polygon(P)
        if not SEAM.contains(q) or any(z_[1].intersects(q) for z_ in SK): continue
        Ys = [GY(*p) for p in P]
        if max(Ys) - min(Ys) > .8: continue
        c = next(z_[3] for z_ in ZONES if z_[1].contains(Point(P[0]))); Q(FAR, *[V(p[0], y - .045, p[1]) for p, y in zip(P, Ys)], c(*P[0]), (0, 1, 0))
for ax in (0, 1):
    for k in (-220, -110, 0, 110, 220): seam(ax, k)

# ════════════ 숲 ════════════
G = {}
def free(x, z, r): i, j = int(x // 5), int(z // 5); return all((x - p) ** 2 + (z - q) ** 2 > r * r for a in range(i - 2, i + 3) for b in range(j - 2, j + 3) for p, q in G.get((a, b), []))
def plant(x, z, h, k, post=True): G.setdefault((int(x // 5), int(z // 5)), []).append((x, z)); tree_mark(W if post else FAR, x, GY(x, z) - .15, z, h, k, post=post)
for x, z in GKO: G.setdefault((int(x // 5), int(z // 5)), []).append((x, z))
BUILT = unary_union([z_[1] for z_ in ZONES if z_[0] in ("hallP", "djunder", "ss", "sg", "mn", "dw", "ts", "yo", "wc", "jm", "msrim", "pond", "yard", "yt", "plaza", "cp", "stair", "park", "ngin")] + [z_[1] for z_ in ZONES if "stair" in z_[0]]); WALLS = unary_union([LineString(RA).buffer(5.6), LineString(RB).buffer(5.6), NG.rect(-9, 13, -13, 16), EG.rect(-7, 7, -8, 9)])
TRX_ = unary_union([LineString(l).buffer(1.15) for l in ([(-85, -1.4), (-82, -20), (-73, -44), (-63, -76), (-58, -110), (-66, -160)], [(171, 55), (173, 47.2)], [(176.5, 42.6), (181, 32), (190, 17), (197.6, 1), (203, -16), (205.6, -40), (203.2, -62), (201.4, -75.6)], [tuple(map(float, SG(-2.5, 20.2))), (-194, 27), (-206, 37), (-232, 60)])])      # 동네(make_town cfg_jeondeung)가 덧붙이는 산길: 그 위에 풀·꽃·돌이 돋지 않게
ROADS = unary_union([P_SP, P_EP, P_X, P_GP, P_WP, TRX_]); NOGO = prep(unary_union([BUILT.buffer(2.2), WALLS, ROADS.buffer(1.7)]))
def gnarl(m, x, y, z, r, h):
    """늙은 느티나무 밑동: 뿌리가 갈래지어 땅으로 벋고, 위로 갈수록 줄기 굵기로 모여요(골이 팬 둥치)."""
    n = 22; a0 = R.u(0, 6.28); lob = 5 + R.i(3); bk = M("#75655a", "plain"); bk2 = M("#4f443c", "plain"); rings = []
    for t, rr, w in ((-.35, 1.25, .34), (.0, 1.02, .30), (.28, .78, .22), (.62, .60, .13), (1.0, .47, .06)):
        rings.append([V(x + r * rr * (1 + w * math.cos(lob * (2 * math.pi * i / n) + a0 + t * .25) + .05 * math.sin(3.1 * i + t * 2)) * math.cos(2 * math.pi * i / n), y + t, z + r * rr * (1 + w * math.cos(lob * (2 * math.pi * i / n) + a0 + t * .25) + .05 * math.sin(3.1 * i + t * 2)) * math.sin(2 * math.pi * i / n)) for i in range(n)])
    for A_, B_ in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n; g_ = math.cos(lob * (2 * math.pi * (i + .5) / n) + a0); c_ = mix(bk, bk2, .5 - .5 * g_); m.quad(A_[j], A_[i], B_[i], B_[j], c_)
def big_zelkova(F, u, v, h, k="zelkova"):
    """마당 가의 큰 느티나무: 굵은 밑동과 둥근 돌 울."""
    x, z = F(u, v); y = GY(x, z); plant(x, z, h, k); k_ = h / 13; gnarl(W, x, y, z, .74 * k_, h)
    n_ = 18; P_ = [(x + 1.62 * math.cos(q), z + 1.62 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n_ + 1)]; sc_ = M("#8f7b5e", "stucco")
    for a_, b_ in zip(P_, P_[1:]): W.tri((x, y + .16, z), (b_[0], y + .10, b_[1]), (a_[0], y + .10, a_[1]), sc_)                       # 울 안은 흙
    for a in np.linspace(0, 2 * math.pi, 17)[:-1]: W.box((x + 1.75 * math.cos(a), y - .15, z + 1.75 * math.sin(a)), (.34, .42, .62), R.pick(STONES), yaw=-a)
big_zelkova(DJ, 10.4, 18.2, 15.5); big_zelkova(DR, -14.6, 17.0, 16.0); big_zelkova(DR, 21.4, 15.4, 14.5); big_zelkova(DJ, -20.2, 8.6, 13.0)
for u, v, h, k in ((-52.5, 22.5, 9, "maple"), (-52, 13.6, 7.5, "oldpine"), (-37, 24, 7, "redmaple"), (13.6, -8.4, 9.5, "oldpine"), (-19.8, -8.6, 8, "maple"), (30.5, 21.4, 8, "cherry"), (33.6, -7.8, 9, "oldpine")): plant(*DJ(u, v), h, k)
for F, u, v, h, k in ((YK, 3.4, -6.8, 8.5, "oldpine"), (MB, -7.2, 5.6, 8, "maple"), (SS, 4.4, -2.9, 7, "oldpine"), (SG, -11.2, 5.6, 7.5, "oldpine"), (SG, 11.0, -5.8, 8, "oldpine"), (MN, -4.4, 3.6, 7.5, "oldpine"), (DW, -11.4, 13.2, 7.5, "maple"), (DW, 8.0, 4.0, 6.5, "redmaple"), (TS, -8.2, 5.0, 7.5, "cherry"), (YO, 8.0, 5.0, 7.5, "maple"), (CP, 9.4, 6.0, 8, "oldpine"), (JM, 9.6, 6.6, 7.5, "cherry"), (JM, -9.6, 6.8, 8, "zelkova")): plant(*F(u, v), h, k)
VIEW0 = SG(1.0, 14.5); EYE = (VIEW0[0], N(*VIEW0) + 1.9, VIEW0[1])                       # 사고 앞에서 동쪽(들과 바다)을 보는 눈길: 나무를 낮춰요
def view_cap(x, z):
    d = math.hypot(x - EYE[0], z - EYE[2]); a = math.degrees(math.atan2(z - EYE[2], x - EYE[0]))
    if d < 30 and -42 < a < 46: return 2.0
    if d > 460 or not -18 < a < 23: return 99.0
    return EYE[1] - (min(d, 120) * .098 + max(0, d - 120) * .022) - N(x, z)
def eye_points():
    """길을 걷는 동안 뒤따르는 카메라와 눈길이 지나는 점들: 여기 잎이 닿는 나무는 심지 않아요."""
    out = []
    for P in (SP, EP, GP, WP[:30]):
        P = [np.array(p) for p in P]
        for k in range(1, len(P) - 1, 2):
            t = P[k + 1] - P[k - 1]; t = t / np.linalg.norm(t); y0 = N(*P[k]) + 1.4
            for s_ in (-1, 1):
                for turn in (-.35, 0, .35):
                    d_ = np.array([t[0] * math.cos(turn) - t[1] * math.sin(turn), t[0] * math.sin(turn) + t[1] * math.cos(turn)])
                    for r_ in (4.5, 6.5, 8.5): q = P[k] - s_ * d_ * r_; out.append((q[0], y0 + r_ * .27, q[1]))
    for F, us, vs, y in ((DJ, np.arange(-18, 15, 3), np.arange(9, 24, 3), Y_YD), (DR, np.arange(-14, 20, 3), np.arange(9, 21, 3), Y_PL), (YK, np.arange(-10, 8, 3), np.arange(5, 13, 3), Y_YT), (SG, np.arange(-5, 8, 3), np.arange(12, 24, 3), Y_SGF), (SS, np.arange(-4, 5, 2.5), np.arange(5, 15, 2.5), Y_SS), (MB, np.arange(-6, 7, 3), np.arange(5, 14, 3), Y_YT)): out += [(*(lambda q: (q[0], y + 3.4, q[1]))(F(u, v)),) for u in us for v in vs]
    return np.array(out)
EYES = eye_points()
def in_eyes(x, z, h):
    y = GY(x, z) - .15; q = ((EYES[:, 0] - x) / (.47 * h)) ** 2 + ((EYES[:, 2] - z) / (.47 * h)) ** 2 + ((EYES[:, 1] - y - .69 * h) / (.29 * h)) ** 2; return bool((q < 1).any())
KN = ["oldpine", "oldpine", "zelkova", "maple", "zelkova", "redmaple", "cherry", "plane", "zelkova", "pine"]; cnt = 0; NEARG = unary_union([ROADS.buffer(27), BUILT.buffer(22)]); NEAR = prep(NEARG); lim = prep(LIM.buffer(-6)); OPENV = unary_union([Polygon([(-24, 41), (40, 41), (52, 58), (30, 58), (-18, 57)]), DR.rect(-19, 24, -2.3, 22)])          # 대조루 앞은 트이게
for t in range(36000):
    P = (SP, EP, GP, WP, SP, EP)[R.i(6)]; p = P[R.i(len(P))]; x, z = (p[0] + R.u(-30, 30), p[1] + R.u(-30, 30)) if t % 3 else (R.u(-100, 90), R.u(-80, 100)) if t % 2 else (R.u(-230, 240), R.u(-125, 110)); q = Point(x, z)
    if not lim.contains(q) or NOGO.contains(q) or not NEAR.contains(q) or OPENV.contains(q) or not free(x, z, 5.9): continue
    if x > 222 and R.chance(.4): continue                                                          # 성 밖은 듬성듬성
    h = R.u(8.0, 12.5); vc = view_cap(x, z)
    if vc < 99:
        if vc < 3.6: continue
        h = min(h, vc)
    if any(math.hypot(x - g_[0], z - g_[1]) < 13 for g_ in GKO): continue
    if in_eyes(x, z, h):                                                            # 잎이 눈길을 가리면 키를 바꿔 보고, 그래도 가리면 비워요
        h = 13.6 if vc >= 99 and not in_eyes(x, z, 13.6) else 0
        if not h: continue
    plant(x, z, h, R.pick(KN) if h > 5 else R.pick(["maple", "cherry", "redmaple"]), post=False); cnt += 1
print("forest trees", cnt)
KEEPQ = unary_union([q_.buffer(20) for q_ in (P_SP, P_EP, P_GP, P_WP, FLATS)]).buffer(8).buffer(-8); KEEPP = prep(KEEPQ.buffer(6))                 # 새 숲(jeondeung-town)이 덮지 않고 이 장면이 남는 자리: 숲 지붕과 덩이 나무 대신 진짜 나무만
TOWNBOX = sbox(-455, -276, 405, 326); CANO = LIM.difference(unary_union([NEARG.buffer(24), WALLS.buffer(2.5), KEEPQ.buffer(9), TOWNBOX]))      # 새 숲 자리에는 숲 지붕을 만들지 않아요(잘리고 남은 조각이 공중에 떠서 세모 그림자를 드리우던 것)
CP_ = prep(CANO); CS = 6.2; cn = {}; CC = [M(c, "turf") for c in ("#4f6f38", "#5d7f3f", "#6b8a45", "#46643a", "#7a8f4a", "#3f5a36", "#86904a", "#8a6a40")]
def cano(i, j):
    """숲 지붕의 한 점: 나무 꼭대기와 그 사이 골이 번갈아 나와요."""
    if (i, j) not in cn:
        rr_ = np.random.default_rng((i * 73856093 ^ j * 19349663) & 0x7fffffff); x, z = i * CS + rr_.uniform(-1.3, 1.3), j * CS + rr_.uniform(-1.3, 1.3); q = Point(x, z)
        if not CP_.contains(q): cn[(i, j)] = None
        else:
            e = float(sstep(0, 9, CANO.boundary.distance(q))) if (NEARG.distance(q) < 14 or WALLS.distance(q) < 14) else 1.0; top = (i + j) % 2 == 0; h = (rr_.uniform(7.6, 11.5) if top else rr_.uniform(4.2, 6.0)) * e - .6 * (1 - e); vc = view_cap(x, z)
            h = min(h, max(.4, vc - .3)); c = CC[int(rr_.integers(0, 7 if rr_.random() < .93 else 8))]; cn[(i, j)] = (V(x, N(x, z) + h, z), mix(c, H_("#2f4429"), .0 if top else .38))
    return cn[(i, j)]
nc = 0
for i in range(int(LIM.bounds[0] / CS), int(LIM.bounds[2] / CS)):
    for j in range(int(LIM.bounds[1] / CS), int(LIM.bounds[3] / CS)):
        q = [cano(i, j), cano(i, j + 1), cano(i + 1, j + 1), cano(i + 1, j)]
        if any(p is None for p in q): continue
        k = len(FAR.p); FAR.p += [p[0] for p in q]; FAR.c += [p[1] for p in q]; FAR.i += ([k, k + 1, k + 2, k, k + 2, k + 3] if (i + j) % 2 == 0 else [k, k + 1, k + 3, k + 1, k + 2, k + 3]); nc += 1
print("canopy quads", nc)
def crown(m, x, y, z, r, h, c):
    """멀찍이 보이는 나무 머리: 울퉁불퉁한 둥근 덩이(아래는 그늘)."""
    n = 7; a0 = R.u(0, 6.28); ring = []
    for t, k, sh in ((0, .66, .55), (.36, 1.0, .25), (.82, .70, .04)):
        i0 = len(m.p); ring.append(i0)
        for i in range(n): a = a0 + 2 * math.pi * i / n + t; q = r * k * R.u(.86, 1.12); m.p.append(V(x + q * math.cos(a), y + h * (t + R.u(-.05, .05)), z + q * math.sin(a))); m.c.append(mix(c, H_("#22361f"), sh + R.u(0, .10)))
    top = len(m.p); m.p.append(V(x, y + h, z)); m.c.append(mix(c, H_("#9aa85c"), .18))
    for a, b in zip(ring, ring[1:]):
        for i in range(n): j = (i + 1) % n; m.i += [a + i, b + i, b + j, a + i, b + j, a + j]
    for i in range(n): m.i += [ring[-1] + i, top, ring[-1] + (i + 1) % n]
BAND = NEARG.buffer(32).difference(unary_union([NEARG.buffer(-3), WALLS, BUILT.buffer(5)])).intersection(LIM.buffer(-4)); BP = prep(BAND); x0, z0, x1, z1 = BAND.bounds; nb_ = nk_ = 0; CR = 7.4
for i in range(int(x0 / CR), int(x1 / CR) + 1):
    for j in range(int(z0 / CR), int(z1 / CR) + 1):
        x, z = (i + .5 * (j % 2)) * CR + R.u(-1.2, 1.2), j * CR * .92 + R.u(-1.2, 1.2)
        if not BP.contains(Point(x, z)) or not free(x, z, 5.0): continue
        r_ = R.u(4.1, 5.7); h = R.u(7.0, 10.6); vc = view_cap(x, z)
        if vc < 2.6: continue
        h = min(h, max(2.4, vc))
        if KEEPP.contains(Point(x, z)): plant(x, z, h, R.pick(KN) if h > 5 else R.pick(["maple", "cherry", "redmaple"]), post=False); nk_ += 1; continue
        if TOWNBOX.contains(Point(x, z)): continue
        lo = min(N(x + a, z + b) for a, b in ((r_, 0), (-r_, 0), (0, r_), (0, -r_))) - N(x, z); crown(FAR, x, N(x, z) + max(-1.2, lo * .5) + min(1.0, h * .1), z, r_ * min(1, h / 6), h, CC[R.i(7 if R.chance(.93) else 8)]); nb_ += 1
print("crowns", nb_, "trees instead", nk_)
RB6 = ROADS.buffer(7.5)
for _ in range(1100):                                                            # 길가 풀·떨기나무·바위
    P = R.pick([SP, SP, EP, EP, GP, WP]); p = P[R.i(len(P))]; x, z = p[0] + R.u(-8, 8), p[1] + R.u(-8, 8); q = Point(x, z)
    if NOGO.contains(q) and ROADS.buffer(.35).contains(q) or BUILT.buffer(.6).contains(q) or WALLS.contains(q): continue
    c = R.u(0, 1)
    if c < .16: bush_mark(W, x, GY(x, z) - .05, z, R.u(.45, .95), R.pick(["shrub", "azalea", "shrub", "grass"]))
    elif c < .24: rock(W, x, z, R.u(.25, .8))
    else: (wildflower if R.chance(.16) else tuft)(DT, x, GY(x, z), z, R, R.pick([H_("#8aa552"), H_("#77953f"), H_("#a3a052"), H_("#93895a")]) if c > .4 else R.pick([H_("#e9e4f0"), H_("#d98ab0"), H_("#8f7fc4")]))
for P, d_, st in ((SP, 2.62, 1.15), (SP, -2.62, 1.15), (EP, 2.12, 1.7), (EP, -2.12, 1.7), (GP, 1.42, 2.3), (GP, -1.42, 2.3)):      # 길가 경계돌: 드문드문, 크기가 제각각
    L = LineString(off(P, d_)); s = R.u(0, 1)
    while s < L.length:
        x, z = L.interpolate(s).coords[0]; x1, z1 = L.interpolate(min(L.length, s + .4)).coords[0]; q = Point(x, z)
        if not (PLAZA.buffer(.6).contains(q) or TRX_.contains(q) or P_X.buffer(.3).contains(q) or WALLS.contains(q) or BUILT.buffer(.4).contains(q)) and R.chance(.86): W.box((x, N(x, z) - .10, z), (R.u(.35, .8), R.u(.17, .25), R.u(.2, .32)), R.pick(STONES), yaw=-math.atan2(z1 - z, x1 - x) + R.u(-.12, .12))
        s += st * R.u(.8, 1.25)
for F, u0, u1, v0, v1, n_ in ((DJ, -56, -23, -4.6, .1, 46),):
    for _ in range(n_): x, z = F(R.u(u0, u1), R.u(v0, v1)); (bush_mark(W, x, GY(x, z) - .05, z, R.u(.45, .75), R.pick(["azalea", "shrub", "shrub", "grass"])) if not any(z_[1].buffer(.8).contains(Point(x, z)) for z_ in ZONES if "stair" in z_[0]) else None)
for a in np.arange(-10, 35.5, 1.9): shrubs(DJ, [a], -9.7, Y_YD, R.u(.5, .8), R.pick(["shrub", "shrub", "azalea"]))
for v in np.arange(-9, 22, 2.1): shrubs(DJ, [35.2], v, Y_YD, R.u(.5, .75), R.pick(["shrub", "shrub", "azalea"]))
for a in np.arange(9.2, 20, 1.7): shrubs(DJ, [a], 23.0, Y_YD, .48, "shrub")
for u in np.arange(-21, -45, -2.3): shrubs(DJ, [u], 24.3 + (2.4 if u < -31 else (u + 20.5) / -14.5 * 3.0) - .2, Y_YD, .5, R.pick(["shrub", "azalea"])) if not POND.buffer(1).contains(Point(*DJ(u, 25))) else None
for a in np.arange(-55.5, -23, 2.2): shrubs(DJ, [a], -27.4, Y_YT, R.u(.5, .8), R.pick(["shrub", "azalea", "grass"])) if not (-48 < a < -44) else None

# ════════════ 먼 풍경: 강화 들판과 산, 동쪽 염하(강화 해협)와 남쪽 바다 ════════════
SEA = [(2150, -4300), (3320, -4300), (3260, -1200), (3220, 600), (3500, 1500), (5600, 2500), (5600, 5600), (-1900, 5600), (-1500, 3000), (-200, 2380), (700, 2320), (1500, 2460), (1960, 1900), (2110, 1100), (2150, 300)]; SEAP = Polygon(SEA); SEA_IN = prep(SEAP)
def HF(x, z):
    g_ = lambda cx, cz, h, sx, sz: h * math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
    h = -53.0 + 3.0 * math.sin(x * .004 + z * .003) + g_(1230, 1790, 300, 420, 330) + g_(930, 1500, 120, 380, 260) + g_(-2350, 1250, 345, 620, 640) + g_(-1750, 1750, 170, 600, 420) + g_(-1500, -2350, 300, 640, 520) + g_(-520, -2650, 270, 560, 420) + g_(780, -2300, 90, 520, 320) + g_(-900, -900, 60, 420, 260) + g_(-520, 60, 150, 330, 420) + g_(60, -620, 34, 260, 180) + g_(-60, 640, 60, 330, 220) + g_(620, 620, 26, 180, 200)
    if SEA_IN.contains(Point(x, z)): return -66.0
    d = SEAP.exterior.distance(Point(x, z)); return h if d > 260 else -60.5 + (h + 60.5) * float(sstep(0, 260, d))
def HW(x, z):
    cx, cz = min(max(x, LIM.bounds[0]), LIM.bounds[2]), min(max(z, LIM.bounds[1]), LIM.bounds[3]); d = math.hypot(x - cx, z - cz); w = 1 - float(sstep(0, 420, d)); return N(cx, cz) * w + HF(x, z) * (1 - w)
def far_c(x, z, field=True):
    h = HW(x, z); t = soft_t(x * .06, z * .06, 1.0); f = mix(H_("#4b6640"), H_("#6d8544"), float(np.clip(t * .7 + soft_t(x * .3, z * .3, 1.0) * .4, 0, 1))); i, j = math.floor((x * .96 + z * .28) / 62), math.floor((z * .96 - x * .28) / 38); r_ = abs(math.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1
    p = [H_("#93a35a"), H_("#a3ad62"), H_("#87994f"), H_("#b0a969"), H_("#9aa65c")][int(r_ * 5)] if field else mix(H_("#8f9a5a"), H_("#a8a468"), t); return mix(p, f, float(sstep(-40, -26, h)))
xs_ = sorted(set([float(round(a, 1)) for a in list(np.arange(-4000, -900, 150)) + list(np.arange(-900, -465, 48)) + list(np.arange(-465, 415.1, 40)) + list(np.arange(415, 2300, 46)) + [LIM.bounds[0], LIM.bounds[2]]])); zs_ = sorted(set([float(round(a, 1)) for a in list(np.arange(-4000, -1300, 150)) + list(np.arange(-1300, -285, 46)) + list(np.arange(-285, 335.1, 38.75)) + list(np.arange(335, 1500, 46)) + list(np.arange(1500, 2600, 100)) + [LIM.bounds[1], LIM.bounds[3]]]))
gv = {}
def fv(x, z):
    if (x, z) not in gv: gv[(x, z)] = HW(x, z) - .02
    return V(x, gv[(x, z)], z)
for a, b in zip(xs_, xs_[1:]):
    for c, d in zip(zs_, zs_[1:]):
        if a >= LIM.bounds[0] - .1 and b <= LIM.bounds[2] + .1 and c >= LIM.bounds[1] - .1 and d <= LIM.bounds[3] + .1: continue
        q = [fv(a, c), fv(a, d), fv(b, d), fv(b, c)]
        if max(p[1] for p in q) < -61: continue
        fl = a >= 400 and -1400 < c < 1500; m_ = far_c((a + b) / 2, (c + d) / 2); n_ = len(FAR.p); FAR.p += q; FAR.c += [m_] * 4 if fl else [far_c(p[0], p[2], False) for p in q]; FAR.i += [n_, n_ + 1, n_ + 2, n_, n_ + 2, n_ + 3]
BLK = []; COLS = ["c9b79a", "b5775c", "d9d2c3", "a9604a", "c4c0b5", "e0d6c4", "9fa6a8", "b98f6f", "d3c39f"]
for cx, cz, sx, sz, n_, hs in ((720, -420, 200, 150, 90, [3.6, 6.6, 6.6, 9.6, 12.6]), (560, 20, 110, 170, 34, [3.6, 3.6, 6.6]), (1150, 160, 260, 200, 36, [3.6, 3.6, 6.6]), (620, 520, 200, 160, 26, [3.6, 6.6]), (1500, -700, 300, 260, 30, [3.6, 6.6])):      # 온수리와 마을들
    for _ in range(n_):
        x, z = cx + sx * R.u(-1, 1), cz + sz * R.u(-1, 1); w_, d_ = R.u(9, 15), R.u(8, 11)
        if any(math.hypot(x - b[0], z - b[1]) < 17 for b in BLK) or LIM.buffer(20).contains(Point(x, z)): continue
        h_ = R.pick(hs); BLK.append([round(x, 1), round(z, 1), round(w_, 1), round(d_, 1), h_ + 1.0, 2 if h_ > 7 else 4, R.i(99), R.pick(COLS), R.pick([-16, 74]), round(HW(x, z) - 1.0, 1)])
for _ in range(520):                                                              # 들판과 산기슭의 둥근 숲
    a, d = R.u(0, 6.283), R.u(470, 1700); x, z = d * math.cos(a), d * math.sin(a)
    if LIM.buffer(12).contains(Point(x, z)) or SEAP.buffer(60).contains(Point(x, z)) or any(math.hypot(x - b[0], z - b[1]) < 26 for b in BLK): continue
    if HW(x, z) > -36 or R.chance(.16): r_ = R.u(13, 28); ellipsoid(FAR, (x, HW(x, z) - 1.0, z), (r_, R.u(7, 12), r_ * R.u(.7, 1.0)), R.u(0, 3), mix(CC[R.i(6)], H_("#6d8a4c"), .25), n=7, k=4)

# ════════════ 사람 ════════════
FOLK = []
for F, u, v, y, a in ((NG, -5.6, 12.6, None, .3), (NG, -6.3, 12.2, None, 2.8), (NG, 3.4, 11.0, None, 3.0), (NG, -2.6, .4, Y_NT + .30, .1), (DR, -2.6, 13.4, None, 3.1), (DR, -3.5, 13.0, None, 2.7), (DJ, -7.6, 11.4, Y_YD, 2.9), (DJ, -8.3, 11.8, Y_YD, 2.7), (DJ, 6.2, 11.4, Y_YD, 2.8), (DJ, 7.0, 11.2, Y_YD, 3.4), (YK, 3.2, 7.4, Y_YT, 3.0), (YK, -2.8, 8.0, Y_YT, 2.8), (CJ, -1.6, 5.4, Y_YD, 3.0), (CJ, -.8, 5.8, Y_YD, 2.8),
                      (SG, -2.4, 13.8, None, 1.4), (SG, 9.4, 12.6, None, 1.6), (SG, 7.0, 4.2, Y_SG, 3.1), (MN, -2.4, 4.6, Y_MN, 2.9), (MN, 1.6, 4.4, Y_MN, 3.2), (YJ, 1.5, 3.4, None, 2.8), (DW, 1.6, 9.6, Y_DW, 2.4), (DW, -5.6, 9.6, Y_DW, .6), (Fr(*GKO[0], 180), -2.4, 4.3, None, 3.1), (Fr(*GKO[0], 180), -3.2, 4.5, None, 2.9)): x, z = F(u, v); FOLK.append((x, z)); person(F, u, v, GY(x, z) if y is None else y, a)
def monk(m, x, z, y, yaw, broom=False):
    """회색 옷을 입은 스님."""
    sk = H_("#e0b48c"); gr = H_("#8f9196"); standing_person(m, x, y, z, yaw, gr, H_("#7d7f85"), skin=sk, hair=mix(sk, H_("#8a7a6c"), .35), pose=0, style="short", sleeve="long", boots=H_("#6f7075")); f = np.array([math.cos(yaw), -math.sin(yaw)]); s = np.array([-f[1], f[0]])
    if broom: a, b = V(x + f[0] * .22 + s[0] * .26, y + 1.35, z + f[1] * .22 + s[1] * .26), V(x + f[0] * .75 + s[0] * .30, y + .28, z + f[1] * .75 + s[1] * .30); m.beam(a, b, .035, .035, E["log2"]); m.beam(b, b + (b - a) * .24, .22, .07, M("#a58a56", "plain"))
monk(DT, *DJ(-10.4, 13.0), Y_YD, 2.4, True); monk(DT, *DJ(-13.0, 3.6), Y_YD, -1.2); FOLK += [DJ(-10.4, 13.0), DJ(-13.0, 3.6)]
walk = []
def stroll(P, i, j):
    a, b = np.array(P[i]), np.array(P[j]); d = b - a; walk.append((a[0], a[1], -math.atan2(d[1], d[0]), float(np.linalg.norm(d))))
stroll(off(SP, 1.1), 26, 38); stroll(off(SP, -1.1), 58, 46); stroll(off(EP, .9), 42, 52); stroll([DJ(9.0, 14.9), DJ(-6.6, 14.9)], 0, 1); stroll([DR(-6.5, 17.6), DR(13, 17.6)], 0, 1); stroll([YK(-6, 10.4), YK(5.5, 10.4)], 0, 1)
def stroll_free(P, d, lo, hi):
    """굽은 길에서 곧게 걸을 수 있는 가장 긴 토막을 찾아 산책객을 걷게 해요."""
    P = off(P, d); lp = [(q[0], q[2]) for q in GLOW["lamp"]]; T_ = [q for v in G.values() for q in v]; best = None
    for i in range(lo, hi - 3):
        for j in range(i + 3, hi):
            L = LineString([P[i], P[j]])
            if LineString(P[i:j + 1]).hausdorff_distance(L) > .7 or any(L.distance(Point(q)) < 1.05 for q in lp + T_ + FOLK): break
            if best is None or L.length > best[0]: best = (L.length, i, j)
    if best: stroll(P, best[1], best[2])
stroll_free(GP, -.3, 14, 52); _n = len(PARTS); add_walkers(PARTS, walk, R, y=0.0, ground=True)
for k in range(_n, len(PARTS)): p = PARTS[k]; PARTS[k] = (p[0], p[1], p[2], (p[3][0], p[3][1] + GY(p[3][0], p[3][2]), p[3][2]), *p[4:])
def brown(m): m.c = [mix(H_("#6b553f"), H_("#4a3a2c"), .3 + .7 * (1 - float(np.mean(c[:3])))) for c in m.c]; return m
GB = Mesh(); gull_body(GB); GB = brown(scaled(GB, 1.35)); GW = {}
for s in (-1, 1): GW[s] = Mesh(); gull_wing(GW[s], s); GW[s] = brown(scaled(GW[s], 1.35))
for k, (x, z, r_, h) in enumerate(((-60, -40, 40, 78), (60, 60, 52, 66), (-150, 40, 34, 96))):                # 산 위를 도는 솔개
    PARTS.append((f"kite{k}", "kite", GB, (x, 0, z), 0.0, {"kind": "fly", "r": r_, "h": h, "speed": .13 + .03 * k, "phase": k * 1.7}))
    for s in (-1, 1): PARTS.append((f"kite{k}w{s}", f"kw{s}", GW[s], (x, 0, z), 0.0, {"kind": "flap", "boat": f"kite{k}", "pivot": [.03, .06, .1 * s], "phase": k + (math.pi if s < 0 else 0)}))

# ════════════ 걸을 수 있는 곳 · 기억 조각 자리 ════════════
WALK = unary_union([road(SP[4:], 5.6), road(EP[7:], 4.6), road(GP, 3.0), road(WP[:26], 2.8), P_X, PLAZA, Fr(YJ.x, YJ.z, YJ.deg).rect(-5.6, 5.6, -5, 5.6), DR.rect(-3.0, 3.0, -6.4, 9.0), DR.rect(-7.3, 7.3, -1.9, 3.3), YARD.buffer(-.55), YTP.buffer(-.55), DJ.rect(-34.7, -32.0, -5.8, 1.2), SS.rect(-4.7, 4.7, -3.2, 3.9), SS.rect(-3.9, -2.4, 3.5, 21.5), DJ.rect(-7.0, 7.0, 3.8, 6.0), DJ.rect(-6.9, 6.9, -6.0, 6.0), DJ.rect(-1.6, 1.6, 5, 9), SG.rect(-12.6, 12.6, -7.2, 7.4), SG.rect(-1.6, 1.6, 6, 13), SG.rect(-6, 7.2, vS - .2, 20.2), CP.rect(-11.4, 11.4, -8.2, 8.4), MN.rect(-4.4, 4.4, -3.6, 6.4), DW.poly([(-12.4, -5.4), (9, -5.4), (9, 14.7), (-12.4, 14.7)]), SW_.rect(-1.5, 1.5, -7, 4.6), TS.rect(-9, 9, -4, 6.6), YO.rect(-9, 9, -4.6, 6.6), WC.rect(-5.6, 5.6, -3.6, 5.1), JM.rect(-10.6, 10.6, -4.6, 8.0), JM.rect(-1.3, 1.3, 7.5, 12.8), NG.rect(-4, 11.2, -12.5, -2.5), NG.rect(-6.6, 7.6, 3, 23), NG.rect(-1.4, 1.4, -4, 4), NG.rect(NGI + .4, NGO - .4, -3.0, 2.6), NGi.rect(-9.2, -7.3, 2.0, 12.5), EG.rect(-.98, .98, -3, 3), EG.rect(-3.4, 3.4, 2.1, 9), *[Point(x, z).buffer(6.4) for x, z in GKO]]).buffer(.05)
WALK = max(_pieces(WALK), key=lambda q: q.area).simplify(.2); print("walk area", round(WALK.area))
for ring in [WALK.exterior] + [r for r in WALK.interiors if Polygon(r).area > 6]:
    c = [(round(a, 2), round(b, 2)) for a, b in ring.coords]; FENCES += [[*a, *b, -30.0, 90.0] for a, b in zip(c, c[1:])]
def at(F, u, v, y=None): x, z = F(u, v); return sp(x, GY(x, z) if y is None else y, z)
SPOTS.update({"start": at(NG, -3.6, 22.5), "gate": at(NG, -3.0, 0, Y_NG), "f-wall": at(NG, -1.4, 9.0), "f-ginkgo": at(Fr(*GKO[0], 180), 0, 5.4), "f-name": at(DR, -4.6, 11.0), "f-old": at(DJ, -8.4, 18.6, Y_YD), "f-hall": at(DJ, -4.6, 10.6, Y_YD), "f-nabu": at(DJ, 11.6, 10.4, Y_YD), "f-yaksa": at(YK, -3.0, 7.0, Y_YT), "f-bell": at(CJ, .6, 4.6, Y_YD), "f-sago": at(SG, 0, 3.6, Y_SG), "f-yang": at(MN, 2.9, 4.6, Y_MN)})
NIGHT = {"glow": {k: v for k, v in GLOW.items() if v}, "warm": WARM, "spots": [{"at": sp(*(lambda p: (p[0], Y_NG + .2, p[1]))(NG(-3.5, 15))), "to": sp(NG.x, Y_NT + 2.5, NG.z), "color": "#ffdca8", "power": 1.0}, {"at": sp(*(lambda p: (p[0], Y_YD + .3, p[1]))(DJ(-9.4, 11.6))), "to": sp(0, Y_HP + 3.4, 0), "color": "#ffd9a0", "power": 1.0}, {"at": sp(*(lambda p: (p[0], Y_PL + .3, p[1]))(DR(5.0, 15.5))), "to": sp(DR.x, Y_YD + 2.6, DR.z), "color": "#ffdca8", "power": .9}]}
# 염하 건너 김포, 초지대교, 동검도, 멀리 영종도 — 방향은 실제와 같고, 잘 보이게 가까이 당긴 어림이에요
FARV = {"from": [0, 0], "seaY": -59.0, "mist": .16, "sea": [[int(a), int(b)] for a, b in SEA], "seaColor": "#4f8199",
        "islands": [{"x": 4700, "z": -1700, "rx": 1550, "rz": 3000, "h": 74, "yaw": 0}, {"x": 4300, "z": 120, "rx": 1050, "rz": 760, "h": 96, "yaw": .3}, {"x": 4500, "z": -2600, "rx": 900, "rz": 900, "h": 210, "yaw": 0}, {"x": 1560, "z": 3150, "rx": 470, "rz": 320, "h": 150, "yaw": .3}, {"x": 250, "z": 5200, "rx": 1700, "rz": 460, "h": 210, "yaw": .1}, {"x": 3300, "z": 4700, "rx": 1500, "rz": 420, "h": 96, "yaw": -.3}],
        "bridge": {"line": [[2090, 250], [2700, 330], [3330, 420]], "y": 26, "pylons": []}}
def near_cam(F, half, a, b, dist, hold, grow=1.0, both=False):
    """문간·누각을 지날 때 카메라를 잠깐 당겨요 (walk-3d.js camNear). a~b: 절 안쪽(-v)으로 잰 거리."""
    o, q = np.array(F(0, 0)), np.array(F(0, -1)); d = q - o; return {"at": [round(float(v), 2) for v in o], "dir": [round(float(v), 4) for v in d], "half": half, "from": a, "to": b, "dist": dist, "hold": hold, "grow": grow, **({"both": 1} if both else {})}
NEARC = [near_cam(NG, 3.6, -9.5, 9.5, 3.2, 3.2, both=True), near_cam(EG, 3.4, -9.5, 9.5, 3.2, 3.2, both=True), near_cam(DR, 7.0, 6.2, 13.5, 3.2, 6.4), near_cam(SG, 7.5, -5.4, 4.5, 2.6, -3.6)]
extras = {"spots": SPOTS, "water": -90.0, "minWalkY": -6.0, "cell": .5, "twoDeck": [[round(float(a), 2) for a in t] for t in TWODECK], "fences": FENCES, "ground": False, "backdrop": "none", "camCollide": True, "camMax": 16.0, "signs": SIGNS, "camNear": NEARC, "night": NIGHT, "blocks": BLK, "fogAt": [2200, 13000], "viewFar": 1.3, "camFar": 9000, "farView": FARV}

def check_people():
    """산책객이 사람·안내판·나무·건물에 부딪치지 않는지, 사람끼리 겹치지 않는지 0.5 m 마다 재요."""
    T_ = [q for v in G.values() for q in v]; sg_ = [(d["at"][0], d["at"][2]) for d in SIGNS]; lp = [(q[0], q[2]) for q in GLOW["lamp"]]; bad = []
    for n_, (x, z, yaw, L) in enumerate(walk):
        for t in np.arange(0, L + .01, .5):
            p = (x + math.cos(yaw) * t, z - math.sin(yaw) * t); d = min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in FOLK + sg_ + lp); e = min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in T_)
            if d < .95 or e < 1.0 or not WALK.contains(Point(p)): bad.append((n_, round(float(t), 1), round(d, 2), round(e, 2), WALK.contains(Point(p))))
    for i, a in enumerate(FOLK):
        d = min(math.hypot(a[0] - b[0], a[1] - b[1]) for j, b in enumerate(FOLK) if j != i); e = min(math.hypot(a[0] - q[0], a[1] - q[1]) for q in T_); s_ = min(math.hypot(a[0] - q[0], a[1] - q[1]) for q in sg_ + lp)
        if d < .6 or e < .9 or s_ < .55: bad.append(("person", i, round(d, 2), round(e, 2), round(s_, 2)))
    for k, v in SPOTS.items():
        e = min(math.hypot(v[0] - q[0], v[2] - q[1]) for q in T_ + FOLK + sg_)
        if e < 1.0 and k != "gate": bad.append((k, round(e, 2)))
    print("people check", bad)
def check_glow():
    """등불로 잘못 읽힐 색(선형 색 기준)이 있는지 살펴요."""
    bad = {}
    for nm, m in (("walk", W), ("hall", B), ("in", IN), ("detail", DT)):
        c = np.array([q[:3] for q in m.c], float); u = np.unique(np.round(c, 4), axis=0); l = np.where(u <= .04045, u / 12.92, ((u + .055) / 1.055) ** 2.4); r = np.maximum(l[:, 0], 1e-6); hit = (r > .42) & (l[:, 1] / r > .82) & (l[:, 1] / r < .97) & (l[:, 2] / r > .27) & (l[:, 2] / r < .6)
        if hit.any(): bad[nm] = ["#%02x%02x%02x" % tuple(int(round(v * 255)) for v in q) for q in u[hit][:8]]
    print("glow colours", bad)

def save_all(out):
    groups = [(W, "jeondeung-walk", "1", 110.0), (B, "jeondeung-hall", "1", 110.0), (IN, "jeondeung-nowalk-in", "1", 200.0), (DT, "jeondeung-nowalk-detail", "0", 110.0), (FAR, "jeondeung-nowalk-far", "0", 700.0)]
    bake = {n: b for _, n, b, _ in groups}; p0 = glbkit._pack
    def tuned(mesh, name): os.environ["GLB_BAKE"] = "0" if os.environ.get("JD_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); os.environ["GLB_AO_POINTS"] = "500000"; return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, t) for m, n, _, t in groups if len(m.i)], out, "jeondeung-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "jeondeung-movers.glb"), "jeondeung movers", extras)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "jeondeung.glb"
    for n_, m_ in (("walk", W), ("hall", B), ("in", IN), ("detail", DT), ("far", FAR)): print("tris", n_, len(m_.i) // 3)
    check_glow(); check_people(); save_all(out); print("spots", SPOTS); print("blocks", len(BLK), "fences", len(FENCES), "signs", len(SIGNS))
