"""인천국제공항 제1여객터미널(지도에 서는 모형)을 코드로 만듭니다. (AI 생성 아님)

자료
- 바닥 모양: OpenStreetMap 의 제1여객터미널 외곽선(relation 3917466)과 교통센터 외곽선(way 234428610)을
  이 랜드마크 중심(world.js center) 기준 미터(동, 북)로 바꿔 썼습니다. (© OpenStreetMap contributors, ODbL)
  본관 안쪽·바깥쪽 외곽선은 한 점 O(아래 O)를 중심으로 하는 동심원에 잘 맞습니다(안쪽 반지름 약 414 m, 바깥쪽 약 575 m).
- 겉모습: 항공사진·위성사진, 출국장 도로 사진, 계류장 쪽 사진을 보고 잡았습니다.
  · 본관: 부채꼴로 휜 큰 건물. 은빛 스테인리스 지붕이 12칸으로 나뉘고 칸마다 볼록하게 부풀어, 비행기 쪽에서 보면
    지붕 끝이 아치를 줄지어 세운 모양이에요. 칸 사이에는 유리 천창 줄이 있어요. 옆(끝) 벽은 아치 모양 유리벽이에요.
  · 정면(도로 쪽): 큰 유리벽. 지붕이 3층 출국장 도로 위로 길게 나오고, 하얀 나무 모양 기둥이 처마를 받쳐요.
    기둥 사이에는 초록 유리 차양이 있어요.
  · 탑승 구역(콘코스): 본관 바깥을 따라 휘어진 낮은 건물과, 비행기 쪽으로 뻗은 두 갈래 탑승동. 청록 지붕은
    한옥(절) 지붕처럼 가운데가 살짝 처지고 처마가 들린 곡선이에요. 지붕 위로 하얀 돛대(마스트)가 줄지어 솟고
    돛대 꼭대기에서 케이블이 내려와 지붕을 매달아요(설계: Fentress, 구조: 케이블로 매단 '탑 지붕').
  · 교통센터(Farrells): 꼭대기에서 곧게 내려오는 끝이 뾰족한 가오리 모양 껍질 지붕(터미널 쪽 격자 유리 + 꼬리 쪽 은빛),
    아치 유리 정면, 꼭대기의 잎 모양 에어포일, 양쪽 유리 관 통로, 옆의 렌즈 모양 격자 유리 지붕. (위성사진·설계사 사진 참고)
  · 탑승교(회전 기둥 + 움직이는 통로)와 대한항공·아시아나 등 비행기.
- 높이·기둥 간격·창살 간격 같은 세부 치수는 사진을 보고 어림한 값입니다.
좌표: x = 동, y = 위, z = 남(= -북). 단위 m.
사용: python tools/make_icn_terminal.py assets/icn-terminal/icn-terminal.glb
"""
import json, sys
import numpy as np
from shapely.geometry import Point, Polygon
from glbkit import Mesh, hexcol

m = Mesh()
rng = np.random.default_rng(20261210)

# ── 색 ─────────────────────────────────────────────────────────────
ROOF_LO, ROOF_HI = hexcol("#8f9daa"), hexcol("#afbac3")                             # 스테인리스 지붕: 골 쪽(어둡게) ↔ 볼록한 등(밝게)
SEAM_GL = hexcol("#4f7083")                                                             # 칸 사이 골의 유리 천창(어둡게)
SOFFIT, FASCIA = hexcol("#d3d9de"), hexcol("#c5ced5")
GLASS, GLASS2, GLASS_D = hexcol("#7cb9cd"), hexcol("#6eaec4"), hexcol("#5b98b0")
MULL, SPAND = hexcol("#eef2f4"), hexcol("#8c969d")
TEAL, TEAL2, TEAL_E = hexcol("#88b4a6"), hexcol("#84b0a3"), hexcol("#e4ebe9")           # 콘코스 지붕(회색빛 청록), 처마
SPINE = hexcol("#b5cdc6")                                                               # 콘코스 등줄기 천창(밝은 띠)
MAST, CABLE = hexcol("#f4f6f7"), hexcol("#cfd5d9")
CANOPY = hexcol("#8fc4b4")
ASPH, CURB, DECK, LANE, PARA = hexcol("#5e646a"), hexcol("#c9cdd0"), hexcol("#b9bfc3"), hexcol("#f1f1e8"), hexcol("#eef0f1")
PIERC = hexcol("#c6cacc")
TC_LO, TC_HI, TC_GL, TC_EYE, TC_EYEF = hexcol("#9299a0"), hexcol("#aab1b7"), hexcol("#78b4c8"), hexcol("#6d9db2"), hexcol("#c9d6dc")
GATEM = hexcol("#d5dadd")
BRIDGE, BRIDGE2, ROT = hexcol("#d9dee1"), hexcol("#b7bfc4"), hexcol("#c9d0d4")
DARK = hexcol("#2b333a")

# ── 좌표 도우미 ────────────────────────────────────────────────────
O = np.array([165.0, -425.0])                  # 본관 곡선의 중심(동, 북). OSM 외곽선에 원을 맞춰 구했어요.

def P(e, n, y):
    return np.array([float(e), float(y), -float(n)])

def EN(r, th):
    t = np.radians(th); return O + r * np.array([np.cos(t), np.sin(t)])

def pol(r, th, y):
    e, n = EN(r, th); return P(e, n, y)

SEGMAX = 12.8

def rod(a, b, r0, col, n=4, r1=None):
    """a→b 를 잇는 가는 각기둥(뚜껑 없음). 케이블·돛대·기둥에 씁니다."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; d = d / np.linalg.norm(d)
    up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d); r1 = r0 if r1 is None else r1
    ang = np.linspace(0, 2 * np.pi, n + 1)[:-1] + np.pi / n
    L = np.linalg.norm(b - a); ns = max(1, int(np.ceil(L / SEGMAX)))          # 긴 막대는 미리 마디를 나눠요(그늘 굽기가 4배로 쪼개지 않게)
    rings = [[a + (b - a) * f + (s * np.cos(t) + u * np.sin(t)) * (r0 + (r1 - r0) * f) for t in ang] for f in np.linspace(0, 1, ns + 1)]
    for A, B in zip(rings[:-1], rings[1:]):
        for j in range(n):
            m.quad(A[j], A[(j + 1) % n], B[(j + 1) % n], B[j], col)

def cable(a, b, w, col):
    """가는 케이블: 십자로 엇갈린 얇은 띠 두 장. 위에서도 옆에서도 선으로 보여요."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d / L
    s = np.cross(d, [0, 1.0, 0]); s = s / max(np.linalg.norm(s), 1e-9); u = np.cross(s, d)
    ns = max(1, int(np.ceil(L / SEGMAX))); f = np.linspace(0, 1, ns + 1)
    for f0, f1 in zip(f[:-1], f[1:]):
        p0, p1 = a + (b - a) * f0, a + (b - a) * f1
        for o in (s * w / 2, u * w / 2):
            m.quad(p0 - o, p1 - o, p1 + o, p0 + o, col)

def strip(a, b, c, d, col):
    m.quad(a, b, c, d, col)

# ════════════════════════════════════════════════════════════════════
# 1) 본관: 부채꼴 은빛 지붕
# ════════════════════════════════════════════════════════════════════
TH_A, TH_B, NBAY = 82.7, 166.0, 12             # 본관 양 끝(도). OSM 외곽선의 꺾인 자리
BAYW = (TH_B - TH_A) / NBAY
R_EAVE, R_FAC, R_BACK = 405.0, 424.0, 510.0     # 도로 쪽 처마, 정면 유리벽, 콘코스와 만나는 곳
BULGE = 8.5                                     # 칸마다 볼록하게 부푼 높이(골 → 등)

def arch(u):
    """반지름 방향(도로 → 비행기 쪽) 골(칸 사이) 높이: 처마 19.8 m → 꼭대기 27.5 m → 뒤 23 m."""
    u = float(np.clip(u, -0.05, 1.0))
    if u <= 0.55: return 27.5 - 7.7 * ((u - 0.55) / 0.55) ** 2
    return 27.5 - 4.5 * ((u - 0.55) / 0.45) ** 2

def bay_s(th):
    q = (th - TH_A) / BAYW
    if q <= 0 or q >= NBAY: return 0.0
    return q - np.floor(q)

def prof(s):
    """칸 단면: 통 모양(배럴 볼트)으로 꽉 차게 부풀어요."""
    return float(np.sin(np.pi * np.clip(s, 0, 1)) ** 0.6)

def swell(u):
    u = float(np.clip(u, 0, 1)); w = 0.7 + 0.3 * np.sin(np.pi * u)
    if u > 0.86: w *= 1 - 0.25 * ((u - 0.86) / 0.14) ** 2                  # 비행기 쪽 끝은 둥글게 말려 내려가 아치로 끝나요
    return w

def hall_h(r, th):
    u = (r - R_EAVE) / (R_BACK - R_EAVE); pf = prof(bay_s(th))
    if u < 0.12: pf = max(pf, 0.32 * (1 - max(u, 0) / 0.12))                 # 처마 끝 골은 얕게: 아래로 뾰족한 쐐기가 안 생기게
    h = arch(u) + BULGE * pf * swell(u) - 0.7 * max(0.0, 1 - pf / 0.2) * float(np.clip(u / 0.1, 0, 1))   # 골은 한 번 더 움푹(처마 끝에선 평평하게)
    if u < 0.03: h += 0.9 * (1 - max(u, 0) / 0.03)                          # 처마 끝이 살짝 들려요
    return h

