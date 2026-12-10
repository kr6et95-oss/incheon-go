"""영종대교를 코드로 만듭니다. (AI 생성 아님)

사진(정면·옆·하늘에서 본 모습)과 알려진 수치를 보고 만들었습니다.
- 전체 4,420 m 가운데 현수교 550 m(125 + 300 + 125), 트러스교 2,250 m, 강상형교 1,620 m(인천 쪽 480 m, 영종도 쪽 1,140 m).
- 현수교는 '자정식'이라 케이블 끝을 땅이 아니라 다리 상판 끝(옆 경간 끝)에 묶습니다.
- 주탑은 하얀 강철 '다이아몬드형'(높이 107 m): 두 다리가 물 위 기초에서 바깥으로 벌어져 상판 바로 바깥을 지나고,
  위로 올라가며 다시 모여 꼭대기 머리에서 만납니다. 상판 아래 가로보가 트러스를 받칩니다.
- 케이블은 '3차원 케이블': 주탑 꼭대기에서는 두 가닥이 붙어 있고, 가운데로 갈수록 벌어져 상판 양 끝에 닿습니다.
  그래서 행어(매단 줄)가 옆에서 보면 곧게, 앞에서 보면 비스듬하게 보입니다.
- 2층 다리: 위층은 6차로 고속도로, 아래층은 공항철도(가운데)와 4차로 도로. 옆면은 하얀 워런 트러스(수직재 포함).
- 트러스 구간 교각은 위가 나팔처럼 벌어진 콘크리트 기둥, 영종도 쪽 땅 위 강상형 구간은 위·아래층을 함께 받치는 2층 문형 교각(어림).
다리 방향과 길이(약 3.3 km)는 OpenStreetMap 의 철도 다리 선에 맞췄습니다. 이 선은 인천 쪽 바닷가에서 시작해 영종도(운염도) 땅 위에서 끝나요.
현수교 가운데는 위키백과 좌표(37.545139, 126.581972)에 맞춰 모형 가운데에서 인천 쪽으로 124 m 옮겼습니다.
그러면 인천 쪽 트러스가 10 경간, 영종도 쪽 트러스가 8 경간(125 m 씩, 합계 2,250 m)이 되고, 그 뒤 땅 위가 강상형이 되어 실제 구성과 맞습니다(위치는 어림).
사용: python tools/make_yeongjong_bridge.py assets/yeongjong-bridge/yeongjong-bridge.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol

m = Mesh(); rng = np.random.default_rng(11)
AXIS = np.array([-0.922, -0.3875]); SIDE = np.array([0.3875, -0.922])   # (동, 북). s 가 + 이면 영종도(서남서) 쪽
HALF = 1638.0                                  # 모형 반 길이(지도 다리 선)
SC = -124.0                                    # 현수교 가운데의 위치(모형 가운데 기준, 다리 방향 m). 아래 좌표 s 는 모두 이 점 기준
U_LO, U_HI = -HALF - SC, HALF - SC             # 다리 양 끝 (인천 쪽 -1514, 영종도 쪽 1762)
PANEL = 12.5                                   # 트러스 한 칸
Y_ROAD = 38.0                                  # 위층 노면(가운데)
DECK_H = 17.5                                  # 위층 너비 35 m 의 절반
TRUSS_T = 15.0                                 # 트러스 두 옆면 위치
TOP_CH = Y_ROAD - 1.25                         # 상현재 중심
BOT_CH = TOP_CH - 12.5                         # 하현재 중심
Y_LOW = BOT_CH + 0.95                          # 아래층 노면
TOWER_S, ANCHOR_S, GIRDER_U = 150.0, 275.0, 1150.0       # 주탑, 옆 경간 끝, 트러스→강상형이 바뀌는 곳
YAPEX, TOWER_TOP = 103.5, 107.0
TC_TOP = 2.3                                   # 주탑 꼭대기에서 두 케이블의 가로 위치

C = {k: hexcol(v) for k, v in dict(
    tower="#f2f4f5", tower2="#e3e7ea", truss="#e6ebee", truss2="#d5dce1", cable="#f7f9fa", hanger="#fbfcfc",
    conc="#d6d0c4", conc2="#c4bdb0", conc3="#b0a999", cap="#c9c4b9", asphalt="#585c60", asphalt2="#64686c", under="#c9d0d4",
    lane="#f1f1ea", yellow="#e6c34a", median="#d2d2cb", parapet="#e9ebeb", pole="#b7bec3", lamp="#fff6d8",
    girder="#d4dadd", rail="#6d6a66", bed="#8f8c86", red="#d8342c").items()}

T0 = -24.0                                     # 지도(OSM)의 철길·고속도로 다리 선 4가닥이 가운데 선보다 남쪽 9~41 m 에 있어 그 가운데로 옮깁니다
def W(s, t, y):
    e, n = AXIS * (s + SC) + SIDE * (t + T0); return np.array([e, y, -n])
def crest(s): return -4.0 * (s / 1700.0) ** 2             # 현수교 가운데가 가장 높은 종단 곡선
# 양 끝 내리막: 끝에서 약 500 m 동안 노면을 38 m → 9.5 m 로 낮추고, 그 뒤 흙 쌓은 길(성토)로 땅에 닿게 합니다.
GIRDER_L = -1025.0                             # 인천 쪽 트러스가 끝나고 강상형(480 m 쯤)이 시작되는 교각
Y_END, DESC_T = 9.5, 200.0                     # 다리 끝 노면 높이, 내리막이 시작될 때 부드럽게 꺾이는 길이
DESC = {-1: (GIRDER_L, U_LO), 1: (U_HI - 500.0, U_HI)}     # (내리막 시작, 다리 끝)
def _slope(side):
    a, e = DESC[side]; return (Y_ROAD + crest(e) - Y_END) / (abs(e - a) - DESC_T / 2)
G_END = {k: _slope(k) for k in DESC}           # 끝부분 기울기(6 % 쯤)
def drop(s):
    side = -1 if s < 0 else 1; a = DESC[side][0]; x = (a - s) if side < 0 else (s - a); g = G_END[side]
    if x <= 0: return 0.0
    return g * x * x / (2 * DESC_T) if x < DESC_T else g * (x - DESC_T / 2)
def vy(s): return crest(s) - drop(s)                               # 위층 노면 높이 변화
KLO = {k: (Y_LOW + crest(DESC[k][1]) - 1.0) / (Y_ROAD + crest(DESC[k][1]) - Y_END) for k in DESC}
def vyl(s): return crest(s) - drop(s) * KLO[-1 if s < 0 else 1]    # 아래층은 끝에서 땅(1 m)에 닿도록 조금 덜 내려감
def emb_len(side):
    e = DESC[side][1]; return (Y_ROAD + vy(e) - 0.4) / G_END[side]  # 성토 길이(높이 0.4 m 까지)
SV = W(0, 1, 0) - W(0, 0, 0)                               # 가로(다리를 가로지르는) 방향
AV = W(1, 0, 0) - W(0, 0, 0)                               # 다리 방향

TC_LOW, YMIN = 17.0, Y_ROAD + 2.2
Y_ANC = Y_ROAD + crest(ANCHOR_S) + 1.3
def cable_pt(s):
    """케이블 위치 (높이 y, 가로 t). 높이에 따라 가로 위치가 바뀌어 케이블이 비스듬한 면 위에 놓입니다."""
    a = abs(s)
    if a <= TOWER_S:
        y = YMIN + (YAPEX - YMIN) * (a / TOWER_S) ** 2; ylo = YMIN
    else:
        u = (a - TOWER_S) / (ANCHOR_S - TOWER_S); y = YAPEX + (Y_ANC - YAPEX) * u - 4 * 4.5 * u * (1 - u); ylo = Y_ANC
    return y, TC_TOP + (TC_LOW - TC_TOP) * (YAPEX - y) / (YAPEX - ylo)

def bar(a, b, w, h, col, side=None, caps=False, bottom=True):
    """a→b 네모 막대. side 를 주면 w 가 그 방향 두께가 됩니다(트러스 부재를 다리 방향에 맞추려고)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; d /= np.linalg.norm(d)
    if side is None:
        up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.95 else AV
        s_ = np.cross(d, up)
    else:
        s_ = side - d * np.dot(side, d)
    s_ /= np.linalg.norm(s_); u = np.cross(s_, d)
    k = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    A = [a + s_ * w / 2 * i + u * h / 2 * j for i, j in k]; B = [b + s_ * w / 2 * i + u * h / 2 * j for i, j in k]
    for j in range(4):
        if bottom or j != 0: m.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], col)
    if caps: m.quad(*A, col); m.quad(*B, col)

