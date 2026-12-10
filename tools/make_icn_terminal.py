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
  · 교통센터: 가오리처럼 펼친 은빛 곡면 지붕, 꼭대기의 둥근 원반, 양쪽으로 길게 뻗은 통로, 옆의 타원형 유리 지붕.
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
# 5) 교통센터: 가오리 모양 은빛 곡면 지붕(OSM 외곽선을 부풀려 만든 곡면) + 원반 + 타원 유리 지붕
# ════════════════════════════════════════════════════════════════════
# OSM way 234428610(교통센터) 외곽선, 중심 기준 미터(동, 북), 0.6 m 로 단순화
TC = [(-0.9, -185.0), (8.4, -177.3), (31.2, -154.6), (51.2, -128.0), (55.9, -123.1), (59.3, -123.2), (61.8, -128.2), (68.7, -154.9), (70.9, -173.0), (75.1, -196.0), (98.8, -181.4), (97.1, -178.3), (119.9, -164.0), (166.2, -137.6), (217.5, -110.0), (219.2, -112.9), (241.2, -102.2), (239.0, -96.8), (249.4, -92.8), (253.8, -92.6), (258.0, -94.7), (260.9, -98.7), (261.7, -103.5), (260.2, -106.1), (228.2, -135.7), (225.9, -131.5), (225.6, -128.9), (199.9, -142.3), (137.1, -177.8), (86.3, -209.8), (87.9, -230.9), (89.6, -240.3), (94.7, -253.5), (93.9, -257.2), (88.6, -261.2), (90.8, -264.7), (94.9, -267.9), (108.6, -272.7), (111.3, -277.9), (110.3, -283.2), (106.1, -289.1), (91.0, -303.7), (80.9, -311.2), (71.7, -316.1), (57.3, -322.0), (50.2, -321.7), (47.2, -320.2), (45.2, -317.7), (43.8, -309.3), (41.2, -302.7), (36.7, -297.2), (34.5, -299.6), (32.4, -299.9), (28.7, -298.7), (21.9, -293.4), (12.0, -287.7), (-9.8, -277.6), (-34.9, -297.6), (-88.3, -342.6), (-132.0, -381.1), (-127.4, -386.1), (-133.1, -391.1), (-139.8, -395.4), (-158.7, -403.4), (-165.1, -405.3), (-169.5, -404.6), (-172.0, -401.5), (-173.0, -396.7), (-172.4, -392.5), (-169.6, -388.8), (-152.6, -376.1), (-114.7, -338.0), (-72.8, -301.4), (-44.1, -278.7), (-40.7, -276.7), (-39.6, -278.7), (-28.3, -270.2), (-19.3, -261.9), (-75.0, -225.8), (-79.6, -222.3), (-81.4, -219.7), (-81.2, -217.9), (-76.8, -214.6), (-49.6, -209.0), (-29.3, -201.6), (-0.9, -185.0)]
tcp = Polygon(TC).buffer(0)
# 높이: 각 점을 품는 가장 큰 내접원의 반지름 R 로 '관(튜브)' 단면을 만들어요.
#   팔(좁은 통로)은 둥근 관, 가운데 넓은 몸통은 높고 둥근 돔(머리)이 됩니다.
HB, GU, GV = 1.0, 4.6, 3.0                              # 격자: 팔 방향(GU)으로 길쭉, 가로(GV)로 촘촘 → 팔이 매끈한 관이 돼요
AXU = np.array([np.cos(np.radians(34.7)), np.sin(np.radians(34.7))]); AXV = np.array([-AXU[1], AXU[0]])   # 두 팔이 놓인 방향
def tube_A(R): return 0.9 * R if R <= 12 else 10.8 + 0.45 * (R - 12)         # 관의 높이(넓을수록 완만하게 커져요: 머리 약 30 m)
UV = np.array(TC) @ np.c_[AXU, AXV]
us_ = np.arange(UV[:, 0].min() - GU, UV[:, 0].max() + 2 * GU, GU); vs_ = np.arange(UV[:, 1].min() - GV, UV[:, 1].max() + 2 * GV, GV)
def XY(iu, iv): return AXU * us_[iu] + AXV * vs_[iv]
ext = tcp.exterior
VIN, VD = {}, {}
for iu in range(len(us_)):
    for iv in range(len(vs_)):
        x, y = XY(iu, iv); pt = Point(x, y); VIN[(iu, iv)] = tcp.contains(pt)
        if VIN[(iu, iv)]: VD[(iu, iv)] = ext.distance(pt)
