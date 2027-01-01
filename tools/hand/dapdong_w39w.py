"""구역 신포문화의거리: 39번길 오거리의 둥근 지붕 문에서 신포로 네거리 앞까지 — 답동성당 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진(신한은행은 거리사진으로). 앞면·간판·바닥: 거리사진(2025년 7월) 일곱 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지·술 상표는 빼고, 음식 사진·얼굴·그림은 비슷한 빛깔 무늬로만).
어림한 것: 건물 뒷면과 지붕, 가게 안, 3층 위 창의 줄, 은행의 뒤쪽과 신포로 쪽 옆면, 세워 둔 차."""
from dapdong_w35k import *
import dapdong_w39w_geo as G7
from dapdong_w39w_geo import X, dc, U, N
ZONE = [tuple(q) for q in G7.ZONE]; WH, YE = "#e6e5df", "#e2b81c"; GONE = []; RW = 1.43                      # 노란 줄까지의 반폭
Y = lambda s: float(np.interp(s, (0, 8, 24, 40, 56, 80), (-21.25, -21.32, -21.48, -21.62, -21.68, -21.72)))      # 길 높이
CTL = [(*X(s, dc(s) + d), Y(s) - .008 * max(0., abs(d) - 1.6)) for s in np.arange(-1, 79, 5.) for d in (-3.9, -1.7, 0, 1.7, 3.9)] + [(*X(s, d), Y(s)) for s in (38, 44, 50, 62, 70, 76) for d in (12, 18, 24)] + [(*X(75.5, d), Y(75.5)) for d in (-6, -2, 12)]
def strip(f, g, a, b, n=2.): S = np.r_[np.arange(a, b, n), b]; return Pg([X(s, f(s)) for s in S] + [X(s, g(s)) for s in S[::-1]]).buffer(0)
def build():
    import dapdong_w39ws as HS, dapdong_w39wn as HN
    h = Hand("w39w", ZONE, CTL, seed=1409, join="dapdong_w39w"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw); a, b = -1., 73.2
    from dapdong_sinporo_k import pink, PINK, X as XS; A("stone", Pg([XS(-1.6, -.6), XS(-1.6, 3.6), XS(7.5, 3.6), XS(7.5, -.6)]), col=PINK, mat="stucco", lift=.03)      # 신포로 쪽 분홍 보도
    A("sett", strip(lambda s: dc(s) - RW - .08, lambda s: dc(s) + RW + .08, a, 78), col="#a9b1b6", mat="slab", lift=.0)
    [A("sett", strip(lambda s: dc(s) + k * (RW + .08), lambda s: dc(s) + k * (RW + .38), a, b), col="#6f7376", mat="stucco", lift=-.01) for k in (-1, 1)]
    A("stone", Pg([X(35.4, 8.6), X(48.7, 8.6), X(48.7, 12), X(35.4, 12)]), col="#bdb7ac", mat="slab", lift=.02); A("stone", Pg([X(37.6, dc(39) + RW + .3), X(41.6, dc(41) + RW + .3), X(41.9, 12), X(37.6, 12)]), col="#8f9598", mat="slab", lift=.02)
    A("stone", strip(lambda s: dc(s) + RW + .38, lambda s: 12., a, 78), col="#d3c5ae", mat="slab", lift=.03); A("stone", strip(lambda s: -1.2, lambda s: dc(s) - RW - .38, a, 78), col="#bfb9ae", mat="slab", lift=.03); A("stone", Pg([X(70, -9), X(78, -9), X(78, 1), X(70, 1)]), col="#cdc4b4", mat="slab", lift=.03)
    A("stone", Z.difference(h.used), col="#b5b0a6", mat="slab", lift=.0); marks(h); h.bake(); HS.houses(h, Y, X); HN.houses(h, Y, X); street(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.12, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, trim=False, **k); rg = np.random.default_rng(8)
    for k in (-1, 1): LN([X(s, dc(s) + k * RW) for s in np.arange(-.8, 72.4, 1.5)] + [X(73.4, dc(73) + k * (RW + .12)), X(74.6, dc(74) + k * (RW + .75))], .17, YE); [P_(LineString([X(s, dc(s) + k * (RW + .12)), X(s, dc(s) + k * (RW + .34))]).buffer(.018), "#3a3d40", lift=.004, trim=False) for s in np.arange(-.6, 73, .16)]
    J = "#7f878b"; [LN([X(s, dc(s) - RW + .1), X(s, dc(s) + RW - .1)], .03, J, lift=.004) for s in np.arange(.2, 76, .62)]; [LN([X(.2 + .62 * k, dc(.62 * k) - RW + .1 + b), X(.2 + .62 * (k + 1), dc(.62 * k) - RW + .1 + b)], .026, J, lift=.004) for k in range(122) for b in ((.55, 1.6, 2.3) if k % 2 else (.95, 1.9))]
    for s in np.arange(.6, 76, 1.02):
        for m in range(4):
            if rg.random() < .22: d = dc(s) + RW + .72 + .62 * m; p = Pg([X(s - .48, d - .29), X(s + .48, d - .29), X(s + .48, d + .29), X(s - .48, d + .29)]); P_(p, ("#c3b69e", "#bdb7ac", "#dccfb9")[int(rg.random() * 3)], lift=.036, trim=False)
            if rg.random() < .4: d = dc(s) - RW - .72 - .62 * m; d > .3 and P_(Pg([X(s - .48, d - .29), X(s + .48, d - .29), X(s + .48, d + .29), X(s - .48, d + .29)]), ("#a5a39c", "#cdc6b9", "#aaa294", "#96989a")[int(rg.random() * 4)], lift=.036, trim=False)
    for s, d in ((19.4, 4.3), (21.8, 5.0), (30.5, 4.5), (40.0, 3.4), (47.0, 3.9), (57.0, 4.1), (62.5, 3.6), (69.5, 4.3)): P_(Pg([X(s - .55, d - .33), X(s + .55, d - .33), X(s + .55, d + .33), X(s - .55, d + .33)]), "#5a5e61", lift=.01, trim=False); P_(Pg([X(s - .48, d - .26), X(s + .48, d - .26), X(s + .48, d + .26), X(s - .48, d + .26)]), "#8b9195", lift=.014, trim=False)
    [P_(Point(*X(s, d)).buffer(.3), "#6f7274", lift=.044, trim=False) for s, d in ((75.0, 7.4), (74.6, .6))]; LN([X(36.6, dc(37) + RW + .55), X(40.8, dc(40) + RW + .55)], .28, "#c8566a", lift=.036)