def tube(pts, r, col, sides=8):
    """점들을 잇는 둥근 줄(케이블). 고리 방향을 이어서 비틀리지 않게 합니다."""
    P = np.asarray(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    n0 = np.cross(T[0], [0, 1.0, 0]); n0 /= np.linalg.norm(n0); rings = []; nrm = n0
    for i in range(len(P)):
        nrm = nrm - T[i] * np.dot(nrm, T[i]); nrm /= np.linalg.norm(nrm); bn = np.cross(T[i], nrm)
        ang = np.linspace(0, 2 * np.pi, sides, endpoint=False) + np.pi / sides
        rings.append([P[i] + r * (np.cos(a) * nrm + np.sin(a) * bn) for a in ang])
    for i in range(len(P) - 1):
        for j in range(sides):
            m.quad(rings[i][j], rings[i][(j + 1) % sides], rings[i + 1][(j + 1) % sides], rings[i + 1][j], col)

def hull(lo, hi, col, top=None, bottom=True):
    for j in range(4): m.quad(lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j], col)
    m.quad(*hi, top or col)
    if bottom: m.quad(*lo, col)
def rect(s, t, y, ds, dt):
    return [W(s - ds / 2, t - dt / 2, y), W(s + ds / 2, t - dt / 2, y), W(s + ds / 2, t + dt / 2, y), W(s - ds / 2, t + dt / 2, y)]

