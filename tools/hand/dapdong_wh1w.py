"""우현로 남쪽 구역의 서쪽: 신포프라자(온누리약국), 멋쟁이총각네, 가자주류·신포부부약국 5층, 아이월드 렌즈샵, 샤론플라워, 매머드커피, 35번길 모퉁이, 옅은 돌 4층, 지하상가 어귀 둘, 개항누리길 문기둥 (dapdong_wh1 이 불러 써요)"""
from dapdong_wh1e import *
from dapdong_wh1e import _v
def b1(h):
    """신포프라자 4층: 옅은 잿빛 돌판, 짙은 옆 테, 1층 온누리약국"""
    y = yc(-5) - .02; (q, sd), _ = up(h, XX(G1.B1), 13.6, ("#c6c9ca", "panel"), [X(-5, -14.7), X(1.9, -18)], y=y, par=.4, roof="#86b38c", capcol="#b9bcbc", side=("#cfcdc6", "stucco")); L = q.L; s = lambda v: 1.3 - v
    q.b(.0, .35, .0, 13.4, .0, .16, M("#4a4e54", "panel"), skip="b"); q.b(L - .35, L, .0, 13.4, .0, .16, M("#4a4e54", "panel"), skip="b"); q.b(.0, L, 5.45, 5.75, .0, .2, "#d6d8d6", skip="b")
    for lo, hi in ((3.75, 5.45), (7.0, 8.5), (10.1, 11.6)):
        for a, b in ((.5, 2.7), (2.85, 5.3), (5.45, 8.2), (8.4, 10.3), (10.4, 12.0)): q.w(a, b, lo, hi, n=2, fc="#8f9698" if lo < 5 else "#e6e8e8", gl="#3f4f57" if lo < 5 else "#7f97a0")
    for a, b, t in ((2.7, 5.0, "소아과 이비인후과"), (5.5, 8.1, "정형외과 통증의학과"), (8.4, 10.3, "비뇨기과 피부과")): q.b(a, b, 3.82, 4.12, .08, .1, "#5fb0d4", skip="b"); q.lt((a + b) / 2, 3.97, b - a - .1, .25, t, "#5fb0d4", "#1f3550", z=.11)
    q.lt(5.6, 6.3, 7.2, .8, "성모연합의원", "#c6c9ca", "#2a55b0", z=.04); q.b(.4, 8.9, 2.3, 3.6, .0, .3, M("#eceef0", "plain"), skip="b"); q.lt(2.6, 2.95, 2.7, .6, "신포프라자", "#eceef0", "#2a2c30", z=.31)
    [q.lt(4.45 + .85 * i, 2.98, .85, .95, c, "#eceef0", k, z=.31) for i, (c, k) in enumerate((("온", "#c8285a"), ("누", "#2a62b0"), ("리", "#d9642a")))]; q.lt(7.45, 2.95, 1.2, .62, "약국", "#eceef0", "#2a2c30", z=.31); q.b(9.0, 12.1, 2.35, 3.6, .0, .26, M("#26408a", "plain"), skip="b"); q.lt(10.6, 2.98, 2.9, .7, "성모연합의원", "#26408a", "#eef0f4", z=.27)
    for a, b, k in ((.5, 3.6, 0), (3.8, 6.6, 1), (6.8, 8.9, 2)): q.gl(a, b, .1, 2.25, back="#d9dcd6", n=3, z=.04, sash="white"); q.b(a + .1, b - .1, .15, .5, .05, .07, ("#5fae7a", "#e6e8e4", "#5fae7a")[k], skip="b")
    q.gl(9.2, 10.6, .1, 2.3, back="#8a9aa0", n=1, z=.04); q.b(10.8, 12.0, .1, 2.3, .03, .07, M("#9a9d9f", "rib"), skip="b"); [q.b(x - .12, x + .12, .0, 2.3, .0, .3, M("#4a4e54", "stone"), skip="b") for x in (3.7, 6.7, 9.0)]