def roof_col(s):
    f = prof(s) ** 1.5; return [ROOF_LO[i] * (1 - f) + ROOF_HI[i] * f for i in range(3)]

S_CUTS = [0, .025, .07, .14, .24, .36, .5, .64, .76, .86, .93, .975, 1.0]
R_ROOF = np.r_[R_EAVE, R_EAVE + 2.6, np.linspace(R_EAVE + 7.0, R_BACK, 15)]
for b in range(NBAY):
    ths = [TH_A + (b + s) * BAYW for s in S_CUTS]
    for i in range(len(ths) - 1):
        col = SEAM_GL if i in (0, len(ths) - 2) else roof_col((S_CUTS[i] + S_CUTS[i + 1]) / 2)   # 칸 사이 유리 천창
        for k in range(len(R_ROOF) - 1):
            r0, r1, t0, t1 = R_ROOF[k], R_ROOF[k + 1], ths[i], ths[i + 1]
            m.quad(pol(r0, t0, hall_h(r0, t0)), pol(r0, t1, hall_h(r0, t1)), pol(r1, t1, hall_h(r1, t1)), pol(r1, t0, hall_h(r1, t0)), col)
# 양 끝 지붕 내밈(3 m)과 얇은 처마
OVH = np.degrees(3.0 / 460)
for t0, t1 in ((TH_A - OVH, TH_A), (TH_B, TH_B + OVH)):
    for k in range(len(R_ROOF) - 1):
        r0, r1 = R_ROOF[k], R_ROOF[k + 1]
        m.quad(pol(r0, t0, hall_h(r0, TH_A)), pol(r0, t1, hall_h(r0, TH_A)), pol(r1, t1, hall_h(r1, TH_A)), pol(r1, t0, hall_h(r1, TH_A)), ROOF_LO)
    te = t0 if t0 < TH_A else t1
    for k in range(len(R_ROOF) - 1):                                      # 끝 처마 두께
        r0, r1 = R_ROOF[k], R_ROOF[k + 1]; h0, h1 = hall_h(r0, TH_A), hall_h(r1, TH_A)
        m.quad(pol(r0, te, h0), pol(r1, te, h1), pol(r1, te, h1 - 0.45), pol(r0, te, h0 - 0.45), FASCIA)
# 도로 쪽 처마: 칼날처럼 얇은 끝(앞면)과 아랫면
TH_ALL = []
for b in range(NBAY):
    TH_ALL += [TH_A + (b + s) * BAYW for s in S_CUTS[:-1]]
TH_ALL = [TH_A - OVH] + TH_ALL + [TH_B, TH_B + OVH]
for t0, t1 in zip(TH_ALL[:-1], TH_ALL[1:]):
    h0, h1 = hall_h(R_EAVE, t0), hall_h(R_EAVE, t1)
    m.quad(pol(R_EAVE, t0, h0), pol(R_EAVE, t1, h1), pol(R_EAVE, t1, h1 - 0.4), pol(R_EAVE, t0, h0 - 0.4), FASCIA)
    for ra, rb in ((R_EAVE, R_EAVE + 6.5), (R_EAVE + 6.5, R_EAVE + 12.5), (R_EAVE + 12.5, R_FAC)):
        def sy(r, t):                                                         # 처마 밑면: 골에서 아래로 처진 쐐기가 생기지 않게 골을 메워 처마 높이에 맞춰요
            u = (r - R_EAVE) / (R_BACK - R_EAVE); pf = max(prof(bay_s(t)), prof(0.025))
            h = arch(u) + BULGE * pf * swell(u) + (0.9 * (1 - max(u, 0) / 0.03) if u < 0.03 else 0.0)
            return min(h - (0.4 if r == R_EAVE else 0.9), hall_h(r, t) - 0.05)        # 지붕 면 위로는 절대 안 올라가요
        m.quad(pol(ra, t0, sy(ra, t0)), pol(ra, t1, sy(ra, t1)), pol(rb, t1, sy(rb, t1)), pol(rb, t0, sy(rb, t0)), SOFFIT)

# ── 본관 유리벽 (도로 쪽 정면: 위가 도로 쪽으로 살짝 기울어요) ───────────
LEVELS = [0.3, 9.0, 10.5, 15.0, 19.5]               # 본관 정면: 1층(도착, 고가도로에 가려요) · 3층 바닥 띠 · 출국장 높은 유리
LEVELS_C = [0.3, 9.4, 10.6]                           # 콘코스: 아래층 유리 · 층 띠 · 위층 유리
def facade_cells(pts_fn, n_cols, top_fn, out_fn, lean=0.0, levels=LEVELS, transoms=True, mull_every=1):
    """pts_fn(j) → (E, N) 벽 아래 선의 점 j(0..n_cols), top_fn(j) → 벽 위 높이, out_fn(j) → 바깥 방향 단위벡터.
    층마다 유리, 층 사이 띠, 창살(세로)과 가로대를 만듭니다."""
    band = levels[2] if len(levels) == 3 else 9.0
    def W(j, y):
        e, n = pts_fn(j); o = out_fn(j); f = lean * y / 30.0
        return P(e + o[0] * f, n + o[1] * f, y)
    for j in range(n_cols):
        top0, top1 = top_fn(j), top_fn(j + 1)
        lv = [y for y in levels if y < min(top0, top1) - 1.2]
        for a, b in zip(lv, lv[1:] + [None]):
            ya0 = ya1 = a
            yb0, yb1 = (b, b) if b is not None else (top0, top1)
            col = SPAND if a in (9.0, 9.4) else (GLASS if (j + int(a)) % 3 else GLASS2)
            m.quad(W(j, ya0), W(j + 1, ya1), W(j + 1, yb1), W(j, yb0), col)
        if not transoms: continue
        for y in lv[1:]:                                              # 가로대
            if y == band: continue
            o0, o1 = np.array(out_fn(j)) * 0.18, np.array(out_fn(j + 1)) * 0.18
            a0, a1 = W(j, y) + P(o0[0], o0[1], 0), W(j + 1, y) + P(o1[0], o1[1], 0)
            m.quad(a0, a1, a1 + [0, 0.32, 0], a0 + [0, 0.32, 0], MULL)
    for j in range(0, n_cols + 1, mull_every):                       # 세로 창살
        top = top_fn(j); e, n = pts_fn(j); o = np.array(out_fn(j))
        jn = min(j + 1, n_cols); jp = max(j - 1, 0); e2, n2 = pts_fn(jn); e1, n1 = pts_fn(jp)
        tng = np.array([e2 - e1, n2 - n1]); tng /= max(np.linalg.norm(tng), 1e-6)
        ys = [0.3] + [y for y in levels[1:] if y < top - 1.2 and y != band] + [top]
        if top > 14.5 and len(ys) == 3: ys = [ys[0], ys[1], (ys[1] + top) / 2, top]
        for ya, yb in zip(ys[:-1], ys[1:]):
            def Q(y, side):
                f = lean * y / 30.0; c = np.array([e, n]) + o * (f + 0.22) + tng * side * 0.28
                return P(c[0], c[1], y)
            m.quad(Q(ya, -1), Q(ya, 1), Q(yb, 1), Q(yb, -1), MULL)

N_FCOL = NBAY * 6
def fth(j): return TH_A + (TH_B - TH_A) * j / N_FCOL
facade_cells(lambda j: EN(R_FAC, fth(j)), N_FCOL, lambda j: hall_h(R_FAC, fth(j)) - 1.0,
             lambda j: -np.array([np.cos(np.radians(fth(j))), np.sin(np.radians(fth(j)))]), lean=2.2)
# 양 끝 아치 유리벽 (사진: 'Terminal 1' 글자가 붙은 끝면)
for te, sg in ((TH_A, -1), (TH_B, 1)):
    rs = np.linspace(R_FAC, R_BACK - 1.0, 12)
    tv = np.array([-np.sin(np.radians(te)), np.cos(np.radians(te))]) * sg
    facade_cells(lambda j, rs=rs, te=te: EN(rs[j], te), len(rs) - 1, lambda j, rs=rs, te=te: hall_h(rs[j], TH_A) - 0.9,
                 lambda j, tv=tv: tv)
# 비행기 쪽 높은 창(콘코스 지붕 위로 드러난 본관 뒷면: 칸마다 아치 모양)
for t0, t1 in zip(TH_ALL[1:-2], TH_ALL[2:-1]):
    r = R_BACK - 0.6
    m.quad(pol(r, t0, 20.9), pol(r, t1, 20.9), pol(r, t1, hall_h(r, t1) - 0.3), pol(r, t0, hall_h(r, t0) - 0.3), GLASS_D)
for b in range(NBAY + 1):
    t = TH_A + b * BAYW; r = R_BACK - 0.3
    rod(pol(r, t, 20.9), pol(r, t, hall_h(r, t)), 0.45, MULL, n=4)
    for s in (0.25, 0.5, 0.75):
        if b < NBAY:
            t2 = TH_A + (b + s) * BAYW; rod(pol(r, t2, 20.9), pol(r, t2, hall_h(r, t2) - 0.2), 0.22, MULL, n=3)

