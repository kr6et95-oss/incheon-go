"""답동성당 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-19 두 번째 판 — 실제 사진·항공사진과 다시 대조)

우현로 보도 → 앉는 큰 계단과 벽돌 담 → 흰 옹벽 뒤 경사로·남쪽 계단 → 첫 단 → 벽돌 축 계단 두 번 → 위 광장 → 성당 앞 화강석 계단 → 성당 안.
자료:
  - 성당 본체: tools/dapdong_cathedral.py (실측 도면 사진, 위키미디어 공용·인천투어 사진)
  - 광장 칸의 자리·높이: 지도 서비스의 항공사진·거리 사진을 좌표로 바꿔 눈으로 재고(우현로 s=-31 에서 성당 문 앞까지 18.3 m), 2023~2025년 사진과 대조했어요.
    (사진·항공사진은 치수와 색을 재는 데만 썼고 그림을 옮겨 담지 않았어요.)
  - 길·둘레 건물 윤곽: tools/data/harbor_osm.json (OpenStreetMap 기여자, ODbL), 먼 땅: tools/data/harbor_dsm.npz (Copernicus GLO-30 DSM)
좌표(성당 기준, 미터): x = u = 성당 정면(서쪽 벽 바깥면)에서 제단 쪽(동남동)으로, z = v = 정면에서 볼 때 오른쪽(남남서), y = 위.
  y = 0 은 성당 문 앞 화강석 단. 이 파일에서 h = 우현로(s = -31) 길바닥에서 잰 높이(m), y = h - 18.3. 길 좌표: e = 길 가운데에서 동쪽(언덕 쪽), s = 길을 따라 남쪽.
먼 풍경은 차이나타운 장면의 harbor.glb 를 이 좌표로 돌려 놓고 이 장면 자리만 잘라서 써요(world.js harborAt / harborCut / harborDrop).
색에는 재질 번호가 붙어 있어요(dapdong_kit.M) — walk-3d.js 의 churchSurface 가 벽돌·타일·판석 무늬를 실제 크기로 그려요.
묶음: walk(바깥, 그늘 굽기) · church(성당 바깥) · in(성당 안, 지붕 없이 굽기) · nowalk-ceil(천장, 굽지 않음) · nowalk-detail(잔손질·등)
사용: python -B tools/make_walk_dapdong.py assets/walk/dapdong.glb   (움직이는 조각은 같은 폴더의 dapdong-movers.glb)
"""
import os, sys, math, json
import numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box as sbox
from shapely.ops import unary_union, triangulate
from shapely.prepared import prep
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import glbkit
from glbkit import Mesh, hexcol, save_parts, save_tile_groups
from figures import standing_person, seated_person, sphere, lathe, ellipsoid, flat, SKIN, HAIR
from walkkit import Rand, add_walkers, place, crowd_person, car, shop_building, soft_t, bench
from dapdong_kit import M, mix, shade, tint, _keep
import dapdong_cathedral as DC
import dapdong_glass as DG

H = hexcol
R = Rand(1897)
W, WA, OUTX, DT = Mesh(), Mesh(), Mesh(), Mesh()                             # 바깥 · 바깥(그늘 안 굽기) · (예비) · 잔손질
PN = Mesh()                                                                  # 맑은 유리(난간·지붕). 투명도 = 번호 / 255, 게임에서 비치는 재질로 바꿔 줘요
PARTS, SIGNS = [], []
GLOW = {"lamp": [], "red": [], "ball": [], "shop": []}
WARM = []
TREES, BUSHES = [], []                                                       # 잎이 있는 것: walk-foliage.js 가 세워요 (extras.foliage)
KIND = {k: i for i, k in enumerate(("zelkova", "pine", "cherry", "blossom", "maple", "redmaple", "ginkgo", "plane", "bonsai", "ginkgot", "oldpine"))}
BUSH = {k: i for i, k in enumerate(("azalea", "shrub", "hedge", "grass", "bed", "planter"))}
def plant(u, v, y, h, kind="zelkova"): TREES.append([round(float(u), 2), round(float(y), 2), round(float(v), 2), round(float(h), 2), KIND[kind]])
HUES = {"azalea": ("#e2728f", "#d9577c", "#ee9db0"), "bed": ("#f2cf4a", "#e9bd38", "#f6dd7a")}      # 꽃빛: 철쭉은 분홍, 잔디 가 낮은 꽃은 노랑
def bush(u, v, y, r=.5, ratio=.9, kind="shrub", hue=None): hue = hue or (HUES[kind][int(abs(u * 37 + v * 91)) % 3] if kind in HUES else None); BUSHES.append([round(float(u), 2), round(float(y), 2), round(float(v), 2), round(float(r), 2), round(float(ratio), 2), BUSH[kind]] + ([hue] if hue else []))

# ── 높이 자료 ────────────────────────────────────────────────────────────────
T0 = 18.3                                                                    # 우현로(s=-31) → 성당 문 앞 높이 차
def Y(h): return h - T0
D = json.load(open(os.path.join(HERE, "data", "harbor_osm.json"), encoding="utf-8"))
_Z = np.load(os.path.join(HERE, "data", "harbor_dsm.npz")); _DSM = _Z["h2"].astype(float) / 2 - 6.0
def _gridval(A, x, z):
    u = ((126.618 + np.asarray(x, float) / 88330) - float(_Z["lon0"])) * 3600 - .5; v = (float(_Z["lat0"]) - (37.4755 - np.asarray(z, float) / 110980)) * 3600 - .5
    u = np.clip(u, 0, A.shape[1] - 1.001); v = np.clip(v, 0, A.shape[0] - 1.001); i = u.astype(int); j = v.astype(int); u = u - i; v = v - j
    return A[j, i] * (1 - u) * (1 - v) + A[j, i + 1] * u * (1 - v) + A[j + 1, i] * (1 - u) * v + A[j + 1, i + 1] * u * v
def _filt(A, r, f):
    P = np.pad(A, r, mode="edge"); return f([P[r + a:r + a + A.shape[0], r + b:r + b + A.shape[1]] for a in range(-r, r + 1) for b in range(-r, r + 1)])
_GND = _filt(_filt(_DSM, 2, lambda L: np.min(L, 0)), 2, lambda L: np.mean(L, 0))      # make_harbor_view.py 와 같은 땅(먼 풍경과 가장자리가 맞아요)
ORG = np.array([1031.6, 486.8]); AX = np.array([0.9933, 0.1155]); AX /= np.linalg.norm(AX); BX = np.array([-AX[1], AX[0]]); Y0 = 24.73
def to_global(u, v): p = ORG + u * AX + v * BX; return float(p[0]), float(p[1])
def to_local(x, z): d = np.array([x, z]) - ORG; return float(d @ AX), float(d @ BX)
def gnd(u, v): return float(_gridval(_GND, *to_global(u, v))) - Y0                     # 먼 풍경 땅 높이(이 장면 좌표)
HARBOR_AT = [*(-np.array([ORG @ AX, ORG @ BX])).tolist(), math.atan2(AX[1], AX[0]), -Y0]     # three.js: 위치(x, z) + rotation.y + 높이

# ── 우현로(길 좌표) ─────────────
Q0 = np.array([-125.4, 0.0]); DS = np.array([-0.3432, 0.9393]); NE = np.array([0.9393, 0.3432])
def es2uv(e, s): p = Q0 + e * NE + s * DS; return float(p[0]), float(p[1])
def uv2es(u, v): d = np.array([u, v]) - Q0; return float(d @ NE), float(d @ DS)
_ss = np.linspace(-95, 35, 27); _ry = np.array([gnd(*es2uv(0, s)) for s in _ss]); _fit = np.polyfit(_ss, _ry, 1)
def ry(s): return float(np.polyval(_fit, s))                                                # 길 높이(곧은 비탈)
S_N, S_S = -92.0, 42.0                                                                      # 길을 만드는 범위(s)
E_W = -28.0                                                                                 # 길 서쪽 가게 줄 뒤 끝(e)
V_N, V_S, U_E = -82.0, 62.0, 64.0                                                           # 잘라 내는 자리: 북·남 끝(v), 동쪽 끝(u)
def e_line_u(e, v):
    """길과 나란한 줄 e 위에서 v 자리의 u."""
    s = (v - Q0[1] - e * NE[1]) / DS[1]; return float(Q0[0] + e * NE[0] + s * DS[0])
CUT_Q = [(e_line_u(E_W, V_N), V_N), (U_E, V_N), (U_E, V_S), (-88.0, V_S), (-163.07, 21.5)]   # 먼 풍경에서 지우는 자리(볼록 다각형)
CUT_P = Polygon(CUT_Q)
DROP_Q = [tuple(round(c, 2) for c in q) for q in list(CUT_P.buffer(-1.5, join_style=2).exterior.coords)[:-1]]   # 먼 풍경 건물을 통째로 빼는 자리(가장자리에 살짝 걸친 건 남겨요)

# 번호 없는 색(아스팔트·잔디·차선·유리)은 게임의 항구 재질이 색을 보고 무늬를 골라요. 나머지는 재질 번호를 붙여요.
C = {k: H(v) for k, v in dict(lane="#e9e8e2", ylane="#d9a93a", soil="#7f6d60", soil2="#615046", glass="#7fa6b8", glassd="#3f5664").items()}
C.update(asph=M("#84817a", "asph"), asph2=M("#8b8880", "asph2"))                  # 둘레 동네(make_town.py)와 같은 아스팔트
PANES = []                                                                     # 창유리 자리: 둘레 동네의 벽(walk-town.js)이 방 안과 비친 하늘을 그려요 → tools/data/town_skin_dapdong.json
C.update({k: M(v, mt) for k, (v, mt) in dict(
    curb=("#b9b5aa", "stone"), lawn=("#8fa64e", "turf"), lawn2=("#76913f", "turf"), walk=("#cdc9c1", "slab"), walk2=("#c1bdb5", "slab"), tact=("#c99a34", "plain"), blue=("#4aa3d6", "plain"),
    slab=("#d3d5d4", "slab"), slab2=("#c5c8c8", "slab"), slab3=("#b1b3b1", "slab"), dark=("#6d6b68", "slab"), bpave=("#a35a45", "bpave"), bpave2=("#8f4c3a", "bpave"), brown=("#7d5f4c", "bpave"),
    gran=("#e3e7ea", "rstep"), gran2=("#9ea8b1", "rstep"), gstep=("#d9d8d1", "step"), gstep2=("#b3b1a8", "step"), gwall=("#b9b09c", "ashlar"), seat=("#9ea8b1", "plain"),
    panel=("#c6ced7", "panel"), panel2=("#b9c2cc", "panel"), span=("#c3ccd5", "spanel"), vpan=("#c8d0d8", "vpanel"), vpan2=("#bac3cc", "vpanel"), gfloor=("#93a0a9", "plain"), perf=("#b4b9ba", "plain"), tfr=("#7fb0b0", "plain"), tgl=("#b4dcda", "stucco"), tgl2=("#a5d0d0", "stucco"), stripe=("#8e979c", "plain"), cone=("#dd5a2b", "plain"), wpaint=("#e4e5e2", "plain"), white=("#eeede8", "plain"), cope=("#e2e6e9", "stone"), wtile=("#c9d1d9", "gtile"), wcol=("#dde4ea", "spanel"), conc=("#b7b5ae", "stucco"), conc2=("#a19f98", "stucco"),
    rust=("#9c6653", "rust"), rust2=("#885748", "rust"), rcap=("#7c5246", "plain"), rubble=("#8f8a7f", "rubble"), block=("#a39d90", "ashlar"),
    steel=("#cdd6db", "plain"), steel2=("#a3adb3", "plain"), iron=("#2b2e31", "plain"), iron2=("#474c50", "plain"), corten=("#8f4737", "plain"), slat=("#45271f", "hwood"), slat2=("#523026", "hwood"), timber=("#a77d55", "hwood"), timber2=("#8a6342", "hwood"),
    bronze=("#5a4a32", "plain"), led=("#fff3c8", "plain"), marble=("#eeebe3", "stone"), marble2=("#dcd8cf", "stone"), paint=("#e8e3d6", "plain"), pgreen=("#b9d3c4", "plain"), pgreen2=("#9fc0af", "plain"),
    roofr=("#9a3b2e", "tiles"), roofd=("#6e2f2a", "tiles"), roofg=("#5f7f5a", "tiles"), roofb=("#3f6ea3", "tiles"), roofn=("#7a5138", "tiles"), dk=("#26282a", "plain"), black=("#1c1d1f", "plain"),
).items()})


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
        if col is C["glassd"] and z1 - z0 < .061 and y1 - y0 > .5 and m is not DT:
            big = y1 - y0 > 1.75 and x1 - x0 > 1.0; n = max(1, int(round((x1 - x0) / 1.4))) if big else 1
            for zz, sg in ((z1, 1), (z0, -1)):
                a, b = self.uv(x0, zz), self.uv(x1, zz); t = np.array(b) - np.array(a); a, b = (a, b) if np.array([-t[1], t[0]]) @ self.b * sg > 0 else (b, a); PANES.append([round(a[0], 3), round(a[1], 3), round(b[0], 3), round(b[1], 3), round(float(y0), 3), round(float(y1), 3), 18 if big else 17, n])
            return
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
    for t in shapely.constrained_delaunay_triangles(poly).geoms:                                      # 오목한 조각도 변을 지켜 나눠요
        if t.area > 1e-7: out.append(list(t.exterior.coords)[:3])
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
        n = np.array([-d[1], d[0]]) / L; ya, yb = hf(*a), hf(*b); ex = d / L * (.035 if L < .8 else 0.0); a, b = tuple(np.array(a) - ex), tuple(np.array(b) + ex)   # 굽은 자리는 조각을 조금 겹쳐 틈이 없게
        q = [np.array(a) - n * (w / 2 + out), np.array(b) - n * (w / 2 + out), np.array(b) + n * (w / 2 + out), np.array(a) + n * (w / 2 + out)]
        Yq = (ya, yb, yb, ya)                                                  # 비탈에서는 갓도 함께 기울어요
        for k in range(4): p0, p1, y0, y1 = q[k], q[(k + 1) % 4], Yq[k], Yq[(k + 1) % 4]; m.quad(V3(p0[0], y0 - h * .4, p0[1]), V3(p1[0], y1 - h * .4, p1[1]), V3(p1[0], y1 + h, p1[1]), V3(p0[0], y0 + h, p0[1]), col)
        m.quad(*[V3(p[0], y + h, p[1]) for p, y in zip(q, Yq)], col)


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


def h2w(hf): return lambda u, v: Y(hf(u, v))
def clamp01(t): return min(max(t, 0.0), 1.0)
def SFpoly(e0, e1, s0, s1): return Polygon([es2uv(e0, s0), es2uv(e1, s0), es2uv(e1, s1), es2uv(e0, s1)])
def ring(c, r, n=48): return Point(c).buffer(r, resolution=max(8, n // 4))
def flat(y): return lambda u, v: y
def soft2(c1, c2, sc=1.0): return lambda u, v: mix(c1, c2, soft_t(u, v, sc))
def jitc(c, k=.05): return _keep(c, np.clip(np.asarray(c, float) * (1 + R.u(-k, k)), 0, 1))
def yside(u, v): return ry(uv2es(u, v)[1]) + .15     # 길가 보도
HALF = lambda f: Polygon(f)                                                  # (u, v) 반평면 대신 큰 다각형
BIG = 400.0
U_LT = lambda u: sbox(-BIG, -BIG, u, BIG)
V_LT = lambda v: sbox(-BIG, -BIG, BIG, v)
V_GT = lambda v: sbox(-BIG, v, BIG, BIG)
GLS = glbkit.tagged(H("#b4e2e0"), 62)                                        # 난간 유리(투명도 .24)
GLR = glbkit.tagged(H("#b9cbca"), 196)                                       # 지붕 유리(투명도 .77, 흐린 유리)
GLD = glbkit.tagged(H("#41565c"), 120)                                       # 어두운 창유리(투명도 .47)
def tube_rail(m, pts, hf, h=.92, rows=(1.0, .55), post=2, col=None):
    """유리 없는 가는 스테인리스 난간: 기둥과 가로대뿐. pts 는 촘촘히, 기둥은 post 칸마다."""
    col = C["steel"] if col is None else col
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        ya, yb = hf(*a), hf(*b)
        if k % post == 0: m.beam((a[0], ya - .07, a[1]), (a[0], ya + h, a[1]), .038, .038, col)
        for r in rows: t = .046 if r == 1.0 else .026; m.beam((a[0], ya + h * r, a[1]), (b[0], yb + h * r, b[1]), t, t, col)
    a = pts[-1]; m.beam((a[0], hf(*a) - .07, a[1]), (a[0], hf(*a) + h, a[1]), .038, .038, col)
def glass_rail(m, pts, hf, h=1.1, post=1.5, top_col=None, glass_col=None, mid=False):
    """맑은 유리 난간: 스테인리스 기둥·손잡이 사이에 옅은 풀빛 유리판. 걷기 지도에서는 손잡이와 기둥이 벽이 되어 떨어지지 않게 막아요."""
    col = C["steel"] if top_col is None else top_col; col2 = C["steel2"]; P = edge_run(pts, post)
    for a, b in zip(P[:-1], P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-3: continue
        ya, yb = hf(*a), hf(*b); m.beam((a[0], ya + h, a[1]), (b[0], yb + h, b[1]), .05, .045, col); m.beam((a[0], ya - .07, a[1]), (a[0], ya + h, a[1]), .042, .042, col2)
        m.beam((a[0], ya + .16, a[1]), (b[0], yb + .16, b[1]), .025, .025, col2)
        if mid: m.beam((a[0], ya + .72, a[1]), (b[0], yb + .72, b[1]), .035, .035, col)
        if L > .3:
            t = .07 / L; q = lambda k, y0: (a[0] + (b[0] - a[0]) * k, ya + (yb - ya) * k + y0, a[1] + (b[1] - a[1]) * k); PN.quad(q(t, .17), q(1 - t, .17), q(1 - t, h - .09), q(t, h - .09), GLS if glass_col is None else glass_col)
    a = P[-1]; m.beam((a[0], hf(*a) - .07, a[1]), (a[0], hf(*a) + h, a[1]), .042, .042, col2)
# 간판 이름은 지어내지 않아요: 그 자리의 실제 가게(소상공인시장진흥공단 상가정보, 2026-09)로 바꾸고, 자료에 없으면 비워요
REAL_NAME = {"설비 · 수리 · 인테리어": "", "세탁": "", "수선": "", "신포 페인트": "", "페인트": "", "성물 · 초 · 묵주": "세실리아성물센타", "가정의학과 의원": "연세참가정의학과의원", "소아과 · 내과 · 치과": "", "우현 메디컬": "", "동네 약국": "건강한21세기약국", "안경점": "참좋은안경", "맑은 안과 의원": "다본안과",
             "바느질 한복": "", "신포 빵집": "파리바게뜨 신포시장점", "카페 우현": "", "전집 · 백반": "", "우현 공인중개사": "신포과자점", "피아노 교실": "아트뮤직실용음악학원", "동네 머리방": "가온헤어", "우현 치과": "다비치 신포"}
def letters(t, F, x0, x1, y0, y1, z, fg="#26282c", **kw):
    t = REAL_NAME.get(t, t)
    if not t: return
    """벽에 글자만 바로 붙여요(바탕 없이). F 틀의 x0→x1 이 글의 왼쪽→오른쪽, z = 벽 앞면."""
    q = [F.p(x0, y0, z), F.p(x1, y0, z), F.p(x1, y1, z), F.p(x0, y1, z)]; c = (q[0] + q[2]) / 2
    sign(t, c, 0.0, round(abs(x1 - x0), 3), round(y1 - y0, 3), bg="#d3d4d2", fg=fg, atlas=1, road=[[round(float(v), 3) for v in p] for p in q], **kw)
def disc(m, F, x, y, z, r, col, seg=20):
    c = F.p(x, y, z); p = lambda a: F.p(x + r * math.cos(a), y + r * math.sin(a), z)
    for k in range(seg): m.tri(c, p(2 * math.pi * k / seg), p(2 * math.pi * (k + 1) / seg), col)
def soffit(m, poly, hf, col, step=3.0):
    """판 밑면(아래를 봐요) — 걷기 지도가 바닥으로 세지 않게 뒤집어 그려요."""
    x0, z0, x1, z1 = poly.bounds
    for i in range(int((x1 - x0) / step) + 1):
        for j in range(int((z1 - z0) / step) + 1):
            for pc in _pieces(sbox(x0 + i * step, z0 + j * step, x0 + (i + 1) * step, z0 + (j + 1) * step).intersection(poly)):
                for t in _tris(pc):
                    P = [V3(a[0], hf(a[0], a[1]), a[1]) for a in t]
                    if np.cross(P[1] - P[0], P[2] - P[0])[1] > 0: P = [P[0], P[2], P[1]]
                    m.tri(*P, col)
def wall_run(m, pts, lo, hi, col, seg=2.0):
    """꺾은선 pts 를 따라 선 벽 면: lo(u, v) → hi(u, v) (장면 높이)."""
    P = edge_run(pts, seg)
    for a, b in zip(P[:-1], P[1:]): m.quad(V3(a[0], lo(*a), a[1]), V3(b[0], lo(*b), b[1]), V3(b[0], hi(*b), b[1]), V3(a[0], hi(*a), a[1]), col)


# ════════════════════════════ 자리와 높이 ════════════════════════════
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
BP["annex"] = sbox(-28.0, -46.5, -18.0, -35.0); BP["hut"] = sbox(5.5, -20.2, 20.5, -15.4)
for _B in D["buildings"]:                                                    # 남쪽 학교·강당과 그 동쪽 건물(먼 풍경에서 통째로 빠지는 것들)
    _q = Polygon([to_local(*p) for p in _B[4]]).buffer(0); _c = _q.centroid
    if 1500 < _q.area < 1700 and -70 < _c.x < -40 and 50 < _c.y < 80: BP["school"] = _q
    if 1000 < _q.area < 1200 and 0 < _c.x < 15 and 40 < _c.y < 65: BP["gym"] = _q
    if 1300 < _q.area < 1400 and 60 < _c.x < 90 and 60 < _c.y < 80: BP["south2"] = _q

# 우현로50번길(성당 북쪽 오르막 골목)
_P50 = [(*es2uv(9.0, -59.5), .80), (-81.8, -50.9, 2.0), (-70.0, -54.7, 2.45), (-58.5, -58.4, 2.8), (-44.3, -62.9, 3.15), (-31.3, -67.0, 4.8), (-8.0, -64.9, 8.6), (16.5, -60.0, 12.6), (29.7, -54.5, 14.6), (42.8, -47.9, 15.7), (47.4, -44.5, 15.95), (61.4, -34.1, 16.7), (75.0, -26.0, 17.0)]
def L50v(u): return float(np.interp(u, [p[0] for p in _P50], [p[1] for p in _P50]))
L50 = LineString([(a, b) for a, b, _ in _P50]); _l50s = np.array([L50.project(Point(a, b)) for a, b, _ in _P50]); _l50y = np.array([Y(c) for _, _, c in _P50])
def y50(u, v):                                                                # 어귀에서는 우현로 높이로 매끈하게 이어져요
    y = float(np.interp(L50.project(Point(u, v)), _l50s, _l50y)); e, s = uv2es(u, v); k = clamp01((18.0 - e) / 8.5) if s > -75 else 0.0; a_ = clamp01((s + 59.5) / 8.0); a_ = a_ * a_ * (3 - 2 * a_); k = max(k, a_ * clamp01((21.0 - e) / 4.2)) if s > -75 else k; return y * (1 - k) + ry(s) * k
def EP(*P): return Polygon([es2uv(*p) for p in P])
ROAD = SFpoly(-10.2, 9.5, S_N, S_S)
RCE, PLE, RO = (21.3, -48.4), (20.9, -48.3), 4.9                              # 둥근 화단을 감아 도는 경사로: 가운데 · 화단 가운데 · 바깥 반지름
RC, PLC = es2uv(*RCE), es2uv(*PLE)
ROAD50 = unary_union([L50.buffer(3.0, cap_style=2), EP((9.4, -62.6), (14.0, -62.6), (21.7, -65.4), (28.2, -66.0), (30.6, -64.6), (28.9, -61.6), (29.8, -59.75), (20.4, -53.65), (18.6, -52.2), (17.3, -51.1), (9.4, -51.1))]).difference(ring(RC, RO + .10)).difference(ROAD)
_SC = BP["school"]; _hA, _hB, _hD = (-63.3, 29.2), (-67.6, 39.5), (-47.5, 35.6)                                  # 언덕 위 낮은 벽돌집(본채·이어진 채)과 남쪽 긴 교사만 자리로 남겨요
BP["school"] = unary_union([Polygon([_hA, _hB, (_hB[0] + _hD[0] - _hA[0], _hB[1] + _hD[1] - _hA[1]), _hD]), Polygon([(-59.2, 46.5), (-65.9, 62.6), (-52.6, 68.2), (-46.2, 52.2)]), _SC.intersection(Polygon([(-100, 58), (-62.5, 73.5), (-5, 100), (-5, 120), (-110, 110)]))])
BP["corner"] = Polygon([es2uv(14.9, -4.02), es2uv(22.6, -4.02), es2uv(22.6, 24.6), es2uv(14.9, 24.6)])
BP["nwshop"] = EP((14.2, -63.4), (21.4, -66.1), (25.8, -69.6), (31.0, -73.9), (27.3, -79.4), (14.2, -79.4)); BP["nrow"] = Polygon([(-70.2, -59.3), (-62.5, -61.8), (-52.3, -65.0), (-45.1, -67.4), (-33.4, -71.2), (-24.2, -72.6), (-12.3, -70.3), (-12.3, -80.4), (-30.0, -81.0), (-72.5, -67.6)])                                              # 어귀 북쪽 모퉁이의 흰 가게
# 바오로관 앞마당: 풀밭 · 떨기나무 밭 · 골목 난간
LAWN_A = EP((35.2, -65.9), (42.8, -71.7), (44.0, -70.3), (43.3, -66.9), (40.6, -65.4), (36.6, -64.9)); LAWN_B = EP((39.6, -63.6), (41.8, -64.0), (42.7, -62.5), (41.8, -61.3), (39.8, -61.2))
BED_S = EP((31.3, -59.65), (30.2, -60.0), (29.5, -60.8), (29.5, -61.5), (30.3, -62.4), (32.9, -64.2), (35.0, -63.9), (38.8, -63.7), (39.0, -60.2), (38.0, -59.65)); BED_N = EP((43.6, -59.65), (51.6, -59.65), (49.4, -64.2), (45.6, -63.4))
FENCE50 = [(30.6, -64.45), (37.0, -69.4), (43.6, -74.5)]
def hcc(u, v): return y50(u, v) + T0 + .12

ZN, STAIRS = [], []                                                          # 바닥판 · 계단
_taken = [ROAD50.buffer(.01), ROAD]
def reg_stair(F, x0, x1, z0, z1, hf):
    """계단·경사 자리 등록: 다른 바닥판이 이 자리를 비워요."""
    p = Polygon([F.uv(x0, z0), F.uv(x1, z0), F.uv(x1, z1), F.uv(x0, z1)]); STAIRS.append((p, prep(p), hf)); _taken.append(p); return p
def zone(nm, poly, hf, col, wall="panel", rail="glass", soft=True, step=2.0, surf=True, skirt=True, mid=False):
    """바닥판 등록. hf(u, v) → h(우현로 기준 높이). 먼저 등록한 자리는 빼요. soft = 흙·잔디 비탈이 이 판 가장자리 높이로 이어져요."""
    p = poly.difference(unary_union(_taken)).buffer(-.004).buffer(.004)
    p = unary_union([q for q in _pieces(p) if q.area > .25]) if not p.is_empty else p
    if not callable(hf): _h = float(hf); hf = lambda u, v, _h=_h: _h
    ZN.append(dict(n=nm, p=p, pp=prep(p), h=hf, c=col, wall=wall, rail=rail, soft=soft, step=step, surf=surf, skirt=skirt, mid=mid)); _taken.append(p); return p


def hside(u, v): return yside(u, v) + T0
h_s = lambda s: ry(s) + .15 + T0                                              # 보도 높이(s)
def h1s(s): return 5.25 + .95 * clamp01((s + 22.0) / 14.5)                     # 첫 단
def hR1s(s): return float(np.interp(s, [-48.4, -34.0, -28.3, -8.0], [2.6, 3.5, 3.97, 6.2]))      # 흰 옹벽 뒤 경사로
HD, HU = 5.3, 8.6                                                             # 주차장 위 마당 · 승강기 앞 단
def hAs(s): return 5.36 + (7.65 - 5.36) * clamp01((s + 44.0) / 17.8)           # 경사로 1: 마당에서 남쪽으로 올라가요
def hBs(s): return float(np.interp(s, [-48.7, -42.0, -38.0, -26.2], [8.5, 8.2, 8.0, 7.65]))      # 경사로 2: 돌아서 북쪽 승강기 앞으로 올라가요(아래는 빈 방)
def h3s(s): return 12.2 + 1.7 * clamp01((s + 50.0) / 26.0)                     # 셋째 길
S_ = lambda u, v: uv2es(u, v)[1]
E_ = lambda u, v: uv2es(u, v)[0]
AXN, AXS = -6.6, 2.2                                                          # 벽돌 축의 북·남 가장자리(v)

# ── 계단(먼저 자리를 잡아요): 이름 → (틀, 칸 수, 한 칸 높이, 디딤 폭, 너비, 아래 높이 h) ──
FL, FLP = {}, {}
def stair(nm, o, a, n, tread, width, h0, h1, pad=0.0):
    F = Fr(o, a); L = n * tread; FL[nm] = (F, n, (h1 - h0) / n, tread, width, h0)
    FLP[nm] = reg_stair(F, 0.0, L, -pad, width + pad, lambda u, v, F=F, L=L, h0=h0, h1=h1: h0 + (h1 - h0) * clamp01(((np.array([u, v]) - F.o) @ F.a) / L)); return F
DSv, NEv = DS, NE
SN0 = -33.35                                                                # 앉는 계단의 북쪽 끝(기둥 벽 바로 남쪽)
stair("seatS", es2uv(18.5, -23.0), NE, 10, .25, 2.5, h_s(-21.7), 1.85)          # 큰 계단 옆 걷는 계단
_F = Fr(es2uv(19.0, SN0), NE); FL["seat"] = (_F, 4, None, .5, -23.0 - SN0, None)
reg_stair(_F, 0.0, 2.0, 0.0, -23.0 - SN0, lambda u, v: h_s(S_(u, v)) + (1.85 - h_s(S_(u, v))) * clamp01((E_(u, v) - 18.9) / 2.0))
stair("nw", es2uv(16.62, -40.7), -DS, 7, .36, 4.06, h_s(-40.7), 1.45)            # 북서쪽 낮은 단으로
stair("nr", es2uv(16.75, -45.7), -DS, 3, .30, 2.2, 1.45, 1.9)                   # 낮은 단 → 둥근 경사로
stair("s1", es2uv(24.2, -17.5), DS, 11, .30, 3.0, 1.85, 3.65)                   # 흰 옹벽 앞 남쪽 계단(아래) — 옆은 서쪽(−NE)
stair("s2", es2uv(24.2, -12.8), DS, 16, .30, 3.0, 3.65, 6.2)
stair("n1", (-95.3, AXS), (1.0, 0.0), 15, .30, 1.5, 6.2, 8.675)                 # 벽돌 담 남쪽 좁은 화강석 계단
stair("n2", (-89.6, AXS), (1.0, 0.0), 15, .30, 1.5, 8.675, 11.2)
stair("f1", (-82.1, -5.7), (1.0, 0.0), 17, .30, 7.2, 11.2, 13.9)                # 축 계단 1
stair("f2", (-65.0, -5.7), (1.0, 0.0), 15, .33, 7.2, 13.9, 16.3)                # 축 계단 2
stair("fb", es2uv(37.4, -24.0), DS, 22, .27, 2.2, 7.65, 11.2)                    # 경사로가 돌아서는 곳 → 축 첫 참 (옆 = 서쪽)
stair("d1", es2uv(41.4, -10.6), DS, 12, .30, 2.2, 11.2, 9.22)                    # 축 첫 참 → 둥근 마당 (내려가는 계단은 거꾸로 만들어요)
stair("d2", es2uv(41.4, -4.5), DS, 11, .30, 2.2, 9.22, 7.6)
stair("e1", es2uv(34.35, -51.4), -DS, 20, .27, 1.85, HD, HU)                     # 북쪽 흰 계단(주차장 위 마당 → 승강기 앞)
stair("t1", es2uv(41.9, -51.4), DS, 13, .30, 2.0, HU, 10.7)                      # 혀처럼 내민 계단: 올라가서
stair("t2", es2uv(43.1, -47.5), -DS, 9, .30, 2.0, 10.7, 12.2)                    # 돌아서 셋째 길로
stair("s4", (-7.7, -7.6), (1.0, 0.0), 13, .385, 15.2, 16.3, 18.3)               # 성당 앞 큰 계단
stair("sth", (-9.6, 17.6), (1.0, 0.0), 12, .383, 3.6, 16.3, 18.3)               # 위 광장 → 성당 남쪽 마당
YU = 1.6                                                                     # 성당 뒤 높은 마당
stair("s5", (52.4, -4.0), (1.0, 0.0), 10, .36, 6.0, 18.3, 18.3 + YU)
def hN(u, v):                                                                # 성당 북쪽 주차장: 위 광장에서 내려와 동쪽으로 다시 조금 올라가요
    k = clamp01((u + 5.0) / 12.0); return 16.3 + (15.4 - 16.3) * (k * k * (3 - 2 * k)) + max(0.0, u - 7.0) * .025
stair("back", (34.0, -16.3), (0.0, 1.0), 18, .2667, 3.8, hN(32, -16.3), 18.3)

CPC = es2uv(37.8, 10.0)                                                      # 둥근 마당
BSC = es2uv(42.5, -47.0)                                                     # 혀 모양 계단의 둥근 끝
# ── 바닥판 ──
_sl = lambda c1, c2, sc=.6: (lambda u, v: mix(c1, c2, soft_t(u, v, sc) * .8))
EXITS = ((9.9, 12.4, -36.3, -27.6, 29, 2.12), (9.9, 12.4, -5.25, -12.8, 30, 1.95))                               # 지하상가 출입구: e0, e1, 들머리 s, 낮은 끝 s, 번호, 지붕 높이
EXH = unary_union([SFpoly(a_ + .34, b_ - .34, *sorted((h_ + (l_ - h_) * .07, h_ + (l_ - h_) * .965))) for a_, b_, h_, l_, _, _ in EXITS])          # 내려가는 계단 자리(보도를 뚫어요)
zone("side", SFpoly(9.5, 17.0, -51.1, S_S).union(EP((17.0, -51.1), (17.35, -51.1), (17.0, -50.4))).union(SFpoly(17.0, 20.74, -40.7, SN0)).union(SFpoly(17.0, 21.2, SN0, -19.3)).difference(ring(RC, RO)).difference(SFpoly(16.5, 17.5, -47.4, -40.7)).difference(EXH), hside, _sl(C["walk"], C["walk2"]), step=1.5, rail=None, wall="curb")
zone("sideN", SFpoly(9.5, 14.0, S_N, -62.6), hside, _sl(C["walk"], C["walk2"]), step=2.0, rail=None, wall="curb")
zone("sideW", SFpoly(-14.0, -10.2, S_N, S_S), hside, _sl(C["walk2"], C["walk"]), step=2.0, rail=None, wall="curb")
zone("bed1", SFpoly(21.2, 23.3, -40.0, SN0), 1.50, _sl(C["slab"], C["slab2"]), wall="span", rail=None, soft=False)
zone("bed0", SFpoly(21.5, 24.2, -43.5, -40.0), 2.45, lambda u, v: C["soil2"], wall="vpan", rail=None, soft=False)
zone("planter", ring(PLC, 2.45), 2.16, lambda u, v: C["soil2"], wall="vpan", rail=None, soft=False)
def hrp(u, v):                                                               # 둥근 경사로: 서쪽 1.9 → 북쪽 → 동쪽 2.6
    e, s = uv2es(u, v); a = math.degrees(math.atan2(s - RCE[1], e - RCE[0])); a = a - 360 if a > 90 else a; return 1.9 + .7 * clamp01((a + 180) / 180)
zone("rp", ring(RC, RO - .14, 72).difference(ring(PLC, 2.57)).intersection(SFpoly(5, 40, -60, -46.6)).difference(SFpoly(24.2, 40, -48.4, 0)), hrp, _sl(C["slab"], C["slab2"]), wall="vpan", soft=False, step=1.2)
zone("nwt", SFpoly(16.55, 20.74, -46.6, -43.2).union(SFpoly(20.7, 24.2, -46.6, -43.55)).difference(ring(PLC, 2.57)), 1.45, _sl(C["slab"], C["slab2"]), wall="vpan", soft=False)
zone("plat", SFpoly(21.0, 24.2, SN0, -17.5).union(SFpoly(19.0, 21.2, -20.5, -4.3)).union(SFpoly(17.1, 19.0, -6.1, -4.3)), 1.85, lambda u, v: mix(C["bpave"], C["bpave2"], soft_t(u, v, .5)) if E_(u, v) > 21.05 and -29.0 < S_(u, v) < -18.5 else mix(C["slab"], C["slab2"], soft_t(u, v, .6) * .7), step=1.2)
zone("rs", SFpoly(17.1, 19.0, -19.3, -6.1), lambda u, v: h_s(-19.3) + (1.85 - h_s(-19.3)) * clamp01((S_(u, v) + 19.3) / 13.2), _sl(C["slab"], C["slab2"]), wall="wtile", soft=False, step=1.2)
zone("gap", SFpoly(21.2, 23.0, -6.45, -4.3), 1.85, _sl(C["slab2"], C["slab3"]), soft=False, rail=None)                     # 계단 벽과 이웃 건물 사이의 어두운 틈
zone("s1m", SFpoly(21.2, 24.2, -14.205, -12.8), 3.65, _sl(C["gran"], C["gran2"]), soft=False, rail=None)
zone("r1", SFpoly(24.2, 26.3, -48.4, -8.0), lambda u, v: hR1s(S_(u, v)), _sl(C["slab"], C["slab2"]), soft=False, step=1.2)
def l1col(u, v):
    s = S_(u, v)
    if s > -18.0: return mix(C["bpave"], C["bpave2"], soft_t(u, v, .5) * .8)
    return mix(C["slab2"], C["slab3"], soft_t(u, v, .5) * .7)
zone("lawn1", SFpoly(30.6, 32.9, -44.4, -24.0).buffer(-1.12, join_style=1).buffer(1.12, join_style=1).union(SFpoly(30.6, 32.9, -32.0, -21.6)), lambda u, v: h1s(S_(u, v)) + .10, lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.3) * .8), rail=None, soft=False)
zone("ramp_a", SFpoly(32.9, 34.7, -44.0, -26.2), lambda u, v: hAs(S_(u, v)), _sl(C["slab"], C["slab2"]), soft=False, step=1.2, mid=True)
zone("ramp_b1", SFpoly(34.7, 37.4, -48.7, -33.0), lambda u, v: hBs(S_(u, v)), _sl(C["slab"], C["slab2"]), soft=False, step=1.2, skirt=False, mid=True)
zone("ramp_b2", SFpoly(34.7, 37.4, -33.0, -26.2), lambda u, v: hBs(S_(u, v)), _sl(C["slab"], C["slab2"]), soft=False, step=1.2, mid=True)
zone("turns", SFpoly(32.9, 37.4, -26.2, -24.0).difference(SFpoly(32.9, 34.5, -25.6, -24.0).difference(ring(es2uv(34.5, -25.6), 1.6))), 7.65, _sl(C["slab"], C["slab2"]), soft=False, step=1.0)
zone("turnn", SFpoly(34.0, 37.4, -51.4, -48.7), lambda u, v: 8.5 + .1 * clamp01((-48.7 - S_(u, v)) / 2.7), _sl(C["slab"], C["slab2"]), soft=False, skirt=False)
zone("eu", SFpoly(36.2, 41.6, -59.4, -51.4).union(SFpoly(34.35, 36.2, -59.4, -56.8)).union(SFpoly(41.5, 42.12, -53.4, -51.4)), HU, _sl(C["slab"], C["slab2"]), soft=False, skirt=False)
zone("tg", SFpoly(39.9, 45.1, -47.5, -46.9).union(ring(BSC, 2.6).intersection(SFpoly(30, 60, -47.0, -40.0))), 10.7, _sl(C["slab"], C["slab2"]), soft=False, rail=None, wall="vpan")
zone("tm", SFpoly(41.9, 43.1, -50.2, -47.5).union(SFpoly(41.9, 42.1, -51.4, -50.2)), 11.9, lambda u, v: C["cope"], soft=False, rail=None, wall="vpan")
zone("tb", SFpoly(32.9, 35.2, -24.0, -21.5).intersection(V_LT(AXN)), lambda u, v: h1s(S_(u, v)) + .1 + 1.7 * clamp01((E_(u, v) - 32.9) / 2.3), lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.0) * .8), rail=None, soft=False)
_AXW = -87.3                                                                 # 벽돌 담 3 의 서쪽 면 u
P1E, BDE, LCE = (26.3, -47.6), (32.4, -54.0), (31.9, -59.4)                   # 주차장 위 마당 앞 가장자리: 남쪽 끝 · 꺾이는 기둥 · 북쪽 모서리
zone("l1", EP((26.3, -21.5), P1E, BDE, LCE, (34.35, -59.4), (34.35, -48.7), (34.7, -48.7), (34.7, -21.5)).union(SFpoly(26.3, 30.3, -21.6, -4.6)).union(SFpoly(21.2, 26.4, -8.0, -6.45)).union(SFpoly(22.35, 26.4, -6.46, -4.6)), lambda u, v: h1s(S_(u, v)), l1col, soft=False)
def htl(u, v):                                                               # 벽돌 담 앞 세모 잔디
    ul = e_line_u(30.3, v); t = clamp01((u - ul) / max(_AXW - ul, .5)); return h1s(S_(u, v)) * (1 - t) + (8.0 + 1.4 * clamp01((v + 6.6) / 8.8)) * t
