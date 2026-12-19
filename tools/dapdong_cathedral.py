"""답동성당(1937년 모습) 본체를 코드로 짓습니다. (AI 생성 아님, 2026-12-19)

참고: 위키미디어 공용 사진 Dapdong cathedral 1~12 (정면·종탑·옆창·안쪽 제단·스테인드글라스),
      OSM 건물 윤곽(길이 48.5 m · 신자석 폭 14.7 m · 동쪽 다각형 제단부), 국가유산청·성당 안내(라틴 십자형 평면, 탑 셋, 장미창).
좌표(성당 기준): u = 정면(서쪽 벽 바깥면, u=0)에서 제단 쪽(동쪽)으로, v = 남쪽(정면에서 볼 때 오른쪽), y = 위.
y = 0 은 성당 앞 화강석 단(문 앞)의 높이, 안쪽 바닥은 FLOOR(0.30 m).

build() 가 돌려주는 것:
  out   — 바깥 껍데기(벽 바깥면·문틀·창·지붕·탑). 그늘 굽기 함께.
  inner — 안쪽 바닥·벽 안쪽 면·기둥·아치·신자석·제대 (걸을 수 있는 곳). 지붕 없이 따로 굽기 → 안이 너무 어두워지지 않아요.
  ceil  — 둥근 천장·아일 천장·제단 반구 천장·매단 등 (걷기 지도에서 빼고, 그늘 굽기 없이, 그림자도 드리우지 않음).
  art   — 안쪽에서 보이는 스테인드글라스 판 (walk-3d.js 'dapdong' 그림판; dapdong_glass.py 의 칸)
  lamps — 밤에 빛날 등 자리 (안쪽 둥근 등, 문 위 등)
  spots — 자리 이름 → (u, y, v)
"""
import math
import numpy as np
from glbkit import Mesh, hexcol, mix
import dapdong_glass

# ── 색 (사진 1·2·5·6·7·10에서 고름; portSurface 판별을 확인한 값: 벽돌=벽돌 줄눈, 화강석=돌 줄·알갱이, 회벽·대리석·나무=무늬 없음)
COL = {k: hexcol(v) for k, v in dict(
    brick="#8e4a36", brick2="#84402e", brick3="#9a5440", brick_dk="#6e3426",
    granite="#8a8d88", granite2="#a7aaa2", trim="#c9cdc3", trim2="#d6d9cf", trim_sh="#b3b6ac",
    glass="#4a5d78", frame="#3e4a46", louver="#4b4f4a", iron="#2e3134", lead="#3a3d40",
    roof="#4d4f52", roof2="#4a4c4f", ridge="#3c3e41", gutter="#3b3d3f", dome="#6b736b", dome2="#7c847b", rib="#a9ada3",
    door="#5a3320", door2="#4a2a1a", door_fr="#3d2416", brass="#b8923a",
    plaster="#e8dec7", plaster2="#efe7d3", plaster_sh="#d9ceb5", column="#b3b6b4", column2="#c4c6c2", capital="#ddd3bb",
    floor="#e0d6c2", floor2="#8a6f68", floor_edge="#c4b8a6", step="#d8d0c0", marble="#ece7dc", marble2="#d9d2c4",
    pew="#7a4c2c", pew2="#5c3b24", wainscot="#9c7a58", kneel="#6e2a2a", apse="#2f4a52", apse2="#38565e", gold="#c8a24a", gold2="#e0c070",
    dark="#3a3533", core="#2b2725", organ="#c4c6c4", organ2="#9da0a2", red="#8a1f22", white="#f4f1ea", cream="#efe6d0",
    mary="#f2efe8", mary_blue="#5d7fa8", joseph="#a07a52", skin="#e6c8a8", wood="#7a5236", plaque="#d9cfb8",
).items()}
FLOOR = 0.30            # 안쪽 바닥
SANCT = FLOOR + 0.54    # 제단부 바닥 (세 계단)
HW = 7.35               # 신자석 몸통 바깥 반폭
T = 0.75                # 바깥벽 두께 (1937년 옛 벽 바깥에 벽돌 벽을 덧쌓아 두꺼워요)
EAVE = 9.0              # 옆벽 처마 높이
PITCH = 0.8             # 지붕 물매(38.7°)
RIDGE = EAVE + HW * PITCH
TW = 2.75               # 가운데 종탑 반폭
TF = -0.45              # 종탑 앞면(정면보다 0.45 m 앞)
SX0, SX1, SV0, SV1 = -0.2, 2.05, 5.25, 7.5   # 옆 탑(정면 양 끝) 자리
NAVE_END = 33.45        # 신자석 몸통 바깥 끝 = 십자 팔(익랑) 서쪽 벽 바깥면
TR_IN0, TR_IN1 = 34.2, 41.2   # 익랑(교차부) 안쪽 u 범위 — 기둥 칸(4 m)에 맞춰요
TR_END = 41.95          # 익랑 동쪽 벽 바깥면 = 제단부 시작
TR_HW = 10.2            # 익랑 바깥 반폭
CH_HW = 3.75            # 제단부 바깥 반폭 (안쪽 3.0)
APSE_C = 44.6           # 반원(다각) 제단 중심 → 끝 48.35 m (OSM 48.5 m)
SAC = (41.95, 45.4, 3.75, 7.6)   # 제의실(제단부 양옆 낮은 방): u0, u1, |v|0, |v|1
BAYS = [2.2 + 4.0 * k for k in range(9)]      # 옆벽 칸 금 u: 2.2, 6.2 … 34.2
WIN_U = [b + 2.0 for b in BAYS[:-1]]          # 옆창 가운데 u: 4.2 … 32.2 (여덟 칸)
COLS_U = BAYS[1:-1]                           # 안쪽 둥근 기둥 u: 6.2 … 30.2 (34.2 는 교차부 네모 기둥)
COL_V = 3.5                                   # 안쪽 기둥 줄 |v|


def V3(u, y, v): return np.array([u, y, v], float)


def shade(c, k): return mix(c, np.zeros(3), k)


def tint(c, k): return mix(c, np.ones(3), k)


def obox(m, o, ex, ey, ez, col, top=None, skip=()):
    """o 모서리에서 세 변(ex, ey, ez)으로 이루어진 상자. skip: 그리지 않을 면 이름(bottom, top, …)."""
    o, ex, ey, ez = (np.asarray(a, float) for a in (o, ex, ey, ez))
    p = [o, o + ex, o + ex + ez, o + ez]; q = [a + ey for a in p]
    faces = {"bottom": (p[0], p[1], p[2], p[3]), "top": (q[0], q[3], q[2], q[1]),
             "f0": (p[0], q[0], q[1], p[1]), "f1": (p[1], q[1], q[2], p[2]), "f2": (p[2], q[2], q[3], p[3]), "f3": (p[3], q[3], q[0], p[0])}
    for k, f in faces.items():
        if k in skip: continue
        m.quad(*f, top if (k == "top" and top is not None) else col)


def ubox(m, u0, u1, y0, y1, v0, v1, col, top=None, skip=()):
    obox(m, (u0, y0, v0), (u1 - u0, 0, 0), (0, y1 - y0, 0), (0, 0, v1 - v0), col, top, skip)


def lathe_r(m, u, v, prof, cols, seg=16, rot=0.0, ycap=True):
    """세로축 돌림 모양. prof = [(반지름, 높이)…], cols 는 색 하나 또는 띠마다. rot: 첫 꼭짓점 각도(팔각은 π/8)."""
    a = [rot + 2 * math.pi * k / seg for k in range(seg)]
    ring = lambda r, y: [V3(u + r * math.cos(t), y, v + r * math.sin(t)) for t in a]
    R = [ring(r, y) for r, y in prof]
    multi = isinstance(cols, list) and len(cols) > 0 and isinstance(cols[0], (list, tuple, np.ndarray))
    for k in range(len(prof) - 1):
        c = cols[min(k, len(cols) - 1)] if multi else cols
        for j in range(seg): m.quad(R[k][j], R[k][(j + 1) % seg], R[k + 1][(j + 1) % seg], R[k + 1][j], c)
    if ycap and prof[-1][0] > 1e-3:
        c = cols[-1] if multi else cols; top = V3(u, prof[-1][1], v)
        for j in range(seg): m.tri(top, R[-1][(j + 1) % seg], R[-1][j], c)


def tube(m, pts, r, col, n=6):
    """점들을 잇는 가는 관(쇠 십자가·장식 줄)."""
    P = [np.asarray(p, float) for p in pts]; rings = []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-9
        up = np.array([0, 1.0, 0]) if abs(t[1]) < .9 else np.array([1.0, 0, 0])
        a = np.cross(t, up); a /= np.linalg.norm(a); b = np.cross(a, t)
        rings.append([p + r * (math.cos(2 * math.pi * k / n) * a + math.sin(2 * math.pi * k / n) * b) for k in range(n)])
    for s in range(len(rings) - 1):
        for k in range(n): m.quad(rings[s][k], rings[s][(k + 1) % n], rings[s + 1][(k + 1) % n], rings[s + 1][k], col)


def ball(m, u, y, v, r, col, seg=10, rings=6):
    th = np.linspace(-math.pi / 2, math.pi / 2, rings + 1)
    lathe_r(m, u, v, [(r * math.cos(t) + 1e-3, y + r * math.sin(t)) for t in th], col, seg, ycap=False)


class WF:
    """벽 하나의 좌표: a→b 는 바깥면 선, t = a 에서 벽을 따라 잰 거리, d = 바깥쪽(+)·안쪽(−) 거리."""
    def __init__(self, a, b, inside):
        self.a = np.asarray(a, float); b = np.asarray(b, float); self.L = float(np.linalg.norm(b - self.a)); self.d = (b - self.a) / self.L
        n = np.array([self.d[1], -self.d[0]])
        if (np.asarray(inside, float) - self.a) @ n > 0: n = -n
        self.n = n

    def p(self, t, y, d=0.0):
        q = self.a + self.d * t + self.n * d; return V3(q[0], y, q[1])

    def box(self, m, t0, t1, y0, y1, d0, d1, col, top=None, skip=()):
        o = self.p(t0, y0, d0); obox(m, o, self.p(t1, y0, d0) - o, (0, y1 - y0, 0), self.p(t0, y0, d1) - o, col, top, skip)

    def yaw_in(self):
        f = -self.n; return math.atan2(f[0], f[1])          # 안쪽을 보는 그림판의 yaw (walk-3d.js addArt)


def _arc_y(o, t):
    """여는 곳 o 의 윗선(아치·원)에서 t 자리의 높이."""
    dt = t - o["t"]
    if o["kind"] == "arch": return o["ys"] + math.sqrt(max(o["w"] ** 2 / 4 - dt * dt, 0.0))
    if o["kind"] == "circle": return o["yc"] + math.sqrt(max(o["r"] ** 2 - dt * dt, 0.0))
    return o["yt"]


def _low_y(o, t):
    if o["kind"] == "circle": return o["yc"] - math.sqrt(max(o["r"] ** 2 - (t - o["t"]) ** 2, 0.0))
    return o["yb"]


def _half(o): return o["r"] if o["kind"] == "circle" else o["w"] / 2


