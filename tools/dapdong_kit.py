"""답동성당 장면에서 함께 쓰는 도구: 재질 번호가 붙은 색, 벽·아치·돌림 모양. (AI 생성 아님, 2026-12-19)

좌표(성당 기준): u = 정면(서쪽 벽 바깥면, u=0)에서 제단 쪽(동쪽), v = 남쪽(정면에서 볼 때 오른쪽), y = 위. y = 0 은 성당 앞 화강석 단의 높이.
재질 번호(MAT)는 walk-3d.js 의 churchSurface 가 읽어, 벽돌·슬레이트·쌓은 돌 무늬를 실제 크기로 그려요."""
import math
import numpy as np
import glbkit
from glbkit import hexcol, tagged, tags_of

MAT = dict(rock=96, heap=97, asph=98, asph2=99, leafy=100, brick=101, rust=102, slate=103, ashlar=104, panel=105, terrazzo=106, tile=107, bpave=108, slab=109, wood=110, stucco=111, dome=112,
           step=113, rubble=114, tiles=115, plain=116, hwood=117, rstep=118, rib=119, far=120, stone=121, vpanel=122, turf=123, spanel=124, gtile=125, rtile=126, gabion=127, knob=94, pbrick=95, fgran=76, otile=85, stile=84, dia=83, gran=82, cobp=81, sqslab=80, rslab=79, unip=78, sq30=77, wpanel=128, gspk=129, wspk=130)


def M(col, mat):
    """색(#rrggbb 또는 [r,g,b])에 재질 번호를 붙여요."""
    return tagged(hexcol(col) if isinstance(col, str) else col, MAT[mat])


def _keep(a, c):
    t = int(tags_of(a)); return c if t == 255 else tagged(c, t)


def mix(a, b, t):
    """두 색 섞기 — 앞 색의 재질 번호를 이어받아요."""
    return _keep(a, glbkit.mix(a, b, t))


def V3(u, y, v): return np.array([u, y, v], float)


def shade(c, k): return mix(c, np.zeros(3), k)


def tint(c, k): return mix(c, np.ones(3), k)


# ── 색 (사진에서 고름). 둘째 값 = 재질 번호 이름
COL = {k: M(v, mt) for k, (v, mt) in dict(
    brick=("#8b4b3a", "brick"), brick_dk=("#753f33", "brick"), rust=("#8d5038", "rust"),
    ashlar=("#cdbfa5", "ashlar"), ashlar2=("#c2b49a", "ashlar"), trim=("#d3c8b3", "stone"), trim2=("#ded5c3", "stone"), trim_sh=("#b9ad97", "stone"), moss=("#a39a82", "stone"),
    step=("#d0c3ab", "step"), rstep=("#c9c6bd", "rstep"), slab=("#c6c3ba", "slab"), panel=("#d6d5cf", "panel"), wtile=("#d9dad6", "tile"), bpave=("#a4573f", "bpave"), rubble=("#a09a8c", "rubble"),
    roof=("#777064", "slate"), ridge=("#57524a", "stone"), dome=("#8b8474", "dome"), rib=("#a99f86", "dome"), lead=("#6d7678", "dome"), lead2=("#59625f", "dome"),
    gutter=("#3d3a37", "plain"), pipe=("#33312f", "plain"), iron=("#2c2e30", "plain"), louver=("#3c3c3a", "plain"), dark=("#1d1c1c", "plain"), core=("#6a6355", "plain"), glass_fr=("#4b5250", "plain"),
    door=("#6a4632", "wood"), door2=("#583a29", "wood"), door_fr=("#543624", "wood"), slat=("#8f9aa0", "plain"), transom=("#9c8c7a", "wood"), brass=("#b8923a", "plain"),
    plaster=("#efe6d2", "stucco"), plaster2=("#f5eedd", "stucco"), plaster_sh=("#ddd2ba", "stucco"), column=("#cfc9ba", "stone"), column2=("#aaa69b", "stone"), capital=("#e9dfc9", "stucco"),
    terrazzo=("#c8b697", "terrazzo"), terr_dk=("#6d4d40", "terrazzo"), marble=("#e6dfd1", "stone"), marble2=("#cfc5b3", "stone"), carpet=("#86262a", "stucco"), carpet2=("#b08a3c", "stucco"),
    pew=("#a5632f", "hwood"), pew2=("#8a4f25", "wood"), pew3=("#74401f", "hwood"), wains=("#6a3a24", "wood"), wains2=("#59301d", "hwood"), kneel=("#6e2a2a", "plain"),
    apse=("#465b6b", "stucco"), apse2=("#4d6577", "stucco"), gold=("#c8a24a", "plain"), gold2=("#e0c070", "plain"), organ=("#c9cbc9", "plain"), organ2=("#9da0a2", "plain"),
    red=("#8a1f22", "plain"), white=("#f6f3ec", "plain"), cream=("#efe6d0", "plain"), chrome=("#c9ccce", "plain"), lace=("#fbf9f4", "plain"),
    mary=("#f3f0e9", "plain"), mary_blue=("#5d7fa8", "plain"), joseph=("#8a6238", "plain"), skin=("#e6c8a8", "plain"), teal=("#3f7f80", "plain"), pink=("#c98a88", "plain"), green=("#5a7a4c", "plain"),
).items()}
COL["glass"] = hexcol("#56636e")          # 유리는 번호 없이: 저장할 때 반짝이는 재질로 따로 묶여요