def b2(h):
    """멋쟁이총각네 2층: 남색 테, 큰 유리, 분홍 차양 아래 과일·채소 매대"""
    y = yc(5) - .02; (q,), _ = up(h, XX(G1.B2), 7.35, ("#34335c", "panel"), [X(5.4, -14.8)], y=y, par=.25, roof="#dcdcd6", capcol="#2c2b50", side=("#c9c6be", "stucco")); L = q.L; G, D = h.W.G, h.W.D
    q.b(.3, L - .3, 3.5, 5.7, .0, .03, M("#b9ccc6", "plain"), skip="b"); [q.b(x - .03, x + .03, 3.5, 5.7, .03, .06, "#8f9a9a", skip="b") for x in (2.2, 4.1, 6.0)]; q.b(.35, 2.1, 4.6, 5.6, .035, .04, "#4a5a5c", skip="b"); q.b(.3, L - .2, 2.65, 3.45, .0, .1, "#e6e6e4", skip="b")
    q.b(1.9, 6.4, 2.85, 3.5, .1, .3, M("#1f2220", "plain"), skip="b"); [q.b(2.0 + .3 * k, 2.16 + .3 * k, 3.5, 3.62, .1, .3, "#1f2220", skip="b") for k in range(15)]; q.lt(4.4, 3.17, 3.3, .5, "멋쟁이총각네", "#1f2220", "#eef0ea", z=.31); [disc(D, q.f, q.X(100 * x), y + v, .09, .312, PL(c), 9) for x, v, c in ((2.2, 3.2, "#c8323a"), (2.42, 3.2, "#3f8f4a"), (2.31, 3.05, "#e08a2c"))]; h.vines_ = None
    q.b(.1, L - .1, 2.5, 2.85, .1, .22, M("#4f7a3c", "turf"), skip="b"); q.aw(.2, L - .1, 1.95, 2.5, 1.9, "#d98fb4"); q.b(.2, L - .2, .0, 2.4, .02, .05, "#2a2420", skip="b")
    fr = ("#e08a2c", "#c8323a", "#e9c23a", "#6fa03c", "#8f3a5a", "#d9a45a", "#3f7a3a", "#e6e0c8"); rg = np.random.default_rng(3)
    for zz, yy in ((.45, .8), (1.05, .58), (1.65, .36)):
        q.b(.3, L - .3, .0, yy - .24, zz - .28, zz + .28, "#5a5046", skip="")
        for i in range(15): x = .34 + .49 * i; crate(D, q.f, q.X(100 * x), q.X(100 * (x + .45)), zz - .26, zz + .26, y + yy - .24, .2, ("#e4e2da", "#3f6a50", "#d9c9a8", "#3a567a")[(i + int(zz * 5)) % 4], food=("#d98a3a", "#b8443a", "#d9b84a", "#7a9a4a", "#8a4a5a", "#c99a5a", "#4f7a3c", "#ddd6bc")[(i * 3 + int(zz * 7)) % 8])
    fence_(h, q.uv(.1, 2.15), q.uv(L - .1, 2.15), y - .5, y + 1.4)
    for s, t, r in ((6.6, -11.6, 1.5), (3.4, -11.4, 1.35), (-.6, -11.6, 1.2)): x, z = I(*X(s, t)); M1.parasol(h, x, z, ("#a8464a", "#b85a5c"), r, 2.45)
    f = EF(6.6, -11.5); g = h.gy(*f.o); f.box(G, -1.5, 1.5, g, g + .95, -.55, .55, M("#4a7aa8", "plain"), skip=""); [crate(D, f, -1.42 + .57 * k, -.9 + .57 * k, -.46, .46, g + .95, .16, "#e4e2da", food=("#d98a3a", "#7a9a4a", "#d9b84a", "#b8443a", "#4f7a3c")[k]) for k in range(5)]; P = [f.uv(*v) for v in ((-1.5, .55), (1.5, .55), (1.5, -.55), (-1.5, -.55))]; [fence_(h, P[i], P[(i + 1) % 4], g - .4, g + 1.2) for i in range(4)]
    f = EF(9.9, -11.4); g = h.gy(*f.o); [f.box(D, -.42, .42, g + .1 + .24 * k, g + .32 + .24 * k, -.3, .3, PL("#2c6a4c" if k < 6 else "#d9b23a"), skip="") for k in range(7)]; fence_(h, f.uv(-.45, 0), f.uv(.45, 0), g - .3, g + 1.8)
