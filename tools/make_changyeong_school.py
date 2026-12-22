"""인천 창영초등학교 옛 교사(1924년 준공, 인천광역시 유형문화재)를 코드로 만듭니다. (AI 생성 아님)

붉은 벽돌 2층 一자형 건물(길이 약 88 m, 폭 약 11 m). 회색 슬레이트 우진각 지붕에 박공 환기창(도머) 여섯 개와 굴뚝 셋.
1층 창은 반원 아치(벽돌 아치 + 회색 쐐기돌·받침돌), 2층 창은 네모(돌 창턱), 1층 창 아래·2층 창 위·처마 밑에 회색 돌띠.
정면(남남서, 운동장 쪽) 가운데보다 조금 동쪽에 앞으로 나온 박공 칸(흰 반원 띠·교표)이 있고, 그 1층에 뾰족 아치
돌테 현관(주황 나무 문)이 달린 작은 박공 현관이 붙어 있어요. 창은 칸(교실)마다 네 개씩이고 칸 사이에 선홈통이 내려와요.
뒤쪽 가운데에는 계단실이 튀어나와 있고(지도의 별관과 이어져요), 서쪽 끝·동쪽에 굴뚝이 있어요.
건물은 운동장보다 약 1.8 m 높은 축대 위에 있어요: 건물 앞 화단(손질한 소나무·회양목·색칠한 경계석) → 아스팔트 길 →
아래 화단(기념비·동상·국기 게양대·시계 기둥·가로등) → 초록 계단식 스탠드(빨간 지붕)와 구령대·계단 → 모래 운동장.
나무는 모두 벽과 떨어진 따로 선 물체예요. 나머지 땅은 지도 바탕이 그대로 보이게 비워 둬요.

참고 자료 (치수·배치는 어림값):
  - 바닥 모양: OpenStreetMap way 1371019288 (옛 교사, ODbL), 학교 땅 way 430482095, 뒤 별관 way 1536398131·1536398132
  - 생김새(모양 참고만, 파일에 넣지 않음): 위키미디어 공용 'Changyeong elementary school.jpg',
    한국관광공사 여행 사진, 한국민족문화대백과사전 '창영국교 (구) 교사' 사진, 한국문화유산 위키 사진,
    위성 사진(도머·굴뚝·현관 박공의 위치, 스탠드·운동장 범위 — 위성 사진은 지도보다 동쪽으로 약 3.5 m 밀려 있어 바로잡음)
  - 층 높이·창 크기는 사진 속 창 너비(약 1.2 m)를 잣대로 어림: 처마 높이 약 9.3 m(축대 위), 용마루 약 12.1 m
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.639445, 37.47184].
건물은 긴 축(동남동)을 따라 s, 정면(남남서)을 t 로 두는 '건물 좌표'(x = s, z = t)로 만든 뒤 마지막에 지도 방향으로 돌려요.
사용: python tools/make_changyeong_school.py assets/changyeong-school/changyeong-school.glb
"""
import os, sys, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, _soft, map_foliage, clump_mark

# ── 건물 좌표 (OSM way 1371019288 의 네 모서리로 잡음) ─────────────────────────────
O = np.array([0.45, 0.375])                     # 네 모서리의 가운데 (지도 x, z)
U = np.array([0.9009, 0.4340])                  # 긴 축 → 동남동 (s)
N = np.array([-0.4340, 0.9009])                 # 정면 바깥 → 남남서 (t)
def to_local(x, z):
    d = np.array([x, z], float) - O; return (float(d @ U), float(d @ N))

HL, HD = 44.18, 5.65                            # 건물 반 길이·반 폭 (88.4 m × 11.3 m)
TER = 1.8                                       # 축대 높이 (운동장 = 지도 높이 0)
B = TER                                         # 건물 바닥
E = B + 9.25                                    # 처마 끝 높이
OV = 0.55                                       # 처마 내밀기
TA = math.tan(math.radians(25))                 # 지붕 물매 25°
RIDGE = E + (HD + OV) * TA                      # 용마루 높이
XR = HL + OV - (HD + OV)                        # 용마루 끝 (우진각)
BAYC = (0.5, 6.3)                               # 정면 가운데 박공 칸 (s)
BAYZ = HD + 0.45                                # 박공 칸 앞면
WB = list(np.linspace(-HL, BAYC[0], 6))         # 서쪽 날개 칸(교실) 경계: 5칸
EB = list(np.linspace(BAYC[1], HL, 5))          # 동쪽 날개: 4칸
WIN = 1.2                                       # 창 너비
PITCHW = 1.68                                   # 창 사이 (가운데~가운데)
# 높이 (건물 바닥 B 기준)
Y_PL = 0.55; Y_SB = (1.25, 1.42); Y_W1 = 1.42; Y_SPR = 3.25
Y_S2 = 5.55; Y_W2 = (5.68, 8.05); Y_LB = (8.05, 8.3); Y_TB = (8.75, 9.0); Y_WALL = 9.05
BUMP = (0.1, 8.0, -10.85)                       # 뒤 계단실 (s0, s1, t 끝)
PORCH = (0.9, 5.9, 8.5)                         # 현관 (s0, s1, t 앞)

C = {k: hexcol(v) for k, v in dict(
    stone="#cfcabc", stone2="#bdb8aa", stone3="#a9a497", cement="#b7b3a9", white="#eeeee8", white2="#dcdcd4",
    glass="#4f6475", glass2="#5a7083", glass3="#46596a", blind="#d6d3c8", reveal="#8a4a3c", reveal2="#6e3a30",
    roof="#7b8583", roof2="#6e7877", roof3="#88918e", ridge="#5a6362", soffit="#5f6a67", metal="#4a5755", metal2="#5d6a68",
    louv="#8d9a97", door="#c47a2c", door2="#a6631f", door3="#8a501a", emblem="#2f6b4f", gold="#c9b25a",
    asph="#6c6f72", asph2="#77797b", conc="#c4c1b8", conc2="#b3b0a7", lawn="#7fa556", lawn2="#6c9549", soil="#6f5d48",
    sand="#d1aa7a", sand2="#c29868", seat="#3e8c56", seat2="#357a4b", riser="#c9c6be", canopy="#b0574d", canopy2="#d9d7cf",
    post="#e2e2dc", rail="#8c9396", net="#3f6e49", turf="#5f9a55", bronze="#5b4a36", bark="#6a4b35", bark2="#7d5a3e",
    prop="#b49a72", blackst="#2e2f31", kerbY="#e5c33b", kerbB="#2d6ccf", kerbG="#4aa457", kerbW="#eeeeea").items()}
BRICKS = [hexcol(c) for c in ("#a14f3d", "#9c4a3b", "#a6543f", "#a14d3e", "#8c4234", "#86402f", "#b25e48", "#984938")]
BRW = [0.22, 0.2, 0.17, 0.14, 0.09, 0.06, 0.07, 0.05]          # 색마다 나오는 비율
PINE = [hexcol(c) for c in ("#2c5730", "#36663a", "#2a4f2c", "#3f7440")]
LEAF = [hexcol(c) for c in ("#4f8a3f", "#5d9848", "#46803a", "#6aa452")]
BOX = [hexcol(c) for c in ("#4c7f3c", "#3f7034", "#5a8c45")]
FLOW = [hexcol(c) for c in ("#e2413c", "#f3f0e6", "#f0a6c0", "#e9b632")]


class GMesh(Mesh):
    """glbkit.Mesh 와 같지만, 큰 네모·세모는 대각선이 2.1 m 를 넘지 않는 칸으로 나눠 그려요.
    그늘 굽기(bake.py)는 2.2 m 보다 긴 변을 가진 삼각형을 네 조각씩 쪼개는데, 긴 돌띠·물받이·홈통이
    그렇게 잘게 쪼개지면 파일이 커져요. 미리 알맞은 칸으로 나눠 두면 그늘도 고르게 번져요."""
    DMAX = 2.1
    def quad(self, a, b, c, d, col):
        a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d))
        Lu = max(np.linalg.norm(b - a), np.linalg.norm(c - d)); Lv = max(np.linalg.norm(d - a), np.linalg.norm(c - b))
        Dg = max(np.linalg.norm(c - a), np.linalg.norm(d - b))
        if Dg <= self.DMAX: return Mesh.quad(self, a, b, c, d, col)
        best = None
        for nu in range(1, int(Lu / 1.0) + 3):
            for nv in range(1, int(Lv / 1.0) + 3):
                if math.hypot(Lu / nu, Lv / nv) * (Dg / math.hypot(Lu, Lv)) <= self.DMAX and (best is None or nu * nv < best[0] * best[1]):
                    best = (nu, nv)
        nu, nv = best
        def Q(u, v): return (1 - u) * (1 - v) * a + u * (1 - v) * b + u * v * c + (1 - u) * v * d
        for i in range(nu):
            for j in range(nv):
                Mesh.quad(self, Q(i / nu, j / nv), Q((i + 1) / nu, j / nv), Q((i + 1) / nu, (j + 1) / nv), Q(i / nu, (j + 1) / nv), col)
    def tri(self, a, b, c, col):
        a, b, c = (np.asarray(q, float) for q in (a, b, c))
        L = max(np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c))
        n = max(1, int(math.ceil(L / self.DMAX - 1e-6)))
        if n == 1: return Mesh.tri(self, a, b, c, col)
        def Q(i, j): return a + (b - a) * (i / n) + (c - a) * (j / n)
        for i in range(n):
            for j in range(n - i):
                Mesh.tri(self, Q(i, j), Q(i + 1, j), Q(i, j + 1), col)
                if i + j < n - 1: Mesh.tri(self, Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1), col)


def V(x, y, z): return np.array([x, y, z], float)
def Hh(*a):
    """정수 몇 개로 0~1 사이 값 (같은 입력이면 늘 같은 값)."""
    h = 2166136261
    for v in a: h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    h ^= h >> 13; h = (h * 0x5bd1e995) & 0xffffffff; h ^= h >> 15
    return h / 0xffffffff
def tone(col, k, amt=0.05):
    f = 1 + amt * (Hh(k, 99) - 0.5) * 2; return [min(1.0, c * f) for c in col]
def dark(col, f): return [c * f for c in col]


# ── 벽 한 면 ─────────────────────────────────────────────────────────────────
class Face:
    """o = 밖에서 볼 때 왼쪽 끝 바닥(높이 0), r = 오른쪽, n = 바깥. 면 위 좌표 (a, y, 깊이 d)."""
    def __init__(self, o, r, n):
        self.o, self.r, self.n = np.array(o, float), np.array(r, float), np.array(n, float)
    def P(self, a, y, d=0.0): return self.o + self.r * a + np.array([0.0, y, 0.0]) + self.n * d


RH, CW = 0.225, 1.1                                     # 벽돌 칸: 세 켜(0.225 m) × 약 5장 길이 (뒷면·끝벽은 BRK_BACK)
BRK_BACK = (0.3, 1.5)
def brick_col(j, ci, seed, f=1.0):
    h = Hh(j, ci, seed); acc = 0.0; base = BRICKS[0]
    for col, w in zip(BRICKS, BRW):
        acc += w
        if h <= acc: base = col; break
    row = 1 + 0.07 * (Hh(j, seed, 7) - 0.5)                # 켜마다 조금씩 다른 색
    return [min(1.0, c * row * f) for c in base]


def bricks(m, F, a0, a1, y0, y1, cuts=(), seed=0, f=1.0, d=0.0, size=None):
    """면 F 의 a0~a1, y0~y1 을 벽돌 칸으로 채워요 (cuts = [(a0, a1, y0, y1)] 은 비움). 칸은 줄마다 엇갈려요.
    구멍 가장자리에서만 칸을 잘라 삼각형 수를 아껴요."""
    RH, CW = size or (globals()["RH"], globals()["CW"])
    j0, j1 = int(math.floor(y0 / RH + 1e-6)), int(math.ceil(y1 / RH - 1e-6))
    for j in range(j0, j1):
        yb, yt = max(y0, j * RH), min(y1, (j + 1) * RH)
        if yt - yb < 1e-4: continue
        rc = [c for c in cuts if c[2] < yt - 1e-4 and c[3] > yb + 1e-4 and c[0] < a1 and c[1] > a0]
        off = (j % 2) * CW * 0.5 + (j % 5) * 0.07
        k0, k1 = int(math.floor((a0 + off) / CW)), int(math.ceil((a1 + off) / CW))
        xs = sorted(set([min(max(k * CW - off, a0), a1) for k in range(k0, k1 + 1)] + [a0, a1]
                        + [v for c in rc for v in (c[0], c[1]) if a0 + 1e-4 < v < a1 - 1e-4]))
        for i in range(len(xs) - 1):
            xa, xb = xs[i], xs[i + 1]
            if xb - xa < 1e-4: continue
            ac = (xa + xb) / 2; col = brick_col(j, int(math.floor((ac + off) / CW)), seed, f)
            cc = [c for c in rc if c[0] < xb - 1e-4 and c[1] > xa + 1e-4]
            ys = sorted(set([yb, yt] + [v for c in cc for v in (c[2], c[3]) if yb + 1e-4 < v < yt - 1e-4]))
            for q in range(len(ys) - 1):
                yc = (ys[q] + ys[q + 1]) / 2
                if any(c[0] - 1e-4 <= ac <= c[1] + 1e-4 and c[2] - 1e-4 <= yc <= c[3] + 1e-4 for c in cc): continue
                m.quad(F.P(xa, ys[q], d), F.P(xb, ys[q], d), F.P(xb, ys[q + 1], d), F.P(xa, ys[q + 1], d), col)