zone("tri", SFpoly(30.3, 46.0, -21.5, -2.0).intersection(U_LT(_AXW).intersection(V_LT(AXS)).union(SFpoly(30.3, 35.2, -21.5, -17.0).intersection(V_LT(AXN)))), htl, lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.0) * .8), rail=None, step=1.5)
zone("nmid", sbox(-90.82, AXS, -89.58, 3.7), 8.675, _sl(C["gstep"], C["gstep2"]), rail=None)
zone("p11", sbox(_AXW, AXN, -82.08, AXS).union(sbox(-85.12, AXS, -81.5, 8.0).intersection(SFpoly(20, 60, -40, -10.58))).union(SFpoly(35.0, 37.3, -20.98, -10.0).intersection(V_LT(AXN + .01)).intersection(sbox(-95, -20, -82.0, 5))), 11.2, lambda u, v: mix(C["bpave"], C["bpave2"], soft_t(u, v, .5) * .8) if AXN < v < AXS else mix(C["slab"], C["slab2"], soft_t(u, v, .5)), wall="rust", step=1.2)
def midcol(u, v):
    if -73.0 < u < -67.0 and -4.9 < v < 1.0: return C["dark"]
    return mix(C["bpave"], C["bpave2"], soft_t(u, v, .5) * .8)
zone("mid", sbox(-77.02, AXN, -64.98, AXS), 13.9, midcol, wall="rust", step=1.0)
zone("l3", SFpoly(47.0, 49.6, -50.2, -10.0).intersection(V_LT(AXN + .005)), lambda u, v: h3s(S_(u, v)), _sl(C["slab"], C["slab2"]), step=1.5)
zone("l3n", SFpoly(42.1, 50.6, -53.4, -50.2), 12.2, _sl(C["slab"], C["slab2"]))
def hlw2(u, v):                                                              # 둘째 잔디 비탈: 옹벽 머리(9.9~10.5) → 셋째 길
    e, s = uv2es(u, v); t = clamp01((e - 37.6) / 9.4); return (9.9 + .6 * clamp01((s + 40.0) / 18.0)) * (1 - t) + (h3s(s) + .03) * t
zone("lawn2", SFpoly(37.4, 47.0, -51.4, -18.0).intersection(V_LT(AXN)).difference(ring(BSC, 2.74).union(SFpoly(39.76, 45.24, -51.4, -47.0))), hlw2, lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.3) * .8), rail=None)
def hlw3(u, v):
    ul = e_line_u(49.6, v); t = clamp01((u - ul) / max(-60.2 - ul, .5)); return (h3s(S_(u, v)) + .03) * (1 - t) + 16.33 * t
zone("lawn3", SFpoly(49.6, 80.0, -42.0, -10.0).intersection(U_LT(-60.0)).intersection(V_LT(AXN)), hlw3, lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.3) * .8), rail=None)
# 남쪽: 첫 단에서 이어져 둥근 마당을 감아 오르는 길, 비스듬한 길
def _arc(r0, r1, a0, a1, n=30):
    A = np.radians(np.linspace(a0, a1, n)); c = (37.8, 10.0); return Polygon([es2uv(c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a)) for a in A] + [es2uv(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)) for a in A[::-1]])
def hpr(u, v):
    e, s = uv2es(u, v)
    if s < 10.0 and e < 33: L = s + 4.6
    else: L = 14.6 + 10.0 * math.radians(180 - math.degrees(math.atan2(s - 10.0, e - 37.8)) % 360)
    return 6.2 + 3.3 * clamp01(L / 38.0)
zone("pr", SFpoly(26.4, 29.2, -4.6, 10.0).union(SFpoly(29.2, 30.3, -4.6, -1.0)).union(_arc(8.6, 11.4, 180.0, 45.0)), hpr, _sl(C["slab"], C["slab2"]), step=1.5)
JC = es2uv(46.0, 18.6); DPa = np.array([-60.0 - JC[0], 8.6 - JC[1]]); DPL = float(np.linalg.norm(DPa)); FD = Fr(JC, DPa)      # 비스듬한 길 틀
_DPH = [(0, 9.5), (9.0, 10.35), (11.72, 11.65), (20.0, 12.3), (22.72, 13.6), (29.5, 14.15), (32.22, 15.45), (DPL, 16.3)]
def hdp(u, v): x = float((np.array([u, v]) - FD.o) @ FD.a); return float(np.interp(x, [a for a, _ in _DPH], [b for _, b in _DPH]))
for _k, (_a, _b) in enumerate(((1, 2), (3, 4), (5, 6))):
    stair("dp%d" % _k, FD.uv(_DPH[_a][0], -1.4), FD.a, 8, .34, 2.8, _DPH[_a][1], _DPH[_b][1])
zone("cp", ring(CPC, 5.0), 7.6, lambda u, v: mix(C["slab"], C["slab2"], soft_t(u, v, .5)), step=1.2)
zone("dmid", SFpoly(39.2, 41.4, -7.02, -4.48), 9.22, _sl(C["slab"], C["slab2"]))
zone("dend", SFpoly(39.2, 41.4, -1.22, 6.5), 7.6, _sl(C["slab"], C["slab2"]))
zone("junc", ring(JC, 2.7), 9.5, _sl(C["slab"], C["slab2"]))
zone("slot", SFpoly(47.2, 49.8, -12.0, 2.6), 12.9, lambda u, v: C["panel2"], wall="panel", rail=None, soft=False)
zone("boxp", ring((-79.0, 22.0), 1.5), 11.9, lambda u, v: C["soil2"], wall="panel", rail=None, soft=False)
# 위 광장과 성당 둘레
BED_N = Polygon([(-8.2, -17.4), (-2.2, -17.4), (-2.2, -8.2), (-8.2, -8.2)]); BED_S = Polygon([(-8.2, 8.2), (-2.2, 8.2), (-2.2, 17.4), (-8.2, 17.4)])
hbed = lambda u, v: 16.75 + 1.25 * clamp01((u + 8.2) / 6.0)
for nm_, b_ in (("bedn", BED_N), ("beds", BED_S)): zone(nm_, b_, hbed, lambda u, v: mix(C["lawn2"], C["soil"], .25 + .3 * soft_t(u, v, 1.5)), wall="gwall", rail=None, soft=False, step=1.5)
UPPER = sbox(56.0, -11.5, U_E, 6.4).difference(BP["museum"].buffer(.3)); zone("U", UPPER, 18.3 + YU, _sl(C["slab3"], C["slab2"]), wall="gwall", rail="iron")
Tp = Polygon([(-2.72, -8.2), (-2.2, -8.2), (-2.2, -11.5), (U_E, -11.5), (U_E, 21.5), (-5.0, 21.5), (-5.0, 17.4), (-2.2, 17.4), (-2.2, 8.2), (-2.72, 8.2)]).difference(BP["museum"].buffer(.3))
_Tpath = LineString([(-3.5, 19.4), (6.0, 18.6), (16.0, 15.6), (28.0, 14.6), (40.0, 13.2), (51.0, 8.0)]).buffer(1.1)
_Tpt, _Tlawn = prep(_Tpath), prep(sbox(1.5, 11.8, 51.0, 21.5).difference(_Tpath.buffer(.1)))
def tcol(u, v):
    P = Point(u, v)
    if _Tlawn.contains(P): return mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.3) * .8)
    if v < -8.6 and u > 1.0: return mix(C["brown"], C["bpave2"], soft_t(u, v, .5) * .6)                     # 북쪽 좁은 갈색 포장 길
    return mix(C["slab"], C["slab2"], soft_t(u, v, .6) * .7)
zone("T", Tp, 18.3, tcol, wall="rubble", rail="iron", step=1.1)
P3p = Polygon([(-60.06, -33.0), (-44.0, -33.0), (-44.0, -34.0), (-14.0, -34.0), (-14.0, -46.0), (-5.0, -46.0), (-5.0, -17.4), (-7.6, -17.4), (-7.6, 17.4), (-9.6, 17.4), (-9.6, 21.4), (-14.0, 21.4), (-18.0, 14.4), (-60.06, 14.4)])
LAWN_P = sbox(-53.5, -6.2, -16.0, 5.5).buffer(-2.4, join_style=1).buffer(2.4, join_style=1)
PLANT_P = sbox(-56.0, -21.0, -54.6, 5.0); COURT = sbox(-52.0, -33.0, -38.0, -24.0)
_lp, _lpe, _pp3, _ct = prep(LAWN_P), prep(LAWN_P.buffer(.22)), prep(PLANT_P), prep(COURT.buffer(-1.4))
def p3col(u, v):
    P = Point(u, v)
    if _lp.contains(P): return mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.6) * .55)
    if _pp3.contains(P) or (_ct.contains(P) and not (-46.0 < u < -44.2)): return mix(C["lawn2"], C["soil"], soft_t(u, v, 1.0) * .5)
    if -8.6 < v < -6.5 and u > -54.0: return mix(C["bpave"], C["bpave2"], soft_t(u, v, .5) * .7)             # 잔디 북쪽 붉은 벽돌 띠
    if v < -20.5 and u > -37.0: return mix(C["slab3"], C["slab2"], soft_t(u, v, .5) * .5)
    return mix(C["slab"], C["slab2"], soft_t(u, v, .7) * .6)
for nm_, q_ in (("P3l", LAWN_P), ("P3p", PLANT_P), ("P3c", COURT.buffer(-1.4))): zone(nm_, q_, 16.36, p3col, wall="cope", rail=None, soft=False, step=2.2)
zone("P3", P3p, 16.3, p3col, wall="panel", step=1.4)
zone("dp", Polygon([FD.uv(1.5, -1.4), FD.uv(DPL + 1.5, -1.4), FD.uv(DPL + 1.5, 1.4), FD.uv(1.5, 1.4)]), hdp, _sl(C["slab"], C["slab2"]), step=1.2)
zone("N", sbox(-5.0, -60.0, U_E, -11.5).difference(BP["kinder"].buffer(.4)).difference(ROAD50.buffer(.3)).difference(BP["samok"].buffer(.3)).difference(BP["office"].buffer(.3)).difference(sbox(-12, -60, 0.0, -46.0)), hN, lambda u, v: mix(C["asph2"], C["asph"], soft_t(u, v, .6)), wall="conc", rail="iron")
zone("cpk", sbox(-38.0, 27.0, -14.0, 60.0), 11.8, lambda u, v: mix(C["asph2"], C["asph"], soft_t(u, v, .6)), wall="conc", rail=None)
FCP = EP(P1E, BDE, (31.9, -59.42), (29.8, -59.75), (20.4, -53.65), (21.5, -50.0)).difference(ring(RC, RO)).difference(ROAD50)                                  # 주차장 앞마당
_GL = LineString([es2uv(*P1E), es2uv(*BDE), es2uv(31.9, -59.42)]); HG = 1.55                                                                # 주차장 문턱 높이
def hpf(u, v): P = Point(u, v); a, b = _GL.distance(P), ROAD50.distance(P); t = a / max(a + b, 1e-6); return HG * (1 - t) + (y50(u, v) + T0) * t
zone("nw50", unary_union([LineString([(u, L50v(u)) for u in np.arange(-70.4, -11.0, 2.0)]).buffer(4.85, cap_style=2)]).difference(ROAD50.buffer(.01)).intersection(Polygon([(-70.4, -56.0), (-58.5, -59.6), (-44.3, -64.1), (-31.3, -68.2), (-8.0, -66.1), (-8.0, -75.0), (-31.0, -75.0), (-72.0, -62.0)])), hcc, _sl(M("#a98d80", "bpave"), M("#b79a8a", "bpave")), rail=None, step=1.5, wall="curb")
zone("cc", EP((31.9, -59.42), (53.4, -59.42), (45.75, -72.0), (54.2, -76.3), (52.3, -82.5), (28.0, -63.2), (28.6, -60.4), (29.8, -59.75)).difference(BP["curia"]), hcc, _sl(C["slab"], C["slab3"]), rail=None, step=1.5, wall="conc")
zone("pf", FCP, hpf, _sl(C["gfloor"], mix(C["gfloor"], C["slab2"], .5)), rail=None, step=1.2, wall="conc")

# ── 흙·잔디 땅: 잰 높이 점 + 둘레 판 가장자리 높이를 거리로 섞어요 ──
CTL = np.array([(-100, 30, 2.0), (-92, 45, 4.0), (-104, 60, 2.0), (-84, 34, 9.4), (-78, 45, 12.0), (-74, 60, 12.0), (-64, 24, 16.0), (-72, 15, 15.3), (-71, 22, 15.6), (-66, 32, 16.2), (-70, 42, 15.2), (-62, 50, 15.2), (-50, 30, 14.2), (-50, 45, 13.4), (-50, 62, 10.0), (-30, 21, 15.4), (-30, 30, 11.9), (-25, 45, 11.8), (-20, 62, 11.4),
                (0, 28, 14.6), (0, 45, 13.6), (10, 62, 13.4), (30, 30, 17.4), (40, 45, 16.2), (64, 40, 17.2), (64, 62, 16.6), (64, 22, 18.3), (-58, -56, 2.8), (-60, -45, 4.4), (-52, -33.6, 14.6), (-30, -49, 13.6), (-13, -58, 12.6), (-68, -48, 3.2), (-60, -72, 4.2), (-40, -78, 6.0), (0, -78, 10.6), (30, -76, 13.6),
                (60, -60, 15.2), (64, -30, 16.8), (30, -62, 14.2), (-96, -44, 1.2), (-74, -46, 2.2), (-64, -44, 4.4), (-57.5, -33.2, 15.6), (-100, 36, 2.4), (-96, 14, 2.6), (-98, 2, 1.6)], float)
_SMP = []                                                                    # 부드럽게 잇는 판들의 가장자리 점
for z_ in ZN:
    if not z_["soft"]: continue
    P_ = [p for rg in ring_pts(z_["p"], .9) for p in rg]
    if P_: _SMP.append(np.array([(a, b, z_["h"](a, b)) for a, b in P_]))
_HID = [FLP[k] for k in ("e1", "t1", "t2", "fb", "nr", "nw")]                                                                    # 벽 안쪽 계단은 둘레 흙을 끌어올리지 않아요
for p_, _, hf_ in STAIRS:
    if not any(p_ is q for q in _HID): _SMP.append(np.array([(a, b, hf_(a, b)) for rg in ring_pts(p_, .6) for a, b in rg]))
_SMP.append(np.array([(a, b, y50(a, b) + T0) for rg in ring_pts(ROAD50.intersection(CUT_P.buffer(6)), 1.5) for a, b in rg]))
_SIDX = np.cumsum([0] + [len(a) for a in _SMP]); _SALL = np.vstack(_SMP)
_HARD = [z for z in ZN if not z["soft"]]
_nc = {}
def natural_h(u, v):
    k = (round(u, 2), round(v, 2))
    if k in _nc: return _nc[k]
    d = np.hypot(CTL[:, 0] - u, CTL[:, 1] - v) + .5; w = d ** -3.0; g0 = float((w * CTL[:, 2]).sum() / w.sum()); e, s = uv2es(u, v)
    if e < 24: g0 = g0 + (h_s(min(max(s, S_N), S_S)) - g0) * clamp01((24 - e) / 7.0)
    D_ = np.hypot(_SALL[:, 0] - u, _SALL[:, 1] - v); num, den = g0 * .012, .012
    for i in range(len(_SIDX) - 1):
        a, b = _SIDX[i], _SIDX[i + 1]; j = a + int(np.argmin(D_[a:b])); dj = D_[j]
        if dj < 11.0: w_ = (1 / (dj + .12) - 1 / 11.12) ** 2; num += w_ * _SALL[j, 2]; den += w_
    _nc[k] = num / den; return _nc[k]
def natural(u, v): return Y(natural_h(u, v))
def zone_h(u, v, skip=None):
    """그 자리 계단·판의 높이 h (없으면 None)."""
    P = Point(u, v)
    for p, pp, hf in STAIRS:
        if pp.contains(P): return hf(u, v)
    for z in ZN:
        if z["n"] != skip and z["pp"].contains(P): return z["h"](u, v)
    return None
def zone_at(u, v): h = zone_h(u, v); return None if h is None else Y(h)
_ALLP = unary_union([z["p"] for z in ZN] + [p for p, _, _ in STAIRS] + [ROAD, ROAD50]); _ALLPB = prep(_ALLP.buffer(.75))
_HB = [(prep(z["p"].buffer(2.2)), z) for z in _HARD]
def near_pt(pg, u, v):
    if pg.contains(Point(u, v)): return u, v
    q = pg.exterior.interpolate(pg.exterior.project(Point(u, v))) if pg.geom_type == "Polygon" else min((g.exterior.interpolate(g.exterior.project(Point(u, v))) for g in pg.geoms), key=lambda q: q.distance(Point(u, v))); return q.x, q.y
def base(u, v):
    """판 밑·둘레의 흙 높이(y): 판보다 조금 아래."""
    g = natural_h(u, v); P = Point(u, v)
    for pb, z in _HB:
        if pb.contains(P): g = min(g, z["h"](*near_pt(z["p"], u, v)) - .4)
    if _ALLPB.contains(P):
        h = zone_h(u, v); g = min(g, (h if h is not None else g) - (.35 if h is not None else .05))
        if ROAD50.contains(P): g = min(g, y50(u, v) + T0 - .3)
        if ROAD.contains(P): g = min(g, ry(S_(u, v)) + T0 - .3)
    return Y(g)


# ════════════════════════ 길 · 바닥판 · 옹벽 ════════════════════════
surface(W, ROAD, lambda u, v: ry(uv2es(u, v)[1]), soft2(C["asph"], C["asph2"], .7), step=4.0)
_cwg = prep(ROAD50.buffer(.4))
for e in (-10.2, 9.5):
    for k in range(int((S_S - S_N) / 2)):
        s0, s1 = S_N + k * 2, S_N + (k + 1) * 2
        if e > 0 and _cwg.contains(Point(*es2uv(e + .5, (s0 + s1) / 2))): continue
        ea, eb = (e - .02, e + .18) if e > 0 else (e - .18, e + .02); ef = ea if e > 0 else eb; P_ = SF.p; cc_ = M("#8d9194", "stone")
        W.quad(P_(ea, ry(s0) + .165, s0), P_(eb, ry(s0) + .165, s0), P_(eb, ry(s1) + .165, s1), P_(ea, ry(s1) + .165, s1), cc_); W.quad(P_(ef, ry(s0) - .3, s0), P_(ef, ry(s1) - .3, s1), P_(ef, ry(s1) + .165, s1), P_(ef, ry(s0) + .165, s0), cc_)
def road_line(e, s0, s1, w, col, dash=None):
    s = s0
    while s < s1:
        s2 = min(s1, s + (dash[0] if dash else 6.0)); P = [(e - w / 2, s), (e + w / 2, s), (e + w / 2, s2), (e - w / 2, s2)]
        W.quad(*[V3(es2uv(a, b)[0], ry(b) + .012, es2uv(a, b)[1]) for a, b in P], col); s = s2 + (dash[1] if dash else 0)
for e in (-.22, .22): road_line(e, S_N, S_S, .13, C["ylane"])                     # 가운데 노란 두 줄 + 무단횡단 막는 봉
for e in (-3.4, 3.2): road_line(e, S_N, S_S, .13, C["lane"], dash=(3.0, 5.0))
road_line(6.1, S_N, S_S, .15, C["blue"], dash=(3.0, 4.0)); road_line(-6.9, S_N, S_S, .13, C["lane"], dash=(3.0, 5.0))       # 파란 버스 차로
for e in (8.95, 9.2, -9.7, -9.95): road_line(e, S_N, S_S, .10, C["ylane"])          # 길가 노란 두 줄
def median(s0, s1):
    """길 가운데 검은 난간: 두 개씩 선 검은 봉(노란 띠)과 가로대 셋."""
    n = int(round((s1 - s0) / 2.0)); bk = M("#2c2f32", "plain")
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        for d in (-.17, .17): u, v = es2uv(0, s + d); y = ry(s); W.cyl((u, v), .075, .065, y, y + .86, bk, seg=8); W.cyl((u, v), .078, .076, y + .34, y + .41, C["ylane"], seg=8, cap=False); W.cyl((u, v), .072, .071, y + .70, y + .74, C["wpaint"], seg=8, cap=False)
        if k < n:
            s2 = s0 + (s1 - s0) * (k + 1) / n; a, b = es2uv(0, s + .17), es2uv(0, s2 - .17)
            for h in (.26, .50, .74): W.beam((a[0], ry(s) + h, a[1]), (b[0], ry(s2) + h, b[1]), .05, .05, bk)
median(-48.6, S_S - 1); median(S_N + 1, -66.0)
for e0, e1, s0, s1 in ((.4, 9.0, -51.3, -50.9),):                                  # 정지선
    W.quad(*[V3(es2uv(a, b)[0], ry(b) + .013, es2uv(a, b)[1]) for a, b in ((e0, s0), (e1, s0), (e1, s1), (e0, s1))], C["lane"])
surface(W, SFpoly(E_W, -14.0, S_N, S_S), lambda u, v: yside(u, v) + .02, soft2(C["slab3"], C["walk2"], .6), step=4.0)   # 서쪽 가게 줄 바닥
_mth = SFpoly(9.0, 24.0, -66.5, -50.5); _r50 = ROAD50.intersection(CUT_P.buffer(8)).difference(ROAD)        # 어귀(횡단보도)는 잘게, 나머지는 성기게
surface(W, _r50.intersection(_mth), lambda u, v: y50(u, v), soft2(C["asph2"], C["asph"], .6), step=.6)
surface(W, _r50.difference(_mth), lambda u, v: y50(u, v), soft2(C["asph2"], C["asph"], .6), step=2.0)
surface(W, _mth.boundary.buffer(.4).intersection(_r50.buffer(-.02)), lambda u, v: y50(u, v) - .04, soft2(C["asph2"], C["asph"], .6), step=1.0)
for g_ in _pieces(ROAD50.intersection(CUT_P.buffer(8)).difference(ROAD)):          # 길 가장자리 옆면: 길이 높든 옆 땅이 높든 틈이 보이지 않게
    for rg_ in [g_.exterior, *g_.interiors]:
        _n = max(2, int(rg_.length / .75)); _q = [rg_.interpolate(k * rg_.length / _n) for k in range(_n)] + [Point(c) for c in rg_.coords[:-1]]; _q = sorted(_q, key=rg_.project); _q.append(_q[0])
        for p_, q_ in zip(_q[:-1], _q[1:]):
            if p_.distance(q_) < 1e-3 or ROAD.buffer(.05).contains(LineString([p_, q_])): continue
            t_ = []
            for c in (p_, q_):
                h_ = y50(c.x, c.y); b_ = [base(c.x + dx, c.y + dy) for dx, dy in ((.14, 0), (-.14, 0), (0, .14), (0, -.14))]; t_.append((min(h_, min(b_)) - .35, max(h_, min(max(b_), h_ + .9) if not _ALLPB.contains(c) or zone_h(c.x, c.y) is None else h_)))
            for s_ in ((p_, q_, 0, 1), (q_, p_, 1, 0)): W.quad(V3(s_[0].x, t_[s_[2]][0], s_[0].y), V3(s_[1].x, t_[s_[3]][0], s_[1].y), V3(s_[1].x, t_[s_[3]][1], s_[1].y), V3(s_[0].x, t_[s_[2]][1], s_[0].y), C["conc"])
def lq(pts, col, dy=.022):
    """길 위에 칠한 네모: 길의 굽이를 따라 잘게 나눠 깔아요."""
    P = np.array(pts, float); na, nb = max(1, int(np.linalg.norm(P[1] - P[0]) / .5)), max(1, int(np.linalg.norm(P[3] - P[0]) / .5)); X = lambda a, b: (P[0] * (1 - a) + P[1] * a) * (1 - b) + (P[3] * (1 - a) + P[2] * a) * b
    for i in range(na):
        for j in range(nb): W.quad(*[V3(*(lambda q: (q[0], y50(*q) + dy, q[1]))(es2uv(*X(a, b)))) for a, b in ((i / na, j / nb), ((i + 1) / na, j / nb), ((i + 1) / na, (j + 1) / nb), (i / na, (j + 1) / nb))], col)
for k in range(11):                                                           # 50번길 어귀 횡단보도: 흰 긴 줄, 줄 사이 양 끝은 노란 칸
    s = -62.2 + k * .98
    lq([(10.3, s), (13.3, s), (13.3, s + .49), (10.3, s + .49)], C["lane"]); lq([(13.3, s), (16.3, s), (16.3, s + .49), (13.3, s + .49)], C["lane"])
    for e0, e1 in ((10.3, 11.3), (15.3, 16.3)): lq([(e0, s + .49), (e1, s + .49), (e1, s + .98), (e0, s + .98)], C["ylane"])
for k in range(20):                                                           # 둥글게 돌아가는 화살표
    a0, a1 = math.radians(-40 + 15 * k), math.radians(-40 + 15 * (k + 1)); lq([(20.6 + r * math.cos(a), -57.6 + r * math.sin(a)) for r, a in ((.82, a0), (1.08, a0), (1.08, a1), (.82, a1))], C["lane"])
lq([(18.3, -57.75), (19.6, -57.75), (19.6, -57.45), (18.3, -57.45)], C["lane"]); lq([(21.6, -57.75), (23.4, -57.75), (23.4, -57.45), (21.6, -57.45)], C["lane"]); lq([(23.2, -58.2), (24.2, -57.6), (24.2, -57.6), (23.2, -57.0)], C["lane"])
for side in (-1, 1):                                                         # 골목 가장자리 노란 줄
    ln = L50.parallel_offset(2.7, "left" if side < 0 else "right"); pts = [ln.interpolate(t).coords[0] for t in np.linspace(.12, .96, 60) * ln.length]
    for a, b in zip(pts[:-1], pts[1:]):
        if not CUT_P.buffer(6).contains(Point(a)) or uv2es(*a)[0] < 17: continue
        ya, yb = y50(*a) + .012, y50(*b) + .012; d = np.array(b) - np.array(a); n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9) * .07
        W.quad(V3(a[0] - n[0], ya, a[1] - n[1]), V3(b[0] - n[0], yb, b[1] - n[1]), V3(b[0] + n[0], yb, b[1] + n[1]), V3(a[0] + n[0], ya, a[1] + n[1]), C["ylane"])

_green = prep(unary_union([SFpoly(26.0, 80.0, -12.0, 60.0), sbox(-70, 13.0, 60.0, 62.0), SFpoly(37.0, 70.0, -52.0, -8.0), ring(JC, 12)]).difference(sbox(-200, -100, -110, 100)))
def ground_col(u, v):
    t = soft_t(u, v, .8)
    if _green.contains(Point(u, v)): return mix(C["lawn2"], C["lawn"], t) if soft_t(u + 50, v, 1.1) < .62 else mix(C["lawn2"], C["soil"], t * .7)
    if not _hard.contains(Point(u, v)): return mix(C["lawn2"], C["lawn"], t) if soft_t(u + 50, v, 1.1) < .5 else mix(C["lawn2"], C["soil"], t * .6)      # 나무가 선 비탈: 맨 콘크리트 대신 풀 섞인 흙
    return mix(C["conc2"], C["conc"], t * .7)
_hard = prep(unary_union([b_.buffer(1.7, join_style=2) for b_ in BP.values()]))                             # 건물 둘레만 포장
_GPC = prep(EP(BDE, P1E, (34.26, -40.01), (40.36, -46.41)).buffer(.3))                                       # 주차장 방 위
_nat = CUT_P.buffer(3).difference(_ALLP.buffer(-.6)).difference(unary_union([BP[k] for k in BP]).buffer(-1.6)).difference(SFpoly(E_W - 8, -13.5, S_N - 8, S_S + 8)).difference(EXH.buffer(.4)).difference(EP(BDE, P1E, (34.26, -40.0), (34.9, -40.0), (34.9, -59.4), (31.9, -59.4)))
surface(W, _nat.intersection(sbox(-104, -62, -56, 36)), base, ground_col, step=1.5)
surface(W, _nat.difference(sbox(-104, -62, -56, 36)), base, ground_col, step=3.0)
surface(W, LineString([(-104, 36), (-56, 36), (-56, -62), (-104, -62)]).buffer(.5, join_style=2).intersection(_nat.buffer(-.02)), lambda u, v: base(u, v) - .07, ground_col, step=1.5)      # 촘촘한 땅과 성긴 땅의 이음매 밑
skirt(W, CUT_P.buffer(3), lambda u, v: base(u, v), C["conc2"], lambda u, v: min(base(u, v), gnd(u, v)) - 3.0, seg=4.0)                 # 장면 끝: 먼 풍경 땅과 틈이 안 보이게

OPEN = LineString([es2uv(*P1E), es2uv(*BDE), es2uv(31.9, -59.2)]).buffer(.3, cap_style=2).union(EXH.buffer(.25))                # 벽을 세우지 않는 자리(주차장 문·승강기 타는 곳)
_OPN = prep(OPEN)
def around(zn, a, b, out=.18):
    """마디 a→b 바깥쪽 이웃 높이(h)와 바깥 법선. 건물이면 (None)."""
    d = np.array(b) - np.array(a); L = np.linalg.norm(d); mid = (np.array(a) + np.array(b)) / 2; n = np.array([d[1], -d[0]]) / max(L, 1e-9)
    if zn["pp"].contains(Point(*(mid + n * .06))): n = -n
    q = mid + n * out; h = zone_h(q[0], q[1], zn["n"])
    if h is None:
        P = Point(*q)
        if any(b_.contains(P) for b_ in BP.values()): return None, n, mid, True
        if ROAD50.contains(P): return y50(*q) + T0, n, mid, False
        if ROAD.contains(P): return ry(S_(*q)) + T0, n, mid, False
        return natural_h(*q), n, mid, False
    return h, n, mid, False
RAILS = []
_bp = lambda u, v: mix(C["bpave"], C["bpave2"], soft_t(u, v, .5) * .7); _edge = lambda u, v: C["cope"]
_TL = sbox(1.5, 11.8, 51.0, 21.5).difference(_Tpath.buffer(.1)); _BS = sbox(-54.0, -8.6, -7.6, -6.5)
SPLIT = {                                                                    # 색이 번지지 않게 재료마다 따로 자른 바닥(가는 화강석 테두리 포함): 먼저 적은 것이 먼저 자리를 잡아요
    "P3": [(_BS, _bp), (_BS.buffer(.12, join_style=2), _edge), (LAWN_P.buffer(.14), _edge), (sbox(-37.0, -50.0, 0.0, -20.5), _sl(C["slab3"], C["slab2"])), (sbox(-37.14, -50.0, 0.0, -20.36), _edge)],
    "plat": [(SFpoly(21.05, 24.3, -29.0, -18.5), _bp), (SFpoly(20.93, 24.3, -29.12, -18.38), _edge)],
    "l1": [(SFpoly(10.0, 60.0, -18.0, 40.0), _bp), (SFpoly(10.0, 60.0, -18.14, 40.0), _edge)],
    "p11": [(sbox(-120.0, AXN, -60.0, AXS), _bp), (sbox(-120.0, AXN - .13, -60.0, AXS + .13), _edge)],
    "mid": [(sbox(-73.0, -4.9, -67.0, 1.0), lambda u, v: C["dark"]), (sbox(-73.13, -5.03, -66.87, 1.13), _edge)],
    "T": [(_TL, lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.3) * .8)), (_TL.buffer(.12), _edge), (sbox(1.0, -11.6, 60.0, -8.6), lambda u, v: mix(C["brown"], C["bpave2"], soft_t(u, v, .5) * .6)), (sbox(.88, -11.6, 60.0, -8.48), _edge)]}