def solid(c, mat="plain"):
    """번호 없는 색에 '무늬 없음' 번호를 붙여, 색만 보고 엉뚱한 무늬가 입혀지지 않게 해요."""
    return M(c, mat)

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
    full = thick
    for o in ops:
        rc = o.get("rev", crev); thick = o.get("thk", full)                     # thk: 이 구멍만 문설주를 얕게(안쪽은 다른 벽이 이어받아요)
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
    col = COL["glass"] if col is None else col; frame = COL["glass_fr"] if frame is None else frame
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


# ───────────────────────────── 이 성당에만 있는 돌 장식 ─────────────────────────────
def front_at(u): return WF((u, -20.0), (u, 20.0), (u + 10.0, 0.0))        # 서쪽(정면)을 보는 벽: t = v + 20
def back_at(u): return WF((u, -20.0), (u, 20.0), (u - 10.0, 0.0))         # 동쪽을 보는 벽: t = v + 20
def side_at(s, v): return WF((-20.0, s * v), (80.0, s * v), (30.0, 0.0))   # 남(s=1)·북(s=-1) 벽: t = u + 20


def scallop(m, F, t0, t1, y, drop, d0, d1, n, col, under=None, pend=.30):
    """돌 앞치마의 물결 밑단: y 에서 drop 만큼 내려온 뾰족 돌기 사이가 반원으로 파여요(창 밑·탑 처마, 사진 5·8)."""
    under = shade(col, .25) if under is None else under
    s = (t1 - t0) / n; h = s * pend / 2                                       # h = 돌기 반폭
    for k in range(n):
        a, b = t0 + k * s, t0 + (k + 1) * s; c = (a + b) / 2; r = s / 2 - h
        ys = y - drop + max(0.0, drop - r) if drop > r else y - drop            # 반원 시작 높이
        pts = [(a, y - drop), (a + h, y - drop)] + ([(a + h, ys)] if ys > y - drop + 1e-4 else [])
        rr = min(r, drop); pts += [(c - r * math.cos(x), ys + (y - .02 - ys) * math.sin(x)) for x in np.linspace(0, math.pi, 7)[1:-1]]
        pts += ([(b - h, ys)] if ys > y - drop + 1e-4 else []) + [(b - h, y - drop), (b, y - drop)]
        for (ta, ya), (tb, yb) in zip(pts[:-1], pts[1:]):
            if tb - ta > 1e-5: m.quad(F.p(ta, ya, d1), F.p(tb, yb, d1), F.p(tb, y, d1), F.p(ta, y, d1), col)
            m.quad(F.p(ta, ya, d0), F.p(tb, yb, d0), F.p(tb, yb, d1), F.p(ta, ya, d1), under)
    for t in (t0, t1): m.quad(F.p(t, y - drop, d0), F.p(t, y - drop, d1), F.p(t, y, d1), F.p(t, y, d0), col)