def slab(m, F, a0, a1, y0, y1, d0, d1, col, top=None, ends=True):
    """면에 붙은 네모 덩어리 (돌띠·창턱 등). d0~d1 = 벽에서 나온 깊이."""
    m.quad(F.P(a0, y0, d1), F.P(a1, y0, d1), F.P(a1, y1, d1), F.P(a0, y1, d1), col)
    m.quad(F.P(a0, y1, d0), F.P(a1, y1, d0), F.P(a1, y1, d1), F.P(a0, y1, d1), top or tone(col, 3, 0.06))
    m.quad(F.P(a0, y0, d0), F.P(a1, y0, d0), F.P(a1, y0, d1), F.P(a0, y0, d1), dark(col, 0.8))
    if ends:
        for a in (a0, a1): m.quad(F.P(a, y0, d0), F.P(a, y1, d0), F.P(a, y1, d1), F.P(a, y0, d1), dark(col, 0.92))


# ── 창 ────────────────────────────────────────────────────────────────────────
def glass_rect(m, F, a0, a1, b0, b1, d, seed):
    g = [C["glass"], C["glass2"], C["glass3"]][int(Hh(seed, 11) * 3) % 3]
    if Hh(seed, 5) < 0.4:                                                   # 블라인드가 내려온 창
        yb = b1 - (b1 - b0) * (0.12 + 0.45 * Hh(seed, 9))
        m.quad(F.P(a0, yb, d), F.P(a1, yb, d), F.P(a1, b1, d), F.P(a0, b1, d), tone(C["blind"], seed, 0.04))
        m.quad(F.P(a0, b0, d), F.P(a1, b0, d), F.P(a1, yb, d), F.P(a0, yb, d), g)
    else:
        m.quad(F.P(a0, b0, d), F.P(a1, b0, d), F.P(a1, b1, d), F.P(a0, b1, d), g)
    return g


def bar(m, F, a0, a1, b0, b1, d, col=None):
    m.quad(F.P(a0, b0, d), F.P(a1, b0, d), F.P(a1, b1, d), F.P(a0, b1, d), col or C["white"])


