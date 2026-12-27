"""내동 성공회성당 걸어 보기 장면(성당 안팎·마당·담·정문)을 코드로 만듭니다. (AI 생성 아님, 2026-12-27)

겉모습은 거리 사진(2025-07), 성당 안은 인천시 관광 누리집(인천투어)·신문·백과 사진을 눈으로 보고 적은 기록을 따랐어요(사진은 들어 있지 않아요).
색유리 그림은 실제 작품을 베끼지 않고, 빛깔만 닮은 조각 무늬로 새로 그렸어요. 층 높이는 사진에서 잰 어림값입니다.
사용: python -B tools/make_walk_naedong.py  → assets/walk/naedong.glb, naedong-movers.glb   (동네는 make_town.py naedong)
"""
import json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union
import shapely
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); av = sys.argv; sys.argv = ["make_town.py", "naedong"]
src = open(os.path.join(HERE, "make_town.py"), encoding="utf-8").read(); g = {"__file__": os.path.join(HERE, "make_town.py")}; exec(compile(src[:src.index("# ── 장면 설정")], "make_town.py", "exec"), g); sys.argv = av
import nd_landmarks as ND, glbkit
from nd_landmarks import W, UV, FL, YARD, KEEP, yard_y
from townkit import V, M, Fr, PL, shade, tint, out_n
from glbkit import Mesh, save_parts, save_tile_groups, hexcol
from walkkit import car, Rand, add_walkers
HB = g["Harbor"](); HB.detrend(); S = ND.Site(HB, HB.D); H = lambda x, z: float(S.base(x, z)); rnd = Rand(1956); rng = np.random.default_rng(1956); PARTS = []; OUTD = os.path.join(HERE, "..", "assets", "walk")
OUT, INN, CEIL, DT, GRD = Mesh(), Mesh(), Mesh(), Mesh(), Mesh(); TREES, BUSHES, SIGNS = [], [], []
ST, ST2, TRIM = M("#a5a6a4", "ashlar"), M("#989a98", "ashlar"), M("#bdbcb6", "stone"); TILE, RIDGE = M("#9f6350", "tiles"), M("#8a5444", "stone"); BRK = M("#a4513a", "brick"); WHT, DW, DW2 = PL("#eceae2"), M("#4a3022", "hwood"), M("#3d271b", "wood"); PLA = M("#ece6d8", "stucco"); PIL = M("#9fa09e", "ashlar"); FLR = M("#6a4630", "hwood"); RED = PL("#8a2226"); GL = PL("#3f4c54")
P = lambda u, y, v: (lambda q: V(q[0], y, q[1]))(W(u, v))
def fr(u0, v0, u1, v1):
    """벽 틀: (u0,v0) 왼쪽 → (u1,v1) 오른쪽, 바깥에서 볼 때"""
    a, b = np.array(W(u0, v0)), np.array(W(u1, v1)); n, t = out_n(a, b); return Fr(a, t, n), float(np.linalg.norm(b - a))
def wall(m, f, x0, x1, y0, y1, col, z=0., holes=(), dep=0., rev=None):
    """구멍 난 벽: holes = [(x0, x1, y0, y1)]. dep > 0 이면 구멍 둘레에 벽 두께"""
    xs = sorted({x0, x1, *[v for h in holes for v in h[:2] if x0 < v < x1]}); ys = sorted({y0, y1, *[v for h in holes for v in h[2:4] if y0 < v < y1]})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            if any(h[0] - 1e-6 <= a and b <= h[1] + 1e-6 and h[2] - 1e-6 <= c and d <= h[3] + 1e-6 for h in holes): continue
            f.quad(m, [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], col)
    if dep:
        for a, b, c, d in [h[:4] for h in holes]: [f.quad(m, q, rev or col) for q in ([(a, c, z), (a, c, z - dep), (a, d, z - dep), (a, d, z)], [(b, c, z - dep), (b, c, z), (b, d, z), (b, d, z - dep)], [(a, d, z), (a, d, z - dep), (b, d, z - dep), (b, d, z)], [(a, c, z - dep), (a, c, z), (b, c, z), (b, c, z - dep)])]
def arc(cx, cy, r, n=12, a0=0., a1=math.pi, ry=None): return [(cx + r * math.cos(t), cy + (ry or r) * math.sin(t)) for t in np.linspace(a0, a1, n + 1)]
def lunette(m, f, cx, y0, r, h, zf, zg, wallcol, y1, x0, x1, frame=True, glass=GL, ins=False):
    """반달창이 난 벽 한 칸: x0~x1, y0~y1 벽에서 가운데 반달 구멍(반너비 r, 높이 h)을 비우고 유리와 흰 살을 넣어요"""
    A = arc(cx, y0, r, 14, ry=h); f.quad(m, [(x0, y0, zf), (cx - r, y0, zf), (cx - r, y1, zf), (x0, y1, zf)], wallcol); f.quad(m, [(cx + r, y0, zf), (x1, y0, zf), (x1, y1, zf), (cx + r, y1, zf)], wallcol)
    for (a, b), (c, d) in zip(A, A[1:]): f.quad(m, [(c, d, zf), (a, b, zf), (a, y1, zf), (c, y1, zf)], wallcol); f.quad(m, [(a, b, zf), (c, d, zf), (c, d, zg), (a, b, zg)], TRIM if not ins else PLA); m.tri(f.p(cx, y0, zg), f.p(a, b, zg), f.p(c, d, zg), glass)
    f.quad(m, [(cx - r, y0, zf), (cx + r, y0, zf), (cx + r, y0, zg), (cx - r, y0, zg)], TRIM if not ins else PLA)
    if frame:
        o = zg + .03 if zf > zg else zg - .03; w = WHT
        for (a, b), (c, d) in zip(A, A[1:]): DT.beam(f.p(a * .985 + cx * .015, b, o), f.p(c * .985 + cx * .015, d, o), .07, .07, w)
        DT.beam(f.p(cx - r, y0 + .03, o), f.p(cx + r, y0 + .03, o), .07, .07, w)
        for t in (.25, .5, .75): a = math.pi * t; DT.beam(f.p(cx, y0 + .03, o), f.p(cx + r * math.cos(a), y0 + h * math.sin(a), o), .045, .045, w)
        for (a, b), (c, d) in zip(arc(cx, y0, r * .5, 8, ry=h * .5), arc(cx, y0, r * .5, 8, ry=h * .5)[1:]): DT.beam(f.p(a, b, o), f.p(c, d, o), .04, .04, w)
