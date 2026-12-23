"""둘레 동네를 만드는 도구: 셰이더가 창을 그리는 벽(facade), 건물 종류, 길거리 물건, 그늘 계산, 저장. (AI 생성 아님, 2026-12-24)

make_town.py 가 실제 지도(OpenStreetMap)의 길·건물 자리에 이 도구로 동네를 세워요. 좌표는 장면 미터(x, y 위, z).
벽은 칸(창 하나) 수와 모양 번호만 적고, 창·유리·가게 속은 walk-town.js 가 그려요 — 벽 한 장이 삼각형 두 개라 동네가 넓어도 가벼워요."""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely.ops import triangulate
import mapbox_earcut as _ec
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import glbkit
from glbkit import Mesh, hexcol as H, tagged, tags_of, mesh_corner_normals, tree_mark, bush_mark
from dapdong_kit import M

ST = dict(plain=0, home=1, villa=2, shopup=3, aptf=4, aptb=5, glass=6, school=7, ware=8, shop=9, shutter=10, door=11, old=12, church=13, gate=14, wide=15, hanok=16)
SASH = dict(white=0, brown=1, black=2, silver=3, wood=4, green=5)
def V(x, y, z): return np.array([x, y, z], float)
def shade(c, k): return _keep(c, [float(v) * (1 - k) for v in c[:3]])
def tint(c, k): return _keep(c, [float(v) * (1 - k) + k for v in c[:3]])
def _keep(a, c):
    t = int(tags_of(a)); return c if t == 255 else tagged(c, t)


class Rnd:
    def __init__(s, seed): s.r = np.random.default_rng(seed)
    def u(s, a=0., b=1.): return float(s.r.uniform(a, b)) if b > a else (a + b) / 2
    def i(s, n): return int(s.r.integers(0, n))
    def pick(s, L): return L[s.i(len(L))]
    def ch(s, p): return s.r.random() < p


# ── 벽 모음 ──────────────────────────────────────────────────────────────────
class Facades:
    """벽 한 장 = 네 점 + 창 칸(u, v) + 칸 크기 + 모양. near: 가까이서만 그릴지"""
    def __init__(s): s.P, s.C, s.UV, s.S = [], [], [], []
    def quad(s, a, b, y0, y1, col, st=0, cw=3.0, ch=2.9, v0=0.0, seed=0, sash=0, opt=1, u0=0.0, n=None):
        """a → b (x, z) 로 선 벽, 바깥에서 볼 때 a 가 왼쪽. y0·y1 은 수 하나 또는 (a 쪽, b 쪽)."""
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < .02: return
        ya0, yb0 = y0 if isinstance(y0, tuple) else (y0, y0); ya1, yb1 = y1 if isinstance(y1, tuple) else (y1, y1)
        st = ST[st] if isinstance(st, str) else st
        if L < 1.15 and st not in (0, 9, 15): st = 0
        n = n or max(1, int(round(L / cw))); w = L / n; ym = max(ya0, yb0); f = lambda y, base: v0 + (y - base) / ch
        base = min(ya0, yb0)
        s.P.append([[a[0], ya0, a[1]], [b[0], yb0, b[1]], [b[0], yb1, b[1]], [a[0], ya1, a[1]]]); s.C.append(col)
        s.UV.append([[u0, f(ya0, base), w, ch], [u0 + n, f(yb0, base), w, ch], [u0 + n, f(yb1, base), w, ch], [u0, f(ya1, base), w, ch]]); s.S.append([st, seed % 251, SASH[sash] if isinstance(sash, str) else sash, opt])


def ring_cw(poly):
    """바깥 고리 점들을 '바깥에서 볼 때 왼쪽 → 오른쪽' 차례로"""
    c = np.array(poly.exterior.coords)[:-1]; a2 = np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
    return c if a2 < 0 else c[::-1]                       # 바깥 법선 = (-tz, tx)


def out_n(a, b): t = np.array([b[0] - a[0], b[1] - a[1]], float); t /= np.linalg.norm(t) + 1e-12; return np.array([-t[1], t[0]]), t


def cap(m, poly, y, col, hf=None):
    """평평한 윗면(다각형). hf(x, z) 를 주면 높이를 따라가요."""
    if poly.is_empty: return
    for p in ([poly] if poly.geom_type == "Polygon" else [g for g in poly.geoms if g.geom_type == "Polygon"]):
        rs = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]; v = np.concatenate(rs); e = np.cumsum([len(r) for r in rs]).astype(np.uint32)
        I = _ec.triangulate_float64(v[:, :2].astype(np.float64), e).reshape(-1, 3); n = len(m.p)
        for q in v: m.p.append(V(q[0], y if hf is None else hf(q[0], q[1]) + y, q[1])); m.c.append(col)
        for a, b, c in I:
            A, B, C_ = v[a], v[b], v[c]; up = (B[1] - A[1]) * (C_[0] - A[0]) - (B[0] - A[0]) * (C_[1] - A[1]); m.i += [n + a, n + b, n + c] if up > 0 else [n + a, n + c, n + b]


def obb(poly):
    """둘러싼 네모: (가운데, 긴 쪽 단위벡터, 긴 길이, 짧은 길이)"""
    r = np.array(poly.minimum_rotated_rectangle.exterior.coords)[:4]; e1, e2 = r[1] - r[0], r[2] - r[1]; l1, l2 = np.linalg.norm(e1), np.linalg.norm(e2)
    return (r.mean(0), e1 / max(l1, 1e-9), l1, l2) if l1 >= l2 else (r.mean(0), e2 / max(l2, 1e-9), l2, l1)


def cone_(m, x, z, y, r0, r1, h, col, n=8):
    """옆면만 있는 원통·원뿔 (r1 이 작으면 뾰족하게 닫혀요)"""
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1]; b = len(m.p); m.p += [V(x + r0 * math.cos(t), y, z + r0 * math.sin(t)) for t in a] + [V(x + r1 * math.cos(t), y + h, z + r1 * math.sin(t)) for t in a]; m.c += [col] * (2 * n)
    for i in range(n): j = (i + 1) % n; m.i += [b + i, b + n + i, b + n + j, b + i, b + n + j, b + j]
    if r1 > .05 and r1 < r0 * .5: m.p.append(V(x, y + h, z)); m.c.append(col); [m.i.extend([b + n + i, b + 2 * n, b + n + (i + 1) % n]) for i in range(n)]


class Fr:
    """돌린 네모 틀: x 는 t 쪽(오른쪽), z 는 바깥(n) 쪽"""
    def __init__(s, o, t, n=None): s.o = np.asarray(o, float); s.t = np.asarray(t, float); s.n = np.array([-s.t[1], s.t[0]]) if n is None else np.asarray(n, float)
    def uv(s, x, z): q = s.o + s.t * x + s.n * z; return float(q[0]), float(q[1])
    def p(s, x, y, z): q = s.o + s.t * x + s.n * z; return V(q[0], y, q[1])
    def yaw(s): return math.atan2(-s.t[1], s.t[0])           # 로컬 +x → t
    def face(s): return math.atan2(s.n[0], s.n[1])           # 간판처럼 +z 를 보는 판의 rotation.y
    def box(s, m, x0, x1, y0, y1, z0, z1, col, top=None, skip="d"):
        """상자. skip: 안 그릴 면 — d 바닥 · b 뒤(벽에 붙은 쪽) · t 위"""
        if x1 - x0 < 1e-3 or y1 - y0 < 1e-3 or z1 - z0 < 1e-3: return
        p = [s.p(x, y, z) for y in (y0, y1) for x, z in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]
        m.quad(p[0], p[1], p[5], p[4], col); m.quad(p[1], p[2], p[6], p[5], col); m.quad(p[3], p[0], p[4], p[7], col)
        if "b" not in skip: m.quad(p[2], p[3], p[7], p[6], col)
        if "t" not in skip: m.quad(p[4], p[5], p[6], p[7], col if top is None else top)
        if "d" not in skip: m.quad(p[3], p[2], p[1], p[0], col)
    def quad(s, m, pts, col): m.quad(*[s.p(*q) for q in pts], col)


