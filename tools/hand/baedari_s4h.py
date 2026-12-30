"""동인천역 남광장의 집들(baedari_s4 가 불러 써요): 닫은 백화점, 가게 줄, 덧집, 파란 판 2층.
앞면 자리와 높이는 거리사진(2025년 7월) 두세 곳씩에서 잰 값이에요. 가게 줄의 S(v): 카페 북쪽 모서리에서 잰 거리. 전화번호와 읽히지 않는 간판은 비웠어요."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, P, body
from baedari_x1 import disc
from baedari_s1h import A, side_, slab, flat, T, C
from baedari_s2h import B, up, mid
import baedari_s4_geo as G
unit = lambda v: np.array(v, float) / np.linalg.norm(v)
def fr_(a, b, out):
    """a–b 벽 틀. out: 바깥쪽을 가리키는 어림 방향"""
    a, b = np.array(a, float), np.array(b, float); t = unit(b - a); n = np.array([-t[1], t[0]])
    if n @ np.array(out, float) < 0: n = -n
    t = np.array([n[1], -n[0]]); return Fr(tuple((a + b) / 2), t, n), math.dist(a, b)
def grid(h, f, x0, x1, y0, y1, cw, rh, col, ln, z=.0, d=.4):
    """큰 판 벽과 줄눈"""
    G_, D = h.W.G, h.W.D; f.box(G_, x0, x1, y0, y1, z - d, z, M(col, "plain"), skip=""); n, m = max(1, round((x1 - x0) / cw)), max(1, round((y1 - y0) / rh)); c = PL(ln)
    for i in range(1, n): x = x0 + (x1 - x0) * i / n; f.box(D, x - .018, x + .018, y0, y1, z, z + .008, c, skip="tb")
    for j in range(1, m): y = y0 + (y1 - y0) * j / m; f.box(D, x0, x1, y - .018, y + .018, z, z + .008, c, skip="lr" if 0 else "b")
def upS(h, p, H, col, fronts, **k):
    c = np.array(fronts[0], float); k.setdefault("y", h.gy(*(c + G_N * 1.1)) + .02); (q, *r), gy = up(h, p, H, col, fronts, **k); return q, r, gy
F0, F1 = (np.array(v) for v in G.F_); G_T = unit(F1 - F0); G_N = np.array([-G_T[1], G_T[0]]); G_N = G_N if G_N[0] < 0 else -G_N
def blade(q, s, z0, z1, y0, y1, txt, bg, fg, w=.16):
    """벽에서 튀어나온 세로 간판(두 쪽)"""
    X = q.X(s * 100); f = q.f; D = q.h.W.D; f.box(q.h.W.G, X - w / 2, X + w / 2, q.y0 + y0, q.y0 + y1, z0, z1, PL("#e9ebea"), skip=""); c = f.uv(X, (z0 + z1) / 2)
    for sg in (-1, 1): t = f.n * -sg; F_ = Fr(tuple(np.array(c) + f.t * sg * (w / 2)), t, f.t * sg); F_.box(D, -(z1 - z0) / 2 + .05, (z1 - z0) / 2 - .05, q.y0 + y0 + .05, q.y0 + y1 - .05, .0, .012, PL(bg), skip="b"); q.h.W.sign(F_, 0, q.y0 + (y0 + y1) / 2, .022, (z1 - z0) * 1.25, (y1 - y0) * .96, txt, (bg, fg), vertical=True, bare=True)
    [f.box(D, X - .02, X + .02, q.y0 + v, q.y0 + v + .04, .0, z0, PL("#5a5e60"), skip="") for v in (y0 + .4, y1 - .4)]

def mall(h):
    """닫은 백화점: 흰·베이지 네모판, 북쪽 끝 금빛 판, 금빛 처마띠와 파란 띠창, 뒤의 더 높은 덩이와 옥상 '동인천역' 판"""
    W, G_, D = h.W, h.W.G, h.W.D; p = G.MALL; y = .8; H = 23.8; wt, ln, gd, gl_ = "#ece6d9", "#cfc5b2", "#d6a344", "#b98630"
    for i, out in ((0, (-.5, -.8)), (1, (-1, 0)), (2, (-.74, .67)), (3, (-.2, 1)), (4, (.64, .76))):
        f, L = fr_(p[i], p[i + 1], out); fence_(h, np.array(p[i]), np.array(p[i + 1]), y - .6, y + 4); sg = 1 if (np.array(f.uv(L / 2, 0)) - p[i + 1]) @ (np.array(f.uv(L / 2, 0)) - p[i + 1]) < .1 else -1; X = lambda s: sg * (s - L / 2)         # s: p[i] 에서 잰 거리
        def seg(a, b, y0, y1, *r, **k): x0, x1 = sorted((X(a), X(b))); grid(h, f, x0, x1, y + y0, y + y1, *r, **k)
        def bx(a, b, y0, y1, z0, z1, c, m=D, skip=""): x0, x1 = sorted((X(a), X(b))); f.box(m, x0, x1, y + y0, y + y1, z0, z1, PL(c) if isinstance(c, str) else c, skip=skip)
        if i < 2: seg(0, L, -.4, H, 2.2, 1.15, gd if i else "#c8963c", gl_); continue
        if i == 2:
            sg_ = 10.9; seg(0, sg_, 3.6, H, 2.2, 1.15, gd, gl_); seg(0, L, -.4, 3.6, 3, 2, "#e3ddd0", "#cfc5b2"); seg(sg_, L, 6.5, H, 2.05, 1.12, wt, ln); bx(sg_, L, 3.6, 6.5, -.4, -.25, M("#6d8f98", "plain"), G_); bx(sg_, L + .3, 6.5, 7.6, .0, .55, M("#caa24c", "plain"), G_); bx(sg_, L + .3, 6.42, 6.5, .0, .6, "#8a6a2c"); bx(sg_, L + .3, 7.6, 7.68, .0, .6, "#e2c684")
            for s in np.arange(sg_ + .2, L, 1.45): bx(s, s + .1, 3.6, 6.5, -.26, -.12, "#e6e8e6")
            bx(sg_, L, 4.95, 5.05, -.26, -.14, "#e6e8e6"); bx(sg_, L, 3.6, 3.72, -.26, -.02, "#e6e8e6"); [bx(s, s + 1.25, 5.1, 6.4, -.25, -.24, "#3f7f96") for k, s in enumerate(np.arange(sg_ + .35, L - 1.2, 1.45)) if k % 3]
            bx(37.6, 45.4, 8.0, 9.9, .0, .03, "#dfe3e4"); [bx(37.8 + 1.08 * k, 38.74 + 1.08 * k, a, b, .03, .045, "#3f86b0") for k in range(7) for a, b in ((8.12, 8.72), (8.82, 9.78))]
        else: seg(0, L, -.4 if i == 3 else -.4, H, 2.05, 1.12, wt if i == 3 else "#e4decf", ln); i == 3 and bx(0, L, 6.5, 7.6, .0, .5, M("#caa24c", "plain"), G_); i == 3 and bx(.1, L - .1, 3.7, 6.4, .0, .03, "#5f8f9c"); i == 4 and [bx(a, a + 1.6, 1.0, 3.4, .0, .05, "#a9aca8") for a in (3.0, 8.6)]
        bx(-.1, L + .1, H, H + .22, -.45, .08, "#f2ece0")
    top = Pg(p); flat(G_, top.buffer(-.3), y + H - .5, M("#b9b5a8", "stucco")); r = ring_cw(top)
    for i in range(len(r)): a, b = np.array(r[i]), np.array(r[(i + 1) % len(r)]); f, L, _, _ = face(r, i); f.quad(G_, [(L / 2, y + H - .5, -.4), (-L / 2, y + H - .5, -.4), (-L / 2, y + H, -.4), (L / 2, y + H, -.4)], M("#ddd6c6", "plain"))
    # 뒤 높은 덩이(판 벽 32 m), 옥상 판, 큰 환기 탑
    a, b = G.REAR; f, L = fr_(a, b, (-.75, .66)); sg = 1 if math.dist(f.uv(L / 2, 0), b) < .2 else -1; X = lambda s: sg * (s - L / 2); H2 = 32.; cut = 55.0; x0, x1 = sorted((X(0), X(L))); dp = 14
    grid(h, f, x0, x1, y + H - .6, y + H2, 2.05, 1.12, wt, ln, d=.5); xa, xb = sorted((X(L - 15.4), X(L))); grid(h, f, xa, xb, y - .4, y + H - .6, 2.05, 1.12, "#e9e3d5", ln, d=.5); fence_(h, np.array(f.uv(X(L - 15.4), 0)), np.array(f.uv(X(L), 0)), y - .6, y + 4)
    f.box(G_, x0, x1, y + H2 - .5, y + H2 - .3, -dp, -.4, M("#aaa79b", "stucco"), skip=""); f.box(D, x0 - .1, x1 + .1, y + H2, y + H2 + .25, -.55, .1, PL("#f2ece0"), skip="")
    for s, out in ((0, -1), (L, 1)): q = np.array(f.uv(X(s), 0)); q2 = np.array(f.uv(X(s), -dp)); g, l2 = fr_(q, q2, f.t * sg * out); grid(h, g, -l2 / 2, l2 / 2, y + (22 if out < 0 else -.4), y + H2, 2.05, 1.12, "#dcd5c6", ln)
    g, l2 = fr_(f.uv(x0, -dp), f.uv(x1, -dp), -f.n); g.box(G_, -l2 / 2, l2 / 2, y + 21, y + H2, -.4, .0, M("#e2dccd", "plain"), skip="")
    xs = X(33.4), X(38.6); q = sorted(xs); f.box(D, *q, y + H2 + .3, y + H2 + 2.4, -.6, -.45, PL("#eef1f4"), skip=""); W.sign(f, sum(q) / 2, y + H2 + 1.35, -.43, 4.9, 2.0, "동인천역", ("#eef1f4", "#1f5fa8"), bare=True); [f.box(D, v - .06, v + .06, y + H2 - .3, y + H2 + .4, -.6, -.5, PL("#8f9498"), skip="") for v in np.linspace(q[0] + .2, q[1] - .2, 4)]
    q = sorted((X(1.0), X(18.2))); z1, z0 = -.6, -8.2; f.box(G_, *q, y + H2 - .4, y + 36.6, z0, z1, M("#e6e2d8", "plain"), skip=""); q2 = sorted((X(3.0), X(17.4))); f.box(D, *q2, y + H2 + .5, y + 36.1, z1, z1 + .05, PL("#3a3f44"), skip="b"); [f.box(D, v - .07, v + .07, y + H2 + .5, y + 36.1, z1 + .05, z1 + .14, PL("#c9cbc8"), skip="b") for v in np.linspace(*q2, 12)]; [f.box(D, *q2, y + H2 + .5 + v, y + H2 + .6 + v, z1 + .05, z1 + .12, PL("#c9cbc8"), skip="b") for v in (0, .9, 1.8, 2.7)]
    for s, w_, z_, hh in ((25, 4, -5, 2.2), (43, 5.5, -7, 1.8), (50, 3, -4, 2.6)): q = sorted((X(s), X(s + w_))); f.box(G_, *q, y + H2 - .4, y + H2 + hh, z_ - 2.4, z_, M("#c3c6c4", "stucco"), skip="")

# ── 가게 줄 ──
def cafe(h):
    """카페 비앙: 흰 간판벽 단층, 통유리와 흰 난간, 북쪽 모서리의 붉은 호떡 노점"""
    p = G.CAFE; q, (n_,), gy = upS(h, p, 6.0, ("#dfe2e4", "stucco"), [mid(p[0], p[1]), mid(p[3], p[0])], side=("#c6d0c8", "vpanel"), par=.2, capcol="#cfd2cd", roof="#8f9a92"); L = q.L; D, G_, W = h.W.D, h.W.G, h.W
    q.b(-.04, L, 3.15, 6.25, .0, .16, M("#eceef1", "stucco"), skip=""); q.b(-.02, L, 6.25, 6.32, -.1, .2, "#c9ccca", skip=""); q.b(0, L, 2.98, 3.15, .0, .1, "#8f8d86", skip=""); q.b(0, L, 2.6, 3.02, .0, .42, "#f0f2f1", skip="")
    for x, c in zip((1.95, 2.52, 2.98, 3.42, 4.45, 4.95, 5.36, 5.86), "CaféBien"): w = .62 if c in "CB" else .46; [q.let(x + dx, 4.1 + dy, w * 1.5, (1.0 if c in "CBf" else .92) * 1.55, c, "#eceef1", col, z=z) for dx, dy, col, z in ((.04, -.04, "#6a4a1c", .175), (0, 0, "#d9b02c", .2))]
    X = lambda s: q.X(s * 100); cx = X(4.12); br, cr = PL("#8a4a26"), PL("#c98a3a"); f = q.f
    [f.box(D, cx - r, cx + r, gy + 4.98 + .09 * k, gy + 5.08 + .09 * k, .16, .22, br if k % 5 else cr, skip="") for k, r in enumerate((.17, .23, .27, .29, .3))]; f.box(D, cx + .3, cx + .42, gy + 5.12, gy + 5.18, .16, .2, br, skip=""); f.box(D, cx + .38, cx + .44, gy + 5.12, gy + 5.36, .16, .2, br, skip=""); f.box(D, cx + .28, cx + .42, gy + 5.32, gy + 5.38, .16, .2, br, skip=""); f.box(D, cx - .4, cx + .4, gy + 4.9, gy + 4.96, .16, .22, cr, skip=""); [f.box(D, cx - .1 + .1 * (k % 2) + v, cx - .06 + .1 * (k % 2) + v, gy + 5.5 + .1 * k, gy + 5.6 + .1 * k, .16, .19, br, skip="b") for k in range(4) for v in (-.06, .1)]
    q.b(0, L, -.2, .26, .0, .06, "#c9cdcc", skip="b"); q.gl(2.3, 4.7, .26, 2.6, back="#4a4f4c", sash="silver", z=.05, n=2); q.gl(4.78, 6.55, .26, 2.6, back="#2f3432", sash="silver", z=.05, n=2); q.b(2.35, 3.4, .3, 1.2, .1, .11, "#e3e9e6", skip="b"); q.b(3.5, 4.65, .3, 1.05, .1, .11, "#d9e0dd", skip="b"); q.b(4.85, 5.6, .3, .75, .1, .11, "#c9cfcc", skip="b"); q.b(6.6, L, -.1, 2.7, .0, .3, "#e6e9e8", skip="b"); q.b(3.9, 4.1, 1.5, 1.9, .1, .105, "#e8b83a", skip="b")
    W.G is None or h.rail([q.uv(2.45, .62), q.uv(6.7, .62)], .78, "#eef0ee", 1.35, 3, .05)
    # 북쪽 벽: 옅은 풀빛 세로판, 파란 처마띠, 붉은 판과 낮은 덧댄 벽
    N = n_.L; K = lambda v: N - v                                                               # v: 모서리에서 잰 거리
    n_.b(0, N, 2.95, 6.2, .0, .05, M("#c8d2c9", "vpanel"), skip="b"); n_.b(K(8.5), N + .1, 2.72, 2.95, .0, .42, "#3f7ca6", skip=""); n_.b(K(8.5), N, -.2, 2.72, .0, .05, M("#c4473f", "stucco"), skip="b"); n_.b(K(4.6), K(2.4), 1.0, 2.1, .05, .09, "#b53a34", skip="b"); [n_.w(K(a + 1.4), K(a), 3.9, 5.0, n=2, fc="#dfe2e0", gl="#6d8a94") for a in (11, 17)]; n_.b(0, K(8.5), -.2, 2.6, .0, .05, "#b9bfb8", skip="b"); [n_.b(K(a + .9), K(a), .0, 2.05, .05, .1, "#8d9698", skip="b") for a in (10, 16.5, 22)]
    # 호떡 노점: 모서리 앞에 붙은 붉은 상자(앞으로 1.85 m)
    s0, s1, zz = -.1, 1.42, 1.85; rd, bn = "#b5202a", "#7a4a40"; q.b(s0, s1, -.1, .85, .17, zz, rd, skip="d"); q.b(s0 + .06, s1 - .06, .85, 2.0, .2, zz - .08, "#3a2a22", skip=""); [q.b(a, a + .07, .85, 2.05, z_, z_ + .07, rd, skip="") for a in (s0, .62, s1 - .07) for z_ in (.17, zz - .07)]; q.b(s0, s1, 1.95, 2.1, .17, zz, rd, skip="")
    q.b(.0, .56, .68, 1.75, zz - .02, zz + .03, "#23302a", skip="b"); q.b(.66, 1.36, .05, 1.98, zz - .03, zz + .02, rd, skip="b"); q.b(.76, 1.26, .85, 1.86, zz + .02, zz + .03, "#cfd6d6", skip="b"); [q.b(.82, 1.2, v, v + .12, zz + .03, zz + .035, c, skip="b") for v, c in ((1.62, "#e9e4d2"), (1.38, "#d6c9a8"), (1.1, "#eef0ee"))]; q.let(.28, 1.58, .5, .24, "마가린", "#23302a", "#d9d23a", z=zz + .04); [q.b(.06, .5, v, v + .035, zz + .03, zz + .035, "#dfe6c9", skip="b") for v in (1.36, 1.22, 1.08, .94, .8)]
    k = [(X(s0 - .1), gy + 1.95, zz + .3), (X(s1 + .1), gy + 1.95, zz + .3), (X(s1 + .1), gy + 2.55, .2), (X(s0 - .1), gy + 2.55, .2)]; f.quad(G_, k, PL(bn)); f.quad(G_, k[::-1], PL("#4a2c26")); q.b(-.12, 1.12, 2.22, 3.08, 1.35, 1.52, "#c2336c", skip=""); q.let(.5, 2.66, 1.3, 1.1, "호떡", "#c2336c", "#ffffff", z=1.54); q.fe(s0, s1, zz); q.b(s1 - .02, s1 + .02, .95, 1.9, .5, 1.6, "#5a6a5a", skip="")
    x, z = q.uv(-.2, zz + .1); cone_(D, x, z, gy + 2.02, .17, .17, .36, PL("#e9ecef"), n=12); cone_(D, x, z, gy + 2.12, .175, .175, .08, PL("#c8303a"), n=12); cone_(D, x, z, gy + 2.25, .175, .175, .06, PL("#2a56a8"), n=12); x, z = q.uv(-.22, 1.3); cone_(D, x, z, gy + 1.2, .1, .1, .75, PL("#2a2c2e"), n=9)
    # 노점의 북쪽 옆: 노란 나무 창과 밤색 차양
    n_.b(K(2.3), K(0), -.1, 1.0, .0, .22, "#b5202a", skip="d"); a_, b_ = K(2.3), K(-1.75); n_.b(a_, b_, .98, 1.05, -.05, .3, "#8f2a28", skip=""); [n_.b(K(v) - .07, K(v), 1.0, 2.05, .02, .12, "#8a5a34", skip="") for v in (2.23, 1.4, .55, -.3, -1.0, -1.68)]; [n_.b(K(v) - .72, K(v) - .05, 1.12, 1.9, .03, .06, c, skip="") for v, c in ((1.5, "#e0b84a"), (.65, "#d9d2b8"), (-.2, "#e0b84a"), (-.95, "#5a4a3a"))]; n_.b(K(-1.76), K(-.02), .9, 1.05, -.1, .1, "#b5202a", skip="")
    X2 = lambda v: n_.X(K(v) * 100); k = [(X2(2.5), gy + 1.98, .85), (X2(-2.0), gy + 1.98, .85), (X2(-2.0), gy + 2.55, .04), (X2(2.5), gy + 2.55, .04)]; n_.f.quad(G_, k, PL("#7a4f46")); n_.f.quad(G_, k[::-1], PL("#4a2c26")); n_.fence(K(2.3), K(-1.85), .25, gy - .3, gy + 2)
    x, z = n_.uv(K(3.1), .35); disc(D, Fr((x, z), n_.f.t, n_.f.n), 0, gy + 1.75, .2, .0, PL("#c9cccc"), 12); D.beam(V(*(lambda c: (c[0], gy + 1.9, c[1]))(n_.uv(K(3.1), .05))), V(x, gy + 1.8, z), .04, .04, PL("#2a2c2e"))

def top_(h):
    """탑 포인트: 잿빛 단층, 흰 간판과 줄무늬 차양, 앞에 놓은 옷 매대와 큰 판 둘"""
    p = G.TOP; q, _, gy = upS(h, p, 5.75, ("#c9cec8", "stucco"), [mid(p[0], p[1])], side=("#c6cbc4", "stucco"), par=.25, capcol="#b9beb7", roof="#8f9a92"); L = q.L; S = lambda v: v - 6.85; D = h.W.D
    q.b(S(7.0), S(11.45), 3.68, 4.85, .0, .22, "#eceeef", skip=""); [q.ch(x, 4.24, .5, .62, c, "#eceeef", "#1f2124", z=.24) if hasattr(q, "ch") else q.let(x, 4.24, .72, 1.0, c, "#eceeef", "#1f2124", z=.24) for x, c in zip((S(8.55), S(9.25), S(9.8), S(10.35)), "탑포인트")]
    q.aw(0, L, 3.02, 3.6, .85, "#e6e8ea", stripe="#4a5058", fall=.16); q.b(0, L, 2.72, 3.0, .0, .14, "#d9dcd9", skip=""); q.b(0, L, -.2, .18, .0, .1, "#b9b8b0", skip="d")
    q.b(0, .22, .1, 2.75, .0, .14, "#dfe2e0", skip="b"); q.b(.3, 1.2, .2, 2.65, .0, .04, "#dfe2df", skip="b"); q.gl(1.3, 3.0, .2, 2.65, back="#5a4a3a", sash="silver", z=.05, n=2); q.gl(3.1, 4.4, .2, 2.65, back="#6a5a48", sash="silver", z=.05)
    [q.b(a, b, c, d, .1, .108, e, skip="b") for a, b, c, d, e in ((.36, 1.12, 2.05, 2.55, "#b5343a"), (.36, 1.12, 1.5, 1.95, "#5f9fc6"), (.4, 1.1, .9, 1.4, "#e9e6dc"), (1.4, 1.85, 1.55, 2.0, "#eef0ee"), (1.95, 2.4, 1.7, 2.1, "#eef0ee"), (2.45, 2.9, 1.5, 2.05, "#eef0ee"), (1.5, 2.0, 1.1, 1.45, "#eef0ee"), (3.15, 3.6, 1.95, 2.5, "#b5343a"), (3.68, 3.95, 2.0, 2.4, "#eef0ee"), (4.0, 4.36, 1.9, 2.5, "#b5343a"))]
    q.b(.35, 2.95, .1, .82, .75, 1.55, "#3f6f94", skip="d"); q.b(.3, 3.0, .8, .86, .7, 1.6, "#5a8ab0", skip=""); rg = np.random.default_rng(4); [q.b(a, a + .36, .86, .86 + rg.uniform(.08, .2), .8 + .36 * j, 1.12 + .36 * j, ("#e6e8ea", "#c9cfd6", "#5a6a86", "#d9d2c6")[int(rg.integers(4))], skip="") for a in np.arange(.4, 2.6, .42) for j in (0, 1)]; q.fe(.3, 3.0, 1.6, -.3, 1.1); q.fe(.3, 4.5, .7)
    for a in (3.35, 4.0): X = q.X(a * 100); k = [(X - .3, gy + .1, 1.15), (X + .3, gy + .1, 1.15), (X + .3, gy + 1.85, .72), (X - .3, gy + 1.85, .72)]; q.f.quad(D, k, PL("#d6cda6")); q.f.quad(D, k[::-1], PL("#a89f7c")); [q.f.quad(D, [(X + u, gy + v, 1.165 - (v - .1) * .2457), (X + u + .05, gy + v, 1.165 - (v - .1) * .2457), (X + u + .05, gy + v + .3, 1.165 - (v + .2) * .2457), (X + u, gy + v + .3, 1.165 - (v + .2) * .2457)], PL("#3a3a34")) for u in (-.12, .1) for v in (.3, .75, 1.2)]
    q.fe(3.0, 4.35, 1.2, -.3, 2.0); q.b(4.42, L, .1, 2.6, .0, .06, "#2f2624", skip="b"); q.b(4.35, 4.62, .0, .8, .4, 1.0, "#33373a", skip="")

def gim(h):
    """김밥천국이 든 붉은벽돌 3층"""
    p = G.GIM; bk = ("#7f3d31", "brick"); q, (n_,), gy = upS(h, p, 9.75, bk, [mid(p[0], p[1]), mid(p[3], p[0])], side=("#d3dbe0", "stucco"), par=.3, capcol="#6a3228", roof="#9aa09a"); L = q.L; S = lambda v: v - 11.5; D = h.W.D
    for a, b in ((.32, 1.28), (1.62, 2.62)): q.w(a, b, 6.95, 8.85, n=1, fc="#4a3a34", gl="#4d6a72", sill="#5a2c24", bar=.07); q.b(a + .06, b - .06, 6.95, 7.3, .05, .06, "#5f7f86", skip="b"); q.w(a, b, 4.25, 6.1, n=1, fc="#4a3a34", gl="#5f5a44", sill="#5a2c24", bar=.07); q.b(a + .08, b - .08, 4.35, 6.0, .02, .03, "#cdbb5a", skip="b")
    q.let(2.12, 5.62, .86, .42, "전당포", "#cdbb5a", "#7a3a1c", z=.04); [q.b(.0, L, v, v + .1, .0, .06, "#6a3228", skip="b") for v in (6.45, 9.3)]; blade(q, .16, .12, .82, 3.8, 6.75, "김밥천국", "#e2562a", "#ffe9b0")
    # 옆(북쪽) 흰 칠 벽의 작은 창
    N = n_.L; [n_.w(N - a - .75, N - a, 7.2, 8.7, n=2, fc="#dfe3e4", gl="#5f7886", bar=.05) for a in (1.6, 4.2)]; n_.b(0, N, 5.9, 9.75, .0, .03, M("#d6dee4", "stucco"), skip="b")

def red4(h):
    """붉은벽돌 4층: 닥터기타·K뷰티협회·역마차 커피숍·컴퓨터마트·흑용마크사, 왼쪽 아래는 김밥천국"""
    p = G.RED4; bk = ("#7a392e", "brick"); q, (n_,), gy = upS(h, p, 13.9, bk, [mid(p[0], p[1]), mid(p[3], p[0])], side=("#c9d3c0", "stucco"), par=.3, capcol="#5a2620", roof="#8f9a92"); L = q.L; S = lambda v: v - 14.45; D, G_ = h.W.D, h.W.G
    q.b(0, L, 13.05, 14.2, .0, .12, M("#a82f28", "stucco"), skip=""); q.b(S(15.0), S(23.4), 11.75, 13.2, .1, .3, "#e9ecee", skip=""); q.let(S(17.6), 12.45, 2.5, 1.0, "닥터 기타", "#e9ecee", "#2a2c30", z=.315); q.let(S(21.5), 12.45, 2.7, 1.0, "레코딩 닥터", "#e9ecee", "#2a2c30", z=.315)
    for c, k in ((S(15.8), 0), (S(19.55), 1)): f = q.f; X = q.X(c * 100); (disc(D, f, X, gy + 12.75, .2, .312, PL("#2a2c30"), 14), disc(D, f, X, gy + 12.42, .27, .312, PL("#2a2c30"), 14)) if not k else (disc(D, f, X, gy + 12.7, .27, .312, PL("#2a2c30"), 14), f.box(D, X - .05, X + .05, gy + 12.1, gy + 12.6, .3, .315, PL("#2a2c30"), skip="b"))
    for a in (15.5, 17.4, 19.3, 21.2, 22.9)[:4]: q.w(S(a), S(a + 1.25), 9.95, 11.55, n=2, fc="#e6e8e6", gl="#6d8a94", sill="#5a2620", bar=.06)
    q.w(S(22.75), S(23.45), 9.95, 11.55, n=1, fc="#3a3230", gl="#2f3a40"); q.b(S(15.2), S(23.3), 8.75, 9.8, .0, .3, "#1f2123", skip=""); q.fr(S(15.2), S(23.3), 8.75, 9.8, "#d9d2b8", w=.05, z=.28, d=.05); q.let(S(18.9), 9.3, 4.6, .62, "국제 K뷰티협회", "#1f2123", "#e9e4c9", z=.32); q.let(S(21.9), 9.3, 2.6, .5, "K-Beauty NEWS", "#1f2123", "#e0b83a", z=.32); disc(D, q.f, q.X(S(15.75) * 100), gy + 9.28, .26, .32, PL("#d9a62c"), 14)
    q.w(S(15.5), S(18.4), 7.05, 8.4, n=2, fc="#2a2423", gl="#3a4a50", bar=.07); q.w(S(18.9), S(22.5), 6.85, 8.6, n=4, fc="#e6e8e6", gl="#5a6a6a", bar=.07); [q.b(S(18.98 + .9 * k), S(18.98 + .9 * k + .74), 6.95, 8.5, .03, .045, "#8fc9b4" if k % 2 == 0 else "#a8465a", skip="b") for k in range(4)]; q.w(S(22.75), S(23.45), 6.9, 8.4, n=1, fc="#3a3230", gl="#2f3a40")
    q.b(S(14.7), S(23.6), 5.55, 6.65, .0, .34, "#3f8c92", skip=""); q.let(S(18.9), 6.1, 4.3, .82, "역마차 커피숍", "#3f8c92", "#e6f0ee", z=.355); q.let(S(22.5), 6.1, 1.5, .5, "coffee", "#3f8c92", "#e6f0ee", z=.355); q.fr(S(14.7), S(23.6), 5.55, 6.65, "#5fa6aa", w=.05, z=.32, d=.05)
    [q.w(S(a), S(a + 1.9), 4.05, 5.4, n=2, fc="#3a2c28", gl="#4a4a40", bar=.07) for a in (16.4, 18.9, 21.4)]; q.b(S(16.5), S(23.6), 3.88, 3.98, .0, .75, "#8f918c", skip=""); [q.acu(S(a), 3.98, z=.25, w=.85) for a in (18.4, 20.0, 21.2)]; q.acu(S(16.6), 3.98, z=.25, w=.85); q.acu(S(16.6), 4.66, z=.25, w=.85)
    blade(q, S(14.75), .15, .95, 8.9, 12.0, "국제K뷰티협회", "#e6e9ee", "#33519a"); blade(q, S(14.75), .15, .9, 5.7, 8.7, "역마차커피숍", "#2a7a5c", "#e9f2ea")
    # 1층: 김밥천국 간판(붉은벽돌 3층 앞까지), 초록 작은 간판, 컴퓨터마트, 흑용마크사
    a0, a1 = S(11.75), S(15.55); q.b(a0, a1, 2.62, 3.78, .05, .62, "#d8442a", skip=""); q.b(a0, a1, 2.62, 2.84, .62, .63, "#e8b02c", skip="b"); q.b(a0 + .02, a0 + .5, 2.9, 3.72, .62, .63, "#e8a02c", skip="b"); q.let((a0 + a1) / 2 + .15, 3.32, 2.3, .72, "김밥천국", "#d8442a", "#ffd86a", z=.64)
    q.b(a0, a1, .0, 2.62, .0, .05, "#6a3a30", skip="b"); q.b(S(11.55), S(12.1), .1, 2.5, .05, .1, "#33292a", skip="b"); q.b(S(11.62), S(12.02), 1.35, 1.95, .1, .11, "#c83a3a", skip="b"); [q.gl(S(a), S(b), .12, 2.5, back=c, sash="silver", z=.06) for a, b, c in ((12.2, 12.75, "#8a6a4a"), (12.8, 13.65, "#a8382c"), (13.7, 14.6, "#a8382c"), (14.7, 15.4, "#7a2c28"))]
    [q.b(S(a), S(b), c, d, .12, .128, e, skip="b") for a, b, c, d, e in ((12.25, 12.7, .3, 2.3, "#e6e2d6"), (12.9, 13.55, 1.75, 2.35, "#3a4a9a"), (12.9, 13.55, 1.2, 1.7, "#e9e6e2"), (13.8, 14.5, 1.3, 1.75, "#7fa9d6"), (12.9, 13.55, .3, 1.1, "#c8403a"), (13.8, 14.5, .3, 1.2, "#c8403a"), (14.78, 15.3, .3, 2.3, "#b52f33"))]; q.let(S(15.04), 1.35, .5, 1.7, "김밥전문점", "#b52f33", "#f2e6d6", z=.135, vertical=True); [q.b(S(12.95), S(13.5), .35 + .13 * k, .41 + .13 * k, .128, .132, "#f0d9c9", skip="b") for k in range(6)]; [q.b(S(13.85), S(14.45), .35 + .13 * k, .41 + .13 * k, .128, .132, "#f0d9c9", skip="b") for k in range(6)]
    q.b(S(15.65), S(15.95), .0, 3.9, .0, .25, "#d9dcd9", skip="b"); q.b(S(15.95), S(17.1), 2.62, 3.86, .1, .4, "#1f5a46", skip=""); q.let(S(16.52), 3.5, .95, .32, "역마차", "#1f5a46", "#eef2ea", z=.42); q.let(S(16.52), 3.1, .95, .32, "커피숍", "#1f5a46", "#eef2ea", z=.42)
    q.b(S(17.2), S(20.85), 2.62, 3.86, .1, .4, "#eef0f4", skip=""); q.b(S(17.2), S(20.85), 2.62, 3.12, .4, .41, "#33408f", skip="b"); q.let(S(19.2), 3.5, 2.7, .62, "컴퓨터마트", "#eef0f4", "#1f2f6a", z=.42); q.let(S(19.0), 2.9, 3.3, .3, "휴대폰 할인매장 전시장", "#33408f", "#ffffff", z=.425); q.b(S(20.92), S(23.75), 2.62, 3.9, .1, .42, "#d9a02c", skip=""); q.let(S(22.33), 3.3, 2.7, .8, "흑용마크사", "#d9a02c", "#2a1f14", z=.44)
    q.b(S(16.0), S(17.0), .05, 2.6, .0, .05, "#1f2224", skip="b"); q.b(S(16.1), S(16.55), .1, 2.2, .05, .1, "#2f3a3a", skip="b"); q.b(S(16.65), S(17.0), .1, 2.3, .05, .3, "#e6e8e8", skip=""); q.gl(S(17.2), S(18.6), .15, 2.5, back="#8a8478", sash="silver", z=.05, n=2); q.gl(S(18.7), S(20.8), .15, 2.5, back="#3a4238", sash="silver", z=.05, n=2); q.gl(S(20.95), S(22.3), .15, 2.4, back="#5a3a34", sash="silver", z=.05, n=2); q.gl(S(22.4), S(23.7), .15, 2.4, back="#4a3634", sash="silver", z=.05, n=2)
    [q.b(S(a), S(a) + .4, c, c + .5, .11, .115, e, skip="b") for a, c, e in ((17.3, 1.4, "#e9e6e2"), (17.9, 1.5, "#4a6ab0"), (18.0, .5, "#d9d2c6"), (18.9, 1.3, "#e6e8ea"), (19.5, 1.4, "#c8403a"), (21.1, .5, "#a8323a"), (21.7, 1.2, "#d9b04a"), (22.6, .5, "#9a3038"))]; rg = np.random.default_rng(6); [q.b(S(a), S(a) + .28, .05, .05 + v, .35, .75, c, skip="") for a, v, c in ((20.6, 1.0, "#23262a"), (16.95, .9, "#eef0ee"), (19.6, .8, "#eef0f2"))]; q.b(S(21.3), S(22.6), .35, .75, .5, 1.1, "#b57a86", skip=""); q.fe(S(16), S(23.7), .5, -.3, 1.2)
    # 북쪽 옆벽(김밥천국 지붕 위로 보이는 옅은 풀빛 벽과 비스듬한 지붕)
    N = n_.L; n_.b(0, N - .5, 9.6, 14.18, .0, .04, M("#ccd6c4", "stucco"), skip="b"); n_.w(N - 7.2, N - 6.2, 10.8, 12.0, n=2, fc="#8f9a92", gl="#5a6a6a"); n_.b(N - .5, N, 9.6, 14.2, .0, .1, M(*bk), skip="b"); X = lambda v: n_.X((N - v) * 100); [n_.f.box(D, *sorted((X(8), X(N))), gy + 12.6, gy + 12.9, -.2, .5, PL("#2f6a86"), skip="")]

def blk5(h):
    """5층: 아래는 노출 시멘트 2층과 전당포·사진관, 위는 검은 유리벽, 남쪽 옆은 붉은 타일"""
    p = G.BLK5; dk = ("#33363c", "plain"); q, (s_,), gy = upS(h, p, 17.6, dk, [mid(p[0], p[1]), mid(p[1], p[2])], side=("#b9b2a6", "stucco"), par=.3, capcol="#4a4d52", roof="#8f9390"); L = q.L; D, G_ = h.W.D, h.W.G; R = L / 6.75; S = lambda v: v * R; cm = M("#bdbdb5", "stucco"); al = "#80858a"
    # 검은 유리벽과 알루미늄 살
    for a in (0, 1.5, 2.95, 4.62, 6.4): q.b(S(a), S(a) + .09, 10.6, 17.85, .0, .14, al, skip="b")
    for v in (10.75, 11.75, 13.05, 14.1, 15.2, 16.4, 17.75): q.b(0, S(6.5), v, v + .08, .0, .12, al, skip="b")
    [q.b(S(a), S(b), c, d, .02, .035, "#8fa0aa", skip="b") for a, b, c, d in ((3.05, 3.8, 15.0 - .35, 15.1), (3.85, 4.55, 14.6, 15.1), (4.7, 6.3, 16.0, 16.38), (4.7, 5.5, 11.35, 11.72), (5.6, 6.3, 11.35, 11.72), (3.05, 4.5, 11.3, 11.7))]; q.b(S(.72), S(.72) + .07, 11.8, 14.1, .0, .1, al, skip="b"); D.beam(q.f.p(q.X(S(.65) * 100), gy + 14.0, .16), q.f.p(q.X(S(1.45) * 100), gy + 10.8, .16), .06, .06, PL(al))
    # 노란 간판, 창과 붙인 글씨, 전당포
    q.b(S(-.05), S(6.45), 8.65, 10.6, .1, .34, "#e8dc1c", skip=""); [q.let(S(x), 9.82, 1.75, 1.75, c, "#e8dc1c", "#1f1f1a", z=.355) for x, c in zip((1.0, 2.55, 4.05, 5.45), "인천인력")]; q.b(0, S(6.6), 6.75, 8.65, .0, .05, "#4a4a48", skip="b"); [q.w(S(a), S(b), 7.75, 8.55, n=1, fc="#6a6c6c", gl=c, bar=.05) for a, b, c in ((.3, 1.0, "#4a4f50"), (1.1, 1.7, "#17181a"), (1.9, 3.3, "#6d7478"), (3.45, 4.1, "#5a6064"), (4.2, 4.9, "#7f9fb5"), (5.0, 6.1, "#6a8fae"))]
    q.b(S(.2), S(4.9), 6.95, 7.62, .05, .09, "#3f4144", skip="b"); [q.let(S(x), 7.28, .72, .78, c, "#3f4144", k, z=.1) for x, c, k in zip((.62, 1.22, 1.85, 2.65, 3.4, 4.05), "파출부대모집", ("#dfe3f2",) * 3 + ("#f2d6d6",) * 3)]; q.acu(S(5.1), 7.0, z=.35, w=1.0)
    q.b(0, L, -.3, 6.8, .0, .07, cm, skip="b"); q.b(S(-.1), S(5.55), 5.72, 6.78, .08, .3, "#2a2d31", skip=""); q.fr(S(-.1), S(5.55), 5.72, 6.78, "#c9cccc", w=.05, z=.28, d=.05); [q.let(S(x), 6.25, 1.35, 1.3, c, "#2a2d31", "#eef0ee", z=.32) for x, c in zip((1.45, 2.65, 3.85), "전당포")]; q.let(S(5.05), 6.25, .55, 1.0, "대부", "#2a2d31", "#eef0ee", z=.32, vertical=True)
    q.b(S(.3), S(5.5), 5.5, 5.72, .05, .45, "#2a3a8f", skip=""); q.b(S(1.0), S(5.6), 3.85, 5.5, .07, .09, "#34302c", skip="b"); [q.w(S(a), S(b), 3.95, 5.4, n=n, fc="#2f2c2a", gl=c, z=.08, bar=.07) for a, b, n, c in ((1.05, 3.2, 3, "#6a6a64"), (3.4, 5.55, 1, "#6d7470"))]; q.b(S(1.2), S(2.8), 4.4, 4.95, .14, .2, "#23292b", skip=""); q.let(S(2.1), 4.67, 1.1, .48, "전당포", "#23292b", "#e6e8e6", z=.215); q.b(S(4.6), S(5.5), 4.02, 4.4, .1, .12, "#2f4a44", skip="b"); q.let(S(5.05), 4.2, .85, .4, "전당포", "#2f4a44", "#e6efe9", z=.13); q.acu(S(1.0), 3.5, z=.2, w=1.05)
    # 1층: 사진 잘 찍는 집, 왼쪽 좁은 문
    q.b(S(1.35), S(6.75), 2.72, 3.75, .07, .16, M("#c6c5bd", "stucco"), skip=""); q.let(S(3.55), 3.28, 2.3, .42, "사진 잘 찍는 집", "#c6c5bd", "#23252a", z=.175); q.b(S(2.02), S(2.4), 3.16, 3.42, .16, .18, "#33529a", skip="b"); disc(D, q.f, q.X(S(2.21) * 100), gy + 3.29, .09, .185, PL("#c6c5bd"), 10); q.b(S(1.55), S(5.4), 2.55, 2.74, .07, .3, "#8f9498", skip="")
    q.gl(S(2.0), S(2.95), .15, 2.5, back="#a9c9c4", z=.08); q.gl(S(3.0), S(4.9), .15, 2.5, back="#5a6462", z=.08, n=2); q.gl(S(4.95), S(5.4), .15, 2.5, back="#2f3436", z=.08); q.b(S(5.0), S(5.36), .7, 1.15, .14, .15, "#dfe6f0", skip="b"); q.b(S(2.05), S(2.9), .2, 2.4, .13, .135, "#c3dedb", skip="b"); q.b(S(3.1), S(3.5), .3, 1.7, .13, .14, "#e6e8e6", skip="b"); q.b(S(1.3), S(5.6), -.2, .12, .0, .4, M("#a8876c", "stone"), skip="d"); q.b(S(5.45), S(6.3), -.1, 2.7, .07, .2, M("#c3c3bb", "stucco"), skip="b")
    q.b(S(.05), S(1.2), .05, 2.55, .07, .1, "#1d1e20", skip="b"); q.b(S(.25), S(1.05), .1, 2.0, .1, .14, "#3f4346", skip="b"); q.b(S(.35), S(.75), 1.0, 1.5, .14, .15, "#e9e6e2", skip="b"); q.b(S(.35), S(.75), 1.6, 1.95, .14, .15, "#d9dcd8", skip="b"); q.b(S(.1), S(1.15), 2.3, 2.78, .1, .24, "#2a2c2e", skip=""); q.let(S(.62), 2.54, .9, .4, "전당포", "#2a2c2e", "#e6e8e6", z=.255)
    # 모서리: 콘크리트 전봇대와 얽힌 줄, 푸른 둥근 차양, 배전함·흰 굴뚝, 붉은 타일
    x, z = q.uv(L + .1, .35); cone_(G_, x, z, gy - .1, .17, .12, 11.5, PL("#b5b3aa"), n=10); h.W.fences.append([round(x, 2), round(z, 2), .2, round(gy - .3, 2), round(gy + 2.5, 2)]); rg = np.random.default_rng(12); [D.beam(V(x + rg.uniform(-.16, .16), gy + a, z + rg.uniform(-.16, .16)), V(x + rg.uniform(-.2, .2), gy + a + 1.6, z + rg.uniform(-.2, .2)), .05, .05, PL(c)) for a in np.arange(3.4, 10, .5) for c in ("#c9cbc9", "#2a2b2d", "#a9aca9")]
    n = 6; M_ = s_.L; X2 = lambda v: s_.X(v * 100); arc = [(.95 * math.sin(k * math.pi / 2 / n), .42 * math.cos(k * math.pi / 2 / n)) for k in range(n + 1)]; bl = PL("#5f8aa3")
    for (u, v), (u2, v2) in zip(arc, arc[1:]): k = [(X2(-.9), gy + 2.6 + v2, u2 + .1), (X2(2.0), gy + 2.6 + v2, u2 + .1), (X2(2.0), gy + 2.6 + v, u + .1), (X2(-.9), gy + 2.6 + v, u + .1)]; s_.f.quad(D, k, bl); s_.f.quad(D, k[::-1], shade(bl, .2))
    tl = M("#a5482f", "tile" if 0 else "brick"); pk = M("#b98077", "stucco"); s_.b(0, M_, 11.4, 17.6, .0, .04, pk, skip="b"); s_.b(0, M_, 2.95, 11.4, .0, .3, tl, skip=""); s_.b(1.55, M_, 3.95, 11.2, .3, .55, tl, skip=""); s_.b(0, M_, -.3, 2.95, .0, .04, tl, skip="b")
    [s_.b(a, a + .02, 3.0, 11.3, z_, z_ + .008, "#c9866a", skip="b") for z_, r in ((.55, np.arange(1.75, M_, .4)),) for a in r]; [s_.b(1.55, M_, v, v + .02, .55, .558, "#c9866a", skip="b") for v in np.arange(4.2, 11.2, .4)]
    dkw = lambda a, b, y0, y1, n, z: (s_.b(a, b, y0, y1, z, z + .02, "#26282b", skip="b"), [s_.b(a + (b - a) * k / n - .025, a + (b - a) * k / n + .025, y0, y1, z + .02, z + .05, "#4a4a48", skip="b") for k in range(1, n)], [s_.b(a + (b - a) * (k + .08) / n, a + (b - a) * (k + .92) / n, y0 + .06, y1 - .06, z + .02, z + .026, "#33393d" if (k + int(y0)) % 3 else "#454c50", skip="b") for k in range(n)], s_.b(a - .05, b + .05, y0 - .1, y0, z, z + .1, "#8f3f2c", skip="b"))
    for y0, y1 in ((4.5, 6.2), (7.6, 9.4)): dkw(2.5, 7.6, y0, y1, 5, .55); dkw(8.4, M_ - .5, y0, y1, 5, .55); dkw(.35, 1.2, y0 - .1, y1 + .1, 1, .3)
    for y0, y1 in ((12.1, 13.6), (15.0, 16.5)): [dkw(a, b, y0, y1, k, .04) for a, b, k in ((.4, 1.5, 1), (2.4, 6.6, 4), (7.4, 11.0, 4), (11.7, M_ - .4, 1))]
    s_.b(1.7, M_ - .1, 3.0, 3.85, .3, .7, "#23262a", skip=""); s_.let(3.9, 3.42, 3.4, .72, "대흥땅콩", "#23262a", "#e9ecee", z=.72); s_.let(6.9, 3.42, 2.2, .62, "공판장", "#23262a", "#e0b83a", z=.72); s_.aw(1.6, M_, 2.42, 2.92, .95, "#e6d9a0", stripe="#c99a3a", fall=.12)
    [s_.shut(a, b, .02, 2.45, "#c9c9c4", col="#c9cac6") for a, b in ((2.3, 5.4), (5.7, 8.4), (8.7, 11.2), (11.5, M_ - .2))]; s_.b(1.45, 2.2, -.3, 2.95, .04, .16, tl, skip="b"); s_.b(.05, .6, .1, 2.3, .04, .3, "#33373a", skip=""); s_.b(.65, 1.0, .9, 2.2, .04, .24, "#4a4a44", skip=""); s_.b(.7, .95, .3, .8, .04, .2, "#d6b04a", skip=""); s_.b(1.05, 1.3, .1, 2.4, .04, .16, "#8f8a80", skip=""); D.beam(s_.f.p(X2(1.2), gy + 1.4, .5), s_.f.p(X2(1.5), gy + 2.7, .5), .16, .16, PL("#dfe2e2")); D.beam(s_.f.p(X2(1.5), gy + 2.7, .5), s_.f.p(X2(2.1), gy + 3.0, .4), .15, .15, PL("#dfe2e2")); s_.fe(0, M_, .1)
    c = np.array(s_.uv(.4, 1.35)); g = h.gy(*c); f = Fr(tuple(c), unit((-.5, .86)) if 0 else s_.f.t, s_.f.n)                                     # 노란 '사진' 세움판
    for sg in (-1, 1): k = [(-.3, g, sg * .32), (.3, g, sg * .32), (.3, g + .95, sg * .03), (-.3, g + .95, sg * .03)]; f.quad(D, k if sg > 0 else k[::-1], PL("#e0a81c")); f.quad(D, k[::-1] if sg > 0 else k, PL("#b98a18"))
    k = [(-.24, g + .42, .20), (.24, g + .42, .20)]; h.W.sign(Fr(tuple(c + f.n * .21), f.t, f.n), 0, g + .6, .0, .58, .42, "사진", ("#e0a81c", "#2a2418"), bare=True); h.W.fences.append([round(float(c[0]), 2), round(float(c[1]), 2), .34, round(g - .3, 2), round(g + 1, 2)])

def annex(h):
    """백화점 덧집: 흰 판 벽(6 m), 서쪽은 담 위 쇠틀과 바깥기계들, 남쪽 문과 쇠계단, 초록·붉은 차양"""
    W, G_, D = h.W, h.W.G, h.W.D; y = .82; xs = 1246.4; wp = M("#dcdfdc", "vpanel"); cc = M("#c3c9cc", "stucco"); st = PL("#8d9399"); z0, z1 = 35.4, 41.8; x0, x1 = 1241.8, 1253.4
    s = Fr(((x0 + x1) / 2, z1), np.array([1., 0.]), np.array([0., 1.])); X = lambda x: x - (x0 + x1) / 2; w = Fr((x0, (z0 + z1) / 2), np.array([0., 1.]), np.array([-1., 0.])); wl = (z1 - z0) / 2
    # 담(2.3 m)과 바닥
    s.box(G_, X(x0), X(xs), y - .3, y + 2.3, -.25, .0, M("#d9dcd8", "stucco"), skip=""); s.box(G_, X(x0) - .05, X(x1) + .05, y - .3, y + .95, -.2, .12, cc, skip=""); w.box(G_, -wl, wl, y - .3, y + 2.3, -.25, .0, M("#d9dcd8", "stucco"), skip=""); w.box(G_, -wl, wl, y - .3, y + .95, -.2, .12, cc, skip=""); G_.quad(V(x0, y + 2.2, z0), V(x0, y + 2.2, z1), V(xs, y + 2.2, z1), V(xs, y + 2.2, z0), M("#a9aba6", "stucco"))
    # 흰 판 집
    for f, L in (fr_((xs, z1), (x1, z1), (0, 1)), fr_((x1, z1), (x1, z0), (1, 0)), fr_((x1, z0), (xs, z0), (0, -1)), fr_((xs, z0), (xs, z1), (-1, 0))): f.box(G_, -L / 2, L / 2, y - .3, y + 6.0, -.2, .0, wp, skip=""); f.box(D, -L / 2 - .06, L / 2 + .06, y + 6.0, y + 6.14, -.3, .06, PL("#2f6f9a"), skip="")
    f, L = fr_((xs, z0), (x1, z0), (0, -1)); G_.quad(V(xs, y + 6.0, z0), V(xs, y + 6.0, z1), V(x1, y + 6.0, z1), V(x1, y + 6.0, z0), M("#7fb2cc", "panel"))
    # 쇠틀과 가로대, 바깥기계
    for x, z in ((x0 + .2, z0 + .2), (x0 + .2, z1 - .2), (xs - .5, z1 - .2), (x0 + .2, (z0 + z1) / 2)): D.beam(V(x, y + 2.2, z), V(x, y + 5.7, z), .26, .26, st)
    for a, b in (((x0 + .2, z0 + .2), (x0 + .2, z1 - .2)), ((x0 + .2, z1 - .2), (xs, z1 - .2)), ((x0 + .2, z0 + .2), (xs, z0 + .2)), ((x0 + .2, (z0 + z1) / 2), (xs, (z0 + z1) / 2))): D.beam(V(a[0], y + 5.62, a[1]), V(b[0], y + 5.62, b[1]), .24, .24, st)
    for v in (2.75, 3.2, 3.65): D.beam(V(x0 + .1, y + v, z0 + .2), V(x0 + .1, y + v, z1 - .1), .05, .05, st); D.beam(V(x0 + .1, y + v, z1 - .1), V(xs, y + v, z1 - .1), .05, .05, st)
    un = lambda x, z, lx, lz: (G_.cbox((x, y + 3.35, z), (lx, 1.75, lz), M("#dcdfdf", "stucco")), [D.cbox((x + sx * (lx / 2 + .01) if sx else x + k * lx * .24, y + 3.35, z + sz * (lz / 2 + .01) if sz else z + k * lz * .24), (.012 if sx else lx * .38, 1.0, .012 if sz else lz * .38), PL("#2a2e30")) for sx, sz in ((-1, 0), (0, 1)) for k in (-1, 1)], [D.cbox((x + sx * (lx / 2 + .02) if sx else x, y + 2.95 + .16 * j, z + sz * (lz / 2 + .02) if sz else z), (.012 if sx else lx * .88, .02, .012 if sz else lz * .88), PL("#b9bdbd")) for sx, sz in ((-1, 0), (0, 1)) for j in range(6)])
    for z in (36.4, 37.75, 39.1, 40.6): un(1243.1, z, .8, 1.2)
    un(1245.2, 40.8, 1.1, .8); [D.cbox((1243.1, y + 2.36, z), (.9, .22, 1.3), PL("#8f9498")) for z in (36.4, 37.75, 39.1, 40.6)]; cone_(D, 1245.0, 36.2, y + 2.2, .14, .14, 3.6, PL("#dfe2e2"), n=10); cone_(D, 1245.0, 36.2, y + 5.8, .24, .06, .3, PL("#c9cccc"), n=10)
    x, z = 1244.6, 41.5; D.beam(V(x, y + 5.6, z), V(x, y + 4.7, z), .05, .05, st); f = Fr((x, z), unit((.9, -.44)), unit((.44, .9))); disc(D, f, 0, y + 4.55, .36, .1, PL("#d9dcdc"), 16); disc(D, Fr((x, z), -f.t, -f.n), 0, y + 4.55, .36, -.09, PL("#c3c7c7"), 16); D.beam(f.p(0, y + 4.3, .1), f.p(0, y + 4.55, .5), .03, .03, st)
    # 문과 쇠계단, 환기창, 전단 자국
    s.box(D, X(1249.0), X(1249.8), y + 1.55, y + 3.65, .0, .06, PL("#e9ebe9"), skip="b"); [s.box(D, X(a), X(b), y + c, y + d, .05, .08, PL("#b9bdbb"), skip="b") for a, b, c, d in ((1248.95, 1249.0, 1.5, 3.7), (1249.8, 1249.85, 1.5, 3.7), (1248.95, 1249.85, 3.65, 3.72))]; s.box(D, X(1249.15), X(1249.6), y + 2.95, y + 3.12, .06, .07, PL("#e0c93a"), skip="b"); s.box(D, X(1249.15), X(1249.6), y + 2.72, y + 2.92, .06, .07, PL("#eef0ee"), skip="b"); s.box(D, X(1249.66), X(1249.74), y + 2.45, y + 2.55, .06, .11, PL("#8f9496"), skip="")
    s.box(D, X(1248.8), X(1250.1), y + 1.42, y + 1.5, .1, 1.05, PL("#a9aeb0"), skip=""); [s.box(D, X(1250.1 + .25 * k), X(1250.38 + .25 * k), y + 1.24 - .2 * k, y + 1.29 - .2 * k, .15, 1.0, PL("#a9aeb0"), skip="") for k in range(6)]; [D.beam(s.p(X(1250.1), y + 1.36, v), s.p(X(1251.6), y + .1, v), .07, .14, PL("#c3c7c8")) for v in (.14, 1.02)]; wh_ = PL("#d9dcdc")
    [D.beam(s.p(X(a), y + 1.5, 1.02), s.p(X(a), y + 2.45, 1.02), .04, .04, wh_) for a in (1248.85, 1249.5, 1250.1)]; [D.beam(s.p(X(1248.85), y + v, 1.02), s.p(X(1250.1), y + v, 1.02), .04, .04, wh_) for v in (1.98, 2.45)]; [D.beam(s.p(X(1250.1), y + v, 1.02), s.p(X(1251.6), y + v - 1.26, 1.02), .04, .04, wh_) for v in (1.98, 2.45)]; D.beam(s.p(X(1251.6), y + .1, 1.02), s.p(X(1251.6), y + 1.2, 1.02), .04, .04, wh_); [D.beam(s.p(X(1248.85), y + .1, v), s.p(X(1248.85), y + 1.45, v), .05, .05, PL("#a9aeb0")) for v in (.15, 1.0)]
    s.box(D, X(1251.5), X(1252.8), y + 3.3, y + 4.25, .0, .05, PL("#3a3f42"), skip="b"); [s.box(D, X(1251.5), X(1252.8), y + 3.34 + .115 * k, y + 3.4 + .115 * k, .05, .1, PL("#c9cdcc"), skip="b") for k in range(8)]; [s.box(D, X(a), X(a) + .05, y + 3.25, y + 4.3, .04, .11, PL("#c9cdcc"), skip="b") for a in (1251.45, 1252.8)]
    rg = np.random.default_rng(9); [s.box(D, X(a), X(a) + rg.uniform(.25, .5), y + b, y + b + rg.uniform(.14, .3), .0, .008, PL("#cdcbb4"), skip="b") for a, b in zip(rg.uniform(1242.1, 1244.6, 16), rg.uniform(1.0, 1.95, 16))]; s.box(D, X(xs) - .07, X(xs), y + .95, y + 2.3, .0, .02, PL("#b57a3a"), skip="b"); s.box(D, X(1247.4), X(1248.5), y + 4.3, y + 5.2, .0, .012, PL("#cfdcd4"), skip="b")
    q = [np.array(v) for v in ((x0, z0), (x0, z1 + .12), (x1, z1 + .12), (x1, z0))]; [fence_(h, q[i], q[(i + 1) % 4], y - .5, y + 3) for i in range(4)]; fence_(h, np.array((1248.8, 42.9)), np.array((1251.7, 42.9)), y - .3, y + 2)
    # 반사경
    x, z = 1245.9, 43.0; g = h.gy(x, z); rd = PL("#c8261f"); D.beam(V(x, g - .05, z), V(x + .12, g + 1.9, z), .075, .075, rd); f = Fr((x + .12, z), unit((.94, -.34)), unit((.34, .94))); disc(D, f, 0, g + 2.2, .36, .05, rd, 20); disc(D, f, 0, g + 2.2, .31, .062, PL("#a9b9bf"), 20); disc(D, Fr((x + .12, z), -f.t, -f.n), 0, g + 2.2, .36, -.04, rd, 20); f.box(D, -.3, .3, g + 2.46, g + 2.54, .02, .2, rd, skip=""); h.W.fences.append([x, z, .12, round(g - .3, 2), round(g + 2, 2)])
    # 덧집과 파란 집 사이 차양(초록 그물, 붉은 앞자락)과 어두운 골목
    for a, b, c, d in (((1251.0, 41.9), (1253.6, 42.2), (1252.7, 46.2), (1250.2, 44.6)), ((1253.6, 42.2), (1255.9, 42.6), (1254.4, 46.6), (1252.7, 46.2))): k = [V(p_[0], y + v, p_[1]) for p_, v in ((a, 2.55), (b, 2.6), (c, 2.2), (d, 2.15))]; D.quad(*k, PL("#3f8f74")); D.quad(*k[::-1], PL("#2a5a4a"))
    for a, b in (((1250.2, 44.6), (1252.7, 46.2)),): t = 5; [(lambda p0, p1, c: (D.quad(V(p0[0], y + 1.75, p0[1]), V(p1[0], y + 1.75, p1[1]), V(p1[0], y + 2.2, p1[1]), V(p0[0], y + 2.17, p0[1]), c), D.quad(V(p0[0], y + 2.17, p0[1]), V(p1[0], y + 2.2, p1[1]), V(p1[0], y + 1.75, p1[1]), V(p0[0], y + 1.75, p0[1]), c)))(np.array(a) + (np.array(b) - a) * i / t, np.array(a) + (np.array(b) - a) * (i + 1) / t, PL("#8a2c34" if i % 2 else "#9a3640")) for i in range(t)]
    [D.beam(V(a, y - .1, b), V(a, y + 2.15, b), .06, .06, PL("#8f9498")) for a, b in ((1250.3, 44.6), (1252.6, 46.1))]

def blue(h):
    """파란 판 2층: 큰 띠창, 아래는 밤색 셔터"""
    p = G.BLU; pn = ("#8fa9c0", "vpanel"); (q, w_, s2), gy = up(h, p, 5.75, pn, [mid(p[0], p[1]), mid(p[5], p[0]), mid(p[1], p[2])], side=pn, par=.12, capcol="#4a5560", roof="#7f8a90"); D = h.W.D; bn = "#7a5a4c"
    for v, L in ((q, q.L), (w_, w_.L)):
        v.b(-.02, L + .02, 5.7, 5.9, .0, .12, "#4f5a64", skip=""); v.b(0, L, -.2, 2.55, .0, .04, "#6a5a52", skip="b")
        ws = ((.35, L / 2 - .1), (L / 2 + .15, L - .35)) if v is q else ((.4, L - .5),)
        for a, b in ws: v.b(a - .12, b + .12, 3.55, 5.35, .0, .05, "#2f3338", skip="b"); v.w(a, b, 4.1, 5.25, n=2 if v is w_ else 1, fc="#e9ebea", gl="#5f8f96", z=.04, bar=.08); v.w(a, b, 3.62, 4.05, n=3, fc="#e9ebea", gl="#6d9aa0", z=.04, bar=.07)
        a, b = (.2, L - 1.15) if v is q else (.3, L - .3); v.b(a, b, .02, 2.3, .04, .07, bn, skip="b"); [v.b(a, b, .1 + .11 * k, .13 + .11 * k, .07, .085, "#5f4438" if k % 5 else "#b9b3a6", skip="b") for k in range(20)]; v.b(a - .1, b + .1, 2.28, 2.55, .04, .2, "#8f8a84", skip="")
    L = q.L; q.b(L - 1.0, L - .2, .0, 2.1, .04, .09, "#8a9094", skip="b"); q.b(-.05, L, 2.5, 2.62, .0, .6, "#dfe6ee", skip=""); s2.b(0, s2.L, 5.7, 5.9, .0, .12, "#4f5a64", skip=""); s2.w(.4, 1.0, 4.1, 4.7, n=1, fc="#2f3338", gl="#33383c"); q.b(.15, .3, .0, 2.5, .04, .12, "#9aa0a4", skip="b")
def houses(h): mall(h); cafe(h); top_(h); gim(h); red4(h); blk5(h); annex(h); blue(h)