def octo(s, t, y, ds, dt, ch=0.24):
    """모서리를 깎은 네모(팔각) 단면. ch = 짧은 변에 대한 깎는 비율."""
    a, b = ds / 2, dt / 2; c = min(a, b) * 2 * ch
    pts = [(a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b), (a, -b + c)]
    return [W(s + u, t + v, y) for u, v in pts]
def oloft(secs, col, cap=True):
    """secs = [(s, t, y, ds, dt), ...] 팔각 단면을 이어 기둥을 만듭니다."""
    R = [octo(*q) for q in secs]
    for i in range(len(R) - 1):
        for j in range(8): m.quad(R[i][j], R[i][(j + 1) % 8], R[i + 1][(j + 1) % 8], R[i + 1][j], col)
    if cap:
        cen = np.mean(R[-1], axis=0)
        for j in range(8): m.tri(cen, R[-1][j], R[-1][(j + 1) % 8], col)

def sring(s, y, a, b, n=20, p=4.0):
    """둥근 네모(초타원) 고리. a = 다리 방향 반지름, b = 가로 방향 반지름."""
    th = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n
    c, si = np.cos(th), np.sin(th)
    return [W(s + a * np.sign(x) * abs(x) ** (2 / p), b * np.sign(z) * abs(z) ** (2 / p), y) for x, z in zip(c, si)]
def loft(rings, cols, cap=None):
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]; n = len(r0)
        for j in range(n): m.quad(r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j], cols[i])
    if cap is not None:
        r = rings[-1]; cen = np.mean(r, axis=0)
        for j in range(len(r)): m.tri(cen, r[j], r[(j + 1) % len(r)], cap)

# ── 트러스 (워런 + 수직재) ────────────────────────────────────────────────
K0, K1 = int(round(GIRDER_L / PANEL)), int(round(GIRDER_U / PANEL))   # 마디 번호 범위 (-82 … 92)
def node(k, sg, top):
    s = k * PANEL; return W(s, sg * TRUSS_T, (TOP_CH if top else BOT_CH) + crest(s))
for sg in (-1, 1):
    for k in range(K0, K1, 3):                                            # 위·아래 현재(세 칸씩)
        k2 = min(k + 3, K1)
        bar(node(k, sg, True), node(k2, sg, True), 1.3, 1.5, C["truss"], side=SV)
        bar(node(k, sg, False), node(k2, sg, False), 1.3, 1.6, C["truss"], side=SV)
    for k in range(K0, K1 + 1):                                           # 수직재
        bar(node(k, sg, False), node(k, sg, True), 0.9, 0.75, C["truss2"], side=SV)
    for k in range(K0, K1):                                               # 사재: /\/\
        a, b = (node(k, sg, False), node(k + 1, sg, True)) if k % 2 == 0 else (node(k, sg, True), node(k + 1, sg, False))
        bar(a, b, 1.0, 0.95, C["truss"], side=SV)
for k in range(K0, K1 + 1, 4):                                            # 아래층을 받치는 가로보(밑에서 보임)
    s = k * PANEL; bar(W(s, -TRUSS_T, BOT_CH - 0.3 + crest(s)), W(s, TRUSS_T, BOT_CH - 0.3 + crest(s)), 0.8, 1.2, C["truss2"], side=AV)

# ── 위층·아래층 바닥 ───────────────────────────────────────────────────────
def deck_strip(s0, s1, y_top, half, thick, col_top, col_side, col_bot, pf=vy):
    y0, y1 = y_top + pf(s0), y_top + pf(s1)
    m.quad(W(s0, -half, y0), W(s1, -half, y1), W(s1, half, y1), W(s0, half, y0), col_top)
    m.quad(W(s0, -half, y0 - thick), W(s1, -half, y1 - thick), W(s1, half, y1 - thick), W(s0, half, y0 - thick), col_bot)
    for t in (-half, half):
        m.quad(W(s0, t, y0 - thick), W(s1, t, y1 - thick), W(s1, t, y1), W(s0, t, y0), col_side)
def line(s0, s1, t, y_top, w, col, pf=vy):
    y0, y1 = y_top + pf(s0) + 0.12, y_top + pf(s1) + 0.12          # 멀리서 노면과 깜빡이지 않게 띄움
    m.quad(W(s0, t - w / 2, y0), W(s1, t - w / 2, y1), W(s1, t + w / 2, y1), W(s0, t + w / 2, y0), col)