def rake_fingers(m, F, t0, t1, yf, n, lo, d0, d1, col, hang=.62):
    """비스듬한 갓돌 밑에 계단처럼 매달린 돌 손가락과 작은 아치(정면 박공, 사진 5). yf(t) = 갓돌 아랫선."""
    s = (t1 - t0) / n; h = .075; under = shade(col, .28); up = 1 if yf(t1) > yf(t0) else -1
    for k in range(n):
        a, b = t0 + k * s, t0 + (k + 1) * s; c = (a + b) / 2; r = s / 2 - h
        lowe = min(yf(a), yf(b)); ya = yf(a) - hang * (1 if up > 0 else 1); yb = yf(b) - hang
        ysp = lowe - .20                                                         # 아치 시작 높이
        pts = [(a, ya), (a + h, ya), (a + h, min(ysp, ya + 9))] if ya < ysp else [(a, ysp), (a + h, ysp)]
        pts += [(c - r * math.cos(x), ysp + min(r, .17) * math.sin(x)) for x in np.linspace(0, math.pi, 7)[1:-1]]
        pts += [(b - h, ysp), (b - h, yb), (b, yb)] if yb < ysp else [(b - h, ysp), (b, ysp)]
        for (ta, y0), (tb, y1) in zip(pts[:-1], pts[1:]):
            if tb - ta > 1e-5: m.quad(F.p(ta, y0, d1), F.p(tb, y1, d1), F.p(tb, yf(tb), d1), F.p(ta, yf(ta), d1), col)
            m.quad(F.p(ta, y0, d0), F.p(tb, y1, d0), F.p(tb, y1, d1), F.p(ta, y0, d1), under)


def niche(m, F, tc, w, y0, y1, d0, d1, col, inset, peak=.42, rim=.12, brim=.07):
    """돌 작은 집(박공 감실): 돌 테 + 안쪽에 길쭉한 벽돌 홈 + 뾰족 지붕(처마 내밀기). 사진 5·8 의 기둥 머리 장식."""
    a, b = tc - w / 2, tc + w / 2; ym = y1 - peak; ia, ib = a + rim, b - rim; sh = shade(col, .2)
    F.box(m, a, ia, y0, ym, d0, d1, col); F.box(m, ib, b, y0, ym, d0, d1, col); F.box(m, ia, ib, y0, y0 + rim * 1.1, d0, d1, col)
    r = (ib - ia) / 2; ys = ym - r - .02
    m.quad(F.p(ia, y0 + rim, d0 + .02), F.p(ib, y0 + rim, d0 + .02), F.p(ib, ym, d0 + .02), F.p(ia, ym, d0 + .02), inset)          # 홈 속 벽돌
    A = np.linspace(0, math.pi, 9)
    for k in range(8):                                                           # 둥근 머리(홈 위 모서리를 돌로 채움)
        p0 = (tc + r * math.cos(A[k]), ys + r * math.sin(A[k])); p1 = (tc + r * math.cos(A[k + 1]), ys + r * math.sin(A[k + 1]))
        m.quad(F.p(p0[0], p0[1], d1), F.p(p1[0], p1[1], d1), F.p(p1[0], ym, d1), F.p(p0[0], ym, d1), col)
        m.quad(F.p(p0[0], p0[1], d0), F.p(p1[0], p1[1], d0), F.p(p1[0], p1[1], d1), F.p(p0[0], p0[1], d1), sh)
    ea, eb = a - brim, b + brim; ye = ym - .05                                     # 뾰족 지붕: 앞 삼각 + 두툼한 두 빗면
    m.tri(F.p(a, ym, d1), F.p(b, ym, d1), F.p(tc, y1 - .06, d1), col)
    for (t0, t1) in ((ea, tc), (tc, eb)):
        ya, yb = (ye, y1) if t0 < tc - 1e-6 else (y1, ye); th = .11; dd = d1 + .06
        q = [F.p(t0, ya - th, d0), F.p(t1, yb - th, d0), F.p(t1, yb, d0), F.p(t0, ya, d0)]; r_ = [F.p(t0, ya - th, dd), F.p(t1, yb - th, dd), F.p(t1, yb, dd), F.p(t0, ya, dd)]
        m.quad(*r_, col); m.quad(q[3], q[2], r_[2], r_[3], col); m.quad(q[0], q[1], r_[1], r_[0], sh); m.quad(q[0], q[3], r_[3], r_[0], col); m.quad(q[1], q[2], r_[2], r_[1], col)


def setoff(m, F, t0, t1, y, d0, d1, h, col, lip=.05):
    """기둥·부벽이 한 켜 들어가는 자리의 비스듬한 돌: 아래 깊이 d0 → 위 깊이 d1."""
    sh = shade(col, .18); a, b = t0 - .03, t1 + .03
    F.box(m, a, b, y - .12, y, 0, d0 + lip, col)
    m.quad(F.p(a, y, d0 + lip), F.p(b, y, d0 + lip), F.p(b, y + h, d1), F.p(a, y + h, d1), col)
    for t in (a, b):
        m.tri(F.p(t, y, 0), F.p(t, y, d0 + lip), F.p(t, y + h, d1), sh)
        if d1 > 1e-3: m.tri(F.p(t, y, 0), F.p(t, y + h, d1), F.p(t, y + h, 0), sh)
    if d1 > 1e-3: m.quad(F.p(a, y + h, 0), F.p(b, y + h, 0), F.p(b, y + h, d1), F.p(a, y + h, d1), col)


