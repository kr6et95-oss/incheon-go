"""아트센터 인천 콘서트홀 안 — 친구들과 함께 걸어 다니며 영상·작품을 감상하는 공간. 코드로 만든 모델 (AI 생성 아님, 2026-12-07)

사진을 보고 어림했어요(설계사 디자인캠프문박 디엠피가 공개한 콘서트홀 사진 — 월간 SPACE 2018년 1월호, 개관 기사 사진들):
 - 무대를 둘러싼 계단식 '빈야드' 객석: 1층 객석(통로 둘) + 양옆 여러 높이의 테라스 + 뒤쪽 발코니 2단 + 무대 뒤 합창석
 - 물결치는 세로 나무 루버 벽(밝은 단풍나무색), 흰 물결 천장과 둥글게 이어지는 빛 줄, 천장의 작은 다운라이트
 - 무대 위에 매달린 조명 막대와 가운데 스피커, 무대 뒤 파이프 오르간
 - 게임에서는 오르간 앞에 큰 스크린을 내려 영상·그림을 띄워요(스크린은 hall-3d.js 가 그립니다)
치수·좌석 수(약 1,900석, 실제 1,727석)는 사진을 보고 잡은 어림값이에요.

실행: python tools/make_art_hall.py assets/art-center/hall.glb
  → hall.glb  : 'shell'(벽·객석·무대·오르간, 위가 열린 채로 그늘을 구워 위에서 빛이 내리는 느낌) + 'ceiling'(천장·매단 조명) 두 조각
  → hall.json : 걸을 수 있는 곳(0.5 m 칸 높이), 카메라가 들어가면 안 되는 높이, 좌석 위치·방향, 스크린·액자 자리, 빛 줄, 다운라이트
좌표: 미터. 무대를 바라볼 때 x = 오른쪽, y = 위, z = 뒤쪽(무대는 -z 쪽).
"""
import sys, os, json, base64, math
import numpy as np
from glbkit import Mesh, hexcol, mix, save_parts

OUT = sys.argv[1] if len(sys.argv) > 1 else "hall.glb"
rng = np.random.default_rng(20261207)

def tone(c, k):
    """k > 0 밝게, k < 0 어둡게"""
    return mix(c, [1, 1, 1], k) if k > 0 else mix(c, [0, 0, 0], -k)

C = hexcol
WOOD = C("#e4bf8e"); WOOD_SIDE = C("#c59866"); WOOD_BACK = C("#8f6b4a"); WOOD_LT = C("#e8c99c"); WOOD_CAP = C("#e2bf8f")
FLOOR = C("#c39a69"); FLOOR2 = C("#b98f5f"); STAGE = C("#ddb987"); STAGE_FACE = C("#8c6644")
SEAT = C("#878a90"); SEAT_TOP = C("#979aa0"); SEAT_BACK = C("#6d6762"); ARM = C("#4a4440")
WHITE = C("#f2ede5"); WHITE2 = C("#e4ddd1"); WHITE3 = C("#d9d0c3")
RAIL = C("#2e2a27"); DARK = C("#221f1d"); DOOR = C("#694830"); EXIT = C("#47c46a")
PIPE = C("#d6d8d7"); PIPE2 = C("#c4c7c7"); PIPE_MOUTH = C("#7e8283"); ORGAN = C("#c39563"); ORGAN_DK = C("#9a7148")
TRUSS = C("#2b2b2d"); LAMP = C("#3c3c3f"); LENS = C("#f7f1dc")

PR = np.array([0.0, -36.0])          # 객석 줄이 둘러싼 중심(무대 뒤). 모든 테라스 줄이 이 점을 향한 호예요.
CCH = np.array([0.0, -10.0])         # 합창석 줄의 중심(객석 쪽)
CS, RS = np.array([0.0, -32.44]), 16.94   # 무대 앞 가장자리 호
STAGE_Y = 1.0
SEAT_W = 0.53

def pol(r, th, F=PR):
    return (F[0] + r * math.sin(th), F[1] + r * math.cos(th))

def polar_of(x, z, F=PR):
    dx, dz = x - F[0], z - F[1]
    return math.hypot(dx, dz), math.atan2(dx, dz)

def V(x, y, z): return np.array([x, y, z], float)

# ── 홀 바깥 벽(평면): 객석 쪽은 PR 둘레 반지름 표, 무대 뒤는 오르간을 감싸는 선 ─────────────
_ENV_T = [(0, 48.5), (0.2, 48.0), (0.34, 46.6), (0.45, 44.6), (0.5, 43.2), (0.56, 41.2), (0.64, 38.6), (0.72, 35.9),
          (0.8, 33.4), (0.88, 31.3), (0.95, 29.9), (1.05, 27.9), (1.2, 25.6), (1.35, 23.7), (1.45, 22.5), (1.6, 21.5)]
_th_d = np.linspace(0, 1.6, 321)
_r_d = np.interp(_th_d, [t for t, _ in _ENV_T], [r for _, r in _ENV_T])
for _ in range(6):                                   # 표 사이 꺾임을 부드럽게
    _r_d[1:-1] = (_r_d[:-2] + 2 * _r_d[1:-1] + _r_d[2:]) / 4
def renv(th): return float(np.interp(abs(th), _th_d, _r_d))

def chaikin(pts, n=3, closed=False):
    P = np.asarray(pts, float)
    for _ in range(n):
        Q = []
        rng_ = range(len(P)) if closed else range(len(P) - 1)
        if not closed: Q.append(P[0])
        for i in rng_:
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        if not closed: Q.append(P[-1])
        P = np.array(Q)
    return P

TH_END = 1.45
arc = [pol(renv(t), t) for t in np.linspace(-TH_END, TH_END, 291)]
_end = chaikin([arc[-1], (20.2, -36.0), (15.0, -38.6), (8.0, -39.7), (0.0, -40.0)], 3)
right_end = [tuple(p) for p in _end[1:]]
left_end = [(-x, z) for x, z in reversed(right_end[:-1])]
ENV = np.array(arc + right_end + left_end)          # 닫힌 선 (마지막 → 처음)

def in_poly(px, pz, poly):
    """짝홀 규칙. px, pz 는 배열."""
    x, z = poly[:, 0], poly[:, 1]; x2, z2 = np.roll(x, -1), np.roll(z, -1)
    inside = np.zeros(np.shape(px), bool)
    for a, b, c, d in zip(x, z, x2, z2):
        cond = ((b > pz) != (d > pz))
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = a + (pz - b) * (c - a) / (d - b)
        inside ^= cond & (px < xc)
    return inside

def ray_poly(Q, d, poly):
    """Q 에서 d 쪽으로 쏜 반직선이 닫힌 선과 만나는 가장 먼 거리."""
    A = poly; B = np.roll(poly, -1, axis=0); E = B - A
    den = d[0] * E[:, 1] - d[1] * E[:, 0]
    W = A - Q
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (W[:, 0] * E[:, 1] - W[:, 1] * E[:, 0]) / den
        s = (W[:, 0] * d[1] - W[:, 1] * d[0]) / den
    ok = (np.abs(den) > 1e-12) & (s >= -1e-9) & (s <= 1 + 1e-9) & (t > 0)
    return float(t[ok].max())