VR = {k: 0.0 for k in VD}
for (iu, iv), d in VD.items():                             # 내접원 반지름(점을 품는 가장 큰 원)
    ku, kv = int(d / GU) + 1, int(d / GV) + 1
    for a in range(-ku, ku + 1):
        for b in range(-kv, kv + 1):
            q = (iu + a, iv + b)
            if q in VR and (a * GU) ** 2 + (b * GV) ** 2 <= d * d and VR[q] < d: VR[q] = d
VP, VH, VF = {}, {}, {}
for k, d in VD.items():
    R = max(VR[k], d, 1e-3); t = min(1.0, d / R); A = tube_A(R)
    VP[k] = tuple(XY(*k)); VH[k] = HB + A * np.sqrt(max(0.0, 1 - (1 - t) ** 2)); VF[k] = t
for (iu, iv), inside in list(VIN.items()):                # 밖 꼭짓점 중 안쪽 이웃이 있는 것은 외곽선 위로 당겨요
    if inside: continue
    if any(VIN.get((iu + a, iv + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)):
        q = ext.interpolate(ext.project(Point(*XY(iu, iv)))); VP[(iu, iv)] = (q.x, q.y); VH[(iu, iv)] = HB; VF[(iu, iv)] = 0.0
for _ in range(7):                                         # 팔과 몸통이 만나는 곳의 턱을 매끈하게
    nh = {}
    for k in VD:
        nb = [VH[(k[0] + a, k[1] + b)] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (k[0] + a, k[1] + b) in VH]
        nh[k] = 0.5 * VH[k] + 0.5 * np.mean(nb)
    VH.update(nh)
best = max(VD, key=VD.get); BX, BY = VP[best]
# 땅 쪽(주차장 쪽) 머리 앞면의 큰 타원 유리 '눈': 머리 가운데 → 남동쪽 꼬리 끝 방향
NOSE = np.array([71.7, -316.1]); DE = NOSE - np.array([BX, BY]); LE = np.linalg.norm(DE); DE /= LE; PE = np.array([-DE[1], DE[0]])
EA, EB, EC = 0.36 * LE, 34.0, np.array([BX, BY]) + DE * 0.62 * LE
def in_eye(x, y, sc=1.0):
    v = np.array([x, y]) - EC; return ((v @ DE) / (EA * sc)) ** 2 + ((v @ PE) / (EB * sc)) ** 2 <= 1.0
def tcv(k): x, y = VP[k]; return P(x, y, VH[k])
edges = {}
for ix in range(len(us_) - 1):
    for iy in range(len(vs_) - 1):
        ks = [(ix, iy), (ix + 1, iy), (ix + 1, iy + 1), (ix, iy + 1)]
        if not any(VIN[k] for k in ks) or not all(k in VP for k in ks): continue
        if all(in_eye(*VP[k], 1.06) for k in ks): continue                       # 유리 눈 밑은 비워 둬요(껍질이 유리를 뚫고 나오지 않게)
        f = float(np.clip(np.mean([VF[k] for k in ks]), 0, 1)) ** 1.5; col = [TC_LO[c] * (1 - f) + TC_HI[c] * f for c in range(3)]
        a, b, c, d = (tcv(k) for k in ks)
        m.tri(a, b, c, col); m.tri(a, c, d, col)                                    # 대각선을 한 방향으로 맞춰 다이아몬드 무늬가 안 생기게
        for e_ in range(4):
            e = tuple(sorted((ks[e_], ks[(e_ + 1) % 4]))); edges[e] = edges.get(e, 0) + 1
for (ka, kb), cnt in edges.items():                         # 둘레: 땅에 닿는 낮은 유리 띠
    if cnt != 1: continue
    (xa, ya), (xb, yb) = VP[ka], VP[kb]
    if np.hypot(xa - xb, ya - yb) < 0.2 or (in_eye(xa, ya, 1.1) and in_eye(xb, yb, 1.1)): continue
    m.quad(P(xa, ya, 0.2), P(xb, yb, 0.2), P(xb, yb, VH[kb]), P(xa, ya, VH[ka]), TC_GL)
# 머리 앞면의 큰 타원 유리 '눈': 껍질 위에 따로 얹은 매끈한 타원 판 + 가는 창살 + 하얀 테
def shell_at(x, y):
    v = np.array([x, y]); fu, fv = (v @ AXU - us_[0]) / GU, (v @ AXV - vs_[0]) / GV
    iu, iv = int(np.floor(fu)), int(np.floor(fv)); a, b = fu - iu, fv - iv
    hs = [VH.get(k) for k in ((iu, iv), (iu + 1, iv), (iu + 1, iv + 1), (iu, iv + 1))]
    if any(h is None for h in hs): return HB
    return hs[0] * (1 - a) * (1 - b) + hs[1] * a * (1 - b) + hs[2] * a * b + hs[3] * (1 - a) * b
# 유리 높이: 껍질 높이를 고르게 다듬어(움푹한 자국 없이) 매끈한 유리면으로, 어디서나 껍질보다 0.35 m 위
EGA, EGB = np.linspace(-EA * 1.15, EA * 1.15, 19), np.linspace(-EB * 1.15, EB * 1.15, 19)
EGS = np.array([[shell_at(*(EC + DE * a + PE * b)) for b in EGB] for a in EGA])
EGH = EGS.copy()
for _ in range(4):
    pad = np.pad(EGH, 1, mode="edge"); EGH = 0.4 * EGH + 0.15 * (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:])
