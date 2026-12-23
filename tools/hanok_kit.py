"""한옥을 자세히 짓는 도구: 휘어 오른 기와지붕(수키와 골·막새·용마루), 서까래와 부연, 익공, 단청, 문살, 화방벽, 기와 담.
(AI 생성 모형 아님, 2026-12-23. 강화 고려궁지·성공회 강화성당·용흥궁의 실제 사진을 눈으로 보고 모양과 색을 맞춘 어림 모형)

건물 하나는 자기 좌표(u = 정면에서 볼 때 가로, v = 앞(+)·뒤(-), y = 위)로 만들고, put() 이 돌려서 장면에 놓아요.
재질 번호는 dapdong_kit 의 MAT(나뭇결·회벽·다듬은 돌 …)를 같이 써요 → 장면의 walk.model.port 를 "dapdong" 으로 두어야 무늬가 보여요.
"""
import math, os
import numpy as np
from glbkit import Mesh, hexcol
from dapdong_kit import M, mix, shade, tint

def V(u, y, v): return np.array([u, y, v], float)
LITE = bool(os.environ.get("HANOK_LITE"))                                      # 지도 모형용: 기왓골·서까래·문살을 성기게

# ── 색 ───────────────────────────────────────────────────────────────
C = dict(
    tile=M("#5b6063", "plain"), tile2=M("#4b5053", "plain"), pan=M("#3d4144", "plain"), pan2=M("#474b4d", "plain"), ridge=M("#404447", "plain"), ridge2=M("#565a5c", "plain"), lime=M("#d8d3c6", "stucco"),
    wood=M("#8a5f42", "wood"), hwood=M("#87593c", "hwood"), wood_dk=M("#5d3f2b", "wood"), hwood_dk=M("#5a3c29", "hwood"), floor=M("#9a6a46", "hwood"), old=M("#7c6450", "wood"), hold=M("#776050", "hwood"),
    red=M("#8f3527", "plain"), red2=M("#7a2c22", "plain"), green=M("#2f7a64", "plain"), green2=M("#4a9a80", "plain"), teal=M("#3f9b86", "plain"), teal2=M("#57b3a2", "plain"), blue=M("#23508f", "plain"), orange=M("#c9683a", "plain"), cream=M("#ece0c4", "plain"),
    white=M("#ece8dd", "stucco"), wall=M("#e9e3d3", "stucco"), yellow=M("#d9a93a", "stucco"), paper=M("#f3ecd9", "plain"), black=M("#26282a", "plain"), gold=M("#d6a93c", "plain"), iron=M("#3a3d40", "plain"),
    stone=M("#c9c2b2", "stone"), stone2=M("#b7af9e", "stone"), ashlar=M("#c6beab", "ashlar"), rubble=M("#a59d8c", "rubble"), slab=M("#c3beb2", "slab"), brick=M("#9a5540", "brick"), brick2=M("#8a4a38", "brick"),
)

def quad(m, a, b, c, d, col): m.quad(np.asarray(a, float), np.asarray(b, float), np.asarray(c, float), np.asarray(d, float), col)
def box(m, u0, u1, y0, y1, v0, v1, col, top=None):
    """축에 나란한 상자(밑면은 그리지 않아요)."""
    p = [V(u0, y0, v0), V(u1, y0, v0), V(u1, y0, v1), V(u0, y0, v1)]; q = [V(u0, y1, v0), V(u1, y1, v0), V(u1, y1, v1), V(u0, y1, v1)]
    for i in range(4): j = (i + 1) % 4; m.quad(p[i], q[i], q[j], p[j], col)
    m.quad(q[0], q[3], q[2], q[1], top if top is not None else col)
    if y0 > .3: m.quad(p[0], p[1], p[2], p[3], col)

def put(dst, src, x, y, z, yaw=0.0):
    """src(자기 좌표)를 yaw(위에서 볼 때 시계 방향, 라디안)만큼 돌려 (x, y, z)에 놓아요. 되돌려 주는 값: 자기 좌표 → 장면 좌표 함수."""
    c, s = math.cos(yaw), math.sin(yaw); n = len(dst.p)
    for p in src.p: dst.p.append(np.array([x + p[0] * c - p[2] * s, y + p[1], z + p[0] * s + p[2] * c]))
    dst.c += src.c; dst.i += [n + k for k in src.i]
    return lambda u, h, v: (x + u * c - v * s, y + h, z + u * s + v * c)