def edges(a, b, step=37.5):                                          # 37.5 m 이하로(bake 가 더 잘게 나누지 않는 길이)
    return np.linspace(a, b, max(1, int(np.ceil((b - a) / step - 1e-9))) + 1)
ss = np.unique(np.round(np.concatenate([edges(U_LO, GIRDER_L), edges(GIRDER_L, GIRDER_U), edges(GIRDER_U, U_HI)]), 3))
def road_top(s0, s1):
    """위층 노면 위: 난간·중앙분리대·차선. 다리와 끝의 성토 길에 함께 씁니다."""
    for t in (-DECK_H + 0.25, DECK_H - 0.25):                                                  # 난간
        bar(W(s0, t, Y_ROAD + 0.55 + vy(s0)), W(s1, t, Y_ROAD + 0.55 + vy(s1)), 0.45, 1.1, C["parapet"], side=SV, bottom=False)
    bar(W(s0, 0, Y_ROAD + 0.45 + vy(s0)), W(s1, 0, Y_ROAD + 0.45 + vy(s1)), 0.8, 0.9, C["median"], side=SV, bottom=False)   # 중앙분리대
    for t in (-1.0, 1.0): line(s0, s1, t * 1.25, Y_ROAD, 0.25, C["yellow"])
    for t in (-1.0, 1.0): line(s0, s1, t * 16.4, Y_ROAD, 0.25, C["lane"])
    for t in (-12.4, -8.8, -5.2, 5.2, 8.8, 12.4):                                              # 차선(8 m 칠하고 12 m 띄움)
        if abs(t) == 12.4: line(s0, s1, t, Y_ROAD, 0.2, C["lane"]); continue
        for d0 in np.arange(2.0, s1 - s0 - 7.99, 20.0): line(s0 + d0, s0 + d0 + 8, t, Y_ROAD, 0.2, C["lane"])
for s0, s1 in zip(ss[:-1], ss[1:]):
    deck_strip(s0, s1, Y_ROAD, DECK_H, 0.8, C["asphalt"], C["parapet"], C["under"])           # 위층
    road_top(s0, s1)
    truss = GIRDER_L - 0.1 <= s0 and s1 <= GIRDER_U + 0.1
    deck_strip(s0, s1, Y_LOW, TRUSS_T - 0.65 if truss else 15.0, 0.6, C["asphalt2"], C["truss2"], C["under"], pf=vyl)   # 아래층
    line(s0, s1, 0, Y_LOW, 8.6, C["bed"], pf=vyl)                                             # 가운데 철길(2선)
    if not truss:                                                                            # 양 끝 강상형(상자형 강철 거더)
        for y_top, th, half, pf in ((Y_ROAD, 0.8, 12.0, vy), (Y_LOW, 0.6, 11.0, vyl)):
            y0, y1 = y_top - th + pf(s0), y_top - th + pf(s1); dep = min(2.6, max(0.0, min(y0, y1) - 0.4))
            if dep < 0.6: continue                                                            # 땅에 닿는 끝에서는 생략
            for t, tb in ((-half, -half + 1.8), (half, half - 1.8)):
                m.quad(W(s0, t, y0), W(s1, t, y1), W(s1, tb, y1 - dep), W(s0, tb, y0 - dep), C["girder"])
            m.quad(W(s0, -half + 1.8, y0 - dep), W(s1, -half + 1.8, y1 - dep), W(s1, half - 1.8, y1 - dep), W(s0, half - 1.8, y0 - dep), C["truss2"])
        for t in (-15.4, 15.4):                                                              # 아래층 난간
            bar(W(s0, t, Y_LOW + 0.5 + vyl(s0)), W(s1, t, Y_LOW + 0.5 + vyl(s1)), 0.4, 1.0, C["parapet"], side=SV, bottom=False)