def sash(m, F, a0, a1, b0, b1, d, cols=3, rows=6, fw=0.075, bw=0.04, meet=True):
    """흰 나무 창틀: 바깥 틀 + 가로세로 살. rows 의 가운데는 오르내리창이 만나는 굵은 살."""
    bar(m, F, a0, a0 + fw, b0, b1, d); bar(m, F, a1 - fw, a1, b0, b1, d)
    bar(m, F, a0, a1, b0, b0 + fw * 1.4, d); bar(m, F, a0, a1, b1 - fw, b1, d)
    for k in range(1, cols):
        a = a0 + (a1 - a0) * k / cols; bar(m, F, a - bw / 2, a + bw / 2, b0, b1, d + 0.005)
    for k in range(1, rows):
        y = b0 + (b1 - b0) * k / rows; w = 0.075 if (meet and k == rows // 2) else bw
        bar(m, F, a0, a1, y - w / 2, y + w / 2, d + 0.008)


def reveal(m, F, pts, D, col):
    """창 구멍 둘레의 벽 두께 면 (pts = 면 위 (a, y) 꺾은선)."""
    for (a0, y0), (a1, y1) in zip(pts, pts[1:]):
        m.quad(F.P(a0, y0, 0), F.P(a1, y1, 0), F.P(a1, y1, -D), F.P(a0, y0, -D), col)


def win_rect(m, F, ac, yb, yt, seed, w=WIN, sill=True):
    R = w / 2; D = 0.17
    reveal(m, F, [(ac - R, yb), (ac - R, yt), (ac + R, yt), (ac + R, yb)], D, C["reveal"])
    m.quad(F.P(ac - R, yb, 0), F.P(ac + R, yb, 0), F.P(ac + R, yb, -D), F.P(ac - R, yb, -D), C["stone2"])
    glass_rect(m, F, ac - R, ac + R, yb, yt, -D, seed)
    sash(m, F, ac - R, ac + R, yb, yt, -D + 0.03)
    if sill:                                                                  # 돌 창턱
        slab(m, F, ac - R - 0.14, ac + R + 0.14, yb - 0.14, yb, 0.0, 0.09, C["stone"])
    return (ac - R, ac + R, yb, yt)


def arc_pts(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]


def win_arch(m, F, ac, yb, spr, seed, w=WIN, ring=0.23, nseg=8, size=None):
    """반원 아치 창: 벽돌 아치 테(줄눈 무늬), 회색 쐐기돌·받침돌, 흰 창틀 (위 반원은 부챗살)."""
    R = w / 2; D = 0.17; top = spr + R + ring
    cut = (ac - R - ring, ac + R + ring, yb, top)
    # 문설주 옆 벽돌, 위 모서리(스팬드럴)
    for a0, a1 in ((ac - R - ring, ac - R), (ac + R, ac + R + ring)):
        bricks(m, F, a0, a1, yb, spr, seed=seed, size=size)
    Po = arc_pts(ac, spr, R + ring, 0, math.pi, nseg)
    Pi = arc_pts(ac, spr, R, 0, math.pi, nseg)
    sp = brick_col(int(top / 0.225), int(ac), seed)
    for k in range(nseg):
        corner = (ac + R + ring, top) if k < nseg // 2 else (ac - R - ring, top)
        m.tri(F.P(*corner), F.P(*Po[k]), F.P(*Po[k + 1]), sp)
    # 아치 테 (세워 쌓은 벽돌 — 조금 짙고 조금 튀어나옴)
    for k in range(nseg):
        c = tone(dark(BRICKS[k % 3], 0.93), seed * 7 + k, 0.08)
        m.quad(F.P(*Pi[k], 0.02), F.P(*Pi[k + 1], 0.02), F.P(*Po[k + 1], 0.02), F.P(*Po[k], 0.02), c)
        m.quad(F.P(*Po[k], 0.0), F.P(*Po[k + 1], 0.0), F.P(*Po[k + 1], 0.02), F.P(*Po[k], 0.02), dark(c, 0.85))
    # 쐐기돌(가운데 위) · 받침돌(양옆)
    kw = 0.13
    k0, k1 = (ac - kw, spr + R - 0.03), (ac + kw, spr + R - 0.03)
    k2, k3 = (ac + kw * 1.5, top + 0.1), (ac - kw * 1.5, top + 0.1)
    for dd, col in ((0.07, C["stone"]),):
        m.quad(F.P(*k0, dd), F.P(*k1, dd), F.P(*k2, dd), F.P(*k3, dd), col)
        for p, q in ((k0, k1), (k1, k2), (k2, k3), (k3, k0)):
            m.quad(F.P(*p, 0), F.P(*q, 0), F.P(*q, dd), F.P(*p, dd), C["stone2"])
    for s in (-1, 1):
        a_in, a_out = ac + s * (R - 0.03), ac + s * (R + ring + 0.2)
        slab(m, F, min(a_in, a_out), max(a_in, a_out), spr - 0.05, spr + 0.2, 0.0, 0.06, C["stone"])
    # 구멍 둘레 두께
    reveal(m, F, [(ac - R, yb), (ac - R, spr)] + Pi[::-1][:] + [(ac + R, yb)], D, C["reveal"])
    m.quad(F.P(ac - R, yb, 0), F.P(ac + R, yb, 0), F.P(ac + R, yb, -D), F.P(ac - R, yb, -D), C["stone2"])
    # 유리 + 틀
    d = -D
    g = glass_rect(m, F, ac - R, ac + R, yb, spr, d, seed)
    for k in range(nseg):
        m.tri(F.P(ac, spr, d), F.P(*Pi[k], d), F.P(*Pi[k + 1], d), g)
    dd = d + 0.03; fw = 0.075
    sash(m, F, ac - R, ac + R, yb, spr, dd, rows=5, meet=False)
    Pin = arc_pts(ac, spr, R - fw, 0, math.pi, nseg)
    for k in range(nseg):
        m.quad(F.P(*Pi[k], dd), F.P(*Pi[k + 1], dd), F.P(*Pin[k + 1], dd), F.P(*Pin[k], dd), C["white"])
    bar(m, F, ac - R, ac + R, spr - 0.04, spr + 0.04, dd + 0.005)                    # 가로 무목
    for ang in (math.pi / 4, math.pi / 2, 3 * math.pi / 4):                          # 부챗살
        p0 = (ac, spr); p1 = (ac + (R - fw) * math.cos(ang), spr + (R - fw) * math.sin(ang))
        t = np.array([-(p1[1] - p0[1]), p1[0] - p0[0]]); t = t / np.linalg.norm(t) * 0.02
        m.quad(F.P(p0[0] - t[0], p0[1] - t[1], dd + 0.006), F.P(p0[0] + t[0], p0[1] + t[1], dd + 0.006),
               F.P(p1[0] + t[0], p1[1] + t[1], dd + 0.006), F.P(p1[0] - t[0], p1[1] - t[1], dd + 0.006), C["white"])
    return cut


# ── 뾰족 아치 현관문 ─────────────────────────────────────────────────────────
def pointed(ac, spr, half, e, rad, n=8):
    """두 중심 뾰족 아치: 왼쪽 받침 → 꼭대기 → 오른쪽 받침. 중심은 (ac ± e, spr), 반지름 rad."""
    rho = half + e                                                     # 문 구멍의 반지름
    hgt = math.sqrt(rho * rho - e * e)                                 # 꼭대기 높이(문 구멍)
    out = []
    cx = ac + e; aL0 = math.pi; aL1 = math.atan2(math.sqrt(max(rad * rad - e * e, 0)), -e)
    for a in np.linspace(aL0, aL1, n + 1): out.append((cx + rad * math.cos(a), spr + rad * math.sin(a)))
    cx = ac - e; aR0 = math.atan2(math.sqrt(max(rad * rad - e * e, 0)), e)
    for a in np.linspace(aR0, 0, n + 1)[1:]: out.append((cx + rad * math.cos(a), spr + rad * math.sin(a)))
    return out


def arch_y(P, a):
    """아치 꺾은선 P 에서 가로 위치 a 의 높이."""
    best = None
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if min(x0, x1) - 1e-9 <= a <= max(x0, x1) + 1e-9 and abs(x1 - x0) > 1e-9:
            y = y0 + (y1 - y0) * (a - x0) / (x1 - x0); best = y if best is None else max(best, y)
    return best if best is not None else max(p[1] for p in P)


def door(m, F, ac, y0, seed=3):
    """현관: 화강석 문테(받침돌·쐐기 문장) + 벽돌 아치 테 + 주황 나무 두 짝 문(위는 유리), 반원 채광창."""
    half, e, spr = 1.12, 0.3, y0 + 2.45
    rho = half + e; stw, rw = 0.32, 0.26
    Pin = pointed(ac, spr, half, e, rho)                                # 문 구멍
    Pst = pointed(ac, spr, half, e, rho + stw)                          # 돌테 바깥
    Pbr = pointed(ac, spr, half, e, rho + stw + rw)                     # 벽돌 테 바깥
    top = max(p[1] for p in Pbr)
    cut = (ac - half - stw - rw, ac + half + stw + rw, y0, top)
    # 위 모서리 채움 (벽돌)
    n = len(Pbr)
    for k in range(n - 1):
        corner = (cut[0], top) if k < n // 2 else (cut[1], top)
        m.tri(F.P(*corner), F.P(*Pbr[k]), F.P(*Pbr[k + 1]), brick_col(int(top / RH), k // 4, seed))
    # 문설주 옆 벽돌 (돌테 바깥 ~ 벽돌 테 바깥은 위에서 이어짐)
    for a0, a1 in ((cut[0], ac - half - stw), (ac + half + stw, cut[1])):
        bricks(m, F, a0, a1, y0, spr, seed=seed)
    # 벽돌 아치 테
    for k in range(n - 1):
        c = tone(dark(BRICKS[k % 3], 0.9), k, 0.08)
        m.quad(F.P(*Pst[k], 0.02), F.P(*Pst[k + 1], 0.02), F.P(*Pbr[k + 1], 0.02), F.P(*Pbr[k], 0.02), c)
    # 돌테: 문설주 + 아치
    for s in (-1, 1):
        a_in, a_out = ac + s * half, ac + s * (half + stw)
        slab(m, F, min(a_in, a_out), max(a_in, a_out), y0, spr, 0.0, 0.05, C["stone"])
        a2 = ac + s * (half + stw + 0.12)
        slab(m, F, min(a_in - s * 0.04, a2), max(a_in - s * 0.04, a2), spr - 0.05, spr + 0.3, 0.0, 0.1, C["stone"])   # 받침돌
    for k in range(n - 1):
        c = tone(C["stone"], k, 0.05)
        m.quad(F.P(*Pin[k], 0.05), F.P(*Pin[k + 1], 0.05), F.P(*Pst[k + 1], 0.05), F.P(*Pst[k], 0.05), c)
        m.quad(F.P(*Pst[k], 0.0), F.P(*Pst[k + 1], 0.0), F.P(*Pst[k + 1], 0.05), F.P(*Pst[k], 0.05), C["stone2"])
    apex = max(p[1] for p in Pst)                                       # 쐐기돌 문장 (방패꼴)
    sh = [(ac - 0.3, apex - 0.42), (ac + 0.3, apex - 0.42), (ac + 0.34, apex + 0.22), (ac, apex + 0.34), (ac - 0.34, apex + 0.22)]
    for k in range(1, 4): m.tri(F.P(*sh[0], 0.12), F.P(*sh[k], 0.12), F.P(*sh[k + 1], 0.12), C["stone"])
    for p, q in zip(sh, sh[1:] + sh[:1]): m.quad(F.P(*p, 0), F.P(*q, 0), F.P(*q, 0.12), F.P(*p, 0.12), C["stone2"])
    m.quad(F.P(ac - 0.14, apex - 0.2, 0.125), F.P(ac + 0.14, apex - 0.2, 0.125), F.P(ac + 0.14, apex + 0.08, 0.125), F.P(ac - 0.14, apex + 0.08, 0.125), C["stone3"])
    # 문 구멍 두께 + 문
    D = 0.3
    reveal(m, F, [(ac - half, y0)] + Pin + [(ac + half, y0)], D, C["stone2"])
    d = -D
    for k in range(n - 1):                                              # 채광창 유리
        m.tri(F.P(ac, spr, d), F.P(*Pin[k], d), F.P(*Pin[k + 1], d), C["glass2"])
    m.quad(F.P(ac - half, y0, d), F.P(ac + half, y0, d), F.P(ac + half, spr, d), F.P(ac - half, spr, d), C["door"])
    dd = d + 0.03; fw = 0.09
    Pf = pointed(ac, spr, half - fw, e, rho - fw)
    for k in range(n - 1):
        m.quad(F.P(*Pin[k], dd), F.P(*Pin[k + 1], dd), F.P(*Pf[k + 1], dd), F.P(*Pf[k], dd), C["door2"])
    bar(m, F, ac - half, ac + half, spr - 0.1, spr + 0.05, dd, C["door2"])
    for a in (ac - 0.55, ac, ac + 0.55):
        bar(m, F, a - 0.035, a + 0.035, spr, arch_y(Pf, a) - 0.03, dd, C["door2"])
    # 두 짝 문: 틀, 위 유리, 아래 판넬
    for s in (-1, 1):
        a0, a1 = (ac - half + 0.04, ac - 0.02) if s < 0 else (ac + 0.02, ac + half - 0.04)
        bar(m, F, a0 + 0.12, a1 - 0.12, y0 + 1.25, spr - 0.32, dd - 0.01, C["glass"])
        for (b0, b1) in ((y0 + 0.2, y0 + 0.65), (y0 + 0.75, y0 + 1.15)):
            bar(m, F, a0 + 0.14, a1 - 0.14, b0, b1, dd + 0.01, C["door2"])
            bar(m, F, a0 + 0.2, a1 - 0.2, b0 + 0.06, b1 - 0.06, dd + 0.02, C["door"])
        hx = ac - s * 0.12
        bar(m, F, hx - 0.03, hx + 0.03, y0 + 0.95, y0 + 1.25, dd + 0.04, C["metal"])
    bar(m, F, ac - 0.015, ac + 0.015, y0, spr, dd + 0.01, C["door3"])
    return cut


# ── 지붕: 슬레이트 줄 ────────────────────────────────────────────────────────
def clip(poly, ax, lo, hi):
    def cut(pts, keep, val):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            ia, ib = keep(a), keep(b)
            if ia: out.append(a)
            if ia != ib: out.append(a + (b - a) * ((val - a[ax]) / (b[ax] - a[ax])))
        return out
    pts = cut([np.asarray(p, float) for p in poly], lambda p: p[ax] >= lo - 1e-9, lo)
    if len(pts) < 3: return []
    pts = cut(pts, lambda p: p[ax] <= hi + 1e-9, hi)
    return pts if len(pts) >= 3 else []


def slates(m, poly, along, course=0.46, tile=1.45, th=0.05, seed=0, skip=None, base=None):
    """평평한 지붕 면(볼록 다각형, 3D 점)을 슬레이트 줄로 덮어요. along = 처마와 나란한 수평 방향.
    줄마다 아랫단이 th 만큼 들려 층이 지고, 장마다 색이 조금씩 달라요."""
    P = np.array(poly, float); o = P[0]; al = np.asarray(along, float); al /= np.linalg.norm(al)
    nrm = np.cross(P[1] - P[0], P[2] - P[0]); nrm /= np.linalg.norm(nrm)
    if nrm[1] < 0: nrm = -nrm
    up = np.cross(nrm, al); up /= np.linalg.norm(up)
    if up[1] < 0: up = -up
    UV = [np.array([(p - o) @ al, (p - o) @ up]) for p in P]
    v0, v1 = min(q[1] for q in UV), max(q[1] for q in UV)
    nrow = max(1, int(round((v1 - v0) / course))); cols = base or [C["roof"], C["roof2"], C["roof3"]]
    for r in range(nrow):
        va, vb = v0 + (v1 - v0) * r / nrow, v0 + (v1 - v0) * (r + 1) / nrow
        strip = clip(UV, 1, va, vb)
        if not strip: continue
        ua, ub = min(q[0] for q in strip), max(q[0] for q in strip)
        off = (r % 2) * tile / 2 + (r % 3) * 0.21
        for k in range(int(math.floor((ua + off) / tile)), int(math.ceil((ub + off) / tile))):
            pc = clip(strip, 0, k * tile - off, (k + 1) * tile - off)
            if not pc: continue
            def L(q, lift=True): return o + al * q[0] + up * q[1] + nrm * (th * (vb - q[1]) / (vb - va) if lift else 0.0)
            pts = [L(q) for q in pc]
            if skip is not None and skip(np.mean(pts, 0)): continue
            h = Hh(r, k, seed); col = cols[0] if h < 0.55 else cols[1] if h < 0.8 else cols[2]
            col = tone(col, r * 131 + k * 7 + seed, 0.05)
            for i in range(1, len(pts) - 1): m.tri(pts[0], pts[i], pts[i + 1], col)
            for i in range(len(pc)):
                q0, q1 = pc[i], pc[(i + 1) % len(pc)]
                if abs(q0[1] - va) < 1e-6 and abs(q1[1] - va) < 1e-6:
                    m.quad(L(q0, False), L(q1, False), L(q1), L(q0), dark(col, 0.72))


def chimney(m, x, z, y0, y1, seed):
    """벽돌 굴뚝: 위쪽 돌띠, 넓은 콘크리트 갓, 작은 연통."""
    w, d = 0.78, 0.62
    F = [Face(V(x - w / 2, 0, z + d / 2), (1, 0, 0), (0, 0, 1)), Face(V(x + w / 2, 0, z + d / 2), (0, 0, -1), (1, 0, 0)),
         Face(V(x + w / 2, 0, z - d / 2), (-1, 0, 0), (0, 0, -1)), Face(V(x - w / 2, 0, z - d / 2), (0, 0, 1), (-1, 0, 0))]
    for k, f in enumerate(F):
        bricks(m, f, 0, w if k % 2 == 0 else d, y0, y1 - 0.45, seed=seed + k)
        bricks(m, f, 0, w if k % 2 == 0 else d, y1 - 0.25, y1, seed=seed + k)
        slab(m, f, -0.04, (w if k % 2 == 0 else d) + 0.04, y1 - 0.45, y1 - 0.25, 0.0, 0.05, C["stone"], ends=False)
    m.box((x, y1, z), (w + 0.22, 0.12, d + 0.22), C["cement"])
    m.cyl((x, z), 0.13, 0.11, y1 + 0.12, y1 + 0.55, C["metal"], seg=8)
    m.cyl((x, z), 0.2, 0.2, y1 + 0.55, y1 + 0.6, C["metal2"], seg=8)


def dormer(m, xc, zf, seed):
    """박공 환기창(도머): 흰 테두리의 세모 루버, 작은 박공지붕. 앞면은 z = zf."""
    hw, h0, h1 = 0.78, 0.38, 0.72
    ys = E + ((HD + OV) - zf) * TA                    # 앞면 밑의 지붕 높이
    yb, ye, ya = ys, ys + h0, ys + h0 + h1
    F = Face(V(xc - hw, 0, zf), (1, 0, 0), (0, 0, 1))
    m.quad(F.P(0, yb), F.P(2 * hw, yb), F.P(2 * hw, ye), F.P(0, ye), C["white2"])            # 아래 판
    m.tri(F.P(0, ye), F.P(2 * hw, ye), F.P(hw, ya), C["white"])                                # 세모 테
    m.tri(F.P(0.16, ye + 0.08, -0.06), F.P(2 * hw - 0.16, ye + 0.08, -0.06), F.P(hw, ya - 0.14, -0.06), C["soffit"])
    for k in range(5):                                                                         # 루버 살
        y = ye + 0.12 + k * 0.1; half = (hw - 0.16) * (1 - (y - ye - 0.08) / (h1 - 0.22))
        if half < 0.08: break
        m.quad(F.P(hw - half, y, -0.05), F.P(hw + half, y, -0.05), F.P(hw + half, y + 0.05, 0.0), F.P(hw - half, y + 0.05, 0.0), C["louv"])
    m.beam(F.P(-0.05, ye, 0.04), F.P(hw, ya + 0.02, 0.04), 0.1, 0.1, C["white"])
    m.beam(F.P(2 * hw + 0.05, ye, 0.04), F.P(hw, ya + 0.02, 0.04), 0.1, 0.1, C["white"])
    m.beam(F.P(-0.05, ye, 0.04), F.P(2 * hw + 0.05, ye, 0.04), 0.08, 0.08, C["white"])
    # 옆 벽(세모)과 지붕: 지붕면과 만나는 곳까지 뒤로
    zb_e = zf - h0 / TA; zb_r = zf - (h0 + h1) / TA
    for s in (0, 2 * hw):
        m.tri(F.P(s, yb), F.P(s, ye), V(xc - hw + s, ye, zb_e), C["white2"])
    o = 0.12
    for s in (-1, 1):
        ex = xc + s * (hw + o)
        quad = [V(xc, ya + 0.05, zf + o), V(ex, ye - 0.06, zf + o), V(ex, ye - 0.06, zb_e - 0.1), V(xc, ya + 0.05, zb_r - 0.05)]
        m.quad(*quad, tone(C["metal2"], seed + s, 0.04))
        m.quad(quad[0], quad[1], quad[1] + V(0, -0.06, 0), quad[0] + V(0, -0.06, 0), C["metal"])
    m.beam(V(xc, ya + 0.08, zf + o), V(xc, ya + 0.08, zb_r), 0.12, 0.08, C["ridge"])


# ── 건물 ─────────────────────────────────────────────────────────────────────
def bands(m, F, a0, a1, cuts_top=None, skip=()):
    """세 돌띠(1층 창 아래, 2층 창 위, 처마 밑) + 아래 받침. skip = 띠를 그리지 않을 a 구간."""
    segs = [(a0, a1)]
    for s0, s1 in skip:
        nxt = []
        for p, q in segs:
            if s1 <= p or s0 >= q: nxt.append((p, q)); continue
            if s0 > p: nxt.append((p, s0))
            if s1 < q: nxt.append((s1, q))
        segs = nxt
    for p, q in segs:
        slab(m, F, p, q, B + Y_SB[0], B + Y_SB[1], 0.0, 0.06, C["stone"])
        slab(m, F, p, q, B + Y_LB[0], B + Y_LB[1], 0.0, 0.05, C["stone"])
        slab(m, F, p, q, B + Y_TB[0], B + Y_TB[1], 0.0, 0.09, C["stone"])
        slab(m, F, p, q, B, B + 0.14, 0.0, 0.05, C["cement"])


def window_cols(b0, b1, n=4):
    c = (b0 + b1) / 2; return [c + (k - (n - 1) / 2) * PITCHW for k in range(n)]


def long_wall(m, F, length, bays, front, seed, skip_bays=(), extra_cuts=(), avoid=(), size=None):
    """긴 벽(정면·뒷면): 칸마다 창 네 개(1층 아치, 2층 네모), 바닥 환기구, 칸 사이 작은 환기 구멍."""
    cuts = list(extra_cuts)
    for bi, (b0, b1) in enumerate(bays):
        if bi in skip_bays: continue
        for k, ac in enumerate(window_cols(b0, b1)):
            if any(ac + WIN / 2 + 0.3 > p and ac - WIN / 2 - 0.3 < q for p, q in avoid): continue
            sd = seed * 1000 + bi * 10 + k
            cuts.append(win_arch(m, F, ac, B + Y_W1, B + Y_SPR, sd, nseg=8 if front else 6, size=size))
            cuts.append(win_rect(m, F, ac, B + Y_W2[0], B + Y_W2[1], sd + 5))
            if k % 2 == 0:                                                # 마루 밑 환기구
                vc = (ac - 0.18, ac + 0.18, B + 0.22, B + 0.42); cuts.append(vc)
                m.quad(F.P(vc[0], vc[2], -0.08), F.P(vc[1], vc[2], -0.08), F.P(vc[1], vc[3], -0.08), F.P(vc[0], vc[3], -0.08), hexcol("#2b2522"))
                reveal(m, F, [(vc[0], vc[2]), (vc[0], vc[3]), (vc[1], vc[3]), (vc[1], vc[2]), (vc[0], vc[2])], 0.08, C["reveal2"])
        hc = (b1 - 0.75, b1 - 0.6, B + 4.55, B + 4.7)                     # 작은 네모 구멍 (사진에 보이는)
        cuts.append(hc); m.quad(F.P(hc[0], hc[2], -0.06), F.P(hc[1], hc[2], -0.06), F.P(hc[1], hc[3], -0.06), F.P(hc[0], hc[3], -0.06), hexcol("#2b2522"))
    bricks(m, F, 0, length, B, B + Y_WALL, cuts, seed=seed, size=size)
    return cuts


def downpipe(m, x, z, nx, nz, y0):
    """선홈통: 위 깔때기(받이) + 둥근 관 + 아래 꺾인 발."""
    px, pz = x + nx * 0.13, z + nz * 0.13
    m.box((px, E - 0.75, pz), (0.32, 0.3, 0.32), C["metal"])
    m.beam(V(px, E - 0.45, pz), V(x + nx * 0.5, E - 0.05, z + nz * 0.5), 0.1, 0.1, C["metal"])
    m.cyl((px, pz), 0.065, 0.065, y0 + 0.25, E - 0.75, C["metal"], seg=6, cap=False)
    m.beam(V(px, y0 + 0.3, pz), V(px + nx * 0.25, y0 + 0.05, pz + nz * 0.25), 0.13, 0.13, C["metal"])
    for y in np.arange(y0 + 1.0, E - 1.0, 2.2): m.box((px, y, pz), (0.17, 0.06, 0.17), C["metal2"])


def building(m):
    bays_f = list(zip(WB[:-1], WB[1:])) + list(zip(EB[:-1], EB[1:]))
    # 정면 (t = +HD, 밖 = +z)
    Ff = Face(V(-HL, 0, HD), (1, 0, 0), (0, 0, 1))
    bays_fl = [(b0 + HL, b1 + HL) for b0, b1 in bays_f]
    long_wall(m, Ff, 2 * HL, bays_fl, True, 1, extra_cuts=[(BAYC[0] + HL, BAYC[1] + HL, B, B + Y_WALL)])
    bands(m, Ff, -0.1, 2 * HL + 0.1, skip=[(BAYC[0] + HL, BAYC[1] + HL)])
    # 뒷면 (t = -HD, 밖 = -z): 계단실 자리는 비워요
    Fr = Face(V(HL, 0, -HD), (-1, 0, 0), (0, 0, -1))
    bays_r = [(HL - b1, HL - b0) for b0, b1 in bays_f]
    bump_a = (HL - BUMP[1], HL - BUMP[0])
    long_wall(m, Fr, 2 * HL, bays_r, False, 2, extra_cuts=[(bump_a[0], bump_a[1], B, B + Y_WALL)], avoid=[bump_a], size=BRK_BACK)
    bands(m, Fr, -0.1, 2 * HL + 0.1, skip=[bump_a])
    # 양 끝 벽 (창 없음)
    for k, F in enumerate((Face(V(-HL, 0, -HD), (0, 0, 1), (-1, 0, 0)), Face(V(HL, 0, HD), (0, 0, -1), (1, 0, 0)))):
        bricks(m, F, 0, 2 * HD, B, B + Y_WALL, seed=10 + k, size=BRK_BACK)
        bands(m, F, -0.1, 2 * HD + 0.1)
    # 선홈통: 칸 경계 + 네 모서리
    for x in WB[1:-1] + EB[1:-1]:
        downpipe(m, x, HD, 0, 1, B)
        if not (BUMP[0] - 0.5 < x < BUMP[1] + 0.5): downpipe(m, x, -HD, 0, -1, B)
    for sx in (-1, 1):
        for sz in (-1, 1): downpipe(m, sx * (HL - 0.25), sz * HD, 0, sz, B)
    center_bay(m); porch(m); stair_hall(m); roof(m)


def gable_wall(m, F, a0, a1, yb, apex, seed, d=0.0):
    """세모 박공벽: 줄마다 사다리꼴 벽돌 띠 (켜마다 색이 달라요)."""
    ac, hw = (a0 + a1) / 2, (a1 - a0) / 2; j0 = int(yb / RH)
    y = yb
    while y < apex - 1e-4:
        y2 = min(apex, (int(y / RH + 1e-6) + 1) * RH)
        w0, w2 = hw * (apex - y) / (apex - yb), hw * (apex - y2) / (apex - yb)
        col = brick_col(int(y / RH), 0, seed)
        m.quad(F.P(ac - w0, y, d), F.P(ac + w0, y, d), F.P(ac + w2, y2, d), F.P(ac - w2, y2, d), col)
        y = y2


def brick_box(m, x0, x1, z0, z1, y0, y1, seed, sides="fblr"):
    """벽돌 덩어리 (붙임기둥 등). sides: f(+z) b(-z) l(-x) r(+x)."""
    if "f" in sides: bricks(m, Face(V(x0, 0, z1), (1, 0, 0), (0, 0, 1)), 0, x1 - x0, y0, y1, seed=seed)
    if "b" in sides: bricks(m, Face(V(x1, 0, z0), (-1, 0, 0), (0, 0, -1)), 0, x1 - x0, y0, y1, seed=seed + 1)
    if "l" in sides: bricks(m, Face(V(x0, 0, z0), (0, 0, 1), (-1, 0, 0)), 0, z1 - z0, y0, y1, seed=seed + 2)
    if "r" in sides: bricks(m, Face(V(x1, 0, z1), (0, 0, -1), (1, 0, 0)), 0, z1 - z0, y0, y1, seed=seed + 3)


def center_bay(m):
    """정면 가운데 박공 칸: 양옆 붙임기둥, 2층 창 둘, 흰 돌띠, 지붕 위로 솟은 박공(돌 갓돌·흰 반원 띠·교표)."""
    a0, a1 = BAYC; w = a1 - a0; ac = (a0 + a1) / 2; PW, PD = 0.5, 0.12
    F = Face(V(a0, 0, BAYZ), (1, 0, 0), (0, 0, 1))
    cuts = [(PORCH[0] - a0, PORCH[1] - a0, B, B + 4.05), (0, PW, B, E + 0.1), (w - PW, w, B, E + 0.1)]
    for k, s in enumerate((-0.85, 0.85)):
        cuts.append(win_rect(m, F, w / 2 + s, B + Y_W2[0], B + Y_W2[1], 900 + k, sill=False))
    slab(m, F, PW, w - PW, B + Y_S2, B + Y_W2[0], 0.0, 0.08, C["stone"])                         # 이어진 창턱
    bricks(m, F, 0, w, B, E + 0.32, cuts, seed=31)
    bands(m, F, PW, w - PW)
    for s in (0, 1):                                                                            # 옆면 (0.45 m)
        Fs = Face(V(a0, 0, HD - 0.1), (0, 0, 1), (-1, 0, 0)) if s == 0 else Face(V(a1, 0, BAYZ), (0, 0, -1), (1, 0, 0))
        bricks(m, Fs, 0, BAYZ - HD + 0.1, B, E + 0.32, seed=40 + s)
        bands(m, Fs, -0.05, BAYZ - HD + 0.15)
    # 붙임기둥: 바닥부터 박공 발까지, 돌띠가 감싸요
    for p0 in (a0, a1 - PW):
        brick_box(m, p0, p0 + PW, BAYZ, BAYZ + PD, B, E + 0.1, 50 + int(p0 * 10), sides="flr")
        Fp = Face(V(p0, 0, BAYZ + PD), (1, 0, 0), (0, 0, 1))
        bands(m, Fp, -0.02 - PD * (p0 == a0), PW + 0.02 + PD * (p0 != a0))
        m.box((p0 + PW / 2, E + 0.1, BAYZ - 0.15), (PW + 0.14, 0.24, 0.72), C["stone"])
    # 박공 (처마 위): 앞뒤 세모벽 + 갓돌
    yb, apex = E + 0.32, RIDGE + 0.55
    gable_wall(m, F, 0, w, yb, apex, 61)
    Fb = Face(V(a1, 0, HD - 0.1), (-1, 0, 0), (0, 0, -1))
    gable_wall(m, Fb, 0, w, yb, apex, 62)
    for s in (-1, 1):
        foot = F.P(w / 2 + s * (w / 2 + 0.12), yb + 0.02, -0.27); tip = F.P(w / 2, apex + 0.16, -0.27)
        m.beam(foot, tip, 0.8, 0.26, C["stone"])
    m.box((ac, apex + 0.03, BAYZ - 0.27), (0.42, 0.42, 0.62), C["stone"])
    m.box((ac, apex + 0.45, BAYZ - 0.27), (0.24, 0.28, 0.3), C["stone2"])
    # 흰 반원 띠 (처마 밑 돌띠에서 솟아요), 가운데 좁은 환기구, 교표
    cy, r0, r1 = E + 0.45, 1.5, 1.72
    Pi, Po = arc_pts(w / 2, cy, r0, 0, math.pi, 12), arc_pts(w / 2, cy, r1, 0, math.pi, 12)
    for k in range(12):
        m.quad(F.P(*Pi[k], 0.05), F.P(*Pi[k + 1], 0.05), F.P(*Po[k + 1], 0.05), F.P(*Po[k], 0.05), C["white"])
        m.quad(F.P(*Po[k], 0), F.P(*Po[k + 1], 0), F.P(*Po[k + 1], 0.05), F.P(*Po[k], 0.05), C["white2"])
    for s in (-1, 1):
        lo, hi = sorted((w / 2 + s * r0, w / 2 + s * r1))
        slab(m, F, lo, hi, B + Y_TB[1], cy, 0.0, 0.05, C["white"])
    vy0, vy1 = cy + 0.15, cy + 1.05
    reveal(m, F, [(w / 2 - 0.17, vy0), (w / 2 - 0.17, vy1)] + arc_pts(w / 2, vy1, 0.17, math.pi, 0, 6) + [(w / 2 + 0.17, vy0), (w / 2 - 0.17, vy0)], 0.1, C["reveal2"])
    m.quad(F.P(w / 2 - 0.17, vy0, -0.1), F.P(w / 2 + 0.17, vy0, -0.1), F.P(w / 2 + 0.17, vy1, -0.1), F.P(w / 2 - 0.17, vy1, -0.1), hexcol("#2d2a28"))
    pa = arc_pts(w / 2, vy1, 0.17, 0, math.pi, 6)
    for k in range(6): m.tri(F.P(w / 2, vy1, -0.1), F.P(*pa[k], -0.1), F.P(*pa[k + 1], -0.1), hexcol("#2d2a28"))
    ey = B + 8.55                                                                                # 교표 (초록 동그라미 + 흰 테 + 별)
    ring_o, ring_i = arc_pts(w / 2, ey, 0.42, 0, 2 * math.pi, 16), arc_pts(w / 2, ey, 0.33, 0, 2 * math.pi, 16)
    for k in range(16):
        m.quad(F.P(*ring_i[k], 0.13), F.P(*ring_i[k + 1], 0.13), F.P(*ring_o[k + 1], 0.13), F.P(*ring_o[k], 0.13), C["white"])
        m.tri(F.P(w / 2, ey, 0.13), F.P(*ring_i[k], 0.13), F.P(*ring_i[k + 1], 0.13), C["emblem"])
        m.quad(F.P(*ring_o[k], 0.0), F.P(*ring_o[k + 1], 0.0), F.P(*ring_o[k + 1], 0.13), F.P(*ring_o[k], 0.13), C["white2"])
    star = arc_pts(w / 2, ey, 0.2, math.pi / 2, math.pi / 2 + 2 * math.pi, 5)
    for k in range(5): m.tri(F.P(w / 2, ey, 0.14), F.P(*star[k], 0.14), F.P(*star[(k + 2) % 5], 0.14), C["gold"])
    # 박공 뒤 지붕: 용마루가 앞뒤로 달리고, 큰 지붕 앞면과 만나는 골(골짜기 선)까지
    ry = RIDGE - 0.05; tb = (ry - E) / (w / 2 + 0.3); zg = HD - 0.1
    ym = E + (HD + OV - zg) * TA; dx = (ry - ym) / tb; zr = HD + OV - (ry - E) / TA
    for s in (-1, 1):
        slates(m, [V(ac, ry, zg), V(ac + s * dx, ym, zg), V(ac, ry, zr)], (0, 0, 1), seed=70 + s, course=0.4)
        m.beam(V(ac + s * dx, ym + 0.03, zg), V(ac, ry + 0.03, zr), 0.2, 0.06, C["metal"])          # 골 함석
    m.beam(V(ac, ry + 0.07, zg), V(ac, ry + 0.07, zr), 0.26, 0.15, C["ridge"])


def porch(m):
    """현관: 박공 벽(돌 갓돌) + 뾰족 아치 문, 옆벽, 위 박공지붕."""
    x0, x1, zf = PORCH; w = x1 - x0; ac = (x0 + x1) / 2; yw = B + 4.0; apex = B + 5.35
    F = Face(V(x0, 0, zf), (1, 0, 0), (0, 0, 1))
    cut = door(m, F, w / 2, B + 0.12)
    bricks(m, F, 0, w, B, yw, [cut], seed=81)
    gable_wall(m, F, 0, w, yw, apex, 82)
    slab(m, F, -0.02, w + 0.02, B, B + 0.12, 0.0, 0.06, C["stone"])
    for a0, a1 in ((-0.02, cut[0]), (cut[1], w + 0.02)):
        slab(m, F, a0, a1, B + Y_SB[0], B + Y_SB[1], 0.0, 0.06, C["stone"])
    for s in (-1, 1):                                                         # 갓돌 + 발 받침돌
        foot = F.P(w / 2 + s * (w / 2 + 0.12), yw - 0.05, -0.15); tip = F.P(w / 2, apex + 0.16, -0.15)
        m.beam(foot, tip, 0.5, 0.22, C["stone"])
        m.box((ac + s * (w / 2 - 0.12), yw - 0.32, zf - 0.15), (0.48, 0.34, 0.5), C["stone"])
    m.box((ac, apex + 0.08, zf - 0.15), (0.3, 0.3, 0.4), C["stone"])
    for s in (0, 1):                                                          # 옆벽
        Fs = Face(V(x0, 0, BAYZ), (0, 0, 1), (-1, 0, 0)) if s == 0 else Face(V(x1, 0, zf), (0, 0, -1), (1, 0, 0))
        dz = zf - BAYZ
        cut2 = (dz / 2 - 0.35, dz / 2 + 0.35, B + 1.6, B + 2.9)               # 옆 작은 창
        win_rect(m, Fs, dz / 2, B + 1.6, B + 2.9, 77 + s, w=0.7)
        bricks(m, Fs, 0, dz, B, yw, [cut2], seed=85 + s)
        slab(m, Fs, -0.02, dz + 0.02, B, B + 0.12, 0.0, 0.06, C["stone"])
    # 지붕 (용마루가 앞뒤로) — 박공 벽 뒤
    ry = apex - 0.25; zfr = zf - 0.3
    for s in (-1, 1):
        ex = ac + s * (w / 2 + 0.3); ye = ry - (w / 2 + 0.3) * ((ry - yw) / (w / 2))
        slates(m, [V(ac, ry, zfr), V(ex, ye, zfr), V(ex, ye, BAYZ), V(ac, ry, BAYZ)], (0, 0, 1), seed=90 + s, course=0.36, tile=0.9)
        m.beam(V(ex, ye - 0.05, zfr), V(ex, ye - 0.05, BAYZ), 0.14, 0.14, C["metal"])
    m.beam(V(ac, ry + 0.05, zfr), V(ac, ry + 0.05, BAYZ), 0.2, 0.12, C["ridge"])
    m.box((ac, B - 0.02, zf + 0.45), (w - 0.6, 0.14, 0.9), C["stone2"])                                 # 문 앞 디딤돌


def stair_hall(m):
    """뒤 계단실: 2층 벽돌, 층마다 창 둘, 끝이 우진각인 지붕이 큰 지붕에 붙어요. 바닥은 땅(0)까지 내려가요."""
    x0, x1, zb = BUMP; w = x1 - x0
    Fr = Face(V(x1, 0, zb), (-1, 0, 0), (0, 0, -1))
    cuts = []
    for k, a in enumerate((w / 2 - 1.1, w / 2 + 1.1)):
        cuts.append(win_arch(m, Fr, a, B + Y_W1, B + Y_SPR, 700 + k, nseg=6, size=BRK_BACK))
        cuts.append(win_rect(m, Fr, a, B + Y_W2[0], B + Y_W2[1], 710 + k))
    bricks(m, Fr, 0, w, 0.0, B + Y_WALL, cuts, seed=91, size=BRK_BACK)
    bands(m, Fr, -0.1, w + 0.1)
    slab(m, Fr, -0.05, w + 0.05, 0.0, B + 0.14, 0.0, 0.05, C["cement"])
    for s in (0, 1):
        Fs = Face(V(x0, 0, -HD), (0, 0, -1), (-1, 0, 0)) if s == 0 else Face(V(x1, 0, zb), (0, 0, 1), (1, 0, 0))
        dz = -HD - zb
        c2 = [win_rect(m, Fs, dz / 2, B + Y_W2[0], B + Y_W2[1], 720 + s)]
        bricks(m, Fs, 0, dz, 0.0, B + Y_WALL, c2, seed=93 + s, size=BRK_BACK)
        bands(m, Fs, -0.1, dz + 0.1)
        slab(m, Fs, -0.05, dz + 0.05, 0.0, B + 0.14, 0.0, 0.05, C["cement"])
    downpipe(m, x1 - 0.25, zb, 0, -1, 0.0)
    # 지붕
    ex0, ex1, ez = x0 - OV + 0.15, x1 + OV - 0.15, zb - OV
    hw = (ex1 - ex0) / 2; xm = (ex0 + ex1) / 2; ry = E + hw * TA; za = ez + hw; zm = -(HD + OV) + (ry - E) / TA
    slates(m, [V(ex0, E, ez), V(ex1, E, ez), V(xm, ry, za)], (1, 0, 0), seed=95)
    slates(m, [V(ex0, E, ez), V(xm, ry, za), V(xm, ry, zm), V(ex0, E, -(HD + OV))], (0, 0, 1), seed=96)
    slates(m, [V(ex1, E, ez), V(xm, ry, za), V(xm, ry, zm), V(ex1, E, -(HD + OV))], (0, 0, 1), seed=97)
    m.beam(V(xm, ry + 0.06, za), V(xm, ry + 0.06, zm), 0.26, 0.15, C["ridge"])
    for p in ((ex0, E, ez), (ex1, E, ez)): m.beam(V(*p) + V(0, 0.06, 0), V(xm, ry + 0.06, za), 0.24, 0.14, C["ridge"])
    eaves(m, [V(ex0, E, -(HD + OV) + 0.3), V(ex0, E, ez), V(ex1, E, ez), V(ex1, E, -(HD + OV) + 0.3)],
          [V(x0, 0, -HD), V(x0, 0, zb), V(x1, 0, zb), V(x1, 0, -HD)])


def eaves(m, edge, wall):
    """처마: 끝판(물받이 판) + 처마 밑면 + 물받이. edge = 처마 끝 꺾은선(높이 E), wall = 벽 선(같은 수)."""
    for k in range(len(edge) - 1):
        a, b = edge[k], edge[k + 1]; wa, wb = wall[k], wall[k + 1]
        m.quad(a, b, b + V(0, -0.22, 0), a + V(0, -0.22, 0), C["metal2"])
        m.quad(a + V(0, -0.22, 0), b + V(0, -0.22, 0), V(wb[0], E - 0.22, wb[2]), V(wa[0], E - 0.22, wa[2]), C["soffit"])
        d = (b - a); d[1] = 0; d /= np.linalg.norm(d); nout = np.array([d[2], 0, -d[0]])
        if np.dot(nout, a - wa) < 0: nout = -nout
        m.beam(a + nout * 0.08 + V(0, -0.05, 0), b + nout * 0.08 + V(0, -0.05, 0), 0.16, 0.14, C["metal"])


def roof(m):
    xe, ze = HL + OV, HD + OV
    def skip_front(p):                                     # 가운데 박공 칸 앞의 처마는 박공 지붕이 덮어요
        return BAYC[0] + 0.02 < p[0] < BAYC[1] - 0.02 and p[2] > HD - 0.25
    bx0, bx1 = BUMP[0] - OV + 0.15, BUMP[1] + OV - 0.15
    def skip_rear(p):                                      # 계단실 지붕 밑으로 들어가는 부분
        if not (bx0 < p[0] < bx1): return False
        zv = min(p[0] - bx0, bx1 - p[0]) - (HD + OV)
        return p[2] < zv
    slates(m, [V(-xe, E, ze), V(xe, E, ze), V(XR, RIDGE, 0), V(-XR, RIDGE, 0)], (1, 0, 0), seed=1, skip=skip_front)
    slates(m, [V(-xe, E, -ze), V(xe, E, -ze), V(XR, RIDGE, 0), V(-XR, RIDGE, 0)], (1, 0, 0), seed=2, skip=skip_rear)
    slates(m, [V(-xe, E, -ze), V(-xe, E, ze), V(-XR, RIDGE, 0)], (0, 0, 1), seed=3)
    slates(m, [V(xe, E, -ze), V(xe, E, ze), V(XR, RIDGE, 0)], (0, 0, 1), seed=4)
    # 용마루·추녀마루 덮개
    m.beam(V(-XR - 0.1, RIDGE + 0.07, 0), V(XR + 0.1, RIDGE + 0.07, 0), 0.3, 0.17, C["ridge"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam(V(sx * xe, E + 0.07, sz * ze), V(sx * XR, RIDGE + 0.07, 0), 0.28, 0.16, C["ridge"])
    # 처마 (가운데 박공 칸·계단실 자리는 끊어요)
    wall = lambda x, z: V(x, 0, z)
    eaves(m, [V(-xe, E, ze), V(BAYC[0], E, ze)], [wall(-HL, HD), wall(BAYC[0], HD)])
    eaves(m, [V(BAYC[1], E, ze), V(xe, E, ze), V(xe, E, -ze), V(bx1, E, -ze)],
          [wall(BAYC[1], HD), wall(HL, HD), wall(HL, -HD), wall(bx1, -HD)])
    eaves(m, [V(bx0, E, -ze), V(-xe, E, -ze), V(-xe, E, ze)], [wall(bx0, -HD), wall(-HL, -HD), wall(-HL, HD)])
    # 도머 (칸 경계 위, 정면 쪽만) · 굴뚝
    for k, x in enumerate(WB[1:-1] + EB[1:3]): dormer(m, x, 2.45, k)
    def roof_y(x, z):
        return min(E + (ze - abs(z)) * TA, E + (xe - abs(x)) * TA)
    for k, (x, z) in enumerate(((-HL + 1.2, 0.0), (EB[3], 1.9), (HL - 1.3, 0.4))):
        chimney(m, x, z, roof_y(x, z) - 0.5, RIDGE + 0.85, 300 + k)


# ── 축대와 마당 ──────────────────────────────────────────────────────────────
ZK, ZD, ZE, ZP = 8.4, 14.5, 21.0, 25.0          # 화단 경계석, 길 끝, 축대 앞 끝, 운동장 시작
XW, XE = -50.5, 48.5                             # 축대 서쪽 끝(뒤쪽 모서리)·동쪽 끝
XWF = -43.3                                      # 축대 서쪽 끝(앞쪽 모서리) — 서쪽 끝은 학교 담장을 따라 비스듬해요
def xw(z): return XW + (XWF - XW) * (z - ZR) / (ZE - ZR)
ZR = -7.25                                       # 축대 뒤 끝
ST_W, SR_W, POD, SR_E, ST_E = (-31.5, -11.3), (-11.3, -8.9), (-8.9, -3.9), (-3.9, -1.5), (-1.5, 22.5)
RAMP = (9.5, 14.5, 6.0)                          # 동쪽 내리막 (z0, z1, 길이)


def clip_lin(poly, f):
    """다각형(2D)을 f(p) >= 0 인 쪽만 남겨요 (f 는 1차식)."""
    out = []
    for i in range(len(poly)):
        a, b = np.asarray(poly[i], float), np.asarray(poly[(i + 1) % len(poly)], float)
        fa, fb = f(a), f(b)
        if fa >= 0: out.append(a)
        if (fa >= 0) != (fb >= 0): out.append(a + (b - a) * (fa / (fa - fb)))
    return out if len(out) >= 3 else []


def ground_quad(m, x0, x1, z0, z1, y, colf, step=1.5, seed=0, west=True):
    """바닥 칸 채우기. west=True 면 축대 서쪽 끝(비스듬한 담장 선) 바깥은 잘라내요."""
    nx, nz = max(1, int(math.ceil((x1 - x0) / step))), max(1, int(math.ceil((z1 - z0) / step)))
    xs, zs = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1)
    for i in range(nx):
        for j in range(nz):
            c = colf((xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2, i * 31 + j * 7 + seed)
            cell = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
            if west and xs[i] < xw(zs[j + 1]) + 1e-6:
                cell = clip_lin(cell, lambda p: p[0] - xw(p[1]))
                if not cell: continue
            for k in range(1, len(cell) - 1):
                Mesh.tri(m, V(cell[0][0], y, cell[0][1]), V(cell[k][0], y, cell[k][1]), V(cell[k + 1][0], y, cell[k + 1][1]), c)


def stone_wall(m, F, length, y0, y1, seed, rubble=False):
    """화강석 축대: 돌마다 색·크기가 조금씩 다르고 살짝 튀어나와요. rubble=True 면 막돌(작고 들쭉날쭉)."""
    rng = np.random.default_rng(seed)
    m.quad(F.P(0, y0, 0), F.P(length, y0, 0), F.P(length, y1, 0), F.P(0, y1, 0), hexcol("#8f8a80"))
    ch = 0.36 if rubble else 0.5; y = y0; row = 0
    while y < y1 - 0.05:
        h = min(ch * rng.uniform(0.8, 1.15), y1 - y); a = -rng.uniform(0, 0.5) if row % 2 else 0.0
        while a < length:
            w = (rng.uniform(0.45, 0.8) if rubble else rng.uniform(0.9, 1.4))
            a0, a1 = max(a, 0) + 0.025, min(a + w, length) - 0.025
            if a1 - a0 > 0.08:
                jy = rng.uniform(-0.03, 0.03) if rubble else 0.0
                col = tone(hexcol(["#bdb7aa", "#aaa497", "#c8c2b5", "#9f998c", "#b4ae9f"][rng.integers(5)]), int(rng.integers(999)), 0.06)
                dd = rng.uniform(0.04, 0.09)
                m.quad(F.P(a0, y + 0.025 + jy, dd), F.P(a1, y + 0.025, dd), F.P(a1, y + h - 0.025, dd), F.P(a0, y + h - 0.025 + jy, dd), col)
                m.quad(F.P(a0, y + h - 0.025 + jy, 0), F.P(a1, y + h - 0.025, 0), F.P(a1, y + h - 0.025, dd), F.P(a0, y + h - 0.025 + jy, dd), tone(col, 7, 0.05))
            a += w
        y += h; row += 1
    slab(m, F, -0.05, length + 0.05, y1 - 0.02, y1 + 0.12, -0.1, 0.1, C["conc"])          # 갓돌


def stands(m, x0, x1, seed):
    """초록 계단식 스탠드 (네 단) + 빨간 차양 지붕."""
    n = 5; rise, run = TER / n, (ZP - ZE) / n
    for k in range(n):
        za, zb = ZE + run * k, ZE + run * (k + 1); yt = TER - rise * (k + 1)
        if yt > 0.01:
            ground_quad(m, x0, x1, za, zb, yt, lambda x, z, s: tone(C["seat"] if (s // 31) % 2 == 0 else C["seat2"], s, 0.03), step=1.5, seed=seed + k, west=False)
        m.quad(V(x0, yt, za), V(x1, yt, za), V(x1, yt + rise, za), V(x0, yt + rise, za), C["riser"])
        if yt > 0.01:
            for x in (x0, x1): m.quad(V(x, 0, za), V(x, 0, zb), V(x, yt, zb), V(x, yt, za), C["riser"])
    # 차양: 앞뒤 기둥, 살짝 기운 지붕
    yb, yf = TER + 2.55, TER + 2.15; zb_, zf_ = ZE - 0.2, ZP - 0.25
    xs = np.linspace(x0 + 0.3, x1 - 0.3, max(2, int((x1 - x0) / 4.2) + 1))
    for x in xs:
        m.cyl((x, zf_), 0.06, 0.06, 0.0, yf, C["post"], seg=6, cap=False)
        m.cyl((x, zb_), 0.06, 0.06, TER, yb, C["post"], seg=6, cap=False)
        m.beam(V(x, yf - 0.1, zf_), V(x, yb - 0.1, zb_), 0.08, 0.14, C["post"])
    m.beam(V(x0, yf, zf_), V(x1, yf, zf_), 0.1, 0.16, C["post"])
    m.beam(V(x0, yb, zb_), V(x1, yb, zb_), 0.1, 0.16, C["post"])
    za, zb2 = zb_ - 0.45, zf_ + 0.5; ya, yb2 = yb + 0.12 + 0.45 * (yb - yf) / (zf_ - zb_), yf + 0.12 - 0.5 * (yb - yf) / (zf_ - zb_)
    for k in range(int((x1 - x0) / 0.9)):                            # 골함석 지붕 (골마다 색이 조금 달라요)
        xa, xb = x0 - 0.2 + k * 0.9, min(x0 - 0.2 + (k + 1) * 0.9, x1 + 0.2)
        col = tone(C["canopy"], seed + k, 0.05)
        m.quad(V(xa, ya, za), V(xb, ya, za), V(xb, yb2, zb2), V(xa, yb2, zb2), col)
        m.quad(V(xa, ya - 0.06, za), V(xb, ya - 0.06, za), V(xb, yb2 - 0.06, zb2), V(xa, yb2 - 0.06, zb2), C["canopy2"])
    for z, y in ((za, ya), (zb2, yb2)):
        m.quad(V(x0 - 0.2, y - 0.06, z), V(x1 + 0.2, y - 0.06, z), V(x1 + 0.2, y + 0.02, z), V(x0 - 0.2, y + 0.02, z), C["white2"])


def steps(m, x0, x1, z0, z1, y0, y1, n, col=None):
    rise, run = (y0 - y1) / n, (z1 - z0) / n
    for k in range(n):
        za, zb = z0 + run * k, z0 + run * (k + 1); yt = y0 - rise * (k + 1)
        m.quad(V(x0, yt, za), V(x1, yt, za), V(x1, yt, zb), V(x0, yt, zb), tone(col or C["conc"], k, 0.03))
        m.quad(V(x0, yt, za), V(x1, yt, za), V(x1, yt + rise, za), V(x0, yt + rise, za), C["conc2"])
        for x in (x0, x1): m.quad(V(x, y1, za), V(x, y1, zb), V(x, yt, zb), V(x, yt + rise, za), C["conc2"])


def handrail(m, a, b, h=0.9):
    m.beam(V(*a) + V(0, h, 0), V(*b) + V(0, h, 0), 0.06, 0.06, C["rail"])
    n = max(2, int(np.linalg.norm(np.subtract(b, a)) / 1.8) + 1)
    for t in np.linspace(0, 1, n):
        p = np.add(a, np.subtract(b, a) * t); m.cyl((p[0], p[2]), 0.03, 0.03, p[1], p[1] + h, C["rail"], seg=5, cap=False)


def kerb(m, x0, x1, z, y, seed, back=-1):
    """색칠한 경계석 (노랑·파랑·초록·흰색이 번갈아). back = 경계석 윗면이 놓이는 쪽 (z 방향 부호)."""
    cols = [C["kerbY"], C["kerbB"], C["kerbG"], C["kerbW"]]
    xs = np.arange(x0, x1, 1.0)
    for k, xa in enumerate(xs):
        xb = min(xa + 1.0, x1); col = cols[(k + seed) % 4]
        m.quad(V(xa, y, z), V(xb, y, z), V(xb, y + 0.16, z), V(xa, y + 0.16, z), col)
        m.quad(V(xa, y + 0.16, z), V(xb, y + 0.16, z), V(xb, y + 0.16, z + 0.15 * back), V(xa, y + 0.16, z + 0.15 * back), col)


def terrace(m, rng):
    T = TER
    def asph(x, z, s): return tone(mix(C["asph"], C["asph2"], _soft(x, z, 0.4)), s, 0.03)
    def conc(x, z, s): return tone(mix(C["conc"], C["conc2"], 0.4 * _soft(x, z, 0.5)), s, 0.03)
    def lawn(x, z, s): return tone(mix(C["lawn"], C["lawn2"], _soft(x, z, 0.35)), s, 0.04)
    def soil(x, z, s): return tone(mix(C["soil"], C["lawn2"], 0.35 * _soft(x, z, 0.3)), s, 0.05)
    # 윗면
    ground_quad(m, XW, BUMP[0], ZR, -HD, T, conc); ground_quad(m, BUMP[1], XE, ZR, -HD, T, conc)
    ground_quad(m, XW, -HL, -HD, ZK, T, conc); ground_quad(m, HL, XE, -HD, ZK, T, conc)
    ground_quad(m, -HL, BAYC[0], HD, ZK - 0.15, T + 0.06, soil); ground_quad(m, PORCH[1], HL, HD, ZK - 0.15, T + 0.06, soil)
    ground_quad(m, BAYC[0], PORCH[0], BAYZ, ZK, T, conc); ground_quad(m, PORCH[1], BAYC[1], BAYZ, ZK, T, conc)
    ground_quad(m, PORCH[0], PORCH[1], PORCH[2], ZK, T, conc)
    ground_quad(m, XW, XE, ZK, ZD, T, asph)
    ground_quad(m, XW, -12.0, ZD + 0.15, ZE, T + 0.04, lawn); ground_quad(m, -0.8, XE, ZD + 0.15, ZE, T + 0.04, lawn)
    ground_quad(m, -12.0, -0.8, ZD, ZE, T, conc)
    kerb(m, -HL, BAYC[0], ZK, T, 0); kerb(m, PORCH[1], HL, ZK, T, 2)
    for xa, xb in ((xw(ZD) + 0.2, -12.0), (-0.8, XE)):
        kerb(m, xa, xb, ZD, T, 1, back=1)
    # 흰 화살표 (길 위)
    for ax in (-38.0, 30.0):
        az = 11.4; s = 1 if ax < 0 else -1
        pts = [V(ax - 1.6 * s, T + 0.02, az - 0.12), V(ax + 0.3 * s, T + 0.02, az - 0.12), V(ax + 0.3 * s, T + 0.02, az + 0.12), V(ax - 1.6 * s, T + 0.02, az + 0.12)]
        m.quad(*pts, C["kerbW"]); m.tri(V(ax + 0.3 * s, T + 0.02, az - 0.45), V(ax + 1.1 * s, T + 0.02, az), V(ax + 0.3 * s, T + 0.02, az + 0.45), C["kerbW"])
    # 옆·뒤 축대 벽
    stone_wall(m, Face(V(BUMP[0], 0, ZR), (-1, 0, 0), (0, 0, -1)), BUMP[0] - XW, 0, T, 11)
    dw = np.array([XWF - XW, 0, ZE - ZR]); Lw = float(np.linalg.norm(dw)); dw /= Lw
    stone_wall(m, Face(V(XE, 0, ZR), (-1, 0, 0), (0, 0, -1)), XE - BUMP[1], 0, T, 12)
    stone_wall(m, Face(V(XW, 0, ZR), dw, (-dw[2], 0, dw[0])), Lw, 0, T, 13)
    stone_wall(m, Face(V(XE, 0, RAMP[0]), (0, 0, -1), (1, 0, 0)), RAMP[0] - ZR, 0, T, 14)
    stone_wall(m, Face(V(XE, 0, ZE), (0, 0, -1), (1, 0, 0)), ZE - RAMP[1], 0, T, 15)
    stone_wall(m, Face(V(XWF, 0, ZE), (1, 0, 0), (0, 0, 1)), ST_W[0] - XWF, 0, T, 16, rubble=True)
    # 동쪽 내리막 길
    z0, z1, L = RAMP
    m.quad(V(XE, T, z0), V(XE, T, z1), V(XE + L, 0.03, z1), V(XE + L, 0.03, z0), C["asph"])
    for z in (z0, z1):
        m.tri(V(XE, 0, z), V(XE, T, z), V(XE + L, 0, z), C["conc2"])
        m.beam(V(XE, T + 0.35, z), V(XE + L, 0.35, z), 0.18, 0.7, C["conc"])
    # 스탠드·계단·구령대
    stands(m, *ST_W, 200); stands(m, *ST_E, 300)
    for x0, x1 in (SR_W, SR_E):
        steps(m, x0, x1, ZE, ZP, T, 0, 9)
        handrail(m, (x0 + 0.1, T, ZE), (x0 + 0.1, 0, ZP)); handrail(m, (x1 - 0.1, T, ZE), (x1 - 0.1, 0, ZP))
    x0, x1 = POD; zf = ZE + 3.3; yt = T + 0.35
    m.box(((x0 + x1) / 2, 0, (ZE + zf) / 2), (x1 - x0, yt, zf - ZE), C["conc"], top=C["conc2"])
    F = Face(V(x0, 0, zf), (1, 0, 0), (0, 0, 1))
    m.quad(F.P(1.7, 0.0, 0.01), F.P(3.3, 0.0, 0.01), F.P(3.3, 1.75, 0.01), F.P(1.7, 1.75, 0.01), hexcol("#4d6b57"))      # 창고 문
    m.quad(F.P(0.6, 1.95, 0.01), F.P(4.4, 1.95, 0.01), F.P(4.4, 2.05, 0.01), F.P(0.6, 2.05, 0.01), C["white2"])
    for a, b in (((x0 + 0.05, yt, ZE + 0.1), (x0 + 0.05, yt, zf - 0.05)), ((x0 + 0.05, yt, zf - 0.05), (x1 - 0.05, yt, zf - 0.05)),
                 ((x1 - 0.05, yt, zf - 0.05), (x1 - 0.05, yt, ZE + 0.1))):
        handrail(m, a, b, 1.0)
    # 동쪽 잔디 비탈 (축대 앞 → 운동장 높이)
    for x0, x1 in ((ST_E[1], XE),):
        n = int((x1 - x0) / 2.5) + 1; xs = np.linspace(x0, x1, n + 1)
        for k in range(n):
            col = tone(mix(C["lawn"], C["lawn2"], _soft(xs[k], ZE, 0.4)), k, 0.05)
            m.quad(V(xs[k], T, ZE), V(xs[k + 1], T, ZE), V(xs[k + 1], 0.02, ZP + 0.5), V(xs[k], 0.02, ZP + 0.5), col)
        m.tri(V(x1, T, ZE), V(x1, 0, ZE), V(x1, 0.02, ZP + 0.5), C["conc2"])


# ── 나무·작은 것들 ───────────────────────────────────────────────────────────
def pad(m, x, y, z, r, ry, col, rng, seg=6):
    """잎 방석: 아래는 납작하고 위는 둥근, 가장자리가 들쭉날쭉한 덩어리. 위쪽이 더 밝아요."""
    if map_foliage() and r > 0.34: rng.uniform(0.82, 1.15, seg); rng.uniform(0, 1); clump_mark(m, (x, y + ry * 0.25, z), (r, ry * 0.8, r), 0.0, col); return
    ys = [-0.5, -0.2, 0.25, 0.7, 1.0]; rs = [0.0, 0.9, 1.0, 0.72, 0.0]
    jit = rng.uniform(0.82, 1.15, seg); rot = rng.uniform(0, 2 * math.pi)
    shades = [0.72, 0.85, 1.0, 1.08, 1.15]
    rings = [[V(x + r * rr * jit[k] * math.cos(rot + 2 * math.pi * k / seg), y + ry * yy * (1 + 0.15 * (jit[k] - 1)),
                z + r * rr * jit[k] * math.sin(rot + 2 * math.pi * k / seg)) for k in range(seg)] for yy, rr in zip(ys, rs)]
    for b in range(len(rings) - 1):
        cb = [min(1.0, c * shades[b + 1]) for c in col]
        for k in range(seg):
            k2 = (k + 1) % seg
            if rs[b] == 0: m.tri(rings[b][k], rings[b + 1][k2], rings[b + 1][k], cb)
            elif rs[b + 1] == 0: m.tri(rings[b][k], rings[b][k2], rings[b + 1][k], cb)
            else: m.quad(rings[b][k], rings[b][k2], rings[b + 1][k2], rings[b + 1][k], cb)


def branch(m, a, b, r, col):
    """가지: 뚜껑 없는 세모 막대 (잎에 가려 끝이 안 보여요)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; d /= np.linalg.norm(d)
    s1 = np.cross(d, [0, 1.0, 0]); s1 = s1 / (np.linalg.norm(s1) + 1e-9); s2 = np.cross(s1, d)
    ring = [s2 * math.cos(t) + s1 * math.sin(t) for t in (0, 2.094, 4.189)]
    for k in range(3):
        u, v = ring[k] * r, ring[(k + 1) % 3] * r
        m.quad(a + u, a + v, b + v * 0.7, b + u * 0.7, col)


def cloud_pine(m, x, z, y0, h, rng, props=True, seg=6):
    """손질한 정원 소나무(사진처럼): 굽은 붉은 줄기, 층층이 뻗은 가지 끝마다 둥근 잎 덩어리, 둥근 꼭대기, 버팀목."""
    lean = rng.uniform(-0.7, 0.7, 2); bark = C["bark"] if rng.random() < 0.5 else C["bark2"]
    def trunk(t): return V(x + lean[0] * t ** 1.6 + 0.25 * math.sin(t * 5), y0 + h * 0.8 * t, z + lean[1] * t ** 1.6)
    ts = np.linspace(0, 1, 5)
    for a, b in zip(ts, ts[1:]): m.beam(trunk(a), trunk(b), 0.42 - 0.22 * a, 0.42 - 0.22 * a, bark)
    col = PINE[rng.integers(len(PINE))]
    layers = [(0.36, 4, 0.92), (0.52, 4, 0.74), (0.67, 3, 0.52), (0.8, 2, 0.28)]
    for li, (fy, npad, fr) in enumerate(layers):
        a0 = rng.uniform(0, 2 * math.pi)
        for k in range(npad):
            ang = a0 + 2 * math.pi * k / npad + rng.uniform(-0.35, 0.35)
            base = trunk(fy - 0.06); rr = h * 0.36 * fr * rng.uniform(0.85, 1.1)
            tip = V(base[0] + math.cos(ang) * rr, y0 + h * fy + rng.uniform(-0.2, 0.2), base[2] + math.sin(ang) * rr)
            branch(m, base, tip - V(0, 0.2, 0), 0.09, bark)
            pr = h * rng.uniform(0.15, 0.185) * (1.1 - 0.16 * li)
            pad(m, tip[0], tip[1], tip[2], pr, pr * 0.62, tone(col, int(rng.integers(999)), 0.08), rng, seg=seg)
    top = trunk(1.0); pr = h * 0.17
    pad(m, top[0], top[1] + 0.05, top[2], pr, pr * 0.75, tone(col, 5, 0.06), rng, seg=seg)
    if props:                                                       # 버팀목 셋
        for k in range(3):
            ang = rng.uniform(0, 2 * math.pi) + k * 2.1; tip = trunk(0.42)
            foot = V(x + math.cos(ang) * h * 0.3, y0, z + math.sin(ang) * h * 0.3)
            m.beam(foot, tip + V(math.cos(ang) * h * 0.08, 0, math.sin(ang) * h * 0.08), 0.07, 0.07, C["prop"])


def leafy_tree(m, x, z, y0, h, rng, kind="leaf"):
    """잎 넓은 나무(느티·벚): 갈라진 줄기 + 잎 덩어리 여러 개."""
    cols = LEAF if kind == "leaf" else [hexcol(c) for c in ("#f0b9c9", "#e9a3b8", "#f5ccd8")]
    top = V(x + rng.uniform(-0.3, 0.3), y0 + h * 0.5, z + rng.uniform(-0.3, 0.3))
    m.beam(V(x, y0, z), top, 0.4, 0.4, C["bark"])
    for k in range(6):
        ang = rng.uniform(0, 2 * math.pi); rr = h * rng.uniform(0.12, 0.28)
        c = V(top[0] + math.cos(ang) * rr, y0 + h * rng.uniform(0.6, 0.82), top[2] + math.sin(ang) * rr)
        if k < 3: m.beam(top, c, 0.16, 0.16, C["bark"])
        r = h * rng.uniform(0.17, 0.23)
        pad(m, c[0], c[1], c[2], r, r * 0.85, tone(cols[k % len(cols)], int(rng.integers(999)), 0.06), rng, seg=7)
    r = h * 0.22; pad(m, top[0], y0 + h * 0.86, top[2], r, r * 0.8, cols[0], rng, seg=6)


def shrub(m, x, z, y0, r, rng):
    pad(m, x, y0 + r * 0.55, z, r, r * 0.6, tone(BOX[rng.integers(3)], int(rng.integers(999)), 0.06), rng, seg=6)


def statue(m, x, z, y0, rng):
    """돌 받침 위 청동상."""
    m.box((x, y0, z), (1.3, 0.3, 1.3), C["stone2"]); m.box((x, y0 + 0.3, z), (0.95, 1.5, 0.95), C["stone"])
    m.box((x, y0 + 1.8, z), (1.15, 0.14, 1.15), C["stone2"])
    b = y0 + 1.94; c = C["bronze"]
    m.cyl((x, z), 0.26, 0.22, b, b + 0.85, c, seg=8)                          # 다리·치마
    m.cyl((x, z), 0.24, 0.27, b + 0.85, b + 1.45, c, seg=8)                   # 몸
    for s in (-1, 1): m.beam(V(x + s * 0.3, b + 1.42, z), V(x + s * 0.36, b + 0.95, z + 0.08), 0.12, 0.12, c)
    m.cyl((x, z), 0.08, 0.08, b + 1.45, b + 1.55, c, seg=6)
    m.cyl((x, z), 0.13, 0.15, b + 1.55, b + 1.72, c, seg=8); m.cyl((x, z), 0.15, 0.05, b + 1.72, b + 1.86, c, seg=8)


def flagpole(m, x, z, y0, h, flag):
    """흰 게양대와 깃발 (flag 1 = 태극기, 2 = 초록 교기). 깃발은 앞뒤 모두 그려요."""
    m.cyl((x, z), 0.07, 0.05, y0, y0 + h, C["white"], seg=8); m.cyl((x, z), 0.1, 0.1, y0 + h, y0 + h + 0.12, C["gold"], seg=8)
    if not flag: return
    fy = y0 + h - 0.3; fw, fh = 1.5, 1.0; x0 = x + 0.07
    m.quad(V(x0, fy - fh, z), V(x0 + fw, fy - fh, z), V(x0 + fw, fy, z), V(x0, fy, z), C["white"] if flag == 1 else hexcol("#2f6c4f"))
    if flag != 1: return
    cx, cy, r = x0 + fw / 2, fy - fh / 2, 0.25
    def disc(px, py, rr, a0, a1, n, col, zc):
        P = arc_pts(px, py, rr, a0, a1, n)
        for k in range(n): m.tri(V(px, py, zc), V(P[k][0], P[k][1], zc), V(P[k + 1][0], P[k + 1][1], zc), col)
    red, blue, blk = hexcol("#cd2e3a"), hexcol("#0047a0"), hexcol("#202020")
    for sd in (1, -1):                                                      # 앞·뒤
        zc = z + sd * 0.012; zc2 = z + sd * 0.02
        disc(cx, cy, r, 0, math.pi, 8, red, zc); disc(cx, cy, r, math.pi, 2 * math.pi, 8, blue, zc)
        disc(cx - r / 2, cy, r / 2, math.pi, 2 * math.pi, 5, red, zc2); disc(cx + r / 2, cy, r / 2, 0, math.pi, 5, blue, zc2)
        for qx in (-1, 1):                                                  # 네 귀의 괘
            for qy in (-1, 1):
                for k in range(3):
                    yb = cy + qy * (0.3 + k * 0.045)
                    m.quad(V(cx + qx * 0.45, yb, zc), V(cx + qx * 0.6, yb, zc), V(cx + qx * 0.6, yb + 0.028, zc), V(cx + qx * 0.45, yb + 0.028, zc), blk)


def lamp(m, x, z, y0):
    m.cyl((x, z), 0.08, 0.06, y0, y0 + 3.8, hexcol("#2f3436"), seg=6)
    m.box((x, y0 + 3.8, z), (0.36, 0.42, 0.36), hexcol("#f2ead0")); m.box((x, y0 + 4.22, z), (0.46, 0.08, 0.46), hexcol("#2f3436"))


def garden(m, rng):
    T = TER
    # 건물 앞 화단: 칸 경계(선홈통) 앞마다 손질한 소나무, 사이에 회양목, 꽃
    xs = [x for x in WB[1:-1] + EB[1:-1]] + [-HL + 2.6, HL - 2.4]
    for k, x in enumerate(xs):
        cloud_pine(m, x + rng.uniform(-0.6, 0.6), 7.15, T + 0.06, rng.uniform(6.2, 7.8), rng, seg=7)
    for x in np.arange(-HL + 1.0, HL - 0.5, 1.7):
        if BAYC[0] - 0.8 < x < BAYC[1] + 0.8 or any(abs(x - q) < 1.3 for q in xs): continue
        shrub(m, x, 7.6, T + 0.06, rng.uniform(0.45, 0.62), rng)
    for x in np.arange(-HL + 0.5, HL, 0.8):                                  # 꽃 (경계석 앞 줄)
        if BAYC[0] - 0.5 < x < PORCH[1] + 0.5: continue
        c = FLOW[int(Hh(int(x * 10), 3) * 4)]; zz = 8.05 + 0.1 * math.sin(x * 3)
        m.quad(V(x - 0.16, T + 0.22, zz - 0.14), V(x + 0.16, T + 0.22, zz - 0.14), V(x + 0.16, T + 0.22, zz + 0.12), V(x - 0.16, T + 0.22, zz + 0.12), c)
        m.quad(V(x - 0.16, T + 0.06, zz + 0.12), V(x + 0.16, T + 0.06, zz + 0.12), V(x + 0.16, T + 0.22, zz + 0.12), V(x - 0.16, T + 0.22, zz + 0.12), dark(c, 0.85))
    # 서쪽 끝 3·1운동 기념비 (검은 비석 + 흰 받침), 현관 옆 둥근 돌
    m.box((-41.4, T, 7.6), (2.4, 0.35, 1.3), C["conc"]); m.box((-41.4, T + 0.35, 7.6), (0.9, 1.0, 0.55), C["stone"])
    m.box((-41.4, T + 1.35, 7.6), (0.75, 1.25, 0.32), C["blackst"]); m.box((-41.4, T + 2.6, 7.6), (0.82, 0.12, 0.38), C["blackst"])
    for k in range(3):
        m.box((7.4 + k * 0.1, T, 7.3), (1.6 - k * 0.4, 0.4 + k * 0.25, 1.0 - k * 0.25), tone(C["stone2"], k, 0.05))
    # 아래 화단: 소나무, 잎나무, 회양목 줄, 기념비, 동상, 국기 게양대, 시계 기둥, 가로등
    for x, z, h in ((-41.4, 17.0, 7.2), (-36.0, 18.6, 6.8), (-28.5, 17.8, 7.8), (-17.0, 18.6, 6.6), (12.5, 18.3, 7.2), (21.0, 18.0, 6.9), (31.0, 18.5, 7.6), (39.0, 17.8, 6.4)):
        cloud_pine(m, x, z, T + 0.04, h, rng, props=rng.random() < 0.6)
    for x, z, h, kind in ((45.0, 18.5, 9.0, "leaf"), (26.0, 16.2, 6.5, "cherry"), (-20.0, 16.0, 6.2, "cherry")):
        leafy_tree(m, x, z, T + 0.04, h, rng, kind)
    for x in np.arange(xw(20.35) + 0.8, XE - 0.5, 1.35):
        if -12.6 < x < 0.2: continue
        shrub(m, x, 20.35, T + 0.04, rng.uniform(0.38, 0.5), rng)
        if rng.random() < 0.5: shrub(m, x + 0.6, 15.1, T + 0.04, rng.uniform(0.32, 0.42), rng)
    # 흰 기념비 (둥근 큰 돌)
    m.box((-23.5, T + 0.04, 17.4), (2.6, 0.3, 2.0), C["conc"]); m.box((-23.5, T + 0.34, 17.4), (2.0, 0.3, 1.5), C["stone"])
    for k, (r, y) in enumerate(((0.62, 0.64), (0.7, 1.4), (0.66, 2.2), (0.5, 2.9), (0.25, 3.35))):
        m.cyl((-23.5, 17.4), r, [0.7, 0.66, 0.5, 0.25, 0.02][k], T + y, T + y + [0.76, 0.8, 0.7, 0.45, 0.2][k], hexcol("#efede6"), seg=10)
    statue(m, -6.4, 18.6, T, rng); statue(m, 9.5, 17.6, T + 0.04, rng)
    for k, x in enumerate((2.6, 5.0, 7.4)): flagpole(m, x, 16.8, T + 0.04, 10.5 if k == 1 else 9.5, [0, 1, 0][k])
    m.cyl((-33.7, 16.2), 0.09, 0.08, T, T + 4.6, hexcol("#3a4043"), seg=6)                                  # 시계 기둥
    m.cyl((-33.7, 16.2), 0.5, 0.5, T + 4.6, T + 4.72, hexcol("#3a4043"), seg=16)
    cf = arc_pts(-33.7, T + 5.15, 0.42, 0, 2 * math.pi, 16)
    for s in (-1, 1):
        for k in range(16):
            m.tri(V(-33.7, T + 5.15, 16.2 + s * 0.08), V(cf[k][0], cf[k][1], 16.2 + s * 0.08), V(cf[k + 1][0], cf[k + 1][1], 16.2 + s * 0.08), C["white"])
    m.box((-33.7, T + 4.7, 16.2), (0.95, 0.9, 0.14), hexcol("#3a4043"))
    for x in (-40.0, -24.0, -13.0, 17.0, 33.0, 44.0): lamp(m, x, ZD + 0.4, T)
    # 서쪽 앞 그물망(타격 연습장)
    x0, x1, z0, z1, hh = -40.3, -32.3, ZE + 0.4, ZE + 6.6, 4.2
    ground_quad(m, x0, x1, z0, z1, 0.04, lambda x, z, s: tone(C["turf"], s, 0.04), west=False)
    for x in np.linspace(x0, x1, 5):
        for z in (z0, z1): m.cyl((x, z), 0.07, 0.07, 0, hh, C["net"], seg=6, cap=False)
    for z in np.linspace(z0, z1, 3):
        for x in (x0, x1): m.cyl((x, z), 0.07, 0.07, 0, hh, C["net"], seg=6, cap=False)
    for a, b in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))):
        m.beam(V(a[0], hh, a[1]), V(b[0], hh, b[1]), 0.1, 0.1, C["net"])
    nc = dark(C["net"], 1.15)
    for (a, b) in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for t in np.arange(0.4, L, 0.45):
            p = (a[0] + d[0] * t, a[1] + d[1] * t)
            m.quad(V(p[0] - d[0] * 0.015, 0, p[1] - d[1] * 0.015), V(p[0] + d[0] * 0.015, 0, p[1] + d[1] * 0.015),
                   V(p[0] + d[0] * 0.015, hh, p[1] + d[1] * 0.015), V(p[0] - d[0] * 0.015, hh, p[1] - d[1] * 0.015), nc)
        for y in np.arange(0.45, hh, 0.45):
            m.quad(V(a[0], y - 0.015, a[1]), V(b[0], y - 0.015, b[1]), V(b[0], y + 0.015, b[1]), V(a[0], y + 0.015, a[1]), nc)


# ── 운동장과 둘레 나무 (지도 좌표에서 옮겨 옴) ─────────────────────────────────
# 모래 운동장 가장자리 (지도 x, z) — 위성 사진을 OSM 에 맞춰 3.5 m 옮긴 뒤 따라 그렸어요.
PLAY_W = [(8.0, 34.3), (4.05, 37.4), (2.5, 50.1), (-1.5, 61.1), (-5.4, 69.8), (-11.8, 80.9), (-14.9, 87.2),
          (-27.6, 87.5), (-44.2, 80.5), (-62.5, 66.0), (-63.0, 61.5), (-60.0, 52.0), (-56.5, 41.5),
          (-52.5, 31.0), (-50.5, 22.0)]


def earclip(poly):
    """단순 다각형을 귀 자르기로 삼각형 번호 목록으로 나눠요."""
    P = [np.asarray(p, float) for p in poly]; idx = list(range(len(P))); out = []
    area = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    sgn = 1 if area > 0 else -1
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            if cross(P[i0], P[i1], P[i2]) * sgn <= 1e-12: continue
            if any(cross(P[i0], P[i1], P[j]) * sgn > 0 and cross(P[i1], P[i2], P[j]) * sgn > 0 and cross(P[i2], P[i0], P[j]) * sgn > 0
                   for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); break
        else:
            idx.pop(0)                                   # 겹친 점(넓이 0) 은 버려요
    if len(idx) == 3: out.append(tuple(idx))
    return out


def sand_poly():
    """운동장 모래 범위 (건물 좌표). 북쪽은 스탠드 앞 선, 서북쪽은 그물망 둘레를 돌아가요."""
    z = ZP + 0.5
    w = [to_local(*p) for p in PLAY_W]
    return [(ST_E[1] - 0.5, z)] + w[:1] + w[1:] + [(-40.7, ZE + 7.0), (-31.9, ZE + 7.0), (-31.9, z)]


def sand_col(x, z):
    """모래 색: 넓게 번지는 얼룩 + 스탠드 앞과 가운데가 조금 더 밟혀 진한 색."""
    t = 0.15 + 0.55 * _soft(x, z, 0.8) + 0.25 * _soft(x * 3.1 + 40, z * 3.1, 1.0) * 0.5
    return mix(C["sand"], C["sand2"], t)


def playground(m, rng):
    poly = [np.array(p, float) for p in sand_poly()]
    xs, zs = [p[0] for p in poly], [p[1] for p in poly]
    st = 1.5
    for gx in np.arange(math.floor(min(xs) / st) * st, max(xs), st):
        for gz in np.arange(math.floor(min(zs) / st) * st, max(zs), st):
            cell = poly
            for f in (lambda q: q[0] - gx, lambda q: gx + st - q[0], lambda q: q[1] - gz, lambda q: gz + st - q[1]):
                cell = clip_lin(cell, f)
                if not cell: break
            if not cell: continue
            for a, b, c in earclip(cell):                     # 꼭짓점마다 색을 줘서 칸 무늬 없이 부드럽게
                n0 = len(m.p)
                for q in (cell[a], cell[b], cell[c]):
                    m.p.append(V(q[0], 0.03, q[1])); m.c.append(sand_col(q[0], q[1]))
                m.i += [n0, n0 + 1, n0 + 2]
    # 둘레 나무: 운동장 서쪽 담장 안, 건물 뒤, 동쪽 비탈
    for wx, wz in ((-55.5, 36.0), (-59.0, 45.5), (-62.0, 54.0)):
        lx, lz = to_local(wx + rng.uniform(-0.5, 0.5), wz)
        leafy_tree(m, lx, lz, 0.0, rng.uniform(7.5, 9.5), rng, "leaf")
    for x, z in ((-40.0, -10.5), (-31.0, -11.8), (-22.5, -10.4), (-14.0, -12.0)):
        leafy_tree(m, x, z, 0.0, rng.uniform(8.0, 10.5), rng, "leaf")
    for x in (25.5, 30.5, 36.0, 41.0, 46.5):
        cloud_pine(m, x, ZE + 2.6 + rng.uniform(-0.6, 0.6), TER * 0.35, rng.uniform(5.0, 6.5), rng, props=False)


def presplit(m, lmax=2.1):
    """긴 삼각형을 가장 긴 변의 가운데에서 둘로 나누기를 되풀이해요 (긴 돌띠·물받이가 그늘 굽기 때
    네 조각씩 잘게 쪼개져 파일이 커지지 않도록, 미리 길이 방향으로만 나눠 둬요)."""
    T = np.array(m.p, float)[np.array(m.i).reshape(-1, 3)]
    Cc = np.array(m.c, float)[np.array(m.i).reshape(-1, 3)]
    for _ in range(40):
        e = np.stack([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1),
                      np.linalg.norm(T[:, 0] - T[:, 2], axis=1)], 1)
        k = e.argmax(1); big = e.max(1) > lmax
        if not big.any(): break
        Tb, Cb, kb = T[big], Cc[big], k[big]
        r = np.stack([kb, (kb + 1) % 3, (kb + 2) % 3], 1)                    # 가장 긴 변을 (0, 1) 로
        A = Tb[np.arange(len(Tb))[:, None], r]; Ac = Cb[np.arange(len(Cb))[:, None], r]
        mid = (A[:, 0] + A[:, 1]) / 2; cm = (Ac[:, 0] + Ac[:, 1]) / 2
        N1 = np.stack([A[:, 0], mid, A[:, 2]], 1); N2 = np.stack([mid, A[:, 1], A[:, 2]], 1)
        C1 = np.stack([Ac[:, 0], cm, Ac[:, 2]], 1); C2 = np.stack([cm, Ac[:, 1], Ac[:, 2]], 1)
        T = np.concatenate([T[~big], N1, N2]); Cc = np.concatenate([Cc[~big], C1, C2])
    m.p = list(T.reshape(-1, 3)); m.c = [list(c) for c in Cc.reshape(-1, 3)]; m.i = list(range(len(m.p)))
    return m


def build():
    m = GMesh(); rng = np.random.default_rng(1924)
    building(m); terrace(m, rng); garden(m, rng); playground(m, rng)
    # 건물 좌표 → 지도 좌표 (x = 동, z = 남)
    P = np.array(m.p, float)
    x = O[0] + P[:, 0] * U[0] + P[:, 2] * N[0]; z = O[1] + P[:, 0] * U[1] + P[:, 2] * N[1]
    m.p = [np.array([a, b, c]) for a, b, c in zip(x, P[:, 1], z)]
    return presplit(m)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "changyeong-school", "changyeong-school.glb")
    m = build()
    print("tris", len(m.i) // 3)
    save_small(m, out, "changyeong-school")