# ════════════════════════════════════════════════════════════════════
# 2) 3층 출국장 고가도로, 도로 쪽 나무 기둥과 유리 차양
# ════════════════════════════════════════════════════════════════════
R_RD0, R_RD1, R_WALK = 371.0, 404.0, R_FAC - 0.3
D_TOP = 9.8
TH_RAMP0, TH_RAMP1 = 63.0, 185.0
def deck_y(th):
    a = np.clip((th - TH_RAMP0) / (TH_A - 2 - TH_RAMP0), 0, 1); b = np.clip((TH_RAMP1 - th) / (TH_RAMP1 - (TH_B + 2)), 0, 1)
    f = min(a, b); return D_TOP * f * f * (3 - 2 * f) - 0.25 * (1 - f)
dths = np.arange(TH_RAMP0, TH_RAMP1 + 0.01, 1.1)
RD_SPLIT = [R_RD0, R_RD0 + 11.0, R_RD0 + 22.0, R_RD1]                       # 넓은 면은 나눠 둬요(그늘 굽기가 더 잘게 쪼개지 않게)
for t0, t1 in zip(dths[:-1], dths[1:]):
    y0, y1 = deck_y(t0), deck_y(t1)
    on_hall = TH_A <= (t0 + t1) / 2 <= TH_B
    rin = R_WALK if on_hall else R_RD1 + 1.2
    for ra, rb in zip(RD_SPLIT[:-1], RD_SPLIT[1:]):
        m.quad(pol(ra, t0, y0), pol(ra, t1, y1), pol(rb, t1, y1), pol(rb, t0, y0), ASPH)
    for ra, rb in ((R_RD1, (R_RD1 + rin) / 2), ((R_RD1 + rin) / 2, rin)):
        m.quad(pol(ra, t0, y0 + 0.18), pol(ra, t1, y1 + 0.18), pol(rb, t1, y1 + 0.18), pol(rb, t0, y0 + 0.18), CURB)
    for r in ((R_RD0,) if on_hall else (R_RD0, rin)):                         # 옆면(두께)
        m.quad(pol(r, t0, y0 - 1.6), pol(r, t1, y1 - 1.6), pol(r, t1, y1 + 0.2), pol(r, t0, y0 + 0.2), DECK)
    m.quad(pol(R_RD0, t0, y0), pol(R_RD0, t1, y1), pol(R_RD0, t1, y1 + 1.1), pol(R_RD0, t0, y0 + 1.1), PARA)        # 난간
    for rl in (387.5,):                                                       # 차선 점선
        tm = t0 + 0.25 * (t1 - t0); tn = t0 + 0.62 * (t1 - t0)
        ym, yn = y0 + (y1 - y0) * 0.25, y0 + (y1 - y0) * 0.62
        m.quad(pol(rl - 0.18, tm, ym + 0.04), pol(rl - 0.18, tn, yn + 0.04), pol(rl + 0.18, tn, yn + 0.04), pol(rl + 0.18, tm, ym + 0.04), LANE)
for t in (dths[np.argmin(np.abs(dths - TH_A))], dths[np.argmin(np.abs(dths - TH_B))]):   # 보도 끝 마구리
    y = deck_y(t)
    m.quad(pol(R_RD1 + 1.2, t, y - 1.6), pol(R_WALK, t, y - 1.6), pol(R_WALK, t, y + 0.18), pol(R_RD1 + 1.2, t, y + 0.18), DECK)
for t in np.arange(TH_RAMP0 + 3.0, TH_RAMP1 - 2.0, 5.4):                       # 교각
    y = deck_y(t) - 1.6
    if y < 1.5: continue
    for r in (377.0, 398.0):
        rod(pol(r, t, 0), pol(r, t, y), 0.9, PIERC, n=6)
    rod(pol(374.0, t, y - 0.7), pol(401.0, t, y - 0.7), 1.0, PIERC, n=4)

# 나무 모양 기둥(처마 받침)과 유리 차양 — 칸 경계와 칸 가운데마다
R_COL = 413.0
col_ths = [TH_A + (b + s) * BAYW for b in range(NBAY) for s in (0.0, 0.5)] + [TH_B]
for t in col_ths:
    base = pol(R_COL, t, D_TOP + 0.2); knee = pol(R_COL, t, 15.2)
    rod(base, knee, 0.62, MAST, n=6, r1=0.5)
    dt = np.degrees(5.5 / R_COL)
    for rr, tt in ((R_EAVE + 2.5, t - dt), (R_EAVE + 2.5, t + dt), (R_FAC - 3.0, t - dt), (R_FAC - 3.0, t + dt)):
        rod(knee, pol(rr, tt, hall_h(rr, tt) - 0.6), 0.28, MAST, n=4)
    rod(pol(R_COL, t, 15.2), pol(R_EAVE + 0.5, t, hall_h(R_EAVE + 0.5, t) - 0.4), 0.1, MAST, n=3)       # 처마 끝을 잡는 가는 인장재
# 차양: 기둥 사이를 끊김 없이 잇는 초록 유리 곡면(도로 쪽 끝이 위로 들려요), 하얀 갈빗대와 테두리
CAN_R = [396.5, 400.6, 405.2, 409.6, 413.6]
CAN_Y = [16.6, 15.3, 14.7, 14.8, 15.1]
can_ths = np.linspace(TH_A + 0.1, TH_B - 0.1, NBAY * 4 + 1)
for t0, t1 in zip(can_ths[:-1], can_ths[1:]):
    for a in range(len(CAN_R) - 1):
        m.quad(pol(CAN_R[a], t0, CAN_Y[a]), pol(CAN_R[a], t1, CAN_Y[a]), pol(CAN_R[a + 1], t1, CAN_Y[a + 1]), pol(CAN_R[a + 1], t0, CAN_Y[a + 1]), CANOPY)
    for rr, yy in ((CAN_R[0], CAN_Y[0]), (CAN_R[-1], CAN_Y[-1])):           # 앞뒤 테두리(하얀 보)
        m.quad(pol(rr, t0, yy - 0.45), pol(rr, t1, yy - 0.45), pol(rr, t1, yy + 0.05), pol(rr, t0, yy + 0.05), MULL)
for t in col_ths:                                                              # 갈빗대(아래로 내린 하얀 틀)
    t = float(np.clip(t, TH_A + 0.1, TH_B - 0.1))
    for a in range(len(CAN_R) - 1):
        m.quad(pol(CAN_R[a], t, CAN_Y[a] - 0.05), pol(CAN_R[a + 1], t, CAN_Y[a + 1] - 0.05), pol(CAN_R[a + 1], t, CAN_Y[a + 1] - 0.5), pol(CAN_R[a], t, CAN_Y[a] - 0.5), MULL)
for t in col_ths:                                                              # 도로 쪽 가는 기둥
    t = float(np.clip(t, TH_A + 0.1, TH_B - 0.1))
    rod(pol(401.0, t, D_TOP + 0.2), pol(401.0, t, 15.2), 0.28, MAST, n=4)

# ════════════════════════════════════════════════════════════════════
# 3) 콘코스(탑승 구역): 휘어진 띠 건물 + 두 갈래 탑승동, 마스트와 케이블
# ════════════════════════════════════════════════════════════════════
ROOF0, ROOF_DIP, INSET = 19.5, -1.0, 3.5                 # 지붕은 납작하고 가운데가 살짝 볼록
GATES = []                                     # (facade 점(동, 북), 바깥 방향)