# ── 천장 높이: 가운데가 높고 옆·뒤·무대 위로 낮아지며, 무대 뒤 Q 를 둘러싼 물결 띠가 계단처럼 이어져요 ──────
QC = np.array([0.0, -30.0]); NB = 7; STEP_H = 0.62
def y_base(x, z):
    return 20.2 - 2.8 * (x / 24.0) ** 2 - 0.11 * max(0.0, z + 2.0) - 1.7 * max(0.0, (-26.0 - z) / 8.0)
def ceil_y(u, f, x, z):
    cove = 2.5 * max(0.0, (u - 0.84) / 0.16) ** 2
    return y_base(x, z) - STEP_H * f - cove

def wall_top(x, z): return ceil_y(1.0, 1.0, x, z)

# ── 모양 도우미 ───────────────────────────────────────────────────────────
def quad_c(m, a, b, c, d, col):
    m.quad(V(*a), V(*b), V(*c), V(*d), col)

def box8(m, lo, hi, col, side=None, top=None, bottom=False):
    """lo/hi: 아래·위 네 점 (같은 순서). 옆면·윗면(+아랫면) 을 그립니다."""
    for j in range(4):
        m.quad(lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j], side[j] if isinstance(side, list) else (side or col))
    m.quad(*hi, top or col)
    if bottom: m.quad(*lo, col)

def cyl_seg(m, x, z, y0, y1, r0, r1, col, seg=10):
    a = np.linspace(0, 2 * np.pi, seg + 1)
    for j in range(seg):
        p = [V(x + r0 * math.cos(a[j]), y0, z + r0 * math.sin(a[j])), V(x + r0 * math.cos(a[j + 1]), y0, z + r0 * math.sin(a[j + 1])),
             V(x + r1 * math.cos(a[j + 1]), y1, z + r1 * math.sin(a[j + 1])), V(x + r1 * math.cos(a[j]), y1, z + r1 * math.sin(a[j]))]
        m.quad(*p, col)

FIN_COUNT = [0]
def fin_wall(m, pts, ylo, yhi, toward, sp=0.27, fw=0.075, dmin=0.05, dmax=0.22, ns=3, ph=0.0, col=None, back=None, cap=True):
    """물결치는 세로 나무 루버 벽. pts=[(x,z),...] 선, ylo/yhi = 점마다 아래·위 높이(숫자 또는 목록).
    toward=(x,z): 루버가 튀어나올 쪽(보는 사람 쪽)에 있는 점, 또는 'left'/'right' 같은 대신 함수 f(px,pz)->(nx,nz)."""
    pts = np.asarray(pts, float); n = len(pts)
    ylo = np.full(n, ylo, float) if np.isscalar(ylo) else np.asarray(ylo, float)
    yhi = np.full(n, yhi, float) if np.isscalar(yhi) else np.asarray(yhi, float)
    col = col or WOOD; back = back or WOOD_BACK
    seglen = np.hypot(*(pts[1:] - pts[:-1]).T); S = np.concatenate([[0], np.cumsum(seglen)])
    def normal_at(i):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)] if n > 1 else np.array([1.0, 0])
        t = t / max(np.hypot(*t), 1e-9); nn = np.array([-t[1], t[0]])
        mid = pts[i]
        ref = np.array(toward(*mid)) if callable(toward) else np.asarray(toward, float) - mid
        if nn @ ref < 0: nn = -nn
        return nn
    N = np.array([normal_at(i) for i in range(n)])
    # 뒤판
    for i in range(n - 1):
        a, b = pts[i], pts[i + 1]
        if yhi[i] - ylo[i] < 0.02 and yhi[i + 1] - ylo[i + 1] < 0.02: continue
        m.quad(V(a[0], ylo[i], a[1]), V(b[0], ylo[i + 1], b[1]), V(b[0], yhi[i + 1], b[1]), V(a[0], yhi[i], a[1]), back)
    # 루버
    s = sp / 2
    while s < S[-1]:
        i = min(int(np.searchsorted(S, s, side="right")) - 1, n - 2)
        f = (s - S[i]) / max(seglen[i], 1e-9)
        p = pts[i] * (1 - f) + pts[i + 1] * f
        t = (pts[i + 1] - pts[i]) / max(seglen[i], 1e-9)
        nn = N[i] * (1 - f) + N[i + 1] * f; nn /= max(np.hypot(*nn), 1e-9)
        lo = ylo[i] * (1 - f) + ylo[i + 1] * f; hi = yhi[i] * (1 - f) + yhi[i + 1] * f
        if hi - lo > 0.05:
            k = max(1, int(round(ns * min(1.0, (hi - lo) / 2.5))) if ns > 1 else 1)
            ys = np.linspace(lo, hi, k + 1)
            d = dmin + (dmax - dmin) * (0.5 + 0.5 * np.sin(2 * np.pi * s / 2.4 + 1.5 * ys + ph))
            c0 = tone(col, rng.uniform(-0.025, 0.025)); cs = tone(WOOD_SIDE, rng.uniform(-0.02, 0.02))
            L = p - t * fw / 2; R = p + t * fw / 2
            FL = [V(L[0] + nn[0] * dd, yy, L[1] + nn[1] * dd) for dd, yy in zip(d, ys)]
            FR = [V(R[0] + nn[0] * dd, yy, R[1] + nn[1] * dd) for dd, yy in zip(d, ys)]
            BL = [V(L[0], yy, L[1]) for yy in ys]; BR = [V(R[0], yy, R[1]) for yy in ys]
            for j in range(k):
                m.quad(FL[j], FR[j], FR[j + 1], FL[j + 1], c0)
                m.quad(BL[j], FL[j], FL[j + 1], BL[j + 1], cs)
                m.quad(FR[j], BR[j], BR[j + 1], FR[j + 1], cs)
            if cap: m.quad(FL[-1], FR[-1], BR[-1], BL[-1], tone(c0, 0.06))
            FIN_COUNT[0] += 1
        s += sp

def rail_arc(m, pts, ys, h=0.28, post=1.7):
    """얇은 검은 난간: pts 선을 따라 높이 ys(점마다) 위 h 에 가로대, post 간격으로 기둥."""
    pts = np.asarray(pts, float); ys = np.full(len(pts), ys, float) if np.isscalar(ys) else np.asarray(ys, float)
    acc = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        m.beam((a[0], ys[i] + h, a[1]), (b[0], ys[i + 1] + h, b[1]), 0.045, 0.045, RAIL)
        acc += float(np.hypot(*(b - a)))
        if acc > post or i == 0:
            acc = 0.0 if i else acc
            m.beam((a[0], ys[i], a[1]), (a[0], ys[i] + h, a[1]), 0.035, 0.035, RAIL)
    e = pts[-1]; m.beam((e[0], ys[-1], e[1]), (e[0], ys[-1] + h, e[1]), 0.035, 0.035, RAIL)