_lw = lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.6) * .6); _bedc = lambda u, v: mix(C["soil2"], C["soil"], soft_t(u, v, 1.0) * .6)
BASE = {"P3l": _lw, "P3p": _bedc, "P3c": _bedc, "P3": _sl(C["slab"], C["slab2"]), "plat": _sl(C["slab"], C["slab2"]), "l1": _sl(C["slab2"], C["slab3"]), "p11": _sl(C["slab"], C["slab2"]), "mid": _bp, "T": _sl(C["slab"], C["slab2"])}
for z_ in ZN:
    if z_["surf"]:
        rest = z_["p"]
        for q_, c_ in SPLIT.get(z_["n"], ()): g_ = rest.intersection(q_); rest = rest.difference(q_); g_.is_empty or surface(W, g_, h2w(z_["h"]), c_, step=z_["step"] * 1.4)
        surface(W, rest, h2w(z_["h"]), BASE.get(z_["n"], z_["c"]), step=z_["step"] * (1.4 if z_["n"] in SPLIT else 1.0))
    wc = C[z_["wall"]]; runs = []
    for pts in ring_pts(z_["p"], 1.2):
        run = []; segs_ = []; pts = pts + [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-3: continue
            ho, n, mid, isb = around(z_, a, b); hm = z_["h"](*mid); ok = False
            if not isb and ho < hm - .03 and not _OPN.contains(Point(*mid)):
                ya, yb = Y(z_["h"](*a)), Y(z_["h"](*b)); lo = min(Y(ho) - .55, min(base(mid[0] + n[0] * o_, mid[1] + n[1] * o_) for o_ in (.15, .5, 1.0)) - .35) if z_["n"] not in ("side", "sideN", "sideW", "pf", "nw50", "rp", "gap") else Y(ho) - .55
                if _GPC.contains(Point(*mid)): lo = max(lo, Y(4.66))
                if z_["skirt"]:
                    W.quad(V3(a[0], ya, a[1]), V3(b[0], yb, b[1]), V3(b[0], min(lo, yb - .05), b[1]), V3(a[0], min(lo, ya - .05), a[1]), wc)
                    if hm - ho > .4 and z_["n"] not in ("side", "sideN", "sideW", "N", "pf") and not (math.hypot(mid[0] - BSC[0], mid[1] - BSC[1]) < 3.0 and S_(*mid) > -47.6): coping(W, [a, b], h2w(z_["h"]), C["cope"] if z_["wall"] != "rust" else C["rcap"], w=.30, h=.07, out=.0)
                ok = hm - ho > .62
            elif not isb and _OPN.contains(Point(*mid)) and z_["n"] == "l1": ok = True
            elif not isb and z_["surf"] and not _OPN.contains(Point(*mid)):      # 높이가 거의 같은 이웃과 만나는 자리: 낮은 눈높이에서 틈이 보이지 않게 얇은 옆면을 덧대요
                ya, yb = Y(z_["h"](*a)), Y(z_["h"](*b)); W.quad(V3(a[0], ya, a[1]), V3(b[0], yb, b[1]), V3(b[0], yb - .3, b[1]), V3(a[0], ya - .3, a[1]), shade(z_["c"](*mid), .12))
            if not isb and z_["skirt"] and -.30 < hm - ho <= .4 and not _OPN.contains(Point(*mid)):
                na_ = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / .4)))
                for k_ in range(na_):                                         # 갈래길에서 테두리가 길로 삐져나오지 않게 짧게 나눠 살펴요
                    a1, b1 = np.array(a) + (np.array(b) - np.array(a)) * k_ / na_, np.array(a) + (np.array(b) - np.array(a)) * (k_ + 1) / na_; m1 = (a1 + b1) / 2; q_ = Point(*(m1 + n * .18)); hq_ = natural_h(q_.x, q_.y)
                    if zone_h(q_.x, q_.y, z_["n"]) is not None or ROAD50.contains(q_) or ROAD.contains(q_): continue
                    ya, yb = Y(z_["h"](*a1)), Y(z_["h"](*b1)); d_ = (b1 - a1) / np.linalg.norm(b1 - a1) * .012; o0, o1 = n * -.02, n * .12; a_, b_ = a1 - d_, b1 + d_
                    Q_ = [(a_ + o0, ya), (b_ + o0, yb), (b_ + o1, yb), (a_ + o1, ya)]; W.quad(*[V3(p[0], y + .05, p[1]) for p, y in Q_], C["cope"])
                    for i_, j_ in ((2, 3), (0, 1)): (p0, y0), (p1, y1) = Q_[i_], Q_[j_]; W.quad(V3(p0[0], y0 - (.6 if i_ == 2 else .02), p0[1]), V3(p1[0], y1 - (.6 if i_ == 2 else .02), p1[1]), V3(p1[0], y1 + .05, p1[1]), V3(p0[0], y0 + .05, p0[1]), C["cope"])
            segs_.append([tuple(a), tuple(b), bool(ok and z_["rail"] and not (z_["n"] == "plat" and S_(*mid) < -20.6)), bool(z_["rail"] == "iron" and not isb and hm - ho > .3 and not _OPN.contains(Point(*mid)))])
        if z_["rail"] == "iron" and segs_:                                     # 쇠 울타리가 한 칸씩 끊겨 문짝처럼 서지 않게: 짧은 빈틈은 잇고, 홀로 남은 토막은 빼요
            ln_ = [math.dist(q[0], q[1]) for q in segs_]; m_ = len(segs_)
            def spans_(v):
                o_, i_ = [], 0
                while i_ < m_:
                    if segs_[i_][2] == v: j_ = i_; o_.append((i_, (j_ := next((k for k in range(i_, m_) if segs_[k][2] != v), m_)))); i_ = j_
                    else: i_ += 1
                return o_
            for i_, j_ in spans_(False):
                if 0 < i_ and j_ < m_ and sum(ln_[i_:j_]) < 9 and all(q[3] for q in segs_[i_:j_]):
                    for q in segs_[i_:j_]: q[2] = True
            for i_, j_ in spans_(True):
                if sum(ln_[i_:j_]) < 3.2:
                    for q in segs_[i_:j_]: q[2] = False
        for a, b, ok_, _ in segs_:
            if ok_:
                if not run: run.append(tuple(a))
                run.append(tuple(b))
            else:
                if len(run) > 1: runs.append(run)
                run = []
        if len(run) > 1: runs.append(run)
    for r_ in runs: RAILS.append((z_, r_))
for z_, r_ in RAILS:
    if z_["rail"] == "iron": iron_fence(W, r_, h2w(z_["h"]), h=1.15)
    else: glass_rail(W, r_, h2w(z_["h"]), mid=z_["mid"])


# ════════════════════════ 계단 ════════════════════════
def draw_stair(nm, tcol, rcol, cheeks=None, ccol=None, over=.5, led=False, nosing=None, rails=(), rail_col=None, sides=(1, 1), low=None):
    """FL 의 계단 그리기. rails = 손잡이를 세울 옆 자리(z). 내려가는 계단은 아래쪽을 원점으로 뒤집어요."""
    F, n, rise, tread, width, h0 = FL[nm]; L = n * tread
    if rise < 0: F = Fr(F.uv(L, width), -F.a); h0 = h0 + rise * n; rise = -rise
    y0 = Y(h0); lo = min(base(*F.uv(x, z)) for x in (0, L * .5) for z in (0, width)) - .3; lo = min(lo, y0 - .4) if low is None else low
    stairs(F, W, n, rise, tread, width, y0, tcol, riser=rcol, led=led, base=lo, nosing=nosing)
    if cheeks:
        for k, (za, zb) in enumerate(((-cheeks, 0.0), (width, width + cheeks))):
            if sides[k]: cheek(F, W, -.02, L + .02, y0, y0 + n * rise, za, zb, ccol if ccol is not None else rcol, top_col=C["cope"], base=lo, over=over)
    for z in rails: handrail(W, F.p(.12, y0 + rise, z), F.p(L - .08, y0 + n * rise, z), col=rail_col, posts=max(3, int(L / 1.4) + 1))
    return F, y0, L, rise
G1, G2 = C["gran"], C["gran2"]
draw_stair("seatS", G1, G2, rails=(2.42,))
_F = FL["seat"][0]                                                           # 앉는 큰 계단 네 단 (길 비탈에 맞춰 아래로 깊게)
_sl_ = FL["seat"][4]
for k in range(4):                                                            # 밝은 디딤면 · 잿빛 앞면(사진처럼 또렷한 줄무늬)
    yt = Y(1.85) - (3 - k) * .415; x0 = .5 * k
    _F.box(W, x0 + .02, 2.02, Y(-1.2), yt - .05, 0, _sl_, G2, top=G1); _F.box(W, x0 - .02, 2.02, yt - .05, yt, -.02, _sl_, G1)
    for z in np.linspace(.8, _sl_ - .8, 5): GLOW["ball"].append(sp(*_F.p(x0 - .06, yt - .12, z)))
def bar_rail(F, pts, z, n=5, h=.95):
    """스테인리스 가로대 다섯 줄 난간. pts = [(x, y), …] 바닥 줄."""
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        for k in range(n): hh = h * (k + 1) / n - .02; W.beam(tuple(F.p(xa, ya + hh, z)), tuple(F.p(xb, yb + hh, z)), .04 if k == n - 1 else .026, .04 if k == n - 1 else .026, C["steel"])
    for x, y in pts: W.beam(tuple(F.p(x, y - .03, z)), tuple(F.p(x, y + h, z)), .04, .04, C["steel"])
bar_rail(_F, [(.10, Y(1.85) - 1.245), (.80, Y(1.85) - .62), (1.50, Y(1.85)), (2.10, Y(1.85))], .10)
draw_stair("nw", G1, G2); draw_stair("nr", G1, G2)
def stair_glass(nm, zs, over=.1, h=1.0, post=1.35):
    """계단을 따라 오르는 맑은 유리 난간."""
    F, n, rise, tread, width, h0 = FL[nm]; L = n * tread
    for z in zs: glass_rail(W, [F.uv(.04, z), F.uv(L, z)], lambda u, v: Y(h0 + rise * n * clamp01(((np.array([u, v]) - F.o) @ F.a) / L)) + over, h=h, post=post, mid=True)
for nm in ("s1", "s2"): draw_stair(nm, G1, G2, cheeks=.28, ccol=C["panel"], over=.10, sides=(0, 1), low=Y(1.3)); stair_glass(nm, (.16, 3.14), .10)
SF.box(W, 20.92, 21.2, Y(1.3), Y(3.65) + .06, -14.205, -12.8, C["panel"], top=C["cope"]); glass_rail(W, [es2uv(21.06, -14.2), es2uv(21.06, -12.8)], flat(Y(3.70)), h=1.0, mid=True)                # 계단참 옆
for nm in ("n1", "n2"): draw_stair(nm, C["gstep"], C["gstep2"], cheeks=.22, ccol=C["gwall"], over=.25, rails=(.1, 1.4), rail_col=C["steel"], sides=(0, 1))
draw_stair("f1", G1, G2, rails=(3.6,)); draw_stair("f2", G1, G2, rails=(3.6,), cheeks=.35, ccol=C["rust"], over=.45)
draw_stair("fb", G1, G2, cheeks=.2, ccol=C["panel"], over=.12, rails=(.1,)); stair_glass("fb", (2.3,), .12)
for nm in ("d1", "d2"): draw_stair(nm, G1, G2, cheeks=.22, ccol=C["panel"], over=.35, rails=(.1, 2.1))
for nm, sd_ in (("t1", (0, 1)), ("t2", (0, 1))): draw_stair(nm, G1, G2, cheeks=.25, ccol=C["vpan"], over=.12, sides=sd_, rails=(.15,)); stair_glass(nm, (2.12,), .12)
for k in range(3): draw_stair("dp%d" % k, G1, G2, rails=(.12, 2.68))
# 성당 앞 큰 계단: 닳은 화강석 열세 단, 벌어지는 막음벽
F4, y4, L4, r4 = draw_stair("s4", C["gstep"], C["gstep2"], rails=(5.1, 10.1), rail_col=C["iron"])
for sd in (-1, 1):
    za = 7.6 * sd; zc = sd * 8.45
    P = [V3(-7.95, 0, zc + sd * .35), V3(-2.6, 0, sd * 8.12), V3(-2.6, 0, za), V3(-7.95, 0, za)]; T_ = [Y(16.3) + .62, .34, .34, Y(16.3) + .62]; lo = Y(15.6)
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]; W.quad(V3(a[0], lo, a[2]), V3(b[0], lo, b[2]), V3(b[0], T_[(i + 1) % 4], b[2]), V3(a[0], T_[i], a[2]), C["gwall"])
    W.quad(*[V3(p[0], t, p[2]) for p, t in zip(P, T_)], C["cope"])
    for x_ in (-7.2, -5.7, -4.2): GLOW["ball"].append(sp(x_, Y(16.3) + (x_ + 7.7) * .4 + .35, za - sd * .12))
draw_stair("sth", C["gstep"], C["gstep2"], cheeks=.3, ccol=C["gwall"], rails=(.15, 3.45), rail_col=C["iron"])
draw_stair("back", C["gstep"], C["gstep2"], cheeks=.3, ccol=C["rubble"], rails=(1.9,), rail_col=C["iron"]); draw_stair("s5", C["gstep"], C["gstep2"], cheeks=.3, ccol=C["gwall"], rails=(3.0,), rail_col=C["iron"])


# ════════════════════════ 글자 방향 · 벽돌 담 · 우현로 앞 ════════════════════════
def yaw_n(nu, nv): return math.atan2(nu, nv)                 # 글자판이 (nu, nv) 쪽을 보게 하는 yaw
def yaw_f(du, dv): return math.atan2(-dv, du)                # 사람·자동차 앞(+x)이 (du, dv) 쪽을 보게
YW = yaw_n(-NE[0], -NE[1])                                   # 길 쪽(서쪽)을 보는 글자판
def brick_wall(F, x0, x1, z0, z1, ya, yb, up=True):
    """벽돌 담: 여러 빛깔 벽돌 몸 + 위에서 0.35 m 아래 얇은 흰 돌 띠 + 세워 쌓은 갓. 앞은 −x."""
    F.box(W, x0, x1, ya, yb - .12, z0, z1, C["rust"], top=C["rcap"]); F.box(W, x0 - .02, x1 + .02, yb - .12, yb, z0 - .02, z1 + .02, C["rcap"])
    F.box(W, x0 - .025, x1 + .025, yb - .46, yb - .40, z0 - .025, z1 + .025, C["cope"])
    if up:
        for z in np.arange(z0 + .7, z1 - .3, 1.3): GLOW["shop"].append(sp(*F.p(x0 - .35, ya + .75, z)))                                      # 밤: 아래에서 비추는 따뜻한 빛
brick_wall(SF, 23.3, 24.22, -40.0, -33.8, Y(.6), Y(6.3)); brick_wall(SF, 23.3, 24.22, -28.0, -22.0, Y(1.3), Y(6.3))
SF.box(W, 23.25, 23.31, Y(2.42), Y(3.08), -27.7, -23.75, M("#8f9c84", "rust"))                                                            # 담 2: 왼쪽 아래 풀빛 벽돌 띠(돋을새김)
for k in range(13): z = -27.5 + .29 * k; hh = (.12, .2, .3, .42, .5, .42, .34, .46, .52, .4, .28, .2, .12)[k]; SF.box(DT, 23.22, 23.26, Y(2.46), Y(2.46) + hh, z, z + .22, M("#a3ad95", "stone"))
SF.box(W, 23.25, 23.31, Y(3.02), Y(3.80), -24.15, -22.25, M("#8a5f58", "plain")); SF.box(DT, 23.235, 23.252, Y(3.10), Y(3.72), -24.05, -22.35, M("#7a524d", "plain"))      # 청동빛 안내 명판
for k in range(4): SF.box(DT, 23.228, 23.238, Y(3.52) - .1 * k, Y(3.56) - .1 * k, -23.95, -22.85 - .12 * (k % 2), M("#c9aba0", "plain"))
SF.box(DT, 23.228, 23.238, Y(3.2), Y(3.5), -22.72, -22.68, M("#c9aba0", "plain")); SF.box(DT, 23.228, 23.238, Y(3.2), Y(3.28), -22.82, -22.5, M("#c9aba0", "plain"))
SF.box(W, 23.25, 23.32, Y(2.55), Y(3.25), -35.2, -34.2, M("#8a5f58", "plain"))
# 큰 돌판 벽에서 이어지는 낮은 돌벽과 그 위로 솟은 네모 돌기둥 넷(벽 앞면과 한 면)
SF.box(W, 20.70, 21.26, Y(-.4), Y(1.46), -38.2, SN0 + .02, C["span"], top=C["cope"])
for s in (-37.15, -36.05, -34.9, -33.75): SF.box(W, 20.695, 21.28, Y(-.35), Y(4.4), s - .225, s + .225, C["wcol"], top=C["cope"]); GLOW["ball"].append(sp(*SF.p(20.5, Y(4.1), s))); SF.box(DT, 20.64, 20.70, Y(3.94), Y(4.0), s - .16, s + .16, C["steel2"])
# 흰 돌판 벽(북서쪽): 두꺼운 벽, 위쪽에 가로로 긴 흰 빛 막대
SF.box(W, 20.70, 21.52, Y(-.4), Y(4.4), -43.55, -38.19, C["span"], top=C["cope"]); SF.box(DT, 20.60, 20.66, Y(3.93), Y(3.99), -43.3, -38.4, C["steel2"])
for z in (-42.6, -40.6, -38.7): SF.box(DT, 20.62, 20.71, Y(3.9), Y(4.02), z - .03, z + .03, C["steel"])
for s in np.arange(-42.8, -38.2, .9): GLOW["ball"].append(sp(*SF.p(20.5, Y(3.9), s)))
for k in range(20): bush(*es2uv(R.u(22.0, 23.8), R.u(-43.1, -40.4)), Y(2.45), R.u(.4, .62), R.u(.8, 1.1), R.pick(["shrub", "hedge", "shrub", "hedge"]))
# 첫 단 옹벽의 글자: 답동성당 가는길 → / ← 승강기타는곳
LW = Fr(es2uv(26.27, 0.0), DS)                                               # 첫 단 옹벽 앞면 틀: x = s, z 는 서쪽이 +
letters("답동성당 가는길→", LW, -46.95, -43.35, Y(4.34), Y(4.92), .012, fg="#2b2c2e")
for (x0, x1, y0, y1) in ((-47.46, -47.30, 4.36, 4.74), (-47.43, -47.33, 4.77, 4.88), (-47.28, -47.09, 4.36, 4.55)): LW.box(DT, x0, x1, Y(y0), Y(y1), .0, .02, M("#2b2c2e", "plain"))
LW.box(DT, -47.0, -44.45, Y(3.62), Y(4.09), .0, .02, M("#eef0f2", "plain")); letters("←승강기타는곳", LW, -46.95, -44.5, Y(3.65), Y(4.06), .025, fg="#31408a")
# 북쪽 낮은 단과 계단을 가리는 난간벽: 평평하다가 계단을 따라 비스듬히 내려와요
NPW = [(-47.35, 1.60), (-42.95, 1.60), (-40.72, .84)]
for (sa, ha), (sb, hb) in zip(NPW[:-1], NPW[1:]):
    for e in (16.40, 16.62): W.quad(SF.p(e, Y(-.4), sa), SF.p(e, Y(-.4), sb), SF.p(e, Y(hb), sb), SF.p(e, Y(ha), sa), C["vpan"])
    W.quad(SF.p(16.38, Y(ha) + .05, sa), SF.p(16.38, Y(hb) + .05, sb), SF.p(16.64, Y(hb) + .05, sb), SF.p(16.64, Y(ha) + .05, sa), C["cope"])
    for e in (16.38, 16.64): W.quad(SF.p(e, Y(ha) - .02, sa), SF.p(e, Y(hb) - .02, sb), SF.p(e, Y(hb) + .05, sb), SF.p(e, Y(ha) + .05, sa), C["cope"])
W.quad(SF.p(16.40, Y(-.4), -40.72), SF.p(16.62, Y(-.4), -40.72), SF.p(16.62, Y(.84), -40.72), SF.p(16.40, Y(.84), -40.72), C["vpan"])
glass_rail(W, [es2uv(16.51, s) for s in (-47.2, -46.15, -45.1, -44.0, -42.95)], flat(Y(1.63)), h=.78)
for e, dh in ((16.51, .05), (20.5, .0)):                                      # 계단 양쪽 흰 손잡이 두 줄
    yl_ = lambda s, e=e, dh=dh: Y(float(np.interp(s, [-42.95, -40.72], [1.60, .84] if dh else [1.45, hside(*es2uv(20.4, -40.72))]))) + dh
    for hh in ((.44, .78) if dh else (.62, .92)): W.beam(tuple(SF.p(e, yl_(-43.2) + hh, -43.35)), tuple(SF.p(e, yl_(-42.95) + hh, -42.95)), .045, .045, C["wpaint"]); W.beam(tuple(SF.p(e, yl_(-42.95) + hh, -42.95)), tuple(SF.p(e, yl_(-40.72) + hh, -40.72)), .045, .045, C["wpaint"])
    for s in (-42.95, -41.8, -40.78): W.beam(tuple(SF.p(e, yl_(s) - .05, s)), tuple(SF.p(e, yl_(s) + (.78 if dh else .92), s)), .036, .036, C["steel"])
# 둥근 화단: 화단 벽 + 다듬은 큰 소나무(버팀목) + 검은 이름판, 바깥 둥근 벽
def arc_wall(m, c, r, a0, a1, lo, hi, col, seg=40, cap=None, capw=.0):
    """길 좌표 각도(0 = 동쪽 +e, -90 = 북쪽)로 a0→a1 도 굽은 벽."""
    q = lambda a, rr=r: es2uv(c[0] + rr * math.cos(math.radians(a)), c[1] + rr * math.sin(math.radians(a))); A = np.linspace(a0, a1, seg + 1)
    for x, y in zip(A[:-1], A[1:]):
        p0, p1 = q(x), q(y); m.quad(V3(p0[0], lo(*p0), p0[1]), V3(p1[0], lo(*p1), p1[1]), V3(p1[0], hi(*p1), p1[1]), V3(p0[0], hi(*p0), p0[1]), col)
        if cap is not None: i0, i1 = q(x, r - capw), q(y, r - capw); m.quad(V3(p0[0], hi(*p0), p0[1]), V3(p1[0], hi(*p1), p1[1]), V3(i1[0], hi(*p1), i1[1]), V3(i0[0], hi(*p0), i0[1]), cap); m.quad(V3(i0[0], hi(*p0) - .5, i0[1]), V3(i1[0], hi(*p1) - .5, i1[1]), V3(i1[0], hi(*p1), i1[1]), V3(i0[0], hi(*p0), i0[1]), col)
arc_wall(W, PLE, 2.57, -180, 180, lambda u, v: Y(1.2), lambda u, v: Y(2.24), C["vpan"], 44, C["cope"], .16)
def ringtop(u, v): return Y(hrp(u, v)) + .12
arc_wall(W, RCE, RO, 166.0, 360.0 + 8, lambda u, v: Y(-.6), ringtop, C["vpan"], 46, C["cope"], .22)
RGP = [es2uv(RCE[0] + (RO - .11) * math.cos(math.radians(a)), RCE[1] + (RO - .11) * math.sin(math.radians(a))) for a in np.linspace(167, 366, 31)]
for k, (a, b) in enumerate(zip(RGP[:-1], RGP[1:])):                           # 둥근 벽 위 가는 스테인리스 난간: 기둥은 드문드문, 둥근 가로대 둘
    ya, yb = ringtop(*a), ringtop(*b)
    if k % 2 == 0: W.beam((a[0], ya - .05, a[1]), (a[0], ya + .90, a[1]), .042, .042, C["steel"])
    for hh, t_ in ((.90, .045), (.50, .03)): W.beam((a[0], ya + hh, a[1]), (b[0], yb + hh, b[1]), t_, t_, C["steel"])
for k in range(21):                                                           # 벽 밑 노랑·검정 빗금 턱(주차장 쪽)
    a0, a1 = -114 + 4.6 * k, -114 + 4.6 * (k + 1); q = lambda a, r: es2uv(RCE[0] + r * math.cos(math.radians(a)), RCE[1] + r * math.sin(math.radians(a))); c = C["ylane"] if k % 2 else C["black"]; hh = Y(hpf(*q((a0 + a1) / 2, RO + .6)) if FCP.buffer(.5).contains(Point(q((a0 + a1) / 2, RO + .6))) else y50(*q((a0 + a1) / 2, RO + .6)) + T0)
    P = [q(a0, RO), q(a1, RO), q(a1 + 3, RO + .6), q(a0 + 3, RO + .6)]; W.quad(*[V3(p[0], hh + .16, p[1]) for p in P], c); W.quad(V3(P[3][0], hh - .3, P[3][1]), V3(P[2][0], hh - .3, P[2][1]), V3(P[2][0], hh + .16, P[2][1]), V3(P[3][0], hh + .16, P[3][1]), c)
PT = es2uv(20.8, -48.0); plant(PT[0], PT[1], Y(2.12), 3.85, "bonsai")
for a in (0.5, 2.5, 4.6): b_ = (PT[0] + .95 * math.cos(a), PT[1] + .95 * math.sin(a)); W.beam((b_[0], Y(2.1), b_[1]), (PT[0] + .10 * math.cos(a), Y(3.75), PT[1] + .10 * math.sin(a)), .06, .06, C["timber2"])
for k in range(40):
    a, r = k * 2.39996, 2.35 * math.sqrt((k + .5) / 40)
    if r > .55 and r < 2.05: bush(PLC[0] + r * math.cos(a), PLC[1] + r * math.sin(a), Y(2.06), R.u(.42, .62), R.u(1.35, 1.9), "shrub")
SF.box(W, 18.16, 18.22, Y(2.62), Y(3.0), -48.0, -46.95, M("#3c3029", "plain")); letters("답동성당", Fr(es2uv(18.15, 0.0), DS), -47.9, -47.05, Y(2.68), Y(2.94), .0, fg="#f1ece2"); [W.beam(tuple(SF.p(18.2, Y(1.9), z)), tuple(SF.p(18.2, Y(2.62), z)), .04, .04, C["iron"]) for z in (-47.8, -47.15)]
for k in range(30):                                                           # 벽 밑 판석 틈에 난 풀포기
    if k < 18: a = math.radians(R.u(168, 236)); e_, s_ = RCE[0] + (RO + .06) * math.cos(a), RCE[1] + (RO + .06) * math.sin(a)
    else: e_, s_ = 16.33, R.u(-47.0, -41.2)
    u_, v_ = es2uv(e_, s_); bush(u_, v_, (zone_at(u_, v_) if zone_at(u_, v_) is not None else yside(u_, v_)) - .01, R.u(.07, .15), R.u(1.6, 3.2), "grass")
# 남쪽 경사로 앞 작은 타일 벽과 손잡이
for k in range(11):
    s0, s1 = -19.3 + 1.364 * k, -19.3 + 1.364 * (k + 1); ht = lambda s: h_s(-19.3) + (1.85 - h_s(-19.3)) * clamp01((s + 19.3) / 13.2); P = SF.p
    W.quad(P(16.92, Y(-.9), s0), P(16.92, Y(-.9), s1), P(16.92, Y(ht(s1)) + .18, s1), P(16.92, Y(ht(s0)) + .18, s0), C["wtile"]); W.quad(P(16.90, Y(ht(s0)) + .18, s0), P(16.90, Y(ht(s1)) + .18, s1), P(17.14, Y(ht(s1)) + .18, s1), P(17.14, Y(ht(s0)) + .18, s0), C["cope"])
for e_ in (17.03, 18.92): tube_rail(W, [es2uv(e_, s) for s in np.linspace(-18.9, -6.1, 12)], lambda u, v: Y(h_s(-19.3) + (1.85 - h_s(-19.3)) * clamp01((S_(u, v) + 19.3) / 13.2)) + .16, h=.84, post=1)
tube_rail(W, [es2uv(17.2, -6.1), es2uv(17.2, -4.4), es2uv(19.1, -4.4), es2uv(21.0, -4.4)], flat(Y(1.85)), h=1.0, post=1)
# 계단 벽 남쪽 끝과 이웃 건물 사이의 틈: 돌 보 아래로 어둑한 안쪽이 보여요
SF.box(W, 20.92, 21.2, Y(1.3), Y(h1s(-7.2)) + .06, -8.02, -6.45, C["panel"], top=C["cope"]); SF.box(W, 22.12, 23.05, Y(h1s(-5.5)) - .74, Y(h1s(-5.0)) + .02, -6.46, -4.02, C["panel2"], top=C["slab2"])
for a, b in (((22.96, -6.44), (22.96, -4.05)), ((21.2, -6.40), (22.96, -6.40))): wall_run(W, [es2uv(*a), es2uv(*b)], flat(Y(1.7)), flat(Y(h1s(-5.5)) - .70), M("#c4c2b6", "stucco"))
SF.box(W, 21.2, 22.96, Y(h1s(-7.2)) - .6, Y(h1s(-7.2)) + .02, -6.62, -6.40, C["panel"]); SF.box(W, 22.0, 22.5, Y(h1s(-5.5)) - 1.12, Y(h1s(-5.5)) - .72, -6.42, -5.95, C["panel2"])
glass_rail(W, [es2uv(21.05, s) for s in (-8.0, -6.52)], flat(Y(h1s(-7.2)) + .04), h=1.0, mid=True); tube_rail(W, [es2uv(21.05, -6.52), es2uv(22.2, -6.52), es2uv(22.2, -5.3), es2uv(22.2, -4.1)], flat(Y(h1s(-5.5)) + .04), h=1.0, rows=(1.0, .7, .4), post=1)
for hh in (.42, .80, 1.05): W.beam(tuple(SF.p(21.1, Y(1.85) + hh, -6.45)), tuple(SF.p(21.1, Y(1.85) + hh, -4.1)), .035, .035, C["steel"])

# ── 우현로 보도 위: 지하상가 나가는 곳 29·30, 환기구, 난간, 화단, 나무 ──
def arcade_exit(e0, e1, sH, sL, no, hi):
    """지하상가 출입구: 거친 화강석 낮은 벽 + 가는 둥근 쇠기둥 + 두 단으로 뚝뚝 낮아지는 흐린 유리 지붕 + 내려가는 계단 + 검은 이름 기둥. sH = 들머리(지붕이 높은 쪽), sL = 낮은 끝."""
    yg = lambda s: ry(s) + .15; dr = 1 if sL > sH else -1; X = lambda t: sH + (sL - sH) * t; st = M("#7f888d", "plain"); y0 = yg(sH); L = abs(sL - sH)
    yw = yg((sH + sL) / 2) + .50; gr = M("#c9c2b2", "stone"); fl_ = M("#b9b9b4", "stone"); ns_ = int(L / .56); hs_ = .40
    def rocks(f, g0, n, w):                                                    # 반듯한 테두리 안에 거친 네모 화강석을 한 줄로 끼워요: f(t, y, 튀어나온 정도)
        for k in range(n):
            t0, t1 = k / n + .028 / w, (k + 1) / n - .028 / w; g = jitc(gr, .10); y1 = yw - .035; yb_ = max(y1 - hs_, max(g0(t0), g0(t1)) + .02); gx = [0, .07, .28, .5, .72, .93, 1]; pts = {}
            for i_, x_ in enumerate(gx):
                for j_, z_ in enumerate(gx):
                    ed = i_ in (0, 6) or j_ in (0, 6); nr = i_ in (1, 5) or j_ in (1, 5); jx, jz = (0, 0) if ed or nr else (R.u(-.06, .06), R.u(-.06, .06))
                    pts[i_, j_] = f(t0 + (t1 - t0) * (x_ + jx), yb_ + (y1 - yb_) * (z_ + jz), .002 if ed else R.u(.030, .045) if nr else R.u(.045, .085))
            for i_ in range(6):
                for j_ in range(6): W.quad(pts[i_, j_], pts[i_ + 1, j_], pts[i_ + 1, j_ + 1], pts[i_, j_ + 1], jitc(g, .07))
    for sd, ea, eb in ((-1, e0, e0 + .34), (1, e1 - .34, e1)):
        for k in range(ns_): a, b = sorted((X(k / ns_), X((k + 1) / ns_))); SF.box(W, ea, eb, min(yg(a), yg(b)) - .65, yw, a, b, fl_)
        rocks(lambda t, y, o: SF.p((ea if sd < 0 else eb) + sd * o, y, X(t)), lambda t: yg(X(t)), ns_, L)
    rocks(lambda t, y, o: SF.p(e0 + (e1 - e0) * t, y, sL + dr * o), lambda t: yg(sL), 4, e1 - e0)
    for ea, eb in ((e0 - .05, e0 + .39), (e1 - .39, e1 + .05)): SF.box(W, ea, eb, yw, yw + .10, *sorted((sH, sL)), C["cope"])
    a, b = sorted((sL, sL - .34 * dr)); SF.box(W, e0, e1, yg(sL) - .14, yw, a, b, fl_, top=C["cope"]); SF.box(W, e0 - .05, e1 + .05, yw, yw + .10, a - .04, b + .04, C["cope"])
    ei, eo, tl, yb = e0 + .34, e1 - .34, M("#d3d4cf", "gtile"), y0 - .165 * 16; sg_ = lambda t0, t1: sorted((X(t0), X(t1)))           # 안쪽 벽은 밝은 타일
    SF.box(W, ei, eo, yg(X(.07)) - .5, yg(X(.07)) - .004, *sg_(.055, .07), C["gran"])
    for k in range(15):                                                        # 내려가는 계단(단마다 미끄럼막이 줄)
        a, b = sg_(.07 + k * .05, .07 + (k + 1) * .05); yt = y0 - .165 * (k + 1); SF.box(WA, ei, eo, y0 - 3.4, yt, a, b, shade(C["gran2"], min(.42, .02 + .03 * k)), top=shade(C["gran"], min(.40, .02 + .027 * k)))
        SF.box(WA, ei, eo, yt - .03, yt + .004, *((a, a + .06) if dr > 0 else (b - .06, b)), shade(C["tact"] if k in (0, 14) else C["dark"], min(.4, .03 * k)))
    SF.box(WA, ei, eo, yb - .8, yb, *sg_(.815, .99), shade(M("#b9bab5", "gtile"), .38))                                                     # 아래 바닥
    tE = .95 + 2.7 / L; yc = min(yb + 2.34, min(yg(X(.97)), yg(X(tE))) - .12); wl_ = shade(tl, .30)                                             # 계단 밑 짧은 통로(보도 아래)와 그 끝의 유리문
    SF.box(WA, ei, eo, yb + 2.16, yw, *sg_(.95, .97), shade(tl, .26)); SF.box(WA, ei, eo, yb - .8, yb, *sg_(.985, tE + .01), shade(M("#b9bab5", "gtile"), .34)); SF.box(WA, ei, eo, yc, yc + .08, *sg_(.965, tE + .01), shade(M("#e9e8e2", "plain"), .22))
    for e in (ei, eo - .02): SF.box(WA, e, e + .02, yb - .3, yc + .04, *sg_(.95, tE + .01), wl_)
    for e in (ei, eo - .02): SF.box(WA, e, e + .02, y0 - 3.4, yw, *sg_(.0, .955), shade(tl, .22))
    for e in (ei + .02, eo - .032): SF.box(WA, e, e + .012, yb + .95, yb + 1.07, *sg_(.02, tE), shade(M("#2f67a8", "plain"), .15))                            # 벽을 따라 이어지는 파란 띠
    SF.box(WA, ei, eo, yb, yc, *sg_(tE, tE + .02), wl_); SF.box(WA, ei + .5, eo - .5, yc - .05, yc - .005, *sg_(1.05, tE - .07), M("#fff6dc", "plain"))
    SF.box(WA, ei + .10, eo - .10, yb, yb + 2.12, *sg_(tE - .006, tE + .001), M("#8d969b", "plain")); xm = (ei + eo) / 2                       # 상가로 들어가는 유리문과 불 켜진 간판
    for a, b in ((ei + .16, xm - .03), (xm + .03, eo - .16)): SF.box(WA, a, b, yb + .06, yb + 2.04, *sg_(tE - .0075, tE - .0062), M("#f3dfb0", "plain")); SF.box(WA, *((b - .10, b - .07) if b < xm else (a + .07, a + .10)), yb + .85, yb + 1.25, *sg_(tE - .011, tE - .0077), C["steel"])
    for k in range(int(L * 1.35)):                                             # 양옆 땅속: 카메라가 벽을 비쳐 볼 때 빈 하늘 대신 흙이 보이게 칸칸이 채워요
        z = X(.14) + dr * k * .8
        if abs(z - sH) > L * tE + .6: break
        for ea, eb in ((e0 - 5.0, ei - .01), (eo + .01, e1 + 5.0)): pp = [SF.p(ea, yb - 1.6, z), SF.p(eb, yb - 1.6, z), SF.p(eb, ry(z) - .22, z), SF.p(ea, ry(z) - .22, z)]; DT.quad(*[np.array(q, float) for q in pp], M("#4b463f", "plain")); DT.quad(*[np.array(q, float) for q in pp[::-1]], M("#4b463f", "plain"))
    pp = [SF.p(e0 - 5.0, yb - 1.6, X(0)), SF.p(e1 + 5.0, yb - 1.6, X(0)), SF.p(e1 + 5.0, yb - 1.6, X(tE) + .6 * dr), SF.p(e0 - 5.0, yb - 1.6, X(tE) + .6 * dr)]; DT.quad(*[np.array(q, float) for q in pp], M("#3d3934", "plain")); DT.quad(*[np.array(q, float) for q in pp[::-1]], M("#3d3934", "plain"))
    sign("신포지하도상가", tuple(SF.p(xm, yb + 2.36, X(.946))), yaw_n(-DS[0] * dr, -DS[1] * dr), eo - ei - .24, .34, bg="#1f4f86", fg="#ffffff"); GLOW["shop"].append(sp(*SF.p(xm, yb + 2.0, X(tE - .05)))); GLOW["lamp"].append(sp(*SF.p(xm, yb + 2.6, X(.78))))
    for e in (ei + .07, eo - .07): W.beam(tuple(SF.p(e, y0 + .80, X(.07))), tuple(SF.p(e, yb + .95, X(.83))), .045, .045, C["steel"]); W.beam(tuple(SF.p(e, yb + .95, X(.83))), tuple(SF.p(e, yb + .95, X(.93))), .045, .045, C["steel"])
    for (ta, tb, h0, h1, posts) in ((-.035, .555, hi, hi - .70, (.05, .28, .50)), (.49, 1.015, hi - .92, hi - 1.64, (.70, .94))):                 # 두 단으로 낮아지는 지붕
        yr = lambda t: yw + h0 + (h1 - h0) * (t - ta) / (tb - ta)
        for t in posts:
            for e in (e0 + .17, e1 - .17): q = SF.p(e, 0, X(t)); W.cyl((q[0], q[2]), .066, .066, yw + .08, yr(t) - .04, st, seg=12)
            SF.box(W, e0 + .05, e1 - .05, yr(t) - .13, yr(t) - .03, X(t) - .045, X(t) + .045, st)
        for e in (e0 + .17, e1 - .17): W.beam(tuple(SF.p(e, yr(ta) - .05, X(ta))), tuple(SF.p(e, yr(tb) - .05, X(tb))), .11, .11, st)
        for e in (e0 - .10, e1 + .10): W.beam(tuple(SF.p(e, yr(ta) + .035, X(ta))), tuple(SF.p(e, yr(tb) + .035, X(tb))), .035, .075, st)
        for t in (ta, tb): SF.box(W, e0 - .10, e1 + .10, yr(t) - .005, yr(t) + .07, X(t) - .02, X(t) + .02, st)
        nt = 3; g = .028 / L
        for k in range(nt):                                                    # 흐린 유리판 세 칸 × 네 줄
            t0, t1 = ta + (tb - ta) * k / nt, ta + (tb - ta) * (k + 1) / nt
            for j_ in range(4):
                ea, eb = e0 - .10 + (e1 - e0 + .20) * j_ / 4 + .012, e0 - .10 + (e1 - e0 + .20) * (j_ + 1) / 4 - .012
                PN.quad(SF.p(ea, yr(t0) + .062, X(t0 + g)), SF.p(eb, yr(t0) + .062, X(t0 + g)), SF.p(eb, yr(t1) + .062, X(t1 - g)), SF.p(ea, yr(t1) + .062, X(t1 - g)), GLR)
            if k:
                for d_ in (-.035, .035): q0, q1 = SF.p(e0 - .10, yr(t0) + .066, X(t0) + d_), SF.p(e1 + .10, yr(t0) + .066, X(t0) + d_); W.beam(tuple(q0), tuple(q1), .03, .02, C["wpaint"])
        W.beam(tuple(SF.p((e0 + e1) / 2, yr(ta) + .064, X(ta))), tuple(SF.p((e0 + e1) / 2, yr(tb) + .064, X(tb))), .03, .02, C["wpaint"])
    for e in (e0 + .17, e1 - .17):                                             # 옆 낮은 맑은 유리와 가로대
        for t0, t1 in ((.05, .27), (.27, .485), (.485, .70), (.70, .94)): PN.quad(SF.p(e, yw + .12, X(t0 + .01)), SF.p(e, yw + .12, X(t1 - .01)), SF.p(e, yw + .62, X(t1 - .01)), SF.p(e, yw + .62, X(t0 + .01)), GLS); W.beam(tuple(SF.p(e, yw + .64, X(t0))), tuple(SF.p(e, yw + .64, X(t1))), .035, .035, C["steel"])
    sp_ = sH - .30 * dr; SF.box(W, e0 - .05, e0 + .37, yg(sp_) - .1, yg(sp_) + 2.75, sp_ - .21, sp_ + .21, C["black"])                                       # 검은 이름 기둥(길 쪽·끝 쪽 두 면)
    for at_, yw_ in ((SF.p(e0 - .065, yg(sp_) + 1.30, sp_), YW), (SF.p(e0 + .16, yg(sp_) + 1.30, sp_ - .225 * dr), yaw_n(-DS[0] * dr, -DS[1] * dr))):
        sign("신포지하도상가", at_, yw_, .34, 1.95, bg="#1c1d1f", fg="#f2efe8", vertical=1); sign(str(no), (at_[0], at_[1] + 1.20, at_[2]), yw_, .34, .32, bg="#1c1d1f", fg="#f2efe8")
    q = SF.p(e1 - .25, 0, sH - .75 * dr); ys_ = yg(sH) - .05; W.box((q[0], ys_, q[2]), (.62, 1.0, .36), M("#979c9e", "stone"), yaw=-math.atan2(DS[1], DS[0])); W.beam((q[0] - DS[0] * .31, ys_ + 1.0, q[2] - DS[1] * .31), (q[0] + DS[0] * .31, ys_ + 1.0, q[2] + DS[1] * .31), .30, .12, M("#979c9e", "stone"))        # 들머리 옆 둥근 머리 돌기둥
    GLOW["lamp"].append(sp(*SF.p((e0 + e1) / 2, yw + hi - .75, X(.4)))); GLOW["ball"].append(sp(*SF.p(e0 - .1, yg(sp_) + 2.2, sp_)))