def wall(F, mo, mi, t0, t1, y0, top, thick, ops=(), cout=None, cin=None, crev=None, seg=12, tops=(), inner=True, outer=True, reveals=True, var=None):
    """구멍(아치 창·문·둥근 창) 난 벽. top = 높이 또는 t→높이 함수(박공), tops = 윗선이 꺾이는 t 들.
    바깥면은 mo, 안쪽 면은 mi, 구멍 둘레(문설주·창턱)는 mo 에 붙여요. var(t, y) → 벽돌 색 얼룩."""
    ops = sorted(ops, key=lambda o: o["t"])
    topf = top if callable(top) else (lambda t: top)
    cuts = {t0, t1} | {x for x in tops if t0 < x < t1}
    for o in ops: cuts |= {o["t"] - _half(o), o["t"] + _half(o)}
    cuts = sorted(c for c in cuts if t0 - 1e-6 <= c <= t1 + 1e-6)

    def face(d, col, mesh):
        def q(ta, tb, ya0, ya1, yb0, yb1):
            if max(ya1 - ya0, yb1 - yb0) < 1e-4: return
            c = col if var is None else var((ta + tb) / 2, (ya0 + ya1) / 2, col)
            mesh.quad(F.p(ta, ya0, d), F.p(tb, yb0, d), F.p(tb, yb1, d), F.p(ta, ya1, d), c)
        for ta, tb in zip(cuts[:-1], cuts[1:]):
            if tb - ta < 1e-5: continue
            mid = (ta + tb) / 2
            here = sorted((o for o in ops if abs(mid - o["t"]) < _half(o)), key=lambda o: _low_y(o, mid))
            if not here:
                n = max(1, int(math.ceil((tb - ta) / 2.5)))
                for k in range(n):
                    a, b = ta + (tb - ta) * k / n, ta + (tb - ta) * (k + 1) / n
                    q(a, b, y0, topf(a), y0, topf(b))
                continue
            n = seg if any(o["kind"] != "rect" for o in here) else 1
            for k in range(n):                                  # 한 칸에 위아래로 겹친 구멍(문 위 창, 창 위 둥근 창)도 차례로 비워요
                a, b = ta + (tb - ta) * k / n, ta + (tb - ta) * (k + 1) / n
                pa, pb = y0, y0
                for o in here:
                    q(a, b, pa, _low_y(o, a), pb, _low_y(o, b)); pa, pb = _arc_y(o, a), _arc_y(o, b)
                q(a, b, pa, topf(a), pb, topf(b))
    if outer: face(0.0, cout, mo)
    if inner and mi is not None: face(-thick, cin, mi)
    if not reveals: return
    for o in ops:
        rc = o.get("rev", crev)
        h = _half(o); ta, tb = o["t"] - h, o["t"] + h
        if o["kind"] == "circle":
            n = 24
            for k in range(n):
                a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                p0 = (o["t"] + o["r"] * math.cos(a0), o["yc"] + o["r"] * math.sin(a0)); p1 = (o["t"] + o["r"] * math.cos(a1), o["yc"] + o["r"] * math.sin(a1))
                mo.quad(F.p(p0[0], p0[1], 0), F.p(p1[0], p1[1], 0), F.p(p1[0], p1[1], -thick), F.p(p0[0], p0[1], -thick), rc)
            continue
        yj = o["ys"] if o["kind"] == "arch" else o["yt"]
        for t in (ta, tb):
            mo.quad(F.p(t, o["yb"], 0), F.p(t, yj, 0), F.p(t, yj, -thick), F.p(t, o["yb"], -thick), rc)
        if o.get("sill", True) and o["yb"] > y0 + 1e-3:
            mo.quad(F.p(ta, o["yb"], 0), F.p(tb, o["yb"], 0), F.p(tb, o["yb"], -thick), F.p(ta, o["yb"], -thick), o.get("sillc", rc))
        if o["kind"] == "arch":
            n = seg; r = o["w"] / 2
            for k in range(n):
                a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
                p0 = (o["t"] + r * math.cos(a0), o["ys"] + r * math.sin(a0)); p1 = (o["t"] + r * math.cos(a1), o["ys"] + r * math.sin(a1))
                mo.quad(F.p(p0[0], p0[1], 0), F.p(p1[0], p1[1], 0), F.p(p1[0], p1[1], -thick), F.p(p0[0], p0[1], -thick), rc)
        else:
            mo.quad(F.p(ta, yj, 0), F.p(tb, yj, 0), F.p(tb, yj, -thick), F.p(ta, yj, -thick), rc)