# ── 좌석 ────────────────────────────────────────────────────────────────
SEATS = []   # [x, 바닥 y, z, 바라보는 방향 yaw, 구역 번호, 줄 반지름(1층만, 아니면 0)]
def seat(m, x, y, z, yaw, last=False):
    fx, fz = math.sin(yaw), math.cos(yaw); rx, rz = -fz, fx      # 앞, 오른쪽
    def P(u, v, h): return V(x + u * rx + v * fx, y + h, z + u * rz + v * fz)
    w = 0.235
    # 방석 (앞이 살짝 높게)
    lo = [P(-w, -0.2, 0.33), P(w, -0.2, 0.33), P(w, 0.27, 0.35), P(-w, 0.27, 0.35)]
    hi = [P(-w, -0.2, 0.43), P(w, -0.2, 0.43), P(w, 0.27, 0.47), P(-w, 0.27, 0.47)]
    box8(m, lo, hi, SEAT, top=SEAT_TOP)
    # 등받이 (뒤로 살짝 누움): 앞면 천, 뒷면 나무 껍질
    lo = [P(-w - 0.01, -0.33, 0.36), P(w + 0.01, -0.33, 0.36), P(w + 0.01, -0.2, 0.36), P(-w - 0.01, -0.2, 0.36)]
    hi = [P(-w + 0.01, -0.46, 1.0), P(w - 0.01, -0.46, 1.0), P(w - 0.01, -0.35, 1.02), P(-w + 0.01, -0.35, 1.02)]
    box8(m, lo, hi, SEAT, side=[SEAT_BACK, SEAT, SEAT, SEAT], top=SEAT_TOP)
    # 팔걸이 (왼쪽, 줄 끝이면 오른쪽도)
    for u in ([-w - 0.035] + ([w + 0.035] if last else [])):
        lo = [P(u - 0.025, -0.3, 0.0), P(u + 0.025, -0.3, 0.0), P(u + 0.025, 0.12, 0.0), P(u - 0.025, 0.12, 0.0)]
        hi = [P(u - 0.03, -0.32, 0.64), P(u + 0.03, -0.32, 0.64), P(u + 0.03, 0.2, 0.64), P(u - 0.03, 0.2, 0.64)]
        box8(m, lo, hi, ARM)

def seat_row(m, F, r, y, th0, th1, zone, margin=0.42, rec_r=0.0, face=None, aisles=()):
    """반지름 r 호 위 th0~th1 에 좌석을 고르게 놓아요. aisles=[(가운데 각, 반폭 m)] 는 비워 둡니다."""
    spans = [(th0 + margin / r, th1 - margin / r)]
    for ac, hw in aisles:
        out = []
        for a, b in spans:
            lo, hi = ac - hw / r, ac + hw / r
            if hi <= a or lo >= b: out.append((a, b)); continue
            if lo > a: out.append((a, lo))
            if hi < b: out.append((hi, b))
        spans = out
    for a, b in spans:
        n = int((b - a) * r / SEAT_W)
        if n < 1: continue
        off = ((b - a) * r - n * SEAT_W) / 2 / r
        for k in range(n):
            th = a + off + (k + 0.5) * SEAT_W / r
            x, z = pol(r, th, F)
            if not in_poly(np.array([x]), np.array([z]), ENV_IN)[0]: continue
            fp = face if face is not None else F
            yaw = math.atan2(fp[0] - x, fp[1] - z)
            seat(m, x, y, z, yaw, last=(k == n - 1))
            SEATS.append([round(x, 2), round(y, 2), round(z, 2), round(yaw, 3), zone, round(rec_r, 3)])

# 안쪽으로 0.45 m 줄인 벽 선(좌석이 벽에 박히지 않게)
def offset_poly(poly, d):
    P = np.asarray(poly); n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        t = c - a; t /= np.hypot(*t); nn = np.array([-t[1], t[0]])
        out.append(b + nn * d)
    out = np.array(out)
    # 안쪽 방향 확인
    cen = P.mean(0)
    if in_poly(np.array([out[0][0]]), np.array([out[0][1]]), P)[0]: return out
    return np.array([b - (o - b) for o, b in zip(out, P)])
ENV_IN = offset_poly(ENV, 0.45)

# ── 구역(블록) 기록: 걸을 곳·카메라 높이 계산에 씁니다 ─────────────────────────────
REGIONS = []   # dict(F, r0, r1, th0, th1, y(r), top(r), kind)

