"""답동성당 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-19)

우현로 길가에서 2023년에 새로 꾸민 계단식 광장(답동 관광지 광장)을 올라 성당 앞 화강석 계단과 성당 안까지 걸어요.
자료:
  - 성당 본체: tools/dapdong_cathedral.py (위키미디어 공용 사진 1~12, 2006년 실측 도면 사진, OSM 윤곽)
  - 땅 높이·길·둘레 건물: tools/data/harbor_osm.json (OpenStreetMap 기여자, ODbL), tools/data/harbor_dsm.npz (Copernicus GLO-30 DSM)
  - 광장: 인천관광공사·가톨릭평화신문 사진(2023~2024) — 우현로에서 흰 옹벽 세 단, 가운데 벽돌 계단, 북쪽 경사로,
    지하 주차장 들머리(벽돌 덩이 + 흰 기둥), 위 광장 가운데 잔디, 남쪽 길의 십자가의 길 14처 벽돌 기둥과 돌기둥,
    성당 앞 화강석 계단 양옆 소나무 화단과 흰 성상, 북쪽 주차장·교구청, 남동쪽 옛 주교관(역사관)
  - 광장 칸 높이·폭은 사진과 높이 자료로 어림했어요(설계 도면은 못 찾았어요).
좌표(성당 기준, 미터): x = u = 성당 정면(서쪽 벽 바깥면)에서 제단 쪽(동남동)으로, z = v = 정면에서 볼 때 오른쪽(남남서), y = 위.
  y = 0 은 성당 문 앞 화강석 단. 차이나타운 장면 좌표로는 원점 (1031.6, 486.8), u 축 (0.9933, 0.1155), 높이 +14.0 m.
먼 풍경은 차이나타운 장면의 harbor.glb 를 이 좌표로 돌려 놓고 이 장면 자리만 잘라서 써요(world.js harborAt / harborCut).
묶음: walk(바깥, 그늘 굽기) · church(성당 바깥) · in(성당 안, 지붕 없이 굽기) · nowalk-ceil(천장, 굽지 않음) · nowalk-detail(나무·등)
사용: python -B tools/make_walk_dapdong.py assets/walk/dapdong.glb   (움직이는 조각은 같은 폴더의 dapdong-movers.glb)
"""
import os, sys, math, json
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box as sbox
from shapely.ops import unary_union, triangulate
from shapely.prepared import prep
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, save_tile_groups
from figures import standing_person, seated_person, sphere, lathe, ellipsoid, flat, SKIN, HAIR
from walkkit import Rand, shade, tint, add_walkers, place, tree, crowd_person, car, shop_building, soft_t, bench
import dapdong_cathedral as DC
import dapdong_glass as DG

H = hexcol
R = Rand(1897)
W, CH, IN, CE, DT, WA = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(), Mesh()       # 바깥 · 성당 바깥 · 성당 안 · 천장 · 잔손질(나무·등)
PARTS, SIGNS = [], []
GLOW = {"lamp": [], "red": [], "ball": []}
WARM = []

# ── 높이 자료 ────────────────────────────────────────────────────────────────
D = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8"))
_Z = np.load(os.path.join(HERE, "data", "harbor_dsm.npz")); _DSM = _Z["h2"].astype(float) / 2 - 6.0
def _gridval(A, x, z):
    u = ((126.618 + np.asarray(x, float) / 88330) - float(_Z["lon0"])) * 3600 - .5; v = (float(_Z["lat0"]) - (37.4755 - np.asarray(z, float) / 110980)) * 3600 - .5
    u = np.clip(u, 0, A.shape[1] - 1.001); v = np.clip(v, 0, A.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); u = u - i; v = v - j
    return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
def _filt(A, r, f):
    P = np.pad(A, r, mode="edge"); return f([P[r + a:r + a + A.shape[0], r + b:r + b + A.shape[1]] for a in range(-r, r + 1) for b in range(-r, r + 1)])
_GND = _filt(_filt(_DSM, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))      # make_harbor_view.py 와 같은 땅(먼 풍경과 가장자리가 맞아요)
ORG = np.array([1031.6, 486.8]); AX = np.array([0.9933, 0.1155]); AX /= np.linalg.norm(AX); BX = np.array([-AX[1], AX[0]]); Y0 = 14.0
def to_global(u, v): p = ORG + u * AX + v * BX; return float(p[0]), float(p[1])
def to_local(x, z): d = np.array([x, z]) - ORG; return float(d @ AX), float(d @ BX)
def gnd(u, v): return float(_gridval(_GND, *to_global(u, v))) - Y0                     # 먼 풍경 땅 높이(이 장면 좌표)
HARBOR_AT = [*(-np.array([ORG @ AX, ORG @ BX])).tolist(), math.atan2(AX[1], AX[0])]     # three.js: 위치(x, z) + rotation.y

# ── 우현로(길 좌표): e = 길 가운데에서 동쪽(광장 쪽)으로, s = 길을 따라 남쪽으로 ─────────────
Q0 = np.array([-125.4, 0.0]); DS = np.array([-0.3432, 0.9393]); NE = np.array([0.9393, 0.3432])
def es2uv(e, s): p = Q0 + e * NE + s * DS; return float(p[0]), float(p[1])
def uv2es(u, v): d = np.array([u, v]) - Q0; return float(d @ NE), float(d @ DS)
_ss = np.linspace(-95, 35, 27); _ry = np.array([gnd(*es2uv(0, s)) for s in _ss]); _fit = np.polyfit(_ss, _ry, 1)
def ry(s): return float(np.polyval(_fit, s))                                                # 길 높이(곧은 비탈)
S_N, S_S = -92.0, 24.0                                                                      # 길을 만드는 범위(s)
E_W = -28.0                                                                                 # 길 서쪽 가게 줄 뒤 끝(e)
V_N, V_S, U_E = -82.0, 21.5, 64.0                                                           # 잘라 내는 자리: 북·남 끝(v), 동쪽 끝(u)
def e_line_u(e, v):
    """길과 나란한 줄 e 위에서 v 자리의 u."""
    s = (v - Q0[1] - e * NE[1]) / DS[1]; return float(Q0[0] + e * NE[0] + s * DS[0])
def _west_u(v): return e_line_u(E_W, v)
CUT_Q = [(_west_u(V_N), V_N), (U_E, V_N), (U_E, V_S), (_west_u(V_S), V_S)]                # 먼 풍경에서 지우는 네모(볼록 사각형)
CUT_P = Polygon(CUT_Q)
DROP_Q = [tuple(round(c, 2) for c in q) for q in list(CUT_P.buffer(-1.5, join_style=2).exterior.coords)[:-1]]   # 먼 풍경 건물을 통째로 빼는 자리(가장자리에 살짝 걸친 건 남겨요)

C = {k: H(v) for k, v in dict(
    asph="#4d4f52", asph2="#56585c", lane="#e9e8e2", ylane="#d9a93a", curb="#a9a497", walkb="#8f8a84", walkr="#7a5236", walkr2="#61402b",
    slab="#b8b3a8", slab2="#c4b8a6", slab3="#a9a497", gran="#c9cdc3", gran2="#a7aaa2", gran3="#8a8d88", conc="#dcd9d1", conc2="#cfccc4",
    wcon="#b0b4ac", wcon2="#adb1a9", lawn="#6e8f4a", lawn2="#557a3c", soil="#7f6d60", soil2="#615046", hedge="#3f6a34", hedge2="#2f5a2c",
    brick="#9a5440", brick2="#8e4a36", brick3="#a65f48", brickd="#6e3426", glass="#7fa6b8", glassd="#3f5664", steel="#9aa0a4", steel2="#6d7378",
    iron="#2b2e31", bronze="#5a4a32", bronze2="#7a6440", corten="#8a4a2a", corten2="#a35a30", white="#f2efe8", marble="#eeebe3", marble2="#dcd8cf",
    wood="#8a6a58", wood2="#6b4f35", led="#fff3c8", paint="#e8e3d6", roofg="#5f7f5a", roofr="#9a3b2e", tile="#b8b0a2",
).items()}


# ── 기본 도우미 ───────────────────────────────────────────────────────────────
def V3(u, y, v): return np.array([u, y, v], float)


def box(m, u0, u1, y0, y1, v0, v1, col, top=None):
    u0, u1 = min(u0, u1), max(u0, u1); v0, v1 = min(v0, v1), max(v0, v1)
    if u1 - u0 < 1e-4 or v1 - v0 < 1e-4 or y1 - y0 < 1e-4: return
    m.box(((u0 + u1) / 2, y0, (v0 + v1) / 2), (u1 - u0, y1 - y0, v1 - v0), col, top=top)


class Fr:
    """돌린 네모 틀: 원점 o(u, v), a = 앞(달리는 쪽) 단위 벡터, b = 옆. p(x, y, z) → 장면 점 (x 는 a 쪽, z 는 b 쪽)."""
    def __init__(self, o, a):
        self.o = np.asarray(o, float); a = np.asarray(a, float); self.a = a / np.linalg.norm(a); self.b = np.array([-self.a[1], self.a[0]])
    def p(self, x, y, z): q = self.o + self.a * x + self.b * z; return V3(q[0], y, q[1])
    def uv(self, x, z): q = self.o + self.a * x + self.b * z; return float(q[0]), float(q[1])
    def yaw(self): return math.atan2(-self.a[1], self.a[0])                  # place(): 로컬 +x 가 a 쪽
    def box(self, m, x0, x1, y0, y1, z0, z1, col, top=None):
        x0, x1 = min(x0, x1), max(x0, x1); z0, z1 = min(z0, z1), max(z0, z1)
        if x1 - x0 < 1e-4 or z1 - z0 < 1e-4 or y1 - y0 < 1e-4: return
        c = self.uv((x0 + x1) / 2, (z0 + z1) / 2); m.box((c[0], y0, c[1]), (x1 - x0, y1 - y0, z1 - z0), col, yaw=self.yaw(), top=top)


SF = Fr(Q0, NE)              # 길 틀: x = e(동쪽), z = s(길을 따라 남쪽) — Fr 의 옆 벡터가 바로 DS 예요


def _pieces(g):
    if g.is_empty: return []
    if g.geom_type == "Polygon": return [g]
    return [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]


def _tris(poly):
    """작은 다각형을 삼각형으로 (볼록하면 부채꼴, 아니면 들로네 + 안쪽만)."""
    ext = list(poly.exterior.coords)[:-1]
    if len(ext) < 3: return []
    if poly.convex_hull.area - poly.area < 1e-6 and not poly.interiors:
        return [(ext[0], ext[k], ext[k + 1]) for k in range(1, len(ext) - 1)]
    out = []
    for t in triangulate(poly):
        if poly.contains(t.representative_point()) and t.area > 1e-6: out.append(list(t.exterior.coords)[:3])
    return out


def surface(m, poly, hf, cf, step=2.0, origin=(0.0, 0.0)):
    """바닥면: 다각형을 step m 칸으로 잘라 꼭짓점마다 높이 hf(u, v)·색 cf(u, v) (위를 보게)."""
    if poly.is_empty: return
    x0, z0, x1, z1 = poly.bounds; ox, oz = origin
    i0, i1 = int(math.floor((x0 - ox) / step)), int(math.ceil((x1 - ox) / step)); j0, j1 = int(math.floor((z0 - oz) / step)), int(math.ceil((z1 - oz) / step))
    PP = prep(poly)
    for i in range(i0, i1):
        for j in range(j0, j1):
            cell = sbox(ox + i * step, oz + j * step, ox + (i + 1) * step, oz + (j + 1) * step)
            if PP.contains(cell): pcs = [cell]
            elif PP.intersects(cell): pcs = _pieces(cell.intersection(poly))
            else: continue
            for pc in pcs:
                for t in _tris(pc):
                    P = [V3(a[0], hf(a[0], a[1]), a[1]) for a in t]
                    if np.cross(P[1] - P[0], P[2] - P[0])[1] < 0: P = [P[0], P[2], P[1]]
                    n = len(m.p); m.p += P; m.c += [cf(q[0], q[2]) for q in P]; m.i += [n, n + 1, n + 2]