for x_ in EXITS: arcade_exit(*x_)
y_ = yside(*es2uv(11, -18.2)); SF.box(W, 9.72, 12.48, y_ - .5, y_ + 1.74, -21.40, -15.10, shade(C["slat"], .55))                               # 환기구: 붉은 밤색 가로 나무살로 감싼 상자
for k in range(19):
    yy = y_ + .04 + .0945 * k; cc = jitc(C["slat"] if k % 3 else C["slat2"], .10)
    for (a, b, c_, d) in ((9.66, 9.72, -21.46, -15.04), (12.48, 12.54, -21.46, -15.04), (9.66, 12.54, -21.46, -21.40), (9.66, 12.54, -15.10, -15.04)): SF.box(W, a, b, yy, yy + .080, c_, d, cc)
for e in (9.63, 12.45):
    for z in (-21.49, -15.13): SF.box(W, e, e + .12, y_ - .1, y_ + 1.9, z, z + .12, C["slat"])
for (a, b, c_, d) in ((9.63, 12.57, -21.49, -21.35), (9.63, 12.57, -15.15, -15.01), (9.63, 9.77, -21.49, -15.01), (12.43, 12.57, -21.49, -15.01)): SF.box(W, a, b, y_ + 1.83, y_ + 1.91, c_, d, C["steel2"])
for z in np.arange(-20.9, -15.3, .55): SF.box(W, 9.75, 12.45, y_ + 1.75, y_ + 1.80, z, z + .10, C["steel2"])
_vy = yside(*es2uv(12, -24)); SF.box(W, 10.02, 10.74, _vy - .05, _vy + .78, -24.58, -23.86, C["conc"], top=C["cope"]); SF.box(W, 9.96, 10.80, _vy + .78, _vy + 1.46, -24.64, -23.80, C["steel2"], top=C["steel"])     # 콘크리트 밑동 위 스테인리스 환기구
for k in range(9): SF.box(DT, 9.935, 9.965, _vy + .86 + .058 * k, _vy + .89 + .058 * k, -24.55, -23.89, M("#3d464c", "plain"))
for s0, s1 in ((-49.6, -43.2), (-41.6, -36.9), (-27.3, -21.6), (-14.7, -13.1), (-4.5, 40.0)):                                              # 찻길 쪽 검은 난간
    n_ = max(1, round((s1 - s0) / 2.0)); st_ = (s1 - s0) / n_
    for i_ in range(n_):
        a, b = s0 + st_ * i_, s0 + st_ * (i_ + 1); p0, p1 = SF.p(9.85, yside(*es2uv(9.85, a)), a), SF.p(9.85, yside(*es2uv(9.85, b)), b)
        for hh, tk in ((.16, .04), (.78, .04), (.90, .055)): W.beam(tuple(p0 + V3(0, hh, 0)), tuple(p1 + V3(0, hh, 0)), tk, tk, C["iron"])
        for k in range(1, 13): q = p0 + (p1 - p0) * (k / 13); W.box((q[0], q[1] + .16, q[2]), (.018, .62, .018), C["iron"])
        W.beam(tuple(p0), tuple(p0 + V3(0, 1.0, 0)), .085, .085, C["iron"])
    q = SF.p(9.85, yside(*es2uv(9.85, s1)), s1); W.beam(tuple(q), tuple(q + V3(0, 1.0, 0)), .085, .085, C["iron"])
for s0, s1 in ((-51.0, -39.2), (-39.2, -28.4), (-28.4, -14.0), (-14.0, 40.0)):                                             # 노란 유도 블록
    for a in np.arange(s0, s1, 3.0): b = min(a + 3.0, s1); W.quad(*[V3(es2uv(e, s)[0], yside(*es2uv(e, s)) + .008, es2uv(e, s)[1]) for e, s in ((12.75, a), (13.05, a), (13.05, b), (12.75, b))], C["tact"])
for s0, s1 in ((-39.3, -33.5), (-27.6, -22.2)):                                                                            # 보도 화단
    surface(W, SFpoly(13.3, 15.2, s0, s1), lambda u, v: yside(u, v) + .03, soft2(C["lawn"], C["lawn2"], 1.4), step=1.2)
    for s in np.arange(s0 + .25, s1 - .2, .42): bush(*es2uv(R.u(13.5, 15.0), s), yside(*es2uv(14.3, s)) + .02, R.u(.16, .26), .8, "grass")