def wing(C, Nv, Wv, roof0, cap_start=False, cap_end=True, inner_skip=None, spine=False, side_gl=(True, True)):
    """C: (n,2) 가운데 선, Nv: (n,2) 왼쪽(k=+1) 방향, Wv: (n,) 처마까지 반폭. 지붕 단면은 가운데가 처진 곡선."""
    n = len(C); KS = np.array([-1, -.72, -.42, -.14, .14, .42, .72, 1.0])
    def R(i, k, dy=0.0):
        p = C[i] + Nv[i] * k * Wv[i]; return P(p[0], p[1], roof0 + ROOF_DIP * k * k + dy)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for i in range(n - 1):
        modc = TEAL if int(seg[i] // 36) % 2 == 0 else TEAL2
        for a in range(len(KS) - 1):
            k0, k1 = KS[a], KS[a + 1]
            col = modc
            m.quad(R(i, k0), R(i + 1, k0), R(i + 1, k1), R(i, k1), col)
        if spine:                                                             # 등줄기 천창: 가운데 칸 폭의 60% 쯤, 살짝 솟은 띠
            m.quad(R(i, -.084, 0.3), R(i + 1, -.084, 0.3), R(i + 1, .084, 0.3), R(i, .084, 0.3), SPINE)
            for k in (-.084, .084):
                m.quad(R(i, k), R(i + 1, k), R(i + 1, k, 0.3), R(i, k, 0.3), SPINE)
        for k in (-1.0, 1.0):                                                 # 처마 두께(하얀 띠)
            m.quad(R(i, k), R(i + 1, k), R(i + 1, k, -1.25), R(i, k, -1.25), TEAL_E)
    # 양옆 유리벽 (비행기 쪽은 위가 바깥으로 기울어요)
    for sg in (-1, 1):
        if not side_gl[(sg + 1) // 2]: continue
        idx = [i for i in range(n) if not (inner_skip and sg == -1 and inner_skip(i))]
        runs, cur = [], []
        for i in idx:
            if cur and i != cur[-1] + 1: runs.append(cur); cur = []
            cur.append(i)
        if cur: runs.append(cur)
        for run in runs:
            if len(run) < 2: continue
            def pf(j, run=run, sg=sg):
                i = run[j]; p = C[i] + Nv[i] * sg * (Wv[i] - INSET); return (p[0], p[1])
            def tf(j, run=run, sg=sg):
                i = run[j]; k = sg * (Wv[i] - INSET) / Wv[i]; return roof0 + ROOF_DIP * k * k - 0.9
            facade_cells(pf, len(run) - 1, tf, lambda j, run=run, sg=sg: Nv[run[j]] * sg, lean=1.6, levels=LEVELS_C, transoms=False, mull_every=2)
    # 둥근 끝
    for flag, i0, tdir in ((cap_start, 0, -1), (cap_end, n - 1, 1)):
        if not flag: continue
        c = C[i0]; T = (C[min(i0 + 1, n - 1)] - C[max(i0 - 1, 0)]); T = T / np.linalg.norm(T) * tdir; Nn = Nv[i0]; Wc = Wv[i0]
        phis = np.radians(np.linspace(-90, 90, 13)); rhos = np.array([0.0, .36, .66, .88, 1.0])
        def CP(rho, ph, dy=0.0):
            v = T * np.cos(ph) + Nn * np.sin(ph); p = c + v * rho * Wc; return P(p[0], p[1], roof0 + ROOF_DIP * rho * rho + dy)
        for a in range(len(phis) - 1):
            for b in range(len(rhos) - 1):
                if b == 0: m.tri(CP(0, 0), CP(rhos[1], phis[a]), CP(rhos[1], phis[a + 1]), TEAL)
                else: m.quad(CP(rhos[b], phis[a]), CP(rhos[b + 1], phis[a]), CP(rhos[b + 1], phis[a + 1]), CP(rhos[b], phis[a + 1]), TEAL)
            m.quad(CP(1, phis[a]), CP(1, phis[a + 1]), CP(1, phis[a + 1], -1.25), CP(1, phis[a], -1.25), TEAL_E)
        rf = (Wc - INSET) / Wc
        def cpf(j):
            v = T * np.cos(phis[j]) + Nn * np.sin(phis[j]); p = c + v * rf * Wc; return (p[0], p[1])
        facade_cells(cpf, len(phis) - 1, lambda j: roof0 + ROOF_DIP * rf * rf - 0.9,
                     lambda j: T * np.cos(phis[j]) + Nn * np.sin(phis[j]), lean=1.6, levels=LEVELS_C, transoms=False)
        for ph in np.radians([-45, 0, 45]):
            v = T * np.cos(ph) + Nn * np.sin(ph); p = c + v * (Wc - INSET + 1.0); GATES.append((p, v))
    return seg

def masts(C, Nv, Wv, roof0, seg, start, step):
    """지붕 가운데 줄의 작은 하얀 돛대(마스트)와 가로대, 지붕을 매다는 가는 케이블."""
    for s in np.arange(start, seg[-1] - 10, step):
        i = int(np.searchsorted(seg, s)); i = min(max(i, 1), len(C) - 2)
        T = C[i + 1] - C[i - 1]; T /= np.linalg.norm(T); Nn = Nv[i]; c = C[i]; W = Wv[i]
        def at(u, k, y): p = c + T * u + Nn * k * W; return P(p[0], p[1], y)
        def ry(k): return roof0 + ROOF_DIP * k * k + 0.3
        top = roof0 + 8.5; arm = top - 1.0
        rod(at(0, 0, ry(0) - 0.2), at(0, 0, top), 0.5, MAST, n=6, r1=0.3)
        rod(at(0, -0.22, arm), at(0, 0.22, arm), 0.2, MAST, n=4)
        for u in (-14.0, 14.0):                                               # 꼭대기 → 지붕 가운데 줄(앞뒤)
            cable(at(0, 0, top - 0.2), at(u, 0, ry(0)), 0.16, CABLE)
        for k in (-0.22, 0.22):                                               # 가로대 끝 → 처마 쪽
            cable(at(0, k, arm), at(0, k * 2.6, ry(k * 2.6)), 0.16, CABLE)

# ── 휘어진 콘코스 띠 ──
RC, WC = 541.5, 36.0
TH_C0, TH_C1 = 71.3, 180.3                    # 양 끝 둥근 머리 가운데(OSM 외곽선 끝에 맞춤)
ths_c = np.linspace(TH_C0, TH_C1, int((TH_C1 - TH_C0) * np.radians(1) * RC / 8.0) + 1)
Cc = np.array([EN(RC, t) for t in ths_c]); Nc = np.array([[np.cos(np.radians(t)), np.sin(np.radians(t))] for t in ths_c])
Wcv = np.full(len(Cc), WC)
in_hall = lambda i: TH_A + 0.3 < ths_c[i] < TH_B - 0.3
seg_c = wing(Cc, Nc, Wcv, ROOF0, cap_start=True, cap_end=True, inner_skip=in_hall, spine=True)
masts(Cc, Nc, Wcv, ROOF0, seg_c, 24.0, 48.0)
TH_PN, TH_PW = 106.4, 144.0                   # 두 탑승동이 붙는 자리(도)
for t in np.arange(76.0, 178.0, 7.6):
    if min(abs(t - TH_PN), abs(t - TH_PW)) < 8.6: continue
    GATES.append((EN(RC + WC - INSET + 1.0, t), np.array([np.cos(np.radians(t)), np.sin(np.radians(t))])))

# ── 두 갈래 탑승동 (OSM: 밑동은 반폭 약 26.5 m, 끝 쪽 머리는 약 32 m 로 넓어져요) ──
for A, Dv, L, s_head in (((-299.0, -88.0), (-0.800, 0.600), 338.0, 216.0), ((3.5, 122.0), (-0.275, 0.962), 348.0, 218.0)):
    A = np.array(A); Dv = np.array(Dv) / np.linalg.norm(Dv); Nl = np.array([-Dv[1], Dv[0]])
    s_c = L - 32.0
    ss = np.r_[np.arange(-5.0, s_c - 3, 8.0), s_c]
    Cp = np.array([A + Dv * s for s in ss]); Np = np.tile(Nl, (len(ss), 1))
    f = np.clip((ss - s_head + 4) / 8.0, 0, 1); Wp = 30.0 + 5.5 * f * f * (3 - 2 * f)
    seg_p = wing(Cp, Np, Wp, ROOF0 - 0.25, cap_start=False, cap_end=True, spine=True)
    masts(Cp, Np, Wp, ROOF0 - 0.25, seg_p, 30.0, 48.0)
    for s in np.arange(48.0, s_c - 12, 74.0):
        i = int(np.searchsorted(ss, s)); w = Wp[min(i, len(Wp) - 1)]
        for sg in (-1, 1):
            GATES.append((A + Dv * s + Nl * sg * (w - INSET + 1.0), Nl * sg))

# ════════════════════════════════════════════════════════════════════
# 4) 탑승교와 비행기
# ════════════════════════════════════════════════════════════════════
LIVERY = [  # (윗동체, 아랫배, 꼬리날개 [위→아래 띠], 엔진)
    ("#a6d6ef", "#c9d0d6", ["#5aa8dc", "#ffffff", "#5aa8dc"], "#e9edef"),          # 대한항공(하늘색)
    ("#a6d6ef", "#c9d0d6", ["#5aa8dc", "#ffffff", "#5aa8dc"], "#e9edef"),
    ("#f1f3f4", "#b9c1c7", ["#d63b3b", "#f2b33a", "#3d7fc4", "#7d8c99", "#d63b3b"], "#d9dee1"),  # 아시아나(색동 꼬리)
    ("#f3f4f5", "#c2c8cc", ["#203a68"], "#d9dee1"),
    ("#f3f4f5", "#c2c8cc", ["#c8323a"], "#d9dee1"),
]

def plane(nose, fwd, L, liv):
    """nose: 코 위치(동, 북), fwd: 코가 향한 방향(단위). 길이 L m 의 큰 여객기."""
    top_c, bel_c, fin_cs, eng_c = hexcol(liv[0]), hexcol(liv[1]), [hexcol(c) for c in liv[2]], hexcol(liv[3])
    lf = np.array([-fwd[1], fwd[0]]); R0 = 0.046 * L; yc = R0 + 2.0
    def Q(u, v, y): p = nose + fwd * u + lf * v; return P(p[0], p[1], y)
    us = [0.0, -0.9, -2.6, -5.0, -8.5, -0.3 * L, -0.48 * L, -0.66 * L, -0.80 * L, -0.90 * L, -0.985 * L]
    sc = [0.0, 0.45, 0.74, 0.92, 1.0, 1.0, 1.0, 1.0, 0.80, 0.50, 0.16]
    yo = [-0.28, -0.22, -0.11, -0.03, 0, 0, 0, 0, 0.25, 0.56, 0.82]
    ang = np.radians(np.arange(0, 360, 45) + 22.5)
    rings = [[Q(u, R0 * s * np.cos(a), yc + R0 * yo_ + R0 * s * np.sin(a)) for a in ang] for u, s, yo_ in zip(us, sc, yo)]
    for i in range(len(rings) - 1):
        for j in range(8):
            a = ang[j]; up = np.sin(a) > -0.1
            col = top_c if up else bel_c
            if i == 1 and np.sin(a) > 0.3: col = DARK                             # 조종석 창
            if i == 0: m.tri(rings[0][0], rings[1][(j + 1) % 8], rings[1][j], col if not up else top_c)
            else: m.quad(rings[i][j], rings[i][(j + 1) % 8], rings[i + 1][(j + 1) % 8], rings[i + 1][j], col)
    tail = rings[-1]; cen = np.mean(tail, axis=0)
    for j in range(8): m.tri(cen, tail[j], tail[(j + 1) % 8], bel_c)
    wy = yc - 0.55 * R0; span = 0.47 * L; WG = hexcol("#c3cad0")
    for sg in (-1, 1):
        def wq(f, edge):                                                           # 날개: 뿌리 → 끝 (뒤로 젖힌 모양, 위로 살짝 들림)
            v = R0 * 0.8 + (span - R0 * 0.8) * f; le = -0.35 * L + (-0.635 * L + 0.35 * L) * f; te = -0.57 * L + (-0.70 * L + 0.57 * L) * f
            return Q(le if edge == 0 else te, sg * v, wy + 0.06 * span * f)
        for fa, fb in ((0, 0.36), (0.36, 0.7), (0.7, 1)):
            m.quad(wq(fa, 0), wq(fa, 1), wq(fb, 1), wq(fb, 0), WG)
        ev = sg * 0.30 * span; ew = -0.44 * L + 0.10 * (0.30) * -L                  # 엔진(날개 아래)
        e0, e1 = Q(-0.30 * L, ev, wy - 1.3 + 0.018 * span), Q(-0.40 * L, ev, wy - 1.3 + 0.018 * span)
        rod(e0, e1, 0.026 * L, eng_c, n=6, r1=0.022 * L)
        m.quad(Q(-0.86 * L, sg * R0 * 0.35, yc + 0.45 * R0), Q(-0.95 * L, sg * R0 * 0.35, yc + 0.5 * R0),
               Q(-0.99 * L, sg * 0.17 * L, yc + 0.7 * R0), Q(-0.94 * L, sg * 0.17 * L, yc + 0.68 * R0), WG)
    nb = len(fin_cs); y0 = yc + 0.75 * R0; y1 = y0 + 0.165 * L
    for b, fc in enumerate(fin_cs):                                               # 꼬리날개(띠)
        f0, f1 = b / nb, (b + 1) / nb; ya, yb = y1 - (y1 - y0) * f1, y1 - (y1 - y0) * f0
        def fu(f): return (-0.80 * L) * (1 - f) + (-0.935 * L) * f, (-0.975 * L) * (1 - f) + (-1.0 * L) * f
        ua0, ua1 = fu(1 - f1); ub0, ub1 = fu(1 - f0)
        m.quad(Q(ua0, 0, ya), Q(ua1, 0, ya), Q(ub1, 0, yb), Q(ub0, 0, yb), fc)

def jet_bridge(base, out, lf, door, ydoor):
    """base: 벽 앞 점, out: 바깥 방향, lf: 옆 방향(회전 기둥 쪽), door: 비행기 문(동, 북)."""
    rot = base + out * 6.0 + lf * 9.0
    c0 = base - out * 1.5 + lf * 9.0
    rod(P(*c0, 6.3), P(*(rot), 6.3), 1.6, BRIDGE, n=4)                             # 고정 통로
    m.cyl((rot[0], -rot[1]), 2.3, 2.3, 0.0, 8.0, ROT, seg=8, top=BRIDGE2)             # 회전 기둥
    d = door - rot; dl = np.linalg.norm(d); dd = d / dl
    a, b = P(*(rot + dd * 1.8), 6.4), P(*(door - dd * 1.2), ydoor)
    rod(a, b, 2.12, BRIDGE, n=4)                                                    # 움직이는 통로
    m.beam(P(*(door - dd * 1.6), ydoor), P(*(door + dd * 0.2), ydoor), 3.4, 3.3, BRIDGE2)
    lg = door - dd * 6.5; yl = ydoor - 1.6
    rod(P(*lg, 0.6), P(*lg, yl), 0.35, DARK, n=4)
    m.box((lg[0], 0.0, -lg[1]), (2.6, 0.8, 1.2), DARK, yaw=np.arctan2(dd[1], dd[0]))

gate_rng = np.random.default_rng(7)
PARKED = []                                                                         # 세워 둔 비행기 가운데(동, 북): 날개가 겹치지 않게 70 m 넘게 띄워요
for p, out in GATES:
    out = out / np.linalg.norm(out); lf = np.array([-out[1], out[0]])
    gm = p + out * 3.0                                                              # 게이트 마다 벽에 붙은 네모난 탑승 모듈(톱니 모양 가장자리)
    cs = [gm + lf * a + out * b for a, b in ((-5.5, -4.0), (5.5, -4.0), (5.5, 4.0), (-5.5, 4.0))]
    for j in range(4):                                                              # 바닥 면은 안 보여서 뺐어요
        m.quad(P(*cs[j], 0.0), P(*cs[(j + 1) % 4], 0.0), P(*cs[(j + 1) % 4], 7.4), P(*cs[j], 7.4), GATEM)
    m.quad(*[P(*c, 7.4) for c in cs[::-1]], TEAL_E)
    L = float(gate_rng.choice([63.7, 66.8, 70.7, 73.0], p=[0.35, 0.25, 0.3, 0.1]))
    pc = p + out * (10.5 + L / 2)
    want = gate_rng.random() < 0.45
    if want and all(np.linalg.norm(pc - q) > 70.0 for q in PARKED):
        PARKED.append(pc)
        liv = LIVERY[int(gate_rng.integers(len(LIVERY)))]
        fwd = -out; nose = p + out * 10.5
        plane(nose, fwd, L, liv)
        lfp = np.array([-fwd[1], fwd[0]])                                          # 비행기 왼쪽 = 탑승교 쪽
        door = nose - fwd * 7.5 + lfp * (0.046 * L + 1.6)
        jet_bridge(p, out, lfp, door, 0.046 * L + 2.0 + 0.3)
        if L >= 70.0:
            door2 = nose - fwd * (0.22 * L) + lfp * (0.046 * L + 1.6)
            rot2 = p + out * 6.0 + lfp * 24.0
            rod(P(*(p - out * 1.5 + lfp * 24.0), 6.3), P(*rot2, 6.3), 1.6, BRIDGE, n=4)
            m.cyl((rot2[0], -rot2[1]), 2.3, 2.3, 0.0, 8.0, ROT, seg=8, top=BRIDGE2)
            d = door2 - rot2; dd = d / np.linalg.norm(d)
            rod(P(*(rot2 + dd * 1.8), 6.4), P(*(door2 - dd * 1.2), 0.046 * L + 2.3), 2.12, BRIDGE, n=4)
    else:                                                                           # 빈 탑승교(접혀 있음)
        jet_bridge(p, out, lf, p + out * 20.0 + lf * 9.0, 5.0)

# ════════════════════════════════════════════════════════════════════
# 5) 교통센터 (설계 Farrells, 2001): 위성사진·설계사 사진을 보고 다시 만들었어요(2026-12-10).
#   · 지붕: 에어포일 밑 꼭대기(26 m)에서 둘레까지 부드럽게 휘어 내려오는 은빛 스테인리스 껍질.
#     터미널 쪽에 안으로 들어간 둥근 세모 유리 지붕(정면과 나란한 곧은 살), 둘레는 은빛 테두리.
#   · 터미널 쪽 정면: 지붕 끝이 곧 아치 유리벽의 윗선(가운데 약 20 m), 유리벽은 바깥으로 살짝 기울어요.
#   · 꼭대기: 잎 모양 에어포일(환기 장치, 스테인리스 + 어두운 루버)이 짧은 다리 다섯 개 위에 떠 있어요.
#   · 양쪽: 따로 만든 관 통로(폭 16 m, 높이 9 m, 어두운 유리, 바깥 끝 30 m 와 둥근 코는 은빛).
#     통로 옆의 낮은 렌즈 모양 격자 유리 지붕 두 개(어두운 유리). 북쪽 끝은 터미널로 가는 연결 다리.
# ════════════════════════════════════════════════════════════════════
import shapely
import shapely.geometry.polygon as _spoly
# OSM way 234428610(교통센터) 외곽선(중심 기준 미터, 동·북)을 고쳐 써요:
#  - 북쪽 끝 30 m(터미널로 가는 연결 다리)는 떼어 내고 지붕 끝을 (53, -157) 에, 다리는 따로.
#  - 두 통로는 따로 만들어서 몸통 외곽선에서 빼요.
#  - 남쪽 꼬리: 동쪽 둥근 귀퉁이는 OSM 그대로, (91, -303.7) 부터 꼬리 끝 (53, -324) 까지 뾰족하게.
TCB_PTS = [(-0.9, -185.0), (20.0, -172.5), (40.0, -162.0), (53.0, -157.0), (64.0, -168.0), (70.9, -180.0), (75.1, -196.0),
           (86.3, -209.8), (87.9, -230.9), (89.6, -240.3), (94.7, -253.5), (99.5, -262.0),
           (108.6, -272.7), (111.3, -277.9), (110.3, -283.2), (106.1, -289.1), (91.0, -303.7), (75.0, -314.0), (61.0, -321.0),
           (53.0, -324.0), (44.5, -313.5), (35.0, -303.5), (24.0, -294.5), (12.0, -287.7), (-9.8, -277.6), (-19.3, -261.9),
           (-75.0, -225.8), (-79.6, -222.3), (-81.4, -219.7), (-81.2, -217.9), (-76.8, -214.6), (-49.6, -209.0), (-29.3, -201.6)]
def _chaikin_keep_tips(pts, n_iter=3, tip_deg=125.0):
    """뾰족한 끝(안쪽 각이 tip_deg 보다 작은 꼭짓점)은 그대로 두고 나머지 둘레만 부드럽게."""
    pts = np.array(pts, float)
    for _ in range(n_iter):
        n = len(pts); out = []
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]; v1, v2 = a - b, c - b
            ang = np.degrees(np.arccos(np.clip(v1 @ v2 / max(np.linalg.norm(v1) * np.linalg.norm(v2), 1e-9), -1, 1)))
            if ang < tip_deg: out.append(b); continue
            out += [b * 0.75 + a * 0.25, b * 0.75 + c * 0.25]
        pts = np.array(out)
    return pts
TCSHAPE = _spoly.orient(Polygon(_chaikin_keep_tips(TCB_PTS)).buffer(0), 1.0)
GC_GL, GC_GLF = hexcol("#53839b"), hexcol("#e2e8eb")                       # 격자 유리 지붕, 유리 살
GC_SV, GC_SV2, GC_SEAM = np.array(hexcol("#97a2ab")), np.array(hexcol("#b2bac1")), hexcol("#848f98")
GC_ARM, GC_RIB = hexcol("#7b9fb0"), hexcol("#eef2f3")
GC_WALL, GC_FAC, GC_TRIM, GC_RIDGE = hexcol("#58798b"), hexcol("#86b5c7"), hexcol("#e9edef"), hexcol("#eef1f3")
HB, HC = 2.0, 26.0                                                            # 끝(뾰족한 곳) 높이, 꼭대기 높이
C0 = np.array([64.0, -250.0])                                                 # 꼭대기(에어포일 바로 밑)
W_TIP, N_TIP, T_TIP, NE_CORNER = np.array([-81.4, -219.7]), np.array([53.0, -157.0]), np.array([53.0, -324.0]), np.array([75.1, -196.0])
# 둘레를 3 m 마다 나눠요
_ring = np.array(TCSHAPE.exterior.coords)[:-1]
_ring = np.roll(_ring, -int(np.argmin(np.linalg.norm(_ring - W_TIP, axis=1))), axis=0)   # 서쪽 날개 끝에서 시작
BQ = []
for a, b in zip(_ring, np.roll(_ring, -1, axis=0)):
    L = np.linalg.norm(b - a); n = max(1, int(np.ceil(L / 3.0)))
    BQ += [a + (b - a) * k / n for k in range(n)]
BQ = np.array(BQ); NB = len(BQ)
kN = int(np.argmin(np.linalg.norm(BQ - N_TIP, axis=1)))
# 둘레를 반시계로 돌면: 서쪽 끝(0) → 꼬리 → 동쪽 → 북쪽 끝(kN) → 정면(터미널 쪽) → 서쪽 끝
FRONT_S = np.full(NB, -1.0); FRONT_S[kN:] = np.linspace(1.0, 0.0, NB - kN + 1)[:-1]; FRONT_S[0] = 0.0
_dtip = np.min([np.linalg.norm(BQ - p, axis=1) for p in (W_TIP, N_TIP, T_TIP)], axis=0)
_flank = HB + 3.0 * np.clip(_dtip / 28.0, 0, 1) ** 2 * (3 - 2 * np.clip(_dtip / 28.0, 0, 1))   # 옆구리 처마는 5 m, 끝으로 갈수록 2 m
HE = np.where(FRONT_S >= 0, np.maximum(_flank, HB + 18.0 * np.sin(np.pi * np.clip(FRONT_S, 0, 1)) ** 1.5), _flank)  # 정면은 아치(가운데 20 m)
_nrm = np.array([np.roll(BQ, -1, 0)[:, 1] - np.roll(BQ, 1, 0)[:, 1], -(np.roll(BQ, -1, 0)[:, 0] - np.roll(BQ, 1, 0)[:, 0])]).T
_nrm /= np.maximum(np.linalg.norm(_nrm, axis=1)[:, None], 1e-9)                # 바깥 방향(반시계 둘레의 오른쪽)
LEAN = np.where(FRONT_S >= 0, (HE - HB) * np.tan(np.radians(12)), 0.0)          # 정면 유리벽은 바깥으로 12° 기울어요
BQT = BQ + _nrm * LEAN[:, None]                                                 # 지붕 끝(기운 유리벽 윗선)
_angT = np.unwrap(np.arctan2(BQT[:, 1] - C0[1], BQT[:, 0] - C0[0]))
_dir = np.sign(_angT[-1] - _angT[0])
assert np.all(np.sign(np.diff(_angT)) == _dir), "꼭대기에서 둘레가 한 바퀴로 보이지 않아요(별 모양 아님)"
_rel = (_angT - _angT[0]) * _dir; _relx = np.append(_rel, 2 * np.pi)
_RR = np.append(np.linalg.norm(BQT - C0, axis=1), np.linalg.norm(BQT[0] - C0)); _HEx = np.append(HE, HE[0])
def _roof_ray(x, y):
    """꼭대기에서 (x, y) 쪽으로 쏜 선이 지붕 끝과 만나는 곳까지의 거리와 그 자리의 처마 높이(둘레 선분과 정확히 만나게)."""
    ux, uy = x - C0[0], y - C0[1]; r = np.hypot(ux, uy)
    if r < 1e-6: return 0.0, 1.0, HE[0]
    ux, uy = ux / r, uy / r
    th = ((np.arctan2(uy, ux) - _angT[0]) * _dir) % (2 * np.pi)
    k = int(np.clip(np.searchsorted(_relx, th, side="right") - 1, 0, NB - 1)); k2 = (k + 1) % NB
    A, B = BQT[k], BQT[k2]; e = B - A; ac = A - C0
    den = ux * e[1] - uy * e[0]
    if abs(den) < 1e-9: return r, max(np.linalg.norm(ac), 1e-6), HE[k]
    R = (ac[0] * e[1] - ac[1] * e[0]) / den; sp = float(np.clip((ac[0] * uy - ac[1] * ux) / den, 0, 1))
    return r, max(R, 1e-6), HE[k] + (HE[k2] - HE[k]) * sp
# 날개 끝 쪽에서는 꼭대기에서 쏜 선이 정면(높은 처마)과 뒤쪽(낮은 처마)을 아주 가까운 각도로 만나서,
# 처마 높이를 그대로 쓰면 날개 가운데에 단이 져요. 그래서 안쪽에서는 각도로 부드럽게 고른 처마 높이를 쓰고, 끝에 가까울수록 실제 처마 높이로.
_TH = np.linspace(0, 2 * np.pi, 2048, endpoint=False)
_HEX = np.array([_roof_ray(*(C0 + 600 * np.array([np.cos(_angT[0] + _dir * q), np.sin(_angT[0] + _dir * q)])))[2] for q in _TH])
_gk = np.exp(-0.5 * (np.arange(-60, 61) * (2 * np.pi / 2048) / np.radians(3.0)) ** 2); _gk /= _gk.sum()
_HES = np.convolve(np.concatenate([_HEX[-60:], _HEX, _HEX[:60]]), _gk, mode="same")[60:-60]
# 둘레까지의 거리도 마찬가지: 둘레 점(3 m 마다)마다 꺾이는 선이 지붕 안쪽까지 이어지지 않게, 안쪽에서는 각도로 부드럽게 고른 거리를 써요.
_RX = np.array([_roof_ray(*(C0 + 600 * np.array([np.cos(_angT[0] + _dir * q), np.sin(_angT[0] + _dir * q)])))[1] for q in _TH])
_gk2 = np.exp(-0.5 * (np.arange(-60, 61) * (2 * np.pi / 2048) / np.radians(1.2)) ** 2); _gk2 /= _gk2.sum()
_RS = np.convolve(np.concatenate([_RX[-60:], _RX, _RX[:60]]), _gk2, mode="same")[60:-60]
def _smooth_at(th, arr): return float(np.interp(th, np.append(_TH, 2 * np.pi), np.append(arr, arr[0])))
def _edge_w(t): w = float(np.clip((t - 0.7) / 0.3, 0, 1)); return w * w * (3 - 2 * w)
def roof_t(x, y):
    """꼭대기(0) → 둘레(1) 사이의 자리. 안쪽은 부드럽게 고른 거리, 둘레에 가까울수록 실제 거리."""
    r, R, he = _roof_ray(x, y)
    th = ((np.arctan2(y - C0[1], x - C0[0]) - _angT[0]) * _dir) % (2 * np.pi)
    Rs = _smooth_at(th, _RS); w = _edge_w(r / R)
    return min(r / (Rs + (R - Rs) * w), 1.0), he
def roof_h(x, y):
    """지붕 높이: 꼭대기에서 둘레까지 부드럽게(꼭대기는 둥글고 둘레 쪽은 살짝 오목하게)."""
    t, he = roof_t(x, y)
    th = ((np.arctan2(y - C0[1], x - C0[0]) - _angT[0]) * _dir) % (2 * np.pi)
    hs = _smooth_at(th, _HES); w = _edge_w(t)
    he = hs + (he - hs) * w
    return he + (HC - he) * (1 - t) ** 1.3 * (1 + 1.3 * t)
ROOFP = _spoly.orient(Polygon(BQT).buffer(0), 1.0)
# 유리 지붕: 터미널 쪽에 안으로 들어간 둥근 세모(위성사진), 둘레는 은빛 테두리
GLASS_P = Polygon([(-43.0, -232.0), (52.0, -177.0), (68.0, -245.0)]).buffer(-6.0).buffer(6.0, quad_segs=6)
GLASS_P = GLASS_P.intersection(ROOFP.buffer(-3.0))
def rcol(x, y, glass):
    if glass: return GC_GL
    t, _ = roof_t(x, y); f = float(np.clip(1 - t, 0, 1)); return list(GC_SV * (1 - f) + GC_SV2 * f)
def tri3(a, b, c, ca, cb, cc):
    n = len(m.p); m.p += [a, b, c]; m.c += [ca, cb, cc]; m.i += [n, n + 1, n + 2]
# 지붕 그물: 꼭대기에서 둘레 점(3 m 마다)으로 뻗는 부채꼴 칸. 게임은 이 모델을 평면 음영(면마다 한 밝기)으로 그려서,
# 칸이 비탈 방향(꼭대기 → 둘레)을 따라야 매끈해 보여요(네모 격자는 바둑판·톱니 무늬가 생겨요). 유리 세모 경계에서만 칸을 정확히 잘라요.
TS = np.linspace(0, 1, 19) ** 0.85
def _rp(k, t): return C0 + (BQT[k % NB] - C0) * t
def _emit(poly, glass):
    for tri in shapely.constrained_delaunay_triangles(poly).geoms:
        (ax, ay), (bx, by), (cx_, cy_) = [(round(u, 3), round(v, 3)) for u, v in list(tri.exterior.coords)[:3]]
        if (bx - ax) * (cy_ - ay) - (by - ay) * (cx_ - ax) > 0: (bx, by), (cx_, cy_) = (cx_, cy_), (bx, by)   # P() 가 북쪽을 -z 로 뒤집어서, 위에서 볼 때 앞면이 되게
        tri3(P(ax, ay, roof_h(ax, ay)), P(bx, by, roof_h(bx, by)), P(cx_, cy_, roof_h(cx_, cy_)),
             rcol(ax, ay, glass), rcol(bx, by, glass), rcol(cx_, cy_, glass))
_GB = GLASS_P.buffer(0.01)
for k in range(NB):
    for j in range(len(TS) - 1):
        t0, t1 = TS[j], TS[j + 1]
        pts = [_rp(k, t0), _rp(k, t1), _rp(k + 1, t1), _rp(k + 1, t0)] if j else [_rp(k, 0), _rp(k, t1), _rp(k + 1, t1)]
        pts = [tuple(np.round(q, 3)) for q in pts]
        if j == 0 or not _GB.intersects(Polygon(pts)):                          # 보통 칸: 그대로 두 삼각형(대각선도 비탈을 따라)
            glass = bool(GLASS_P.contains(shapely.geometry.Point(np.mean(pts, axis=0))))
            tris_ = [pts[:3]] + ([[pts[0], pts[2], pts[3]]] if j else [])
            for tp in tris_:
                (ax, ay), (bx, by), (cx_, cy_) = tp
                if (bx - ax) * (cy_ - ay) - (by - ay) * (cx_ - ax) > 0: (bx, by), (cx_, cy_) = (cx_, cy_), (bx, by)
                tri3(P(ax, ay, roof_h(ax, ay)), P(bx, by, roof_h(bx, by)), P(cx_, cy_, roof_h(cx_, cy_)),
                     rcol(ax, ay, glass), rcol(bx, by, glass), rcol(cx_, cy_, glass))
            continue
        cell = Polygon(pts).buffer(0)                                            # 유리 세모 경계에 걸린 칸만 잘라요
        for glass, part in ((True, cell.intersection(GLASS_P)), (False, cell.difference(GLASS_P))):
            for g_ in getattr(part, "geoms", [part]):
                if g_.geom_type == "Polygon" and g_.area > 1e-4: _emit(g_, glass)
# 둘레 벽(땅 → 지붕 끝), 지붕 끝 하얀 테, 세로 창살(정면 3 m, 나머지 6 m), 정면 가로 창살
run = 0.0
for k in range(NB):
    k2 = (k + 1) % NB; fac = FRONT_S[k] >= 0 and FRONT_S[k2] >= 0 and max(HE[k], HE[k2]) > 6.0
    m.quad(P(*BQ[k], 0.0), P(*BQ[k2], 0.0), P(*BQT[k2], HE[k2]), P(*BQT[k], HE[k]), GC_FAC if fac else GC_WALL)
    o1, o2 = _nrm[k] * 0.15, _nrm[k2] * 0.15
    m.quad(P(*(BQT[k] + o1), HE[k] - 0.3), P(*(BQT[k2] + o2), HE[k2] - 0.3), P(*(BQT[k2] + o2), HE[k2] + 0.3), P(*(BQT[k] + o1), HE[k] + 0.3), GC_TRIM)
    seg = np.linalg.norm(BQ[k2] - BQ[k]); run += seg
    if run >= (2.9 if fac else 5.9):
        run = 0.0; dvec = (BQ[k2] - BQ[k]) / max(seg, 1e-6); mw = 0.3 if fac else 0.18
        m.quad(P(*(BQ[k2] + o2 - dvec * mw), 0.0), P(*(BQ[k2] + o2 + dvec * mw), 0.0),
               P(*(BQT[k2] + o2 + dvec * mw), HE[k2]), P(*(BQT[k2] + o2 - dvec * mw), HE[k2]), GC_TRIM)
    if fac:
        for lvl in (4.6, 9.2, 13.8):
            if min(HE[k], HE[k2]) <= lvl + 0.4: continue
            fa, fb = lvl / HE[k], lvl / HE[k2]
            pa, pb = BQ[k] + (BQT[k] - BQ[k]) * fa + o1, BQ[k2] + (BQT[k2] - BQ[k2]) * fb + o2
            m.quad(P(*pa, lvl - 0.25), P(*pb, lvl - 0.25), P(*pb, lvl + 0.25), P(*pa, lvl + 0.25), GC_TRIM)
# 지붕 위 선: 지붕 면에 붙여서(2 m 마다 높이를 다시 재요)
def dline(pts, w, col, lift=0.15):
    pts = np.array(pts, float)
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a)
        if L < 1e-6: continue
        n = max(1, int(np.ceil(L / 2.0))); nv = np.array([-(b - a)[1], (b - a)[0]]) / L * w / 2
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            hp, hq = roof_h(*p) + lift, roof_h(*q) + lift
            m.quad(P(*(p - nv), hp), P(*(q - nv), hq), P(*(q + nv), hq), P(*(p + nv), hp), col)