EGH = np.maximum(EGH, EGS + 0.35)
def eye_h(a, b):
    fa = np.clip((a - EGA[0]) / (EGA[1] - EGA[0]), 0, len(EGA) - 1.001); fb = np.clip((b - EGB[0]) / (EGB[1] - EGB[0]), 0, len(EGB) - 1.001)
    i, j = int(fa), int(fb); u, v = fa - i, fb - j
    return EGH[i, j] * (1 - u) * (1 - v) + EGH[i + 1, j] * u * (1 - v) + EGH[i + 1, j + 1] * u * v + EGH[i, j + 1] * (1 - u) * v
def EYE(a, b, lift):
    p = EC + DE * a + PE * b
    h = shell_at(*p) + lift - 0.45 if lift <= 0.0 else max(eye_h(a, b), shell_at(*p) + 0.35) + (lift - 0.45)
    return P(p[0], p[1], h)
EPH = np.linspace(0, 2 * np.pi, 41); ERH = [0.0, 0.2, 0.4, 0.58, 0.74, 0.87, 0.96, 1.0]
for j in range(len(ERH) - 1):
    for k in range(len(EPH) - 1):
        q = [(ERH[j], EPH[k]), (ERH[j], EPH[k + 1]), (ERH[j + 1], EPH[k + 1]), (ERH[j + 1], EPH[k])]
        pts = [EYE(EA * r * np.cos(t), EB * r * np.sin(t), 0.45) for r, t in q]
        if j == 0: m.tri(pts[0], pts[2], pts[3], TC_EYE)
        else: m.quad(*pts, TC_EYE)
for k in range(len(EPH) - 1):                                                   # 하얀 테(살짝 솟은 고리)
    t0, t1 = EPH[k], EPH[k + 1]
    m.quad(EYE(EA * np.cos(t0), EB * np.sin(t0), 0.45), EYE(EA * np.cos(t1), EB * np.sin(t1), 0.45),
           EYE(EA * 1.07 * np.cos(t1), EB * 1.07 * np.sin(t1), 0.75), EYE(EA * 1.07 * np.cos(t0), EB * 1.07 * np.sin(t0), 0.75), MULL)
    m.quad(EYE(EA * 1.07 * np.cos(t0), EB * 1.07 * np.sin(t0), 0.75), EYE(EA * 1.07 * np.cos(t1), EB * 1.07 * np.sin(t1), 0.75),
           EYE(EA * 1.07 * np.cos(t1), EB * 1.07 * np.sin(t1), -0.2), EYE(EA * 1.07 * np.cos(t0), EB * 1.07 * np.sin(t0), -0.2), MULL)