def b3(h):
    """가자주류·신포부부약국 5층: 옅은 돌판, 층마다 띠창"""
    y = yc(14) - .05; (q, sd), _ = up(h, XX(G1.B3), 15.9, ("#d3d4d2", "panel"), [X(14, -14.95), X(20, -18.5)], y=y, par=.4, roof="#cdd3d8", capcol="#c6c8c6", side=("#d0cec8", "stucco")); L, SL = q.L, sd.L; D = h.W.D
    for v, W_ in ((q, L), (sd, SL)):
        for lo, hi in ((4.15, 5.4), (7.0, 8.35), (9.95, 11.3), (12.75, 14.1)):
            n = 5 if v is q else 3; a0 = .5 if v is q else W_ * .28; w = (W_ - .5 - a0) / n
            for k in range(n): v.w(a0 + w * k, a0 + w * (k + 1) - .06, lo, hi, n=2, fc="#a9adae", gl="#5f8a94"); v.b(a0 + w * k + .05, a0 + w * (k + 1) - .1, lo + .02, lo + .4, .05, .07, "#39464c", skip="b")
            v.b(.0, W_, lo - .16, lo - .02, .0, .1, "#b9bbb8", skip="b")
        v.b(.0, W_, 6.62, 6.8, .0, .3, M("#6a3a4c", "plain"), skip="b"); v.b(.0, W_, 3.95, 4.1, .0, .3, M("#6a3a4c", "plain"), skip="b"); v.b(.0, W_, 5.5, 6.6, .0, .1, M("#dfe4e6", "rib"), skip="b")
    [(v.lt(x, 6.02, 2.6, .7, "내과의원", "#dfe4e6", "#1f8a86", z=.115), v.b(x - 1.95, x - 1.55, 5.95, 6.1, .1, .13, "#1f9a8a", skip="b"), v.b(x - 1.82, x - 1.68, 5.82, 6.23, .1, .13, "#1f9a8a", skip="b")) for v, x in ((q, 4.9), (sd, 3.6))]
    q.b(3.0, 7.2, 8.55, 9.75, .0, .14, M("#b06ac0", "plain"), skip="b"); q.b(3.1, 4.1, 8.65, 9.65, .14, .15, "#e9e4ee", skip="b"); sd.b(.6, 4.4, 8.5, 9.8, .0, .14, M("#eceeec", "plain"), skip="b"); sd.lt(2.6, 9.25, 3.4, .55, "인천행복한상담소", "#eceeec", "#3a8a4a", z=.15)
    q.b(.0, 4.55, 2.5, 3.95, .0, .34, M("#5a2440", "plain"), skip="b"); q.lt(2.5, 3.2, 2.7, .8, "가자주류", "#5a2440", "#eee9ec", z=.35); q.lt(.95, 3.68, 1.2, .2, "KAJA WINE", "#5a2440", "#e6dfe4", z=.35); q.aw(.1, 4.5, 1.95, 2.48, 1.2, "#b8323a"); q.b(4.6, L, 2.45, 3.85, .0, .3, M("#dfe3e6", "rib"), skip="b"); q.lt(5.7, 3.12, .9, .42, "신포", "#dfe3e6", "#2a55a0", z=.31); q.lt(6.95, 3.15, 1.35, .72, "부부", "#dfe3e6", "#3a9a5a", z=.31); q.lt(8.1, 3.12, 1.0, .55, "약국", "#dfe3e6", "#2a55a0", z=.31); q.aw(4.7, L - .1, 2.15, 2.44, .7, "#26407a")
    q.b(.0, .5, .0, 2.5, .0, .25, M("#d9d2c4", "stucco"), skip="b"); q.gl(.7, 3.9, .4, 2.3, back="#8a6a50", n=3, z=.04); q.b(4.05, 4.6, .0, 2.5, .0, .25, M("#d9d2c4", "stucco"), skip="b"); [q.b(.8 + .3 * k, .98 + .3 * k, .9, 1.35, .05, .1, ("#5a2438", "#2f5a3a", "#c9a24a")[k % 3], skip="b") for k in range(10)]
    q.gl(4.75, 6.6, .3, 2.2, back="#dfe4e0", n=2, z=.04, sash="white"); q.gl(6.7, 7.6, .05, 2.2, back="#9fb0ae", n=1, z=.04, sash="white"); q.gl(7.7, L - .2, .3, 2.2, back="#dfe4e0", n=1, z=.04, sash="white"); q.b(4.8, 6.55, .32, .78, .06, .08, "#5fa83c", skip="b"); q.lt(5.7, 1.55, .9, .85, "약", "#dfe4e0", "#d03a34", z=.08); q.lt(8.2, 1.5, .6, .6, "약", "#dfe4e0", "#d03a34", z=.08); q.acu(8.9, .1) if False else None
    sd.b(.0, 2.9, 2.5, 3.9, .0, .3, M("#5a2440", "plain"), skip="b"); sd.lt(1.45, 3.2, 2.1, .72, "가자주류", "#5a2440", "#eee9ec", z=.31); sd.b(.0, .5, .0, 2.5, .0, .2, M("#d9d2c4", "stucco"), skip="b"); sd.gl(.6, 2.7, .7, 2.3, back="#8a5a60", n=2, z=.04); sd.b(.65, 2.65, .75, 1.3, .06, .08, "#7a2a44", skip="b"); sd.acu(3.2, .05); sd.b(3.7, 5.0, .0, 3.9, .0, .12, M("#bfe0e2", "plain"), skip="b"); sd.lt(4.35, 3.1, 1.0, .4, "내과의원", "#bfe0e2", "#1f8a86", z=.13); sd.b(3.9, 4.9, .05, 2.2, .12, .15, "#3a4446", skip="b"); sd.b(5.2, SL, .0, 3.9, .0, .03, M("#c9c6bd", "stucco"), skip="b"); sd.w(5.5, 6.6, 1.1, 2.4, n=2, z=.03)