def mould(m, F, tc, ys, r, d, rad, col, y0=None, seg=14, n=7):
    """아치 쇠시리: 둥근 관이 아치를 따라 돌고(반지름 rad), y0 이 있으면 양옆으로 기둥처럼 내려와요."""
    pts = [F.p(tc + r * math.cos(a), ys + r * math.sin(a), d) for a in np.linspace(0, math.pi, seg + 1)]
    if y0 is not None: pts = [F.p(tc + r, y0, d)] + pts + [F.p(tc - r, y0, d)]
    tube(m, pts, rad, col, n)


def colonnette(m, u, v, y0, y1, r, col, n=10, cap=None):
    """받침·몸·머리가 있는 가는 기둥."""
    cap = tint(col, .12) if cap is None else cap; H = y1 - y0
    lathe_r(m, u, v, [(r * 1.7, y0), (r * 1.7, y0 + r * .9), (r * 1.25, y0 + r * 1.5), (r, y0 + r * 2.2), (r * .92, y1 - r * 3.2), (r * 1.12, y1 - r * 2.9), (r * 1.05, y1 - r * 2.5),
                      (r * 1.75, y1 - r * .9), (r * 1.9, y1 - r * .85), (r * 1.9, y1)], [cap, cap, cap, col, cap, cap, cap, cap, cap], n, ycap=False)


def louvers(m, F, o, d, step=.21, depth=.16):
    """비늘살(비스듬한 널) — 종탑 창."""
    y = o["yb"] + .06; top = o["ys"] + o["w"] / 2
    fan(m, opening_shape(o, d - .22, F, 10), COL["dark"])
    while y < top - .12:
        h = o["w"] / 2 if y < o["ys"] else math.sqrt(max((o["w"] / 2) ** 2 - (y - o["ys"]) ** 2, 0.0))
        a, b = o["t"] - h, o["t"] + h
        m.quad(F.p(a, y, d), F.p(b, y, d), F.p(b, y + step * .85, d - depth), F.p(a, y + step * .85, d - depth), COL["louver"])
        m.quad(F.p(a, y - .025, d), F.p(b, y - .025, d), F.p(b, y, d), F.p(a, y, d), shade(COL["louver"], .3))
        y += step