_fd = (N_TIP - W_TIP) / np.linalg.norm(N_TIP - W_TIP); _fn = np.array([-_fd[1], _fd[0]])  # 정면과 나란한 방향
for off in np.arange(-120, 120, 7.0):                                           # 유리 세모: 정면과 나란한 곧은 살(7 m 마다)
    ln = shapely.geometry.LineString([W_TIP + _fn * off - _fd * 300, W_TIP + _fn * off + _fd * 300]).intersection(GLASS_P.buffer(-0.6))
    for g in getattr(ln, "geoms", [ln]):
        if not g.is_empty and g.length > 2: dline(list(g.coords), 0.45, GC_GLF)
dline(list(GLASS_P.exterior.coords), 1.1, GC_RIDGE, lift=0.2)                    # 유리와 은빛 사이 밝은 테
for tip in (W_TIP, T_TIP):                                                       # 은빛 판의 등줄기(꼭대기 → 날개 끝·꼬리 끝)
    q = C0 + (tip - C0) * 0.97
    dline([C0 + (tip - C0) * 0.12, q], 0.5, GC_SEAM)
# 북쪽 끝: 터미널로 가는 연결 다리(폭 10 m, 높이 8 m, 유리 옆면, 은빛 지붕)
_b0, _b1 = np.array([52.0, -170.0]), np.array([47.0, -123.0]); _bd = (_b1 - _b0) / np.linalg.norm(_b1 - _b0); _bn = np.array([-_bd[1], _bd[0]]) * 5.0
_bq = [_b0 - _bn, _b1 - _bn, _b1 + _bn, _b0 + _bn]
for a, b in zip(_bq, _bq[1:] + _bq[:1]):
    m.quad(P(*a, 0.0), P(*b, 0.0), P(*b, 8.0), P(*a, 8.0), GC_FAC)
    L = np.linalg.norm(b - a); dv = (b - a) / L
    for u in np.arange(3.0, L, 3.0):
        c = a + dv * u + np.array([dv[1], -dv[0]]) * 0.12
        m.quad(P(*(c - dv * 0.15), 0.0), P(*(c + dv * 0.15), 0.0), P(*(c + dv * 0.15), 8.0), P(*(c - dv * 0.15), 8.0), GC_TRIM)