def b4(h):
    """아이월드 렌즈샵·치과의원 2층: 붉은 벽돌 기둥, 청록 간판, 옅은 풀빛 1층"""
    y = yc(34) - .1; bk = ("#7c3a30", "pbrick"); (q, sd), _ = up(h, XX(G1.B4), 7.75, bk, [X(34, -15.7), X(30.1, -17.8)], y=y, par=.15, roof="#4aa584", capcol="#2f9a84", side=("#8a5a4a", "pbrick")); D = h.W.D; mt, tl = M("#7fcfa2", "stucco"), M("#1fa096", "plain")
    for v in (q, sd):
        L = v.L; v.b(.35, L - .3, 5.95, 7.4, .0, .22, tl, skip="b"); v.b(.0, L, 2.5, 3.75, .0, .22, mt, skip="b"); v.b(.0, L, .0, 2.5, .0, .1, mt, skip="b"); v.b(.0, L, 3.78, 4.0, .0, .3, "#cfd6cf", skip="b"); n = 2; w = (L - .7) / n
        for k in range(n): v.w(.35 + w * k, .35 + w * (k + 1) - .25, 4.3, 5.85, n=3, fc="#4a4038", gl="#4f6066")
        v.lt(L * .55, 6.68, 3.3, .82, "치과의원", "#1fa096", "#eef4f2", z=.235); disc(D, v.f, v.X(100 * (L * .55 - 2.2)), y + 6.68, .36, .235, PL("#2a4a9a"), 16); disc(D, v.f, v.X(100 * (L * .55 - 2.2)), y + 6.68, .26, .24, PL("#e6eef2"), 14)
    L = q.L; q.b(-.02, 1.55, 2.5, 3.8, .22, .26, tl, skip="b"); q.lt(3.2, 3.28, 2.7, .72, "아이월드", "#7fcfa2", "#8a1f2c", z=.235); q.lt(6.55, 3.28, 2.2, .72, "렌즈샵", "#7fcfa2", "#8a1f2c", z=.235); gd = PL("#d9c48a")
    for v, xs in ((q, (4.75, 5.25, 7.95, 8.6)), (sd, (1.0, 1.6))):
        for x in xs: P = [(v.X(100 * x) + .26 * math.cos(a), y + 3.3 + .19 * math.sin(a)) for a in np.linspace(0, 6.2832, 13)]; [D.beam(v.f.p(*a, .28), v.f.p(*b, .28), .05, .05, gd) for a, b in zip(P, P[1:])]
    q.gl(.25, 1.4, .05, 2.4, back="#4a5658", n=1, z=.12); q.b(1.7, 3.3, .3, 2.35, .1, .14, "#d9cf3a", skip="b"); [q.b(1.8, 3.2, 1.95 - .5 * k, 2.2 - .5 * k, .14, .15, "#b8323a", skip="b") for k in range(3)]
    for a, b in ((3.45, 4.85), (5.2, 6.6)): q.gl(a, b, .3, 2.35, back="#cfe0e6", n=1, z=.12, sash="white"); q.b(a + .1, b - .1, .75, 2.2, .14, .15, "#dfe9ee", skip="b"); q.b(a + .05, b - .05, .32, .72, .14, .15, "#b8cf3a", skip="b")
    q.gl(6.65, 8.6, .05, 2.35, back="#5a6a68", n=3, z=.12, sash="white"); q.b(L - .35, L, .0, 1.0, .1, .16, "#2f7a4a", skip="b"); sd.gl(.4, 1.7, .4, 2.3, back="#9fb8b4", n=1, z=.12, sash="white"); sd.gl(2.1, 3.9, .4, 2.3, back="#b8c8c0", n=2, z=.12, sash="white")
def b5(h):
    """샤론플라워·ROBES 가 있는 붉은 벽돌 2층"""
    y = yc(42) - .15; (q,), _ = up(h, XX(G1.B5), 7.15, ("#6e332c", "brick"), [X(42.5, -15.95)], y=y, par=.15, roof="#7a7268", capcol="#5a2c26", side=("#8a6a58", "brick")); L = q.L; s = lambda v: 46.2 - v
    [q.w(s(45.8) + 1.75 * k, s(45.8) + 1.75 * k + 1.7, 4.15, 5.65, n=2, fc="#b9bcb8", gl="#6f8288") for k in range(4)]; q.b(.0, L, 3.95, 4.12, .0, .12, "#a9a49c", skip="b")
    q.b(.0, .85, .0, 2.5, .0, .06, M("#5a4238", "rib"), skip="b"); [q.b(.15 + .22 * k, .33 + .22 * k, 2.65, 3.0, .0, .1, "#cfd1cc", skip="b") for k in range(3)]
    q.b(.95, 3.95, 2.45, 3.95, .0, .16, M("#6d737c", "plain"), skip="b"); q.b(1.65, 3.2, 2.95, 3.5, .16, .22, "#1f2620", skip="b"); q.lt(2.42, 3.22, 1.2, .42, "ROBES", "#1f2620", "#e6e2d2", z=.225); q.b(3.95, L, 2.45, 3.95, .0, .16, M("#e4e8ec", "plain"), skip="b"); q.b(4.7, 6.7, 2.55, 3.78, .16, .24, M("#3f7a3c", "turf"), skip="b"); q.b(4.95, 6.45, 2.68, 3.6, .24, .27, "#25282a", skip="b"); q.lt(5.7, 3.18, 1.35, .46, "샤론플라워", "#25282a", "#eef0ee", z=.275)
    q.b(.95, 1.2, .0, 2.45, .0, .1, "#e4e6e4", skip="b"); q.gl(1.25, 3.7, .05, 2.4, back="#5a5248", n=3, z=.04); q.b(3.75, 4.05, .0, 2.45, .0, .1, "#e4e6e4", skip="b"); q.gl(4.15, L - .2, .05, 2.3, back="#5a5a4c", n=3, z=.04); q.aw(3.95, L, 1.98, 2.4, 1.1, "#e0a49c", stripe="#ecd9d0")
    for x, r, k in ((4.6, .28, "shrub"), (5.3, .24, "shrub"), (6.0, .3, "shrub"), (6.9, .26, "shrub")): p = q.uv(x, .75); g = h.gy(*p); cone_(h.W.D, *p, g, .13, .17, .3, PL("#e6e2da"), n=9); bush_mark(h.W.D, p[0], g + .5, p[1], r, k, 1.0)
    [q.b(4.3, 5.5, .2 + .22 * k, .26 + .22 * k, .35 + .16 * k, .5 + .16 * k, "#eceae4", skip="") for k in range(3)]