def stick(m, a, b, w, h, col, cap=None):
    """처마 밑에서만 보이는 막대: 아랫면과 두 옆면(과 바깥쪽 마구리)만 그려 가볍게."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; s = np.array([d[2], 0, -d[0]]); n = np.linalg.norm(s)
    if n < 1e-6: return
    s = s / n * w / 2; dn = V(0, -h, 0); A0, A1, B0, B1 = a - s, a + s, b - s, b + s
    m.quad(A0 + dn, B0 + dn, B1 + dn, A1 + dn, col); m.quad(A0, B0, B0 + dn, A0 + dn, col); m.quad(A1 + dn, B1 + dn, B1, A1, col); m.quad(B0, B1, B1 + dn, B0 + dn, cap if cap is not None else col)

# ── 지붕 ──────────────────────────────────────────────────────────────
class Roof:
    """kind: "paljak"(팔작) · "matbae"(맞배) · "ring"(층 사이를 두른 눈썹지붕).
    L, D = 기둥 바깥선, E = 처마 내밀기(앞뒤), S = 옆 내밀기, ye = 처마 끝 높이, h = 처마 끝에서 용마루까지, lift = 귀가 들린 높이, q = 추녀의 가로 길이(팔작)."""
    def __init__(s, L, D, ye, h, E=1.35, S=None, kind="paljak", lift=.55, q=None, inner=None, bend=.34, sag=.16):
        s.kind, s.ye, s.h, s.lift, s.bend, s.sag = kind, ye, h, lift, bend, sag; s.L, s.D, s.E = L, D, E
        s.S = S if S is not None else (E if kind != "matbae" else .75); s.ex, s.ez = L / 2 + s.S, D / 2 + E; s.inner = inner
        s.q = min(q or s.ez * .60, s.ex * .8) if kind != "matbae" else 0.0
        if kind == "ring": s.iu, s.iv = inner; s.run = s.ez - s.iv
        else: s.run = s.ez
        s.hx = s.ex - s.q if kind == "paljak" else s.ex
    def prof(s, d):
        t = np.clip(d / s.run, 0, 1); return s.h * ((1 - s.bend) * t + s.bend * t * t)
    def y(s, u, v):
        au, av = abs(u), abs(v); d = s.ez - av
        if s.kind == "ring" or (s.kind == "paljak" and au > s.hx): d = min(d, s.ex - au)
        k = (au / s.ex) ** 4
        if s.kind == "matbae": up = s.lift * k * (av / s.ez) ** 1.2 + s.sag * (au / s.ex) ** 2.4
        else: up = s.lift * (au / s.ex) ** 5 * (av / s.ez) ** 5 + (s.sag * min(1, au / s.hx) ** 2.4 * max(0, 1 - av / s.ez) if s.kind == "paljak" else 0)
        return s.ye + s.prof(max(0.0, d)) + up
    def P(s, u, v, o=0.0): return V(u, s.y(u, v) + o, v)
    def row_v(s, u):
        """세로줄 u 의 앞쪽 기왓골이 지나는 |v| 범위 (처마 → 위)."""
        au = abs(u)
        if s.kind == "ring": return s.ez, max(s.iv, s.ez - (s.ex - au)) if au > s.iu else s.iv
        if s.kind == "paljak" and au > s.hx: return s.ez, s.ez - (s.ex - au)
        return s.ez, 0.0
    def row_u(s, v):
        av = abs(v)
        if s.kind == "ring": return s.ex, max(s.iu, s.ex - (s.ez - av)) if av > s.iv else s.iu
        return s.ex, max(s.hx, s.ex - (s.ez - av))
    def build(s, m, rafter=None, rafter_end=None, board=None, step=.36, fly=True, col=None, ridge_ends=True, raft=True, gable=None, seg=4, side=("f", "b", "l", "r"), dan=True):
        if LITE: step, seg = step * 1.75, 3
        cT, cP, cR = col or (C["tile"], C["pan"], C["ridge"]); rng = np.random.default_rng(int(abs(s.ex * 971 + s.ez * 313 + s.ye * 77)) % 99991)
        rafter = rafter or C["green"]; rafter_end = rafter_end or C["teal2"]; board = board or C["white"]
        def rows(axis):
            """한쪽 비탈: 암키와 면 + 볼록한 수키와 골 + 막새."""
            half = s.ex if axis == "v" else s.ez; n = max(3, int(round(2 * half / step))); xs = np.linspace(-half, half, n + 1); f = s.row_v if axis == "v" else s.row_u
            for sg in (1, -1):
                if {("v", 1): "f", ("v", -1): "b", ("u", 1): "r", ("u", -1): "l"}[(axis, sg)] not in side: continue
                pt = (lambda a, b, o=0.0: s.P(a, sg * b, o)) if axis == "v" else (lambda a, b, o=0.0: s.P(sg * b, a, o))
                lines = []
                for a in xs: e, t = f(a); lines.append((a, np.linspace(e, t, seg + 1)))
                for (a0, B0), (a1, B1) in zip(lines, lines[1:]):
                    c = cP if rng.random() > .3 else shade(cP, float(rng.uniform(0, .12)))
                    for k in range(seg):
                        q = [pt(a0, B0[k]), pt(a1, B1[k]), pt(a1, B1[k + 1]), pt(a0, B0[k + 1])]
                        m.quad(*q, c)
                for a, B in lines:
                    if abs(B[0] - B[-1]) < .3: continue
                    c = [cT, tint(cT, .05), shade(cT, .07), shade(cT, .13)][int(rng.integers(0, 4))]; w = .085 if not LITE else .15
                    L3 = []
                    for b in B:
                        o = .035; L3.append([pt(np.clip(a - w, -half, half), b, .01), pt(np.clip(a - w * .5, -half, half), b, .085 + o * 0), pt(np.clip(a + w * .5, -half, half), b, .085), pt(np.clip(a + w, -half, half), b, .01)])
                    for k in range(seg):
                        for j in range(3): m.quad(L3[k][j], L3[k][j + 1], L3[k + 1][j + 1], L3[k + 1][j], c)
                    e = L3[0]; dn = [p - V(0, .10, 0) for p in e]; m.quad(dn[0], dn[3], e[3], e[0], tint(cT, .14)); m.quad(e[0], e[1], e[2], e[3], tint(cT, .14))      # 수막새
                for (a0, B0), (a1, B1) in zip(lines, lines[1:]):                                                                          # 암막새: 처마 끝에 늘어진 띠
                    p, q = pt(a0, B0[0]), pt(a1, B1[0]); m.quad(p - V(0, .15, 0), q - V(0, .15, 0), q + V(0, .02, 0), p + V(0, .02, 0), cT)
        rows("v")
        if s.kind != "matbae": rows("u")
        if raft: s.under(m, rafter, rafter_end, board, fly, side)
        # 마루
        def spine(P, w, h, c, white=False):
            for a, b in zip(P, P[1:]): m.beam(a + V(0, h / 2, 0), b + V(0, h / 2, 0), w, h, c); (m.beam(a + V(0, h * .28, 0), b + V(0, h * .28, 0), w + .03, h * .16, C["lime"]) if white else None)
        if s.kind != "ring":
            U = np.linspace(-s.hx, s.hx, 9); top = [s.P(u, 0, .03) for u in U]; spine(top, .34, .46, cR, True)
            for sg in (-1, 1):
                e = s.P(sg * s.hx, 0, .03)
                if ridge_ends == "palace": m.beam(e + V(-sg * .1, .45, 0), e + V(sg * .12, 1.0, 0), .42, .34, cR); m.beam(e + V(sg * .06, .95, 0), e + V(-sg * .30, 1.18, 0), .24, .22, cR)      # 취두
                elif ridge_ends: m.beam(e + V(-sg * .15, .42, 0), e + V(sg * .22, .74, 0), .34, .20, cR); m.box((e[0] + sg * .14, e[1] + .02, 0), (.10, .62, .40), C["ridge2"])                      # 망와
        if s.kind == "paljak":
            hz = s.ez - s.q; gc = gable or C["red2"]
            for sg in (-1, 1):
                x = sg * (s.hx - .28); n = 8; vs = np.linspace(-hz + .12, hz - .12, n + 1); yb = s.y(sg * s.hx * .999, hz) - .02
                for a, b in zip(vs, vs[1:]): m.quad(V(x, yb, a), V(x, yb, b), V(x, s.y(x, b) - .12, b), V(x, s.y(x, a) - .12, a), gc)                    # 합각
                for r_ in (.30, .56): w_ = hz * (1 - r_) * .82; yy = yb + (s.y(x, 0) - yb) * r_ * .72; m.beam(V(x + sg * .03, yy, -w_), V(x + sg * .03, yy, w_), .05, .07, C["gold"] if dan else C["hwood"])
                for sv in (-1, 1):
                    Q = [s.P(sg * (s.hx - .10), sv * v, .02) for v in np.linspace(0, hz, 5)]; spine(Q, .30, .30, cR)                                       # 내림마루
                    for a, b in zip(Q, Q[1:]): m.beam(a + V(-sg * .12, -.16, 0), b + V(-sg * .12, -.16, 0), .10, .30, C["red"] if dan else C["hwood_dk"])            # 박공널
                    m.beam(Q[-1] + V(0, .2, 0), Q[-1] + V(0, .52, sv * .12), .22, .22, cR)
                    K = [s.P(sg * (s.hx + s.q * t), sv * (hz + s.q * t), .02) for t in np.linspace(0, 1, 6)]; spine(K, .28, .26, cR)                         # 추녀마루
                    m.beam(K[-1] + V(-sg * .1, .24, -sv * .1), K[-1] + V(sg * .10, .55, sv * .10), .20, .18, cR)
        if s.kind == "ring":
            for sg in (-1, 1):
                for sv in (-1, 1): K = [s.P(sg * (s.iu + (s.ex - s.iu) * t), sv * (s.iv + (s.ez - s.iv) * t), .02) for t in np.linspace(0, 1, 5)]; spine(K, .26, .24, cR); m.beam(K[-1] + V(-sg * .1, .22, -sv * .1), K[-1] + V(sg * .08, .48, sv * .08), .18, .16, cR)
            for sv in (-1, 1): spine([s.P(u, sv * (s.iv + .06), .0) for u in np.linspace(-s.iu, s.iu, 7)], .20, .16, cR)
            for sg in (-1, 1): spine([s.P(sg * (s.iu + .06), v, .0) for v in np.linspace(-s.iv, s.iv, 3)], .20, .16, cR)
        if s.kind == "matbae":
            for sg in (-1, 1):
                for sv in (-1, 1):
                    Q = [s.P(sg * (s.ex - .05), sv * v, .02) for v in np.linspace(0, s.ez, 6)]; spine(Q, .26, .22, cR)
                    for a, b in zip(Q, Q[1:]): m.beam(a + V(sg * .02, -.24, 0), b + V(sg * .02, -.24, 0), .07, .40, C["hwood_dk"] if not dan else C["red2"])          # 박공널
    def under(s, m, rafter, rafter_end, board, fly, side):
        """처마 밑: 서까래(둥근 나무)와 부연, 그 사이 흰 회벽 널."""
        yo = lambda u, v, d: s.y(u, v) - d
        ring = s.kind == "ring"; bu, bv = (s.L / 2, s.D / 2); inn = .55
        def edge(sg, axis):
            half = s.ex if axis == "v" else s.ez; body = bu if axis == "v" else bv; wall = bv if axis == "v" else bu; out = s.ez if axis == "v" else s.ex
            n = max(4, int(round(2 * half / (.40 if not LITE else .80)))); xs = np.linspace(-half + .12, half - .12, n)
            pt = (lambda a, b, d: V(a, yo(a, b, d), sg * b)) if axis == "v" else (lambda a, b, d: V(sg * b, yo(b, a, d), a))
            for a0, a1 in zip(xs, xs[1:]):                                                                                     # 개판
                b0, b1 = [max(wall - .02, out - max(0.0, half - abs(q)) if s.kind != "matbae" else 0) for q in (a0, a1)]
                m.quad(pt(a0, out - .04, .17), pt(a1, out - .04, .17), pt(a1, min(b1, out - .05), .22), pt(a0, min(b0, out - .05), .22), board)
            for a in xs:
                k = wall - inn if s.kind != "matbae" or axis == "v" else wall
                b0 = max(k, out - (half - abs(a)) * 1.02) if s.kind != "matbae" else k
                if out - b0 < .35: continue
                a_in = a if abs(a) < body else math.copysign(body + (abs(a) - body) * .55, a)                                              # 귀쪽은 부챗살
                p0 = pt(a_in, max(b0, wall - inn), .0); p0[1] = yo(a_in if axis == "v" else max(b0, wall), max(b0, wall) if axis == "v" else a_in, .34); p1 = pt(a, out - (.42 if fly else .10), .30 if fly else .26)
                u_ = V(0, .06, 0); stick(m, p0 + u_, p1 + u_, .12, .12, rafter, rafter_end)
                if fly and abs(a) < half - .25: q0, q1 = pt(a, out - .62, .235), pt(a, out - .08, .215); stick(m, q0 + V(0, .05, 0), q1 + V(0, .05, 0), .085, .10, rafter, C["red"])
            if fly: L_ = [pt(a, out - .45, .235) for a in np.linspace(-half + .3, half - .3, 9)]; [stick(m, a + V(0, .045, 0), b + V(0, .045, 0), .07, .09, C["red2"] if rafter is not C["hwood"] else C["hwood_dk"]) for a, b in zip(L_, L_[1:])]              # 평고대
        for sg, k in ((1, "f"), (-1, "b")):
            if k in side: edge(sg, "v")
        if s.kind != "matbae":
            for sg, k in ((1, "r"), (-1, "l")):
                if k in side: edge(sg, "u")

# ── 벽 칸 ─────────────────────────────────────────────────────────────
class Face:
    """기둥 두 개 사이의 벽면. a → b(평면), 바깥쪽 = n. p(t, y, o): a 에서 t m, 높이 y, 바깥으로 o m."""
    def __init__(s, a, b, n):
        s.a, s.b = np.array(a, float), np.array(b, float); d = s.b - s.a; s.w = float(np.linalg.norm(d)); s.d = d / s.w; s.n = np.array(n, float)
    def p(s, t, y, o=0.0): q = s.a + s.d * t + s.n * o; return V(q[0], y, q[1])
    def rect(s, m, t0, t1, y0, y1, o, col): m.quad(s.p(t0, y0, o), s.p(t1, y0, o), s.p(t1, y1, o), s.p(t0, y1, o), col)
    def bar(s, m, t0, t1, y0, y1, o0, o1, col, back=False):
        """벽면에서 튀어나온 막대(앞면과 네 옆면)."""
        P = [s.p(t0, y0, o1), s.p(t1, y0, o1), s.p(t1, y1, o1), s.p(t0, y1, o1)]; Q = [s.p(t0, y0, o0), s.p(t1, y0, o0), s.p(t1, y1, o0), s.p(t0, y1, o0)]
        m.quad(*P, col)
        for i in range(4): j = (i + 1) % 4; m.quad(Q[i], Q[j], P[j], P[i], col)
        if back: m.quad(Q[3], Q[2], Q[1], Q[0], col)

def leaf(m, F, t0, t1, y0, y1, o, frame, paper, bar, style="tti", panel=None, th=.05, glass=None):
    """문짝 하나: 울거미, 창호지, 살대(띠살·세로살·아자), 아래 궁판. 안팎 두 면에 그려요."""
    fw = .07; yp = y0 + (y1 - y0) * (.26 if panel is not None else 0.0)
    for (s_, off) in ((1, o + th / 2), (-1, o - th / 2)):
        e = .012 * s_
        F.rect(m, t0 + fw, t1 - fw, yp + fw * .6, y1 - fw, off - e * 1.2, glass if glass is not None else paper)
        for a, b, c, d in ((t0, t0 + fw, y0, y1), (t1 - fw, t1, y0, y1), (t0, t1, y0, y0 + fw), (t0, t1, y1 - fw, y1)): F.rect(m, a, b, c, d, off, frame)
        if panel is not None: F.rect(m, t0 + fw, t1 - fw, y0 + fw, yp, off - e * .4, panel); F.rect(m, t0, t1, yp, yp + fw * .8, off, frame)
        a, b, c, d = t0 + fw, t1 - fw, yp + fw * .8, y1 - fw; W, Hh = b - a, d - c; w = .016
        if style in ("tti", "sal"):
            n = max(3, int(round(W / (.085 if not LITE else .17))))
            for k in range(1, n): x = a + W * k / n; F.rect(m, x - w / 2, x + w / 2, c, d, off + e * .4, bar)
            ys = [c + Hh * f for f in (((.04, .08, .12, .16, .44, .48, .52, .56, .84, .88, .92, .96) if not LITE else (.08, .5, .92)) if style == "tti" else (.33, .66))]
            for y in ys: F.rect(m, a, b, y - w / 2, y + w / 2, off + e * .5, bar)
        elif style == "grid":
            nx, ny = max(2, int(round(W / .26))), max(3, int(round(Hh / .30)))
            for k in range(1, nx): x = a + W * k / nx; F.rect(m, x - .014, x + .014, c, d, off + e * .4, bar)
            for k in range(1, ny): y = c + Hh * k / ny; F.rect(m, a, b, y - .014, y + .014, off + e * .5, bar)
        elif style == "aja":
            for f in (.22, .5, .78): x = a + W * f; F.rect(m, x - w / 2, x + w / 2, c, d, off + e * .4, bar)
            for f in (.12, .3, .5, .7, .88): y = c + Hh * f; F.rect(m, a, b, y - w / 2, y + w / 2, off + e * .5, bar)
    F.rect(m, t0, t1, y1, y1, o, frame)

def bay(m, F, y0, y1, kind, pal, o=0.0, r=.16):
    """칸 하나 채우기. kind: door4 · door2 · win2 · win4 · wall · wallY · hwa(화방벽) · sal(홍살) · open · plank · glass4."""
    t0, t1 = r * .8, F.w - r * .8; W = t1 - t0; fr, bar, paper, wood = pal["frame"], pal["bar"], pal["paper"], pal["beam"]
    if kind == "open" or kind is None: return
    F.bar(m, t0, t1, y1 - .20, y1, o - .07, o + .07, wood, True)                                             # 상인방
    top = y1 - .20
    if kind in ("door4", "door2", "glass4", "door4o"):
        F.bar(m, t0, t1, y0, y0 + .14, o - .08, o + .08, wood, True); yb = y0 + .14; n = 4 if kind != "door2" else 2; tr = pal.get("transom", .0); yt = top - tr if tr else top
        if tr:
            F.bar(m, t0, t1, yt - .08, yt, o - .06, o + .06, wood, True); leaf(m, F, t0, t1, yt, top, o, fr, paper, bar, "grid", None, .04, pal.get("glass")); yt -= .08
        side = max(0.0, W - pal.get("leafmax", .72) * n) / 2
        if side > .06: F.bar(m, t0, t0 + side, yb, yt, o - .05, o + .05, pal["wall"], True); F.bar(m, t1 - side, t1, yb, yt, o - .05, o + .05, pal["wall"], True)
        a, b = t0 + side, t1 - side
        for k in range(n):
            if kind == "door4o" and k in (1, 2): continue
            leaf(m, F, a + (b - a) * k / n + .008, a + (b - a) * (k + 1) / n - .008, yb, yt, o, fr, paper, bar, pal.get("style", "tti"), pal.get("panel", fr), .05, pal.get("glass") if kind == "glass4" else None)
    elif kind in ("win2", "win4"):
        ym = y0 + (y1 - y0) * .34; F.bar(m, t0, t1, y0, ym, o - .06, o + .06, pal["wall"], True); F.bar(m, t0, t1, ym - .06, ym + .06, o - .08, o + .09, wood, True); n = 2 if kind == "win2" else 4; w = min(W, .62 * n); a = t0 + (W - w) / 2
        for q0, q1 in ((t0, a), (a + w, t1)):
            if q1 - q0 > .05: F.bar(m, q0, q1, ym, top, o - .05, o + .05, pal["wall"], True); F.bar(m, q1 - .07 if q0 == t0 else q0, q1 if q0 == t0 else q0 + .07, ym, top, o - .07, o + .08, wood)
        for k in range(n): leaf(m, F, a + w * k / n + .008, a + w * (k + 1) / n - .008, ym + .06, top, o, fr, paper, bar, pal.get("style", "tti"), None, .05)
    elif kind in ("wall", "wallY", "hwa"):
        ym = y0 + (y1 - y0) * (.36 if kind != "hwa" else .52); w_ = pal["wall"] if kind != "wallY" else C["yellow"]
        if kind == "hwa": F.bar(m, t0, t1, y0 - .02, ym, o - .10, o + .16, C["rubble"], True)
        else: F.bar(m, t0, t1, y0, ym, o - .06, o + .055, w_, True); F.bar(m, t0, t1, y0, y0 + .12, o - .07, o + .08, wood, True)
        F.bar(m, t0, t1, ym, top, o - .06, o + .055, w_, True); F.bar(m, t0, t1, ym - .05, ym + .07, o - .07, o + .08, wood, True)
        if kind == "wallY":                                                                                          # 노란 벽: 검고 흰 테두리 줄
            for ya, yb in ((y0 + .12, ym - .05), (ym + .07, top)):
                for d_, c_ in ((.07, C["black"]), (.10, C["white"])):
                    for a, b, c, d in ((t0 + d_, t1 - d_, ya + d_, ya + d_ + .022), (t0 + d_, t1 - d_, yb - d_ - .022, yb - d_), (t0 + d_, t0 + d_ + .022, ya + d_, yb - d_), (t1 - d_ - .022, t1 - d_, ya + d_, yb - d_)): F.rect(m, a, b, c, d, o + .062, c_)
        if W > 1.9 and kind != "hwa": tm = (t0 + t1) / 2; F.bar(m, tm - .05, tm + .05, y0 + .1, top, o - .07, o + .08, wood, True)
    elif kind == "sal":
        ym = y0 + .55; F.bar(m, t0, t1, y0, y0 + .12, o - .06, o + .06, wood, True); F.bar(m, t0, t1, y0 + .12, ym, o - .04, o + .04, pal["panel2"], True); F.bar(m, t0, t1, ym, ym + .10, o - .06, o + .06, wood, True); n = int(W / .13)
        for k in range(1, n): x = t0 + W * k / n; F.bar(m, x - .025, x + .025, ym, top, o - .025, o + .025, pal["beam"], True)
        for f in (.33, .66): y = ym + (top - ym) * f; F.bar(m, t0, t1, y - .03, y + .03, o - .03, o + .03, wood, True)
    elif kind == "plank":
        F.bar(m, t0, t1, y0, y0 + .12, o - .07, o + .07, wood, True); n = max(2, int(round(W / .28)))
        for k in range(n): F.bar(m, t0 + W * k / n + .006, t0 + W * (k + 1) / n - .006, y0 + .12, top, o - .03, o + .035 + .008 * (k % 2), pal.get("plank", fr), True)
        for f in (.2, .5, .8): y = y0 + (top - y0) * f; F.bar(m, t0 + .03, t1 - .03, y - .05, y + .05, o + .04, o + .085, wood)

PAL = dict(
    palace=dict(frame=C["teal"], bar=C["green"], paper=C["paper"], beam=C["red"], wall=C["wall"], panel=C["teal2"], panel2=C["red2"], plank=C["red2"], style="tti", leafmax=.72),
    house=dict(frame=C["wood"], bar=C["wood_dk"], paper=C["paper"], beam=C["hwood_dk"], wall=C["white"], panel=C["wood"], panel2=C["wood"], plank=C["old"], style="tti", leafmax=.60),
)

# ── 한 채 ─────────────────────────────────────────────────────────────
def hall(m, xs, zs, fy, Hc, front, back, left, right, pal="palace", roof="paljak", rh=None, E=1.35, base=.6, bcol=None, pil=None, round_=True, lift=.5, dan=True, floor=True, toe=None, steps=((0, 2.0),), S=None, q=None,
         ends="palace", pr=.165, fly=None, inside=False, baseout=1.0, stepcol=None, gable=None, brackets=True, sole=True, steps_back=(), step=.36):
    """xs, zs = 기둥 줄(자기 좌표). front/back 은 xs 칸마다, left/right 는 zs 칸마다(뒤 → 앞) 벽 종류. fy = 마루 높이(기단 위), base = 기단 높이.
    toe = 툇칸 깊이(앞 기둥 줄이 벽보다 앞에 나온 열린 칸). 돌려주는 값: 지붕, 처마 높이."""
    hip = q; p_ = PAL[pal] if isinstance(pal, str) else pal; pil = pil or p_["beam"]; xs, zs = list(xs), list(zs); L, D = xs[-1] - xs[0], zs[-1] - zs[0]; cx, cz = (xs[0] + xs[-1]) / 2, (zs[0] + zs[-1]) / 2; o = baseout
    if base > 0:
        box(m, xs[0] - o, xs[-1] + o, -.6, base - .16, zs[0] - o, zs[-1] + o, bcol or C["ashlar"]); box(m, xs[0] - o - .05, xs[-1] + o + .05, base - .16, base, zs[0] - o - .05, zs[-1] + o + .05, C["stone"], C["slab"])
        for sv, S_ in ((1, steps), (-1, steps_back)):
            for x, w in S_:
                n = max(2, int(math.ceil(base / .17))); r = base / n
                for k in range(n - 1): z0 = (zs[-1] if sv > 0 else -zs[0]) + o + .05 + .32 * (n - 2 - k); box(m, x - w / 2, x + w / 2, -.4, r * (k + 1), *(sorted((sv * (z0 - .02), sv * (z0 + .32)))), stepcol or M("#cdc6b6", "stone"))
                for s in (-1, 1): a, b = V(x + s * (w / 2 + .14), base + .02, sv * ((zs[-1] if sv > 0 else -zs[0]) + o)), V(x + s * (w / 2 + .14), .06, sv * ((zs[-1] if sv > 0 else -zs[0]) + o + .32 * n)); m.beam(a - V(0, .16, 0), b - V(0, .16, 0), .26, .34, C["stone"])
    if floor and fy > base + .02: box(m, xs[0] - .05, xs[-1] + .05, base - .02, fy, zs[0] - .05, (zs[-1] if toe is None else zs[-1]) + .05, C["hwood_dk"] if fy - base < .3 else p_["beam"], C["floor"])
    yt = fy + Hc; edge = [(x, z) for x in xs for z in zs if x in (xs[0], xs[-1]) or z in (zs[0], zs[-1])]
    if toe is not None: edge += [(x, zs[-1] - toe) for x in xs]
    if inside: edge += [(x, z) for x in xs[1:-1] for z in zs[1:-1]]
    for x, z in edge:
        m.cyl((x, z), pr * 1.75, pr * 1.55, base - .03, base + .13, C["stone2"], seg=10)
        if round_: m.cyl((x, z), pr, pr * .92, base + .1, yt, pil, seg=10, cap=False)
        else: box(m, x - pr * .85, x + pr * .85, base + .1, yt, z - pr * .85, z + pr * .85, pil)
    # 벽: 앞(툇칸이 있으면 한 칸 안쪽)
    zf = zs[-1] - (toe or 0.0); wy1 = yt - .42
    for i in range(len(xs) - 1):
        bay(m, Face((xs[i], zf), (xs[i + 1], zf), (0, 1)), fy, wy1, front[i], p_, r=pr); bay(m, Face((xs[i + 1], zs[0]), (xs[i], zs[0]), (0, -1)), fy, wy1, back[len(xs) - 2 - i], p_, r=pr)
    zz = [z for z in zs[:-1] if z < zf - .05] + [zf] if toe is not None else zs
    for j in range(len(zz) - 1):
        bay(m, Face((xs[0], zz[j]), (xs[0], zz[j + 1]), (-1, 0)), fy, wy1, left[min(j, len(left) - 1)], p_, r=pr); bay(m, Face((xs[-1], zz[j + 1]), (xs[-1], zz[j]), (1, 0)), fy, wy1, right[min(j, len(right) - 1)], p_, r=pr)
    # 창방·도리와 단청, 익공
    be, b2 = (C["green"], C["red"]) if dan else (p_["beam"], p_["beam"])
    lines = [((xs[0], zs[-1]), (xs[-1], zs[-1]), xs, 0), ((xs[0], zs[0]), (xs[-1], zs[0]), xs, 0), ((xs[0], zs[0]), (xs[0], zs[-1]), zs, 1), ((xs[-1], zs[0]), (xs[-1], zs[-1]), zs, 1)]
    if toe is not None: lines.append(((xs[0], zf), (xs[-1], zf), xs, 0))
    for (a, b, K, ax) in lines:
        A, B = np.array(a), np.array(b); m.beam(V(A[0], yt - .28, A[1]), V(B[0], yt - .28, B[1]), .20, .28, be); m.beam(V(A[0], yt + .02, A[1]), V(B[0], yt + .02, B[1]), .26, .16, b2); m.beam(V(A[0], yt + .24, A[1]), V(B[0], yt + .24, B[1]), .20, .22, be)
        out = np.array([0, 1.0 if A[1] > cz else -1.0]) if ax == 0 else np.array([1.0 if A[0] > cx else -1.0, 0.0])
        if dan:
            for k0, k1 in zip(K, K[1:]):
                mid, w = (k0 + k1) / 2, k1 - k0
                for u0, u1, c_ in ((k0 + .18, k0 + .18 + w * .10, C["orange"]), (k0 + .18 + w * .10, k0 + .18 + w * .15, C["cream"]), (k0 + .18 + w * .15, k0 + .18 + w * .21, C["blue"]), (k1 - .18 - w * .10, k1 - .18, C["orange"]), (k1 - .18 - w * .15, k1 - .18 - w * .10, C["cream"]), (k1 - .18 - w * .21, k1 - .18 - w * .15, C["blue"]), (mid - w * .16, mid + w * .16, C["red2"])):
                    q = lambda u, y, d_: V(u, y, A[1] + out[1] * d_) if ax == 0 else V(A[0] + out[0] * d_, y, u)
                    m.quad(q(u0, yt - .40, .112), q(u1, yt - .40, .112), q(u1, yt - .16, .112), q(u0, yt - .16, .112), c_)
                    m.quad(q(u0, yt + .15, .112), q(u1, yt + .15, .112), q(u1, yt + .33, .112), q(u0, yt + .33, .112), c_)
        if brackets:
            for k in K:
                q = V(k, 0, A[1]) if ax == 0 else V(A[0], 0, k); O = V(out[0], 0, out[1])
                m.beam(q + V(0, yt - .05, 0), q + V(0, yt + .16, 0) + O * .55, .15, .20, C["teal"] if dan else p_["beam"]); m.beam(q + V(0, yt + .16, 0) + O * .45, q + V(0, yt + .06, 0) + O * .74, .12, .13, C["orange"] if dan else p_["beam"])
                m.box((q[0], yt + .10, q[2]), (.32, .16, .32), C["red"] if dan else p_["beam"])
            if dan:
                for k0, k1 in zip(K, K[1:]):                                                                      # 화반: 기둥 사이 꽃받침
                    for f in ((.5,) if k1 - k0 < 2.9 else (.34, .66)): u = k0 + (k1 - k0) * f; q = V(u, 0, A[1]) if ax == 0 else V(A[0], 0, u); m.box((q[0], yt + .08, q[2]), (.34, .18, .12) if ax == 0 else (.12, .18, .34), C["teal2"])
    m.quad(V(xs[0], yt + .30, zs[0]), V(xs[-1], yt + .30, zs[0]), V(xs[-1], yt + .30, zs[-1]), V(xs[0], yt + .30, zs[-1]), C["white"] if not dan else M("#c9d8c4", "hwood"))          # 반자(천장)
    ye = yt + .42 - E * .10
    R_ = Roof(L, D, ye, rh or (D * .5 + E * .5) * .62 + .6, E=E, S=S, kind=roof, lift=lift, q=hip)
    T = Mesh(); raft = C["green"] if dan else C["hwood"]
    R_.build(T, rafter=raft, rafter_end=C["teal2"] if dan else C["hold"], board=C["white"] if not dan else M("#cfe0d2", "plain"), fly=dan if fly is None else fly, ridge_ends=ends, gable=gable or (C["red2"] if dan else C["white"]), dan=dan, step=step)
    n = len(m.p); m.p += [p + V(cx, 0, cz) for p in T.p]; m.c += T.c; m.i += [n + k for k in T.i]
    if roof == "matbae":                                                                                            # 옆 세모벽
        for sg in (-1, 1):
            x = xs[0] if sg < 0 else xs[-1]; vs = np.linspace(-D / 2, D / 2, 9)
            for a, b in zip(vs, vs[1:]): m.quad(V(x, yt + .2, cz + a), V(x, yt + .2, cz + b), V(x, R_.y(x - cx, b) - .26, cz + b), V(x, R_.y(x - cx, a) - .26, cz + a), p_["wall"])
            m.beam(V(x + sg * .04, yt + .30 + (R_.y(0, 0) - yt) * .30, cz - D * .32), V(x + sg * .04, yt + .30 + (R_.y(0, 0) - yt) * .30, cz + D * .32), .10, .16, p_["beam"]); m.beam(V(x + sg * .04, yt + .2, cz), V(x + sg * .04, R_.y(0, 0) - .3, cz), .12, .10, p_["beam"])
    return R_, yt

def plaque(m, F, t, y, w, h, o=.10, board=None, edge=None, tilt=.16):
    """현판 판: 글씨는 장면의 글자판(signs)으로 얹어요."""
    e = edge or C["teal"]; a, b = F.p(t - w / 2, y, o), F.p(t + w / 2, y, o); u = V(F.n[0], 0, F.n[1]) * tilt; P = [a, b, b + V(0, h, 0) + u, a + V(0, h, 0) + u]; k = V(F.n[0], 0, F.n[1]) * .05
    m.quad(*[p + k for p in P], board or C["black"])
    for p, q in zip(P, P[1:] + P[:1]): m.beam(p + k * .6, q + k * .6, .09, .09, e)

# ── 담 ───────────────────────────────────────────────────────────────
def tile_wall(m, P, yf, h=1.7, t=.42, body=None, upper=None, step=1.6, cap=True, capw=.36):
    """기와를 얹은 담: P = [(x, z)…], yf(x, z) = 땅 높이. 비탈에서는 계단처럼 층이 져요. body 아래쪽 돌, upper 위쪽 회벽(없으면 온통 돌)."""
    body = body or C["rubble"]
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); n = max(1, int(round(L / step))); d = (b - a) / L; nr = np.array([-d[1], d[0]])
        for k in range(n):
            p, q = a + d * L * k / n, a + d * L * (k + 1) / n; g = [yf(*p), yf(*q)]; lo, y1 = min(g) - .25, max(g) + h
            ym = lo + .25 + h * .55 if upper is not None else y1
            def rng_(s0, s1, y0, y1_, c, w):
                Q = [p * (1 - s0) + q * s0 - nr * w / 2, p * (1 - s1) + q * s1 - nr * w / 2, p * (1 - s1) + q * s1 + nr * w / 2, p * (1 - s0) + q * s0 + nr * w / 2]; lo_ = [V(r[0], y0, r[1]) for r in Q]; hi_ = [V(r[0], y1_, r[1]) for r in Q]
                for i in range(4): j = (i + 1) % 4; m.quad(lo_[i], hi_[i], hi_[j], lo_[j], c)
                m.quad(hi_[0], hi_[3], hi_[2], hi_[1], c)
            rng_(0, 1, lo, ym, body, t)
            if upper is not None: rng_(0, 1, ym, y1, upper, t * .9)
            if not cap: continue
            w = L / n; A, B = V(p[0], y1, p[1]), V(q[0], y1, q[1]); N3 = V(nr[0], 0, nr[1]); D3 = V(d[0], 0, d[1])
            for s in (1, -1):
                m.quad(A + N3 * s * capw + V(0, .02, 0), B + N3 * s * capw + V(0, .02, 0), B + V(0, .30, 0), A + V(0, .30, 0), C["pan"]); m.quad(A + N3 * s * capw + V(0, -.06, 0), B + N3 * s * capw + V(0, -.06, 0), B + N3 * s * capw + V(0, .03, 0), A + N3 * s * capw + V(0, .03, 0), C["tile"]); m.quad(A + N3 * s * capw + V(0, -.06, 0), B + N3 * s * capw + V(0, -.06, 0), B + N3 * s * t * .4 + V(0, -.05, 0), A + N3 * s * t * .4 + V(0, -.05, 0), C["ridge2"])
                r = max(1, int(round(w / .32)))
                for i in range(r): c = A + D3 * w * (i + .5) / r; m.beam(c + N3 * s * (capw + .01) + V(0, .055, 0), c + N3 * s * .04 + V(0, .335, 0), .11, .07, [C["tile"], C["tile2"]][(i + k) % 2])
            m.beam(A + V(0, .34, 0), B + V(0, .34, 0), .20, .13, C["ridge"])