lq2 = lambda pts, col: W.quad(*[V3(es2uv(*p)[0], yside(*es2uv(*p)) + .010, es2uv(*p)[1]) for p in pts], col)                                                # 횡단보도 앞 점자 블록
lq2([(13.1, -51.0), (14.2, -51.0), (14.2, -50.4), (13.1, -50.4)], C["tact"]); lq2([(10.4, -50.95), (12.8, -50.95), (12.8, -50.35), (10.4, -50.35)], C["tact"])
for s in (-45.7, 1.0, 7.0, 14.0, 21.0, 28.0, 35.0): u, v = es2uv(10.9, s); box(W, u - .6, u + .6, yside(u, v) - .02, yside(u, v) + .02, v - .6, v + .6, C["iron"]); plant(u, v, yside(u, v), R.u(11.6, 12.8), "ginkgot")
for s in [*np.arange(-87, -51, 7.2), *np.arange(5.5, 40, 7.2)]: u, v = es2uv(-11.3, s); box(W, u - .6, u + .6, yside(u, v) - .02, yside(u, v) + .02, v - .6, v + .6, C["iron"]); plant(u, v, yside(u, v), R.u(10.4, 12.6), "ginkgot")
for s in (-86.0, -76.0): u, v = es2uv(11.0, s); plant(u, v, yside(u, v), R.u(10.4, 12.2), "ginkgot")
def bicycle(m, u, v, y, yaw, col):
    """공유 자전거: 바퀴 둘 · 틀 · 바구니 · 안장."""
    c, s_ = math.cos(yaw), math.sin(yaw); P = lambda x, yy, z=0.0: V3(u + x * c + z * s_, y + yy, v - x * s_ + z * c)
    for x in (-.52, .52):
        DC.tube(m, [P(x + .33 * math.cos(a), .34 + .33 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], .025, C["black"], 4)
        for a in np.linspace(0, math.pi, 5)[:-1]: m.beam(tuple(P(x + .31 * math.cos(a), .34 + .31 * math.sin(a))), tuple(P(x - .31 * math.cos(a), .34 - .31 * math.sin(a))), .008, .008, C["steel"])
    for a, b in (((-.52, .34), (-.08, .34)), ((-.08, .34), (.34, .78)), ((-.08, .34), (-.20, .86)), ((.34, .78), (-.16, .60)), ((.34, .95), (.52, .34)), ((-.52, .34), (-.18, .62))): m.beam(tuple(P(*a)), tuple(P(*b)), .05, .04, col)
    m.beam(tuple(P(.34, .98, -.28)), tuple(P(.34, .98, .28)), .03, .03, C["black"]); bx = P(-.22, .87); m.box(tuple(bx), (.24, .06, .15), C["black"], yaw=yaw); bx = P(.52, .66); m.box(tuple(bx), (.28, .22, .32), C["dk"], yaw=yaw)
for k, (e_, s_, t_) in enumerate(((15.7, -43.9, 0.06), (15.8, -41.4, -.05), (16.3, -39.8, .75))): u, v = es2uv(e_, s_); bicycle(DT, u, v, yside(u, v), yaw_f(*DS) + t_, M("#2f74c4", "plain"))
# 모퉁이: 소화전과 노란 울, 길 안내 손가락 표지, 무단횡단 금지 표지, 깃발 기둥
u, v = es2uv(10.2, -42.4); y_ = yside(u, v); lathe_ = DC.lathe_r; lathe_(DT, u, v, [(.14, y_), (.14, y_ + .05), (.095, y_ + .08), (.095, y_ + .55), (.13, y_ + .58), (.10, y_ + .70), (.03, y_ + .78)], M("#c23a2e", "plain"), 10)
for a in (0, math.pi / 2): DC.tube(DT, [V3(u - .12 * math.cos(a), y_ + .42, v - .12 * math.sin(a)), V3(u + .12 * math.cos(a), y_ + .42, v + .12 * math.sin(a))], .05, M("#c23a2e", "plain"), 7)
for de in (-.34, .34):
    pts_ = [SF.p(10.2 + de, y_ + hh, -42.4 + ds) for ds, hh in ((-.46, 0.0), (-.46, .34), (-.46, .66), (-.38, .78), (-.20, .80), (.0, .80), (.20, .80), (.38, .78), (.46, .66), (.46, .34), (.46, 0.0))]
    for k in range(len(pts_) - 1): DC.tube(W, pts_[k:k + 2], .042, C["tact"] if k not in (1, 4, 8) else M("#c23a2e", "plain"), 7)
for ds in (-.46, .46): DC.tube(W, [SF.p(9.86, y_ + .52, -42.4 + ds), SF.p(10.54, y_ + .52, -42.4 + ds)], .032, C["tact"], 6)

def signal_mast():
    """횡단보도 남쪽 끝의 큰 신호 기둥: 전광판 팔, 노란 감시 카메라 팔, 갈색 길 안내 화살표, 흰 제어함."""
    e, s = 10.35, -50.6; u, v = es2uv(e, s); y = yside(u, v); gv, yl = M("#a9b0b3", "plain"), M("#e8a51f", "plain")
    W.cyl((u, v), .17, .17, y, y + .12, C["steel2"], seg=14); W.cyl((u, v), .125, .10, y + .1, y + 7.0, gv, seg=14);
    W.beam(tuple(SF.p(e, y + 6.1, s)), tuple(SF.p(e - .1, y + 6.5, s - 4.6)), .10, .10, gv); W.beam(tuple(SF.p(e, y + 6.9, s)), tuple(SF.p(e - .06, y + 6.4, s - 2.6)), .03, .03, C["steel2"])
    SF.box(W, e - .18, e + .02, y + 5.42, y + 6.02, s - 3.6, s - .75, C["black"]); letters("천천히 · 어린이 보호", Fr(es2uv(e - .18, 0.0), DS), s - 3.5, s - .85, y + 5.5, y + 5.94, .006, fg="#f0a63a")
    for z in (s - 3.4, s - 1.0): SF.box(W, e - .12, e - .06, y + 6.0, y + 6.35, z - .03, z + .03, gv)
    W.beam(tuple(SF.p(e, y + 4.9, s)), tuple(SF.p(e + .2, y + 5.0, s - 2.0)), .07, .07, yl); SF.box(W, e + .02, e + .28, y + 4.9, y + 5.12, s - 2.15, s - 1.9, yl); sphere(DT, *(lambda q: (q[0], y + 4.72, q[1]))(es2uv(e + .16, s - 2.05)), .13, C["black"], seg=12, rings=8); W.cyl(es2uv(e + .16, s - 2.05), .12, .14, y + 4.74, y + 4.92, C["wpaint"], seg=12)
    dk = M("#3a3d41", "plain")
    for t, hh, sg in (("신포 문화의 거리", 3.62, 1), ("자유공원", 3.36, 1), ("답동성당", 3.54, -1), ("신포국제시장", 3.28, -1)):                                    # 화살표 안내판: 오른쪽 둘, 왼쪽 둘
        a, b = (s + .12, s + 1.32) if sg > 0 else (s - 1.12, s - .12); SF.box(W, e - .03, e + .03, y + hh, y + hh + .21, a, b, dk); tip = b if sg > 0 else a
        for de in (-.03, .03): W.tri(SF.p(e + de, y + hh, tip), SF.p(e + de, y + hh + .21, tip), SF.p(e + de, y + hh + .105, tip + sg * .13), dk)
        letters(t, Fr(es2uv(e - .035, 0.0), DS), a + .12, b - .10, y + hh + .03, y + hh + .18, .0, fg="#f1ece2"); r_ = Fr(es2uv(e + .035, 0.0), -DS); letters(t, r_, -b + .12, -a - .10, y + hh + .03, y + hh + .18, .0, fg="#f1ece2")
    wb = M("#e3e6e6", "plain"); SF.box(W, e - .18, e + .20, y + 2.28, y + 3.18, s + .10, s + .62, wb, top=C["steel"]); SF.box(W, e - .15, e + .15, y + 4.02, y + 4.56, s + .08, s + .42, wb); SF.box(W, e - .10, e + .10, y + 1.55, y + 1.92, s - .10, s + .24, wb)
    for k in range(5): SF.box(DT, e - .19, e - .18, y + 2.42 + .07 * k, y + 2.445 + .07 * k, s + .20, s + .52, C["steel2"])

signal_mast()



# ── 첫 단: 나무 앉음판을 얹은 낮은 턱, 기념비, 걸상 ──
for s0 in np.arange(-46.0, -21.8, 2.02): SF.box(W, 30.28, 30.62, Y(h1s(s0)) - .1, Y(h1s(s0 + 1)) + .40, s0, min(s0 + 2.02, -21.7), C["panel"], top=C["cope"]); SF.box(W, 30.20, 30.66, Y(h1s(s0 + 1)) + .40, Y(h1s(s0 + 1)) + .46, s0 + .12, s0 + 1.78, C["timber"]) if int(round(s0)) % 4 else None
# 세모 잔디 앞 낮은 돌 턱
for a, b in zip(edge_run([es2uv(30.3, -21.4), es2uv(30.3, -8.6)], 2.0)[:-1], edge_run([es2uv(30.3, -21.4), es2uv(30.3, -8.6)], 2.0)[1:]): coping(W, [a, b], lambda u, v: Y(h1s(S_(u, v))) + .08, C["cope"], w=.22, h=.10)
# 벽돌 담 3 (축 앞을 막아 선 긴 담) + 옆으로 이어진 낮은 벽돌 벽
AF = Fr((0.0, 0.0), (1.0, 0.0))                                              # 성당 축 틀: x = u, z = v
brick_wall(AF, _AXW - .55, _AXW + .05, AXN, AXS - .02, Y(7.2), Y(11.45))
for hh in (.48, .86): W.beam((_AXW + .95, Y(11.2) + hh, AXN + .1), (_AXW + .95, Y(11.2) + hh, AXS - .1), .04, .04, C["steel"])                # 담에서 한 걸음 물러선 가는 난간
for v in np.linspace(AXN + .1, AXS - .1, 6): W.beam((_AXW + .95, Y(11.18), v), (_AXW + .95, Y(11.2) + .86, v), .04, .04, C["steel"])
for (u0, u1, v0, v1, ha, hb) in ((-82.1, -77.0, -6.6, -5.72, 10.4, 13.1),):      # 계단 1 북쪽의 흰 날개벽
    for vv in (v0, v1): W.quad(V3(u0 - 1.4, Y(9.6), vv), V3(u1, Y(9.6), vv), V3(u1, Y(hb) + .95, vv), V3(u0 - 1.4, Y(ha) + .95, vv), C["panel"])
    W.quad(V3(u0 - 1.4, Y(ha) + .95, v0), V3(u1, Y(hb) + .95, v0), V3(u1, Y(hb) + .95, v1), V3(u0 - 1.4, Y(ha) + .95, v1), C["cope"])
    for uu, hh in ((u0 - 1.4, ha), (u1, hb)): W.quad(V3(uu, Y(9.6), v0), V3(uu, Y(hh) + .95, v0), V3(uu, Y(hh) + .95, v1), V3(uu, Y(9.6), v1), C["panel"])
for k in range(5):                                                            # 계단 1 남쪽: 벽돌과 나무로 만든 앉는 단
    u0 = -82.1 + 1.02 * k; yt = Y(11.2) + .54 * (k + 1); box(W, u0, -77.0, Y(10.2), yt - .07, 1.52, 3.5, C["rust"], top=C["bpave"]); box(W, u0 + .06, u0 + .66, yt - .07, yt, 1.6, 3.42, C["timber"])
    GLOW["ball"].append(sp(u0 - .05, yt - .25, 2.5))
box(W, -77.0, -64.9, Y(12.2), Y(13.9) + .42, AXS - .02, AXS + .34, C["rust"], top=C["rcap"]); box(W, -71.8, -64.9, Y(12.6), Y(13.9) + .42, AXN - .34, AXN + .02, C["rust"], top=C["rcap"])     # 가운데 마당 옆 벽돌 턱(앉을 수 있어요)
box(W, -76.6, -65.2, Y(13.9) + .42, Y(13.9) + .48, AXS + .0, AXS + .32, C["timber"])
for (u, v) in ((-73.0, -4.9), (-67.0, -4.9), (-67.0, 1.0), (-73.0, 1.0)): box(W, u - .13, u + .13, Y(13.9), Y(13.9) + .55, v - .13, v + .13, C["iron"]); box(DT, u - .135, u + .135, Y(13.9) + .40, Y(13.9) + .48, v - .135, v + .135, C["led"]); GLOW["lamp"].append(sp(u, Y(13.9) + .5, v))
SF.box(W, 34.655, 34.725, Y(4.9), Y(HD) + .002, -59.3, -21.6, C["cope"])                                          # 아래 마당과 안쪽 바닥 사이 이음턱
# 유리 천창(움푹한 네모 자리)
SF.box(W, 47.2, 49.8, Y(12.9) + .02, Y(12.9) + .10, -11.8, 2.4, C["glassd"])
for s in np.arange(-11.6, 2.5, 1.2): SF.box(W, 47.2, 49.8, Y(12.9) + .08, Y(12.9) + .15, s - .03, s + .03, C["steel"])
for a, b in (((47.12, -12.03), (49.83, -12.03)), ((49.83, -12.03), (49.83, 2.63)), ((49.83, 2.63), (47.12, 2.63)), ((47.12, 2.63), (47.12, -12.03))):                        # 밑벽: 땅이 낮은 쪽도 흙까지 닿게
    n_ = int(math.dist(a, b) / 1.2) + 1
    for k in range(n_):
        p, q = (np.array(es2uv(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) for t in (k / n_, (k + 1) / n_)); lo = [min(base(c[0] + dx, c[1] + dz) for dx in (-.5, 0, .5) for dz in (-.5, 0, .5)) - .4 for c in (p, q)]
        W.quad(V3(p[0], lo[0], p[1]), V3(q[0], lo[1], q[1]), V3(q[0], Y(12.9) + .12, q[1]), V3(p[0], Y(12.9) + .12, p[1]), C["panel"])
for e in (47.15, 48.5, 49.72): SF.box(W, e, e + .08, Y(12.9) + .05, Y(12.9) + .45 if e != 48.5 else Y(12.9) + .16, -12.0, 2.6, C["panel"], top=C["cope"])
for s in (-12.0, 2.5): SF.box(W, 47.15, 49.8, Y(12.9) + .05, Y(12.9) + .45, s, s + .1, C["panel"], top=C["cope"])
# 둥근 마당: 남동쪽 굽은 등받이 벽과 나무 앉음판, 바닥 둥근 무늬
for k in range(26):
    a0, a1 = math.radians(-62 + 6 * k), math.radians(-62 + 6 * (k + 1)); A0 = math.atan2(NE[1], NE[0]); p = lambda r, a, h: V3(CPC[0] + r * math.cos(a + A0), Y(h), CPC[1] + r * math.sin(a + A0))
    for r0, r1, h0, h1, c, tp in ((4.72, 5.12, 7.4, 8.75, C["panel"], C["cope"]), (4.24, 4.72, 7.4, 8.02, C["panel2"], C["timber"])):
        W.quad(p(r0, a0, h0), p(r0, a1, h0), p(r0, a1, h1), p(r0, a0, h1), c); W.quad(p(r1, a0, h0), p(r1, a1, h0), p(r1, a1, h1), p(r1, a0, h1), c); W.quad(p(r0, a0, h1), p(r0, a1, h1), p(r1, a1, h1), p(r1, a0, h1), tp)
    if k % 5 == 2: GLOW["ball"].append(sp(*p(4.2, a0, 7.75)))
for r0, r1 in ((1.0, 1.35), (2.6, 2.85)):
    for k in range(40): a0, a1 = 2 * math.pi * k / 40, 2 * math.pi * (k + 1) / 40; q = lambda r, a: V3(CPC[0] + r * math.cos(a), Y(7.6) + .006, CPC[1] + r * math.sin(a)); W.quad(q(r0, a0), q(r1, a0), q(r1, a1), q(r0, a1), C["dark"])

# ════════════════════════ 북쪽: 주차장 문 · 승강기 타는 곳 · 빈 방 · 승강기 탑 ════════════════════════
def np_(e, h, s): return SF.p(e, Y(h), s)
GF = Fr(es2uv(*BDE), np.array(es2uv(*P1E)) - np.array(es2uv(*BDE))); GLn = math.dist(BDE, P1E)               # 주차장 문 앞면 틀: x = 꺾이는 기둥 → 남쪽 끝, z + = 바깥
LF = Fr(es2uv(*BDE), np.array(es2uv(*LCE)) - np.array(es2uv(*BDE))); LLn = math.dist(BDE, LCE)               # 승강기 타는 곳 앞면 틀: x = 기둥 → 북쪽 모서리, z − = 바깥
CF = Fr(es2uv(26.27, 0.0), DS)
# ① 주차장: 안쪽 어두운 방
_gi = Polygon([GF.uv(.1, .3), GF.uv(GLn - .1, .3), GF.uv(GLn - .1, -11.0), GF.uv(.1, -11.0)]); surface(W, _gi, flat(Y(HG) - .015), lambda u, v: shade(C["gfloor"], .30 + .62 * clamp01(-(np.array([u, v]) - GF.o) @ GF.b / 4.0)), step=1.2)
_gw = M("#1f2428", "stucco"); _gd = M("#0f1214", "plain")
wall_run(W, [GF.uv(.1, -.1), GF.uv(.1, -11.0)], flat(Y(HG) - .3), flat(Y(4.6)), _gw); wall_run(W, [GF.uv(GLn - .1, -.1), GF.uv(GLn - .1, -11.0)], flat(Y(HG) - .3), flat(Y(4.6)), _gw); wall_run(W, [GF.uv(.1, -11.0), GF.uv(GLn - .1, -11.0)], flat(Y(HG) - .3), flat(Y(4.6)), _gd)
soffit(W, Polygon([GF.uv(.1, -.3), GF.uv(GLn - .1, -.3), GF.uv(GLn - .1, -11.0), GF.uv(.1, -11.0)]), flat(Y(4.55)), _gd)
for x in (2.2, 6.4):                                                           # 천장 등 · 배관
    for z in (-2.6, -5.6, -8.6): GF.box(W, x - .6, x + .6, Y(4.42), Y(4.50), z - .07, z + .07, M("#5f6a70", "plain")); GLOW["lamp"].append(sp(*GF.p(x, Y(4.3), z)))
for z in (-1.6, -4.4, -7.4): GF.box(W, .1, GLn - .1, Y(4.25), Y(4.55), z - .15, z + .15, M("#23282b", "plain"))
for (x, z) in ((3.75, -5.4), (3.75, -9.6)):                                    # 가운데 기둥(잿빛 띠)
    GF.box(W, x - .34, x + .34, Y(HG) - .1, Y(4.55), z - .34, z + .34, M("#8d979e", "plain"))
    for h0, h1, c in ((2.35, 2.62, C["stripe"]), (2.72, 2.79, C["stripe"]), (HG, HG + .55, C["stripe"])): GF.box(W, x - .345, x + .345, Y(h0), Y(h1), z - .345, z + .345, c)
for k in range(9): GF.box(DT, .55, .63, Y(HG) + .14 * k, Y(HG) + .14 * k + .14, -.16, -.08, C["ylane"] if k % 2 else C["black"])                                                     # 모서리 노랑·검정 보호대
for (x, z, c) in ((3.05, -5.3, "#8b9499"), (4.5, -5.3, "#8b9499")):            # 차단기 · 요금 기계
    GF.box(W, x - .2, x + .2, Y(HG) - .02, Y(HG) + 1.25, z - .25, z + .25, M(c, "plain")); GF.box(DT, x - .15, x + .15, Y(HG) + .72, Y(HG) + 1.12, z + .25, z + .262, C["dk"]); GF.box(DT, x - .10, x + .10, Y(HG) + .84, Y(HG) + 1.06, z + .262, z + .268, M("#7fc5e8", "plain"))
for x0, x1, x in ((.75, 2.9, 2.95), (4.6, 7.4, 4.6)):                          # 차단 막대(빨강·흰색)
    n_ = 7
    for k in range(n_): a, b = x0 + (x1 - x0) * k / n_, x0 + (x1 - x0) * (k + 1) / n_; GF.box(W, a, b, Y(HG) + .92, Y(HG) + 1.0, -5.78, -5.72, C["wpaint"] if k % 2 else M("#c73a30", "plain"))
    GF.box(W, x - .14, x + .14, Y(HG), Y(HG) + 1.08, -5.9, -5.6, M("#8f7a3a", "plain"))
for (x, z, c, yw) in ((1.6, -8.9, "#5a6066", 0.0), (7.7, -8.7, "#6b7075", 0.0)):
    q = GF.uv(x, z); m_ = Mesh(); car(m_, "sedan", H(c)); place(W, m_, q[0], Y(HG), q[1], yaw_f(GF.b[0], GF.b[1]))
for x0 in (1.0, 3.0, 4.7, 6.7, 8.6): GF.box(DT, x0 - .05, x0 + .05, Y(HG) - .01, Y(HG) + .006, -10.6, -6.2, C["wpaint"])
# ② 앞면 띠(밝은 화강석 세로판)와 글자
GF.box(W, -.12, GLn + .06, Y(4.12), Y(HD) - .04, -.34, .10, C["vpan"], top=C["cope"]); GF.box(W, -.14, GLn + .08, Y(HD) - .06, Y(HD) + .05, -.36, .15, C["cope"])
LF.box(W, -.06, LLn + .10, Y(4.05), Y(HD) - .04, -.10, .34, C["vpan"], top=C["cope"]); LF.box(W, -.06, LLn + .15, Y(HD) - .06, Y(HD) + .05, -.15, .36, C["cope"])
GF.box(W, GLn - .42, GLn + .06, Y(HG) - .5, Y(4.2), -.9, .10, C["vpan"])                                                                         # 남쪽 끝 벽
for (x, h, c) in ((2.28, 4.56, "#d2382f"), (3.86, 4.90, "#d2382f"), (6.62, 4.66, "#2f9a53")): disc(DT, GF, x, Y(h), .115, .25, M(c, "plain"))                # 빨강 ⊖ · 빨강 ⓟ · 초록 ↑
GF.box(DT, 2.12, 2.44, Y(4.52), Y(4.60), .115, .122, C["wpaint"]); letters("P", GF, 3.66, 4.06, Y(4.70), Y(5.08), .124, fg="#ffffff"); letters("↑", GF, 6.42, 6.82, Y(4.48), Y(4.86), .124, fg="#ffffff")
letters("OUT", GF, 2.62, 3.46, Y(4.36), Y(4.78), .112, fg="#232527"); letters("공영주차장", GF, 4.20, 6.12, Y(4.68), Y(5.16), .112, fg="#232527"); letters("IN", GF, 6.96, 7.46, Y(4.46), Y(4.88), .112, fg="#232527")
GF.box(DT, 4.46, 5.58, Y(4.36), Y(4.60), .10, .118, M("#e6da2c", "plain")); letters("◎ 제한높이 2.3m", GF, 4.46, 5.58, Y(4.37), Y(4.59), .121, fg="#26323c")
GF.box(W, 4.1, 7.6, Y(3.92), Y(3.98), .02, .08, M("#e6da2c", "plain"))                                                                            # 높이 막대
for x in (4.3, 7.4): W.beam(tuple(GF.p(x, Y(3.95), .05)), tuple(GF.p(x, Y(4.14), .05)), .02, .02, C["steel2"])
GF.box(DT, 1.35, 1.75, Y(4.98), Y(5.06), .12, .42, C["dk"]); GF.box(DT, 1.5, 1.6, Y(5.02), Y(5.12), .08, .2, C["steel2"])                            # 감시 카메라
for x in np.arange(.8, GLn, 1.6): GLOW["ball"].append(sp(*GF.p(x, Y(4.02), .3)))
# ③ 꺾이는 기둥 · 승강기 타는 곳(유리 앞방)
LF.box(W, -.36, .34, Y(HG) - .3, Y(4.1), -.06, .62, C["wpaint"])
for h0, h1 in ((2.35, 2.62), (2.72, 2.79)): LF.box(W, -.37, .35, Y(h0), Y(h1), -.07, .63, C["stripe"])
LF.box(W, LLn - 1.02, LLn + .04, Y(HG) - .6, Y(4.1), -.04, .9, C["vpan"]); LF.box(DT, LLn - .42, LLn - .18, Y(3.2), Y(3.5), -.06, -.04, M("#26365e", "plain")); LF.box(DT, LLn - .35, LLn - .25, Y(3.27), Y(3.43), -.065, -.06, C["wpaint"])
x0_, x1_, hl = .34, LLn - 1.02, 3.72
_lo = Polygon([LF.uv(.2, .1), LF.uv(x1_, .1), LF.uv(x1_, 4.2), LF.uv(.2, 4.2)]); surface(W, _lo, flat(Y(HG)), soft2(C["slab"], C["slab2"], .6), step=1.5); soffit(W, _lo, flat(Y(hl + .1)), C["wpaint"])
for p_, q_ in ((LF.uv(.2, .4), LF.uv(.2, 4.2)), (LF.uv(.2, 4.2), LF.uv(x1_, 4.2)), (LF.uv(x1_, 4.2), LF.uv(x1_, .4))): wall_run(W, [p_, q_], flat(Y(HG) - .1), flat(Y(hl + .15)), C["paint"])
LF.box(W, x0_, x1_, Y(hl), Y(4.1), .26, .36, C["vpan"]); LF.box(W, x0_ - .02, x1_ + .02, Y(HG) - .7, Y(HG) + .015, -.03, .36, C["cope"])
_xs = [x0_, 1.0, 1.66, 2.32, 3.02, 3.66, x1_]
for k, x in enumerate(_xs): LF.box(W, x - .035, x + .035, Y(HG), Y(hl), .26, .34, C["iron2"])
for h in (HG + .02, 2.62, 3.24, hl - .04): LF.box(W, x0_, x1_, Y(h) - .025, Y(h) + .025, .265, .335, C["iron2"])
for a, b in zip(_xs[:-1], _xs[1:]): PN.quad(LF.p(a + .03, Y(HG) + .05, .30), LF.p(b - .03, Y(HG) + .05, .30), LF.p(b - .03, Y(hl) - .05, .30), LF.p(a + .03, Y(hl) - .05, .30), GLD)
LF.box(W, 2.98, 3.06, Y(HG), Y(HG) + 2.1, .22, .34, C["steel"]); LF.box(W, 3.62, 3.70, Y(HG), Y(HG) + 2.1, .22, .34, C["steel"]); LF.box(W, 2.98, 3.70, Y(HG) + 2.05, Y(HG) + 2.13, .22, .34, C["steel"]); LF.box(DT, 3.06, 3.62, Y(HG) + .05, Y(HG) + 2.05, .25, .262, C["glassd"]); LF.box(DT, 3.12, 3.15, Y(HG) + .8, Y(HG) + 1.3, .19, .24, C["steel"]); LF.box(DT, 3.22, 3.5, Y(HG) + 1.25, Y(HG) + 1.6, .24, .25, C["wpaint"])
LF.box(DT, .36, 2.94, Y(2.62), Y(3.06), .215, .235, M("#eef0f2", "plain"))
_lt = Fr(LF.uv(2.94, .21), -LF.a); letters("승강기 타는곳", _lt, .1, 1.72, Y(2.64), Y(3.04), 0.0, fg="#2b3f8c"); _lt.box(DT, 1.85, 2.38, Y(2.82), Y(2.87), -.006, .0, M("#c0392f", "plain")); DT.tri(_lt.p(2.36, Y(2.74), .001), _lt.p(2.52, Y(2.845), .001), _lt.p(2.36, Y(2.95), .001), M("#c0392f", "plain"))
LF.box(W, 1.3, 2.5, Y(HG), Y(HG) + 2.15, 4.12, 4.2, C["steel"]); LF.box(DT, 1.89, 1.91, Y(HG), Y(HG) + 2.15, 4.10, 4.12, C["iron"]); LF.box(DT, 2.7, 2.82, Y(HG) + 1.05, Y(HG) + 1.3, 4.14, 4.19, C["led"])      # 안쪽 승강기 문
GLOW["lamp"].append(sp(*LF.p(1.9, Y(3.5), 2.0))); WARM.append(sp(*LF.p(1.9, Y(2.9), .1))); LF.box(DT, 1.2, 2.6, Y(hl) + .04, Y(hl) + .09, 1.6, 1.8, C["led"])
wall_run(W, [es2uv(*LCE), es2uv(41.6, -59.4)], flat(Y(.6)), lambda u, v: Y(HD if E_(u, v) < 34.3 else HU) - .02, C["panel"], seg=1.2)          # 북쪽 옆벽
wall_run(W, [es2uv(34.35, -59.39), es2uv(34.35, -58.75)], flat(Y(HD) - .2), flat(Y(HU) - .02), C["panel"])
SF.box(W, 34.35, 36.9, Y(HD) - .1, Y(HU) - .4, -59.38, -58.75, C["panel"])
# ④ 앞마당: 주황 고무 봉, 흰 빗금, 배수로
CONE = [(25.2, -56.3), (25.7, -55.35), (26.2, -54.5), (26.65, -53.7), (27.1, -52.85), (27.6, -52.0), (28.1, -51.1), (29.3, -51.3), (30.4, -51.9), (31.4, -52.2), (16.9, -52.0), (17.9, -52.9), (18.9, -53.5), (19.95, -54.0), (20.9, -54.2)]
for e, s in CONE:
    u, v = es2uv(e, s); y_ = (Y(hpf(u, v)) if FCP.contains(Point(u, v)) else y50(u, v)); W.cyl((u, v), .11, .10, y_ - .02, y_ + .04, C["black"], seg=9)
    for k in range(5): W.cyl((u, v), .048, .046, y_ + .04 + .145 * k, y_ + .04 + .145 * (k + 1), C["wpaint"] if k == 3 else C["cone"], seg=9, cap=k == 4)
def fq(pts, col, dy=.014): W.quad(*[V3(*(lambda q: (q[0], Y(hpf(*q)) + dy if not ROAD50.contains(Point(q)) else y50(*q) + dy, q[1]))(es2uv(*p))) for p in pts], col)
HQ = [np.array(p) for p in ((32.55, -55.1), (31.75, -54.5), (27.5, -57.8), (28.25, -58.75))]                                                  # 기둥에서 골목 쪽으로 비스듬한 사람 길
hq = lambda t, o: tuple(HQ[0] * (1 - t) * (1 - o) + HQ[1] * (1 - t) * o + HQ[2] * t * o + HQ[3] * t * (1 - o))
for k in range(12): a, b = .02 + k * .08, .02 + k * .08 + .045; fq([hq(a, .12), hq(b, .12), hq(b, .88), hq(a, .88)], C["wpaint"] if k < 11 else C["ylane"])
for o in (0.0, .94):
    for k in range(4): fq([hq(k / 4, o), hq((k + 1) / 4, o), hq((k + 1) / 4, o + .06), hq(k / 4, o + .06)], C["wpaint"])
fq([hq(0, 0), hq(.012, 0), hq(.012, 1), hq(0, 1)], C["wpaint"]); fq([hq(.985, 0), hq(1, 0), hq(1, 1), hq(.985, 1)], C["wpaint"])
DL, DR = np.array((29.7, -59.65)), np.array((20.35, -53.6)); _dn = np.array([DR[1] - DL[1], -(DR[0] - DL[0])]); _dn = _dn / np.linalg.norm(_dn) * .52                        # 골목과 마당 사이 쇠 격자 배수로
for k in range(22):
    a, b = DL + (DR - DL) * k / 22, DL + (DR - DL) * (k + 1) / 22; fq([tuple(a), tuple(b), tuple(b + _dn), tuple(a + _dn)], M("#6f7679", "plain"), .018)
    for j_ in range(5): c = a + (b - a) * (j_ + .25) / 5; d = a + (b - a) * (j_ + .62) / 5; fq([tuple(c + _dn * .1), tuple(d + _dn * .1), tuple(d + _dn * .9), tuple(c + _dn * .9)], C["dk"], .022)
# ⑤ 승강기 앞 단과 경사로 2 의 얇은 바닥판(아래는 빈 방)
TH = .46
_zs = {z["n"]: z for z in ZN}
for nm in ("turnn", "eu", "ramp_b1"):
    z_ = _zs[nm]; hf = z_["h"]; soffit(W, z_["p"], lambda u, v, hf=hf: Y(hf(u, v)) - TH, C["wpaint"])
def fascia(pts, hf): wall_run(W, pts, lambda u, v: Y(hf(u, v)) - TH, lambda u, v: Y(hf(u, v)) + .02, C["vpan"]); coping(W, pts, lambda u, v: Y(hf(u, v)) + .01, C["cope"], w=.22, h=.07, out=.0)
fascia([es2uv(34.35, -59.4), es2uv(34.35, -56.8)], lambda u, v: HU); fascia([es2uv(34.0, -51.4), es2uv(34.0, -48.7), es2uv(34.7, -48.7), es2uv(34.7, -33.0)], lambda u, v: hBs(S_(u, v))); fascia([es2uv(34.0, -51.4), es2uv(36.2, -51.4), es2uv(36.2, -56.8)], lambda u, v: HU - .05)
_ud1, _ud2 = SFpoly(34.35, 36.9, -58.75, -48.7), SFpoly(34.7, 36.6, -48.7, -33.0)
for q_ in (_ud1.union(SFpoly(34.0, 34.4, -51.4, -48.7)), _ud2): surface(W, q_.buffer(.01), flat(Y(HD)), l1col, step=1.5)
BW = M("#c4c8c8", "panel")
wall_run(W, [es2uv(36.9, -58.75), es2uv(36.9, -48.7), es2uv(36.6, -48.7), es2uv(36.6, -33.0), es2uv(34.7, -33.0)], flat(Y(HD) - .05), lambda u, v: Y(hBs(S_(u, v)) if S_(u, v) > -48.7 else HU) - TH + .02, BW)
wall_run(W, [es2uv(34.7, -44.0), es2uv(34.7, -33.0)], flat(Y(HD) - .05), lambda u, v: Y(hAs(S_(u, v))), C["vpan"])                                 # 경사로 1 의 안쪽 벽
glass_rail(W, [es2uv(34.62, -43.6), es2uv(34.62, -34.0)], lambda u, v: Y(hAs(S_(u, v))), h=.92, mid=True)
def win(m, F, x0, x1, h0, h1, z, door=False, sash=True, warm=False):
    """흰 틀 유리창(문). z = 벽 앞면, 앞은 −z 쪽."""
    F.box(m, x0 - .06, x1 + .06, Y(h0) - (0 if door else .06), Y(h1) + .06, z - .07, z - .01, C["white"]); F.box(m, x0, x1, Y(h0) + (.04 if door else 0), Y(h1), z - .085, z - .07, C["glassd"])
    if sash: F.box(m, (x0 + x1) / 2 - .025, (x0 + x1) / 2 + .025, Y(h0), Y(h1), z - .10, z - .085, C["white"])
    if warm: WARM.append(sp(*F.p((x0 + x1) / 2, Y((h0 + h1) / 2), z - .4)))
BF1, BF2 = Fr(es2uv(36.9, 0.0), -DS), Fr(es2uv(36.6, 0.0), -DS)                # 뒷벽 틀: x = −s(북쪽), 앞(서쪽) = −z
BF1.box(W, 55.55, 58.45, Y(HD), Y(HD) + 2.5, -.06, .0, C["white"])
for x0, x1 in ((55.65, 56.55), (56.6, 57.45), (57.5, 58.35)): BF1.box(W, x0, x1, Y(HD) + .06, Y(HD) + 2.05, -.075, -.06, C["glassd"]); BF1.box(W, x0, x1, Y(HD) + 2.12, Y(HD) + 2.42, -.075, -.06, C["glassd"])
WARM.append(sp(*BF1.p(57.0, Y(6.6), -.5))); win(W, BF1, 53.4, 54.2, 6.3, 7.3, 0.0)
for x in (47.5, 45.4, 43.2, 41.0, 38.8): win(W, BF2, x - .5, x + .5, 6.25, 7.2, 0.0, warm=x in (45.4, 41.0))
BF2.box(W, 46.0, 46.06, Y(HD), Y(HD) + .5, -.3, -.02, C["steel2"])
for s in (-57.2, -53.0, -46.4, -42.4, -38.4): q = np_(35.6, 0, s); hc = (HU if s < -48.7 else hBs(s)) - TH; W.cyl((q[0], q[2]), .09, .09, Y(hc) - .04, Y(hc), C["led"], seg=10); GLOW["lamp"].append(sp(q[0], Y(hc) - .2, q[2]))
for (s, e) in ((-57.6, 35.4), (-55.9, 35.3)):                                  # 바깥 탁자와 걸상
    u, v = es2uv(e, s); W.cyl((u, v), .04, .04, Y(HD), Y(HD) + .7, C["steel2"], seg=7); W.cyl((u, v), .42, .42, Y(HD) + .7, Y(HD) + .74, C["wpaint"], seg=14)
    for a in (.4, 2.5, 4.6): q = (u + .72 * math.cos(a), v + .72 * math.sin(a)); W.box((q[0], Y(HD), q[1]), (.38, .44, .38), C["steel2"], yaw=-a, top=M("#5b6f8c", "plain")); W.box((q[0] + .17 * math.cos(a), Y(HD) + .44, q[1] + .17 * math.sin(a)), (.05, .42, .38), M("#5b6f8c", "plain"), yaw=-a)
SF.box(W, 34.02, 35.9, Y(HD) - .05, Y(8.5) - TH, -50.2, -48.66, C["perf"])      # 구멍 뚫린 쇠판 상자
for s in np.arange(-50.2, -48.6, .385): SF.box(W, 33.99, 34.02, Y(HD), Y(8.5) - TH, s - .012, s + .012, C["steel2"])
for e in np.arange(34.02, 35.95, .47): SF.box(W, e - .012, e + .012, Y(HD), Y(8.5) - TH, -50.23, -50.2, C["steel2"])
for h in (HD + .02, 6.65, 8.0): SF.box(W, 33.985, 34.02, Y(h) - .02, Y(h) + .02, -50.22, -48.66, C["steel2"]); SF.box(W, 34.0, 35.9, Y(h) - .02, Y(h) + .02, -50.235, -50.2, C["steel2"])
# ⑥ 북쪽 흰 계단: 아래가 비어 있는 얇은 계단
F_, n_, r_, t_, w_, _h = FL["e1"]; L_ = n_ * t_; he = lambda x: HD + (HU - HD) * x / L_
for k in range(n_): F_.box(W, k * t_, (k + 1) * t_ + .03, Y(max(HD - .05, he(k * t_) - .16)), Y(HD) + r_ * (k + 1), .12, w_ - .12, G2, top=G1); F_.box(W, k * t_ - .01, k * t_ + .05, Y(HD) + r_ * (k + 1) - .02, Y(HD) + r_ * (k + 1) + .004, .12, w_ - .12, C["cope"])
for z0, z1 in ((0.0, .12), (w_ - .12, w_)):
    xs = [0, .9, L_]; lo = [HD - .05, HD - .05, HU - TH]; hi = [HD + .28, he(.9) + .28, HU + .06]
    for z in (z0, z1):
        for k in range(2): W.quad(F_.p(xs[k], Y(lo[k]), z), F_.p(xs[k + 1], Y(lo[k + 1]), z), F_.p(xs[k + 1], Y(hi[k + 1]), z), F_.p(xs[k], Y(hi[k]), z), C["vpan"])
    W.quad(F_.p(0, Y(hi[0]), z0), F_.p(L_, Y(hi[2]), z0), F_.p(L_, Y(hi[2]), z1), F_.p(0, Y(hi[0]), z1), C["cope"]); W.quad(F_.p(0, Y(lo[0]), z0), F_.p(0, Y(hi[0]), z0), F_.p(0, Y(hi[0]), z1), F_.p(0, Y(lo[0]), z1), C["vpan"])
W.quad(F_.p(.9, Y(HD - .05), w_), F_.p(L_, Y(HU - TH), w_), F_.p(L_, Y(HU - TH), 0), F_.p(.9, Y(HD - .05), 0), C["wpaint"])
for z in (.06, w_ - .06): glass_rail(W, [F_.uv(0.02, z), F_.uv(L_, z)], lambda u, v: Y(he(clamp01(((np.array([u, v]) - F_.o) @ F_.a) / L_) * L_)) + .12, h=.98, post=1.35, mid=True)
# ⑦ 유리 승강기 탑: 옅은 청록 큰 유리판
TE0, TE1, TS0, TS1 = 41.6, 49.6, -59.5, -53.4; ht = 20.1
for face in range(4):
    if face < 2: L_ = TE1 - TE0; P = (lambda t, h, o, f=face: SF.p(TE0 + t, Y(h), (TS0 - o) if f == 0 else (TS1 + o)))
    else: L_ = TS1 - TS0; P = (lambda t, h, o, f=face: SF.p((TE0 - o) if f == 2 else (TE1 + o), Y(h), TS0 + t))
    hs0 = (HU, 12.0, HU, HU)[face]; nx = int(round(L_ / 1.02)); rows = [hs0] + [h for h in (11.35, 13.35, 15.35, 17.6) if h > hs0 + .4] + [ht]
    W.quad(P(0, .6, 0), P(L_, .6, 0), P(L_, hs0, 0), P(0, hs0, 0), C["panel"])
    for i in range(nx):
        for a, b in zip(rows[:-1], rows[1:]): t0, t1 = L_ * i / nx, L_ * (i + 1) / nx; W.quad(P(t0, a, 0), P(t1, a, 0), P(t1, b, 0), P(t0, b, 0), jitc(M("#dfeae6", "stucco") if face in (0, 3) else C["tgl"] if R.chance(.7) else C["tgl2"], .03))
    for i in range(nx + 1): t = L_ * i / nx; a, b = P(max(0, t - .022), 0, .03), P(min(L_, t + .022), 0, .03); W.quad(V3(a[0], Y(hs0), a[2]), V3(b[0], Y(hs0), b[2]), V3(b[0], Y(ht), b[2]), V3(a[0], Y(ht), a[2]), C["tfr"])
    for h in rows: W.quad(P(0, h - .03, .034), P(L_, h - .03, .034), P(L_, h + .03, .034), P(0, h + .03, .034), C["tfr"])
    for k in range(2): GLOW["shop"].append(sp(*P(L_ * (.3 + .4 * k), 14.5, .5)))
SF.box(W, TE0 - .05, TE1 + .05, Y(ht), Y(ht) + .10, TS0 - .05, TS1 + .05, C["steel2"], top=M("#8d8676", "stucco"))
for e, s, d in ((46.0, -56.0, .9),): u, v = es2uv(e, s); W.cyl((u, v), .05, .05, Y(ht), Y(ht) + 1.5, C["steel2"], seg=7); W.beam((u - d, Y(ht) + 1.45, v), (u + d, Y(ht) + 1.45, v), .07, .07, C["steel2"]); [W.box((u + q, Y(ht) + 1.45, v), (.3, .22, .3), C["steel"]) for q in (-d, 0, d)]
SF.box(W, 40.1, 41.62, Y(11.95), Y(12.20), -57.3, -53.6, C["wpaint"], top=C["cope"]); SF.box(W, 44.9, 48.6, Y(15.12), Y(15.38), -53.42, -51.9, C["wpaint"], top=C["cope"])                                       # 문 앞 차양 둘
SF.box(W, 41.50, 41.62, Y(HU), Y(HU) + 2.25, -56.5, -54.9, C["steel2"]); SF.box(W, 41.47, 41.50, Y(HU) + .03, Y(HU) + 2.15, -56.35, -55.05, C["steel"]); SF.box(DT, 41.455, 41.47, Y(HU), Y(HU) + 2.15, -55.71, -55.69, C["iron"]); SF.box(DT, 41.48, 41.52, Y(HU) + 1.0, Y(HU) + 1.25, -54.7, -54.55, C["led"])
SF.box(W, 46.0, 47.6, Y(12.2), Y(12.2) + 2.25, -53.42, -53.30, C["steel2"]); SF.box(W, 46.15, 47.45, Y(12.2) + .03, Y(12.2) + 2.15, -53.30, -53.27, C["steel"]); SF.box(DT, 46.79, 46.81, Y(12.2), Y(12.2) + 2.15, -53.27, -53.255, C["iron"]); SF.box(DT, 45.7, 45.85, Y(12.2) + 1.0, Y(12.2) + 1.25, -53.32, -53.28, C["led"])
GLOW["lamp"].append(sp(*np_(40.5, 11.7, -55.6))); GLOW["lamp"].append(sp(*np_(46.8, 14.9, -52.4)))
# ⑧ 혀 모양 계단을 두른 흰 벽(끝은 둥글어요)과 난간
_tw = [es2uv(39.88, -47.5), es2uv(39.88, -47.0)] + [es2uv(42.5 + 2.62 * math.cos(math.radians(a)), -47.0 + 2.62 * math.sin(math.radians(a))) for a in np.linspace(180, 0, 25)] + [es2uv(45.12, -47.0), es2uv(45.12, -47.5)]
for o_ in (0.0, .24): _p = [(q[0] + o_ * (q[0] - BSC[0]) / max(1e-6, math.hypot(q[0] - BSC[0], q[1] - BSC[1])), q[1] + o_ * (q[1] - BSC[1]) / max(1e-6, math.hypot(q[0] - BSC[0], q[1] - BSC[1]))) for q in _tw]; wall_run(W, _p, flat(Y(9.2 if o_ else 10.6)), flat(Y(11.62)), C["vpan"], seg=.6)
coping(W, [(q[0] + .12 * (q[0] - BSC[0]) / 2.62, q[1] + .12 * (q[1] - BSC[1]) / 2.62) for q in _tw], flat(Y(11.60)), C["cope"], w=.28, h=.07, out=.0)
glass_rail(W, [(q[0] + .12 * (q[0] - BSC[0]) / 2.62, q[1] + .12 * (q[1] - BSC[1]) / 2.62) for q in _tw], flat(Y(11.66)), h=.42, post=1.3)
glass_rail(W, [es2uv(42.5, -50.1), es2uv(42.5, -47.6)], flat(Y(11.9)), h=.5)
LWF = Fr(es2uv(30.015, 0.0), DS)
# ════════════════════════ 바오로관과 그 앞마당 · 축대 위 하얀 사무동 · 어귀의 흰 가게 ════════════════════════
def curia():
    """바오로관: 붉은 벽돌 네 층, 꼭대기의 긴 띠창, 벽에 바로 붙인 흰 세로 글자, 골목 쪽 들머리와 둥근 검은 차양."""
    P = [tuple(c) for c in BLD["curia"]]; A, C_, D_, B_ = P; br = M("#7b605b", "rtile"); top = 20.5; y0 = Y(2.0); fr, gl, wh = M("#2d3136", "plain"), C["glassd"], M("#eceeee", "plain")
    for a, b in ((A, C_), (C_, D_), (D_, B_), (B_, A)):
        W.quad(V3(a[0], y0, a[1]), V3(b[0], y0, b[1]), V3(b[0], Y(top), b[1]), V3(a[0], Y(top), a[1]), br)
    cx, cz = np.mean([p[0] for p in P]), np.mean([p[1] for p in P]); inn = [(p[0] + (cx - p[0]) * .05, p[1] + (cz - p[1]) * .05) for p in P]
    for k in range(4):
        a, b, ai, bi = P[k], P[(k + 1) % 4], inn[k], inn[(k + 1) % 4]; W.quad(V3(a[0], Y(top), a[1]), V3(b[0], Y(top), b[1]), V3(bi[0], Y(top), bi[1]), V3(ai[0], Y(top), ai[1]), M("#5b4a45", "plain")); W.quad(V3(ai[0], Y(top), ai[1]), V3(bi[0], Y(top), bi[1]), V3(bi[0], Y(top) - .8, bi[1]), V3(ai[0], Y(top) - .8, ai[1]), br)
    W.quad(*[V3(q[0], Y(top) - .8, q[1]) for q in inn], C["conc2"])
    WF, NF, EF, SFc = Fr(A, np.array(B_) - np.array(A)), Fr(C_, np.array(A) - np.array(C_)), Fr(D_, np.array(C_) - np.array(D_)), Fr(B_, np.array(D_) - np.array(B_))      # 서·북·동·남쪽 면 (z + = 바깥)
    LN = math.dist(C_, A)
    def w1(F, x0, x1, h0, h1, hop=True, warm=False):
        F.box(W, x0 - .05, x1 + .05, Y(h0) - .05, Y(h1) + .05, .004, .022, fr); F.box(W, x0, x1, Y(h0), Y(h1), .022, .030, gl); F.box(DT, x0, x1, Y(h0 + (h1 - h0) * .34) - .025, Y(h0 + (h1 - h0) * .34) + .025, .030, .045, fr)
        F.box(W, x0 - .08, x1 + .08, Y(h0) - .11, Y(h0) - .05, .0, .07, M("#6b3f3a", "plain"))
        if hop: q = [F.p(x0 + .03, Y(h0) + .04, .24), F.p(x1 - .03, Y(h0) + .04, .24), F.p(x1 - .03, Y(h0 + (h1 - h0) * .33), .04), F.p(x0 + .03, Y(h0 + (h1 - h0) * .33), .04)]; W.quad(*q, M("#7f97a6", "plain"))
        if warm: WARM.append(sp(*F.p((x0 + x1) / 2, Y((h0 + h1) / 2), .4)))
    for k, (h0, h1) in enumerate(((3.35, 4.95), (8.1, 9.8), (11.95, 13.6))):
        for j, x in enumerate((3.2, 6.12, 9.15)): w1(WF, x, x + .72, h0, h1, hop=k == 0 or (j + k) % 3 == 0, warm=(j * 2 + k) % 4 == 1)
    w1(WF, 12.9, 13.6, 16.5, 18.1, hop=False)
    def ribbon(F, x0, x1, h0=16.3, h1=17.75, step=.74):
        F.box(W, x0, x1, Y(h0), Y(h1), .004, .024, M("#54748f", "plain")); n_ = max(2, round((x1 - x0) / step))
        for k in range(n_ + 1): x = x0 + (x1 - x0) * k / n_; F.box(W, x - .035, x + .035, Y(h0), Y(h1), .024, .05, fr)
        for h in (h0, h1): F.box(W, x0 - .04, x1 + .04, Y(h) - .04, Y(h) + .04, .0, .055, fr)
        for x in np.arange(x0 + 1.4, x1, 3.0): WARM.append(sp(*F.p(x, Y(h0 + .7), .4)))
    ribbon(WF, .12, 9.95); ribbon(NF, LN - 7.4, LN - .12)
    for k, ch in enumerate("답동주교좌성당"): letters(ch, WF, 1.45, 2.80, Y(14.42 - 1.29 * k), Y(15.66 - 1.29 * k), .06, fg="#f1f2f0")
    WF.box(W, 1.85, 3.0, Y(2.78), Y(3.92), .0, .05, M("#c9ced0", "plain")); WF.box(DT, 2.1, 2.75, Y(3.18), Y(3.62), .05, .058, M("#5c6a72", "plain"))                                       # 머릿돌 명판
    # 골목 쪽(북쪽) 면: 왼쪽 끝이 동쪽, 오른쪽 끝(LN)이 모서리
    X = lambda x: LN - x                                                       # 모서리에서 잰 거리
    for k, (h0, h1) in enumerate(((8.1, 9.8), (11.95, 13.6))):
        for j, x in enumerate((2.0, 5.1, 8.1, 10.6)): w1(NF, X(x + .72), X(x), h0, h1, hop=(j + k) % 2 == 0, warm=(j + k) % 3 == 1)
    NF.box(W, X(4.1), X(1.2), Y(2.4), Y(4.75), .004, .02, M("#1c1a1b", "plain")); NF.box(W, X(3.1), X(2.2), Y(2.9), Y(4.5), .02, .03, M("#41474b", "plain"))                                 # 움푹 들어간 들머리
    NF.box(W, X(6.15), X(4.55), Y(2.5), Y(4.95), .0, .05, M("#b9bec0", "plain"))
    for a, b in ((4.65, 5.3), (5.4, 6.05)): NF.box(W, X(b), X(a), Y(2.7), Y(4.85), .05, .06, gl)
    w1(NF, X(8.1), X(7.6), 2.95, 4.75, hop=False)
    n_ = 9                                                                     # 둥근 검은 차양(흰 살)
    for k in range(6):
        a0, a1 = k / 6 * 1.5708, (k + 1) / 6 * 1.5708; z0, z1 = .05 + 1.25 * math.sin(a0), .05 + 1.25 * math.sin(a1); h0, h1 = 4.95 + .85 * math.cos(a0), 4.95 + .85 * math.cos(a1)
        W.quad(NF.p(X(8.3), Y(h0), z0), NF.p(X(.95), Y(h0), z0), NF.p(X(.95), Y(h1), z1), NF.p(X(8.3), Y(h1), z1), M("#2a2526", "plain"))
        for j in range(n_ + 1): x = 8.3 - 7.35 * j / n_; W.beam(tuple(NF.p(X(x), Y(h0) + .02, z0)), tuple(NF.p(X(x), Y(h1) + .02, z1 + .01)), .05, .04, wh)
    NF.box(W, X(8.34), X(.91), Y(4.90), Y(4.97), 1.25, 1.32, wh)
    letters("바오로관", NF, X(4.3), X(1.35), Y(6.15), Y(6.95), .05, fg="#f4f5f3"); NF.box(DT, X(9.6), X(5.6), Y(5.95), Y(6.42), .0, .10, M("#2f7a4d", "plain")); NF.box(DT, X(5.55), X(4.5), Y(5.95), Y(6.42), .0, .10, wh)
    letters("친환경 농산물", NF, X(9.0), X(6.2), Y(6.0), Y(6.38), .106, fg="#f3f6f1"); NF.box(DT, X(.95), X(.45), Y(4.3), Y(4.6), .0, .02, M("#2c5aa8", "plain"))
    for F, L_ in ((SFc, math.dist(B_, D_)), (EF, math.dist(D_, C_))):
        for h0, h1 in ((11.95, 13.6), (16.4, 17.9)):
            for x in np.arange(1.6, L_ - 1.4, 2.9): w1(F, x, x + .72, h0, h1, hop=False)
    for (x, z) in ((3.0, -4.0), (8.0, -8.0)): q = WF.uv(x, z); W.box((q[0], Y(top) - .8, q[1]), (1.9, 1.3, 1.3), C["steel"], yaw=.1, top=C["panel2"])
curia()
# ── 바오로관 앞마당: 풀밭, 흰 화강석 꺾인 걸상 화단, 떨기나무 밭, 돌망태 ──
def hy(e, s, d=0.0): u, v = es2uv(e, s); return Y(hcc(u, v)) + d
def slab_poly(m, pts, h0, h1, col, top, **k):
    """길 좌표 다각형을 세운 낮은 돌 덩어리."""
    q = EP(*pts); xy = list(q.exterior.coords); lo, hi = h0, h1
    for a, b in zip(xy[:-1], xy[1:]): m.quad(V3(a[0], lo, a[1]), V3(b[0], lo, b[1]), V3(b[0], hi, b[1]), V3(a[0], hi, a[1]), col)
    surface(m, q, flat(hi), lambda u, v: top, step=3.0)
WS = M("#dcdedd", "stone")
for pts in ([(39.0, -68.9), (42.9, -68.6), (43.1, -67.2), (41.0, -67.2), (40.9, -65.7), (39.5, -65.8)], [(39.5, -63.7), (41.9, -64.2), (42.9, -62.4), (41.9, -61.2), (39.7, -61.1), (40.0, -61.9), (41.4, -62.2), (41.6, -62.9), (40.4, -62.9)]): slab_poly(W, pts, hy(*pts[0]) - .4, hy(*pts[0]) + .62, WS, WS)
for z_ in (LAWN_A, LAWN_B, BED_S, BED_N): surface(W, z_, lambda u, v: Y(hcc(u, v)) + (.10 if z_ is not BED_S else .28), lambda u, v: mix(C["lawn"], C["lawn2"], soft_t(u, v, 1.2)) if z_ is not BED_S else mix(C["lawn2"], C["soil2"], .4), step=1.4)
def curb_line(pts, hf, w=.13, h=.14, col=None):
    """비탈을 따라 매끈하게 기우는 낮은 돌 테두리."""
    P = edge_run(pts, 1.2); [W.beam((a[0], hf(*a), a[1]), (b[0], hf(*b), b[1]), w, h, col or C["cope"]) for a, b in zip(P[:-1], P[1:])]
for z_ in (LAWN_A, LAWN_B, BED_N): curb_line(list(z_.exterior.coords), lambda u, v: Y(hcc(u, v)) + .06)
wall_run(W, [es2uv(42.1, -53.42), es2uv(42.1, -51.38)], flat(Y(HU) - .1), flat(Y(12.2)), C["panel"])
for k in range(74):
    x0, z0, x1, z1 = BED_S.bounds; u, v = R.u(x0, x1), R.u(z0, z1)
    if BED_S.buffer(-.35).contains(Point(u, v)): E__, S__ = uv2es(u, v); bush(u, v, Y(hcc(u, v)) + .2, R.u(.5, .78), R.u(1.0, 1.6) if E__ > 32.6 else R.u(.7, .9), "shrub" if k % 5 else "hedge")
for k in range(40):
    x0, z0, x1, z1 = BED_N.bounds; u, v = R.u(x0, x1), R.u(z0, z1)
    if BED_N.buffer(-.3).contains(Point(u, v)): bush(u, v, Y(hcc(u, v)) + .05, R.u(.45, .7), R.u(1.0, 1.7), "shrub" if k % 4 else "hedge")
for e, s, r_ in ((45.0, -60.6, 1.0), (46.6, -60.4, 1.15), (48.2, -60.5, 1.05), (49.8, -60.6, 1.1), (46.0, -61.8, .9), (48.6, -61.9, .95)): u, v = es2uv(e, s); bush(u, v, Y(hcc(u, v)), r_, 1.35, "shrub")
GB = [(31.5, -59.75), (30.0, -59.85), (29.2, -60.55), (29.15, -61.5), (30.0, -62.6), (31.2, -63.5), (32.7, -64.45)]                                # 돌망태(철망에 담은 자갈)
for a, b in zip(GB[:-1], GB[1:]):
    n_ = max(1, int(math.dist(a, b) / .6)); pa, pb = np.array(es2uv(*a)), np.array(es2uv(*b)); yaw = math.atan2(-(pb - pa)[1], (pb - pa)[0]); L_ = math.dist(a, b)
    q = (pa + pb) / 2; W.box((q[0], hy(*a) - 1.3, q[1]), (L_ + .30, 1.3 + .42, .46), M("#cbcbc6", "gabion"), yaw=yaw, top=M("#cbcbc6", "gabion"))
_gbp = EP(*GB, (33.6, -63.9), (33.7, -59.9)).buffer(-.15); surface(W, _gbp, lambda u, v: Y(hcc(u, v)) + .24, lambda u, v: mix(C["lawn2"], C["soil2"], soft_t(u, v, .5)), step=.8); _gq = list(_gbp.exterior.coords)
for a, b in zip(_gq[:-1], _gq[1:]): W.quad(V3(a[0], hy(*uv2es(*a)) - .3, a[1]), V3(b[0], hy(*uv2es(*b)) - .3, b[1]), V3(b[0], Y(hcc(*b)) + .24, b[1]), V3(a[0], Y(hcc(*a)) + .24, a[1]), C["cope"])
for k in range(150):                                                           # 담 뒤로 빽빽한 관목(길 쪽은 낮고 뒤로 갈수록 높아요)
    x0, z0, x1, z1 = _gbp.bounds; u, v = R.u(x0, x1), R.u(z0, z1)
    if not _gbp.buffer(-.25).contains(Point(u, v)): continue
    E__, S__ = uv2es(u, v); bk_ = E__ > 31.5; bush(u, v, Y(hcc(u, v)) + .2, R.u(.42, .66) if bk_ else R.u(.16, .3), R.u(1.25, 1.75) if bk_ else R.u(.9, 1.5), ("hedge" if k % 3 else "shrub") if bk_ else R.pick(["grass", "shrub", "grass"]))
for e, s, h in ((30.9, -61.1, 4.15), (31.5, -62.3, 4.05)):                                                                                      # 큰 흰 데이지 조형물 둘(길 쪽을 봐요)
    u, v = es2uv(e, s); c = V3(u, Y(h), v); W.cyl((u, v), .045, .045, hy(e, s), Y(h), M("#39764f", "plain"), seg=8); ax, up = V3(DS[0], 0, DS[1]), V3(0, 1, 0); nrm = V3(-NE[0], 0, -NE[1])
    for k in range(13):
        a = 2 * math.pi * k / 13; d = ax * math.cos(a) + up * math.sin(a); t = -ax * math.sin(a) + up * math.cos(a); c2 = c + nrm * .06
        for s_ in (1, -1): Q = [c2 + d * .13, c2 + d * .36 + t * .10 * s_ + nrm * .05, c2 + d * .56 + nrm * .0]; DT.tri(*(Q if s_ > 0 else Q[::-1]), M("#e9eff2", "plain"))
    ellipsoid(DT, tuple(c + nrm * .07), (.13, .13, .13), 0.0, M("#b9c9dd", "plain"), n=12, k=8); GLOW["ball"].append(sp(*(c + nrm * .2)))
u, v = es2uv(30.1, -61.9); W.cyl((u, v), .035, .035, hy(30.1, -61.9), hy(30.1, -61.9) + 2.75, M("#8aa39a", "plain"), seg=8)
SF.box(W, 30.02, 30.06, hy(30, -62) + 2.1, hy(30, -62) + 2.75, -62.25, -61.55, M("#2a63b4", "plain")); SF.box(W, 30.02, 30.06, hy(30, -62) + 1.82, hy(30, -62) + 2.06, -62.25, -61.55, C["wpaint"])
letters("↑", LWF, -62.2, -61.6, hy(30, -62) + 2.12, hy(30, -62) + 2.74, 0.0, fg="#ffffff"); letters("일방통행", LWF, -62.23, -61.57, hy(30, -62) + 1.83, hy(30, -62) + 2.05, 0.0, fg="#26323c")
SF.box(W, 30.25, 30.31, hy(30.3, -60.6) + .35, hy(30.3, -60.6) + 1.15, -61.0, -60.1, C["black"]); sign("천주교 인천교구", SF.p(30.23, hy(30.3, -60.6) + .88, -60.55), YW, .82, .2, bg="#1c1d1f", fg="#d9d5ca", atlas=1)
for k in range(4): SF.box(DT, 30.235, 30.25, hy(30.3, -60.6) + .46 + .07 * k, hy(30.3, -60.6) + .475 + .07 * k, -60.95, -60.2 - .1 * (k % 2), M("#9a978e", "plain"))
_fl = [es2uv(e, s) for e, s in FENCE50]                                         # 골목 가장자리 짙은 밤색 난간
for a, b in zip(edge_run(_fl, 1.9)[:-1], edge_run(_fl, 1.9)[1:]):
    ya, yb = Y(hcc(*a)), Y(hcc(*b)); c_ = M("#3d302b", "plain"); W.beam((a[0], ya - .1, a[1]), (a[0], ya + 1.06, a[1]), .08, .08, c_)
    for hh, tk in ((.14, .04), (.80, .04), (.96, .055)): W.beam((a[0], ya + hh, a[1]), (b[0], yb + hh, b[1]), tk, tk, c_)
    for k in range(1, 12): t = k / 12; W.box((a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + .14, a[1] + (b[1] - a[1]) * t), (.018, .66, .018), c_)
a = _fl[-1]; W.beam((a[0], Y(hcc(*a)) - .1, a[1]), (a[0], Y(hcc(*a)) + 1.06, a[1]), .08, .08, M("#3d302b", "plain"))
# ── 승강기 앞 단의 북쪽 높은 벽: 바오로관까지 이어져요 ──
wall_run(W, [es2uv(41.6, -59.42), es2uv(52.0, -59.42)], flat(Y(1.9)), flat(Y(HU) - .02), C["panel"], seg=2.0); SF.box(W, 34.2, 52.0, Y(HU) - .04, Y(HU) + .05, -59.52, -59.2, C["cope"]); SF.box(W, 49.5, 52.6, Y(HU) - .5, Y(HU) - .02, -59.4, -54.5, C["panel"], top=C["slab2"])
SF.box(DT, 49.0, 49.55, Y(13.0), Y(15.4), -59.64, -59.56, C["steel"])
for k in range(9): SF.box(DT, 49.02, 49.53, Y(13.1) + .25 * k, Y(13.18) + .25 * k, -59.67, -59.64, C["steel2"])
SF.box(W, 38.2, 39.3, Y(2.6), Y(3.35), -59.75, -59.45, M("#8f9799", "plain")); SF.box(DT, 38.5, 39.0, Y(3.65), Y(4.0), -59.47, -59.44, C["wpaint"])
# ── 축대 위 하얀 사무동: 박공 벽, 붉은 지붕 덧채, 시멘트 벽돌 축대와 현수막 ──
WW, TL, EB = M("#ebebe7", "stucco"), M("#6a4a42", "tiles"), M("#9ca5ab", "ashlar")
u0, u1, v0, v1 = -41.3, -11.3, -61.1, -47.9; hE, hR = 15.7, 19.7; vm = (v0 + v1) / 2
for a, b in (((u0, v0), (u1, v0)), ((u1, v0), (u1, v1)), ((u1, v1), (u0, v1)), ((u0, v1), (u0, v0))): W.quad(V3(a[0], Y(2.2), a[1]), V3(b[0], Y(2.2), b[1]), V3(b[0], Y(hE), b[1]), V3(a[0], Y(hE), a[1]), WW)
for u in (u0, u1): W.tri(V3(u, Y(hE), v0), V3(u, Y(hR), vm), V3(u, Y(hE), v1), WW)
for vs, sg in ((v0, -1), (v1, 1)): DT.quad(V3(u0 - .55, Y(hE) - .33, vs + sg * .65), V3(u1 + .55, Y(hE) - .33, vs + sg * .65), V3(u1 + .55, Y(hR) + .12, vm), V3(u0 - .55, Y(hR) + .12, vm), TL); DT.quad(V3(u0 - .55, Y(hE) - .50, vs + sg * .65), V3(u1 + .55, Y(hE) - .50, vs + sg * .65), V3(u1 + .55, Y(hE) - .33, vs + sg * .65), V3(u0 - .55, Y(hE) - .33, vs + sg * .65), M("#51423d", "plain"))
for sg, vs in ((-1, v0), (1, v1)): W.beam((u0 - .55, Y(hE) - .42, vs + sg * .65), (u0 - .55, Y(hR) + .02, vm), .16, .16, M("#51423d", "plain"))
GF2 = Fr((u0, v0), (0.0, 1.0))                                                # 서쪽 박공 벽 틀: x = v 방향, z + = 서쪽
def w2(F, x0, x1, h0, h1, z=0.0): F.box(W, x0 - .07, x1 + .07, Y(h0) - .07, Y(h1) + .07, z, z + .05, M("#d8d8d3", "plain")); F.box(W, x0, x1, Y(h0), Y(h1), z + .05, z + .06, C["glassd"]); F.box(DT, (x0 + x1) / 2 - .025, (x0 + x1) / 2 + .025, Y(h0), Y(h1), z + .06, z + .075, C["white"])
for x0, x1, h0, h1 in ((6.1, 7.4, 13.9, 15.8), (6.1, 7.4, 11.5, 13.2), (6.5, 7.05, 17.4, 18.4), (9.6, 10.6, 13.9, 15.4), (9.6, 10.6, 11.5, 12.9)): w2(GF2, x0, x1, h0, h1)
GF2.box(W, 5.6, 13.2, Y(10.35), Y(10.55), .0, 1.2, C["cope"])
for u in np.arange(u0 + 2.2, u1 - 1.5, 3.1):
    for (F_, zz) in ((Fr((0.0, v1), (1.0, 0.0)), 0.0), (Fr((0.0, v0), (-1.0, 0.0)), 0.0)):
        for h0, h1 in ((13.7, 15.0), (10.7, 12.0)): x = u if F_.a[0] > 0 else -u - 1.3; w2(F_, x, x + 1.3, h0, h1)
_AX0, _AZ0, _AZ1 = -45.4, -59.3, -55.2                                          # 서쪽 낮은 덧채
box(W, _AX0, u0, Y(6.9), Y(11.15), _AZ0, _AZ1, WW)
DT.quad(V3(_AX0 - .5, Y(11.0), _AZ0 - .4), V3(u0, Y(11.75), _AZ0 - .4), V3(u0, Y(11.75), _AZ1 + .4), V3(_AX0 - .5, Y(11.0), _AZ1 + .4), M("#8a3a34", "tiles")); DT.quad(V3(_AX0 - .5, Y(10.85), _AZ0 - .4), V3(_AX0 - .5, Y(11.0), _AZ0 - .4), V3(_AX0 - .5, Y(11.0), _AZ1 + .4), V3(_AX0 - .5, Y(10.85), _AZ1 + .4), M("#5e2b28", "plain"))
DT.quad(V3(_AX0 - .5, Y(10.95), _AZ1 + .4), V3(u0, Y(10.95), _AZ1 + .4), V3(u0, Y(10.95), _AZ0 - .4), V3(_AX0 - .5, Y(10.95), _AZ0 - .4), M("#c9c3bb", "plain"))
GF3 = Fr((_AX0, _AZ0), (0.0, 1.0))
for x in (.45, 1.75, 3.05): w2(GF3, x, x + .7, 9.4, 10.15)
OWN = -59.0                                                                     # 축대: 앞마당 쪽 벽과 골목 쪽 벽
wall_run(W, [(-48.2, -53.1), (-48.2, OWN)], flat(Y(2.2)), flat(Y(7.05)), EB); _lw = [(-48.2, OWN)] + [(u, L50v(u) + 3.25) for u in (-45.0, -41.0, -36.0, -30.0, -24.0, -18.0, -11.0)]
wall_run(W, _lw, lambda u, v: y50(u, v) - .5, lambda u, v: max(Y(7.05), y50(u, v) + 2.4), EB, seg=2.0); coping(W, [(-48.2, -53.1), (-48.2, OWN)], flat(Y(7.05)), C["cope"], w=.3, h=.1, out=.0)
surface(W, Polygon([(-48.2, -53.1), (-48.2, OWN), (-41.0, L50v(-41.0) + 3.25), (-41.25, -53.1)]), flat(Y(7.03)), lambda u, v: C["conc"], step=3.0)
BF = Fr((-48.2, 0.0), (0.0, 1.0)); BF.box(W, -57.6, -53.2, Y(7.05), Y(7.62), .0, .14, M("#eef1f3", "plain")); letters("답동주교좌성당", BF, -57.0, -53.9, Y(7.1), Y(7.57), .15, fg="#2b4a86")
for (h0, h1, bg, t, fg) in ((5.75, 6.6, "#5f9a3f", "반갑습니다 어서 오세요", "#f7f4c8"), (4.85, 5.7, "#3f74c4", "답동 언덕 이야기 마당", "#ffffff")): BF.box(DT, -57.3, -53.5, Y(h0), Y(h1), .04, .06, M(bg, "plain")); letters(t, BF, -57.2, -53.6, Y(h0 + .1), Y(h1 - .1), .065, fg=fg)
for (u, v) in ((-50.5, -58.4), (-52.3, -57.9), (-54.0, -57.4)): y_ = Y(hcc(u, v)); W.cyl((u, v), .17, .05, y_, y_ + .62, M("#26292c", "plain"), seg=9); W.box((u, y_ - .02, v), (.36, .05, .36), C["black"])
# ── 어귀 북쪽 모퉁이의 흰 이층 가게 ──
_shop = BP["nwshop"]; SW = M("#eff1f1", "stucco"); _c = [es2uv(*p) for p in ((14.2, -63.4), (21.4, -66.1), (25.8, -69.6), (31.0, -73.9), (27.3, -79.4), (14.2, -79.4))]; _ht = [7.4, 7.2, 7.0, 6.0, 6.0, 7.4]
for k in range(6):
    a, b = _c[k], _c[(k + 1) % 6]; ha, hb = _ht[k], _ht[(k + 1) % 6]; W.quad(V3(a[0], Y(-1.4), a[1]), V3(b[0], Y(-1.4), b[1]), V3(b[0], Y(hb), b[1]), V3(a[0], Y(ha), a[1]), SW); n_ = np.array([b[1] - a[1], a[0] - b[0]]); n_ = n_ / np.linalg.norm(n_) * -.28 * (1 if Polygon(_c).exterior.is_ccw else -1)
    if k in (0, 1, 2): W.beam((a[0], Y(ha) + .06, a[1]), (b[0], Y(hb) + .06, b[1]), .34, .16, M("#50585c", "plain") if k < 2 else M("#c9793a", "plain"))
    else: W.beam((a[0], Y(ha) + .06, a[1]), (b[0], Y(hb) + .06, b[1]), .2, .2, M("#3b4045", "plain"))
for t in _tris(_shop): P_ = [V3(p[0], Y(7.2 - 1.2 * clamp01((uv2es(*p)[0] - 22) / 9.0)) + .02, p[1]) for p in t]; N_ = np.cross(P_[1] - P_[0], P_[2] - P_[0]); W.tri(*(P_ if N_[1] > 0 else P_[::-1]), C["conc2"])
_L = Fr(_c[2], np.array(_c[1]) - np.array(_c[2])); _La = math.dist(_c[1], _c[2]); _M = Fr(_c[3], np.array(_c[2]) - np.array(_c[3])); _Lb = math.dist(_c[2], _c[3])                # 골목 쪽 두 벽 틀(x = 동→서, z − = 골목 쪽)
def lw(F, x0, x1, h0, h1, fr="#eef0f0", bars=1):
    F.box(W, x0 - .07, x1 + .07, Y(h0) - .07, Y(h1) + .07, -.05, .0, M(fr, "plain")); F.box(W, x0, x1, Y(h0), Y(h1), -.06, -.05, C["glassd"])
    for k in range(1, bars + 1): x = x0 + (x1 - x0) * k / (bars + 1); F.box(DT, x - .03, x + .03, Y(h0), Y(h1), -.075, -.06, M(fr, "plain"))
lw(_L, 3.3, 5.1, 4.9, 6.1); lw(_L, .6, 2.2, 4.9, 6.0); lw(_L, 3.0, 5.2, 1.9, 3.1); _L.box(W, 2.8, 5.4, Y(3.15), Y(3.32), -.22, .0, M("#2f6b4a", "plain")); lw(_L, .4, 1.9, 2.2, 2.75)
lw(_M, 5.6, 6.1, 3.9, 5.6, "#e0b52e", 0); lw(_M, 4.4, 4.9, 2.6, 3.1, "#eef0f0", 0); _M.box(W, 1.2, 3.6, Y(2.1), Y(4.3), -.05, .0, M("#b9b4a6", "plain")); _M.box(W, 1.0, 3.8, Y(4.3), Y(4.72), -.45, .0, M("#4a4d4b", "plain"))
for k in range(13): _M.box(W, 1.25, 3.55, Y(2.15) + .165 * k, Y(2.15) + .165 * k + .15, -.075 - .015 * (k % 2), -.05, M({3: "#c98a3a", 4: "#c98a3a", 7: "#5f87ad", 9: "#b8463c"}.get(k, "#9a7a5c"), "plain"))
_sn = Fr(_M.uv(5.4, -.07), -_M.a); disc(DT, _sn, 1.25, Y(5.35), .0, .36, M("#e8b92f", "plain")); letters("수선", _sn, .95, 1.55, Y(5.2), Y(5.5), .01, fg="#4a3a20")
for x, h0, h1 in ((.2, 2.6, 5.8), (5.3, 2.2, 5.4)): W.cyl(tuple(_M.uv(x, -.07)), .04, .04, Y(h0), Y(h1), M("#dfe1df", "plain"), seg=6)
W.cyl(tuple(_L.uv(2.5, -.08)), .04, .04, Y(1.2), Y(5.2), M("#e6e8e7", "plain"), seg=6); _L.box(DT, 2.25, 2.55, Y(3.0), Y(3.4), -.14, .0, M("#d9dbd8", "plain"))
FS, FR_ = Fr(es2uv(14.2, -76.4), DS), Fr(es2uv(14.2, -63.4), np.array(es2uv(21.4, -66.1)) - np.array(es2uv(14.2, -63.4)))                       # 큰길 쪽 앞면(x → 남쪽, z + = 서쪽) · 골목 쪽 옆면(z − = 남쪽)
hs_ = lambda s: h_s(s); FS.box(W, 4.2, 12.9, Y(3.15), Y(4.35), .0, .16, M("#2a2f78", "plain")); letters("신포 페인트", FS, 6.6, 12.2, Y(3.35), Y(4.15), .17, fg="#f5f6fa")
for x0, x1 in ((4.5, 7.2), (7.4, 10.0), (10.2, 12.6)): FS.box(W, x0, x1, Y(.1), Y(3.05), .0, .05, M("#c9ccce", "plain")); FS.box(W, x0 + .08, x1 - .08, Y(.55), Y(2.95), .05, .06, C["glassd"]); WARM.append(sp(*FS.p((x0 + x1) / 2, Y(1.8), .5)))
for x0, x1 in ((5.4, 6.9), (8.8, 10.3), (11.2, 12.4)): w2(FS, x0, x1, 5.0, 6.35)
FR_.box(W, .25, 2.5, Y(3.15), Y(4.35), -.16, .0, M("#2a2f78", "plain")); _r = Fr(FR_.uv(2.5, -.17), -FR_.a); letters("페인트", _r, .2, 2.05, Y(3.4), Y(4.1), 0.0, fg="#f5f6fa")
for x0, x1, h0, h1 in ((3.6, 4.4, 4.7, 5.8), (5.6, 6.4, 4.7, 5.8)): FR_.box(W, x0 - .06, x1 + .06, Y(h0) - .06, Y(h1) + .06, -.05, .0, M("#d0d3d4", "plain")); FR_.box(W, x0, x1, Y(h0), Y(h1), -.06, -.05, C["glassd"])
FR_.box(W, 4.6, 5.5, Y(.9), Y(3.0), -.05, .0, M("#75685a", "plain"))
u, v = es2uv(12.4, -66.0); W.cyl((u, v), .03, .03, yside(u, v), yside(u, v) + 2.5, C["steel2"], seg=7)                                         # 붉은 파라솔
for k in range(12): a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12; W.tri(V3(u, yside(u, v) + 2.75, v), V3(u + 1.45 * math.cos(a1), yside(u, v) + 2.2, v + 1.45 * math.sin(a1)), V3(u + 1.45 * math.cos(a0), yside(u, v) + 2.2, v + 1.45 * math.sin(a0)), M("#d9604f", "plain"))
# ════════════════════════ 골목 북쪽의 오래된 집 줄 · 전봇대와 전깃줄 · 길바닥 글씨 · 우현로 서쪽 건물 ════════════════════════
def floor_letters(t, c, fw, w, h, hf, fg="#e9eae4"):
    """길바닥 글씨: c = 가운데, fw = 읽는 사람이 가는 쪽."""
    fw = np.array(fw, float) / math.hypot(*fw); rt = np.array([-fw[1], fw[0]]); q = []
    for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)): p = np.array(c) + rt * x * w + fw * y * h; q.append([round(float(p[0]), 3), round(float(hf(*p)) + .024, 3), round(float(p[1]), 3)])
    sign(t, tuple(np.mean(q, axis=0)), 0.0, w, h, bg="#6b6e70", fg=fg, atlas=1, road=q)
