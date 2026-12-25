"""강화 원도심 '걸어 보기' 장면을 코드로 만듭니다: 고려궁지(승평문·이방청·동헌·외규장각·동종각) – 용흥궁공원 – 성공회 강화성당 – 용흥궁. (AI 생성 아님, 2026-12-23)

실제 사진과 지도(OpenStreetMap 길·건물 자리)를 보고 자리와 방향을 맞춘 어림 모형이에요. 사진은 넣지 않았어요.
- 좌표: 원점 = 동경 126.4848, 북위 37.7494. x = 동쪽, z = 남쪽, y = 위(m, 강화대로 쪽 낮은 길 = 0). 길·건물 자리와 방위는 지도와 같아요. 높이는 사진으로 어림했어요.
- 고려궁지: 세 갈래 돌계단 위 승평문(3칸 팔작), ㄷ자 이방청, 동헌 명위헌(8칸), 외규장각(5칸), 강화동종각, 나무 울타리를 두른 잔디 비탈
- 용흥궁공원: 심도직물 굴뚝, 순절비각, 3·1운동 기념비, 층층 화단
- 성공회 강화성당: 자연석 축대와 돌계단, 외삼문, 종이 걸린 내삼문, 2층 지붕의 바실리카식 한옥 성당(안에 들어갈 수 있어요), 사제관
- 용흥궁: 행랑채와 솟을대문, ㄱ자 안채·사랑채, 우물, 비각
사용: FOLIAGE=1 python make_walk_ganghwa.py ../assets/walk/ganghwa.glb
"""
import os, sys, math, json
import shapely
import numpy as np
os.environ.setdefault("FOLIAGE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import unary_union, triangulate
from shapely.prepared import prep
from scipy.interpolate import RBFInterpolator
import glbkit
from glbkit import Mesh, hexcol, save_parts, save_tile_groups, tree_mark, bush_mark
from walkkit import Rand, add_walkers, crowd_person, car, bench, lamp, tuft, wildflower, cloth_flag, soft_t, gull_body, gull_wing, scaled
from figures import ellipsoid
from dapdong_kit import M, mix, shade, tint
import hanok_kit as K
from hanok_kit import V, C, Face, box, put, hall, Roof, bay, leaf, plaque, tile_wall, PAL

R = Rand(1232); W, B, IN, CEIL, DT, FAR = (Mesh() for _ in range(6)); PARTS, SIGNS, FENCES, TWODECK, STEAM = [], [], [], [], []
GLOW = {"lamp": [], "ball": [], "red": []}; WARM = []; SPOTS = {}
H_ = hexcol
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
def sstep(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Fr:
    """돌린 자리: (u, v) → (x, z). yaw = 위에서 볼 때 시계 방향(도). u = 가로(정면을 마주 볼 때 왼→오른), v = 앞쪽."""
    def __init__(s, x, z, deg): s.x, s.z, s.a = x, z, math.radians(deg); s.c, s.s = math.cos(s.a), math.sin(s.a)
    def __call__(s, u, v): return (s.x + u * s.c - v * s.s, s.z + u * s.s + v * s.c)
    def inv(s, x, z): dx, dz = x - s.x, z - s.z; return dx * s.c + dz * s.s, -dx * s.s + dz * s.c
    def rect(s, u0, u1, v0, v1): return Polygon([s(u0, v0), s(u1, v0), s(u1, v1), s(u0, v1)])
    def poly(s, P): return Polygon([s(*p) for p in P])
    def yaw(s, n=(0, 1)): d = np.array(s(*n)) - np.array(s(0, 0)); return math.atan2(d[0], d[1])                      # 글자판·사람이 보는 쪽(0 = +z)

# ════════════ 자리 (지도에서 잰 값) ════════════
GATE = Fr(54.5, -181.5, 22); IBC = Fr(19.9, -207.2, 21); DHN = Fr(80.5, -239.7, 25); OGJ = Fr(53.2, -274.5, 27); BELL = Fr(-6.5, -243.0, 22)
CH = Fr(123.5, 91.0, -48.2); OUTG = Fr(107.5, 113.0, 31); ING = Fr(110.2, 105.9, 41.8)
YH = Fr(80.0, 167.0, 14)
Y_GATE, Y_IB, Y_DH, Y_OG, Y_BELL = 20.6, 22.6, 27.0, 30.6, 26.6
Y_CH, Y_OUT, Y_IN = 12.0, 11.0, 11.6
Y_YL, Y_YU = 3.2, 5.0

# ════════════ 땅 높이 ════════════
_ctl = [(-37, 250, 0), (-13, 161, 2), (4, 100, 3.6), (25, 24, 5.6), (43, -36, 8.6), (43, -55, 9.4), (37, -144, 13.6), (33, -162, 14.6), (2, -172, 15.4), (-12, -192, 16.4), (-60, -197, 15.2), (-106, -187, 14), (-100, -9, 4.4), (-47, 6, 4.9), (40, 26, 5.9),
        (100, 30, 6.4), (152, 34, 7.6), (172, 39, 7.6), (192, 48, 7.2), (165, 73, 7.3), (140, 100, 6.6), (123, 118, 5.8), (109, 126, 5.2), (98, 127, 4.7), (75, 121, 4.1), (50, 115, 3.8), (24, 120, 3.4), (-44, 110, 2.8), (-130, 100, 2.0), (-16, 171, 1.8), (15, 180, 2.0), (58, 183, 2.5), (85, 189, 2.8), (136, 202, 3.2), (192, 213, 3.0),
        (70, 60, 5.2), (45, 90, 4.4), (92, 60, 6.2), (92, 100, 5.4), (140, 60, 8.4), (125, 70, 9.6), (62, 145, 3.4), (60, 165, 2.6), (102, 150, 4.6), (95, 140, 4.9), (115, 170, 4.0), (120, 140, 5.0),
        (47, -164, 14.6), (60, -168, 16.6), (54, -186, 20.6), (30, -190, 20.6), (62, -205, 22.0), (62, -222, 23.4), (62, -245, 25.6), (60, -262, 28.0), (20, -225, 23.4), (0, -215, 21.8), (-20, -225, 21.4), (-8, -236, 25.0), (20, -255, 27.4), (85, -222, 24.4), (105, -225, 24.6), (100, -190, 19.2), (85, -160, 15.6), (75, -147, 14.2),
        (55, -290, 32.6), (80, -270, 30.6), (30, -290, 32.0), (0, -270, 29.5), (-30, -260, 25.0), (-52, -273, 24), (-106, -321, 27), (120, -260, 30), (60, -330, 41), (0, -330, 37), (130, -320, 42), (-60, -360, 38), (60, -390, 54), (150, -390, 54), (0, -390, 47),
        (115, -133, 13.4), (156, -112, 12.4), (209, -115, 12.6), (110, -75, 11.4), (70, -100, 12.4), (150, -60, 10.6), (190, -180, 20), (190, -260, 32), (240, -150, 16), (-150, -100, 9), (-150, 0, 3.6), (-150, 200, .6), (-150, -250, 22), (-150, -380, 32), (240, -380, 46), (240, 100, 5), (240, 250, 1.5), (100, 250, 1.4), (-150, 250, 0), (240, -30, 9), (20, 230, 1), (-90, 60, 3.4), (-90, -60, 7.6), (-60, -120, 11), (0, -100, 11), (0, -60, 8.6), (0, 60, 4.2)]
_a = np.array(_ctl, float); _rbf = RBFInterpolator(_a[:, :2], _a[:, 2], kernel="thin_plate_spline", smoothing=2.0)
GX0, GX1, GZ0, GZ1, GS = -160.0, 252.0, -400.0, 262.0, 2.0
_gx, _gz = np.arange(GX0, GX1 + .1, GS), np.arange(GZ0, GZ1 + .1, GS); _XX, _ZZ = np.meshgrid(_gx, _gz); _HH = _rbf(np.c_[_XX.ravel(), _ZZ.ravel()]).reshape(_XX.shape)
def N(x, z):
    """길과 비탈의 바탕 땅 높이."""
    i = min(max((x - GX0) / GS, 0), len(_gx) - 1.001); j = min(max((z - GZ0) / GS, 0), len(_gz) - 1.001); a, b = int(i), int(j); s, t = i - a, j - b
    return float((_HH[b, a] * (1 - s) + _HH[b, a + 1] * s) * (1 - t) + (_HH[b + 1, a] * (1 - s) + _HH[b + 1, a + 1] * s) * t)

# ════════════ 색 ════════════
E = dict(asph=H_("#7c8085"), asph2=H_("#868a8f"), lane=H_("#e9e8e2"), yellow=H_("#d9a93a"), walk=M("#c9c4ba", "slab"), bpave=M("#a9695a", "bpave"), bpave2=M("#b27a66", "bpave"), curb=M("#b9b5aa", "stone"), lawn=M("#7f9a48", "turf"), lawn2=M("#6d8a3c", "turf"), lawn3=M("#93a653", "turf"),
         soil=H_("#a08a6a"), soil2=H_("#8f7a5c"), dirt=M("#b5a183", "stucco"), dirt2=M("#a6927a", "stucco"), slab=M("#bcb7ab", "slab"), step=M("#cfc8b8", "stone"), step2=M("#c2bbab", "stone"), rail=M("#7a5a3e", "hwood"), rail2=M("#6a4c33", "wood"), iron=M("#3a3d40", "plain"), yard=M("#a39c90", "stucco"))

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
def surface(m, poly, hf, cf, step=2.0):
    if poly.is_empty: return
    x0, z0, x1, z1 = poly.bounds; PP = prep(poly); idx = {}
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
                    m.i += a if s < 0 else [a[0], a[2], a[1]]
ZONES = []                                                                    # (이름, 다각형, 높이 함수, 색 함수, 옆면 색, 칸 크기) — 앞에 넣은 것이 위
def zone(name, poly, hf, cf, wall=None, step=2.0, draw=True):
    hf_ = hf if callable(hf) else (lambda x, z, h=hf: h); cf_ = cf if callable(cf) else (lambda x, z, c=cf: c); ZONES.append([name, poly.buffer(0), hf_, cf_, wall, step, draw])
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

# ── 계단: 발판을 하나씩 놓고, 그 아래 땅은 감춰요
def stairs(m, F, u0, u1, v_top, y_top, y_bot, run, col=None, rail=None, cheeks=True, name="stair", land=()):
    """F 자리에서 v_top(위 끝)부터 앞(+v)으로 내려가는 계단. 돌려주는 값: 아래 끝 v."""
    n = max(2, int(math.ceil((y_top - y_bot) / .172))); r = (y_top - y_bot) / n; t = Mesh(); v = v_top; tops = [(v_top, y_top)]
    for k in range(n):                                                          # k 번째 디딤판(위에서부터 한 칸씩 낮아짐)
        y = y_top - r * (k + 1); d = run + (1.5 if k in land else 0)
        if k < n - 1: lo_ = min(y - 2.3, *(N(*F(u_, v_)) - 1.6 for u_ in (u0, u1) for v_ in (v, v + d))); box(t, u0 - (.31 if cheeks else 0), u1 + (.31 if cheeks else 0), lo_, y - .14, v, v + d, C["stone2"]); box(t, u0, u1, y - .16, y, v, v + d, col or (E["step"] if k % 2 else E["step2"]))
        v += d if k < n - 1 else 0; tops.append((v, y))
    if cheeks:
        for u in (u0 - .17, u1 + .17):
            K_ = [tops[0]] + [q_ for i_ in range(1, len(tops) - 1) for q_ in ([tops[i_], tops[i_ + 1]] if abs((tops[i_ + 1][0] - tops[i_][0]) - run) > .3 else [])] + [tops[-1]]
            for a, b in zip(K_, K_[1:]):
                if b[0] - a[0] > 1e-6: t.beam(V(u, a[1] - .02, a[0] - .02), V(u, b[1] - .02 + (r if b is K_[-1] else 0), b[0] + .02), .34, .62, C["stone"])
    if rail:
        for u in rail:
            a, b = tops[0], tops[-1]; L = b[0] - a[0]; q = max(2, int(L / 1.8)); pts = [V(u, float(np.interp(a[0] + L * i / q, [p[0] for p in tops], [p[1] for p in tops])), a[0] + L * i / q) for i in range(q + 1)]
            for p in pts: t.beam(p, p + V(0, .95, 0), .05, .05, E["iron"])
            for p, q_ in zip(pts, pts[1:]): t.beam(p + V(0, .95, 0), q_ + V(0, .95, 0), .06, .06, E["iron"]); t.beam(p + V(0, .5, 0), q_ + V(0, .5, 0), .035, .035, E["iron"])
    put(m, t, F.x, 0, F.z, F.a); zone(name, F.rect(u0 - .3, u1 + .3, v_top, v + .02), lambda x, z: float(np.interp(F.inv(x, z)[1], [p[0] for p in tops], [p[1] for p in tops])) - .75, E["soil"], None, 2.0, False)
    return v
def shrubs(F, us, v, y, r=.55, kind="shrub"):
    for u in us: x, z = F(u, v); bush_mark(W, x, y if y is not None else GY(x, z), z, r * R.u(.85, 1.15), kind)
def person(F, u, v, y, look=0.0, **kw): x, z = F(u, v); crowd_person(DT, x, z, F.yaw() + look - math.pi / 2, R, y=y, **kw)
def sign(t, F, u, y, v, w, h, look=0.0, s=None, **kw): x, z = F(u, v); d = {"t": t, "at": sp(x, y, z), "yaw": round(F.yaw() + look, 4), "w": w, "h": h, "bg": "#f1ead6", "fg": "#2a2a2a"}; (d.update(s=s) if s else None); d.update(kw); SIGNS.append(d)
def info_board(F, u, v, t, s, look=0.0, w=1.5, h=.95, y=None):
    """비스듬한 안내판."""
    x, z = F(u, v); g = GY(x, z) if y is None else y; G = Fr(x, z, math.degrees(F.a) - math.degrees(look)); q = Mesh()
    for a in (-w * .38, w * .38): box(q, a - .05, a + .05, -.1, .95, -.05, .05, E["iron"])
    box(q, -w / 2 - .05, w / 2 + .05, .75, .82 + h, -.05, .03, M("#5b4636", "plain")); put(W, q, x, g, z, G.a); sign(t, G, 0, g + .79 + h / 2, .05, w - .04, h - .04, 0.0, s, bg="#f4efe2", fg="#4a3324", edge="#8a6a4a")
def named(t, F, u, y, v, w, h, look=0.0, bg="#1e2226", fg="#f3efe4", edge="#c9a24a", tilt=0): sign(t[::-1], F, u, y, v, w, h, look, None, bg=bg, fg=fg, edge=edge, brush=1)

# ════════════ 1. 고려궁지 ════════════
# 승평문: 3칸 × 2칸 팔작지붕, 붉은 널문
zone("gateT", GATE.rect(-7.2, 7.2, -4.6, 3.7), Y_GATE, E["slab"], C["ashlar"], 1.8)
vG = stairs(W, GATE, -5.4, 5.4, 3.7, Y_GATE, 14.75, .34, land=(11, 23), name="gstair")
for u in (-1.75, 1.75):                                                           # 계단을 세 갈래로 나누는 넓은 돌띠
    n_ = 34; rr_ = (Y_GATE - 14.75) / math.ceil((Y_GATE - 14.75) / .172); pts, v_, y_ = [(3.7, Y_GATE)], 3.7, Y_GATE
    for k in range(int(round((Y_GATE - 14.75) / rr_)) - 1):
        y_ -= rr_; d_ = .34 + (1.5 if k in (11, 23) else 0)
        if d_ > 1: pts.append((v_, y_ + .02)); pts.append((v_ + d_, y_ + .02))
        v_ += d_
    pts.append((v_, y_ - rr_ + .05)); q = Mesh(); [q.beam(V(u, a[1] - .10, a[0]), V(u, b[1] - .10, b[0]), .46, .36, E["step2"]) for a, b in zip(pts, pts[1:])]; put(W, q, GATE.x, 0, GATE.z, GATE.a)
g = Mesh(); xs, zs = (-4.8, -1.7, 1.7, 4.8), (-2.3, 0, 2.3)
hall(g, xs, zs, .32, 3.5, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", rh=3.0, E=1.5, base=.30, pr=.20, baseout=1.25, steps=(), lift=.62, step=.34)
for i in range(3):                                                             # 가운데 줄의 널문: 가운데 칸은 열려 있어요
    F = Face((xs[i], 0), (xs[i + 1], 0), (0, 1)); F.bar(g, .2, F.w - .2, 3.0, 3.40, -.08, .08, C["red"], True); n_ = 12
    for k in range(1, n_): x = .2 + (F.w - .4) * k / n_; F.bar(g, x - .03, x + .03, 3.02, 3.4, -.10, .10, C["green"], True)
    if i != 1:
        for k in range(2): a, b = .22 + k * (F.w - .44) / 2, .22 + (k + 1) * (F.w - .44) / 2 - .02; F.bar(g, a, b, .34, 3.0, -.05, .05, C["red"], True); [F.bar(g, a, b, y, y + .10, .05, .085, C["red2"]) for y in (.8, 1.7, 2.6)]
    else:
        for s in (-1, 1):
            q = Mesh(); box(q, -.05, .05, .34, 3.0, 0, 1.5, C["red"]); [box(q, .05, .085, y, y + .1, .02, 1.48, C["red2"]) for y in (.8, 1.7, 2.6)]
            put(g, q, s * 1.52, 0, -1.52, 0)
put(B, g, GATE.x, Y_GATE, GATE.z, GATE.a); TWODECK.append([GATE.x, GATE.z, 7.0]); named("昇平門", GATE, 0, Y_GATE + 3.62, 2.74, 1.9, .72)
info_board(GATE, 8.0, vG + 3.2, "강화 고려궁지", "사적 · 고려의 임시 수도 강화도", 0.0, 2.2, 1.25, y=14.4)
# 매표소(기와지붕 작은 집)와 화단
g = Mesh(); hall(g, (-1.9, 0, 1.9), (-1.4, 1.4), .3, 2.6, ("win2", "door2"), ("wall", "wall"), ("wall",), ("wall",), "palace", rh=1.7, E=.9, base=.25, pr=.12, baseout=.5, steps=(), brackets=False, lift=.3); TK = Fr(66.5, -160.5, 10); put(B, g, TK.x, 15.7, TK.z, TK.a); zone("ticket", TK.rect(-3, 3, -2.4, 3.2), 15.7, E["slab"], C["ashlar"])
sign("매표소", TK, 0, 18.25, 1.62, 1.3, .36, bg="#2f5c4d", fg="#ffffff", edge="#2f5c4d")
for u in (-.95, .95):                                                             # 계단 가운데 꽃 화분 둘
    x, z = GATE(u * 1.2, 3.7 + 12 * .34 + .7); y = Y_GATE - (Y_GATE - 14.75) * 12 / 35 + .02; W.cyl((x, z), .34, .46, y - .02, y + .42, C["iron"], seg=12, top=E["soil2"]); [wildflower(DT, x + R.u(-.3, .3), y + .42, z + R.u(-.3, .3), R, R.pick([H_("#c8385a"), H_("#e9a23a"), H_("#b04a8f")])) for _ in range(9)]
# 이방청: ㄷ자 집과 마당. 바깥쪽(동쪽 길가)에 계단 오르는 문
ib = Mesh(); KX = 2.35
def ib_bays(n, door): return tuple("door4" if i in door else ("win4" if i % 3 != 2 else "wall") for i in range(n))
xs = tuple(-13.2 + 2.4 * i for i in range(12)); hall(ib, xs, (-2.9, 0, 2.9), 1.25, 2.75, ("wall",) + ("door4", "win4", "door4", "door4", "win4", "door4", "win4", "door4", "win4") + ("wall",), ("wall", "win4") * 5 + ("wall",), ("wall", "wall"), ("wall", "wall"), "palace", rh=2.7, E=1.25, base=.65, pr=.15, steps=((-3.6, 1.8), (6.0, 1.8)), lift=.48, brackets=False, fly=False)
put(B, ib, *(lambda q: (q[0], Y_IB - .05, q[1]))(IBC(0, 0)), IBC.a)
wg = Mesh(); zk = tuple(-8.4 + 2.4 * i for i in range(8)); hall(wg, zk, (-2.6, 0, 2.6), .92, 3.03, ("win4", "door4", "win4", "open", "win4", "door4", "wall"), ("wall", "win4", "door4", "open", "door4", "win4", "wall"), ("wall", "wall"), ("wall", "wall"), "palace", rh=2.5, E=1.2, base=.65, pr=.15, steps=((0.0, 2.0),), steps_back=((0.0, 2.2),), lift=.46, floor=True, brackets=False, fly=False)
RW = Fr(*IBC(10.6, 10.6), 21 + 90); put(B, wg, RW.x, Y_IB - .05, RW.z, RW.a)                                          # 오른쪽 날개: 앞(+v)이 마당(서쪽)
lw = Mesh(); zk = tuple(-6.6 + 2.2 * i for i in range(7)); hall(lw, zk, (-2.4, 0, 2.4), 1.25, 2.6, ("win4", "door4", "wall", "door4", "win4", "wall"), ("wall", "win4", "wall") * 2, ("wall", "wall"), ("wall", "wall"), "palace", rh=2.4, E=1.2, base=.65, pr=.15, steps=((-2.2, 1.6),), lift=.46, brackets=False, fly=False)
LW = Fr(*IBC(-11.0, 10.0), 21 - 90); put(B, lw, LW.x, Y_IB - .05, LW.z, LW.a)
RWO = Fr(*RW(0, 0), 21 + 270); stairs(W, RWO, -1.6, 1.6, 5.2, Y_IB, N(*RWO(0, 7.4)) + .03, .34, name="ibstair"); zone("ibporch", RWO.rect(-2.2, 2.2, 3.0, 5.2), Y_IB, E["slab"], C["ashlar"]); TWODECK += [[*RW(0, 0), 6.0]]
zone("ibcourt", IBC.rect(-14.8, 14.9, -4.6, 21.5), Y_IB, soft(E["dirt"], E["dirt2"], .7), C["ashlar"], 2.4)
tile_wall(W, [IBC(-13.6, 20.6), IBC(7.6, 20.6)], lambda x, z: Y_IB, 1.5, body=C["rubble"], upper=C["white"])
# 이방청 마당: 큰 느티나무, 널돌 길
zone_ibpath = IBC.rect(-1.0, 1.0, 3.9, 20); ZONES.insert(len(ZONES) - 1, ["ibpath", IBC.rect(5.0, 7.0, 3.9, 14).union(IBC.rect(0, 7.2, 10.0, 11.4)), lambda x, z: Y_IB + .03, lambda x, z: E["slab"], C["stone"], 2.0, True])
# 동헌(명위헌): 8칸 × 3칸 팔작
zone("dhT", DHN.rect(-12.4, 12.4, -6.4, 7.6), Y_DH, soft(E["dirt"], E["dirt2"], .7), C["ashlar"], 2.4)
vD = stairs(W, DHN, -1.5, 1.5, 7.6, Y_DH, N(*DHN(0, 10.6)) + .02, .34, name="dstair")
g = Mesh(); xs = tuple(-9.6 + 2.4 * i for i in range(9)); hall(g, xs, (-3.9, -1.3, 1.3, 3.9), .95, 3.0, ("win4", "door4", "door4", "door4", "door4", "door4", "door4", "win4"), ("wallY", "wallY", "win4", "wallY", "wallY", "win4", "wallY", "wallY"), ("wallY",) * 3, ("wallY",) * 3, "palace", rh=3.5, E=1.45, base=.55, pr=.18, round_=False, steps=((-2.4, 1.9), (2.4, 1.9)), lift=.6)
put(B, g, DHN.x, Y_DH, DHN.z, DHN.a); named("明威軒", DHN, 0, Y_DH + 3.78, 4.40, 2.0, .74, bg="#efe6cf", fg="#1e1a16"); info_board(DHN, 7.6, 6.4, "강화유수부 동헌", "고을 일을 보던 관청 · 명위헌", 0.0, 1.5, .95, y=Y_DH)
# 외규장각: 5칸(앞에 툇칸) × 3칸, 넓은 돌계단
zone("ogT", OGJ.rect(-9.4, 9.4, -6.4, 7.4), Y_OG, E["slab"], C["ashlar"], 2.0)
vO = stairs(W, OGJ, -2.6, 2.6, 7.4, Y_OG, N(*OGJ(0, 14.5)) + .04, .36, name="ostair")
g = Mesh(); xs = (-5.75, -3.45, -1.25, 1.25, 3.45, 5.75); hall(g, xs, (-3.7, -1.2, 1.3, 3.7), .8, 3.05, ("door4", "door4", "door4o", "door4", "door4"), ("wallY",) * 5, ("wallY",) * 2, ("wallY",) * 2, "palace", rh=3.6, E=1.6, base=.55, pr=.19, toe=2.4, steps=((0, 2.6),), lift=.66, step=.34)
for s in (-1, 1):                                                               # 서가와 의궤 상자(문틈으로 보여요)
    for v in (-2.9,):
        for y in (.95, 1.45, 1.95, 2.45): box(g, s * 1.0 if s > 0 else -5.2, 5.2 if s > 0 else -1.0, y, y + .05, v - .35, v + .35, C["hwood_dk"]); [box(g, u, u + .34, y + .05, y + .36, v - .26, v + .26, M(R.pick(["#5a7a5a", "#7a3f34", "#c8b080", "#4a5a7a"]), "plain")) for u in np.arange(1.1 if s > 0 else -5.1, 5.0 if s > 0 else -1.4, .42)]
put(B, g, OGJ.x, Y_OG, OGJ.z, OGJ.a); TWODECK.append([*OGJ(0, 0), 8.0]); named("外奎章閣", OGJ, 0, Y_OG + 3.70, 4.25, 2.2, .72); info_board(OGJ, -4.2, 6.6, "외규장각", "왕실 책을 보관하던 도서관", 0.0, 1.3, .85, y=Y_OG); info_board(OGJ, 4.2, 6.6, "돌아온 의궤", "1866년에 빼앗기고 2011년에 돌아왔어요", 0.0, 1.3, .85, y=Y_OG)
# 강화동종각
zone("bellT", BELL.rect(-5.6, 5.6, -4.2, 5.6), Y_BELL, E["slab"], C["ashlar"], 2.0)
vB = stairs(W, BELL, -1.3, 1.3, 5.6, Y_BELL, N(*BELL(0, 7.6)) + .03, .34, name="bstair")
g = Mesh(); xs = (-2.9, -1.0, 1.0, 2.9); hall(g, xs, (-2.0, 0, 2.0), .75, 2.9, ("sal",) * 3, ("sal",) * 3, ("sal",) * 2, ("sal",) * 2, "palace", rh=2.6, E=1.25, base=.6, pr=.16, steps=((0, 1.8),), lift=.5, step=.34)
prof = [(.02, 2.62), (.34, 2.58), (.52, 2.40), (.60, 2.0), (.66, 1.5), (.72, 1.15), (.76, .98), (.74, .92)]; BC = M("#4a5148", "dome")
for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
    for k in range(20): a, b = 2 * np.pi * k / 20, 2 * np.pi * (k + 1) / 20; g.quad(V(r0 * np.cos(a), y0, r0 * np.sin(a)), V(r0 * np.cos(b), y0, r0 * np.sin(b)), V(r1 * np.cos(b), y1, r1 * np.sin(b)), V(r1 * np.cos(a), y1, r1 * np.sin(a)), BC)
for y in (1.22, 1.9, 2.32): g.cyl((0, 0), .78 - (y - .98) * .10 if y < 2 else .60, .775 - (y - .98) * .10 if y < 2 else .60, y, y + .05, shade(BC, .2), seg=20)
g.beam(V(0, 2.62, 0), V(0, 3.0, 0), .10, .10, shade(BC, .2)); g.beam(V(-2.7, 3.02, 0), V(2.7, 3.02, 0), .22, .24, C["red2"]); g.beam(V(1.05, 1.32, 0), V(2.5, 1.32, 0), .22, .22, C["wood_dk"]); [g.beam(V(u, 1.4, 0), V(u, 3.0, 0), .025, .025, C["black"]) for u in (1.3, 2.3)]
put(B, g, BELL.x, Y_BELL, BELL.z, BELL.a); named("江華銅鐘閣", BELL, 0, Y_BELL + 3.46, 2.42, 1.9, .5); info_board(BELL, 4.6, 5.0, "강화동종", "성문을 여닫는 시각을 알리던 종", 0.0, 1.3, .9, y=Y_BELL)
# 고려궁지 안의 길(널돌)
HX = [(GATE(0, -4.6)), (57.5, -192.0), (60.2, -205.0), (60.5, -222.0), (60.8, -238.0), OGJ(0, 13.8)]
PATHS = [road(HX, 2.6), road([(60.4, -198.5), RWO(0, 7.0)], 2.4), road([(60.6, -226.0), DHN(0, 10.2)], 2.4), road([(60.6, -229.5), (40, -231.5), (18, -231.0), BELL(0, 7.4)], 2.2), OGJ.rect(-3.2, 3.2, 12.0, 15.6)]
zone("gpath", unary_union(PATHS), lambda x, z: N(x, z) + .02, soft(E["slab"], shade(E["slab"], .10), 1.2), C["stone"], 2.0)
GUNG = Polygon([(38, -160), (30, -167), (14, -177), (0, -190), (-8, -199), (-20, -222), (-36, -254), (-20, -276), (10, -292), (45, -300), (84, -290), (104, -262), (112, -230), (104, -196), (92, -170), (76, -154), (56, -153)])
def lawn_c(x, z): return mix(mix(E["lawn"], E["lawn2"], soft_t(x, z, .5)), E["lawn3"], .6 * soft_t(x + 70, z, .22))
zone("plaza", Polygon([(30, -166), (37, -150), (50, -148.6), (72, -150), (76, -157), (66, -166), GATE(6.6, vG - 4), GATE(6.4, vG), GATE(-6.4, vG), GATE(-6.6, vG - 3), (38, -171)]), lambda x, z: N(x, z) + .02, soft(E["bpave"], E["bpave2"], 1.0), None, 2.0)
zone("gung", GUNG, N, lawn_c, None, 2.6)
def rail_fence(P, h=1.05, step=2.2):
    """목장 울타리 같은 나무 난간."""
    P = [np.array(p, float) for p in P]
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a); n_ = max(1, int(round(L / step))); q = [a + (b - a) * i / n_ for i in range(n_ + 1)]; q3 = [V(p[0], N(*p), p[1]) for p in q]
        for p in q3: W.beam(p - V(0, .2, 0), p + V(0, h, 0), .11, .11, E["rail2"])
        for s, t in zip(q3, q3[1:]): [W.beam(s + V(0, y, 0), t + V(0, y, 0), .05, .10, E["rail"]) for y in (.38, .72, h - .06)]
# 울타리는 풀밭 한가운데서 끊기지 않게 대의 모서리·담·다른 울타리까지 잇고, 길이 지나는 자리만 열어 둬요
rail_fence([(-24, -236), (-14, -252), (8, -262), (30, -268), OGJ(-9.5, 7.3)]); rail_fence([OGJ(9.5, 7.3), (75, -262), (95, -252), (101, -236), (107.0, -235.0)]); rail_fence([(-1.9, -193.0), (-10, -206), (-20, -226), (-24, -236)]); rail_fence([(66.2, -222.0), (66, -216), (66.5, -203), (66, -199), (84, -205), (100, -212), (104.8, -214.6)]); rail_fence([(66.1, -231.4), (66.0, -237.9)])
rail_fence([(83.4, -288.0), (66, -293.0), (48.2, -297.6)]); rail_fence([(44.4, -298.0), (10, -290.4), (-19, -275.2), (-34.6, -254), (-24, -236)])                  # 뒷산 쪽: 숲길 어귀만 열려 있어요
def pillar_(x, z, h=1.85):
    """담 끝을 맺는 돌기둥"""
    y = N(x, z); W.beam(V(x, y - .4, z), V(x, y + h, z), .62, .62, C["rubble"]); W.beam(V(x, y + h, z), V(x, y + h + .16, z), .80, .80, C["stone"])
wy_ = lambda x, z: N(x, z)
tile_wall(W, [GATE(-6.6, -.6), GATE(-11.5, -1.2), (35.2, -180.0), (26.9, -181.4)], wy_, 1.35, body=C["rubble"], upper=C["white"], step=2.0); tile_wall(W, [GATE(6.6, -.6), GATE(12, -1.0), (78.5, -166.5), (90.6, -172.0), (101.6, -196.6), (108.8, -229.6), (101.6, -260.0), (90, -276), (83.6, -287.6)], wy_, 1.35, body=C["rubble"], upper=C["white"], step=2.0); pillar_(83.4, -288.0)
tile_wall(W, [(2.6, -193.0), (-5.6, -200.4), (-17.4, -223.0), (-32.0, -252.0), (-19.0, -272.6)], wy_, 1.35, body=C["rubble"], upper=C["white"], step=2.0)
FLAGC = [("#3f6fb5", "#f0e6c8"), ("#b8433a", "#f0e6c8"), ("#e0b23a", "#7a2c22"), ("#3f8f6a", "#f0e6c8")]; fl = {}
for k in range(5):                                                               # 계단 양쪽의 깃발
    for s in (-1, 1):
        x, z = GATE(s * 7.4, 5.0 + k * 2.9); y = N(x, z); W.cyl((x, z), .05, .04, y - .2, y + 4.4, C["wood"], seg=7); a, b = FLAGC[(k + (s > 0)) % 4]
        if (a, b) not in fl: t = Mesh(); cloth_flag(t, 1.5, 1.05, [H_(a), H_(b), H_(a)]); fl[(a, b)] = t
        PARTS.append((f"flag{k}{s}", f"flag{a}", fl[(a, b)], (x + .05, y + 3.2, z), 0.0, {"kind": "flag", "phase": k * .9 + s}))

# ════════════ 2. 길 ════════════
BUK = [(-37, 250), (-13, 161), (4, 100), (25, 24), (43, -36), (44.2, -45), (43, -55), (36.5, -148), (33, -161), (20, -168.5), (4, -174), (-7, -181), (-12, -192), (-32, -245), (-38, -257), (-52, -273), (-106, -321)]
GCH = [(251, 74), (239, 71), (172, 39), (152, 34), (40, 26), (25, 24), (-47, 6), (-100, -9), (-160, -24)]
G27 = [(192, 48), (165, 73), (123, 117.5), (109, 125.6), (98, 127), (72, 121.6), (50, 115), (24, 121), (18, 121), (-1, 119)]
B42 = [(36, -146.5), (63, -146.5), (67, -146.5), (115, -133), (141, -118), (156, -112), (209, -115), (251, -119)]
D21 = [(-13, 161), (-16, 171), (15, 180), (26, 182), (58, 183), (85, 189), (136, 202), (192, 213), (212, 219)]
LANE = [(71, 121), (65, 134), (62.5, 146), (61, 160), (59.4, 172), (58, 183)]
A_MAIN = unary_union([road(BUK, 6.6), road(GCH, 7.0)]); A_SUB = unary_union([road(G27, 5.0), road([(4, 100), (50, 115)], 4.6), road(B42, 5.0), road(D21, 4.4), road([(43, -36), (-35, -54), (-85, -68), (-160, -86)], 4.2), road([(0, 113), (-44, 110), (-79, 109), (-132, 102), (-160, 98)], 4.6), road([(-12, -192), (-28, -205), (-60, -197), (-106, -187), (-160, -205)], 4.2), road([(40, 26), (30, 66), (21, 106), (22, 120)], 4.4)])
ASPH = unary_union([A_MAIN, A_SUB]); SIDE = unary_union([road(BUK, 9.8), road(GCH, 10.4)]).difference(ASPH)
SIDE = SIDE.difference(road(BUK[8:], 40)).difference(GUNG.buffer(1))                                          # 고려궁지 뒤쪽 산길에는 인도가 없어요
zone("lane", unary_union([road(LANE, 3.4), road([(58, 181.6), (70, 184.8), (96, 191)], 3.0), YH.poly([(-13, 11.4), (13.6, 11.4), (15.5, 20.0), (-18, 17.5)])]).buffer(.6).buffer(-.6).difference(A_MAIN), lambda x, z: N(x, z) + .025, soft(E["bpave"], E["bpave2"], 1.0), None, 2.0)

# ════════════ 3. 성공회 강화성당 ════════════
CHY = CH.poly([(-16.6, -9.6), (-14, -11.6), (12, -12.4), (29, -10.5), (31, 0), (29.5, 10.5), (14, 13.2), (-9, 13.0), (-16.6, 9.2)])
stairs(W, ING, -1.3, 1.3, 1.9, Y_IN, Y_OUT, .32, name="istair", cheeks=False)
stairs(W, ING, -1.5, 1.5, -3.5, Y_CH, Y_IN, .34, name="istair2", cheeks=False)
zone("inT", ING.rect(-6.0, 6.0, -4.4, 1.9).difference(CHY), Y_IN, E["slab"], C["rubble"], 2.0)
zone("outT", OUTG.poly([(-6.4, -8.6), (6.0, -10.0), (6.6, -3.4), (6.4, 2.5), (-6.2, 2.5)]).difference(CHY), Y_OUT, E["slab"], C["rubble"], 2.0)
vS = stairs(W, OUTG, -1.75, 1.75, 2.5, Y_OUT, N(*OUTG(0, 13.0)) + .03, .315, rail=(-1.55, 1.55), name="cstair")
def ch_c(x, z): u, v = CH.inv(x, z); return mix(E["dirt"], E["dirt2"], soft_t(x, z, .8)) if abs(v) < 10 else mix(E["lawn"], E["dirt2"], .35 + .4 * soft_t(x, z, .6))
zone("chY", CHY, Y_CH, ch_c, C["rubble"], 2.0)
# 외삼문: 가운데가 솟은 3칸
def taegeuk(q, x, nx, y0, z0, r, col):
    """문 두 짝에 반쪽씩 그린 둥근 무늬: 태극의 두 빛깔과 검은 십자를 합친 성공회 성당의 표시. (x = 문 앞면, z0 = 두 짝이 만나는 모서리)"""
    def fan(cy, cz, rr, a0, a1, c, o, n=18):
        A = np.linspace(a0, a1, n + 1)
        for a, b in zip(A, A[1:]):
            P = [V(x + nx * o, cy, cz), V(x + nx * o, cy + rr * math.sin(a), cz + rr * math.cos(a)), V(x + nx * o, cy + rr * math.sin(b), cz + rr * math.cos(b))]; n_ = np.cross(P[1] - P[0], P[2] - P[0]); q.tri(*(P if n_[0] * nx > 0 else P[::-1]), c)
    fan(y0, z0, r, -np.pi / 2, np.pi / 2, col, .004); fan(y0, z0, r * .80, -np.pi / 2, np.pi / 2, C["black"], .008)
    for s_ in (-1, 1): fan(y0 + s_ * r * .52, z0 + r * .52, r * .30, 0, 2 * np.pi, col, .012); q.tri(*[V(x + nx * .010, y0 + s_ * r * a, z0 + r * b) for a, b in ((.56, .84), (.84, .56), (.50, .50))][::(-1 if s_ * nx > 0 else 1)], col)
g = Mesh(); pg = dict(PAL["palace"]); pg["plank"] = C["red2"]
for s in (-1, 1): t = Mesh(); hall(t, (-1.05, 1.05), (-1.35, 1.35), .30, 2.35, ("plank",), ("open",), ("hwa",), ("hwa",), pg, roof="matbae", rh=1.35, E=.95, S=.55, base=.28, pr=.13, baseout=.55, steps=(), lift=.22, ends=True, step=.33); put(g, t, s * 2.25, 0, 0, 0)
t = Mesh(); hall(t, (-1.2, 1.2), (-1.5, 1.5), .16, 3.35, ("open",), ("open",), ("open",), ("open",), pg, roof="paljak", rh=2.0, E=1.15, base=.14, pr=.16, baseout=.5, steps=(), lift=.42, ends=True, step=.33, q=1.5); put(g, t, 0, 0, 0, 0)
for s in (-1, 1):                                                               # 활짝 연 널문(태극 무늬 자리에는 십자 문고리)
    q = Mesh(); box(q, -.04, .04, .18, 2.7, 0, 1.12, C["red2"]); [box(q, *sorted((s * .04, s * .07)), y, y + .09, .02, 1.10, C["red"]) for y in (.5, 1.4, 2.3)]; taegeuk(q, -s * .046, -s, 1.46, 0.0, .92, M("#e08a62" if s < 0 else "#3f6fc4", "plain")); th_ = math.radians(16); q.p = [V(p_[0] * math.cos(th_) + s * (p_[2] - 1.12) * math.sin(th_), p_[1], (p_[2] - 1.12) * math.cos(th_) - s * p_[0] * math.sin(th_)) for p_ in q.p]; put(g, q, s * 1.06, 0, -.10, 0)
put(B, g, OUTG.x, Y_OUT, OUTG.z, OUTG.a); TWODECK.append([OUTG.x, OUTG.z, 4.5]); named("聖公會江華聖堂", OUTG, 0, Y_OUT + 3.34, 1.80, 1.46, .36)
# 내삼문: 3칸, 들어갈 때 왼쪽(서쪽) 칸에 종
g = Mesh(); hall(g, (-3.7, -1.35, 1.35, 3.7), (-1.6, 1.6), .20, 2.9, ("sal", "open", "sal"), ("sal", "open", "sal"), ("hwa",), ("hwa",), "palace", rh=2.2, E=1.15, base=.18, pr=.16, baseout=.5, steps=(), lift=.42, step=.34)
for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
    for k in range(18): a, b = 2 * np.pi * k / 18, 2 * np.pi * (k + 1) / 18; g.quad(*[V(-2.5 + r * .62 * np.cos(q), .55 + y * .72, r * .62 * np.sin(q)) for r, y, q in ((r0, y0, a), (r0, y0, b), (r1, y1, b), (r1, y1, a))], M("#5b5546", "dome"))
g.beam(V(-3.6, 2.62, 0), V(-1.5, 2.62, 0), .16, .18, C["red2"])
put(B, g, ING.x, Y_IN, ING.z, ING.a); TWODECK.append([ING.x, ING.z, 4.8])

def church():
    """성당: 바깥(아래 눈썹지붕 + 위층 고창 + 팔작지붕)과 안(통나무 기둥 두 줄, 의자, 제대, 세례대)."""
    o, i_, ce = Mesh(), Mesh(), Mesh(); fy, Hc = .72, 3.05; U = [-11.5 + 2.3 * k for k in range(11)]; VV = (-4.3, -2.2, 0, 2.2, 4.3); yt = fy + Hc
    pc = dict(PAL["palace"]); pc.update(wall=C["brick"], frame=C["teal"], bar=C["cream"], paper=H_("#9fc0c4"), glass=H_("#8fb4bd"), beam=C["red"], panel=C["teal2"], style="grid", transom=.62, leafmax=.52)
    # 기단: 길쭉한 돌, 앞과 옆의 디딤돌
    box(o, U[0] - 1.1, U[-1] + 1.1, -.5, .46, VV[0] - 1.1, VV[-1] + 1.1, C["ashlar"], C["slab"]); box(o, U[0] - .1, U[-1] + .1, .44, fy, VV[0] - .1, VV[-1] + .1, C["stone"], C["floor"])
    for k in range(3): box(o, U[0] - 1.1 - .34 * (3 - k), U[0] - 1.1 + .02, -.4, .46 * (k + 1) / 3.6, -2.3, 2.3, E["step"])
    box(o, U[0] - .62, U[0] - .08, .44, .60, -2.2, 2.2, E["step"])
    for sv in (-1, 1): box(o, 5.6, 8.2, -.4, .24, *sorted((sv * 5.35, sv * 5.75)), E["step"])
    # 바깥 기둥과 벽
    def pil(m, x, z, y0, y1, r, c): m.cyl((x, z), r * 1.7, r * 1.5, .43, .62, C["stone2"], seg=10); m.cyl((x, z), r, r * .94, y0, y1, c, seg=10, cap=False)
    for x in U: [pil(o, x, z, .5, yt, .165, C["red"]) for z in (VV[0], VV[-1])]
    for z in VV[1:-1]: pil(o, U[0], z, .5, yt, .165, C["red"]); pil(o, U[-1], z, .5, yt, .165, C["red"])
    wy = yt - .42; side = ("win4", "win4", "win4", "win4", "win4", "win4", "win4", "door4", "win4", "wall"); ps = dict(pc); ps["leafmax"] = .46
    for k in range(10):
        bay(o, Face((U[k], VV[-1]), (U[k + 1], VV[-1]), (0, 1)), fy, wy, side[k], ps); bay(o, Face((U[k + 1], VV[0]), (U[k], VV[0]), (0, -1)), fy, wy, side[k], ps)
    for a, b, kd in zip(VV, VV[1:], ("glass4", "door4o", "door4o", "glass4")): bay(o, Face((U[0], a), (U[0], b), (-1, 0)), fy, wy, kd, pc)
    for a, b in zip(VV, VV[1:]): bay(o, Face((U[-1], b), (U[-1], a), (1, 0)), fy, wy, "wall" if abs(a + b) < 3 else "win2", ps)
    for z in VV:                                                                 # 주련: 앞 기둥 다섯에 세로 글판
        x = U[0] - .19; box(o, x - .012, x + .02, .96, 3.08, z - .165, z + .165, C["green"]); [o.beam(V(x - .02, 3.17 + dy, z + dz), V(x - .02, 3.17 - dy, z - dz), .03, .05, C["cream"]) for dy, dz in ((.09, 0), (0, .09))]
    ro = Mesh()
    def rim(m, u0, u1, v0, v1, y, us, vs):
        """창방·도리·익공을 두른 띠."""
        for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
            m.beam(V(a[0], y - .28, a[1]), V(b[0], y - .28, b[1]), .20, .28, C["green"]); m.beam(V(a[0], y + .02, a[1]), V(b[0], y + .02, b[1]), .26, .15, C["red"]); m.beam(V(a[0], y + .22, a[1]), V(b[0], y + .22, b[1]), .20, .20, C["green"])
        for x in us:
            for z, s in ((v0, -1), (v1, 1)): m.beam(V(x, y - .04, z), V(x, y + .16, z + s * .5), .14, .18, C["teal"]); m.beam(V(x, y + .16, z + s * .42), V(x, y + .06, z + s * .68), .11, .12, C["orange"]); m.box((x, y + .09, z), (.30, .15, .30), C["red"])
        for z in vs:
            for x, s in ((u0, -1), (u1, 1)): m.beam(V(x, y - .04, z), V(x + s * .5, y + .16, z), .14, .18, C["teal"]); m.beam(V(x + s * .42, y + .16, z), V(x + s * .68, y + .06, z), .11, .12, C["orange"])
        for a, b in zip(us, us[1:]):
            for z, s in ((v0, -1), (v1, 1)):
                for p, q, c in ((.12, .24, C["orange"]), (.24, .30, C["cream"]), (.30, .38, C["blue"]), (.62, .70, C["blue"]), (.70, .76, C["cream"]), (.76, .88, C["orange"])): u_, w_ = a + (b - a) * p, a + (b - a) * q; m.quad(V(u_, y - .40, z + s * .112), V(w_, y - .40, z + s * .112), V(w_, y - .16, z + s * .112), V(u_, y - .16, z + s * .112), c)
    rim(ro, U[0], U[-1], VV[0], VV[-1], yt, U, VV); r1 = Roof(23.0, 8.6, yt + .28, 1.72, E=1.3, kind="ring", lift=.46, inner=(9.15, 2.12)); r1.build(ro, board=M("#cfe0d2", "plain"), step=.34)
    # 위층: 고창(작은 유리창 줄)과 팔작지붕
    y0 = r1.y(0, 2.13) - .02; yc = y0 + 1.28; Fs = [Face((-9.2, 2.2), (9.2, 2.2), (0, 1)), Face((9.2, -2.2), (-9.2, -2.2), (0, -1)), Face((-9.2, -2.2), (-9.2, 2.2), (-1, 0)), Face((9.2, 2.2), (9.2, -2.2), (1, 0))]
    for F, n in zip(Fs, (8, 8, 2, 2)):
        F.bar(ro, 0, F.w, y0 - .5, y0 + .18, -.07, .07, C["red"], True); F.bar(ro, 0, F.w, yc - .16, yc, -.07, .07, C["red"], True)
        for k in range(n + 1): x = F.w * k / n; F.bar(ro, max(0, x - .11), min(F.w, x + .11), y0 - .5, yc + .05, -.10, .11, C["red"], True)
        for k in range(n):
            a, b = F.w * k / n + .13, F.w * (k + 1) / n - .13; m_ = 3 if F.w > 5 else 3
            for j in range(m_): leaf(ro, F, a + (b - a) * j / m_ + .01, a + (b - a) * (j + 1) / m_ - .01, y0 + .18, yc - .16, 0, C["teal"], H_("#9fc0c4"), C["cream"], "grid", None, .05, H_("#a8c6ca"))
    US = [-9.2 + 2.3 * k for k in range(9)]; rim(ro, -9.2, 9.2, -2.2, 2.2, yc + .28, US, (-2.2, 0, 2.2)); r2 = Roof(18.4, 4.4, yc + .56, 2.35, E=1.3, kind="paljak", lift=.52, q=1.75); r2.build(ro, board=M("#cfe0d2", "plain"), ridge_ends=True, step=.34)
    for x in (-r2.hx + .1, r2.hx - .1): e = r2.P(x, 0, .5); ro.beam(e, e + V(0, 1.02, 0), .10, .10, C["ridge2"]); ro.beam(e + V(0, .68, -.30), e + V(0, .68, .30), .10, .10, C["ridge2"])                    # 용마루 끝 십자가
    # 안: 마루, 기둥, 들보, 서까래 천장
    WD, WD2, WL = M("#8a5237", "wood"), M("#7a4830", "hwood"), M("#efe7d6", "stucco")
    for x in US:
        for z in (-2.2, 2.2): i_.cyl((x, z), .30, .27, fy, fy + .16, C["stone2"], seg=12); i_.cyl((x, z), .175, .165, fy + .12, yc + .2, WD, seg=12, cap=False)
        ce.beam(V(x, yc + .05, -2.2), V(x, yc + .05, 2.2), .24, .30, WD2); ce.beam(V(x, yc + .05, 0), V(x, yc + 1.55, 0), .16, .16, WD); [ce.beam(V(x, yt - .1, s * 2.2), V(x, yt - .1, s * 4.3), .18, .22, WD2) for s in (-1, 1)]
    for s in (-1, 1): ce.beam(V(-11.4, yt + .02, s * 2.2), V(11.4, yt + .02, s * 2.2), .18, .26, WD2); ce.beam(V(-9.2, yc + .1, s * 2.2), V(9.2, yc + .1, s * 2.2), .20, .24, WD2)
    ce.beam(V(-9.2, yc + 1.60, 0), V(9.2, yc + 1.60, 0), .20, .22, WD2)
    for s in (-1, 1):
        ce.quad(V(-9.1, yc + .30, s * 2.15), V(9.1, yc + .30, s * 2.15), V(9.1, yc + 1.72, 0), V(-9.1, yc + 1.72, 0), WL)
        ce.quad(V(-11.4, yt + .20, s * 4.25), V(11.4, yt + .20, s * 4.25), V(11.4, y0 - .48, s * 2.25), V(-11.4, y0 - .48, s * 2.25), WL)
        for x in np.arange(-9.0, 9.01, .45): ce.beam(V(x, yc + .24, s * 2.15), V(x, yc + 1.66, 0), .10, .10, WD);
        for x in np.arange(-11.3, 11.31, .45): ce.beam(V(x, yt + .14, s * 4.2), V(x, y0 - .54, s * 2.3), .10, .10, WD)
    for x0, x1 in ((-11.4, -9.2), (9.2, 11.4)):
        s = -1 if x0 < 0 else 1; ce.quad(V(s * 11.4, yt + .20, -2.2), V(s * 11.4, yt + .20, 2.2), V(s * 9.25, y0 - .48, 2.2), V(s * 9.25, y0 - .48, -2.2), WL); [ce.beam(V(s * 11.35, yt + .14, z), V(s * 9.3, y0 - .54, z), .10, .10, WD) for z in np.arange(-2.0, 2.01, .45)]
    for F in Fs: F.bar(ce, 0, F.w, y0 - .5, y0 - .02, -.12, -.075, WL)
    # 세례대(화강석 팔각), 의자, 제대, 등
    for r0, r1_, a, b in ((.46, .46, 0, .18), (.24, .20, .18, .55), (.26, .50, .55, .78), (.50, .50, .78, 1.02)): i_.cyl((-7.7, 0), r0, r1_, fy + a, fy + b, M("#c9c4b8", "stone"), seg=8, top=M("#b9d0d6", "plain") if a > .7 else None)
    PW, PW2 = M("#7d4327", "hwood"), M("#6d3920", "wood")
    for x in np.arange(-5.4, 4.7, 1.12):
        for s in (-1, 1):
            z0, z1 = .78, 2.0; box(i_, x - .22, x + .22, fy + .40, fy + .45, *sorted((s * z0, s * z1)), PW); box(i_, x - .28, x - .22, fy + .45, fy + .92, *sorted((s * z0, s * z1)), PW); [box(i_, x - .28, x + .22, fy, fy + (.94 if q == z0 else .9), *sorted((s * q, s * (q + .05))), PW2) for q in (z0, z1)]
            if x < 3.5: box(i_, x - .22, x + .22, fy + .40, fy + .45, *sorted((s * 2.55, s * 3.95)), PW); box(i_, x - .28, x - .22, fy + .45, fy + .92, *sorted((s * 2.55, s * 3.95)), PW); [box(i_, x - .28, x + .22, fy, fy + .9, *sorted((s * q, s * (q + .05))), PW2) for q in (2.55, 3.9)]
    for k in range(2): box(i_, 6.1 + k * .42, 11.3, fy, fy + .16 * (k + 1), -2.0, 2.0, WD2, C["floor"])
    yA = fy + .32; box(i_, 8.5, 9.4, yA, yA + .98, -1.25, 1.25, M("#d3cdc0", "stone")); box(i_, 8.4, 9.5, yA + .98, yA + 1.06, -1.4, 1.4, M("#f4f1ea", "plain")); box(i_, 8.38, 8.40, yA + .45, yA + 1.05, -.5, .5, M("#a8353a", "plain"))
    for z in (-1.0, 1.0): i_.cyl((9.0, z), .06, .05, yA + 1.06, yA + 1.34, M("#c9a24a", "plain"), seg=8); i_.cyl((9.0, z), .03, .03, yA + 1.34, yA + 1.62, M("#f6f1e4", "plain"), seg=6)
    F = Face((11.38, 2.1), (11.38, -2.1), (-1, 0)); F.bar(i_, .1, 4.1, fy, yt - .2, 0, .05, M("#7a4830", "wood")); F.bar(i_, 1.1, 3.1, yA + .9, yt - .25, .05, .10, M("#c9a24a", "plain")); F.bar(i_, 1.2, 3.0, yA + 1.0, yt - .35, .10, .12, M("#2f4f6f", "plain")); F.bar(i_, 2.04, 2.16, yA + 1.15, yt - .45, .12, .16, M("#e0c070", "plain")); F.bar(i_, 1.72, 2.48, yA + 1.95, yA + 2.07, .12, .16, M("#e0c070", "plain"))
    for z in (-1.15, 1.15): i_.cyl((5.9, z), .11, .10, fy, fy + 3.0, PW, seg=10)                       # 영광문: 신자 자리와 제대를 가르는 문틀, 위에 십자가
    for z0, z1 in ((-2.1, -1.15), (1.15, 2.1)): box(i_, 5.86, 5.94, fy, fy + .85, z0, z1, PW2); [box(i_, 5.87, 5.93, fy + .85, fy + 2.9, z, z + .05, PW) for z in np.arange(z0 + .12, z1 - .04, .2)]
    i_.beam(V(5.9, fy + 3.02, -2.15), V(5.9, fy + 3.02, 2.15), .16, .20, PW2); i_.beam(V(5.9, fy + 3.1, 0), V(5.9, fy + 4.05, 0), .09, .09, M("#c9a24a", "plain")); i_.beam(V(5.9, fy + 3.72, -.3), V(5.9, fy + 3.72, .3), .09, .09, M("#c9a24a", "plain"))
    for x in (-6.0, -2.4, 1.2, 4.8):                                                      # 매단 등: 나무 고리에 흰 유리등 여섯
        ce.beam(V(x, yc + 1.5, 0), V(x, yt + .95, 0), .03, .03, C["black"]); ce.cyl((x, 0), .62, .62, yt + .90, yt + .97, WD2, seg=14)
        for k in range(6): a = k * np.pi / 3; p = V(x + .62 * np.cos(a), yt + .52, .62 * np.sin(a)); ce.beam(p + V(0, .40, 0), p + V(0, .26, 0), .02, .02, C["black"]); ce.cyl((p[0], p[2]), .10, .14, p[1], p[1] + .26, H_("#fdf0c8"), seg=8); GLOW["ball"].append([x + .62 * np.cos(a), yt + .62, .62 * np.sin(a)])
    for x in US[1:-1:2]:                                                               # 옆 복도의 벽등
        for s in (-1, 1): ce.box((x, fy + 2.35, s * 4.1), (.12, .22, .12), H_("#fdf0c8"))
    return o, ro, i_, ce
o_, ro_, i_, ce_ = church(); T_ = None
for dst, src in ((B, o_), (B, ro_), (IN, i_), (CEIL, ce_)): T_ = put(dst, src, CH.x, Y_CH, CH.z, CH.a)
GLOW["ball"] = [sp(*T_(*g_)) for g_ in GLOW["ball"]]; TWODECK.append([CH.x, CH.z, 15.5])
def ch_sign(t, u, y, v, w, h, n, **kw): x, z = CH(u, v); d = np.array(CH(u + n[0], v + n[1])) - np.array((x, z)); SIGNS.append({"t": t, "at": sp(x, y, z), "yaw": round(math.atan2(d[0], d[1]), 4), "w": w, "h": h, "bg": "#1e2226", "fg": "#f3efe4", "edge": "#3f9b8d", "brush": 1, **kw})
ch_sign("天主聖殿"[::-1], -9.62, Y_CH + 6.98, 0, 1.9, .62, (-1, 0), bg="#26334a")
for t_, z_ in zip(("無始無終先作形聲眞主宰", "宣仁宣義聿照拯濟大權衡", "三位一體天主萬有之眞原", "神化周流囿庶物同胞之樂", "福音宣播啓衆民永生之方"), (4.3, 2.2, 0, -2.2, -4.3)): ch_sign(t_, -11.72, Y_CH + 2.02, z_, .30, 2.05, (-1, 0), bg="#f4efdf", fg="#20201e", edge="#f4efdf", vertical=1)   # 앞 기둥 다섯의 주련(오른쪽부터)
# 사제관(뒤쪽 작은 한옥)과 마당의 것들
g = Mesh(); hall(g, (-4.8, -2.4, 0, 2.4, 4.8), (-2.2, 0, 2.2), .55, 2.4, ("win4", "door4", "door4", "win2"), ("wall", "win2", "win2", "wall"), ("wall", "win2"), ("win2", "wall"), "house", rh=2.0, E=1.05, base=.35, pr=.13, round_=False, dan=False, steps=((0, 1.4),), ends=True, lift=.35); PR = Fr(*CH(22.6, 0.4), -48.2 - 90); put(B, g, PR.x, Y_CH, PR.z, PR.a)
x, z = CH(-8.0, -9.2); tree_mark(W, x, Y_CH - .1, z, 11.5, "zelkova"); BODHI = (x, z); x, z = CH(-13.6, 9.0); tree_mark(W, x, Y_CH - .1, z, 9.5, "zelkova"); x, z = CH(16.5, -9.6); tree_mark(W, x, Y_CH - .1, z, 9.0, "oldpine")
def stele(F, u, v, y, h=1.7, w=.62, d=.26, cap=True, col=None):
    q = Mesh(); box(q, -w * .85, w * .85, -.2, .32, -.42, .42, C["stone2"]); box(q, -w / 2, w / 2, .32, .32 + h, -d / 2, d / 2, col or C["stone"])
    if cap: box(q, -w * .72, w * .72, .32 + h, .48 + h, -d * 1.1, d * 1.1, C["stone2"]); [q.quad(V(-w * .74, .48 + h, s * d * 1.15), V(w * .74, .48 + h, s * d * 1.15), V(w * .3, .72 + h, 0), V(-w * .3, .72 + h, 0), C["stone2"]) for s in (-1, 1)]
    x, z = F(u, v); put(W, q, x, y, z, F.a)
for k, (u, v) in enumerate(((-13.6, -6.6), (-13.8, -8.2), (-5.0, 9.8))): stele(Fr(*CH(u, v), -48.2 - 90 + 180 * (k == 2)), 0, 0, Y_CH, 1.5 + .15 * k, .55)
info_board(Fr(*CH(-13.2, 5.6), -48.2 + 90), 0, 0, "성공회 강화성당", "1900년에 지은 한옥 성당 · 국가 사적", 0.0, 1.6, 1.0, y=Y_CH)
for u in np.arange(-7, 27, 1.7): [shrubs(CH, [u_], v_, Y_CH - .05, .5, k_) for u_, v_, k_ in ((u + R.u(-.3, .3), 12.0, R.pick(["shrub", "shrub", "azalea"])), (u, -11.2, R.pick(["shrub", "azalea"]))) if CHY.buffer(-.75).contains(Point(*CH(u_, v_)))]
tile_wall(W, [CH(-16.2, -9.4), CH(-14.2, -11.2), CH(12, -12.0), CH(28.4, -10.2), CH(30.4, 0), CH(29, 10.0), CH(14, 12.7), CH(-9, 12.5), CH(-16.0, 9.0)], lambda x, z: Y_CH, .75, .40, body=C["rubble"], step=2.0, capw=.32)
tile_wall(W, [ING(-6.0, -1.0), ING(-3.9, 0)], lambda x, z: Y_IN, 1.7, body=C["rubble"], upper=C["white"]); tile_wall(W, [ING(3.9, 0), ING(6.0, -1.0)], lambda x, z: Y_IN, 1.7, body=C["rubble"], upper=C["white"])
tile_wall(W, [OUTG(3.5, 0), OUTG(6.4, .2)], lambda x, z: Y_OUT, 1.6, body=C["rubble"]); tile_wall(W, [OUTG(-6.2, .2), OUTG(-3.5, 0)], lambda x, z: Y_OUT, 1.6, body=C["rubble"])
# 축대 앞 비탈: 자연석과 떨기나무
for s in (-1, 1):
    for k in range(34):
        u, v = s * R.u(2.6, 9.5), R.u(2.8, 11.5); x, z = OUTG(u, v)
        if ASPH.buffer(1.7).contains(Point(x, z)) or not -10 < u < 9: continue
        q = (v - 2.5) / 10; y = max(N(x, z), Y_OUT - .5 - q * (Y_OUT - N(*OUTG(0, 13.0))))
        if R.chance(.62): r = R.u(.5, 1.0); ellipsoid(W, (x, y - .1, z), (r, r * .7, r * R.u(.7, 1.0)), R.u(0, 3), M(R.pick(["#a59d8c", "#b3aa98", "#958d7d"]), "stone"), n=8, k=5)
        else: bush_mark(W, x, y + .1, z, R.u(.55, .95), R.pick(["shrub", "azalea", "shrub"]))
def slope_out(x, z): u, v = OUTG.inv(x, z); q = np.clip((v - 2.5) / 9.6, 0, 1); return max(N(x, z), float((Y_OUT - .45) * (1 - q) + N(x, z) * q))
zone("outslope", OUTG.poly([(-11.5, -2), (-10.5, 9), (-2.0, 12.4), (2.0, 12.4), (8.4, 9.0), (10.4, -2)]).difference(ASPH.buffer(1.1)), slope_out, soft(E["lawn2"], E["soil2"], .9), C["rubble"], 1.6)

# ════════════ 4. 용흥궁공원 ════════════
PARK = Polygon([(38, 31.5), (100, 36), (126, 38.5), (137, 47), (141, 56), (150, 62), (152, 70), (118, 112), (112, 120.5), (98, 123.4), (76, 119), (52, 111.5), (24, 105)])
TER = Fr(100.0, 70.0, 100)                                                            # 층층 화단: 성당 언덕의 서쪽 비탈. v = 서쪽(공원 쪽)
TW = [(1.4, 4.4), (4.4, 4.4)]
levels = [(-3.4, 10.7), (.2, 9.5), (3.8, 8.3), (7.4, 7.1)]
vT = stairs(W, TER, -1.6, 1.6, -7.0, Y_CH, N(*TER(0, 12.4)) + .03, .36, name="tstair", land=(6, 13, 20))
for s, (u0, u1) in enumerate(((-27.0, -1.95), (1.95, 25.0))):
    for v0, y in levels:
        zone(f"ter{s}{v0}", TER.rect(u0, u1, v0, v0 + 3.62), (lambda x, z, y=y, v0=v0: y + max(0.0, v0 + 3.2 - TER.inv(x, z)[1]) * .17), soft(E["lawn2"], E["soil2"], .9), M("#c6bfb0", "panel"), 2.4); box_ = Mesh(); box(box_, u0, u1, y - .2, y + .20, v0 + 3.36, v0 + 3.64, C["stone"]); put(W, box_, TER.x, 0, TER.z, TER.a)
        for u in np.arange(u0 + .8, u1 - .4, 1.25): x, z = TER(u + R.u(-.2, .2), v0 + 2.35); bush_mark(W, x, y + .05, z, R.u(.72, .92), R.pick(["shrub", "shrub", "azalea", "shrub"]))
        for u in np.arange(u0 + 1.2, u1 - .4, 2.2): x, z = TER(u, v0 + .9); bush_mark(W, x, y + .36, z, R.u(.45, .65), R.pick(["shrub", "grass", "azalea"])); (wildflower if R.chance(.6) else tuft)(DT, x, y + .36, z, R, R.pick([H_("#d9647f"), H_("#e7c04a"), H_("#8aa552")]))
    zone(f"terTop{s}", TER.rect(u0, u1, -8.2, -3.4), 11.6, soft(E["lawn"], E["lawn2"], .7), M("#c6bfb0", "panel"), 2.4)
for s in (-1, 1): q = Mesh(); box(q, -.45, .45, -.4, 2.0, -.45, .45, C["brick"]); box(q, -.55, .55, 2.0, 2.16, -.55, .55, C["stone"]); x, z = TER(s * 2.3, vT + .3); put(W, q, x, N(x, z), z, TER.a); GLOW["lamp"].append(sp(x, N(x, z) + 2.35, z)); W.cyl((x, z), .16, .16, N(x, z) + 2.16, N(x, z) + 2.5, H_("#ffe9b0"), seg=10)
PLZ = Polygon([(66, 52), (86, 50), (88, 76), (92, 104), (74, 112), (60, 106), (58, 80)])
zone("pplaza", PLZ, lambda x, z: N(x, z) + .03, soft(E["walk"], shade(E["walk"], .08), 1.0), E["curb"], 2.2)
zone("mnpad", Fr(83.6, 41.6, 14).rect(-6.4, 6.4, -2.2, 5.0), lambda x, z: N(x, z) + .05, soft(E["bpave"], E["bpave2"], 1.0), E["curb"], 2.0)
zone("pwalk", unary_union([road([(72, 110), (71, 121)], 3.2), road([(76, 54), (86, 40), (92, 33)], 2.8), road([(60, 92), (42, 96), (26, 104.5)], 2.6), road([(87, 70), TER(0, vT + .5)], 3.6), road([(86, 98), (96, 112), (100, 122)], 2.4)]), lambda x, z: N(x, z) + .03, soft(E["walk"], shade(E["walk"], .08), 1.0), E["curb"], 2.2)
zone("parking", Polygon([(42, 40), (60, 42), (55, 78), (35, 74)]), lambda x, z: N(x, z) + .02, E["asph2"], E["curb"], 2.4)
def flat_quad(m, P, c, up=.02): p = [V(x, N(x, z) + up, z) for x, z in P]; m.quad(p[0], p[1], p[2], p[3], c)
PK = Fr(48.5, 59.0, 14 - 90)
for k in range(12): a = PK(-16 + k * 2.7, 2.6), PK(-15.9 + k * 2.7, 2.6), PK(-15.9 + k * 2.7, 7.6), PK(-16 + k * 2.7, 7.6); flat_quad(DT, a, E["lane"], .045)
CARM = {}
for nm, kd, c in (("w", "sedan", "#eef0f0"), ("k", "sedan", "#2c2f33"), ("s", "suv", "#8f979c"), ("b", "suv", "#3f5a7a"), ("r", "sedan", "#9a3a34")): CARM[nm] = Mesh(); car(CARM[nm], kd, H_(c))
def park_car(nm, x, z, deg):
    a_ = math.radians(deg); c_, s_ = math.cos(a_), math.sin(a_); K_ = [(x + u * c_ - v * s_, z + u * s_ + v * c_) for u, v in ((-2.2, -.9), (2.2, -.9), (2.2, .9), (-2.2, .9))]; FENCES.extend([[round(p[0], 2), round(p[1], 2), round(q[0], 2), round(q[1], 2), round(N(x, z) - .4, 2), round(N(x, z) + 1.5, 2)] for p, q in zip(K_, K_[1:] + K_[:1])])
    put(W, CARM[nm], x, N(x, z) + .02, z, math.radians(deg))
for k in (0, 1, 3, 4, 5, 7, 8, 10): x, z = PK(-14.6 + k * 2.7, 5.1); park_car("wksbr"[k % 5], x, z, 14)
# 심도직물 굴뚝: 붉은 벽돌 굴뚝의 아랫부분
CHM = (16.6, 103.6); y = N(*CHM) + .1; W.cyl(CHM, 1.9, 1.9, y - .5, y + .12, C["slab"], seg=16); W.cyl(CHM, .92, .78, y + .1, y + 4.4, M("#a3624c", "brick"), seg=22); W.cyl(CHM, .92, .96, y + 4.4, y + 4.75, M("#8f5541", "brick"), seg=22, top=M("#5b4a42", "plain")); W.box((CHM[0] - .2, y + 2.1, CHM[1] + .82), (.34, .42, .1), M("#2b2320", "plain"))
CF = Fr(CHM[0], CHM[1], 16); info_board(CF, 2.6, 2.0, "심도직물 굴뚝", "강화 직물 공장이 있던 자리", 0.0, 1.4, .95)
q = Mesh(); LMx = Fr(21.6, 101.2, 16); box(q, -1.9, 1.9, -.3, .16, -1.3, 1.3, C["slab"])                            # 옛 직물 기계(베틀 모양) 전시대
for u in (-1.75, 1.75):
    for v in (-1.15, 1.15): box(q, u - .05, u + .05, .16, 2.5, v - .05, v + .05, E["iron"])
q.quad(V(-2.0, 2.5, -1.4), V(2.0, 2.5, -1.4), V(2.0, 2.72, 0), V(-2.0, 2.72, 0), M("#4f565c", "plain")); q.quad(V(-2.0, 2.5, 1.4), V(2.0, 2.5, 1.4), V(2.0, 2.72, 0), V(-2.0, 2.72, 0), M("#4f565c", "plain"))
for u in (-1.0, 1.0): box(q, u - .06, u + .06, .16, 1.5, -.7, -.58, C["wood_dk"]); box(q, u - .06, u + .06, .16, 1.0, .58, .7, C["wood_dk"]); q.beam(V(u, 1.0, .64), V(u, 1.05, -.64), .10, .12, C["hwood_dk"])
for v, y, r_ in ((.62, .8, .13), (-.62, .9, .20)): q.beam(V(-1.0, y, v), V(1.0, y, v), r_ * 1.6, r_ * 1.6, C["paper"])
q.quad(V(-.85, .92, .6), V(.85, .92, .6), V(.85, 1.02, -.6), V(-.85, 1.02, -.6), C["paper"]); q.beam(V(-1.1, 1.5, -.1), V(1.1, 1.5, -.1), .10, .12, C["wood_dk"]); [q.beam(V(u, .95, -.1), V(u, 1.5, -.1), .02, .02, C["iron"]) for u in np.arange(-.8, .81, .16)]
put(W, q, LMx.x, N(21.6, 101.2) + .06, LMx.z, LMx.a)
# 순절비각 (붉은 살을 두른 비각)
SB = Fr(9.6, 107.0, 14); g = Mesh(); hall(g, (-2.6, 0, 2.6), (-1.7, 1.7), .42, 2.7, ("sal", "sal"), ("sal", "sal"), ("sal",), ("sal",), "palace", rh=2.3, E=1.15, base=.36, pr=.15, baseout=.7, steps=((0, 1.4),), lift=.45, step=.34)
for u in (-1.1, 1.1): box(g, u - .36, u + .36, .42, 2.35, -.13, .13, C["stone"]); box(g, u - .5, u + .5, .42, .66, -.32, .32, C["stone2"])
put(B, g, SB.x, N(9.6, 107) + .05, SB.z, SB.a); named("殉節碑閣", SB, 0, N(9.6, 107) + 2.98, 2.14, 1.4, .44); info_board(SB, 4.2, 2.6, "김상용 선생 순절비각", "병자호란 때 강화성을 지킨 이야기", 0.0, 1.3, .9)
# 3·1운동 기념비
MN = Fr(83.6, 41.6, 14); y = N(MN.x, MN.z) + .06; q = Mesh()                                          # 붉은 벽돌 마당에 넓은 돌비, 뒤로 돋을새김 판을 끼운 벽돌 무늬 담 두 폭
box(q, -2.3, 2.3, -.5, .34, -1.5, 1.6, C["slab"]); box(q, -1.7, 1.7, .34, .96, -.85, .75, C["stone"]); box(q, -1.0, 1.0, .94, 2.62, -.28, .28, C["stone"]); [q.tri(*[V(s * u_, y_, w_) for u_, y_ in ((1.0, .96), (1.62, .96), (1.0, 2.2))][::(1 if s * (1 if w_ > 0 else -1) > 0 else -1)], C["stone2"]) for s in (-1, 1) for w_ in (-.2, .2)]; [q.quad(V(s * 1.62, .96, -.2), V(s * 1.62, .96, .2), V(s * 1.0, 2.2, .2), V(s * 1.0, 2.2, -.2), C["stone2"]) if s < 0 else q.quad(V(s * 1.62, .96, .2), V(s * 1.62, .96, -.2), V(s * 1.0, 2.2, -.2), V(s * 1.0, 2.2, .2), C["stone2"]) for s in (-1, 1)]
box(q, -.72, .72, .34, .62, .95, 1.45, C["stone2"]); [box(q, s * 2.75 - .2, s * 2.75 + .2, -.3, .8, 1.1, 1.5, C["stone2"]) for s in (-1, 1)]
BRZ = M("#7d5a3a", "plain"); BRZ2 = M("#94704a", "plain")
for s in (-1, 1):
    a_, b_ = sorted((s * 2.05, s * 5.9)); box(q, a_, b_, -.4, 2.05, -1.95, -1.6, M("#a9604a", "brick")); [box(q, u_ - .09, u_ + .09, .30, 1.85, -1.61, -1.57, C["cream"]) for u_ in (a_ + .32, b_ - .32)]; box(q, a_ + .62, b_ - .62, .40, 1.78, -1.62, -1.54, BRZ)
    for k in range(9): u_ = a_ + .85 + k * (b_ - a_ - 1.7) / 8; h_ = .62 + .16 * math.sin(k * 2.1 + s); q.beam(V(u_, .50, -1.52), V(u_ + .05, .50 + h_, -1.52), .17, .06, BRZ2); q.box((u_ + .06, .52 + h_, -1.52), (.15, .17, .06), BRZ2); q.beam(V(u_ + .04, .42 + h_, -1.51), V(u_ + .22, .74 + h_, -1.51), .06, .05, BRZ2)   # 만세를 부르는 사람들
put(W, q, MN.x, y, MN.z, MN.a)
for s in (-1, 1): tile_wall(W, [MN(*sorted((s * 1.95, s * 6.0))[:1], -1.775), MN(sorted((s * 1.95, s * 6.0))[1], -1.775)], lambda x, z, y=y: y + 1.8, .28, .34, body=M("#a9604a", "brick"), step=2.0, capw=.34)
info_board(MN, 3.9, 2.4, "강화 3·1 독립만세 기념비", "1919년 강화 장날의 만세를 기억해요", 0.0, 1.7, .95)
# 공원 안내소(기와지붕), 정자, 의자, 가로등, 나무
RS = Fr(84.0, 101.5, 14 - 90); g = Mesh(); hall(g, (-5, -2.5, 0, 2.5, 5), (-2.0, 2.0), .3, 2.6, ("win4", "door4", "door4", "win4"), ("wall",) * 4, ("wall",), ("wall",), "house", rh=2.0, E=1.0, base=.22, pr=.13, round_=False, dan=False, baseout=.6, steps=(), ends=True, lift=.32); put(B, g, RS.x, N(84, 101.5) + .05, RS.z, RS.a); sign("관광 안내소", RS, 0, N(84, 101.5) + 2.95, 2.16, 1.9, .36, bg="#5a3c29", fg="#f7efe0", edge="#5a3c29")
PV = Fr(70, 82, 14); y = N(70, 82); g = Mesh(); hall(g, (-2.4, 0, 2.4), (-2.0, 2.0), .55, 2.6, ("open",) * 2, ("open",) * 2, ("open",), ("open",), "house", rh=2.3, E=1.15, base=.18, pr=.14, dan=False, baseout=.6, steps=(), ends=True, lift=.42); [g.beam(V(a, .98, b), V(c, .98, d), .08, .08, C["wood"]) for a, b, c, d in ((-2.4, -2, 2.4, -2), (-2.4, -2, -2.4, 2), (2.4, -2, 2.4, 2))]; put(B, g, PV.x, y + .05, PV.z, PV.a); TWODECK.append([70, 82, 4.0])
for x, z, a in ((64, 66, 14), (80, 60, 100), (64, 98, 190), (78, 108, 190), (81, 80, 104)): bench(W, x, z, -math.radians(a), N(x, z) + .03)
LAMPS = [(62, 72), (84, 56), (90, 90), (66, 108), (46, 95), (93.5, 121), (33, 60), (55, 38), (90, 38), (120, 43), (12, 92), (17, 60), (30, 2), (48, -20), (48, -60), (45, -90), (42, -120), (30, 14), (105, 129), (128, 121), (150, 96), (66, 138), (63, 156), (54, 178), (88, 194), (46, 119), (73, -152), (30, -160)]
KINDS = ["zelkova", "cherry", "zelkova", "maple", "plane", "pine"]
for x, z, h, k in ((60, 50, 8, "zelkova"), (92, 48, 7, "cherry"), (30, 80, 8, "zelkova"), (28, 94, 7.5, "maple"), (50, 100, 7, "cherry"), (56, 104, 6.5, "blossom"), (46, 86, 7.5, "zelkova"), (70, 46, 7, "maple"), (108, 41, 7.5, "oldpine"), (118, 45, 8, "oldpine"), (128, 50, 7, "cherry"), (20, 98, 6.5, "zelkova"), (64, 88, 6.0, "maple"), (78, 92, 6.5, "cherry"), (90, 112, 6.5, "zelkova"), (80, 114, 6, "maple"), (138, 60, 8, "oldpine"), (145, 68, 7.5, "pine"), (134, 82, 0, ""), (62, 58, 6.5, "blossom")):
    if h: tree_mark(W, x, N(x, z) - .1, z, h, k)
for _ in range(60):
    x, z = R.u(26, 150), R.u(34, 120)
    if PARK.contains(Point(x, z)) and not PLZ.buffer(1).contains(Point(x, z)) and not CHY.buffer(3).contains(Point(x, z)): (bush_mark(W, x, N(x, z) - .05, z, R.u(.45, .8), R.pick(["shrub", "azalea", "grass"])) if TER.inv(x, z)[1] > 12.5 and not Polygon([(33, 36), (64, 38), (60, 82), (32, 78)]).contains(Point(x, z)) else None)
zone("corner", Polygon([(12.6, 92), (29, 97), (25, 113), (3, 115.5), (7.5, 97)]).difference(ASPH.buffer(.02)), lambda x, z: N(x, z) + .03, soft(E["walk"], shade(E["walk"], .08), 1.0), E["curb"], 2.0)
zone("park", PARK, N, lawn_c, None, 2.6)

# ════════════ 5. 용흥궁 ════════════
YLO = YH.poly([(-10.6, -7.2), (13.2, -7.2), (13.2, 11.4), (-10.6, 11.4)]); YUP = YH.poly([(-13.6, -25.5), (19.5, -25.5), (19.5, -7.2), (-13.6, -7.2)])
stairs(W, YH, 9.4, 11.6, -7.2, Y_YU, Y_YL, .33, name="ystair", col=C["stone2"], cheeks=False)
stairs(W, YH, -9.6, -7.6, -7.2, Y_YU, Y_YL, .33, name="ystair2", col=C["stone2"], cheeks=False)
zone("ylo", YLO, Y_YL, soft(E["dirt"], E["dirt2"], .8), C["rubble"], 2.4); zone("yup", YUP, Y_YU, soft(E["dirt"], E["dirt2"], .8), C["rubble"], 2.4)
ph = dict(PAL["house"]); ph.update(wall=C["white"])
# 행랑채와 솟을대문 (앞줄)
g = Mesh(); hall(g, tuple(-3.6 + 2.35 * i for i in range(7)), (7.2, 9.9), .35, 2.25, ("hwa",) * 6, ("plank", "wall", "door2", "win2", "plank", "wall"), ("hwa",), ("hwa",), ph, roof="matbae", rh=1.5, E=.85, S=.6, base=.18, pr=.12, round_=False, dan=False, baseout=.25, steps=(), brackets=False, ends=True, lift=.18, step=.36); put(B, g, YH.x, Y_YL, YH.z, YH.a)
g = Mesh(); hall(g, (-6.9, -4.2), (7.2, 9.9), .10, 3.05, ("open",), ("open",), ("hwa",), ("hwa",), ph, roof="matbae", rh=1.55, E=.95, S=.6, base=.08, pr=.15, round_=False, dan=False, baseout=.2, steps=(), brackets=False, ends=True, lift=.22, step=.36)
for s in (-1, 1): q = Mesh(); box(q, -.045, .045, .14, 2.55, 0, 1.12, C["old"]); [box(q, -.08, .08, y, y + .10, .03, 1.09, C["wood_dk"]) for y in (.5, 1.3, 2.1)]; put(g, q, -5.55 + s * 1.12, 0, 7.4, 0)
put(B, g, YH.x, Y_YL, YH.z, YH.a); TWODECK.append([*YH(-5.55, 8.5), 2.6]); named("龍興宮", YH, -5.55, Y_YL + 2.78, 10.02, 1.25, .46, bg="#f2ead6", fg="#1e2226", edge="#7a5a3e")
# 안채(내전): ㄱ자
g = Mesh(); hall(g, tuple(-6.4 + 13.8 / 7 * i for i in range(8)), (-5.4, -3.0, -.9), .72, 2.35, ("win2", "door4", "door4", "open", "open", "door4", "door2"), ("wall", "win2", "wall", "win2", "win2", "wall", "wall"), ("wall", "wall"), ("wall", "wall"), ph, rh=2.3, E=1.1, base=.36, pr=.13, round_=False, dan=False, baseout=.8, steps=((.5, 1.6), (4.0, 1.2)), toe=1.05, ends=True, lift=.38); put(B, g, YH.x, Y_YL, YH.z, YH.a)
g = Mesh(); hall(g, tuple(-2.4 + 2.3 * i for i in range(3)), (-1.9, 1.9), .72, 2.35, ("win2", "door4"), ("wall", "win2"), ("wall",), ("win2",), ph, rh=2.0, E=1.05, base=.36, pr=.13, round_=False, dan=False, baseout=.6, steps=(), ends=True, lift=.34); WN = Fr(*YH(-4.6, 1.6), 14 - 90); put(B, g, WN.x, Y_YL, WN.z, WN.a)
# 사랑채(별전): ㄱ자, 누마루
g = Mesh(); hall(g, tuple(-2.0 + 2.3 * i for i in range(7)), (-19.6, -17.4, -15.2), .82, 2.4, ("door4", "door4", "open", "door4", "door4", "win2"), ("wall", "win2", "wall", "win2", "wall", "wall"), ("wall", "wall"), ("wall", "wall"), ph, rh=2.4, E=1.1, base=.42, pr=.13, round_=False, dan=False, baseout=.8, steps=((3.8, 1.6), (8.6, 1.2)), toe=1.05, ends=True, lift=.38); put(B, g, YH.x, Y_YU, YH.z, YH.a)
g = Mesh(); hall(g, (-2.3, 0, 2.3), (-1.9, 1.9), .98, 2.3, ("door4", "door4"), ("door4", "wall"), ("wall",), ("door4",), ph, rh=2.0, E=1.05, base=.42, pr=.13, round_=False, dan=False, baseout=.5, steps=(), ends=True, lift=.34); NM = Fr(*YH(13.2, -13.6), 14 + 90); put(B, g, NM.x, Y_YU, NM.z, NM.a)
# 비각(단청한 작은 집)과 비석
BG = Fr(*YH(-9.4, -17.6), 14); g = Mesh(); hall(g, (-1.5, 1.5), (-1.4, 1.4), .48, 2.35, ("plank",), ("wallY",), ("wallY",), ("wallY",), "palace", rh=1.9, E=1.0, base=.42, pr=.14, baseout=.55, steps=((0, 1.3),), lift=.38, step=.32)
for s in (-1, 1): F = Face((-1.5, 1.4), (1.5, 1.4), (0, 1)); [F.bar(g, 1.5 + s * .62 + .28 * math.cos(a) - .05, 1.5 + s * .62 + .28 * math.cos(a) + .05, 1.35 + .28 * math.sin(a) - .05, 1.35 + .28 * math.sin(a) + .05, .05, .075, C["blue"] if math.sin(a) < 0 else C["orange"]) for a in np.linspace(0, 2 * np.pi, 14)[:-1]]
put(B, g, BG.x, Y_YU, BG.z, BG.a); tile_wall(W, [BG(-3.6, 3.4), BG(-3.6, -3.4), BG(3.4, -3.4), BG(3.4, 1.0)], lambda x, z: Y_YU, 1.25, .36, body=C["rubble"], step=1.6, capw=.30); info_board(BG, 2.6, 3.0, "철종 잠저 구기비각", "임금이 되기 전에 살던 옛집 터", 0.0, 1.3, .9, y=Y_YU)
# 우물, 장독대, 담
x, z = YH(-3.4, -11.6)
for r in range(3): [W.box((x + .82 * math.cos(a + r * .3), Y_YU + r * .24, z + .82 * math.sin(a + r * .3)), (.30, .23, .46), M(R.pick(["#b3aa98", "#a59d8c"]), "stone"), yaw=-(a + r * .3)) for a in np.linspace(0, 2 * np.pi, 11)[:-1]]
W.cyl((x, z), .72, .72, Y_YU, Y_YU + .5, M("#2f4a52", "plain"), seg=14); WELL = (x, z)
for k in range(9): u, v = 11.4 - (k % 4) * .72, -5.2 + (k // 4) * .74 + 7.4; x, z = YH(u, v); r = R.u(.24, .36); W.cyl((x, z), r * .7, r, Y_YL, Y_YL + r * 1.2, M("#5f3a26", "plain"), seg=10, cap=False); W.cyl((x, z), r, r * .55, Y_YL + r * 1.2, Y_YL + r * 2.0, M("#6b4129", "plain"), seg=10); W.cyl((x, z), r * .66, r * .5, Y_YL + r * 2.0, Y_YL + r * 2.25, M("#4a2c1c", "plain"), seg=10)
yw = lambda x, z: Y_YL if YH.inv(x, z)[1] > -7.2 else Y_YU
tile_wall(W, [YH(-10.4, -7.4), YH(-10.4, 9.9), YH(-7.0, 9.9)], lambda x, z: Y_YL, 1.65, body=C["rubble"], upper=C["white"]); tile_wall(W, [YH(10.9, 9.9), YH(13.0, 9.9), YH(13.0, -7.0)], lambda x, z: Y_YL, 1.65, body=C["rubble"], upper=C["white"])
tile_wall(W, [YH(13.2, -7.4), YH(19.2, -7.4), YH(19.2, -25.2), YH(3, -25.2), YH(-13.4, -25.2), YH(-13.4, -7.4), YH(-10.6, -7.4)], lambda x, z: Y_YU, 1.55, body=C["rubble"])
for u, v, h, k in ((-1.5, -23.4, 8.5, "zelkova"), (4.5, -23.8, 9.5, "oldpine"), (11, -23.4, 8, "zelkova"), (16.8, -22.6, 7.5, "maple"), (17.0, -10.5, 5.5, "cherry"), (-6.0, -23.0, 8, "oldpine"), (7.6, 3.0, 4.6, "redmaple"), (-11.8, -10.0, 6, "maple")): x, z = YH(u, v); tree_mark(W, x, (Y_YL if v > -7 else Y_YU) - .1, z, h, k)
for u in np.arange(-12, 18, 1.9): x, z = YH(u, -24.2); bush_mark(W, x, Y_YU - .05, z, R.u(.4, .7), R.pick(["shrub", "azalea", "grass"]))
vY = stairs(W, YH, -7.0, -4.1, 11.4, Y_YL, N(*YH(-5.5, 12.6)) + .03, .34, name="ygate", cheeks=False)
for u in (-3.0, -1.6): stele(YH, u, 12.0, N(*YH(u, 12.0)), 1.25, .5)                      # 대문 앞 비석 둘
info_board(YH, -9.6, 12.8, "용흥궁", "철종이 임금이 되기 전 살던 집", 0.0, 1.5, .95)

# ════════════ 6. 이웃: 학교 · 천주교 성당 · 집들 ════════════
zone("sideW", SIDE, lambda x, z: N(x, z) + .12, soft(E["walk"], shade(E["walk"], .1), 1.0), E["curb"], 2.4)
zone("asph", ASPH, N, soft(E["asph"], E["asph2"], .8), None, 3.0)
YARD = Polygon([(48, -140), (68, -139), (164, -104), (170, -40), (150, -22), (66, -42), (52, -60)])
zone("school", YARD, N, soft(H_("#b59c78"), H_("#a98f6b"), .6), None, 5.0)
for x, z in LAMPS:
    q_ = Point(x, z); AB_ = ASPH.buffer(.75)
    if AB_.contains(q_): e_ = AB_.boundary.interpolate(AB_.boundary.project(q_)); x, z = float(e_.x), float(e_.y)
    y = GY(x, z); lamp(W, x, z, y); GLOW["lamp"].append(sp(x, y + 3.3, z)); assert not ASPH.contains(Point(x, z)), ("lamp", x, z)
LIM = sbox(-150, -396, 246, 256)
zone("shoulder", ASPH.buffer(3.0).union(SIDE.buffer(1.6)).intersection(sbox(-150, -172, 246, 256)), lambda x, z: N(x, z) + .012, soft(shade(E["walk"], .10), shade(E["walk"], .2), 1.0), None, 3.0)      # 길 가 포장
def yard_c(x, z):
    t = soft_t(x, z, .35); g_ = mix(E["yard"], E["soil2"], t); return mix(g_, lawn_c(x, z), float(sstep(-150, -230, z)) * .95 if z < -150 else float(sstep(.62, .8, t)) * .4)
zone("rest", LIM, N, yard_c, None, 6.0)
BLK = []; TAKEN = [z_[1] for z_ in ZONES if z_[0] not in ("rest",)]; KEEP = unary_union([p.buffer(.8) for p in TAKEN] + [ASPH.buffer(1.7), SIDE.buffer(.4)])
COLS = ["c9b79a", "b5775c", "d9d2c3", "a9604a", "c4c0b5", "e0d6c4", "9fa6a8", "b98f6f", "d3c39f"]
def block(cx, cz, w, d, h, deg, ty=None):
    """둘레 집: 화면에서 창과 간판을 그려 주는 상자(extras.blocks). deg = 지도에서 시계 방향으로 돌린 각도."""
    c_ = Fr(cx, cz, deg); q = [N(*c_(a, b)) for a in (-w / 2, w / 2) for b in (-d / 2, d / 2)]; y0 = min(q) - .3; BLK.append([round(cx, 1), round(cz, 1), round(w, 1), round(d, 1), round(h + max(q) - y0, 1), ty if ty is not None else (2 if h > 7 or R.chance(.4) else 4), R.i(99), R.pick(COLS), round(-deg, 1), round(y0, 2)])
OSM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ganghwa_osm.json")))["buildings"]; USED = []
for P in OSM:
    p = Polygon(P).buffer(0)
    if p.is_empty or p.area < 18 or KEEP.intersects(p.buffer(-.5)): continue
    r = p.minimum_rotated_rectangle; e = list(r.exterior.coords); a, b = np.array(e[0]), np.array(e[1]); c = np.array(e[2]); w, d = np.linalg.norm(b - a), np.linalg.norm(c - b); cen = r.centroid; USED.append(r.buffer(.8))
    block(cen.x, cen.y, w, d, R.pick([3.6, 6.6, 6.6, 9.6, 9.6, 12.6] if p.area > 60 else [3.6, 3.6, 6.6]), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
UU = unary_union(USED + [KEEP, YARD.buffer(2)]); HILL = Polygon([(-150, -396), (246, -396), (246, -160), (112, -190), (100, -300), (-40, -300), (-60, -230), (-150, -240)])
FL = Fr(40, -60, 14); PU = prep(UU); placed = []
for i in range(-14, 16):                                                           # 지도에 없는 자리는 어림으로 채운 집
    for j in range(-10, 24):
        u, v = i * 15.5 + R.u(-1.5, 1.5), j * 14.5 + R.u(-1.5, 1.5); x, z = FL(u, v); w, d = R.u(9, 13), R.u(8, 11); r = Fr(x, z, 14).rect(-w / 2 - .6, w / 2 + .6, -d / 2 - .6, d / 2 + .6)
        if not LIM.buffer(-4).contains(r) or PU.intersects(r) or HILL.intersects(r) or R.chance(.10): continue
        block(x, z, w, d, R.pick([3.6, 6.6, 6.6, 6.6, 9.6]), 14 + R.pick([0, 0, 0, 90])); placed.append(r)
# 강화초등학교(ㄱ자 4층)와 천주교 강화성당
for x_, z_, w_, dg_ in ((114, -104, 92, 18), (84, -128.5, 38, 18)):
    y = min(N(*Fr(x_, z_, dg_)(a, b)) for a in (-w_ / 2, w_ / 2) for b in (-5, 5)); q = Mesh(); box(q, -w_ / 2, w_ / 2, -1, 13.4, -5.2, 5.2, M("#ded3bd", "far"), M("#8f948f", "plain")); [box(q, -w_ / 2 - .15, w_ / 2 + .15, h_, h_ + .28, -5.35, 5.35, M("#c9553f" if h_ > 12 else "#efe9da", "plain")) for h_ in (3.2, 6.6, 10.0, 13.2)]; box(q, -5, 1, 13.4, 16.2, -4.6, 3.4, M("#ded3bd", "plain")); put(FAR, q, x_, y, z_, math.radians(dg_))
for q in ((111, -58),):
    F = Fr(*q, 20); pts = [F(-23, -13), F(23, -13), F(23, 13), F(-23, 13), F(-23, -13)]
    for a, b in zip(pts, pts[1:]): L = np.linalg.norm(np.array(b) - np.array(a)); n_ = int(L / 4); [flat_quad(DT, [tuple(np.array(a) + (np.array(b) - np.array(a)) * t + o) for t, o in ((k / n_, 0), ((k + 1) / n_, 0), ((k + 1) / n_, np.array([-(b[1] - a[1]), b[0] - a[0]]) / L * .12), (k / n_, np.array([-(b[1] - a[1]), b[0] - a[0]]) / L * .12))], E["lane"], .03) for k in range(n_)]
    for s in (-1, 1): p = [F(s * 23, w_) for w_ in (-2.6, 2.6)]; P3 = [V(a[0], N(*a), a[1]) for a in p]; [W.beam(a, a + V(0, 2.1, 0), .1, .1, E["lane"]) for a in P3]; W.beam(P3[0] + V(0, 2.1, 0), P3[1] + V(0, 2.1, 0), .1, .1, E["lane"])
CC = Fr(21.0, -127, 4 + 90); y = N(21, -127); q = Mesh(); box(q, -13, 11, -1, 8.6, -6, 6, C["brick"]); [q.quad(V(-13.4, 8.6, s * 6.5), V(11.4, 8.6, s * 6.5), V(11.4, 12.0, 0), V(-13.4, 12.0, 0), M("#5a5f66", "slate")) for s in (-1, 1)]; [q.tri(V(u, 8.6, -6), V(u, 8.6, 6), V(u, 11.8, 0), C["brick"]) for u in (-13, 11)]
for u in np.arange(-10.5, 9.5, 3.4):
    for s in (-1, 1): F = Face((u - .6, s * 6), (u + .6, s * 6), (0, s)); F.bar(q, 0, 1.2, 2.4, 6.4, .02, .08, C["stone"]); F.rect(q, .15, 1.05, 2.6, 6.2, .10, H_("#56636e"))
box(q, 9.0, 13.6, -1, 15.0, -2.3, 2.3, C["brick"]); q.beam(V(11.3, 15.0, 0), V(11.3, 17.6, 0), .16, .16, C["stone"]); q.beam(V(11.3, 16.7, -.7), V(11.3, 16.7, .7), .16, .16, C["stone"]); F = Face((13.6, -1.0), (13.6, 1.0), (1, 0)); F.bar(q, 0, 2.0, .1, 3.2, .02, .08, C["stone"]); F.rect(q, .2, 1.8, .15, 3.0, .10, M("#5a3c29", "wood")); put(B, q, CC.x, y, CC.z, CC.a)
# 길 위: 노란 중앙선, 건널목, 달리는 차, 세워 둔 차
def dash(P, w, col, up=.03, on=3.0, off=3.0, side=0.0):
    L = LineString(P); s = 0.0
    while s < L.length - on:
        n_ = max(1, int(on / 3));
        for k in range(n_):
            a, b = [np.array(L.interpolate(s + on * t).coords[0]) for t in (k / n_, (k + 1) / n_)]; d = (b - a) / max(np.linalg.norm(b - a), .01); nr = np.array([-d[1], d[0]]); flat_quad(DT, [a + nr * (side - w / 2), b + nr * (side - w / 2), b + nr * (side + w / 2), a + nr * (side + w / 2)], col, up)
        s += on + off
dash(GCH, .12, E["yellow"], .035, 3, 0, -.09); dash(GCH, .12, E["yellow"], .035, 3, 0, .09); dash(BUK[:9], .12, E["yellow"], .035, 3, 3)
def zebra(F, w=6.2, n_=7, d=2.8):
    for k in range(n_): u = -w / 2 + (k + .25) * w / n_; flat_quad(DT, [F(u, -d / 2), F(u + w / n_ * .5, -d / 2), F(u + w / n_ * .5, d / 2), F(u, d / 2)], E["lane"], .04)
zebra(Fr(37.4, -8, 16), 6.2); zebra(Fr(36, 25.6, 98), 6.6); zebra(Fr(71.2, 121.4, 104 - 90 + 90), 4.8, 5); zebra(Fr(37.0, -141, 4), 6.2)
for nm, x, z, dg in (("s", 48.6, -28, 106 - 90 - 90 + 0), ("w", 7.6, 76, 106), ("k", 148, 92, 135), ("b", 178, 58, 135), ("r", 88, -145, 14), ("w", 95, -143, 14), ("s", 34, 177, 5), ("k", 118, 194, 15)): park_car(nm, x, z, dg)
for li, (P, sgn, off, names) in enumerate(((GCH, 1, 1.75, ["w", "s", "k"]), (GCH, -1, -1.75, ["b", "r"]), (BUK[:9], 1, 1.6, ["k", "w"]), (BUK[:9], -1, -1.6, ["s"]))):
    L = LineString(P); ss = np.arange(3, L.length - 3, 5.0); q = []
    for s in ss: a, b = np.array(L.interpolate(s).coords[0]), np.array(L.interpolate(s + 1).coords[0]); d = b - a; nr = np.array([-d[1], d[0]]); p = a + nr * off * -1; q.append([round(float(p[0]), 2), round(N(*p) + .02, 2), round(float(p[1]), 2)])
    q = q[::sgn]
    for j, nm in enumerate(names): PARTS.append((f"drv{li}_{j}", f"car{nm}", CARM[nm], tuple(q[0]), 0.0, {"kind": "drive", "path": q, "speed": 7.5 if li < 2 else 5.5, "phase": (j + .31 * li) / len(names), "half": 2.3, "lane": li, "stop": None, "zone": None}))

def pole(x, z, deg, h=8.6):
    y = N(x, z); W.cyl((x, z), .17, .12, y - .3, y + h, M("#a8a69e", "plain"), seg=9); F = Fr(x, z, deg); t = Mesh(); [t.beam(V(-.9, h_, 0), V(.9, h_, 0), .09, .09, M("#8b8f90", "plain")) for h_ in (h - .5, h - 1.3)]; t.cyl((.45, 0), .22, .22, h - 2.6, h - 1.7, M("#b9bcbb", "plain"), seg=10); put(W, t, x, y, z, F.a); return [V(*(lambda p: (p[0], y + h_ + .08, p[1]))(F(u, 0))) for u, h_ in ((-.8, h - .5), (.8, h - .5), (-.8, h - 1.3), (.8, h - 1.3))]
for P in ([(-32, 214, 16), (-20, 168, 16), (-1, 96, 14), (11, 52, 16), (20, 14, 16)], [(38, -46, 4), (32, -90, 4), (30.6, -134, 4)], [(6, 183, 95), (47, 186.6, 95), (98, 196.6, 105)], [(130, 122, 45), (160, 86, 45), (186, 60, 45)]):
    prev = None
    for x, z, dg in P:
        cur = pole(x, z, dg)
        if prev is not None:
            for a, b in zip(prev, cur): pts = [a + (b - a) * t - V(0, 1.1 * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, 7)]; [DT.beam(p, q_, .025, .025, M("#2b2d2f", "plain")) for p, q_ in zip(pts, pts[1:])]
        prev = cur
for x, z in ((60.4, 141), (60.0, 147), (59.4, 155), (64.4, 138), (57.6, 168), (57.2, 173.5), (67.6, 191.2), (74, 192.8)):                 # 골목 화분
    y = N(x, z); W.cyl((x, z), .26, .34, y - .05, y + .42, M(R.pick(["#8f5a3e", "#a9684a", "#7a7f82"]), "plain"), seg=10, top=E["soil2"]); bush_mark(W, x, y + .38, z, .34, R.pick(["shrub", "azalea"]))

# ════════════ 바닥 그리기 ════════════
acc = None
for z_ in ZONES:
    name, poly, hf, cf, wall, step, draw = z_; p = poly if acc is None else poly.difference(acc.buffer(1e-4)); acc = poly if acc is None else acc.union(poly); z_.append(p)
for i, (name, poly, hf, cf, wall, step, draw, p) in enumerate(ZONES):
    far_ = name in ("rest",)
    if draw:
        for q in _pieces(p): surface(FAR if far_ else W, q, hf, cf, step)
    if wall is None or not draw: continue
    for q in _pieces(p):
        for ring in [q.exterior] + list(q.interiors):
            L = ring.length; n_ = max(3, int(L / 1.4)); cs = sorted(set([L * k / n_ for k in range(n_)] + [ring.project(Point(c)) for c in ring.coords[:-1]])); pts = [np.array(ring.interpolate(s).coords[0]) for s in cs]; ccw = Polygon(ring).exterior.is_ccw
            for a, b in zip(pts, pts[1:] + pts[:1]):
                d = b - a; l = np.linalg.norm(d)
                if l < .02: continue
                nr = np.array([d[1], -d[0]]) / l * (1 if ccw else -1) * (1 if ring is q.exterior or True else -1); m_ = (a + b) / 2; m_ = m_ + nr * .06
                if q.contains(Point(m_)): nr = -nr; m_ = (a + b) / 2 + nr * .06
                hi = [hf(*a), hf(*b)]; lo = [GY(*(a + nr * .06 + (b - a) * .02)), GY(*(b + nr * .06 - (b - a) * .02))]
                if max(hi[0] - lo[0], hi[1] - lo[1]) < .03: continue
                lo = [min(GY(*(a + nr * .06 + (b - a) * t_)) for t_ in (.02, .2, .5, .8, .98))] * 2      # 한쪽 끝이 계단 밑(높은 곳)에 닿으면 벽 밑이 비스듬히 들려 세모 구멍이 나요: 가장 낮은 땅까지 내려요
                W.quad(V(a[0], min(lo[0], hi[0]) - .25, a[1]), V(b[0], min(lo[1], hi[1]) - .25, b[1]), V(b[0], hi[1], b[1]), V(a[0], hi[0], a[1]), wall)

# ── 고려궁지 숲과 둘레 나무, 북산
G = {}
def free(x, z, r): i, j = int(x // 5), int(z // 5); return all((x - p) ** 2 + (z - q) ** 2 > r * r for a in range(i - 2, i + 3) for b in range(j - 2, j + 3) for p, q in G.get((a, b), []))
def plant(x, z, h, k, post=True): G.setdefault((int(x // 5), int(z // 5)), []).append((x, z)); tree_mark(W if post else FAR, x, GY(x, z) - .15, z, h, k, post=post)
for x, z, h, k in ((20, -178, 8, "zelkova"), (12, -186, 9, "zelkova"), (2, -196, 8, "oldpine"), (36, -176, 7, "maple"), (70, -176, 8, "zelkova"), (80, -170, 7.5, "oldpine"), (76, -186, 7, "cherry"), (92, -190, 8, "oldpine"), (44, -184, 6.5, "redmaple"), (66, -186, 6.5, "cherry"), (-14, -214, 8, "zelkova"), (-22, -232, 8.5, "oldpine"), (14, -240, 7.5, "oldpine"), (-20, -250, 9, "oldpine"), (100, -224, 8, "zelkova"), (36, -240, 7, "oldpine"), (30, -288, 9, "oldpine"), (100, -248, 9, "zelkova"), (72, -288, 9, "oldpine"), (18, -198.5, 0, ""), (-4, -222, 6.5, "cherry"), (26, -181, 6, "cherry")):
    if h: plant(x, z, h, k)
for u, v, h, k in ((-6.4, 13.6, 9.5, "zelkova"), (3.4, 17.2, 7.0, "maple")): x, z = IBC(u, v); plant(x, z, h, k)
for k in range(8): shrubs(GATE, [-8.4 - (k % 2) * 1.2], 4.0 + k * 1.9, None, .75, R.pick(["shrub", "azalea"])); shrubs(GATE, [8.6 + (k % 2) * 1.2], 4.0 + k * 1.9, None, .75, R.pick(["shrub", "azalea"]))
INSIDE = GUNG.buffer(-2); pi_ = prep(INSIDE); hill = prep(HILL)
cnt = 0
for _ in range(9000):
    x, z = R.u(-146, 242), R.u(-392, -150); q = Point(x, z)
    if pi_.contains(q) or not hill.contains(q) or ASPH.buffer(3).contains(q) or not free(x, z, 5.2 if z > -330 else 7.0): continue
    plant(x, z, R.u(7, 11), R.pick(["oldpine", "oldpine", "pine", "zelkova", "zelkova", "maple", "cherry"]), post=False); cnt += 1
print("hill trees", cnt)
for _ in range(420):
    x, z = R.u(-34, 110), R.u(-298, -156)
    if pi_.contains(Point(x, z)) and GUNG.contains(Point(x, z)) and not unary_union(PATHS).buffer(.5).contains(Point(x, z)) and abs(GY(x, z) - N(x, z)) < .03: (wildflower if R.chance(.12) else tuft)(DT, x, N(x, z), z, R, R.pick([H_("#8aa552"), H_("#77953f"), H_("#a3a052")]))
for _ in range(120):
    x, z = R.u(-140, 240), R.u(-130, 250); q = Point(x, z)
    if UU.intersects(q.buffer(2.4)) or any(r.intersects(q.buffer(1.6)) for r in placed) or not free(x, z, 9): continue
    plant(x, z, R.u(5, 8), R.pick(KINDS), post=False)

# ── 먼 산과 들, 읍내 집들
def HF(x, z):
    g_ = lambda cx, cz, h, sx, sz: h * math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
    return max(-1.5, g_(60, -640, 118, 460, 250) + g_(-560, -760, 92, 420, 300) + g_(-380, 1180, 205, 470, 330) + g_(430, 60, 40, 150, 170) + g_(-2600, -500, 400, 900, 900) + g_(-2500, 1500, 430, 900, 800) + g_(900, -1250, 95, 620, 420) + g_(1500, 1500, 120, 800, 500) - .5)
def HW(x, z):
    cx, cz = min(max(x, GX0 + 12), GX1 - 12), min(max(z, GZ0 + 8), GZ1 - 8); d = math.hypot(x - cx, z - cz); w = 1 - float(sstep(0, 230, d)); return N(cx, cz) * w + HF(x, z) * (1 - w)
def far_c(x, z):
    h = HW(x, z); t = soft_t(x * .2, z * .2, .5); f = mix(H_("#47633a"), H_("#66803f"), float(np.clip(soft_t(x * .06, z * .06, 1.0) * .7 + soft_t(x * .3, z * .3, 1.0) * .4, 0, 1))); p = mix(H_("#9a968a"), H_("#a5a28f"), t); q = mix(H_("#8f9a5a"), H_("#a8a468"), t); return mix(mix(p, q, float(sstep(500, 900, math.hypot(x, z)))), f, float(sstep(14, 34, h)))
rr = [0]; xs_ = sorted(set(list(np.arange(-4200, -400, 190)) + list(np.arange(-400, 501, 25)) + list(np.arange(500, 4201, 190)))); zs_ = sorted(set(list(np.arange(-4200, -650, 190)) + list(np.arange(-650, 501, 25)) + list(np.arange(500, 4201, 190)))); hole = sbox(-150, -396, 246, 256)
gv = {}
def fv(x, z):
    if (x, z) not in gv: gv[(x, z)] = len(FAR.p); FAR.p.append(V(x, HW(x, z) - .02, z)); FAR.c.append(far_c(x, z))
    return gv[(x, z)]
xs_ = sorted(set([float(round(a, 1)) for a in xs_] + [-150.0, 246.0])); zs_ = sorted(set([float(round(a, 1)) for a in zs_] + [-396.0, 256.0]))
for a, b in zip(xs_, xs_[1:]):
    for c, d in zip(zs_, zs_[1:]):
        if a >= -150 and b <= 246 and c >= -396 and d <= 256: continue
        q = [fv(a, c), fv(a, d), fv(b, d), fv(b, c)]; FAR.i += [q[0], q[1], q[2], q[0], q[2], q[3]]
GROVES = []
for i in range(-46, 47):
    for j in range(-24, 52):
        u, v = i * 17.5 + R.u(-2, 2), j * 17.0 + R.u(-2, 2); x, z = FL(u, v)
        if -162 < x < 258 and -410 < z < 268: continue
        h = HW(x, z); d = math.hypot(x - 40, z)
        if h > 22 or d > 760 or i % 5 == 0 or j % 6 == 0 or R.chance(.12): continue
        ty, hh = (0, R.pick([20.0, 32.0, 42.0])) if (z > 420 and R.chance(.05)) else (R.pick([2, 4, 4]), R.pick([3.6, 6.6, 6.6, 9.6])); w, dd_ = (34, 12) if ty == 0 else (R.u(9, 15), R.u(9, 13)); BLK.append([round(x, 1), round(z, 1), round(w, 1), round(dd_, 1), hh, ty, R.i(99), R.pick(COLS), -14, round(h - .5, 1)])
for _ in range(260):
    a, d = R.u(0, 6.283), R.u(300, 900); x, z = d * math.cos(a), d * math.sin(a)
    if HW(x, z) > 20: r = R.u(14, 30); GROVES.append([round(x, 1), round(z, 1), round(r, 1), round(HW(x, z) + R.u(4, 8), 1), round(r * .9, 1)])

# ════════════ 사람 ════════════
for F, u, v, y, a in ((GATE, 2.6, vG + 5.0, None, .2), (GATE, 3.4, vG + 5.4, None, 2.6), (GATE, -3.6, vG + 2.2, None, 3.1), (GATE, -2.6, 2.9, Y_GATE, 3.1), (OGJ, 2.8, 6.4, Y_OG, 3.1), (OGJ, 3.6, 6.2, Y_OG, 2.9), (OGJ, -3.0, 9.8, None, 3.1), (DHN, 3.4, 6.2, Y_DH, 3.1), (DHN, -4.6, 6.0, Y_DH, 2.8), (BELL, 1.6, 4.6, Y_BELL, 3.1), (IBC, 1.4, 12.6, Y_IB, 2.6), (IBC, 2.2, 13.2, Y_IB, .4),
                      (CH, -14.6, -2.4, Y_CH, 0), (CH, -14.0, 3.4, Y_CH, 1.7), (CH, 2.0, 8.4, Y_CH, 3.0), (OUTG, 2.6, 14.4, None, 3.1), (YH, -2.4, 4.0, Y_YL, 3.1), (YH, 3.6, 3.2, Y_YL, 2.9), (YH, 4.0, -12.6, Y_YU, 3.1), (YH, -7.2, 13.4, None, 3.0), (PV, 1.0, .4, None, 1.0), (PV, 4.0, 3.0, None, 2.0), (CF, 1.6, 3.6, None, 3.0), (TER, 3.4, vT + 1.6, None, 2.6)):
    x, z = F(u, v); person(F, u, v, (GY(x, z) if y is None else y) + (.72 if F is PV and u == 1.0 else 0), a)
for u, v in ((-4.2, -1.75), (.35, 1.7), (2.6, -1.7)): x, z = CH(u, v); crowd_person(IN, x + .0, z, CH.yaw((1, 0)) - math.pi / 2, R, y=Y_CH + .72, pose=0)
walk = []
for x, z, x1, z1 in ((60.5, -200, 60.6, -234), (74, 60, 80, 100), (62, 146, 60, 174), (46, -30, 47.5, -80), (12, 60, 2, 96), (62, 184, 96, 191.4)): d = math.hypot(x1 - x, z1 - z); walk.append((x, z, -math.atan2(z1 - z, x1 - x), d))
_n = len(PARTS); add_walkers(PARTS, walk, R, y=0.0, ground=True)
for k in range(_n, len(PARTS)): p = PARTS[k]; PARTS[k] = (p[0], p[1], p[2], (p[3][0], p[3][1] + N(p[3][0], p[3][2]), p[3][2]), *p[4:])

# ════════════ 걸을 수 있는 곳 · 기억 조각 자리 ════════════
WALK = unary_union([PARK, PLZ, Polygon([(12.6, 92), (29, 97), (25, 113), (3, 115.5), (7.5, 97)]), CHY.buffer(-.4), OUTG.rect(-5.4, 5.4, -8.6, 2.5), OUTG.rect(-2, 2, 0, vS + 2), ING.rect(-3, 3, -5, 6), YLO.union(YUP).buffer(.01).buffer(-.2), YH.poly([(-12.6, 11.6), (13.2, 11.6), (15.2, 20.0), (-18, 17.5)]), YH.rect(-8, -3, 8, 14), GUNG.buffer(-.6), Polygon([(30, -166), (37, -150), (50, -148.6), (72, -150), (76, -157), (66, -166)]).buffer(.5), road(LANE, 3.4), road([(58, 181.6), (70, 184.8), (96, 191)], 3.4), road(BUK[1:9], 9.8), road([(108, 32), (40, 26), (25, 24), (-6, 16)], 10.4), road([(118, 121), (109, 125.6), (98, 127), (72, 121.6), (50, 115), (24, 121), (4, 119)], 5.4), road([(40, 26), (30, 66), (21, 106), (22, 120)], 4.6), road([(-10, 172), (15, 180), (26, 182), (58, 183), (85, 189), (104, 194)], 4.6), road([(36, -146.5), (63, -146.5), (86, -141)], 5.0)]).buffer(.05)
WALK = max(_pieces(WALK), key=lambda q: q.area).simplify(.25)
for ring in [WALK.exterior] + [r for r in WALK.interiors if Polygon(r).area > 30]:
    c = [(round(a, 2), round(b, 2)) for a, b in ring.coords]; FENCES += [[*a, *b, -30.0, 70.0] for a, b in zip(c, c[1:])]
def at(F, u, v, y=None): x, z = F(u, v); return sp(x, GY(x, z) if y is None else y, z)
SPOTS.update({"start": at(GATE, 1.0, vG + 7.6), "gate": at(GATE, 0, 0, Y_GATE + .3), "c-start": at(OUTG, .6, 14.6), "c-gate": at(OUTG, 0, 0, Y_OUT + .2), "y-start": at(YH, -6.6, 14.0), "y-gate": at(YH, -5.5, 8.5, Y_YL + .1),
              "f-gate": at(GATE, 0, -3.6, Y_GATE), "f-ibang": at(IBC, 1.0, 10.8, Y_IB + .03), "f-donghun": at(DHN, 0, 6.6, Y_DH), "f-bell": at(BELL, 0, 4.4, Y_BELL), "f-og": at(OGJ, 0, 5.8, Y_OG), "f-uigwe": at(OGJ, -6.6, 6.0, Y_OG), "f-capital": at(Fr(60.6, -214, 22), 0, 0),
              "c-out": at(ING, 0, 4.4), "c-bell": at(CH, -15.4, .6, Y_CH), "c-front": at(CH, -13.3, 0.0, Y_CH), "c-nave": at(CH, -6.3, 0.0, Y_CH + .72), "c-altar": at(CH, 4.9, 0.0, Y_CH + .72), "c-bodhi": at(CH, -6.4, -7.0, Y_CH), "c-ship": at(OUTG, -3.4, 14.4),
              "y-an": at(YH, .6, 2.6, Y_YL), "y-sarang": at(YH, 4.0, -11.4, Y_YU), "y-bi": at(BG, 0, 3.4, Y_YU), "y-well": at(Fr(*WELL, 0), 1.7, .4, Y_YU), "p-chim": at(CF, .2, 3.4), "p-sil": at(PV, -4.0, 2.4), "p-samil": at(MN, 0, 3.2)})
NIGHT = {"glow": {k: v for k, v in GLOW.items() if v}, "warm": WARM, "spots": [{"at": sp(*(lambda p: (p[0], 15.2, p[1]))(GATE(0, vG + 5))), "to": sp(GATE.x, Y_GATE + 4, GATE.z), "color": "#ffdca8", "power": 1.0}, {"at": sp(*(lambda p: (p[0], Y_CH + .3, p[1]))(CH(-18.5, 5))), "to": sp(*T_(-9, 5, 0)), "color": "#ffd9a0", "power": 1.0}, {"at": sp(*(lambda p: (p[0], Y_CH + .3, p[1]))(CH(-2, 11.6))), "to": sp(*T_(0, 5, 0)), "color": "#ffd9a0", "power": .8}]}
extras = {"spots": SPOTS, "water": -60.0, "minWalkY": -3.0, "cell": .5, "twoDeck": [[round(float(a), 2) for a in t] for t in TWODECK], "fences": FENCES, "ground": False, "backdrop": "none", "camCollide": True, "camMax": 16.0, "signs": SIGNS, "night": NIGHT, "blocks": BLK, "fogAt": [420, 3600]}

def save_all(out):
    groups = [(W, "ganghwa-walk", "1", 110.0), (B, "ganghwa-hall", "1", 110.0), (IN, "ganghwa-walkin", "1", 200.0), (DT, "ganghwa-nowalk-detail", "0", 110.0), (CEIL, "ganghwa-nowalk-ceil", "0", 200.0), (FAR, "ganghwa-nowalk-far", "0", 700.0)]
    bake = {n: b for _, n, b, _ in groups}; p0 = glbkit._pack
    def tuned(mesh, name):
        os.environ["GLB_BAKE"] = "0" if os.environ.get("GH_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); os.environ["GLB_AO_POINTS"] = "500000"; return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, t) for m, n, _, t in groups if len(m.i)], out, "ganghwa-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "ganghwa-movers.glb"), "ganghwa movers", extras)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ganghwa.glb"
    for n_, m_ in (("walk", W), ("hall", B), ("in", IN), ("detail", DT), ("ceil", CEIL), ("far", FAR)): print("tris", n_, len(m_.i) // 3)
    save_all(out); print("spots", SPOTS); print("blocks", len(BLK), "fences", len(FENCES), "signs", len(SIGNS))