def block(m, name, F, r0, r1, th0, th1, y0, rows, D=0.95, rise=0.42, zone=0, sides=(True, True), para=0.75,
          overhang=None, face=None, fin_ph=0.0, front_lo=0.0, smooth=False):
    """계단식 테라스 한 덩어리. 줄은 F 를 둘러싼 호(반지름 r)이고 좌석은 F 쪽을 봐요.
    r1 은 홀 벽(renv)을 넘지 않게 잘라요(F 가 PR 일 때). overhang=(r_lim, y_soffit): r0~r_lim 아래는 비어 있어요(발코니)."""
    use_env = F is PR
    nseg = max(4, int(abs(th1 - th0) * (r0 + r1) / 2 / 0.9))
    ths = np.linspace(th0, th1, nseg + 1)
    rout = np.array([min(r1, renv(t) - 0.02) if use_env else r1 for t in ths])
    ra = [r0 + 0.25 + k * D for k in range(rows)]
    yk = [y0 + k * rise for k in range(rows)]
    # 디딤판(줄마다) + 맨 뒤는 벽까지 이어진 평평한 곳
    for k in range(rows):
        lo_r = ra[k] if k else r0 + 0.25
        for j in range(nseg):
            hiA = rout[j] if k == rows - 1 else min(ra[k] + D, rout[j])
            hiB = rout[j + 1] if k == rows - 1 else min(ra[k] + D, rout[j + 1])
            if lo_r >= hiA - 0.05 and lo_r >= hiB - 0.05: continue
            hiA, hiB = max(hiA, lo_r), max(hiB, lo_r)
            a, b = pol(lo_r, ths[j], F), pol(lo_r, ths[j + 1], F); c, d = pol(hiB, ths[j + 1], F), pol(hiA, ths[j], F)
            m.quad(V(a[0], yk[k], a[1]), V(b[0], yk[k], b[1]), V(c[0], yk[k], c[1]), V(d[0], yk[k], d[1]), FLOOR2 if k % 2 else FLOOR)
        if k:   # 챌판
            for j in range(nseg):
                if ra[k] >= rout[j] - 0.05 or ra[k] >= rout[j + 1] - 0.05: continue
                a, b = pol(ra[k], ths[j], F), pol(ra[k], ths[j + 1], F)
                m.quad(V(a[0], yk[k - 1], a[1]), V(b[0], yk[k - 1], b[1]), V(b[0], yk[k], b[1]), V(a[0], yk[k], a[1]), WOOD_SIDE)
    # 앞 난간벽: 루버 앞면 + 위 덮개 + 안쪽 면 + 검은 난간
    ytop = y0 + para
    front = [pol(r0, t, F) for t in ths]
    lo_front = overhang[1] - 0.9 if overhang else front_lo
    if smooth:   # 뒤 발코니 앞: 매끈하게 굽은 나무 띠 (사진처럼 아래에 어두운 줄)
        for j in range(nseg):
            a, b = front[j], front[j + 1]
            m.quad(V(a[0], lo_front, a[1]), V(b[0], lo_front, b[1]), V(b[0], lo_front + 0.12, b[1]), V(a[0], lo_front + 0.12, a[1]), WOOD_BACK)
            m.quad(V(a[0], lo_front + 0.12, a[1]), V(b[0], lo_front + 0.12, b[1]), V(b[0], ytop, b[1]), V(a[0], ytop, a[1]), WOOD_LT if j % 2 else tone(WOOD_LT, -0.03))
    else:
        fin_wall(m, front, lo_front, ytop, tuple(F), ph=fin_ph)
    inner = [pol(r0 + 0.25, t, F) for t in ths]
    for j in range(nseg):
        a, b, c, d = front[j], front[j + 1], inner[j + 1], inner[j]
        m.quad(V(a[0], ytop, a[1]), V(b[0], ytop, b[1]), V(c[0], ytop, c[1]), V(d[0], ytop, d[1]), WOOD_CAP)
        m.quad(V(d[0], y0, d[1]), V(c[0], y0, c[1]), V(c[0], ytop, c[1]), V(d[0], ytop, d[1]), WOOD)
    mid = [pol(r0 + 0.12, t, F) for t in ths]
    rail_arc(m, mid, ytop + 0.0)
    if overhang:   # 발코니 밑면(아래에서 보이는 평평한 천장)과 앞 띠
        r_lim, ys = overhang
        for j in range(nseg):
            a, b = pol(r0, ths[j], F), pol(r0, ths[j + 1], F); c, d = pol(r_lim, ths[j + 1], F), pol(r_lim, ths[j], F)
            m.quad(V(a[0], ys, a[1]), V(b[0], ys, b[1]), V(c[0], ys, c[1]), V(d[0], ys, d[1]), WHITE2)
    # 옆벽: 줄마다 계단처럼 올라가는 윗선
    for side, th in ((0, th0), (1, th1)):
        if not sides[side]: continue
        r_end = (rout[0] if side == 0 else rout[-1])
        # 윗선: 앞 난간 높이에서 맨 뒤 줄 + 0.95 m 까지 곧게 비스듬히 (사진처럼 매끈한 사선 난간)
        n_r = max(3, int((r_end - r0) / 1.2) + 1)
        rr = list(np.linspace(r0, r_end, n_r))
        y_last = yk[min(rows - 1, max(0, int((r_end - r0 - 0.25) // D)))] + 0.95
        yy_top = [ytop + (y_last - ytop) * (r - r0) / max(r_end - r0, 1e-6) for r in rr]
        pts = [pol(r, th, F) for r in rr]
        outward = (math.cos(th), -math.sin(th)) if side == 1 else (-math.cos(th), math.sin(th))
        lo = [(overhang[1] - 0.9 if (overhang and r < overhang[0]) else front_lo) for r in rr]
        fin_wall(m, pts, lo, yy_top, lambda px, pz, o=outward: o, ph=fin_ph + 1.3 * side)
        rail_arc(m, [pol(r, th, F) for r in rr[1:]], [y - 0.0 for y in yy_top[1:]], h=0.2)
    # 좌석
    for k in range(rows):
        rs = ra[k] + D - 0.42
        seat_row(m, F, rs, yk[k], th0, th1, zone, face=face)
    def y_of(r):
        if r < r0 + 0.25: return None
        k = min(rows - 1, int((r - r0 - 0.25) // D)); return yk[k]
    REGIONS.append(dict(name=name, F=F, r0=r0, r1=r1, th0=min(th0, th1), th1=max(th0, th1), y=y_of, top=ytop, rows=rows,
                        overhang=overhang, env=use_env, y0=y0, yl=yk[-1]))

# ════════════════════════════════════════════════════════════════════════
shell = Mesh(); ceil_m = Mesh()

# ── 바닥: 홀 전체를 Q 둘레 고리로 (나무 마루) ───────────────────────────────
NPHI = 180
PHI = np.linspace(-np.pi, np.pi, NPHI + 1)[:-1]
EP = []
for ph in PHI:
    d = np.array([math.sin(ph), math.cos(ph)]); t = ray_poly(QC, d, ENV); EP.append(QC + d * t)
EP = np.array(EP)
US = [0.0, 0.18, 0.36, 0.55, 0.72, 0.86, 1.0]
for i in range(len(US) - 1):
    for j in range(NPHI):
        jj = (j + 1) % NPHI
        pts = [QC + (EP[j] - QC) * US[i], QC + (EP[jj] - QC) * US[i], QC + (EP[jj] - QC) * US[i + 1], QC + (EP[j] - QC) * US[i + 1]]
        col = FLOOR if (j // 3) % 2 == 0 else FLOOR2
        if i == 0: shell.tri(V(pts[0][0], 0, pts[0][1]), V(pts[2][0], 0, pts[2][1]), V(pts[3][0], 0, pts[3][1]), col)
        else: shell.quad(*[V(p[0], 0, p[1]) for p in pts], col)

# ── 무대: 앞은 둥근 호, 뒤는 합창석 앞 호 ──────────────────────────────────
TH_CH = 0.5; R_CH = 18.5
st_front = [(x, CS[1] + math.sqrt(RS ** 2 - x ** 2)) for x in np.linspace(-11.5, 11.5, 41)]
ch_ends = [pol(R_CH, math.pi + TH_CH, CCH), pol(R_CH, math.pi - TH_CH, CCH)]    # (-8.9,-26.2), (8.9,-26.2)
st_back = [pol(R_CH, t, CCH) for t in np.linspace(math.pi - TH_CH, math.pi + TH_CH, 21)]   # 오른쪽→왼쪽
STAGE_POLY = np.array(st_front + st_back)
cen = STAGE_POLY.mean(0)
for i in range(len(STAGE_POLY)):
    a, b = STAGE_POLY[i], STAGE_POLY[(i + 1) % len(STAGE_POLY)]
    shell.tri(V(cen[0], STAGE_Y, cen[1]), V(a[0], STAGE_Y, a[1]), V(b[0], STAGE_Y, b[1]), STAGE)
    if i < len(st_front) - 1 or i == len(STAGE_POLY) - 1 or i == len(st_front) - 1:
        shell.quad(V(a[0], 0, a[1]), V(b[0], 0, b[1]), V(b[0], STAGE_Y, b[1]), V(a[0], STAGE_Y, a[1]), STAGE_FACE)
# 무대 판자 줄(얇은 어두운 선)
for k in range(-7, 8):
    x = k * 1.15
    z_front = CS[1] + math.sqrt(RS ** 2 - x ** 2) - 0.05
    z_back = CCH[1] - math.sqrt(R_CH ** 2 - x ** 2) + 0.05
    shell.quad(V(x - 0.012, STAGE_Y + 0.004, z_back), V(x + 0.012, STAGE_Y + 0.004, z_back), V(x + 0.012, STAGE_Y + 0.004, z_front), V(x - 0.012, STAGE_Y + 0.004, z_front), tone(STAGE, -0.12))
# 무대 옆 계단 (양쪽 앞 모서리 옆)
STAIRS = []
for sgn in (1, -1):
    a = np.array([11.5 * sgn, -20.0]); b = np.array([ch_ends[1][0] * sgn, ch_ends[1][1]])
    d = (b - a) / np.hypot(*(b - a)); nrm = np.array([-d[1], d[0]])
    if nrm[0] * sgn < 0: nrm = -nrm
    c = a + d * 1.9
    yaw = math.atan2(nrm[0], nrm[1])
    for k in range(5):
        top = STAGE_Y - 0.2 * (k + 1)
        p = c + nrm * (0.16 + 0.32 * k)
        shell.box((p[0], 0, p[1]), (1.7, top, 0.32), WOOD_SIDE if k % 2 else WOOD, yaw=yaw, top=tone(STAGE, -0.03))
    STAIRS.append((c, d, nrm))
# 무대 앞 작은 계단 둘: 1층 가운데 통로 둘과 같은 줄 (선생님·학생이 무대에 올라갈 수 있게)
FRONT_STAIRS = []
for sgn in (1, -1):
    x = 22.6 * math.sin(0.118) * sgn
    p = np.array([x, CS[1] + math.sqrt(RS ** 2 - x ** 2)]); nrm = (p - np.array(CS)) / RS
    yaw = math.atan2(nrm[0], nrm[1])
    for k in range(4):
        top = STAGE_Y - 0.2 * (k + 1)
        q = p + nrm * (0.13 + 0.3 * k)
        shell.box((q[0], 0, q[1]), (1.8, top, 0.32), WOOD_SIDE if k % 2 else WOOD, yaw=yaw, top=tone(STAGE, -0.03))
    FRONT_STAIRS.append((p, nrm))

# ── 1층 객석 (가운데 통로 둘 + 양옆 통로) ────────────────────────────────────
R0P, DP, NROW, RISE_P = 22.6, 0.95, 16, 0.15
THP = 0.34
R_CROSS0 = R0P + NROW * DP          # 37.8
R_REAR = 40.0; Y_CROSS = 0.15 * NROW + 0.15
AISLES_P = [(-0.118, 0.62), (0.118, 0.62)]
nseg = 60; ths = np.linspace(-THP, THP, nseg + 1)
for k in range(NROW + 1):
    r_a = R0P + k * DP; r_b = r_a + DP if k < NROW else R_REAR
    y = 0.15 * (k + 1) if k < NROW else Y_CROSS
    for j in range(nseg):
        a, b = pol(r_a, ths[j]), pol(r_a, ths[j + 1]); c, d = pol(r_b, ths[j + 1]), pol(r_b, ths[j])
        shell.quad(V(a[0], y, a[1]), V(b[0], y, b[1]), V(c[0], y, c[1]), V(d[0], y, d[1]), FLOOR if k % 2 else FLOOR2)
        yprev = 0.15 * k
        shell.quad(V(a[0], yprev, a[1]), V(b[0], yprev, b[1]), V(b[0], y, b[1]), V(a[0], y, a[1]), WOOD_LT)
    if k < NROW:
        seat_row(shell, PR, r_a + DP - 0.42, y, -THP + 1.05 / (r_a + 0.5), THP - 1.05 / (r_a + 0.5), 0, margin=0.05, rec_r=r_a + DP - 0.42, aisles=AISLES_P)
REGIONS.append(dict(name="parterre", F=PR, r0=R0P, r1=R_CROSS0, th0=-THP, th1=THP, kind="parterre"))
# 1층 뒤 벽 (발코니 밑): 루버 + 문 세 개 + 비상구 표시
rear = [pol(R_REAR, t) for t in np.linspace(-THP, THP, 41)]
Y_SOFFIT = 5.4
fin_wall(shell, rear, Y_CROSS, Y_SOFFIT, tuple(PR), ph=0.7)
DOORS = []
for th_d, w in ((0.0, 2.2), (-0.21, 1.7), (0.21, 1.7)):
    x, z = pol(R_REAR - 0.25, th_d); yaw = math.atan2(PR[0] - x, PR[1] - z)
    shell.box((x, Y_CROSS, z), (w + 0.3, 2.55, 0.12), DARK, yaw=yaw)
    x2, z2 = pol(R_REAR - 0.32, th_d)
    shell.box((x2, Y_CROSS, z2), (w, 2.35, 0.06), DOOR, yaw=yaw)
    x3, z3 = pol(R_REAR - 0.3, th_d)
    shell.box((x3, Y_CROSS + 2.75, z3), (0.55, 0.2, 0.08), EXIT, yaw=yaw)
    DOORS.append([round(x, 2), round(Y_CROSS, 2), round(z, 2), round(yaw, 3)])

# ── 양옆 테라스 (오른쪽 정의 → 왼쪽은 거울) ──────────────────────────────────
#   (이름, r0, r1, th0, th1, y0, 줄 수, 옆벽(안쪽, 바깥쪽))
SIDE_BLOCKS = [
    ("A1", 21.0, 26.0, 0.34, 0.50, 2.2, 5, (True, False)),
    ("A2", 26.0, 32.0, 0.34, 0.50, 4.4, 6, (True, False)),
    ("A3", 32.0, 42.6, 0.34, 0.50, 5.6, 10, (True, False)),
    ("B1", 21.5, 26.6, 0.50, 0.64, 5.4, 5, (True, False)),
    ("B2", 26.6, 32.0, 0.50, 0.64, 7.5, 5, (True, False)),
    ("B3", 32.0, 60.0, 0.50, 0.64, 9.5, 5, (True, False)),
    ("C1", 21.5, 26.5, 0.64, 0.95, 3.2, 5, (False, False)),
    ("C2", 26.5, 60.0, 0.64, 0.95, 5.8, 4, (False, False)),
    ("D1", 15.5, 20.6, 0.95, 1.35, 4.0, 5, (True, True)),
    ("D2", 20.6, 60.0, 0.95, 1.35, 6.6, 4, (True, True)),
]
zone_id = 1
for sgn in (1, -1):
    for name, r0, r1, a, b, y0, rows, sides in SIDE_BLOCKS:
        th0, th1 = (a, b) if sgn > 0 else (-b, -a)
        sd = sides if sgn > 0 else (sides[1], sides[0])
        block(shell, name + ("R" if sgn > 0 else "L"), PR, r0, r1, th0, th1, y0, rows, zone=zone_id, sides=sd, fin_ph=zone_id * 0.9)
        zone_id += 1

# ── 뒤 발코니 2단 ─────────────────────────────────────────────────────────
block(shell, "R1", PR, 38.0, 42.6, -THP, THP, 6.6, 5, D=0.95, rise=0.48, zone=zone_id, sides=(False, False),
      overhang=(R_REAR, Y_SOFFIT), smooth=True); zone_id += 1
block(shell, "R2", PR, 42.6, 60.0, -0.50, 0.50, 10.0, 5, D=0.95, rise=0.5, zone=zone_id, sides=(False, False), smooth=True); zone_id += 1

# ── 합창석 + 오르간 ───────────────────────────────────────────────────────
block(shell, "CH", CCH, R_CH, R_CH + 0.25 + 4 * 0.9 + 0.5, math.pi - TH_CH, math.pi + TH_CH, STAGE_Y + 0.95, 4, D=0.9, rise=0.45,
      zone=zone_id, sides=(True, True), front_lo=STAGE_Y - 0.02, fin_ph=2.6); zone_id += 1
R_ORG0 = R_CH + 0.25 + 4 * 0.9 + 0.5        # 22.85
Y_ORG = 4.3
# 오르간 단(나무 상자)
org_ring = [pol(r, t, CCH) for t in np.linspace(math.pi - 0.42, math.pi + 0.42, 15) for r in (R_ORG0,)]
org_back = [pol(R_ORG0 + 2.2, t, CCH) for t in np.linspace(math.pi + 0.42, math.pi - 0.42, 15)]
ring = org_ring + org_back
for i in range(len(org_ring) - 1):
    a, b = org_ring[i], org_ring[i + 1]; c, d = org_back[len(org_back) - 2 - i], org_back[len(org_back) - 1 - i]
    shell.quad(V(a[0], Y_ORG, a[1]), V(b[0], Y_ORG, b[1]), V(c[0], Y_ORG, c[1]), V(d[0], Y_ORG, d[1]), ORGAN_DK)
fin_wall(shell, org_ring, 0.0, Y_ORG, tuple(CCH), ph=0.2)
# 오르간 몸체: 나무 틀 + 은빛 파이프 (가운데가 가장 높은 일곱 묶음)
OZ = CCH[1] - (R_ORG0 + 0.9)    # 오르간 앞면 z (약 -33.8)
shell.box((0, Y_ORG, OZ - 0.9), (15.2, 1.6, 1.6), ORGAN)              # 아래 상자(연주대 덮개)
shell.box((0, Y_ORG + 1.6, OZ - 0.75), (15.6, 0.18, 1.9), tone(ORGAN, 0.08))
towers = [(-6.4, 6.0, 9), (-4.3, 7.2, 7), (-2.15, 8.2, 7), (0.0, 9.6, 9), (2.15, 8.2, 7), (4.3, 7.2, 7), (6.4, 6.0, 9)]
PIPE_Y = Y_ORG + 1.8
for cx, hmax, n in towers:
    w = 1.85 if n == 9 else 1.6
    # 묶음 뒤 나무 판과 위 장식 테
    shell.box((cx, PIPE_Y, OZ - 0.55), (w + 0.2, hmax + 0.6, 0.3), ORGAN_DK)
    shell.box((cx, PIPE_Y + hmax + 0.6, OZ - 0.45), (w + 0.35, 0.35, 0.55), ORGAN)
    for k in range(n):
        u = (k + 0.5) / n - 0.5
        if cx == 0 or abs(cx) > 6: h = hmax * (1 - 0.3 * (2 * abs(u)) ** 1.6)          # 가운데가 솟은 묶음
        else: h = hmax * (0.8 + 0.2 * (0.5 - u * math.copysign(1, cx)))                  # 가운데 쪽이 높은 묶음
        r = 0.055 + 0.011 * h
        x = cx + u * (w - 0.15)
        z = OZ - 0.2
        cyl_seg(shell, x, z, PIPE_Y, PIPE_Y + 0.55, 0.03, r, PIPE2, seg=8)                     # 발
        cyl_seg(shell, x, z, PIPE_Y + 0.55, PIPE_Y + 0.75, r, r, PIPE_MOUTH, seg=8)           # 입
        cyl_seg(shell, x, z, PIPE_Y + 0.75, PIPE_Y + h, r, r, PIPE if k % 2 else tone(PIPE, -0.04), seg=8)
# 오르간 옆 날개(나무 루버)
for sgn in (1, -1):
    pts = [(sgn * 7.9, OZ - 0.3), (sgn * 10.5, OZ - 1.8)]
    fin_wall(shell, pts, Y_ORG, 13.5, (0.0, 0.0), ph=1.1)

# ── 홀 바깥 벽: 아래는 물결 나무 루버(높이 12.6 m까지), 위는 흰 벽이 천장으로 굽어 들어가요 ─────────────
WALL_FIN_TOP = 12.6
envc = np.vstack([ENV, ENV[:1]])
tops = [wall_top(x, z) for x, z in envc]
# 뒤쪽 위에는 사진처럼 어두운 기술 통로 띠 (|x| < 15, 뒤쪽)
fin_wall(shell, envc, 0.0, [min(WALL_FIN_TOP, t - 0.2) for t in tops], (0.0, -10.0), sp=0.3, ns=5, ph=0.3)
for i in range(len(envc) - 1):
    a, b = envc[i], envc[i + 1]
    ya, yb = min(WALL_FIN_TOP, tops[i] - 0.2), min(WALL_FIN_TOP, tops[i + 1] - 0.2)
    if tops[i] - ya < 0.05: continue
    rear_band = a[1] > 4.0 and abs(a[0]) < 15.0 and b[1] > 4.0 and abs(b[0]) < 15.0
    if rear_band:
        yb0a, yb0b = tops[i] - 1.5, tops[i + 1] - 1.5
        shell.quad(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], yb0b, b[1]), V(a[0], yb0a, a[1]), WHITE)
        shell.quad(V(a[0], yb0a, a[1]), V(b[0], yb0b, b[1]), V(b[0], yb0b + 0.7, b[1]), V(a[0], yb0a + 0.7, a[1]), C("#3a3430"))
        shell.quad(V(a[0], yb0a + 0.7, a[1]), V(b[0], yb0b + 0.7, b[1]), V(b[0], tops[i + 1], b[1]), V(a[0], tops[i], a[1]), WHITE)
    else:
        shell.quad(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], tops[i + 1], b[1]), V(a[0], tops[i], a[1]), WHITE if (i // 6) % 2 else tone(WHITE, -0.02))
# 루버 벽 위 나무 테 (흰 벽과 만나는 곳)
for i in range(len(envc) - 1):
    a, b = envc[i], envc[i + 1]
    ya, yb = min(WALL_FIN_TOP, tops[i] - 0.2), min(WALL_FIN_TOP, tops[i + 1] - 0.2)
    shell.quad(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], yb + 0.25, b[1]), V(a[0], ya + 0.25, a[1]), WOOD_LT)

# ── 천장: Q 둘레 물결 띠 (띠마다 바깥으로 살짝 내려가다 다음 띠에서 다시 올라가며 계단을 이뤄요) ─────────────
ring_u = []
for k in range(NB):
    for q in (0.0, 0.34, 0.67, 1.0):
        u = (k + q) / NB; ring_u.append((u, q))
LIGHTS = []        # 빛 줄 (띠 경계 계단 아래 모서리)
DOWN = []          # 다운라이트
def cpt(j, u):
    return QC + (EP[j % NPHI] - QC) * u
for j in range(NPHI):
    jj = (j + 1) % NPHI
    for i in range(len(ring_u) - 1):
        (u0, f0), (u1, f1) = ring_u[i], ring_u[i + 1]
        p0, p1, p2, p3 = cpt(j, u0), cpt(jj, u0), cpt(jj, u1), cpt(j, u1)
        y = lambda p, u, f: ceil_y(u, f, p[0], p[1])
        A, B_ = V(p0[0], y(p0, u0, f0), p0[1]), V(p1[0], y(p1, u0, f0), p1[1])
        Cc, D = V(p2[0], y(p2, u1, f1), p2[1]), V(p3[0], y(p3, u1, f1), p3[1])
        band = int(u0 * NB + 1e-6)
        if f1 == 0.0 and f0 == 1.0:          # 띠 경계: 계단 면
            continue
        col = WHITE if band % 2 == 0 else tone(WHITE, -0.025)
        if u0 < 1e-9: ceil_m.tri(A, Cc, D, col)
        else: ceil_m.quad(A, B_, Cc, D, col)
    # 계단 면 (띠 k 끝 → 띠 k+1 시작)
    for k in range(1, NB):
        u = k / NB
        a, b = cpt(j, u), cpt(jj, u)
        lo_a, lo_b = ceil_y(u, 1.0, *a), ceil_y(u, 1.0, *b)
        hi_a, hi_b = ceil_y(u, 0.0, *a), ceil_y(u, 0.0, *b)
        ceil_m.quad(V(a[0], lo_a, a[1]), V(b[0], lo_b, b[1]), V(b[0], hi_b, b[1]), V(a[0], hi_a, a[1]), WHITE3)
# 빛 줄: 띠 경계마다 한 바퀴 (점 90개)
for k in range(2, NB):
    u = k / NB; line = []
    for j in range(0, NPHI, 2):
        p = cpt(j, u); line.append([round(p[0], 2), round(ceil_y(u, 1.0, *p) - 0.04, 2), round(p[1], 2)])
    LIGHTS.append(line)
# 다운라이트: 띠 가운데쯤, 약 3.2 m 간격
for k in range(NB):
    u = (k + 0.55) / NB
    per = 0.0
    for j in range(NPHI):
        p, q = cpt(j, u), cpt(j + 1, u); per += float(np.hypot(*(q - p)))
        if per >= 3.2:
            per = 0.0
            if in_poly(np.array([p[0]]), np.array([p[1]]), ENV_IN)[0]:
                DOWN.append([round(p[0], 2), round(ceil_y(u, 0.55, *p) - 0.03, 2), round(p[1], 2)])

# ── 매단 것들: 조명 막대 셋, 가운데 스피커 (천장 조각에 넣어 그늘이 바닥에 줄무늬로 생기지 않게) ─────────────
def ceil_at(x, z):
    dx, dz = x - QC[0], z - QC[1]; ph = math.atan2(dx, dz); dd = np.array([math.sin(ph), math.cos(ph)])
    u = min(1.0, math.hypot(dx, dz) / max(ray_poly(QC, dd, ENV), 1e-6)); f = (u * NB) % 1.0
    return ceil_y(u, f, x, z)
def hang_cable(m, x, y, z):
    m.beam((x, y, z), (x, ceil_at(x, z) + 0.05, z), 0.025, 0.025, RAIL)
for zb, yb in ((-22.0, 15.7), (-17.6, 16.1), (-13.2, 16.5)):
    ceil_m.box((0, yb, zb), (21.0, 0.32, 0.32), TRUSS)
    ceil_m.box((0, yb + 0.32, zb), (21.0, 0.06, 0.5), tone(TRUSS, 0.06))
    for x in np.linspace(-9.6, 9.6, 13):
        tilt = -0.35
        ceil_m.box((x, yb - 0.5, zb), (0.06, 0.5, 0.06), LAMP)                  # 걸쇠
        cyl_seg(ceil_m, x, zb + 0.08, yb - 0.85, yb - 0.45, 0.13, 0.11, LAMP, seg=8)
        cyl_seg(ceil_m, x, zb + 0.1, yb - 0.88, yb - 0.85, 0.12, 0.13, LENS, seg=8)
    for x in (-10.2, 10.2):
        hang_cable(ceil_m, x, yb + 0.38, zb)
# 가운데 스피커(줄 배열, 아래로 갈수록 앞으로 기울어요)
SPK = (0.0, -17.0); y = 16.6
for k in range(6):
    ang = 0.08 + k * 0.07
    ceil_m.box((SPK[0], y - 0.32, SPK[1] + k * 0.05), (1.05, 0.3, 0.7), DARK, top=tone(DARK, 0.15))
    y -= 0.32
ceil_m.box((SPK[0], 16.6, SPK[1]), (1.3, 0.12, 0.9), TRUSS)
hang_cable(ceil_m, -0.5, 16.72, SPK[1]); hang_cable(ceil_m, 0.5, 16.72, SPK[1])

# ════════════════════════════════════════════════════════════════════════
# 걸을 수 있는 곳 (0.5 m 칸, 높이 cm, 못 가면 -32768) + 카메라 높이 한계 (1 m 칸)
CELL = 0.5
X0, X1, Z0, Z1 = -26.0, 26.0, -41.0, 14.0
W = int((X1 - X0) / CELL); H = int((Z1 - Z0) / CELL)
gx = X0 + (np.arange(W) + 0.5) * CELL; gz = Z0 + (np.arange(H) + 0.5) * CELL
GX, GZ = np.meshgrid(gx, gz)
inside = in_poly(GX, GZ, ENV_IN)
walk = np.where(inside, 0.0, np.nan)

def region_mask(R, X, Z):
    F = R["F"]; dx, dz = X - F[0], Z - F[1]; rr = np.hypot(dx, dz); th = np.arctan2(dx, dz)
    if F is CCH:
        th = np.where(th < 0, th + 2 * np.pi, th)
    return rr, th, (rr >= R["r0"] - 0.35) & (th >= R["th0"] - 0.02) & (th <= R["th1"] + 0.02) & (rr <= R["r1"] + 0.3)

# 무대 (높이 1.0), 계단
stage_in = in_poly(GX, GZ, STAGE_POLY)
walk[stage_in] = STAGE_Y
for c, d, nrm in STAIRS:
    rel_x, rel_z = GX - c[0], GZ - c[1]
    along = rel_x * d[0] + rel_z * d[1]; out = rel_x * nrm[0] + rel_z * nrm[1]
    m_ = (np.abs(along) <= 0.85) & (out >= -0.05) & (out <= 1.6)
    k = np.clip(np.floor(out / 0.32), 0, 4)
    walk[m_] = STAGE_Y - 0.2 * (k[m_] + 1)
    m2 = (np.abs(along) <= 0.85) & (out > -0.5) & (out < 0)     # 무대 가장자리에서 계단으로 이어지게
    walk[m2 & stage_in] = STAGE_Y
for p, nrm in FRONT_STAIRS:
    rel_x, rel_z = GX - p[0], GZ - p[1]
    along = rel_x * nrm[1] - rel_z * nrm[0]; out = rel_x * nrm[0] + rel_z * nrm[1]
    m_ = (np.abs(along) <= 0.9) & (out >= -0.02) & (out < 1.27)
    k = np.clip(np.floor((out - 0.02) / 0.3), 0, 3)
    walk[m_] = STAGE_Y - 0.2 * (k[m_] + 1)
# 객석 덩어리·합창석·오르간 단: 막힘
for R in REGIONS:
    if R["name"] == "parterre": continue
    rr, th, mk = region_mask(R, GX, GZ)
    walk[mk] = np.nan
org_mask = (GZ < CCH[1] - R_ORG0 + 0.3) & (np.abs(GX) < 11.0) & (GZ > -40.0)
walk[org_mask & inside] = np.nan
# 1층 객석: 줄 높이, 통로만 걸을 수 있음
dx, dz = GX - PR[0], GZ - PR[1]; rr = np.hypot(dx, dz); th = np.arctan2(dx, dz)
par = (rr >= R0P) & (rr < R_CROSS0) & (np.abs(th) <= THP)
kk = np.clip(np.floor((rr - R0P) / DP), 0, NROW - 1)
yrow = 0.15 * (kk + 1)
aisle = np.zeros_like(par)
for ac, hw in AISLES_P:
    aisle |= np.abs(th - ac) * rr <= hw - 0.05
aisle |= (THP - np.abs(th)) * rr <= 1.0
walk[par & aisle] = yrow[par & aisle]
walk[par & ~aisle] = np.nan
cross = (rr >= R_CROSS0) & (rr < R_REAR - 0.3) & (np.abs(th) <= THP - 0.01)
walk[cross] = Y_CROSS
behind = (rr >= R_REAR - 0.3) & (np.abs(th) <= 0.52)
walk[behind] = np.nan
walk[~inside] = np.nan
wq = np.where(np.isnan(walk), -32768, np.round(walk * 100)).astype("<i2")

# 카메라: 1 m 칸. lo = 이보다 낮으면 막힘(객석 덩어리 위·무대 위 등), hi = 천장 아래 한계
CC = 1.0; CW = int((X1 - X0) / CC); CH = int((Z1 - Z0) / CC)
cx_ = X0 + (np.arange(CW) + 0.5) * CC; cz_ = Z0 + (np.arange(CH) + 0.5) * CC
CX, CZ = np.meshgrid(cx_, cz_)
c_in = in_poly(CX, CZ, ENV_IN)
cam_lo = np.where(c_in, 0.0, 99.0)
for R in REGIONS:
    if R["name"] == "parterre":
        dx, dz = CX - PR[0], CZ - PR[1]; r_ = np.hypot(dx, dz); t_ = np.arctan2(dx, dz)
        mk = (r_ >= R0P) & (r_ < R_CROSS0) & (np.abs(t_) <= THP)
        cam_lo[mk] = np.maximum(cam_lo[mk], 0.15 * (np.floor((r_[mk] - R0P) / DP) + 1) + 1.05)
        continue
    r_, t_, mk = region_mask(R, CX, CZ)
    cam_lo[mk] = np.maximum(cam_lo[mk], R["yl"] + 1.2)
cam_lo[in_poly(CX, CZ, STAGE_POLY)] = np.maximum(cam_lo[in_poly(CX, CZ, STAGE_POLY)], STAGE_Y + 0.2)
cam_lo[(CZ < CCH[1] - R_ORG0 + 0.3) & (np.abs(CX) < 11.0)] = 17.0
cam_hi = np.zeros_like(cam_lo)
for j in range(CH):
    for i in range(CW):
        x, z = CX[j, i], CZ[j, i]
        dxq, dzq = x - QC[0], z - QC[1]; ph = math.atan2(dxq, dzq); dd = np.array([math.sin(ph), math.cos(ph)])
        try: t = ray_poly(QC, dd, ENV)
        except ValueError: t = 1.0
        u = min(1.0, math.hypot(dxq, dzq) / max(t, 1e-6)); f = (u * NB) % 1.0
        cam_hi[j, i] = ceil_y(u, f, x, z) - 0.7
cam_hi[(np.abs(CZ + 13.2) < 1.5) | (np.abs(CZ + 17.6) < 1.5) | (np.abs(CZ + 22.0) < 1.5)] -= 0.0
lo_q = np.round(np.clip(cam_lo, -300, 300) * 100).astype("<i2"); hi_q = np.round(np.clip(cam_hi, -300, 300) * 100).astype("<i2")

# 스크린(오르간 앞에 내려오는 큰 스크린) · 액자(1층 옆 통로 벽)
# 2026-12-08: 10% 키움(16×9 → 17.6×9.9). 아래 끝(4.8 m)은 그대로 두고 위로 넓혀서 합창석 등받이에 가리지 않아요.
SCREEN = dict(c=[0.0, 9.75, -27.6], w=17.6, h=9.9, yaw=0.0, top=14.75)
FRAMES = []
for sgn in (1, -1):
    for r in (24.8, 29.2, 33.8):
        th = THP * sgn
        nrm = np.array([-math.cos(THP), math.sin(THP)]) if sgn > 0 else np.array([math.cos(THP), math.sin(THP)])
        x, z = np.array(pol(r, th)) + nrm * 0.34
        k = min(NROW - 1, int((r - R0P) // DP)); yfl = 0.15 * (k + 1)
        FRAMES.append(dict(c=[round(x, 3), round(yfl + 1.95, 3), round(z, 3)], yaw=round(math.atan2(nrm[0], nrm[1]), 4), w=1.7, h=1.2))
        # 액자 테 뒤 나무판(벽에 붙은 받침)
        bx, bz = np.array(pol(r, th)) + nrm * 0.25
        shell.box((bx, yfl + 1.95 - 0.72, bz), (1.95, 1.44, 0.06), WOOD_BACK, yaw=math.atan2(nrm[0], nrm[1]))

print("seats", len(SEATS), "fins", FIN_COUNT[0], "shell tris", len(shell.i) // 3, "ceiling tris", len(ceil_m.i) // 3)

save_parts([("shell", "shell", shell, (0, 0, 0), 0.0, None)], OUT, "art hall")
# 천장은 '위에서 내리는 빛' 그늘이 맞지 않아(돔 모양이라 가장자리가 까매져요) 굽지 않고, 낮은 곳(벽 쪽 곡면)만 살짝 어둡게 칠해요.
cp = np.asarray(ceil_m.p, float); cc = np.asarray(ceil_m.c, float)
white_like = cc.min(1) > 0.7
yy = cp[:, 1]; k = np.clip((yy - 12.0) / 7.0, 0, 1)
cc[white_like] *= (0.80 + 0.20 * k[white_like])[:, None]
ceil_m.c = cc.tolist()
os.environ["GLB_BAKE"] = "0"
CEIL_OUT = OUT.replace(".glb", "-ceiling.glb")
save_parts([("ceiling", "ceiling", ceil_m, (0, 0, 0), 0.0, None)], CEIL_OUT, "art hall ceiling")
os.environ["GLB_BAKE"] = "1"

info = dict(
    version=1,
    note="tools/make_art_hall.py 로 만든 자료. 좌표 m, 무대는 -z 쪽.",
    rowCenter=PR.tolist(),
    grid=dict(x0=X0, z0=Z0, cell=CELL, w=W, h=H, data=base64.b64encode(wq.tobytes()).decode()),
    cam=dict(x0=X0, z0=Z0, cell=CC, w=CW, h=CH, lo=base64.b64encode(lo_q.tobytes()).decode(), hi=base64.b64encode(hi_q.tobytes()).decode()),
    seats=SEATS,
    screen=SCREEN, frames=FRAMES, doors=DOORS,
    lights=LIGHTS, downlights=DOWN,
    spawn=[0.0, Y_CROSS, round(pol(38.9, 0)[1], 2), math.pi],
    envelope=[[round(x, 2), round(z, 2)] for x, z in ENV[::3]],
    stage=dict(y=STAGE_Y, center=[0.0, -22.0]),
)
jpath = os.path.join(os.path.dirname(OUT) or ".", "hall.json")
with open(jpath, "w", encoding="utf8") as f:
    json.dump(info, f, ensure_ascii=False, separators=(",", ":"))
print("wrote", OUT, os.path.getsize(OUT), "and", jpath, os.path.getsize(jpath))