def lane_at(u, off=0.0):
    """골목 가운데선에서 off 만큼 옆(+ = 남쪽) 자리와 동쪽으로 가는 방향."""
    d = np.array([1.0, (L50v(u + .5) - L50v(u - .5))]); d = d / np.linalg.norm(d); return np.array([u, L50v(u)]) + np.array([-d[1], d[0]]) * off, d
for u, t, w in ((-59.9, "보호구역", 4.2), (-56.6, "어린이", 3.6), (-41.5, "보호구역", 4.2), (-38.2, "어린이", 3.6)): c, d = lane_at(u); floor_letters(t, c, d, w, 2.5, y50)
c30, d30 = lane_at(-63.6)                                                      # 30 동그라미
for k in range(28):
    a0, a1 = 2 * math.pi * k / 28, 2 * math.pi * (k + 1) / 28; P = lambda r, a: (lambda q: V3(q[0], y50(*q) + .018, q[1]))(c30 + r * np.array([math.cos(a), math.sin(a)])); W.quad(P(.92, a1), P(.92, a0), P(1.18, a0), P(1.18, a1), M("#b4483f", "plain")); W.tri(P(0, 0), P(.92, a1), P(.92, a0), C["lane"])
floor_letters("30", c30, d30, 1.35, 1.1, lambda u, v: y50(u, v) + .004, fg="#23262a")
def floor_arrow(c, fw, L=2.6):
    fw = np.array(fw, float) / math.hypot(*fw); rt = np.array([-fw[1], fw[0]]); p = lambda x, y: (lambda q: V3(q[0], y50(*q) + .02, q[1]))(np.array(c) + rt * x + fw * y)
    W.quad(p(-.09, -L / 2), p(.09, -L / 2), p(.09, L / 2 - .8), p(-.09, L / 2 - .8), C["lane"]); W.tri(p(-.34, L / 2 - .8), p(.34, L / 2 - .8), p(0, L / 2), C["lane"])
for u in (-67.2, -47.5): c, d = lane_at(u); floor_arrow(c, d)
for u, o in ((-64.6, 1.9), (-50.2, -1.6)):                                       # 맨홀
    c, _ = lane_at(u, o); [W.tri(V3(c[0], y50(*c) + .017, c[1]), V3(c[0] + .38 * math.cos(a + .45), y50(*c) + .015, c[1] + .38 * math.sin(a + .45)), V3(c[0] + .38 * math.cos(a), y50(*c) + .015, c[1] + .38 * math.sin(a)), M("#5c5f60", "plain")) for a in np.arange(0, 6.28, .449)]

def old_house(u0, u1, depth, h, wall, floors, trim=None, off=4.75, roof=None, cornice=.0):
    """골목을 보고 선 낡은 집 한 채. 틀 F: x = 서→동, z + = 골목 쪽. y 는 앞 바닥에서 잰 높이(G)."""
    a, b = lane_at(u0, -off)[0], lane_at(u1, -off)[0]; F = Fr(a, b - a); L = math.dist(a, b); g0, g1 = Y(hcc(*a)), Y(hcc(*b)); G = min(g0, g1); G2 = max(g0, g1)
    F.box(W, 0, L, G - 1.6, G + h, -depth, 0, wall, top=roof if roof is not None else C["conc2"])
    if cornice: F.box(W, -.05, L + .05, G + h - .85, G + h - .30, 0, cornice * .55, wall); F.box(W, -.12, L + .12, G + h - .30, G + h + .12, -.3, cornice, wall, top=C["conc2"])
    elif trim is not None: F.box(W, -.06, L + .06, G + h, G + h + .20, -depth - .06, .07, trim)
    return F, L, G2
def win(F, x0, x1, y0, y1, fr="#dfe1df", bars=1, z=0.0, gl=None):
    F.box(W, x0 - .06, x1 + .06, y0 - .06, y1 + .06, z, z + .045, M(fr, "plain")); F.box(W, x0, x1, y0, y1, z + .045, z + .055, gl or C["glassd"])
    for k in range(1, bars + 1): x = x0 + (x1 - x0) * k / (bars + 1); F.box(DT, x - .03, x + .03, y0, y1, z + .055, z + .072, M(fr, "plain"))
def shutter(F, x0, x1, y0, y1, base_="#a9adad", stripes=()):
    """셔터문: 가로 골 + 빛바랜 색 줄."""
    F.box(W, x0 - .08, x1 + .08, y1, y1 + .34, .0, .20, M("#7f8484", "plain")); n = max(6, int((y1 - y0) / .16)); s = dict(stripes)
    for k in range(n): ya, yb = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n; c = M(s.get(k, base_), "plain"); W.quad(F.p(x0, ya, .02), F.p(x1, ya, .02), F.p(x1, yb, .055), F.p(x0, yb, .055), shade(c, .04 * (k % 2)))
    for x in (x0 - .05, x1 + .05): F.box(W, x - .04, x + .04, y0, y1, .0, .08, M("#6d7272", "plain"))
def aircon(F, x, y, z=.0): F.box(W, x, x + .85, y, y + .62, z + .05, z + .42, M("#dddcd4", "plain")); r = Fr(F.uv(0, z + .425), F.a); disc(DT, r, x + .34, y + .31, .004, .24, M("#8f9290", "plain")); disc(DT, r, x + .34, y + .31, .008, .07, M("#cfcfc8", "plain"))
def pipe(F, x, y0, y1, c="#d4d6d3"): W.cyl(tuple(F.uv(x, .07)), .045, .045, y0, y1, M(c, "plain"), seg=7)
def wall_sign(F, t, x0, x1, y0, y1, bg, fg, z=.0, pad=.18): REAL_NAME.get(t, t) and (F.box(W, x0, x1, y0, y1, z, z + .14, M(bg, "plain")), letters(t, F, x0 + pad, x1 - pad, y0 + (y1 - y0) * .16, y1 - (y1 - y0) * .16, z + .146, fg=fg))
# 집 1: 잿빛 이층 설비 가게
F, L, G = old_house(-70.0, -62.5, 8.0, 6.7, M("#d6d5d0", "stucco"), 2, cornice=.5)
win(F, 1.9, 7.2, G + 4.0, G + 5.6, "#5b4c42", 3, gl=M("#39454c", "plain")); F.box(DT, 1.9, 7.2, G + 4.55, G + 4.62, .055, .075, M("#5b4c42", "plain")); win(F, .75, 1.35, G + 4.9, G + 5.5, "#8d8a84", 0)
wall_sign(F, "설비 · 수리 · 인테리어", 2.2, 7.35, G + 2.85, G + 3.72, "#f0f0ea", "#2f6f9c"); F.box(W, 2.2, 7.3, G + .1, G + 2.55, .0, .05, M("#7d6f62", "plain"))
for k in range(4): x = 2.3 + 1.25 * k; F.box(W, x, x + 1.12, G + .75, G + 2.45, .05, .06, M("#e6e7e3", "plain")); F.box(DT, x + .2, x + .92, G + 2.02, G + 2.2, .06, .066, M("#b8463c", "plain")); [F.box(DT, x + .18, x + .94 - .1 * (j % 3), G + 1.75 - .17 * j, G + 1.82 - .17 * j, .06, .066, M("#5d6468", "plain")) for j in range(5)]; F.box(W, x, x + 1.12, G + .1, G + .7, .05, .062, M("#8a765f", "plain"))
F.box(W, .25, 1.0, G + .75, G + 2.3, .0, .03, M("#eef0ec", "plain")); F.box(W, 1.0, 1.75, G + .75, G + 2.3, .0, .03, M("#e8d658", "plain")); [F.box(DT, a + .12, a + .63 - .08 * (j % 2), G + 2.0 - .2 * j, G + 2.08 - .2 * j, .03, .036, M("#3f4a54", "plain")) for a in (.25, 1.0) for j in range(6)]
aircon(F, 6.6, G + .02, .02); pipe(F, .1, G, G + 5.6); WARM.append(sp(*F.p(4.6, G + 1.7, .5)))
# 집 2: 어두운 벽돌 단층
F, L, G = old_house(-62.35, -59.7, 6.0, 3.9, M("#6d5a50", "brick"), 1, trim=M("#3c3633", "plain"))
shutter(F, .15, 1.65, G + .05, G + 2.1, "#c9c8c0", ((3, "#d58a4a"), (4, "#d58a4a"), (6, "#5f87ad"), (9, "#cf9d52"))); wall_sign(F, "세탁", .2, 1.6, G + 2.5, G + 2.95, "#d9a83a", "#3a2f25", pad=.3); F.box(W, 1.9, 2.6, G + .05, G + 2.05, .0, .05, M("#4a4d4c", "plain")); win(F, 1.95, 2.55, G + 1.1, G + 1.95, "#b9b7b0", 0, z=.05)
# 집 3: 위층이 흰 벽돌 타일인 이층 성물 가게
F, L, G = old_house(-59.6, -52.4, 8.5, 6.5, M("#c9c5bb", "tile"), 2, trim=M("#4f7f78", "plain"))
F.box(W, -.02, L + .02, G + 3.45, G + 3.95, .0, .07, M("#c7b07c", "ashlar")); wall_sign(F, "성물 · 초 · 묵주", .4, 7.1, G + 2.62, G + 3.45, "#d9d2b8", "#6d6a94"); win(F, .9, 2.9, G + 4.5, G + 5.75, "#3a322c", 1); win(F, 4.6, 6.6, G + 4.5, G + 5.75, "#3a322c", 1); F.box(DT, .8, 3.0, G + 4.4, G + 4.48, .0, .12, M("#a9a69d", "plain"))
shutter(F, .25, 3.35, G + .02, G + 2.25, "#8b9090", ((5, "#8d5a4d"), (6, "#8d5a4d"), (9, "#4f6675"))); shutter(F, 3.65, 6.75, G + .02, G + 2.25, "#8b9090", ((5, "#8d5a4d"), (6, "#c08a4a"), (9, "#4f6675"))); aircon(F, -.15, G + .02, .05); pipe(F, L - .1, G, G + 6.2)
F.box(W, -.16, -.02, G + 3.9, G + 6.3, .12, 1.25, M("#4c3f86", "plain")); _v = Fr(F.uv(-.17, 0.0), F.b); [letters(ch, _v, .34, 1.04, G + 5.55 - .72 * k, G + 6.18 - .72 * k, .0, fg="#f3efdf") for k, ch in enumerate("성물점")]                           # 돌출 간판(서쪽을 봐요)
F.box(W, -.02, L, G + 6.5, G + 6.75, -.2, .42, M("#50585a", "plain"))
# 집 4: 흰 담과 셔터, 담쟁이
F, L, G = old_house(-52.2, -45.2, 5.0, 2.9, M("#dcdad2", "stucco"), 1, trim=M("#c3c0b6", "plain"))
shutter(F, 1.6, 4.0, G + .05, G + 2.2, "#b6b9b8"); F.box(W, .3, 1.1, G + 1.2, G + 2.1, .0, .03, M("#8fb3b0", "plain")); F.box(W, 5.2, 6.1, G + .05, G + 2.1, .0, .05, M("#6f5a49", "plain"))
for k in range(16): q = F.uv(R.u(-.2, L), R.u(-1.6, .12)); bush(q[0], q[1], G + R.u(2.3, 2.95), R.u(.4, .75), R.u(.6, .9), R.pick(["shrub", "hedge", "shrub"]))
for x, z, h in ((1.4, -3.6, 5.2), (5.6, -3.2, 6.0)): q = F.uv(x, z); plant(q[0], q[1], G, h, "maple")
# 담장과 뜰의 나무
for (ua, ub, hh, cc) in ((-45.0, -39.2, 2.1, "#e1dfd8"), (-39.0, -33.6, 1.9, "#cfc9bd")):
    F, L, G = old_house(ua, ub, .22, hh, M(cc, "stucco"), 1, trim=C["cope"]); F.box(W, L * .55, L * .55 + 1.1, G + .05, G + 1.75, .0, .05, M("#54705f" if ua < -40 else "#7a4f42", "plain"))
    for x in np.arange(.8, L, 2.3): q = F.uv(x, -R.u(1.6, 3.2)); plant(q[0], q[1], G, R.u(4.6, 6.4), R.pick(["maple", "zelkova", "pine"]))
    for k in range(7): q = F.uv(R.u(0, L), -R.u(.4, 1.0)); bush(q[0], q[1], G + 1.5, R.u(.5, .8), .8, "shrub")
# 집 5·6: 벽돌 이층집과 흰 삼층집
F, L, G = old_house(-33.2, -24.4, 8.0, 6.4, M("#9a6350", "brick"), 2, trim=M("#d8d4c8", "plain")); [win(F, x, x + 1.5, G + h0, G + h0 + 1.3, "#d9dad6", 1) for x in (.9, 3.4, 6.2) for h0 in (1.1, 4.1)]; F.box(W, -.02, L + .02, G + 3.2, G + 3.45, .0, .08, M("#d8d4c8", "plain")); aircon(F, 5.1, G + 3.6, .05)
F, L, G = old_house(-24.0, -12.5, 9.5, 9.3, M("#e7e6e1", "stucco"), 3, trim=M("#8d9294", "plain")); [win(F, x, x + 1.7, G + h0, G + h0 + 1.35, "#8d9294", 1) for x in (.9, 3.8, 6.7, 9.4) for h0 in (1.2, 4.1, 7.0)]
# 뒤쪽 큰 건물 둘(창이 적은 옆벽)
for (u0, v0, w, d, h, col) in ((-79.5, -76.5, 13.0, 8.5, 12.6, "#dfe0dd"), (-47.0, -79.0, 14.0, 8.0, 9.5, "#b9bbb8")):
    F = Fr((u0, v0 + d), (1.0, -.10)); y_ = gnd(u0, v0); F.box(W, 0, w, y_ - 2, Y(2.5) + h, -d, 0, M(col, "stucco"), top=C["conc2"]); F.box(W, .0, .5, y_ - 2, Y(2.5) + h + .5, -.1, .06, M("#8b8274", "tile")); F.box(W, w * .3, w * .62, Y(2.5) + h, Y(2.5) + h + 2.2, -d * .7, -d * .2, M(col, "stucco"), top=C["conc2"])
    for k in range(int(h / 3.0)):
        for x in (w * .42, w * .78): win(F, x, x + .95, Y(2.5) + 1.6 + 2.95 * k, Y(2.5) + 2.5 + 2.95 * k, "#6e7274", 0)
# 전봇대 · 전깃줄
def util_pole(u, v, y, h=8.6, trans=False, col="#c5c8c7"):
    """전봇대: 쇠기둥, 완금과 애자, 변압기, 감긴 선. 줄을 맬 자리를 돌려줘요."""
    W.cyl((u, v), .15, .10, y - .1, y + h, M(col, "plain"), seg=10); W.cyl((u, v), .155, .155, y + .9, y + 1.5, M("#2c2f32", "plain"), seg=10); _, d = lane_at(u); n = np.array([-d[1], d[0]]); A = []
    for hh, w in ((h - .35, .95), (h - 1.15, .7)):
        a, b = np.array([u, v]) - n * w, np.array([u, v]) + n * w; W.beam((a[0], y + hh, a[1]), (b[0], y + hh, b[1]), .07, .07, C["steel2"])
        for t in (-1, 0, 1): q = np.array([u, v]) + n * w * .88 * t; W.cyl(tuple(q), .04, .03, y + hh + .03, y + hh + .20, C["wpaint"], seg=6); A.append(V3(q[0], y + hh + .2, q[1]))
    if trans: q = np.array([u, v]) + d * .42; W.cyl(tuple(q), .24, .24, y + h - 2.7, y + h - 1.75, M("#b9bdbc", "plain"), seg=12); W.box((u + d[0] * .16, y + h - 2.4, v + d[1] * .16), (.5, .1, .1), C["steel2"])
    q = np.array([u, v]) - d * .3; W.cyl(tuple(q), .07, .07, y + h - 3.6, y + h - 2.9, M("#25282b", "plain"), seg=8); return A
def cable(a, b, sag=.5, w=.028, n=7, col="#1f2225"):
    a, b = np.array(a, float), np.array(b, float); P = [a + (b - a) * k / n - V3(0, sag * 4 * (k / n) * (1 - k / n), 0) for k in range(n + 1)]
    for p, q in zip(P[:-1], P[1:]): DT.beam(tuple(p), tuple(q), w, w, M(col, "plain"))
PL = []
for u, o, t in ((-82.8, -3.45, False), (-69.6, -3.35, True), (-57.6, 3.35, False), (-44.5, -3.35, True), (-31.0, -3.35, False), (-16.0, -3.35, False)): c, _ = lane_at(u, o); PL.append(util_pole(c[0], c[1], Y(hcc(*c)) if u > -75 else yside(*c), 8.8 if t else 8.2, t))
for A, B in zip(PL[:-1], PL[1:]):
    for k in range(6): cable(A[k], B[k], .35 + .12 * (k % 3), .018 if k < 3 else .026)
for k, (x, y, z) in enumerate(((-62.6, 5.6, -61.9), (-59.4, 5.4, -62.9), (-72.5, 4.6, -59.4))): cable(PL[1][3 + k], V3(x, Y(2.5) + y, z), .25, .022)
cable(PL[2][3], V3(-46.2, Y(10.6), -59.5), .4, .024); cable(PL[2][4], V3(-57.4, Y(7.0), -51.5), .2, .024); cable(PL[0][3], V3(*(lambda q: (q[0], Y(8.3), q[1]))(es2uv(10.35, -50.6))), .6, .026)
def lantern_pole(u, v, y):
    """신포동 골목의 붉고 흰 꽃살 무늬 등: 네모 기둥 위에 흰 등 셋."""
    rd, wt = M("#9b2f3a", "plain"), M("#e9e2cf", "plain"); W.box((u, y - .05, v), (.34, .62, .34), wt); W.box((u, y + .57, v), (.30, 1.5, .30), rd); W.box((u, y + 2.07, v), (.17, 3.2, .17), rd)
    for k in range(3):
        for dx, dz in ((.152, 0), (-.152, 0), (0, .152), (0, -.152)): W.box((u + dx, y + .68 + .48 * k, v + dz), (.2 if dx == 0 else .012, .36, .2 if dz == 0 else .012), wt)
    for k in range(6):
        for dx, dz in ((.087, 0), (-.087, 0), (0, .087), (0, -.087)): W.box((u + dx, y + 2.2 + .5 * k, v + dz), (.1 if dx == 0 else .01, .32, .1 if dz == 0 else .01), wt)
    for dx, dz, hh in ((.42, .0, 5.0), (-.42, .0, 5.0), (0, 0, 5.35)): W.beam((u, y + 5.1, v), (u + dx, y + hh, v + dz), .05, .05, rd) if dx else None; W.cyl((u + dx, v + dz), .13, .17, y + hh, y + hh + .5, C["white"], seg=10); W.cyl((u + dx, v + dz), .20, .05, y + hh + .5, y + hh + .62, wt, seg=10); GLOW["lamp"].append(sp(u + dx, y + hh + .25, v + dz))
for u in (-67.9, -49.0, -36.5): c, _ = lane_at(u, -3.5); lantern_pole(c[0], c[1], Y(hcc(*c)))
for u in (-71.6, -55.2, -47.2):                                                # 낮은 쇠 울
    a, b = lane_at(u, -3.4)[0], lane_at(u + 1.5, -3.4)[0]; ya, yb = Y(hcc(*a)), Y(hcc(*b)); W.beam((a[0], ya - .05, a[1]), (a[0], ya + .8, a[1]), .06, .06, C["steel"]); W.beam((b[0], yb - .05, b[1]), (b[0], yb + .8, b[1]), .06, .06, C["steel"]); W.beam((a[0], ya + .8, a[1]), (b[0], yb + .8, b[1]), .06, .06, C["steel"])
def big_cone(u, v, y): W.box((u, y, v), (.46, .05, .46), C["black"]); [W.cyl((u, v), r0, r1, y + a, y + b, M(c, "plain"), seg=12) for r0, r1, a, b, c in ((.19, .14, .05, .30, "#d8483a"), (.14, .10, .30, .48, "#eceae4"), (.10, .05, .48, .78, "#d8483a"))]
for u, v in ((-51.2, -56.4),): big_cone(u, v, Y(hcc(u, v)))
for e, s in ((24.1, -67.2), (20.2, -64.6)): q = es2uv(e, s); big_cone(q[0], q[1], Y(hcc(*q)))
for x, z in ((2.6, 1.3), (5.3, 1.6)): _N = Fr(BLD["curia"][0], np.array(BLD["curia"][1], float) - np.array(BLD["curia"][0], float)); q = _N.uv(x, -z); W.box((q[0], Y(hcc(*q)) - .02, q[1]), (1.5, .04, .9), M("#33312f", "plain"), yaw=math.atan2(-_N.a[1], _N.a[0]))
# ── 우현로 서쪽: 길 건너 건물들과 시장 골목 문 ──
def west_front(s0, s1, h, dep, wall):
    """서쪽 건물 한 채. 틀 F: x = 남→북, z + = 길 쪽(동). y 는 보도 높이에서."""
    F = Fr(es2uv(-14.0, s1), -DS); y_ = yside(*es2uv(-13.8, (s0 + s1) / 2)); F.box(W, 0, s1 - s0, y_ - 2.5, y_ + h, -dep, 0, wall, top=C["conc2"]); return F, s1 - s0, y_
# 짙은 돌판 사층(병원·약국)
F, L, G = west_front(-33.6, -18.6, 13.6, 13.0, M("#857d78", "panel")); F.box(W, -.1, L + .1, G + 13.6, G + 13.95, -13.1, .12, M("#c9c5be", "plain"))
F.box(W, 1.6, 9.2, G + 4.6, G + 6.9, .0, .05, C["glassd"]); F.box(W, 1.6, 9.2, G + 7.6, G + 9.6, .0, .05, M("#8fa4a6", "plain")); F.box(W, 5.0, 9.2, G + 10.5, G + 12.2, .0, .05, C["glassd"]); F.box(W, 1.2, 9.6, G + 9.7, G + 10.35, .0, .55, M("#4a4643", "plain")); wall_sign(F, "가정의학과 의원", 1.9, 9.0, G + 9.72, G + 10.3, "#33383c", "#e9eef0", z=.55)
for k in range(6): x = 1.6 + 7.6 * k / 5; F.box(DT, x - .035, x + .035, G + 4.6, G + 9.6, .05, .08, M("#2e3032", "plain"))
F.box(W, 1.4, 9.4, G + 6.95, G + 7.55, .0, .12, M("#2b2d2f", "plain")); letters("소아과 · 내과 · 치과", F, 2.2, 8.6, G + 7.05, G + 7.45, .126, fg="#eceeea"); F.box(W, 10.4, 13.2, G + 4.2, G + 12.3, .0, .20, M("#3d3a39", "plain"))
for k, ch in enumerate("다본안과"): letters(ch, F, 11.1, 12.5, G + 10.75 - 1.45 * k, G + 12.05 - 1.45 * k, .206, fg="#f2f2ef")
letters("우현 메디컬", F, 2.2, 8.4, G + 12.4, G + 13.3, .012, fg="#e6e7e4"); wall_sign(F, "동네 약국", 5.0, 9.9, G + 3.0, G + 4.1, "#2b3f9c", "#f5f6f8", pad=.9); wall_sign(F, "안경점", .3, 4.8, G + 3.0, G + 4.1, "#2d2f31", "#f0f0ec", pad=1.2); wall_sign(F, "맑은 안과 의원", 10.1, 14.7, G + 3.0, G + 4.1, "#2b3f9c", "#f5f6f8")
for a, b in ((.4, 4.6), (5.1, 9.7), (10.2, 14.6)): F.box(W, a, b, G + .05, G + 2.95, .0, .05, M("#b9c0c2", "plain")); F.box(W, a + .08, b - .08, G + .45, G + 2.85, .05, .06, C["glassd"]); WARM.append(sp(*F.p((a + b) / 2, G + 1.7, .5))); [F.box(DT, x - .03, x + .03, G + .45, G + 2.85, .06, .08, M("#b9c0c2", "plain")) for x in np.linspace(a, b, 4)[1:-1]]
for x in (11.0, 12.1, 13.2): win(F, x - .28, x + .28, G + 12.45, G + 13.25, "#8f8d8a", 0)
# 낮은 붉은 벽돌 이층
F, L, G = west_front(-41.0, -33.7, 7.0, 10.0, M("#834a3e", "brick")); F.box(W, -.02, L + .02, G + 7.0, G + 7.2, -10.0, .06, M("#5d4038", "plain"))
for x in (.5, 2.9, 5.0): win(F, x, x + 1.6, G + 4.5, G + 5.7, "#d8d9d5", 1)
for x in (2.1, 4.5): aircon(F, x, G + 4.15, .05)
wall_sign(F, "바느질 한복", .3, L - .3, G + 3.0, G + 4.05, "#eceee9", "#46606a", pad=1.4)
W.quad(F.p(.3, G + 2.95, .1), F.p(L - .3, G + 2.95, .1), F.p(L - .3, G + 2.5, 1.2), F.p(.3, G + 2.5, 1.2), M("#5fb0b4", "plain")); F.box(W, .3, L - .3, G + .05, G + 2.9, .0, .05, M("#b9c0c2", "plain")); F.box(W, .4, L - .4, G + .45, G + 2.8, .05, .06, C["glassd"]); WARM.append(sp(*F.p(L / 2, G + 1.7, .5)))
# 시장 골목 들머리: 검은 문 간판과 색동 파라솔
F = Fr(es2uv(-14.0, -41.2), -DS); G = yside(*es2uv(-13.8, -45)); L = 7.4
for x in (.25, L - .25): F.box(W, x - .22, x + .22, G - .2, G + 7.6, -.5, -.06, M("#3c3936", "plain"))
F.box(W, .0, L, G + 4.9, G + 7.5, -.55, .1, M("#2e2b29", "plain")); F.box(W, .2, L - .2, G + 7.5, G + 7.75, -.6, .16, M("#6b4a35", "plain")); letters("신포국제시장", F, .6, L - .6, G + 5.75, G + 6.95, .106, fg="#f4f1e8"); letters("SINPO MARKET", F, 1.7, L - 1.7, G + 5.15, G + 5.6, .106, fg="#d9b36a"); F.box(W, .4, L - .4, G + 4.2, G + 4.8, -.1, .06, M("#3f7fc6", "plain")); letters("어서 오세요", F, 2.2, L - 2.2, G + 4.28, G + 4.72, .066, fg="#f5f7fa")
for s, e, c1, c2 in ((-39.0, -12.7, "#d8483a", "#f1ede2"), (-50.7, -12.6, "#e0a62e", "#3f7cc0"), (-53.6, -12.9, "#2f8a5a", "#f1ede2")):
    u, v = es2uv(e, s); y_ = yside(u, v); W.cyl((u, v), .03, .03, y_, y_ + 2.45, C["steel2"], seg=6); W.box((u + .3, y_, v + .2), (1.5, .75, .9), M("#8d7a66", "plain"), yaw=yaw_f(*DS), top=M("#d9c7a0", "plain"))
    for k in range(12): a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12; W.tri(V3(u, y_ + 2.75, v), V3(u + 1.35 * math.cos(a1), y_ + 2.25, v + 1.35 * math.sin(a1)), V3(u + 1.35 * math.cos(a0), y_ + 2.25, v + 1.35 * math.sin(a0)), M(c1 if k % 2 else c2, "plain"))
    for k in range(9): DT.box((u + .3 + R.u(-.55, .55), y_ + .75, v + .2 + R.u(-.3, .3)), (.16, .12, .16), M(R.pick(["#c9432f", "#e0a13a", "#7fa648", "#d9d2bd"]), "plain"))