# 양 끝: 낮은 교대 + 흙을 쌓은 길(성토). 아래층(철길·도로)은 교대 앞면의 통로로 들어갑니다.
EARTH, GRAVEL = hexcol("#a9ae8c"), hexcol("#bdb8a6")
for side in (-1, 1):
    se = DESC[side][1]; d = float(side); yt = Y_ROAD + vy(se); yl = Y_LOW + vyl(se)
    sm = se + d * 2.0
    hull(rect(sm, 0, -1.0, 7.4, 41.0), rect(sm, 0, 0.4, 7.4, 41.0), C["conc3"])                          # 기초
    for sg in (-1, 1):                                                                               # 몸체: 양옆 벽 + 통로 위 보
        hull(rect(sm, sg * 16.7, 0.4, 6.0, 4.2), rect(sm, sg * 16.7, yt - 0.9, 6.0, 4.2), C["conc"], bottom=False)
    hull(rect(sm, 0, yt - 4.0, 6.0, 29.2), rect(sm, 0, yt - 0.9, 6.0, 29.2), C["conc"])
    hull(rect(sm, 0, yt - 0.9, 6.6, 38.2), rect(sm, 0, yt - 0.04, 6.6, 38.2), C["conc2"], top=C["asphalt"], bottom=False)
    # 아래층이 성토 밑 통로로 이어짐: 통로 벽·천장, 20 m 더 들어간 노면·철길, 안쪽 끝은 어두운 회색
    s0_, s1_ = se - d * 1.0, se + d * 21.0; yc = yt - 4.0
    for tw in (-14.6, 14.6): m.quad(W(s0_, tw, yl - 0.6), W(s1_, tw, yl - 0.6), W(s1_, tw, yc), W(s0_, tw, yc), C["conc2"])
    m.quad(W(s0_, -14.6, yc), W(s1_, -14.6, yc), W(s1_, 14.6, yc), W(s0_, 14.6, yc), C["conc3"])
    m.quad(W(se, -14.6, yl), W(s1_, -14.6, yl), W(s1_, 14.6, yl), W(se, 14.6, yl), C["asphalt2"])
    m.quad(W(se, -4.3, yl + 0.12), W(s1_, -4.3, yl + 0.12), W(s1_, 4.3, yl + 0.12), W(se, 4.3, yl + 0.12), C["bed"])
    m.quad(W(s1_, -14.6, yl - 0.6), W(s1_, 14.6, yl - 0.6), W(s1_, 14.6, yc), W(s1_, -14.6, yc), hexcol("#4a4e52"))
    # 성토: 처음 14 m 는 콘크리트 날개벽(곧게 선 옆면), 그 뒤로 비탈(1:1.5)이 차츰 벌어짐
    s_b = se + d * 5.0; L = emb_len(side)
    xs = [x for x in (0.0, 14.0, 34.0, 62.0, 92.0, 120.0) if x < L - 8] + [L]
    rings = []
    for x in xs:
        s = s_b + d * x; h = max(0.4, Y_ROAD + vy(s)); sp = 1.5 * h * min(1.0, max(0.0, (x - 14.0) / 20.0))
        if x >= L - 1e-6: h, sp = 0.4, 0.6                                                           # 끝: 0.4 m 높이, 좁은 비탈
        rings.append((s, h, sp))
    for (sa, ha, pa), (sb_, hb, pb), x0 in zip(rings[:-1], rings[1:], xs[:-1]):
        lo_, hi_ = (sa, sb_) if sa < sb_ else (sb_, sa)
        m.quad(W(sa, -17.5, ha - 0.02), W(sb_, -17.5, hb - 0.02), W(sb_, 17.5, hb - 0.02), W(sa, 17.5, ha - 0.02), C["asphalt"])
        for sg in (-1, 1):
            m.quad(W(sa, sg * 17.5, ha - 0.02), W(sb_, sg * 17.5, hb - 0.02), W(sb_, sg * 18.8, hb - 0.1), W(sa, sg * 18.8, ha - 0.1), GRAVEL)
            m.quad(W(sa, sg * 18.8, ha - 0.1), W(sb_, sg * 18.8, hb - 0.1), W(sb_, sg * (18.8 + pb), 0.0), W(sa, sg * (18.8 + pa), 0.0), C["conc"] if x0 < 13 else EARTH)
        road_top(lo_, hi_)
    s_e, h_e, p_e = rings[-1]                                                                        # 성토 끝: 낮은 끝면으로 닫음
    m.quad(W(s_e, -18.8 - p_e, 0.0), W(s_e, 18.8 + p_e, 0.0), W(s_e, 18.8, h_e - 0.1), W(s_e, -18.8, h_e - 0.1), EARTH)
    for sg in (-1, 1):                                                                               # 날개벽 머리
        bar(W(s_b, sg * 18.8, yt - 0.2), W(s_b + d * 14.0, sg * 18.8, Y_ROAD + vy(s_b + d * 14.0) - 0.2), 0.7, 0.6, C["conc2"], side=SV)

# 가로등 (양쪽, 50 m 마다 엇갈려)
for sg in (-1, 1):
    for s in np.arange(U_LO + 20 + (30 if sg > 0 else 0), U_HI - 10, 60.0):
        if abs(s) < ANCHOR_S + 6: continue                                     # 현수교 구간은 케이블과 겹치므로 가운데 분리대에 둠(아래)
        y = Y_ROAD + vy(s); t = sg * (DECK_H - 0.25)
        bar(W(s, t, y + 1.1), W(s, t, y + 11.0), 0.32, 0.32, C["pole"], side=SV)
        bar(W(s, t, y + 10.9), W(s, t - sg * 2.6, y + 11.3), 0.22, 0.22, C["pole"])
        bar(W(s, t - sg * 2.4, y + 11.05), W(s, t - sg * 3.4, y + 11.05), 0.55, 0.3, C["lamp"])