def opening_shape(o, d, F, n=12):
    """여는 곳 o 의 윤곽 점들(벽 면 d)."""
    h = _half(o)
    if o["kind"] == "circle": return [F.p(o["t"] + o["r"] * math.cos(a), o["yc"] + o["r"] * math.sin(a), d) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    pts = [F.p(o["t"] - h, o["yb"], d), F.p(o["t"] + h, o["yb"], d)]
    if o["kind"] == "arch": pts += [F.p(o["t"] + h * math.cos(a), o["ys"] + h * math.sin(a), d) for a in np.linspace(0, math.pi, n + 1)]
    else: pts += [F.p(o["t"] + h, o["yt"], d), F.p(o["t"] - h, o["yt"], d)]
    return pts


def fan(m, pts, col):
    c = np.mean(pts, axis=0)
    for k in range(len(pts)): m.tri(c, pts[k], pts[(k + 1) % len(pts)], col)


def arch_ring(m, F, tc, ys, r0, r1, d0, d1, col, seg=12, jamb=None, side=None):
    """반원 띠(아치 테두리 돌): 반지름 r0~r1, 벽에서 d0~d1 만큼 나와요. jamb=아래 끝 높이면 양옆 기둥 띠도."""
    side = side if side is not None else col
    A = np.linspace(0, math.pi, seg + 1)
    P = lambda r, a, d: F.p(tc + r * math.cos(a), ys + r * math.sin(a), d)
    for k in range(seg):
        a0, a1 = A[k], A[k + 1]
        m.quad(P(r0, a0, d1), P(r1, a0, d1), P(r1, a1, d1), P(r0, a1, d1), col)
        m.quad(P(r1, a0, d0), P(r1, a1, d0), P(r1, a1, d1), P(r1, a0, d1), side)
        m.quad(P(r0, a0, d0), P(r0, a0, d1), P(r0, a1, d1), P(r0, a1, d0), side)
    if jamb is not None:
        for s in (-1, 1):
            a, b = (tc + s * r0, tc + s * r1) if s > 0 else (tc + s * r1, tc + s * r0)
            F.box(m, a, b, jamb, ys, d0, d1, col, skip=("top",))


def ring_band(m, F, tc, yc, r0, r1, d0, d1, col, seg=28):
    A = np.linspace(0, 2 * math.pi, seg + 1)
    P = lambda r, a, d: F.p(tc + r * math.cos(a), yc + r * math.sin(a), d)
    for k in range(seg):
        a0, a1 = A[k], A[k + 1]
        m.quad(P(r0, a0, d1), P(r1, a0, d1), P(r1, a1, d1), P(r0, a1, d1), col)
        m.quad(P(r1, a0, d0), P(r1, a1, d0), P(r1, a1, d1), P(r1, a0, d1), col)
        m.quad(P(r0, a0, d0), P(r0, a0, d1), P(r0, a1, d1), P(r0, a1, d0), col)


def gable_cap(m, F, t, y, w, h, d0, d1, col, peak=0.35):
    """작은 박공 머리(뾰족 지붕 모양) 돌 조각: 바닥 가운데 (t, y), 폭 w, 몸 높이 h, 뾰족 높이 peak."""
    a, b, c = t - w / 2, t + w / 2, t
    F.box(m, a, b, y, y + h, d0, d1, col, skip=("top",))
    for d in (d0, d1):
        m.tri(F.p(a, y + h, d), F.p(b, y + h, d), F.p(c, y + h + peak, d), col)
    for p0, p1 in ((F.p(a, y + h, d0), F.p(c, y + h + peak, d0)), (F.p(c, y + h + peak, d0), F.p(b, y + h, d0))):
        off = F.n * (d1 - d0); m.quad(p0, p1, p1 + V3(off[0], 0, off[1]), p0 + V3(off[0], 0, off[1]), col)


def window_glass(m, F, o, d, col=None, frame=None, mull=(1, 3)):
    """창 유리(바깥에서 반짝이는 짙은 유리)와 가는 창살. mull = (세로살 수, 가로살 수)."""
    col = COL["glass"] if col is None else col; frame = COL["frame"] if frame is None else frame
    fan(m, opening_shape(o, d, F, 14), col)
    if o["kind"] == "circle": return
    h = _half(o); yt = o["ys"] if o["kind"] == "arch" else o["yt"]; dd = d + 0.025
    nv, nh = mull
    for k in range(1, nv + 1):
        t = o["t"] - h + 2 * h * k / (nv + 1)
        top = _arc_y(o, t) if o["kind"] == "arch" else yt
        F.box(m, t - .025, t + .025, o["yb"], top, d, dd, frame)
    for k in range(1, nh + 1):
        y = o["yb"] + (yt - o["yb"]) * k / (nh + 1)
        F.box(m, o["t"] - h, o["t"] + h, y - .025, y + .025, d, dd, frame)
    if o["kind"] == "arch":
        F.box(m, o["t"] - h, o["t"] + h, o["ys"] - .03, o["ys"] + .03, d, dd, frame)


# ───────────────────────────── 탑 꼭대기: 돌기둥 8개가 받치는 팔각 돔 ─────────────────────────────
def rotunda(m, u, v, y0, R, H, col_n=8, dome_h=None, finial=True, cross=False):
    """y0 = 받침 윗면, R = 받침 반지름, H = 기둥 높이. (사진 1·3·6: 흰 돌기둥 8개 · 회녹색 팔각 돔 · 갈빗대 · 꼭지)"""
    tr, tr2, sh = COL["trim"], COL["trim2"], COL["trim_sh"]
    rot = math.pi / 8
    lathe_r(m, u, v, [(R * 1.06, y0 - .18), (R * 1.06, y0), (R * .98, y0 + .02)], [sh, tr], 8, rot)
    lathe_r(m, u, v, [(R * .62, y0), (R * .62, y0 + H)], COL["core"], 8, rot, ycap=False)       # 안쪽 종실(어두운 속)
    rc = R * .8; cr = R * .095
    for k in range(col_n):
        a = 2 * math.pi * k / col_n + rot
        cu, cv = u + rc * math.cos(a), v + rc * math.sin(a)
        lathe_r(m, cu, cv, [(cr * 1.45, y0), (cr * 1.45, y0 + .07 * H), (cr * 1.1, y0 + .1 * H), (cr, y0 + .13 * H), (cr * .92, y0 + .86 * H),
                            (cr * 1.05, y0 + .88 * H), (cr * 1.35, y0 + .95 * H), (cr * 1.5, y0 + H)], [tr2, sh, tr2, tr2, tr, tr, tr], 10, ycap=False)
    yE = y0 + H
    lathe_r(m, u, v, [(R * .98, yE), (R * 1.02, yE + .05), (R * 1.02, yE + .2 * R), (R * 1.1, yE + .25 * R), (R * 1.1, yE + .32 * R), (R * .97, yE + .34 * R)],
            [tr, tr, sh, tr, tr], 8, rot)
    yD = yE + .34 * R; dh = dome_h or 1.25 * R
    prof = [(R * .97, yD), (R * 1.0, yD + .12 * dh), (R * .96, yD + .3 * dh), (R * .82, yD + .5 * dh), (R * .58, yD + .7 * dh), (R * .32, yD + .86 * dh), (R * .14, yD + .97 * dh), (R * .1, yD + dh)]
    lathe_r(m, u, v, prof, [COL["dome"], COL["dome"], COL["dome2"], COL["dome"], COL["dome2"], COL["dome"], COL["dome"]], 8, rot)
    for k in range(8):                                                     # 팔각 모서리 갈빗대 (밝은 돌빛 줄)
        a = 2 * math.pi * k / 8 + rot
        pts = [V3(u + (r + .035) * math.cos(a), y, v + (r + .035) * math.sin(a)) for r, y in prof[:-1]]
        tube(m, pts, .035 * max(R, 1), COL["rib"], 4)
    yT = yD + dh
    if finial:
        lathe_r(m, u, v, [(R * .12, yT), (R * .13, yT + .1 * R), (R * .07, yT + .2 * R)], COL["dome2"], 8)
        ball(m, u, yT + .3 * R, v, .11 * R + .05, COL["gold"] if cross else COL["dome2"], 8, 5)
        if not cross:
            lathe_r(m, u, v, [(.05, yT + .38 * R), (.012, yT + .75 * R)], COL["iron"], 6)
            return yT + .75 * R
    if cross:                                                              # 쇠 십자가 (끝마다 세 잎 장식)
        y1 = yT + .3 * R + .12; ci = COL["iron"]
        ubox(m, u - .045, u + .045, y1, y1 + 2.0, v - .045, v + .045, ci)
        ubox(m, u - .045, u + .045, y1 + 1.32, y1 + 1.41, v - .5, v + .5, ci)
        for (du, dy, dv) in ((0, 2.04, 0), (0, 1.365, -.54), (0, 1.365, .54)):
            for (eu, ey, ev) in ((0, .07, 0), (0, 0, .07), (0, 0, -.07), (0, -.0, 0)):
                ball(m, u + du + eu, y1 + dy + ey, v + dv + ev, .055, ci, 6, 3)
        ubox(m, u - .07, u + .07, y1, y1 + .12, v - .07, v + .07, COL["gold"])
        return y1 + 2.1
    return yT


def corbel_table(m, F, t0, t1, y, d0, depth, col, step=0.42, r=0.14):
    """작은 반원 아치가 줄지어 처마를 받치는 띠 (탑 꼭대기 아래, 사진 2·6)."""
    n = max(1, int(round((t1 - t0) / step))); s = (t1 - t0) / n
    F.box(m, t0, t1, y, y + .12, d0, d0 + depth, col)
    for k in range(n + 1):
        t = t0 + k * s
        F.box(m, t - .05, t + .05, y - 2 * r - .05, y, d0, d0 + depth, col, skip=("top",))
    for k in range(n):
        tc = t0 + (k + .5) * s
        arch_ring(m, F, tc, y - r - .02, s / 2 - .05, s / 2, d0, d0 + depth * .9, col, seg=6)


def dentils(m, F, t0, t1, y, h, d0, depth, col, step=0.24, w=0.11):
    n = max(1, int((t1 - t0) / step))
    for k in range(n):
        t = t0 + (k + .5) * (t1 - t0) / n
        F.box(m, t - w / 2, t + w / 2, y, y + h, d0, d0 + depth, col, skip=("top",))


def cornice(m, F, t0, t1, y, col, col2, over=0.28, h=0.42, ext=0.0):
    """돌림띠(처마 돌): 아래 작은 띠 + 위 큰 띠. ext = 양 끝을 넘겨 모서리를 덮는 길이."""
    F.box(m, t0 - ext * .5, t1 + ext * .5, y, y + h * .35, 0, over * .5, col2)
    F.box(m, t0 - ext, t1 + ext, y + h * .35, y + h, 0, over, col)


def slope_bar(m, p0, p1, du, w, h, col, F=None):
    """p0→p1 로 비스듬히 이어진 돌 갓(박공 머리돌). 폭 w 는 벽에 수직(F 가 있으면 F.n, 없으면 u 축으로 du 에서 시작)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    if F is not None:
        n = V3(F.n[0], 0, F.n[1]); o_ = p0 - n * w
        obox(m, o_, n * w, (0, h, 0), p1 - p0, col)
    else:
        obox(m, p0 + V3(du, 0, 0), (w, 0, 0), (0, h, 0), p1 - p0, col)


def _setoff(m, F, t, w, y, d0, d1, h=0.32):
    """부벽이 한 번 들어가는 자리의 비스듬한 돌 갓(사진 7): 깊이 d0 → d1 로 h 만큼 올라가며 줄어요."""
    c = COL["trim"]; a, b = t - w / 2, t + w / 2
    P = lambda tt, yy, dd: F.p(tt, yy, dd)
    m.quad(P(a, y, d0), P(b, y, d0), P(b, y + h, d1), P(a, y + h, d1), c)
    for tt in (a, b): m.tri(P(tt, y, 0), P(tt, y, d0), P(tt, y + h, d1), c); m.quad(P(tt, y, 0), P(tt, y + h, d1), P(tt, y + h, 0), P(tt, y, 0), c)
    m.quad(P(a, y - .06, d0 + .02), P(b, y - .06, d0 + .02), P(b, y, d0 + .02), P(a, y, d0 + .02), c)


# ───────────────────────────── 바깥 ─────────────────────────────
def arch_op(t, w, yb, ys, **kw): return dict(kind="arch", t=t, w=w, yb=yb, ys=ys, **kw)


def win_trim(m, F, o, ring=0.24, depth=0.08, key=True, sill=True, col=None):
    """아치 창의 흰 돌 테두리: 반원 띠 + 양옆 기둥 띠 + 쐐기돌 + 창턱 (사진 7)."""
    c = COL["trim"] if col is None else col; h = o["w"] / 2
    arch_ring(m, F, o["t"], o["ys"], h, h + ring, 0, depth, c, seg=12, jamb=o["yb"], side=COL["trim_sh"])
    if key: F.box(m, o["t"] - .13, o["t"] + .13, o["ys"] + h - .04, o["ys"] + h + ring + .07, 0, depth + .03, COL["trim2"])
    if sill: F.box(m, o["t"] - h - ring - .08, o["t"] + h + ring + .08, o["yb"] - .17, o["yb"], 0, .14, c)


def art_for(F, o, thick, name, inset=0.12):
    """안쪽에서 보이는 색유리 판 자리 (벽 두께 안쪽 면에서 inset 만큼 들어간 곳)."""
    if o["kind"] == "circle":
        w = h = 2 * o["r"] + .08; yc = o["yc"]
    else:
        top = o["ys"] + o["w"] / 2 if o["kind"] == "arch" else o["yt"]
        w = o["w"] + .08; h = top - o["yb"] + .06; yc = (o["yb"] + top) / 2
    p = F.p(o["t"], yc, -thick + inset); q = F.p(o["t"], yc, .32)
    return dict(name=name, at=[float(p[0]), float(yc), float(p[2])], w=float(w), h=float(h), yaw=F.yaw_in(), out=[float(q[0]), float(yc), float(q[2])])


def door_leaf(m, F, t0, t1, y0, y1, d, col=None, panels=3):
    """나무 문짝(판 세 칸 + 놋쇠 손잡이)."""
    col = COL["door"] if col is None else col
    F.box(m, t0, t1, y0, y1, d - .06, d, col)
    w = t1 - t0
    for k in range(panels):
        ya = y0 + .18 + (y1 - y0 - .3) * k / panels; yb = y0 + .18 + (y1 - y0 - .3) * (k + 1) / panels - .12
        F.box(m, t0 + .12, t1 - .12, ya, yb, d, d + .025, COL["door2"])
    F.box(m, t1 - .16 if w > 0 else t1, t1 - .1, y0 + 1.0, y0 + 1.25, d, d + .05, COL["brass"])


def build_exterior(o, mi, ART, LAMPS):
    B, G, TR = COL["brick"], COL["granite"], COL["trim"]
    PL = COL["plaster"]
    inside = (20.0, 0.0)

    # ── 정면 옆 칸(양쪽 아일 벽): 옆문 + 아치 창, 위는 박공 물매 ──
    rake = lambda v: EAVE + (HW - abs(v)) * PITCH + .28
    for s in (-1, 1):
        va, vb = (s * SV0, s * TW) if s < 0 else (s * TW, s * SV0)
        F = WF((0, va), (0, vb), inside)
        tc = abs(4.0 - abs(va)) if s < 0 else 4.0 - TW
        topf = lambda t, F=F: rake(F.p(t, 0)[2])
        door = arch_op(tc, 1.3, 0.0, 2.35, sill=False)
        win = arch_op(tc, 1.05, 5.0, 6.9)
        wall(F, o, mi, 0, F.L, 0, topf, T, [door, win], B, PL, COL["trim_sh"])
        F.box(o, 0, F.L, 0, .55, 0, .07, G)                                    # 화강석 밑돌
        F.box(o, 0, F.L, 3.9, 4.08, 0, .1, TR)                                 # 옆 탑 화강석 머리와 이어지는 띠
        arch_ring(o, F, tc, 2.35, .65, .84, 0, .12, COL["granite2"], 12, jamb=0.0, side=G)
        arch_ring(o, F, tc, 2.35, .84, 1.0, 0, .06, G, 12, jamb=0.0)
        win_trim(o, F, win)
        window_glass(o, F, win, -.16, mull=(1, 3))
        ART.append(art_for(F, win, T, "nave%d" % (2 if s < 0 else 3)))
        # 옆문(닫힘): 문짝 둘 + 위 반달 나무판
        door_leaf(o, F, tc - .62, tc, 0.0, 2.35, -.3); door_leaf(o, F, tc, tc + .62, 0.0, 2.35, -.3)
        fan(o, [F.p(tc + .65 * math.cos(a), 2.35 + .65 * math.sin(a), -.3) for a in np.linspace(0, math.pi, 13)] + [F.p(tc - .65, 2.35, -.3)], COL["door2"])
        ubox(o, -.02, .3, 0, .04, F.p(tc - .65, 0)[2] if s > 0 else F.p(tc + .65, 0)[2], F.p(tc + .65, 0)[2] if s > 0 else F.p(tc - .65, 0)[2], G)
        # 박공 머리돌(흰 갓돌)과 계단처럼 내려오는 작은 받침돌
        a3, b3 = V3(0, rake(s * SV0), s * SV0), V3(0, rake(s * TW), s * TW)
        slope_bar(o, a3 + V3(0, -.04, 0), b3 + V3(0, -.04, 0), -.2, .22, .2, TR)
        for k in range(8):
            p0 = a3 + (b3 - a3) * ((k + .5) / 8)
            ubox(o, -.12, .0, p0[1] - .36, p0[1] - .04, p0[2] - .07, p0[2] + .07, TR)

    # ── 옆 탑 두 개 (정면 양 끝, 사진 2·3) ──
    for s in (-1, 1):
        v0, v1 = (s * SV1, s * SV0) if s < 0 else (s * SV0, s * SV1)
        cu, cv = (SX0 + SX1) / 2, (v0 + v1) / 2
        # 아래 화강석 몸(0~3.9 m)과 위 벽돌 몸(3.9~10.55 m): 바깥으로 드러난 세 면 + 지붕 위 네 면
        faces = [((SX0, v0), (SX0, v1)), ((SX0, s * SV1), (SX1, s * SV1)), ((SX1, s * SV1), (SX1, s * HW)), ((SX0, s * SV0), (0, s * SV0))]
        for k, (a, b) in enumerate(faces):
            F = WF(a, b, (cu, cv))
            ops = []
            if k in (0, 1):
                ops = [arch_op(F.L / 2, .34, 5.2, 6.6), arch_op(F.L / 2, .3, 8.0, 9.1)]
            wall(F, o, None, 0, F.L, 3.9, 10.55, .25, ops, B, None, COL["trim_sh"], inner=False)
            F.box(o, -.02, F.L + .02, 0, 3.9, 0, .06, G)                       # 화강석 몸
            F.box(o, -.05, F.L + .05, 3.9, 4.12, 0, .13, COL["granite2"])      # 화강석 머리 띠
            for op in ops:
                arch_ring(o, F, op["t"], op["ys"], op["w"] / 2, op["w"] / 2 + .12, 0, .06, TR, 8, jamb=op["yb"])
                F.box(o, op["t"] - .26, op["t"] + .26, op["yb"] - .12, op["yb"], 0, .1, TR)
                window_glass(o, F, op, -.2, mull=(0, 2))
            if k in (0, 1):
                gable_cap(o, F, F.L / 2, 9.55, .5, .55, 0, .1, TR, .3)          # 작은 박공 돌 장식
        # 지붕 위로 드러난 나머지 두 면 (9.0~10.55)
        for a, b in (((SX1, s * HW), (SX1, s * SV0)), ((0, s * SV0), (SX1, s * SV0))):
            F = WF(a, b, (cu, cv)); F.box(o, 0, F.L, 8.6, 10.55, -.01, 0, B)
        # 안쪽(아일 모서리)으로 드러난 면: 회벽
        ubox(mi, .75, SX1, FLOOR, 7.6, s * SV0 - (0 if s < 0 else 0), s * SV0 + (.001 if s < 0 else -.001), PL)
        ubox(mi, SX1 - .001, SX1, FLOOR, 7.6, min(s * SV0, s * (HW - T)), max(s * SV0, s * (HW - T)), PL)
        # 처마 돌림띠 + 돌 받침 + 꼭대기 팔각 돔
        for a, b in (((SX0, v0), (SX0, v1)), ((SX0, s * SV1), (SX1, s * SV1)), ((SX1, s * SV1), (SX1, s * SV0)), ((SX1, s * SV0), (SX0, s * SV0))):
            F = WF(a, b, (cu, cv))
            dentils(o, F, .1, F.L - .1, 10.2, .2, 0, .1, TR, .22, .09)
            cornice(o, F, 0, F.L, 10.42, TR, COL["trim_sh"], over=.2, h=.36, ext=.2)
        ubox(o, SX0 + .1, SX1 - .1, 10.78, 11.05, min(v0, v1) + .1, max(v0, v1) - .1, COL["trim_sh"])
        rotunda(o, cu, cv, 11.2, .92, 1.3, dome_h=1.2)

    # ── 가운데 종탑 ──
    # 아래(0~12.9 m): 정면 벽 = 종탑 앞면(u = TF), 두께 1.2 m. 정문·쌍 아치 창·장미창.
    F = WF((TF, -TW), (TF, TW), inside); tc = TW
    door = arch_op(tc, 2.2, 0.0, 2.9, sill=False)
    pw = [arch_op(tc - .5, .7, 7.6, 9.3), arch_op(tc + .5, .7, 7.6, 9.3)]
    rose = dict(kind="circle", t=tc, yc=11.6, r=.92)
    thick = .75 - TF
    wall(F, o, mi, 0, F.L, 0, 12.9, thick, [door, rose] + pw, B, PL, COL["granite2"])
    # 정문 둘레: 화강석 세 겹 아치 + 바깥 테 (사진 1·2)
    for r0, r1, d1, c in ((1.1, 1.32, .2, COL["granite2"]), (1.32, 1.55, .13, G), (1.55, 1.74, .07, COL["granite2"])):
        arch_ring(o, F, tc, 2.9, r0, r1, 0, d1, c, 14, jamb=0.0, side=G)
    arch_ring(o, F, tc, 2.9, 1.74, 1.86, 0, .11, TR, 14)
    F.box(o, tc - 2.1, tc + 2.1, 2.72, 2.9, 0, .22, COL["granite2"])          # 아치 받침(impost)
    # 문짝(안쪽으로 열려 문설주에 붙음) + 위 반달 채광창
    for sgn in (-1, 1):
        F.box(o, tc + sgn * 1.02 - .04, tc + sgn * 1.02 + .04, 0.3, 2.85, -1.15, -.08, COL["door"])
        F.box(o, tc + sgn * 1.02 - .06, tc + sgn * 1.02 + .06, 0.6, 2.6, -1.1, -.13, COL["door2"])
    F.box(o, tc - 1.1, tc + 1.1, 2.9, 3.0, -.3, -.18, COL["door_fr"])
    lun = dict(kind="arch", t=tc, w=2.2, yb=2.95, ys=2.95)
    fan(o, [F.p(tc + 1.1 * math.cos(a), 2.95 + 1.1 * math.sin(a), -.26) for a in np.linspace(0, math.pi, 15)] + [F.p(tc - 1.1, 2.95, -.26)], COL["glass"])
    for a in np.linspace(0, math.pi, 7)[1:-1]:
        o_ = F.p(tc, 2.95, -.24); e = F.p(tc + 1.1 * math.cos(a), 2.95 + 1.1 * math.sin(a), -.24) - o_
        tube(o, [o_, o_ + e], .025, COL["door_fr"], 4)
    ART.append(dict(name="door", **{k: v for k, v in art_for(F, lun, thick, "door", inset=.2).items() if k != "name"}))
    ART[-1]["h"] = 1.15; ART[-1]["at"][1] = 2.95 + .55
    ubox(o, TF - .02, .75, 0, FLOOR, -1.1, 1.1, COL["granite2"])               # 문턱 돌(바깥 단 → 안 바닥)
    # 화강석 모서리 기둥(0~4.8) + 계단식 벽돌 모서리 기둥(4.8~20.4)
    for t0, t1 in ((0, .75), (F.L - .75, F.L)):
        F.box(o, t0, t1, 0, 4.8, 0, .15, G)
        a, b = (t0, t0 + .55) if t0 == 0 else (t1 - .55, t1)
        F.box(o, a, b, 4.8, 20.4, 0, .12, COL["brick2"])
        a2, b2 = (t0, t0 + .28) if t0 == 0 else (t1 - .28, t1)
        F.box(o, a2, b2, 4.8, 20.4, .12, .22, B)
        for yy in (13.2, 18.9):
            gable_cap(o, F, (a + b) / 2, yy, .42, .75, .22, .3, TR, .32)
    # 띠돌: 4.8 m (화강석 머리), 6.95 m (받침띠), 10.25 m, 15.0 m
    F.box(o, -.1, F.L + .1, 4.8, 5.02, 0, .26, COL["granite2"])
    F.box(o, .55, F.L - .55, 6.9, 7.08, 0, .16, TR); dentils(o, F, .7, F.L - .7, 6.72, .18, 0, .1, TR, .22, .1)
    F.box(o, .55, F.L - .55, 10.2, 10.34, 0, .12, TR)
    # 막힌 작은 아치 아홉 개가 줄지은 흰 돌판(사진 1·2) + 양옆 작은 박공 돌기둥
    F.box(o, tc - 1.95, tc + 1.95, 5.02, 6.72, 0, .04, TR)
    for k in range(10):
        t = tc - 1.8 + 3.6 * k / 9
        F.box(o, t - .05, t + .05, 5.15, 6.25, .04, .12, TR)
    for k in range(9):
        t = tc - 1.8 + 3.6 * (k + .5) / 9
        F.box(o, t - .15, t + .15, 5.15, 6.25, .04, .05, COL["brick_dk"])
        fan(o, [F.p(t + .15 * math.cos(a), 6.25 + .15 * math.sin(a), .05) for a in np.linspace(0, math.pi, 7)], COL["brick_dk"])
        arch_ring(o, F, t, 6.25, .15, .2, .04, .12, TR, 6)
    for sgn in (-1, 1):
        gable_cap(o, F, tc + sgn * 2.2, 5.02, .4, 1.4, .04, .2, TR, .4)
        F.box(o, tc + sgn * 2.2 - .09, tc + sgn * 2.2 + .09, 5.3, 6.2, .2, .21, COL["brick_dk"])
    # 쌍 아치 창: 돌 테두리·가운데 작은 기둥·창턱
    F.box(o, tc - 1.15, tc + 1.15, 7.35, 7.6, 0, .16, TR)
    for op in pw:
        win_trim(o, F, op, ring=.16, depth=.07, key=False, sill=False)
        window_glass(o, F, op, -.18, mull=(1, 3))
    F.box(o, tc - .07, tc + .07, 7.6, 9.3, .02, .12, TR)
    ART.append(art_for(F, pw[0], thick, "nave0")); ART.append(art_for(F, pw[1], thick, "nave1"))
    # 장미창: 둥근 돌 테 + 여덟 잎 돌살
    ring_band(o, F, tc, 11.6, .92, 1.18, 0, .12, TR)
    ring_band(o, F, tc, 11.6, 1.18, 1.27, 0, .05, COL["trim_sh"])
    fan(o, [F.p(tc + .92 * math.cos(a), 11.6 + .92 * math.sin(a), -.2) for a in np.linspace(0, 2 * math.pi, 29)[:-1]], COL["glass"])
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        ring_band(o, F, tc + .52 * math.cos(a), 11.6 + .52 * math.sin(a), .22, .27, -.2, -.04, TR, 12)
    ring_band(o, F, tc, 11.6, .2, .26, -.2, -.04, TR, 14)
    ART.append(art_for(F, rose, thick, "rose"))
    # 종탑 아래쪽 옆면(정면보다 앞으로 나온 0.45 m) 
    for sgn in (-1, 1):
        a, b = ((TF, sgn * TW), (0, sgn * TW))
        Fs = WF(a, b, (1, 0)); Fs.box(o, 0, Fs.L, 0, 12.9, -.01, 0, B); Fs.box(o, 0, Fs.L, 0, 4.8, 0, .15, G)
        Fs.box(o, 0, Fs.L, 4.8, 5.02, 0, .26, COL["granite2"])

    # 위(12.4~20.4 m): 네 면 껍데기 + 종 다는 쌍 아치 창(비늘살) — 지붕 위로 사방에서 보여요
    TB = 4.0
    corners = [(TF, -TW), (TF, TW), (TB, TW), (TB, -TW)]
    cu, cv = (TF + TB) / 2, 0.0
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        F = WF(a, b, (cu, cv)); y0 = 12.9 if k == 0 else 12.3; tm = F.L / 2
        bel = [arch_op(tm - .52, .72, 15.8, 18.0), arch_op(tm + .52, .72, 15.8, 18.0)]
        wall(F, o, o, 0, F.L, y0, 20.4, .5, bel, B, COL["dark"], COL["trim_sh"])
        for op in bel:
            win_trim(o, F, op, ring=.15, depth=.07, key=False, sill=False)
            for j in range(9):                                                         # 비늘살
                y = 15.95 + j * .24
                if y > _arc_y(op, op["t"]) - .1: break
                tt = op["w"] / 2 if y < op["ys"] else math.sqrt(max((op["w"] / 2) ** 2 - (y - op["ys"]) ** 2, 0))
                p0, p1 = F.p(op["t"] - tt, y, -.2), F.p(op["t"] + tt, y, -.2)
                q = F.n * .12
                o.quad(p0, p1, p1 + V3(-q[0], -.12, -q[1]), p0 + V3(-q[0], -.12, -q[1]), COL["louver"])
        F.box(o, tm - 1.15, tm + 1.15, 15.45, 15.8, 0, .14, TR)
        F.box(o, tm - .07, tm + .07, 15.8, 18.0, .0, .1, TR)
        F.box(o, tm - .14, tm + .14, 17.9, 18.06, 0, .14, TR)
        F.box(o, -.1, F.L + .1, 14.85, 15.05, 0, .14, TR)                     # 15 m 띠돌
        corbel_table(o, F, .3, F.L - .3, 20.0, 0, .12, TR)
        dentils(o, F, .2, F.L - .2, 20.12, .2, 0, .16, TR, .2, .09)
        cornice(o, F, 0, F.L, 20.4, TR, COL["trim_sh"], over=.32, h=.55, ext=.32)
        if k != 0:                                                                  # 옆·뒤 모서리 기둥과 작은 박공 장식
            for t0, t1 in ((0, .5), (F.L - .5, F.L)):
                F.box(o, t0, t1, 12.3, 20.4, 0, .1, COL["brick2"])
                gable_cap(o, F, (t0 + t1) / 2, 18.9, .38, .7, .1, .18, TR, .3)
    ubox(o, TF + .3, TB - .3, 12.2, 12.32, -TW + .3, TW - .3, COL["dark"], skip=("top",))   # 종탑 속 바닥(아래에서 안 비치게)
    ubox(o, TF + .2, TB - .2, 20.9, 21.2, -TW + .2, TW - .2, COL["trim_sh"])
    LAMPS["bell"] = [cu, 17.0, cv]
    top = rotunda(o, cu, cv, 21.35, 1.95, 2.55, dome_h=2.9, cross=True)
    LAMPS["cross"] = [cu, top - 1.0, cv]

    # ── 신자석 옆벽 (북·남): 아치 창 여덟, 부벽, 처마 밑 벽돌 이빨띠 ──
    for s in (-1, 1):
        F = WF((SX1, s * HW), (NAVE_END, s * HW), (20, 0))
        wins = [arch_op(u - SX1, 1.4, 2.5, 5.9) for u in WIN_U]
        wall(F, o, mi, 0, F.L, 0, EAVE, T, wins, B, PL, COL["plaster_sh"])
        F.box(o, -.01, F.L, 0, .9, 0, .09, G); F.box(o, -.01, F.L, .9, 1.0, 0, .05, COL["granite2"])
        for k, op in enumerate(wins):
            win_trim(o, F, op)
            window_glass(o, F, op, -.18, mull=(1, 4))
            ART.append(art_for(F, op, T, "nave%d" % ((k * 2 + (s > 0) * 3) % 6)))
        for u in BAYS[1:-1]:                                                        # 부벽: 두 번 들어가는 돌 갓
            t = u - SX1
            F.box(o, t - .32, t + .32, 0, 3.0, 0, .5, B); F.box(o, t - .34, t + .34, 0, 1.0, 0, .56, G)
            _setoff(o, F, t, .64, 3.0, .5, .32)
            F.box(o, t - .3, t + .3, 3.0, 6.2, 0, .32, B); _setoff(o, F, t, .6, 6.2, .32, .16)
            F.box(o, t - .28, t + .28, 6.2, 8.2, 0, .16, B)
        dentils(o, F, .1, F.L - .1, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12)
        F.box(o, 0, F.L, 8.38, 8.5, 0, .14, COL["brick_dk"])
        cornice(o, F, 0, F.L, 8.5, TR, COL["trim_sh"], over=.3, h=.5)
        for t in (.35, F.L - .35):                                                  # 낙수 홈통
            p = F.p(t, 0, .2)
            lathe_r(o, p[0], p[2], [(.06, .3), (.06, 8.55)], COL["gutter"], 8, ycap=False)
            ubox(o, p[0] - .14, p[0] + .14, 8.55, 8.85, p[2] - .14, p[2] + .14, COL["gutter"])

    # ── 십자 팔(익랑): 서·동 벽, 끝 박공벽(쌍 아치 창 + 둥근 창) ──
    TRW = TR_END - NAVE_END; tmid = TRW / 2; tr_rake = lambda t: EAVE + (tmid - abs(t - tmid)) * PITCH + .28
    for s in (-1, 1):
        # 서쪽 벽 (신자석 옆벽에서 익랑 끝까지)
        F = WF((NAVE_END, s * HW), (NAVE_END, s * TR_HW), (37, 0)) if s < 0 else WF((NAVE_END, s * TR_HW), (NAVE_END, s * HW), (37, 0))
        wall(F, o, mi, 0, F.L, 0, EAVE, T, [], B, PL, PL)
        F.box(o, -.01, F.L + .01, 0, .9, 0, .09, G); F.box(o, -.01, F.L + .01, .9, 1.0, 0, .05, COL["granite2"])
        dentils(o, F, .1, F.L - .1, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12); cornice(o, F, 0, F.L, 8.5, TR, COL["trim_sh"], over=.3, h=.5, ext=.3)
        # 동쪽 벽 (익랑 끝 → 제단부 벽)
        F = WF((TR_END, s * TR_HW), (TR_END, s * CH_HW), (37, 0)) if s < 0 else WF((TR_END, s * CH_HW), (TR_END, s * TR_HW), (37, 0))
        hi = [arch_op(F.L - 1.3 if s < 0 else 1.3, .9, 5.5, 7.4)]
        wall(F, o, mi, 0, F.L, 0, EAVE, T, hi, B, PL, COL["plaster_sh"])
        ART.append(art_for(F, hi[0], T, "apse%d" % (0 if s < 0 else 3)))
        F.box(o, -.01, F.L + .01, 0, .9, 0, .09, G)
        win_trim(o, F, hi[0], ring=.18); window_glass(o, F, hi[0], -.18, mull=(0, 2))
        dentils(o, F, .1, F.L - .1, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12); cornice(o, F, 0, F.L, 8.5, TR, COL["trim_sh"], over=.3, h=.5, ext=.3)
        # 끝 박공벽
        F = WF((TR_END, s * TR_HW), (NAVE_END, s * TR_HW), (37, 0)) if s < 0 else WF((NAVE_END, s * TR_HW), (TR_END, s * TR_HW), (37, 0))
        tw = [arch_op(tmid - .72, 1.15, 3.0, 6.7), arch_op(tmid + .72, 1.15, 3.0, 6.7)]
        oc = dict(kind="circle", t=tmid, yc=9.75, r=.62)
        wall(F, o, mi, 0, F.L, 0, tr_rake, T, tw + [oc], B, PL, COL["plaster_sh"], tops=[tmid])
        F.box(o, -.01, F.L + .01, 0, .9, 0, .09, G); F.box(o, -.01, F.L + .01, .9, 1.0, 0, .05, COL["granite2"])
        for k, op in enumerate(tw):
            win_trim(o, F, op, ring=.2); window_glass(o, F, op, -.18, mull=(1, 4))
            ART.append(art_for(F, op, T, "nave%d" % ((4 + k + (s > 0)) % 6)))
        F.box(o, tmid - .1, tmid + .1, 3.0, 6.7, 0, .1, TR)
        ring_band(o, F, tmid, 9.75, .62, .84, 0, .1, TR); fan(o, opening_shape(oc, -.2, F), COL["glass"])
        for k in range(4):
            a = k * math.pi / 2
            o.quad(F.p(tmid, 9.75, -.18), F.p(tmid + .62 * math.cos(a - .08), 9.75 + .62 * math.sin(a - .08), -.18), F.p(tmid + .62 * math.cos(a + .08), 9.75 + .62 * math.sin(a + .08), -.18), F.p(tmid, 9.75, -.18), TR)
        ART.append(art_for(F, oc, T, "quatre"))
        dentils(o, F, .1, .9, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12); dentils(o, F, F.L - .9, F.L - .1, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12)
        for t0, t1 in ((-.3, .6), (F.L - .6, F.L + .3)): F.box(o, t0, t1, 8.5, 8.92, 0, .3, TR)
        for (ta, tb) in ((-.25, tmid), (tmid, F.L + .25)):                          # 박공 갓돌(흰 돌, 비스듬히 한 줄)
            pa, pb = F.p(ta, tr_rake(min(max(ta, 0), F.L)) - .08, .14), F.p(tb, tr_rake(min(max(tb, 0), F.L)) - .08, .14)
            slope_bar(o, pa, pb, None, .42, .2, TR, F=F)
        for k in range(1, 12):                                                      # 갓돌 밑 작은 받침돌
            for t in (tmid * k / 12, F.L - tmid * k / 12):
                F.box(o, t - .07, t + .07, tr_rake(t) - .42, tr_rake(t) - .08, 0, .1, TR)
        _stone_cross(o, F.p(tmid, tr_rake(tmid) + .1, -.05), 1.1)
        for t in (.0, F.L):                                                         # 모서리 부벽 (끝벽 쪽으로)
            tt = t + (.4 if t == 0 else -.4)
            F.box(o, tt - .35, tt + .35, 0, 3.2, 0, .55, B); _setoff(o, F, tt, .7, 3.2, .55, .3)
            F.box(o, tt - .32, tt + .32, 3.2, 6.6, 0, .3, B); _setoff(o, F, tt, .64, 6.6, .3, .1)

    # ── 제단부(짧은 직선 벽) + 다각 앱스(다섯 면, 좁고 긴 창 여덟) ──
    apse_pts = [(APSE_C + CH_HW * math.cos(a), CH_HW * math.sin(a)) for a in np.radians(np.linspace(-90, 90, 6))]
    for s in (-1, 1):
        F = WF((TR_END, s * CH_HW), (APSE_C, s * CH_HW), (APSE_C, 0))
        hi = [arch_op(F.L / 2, .8, 5.4, 7.3)]
        wall(F, o, mi, 0, F.L, 0, EAVE, T, hi, B, PL, COL["plaster_sh"])
        win_trim(o, F, hi[0], ring=.16); window_glass(o, F, hi[0], -.18, mull=(0, 2))
        ART.append(art_for(F, hi[0], T, "apse%d" % (1 if s < 0 else 2)))
        dentils(o, F, .1, F.L - .1, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12); cornice(o, F, 0, F.L, 8.5, TR, COL["trim_sh"], over=.3, h=.5, ext=.15)
        F.box(o, -.01, F.L + .01, 0, .9, 0, .09, G)
    for k in range(5):
        a, b = apse_pts[k], apse_pts[k + 1]
        F = WF(a, b, (APSE_C, 0)); L = F.L
        ts = [L / 2 - .48, L / 2 + .48] if k in (1, 2, 3) else [L / 2]
        ln = [arch_op(t, .46, 3.4, 7.2) for t in ts]
        wall(F, o, mi, 0, L, 0, EAVE, T, ln, B, PL, COL["plaster_sh"])
        F.box(o, -.02, L + .02, 0, .9, 0, .09, G); F.box(o, -.02, L + .02, .9, 1.0, 0, .05, COL["granite2"])
        for j, op in enumerate(ln):
            win_trim(o, F, op, ring=.13, depth=.06, key=False); window_glass(o, F, op, -.18, mull=(0, 4))
            ART.append(art_for(F, op, T, "apse%d" % ((k * 2 + j) % 4)))
        dentils(o, F, .1, L - .1, 8.18, .2, 0, .11, COL["brick_dk"], .26, .12); cornice(o, F, 0, L, 8.5, TR, COL["trim_sh"], over=.3, h=.5, ext=.12)
        if k < 4:                                                                   # 모서리 부벽 (바깥으로 뻗음)
            pb = np.array(b); dirv = (pb - np.array([APSE_C, 0])) / CH_HW; side = np.array([-dirv[1], dirv[0]])
            for (d0, d1, y0, y1, w) in ((0, .62, 0, 3.0, .6), (0, .36, 3.0, 6.2, .54), (0, .16, 6.2, 8.2, .5)):
                q0 = pb - side * w / 2; obox(o, (q0[0], y0, q0[1]), (side[0] * w, 0, side[1] * w), (0, y1 - y0, 0), (dirv[0] * d1, 0, dirv[1] * d1), B)
                cap = pb + dirv * d1; obox(o, (q0[0] + dirv[0] * d1 - dirv[0] * .02, y1 - .04, q0[1] + dirv[1] * d1 - dirv[1] * .02), (side[0] * w, 0, side[1] * w), (0, .1, 0), (-dirv[0] * (d1 * .6), 0, -dirv[1] * (d1 * .6)), TR)
            obox(o, (pb[0] - side[0] * .32, 0, pb[1] - side[1] * .32), (side[0] * .64, 0, side[1] * .64), (0, 1.0, 0), (dirv[0] * .7, 0, dirv[1] * .7), G)

    # ── 제의실 두 채 (제단부 양옆 낮은 벽돌 방, 평지붕 + 난간 갓돌) ──
    u0, u1, w0, w1 = SAC
    for s in (-1, 1):
        a, b = (u0, s * w1), (u1, s * w1)
        for (p, q) in (((u0, s * w1), (u1, s * w1)), ((u1, s * w1), (u1, s * w0))):
            F = WF(p, q, (u0 + 1, s * (w0 + w1) / 2))
            ops = [dict(kind="rect", t=F.L / 2 + (.9 if F.L > 3 else 0), w=.8, yb=1.7, yt=3.2)]
            if F.L > 3: ops.append(dict(kind="rect", t=.9, w=1.0, yb=0.0, yt=2.3, sill=False))
            wall(F, o, None, 0, F.L, 0, 5.2, .4, ops, B, None, COL["trim_sh"], inner=False)
            F.box(o, -.01, F.L + .01, 0, .9, 0, .08, G)
            for op in ops:
                F.box(o, op["t"] - op["w"] / 2 - .12, op["t"] + op["w"] / 2 + .12, op["yt"], op["yt"] + .22, 0, .08, TR)
                if op["yb"] > 0: F.box(o, op["t"] - op["w"] / 2 - .1, op["t"] + op["w"] / 2 + .1, op["yb"] - .12, op["yb"], 0, .1, TR); window_glass(o, F, op, -.15, mull=(1, 1))
                else: door_leaf(o, F, op["t"] - op["w"] / 2, op["t"] + op["w"] / 2, 0, op["yt"], -.12, COL["door"], 2)
            F.box(o, -.05, F.L + .05, 5.2, 5.38, -.05, .08, TR)
        ubox(o, u0, u1 - .3, 4.7, 4.75, min(s * w0, s * (w1 - .3)), max(s * w0, s * (w1 - .3)), COL["roof2"])

    # ── 지붕 ──
    _roofs(o)


def _stone_cross(m, p, h):
    c = COL["trim"]; u, y, v = p
    ubox(m, u - .09, u + .09, y, y + h, v - .09, v + .09, c)
    ubox(m, u - .09, u + .09, y + h * .58, y + h * .72, v - .36, v + .36, c)


def _roof_plane(m, P00, P01, P10, P11, col, n=6, th=0.2):
    """네 꼭짓점(처마 둘, 마루 둘) 지붕 판: 윗면을 띠로 나누고, 처마 끝은 두께(물막이)까지."""
    A = [np.asarray(p, float) for p in (P00, P01, P10, P11)]
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n
        a0 = A[0] + (A[1] - A[0]) * f0; a1 = A[0] + (A[1] - A[0]) * f1; b0 = A[2] + (A[3] - A[2]) * f0; b1 = A[2] + (A[3] - A[2]) * f1
        m.quad(a0, a1, b1, b0, col if k % 2 == 0 else COL["roof2"])
    dn = np.array([0, -th, 0])
    m.quad(A[0], A[1], A[1] + dn, A[0] + dn, COL["gutter"])


def _roofs(o):
    R, oh = COL["roof"], .45
    ye = EAVE - oh * PITCH
    # 신자석 지붕(정면 박공 뒤 → 교차부 끝) — 마루 RIDGE
    for s in (-1, 1):
        yv = ye + (HW + oh - SV0) * PITCH                                         # 옆 탑 사이(정면 뒤)는 탑 안쪽 면까지만 — 처마가 탑 밖으로 삐죽 나오지 않게
        _roof_plane(o, (0.4, yv, s * SV0), (SX1, yv, s * SV0), (0.4, RIDGE, 0), (SX1, RIDGE, 0), R, 3)
        _roof_plane(o, (SX1, ye, s * (HW + oh)), (TR_END, ye, s * (HW + oh)), (SX1, RIDGE, 0), (TR_END, RIDGE, 0), R, 9)
        p0 = V3(SX1, ye, s * (HW + oh)); p1 = V3(TR_END, ye, s * (HW + oh))
        tube(o, [p0 + V3(0, -.05, s * .08), p1 + V3(0, -.05, s * .08)], .1, COL["gutter"], 6)      # 물받이
    ubox(o, 0.4, TR_END + .05, RIDGE - .06, RIDGE + .14, -.14, .14, COL["ridge"])
    # 동쪽 박공벽(제단부 지붕 위로 드러난 신자석 지붕 끝)
    F = WF((TR_END, HW), (TR_END, -HW), (30, 0))
    top = lambda t: EAVE + (HW - abs(t - HW)) * PITCH + .3
    bot = lambda t: max(8.7, EAVE + (CH_HW + .45 - abs(t - HW)) * PITCH - .2)   # 제단부 지붕 위에서부터 (안쪽 둥근 천장을 뚫지 않게)
    ts = sorted(set(np.linspace(0, F.L, 29)) | {HW - CH_HW - .45, HW + CH_HW + .45, HW})
    for ta, tb in zip(ts[:-1], ts[1:]):
        for d, flip in ((0.0, False), (-.5, True)):
            qa = [F.p(ta, bot(ta), d), F.p(tb, bot(tb), d), F.p(tb, top(tb), d), F.p(ta, top(ta), d)]
            o.quad(*(qa[::-1] if flip else qa), COL["brick"])
    for e in (0, F.L):
        F.box(o, e - .3 if e else -.3, e + .3 if e else .3, 8.6, 9.25, -.5, .25, COL["trim"])
    for (ta, tb) in ((-.3, HW), (HW, F.L + .3)):
        slope_bar(o, F.p(ta, top(min(max(ta, 0), F.L)) - .06, .12), F.p(tb, top(min(max(tb, 0), F.L)) - .06, .12), None, .64, .2, COL["trim"], F=F)
    _stone_cross(o, F.p(HW, top(HW) + .05, -.25), 1.3)
    # 익랑 지붕 (마루는 신자석 지붕에 파묻혀 끝나요)
    um = (NAVE_END + TR_END) / 2; hw_t = (TR_END - NAVE_END) / 2
    yr = EAVE + hw_t * PITCH
    vin = HW - (yr - EAVE) / PITCH - .2
    for s in (-1, 1):
        for side in (-1, 1):
            ue = um + side * (hw_t + oh)
            _roof_plane(o, (ue, ye, s * vin), (ue, ye, s * (TR_HW - .1)), (um, yr, s * vin), (um, yr, s * (TR_HW - .1)), R, 6)
        ubox(o, um - .14, um + .14, yr - .06, yr + .14, min(s * vin, s * (TR_HW - .1)), max(s * vin, s * (TR_HW - .1)), COL["ridge"])
    # 제단부 지붕 + 앱스 뾰족 지붕(반 원뿔)
    yc = EAVE + CH_HW * PITCH
    for s in (-1, 1):
        _roof_plane(o, (TR_END - .3, ye, s * (CH_HW + oh)), (APSE_C, ye, s * (CH_HW + oh)), (TR_END - .3, yc, 0), (APSE_C, yc, 0), R, 4)
    ubox(o, TR_END - .3, APSE_C, yc - .06, yc + .14, -.14, .14, COL["ridge"])
    rr = (CH_HW + oh) / math.cos(math.radians(18))
    ap = V3(APSE_C, yc, 0)
    E = [V3(APSE_C + rr * math.cos(a), ye, rr * math.sin(a)) for a in np.radians(np.linspace(-90, 90, 6))]
    E[0] = V3(APSE_C, ye, -(CH_HW + oh)); E[-1] = V3(APSE_C, ye, CH_HW + oh)
    for k in range(5):
        for j in range(3):
            f0, f1 = j / 3, (j + 1) / 3
            a0, b0 = ap + (E[k] - ap) * f0, ap + (E[k + 1] - ap) * f0
            a1, b1 = ap + (E[k] - ap) * f1, ap + (E[k + 1] - ap) * f1
            if j == 0: o.tri(ap, a1, b1, R)
            else: o.quad(a0, a1, b1, b0, R if j % 2 else COL["roof2"])
        o.quad(E[k], E[k + 1], E[k + 1] + V3(0, -.2, 0), E[k] + V3(0, -.2, 0), COL["gutter"])
        tube(o, [ap + V3(0, .08, 0), E[k] + V3(0, .1, 0)], .07, COL["ridge"], 4)
    ball(o, APSE_C, yc + .2, 0, .14, COL["ridge"], 6, 4)


# ───────────────────────────── 조각상·가구 ─────────────────────────────
def statue(m, u, y, v, yaw, robe, mantle=None, h=1.5, pose="open", halo=None, base=None):
    """흰 대리석·금빛 성상: 긴 옷(돌림 모양) + 망토 + 머리 + 팔. yaw = 바라보는 쪽(+u 에서 반시계)."""
    mantle = robe if mantle is None else mantle
    c, s_ = math.cos(yaw), math.sin(yaw)
    def P(f, side, yy): return V3(u + f * c + side * s_, y + yy, v - f * s_ + side * c)
    k = h / 1.5
    if base is not None:
        lathe_r(m, u, v, [(.26 * k, y - .12 * k), (.26 * k, y), (.22 * k, y + .001)], base, 12)
    prof = [(.22 * k, 0), (.21 * k, .25 * k), (.17 * k, .7 * k), (.15 * k, 1.0 * k), (.16 * k, 1.12 * k), (.12 * k, 1.22 * k), (.06 * k, 1.26 * k)]
    lathe_r(m, u, v, [(r, y + yy) for r, yy in prof], robe, 12)
    # 망토: 등 쪽 반원 덮개 (어깨에서 발목까지 넓어져요)
    rows = []
    for yy, r in ((1.2 * k, .19 * k), (.9 * k, .22 * k), (.5 * k, .25 * k), (.12 * k, .27 * k)):
        rows.append([P(-r * math.cos(a) * .9, r * math.sin(a), yy) for a in np.linspace(-1.75, 1.75, 9)])
    for a in range(len(rows) - 1):
        for j in range(8): m.quad(rows[a][j], rows[a][j + 1], rows[a + 1][j + 1], rows[a + 1][j], mantle)
    ball(m, *P(.01, 0, 1.36 * k)[[0, 1, 2]], .095 * k, COL["mary"] if robe is not COL["gold"] else COL["gold"], 10, 6)
    ball(m, *P(-.02, 0, 1.39 * k)[[0, 1, 2]], .1 * k, mantle, 10, 6) if mantle is not robe else None
    for side in (-1, 1):
        sh = P(0, side * .15 * k, 1.17 * k)
        if pose == "open": el, ha = P(.1 * k, side * .27 * k, .95 * k), P(.22 * k, side * .36 * k, .88 * k)
        elif pose == "pray": el, ha = P(.12 * k, side * .16 * k, .95 * k), P(.2 * k, side * .02 * k, 1.1 * k)
        else: el, ha = P(.08 * k, side * .2 * k, .9 * k), P(.16 * k, side * .1 * k, .8 * k)
        tube(m, [sh, el, ha], .045 * k, robe, 6)
        ball(m, *ha, .035 * k, COL["mary"] if robe is not COL["gold"] else COL["gold"], 6, 4)
    if halo is not None:
        hc = P(-.06 * k, 0, 1.4 * k); a1 = np.array([s_, 0, c]); a2 = np.array([0, 1.0, 0])
        pts = [hc + .16 * k * (math.cos(t) * a1 + math.sin(t) * a2) for t in np.linspace(0, 2 * math.pi, 17)]
        tube(m, pts, .015 * k, halo, 4)


def pew(m, u, v0, v1, y=FLOOR, kneel=True):
    """긴 나무 의자(제단 쪽 = +u 를 봐요): 등받이·앉는 판·양끝 판·무릎 받침."""
    W, D = COL["pew"], COL["pew2"]
    ubox(m, u + .02, u + .46, y + .42, y + .47, v0 + .05, v1 - .05, W)                 # 앉는 판
    obox(m, (u - .02, y + .47, v0 + .05), (.05, 0, 0), (-.06, .5, 0), (0, 0, v1 - v0 - .1), W)   # 등받이(조금 젖힘)
    ubox(m, u - .1, u - .02, y + .9, y + .99, v0 + .05, v1 - .05, D)                     # 등받이 위 손잡이(뒤 사람 책 받침)
    ubox(m, u + .1, u + .14, y + .1, y + .42, v0 + .05, v1 - .05, D)                     # 앞판
    if kneel: ubox(m, u + .58, u + .74, y + .1, y + .17, v0 + .1, v1 - .1, COL["kneel"])
    for vv in (v0, v1 - .06):                                                          # 양 끝 판 (둥근 어깨)
        pts = [(u - .12, 0), (u + .5, 0), (u + .5, .52), (u + .4, .62), (u + .2, .66), (u + .02, .84), (u - .06, 1.0), (u - .12, 1.0)]
        for (a, b) in zip(pts, pts[1:] + pts[:1]):
            m.quad(V3(a[0], y + a[1], vv), V3(b[0], y + b[1], vv), V3(b[0], y + b[1], vv + .06), V3(a[0], y + a[1], vv + .06), D)
        for vz in (vv, vv + .06):
            c = V3(u + .16, y + .45, vz)
            for (a, b) in zip(pts, pts[1:] + pts[:1]): m.tri(c, V3(a[0], y + a[1], vz), V3(b[0], y + b[1], vz), D)


def globe_lamp(m, u, y, v, r=.2, rod_to=None):
    if rod_to is not None: lathe_r(m, u, v, [(.012, y + r), (.012, rod_to)], COL["iron"], 5, ycap=False)
    lathe_r(m, u, v, [(.05, y + r * .95), (.07, y + r * 1.05), (.03, y + r * 1.25)], COL["brass"], 8)
    ball(m, u, y, v, r, COL["white"], 12, 7)


# ───────────────────────────── 안쪽 ─────────────────────────────
def _inside_floor(u, v):
    """그 자리 안쪽 바닥 높이 (없으면 None)."""
    if u < .75 or abs(v) > TR_HW - T: return None
    if u < SX1 and abs(v) > SV0: return None
    if u < TR_IN0 and abs(v) > HW - T: return None
    if u > TR_IN1 and abs(v) > CH_HW - T: return None
    if u > APSE_C and math.hypot(u - APSE_C, v) > CH_HW - T + .02: return None
    if u > TR_IN1 or (u >= 37.1 and abs(v) <= 5.2): return SANCT
    return FLOOR


def build_interior(mi, mc, ART, LAMPS, SPOTS):
    PL, PL2 = COL["plaster"], COL["plaster2"]
    # ── 바닥: 0.6 m 대리석 바둑판(크림·장밋빛 회색), 제단부는 흰 대리석 ──
    S = .6
    for i in range(int((APSE_C + 3.2 - .75) / S) + 1):
        for j in range(int(2 * (TR_HW - T) / S) + 1):
            u0, v0 = .75 + i * S, -(TR_HW - T) + j * S; u1, v1 = u0 + S, v0 + S
            # 네모 구역 경계로 자르기
            for (a0, a1, b0, b1) in ((.75, TR_IN0, -(HW - T), HW - T), (TR_IN0, TR_IN1, -(TR_HW - T), TR_HW - T), (TR_IN1, APSE_C + 3.2, -(CH_HW - T), CH_HW - T)):
                cu0, cu1, cv0, cv1 = max(u0, a0), min(u1, a1), max(v0, b0), min(v1, b1)
                if cu1 - cu0 < 1e-3 or cv1 - cv0 < 1e-3: continue
                mu, mv = (cu0 + cu1) / 2, (cv0 + cv1) / 2
                if mu < SX1 and abs(mv) > SV0: continue
                if mu > APSE_C and math.hypot(mu - APSE_C, mv) > CH_HW - T + .35: continue
                y = _inside_floor(mu, mv) or FLOOR
                if y > FLOOR + .1 and mu < 37.1 + 1e-6 and abs(mv) <= 5.2: y = FLOOR
                if mu < 37.1 and mu < TR_IN1: y = FLOOR
                elif abs(mv) > 5.2 and mu < TR_IN1: y = FLOOR
                else: y = SANCT
                chk = (i + j) % 2 == 0
                col = (COL["marble"] if chk else COL["marble2"]) if y > FLOOR + .1 else (COL["floor"] if chk else COL["floor2"])
                mi.quad(V3(cu0, y, cv0), V3(cu1, y, cv0), V3(cu1, y, cv1), V3(cu0, y, cv1), col)
    # 제단 오르는 세 계단 (교차부 가운데, |v| ≤ 5.2) + 옆면
    for k in range(3):
        ua = 36.2 + .3 * k; yk = FLOOR + .18 * (k + 1)
        ubox(mi, ua, 37.1, FLOOR, yk, -5.2, 5.2, COL["step"], top=COL["marble"])
    for s in (-1, 1): ubox(mi, 37.1, TR_IN1, FLOOR, SANCT, s * 5.2 - .001, s * 5.2 + .001, COL["step"])
    SPOTS["altar"] = (35.2, FLOOR, 0.0); SPOTS["nave"] = (18.0, FLOOR, 0.0); SPOTS["inside"] = (3.2, FLOOR, 0.0)

    # ── 둥근 기둥(회색) + 머리 장식, 교차부 네모 기둥 ──
    for u in COLS_U:
        for s in (-1, 1):
            v = s * COL_V
            ubox(mi, u - .42, u + .42, FLOOR, FLOOR + .32, v - .42, v + .42, COL["column2"])
            lathe_r(mi, u, v, [(.38, FLOOR + .32), (.36, FLOOR + .42), (.32, FLOOR + .5), (.31, FLOOR + 2.5), (.29, 5.0), (.34, 5.02), (.34, 5.1), (.31, 5.12)],
                    [COL["column2"], COL["column2"], COL["column"], COL["column"], COL["capital"], COL["capital"], COL["capital"]], 16, ycap=False)
            lathe_r(mi, u, v, [(.31, 5.12), (.36, 5.25), (.45, 5.42), (.5, 5.5)], COL["capital"], 16, ycap=False)
            for a in range(8):                                                     # 머리 장식 잎(간단한 코린트풍)
                t = a * math.pi / 4
                p0 = V3(u + .32 * math.cos(t), 5.14, v + .32 * math.sin(t)); p1 = V3(u + .46 * math.cos(t), 5.44, v + .46 * math.sin(t))
                tube(mi, [p0, p1 + V3(0, .02, 0)], .05, COL["plaster2"], 4)
            ubox(mi, u - .45, u + .45, 5.5, 5.64, v - .45, v + .45, COL["capital"])
            if True:                                                               # 기둥 벽등(흰 공) — 신자석 쪽
                b = V3(u, 3.4, v - s * .34)
                globe_lamp(mc, u, 3.55, v - s * .55, .14)
                ubox(mc, u - .03, u + .03, 3.3, 3.42, min(v - s * .31, v - s * .55), max(v - s * .31, v - s * .55), COL["brass"])
                LAMPS.setdefault("in", []).append([u, 3.55, v - s * .55])
    for u in (TR_IN0, TR_IN1):
        for s in (-1, 1):
            v = s * COL_V
            ubox(mi, u - .5, u + .5, FLOOR, FLOOR + .4, v - .5, v + .5, COL["column2"])
            ubox(mi, u - .45, u + .45, FLOOR + .4, 7.62, v - .45, v + .45, COL["plaster2"])
            ubox(mi, u - .55, u + .55, 7.62, 7.82, v - .55, v + .55, COL["capital"])
            ubox(mi, u - .45, u + .45, 7.82, 9.3, s * 3.2, s * 3.8, PL)

    # ── 아케이드 벽(기둥 위 아치 + 위쪽 벽, 둥근 색유리 창) ──
    for s in (-1, 1):
        a, b = (.75, s * 3.2), (TR_IN0 - .45, s * 3.2)
        F = WF(a, b, (10, s * 5.0))
        ops = []
        cols = COLS_U + [TR_IN0]
        for u0, u1 in zip(cols[:-1], cols[1:]):
            ops.append(arch_op((u0 + u1) / 2 - .75, (u1 - u0) - .9, 5.62, 5.62, sill=False))
        wall(F, mi, mi, 0, F.L, 5.62, 9.3, .6, ops, PL, PL, COL["plaster_sh"])
        ubox(mi, .75, cols[0] - .45, 5.62, 5.621, min(s * 3.2, s * 3.8), max(s * 3.2, s * 3.8), COL["plaster_sh"])   # 다락 위 벽 밑면
        for u in COLS_U: F.box(mi, u - .75 - .22, u - .75 + .22, 5.64, 9.1, 0, .08, PL2)
        F.box(mi, -.01, F.L + .45, 9.08, 9.3, 0, .18, PL2)
        for op in ops: arch_ring(mi, F, op["t"], op["ys"], op["w"] / 2, op["w"] / 2 + .2, 0, .05, PL2, 12)
        for k, u in enumerate(WIN_U[1:]):
            yc = 8.42
            ring_band(mc, F, u - .75, yc, .36, .48, 0, .07, COL["trim2"], 20)
            p = F.p(u - .75, yc, .015)
            ART.append(dict(name="oculus%d" % (k % 4), at=[float(p[0]), yc, float(p[2])], w=.76, h=.76, yaw=0.0 if s < 0 else math.pi))
    # 아일 천장(7.6 m, 기둥마다 가로보) + 바깥벽 안쪽 기둥띠·징두리·십자가의 길 14처
    for s in (-1, 1):
        v0, v1 = sorted((s * 3.8, s * (HW - T)))
        mc.quad(V3(.75, 7.6, v0), V3(TR_IN0 - .45, 7.6, v0), V3(TR_IN0 - .45, 7.6, v1), V3(.75, 7.6, v1), PL2)
        for u in COLS_U + [TR_IN0 - .2]:
            ubox(mc, u - .18, u + .18, 7.22, 7.6, v0, v1, PL)
        ubox(mc, TR_IN0 - .45, TR_IN0 + .1, 7.22, 7.9, v0, v1, PL)
        F = WF((NAVE_END, s * (HW - T)), (SX1, s * (HW - T)), (10, 0))            # 바깥벽 안쪽 면(신자석 쪽을 봐요): t = NAVE_END − u
        tu = lambda u: NAVE_END - u
        for u in COLS_U:
            F.box(mi, tu(u) - .2, tu(u) + .2, 1.42, 7.22, 0, .06, PL2)
        F.box(mi, 0, F.L, FLOOR, 1.35, .004, .03, COL["wainscot"], skip=("f3",)); F.box(mi, 0, F.L, 1.35, 1.42, .004, .06, COL["wood"])
        for k, u in enumerate(COLS_U):                                             # 십자가의 길: 북쪽 1~7, 남쪽 8~14
            t = tu(u)
            F.box(mi, t - .27, t + .27, 1.95, 2.72, .06, .12, COL["wood"])
            F.box(mi, t - .21, t + .21, 2.02, 2.62, .12, .14, COL["plaque"])
            F.box(mi, t - .03, t + .03, 2.72, 3.02, .06, .1, COL["wood"]); F.box(mi, t - .1, t + .1, 2.86, 2.92, .06, .1, COL["wood"])
            for (dy, dt) in ((.15, -.06), (.05, .08), (-.08, -.02)):                 # 부조 속 사람 모양(작은 돌기)
                F.box(mi, t + dt - .04, t + dt + .04, 2.32 + dy - .12, 2.32 + dy + .08, .14, .17, COL["plaster_sh"])

    # ── 둥근 천장(신자석), 십자 팔 천장, 제단부·반구 천장 ──
    n = 18
    A = np.linspace(0, math.pi, n + 1)
    vault = lambda u, a, r=3.2: V3(u, 9.3 + r * math.sin(a), r * math.cos(a))
    us = [.75] + [x for x in COLS_U] + [TR_IN0, 37.7, TR_IN1]
    for u0, u1 in zip(us[:-1], us[1:]):
        for k in range(n):
            mc.quad(vault(u0, A[k]), vault(u1, A[k]), vault(u1, A[k + 1]), vault(u0, A[k + 1]), PL2 if k % 2 else COL["cream"])
    for u in COLS_U + [TR_IN0, TR_IN1]:                                            # 가로 갈빗대(띠)
        for k in range(n):
            a0, a1 = A[k], A[k + 1]
            for (ua, ub) in ((u - .2, u + .2),):
                mc.quad(vault(ua, a0, 3.08), vault(ub, a0, 3.08), vault(ub, a1, 3.08), vault(ua, a1, 3.08), PL)
                mc.quad(vault(ua, a0, 3.08), vault(ua, a1, 3.08), vault(ua, a1, 3.2), vault(ua, a0, 3.2), PL)
                mc.quad(vault(ub, a0, 3.08), vault(ub, a1, 3.08), vault(ub, a1, 3.2), vault(ub, a0, 3.2), PL)
    um, rt = (TR_IN0 + TR_IN1) / 2, (TR_IN1 - TR_IN0) / 2
    for s in (-1, 1):
        tv = lambda vv, a: V3(um + rt * math.cos(a), 7.8 + rt * math.sin(a), vv)
        vs = [s * 3.2, s * 6.3, s * (TR_HW - T)]
        for va, vb in zip(vs[:-1], vs[1:]):
            for k in range(n): mc.quad(tv(va, A[k]), tv(vb, A[k]), tv(vb, A[k + 1]), tv(va, A[k + 1]), PL2 if k % 2 else COL["cream"])
        for vv in (s * 3.3, s * 6.3):
            for k in range(n): mc.quad(tv(vv - .2, A[k]), tv(vv + .2, A[k]), tv(vv + .2, A[k + 1]), tv(vv - .2, A[k + 1]), PL)
        # 교차부 옆 큰 아치 위 벽(신자석 둥근 천장 아래 빈틈을 막아요)
        for k in range(12):
            ua, ub = TR_IN0 + .45 + (TR_IN1 - TR_IN0 - .9) * k / 12, TR_IN0 + .45 + (TR_IN1 - TR_IN0 - .9) * (k + 1) / 12
            ya = 7.8 + math.sqrt(max(rt ** 2 - (ua - um) ** 2, 0)); yb = 7.8 + math.sqrt(max(rt ** 2 - (ub - um) ** 2, 0))
            if ya < 9.3 or yb < 9.3:
                mc.quad(V3(ua, min(ya, 9.3), s * 3.2), V3(ub, min(yb, 9.3), s * 3.2), V3(ub, 9.3, s * 3.2), V3(ua, 9.3, s * 3.2), PL)
    # 제단부 아치 벽(신자석 천장 ↔ 제단부 천장 사이 반달 벽, u = TR_IN1)
    for k in range(24):
        va, vb = -3.2 + 6.4 * k / 24, -3.2 + 6.4 * (k + 1) / 24
        top = lambda vv: 9.3 + math.sqrt(max(3.2 ** 2 - vv * vv, 0))
        bot = lambda vv: 8.0 + math.sqrt(max(9.0 - vv * vv, 0)) if abs(vv) < 3.0 else 8.0
        for uu in (TR_IN1, TR_IN1 + .3):
            mc.quad(V3(uu, bot(va), va), V3(uu, bot(vb), vb), V3(uu, top(vb), vb), V3(uu, top(va), va), PL)
    ch = lambda u, a: V3(u, 8.0 + 3.0 * math.sin(a), 3.0 * math.cos(a))
    for k in range(n):
        mc.quad(ch(TR_IN1, A[k]), ch(APSE_C, A[k]), ch(APSE_C, A[k + 1]), ch(TR_IN1, A[k + 1]), COL["apse2"] if k % 2 else COL["apse"])
    for u in (TR_IN1 + .15,):
        for k in range(n): mc.quad(ch(u - .15, A[k]), ch(u + .15, A[k]), ch(u + .15, A[k + 1]), ch(u - .15, A[k + 1]), COL["gold"])
    # 반구 천장(짙은 청록 + 금빛 갈빗대 8 + 금 띠), 사진 8·10
    ne, na = 8, 14
    dome = lambda e, a, r=3.0: V3(APSE_C + r * math.cos(e) * math.cos(a), 8.0 + r * math.sin(e), r * math.cos(e) * math.sin(a))
    E = np.linspace(0, math.pi / 2, ne + 1); AA = np.linspace(-math.pi / 2, math.pi / 2, na + 1)
    for i in range(ne):
        for j in range(na):
            mc.quad(dome(E[i], AA[j]), dome(E[i], AA[j + 1]), dome(E[i + 1], AA[j + 1]), dome(E[i + 1], AA[j]), COL["apse"] if (i + j) % 3 else COL["apse2"])
    for a in np.linspace(-math.pi / 2, math.pi / 2, 9):
        tube(mc, [dome(e, a, 2.97) for e in np.linspace(0, math.pi / 2, 9)], .05, COL["gold"], 4)
    for e in (0.0, .9):
        tube(mc, [dome(e, a, 2.95) for a in np.linspace(-math.pi / 2, math.pi / 2, 17)], .07 if e == 0 else .04, COL["gold"], 4)
    rng = np.random.default_rng(37)
    for _ in range(46):                                                            # 금빛 별
        e, a = rng.uniform(.25, 1.35), rng.uniform(-1.4, 1.4); p = dome(e, a, 2.96); nrm = (p - V3(APSE_C, 8.0, 0)) / 3.0
        t1 = np.cross(nrm, [0, 1, 0]); t1 /= np.linalg.norm(t1) + 1e-9; t2 = np.cross(nrm, t1)
        mc.quad(p + t1 * .05, p + t2 * .05, p - t1 * .05, p - t2 * .05, COL["gold2"])
    # 서쪽 벽 위(종탑 쪽) 다락 높이 아래 둥근 천장 끝 막음: 서쪽 벽 안쪽 면이 덮어요.

    # ── 성가대석(다락) + 파이프 오르간 ──
    LU = 5.0
    ubox(mi, .75, LU, 4.15, 4.5, -3.2, 3.2, COL["wood"], top=COL["pew"])
    for k in range(25):                                                            # 난간 살
        v = -3.0 + 6.0 * k / 24
        ubox(mi, LU - .08, LU - .02, 4.5, 5.35, v - .025, v + .025, COL["pew2"])
    ubox(mi, LU - .12, LU + .02, 5.35, 5.45, -3.2, 3.2, COL["pew"]); ubox(mi, LU - .02, LU + .04, 4.0, 4.5, -3.2, 3.2, COL["plaster2"])
    for s in (-1, 1):
        lathe_r(mi, LU - .25, s * 1.9, [(.2, FLOOR), (.18, FLOOR + .2), (.15, 3.9), (.22, 4.15)], [COL["column2"], COL["column"], COL["capital"]], 10)
    ubox(mi, .95, 1.75, 4.5, 7.6, -2.3, 2.3, COL["wood"], top=COL["pew2"])
    for g, (vc, n_, h0) in enumerate(((-1.55, 7, 1.6), (0.0, 9, 2.3), (1.55, 7, 1.6))):
        for k in range(n_):
            vv = vc - .42 + .84 * k / (n_ - 1); hh = h0 * (1 - .35 * abs(k - (n_ - 1) / 2) / ((n_ - 1) / 2))
            lathe_r(mi, 1.85, vv, [(.045, 5.3), (.045, 5.3 + hh)], COL["organ"], 8)
            lathe_r(mi, 1.85, vv, [(.012, 5.0), (.045, 5.3)], COL["organ2"], 8, ycap=False)
            ubox(mi, 1.89, 1.9, 5.42, 5.5, vv - .02, vv + .02, COL["dark"])
        ubox(mi, 1.75, 2.0, 5.3 + h0 + .05, 5.3 + h0 + .2, vc - .55, vc + .55, COL["pew"])
    ubox(mi, 1.75, 1.95, 4.5, 5.0, -2.3, 2.3, COL["pew2"])

    # ── 성수대 + 신자석 의자 ──
    for s in (-1, 1):
        lathe_r(mi, 2.1, s * 1.75, [(.14, FLOOR), (.1, FLOOR + .1), (.06, FLOOR + .8), (.22, FLOOR + .95), (.24, FLOOR + 1.05)], COL["marble2"], 12)
        lathe_r(mi, 2.1, s * 1.75, [(.2, FLOOR + 1.02), (.05, FLOOR + .99)], COL["glass"], 12, ycap=False)
    u = 7.4
    while u < 35.6:
        for s in (-1, 1): pew(mi, u, *(sorted((s * .95, s * 3.0))))
        u += .95
    SPOTS["pew"] = (21.3, FLOOR, 2.0)

    # ── 제단부: 새 제대, 독서대, 주교좌, 옛 높은 제대 + 감실 탑, 성상 ──
    Y = SANCT
    ubox(mi, 38.7, 39.6, Y, Y + .95, -1.25, 1.25, COL["marble"], top=COL["white"])
    ubox(mi, 38.66, 38.7, Y + .15, Y + .8, -.9, .9, COL["gold"])
    for vv in (-.95, .95): ubox(mi, 38.64, 38.7, Y + .05, Y + .9, vv - .12, vv + .12, COL["marble2"])
    ubox(mi, 38.6, 39.7, Y + .95, Y + 1.0, -1.35, 1.35, COL["white"])
    for vv in (-1.1, 1.1):
        lathe_r(mi, 39.15, vv, [(.06, Y + 1.0), (.03, Y + 1.05), (.02, Y + 1.3), (.04, Y + 1.32)], COL["gold"], 8)
        lathe_r(mi, 39.15, vv, [(.018, Y + 1.32), (.018, Y + 1.5)], COL["white"], 6)
    ubox(mi, 37.7, 38.1, Y, Y + 1.1, -3.05, -2.55, COL["wood"]); obox(mi, (37.62, Y + 1.1, -3.1), (.56, 0, 0), (0, .12, 0), (0, 0, .6), COL["pew"])
    ubox(mi, 41.6, 42.3, Y, Y + .5, 1.8, 2.6, COL["pew"]); ubox(mi, 42.2, 42.32, Y + .5, Y + 1.9, 1.8, 2.6, COL["pew"])
    ubox(mi, 41.65, 42.2, Y + .5, Y + .58, 1.85, 2.55, COL["red"]); ubox(mi, 42.18, 42.22, Y + .6, Y + 1.75, 1.9, 2.5, COL["red"])
    for vv in (1.8, 2.54): ubox(mi, 41.6, 42.3, Y + .5, Y + .8, vv, vv + .06, COL["pew2"])
    gable_cap(mi, WF((42.3, 2.6), (42.3, 1.8), (41, 2.2)), .4, Y + 1.9, .8, .1, 0, .12, COL["gold"], .35)
    for vv in (-2.3, -1.6):
        ubox(mi, 41.7, 42.2, Y, Y + .45, vv - .25, vv + .25, COL["pew"]); ubox(mi, 42.15, 42.22, Y + .45, Y + 1.1, vv - .25, vv + .25, COL["pew"])
    # 옛 높은 제대 + 고딕 감실 탑 (흰 바탕 + 금빛)
    HU = APSE_C + 1.2
    ubox(mi, HU - .4, HU + .45, Y, Y + .3, -1.9, 1.9, COL["marble2"], top=COL["marble"])
    ubox(mi, HU - .25, HU + .45, Y + .3, Y + 1.15, -1.7, 1.7, COL["white"])
    ubox(mi, HU - .29, HU - .25, Y + .45, Y + 1.0, -1.4, 1.4, COL["gold"])
    ubox(mi, HU, HU + .45, Y + 1.15, Y + 1.45, -1.5, 1.5, COL["marble"])
    for k, vv in enumerate((-1.25, -.85, .85, 1.25)):
        lathe_r(mi, HU + .1, vv, [(.05, Y + 1.45), (.03, Y + 1.5), (.02, Y + 1.85), (.035, Y + 1.88)], COL["gold"], 8)
        lathe_r(mi, HU + .1, vv, [(.016, Y + 1.88), (.016, Y + 2.1)], COL["white"], 6)
    tb = WF((HU - .1, .38), (HU - .1, -.38), (HU + 1, 0))
    ubox(mi, HU - .1, HU + .45, Y + 1.45, Y + 2.45, -.38, .38, COL["white"])
    tb.box(mi, .16, .6, Y + 1.6, Y + 2.15, 0, .02, COL["gold"])
    fan(mi, [tb.p(.38 + .22 * math.cos(a), Y + 2.15 + .22 * math.sin(a), .02) for a in np.linspace(0, math.pi, 9)], COL["gold"])
    for k, (vv, hh) in enumerate(((-.42, 1.0), (.42, 1.0))):
        ubox(mi, HU - .05, HU + .25, Y + 1.45, Y + 2.45 + hh * .4, vv - .08, vv + .08, COL["white"])
        lathe_r(mi, HU + .1, vv, [(.1, Y + 2.45 + hh * .4), (.01, Y + 3.15 + hh * .4)], COL["gold"], 4, rot=math.pi / 4)
    lathe_r(mi, HU + .18, 0, [(.42, Y + 2.45), (.42, Y + 2.6), (.3, Y + 2.62), (.3, Y + 3.3), (.02, Y + 4.4)], [COL["gold"], COL["white"], COL["white"], COL["gold"]], 4, rot=math.pi / 4)
    statue(mi, HU + .18, Y + 4.4, 0, math.pi, COL["gold"], COL["gold"], h=1.1, pose="open")
    lathe_r(mi, HU - .9, 1.6, [(.08, Y), (.05, Y + .05), (.03, Y + 1.6), (.09, Y + 1.65)], COL["brass"], 8)
    ball(mi, HU - .9, Y + 1.75, 1.6, .07, COL["red"], 8, 5)                         # 감실 등(빨간 불)
    LAMPS.setdefault("red", []).append([HU - .9, Y + 1.75, 1.6])
    # 매단 십자가 (제단부 아치 아래)
    cu_ = TR_IN1 - .2
    for vv in (-.5, .5): lathe_r(mc, cu_, vv, [(.008, 7.5), (.008, 11.0)], COL["iron"], 4, ycap=False)
    ubox(mi, cu_ - .05, cu_ + .05, 5.2, 7.7, -.07, .07, COL["pew2"]); ubox(mi, cu_ - .05, cu_ + .05, 7.0, 7.12, -.75, .75, COL["pew2"])
    statue(mi, cu_ - .12, 5.95, 0, math.pi, COL["cream"], COL["cream"], h=1.25, pose="cross")
    # 교차부 기둥의 성모상(북)·요셉상(남) + 익랑 작은 제대
    for s, robe, mantle in ((-1, COL["mary"], COL["mary_blue"]), (1, COL["cream"], COL["joseph"])):
        ubox(mi, TR_IN0 - .78, TR_IN0 - .45, 2.3, 2.5, s * COL_V - .3, s * COL_V + .3, COL["capital"])
        statue(mi, TR_IN0 - .62, 2.5, s * COL_V, math.pi, robe, mantle, h=1.3, pose="pray" if s < 0 else "hold", halo=COL["gold"])
        sv = s * (TR_HW - T)
        ubox(mi, TR_IN1 - .9, TR_IN1, FLOOR, FLOOR + 1.0, sv - s * 3.6 - 1.0, sv - s * 3.6 + 1.0, COL["marble"], top=COL["white"]) if False else None
        ubox(mi, TR_IN1 - .7, TR_IN1, FLOOR, FLOOR + .95, s * 6.6 - .95, s * 6.6 + .95, COL["marble"], top=COL["white"])
        ubox(mi, TR_IN1 - .72, TR_IN1 - .7, FLOOR + .2, FLOOR + .8, s * 6.6 - .7, s * 6.6 + .7, COL["gold"])
        ubox(mi, TR_IN1 - .45, TR_IN1, FLOOR + .95, FLOOR + 1.6, s * 6.6 - .35, s * 6.6 + .35, COL["marble2"])
        statue(mi, TR_IN1 - .25, FLOOR + 1.6, s * 6.6, math.pi, COL["mary"] if s < 0 else COL["white"], COL["mary_blue"] if s < 0 else COL["red"], h=1.5, pose="pray" if s < 0 else "open", halo=COL["gold"])
        for dv in (-.6, .6):
            lathe_r(mi, TR_IN1 - .45, s * 6.6 + dv, [(.05, FLOOR + .95), (.03, FLOOR + 1.0), (.02, FLOOR + 1.25)], COL["gold"], 6)
            lathe_r(mi, TR_IN1 - .45, s * 6.6 + dv, [(.015, FLOOR + 1.25), (.015, FLOOR + 1.4)], COL["white"], 6)
        for k in range(4):                                                         # 익랑 의자 (가운데를 봐요)
            uu = TR_IN0 + 1.2 + k * .95
            pew(mi, uu, *(sorted((s * 6.2, s * 9.0))))
    # ── 매단 둥근 등(신자석 두 줄) ──
    for u in WIN_U[1:]:
        for vv in (-1.7, 1.7):
            ytop = 9.3 + math.sqrt(3.2 ** 2 - vv * vv)
            globe_lamp(mc, u, 6.3, vv, .24, rod_to=ytop)
            LAMPS.setdefault("in", []).append([u, 6.3, vv])
    SPOTS["windows"] = (14.2, FLOOR, -5.2)


def build():
    out, inner, ceil = Mesh(), Mesh(), Mesh()
    ART, LAMPS, SPOTS = [], {}, {}
    build_exterior(out, inner, ART, LAMPS)
    build_interior(inner, ceil, ART, LAMPS, SPOTS)
    SPOTS["door"] = (-3.2, 0.0, 0.0)
    return dict(out=out, inner=inner, ceil=ceil, art=ART, lamps=LAMPS, spots=SPOTS)


if __name__ == "__main__":
    import sys, time
    t = time.time(); R = build()
    for k in ("out", "inner", "ceil"): print(k, "tris", len(R[k].i) // 3)
    print("art", len(R["art"]), "lamps", {k: len(v) if isinstance(v[0], list) else 1 for k, v in R["lamps"].items()}, "spots", R["spots"], f"{time.time() - t:.1f}s")