def b6(h):
    """매머드커피: 짙은 세로 골판 2층"""
    y = yc(50) - .2; (q,), _ = up(h, XX(G1.B6), 7.3, ("#5f6569", "rib"), [X(50, -15.4)], y=y, par=.1, roof="#5f8fb4", capcol="#3a3e42", side=("#7a7e80", "rib")); L = q.L; s = lambda v: 53.7 - v
    q.w(s(50.9), s(47.5), 3.4, 4.9, n=3, fc="#26282a", gl="#4f5a5f"); q.b(s(50.6), s(47.5), 5.8, 6.2, .0, .16, "#e6e8e6", skip="b"); q.lt(s(49.05), 6.0, 2.9, .27, "MAMMOTH COFFEE EXPRESS", "#e6e8e6", "#26282a", z=.17); q.b(.0, L, 3.2, 3.3, .0, .06, "#4a4e52", skip="b"); q.b(.0, L, 2.55, 3.2, .0, .03, M("#4f5458", "rib"), skip="b"); q.b(s(51.6), s(50.4), 2.7, 3.12, .03, .1, "#e9ebe9", skip="b"); q.lt(s(51), 2.91, 1.0, .3, "MAMMOTH COFFEE", "#e9ebe9", "#26282a", z=.11)
    f = EF(46.5, -14.95); f.box(h.W.G, -.1, .1, y + 4.95, y + 7.25, -.38, .38, M("#e9ebe9", "plain"), skip=""); [h.W.sign(Fr(f.uv(o * .105, 0), np.array(E_) * (1 if o < 0 else -1), np.array(D_) * (1 if o < 0 else -1)), 0, y + 6.1, .01, .5, 2.0, "매머드커피", ("#e9ebe9", "#26282a"), vertical=True, bare=True) for o in (-1, 1)]
    q.aw(.1, 4.6, 2.12, 2.55, 1.25, "#c9a78a"); q.gl(.3, 2.4, .1, 2.2, back="#8a7a68", n=2, z=.04); q.gl(2.6, 4.2, .1, 2.2, back="#5a5048", n=2, z=.04); q.gl(4.5, 5.6, .8, 2.2, back="#b9a890", n=1, z=.04); q.gl(5.8, L - .5, .1, 2.2, back="#6a6a62", n=1, z=.04); q.b(L - .45, L, .0, 2.55, .0, .06, M("#4f5458", "rib"), skip="b"); q.b(4.4, 5.7, .1, .8, .0, .08, "#4a4e52", skip="b")
def b7(h):
    """35번길 모퉁이 2층: 은빛 네모판과 밤색 1층"""
    y = yc(56) - .25; (q, sd), _ = up(h, XX(G1.B7), 7.25, ("#b7c0c9", "panel"), [X(56.3, -15.65), X(60, -19.2)], y=y, par=.15, roof="#8a8d8f", capcol="#3a3e42", side=("#a9aeb2", "panel")); bn = M("#58443a", "panel"); rg = np.random.default_rng(2)
    for v in (q, sd):
        L = v.L; v.b(.0, L, 2.3, 3.3, .0, .16, bn, skip="b"); v.b(.0, L, .0, 2.3, .0, .05, M("#4a3a32", "panel"), skip="b"); v.b(.0, L, 7.0, 7.25, .0, .1, "#3a3e42", skip="b"); [v.b(k * 1.25, k * 1.25 + .025, 3.3, 7.0, .0, .012, "#7a848c", skip="b") for k in range(1, int(L / 1.25) + 1)]; [v.b(.0, L, w, w + .025, .0, .012, "#7a848c", skip="b") for w in (4.6, 5.8)]
        for _ in range(int(L * 12)): x, w = rg.uniform(.2, L - .2), rg.uniform(5.2, 6.9); v.b(x, x + .06, w, w + .06, .013, .016, "#5a646c", skip="b")
    q.b(1.0, 3.9, 3.55, 5.05, .0, .1, "#2a2c2e", skip="b"); q.w(1.15, 3.75, 3.65, 4.95, n=4, fc="#26282a", gl="#4a565c", z=.1); [(sd.b(a, a + 2.1, 3.55, 5.05, .0, .1, "#2a2c2e", skip="b"), sd.w(a + .12, a + 1.98, 3.65, 4.95, n=3, fc="#26282a", gl="#4a565c", z=.1)) for a in (.8, 3.9)]
    q.gl(.4, 1.5, .1, 2.2, back="#6a7070", n=1, z=.06); q.gl(1.9, 3.6, .1, 2.2, back="#8a9292", n=2, z=.06, sash="white"); q.gl(3.9, q.L - .2, .1, 2.2, back="#5a6464", n=1, z=.06); sd.gl(.6, 1.8, .3, 2.2, back="#7a8484", n=1, z=.06); sd.gl(2.4, 4.6, .3, 2.2, back="#8a9494", n=2, z=.06); sd.gl(5.0, 6.6, .3, 2.2, back="#7a8484", n=2, z=.06); [sd.b(2.2 - .25 * k, 4.8 + .25 * k, .0, .3 - .14 * k, .05, .4 + .3 * k, M("#8a8680", "stone"), skip="b") for k in range(2)]