def ring_pts(poly, seg=2.0):
    """다각형(여러 조각·구멍 포함) 둘레를 seg m 이하 마디로 — 고리마다 한 목록."""
    rings = []
    for pc in _pieces(poly):
        for rg in [pc.exterior] + list(pc.interiors):
            c = list(rg.coords); out = []
            for a, b in zip(c[:-1], c[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(math.ceil(L / seg)))
                for k in range(n): out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
            if len(out) > 2: rings.append(out)
    return rings


def skirt(m, poly, hf, col, low, open_=None, seg=2.0, col2=None):
    """다각형 가장자리에서 아래로 내려가는 벽(옹벽): hf(가장자리 높이) → low(u, v). open_ 안의 마디는 건너뛰어요(계단 자리)."""
    OP = prep(open_) if open_ is not None and not open_.is_empty else None
    for pts in ring_pts(poly, seg):
        pts = pts + [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if OP is not None and OP.contains(mid): continue
            ya, yb = hf(*a), hf(*b); la, lb = min(low(*a), ya - .05), min(low(*b), yb - .05)
            c = col if col2 is None else mix(col, col2, soft_t(mid.x, mid.y, .5))
            m.quad(V3(a[0], ya, a[1]), V3(b[0], yb, b[1]), V3(b[0], lb, b[1]), V3(a[0], la, a[1]), c)


def edge_run(pts, seg=1.5):
    """꺾은선 → seg 이하 마디로."""
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(math.ceil(L / seg)))
        for k in range(n): out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    out.append(tuple(pts[-1])); return out


def coping(m, pts, hf, col, w=0.32, h=0.12, out=0.04):
    """옹벽 머리 띠(흰 콘크리트 갓): 꺾은선 pts 를 따라 폭 w, 높이 h."""
    P = edge_run(pts, 2.0)
    for a, b in zip(P[:-1], P[1:]):
        d = np.array(b) - np.array(a); L = np.linalg.norm(d)
        if L < 1e-3: continue
        n = np.array([-d[1], d[0]]) / L; y = max(hf(*a), hf(*b))
        q = [np.array(a) - n * (w / 2 + out), np.array(b) - n * (w / 2 + out), np.array(b) + n * (w / 2 + out), np.array(a) + n * (w / 2 + out)]
        bot, top = y - h * .4, y + h
        for (p0, p1) in zip(q, q[1:] + q[:1]):
            m.quad(V3(p0[0], bot, p0[1]), V3(p1[0], bot, p1[1]), V3(p1[0], top, p1[1]), V3(p0[0], top, p0[1]), col)
        m.quad(*[V3(p[0], top, p[1]) for p in q], col)


def glass_rail(m, pts, hf, h=1.1, post=1.6, top_col=None, glass_col=None):
    """광장 난간: 스테인리스 기둥·손잡이·가로대 세 줄 (사이로 풍경이 보여요). 걷기 지도에서는 벽이 되어 떨어지지 않게 막아요."""
    col = C["steel"] if top_col is None else top_col; col2 = C["steel2"]
    P = edge_run(pts, post)
    for a, b in zip(P[:-1], P[1:]):
        ya, yb = hf(*a) + .1, hf(*b) + .1
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-3: continue
        m.beam((a[0], ya + h, a[1]), (b[0], yb + h, b[1]), .07, .05, col)                     # 손잡이
        for hh in (.38, .74): m.beam((a[0], ya + hh, a[1]), (b[0], yb + hh, b[1]), .03, .03, col2)   # 가로대
        m.beam((a[0], ya - .1, a[1]), (a[0], ya + h, a[1]), .055, .055, col2)                     # 기둥
    a = P[-1]; m.beam((a[0], hf(*a), a[1]), (a[0], hf(*a) + .1 + h, a[1]), .055, .055, col2)


def iron_fence(m, pts, hf, h=1.2, col=None, gap=.14):
    """검은 쇠 울타리(성당 둘레): 가는 살 + 위아래 띠."""
    col = C["iron"] if col is None else col
    P = edge_run(pts, 2.0)
    for a, b in zip(P[:-1], P[1:]):
        ya, yb = hf(*a), hf(*b); L = math.hypot(b[0] - a[0], b[1] - a[1])
        for y in (.12, h - .08):
            m.quad(V3(a[0], ya + y, a[1]), V3(b[0], yb + y, b[1]), V3(b[0], yb + y + .05, b[1]), V3(a[0], ya + y + .05, a[1]), col)
        n = max(1, int(L / gap))
        for k in range(n):
            t = (k + .5) / n; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; y = ya + (yb - ya) * t
            m.box((x, y, z), (.022, h, .022), col)
        m.box((a[0], ya, a[1]), (.07, h + .06, .07), col)


def stairs(F, m, n, rise, tread, width, y0, col, riser=None, z0=0.0, base=None, led=False, nosing=None):
    """F 틀에서 x = 0 부터 +x 로 올라가는 계단 n 칸 (z0 ~ z0+width). 칸마다 아래까지 꽉 찬 덩이(뜨지 않게)."""
    riser = col if riser is None else riser; base = y0 - .6 if base is None else base
    for k in range(n):
        x0, x1 = k * tread, n * tread + .02 if k == n - 1 else (k + 1) * tread + .02
        yt = y0 + rise * (k + 1)
        F.box(m, x0, x1 + (0 if k == n - 1 else 0), base, yt, z0, z0 + width, riser, top=col)
        if nosing is not None: F.box(m, x0 - .02, x0 + .05, yt - .03, yt + .004, z0, z0 + width, nosing)
        if led:
            a, b = F.p(x0 - .025, yt - .06, z0 + .2), F.p(x0 - .025, yt - .06, z0 + width - .2)
            for t in np.linspace(0, 1, max(2, int(width / 2.5) + 1)): GLOW["ball"].append([round(float(a[0] + (b[0] - a[0]) * t), 2), round(float(yt - .07), 2), round(float(a[2] + (b[2] - a[2]) * t), 2)])
            F.box(m, x0 - .03, x0 + .01, yt - .09, yt - .05, z0 + .1, z0 + width - .1, C["led"])


def sign(t, at, yaw, w, h, bg="#f1ead6", fg="#2a2a2a", s=None, **kw):
    """게임이 그려 세우는 글자판(walk-3d.js extras.signs). yaw: 판이 보는 쪽(0 = +z)."""
    d = {"t": t, "at": [round(float(v), 3) for v in at], "yaw": round(float(yaw), 4), "w": w, "h": h, "bg": bg, "fg": fg}
    if s: d["s"] = s
    d.update(kw); SIGNS.append(d)


def sp(u, y, v): return [round(float(u), 2), round(float(y), 2), round(float(v), 2)]


# ════════════════════════════ 땅·길·광장 ════════════════════════════
YT, YP3, YP2, YP1 = 0.0, -1.86, -3.40, -5.20          # 성당 단 · 위 광장 · 잔디 단 · 가운데 단 (아래 광장은 길 따라 비탈)
def yside(u, v): return ry(uv2es(u, v)[1]) + .15     # 길가 보도
YS1 = None
def yP0(u, v):
    """아래 광장: 보도와 같은 비탈이지만 큰 계단 앞은 평평하게(첫 단 높이가 고르게)."""
    e, s = uv2es(u, v); y = ry(s) + .17
    w = min(max((e - 14.5) / 3.0, 0.0), 1.0) * min(max((s + 19.5) / 4.0, 0.0), 1.0)
    return y + w * (ry(-9.3) + .17 - y)
def SFpoly(e0, e1, s0, s1): return Polygon([es2uv(e0, s0), es2uv(e1, s0), es2uv(e1, s1), es2uv(e0, s1)])
def ring(c, r, n=40): return Point(c).buffer(r, resolution=max(8, n // 4))
def flat(y): return lambda u, v: y
def soft2(c1, c2, sc=1.0): return lambda u, v: mix(c1, c2, soft_t(u, v, sc))
def jitc(c, k=.05): return np.clip(np.asarray(c, float) * (1 + R.u(-k, k)), 0, 1)

# 둘레 건물 윤곽(OSM, 이 장면 좌표)
BLD = {
    "corner": [(-110.6, 1.9), (-118.5, 24.4), (-112.1, 26.7), (-111.5, 25.0), (-110.3, 25.5), (-103.1, 4.5)],
    "curia": [(-57.8, -51.9), (-46.2, -53.2), (-44.1, -36.1), (-55.7, -34.7)],
    "office": [(-41.3, -47.8), (-11.3, -48.0), (-11.4, -61.3), (-41.3, -61.1)],
    "bath": [(-6.3, -68.5), (-4.1, -80.9), (16.7, -77.2), (15.1, -67.8), (10.7, -65.6)],
    "kinder": [(0.4, -56.1), (22.7, -53.4), (27.5, -50.8), (26.2, -39.9), (-1.2, -43.3)],
    "museum": [(50.2, 9.4), (57.4, 7.0), (61.5, 20.1), (34.8, 28.6), (32.6, 21.4), (52.0, 15.2)],
    "samok": [(87.3, 27.9), (99.1, 7.9), (39.0, -27.0), (45.5, -38.1), (116.8, 3.3), (98.5, 34.5)],
}
BP = {k: Polygon(v).buffer(0) for k, v in BLD.items()}

# 50번길(성당 북쪽 골목): 우현로에서 갈라져 동쪽으로
L50 = LineString([es2uv(9.0, -59.5), (-81.8, -50.9), (-44.3, -62.9), (-31.3, -67.0), (-8.0, -64.9), (16.5, -60.0), (29.7, -54.5),
                  (42.8, -47.9), (47.4, -44.5), (61.4, -34.1), (75.0, -26.0)])
_l50s = np.linspace(0, L50.length, 60); _l50y = np.array([gnd(*L50.interpolate(t).coords[0]) for t in _l50s])
_l50y[0] = ry(-59.5) + .02
for _ in range(6): _l50y[1:-1] = (_l50y[:-2] + _l50y[1:-1] * 2 + _l50y[2:]) / 4
def y50(u, v): return float(np.interp(L50.project(Point(u, v)), _l50s, _l50y))
ROAD50 = L50.buffer(3.0, cap_style=2)

ROAD = SFpoly(-9.5, 9.5, S_N, S_S)
SIDE_E = SFpoly(9.5, 14.0, S_N, S_S).difference(ROAD50.buffer(.01))
SIDE_W = SFpoly(-14.0, -9.5, S_N, S_S)
P0 = SFpoly(14.0, 24.0, -52.0, -3.6)
RAMP = SFpoly(24.0, 27.2, -52.0, -26.6)                                      # 북쪽 경사로(아래 광장 → 가운데 단)
AMPHI_C = es2uv(34.0, 1.0); AMPHI_R = 5.5
P1 = SFpoly(24.0, 44.0, -52.0, 12.0).intersection(sbox(-300, -300, 300, V_S)).difference(RAMP).difference(ring(AMPHI_C, AMPHI_R))
P2 = SFpoly(44.0, 140.0, -90.0, 40.0).intersection(sbox(-200, -36.0, -52.0, V_S)).difference(BP["curia"].buffer(.2))
P3 = Polygon([(-52, -36), (-44.1, -36), (-44.1, -47.6), (-11.3, -47.6), (-11.3, -46), (-5, -46), (-5, -17.2), (-9.6, -17.2), (-9.6, V_S), (-52, V_S)]).difference(BP["curia"].buffer(.2))
BED_N = sbox(-9.9, -17.2, -2.2, -8.1); BED_S = sbox(-9.9, 8.1, -2.2, 17.2)
S4 = sbox(-9.6, -7.6, -5.1, 7.6)                                             # 성당 앞 화강석 계단 자리
UPPER = sbox(56.0, -11.5, U_E, 6.4).difference(BP["museum"].buffer(.3))      # 성당 뒤 높은 마당(담쟁이 담장)
S5 = sbox(52.4, -4.0, 56.0, 2.0)                                              # 성당 뒤 → 높은 마당 계단
YU = 1.6
T = Polygon([(-5.1, -8.1), (-2.2, -8.1), (-2.2, -11.5), (U_E, -11.5), (U_E, V_S), (-5.0, V_S), (-5.0, 17.2), (-2.2, 17.2), (-2.2, 8.1), (-5.1, 8.1)]) \
    .difference(BP["museum"].buffer(.3)).difference(UPPER).difference(S5)
T = max(_pieces(T), key=lambda q: q.area)
def yN(u, v):                                                                # 성당 뒤(북쪽) 주차장: 서쪽은 위 광장에서 내려오는 비탈, 동쪽은 50번길 쪽으로 오르막
    k = min(max((u + 5.0) / 12.0, 0.0), 1.0); y = YP3 + (-3.0 - YP3) * (k * k * (3 - 2 * k))
    return y + max(0.0, u - 7.0) * .025
NPARK = sbox(-5.0, -60.0, U_E, -11.5).difference(P3).difference(BED_N.buffer(.01)).difference(BP["kinder"].buffer(.4)).difference(ROAD50.buffer(.3)) \
    .difference(BP["samok"].buffer(.3)).difference(BP["office"].buffer(.3)).difference(sbox(-12, -60, 0.0, -46.0))
NPARK = max(_pieces(NPARK), key=lambda q: q.area)
BACK = sbox(30.2, -16.3, 34.0, -11.5)                                        # 성당 뒤 계단(주차장 → 성당 단)
S3 = sbox(-56.6, -4.5, -52.0, 4.5)
S1 = SFpoly(18.2, 24.0, -14.3, -4.3)
S2a, S2b = SFpoly(40.4, 44.0, -21.0, -12.2), SFpoly(40.1, 44.0, -12.2, -8.0)     # 벽돌 계단공원: 앉는 큰 계단 + 걷는 계단
S2s = SFpoly(40.1, 44.0, 2.4, 5.4)                                            # 남쪽 작은 계단
SSTH = sbox(-9.6, 17.6, -5.0, 21.2)                                           # 위 광장 → 성당 남쪽 마당 계단

ZONES = [  # (이름, 다각형, 높이 함수)
    ("P0", P0, yP0), ("P1", P1, flat(YP1)), ("P2", P2, flat(YP2)), ("P3", P3, flat(YP3)), ("T", T, flat(YT)),
    ("BEDN", BED_N, flat(-.3)), ("BEDS", BED_S, flat(-.3)), ("N", NPARK, yN), ("U", UPPER, flat(YU)),
]
def zone_at(u, v):
    for nm, pg, hf in ZONES:
        if pg.buffer(.05).contains(Point(u, v)): return hf(u, v)
    return None
_BUILT = unary_union([pg for _, pg, _ in ZONES] + [ROAD, SIDE_E, SIDE_W, ROAD50, RAMP, ring(AMPHI_C, AMPHI_R), S1, S2a, S2b, S2s, S3, S4, S5, SSTH, BACK])
_BP = prep(_BUILT.buffer(2.5))
def natural(u, v):
    """만든 자리 밖의 땅: 먼 풍경과 같은 높이. 길 둘레는 길 높이에 맞춰요."""
    g = gnd(u, v); e, s = uv2es(u, v)
    if -30 < e < 30 and S_N - 5 < s < S_S + 5: g = mix([ry(s) + .15] * 3, [g] * 3, min(1, max(0, (abs(e) - 16) / 12)))[0]
    d50 = L50.distance(Point(u, v))
    if d50 < 14: g = g + (y50(u, v) + .1 - g) * (1 - max(0, d50 - 3) / 11)
    return g
_ZB = [(prep(pg.buffer(2.5)), pg, hf) for nm, pg, hf in ZONES]; _RB = prep(ROAD.union(SIDE_E).union(SIDE_W).buffer(2.5))
def base(u, v):
    """모든 판 밑의 흙 높이 (판보다 늘 0.45 m 아래)."""
    g = natural(u, v); P = Point(u, v)
    if _BP.contains(P):
        for pb, pg, hf in _ZB:
            if pb.contains(P): g = min(g, hf(*nearest(pg, u, v)) - .45)
        if _RB.contains(P): g = min(g, ry(uv2es(u, v)[1]) - .3)
    return g
def nearest(pg, u, v):
    if pg.contains(Point(u, v)): return u, v
    q = pg.exterior.interpolate(pg.exterior.project(Point(u, v))); return q.x, q.y


# ── 우현로: 아스팔트, 가운데 노란 두 줄, 흰 점선, 보도(붉은·회색 벽돌), 경계석 ──
surface(W, ROAD, lambda u, v: ry(uv2es(u, v)[1]), soft2(C["asph"], C["asph2"], .7), step=4.0)
for e in (-9.5, 9.5):
    for k in range(int((S_S - S_N) / 3)):
        s0, s1 = S_N + k * 3, S_N + (k + 1) * 3
        if e > 0 and ROAD50.contains(Point(*es2uv(e + .5, (s0 + s1) / 2))): continue
        SF.box(W, e - .1 if e < 0 else e - .02, e + .02 if e < 0 else e + .1, ry(s1) - .3, ry((s0 + s1) / 2) + .15, s0, s1, C["curb"])
def road_line(e, s0, s1, w, col, dash=None):
    s = s0
    while s < s1:
        s2 = min(s1, s + (dash[0] if dash else s1 - s0))
        a, b = es2uv(e - w / 2, s), es2uv(e + w / 2, s2); c, d = es2uv(e + w / 2, s), es2uv(e - w / 2, s2)
        W.quad(V3(*es2uv(e - w / 2, s)[:1], ry(s) + .012, es2uv(e - w / 2, s)[1]) if False else V3(a[0], ry(s) + .012, a[1]), V3(c[0], ry(s) + .012, c[1]), V3(*[es2uv(e + w / 2, s2)[0]], ry(s2) + .012, es2uv(e + w / 2, s2)[1]), V3(d[0], ry(s2) + .012, d[1]), col)
        s = s2 + (dash[1] if dash else 0)
for e in (-.18, .18): road_line(e, S_N, S_S, .14, C["ylane"])
for e in (-4.75, 4.75): road_line(e, S_N, S_S, .14, C["lane"], dash=(3.0, 5.0))
for e in (-8.9, 8.9): road_line(e, S_N, S_S, .14, C["lane"])
for k in range(7):                                                            # 50번길 어귀 횡단보도
    road_line(-8.0 + k * 2.6 + .6, -54.8, -50.6, .0001, C["lane"]) if False else None
CW_S = -50.2
for k in range(8):
    e0 = -8.6 + k * 2.3; a = es2uv(e0, CW_S - 2.0); b = es2uv(e0 + 1.0, CW_S - 2.0); c = es2uv(e0 + 1.0, CW_S + 2.0); d = es2uv(e0, CW_S + 2.0)
    W.quad(V3(a[0], ry(CW_S) + .013, a[1]), V3(b[0], ry(CW_S) + .013, b[1]), V3(c[0], ry(CW_S) + .013, c[1]), V3(d[0], ry(CW_S) + .013, d[1]), C["lane"])
def walk_col(u, v):                                                            # 보도 블록: 회색 바탕에 붉은 띠 (길과 나란한 줄무늬)
    band = False
    return mix(C["walkr"], C["walkr2"], soft_t(u, v, .4)) if band else mix(C["walkb"], C["curb"], soft_t(u, v, .5) * .6)
surface(W, SIDE_E, yside, walk_col, step=1.2)
surface(W, SIDE_W, yside, walk_col, step=1.2)
surface(W, SFpoly(-28.0, -14.0, S_N, S_S), lambda u, v: yside(u, v) + .02, soft2(C["slab3"], C["curb"], .6), step=4.0)   # 서쪽 가게 줄 바닥

# ── 50번길 ──
surface(W, ROAD50.intersection(CUT_P.buffer(8)).difference(ROAD), lambda u, v: y50(u, v), soft2(C["asph2"], C["asph"], .6), step=2.0)
for side in (-1, 1):
    ln = L50.parallel_offset(2.7, "left" if side < 0 else "right")
    pts = [ln.interpolate(t).coords[0] for t in np.linspace(.04, .96, 40) * ln.length] if not ln.is_empty else []
    for a, b in zip(pts[:-1], pts[1:]):
        if ROAD.buffer(2).contains(Point(a)) or not CUT_P.buffer(6).contains(Point(a)): continue
        ya, yb = y50(*a) + .012, y50(*b) + .012; d = np.array(b) - np.array(a); n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9) * .07
        W.quad(V3(a[0] - n[0], ya, a[1] - n[1]), V3(b[0] - n[0], yb, b[1] - n[1]), V3(b[0] + n[0], yb, b[1] + n[1]), V3(a[0] + n[0], ya, a[1] + n[1]), C["lane"])

# ── 흙땅(만든 자리 밖): 먼 풍경과 같은 높이로 깔아요 ──
def ground_col(u, v):
    t = soft_t(u, v, .8); return mix(C["conc2"], C["slab3"], t * .7)
_nat = CUT_P.buffer(3).difference(_BUILT.buffer(-.6)).difference(unary_union([BP[k] for k in BP]).buffer(-.3))
surface(W, _nat, base, ground_col, step=3.0)
skirt(W, CUT_P.buffer(3), base, C["conc2"], lambda u, v: base(u, v) - 4.0, seg=4.0)                 # 장면 끝: 먼 풍경 땅과 틈이 안 보이게 아래로

# ── 광장 판들 ──
def p0_col(u, v):                                                             # 아래 광장: 큰 화강석 판 (옅은 회색, 줄눈은 셰이더)
    return mix(C["slab"], C["slab2"], soft_t(u, v, .6) * .7)
surface(W, P0, yP0, p0_col, step=2.0)
LAWN1 = [SFpoly(28.5, 39.5, -49.0, -26.0).intersection(P1), SFpoly(27.5, 41.0, -3.2, 11.0).intersection(P1).difference(ring(AMPHI_C, AMPHI_R + 1.4))]
_P2path = Polygon([es2uv(44.0, -21.5), es2uv(44.0, -7.5), (-56.6, 5.2), (-56.6, -5.2)]).union(sbox(-62.0, -36, -56.6, V_S)).union(SFpoly(44.0, 47.5, -40, 8))
LAWN2 = [q for q in _pieces(P2.difference(_P2path.buffer(.01)).buffer(-.5)) if q.area > 20]
LAWN3 = [sbox(-46.0, -8.5, -13.0, 8.5)]
LAWN1 = [l.buffer(-2.2, join_style=1).buffer(2.2, join_style=1) for l in LAWN1]; LAWN2 = [l.buffer(-2.5, join_style=1).buffer(2.5, join_style=1) for l in LAWN2]
LAWN3 = [l.buffer(-3.0, join_style=1).buffer(3.0, join_style=1) for l in LAWN3]
LAWN1, LAWN2, LAWN3 = ([q for l in L for q in _pieces(l) if q.area > 12] for L in (LAWN1, LAWN2, LAWN3))
LAWNS = LAWN1 + LAWN2 + LAWN3
surface(W, P1.difference(unary_union(LAWN1).buffer(.3)), flat(YP1), p0_col, step=2.0)
surface(W, P2.difference(unary_union(LAWN2).buffer(.3)), flat(YP2), p0_col, step=2.0)
def p3_col(u, v):
    if v < -11.5: return mix(C["slab3"], C["gran2"], soft_t(u, v, .5) * .6)                          # 북쪽 버스·차 대는 곳
    if 9.0 < v < 16.0: return mix(C["slab2"], C["slab"], soft_t(u, v, .4) * .6)                       # 남쪽 십자가의 길
    return mix(C["slab"], C["gran"], soft_t(u, v, .7) * .5)
surface(W, P3.difference(unary_union(LAWN3).buffer(.3)), flat(YP3), p3_col, step=2.0)
for lw in LAWNS:                                                              # 잔디: 화강석 테두리(0.3 m)와 0.06 m 높은 잔디
    y = zone_at(*lw.representative_point().coords[0]); edge = lw.buffer(.3).difference(lw)
    surface(W, edge, flat(y + .03), lambda u, v: C["gran"], step=2.0)
    surface(W, lw, flat(y + .06), lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.3) * .8), step=2.5)
    skirt(W, lw.buffer(.3), flat(y + .03), C["gran2"], flat(y - .02), seg=3.0)