def lampG(h, s, d, k):
    """잿빛 납작 가로등: ㄱ자로 꺾여 길 위로 뻗은 팔, 줄지은 네모 홈. k=1 이면 북쪽(-1 남쪽)으로 서서 길을 봐요"""
    D = h.W.D; x, z = X(s, d); g = float(h.gy(x, z)); v = -N * k; f = Fr((x, z), v, U if v[0] * U[1] - v[1] * U[0] > 0 else -U); gr, dk = PL("#8a8d90"), PL("#5f6265"); P = [(-.32, .0), (-.12, .25), (.0, .6), (.0, 3.75), (.14, 4.05), (.45, 4.22), (1.75, 4.5)]
    for (a, b), (c, e) in zip(P, P[1:]): D.beam(f.p(a, g + b, 0), f.p(c, g + e, 0), .34, .13, gr)
    for y0 in np.arange(.75, 3.7, .5): [f.box(D, -.03, .03, g + y0, g + y0 + .36, s_ * .168 - .004, s_ * .168 + .004, dk, skip="") for s_ in (-1, 1)]; [f.box(D, e0, e0 + .012 * s2, g + y0, g + y0 + .36, -.06, .06, dk, skip="") for e0, s2 in ((.068, 1), (-.068, -1))]
    D.beam(f.p(1.0, g + 4.27, 0), f.p(1.6, g + 4.4, 0), .24, .03, PL("#efe9d2")); h.W.lamps.append([round(float(v_), 2) for v_ in (f.p(1.35, g + 4.2, 0))]); h.W.fences.append([round(float(x), 2), round(float(z), 2), .2, round(g - .3, 2), round(g + 3, 2)])
def bench(h, s, d, L=1.6):
    """휜 나무 의자: 흰 쇠 끝판이 땅까지 휘고 위는 나무살"""
    D = h.W.D; x, z = X(s, d); g = float(h.gy(x, z)); f = Fr((x, z), U, N if U[0] * N[1] - U[1] * N[0] > 0 else -N); al, wd = PL("#a9adb0"), PL("#8a6a58"); H = .46; P = [(-L / 2 - .12, .0), (-L / 2 + .06, .2), (-L / 2 + .26, .38), (-L / 2 + .5, H), (L / 2 - .5, H), (L / 2 - .26, .38), (L / 2 - .06, .2), (L / 2 + .12, .0)]
    for (a, b), (c, e) in zip(P, P[1:]): D.beam(f.p(a, g + b, 0), f.p(c, g + e, 0), .56, .05, al)
    [f.box(D, -L / 2 + .42 + (L - .84) * i / 11, -L / 2 + .42 + (L - .84) * (i + .72) / 11, g + H + .02, g + H + .05, -.25, .25, wd, skip="") for i in range(11)]; [D.beam(f.p(s_ * (L / 2 - .12 + .05 * j), g + .24 - .06 * j, -.1 + .08 * j), f.p(s_ * (L / 2 + .02), g + .06, .02 * j), .012, .012, PL("#5a5e62")) for s_ in (-1, 1) for j in range(3)]; P4 = [f.uv(*c) for c in ((-L / 2, .28), (L / 2, .28), (L / 2, -.28), (-L / 2, -.28))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + .5) for i in range(4)]