def b8(h):
    """옅은 돌판 4층(1층 미용실)"""
    y = yc(74) - .3; (q, sn, ss), _ = up(h, XX(G1.B8), 13.6, ("#cbcccb", "panel"), [X(74, -16.35), X(70.3, -21), X(81, -19)], y=y, par=.4, roof="#6f7274", capcol="#d6d7d4", side=("#c6c6c2", "stucco")); L = q.L; bg = M("#c9bfb2", "panel")
    for v, n in ((q, 5), (sn, 4), (ss, 3)):
        W_ = v.L; w = W_ / n
        for k in range(n):
            for lo, hi in ((4.1, 6.5), (7.5, 9.75), (11.0, 12.7)): a = w * k + w * .24; b = w * k + w * .78; v.b(a - .09, b + .09, lo - .09, hi + .09, .0, .05, "#e2e3e0", skip="b"); v.w(a, b, lo, hi, n=1, fc="#8f9a9c", gl="#4f8a90", z=.05); v.b(a + .05, b - .05, lo + .03, lo + .5, .1, .12, "#3a5a60", skip="b")
        v.b(.0, W_, 2.55, 3.75, .0, .14, bg, skip="b"); v.b(.0, W_, 3.75, 3.92, .0, .2, "#d9d6cd", skip="b"); v.b(.0, W_, .0, 2.55, .0, .06, bg, skip="b")
    q.lt(5.4, 10.35, 5.2, .82, "치과의원", "#cbcccb", "#26345a", z=.06); f = q; f.b(7.0, 9.6, 2.75, 3.5, .14, .26, "#e6e8e6", skip="b"); f.lt(8.35, 3.12, 2.0, .46, "송욱헤어", "#e6e8e6", "#4a5a6a", z=.27); sn.b(1.0, 3.2, 2.75, 3.5, .14, .26, "#e6e8e6", skip="b"); sn.lt(2.1, 3.12, 1.7, .46, "송욱헤어", "#e6e8e6", "#4a5a6a", z=.27); disc(h.W.D, f.f, f.X(1050), y + 3.12, .4, .16, PL("#e6e8e6"), 16)
    q.b(.1, 3.4, 2.65, 3.6, .14, .3, "#2a4a86", skip="b"); q.lt(1.75, 3.12, 2.9, .5, "시온갈빗대곰탕", "#2a4a86", "#e9e2c8", z=.31) if False else None
    for a, b, bk in ((.4, 3.2, "#8a8a80"), (3.8, 6.2, "#6a6e6a"), (6.8, 8.6, "#5a6060"), (8.9, 10.7, "#a9a494")): q.gl(a, b, .15, 2.4, back=bk, n=2, z=.08)
    [q.b(8.95, 10.65, .9 + .11 * k, .94 + .11 * k, .1, .12, "#c9c0a8", skip="b") for k in range(12)]; sn.gl(.6, 3.2, .2, 2.4, back="#8a8f88", n=2, z=.08); sn.acu(4.4, .1); sn.acu(4.4, .9); sn.b(5.4, 6.6, .05, 2.3, .06, .1, "#5a5e60", skip="b")
    v = sn; v.b(-.04, .42, 6.0, 13.2, .05, .2, M("#5a5444", "plain"), skip="b"); v.lt(.19, 8.6, .4, 3.6, "치과의원", "#5a5444", "#d9b84a", z=.21, vertical=True)
def arch(h):
    """'개항누리길 상점가' 문기둥: 35번길 어귀 북쪽에 서서 찻길 쪽으로 굽어 뻗어요"""
    G, D = h.W.G, h.W.D; s, t = 59.6, -10.75; g = h.gy(*X(s, t)); f = Fr(X(s, t), np.array(E_), np.array(D_)) if True else None; nv, lb = M("#24324f", "plain"), M("#5f83ad", "plain"); R = 1.0; w = .52
    f.box(G, -.62, .5, g - .1, g + .5, -.36, .36, nv, skip="d"); f.box(D, -.7, .58, g + .1, g + .22, -.44, .44, PL("#26282a"), skip="")
    P = [(-.45, .4), (-.45, 4.6)] + [(-.45 + R * (1 - math.cos(a)), 4.6 + R * math.sin(a)) for a in np.linspace(.25, 1.35, 5)] + [(.75, 5.62), (4.7, 6.05)]; Q = [(.35, .4), (.3, 4.35)] + [(.3 + .45 * (1 - math.cos(a)), 4.35 + .45 * math.sin(a)) for a in np.linspace(.25, 1.35, 5)] + [(.95, 4.85), (4.7, 5.2)]
    for z, o in ((-.26, -1), (.26, 1)):
        for (a, b), (c, d) in zip(zip(P, P[1:]), zip(Q, Q[1:])): q = [(a[0], g + a[1], z), (b[0], g + b[1], z), (d[0], g + d[1], z), (c[0], g + c[1], z)]; [f.quad(G, r, nv) for r in (q, q[::-1])]
    for L_ in (P, Q):
        for a, b in zip(L_, L_[1:]): q = [(a[0], g + a[1], -.26), (b[0], g + b[1], -.26), (b[0], g + b[1], .26), (a[0], g + a[1], .26)]; [f.quad(G, r, lb if L_ is P else nv) for r in (q, q[::-1])]
    f.box(G, 4.7, 4.76, g + 5.2, g + 6.05, -.26, .26, nv, skip=""); [f.box(D, .0 + .09 * k, .035 + .09 * k, g + .6, g + 4.3, .262, .275, PL("#8fa8c8"), skip="b") for k in range(3)]
    for o in (1, -1): v = Fr(f.uv(2.75, .265 * o), np.array(E_) * o, np.array(D_) * o); h.W.sign(v, 0, g + 5.55, .012, 3.5, .5, "개항누리길 상점가", ("#24324f", "#eef1f4"), bare=True)
    f.box(D, -.35, .3, g + .7, g + 2.3, .265, .285, PL("#3a4a8a"), skip="b"); h.W.fences.append([*X(s, t), .6, round(g - .4, 2), round(g + 4, 2)])