for s in np.arange(-ANCHOR_S + 25, ANCHOR_S - 10, 50.0):                     # 현수교 구간: 중앙분리대 위 양팔 가로등
    if abs(abs(s) - TOWER_S) < 12: continue
    y = Y_ROAD + crest(s)
    bar(W(s, 0, y + 0.9), W(s, 0, y + 11.0), 0.34, 0.34, C["pole"], side=SV)
    for sg in (-1, 1):
        bar(W(s, 0, y + 10.9), W(s, sg * 2.6, y + 11.3), 0.22, 0.22, C["pole"])
        bar(W(s, sg * 2.4, y + 11.05), W(s, sg * 3.4, y + 11.05), 0.55, 0.3, C["lamp"])

# ── 교각 ──────────────────────────────────────────────────────────────────
def flared_pier(s, a_top, b_top, a_bot, b_bot, flare=0.68):
    top = BOT_CH - 0.8 + crest(s); yb = -1.0
    yf = top - flare * (top - yb)
    rings = [sring(s, yb, a_bot, b_bot, n=16), sring(s, yf, a_bot, b_bot, n=16)]
    cols = [C["conc"]]
    for u in (0.2, 0.4, 0.58, 0.72, 0.84, 0.93, 1.0):                                         # 위로 갈수록 나팔처럼 벌어짐
        f = u ** 1.9; rings.append(sring(s, yf + u * (top - 0.9 - yf), a_bot + (a_top - a_bot) * f, b_bot + (b_top - b_bot) * f, n=16)); cols.append(C["conc"])
    rings.append(sring(s, top, a_top, b_top, n=16)); cols.append(C["conc2"])
    loft(rings, cols, cap=C["conc2"])
    for t in (-TRUSS_T, TRUSS_T): m.box(tuple(W(s, t, top)), (2.4, 0.5, 2.4), C["truss2"])          # 받침

for k in range(1, 12):
    for sg in (-1, 1):
        s = sg * (ANCHOR_S + 125.0 * k)
        if s < GIRDER_L - 1 or s > GIRDER_U + 1: continue                                      # 양 끝(-1025, 1150)은 트러스와 강상형이 만나는 곳
        flared_pier(s, 6.3, 16.6, 3.6, 10.0)
for sg in (-1, 1): flared_pier(sg * ANCHOR_S, 7.5, 17.6, 5.0, 12.0, flare=0.55)               # 케이블을 묶는 옆 경간 끝 교각(더 큼)

# 양 끝 강상형 구간: 위·아래층을 함께 받치는 2층 문형 교각(끝으로 갈수록 낮아짐)
for s in np.concatenate([np.arange(GIRDER_L - 61.0, U_LO + 30, -61.0), np.arange(GIRDER_U + 61.0, U_HI - 30, 61.0)]):
    yu = Y_ROAD - 0.8 - 2.6 + vy(s); ylo = Y_LOW - 0.6 + vyl(s)
    for t in (-18.6, 18.6):
        hull(rect(s, t, -1.0, 4.4, 3.8), rect(s, t, 0.5, 4.4, 3.8), C["conc"])                          # 낮은 기초
        oloft([(s, t, 0.5, 3.0, 2.6), (s, t, yu, 2.5, 2.1)], C["conc"])                                 # 모서리 깎은 기둥(위로 가늘어짐)
    hc = min(2.6, yu - (ylo + 0.6 + 1.0 + 4.0))                                                    # 아래층 차가 지나갈 높이는 남김
    if hc >= 0.9: hull(rect(s, 0, yu - hc, 2.6, 33.0), rect(s, 0, yu, 3.0, 40.4), C["conc2"])     # 가로보: 아래가 좁은 사다리꼴
    else:
        for sg in (-1, 1): hull(rect(s, sg * 17.2, yu - 1.4, 2.8, 5.6), rect(s, sg * 17.2, yu, 3.0, 6.0), C["conc2"])
    top = ylo - min(2.6, ylo - 0.4); bot = max(0.4, top - 2.6)
    if top - bot > 0.5: hull(rect(s, 0, bot, 2.6, 33.0), rect(s, 0, top, 3.0, 40.4), C["conc2"])

# ── 주탑 (다이아몬드형, 하얀 강철) ───────────────────────────────────────────
def leg_t(y):
    """주탑 다리 가운데의 가로 위치: 기초(7 m) 14 → 상판 위(39 m) 21.5 → 꼭대기(99 m) 1.6"""
    if y <= 39.0: return 14.0 + (21.5 - 14.0) * (y - 7.0) / 32.0
    return 21.5 + (1.6 - 21.5) * (y - 39.0) / 60.0
def leg_sz(y):
    f = (y - 7.0) / 92.0; return 4.6 - 1.6 * f, 3.8 - 1.2 * f      # (다리 방향, 가로 방향): 높이의 1/25 쯤으로 가늘게
