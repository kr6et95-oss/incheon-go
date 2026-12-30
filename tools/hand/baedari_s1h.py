"""우각로15번길의 집들(baedari_s1 이 불러 써요). 앞면의 창·문·간판 자리는 거리사진 두 곳씩에서 잰 값이에요(왼쪽 끝에서 잰 거리와 높이).
길이 8 % 비탈이라 사진 속 높이는 '그 자리 길에서 잰 높이'예요. 여기 숫자는 모두 바꿔 놓은 절대 높이(y)예요."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, P, body
from baedari_x1 import disc
import baedari_s1_geo as Q
T = lambda y: 391.5 - (y - 2.5) * 100
C = lambda *v: [q * 100 for q in v]
class A(P):
    """앞면 틀: s(왼쪽 끝에서 잰 m), y(절대 높이)를 그대로 받아요"""
    def __init__(s, h, fr, L): super().__init__(h, fr, L, 0, L * 100, gy=0., sc=.01)
    def b(s, x0, x1, y0, y1, z0, z1, col, m=None, skip="d", top=None): s.box(x0 * 100, x1 * 100, T(y1), T(y0), z0, z1, col, m=m, skip=skip, top=top)
    def w(s, x0, x1, y0, y1, **k): s.win(x0 * 100, x1 * 100, T(y1), T(y0), **k)
    def g(s, x, z=.5): return s.h.gy(*s.f.uv(s.X(x * 100), z))
    def uv(s, x, z): return s.f.uv(s.X(x * 100), z)
    def t(s, x0, x1, y0, y1, txt, bg, fg, **k): s.sign(x0 * 100, x1 * 100, T(y1), T(y0), txt, bg, fg, **k)
    def tubes(s, x0, x1, y0, y1, n, z=.12, col="#eef0ee", r=.016, bars=2):
        [s.f.box(s.D, s.X(x * 100) - r, s.X(x * 100) + r, y0, y1, z, z + r * 2, PL(col), skip="tb") for x in np.linspace(x0, x1, n)]; [s.f.box(s.D, s.X(x0 * 100), s.X(x1 * 100), y, y + r * 2, z, z + r * 2, PL(col), skip="") for y in np.linspace(y0, y1 - r * 2, bars)]; [s.f.box(s.D, s.X(x * 100) - r, s.X(x * 100) + r, y, y + r * 2, .0, z, PL(col), skip="b") for x in (x0, x1) for y in (y0, y1 - r * 2)]
    def pvc(s, x0, x1, y, d, col="#1f7a63", rise=.42, z=.0):
        """둥근 플라스틱 차양과 흰 살"""
        a = [(d * math.sin(k * math.pi / 8), rise * math.cos(k * math.pi / 8)) for k in range(5)]; f = s.f; X0, X1 = s.X(x0 * 100), s.X(x1 * 100); c = PL(col)
        for (u, v), (u2, v2) in zip(a, a[1:]): q = [(X0, y + v2, z + u2), (X1, y + v2, z + u2), (X1, y + v, z + u), (X0, y + v, z + u)]; f.quad(s.D, q, c); f.quad(s.D, q[::-1], shade(c, .8))
        for x in np.linspace(X0, X1, max(2, int((X1 - X0) / .9) + 1)): [s.D.beam(f.p(x, y + v + .01, z + u + .01), f.p(x, y + v2 + .01, z + u2 + .01), .035, .035, PL("#e4e7e5")) for (u, v), (u2, v2) in zip(a, a[1:])]
    def louver(s, x0, x1, y0, y1, col, n=8, z=.0): s.b(x0, x1, y0, y1, z, z + .04, col, skip="b"); [s.b(x0 + .05, x1 - .05, y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * k / n + .02, z + .04, z + .055, "#8f9395", skip="b") for k in range(1, n)]
    def fence(s, x0, x1, z, y0, y1): fence_(s.h, np.array(s.uv(x0, z)), np.array(s.uv(x1, z)), y0, y1)
def flat(m, poly, y, col, up=True):
    for t_ in shapely.constrained_delaunay_triangles(poly).geoms: q = [V(x, y, z) for x, z in np.array(t_.exterior.coords)[:3]]; n = np.cross(np.array(q[1]) - q[0], np.array(q[2]) - q[0])[1]; m.tri(*(q if (n > 0) == up else q[::-1]), col)
def slab(h, poly, y0, y1, col, mat="stucco"):
    """판: 위·아래·옆"""
    G = h.W.G; c = M(col, mat); flat(G, poly, y1, c); flat(G, poly, y0, c, False); r = ring_cw(poly)
    for i in range(len(r)): f, L, a, b = face(r, i); f.quad(G, [(-L / 2, y0, 0), (L / 2, y0, 0), (L / 2, y1, 0), (-L / 2, y1, 0)], c)
def mesh_gate(h, a, b, hh=2.1, col="#a7acad", leaf=2):
    """쇠그물 문"""
    a, b = np.array(a), np.array(b); L = math.dist(a, b); t = (b - a) / L; f = Fr(a, t); y = min(h.gy(*a), h.gy(*b)); D = h.W.D; c = PL(col)
    for x in np.linspace(0, L, leaf + 1): f.box(D, x - .03, x + .03, y - .1, y + hh, -.03, .03, c, skip="")
    for v in (.12, hh * .5, hh - .05): f.box(D, 0, L, y + v, y + v + .05, -.022, .022, c, skip="")
    for x in np.arange(.08, L, .09): f.box(D, x - .006, x + .006, y + .12, y + hh - .05, -.006, .006, c, skip="tb")
    for v in np.arange(.2, hh - .1, .09): f.box(D, 0, L, y + v - .006, y + v + .006, -.006, .006, c, skip="b")
    fence_(h, a, b, y - .3, y + hh)

def side_(h, a, b):
    """옆벽 틀: 바깥에서 볼 때 왼쪽 a → 오른쪽 b"""
    a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); t = (b - a) / L; return A(h, Fr((a + b) / 2, t, np.array([-t[1], t[0]])), L)

def cafe(h):
    """물,잎: 민트색 단층 카페"""
    W = h.W; mint, wt = "#b9dcae", "#eef0ee"; p = [(1803.2, 466.0), (1813.1, 470.0), (1818.3, 469.5), (1820.1, 464.9), (1814.4, 462.4), (1813.6, 464.0), (1805.4, 460.3)]; yt = 5.6; sd = M(wt, "rib")
    F = body(h, p, 1.75, yt - .1, (mint, "stucco"), [(1819.2, 467.2), (1815.7, 469.7), (1808.2, 468.0)], side=("#dfe3dd", "stucco"), par=.1, capcol=wt); E, S, V_ = [A(h, f, L) for f, L in F]
    for q in (E, S, V_):
        L = q.L; q.f.box(h.W.G, -L / 2 - .05, L / 2 + .05, 4.55, yt, .0, .07, M(wt, "stucco"), skip=""); [q.f.box(h.W.D, -L / 2 - .05, L / 2 + .05, y, y + .012, .07, .076, PL("#c3c8c6"), skip="b") for y in np.arange(4.74, 5.5, .2)]; q.fence(0, L, 0, 1.4, 5.6)
    g = 2.35; E.b(.3, 1.72, g, 4.42, .0, .05, "#1f2325", skip="b"); E.shop(*C(.36, 1.66), T(4.38), T(g + .06), n=1, sash="black", back="#39444a", z=.06); E.b(.95, .98, g + .1, 4.3, .09, .11, "#55606a", skip="b"); E.b(.9, .93, g + .95, g + 1.25, .1, .15, "#d8dcdc", skip="b")
    for a, b in ((-.02, .2), (1.72, 1.86), (3.24, 3.32), (4.78, 4.96)): E.b(a, b, 1.6, 4.55, .0, .05, "#cfe8c6", skip="b")
    E.t(1.95, 2.6, 3.0, 3.45, "물,잎", mint, "#c8402c", plate=False); E.b(-.3, .3, 4.5, 4.86, .1, .75, "#f4f4f0", skip=""); W.sign(E.f, E.X(0), 4.68, .765, .5, .26, "물,잎", ("#f4f4f0", "#c8402c"), bare=True)
    E.b(1.4, 2.2, 1.6, 2.42, .15, .75, "#e8efe2", skip="b"); E.b(1.48, 2.12, 2.4, 2.44, .22, .68, "#5a7a4a", skip="b")
    for k, (a, z, r) in enumerate(((1.0, .75, .3), (1.6, .55, .3), (2.4, .6, .42), (2.8, .7, .5), (3.2, .65, .45), (3.7, .6, .34), (4.3, .5, .28), (4.7, .5, .24), (.4, .7, .22))): x, y = E.uv(a, z); bush_mark(h.W.D, x, h.gy(x, y) + r * .7, y, r, ("shrub", "grass")[k % 3 == 2], 1.15)
    g = 1.95; S.shop(*C(.75, 4.75), T(4.35), T(g + .15), n=4, sash="black", back="#3a3a34", kd=4, z=.05); [S.b(a, b, 1.6, 4.55, .0, .06, c, skip="b") for a, b, c in ((-.02, .7, "#eef0ee"), (4.78, 5.24, "#cfe8c6"))]; S.t(1.7, 2.3, 3.0, 3.5, "물,잎", "#3a3a34", "#d8472f", plate=False, z=.09)
    S.awn(*C(.0, 5.15), T(4.62), T(4.0), 1.9, "#ece5cf", fall=.1); S.b(.7, 4.6, g + .02, g + .42, .7, 1.05, ("#8a5a3a"), skip=""); [S.b(a, a + 1.1, g + .42, g + .47, .62, 1.12, "#a26c46", skip="") for a in (.7, 2.0, 3.4)]; S.fence(.7, 4.6, .9, 1.6, 2.5)
    for a, c in ((4.9, "#c25a34"), (4.5, "#8b8f8a"), (.5, "#a8a49a")): S.pot(a * 100, z=.9, r=.17, col=c, plant=.24)
    # 우각로 쪽: 하늘색 차양의 한영공사(주황 나무틀 유리 셋), 가운데를 덮은 담쟁이, 노란 차양과 유리 두 칸
    g = 1.72; V_.b(.0, 5.0, 1.5, 4.55, .0, .04, "#eef0ee", skip="b"); og = "#d58a2c"
    for a, b in ((.08, 1.42), (1.52, 2.95), (3.05, 4.7)): V_.b(a - .06, b + .06, g + .3, 4.4, .04, .09, og, skip="b"); V_.shop(a * 100, b * 100, T(4.34), T(g + .42), n=1, sash="black", back="#5c6a68", z=.09)
    V_.b(.12, 1.38, g + .5, g + 1.55, .13, .15, "#e9d21f", skip="b"); V_.b(.12, 1.38, g + 1.3, g + 1.55, .15, .16, "#2440a0", skip="b"); W.sign(V_.f, V_.X(75), g + 1.425, .175, 1.0, .22, "한영공사", ("#2440a0", "#ffffff"), bare=True); W.sign(V_.f, V_.X(75), g + .98, .165, 1.1, .17, "옥상 방수 전문, 집 수리", ("#e9d21f", "#2a2a22"), bare=True); V_.b(3.1, 4.65, g + .4, g + .85, .13, .15, "#d9a0a0", skip="b"); V_.awn(*C(-.1, 5.0), T(4.62), T(4.25), .95, "#6fa6c4", fall=.08); V_.b(3.4, 5.0, g + .1, g + .5, .5, .95, "#d8d4c8", skip=""); V_.b(3.4, 5.0, g + .5, g + .56, .45, 1.0, "#c9c5b8", skip="")
    V_.shop(*C(6.7, 8.1), T(4.1), T(1.95 + .1), n=1, sash="white", back="#76806f", z=.05); V_.shop(*C(8.2, 9.8), T(4.1), T(1.95 + .1), n=1, sash="white", back="#8a9a80", z=.05); V_.awn(*C(6.6, 10.0), T(4.62), T(4.2), .8, "#dfb22c", fall=.08); V_.b(9.9, 10.75, 1.6, 4.55, .0, .05, "#eef0ee", skip="b"); [V_.b(9.9, 10.75, y, y + .012, .05, .056, "#c9cdca", skip="b") for y in np.arange(1.9, 4.5, .2)]
    rg = np.random.default_rng(3)
    N = 44; hi = [min(5.95, 5.3 + .5 * math.sin(k * .5) + rg.uniform(-.2, .35)) if k < N - 9 else 5.7 - (k - N + 9) * .3 + rg.uniform(-.2, .2) for k in range(N + 1)]; lo = [max(1.75, 2.0 + .35 * math.sin(k * .8 + 1) + rg.uniform(-.2, .3)) + (0 if k < N - 9 else (k - N + 9) * .16) for k in range(N + 1)]; dp = [rg.uniform(.1, .3) for k in range(N + 1)]; iv = [M(c, "turf") for c in ("#6f9a3e", "#7ba646", "#5f8a36")]
    for k in range(N):
        x0, x1 = V_.X(300 * k / N + 412), V_.X(300 * (k + 1) / N + 412); mn = lambda i: (hi[i] + lo[i]) / 2 + .3 * math.sin(i * 1.7)
        for (ya, yb, za, zb, yc, yd, zc, zd) in ((lo[k], lo[k + 1], .05, .05, mn(k), mn(k + 1), dp[k], dp[k + 1]), (mn(k), mn(k + 1), dp[k], dp[k + 1], hi[k], hi[k + 1], .09, .09)): V_.f.quad(h.W.G, [(x0, ya, za), (x1, yb, zb), (x1, yd, zd), (x0, yc, zc)], iv[int(rg.integers(3))])
    for a, c in ((8.9, "#2a7f8c"), (9.3, "#4a4f45"), (9.8, "#7d3f30"), (10.2, "#4a4f45")): V_.pot(a * 100, z=.55, r=.16, col=c, plant=.24)

def no3(h):
    """3번 흰 벽돌집과 이모네주먹밥"""
    W = h.W; p = [(1820.5, 463.6), (1824.4, 453.2), (1819.3, 451.1), (1814.2, 460.9)]; F = body(h, p, 2.2, 10.3, ("#f3f3f6", "pbrick"), [(1822.5, 458.4)], side=("#eef0ef", "stucco"), par=.35, capcol="#e6e8e7", st=0); q = A(h, *F[0]); wd = "#9a7450"; G, D = h.W.G, h.W.D
    sw = side_(h, p[3], p[0]); l = sw.L; sw.b(0, l, 1.7, 3.6, .0, .03, "#8f959b", skip="b"); sw.w(l - 2.9, l - 2.2, 4.3, 4.9, n=1, fc="#dfe1e0", gl="#8f9a9c"); sw.w(l - 3.3, l - 2.5, 7.5, 8.05, n=2, fc="#dfe1e0", gl="#55636a"); nw = side_(h, p[1], p[2]); nw.w(2.6, 3.5, 7.2, 7.9, n=2, fc="#6a5a48", gl="#7a8688"); nw.w(1.2, 1.5, 9.2, 9.35, n=1, fc="#55585a", gl="#55585a")
    q.b(-.02, 4.0, 2.2, 5.75, .0, .05, M("#e6e7e6", "stucco"), skip="b"); q.b(-.05, 2.65, 5.78, 6.7, .0, .28, M("#e3e5e6", "stucco"), skip="")                           # 흰 처마 띠
    def wood(a, b, y0, y1, yt, n):
        q.b(a - .07, b + .07, y0, yt + .06, .05, .1, wd, skip="b"); q.b(a, b, y1 + .06, yt, .1, .11, "#4b5559", skip="b")
        for k in range(n):
            x0, x1 = a + (b - a) * k / n + .02, a + (b - a) * (k + 1) / n - .02; ym = y0 + (y1 - y0) * .5; q.b(x0, x1, y0 + .04, ym, .1, .14, "#a57c54", skip="b"); q.b(x0, x1, ym, y1, .1, .13, "#c9c4b4", skip="b"); m = max(3, int((x1 - x0) / .12)); [q.b(x0 + (x1 - x0) * i / m - .012, x0 + (x1 - x0) * i / m + .012, y0 + .04, y1, .13, .155, "#8a643f", skip="b") for i in range(m + 1)]; [q.b(x0, x1, v, v + .06, .13, .16, "#8a643f", skip="b") for v in (y0 + .04, ym - .03, y1 - .06)]
    wood(.28, 1.12, 2.78, 4.72, 5.0, 1); wood(1.5, 3.66, 2.9, 4.8, 5.05, 2); q.pvc(-.05, 3.95, 5.08, .75, "#1f7f5c", .4); q.t(-.02, .2, 4.35, 4.55, "3", "#2450a0", "#ffffff", z=.05, dep=.02)
    q.step(*C(.1, 1.4), 2, .75, 2.72, "#b7b3aa"); q.b(-.1, 1.7, 1.9, 2.42, .7, 1.15, M("#b0aca2", "stone")); q.b(1.4, 3.9, 2.2, 2.86, .0, .35, M("#b7b3aa", "stone"))
    q.w(1.2, 2.05, 7.4, 8.05, n=2, fc="#8a7f70", gl="#56646a", sill="#d6d6d2"); q.b(2.66, 2.76, 5.3, 10.0, .0, .1, "#e8eaea", skip="b")
    q.w(3.1, 5.3, 7.05, 8.5, n=2, fc="#e9ebea", gl="#7fa6c4"); q.w(5.6, 7.75, 7.05, 8.5, n=3, fc="#e9ebea", gl="#5fa7b8"); q.b(2.95, 7.9, 6.93, 7.05, .0, .1, "#e2e4e3", skip="b"); q.b(7.95, 8.06, 5.2, 10.0, .0, .1, "#e8eaea", skip="b")
    q.b(3.3, 7.7, 5.78, 6.92, .02, .2, M("#eceeee", "stucco"), skip="b"); W.sign(q.f, q.X(550), 6.5, .215, 2.6, .56, "이모네주먹밥", ("#eceeee", "#858b92"), bare=True); W.sign(q.f, q.X(520), 6.0, .215, 1.5, .24, "떡볶이 본점", ("#eceeee", "#8f959b"), bare=True)
    q.w(9.4, 9.9, 7.5, 8.1, n=2, fc="#eceeed", gl="#5d6f74"); q.b(8.1, 11.05, 5.58, 5.7, .0, .1, "#e4e6e6", skip="b"); q.w(9.55, 10.2, 4.45, 5.1, n=2, fc="#eceeed", gl="#7c898c"); q.tubes(9.52, 10.23, 4.4, 5.14, 7, z=.12); q.b(10.62, 10.72, 3.3, 10.0, .0, .1, "#e8eaea", skip="b")
    # 분식집 앞
    q.b(4.0, 8.5, 3.1, 4.95, .0, .04, "#3a3632", skip="b"); fl = 3.15; X = [4.15, 4.85, 5.6, 6.12, 6.7, 7.4, 8.05]
    for k, a in enumerate(X[:-1]):
        b = X[k + 1] - .04
        if k == 3: q.b(a + .02, b - .02, fl, 4.72, .1, .22, "#b8242c", skip="b"); W.sign(q.f, q.X((a + b) * 50), 3.95, .235, .36, 1.42, "음료 냉면", ("#b8242c", "#ffffff"), vertical=True, bare=True); continue
        q.shop(a * 100, b * 100, T(4.72), T(fl + .04), n=1, sash="silver", back="#4a4038" if k in (0, 1, 4, 5) else "#26221e", z=.06)
        if k in (0, 1, 4, 5): q.b(a + .1, b - .08, 3.5, 4.12, .1, .11, "#ecd84a", skip="b"); [q.b(a + .16, b - .16, 3.58 + .12 * j, 3.62 + .12 * j, .11, .113, "#8a7a3a", skip="b") for j in range(4)]; W.sign(q.f, q.X((a + b) * 50), 4.36, .115, .46, .16, ("음료", "떡볶이", "", "", "라면", "커피")[k], ("#e8e4da", "#c23a34"), bare=True)
    q.b(3.75, 4.1, 2.9, 5.2, .0, .12, "#eceeed", skip="b"); q.b(8.12, 8.6, 3.0, 5.2, .0, .12, "#eceeed", skip="b"); q.b(3.7, 8.7, 2.3, 3.12, .0, .45, M("#a7a7a6", "stone"))
    for a, b, c in ((3.45, 4.35, "#2a7f63"), (4.35, 7.35, "#d9643a"), (7.35, 8.0, "#2a7f63"), (8.0, 8.4, "#e08a6a"), (8.4, 9.35, "#2a7f63")): q.awn(a * 100, b * 100, T(5.5), T(4.62), .95, c, fall=.26)
    q.fence(0, q.L, 0, 1.6, 6.0)
    # 5번 집 앞 쇠그물 문(서해대로518번길 어귀)
    mesh_gate(h, (1824.75, 452.4), (1825.3, 450.1), 2.0)

def no5(h):
    """5번: 밤색 벽돌과 흰 타일 두 층 반"""
    W = h.W; p = [(1825.3, 449.9), (1827.2, 443.7), (1821.7, 442.0), (1822.0, 441.1), (1820.2, 440.5), (1818.8, 444.8), (1820.1, 445.2), (1819.2, 448.0)]; F = body(h, p, 3.0, 10.9, ("#5b4238", "brick"), [(1826.25, 446.8)], side=("#e9eae8", "stucco"), par=.35, capcol="#eceeec", st=0); q = A(h, *F[0]); wt = M("#eceded", "stucco"); tl = M("#e6e7e5", "gtile")
    q.b(-.05, 6.55, 2.9, 4.6, .0, .1, wt, skip="b"); q.b(-.03, 6.5, 7.05, 7.75, .0, .06, tl, skip="b"); q.b(.95, 3.05, 7.75, 10.9, .0, .05, tl, skip="b"); q.b(-.5, 7.0, 10.75, 11.3, -.3, .55, wt, skip="")
    q.w(.75, 2.75, 5.75, 6.95, n=3, fc="#1c1e20", gl="#6d7f78", mid=.0 or None); q.w(3.4, 5.6, 5.65, 6.9, n=4, fc="#1c1e20", gl="#707f86"); [q.b(a, b, 6.32, 6.36, .0, .07, "#1c1e20", skip="b") for a, b in ((.75, 2.75), (3.4, 5.6))]; q.b(.65, 2.8, 5.33, 5.7, .0, .06, wt, skip="b"); q.b(3.35, 5.65, 5.25, 5.6, .0, .06, wt, skip="b")
    q.w(2.0, 2.6, 9.2, 10.15, n=1, fc="#eceeec", gl="#5e7c96"); q.b(2.0, 2.6, 9.65, 9.7, .0, .07, "#eceeec", skip="b"); q.w(3.7, 5.2, 9.15, 10.25, n=2, fc="#1c1e20", gl="#4d6474"); q.b(3.6, 5.25, 8.5, 9.05, .0, .06, wt, skip="b")
    q.b(3.25, 5.3, 3.5, 3.95, .1, .12, "#2a2624", skip="b"); q.b(3.2, 5.35, 3.98, 4.06, .1, .28, "#d8dad8", skip="b"); [q.b(a, a + .04, 3.5, 3.95, .12, .15, "#c8cbc9", skip="b") for a in (3.9, 4.6)]; q.b(.12, .2, 3.0, 10.7, .06, .14, "#e6e8e7", skip="b"); q.b(5.85, 5.93, 4.6, 10.7, .06, .14, "#e6e8e7", skip="b"); q.b(5.8, 6.05, 5.05, 5.3, .06, .2, "#d9cfae", skip="b"); q.t(.3, .55, 4.4, 4.58, "5", "#2450a0", "#ffffff", z=.1, dep=.02)
    # 옆 테라스(양쪽 흰 난간벽)
    for a, b in ((-1.15, .0), (6.48, 7.35)): q.b(a, b, 7.35, 8.35, -2.6, -.05, wt, skip=""); q.b(a, b, 7.2, 7.36, -2.7, .0, wt, skip="")
    h.W.D.beam(q.f.p(q.X(-110), 9.1, -.1), q.f.p(q.X(0), 9.1, -.1), .04, .04, PL("#26282a")); [h.W.D.beam(q.f.p(q.X(a), 8.35, -.1), q.f.p(q.X(a), 9.1, -.1), .03, .03, PL("#26282a")) for a in (-110, -75, -40, -5)]; q.ac(690, T(8.4), w=.85, z=-.55, y=8.38)
    for a in (.1, 2.45, 6.3): x, z = q.uv(a, .62); g = h.gy(x, z); cone_(h.W.G, x, z, g, .2, .27, .5, PL("#7a3324"), n=14); bush_mark(h.W.D, x, g + .82, z, .34, "conifer" if 0 else "shrub", 1.35); h.W.fences.append([round(x, 2), round(z, 2), .27, round(g - .2, 2), round(g + 1.2, 2)])
    q.fence(0, q.L, 0, 2.6, 7.5); mesh_gate(h, (1827.35, 443.3), (1828.75, 442.55), 2.1)

def no7(h):
    """7번 영문구: 흰 타일 가게와 붉은 벽돌 2층"""
    W, G, D = h.W, h.W.G, h.W.D; p = [(1829.5, 442.2), (1832.3, 433.8), (1825.4, 430.6), (1821.5, 438.6)]; tl = ("#ded8cb", "pbrick"); wt = M("#e9eae8", "stucco"); gr, tc = "#1f7a5c", "#4c6b6c"
    F = body(h, p, 3.7, 7.15, tl, [(1830.9, 438.0)], side=("#a4513c", "brick"), par=0, roof="#c9c6bd", st=0); q = A(h, *F[0]); L = q.L; f = q.f
    # 2층: 북쪽은 앞줄까지, 남쪽은 물러난 테라스
    o = lambda a, z: f.uv(q.X(a * 100), z); up = [o(2.75, .0), o(L, .0), *[p[2]], *[p[3]], o(.0, -3.0), o(.0, -1.35), o(2.75, -1.35)]; F2 = body(h, up, 7.15, 10.3, ("#9a4a37", "brick"), [o((2.75 + L) / 2, 0), o(1.4, -1.35)], side=("#a4513c", "brick"), par=.35, capcol="#e6e7e5", skirt=False, st=0); u, tr = A(h, *F2[0]), A(h, *F2[1])
    q.b(2.65, L + .06, 7.12, 7.8, .0, .1, wt, skip="b"); [q.t(a, a + .56, 7.2, 7.7, c, "#e9eae8", k, plate=False, z=.1, tw=1.0, th=1.0) for a, c, k in ((3.75, "영", "#b3202c"), (4.85, "문", "#1c1c1e"), (6.1, "구", "#1c1c1e"))]
    q.b(-.1, L + .12, 6.98, 7.12, -.02, .3, wt, skip=""); u.w(2.55, 4.0, 8.1, 9.25, n=2, fc="#eceeec", gl="#8fb5b0", sill="#c9c6bd"); u.b(5.25, 5.33, 7.4, 10.0, .0, .08, "#e6e8e7", skip="b"); slab(h, Pg([o(-.7, .75), o(L + .5, .75), o(L + .5, -3.2), o(-.7, -3.2)]), 9.75, 10.35, "#e2e3e0"); [q.b(-.7 + .42 * k, -.7 + .42 * k + .36, 10.4, 10.76, .55, .7, "#dedfda", skip="") for k in range(22)]; q.b(-.7, L + .5, 10.76, 10.86, .5, .74, "#e6e7e4", skip="")
    # 테라스: 흰 벽, 검은 문, 창, 초록 계단과 난간
    tr.b(.0, tr.L, 7.15, 10.0, .0, .04, wt, skip="b"); tr.b(.3, 1.05, 7.2, 9.2, .04, .08, "#2c2f31", skip="b"); tr.w(1.5, 2.6, 8.0, 9.2, n=2, fc="#eceeec", gl="#5e7688", z=.04)
    a, b = o(2.7, -.35), o(.35, -.35); D.beam(V(a[0], 7.2, a[1]), V(b[0], 9.9, b[1]), .1, .22, PL(gr)); a2, b2 = o(2.7, -.95), o(.35, -.95); D.beam(V(a2[0], 7.2, a2[1]), V(b2[0], 9.9, b2[1]), .1, .22, PL(gr))
    for k in range(13): t = (k + .5) / 13; m_ = o(2.7 - 2.35 * t, -.65); y = 7.2 + 2.7 * t; fr_ = Fr(m_, f.t, f.n); fr_.box(D, -.11, .11, y, y + .035, -.3, .3, PL(gr), skip="")
    D.beam(V(a[0], 8.1, a[1]), V(b[0], 10.8, b[1]), .04, .04, PL("#8fb3a5")); [D.beam(V(*(lambda m, t: (m[0], 7.2 + 2.7 * t, m[1]))(o(2.7 - 2.35 * t, -.35), t)), V(*(lambda m, t: (m[0], 8.1 + 2.7 * t, m[1]))(o(2.7 - 2.35 * t, -.35), t)), .022, .022, PL("#8fb3a5")) for t in np.linspace(0, 1, 9)]
    h.rail([o(.02, -.06), o(2.7, -.06)], .85, "#c3c9c6", 1.35, 2, .035, y=lambda v: 7.15, pick=.17, block=False)
    # 1층: 초록 문, 유리 미닫이 둘, 파란 천막
    q.b(-.06, .22, 3.7, 6.98, .0, .1, M(*tl), skip="b"); [q.b(a, b, 3.7, 6.98, .0, .1, M(*tl), skip="b") for a, b in ((1.18, 1.5), (3.95, 4.5), (7.05, L + .04))]; q.b(-.1, 4.5, 3.5, 4.6, .0, .28, M("#d3d1ca", "stone")); q.b(4.5, 7.1, 3.5, 4.52, .0, .22, M("#b9b6ae", "stone"))
    q.b(.22, 1.18, 4.62, 6.5, .02, .06, tc, skip="b"); [(q.b(a, a + .44, 4.66, 5.45, .06, .09, "#55797a", skip="b"), q.b(a, a + .44, 5.5, 6.45, .06, .08, "#6f8584", skip="b"), [q.b(a + .06 + .09 * j, a + .075 + .09 * j, 4.66, 6.45, .09, .1, "#3f5c5d", skip="b") for j in range(4)]) for a in (.25, .72)]; q.pvc(-.1, 1.3, 6.5, .5, "#2a6f64", .3)
    for x0, x1, y0, n in ((1.5, 3.95, 4.62, 4), (4.55, 7.0, 4.55, 4)):
        q.b(x0, x1, y0, 6.45, .02, .05, "#2c3634", skip="b")
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            if x0 > 4 and k == 1: q.b(a, b, y0, 6.4, .05, .055, "#16181a", skip="b"); continue
            q.b(a + .02, b - .02, y0 + .02, y0 + .52, .05, .1, tc, skip="b"); [q.b(a + .08 + .1 * j, a + .095 + .1 * j, y0 + .05, y0 + .5, .1, .11, "#3a5556", skip="b") for j in range(int((b - a - .1) / .1))]; q.shop(a * 100 + 3, b * 100 - 3, T(6.4), T(y0 + .54), n=1, sash="black", back="#4a4a42", z=.06); [q.b(e, e + .05, y0, 6.45, .05, .12, tc, skip="b") for e in (a, b - .05)]
    q.awn(*C(1.1, 4.6), T(7.02), T(6.2), .85, "#1258a8", fall=.34); q.b(4.6, 7.5, 6.42, 6.86, .1, .16, "#eceeee", skip="b"); [q.b(e, e + .012, 6.42, 6.86, .16, .165, "#c5c9c9", skip="b") for e in (5.05, 5.7, 6.45)]; q.fence(0, L, .1, 3.3, 8.0)
    # 북쪽 옆벽: 흰 굽, 창, 내리막 난간
    N_ = body(h, [p[1], p[2], (1825.6, 430.4), (1832.5, 433.6)], 7.0, 7.02, ("#a4513c", "brick"), [], par=0, roof=None, skirt=False) if 0 else None; n = np.array([.42, -.9]); n /= np.linalg.norm(n); a, b = np.array(p[1]), np.array(p[2]); t = (b - a) / math.dist(a, b); nn = np.array([-t[1], t[0]]); f2 = Fr(a, t, nn if nn @ n > 0 else -nn)
    q2 = A(h, Fr(np.array(f2.uv(math.dist(a, b) / 2, 0)), f2.t, f2.n), math.dist(a, b)); q2.b(.02, 2.2, 3.7, 6.9, .0, .04, wt, skip="b"); q2.b(.02, 7.4, 6.95, 7.12, .0, .06, wt, skip="b"); q2.w(4.7, 5.6, 8.1, 9.2, n=2, fc="#d9cfae", gl="#9a9a80"); q2.fence(0, q2.L, 0, 3.4, 8)

def haedream(h):
    """해드림: 필로티 5층"""
    W, G, D = h.W, h.W.G, h.W.D; p = Q.fp(4257); yb, yl, yt = 7.7, 11.45, 20.3; st, sd = ("#b3b3b4", "spanel"), ("#a9a9aa", "vpanel"); fr_ = [(1833.5, 424.9)]
    F = body(h, p, yb, yl, (st[0], "slab"), fr_, side=(st[0], "slab"), par=0, roof=None, skirt=False); W.inside.pop(len(W.raster) - 1, None); q = A(h, *F[0]); flat(G, Pg(p), yb, M("#8f8f90", "stucco"), False); u = body(h, p, yl, yt, ("#aaaaab", "stucco"), fr_, side=("#a6a3a5", "stucco"), par=.6, capcol="#c3c3c2", skirt=False); W.inside.pop(len(W.raster) - 1, None); q3 = A(h, *u[0]); L = q.L; q.b(-.06, L + .06, yl - .06, yl + .08, .0, .1, "#8d8e90", skip="")
    for y in np.arange(8.35, 11.3, .62): q.b(0, L, y, y + .012, .0, .008, "#8c8c8e", skip="b")
    for k in range(1, 12): x = L * k / 12; [q.b(x, x + .012, y, y + .62, .0, .008, "#8c8c8e", skip="b") for y in np.arange(7.75, 11.3, .62)]
    for y in np.arange(11.75, yt, .3): q3.b(0, L - 1.1, y, y + .014, .0, .01, "#8e8f91", skip="b")
    [q3.b(L - 1.1, L, 11.55 + .62 * k, 12.15 + .62 * k, .0, .03, ("#6e6f72", "#c3c3c3")[k % 2], skip="b") for k in range(14)]
    bk = PL("#2a2e31")
    for i, y in enumerate((9.5, 12.3, 15.1, 17.9)):
        e = q if i == 0 else q3; e.w(5.55, 8.0, y - .15, y + 1.3, n=2, fc="#eceeed", gl="#4f98ae"); e.w(10.0, 11.6, y + .15, y + 1.2, n=2, fc="#eceeed", gl="#5a8b9e"); a, b = 5.05, 8.45
        for z in (.05, .55): pass
        [e.b(a, b, y - .45 + .17 * k, y - .45 + .17 * k + .09, .52, .56, "#2a2e31", skip="") for k in range(5)]; [e.b(c, c + .04, y - .45 + .17 * k, y - .36 + .17 * k, .0, .54, "#2a2e31", skip="b") for c in (a, b - .04) for k in range(5)]; [e.b(c, c + .05, y - .5, y + .34, .5, .55, "#2a2e31", skip="") for c in np.linspace(a, b - .05, 4)]; e.b(a, b, y - .5, y - .44, .0, .55, "#3a3e41", skip="")
    W.sign(q.f, q.X(155), 8.18, .02, .95, .36, "해드림", (st[0], "#d8b01e"), bare=True)
    # 기둥, 안쪽 벽, 차
    for a in (1.2, 3.9, 7.0, 10.6):
        for z in (-.38, -5.2): x, zz = q.uv(a, z); fr2 = Fr((x, zz), q.f.t, q.f.n); g = h.gy(x, zz); fr2.box(G, -.33, .33, g - .3, yb, -.33, .33, M("#c3c1ba", "stucco"), skip="d"); fr2.box(D, -.34, .34, g + .02, g + .55, -.34, .34, PL("#e6e6e2"), skip="d"); fr2.box(D, -.345, .345, g + .3, g + .42, -.345, .345, PL("#4a90b4"), skip=""); fr2.box(D, -.345, .345, g + .56, g + .64, -.345, .345, PL("#3a3d3f"), skip=""); W.fences.append([round(x, 2), round(zz, 2), .42, round(g - .3, 2), round(yb, 2)])
        x, zz = q.uv(a, -.03); fr2 = Fr((x, zz), q.f.t, q.f.n); g = h.gy(x, zz); fr2.box(D, -.14, .14, g + 1.35, g + 1.85, .0, .02, PL("#ecd52a"), skip="b")
    core = Pg([(1815.2, 419.2), (1813.0, 425.0), (1821.2, 427.2), (1822.7, 421.3), (1819.9, 420.4)]); body(h, list(core.exterior.coords)[:-1], 4.0, yb, ("#b7b5b0", "stucco"), [], side=("#b7b5b0", "stucco"), par=0, roof=None); [fence_(h, np.array(a), np.array(b), 3.6, 8) for a, b in zip(list(core.exterior.coords), list(core.exterior.coords)[1:])]
    a, k = q.f, math.atan2(-q.f.n[1], q.f.n[0]); x, z = q.uv(2.55, -1.6); h.car(x, z, k + .1, "sedan", "#ececea"); x, z = q.uv(5.4, -3.4); h.car(x, z, k + math.pi, "suv", "#e6e7e8"); x, z = q.uv(-1.6, -3.0); h.car(x, z, k, "suv", "#1f2226")
    for a in (1.7, 3.4, 6.5, 10.1): x0, x1 = q.uv(a, -4.6), q.uv(a, .5); h.paint([x0, x1], "#d8d8d4", .1, lift=.01)
    x, z = q.uv(9.9, .15); y = h.gy(x, z); [D.cbox((x, y + .05 + .07 * k, z), (.95, .06, .5), PL(("#8f979c", "#a9afb3", "#7d858a")[k % 3])) for k in range(5)]; W.fences.append([round(x, 2), round(z, 2), .5, round(y - .2, 2), round(y + .5, 2)])
    # 북쪽 빈터: 쇠난간, 하늘색 단층 벽(꽃 그림은 간단히)
    a, b = q.uv(L + .5, .1), (1836.55, 411.2); h.rail([a, b], 1.05, "#8b8f91", 1.8, 2, .05, pick=.14); c = np.array([1832.2, 411.9]); e = np.array([1836.0, 413.2]); n = np.array([.32, .95]); n /= np.linalg.norm(n); t = np.array([n[1], -n[0]]); fb = Fr(c, t, n); y = 5.9; fb.box(G, 0, 4.0, y - .6, y + 2.1, -1.2, .0, M("#7fc4de", "stucco"), skip="d"); fb.box(G, -.05, 4.05, y + 2.1, y + 2.2, -1.3, .15, M("#5a93ab", "rib"), skip=""); fence_(h, np.array(fb.uv(0, 0)), np.array(fb.uv(4, 0)), y - .6, y + 2.2); rg = np.random.default_rng(8)
    for k in range(15): disc(D, fb, rg.uniform(.3, 3.8), y + rg.uniform(.3, 1.6), rg.uniform(.04, .08), .012, PL(("#f2e27a", "#ffffff", "#e8879f", "#5fa06a")[k % 4]), 9)

def puppet(h):
    """15번 창영당 인형극장"""
    W, G, D = h.W, h.W.G, h.W.D; p = [(1836.9, 410.3), (1840.2, 401.7), (1833.6, 399.2), (1830.3, 407.8)]; br = ("#e2d3bc", "brick"); cr = "#c8203f"; bk = PL("#26282b"); L = 9.21; o0 = np.array(p[0]); t = (np.array(p[1]) - o0) / L; n = np.array([-t[1], t[0]]); f0 = Fr(o0, t, n); o = lambda a, z: f0.uv(a, z); yf = 9.65
    # 1층: 남쪽 5.2 m 는 1 m 물러나고 앞에 낮은 벽, 북쪽은 앞줄까지
    lo = [o(0, -1.0), o(5.2, -1.0), o(5.2, 0), o(L - .9, 0), o(L - .9, -7.0), o(0, -7.0)]; F = body(h, lo, 6.1, yf, br, [o(2.6, -1.0), o((5.2 + L - .9) / 2, 0)], side=br, par=0, roof=None, st=0); s_, q = A(h, *F[0]), A(h, *F[1]); up = [o(0, -1.0), o(L - .9, -1.0), o(L - .9, -7.0), o(0, -7.0)]; U = body(h, up, yf, 12.95, br, [o(4.1, -1.0)], side=(cr, "stucco"), par=.0, roof="#8f8d88", skirt=False, st=0); u = A(h, *U[0])
    sw = side_(h, o(0, -7.0), o(0, -1.0)); sw.b(0, 6.0, 8.4, yf + .02, .0, .04, M(cr, "stucco"), skip="b"); sw.b(0, 6.0, 5.6, 8.4, .0, .04, M("#7fc4de", "stucco"), skip="b"); su = side_(h, o(0, -7.0), o(0, -1.0)); su.w(1.6, 2.3, 10.9, 11.5, n=2, fc="#dfe1e0", gl="#6d7478"); su.w(3.9, 4.5, 10.8, 11.3, n=1, fc="#dfe1e0", gl="#6d7478")
    q.b(-.04, .12, 6.2, yf, .0, .08, "#e9eae8", skip="b"); q.b(.55, 2.15, 6.72, 9.0, .0, .05, "#20342a", skip="b"); [(q.b(a, a + .74, 6.78, 8.95, .05, .1, "#27402f", skip="b"), q.shop(a * 100 + 14, a * 100 + 52, T(8.7), T(7.75), n=1, sash="black", back="#6a5a3e", z=.1), [q.b(a + .06 + .16 * j, a + .07 + .16 * j, 6.8, 7.7, .1, .11, "#182a20", skip="b") for j in range(5)]) for a in (.6, 1.36)]
    q.b(2.62, 2.95, 8.1, 8.3, .0, .02, "#2450a0", skip="b"); W.sign(q.f, q.X(278), 8.2, .03, .26, .14, "15", ("#2450a0", "#ffffff"), bare=True); q.b(-.42, .0, 6.95, 8.95, .0, .02, "#efd5d2", skip="b") if 0 else None
    # 물러난 쪽: 창, 검은 유리문, 낮은 벽과 초록 문, 화분
    s_.w(-.0 + .15, 1.75, 7.95, 9.05, n=3, fc="#24262a", gl="#5c5650"); s_.b(2.15, 4.35, 6.4, 9.3, .0, .05, "#1b1d20", skip="b"); [s_.shop(2.2 * 100 + 53 * k, 2.2 * 100 + 53 * k + 48, T(9.2), T(6.5), n=1, sash="black", back="#4a3c22", z=.06) for k in range(4)]; W.sign(s_.f, s_.X(470), 9.18, .05, .78, .24, "인형극장", ("#1c1e20", "#eceae2"), bare=True)
    w_ = A(h, Fr(np.array(o(2.6, .0)), t, n), 5.2)
    for a, b in ((-.1, 2.4), (3.35, 5.2)): w_.b(a, b, 5.8, 7.65, -.22, .0, M(*br), skip="d"); w_.b(a, b, 7.65, 7.71, -.26, .04, "#e2d6c2", skip="")
    w_.b(-.1, 5.2, 5.8, 6.55, .0, .04, M("#e9e9e6", "stucco"), skip="b"); w_.b(2.4, 3.35, 6.3, 7.62, -.14, -.08, "#1f3a2c", skip=""); w_.fence(-.1, 5.2, -.1, 5.6, 8.4); fence_(h, np.array(o(0, 0)), np.array(o(0, -1)), 5.6, 8.4)
    for a, c in ((1.25, "#b5532f"), (1.6, "#b5532f")): x, z = o(a, -.12); cone_(D, x, z, 7.71, .09, .13, .2, PL(c), n=9); bush_mark(D, x, 8.02, z, .17, "azalea", 1.0)
    for a in (4.7, 5.0, 5.3): x, z = o(a, .1); bush_mark(D, x, 7.55, z, .24, "azalea", .9)
    # 붉은 띠와 2층 발코니, 검은 난간
    slab(h, Pg([o(-.35, .0), o(5.0, .0), o(5.35, .28), o(L - .85, .28), o(L - .85, -1.05), o(-.35, -1.05)]), yf, yf + .1, "#c9c5bb"); ed = [o(-.35, .02), o(5.0, .02), o(5.35, .3), o(L - .8, .3)]
    for a, b in zip(ed, ed[1:]): a, b = np.array(a), np.array(b); tt = (b - a) / math.dist(a, b); f_ = Fr(a, tt, np.array([-tt[1], tt[0]])); f_.box(G, -.02, math.dist(a, b) + .02, yf - .02, yf + .36, -.12, .03, M(cr, "stucco"), skip="")
    h.rail(ed, 1.02, "#1c1e20", 1.6, 2, .045, y=lambda v: yf + .34, pick=.17, block=False); h.rail([o(-.35, .02), o(-.35, -1.0)], 1.02, "#1c1e20", 1.0, 2, .045, y=lambda v: yf + .34, pick=.17, block=False)
    u.w(1.2, 2.35, 10.75, 12.1, n=2, fc="#24262a", gl="#54606a"); u.b(1.05, 1.2, 10.75, 12.15, .0, .5, "#33363a", skip="") ; u.b(3.85, 4.7, 9.75, 11.95, .0, .05, "#e2b420", skip="b"); f_ = u.f; xm = u.X(427); [D.tri(f_.p(xm - .2, 11.35, .055), f_.p(xm + .2, 11.35, .055), f_.p(xm, 11.62, .055), PL("#d9e2ea"))]; u.b(4.08, 4.47, 10.8, 11.35, .05, .055, "#d9e2ea", skip="b"); u.w(6.1, 7.4, 10.8, 11.75, n=2, fc="#3a3d42", gl="#6c7680")
    # 세로 간판, 검은 북쪽 옆벽(기와 갓), 바깥 계단
    f0.box(G, 7.45, 8.34, 9.98, 12.68, .1, .3, M("#2b2a2f", "stucco"), skip=""); W.sign(f0, 8.05, 11.32, .315, .5, 2.5, "인형극장", ("#2b2a2f", "#f0eee8"), vertical=True, bare=True); W.sign(f0, 7.65, 11.95, .315, .24, 1.15, "창영당", ("#2b2a2f", "#e6e2d6"), vertical=True, bare=True)
    a, b = o(L - .9, .28), o(L - .9, -7.0); a, b = np.array(a), np.array(b); tt = (b - a) / math.dist(a, b); nn = np.array([-tt[1], tt[0]]); nn = nn if nn @ t > 0 else -nn; fN = Fr(a, tt, nn); l = math.dist(a, b); fN.box(G, 0, l, 9.4, 13.3, .0, .14, M("#2c2a2d", "stucco"), skip="d"); fN.box(G, 2.6, l, 5.6, 9.4, .0, .14, M("#2c2a2d", "stucco"), skip="d"); fN.box(G, .3, 2.6, 5.8, 9.4, .0, .06, M("#e9e9e6", "stucco"), skip="d"); fN.box(G, -.05, l + .1, 13.3, 13.4, -.12, .24, M("#1f1e20", "stone"), skip=""); [cone_(D, *fN.uv(.2 + .3 * k, .26), 13.27, .06, .06, .1, PL("#1a191b"), n=8) for k in range(int(l / .3))]
    fN.box(D, .1, 1.1, 9.4, 9.46, .14, 1.0, PL("#26282b"), skip=""); st_a, st_b = fN.p(1.1, 9.4, .95), fN.p(5.2, 6.9, .95); D.beam(st_a, st_b, .07, .2, bk); D.beam(fN.p(1.1, 9.4, .2), fN.p(5.2, 6.9, .2), .07, .2, bk); [fN.box(D, 1.1 + 4.1 * k / 14, 1.1 + 4.1 * k / 14 + .27, 9.36 - 2.5 * k / 14, 9.4 - 2.5 * k / 14, .2, .95, bk, skip="") for k in range(14)]; D.beam(fN.p(.1, 10.4, .95), fN.p(1.1, 10.4, .95), .04, .04, bk); D.beam(fN.p(1.1, 10.4, .95), fN.p(5.2, 7.9, .95), .04, .04, bk); [D.beam(fN.p(.1 + .5 * k, 9.4 if k < 3 else 9.4 - (.5 * k - 1.0) * .61, .95), fN.p(.1 + .5 * k, 10.4 if k < 3 else 10.4 - (.5 * k - 1.0) * .61, .95), .03, .03, bk) for k in range(11)]
    # 지붕 물결판 울타리와 붉은 띠, 비스듬한 사다리 계단
    slab(h, Pg([o(-.35, .1), o(5.0, .1), o(5.7, .6), o(L - .9, .6), o(L - .9, -1.1), o(-.35, -1.1)]), 12.7, 12.8, "#d9d5cb"); e2 = [o(-.35, .12), o(5.0, .12), o(5.7, .62), o(L - .85, .62)]
    for a, b in zip(e2, e2[1:]):
        a, b = np.array(a), np.array(b); tt = (b - a) / math.dist(a, b); f_ = Fr(a, tt, np.array([-tt[1], tt[0]])); l = math.dist(a, b); f_.box(G, -.02, l + .02, 12.68, 13.02, -.15, .02, M(cr, "stucco"), skip=""); f_.box(G, 0, l, 13.05, 14.35, -.1, -.06, M("#b9d3cf", "rib"), skip=""); [f_.box(D, .1 + .16 * k, .13 + .16 * k, 13.05, 14.35, -.06, -.05, PL("#8fb3b0"), skip="b") for k in range(int(l / .16))]
    p0, p1 = o(2.3, .0), o(5.1, .0); A0, A1 = V(p0[0], 9.95, p0[1]), V(p1[0], 13.6, p1[1]); q0, q1 = o(2.3, -.55), o(5.1, -.55); D.beam(A0, A1, .07, .2, bk); D.beam(V(q0[0], 9.95, q0[1]), V(q1[0], 13.6, q1[1]), .07, .2, bk)
    for k in range(15): e = (k + .5) / 15; m_ = o(2.3 + 2.8 * e, -.27); Fr(m_, t, n).box(D, -.1, .1, 9.95 + 3.65 * e, 9.98 + 3.65 * e, -.27, .27, bk, skip="")
    r0, r1 = o(2.3, .0), o(5.1, .0); D.beam(V(r0[0], 10.9, r0[1]), V(r1[0], 14.55, r1[1]), .04, .04, bk)
    # 북쪽 끝 나무문과 담, 돌망태 담
    f3 = Fr(np.array(o(L - .85, -.35)), t, n); g = h.gy(*o(L - .3, .3)); f3.box(G, 0, .12, g - .3, g + 1.75, -.2, .1, M("#e9e9e6", "stucco"), skip="d"); f3.box(G, .95, 1.1, g - .3, g + 1.75, -.2, .1, M("#e9e9e6", "stucco"), skip="d"); f3.box(D, .12, .95, g + .02, g + 1.7, -.08, -.02, PL("#7a5a44"), skip=""); [f3.box(D, .2, .87, g + y0, g + y1, -.02, .0, PL("#8d6b52"), skip="b") for y0, y1 in ((.1, .75), (.85, 1.6))]; fence_(h, np.array(f3.uv(0, 0)), np.array(f3.uv(1.1, 0)), g - .3, g + 1.9)
    a, b = np.array([1840.0, 400.4]), np.array([1833.7, 397.95]); tt = (b - a) / math.dist(a, b); nn = np.array([-tt[1], tt[0]]); nn = nn if nn[1] < 0 else -nn; fG = Fr(a, tt, nn); g0, g1 = h.gy(*a), h.gy(*b); l = math.dist(a, b); fG.box(D, 0, .85, g0 - .1, g0 + 1.65, .0, .06, PL("#8a4f35"), skip=""); fG.box(G, .85, l, min(g0, g1) - .3, g0 + 1.6, -.35, .0, M("#8c9296", "gabion"), skip="d"); [fG.box(D, x, x + .02, g0 - .1, g0 + 1.6, .0, .015, PL("#c3c8ca"), skip="b") for x in np.arange(.9, l, .16)]; fence_(h, a, b, min(g0, g1) - .4, g0 + 1.7)

def no13(h):
    """13번: 흰 돌집 2층(난간 발코니)과 밤색 나무 담, 붉은 벽돌 동쪽 채"""
    W, G, D = h.W, h.W.G, h.W.D; st, wt = M("#cfc8b8", "ashlar"), M("#e9eae7", "stucco"); wd = M("#7d4f33", "wood"); yb, yr = 10.3, 13.0
    # 남쪽 돌 채(문간): 창 + 초록 차양
    a4 = [(1835.4, 384.0), (1835.2, 386.3), (1839.3, 386.7), (1839.5, 384.3)]; F = body(h, a4, 5.2, yb, ("#cfc8b8", "ashlar"), [(1837.2, 386.5)], side=("#cfc8b8", "ashlar"), par=0, roof=None); q = A(h, *F[0]); q.w(.8, 2.6, 7.3, 8.9, n=2, fc="#e6e8e6", gl="#6d7c78"); q.tubes(.75, 2.65, 7.25, 8.95, 13, z=.12, col="#3f9a86"); q.pvc(.6, 2.85, 8.9, .5, "#2f9a80", .36); q.fence(0, q.L, 0, 5.0, 10)
    # 본채 2층: 어두운 큰 유리, 두꺼운 흰 지붕판, 흰 발코니와 쇠난간
    b2 = [(1834.9, 382.6), (1839.0, 383.2), (1843.6, 382.9), (1843.9, 377.6), (1835.6, 376.8)]; F = body(h, b2, 6.2, yr, ("#8a3f30", "brick"), [(1837.0, 382.9), (1841.3, 383.05), (1843.75, 380.2)], side=("#8a3f30", "brick"), par=.0, roof="#a7a59e"); s1, s2, e = [A(h, *v) for v in F]
    s1.b(0, s1.L, 6.2, yr, .0, .05, st, skip="b"); s1.w(.9, 3.2, 10.9, 12.2, n=3, fc="#e6e8e6", gl="#8fa39c", z=.05); s2.b(0, s2.L, 6.2, yb, .0, .05, M("#3a3834", "stucco"), skip="b"); s2.b(0, s2.L, yb, yr, .0, .04, "#2a2e31", skip="b"); [s2.shop(8 + 90 * k, 92 + 90 * k, T(12.6), T(10.45), n=1, sash="black", back="#6f7f86", z=.06) for k in range(5)]
    slab(h, Pg([(1834.0, 384.2), (1839.4, 384.9), (1844.3, 384.4), (1844.4, 377.0), (1835.0, 376.2)]), yr - .1, yr + .28, "#e4e6e3"); slab(h, Pg([(1834.8, 383.0), (1834.7, 387.0), (1839.5, 387.5), (1843.4, 384.9), (1843.5, 383.0)]), yb - .06, yb + .16, "#e9eae7"); h.rail([(1834.8, 386.9), (1839.5, 387.4), (1843.3, 384.9)], .95, "#a9aeae", 1.5, 3, .04, y=lambda v: yb + .16, pick=.16, block=False)
    for x, z, c in ((1838.6, 386.6, "#3fa06a"), (1839.6, 386.4, "#e6e8e4"), (1840.6, 385.8, "#3fa06a")): D.cbox((x, yb + .3, z), (.5, .22, .35), PL(c)); bush_mark(D, x, yb + .52, z, .2, "shrub", .9)
    # 대문: 돌기둥 둘, 검은 문, 처마
    for x, z in ((1839.45, 387.55), (1841.35, 387.0)): g = h.gy(x, z); G.cbox((x, g + 1.05, z), (.62, 2.5, .62), st); G.cbox((x, g + 2.35, z), (.72, .12, .72), M("#dcd8cc", "stone")); W.fences.append([x, z, .42, round(g - .3, 2), round(g + 2.4, 2)])
    a, b = np.array([1839.8, 387.35]), np.array([1841.05, 387.0]); tt = (b - a) / math.dist(a, b); f = Fr(a, tt, np.array([-tt[1], tt[0]])); g = max(h.gy(*a), h.gy(*b)) + .18; f.box(G, -.05, 1.35, g - .6, g, -.5, .5, M("#a9a69d", "stone"), skip="d"); [f.box(D, x, x + .035, g, g + 1.95, -.03, .03, PL("#1c1d1f"), skip="") for x in np.arange(.02, 1.3, .13)]; f.box(D, 0, 1.3, g + .02, g + .9, -.02, .02, PL("#222326"), skip=""); [f.box(D, 0, 1.3, g + v, g + v + .06, -.035, .035, PL("#1c1d1f"), skip="") for v in (0, .9, 1.9)]; f.box(G, -.5, 1.8, g + 2.5, g + 2.62, -.4, .5, M("#d6d8d5", "rib"), skip=""); fence_(h, a, b, g - .7, g + 2.2)
    # 밤색 나무 담: 문기둥에서 모퉁이까지, 모퉁이 뒤로는 높게
    P0, P1, P2 = np.array([1841.65, 386.8]), np.array([1844.15, 384.2]), np.array([1844.1, 383.0]); tt = (P1 - P0) / math.dist(P0, P1); nn = np.array([-tt[1], tt[0]]); nn = nn if nn[0] > 0 else -nn; t_ = np.array([nn[1], -nn[0]]); fl = float(t_ @ tt) > 0; l = math.dist(P0, P1); fw = Fr(P0 if fl else P1, t_, nn); X = (lambda u: u) if fl else (lambda u: l - u); g0, g1 = h.gy(*(P0 + nn * .3)), h.gy(*(P1 + nn * .3)); top = lambda u: float(np.interp(u, [0, l - 1.7, l - .5, l], [g0 + 2.1, g0 + 2.2, g1 + 4.1, g1 + 4.25]))
    N = 24
    for k in range(N): u0, u1 = l * k / N, l * (k + 1) / N; a, b = sorted((X(u0), X(u1))); ya, yb_ = (top(u0), top(u1)) if X(u0) < X(u1) else (top(u1), top(u0)); lo = min(g0, g1) - .4; fw.quad(G, [(a, lo, 0), (b, lo, 0), (b, yb_, 0), (a, ya, 0)], wd); fw.quad(G, [(b, lo, -.08), (a, lo, -.08), (a, ya, -.08), (b, yb_, -.08)], wd); fw.quad(G, [(a, ya, 0), (b, yb_, 0), (b, yb_, -.08), (a, ya, -.08)], wd)
    for k in range(9): u = l * k / 8; x = X(u); fw.box(D, x - .05, x + .05, min(g0, g1) - .3, top(u) + .03, .0, .035, PL("#6b4129"), skip="b")
    for y in np.arange(.15, 2.0, .16): D.beam(fw.p(X(0), g0 + y, .012), fw.p(X(l), g1 + y, .012), .012, .02, PL("#5a3622"))
    fence_(h, P0, P1, min(g0, g1) - .4, g0 + 2.6); fence_(h, P1, P2, g1 - .4, g1 + 4); fence_(h, np.array([1841.4, 387.0]), P0, g0 - .4, g0 + 2.4); tt = (P2 - P1) / math.dist(P1, P2); f = Fr(P1, tt, np.array([-tt[1], tt[0]]) if -tt[1] > 0 else np.array([tt[1], -tt[0]])); f = Fr(P2, -tt, np.array([1., .04])) if float(np.array([f.n[1], -f.n[0]]) @ tt) < 0 else f; f.box(G, 0, math.dist(P1, P2), g1 - .4, g1 + 4.25, -.08, .0, wd, skip="d"); [f.box(D, x, x + .012, g1, g1 + 4.2, .0, .008, PL("#5a3622"), skip="b") for x in np.arange(.14, 1.2, .14)]
    # 오르는 검은 난간
    D.beam(V(1841.7, g0 + 3.2, 386.0), V(1843.9, g1 + 5.4, 383.7), .05, .05, PL("#222427")); [D.beam(V(1841.7 + 2.2 * k / 9, g0 + 2.2 + (2.0) * k / 9, 386.0 - 2.3 * k / 9), V(1841.7 + 2.2 * k / 9, g0 + 3.2 + (g1 + 2.2 - g0) * k / 9, 386.0 - 2.3 * k / 9), .025, .025, PL("#222427")) for k in range(10)]
    # 붉은 벽돌 동쪽 면: 흰 굽, 큰 창, 초록 차양, 흰 띠
    e.b(-.1, 4.75, 5.9, 7.45, .0, .5, M("#e3e5e6", "stucco"), skip="b"); e.w(.65, 3.4, 7.85, 9.5, n=2, fc="#e6e6e2", gl="#8fa09c", bar=.09, sill="#d6d4cc"); e.pvc(.5, 4.45, 9.5, .5, "#1f7a5a", .34); e.b(-.05, 5.25, 9.95, 10.35, .0, .06, M("#e6e6e2", "stucco"), skip="b"); e.b(-.05, 5.5, 10.35, 11.2, .0, .22, M("#e3e5e4", "stucco"), skip=""); e.b(-.05, 5.7, 10.35, 10.55, .0, .5, M("#dfe1e0", "stucco"), skip=""); [e.b(.3, 5.0, 11.35, 11.4, .02, .06, "#8a2f28", skip="b")]; e.b(5.05, 5.2, 6.4, 12.9, .0, .12, "#3a3d42", skip="b"); e.fence(-.1, e.L, .45, 5.8, 8.5)

def no21(h):
    """21번: 잿빛 돌판 단층, 파란 지붕 테"""
    W, D = h.W, h.W.D; p = [(1843.6, 377.1), (1840.7, 368.2), (1835.5, 369.0), (1835.5, 376.3)]; F = body(h, p, 6.2, 11.0, ("#b2b3b3", "slab"), [(1842.15, 372.65)], side=("#b2b3b3", "slab"), par=0, roof="#8f9598"); q = A(h, *F[0]); L = q.L
    for y in np.arange(6.95, 10.1, .52): q.b(0, L, y, y + .014, .0, .008, "#5d6163", skip="b")
    for j, y in enumerate(np.arange(6.43, 10.0, .52)): [q.b(x, x + .014, y, min(10.1, y + .52), .0, .008, "#5d6163", skip="b") for x in np.arange(.35 + .3 * (j % 2), L, .78)]
    q.b(-.05, L + .06, 10.1, 10.35, .0, .16, M("#a9aaaa", "stone"), skip=""); q.b(-.05, L + .06, 11.0, 11.14, -.4, .2, "#1d4f8c", skip=""); [q.b(x, x + .014, 10.36, 11.0, .0, .01, "#5d6163", skip="b") for x in np.arange(1.2, L, 1.25)]
    q.b(3.1, 4.45, 7.0, 9.2, .0, .06, "#4f5457", skip="b"); q.b(3.22, 4.33, 7.05, 9.1, .06, .1, "#7d7670", skip="b"); [q.b(3.6, 4.2, y, y + .025, .1, .105, "#4a4644", skip="b") for y in (7.6, 8.1, 8.6)]; q.b(3.3, 3.42, 7.9, 8.4, .1, .13, "#2c2f31", skip="b"); q.b(2.7, 4.6, 9.35, 9.52, .0, .5, M("#a9aaaa", "stone"), skip=""); q.b(3.15, 4.45, 6.3, 6.98, .0, .35, M("#b9bcbc", "stone")); q.b(3.15, 4.45, 6.3, 6.72, .35, .7, M("#b9bcbc", "stone")); q.t(2.75, 3.02, 8.15, 8.35, "21", "#2450a0", "#ffffff", z=.0, dep=.03)
    q.w(5.6, 7.2, 8.25, 9.3, n=2, fc="#e6e8e6", gl="#5c8a84"); q.tubes(5.55, 7.25, 8.2, 9.35, 14, z=.12); q.awn(*C(5.45, 7.35), T(9.62), T(9.2), .4, "#4a3a34", fall=.1); q.b(6.95, 7.6, 7.45, 8.2, .0, .22, "#e2b80f", skip="b"); q.b(6.9, 7.65, 7.4, 8.25, .0, .16, "#d9d6cc", skip="b"); q.w(.05, .75, 8.3, 9.1, n=2, fc="#e6e8e6", gl="#4a5a5c"); q.tubes(.02, .8, 8.25, 9.15, 7, z=.12); q.b(-.05, L, 6.0, 6.9, .0, .14, M("#a5a7a7", "stone"), skip="b"); q.fence(0, L, .05, 5.8, 9)
    for a, r in ((7.5, .45), (8.1, .55), (8.7, .5), (9.3, .5)): x, z = q.uv(a, .6); g = h.gy(x, z); cone_(D, x, z, g, .17, .22, .34, PL("#8a4632"), n=10); bush_mark(D, x, g + .4 + r * .7, z, r, "shrub", 1.15); W.fences.append([round(x, 2), round(z, 2), .22, round(g - .2, 2), round(g + 1.2, 2)])

def no23(h):
    """크림빛 2층집(초록 쇠계단)과 검붉은 단층(옥상 화분)"""
    W, G, D = h.W, h.W.G, h.W.D; cm = ("#e8dfc6", "stucco"); gs = PL("#1f6a42"); p = [(1841.0, 367.4), (1839.35, 360.4), (1833.1, 361.6), (1834.5, 368.8)]; o0 = np.array(p[0]); L = math.dist(p[0], p[1]); t = (np.array(p[1]) - o0) / L; n = np.array([-t[1], t[0]]); f0 = Fr(o0, t, n); o = lambda a, z: f0.uv(a, z)
    mn = [o(.0, -1.5), o(L, -1.5), p[2], p[3]]; F = body(h, mn, 5.7, 12.6, cm, [o(L / 2, -1.5)], side=cm, par=.4, capcol="#d6d2c4"); m = A(h, *F[0]); bx = [o(1.35, -1.55), o(1.35, 0), o(6.1, 0), o(6.1, -1.55)]; F = body(h, bx, 5.6, 8.95, ("#e9e6db", "stucco"), [o(3.7, 0)], side=("#e9e6db", "stucco"), par=.12, roof="#b9b6ac"); q = A(h, *F[0])
    m.b(-.3, 1.6, 8.85, 9.1, .0, .5, M("#b7b8b4", "stone"), skip=""); m.w(.15, .95, 10.35, 10.95, n=2, fc="#eceeec", gl="#5b6d78"); m.w(1.95, 2.7, 10.2, 10.85, n=2, fc="#2c3a36", gl="#a9b0a2"); m.b(2.85, 3.55, 9.15, 11.0, .0, .06, "#2c4038", skip="b"); [m.b(a, a + .28, 9.9, 10.7, .06, .08, "#5a7468", skip="b") for a in (2.9, 3.23)]; m.b(3.75, 5.55, 9.85, 11.25, .0, .06, "#8f9290", skip="b"); m.w(3.95, 5.35, 10.0, 11.1, n=2, fc="#eceeec", gl="#56738a", z=.06); m.w(.5, 1.25, 7.3, 8.0, n=2, fc="#2c2f31", gl="#4a5250"); m.b(3.6, 6.0, 8.95, 9.35, .0, .1, M("#a9aaa6", "stone"), skip="b"); q.ac(300, T(9.0), y=9.08, z=-.7)
    q.b(.75, 1.95, 6.35, 8.2, .0, .06, "#3a4240", skip="b"); q.b(.8, 1.25, 6.4, 8.15, .06, .08, "#1d2220", skip="b"); q.b(1.3, 1.9, 6.4, 8.15, .06, .1, "#4a5a52", skip="b"); q.b(.0, .78, 6.35, 8.2, .06, .12, "#e6e7e4", skip=""); q.pvc(.3, 2.05, 8.35, .55, "#2a7a66", .3); q.step(*C(.95, 1.95), 1, .55, 6.32, "#c9c7bf"); q.w(2.75, 3.75, 7.55, 8.25, n=2, fc="#e6e8e6", gl="#55605f"); q.tubes(2.7, 3.8, 7.5, 8.3, 9, z=.12); q.b(2.05, 2.3, 7.45, 7.65, .0, .1, "#d9dad6", skip="b"); q.fence(0, q.L, 0, 5.4, 8.5); fence_(h, np.array(o(1.35, 0)), np.array(o(1.35, -1.5)), 5.4, 8.5); fence_(h, np.array(o(-.1, -1.5)), np.array(o(1.35, -1.5)), 5.4, 8.5); q.b(-.02, 4.8, 5.6, 6.35, .0, .1, M("#c9c9c4", "stucco"), skip="b")
    # 초록 쇠계단: 땅에서 오른쪽 위 참으로
    A_, B_ = o(-.55, -.2), o(1.75, -.2); g = h.gy(*A_)
    for z in (-.2, -1.0): a, b = o(-.55, z), o(1.75, z); D.beam(V(a[0], g + .05, a[1]), V(b[0], 9.05, b[1]), .07, .16, gs); D.beam(V(a[0], g + 1.0, a[1]), V(b[0], 10.0, b[1]), .05, .05, gs); [D.beam(V(*(lambda c, e: (c[0], g + .05 + (9.0 - g) * e, c[1]))(o(-.55 + 2.3 * e, z), e)), V(*(lambda c, e: (c[0], g + 1.0 + (9.0 - g) * e, c[1]))(o(-.55 + 2.3 * e, z), e)), .04, .04, gs) for e in (.02, .35, .68, .98)]
    for k in range(15): e = (k + .5) / 15; Fr(o(-.55 + 2.3 * e, -.6), t, n).box(D, -.11, .11, g + .1 + (8.95 - g) * e, g + .13 + (8.95 - g) * e, -.4, .4, gs, skip="")
    fr3 = Fr(o(2.6, -.75), t, n); fr3.box(D, -.9, .95, 9.02, 9.1, -.75, .6, gs, skip=""); h.rail([o(1.75, -.12), o(3.55, -.12), o(3.55, -1.45)], .95, "#1f6a42", .9, 4, .04, y=lambda v: 9.1, block=False); [D.beam(V(*(lambda c: (c[0], 8.9, c[1]))(o(a, -.15))), V(*(lambda c: (c[0], 9.05, c[1]))(o(a, -.15))), .06, .06, gs) for a in (1.8, 3.5)]; W.fences.append([*(round(float(v), 2) for v in (*A_, *B_)), round(g - .3, 2), round(g + 3, 2)])
    a, b = np.array(o(.4, -1.25)), np.array(o(2.8, -1.25)); [Fr(a + (b - a) * (k + .5) / 18, t, n).box(D, -.09, .09, 12.6 - 3.4 * (k + .5) / 18 - .22, 12.6 - 3.4 * (k + .5) / 18, -.24, .36, PL("#b3b4b0"), skip="") for k in range(18)]; D.beam(V(b[0], 10.2, b[1]), V(a[0], 13.5, a[1]), .05, .05, gs)
    for a, r in ((-.6, .55), (.1, .6), (.7, .5), (2.4, .4), (3.0, .45), (3.4, .5)): x, z = o(a, .5); gg = h.gy(x, z); bush_mark(D, x, gg + r * .85, z, r, "shrub", 1.25)
    x, z = o(.55, .8); D.cbox((x, h.gy(x, z) + .28, z), (.42, .6, .36), M("#a7a69e", "rubble"))
    # ── 4770: 검붉은 단층 ──
    p = [(1837.5, 359.9), (1836.2, 353.1), (1828.5, 354.6), (1829.8, 361.3)]; rd, r2 = ("#7c2f29", "stucco"), ("#a85048", "stucco"); F = body(h, p, 5.0, 8.3, rd, [(1836.85, 356.5)], side=rd, par=0, roof="#5a7a66"); q = A(h, *F[0]); L = q.L; q.b(-.05, 3.75, 7.55, 8.35, .0, .16, M(*rd), skip="b"); q.b(-.08, 3.8, 8.35, 8.47, -.4, .22, "#2f7a5a", skip=""); q.b(.0, 1.55, 5.2, 7.5, .0, .05, M("#8a3a32", "brick"), skip="b"); q.b(1.6, 2.65, 5.35, 7.25, -.02, .02, "#1f5a34", skip="b"); [q.b(1.68 + .13 * k, 1.7 + .13 * k, 5.4, 7.2, .02, .035, "#17452a", skip="b") for k in range(8)]; q.b(2.65, 3.75, 5.2, 7.5, .0, .05, M("#6e2a25", "stucco"), skip="b"); q.b(.35, .8, 6.6, 7.0, .05, .1, "#e6e7e4", skip="b"); [q.b(.38, .77, 6.64 + .08 * k, 6.66 + .08 * k, .1, .11, "#b9bbb8", skip="b") for k in range(5)]; q.b(-.05, 3.8, 5.0, 5.5, .0, .5, M("#2f6a4e", "stucco"), skip="b"); q.t(2.75, 3.0, 7.2, 7.4, "25", "#2450a0", "#ffffff", z=.05, dep=.02) if 0 else None
    q.b(3.8, L + .05, 5.0, 8.75, .0, .1, M(*r2), skip="b"); q.b(3.75, L + .1, 8.75, 8.86, -.4, .2, "#2f78a8", skip=""); q.w(4.9, 5.7, 7.0, 7.9, n=2, fc="#e6e8e6", gl="#7c8a88", z=.1); q.tubes(4.85, 5.75, 6.95, 7.95, 8, z=.2); q.awn(*C(4.7, 5.9), T(8.3), T(7.95), .4, "#8fa9a4", fall=.06); q.fence(0, L, .05, 4.8, 8)
    for k, a in enumerate((.3, .75, 1.2, 1.7, 2.2, 2.75, 3.2)): x, z = q.uv(a, -.12); cone_(D, x, z, 8.47, .14, .2, .28, PL(("#3a4650", "#4a4a46", "#5a3a2c", "#2f5f8c")[k % 4]), n=10); bush_mark(D, x, 9.1 + .1 * (k % 3), z, .36, "shrub", 1.35)
    for a, r in ((3.6, .5), (4.2, .6), (4.9, .6), (5.5, .5)): x, z = q.uv(a, .55); g = h.gy(x, z); cone_(D, x, z, g, .2, .26, .4, PL("#a4563c"), n=10); bush_mark(D, x, g + .45 + r * .75, z, r, "shrub", 1.2); W.fences.append([round(x, 2), round(z, 2), .27, round(g - .2, 2), round(g + 1.3, 2)])

def eastn(h):
    """동쪽 북편: 24번 붉은 벽돌집과 빨간 기와집"""
    W, G, D = h.W, h.W.G, h.W.D; F = body(h, Q.E24, 5.5, 8.9, ("#8f3426", "brick"), [(1847.5, 363.45)], side=("#8f3426", "brick"), par=0, roof="#b9bcbe"); q = A(h, *F[0]); L = q.L; wt = M("#dfe2e4", "stucco"); gn = "#2f9a80"
    q.b(-.1, L + .12, 8.8, 9.9, .0, .22, wt, skip=""); q.b(5.8, L + .12, 9.9, 10.6, -2.2, .22, wt, skip=""); q.b(2.6, 5.8, 9.9, 10.75, -3.0, -1.2, M("#e6ddb8", "stucco"), skip=""); q.b(-.02, L + .02, 5.3, 6.3, .0, .07, M("#a9adae", "stucco"), skip="b"); q.b(5.8, 8.0, 5.6, 6.1, .07, .4, M("#b9b7ae", "stone"), skip="b") if 0 else None
    q.w(.95, 2.55, 7.55, 8.65, n=2, fc="#e6e8e6", gl="#aab3b2"); q.tubes(.9, 2.6, 7.45, 8.75, 12, z=.16, col="#d9dcdb"); q.pvc(.85, 2.7, 8.35, .55, gn, .4); q.b(3.12, 4.5, 6.3, 8.2, .0, .06, "#1f6f58", skip="b"); q.b(3.2, 3.62, 6.35, 8.1, .06, .09, "#2f8a70", skip="b"); q.b(3.68, 4.42, 6.35, 8.1, .06, .11, "#2f8a70", skip="b"); q.b(3.86, 4.24, 6.7, 7.8, .11, .12, "#b9c9a8", skip="b"); q.pvc(3.1, 5.25, 8.15, .7, gn, .34); q.b(2.85, 2.93, 6.0, 8.8, .0, .1, "#b5602f", skip="b")
    q.w(5.4, 6.4, 7.5, 8.05, n=2, fc="#e6e8e6", gl="#7f8f8d"); q.tubes(5.35, 6.45, 7.4, 8.1, 9, z=.14); q.pvc(5.3, 6.75, 7.95, .4, gn, .32); q.t(4.65, 4.9, 7.95, 8.15, "24", "#2450a0", "#ffffff", z=.0, dep=.03); q.b(4.65, 5.15, 7.45, 7.75, .0, .16, "#e2e0d6", skip="b"); q.b(7.15, 7.7, 7.15, 7.75, .0, .3, "#e2c21c", skip="b"); q.b(6.95, 7.15, 7.2, 8.0, .0, .16, "#cfd0cc", skip="b")
    q.b(3.0, 4.75, 5.4, 6.28, .0, .85, M("#c3c3be", "stone")); q.fence(0, L, .05, 5.2, 8.5); q.fence(3.0, 4.75, .8, 5.2, 6.3)
    x, z = q.uv(7.45, .55); g = h.gy(x, z); cone_(G, x, z, g, .3, .38, .62, PL("#9a3a28"), n=16); bush_mark(D, x, g + 1.05, z, .5, "shrub", 1.0); W.fences.append([round(x, 2), round(z, 2), .38, round(g - .2, 2), round(g + 1.4, 2)])
    q.b(-.1, .75, 5.6, 6.6, .3, .95, M("#6a5442", "wood"), skip=""); [bush_mark(D, *(lambda c: (c[0], 6.85, c[1]))(q.uv(a, .6)), .26, "shrub", 1.0) for a in (.1, .5)]; q.fence(-.1, .75, .8, 5.3, 7)
    for a, r, c in ((1.2, .34, "#eceeec"), (1.65, .42, "#a83a28"), (2.3, .45, "#a83a28"), (2.75, .2, "#a8683a")): x, z = q.uv(a, .5); g = h.gy(x, z); cone_(D, x, z, g, .16, .22, .4, PL(c), n=12); bush_mark(D, x, g + .45 + r * .8, z, r, "shrub", 1.3)
    # 빨간 기와집
    p = Q.H25; F = body(h, p, 5.0, 7.9, ("#d3c7a8", "tile"), [(1845.06, 354.25)], side=("#d3c7a8", "stucco"), par=0, roof=None); q = A(h, *F[0]); L = q.L; q.b(-.02, L, 4.9, 6.7, .0, .08, M("#7a6250", "brick"), skip="b")
    for a, b in ((.4, 2.4), (3.0, 4.7), (6.4, L - .15)): q.w(a, b, 6.85, 7.75, n=4, fc="#e6e8e6", gl="#8b9490", z=.08)
    q.b(4.85, 5.2, 4.9, 7.9, .0, .16, M("#ddd3b6", "stucco"), skip="b"); q.b(5.95, 6.3, 4.9, 7.9, .0, .16, M("#ddd3b6", "stucco"), skip="b"); q.b(5.2, 5.95, 5.35, 7.6, .08, .12, "#dfe2e0", skip="b"); q.quad if 0 else None; f = q.f; [f.quad(G, v, PL("#3f7a68")) for v in ([(-L / 2, 7.95, .75), (L / 2, 7.95, .75), (L / 2, 8.3, .0), (-L / 2, 8.3, .0)], [(L / 2, 7.95, .75), (-L / 2, 7.95, .75), (-L / 2, 8.3, .0), (L / 2, 8.3, .0)])]; q.fence(0, L, .05, 4.7, 8)
    r = np.array(ring_cw(Pg([(1853.8, 354.9), (1855.4, 349.2), (1850.1, 346.8), (1843.7, 348.9), (1846.1, 358.3)]))); c = np.array([1849.7, 352.2]); ro = [c + (v - c) * 1.08 for v in r]; tl = M("#d8402f", "tiles"); ax = np.array([.95, -.31]); r0, r1 = c - ax * 1.9, c + ax * 1.9; near = lambda v: r0 if math.dist(v, r0) < math.dist(v, r1) else r1; H0, H1 = 8.15, 10.1
    for i in range(len(ro)):
        a, b = ro[i], ro[(i + 1) % len(ro)]; na, nb = near(a), near(b); A1, B1, B2, A2 = V(a[0], H0, a[1]), V(b[0], H0, b[1]), V(nb[0], H1, nb[1]), V(na[0], H1, na[1]); same = na is nb; tris = [(A1, B1, B2)] if same else [(A1, B1, B2), (A1, B2, A2)]
        for t_ in tris: G.tri(*t_, tl); G.tri(*t_[::-1], M("#7a5a48", "stucco"))
    D.beam(V(r0[0], H1 + .06, r0[1]), V(r1[0], H1 + .06, r1[1]), .2, .16, PL("#8f2a22"))

def houses(h): cafe(h); no3(h); no5(h); no7(h); haedream(h); puppet(h); no13(h); no21(h); no23(h); eastn(h)