def street(h):
    """서쪽 보도의 물건"""
    W, G, D = h.W, h.W.G, h.W.D; K = lambda s, t: I(*X(s, t))
    M1.under(h, (K(54.0, -10.05), K(46.9, -9.95)), 3.1, "신포지하도상가", -1, False); M1.under(h, (K(80.6, -10.65), K(72.0, -10.55)), 3.0, "신포지하도상가", 1, False); arch(h)
    for s in (-6.3, 1.8, 9.8): x, z = X(s, -10.35); h.tree(x, z, 9.4, "ginkgo"); g = h.gy(x, z); W.fences.append([round(x, 2), round(z, 2), .32, round(g - .3, 2), round(g + 3, 2)])
    for s, t, w, d, hh, c in ((41.1, -11.2, 1.5, 1.3, 1.85, "#c9c8c2"), (39.2, -11.0, 1.7, 1.2, 1.15, "#c3cdd4"), (37.4, -10.9, 2.0, 1.2, 1.3, "#b9ccd8"), (56.4, -11.2, 1.2, 1.1, 1.45, "#e2e3df"), (69.9, -11.4, 2.2, 1.1, 1.2, "#c3c8c6"), (44.6, -10.6, .55, .4, 1.5, "#c9ccca")): cab(h, s, t, w, d, hh, c, front=1)
    bikerail(h, [(36.4, -10.0), (45.4, -10.05)])
    for s in (34.0, 35.4): x, z = X(s, -10.35); g = h.gy(x, z); f = EF(s, -10.35); f.box(G, -.55, .55, g - .05, g + .5, -.5, .5, M("#8f9294", "plain"), skip="d"); bush_mark(D, x, g + 1.05, z, .72, "juniper", 1.15); W.fences.append([round(x, 2), round(z, 2), .7, round(g - .3, 2), round(g + 1.6, 2)])
    # 39번 안내판, 어린이보호구역 문자판, 우현로35번길·제물량로 안내판
    f = Fr(X(27.4, -10.1), np.array(E_) * -1, np.array(D_)); g = h.gy(*f.o); f.box(G, -.52, .52, g - .05, g + 2.2, -.1, .1, M("#2a3050", "plain"), skip=""); [(v.box(D, -.44, .44, g + .5, g + 1.85, .1, .112, PL("#4a5a94"), skip="b"), v.box(D, -.38, .38, g + .75, g + 1.7, .112, .117, PL("#c3cbe0"), skip="b"), W.sign(v, .28, g + 2.02, .115, .3, .24, "39", ("#2a3050", "#eef0f4"), bare=True), W.sign(v, -.16, g + 2.04, .115, .5, .18, "우현로", ("#2a3050", "#eef0f4"), bare=True)) for v in (f, Fr(f.o, -f.t, -f.n))]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.55, 0), *f.uv(.55, 0))), round(g - .4, 2), round(g + 2.3, 2)])
    def gantry(s, t, H, reach, c="#a9b0b2"):
        q = X(s, t); g = h.gy(*q); cone_(G, *q, g - .1, .17, .13, H + .1, M(c, "plain"), n=12); cone_(D, *q, g, .28, .28, .06, PL(c), n=12); [D.beam(V(q[0], g + v, q[1]), V(*_v(X(s, t + reach), g + v)), .09, .09, PL(c)) for v in (H - .4, H - 1.5)]; W.fences.append([round(q[0], 2), round(q[1], 2), .3, round(g - .3, 2), round(g + 3, 2)]); return g
    g = gantry(28.6, -10.3, 7.8, 4.3); f = Fr(X(28.5, -7.6), np.array(E_) * -1, np.array(D_) * -1); f = f if f.t[0] * f.n[1] - f.t[1] * f.n[0] > 0 else Fr(f.o, -f.t, f.n); f.box(G, -1.6, 1.6, g + 5.6, g + 7.75, .0, .08, M("#e9a92c", "plain"), skip=""); f.box(D, -1.55, 1.55, g + 7.0, g + 7.7, .08, .095, PL("#2a2620"), skip="b"); W.sign(f, 0, g + 7.35, .1, 2.8, .52, "어린이보호구역", ("#2a2620", "#f0c23a"), bare=True); W.sign(f, .5, g + 6.3, .085, 1.9, .6, "여기부터", ("#e9a92c", "#1f2124"), bare=True); D.tri(f.p(-1.4, g + 5.85, .085), f.p(-.6, g + 5.85, .085), f.p(-1.0, g + 6.65, .085), PL("#2450a0"))
    g = gantry(69.0, -11.6, 6.9, 6.0, "#b3b8ae"); f = Fr(X(69.1, -7.2), np.array(E_), np.array(D_)); f = f if f.t[0] * f.n[1] - f.t[1] * f.n[0] > 0 else Fr(f.o, -f.t, f.n); f.box(G, -1.75, 1.75, g + 4.85, g + 6.65, .06, .14, M("#2450a8", "plain"), skip=""); f.box(D, -1.7, 1.7, g + 6.12, g + 6.6, .14, .15, PL("#2f7a5a"), skip="b"); [W.sign(f, u, g + 6.36, .155, 1.0, .3, t_, ("#2f7a5a", "#eef2ee"), bare=True) for u, t_ in ((-1.1, "중구청"), (0, "동인천역"), (1.12, "인천IC"))]; W.sign(f, 0, g + 5.68, .145, 1.6, .5, "제물량로", ("#2450a8", "#eef2f6"), bare=True); W.sign(f, 0, g + 5.18, .145, 1.9, .3, "Jemullyang-ro", ("#2450a8", "#eef2f6"), bare=True); f.box(G, -1.75, 1.75, g + 4.85, g + 6.65, .05, .06, PL("#9aa0a2"), skip="")
    f2 = Fr(X(69.05, -10.9), f.t, f.n); [(v.box(D, -.8, .8, g + 4.0, g + 4.5, .0, .03, PL("#26479a"), skip=""), W.sign(v, 0, g + 4.27, .035, 1.4, .3, "우현로35번길", ("#26479a", "#eef2f6"), bare=True)) for v in (f2, Fr(f2.o, -f2.t, -f2.n))]
    sinpo(h, 15.7, -10.5, 1); sinpo(h, 55.6, -10.7, 1); q = X(14.3, -10.7); y = spole(h, *q, 4.4, "#3a3634", .05); [(v.box(D, -.75, .75, y + 3.1, y + 4.2, .0, .05, PL("#4a342a"), skip=""), [W.sign(v, .05, y + 3.92 - .32 * k, .055, 1.2, .25, t_, ("#4a342a", "#efe6d6"), bare=True) for k, t_ in enumerate(("인천근대박물관", "", "")) if t_]) for v in (EF(14.3, -10.65),)]; f = EF(14.3, -10.65); f.box(D, -.5, .5, y + 2.5, y + 2.95, .0, .04, PL("#2450a0"), skip=""); D.beam(f.p(-.35, y + 2.75, .05), f.p(.25, y + 2.75, .05), .1, .01, PL("#eef2f6")); D.tri(f.p(.2, y + 2.62, .052), f.p(.42, y + 2.75, .052), f.p(.2, y + 2.88, .052), PL("#eef2f6"))
    q = X(43.2, -10.6); y = spole(h, *q, 3.1, "#c9ccca", .04); [(disc(D, v, 0, y + 2.75, .42, .03, PL("#b8262e"), 20), disc(D, v, 0, y + 2.75, .33, .036, PL("#f0f1ef"), 20), D.beam(v.p(-.02, y + 2.58, .042), v.p(-.02, y + 2.86, .042), .07, .01, PL("#1f2124")), D.beam(v.p(-.02, y + 2.86, .042), v.p(.17, y + 2.86, .042), .07, .01, PL("#1f2124")), D.beam(v.p(-.24, y + 2.99, .046), v.p(.24, y + 2.51, .046), .06, .01, PL("#b8262e"))) for v in (EF(43.2, -10.55),)]
    for s, t in ((23.4, -17.6), (25.2, -21.6)): x, z = X(s, t); g = h.gy(x, z); cone_(G, x, z, g - .05, .13, .06, 3.7, PL("#1f2124"), n=9); cone_(D, x, z, g + 3.65, .16, .22, .42, PL("#f0ead2"), n=9); cone_(D, x, z, g + 4.07, .26, .03, .2, PL("#1f2124"), n=9); W.lampglow.append([round(x, 2), round(g + 3.9, 2), round(z, 2)]) if hasattr(W, "lampglow") else None; W.fences.append([round(x, 2), round(z, 2), .15, round(g - .3, 2), round(g + 3, 2)])
    from dapdong_hill2 import cone_o_
    [cone_o_(h, *X(s, t), c) for s, t, c in ((20.9, -13.0, "#e0a22c"), (22.4, -15.4, "#c8482e"), (28.3, -15.3, "#c8482e"))]
    u = np.array(X(30.6, -22)) - np.array(X(27.6, -15.8)); a = -math.atan2(u[1], u[0]); h.car(*X(27.0, -17.6), a, "sedan", "#d9dbd9"); h.car(*X(29.9, -24.0), a + math.pi, "sedan", "#2c3136"); u = np.array(X(72, -25)) - np.array(X(68.6, -17)); a = -math.atan2(u[1], u[0]); h.car(*X(68.7, -20.0), a, "sedan", "#dfe2e4"); h.car(*X(62.4, -18.6), a + math.pi, "suv" if False else "sedan", "#e6e8e8")
    for (a, ta), (b, tb) in (((-9.5, -12.6), (14, -12.6)), ((31, -13.4), (43, -13.3)), ((82, -12.6), (69.5, -14.2))): p, q = np.array(X(a, ta)), np.array(X(b, tb)); W.lines.append([round(p[0], 2), round(p[1], 2), round(math.atan2(-(q[1] - p[1]), q[0] - p[0]), 3), round(math.dist(p, q), 1)])
def houses(h): b1(h); b2(h); b3(h); b4(h); b5(h); b6(h); b7(h); b8(h)
