"""답동성당 언덕의 집들(dapdong_hill1 이 불러 써요): 성당 사무실, 답동문화관·박문유치원, 흰 창고, 역사박물관, 교구청(사회사목센터), 바오로관의 광장 쪽 앞면, 성당 남쪽 덧집.
앞면은 2023~2025년 사진을 보고 창의 수와 자리를 맞췄어요. 어림한 것: 층 높이, 뒤쪽 벽, 옥상."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, body
from baedari_x1 import disc
from baedari_s1h import side_, slab, flat, A, T
from baedari_s2h import B, up
import dapdong_hill1_geo as G1
from dapdong_hill1 import fr2, archp, archr, unit, BR, GRN, w
def free(): import dapdong_hill2_geo as G2; return [G2.ZONE]
CRM = "#e6cfa0"
ST = ("#e6d2c2", "stucco")
def Q_(h, f, L, y): q = B(h, f, L); q.y0 = y; return q
def arcw(q, s, y, wd, hh, fc="#2f4a42", gl="#7f9a9c", brow=CRM, z=.0, bar=1, ears=.1, t=.16, sill=None):
    """무지개 창: 눈썹돌, 유리, 창살"""
    f, X, D = q.f, q.X(s * 100), q.D; archp(D, f, X, q.y0 + y, wd, hh, z + .015, M(gl, "plain")); archr(D, f, X, q.y0 + y, wd - .1, hh - .05, .06, z, z + .05, PL(fc)); r = wd / 2
    brow and archr(D, f, X, q.y0 + y, wd, hh, t, z, z + .09, M(brow, "stucco"), legs=False); brow and ears and [f.box(D, *sorted((X + sg * r, X + sg * (r + t + ears))), q.y0 + y + hh - r - .16, q.y0 + y + hh - r + .02, z, z + .09, M(brow, "stucco"), skip="b") for sg in (-1, 1)]
    for k in range(1, bar + 1): x = X - r + wd * k / (bar + 1); f.box(D, x - .025, x + .025, q.y0 + y, q.y0 + y + hh - .08, z, z + .045, PL(fc), skip="b")
    f.box(D, X - r, X + r, q.y0 + y + hh - r - .03, q.y0 + y + hh - r + .03, z, z + .045, PL(fc), skip="b"); f.box(D, X - r, X + r, q.y0 + y - .02, q.y0 + y + .05, z, z + .05, PL(fc), skip="b"); sill and f.box(D, X - r - .1, X + r + .1, q.y0 + y - .14, q.y0 + y - .01, z, z + .14, M(sill, "stone"), skip="b")
def office(h):
    """성당 사무실: 붉은벽돌 한 층, 흰 무지개 창 둘, 붉은 골판 처마, 납작한 차양과 파란 간판"""
    p = G1.OFF; y = -2.02; (S_, W_, E_), _ = up(h, p, 3.5, ("#9c5a44", "brick"), [(-25.6, -36.0), (-31.2, -42), (-20.0, -42)], y=y, par=.35, roof="#d8dad6", capcol="#8a4030"); q = S_; L = q.L; G, D = h.W.G, h.W.D; rd = M("#a8322c", "rib")
    f = q.f; f.quad(G, [(-L / 2 - .3, y + 2.75, .95), (L / 2 + .3, y + 2.75, .95), (L / 2 + .3, y + 3.75, -.5), (-L / 2 - .3, y + 3.75, -.5)], rd); f.quad(G, [(L / 2 + .3, y + 2.7, .95), (-L / 2 - .3, y + 2.7, .95), (-L / 2 - .3, y + 2.7, 0), (L / 2 + .3, y + 2.7, 0)], M("#e4e2da", "plain")); f.box(D, -L / 2 - .3, L / 2 + .3, y + 2.66, y + 2.78, .93, 1.0, PL("#7a241f"), skip=""); [f.quad(G, e, rd) for e in ([(-L / 2 - .3, y + 2.7, 0), (-L / 2 - .3, y + 2.75, .95), (-L / 2 - .3, y + 3.75, -.5)] + [(-L / 2 - .3, y + 2.7, -.5)], [(L / 2 + .3, y + 2.75, .95), (L / 2 + .3, y + 2.7, 0), (L / 2 + .3, y + 2.7, -.5), (L / 2 + .3, y + 3.75, -.5)])]
    for s in (1.9, 9.0): arcw(q, s, .85, 1.7, 1.55, fc="#eceae4", gl="#8fa6a8", brow="#eeece6", bar=1, ears=.0, t=.17); q.b(s - 1.05, s + 1.05, .7, .84, .0, .12, "#eeece6", skip="b")
    q.b(3.5, 6.0, .0, 2.25, .0, .06, "#d9d6cc", skip="b"); q.gl(3.7, 4.75, .05, 2.1, back="#4a5450", sash="silver", z=.07); q.gl(4.8, 5.85, .05, 2.1, back="#4a5450", sash="silver", z=.07); q.b(3.2, 6.3, 2.3, 2.42, .0, 1.45, "#e6e4dc", skip=""); q.b(3.75, 5.75, 2.44, 3.02, 1.3, 1.44, "#2f6fb4", skip=""); q.let(4.75, 2.73, 1.75, .42, "성당 사무실", "#2f6fb4", "#ffffff", z=1.455); [q.b(a, a + .08, .0, 2.3, 1.3, 1.38, "#d9d6cc", skip="d") for a in (3.3, 6.12)]; q.b(3.3, 6.2, -.05, .03, .0, 1.5, "#b7b3a8", skip="d")
    from dapdong_hill1b import statue
    x, z = q.uv(7.6, 1.1); statue(h, x, z, h.gy(x, z) - .1, (0, 1), 1.45); X, Zc = -25.6, -42.0; f = Fr((X, Zc), np.array([1., 0]), np.array([0, 1.])); c = M("#a24a3a", "brick"); f.box(G, -.65, .65, y + 3.5, y + 6.0, -.65, .65, c, skip="d"); [f.box(D, -.45 + .3 * k, -.27 + .3 * k, y + 4.9, y + 5.7, .65, .66, PL("#5a231c"), skip="b") for k in range(4)]; f.box(G, -.75, .75, y + 6.0, y + 6.12, -.75, .75, M("#8a4030", "stone"), skip="")
    [v.w(s, s + 1.3, 1.0, 2.2, n=2, fc="#eceae4", gl="#7f989c") for v in (E_, W_) for s in (2.0, 5.4, 8.8)]
def kinder(h):
    """답동문화관(위)과 박문유치원(아래): 붉은벽돌 세 층, 쌍무지개 창, 노란 들머리, 흰 격자 울타리와 벽돌 화단"""
    p = G1.KG; y = -2.15; G, D = h.W.G, h.W.D; bk = ("#9a4a36", "brick"); (q, n_, e_), _ = up(h, p, 10.6, bk, [(11.7, -44.5), (13.3, -56.8), (26.3, -48.7)], y=y, par=.0, roof="#3f97dd", capcol="#7a3a2c", skirt=True, side=ST); L = q.L
    # 파란 지붕: 긴 쪽으로 낮은 마루
    a, b, c, d = [np.array(v) for v in (p[3], p[2], p[1], p[0])]; e = .35; mw, me = (a + d) / 2, (b + c) / 2; yb, yt = y + 10.6, y + 11.75; bl, bl2 = M("#3f97dd", "rib"), M("#358ad0", "rib"); u = unit(b - a); v = unit(d - a); A_, B_, C_, D_ = a - v * e - u * e, b - v * e + u * e, c + v * e + u * e, d + v * e - u * e; MW, ME = mw - u * e, me + u * e; V3 = lambda q_, yy: V(q_[0], yy, q_[1]); G.quad(V3(A_, yb), V3(B_, yb), V3(ME, yt), V3(MW, yt), bl); G.quad(V3(C_, yb), V3(D_, yb), V3(MW, yt), V3(ME, yt), bl2); G.tri(V3(D_, yb), V3(A_, yb), V3(MW, yt), M(*bk)); G.tri(V3(B_, yb), V3(C_, yb), V3(ME, yt), M("#e2d3c0", "stucco"))
    for v_ in (q, n_): v_.b(-.3, v_.L + .3, 10.35, 10.68, .0, .4, M("#8a4a38", "stucco"), skip="")
    n = 6; sp = L / n; C0 = [sp * (k + .43) for k in range(n)]
    for k, s in enumerate(C0):
        [arcw(q, s + o, 7.25, .74, 1.75, fc="#2f5a4a", gl="#4f6f6a", brow=CRM, bar=0, ears=.2, t=.17) for o in (-.72, .72)]; [q.b(s + o - .33, s + o + .33, 7.27, 7.75, .03, .05, "#e6e8e4", skip="b") for o in (-.72, .72)]
        q.w(s - 1.0, s + 1.0, 4.15, 5.5, n=4, fc="#eceae2", gl="#8a9a94", sill="#d9d4c4"); [q.b(s + o - .2, s + o + .2, 4.25, 5.4, .03, .05, "#3f8a68", skip="b") for o in (-.74, .74)]; k != 1 and q.w(s - 1.0, s + 1.0, 1.35, 2.75, n=3, fc="#3a3c3a", gl="#33423f")
        # 벽돌로 돋운 마름모
        f = q.f; X = q.X(s * 100); [D.beam(f.p(X + a0, y + b0, .02), f.p(X + a1, y + b1, .02), .05, .05, M("#86402f", "brick")) for (a0, b0), (a1, b1) in (((-.8, 6.3), (0, 6.75)), ((0, 6.75), (.8, 6.3)), ((.8, 6.3), (0, 5.85)), ((0, 5.85), (-.8, 6.3)))]
    x0 = C0[1]; [q.let(x0 + .25 + 1.62 * k, 9.72, 1.0, 1.0, c_, "#9a4a36", "#d9dcdd", z=.07) for k, c_ in enumerate("답동문화관")]; [q.b(s, s + .11, .0, 10.4, .0, .12, "#4a3a30", skip="b") for s in (C0[2] - .3 + sp / 2, C0[4] + sp / 2)]
    # 노란 들머리
    ex = 8.2; yl, wh = M("#e8b62e", "plain"), M("#efeee8", "plain"); f = q.f; X = q.X(ex * 100); P_ = lambda a, yy, z: f.p(X + a, y + yy, z); dz = 2.6
    for s in (-1, 1): f.box(G, X + s * 1.75 - .12, X + s * 1.75 + .12, y, y + 2.6, .0, dz - .4, yl, skip="d"); f.box(D, X + s * 1.6 - .09, X + s * 1.6 + .09, y, y + 2.6, dz - .15, dz + .03, yl, skip="d"); [disc(D, Fr(f.uv(X + s * 1.62, .35 + .62 * k), f.n * s, f.t * -s), 0, y + (.9 if k % 2 else 1.7), .12, .02, PL("#f4f2ea"), 8) for k in range(3)]
    f.box(G, X - 1.95, X + 1.95, y + 2.5, y + 3.0, .0, dz, wh, skip=""); f.box(G, X - 1.95, X + 1.95, y + 3.0, y + 4.1, .0, dz - .5, wh, skip="d"); t = [P_(-1.9, 3.0, dz), P_(1.9, 3.0, dz), P_(0, 3.75, dz)]; D.tri(*t, yl); [D.beam(P_(s * 1.95, 3.0, dz - .02), P_(0, 3.8, dz - .02), .12, .1, wh) for s in (-1, 1)]; [G.quad(*(r if s < 0 else r[::-1]), wh) for s in (-1, 1) for r in [[P_(s * 1.95, 3.0, dz), P_(0, 3.8, dz), P_(0, 3.8, dz - .6), P_(s * 1.95, 3.0, dz - .6)]]]
    cs = ("#2f6fb4", "#3a8a5a", "#e0782a", "#c23f8a", "#2f8ad0"); [q.let(ex - .85 + .47 * k, 2.75, .52, .5, c_, "#efeee8", cs[k], z=dz + .015) for k, c_ in enumerate("박문유치원")]; disc(D, Fr(f.uv(X - 1.45, dz), f.t, f.n), 0, y + 2.76, .19, .015, PL("#6a9a86"), 14)
    q.gl(ex - 1.45, ex - .02, .08, 2.45, back="#23302c", sash="silver", z=.25); q.gl(ex + .02, ex + 1.45, .08, 2.45, back="#23302c", sash="silver", z=.25); q.b(ex - 1.4, ex + 1.4, .1, .45, .3, .31, "#5a9a44", skip="b"); f.box(D, X - 2.6, X + 2.6, y - .02, y + .03, .1, 3.6, PL("#3f4a46"), skip="d")
    lat = PL("#eceae4"); z = 1.35
    for a, b_ in ((.3, ex - 2.1), (ex + 2.7, L - 3.4)):
        A0, B0 = q.X(a * 100), q.X(b_ * 100); [f.box(D, A0, B0, y + v, y + v + .06, z, z + .04, lat, skip="") for v in (.4, 1.1, 1.85)]; m = int((B0 - A0) / .2)
        for k in range(m): u0 = A0 + (B0 - A0) * k / m; u1 = min(u0 + .75, B0); D.beam(f.p(u0, y + .43, z + .01), f.p(u1, y + 1.88, z + .01), .03, .012, lat); D.beam(f.p(u1, y + .43, z + .03), f.p(u0, y + 1.88, z + .03), .03, .012, lat)
        [f.box(D, u - .04, u + .04, y, y + 1.95, z - .03, z + .05, lat, skip="d") for u in np.linspace(A0, B0, max(2, int((B0 - A0) / 1.9) + 1))]; f.box(G, A0, B0, y - .2, y + .42, z + .75, z + .9, M("#9a4a36", "brick"), skip="d"); f.box(G, A0, B0, y - .1, y + .36, z + .06, z + .75, M("#5a4632", "stucco"), skip="d"); f.box(D, A0 - .02, B0 + .02, y + .42, y + .48, z + .72, z + .94, M("#8a4030", "brick"), skip=""); rg = np.random.default_rng(int(a * 7) + 3)
        for u in np.arange(A0 + .3, B0 - .2, .55): bush_mark(D, *(lambda c: (c[0], y + .5, c[1]))(f.uv(u, z + .42)), rg.uniform(.18, .34), ("azalea", "shrub", "bed")[int(rg.integers(3))], 1.0)
        for u, c_ in zip(np.arange(A0 + .8, B0 - .4, 1.25), ("#58a6d8", "#e39a3a", "#e0c43a", "#d85a8a", "#5ab06a", "#e8782f", "#4a8ad0") * 3): disc(D, Fr(f.uv(u, z + .06), f.t, f.n), 0, y + 1.25 + .3 * math.sin(u * 3), .17, .0, PL(c_), 8)
        fence_(h, f.uv(A0, z + .9), f.uv(B0, z + .9), y - .4, y + 2.2)
    q.b(ex + 1.98, ex + 2.62, .0, 1.6, 1.3, 1.7, "#e9ebea", skip=""); q.b(ex + 2.02, ex + 2.58, .8, 1.1, 1.7, 1.71, "#b9bfc2", skip="b"); q.b(1.0, 1.7, .5, 1.9, 1.5, 1.56, "#26282a", skip="") if 0 else None
    # 동쪽 끝(놀이터 쪽): 살구빛 막바름, 흰 창 두 줄, 유리 차양
    e_.b(.0, e_.L, -4.2, 10.4, .0, .05, M("#e6d2c2", "stucco"), skip="b"); [e_.w(e_.L - s - 1.15, e_.L - s, v, v + 1.0, n=2, fc="#eef0ee", gl="#8a9a9a", z=.06) for s in (4.9, 5.9) for v in ((4.2,) if s < 5 else (7.3,))]; [e_.b(s, s + .09, -3.0, 10.3, .05, .14, "#d3c6ba", skip="b") for s in (.5, 5.6, 10.6)]
    q.b(L - 3.2, L + .2, 2.5, 2.62, .0, 1.9, "#8fa9a6", skip=""); q.gl(L - 2.7, L - .6, .05, 2.3, back="#33423f", sash="silver", z=.05); [q.b(L - a, L - a + .08, .0, 2.5, 1.75, 1.83, "#9a9fa1", skip="d") for a in (3.1, .1)]
    kback(h, n_)
    kwing(h); return q
def kback(h, n_):
    """유치원 북쪽(길 쪽) 벽: 연한 살구빛 막바름 다섯 층. s 는 서쪽 끝에서 잰 거리(거리사진 세 곳), y 는 장면 높이"""
    L = n_.L; D = h.W.D; Y0 = n_.y0; st = M("#dcccc1", "stucco"); R = lambda a, b: (L - b, L - a); Y = lambda v: v - Y0; f = n_.f; iv = PL("#e9e7e1"); ax = lambda s: n_.X((L - s) * 100)
    n_.b(.0, L, Y(-10.8), 10.35, .0, .05, st, skip="b"); n_.b(*R(.0, 3.35), Y(-10.8), 10.3, .05, .09, M("#d2b8a8", "stucco"), skip="b"); [n_.b(*R(s, s + w_), Y(-8.6 if s > 16 else -6.2), 10.3, .05, .05 + d, c, skip="b") for s, w_, d, c in ((3.4, .1, .14, "#e2ded8"), (3.65, .1, .14, "#d8c4b8"), (6.45, .09, .1, "#d8d4ce"), (9.3, .1, .1, "#d8d4ce"), (12.1, .1, .1, "#d8d4ce"), (15.6, .1, .12, "#e2ded8"), (16.3, .11, .12, "#e2ded8"), (21.6, .55, .05, "#d6c6bb"), (21.3, .1, .1, "#d8d4ce"), (22.6, .1, .1, "#d8d4ce"), (26.95, .11, .12, "#e2ded8"), (27.6, .11, .12, "#e2ded8"))]
    def bars(a, b, y0, y1): n_.w(*R(a, b), Y(y0), Y(y1), n=4 if b - a > 2.2 else 2, fc="#dfe2e0", gl="#3a4648", z=.05); grille(h, f, ax((a + b) / 2), y0 - .06, b - a + .14, y1 - y0 + .12, "#8f9493", z=.2, pitch=.17)
    def rail(a, b, y0, y1):                                                    # 아래에 흰 살난간을 단 창
        n_.w(*R(a, b), Y(y0), Y(y1), n=4 if b - a > 2.2 else 2, fc="#eceeec", gl="#3f7a86", z=.05); x0, x1 = ax(b + .06), ax(a - .06); [f.box(D, x0, x1, y0 + v, y0 + v + .05, .2, .25, iv, skip="") for v in (-.1, .42)]; [f.box(D, u - .035, u + .035, y0 - .06, y0 + .58, .2, .24, iv, skip="d") for u in np.linspace(x0 + .05, x1 - .05, max(4, int((x1 - x0) / .19)))]
    for a, b in ((17.2, 19.95), (23.4, 26.35)): bars(a, b, -7.55, -6.35); [rail(a, b, v, v + 1.5) for v in (-4.6, -1.45, 1.7)]; n_.w(*R(a, b), Y(4.85), Y(6.35), n=4, fc="#eceeec", gl="#5f8a94", z=.05)
    for a, b in ((7.1, 8.45), (4.45, 5.85)): [rail(a, b, v, v + 1.5) for v in (-4.6, -1.45, 1.7)]; n_.w(*R(a, b), Y(4.85), Y(6.35), n=2, fc="#eceeec", gl="#5f8a94", z=.05)
    bars(13.3, 14.8, -4.55, -3.2); [n_.w(*R(13.3, 14.8), Y(v), Y(v + 1.45), n=2, fc="#eceeec", gl="#5f8a94", z=.05) for v in (-1.5, 1.65, 4.8)]; [n_.w(*R(10.4, 11.5), Y(v), Y(v + .95), n=2, fc="#c9cdca", gl="#5a6a68", z=.05) for v in (-5.32, -2.2, .95, 4.1)]; [n_.w(*R(1.2, 2.5), Y(v), Y(v + 1.15), n=2, fc="#1f2224", gl="#4a5458", z=.09, bar=.09) for v in (-8.55, -5.75, -2.6, .55, 3.7)]
    # 들머리: 노란 간판, 분홍(동쪽)·파랑(서쪽) 기둥, 유리문
    n_.b(*R(12.35, 16.05), Y(-6.25), Y(-5.45), .0, .3, "#e8b21e", skip=""); n_.let(L - 14.05, Y(-5.8), 2.4, .5, "박문유치원", "#e8b21e", "#2a5f3a", z=.31); [disc(D, f, ax(15.55), -5.83, r, .31 + .008 * i, PL(c), 18) for i, (r, c) in enumerate(((.3, "#2f7a4c"), (.21, "#f2efe4")))]; n_.b(*R(12.75, 13.15), Y(-6.05), Y(-5.6), .3, .32, "#4f86c4", skip="b")
    n_.b(*R(15.45, 16.05), Y(-9.2), Y(-6.25), .0, .28, "#df8fc0", skip=""); n_.b(*R(12.35, 12.95), Y(-9.2), Y(-6.25), .0, .28, "#8fbfe0", skip=""); [disc(D, f, ax(s), y, .11, .285, PL(c), 6) for s, y, c in ((15.6, -7.0, "#8fd0c4"), (15.85, -7.7, "#c98fd0"), (12.55, -6.8, "#f0f2ee"), (12.75, -7.4, "#f0d25a"), (12.6, -8.0, "#f0f2ee"))]
    n_.gl(*R(13.05, 15.35), Y(-8.62), Y(-6.4), back="#3a4a46", sash="silver", z=.06, n=2); n_.b(*R(13.2, 15.2), Y(-7.55), Y(-7.25), .1, .12, "#e6c43a", skip="b"); n_.b(*R(13.2, 14.15), Y(-8.5), Y(-7.55), .1, .115, "#8fc8d8", skip="b"); n_.b(*R(14.25, 15.2), Y(-8.5), Y(-7.55), .1, .115, "#8fc8d8", skip="b")
    # 서쪽 낮은 층: 쇠 차양 밑의 실외기들, 검은 살창과 하늘빛 창, 굵은 관
    bars(7.1, 8.8, -7.35, -6.45); n_.w(*R(4.4, 5.8), Y(-7.5), Y(-6.8), n=2, fc="#eceeec", gl="#4f9fae", z=.05); ru = PL("#8f8a82"); n_.b(*R(3.7, 12.3), Y(-6.42), Y(-6.35), .0, 1.95, M("#8d8c88", "rib"), skip=""); [n_.b(*R(s, s + .07), Y(-9.4), Y(-6.4), 1.8, 1.87, ru, skip="d") for s in (3.9, 6.6, 9.4, 12.15)]; n_.b(*R(3.7, 12.3), Y(-6.5), Y(-6.4), 1.86, 1.94, ru, skip="")
    for s, k in ((6.2, 0), (9.3, 1), (10.3, 0), (11.6, 1)): n_.acu(L - s, Y(-9.2), z=.5, w=.9); k and n_.acu(L - s, Y(-8.5), z=.5, w=.9)
    n_.acu(L - 10.4, Y(-7.9), z=.3, w=.85); P_ = [f.p(ax(s), y, z) for s, y, z in ((4.0, -6.75, .5), (4.9, -6.65, .6), (6.2, -6.8, .6), (6.5, -7.6, .6))]; [D.beam(a, b, .2, .2, PL("#c9cdcf")) for a, b in zip(P_, P_[1:])]
    for s in (17.9, 20.4, 21.6, 22.6): n_.acu(L - s, Y(-8.72), z=.3, w=.9)
    n_.b(*R(16.4, 17.2), Y(-8.75), Y(-7.3), .3, .62, "#e9ebe8", skip="d")
def kwing(h):
    """유치원 서쪽 덧동: 벽돌 세 층과 밤색 처마, 흰 옥상"""
    p = G1.KW; y = -2.1; (q, w_, nw, ne), _ = up(h, p, 9.9, ("#96503c", "brick"), [(-7.3, -44.85), (-12.15, -50.5), (-4.7, -60.6), (-.1, -59.65)], y=y, par=.0, roof="#e6e8e6", capcol="#5a3028"); G, D = h.W.G, h.W.D; br_ = M("#5a3a30", "rib")
    for v in (q, w_): v.b(-.25, v.L + .25, 9.0, 10.35, .0, .32, br_, skip=""); [v.w(s, s + 1.35, a, a + 1.3, n=2, fc="#e6e4dc", gl="#5f7f78", sill="#cfc8b8") for a in (1.3, 4.3, 7.2) for s in np.arange(1.1, v.L - 1.6, 2.9)]
    c = Pg(p); r = c.buffer(.0); slab(h, r.difference(c.buffer(-.45, join_style=2)), y + 9.9, y + 10.35, "#5a3a30", "rib"); f = Fr((-7.4, -57.6), np.array([1., 0]), np.array([0, 1.])); f.box(G, -4.6, 5.3, y + 9.95, y + 10.9, -2.2, 1.9, M("#5a3a30", "tiles"), skip="d"); [f.box(D, a, a + 1.6, y + 10.92, y + 11.0, -.6, .5, PL("#b9c4c8"), skip="d") for a in (-3.4, -.6)]
    # 길 쪽: 살구빛 막바름, 검은 틀 창, 서쪽 끝의 붉은벽돌 띠
    st, bk = M("#d2b8a8", "stucco"), "#1f2224"; Y = lambda v: v - y
    for v in (nw, ne): v.b(.0, v.L, Y(-11.4), Y(6.9), .0, .05, st, skip="b"); v.b(-.1, v.L + .1, Y(6.9), Y(8.25), .0, .3, br_, skip="")
    [nw.w(a, b, Y(c), Y(c + 1.2), n=2, fc=bk, gl="#4a5458", z=.05, bar=.09) for a, b in ((.9, 2.1), (5.3, 6.2)) for c in (-7.5, -4.4, -1.3, 1.8, 4.9)]
    nw.b(nw.L - .75, nw.L, Y(-11.4), Y(6.9), .05, .09, M("#9a4a36", "brick"), skip="b"); [nw.b(a, a + .1, Y(-10.4), Y(-7.6 + .3 * i), .06, .2, "#d8c4b8", skip="b") for i, a in enumerate((2.7, 4.0))]
def hut(h):
    """축대 앞 흰 창고: 밤색 지붕, 셔터 둘"""
    G, D = h.W.G, h.W.D; y = -2.12; wh, rf, tr = M("#eeeee9", "vpanel"), M("#5f3a34", "rib"), PL("#3f2a28")
    def gable(x0, x1, z0, z1, H, R, along):
        f = Fr(((x0 + x1) / 2, (z0 + z1) / 2), np.array([1., 0]), np.array([0, 1.])); a, b = (x1 - x0) / 2, (z1 - z0) / 2; f.box(G, -a, a, y - .3, y + H, -b, b, wh, skip="d"); o = .3
        if along == "x":
            G.quad(f.p(-a - o, y + H - .05, b + o), f.p(a + o, y + H - .05, b + o), f.p(a + o, y + H + R, 0), f.p(-a - o, y + H + R, 0), rf); G.quad(f.p(a + o, y + H - .05, -b - o), f.p(-a - o, y + H - .05, -b - o), f.p(-a - o, y + H + R, 0), f.p(a + o, y + H + R, 0), rf); G.tri(f.p(-a, y + H, -b), f.p(-a, y + H, b), f.p(-a, y + H + R - .06, 0), wh); G.tri(f.p(a, y + H, b), f.p(a, y + H, -b), f.p(a, y + H + R - .06, 0), wh)
        else:
            G.quad(f.p(a + o, y + H - .05, b + o), f.p(a + o, y + H - .05, -b - o), f.p(0, y + H + R, -b - o), f.p(0, y + H + R, b + o), rf); G.quad(f.p(-a - o, y + H - .05, -b - o), f.p(-a - o, y + H - .05, b + o), f.p(0, y + H + R, b + o), f.p(0, y + H + R, -b - o), rf); G.tri(f.p(-a, y + H, b), f.p(a, y + H, b), f.p(0, y + H + R - .06, b), wh); G.tri(f.p(a, y + H, -b), f.p(-a, y + H, -b), f.p(0, y + H + R - .06, -b), wh)
            for s in (-1, 1): e = [f.p(-a - o, y + H - .05, s * (b + o)), f.p(0, y + H + R, s * (b + o)), f.p(a + o, y + H - .05, s * (b + o))]; [D.beam(p, q, .1, .16, tr) for p, q in zip(e, e[1:])]
        return f, a, b
    gable(5.6, 18.15, -19.15, -16.15, 2.55, .55, "x"); gable(18.15, 22.2, -21.15, -16.15, 2.6, .75, "z"); n = Fr((20.15, -21.15), np.array([-1., 0]), np.array([0, -1.])); e = Fr((22.2, -18.65), np.array([0, -1.]), np.array([1., 0])); sh = M("#d3d6d6", "rib")
    for f, L in ((n, 3.4), (e, 4.2)): f.box(D, -1.35, 1.35, y + .02, y + 2.25, .0, .05, sh, skip="b"); f.box(D, -1.5, 1.5, y + 2.25, y + 2.5, .0, .14, PL("#c4c8c8"), skip="b"); [f.box(D, s * 1.45 - .06, s * 1.45 + .06, y, y + 2.25, .0, .08, tr, skip="b") for s in (-1, 1)]; [f.box(D, -1.33, 1.33, y + .1 + .11 * k, y + .115 + .11 * k, .05, .056, PL("#b3b8b8"), skip="b") for k in range(19)]
    f = Fr((11.9, -19.15), np.array([-1., 0]), np.array([0, -1.])); [win(h, f, u, y + 1.0, 1.1, .95, 2, "#e6e8e6") for u in (-4.2, 1.2, 4.4)]; f.box(D, -2.1, -1.2, y + .02, y + 2.05, .0, .05, PL("#b9bfc2"), skip="b"); f.box(G, -5.4, -4.4, y + 2.75, y + 3.3, .1, .7, M("#e6e6e2", "stucco"), skip=""); r = G1.HUT; [fence_(h, r[i], r[(i + 1) % len(r)], y - .4, y + 3) for i in range(len(r))]
    x, z = 23.0, -21.4; f = Fr((x, z), np.array([1., 0]), np.array([0, 1.])); cone_(D, x, z, y, .24, .2, .1, PL("#c23a2a"), n=10); cone_(D, x, z, y + .1, .05, .05, .9, PL("#c23a2a"), n=8); cone_(D, x, z, y + 1.0, .02, .16, .12, PL("#d8452f"), n=10); cone_(D, x, z, y + 1.12, .16, .02, .14, PL("#d8452f"), n=10)
def museum(h):
    """천주교 인천교구 역사박물관(옛 주교관): 붉은벽돌 두 층, 무지개 창, 잿빛 모임지붕, 비스듬한 들머리와 둥근 계단탑"""
    p = G1.MU; y = .85; H = 7.3; bk = ("#9a5240", "brick"); G, D = h.W.G, h.W.D; r = ring_cw(Pg(p)); mids = [(40.6, 19.2), (43.5, 15.6), (46.9, 13.0), (50.8, 11.0), (54.2, 8.6), (59.8, 13.5), (48.6, 24.0), (34.2, 24.8)]; Fs, _ = up(h, p, H, bk, mids, y=y, par=.0, roof="#5f666a", capcol="#4a4d50", skirt=True); long, rec, ent, tw, ne, east, south, west = Fs
    # 모임지붕: 서쪽 몸통과 동쪽 몸통
    def hip(P_, y0, R, c="#5d6468", o=.55):
        P_ = [np.array(v, float) for v in P_]; u = unit(P_[1] - P_[0]); v = unit(P_[3] - P_[0]); L = math.dist(P_[0], P_[1]); B_ = math.dist(P_[0], P_[3]); A_ = [P_[0] - u * o - v * o, P_[1] + u * o - v * o, P_[2] + u * o + v * o, P_[3] - u * o + v * o]; m0, m1 = P_[0] + v * B_ / 2 + u * B_ / 2, P_[0] + v * B_ / 2 + u * (L - B_ / 2); c = M(c, "slate"); V3 = lambda q, yy: V(q[0], yy, q[1])
        for tri in ((A_[0], A_[1], m1, m0), (A_[2], A_[3], m0, m1)): q = [V3(tri[0], y0), V3(tri[1], y0), V3(tri[2], y0 + R), V3(tri[3], y0 + R)]; n = np.cross(np.array(q[1]) - q[0], np.array(q[2]) - q[0])[1]; G.quad(*(q if n > 0 else q[::-1]), c)
        for tri in ((A_[1], A_[2], m1), (A_[3], A_[0], m0)): q = [V3(tri[0], y0), V3(tri[1], y0), V3(tri[2], y0 + R)]; n = np.cross(np.array(q[1]) - q[0], np.array(q[2]) - q[0])[1]; G.tri(*(q if n > 0 else q[::-1]), c)
        for a, b in zip(A_, A_[1:] + A_[:1]): D.beam(V3(a, y0 - .06), V3(b, y0 - .06), .16, .2, PL("#3a3d40"))
    a, b = np.array(p[6]), np.array(p[7]); hip([p[6], (57.6, 13.4), (59.9, 20.25), p[7]], y + H, 2.4); hip([p[2], p[1], p[0], (54.6, 21.9)], y + H, 2.2)
    for q in Fs: q.b(-.05, q.L + .05, H - .45, H - .12, .0, .14, M("#d9d2c4", "stucco"), skip="b"); q.b(.0, q.L, 3.55, 3.72, .0, .07, M("#c9c2b2", "stone"), skip="b"); q.b(.0, q.L, -1.4, .0, .0, .1, M("#8f4a38", "brick"), skip="b")
    big = lambda q, s, y_, wd, hh: arcw(q, s, y_, wd, hh, fc="#26282a", gl="#6a7f86", brow="#dcd6c8", bar=1, ears=.08, t=.2, sill="#cfc8ba")
    L = long.L; [big(long, L - 2.2 - 2.75 * k, .55, 1.6, 2.1) for k in range(3)]; [big(long, L - 9.2 - .95 * k, .7, .72, 1.7) for k in range(2)]; [big(long, L - 5.9 - 1.0 * k - (.6 if k > 1 else 0), 4.2, .8, 1.9) for k in range(4)] if 0 else [big(long, L - s, 4.25, .82, 1.9) for s in (5.6, 6.55, 8.6, 9.55)]
    long.b(L - 4.3, L - .25, 4.05, 6.6, .0, .06, M("#8a4634", "brick"), skip="b"); long.b(L - 3.5, L - 2.75, 5.0, 6.1, .06, .1, "#c9c4b8", skip="b"); long.b(L - 3.42, L - 2.83, 5.08, 6.02, .1, .11, "#6a3a2e", skip="b"); [long.let(L - 1.75, 5.88 - .42 * k, 1.5, .42, t_, "#8a4634", "#dcd8cc", z=.075) for k, t_ in enumerate(("천주교", "인천교구", "역사관"))]
    # 들머리: 짙은 풀빛 차양, 유리문, 돌계단 여섯 단과 경사로
    yb = h.gy(41.5, 15.6); c = np.array((43.47, 15.62)); d = unit((-.933, .361)); f = Fr(tuple(c), np.array([d[1], -d[0]]), d); w_ = 1.85; gn = PL("#22463a"); G.quad(f.p(-w_ - .2, y + 2.9, 2.1), f.p(w_ + .2, y + 2.9, 2.1), f.p(w_ + .2, y + 3.4, -.6), f.p(-w_ - .2, y + 3.4, -.6), gn); f.box(G, -w_ - .2, w_ + .2, y + 2.55, y + 2.92, 1.95, 2.12, gn, skip=""); f.box(G, -w_ - .2, w_ + .2, y + 2.7, y + 2.9, -.6, 2.0, PL("#1b3a30"), skip=""); [f.box(G, s * (w_ + .1) - .1, s * (w_ + .1) + .1, y - .1, y + 2.9, -.6, 2.1, gn, skip="d") for s in (-1, 1)]; f.box(G, -w_, w_, y - .1, y + 2.75, .0, .03, M("#1d2223", "plain"), skip=""); h.W.F.quad(f.uv(-1.5, .05), f.uv(1.5, .05), y + .02, y + 2.35, M("#3a4446", "plain"), "shop", n=3, ch=2.3, seed=4, sash=2 + 8 * 5, opt=3); [f.box(D, u, u + .07, y + .7, y + 1.5, .06, .12, PL("#d8782a"), skip="b") for u in (-.16, .1)]
    n = 6; gs = M("#b9b6ad", "gran"); f.box(G, -w_ - .3, w_ + .3, yb - .3, y, -.6, 2.2, gs, skip="d"); [f.box(G, -w_ + .1, w_ - .6, yb - .3, y - (y - yb) * (k + 1) / (n + 1), 2.2 + .32 * k, 2.2 + .32 * (k + 1), gs, skip="d") for k in range(n)]
    for u in (-w_ + .1, w_ - .6): D.beam(f.p(u, y + .9, 2.2), f.p(u, yb + .95, 2.2 + .32 * n), .05, .05, PL("#c9cdd0")); [D.beam(f.p(u, y - (y - yb) * k / n, 2.2 + .32 * k), f.p(u, y + .9 - (y - yb) * k / n, 2.2 + .32 * k), .045, .045, PL("#c9cdd0")) for k in (0, 3, 6)]
    q = long; sL = L - 11.2; s0, s1 = (q.X(100 * (L - 10.6)), q.X(100 * (L - 2.2))); ff = q.f; za, zb = .35, 1.75; ya, yz = y, h.gy(*ff.uv(s1, 1.0)); hi = [(s0, ya), (s1, yz)]; Qs = [ff.p(s0, ya, za), ff.p(s0, ya, zb), ff.p(s1, yz + .02, zb), ff.p(s1, yz + .02, za)]; nn = np.cross(np.array(Qs[1]) - Qs[0], np.array(Qs[2]) - Qs[0])[1]; G.quad(*(Qs if nn > 0 else Qs[::-1]), M("#a9a69c", "stucco")); e = [ff.p(s0, yb - .3, zb), ff.p(s1, yb - .3, zb), ff.p(s1, yz + .02, zb), ff.p(s0, ya, zb)]; G.quad(*(e if s1 > s0 else e[::-1]), M("#8f4a38", "brick"))
    for zz in (za + .05, zb - .05): [D.beam(ff.p(s0, ya + v, zz), ff.p(s1, yz + v, zz), .045, .045, PL("#c9cdd0")) for v in (.55, .92)]; [D.beam(ff.p(s0 + (s1 - s0) * k / 5, ya + (yz - ya) * k / 5, zz), ff.p(s0 + (s1 - s0) * k / 5, ya + (yz - ya) * k / 5 + .92, zz), .045, .045, PL("#c9cdd0")) for k in range(6)]
    fence_(h, ff.uv(s0, zb), ff.uv(s1, zb), yb - .4, y + 1.2); fence_(h, f.uv(-w_, 2.0), f.uv(w_, 2.0), yb - .4, y + 2)
    # 둥근 계단탑과 북동쪽 앞면, 동쪽·남쪽 창
    c = np.array((49.0, 11.6)); cone_(G, *c, -.6, 1.75, 1.75, y + H - .6 + .6, M("#9a5240", "brick"), n=22); cone_(G, *c, y + H - .6, 1.95, 1.95, .3, M("#d9d2c4", "stucco"), n=22); cone_(G, *c, y + H - .3, 1.8, .1, .25, M("#8f9498", "slate"), n=22); [h.W.F.quad((c[0] + 1.77 * math.sin(a - .16), c[1] - 1.77 * math.cos(a - .16)), (c[0] + 1.77 * math.sin(a + .16), c[1] - 1.77 * math.cos(a + .16)), y + v, y + v + 1.7, M("#5f757c", "plain"), 0, seed=3) for a in (-.9, .0, .8) for v in (.8, 4.3)] if 0 else None
    for q, S_ in ((ne, (1.6, 3.3, 5.6)), (south, np.arange(1.8, south.L - 1, 2.5)), (east, np.arange(1.4, east.L - 1, 2.4)), (west, (1.6, 3.9, 6.2)), (ent, (1.5, 3.2))): [(big(q, s, .6, 1.0, 1.95), big(q, s, 4.2, .85, 1.9)) for s in S_ if s < q.L - .7]
def diocese(h):
    """교구청(사회사목센터): 서쪽 흰 탑과 청록 유리, 붉은벽돌 긴 몸통과 맨 위 청록 층"""
    G, D = h.W.G, h.W.D; wp = ("#dfe0da", "vpanel"); tl, tl2 = "#2f8f8a", "#3a9a94"
    y = -2.05; (t_w, t_n, t_s, t_e), _ = up(h, G1.CH1, 19.6, ("#d3d2cc", "stucco"), [(41.05, -33.05), (43.6, -33.65), (41.8, -30.5), (44.4, -31.2)], y=y, par=.5, roof="#c9c6bc", capcol="#c4c1b6"); q = t_w; L = q.L; [q.b(.0, L, v, v + .04, .0, .012, "#b9b6ac", skip="b") for v in np.arange(3.2, 19.4, 1.6)]
    [q.let(L / 2, 17.4 - 1.95 * k, 1.75, 1.75, c, "#d3d2cc", "#2f4a44", z=.05) for k, c in enumerate("인천교구청")]; [t_s.b(1.0, t_s.L - .4, v, v + 2.6, .0, .05, "#3a8f8a", skip="b") for v in np.arange(3.0, 17.5, 3.2)]
    rows = (("천주교 인천교구 사회사목센터", 1), ("천주교인천교구역사박물관", 0), ("꾸르실료 태암레오관", 0), ("답동 성바오로성당", 1), ("성당 사무실", 0), ("박문유치원", 0))
    for k, (tx, bandd) in enumerate(rows): v = .75 - .37 * k; bandd and t_n.b(.12, t_n.L - .1, v - .17, v + .17, .0, .03, "#23262a", skip="b"); t_n.let(t_n.L / 2 + .1, v, min(3.3, .27 * len(tx)), .28, tx, "#23262a" if bandd else "#d3d2cc", "#f0f1ee" if bandd else "#2a2d30", z=.045)
    [v.b(.0, v.L, -3.6, .0, .0, .012, "#d3d0c6", skip="b") for v in (t_w, t_n)]
    Fs, _ = up(h, G1.CH2, 13.4, wp, [(38.35, -28.55), (39.3, -24.0), (45.1, -20.85), (49.0, -20.85)], y=y, par=.55, roof="#3f8f6a", capcol="#cfcfc8"); a_, b_, c_, d_ = Fs
    [(a_.w(s, s + 1.3, v, v + 1.5, n=2, fc="#c9cccc", gl="#5f7f84"), ) for v in (1.2, 4.4, 7.6, 10.4) for s in (.8, 3.1)]; a_.b(a_.L - 1.6, a_.L, .0, 13.2, .0, .06, tl, skip="b"); b_.b(.0, 1.5, .0, 13.2, .0, .06, tl, skip="b"); [(a_.b(a_.L - 1.6, a_.L, v, v + .1, .06, .09, "#cfd6d4", skip="b"), b_.b(.0, 1.5, v, v + .1, .06, .09, "#cfd6d4", skip="b")) for v in np.arange(1.6, 13, 1.6)]
    for q in (b_, c_): [q.w(s, s + 1.5, v, v + 1.5, n=2, fc="#c9cccc", gl="#5f7f84") for v in (4.4, 7.6, 10.4) for s in np.arange(1.9, q.L - 1.6, 2.4)]
    c_.b(1.2, c_.L - .8, 2.7, 2.95, .0, 1.7, "#d3d6d2", skip=""); c_.gl(1.6, c_.L - 1.2, .05, 2.6, back="#2f3f40", sash="silver", z=.05, n=4); b_.gl(1.9, b_.L - .5, .1, 2.6, back="#2f3f40", sash="silver", z=.05, n=3)
    y2 = -2.6; Fs, _ = up(h, G1.CHW, 11.2, ("#944c38", "brick"), [(62.5, -29.0), (63.5, -14.7), (92.0, 1.0), (46.2, -35.2), (90.8, -12.7)], y=y2, par=.0, roof="#e4e7e6", capcol="#c9ccc8"); nn, s1, s2, ww, n2 = Fs
    for q in (nn, s1, s2, n2):
        n = max(2, int(q.L / 3.05)); st = q.L / n
        for k in range(n): [q.w(st * (k + .5) - 1.05, st * (k + .5) + 1.05, v, v + 1.65, n=3, fc="#d9dcd8", gl="#54707a", sill="#cfc8b8") for v in (1.25, 4.65, 8.0)]
        q.b(.0, q.L, 3.6, 3.8, .0, .06, M("#c9b8a4", "stone"), skip="b"); q.b(.0, q.L, 7.0, 7.2, .0, .06, M("#c9b8a4", "stone"), skip="b")
    # 맨 위 청록 층과 흰 지붕
    p4 = Pg(G1.CHW).buffer(-.35, join_style=2); r = ring_cw(p4); yt = y2 + 11.2
    for i in range(len(r)): f, L, a, b = face(r, i); h.W.F.quad(a, b, yt, yt + 3.0, M(tl2, "plain"), "glass" if L > 3 else 0, cw=2.1, ch=3.0, seed=i, sash="silver")
    slab(h, Pg(G1.CHW).buffer(.25, join_style=2), yt + 3.0, yt + 3.35, "#e6e9e8", "stucco"); W = h.W
    y3 = -2.2; Fs, _ = up(h, G1.CH4, 15.4, ("#2f7f7a", "plain"), [(79.0, -1.7), (76.6, -5.0), (82.8, -2.2)], y=y3, par=.4, roof="#3f8f6a", capcol="#cfd3d0"); [[q.b(s - .04, s + .04, .1, 15.2, .0, .08, "#cfd6d4", skip="b") for s in np.linspace(.05, q.L - .05, max(3, int(q.L / 1.2)))] + [q.b(.0, q.L, v, v + .1, .0, .07, "#cfd6d4", skip="b") for v in np.arange(1.4, 15, 1.5)] for q in Fs]
    Fs, _ = up(h, G1.CH5, 11.2, ("#944c38", "brick"), [(94.2, 17.0), (111.5, -.9), (106.6, 16.3), (91.5, 28.9)], y=-2.9, par=.4, roof="#dfe2e0", capcol="#c9ccc8")
    for q in Fs:
        n = max(1, int(q.L / 3.1)); st = q.L / n; [q.w(st * (k + .5) - 1.0, st * (k + .5) + 1.0, v, v + 1.6, n=3, fc="#d9dcd8", gl="#54707a", sill="#cfc8b8") for k in range(n) for v in (1.4, 4.8, 8.1)]
    # 길 쪽 밑단: 가로 홈을 판 잿빛 돌(윗면 −1.7), 낮은 창 줄, 잿빛 쇠문
    gr, gd = M("#a3a19b", "ashlar"), "#7b7973"; Y = lambda v: v - y2
    for v in (ww, nn, n2): v.b(-.05, v.L + .05, Y(-6.6), Y(-1.7), .0, .12, gr, skip="b"); [v.b(-.05, v.L + .05, Y(a), Y(a + .035), .12, .13, gd, skip="b") for a in np.arange(-6.3, -1.8, .26)]
    L = nn.L; R = lambda a, b: (L - b, L - a)                                  # nn 의 s: 서쪽 모서리에서 잰 거리
    nn.b(*R(1.9, 3.35), Y(-5.85), Y(-2.95), .1, .2, "#8d918f", skip="b"); nn.b(*R(2.05, 3.2), Y(-5.8), Y(-3.35), .2, .24, "#8fa0b4", skip="b"); nn.b(*R(2.2, 2.75), Y(-4.7), Y(-4.2), .24, .25, "#7f90a4", skip="b"); nn.b(*R(2.35, 2.9), Y(-3.3), Y(-3.0), .2, .23, "#c9cbc6", skip="b"); nn.b(*R(1.7, 3.6), Y(-6.0), Y(-5.82), .1, .7, M("#b5b2aa", "stone"), skip="d"); nn.w(*R(4.3, 5.7), Y(-4.1), Y(-2.95), n=2, fc="#e4e6e4", gl="#5a7a80", z=.13)
    [nn.w(*R(s, s + 1.9), Y(-3.45), Y(-2.4), n=2, fc="#d9dcd8", gl="#3f5258", z=.13) for s in np.arange(9.4, L - 2.4, 3.05)]; [n2.w(s, s + 1.9, Y(-3.45), Y(-2.4), n=2, fc="#d9dcd8", gl="#3f5258", z=.13) for s in np.arange(1.2, n2.L - 2.4, 3.05)]
    [nn.b(*R(s, s + .12), Y(-5.8), 11.0, .12, .26, "#dfe1de", skip="b") for s in (1.5, 14.6, 14.95, 26.8)]; ww.b(ww.L * .32, ww.L * .32 + .1, Y(-4.8), 11.0, .12, .24, "#dfe1de", skip="b")
def paulo(h):
    """바오로관의 광장 쪽 앞면: 한 층 높이 붉은벽돌, 큰 유리 둘, 흰 글자"""
    p = [(-55.55, -34.62), (-44.1, -36.07), (-46.05, -52.9), (-57.5, -51.5)]; y = -2.0; yt = 2.5; G, D = h.W.G, h.W.D; bk = M("#9a5846", "brick"); f, L = fr2(p[0], p[1], (-.12, 1)); f.box(G, -L / 2, L / 2, y - .6, yt, -.35, .1, bk, skip="d"); r = ring_cw(Pg(p))
    for i in range(4): v, l, a, b = face(r, i); h.W.F.quad(a, b, 1.1, yt, bk, 0, seed=2); v.box(G, -l / 2 - .05, l / 2 + .05, yt, yt + .16, -.3, .12, M("#7a4436", "stone"), skip="")
    cap(G, Pg(p).buffer(-.1, join_style=2), yt - .35, M("#e6e8e6", "stucco")); q = Q_(h, Fr(f.uv(0, .1), f.t, f.n), L, y); q.gl(.9, 3.5, .05, 2.75, back="#33423f", sash="black", z=.03, n=2); q.gl(5.2, 8.6, .05, 2.75, back="#2f3c3a", sash="black", z=.03, n=3); [q.fr(a, b, .0, 2.8, "#2a2c2e", w=.09, z=.03, d=.08) for a, b in ((.85, 3.55), (5.15, 8.65))]; [q.let(5.5 + .92 * k, 3.45, .9, .9, c, "#9a5846", "#f2f0ea", z=.04) for k, c in enumerate("바오로관")]; q.fe(0, L, .05, -.5, 3); h.used = h.used
def annex(h):
    """성당 남쪽 덧집(먼저 지은 흰 벽 위에): 붉은벽돌, 흰 창틀 둘, 돌 갓"""
    G, D = h.W.G, h.W.D; f, L = fr2((25.95, 11.0), (32.4, 11.0), (0, 1)); q = Q_(h, f, L, .0); H = 3.55; q.b(.0, L, -.3, H, -.12, .1, BR, skip="d"); q.b(-.05, L + .05, H, H + .34, -.3, .2, M("#d9d4c6", "stone"), skip=""); q.b(.0, L, -.1, .45, .1, .14, M("#b9ae98", "stone"), skip="b"); [q.w(s, s + 1.55, .95, 2.45, n=2, fc="#f0efea", gl="#6f8a8c", z=.1, sill="#d9d4c6") for s in ((1.0, 3.3) if q.f.t[0] > 0 else (L - 2.55, L - 4.85))]; q.fe(0, L, .15, -.4, 3)
def houses(h): office(h); kinder(h); hut(h); museum(h); diocese(h); paulo(h); annex(h)