for ts in (-TOWER_S, TOWER_S):
    hull(rect(ts, 0, -1.0, 30.0, 52.0), rect(ts, 0, 3.6, 30.0, 52.0), C["cap"], top=hexcol("#d3cfc5"))   # 물 위 기초판
    for j in range(5):                                                                           # 기초판 가장자리 받침 기둥
        for sgt in (-1, 1):
            m.cyl((W(ts - 12 + j * 6, sgt * 24.5, 0)[0], W(ts - 12 + j * 6, sgt * 24.5, 0)[2]), 0.9, 0.9, -1.0, 0.4, C["conc3"], seg=8, cap=False)
    for sg in (-1, 1):
        hull(rect(ts, sg * 14.0, 3.6, 8.6, 7.4), rect(ts, sg * 14.0, 7.0, 6.8, 5.8), hexcol("#dcd7cd"))   # 다리 받침(밝은 콘크리트)
        ys = [7.0, 23.0, 39.0, 60.0, 80.0, 99.0]
        oloft([(ts, sg * leg_t(y), y) + leg_sz(y) for y in ys], C["tower"], cap=False)
    # 트러스를 받치는 아래 가로보
    yb = BOT_CH - 0.8; tb = leg_t(yb)
    hull(rect(ts, 0, yb - 3.4, 5.2, 2 * tb), rect(ts, 0, yb, 5.2, 2 * tb), C["tower2"])
    # 두 다리가 만나는 꼭대기 안쪽은 뾰족한 V 가 아니라 둥근 아치(사진에서 '∩' 처럼 보임)
    # 다리 안쪽 모서리 선(t_e = 0 이 되는 높이 y0, 기울기 각 al)에 접하는 반지름 6 m 원으로 꼭대기를 둥글게 채움
    leg_y = lambda t: 39.0 + (21.5 - abs(t)) / 19.9 * 60.0                      # 다리 가운데 선의 높이
    t_e = lambda y: leg_t(y) - leg_sz(y)[1] / 2
    al = np.arctan((t_e(60.0) - t_e(90.0)) / 30.0); y0 = 90.0 + t_e(90.0) / np.tan(al); R = 6.0
    yc = y0 - R / np.sin(al)
    th = np.linspace(np.pi - al, al, 13); at = R * np.cos(th); ay = yc + R * np.sin(th)
    for i in range(12):
        q = [(at[i], ay[i]), (at[i + 1], ay[i + 1]), (at[i + 1], min(97.6, leg_y(at[i + 1]))), (at[i], min(97.6, leg_y(at[i])))]
        for ds in (-1.45, 1.45): m.quad(*[W(ts + ds, t, y) for t, y in q], C["tower"])
        m.quad(W(ts - 1.45, at[i], ay[i]), W(ts + 1.45, at[i], ay[i]), W(ts + 1.45, at[i + 1], ay[i + 1]), W(ts - 1.45, at[i + 1], ay[i + 1]), C["tower2"])
    # 다리(3 m)에서 머리 블록(4.5 m)으로 넘어가는 나팔 이음
    hull(rect(ts, 0, 94.4, 3.1, 7.2), rect(ts, 0, 97.5, 4.5, 7.2), C["tower"], bottom=False)
    # 꼭대기 머리: 곧게 선 네모 블록 + 살짝 내민 납작한 갓, 케이블이 들어가는 자리엔 새들 덮개
    hull(rect(ts, 0, 97.5, 4.5, 7.2), rect(ts, 0, 106.2, 4.5, 7.2), C["tower"], bottom=True)
    hull(rect(ts, 0, 106.2, 5.3, 8.0), rect(ts, 0, TOWER_TOP, 5.3, 8.0), C["tower2"], top=C["tower"])
    for sg in (-1, 1):                                                          # 새들 덮개: 케이블이 머리 블록으로 들어가는 자리, 케이블 기울기를 따름
        for d in (-1, 1):
            secs = []                                                               # 바깥으로 갈수록 가늘고, 윗모서리는 깎아 둥글게
            for u, hw, hh in ((1.9, 1.05, 1.35), (2.9, 0.95, 1.2), (3.8, 0.75, 0.95)):
                sc = ts + d * u; yq, tq = cable_pt(sc); tq *= sg
                secs.append([W(sc, tq + a_ * hw, yq + b_ * hh) for a_, b_ in ((-1, -1), (1, -1), (1, 0.3), (0.55, 1), (-0.55, 1), (-1, 0.3))])
            loft(secs, [C["tower2"], C["tower2"]], cap=C["tower"])
    m.box(tuple(W(ts, 0, TOWER_TOP)), (0.6, 0.5, 0.6), C["red"])                                 # 항공 장애등