def lattice(f, x0, x1, y0, y1, z=-.12):
    """마름모로 구멍을 내어 쌓은 붉은 벽돌 칸"""
    f.quad(OUT, [(x0, y0, z - .16), (x1, y0, z - .16), (x1, y1, z - .16), (x0, y1, z - .16)], PL("#2f2622")); bw, bh = .23, .115; nx, ny = max(2, int((x1 - x0) / bw)), max(2, int((y1 - y0) / bh)); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(ny):
        i = 0
        while i < nx:
            hole = 3 < j < ny - 2 and 1 <= i < nx - 1 and (i + (j // 2) * 1) % 3 == 0 and (j % 2 == 0 or True) and (i + 2 * (j // 2)) % 3 == 0
            k = i
            while k < nx and not (3 < j < ny - 2 and 1 <= k < nx - 1 and (k + (j // 2)) % 3 == 0): k += 1
            if k > i: f.quad(OUT, [(x0 + dx * i, y0 + dy * j, z), (x0 + dx * k, y0 + dy * j, z), (x0 + dx * k, y0 + dy * (j + 1), z), (x0 + dx * i, y0 + dy * (j + 1), z)], BRK)
            i = max(k + 1, i + 1)
def roofq(m, a, b, c, d, th=.16, col=TILE):
    """기와 지붕 한 면(a b 처마, c d 용마루)과 두께"""
    m.quad(a, b, c, d, col); dn = V(0, th, 0); m.quad(b - dn, a - dn, d - dn, c - dn, PL("#5a3a2a"))
    for p, q in ((a, b), (b, c), (d, a)): m.quad(p - dn, q - dn, q, p, PL("#8a4632"))
L0, L1 = 0.0, 26.5; AV, NV = 7.35, 4.15; F0 = FL; EA, TA = FL + 3.3, FL + 4.75; NE, RD = FL + 7.2, FL + 10.7; BAY = [L0 + (L1 - L0) * i / 5 for i in range(6)]; base = YARD - .6
def church():
    # ── 옆복도 바깥벽: 화강석 기둥 사이 벽돌 격자 칸 (동·서 같음) ──
    for sg in (1, -1):
        f, L = fr(L1, AV, L0, AV) if sg > 0 else fr(L0, -AV, L1, -AV); f = f if (f.n @ ND.B_) * sg > 0 else fr(L0, AV, L1, AV)[0] if sg > 0 else fr(L1, -AV, L0, -AV)[0]; flip = abs(np.dot(np.array(f.o) - W(L0, sg * AV), np.array(f.o) - W(L0, sg * AV))) > 1
        X = lambda u: (L1 - u) if flip else (u - L0)
        f.box(OUT, 0, L, base, FL + .55, -.4, .06, ST2, skip="bd"); f.box(OUT, 0, L, EA - .35, EA, -.4, .0, TRIM, skip="b")
        for i in range(6): x = X(BAY[i]); f.box(OUT, max(0, x - .42), min(L, x + .42), base, EA, -.4, .16, ST, skip="bd")
        for i in range(5):
            x0, x1 = sorted((X(BAY[i]) , X(BAY[i + 1]))); lattice(f, x0 + .42, x1 - .42, FL + .55, EA - .35)
        # 안벽: 흰 회벽과 네모 격자창
        h = [(X((BAY[i] + BAY[i + 1]) / 2) - .8, X((BAY[i] + BAY[i + 1]) / 2) + .8, FL + 1.15, FL + 2.45) for i in range(5)]
        wall(INN, f, 0, L, FL - .1, EA + .2, PLA, z=-.42, holes=h)
        for a, b, c, d in h:
            f.quad(INN, [(a, c, -.40), (b, c, -.40), (b, d, -.40), (a, d, -.40)], PL("#cfe0e6")); [DT.beam(f.p(a + (b - a) * j / 6, c, -.45), f.p(a + (b - a) * j / 6, d, -.45), .045, .045, DW) for j in range(7)]; [DT.beam(f.p(a, c + (d - c) * j / 5, -.45), f.p(b, c + (d - c) * j / 5, -.45), .045, .045, DW) for j in range(6)]
        # 옆복도 지붕(외쪽)
        a, b = P(L0 - .3, EA - .12, sg * (AV + .5)), P(L1 + .35, EA - .12, sg * (AV + .5)); c, d = P(L1 + .35, TA, sg * NV), P(L0 - .3, TA, sg * NV); roofq(OUT, *((a, b, c, d) if sg < 0 else (b, a, d, c)))
        CEIL.quad(*(q - V(0, .22, 0) for q in ((b, a, d, c) if sg < 0 else (a, b, c, d))), M("#5a3b28", "wood"))
        # 높은 벽: 반달창 다섯
        f2 = Fr(np.array(f.o) - f.n * (AV - NV), f.t, f.n)
        for i in range(5):
            x0, x1 = sorted((X(BAY[i]), X(BAY[i + 1]))); cx = (x0 + x1) / 2; f2.quad(OUT, [(x0, TA - .35, 0), (x1, TA - .35, 0), (x1, TA + .30, 0), (x0, TA + .30, 0)], ST); lunette(OUT, f2, cx, TA + .30, 1.35, 1.12, 0, -.2, ST, NE, x0, x1); f2.quad(INN, [(x0, FL + 3.55, -.45), (x1, FL + 3.55, -.45), (x1, TA + .30, -.45), (x0, TA + .30, -.45)], PLA); lunette(INN, f2, cx, TA + .30, 1.35, 1.12, -.45, -.25, PLA, NE + .1, x0, x1, frame=False, glass=PL("#dfeaf0"), ins=True)
            for (a, b), (c, d) in zip(arc(cx, TA + .30, 1.42, 12, ry=1.19), arc(cx, TA + .30, 1.42, 12, ry=1.19)[1:]): DT.beam(f2.p(a, b, .03), f2.p(c, d, .03), .16, .07, TRIM)
        for i in range(6): x = X(BAY[i]); f2.box(OUT, x - .14, x + .14, TA - .1, NE, 0, .16, TRIM, skip="b")
        f2.box(OUT, 0, L, NE - .16, NE, 0, .14, TRIM, skip="b")
        # 기둥 줄과 나무 보
        for i in range(1, 6): q = W(BAY[i] if i < 5 else L1 - .3, sg * (NV - .02)); fp = Fr(q, ND.A_, ND.B_); fp.box(INN, -.36, .36, FL - .1, FL + 3.3, -.36, .36, PIL, skip="d"); fp.box(INN, -.42, .42, FL + 3.12, FL + 3.32, -.42, .42, TRIM); fp.box(INN, -.42, .42, FL - .1, FL + .3, -.42, .42, TRIM, skip="d")
        fb = Fr(W(0, sg * (NV - .02)), ND.A_, ND.B_); fb.box(INN, 0, L1, FL + 3.3, FL + 3.62, -.2, .2, DW)
        # 옆복도 천장 보
        for u in BAY[1:5]: CEIL.beam(P(u, FL + 3.1, sg * (AV - .45)), P(u, FL + 3.45, sg * NV), .14, .2, DW)
    # ── 높은 지붕 ──
    for sg in (1, -1): a, b, c, d = P(-5.4, NE - .06, sg * (NV + .42)), P(L1 + .3, NE - .06, sg * (NV + .42)), P(L1 + .3, RD, 0), P(-5.4, RD, 0); roofq(OUT, *((a, b, c, d) if sg < 0 else (b, a, d, c))); CEIL.quad(*(q - V(0, .24, 0) for q in ((b, a, d, c) if sg < 0 else (a, b, c, d))), M("#5e3e2a", "hwood"))
    OUT.beam(P(-5.5, RD + .05, 0), P(L1 + .35, RD + .05, 0), .3, .2, RIDGE)
    for sg in (1, -1): f, L = fr(L0, NV, L0 - 5.1, NV) if sg > 0 else fr(L0 - 5.1, -NV, L0, -NV); f = f if (f.n @ ND.B_) * sg > 0 else fr(L0 - 5.1, NV, L0, NV)[0] if sg > 0 else fr(L0, -NV, L0 - 5.1, -NV)[0]; wall(OUT, f, 0, L, FL + 2.8, NE, ST); wall(INN, f, 0, L, FL + 3.0, NE + .1, PLA, z=-.45); wall(OUT, f, .0, L, NE - .16, NE, TRIM, z=.1)
    for u in [L0 - 2.5] + BAY[:-1] + [L1 - .4]:                                  # 지붕틀: 가로보·왕대공·빗대공·서까래
        CEIL.beam(P(u, NE - .1, -NV + .3), P(u, NE - .1, NV - .3), .2, .26, DW); CEIL.beam(P(u, NE, 0), P(u, RD - .5, 0), .16, .16, DW)
        for sg in (1, -1): CEIL.beam(P(u, NE + .05, sg * (NV - .35)), P(u, RD - .42, 0), .16, .2, DW); CEIL.beam(P(u, NE + .1, sg * .1), P(u, NE + 1.75, sg * (NV - .35) * .5), .11, .13, DW)
    for sg in (1, -1):
        for t in (.33, .66): CEIL.beam(P(-5.0, NE + (RD - NE) * t - .3, sg * (NV - .3) * (1 - t)), P(L1, NE + (RD - NE) * t - .3, sg * (NV - .3) * (1 - t)), .1, .12, DW)
    apse(); siderooms(); tower(); furniture()
    # 남서쪽 박공벽(종탑 양옆)
    for z_, m, c in ((.0, OUT, ST), (-.45, INN, PLA)):
        f, L = fr(L1, -AV, L1, AV); f = f if f.n @ ND.A_ > 0 else fr(L1, AV, L1, -AV)[0]; mid = L / 2; dh = (mid - .95, mid + .95, FL, FL + 2.6)
        wall(m, f, 0, L, base if m is OUT else FL - .1, EA, c, z=z_, holes=[(dh[0], dh[1], base if m is OUT else FL - .1, dh[3])], dep=0)
        for s_ in (0, 1): x0, x1 = (0, AV - NV) if s_ == 0 else (L, L - (AV - NV)); q = [f.p(x0, EA, z_), f.p(x1, EA, z_), f.p(x1, TA + .1, z_)]; m.tri(*(q if s_ == 0 else q[::-1]), c)
        wall(m, f, AV - NV, L - (AV - NV), EA, NE, c, z=z_); m.tri(f.p(AV - NV, NE, z_), f.p(L - (AV - NV), NE, z_), f.p(mid, RD, z_), c)
        if m is OUT: [f.box(OUT, x - .02, x + .02, base, EA, 0, .02, TRIM) for x in ()]
        else: [f.box(INN, a, b, FL - .05, dh[3] + .1, -.52, -.42, DW) for a, b in ((dh[0] - .16, dh[0]), (dh[1], dh[1] + .16))]; f.box(INN, dh[0] - .16, dh[1] + .16, dh[3], dh[3] + .22, -.52, -.42, DW)
    # 마루 바닥과 붉은 양탄자
    for u in np.arange(0, L1, 2.65):
        for v0, v1 in ((-AV + .4, -NV), (-NV, NV), (NV, AV - .4)): u1 = min(L1, u + 2.65); INN.quad(P(u1, FL, v0), P(u, FL, v0), P(u, FL, v1), P(u1, FL, v1), FLR)
    INN.quad(P(L1 - 1, FL + .015, -.62), P(-.4, FL + .015, -.62), P(-.4, FL + .015, .62), P(L1 - 1, FL + .015, .62), RED)
def ring(rad, n=10): return [(-5.1 - rad * math.sin(t), rad * math.cos(t)) for t in np.linspace(0, math.pi, n + 1)]      # 후진 둥근 벽: 동쪽 → 북동 → 서쪽
def glasspic(f, x0, x1, y0, y1, z, sd):
    """색유리: 실제 그림을 베끼지 않은 조각 무늬 — 푸른 바탕에 금빛·붉은 조각, 납선"""
    r = np.random.default_rng(sd); nx, ny = 5, 15; X = np.linspace(x0, x1, nx + 1); Y = np.linspace(y0, y1, ny + 1); J = np.array([[(x + (r.uniform(-.06, .06) if 0 < i < nx else 0), y + (r.uniform(-.07, .07) if 0 < j < ny else 0)) for j, y in enumerate(Y)] for i, x in enumerate(X)])
    for i in range(nx):
        for j in range(ny):
            t = (j + .5) / ny; c = abs((i + .5) / nx - .5) * 2; pal = ("#2f6fc8", "#5aa0e0", "#8fc8ee") if c > .7 or t > .86 else ("#e8c24a", "#f3e2a0", "#d8563a") if .35 < t < .8 and c < .25 else ("#c83a3a", "#3f8a5a", "#e8b84a", "#4a86d0", "#f0e6c8", "#7a4a9a")
            q = [J[i][j], J[i + 1][j], J[i + 1][j + 1], J[i][j + 1]]; f.quad(INN, [(a, b, z) for a, b in q], PL(pal[int(r.integers(len(pal)))]))
    for i in range(nx + 1): [DT.beam(f.p(*J[i][j], z + .015), f.p(*J[i][j + 1], z + .015), .022, .02, PL("#22242a")) for j in range(ny)]
    for j in range(ny + 1): [DT.beam(f.p(*J[i][j], z + .015), f.p(*J[i + 1][j], z + .015), .022, .02, PL("#22242a")) for i in range(nx)]
def apse():
    R0, R1 = 3.95, 3.45; A, B = ring(R0), ring(R1); yt = NE - .2; stone_in = M("#b9b09b", "ashlar")
    for i in range(10):
        (u0, v0), (u1, v1) = A[i], A[i + 1]; f, L = fr(u0, v0, u1, v1); mid = np.array([(u0 + u1) / 2 + 5.1, (v0 + v1) / 2]); f = f if (np.array(f.n) @ (ND.A_ * mid[0] + ND.B_ * mid[1])) > 0 else fr(u1, v1, u0, v0)[0]; win = i in (2, 4, 5, 7)
        wall(OUT, f, 0, L, base, yt, ST); f.box(OUT, 0, L, yt - .2, yt, 0, .14, TRIM, skip="b")
        if i in (2, 7) or i == 4: pass
        OUT.tri(P(u0, yt + .02, v0) if f.n @ np.array([0, 0]) else P(u0 * 1.0, yt, v0), P(u1, yt, v1), P(-5.1, RD - 1.0, 0), TILE) if False else None
        e0, e1 = ring(R0 + .45)[i], ring(R0 + .45)[i + 1]; a, b, c = P(e0[0], yt - .08, e0[1]), P(e1[0], yt - .08, e1[1]), P(-5.2, RD, 0); up = np.cross(b - a, c - a)[1] > 0; OUT.tri(*((a, b, c) if up else (b, a, c)), TILE); CEIL.tri(*((b - V(0, .2, 0), a - V(0, .2, 0), c - V(0, .3, 0)) if up else (a - V(0, .2, 0), b - V(0, .2, 0), c - V(0, .3, 0))), M("#5e3e2a", "wood")); OUT.quad(a - V(0, .16, 0), b - V(0, .16, 0), b, a, PL("#8a4632")); CEIL.beam(P(B[i][0], NE - .3, B[i][1]), c - V(0, .4, 0), .1, .14, DW)
        (u0, v0), (u1, v1) = B[i], B[i + 1]; fi, Li = fr(u0, v0, u1, v1); fi = Fr(fi.o, fi.t, -np.array(fi.n)) if (np.array(fi.n) @ (ND.A_ * mid[0] + ND.B_ * mid[1])) > 0 else fi      # 안쪽을 보는 틀
        wall(INN, fi, 0, Li, FL + .3, NE, stone_in)
    # 높은 색유리 창 셋(가운데·양옆): 안에서는 빛나고 밖에서는 어두운 유리
    for th, sd in ((math.pi / 2, 1), (math.pi * .21, 2), (math.pi * .79, 3)):
        c = np.array([-5.1 - math.sin(th) * (R1 - .02), math.cos(th) * (R1 - .02)]); d = np.array([-math.sin(th), math.cos(th)]); t = np.array([-d[1], d[0]]); a, b = c - t * .62, c + t * .62; f, L = fr(*a, *b); inn = -(ND.A_ * d[0] + ND.B_ * d[1]); f = Fr(f.o, f.t, inn); y0, y1 = FL + 2.0, FL + 5.35
        f.box(INN, -.14, L + .14, y0 - .16, y0, -.2, .16, TRIM, skip="b"); f.box(INN, -.14, 0, y0, y1, -.2, .14, TRIM, skip="b"); f.box(INN, L, L + .14, y0, y1, -.2, .14, TRIM, skip="b"); glasspic(f, 0, L, y0, y1, .04, sd)
        for (p, q), (r_, s_) in zip(arc(L / 2, y1, L / 2, 10), arc(L / 2, y1, L / 2, 10)[1:]): INN.tri(*(f.p(L / 2, y1, .04), f.p(p, q, .04), f.p(r_, s_, .04)), PL("#5aa0e0" if int(p * 9) % 2 else "#e8c24a")); INN.beam(f.p(p, q, .07), f.p(r_, s_, .07), .16, .14, TRIM)
        c2 = np.array([-5.1 - math.sin(th) * (R0 + .02), math.cos(th) * (R0 + .02)]); a, b = c2 - t * .62, c2 + t * .62; fo, Lo = fr(*a, *b); fo = Fr(fo.o, fo.t, -inn); fo.quad(OUT, [(0, y0, .05), (Lo, y0, .05), (Lo, y1, .05), (0, y1, .05)], PL("#3a4650")); [OUT.tri(fo.p(Lo / 2, y1, .05), fo.p(p, q, .05), fo.p(r_, s_, .05), PL("#3a4650")) for (p, q), (r_, s_) in zip(arc(Lo / 2, y1, Lo / 2, 8), arc(Lo / 2, y1, Lo / 2, 8)[1:])]; fo.box(OUT, -.12, Lo + .12, y0 - .16, y0, 0, .14, TRIM, skip="b")
        for x in (0, Lo / 2, Lo): DT.beam(fo.p(x, y0, .08), fo.p(x, y1 + (0 if x != Lo / 2 else Lo / 2), .08), .06, .05, WHT)
        for y in np.arange(y0 + .55, y1, .55): DT.beam(fo.p(0, y, .08), fo.p(Lo, y, .08), .04, .04, WHT)
    # 제단: 붉은 양탄자 계단 셋, 제대, 나무 십자가, 촛대
    pts = lambda r, u1: [q for q in ring(r, 14)] + [(u1, -min(r, NV - .5)), (u1, min(r, NV - .5))]
    for i, (r, u1, y) in enumerate(((3.42, .2, FL + .16), (3.42, -1.2, FL + .32), (3.42, -2.6, FL + .48))):
        q = Polygon([W(*p) for p in pts(r, u1)]).buffer(0)
        for t in shapely.constrained_delaunay_triangles(q).geoms: a = list(t.exterior.coords)[:3]; up = (a[1][1] - a[0][1]) * (a[2][0] - a[0][0]) - (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]); a = a if up > 0 else a[::-1]; INN.tri(*[V(x, y, z) for x, z in a], RED)
        INN.quad(P(u1, y - .16, -(NV - .5)), P(u1, y - .16, NV - .5), P(u1, y, NV - .5), P(u1, y, -(NV - .5)), RED)
    y = FL + .48; f = Fr(W(-5.0, 0), ND.B_, ND.A_); f.box(INN, -1.25, 1.25, y, y + .95, -.42, .42, M("#7a4a2c", "hwood"), skip="d"); f.box(INN, -1.38, 1.38, y + .95, y + 1.03, -.52, .52, PL("#f6f4ee"), skip=""); f.box(INN, -1.38, 1.38, y + .62, y + .96, .515, .53, PL("#f6f4ee")); f.box(DT, -.5, .5, y + .2, y + .62, .425, .44, PL("#c9a24a"))
    for x in (-1.05, 1.05): f.box(DT, x - .06, x + .06, y + 1.03, y + 1.08, -.06, .06, PL("#c9a24a")); f.box(DT, x - .025, x + .025, y + 1.08, y + 1.5, -.025, .025, PL("#f4efe0"))
    c = W(-5.1 - 3.05, 0); f = Fr(c, ND.B_, ND.A_); f.box(INN, -.07, .07, FL + 5.55, FL + 7.55, -.05, .05, DW2, skip=""); f.box(INN, -.62, .62, FL + 6.85, FL + 6.99, -.05, .05, DW2, skip="")      # 매달린 나무 십자가
def siderooms():
    """후진 양옆의 낮은 방(붉은 기와)"""
    for sg in (1, -1):
        c = [(-5.1, sg * NV), (0.0, sg * NV), (0.0, sg * 10.1), (-5.1, sg * 10.1)]; e = FL + 2.75
        for (a, b) in ((1, 2), (2, 3), (3, 0)):
            f, L = fr(*c[a], *c[b]); m_ = np.array([(c[a][0] + c[b][0]) / 2 + 2.55, (c[a][1] + c[b][1]) / 2 - sg * 7.1]); f = f if np.array(f.n) @ (ND.A_ * m_[0] + ND.B_ * m_[1]) > 0 else fr(*c[b], *c[a])[0]
            wall(OUT, f, 0, L, base, e, ST); f.box(OUT, 0, L, base, FL + .4, 0, .06, ST2, skip="b")
            if L > 4.5: [f.box(OUT, x - .5, x + .5, FL + 1.0, FL + 2.2, -.02, .02, PL("#48565e"), skip="b") or f.box(OUT, x - .62, x + .62, FL + .88, FL + 1.0, 0, .08, TRIM, skip="b") or [DT.beam(f.p(x + d_, FL + 1.0, .04), f.p(x + d_, FL + 2.2, .04), .05, .05, WHT) for d_ in (-.48, 0, .48)] or [DT.beam(f.p(x - .5, y_, .04), f.p(x + .5, y_, .04), .05, .05, WHT) for y_ in (FL + 1.02, FL + 1.6, FL + 2.18)] for x in (L * .3, L * .7)]
        a, b, c_, d = P(-5.5, e - .1, sg * 10.5), P(.35, e - .1, sg * 10.5), P(.35, FL + 4.6, sg * NV), P(-5.5, FL + 4.6, sg * NV); roofq(OUT, *((a, b, c_, d) if sg < 0 else (b, a, d, c_)))
        for u in (-5.1, 0.0): q = [P(u, e, sg * 10.1), P(u, e, sg * NV), P(u, FL + 4.45, sg * NV)]; OUT.tri(*q, ST); OUT.tri(*q[::-1], ST)
        # 회당에서 보이는 안쪽: 흰 벽과 아치 어귀(닫힌 나무문)
        f = Fr(W(0.0, sg * NV), ND.B_ * sg, ND.A_); wall(INN, f, 0, AV - NV - .4, FL - .1, FL + 3.6, PLA, z=.0); f.box(INN, .8, 2.0, FL, FL + 2.2, 0, .05, DW, skip="b")
        f = Fr(W(-5.1, sg * (NV - .45)), ND.A_, -ND.B_ * sg); wall(INN, f, 0, 5.1, FL - .1, FL + 3.3, PLA)
def tower():
    """종탑: 아래는 네모에 가까운 팔각 돌벽, 가운데 길쭉한 창 두 줄, 위는 겹아치 살창 종루, 붉은 기와 고깔과 십자가"""
    C = np.array(W(28.35, 0)); r0, r1 = 3.35, 3.02; y0, y1, y2, y3 = base, FL + 8.8, FL + 13.2, FL + 14.7; oc = lambda r, y: [V(C[0] + ND.A_[0] * r * math.cos(a) + ND.B_[0] * r * math.sin(a), y, C[1] + ND.A_[1] * r * math.cos(a) + ND.B_[1] * r * math.sin(a)) for a in [math.pi / 8 + math.pi / 4 * k for k in range(8)]]
    R0 = oc(r0, 0); 
    for k in range(8):
        a, b = R0[k], R0[(k + 1) % 8]; f = Fr((a[0], a[2]), (np.array([b[0], b[2]]) - [a[0], a[2]]) / np.hypot(b[0] - a[0], b[2] - a[2])); mid = np.array([(a[0] + b[0]) / 2, (a[2] + b[2]) / 2]) - C
        if f.n @ mid < 0: a, b = b, a; f = Fr((a[0], a[2]), (np.array([b[0], b[2]]) - [a[0], a[2]]) / np.hypot(b[0] - a[0], b[2] - a[2]))
        L = float(np.hypot(b[0] - a[0], b[2] - a[2])); fwd = f.n @ ND.A_ > .9; back = f.n @ ND.A_ < -.9
        holes = [(L / 2 - .78, L / 2 + .78, base, FL + 2.45)] if fwd else [(L / 2 - .95, L / 2 + .95, base, FL + 2.6)] if back else []
        wall(OUT, f, 0, L, y0, y1, ST, holes=holes, dep=.5 if fwd else 0, rev=TRIM); f.box(OUT, 0, L, y1 - .16, y1 + .14, -.3, .16, TRIM, skip="d"); wall(INN, Fr(f.o, f.t, f.n), 0, L, FL - .1, FL + 5.2, PLA, z=-.42, holes=[(h[0], h[1], FL - .1, h[3]) for h in holes])
        if fwd:                                                                  # 갈색 나무문(한 짝은 열려 있어요)과 길쭉한 창 두 줄
            f.box(OUT, L / 2 - 1.0, L / 2 + 1.0, FL + 2.45, FL + 2.8, 0, .12, TRIM, skip="b"); [f.box(OUT, x0, x1, base, FL + 2.45, 0, .1, TRIM, skip="b") for x0, x1 in ((L / 2 - 1.0, L / 2 - .78), (L / 2 + .78, L / 2 + 1.0))]
            f.box(OUT, L / 2 - .78, L / 2 - .72, FL, FL + 2.4, -.48 - .74, -.48, DW2, skip=""); f.box(OUT, L / 2 + .72, L / 2 + .78, FL, FL + 2.4, -.48 - .74, -.48, DW2, skip="")
            for x in (L / 2 - .34, L / 2 + .34):
                for i in range(4): ya = FL + 3.5 + i * 1.22; f.box(OUT, x - .22, x + .22, ya, ya + .98, -.02, .015, PL("#d6dcdc"), skip="b"); [DT.beam(f.p(x + d_, ya, .03), f.p(x + d_, ya + .98, .03), .035, .03, PL("#8f979a")) for d_ in (-.2, 0, .2)]; f.box(OUT, x - .28, x + .28, ya - .12, ya, 0, .06, TRIM, skip="b")
            f.box(OUT, L / 2 - .66, L / 2 - .60, FL + 3.4, FL + 8.4, 0, .06, TRIM, skip="b"); f.box(OUT, L / 2 + .60, L / 2 + .66, FL + 3.4, FL + 8.4, 0, .06, TRIM, skip="b")
    A, B = oc(r0 + .28, y1 + .05), oc(r1, y1 + .75)                             # 허리의 짧은 기와 처마
    for k in range(8): q = [A[k], A[(k + 1) % 8], B[(k + 1) % 8], B[k]]; q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else q[::-1]; OUT.quad(*q, TILE)
    R1 = oc(r1, 0)
    for k in range(8):
        a, b = R1[k], R1[(k + 1) % 8]; f = Fr((a[0], a[2]), (np.array([b[0], b[2]]) - [a[0], a[2]]) / np.hypot(b[0] - a[0], b[2] - a[2])); mid = np.array([(a[0] + b[0]) / 2, (a[2] + b[2]) / 2]) - C
        if f.n @ mid < 0: a, b = b, a; f = Fr((a[0], a[2]), (np.array([b[0], b[2]]) - [a[0], a[2]]) / np.hypot(b[0] - a[0], b[2] - a[2]))
        L = float(np.hypot(b[0] - a[0], b[2] - a[2])); ya, yb = y1 + 1.5, y2 - 1.35; wall(OUT, f, 0, L, y1 + .6, y2, ST); f.box(OUT, 0, L, y2 - .25, y2 + .02, 0, .16, TRIM, skip="b"); f.box(OUT, 0, L, y1 + 1.2, y1 + 1.4, 0, .1, TRIM, skip="b"); f.box(OUT, -.1, .1, y1 + .6, y2, -.1, .07, TRIM, skip="b")
        for x in (L / 2 - .42, L / 2 + .42):                                     # 겹아치 살창
            f.quad(OUT, [(x - .3, ya, .02), (x + .3, ya, .02), (x + .3, yb, .02), (x - .3, yb, .02)], PL("#6f7672")); [OUT.tri(f.p(x, yb, .02), f.p(p, q, .02), f.p(r_, s_, .02), PL("#6f7672")) for (p, q), (r_, s_) in zip(arc(x, yb, .3, 8), arc(x, yb, .3, 8)[1:])]
            for y in np.arange(ya + .12, yb + .1, .2): f.box(DT, x - .28, x + .28, y, y + .05, .02, .09, PL("#c9cdc6"))
            [DT.beam(f.p(p, q, .05), f.p(r_, s_, .05), .09, .08, TRIM) for (p, q), (r_, s_) in zip(arc(x, yb, .36, 8), arc(x, yb, .36, 8)[1:])]; [f.box(DT, x + e, x + e + .08, ya, yb, 0, .08, TRIM, skip="b") for e in (-.4, .32)]
    E_ = oc(r1 + .5, y2 - .08); T_ = V(C[0], y3, C[1])
    for k in range(8): q = [E_[k], E_[(k + 1) % 8], T_]; q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] > 0 else [q[1], q[0], q[2]]; OUT.tri(*q, TILE); OUT.tri(q[1] - V(0, .1, 0), q[0] - V(0, .1, 0), T_ - V(0, .3, 0), PL("#5a3a2a")); OUT.beam(E_[k], T_, .12, .1, RIDGE)
    k_ = PL("#26282a"); OUT.beam(T_ - V(0, .1, 0), T_ + V(0, 1.75, 0), .07, .07, k_); b_ = V(ND.B_[0], 0, ND.B_[1]); OUT.beam(T_ + V(0, 1.2, 0) - b_ * .48, T_ + V(0, 1.2, 0) + b_ * .48, .07, .07, k_)
    Q = Polygon([(p[0], p[2]) for p in R0]).buffer(-.1)                         # 종탑 바닥과 디딤돌
    for t in shapely.constrained_delaunay_triangles(Q).geoms: a = list(t.exterior.coords)[:3]; up = (a[1][1] - a[0][1]) * (a[2][0] - a[0][0]) - (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]); a = a if up > 0 else a[::-1]; INN.tri(*[V(x, FL, z) for x, z in a], M("#a9a397", "slab")); CEIL.tri(*[V(x, FL + 5.2, z) for x, z in a[::-1]], M("#5e3e2a", "wood"))
    f = Fr(W(28.35 + 3.08, 0), ND.B_ * -1, ND.A_) if False else Fr(W(28.35 + 3.08, 0), ND.B_, ND.A_); f.box(GRD, -1.5, 1.5, YARD - .4, FL - .0, -.4, .75, M("#bcb6a9", "step"), skip="d")
def furniture():
    # 긴 의자 두 줄
    for sg in (1, -1):
        for u in np.arange(3.2, L1 - 4.6, 1.02):
            f = Fr(W(u, sg * 2.15), ND.B_, -ND.A_); f.box(INN, -1.42, 1.42, FL + .40, FL + .45, -.2, .22, DW, skip=""); f.box(INN, -1.42, 1.42, FL + .45, FL + .92, -.25, -.20, DW, skip="d")
            for x in (-1.42, 1.36): f.box(INN, x, x + .06, FL, FL + .95, -.27, .24, DW2, skip="d")
            f.box(DT, -1.4, 1.4, FL + .62, FL + .65, -.42, -.25, DW2)
    # 둥근 고리 전등 셋
    for u in (4.5, 11.5, 18.5):
        c = W(u, 0); y = FL + 5.35; n = 14; cc = [(c[0] + .95 * math.cos(2 * math.pi * i / n), c[1] + .95 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
        for a, b in zip(cc, cc[1:]): CEIL.beam(V(a[0], y, a[1]), V(b[0], y, b[1]), .06, .12, PL("#2e2a26"))
        for a in cc[:-1]: DT.cyl(a, .075, .05, y + .08, y + .26, PL("#fff2cc"), seg=7); GLOW.append([round(a[0], 2), round(y + .2, 2), round(a[1], 2)]) if cc.index(a) % 3 == 0 else None
        for i in (0, 5, 9): CEIL.beam(V(cc[i][0], y, cc[i][1]), V(c[0], y + 1.4, c[1]), .02, .02, PL("#2e2a26"))
        CEIL.beam(V(c[0], y + 1.4, c[1]), V(c[0], NE, c[1]), .03, .03, PL("#2e2a26"))
    # 돌 세례반(팔각), 설교대, 독서대, 뒤쪽 보 칸막이
    c = W(L1 - 3.2, 0); INN.cyl(c, .5, .5, FL, FL + .14, TRIM, seg=8); INN.cyl(c, .2, .24, FL + .14, FL + .72, PIL, seg=8); INN.cyl(c, .34, .5, FL + .72, FL + .88, TRIM, seg=8); INN.cyl(c, .52, .52, FL + .88, FL + 1.12, TRIM, seg=8); INN.cyl(c, .42, .42, FL + 1.121, FL + 1.125, PL("#9fc0cc"), seg=8)
    f = Fr(W(1.0, 2.9), ND.B_, ND.A_); f.box(INN, -.5, .5, FL + .35, FL + 1.35, -.45, .45, PIL, skip=""); f.box(INN, -.56, .56, FL + 1.35, FL + 1.45, -.5, .5, TRIM); f.box(INN, -.3, .3, FL, FL + .35, -.3, .3, PIL, skip="d"); f.box(DT, -.3, .3, FL + 1.45, FL + 1.52, -.1, .35, DW); f.box(DT, -.28, .28, FL + .85, FL + 1.32, .455, .47, PL("#2f7a4a"))
    f = Fr(W(1.0, -2.7), ND.B_, ND.A_); f.box(INN, -.22, .22, FL, FL + 1.1, -.18, .18, DW, skip="d"); f.box(INN, -.32, .32, FL + 1.1, FL + 1.18, -.25, .28, DW)
    for sg in (1, -1): INN.beam(P(L1 - 4.4, FL + 2.75, sg * .1), P(L1 - 4.4, FL + 2.75, sg * (NV - .3)), .2, .26, DW)
    f = Fr(W(L1 - .9, 0), ND.B_, -ND.A_)
    # 앉아서 기도하는 사람 몇 명은 넣지 않아요(예배 공간을 조용히)
GLOW = []
def yard():
    """마당 바닥, 정문, 벽돌담, 동쪽 막돌 축대"""
    Y = Polygon(KEEP).buffer(0); ch = unary_union([Polygon([W(L0, -AV), W(L1, -AV), W(L1, AV), W(L0, AV)]), Polygon([W(-5.1, -10.1), W(0, -10.1), W(0, 10.1), W(-5.1, 10.1)]), Point(W(-5.1, 0)).buffer(3.9), Point(W(28.35, 0)).buffer(3.1)]).buffer(.01)
    drive = Polygon([(812.6, 193.2), (816.0, 188.0), (822.5, 186.5), W(26.8, -7.3), W(32.0, -2.0), W(31.6, 7.0), (836.0, 184.2), (834.2, 184.0), (821.2, 202.0), (816.4, 196.5)]).buffer(0).union(Polygon([W(26.6, AV), W(-.5, AV), W(-.5, AV + 3.6), W(26.6, AV + 3.4)]).buffer(.3)).intersection(Y); lawn = Y.difference(ch).difference(drive)
    def fill(P_, col, st=1.6):
        b = P_.bounds
        for x in np.arange(math.floor(b[0]), b[2], st):
            for z in np.arange(math.floor(b[1]), b[3], st):
                for p in g["polys"](P_.intersection(sbox(x, z, x + st, z + st))):
                    if p.area < 1e-4: continue
                    for t in shapely.constrained_delaunay_triangles(p).geoms: a = list(t.exterior.coords)[:3]; up = (a[1][1] - a[0][1]) * (a[2][0] - a[0][0]) - (a[1][0] - a[0][0]) * (a[2][1] - a[0][1]); a = a if up > 0 else a[::-1]; GRD.tri(*[V(q[0], float(yard_y(*q)), q[1]) for q in a], col)
    fill(drive, M("#c4c1b8", "slab")); fill(lawn, M("#7f8f52", "turf"))
    for a_, b_ in zip(list(Y.exterior.coords), list(Y.exterior.coords)[1:]):                                     # 마당 가장자리 옆면: 길보다 조금 높은 자리에서 밑이 뚫려 보이지 않게
        n_ = max(1, int(math.dist(a_, b_) / 1.2)); P_ = [(a_[0] + (b_[0] - a_[0]) * i / n_, a_[1] + (b_[1] - a_[1]) * i / n_) for i in range(n_ + 1)]
        for p_, q_ in zip(P_, P_[1:]): yp, yq = float(yard_y(*p_)), float(yard_y(*q_)); T_ = [V(p_[0], min(yp, H(*p_)) - .7, p_[1]), V(q_[0], min(yq, H(*q_)) - .7, q_[1]), V(q_[0], yq, q_[1]), V(p_[0], yp, p_[1])]; GRD.quad(*T_, M("#a9a69c", "stone")); GRD.quad(*T_[::-1], M("#a9a69c", "stone"))
    # 서쪽 벽돌담(송학로 쪽): 돌 받침 + 벽돌 + 갓, 4.6 m 마다 기둥
    w = ND.WEST; n = int(round((w.length - 1.0) / 4.6)); cs = [np.array(w.interpolate(1.0 + (w.length - 1.0) * i / n).coords[0]) for i in range(n + 1)] + [np.array(q) for q in ((818.6, 146.0), (817.3, 141.0), (816.6, 137.0))]; brk, brk2, cap_ = M("#a3573c", "rust"), M("#8e4a38", "rust"), M("#9c5a44", "brick")
    for a, b in zip(cs, cs[1:]):
        f = Fr(a, (b - a) / np.linalg.norm(b - a)); L = float(np.linalg.norm(b - a)); f = f if f.n[0] < 0 else Fr(b, (a - b) / L); ga, gb = H(*f.uv(0, .5)), H(*f.uv(L, .5)); gmin, gt = min(ga, gb), max(ga, gb); inn = min(float(yard_y(*f.uv(x, -.4))) for x in (0, L)); lo = min(gmin, inn) - .5; yt = gt + 1.35
        f.box(GRD, 0, L, lo, gmin + .3, -.3, .05, M("#a7a296", "rubble"), skip="d"); f.box(GRD, 0, L, gmin + .3, yt, -.27, .0, brk, skip="d"); f.box(GRD, 0, L, yt, yt + .09, -.31, .04, cap_); f.box(GRD, 0, L, yt + .09, yt + .16, -.27, .0, cap_)
        f.box(GRD, -.27, .27, lo, yt + .24, -.40, .13, brk2, skip="d"); f.box(GRD, -.33, .33, yt + .24, yt + .34, -.46, .19, cap_); f.box(GRD, -.27, .27, yt + .34, yt + .42, -.40, .13, cap_)
    # 정문: 어두운 벽돌 기둥 둘
    for (x, z), pl in (((813.6, 192.9), 1), ((816.4, 196.5), 0)):
        t = np.array([816.4 - 813.6, 196.5 - 192.9]); t /= np.linalg.norm(t); f = Fr((x, z), t); f = f if f.n[0] < 0 else Fr((x, z), -t); y = H(*f.uv(0, .6)); f.box(GRD, -.36, .36, y - .6, y + 2.15, -.36, .36, M("#5a463e", "brick"), skip="d"); f.box(GRD, -.42, .42, y + 2.15, y + 2.27, -.42, .42, M("#6a5248", "brick")); f.box(GRD, -.34, .34, y + 2.27, y + 2.38, -.34, .34, M("#6a5248", "brick")); f.box(DT, -.09, .09, y + 2.38, y + 2.66, -.09, .09, PL("#26282a")); f.box(DT, -.07, .07, y + 2.42, y + 2.58, -.095, .095, PL("#fff0c0"))
        if pl: f.box(DT, -.12, .12, y + .55, y + 1.95, .36, .41, M("#8a5a34", "wood")); sign(f, 0, y + 1.25, .425, .22, 1.36, "대한성공회 인천내동교회", "#8a5a34", "#f4ead2", vertical=1)
        else: f.box(DT, -.27, .27, y + 1.15, y + 1.5, .36, .39, PL("#8d9092")); sign(f, 0, y + 1.325, .40, .5, .3, "성공회 내동교회", "#8d9092", "#1c1e20")
    # 이정표
    x, z = 811.9, 191.0; y = H(x, z); GRD.cyl((x, z), .05, .05, y, y + 3.1, PL("#1f2123"), seg=8); GRD.cyl((x, z), .09, .02, y + 3.1, y + 3.3, PL("#e0b83a"), seg=8)
    for i, (txt, a) in enumerate((("홍예문", 2.2), ("내리교회", -.9), ("자유공원", 2.0), ("답동성당", -.6), ("신포국제시장", -.75))): f = Fr((x, z), (math.cos(a), math.sin(a))); yy = y + 2.9 - i * .23; f.box(GRD, .05, 1.05, yy - .09, yy + .09, -.02, .02, PL("#1f2123"), skip=""); sign(f, .55, yy, .024, .96, .16, txt, "#1f2123", "#f2f2ee"); sign(f, .55, yy, -.024, .96, .16, txt, "#1f2123", "#f2f2ee", back=True)
    picket([(815.0, 188.6), (814.0, 191.9)], red=True)
    # 동쪽: 막돌 축대 위 벽돌담, 북동쪽은 쇠창살
    ea = [(857.8, 152.5), (857.6, 157.0), (855.2, 163.5), (852.6, 168.9), (847.8, 177.8), (845.2, 183.2), (842.4, 189.6)]
    l = LineString(ea); n = int(l.length / 3.4); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]
    for i, (a, b) in enumerate(zip(pt, pt[1:])):
        L = float(np.linalg.norm(b - a)); f = Fr(a, (b - a) / L); f = f if f.n[0] > 0 else Fr(b, (a - b) / L); lo = min(H(*f.uv(0, .5)), H(*f.uv(L, .5))) - .6; f.box(GRD, 0, L, lo, YARD + .05, -.5, .0, M("#9c968a", "rubble"), skip="d")
        if i < 4: f.box(GRD, -.2, .2, YARD - .1, YARD + 1.25, -.38, .02, brk, skip="d"); picket([f.uv(.2, -.18), f.uv(L - .2, -.18)], y0=YARD + .1, col="#5a3a30")
        else: f.box(GRD, 0, L, YARD + .05, YARD + 1.0, -.27, .0, brk, skip="d"); f.box(GRD, 0, L, YARD + 1.0, YARD + 1.1, -.31, .04, cap_)
    for q in ((840.0, 144.0), (846.0, 143.8), (852.5, 147.0)): pass
    ns = LineString([(824.6, 151.2), (833.8, 147.4), (835.5, 144.0), (846.0, 143.8), (852.5, 147.0), (857.8, 152.5)]); n = int(ns.length / 3.4); pt = [np.array(ns.interpolate(ns.length * i / n).coords[0]) for i in range(n + 1)]
    for a, b in zip(pt[2:], pt[3:]): L = float(np.linalg.norm(b - a)); f = Fr(a, (b - a) / L); f = f if f.n[1] < 0 else Fr(b, (a - b) / L); lo = min(H(*f.uv(0, .5)), H(*f.uv(L, .5)), YARD) - .6; top = max(YARD, H(*f.uv(L / 2, .5))) + 1.0; f.box(GRD, 0, L, lo, top, -.25, .0, brk, skip="d"); f.box(GRD, 0, L, top, top + .1, -.29, .04, cap_)
    # 조명 기둥 셋(흰 기둥에 등 둘씩)
    for u in (4, 13, 22):
        x, z = W(u, AV + 3.0); GRD.cyl((x, z), .055, .045, YARD, YARD + 4.2, PL("#eef0f0"), seg=8)
        for s_ in (-.2, .2): a = W(u + s_, AV + 2.85); DT.box((a[0], YARD + 4.15, a[1]), (.24, .26, .24), PL("#3a3f42"))
    # 나무: 서쪽 담 안 단풍·은행·느티, 남동쪽 큰 은행나무 둘, 둥근 나무 셋, 주목 화단
    for x, z, h, k in ((822.6, 158.5, 7.6, "maple"), (821.9, 164.5, 7.0, "maple"), (820.6, 170.5, 8.4, "ginkgo"), (819.0, 177.0, 9.4, "zelkova"), (823.4, 153.6, 6.4, "maple"), (843.4, 182.4, 11.5, "ginkgo"), (846.6, 175.6, 10.5, "ginkgo")): TREES.append([x, float(yard_y(x, z)) - .05, z, h, k])
    for x, z in ((817.4, 188.2), (818.6, 185.9), (820.4, 184.4)): BUSHES.append([x, float(yard_y(x, z)) + .6, z, .95, 1.0, 0])
    for u in np.arange(1.2, 26, 1.5): x, z = W(u, -AV - .95); BUSHES.append([x, float(yard_y(x, z)) + .3, z, .55, .9, 0])
def picket(P_, y0=None, red=False, col=None):
    """뾰족한 살이 선 쇠창살"""
    c = PL("#b8302a" if red else col); l = LineString([tuple(q) for q in P_]); n = max(2, int(l.length / .16)); Yf = lambda q: (y0 if y0 is not None else H(q.x, q.y))
    for i in range(n + 1): q = l.interpolate(l.length * i / n); y = Yf(q); DT.beam(V(q.x, y + .05, q.y), V(q.x, y + 1.05 + (.08 if i % 2 else 0), q.y), .035, .035, c)
    a, b = l.interpolate(0), l.interpolate(l.length); [GRD.beam(V(a.x, Yf(a) + h, a.y), V(b.x, Yf(b) + h, b.y), .045, .045, c) for h in (.2, .85)]
def sign(f, x, y, z, w, h, t, bg, fg, vertical=0, back=False):
    q = f.p(x, y, z); it = {"at": [round(float(v), 2) for v in q], "yaw": round(f.face() + (math.pi if back else 0), 3), "w": round(w, 2), "h": round(h, 2), "t": t, "bg": bg, "fg": fg}; vertical and it.update(vertical=1); SIGNS.append(it)
church(); yard()
# ── 자리 이름·빛 ────────────────────────────────────────────────────────────────
sp = lambda x, z, y=None: [round(x, 2), round((y if y is not None else float(yard_y(x, z))) + .04, 2), round(z, 2)]; w_ = lambda u, v, y=None: sp(*W(u, v), y)
SPOTS = {"start": sp(810.8, 199.4, H(810.8, 199.4)), "look": sp(828.0, 182.0), "gate": sp(817.6, 192.4), "tower": w_(33.0, .3), "nave": w_(20.0, 0, FL), "font": w_(L1 - 4.6, .9, FL), "glass": w_(1.6, 0, FL), "lattice": w_(12.0, AV + 1.9), "east": sp(862.5, 169.0, H(862.5, 169.0)), "hall": sp(1073.0, 17.2, H(1073.0, 17.2))}
extras = {"water": -60.0, "minWalkY": -3.0, "spots": SPOTS, "backdrop": "none", "ground": False, "signs": SIGNS, "camCollide": True, "camMax": 14.0, "foliage": {"trees": TREES, "bushes": BUSHES}, "night": {"glow": {"lamp": GLOW}}}
CAR = {n: (lambda m: (car(m, k, hexcol(c)), m)[1])(Mesh()) for n, k, c in (("car_w", "sedan", "#eceeef"), ("car_k", "suv", "#26292e"), ("car_s", "sedan", "#a9aeb4"))}
from walkkit import place
for i, (x, z, a, nm) in enumerate(((829.4, 192.4, 2.18, "car_k"), (831.2, 189.9, 2.18, "car_w"), (833.0, 187.4, 2.18, "car_k"))): place(GRD, CAR[nm], x, float(yard_y(x, z)) + .02, z, a)      # 마당에 세워 둔 차
R1 = [(786.7, 229.1), (789.9, 221.0), (801.5, 204.5), (810.0, 197.3), (811.6, 185.2), (815.5, 165.7), (816.9, 156.5), (815.2, 146.8), (812.4, 137.5), (799.4, 107.8), (794.9, 97.4), (788.3, 86.4)]
def lane(P_, off):
    l = LineString(P_); n = max(2, int(l.length / 5)); o = []
    for i in range(n + 1): s = l.length * i / n; p, q = l.interpolate(max(0, s - 1)), l.interpolate(min(l.length, s + 1)); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t); c = l.interpolate(s); x, z = c.x - t[1] * off, c.y + t[0] * off; o.append([round(x, 2), round(H(x, z) + .02, 2), round(z, 2)])
    return o
for li, (P_, nm) in enumerate(((R1, "car_s"), (R1[::-1], "car_w"))): p = lane(P_, 1.1); PARTS.append((f"drv{li}_0", nm, CAR[nm], tuple(p[0]), 0.0, {"kind": "drive", "path": p, "speed": 5.0, "phase": .3 + .4 * li, "lane": li, "half": 2.4}))
def save_all(out):
    groups = [(GRD, "naedong-walk", "1"), (OUT, "naedong-church", "1"), (INN, "naedong-walkin", "1"), (DT, "naedong-nowalk-detail", "1"), (CEIL, "naedong-nowalk-ceil", "0")]; bake = {n: b for _, n, b in groups}; p0 = glbkit._pack
    def tuned(mesh, name): os.environ["GLB_BAKE"] = "0" if os.environ.get("DD_FAST") else bake.get(name.rsplit(" ", 1)[0], "1"); return p0(mesh, name)
    glbkit._pack = tuned
    try: save_tile_groups([(m, n, 200.0) for m, n, _ in groups if len(m.i)], out, "naedong-walk")
    finally: glbkit._pack = p0; os.environ["GLB_BAKE"] = "1"
save_all(os.path.join(OUTD, "naedong.glb")); save_parts(PARTS, os.path.join(OUTD, "naedong-movers.glb"), "naedong movers", extras); print("tris", {n: len(m.i) // 3 for n, m in (("ground", GRD), ("out", OUT), ("in", INN), ("ceil", CEIL), ("detail", DT))}); print("spots", SPOTS)
