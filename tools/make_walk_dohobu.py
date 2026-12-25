"""문학동 '걸어 보기' 장면을 코드로 만듭니다: 인천도호부 관아(2001년에 재현한 시설) – 인천향교. (AI 생성 아님, 2026-12-23)

사진과 안내도, 답사 글, 지도의 길·건물 자리를 눈으로 보고 자리와 방향을 맞춘 어림 모형이에요. 사진은 넣지 않았어요.
- 좌표: 원점 = 동경 126.6875, 북위 37.43925. x = 동쪽, z = 남쪽, y = 위(m, 매소홀로 찻길 = 0). 지도와 같은 방향이에요.
  incheon-dohobu(126.687803, 37.439069) = (26.8, 20.1), incheon-hyanggyo(126.686954, 37.439534) = (-48.3, -31.5)
- 관아: 매소홀로 → 벽돌 문기둥 정문 → 모래 앞마당과 아문(이층 누각, 양옆 행랑) → 서쪽 객사(솟을 삼문, 잔디 단 사이 돌계단, 가운데가 높은 정청과 양쪽 익헌, 공수) / 동쪽 동헌(솟을 중문, 사주문)
- 향교: 홍살문·하마비 → 솔숲 사이 붉은 길과 계단 → 외삼문 → 높은 축대와 가파른 돌계단 → 명륜당(5칸 × 2칸)·동재·서재(4칸 × 2칸)·재실·수복청 → 돌계단 → 대성전(3칸 × 3칸)·동무·서무(3칸 × 1칸)
- 둘레: 북쪽 승학산 숲, 남쪽 문학산, 남동쪽 문학경기장, 동쪽 무형문화재 전수교육관(어림), 동네 집들(어림)
사용: FOLIAGE=1 python make_walk_dohobu.py ../assets/walk/dohobu.glb   (빨리 보기: DH_FAST=1)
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
import glbkit, figures as FG
from glbkit import Mesh, hexcol, save_parts, save_tile_groups, tree_mark, bush_mark
from walkkit import Rand, add_walkers, crowd_person, car, bench, lamp, tuft, wildflower, cloth_flag, soft_t, walker_parts, mirror_z, SKIN, HAIR
from figures import ellipsoid
from dapdong_kit import M, mix, shade, tint
import hanok_kit as K
from hanok_kit import V, C, Face, box, put, hall, Roof, bay, leaf, plaque, tile_wall, PAL

R = Rand(1459); W, B, IN, DT, FAR = (Mesh() for _ in range(5)); PARTS, SIGNS, FENCES, TWODECK = [], [], [], []
GLOW = {"lamp": [], "ball": []}; WARM = []; SPOTS = {}
H_ = hexcol
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
def sstep(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Fr:
    """돌린 자리: (u, v) → (x, z). deg = 위에서 볼 때 시계 방향(도). u = 가로(정면을 마주 볼 때 왼→오른), v = 앞쪽(0도 = 남쪽)."""
    def __init__(s, x, z, deg=0): s.x, s.z, s.a = x, z, math.radians(deg); s.c, s.s = math.cos(s.a), math.sin(s.a)
    def __call__(s, u, v): return (s.x + u * s.c - v * s.s, s.z + u * s.s + v * s.c)
    def inv(s, x, z): dx, dz = x - s.x, z - s.z; return dx * s.c + dz * s.s, -dx * s.s + dz * s.c
    def rect(s, u0, u1, v0, v1): return Polygon([s(u0, v0), s(u1, v0), s(u1, v1), s(u0, v1)])
    def yaw(s, n=(0, 1)): d = np.array(s(*n)) - np.array(s(0, 0)); return math.atan2(d[0], d[1])                      # 글자판·사람이 보는 쪽(0 = 남쪽)
SOUTH, WEST, NORTH, EAST = 0, 90, 180, 270                                                                    # 정면이 보는 쪽(Fr 의 deg)
def rect(x0, x1, z0, z1): return sbox(min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1))

# ════════════ 자리와 높이 (건물 자리는 지도의 윤곽) ════════════
Y1, YW, YE, YA = 1.75, 5.15, 4.0, 1.75                                             # 관아: 안마당 · 객사 윗마당 · 동헌 윗마당 · 아문 단
YG, YM, YD = 4.3, 9.1, 10.85                                                       # 향교: 외삼문 · 명륜당 마당 · 대성전 마당
AM = Fr(42.9, 45.4); GKC = Fr(8.8, -7.9); GKW = Fr(-1.55, -7.9); GKE = Fr(19.15, -7.9); DHN = Fr(43.8, 3.9); SAM = Fr(8.8, 32.2); JM = Fr(43.8, 32.9); SJ = Fr(63.4, 26.4, WEST)
GSW = Fr(-10.7, 18.1, EAST); GSN = Fr(-5.4, 15.0)
OG = Fr(-42.6, 1.0); MR = Fr(-50.9, -9.7); DJ = Fr(-36.9, -16.7, WEST); SJE = Fr(-61.0, -16.7, EAST); JS = Fr(-35.4, -8.0); SBE = Fr(-26.2, -18.6, WEST); SBN = Fr(-29.6, -27.0); DS = Fr(-48.2, -32.4); DMU = Fr(-37.4, -26.4, WEST); SMU = Fr(-59.0, -26.4, EAST)
HS = Fr(-42.6, 53.0); MG = Fr(-3.0, 70.2)
def RZ(x): return float(np.interp(x, [-345, -274, 151, 279], [78, 77, 91, 81]))    # 매소홀로 가운데 줄
RW, SW = 21.0, 4.6                                                                 # 찻길 폭, 인도 폭
def yf(x, z): return .16 + .60 * float(sstep(0, 1, np.clip((68.5 - z) / 14.5, 0, 1)))          # 정문에서 아문 앞까지 완만히 오르는 모래 앞마당

# ════════════ 땅 높이 ════════════
_ctl = [(-160, 70, .0), (-80, 70, .1), (-43, 68, .1), (0, 68, .15), (45, 68, .15), (90, 70, .15), (180, 74, 0), (-160, 100, 0), (0, 100, 0), (180, 100, 0), (-160, 150, 0), (0, 150, 0), (180, 150, 0), (-80, 125, 0), (80, 125, 0), (-43, 84, 0), (40, 86, 0),
        (-43, 60, .30), (-43, 53, .50), (-43, 45, 1.7), (-43, 36, 2.1), (-43, 26, 2.6), (-43, 19, 3.8), (-43, 9, 4.2), (-43, 5, 4.3), (-30, 55, .7), (-22, 45, 1.1), (-22, 57, .7), (20, 57, .8), (45, 57, .8), (76, 57, .8), (-30, 30, 2.2), (-22, 30, 1.9), (-18, 18, 3.0), (-18, 5, 5.0), (-18, -10, 6.8), (-20, -22, 8.6), (-26, 0, 5.4), (-32, 8, 4.4),
        (-34, 2, 4.6), (-52, 4, 4.5), (-60, 2, 4.8), (-68, 0, 5.6), (-68, -14, 8.8), (-70, -32, 11.6), (-60, 20, 3.8), (-60, 40, 2.0), (-62, 60, .4), (-80, 30, 3.0), (-85, 0, 6.4), (-85, -30, 11.5), (-48, -43, 13.4), (-30, -34, 11.4), (-20, -34, 11.0), (-30, -44, 14.0),
        (0, -21, 6.8), (25, -21, 6.8), (32, -12, 5.6), (50, -10, 5.4), (66, -10, 5.4), (68, 5, 4.2), (68, 20, 2.8), (70, 34, 1.8), (75, 48, 1.2), (90, 40, 1.4), (90, 10, 3.0), (90, -8, 6.0), (90, -24, 10), (20, 20, 1.7), (45, 25, 1.7), (20, -5, 5.0), (45, 0, 4.0), (0, 0, 5.0), (0, 25, 1.7), (20, 45, 1.1), (50, 45, 1.1), (0, 45, 1.1),
        (0, -45, 14), (30, -45, 14), (60, -45, 14.5), (0, -80, 25), (40, -80, 25), (90, -80, 26), (-40, -80, 27), (-80, -70, 23), (-40, -120, 42), (20, -120, 38), (90, -120, 36), (-100, -110, 40), (-100, -170, 62), (0, -170, 56), (90, -170, 48), (180, -170, 34), (180, -100, 22), (180, -40, 9), (180, 20, 3), (125, 20, 2.6), (140, -40, 13), (-160, -170, 58), (-160, -100, 33), (-160, -40, 11), (-160, 20, 2.4), (-129, 40, 1.2), (-129, -10, 5.0), (-110, -30, 10)]
_a = np.array(_ctl, float); _rbf = RBFInterpolator(_a[:, :2], _a[:, 2], kernel="thin_plate_spline", smoothing=1.0)
GX0, GX1, GZ0, GZ1, GS = -160.0, 180.0, -172.0, 150.0, 2.0
_gx, _gz = np.arange(GX0, GX1 + .1, GS), np.arange(GZ0, GZ1 + .1, GS); _XX, _ZZ = np.meshgrid(_gx, _gz); _HH = _rbf(np.c_[_XX.ravel(), _ZZ.ravel()]).reshape(_XX.shape)
_rz = np.interp(_XX, [-345, -274, 151, 279], [78, 77, 91, 81]); _HH = _HH * np.clip((_rz - RW / 2 - 1 - _ZZ) / 5, 0, 1)      # 큰길부터 남쪽은 평평하게(문학산은 먼 풍경에서 솟아요)
def N(x, z):
    """길과 비탈의 바탕 땅 높이."""
    i = min(max((x - GX0) / GS, 0), len(_gx) - 1.001); j = min(max((z - GZ0) / GS, 0), len(_gz) - 1.001); a, b = int(i), int(j); s, t = i - a, j - b
    return float((_HH[b, a] * (1 - s) + _HH[b, a + 1] * s) * (1 - t) + (_HH[b + 1, a] * (1 - s) + _HH[b + 1, a + 1] * s) * t)

# ════════════ 색 ════════════
E = dict(asph=H_("#7c8085"), asph2=H_("#868a8f"), lane=H_("#e9e8e2"), yellow=H_("#d9a93a"), walk=M("#c9c4ba", "slab"), bpave=M("#a9695a", "bpave"), bpave2=M("#b27a66", "bpave"), curb=M("#b9b5aa", "stone"), lawn=M("#7f9a48", "turf"), lawn2=M("#6d8a3c", "turf"), lawn3=M("#93a653", "turf"),
         soil=H_("#a08a6a"), soil2=H_("#8f7a5c"), sand=M("#d6c4a2", "stucco"), sand2=M("#c2ab84", "stucco"), slab=M("#bcb7ab", "slab"), slab2=M("#a8a297", "slab"), step=M("#cfc8b8", "stone"), step2=M("#c2bbab", "stone"), iron=M("#3a3d40", "plain"), straw=M("#c9a862", "stucco"), straw2=M("#b08f4e", "stucco"), leaf=M("#7a7f45", "turf"), leaf2=M("#8a7a4a", "stucco"), sago=M("#a7a094", "ashlar"), gbrick=M("#8d8f8c", "brick"))
NAVY, WHITE_, INK, SCAR = M("#26375c", "plain"), M("#efe9dc", "plain"), M("#22252a", "plain"), M("#9c3428", "plain")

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
ZONES = []                                                                    # [이름, 다각형, 높이 함수, 색 함수, 옆면 색, 칸 크기, 그리기] — 앞에 넣은 것이 위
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
def Nr(x, z): return N(x, z) + .02

# ── 계단: 발판을 하나씩 놓고, 그 아래 땅은 감춰요
def stairs(m, F, u0, u1, v_top, y_top, y_bot, run, col=None, rail=None, cheeks=True, name="stair", land=()):
    """F 자리에서 v_top(위 끝)부터 앞(+v)으로 내려가는 계단. rail = 돌난간을 세울 u 자리. 돌려주는 값: 아래 끝 v."""
    n = max(2, int(math.ceil((y_top - y_bot) / .172))); r = (y_top - y_bot) / n; t = Mesh(); v = v_top; tops = [(v_top, y_top)]
    for k in range(n):                                                          # k 번째 디딤판(위에서부터 한 칸씩 낮아짐)
        y = y_top - r * (k + 1); d = run + (1.2 if k in land else 0)
        if k < n - 1: lo_ = min(y - 2.3, *(N(*F(u_, v_)) - 1.6 for u_ in (u0, u1) for v_ in (v, v + d))); box(t, u0 - (.31 if cheeks else 0), u1 + (.31 if cheeks else 0), lo_, y - .14, v, v + d, C["stone2"]); box(t, u0, u1, y - .16, y, v, v + d, col or (E["step"] if k % 2 else E["step2"]))
        v += d if k < n - 1 else 0; tops.append((v, y))
    TU, TY = [p[0] for p in tops], [p[1] for p in tops]
    if cheeks:
        for u in (u0 - .17, u1 + .17):
            K_ = [tops[0]] + [q_ for i_ in range(1, len(tops) - 1) for q_ in ([tops[i_], tops[i_ + 1]] if abs((tops[i_ + 1][0] - tops[i_][0]) - run) > .3 else [])] + [tops[-1]]
            for a, b in zip(K_, K_[1:]):
                if b[0] - a[0] > 1e-6: t.beam(V(u, a[1] - .02, a[0] - .02), V(u, b[1] - .02 + (r if b is K_[-1] else 0), b[0] + .02), .34, .62, C["stone"])
    if rail:                                                                    # 돌난간: 네모 기둥, 둥근 돌대, 작은 받침(하엽)
        for u in rail:
            L = tops[-1][0] - tops[0][0]; q = max(1, int(round(L / 1.9))); vs = [tops[0][0] + .05 + (L - .1) * i / q for i in range(q + 1)]; pts = [V(u, float(np.interp(v_, TU, TY)), v_) for v_ in vs]
            for p in pts: box(t, u - .11, u + .11, p[1] - .35, p[1] + .84, p[2] - .11, p[2] + .11, C["stone"]); t.cyl((u, p[2]), .12, .05, p[1] + .84, p[1] + 1.0, C["stone"], seg=8)
            for p, q_ in zip(pts, pts[1:]): t.beam(p + V(0, .62, 0), q_ + V(0, .62, 0), .13, .14, C["stone"]); mid = (p + q_) / 2; t.beam(mid + V(0, .05, 0), mid + V(0, .58, 0), .16, .16, C["stone2"])
    put(m, t, F.x, 0, F.z, F.a); zone(name, F.rect(u0 - .3, u1 + .3, v_top, v + .02), lambda x, z: float(np.interp(F.inv(x, z)[1], TU, TY)) - .75, E["soil"], None, 2.0, False)
    return v
CROWD = []
def person(F, u, v, y, look=0.0, **kw): x, z = F(u, v); CROWD.append([round(x, 2), round(z, 2), round(GY(x, z) if y is None else y, 2)]); crowd_person(DT, x, z, F.yaw() + look - math.pi / 2, R, y=GY(x, z) if y is None else y, **kw)
def sign(t, F, u, y, v, w, h, look=0.0, s=None, **kw): x, z = F(u, v); d = {"t": t, "at": sp(x, y, z), "yaw": round(F.yaw() + look, 4), "w": w, "h": h, "bg": "#f1ead6", "fg": "#2a2a2a"}; (d.update(s=s) if s else None); d.update(kw); SIGNS.append(d)
def info_board(F, u, v, t, s, look=0.0, w=1.5, h=.95, y=None):
    """안내판: 두 다리에 나무 테."""
    x, z = F(u, v); g = GY(x, z) if y is None else y; G = Fr(x, z, math.degrees(F.a) - math.degrees(look)); q = Mesh()
    for a in (-w * .38, w * .38): box(q, a - .05, a + .05, -.15, .78, -.06, .02, E["iron"])
    box(q, -w / 2 - .05, w / 2 + .05, .75, .82 + h, -.05, .03, M("#5b4636", "plain")); put(W, q, x, g, z, G.a); sign(t, G, 0, g + .79 + h / 2, .05, w - .04, h - .04, 0.0, s, bg="#f4efe2", fg="#4a3324", edge="#8a6a4a")
def named(t, F, u, y, v, w, h, look=0.0, bg="#1e2226", fg="#f3efe4", edge="#c9a24a"): sign(t[::-1], F, u, y, v, w, h, look, None, bg=bg, fg=fg, edge=edge, brush=1)     # 현판: 오른쪽부터 읽어요
def fence_line(a, b, y0, y1): FENCES.append([round(a[0], 2), round(a[1], 2), round(b[0], 2), round(b[1], 2), round(y0, 2), round(y1, 2)])
def fence_ring(F, u0, u1, v0, v1, y0, y1):
    """걸음을 막는 네모(보이지 않아요)."""
    P = [F(u0, v0), F(u1, v0), F(u1, v1), F(u0, v1)]; [fence_line(a, b, y0, y1) for a, b in zip(P, P[1:] + P[:1])]
def putF(dst, src, F, y): return put(dst, src, F.x, y, F.z, F.a)

# ── 기와를 얹은 담(hanok_kit.tile_wall 을 가볍게: 기왓골은 보이는 세 면만)
def tile_wall(m, P, yf, h=1.7, t=.42, body=None, step=1.6, capw=.36):
    body = body or C["rubble"]
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); n = max(1, int(round(L / step))); d = (b - a) / L; nr = np.array([-d[1], d[0]]); N3, D3 = V(nr[0], 0, nr[1]), V(d[0], 0, d[1]); up = lambda y: V(0, y, 0)
        for k in range(n):
            p, q = a + d * L * k / n, a + d * L * (k + 1) / n; g = [yf(*p), yf(*q)]; y1 = max(g) + h; lo = min(g) - .25; y1 = max(y1, min(max(g) + 5.0, max(N(*(r_ + nr * e_)) for r_ in (p, q) for e_ in (-1.3, 1.3)) + 1.2)) if h >= 1.4 else y1      # 뒷산 쪽 땅이 높으면 담도 높여요(기와만 풀밭에 얹힌 듯 보이던 것)
            w = L / n; A, B_ = V(p[0], y1, p[1]), V(q[0], y1, q[1])
            Q = [A - N3 * t / 2, B_ - N3 * t / 2, B_ + N3 * t / 2, A + N3 * t / 2]; G0 = [V(r[0], lo, r[2]) for r in Q]
            for i in range(4): j = (i + 1) % 4; m.quad(G0[i], Q[i], Q[j], G0[j], body)
            for s in (1, -1):
                e = N3 * s * capw
                m.quad(A + e + up(.02), B_ + e + up(.02), B_ + up(.30), A + up(.30), C["pan"]); m.quad(A + e + up(-.06), B_ + e + up(-.06), B_ + e + up(.03), A + e + up(.03), C["tile"]); m.quad(A + e + up(-.06), B_ + e + up(-.06), B_ + N3 * s * t * .4 + up(-.05), A + N3 * s * t * .4 + up(-.05), C["ridge2"])
                for i in range(max(1, int(round(w / .34)))):
                    c = A + D3 * w * (i + .5) / max(1, int(round(w / .34))); f, r0 = c + N3 * s * (capw + .02), c + N3 * s * .04; col = [C["tile"], C["tile2"]][(i + k) % 2]; W2 = D3 * .06
                    P4 = [f - W2 + up(.01), f - W2 * .5 + up(.09), f + W2 * .5 + up(.09), f + W2 + up(.01)]; R4 = [r0 - W2 + up(.29), r0 - W2 * .5 + up(.37), r0 + W2 * .5 + up(.37), r0 + W2 + up(.29)]
                    for j in range(3): m.quad(P4[j], P4[j + 1], R4[j + 1], R4[j], col)
                    m.quad(*P4, col)
            m.beam(A + up(.34), B_ + up(.34), .20, .13, C["ridge"])

# ════════════ 옛 옷차림의 사람 (관아의 마네킹과 체험 온 사람들 · 특정 인물이 아니에요) ════════════
WHOS = []
def who(m, x, y, z, yaw, robe, hat=None, k=1.0, arms="front", sash=None, vest=None, pants=WHITE_, long_=True, skin=0, badge=None, kneel=False, hold=None, collar=WHITE_, beard=False, hair=INK):
    """옛 옷차림 한 사람. 앞 = yaw 쪽(+x 를 돌린 쪽). long_ = 발목까지 오는 긴 옷, 아니면 저고리·바지 위에 조끼(vest). kneel = 무릎 꿇고 앉음."""
    WHOS.append([round(float(x), 2), round(float(z), 2), round(float(y), 2), kneel]) if m is IN else None; Rr = FG.frame(x, z, yaw); d_ = .60 if kneel else 0.0; y0 = y; y = y - d_ * k
    def P(u, v, h): px, pz = Rr(u * k, v * k); return V(px, y + h * k, pz)
    def L(prof, col, seg=13): FG.lathe(m, x, z, [(r * k, y + h * k) for r, h in prof], col, seg=seg)
    if kneel:
        a, b = Rr(.08 * k, 0); FG.ellip(m, V(a, y0 + .13 * k, b), .40 * k, .16 * k, .34 * k, yaw, robe if long_ else pants, seg=13, rings=6); L([(.30, .66), (.24, .86), (.205, 1.0)], robe if long_ else pants)
    elif long_:
        L([(.315, .07), (.30, .3), (.25, .75), (.208, 1.0)], robe); [FG.ellip(m, P(.09, v, .05), .15 * k, .055 * k, .07 * k, yaw, INK, seg=10, rings=4) for v in (-.1, .1)]
    else:
        for v in (-.1, .1): FG.rod(m, P(0, v, .92), P(0, v * 1.15, .42), .105 * k, .10 * k, pants); FG.rod(m, P(0, v * 1.15, .44), P(0, v * 1.1, .1), .09 * k, .06 * k, pants); FG.ellip(m, P(.05, v * 1.1, .05), .14 * k, .055 * k, .065 * k, yaw, INK, seg=10, rings=4)
        L([(.20, .80), (.205, .95), (.2, 1.02)], pants)
    L([(.206, .98), (.198, 1.10), (.205, 1.26), (.19, 1.38), (.12, 1.455), (.06, 1.48)], robe)
    if vest is not None: L([(.275, .46 if not kneel else .72), (.245, .8), (.222, 1.0), (.216, 1.12), (.222, 1.27), (.205, 1.375), (.13, 1.46)], vest)
    L([(.055, 1.45), (.052, 1.54)], SKIN[skin], 10)
    for s in (-1, 1): m.beam(P(.075, s * .075, 1.475), P(.214, -s * .02, 1.22), .035 * k, .02 * k, collar)
    if sash is not None: L([(.226 if vest is not None else .216, 1.03), (.226 if vest is not None else .216, 1.10)], sash); m.beam(P(.225, .03, 1.06), P(.245, .05, .74), .045 * k, .02 * k, sash)
    if badge is not None: c = P(.212, 0, 1.24); m.box(tuple(c - V(0, .10 * k, 0)), (.02 * k, .20 * k, .20 * k), badge, yaw=yaw)                       # 가슴의 네모 장식(흉배)
    FG.head(m, x, y + 1.65 * k, z, yaw, SKIN[skin], hair, r=.12 * k)
    if beard: FG.ellip(m, P(.20, 0, 1.545), .05 * k, .085 * k, .06 * k, yaw, hair, seg=8, rings=5)
    c = 1.736; hx, hz = Rr(-.01 * k, 0)
    def HL(prof, col, seg=14): FG.lathe(m, hx, hz, [(r * k, y + (c + h) * k) for r, h in prof], col, seg=seg)
    if hat == "gat": HL([(.005, .165), (.47, .165), (.47, .185), (.215, .195), (.19, .45), (.005, .46)], INK, 22); [m.beam(P(.0, s * .235, c + .16), P(.10, s * .10, c - .27), .014, .014, INK) for s in (-1, 1)]
    elif hat == "samo": HL([(.268, .03), (.268, .20), (.21, .30), (.17, .43), (.10, .485), (.005, .49)], INK); [m.beam(P(-.20, s * .10, c + .16), P(-.21, s * .50, c + .19), .02 * k, .12 * k, INK) for s in (-1, 1)]
    elif hat == "jeonrip": HL([(.005, .125), (.40, .13), (.41, .15), (.25, .175), (.245, .24), (.19, .36), (.09, .44), (.005, .455)], INK, 20); HL([(.252, .175), (.250, .225)], SCAR); FG.ellip(m, P(-.05, 0, c + .47), .11 * k, .06 * k, .11 * k, yaw, SCAR, seg=9, rings=5)
    elif hat == "yugeon": HL([(.268, .06), (.270, .20)], INK); T0 = [P(.23, s_ * .17, c + .16) for s_ in (-1, 1)] + [P(-.25, s_ * .17, c + .16) for s_ in (1, -1)]; T1 = [P(.10, -.05, c + .50), P(.10, .05, c + .50), P(-.20, .05, c + .44), P(-.20, -.05, c + .44)]; [m.quad(T0[j_], T1[j_], T1[(j_ + 1) % 4], T0[(j_ + 1) % 4], INK) for j_ in range(4)]; m.quad(*T1, INK); HL([(.262, .16), (.20, .30), (.10, .38), (.005, .40)], INK); m.quad(P(-.262, -.16, c + .24), P(-.262, .16, c + .24), P(-.30, .13, c - .26), P(-.30, -.13, c - .26), INK); m.quad(P(-.258, .16, c + .24), P(-.258, -.16, c + .24), P(-.296, -.13, c - .26), P(-.296, .13, c - .26), INK)
    elif hat == "jokduri": HL([(.10, .25), (.115, .34), (.005, .36)], M("#1f2226", "plain"), 8); FG.ellip(m, P(0, 0, c + .38), .03, .03, .03, yaw, SCAR, seg=6, rings=4); FG.ellip(m, P(-.2, 0, c - .05), .12 * k, .10 * k, .12 * k, yaw, hair, seg=10, rings=5)
    elif hat == "braid": m.beam(P(-.22, 0, c - .1), P(-.27, 0, 1.12), .07 * k, .05 * k, hair); m.beam(P(-.27, 0, 1.14), P(-.27, 0, .95), .10 * k, .02 * k, SCAR)
    def arm(s, el, ha, w=1.0): sh = P(0, s * .19, 1.36); FG.rod(m, sh, P(*el), .066 * k, .075 * k * w, robe); FG.rod(m, P(*el), P(*ha), .078 * k * w, .10 * k * w, robe); FG.sphere(m, *P(ha[0] + .03, ha[1] * .96, ha[2]), .043 * k, SKIN[skin], seg=8, rings=4)
    wd = 1.15 if long_ else .82
    if arms == "front": [arm(s, (.07, s * .28, 1.12), (.26, s * .055, 1.10), wd) for s in (-1, 1)]
    elif arms == "down": [arm(s, (.0, s * .27, 1.12), (.05, s * .28, .90), wd * .9) for s in (-1, 1)]
    elif arms == "lap": [arm(s, (.06, s * .28, 1.08), (.27, s * .13, .86), wd) for s in (-1, 1)]
    elif arms == "staff": arm(-1, (.0, -.27, 1.12), (.04, -.28, .90), wd * .9); arm(1, (.10, .29, 1.14), (.30, .30, 1.20), wd * .9); q = P(.33, .30, 0); m.cyl((q[0], q[2]), .025, .022, y + .02, y + 2.35 * k, C["wood_dk"], seg=7); FG.ellip(m, V(q[0], y + 2.12 * k, q[2]), .07, .10, .07, yaw, SCAR, seg=8, rings=5); m.cyl((q[0], q[2]), .035, .004, y + 2.35 * k, y + 2.62 * k, M("#b9bdc0", "plain"), seg=6)
    elif arms == "book": [arm(s, (.10, s * .27, 1.10), (.30, s * .10, 1.14), wd * .9) for s in (-1, 1)]; [m.quad(P(.30, 0, 1.16), P(.30, s * .17, 1.20), P(.46, s * .17, 1.30), P(.46, 0, 1.26), M("#f3ecd9", "plain")) if s < 0 else m.quad(P(.30, s * .17, 1.20), P(.30, 0, 1.16), P(.46, 0, 1.26), P(.46, s * .17, 1.30), M("#f3ecd9", "plain")) for s in (-1, 1)]
    elif arms == "throw": arm(-1, (.0, -.27, 1.12), (.04, -.28, .90), wd * .9); arm(1, (.16, .26, 1.24), (.36, .20, 1.42), wd * .9); m.beam(P(.20, .20, 1.40), P(.72, .20, 1.52), .018, .018, C["wood"])
    elif arms == "wave": arm(-1, (.0, -.27, 1.12), (.04, -.28, .90), wd * .9); arm(1, (.05, .34, 1.52), (.08, .33, 1.80), wd * .9)
    if hold == "hol": m.beam(P(.33, 0, 1.06), P(.38, 0, 1.40), .06 * k, .015 * k, M("#e9dfc4", "plain"))
def whoF(m, F, u, v, y, look, *a, **kw): x, z = F(u, v); who(m, x, GY(x, z) if y is None else y, z, F.yaw() + look - math.pi / 2, *a, **kw)
BLUE_R, GREEN_R, JADE, RED_R, PINK_R, YEL_R = M("#1f5690", "plain"), M("#3f6b4c", "plain"), M("#a9c0b8", "plain"), M("#a83a36", "plain"), M("#d58a9c", "plain"), M("#dcae4a", "plain")
GOLD_ = M("#c9a24a", "plain")
def soldier(m, F, u, v, y, look, arms="staff", k=1.0): whoF(m, F, u, v, y, look, WHITE_, "jeonrip", k, arms, SCAR, NAVY, long_=False)
def scholar(m, F, u, v, y, look, arms="front", k=1.0, hat="yugeon", col=None, **kw): whoF(m, F, u, v, y, look, col or JADE, hat, k, arms, INK, **kw)

# ════════════ 소품 ════════════
def byeongpung(m, F, u, v, y, n=6, w=.52, h=1.7, zig=.14, cols=("#e9dfc6", "#efe6d0")):
    """병풍: 접은 판에 산과 소나무를 단순하게."""
    q = Mesh()
    for k in range(n):
        a, b = -n * w / 2 + k * w, -n * w / 2 + (k + 1) * w; va, vb = (0, zig) if k % 2 else (zig, 0); P = [V(a, .02, va), V(b, .02, vb), V(b, h, vb), V(a, h, va)]
        q.quad(*P, M(cols[k % 2], "plain")); q.quad(*[p - V(0, 0, .03) for p in P[::-1]], C["hwood_dk"]); f = lambda s, t, o=.012: P[0] + (P[1] - P[0]) * s + V(0, h * t, o)
        for t0, t1 in ((0, .06), (.94, 1.0)): q.quad(f(0, t0), f(1, t0), f(1, t1), f(0, t1), M("#7a2c22", "plain"))
        q.tri(f(.08, .30), f(.92, .30), f(.5, .52 + .06 * (k % 3)), M("#8fa39a", "plain")); q.tri(f(.0, .24, .016), f(.55, .24, .016), f(.25, .40, .016), M("#6d857a", "plain"))
        if k % 2: q.quad(f(.6, .2, .02), f(.66, .2, .02), f(.70, .62, .02), f(.64, .62, .02), M("#6b4a36", "plain")); [q.quad(f(.42, t, .022), f(.94, t, .022), f(.86, t + .055, .022), f(.50, t + .055, .022), M("#4f6f4a", "plain")) for t in (.44, .54, .63)]
        else: q.quad(f(.30, .70), f(.46, .70), f(.46, .78), f(.30, .78), M("#c8563f", "plain"))
    x, z = F(u, v); put(m, q, x, y, z, F.a)
def table(m, F, u, v, y, w, d, h, col=None, top=None, legs=True):
    q = Mesh(); c = col or C["hwood_dk"]; box(q, -w / 2, w / 2, h - .06, h, -d / 2, d / 2, c, top or c)
    for a in (-1, 1):
        for b in (-1, 1): box(q, a * (w / 2 - .06) - .03, a * (w / 2 - .06) + .03, 0, h - .06, b * (d / 2 - .06) - .03, b * (d / 2 - .06) + .03, c)
    box(q, -w / 2 + .06, w / 2 - .06, h - .16, h - .06, d / 2 - .07, d / 2 - .05, c); x, z = F(u, v); put(m, q, x, y, z, F.a)
def onggi(m, x, z, y, r, h, col="#6b4a34"):
    c = M(col, "plain"); FG.lathe(m, x, z, [(r * .60, y), (r * .92, y + h * .35), (r, y + h * .62), (r * .78, y + h * .88), (r * .74, y + h * .92), (r * .86, y + h * .93), (r * .80, y + h * 1.0), (.03, y + h * 1.05)], c, seg=14)
def drum(m, F, u, v, y):
    """큰북과 받침틀(붉은 나무). 북면이 앞을 봐요."""
    q = Mesh(); r = .62; cy = 1.42
    for s in (-1, 1): box(q, s * .86 - .06, s * .86 + .06, 0, 2.35, -.06, .06, SCAR); box(q, s * .86 - .09, s * .86 + .09, 0, .14, -.55, .55, SCAR); q.beam(V(s * .86, .12, .45), V(s * .86, .72, .05), .07, .07, SCAR); q.beam(V(s * .86, .12, -.45), V(s * .86, .72, -.05), .07, .07, SCAR)
    q.beam(V(-1.05, 2.38, 0), V(1.05, 2.38, 0), .14, .12, SCAR); q.beam(V(-.86, .62, 0), V(.86, .62, 0), .08, .09, SCAR); [q.beam(V(s * 1.05, 2.40, 0), V(s * 1.22, 2.56, 0), .12, .10, C["teal"]) for s in (-1, 1)]
    n = 26; an = [2 * math.pi * k / n for k in range(n + 1)]; pr = [(-.42, .88), (-.30, .98), (0, 1.04), (.30, .98), (.42, .88)]
    for (z0, k0), (z1, k1) in zip(pr, pr[1:]):
        for a, b in zip(an, an[1:]): q.quad(V(r * k0 * math.cos(a), cy + r * k0 * math.sin(a), z0), V(r * k0 * math.cos(b), cy + r * k0 * math.sin(b), z0), V(r * k1 * math.cos(b), cy + r * k1 * math.sin(b), z1), V(r * k1 * math.cos(a), cy + r * k1 * math.sin(a), z1), M("#a8412f", "plain"))
    for s in (-1, 1):
        for a, b in zip(an, an[1:]):
            T = [V(0, cy, s * .422), V(r * .88 * math.cos(a), cy + r * .88 * math.sin(a), s * .422), V(r * .88 * math.cos(b), cy + r * .88 * math.sin(b), s * .422)]; q.tri(*(T if s > 0 else T[::-1]), M("#e8dcc0", "plain"))
        taegeuk(q, 0, cy, s * .428, .24, s)
    [q.beam(V(-.86, cy + .1, 0), V(-.62, cy + .1, 0), .03, .03, C["iron"]), q.beam(V(.62, cy + .1, 0), V(.86, cy + .1, 0), .03, .03, C["iron"])]; x, z = F(u, v); put(m, q, x, y, z, F.a)
def taegeuk(q, cx, cy, z, r, s=1, three=False):
    """세운 태극(앞 = +z 이면 s = 1): 위 붉은색, 아래 파란색."""
    RD, BL = M("#c23a30", "plain"), M("#2a4f9a", "plain")
    def fan(x0, y0, rr, a0, a1, c, o, n=14):
        A = np.linspace(a0, a1, n + 1)
        for a, b in zip(A, A[1:]): T = [V(x0, y0, z + s * o), V(x0 + rr * math.cos(a), y0 + rr * math.sin(a), z + s * o), V(x0 + rr * math.cos(b), y0 + rr * math.sin(b), z + s * o)]; q.tri(*(T if s > 0 else T[::-1]), c)
    fan(cx, cy, r, 0, math.pi, RD, .0); fan(cx, cy, r, math.pi, 2 * math.pi, BL, .0); fan(cx - s * r / 2, cy, r / 2, math.pi, 2 * math.pi, RD, .004); fan(cx + s * r / 2, cy, r / 2, 0, math.pi, BL, .004)
def tuho(m, F, u, v, y):
    """투호: 귀가 둘 달린 항아리와 화살."""
    x, z = F(u, v); c = M("#4a3a30", "plain"); FG.lathe(m, x, z, [(.13, y), (.19, y + .10), (.20, y + .22), (.12, y + .34), (.085, y + .46), (.11, y + .58), (.075, y + .56)], c, seg=14); [m.cyl((x + s * .16, z), .055, .055, y + .40, y + .56, c, seg=10) for s in (-1, 1)]
    for k in range(4): a = k * 1.7; m.beam(V(x + .03 * math.cos(a), y + .3, z + .03 * math.sin(a)), V(x + .16 * math.cos(a), y + 1.02, z + .16 * math.sin(a)), .018, .018, [SCAR, NAVY, C["wood"], C["teal"]][k])
    FG.lathe(m, x, z, [(.62, y + .012), (.60, y + .02), (.005, y + .02)], E["straw"], seg=20)
def banner(k, F, u, v, h=4.6, col=("#2c63b0", "#f0e6c8"), y=None):
    """장대 깃발: 바람에 나부껴요."""
    x, z = F(u, v); y = GY(x, z) if y is None else y; W.cyl((x, z), .055, .04, y - .2, y + h, C["wood"], seg=7); W.box((x, y - .05, z), (.42, .30, .42), C["stone2"]); W.cyl((x, z), .05, .005, y + h, y + h + .22, GOLD_, seg=7); key = "".join(col)
    if key not in BAN: t = Mesh(); cloth_flag(t, 1.5, 1.05, [H_(col[0]), H_(col[1]), H_(col[0])]); BAN[key] = t
    PARTS.append((f"flag{len(PARTS)}", "flag" + key, BAN[key], (x + .05, y + h - 1.2, z), 0.0, {"kind": "flag", "phase": k * .9}))
BAN = {}; FLC = [("#2c63b0", "#f0e6c8"), ("#b8433a", "#f0e6c8"), ("#e0b23a", "#7a2c22"), ("#3f8f6a", "#f0e6c8")]
def stele(F, u, v, y, h=1.5, w=.56, d=.24, cap=True, col=None, base=True):
    q = Mesh()
    if base: box(q, -w * .85, w * .85, -.3, .28, -.40, .40, C["stone2"])
    box(q, -w / 2, w / 2, .0, .28 + h, -d / 2, d / 2, col or C["stone"])
    if cap: box(q, -w * .70, w * .70, .28 + h, .44 + h, -d * 1.1, d * 1.1, C["stone2"]); [q.quad(*[V(a, b, c) for a, b, c in ((-w * .74 * s, .44 + h, s * d * 1.15), (w * .74 * s, .44 + h, s * d * 1.15), (w * .34 * s, .70 + h, 0), (-w * .34 * s, .70 + h, 0))], C["stone2"]) for s in (-1, 1)]; [q.tri(*[V(s * a, b, c) for a, b, c in ((w * .74, .44 + h, d * 1.15), (w * .74, .44 + h, -d * 1.15), (w * .34, .70 + h, 0))][::s], C["stone2"]) for s in (-1, 1)]
    x, z = F(u, v); put(W, q, x, y, z, F.a)
def dado(g, F, h, y0, r=.2):
    """창 아래 화방벽: 회색 사괴석과 붉은 벽돌 줄."""
    F.bar(g, r, F.w - r, y0 - .02, y0 + h, .05, .17, E["sago"], True); [F.bar(g, r, F.w - r, y0 + t, y0 + t + .07, .165, .178, C["brick"]) for t in (h * .30, h * .62)]; F.bar(g, r - .02, F.w - r + .02, y0 + h, y0 + h + .05, .03, .19, C["stone"])
def hongsal(m, F, y, w=4.4, h=6.6):
    """홍살문: 둥근 기둥 둘, 가로대 둘, 화살 모양의 살, 가운데 태극과 세 갈래 창."""
    q = Mesh(); red = M("#b23a2c", "plain")
    for s in (-1, 1): box(q, s * w / 2 - .42, s * w / 2 + .42, -.4, .34, -.42, .42, C["stone"]); q.cyl((s * w / 2, 0), .20, .165, .30, h, red, seg=14); q.cyl((s * w / 2, 0), .20, .0, h, h + .26, red, seg=14)
    for y_ in (h - 1.55, h - .45): q.beam(V(-w / 2 - .5, y_, 0), V(w / 2 + .5, y_, 0), .17, .20, red)
    n = 13
    for k in range(n):
        x = -w / 2 + .38 + k * (w - .76) / (n - 1); top = h + .42 + .34 * (1 - abs(k - (n - 1) / 2) / ((n - 1) / 2)); q.beam(V(x, h - 1.85, .0), V(x, top, .0), .07, .07, red); q.cyl((x, 0), .075, .0, top, top + .24, red, seg=6)
    for s in (-1, 1): taegeuk(q, 0, h + .10, s * .13, .42, s)
    n_ = 22; [q.quad(*[V(.43 * math.cos(a), h + .10 + .43 * math.sin(a), z_) for a, z_ in ((2 * math.pi * k / n_, -.13), (2 * math.pi * (k + 1) / n_, -.13), (2 * math.pi * (k + 1) / n_, .13), (2 * math.pi * k / n_, .13))], red) for k in range(n_)]
    q.beam(V(0, h + .5, 0), V(0, h + 1.35, 0), .07, .07, red); [q.beam(V(0, h + .85, 0), V(s * .22, h + .98, 0), .05, .05, red) or q.beam(V(s * .22, h + .96, 0), V(s * .22, h + 1.22, 0), .05, .05, red) for s in (-1, 1)]
    putF(m, q, F, y)

# ── 문: 가운데가 솟은 세 칸 (관아의 삼문·중문)
def door_leaf(w, y0, y1, ang, side, col, col2, paper=False, tg=False):
    """널문 한 짝. side = -1 왼쪽 기둥에, 1 오른쪽 기둥에 달림. ang = 안쪽(-v)으로 연 각도(도)."""
    q = Mesh(); s = side; box(q, *sorted((0, -s * w)), y0, y1, -.04, .04, col); F0 = sorted((-s * .04, -s * (w - .04)))
    for y in (y0 + .22, (y0 + y1) / 2, y1 - .34): box(q, F0[0], F0[1], y, y + .11, -.075, -.04, col2); box(q, F0[0], F0[1], y, y + .11, .04, .055, col2)
    [box(q, -s * w * t - .012, -s * w * t + .012, y0 + .02, y1 - .02, -.045, .045, col2) for t in (.25, .5, .75)]; q.cyl((-s * (w - .14), .06), .05, .05, (y0 + y1) / 2 - .16, (y0 + y1) / 2 - .10, GOLD_, seg=8)
    if paper:                                                                    # 봄맞이 글씨 종이: 두 짝에 하나씩, 위가 모이게 기울여요
        cx, cy = -s * w * .5, y0 + (y1 - y0) * .62; a = -s * math.radians(20); ca, sa = math.cos(a), math.sin(a); r2 = lambda u, v, o: V(cx + u * ca - v * sa, cy + u * sa + v * ca, o)
        q.quad(r2(-.13, -.50, .062), r2(.13, -.50, .062), r2(.13, .50, .062), r2(-.13, .50, .062), M("#f4efe0", "plain"))
        for v_ in (-.36, -.12, .12, .36): q.quad(r2(-.07, v_ - .015, .066), r2(.07, v_ - .015, .066), r2(.07, v_ + .02, .066), r2(-.07, v_ + .02, .066), INK); q.quad(r2(-.018, v_ - .085, .066), r2(.018, v_ - .085, .066), r2(.018, v_ + .085, .066), r2(-.018, v_ + .085, .066), INK)
    if tg: taegeuk(q, -s * w * .5, y0 + (y1 - y0) * .60, .058, min(.40, w * .36), 1)
    a = math.radians(ang) * s; ca, sa = math.cos(a), math.sin(a); q.p = [V(p[0] * ca - p[2] * sa, p[1], p[0] * sa + p[2] * ca) for p in q.p]; return q
def gate3(g, wc, ws, D, Hc, Hs, doors=((None, 0), ("paper", 74), (None, 0)), base=.16, raised=True, wall="hwa", open_side=True, dcol=None, sole=.5):
    """세 칸 문. doors = 왼·가운데·오른 칸의 (무늬, 여는 각도) — None 이면 트인 칸. 가운데 지붕이 높아요(raised)."""
    dc, d2 = dcol or C["red2"], C["red"]; mid = 0.0
    for s in (-1, 1): t = Mesh(); hall(t, (-ws / 2, ws / 2), (-D / 2, D / 2), base + .01, Hs, ("open",), ("open",), (wall if s < 0 else "open",), (wall if s > 0 else "open",), "palace", roof="matbae", rh=D * .36 + .45, E=1.05, S=.55 if raised else .5, base=base, pr=.15, baseout=sole, steps=(), lift=.22, ends=True, step=.34); put(g, t, s * (wc / 2 + ws / 2 + .02), 0, 0, 0)
    t = Mesh(); hall(t, (-wc / 2, wc / 2), (-D / 2, D / 2), base + .012, Hc, ("open",), ("open",), ("open",), ("open",), "palace", roof="matbae", rh=D * .40 + .55, E=1.2, S=.75, base=base + .002, pr=.18, baseout=sole + .02, steps=(), lift=.26, ends=True, step=.34); put(g, t, 0, 0, 0, 0)
    for i, (x0, w, H) in enumerate(((-(wc / 2 + ws / 2), ws, Hs), (0, wc, Hc), (wc / 2 + ws / 2, ws, Hs))):
        kd, ang = doors[i]; yt = base + min(H - .75, 2.75 if i != 1 else 3.1)
        for s in (-1, 1): box(g, x0 + s * (w / 2 - .06) - .08, x0 + s * (w / 2 - .06) + .08, base, base + H - .3, mid - .09, mid + .09, d2)
        box(g, x0 - w / 2, x0 + w / 2, yt, yt + .20, mid - .09, mid + .09, d2)
        n = int(w / .16); [box(g, x0 - w / 2 + w * k / n - .02, x0 - w / 2 + w * k / n + .02, yt + .2, base + H - .34, mid - .02, mid + .02, C["green"]) for k in range(1, n)]
        if kd is None: continue
        lw = (w - .30) / 2
        for s in (-1, 1): put(g, door_leaf(lw, base + .06, yt, ang, s, dc, d2, kd == "paper", kd == "tg"), x0 + s * (w / 2 - .15), 0, mid, 0)

# ════════════ 1. 관아 ════════════
def halfwall(P, y, h=1.75, **kw): tile_wall(W, P, (lambda x, z: y) if not callable(y) else y, h, body=E["sago"], step=2.0, **kw)
PALH = dict(PAL["palace"])                                                       # 관아 살림채: 흰 벽, 초록 띠살 창
# ── 객사: 가운데 정청(3칸, 지붕이 한 단 높아요)과 양쪽 익헌
vGK = stairs(W, Fr(8.8, 0), -2.4, 2.4, 3.6, YW, Y1, .36, rail=(-2.57, 2.57), name="gkstair")
g = Mesh(); xs, zs = (-4.95, -1.65, 1.65, 4.95), (-3.2, 0, 3.2)
hall(g, xs, zs, .91, 4.0, ("door4o", "open", "door4o"), ("wall",) * 3, ("wall", "wall"), ("wall", "wall"), "palace", roof="matbae", rh=3.5, E=1.45, S=1.0, base=.9, pr=.21, steps=((0, 4.6),), lift=.42, ends="palace", step=.34)
box(g, -1.5, 1.5, .90, 1.16, -2.75, -1.0, C["stone"], C["slab"]); box(g, -.62, .62, 1.16, 2.02, -2.45, -1.75, SCAR, M("#7a2c22", "plain")); box(g, -.42, .42, 2.02, 2.12, -2.35, -1.85, GOLD_)       # 전패를 모신 붉은 탁자
box(g, -.17, .17, 2.12, 2.82, -2.14, -2.06, SCAR); box(g, -.12, .12, 2.18, 2.74, -2.06, -2.045, GOLD_); box(g, -.24, .24, 2.80, 2.90, -2.18, -2.02, GOLD_)
for s in (-1, 1): g.cyl((s * 1.05, -1.6), .10, .07, 1.16, 1.9, C["hwood_dk"], seg=10); g.cyl((s * 1.05, -1.6), .045, .045, 1.9, 2.25, WHITE_, seg=8)
box(g, -.34, .34, 1.16, 1.72, -1.42, -1.1, C["hwood_dk"]); g.cyl((0, -1.26), .10, .12, 1.72, 1.90, M("#8a6f3a", "plain"), seg=12)
putF(B, g, GKC, YW); byeongpung(B, GKC, 0, -2.98, YW + 1.16, 6, .50, 2.0)
whoF(IN, GKC, 0, .55, YW + .92, math.pi, BLUE_R, "samo", 1.0, "front", M("#3a3d40", "plain"), badge=GOLD_, hold="hol", kneel=True, beard=True); scholar(IN, GKC, -1.05, 1.5, YW + .92, math.pi, "front", hat="samo", col=GREEN_R); scholar(IN, GKC, 1.05, 1.5, YW + .92, math.pi, "front", hat="samo", col=GREEN_R)
sign("인천관", GKC, 0, YW + .91 + 3.72, 3.45, 1.9, .66, bg="#1c1f22", fg="#f3efe4", edge="#3f9b8d", brush=1)                                          # 실제 현판도 인천관(글자는 한글로 적었어요)
fence_ring(GKC, -1.7, 1.7, -3.0, 1.9, YW + .5, YW + 2.4)
for F, sd in ((Fr(-.95, -7.9), -1), (Fr(18.55, -7.9), 1)):                        # 익헌: 앞에 툇마루, 안쪽 한 칸은 트인 마루(옛 농사 연장 전시)
    g = Mesh(); x4 = (-4.62, -1.54, 1.54, 4.62); fr = ("door4", "door4", "open") if sd < 0 else ("open", "door4", "door4")
    hall(g, x4, (-2.55, -.6, 2.55), .84, 3.05, fr, ("win4", "wall", "win4"), ("wall", "wall"), ("wall", "wall"), "palace", roof="matbae", rh=2.65, E=1.3, S=.85, base=.6, toe=1.5, pr=.16, steps=((1.5 * sd, 1.8), ), lift=.34, ends=True, step=.34)
    ux = 3.08 * -sd                                                               # 트인 칸(정청 쪽)
    F_ = Face((ux - 1.4, -2.44), (ux + 1.4, -2.44), (0, 1))
    for t_, kd in ((.55, "ki"), (1.35, "straw"), (2.2, "ki")):                      # 벽에 건 키·짚신·바구니
        if kd == "ki": g.quad(F_.p(t_ - .24, 1.9, .06), F_.p(t_ + .24, 1.9, .06), F_.p(t_ + .33, 2.55, .12), F_.p(t_ - .33, 2.55, .12), E["straw"]); F_.bar(g, t_ - .35, t_ + .35, 2.53, 2.60, .08, .17, E["straw2"])
        else:
            for k in range(3): ellipsoid(g, tuple(F_.p(t_ - .16 + k * .17, 2.0 + .2 * (k % 2), .06)), (.055, .14, .04), 0, E["straw2"], n=8, k=5)
    for k in range(3): g.cyl((ux - .9 + k * .28, -1.95), .14, .14, .86, 2.0 + .15 * (k % 2), E["straw"], seg=10)                                        # 둘둘 만 멍석
    g.beam(V(ux + .35, .86, -1.7), V(ux + .28, 2.35, -2.2), .07, .07, C["wood"]); g.beam(V(ux + .95, .86, -1.7), V(ux + .82, 2.35, -2.2), .07, .07, C["wood"]); [g.beam(V(ux + .34, .86 + t, -1.7 - t * .33), V(ux + .93, .86 + t, -1.7 - t * .33), .05, .05, C["wood_dk"]) for t in (.45, .85, 1.2)]; g.beam(V(ux + .33, 1.3, -1.82), V(ux + .30, 1.36, -1.25), .05, .05, C["wood"]); g.beam(V(ux + .93, 1.3, -1.82), V(ux + .92, 1.36, -1.25), .05, .05, C["wood"])      # 지게
    putF(B, g, F, YW)
info_board(Fr(8.8, 0), -3.6, 1.2, "객사", "임금을 상징하는 전패를 모시고 손님이 묵던 집", 0.0, 1.5, .95, y=YW)
# ── 공수: ㄱ자 살림채(부엌·창고·온돌방), 장독대와 절구·맷돌
g = Mesh(); x5 = (-5.0, -2.5, 0, 2.5, 5.0); hall(g, x5, (-1.7, 1.7), .62, 2.6, ("win4", "door4", "win4", "open"), ("wall",) * 4, ("wall",), ("wall",), "palace", roof="matbae", rh=2.0, E=1.05, S=.7, base=.45, pr=.14, round_=False, baseout=.7, steps=((-1.25, 1.6), (3.75, 1.6)), lift=.28, ends=True, brackets=False, dan=False, step=.42, floor=False)
[dado(g, Face((x5[i], 1.7), (x5[i + 1], 1.7), (0, 1)), .68, .62) for i in (0, 2)]; [dado(g, Face((x5[i + 1], -1.7), (x5[i], -1.7), (0, -1)), .9, .5) for i in range(4)]
box(g, 2.75, 4.85, .44, 1.10, -1.5, -.55, M("#b9a383", "stucco"), M("#a89171", "stucco")); [g.cyl((u, -1.02), .36, .40, 1.08, 1.20, M("#2b2d2f", "plain"), seg=16) or g.cyl((u, -1.02), .34, .05, 1.20, 1.32, M("#3a3d40", "plain"), seg=16) for u in (3.3, 4.3)]; [box(g, u - .2, u + .2, .46, .80, -.56, -.54, M("#2b2320", "plain")) for u in (3.3, 4.3)]        # 부뚜막과 가마솥
putF(B, g, GSW, Y1)
g = Mesh(); hall(g, (-3.0, -.2, 2.6), (-1.7, 1.7), .62, 2.6, ("door4", "win4"), ("win2", "wall"), ("wall",), ("wall",), "palace", roof="matbae", rh=2.0, E=1.05, S=.7, base=.45, pr=.14, round_=False, baseout=.7, steps=((-1.6, 1.6),), lift=.28, ends=True, brackets=False, dan=False, step=.42); dado(g, Face((-.2, 1.7), (2.6, 1.7), (0, 1)), .68, .62); putF(B, g, GSN, Y1)
JX, JZ = 1.4, 13.2                                                              # 장독대
box(W, JX - 2.0, JX + 2.0, Y1 - .3, Y1 + .22, JZ - 1.1, JZ + 1.1, C["rubble"], C["slab"])
for u, v, r_, h_ in ((-1.4, -.5, .36, .95), (-.6, -.55, .40, 1.05), (.25, -.5, .36, .95), (1.1, -.5, .32, .85), (-1.2, .35, .27, .62), (-.5, .4, .30, .55), (.2, .4, .25, .50), (.85, .4, .28, .60), (1.45, .35, .22, .42)): onggi(W, JX + u, JZ + v, Y1 + .22, r_, h_, R.pick(["#6b4a34", "#5b3f2e", "#7a553b"]))
MX, MZ = -4.6, 21.0; W.cyl((MX, MZ), .46, .50, Y1 - .1, Y1 + .42, C["stone2"], seg=16); W.cyl((MX, MZ), .34, .34, Y1 + .42, Y1 + .56, C["stone"], seg=16); W.cyl((MX, MZ), .33, .33, Y1 + .58, Y1 + .72, C["stone2"], seg=16); W.beam(V(MX + .28, Y1 + .66, MZ), V(MX + .28, Y1 + .92, MZ), .04, .04, C["wood"])                    # 맷돌
W.cyl((-4.8, 24.2), .34, .22, Y1 - .1, Y1 + .35, C["wood_dk"], seg=12); W.cyl((-4.8, 24.2), .22, .38, Y1 + .35, Y1 + .78, C["wood"], seg=12, top=M("#d8c39a", "plain")); W.beam(V(-4.72, Y1 + .55, 24.2), V(-4.45, Y1 + 1.75, 24.1), .10, .10, C["wood"])           # 절구
info_board(Fr(-6.6, 25.6, EAST), 0, 0, "공수", "음식을 만들고 물건을 간수하던 집", 0.0, 1.3, .85, y=Y1)
# ── 삼문(객사 앞): 솟을 세 칸
stairs(W, SAM, -4.0, 4.0, 2.9, Y1, yf(8.8, 36), .34, name="samst", cheeks=True)
zone("samT", SAM.rect(-5.6, 5.6, -2.9, 2.9), Y1, E["slab"], C["ashlar"], 2.0)
g = Mesh(); gate3(g, 3.2, 2.7, 3.4, 3.9, 3.0, doors=((None, 0), ("paper", 76), (None, 0))); putF(B, g, SAM, Y1)
halfwall([(-14.3, 32.2), SAM(-4.45, 0)], Y1); halfwall([SAM(4.45, 0), (25.9, 32.2)], Y1)
# ── 동헌: 팔작지붕, 가운데 두 칸이 트인 대청
vDH = stairs(W, Fr(43.8, 0), -2.0, 2.0, 11.4, YE, Y1, .38, rail=(-2.17, 2.17), name="dhstair")
g = Mesh(); xs = (-8.3, -6.0, -3.7, -1.3, 1.3, 3.7, 6.0, 8.3); zs = (-3.15, -.9, 3.15)
hall(g, xs, zs, .86, 3.2, ("door4", "win4", "open", "open", "open", "win4", "door4"), ("wall", "win4", "win4", "win4", "win4", "win4", "wall"), ("wall", "wall"), ("wall", "wall"), "palace", rh=3.55, E=1.45, base=.6, toe=1.55, pr=.18, steps=((0, 3.0),), lift=.6, step=.34)
for i in (1, 5): dado(g, Face((xs[i], 1.6), (xs[i + 1], 1.6), (0, 1)), .80, .86)
for i in range(7): dado(g, Face((xs[i + 1], -3.15), (xs[i], -3.15), (0, -1)), .90, .86)
for s in (-1, 1): dado(g, Face((s * 8.3, -3.15), (s * 8.3, 1.6), (s, 0)), .90, .86)
for s in (-1, 1): F = Face((s * 3.7, -3.1), (s * 3.7, 1.55), (-s, 0)); F.bar(g, 0, F.w, .86, 3.6, -.04, .04, C["white"], True); leaf(g, F, .5, 1.3, .90, 2.9, .06, C["teal"], C["paper"], C["green"], "tti", C["teal2"]); leaf(g, F, 1.34, 2.14, .90, 2.9, .06, C["teal"], C["paper"], C["green"], "tti", C["teal2"])
box(g, -1.7, 1.7, .86, 1.12, -2.6, -.75, C["hwood_dk"], C["floor"]); box(g, -.8, .8, 1.12, 1.20, -2.1, -1.0, M("#8a3a34", "stucco"), M("#a8453c", "stucco"))                     # 사또가 앉는 자리
putF(B, g, DHN, YE); byeongpung(B, DHN, 0, -2.5, YE + 1.12, 6, .52, 1.7); table(B, DHN, 0, -.80, YE + 1.12, 1.2, .42, .40, C["hwood_dk"], C["hold"]); box(IN, DHN.x - .32, DHN.x + .1, YE + 1.52, YE + 1.56, DHN.z - .9, DHN.z - .66, WHITE_); IN.cyl((DHN.x + .36, DHN.z - .8), .05, .06, YE + 1.52, YE + 1.68, M("#6b4a34", "plain"), seg=10); IN.beam(V(DHN.x + .36, YE + 1.6, DHN.z - .8), V(DHN.x + .42, YE + 1.9, DHN.z - .82), .015, .015, C["wood"])
whoF(IN, DHN, 0, -1.5, YE + 1.20, 0, BLUE_R, "samo", 1.04, "lap", M("#3a3d40", "plain"), badge=GOLD_, kneel=True, beard=True)                                                  # 사또(도호부사)
scholar(IN, DHN, 2.9, .3, YE + .87, -math.pi * .5, "lap", hat="gat", col=JADE, kneel=True)
scholar(IN, DHN, -2.9, .3, YE + .87, math.pi * .5, "book", hat="gat", col=WHITE_, kneel=True); table(IN, DHN, -2.15, .3, YE + .87, .42, .9, .30)                             # 글을 적는 아전
fence_ring(DHN, -3.5, 3.5, -3.0, .95, YE + 1.2, YE + 3.0)
info_board(Fr(43.8, 0), -3.4, 9.6, "동헌", "도호부사가 고을 일을 보고 재판을 하던 집", 0.0, 1.5, .95, y=YE)
# ── 중문(동헌 앞)과 양옆 곁채
zone("jmT", JM.rect(-14.0, 14.0, -2.9, 2.9), Y1 + .02, E["slab"], C["ashlar"], 2.0)
g = Mesh(); gate3(g, 3.4, 2.8, 3.6, 4.2, 3.1, doors=((None, 0), ("paper", 76), (None, 0)))
for s in (-1, 1):
    t = Mesh(); x4 = (-4.35, -1.45, 1.45, 4.35); hall(t, x4, (-1.7, 1.7), .62, 2.55, ("win4", "door2", "win4"), ("win4", "door4", "win4"), ("wall",), ("wall",), "palace", roof="matbae", rh=1.9, E=1.0, S=.55, base=.45, pr=.14, baseout=.55, steps=((0, 1.4),), steps_back=((0, 1.4),), lift=.24, ends=True, brackets=False, step=.42)
    [dado(t, Face((x4[i], 1.7), (x4[i + 1], 1.7), (0, 1)), .68, .62) for i in (0, 2)]; [dado(t, Face((x4[i + 1], -1.7), (x4[i], -1.7), (0, -1)), .68, .62) for i in (0, 2)]; put(g, t, s * 8.95, 0, 0, 0)
putF(B, g, JM, Y1 + .02)
halfwall([(25.9, 32.9), JM(-13.4, 0)], Y1); halfwall([JM(13.4, 0), (64.2, 32.9)], Y1)
# ── 아문: 아래는 높은 돌기둥(장주초)과 붉은 기둥, 위는 난간을 두른 트인 누각. 양옆 행랑
vAM = stairs(W, Fr(42.9, 0), -4.4, 4.4, 52.4, YA, yf(42.9, 54.6), .36, rail=(-4.57, 4.57), name="amstair")
g = Mesh(); xs, zs = (-4.4, -1.55, 1.55, 4.4), (-2.6, 0, 2.6); HL_ = 3.45
for x in xs:
    for z in zs: g.cyl((x, z), .36, .27, -.02, 1.25, M("#dcd6c8", "stone"), seg=8); g.cyl((x, z), .215, .205, 1.25, HL_, C["red"], seg=12, cap=False)
for z in zs: g.beam(V(-4.8, HL_ + .02, z), V(4.8, HL_ + .02, z), .26, .34, C["green"]); g.beam(V(-4.5, HL_ - .34, z), V(4.5, HL_ - .34, z), .14, .22, C["red"])
for x in xs: g.beam(V(x, HL_ + .02, -3.0), V(x, HL_ + .02, 3.0), .24, .32, C["green"])
for i in range(3): [g.beam(V(xs[i] + .5 * k, HL_ + .10, -2.9), V(xs[i] + .5 * k, HL_ + .10, 2.9), .08, .12, C["teal"]) for k in range(1, 6)]
box(g, -5.25, 5.25, HL_ + .16, HL_ + .32, -3.45, 3.45, C["red2"], C["floor"]); [g.quad(V(a, HL_ + .15, -3.45), V(b, HL_ + .15, -3.45), V(b, HL_ + .15, 3.45), V(a, HL_ + .15, 3.45), C["hold"]) for a, b in ((-5.25, 0), (0, 5.25))]
for i in range(3):                                                             # 가운데 줄 널문(가운데 칸은 활짝)
    F = Face((xs[i], 0), (xs[i + 1], 0), (0, 1)); F.bar(g, .2, F.w - .2, 2.75, 2.95, -.08, .08, C["red"], True); n_ = 12; [F.bar(g, .2 + (F.w - .4) * k / n_ - .025, .2 + (F.w - .4) * k / n_ + .025, 2.95, HL_ - .36, -.03, .03, C["green"], True) for k in range(1, n_)]
    lw = (F.w - .5) / 2; [put(g, door_leaf(lw, .06, 2.75, 80 if i == 1 else 0, s, C["red2"], C["red"]), (xs[i] + xs[i + 1]) / 2 + s * (F.w / 2 - .25), 0, 0, 0) for s in (-1, 1)]
    if i != 1: F.bar(g, .2, F.w - .2, .0, .10, -.07, .07, C["red"], True)
def gyeja(g, u0, u1, v0, v1, y, col=C["red"]):
    """붉은 계자난간: 밖으로 휜 난간 다리와 둥근 돌림대."""
    for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(2, int(L / .62)); d = (b - a) / L; o = np.array([d[1], -d[0]]); c = np.array([(u0 + u1) / 2, (v0 + v1) / 2])
        if np.dot((a + b) / 2 - c, o) < 0: o = -o
        at_ = lambda t, h, k: V((a + d * t + o * k)[0], y + h, (a + d * t + o * k)[1])
        for h, w_ in ((.05, .09), (.42, .06)): g.beam(at_(0, h, 0), at_(L, h, 0), .07, w_, col)
        g.beam(at_(-.12, .86, .14), at_(L + .12, .86, .14), .085, .085, col); g.beam(at_(0, .10, -.0), at_(L, .10, -.0), .03, .30, C["green"])
        for k in range(n + 1): t = L * k / n; g.beam(at_(t, .0, .0), at_(t, .50, .05), .055, .09, col); g.beam(at_(t, .48, .05), at_(t, .86, .14), .05, .07, col)
gyeja(g, -5.1, 5.1, -3.3, 3.3, HL_ + .32)
t = Mesh(); hall(t, xs, zs, .02, 2.75, ("open",) * 3, ("open",) * 3, ("open",) * 2, ("open",) * 2, "palace", rh=3.1, E=1.75, base=.0, pr=.18, steps=(), lift=.72, ends="palace", step=.34, floor=False); put(g, t, 0, HL_ + .32, 0, 0)
putF(B, g, AM, YA); TWODECK.append([AM.x, AM.z, 6.4])
for s in (-1, 1):                                                               # 행랑: 문에 붙은 가로채와 끝의 세로채
    g = Mesh(); hall(g, (-2.9, 0, 2.9), (-1.7, 1.7), .55, 2.5, ("wall", "win4"), ("win4", "wall"), ("wall",), ("wall",), "palace", roof="matbae", rh=1.9, E=1.0, S=.4, base=.4, pr=.14, baseout=.45, steps=(), lift=.22, ends=True, brackets=False, step=.42); [dado(g, Face((a, 1.7), (a + 2.9, 1.7), (0, 1)), .70, .55) for a in (-2.9, 0)]; put(B, g, AM.x + s * 8.7, YA, AM.z, 0); box(B, *sorted((AM.x + s * 4.55, AM.x + s * 5.9)), YA + .3, YA + 2.75, AM.z - .12, AM.z + .12, C["wall"] if "wall" in C else M("#efe8d8", "plain"))
    g = Mesh(); F = Fr(AM.x + s * 13.7, AM.z - .4, WEST if s > 0 else EAST); hall(g, (-4.2, -1.4, 1.4, 4.2), (-1.7, 1.7), .55, 2.5, ("win4", "door4", "win4"), ("wall",) * 3, ("win2",), ("win2",), "palace", roof="matbae", rh=1.95, E=1.05, S=.65, base=.4, pr=.14, baseout=.5, steps=((0, 1.5),), lift=.26, ends=True, brackets=False, step=.42)
    [dado(g, Face((a, 1.7), (a + 2.8, 1.7), (0, 1)), .70, .55) for a in (-4.2, 1.4)]; [dado(g, Face((a + 2.8, -1.7), (a, -1.7), (0, -1)), .95, .5) for a in (-4.2, -1.4, 1.4)]; putF(B, g, F, YA)
halfwall([(27.7, 41.0), (25.9, 41.0), (25.9, 32.9)], Y1); halfwall([(58.1, 41.0), (64.2, 41.0), (64.2, 32.9)], Y1)
info_board(Fr(42.9, 0), -6.4, 55.6, "아문", "관아의 정문 · 이층 누각", 0.0, 1.4, .9)
def cheongsa(F, u, v, y):
    """청사초롱: 붉은 천과 푸른 천을 이어 만든 등(문 처마에 매달아요)."""
    x, z = F(u, v); B.beam(V(x, y + .30, z), V(x, y + .62, z), .015, .015, INK); B.cyl((x, z), .15, .15, y - .02, y + .30, M("#c23a30", "plain"), seg=10); B.cyl((x, z), .152, .152, y - .30, y - .02, M("#1f4f9a", "plain"), seg=10); B.cyl((x, z), .156, .156, y - .06, y + .03, H_("#fdf0c8"), seg=10); [B.cyl((x, z), .17, .17, y + a, y + a + .03, C["hwood_dk"], seg=10) for a in (-.32, .29)]; B.beam(V(x, y - .32, z), V(x, y - .52, z), .04, .04, SCAR); GLOW["ball"].append(sp(x, y, z))
for F, us, v, y in ((AM, (-2.98, 2.98), 2.95, YA + 2.62), (SAM, (-1.95, 1.95), 2.35, Y1 + 2.45), (JM, (-2.05, 2.05), 2.45, Y1 + 2.50), (GKC, (-3.3, 3.3), 3.75, YW + 3.75), (DHN, (-2.5, 2.5), 3.65, YE + 2.95)): [cheongsa(F, u, v, y) for u in us]
# ── 사주문(동쪽 옆문)과 담
g = Mesh(); hall(g, (-1.35, 1.35), (-1.1, 1.1), .14, 2.6, ("open",), ("open",), ("open",), ("open",), "palace", roof="matbae", rh=1.35, E=.95, S=.6, base=.12, pr=.14, baseout=.35, steps=(), lift=.22, ends=True, step=.33, floor=False); [put(g, door_leaf(1.20, .14, 2.3, 0, s, C["red2"], C["red"], False, True), s * 1.2, 0, 0, 0) for s in (-1, 1)]; putF(B, g, SJ, Y1)
fence_line(SJ(-1.6, 0), SJ(1.6, 0), Y1 - .5, Y1 + 2.5)
halfwall([(64.2, -7.4), (64.2, 11.4)], YE); halfwall([(64.2, 17.2), SJ(-1.55, -.8)], Y1); halfwall([SJ(1.55, -.8), (64.2, 32.9)], Y1); halfwall([(64.2, 11.4), (64.2, 17.2)], lambda x, z: YE + (Y1 - YE) * float(np.clip((z - 11.4) / 5.0, 0, 1)))
halfwall([(-14.3, 32.2), (-14.3, 10.8)], lambda x, z: max(Y1, N(x, z) - .5)); halfwall([(-14.3, 10.8), (-14.3, 3.6)], lambda x, z: Y1 + (YW - Y1) * float(np.clip((10.8 - z) / 7, 0, 1))); halfwall([(-14.3, 3.6), (-14.3, -17.6), (25.9, -17.6), (25.9, -7.4)], YW + .2)
halfwall([(25.9, -7.4), (25.9, 3.6)], YW); halfwall([(25.9, 3.6), (25.9, 11.0)], lambda x, z: Y1 + (YW - Y1) * float(np.clip((11.0 - z) / 7, 0, 1))); halfwall([(25.9, 11.0), (25.9, 20.4)], Y1); halfwall([(25.9, 23.6), (25.9, 32.9)], Y1); halfwall([(25.9, -7.4), (64.2, -7.4)], YE + .2)
for z in (20.3, 23.7): box(W, 25.62, 26.18, Y1 - .2, Y1 + 2.0, z - .28, z + .28, C["stone"]); box(W, 25.52, 26.28, Y1 + 2.0, Y1 + 2.14, z - .38, z + .38, C["stone2"])                 # 두 마당 사이 샛문 기둥
# ── 정문: 회색 벽돌 문기둥 한 쌍과 활짝 연 문짝
g = Mesh()
for s in (-1, 1):
    box(g, s * 3.6 - .75, s * 3.6 + .75, -.4, .35, -.75, .75, C["stone"]); box(g, s * 3.6 - .62, s * 3.6 + .62, .35, 3.0, -.62, .62, E["gbrick"]); [box(g, s * 3.6 - .65, s * 3.6 + .65, y, y + .08, -.65, .65, M("#dcd8ce", "stone")) for y in (.9, 2.5)]; box(g, s * 3.6 - .72, s * 3.6 + .72, 3.0, 3.16, -.72, .72, C["stone"])
    t = Mesh(); Roof(1.5, 1.5, 3.16, .95, E=.42, S=.42, kind="paljak", lift=.12, q=.5).build(t, rafter=C["hwood"], rafter_end=C["hold"], board=C["white"], fly=False, ridge_ends=True, step=.30, dan=False, seg=3); put(g, t, s * 3.6, 0, 0, 0)
    for a, b, ax in ((s * 3.6, .66, 0),):                                           # 문살 등
        box(g, a - .20, a + .20, 1.42, 2.12, .62, .78, C["hwood_dk"]); box(g, a - .15, a + .15, 1.48, 2.06, .775, .79, H_("#fdf0c8")); [box(g, a - .15 + .1 * k - .012, a - .15 + .1 * k + .012, 1.48, 2.06, .79, .80, C["hwood_dk"]) for k in range(1, 3)]; box(g, a - .15, a + .15, 1.76, 1.785, .79, .80, C["hwood_dk"]); GLOW["ball"].append(sp(MG.x + a, .16 + 1.8, MG.z + .95))
    put(g, door_leaf(2.75, .12, 2.7, 84, s, M("#4a4038", "wood"), M("#33302c", "plain")), s * 2.9, 0, 0, 0)
putF(B, g, MG, .16)
soldier(IN, MG, -5.0, .35, .18, 0.0); soldier(IN, MG, 5.0, .35, .18, 0.0); whoF(IN, MG, 1.9, -2.6, .18, 0.0, RED_R, "jeonrip", 1.04, "down", M("#3a3d40", "plain"), vest=NAVY, beard=True); fence_ring(MG, 1.4, 2.4, -3.1, -2.1, 0, 2.2); fence_ring(MG, 4.5, 5.4, 0, .7, 0, 2.2); fence_ring(MG, -5.4, -4.5, 0, .7, 0, 2.2)
q = Mesh(); ellipsoid(q, (0, .85, 0), (1.9, 1.15, .62), 0, M("#a39b8c", "stone"), n=20, k=10); box(q, -2.0, 2.0, -.3, .22, -.8, .8, C["stone2"]); put(W, q, 12.0, yf(12, 64), 64.6, 0); sign("인천도호부 관아", Fr(12.0, 64.6), 0, yf(12, 64) + .95, .66, 2.3, .62, bg="#a39b8c", fg="#2a2622", edge="#a39b8c", brush=1)
info_board(Fr(3.4, 61.8), 0, 0, "관아 안내", "2001년에 옛 지도를 보고 새로 지었어요", 0.0, 1.9, 1.15)
# 관리사무소, 화장실(기와집)
OF = Fr(15.0, 45.4); g = Mesh(); hall(g, (-3.9, -1.3, 1.3, 3.9), (-3.0, 0, 3.0), .40, 2.6, ("win4", "door4", "win4"), ("win4", "wall", "win4"), ("wall", "win2"), ("win2", "wall"), "house", roof="paljak", rh=2.7, E=1.1, base=.3, pr=.14, round_=False, dan=False, baseout=.5, steps=((0, 1.8),), lift=.36, ends=True, step=.42); putF(B, g, OF, yf(15, 47)); sign("관리 사무소", OF, 0, yf(15, 47) + 2.86, 3.14, 1.7, .34, bg="#5a3c29", fg="#f7efe0", edge="#5a3c29")
WC = Fr(-24.8, 52.4, EAST); g = Mesh(); hall(g, (-3.0, 0, 3.0), (-2.0, 2.0), .22, 2.5, ("door2", "door2"), ("win2", "win2"), ("wall",), ("wall",), "house", roof="matbae", rh=2.0, E=.95, S=.6, base=.15, pr=.13, round_=False, dan=False, baseout=.45, steps=(), lift=.24, ends=True, step=.42); putF(B, g, WC, .92); sign("화장실", WC, 0, .92 + 2.62, 2.14, 1.2, .34, bg="#5a3c29", fg="#f7efe0", edge="#5a3c29")
# ── 바닥: 돌길, 마당, 잔디 단
P_SLAB = soft(E["slab"], E["slab2"], .9)
zone("gkpath", rect(6.9, 10.7, 10.0, 29.4), Y1 + .03, P_SLAB, C["stone"], 1.6); zone("gkup", rect(6.9, 10.7, -3.4, 3.62), YW + .03, P_SLAB, C["stone"], 1.6); zone("dhpath", rect(42.0, 45.6, 15.9, 30.1), Y1 + .03, P_SLAB, C["stone"], 1.6); zone("dhup", rect(42.0, 45.6, 8.2, 11.42), YE + .03, P_SLAB, C["stone"], 1.6); zone("ampath", rect(41.4, 45.4, 35.7, 48.2), YA + .03, P_SLAB, C["stone"], 1.6); zone("amfront", rect(38.2, 47.6, 48.2, 52.42), YA + .03, P_SLAB, C["stone"], 1.6)
zone("sidepath", rect(10.68, 42.02, 21.2, 22.8), Y1 + .03, P_SLAB, C["stone"], 1.6)
SAND = soft(E["sand"], E["sand2"], .8); GRASS = lambda x, z: mix(mix(E["lawn"], E["lawn2"], soft_t(x, z, .4)), E["lawn3"], .5 * soft_t(x + 70, z, .2))
zone("gkcourt", rect(-14.3, 25.9, -17.6, 3.6), YW, SAND, C["ashlar"], 2.0); zone("dhcourt", rect(25.9, 64.2, -7.4, 11.4), YE, SAND, C["ashlar"], 2.0)
TIERS = []
for (x0, x1, z0, dz, ytop) in ((-14.3, 25.9, 3.6, 3.5, YW), (25.9, 64.2, 11.4, 2.55, YE)):
    st = (ytop - Y1) / 3
    for k in (0, 1):
        ya, yb = ytop - (ytop - Y1) / 2 * k - .22, ytop - (ytop - Y1) / 2 * (k + 1) + .42; za, zb = z0 + dz * k, z0 + dz * (k + 1); y = yb; hf_ = lambda x, z, ya=ya, yb=yb, za=za, zb=zb: ya + (yb - ya) * float(np.clip((z - za) / (zb - .34 - za), 0, 1))
        zone(f"tier{x0}{k}", rect(x0, x1, za, zb), hf_, GRASS, C["ashlar"], 1.6); TIERS.append((x0, x1, za, zb, hf_))
        zc = z0 + dz * (k + 1) - .16; cx = 8.8 if x0 < 0 else 43.8; hw = 3.15 if x0 < 0 else 2.75
        for a, b in ((x0 + .4, cx - hw), (cx + hw, x1 - .4)): box(W, a, b, y - .12, y + .12, zc - .17, zc + .17, C["stone"])
zone("court", unary_union([rect(-14.3, 25.9, 10.0, 32.6), rect(25.9, 64.2, 15.9, 32.9), rect(25.9, 64.2, 32.0, 41.2), rect(26.4, 59.4, 38.0, 52.42)]), Y1, SAND, C["ashlar"], 2.2)
FRONT = unary_union([rect(-19.5, 25.9, 32.0, 69.6), rect(25.0, 75.8, 41.0, 69.6), rect(64.1, 75.8, 34.0, 45), rect(-7.8, 1.8, 69, 71.6)])
zone("front", FRONT, yf, SAND, C["stone"], 2.2)

# ════════════ 2. 향교 ════════════
# ── 대성전: 3칸 × 3칸 맞배지붕, 앞 한 칸은 트인 툇간. 문틈으로 위패를 모신 상이 보여요
vDS = stairs(W, Fr(-48.2, 0), -1.7, 1.7, -21.6, YD, YM, .32, name="dsstair")
g = Mesh(); xs = (-4.8, -1.6, 1.6, 4.8); zs = (-3.15, -1.05, 1.05, 3.15)
hall(g, xs, zs, .78, 3.3, ("door2", "door4o", "door2"), ("wall",) * 3, ("hwa",) * 3, ("hwa",) * 3, "palace", roof="matbae", rh=3.2, E=1.35, S=1.05, base=.55, toe=2.1, pr=.19, steps=((-3.2, 1.6), (0, 1.8), (3.2, 1.6)), lift=.40, ends="palace", step=.34, floor=False)
box(g, -4.8, 4.8, .54, .78, -3.1, 1.05, C["hwood_dk"], C["floor"])
for s in (-1, 1):                                                               # 옆벽의 방풍판(널)
    for k in range(18): v0 = -3.24 + k * .36; h_ = 3.2 * (1 - abs(v0 + .18) / 4.4); box(g, *sorted((s * 5.02, s * 5.06)), 3.55, 4.0 + max(.1, h_ * .82), v0, v0 + .34, M("#7d6a56" if k % 2 else "#74614e", "wood"))
box(g, -1.5, 1.5, .78, 1.72, -2.9, -2.1, C["hwood_dk"]); box(g, -.17, .17, 1.72, 2.62, -2.62, -2.44, M("#4a2f22", "hwood")); box(g, -.11, .11, 1.86, 2.48, -2.44, -2.425, M("#e9dfc4", "plain")); box(g, -.75, .75, .78, 1.5, -1.75, -1.25, C["hwood_dk"]); g.cyl((0, -1.5), .13, .16, 1.5, 1.74, M("#8a6f3a", "plain"), seg=12)
for s in (-1, 1): g.cyl((s * .55, -1.5), .05, .04, 1.5, 1.72, GOLD_, seg=8); g.cyl((s * .55, -1.5), .025, .025, 1.72, 1.98, WHITE_, seg=6); box(g, *sorted((s * 1.9, s * 4.5)), .78, 1.55, -2.9, -2.3, C["hwood_dk"]); [box(g, s * u - .09, s * u + .09, 1.55, 2.12, -2.66, -2.54, M("#4a2f22", "hwood")) for u in (2.2, 2.75, 3.3, 3.85, 4.3)]
putF(B, g, DS, YD); named("大成殿", DS, 0, YD + .78 + 3.02, 3.42, 1.9, .66, bg="#1c1f22", fg="#f3efe4", edge="#3f9b8d"); fence_line(DS(-4.8, 1.05), DS(4.8, 1.05), YD + .4, YD + 3)
fence_ring(DS, -4.7, 4.7, -3.0, .9, YD + .4, YD + 3)
info_board(Fr(-48.2, 0), 3.4, -23.0, "대성전", "공자와 우리나라 성현을 모신 곳", 0.0, 1.3, .85, y=YD)
for F in (DMU, SMU):                                                            # 동무·서무
    g = Mesh(); hall(g, (-2.85, -.95, .95, 2.85), (-1.2, 1.2), .62, 2.5, ("door2",) * 3, ("hwa",) * 3, ("hwa",), ("hwa",), "palace", roof="matbae", rh=1.75, E=.95, S=.6, base=.42, pr=.14, round_=False, baseout=.55, steps=((0, 1.5),), lift=.24, ends=True, brackets=False, step=.42, fly=False); putF(B, g, F, YD)
# ── 명륜당: 5칸 × 2칸 팔작지붕. 뒤(북쪽)에서 드나들고, 가운데 세 칸은 대청마루
g = Mesh(); xs = (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0); zs = (-2.2, 0, 2.2)
hall(g, xs, zs, .82, 3.0, ("wall", "plank", "plank", "plank", "wall"), ("door4", "open", "open", "open", "door4"), ("wall", "wall"), ("wall", "wall"), "palace", rh=2.75, E=1.25, base=.56, pr=.17, steps=(), steps_back=((0, 3.4),), lift=.52, ends=True, step=.34, baseout=.85)
for s in (-1, 1): F = Face((s * 3.6, -2.1), (s * 3.6, 2.1), (-s, 0)); F.bar(g, 0, F.w, .82, 3.4, -.04, .04, C["white"], True); [leaf(g, F, a, a + .8, .86, 2.75, .06, C["teal"], C["paper"], C["green"], "tti", C["teal2"]) for a in (1.0, 1.84, 2.68)]
for k in (-1, 0, 1):                                                             # 남쪽(바깥) 얼굴: 가운데 세 칸은 태극을 그린 초록 널문, 양 끝 칸은 흰 벽에 작은 살창 (사진)
    x0, x1 = k * 2.4 - .94, k * 2.4 + .94; box(g, x0, x1, .96, 3.02, 2.26, 2.30, C["wood_dk"] if "wood_dk" in C else SCAR)
    for s in (-1, 1): box(g, *sorted((k * 2.4 + s * .03, k * 2.4 + s * .86)), 1.04, 2.94, 2.29, 2.335, M("#2f5a4c", "plain")); [box(g, *sorted((k * 2.4 + s * .03, k * 2.4 + s * .86)), y, y + .07, 2.33, 2.35, SCAR) for y in (1.04, 2.87)]
    taegeuk(g, k * 2.4, 1.98, 2.352, .52, 1)
for s in (-1, 1):
    x = s * 4.8; box(g, x - .56, x + .56, 2.28, 3.04, 2.18, 2.29, SCAR); box(g, x - .48, x + .48, 2.36, 2.96, 2.28, 2.30, M("#d9d2bd", "plain")); [box(g, x - .48 + .137 * j - .018, x - .48 + .137 * j + .018, 2.36, 2.96, 2.295, 2.325, C["green"]) for j in range(8)]; [box(g, x - .48, x + .48, y - .016, y + .016, 2.295, 2.322, C["green"]) for y in (2.50, 2.66, 2.82)]
putF(B, g, MR, YM); TWODECK.append([MR.x, MR.z, 7.5]); named("明倫堂", MR, 0, YM + .82 + 2.78, 2.72, 1.9, .66, bg="#232a27", fg="#f0ead8", edge="#3f9b8d")   # 현판도 남쪽 처마 밑
Sx, Sz = MR(2.6, .1)                                                             # 가르치는 선생님(서쪽을 봄)과 책상 앞에 앉은 유생들
who(IN, Sx + .25, YM + .83, Sz, math.pi, WHITE_, "gat", 1.03, "book", INK, kneel=True, beard=True, hair=M("#8f8c86", "plain")); table(IN, Fr(Sx - .55, Sz, WEST), 0, 0, YM + .83, .95, .42, .30)
for u, v in ((-.6, -1.0), (-.6, .15), (-.6, 1.25), (-2.2, -.5), (-2.2, .75)): x, z = MR(u, v); who(IN, x, YM + .83, z, 0.0, R.pick([JADE, WHITE_, M("#c5cfc4", "plain")]), "yugeon", R.u(.92, 1.0), "lap" if v < 0 else "book", INK, kneel=True, skin=R.i(3)); table(IN, Fr(x + .62, z, EAST), 0, 0, YM + .83, .78, .36, .28); [IN.quad(V(x + .50, YM + 1.125, z + s * .02), V(x + .50, YM + 1.125, z + s * .22), V(x + .76, YM + 1.14, z + s * .22), V(x + .76, YM + 1.14, z + s * .02), WHITE_) if s > 0 else IN.quad(V(x + .50, YM + 1.125, z - .22), V(x + .50, YM + 1.125, z - .02), V(x + .76, YM + 1.14, z - .02), V(x + .76, YM + 1.14, z - .22), WHITE_) for s in (-1, 1)]
fence_ring(MR, -3.3, 3.4, -1.5, 1.9, YM + 1.1, YM + 3)
info_board(Fr(-55.4, -14.0, NORTH), 0, 0, "명륜당", "학생들이 모여 글을 배우던 큰 교실", 0.0, 1.4, .9, y=YM)
# ── 동재·서재: 4칸 × 2칸, 앞 한 줄은 툇마루
for F, east in ((DJ, True), (SJE, False)):
    g = Mesh(); fr = ("door2", "door2", "door2", "plank") if east else ("door2", "door4", "door4", "door4"); fr = fr if F is not DJ else fr[::-1]
    hall(g, (-4.2, -2.1, 0, 2.1, 4.2), (-1.8, -.15, 1.8), .72, 2.5, fr, ("win2", "wall", "win2", "wall"), ("wall", "wall"), ("wall", "wall"), "palace", roof="matbae", rh=2.05, E=1.05, S=.6, base=.46, toe=1.3, pr=.14, round_=False, baseout=.55, steps=((-1.05, 1.5), (2.1, 1.5)), lift=.26, ends=True, brackets=False, dan=False, step=.42); putF(B, g, F, YM)
    [box(B, *sorted((F(u - .14, 1.0)[0], F(u - .14, 1.24)[0])), YM + .73, YM + .80, *sorted((F(u - .14, 1.0)[1], F(u + .14, 1.0)[1])), WHITE_) for u in (-3.3, -2.9)]                    # 댓돌 위 고무신 자리에 놓은 흰 책 보퉁이
sign("동재", DJ, 0, YM + 3.0, 1.93, .95, .34, bg="#3a2b20", fg="#f3efe4", edge="#6b4f37", brush=1); sign("서재", SJE, 0, YM + 3.0, 1.93, .95, .34, bg="#3a2b20", fg="#f3efe4", edge="#6b4f37", brush=1)
# ── 재실, 수복청(ㄱ자), 배우는 마당으로 드는 작은 문
g = Mesh(); hall(g, (-3.75, -1.25, 1.25, 3.75), (-1.9, 0, 1.9), .62, 2.5, ("win4", "door4", "win4"), ("door4", "open", "win4"), ("wall", "wall"), ("wall", "wall"), "house", roof="matbae", rh=2.2, E=1.05, S=.65, base=.42, pr=.14, round_=False, dan=False, baseout=.6, steps=(), steps_back=(), lift=.28, ends=True, step=.42); putF(B, g, JS, YM)
g = Mesh(); hall(g, (-6.3, -3.8, -1.3, 1.3, 3.8, 6.3), (-1.7, 1.7), .62, 2.5, ("door4", "win4", "open", "door4", "win4"), ("wall", "win2", "wall", "win2", "wall"), ("wall",), ("wall",), "house", roof="matbae", rh=1.95, E=1.0, S=.55, base=.42, pr=.14, round_=False, dan=False, baseout=.55, steps=((-5.05, 1.4), (2.55, 1.4)), lift=.26, ends=True, step=.42); putF(B, g, SBE, YM)
g = Mesh(); hall(g, (-2.6, 0, 2.6), (-1.6, 1.6), .62, 2.5, ("door4", "win4"), ("wall", "win2"), ("wall",), ("wall",), "house", roof="matbae", rh=1.9, E=.95, S=.55, base=.42, pr=.14, round_=False, dan=False, baseout=.5, steps=((-1.3, 1.4),), lift=.26, ends=True, step=.42); putF(B, g, SBN, YM)
for k, (u, v) in enumerate(((-31.9, -24.2), (-31.2, -24.1), (-31.7, -23.4))): onggi(W, u, v, YM, .30 - .03 * k, .7 - .08 * k)
IG = Fr(-42.3, -14.4); g = Mesh(); hall(g, (-1.45, 1.45), (-1.05, 1.05), .14, 2.55, ("open",), ("open",), ("open",), ("open",), "palace", roof="matbae", rh=1.3, E=.9, S=.5, base=.12, pr=.14, baseout=.35, steps=(), lift=.22, ends=True, step=.33, floor=False); [put(g, door_leaf(1.22, .14, 2.3, 82, s, C["red2"], C["red"]), s * 1.3, 0, 0, 0) for s in (-1, 1)]; putF(B, g, IG, YM); TWODECK.append([IG.x, IG.z, 3.0])
# ── 외삼문: 세 칸, 가운데는 닫혀 있고 사람은 동쪽(오른쪽) 문으로 들어가 서쪽 문으로 나와요
vOG = stairs(W, OG, -3.9, 3.9, 2.0, YG, 4.02 - .10, .34, name="ogstair", cheeks=False)
zone("ogT", OG.rect(-4.6, 4.6, -1.9, 2.0), YG, E["slab"], C["ashlar"], 2.0)
g = Mesh(); gate3(g, 2.5, 2.25, 2.5, 3.5, 2.75, doors=(("tg", 80), ("tg", 0), ("tg", 80)), base=.14, sole=.45); putF(B, g, OG, YG); TWODECK.append([OG.x, OG.z, 4.6])
wy_ = lambda x, z: max(N(x, z), YG)
HW = dict(body=C["rubble"], step=2.0)
tile_wall(W, [OG(-3.6, 0), (-56, 1.0), (-64.2, -2.4), (-64.2, -5.0)], wy_, 1.6, **HW); tile_wall(W, [OG(3.6, 0), (-32.6, 1.0), (-31.0, -.6), (-31.0, -5.2)], wy_, 1.6, **HW)
# ── 높은 축대와 가파른 돌계단
vCH = stairs(W, Fr(-42.3, 0), -1.25, 1.25, -10.1, YM, YG, .275, rail=(-1.42, 1.42), name="chstair")
zone("ds", rect(-62.8, -35.0, -39.3, -21.6), YD, SAND, C["ashlar"], 2.0)
zone("mrp", unary_union([rect(-43.6, -41.0, -18.4, -10.12), rect(-49.9, -46.5, -18.7, -15.4), rect(-52.7, -41.0, -17.0, -15.4), rect(-52.7, -49.1, -17.0, -13.3)]), YM + .03, P_SLAB, C["stone"], 1.6)
zone("mr", unary_union([rect(-64.4, -31.0, -21.7, -5.3), rect(-35.05, -21.6, -30.6, -5.3)]), YM, SAND, C["ashlar"], 2.0)
tile_wall(W, [(-64.2, -5.6), (-44.3, -5.6)], lambda x, z: YM, .95, .38, body=C["rubble"], step=2.0, capw=.32); tile_wall(W, [(-40.3, -5.6), (-21.9, -5.6)], lambda x, z: YM, .95, .38, body=C["rubble"], step=2.0, capw=.32)
tile_wall(W, [(-64.2, -5.6), (-64.2, -21.6)], lambda x, z: YM, 1.5, **HW); tile_wall(W, [(-21.8, -5.6), (-21.8, -30.4), (-34.8, -30.4)], lambda x, z: YM, 1.5, **HW)
tile_wall(W, [(-62.6, -21.6), (-62.6, -39.1), (-35.2, -39.1), (-35.2, -21.9)], lambda x, z: YD, 1.5, **HW); tile_wall(W, [(-62.6, -21.8), (-50.4, -21.8)], lambda x, z: YD, .5, .34, body=C["rubble"], step=2.0, capw=.28); tile_wall(W, [(-46.0, -21.8), (-35.2, -21.8)], lambda x, z: YD, .5, .34, body=C["rubble"], step=2.0, capw=.28)
tile_wall(W, [IG(-1.65, 0), (-44.95, -14.4), (-44.95, -12.2)], lambda x, z: YM, 1.6, **HW); tile_wall(W, [IG(1.65, 0), (-39.7, -14.4)], lambda x, z: YM, 1.6, **HW)
# ── 홍살문 – 계단 – 솔숲 사이 붉은 길 – 외삼문
PX = -42.6
vA1 = stairs(W, Fr(PX, 0), -1.6, 1.6, 45.4, 1.75, .60, .36, name="hstair1"); vA2 = stairs(W, Fr(PX, 0), -1.6, 1.6, 18.4, 3.85, 2.65, .36, name="hstair2")
_pz = [(76, .02), (69, .10), (vA1, .60), (45.4, 1.75), (vA2, 2.65), (18.4, 3.85), (3.9, 4.02), (2.0, 4.02)]
def yp(z): q = sorted(_pz); return float(np.interp(z, [a for a, _ in q], [b for _, b in q]))
zone("hpath", unary_union([rect(PX - 1.7, PX + 1.7, vOG - .02, 18.42), rect(PX - 1.7, PX + 1.7, vA2, 45.42), rect(PX - 1.7, PX + 1.7, vA1, 71.0)]), lambda x, z: yp(z), soft(E["bpave"], E["bpave2"], 1.0), C["stone"], 1.7)
for s in (-1, 1):
    for z0, z1 in ((vOG, 18.4), (vA2, 45.4), (vA1, 69.0)):
        n_ = int((z1 - z0) / 2)
        for k in range(n_): a, b = z0 + (z1 - z0) * k / n_, z0 + (z1 - z0) * (k + 1) / n_; W.beam(V(PX + s * 1.8, yp(a) - .02, a), V(PX + s * 1.8, yp(b) - .02, b), .24, .26, C["stone"])
zone("ogyard", rect(-64.2, -31.0, -5.32, 1.0), YG, SAND, C["ashlar"], 2.0)
hongsal(W, HS, yp(53.0))
zone("hsT", rect(PX - 6.5, PX + 7.0, 48.6, 57.5), lambda x, z: yp(z) - .03 if abs(x - PX) < 2 else yp(z) * .6 + N(x, z) * .4 - .02, soft(E["sand"], E["sand2"], .8), C["stone"], 2.0)
stele(Fr(PX, 54.6), -3.7, 0, GY(PX - 3.7, 54.6), 1.35, .52, col=M("#34373a", "stone")); sign("하마비", Fr(PX, 54.6), -3.7, GY(PX - 3.7, 54.6) + 1.02, .135, .34, 1.0, bg="#34373a", fg="#e9e4d8", edge="#34373a", vertical=1, brush=1); x_, z_ = PX - 5.0, 54.9; box(W, x_ - .13, x_ + .13, GY(x_, z_) - .2, GY(x_, z_) + .72, z_ - .13, z_ + .13, C["stone2"])
info_board(Fr(PX, 54.4), 3.45, 0, "인천향교", "조선 시대 나라에서 세운 고을 학교", 0.0, 1.7, 1.05)
q = Mesh(); ellipsoid(q, (0, .62, 0), (1.35, .85, .5), 0, M("#a59d8e", "stone"), n=18, k=9); box(q, -1.2, 1.2, -.3, .14, -.55, .55, C["stone2"]); xs_, zs_ = PX + 5.95, 54.2; put(W, q, xs_, GY(xs_, zs_), zs_, 0); sign("부모님 공경", Fr(xs_, zs_), 0, GY(xs_, zs_) + .72, .52, 1.6, .46, bg="#a59d8e", fg="#2a2622", edge="#a59d8e", brush=1)

# ════════════ 3. 길과 둘레 ════════════
LINK = [(PX + 1.6, 38.0), (-34, 39.6), (-27, 43.6), (-19.4, 45.0)]
zone("link", road(LINK, 2.2).difference(rect(PX - 3, PX + 1.65, 0, 80)), lambda x, z: N(x, z) + .04, soft(E["bpave"], E["bpave2"], 1.0), C["stone"], 1.6)
XS = [-160, -120, -80, -40, 0, 40, 80, 120, 151, 180]
MS = [(x, RZ(x)) for x in (-160, -80, 0, 80, 151, 180)]
A_MAIN = road(MS, RW); A592 = [(28.8, 88), (28.2, 118), (27.0, 150)]; A575 = [(-128.4, 82), (-128.8, 40), (-129, 10), (-129, -12)]
A_SUB = unary_union([road(A592, 6.4), road(A575, 5.6)]); ASPH = unary_union([A_MAIN, A_SUB])
def band(off0, off1, x0=-160, x1=180): q = [x for x in (-160, -80, 0, 80, 151, 180) if x0 < x < x1]; xs__ = [x0] + q + [x1]; return Polygon([(x, RZ(x) + off0) for x in xs__] + [(x, RZ(x) + off1) for x in xs__[::-1]])
SIDE_N = band(-RW / 2 - SW, -RW / 2).difference(A_SUB.buffer(.1)); SIDE_S = band(RW / 2, RW / 2 + SW).difference(A_SUB.buffer(.1))
PK = Fr(-30.6, 63.0); zone("parking", rect(-38.6, -21.4, 57.6, 69.4), lambda x, z: N(x, z) * .5 + .10, E["asph2"], E["curb"], 2.4)
zone("sideN", SIDE_N, .14, soft(E["walk"], shade(E["walk"], .1), 1.0), E["curb"], 2.4); zone("sideS", SIDE_S, .14, soft(E["walk"], shade(E["walk"], .1), 1.0), E["curb"], 2.4)
zone("asph", ASPH, lambda x, z: 0.0 if z > 70 else N(x, z), soft(E["asph"], E["asph2"], .8), None, 3.4)
LIM = sbox(-156, -126, 176, 146)
def rest_c(x, z):
    t = soft_t(x, z, .4); city = mix(H_("#a39c90"), E["soil2"], t); g_ = mix(mix(E["lawn2"], M("#5d7a38", "turf"), t), E["leaf"], .35 * soft_t(x + 31, z + 9, .3)); d = min(1.0, max(0.0, float(sstep(74, 86, x)) * float(sstep(-14, 2, z)) + float(sstep(-74, -90, x)) * float(sstep(-14, 6, z)) + float(sstep(88, 98, z)))); return mix(g_, city, d)
zone("hill", rect(-74, 77, -60, 72.5), N, rest_c, None, 2.6)
zone("rest", LIM, N, rest_c, None, 6.0)

# ── 찻길 줄·건널목·정류장·가로등·차
def flat_quad(m, P, c, up=.02): p = [V(x, GY(x, z) + up, z) for x, z in P]; m.quad(p[0], p[1], p[2], p[3], c)
def lane(off, col, on, gap, w=.13, x0=-156, x1=176):
    x = x0
    while x < x1 - on:
        n_ = max(1, int(on / 8))
        for k in range(n_): a, b = x + on * k / n_, x + on * (k + 1) / n_; q = [(a, RZ(a) + off - w / 2), (b, RZ(b) + off - w / 2), (b, RZ(b) + off + w / 2), (a, RZ(a) + off + w / 2)]; DT.quad(*[V(u, .03, v) for u, v in q], col)
        x += on + gap
XW = 12.0                                                                        # 큰길 건널목
for o_ in (-.14, .14): lane(o_, E["yellow"], 8, 0, .11, -156, XW - 4); lane(o_, E["yellow"], 8, 0, .11, XW + 4, 176)
for o_ in (-6.9, -3.5, 3.5, 6.9): lane(o_, E["lane"], 3, 5, .13, -156, XW - 6); lane(o_, E["lane"], 3, 5, .13, XW + 6, 176)
for k in range(17): a = XW - 2.0; z_ = RZ(XW) - RW / 2 + .5 + k * 1.2; DT.quad(V(a, .035, z_), V(a + 4.0, .035, z_), V(a + 4.0, .035, z_ + .6), V(a, .035, z_ + .6), E["lane"])
for x_ in (XW - 5.2,): DT.quad(V(x_, .035, RZ(x_) + .3), V(x_ + .35, .035, RZ(x_) + .3), V(x_ + .35, .035, RZ(x_) + RW / 2 - .3), V(x_, .035, RZ(x_) + RW / 2 - .3), E["lane"])
DT.quad(V(XW + 5.0, .035, RZ(XW) - RW / 2 + .3), V(XW + 5.35, .035, RZ(XW) - RW / 2 + .3), V(XW + 5.35, .035, RZ(XW) - .3), V(XW + 5.0, .035, RZ(XW) - .3), E["lane"])
for x_, z_, s in ((XW + 3.2, RZ(XW) - RW / 2 - .8, 1), (XW - 3.2, RZ(XW) + RW / 2 + .8, -1)):       # 신호등
    y = .14; W.cyl((x_, z_), .10, .08, y, y + 6.0, M("#6d7276", "plain"), seg=8); W.beam(V(x_, y + 5.8, z_), V(x_, y + 5.8, z_ + s * 6.0), .10, .10, M("#6d7276", "plain")); W.box((x_, y + 5.55, z_ + s * 5.2), (.30, .36, 1.2), M("#2b2f33", "plain")); [W.box((x_ + (.16 if s > 0 else -.16), y + 5.62, z_ + s * 5.2 + d), (.04, .22, .22), c) for d, c in ((-.38, H_("#7c2a26")), (0, H_("#7c6a2a")), (.38, H_("#3fae6a")))]; W.box((x_, y + 2.3, z_), (.26, .62, .26), M("#2b2f33", "plain"))
def bus_stop(x, z, deg, t="인천향교 · 인천도호부청사"):
    F = Fr(x, z, deg); q = Mesh(); y = .14; G_ = H_("#56636e")
    for u in (-1.9, 1.9): box(q, u - .05, u + .05, 0, 2.5, -.75, -.65, M("#5a6066", "plain")); box(q, u - .05, u + .05, 0, 2.5, .55, .65, M("#5a6066", "plain"))
    box(q, -2.15, 2.15, 2.5, 2.62, -.95, .95, M("#4f565c", "plain")); box(q, -1.85, 1.85, .35, 2.3, -.71, -.69, G_); box(q, -1.3, 1.3, .42, .50, -.58, -.18, C["wood"]); [box(q, u - .04, u + .04, 0, .42, -.45, -.3, M("#5a6066", "plain")) for u in (-1.1, 1.1)]; putF(W, q, F, y); sign(t, F, 0, y + 2.78, .96, 3.2, .32, bg="#2c5d8a", fg="#ffffff", edge="#2c5d8a")
bus_stop(-97.0, RZ(-97) - RW / 2 - 2.9, 0); bus_stop(-4.0, RZ(-4) + RW / 2 + 2.9, 180)
LAMPS = [(x, RZ(x) - RW / 2 - .7) for x in (-140, -112, -84, -56, -24, 20, 48, 76, 104, 132)] + [(x, RZ(x) + RW / 2 + .7) for x in (-126, -98, -70, -42, -14, 44, 72, 98, 126, 154)]
for x, z in LAMPS:                                                              # 큰길 가로등
    s = 1 if z < RZ(x) else -1; y = .14; W.cyl((x, z), .10, .07, y, y + 7.4, M("#6d7276", "plain"), seg=8); W.beam(V(x, y + 7.35, z), V(x, y + 7.7, z + s * 1.9), .08, .08, M("#6d7276", "plain")); W.box((x, y + 7.58, z + s * 2.1), (.30, .12, .8), H_("#ffe9b0")); GLOW["lamp"].append(sp(x, y + 7.5, z + s * 2.1))
for x, z in ((PX - 2.6, 62.5), (PX - 5.8, 57.0), (PX + 2.6, 44.0), (PX - 2.6, 31.0), (PX + 2.6, 15.0), (-9.0, 57.0), (22.0, 57.0), (60.0, 57.4), (30.0, 38.6), (57.0, 38.4), (-1.6, 29.6), (23.8, 12.2), (31.0, 29.4), (60.8, 18.6), (-18.0, 38.0), (-29.0, 44.4)): y = GY(x, z); lamp(W, x, z, y); GLOW["lamp"].append(sp(x, y + 3.3, z))
CARM = {}
for nm, kd, c in (("w", "sedan", "#eef0f0"), ("k", "sedan", "#2c2f33"), ("s", "suv", "#8f979c"), ("b", "suv", "#3f5a7a"), ("r", "sedan", "#9a3a34"), ("y", "sedan", "#c9a24a")): CARM[nm] = Mesh(); car(CARM[nm], kd, H_(c))
def park_car(nm, x, z, deg): y = GY(x, z); put(W, CARM[nm], x, y + .02, z, math.radians(deg)); fence_ring(Fr(x, z, deg), -2.2, 2.2, -.95, .95, y - .3, y + 1.5)
for k in range(6): x = -37.0 + k * 2.7; flat_quad(DT, [(x, 58.2), (x + .1, 58.2), (x + .1, 63.0), (x, 63.0)], E["lane"], .04)
for k, nm in ((0, "w"), (1, "s"), (3, "k"), (4, "b")): park_car(nm, -35.65 + k * 2.7, 60.7, 90)
for li, (off, sgn, nms, spd) in enumerate(((5.2, 1, ("w", "k", "s"), 10.0), (1.75, 1, ("b", "r"), 11.5), (-5.2, -1, ("s", "w", "y"), 10.0), (-1.75, -1, ("k", "b"), 11.5))):
    x0, x1 = (-154.0, 174.0) if sgn > 0 else (174.0, -154.0); xs__ = np.linspace(x0, x1, 40); pth = [[round(float(x), 2), .02, round(RZ(x) + off, 2)] for x in xs__]
    for j, nm in enumerate(nms): PARTS.append((f"drv{li}_{j}", f"car{nm}", CARM[nm], tuple(pth[0]), 0.0, {"kind": "drive", "path": pth, "speed": spd, "phase": (j + .31 * li) / len(nms), "half": 2.3, "lane": li, "stop": None, "zone": None}))

# ── 놀이터와 마당의 물건
tuho(DT, Fr(0, 0), -9.0, 49.4, yf(-9, 49.4)); tuho(DT, Fr(0, 0), -5.0, 49.0, yf(-5, 49)); [fence_ring(Fr(a, b), -.3, .3, -.3, .3, .2, 1.8) for a, b in ((-9.0, 49.4), (-5.0, 49.0))]
who(IN, -9.0, yf(-9, 52.6), 52.6, math.pi / 2, M("#e0b23a", "plain"), "braid", .74, "throw", None, pants=RED_R, long_=False); who(IN, -5.0, yf(-5, 52.4), 52.4, math.pi / 2, M("#4a8f78", "plain"), None, .76, "throw", None, pants=WHITE_, long_=False)
info_board(Fr(-12.6, 51.0, 300), 0, 0, "투호", "화살을 던져 항아리에 넣어요", 0.0, 1.1, .8)
for k in range(5): x, z = 1.0 + k * .8, 43.4; W.box((x, yf(x, z) - .05, z), (.26, .30 + .05 * (k % 2), .09), C["stone2"])                                   # 비석치기 돌
flat_quad(DT, [(.4, 47.4), (4.8, 47.4), (4.8, 47.48), (.4, 47.48)], WHITE_, .02); info_board(Fr(6.6, 44.4, 60), 0, 0, "비석치기", "돌을 던져 세운 돌을 쓰러뜨려요", 0.0, 1.1, .8)
bx, bz = -14.6, 43.8; q = Mesh(); box(q, -1.0, 1.0, .5, .56, -.35, .35, C["wood"]); [box(q, s * .85 - .05, s * .85 + .05, 0, .5, -.3, .3, C["wood_dk"]) for s in (-1, 1)]; [q.cyl((u, .0), .09, .09, .56, .62, c, seg=10) or q.beam(V(u, .62, 0), V(u + .05, .80, .04), .10, .02, WHITE_) for u, c in ((-.6, SCAR), (-.1, NAVY), (.4, C["teal"]))]; put(W, q, bx, yf(bx, bz), bz, 0); info_board(Fr(-14.6, 41.6), 0, 0, "제기차기", "", 0.0, 1.0, .5)
# 널뛰기: 짚단 위의 긴 널
NX, NZ = 68.4, 47.6; y = yf(NX, NZ); W.cyl((NX, NZ), .30, .30, y - .05, y + .30, E["straw"], seg=12); q = Mesh(); box(q, -1.9, 1.9, .0, .07, -.20, .20, C["wood"], C["hold"])
for s, c, p in ((-1, PINK_R, M("#2c63b0", "plain")), (1, YEL_R, RED_R)): who(q, s * 1.6, .07, 0, 0 if s < 0 else math.pi, c, "braid", .84, "down", None, pants=p, long_=False)
PARTS.append(("nul", "nul", q, (NX, y + .30, NZ), 0.0, {"kind": "swing", "amp": .14, "period": 2.2, "phase": 0.0})); fence_ring(Fr(NX, NZ), -2.3, 2.3, -.6, .6, y - .3, y + 2.6); info_board(Fr(68.4, 45.0), 0, 0, "널뛰기", "한 사람이 구르면 한 사람이 떠올라요", 0.0, 1.3, .8)
# 그네: 높은 나무틀에 맨 줄
GXx, GZz = 68.8, 56.6; y = yf(GXx, GZz); GH = 4.6
for s in (-1, 1): [W.beam(V(GXx + d, y - .2, GZz + s * 1.5), V(GXx, y + GH, GZz + s * 1.2), .15, .15, C["wood"]) for d in (-.9, .9)]
W.beam(V(GXx, y + GH, GZz - 1.7), V(GXx, y + GH, GZz + 1.7), .17, .17, C["wood_dk"]); q = Mesh(); [q.beam(V(0, 0, s * .28), V(0, -GH + .55, s * .24), .035, .035, M("#e5d9b8", "plain")) for s in (-1, 1)]; box(q, -.12, .12, -GH + .50, -GH + .55, -.36, .36, C["wood"])
who(q, 0, -GH + .55, 0, 0, RED_R, "braid", .84, "down", None, pants=M("#e5c46a", "plain"), long_=True, collar=WHITE_)
PARTS.append(("geune", "geune", q, (GXx, y + GH, GZz), 0.0, {"kind": "swing", "amp": .42, "period": 3.8, "phase": .3})); fence_ring(Fr(GXx, GZz), -2.6, 2.6, -1.8, 1.8, y - .3, y + 3); info_board(Fr(68.8, 60.6), 0, 0, "그네", "", 0.0, .9, .5)
# 전통 혼례 마당: 차일(흰 천막), 병풍, 초례상, 신랑·신부
CX, CZ = 18.4, 17.0; y = Y1
for a, b in ((-3.2, -2.2), (3.2, -2.2), (3.2, 2.2), (-3.2, 2.2)): W.cyl((CX + a, CZ + b), .055, .05, y - .1, y + 3.3, C["wood"], seg=8); W.beam(V(CX + a, y + 3.2, CZ + b), V(CX + a * 1.28, y + .02, CZ + b * 1.35), .02, .02, WHITE_); W.box((CX + a * 1.28, y - .05, CZ + b * 1.35), (.12, .14, .12), C["stone2"])
n = 8; hc = lambda s, t: y + 3.3 - .42 * math.sin(math.pi * s) * math.sin(math.pi * t)
for i in range(n):
    for j in range(n): s0, s1, t0, t1 = i / n, (i + 1) / n, j / n, (j + 1) / n; Q = [V(CX - 3.3 + 6.6 * s_, hc(s_, t_), CZ - 2.3 + 4.6 * t_) for s_, t_ in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]; c = M("#f3efe4", "plain") if 0 < i < n - 1 and 0 < j < n - 1 else M("#2b62ae", "plain"); B.quad(*Q, c); B.quad(*[q_ - V(0, .03, 0) for q_ in Q[::-1]], c)
B.quad(V(CX - 3.0, y + .02, CZ - 1.9), V(CX - 3.0, y + .02, CZ + 1.9), V(CX + 3.0, y + .02, CZ + 1.9), V(CX + 3.0, y + .02, CZ - 1.9), E["straw"])
CF = Fr(CX, CZ); byeongpung(B, CF, 0, -1.75, y + .02, 8, .56, 1.75); table(B, CF, 0, -.1, y + .02, 1.7, .95, .82, SCAR, M("#a8453c", "plain"))
for u, v, c, r_, h_ in ((-.6, -.3, "#c8563f", .13, .14), (-.25, -.3, "#d9a441", .13, .14), (.25, -.3, "#7d9a4a", .13, .14), (.6, -.3, "#c8563f", .13, .14), (-.35, .15, "#efe6d0", .12, .10), (.35, .15, "#efe6d0", .12, .10)): B.cyl((CX + u, CZ - .1 + v), .14, .16, y + .84, y + .90, GOLD_, seg=10); ellipsoid(B, (CX + u, y + .90 + h_ * .5, CZ - .1 + v), (r_, h_ * .7, r_), 0, M(c, "plain"), n=9, k=6)
for s in (-1, 1): B.cyl((CX + s * .68, CZ + .05), .05, .06, y + .84, y + 1.0, C["teal"], seg=8); B.cyl((CX + s * .68, CZ + .05), .03, .03, y + 1.0, y + 1.3, M("#c23a30" if s > 0 else "#2a4f9a", "plain"), seg=8); B.cyl((CX + s * .4, CZ - .38), .06, .08, y + .84, y + 1.02, WHITE_, seg=8); [B.beam(V(CX + s * .4, y + 1.0, CZ - .38), V(CX + s * .4 + .10 * math.cos(k * 1.3), y + 1.42, CZ - .38 + .08 * math.sin(k * 1.3)), .02, .02, M("#4f7a3c", "plain")) for k in range(5)]
who(IN, CX - 1.85, y + .02, CZ - .1, 0.0, BLUE_R, "samo", 1.0, "front", M("#3a3d40", "plain"), badge=GOLD_); who(IN, CX + 1.85, y + .02, CZ - .1, math.pi, RED_R, "jokduri", .95, "front", None, badge=GOLD_, collar=WHITE_)
[IN.quad(V(CX + 1.55 - .02, y + 1.02, CZ - .1 + z0), V(CX + 1.55 - .02, y + 1.02, CZ - .1 + z1), V(CX + 1.52, y + 1.16, CZ - .1 + z1), V(CX + 1.52, y + 1.16, CZ - .1 + z0), c) for z0, z1, c in ((-.2, -.08, M("#c23a30", "plain")), (-.08, .06, M("#e0b23a", "plain")), (.06, .2, M("#2a4f9a", "plain")))]
fence_ring(CF, -2.8, 2.8, -2.0, 1.0, y - .3, y + 2.6); info_board(Fr(14.2, 19.8, 340), 0, 0, "전통 혼례", "신랑 신부가 절하며 약속하던 혼인 예식", 0.0, 1.4, .9)
# 동헌 아래 마당: 옛 재판 이야기(형틀은 빈 나무 의자처럼), 큰북, 깃발
JF = Fr(34.2, 22.6, 340); y = Y1; q = Mesh(); box(q, -.30, .30, .44, .52, -1.0, 1.0, C["wood"], C["hold"]); [box(q, a * .24 - .05, a * .24 + .05, 0, .46, b * .85 - .05, b * .85 + .05, C["wood_dk"]) for a in (-1, 1) for b in (-1, 1)]; box(q, -.62, .62, .45, .51, .28, .52, C["wood"], C["hold"]); putF(W, q, JF, y)
q = Mesh(); [box(q, s * .8 - .05, s * .8 + .05, 0, 1.5, -.05, .05, C["wood_dk"]) for s in (-1, 1)]; [q.beam(V(-.9, h_, 0), V(.9, h_, 0), .07, .07, C["wood_dk"]) for h_ in (.35, 1.35)]; [q.beam(V(u, .12, .16), V(u, 1.62, .05), .11 if k % 2 else .05, .035, C["wood"] if k % 2 else C["hold"]) for k, u in enumerate((-.6, -.3, 0, .3, .6))]; put(W, q, 31.0, y, 20.6, math.radians(-20))
info_board(Fr(37.4, 25.2, 350), 0, 0, "옛날의 재판", "사또가 다툼을 듣고 판결했어요. 지금은 법원이 하는 일이에요", 0.0, 1.9, 1.1)
drum(W, Fr(54.6, 19.6, 20), 0, 0, Y1); FB = Fr(54.6, 19.6, 20)
for k, (x, z) in enumerate(((39.2, 18.2), (48.6, 18.2), (39.2, 23.8), (48.6, 23.8), (39.2, 29.2), (48.6, 29.2))): banner(k, Fr(0, 0), x, z, 4.4, FLC[k % 4], Y1)
for k, (x, z) in enumerate(((35.6, 54.9), (50.2, 54.9), (32.4, 55.3), (53.4, 55.3))): banner(k + 7, Fr(0, 0), x, z, 5.2, FLC[(k + 1) % 4], yf(x, z))
for k, (x, z) in enumerate(((4.4, 38.2), (13.2, 38.2))): banner(k + 12, Fr(0, 0), x, z, 4.4, FLC[(k + 2) % 4], yf(x, z))
GMF = Fr(53.4, 37.6, 20); q = Mesh(); [q.beam(V(s * .42, .62, -2.0), V(s * .42, .62, 2.0), .08, .08, SCAR) for s in (-1, 1)]; box(q, -.48, .48, .35, .62, -.55, .55, SCAR, M("#a8453c", "stucco")); box(q, -.48, .48, .62, 1.22, -.55, -.48, SCAR); [box(q, *sorted((s * .42, s * .48)), .62, .92, -.55, .30, SCAR) for s in (-1, 1)]; [box(q, a * .42 - .04, a * .42 + .04, 0, .36, b * .48 - .04, b * .48 + .04, SCAR) for a in (-1, 1) for b in (-1, 1)]; putF(W, q, GMF, Y1); info_board(Fr(56.6, 36.4), 0, 0, "가마", "네 사람이 어깨에 메고 옮겼어요", 0.0, 1.2, .8)
for k in range(6): stele(Fr(0, 0), -13.6 + k * 1.75, 38.6, yf(-13, 38.6), 1.2 + .16 * (k * 7 % 4), .52, .22, k % 3 != 1)            # 부사를 기린 비석들(글씨는 새기지 않았어요)
info_board(Fr(-2.0, 39.2), 0, 0, "비석들", "고을을 잘 다스린 부사를 기려 세웠어요", 0.0, 1.3, .8)
for x, z, a in ((-17.4, 56.0, 270), (21.4, 60.6, 0), (25.6, 60.6, 0), (62.0, 64.4, 0), (-10.0, 62.6, 0), (55.0, 64.4, 0), (22.8, 27.4, 90), (-12.0, 28.6, 270), (60.6, 21.4, 90), (-61.6, -9.4, 270), (PX + 3.4, 27.4, 90), (PX + 3.4, 33.0, 90), (-9.0, 64.0, 0)): bench(W, x, z, -math.radians(a), GY(x, z))

# 처마 밑과 문 아래: 바닥의 낮은 턱과 지붕의 세로면을 따로 기억해요(걷기 격자)
TWODECK += [[8.8, 32.2, 7.5], [43.8, 32.9, 16.5], [42.9, 45.4, 10.5], [8.8, -7.9, 17.5], [43.8, 3.9, 12.0], [-10.7, 18.1, 7.0], [-5.4, 15.0, 5.0], [15.0, 45.4, 7.0], [-3.0, 70.2, 6.0], [30.0, 45.0, 8.0], [55.8, 45.0, 8.0], [-48.2, -32.4, 8.5], [-50.9, -9.7, 9.0], [-36.9, -16.7, 6.5], [-61.0, -16.7, 6.5], [-37.4, -26.4, 5.0], [-59.0, -26.4, 5.0], [-35.4, -8.0, 6.5], [-26.2, -18.6, 8.5], [-29.6, -27.0, 5.0], [-24.8, 52.4, 5.0]]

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
                nr = np.array([d[1], -d[0]]) / l * (1 if ccw else -1); m_ = (a + b) / 2 + nr * .06
                if q.contains(Point(m_)): nr = -nr
                hi = [hf(*a), hf(*b)]; lo = [GY(*(a + nr * .06 + (b - a) * .02)), GY(*(b + nr * .06 - (b - a) * .02))]; lw_ = min(GY(*(a + nr * .06 + (b - a) * t_)) for t_ in (.02, .2, .5, .8, .98))      # 벽 밑은 가장 낮은 땅까지(한쪽 끝이 계단 밑에 닿으면 비스듬히 들려 세모 구멍이 나요)
                if max(hi[0] - lo[0], hi[1] - lo[1]) > .03: W.quad(V(a[0], min(lw_, lo[0], hi[0]) - .25, a[1]), V(b[0], min(lw_, lo[1], hi[1]) - .25, b[1]), V(b[0], hi[1], b[1]), V(a[0], hi[0], a[1]), wall)
                elif max(lo[0] - hi[0], lo[1] - hi[1]) > .10 and lo[0] < 60:                       # 둘레 비탈이 마당보다 높은 자리: 마당 쪽을 보는 돌 축대
                    c_, d_ = a + nr * .02, b + nr * .02; W.quad(V(d_[0], hi[1] - .1, d_[1]), V(c_[0], hi[0] - .1, c_[1]), V(c_[0], max(lo[0], hi[0]), c_[1]), V(d_[0], max(lo[1], hi[1]), d_[1]), C["rubble"])

# ════════════ 나무와 숲 ════════════
G = {}
def free(x, z, r): i, j = int(x // 5), int(z // 5); return all((x - p) ** 2 + (z - q) ** 2 > r * r for a in range(i - 2, i + 3) for b in range(j - 2, j + 3) for p, q in G.get((a, b), []))
def plant(x, z, h, k, post=True): G.setdefault((int(x // 5), int(z // 5)), []).append((x, z)); tree_mark(W if post else FAR, x, GY(x, z) - .12, z, h, k, post=post)
SITE_D = unary_union([rect(-15.4, 65.4, -18.6, 34), rect(25, 65.4, 30, 54), FRONT.buffer(.3)]); SITE_H = unary_union([rect(-65.4, -20.8, -40.2, -5), rect(-65.4, -30, -5.4, 2.4), rect(PX - 2.6, PX + 2.6, 0, 72), rect(PX - 6.8, PX + 7.2, 47.8, 58)])
EDU = [(94.8, 16.1, 36.0, 17.0, 9.4), (92.8, 36.1, 22.0, 15.0, 6.6), (95.8, 61.0, 30.0, 13.0, 9.4)]
KEEP = unary_union([SITE_D, SITE_H, road(LINK, 3.6), A_MAIN.buffer(SW + .6), A_SUB.buffer(1.4), rect(-39.4, -20.6, 56.8, 70.4)] + [rect(x - w / 2 - 2, x + w / 2 + 2, z - d / 2 - 2, z + d / 2 + 2) for x, z, w, d, h in EDU]); KP = prep(KEEP.buffer(.9))
# 마당 안과 가까운 나무: 자리를 정해 심어요
for x, z, h, k in ((-10.6, -14.6, 6.5, "oldpine"), (24.0, -15.0, 6.5, "oldpine"), (-12.8, -10.6, 5.0, "redmaple"), (24.4, -9.6, 5.2, "maple"), (29.0, -4.6, 5.0, "redmaple"), (61.2, -4.4, 5.6, "oldpine"), (61.6, 9.6, 4.6, "maple"), (-12.0, 30.2, 6.4, "zelkova"), (23.4, 30.0, 6.0, "zelkova"), (61.6, 29.8, 5.8, "maple"), (28.4, 30.4, 5.0, "oldpine"),
                    (-18.6, 60.0, 7.0, "zelkova"), (23.0, 44.4, 5.6, "oldpine"), (62.4, 47.0, 6.6, "zelkova"), (74.0, 52.0, 7.2, "zelkova"), (74.2, 63.4, 7.4, "zelkova"), (22.0, 37.2, 5.2, "maple"),
                    (-60.4, -8.4, 5.2, "maple"), (-62.4, -13.0, 4.6, "redmaple"), (-24.2, -8.0, 6.0, "zelkova"), (-23.6, -28.6, 5.2, "maple"), (-61.0, -36.8, 6.5, "oldpine"), (-37.0, -37.2, 6.2, "oldpine"), (-63.2, -1.6, 7.0, "zelkova"), (-33.4, -3.0, 7.6, "zelkova"), (-37.0, 3.4, 8.6, "oldpine"), (-57.4, 5.4, 8.2, "oldpine")): plant(x, z, h, k)
for x in list(np.arange(-14.0, -9.5, 3.6)) + [17.0, 26.0, 33.0, 53.0, 62.0, 71.0]: plant(x, RZ(x) - RW / 2 - SW - 1.4, R.u(6.4, 7.6), "zelkova" if int(x) % 3 else "plane")           # 큰길가 가로수(앞마당 끝)
for x in np.arange(-116, 140, 12.5):
    if not A_SUB.buffer(4).contains(Point(x, RZ(x) + RW / 2 + 3.6)) and abs(x + 4) > 6: plant(x, RZ(x) + RW / 2 + 3.6, R.u(6, 7.4), "plane")
    if x < -50 or x > 80:
        if not A_SUB.buffer(4).contains(Point(x, RZ(x) - RW / 2 - 3.6)) and abs(x + 97) > 5: plant(x, RZ(x) - RW / 2 - 3.6, R.u(6, 7.4), "plane")
for s in (-1, 1):                                                               # 향교 오르는 길의 솔숲
    for _ in range(46):
        x, z = PX + s * R.u(4.4, 15), R.u(5, 47)
        if not KP.contains(Point(x, z)) and free(x, z, 4.4): plant(x, z, R.u(7.5, 11), R.pick(["oldpine", "pine"]))
WOODS = unary_union([rect(-74, 77, -60, 0), rect(-84, -65, -60, 26), rect(-66, -20, 0, 48), rect(-20, -14, -20, 34), rect(64, 75, -20, 34)]); WP = prep(WOODS); cnt = 0
for _ in range(9000):                                                            # 승학산 자락
    x, z = R.u(-150, 172), R.u(-123, 48); q = Point(x, z); near = WP.contains(q)
    if KP.contains(q) or not (near or z < -16 - 10 * float(sstep(-70, -100, x))) or not free(x, z, 5.1 if near and z > -36 else 6.4 if z > -76 else 7.8): continue
    plant(x, z, R.u(6.5, 10.5), R.pick(["oldpine", "pine", "zelkova", "zelkova", "maple", "cherry", "oldpine"]), post=near and z > -40); cnt += 1
print("woods", cnt)
def bush(x, z, r, k, y=None): bush_mark(W, x, (GY(x, z) if y is None else y) - .03, z, r, k)
for x0, x1, z0, z1, hy in TIERS:                                                 # 잔디 단: 군데군데 낮은 꽃나무
    cx = 8.8 if x0 < 0 else 43.8
    for x in np.arange(x0 + 1.6, x1 - 1.2, 3.1):
        if abs(x - cx) > 4.2: bush(x + R.u(-.5, .5), z1 - 1.0, R.u(.38, .55), R.pick(["shrub", "shrub", "grass"]), hy(x, z1 - 1.0))
    for _ in range(70):
        x, z = R.u(x0 + .5, x1 - .5), R.u(z0 + .2, z1 - .5)
        if abs(x - cx) > 3.6: (wildflower if R.chance(.10) else tuft)(DT, x, hy(x, z), z, R, R.pick([H_("#8aa552"), H_("#77953f"), H_("#a3a052")]))
# 길가 담: 거리 사진 그대로, 정문 양옆으로 사괴석 담(어른 키보다 조금 높게)이 앞마당을 두르고 그 바깥에 낮은 나무가 있어요
for P_ in ([(-19.2, 68.3), (-9.0, 68.3), (-8.0, 67.0)], [(2.2, 67.0), (3.2, 68.3), (76.0, 68.3)]): tile_wall(W, P_, yf, 1.95, .44, body=E["sago"], step=2.0)
def gate_board(x0, x1, z):
    """정문 왼쪽 안내판: 붉은 기둥 사이 흰 판 셋, 위에 작은 기와지붕"""
    y = yf(x0, z); tile_wall(W, [(x0 - .3, z), (x1 + .3, z)], lambda x, z_: y, 2.45, .10, body=M("#6a3b30", "wood"), step=2.0, capw=.62); w = (x1 - x0) / 3
    for k in range(4): box(W, x0 + k * w - .11, x0 + k * w + .11, y - .3, y + 2.42, z - .12, z + .16, M("#7a2f28", "wood"))
    for k in range(3): box(W, x0 + k * w + .2, x0 + (k + 1) * w - .2, y + .75, y + 1.95, z + .04, z + .10, H_("#eef0ee"))
gate_board(-17.6, -11.2, 69.35)
for x in np.arange(-19, 75, 1.0):                                              # 앞마당 끝의 낮은 울타리 나무(정문 자리는 비워요)
    if not -8.4 < x < 2.4: bush_mark(W, x, yf(x, 69.0) - .02, min(69.2, RZ(x) - RW / 2 - SW - .5), .52, "shrub")
for x, z in [(x, 33.5 + .2) for x in (-12, -10, -7, -4.4, 16.4, 19, 21.5)] + [(x, 31.0) for x in (-9.0, -6.2, 16.8, 20.0)] + [(-12.8, z) for z in (26.0, 28.0)] + [(62.6, z) for z in (13.0 + 5, 19.6, 31.2)] + [(27.4, z) for z in (17.8, 26.2, 28.4)]: bush(x, z, R.u(.42, .6), R.pick(["shrub", "shrub", "grass"]))
for x, z in ((-46.6, -7.2), (-48.6, -6.6), (-56.6, -6.7), (-59.0, -6.8), (-50.6, -20.6), (-53.4, -20.6), (-45.4, -20.6), (-43.0, -20.6), (-56.0, -2.4), (-50.0, -4.4), (-47.6, -4.4), (-37.0, -4.4), (-34.6, -4.4), (-53.6, -36.9), (-43.4, -36.9)): bush(x, z, R.u(.42, .6), R.pick(["shrub", "shrub", "grass"]))
for z in np.arange(4.6, 47, 1.9):
    for s in (-1, 1):
        if abs(z - 38.6) > 1.8 or s < 0: x = PX + s * R.u(2.5, 3.1); (bush(x, z, R.u(.35, .6), R.pick(["shrub", "grass", "shrub"])) if R.chance(.7) and abs(x - PX - 3.4) > .9 else None)
for x0, z0, x1, z1, y in ((-13.9, 10.9, -13.9, 31.6, Y1), (-13, 31.7, 3, 31.7, Y1), (14.5, 31.7, 25.4, 31.7, Y1), (25.5, 11.2, 25.5, 20, Y1), (26.3, 24, 26.3, 32, Y1), (63.8, 17, 63.8, 24, Y1), (63.8, 28.6, 63.8, 40.6, Y1), (-13.8, 3, -13.8, -17.2, YW), (-13.8, -17.2, 25.4, -17.2, YW), (26.4, -7.0, 63.8, -7.0, YE), (63.8, -7.0, 63.8, 11, YE), (-63.8, -6.2, -63.8, -21, YM), (-62.2, -22, -62.2, -38.6, YD), (-62.2, -38.7, -35.6, -38.7, YD), (-22.2, -6.2, -22.2, -30, YM), (-19.2, 34, -19.2, 66, .8), (-13, 33.2, 3, 33.2, .77), (75.4, 42, 75.4, 66, .7)):
    L_ = math.hypot(x1 - x0, z1 - z0)
    for k in range(int(L_ / .9)):                                                 # 담 밑에 돋은 풀
        if R.chance(.62): t = R.u(0, 1); x, z = x0 + (x1 - x0) * t + R.u(-.18, .18), z0 + (z1 - z0) * t + R.u(-.18, .18); (wildflower if R.chance(.08) else tuft)(DT, x, GY(x, z), z, R, R.pick([H_("#8aa552"), H_("#77953f"), H_("#a3a052")]), *(() if R.chance(0) else ()))
for _ in range(900):
    x, z = R.u(-64, 77), R.u(-24, 57); q = Point(x, z)
    if not KP.contains(q): tuft(DT, x, N(x, z) if not rect(-74, 77, -60, 72).contains(q) else GY(x, z), z, R, R.pick([H_("#8aa552"), H_("#77953f"), H_("#a3a052"), H_("#8a7a4a")]), .3, 5)

# ════════════ 이웃: 전수교육관 · 동네 · 경기장 ════════════
def edu(x, z, w, d, h):
    """동쪽 이웃(무형문화재 전수교육관 자리): 밝은 돌벽과 나무 살, 한옥을 닮은 회색 지붕 테(겉모습은 어림)."""
    y = min(N(x + a * w / 2, z + b * d / 2) for a in (-1, 1) for b in (-1, 1)) - .1; q = Mesh(); fl = 3.1; n = int(round(h / fl)); WA, WD, GL = M("#d8d0c0", "ashlar"), M("#8a6a4c", "wood"), H_("#56636e")
    box(q, -w / 2, w / 2, -1.5, h, -d / 2, d / 2, WA, M("#8f948f", "plain")); box(q, -w / 2 - 1.1, w / 2 + 1.1, h, h + .5, -d / 2 - 1.1, d / 2 + 1.1, M("#4f565c", "plain")); box(q, -w / 2 - .7, w / 2 + .7, h + .5, h + 1.0, -d / 2 - .7, d / 2 + .7, M("#5f676c", "plain"))
    for F in (Face((-w / 2, d / 2), (w / 2, d / 2), (0, 1)), Face((-w / 2, -d / 2), (-w / 2, d / 2), (-1, 0)), Face((w / 2, -d / 2), (-w / 2, -d / 2), (0, -1))):
        m_ = max(2, int(F.w / 3.4))
        for k in range(m_):
            a, b = F.w * k / m_ + .35, F.w * (k + 1) / m_ - .35
            for f in range(n): F.rect(q, a, b, f * fl + .75 if f or k % 4 else .1, f * fl + 2.6, .03, GL); F.bar(q, a, b, f * fl + 2.6, f * fl + 2.72, .0, .10, WD); [F.bar(q, a + (b - a) * t - .03, a + (b - a) * t + .03, f * fl + .75, f * fl + 2.6, .02, .10, WD) for t in (.0, .25, .5, .75, 1.0)]
        for f in range(1, n): F.bar(q, 0, F.w, f * fl - .12, f * fl + .12, .0, .08, M("#b9ac98", "stone"))
    put(FAR, q, x, y, z, 0)
for e_ in (): edu(*e_)                                                        # 전수교육관 자리는 둘레 동네(make_town.py dohobu)가 지도의 건물로 세워요: 어림 상자는 경계에 벽 한 장만 남아 뺐어요
sign("전수교육관", Fr(92.8, 36.1, 90), 0, N(92, 36) + 5.6, 11.12, 4.2, .7, bg="#5a4636", fg="#f7efe0", edge="#5a4636")
BLK = []; COLS = ["c9b79a", "b5775c", "d9d2c3", "a9604a", "c4c0b5", "e0d6c4", "9fa6a8", "b98f6f", "d3c39f"]
BK = unary_union([KEEP.buffer(.5), WOODS, rect(74, 114, 4, 72)]); BP = prep(BK); placed = []
def block(cx, cz, w, d, h, deg, ty=None):
    c_ = Fr(cx, cz, deg); q = [N(*c_(a, b)) if LIM.contains(Point(*c_(a, b))) else HW(*c_(a, b)) for a in (-w / 2, w / 2) for b in (-d / 2, d / 2)]; y0 = min(q) - .3; BLK.append([round(cx, 1), round(cz, 1), round(w, 1), round(d, 1), round(h + max(q) - y0, 1), ty if ty is not None else (2 if h > 7 or R.chance(.4) else 4), R.i(99), R.pick(COLS), round(-deg, 1), round(y0, 2)])
def HF(x, z):
    """먼 산: 승학산(북서), 문학산과 이어진 봉우리(남), 선학동 쪽 산(남동), 멀리 청량산·소래산."""
    g_ = lambda cx, cz, h, sx, sz: h * math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
    return max(-.6, g_(-300, -470, 112, 330, 230) + g_(-20, -330, 62, 240, 170) + g_(-900, 900, 200, 460, 330) + g_(-380, 960, 118, 300, 290) + g_(120, 1080, 140, 330, 300) + g_(640, 1290, 150, 420, 300) + g_(-2400, 2700, 150, 700, 600) + g_(4300, 900, 250, 900, 900) + g_(-2300, -2300, 95, 700, 500) + g_(2600, -2500, 170, 900, 700) - .6)
def HW(x, z):
    cx, cz = min(max(x, GX0 + 6), GX1 - 6), min(max(z, GZ0 + 6), GZ1 - 6); d = math.hypot(x - cx, z - cz); w = 1 - float(sstep(0, 200, d)); return N(cx, cz) * w + HF(x, z) * (1 - w)
FL = Fr(0, 0, 2)
for i in range(-14, 16):
    for j in range(-6, 12):
        x, z = i * 15.0 + R.u(-1.5, 1.5), j * 14.0 + R.u(-1.5, 1.5); w, d = R.u(9.5, 13), R.u(8, 11); r = Fr(x, z, 2).rect(-w / 2 - .8, w / 2 + .8, -d / 2 - .8, d / 2 + .8)
        if not LIM.buffer(-3).contains(r) or BP.intersects(r) or (z < 4 and x > -100) or z < -20 or R.chance(.06): continue
        block(x, z, w, d, R.pick([3.6, 6.6, 6.6, 9.6] if z > 100 else [6.6, 6.6, 9.6, 12.6]), 2 + R.pick([0, 0, 0, 90])); placed.append(r)
for _ in range(90):
    x, z = R.u(-150, 170), R.u(4, 142); q = Point(x, z)
    if BP.contains(q) or KP.contains(q) or any(r.intersects(q.buffer(1.6)) for r in placed) or not free(x, z, 7): continue
    plant(x, z, R.u(4.6, 7), R.pick(["zelkova", "maple", "cherry", "plane"]), post=False)
# 문학경기장: 흰 막 지붕과 돛대(남동쪽)
SX, SZ = 300.0, 465.0
def stadium(m):
    n = 48; an = [2 * math.pi * k / n for k in range(n + 1)]; WT, WT2 = M("#f1f2ef", "plain"), M("#dfe3e2", "plain"); CO = M("#b9bcb8", "plain"); E3 = lambda a, rx, rz, y: V(SX + rx * math.cos(a), y, SZ + rz * math.sin(a))
    for k in range(n):
        a, b = an[k], an[k + 1]; up = 8.0 if k % 2 == 0 else 0.0; dn = 8.0 - up
        m.quad(E3(a, 128, 106, -1), E3(b, 128, 106, -1), E3(b, 142, 119, 20), E3(a, 142, 119, 20), CO); m.quad(E3(a, 128, 106, 9), E3(b, 128, 106, 9), E3(b, 142, 119, 9.8), E3(a, 142, 119, 9.8), M("#8f969a", "plain"))
        m.quad(E3(a, 150, 127, 24 + up * .5), E3(b, 150, 127, 24 + dn * .5), E3(b, 92, 68, 34 + dn), E3(a, 92, 68, 34 + up), WT if k % 2 else WT2); m.quad(E3(b, 150, 127, 23.6 + dn * .5), E3(a, 150, 127, 23.6 + up * .5), E3(a, 92, 68, 33.6 + up), E3(b, 92, 68, 33.6 + dn), WT2)
        m.quad(E3(b, 126, 104, 18), E3(a, 126, 104, 18), E3(a, 84, 60, 1), E3(b, 84, 60, 1), M("#7f9db5" if k % 6 < 3 else "#9fb4c2", "plain"))
        if k % 2 == 0: t = E3(a, 140, 117, 52); m.beam(E3(a, 146, 123, 0), t, 1.3, 1.3, WT); [m.beam(t, E3(a + d_, rx, rz, y_), .28, .28, WT) for d_, rx, rz, y_ in ((0, 92, 68, 42), (0, 166, 143, 1))]
    m.quad(E3(math.pi * .75, 92, 74, .3), E3(math.pi * .25, 92, 74, .3), E3(-math.pi * .25, 92, 74, .3), E3(-math.pi * .75, 92, 74, .3), M("#6f9a48", "turf"))
stadium(FAR)
for a_, b_h in ((0, 34), (9, 26)): FAR.beam(V(-900 + a_, HF(-900, 900) - 2, 900), V(-900 + a_, HF(-900, 900) + b_h, 900), 1.0, 1.0, M("#c9cdcf", "plain"))                                                        # 문학산 꼭대기의 통신탑
for k in range(6): a = -.5 + k * 1.05; x, z = 560 + 96 * math.cos(a), 300 + 96 * math.sin(a); FAR.beam(V(x, 0, z), V(x, 44, z), 1.4, 1.4, M("#d9dcdb", "plain")); FAR.box((x, 44, z), (11, 7, 2.0), M("#e6e8e6", "plain"), yaw=-a + math.pi / 2)                  # 야구장 조명탑
def ballpark(cx, cz):
    """야구장 바깥: 위로 벌어지는 관중석 밑동에 세로 기둥과 층마다 트인 복도, 유리 출입구, 흰 처마"""
    q = lambda t, r_, y: V(cx + r_ * math.cos(t), y, cz + r_ * math.sin(t)); n = 56; an = [2 * math.pi * k / n for k in range(n + 1)]; rr = lambda y: 78 + 12 * y / 22; W1, W2, DK, GL_, CO_ = M("#e4e5e1", "plain"), M("#c9ccc9", "plain"), M("#33404a", "plain"), M("#4f7186", "plain"), M("#a9b0b2", "plain")
    for k in range(n):
        a, b = an[k], an[k + 1]
        for y0, y1, c, d in ((0, .8, CO_, 0), (.8, 4.6, GL_ if k % 7 in (2, 3, 4) else W2, -.5), (4.6, 6.0, W1, .3), (6.0, 9.4, DK, -1.8), (9.4, 10.8, W1, .3), (10.8, 14.4, DK, -1.8), (14.4, 16.2, W1, .3), (16.2, 21.0, CO_ if k % 2 else W2, 0), (21.0, 22.4, W1, .7)):
            FAR.quad(q(a, rr(y0) + d, y0), q(b, rr(y0) + d, y0), q(b, rr(y1) + d, y1), q(a, rr(y1) + d, y1), c)
        for y, c in ((4.6, CO_), (9.4, CO_), (14.4, CO_)): FAR.quad(q(a, rr(y) - 1.9, y), q(b, rr(y) - 1.9, y), q(b, rr(y) + .3, y), q(a, rr(y) + .3, y), c); FAR.quad(q(b, rr(y) - 1.9, y), q(a, rr(y) - 1.9, y), q(a, rr(y) + .3, y), q(b, rr(y) + .3, y), c)
        FAR.beam(q(a, rr(0) + .5, 0), q(a, rr(21) + .5, 21), .7, .9, W1)
        if k % 7 in (2, 3, 4): FAR.beam(q((a + b) / 2, rr(2) - .1, .8), q((a + b) / 2, rr(4.6) - .1, 4.6), .16, .2, W1)
        if k % 7 == 2: FAR.quad(q(a, rr(5) + .2, 5.0), q(an[(k + 3) % n] if k + 3 <= n else a, rr(5) + .2, 5.0), q(an[(k + 3) % n] if k + 3 <= n else a, rr(5) + 5.0, 4.7), q(a, rr(5) + 5.0, 4.7), M("#c8452f", "plain")); FAR.quad(q(an[(k + 3) % n] if k + 3 <= n else a, rr(5) + .2, 4.9), q(a, rr(5) + .2, 4.9), q(a, rr(5) + 5.0, 4.6), q(an[(k + 3) % n] if k + 3 <= n else a, rr(5) + 5.0, 4.6), M("#a83826", "plain"))
        FAR.quad(q(b, 90.6, 22.4), q(a, 90.6, 22.4), q(a, 56, 3), q(b, 56, 3), M("#5f7f9a" if k % 8 < 4 else "#7d9ab0", "plain"))
    for a in (math.pi, math.pi * 1.25, math.pi * .75): SIGNS.append({"t": "야구장", "s": "", "at": [round(cx + (rr(18.6) + 1.2) * math.cos(a), 2), 18.6, round(cz + (rr(18.6) + 1.2) * math.sin(a), 2)], "yaw": round(math.pi / 2 - a, 4), "w": 15.0, "h": 3.6, "bg": "#1f4f86", "fg": "#ffffff", "edge": "#1f4f86"})
ballpark(560, 300)
# 먼 땅
def far_c(x, z):
    h = HW(x, z); t = soft_t(x * .2, z * .2, .5); f = mix(H_("#47633a"), H_("#66803f"), float(np.clip(soft_t(x * .06, z * .06, 1.0) * .7 + soft_t(x * .3, z * .3, 1.0) * .4, 0, 1))); p = mix(H_("#9a968a"), H_("#a5a28f"), t); return mix(p, f, float(sstep(10, 26, h)))
xs_ = sorted(set([float(round(a, 1)) for a in list(np.arange(-4600, -560, 170)) + list(np.arange(-560, -210, 25)) + list(np.arange(-210, 220, 15)) + list(np.arange(220, 861, 32)) + list(np.arange(860, 5200, 170))] + [LIM.bounds[0], LIM.bounds[2]])); zs_ = sorted(set([float(round(a, 1)) for a in list(np.arange(-4200, -700, 170)) + list(np.arange(-700, -320, 38)) + list(np.arange(-320, -126, 15)) + list(np.arange(-126, 460, 48)) + list(np.arange(460, 1401, 27)) + list(np.arange(1400, 4400, 170))] + [LIM.bounds[1], LIM.bounds[3]])); gv = {}
b_ = LIM.bounds; hs_ = lambda x, z, q=0: (math.sin(x * 12.9898 + z * 78.233 + q) * 43758.5453) % 1.0
def fv(x, z):
    """먼 땅의 꼭짓점. 산은 나무 우듬지처럼 울퉁불퉁하게, 색도 조금씩 다르게."""
    if (x, z) not in gv:
        h = HW(x, z); d = max(b_[0] - x, x - b_[2], b_[1] - z, z - b_[3], 0.0); k = float(sstep(14, 26, h)) * float(sstep(0, 26, d)); c = far_c(x, z); t = hs_(x, z)
        gv[(x, z)] = len(FAR.p); FAR.p.append(V(x, h - .03 + k * (1.5 + 6.5 * hs_(x, z, 5.1)), z)); FAR.c.append(mix(mix(c, H_("#2f4a26"), .55 * k * t), H_("#86a04e"), .32 * k * max(0.0, hs_(x, z, 2.3) - .4)))
    return gv[(x, z)]
for a, b in zip(xs_, xs_[1:]):
    for c, d in zip(zs_, zs_[1:]):
        if a >= b_[0] and b <= b_[2] and c >= b_[1] and d <= b_[3]: continue
        q = [fv(a, c), fv(a, d), fv(b, d), fv(b, c)]; FAR.i += [q[0], q[1], q[2], q[0], q[2], q[3]]
for x0, x1, s in ((-1200, -156, 1), (176, 1200, 1)):                                                    # 큰길이 멀리 이어져요
    P = [(x, RZ(x) if -345 < x < 279 else (78 - (x + 345) * -.02 if x < 0 else 81 - (x - 279) * .06)) for x in np.linspace(x0, x1, 14)]
    for (a, za), (b, zb) in zip(P, P[1:]): FAR.quad(V(a, HW(a, za) + .10, za - RW / 2), V(a, HW(a, za) + .10, za + RW / 2), V(b, HW(b, zb) + .10, zb + RW / 2), V(b, HW(b, zb) + .10, zb - RW / 2), E["asph"])
for i in range(-40, 48):
    for j in range(-44, 46):
        x, z = i * 18.0 + R.u(-2, 2), j * 17.5 + R.u(-2, 2)
        if -170 < x < 190 and -182 < z < 160: continue
        h = HW(x, z); d = math.hypot(x - 10, z - 20)
        if h > 15 or d > 780 or i % 5 == 0 or j % 6 == 0 or R.chance(.12) or math.hypot((x - SX) / 185, (z - SZ) / 165) < 1 or math.hypot(x - 560, z - 300) < 125 or abs(z - (RZ(x) if -345 < x < 279 else 80)) < 24: continue
        ty, hh = (0, R.pick([32.0, 42.0, 50.0])) if (R.chance(.10) and d > 330 and (z < -60 or x > 380)) else (R.pick([2, 4, 4]), R.pick([6.6, 9.6, 9.6, 12.6])); w, dd_ = (34, 12) if ty == 0 else (R.u(9, 15), R.u(9, 13)); BLK.append([round(x, 1), round(z, 1), round(w, 1), round(dd_, 1), hh, ty, R.i(99), R.pick(COLS), -2, round(h - .5, 1)])
GROVES = []
for _ in range(620):
    a, d = R.u(0, 6.283), R.u(210, 1250); x, z = d * math.cos(a), d * math.sin(a)
    if HW(x, z) > 14: r = R.u(12, 26); GROVES.append([round(x, 1), round(z, 1), round(r, 1), round(HW(x, z) + R.u(3, 7), 1), round(r * .85, 1)])

# ════════════ 사람 ════════════
O_ = Fr(0, 0)
for x, z, y, a in ((-.6, 61.6, None, 3.1), (.6, 62.3, None, 2.8), (-5.6, 65.6, None, .4), (10.4, 62.4, None, .3), (39.0, 57.4, None, 3.0), (40.0, 57.9, None, 3.3), (47.6, 58.6, None, 2.8), (-7.0, 52.6, None, 3.1), (-2.6, 51.4, None, 3.6), (2.6, 48.2, None, 3.1), (-14.2, 45.2, None, 3.1), (65.0, 49.6, None, 2.2), (65.6, 54.0, None, 1.6), (72.2, 59.2, None, -1.9),
                   (5.6, 26.0, None, 2.9), (4.8, 26.6, None, 2.4), (12.6, 21.8, None, 1.4), (14.0, 22.6, None, 2.5), (22.6, 22.8, None, -2.7), (-2.6, 22.6, None, -1.2), (2.2, 15.6, None, 3.0), (6.0, -1.6, None, 3.0), (12.2, .6, None, 3.3),
                   (36.4, 27.6, None, 3.2), (39.2, 26.6, None, 3.6), (50.4, 22.4, None, 2.2), (52.0, 23.2, None, 2.7), (46.8, 9.6, None, 3.0), (39.0, 9.8, None, 3.2), (52.0, 38.8, None, 1.9), (35.4, 38.6, None, .6),
                   (PX + 2.6, 55.8, None, 2.8), (PX + 3.5, 56.3, None, 3.3), (PX - 3.0, 50.6, None, 1.2), (-46.6, 1.4 + 3.0, None, 2.6), (-47.8, -17.0, None, .2), (-54.0, -17.4, None, .8), (-44.6, -19.4, None, .3), (-52.2, -25.0, None, 3.0), (-43.4, -24.6, None, 3.2), (-30.0, -16.0, None, 1.6)):
    person(O_, x, z, y, a)
for x, z, a, k in ((-52.8, -23.4, math.pi, 1.0), (-44.0, -17.4, 1.2, .96)): scholar(IN, O_, x, z, None, a, "front", k)                                     # 마당을 거니는 유생
scholar(IN, O_, -56.6, -18.2, None, 1.4, "book", .95); scholar(IN, O_, -40.7, -18.6, None, -1.4, "book", .97, col=WHITE_)
soldier(IN, O_, 38.2, 51.4, YA, 0.0); soldier(IN, O_, 47.6, 51.4, YA, 0.0); soldier(IN, O_, 40.2, 36.5, YA, 0.0); soldier(IN, O_, 47.4, 36.5, YA, 0.0); soldier(IN, O_, 3.0, 36.9, yf(3, 36.9), 0.0); soldier(IN, O_, 52.4, 18.6, Y1, .6, "down")
walk = []
for x, z, x1, z1 in ((-56, RZ(-56) - RW / 2 - 1.7, 70, RZ(70) - RW / 2 - 1.7), (60, RZ(60) - RW / 2 - 2.9, -38, RZ(-38) - RW / 2 - 2.9), (-3.0, 67.0, -3.0, 56.6), (29.0, 62.4, 58.0, 62.4), (PX - .7, 65.0, PX - .7, 6.4), (PX + .7, 8.0, PX + .7, 42.0), (8.0, 14.0, 8.0, 28.6), (44.6, 18.6, 44.6, 40.8), (30.0, 10.5, 58.0, 10.5), (-55.6, -16.0, -45.0, -16.0), (-10, 54.8, 18, 54.8), (50.4, 26.6, 61.4, 26.6)): d = math.hypot(x1 - x, z1 - z); walk.append((x, z, -math.atan2(z1 - z, x1 - x), d))
_n = len(PARTS); add_walkers(PARTS, walk, R, y=0.0, ground=True)
for k in range(_n, len(PARTS)): p = PARTS[k]; g0 = GY(*[walk[int(p[0].replace("walker", "").split("l")[0].split("a")[0])][q] for q in (0, 1)]); PARTS[k] = (p[0], p[1], p[2], (p[3][0], p[3][1] + g0, p[3][2]), *p[4:])

# ════════════ 걸을 수 있는 곳 · 기억 조각 자리 ════════════
WALK = unary_union([band(-RW / 2 - SW, -RW / 2 - .25, -58, 75.5), FRONT.difference(rect(-19.6, 76, 68.3, 73)), rect(-6.4, .4, 66, 73), road(LINK, 2.4), rect(PX - 1.75, PX + 1.75, 2.0, 71.5), rect(PX - 6.4, PX + 6.8, 48.8, 57.3), rect(-46.8, -38.6, -.9, 3.2), rect(-46.4, -38.9, 2.0, 6.6),      # 외삼문 앞 계단은 문 너비 그대로 걸을 수 있어야 양옆 문으로 드나들어요
                    rect(-14.0, 64.0, 30, 34), rect(25.9, 64.0, 32, 41), rect(27, 58.8, 40, 52.4), rect(38.4, 47.4, 52, 56), rect(-14.0, 25.6, 10.6, 32), rect(26.2, 64.0, 16.4, 33), rect(25, 27, 20.8, 23.2), rect(6.4, 11.2, 3, 11), rect(41.8, 45.8, 11, 17), rect(-14.0, 25.6, -17.3, 3.5), rect(26.2, 64.0, -7.1, 11.3),
                    rect(-55.8, -31.4, -5.2, .6), rect(-63.8, -31.4, -5.1, -2.2), rect(-43.55, -41.05, -11, -2), rect(-63.9, -31.0, -21.6, -5.9), rect(-35.05, -22.1, -21.6, -5.9), rect(-34.6, -22.1, -30.0, -21), rect(-49.9, -46.5, -22, -18), rect(-62.3, -35.5, -38.8, -21.9)]).buffer(.05)
WALK = max(_pieces(WALK), key=lambda q: q.area).simplify(.2)
for ring in [WALK.exterior] + [r for r in WALK.interiors if Polygon(r).area > 1]:
    c = [(round(a, 2), round(b, 2)) for a, b in ring.coords]; FENCES += [[*a, *b, -30.0, 70.0] for a, b in zip(c, c[1:])]
def at(x, z, y=None): return sp(x, GY(x, z) if y is None else y, z)
SPOTS.update({"start": at(-3.0, 72.6), "front": at(5.0, 45.0), "gate": at(42.9, 45.4, YA + .3), "h-start": at(PX + .4, 64.4), "h-hong": at(PX, 53.0),
              "d-amun": at(47.0, 56.0), "d-why": at(46.5, 39.0), "d-hwado": at(1.0, 58.5), "d-yuk": at(47.4, 27.0), "d-dong": at(49.0, 9.0), "d-gaek": at(13.5, 1.8), "d-real": at(-16.6, 47.0),
              "h-hama": at(PX - 2.5, 56.0), "h-sal": at(PX + .6, 50.4), "h-gate": at(-40.2, 1.8), "h-myeong": at(-46.8, -14.4), "h-jae": at(-58.0, -15.4), "h-dae": at(-44.3, -25.8)})
NIGHT = {"glow": {k: v for k, v in GLOW.items() if v}, "warm": WARM, "spots": [{"at": sp(42.9, .4, 58.5), "to": sp(42.9, YA + 5, 45), "color": "#ffdca8", "power": 1.0}, {"at": sp(8.8, Y1 + .3, 14), "to": sp(8.8, YW + 4, -5), "color": "#ffd9a0", "power": .9}, {"at": sp(43.8, YE + .2, 11), "to": sp(43.8, YE + 3.5, 3), "color": "#ffd9a0", "power": .8}, {"at": sp(-48.2, YD + .2, -22.4), "to": sp(-48.2, YD + 4, -31), "color": "#ffd9a0", "power": .8}]}
for F, v, y, us in ((GKC, 2.6, YW + 3.9, (-3.3, 0, 3.3)), (DHN, 2.6, YE + 3.4, (-6.7, -1.35, 1.35, 6.7)), (MR, -1.7, YM + 3.2, (-4.8, 0, 4.8)), (DS, .2, YD + 3.3, (-3.2, 0, 3.2))): NIGHT["warm"] += [sp(*(lambda p: (p[0], y, p[1]))(F(u, v))) for u in us]
extras = {"spots": SPOTS, "water": -60.0, "minWalkY": -3.0, "cell": .5, "twoDeck": [[round(float(a), 2) for a in t] for t in TWODECK], "fences": FENCES, "ground": False, "backdrop": "none", "camCollide": True, "camMax": 16.0, "signs": SIGNS, "night": NIGHT, "blocks": BLK, "fogAt": [420, 3800]}

def save_all(out):
    groups = [(W, "dohobu-walk", "1", 110.0), (B, "dohobu-hall", "1", 110.0), (IN, "dohobu-walkin", "1", 110.0), (DT, "dohobu-nowalk-detail", "0", 110.0), (FAR, "dohobu-nowalk-far", "0", 2400.0)]
    bake = {n: b for _, n, b, _ in groups}; p0 = glbkit._pack
    def tuned(mesh, name):
        os.environ["GLB_BAKE"] = "0" if os.environ.get("DH_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); os.environ["GLB_AO_POINTS"] = "500000"; return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, t) for m, n, _, t in groups if len(m.i)], out, "dohobu-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "dohobu-movers.glb"), "dohobu movers", extras)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dohobu.glb"
    for n_, m_ in (("walk", W), ("hall", B), ("in", IN), ("detail", DT), ("far", FAR)): print("tris", n_, len(m_.i) // 3)
    save_all(out); print("crowd", CROWD); print("walks", [[round(float(q), 2) for q in w_] for w_ in walk]); print("spots", SPOTS); print("blocks", len(BLK), "fences", len(FENCES), "signs", len(SIGNS))