# ── 색 ──────────────────────────────────────────────────────────────────────
BRICK = [M(c, "brick") for c in ("#8d4c3a", "#96543f", "#7f4536", "#a05f45", "#87503c")]
BRICK2 = [M(c, "rust") for c in ("#7a5344", "#8a6552", "#6d4a3f", "#94705a")]
STUC = [M(c, "stucco") for c in ("#e6dfcf", "#dcd6c8", "#efe9dc", "#d3cfc4", "#e2d3b8", "#cfd3d2", "#d9c7ad", "#c9c2b2", "#e9e4da")]
TILEW = [M(c, "gtile") for c in ("#cfcdc4", "#bdbab0", "#d8d2c2", "#b7b2a6", "#c9bda6")] + [M(c, "rtile") for c in ("#d9cdb2", "#cbbd9f", "#c6b79c", "#b99c80")]
PANEL = [M(c, "panel") for c in ("#c3c2bc", "#aeb1b1", "#d2cec4", "#9a9c9d", "#b8ad9e")] + [M(c, "vpanel") for c in ("#7f868b", "#5e656b", "#a9aeb0")]
PAINT = [M(c, "stucco") for c in ("#c9d8d4", "#e8cfc0", "#d7dcc0", "#c5cfdd", "#ead9a8", "#d9b9a4")]
CONC = M("#aaa79f", "stucco"); COPE = M("#c9c6bd", "stone"); URE = [M(c, "stucco") for c in ("#6b9b7d", "#5f9072", "#7aa68a", "#84a08c")]; ROOFC = [M(c, "stucco") for c in ("#a19f97", "#b3b0a6", "#8f8e88")]
TILER = [M(c, "tiles") for c in ("#96503e", "#84453a", "#4d6a87", "#5a7490", "#5f6467", "#775041", "#5a7d69", "#a5604a", "#6b6f70")]
SLATE = [M(c, "tiles") for c in ("#8c8b86", "#7d7f80", "#99958b")]
METAL = [M(c, "rib") for c in ("#8fa3ad", "#b4bbb9", "#6d8597", "#a7b19f", "#c9c6b8")]
PL = lambda c: M(c, "plain")
SIGNC = [("#c8332c", "#ffffff"), ("#1f5fa8", "#ffffff"), ("#f4f2ea", "#1e2a38"), ("#2e7d4f", "#ffffff"), ("#f1c232", "#3a2210"), ("#22262b", "#f3e7c6"), ("#ffffff", "#c8332c"), ("#e27a26", "#ffffff"), ("#5a3a26", "#f7e9cf"), ("#0f6f78", "#ffffff"), ("#f8f6f0", "#2e7d4f"), ("#7a2436", "#ffe9c9"), ("#ece6d6", "#5a3a26")]
SHOPN = ["분식", "김밥", "칼국수", "만두", "치킨", "통닭", "족발", "국밥", "해장국", "순대국", "중화요리", "돈가스", "커피", "찻집", "빵집", "떡집", "꽈배기", "과일", "채소", "반찬", "정육점", "생선", "건어물", "쌀상회", "슈퍼", "편의점", "마트", "약국", "의원", "치과", "한의원", "안경", "시계", "금은방", "사진관", "미용실", "이발관", "세탁소", "수선", "옷가게", "신발", "가방", "이불", "한복", "꽃집", "문구", "서점", "완구", "철물", "전기", "조명", "인테리어", "부동산", "열쇠 도장", "휴대폰", "컴퓨터", "자전거", "화장품", "그릇", "가구", "도배 장판", "호프", "식당", "횟집", "고기집", "죽집", "아이스크림", "여행사", "인쇄", "표구", "악기", "낚시", "페인트"]
UPN = ["피아노 학원", "태권도", "영어 학원", "수학 학원", "미술 학원", "당구장", "노래연습장", "PC방", "만화카페", "세무사", "법무사", "건축사", "치과", "한의원", "내과", "안과", "피부과", "요가", "헬스", "독서실", "기원", "스터디카페", "인쇄 기획", "여행사", "사진 스튜디오", "공방", "보험", "회계", "설계 사무소", "미용 학원"]


NCOL = {n: (SIGNC[(i * 7) % len(SIGNC)], SIGNC[(i * 7 + 4) % len(SIGNC)]) for i, n in enumerate(SHOPN + UPN)}