m.quad(P(*_bq[0], 8.4), P(*_bq[1], 8.4), P(*_bq[2], 8.4), P(*_bq[3], 8.4), list(GC_SV2))
for a, b in zip(_bq, _bq[1:] + _bq[:1]):
    m.quad(P(*a, 7.8), P(*b, 7.8), P(*b, 8.5), P(*a, 8.5), GC_TRIM)
# 꼭대기 에어포일: 잎 모양(남동쪽 끝이 넓고 둥글고, 북서쪽이 좁아요), 두께 4 m, 남서쪽 절반에 어두운 루버 줄
AFD = np.array([np.cos(np.radians(-49.4)), np.sin(np.radians(-49.4))]); AFN = np.array([-AFD[1], AFD[0]])
AL, AW = 18.5, 9.0; AF_Y = HC + 6.0
AF_ST, AF_DK, AF_UN = hexcol("#c9d0d6"), hexcol("#3e4c56"), hexcol("#a9b2b9")
def AFP(t, s, top):
    half = AW * (1 - abs(t) ** 2.4) ** (1 / 2.4) * (0.78 + 0.22 * t)
    p = C0 + AFD * (t * AL) + AFN * (s * half)
    k = np.sqrt(max(0.0, 1 - s * s)) * (1 - abs(t) ** 2.4) ** 0.5
    return P(p[0], p[1], AF_Y + (2.5 * k if top else -1.5 * k))