def sq_to_oct(m, cu, cv, h0, y0, r1, y1, col):
    """네모(반폭 h0, 높이 y0) → 팔각(외접 반지름 r1, 높이 y1) 빗면."""
    O = [V3(cu + r1 * math.cos(math.pi / 8 + k * math.pi / 4), y1, cv + r1 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    S = [V3(cu + h0, y0, cv + h0), V3(cu - h0, y0, cv + h0), V3(cu - h0, y0, cv - h0), V3(cu + h0, y0, cv - h0)]
    # 팔각 꼭짓점 k 와 k+1: k=0(22.5°),1(67.5°) → 모서리 45° 근처, 변은 (1,2) 남쪽, (3,4) 서쪽, (5,6) 북쪽, (7,0) 동쪽
    for c, (i, j) in zip(S, ((0, 1), (2, 3), (4, 5), (6, 7))): m.tri(c, O[i], O[j], col)
    for (a, b), (i, j) in zip(((S[0], S[1]), (S[1], S[2]), (S[2], S[3]), (S[3], S[0])), ((1, 2), (3, 4), (5, 6), (7, 0))): m.quad(a, b, O[j], O[i], col)


def oct_ring(cu, cv, r, y): return [V3(cu + r * math.cos(math.pi / 8 + k * math.pi / 4), y, cv + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def lantern(m, cu, cv, y0, R, col_h, arch_h, ent_h, dome, rc, cr, finial, ribs=True, floor=True, cr_n=10, inner=None):
    """팔각 등탑: 받침 → 기둥 8 → 작은 아치가 이어진 벽 → 돌림띠 → 올리브빛 돔(갈빗대) → 꼭지.
    R = 돌림띠 외접 반지름, rc = 기둥이 서는 반지름, cr = 기둥 굵기, dome = [(반지름 비, 높이 비)…] 와 전체 높이."""
    T2, TS = COL["trim2"], COL["trim_sh"]; rot = math.pi / 8
    prof, dh = dome
    lathe_r(m, cu, cv, [(R * 1.0, y0 - .16), (R * 1.0, y0 - .04), (R * .95, y0)], [TS, COL["trim"]], 8, rot)
    for k in range(8):
        a = rot + k * math.pi / 4; colonnette(m, cu + rc * math.cos(a), cv + rc * math.sin(a), y0, y0 + col_h, cr, T2, cr_n)
    yA = y0 + col_h; yE = yA + arch_h
    ro = rc + cr * 1.75; O = oct_ring(cu, cv, ro, 0)
    for k in range(8):                                                           # 기둥 사이 작은 아치 벽(안팎)
        a, b = O[k], O[(k + 1) % 8]; F = WF((a[0], a[2]), (b[0], b[2]), (cu, cv)); w = F.L - cr * 3.2; r = w / 2
        op = arch_op(F.L / 2, w, yA, yA + max(arch_h - r - .10, .0) * .6)
        wall(F, m, m, 0, F.L, yA, yE, cr * 2.2, [op], COL["trim"], TS, TS, seg=8)
        arch_ring(m, F, F.L / 2, op["ys"], r, r + cr * .55, 0, cr * .35, T2, 8)
    lathe_r(m, cu, cv, [(0.01, yE - .02), (ro, yE - .02)], TS, 8, rot, ycap=False)                  # 등탑 천장
    lathe_r(m, cu, cv, [(ro, yE), (R * .98, yE + ent_h * .18), (R * .98, yE + ent_h * .45), (R * 1.06, yE + ent_h * .62), (R * 1.06, yE + ent_h * .9), (R * .97, yE + ent_h)], [TS, COL["trim"], TS, T2, COL["trim"]], 8, rot)
    yD = yE + ent_h; pr = [(R * a, yD + dh * b) for a, b in prof]
    lathe_r(m, cu, cv, pr, COL["dome"], 8, rot)
    if ribs:
        for k in range(8):                                                       # 모서리 갈빗대: 납작한 띠
            a = rot + k * math.pi / 4; e = np.array([-math.sin(a), 0, math.cos(a)]); ww = R * .085
            q = [V3(cu + (r + .02) * math.cos(a), y + .015, cv + (r + .02) * math.sin(a)) for r, y in pr]
            for i in range(len(q) - 1):
                w0, w1 = ww * max(pr[i][0] / R, .35), ww * max(pr[i + 1][0] / R, .35); out = V3(math.cos(a), .2, math.sin(a)) * .05
                m.quad(q[i] - e * w0 - out * .5, q[i] + out, q[i + 1] + out, q[i + 1] - e * w1 - out * .5, COL["rib"]); m.quad(q[i] + out, q[i] + e * w0 - out * .5, q[i + 1] + e * w1 - out * .5, q[i + 1] + out, COL["rib"])
    yT = yD + dh
    lathe_r(m, cu, cv, [(R * a, yT + b) for a, b in finial], [COL["rib"] if i < 1 else COL["lead"] for i in range(len(finial) - 1)], 10)
    return yT + finial[-1][1]


def lattice_cross(m, cu, cv, y, h):
    """살을 엮은 쇠 십자가(사진 1): 기둥 둘 사이를 지그재그로, 끝마다 세 잎."""
    c = COL["iron"]; w = .075; arm = h * .27; ya = y + h * .70
    for s in (-1, 1): tube(m, [V3(cu, y, cv + s * w), V3(cu, y + h - .08, cv + s * w * .8)], .017, c, 5); tube(m, [V3(cu, ya + s * w, cv - arm), V3(cu, ya + s * w, cv + arm)], .017, c, 5)
    n = 12; z = [V3(cu, y + (h - .08) * k / n, cv + (w if k % 2 else -w) * .95) for k in range(n + 1)]; tube(m, z, .010, c, 4)
    z = [V3(cu, ya + (w if k % 2 else -w) * .95, cv - arm + 2 * arm * k / 8) for k in range(9)]; tube(m, z, .010, c, 4)
    for (dy, dv) in ((h - .02, 0), (h * .70, -arm - .05), (h * .70, arm + .05)):
        p = V3(cu, y + dy, cv + dv); g = math.copysign(1, dv) if dv else 0
        for (a, b) in (((.07, 0), (0, .06), (0, -.06)) if not dv else ((0, .07 * g), (.06, 0), (-.06, 0))):
            ball(m, p[0], p[1] + a, p[2] + b, .036, c, 7, 4)