# (시장 골목 안쪽은 make_town.py 의 신포국제시장 아케이드로 이어져요)
# 세로 나무살 사층
F, L, G = west_front(-58.0, -48.7, 13.4, 11.0, M("#5c5450", "rib")); F.box(W, -.06, L + .06, G + 13.4, G + 13.7, -11.0, .08, M("#2e2a28", "plain"))
for h0 in (5.2, 7.7, 10.6):
    for x in (.9, 3.9, 6.9): win(F, x, x + 1.35, G + h0, G + h0 + 1.45, "#eceeec", 1)
F.box(W, -.05, L + .05, G + 3.0, G + 4.3, .0, .5, M("#26344f", "plain")); letters("신포 빵집", F, 2.4, 6.9, G + 3.3, G + 4.0, .506, fg="#e9d9b0"); F.box(W, .3, L - .3, G + .05, G + 2.95, .0, .05, M("#8a7358", "plain")); F.box(W, .4, L - .4, G + .4, G + 2.85, .05, .06, M("#c9a86a", "plain"))
for x in np.linspace(.4, L - .4, 6): F.box(DT, x - .03, x + .03, G + .4, G + 2.85, .06, .09, M("#4a3a2c", "plain"))
for x in (2.0, 4.6, 7.2): WARM.append(sp(*F.p(x, G + 1.7, .6)))
wall_sign(F, "카페 우현", 5.2, 9.0, G + 9.5, G + 10.25, "#a9825a", "#f4efe4")
# 남쪽: 아치 창 흰 집, 벽돌 복덕방
F, L, G = west_front(-18.4, -10.4, 4.9, 9.0, M("#e4e3de", "stucco")); F.box(W, -.08, L + .08, G + 4.9, G + 5.25, -9.0, .12, M("#b9bab6", "plain"))
for x in (1.4, 4.0, 6.5):
    q = [(x + .75 * math.cos(math.pi * k / 10), G + 3.15 + .75 * math.sin(math.pi * k / 10)) for k in range(11)]
    for p0, p1 in zip(q[:-1], q[1:]): W.tri(F.p(x, G + 3.15, .03), F.p(p0[0], p0[1], .03), F.p(p1[0], p1[1], .03), C["glassd"])
    F.box(W, x - .75, x + .75, G + 2.75, G + 3.15, .0, .03, C["glassd"]); F.box(DT, x - .82, x + .82, G + 2.68, G + 2.76, .0, .1, M("#c9cac5", "plain"))
wall_sign(F, "전집 · 백반", 4.9, L - .1, G + 1.9, G + 2.6, "#b23a34", "#f7f2e6"); F.box(W, .3, 4.5, G + .05, G + 2.4, .0, .05, M("#b9c0c2", "plain")); F.box(W, .4, 4.4, G + .4, G + 2.3, .05, .06, C["glassd"]); WARM.append(sp(*F.p(2.5, G + 1.5, .5)))
F, L, G = west_front(-10.2, -1.9, 6.4, 9.0, M("#7d5448", "brick")); wall_sign(F, "우현 공인중개사", .2, L - .2, G + 2.9, G + 4.2, "#2f3138", "#f0c65a", pad=.8)
for x in (.7, 3.2, 5.8): win(F, x, x + 1.7, G + 4.6, G + 5.8, "#d8d9d5", 1)
F.box(W, .3, L - .3, G + .05, G + 2.8, .0, .05, M("#c9ccce", "plain")); [F.box(W, a, a + 2.4, G + .4, G + 2.7, .05, .06, C["glassd"]) for a in (.4, 2.95, 5.5)]; WARM.append(sp(*F.p(4.0, G + 1.6, .5)))
# 가로등에서 언덕으로 넘어가는 전깃줄 하나
cable(V3(*(lambda q: (q[0], yside(*q) + 7.6, q[1]))(es2uv(10.35, -40.2))), V3(*(lambda q: (q[0], Y(19.5), q[1]))(es2uv(40.0, 28.0))), 1.4, .03, n=14)


# ════════════════════════ 위 광장의 조형물 ════════════════════════
YP3 = Y(16.3)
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


def station_pier(k, u, v, sd_=1):
    """벽돌 기둥 + 둥근 아치 감실 + 청동 부조 + 번호판 (sd_ = 1 이면 북쪽 길을, -1 이면 남쪽 길을 봐요). 앞 = −z."""
    F = Fr((u, v), (float(sd_), 0.0)); y0 = YP3; br = jitc(DC.COL["brick"], .06); g = C["gran"]
    HW, NW, D = .56, .36, .34                                                 # 기둥 반폭 · 감실 반폭 · 기둥 반깊이
    yb, ys, yt = y0 + .78, y0 + 1.44, y0 + 2.26                               # 감실 바닥 · 아치 시작 · 기둥 머리
    F.box(W, -HW - .1, HW + .1, y0 - .3, y0 + .26, -D - .08, D + .08, C["gran2"], top=g)
    for x0, x1 in ((-HW, -NW), (NW, HW)): F.box(W, x0, x1, y0 + .26, yt, -D, D, br)
    F.box(W, -NW, NW, y0 + .26, yb, -D, D, br)
    F.box(W, -NW, NW, ys + NW + .02, yt, -D, D, br)
    F.box(W, -NW, NW, yb, ys + NW + .02, -.05, D, C["marble2"])     # 감실 안벽(밝은 돌)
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
    bz, bc, bc2 = -.08, M("#4a3a27", "plain"), M("#d6b06a", "plain")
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
    sign(f"제{k}처", F.p(0, y0 + .52, -D - .025), math.pi if sd_ > 0 else 0.0, .56, .2, bg="#3b3226", fg="#ecd59a", atlas=1)
    GLOW["ball"].append(sp(*F.p(0, ys + NW - .06, -.2)[[0, 1, 2]]))                                  # 밤: 감실 위 작은 불빛


for k in range(14):                                                          # 십자가의 길 14처: 길 양쪽에 일곱씩 마주 봐요
    if k < 7: station_pier(k + 1, -56.0 + 6.0 * k, 12.6, 1)
    else: station_pier(k + 1, -20.0 - 6.0 * (k - 7), 7.0, -1)
for k in range(6):                                                           # 사이사이 짙은 회색 네모 기둥 등
    for v in (6.7, 12.9):
        u = -53.0 + 6.0 * k; box(W, u - .14, u + .14, YP3, YP3 + 2.25, v - .14, v + .14, C["iron"]); sd = 1 if v < 9 else -1
        box(DT, u - .10, u + .10, YP3 + 1.55, YP3 + 2.1, v + sd * .141, v + sd * .155, C["led"]); GLOW["ball"].append(sp(u, YP3 + 1.85, v + sd * .25))
sign("십자가의 길", (-58.6, YP3 + .92, 9.7), -math.pi / 2, 1.1, .34, bg="#3b3226", fg="#ecd59a"); box(W, -58.58, -58.48, YP3, YP3 + 1.12, 9.1, 10.3, C["iron"])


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


# 성당 앞 화단: 북쪽 성 바오로(주보성인) · 남쪽 성모, 다듬은 큰 소나무, 둥근 철쭉
for (bv, who, nm) in ((-12.4, "paul", "성 바오로"), (12.4, "mary", "성모 마리아")):
    bu = -6.2; yt_ = pedestal(bu, bv, Y(hbed(bu, bv)), nm, math.pi); saint(W, bu, yt_, bv, math.pi, who, h=1.85 if who == "mary" else 1.95)
hb_ = lambda u: Y(hbed(u, 0)) + .02
plant(-4.4, -10.4, hb_(-4.4), 5.6, "pine"); plant(-4.2, -15.4, hb_(-4.2), 4.4, "pine"); plant(-4.3, 15.2, hb_(-4.3), 5.0, "pine"); plant(-3.8, 10.2, hb_(-3.8), 3.6, "pine")
for sg in (-1, 1):
    for pu in np.arange(-7.7, -2.6, .78):
        for pv in np.arange(8.75, 17.1, .82):
            if math.hypot(pu + 6.2, pv - 12.4) < 1.25 or R.chance(.18): continue
            bush(pu + R.u(-.12, .12), sg * (pv + R.u(-.12, .12)), hb_(pu) - .04, R.u(.36, .5), R.u(.8, 1.0), "azalea" if (sg > 0 and R.chance(.75)) or R.chance(.25) else "shrub")
# 성당 앞 단 끝: 벽돌 기둥에 흰 갓을 얹은 낮은 울타리(탑 양옆)
def brick_fence(pts, y):
    for a, b in zip(pts[:-1], pts[1:]): iron_fence(W, [a, b], flat(y), h=.95)
    for u, v in pts: box(W, u - .24, u + .24, y - .2, y + 1.2, v - .24, v + .24, DC.COL["brick"]); box(W, u - .31, u + .31, y + 1.2, y + 1.34, v - .31, v + .31, C["cope"], top=C["white"])
brick_fence([(-2.0, -8.75), (-2.0, -11.2)], 0.0); brick_fence([(-2.0, 8.75), (-2.0, 12.9), (-2.0, 17.1)], 0.0)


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


_hm = Y(h1s(-25.0)) + .06; mF = Fr(es2uv(31.7, -25.0), NE)                     # 민주화운동 기념비: 첫 단 잔디 가장자리, 길 쪽을 봐요
mF.box(W, -.75, .75, _hm - .3, _hm + .12, -1.25, 1.25, C["gran2"], top=C["gran"]); mF.box(W, -.42, .42, _hm + .12, _hm + .3, -.95, .95, C["gran"])
split_stone(W, mF, -.2, .2, _hm + .3, _hm + 2.35, -.72, .72, M("#b9b7af", "stone"), M("#cfccc3", "stone"), R)
mF.box(DT, -.235, -.2, _hm + .95, _hm + 1.75, -.48, .48, C["bronze"])
sign("민주화운동 기념비", mF.p(-.24, _hm + 1.45, 0), YW, .86, .34, bg="#4a3b28", fg="#ecd59a", s="1970~80년대 · 답동성당")
sign("인천 답동성당", (-12.6, YP3 + 1.25, -12.4), -math.pi / 2, 1.5, .9, bg="#2f3a46", fg="#f2efe8", s="사적 · 1897년 짓고 1937년 지금 모습으로"); box(W, -12.55, -12.45, YP3, YP3 + .8, -13.1, -11.7, C["iron"])
# 잔디 위 데이지 모양 등 조형물, 잔디 북쪽 가장자리의 작은 네모 등
def daisy(u, v, y, h, r):
    W.cyl((u, v), .022, .018, y, y + h, M("#4f7a46", "plain"), seg=6); n = 14; tl = .35
    for k in range(n):
        a = 2 * math.pi * k / n; d = np.array([math.cos(a), tl * math.cos(a), math.sin(a)]); e = np.array([-math.sin(a), -tl * math.sin(a), math.cos(a)]); c = V3(u, y + h, v)
        P = [c + d * r * .22 - e * r * .07, c + d * r * .75 - e * r * .15, c + d * r + V3(0, -.02, 0), c + d * r * .75 + e * r * .15, c + d * r * .22 + e * r * .07]; flat_(DT, P, C["white"])
    ellipsoid(DT, (u, y + h + .02, v), (r * .26, r * .14, r * .26), 0.0, M("#e8b83a", "plain"), n=10, k=5); GLOW["ball"].append(sp(u, y + h + .05, v))
def flat_(m, P, col):
    for k in range(1, len(P) - 1): m.tri(P[0], P[k], P[k + 1], col); m.tri(P[0], P[k + 1], P[k], col)
for k in range(11): daisy(-50.0 + 3.1 * k + R.u(-.5, .5), -4.6 + R.u(-.5, .9), YP3 + .06, R.u(.6, 1.15), R.u(.28, .42))
for u in np.arange(-52.0, -15.0, 3.4):
    box(W, u - .14, u + .14, YP3, YP3 + .42, -6.50, -6.22, C["iron"]); box(DT, u - .145, u + .145, YP3 + .20, YP3 + .33, -6.505, -6.215, C["led"]); GLOW["ball"].append(sp(u, YP3 + .3, -6.36))
# 성당 뒤 높은 마당: 담쟁이덩굴이 덮은 오래된 돌 담장 (u = 63.4)
for v0 in np.arange(-11.5, 6.4, 1.0):
    v1 = min(v0 + 1.0, 6.4); box(W, 63.4, 64.0, YU - .3, YU + 3.1 + .08 * math.sin(v0 * 1.7), v0, v1, jitc(C["rubble"], .08), top=C["gran2"])
IVY = [H("#3f6a34"), H("#5c8a3a"), H("#2f5a2c")]
for v0 in np.arange(-11.3, 6.2, .5):                                          # 담쟁이: 줄기 따라 잎 뭉치
    if R.chance(.15): continue
    top = YU + 3.15; bot = YU + R.u(.1, 1.6); vv = v0 + R.u(-.2, .2)
    for t_ in np.linspace(0, 1, 15):
        if R.chance(t_ * .5): continue
        ellipsoid(DT, (63.33 - R.u(0, .05), top - t_ * (top - bot) + R.u(-.1, .1), vv + .25 * math.sin(t_ * 5 + v0) + R.u(-.22, .22)), (.06, R.u(.11, .19), R.u(.12, .2)), 0.0, mix(IVY[0], IVY[1], R.u(0, 1)), n=6, k=4)
for v0 in np.arange(-11.0, 6.0, .4): ellipsoid(DT, (63.62, YU + 3.17, v0 + R.u(-.15, .15)), (.32, .16, .26), 0.0, mix(IVY[2], IVY[1], R.u(0, 1)), n=6, k=4)
sign("옛 담장", (62.9, YU + .9, 5.2), -math.pi / 2, .7, .3, bg="#3b3226", fg="#e6cf94", atlas=1)
# 성당 북쪽 좁은 길의 에어컨 실외기, 남쪽 벽 아래 화단
for u in (9.4, 10.6, 18.2, 19.4, 27.6):
    box(W, u, u + .95, .12, 1.45, -8.95, -8.55, C["panel2"], top=C["steel"]); box(DT, u + .08, u + .87, .25, 1.3, -8.965, -8.95, C["dk"]); box(W, u + .05, u + .9, 0, .12, -8.9, -8.6, C["iron"])
    DC.tube(DT, [V3(u + .12, 1.2, -8.56), V3(u + .12, 2.3, -8.35), V3(u + .12, 2.3, -7.7)], .035, C["white"], 5)
for u in np.arange(3.0, 34.0, .95):
    if R.chance(.8): bush(u, 8.75 + R.u(-.08, .08), 0.0, R.u(.34, .46), .85, R.pick(["azalea", "shrub", "shrub", "bed"]))
for u in np.arange(13.0, 35.0, 1.0):
    if R.chance(.7) and not 17.9 < u < 20.6 and not 27.2 < u < 28.9: bush(u, -8.75, 0.0, R.u(.3, .42), .9, "shrub")

# ════════════════════════ 등 ════════════════════════
def post_lamp(u, v, y, h=4.2, col=None):
    """광장 가로등: 아래는 검고 위는 붉은 갈색인 가는 둥근 기둥 + 검은 깔때기 목 + 흐린 유리 고깔 + 납작한 원판. col 을 주면 온통 그 색(위 광장의 숯빛 등)."""
    dk = C["iron"] if col is None else col; col = C["corten"] if col is None else col; yb = y + min(1.0, h * .2)
    W.cyl((u, v), .14, .14, y, y + .04, C["iron"], seg=12); W.cyl((u, v), .072, .070, y + .04, yb, dk, seg=12); W.cyl((u, v), .070, .066, yb, y + h - .66, col, seg=12)
    W.cyl((u, v), .062, .098, y + h - .66, y + h - .40, C["iron"], seg=12); W.cyl((u, v), .098, .05, y + h - .40, y + h - .34, C["iron"], seg=12); W.cyl((u, v), .045, .035, y + h - .34, y + h - .16, C["white"], seg=10, cap=False)
    W.cyl((u, v), .04, .20, y + h - .16, y + h - .05, C["white"], seg=18, cap=False); W.cyl((u, v), .255, .25, y + h - .05, y + h - .015, C["white"], seg=20); W.cyl((u, v), .25, .10, y + h - .015, y + h + .02, C["steel"], seg=20)
    GLOW["lamp"].append(sp(u, y + h - .18, v))
CHAR = M("#4b4a4c", "plain")
def globe_lamp(u, v, y, h=2.6):
    W.cyl((u, v), .09, .06, y, y + .3, C["iron"], seg=10); W.cyl((u, v), .04, .035, y + .3, y + h, C["iron"], seg=8); W.cyl((u, v), .09, .07, y + h, y + h + .06, C["iron"], seg=10)
    sphere(DT, u, y + h + .22, v, .19, C["white"], seg=12, rings=8); GLOW["lamp"].append(sp(u, y + h + .22, v))
def low_bollard(u, v, y, h=.62):
    W.cyl((u, v), .075, .075, y, y + h, C["iron"], seg=9); W.cyl((u, v), .078, .078, y + h - .2, y + h - .08, C["led"], seg=9, cap=False); GLOW["ball"].append(sp(u, y + h - .12, v))
def tall_pole(u, v, y, h=8.0):
    """위 광장의 높고 가는 검은 기둥 등: 위쪽 옆면에 작은 조명 세 개."""
    W.cyl((u, v), .11, .06, y, y + h, C["iron"], seg=10)
    for k in range(3): a = 2.1 * k; W.cyl((u + .16 * math.cos(a), v + .16 * math.sin(a)), .07, .07, y + h - .9 - .32 * k, y + h - .62 - .32 * k, C["iron"], seg=8); GLOW["lamp"].append(sp(u + .3 * math.cos(a), y + h - .95 - .32 * k, v + .3 * math.sin(a)))
def street_lamp(e, s, side, drum=False):
    """우현로 가로등: 아래는 남빛, 위는 푸른 잿빛 기둥, 길 위로 휜 팔과 보도 쪽 작은 등."""
    u, v = es2uv(e, s); y = yside(u, v); nv, bl = M("#27406a", "plain"), M("#7f9fb0", "plain"); q = lambda de, h, ds=0.0: tuple(SF.p(e + side * de, y + h, s + ds))
    W.cyl((u, v), .15, .15, y, y + .1, C["steel2"], seg=10); W.cyl((u, v), .105, .10, y + .08, y + 2.7, nv, seg=10); W.cyl((u, v), .085, .06, y + 2.7, y + 8.0, bl, seg=10); W.cyl((u, v), .11, .11, y + 2.66, y + 2.76, bl, seg=10)
    pts = [(0, 7.9), (-.15, 8.5), (-.6, 8.85), (-1.5, 9.1), (-2.6, 9.3)]
    for a, b in zip(pts[:-1], pts[1:]): W.beam(q(*a), q(*b), .07, .07, bl)
    b = q(-2.95, 9.28); SF.box(W, e - side * 3.3 - (0 if side > 0 else 0), e - side * 2.55, y + 9.2, y + 9.33, s - .14, s + .14, bl) if side > 0 else SF.box(W, e + 2.55, e + 3.3, y + 9.2, y + 9.33, s - .14, s + .14, bl); GLOW["lamp"].append(sp(b[0], b[1] - .2, b[2]))
    for a, c in (((0, 4.4), (.35, 4.95)), ((.35, 4.95), (.8, 4.98))): W.beam(q(*a), q(*c), .04, .04, bl)
    p = q(.8, 4.6); W.cyl((p[0], p[2]), .05, .22, p[1] + .22, p[1] + .32, bl, seg=12); sphere(DT, p[0], p[1] + .08, p[2], .2, C["white"], seg=12, rings=8); GLOW["lamp"].append(sp(p[0], p[1], p[2]))
    if drum:
        for k, ch in enumerate("신포동"):                                      # 매달린 글자 통
            c = q(.45, 6.75 - .42 * k); W.cyl((c[0], c[2]), .17, .17, c[1], c[1] + .36, C["wpaint"], seg=14)
            for yw in (YW, YW + math.pi): sign(ch, (c[0] + .18 * math.sin(yw), c[1] + .18, c[2] + .18 * math.cos(yw)), yw, .26, .30, bg="#e4e5e2", fg="#2b3f6c", atlas=1)
        for h in (7.2, 5.85): W.beam(q(0, h), q(.45, h), .035, .035, bl)
        SF.box(W, e - .02, e + .02, y + 7.35, y + 8.15, s + .12, s + 1.5, M("#2c4f97", "plain")); letters("인천 중구", Fr(es2uv(e - .025, 0.0), DS), s + .2, s + 1.42, y + 7.5, y + 8.0, .0, fg="#ffffff")
        c = q(-.02, 3.25); r_ = Fr(es2uv(e - .115, 0.0), DS); disc(DT, r_, s, y + 3.3, .012, .34, M("#c23b35", "plain")); disc(DT, r_, s, y + 3.3, .018, .27, M("#2f55a8", "plain")); r_.box(DT, s - .26, s + .26, y + 2.35, y + 2.86, .0, .015, C["wpaint"]); letters("주정차금지", r_, s - .24, s + .24, y + 2.52, y + 2.72, .02, fg="#2d4a96")
for s_ in (-88, -66, -38.4, -1.5, 22): street_lamp(10.35, s_, 1, drum=s_ in (-38.4, -1.5))
for s_ in (-83.4, -61.8, -35.5, -11.5, 9.1, 30.7): street_lamp(-10.9, s_, -1)
L_at = lambda e, s, **k: (lambda q: post_lamp(*q, zone_at(*q) if zone_at(*q) is not None else natural(*q), **k))(es2uv(e, s))
for e_, s_ in ((15.95, -47.3), (15.62, -37.06), (15.62, -29.5), (15.6, -22.75), (15.5, -16.95), (15.1, -8.95)): post_lamp(*es2uv(e_, s_), yside(*es2uv(e_, s_)))                                  # 보도 안쪽을 따라 선 등
for e_, s_ in ((32.75, -58.5), (32.75, -54.3), (37.3, -49.6), (21.45, -19.6), (27.0, -46.6), (29.95, -41.5), (29.95, -36.0), (29.95, -28.0), (30.0, -15.0), (29.9, -6.5), (37.1, -19.8), (47.25, -44.0), (47.25, -34.0), (47.25, -24.5), (28.9, 4.0)): L_at(e_, s_, **({"col": CHAR} if e_ > 45 else {}))
for u, v in ((-76.2, -6.1), (-65.8, -6.1), (-76.2, 1.7), (-65.8, 1.7), (-58.2, 1.4), (-58.2, -22.5), (-58.0, -32.0), (-36.0, -22.0), (-15.0, -22.0), (-36.0, -32.2), (-11.0, -30.0), (-11.0, 13.6)): post_lamp(u, v, zone_at(u, v), col=CHAR if u > -62 else None)
for u, v in ((-57.6, -9.6), (-57.6, 5.9), (-13.4, -9.6), (-13.4, 5.9)): tall_pole(u, v, YP3)
for a in (20, 110, 200, 290): post_lamp(CPC[0] + 4.55 * math.cos(math.radians(a)), CPC[1] + 4.55 * math.sin(math.radians(a)), Y(7.6), h=3.6)
for s in np.arange(-48.0, -19.0, 4.2): u, v = es2uv(49.35, s); (low_bollard if int(s) % 2 else lambda a, b, y: globe_lamp(a, b, y, .55))(u, v, zone_at(u, v) if zone_at(u, v) is not None else natural(u, v))
for x in (4.0, 16.0, 26.0, 36.0): q = FD.uv(x, 1.22); low_bollard(*q, Y(hdp(*q)))
globe_lamp(-7.5, -9.3, hb_(-7.5), 2.9); globe_lamp(-7.5, 16.6, hb_(-7.5), 2.9); globe_lamp(*es2uv(37.05, -50.9), Y(8.55), 2.4); globe_lamp(*es2uv(39.0, -52.0), Y(8.6), 2.4)
for (u, v) in ((10.0, -11.1), (28.0, -11.1), (47.0, -10.6), (3.0, 13.2), (22.0, 13.4), (46.0, 8.2)): globe_lamp(u, v, 0.0, 2.9)

# ════════════════════════ 나무 · 떨기나무 ════════════════════════
def ground_y(u, v): z = zone_at(u, v); return natural(u, v) if z is None else z
def grow(u, v, h, kind): plant(u, v, ground_y(u, v) - .04, h, kind)
for u, v, h, k in ((-61.4, -27.5, 8.4, "oldpine"), (-48.2, -26.6, 7.8, "oldpine"), (-44.6, -29.8, 6.6, "oldpine"), (-40.0, -26.0, 3.6, "redmaple")): grow(u, v, h, k)      # 작은 뜰
for u, v, h in ((-29.0, -31.2, 8.6), (-21.5, -31.4, 7.6), (-14.8, -31.6, 8.0)): box(W, u - .7, u + .7, YP3 - .02, YP3 + .03, v - .7, v + .7, C["iron"]); grow(u, v, h, "zelkova")
for v in np.arange(-20.6, 4.8, .62):
    if R.chance(.85): bush(-55.3 + R.u(-.25, .25), v, YP3 + .04, R.u(.3, .42), .85, R.pick(["shrub", "azalea", "bed", "shrub"]))
for k in range(26): u, v = R.u(-50.4, -39.6), R.u(-31.4, -25.6); bush(u, v, YP3 + .04, R.u(.34, .6), .85, R.pick(["shrub", "azalea", "hedge", "shrub"])) if not -46.6 < u < -43.6 else None
grow(0.4, 15.2, 11.5, "zelkova")                                             # 성당 정면 남쪽 큰 느티나무
for u, v, h in ((9.0, 20.4, 6.4), (14.5, 20.2, 5.4), (21.0, 19.6, 7.0), (27.0, 19.4, 5.8), (30.5, 12.6, 4.8)): grow(u, v, h, "pine")
for u, v, h, k in ((60.0, 4.6, 6.5, "zelkova"), (58.0, -10.0, 7.0, "zelkova"), (47.5, 18.5, 0, "")): grow(u, v, h, k) if h and not BP["museum"].buffer(.8).contains(Point(u, v)) else None
for s in np.arange(-41.5, -20.0, 1.0):                                       # 둘째 잔디 위 셋째 길 가장자리 떨기나무 줄
    for e in (46.3, 45.5):
        u, v = es2uv(e + R.u(-.2, .2), s + R.u(-.2, .2))
        if v < AXN - .6 and R.chance(.28): bush(u, v, ground_y(u, v) - .05, R.u(.28, .42), .8, R.pick(["shrub", "azalea", "azalea", "hedge"]))
for e, s, h, k in ((62.0, -31.5, 4.2, "pine"), (39.2, -19.6, 2.6, "redmaple")):
    u, v = es2uv(e, s); grow(u, v, h, k) if v < AXN - .8 and u < -61 else None
for k in range(40):                                                          # 셋째 잔디 비탈의 둥근 떨기나무 무리
    u, v = es2uv(R.u(51, 72), R.u(-41, -12))
    if u < -61.2 and v < -8.2 and uv2es(u, v)[0] > 58: bush(u, v, ground_y(u, v) - .05, R.u(.24, .42), 1.0, R.pick(["shrub", "grass", "bed"]))
for k in range(11): u, v = -79.0 + R.u(-1.0, 1.0), 22.0 + R.u(-1.0, 1.0); bush(u, v, Y(11.9), .4, .9, R.pick(["shrub", "azalea"]))
_leaf = prep(Polygon([(-82.5, 11.0), (-79.0, 8.8), (-73.5, 8.4), (-68.0, 10.2), (-72.5, 13.2), (-78.5, 13.6)]))                           # 잎사귀 모양 화단
for u in np.arange(-82, -68, .8):
    for v in np.arange(8.6, 13.6, .8):
        if _leaf.contains(Point(u, v)) and not _ALLPB.contains(Point(u, v)) and u < -76.4: bush(u, v, natural(u, v) - .05, R.u(.42, .56), .8, "azalea" if (int(u * 1.3) + int(v)) % 3 else "hedge")
# 둘레 비탈의 숲: 만든 판·건물·길에서 떨어진 자리에 촘촘히
_nofor = prep(unary_union([_ALLP.buffer(1.3)] + [b_.buffer(2.0) for b_ in BP.values()] + [SFpoly(E_W, 26, S_N, S_S + 4)])); _forest = []
def forest(poly, n, hr, kinds, gap=3.4):
    x0, z0, x1, z1 = poly.bounds; PP = prep(poly); k = 0
    for _ in range(n * 14):
        if k >= n: break
        u, v = R.u(x0, x1), R.u(z0, z1); P = Point(u, v)
        if not PP.contains(P) or _nofor.contains(P) or any((u - a) ** 2 + (v - b) ** 2 < gap * gap for a, b in _forest): continue
        _forest.append((u, v)); grow(u, v, R.u(*hr), R.pick(kinds)); k += 1
forest(sbox(-42, 14.5, 4, 28), 18, (6.0, 9.0), ["zelkova", "pine", "pine", "maple", "zelkova"], 3.6)
for u, v, h, k in ((-83.0, 22.6, 3.4, "zelkova"), (-76.4, 30.4, 3.1, "maple"), (-87.2, 30.0, 3.6, "zelkova"), (-84.0, 34.6, 3.3, "cherry"), (-64.2, 17.8, 4.3, "zelkova")): grow(u, v, h, k)     # 언덕 비탈의 작은 나무 몇 그루
forest(sbox(-100, 42, -72, 60), 8, (4.5, 6.5), ["zelkova", "pine", "maple", "cherry"], 4.4)
forest(sbox(4, 21.5, 64, 62), 30, (7.0, 10.5), ["zelkova", "zelkova", "pine", "maple"], 4.2)
forest(sbox(-44, -60, -8, -34), 10, (5.5, 8.0), ["pine", "zelkova", "maple"], 3.4)
forest(sbox(-80, -82, 64, -56), 26, (6.5, 9.5), ["zelkova", "pine", "zelkova"], 4.6); forest(sbox(26, -40, 64, -11), 10, (6.5, 9.0), ["zelkova", "pine"], 4.2)
HBOX = Polygon([(-73.6, 10.4), (-75.1, 13.9), (-71.6, 13.9), (-67.0, 8.3), (-68.4, 7.6)])
for k in range(150):                                                         # 남쪽 비탈: 트인 잔디, 마루 쪽에만 낮은 꽃 덤불
    u, v = R.u(-100, -58), R.u(9.5, 40)
    if _nofor.contains(Point(u, v)) or HBOX.buffer(.5).contains(Point(u, v)): continue
    if natural_h(u, v) > 13.6 or R.chance(.16): bush(u, v, natural(u, v) - .05, R.u(.26, .46), .95, R.pick(["shrub", "grass", "bed", "grass"]))
# 마루의 네모난 밝은 화강석 돌집(아래로 내려가는 계단 어귀): 서쪽 면이 곧게 서고 북쪽은 비스듬히 낮아져요
_hb = [(-75.1, 13.9), (-73.6, 10.4), (-68.4, 7.6), (-67.0, 8.3), (-71.6, 13.9)]; _ht = [17.95, 17.95, 16.9, 16.9, 17.95]
for k in range(5): a, b = _hb[k], _hb[(k + 1) % 5]; ha, hb = _ht[k], _ht[(k + 1) % 5]; W.quad(V3(a[0], Y(12.0), a[1]), V3(b[0], Y(12.0), b[1]), V3(b[0], Y(hb), b[1]), V3(a[0], Y(ha), a[1]), C["panel"]); W.beam((a[0], Y(ha) + .02, a[1]), (b[0], Y(hb) + .02, b[1]), .18, .08, C["cope"])
for tr in ((0, 1, 4), (1, 2, 4), (2, 3, 4)): P_ = [V3(_hb[i][0], Y(_ht[i]) - .02, _hb[i][1]) for i in tr]; N_ = np.cross(P_[1] - P_[0], P_[2] - P_[0]); DT.tri(*(P_ if N_[1] > 0 else P_[::-1]), C["panel2"])

# ════════════════════════ 둘레 건물 ════════════════════════
_SHOP_FC = [H(c) for c in ("#2f3b44", "#7a2f2a", "#2f5a46", "#c98a2b", "#2b4a7a")]; _DOOR_C, _MULL_C, _AWN_W = H("#26313a"), H("#3a3f44"), H("#f2efe8")
WSKIN = []                                                                    # 둘레 동네(make_town.py)가 창을 입힐 벽: tools/data/town_skin_dapdong.json
def poly_building(m, poly, floors, wall, rnd, gh=3.8, fh=3.1, win=None, frame_c=None, roof=None, shop=False, y0=None, para=.7, band=None, pitched=None, yg=None, blank=None, bcol=None, skin=None):
    """OSM 윤곽 그대로 올린 건물: 층마다 창 줄, 1층 가게 유리(shop), 옥상 난간 또는 낮은 지붕(pitched = 지붕 색)."""
    poly = poly.buffer(0); ext = list(poly.exterior.coords)[:-1]
    if y0 is None: y0 = min(min(base(*c), h_ground(*c)) for c in ext) - 2.6                                              # 비탈 아래쪽 모서리에서 벽 밑이 뜨지 않게 넉넉히 묻어요
    yg = max(h_ground(*c) for c in ext) if yg is None else yg; y0 = min(y0, yg - .3)
    H = (yg - y0) + gh + (floors - 1) * fh; top = y0 + H
    win = win if win is not None else C["glassd"]; frame_c = frame_c if frame_c is not None else tint(wall, .25)
    pts = ext + [ext[0]]
    if skin:                                                                 # 창은 새 동네의 벽(walk-town.js)으로 그려요: 바깥에서 볼 때 왼쪽 → 오른쪽 차례
        rk = np.array(ext); rk = rk if np.sum(rk[:, 0] * np.roll(rk[:, 1], -1) - np.roll(rk[:, 0], -1) * rk[:, 1]) < 0 else rk[::-1]; wl = []
        for a, b in zip(rk, np.roll(rk, -1, 0)):
            L = float(np.linalg.norm(b - a))
            if L < .3: continue
            t = (b - a) / L; n = np.array([-t[1], t[0]]) * .045; wl.append([[round(float(v), 3) for v in a + n], [round(float(v), 3) for v in b + n]])
        k = max(range(len(wl)), key=lambda k: math.dist(*wl[k])); q = (np.array(wl[k][0]) + np.array(wl[k][1])) / 2; t = (np.array(wl[k][1]) - np.array(wl[k][0])); t /= np.linalg.norm(t); q = q + np.array([-t[1], t[0]]) * 1.2
        WSKIN.append(dict(walls=wl, yg=round(float(yg), 3), gh=gh, fh=fh, floors=floors, doors=[[k, round(float(h_ground(*q)), 3)]], **skin))
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a), np.array(b); d = b - a; L = np.linalg.norm(d)
        if L < .05: continue
        n = np.array([d[1], -d[0]]) / L
        if poly.contains(Point(*((a + b) / 2 + n * .3))): n = -n
        cw = mix(wall, shade(wall, .1), soft_t(*((a + b) / 2), .3) * .6); bl = blank is not None and blank(n)
        if bl: cw = bcol
        m.quad(V3(a[0], y0, a[1]), V3(b[0], y0, b[1]), V3(b[0], top, b[1]), V3(a[0], top, a[1]), cw)
        if pitched is None:                                                   # 옥상 난간(안쪽 면 포함)
            ai, bi = a - n * .25, b - n * .25
            m.quad(V3(a[0], top, a[1]), V3(b[0], top, b[1]), V3(b[0], top + para, b[1]), V3(a[0], top + para, a[1]), cw)
            m.quad(V3(ai[0], top, ai[1]), V3(bi[0], top, bi[1]), V3(bi[0], top + para, bi[1]), V3(ai[0], top + para, ai[1]), shade(cw, .1))
            m.quad(V3(a[0], top + para, a[1]), V3(b[0], top + para, b[1]), V3(bi[0], top + para, bi[1]), V3(ai[0], top + para, ai[1]), tint(cw, .15))
        if band is not None: m.quad(V3(a[0] + n[0] * .03, top - .45, a[1] + n[1] * .03), V3(b[0] + n[0] * .03, top - .45, b[1] + n[1] * .03), V3(b[0] + n[0] * .03, top - .05, b[1] + n[1] * .03), V3(a[0] + n[0] * .03, top - .05, a[1] + n[1] * .03), band)
        if L < 2.2 or bl or skin: continue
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
            DT.quad(V3(oa[0], top - .1, oa[1]), V3(ob[0], top - .1, ob[1]), V3(b2[0] + (cx - b2[0]) * .55, ridge, b2[1] + (cz - b2[1]) * .55), V3(a2[0] + (cx - a2[0]) * .55, ridge, a2[1] + (cz - a2[1]) * .55), pitched[0])
        inner = [V3(c[0] + (cx - c[0]) * .55, ridge, c[1] + (cz - c[1]) * .55) for c in ext]
        for k in range(1, len(inner) - 1): DT.tri(inner[0], inner[k], inner[k + 1], pitched[0])
    return top