TS_, SS_ = np.linspace(-1, 1, 25), np.linspace(-1, 1, 17)
for i in range(len(TS_) - 1):
    for j in range(len(SS_) - 1):
        t0, t1, s0, s1 = TS_[i], TS_[i + 1], SS_[j], SS_[j + 1]; sm = (s0 + s1) / 2
        louv = -0.9 < sm < -0.08 and j % 2 == 0 and abs((t0 + t1) / 2) < 0.82
        m.quad(AFP(t0, s0, True), AFP(t1, s0, True), AFP(t1, s1, True), AFP(t0, s1, True), AF_DK if louv else AF_ST)
        m.quad(AFP(t0, s0, False), AFP(t0, s1, False), AFP(t1, s1, False), AFP(t1, s0, False), AF_UN)
for tt, ss in ((-0.55, -0.45), (-0.55, 0.45), (0.5, -0.5), (0.5, 0.5), (0.0, 0.0)):   # 짧게 벌어진 다리 다섯
    top = C0 + AFD * (tt * AL * 0.6) + AFN * (ss * AW * 0.5)
    foot = C0 + AFD * (tt * AL * 0.85) + AFN * (ss * AW * 0.85)
    rod(P(*foot, float(roof_h(*foot)) - 0.4), P(*top, AF_Y - 1.0), 0.6, hexcol("#dfe4e7"), n=6, r1=0.45)