class Town:
    def __init__(s, seed=7, near=None):
        s.F, s.FN = Facades(), Facades()                                       # 벽(걷는 곳 지도에 들어감 / 먼 배경)
        s.G, s.GN, s.D = Mesh(), Mesh(), Mesh()                                # 땅·지붕·큰 물건 / 먼 배경 / 가까이서만 그리는 잔손질
        s.R = Rnd(seed); s.signs, s.lamps, s.shopglow, s.fences, s.cars, s.lines = [], [], [], [], [], []; s.nb = 0; s.solid = []; s.raster = []
        s.hf = None; s.near = near                                                          # near(x, z) → 0 자세히 · 1 조금 · 2 먼 곳
    # ── 작은 물건 ──
    def sign(s, fr, x, y, z, w, h, t, col, vertical=False, back=False, sub=None):
        if t in NCOL: col = NCOL[t][int(abs(x * 7 + y * 3)) % 2] if not sub else col
        bg, fg = col; q = fr.p(x, y, z); asp = round(math.log(w / h) / .16); it = {"at": [round(float(q[0]), 2), round(float(q[1]), 2), round(float(q[2]), 2)], "yaw": round(fr.face() + (math.pi if back else 0), 3), "w": round(w, 2), "h": round(h, 2), "t": t, "bg": bg, "fg": fg, "atlas": 1, "edge": "rgba(0,0,0,.18)", "k": f"{t}|{bg}|{asp}|{1 if vertical else 0}"}
        if vertical: it["vertical"] = 1
        if sub: it["s"] = sub
        s.signs.append(it)
    def ac(s, m, fr, x, y, z=.0):
        """벽에 매단 실외기"""
        c = PL(s.R.pick(("#e4e3dc", "#d6d5cd", "#c9c9c4"))); fr.box(m, x - .4, x + .4, y, y + .56, z + .06, z + .40, c, skip="b"); fr.quad(m, [(x - .33, y + .06, z + .405), (x + .13, y + .06, z + .405), (x + .13, y + .50, z + .405), (x - .33, y + .50, z + .405)], PL("#5b5e60")); fr.quad(m, [(x - .3, y - .05, z), (x - .3, y - .05, z + .42), (x + .3, y - .05, z + .42), (x + .3, y - .05, z)], PL("#8d8f8e"))
    def tank(s, m, x, z, y, kind=None):
        """옥상 물탱크: 노랑·파랑 플라스틱 통이나 스테인리스 통"""
        k = s.R.i(4) if kind is None else kind; r = s.R.u(.62, .9)
        fr = Fr((x, z), (1, 0)); fr.box(m, -r * .72, r * .72, y, y + .36, -r * .72, r * .72, PL("#8f908c"))
        if k == 3: cone_(m, x, z, y + .36, r, r, 1.45, PL("#c9cdce")); cone_(m, x, z, y + 1.81, r, .1, .25, PL("#b7bcbe"))
        else: c = PL(("#e0b53a", "#3f73b0", "#e9e7df")[k]); cone_(m, x, z, y + .36, r * .92, r, 1.05, c); cone_(m, x, z, y + 1.41, r, .15, .33, tint(c, .1))
    def stairhead(s, F, m, fr, x, z, y, col, seed, w=2.7, d=3.0, h=2.35):
        q = [fr.uv(x - w / 2, z - d / 2), fr.uv(x + w / 2, z - d / 2), fr.uv(x + w / 2, z + d / 2), fr.uv(x - w / 2, z + d / 2)]; pol = Polygon(q); r = ring_cw(pol)
        for k in range(4): F.quad(r[k], r[(k + 1) % 4], y, y + h, col, "gate" if k == 0 else "plain", cw=w, ch=h, seed=seed)
        cap(m, pol.buffer(.12, join_style=2), y + h, s.R.pick(ROOFC)); return pol
    def flat_roof(s, F, m, poly, y, col, det, seed, par=.85, clutter=True, green=None):
        """평지붕: 난간벽(바깥·안쪽·갓) + 옥탑·물탱크·실외기·화분·빨랫줄"""
        R = s.R; r = ring_cw(poly); n = len(r)
        for k in range(n): F.quad(r[k], r[(k + 1) % n], y, y + par, col, 0, ch=2.9, v0=4, seed=seed)
        rc = R.pick(URE) if (R.ch(.55) if green is None else green) else R.pick(ROOFC)
        if det >= 2: cap(m, poly, y + par * .55, rc); return
        inn = poly.buffer(-.18, join_style=2)
        if inn.is_empty or inn.geom_type != "Polygon": cap(m, poly, y + par, rc); return
        cap(m, inn, y + .02, rc); cap(m, poly.difference(inn), y + par, COPE)
        ri = ring_cw(inn)
        for k in range(len(ri)): F.quad(ri[(k + 1) % len(ri)], ri[k], y, y + par, shade(col, .06), 0, v0=4, seed=seed)
        if det >= 2 or not clutter: return
        c, t, L, W = obb(poly); fr = Fr(c, t)
        if min(L, W) > 6.5:
            sx, sz = R.pick((-1, 1)) * (L / 2 - 2.3), R.pick((-1, 1)) * (W / 2 - 2.4)
            if inn.contains(Point(fr.uv(sx, sz)).buffer(1.7)):
                pol = s.stairhead(F, m, fr, sx, sz, y + .02, R.pick((col, STUC[2], CONC)), seed)
                if R.ch(.5): q = pol.centroid; s.tank(m, q.x, q.y, y + 2.4)
        for _ in range(R.i(3) + (1 if L * W > 90 else 0)):
            x, z = R.u(-L / 2 + 1.3, L / 2 - 1.3), R.u(-W / 2 + 1.3, W / 2 - 1.3); q = fr.uv(x, z)
            if not inn.contains(Point(q).buffer(1.0)): continue
            k = R.i(6)
            if k < 2: s.tank(m, q[0], q[1], y)
            elif k == 2: s_ = Fr(q, t); [s_.box(m, -.45 + j * 1.0, .45 + j * 1.0, y + .1, y + .8, -.2, .2, PL("#d9d8d0")) for j in range(1 + R.i(3))]
            elif k == 3 and det == 0:                                          # 빨랫줄
                s_ = Fr(q, t)
                for e in (-1.4, 1.4): s_.box(s.D, e - .02, e + .02, y, y + 1.7, -.02, .02, PL("#9aa0a2"))
                for j in range(5): w = R.u(.3, .5); x0 = -1.2 + j * .5; s_.quad(s.D, [(x0, y + 1.65 - R.u(.5, .9), 0), (x0 + w, y + 1.65 - R.u(.5, .9), .02), (x0 + w, y + 1.65, 0), (x0, y + 1.65, 0)], PL(R.pick(("#e9e6dc", "#7f9cc0", "#c26a5a", "#d9c06a", "#8fae8c", "#4c5563"))))
            elif k == 4 and det == 0:                                          # 옥상 화분·텃밭 상자
                s_ = Fr(q, t)
                for j in range(3): s_.box(m, -.9 + j * .65, -.4 + j * .65, y, y + .32, -.22, .22, PL(R.pick(("#7a4a34", "#3f3f3d", "#8a5c40")))); bq = s_.uv(-.65 + j * .65, 0); bush_mark(m, bq[0], y + .3, bq[1], .24, "shrub", 1.1)
            else: s_ = Fr(q, t); s_.box(m, -.9, .9, y, y + 1.7, -.7, .7, PL(R.pick(("#b9bcb6", "#7d9aa8", "#a7a79e"))), top=PL("#8a9296"))
    def tile_roof(s, m, poly, y, col, rise=None, over=.45, hip=True, wall=None, F=None, seed=0):
        """모임지붕(hip) 또는 박공지붕: 네모에 가까운 집에. 처마가 over 만큼 나와요."""
        c, t, L, W = obb(poly); fr = Fr(c, t); a, b = L / 2 + over, W / 2 + over; h = rise or W * .28; e = y - over * h / (W / 2) * .5; rr = max(.05, (L - W) / 2 + over * .3) if hip else a
        A, B, C_, D_ = (-a, e, -b), (a, e, -b), (a, e, b), (-a, e, b); P, Q = (-rr, y + h, 0), (rr, y + h, 0)
        fr.quad(m, [B, A, P, Q], col); fr.quad(m, [D_, C_, Q, P], col)
        if hip: m.tri(fr.p(*A), fr.p(*D_), fr.p(*P), shade(col, .04)); m.tri(fr.p(*C_), fr.p(*B), fr.p(*Q), shade(col, .04))
        elif F is not None:
            for sx in (-1, 1):
                p0, p1 = fr.uv(sx * L / 2, -sx * -W / 2), fr.uv(sx * L / 2, sx * -W / 2); g = [fr.p(sx * L / 2, y, -W / 2), fr.p(sx * L / 2, y, W / 2), fr.p(sx * L / 2, y + h * .98, 0)]; m.tri(*g, wall)
        und = PL("#cfcabd")
        for u, v in ((A, B), (B, C_), (C_, D_), (D_, A)): fr.quad(m, [u, v, (v[0], v[1] - .16, v[2]), (u[0], u[1] - .16, u[2])], und)
        fr.quad(m, [(-a, e - .16, -b), (a, e - .16, -b), (a, e - .16, b), (-a, e - .16, b)], shade(und, .3))
        fr.box(m, -rr, rr, y + h - .02, y + h + .13, -.11, .11, shade(col, .25))
    def pipes(s, m, fr, L, y0, y1):
        """벽을 타고 내려오는 빗물관과 노란 가스관"""
        R = s.R
        if R.ch(.75): x = R.pick((-L / 2 + .25, L / 2 - .25)); fr.box(m, x - .05, x + .05, y0, y1, .0, .1, PL(R.pick(("#8f8f8a", "#5a4a40", "#c9c7bf"))), skip="bdt")
        if R.ch(.45): x = R.u(-L / 2 + .5, L / 2 - .5); fr.box(m, x - .025, x + .025, y0 + .3, y1 - 1.0, .02, .07, PL("#d8a92e"), skip="bdt"); fr.box(m, x - .15, x + .17, y0 + .9, y0 + 1.25, .02, .2, PL("#c9c6bc"), skip="b")
    # ── 건물 ──
    def shopfront(s, F, fr, L, y0, h0, wall, seed, det, market=False, entr=True, hf=None, lift=.05):
        """1층 가게 줄: 유리 가게·셔터·드나드는 문 + 간판 + 차양. fr: 벽 가운데(바깥을 보는 틀), L: 벽 길이"""
        R = s.R; x = -L / 2; units = []; ew = 1.5 if entr and L > 7.5 else 0; ex = R.pick((0, 1))
        rest = L - ew; n = max(1, int(round(rest / R.u(3.6, 5.4)))); w = rest / n; order = [("e", ew)] if ew and ex == 0 else []
        order += [("s", w)] * n; order += [("e", ew)] if ew and ex == 1 else []
        for kind, ww in order:
            a, b = fr.uv(x, 0), fr.uv(x + ww, 0); g = .16 if ww > 2 else .05; pa, pb = fr.uv(x + g, 0), fr.uv(x + ww - g, 0); yt = y0 + h0
            yb = y0 if hf is None else min(y0, max(hf(*fr.uv(x + g, .3)), hf(*fr.uv(x + ww - g, .3))) + lift)           # 비탈길: 가게마다 바닥을 길 높이에 맞춰요
            F.quad(a, pa, yb - .5, yt, wall, 0, ch=2.9, seed=seed); F.quad(pb, b, yb - .5, yt, wall, 0, ch=2.9, seed=seed); F.quad(pa, pb, yb - .6, yb, shade(CONC, .1), 0, seed=seed); hh = yt - yb; hg = min(hh, 3.7)
            if hh > hg + .05: F.quad(pa, pb, yb + hg, yt, wall, 0, v0=1, ch=2.9, seed=seed)
            if kind == "e": F.quad(pa, pb, yb, yb + hg, wall, "door", cw=ww, ch=hg, seed=seed + 7, sash=R.pick(("silver", "black", "brown")))
            else:
                shut = R.ch(.13 if not market else .06); nc = max(1, int(round((ww - 2 * g) / 1.45))); F.quad(pa, pb, yb, yb + hg, wall if not shut else M("#8c8f8f", "plain"), "shutter" if shut else "shop", n=nc if not shut else 1, ch=hg, seed=seed + len(units) * 13 + 3, sash=R.pick(("silver", "black", "silver", "white", "wood", "brown")), opt=nc)
                units.append((x + g, x + ww - g, shut, yb, hg))
            x += ww
        if det >= 2: return
        for x0, x1, shut, yb, hg in units:
            col = R.pick(SIGNC); t = R.pick(SHOPN); hs = R.u(.62, .86); ys = yb + hg - hs - .06; wd = x1 - x0; pc = PL(col[0])
            fr.box(s.D if det else s.G, x0 - .04, x1 + .04, ys, ys + hs, .02, .16, shade(pc, .12) if R.ch(.8) else PL("#d9d6cc"), skip="b"); s.sign(fr, (x0 + x1) / 2, ys + hs / 2, .172, wd * .98, hs * .94, t, col)
            q = fr.p((x0 + x1) / 2, ys - .1, .5); s.shopglow.append([round(float(v), 2) for v in q])
            if not shut and R.ch(.30 if not market else .6):                    # 접이식 차양
                ac = R.pick(("#c8453a", "#2f6b4a", "#2d5b8c", "#d9b03c", "#e8e4d8", "#7a4a34")); d = R.u(.8, 1.25); y = ys - .04; k = max(2, int(wd / .55)); c1, c2 = PL(ac), PL("#efeade") if R.ch(.6) else PL(ac)
                for j in range(k): u0, u1 = x0 + wd * j / k, x0 + wd * (j + 1) / k; cc = c1 if j % 2 else c2; fr.quad(s.D, [(u0, y - .42, d), (u1, y - .42, d), (u1, y, .05), (u0, y, .05)], cc); fr.quad(s.D, [(u0, y - .62, d), (u1, y - .62, d), (u1, y - .42, d), (u0, y - .42, d)], cc)
            if det == 0:
                if R.ch(.33 if not market else .85): s.goods(fr, x0, x1, yb - lift + .02, market)
                if R.ch(.25): fr.box(s.D, x0 + .1, x0 + .55, yb - lift + .02, yb + .95, .35, .75, PL(R.pick(("#efece2", "#c8332c", "#2a2d31"))))                       # 입간판
    def goods(s, fr, x0, x1, y0, market=False):
        """가게 앞 물건: 과일 상자·화분·평상·플라스틱 의자"""
        R = s.R; k = R.i(5) if not market else R.i(2); m = s.D
        if k <= 1:
            n = max(2, int((x1 - x0) / .78)); z0 = .35
            for j in range(n):
                xx = x0 + .1 + j * .76
                for r_ in range(2):
                    yt = y0 + .42 + .18 * (1 - r_); zz = z0 + r_ * .52; fr.box(m, xx, xx + .66, y0 + .02, yt, zz, zz + .48, PL(R.pick(("#3f7f5a", "#c9c5b6", "#a3563f", "#8a6a48"))), skip="db"); c = PL(R.pick(("#d9742a", "#c8372e", "#e6bf3a", "#6f9a3c", "#8d3a54", "#efe9da", "#4f7a34")))
                    for i in range(3): u = xx + .13 + .2 * i; q = fr.uv(u, zz + .24); cone_(m, q[0], q[1], yt - .02, .19, .06, .15, shade(c, R.u(0, .18)), n=5)
        elif k == 2:
            for j in range(3 + R.i(3)): xx = x0 + .4 + j * .55; q = fr.uv(xx, .5); m.cyl(q, .15, .2, y0 + .02, y0 + .36, PL(R.pick(("#8a4b34", "#3f4245", "#d9d4c6"))), seg=7); bush_mark(m, q[0], y0 + .34, q[1], R.u(.2, .32), "shrub", 1.2)
        elif k == 3:
            c = PL(R.pick(("#2f6db0", "#c8332c", "#3c8a55")))
            for j in range(2): fr.box(m, x0 + .5 + j * 1.1, x0 + .92 + j * 1.1, y0 + .38, y0 + .43, .5, .92, c); fr.box(m, x0 + .5 + j * 1.1, x0 + .92 + j * 1.1, y0 + .43, y0 + .82, .5, .54, c); [fr.box(m, x0 + .5 + j * 1.1 + a, x0 + .54 + j * 1.1 + a, y0, y0 + .38, b_, b_ + .04, c) for a in (0, .38) for b_ in (.5, .88)]
        else: fr.box(m, x0 + .3, min(x1, x0 + 2.0), y0 + .32, y0 + .42, .3, 1.35, PL("#b98a55")); [fr.box(m, x0 + .35 + a, x0 + .43 + a, y0, y0 + .32, b_, b_ + .08, PL("#7a5736")) for a in (0, 1.5) for b_ in (.35, 1.2)]
    def building(s, poly, y0, kind, floors, fronts, seed, det=0, ylo=None, zone="town"):
        """poly: 바닥 모양, y0: 1층 바닥, fronts[k]: 고리 k 번째 변이 보는 길(0 없음·1 골목·2 큰길·3 시장), ylo: 가장 낮은 땅"""
        R = s.R; far = det >= 2; F = s.FN if det >= 2 else s.F; m = s.GN if det >= 2 else s.G; r = ring_cw(poly); n = len(r); ylo = y0 if ylo is None else ylo; s.nb += 1
        Ls = [math.hypot(*(r[(k + 1) % n] - r[k])) for k in range(n)]; main = max(range(n), key=lambda k: (fronts[k], Ls[k])); hf = 2.9
        if kind == "shop":
            old = floors <= 3 and R.ch(.5); wall = R.pick(R.pick((BRICK, STUC, TILEW, TILEW, PANEL, BRICK2, STUC, PAINT if old else PANEL))); side = wall if R.ch(.55) else R.pick((STUC[3], CONC, BRICK[4], STUC[7])); h0 = R.u(3.45, 3.95) if zone != "market" else 3.45; hf = R.u(3.0, 3.35) if zone != "market" else 2.95; sash = R.pick(("silver", "black", "white", "brown", "silver")); up = "old" if old else R.pick(("shopup", "shopup", "shopup", "home", "villa"))
            if floors >= 5 and R.ch(.3): up = "glass"; sash = "silver"
            H_ = y0 + h0 + (floors - 1) * hf
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; f = fronts[k]; c = wall if f else side; L = Ls[k]
                sf = f and L > 2.6 and not (k != main and R.ch(.25))
                if ylo < y0 - .02 and not (sf and det < 2): F.quad(a, b, ylo - .4, y0, shade(CONC, .1), 0, seed=seed)
                nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn)
                if sf: s.shopfront(F, fr, L, y0, h0, c, seed + k * 31, det, market=f == 3, hf=s.hf if det < 2 else None, lift=.17 if f == 2 else .06)
                else: F.quad(a, b, y0, y0 + h0, c, "home" if L > 3 and R.ch(.5) and det < 3 else "plain", cw=3.1, ch=h0, seed=seed + k, sash=sash)
                if floors > 1: F.quad(a, b, y0 + h0, H_, c, up if f else ("home" if R.ch(.8) else "plain"), cw=R.u(2.5, 3.3) if f and up != "glass" else 1.6 if f else 3.2, ch=hf, v0=1, seed=seed + k * 7, sash=sash)
                if det == 0 and f and floors > 1:
                    for fl in range(1, floors):
                        if R.ch(.40) and L > 4.5: w = min(L - .8, R.u(2.4, 4.2)); col = R.pick(SIGNC); xx = R.u(-L / 2 + w / 2 + .3, L / 2 - w / 2 - .3); yy = y0 + h0 + (fl - 1) * hf + .36; fr.box(s.D, xx - w / 2, xx + w / 2, yy - .3, yy + .3, .02, .12, shade(PL(col[0]), .1), skip="b"); s.sign(fr, xx, yy, .13, w * .97, .56, R.pick(UPN), col)
                        elif R.ch(.35): s.ac(s.D, fr, R.u(-L / 2 + .7, L / 2 - .7), y0 + h0 + (fl - 1) * hf + .1)
                    if R.ch(.45) and L > 4 and zone != "market":                                    # 벽에서 튀어나온 세로 간판
                        col = R.pick(SIGNC); hh = min((floors - 1) * hf - .3, R.u(1.8, 3.4)); xs = R.pick((-1, 1)) * (L / 2 - .45); yb = y0 + h0 + .25; fr.box(s.D, xs - .1, xs + .1, yb, yb + hh, .18, .98, PL(col[0]), skip=""); t2 = Fr(fr.uv(xs, .58), -fr.n, fr.t)
                        tx = R.pick([q for q in SHOPN + UPN if 2 <= len(q) <= 4 and " " not in q]); s.sign(t2, 0, yb + hh / 2, .105, .76, hh * .96, tx, col, vertical=True); s.sign(t2, 0, yb + hh / 2, -.105, .76, hh * .96, tx, col, vertical=True, back=True)
                elif det == 0 and not f and L > 4: s.pipes(s.D, fr, L, y0, H_); (R.ch(.5) and s.ac(s.D, fr, R.u(-L / 2 + 1, L / 2 - 1), y0 + h0 + .2))
            s.flat_roof(F, m, poly, H_, wall, det, seed); top = H_ + .85
        elif kind == "villa":
            wall = R.pick(R.pick((BRICK, BRICK, STUC, PANEL, BRICK2, TILEW))); w2 = R.pick((wall, STUC[2], PANEL[0], wall)); h0 = 2.7; hf = 2.85; sash = R.pick(("white", "brown", "black", "white")); pil = det == 0 and Ls[main] > 8 and R.ch(.7) and n <= 6; H_ = y0 + h0 + (floors - 1) * hf
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; f = fronts[k]; L = Ls[k]; nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn)
                if ylo < y0 - .02: F.quad(a, b, ylo - .4, y0, CONC, 0, seed=seed)
                if pil and k == main:                                          # 1층 주차장(필로티)
                    d = 5.2; nb = max(2, int(round(L / 3.6)))
                    for j in range(nb + 1): xx = -L / 2 + .2 + (L - .4) * j / nb; fr.box(m, xx - .2, xx + .2, y0, y0 + h0, -.42, -.02, STUC[3])
                    aa, bb = fr.uv(-L / 2, -d), fr.uv(L / 2, -d); F.quad(aa, bb, y0, y0 + h0, shade(STUC[3], .2), "door", n=nb, ch=h0, seed=seed)
                    fr.quad(m, [(-L / 2, y0 + h0 - .02, 0), (L / 2, y0 + h0 - .02, 0), (L / 2, y0 + h0 - .02, -d), (-L / 2, y0 + h0 - .02, -d)], shade(STUC[2], .15)); fr.quad(m, [(-L / 2, y0 + .02, 0), (L / 2, y0 + .02, 0), (L / 2, y0 + .02, -d), (-L / 2, y0 + .02, -d)], M("#8d8d88", "stucco"))
                    F.quad(a, b, y0 + h0 - .45, y0 + h0, wall, 0, v0=1, seed=seed)
                    for j in range(nb):
                        if R.ch(.45): q = fr.uv(-L / 2 + .2 + (L - .4) * (j + .5) / nb, -2.7); s.cars.append([q[0], y0 + .02, q[1], fr.yaw() + math.pi / 2])
                else: F.quad(a, b, y0, y0 + h0, wall if f else w2, "home" if L > 2.6 else "plain", cw=3.0, ch=h0, seed=seed + k, sash=sash)
                if f and not pil and k == main and L > 3: xx = R.u(-L / 2 + 1.2, L / 2 - 1.2); fr.box(s.D, xx - 1.0, xx + 1.0, y0 + 2.35, y0 + 2.5, .0, .9, STUC[3]); F.quad(fr.uv(xx - .8, .03), fr.uv(xx + .8, .03), y0, y0 + 2.6, wall, "door", n=1, ch=2.6, seed=seed + 5, sash="silver")
                F.quad(a, b, y0 + h0, H_, wall if f or k == main else w2, "villa" if (f or k == main or R.ch(.3)) and L > 5 else "home", cw=3.3 if f else 3.1, ch=hf, v0=1, seed=seed + k * 5, sash=sash)
                if det == 0: s.pipes(s.D, fr, L, y0, H_); [s.ac(s.D, fr, R.u(-L / 2 + .7, L / 2 - .7), y0 + h0 + j * hf + .05) for j in range(floors - 1) if L > 4 and R.ch(.3)]
            s.flat_roof(F, m, poly, H_, wall, det, seed, par=1.0); top = H_ + 1
        elif kind in ("house", "house2"):
            fl = 2 if kind == "house2" else 1; wall = R.pick(R.pick((BRICK, BRICK, STUC, PAINT, BRICK2))); sash = R.pick(("brown", "white", "white", "brown", "black")); h0 = 2.95; H_ = y0 + .3 + h0 + (fl - 1) * 2.8
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; F.quad(a, b, ylo - .4, y0 + .3, CONC, 0, seed=seed); L = Ls[k]
                F.quad(a, b, y0 + .3, y0 + .3 + h0, wall, "home" if L > 2.4 else "plain", cw=2.9, ch=h0, seed=seed + k * 3, sash=sash, v0=0)
                if fl > 1: F.quad(a, b, y0 + .3 + h0, H_, wall if R.ch(.8) else STUC[2], "villa" if k == main and L > 5 else "home", cw=3.0, ch=2.8, v0=1, seed=seed + k * 11, sash=sash)
                if k == main and det < 2: nn, t = out_n(a, b); fr = Fr((a + b) / 2, t, nn); F.quad(fr.uv(-.6, .03), fr.uv(.6, .03), y0 + .3, y0 + 2.55, wall, "gate", n=1, ch=2.25, seed=seed, sash=R.pick(("wood", "brown", "silver"))); fr.box(m, -.8, .8, y0 - .1, y0 + .16, .0, .7, COPE)
            c, t, L, W = obb(poly)
            if poly.area / (L * W) > .93 and R.ch(.46): s.tile_roof(m, poly, H_, R.pick(TILER), hip=True); top = H_ + W * .28
            else: cap(m, poly.buffer(.35, join_style=2), H_ + .16, R.pick(URE + ROOFC)); s._band(F, poly.buffer(.35, join_style=2), H_ - .06, H_ + .16, COPE); s.flat_roof(F, m, poly, H_ + .16, wall, max(det, 1) if det else 0, seed, par=.55); top = H_ + .7
        elif kind == "shack":                                                  # 슬레이트·함석 지붕의 낮은 옛집
            wall = R.pick(R.pick((STUC, PAINT, BRICK2))); H_ = y0 + R.u(2.5, 2.9)
            for k in range(n): F.quad(r[k], r[(k + 1) % n], ylo - .3, H_, wall, "home" if Ls[k] > 2.4 else "plain", cw=2.7, ch=H_ - ylo + .3, seed=seed + k, sash=R.pick(("wood", "brown", "white")))
            s.tile_roof(m, poly, H_, R.pick(SLATE + TILER[2:5]), rise=max(.8, obb(poly)[3] * .2), over=.35, hip=False, wall=wall, F=F); top = H_ + 1.2
        elif kind == "apt":
            wall = M(R.pick(("#e6e1d5", "#ece8de", "#dcd9d0", "#e3ded6")), "stucco"); acc = M(R.pick(("#b98a6a", "#8fa4ad", "#9fae95", "#c2a27c")), "stucco"); hf = 2.8; H_ = y0 + floors * hf + .4; c, t, L, W = obb(poly); lng = []
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; nn, tt = out_n(a, b); LL = Ls[k]; longs = LL > W * 1.15; front = longs and (nn[1] > .05 or (abs(nn[1]) <= .05 and nn[0] < 0))
                F.quad(a, b, ylo - .6, y0 + .4, CONC, 0, seed=seed); F.quad(a, b, y0 + .4, H_, wall, "aptf" if front else "aptb" if longs else "plain", cw=3.6 if front else 3.0, ch=hf, seed=seed + k, sash="white" if front else "silver")
                if not longs and LL > 6 and det < 3: fr = Fr((a + b) / 2, tt, nn); F.quad(fr.uv(-LL / 2, .02), fr.uv(-LL / 2 + 1.4, .02), y0 + .4, H_, acc, 0, v0=1, seed=seed); lng.append((fr, LL))
            for fr, LL in lng[:2]: s.sign(fr, .5, H_ - 4.2, .06, min(5.5, LL * .5), 3.4, str(100 + seed % 9 + 1), ("#e6e1d5", "#3f4a55"))
            s.flat_roof(F, m, poly, H_, wall, max(1, det), seed, par=1.2, clutter=False, green=False); fr = Fr(c, t); k_ = max(1, int(L / 22))
            for j in range(k_): xx = -L / 2 + L * (j + .5) / k_; s.stairhead(F, m, fr, xx, 0, H_, wall, seed, w=5.5, d=min(W - 1, 5), h=3.6)
            top = H_ + 4
        elif kind in ("tower", "aptt"):                                        # 새 도시의 높은 건물: tower 유리 사무실 · aptt 고층 아파트
            c, t, L, W = obb(poly); apt = kind == "aptt"; hf = 2.95 if apt else 3.85; pf = 0 if floors < 7 else (1 if apt else 2) + (1 if poly.area > 1200 else 0); h0 = 4.6; yp = y0 + (h0 + (pf - 1) * 4.2 if pf else 0); H_ = yp + max(1, floors - pf) * hf
            wall = M(R.pick(("#e9e8e3", "#dfe0dc", "#e6e1d6", "#d6dadb", "#ece9e1")), "stucco") if apt else R.pick([M(c_, "panel") for c_ in ("#7d8f9b", "#5f7685", "#8b979b", "#6d7f78", "#4f606c", "#9aa4a6")]); acc = M(R.pick(("#7f8b93", "#a58a72", "#5d6f7c", "#8d7f72", "#6f8791")), "stucco"); pod = R.pick(PANEL[:5])
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; LL = Ls[k]; nn, tt = out_n(a, b); fr = Fr((a + b) / 2, tt, nn)
                if ylo < y0 - .02: F.quad(a, b, ylo - .5, y0, shade(CONC, .1), 0, seed=seed)
                if pf:
                    if fronts[k] and LL > 5 and det < 3 and apt: s.shopfront(F, fr, LL, y0, h0, pod, seed + k * 31, max(det, 1), hf=None)
                    else: F.quad(a, b, y0, y0 + h0, pod, "wide" if LL > 3 else 0, cw=2.6, ch=h0, seed=seed + k, sash="black", opt=max(1, int(round(LL / 2.6))))
                    if pf > 1: F.quad(a, b, y0 + h0, yp, pod, "glass", cw=1.7, ch=4.2, v0=1, seed=seed + k, sash="silver")
                if not apt: F.quad(a, b, yp, H_, wall, "glass", cw=R.pick((1.5, 1.7)), ch=hf, v0=1, seed=seed + k * 3, sash=R.pick(("silver", "black")))
                elif LL > 13:                                                  # 가운데는 베란다 창, 양 끝은 짙은 띠와 작은 창
                    e = min(3.4, LL * .16); p1, p2 = fr.uv(-LL / 2 + e, 0), fr.uv(LL / 2 - e, 0); F.quad(a, p1, yp, H_, acc, "home", cw=e, ch=hf, v0=1, seed=seed + k, sash="silver"); F.quad(p1, p2, yp, H_, wall, "aptf", cw=3.5, ch=hf, v0=1, seed=seed + k * 3, sash="silver"); F.quad(p2, b, yp, H_, acc, "home", cw=e, ch=hf, v0=1, seed=seed + k + 9, sash="silver")
                else: F.quad(a, b, yp, H_, wall if LL > 5 else acc, "aptb" if LL > 5 else "home", cw=3.0, ch=hf, v0=1, seed=seed + k * 3, sash="silver")
                if det < 3 and pf and LL > 8: fr.box(m, -LL / 2, LL / 2, yp - .35, yp + .1, .0, .7 if fronts[k] else .25, COPE, skip="b")
            s.flat_roof(F, m, poly, H_, shade(wall, .06), max(1, det), seed, par=1.5, clutter=False, green=False); fr = Fr(c, t); q = poly.buffer(-min(4.0, W * .22), join_style=2)
            if q.geom_type == "Polygon" and q.area > 30: rr = ring_cw(q); hh = 4.5 if floors < 30 else 8.5; [F.quad(rr[k], rr[(k + 1) % len(rr)], H_, H_ + hh, shade(wall, .1), 0, v0=2, seed=seed) for k in range(len(rr))]; cap(m, q, H_ + hh, R.pick(ROOFC)); top = H_ + hh
            else: top = H_ + 1.5
            if floors > 25: m.cyl((c[0], c[1]), .12, .08, top, top + 6, PL("#c9cdcc"), seg=6); s.lamps_red = getattr(s, "lamps_red", []) + [[c[0], top + 6, c[1]]]
        elif kind == "school":
            wall = R.pick((M("#e7dcc6", "stucco"), M("#d9c3a6", "stucco"), BRICK[3], M("#e9e6dc", "stucco"))); hf = 3.4; H_ = y0 + floors * hf
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; F.quad(a, b, ylo - .6, y0, CONC, 0, seed=seed); F.quad(a, b, y0, H_, wall, "school" if Ls[k] > 9 else "plain", cw=3.9, ch=hf, seed=seed + k, sash="white")
            s.flat_roof(F, m, poly, H_, wall, max(1, det), seed, clutter=False); top = H_ + .8
        elif kind == "church":
            wall = R.pick((BRICK[0], BRICK[3], STUC[2])); H_ = y0 + max(2, floors) * 3.2; c, t, L, W = obb(poly)
            for k in range(n): F.quad(r[k], r[(k + 1) % n], ylo - .5, H_, wall, "church" if Ls[k] > 4 else 0, cw=3.4, ch=(H_ - ylo + .5) / max(1, floors - 1), seed=seed + k, sash="white")
            if poly.area / (L * W) > .8: s.tile_roof(m, poly, H_, TILER[4], rise=W * .33, hip=False, wall=wall, F=F)
            else: s.flat_roof(F, m, poly, H_, wall, 1, seed, clutter=False)
            fr = Fr(c, t); q = [fr.uv(L / 2 - 4, -2), fr.uv(L / 2, -2), fr.uv(L / 2, 2), fr.uv(L / 2 - 4, 2)]; tw = Polygon(q); rr = ring_cw(tw); yt = H_ + 7
            for k in range(4): F.quad(rr[k], rr[(k + 1) % 4], y0, yt, wall, "church", cw=4, ch=4.2, seed=seed, sash="white")
            cc = tw.centroid; m.cyl((cc.x, cc.y), 2.5, .06, yt, yt + 5.5, PL("#5b6468"), seg=4); m.box((cc.x, yt + 5.3, cc.y), (.16, 2.2, .16), PL("#d23b30")); fr2 = Fr((cc.x, cc.y), fr.t); fr2.box(m, -.62, .62, yt + 6.6, yt + 6.76, -.08, .08, PL("#d23b30")); s.lamps_red = getattr(s, "lamps_red", []) + [[cc.x, yt + 6.7, cc.y]]; top = yt + 7
        elif kind == "ware":
            wall = R.pick(METAL + [CONC]); H_ = y0 + max(4.5, floors * 3.2); c, t, L, W = obb(poly)
            for k in range(n): f = fronts[k]; F.quad(r[k], r[(k + 1) % n], ylo - .4, H_, wall, "shutter" if f and Ls[k] < 9 and R.ch(.6) else "ware" if Ls[k] > 5 else 0, cw=4.5, ch=H_ - ylo + .4, seed=seed + k, sash="silver")
            if poly.area / (L * W) > .92: s.tile_roof(m, poly, H_, R.pick(METAL), rise=W * .14, over=.3, hip=False, wall=wall, F=F)
            else: s.flat_roof(F, m, poly, H_, wall, 1, seed, par=.5, clutter=False)
            top = H_ + 2
        elif kind == "public":                                                 # 관공서·큰 병원·공연장
            wall = R.pick(PANEL[:5] + [STUC[2]]); hf = 3.7; H_ = y0 + floors * hf
            for k in range(n):
                a, b = r[k], r[(k + 1) % n]; F.quad(a, b, ylo - .5, y0, shade(CONC, .1), 0, seed=seed); F.quad(a, b, y0, y0 + hf, wall, "wide" if fronts[k] else "shopup", cw=2.4 if fronts[k] else 3.4, ch=hf, seed=seed + k, sash="silver", opt=max(1, int(round(Ls[k] / 2.4))))
                if floors > 1: F.quad(a, b, y0 + hf, H_, wall, "shopup", cw=3.4, ch=hf, v0=1, seed=seed + k * 3, sash="black")
            s.flat_roof(F, m, poly, H_, wall, det, seed); top = H_ + 1
        elif kind == "hanok":                                                  # 한옥: 기단 · 나무 기둥 벽 · 기와지붕
            c, t, L, W = obb(poly); fr = Fr(c, t); q = Polygon([fr.uv(-L / 2 + .9, -W / 2 + .9), fr.uv(L / 2 - .9, -W / 2 + .9), fr.uv(L / 2 - .9, W / 2 - .9), fr.uv(-L / 2 + .9, W / 2 - .9)]); b0 = y0 + .45; H_ = b0 + 2.75; bs = M("#a8a294", "ashlar")
            fr.box(m, -L / 2 + .2, L / 2 - .2, ylo - .3, b0, -W / 2 + .2, W / 2 - .2, bs, top=M("#c6c0b2", "stone")); rr = ring_cw(q)
            for k in range(4): F.quad(rr[k], rr[(k + 1) % 4], b0, H_, M("#3a2417", "hwood"), "hanok", cw=2.5, ch=2.75, seed=seed + k)
            s.tile_roof(m, q, H_ + .05, M("#54585a", "tiles"), rise=(W - 1.8) * .34, over=1.15, hip=True); top = H_ + W * .34
        elif kind == "roof":                                                   # 기둥 위 지붕만(주유소·주차장)
            H_ = y0 + 4.6; cap(m, poly, H_ + .5, PL("#dfe2e0")); s._band(F, poly, H_, H_ + .5, PL(R.pick(("#2f6db0", "#c8453a", "#e3e4e0")))); cap(m, poly, H_, PL("#c9cbc8"))
            c, t, L, W = obb(poly); fr = Fr(c, t)
            for sx in (-1, 1):
                for sz in (-1, 1): q = fr.uv(sx * L * .36, sz * W * .32); m.cyl(q, .18, .18, y0 - .3, H_, PL("#d3d5d2"), seg=8)
            top = H_ + .5
        s.raster.append((np.array(poly.exterior.coords), top)); return top
    def _band(s, F, poly, y0, y1, col):
        r = ring_cw(poly)
        for k in range(len(r)): F.quad(r[k], r[(k + 1) % len(r)], y0, y1, col, 0, v0=4)
    def lot_wall(s, pts, hf, h, col, det=0, gate=None, seed=0):
        """집 담: 꺾은선 pts. gate = (몇 번째 변, 자리 0~1, 너비)"""
        for k in range(len(pts) - 1):
            a, b = np.array(pts[k], float), np.array(pts[k + 1], float); L = np.linalg.norm(b - a)
            if L < .5: continue
            t = (b - a) / L; nn = np.array([-t[1], t[0]]); segs = [(0, L)]
            if gate and gate[0] == k and L > gate[2] + .8:
                g0 = np.clip(gate[1] * L, .3, L - gate[2] - .3); segs = [(0, g0), (g0 + gate[2], L)]; fr = Fr(a + t * (g0 + gate[2] / 2), t, nn); w = gate[2]; yy = hf(*fr.uv(0, 0))
                gc = PL(s.R.pick(("#2f5f49", "#6b4630", "#3a4a5c", "#8a3b30", "#4b4f52", "#b0a58c")))
                for x in (-w / 2, w / 2): fr.box(s.G, x - .16, x + .16, yy - .3, yy + 2.25, -.16, .16, col)
                for x0, x1 in ((-w / 2 + .16, -.01), (.01, w / 2 - .16)): fr.box(s.G, x0, x1, yy + .05, yy + 1.9, -.04, .04, gc); fr.box(s.D, x0 + .1, x1 - .1, yy + .3, yy + .9, .04, .055, tint(gc, .12)); fr.box(s.D, x0 + .1, x1 - .1, yy + 1.05, yy + 1.7, .04, .055, tint(gc, .12))
                fr.box(s.G, -w / 2 - .35, w / 2 + .35, yy + 2.25, yy + 2.42, -.45, .45, s.R.pick(TILER))
            for u0, u1 in segs:
                n = max(1, int(math.ceil((u1 - u0) / 4)))
                for j in range(n):
                    p, q = a + t * (u0 + (u1 - u0) * j / n), a + t * (u0 + (u1 - u0) * (j + 1) / n); yp, yq = hf(*p), hf(*q); w = nn * .08
                    s.F.quad(p + w, q + w, (yp - .3, yq - .3), (yp + h, yq + h), col, 0, ch=2.9, seed=seed); s.F.quad(q - w, p - w, (yq - .3, yp - .3), (yq + h, yp + h), col, 0, ch=2.9, seed=seed)
                    w2 = nn * .12; s.G.quad(V(*(p + w2)[:1], yp + h, (p + w2)[1]), V((q + w2)[0], yq + h, (q + w2)[1]), V((q - w2)[0], yq + h, (q - w2)[1]), V((p - w2)[0], yp + h, (p - w2)[1]), COPE)
    # ── 길거리 물건 ──
    def pole(s, x, z, y, yaw, big=True, lamp=False):
        """콘크리트 전봇대: 가로대·애자·변압기·골목등"""
        m = s.G; cone_(m, x, z, y - .3, .17, .12, 9.9, M("#b3afa5", "stucco"), n=7); fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); D = s.D
        for yy, w in ((9.2, .95), (8.5, .75)): fr.box(D, -w, w, y + yy, y + yy + .09, -.05, .05, PL("#8a8d8c")); [fr.box(D, d - .04, d + .04, y + yy + .09, y + yy + .27, -.04, .04, PL("#d9d6cc")) for d in (-w + .08, 0, w - .08)]
        if big and s.R.ch(.4): q = fr.uv(.42, 0); cone_(D, q[0], q[1], y + 6.7, .27, .27, 1.0, PL("#a5aaa8"), n=7); cone_(D, q[0], q[1], y + 7.7, .27, .02, .06, PL("#a5aaa8"), n=7); fr.box(D, -.1, .4, y + 7.2, y + 7.3, -.05, .05, PL("#7d8180"))
        fr.box(D, -.2, .2, y + 1.5, y + 2.2, .14, .2, PL("#e3c23c")); fr.box(D, -.2, .2, y + 5.0, y + 5.35, .1, .32, PL("#6d7072"))
        if lamp: q = fr.p(0, y + 5.7, 1.1); fr.box(D, -.03, .03, y + 5.75, y + 5.82, .1, 1.1, PL("#8b8f90")); fr.box(D, -.13, .13, y + 5.66, y + 5.76, .85, 1.35, PL("#d9dcda")); s.lamps.append([round(float(v), 2) for v in q])
        s.fences.append([round(x, 2), round(z, 2), .2, round(y - 1, 2), round(y + 4, 2)])
    def wire(s, a, b, sag=.5, w=.018, col="#1c1d1f", n=4):
        a, b = np.asarray(a, float), np.asarray(b, float); c = PL(col); P = [a + (b - a) * k / n - V(0, 4 * sag * (k / n) * (1 - k / n), 0) for k in range(n + 1)]; h = np.array([b[2] - a[2], 0, a[0] - b[0]]); h = h / (np.linalg.norm(h) + 1e-9) * w * .75 + V(0, w * .75, 0)
        for p, q in zip(P[:-1], P[1:]): s.D.quad(p - h, q - h, q + h, p + h, c)
    def street_lamp(s, x, z, y, yaw, h=8.4, arm=1.9):
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); m = s.G; c = PL("#5d6467"); cone_(m, x, z, y, .11, .07, h, c, n=7); cone_(m, x, z, y, .2, .15, .5, c, n=7)
        fr.box(s.D, 0, arm, y + h - .06, y + h + .02, -.035, .035, c); fr.box(s.D, arm - .45, arm + .25, y + h - .1, y + h, -.13, .13, PL("#c9cdcc")); q = fr.p(arm - .1, y + h - .16, 0); s.lamps.append([round(float(v), 2) for v in q]); s.fences.append([round(x, 2), round(z, 2), .2, round(y - 1, 2), round(y + 4, 2)])
    def car(s, x, y, z, yaw, kind=None, col=None, det=0):
        """가벼운 자동차(바퀴·유리·등·번호판): 앞이 로컬 +x"""
        R = s.R; k = kind or R.pick(("sedan", "sedan", "suv", "hatch", "truck", "van")); c = PL(col or R.pick(("#e8e8e4", "#e8e8e4", "#1d1f22", "#2b2e33", "#8f9499", "#b9bdc0", "#4a5560", "#7a1f22", "#23406b", "#c9c2b2"))); m = s.D; fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); gl, bk = H("#4c5f6b"), PL("#17181a")
        prof = dict(sedan=((2.28, .92, .55), [(-1.55, .94), (-.95, 1.43), (.35, 1.44), (1.12, .97)]), suv=((2.3, 1.02, .62), [(-2.15, 1.04), (-1.85, 1.70), (.35, 1.70), (1.1, 1.06)]), hatch=((1.95, .95, .55), [(-1.85, .98), (-1.5, 1.50), (.3, 1.50), (1.05, 1.0)]), van=((2.4, 1.0, .5), [(-2.35, 1.0), (-2.3, 1.95), (1.0, 1.95), (1.75, 1.05)]), truck=((2.5, .95, .5), [(.55, .95), (.6, 1.95), (1.7, 1.93), (2.15, 1.05)]))[k]
        (hl, hb, _), cab = prof; w = .88
        if k == "truck": body = [(-hl, .62), (-hl, .95), (.5, .95), (.55, .95), (2.15, 1.0), (hl, .72), (hl, .34), (-hl, .55)]
        else: body = [(-hl + .02, .42), (-hl - .02, .72), (-hl + .08, hb), (cab[3][0] + .05, hb + .02), (hl - .25, hb - .16), (hl, .62), (hl - .04, .30), (-hl + .1, .30)]
        def ext(P, w0, w1, col_, top=None, cl=False):
            n = len(P); C_ = [(p[0], p[1], w0) for p in P]; D_ = [(p[0], p[1], -w0) for p in P]
            fr.p; base = len(m.p); [m.p.append(fr.p(a, y + b, zz)) for a, b, zz in C_ + D_]; m.c += [col_] * (2 * n)
            for i in range(1, n - 1): m.i += [base, base + i, base + i + 1, base + n, base + n + i + 1, base + n + i]
            for i in range(n):
                j = (i + 1) % n; fr.quad(m, [(q[0], y + q[1], q[2]) for q in (C_[i], D_[i], D_[j], C_[j])], col_)
        ext(body[::-1], w, w, c)
        A = [(cab[0][0], cab[0][1], w - .02), (cab[1][0], cab[1][1], w - .20), (cab[2][0], cab[2][1], w - .20), (cab[3][0], cab[3][1], w - .02)]; B = [(a, b, -z_) for a, b, z_ in A]; Y_ = lambda q: (q[0], y + q[1], q[2])
        fr.quad(m, [Y_(A[1]), Y_(A[2]), Y_(B[2]), Y_(B[1])], c)
        for q0, q1, q2, q3 in ((A[0], A[3], A[2], A[1]), (B[3], B[0], B[1], B[2]), (A[3], B[3], B[2], A[2]), (B[0], A[0], A[1], B[1])): fr.quad(m, [Y_(q0), Y_(q1), Y_(q2), Y_(q3)], gl)
        for sg, Q in ((1, A), (-1, B)):                                         # 기둥(필러)
            for xx in ((-.35,) if k != "truck" else ()): fr.quad(m, [(xx, y + cab[0][1], sg * (w - .005)), (xx + .1, y + cab[0][1], sg * (w - .005)), (xx + .1, y + cab[1][1] - .02, sg * (w - .19)), (xx, y + cab[1][1] - .02, sg * (w - .19))], bk)
        if k == "truck": fr.box(m, -hl, .45, y + .95, y + 1.0, -w, w, PL("#8b8f90")); [fr.box(m, -hl, .45, y + 1.0, y + 1.32, sg * w - .03, sg * w + .03, c) for sg in (-1, 1)]; fr.box(m, -hl, -hl + .05, y + 1.0, y + 1.32, -w, w, c)
        for xx in (-hl * .62, hl * .62):
            for sg in (-1, 1):
                q = [fr.p(xx + .33 * math.cos(a), y + .33 + .33 * math.sin(a), sg * (w + .012)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]; b = len(m.p); m.p += [fr.p(xx, y + .33, sg * (w + .012))] + q; m.c += [bk] * 11
                for i in range(10): m.i += [b, b + 1 + i, b + 1 + (i + 1) % 10]
                q = [fr.p(xx + .2 * math.cos(a), y + .33 + .2 * math.sin(a), sg * (w + .02)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; b = len(m.p); m.p += [fr.p(xx, y + .33, sg * (w + .02))] + q; m.c += [PL("#a9adb0")] * 9
                for i in range(8): m.i += [b, b + 1 + i, b + 1 + (i + 1) % 8]
        fr.box(m, -hl * .95, hl * .95, y + .16, y + .32, -w + .12, w - .12, bk)
        for sg in (-1, 1): fr.box(m, hl - .16, hl + .015, y + .60, y + .74, sg * .62 - .17, sg * .62 + .17, PL("#eef0ee")); fr.box(m, -hl - .03, -hl + .1, y + .66, y + .82, sg * .64 - .15, sg * .64 + .15, PL("#a3221d"))
        for e in (hl + .012, -hl - .03): fr.box(m, e - .012, e + .012, y + .42, y + .53, -.26, .26, PL("#f2f2ee"))
        c_, s_ = math.cos(yaw), -math.sin(yaw); r = [(x + a * c_ - b * s_, z + a * s_ + b * c_) for a, b in ((-hl, -w), (hl, -w), (hl, w), (-hl, w))]
        s.fences += [[*(round(v, 2) for v in (*r[i], *r[(i + 1) % 4])), round(y - .5, 2), round(y + 1.6, 2)] for i in range(4)]
    def cone(s, x, z, y): cone_(s.D, x, z, y + .03, .19, .04, .70, PL("#e0562b"), n=6); cone_(s.D, x, z, y + .34, .137, .107, .14, PL("#f2f2ee"), n=6); Fr((x, z), (1, 0)).box(s.D, -.2, .2, y, y + .04, -.2, .2, PL("#c94a24"))
    def barricade(s, x, z, y, yaw, w=1.8):
        """길 끝의 공사 가림대(주황·흰 줄무늬)"""
        fr = Fr((x, z), (math.cos(yaw), -math.sin(yaw))); m = s.G
        for sx in (-1, 1): fr.box(m, sx * (w / 2 - .12) - .03, sx * (w / 2 - .12) + .03, y, y + 1.05, -.03, .03, PL("#d9dad6")); fr.box(m, sx * (w / 2 - .12) - .04, sx * (w / 2 - .12) + .04, y, y + .06, -.35, .35, PL("#8a8d8c"))
        for yy in (.55, .85):
            n = 5
            for k in range(n): a, b = -w / 2 + w * k / n, -w / 2 + w * (k + 1) / n; c = PL("#e0662b" if k % 2 == 0 else "#f3f2ec"); fr.quad(m, [(a, y + yy, .035), (b, y + yy, .035), (b, y + yy + .2, .035), (a, y + yy + .2, .035)], c); fr.quad(m, [(b, y + yy, -.035), (a, y + yy, -.035), (a, y + yy + .2, -.035), (b, y + yy + .2, -.035)], c)


# ── 그늘(하늘이 얼마나 보이는지): 높이 그림에서 여러 방향의 지평선을 재요 ─────────────────────
class Sky:
    def __init__(s, x0, z0, x1, z1, cell=.6):
        s.x0, s.z0, s.c = x0, z0, cell; s.W, s.H = int((x1 - x0) / cell) + 1, int((z1 - z0) / cell) + 1; s.h = np.zeros((s.H, s.W), np.float32)
    def ground(s, hf):
        X, Z = np.meshgrid(s.x0 + (np.arange(s.W) + .5) * s.c, s.z0 + (np.arange(s.H) + .5) * s.c); s.h[:] = hf(X, Z)
    def add(s, ring, top):
        from PIL import Image, ImageDraw
        R = np.asarray(ring); x0, z0 = np.floor((R.min(0) - [s.x0, s.z0]) / s.c).astype(int) - 1; x1, z1 = np.ceil((R.max(0) - [s.x0, s.z0]) / s.c).astype(int) + 1; x0, z0 = max(0, x0), max(0, z0); x1, z1 = min(s.W, x1), min(s.H, z1)
        if x1 <= x0 or z1 <= z0: return
        im = Image.new("L", (x1 - x0, z1 - z0), 0); ImageDraw.Draw(im).polygon([((p[0] - s.x0) / s.c - x0 - .5, (p[1] - s.z0) / s.c - z0 - .5) for p in R], fill=1); k = np.asarray(im, bool); a = s.h[z0:z1, x0:x1]; a[k] = np.maximum(a[k], top)
    def ao(s, P, N, dirs=12, steps=(.8, 1.7, 3.2, 6.0, 11.0, 20.0, 34.0)):
        """점 P (n, 3)·법선 N → 0(가림)~1(트임)"""
        P = P.astype(np.float32); out = np.zeros(len(P), np.float32); tot = np.zeros(len(P), np.float32); up = np.clip(N[:, 1], 0, 1); P = P + N.astype(np.float32) * .12
        for k in range(dirs):
            a = 2 * math.pi * (k + .37) / dirs; dx, dz = math.cos(a), math.sin(a); hor = np.zeros(len(P), np.float32)
            for d in steps:
                i = np.clip(((P[:, 0] + dx * d - s.x0) / s.c).astype(np.int32), 0, s.W - 1); j = np.clip(((P[:, 2] + dz * d - s.z0) / s.c).astype(np.int32), 0, s.H - 1); hor = np.maximum(hor, (s.h[j, i] - P[:, 1] - .05) / d)
            sn = hor / np.sqrt(1 + hor * hor); side = np.clip(N[:, 0] * dx + N[:, 2] * dz, 0, 1)
            w = up * 1.0 + (1 - up) * side; v = up * (1 - sn * sn) + (1 - up) * side * (1 - sn); out += v; tot += w
        return np.where(tot > 1e-3, out / np.maximum(tot, 1e-3), .55)


# ── 저장: 칸으로 나눠 16비트 정수로 ─────────────────────────────────────────────
def _quant(P):
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; st = max((hi - lo).max() / 2, 1e-6) / 32767; return np.round((P - c) / st).astype(np.int16), c, st, hi - lo


def pack_facades(F, sky, tile, prefix, packs, nodes, bright=1.0):
    if not F.P: return 0
    P = np.asarray(F.P, float); C = np.asarray([c[:3] for c in F.C], float); T = tags_of(C); UV = np.asarray(F.UV, float); S = np.asarray(F.S, np.uint8); cen = P.mean(1); kx, kz = np.floor(cen[:, 0] / tile).astype(int), np.floor(cen[:, 2] / tile).astype(int)
    e1, e2 = P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]; N = np.cross(e1, e2); bad = np.linalg.norm(N, axis=1) < 1e-9; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
    for a, b in sorted(set(zip(kx.tolist(), kz.tolist()))):
        k = np.nonzero((kx == a) & (kz == b) & ~bad)[0]
        if not len(k): continue
        p = P[k].reshape(-1, 3); nn = np.repeat(N[k], 4, 0); A = sky.ao(p + nn * .25 + np.array([0, .15, 0]), nn); sh = (.42 + .58 * np.clip(A, 0, 1) ** .8) * bright; col = np.clip(np.repeat(C[k], 4, 0), 0, 1) ** 2.2 * sh[:, None]
        Q, c, st, size = _quant(p); Cb = np.concatenate([np.round(np.clip(col, 0, 1) * 255).astype(np.uint8), np.repeat(T[k], 4)[:, None]], 1); Nb = np.concatenate([np.round(nn * 127).astype(np.int8), np.zeros((len(p), 1), np.int8)], 1)
        uv = UV[k].reshape(-1, 4); U = np.round(np.stack([uv[:, 0] * 200, uv[:, 1] * 200, uv[:, 2] * 100, uv[:, 3] * 100], 1)).clip(-32767, 32767).astype(np.int16); o = np.arange(len(k)) * 4; I = np.stack([o, o + 1, o + 2, o, o + 2, o + 3], 1).reshape(-1, 3)
        packs.append((Q, Cb, [I], [2], c, st, size, Nb, {"_FAC": U, "_FAS": np.repeat(S[k], 4, 0)})); nodes.append({"name": f"{prefix}-{a}_{b}", "mesh": len(packs) - 1, "translation": c.tolist(), "scale": [st] * 3})
    return len(P) * 2


def pack_mesh(m, sky, tile, prefix, packs, nodes, soft_ground=True):
    if not len(m.i): return 0
    from bake import glossy_mask
    P = np.asarray(m.p, float); I = np.asarray(m.i, np.int64).reshape(-1, 3); C = np.asarray([c[:3] for c in m.c], float); tg = tags_of(C)
    tri = P[I]; n_ = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ok = np.linalg.norm(n_, axis=1) > 1e-8; I, tri = I[ok], tri[ok]; CN = mesh_corner_normals(P, I, m.c); cen = tri.mean(1); kx, kz = np.floor(cen[:, 0] / tile).astype(int), np.floor(cen[:, 2] / tile).astype(int)
    lin = np.clip(C, 0, 1) ** 2.2; tt = tg[I[:, 0]]; gl = glossy_mask(C[I].mean(1)) & (tt == 255)
    for a, b in sorted(set(zip(kx.tolist(), kz.tolist()))):
        k = np.nonzero((kx == a) & (kz == b))[0]; p = P[I[k]].reshape(-1, 3); nn = CN[k].reshape(-1, 3); nn = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; A = np.clip(sky.ao(p, nn), 0, 1); up = nn[:, 1] > .85; sh = np.where(up, .50 + .50 * A ** 1.15, .40 + .60 * A)
        col = lin[I[k]].reshape(-1, 3) * sh[:, None]; Q, c, st, size = _quant(p); Cb = np.concatenate([np.round(np.clip(col, 0, 1) * 255).astype(np.uint8), np.repeat(tt[k], 3)[:, None]], 1); Nb = np.concatenate([np.round(nn * 127).astype(np.int8), np.zeros((len(p), 1), np.int8)], 1)
        _, fi, inv = np.unique(np.concatenate([Q, Cb, Nb], 1).astype(np.int32), axis=0, return_index=True, return_inverse=True); T_ = inv.reshape(-1, 3); g = gl[k]; gs = [x for x in (T_[~g], T_[g]) if len(x)]; mt = [0, 1] if len(gs) == 2 else [1] if g.all() else [0]
        packs.append((Q[fi], Cb[fi], gs, mt, c, st, size, Nb[fi])); nodes.append({"name": f"{prefix}-{a}_{b}", "mesh": len(packs) - 1, "translation": c.tolist(), "scale": [st] * 3})
    return len(I)
