"""교동도 대룡시장(인천 강화군 교동면 대룡리) 골목을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

6·25 전쟁 때 황해도 연백에서 건너온 사람들이 고향 시장을 본떠 만든 1960~70년대 모습의 골목 시장이에요.
만든 것 (실제 미터, 지도 방향 그대로):
  - 들머리 골목(OSM way 746513176, 교동남로 → 동북동 60 m): 교동남로 모퉁이의 3층 회색 판넬 건물(1층 카페, 빨간 차양,
    초록 간판 판), 골목 어귀를 가로지르는 초록 철골 시장 문(초록 간판 판, 글자 없음), 양쪽 1~2층 가게.
  - 큰 골목(OSM way 746513159, 북북서 → 남남동 84 m): 처마를 맞댄 1~2층 가게 줄. 주황·빨강 골함석과 파랑 슬레이트·함석 지붕,
    크림·연노랑·연두 시멘트 미장 벽과 붉은 벽돌 벽, 미닫이 알루미늄 유리문, 줄무늬 천 차양과 깊은 좌판 차양(꼬마전구 줄),
    가로·세로 간판(글자 없이 색 판), 박공을 골목으로 향한 주황 테두리 파란 지붕 가게(사진 1의 '청춘부라보' 자리), 무지개 파라솔,
    짚 소쿠리·밀짚모자 좌판, 나무 화단 상자(수선화)·시클라멘 화분, 옛 자전거, 플라스틱 의자·상자.
  - 남쪽 끝(OSM way 746513160 과 만나는 곳): 초록 띠 간판 벽돌 식당과 바깥 철 계단(사진 3), 빨간 골함석 지붕 벽돌집 앞
    길가 장터와 흰 소형 트럭 좌판(사진 2).
  - 콘크리트 전봇대(변압기·애자)와 축 처지고 얽힌 전깃줄, 회색 보도블록 바닥(가장자리는 지도 바탕색으로 스며듦), 사람 몇 명.
  뒤 숲 언덕·먼 산은 지도에 맡기고 넣지 않았어요.

참고 자료 (치수·색은 사진을 보고 잡은 어림값):
  - 길 중심선: OpenStreetMap way 746513159(큰 골목), 746513176(들머리 골목), 749329393(교동남로), 746513160(남쪽 길),
    node 9719775717(대룡시장) — © OpenStreetMap 기여자, ODbL. OSM 에는 이 둘레 건물 바닥 모양이 없어서,
    가게 폭·깊이는 사진과 위성 사진(Esri World Imagery, 눈으로만 참고)을 보고 어림했어요. tools/ref/daeryong-market-osm.json.
  - 생김새: 위키미디어 공용 Vincent van Zeijst 사진(CC BY-SA 4.0) — "South-Korea, Gyodong Island, Daeryong-ri (10), market.jpg"
    (큰 골목), "(7), street market.jpg"(길가 장터), "(6), centre.jpg"(식당 모퉁이·철 계단), "(3), centre.jpg"(들머리 회색 건물·초록 문).
    사진의 위치 정보(지오태그)로 골목을 찾았어요: (10) 은 큰 골목 한가운데, (3) 은 교동남로 들머리, (6)(7) 은 남쪽 끝.
좌표: 미터, x = 동쪽, y = 위, z = 남쪽. 원점 = 큰 골목 가운데(길이로 반) = data/world.js center [126.28021, 37.78200].
  경위도 → 미터: x = (lon - 126.28021) × 111320·cos(37.782°), z = -(lat - 37.78200) × 110540.
벽·창·문·간판·차양 도우미는 tools/make_baedari.py 의 것을 그대로 불러 써요.
사용: python tools/make_daeryong_market.py assets/daeryong-market/daeryong-market.glb
      (DRY_CROP="x,z,r" 를 주면 그 둘레만 잘라 저장해요 — 가까이 보는 렌더 확인용)
"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from glbkit import Mesh, save_small, hexcol, mix, blob, _soft
from figures import standing_person, seated_person, HAIR, SKIN
from make_baedari import (Fr, wall, door, sign, psign, awning, ac, pipe, gaspipe, tube, disc, tone, dk,
                          water_tank, GridMesh, presplit)

H = hexcol
C = {k: H(v) for k, v in dict(
    cream="#eee4c8", cream2="#e2d6b6", yel="#efe0a6", yel2="#e4d28f", mint="#cfe0bf", mint2="#bcd3ab", sky="#cfe0e4", pinkw="#efd6c8",
    brick="#9c4e3a", brick2="#87412f", greybrick="#8e8a84", conc="#b9b4aa", conc2="#a7a297", plank="#b98f5e", plank2="#9c7448",
    tin_or="#b8784f", tin_or2="#ad6f49", tin_red="#9a5446", tin_red2="#8f4e42", tin_bl="#5f82a8", tin_bl2="#587b9f",
    slate_bl="#6a8db3", slate_bl2="#6386ab", tin_gr="#6f9474", tin_gr2="#688c6d", tin_gy="#8f9497", tin_gy2="#878c8f",
    trim_or="#e8742a", trim_or2="#cf6020", fascia="#f1ede4", panel="#8a8e94", panel2="#7e8288", panelj="#a3a7ac",
    alu="#c3c7c8", glass="#8fb0bd", glass2="#6f909e", glass3="#a9c7d0", inside="#3a332d", inside2="#4a423a", shelf="#8a6a48",
    awr="#c8362e", aww="#f3eee4", awb="#2f5fa8", awy="#e9c33a", awg="#3f8a55", awn="#5f8a3e", canopy="#e9e4d8",
    sgr="#2f8a4c", sred="#c3302b", swh="#f4f1ea", sblu="#2a5a9c", sye="#efc53b", sbk="#2c2d30",
    pave="#a9aaa6", pave2="#9a9b97", pjoint="#8a8b87", asph="#64676b", asph2="#5a5d61", line="#ecebe6", curb="#b5b2aa",
    pole="#b8b6af", pole2="#a09e97", steel="#6d7479", wire="#26282b", trans="#8d9396", insul="#e9e6dc",
    wood="#8a5a36", wood2="#6e4529", box="#7a3f2c", soil="#5a4532", leaf="#4f8a3e", leaf2="#6aa84f", daff="#f2d03a",
    cyc="#d83c8a", cyc2="#e86aa8", pot="#b75a32", pot2="#c96a3e", straw="#d6b56d", straw2="#c39f55", basket="#b48a4a",
    table="#f2efe8", stool="#d8402f", crate="#2f6fbf", crate2="#e2b53a", tarp="#3f5e8a", bike="#2c3e50", tire="#1e1f22",
    truck="#eef0ee", truck2="#c9ced1", truckg="#2b3238", canvas="#4c5258", parasol=["#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5", "#8e24aa"],
    flag="#f4f2ec", bulb="#fff2b0", gate="#2f8a4c", gate2="#277742", mat="#c8a46a", goods=["#d94f3d", "#f0c040", "#3f7fbf", "#5aa05a", "#e8e3d6", "#a0522d", "#ef8fb0", "#7a5aa8"],
).items() if not isinstance(v, list)}
PARASOL = [H(c) for c in ("#e53935", "#fb8c00", "#fdd835", "#43a047", "#1e88e5", "#8e24aa")]
GOODS = [H(c) for c in ("#d94f3d", "#f0c040", "#3f7fbf", "#5aa05a", "#e8e3d6", "#a0522d", "#ef8fb0", "#7a5aa8", "#f08a3c")]
MAPBG = H("#fff5e7")
R = np.random.default_rng(1953)

# ── 길 중심선 (OSM, 원점 기준 미터 x, z) ─────────────────────────────────────
E = np.array([-70.6, -17.5])                       # 교동남로 × 들머리 골목
J1 = np.array([-14.6, -39.4])                      # 들머리 골목 × 큰 골목 (북쪽 끝)
J2 = np.array([20.9, 36.0])                        # 큰 골목 남쪽 끝 × 남쪽 길(746513160)
MAIN = [J1, np.array([-10.5, -26.7]), np.array([3.8, 9.3]), J2]
ENT = [E, J1]
SOUTH = [J2, np.array([-9.2, 41.4]), np.array([-39.6, 39.0])]
GN_N, GN_S = np.array([-114.5, -104.5]), np.array([-39.6, 39.0])     # 교동남로
HW_MAIN, HW_ENT = 2.9, 2.6                         # 골목 반폭 (가게 앞면 사이 5.8 m, 5.2 m)


class Line:
    """꺾은선 위 (s = 처음부터 거리, o = 진행 방향 오른쪽으로 m)."""
    def __init__(self, pts):
        self.P = [np.asarray(p, float) for p in pts]
        self.L = np.r_[0, np.cumsum([np.linalg.norm(self.P[k + 1] - self.P[k]) for k in range(len(self.P) - 1)])]
        self.len = float(self.L[-1])
    def seg(self, s):
        k = int(np.clip(np.searchsorted(self.L, s) - 1, 0, len(self.P) - 2)); return k
    def _miter(self, i):
        """꼭짓점 i 의 맞춤(마이터) 방향 × 배율: 꺾인 곳에서 옆선이 겹치거나 벌어지지 않게."""
        nrm = lambda k: (lambda d: np.array([-d[1], d[0]]))((self.P[k + 1] - self.P[k]) / np.linalg.norm(self.P[k + 1] - self.P[k]))
        if i == 0: return nrm(0)
        if i == len(self.P) - 1: return nrm(len(self.P) - 2)
        a, b = nrm(i - 1), nrm(i); mm = a + b; mm /= np.linalg.norm(mm)
        return mm / max(np.dot(mm, b), 0.5)
    def at(self, s, o=0.0):
        k = self.seg(s); a, b = self.P[k], self.P[k + 1]; Lk = np.linalg.norm(b - a); d = (b - a) / Lk
        t = s - self.L[k]                                          # (x,z) 에서 진행 방향 오른쪽: d=(0,-1)(북) → n=(1,0)(동)
        if o == 0.0: return a + d * t
        n = np.array([-d[1], d[0]])
        if t < 0 or t > Lk: return a + d * t + n * o               # 선 밖으로 늘인 곳은 그 마디 방향 그대로
        u = t / Lk; pa = a + self._miter(k) * o; pb = b + self._miter(k + 1) * o
        return pa + (pb - pa) * u
    def dir(self, s):
        k = self.seg(s); a, b = self.P[k], self.P[k + 1]; return (b - a) / np.linalg.norm(b - a)


LM, LE, LS = Line(MAIN), Line(ENT), Line(SOUTH)


def P3(xz, y): return np.array([xz[0], y, xz[1]], float)


def tile(s0, s1, y0, y1, col, rects):
    """한 면을 겹치지 않는 칸으로 나눠요: rects=(s0,s1,y0,y1,색) 는 뒤의 것이 앞의 것을 덮어요.
    무늬를 판 위에 몇 cm 띄워 겹쳐 그리면 게임에서 깜빡여서(z-fighting), 같은 면에 칸으로 나란히 그려요."""
    ys = sorted({y0, y1} | {v for r in rects for v in (r[2], r[3]) if y0 < v < y1})
    cells = []
    for j in range(len(ys) - 1):
        ya, yb = ys[j], ys[j + 1]; yc = (ya + yb) / 2
        rr = [r for r in rects if r[2] < yc < r[3]]
        ss = sorted({s0, s1} | {v for r in rr for v in (r[0], r[1]) if s0 < v < s1})
        run = None
        for i in range(len(ss) - 1):
            sa, sb = ss[i], ss[i + 1]; sc = (sa + sb) / 2; c = col
            for r in rr:
                if r[0] < sc < r[1]: c = r[4]
            if run is not None and list(run[4]) == list(c): run[1] = sb
            else:
                if run is not None: cells.append(tuple(run))
                run = [sa, sb, ya, yb, c]
        if run is not None: cells.append(tuple(run))
    return cells


def face(m, f, cells, o):
    for (a, b, c, d, cc) in cells: f.quad(m, a, b, c, d, o, cc)


def sign(m, f, s0, s1, y0, y1, col, o=0.0, dep=0.13, edge=None, marks=(), inset=0.05):
    """간판판 (make_baedari.sign 을 덮어 씀): 옆·위·아래 테두리 면 + 앞면은 바탕과 무늬 칸을 한 면에 나란히 (겹침 없음)."""
    edge = edge or dk(col, 0.75); of = o + dep
    for y in (y0, y1): m.quad(f.p(s0, y, o), f.p(s1, y, o), f.p(s1, y, of), f.p(s0, y, of), edge)
    for ss in (s0, s1): m.quad(f.p(ss, y0, o), f.p(ss, y1, o), f.p(ss, y1, of), f.p(ss, y0, of), edge)
    W, Hh = s1 - s0, y1 - y0
    face(m, f, tile(s0, s1, y0, y1, col, [(s0 + W * u0, s0 + W * u1, y0 + Hh * v0, y0 + Hh * v1, c) for (u0, u1, v0, v1, c) in marks]), of)


def psign(m, f, s, y0, y1, w, col, edge=None, o0=0.15, th=0.2, marks=()):
    """세로 돌출 간판 (양면, make_baedari.psign 을 덮어 씀): 큰 두 면은 테·바탕·무늬 칸을 한 면에 나란히."""
    edge = edge or dk(col, 0.7); sa, sb, oa, ob = s - th / 2, s + th / 2, o0, o0 + w
    for oo in (oa, ob): m.quad(f.p(sa, y0, oo), f.p(sb, y0, oo), f.p(sb, y1, oo), f.p(sa, y1, oo), edge)
    for y in (y0, y1): m.quad(f.p(sa, y, oa), f.p(sb, y, oa), f.p(sb, y, ob), f.p(sa, y, ob), edge)
    rects = [(oa + 0.05, ob - 0.05, y0 + 0.05, y1 - 0.05, col)] + [(oa + 0.08, ob - 0.08, y0 + (y1 - y0) * v0, y0 + (y1 - y0) * v1, c2) for (v0, v1, c2) in marks]
    for ss in (sa, sb):
        for (a, b, c, d, cc) in tile(oa, ob, y0, y1, edge, rects): m.quad(f.p(ss, c, a), f.p(ss, c, b), f.p(ss, d, b), f.p(ss, d, a), cc)
    for y in (y0 + 0.15, y1 - 0.15): f.beam(m, (s, y, 0.0), (s, y, o0 + 0.02), 0.05, 0.05, C["steel"])


# ── 지붕 ────────────────────────────────────────────────────────────────────
def corr(m, A, B, Cq, D, col, col2, rib=0.46):
    """골함석 판: A-B(처마 쪽)·D-C(위쪽). 골이 A→D 방향으로 흘러요 (색 줄 번갈아)."""
    A, B, Cq, D = (np.asarray(v, float) for v in (A, B, Cq, D))
    n = max(1, int(np.linalg.norm(B - A) / rib))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        c = tone(col if k % 2 == 0 else col2, k * 13 + int(abs(A[0]) * 7 + abs(A[2]) * 3), 0.07)
        if (k * 7 + int(abs(A[2]) * 3)) % 9 == 0: c = mix(c, H("#7d5a43"), 0.3)          # 녹물 줄
        m.quad(A + (B - A) * t0, A + (B - A) * t1, D + (Cq - D) * t1, D + (Cq - D) * t0, c)


def slate(m, A, B, Cq, D, col, col2, row=0.55):
    """슬레이트·기와 판: 가로 줄(처마와 나란히)마다 색을 번갈아요."""
    A, B, Cq, D = (np.asarray(v, float) for v in (A, B, Cq, D))
    n = max(1, int(np.linalg.norm(D - A) / row))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        m.quad(A + (D - A) * t0, B + (Cq - B) * t0, B + (Cq - B) * t1, A + (D - A) * t1, tone(col if k % 2 == 0 else col2, k * 7, 0.04))


def roof_plane(m, A, B, Cq, D, kind, cols):
    if kind == "slate": slate(m, A, B, Cq, D, *cols)
    else: corr(m, A, B, Cq, D, *cols)


ROOFC = {"or": ("tin", (C["tin_or"], C["tin_or2"])), "red": ("tin", (C["tin_red"], C["tin_red2"])), "blue": ("tin", (C["tin_bl"], C["tin_bl2"])),
         "bslate": ("slate", (C["slate_bl"], C["slate_bl2"])), "green": ("tin", (C["tin_gr"], C["tin_gr2"])), "grey": ("tin", (C["tin_gy"], C["tin_gy2"]))}


def gable_side(m, f, D, yw, rc, pitch=0.36, oh=0.45, side=0.12, wallc=None):
    """용마루가 골목과 나란한 박공 지붕. f = 앞면 좌표계, D = 깊이, yw = 벽 높이."""
    kind, cols = ROOFC[rc]; L = f.L; t = np.tan(pitch); yr = yw + D / 2 * t
    ye = yw - oh * t
    s0, s1 = -side, L + side
    roof_plane(m, f.p(s0, ye, oh), f.p(s1, ye, oh), f.p(s1, yr, -D / 2), f.p(s0, yr, -D / 2), kind, cols)
    roof_plane(m, f.p(s1, ye, -D - oh), f.p(s0, ye, -D - oh), f.p(s0, yr, -D / 2), f.p(s1, yr, -D / 2), kind, cols)
    rc_ = dk(cols[0], 0.8)                                                                                     # 용마루 덮개 (지붕 판을 꿰뚫는 막대: 겹쳐 뜬 판이 없어요)
    m.beam(f.p(s0, yr + 0.03, -D / 2), f.p(s1, yr + 0.03, -D / 2), 0.3, 0.14, rc_)
    for o in (oh, -D - oh): m.quad(f.p(s0, ye + 0.02, o), f.p(s1, ye + 0.02, o), f.p(s1, ye - 0.13, o), f.p(s0, ye - 0.13, o), dk(cols[0], 0.75))   # 처마 끝 판
    for s in (0.0, L):                                                                                         # 박공 벽 세모
        m.tri(f.p(s, yw, 0), f.p(s, yw, -D), f.p(s, yr, -D / 2), wallc or C["cream2"])
    for s in (s0, s1):                                                                                         # 박공 끝 판 (바깥에서 보이게 세로 판)
        for o in (oh, -D - oh):
            m.quad(f.p(s, ye + 0.03, o), f.p(s, yr + 0.06, -D / 2), f.p(s, yr - 0.12, -D / 2), f.p(s, ye - 0.12, o), dk(cols[0], 0.7))
    return yr


def gable_front(m, f, D, yw, rc, pitch=0.4, oh=0.5, side=0.4, trim=None, gable_col=None, finial=True):
    """박공을 골목으로 향한 지붕 (사진 1 '청춘부라보' 자리): 주황 테두리 판, 박공 판, 꼭대기 장식."""
    kind, cols = ROOFC[rc]; L = f.L; t = np.tan(pitch); yr = yw + (L / 2) * t
    ye = yw - side * t
    for (sa, sb) in ((-side, L / 2), (L + side, L / 2)):
        A, B = f.p(sa, ye, oh), f.p(sa, ye, -D - 0.3); Dd, Cc = f.p(sb, yr, oh), f.p(sb, yr, -D - 0.3)
        if sa < 0: roof_plane(m, B, A, Dd, Cc, kind, cols)
        else: roof_plane(m, A, B, Cc, Dd, kind, cols)
    m.beam(f.p(L / 2, yr + 0.05, oh), f.p(L / 2, yr + 0.05, -D - 0.3), 0.2, 0.1, dk(cols[0], 0.8))
    m.tri(f.p(0, yw, 0), f.p(L, yw, 0), f.p(L / 2, yr, 0), gable_col or C["plank"])
    m.tri(f.p(0, yw, -D), f.p(L / 2, yr, -D), f.p(L, yw, -D), C["cream2"])
    tr = trim or C["trim_or"]
    for sa in (-side, L + side):                                                     # 넓은 주황 테두리 판 (앞으로 살짝)
        a, b = f.p(sa, ye, oh + 0.02), f.p(L / 2, yr, oh + 0.02)
        a2, b2 = f.p(sa, ye - 0.55, oh + 0.02), f.p(L / 2, yr - 0.62, oh + 0.02)
        m.quad(a2, a, b, b2, tr) if sa < 0 else m.quad(a, a2, b2, b, tr)
        m.quad(a, b, f.p(L / 2, yr, oh - 0.12), f.p(sa, ye, oh - 0.12), C["trim_or2"])
    f.box(m, -side, L + side, yw - 0.5, yw, 0.0, 0.2, tr)                            # 박공 아래 가로 띠
    if finial:                                                                          # 꼭대기 뾰족 장식
        q = f.p(L / 2, yr, oh + 0.05)
        m.box((q[0], q[1] - 0.1, q[2]), (0.22, 0.5, 0.22), tr, yaw=f.yaw)
        m.cyl((q[0], q[2]), 0.16, 0.0, q[1] + 0.4, q[1] + 0.85, tr, seg=4)
    return yr


def mono_roof(m, f, D, yf, yb, rc, oh=0.5, side=0.1, ybase=None):
    """외쪽 지붕: 앞 yf → 뒤 yb."""
    kind, cols = ROOFC[rc]; L = f.L; sl = (yf - yb) / D
    A, B = f.p(-side, yf + oh * sl, oh), f.p(f.L + side, yf + oh * sl, oh)
    Cq, Dd = f.p(f.L + side, yb - 0.3 * sl, -D - 0.3), f.p(-side, yb - 0.3 * sl, -D - 0.3)
    if yf > yb: roof_plane(m, Dd, Cq, B, A, kind, cols)
    else: roof_plane(m, A, B, Cq, Dd, kind, cols)
    m.beam(f.p(-side, yf + oh * sl - 0.05, oh), f.p(L + side, yf + oh * sl - 0.05, oh), 0.08, 0.16, dk(cols[0], 0.75))
    for s in (0.0, L):
        yb0 = min(yf, yb) if ybase is None else ybase                                  # 벽 위부터 (벽과 같은 면에 겹치지 않게)
        m.quad(f.p(s, yb0, 0), f.p(s, yb0, -D), f.p(s, yb, -D), f.p(s, yf, 0), C["cream2"])


def flat_top(m, f, D, yw, par=0.6, col=None, cope=None, tank=True, seed=0):
    """평지붕(방수 회색 바닥) + 난간벽 + 물탱크·실외기."""
    L = f.L; col = col or C["conc"]
    m.quad(f.p(0.15, yw, -0.15), f.p(L - 0.15, yw, -0.15), f.p(L - 0.15, yw, -D + 0.15), f.p(0.15, yw, -D + 0.15), H("#9aa19a"))
    for (s0, s1, o0, o1) in ((0, L, -0.15, 0), (0, L, -D, -D + 0.15), (0, 0.15, -D, 0), (L - 0.15, L, -D, 0)):
        f.box(m, s0, s1, yw, yw + par, o0, o1, col, top=cope or C["curb"])
    if tank:
        q = f.xz(L * (0.3 + 0.4 * (seed % 2)), -D * 0.6); roof_tank(m, q[0], q[1], yw, col=H("#4f86b5") if seed % 2 else H("#e6e1d2"))


def roof_tank(m, x, z, y, r=0.55, h=1.1, col=None):
    """옥상 물탱크 (받침 + 둥근 통 + 뚜껑)."""
    m.box((x, y, z), (r * 1.7, 0.3, r * 1.7), C["steel"])
    m.cyl((x, z), r, r, y + 0.3, y + 0.3 + h, col, seg=12, top=tone(col, 3, 0.1))
    m.cyl((x, z), r * 0.3, r * 0.3, y + 0.3 + h, y + 0.38 + h, dk(col, 0.85), seg=6)


# ── 가게 앞면 ────────────────────────────────────────────────────────────────
def window(m, f, s0, s1, y0, y1, dep=0.16, frame=None, panes=2, grille=None, sill=None, curtain=None, seed=0):
    """가벼운 미닫이 창: 안쪽 유리(일부 커튼), 앞을 보는 틀 판, 가운데 살, 창턱, (있으면) 방범창 살. 구멍 옆면은 wall() 이 그려요."""
    frame = frame or C["alu"]; w = s1 - s0; t = 0.06
    o = -dep + 0.05                                              # 틀은 유리보다 5 cm 앞이지만 유리와 겹치는 곳이 없게 유리를 틀 안쪽만 그려요
    for k in range(panes):
        a, b = s0 + w * k / panes, s0 + w * (k + 1) / panes
        a2, b2 = (a + t if k == 0 else a + 0.03), (b - t if k == panes - 1 else b - 0.03)
        col = tone(curtain, seed + k, 0.05) if (curtain is not None and (k + seed) % 2 == 0) else tone(C["glass"] if (seed + k) % 3 else C["glass2"], seed * 11 + k, 0.06)
        f.quad(m, a2, b2, y0 + t, y1 - t, -dep, col)
    f.quad(m, s0, s1, y0, y0 + t, o, frame); f.quad(m, s0, s1, y1 - t, y1, o, frame)
    f.quad(m, s0, s0 + t, y0 + t, y1 - t, o, frame); f.quad(m, s1 - t, s1, y0 + t, y1 - t, o, frame)
    for k in range(1, panes): s = s0 + w * k / panes; f.quad(m, s - 0.03, s + 0.03, y0 + t, y1 - t, o, frame)
    if sill is not False: f.box(m, s0 - 0.06, s1 + 0.06, y0 - 0.06, y0, -0.02, 0.06, sill or C["curb"])
    if grille is not None:
        n = max(2, int(w / 0.16))
        for k in range(1, n): s = s0 + w * k / n; f.quad(m, s - 0.012, s + 0.012, y0, y1, 0.08, grille)
        for y in (y0 + 0.03, y1 - 0.05): f.quad(m, s0, s1, y, y + 0.03, 0.085, grille)



def goods_wall(m, f, s0, s1, y0, y1, o, seed, rows=3):
    """안쪽 선반의 물건(색 덩어리)."""
    r = np.random.default_rng(seed)
    f.quad(m, s0, s1, y0, y1, o, C["inside"])
    for k in range(rows):
        yb = y0 + 0.35 + k * (y1 - y0 - 0.5) / rows
        f.quad(m, s0, s1, yb - 0.04, yb, o + 0.36, C["shelf"])                      # 선반 앞 테
        s = s0 + 0.05
        while s < s1 - 0.12:                                                       # 물건 (앞면 한 장씩)
            w = r.uniform(0.35, 0.8); e = min(s + w, s1 - 0.05)
            f.quad(m, s, e, yb, yb + r.uniform(0.15, 0.32), o + 0.3, tone(GOODS[r.integers(len(GOODS))], int(r.integers(999)), 0.1))
            s = e + r.uniform(0.0, 0.06)


def glass_front(m, f, s0, s1, y0, y1, seed, n=None, frame=None, dep=0.35):
    """미닫이 알루미늄 유리문 줄 (안에 물건 선반)."""
    frame = frame or C["alu"]; w = s1 - s0; n = n or max(2, int(round(w / 1.0)))
    goods_wall(m, f, s0, s1, y0, y1, -dep - 0.6, seed)
    o0, o1 = -dep - 0.03, -dep + 0.06                             # 틀·살·유리는 서로 겹치지 않게 칸으로 나눠요
    for k in range(n):                                          # 유리 (반짝이 재질로 나뉘게 하늘빛), 가운데 손잡이살 위·아래 두 장
        a, b = s0 + w * k / n, s0 + w * (k + 1) / n; gc = tone(C["glass"] if (k + seed) % 3 else C["glass3"], k + seed, 0.05)
        f.quad(m, a + 0.04, b - 0.04, y0 + 0.12, y0 + 0.95, -dep, gc); f.quad(m, a + 0.04, b - 0.04, y0 + 1.0, y1 - 0.08, -dep, gc)
        f.quad(m, a + 0.04, b - 0.04, y0 + 0.95, y0 + 1.0, o1, frame)
    f.box(m, s0, s1, y0, y0 + 0.12, o0, o1, frame); f.quad(m, s0, s1, y1 - 0.08, y1, o1, frame)
    for k in range(n + 1):
        s = s0 + w * k / n; f.quad(m, max(s0, s - 0.04), min(s1, s + 0.04), y0 + 0.12, y1 - 0.08, o1, frame)
    for s in (s0 - 0.05, s1):                                   # 옆 벽 두께 (구멍 안쪽)
        f.box(m, s, s + 0.05, y0, y1, -dep - 0.6, 0.0, C["cream2"])


def open_front(m, f, s0, s1, y0, y1, seed, dep=1.4):
    """활짝 연 가게 (안쪽 선반 + 앞 진열대)."""
    goods_wall(m, f, s0, s1, y0, y1 - 0.1, -dep, seed, rows=3)
    f.quad(m, s0, s1, y1 - 0.1, y1, -dep, C["inside"])
    m.quad(f.p(s0, y1, 0), f.p(s1, y1, 0), f.p(s1, y1, -dep), f.p(s0, y1, -dep), C["inside2"])    # 천장
    for s in (s0, s1): m.quad(f.p(s, y0, 0), f.p(s, y0, -dep), f.p(s, y1, -dep), f.p(s, y1, 0), C["cream2"])
    m.quad(f.p(s0, y0 + 0.01, 0), f.p(s1, y0 + 0.01, 0), f.p(s1, y0 + 0.01, -dep), f.p(s0, y0 + 0.01, -dep), C["conc2"])
    r = np.random.default_rng(seed + 5)
    a = s0 + 0.3
    while a < s1 - 0.9:                                         # 바깥 진열대 (물건 상자)
        b = min(a + r.uniform(0.9, 1.4), s1 - 0.3)
        f.box(m, a, b, y0, y0 + 0.72, 0.05, 0.75, C["wood"], top=C["wood2"])
        q = a + 0.06
        while q < b - 0.15:
            e = min(q + r.uniform(0.3, 0.55), b - 0.05)
            f.box(m, q, e, y0 + 0.72, y0 + 0.72 + r.uniform(0.08, 0.22), 0.12, 0.68, tone(GOODS[r.integers(len(GOODS))], int(r.integers(99)), 0.12))
            q = e + 0.04
        a = b + 0.15


def wood_front(m, f, s0, s1, y0, y1, seed, win=True):
    """나무 널 벽 + 작은 미닫이 창 (사진 1 왼쪽 가게 아래). 창 자리는 널을 비워요."""
    w0, w1, wy0, wy1 = s0 + (s1 - s0) * 0.45, s1 - 0.4, y0 + 1.0, y1 - 0.45
    k = 0; s = s0
    while s < s1 - 1e-3:                                        # 세로 널 (밝기 번갈아)
        e = min(s + 0.18, s1); c = tone(C["plank"], k * 3 + seed, 0.1); sc = (s + e) / 2
        if win and w0 < sc < w1:
            f.quad(m, s, e, y0 + 0.15, wy0, 0.04, c); f.quad(m, s, e, wy1, y1 - 0.1, 0.04, c)
        else: f.quad(m, s, e, y0 + 0.15, y1 - 0.1, 0.04, c)
        s = e; k += 1
    f.box(m, s0, s1, y0, y0 + 0.15, 0.0, 0.08, C["plank2"]); f.box(m, s0, s1, y1 - 0.1, y1, 0.0, 0.08, C["plank2"])
    if win: window(m, f, w0, w1, wy0, wy1, dep=0.1, frame=C["wood2"], panes=2, sill=C["wood2"], seed=seed)


def shutter_front(m, f, s0, s1, y0, y1, low, seed):
    """반쯤 내린 셔터 + 그 아래 안쪽 물건."""
    goods_wall(m, f, s0, s1, y0, low, -0.5, seed, rows=2)
    y = y1; k = 0
    while y > low + 0.02 + 1e-6:
        yb = max(low + 0.02, y - 0.1); f.quad(m, s0, s1, yb, y, 0.04, H("#aeb2b0") if k % 2 == 0 else H("#9da19f")); y = yb; k += 1
    f.box(m, s0, s1, low - 0.04, low + 0.02, 0.0, 0.08, C["steel"])
    for s in (s0 - 0.05, s1): f.box(m, s, s + 0.05, y0, y1, 0.0, 0.08, C["steel"])
    for s in (s0 - 0.05, s1): f.box(m, s, s + 0.05, y0, low, -0.5, 0.0, C["cream2"])


def string_lights(m, f, s0, s1, y, o, n=None):
    n = n or int((s1 - s0) / 0.5)
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n; yy = y - 0.12 * np.sin(np.pi * (k % 6) / 6)
        q = f.p(s, yy, o); m.cyl((q[0], q[2]), 0.0, 0.05, q[1] - 0.1, q[1], C["bulb"], seg=3, cap=False)
    m.beam(f.p(s0, y, o), f.p(s1, y, o), 0.015, 0.015, C["wire"])


def deep_canopy(m, f, s0, s1, ytop, D, col, col2, stripe=0.5, posts=True, lights=True):
    """좌판 위 깊은 줄무늬 천막 (사진 1 오른쪽): 철 틀, 앞 드림, 꼬마전구."""
    drop = D * 0.28
    awning(m, f, s0, s1, ytop, D, drop, col, col2, val=0.32, stripe=stripe, arms=False, boxed=False)
    for s in (s0 + 0.1, (s0 + s1) / 2, s1 - 0.1):
        f.beam(m, (s, ytop, 0.02), (s, ytop - drop, D), 0.05, 0.05, C["steel"])
        if posts: f.beam(m, (s, 0.0, D - 0.05), (s, ytop - drop, D - 0.05), 0.06, 0.06, C["steel"])
    if lights: string_lights(m, f, s0 + 0.2, s1 - 0.2, ytop - drop - 0.35, D * 0.6)


# ── 소품 ─────────────────────────────────────────────────────────────────────
def parasol(m, x, z, r=1.25, h=2.35, base=True, seed=0):
    """무지개 파라솔: 6색 조각 + 테두리 늘어짐 + 기둥 + 받침."""
    n = 12; y = h; cols = PARASOL
    top = np.array([x, y + 0.42, z])
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n + seed, 2 * np.pi * (k + 1) / n + seed; am = (a0 + a1) / 2
        p0 = np.array([x + r * np.cos(a0), y, z + r * np.sin(a0)]); p1 = np.array([x + r * np.cos(a1), y, z + r * np.sin(a1)])
        pm = np.array([x + r * 0.97 * np.cos(am), y + 0.05, z + r * 0.97 * np.sin(am)])
        c = cols[(k // 2) % len(cols)]
        m.tri(top, p0, pm, c); m.tri(top, pm, p1, c)
        m.quad(p0, p1, p1 - [0, 0.14, 0], p0 - [0, 0.14, 0], dk(c, 0.9))
    m.cyl((x, z), 0.025, 0.025, 0.05, y + 0.45, C["aww"], seg=6)
    m.cyl((x, z), 0.05, 0.0, y + 0.42, y + 0.55, C["aww"], seg=6)
    if base: m.cyl((x, z), 0.3, 0.26, 0.0, 0.12, C["steel"], seg=10, top=dk(C["steel"], 1.1))


def flower_box(m, x, z, yaw, L=1.5, W=0.55, kind="daff", seed=0):
    """나무 화단 상자 (짙은 붉은 갈색 테두리) + 꽃."""
    r = np.random.default_rng(seed)
    m.box((x, 0.0, z), (L, 0.5, W), C["box"], yaw=yaw, top=C["soil"])
    co, si = np.cos(yaw), np.sin(yaw)
    for sg in (-1, 1):
        m.box((x + sg * (L / 2 - 0.04) * co, 0.0, z - sg * (L / 2 - 0.04) * si), (0.09, 0.56, W + 0.04), dk(C["box"], 0.85), yaw=yaw)
    for k in range(int(L / 0.3)):
        u = -L / 2 + 0.18 + k * 0.3 + r.uniform(-0.05, 0.05); v = r.uniform(-W / 4, W / 4)
        px, pz = x + u * co + v * si, z - u * si + v * co; h = r.uniform(0.3, 0.55)
        m.cyl((px, pz), 0.02, 0.015, 0.5, 0.5 + h, C["leaf"], seg=3, cap=False)
        if kind == "daff":
            m.cyl((px, pz), 0.04, 0.1, 0.5 + h, 0.5 + h + 0.04, C["daff"], seg=6, top=H("#f0a52a"))
        else:
            m.cyl((px, pz), 0.11, 0.06, 0.5 + h * 0.5, 0.5 + h * 0.5 + 0.2, C["cyc"] if k % 2 else C["cyc2"], seg=5)
        m.cyl((px + 0.05, pz), 0.12, 0.02, 0.5, 0.78, C["leaf2"], seg=4, cap=False)


def pot(m, x, z, r=0.22, h=0.32, flower="cyc", col=None):
    m.cyl((x, z), r * 0.75, r, 0.0, h, col or C["pot"], seg=10, top=C["soil"])
    m.cyl((x, z), r + 0.02, r + 0.02, h - 0.05, h, dk(col or C["pot"], 0.9), seg=10, cap=False)
    blob(m, x, h + 0.1, z, r * 0.8, C["leaf"], seg=6)
    if flower:
        for k in range(4):
            a = k * 1.6; blob(m, x + 0.1 * np.cos(a), h + 0.22, z + 0.1 * np.sin(a), 0.07, C["cyc"] if flower == "cyc" else C["daff"], seg=5, leafy=False)


def basket(m, x, z, y=0.0, r=0.32, h=0.12, col=None):
    """짚 소쿠리 (얕은 그릇 모양, 테두리 띠)."""
    col = col or C["straw"]
    m.cyl((x, z), r * 0.6, r, y, y + h, col, seg=9, top=dk(col, 0.82))
    m.cyl((x, z), r + 0.02, r + 0.02, y + h - 0.03, y + h, dk(col, 0.85), seg=9, cap=False)


def straw_hat(m, x, z, y=0.0, r=0.3, col=None):
    col = col or C["straw"]
    m.cyl((x, z), r, r * 0.95, y, y + 0.025, col, seg=10)
    m.cyl((x, z), r * 0.45, r * 0.38, y + 0.025, y + 0.16, dk(col, 0.95), seg=8, top=col)
    m.cyl((x, z), r * 0.455, r * 0.455, y + 0.03, y + 0.06, C["sred"], seg=8, cap=False)


def stall_table(m, x, z, yaw, L=1.6, W=0.8, cloth=None, seed=0):
    """흰 천 덮은 좌판 탁자 + 물건."""
    r = np.random.default_rng(seed); co, si = np.cos(yaw), np.sin(yaw)
    def Lp(u, v): return (x + u * co + v * si, z - u * si + v * co)
    m.box((x, 0.38, z), (L, 0.38, W), cloth or C["table"], yaw=yaw, top=mix(cloth or C["table"], [1, 1, 1], 0.2))   # 흰 천 (아래로 늘어뜨림)
    for u in (-L / 2 + 0.08, L / 2 - 0.08):
        q = Lp(u, 0); m.box((q[0], 0.0, q[1]), (0.05, 0.38, W - 0.1), C["sbk"], yaw=yaw)
    u = -L / 2 + 0.1
    while u < L / 2 - 0.2:
        w = r.uniform(0.28, 0.5); q = Lp(u + w / 2, r.uniform(-0.15, 0.15))
        m.box((q[0], 0.76, q[1]), (w * 0.9, r.uniform(0.06, 0.2), r.uniform(0.2, 0.45)), tone(GOODS[r.integers(len(GOODS))], int(r.integers(99)), 0.12), yaw=yaw)
        u += w + 0.05


def stool(m, x, z, col=None):
    col = col or C["stool"]
    m.cyl((x, z), 0.17, 0.15, 0.0, 0.42, col, seg=8, top=dk(col, 1.05))


def crate_stack(m, x, z, yaw, n=2, col=None):
    for k in range(n):
        m.box((x, k * 0.3, z), (0.55, 0.28, 0.38), col or (C["crate"] if k % 2 == 0 else C["crate2"]), yaw=yaw + 0.05 * k, top=dk(col or C["crate"], 0.7))


def log_seat(m, x, z, r=0.2, h=0.45):
    m.cyl((x, z), r, r * 0.97, 0.0, h, C["wood"], seg=9, top=H("#c9a06a"))


def bicycle(m, x, z, yaw):
    """옛 짐자전거: 바퀴 두 개(바퀴살 대신 테), 검은 틀, 앞 바구니, 뒤 짐받이."""
    co, si = np.cos(yaw), np.sin(yaw)
    def Lp(u, v, y): return np.array([x + u * co + v * si, y, z - u * si + v * co])
    for u in (-0.55, 0.55):
        c = Lp(u, 0, 0.34); n = 14
        for k in range(n):
            a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
            m.beam(Lp(u + 0.34 * np.cos(a0), 0, 0.34 + 0.34 * np.sin(a0)), Lp(u + 0.34 * np.cos(a1), 0, 0.34 + 0.34 * np.sin(a1)), 0.05, 0.04, C["tire"])
        m.beam(Lp(u, -0.03, 0.34), Lp(u, 0.03, 0.34), 0.05, 0.05, C["steel"])
    fr = C["bike"]
    for a, b in (((-0.55, 0.34), (-0.05, 0.36)), ((-0.05, 0.36), (0.4, 0.78)), ((-0.05, 0.36), (-0.15, 0.85)), ((-0.15, 0.85), (0.4, 0.78)),
                 ((-0.55, 0.34), (-0.15, 0.85)), ((0.55, 0.34), (0.42, 0.95)), ((-0.55, 0.34), (-0.5, 0.78))):
        m.beam(Lp(a[0], 0, a[1]), Lp(b[0], 0, b[1]), 0.035, 0.035, fr)
    m.beam(Lp(0.42, -0.3, 0.98), Lp(0.42, 0.3, 0.98), 0.03, 0.03, C["steel"])
    q = Lp(-0.17, 0, 0.9); m.box((q[0], q[1], q[2]), (0.25, 0.06, 0.12), C["sbk"], yaw=yaw)
    q = Lp(0.62, 0, 0.82); m.box((q[0], q[1], q[2]), (0.3, 0.22, 0.32), C["basket"], yaw=yaw, top=dk(C["basket"], 0.6))
    q = Lp(-0.55, 0, 0.78); m.box((q[0], q[1], q[2]), (0.45, 0.04, 0.3), C["steel"], yaw=yaw)


def mini_truck(m, x, z, yaw, seed=0):
    """흰 1톤 소형 트럭 좌판 (사진 2): 각진 운전석, 짐칸 위 회색 천막, 짐칸 물건."""
    co, si = np.cos(yaw), np.sin(yaw)
    def Lp(u, v, y): return np.array([x + u * co + v * si, y, z - u * si + v * co])
    def bx(u, v, y, sz, col, top=None):
        q = Lp(u, v, y); m.box((q[0], y, q[2]), sz, col, yaw=yaw, top=top)
    bx(1.55, 0, 0.45, (1.5, 1.45, 1.66), C["truck"])                            # 운전석
    bx(2.1, 0, 0.42, (0.5, 0.55, 1.68), C["truck"])                             # 코
    m.quad(Lp(2.36, -0.72, 1.0), Lp(2.36, 0.72, 1.0), Lp(2.3, 0.7, 1.8), Lp(2.3, -0.7, 1.8), C["truckg"])     # 앞 유리
    for v in (-0.84, 0.84):
        m.quad(Lp(1.2, v, 1.2), Lp(2.2, v, 1.2), Lp(2.2, v, 1.8), Lp(1.2, v, 1.8), C["truckg"])
    bx(2.35, 0, 0.38, (0.08, 0.28, 1.6), C["truck2"])                           # 범퍼
    for v in (-0.6, 0.6): bx(2.37, v, 0.72, (0.04, 0.14, 0.28), H("#f6e7b0"))
    bx(-0.7, 0, 0.5, (3.0, 0.12, 1.7), C["truck2"])                             # 짐칸 바닥
    for v in (-0.83, 0.83): bx(-0.7, v, 0.62, (3.0, 0.38, 0.05), C["truck"])
    bx(-2.18, 0, 0.62, (0.05, 0.38, 1.7), C["truck"])
    for (u, v) in ((-2.15, -0.8), (-2.15, 0.8), (0.75, -0.8), (0.75, 0.8)):       # 천막 기둥
        a = Lp(u, v, 0.62); m.beam(a, a + [0, 1.25, 0], 0.05, 0.05, C["steel"])
    m.quad(Lp(-2.4, -1.4, 1.87), Lp(0.8, -1.4, 1.87), Lp(0.8, 1.0, 1.95), Lp(-2.4, 1.0, 1.95), C["canvas"])   # 옆으로 펼친 천막
    for u in (-1.5, 1.6):
        for v in (-0.86, 0.86):
            a, b = Lp(u, v - 0.12, 0.33), Lp(u, v + 0.12, 0.33); tube(m, a, b, 0.33, C["tire"], seg=10)
            disc(m, Lp(u, v + np.sign(v) * 0.125, 0.33), np.array([co, 0, -si]), np.array([0, 1.0, 0]), 0.17, C["truck2"], seg=8)
    r = np.random.default_rng(seed)
    for k in range(7):                                                           # 짐칸 물건
        bx(-2.0 + k * 0.38, r.uniform(-0.5, 0.5), 0.56, (0.32, r.uniform(0.15, 0.35), 0.35), tone(GOODS[r.integers(len(GOODS))], k, 0.1))


def mat_goods(m, x, z, yaw, L=3.4, W=1.6, seed=0):
    """땅에 깐 종이 깔개 위 짚 소쿠리·밀짚모자 (사진 2)."""
    r = np.random.default_rng(seed); co, si = np.cos(yaw), np.sin(yaw)
    m.box((x, 0.0, z), (L, 0.1, W), C["mat"], yaw=yaw)                                  # 낮은 나무 깔판 (바닥과 겹쳐 깜빡이지 않게 두께를 줘요)
    for k in range(int(L * W * 2.2)):
        u, v = r.uniform(-L / 2 + 0.3, L / 2 - 0.3), r.uniform(-W / 2 + 0.3, W / 2 - 0.3)
        px, pz = x + u * co + v * si, z - u * si + v * co
        if k % 3 == 0: straw_hat(m, px, pz, 0.1, r.uniform(0.22, 0.3), col=C["straw"] if k % 2 else H("#e7d3a3"))
        else: basket(m, px, pz, 0.1, r.uniform(0.2, 0.38), r.uniform(0.08, 0.16), col=C["straw"] if k % 2 else C["straw2"])


# ── 건물 한 채 ────────────────────────────────────────────────────────────────
WALLS = {"cream": (C["cream"], C["cream2"]), "yel": (C["yel"], C["yel2"]), "mint": (C["mint"], C["mint2"]), "sky": (C["sky"], H("#bccfd4")),
         "pink": (C["pinkw"], H("#e0c3b3")), "brick": (C["brick"], C["brick2"]), "gbrick": (C["greybrick"], H("#7b7771"))}


def shophouse(m, a, b, D, spec, seed):
    """a → b = 골목 쪽 앞면(밖에서 볼 때 왼쪽 → 오른쪽). spec: dict(fl=층수, wall, roof=(모양, 색), front, sign, awn, psign, ...)."""
    f = Fr(a, b); L = f.L; r = np.random.default_rng(seed)
    fl = spec.get("fl", 1); h1 = spec.get("h1", 3.4); h2 = 2.9
    yw = h1 + (fl - 1) * h2
    wc, wc2 = WALLS[spec.get("wall", "cream")]
    brick = spec.get("wall") in ("brick", "gbrick")
    cw, ch = (1.1, 0.55) if brick else (2.4, 1.6)
    # 가게 구멍 (1층 앞)
    fs0, fs1 = spec.get("fs", (0.35, L - 0.35)); fy1 = spec.get("fy1", 2.65)
    holes = [(fs0, fs1, 0.0, fy1, 0.0)]
    up = []
    if fl >= 2:
        nwin = max(1, int(L / 2.6))
        for k in range(nwin):
            c = L * (k + 0.5) / nwin; ww = min(1.5, L / nwin - 0.6)
            up.append((c - ww / 2, c + ww / 2, h1 + 0.7, h1 + 0.7 + 1.3))
    for (s0, s1, y0, y1) in up: holes.append((s0, s1, y0, y1, 0.16))
    wall(m, f, 0.0, yw, wc, holes, cw=cw, ch=ch, amt=0.07 if brick else 0.04, seed=seed)
    # 옆·뒤 벽 (옆집과 맞닿는 곳은 거칠게)
    back = Fr(f.xz(L, -D), f.xz(0, -D))
    bh = []
    if fl >= 2: bh = [(L * 0.3, L * 0.3 + 1.1, 1.2, 2.2, 0.12)] if L > 2.5 else []
    wall(m, back, 0.0, yw, wc2 if not brick else wc, bh, cw=3.5, ch=3.0, amt=0.04, seed=seed + 1)
    for (s0, s1, y0, y1, _) in bh: window(m, back, s0, s1, y0, y1, dep=0.12, grille=C["steel"], seed=seed)
    for side in (0, 1):
        sf = Fr(f.xz(0, -D), f.xz(0, 0)) if side == 0 else Fr(f.xz(L, 0), f.xz(L, -D))
        wall(m, sf, 0.0, yw, wc2 if not brick else wc, (), cw=4.5, ch=3.5, amt=0.03, seed=seed + 2 + side)
    # 가게 앞면
    fr = spec.get("front", "glass")
    if fr == "glass": glass_front(m, f, fs0, fs1, 0.0, fy1, seed)
    elif fr == "open": open_front(m, f, fs0, fs1, 0.0, fy1, seed)
    elif fr == "wood": wood_front(m, f, fs0, fs1, 0.0, fy1, seed)
    elif fr == "shutter": shutter_front(m, f, fs0, fs1, 0.0, fy1, spec.get("low", 1.3), seed)
    f.box(m, -0.02, L + 0.02, 0.0, 0.12, 0.0, 0.06, C["conc2"])                 # 걸레받이
    # 위층 창
    for k, (s0, s1, y0, y1) in enumerate(up):
        window(m, f, s0, s1, y0, y1, dep=0.16, frame=C["alu"] if (seed + k) % 3 else H("#e9e7e0"), grille=C["steel"] if (seed + k) % 2 else None,
               curtain=H("#e9dfc6") if (seed + k) % 2 == 0 else None, seed=seed + k)
    if fl >= 2: f.box(m, -0.02, L + 0.02, h1 - 0.05, h1 + 0.12, 0.0, 0.08, dk(wc, 0.9))        # 층 띠
    # 간판 (글자 없이)
    sg = spec.get("sign")
    if sg:
        col = C[sg]; y0s = fy1 + 0.08; y1s = min(y0s + 0.72, (h1 - 0.05) if fl >= 2 else (yw - 0.03))
        edge = C["swh"] if sg in ("sred", "sgr", "sblu", "sbk") else C["sred"]
        sign(m, f, 0.15, L - 0.15, y0s, y1s, col, o=0.02, dep=0.14, edge=dk(col, 0.7),
             marks=[(0.04, 0.96, 0.1, 0.16, edge), (0.04, 0.96, 0.84, 0.9, edge)])
    if spec.get("psign"):                                                         # 세로 돌출 간판
        pc = C[spec["psign"]]
        psign(m, f, L - 0.35, 1.9 + (fl - 1) * 1.5, min(yw - 0.1, 4.2 + (fl - 1) * 2.2), 0.5, pc, edge=C["swh"] if pc != C["swh"] else C["sred"])
    aw = spec.get("awn")
    if aw:
        c1, c2 = C[aw[0]], (C[aw[1]] if aw[1] else None)
        if spec.get("deep"): deep_canopy(m, f, -0.05, L + 0.05, fy1 + 0.05, spec["deep"], c1, c2)
        else: awning(m, f, fs0 - 0.1, fs1 + 0.1, fy1 + 0.02, 1.1, 0.45, c1, c2, val=0.24, stripe=0.45, arms=True, boxed=True)
    # 지붕
    rk, rc = spec.get("roof", ("gs", "or"))
    if rk == "gs": top = gable_side(m, f, D, yw, rc, pitch=spec.get("pitch", 0.32), wallc=wc2 if not brick else wc)
    elif rk == "gf":
        top = gable_front(m, f, D, yw, rc, pitch=spec.get("gpitch", 0.45), trim=C[spec.get("trim", "trim_or")], gable_col=C.get(spec.get("gcol", "plank")))
        gh = top - yw                                                               # 박공 안 큰 나무 간판 (글자 없음, 어두운 테두리)
        sign(m, f, L * 0.16, L * 0.84, yw + 0.08, yw + gh * 0.5, H("#d8b783"), o=0.02, dep=0.1, edge=H("#5a3a22"),
             marks=[(0.03, 0.97, 0.06, 0.12, H("#5a3a22")), (0.03, 0.97, 0.88, 0.94, H("#5a3a22"))])
        if spec.get("banner"):                                                      # 처마 밑 짙은 현수막 (글자 없음)
            face(m, f, tile(0.35, L * 0.55, 1.45, 2.45, H("#3a3d42"), [(0.42, L * 0.55 - 0.07, 1.52, 1.58, C["swh"]), (0.42, L * 0.55 - 0.07, 2.32, 2.38, C["swh"])]), 0.35)
            blob(m, *f.p(0.9, 1.95, 0.37), 0.22, C["swh"], seg=6, leafy=False)
            for sb_ in (0.35, L * 0.55): f.beam(m, (sb_, 2.45, 0.0), (sb_, 2.45, 0.35), 0.03, 0.03, C["steel"])
    elif rk == "mono": mono_roof(m, f, D, yw + 0.6, yw + 0.05, rc, ybase=yw); top = yw + 0.6
    elif rk == "none": top = yw                                                       # 줄지붕 (row 가 여러 채를 한 지붕으로 덮어요)
    else: flat_top(m, f, D, yw, seed=seed); top = yw + 1.9
    # 벽 소품
    if spec.get("ac") and fl >= 2: ac(m, f, L * 0.75, h1 + 0.4)
    pipe(m, f, L - 0.12, 0.0, yw, col=H("#d9d6cf"), o=0.05, w=0.07)                 # 빗물관
    return f, yw, top


def annex(m, f, D, h, rc, seed):
    """본채 뒤 낮은 창고: 시멘트 벽 + 뒤로 흐르는 외쪽 골함석 지붕 + 작은 문."""
    L = f.L; wc = tone(C["conc"], seed, 0.06)
    for g in (Fr(f.xz(0, -D), f.xz(0, 0)), Fr(f.xz(L, 0), f.xz(L, -D))): g.quad(m, 0, g.L, 0, h, 0, wc)
    bk = Fr(f.xz(L, -D), f.xz(0, -D)); d0 = max(0.2, L * 0.4 - 0.85); d1 = d0 + 0.85        # 뒷벽: 문 자리는 비우고 문은 안으로 들여서
    wall(m, bk, 0.0, h, wc, [(d0, d1, 0.0, 1.9, 0.12)], cw=3.0, ch=3.0, amt=0.03, seed=seed)
    bk.quad(m, d0, d1, 0.0, 1.9, -0.12, H("#6e6a62"))
    mono_roof(m, f, D, h + 0.5, h, rc, oh=0.15, side=0.12, ybase=h)


# ── 줄 배치 ───────────────────────────────────────────────────────────────────
RUN_COLS = (("grey", 0.28), ("blue", 0.22), ("or", 0.22), ("red", 0.16), ("bslate", 0.12))


def row(m, line, side, hw, s_from, s_to, specs, depth=(7.5, 9.5)):
    """line 을 따라 side(+1 오른쪽, -1 왼쪽) 줄. specs 는 (폭, spec) 목록. 돌려주는 값: [(f, yw, top)].
    이웃한 1층 박공 가게 2~4 채는 처마 높이·깊이·경사를 맞추고 한 지붕(바랜 함석 색 하나)으로 이어 덮어요 —
    위에서 볼 때 작은 지붕이 바둑판처럼 늘어서 보이지 않고, 사진처럼 지붕이 줄로 이어져 보여요."""
    out = []; s = s_from; k = 0
    rr0 = np.random.default_rng(int(hw * 100) + (0 if side > 0 else 7) + int(s_from * 10) + int(line.len))
    run, par, left = [], None, 0
    def close():
        nonlocal run, par
        if not run: return
        fa = [r[0] for r in run]
        A, B = (fa[-1].xz(0), fa[0].xz(fa[0].L)) if side > 0 else (fa[0].xz(0), fa[-1].xz(fa[-1].L))
        top = gable_side(m, Fr(A, B), par["D"], run[0][1], par["rc"], pitch=par["pitch"], oh=par["oh"], wallc=par["wallc"])
        for i in range(len(out) - len(run), len(out)): out[i] = (out[i][0], out[i][1], top)
        run = []
    while s < s_to - 1.5 and k < len(specs):
        w, sp = specs[k]; e = min(s + w, s_to)
        pa, pb = line.at(s, side * hw), line.at(e, side * hw)
        a, b = (pb, pa) if side > 0 else (pa, pb)                  # 밖(골목)에서 볼 때 왼쪽 → 오른쪽
        sd = 1000 + k * 17 + (0 if side > 0 else 500) + int(hw * 10); rr = np.random.default_rng(sd)
        sp = dict(sp)
        ok = sp.get("fl", 1) == 1 and sp.get("roof", ("gs", "or"))[0] == "gs"
        if not ok or left == 0: close()
        if ok:
            if not run:
                left = int(rr0.integers(2, 5)); names, wts = zip(*RUN_COLS)
                wk = sp.get("wall", "cream"); wpair = WALLS[wk]
                par = dict(rc=str(rr0.choice(names, p=np.array(wts) / sum(wts))), pitch=float(rr0.uniform(0.22, 0.42)),
                           h1=float(rr0.uniform(3.0, 3.9)), D=float(rr0.uniform(*depth)), oh=float(rr0.uniform(0.35, 0.6)),
                           wallc=wpair[0] if wk in ("brick", "gbrick") else wpair[1])
            sp["roof"] = ("none", None); sp["h1"] = par["h1"]; D = par["D"]
        else:
            D = sp.get("D", rr.uniform(*depth))
            sp.setdefault("h1", rr.uniform(3.15, 3.75) if sp.get("fl", 1) == 1 else 3.3); sp.setdefault("pitch", rr.uniform(0.24, 0.4))
        out.append(shophouse(m, a, b, D, sp, seed=sd))
        if ok:
            run.append((out[-1][0], out[-1][1])); left -= 1
            if left == 0: close()
        if sp.get("rear", True) and rr.random() < 0.6:                 # 뒤에 덧댄 낮은 창고 (외쪽 지붕)
            f = out[-1][0]; w0 = rr.uniform(0.0, 0.25) * f.L; w1 = f.L - rr.uniform(0.0, 0.3) * f.L
            annex(m, Fr(f.xz(w1, -D), f.xz(w0, -D)), rr.uniform(2.8, 5.0), rr.uniform(2.4, 2.9), ["grey", "blue", "grey", "bslate", "red"][int(rr.integers(5))], sd)
        s = e + sp.get("gap", 0.0); k += 1
    close()
    return out


def market_rows(m):
    T = []
    # 큰 골목 서쪽(진행 방향 = 북 → 남, 오른쪽 = 서쪽) — 사진 1 왼쪽 줄: '청춘부라보' 박공 가게, 미닫이 유리 가게들
    west = [
        (6.2, dict(fl=2, wall="cream", roof=("flat", None), front="glass", sign="sgr", psign="sred", ac=True)),
        (4.6, dict(wall="mint", roof=("gs", "blue"), front="glass", sign="swh", awn=("awg", "aww"))),
        (5.0, dict(wall="brick", roof=("gs", "red"), front="shutter", low=1.4, sign="sblu")),
        (4.4, dict(wall="yel", roof=("gs", "or"), front="open", sign="sred", awn=("awr", "aww"))),
        (4.6, dict(wall="cream", roof=("gs", "grey"), front="glass", sign="sye")),
        (6.8, dict(wall="cream", roof=("gf", "bslate"), front="wood", h1=3.1, fy1=2.6, gcol="plank", banner=True, gpitch=0.62)),   # 청춘부라보 자리 (원점 북쪽)
        (4.8, dict(wall="cream", roof=("gs", "blue"), front="glass", sign="sgr", psign="swh")),
        (4.2, dict(wall="pink", roof=("gs", "or"), front="open", sign="sye", awn=("awb", "aww"))),
        (5.6, dict(fl=2, wall="brick", roof=("gs", "grey"), front="glass", sign="sred", ac=True)),
        (4.6, dict(wall="mint", roof=("gs", "or"), front="shutter", low=1.7, sign="swh")),
        (5.2, dict(wall="yel", roof=("gs", "bslate"), front="glass", sign="sblu", awn=("awr", None))),
        (4.8, dict(wall="cream", roof=("gs", "red"), front="open", sign="sgr")),
        (5.0, dict(fl=2, wall="sky", roof=("flat", None), front="glass", sign="sred", psign="sye")),
        (5.0, dict(wall="brick", roof=("gs", "or"), front="glass", sign="swh")),
        (4.8, dict(wall="cream", roof=("gs", "blue"), front="open", sign="sred", awn=("awg", "aww"))),
        (5.0, dict(wall="yel", roof=("gs", "or"), front="glass", sign="sblu")),
    ]
    T += row(m, LM, +1, HW_MAIN, 4.2, LM.len - 4.5, west)
    # 큰 골목 동쪽 — 사진 1 오른쪽 줄: 깊은 줄무늬 천막 아래 좌판들 (1층 가게 + 2층 몇 채)
    east = [
        (5.8, dict(fl=2, wall="yel", roof=("gs", "blue"), front="glass", sign="sred", psign="sred")),          # '식품' 세로 간판 가게
        (4.8, dict(wall="cream", roof=("gs", "or"), front="open", sign="sye", awn=("awr", "aww"), deep=2.6)),
        (5.2, dict(wall="mint", roof=("gs", "blue"), front="open", sign="sgr", awn=("awb", "awy"), deep=2.6)),
        (4.6, dict(wall="brick", roof=("gs", "or"), front="glass", sign="swh", awn=("awr", "aww"), deep=2.4)),
        (6.0, dict(wall="cream", roof=("gs", "red"), front="open", sign="sred", awn=("awr", "aww"), deep=2.8)),
        (5.4, dict(wall="yel", roof=("gs", "bslate"), front="open", sign="sblu", awn=("awb", "aww"), deep=2.8)),
        (4.8, dict(fl=2, wall="pink", roof=("gs", "or"), front="glass", sign="sgr", psign="swh", ac=True)),
        (5.0, dict(wall="cream", roof=("gs", "blue"), front="open", sign="sye", awn=("awr", "aww"), deep=2.4)),
        (4.4, dict(wall="mint", roof=("gs", "or"), front="shutter", low=1.5, sign="sred")),
        (5.6, dict(wall="brick", roof=("gs", "green"), front="glass", sign="swh", awn=("awg", "aww"))),
        (5.0, dict(wall="cream", roof=("gs", "or"), front="open", sign="sred", awn=("awr", "aww"), deep=2.4)),
        (5.4, dict(fl=2, wall="cream", roof=("flat", None), front="glass", sign="sblu", psign="sred")),
        (5.0, dict(wall="yel", roof=("gs", "blue"), front="glass", sign="sgr")),
        (5.0, dict(wall="brick", roof=("gs", "red"), front="open", sign="swh", awn=("awb", "aww"))),
    ]
    T += row(m, LM, -1, HW_MAIN, 4.2, LM.len - 4.2, east)
    # 들머리 골목 (서 → 동): 북쪽 줄 = 왼쪽(-1), 남쪽 줄 = 오른쪽(+1). 북쪽 첫 자리는 회색 3층 건물.
    north = [
        (4.6, dict(wall="brick", roof=("gs", "red"), front="glass", sign="sred", psign="swh")),
        (5.2, dict(wall="cream", roof=("gs", "blue"), front="open", sign="sgr", awn=("awg", "aww"))),
        (5.0, dict(fl=2, wall="yel", roof=("gs", "or"), front="glass", sign="sblu", ac=True)),
        (4.4, dict(wall="mint", roof=("gs", "bslate"), front="shutter", low=1.3, sign="swh")),
        (5.4, dict(wall="cream", roof=("gs", "or"), front="open", sign="sred", awn=("awr", "aww"))),
        (5.0, dict(wall="brick", roof=("gs", "grey"), front="glass", sign="sye")),
        (5.0, dict(wall="pink", roof=("gs", "blue"), front="glass", sign="sgr", psign="sred")),
        (4.8, dict(wall="yel", roof=("gs", "red"), front="open", sign="sblu", awn=("awb", "aww"))),
    ]
    T += row(m, LE, -1, HW_ENT, 17.0, LE.len - 4.5, north)
    south = [
        (5.6, dict(fl=2, wall="cream", roof=("flat", None), front="glass", sign="sred", psign="sgr", ac=True)),
        (4.6, dict(wall="brick", roof=("gs", "or"), front="open", sign="swh", awn=("awr", "aww"))),
        (5.0, dict(wall="mint", roof=("gs", "blue"), front="glass", sign="sred")),
        (4.8, dict(wall="yel", roof=("gs", "bslate"), front="glass", sign="sgr", awn=("awg", "aww"))),
        (5.6, dict(wall="cream", roof=("gs", "red"), front="open", sign="sye", awn=("awb", "aww"))),
        (4.6, dict(wall="brick", roof=("gs", "or"), front="shutter", low=1.6, sign="sblu")),
        (5.2, dict(fl=2, wall="pink", roof=("gs", "blue"), front="glass", sign="swh", psign="sred")),
        (5.0, dict(wall="cream", roof=("gs", "or"), front="open", sign="sred", awn=("awr", "aww"))),
        (4.8, dict(wall="mint", roof=("gs", "red"), front="glass", sign="sgr")),
        (5.0, dict(wall="yel", roof=("gs", "green"), front="glass", sign="sblu")),
    ]
    T += row(m, LE, +1, HW_ENT, 6.0, LE.len - 4.5, south)
    return T


# ── 들머리: 회색 3층 건물과 초록 시장 문 (사진 5) ────────────────────────────────
def gate_building(m):
    """교동남로 모퉁이의 3층 회색 판넬 건물: 서쪽(교동남로 쪽) 앞면 1층 카페 + 빨간 차양 + 초록 간판 판, 위 큰 창."""
    gd = (GN_N - E) / np.linalg.norm(GN_N - E)                   # 교동남로 북쪽 방향
    ed = (J1 - E) / np.linalg.norm(J1 - E)                       # 골목 방향
    sw = E + ed * 4.2 + gd * 3.2                                 # 남서 모서리 (교동남로 동쪽 가, 골목 북쪽 가)
    W_, Dd = 11.5, 12.5                                          # 교동남로 따라 폭, 골목 따라 깊이
    nw = sw + gd * W_; se = sw + ed * Dd; ne = nw + ed * Dd
    Hh = 10.6
    fw = Fr(nw, sw)                                              # 서쪽 앞면 (밖에서 볼 때 왼쪽 = 북)
    fs = Fr(sw, se)                                              # 남쪽(골목) 면
    fe = Fr(se, ne); fn = Fr(ne, nw)
    for f in (fw, fs, fe, fn):                                   # 회색 판넬: 칸마다 조금씩 다른 회색 + 줄눈
        L = f.L; holes = []
        if f is fw: holes = [(0.6, L - 0.5, 0.0, 3.3, 0.35)] + [(a, b, 4.3 + 3.2 * k, 5.9 + 3.2 * k, 0.18) for k in range(2) for a, b in ((1.2, 3.6), (4.4, 6.8), (7.6, 10.4))]
        if f is fs: holes = [(0.8, 6.0, 0.0, 3.3, 0.3)] + [(a, b, 4.3 + 3.2 * k, 5.9 + 3.2 * k, 0.18) for k in range(2) for a, b in ((1.5, 4.5), (6.5, 9.5))]
        if f is fe: holes = [(1.0, 2.1, 0.0, 2.2, 0.2), (3.4, 5.2, 1.0, 2.2, 0.15)] + [(a, b, 4.3 + 3.2 * k, 5.6 + 3.2 * k, 0.15) for k in range(2) for a, b in ((1.4, 2.8), (5.0, 6.4), (8.6, 10.0))]   # 뒷면: 뒷문, 층마다 창
        if f is fn: holes = [(2.5, 3.7, 1.2, 2.2, 0.15)] + [(a, b, 4.3 + 3.2 * k, 5.6 + 3.2 * k, 0.15) for k in range(2) for a, b in ((1.6, 3.0), (5.5, 6.9), (9.4, 10.8))]
        wall(m, f, 0.0, Hh, C["panel"], holes, cw=1.2, ch=1.06, amt=0.07, seed=int(L * 10))   # 판넬은 칸마다 다른 회색 (줄눈을 겹쳐 그리지 않아요)
        for (a, b, y0, y1, dep) in holes:
            if y0 > 0.5: window(m, f, a, b, y0, y1, dep=dep, frame=H("#2e3236"), panes=3 if b - a > 2.5 else 2, sill=H("#5a5e62"),
                                grille=C["steel"] if (f is fe or f is fn) and y0 < 3 else None, seed=int(a * 7))
            else: f.quad(m, a, b, y0, y1, -dep, H("#5d5a55"))                                   # 뒷문 (안으로 들여서)
        f.box(m, -0.05, L + 0.05, Hh, Hh + 0.25, -0.05, 0.08, H("#55595d"))      # 꼭대기 덮개
    # 1층 카페 (서쪽): 유리 + 빨간 차양 + 초록 간판 판 / 골목 쪽 가게
    glass_front(m, fw, 0.6, fw.L - 0.5, 0.0, 3.3, 77, n=5, frame=H("#2e3236"))
    sign(m, fw, 1.0, 4.6, 3.55, 4.35, C["sgr"], o=0.02, dep=0.12, edge=H("#1f6a38"), marks=[(0.05, 0.95, 0.12, 0.2, C["swh"]), (0.05, 0.95, 0.8, 0.88, C["swh"])])
    sign(m, fw, 5.6, 8.6, 3.6, 4.1, H("#d9a531"), o=0.02, dep=0.08)
    awning(m, fw, 4.6, 8.4, 3.35, 1.0, 0.4, H("#d5545e"), None, val=0.22, arms=True, boxed=True)
    awning(m, fw, 1.0, 4.4, 3.2, 0.7, 0.25, C["aww"], None, val=0.15, arms=False, boxed=True)
    glass_front(m, fs, 0.8, 6.0, 0.0, 3.3, 78, n=4, frame=H("#2e3236"))
    for k, (a, b) in enumerate(((6.6, 7.8), (8.2, 9.4), (9.8, 11.0))):                          # 벽에 붙인 차림표 판 (빨강 바탕 색 덩어리)
        sign(m, fs, a, b, 1.2, 2.4, H("#c8402f"), o=0.02, dep=0.05,
             marks=[(0.1, 0.45, 0.55, 0.9, H("#f0c040")), (0.55, 0.9, 0.55, 0.9, H("#5aa05a")), (0.1, 0.45, 0.1, 0.45, H("#e8e3d6")), (0.55, 0.9, 0.1, 0.45, H("#d94f3d"))])
    fw.box(m, 0.0, fw.L, 0.0, 0.15, 0.0, 0.06, H("#4f5357"))
    for (s_, y_) in ((7.2, 3.9), (3.6, 7.1)): ac(m, fe, s_, y_)                                   # 뒷면 실외기·빗물관
    pipe(m, fe, fe.L - 0.25, 0.0, Hh, col=H("#c9ccc8"), o=0.06, w=0.08); pipe(m, fn, 0.3, 0.0, Hh, col=H("#c9ccc8"), o=0.06, w=0.08)
    # 옥상
    m.quad(P3(sw, Hh), P3(se, Hh), P3(ne, Hh), P3(nw, Hh), H("#8e948f"))
    q = (sw + ne) / 2; roof_tank(m, q[0], q[1], Hh, r=0.6, h=1.1, col=H("#e6e1d2"))
    # 노란·검정 줄 전봇대 보호대는 전봇대에서
    # 초록 시장 문: 골목 어귀를 가로질러 교동남로와 나란히 (사진 5 오른쪽)
    g0 = E + ed * 3.0 + gd * (3.2 - 0.3); g1 = E + ed * 3.0 - gd * 3.4
    gm = (g0 + g1) / 2; gl = np.linalg.norm(g1 - g0); gy = np.arctan2(-(g1 - g0)[1], (g1 - g0)[0])
    for p in (g0, g1):
        m.box((p[0], 0.0, p[1]), (0.28, 6.4, 0.28), C["gate"], top=C["gate2"])
        m.box((p[0], 0.0, p[1]), (0.5, 0.35, 0.5), C["conc2"])
    for y in (5.2, 6.25): m.beam(P3(g0, y), P3(g1, y), 0.22, 0.22, C["gate"])
    ff = Fr(g0, g1); sa_, sb_ = gl * 0.11, gl * 0.89                                             # 초록 간판 판 (글자 없음): 옆면 + 앞뒤 칸 나눔
    for y in (5.3, 6.3): m.quad(ff.p(sa_, y, -0.06), ff.p(sb_, y, -0.06), ff.p(sb_, y, 0.06), ff.p(sa_, y, 0.06), C["gate2"])
    for ss in (sa_, sb_): m.quad(ff.p(ss, 5.3, -0.06), ff.p(ss, 6.3, -0.06), ff.p(ss, 6.3, 0.06), ff.p(ss, 5.3, 0.06), C["gate2"])
    rects = [(gl * 0.13, gl * 0.87, 5.38, 6.22, C["gate"]), (gl * 0.15, gl * 0.85, 5.48, 5.53, H("#d9e8c8")), (gl * 0.15, gl * 0.85, 6.07, 6.12, H("#d9e8c8"))]
    for k in range(6):                                                                            # 가로 장식 칸 (같은 면에 색 칸으로)
        s_ = gl * (0.16 + 0.68 * (k + 0.5) / 6); rects.append((s_ - 0.25, s_ + 0.25, 5.62, 5.98, H("#e0b93a") if k % 2 else C["swh"]))
    for o in (0.06, -0.06): face(m, ff, tile(sa_, sb_, 5.3, 6.3, C["gate2"], rects), o)
    return fw, fs


# ── 남쪽 끝: 해성식당 모퉁이 (사진 3)와 길가 장터 (사진 2) ─────────────────────────
def south_corner(m):
    """큰 골목이 남쪽 길(746513160)과 만나는 모퉁이. 서쪽: 초록 띠 간판 벽돌 식당 + 그 뒤 2층 + 바깥 철 계단.
    남쪽 길 북쪽 가(서쪽으로): 빨간 골함석 지붕 벽돌집, 그 앞 소쿠리 깔개·흰 트럭 좌판."""
    d = LM.dir(LM.len); n = np.array([-d[1], d[0]])               # 큰 골목 끝 방향(남남동)과 오른쪽(서남서)
    sd = (SOUTH[1] - SOUTH[0]) / np.linalg.norm(SOUTH[1] - SOUTH[0])  # 남쪽 길 서쪽 방향
    # 식당: 큰 골목 서쪽 끝 모퉁이 (앞면은 골목 쪽 동북동)
    p0 = LM.at(LM.len - 4.3, HW_MAIN); p1 = LM.at(LM.len + 1.5, HW_MAIN)
    f, yw, _ = shophouse(m, p1, p0, 8.0, dict(wall="brick", roof=("flat", None), front="glass", h1=3.0, fy1=2.4, sign=None), seed=4401)
    L = f.L
    ba, bb, bo = -0.3, L + 0.3, 0.7                                                                 # 초록 띠 차양 (사진 3): 윗면·밑면·옆면 + 앞면에 흰 간판과 색 칸
    m.quad(f.p(ba, 3.25, 0), f.p(bb, 3.25, 0), f.p(bb, 3.25, bo), f.p(ba, 3.25, bo), H("#2a7a44"))
    m.quad(f.p(ba, 2.45, 0), f.p(bb, 2.45, 0), f.p(bb, 2.45, bo), f.p(ba, 2.45, bo), dk(C["sgr"], 0.8))
    for ss in (ba, bb): m.quad(f.p(ss, 2.45, 0), f.p(ss, 3.25, 0), f.p(ss, 3.25, bo), f.p(ss, 2.45, bo), C["sgr"])
    W_ = L - 1.2
    face(m, f, tile(ba, bb, 2.45, 3.25, C["sgr"], [(0.6, L - 0.6, 2.6, 3.1, C["swh"])] + [(0.6 + W_ * u0, 0.6 + W_ * u1, 2.6 + 0.5 * v0, 2.6 + 0.5 * v1, c) for (u0, u1, v0, v1, c) in
              ((0.05, 0.2, 0.15, 0.85, H("#e0573f")), (0.25, 0.4, 0.15, 0.85, H("#f0c040")), (0.45, 0.6, 0.15, 0.85, H("#5aa05a")), (0.65, 0.8, 0.15, 0.85, H("#e0573f")))]), bo)
    psign(m, f, 0.3, 3.4, 6.6, 0.75, C["swh"], edge=C["sred"], o0=0.2, th=0.28)                # 큰 세로 간판
    # 뒤 2층 크림 집 + 바깥 철 계단 (분홍 옆판, 파랑 디딤판)
    q0 = f.xz(-0.2, -8.0); q1 = f.xz(L + 0.6, -8.0)
    f2, yw2, _ = shophouse(m, q0, q1, 7.0, dict(fl=2, wall="yel", roof=("gs", "grey"), front="glass", sign=None, h1=3.0), seed=4402)
    st = Fr(f.xz(-0.1, -0.6), f.xz(-0.1, -9.0))                 # 식당 남쪽 옆벽을 따라 뒤 2층으로 오르는 계단 (o < 0 = 벽 바깥)
    for k in range(13):                                          # 디딤판
        y = 0.25 + k * 0.24; s = 0.3 + k * 0.42
        st.box(m, s, s + 0.4, y, y + 0.05, -1.0, -0.05, H("#3f7fc8"))
    for o in (-0.05, -1.0):
        st.beam(m, (0.1, 0.0, o), (5.8, 3.3, o), 0.08, 0.22, H("#c0465a"))
        st.beam(m, (0.1, 1.0, o), (5.9, 4.3, o), 0.05, 0.05, H("#3f7fc8"))
        for k in range(5): s = 0.4 + k * 1.3; st.beam(m, (s, 0.12 + s * 0.57, o), (s, 1.12 + s * 0.57, o), 0.04, 0.04, H("#3f7fc8"))
    st.box(m, 5.8, 8.4, 3.15, 3.3, -1.1, 0.0, H("#c0465a"))       # 층계참
    for s in (5.9, 8.3): st.beam(m, (s, 0.0, -1.05), (s, 3.2, -1.05), 0.08, 0.08, H("#c0465a"))
    # 모퉁이 소품: 나무 화단 상자, 고무 함지, 화분, 플라스틱 의자
    c = f.xz(L * 0.5, 1.3)
    flower_box(m, *f.xz(L - 0.6, 1.0), f.yaw, L=1.3, kind="leaf", seed=9)
    m.cyl(tuple(f.xz(L + 0.4, 1.4)), 0.48, 0.62, 0.0, 0.42, H("#b5552e"), seg=14, top=H("#8a3f22"))
    stool(m, *f.xz(1.0, 0.6), col=H("#2fa59a")); crate_stack(m, *f.xz(2.2, 0.5), f.yaw, 3)
    # 남쪽 길 북쪽 가: 빨간 골함석 지붕 붉은 벽돌집 (사진 2), 앞에 깔개 장터와 흰 트럭
    a = LS.at(9.5, -5.2); b = LS.at(23.0, -5.2)
    fh, ywh, _ = shophouse(m, a, b, 7.0, dict(wall="brick", roof=("gs", "red"), front="wood", h1=2.9, fy1=2.3, pitch=0.25, fs=(5.5, 9.0)), seed=4403)
    for (s0, s1) in ((1.0, 2.4), (10.2, 11.6)): window(m, fh, s0, s1, 1.0, 2.0, dep=0.12, frame=C["alu"], seed=int(s0))
    pipe(m, fh, 7.3, 0.0, 4.4, col=H("#c9ccc8"), o=0.2, w=0.3)                                # 은색 연통
    mat_goods(m, *LS.at(15.0, -2.6), fh.yaw, L=5.0, W=1.8, seed=3)
    mini_truck(m, *LS.at(21.5, -2.4), fh.yaw + np.pi, seed=4)
    for k, s in enumerate((11.0, 12.2)): stall_table(m, *LS.at(s, -4.4), fh.yaw, L=0.9, W=0.6, seed=40 + k)


# ── 골목 소품 (사진 1) ─────────────────────────────────────────────────────────
def alley_props(m, rows):
    # 원점 둘레 '청춘부라보' 앞: 무지개 파라솔, 흰 천 좌판, 수선화 화단 상자, 나무 그루터기 의자, 화분대
    pq = lambda s, o: LM.at(s, o)
    yaw_m = np.arctan2(-LM.dir(40)[1], LM.dir(40)[0])
    parasol(m, *pq(37.2, 0.9), r=1.35, h=2.45, seed=0.2)
    stall_table(m, *pq(37.4, 1.0), yaw_m, L=1.6, W=0.75, cloth=H("#dfeae6"), seed=11)
    log_seat(m, *pq(38.9, 0.6)); log_seat(m, *pq(39.6, 0.9), r=0.18)
    flower_box(m, *pq(40.6, 2.1), yaw_m, L=1.5, kind="daff", seed=1)
    flower_box(m, *pq(31.0, 2.2), yaw_m, L=1.2, kind="leaf", seed=2)
    for k in range(4): pot(m, *pq(32.4 + k * 0.55, 1.95 - 0.12 * k), r=0.2, flower="cyc")
    stall_table(m, *pq(34.4, 1.3), yaw_m, L=1.3, W=0.6, cloth=H("#e8e8e4"), seed=12)
    # 쭉 늘어선 좌판·소품 (서쪽 줄 앞)
    for k, s in enumerate((8.0, 20.0, 27.5, 52.0, 64.0, 74.0)):
        if k % 2 == 0: parasol(m, *pq(s, 1.1 + 0.2 * (k % 3)), r=1.2, h=2.3, seed=k * 0.7)
        stall_table(m, *pq(s + 0.3, 1.4), yaw_m, L=1.4, W=0.7, seed=20 + k)
    for k, s in enumerate((15.5, 31.0, 58.0, 70.0)):
        flower_box(m, *pq(s, 2.3), yaw_m, L=1.2, kind="daff" if k % 2 else "leaf", seed=30 + k)
    # 동쪽 줄 천막 아래 좌판 (깊은 천막 밑)
    for k, s in enumerate(np.arange(10.0, 66.0, 3.6)):
        if 30 < s < 35: continue
        stall_table(m, *pq(s, -1.6), yaw_m, L=1.9, W=0.85, cloth=[C["table"], H("#e9d7a8"), H("#c9e0f0")][k % 3], seed=50 + k)
        if k % 3 == 1: crate_stack(m, *pq(s + 1.2, -2.5), yaw_m, 2)
        if k % 4 == 2:
            for j in range(3): basket(m, *pq(s - 0.4 + j * 0.45, -1.35), 0.8, 0.2, 0.1)
    bicycle(m, *pq(33.2, -2.35), yaw_m + 0.1)                                                      # 옛 자전거
    for s in (24.6, 48.5, 61.0): stool(m, *pq(s, -2.4)); stool(m, *pq(s + 0.45, -2.5), col=H("#2f7fd0"))
    # 들머리 골목 소품
    ye = np.arctan2(-LE.dir(10)[1], LE.dir(10)[0])
    for k, s in enumerate((12.0, 24.0, 37.0, 49.0)):
        stall_table(m, *LE.at(s, -1.2), ye, L=1.4, W=0.7, seed=70 + k)
        if k % 2 == 0: parasol(m, *LE.at(s + 2.0, -0.9), r=1.15, h=2.3, seed=k)
        flower_box(m, *LE.at(s + 5.0, 1.8), ye, L=1.2, kind="daff" if k % 2 else "leaf", seed=80 + k)
    mat_goods(m, *LE.at(30.5, 1.0), ye, L=2.6, W=1.2, seed=8)


# ── 바닥 ──────────────────────────────────────────────────────────────────────
def fade_col(col, t): return mix(col, MAPBG, float(np.clip(t, 0, 1)) ** 1.2)


def _clip(poly, cuts):
    """반평면들로 다각형 자르기 (pt, n): (p - pt)·n >= 0 만 남겨요."""
    for (pt, n) in cuts:
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]; da, db = np.dot(a - pt, n), np.dot(b - pt, n)
            if da >= 0: out.append(a)
            if (da >= 0) != (db >= 0): out.append(a + (b - a) * (da / (da - db)))
        poly = out
        if len(poly) < 3: return []
    return poly


def strip(m, line, sb, ob, y, colfn, fadefn, cuts=()):
    """바닥 띠를 겹치지 않는 칸으로: sb·ob = 길이·옆 칸 경계, colfn(i, j, s, o) = 칸 색(None 이면 비움),
    fadefn(s, o) = 꼭짓점마다 지도 바탕색으로 스며드는 정도(0~1, 꼭짓점 색이라 계단 없이 부드럽게). cuts = 다른 길과 겹치지 않게 자르는 반평면."""
    for i in range(len(sb) - 1):
        for j in range(len(ob) - 1):
            s0, s1, o0, o1 = sb[i], sb[i + 1], ob[j], ob[j + 1]
            c = colfn(i, j, (s0 + s1) / 2, (o0 + o1) / 2)
            if c is None: continue
            so = [(s0, o0), (s1, o0), (s1, o1), (s0, o1)]
            poly = [line.at(a, b) for a, b in so]; cols = [mix(c, MAPBG, float(np.clip(fadefn(a, b), 0, 1)) ** 1.2) for a, b in so]
            if cuts:
                clipped = _clip(poly, cuts)
                if not clipped: continue
                if len(clipped) != 4 or any(np.linalg.norm(p - q) > 1e-6 for p, q in zip(clipped, poly)):
                    cc = mix(c, MAPBG, float(np.clip(fadefn((s0 + s1) / 2, (o0 + o1) / 2), 0, 1)) ** 1.2); poly, cols = clipped, [cc] * len(clipped)
            n0 = len(m.p)
            for p, cc in zip(poly, cols): m.p.append(P3(p, y)); m.c.append(cc)
            for k in range(1, len(poly) - 1): m.i += [n0, n0 + k, n0 + k + 1]


def _sbreaks(s0, s1, blk=1.14, jt=0.06):
    out = [s0]; s = s0
    while s < s1 - 1e-6:
        s = min(s + blk, s1); out.append(s)
        if s < s1 - 1e-6: s = min(s + jt, s1); out.append(s)
    return out


def ground(m):
    """바닥: 보도블록 골목 두 줄 + 교동남로·남쪽 길 아스팔트. 줄눈·배수 홈·차선은 모두 같은 면의 색 칸이라 겹쳐 뜬 무늬가 없어요.
    길이 만나는 곳은 반평면으로 잘라 서로 겹치지 않고, 바깥 끝·옆은 꼭짓점 색으로 5~10 m 에 걸쳐 지도 바탕색(#fff5e7)으로 스며들어요."""
    def alley(line, hw, s0, s1, fade0, cuts, seed):
        w = 2 * hw - 0.74
        ob = [-hw, -hw + 0.13, -hw + 0.37, 0.0, hw - 0.37, hw - 0.13, hw]
        sb = _sbreaks(s0, s1)
        def col(i, j, s, o):
            if j in (1, len(ob) - 3): return tone(H("#8f908c"), i + seed, 0.03)                    # 가장자리 배수 홈 줄
            if i % 2 == 1: return C["pjoint"]                                                       # 블록 줄눈
            return tone(mix(C["pave"], C["pave2"], _soft(s * 3, o * 5 + seed, 0.5)), i * 31 + j * 7 + seed, 0.035)
        strip(m, line, sb, ob, 0.02, col, lambda s, o: (fade0[0] - s) / fade0[1] if fade0 else 0.0, cuts)
    # 큰 골목: 북쪽(J1 너머)은 6 m 에 걸쳐 스며들고, 남쪽 끝은 남쪽 길 북쪽 가장자리에서 잘라요
    nLS = LS.at(0.0, 1.0) - LS.at(0.0, 0.0)
    alley(LM, HW_MAIN, -7.0, LM.len + 4.0, (-1.0, 6.0), [(LS.at(0.0, 3.3), nLS)], 0)
    # 들머리 골목: 교동남로 동쪽 가장자리와 큰 골목 서쪽 가장자리 사이만
    LG = Line([GN_N, E, GN_S]); sE = LG.L[1]
    nG = (LG.at(sE, -1.0) - LG.at(sE, 0.0)); nM = LM.at(0.0, 1.0) - LM.at(0.0, 0.0)
    alley(LE, HW_ENT, 0.0, LE.len + 4.0, None, [(LG.at(sE, -3.6), nG), (LM.at(0.0, HW_MAIN), nM)], 3)
    # 교동남로 (들머리 앞 아스팔트, 가운데 노란 겹줄; 남·북 끝과 양옆으로 스며듦)
    sb = sorted(set(np.round(np.arange(sE - 26.0, sE + 22.0 + 1e-6, 2.0), 4)) | {round(sE - 3.6, 4), round(sE + 3.6, 4)})
    ob = [-9.6, -6.6, -3.6, -0.18, -0.06, 0.06, 0.18, 3.6, 6.6, 9.6]
    def gcol(i, j, s, o):
        if o < -3.6 and abs(s - sE) < 3.6: return None                                              # 들머리 골목 자리 (겹치지 않게 비움)
        if j in (3, 5) and abs(s - sE) > 6: return H("#e2b33c")
        return tone(mix(C["asph"], C["asph2"], _soft(s, o * 3, 0.5)), i * 13 + j, 0.03)
    def gfade(s, o): return max((abs(o) - 3.6) / 6.0, ((sE - 16.0) - s) / 10.0, (s - (sE + 12.0)) / 10.0)
    strip(m, LG, sb, ob, 0.015, gcol, gfade)
    # 남쪽 길 (아스팔트, 가운데 흰 점선, 남쪽 가장자리 흰 줄), 서쪽 끝·양옆으로 스며듦
    sb = list(np.arange(-6.0, 30.0 + 1e-6, 1.5))
    ob = [-9.3, -6.3, -3.3, -3.0, -2.86, -0.07, 0.07, 3.3, 6.3, 9.3]
    def scol(i, j, s, o):
        if o > 3.3 and s < 6.0: return None                                                         # 큰 골목이 들어오는 자리
        if j == 3 and -2.0 < s < 24.0: return C["line"]
        if j == 5 and -1.0 < s < 22.0 and i % 2 == 0: return C["line"]
        return tone(mix(C["asph"], C["asph2"], _soft(s, o * 3, 0.5)), i * 17 + j, 0.03)
    def sfade(s, o): return max((abs(o) - 3.3) / 6.0, (s - 21.0) / 9.0, (-1.0 - s) / 5.0)
    strip(m, LS, sb, ob, 0.015, scol, sfade)


# ── 전봇대·전깃줄 ──────────────────────────────────────────────────────────────
def concrete_pole(m, x, z, yaw, h=10.0, trans=False, stripe=False):
    """콘크리트 전봇대: 가는 원뿔대, 완금(가로대) 두 단, 애자, 변압기 두 통, 감은 통신선."""
    m.cyl((x, z), 0.19, 0.12, 0.0, h, C["pole"], seg=9, top=C["pole2"])
    if stripe:
        for k in range(4): m.cyl((x, z), 0.2, 0.195, 0.2 + k * 0.4, 0.4 + k * 0.4, H("#e2b33c") if k % 2 == 0 else C["sbk"], seg=9, cap=False)
    co, si = np.cos(yaw), np.sin(yaw); ends = []
    for y, w in ((h - 0.35, 2.2), (h - 1.2, 1.7)):
        a = np.array([x - w / 2 * co, y, z + w / 2 * si]); b = np.array([x + w / 2 * co, y, z - w / 2 * si])
        m.beam(a, b, 0.1, 0.12, C["steel"])
        m.beam(np.array([x, y - 0.6, z]), a * 0.6 + np.array([x, y, z]) * 0.4, 0.04, 0.04, C["steel"])
        for t in (0.04, 0.5, 0.96):
            q = a + (b - a) * t; m.cyl((q[0], q[2]), 0.06, 0.045, y + 0.06, y + 0.24, C["insul"], seg=6); ends.append(q + [0, 0.22, 0])
    if trans:
        for sg in (-1, 1):
            cx, cz = x + 0.42 * si + sg * 0.33 * co, z + 0.42 * co - sg * 0.33 * si
            m.cyl((cx, cz), 0.26, 0.26, h - 3.6, h - 2.5, C["trans"], seg=12, top=dk(C["trans"], 0.9))
            m.cyl((cx, cz), 0.06, 0.05, h - 2.5, h - 2.3, C["insul"], seg=6)
        m.beam((x, h - 2.7, z), (x + 0.42 * si, h - 2.7, z + 0.42 * co), 0.1, 0.1, C["steel"])
        m.beam((x - 0.5 * co, h - 3.65, z + 0.5 * si), (x + 0.5 * co, h - 3.65, z - 0.5 * si), 0.08, 0.08, C["steel"])
    for k in range(3):                                                            # 감아 둔 통신선 뭉치
        yy = 5.6 + k * 0.08; tube(m, (x - 0.32 * si, yy, z - 0.32 * co), (x - 0.34 * si, yy + 0.05, z - 0.34 * co), 0.28 - 0.03 * k, C["wire"], seg=10, caps=False)
    m.box((x + 0.2 * si, 2.3, z + 0.2 * co), (0.28, 0.42, 0.04), C["swh"], yaw=yaw)
    return ends + [np.array([x, 7.2, z]), np.array([x, 6.6, z])]


def wire(m, a, b, sag=0.45, n=6, w=0.028):
    """처진 전깃줄: 세모 단면 관(뚜껑 없음)으로 가볍게."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); sag = sag * max(0.4, L / 20)
    pts = [a + (b - a) * (k / n) - np.array([0, sag * 4 * (k / n) * (1 - k / n), 0]) for k in range(n + 1)]
    d = (b - a); d[1] = 0; d = d / max(np.linalg.norm(d), 1e-6); sd = np.array([-d[2], 0, d[0]])
    off = [sd * w * 0.6 + np.array([0, -w * 0.35, 0]), -sd * w * 0.6 + np.array([0, -w * 0.35, 0]), np.array([0, w * 0.7, 0])]
    for k in range(n):
        for j in range(3):
            m.quad(pts[k] + off[j], pts[k + 1] + off[j], pts[k + 1] + off[(j + 1) % 3], pts[k] + off[(j + 1) % 3], C["wire"])


def poles_and_wires(m, rows):
    spots = [(LM, 3.0, HW_MAIN - 0.35, True, False), (LM, 27.5, -(HW_MAIN - 0.35), False, False), (LM, 52.5, HW_MAIN - 0.35, True, False),
             (LM, 76.5, -(HW_MAIN - 0.35), False, True),
             (LE, 2.5, HW_ENT + 1.4, False, True), (LE, 22.0, -(HW_ENT - 0.3), True, False), (LE, 42.0, HW_ENT - 0.3, False, False)]
    ends = []
    for line, s, o, tr, stp in spots:
        p = line.at(s, o); d = line.dir(s); yaw = np.arctan2(-d[1], d[0]) + np.pi / 2
        ends.append(concrete_pole(m, p[0], p[1], yaw, h=10.0 if line is LM else 9.6, trans=tr, stripe=stp))
    rr = np.random.default_rng(5)
    chains = [[0, 1, 2, 3], [4, 5, 6, 0]]
    for ch in chains:
        for i in range(len(ch) - 1):
            A, B = ends[ch[i]], ends[ch[i + 1]]
            for j in (0, 1, 2, 3, 4, 5): wire(m, A[j], B[(j + (i % 2)) % 6], sag=0.5 + 0.15 * (j % 3))
            wire(m, A[6], B[6], sag=0.8, w=0.05); wire(m, A[7], B[7], sag=1.1, w=0.045)   # 굵은 통신선 (더 처짐)
            wire(m, A[7], B[6], sag=1.3, w=0.03)
    # (끝 기둥 밖으로 나가 허공에서 끊기는 줄은 두지 않아요: 모든 줄은 기둥 완금이나 벽 쇠붙이에 묶여요)
    # 집으로 들어가는 인입선 (가게 앞면 높은 곳으로)
    pole_pts = [e[7] for e in ends]
    for k, (f, yw, top) in enumerate(rows):
        if k % 2: continue
        q = f.p(f.L * (0.3 + 0.4 * rr.random()), min(yw - 0.3, 5.5), 0.05)
        best = min(range(len(pole_pts)), key=lambda i: np.linalg.norm(pole_pts[i] - q))
        if np.linalg.norm(pole_pts[best] - q) < 24:
            wire(m, ends[best][rr.integers(6)], q, sag=0.25, n=6, w=0.028)
            q2 = f.p(f.L * 0.5, 0, 0); m.box((q[0], q[1] - 0.08, q[2]), (0.14, 0.16, 0.14), C["steel"], yaw=f.yaw)   # 벽 인입 쇠붙이
    # 골목을 가로지르는 줄 여러 가닥 (얽힌 느낌)
    for i, j in ((0, 1), (1, 2), (2, 3), (5, 6), (4, 5)):
        for t in range(3):
            wire(m, ends[i][(t * 2) % 6], ends[j][(t * 2 + 3) % 6] - [0, 0.6 * t, 0], sag=0.7 + 0.3 * t, w=0.03)


def people(m):
    """장 보는 사람과 상인 몇 명 (사진 1)."""
    spots = [(LM.at(36.0, -0.3), 1.9, "#2c3346", "#2a2d35", 2, "short"),
             (LE.at(28.0, 0.2), 0.3, "#d9a531", "#2b2d42", 2, "pony")][:1]
    for k, (p, yaw, shirt, pants, pose, style) in enumerate(spots):
        standing_person(m, p[0], 0.03, p[1], yaw, H(shirt), H(pants), skin=SKIN[k % len(SKIN)], hair=HAIR[k % len(HAIR)],
                        pose=pose, style=style, sleeve="long", bag=H("#7a5b3e") if k in (0, 3) else None)


def build():
    m = Mesh()
    rows = market_rows(m)
    fw, fs = gate_building(m)
    south_corner(m)
    alley_props(m, rows)
    ground(m)
    poles_and_wires(m, rows)
    people(m)
    return m


def crop(m, spec):
    cx, cz, r = (float(v) for v in spec.split(","))
    I = np.asarray(m.i).reshape(-1, 3); P = np.asarray(m.p, float)
    cen = P[I].mean(1); keep = np.hypot(cen[:, 0] - cx, cen[:, 2] - cz) < r
    m.i = I[keep].ravel().tolist(); m.people = []
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "daeryong-market", "daeryong-market.glb")
    m = build()
    if os.environ.get("DRY_CROP"): m = crop(m, os.environ["DRY_CROP"])
    print("tris", len(m.i) // 3)
    os.environ.setdefault("GLB_BAKE_LMAX", "8.0")                 # 그늘 굽기 칸: 4 m (작은 가게 골목이라 이 정도면 충분, 파일을 가볍게)
    presplit(m, lmax=8.0)
    print("presplit tris", len(m.i) // 3)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    save_small(m, out, "daeryong-market")