# 통로: 축을 따라 반타원 단면(폭 16 m, 높이 9 m). 가운데는 어두운 유리, 바깥 끝 30 m 와 둥근 코는 은빛, 12 m 마다 갈빗대
GC_TUBE, GC_TUBE_SV, GC_TUBE_RIB = hexcol("#3f5868"), hexcol("#b8c0c6"), hexcol("#a9b8c2")
def glass_tube(p0, p1, half_w=8.0, h=9.0, nseg=16, cap=30.0):
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0]])
    ph = np.linspace(0, np.pi, nseg + 1)
    def S(u, a, sc=1.0):                                                         # u: 축 위 거리, a: 단면 각(0=오른쪽 바닥, π=왼쪽 바닥)
        c = p0 + d * u + n * (half_w * sc * np.cos(a)); return P(*c, h * sc * np.sin(a))
    ue = L - half_w
    us = np.unique(np.append(np.arange(0, ue, 6.0), [ue - cap, ue]))
    for u0, u1 in zip(us[:-1], us[1:]):
        col = GC_TUBE_SV if u0 >= ue - cap - 0.01 else GC_TUBE
        for a0, a1 in zip(ph[:-1], ph[1:]): m.quad(S(u0, a0), S(u1, a0), S(u1, a1), S(u0, a1), col)
    for a0, a1 in zip(ph[:-1], ph[1:]):                                           # 몸통 쪽 끝 막음(지붕 속)
        m.tri(S(0, 0) * 0 + P(*p0, 0.0), S(0, a1), S(0, a0), GC_TUBE)
    bs = np.linspace(0, np.pi / 2, 6)
    for b0, b1 in zip(bs[:-1], bs[1:]):                                          # 둥근 코(반 타원체)
        for a0, a1 in zip(ph[:-1], ph[1:]):
            def E(b, a):
                c = p0 + d * (ue + half_w * np.sin(b)) + n * (half_w * np.cos(b) * np.cos(a)); return P(*c, h * np.cos(b) * np.sin(a))
            m.quad(E(b0, a0), E(b1, a0), E(b1, a1), E(b0, a1), GC_TUBE_SV)
    for u in np.arange(12.0, ue - cap, 12.0):                                    # 갈빗대
        for a0, a1 in zip(ph[:-1], ph[1:]):
            m.quad(S(u - 0.35, a0, 1.02), S(u + 0.35, a0, 1.02), S(u + 0.35, a1, 1.02), S(u - 0.35, a1, 1.02), GC_TUBE_RIB)
    for a in (np.pi * 0.3, np.pi * 0.5, np.pi * 0.7):                            # 세로 창살
        for u0, u1 in zip(us[:-1], us[1:]):
            if u0 >= ue - cap - 0.01: continue
            m.quad(S(u0, a - 0.02, 1.01), S(u1, a - 0.02, 1.01), S(u1, a + 0.02, 1.01), S(u0, a + 0.02, 1.01), GC_TUBE_RIB)
glass_tube((72.0, -217.0), (258.0, -139.5))                                      # 북동 통로(위성사진 가운데 줄, 몸통 안 12 m 부터)
glass_tube((-8.0, -261.0), (-172.0, -374.0))                                     # 남서 통로
# 통로 옆 낮은 렌즈 모양 격자 유리 지붕 두 개(OSM 건물 1471518751·1471518752 자리): 어두운 유리 + 밝은 마름모 격자 + 하얀 테
LZ_GL, LZ_GRID = hexcol("#4e6f81"), hexcol("#cfdbe1")
for (cx, cy), a_, b_, ang in (((-35.2, -321.6), 54.1, 15.0, np.radians(33.3)), ((140.0, -214.0), 55.3, 16.0, np.radians(30.0))):
    ca, sa = np.cos(ang), np.sin(ang); HO = 7.5
    def LP(t, s, lift=0.0):
        half = b_ * (1 - abs(t) ** 1.8) ** 0.62; u, v = t * a_, s * half
        h = 0.3 + HO * (1 - abs(t) ** 1.8) ** 0.5 * np.sqrt(max(0.0, 1 - s * s)) ** 0.85 + lift
        return P(cx + u * ca - v * sa, cy + u * sa + v * ca, h)
    T_, S_ = np.linspace(-1, 1, 41), np.linspace(-1, 1, 15)
    for i in range(len(T_) - 1):
        for j in range(len(S_) - 1):
            m.quad(LP(T_[i], S_[j]), LP(T_[i + 1], S_[j]), LP(T_[i + 1], S_[j + 1]), LP(T_[i], S_[j + 1]), LZ_GL)
    for kk in range(-10, 11):                                                    # 마름모 격자: 매개변수 공간의 곧은 선(끊김 없이)
        for sg in (-1, 1):
            ts = np.linspace(-1, 1, 81); ss = sg * (ts * 9 - kk * 0.9)
            ok = np.abs(ss) <= 0.97
            for i in range(len(ts) - 1):
                if not (ok[i] and ok[i + 1]): continue
                a0, a1 = LP(ts[i], ss[i], 0.22), LP(ts[i + 1], ss[i + 1], 0.22)
                dd = a1 - a0; nrm = np.cross(dd, [0, 1, 0]); nrm = nrm / max(np.linalg.norm(nrm), 1e-6) * 0.17
                m.quad(a0 - nrm, a1 - nrm, a1 + nrm, a0 + nrm, LZ_GRID)
    for i in range(len(T_) - 1):                                                  # 테두리
        for sg in (-1, 1):
            a0, a1 = LP(T_[i], sg * 1.0), LP(T_[i + 1], sg * 1.0)
            m.quad(a0 + np.array([0, -0.3, 0]), a1 + np.array([0, -0.3, 0]), a1 + np.array([0, 0.45, 0]), a0 + np.array([0, 0.45, 0]), GC_TRIM)

print("gates", len(GATES))
m.save(sys.argv[1] if len(sys.argv) > 1 else "icn-terminal.glb", "icn-terminal")