for kind in ("a", "b"):                                                         # 창살: 타원의 가로·세로 줄
    for f in np.linspace(-0.72, 0.72, 5 if kind == "a" else 6):
        lim = np.sqrt(1 - f * f)
        ts = np.linspace(-lim, lim, 10)
        for t0, t1 in zip(ts[:-1], ts[1:]):
            if kind == "a": A0, A1, w = (f * EA, t0 * EB), (f * EA, t1 * EB), DE * 0.3
            else: A0, A1, w = (t0 * EA, f * EB), (t1 * EA, f * EB), PE * 0.3
            m.quad(EYE(A0[0] - (w @ DE), A0[1] - (w @ PE), 0.9), EYE(A1[0] - (w @ DE), A1[1] - (w @ PE), 0.9),
                   EYE(A1[0] + (w @ DE), A1[1] + (w @ PE), 0.9), EYE(A0[0] + (w @ DE), A0[1] + (w @ PE), 0.9), TC_EYEF)
# 꼭대기 원반: 굵게 벌어진 A자 다리 네 개 위에 얹혀 있어요
yt = VH[best]
def shell_h(x, y):
    v = np.array([x, y]); ix, iy = int(round((v @ AXU - us_[0]) / GU)), int(round((v @ AXV - vs_[0]) / GV)); return VH.get((ix, iy), yt)
y_us = yt + 6.0
m.cyl((BX, -BY), 2.2, 1.8, yt - 1.0, y_us + 0.5, MULL, seg=10)
for a in np.radians([30, 120, 210, 300]):
    for da in (-0.22, 0.22):                                                  # A자: 아래는 벌어지고 위에서 모여요
        fx, fy = BX + 11.0 * np.cos(a + da), BY + 11.0 * np.sin(a + da)
        rod(P(fx, fy, shell_h(fx, fy) - 0.5), P(BX + 4.6 * np.cos(a), BY + 4.6 * np.sin(a), y_us + 0.2), 0.55, MULL, n=5, r1=0.4)
m.cyl((BX, -BY), 4.5, 15.0, y_us, y_us + 1.8, hexcol("#b3bec6"), seg=28, cap=False)
m.cyl((BX, -BY), 15.0, 15.0, y_us + 1.8, y_us + 3.0, hexcol("#8faab6"), seg=28, cap=False)
m.cyl((BX, -BY), 15.0, 5.5, y_us + 3.0, y_us + 4.4, hexcol("#d3dadf"), seg=28)
# 타원형 유리 지붕 두 개(OSM 건물 1471518751·1471518752 자리): 긴 축을 가로지르는 하얀 갈빗대
for (cx, cy), a_, b_, ang in (((-35.2, -321.6), 54.1, 16.6, np.radians(33.3)), ((137.8, -199.8), 55.3, 18.0, np.radians(35.7))):
    ca, sa = np.cos(ang), np.sin(ang); HO = 8.0
    cuts, kinds = [-a_], []
    for kk in range(1, 9):
        uk = -a_ + kk * 2 * a_ / 9
        cuts += [uk - 0.7, uk + 0.7]; kinds += ["g", "r"]
    cuts.append(a_); kinds.append("g")
    ws = np.linspace(-1, 1, 7)
    def EQ(u, w):
        f = np.sqrt(max(0.0, 1 - (u / a_) ** 2)); v = w * b_ * f
        return P(cx + u * ca - v * sa, cy + u * sa + v * ca, 0.3 + HO * f * np.sqrt(max(0.0, 1 - w * w)) ** 0.8)
    for (u0, u1), kd in zip(zip(cuts[:-1], cuts[1:]), kinds):
        for w0, w1 in zip(ws[:-1], ws[1:]):
            m.quad(EQ(u0, w0), EQ(u1, w0), EQ(u1, w1), EQ(u0, w1), TC_EYEF if kd == "r" else TC_GL)

print("gates", len(GATES))
m.save(sys.argv[1] if len(sys.argv) > 1 else "icn-terminal.glb", "icn-terminal")