surface(W, T, flat(YT), lambda u, v: mix(C["gran"], C["slab"], soft_t(u, v, .6) * .6), step=2.0)
for bed in (BED_N, BED_S):
    surface(W, bed, flat(-.3), lambda u, v: mix(C["soil"], C["lawn2"], .35 + .4 * soft_t(u, v, 1.5)), step=1.5)
surface(W, NPARK, yN, lambda u, v: mix(C["asph2"], C["slab3"], .25 + .3 * soft_t(u, v, .6)), step=2.0)
for k in range(9):                                                            # 주차 칸 흰 줄
    u0 = 10.0 + k * 2.6
    for (va, vb) in ((-24.5, -19.5), (-37.0, -32.0)):
        a, b = V3(u0, yN(u0, va) + .012, va), V3(u0, yN(u0, vb) + .012, vb); W.quad(a, b, b + V3(.1, 0, 0), a + V3(.1, 0, 0), C["lane"])

# ── 옹벽(흰 콘크리트 · 성당 쪽은 화강석) ──
OPEN = unary_union([S1.buffer(.2), S2a.buffer(.2), S2b.buffer(.2), S2s.buffer(.2), S3.buffer(.2), S4.buffer(.2), S5.buffer(.2), SSTH.buffer(.2), BACK.buffer(.2)])
low = lambda u, v: base(u, v) - .3
def cope_edges(m, poly, hf, low, open_, col, drop=.45):
    OP = prep(open_.buffer(.3)) if open_ is not None and not open_.is_empty else None
    for pts in ring_pts(poly, 2.0):
        pts = pts + [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if OP is not None and OP.contains(mid): continue
            if hf(*mid.coords[0]) - low(*mid.coords[0]) < drop: continue
            coping(m, [a, b], hf, col, w=.3, h=.06, out=.0)
skirt(W, P0, yP0, C["wcon"], low, open_=OPEN, col2=C["wcon2"])
skirt(W, P1, flat(YP1), C["wcon"], low, open_=OPEN, col2=C["wcon2"])
skirt(W, P2, flat(YP2), C["wcon"], low, open_=OPEN, col2=C["wcon2"])
skirt(W, P3, flat(YP3), C["wcon"], low, open_=OPEN, col2=C["wcon2"])
for pg_, hf_ in ((P1, flat(YP1)), (P2, flat(YP2)), (P3, flat(YP3))): cope_edges(W, pg_, hf_, low, OPEN, C["white"])
skirt(W, T, flat(YT), C["gran2"], low, open_=OPEN, col2=C["gran3"])
for bed in (BED_N, BED_S): skirt(W, bed, flat(-.3), C["gran"], low, col2=C["gran2"])
skirt(W, NPARK, yN, C["gran2"], low, open_=OPEN, col2=C["gran3"])
surface(W, UPPER, flat(YU), lambda u, v: mix(C["slab3"], C["gran2"], soft_t(u, v, .5) * .6), step=2.0)
skirt(W, UPPER, flat(YU), C["gran2"], low, open_=OPEN, col2=C["gran3"])


# ════════════════════════ 계단 · 경사로 · 원형 마당 ════════════════════════
def cheek(F, m, x0, x1, y0, y1, z0, z1, col, top_col=None, base=None, over=.72):
    """계단 옆 막음벽: 윗면이 계단을 따라 비스듬해요(F 틀, x0→x1 로 y0→y1)."""
    base = min(y0, y1) - .7 if base is None else base; top_col = col if top_col is None else top_col
    a0, a1 = y0 + over, y1 + over; P = F.p
    for z in (z0, z1): m.quad(P(x0, base, z), P(x1, base, z), P(x1, a1, z), P(x0, a0, z), col)
    m.quad(P(x0, a0, z0), P(x1, a1, z0), P(x1, a1, z1), P(x0, a0, z1), top_col)
    m.quad(P(x0, base, z0), P(x0, a0, z0), P(x0, a0, z1), P(x0, base, z1), col)
    m.quad(P(x1, base, z0), P(x1, a1, z0), P(x1, a1, z1), P(x1, base, z1), col)


def handrail(m, a, b, h=.92, col=None, posts=3):
    """스테인리스 손잡이: a, b = 계단 아래·위 끝 발 자리(V3)."""
    col = C["steel"] if col is None else col
    m.beam(tuple(a + V3(0, h, 0)), tuple(b + V3(0, h, 0)), .05, .05, col)
    for t in np.linspace(0, 1, posts):
        q = a + (b - a) * t; m.beam(tuple(q), tuple(q + V3(0, h, 0)), .045, .045, col)


def flight(F, n, rise, tread, width, y0, tcol, rcol, z0=0.0, led=False, base=None, cheeks=None, ccol=None, rail_mid=False, nosing=None):
    """계단 한 줄 + (원하면) 양옆 막음벽·가운데 손잡이."""
    stairs(F, W, n, rise, tread, width, y0, tcol, riser=rcol, z0=z0, led=led, base=base, nosing=nosing)
    L = n * tread
    if cheeks:
        cw = cheeks
        cheek(F, W, -.02, L + .02, y0, y0 + n * rise, z0 - cw, z0, ccol or rcol, base=base)
        cheek(F, W, -.02, L + .02, y0, y0 + n * rise, z0 + width, z0 + width + cw, ccol or rcol, base=base)
    if rail_mid:
        zc = z0 + width / 2; handrail(W, F.p(.15, y0 + rise, zc), F.p(L - .1, y0 + n * rise, zc))


# S1: 아래 광장 → 가운데 단 (우현로에서 정면으로 보이는 넓은 화강석 계단, 밤에는 단마다 불빛)
yS1 = ry(-9.3) + .17; nS1 = int(round((YP1 - yS1) / .155)); F1 = Fr(es2uv(24.0 - nS1 * .32, -14.3), NE)
flight(F1, nS1, (YP1 - yS1) / nS1, .32, 10.0, yS1, C["gran"], C["brick"], led=True, cheeks=.45, ccol=C["brick2"], rail_mid=True, nosing=C["gran"])
# 북쪽 경사로(아래 광장 북쪽 끝에서 가운데 단까지, 기울기 약 1/15)
yR0 = yP0(*es2uv(25.6, -52.0))
def yRamp(u, v):
    e, s = uv2es(u, v); t = min(max((s + 52.0) / 25.4, 0.0), 1.0); return yR0 + (YP1 - yR0) * t
surface(W, RAMP, yRamp, lambda u, v: mix(C["slab2"], C["slab"], soft_t(u, v, .5) * .5), step=1.0)
skirt(W, RAMP, yRamp, C["wcon"], low, col2=C["wcon2"])
# S2: 가운데 단 → 잔디 단 — 벽돌 계단공원(앉는 큰 단 4 + 걷는 계단 12, 단마다 숨은 불빛)
F2 = Fr(es2uv(40.4, -21.0), NE)
for k in range(4):
    yt = YP1 + .45 * (k + 1); x0 = k * .9
    F2.box(W, x0, 3.62, YP1 - .5, yt, 0, 8.8, C["brick"], top=C["wood"])
    F2.box(W, x0 - .03, x0 + .06, yt - .06, yt + .02, 0, 8.8, C["wood2"])
    F2.box(W, x0 - .035, x0 + .005, yt - .11, yt - .07, .2, 8.6, C["led"])
    for z in np.linspace(.6, 8.2, 5): GLOW["ball"].append(sp(*F2.p(x0 - .05, yt - .09, z)[[0, 1, 2]]))
cheek(F2, W, -.02, 3.62, YP1, YP2, -.45, 0, C["brick2"], top_col=C["gran"], over=.6)
F2b = Fr(es2uv(40.4, -12.2), NE)
flight(F2b, 12, .15, .3, 4.2, YP1, C["gran"], C["brick"], led=True, cheeks=.4, ccol=C["brick2"], rail_mid=False)
handrail(W, F2b.p(.1, YP1 + .15, 4.0), F2b.p(3.5, YP2, 4.0))
F2s = Fr(es2uv(40.4, 2.4), NE)
flight(F2s, 12, .15, .3, 3.0, YP1, C["gran"], C["wcon2"], cheeks=.35, ccol=C["wcon"])
handrail(W, F2s.p(.1, YP1 + .15, 1.5), F2s.p(3.5, YP2, 1.5))
# S3: 잔디 단 → 위 광장
F3 = Fr((-56.6, -4.5), (1.0, 0.0))
flight(F3, 10, (YP3 - YP2) / 10, .46, 9.0, YP2, C["gran"], C["gran2"], cheeks=.4, ccol=C["wcon"], rail_mid=True, led=True)
# S4: 위 광장 → 성당 앞 — 성당 정면 폭 그대로의 화강석 계단 12단
F4 = Fr((-9.6, -7.6), (1.0, 0.0))
flight(F4, 12, (YT - YP3) / 12, .375, 15.2, YP3, C["gran"], C["gran2"], cheeks=.5, ccol=C["gran2"], nosing=C["gran3"])
for z in (3.8, 11.4): handrail(W, F4.p(.2, YP3 + .155, z), F4.p(4.3, YT, z), col=C["iron"])
for x_ in (.75, 1.9, 3.05, 4.2):                                                # 정면 계단 막음벽 안쪽의 낮은 등(밤)
    for z_ in (.07, 15.13): GLOW["ball"].append(sp(*F4.p(x_, YP3 + (x_ / .375) * (YT - YP3) / 12 + .32, z_)[[0, 1, 2]]))
# 남쪽 작은 계단(위 광장 → 성당 남쪽 마당), 뒤쪽 계단(주차장 → 성당 단), 성당 뒤 높은 마당 계단
FS = Fr((-9.6, 17.6), (1.0, 0.0)); flight(FS, 12, (YT - YP3) / 12, .383, 3.6, YP3, C["gran"], C["gran2"], cheeks=.3, ccol=C["gran2"])
yB0 = yN(32.1, -16.3); FB = Fr((34.0, -16.3), (0.0, 1.0)); flight(FB, 16, (YT - yB0) / 16, .3, 3.8, yB0, C["gran"], C["gran2"], cheeks=.3, ccol=C["gran2"])
handrail(W, FB.p(.1, yB0 + .15, 1.9), FB.p(4.7, YT, 1.9), col=C["iron"])
F5 = Fr((52.4, -4.0), (1.0, 0.0)); flight(F5, 10, YU / 10, .36, 6.0, YT, C["gran"], C["gran2"], cheeks=.3, ccol=C["gran2"])

# 원형 마당(가운데 단 남쪽): 세 단 내려가는 둥근 쉼터 — 나무 앉음판
AY = [YP1, YP1 - .45, YP1 - .9, YP1 - 1.35]; AR = [AMPHI_R, 4.35, 3.2, 0.0]
def ring_band(m, c, r0, r1, y, col, n=48, h=.05):
    """둥근 띠(앉음판): 반지름 r0~r1, 높이 y 에서 h 두께."""
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        P = lambda r, a, yy: V3(c[0] + r * math.cos(a), yy, c[1] + r * math.sin(a))
        m.quad(P(r0, a0, y + h), P(r1, a0, y + h), P(r1, a1, y + h), P(r0, a1, y + h), col)
        m.quad(P(r0, a0, y - .02), P(r0, a1, y - .02), P(r0, a1, y + h), P(r0, a0, y + h), shade(col, .15))
for k in range(3):
    ring_poly = ring(AMPHI_C, AR[k]).difference(ring(AMPHI_C, AR[k + 1])) if AR[k + 1] > 0 else ring(AMPHI_C, AR[k])
    surface(W, ring_poly, flat(AY[k + 1]), lambda u, v: mix(C["slab2"], C["gran"], soft_t(u, v, .4) * .6), step=1.0)
    if k > 0: skirt(WA, ring(AMPHI_C, AR[k]), flat(AY[k]), C["brick2"], flat(AY[k + 1] - .05), seg=.6)
for k in (1, 2): ring_band(WA, AMPHI_C, AR[k] + .02, AR[k] + .5, AY[k], C["wood"])
for a in np.linspace(0, 2 * math.pi, 12, endpoint=False):                      # 단 가장자리 숨은 불빛
    for k in (1, 2): GLOW["ball"].append(sp(AMPHI_C[0] + (AR[k] + .05) * math.cos(a), AY[k] - .08, AMPHI_C[1] + (AR[k] + .05) * math.sin(a)))


# ════════════════════════ 조형물 ════════════════════════
def yaw_n(nu, nv): return math.atan2(nu, nv)                 # 글자판이 (nu, nv) 쪽을 보게 하는 yaw
def yaw_f(du, dv): return math.atan2(-dv, du)                # 사람·자동차 앞(+x)이 (du, dv) 쪽을 보게


def mini_fig(m, F, x, y, z, h, col, kneel=False, arms="down", head_col=None, robe=True):
    """청동 부조 속 작은 사람(긴 옷): F 틀에서 앞(−z 쪽, 보는 사람 쪽)을 봐요."""
    k = h / 1.7; yb = y - (.45 * k if kneel else 0)
    pts = [(.0, 0), (.2 * k, .02 * k), (.17 * k, .7 * k), (.13 * k, 1.2 * k), (.15 * k, 1.38 * k), (.06 * k, 1.47 * k)]
    if kneel: pts = [(r, max(yy - .45 * k, 0) if yy > .5 * k else yy * .1) for r, yy in pts]
    rows = []
    for r, yy in pts:
        rows.append([F.p(x + r * math.cos(a), yb + yy + (.45 * k if kneel and yy > 0 else 0), z + r * math.sin(a) * .55) for a in np.linspace(0, 2 * math.pi, 9)])
    for a in range(len(rows) - 1):
        for j in range(8): m.quad(rows[a][j], rows[a][j + 1], rows[a + 1][j + 1], rows[a + 1][j], col)
    hc = F.p(x, yb + 1.58 * k, z - .01); sphere(m, hc[0], hc[1], hc[2], .11 * k, head_col if head_col is not None else col, seg=8, rings=5)
    sh = [F.p(x + sd * .15 * k, yb + 1.33 * k, z - .02) for sd in (-1, 1)]
    for sd, s0 in zip((-1, 1), sh):
        if arms == "up": e_ = F.p(x + sd * .3 * k, yb + 1.55 * k, z - .04); h_ = F.p(x + sd * .38 * k, yb + 1.8 * k, z - .05)
        elif arms == "carry": e_ = F.p(x + sd * .1 * k, yb + 1.1 * k, z - .12); h_ = F.p(x + sd * .02 * k + .1 * k, yb + 1.3 * k, z - .14)
        elif arms == "spread": e_ = F.p(x + sd * .4 * k, yb + 1.38 * k, z - .02); h_ = F.p(x + sd * .7 * k, yb + 1.42 * k, z - .02)
        else: e_ = F.p(x + sd * .2 * k, yb + 1.0 * k, z - .04); h_ = F.p(x + sd * .16 * k, yb + .78 * k, z - .08)
        DC.tube(m, [s0, e_, h_], .045 * k, col, 5)


STATIONS = {  # 십자가의 길 14처: (사람 [(x, 크기, 무릎, 팔)], 십자가 종류)
    1: ([(-.1, 1.0, False, "down"), (.14, .95, False, "spread")], None),
    2: ([(0, 1.0, False, "carry")], "carry"), 3: ([(0, 1.0, True, "carry")], "fall"),
    4: ([(-.08, 1.0, False, "carry"), (.15, .9, False, "up")], "carry"), 5: ([(-.06, 1.0, False, "carry"), (.15, .95, False, "carry")], "carry"),
    6: ([(-.06, 1.0, False, "carry"), (.15, .8, True, "up")], "carry"), 7: ([(0, 1.0, True, "carry")], "fall"),
    8: ([(-.12, 1.0, False, "carry"), (.1, .85, False, "up"), (.18, .8, False, "down")], "carry"), 9: ([(0, 1.0, True, "down")], "fall"),
    10: ([(-.08, 1.0, False, "down"), (.14, .95, False, "spread")], None), 11: ([(0, .95, False, "spread")], "flat"),
    12: ([(0, .9, False, "spread"), (-.16, .7, False, "up"), (.16, .7, False, "down")], "up"), 13: ([(-.05, .9, True, "spread"), (.1, .9, False, "down")], "back"),
    14: ([(-.12, .85, False, "down"), (.12, .85, False, "down")], "tomb"),
}


def station_pier(k, u, v):
    """벽돌 기둥 + 둥근 아치 감실 + 청동 부조 + 번호판 (북쪽 길을 봐요). 앞 = −z."""
    F = Fr((u, v), (1.0, 0.0)); y0 = YP3; br = jitc(C["brick"], .06); g = C["gran"]
    HW, NW, D = .56, .36, .34                                                 # 기둥 반폭 · 감실 반폭 · 기둥 반깊이
    yb, ys, yt = y0 + .78, y0 + 1.44, y0 + 2.26                               # 감실 바닥 · 아치 시작 · 기둥 머리
    F.box(W, -HW - .1, HW + .1, y0 - .3, y0 + .26, -D - .08, D + .08, C["gran2"], top=g)
    for x0, x1 in ((-HW, -NW), (NW, HW)): F.box(W, x0, x1, y0 + .26, yt, -D, D, br)
    F.box(W, -NW, NW, y0 + .26, yb, -D, D, br)
    F.box(W, -NW, NW, ys + NW + .02, yt, -D, D, br)
    F.box(W, -NW, NW, yb, ys + NW + .02, -.05, D, mix(g, C["slab2"], .5))     # 감실 안벽(밝은 돌)
    A = [(-NW * math.cos(a), ys + NW * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    for (xa, ya), (xb, yb_) in zip(A[:-1], A[1:]):                             # 아치 위 벽돌(부채꼴) · 아치 안쪽 둥근 천장
        W.quad(F.p(xa, ya, -D), F.p(xb, yb_, -D), F.p(xb, ys + NW + .02, -D), F.p(xa, ys + NW + .02, -D), br)
        W.quad(F.p(xa, ya, -D), F.p(xa, ya, -.05), F.p(xb, yb_, -.05), F.p(xb, yb_, -D), shade(br, .12))
    for sd in (-1, 1): F.box(DT, sd * NW - .04, sd * NW + .04, yb, ys, -D - .03, -D + .01, g)          # 화강석 테(기둥 쪽)
    R_ = [(-(NW + .04) * math.cos(a), ys + (NW + .04) * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
    for (xa, ya), (xb, yb_) in zip(R_[:-1], R_[1:]): DT.beam(tuple(F.p(xa, ya, -D - .01)), tuple(F.p(xb, yb_, -D - .01)), .08, .05, g)
    F.box(DT, -.13, .13, ys + NW - .02, ys + NW + .12, -D - .04, -D + .01, tint(g, .08))              # 아치 머릿돌
    F.box(W, -NW - .04, NW + .04, yb - .06, yb, -D - .07, -.05, g)                                   # 감실 턱
    F.box(W, -HW - .07, HW + .07, yt, yt + .15, -D - .07, D + .07, g, top=tint(g, .1)); F.box(W, -HW + .06, HW - .06, yt + .15, yt + .22, -D + .04, D - .04, tint(g, .05))
    # 청동 부조 판: 네모 + 반원 (금빛이 도는 청동, 사람은 더 밝게 도드라져요)
    bz, bc, bc2 = -.08, H("#4a3a27"), H("#d6b06a")
    PR = NW - .045
    F.box(DT, -PR, PR, yb + .04, ys, bz - .02, bz, bc)
    T = [(-PR * math.cos(a), ys + PR * math.sin(a)) for a in np.linspace(0, math.pi, 15)]
    for (xa, ya), (xb, yb_) in zip(T[:-1], T[1:]): DT.tri(F.p(0, ys, bz - .02), F.p(xb, yb_, bz - .02), F.p(xa, ya, bz - .02), bc)
    for (xa, ya), (xb, yb_) in zip(T[:-1], T[1:]): DT.beam(tuple(F.p(xa, ya, bz - .03)), tuple(F.p(xb, yb_, bz - .03)), .03, .03, bc2)   # 테두리
    for sd in (-1, 1): DT.beam(tuple(F.p(sd * PR, yb + .04, bz - .03)), tuple(F.p(sd * PR, ys, bz - .03)), .03, .03, bc2)
    figs, cross = STATIONS[k]; base_y = yb + .1; zf = bz - .07; S = 1.4
    F.box(DT, -PR, PR, yb + .04, yb + .1, bz - .08, bz - .02, bc2)                                   # 바닥 띠
    for (x, sc, kn, ar) in figs: mini_fig(DT, F, x * S, base_y, zf, .42 * sc * S, bc2, kneel=kn, arms=ar)
    if cross == "carry" or cross == "fall":
        x = figs[0][0] * S; a = F.p(x - .19, base_y + (.1 if cross == "fall" else .2), zf - .04); b = F.p(x + .17, base_y + (.45 if cross == "fall" else .66), zf - .08)
        DT.beam(tuple(a), tuple(b), .035, .035, bc2); c0 = a + (b - a) * .72; d = F.p(-.1, 0, 0) - F.p(0, 0, 0)
        DT.beam(tuple(c0 - d * 1.1 + V3(0, -.05, 0)), tuple(c0 + d * 1.1 + V3(0, .05, 0)), .03, .03, bc2)
    elif cross == "up":
        DT.beam(tuple(F.p(0, base_y, zf + .01)), tuple(F.p(0, base_y + .84, zf + .01)), .036, .036, bc2)
        DT.beam(tuple(F.p(-.21, base_y + .63, zf + .01)), tuple(F.p(.21, base_y + .63, zf + .01)), .034, .034, bc2)
    elif cross == "flat":
        DT.beam(tuple(F.p(-.28, base_y + .06, zf)), tuple(F.p(.28, base_y + .06, zf)), .04, .04, bc2)
    elif cross == "back":
        DT.beam(tuple(F.p(.17, base_y, zf + .01)), tuple(F.p(.17, base_y + .84, zf + .01)), .034, .034, bc2)
        DT.beam(tuple(F.p(-.03, base_y + .64, zf + .01)), tuple(F.p(.31, base_y + .64, zf + .01)), .03, .03, bc2)
    elif cross == "tomb":
        for i in range(9):
            a0, a1 = math.pi * i / 9, math.pi * (i + 1) / 9
            DT.beam(tuple(F.p(.28 * math.cos(a0), base_y + .02 + .28 * math.sin(a0), zf + .01)), tuple(F.p(.28 * math.cos(a1), base_y + .02 + .28 * math.sin(a1), zf + .01)), .04, .04, bc2)
    F.box(DT, -.3, .3, y0 + .4, y0 + .64, -D - .02, -D + .01, C["bronze"])                           # 번호판 바탕
    sign(f"제{k}처", F.p(0, y0 + .52, -D - .025), math.pi, .56, .2, bg="#3b3226", fg="#ecd59a", atlas=1)
    GLOW["ball"].append(sp(*F.p(0, ys + NW - .06, -.2)[[0, 1, 2]]))                                  # 밤: 감실 위 작은 불빛


VERSES = ["주님은 나의 목자", "서로 사랑하여라", "두려워하지 마라", "평화를 빈다", "나는 세상의 빛", "와서 보아라", "일어나 걸어라",
          "너희는 세상의 소금", "기뻐하여라", "깨어 있어라", "감사하여라", "사랑은 오래 참고", "내가 너희와 함께"]
for k in range(13):                                                          # 위 광장 남쪽 길: 말씀 돌기둥 13개
    u = -46.0 + 2.75 * k; v = 9.6
    box(W, u - .32, u + .32, YP3 - .2, YP3 + .14, v - .3, v + .3, C["gran2"], top=C["gran"])
    box(W, u - .25, u + .25, YP3 + .14, YP3 + 2.3, v - .2, v + .2, jitc(C["gran"], .04))
    box(W, u - .29, u + .29, YP3 + 2.3, YP3 + 2.42, v - .24, v + .24, C["gran2"], top=tint(C["gran"], .1))
    box(DT, u - .21, u + .21, YP3 + 2.42, YP3 + 2.5, v - .16, v + .16, C["gran"])
    box(DT, u - .17, u + .17, YP3 + .42, YP3 + 2.12, v + .2, v + .215, H("#3a3d3b"))
    sign(VERSES[k], (u, YP3 + 1.27, v + .218), 0.0, .27, 1.6, bg="#3a3d3b", fg="#efe6cf", vertical=1, atlas=1)
for k in range(14):                                                          # 십자가의 길 14처 벽돌 기둥
    station_pier(k + 1, -47.5 + 2.6 * k, 14.4)
# 길 동쪽 끝: 흰 화강석 큰 십자가
cu, cv = -11.6, 14.4
def oct_bar(m, a, b, r, col, cap=True):
    """모를 죽인 네모(팔각) 막대 a→b, 양 끝 막음."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; t /= np.linalg.norm(t)
    up = np.array([0, 1.0, 0]) if abs(t[1]) < .9 else np.array([1.0, 0, 0]); x = np.cross(t, up); x /= np.linalg.norm(x); y = np.cross(x, t)
    ring = [r * (math.cos(math.pi / 8 + k * math.pi / 4) * x + math.sin(math.pi / 8 + k * math.pi / 4) * y) for k in range(8)]
    for k in range(8): m.quad(a + ring[k], a + ring[(k + 1) % 8], b + ring[(k + 1) % 8], b + ring[k], col)
    if cap:
        for k in range(8): m.tri(a, a + ring[(k + 1) % 8], a + ring[k], col); m.tri(b, b + ring[k], b + ring[(k + 1) % 8], col)
for i_, (hw, ya, yb) in enumerate(((1.35, YP3 - .2, YP3 + .2), (1.02, YP3 + .2, YP3 + .4), (.7, YP3 + .4, YP3 + .6))):
    box(W, cu - hw, cu + hw, ya, yb, cv - hw, cv + hw, C["gran2"] if i_ == 0 else C["gran"], top=C["gran"])
box(W, cu - .34, cu + .34, YP3 + .6, YP3 + .95, cv - .34, cv + .34, C["marble2"], top=C["marble"])
oct_bar(W, (cu, YP3 + .95, cv), (cu, YP3 + 6.9, cv), .2, C["marble"])
oct_bar(W, (cu, YP3 + 5.05, cv - 1.35), (cu, YP3 + 5.05, cv + 1.35), .18, C["marble"])
sign("십자가의 길", (cu - .346, YP3 + .78, cv), -math.pi / 2, .6, .2, bg="#3b3226", fg="#ecd59a", atlas=1)

# 성당 앞 화단(소나무·회양목)과 흰 성상: 북쪽 성모, 남쪽 성 바오로(이 성당의 주보성인)
def drape(m, Fp, rings, col, a0=0.0, a1=2 * math.pi, seg=28, col2=None):
    """돌림 옷자락: rings = [(높이, 반폭, 반깊이, 주름 세기, 주름 수, 앞으로 밀기)], a = 0 이 앞, +π/2 가 오른쪽."""
    rows = []
    for (y, rw, rd, fa, fn, push) in rings:
        row = []
        for a in np.linspace(a0, a1, seg + 1):
            q = 1 + fa * math.sin(fn * a + .7) * (1 - .4 * math.cos(a))
            row.append(Fp(rd * q * math.cos(a) + push, rw * q * math.sin(a), y))
        rows.append(row)
    for i in range(len(rows) - 1):
        for j in range(seg):
            c = col if col2 is None or j % 2 else col2
            m.quad(rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j], c)


def saint(m, u, y, v, yaw, who, h=1.85):
    """흰 대리석 성상 (사진처럼 긴 옷 주름·망토·손). yaw: 앞이 (cos, −sin) 쪽."""
    k = h / 1.85; c, s_ = math.cos(yaw), math.sin(yaw)
    def Fp(f, sd, yy): return V3(u + k * (f * c + sd * s_), y + k * yy, v + k * (-f * s_ + sd * c))
    M, M2, M3 = C["marble"], C["marble2"], mix(C["marble"], C["marble2"], .5)
    male = who == "paul"; wd = 1.08 if male else 1.0
    drape(m, Fp, [(0.0, .25 * wd, .21, .07, 9, .02), (.1, .245 * wd, .2, .065, 9, .02), (.45, .215 * wd, .17, .05, 9, .01), (.85, .19 * wd, .14, .035, 7, 0),
                  (1.02, .168 * wd, .125, .01, 5, 0), (1.22, .19 * wd, .13, 0, 5, .01), (1.4, .215 * wd, .12, 0, 5, -.01), (1.47, .16 * wd, .1, 0, 5, -.01), (1.53, .06, .06, 0, 5, 0)], M)
    for sd in (-1, 1): ellipsoid(m, Fp(.19, sd * .075, .025), (.075 * k, .035 * k, .045 * k), yaw, M2, n=8, k=5)        # 발끝
    m.cyl(tuple(Fp(0, 0, 0)[[0, 2]]), .3 * k, .3 * k, y - .02, y + .05 * k, M2, seg=16)                                 # 발 받침
    hc = Fp(.0, 0, 1.665)
    ellipsoid(m, hc, (.105 * k, .118 * k, .093 * k), yaw, M, n=12, k=8)                                                 # 머리
    ellipsoid(m, Fp(.1, 0, 1.655), (.028 * k, .034 * k, .017 * k), yaw, M, n=6, k=4)                                     # 코
    EYE = shade(M, .32)
    for sd in (-1, 1):
        ellipsoid(m, Fp(.083, sd * .04, 1.684), (.016 * k, .013 * k, .024 * k), yaw, EYE, n=6, k=4)                    # 눈 그늘(오목)
        m.beam(tuple(Fp(.092, sd * .018, 1.708)), tuple(Fp(.088, sd * .064, 1.703)), .012 * k, .014 * k, M)            # 눈썹 뼈
    if who != "paul": ellipsoid(m, Fp(.094, 0, 1.617), (.008 * k, .006 * k, .022 * k), yaw, shade(M, .22), n=5, k=3)   # 입
    m.cyl(tuple(Fp(0, 0, 0)[[0, 2]]), .045 * k, .045 * k, y + 1.5 * k, y + 1.58 * k, M, seg=8, cap=False)              # 목
    if not male:
        ellipsoid(m, Fp(-.028, 0, 1.69), (.118 * k, .122 * k, .11 * k), yaw, M3, n=12, k=8)                              # 베일(머리 덮개)
        drape(m, Fp, [(1.79, .07, .07, 0, 5, -.03), (1.68, .125, .125, .01, 6, -.035), (1.56, .14, .13, .02, 6, -.04), (1.5, .2, .135, .025, 6, -.035),
                      (1.38, .25, .152, .03, 7, -.03), (1.1, .245, .172, .05, 8, -.02), (.7, .265, .205, .07, 9, -.01), (.3, .28, .228, .08, 9, 0), (.12, .285, .235, .08, 9, 0)],
              M3, a0=.95, a1=2 * math.pi - .95, seg=24)                                                                   # 망토(앞은 열림)
        for sd in (-1, 1):                                                                                                # 모은 두 손
            sh, el, wr = Fp(0, sd * .19, 1.37), Fp(.07, sd * .18, 1.13), Fp(.18, sd * .035, 1.24)
            DC.tube(m, [sh, el, wr], .05 * k, M3, 7); ellipsoid(m, wr, (.04 * k, .045 * k, .05 * k), yaw, M3, n=7, k=4)  # 소매
            ellipsoid(m, Fp(.215, sd * .017, 1.33), (.036 * k, .085 * k, .014 * k), yaw, M, n=8, k=5)                      # 손바닥(맞댄 두 손)
            ellipsoid(m, Fp(.222, sd * .017, 1.405), (.022 * k, .03 * k, .011 * k), yaw, M, n=6, k=4)                       # 손가락 끝
        hc2 = Fp(-.09, 0, 1.71); a1_ = np.array([s_, 0, c]); a2_ = np.array([0, 1.0, 0])                              # 둥근 빛(후광)
        DC.tube(m, [hc2 + .19 * k * (math.cos(t) * a1_ + math.sin(t) * a2_) for t in np.linspace(0, 2 * math.pi, 25)], .02 * k, M2, 6)
        for t in np.linspace(0, 2 * math.pi, 12, endpoint=False):
            ball_ = hc2 + .19 * k * (math.cos(t) * a1_ + math.sin(t) * a2_); sphere(m, *ball_, .032 * k, M2, seg=6, rings=4)   # 별 열두 개
    else:
        ellipsoid(m, Fp(-.035, 0, 1.655), (.09 * k, .1 * k, .1 * k), yaw, M3, n=10, k=6)                                # 뒷머리
        BE = shade(M, .12)
        ellipsoid(m, Fp(.07, 0, 1.55), (.06 * k, .13 * k, .08 * k), yaw, BE, n=10, k=7)                                  # 긴 수염(갈래진 물결)
        for sd in (-1, 1):
            ellipsoid(m, Fp(.06, sd * .055, 1.6), (.05 * k, .08 * k, .045 * k), yaw, BE, n=8, k=5)                         # 구레나룻
            ellipsoid(m, Fp(.085, sd * .028, 1.46), (.04 * k, .07 * k, .035 * k), yaw, BE, n=7, k=5)                       # 수염 끝 갈래
        ellipsoid(m, Fp(.1, 0, 1.625), (.02 * k, .012 * k, .05 * k), yaw, BE, n=6, k=4)                                     # 콧수염
        ellipsoid(m, Fp(-.01, 0, 1.75), (.1 * k, .05 * k, .095 * k), yaw, BE, n=10, k=5)                                   # 머리 위(벗어진 이마 뒤 머리칼)
        drape(m, Fp, [(1.47, .2, .13, .02, 6, -.035), (1.36, .25, .15, .03, 7, -.03), (1.05, .245, .175, .05, 8, -.02), (.65, .265, .21, .07, 9, -.01), (.25, .278, .228, .08, 9, 0)],
              M3, a0=1.05, a1=2 * math.pi - .55, seg=24)                                                                  # 망토(뒤·왼쪽)
        for t in np.linspace(0, 1, 7)[:-1]:                                                                              # 왼어깨에서 오른허리로 두른 자락
            p0, p1 = Fp(.1 + .06 * t, -.17 + .33 * t, 1.42 - .55 * t), Fp(.1 + .06 * (t + 1 / 6), -.17 + .33 * (t + 1 / 6), 1.42 - .55 * (t + 1 / 6))
            m.beam(tuple(p0), tuple(p1), .2 * k, .05 * k, M3)
        DC.tube(m, [Fp(.02, -.2, 1.0), Fp(.13, 0, .99), Fp(.02, .2, 1.0)], .025 * k, M2, 6)                             # 허리띠
        sh, el, wr = Fp(0, .22, 1.38), Fp(.03, .26, 1.1), Fp(.16, .19, 1.02)                                             # 오른손: 칼자루
        DC.tube(m, [sh, el, wr], .05 * k, M3, 7); ellipsoid(m, Fp(.18, .17, 1.06), (.045 * k, .05 * k, .045 * k), yaw, M, n=7, k=5)
        m.beam(tuple(Fp(.21, .17, .12)), tuple(Fp(.21, .17, .98)), .085 * k, .02 * k, M2)                              # 칼날(끝이 땅을 향해요)
        m.beam(tuple(Fp(.21, .17, .05)), tuple(Fp(.21, .17, .13)), .04 * k, .02 * k, M2)                                # 칼끝
        m.beam(tuple(Fp(.21, .01, 1.0)), tuple(Fp(.21, .33, 1.0)), .045 * k, .05 * k, M2)                               # 칼코등이
        DC.tube(m, [Fp(.19, .17, 1.0), Fp(.19, .17, 1.15)], .02 * k, M2, 6); sphere(m, *Fp(.19, .17, 1.17), .03 * k, M2, seg=6, rings=4)
        sh, el, wr = Fp(0, -.22, 1.38), Fp(.04, -.25, 1.12), Fp(.15, -.12, 1.2)                                         # 왼손: 책
        DC.tube(m, [sh, el, wr], .05 * k, M3, 7)
        bk = Fp(.2, -.08, 1.08); m.box((bk[0], bk[1], bk[2]), (.11 * k, .3 * k, .23 * k), M2, yaw=yaw)                  # 두꺼운 책(표지)
        m.box((bk[0] + .006 * k * c, bk[1] + .012 * k, bk[2] - .006 * k * s_), (.09 * k, .276 * k, .236 * k), tint(M, .1), yaw=yaw)   # 종이 결(밝은 띠)
        ellipsoid(m, Fp(.27, -.1, 1.2), (.04 * k, .05 * k, .05 * k), yaw, M, n=7, k=5)                                      # 책 받친 손


def pedestal(u, v, y0, name, face_yaw):
    """쇠시리 받침돌: 받침 · 몸돌(모서리 기둥 사이 오목한 판) · 갓돌, 앞에 이름."""
    box(W, u - .62, u + .62, y0 - .25, y0 + .22, v - .62, v + .62, C["gran2"], top=C["gran"])
    box(W, u - .53, u + .53, y0 + .22, y0 + .32, v - .53, v + .53, C["gran"])
    box(W, u - .42, u + .42, y0 + .32, y0 + 1.12, v - .42, v + .42, mix(C["gran"], C["gran2"], .3))
    for su in (-1, 1):
        for sv in (-1, 1): box(W, u + su * .35 - .08, u + su * .35 + .08, y0 + .32, y0 + 1.12, v + sv * .35 - .08, v + sv * .35 + .08, C["gran"])
    box(W, u - .5, u + .5, y0 + 1.12, y0 + 1.22, v - .5, v + .5, C["gran"]); box(W, u - .44, u + .44, y0 + 1.22, y0 + 1.3, v - .44, v + .44, C["gran2"], top=C["gran"])
    nu, nv = math.cos(face_yaw), -math.sin(face_yaw)
    sign(name, (u + nu * .432, y0 + .72, v + nv * .432), yaw_n(nu, nv), .5, .18, bg="#3b3226", fg="#ecd59a", atlas=1)
    return y0 + 1.3


for (bv, who, nm) in ((-12.6, "mary", "성모 마리아"), (12.6, "paul", "성 바오로")):
    bu = -6.4; yt_ = pedestal(bu, bv, -.3, nm, math.pi)
    saint(W, bu, yt_, bv, math.pi, who, h=1.85 if who == "mary" else 1.95)
for bed in (BED_N, BED_S):
    x0, z0, x1, z1 = bed.bounds; sgn = -1 if z0 < 0 else 1
    for (pu, pv) in ((-4.6, 13.0), (-3.6, 10.0), (-3.4, 15.6), (-8.9, 9.0), (-8.8, 16.4)):          # 성상 앞은 비우고 뒤에 소나무
        tree(DT, pu, sgn * pv, R, kind="pine", y=-.3, scale=.42)
    for pu in np.arange(x0 + .45, x1 - .3, .9):                              # 회양목 줄(가장자리)
        for pv in (z0 + .45, z1 - .45):
            if abs(pv - sgn * 12.6) < 1.0 and abs(pu + 6.4) < 1.0: continue
            sphere(DT, pu, -.05, pv, .42, mix(C["hedge"], C["hedge2"], R.u(0, 1)), seg=7, rings=4, sy=.8)
    for pu in np.arange(x0 + 1.2, x1 - 1, 1.6):
        sphere(DT, pu, -.12, (z0 + z1) / 2 + R.u(-1.5, 1.5), .5, mix(C["hedge"], C["lawn2"], R.u(0, 1)), seg=7, rings=4, sy=.7)

# 민주화운동 기념비 (가운데 단, 우현로 쪽을 봐요)
mF = Fr(es2uv(32.0, -23.0), NE)              # 길에서 성당을 올려다보는 줄을 가리지 않게 북쪽으로
def split_stone(m, F, x0, x1, y0, ytop, z0, z1, col, col2, rnd, n=8):
    """위를 쪼갠 결 그대로 둔 넓적한 비석(얇은 쪽 = x, 넓은 쪽 = z)."""
    zs = np.linspace(z0, z1, n); ys = [ytop + (rnd.u(-.12, .07) if 0 < i < n - 1 else -rnd.u(.12, .25)) for i in range(n)]
    xm = (x0 + x1) / 2
    for x in (x0, x1):
        for i in range(n - 1): m.quad(F.p(x, y0, zs[i]), F.p(x, y0, zs[i + 1]), F.p(x, ys[i + 1], zs[i + 1]), F.p(x, ys[i], zs[i]), col)
    for i in range(n - 1):
        ya, yb = ys[i] + .05, ys[i + 1] + .05
        m.quad(F.p(x0, ys[i], zs[i]), F.p(x0, ys[i + 1], zs[i + 1]), F.p(xm, yb, zs[i + 1]), F.p(xm, ya, zs[i]), col2)
        m.quad(F.p(xm, ya, zs[i]), F.p(xm, yb, zs[i + 1]), F.p(x1, ys[i + 1], zs[i + 1]), F.p(x1, ys[i], zs[i]), col2)
    for (z, y_) in ((z0, ys[0]), (z1, ys[-1])):
        m.quad(F.p(x0, y0, z), F.p(x1, y0, z), F.p(x1, y_, z), F.p(x0, y_, z), col); m.tri(F.p(x0, y_, z), F.p(x1, y_, z), F.p(xm, y_ + .05, z), col2)
mF.box(W, -.75, .75, YP1 - .2, YP1 + .12, -1.25, 1.25, C["gran2"], top=C["gran"])
mF.box(W, -.42, .42, YP1 + .12, YP1 + .3, -.95, .95, C["gran"])
split_stone(W, mF, -.2, .2, YP1 + .3, YP1 + 2.35, -.72, .72, H("#b9b7af"), H("#cfccc3"), R)
mF.box(DT, -.235, -.2, YP1 + .95, YP1 + 1.75, -.48, .48, C["bronze"])
sign("민주화운동 기념비", mF.p(-.24, YP1 + 1.45, 0), yaw_n(-NE[0], -NE[1]), .86, .34, bg="#4a3b28", fg="#ecd59a", s="1970~80년대 · 답동성당")
# 흰 안내 기둥(세로 글씨)과 안내판
box(W, -15.0, -14.3, YP3, YP3 + 4.4, -15.2, -14.4, C["white"], top=C["paint"])
sign("답동성당", (-15.012, YP3 + 2.6, -14.8), -math.pi / 2, .5, 2.6, bg="#f2efe8", fg="#6b2a22", vertical=1)
sign("인천 답동성당", (-12.6, YP3 + 1.25, -10.3), -math.pi / 2, 1.5, .9, bg="#2f3a46", fg="#f2efe8", s="사적 · 1897년 짓고 1937년 지금 모습으로")
box(W, -12.55, -12.45, YP3, YP3 + .8, -11.0, -9.6, C["iron"])

# 아래 광장 벽돌 덩이와 흰 기둥 지하 들머리
FB_ = Fr(es2uv(20.6, -25.0), NE); _JUNK = Mesh()
FB_.box(W, 0, 3.4, yS1 - .5, YP1 + 1.0, 0, 9.0, C["brick"], top=C["gran"])
FB_.box(DT, .1, 3.3, YP1 + 1.0, YP1 + 1.06, .1, 8.9, C["soil2"])
FB_.box(W, -.08, .22, YP1 + .9, YP1 + 1.1, -.08, 9.08, C["gran"])                       # 앞 갓돌(조금 내밀어요)
for z in np.arange(.25, 8.9, .32):                                                        # 앞으로 늘어진 덩굴
    L_ = R.u(.25, 1.2) if R.chance(.8) else R.u(1.2, 2.0)
    for t_ in np.arange(0, L_, .16):
        ellipsoid(_JUNK if 2.4 < z < 6.6 else DT, FB_.p(-.1 - R.u(0, .04), YP1 + .92 - t_, z + R.u(-.06, .06)), (.06, .09, .1), 0.0, mix(C["hedge"], H("#5c8a3a"), R.u(0, 1)), n=5, k=4)
for z in np.arange(.8, 8.4, 1.3): sphere(DT, *FB_.p(1.7, YP1 + 1.15, z)[[0, 1, 2]], .55, mix(C["hedge"], C["lawn2"], R.u(0, 1)), seg=7, rings=4, sy=.8)
sign("답동성당", FB_.p(-.01, YP1 - .2, 4.5), yaw_n(-NE[0], -NE[1]), 3.6, .8, bg="#8e4a36", fg="#f2e6cf")          # 길에서 보이는 이름(벽돌 덩이 앞면)
FA = Fr(es2uv(20.4, -40.0), NE); ytop = YP1 - .4
FA.box(W, 0, 3.6, ytop, YP1 + 1.0, 0, 12.0, C["brick2"], top=C["gran"])
FA.box(DT, .1, 3.5, YP1 + 1.0, YP1 + 1.06, .1, 11.9, C["soil2"])
for z in np.arange(.9, 11.5, 1.4): sphere(DT, *FA.p(1.8, YP1 + 1.15, z)[[0, 1, 2]], .55, mix(C["hedge"], C["lawn2"], R.u(0, 1)), seg=7, rings=4, sy=.8)
for z in np.arange(.4, 12.0, 2.3): FA.box(W, .2, .62, yP0(*FA.uv(.4, z)) - .3, ytop, z, z + .42, C["white"])
FA.box(W, 2.6, 2.7, yP0(*FA.uv(2.6, 6)) - .3, ytop, .3, 11.7, C["glassd"])
for z in np.arange(.3, 11.9, 1.45): FA.box(W, 2.55, 2.75, yP0(*FA.uv(2.6, z)) - .3, ytop, z, z + .07, C["steel2"])
FA.box(DT, 0, 3.6, ytop - .25, ytop, 0, 12.0, C["white"])
for z in np.arange(1.5, 11, 2.5): GLOW["ball"].append(sp(*FA.p(1.6, ytop - .3, z)[[0, 1, 2]]))
sign("지하 주차장", FA.p(-.005, ytop + .55, 6.0), yaw_n(-NE[0], -NE[1]), 2.2, .42, bg="#f2efe8", fg="#2f3a46")
# 유리 엘리베이터 (가운데 단 북쪽, 잔디 단까지)
FE = Fr(es2uv(41.0, -47.0), NE)
FE.box(W, 0, 2.6, YP1 - .1, YP1 + .15, 0, 2.6, C["gran2"])
for (x0, x1, z0, z1) in ((0, .12, 0, .12), (2.48, 2.6, 0, .12), (0, .12, 2.48, 2.6), (2.48, 2.6, 2.48, 2.6)): FE.box(W, x0, x1, YP1, YP2 + 3.6, z0, z1, C["steel2"])
for (x0, x1, z0, z1) in ((.02, .06, .1, 2.5), (2.54, 2.58, .1, 2.5), (.1, 2.5, .02, .06), (.1, 2.5, 2.54, 2.58)): FE.box(W, x0, x1, YP1 + .15, YP2 + 3.4, z0, z1, C["glass"])
FE.box(W, -.15, 2.75, YP2 + 3.4, YP2 + 3.75, -.15, 2.75, C["steel2"], top=C["steel"])
GLOW["ball"].append(sp(*FE.p(1.3, YP2 + 3.2, 1.3)[[0, 1, 2]]))


# 성당 뒤 높은 마당: 담쟁이덩굴이 덮은 오래된 담장 (u = 63.4)
for v0 in np.arange(-11.5, 6.4, 1.0):
    v1 = min(v0 + 1.0, 6.4); col = mix(H("#8d7f70"), H("#a3958a"), R.u(0, 1))
    box(W, 63.4, 64.0, YU - .3, YU + 3.1 + .08 * math.sin(v0 * 1.7), v0, v1, col, top=H("#7c7064"))
for v0 in np.arange(-11.3, 6.2, .55):                                         # 담쟁이: 줄기 따라 잎 뭉치 (아래는 듬성, 위는 빽빽)
    if R.chance(.18): continue
    top = YU + 3.15; bot = YU + R.u(.1, 1.6); vv = v0 + R.u(-.2, .2)
    pts = [V3(63.36, top - t_ * (top - bot), vv + .25 * math.sin(t_ * 5 + v0)) for t_ in np.linspace(0, 1, 6)]
    DC.tube(DT, pts, .018, H("#5a4632"), 4)
    for t_ in np.linspace(0, 1, 14):
        if R.chance(t_ * .5): continue
        p = pts[0] + (pts[-1] - pts[0]) * t_ + V3(0, 0, .25 * math.sin(t_ * 5 + v0))
        ellipsoid(DT, (63.33 - R.u(0, .05), p[1] + R.u(-.1, .1), p[2] + R.u(-.22, .22)), (.06, R.u(.11, .19), R.u(.12, .2)), 0.0, mix(C["hedge"], H("#5c8a3a"), R.u(0, 1)), n=6, k=4)
for v0 in np.arange(-11.0, 6.0, .4):                                           # 담 위로 넘친 잎
    ellipsoid(DT, (63.62, YU + 3.17, v0 + R.u(-.15, .15)), (.32, .16, .26), 0.0, mix(C["hedge2"], H("#5c8a3a"), R.u(0, 1)), n=6, k=4)
sign("옛 담장", (62.9, YU + .9, 5.2), -math.pi / 2, .7, .3, bg="#3b3226", fg="#e6cf94", atlas=1)


# ════════════════════════ 난간 (높이 차가 큰 가장자리에 자동으로) ════════════════════════
LOW_ZONES = [(prep(RAMP), yRamp), (prep(ring(AMPHI_C, AMPHI_R)), flat(YP1 - .45)), (prep(ROAD.union(SIDE_E).union(SIDE_W)), yside), (prep(ROAD50), y50)]
_ZP = [(nm, prep(pg), hf) for nm, pg, hf in ZONES]
def h_near(u, v, skip):
    P = Point(u, v)
    for nm, pp, hf in _ZP:
        if nm != skip and pp.contains(P): return hf(u, v)
    for pp, hf in LOW_ZONES:
        if pp.contains(P): return hf(u, v)
    for b in BP.values():
        if b.contains(P): return None                                        # 건물 벽
    return natural(u, v)
_OPN = prep(OPEN.buffer(.25))
def auto_rails(nm, pg, hf, kind="glass", drop=.7):
    for pts in ring_pts(pg, 1.2):
        pts = pts + [pts[0]]; run = []
        def flush():
            if len(run) >= 2:
                if kind == "glass": glass_rail(W, run, hf)
                else: iron_fence(W, run, hf, h=1.15)
            run.clear()
        for a, b in zip(pts[:-1], pts[1:]):
            d = np.array(b) - np.array(a); L = np.linalg.norm(d)
            if L < 1e-6: continue
            mid = (np.array(a) + np.array(b)) / 2; n = np.array([d[1], -d[0]]) / L
            q = mid + n * .7
            if pg.contains(Point(*q)): q = mid - n * .7
            y = hf(*mid); yo = h_near(q[0], q[1], nm)
            ok = yo is not None and (y - yo) > drop and not _OPN.contains(Point(*mid))
            if ok:
                if not run: run.append(tuple(a))
                run.append(tuple(b))
            else: flush()
        flush()
for nm, pg, hf in ZONES:
    if nm in ("BEDN", "BEDS"): continue
    auto_rails(nm, pg, hf, kind="iron" if nm in ("T", "U", "N") else "glass")
glass_rail(W, [es2uv(24.0, -52.0), es2uv(24.0, -26.6)], yRamp)               # 경사로 바깥 난간
RAMP_RAIL = [es2uv(23.85, s) for s in np.linspace(-52, -26.6, 18)]

# ════════════════════════ 등 · 나무 · 걸상 ════════════════════════
def post_lamp(u, v, y, h=4.6, col=None):
    """광장 가로등: 가는 기둥 + 납작한 둥근 LED 머리(아래로 비춰요)."""
    col = C["steel2"] if col is None else col
    W.cyl((u, v), .12, .1, y, y + .14, col, seg=10)
    W.cyl((u, v), .06, .045, y + .14, y + h, col, seg=8)
    W.cyl((u, v), .055, .2, y + h, y + h + .05, col, seg=14); W.cyl((u, v), .2, .19, y + h - .06, y + h, col, seg=14, cap=False)
    a = np.linspace(0, 2 * math.pi, 15)
    for t0, t1 in zip(a[:-1], a[1:]): W.tri(V3(u, y + h - .06, v), V3(u + .17 * math.cos(t1), y + h - .06, v + .17 * math.sin(t1)), V3(u + .17 * math.cos(t0), y + h - .06, v + .17 * math.sin(t0)), C["led"])
    GLOW["lamp"].append(sp(u, y + h - .14, v))
def street_lamp(e, s, side):
    u, v = es2uv(e, s); y = yside(u, v); W.cyl((u, v), .12, .08, y, y + 8.2, C["steel2"], seg=8)
    a = V3(u, y + 8.0, v); b = V3(u - side * NE[0] * 2.4, y + 8.05, v - side * NE[1] * 2.4)       # 팔이 길 쪽으로
    W.beam(tuple(a), tuple(b), .08, .08, C["steel2"]); W.box((b[0], b[1] - .18, b[2]), (.7, .14, .32), C["steel2"])
    GLOW["lamp"].append(sp(b[0], b[1] - .25, b[2]))
for s_ in np.arange(-88, 22, 24):
    street_lamp(12.0, s_, 1); street_lamp(-12.0, s_ + 12, -1)
for (e, s_) in ((18.0, -48.0), (18.0, -33.0), (18.0, -27.2), (16.5, -2.0)): post_lamp(*es2uv(e, s_), yP0(*es2uv(e, s_)))
for (e, s_) in ((26.0, -22.0), (25.5, 4.0), (27.0, 10.5), (38.0, -40.0), (38.0, 3.0), (42.6, -30.0), (42.6, 9.0), (31.0, -35.0)): post_lamp(*es2uv(e, s_), YP1)
for (u, v) in ((-60.5, -30.0), (-60.5, 8.0), (-68.0, -12.0), (-58.0, -12.0), (-58.0, 13.0)):
    if P2.contains(Point(u, v)): post_lamp(u, v, YP2)
for (u, v) in ((-49.0, -15.0), (-49.0, 17.0), (-30.0, -15.0), (-14.5, -10.0), (-50.0, -30.0), (-30.0, -30.0), (-14.0, -30.0), (-32.0, 17.5)): post_lamp(u, v, YP3)
for (u, v) in ((10.0, -10.6), (10.0, 10.6), (28.0, -10.6), (28.0, 12.5), (47.0, -10.6), (45.0, 9.5)): post_lamp(u, v, YT, h=4.0, col=C["iron"])
for u in np.arange(-45.0, -12.0, 3.3):                                      # 잔디 북쪽 낮은 등
    box(W, u - .09, u + .09, YP3, YP3 + .75, -9.15, -8.97, C["iron"]); box(DT, u - .1, u + .1, YP3 + .6, YP3 + .68, -9.16, -8.96, C["led"])
    GLOW["ball"].append(sp(u, YP3 + .64, -9.06))
# 나무: 위 광장 남쪽 큰 느티나무, 잔디 단, 가운데 단, 길가
for u in np.arange(-48.5, -18, 6.8): tree(DT, u + R.u(-.6, .6), 18.6 + R.u(-.5, .8), R, kind="round", y=YP3, scale=R.u(1.05, 1.3))
for lw in LAWN2:
    a = lw.area; n = max(1, int(a / 90))
    for _ in range(n):
        for _t in range(20):
            x0, z0, x1, z1 = lw.bounds; q = (R.u(x0, x1), R.u(z0, z1))
            if lw.buffer(-1.5).contains(Point(q)) and abs(q[1]) > 9.0: break
        else: continue
        tree(DT, q[0], q[1], R, kind="pine" if R.chance(.35) else "round", y=YP2 + .06, scale=R.u(.55, .8))
for (e, s_) in ((30.5, -47.0), (37.5, -29.0), (29.0, 8.0), (39.5, 8.5)):
    u, v = es2uv(e, s_); tree(DT, u, v, R, kind="round", y=YP1 + .06, scale=R.u(.6, .75))
for s_ in np.arange(-86, 20, 11.0):
    for e in (11.6, -11.8):
        u, v = es2uv(e, s_ + (5.5 if e < 0 else 0))
        if ROAD50.buffer(1.5).contains(Point(u, v)) or P0.buffer(.5).contains(Point(u, v)) or (e > 0 and -24.0 < s_ < 1.0): continue   # 큰 계단 앞은 비워 길에서 성당이 보이게
        box(W, u - .6, u + .6, yside(u, v) - .02, yside(u, v) + .02, v - .6, v + .6, C["iron"])
        tree(DT, u, v, R, kind="round", y=yside(u, v), scale=R.u(.75, .9))
for (u, v) in ((10.0, 17.5), (22.0, 16.5), (2.0, 18.0), (47.0, -9.0), (60.0, 4.0), (-3.0, -16.0), (16.0, -14.0)):
    if T.contains(Point(u, v)) or UPPER.contains(Point(u, v)): tree(DT, u, v, R, kind="round", y=YT if T.contains(Point(u, v)) else YU, scale=R.u(.9, 1.15))
    elif NPARK.contains(Point(u, v)): tree(DT, u, v, R, kind="round", y=yN(u, v), scale=R.u(.8, 1.0))
for (u, v, yaw) in ((-40.0, 10.6, 0.0), (-34.5, 10.6, 0.0), (-23.5, 10.6, 0.0), (-18.0, 10.6, 0.0)): bench(W, u, v, yaw, y=YP3)
for (e, s_) in ((26.8, -27.0), (26.8, 6.0)):
    u, v = es2uv(e, s_); bench(W, u, v, yaw_f(NE[0], NE[1]) + math.pi / 2, y=YP1)
for (u, v) in ((-60.0, -20.0), (-60.0, -10.5), (-62.0, 15.0)):
    if P2.contains(Point(u, v)): bench(W, u, v, math.pi / 2, y=YP2)


# ════════════════════════ 둘레 건물 ════════════════════════
_SHOP_FC = [H(c) for c in ("#2f3b44", "#7a2f2a", "#2f5a46", "#c98a2b", "#2b4a7a")]; _DOOR_C, _MULL_C, _AWN_W = H("#26313a"), H("#3a3f44"), H("#f2efe8")
def poly_building(m, poly, floors, wall, rnd, gh=3.8, fh=3.1, win=None, frame_c=None, roof=None, shop=False, y0=None, para=.7, band=None, pitched=None):
    """OSM 윤곽 그대로 올린 건물: 층마다 창 줄, 1층 가게 유리(shop), 옥상 난간 또는 낮은 지붕(pitched = 지붕 색)."""
    poly = poly.buffer(0); ext = list(poly.exterior.coords)[:-1]
    if y0 is None: y0 = min(base(*c) for c in ext) - .2
    yg = max(h_ground(*c) for c in ext)
    H = (yg - y0) + gh + (floors - 1) * fh; top = y0 + H
    win = win if win is not None else C["glassd"]; frame_c = frame_c if frame_c is not None else tint(wall, .25)
    pts = ext + [ext[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a), np.array(b); d = b - a; L = np.linalg.norm(d)
        if L < .05: continue
        n = np.array([d[1], -d[0]]) / L
        if poly.contains(Point(*((a + b) / 2 + n * .3))): n = -n
        cw = mix(wall, shade(wall, .1), soft_t(*((a + b) / 2), .3) * .6)
        m.quad(V3(a[0], y0, a[1]), V3(b[0], y0, b[1]), V3(b[0], top, b[1]), V3(a[0], top, a[1]), cw)
        if pitched is None:                                                   # 옥상 난간(안쪽 면 포함)
            ai, bi = a - n * .25, b - n * .25
            m.quad(V3(a[0], top, a[1]), V3(b[0], top, b[1]), V3(b[0], top + para, b[1]), V3(a[0], top + para, a[1]), cw)
            m.quad(V3(ai[0], top, ai[1]), V3(bi[0], top, bi[1]), V3(bi[0], top + para, bi[1]), V3(ai[0], top + para, ai[1]), shade(cw, .1))
            m.quad(V3(a[0], top + para, a[1]), V3(b[0], top + para, b[1]), V3(bi[0], top + para, bi[1]), V3(ai[0], top + para, ai[1]), tint(cw, .15))
        if band is not None: m.quad(V3(a[0] + n[0] * .03, top - .45, a[1] + n[1] * .03), V3(b[0] + n[0] * .03, top - .45, b[1] + n[1] * .03), V3(b[0] + n[0] * .03, top - .05, b[1] + n[1] * .03), V3(a[0] + n[0] * .03, top - .05, a[1] + n[1] * .03), band)
        if L < 2.2: continue
        nw = max(1, int((L - .8) / 2.6)); o = n * .035; t_ = d / L
        for f in range(floors):
            yb = yg + (gh + (f - 1) * fh + .9 if f > 0 else (.15 if shop else 1.0))
            hh = 1.45 if f > 0 else (2.7 if shop else 1.4)
            if f == 0 and shop:
                q0, q1 = a + t_ * .4, b - t_ * .4; Lq = L - .8; nb = max(1, int(round(Lq / 2.3))); door = rnd.i(nb)
                fc = _SHOP_FC[rnd.i(5)]
                for i in range(nb):
                    g0, g1 = q0 + t_ * (Lq * i / nb + .06), q0 + t_ * (Lq * (i + 1) / nb - .06)
                    y_top = yb + (2.25 if i == door else hh - .1)
                    m.quad(V3((g0 + o)[0], yb, (g0 + o)[1]), V3((g1 + o)[0], yb, (g1 + o)[1]), V3((g1 + o)[0], y_top, (g1 + o)[1]), V3((g0 + o)[0], y_top, (g0 + o)[1]), C["glassd"] if i != door else _DOOR_C)
                    if i == door:                                                                                         # 문 위 작은 창 · 손잡이
                        m.quad(V3((g0 + o)[0], y_top + .1, (g0 + o)[1]), V3((g1 + o)[0], y_top + .1, (g1 + o)[1]), V3((g1 + o)[0], yb + hh - .1, (g1 + o)[1]), V3((g0 + o)[0], yb + hh - .1, (g0 + o)[1]), C["glassd"])
                        hp = (g0 + g1) / 2 + t_ * .25 + n * .06; m.beam((hp[0], yb + .9, hp[1]), (hp[0], yb + 1.3, hp[1]), .04, .04, C["steel2"])
                    else:
                        h0, h1 = g0 + o * 1.4, g1 + o * 1.4; m.beam((h0[0], yb + .97, h0[1]), (h1[0], yb + .97, h1[1]), .05, .05, _MULL_C)   # 가로 창살
                for i in range(nb + 1):                                                                                   # 세로 창틀
                    pm = q0 + t_ * (Lq * i / nb) + o * 1.6; m.box((pm[0], yb, pm[1]), (.1, hh, .08), _MULL_C, yaw=math.atan2(t_[0], t_[1]) - math.pi / 2)
                s0, s1 = a + t_ * .15 + n * .06, b - t_ * .15 + n * .06                                                     # 간판 띠
                m.quad(V3(s0[0], yb + hh, s0[1]), V3(s1[0], yb + hh, s1[1]), V3(s1[0], yb + hh + .62, s1[1]), V3(s0[0], yb + hh + .62, s0[1]), fc)
                e0, e1 = s0 + n * .95, s1 + n * .95                                                                         # 차양(살짝 내려앉은 천)
                aw = mix(fc, _AWN_W, .35)
                m.quad(V3(s0[0], yb + hh - .02, s0[1]), V3(s1[0], yb + hh - .02, s1[1]), V3(e1[0], yb + hh - .45, e1[1]), V3(e0[0], yb + hh - .45, e0[1]), aw)
                m.quad(V3(e0[0], yb + hh - .45, e0[1]), V3(e1[0], yb + hh - .45, e1[1]), V3(e1[0], yb + hh - .62, e1[1]), V3(e0[0], yb + hh - .62, e0[1]), fc)
                if rnd.chance(.6): WARM.append(sp(*((a + b) / 2 + n * .5)[:1], yb + 1.3, ((a + b) / 2 + n * .5)[1]))
                continue
            for i in range(nw):
                c_ = a + t_ * (L * (i + .5) / nw); ww = 1.25
                q0, q1 = c_ - t_ * ww / 2 + o, c_ + t_ * ww / 2 + o
                m.quad(V3(q0[0], yb, q0[1]), V3(q1[0], yb, q1[1]), V3(q1[0], yb + hh, q1[1]), V3(q0[0], yb + hh, q0[1]), win)
                f0, f1 = c_ - t_ * (ww / 2 + .07) + o * .6, c_ + t_ * (ww / 2 + .07) + o * .6
                m.quad(V3(f0[0], yb - .1, f0[1]), V3(f1[0], yb - .1, f1[1]), V3(f1[0], yb, f1[1]), V3(f0[0], yb, f0[1]), frame_c)
                if rnd.chance(.18): WARM.append(sp(c_[0] + n[0] * .3, yb + .7, c_[1] + n[1] * .3))
    if pitched is None:
        for t in _tris(poly): m.tri(*[V3(c[0], top, c[1]) for c in t], roof if roof is not None else shade(wall, .25))
    else:                                                                    # 낮은 모임지붕: 가운데로 솟는 삼각 면
        cx, cz = poly.centroid.x, poly.centroid.y; ridge = top + pitched[1]
        for a, b in zip(pts[:-1], pts[1:]):
            a2, b2 = np.array(a), np.array(b); c0 = np.array([cx, cz]); oa = a2 + (a2 - c0) / (np.linalg.norm(a2 - c0) + 1e-6) * .45; ob = b2 + (b2 - c0) / (np.linalg.norm(b2 - c0) + 1e-6) * .45
            m.quad(V3(oa[0], top - .1, oa[1]), V3(ob[0], top - .1, ob[1]), V3(b2[0] + (cx - b2[0]) * .55, ridge, b2[1] + (cz - b2[1]) * .55), V3(a2[0] + (cx - a2[0]) * .55, ridge, a2[1] + (cz - a2[1]) * .55), pitched[0])
        inner = [V3(c[0] + (cx - c[0]) * .55, ridge, c[1] + (cz - c[1]) * .55) for c in ext]
        for k in range(1, len(inner) - 1): m.tri(inner[0], inner[k], inner[k + 1], pitched[0])
    return top


def h_ground(u, v):
    z = zone_at(u, v)
    if z is not None: return z
    e, s = uv2es(u, v)
    if -14 <= e <= 14: return yside(u, v)
    if ROAD50.buffer(2).contains(Point(u, v)): return y50(u, v)
    return natural(u, v)


BW = {k: H(v) for k, v in dict(brick="#8f4a36", brick2="#9c5a44", cream="#e6dcc6", beige="#cdbfa6", white="#ecebe6", grey="#b8b6b0", tile="#d8d0c0", green="#5f7f5a", mint="#c9d8cc", yel="#e8c66a").items()}
poly_building(W, BP["curia"], 4, BW["brick"], R, band=C["gran"])
poly_building(W, BP["office"], 4, BW["brick2"], R, band=C["gran"])
poly_building(W, BP["bath"], 3, BW["tile"], R, shop=True)
bx, bz = BP["bath"].centroid.x + 4, BP["bath"].centroid.y; W.cyl((bx, bz), .7, .55, base(bx, bz) + 6, base(bx, bz) + 22, BW["brick2"], seg=10)
poly_building(W, BP["kinder"], 2, BW["cream"], R, band=BW["yel"], pitched=(C["roofr"], 1.6))
poly_building(W, BP["museum"], 2, BW["brick"], R, gh=4.0, fh=3.6, band=C["gran"], pitched=(C["roofg"] if False else H("#55585c"), 2.0))
poly_building(W, BP["samok"], 5, BW["beige"], R, band=BW["white"])
poly_building(W, BP["corner"], 4, BW["grey"], R, shop=True, roof=BW["green"], band=BW["green"])
poly_building(W, sbox(2.0, -25.0, 16.0, -17.5), 2, BW["white"], R, pitched=(C["roofr"], 1.9), y0=yN(2, -25) - .3)       # 성당 북쪽 흰 건물(붉은 지붕)
# 우현로 서쪽 가게 줄, 50번길 북쪽 동쪽 가게 줄 (앞면 = 길 쪽)
def shop_row(e_front, s0, s1, face, skip=()):
    s_ = s0
    while s_ < s1:
        w = R.u(7.0, 11.0)
        if s_ + w > s1: break
        sc = s_ + w / 2
        if not any(a <= sc <= b for a, b in skip):
            dpt = R.u(9.0, 11.5); fl = R.i(4) + 2; b = Mesh(); shop_building(b, w, dpt, fl, R)
            u, v = es2uv(e_front, sc); y = yside(u, v) - .02
            yw = math.atan2(face * NE[0], face * NE[1])                       # 로컬 +z(앞) 가 길 쪽
            place(W, b, u, y, v, yw)
            b2 = Mesh(); b2.box((0, -3.0, -dpt / 2), (w, 3.0, dpt), shade(H("#9a948a"), .1)); place(W, b2, u, y, v, yw)
        s_ += w + R.u(0.0, 1.0)
shop_row(-14.0, S_N + 2, S_S - 1, +1, skip=((-68.5, -64.0),))
shop_row(14.0, S_N + 2, -63.0, -1)


# ════════════════════════ 성당 본체 (tools/dapdong_cathedral.py, 같은 좌표) ════════════════════════
CAT = DC.build()
OUT, INNER, CEIL = CAT["out"], CAT["inner"], CAT["ceil"]
ART = [dict(art="dapdong", at=[round(float(x), 3) for x in a["at"]], w=round(float(a["w"]), 3), h=round(float(a["h"]), 3), yaw=round(float(a["yaw"]), 4),
            uv=[round(float(x), 5) for x in DG.uv(a["name"])], glow=1) for a in CAT["art"]]
L_ = CAT["lamps"]
GLOW["shop"] = GLOW.get("shop", [])
for a_ in CAT["art"]:                                                          # 밤: 색유리 창 바깥에 따뜻한 빛(안의 불이 비쳐 나와요)
    if "out" not in a_: continue                                               # 안쪽 높은 둥근 창(지붕 속)은 바깥에서 안 보여요
    o_ = a_["out"]; n_ = 2 if a_["h"] > 2.2 else 1
    for j_ in range(n_):
        yy_ = o_[1] + (j_ - (n_ - 1) / 2) * a_["h"] * .42
        (GLOW["lamp"] if a_["name"] == "rose" else GLOW["shop"]).append(sp(o_[0], yy_, o_[2]))
_cu = (DC.TF + 4.0) / 2
for (bu_, bv_) in ((DC.TF - .3, -.52), (DC.TF - .3, .52), (4.3, -.52), (4.3, .52), (_cu - .52, DC.TW + .3), (_cu + .52, DC.TW + .3), (_cu - .52, -DC.TW - .3), (_cu + .52, -DC.TW - .3)):
    GLOW["shop"].append(sp(bu_, 16.9, bv_))                                    # 종탑 비늘살 창
for sv_ in (-1, 1): GLOW["lamp"].append(sp((DC.SX0 + DC.SX1) / 2, 11.85, sv_ * (DC.SV0 + DC.SV1) / 2))   # 옆 탑 꼭대기 등
GLOW["lamp"].append(sp(_cu, 22.6, 0.0))                                          # 가운데 탑 등
GLOW["lamp"] += [sp(*p) for p in L_.get("in", [])]
GLOW["red"] += [sp(*p) for p in (L_["red"] if isinstance(L_.get("red", [None])[0], (list, tuple)) else [L_["red"]])] if "red" in L_ else []
for k in ("bell", "cross"):
    if k in L_: GLOW["ball"].append(sp(*L_[k]))
# 성당 안 기도하는 사람 몇 (앉은 모습)
SH = ["#3f4a5a", "#6b4f3a", "#2f3b4c", "#8a8f99", "#5a3b4a", "#e9edf2"]
for (u, v) in ((12.15, -1.6), (16.9, 2.2), (21.65, -2.4), (25.45, 1.4), (14.05, 2.6), (28.3, -1.9)):
    seated_person(INNER, u, DC.FLOOR + .45, v, 0.0, H(R.pick(SH)), H(R.pick(["#2f3b4c", "#4a5568", "#6b4f3a"])), skin=SKIN[R.i(3)], hair=HAIR[R.i(4)])

# ════════════════════════ 사람 · 자동차 ════════════════════════
for (u, v, yw) in ((-20.0, 11.6, math.pi / 2), (-36.0, 12.0, math.pi / 2), (-28.0, -2.0, 0.0), (-3.6, 4.6, math.pi), (-3.4, -6.0, .4), (30.0, 9.0, math.pi / 2),
                   (8.0, 14.0, 2.6), (-44.0, -20.0, 1.0)):
    crowd_person(W, u, v, yw, R, y=YT if u > -5.1 else (zone_at(u, v) if zone_at(u, v) is not None else YP3))
for (e, s_, yw) in ((30.0, -15.5, math.pi), (33.0, -6.0, .5), (17.0, -10.0, 1.2), (20.0, -44.0, 2.0)):
    u, v = es2uv(e, s_); crowd_person(W, u, v, yaw_f(-NE[0], -NE[1]) + yw * .2, R, y=zone_at(u, v) if zone_at(u, v) is not None else YP1)
for (k, z, sh_, pa_) in ((1, 2.1, "#d9534f", "#2f3b4c"), (1, 2.75, "#f2efe8", "#4a5568"), (2, 6.0, "#3f7cc0", "#2b2e31"), (0, 7.3, "#f0b429", "#6b4f3a"), (3, 4.4, "#7a5ea8", "#2f3b4c")):
    p_ = F2.p(k * .9 + .2, YP1 + .45 * (k + 1), z)                                # 계단공원에 앉아 쉬는 사람
    seated_person(W, p_[0], p_[1], p_[2], yaw_f(-NE[0], -NE[1]), H(sh_), H(pa_), skin=SKIN[R.i(3)], hair=HAIR[R.i(4)])
WR = Rand(77)
add_walkers(PARTS, [(*es2uv(11.4, -88.0), yaw_f(DS[0], DS[1]), 104.0), (*es2uv(10.7, -40.0), yaw_f(DS[0], DS[1]), 55.0), (*es2uv(-11.8, -80.0), yaw_f(DS[0], DS[1]), 95.0)], WR, y=ry(-40) + .15, prefix="dw", ground=True)
add_walkers(PARTS, [(-46.0, 12.0, 0.0, 33.0), (-44.0, -14.0, 0.0, 28.0), (-50.0, 6.0, -math.pi / 2, 0.01)][:2], WR, y=YP3, prefix="dp", ground=True)
add_walkers(PARTS, [(-1.0, 12.5, 0.0, 28.0), (2.0, -9.8, 0.0, 44.0)], WR, y=YT, prefix="dt", ground=True)
add_walkers(PARTS, [(*es2uv(28.5, -40.0), yaw_f(DS[0], DS[1]), 30.0)], WR, y=YP1, prefix="d1", ground=True)
add_walkers(PARTS, [(*es2uv(16.5, -50.0), yaw_f(DS[0], DS[1]), 40.0)], WR, y=yS1, prefix="d0", ground=True)
CAR = {}
for nm, kind, col in (("sedan_w", "sedan", "#e9e8e4"), ("sedan_k", "sedan", "#2b2d31"), ("sedan_s", "sedan", "#a9adb3"), ("suv_b", "suv", "#3a4f6b"),
                      ("suv_w", "suv", "#d9d7d0"), ("taxi", "taxi", "#e98a2a"), ("bus", "bus", "#2f8fd0"), ("bus_g", "bus", "#3e9a5a")):
    m_ = Mesh(); car(m_, kind, H(col)); CAR[nm] = m_
def road_y(s):
    if S_N <= s <= S_S: return ry(s)
    s0 = S_N if s < S_N else S_S; t = min(1.0, abs(s - s0) / 25.0)
    return ry(s0) + (gnd(*es2uv(0, s)) - ry(s0)) * t
for li, (e, sgn, names, spd) in enumerate(((-7.1, 1, ["bus", "sedan_w", "taxi", "suv_b"], 8.5), (-2.45, 1, ["sedan_k", "suv_w", "sedan_s", "taxi", "sedan_w"], 10.5),
                                          (2.45, -1, ["sedan_s", "taxi", "sedan_w", "suv_b", "sedan_k"], 11.0), (7.1, -1, ["bus_g", "sedan_k", "suv_w", "taxi"], 8.0))):
    ss = np.arange(-190.0, 121.0, 6.0)[::sgn]
    path = [[*(round(c, 2) for c in (es2uv(e, s)[0],)), round(road_y(s) + .02, 2), round(es2uv(e, s)[1], 2)] for s in ss]
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(path[0]), 0.0, {"kind": "drive", "path": path, "speed": spd, "phase": (j + .37 * li) / len(names),
                      "half": 5.5 if nm.startswith("bus") else 2.3, "lane": li, "stop": None, "zone": None}))
# 세워 둔 차 (성당 북쪽 주차장, 위 광장 북쪽 버스 대는 곳)
for k in range(8):
    u0 = 11.3 + k * 2.6
    if k % 3 == 2: continue
    nm = R.pick(["sedan_w", "sedan_k", "sedan_s", "suv_b", "suv_w"]); place(W, CAR[nm], u0, yN(u0, -22.0), -22.0, math.pi / 2 + R.u(-.04, .04))
for k in range(6):
    u0 = 11.3 + k * 2.6; nm = R.pick(["sedan_w", "sedan_k", "sedan_s", "suv_w"]); place(W, CAR[nm], u0, yN(u0, -34.5), -34.5, -math.pi / 2 + R.u(-.04, .04))
bus_y = Mesh(); car(bus_y, "bus", H("#f2c230")); place(W, bus_y, -30.0, YP3, -28.0, 0.0)
place(W, CAR["sedan_w"], -42.0, YP3, -22.5, math.pi / 2); place(W, CAR["suv_b"], -38.5, YP3, -22.5, math.pi / 2)

# ════════════════════════ 자리 · 글자판 · 밤 ════════════════════════
SPOTS = {k: sp(*v) for k, v in CAT["spots"].items()}
SPOTS.update({
    "stairs": sp(-12.6, YP3, 0.0), "plaza": sp(-30.0, YP3, 12.0),
    "harbor": sp(-50.4, YP3, -14.0), "towers": sp(-4.2, YT, 6.4), "bell": sp(4.0, YT, -10.2),
    "brick": sp(20.0, YT, 9.4), "rearwall": sp(60.5, YU, 0.0), "museum": sp(44.0, YT, 12.8),
})
SPOTS["start"] = [round(es2uv(11.6, -9.3)[0], 2), round(yside(*es2uv(11.6, -9.3)), 2), round(es2uv(11.6, -9.3)[1], 2)]
SPOTS["memorial"] = [round(es2uv(30.2, -23.0)[0], 2), YP1, round(es2uv(30.2, -23.0)[1], 2)]
PEEK = [("peek-towers", "탑 올려다보기", "towers", [1.0, 0.0, -.25], "탑 앞에 서 보자!", "세 탑 꼭대기를 올려다봐! 가운데 탑에 종이 있어.", .42),
        ("peek-altar", "제대 바라보기", "pew", [1.0, 0.0, 0.0], "성당 가운데 길로 가 보자!", "제대와 색유리 창을 봐! 햇빛이 유리를 지나 알록달록해.", .08)]
SEATS = []
for pid, lab, at_, lk, go, hint, tilt in PEEK:
    if at_ not in SPOTS: continue
    SPOTS[pid] = SPOTS[at_]
    SEATS.append({"id": pid, "label": lab, "board": pid, "at": pid, "look": lk, "tilt": tilt, "dur": 12, "near": 2.4, "quick": True,
                  "go": go, "hint": hint + " (화면을 누르면 그만 봐요)", "done": "다 봤다! 계속 둘러보자."})
NIGHT = {"glow": {k: v for k, v in GLOW.items() if v}, "warm": WARM[:60],
         "spots": [{"at": [-8.2, -.9, -8.4], "to": [0.0, 15.0, -3.0], "color": "#ffd9a0", "power": 1.0},   # 계단 아래에서 올려 비춰요(아래가 밝고 위로 갈수록 은은)
                   {"at": [-8.2, -.9, 8.4], "to": [0.0, 15.0, 3.0], "color": "#ffd9a0", "power": 1.0}]}
extras = {"seats": SEATS, "water": -50.0, "minWalkY": -14.0, "cell": 0.5, "spots": SPOTS, "ground": False, "backdrop": "none",
          "camCollide": True, "camMax": 14.0, "signs": SIGNS + ART, "night": NIGHT}


def save_all(out):
    groups = [(W, "dapdong-walk", "1"), (WA, "dapdong-walkamphi", "0"), (OUT, "dapdong-church", "1"), (INNER, "dapdong-walkin", "1"), (DT, "dapdong-nowalk-detail", "1"), (CEIL, "dapdong-nowalk-ceil", "0")]
    bake = {n: b for _, n, b in groups}; p0 = glbkit._pack
    def tuned(mesh, name):
        os.environ["GLB_BAKE"] = bake.get(name.rsplit(" ", 1)[0], "1"); os.environ["GLB_AO_POINTS"] = "700000"
        return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, 200.0) for m, n, _ in groups if len(m.i)], out, "dapdong-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "dapdong-movers.glb"), "dapdong movers", extras)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dapdong.glb"
    for n_, m_ in (("walk", W), ("church", OUT), ("in", INNER), ("detail", DT), ("ceil", CEIL)): print("tris", n_, len(m_.i) // 3)
    save_all(out)
    print("spots", SPOTS); print("signs", len(SIGNS), "art", len(ART)); print("harborAt", [round(x, 4) for x in HARBOR_AT]); print("cut", [[round(a, 2), round(b, 2)] for a, b in CUT_Q]); print("drop", [list(q) for q in DROP_Q])