# ── 다리 위 차와 아래층 공항철도 ─────────────────────────────────────────────
YAW = np.arctan2(AXIS[1], AXIS[0])
CARC = [hexcol(c) for c in ("#f4f4f2", "#f4f4f2", "#2b2d31", "#b8bcc0", "#c8352f", "#2f5fa8", "#e9e2d0", "#6f7479")]
def car(s, t, y, col, kind=0):
    if kind == 0:
        m.box(tuple(W(s, t, y + 0.25)), (4.6, 0.85, 1.85), col, yaw=YAW); m.box(tuple(W(s + 0.2, t, y + 1.1)), (2.5, 0.55, 1.65), hexcol("#36414b"), yaw=YAW)
    else:                                                                       # 트럭: 짐칸 + 운전칸(앞유리)
        m.box(tuple(W(s - 1.6, t, y + 0.6)), (8.6, 3.0, 2.5), col, yaw=YAW)
        m.box(tuple(W(s + 4.3, t, y + 0.5)), (2.4, 2.5, 2.4), hexcol("#e8eaec"), yaw=YAW)
        m.box(tuple(W(s + 4.45, t, y + 1.9)), (2.2, 0.9, 2.44), hexcol("#36414b"), yaw=YAW)
        m.box(tuple(W(s, t, y)), (11.0, 0.6, 2.2), hexcol("#3a3c3f"), yaw=YAW)
for i in range(60):
    s = rng.uniform(U_LO + 15, U_HI - 15); lane = rng.integers(0, 3); sg = rng.choice((-1, 1))
    car(s, sg * (3.4 + 3.6 * lane), Y_ROAD + vy(s), CARC[rng.integers(len(CARC))], kind=1 if rng.random() < 0.12 else 0)
for i in range(12):
    s = rng.uniform(U_LO + 15, U_HI - 15); sg = rng.choice((-1, 1)); lane = rng.integers(0, 2)
    car(s, sg * (7.6 + 3.6 * lane), Y_LOW + vyl(s), CARC[rng.integers(len(CARC))])
# 공항철도 열차(6량, 흰 차체에 파란 띠)
for j in range(6):
    s0 = -40.0 + j * 20.0; y = Y_LOW + crest(s0) + 0.6                        # 19.6 m 차량 + 0.4 m 틈
    m.box(tuple(W(s0, -2.2, y)), (19.6, 3.4, 3.1), hexcol("#eef1f3"), yaw=YAW)
    m.box(tuple(W(s0, -2.2, y + 1.55)), (19.0, 0.9, 3.16), hexcol("#27313b"), yaw=YAW)     # 어두운 창문 띠
    m.box(tuple(W(s0, -2.2, y + 0.5)), (19.0, 0.4, 3.16), hexcol("#1f6fc0"), yaw=YAW)

for sg in (-1, 1):                                                                              # 케이블 정착부(옆 경간 끝 상판 위)
    for se in (-ANCHOR_S, ANCHOR_S):
        d = -np.sign(se); y = Y_ROAD + crest(se); ya = Y_ROAD + crest(ANCHOR_S) + 1.3
        hull(rect(se + d * 3.0, sg * 17.0, y, 9.0, 2.6), rect(se + d * 1.5, sg * 17.0, ya + 0.9, 3.6, 2.2), C["tower"], bottom=False)

M_MAIN = m; m = Mesh()
# ── 케이블 (3차원) 과 행어 ───────────────────────────────────────────────────
cs = np.concatenate([np.linspace(-ANCHOR_S, -TOWER_S, 17), np.linspace(-TOWER_S, TOWER_S, 41)[1:], np.linspace(TOWER_S, ANCHOR_S, 17)[1:]])
for sg in (-1, 1):
    pts = []
    for s in cs:
        y, t = cable_pt(s); pts.append(W(s, sg * t, y))
    tube(pts, 0.55, C["cable"], sides=10)
    for k in range(-21, 22):                                                                    # 행어: 트러스 마디마다
        s = k * PANEL
        if abs(abs(s) - TOWER_S) < 1: continue
        y, t = cable_pt(s); yd = Y_ROAD + crest(s) + 1.1
        if y - yd < 0.8: continue
        bar(W(s, sg * t, y), W(s, sg * TC_LOW, yd), 0.46, 0.46, C["hanger"])

from glbkit import save_parts
import os; os.environ.setdefault("GLB_BAKE_LMAX", "38")   # 케이블 조각이 너무 잘게 나뉘지 않게(다리 전체 길이 기준 값)
# 케이블·행어는 따로 저장해요: 함께 그늘을 구우면 가는 케이블이 상판에 굵은 그늘 띠를 남기기 때문이에요.
save_parts([("bridge", "bridge", M_MAIN, (0, 0, 0), 0.0, None), ("cables", "cables", m, (0, 0, 0), 0.0, None)],
           sys.argv[1] if len(sys.argv) > 1 else "yeongjong-bridge.glb", "yeongjong-bridge")