def h_ground(u, v):
    z = zone_at(u, v)
    if z is not None: return z
    e, s = uv2es(u, v)
    if -14 <= e <= 14: return yside(u, v)
    if ROAD50.buffer(2).contains(Point(u, v)): return y50(u, v)
    return natural(u, v)


BW = {k: M(v, mt) for k, (v, mt) in dict(brick=("#8f4a36", "brick"), brick2=("#9c5a44", "brick"), cream=("#e6dcc6", "stucco"), beige=("#cdbfa6", "stucco"), white=("#ecebe6", "stucco"), grey=("#b8b6b0", "stucco"), tile=("#d8d0c0", "tile"),
      green=("#5f7f5a", "plain"), yel=("#e8c66a", "plain"), ribw=("#cfccc4", "rib"), slate=("#55585c", "tiles"), school=("#e3d9c4", "stucco"), blue=("#2f62a8", "plain")).items()}
poly_building(W, BP["annex"], 2, BW["white"], R, yg=Y(14.6), roof=C["white"], para=.4, skin=dict(col="#ecebe6", mat="stucco", style="home", cw=3.0, sash="brown"))
poly_building(W, BP["bath"], 3, BW["tile"], R, shop=True); bx, bz = BP["bath"].centroid.x + 4, BP["bath"].centroid.y; W.cyl((bx, bz), .7, .55, base(bx, bz) + 6, base(bx, bz) + 22, BW["brick2"], seg=10)
poly_building(W, BP["kinder"], 2, BW["cream"], R, band=BW["yel"], pitched=(C["roofb"], 1.6), skin=dict(col="#e6dcc6", mat="stucco", style="school", cw=3.4, sash="white"))
poly_building(W, BP["museum"], 2, BW["brick"], R, y0=min(base(*c) for c in BP["museum"].exterior.coords) - 2.2, gh=4.0, fh=3.6, band=C["gran"], pitched=(BW["slate"], 2.0), skin=dict(col="#8f4a36", mat="brick", style="home", cw=3.2, sash="white"))
poly_building(W, BP["samok"], 5, BW["beige"], R, band=BW["white"], skin=dict(col="#d3c8b2", mat="stucco", style="school", cw=3.6, sash="white"))
def corner_shop():
    """남쪽 이웃 건물: 광장 쪽은 크림빛 잔 타일 민벽, 길 쪽은 은빛 쇠판 기둥 사이로 넓은 창, 1층은 파란 가게."""
    e0, e1, s0, s1, top = 14.9, 22.6, -4.02, 24.6, 12.0; F = Fr(es2uv(e0, 0.0), DS); al, blue, sky = M("#b4c6d6", "panel"), M("#1f52b0", "rib"), M("#5fb6e4", "plain"); gl, fr = C["glassd"], M("#5b666e", "plain"); side = M("#e6e0cf", "rtile")
    q = lambda e, s: es2uv(e, s); yb = Y(-2.4)
    for a, b, c in ((q(e0, s0), q(e1, s0), side), (q(e1, s0), q(e1, s1), side), (q(e1, s1), q(e0, s1), side), (q(e0, s1), q(e0, s0), al)): W.quad(V3(a[0], yb, a[1]), V3(b[0], yb, b[1]), V3(b[0], Y(top), b[1]), V3(a[0], Y(top), a[1]), c)
    DT.quad(*[V3(p[0], Y(top) - .5, p[1]) for p in (q(e0, s0), q(e1, s0), q(e1, s1), q(e0, s1))], C["conc2"])
    for a, b in ((q(e0, s0), q(e1, s0)), (q(e1, s0), q(e1, s1)), (q(e1, s1), q(e0, s1)), (q(e0, s1), q(e0, s0))): W.beam((a[0], Y(top), a[1]), (b[0], Y(top), b[1]), .22, .12, C["steel2"])
    F.box(W, s0 - .04, s0 + .86, Y(-2.0), Y(top), .0, .10, al)                                                  # 모서리 쇠판 기둥
    nb = 6; w = (s1 - s0 - .9) / nb
    for k in range(nb):
        a = s0 + .9 + w * k; b = a + w; F.box(W, b - .55, b, Y(3.3), Y(top), .0, .10, al); [F.box(DT, b - .55, b, Y(h) - .009, Y(h) + .009, .0, .104, fr) for h in np.arange(3.9, top, 1.05)]
        for (h0, h1, c, nm) in ((3.42, 4.86, gl, 3), (5.98, 7.72, M("#86a5ac", "plain"), 3)):                      # 넓은 창 두 층
            F.box(W, a + .12, b - .67, Y(h0), Y(h1), .0, .035, fr); n_ = nm
            for j in range(n_): x0, x1 = a + .17 + (w - .89) * j / n_, a + .17 + (w - .89) * (j + 1) / n_ - .05; F.box(W, x0, x1, Y(h0) + .06, Y(h1) - .06, .035, .045, c if c is gl else jitc(c, .10))
            if R.chance(.6): WARM.append(sp(*F.p((a + b) / 2, Y((h0 + h1) / 2), .4)))
        F.box(W, a + .35, a + 1.95, Y(9.28), Y(10.24), .0, .04, fr); F.box(W, a + .42, a + 1.12, Y(9.35), Y(10.17), .04, .05, gl); F.box(W, a + 1.18, a + 1.88, Y(9.35), Y(10.17), .04, .05, gl)
    def board(x0, x1, h0, h1, t, bg, fg, m=.5): F.box(W, x0, x1, Y(h0), Y(h1), .0, .30, M(bg, "plain")); letters(t, F, x0 + m, x1 - m, Y(h0) + .16, Y(h1) - .16, .312, fg=fg)
    board(s0 + 1.0, s0 + 5.2, 7.92, 9.08, "피아노 교실", "#c23b3f", "#f6f1ea"); board(s0 + .95, s0 + 8.6, 4.98, 5.90, "동네 머리방", "#eeeeea", "#33373c", 1.7); board(s0 + 13.0, s0 + 18.0, 4.98, 5.90, "우현 치과", "#eef2f4", "#2c6f9c")
    F.box(W, s0 - .02, s1, Y(2.46), Y(3.34), .0, .34, blue, top=blue)                                             # 1층 파란 골판 띠와 가게 앞
    x = s0
    for k, (wd, kind) in enumerate(((1.2, "w"), (2.4, "b"), (3.0, "g"), (.5, "w"), (3.4, "g"), (.6, "w"), (1.1, "d"), (3.2, "g"), (.6, "w"), (3.4, "g"), (1.1, "d"), (.6, "w"), (3.2, "g"), (.5, "w"), (3.0, "g"))):
        x1 = min(x + wd, s1)
        if x1 - x < .2: break
        yf = yside(*es2uv(14.6, (x + x1) / 2))
        if kind in "wb": F.box(W, x, x1, yf - .6, Y(2.5), .0, .12, M("#2457b4", "rib"))
        if kind == "b": F.box(DT, x + .35, x1 - .35, yf + .7, yf + 2.2, .12, .14, C["wpaint"]); [F.box(DT, x + .5, x1 - .5 - .3 * (j % 2), yf + 1.95 - .19 * j, yf + 2.0 - .19 * j, .14, .146, M("#5a6672", "plain")) for j in range(6)]
        if kind == "g":
            F.box(W, x, x1, yf - .6, yf + .45, .0, .12, M("#2457b4", "rib")); F.box(W, x, x1, yf + .45, Y(2.5), .0, .05, fr)
            for j in range(3): F.box(W, x + .06 + (x1 - x - .06) * j / 3, x + (x1 - x - .06) * (j + 1) / 3, yf + .52, Y(2.4), .05, .06, gl)
            WARM.append(sp(*F.p((x + x1) / 2, yf + 1.5, .5)))
        if kind == "d": F.box(W, x, x1, yf - .6, Y(2.5), .0, .06, fr); F.box(W, x + .08, x1 - .08, yf + .05, yf + 2.15, .06, .075, gl); F.box(DT, x + .16, x + .20, yf + .85, yf + 1.35, .075, .12, C["steel"])
        x = x1
    for a, b in ((s0 + 3.7, s0 + 8.0), (s0 + 12.8, s0 + 17.2)):                                                     # 하늘빛 차양
        W.quad(F.p(a, Y(2.42), .34), F.p(b, Y(2.42), .34), F.p(b, Y(1.98), 1.42), F.p(a, Y(1.98), 1.42), sky); W.quad(F.p(a, Y(1.98), 1.42), F.p(b, Y(1.98), 1.42), F.p(b, Y(1.80), 1.43), F.p(a, Y(1.80), 1.43), sky)
        for x_ in (a, b): W.beam(tuple(F.p(x_, Y(2.42), .34)), tuple(F.p(x_, Y(1.98), 1.42)), .04, .04, C["steel"])
    G = Fr(es2uv(e0, s0), NE); z_ = -1 if np.array(G.uv(0, 1)) @ DS > np.array(G.uv(0, 0)) @ DS else 1                                                                    # 민벽 아래쪽: 밤색 문짝과 배관
    G.box(W, .35, 1.6, Y(-.8), Y(2.3), .0, z_ * .06, M("#6d3a34", "plain")); W.beam(tuple(G.p(2.3, Y(1.9), z_ * .08)), tuple(G.p(2.3, Y(3.3), z_ * .08)), .07, .07, C["steel2"]); W.beam(tuple(G.p(2.3, Y(3.3), z_ * .08)), tuple(G.p(2.05, Y(3.5), z_ * .08)), .07, .07, C["steel2"])
corner_shop()
poly_building(W, BP["hut"], 1, BW["white"], R, gh=3.2, pitched=(C["roofd"], 1.7), y0=Y(hN(8, -20)) - .5)                                 # 주차장의 흰 작은 집
def hill_house():
    """언덕 위 낮은 벽돌집: 밤색 벽돌 벽, 두꺼운 흰 처마 띠, 짙은 밤색 비스듬한 지붕, 앞으로 나온 밝은 돌 들머리. (사진 세 장의 각도로 잰 자리 = 지도 윤곽)"""
    A, B, D = np.array((-63.3, 29.2)), np.array((-67.6, 39.5)), np.array((-47.5, 35.6)); F = Fr(A, B - A); Lx = float(np.linalg.norm(B - A)); Lz = float(np.linalg.norm(D - A)); sg = 1.0 if (D - A) @ F.b > 0 else -1.0; br, wh, rf = M("#70463d", "brick"), M("#e9ebeb", "plain"), M("#5e4642", "tiles")
    z = lambda d: sg * d                                                       # d = 집 안쪽으로 들어간 거리(앞면 0)
    bx = lambda m, x0, x1, h0, h1, d0, d1, c, top=None: F.box(m, x0, x1, Y(h0), Y(h1), min(z(d0), z(d1)), max(z(d0), z(d1)), c, **({"top": top} if top is not None else {}))
    hE0, hE1, hR = 22.95, 23.85, 24.85
    bx(W, 0, Lx, 4.0, hE0, 0, Lz, br); bx(W, -.60, Lx + .60, hE0, hE1, -.60, Lz + .60, wh)
    o, i_ = [(-.66, -.66), (Lx + .66, -.66), (Lx + .66, Lz + .66), (-.66, Lz + .66)], [(1.5, 1.2), (Lx - 1.5, 1.2), (Lx - 1.5, Lz - 1.5), (1.5, Lz - 1.5)]
    for k in range(4): a, b, c, d = o[k], o[(k + 1) % 4], i_[(k + 1) % 4], i_[k]; W.quad(F.p(a[0], Y(hE1), z(a[1])), F.p(b[0], Y(hE1), z(b[1])), F.p(c[0], Y(hR), z(c[1])), F.p(d[0], Y(hR), z(d[1])), rf)
    W.quad(*[F.p(p[0], Y(hR), z(p[1])) for p in i_], C["conc2"])
    def pane(x0, x1, h0, h1, n=2):
        bx(W, x0 - .08, x1 + .08, h0 - .08, h1 + .08, -.06, 0, wh); bx(W, x0 - .16, x1 + .16, h0 - .18, h0 - .08, -.12, 0, wh)
        for j in range(n): bx(W, x0 + (x1 - x0) * j / n + .03, x0 + (x1 - x0) * (j + 1) / n - .03, h0, h1, -.075, -.06, M("#6f9cb4", "plain"))
    pane(1.4, 3.3, 20.95, 22.30); bx(W, 5.0, 8.4, 12.5, 22.35, -1.9, 0, C["panel"], top=C["cope"]); bx(W, 7.2, 8.15, 17.4, 20.6, -1.93, -1.9, C["steel2"]); bx(W, 7.28, 8.07, 17.5, 20.5, -1.95, -1.93, M("#7fa3b4", "plain")); bx(W, 8.5, 8.62, 15.0, hE0, -.12, 0, wh)
    WARM.append(sp(*F.p(2.3, Y(21.6), z(-.5))))
    G = Fr(A, D - A); gs = -1.0 if (B - A) @ G.b > 0 else 1.0                                                          # 북쪽 긴 면: 처마 밑 넓은 흰 창 줄
    for x in np.arange(1.6, Lz - 2.6, 3.1): G.box(W, x - .08, x + 2.28, Y(21.0), Y(22.5), min(0, gs * .06), max(0, gs * .06), wh); [G.box(W, x + .74 * j + .03, x + .74 * (j + 1) - .03, Y(21.08), Y(22.42), min(gs * .06, gs * .075), max(gs * .06, gs * .075), M("#6f9cb4", "plain")) for j in range(3)]
    bx(W, 6.2, 8.0, hR, hR + 1.35, 5.0, 6.8, C["steel2"]); q = F.p(8.6, 0, z(6.0)); W.cyl((q[0], q[2]), .04, .03, Y(hR), Y(hR) + 2.3, C["iron2"], seg=6)                                 # 물통과 안테나
    a, b, c, d = (-59.2, 46.5), (-65.9, 62.6), (-52.6, 68.2), (-46.2, 52.2); H_ = Fr(a, np.array(b) - np.array(a)); Lw = math.dist(a, b); Dw = math.dist(a, d); hs = 1.0 if (np.array(d) - np.array(a)) @ H_.b > 0 else -1.0      # 남쪽으로 이어진 낮은 채
    hb = lambda x0, x1, h0, h1, d0, d1, col: H_.box(W, x0, x1, Y(h0), Y(h1), min(hs * d0, hs * d1), max(hs * d0, hs * d1), col)
    hb(0, Lw, 4.0, 22.55, 0, Dw, br); hb(-.5, Lw + .5, 22.55, 23.45, -.7, Dw + .5, wh); hb(-.3, Lw + .3, 23.45, 23.75, -.5, Dw + .3, rf)
    for x in np.arange(.8, Lw - 2.4, 3.2): hb(x, x + 2.3, 20.3, 22.1, -.06, 0, wh); [hb(x + .08 + .74 * j, x + .74 * (j + 1), 20.38, 22.02, -.075, -.06, M("#5f7f90", "plain")) for j in range(3)]
_hw = Polygon([(-59.2, 46.5), (-65.9, 62.6), (-52.6, 68.2), (-46.2, 52.2)]); _hm = Polygon([(-63.3, 29.2), (-67.6, 39.5), (-51.8, 45.9), (-47.5, 35.6)])
def back_windows(p, q, own, other):
    """언덕 위 벽돌집의 뒤쪽·남쪽 벽: 사진에 없던 면이라 앞면과 같은 흰 창틀 창을 두 줄로 달아요(땅에 묻히는 자리와 옆 채에 가린 자리는 빼요)."""
    p, q = np.array(p), np.array(q); L = float(np.linalg.norm(q - p)); f = Fr(p, q - p); o = -1.0 if own.contains(Point(*f.uv(L / 2, .4))) else 1.0; n = max(1, int((L - 1.0) / 3.3)); wh, gl = M("#e9ebeb", "plain"), M("#5f7f90", "plain")
    for k in range(n):
        u = L * (k + .5) / n; c = np.array(f.uv(u, o * .9))
        if other.distance(Point(*c)) < .7: continue
        for h0 in (20.3, 16.4, 12.6):
            if Y(h0) < h_ground(*c) + .75: continue
            bw = lambda u0, u1, a, b, d0, d1, col: f.box(W, u0, u1, a, b, min(o * d0, o * d1), max(o * d0, o * d1), col)
            bw(u - 1.13, u + 1.13, Y(h0), Y(h0 + 1.75), 0, .06, wh); bw(u - 1.22, u + 1.22, Y(h0) - .1, Y(h0), 0, .13, wh); [bw(u - 1.05 + .71 * j, u - 1.05 + .71 * j + .68, Y(h0) + .08, Y(h0 + 1.67), .06, .075, gl) for j in range(3)]
hill_house()
for _p, _q in (((-65.9, 62.6), (-52.6, 68.2)), ((-52.6, 68.2), (-46.2, 52.2)), ((-46.2, 52.2), (-59.2, 46.5))): back_windows(_p, _q, _hw, _hm)
for _p, _q in (((-47.5, 35.6), (-51.8, 45.9)), ((-67.6, 39.5), (-51.8, 45.9))): back_windows(_p, _q, _hm, _hw)
_sB = BP["school"].intersection(Polygon([(-100, 58), (-62.5, 73.5), (-5, 100), (-5, 120), (-110, 110)]))
for p_ in _pieces(_sB):
    if p_.area > 60: poly_building(W, p_.simplify(.3), 2, M("#70463d", "brick"), R, yg=Y(15.6), roof=C["conc2"], band=C["wpaint"], skin=dict(col="#7a5145", mat="brick", style="school", cw=3.8, sash="white"))
if "south2" in BP: poly_building(W, BP["south2"], 5, BW["beige"], R, band=BW["white"], yg=Y(16.4), skin=dict(col="#d8cfbd", mat="stucco", style="school", cw=3.7, sash="white"))
def arched_hall(poly, yg, wall, roof, h=7.0, rise=3.2):
    """남쪽 강당: 흰 벽, 높은 띠창, 갈색 둥근 지붕."""
    q = list(poly.minimum_rotated_rectangle.exterior.coords)[:4]; A = [np.array(p) for p in q]
    if np.linalg.norm(A[1] - A[0]) < np.linalg.norm(A[2] - A[1]): A = A[1:] + A[:1]
    L_, W_ = np.linalg.norm(A[1] - A[0]), np.linalg.norm(A[2] - A[1]); F = Fr(A[0], A[1] - A[0]); z = W_ * (1 if (A[2] - A[1]) @ F.b > 0 else -1); y0 = yg - 6.0; yt = yg + h
    F.box(W, 0, L_, y0, yt, 0, z, wall, top=roof); sg = math.copysign(1, z)
    for zz, o in ((0, -sg * .04), (z, sg * .04)):
        W.quad(F.p(.8, yt - 2.2, zz + o), F.p(L_ - .8, yt - 2.2, zz + o), F.p(L_ - .8, yt - .7, zz + o), F.p(.8, yt - .7, zz + o), C["glassd"])
        for x in np.arange(.8, L_, 2.4): F.box(W, x - .05, x + .05, yt - 2.25, yt - .65, zz + o * .5, zz + o * 2.2, C["white"])
        for x in np.arange(4, L_ - 3, 4.8): F.box(W, x, x + .5, y0, yt - .3, zz, zz + o * 5, C["cope"])
    n = 14; P = [(z * .5 * (1 - math.cos(math.pi * k / n)) * 1.04 - z * .02, rise * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for (za, ya), (zb, yb) in zip(P[:-1], P[1:]):
        W.quad(F.p(-.5, yt + ya, za), F.p(L_ + .5, yt + ya, za), F.p(L_ + .5, yt + yb, zb), F.p(-.5, yt + yb, zb), roof)
        for x in (-.02, L_ + .02): W.quad(F.p(x, yt - .1, za), F.p(x, yt - .1, zb), F.p(x, yt + yb, zb), F.p(x, yt + ya, za), wall)
if "gym" in BP: arched_hall(BP["gym"], Y(13.6), BW["white"], C["roofn"])
# (남동쪽 멀리 어림으로 세웠던 아파트 다섯 동은 둘레 동네의 새 길을 막아 뺐어요. 2026-12-24)
import json as _js; _js.dump(dict(walls=WSKIN, panes=PANES), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "town_skin_dapdong.json"), "w", encoding="utf-8"), ensure_ascii=False)
# 우현로 서쪽 가게 줄, 50번길 북쪽 동쪽 가게 줄 (앞면 = 길 쪽)
def shop_row(e_front, s0, s1, face, skip=()):
    s_ = s0
    while s_ < s1:
        w = R.u(7.0, 11.0)
        if s_ + w > s1: break
        sc = s_ + w / 2
        if not any(a <= sc <= b for a, b in skip):
            dpt = R.u(9.0, 11.5); fl = R.i(4) + 2; b = Mesh(); shop_building(b, w, dpt, fl, R)
            u, v = es2uv(e_front, sc); y = yside(u, v) - .02; yw = math.atan2(face * NE[0], face * NE[1])                       # 로컬 +z(앞) 가 길 쪽
            place(W, b, u, y, v, yw); b2 = Mesh(); b2.box((0, -3.0, -dpt / 2), (w, 3.0, dpt), shade(H("#9a948a"), .1)); place(W, b2, u, y, v, yw)
        s_ += w + R.u(0.0, 1.0)
shop_row(14.0, S_N + 2, -79.6, -1)                       # 길 서쪽의 다른 가게 줄은 둘레 동네(make_town.py)가 세워요 (2026-12-24: 시장 골목 두 줄이 우현로로 열려요)


# ════════════════════════ 성당 본체 (tools/dapdong_cathedral.py, 같은 좌표) ════════════════════════
CAT = DC.build()
OUT, INNER, CEIL = CAT["out"], CAT["inner"], CAT["ceil"]
ART = [dict(art="dapdong", at=[round(float(x), 3) for x in a["at"]], w=round(float(a["w"]), 3), h=round(float(a["h"]), 3), yaw=round(float(a["yaw"]), 4),
            uv=[round(float(x), 5) for x in DG.uv(a["name"])], glow=1) for a in CAT["art"]]
L_ = CAT["lamps"]
for a_ in CAT["art"]:                                                          # 밤: 색유리 창 바깥에 따뜻한 빛(안의 불이 비쳐 나와요)
    if "out" not in a_: continue
    o_ = a_["out"]; n_ = 2 if a_["h"] > 2.2 else 1
    for j_ in range(n_): (GLOW["lamp"] if a_["name"] == "rose" else GLOW["shop"]).append(sp(o_[0], o_[1] + (j_ - (n_ - 1) / 2) * a_["h"] * .42, o_[2]))
_list = lambda k: (L_[k] if isinstance(L_[k][0], (list, tuple, np.ndarray)) else [L_[k]]) if k in L_ else []
for k in ("turret", "tower", "in"): GLOW["lamp"] += [sp(*p) for p in _list(k)]
GLOW["shop"] += [sp(*p) for p in _list("belfry")]; GLOW["red"] += [sp(*p) for p in _list("red")]; GLOW["ball"] += [sp(*p) for k in ("bell", "cross", "candle") for p in _list(k)]
SH = ["#3f4a5a", "#6b4f3a", "#2f3b4c", "#8a8f99", "#5a3b4a", "#e9edf2"]          # 성당 안 기도하는 사람 몇
_rows = np.arange(8.55, 31.6, .97)
for (k, v) in ((5, -1.6), (9, 2.2), (13, -2.1), (17, 1.4), (7, 4.6), (21, -1.9), (11, -4.7)):
    seated_person(INNER, float(_rows[k]), DC.FLOOR + .46, v, 0.0, H(R.pick(SH)), H(R.pick(["#2f3b4c", "#4a5568", "#6b4f3a"])), skin=SKIN[R.i(3)], hair=HAIR[R.i(4)])

# ════════════════════════ 사람 · 자동차 ════════════════════════
def stand(u, v, yw): crowd_person(W, u, v, yw, R, y=ground_y(u, v))
for (u, v, yw) in ((-32.0, 10.4, math.pi / 2), (-44.6, 9.2, -math.pi / 2), (-28.0, -11.0, 0.0), (-11.6, 2.6, .2), (-11.2, 3.5, 2.9), (30.0, 10.4, 2.4), (-58.9, -11.0, math.pi), (-58.8, -12.1, 3.3), (-71.0, -3.0, 0.1), (-84.5, -1.5, .4), (-22.0, -18.0, 1.2)): stand(u, v, yw)
for (e, s_, yw) in ((28.7, -20.4, math.pi), (29.4, -21.3, 1.0), (22.4, -19.8, 2.2), (11.6, -50.2, 1.4), (38.4, -60.9, 2.0), (12.0, -25.8, 2.2), (39.0, 9.0, .5), (39.8, 10.4, 3.4)): stand(*es2uv(e, s_), yaw_f(*NE) + yw)
for (k, z, sh_, pa_) in ((1, 2.1, "#d9534f", "#2f3b4c"), (1, 2.8, "#f2efe8", "#4a5568"), (2, 6.4, "#3f7cc0", "#2b2e31"), (0, 8.6, "#f0b429", "#6b4f3a"), (2, 4.4, "#7a5ea8", "#2f3b4c")):
    p_ = _F.p(.5 * k + .16, Y(1.85) - (3 - k) * .415, z); seated_person(W, p_[0], p_[1], p_[2], yaw_f(-NE[0], -NE[1]), H(sh_), H(pa_), skin=SKIN[R.i(3)], hair=HAIR[R.i(4)])      # 큰 계단에 앉아 쉬는 사람
for (s0, sh_, pa_) in ((-33.2, "#81b29a", "#2f3b4c"), (-43.3, "#e9edf2", "#6b4f3a")): u, v = es2uv(30.42, s0); seated_person(W, u, Y(h1s(s0)) + .46, v, yaw_f(-NE[0], -NE[1]), H(sh_), H(pa_), skin=SKIN[R.i(3)], hair=HAIR[R.i(4)])
for (u, v, yaw) in ((-38.0, -7.5, math.pi), (-26.0, -7.5, math.pi), (-57.4, -15.0, math.pi / 2), (-57.4, -4.0, math.pi / 2)): bench(W, u, v, yaw, y=YP3)
WR = Rand(77); YDS = yaw_f(DS[0], DS[1])
add_walkers(PARTS, [(*es2uv(13.45, -49.5), YDS, 86.0), (*es2uv(12.95, -23.0), YDS, 9.0), (*es2uv(12.6, -87.4), YDS, 20.0), (*es2uv(-12.9, -80.0), YDS, 110.0), (*es2uv(-12.4, -40.0), YDS, 70.0)], WR, y=ry(-40) + .15, prefix="dw", ground=True)
add_walkers(PARTS, [(-56.0, 9.0, 0.0, 43.0), (-52.0, 10.6, 0.0, 34.0), (-52.0, -15.0, 0.0, 38.0), (-36.0, -18.4, 0.0, 22.0)], WR, y=YP3, prefix="dp", ground=True)
add_walkers(PARTS, [(3.0, -10.3, 0.0, 42.0), (6.0, 10.6, 0.0, 24.0)], WR, y=0.0, prefix="dt", ground=True)
add_walkers(PARTS, [(*es2uv(28.3, -46.0), YDS, 38.0), (*es2uv(27.3, -30.0), YDS, 24.0)], WR, y=Y(5.8), prefix="d1", ground=True)
CAR = {}
for nm, kind, col in (("sedan_w", "sedan", "#e9e8e4"), ("sedan_k", "sedan", "#2b2d31"), ("sedan_s", "sedan", "#a9adb3"), ("suv_b", "suv", "#3a4f6b"),
                      ("suv_w", "suv", "#d9d7d0"), ("taxi", "taxi", "#e98a2a"), ("bus", "bus", "#2f8fd0"), ("bus_g", "bus", "#3e9a5a")):
    m_ = Mesh(); car(m_, kind, H(col)); CAR[nm] = m_
def road_y(s):
    if S_N <= s <= S_S: return ry(s)
    s0 = S_N if s < S_N else S_S; t = min(1.0, abs(s - s0) / 25.0); return ry(s0) + (gnd(*es2uv(0, s)) - ry(s0)) * t
for li, (e, sgn, names, spd) in enumerate(((-8.2, 1, ["bus", "bus_g"], 8.0), (-5.1, 1, ["sedan_w", "taxi", "suv_b", "sedan_s"], 9.5), (-1.95, 1, ["sedan_k", "suv_w", "taxi"], 11.0),
                                          (1.75, -1, ["sedan_s", "taxi", "sedan_w"], 11.5), (4.65, -1, ["suv_b", "sedan_k", "suv_w", "taxi"], 9.5), (7.45, -1, ["bus_g", "bus"], 8.0))):
    ss = np.arange(-190.0, 121.0, 6.0)[::sgn]; path = [[round(es2uv(e, s)[0], 2), round(road_y(s) + .02, 2), round(es2uv(e, s)[1], 2)] for s in ss]
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(path[0]), 0.0, {"kind": "drive", "path": path, "speed": spd, "phase": (j + .37 * li) / len(names),
                      "half": 5.5 if nm.startswith("bus") else 2.3, "lane": li, "stop": None, "zone": None}))
# 성당 북쪽 주차장: 흰 줄, 세워 둔 차, 노란 유치원 버스
yNl = lambda u, v: Y(hN(u, v))
for k in range(10):
    u0 = 2.4 + k * 2.6
    for (va, vb) in ((-27.6, -22.6), (-38.4, -33.4)): a, b = V3(u0, yNl(u0, va) + .014, va), V3(u0, yNl(u0, vb) + .014, vb); W.quad(a, b, b + V3(.1, 0, 0), a + V3(.1, 0, 0), C["lane"])
for k in range(9):
    u0 = 3.75 + k * 2.6
    for v0, yw in ((-25.1, math.pi / 2), (-35.8, -math.pi / 2)):
        if R.chance(.3): continue
        nm = R.pick(["sedan_w", "sedan_k", "sedan_s", "suv_b", "suv_w"]); place(W, CAR[nm], u0, yNl(u0, v0), v0, yw + R.u(-.04, .04))
bus_y = Mesh(); car(bus_y, "school", H("#f2c230"))
for u0, v0, yw in ((26.5, -13.9, 0.0), (38.5, -20.0, 1.35), (17.0, -13.6, 0.02)): place(W, bus_y, u0, yNl(u0, v0), v0, yw)
place(W, CAR["sedan_w"], -31.0, YP3, -24.5, 0.03); place(W, CAR["suv_b"], -24.0, YP3, -24.4, -.02)

# ════════════════════════ 자리 · 글자판 · 밤 ════════════════════════
SPOTS = {k: sp(*v) for k, v in CAT["spots"].items()}
def at_es(e, s): u, v = es2uv(e, s); return sp(u, ground_y(u, v), v)
SPOTS.update({"start": at_es(17.2, -20.3), "stairs": sp(-71.5, Y(13.9), -2.0), "plaza": sp(-35.0, YP3, 9.8), "harbor": sp(-58.6, YP3, -14.0), "towers": sp(-11.6, YP3, 0.6), "door": sp(-2.1, 0, 0), "bell": sp(4.0, 0, -10.2),
              "brick": sp(20.0, 0, 10.2), "rearwall": sp(60.5, YU, 0.0), "museum": sp(44.0, 0, 12.6), "memorial": at_es(29.2, -25.0)})
PEEK = [("peek-towers", "탑 올려다보기", "towers", [1.0, 0.0, -.05], "탑 앞에 서 보자!", "세 탑 꼭대기를 올려다봐! 가운데 탑에 종이 있어.", .42),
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
_er = [(round(float(a), 2), round(float(b), 2)) for a, b in CUT_P.buffer(-2.5, join_style=2).exterior.coords]; EDGE = [[*a, *b, -60.0, 60.0] for a, b in zip(_er[:-1], _er[1:])]; _blk = [p_ for k_ in BP for p_ in _pieces(BP[k_])] + [sbox(-41.3, -61.1, -11.3, -47.9)] + [Polygon([GF.uv(a, b) for a, b in ((x - 1.05, -6.4), (x + 1.05, -6.4), (x + 1.05, -11.2), (x - 1.05, -11.2))]) for x in (1.6, 7.7)] + _pieces(SFpoly(22.5, 29.0, -6.0, 25.0).difference(unary_union([z_['p'] for z_ in ZN]).buffer(-.25)).difference(BP['corner']))
for p_ in _blk:                                                                # 이웃 건물 속·지붕으로는 들어가지 못해요
    _q = [(round(float(a), 2), round(float(b), 2)) for a, b in p_.simplify(.1).exterior.coords]; EDGE += [[*a, *b, -60.0, 60.0] for a, b in zip(_q[:-1], _q[1:])]
      # 장면 끝에서 멈춰요
for a_, b_, h_, l_, _, _ in EXITS:                                             # 지하상가 계단은 들머리로만 드나들어요
    for p_, q_ in (((a_ + .17, h_), (a_ + .17, l_)), ((b_ - .17, h_), (b_ - .17, l_)), ((a_ + .17, l_ - .17 * (1 if l_ > h_ else -1)), (b_ - .17, l_ - .17 * (1 if l_ > h_ else -1)))): EDGE.append([*(round(c, 2) for c in es2uv(*p_)), *(round(c, 2) for c in es2uv(*q_)), -60.0, 60.0])
_tv = np.asarray(W.p, float).reshape(-1, 3)[np.asarray(W.i, int).reshape(-1)].reshape(-1, 3, 3); _nn = np.cross(_tv[:, 1] - _tv[:, 0], _tv[:, 2] - _tv[:, 0]); _tv = _tv[np.abs(_nn[:, 1]) > .35 * np.linalg.norm(_nn, axis=1) + 1e-9]; _lo3, _hi3 = _tv.min(1), _tv.max(1)
def settle(L, nm):
    """나무와 덤불의 밑동을 실제로 만들어진 바닥에 앉혀요(허공에 뜨거나 깊이 묻히지 않게)."""
    n_ = 0
    for t_ in L:
        u, y, v = t_[:3]; m = (_lo3[:, 0] <= u) & (_hi3[:, 0] >= u) & (_lo3[:, 2] <= v) & (_hi3[:, 2] >= v) & (_lo3[:, 1] < y + .6); a, b, c = _tv[m, 0], _tv[m, 1], _tv[m, 2]
        d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2]); d = np.where(np.abs(d) < 1e-9, 1e9, d); l = ((b[:, 2] - c[:, 2]) * (u - c[:, 0]) + (c[:, 0] - b[:, 0]) * (v - c[:, 2])) / d; q = ((c[:, 2] - a[:, 2]) * (u - c[:, 0]) + (a[:, 0] - c[:, 0]) * (v - c[:, 2])) / d
        h = (l >= -1e-6) & (q >= -1e-6) & (l + q <= 1 + 1e-6); Y_ = (l * a[:, 1] + q * b[:, 1] + (1 - l - q) * c[:, 1])[h]; Y_ = Y_[Y_ < y + .6]
        if len(Y_) and y - Y_.max() > .10: t_[1] = round(float(Y_.max()) - .04, 2); n_ += 1
    print("settled", nm, n_, "of", len(L))
settle(TREES, "trees"); settle(BUSHES, "bushes")
extras = {"seats": SEATS, "water": -60.0, "minWalkY": -22.0, "cell": 0.5, "twoDeck": [[-30, 0, 150]], "fences": EDGE, "spots": SPOTS, "ground": False, "backdrop": "none",
          "camCollide": True, "camMax": 14.0, "signs": SIGNS + ART, "night": NIGHT, "foliage": {"trees": TREES, "bushes": BUSHES}}


def save_all(out):
    groups = [(W, "dapdong-walk", "1"), (WA, "dapdong-walkamphi", "0"), (OUT, "dapdong-church", "1"), (INNER, "dapdong-walkin", "1"), (DT, "dapdong-nowalk-detail", "1"), (CEIL, "dapdong-nowalk-ceil", "0"), (PN, "dapdong-nowalk-pane", "0")]
    bake = {n: b for _, n, b in groups}; p0 = glbkit._pack
    def tuned(mesh, name):
        os.environ["GLB_BAKE"] = "0" if os.environ.get("DD_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); os.environ["GLB_AO_POINTS"] = "700000"
        return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, 200.0) for m, n, _ in groups if len(m.i)], out, "dapdong-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"; os.environ.pop("GLB_AO_POINTS", None)
    save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "dapdong-movers.glb"), "dapdong movers", extras)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dapdong.glb"
    for n_, m_ in (("walk", W), ("church", OUT), ("in", INNER), ("detail", DT), ("ceil", CEIL)): print("tris", n_, len(m_.i) // 3)
    save_all(out)
    print("spots", SPOTS); print("signs", len(SIGNS), "art", len(ART), "trees", len(TREES), "bushes", len(BUSHES)); print("harborAt", [round(x, 4) for x in HARBOR_AT])
    print("cut", [[round(a, 2), round(b, 2)] for a, b in CUT_Q]); print("drop", [list(q) for q in DROP_Q]); print("bld", {k: [round(c, 1) for c in b.bounds] for k, b in BP.items()})