def street(h):
    from dapdong_sinporo_k import pink; pink(h, -1.5, 7.3, .1, lambda s: 3.3, seed=5)
    W, D = h.W, h.W.D; [lampG(h, s, d, k) for s, d, k in ((10.0, 2.55, -1), (25.0, 2.0, -1), (47.2, 1.95, -1), (65.8, 1.85, -1), (13.2, 6.85, 1), (35.0, 6.2, 1), (52.5, 6.0, 1), (73.0, 5.8, 1))]
    [bench(h, s, d) for s, d in ((7.2, 2.45), (12.2, 2.5), (27.0, 2.2), (44.4, 1.75), (51.5, 1.75), (58.1, 1.8), (68.2, 1.8), (10.6, 6.9), (33.0, 6.5), (56.2, 6.1), (61.2, 6.15), (66.0, 6.15))]
    for s, d in ((76.3, 1.0), (75.0, 1.5), (76.0, 6.6), (76.5, 7.9), (74.9, 6.7)): x, z = X(s, d); g = float(h.gy(x, z)); cone_(D, x, z, g, .075, .075, .85, PL("#33363a"), n=10); cone_(D, x, z, g + .85, .08, .05, .07, PL("#26282a"), n=10); cone_(D, x, z, g + .7, .078, .078, .05, PL("#c9b03a"), n=10); W.fences.append([round(x, 2), round(z, 2), .12, round(g - .2, 2), round(g + 1, 2)])
    a, b = np.array(X(76.6, 9.3)), np.array(X(76.6, 10.7)); g = float(h.gy(*a)); [D.beam(V(p[0], g, p[1]), V(p[0], g + .55, p[1]), .09, .09, PL("#33363a")) for p in (a, b)]; D.beam(V(a[0], g + .57, a[1]), V(b[0], g + .57, b[1]), .1, .1, PL("#33363a")); fence_(h, tuple(a), tuple(b), g - .3, g + .8)
    for s, d, y_ in ((41.6, 6.6, .2), (45.2, 6.3, .1)): nopark(h, *X(s, d), y_, c="#e8582c")
    pot_(h, *X(32.0, 6.8), r=.22, c="#3a3c3e", s=.45, hh=.32); pot_(h, *X(36.4, 6.4), r=.2, c="#2a3a4a", s=.42, hh=.32); cone(h, *X(5.8, 2.2)); x, z = X(5.0, 2.0); g = float(h.gy(x, z)); cone_(D, x, z, g, .4, .5, .3, PL("#26282a"), n=16); W.fences.append([round(x, 2), round(z, 2), .52, round(g - .2, 2), round(g + .6, 2)]); x, z = X(70.8, 6.4); g = float(h.gy(x, z)); cone_(h.W.G, x, z, g, .15, .14, .62, M("#b9ac98", "stone"), n=12); [cone_(D, x, z, g + .1 + .1 * k, .24, .24, .06, PL("#26282a"), n=14) for k in range(3)]; W.fences.append([round(x, 2), round(z, 2), .26, round(g - .2, 2), round(g + .8, 2)])
    W.fences and h.car(*X(18.2, 2.55), math.atan2(-U[1], U[0]), "suv", "#eef0f2")
    for a, b, n in (((9, 6.4, .6), (24, 6.8, 7.6), 1), ((26, 6.6, 7.6), (34, 7.4, .8), 1)): a, b = np.array(a), np.array(b); g = Y(a[0]); P = [a + (b - a) * k / 14 - (0, .35 * math.sin(math.pi * k / 14), 0) for k in range(15)]; [D.beam(V(X(p[0], p[2])[0], g + p[1], X(p[0], p[2])[1]), V(X(q[0], q[2])[0], g + q[1], X(q[0], q[2])[1]), .025, .025, PL("#1f2022")) for p, q in zip(P, P[1:])]
    [W.lines.append([*(round(float(v), 2) for v in X(s, dc(s))), round(math.atan2(U[1], U[0]), 3), L_]) for s, L_ in ((22.0, 30.0), (56.0, 30.0))]
