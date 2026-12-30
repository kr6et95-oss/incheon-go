"""배다리 사거리 구역의 집과 지하도 어귀(baedari_x1.py 가 불러 써요). 높이는 '길 위 몇 m' 로 재서 GG 를 더했어요."""
from cnkit import *
from paeru_jayu1 import fence_
from paeru_jayu2 import tw
import baedari_book as B1
from baedari_book import Pg, P, body
GG = 1.5
T = lambda m: 391.5 - (m - 2.5) * 100                                             # 길 위 m → P 의 화소
wh, dk = PL("#efede8"), PL("#1d1f21")
# ── 꺼진 바닥 ──
FL2, TP2 = -1.15, 2.0; A2X, B2X = 1588.6, 1591.05                                  # 입구②: 계단참 바닥 · 어귀 턱 윗면 · 안쪽 너비
FL1, TP1 = -1.1, 2.0
E1A, E1D = np.array([1578.6, 274.25]), np.array([.9114, -.4115])                     # 입구①: 어귀 가운데와 내려가는 쪽(송림로를 따라 동쪽)
E1N = np.array([.4115, .9114])
def e1(u, v): q = E1A + E1D * u + E1N * v; return float(q[0]), float(q[1])
def pit2(h):
    st = Pg([(A2X, 297.4), (B2X, 297.4), (B2X, 289.65), (A2X, 290.75)]).intersection(h.Z)
    return h.level(st, lambda x, z: np.interp(np.asarray(z, float), [292.2, 297.4], [FL2, TP2]) - .3, fit=False)
def pit1(h):
    st = Pg([e1(1.0, -1.1), e1(1.0, 1.1), e1(8.6, 1.1), e1(8.6, -1.1)]).intersection(h.Z)
    return h.level(st, lambda x, z: np.interp((np.asarray(x, float) - E1A[0]) * E1D[0] + (np.asarray(z, float) - E1A[1]) * E1D[1], [1.0, 6.4], [TP1, FL1]) - .3, fit=False)

def dome(h, P0, P1, P2, P3, y0, hh, n=12, m=10):
    """청록 유리 지붕: 네 모서리(P0-P1 긴 북쪽 줄, P3-P2 남쪽 줄) 사이의 둥근 덮개. 양 끝은 낮아져요"""
    G, D = h.W.G, h.W.D; q = lambda s, u: (np.array(P0) + (np.array(P1) - P0) * s) * (1 - u) + (np.array(P3) + (np.array(P2) - P3) * s) * u; Y = lambda s, u: y0 + hh * math.sin(math.pi * u) ** .75 * min(1, math.sin(math.pi * min(s, 1 - s) / .26 / 2) ** .6 if min(s, 1 - s) < .26 else 1); V_ = lambda s, u: (lambda c: V(c[0], Y(s, u), c[1]))(q(s, u)); teal = [M(c, "plain") for c in ("#4f9d97", "#57a69f", "#4a958f")]
    for i in range(n):
        for j in range(m):
            a, b, u, v = i / n, (i + 1) / n, j / m, (j + 1) / m; c = teal[(i + j) % 3]; G.quad(V_(a, u), V_(a, v), V_(b, v), V_(b, u), c); G.quad(V_(b, u), V_(b, v), V_(a, v), V_(a, u), shade(c, .25))
    fr = PL("#cfe0dc")
    for i in range(0, n + 1, 2): [D.beam(V_(i / n, j / m) + V(0, .02, 0), V_(i / n, (j + 1) / m) + V(0, .02, 0), .05, .04, fr) for j in range(m)]
    for u in (0, .33, .67, 1): [D.beam(V_(i / n, u) + V(0, .02, 0), V_((i + 1) / n, u) + V(0, .02, 0), .05, .04, fr) for i in range(n)]

def board_(h, x, z, n_, legs=1.6):
    """'배다리지하도상가(공예상가)' 붉은 간판과 청록 틀"""
    n_ = np.array(n_, float) / np.hypot(*n_); f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); D, G = h.W.D, h.W.G; g = h.gy(x, z); y0 = g + legs; [f.box(D, e - .06, e + .06, g - .3, y0 + .1, -.06, .06, PL("#8fa3a0"), skip="") for e in (-1.25, 1.25)]; f.box(G, -1.6, 1.6, y0, y0 + 1.35, -.14, .14, M("#a84a3c", "stucco"), skip=""); te = PL("#3fa79a")
    for a, b, c, d in ((-1.72, 1.72, 1.35, 1.47), (-1.72, 1.72, -.12, .0), (-1.72, -1.6, -.12, 1.47), (1.6, 1.72, -.12, 1.47)): f.box(D, a, b, y0 + c, y0 + d, -.18, .18, te, skip="")
    for s in (1, -1): fs = f if s > 0 else Fr((x, z), -f.t, -n_); h.W.sign(fs, 0, y0 + .82, .155, 2.9, .62, "배다리지하도상가", ("#a84a3c", "#f3efe6"), bare=True); h.W.sign(fs, .85, y0 + .34, .155, 1.2, .3, "(공예상가)", ("#a84a3c", "#e9c93a"), bare=True)
    [h.W.fences.append([round(f.uv(e, 0)[0], 2), round(f.uv(e, 0)[1], 2), .12, round(g - .3, 2), round(g + 1.8, 2)]) for e in (-1.25, 1.25)]

def pylon(h, x, z, n_, num, col="#2e3236", foot="#66798a"):
    n_ = np.array(n_, float) / np.hypot(*n_); f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); g = h.gy(x, z); G, D = h.W.G, h.W.D; f.box(G, -.21, .21, g - .1, g + .85, -.21, .21, PL(foot), skip=""); f.box(G, -.2, .2, g + .85, g + 2.6, -.2, .2, PL(col), skip=""); f.box(D, -.22, .22, g + 2.6, g + 2.66, -.22, .22, PL("#4a4f54"), skip="")
    for t, nn in ((f.t, f.n), (-f.t, -f.n), (np.array([f.n[1], -f.n[0]]) * -1, -f.t * -1.0 * -1)):
        pass
    for fr in (f, Fr((x, z), -f.t, -f.n)): h.W.sign(fr, 0, g + 1.75, .206, .3, 1.35, "배다리지하도상가", (col, "#e3cf3a"), vertical=True, bare=True); h.W.sign(fr, 0, g + 1.0, .206, .28, .24, num, (col, "#f1efe8"), bare=True)
    h.W.fences.append([round(x, 2), round(z, 2), .28, round(g - .3, 2), round(g + 2.5, 2)])

def entrances(h):
    W, G, D = h.W, h.W.G, h.W.D; cr = "#cbc0ab"; inn = M("#e9e8e3", "gtile"); rail = PL("#b9bec0")
    # ── 입구② (조흥수산회 앞) ──
    top = GG + .92; ow = [(1588.35, 298.3), (1588.35, 290.45), (1595.9, 287.35), (1596.9, 289.9), (1591.3, 292.2), (1591.3, 298.3)]
    for a, b in zip(ow, ow[1:]): L_ = [a, b]; h.wall(L_, top, cr, mat="stone", th=.24, side=tw([*ow, ow[0]], (1589.8, 292.0)), y0=.9, capc="#d6ccb8", caph=.1, capw=.05, step=1.1); fence_(h, a, b, -1.6, top + .6); h.walls.append(LineString(L_))
    for x, n_ in ((A2X - .02, 1), (B2X + .02, -1)): f = Fr((x, 298.3) if n_ > 0 else (x, 290.0), np.array([0, -1.0 * n_]), np.array([1.0 * n_, 0])); ln = 7.9 if n_ > 0 else 8.3; f.box(G, 0, ln, FL2 - .3, top - .02, -.1, .0, inn, skip="d"); [D.beam(V(x + .08 * n_, a_, za), V(x + .08 * n_, b_, zb), .05, .05, rail) for za, zb, a_, b_ in ((297.4, 292.2, TP2 + .85, FL2 + .85), (292.2, 291.0, FL2 + .85, FL2 + .85))]
    f = Fr((1588.4, 290.6), np.array([.925, -.38]), np.array([.38, .925])); f.box(G, 0, 2.9, FL2 - .3, top - .02, -.05, .02, inn, skip="d")
    h.flight((1589.82, 292.2), (1589.82, 297.4), 2.44, FL2, TP2, 18, "#bdb9ae", "stone", .35); f = Fr((1589.82, 297.4), np.array([1.0, 0]), np.array([0, 1.0])); g = h.gy(1589.8, 299.4); f.box(G, -1.25, 1.25, g - .3, TP2, 0, .9, M("#c3beb2", "stone"), skip="d"); h.flight((1589.82, 299.15), (1589.82, 298.28), 2.5, g, TP2, 3, "#c3beb2", "stone", .3); [D.beam(V(1588.7, TP2 - .15 * k + .004, 298.3 + .29 * k), V(1590.95, TP2 - .15 * k + .004, 298.3 + .29 * k), .05, .01, PL("#d9ad3a")) for k in range(3)]
    G.quad(V(A2X, FL2, 292.25), V(B2X, FL2, 292.25), V(B2X, FL2, 289.5), V(A2X, FL2, 290.5), M("#bdb9ae", "slab"))
    fd = Fr((B2X - .02, 290.9), np.array([0, 1.0]), np.array([-1.0, 0])); fd.box(G, -1.25, 1.3, FL2, FL2 + 2.5, -.02, .05, PL("#3a4042"), skip="b"); W.F.quad(fd.uv(-1.05, .06), fd.uv(1.1, .06), FL2 + .02, FL2 + 2.15, M("#6f7a7c", "plain"), "door", n=2, ch=2.13, seed=3, sash="silver"); W.sign(fd, 0, FL2 + 2.32, .07, 1.9, .26, "배다리지하도상가", ("#3a4042", "#e9e5da"), bare=True)
    cap(G, Pg([(1591.3, 292.2), (1591.3, 289.25), (1595.9, 287.35), (1596.9, 289.9)]), top - .1, M("#55605f", "stucco"))
    dome(h, (1588.45, 290.5), (1595.85, 287.4), (1597.0, 290.0), (1588.45, 294.1), top + .05, .62)
    f = Fr((1588.3, 292.2), np.array([0, 1.0]), np.array([-1.0, 0])); f.box(D, -.3, .3, GG + .1, GG + .78, .0, .03, PL("#c8283c"), skip="b"); W.sign(f, 0, GG + .27, .04, .5, .2, "대피소", ("#c8283c", "#f4f2ee"), bare=True); disc_ = lambda r, c, z: [D.tri(f.p(0, GG + .56, z), f.p(r * math.cos(a), GG + .56 + r * math.sin(a), z), f.p(r * math.cos(b), GG + .56 + r * math.sin(b), z), PL(c)) for a, b in zip(np.linspace(0, 6.2832, 15), np.linspace(0, 6.2832, 15)[1:])]; disc_(.16, "#f4f2ee", .035); disc_(.09, "#c8283c", .04)
    board_(h, 1597.6, 287.6, (-.92, .39), 1.55); pylon(h, 1588.35, 299.0, (-1, .1), "2")
    x, z = 1587.95, 294.5; g = h.gy(x, z); st = PL("#a9afb1"); cone_(G, x, z, g, .07, .07, 3.1, st, n=10); f = Fr((x, z), np.array([-.35, .94]) * 1.0, np.array([-.94, -.35])); f.box(G, -.72, .72, g + 3.1, g + 4.35, -.05, .05, PL("#e4e7e8"), skip=""); W.fences.append([x, z, .12, round(g - .3, 2), 3.6]); f.box(D, -.42, .66, g + 3.17, g + 4.28, .05, .06, PL("#2a56a6"), skip="b"); [W.sign(f, .12, g + y, .07, .98, .34, t_, ("#2a56a6", "#f1f4f6"), bare=True) for y, t_ in ((4.02, "제물포구송림청사"), (3.7, "제물포구의회"), (3.36, "인천세무서"))]
    f = Fr((1587.75, 293.6), np.array([.05, 1.0]), np.array([-1.0, .05])); f.box(G, -.55, .55, g - .02, g + 2.45, -.03, .03, PL("#f1f1ee"), skip=""); [W.sign(f, 0, g + y, .035, w_, hh, t_, ("#f1f1ee", "#7e8184"), bare=True) for y, w_, hh, t_ in ((2.15, .8, .34, "공사안내"), (1.62, .62, .5, "전방"), (1.1, .9, .5, "300m"), (.55, .9, .24, "인천광역시"), (.3, .95, .22, "종합건설본부"))]; W.fences.append([1587.75, 293.05, 1587.75, 294.15, round(g - .3, 2), round(g + 2.4, 2)])
    # 어귀 앞: 남색 볼라드, 파랑·빨강·노랑 상자 걸상, 소화전과 노랑·검정 보호대
    for x, z in ((1589.2, 300.0), (1589.4, 301.7)): h.bollard(x, z, col="#23365f", h=.9, r=.1, band="#e9e9e4")
    x, z = 1590.3, 300.9; g = h.gy(x, z); f = Fr((x, z), np.array([0, 1.0]), np.array([-1.0, 0])); [f.box(D, a, b, g, g + .42, -.2, .2, PL(c), skip="") for a, b, c in ((-.42, -.3, "#2f6fb0"), (.3, .42, "#c8322c"))]; f.box(D, -.45, .45, g + .42, g + .5, -.24, .24, PL("#e0b030"), skip=""); W.fences.append([x, z - .4, x, z + .4, round(g - .3, 2), round(g + .5, 2)])
    x, z = 1590.7, 308.6; g = h.gy(x, z); rc = PL("#b8242c"); cone_(D, x, z, g, .12, .1, .55, rc, n=10); cone_(D, x, z, g + .55, .12, .03, .14, rc, n=10); D.cbox((x, g + .4, z), (.34, .1, .1), rc)
    for e in (-.55, .55):
        P_ = [V(x + .0, g + y, z + e + u) for u, y in ((-.28, 0), (-.28, .45), (-.16, .6), (.16, .6), (.28, .45), (.28, 0))]; [D.beam(p, q, .08, .08, PL(("#e0b72e", "#2a2a2c")[k % 2])) for k, (p, q) in enumerate(zip(P_, P_[1:]))]
    W.fences.append([x, z - .85, x, z + .85, round(g - .3, 2), round(g + .6, 2)])
    # ── 입구① (송림로 북쪽) ──
    top = GG + .95; ow = [e1(0, 1.35), e1(8.9, 1.35), e1(8.9, -1.35), e1(0, -1.35)]
    for a, b in zip(ow, ow[1:]): h.wall([a, b], top, cr, mat="stone", th=.24, side=tw([*ow, ow[0]], e1(4, 0)), y0=.9, capc="#d6ccb8", caph=.1, capw=.05, step=1.1); fence_(h, a, b, -1.5, top + .6); h.walls.append(LineString([a, b]))
    for v, s in ((1.12, -1), (-1.12, 1)): f = Fr(e1(0, v) if s > 0 else e1(8.6, v), E1D * s, E1N * s); f.box(G, 0, 8.6, FL1 - .3, top - .02, -.12, .0, inn, skip="d"); a_, b_ = e1(1.0, v + .08 * s), e1(6.4, v + .08 * s); D.beam(V(a_[0], TP1 + .85, a_[1]), V(b_[0], FL1 + .85, b_[1]), .05, .05, rail)
    h.flight(e1(6.4, 0), e1(1.0, 0), 2.2, FL1, TP1, 18, "#bdb9ae", "stone", .35); f = Fr(e1(0, 0), E1N * -1.0, E1D * 1.0); g = h.gy(*e1(-1.1, 0)); f.box(G, -1.12, 1.12, g - .3, TP1, 0, 1.02, M("#c3beb2", "stone"), skip="d"); h.flight(e1(-.87, 0), e1(.02, 0), 2.6, g, TP1, 3, "#c3beb2", "stone", .3)
    q = [e1(6.35, 1.12), e1(8.6, 1.12), e1(8.6, -1.12), e1(6.35, -1.12)]; G.quad(*[V(a, FL1, b) for a, b in q], M("#bdb9ae", "slab")); fd = Fr(e1(8.45, 0), E1N * 1.0, E1D * -1.0); fd.box(G, -1.12, 1.12, FL1, top, -.02, .05, PL("#3a4042"), skip="b"); W.F.quad(fd.uv(-.98, .06), fd.uv(.98, .06), FL1 + .02, FL1 + 2.15, M("#6f7a7c", "plain"), "door", n=2, ch=2.13, seed=4, sash="silver"); W.sign(fd, 0, FL1 + 2.34, .07, 1.8, .26, "배다리지하도상가", ("#3a4042", "#e9e5da"), bare=True)
    dome(h, e1(3.6, -1.3), e1(8.85, -1.3), e1(8.85, 1.3), e1(3.6, 1.3), top + .05, .6); board_(h, *e1(9.4, -.4), (-.93, .37), 1.55); pylon(h, *e1(-.25, 1.75), (-.93, .37), "1", foot="#4a3a36")
    f = Fr(e1(11.4, -.2), E1N * -1.0, E1D * -1.0); a = np.array(e1(10.2, -1.35)); fb = Fr(a, E1D, E1N); g = h.gy(*a); [fb.box(G, x0, x1, g + .0, g + 2.35, z0, z1, M("#4a2f28", "hwood"), skip="") for x0, x1, z0, z1 in ((0, 2.4, 2.4, 2.46), (0, .06, 0, 2.4), (2.34, 2.4, 0, 2.4))]; fence_(h, fb.uv(0, 0), fb.uv(0, 2.4), g - .3, g + 2.3); fence_(h, fb.uv(0, 2.4), fb.uv(2.4, 2.4), g - .3, g + 2.3)

def houses(h):
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; import baedari_x1 as X
    # ── 조흥수산회 (옛 2층, 민트빛) ──
    mint = "#a9cdc2"; fs = body(h, X.B4706, GG + .1, GG + 8.05, (mint, "stucco"), [(1594.85, 294.8), (1601.35, 289.35)], side=("#9fc0b6", "stucco"), par=0, roof="#8b9a8c")
    for k, (f, L) in enumerate(fs):
        q = P(h, f, L, 0, L * 100, gy=GG, sc=.01); f.box(G, -L / 2 - .12, L / 2 + .12, GG + 8.0, GG + 8.2, -.3, .16, M("#7c8b62", "tiles"), skip=""); f.box(G, -L / 2 - .05, L / 2 + .05, GG + 7.55, GG + 8.0, -.1, .08, M("#b7d5cb", "stucco"), skip=""); f.box(G, -L / 2, L / 2, GG + 6.0, GG + 6.12, .0, .06, M("#8fb5aa", "stucco"), skip="b"); f.box(G, -L / 2 - .06, L / 2 + .06, GG + 2.85, GG + 3.15, -.05, .16, M("#e4e2da", "stucco"), skip="")
        wins = ((.80, 1.75), (2.15, 3.1), (3.5, 4.4)) if k == 0 else [(L - b, L - a) for a, b in ((1.3, 2.1), (2.95, 3.75), (4.5, 5.35), (6.1, 6.95), (7.65, 8.45), (9.25, 10.05), (10.85, 11.65), (12.45, 13.2))]
        for a, b in wins: q.win(a * 100, b * 100, T(6.0), T(4.0), 1, "#e6e4dc", "#5f7072", mid=.5, z=-.0, bar=.08, sill="#dfe0d8")
        q.box(0, L * 100, T(2.85), T(2.3), .0, .75 if k == 0 else .55, M("#c9c7bf", "rib")); q.box(0, L * 100, T(2.3), T(2.2), .0, .7 if k == 0 else .5, PL("#8b857a"))
        if k == 0:
            for t_, a in (("조", 1.35), ("흥", 3.75)): W.sign(f, a - L / 2, GG + 6.9, .05, 1.0, 1.15, t_, (mint, "#6b3a30"), bare=True)
            for a, b in ((.25, 2.3), (2.7, 4.85)): q.box(a * 100, b * 100, T(1.98), T(-.02), .0, .05, M("#a3a7a8", "stucco")); [q.box(a * 100, b * 100, T(y + .02), T(y), .05, .065, "#7f8486", skip="b") for y in np.arange(.08, 1.95, .11)]
            q.box(230, 270, T(2.1), T(0), .0, .1, M("#8d6f5c", "pbrick")); q.sign(236, 262, T(1.75), T(1.45), "119", "#c8283c", "#f4f2ee", z=.1, dep=.03); q.sign(20, 70, T(2.75), T(2.4), None, "#e9e7e0", "#333333", z=.76, dep=.02)
        else:
            for t_, s in zip("조흥수상회", (12.9, 9.9, 7.4, 5.4, 3.6)): W.sign(f, L / 2 - s, GG + 6.8, .05, .8, .95, t_, (mint, "#35403c"), bare=True)
            q.box(0, L * 100, T(2.22), T(2.02), .0, .3, M("#a84a34", "stucco")); q.box(520, 900, T(2.02), T(1.9), .0, .28, PL("#d9b13a"))
            for s0, s1 in ((.6, 2.7), (3.0, 5.4), (5.7, 7.0), (7.6, 10.7), (11.3, 13.9)): a, b = L - s1, L - s0; q.box(a * 100, b * 100, T(1.92), T(-.02), .0, .05, M("#aaaeae", "stucco")); [q.box(a * 100, b * 100, T(y + .02), T(y), .05, .065, "#85898a", skip="b") for y in np.arange(.08, 1.9, .11)]
            q.ac((L - 3.4) * 100, 0, y=GG + .1); [q.ac((L - 6.2) * 100, 0, y=GG + .1)]
    # 앞 화단의 산울타리(송림로 쪽)
    a, b = np.array([1598.9, 286.4]), np.array([1607.6, 282.9]); f = Fr(a, (b - a) / math.dist(a, b)); g = h.gy(*((a + b) / 2)); f.box(G, 0, math.dist(a, b), g - .2, g + .18, -.55, .55, M("#b5b1a6", "stone"), skip="d"); [bush_mark(D, *(lambda q: (q[0], g + .5, q[1]))(f.uv(.4 + .62 * k, (-.18, .2)[k % 2])), .45, "shrub", .9) for k in range(14)]; fence_(h, a, b, g - .3, g + 1)
    # ── 낮은 집과 나무 데크 찻집 ──
    f, L = body(h, X.LOWH, GG + .1, GG + 4.7, ("#d2cfc6", "stucco"), [(1594.95, 298.4)], side=("#c9c6bd", "stucco"), par=0, roof="#7f8a90")[0]; q = P(h, f, L, 0, L * 100, gy=GG, sc=.01); q.box(60, 150, T(2.1), T(.0), .0, .05, "#6f665c"); q.box(20, 62, T(3.4), T(2.5), .0, .28, M("#8b9297", "stucco")); q.box(100, 130, T(3.0), T(2.4), .0, .2, "#a7adb0"); q.win(105, 165, T(4.3), T(3.6), 2, "#e9e7e0", "#77868a"); q.box(0, L * 100, T(4.75), T(4.6), .0, .2, "#5f7f9a")
    n_ = np.array([-1.0, 0.]); f = Fr((1594.85, 300.7), np.array([0, 1.0]), n_); w0, w1 = -1.4, 1.42; hw = M("#9a5a34", "hwood"); hd = M("#5a3526", "hwood"); gd = GG + .62
    f.box(G, w0, w1, GG - .2, gd, -4.2, 1.55, M("#a0522f", "hwood"), skip="d"); [f.box(D, w0, w1, gd, gd + .012, 1.5 - .145 * k, 1.5 - .145 * k + .13, M(("#a5552f", "#9a4d2c", "#ad5d36")[k % 3], "hwood"), skip="b") for k in range(38)]; g = h.gy(1592.6, 300.6); h.flight((1592.35, 300.7), (1593.3, 300.7), 2.8, g, gd, 3, "#a5552f", "hwood", .3)
    f.box(G, w0, w1, gd, gd + 2.9, -4.3, -4.2, hd, skip=""); [f.box(G, a, b, gd, gd + 2.7, -4.2, -.1, M("#6f4430", "hwood"), skip="") for a, b in ((w0, w0 + .08), (w1 - .08, w1))]; f.box(G, w0, w1, gd + 2.55, gd + 2.75, -4.3, .5, hd, skip=""); f.box(G, w0 - .05, w1 + .05, gd + 2.75, gd + 2.85, -4.3, .75, M("#8a6a4c", "hwood"), skip=""); [f.box(D, x, x + .1, gd, gd + 2.6, .3, .4, hw, skip="") for x in (w0 + .05, w1 - .15)]
    for k in range(11): f.box(D, w0 + .2 + .23 * k, w0 + .2 + .23 * k + .19, gd + 1.1 + .3 * (k % 2), gd + 1.42 + .3 * (k % 2), -4.2, -4.18, PL(("#e6e0cf", "#d9cfae", "#c9d2cf")[k % 3]), skip="b")
    f.box(D, w0 + .15, w0 + 1.0, gd, gd + .75, -1.6, -.9, hw, skip=""); f.box(D, .35, 1.0, gd, gd + .45, -2.6, -1.0, hw, skip=""); f.box(D, w0 + .1, w0 + .15, gd, gd + 1.0, .4, 1.5, hw, skip=""); f.box(D, w0 + .1, w0 + 1.05, gd + 2.05, gd + 2.45, .5, .58, PL("#d9a93a"), skip=""); W.sign(f, .1, gd + 3.35, .3, 1.7, .6, "배다리", ("#8a6a4c", "#4a6f86"), bare=True); f.box(G, w0 + .4, w1, gd + 2.85, gd + 3.05, -.2, .2, M("#a87440", "hwood"), skip=""); W.shopglow.append([1597.5, gd + 2.2, 300.4]); fence_(h, f.uv(w0, 1.4), f.uv(w0, -4.2), g - .3, gd + 2); fence_(h, f.uv(w1, 1.4), f.uv(w1, -4.2), g - .3, gd + 2); fence_(h, f.uv(w0, -1.8), f.uv(w1, -1.8), g - .3, gd + 2)
    # ── 검은 3층 '인테리어' ──
    bk = "#34322f"; fs = body(h, X.B4665, GG + .1, GG + 12.3, (bk, "brick"), [(1563.5, 276.95), (1553.95, 268.85), (1558.05, 266.3)], side=("#8d8a80", "stucco"), par=.4, capcol="#4a4844", roof="#77756e"); (f, L), (f2, L2), (f3, L3) = fs
    q = P(h, f, L, 0, L * 100, gy=GG, sc=.01); u = lambda v: v * L * 100; led = M("#4b4844", "stucco")
    def pic(q, a, b, y0, y1, txt, col, bg="#dcd9cf", z=.12): q.sign(a, b, T(y1), T(y0), txt, bg, col, z=z, plate=False, tw=.98, th=1.0)
    q.box(-10, L * 100 + 10, T(8.42), T(8.12), .0, .28, led); q.box(0, L * 100, T(4.45), T(4.15), .0, .12, M("#e9e7df", "stucco"))
    q.win(u(.10), u(.46), T(7.35), T(4.6), 2, "#e6e4dc", "#6f7a7c", mid=.55, z=.0, bar=.07); q.box(u(.51), u(.87), T(7.4), T(4.65), .0, .06, M("#c79a48", "hwood")); pic(q, u(.55), u(.84), 5.3, 6.3, "마을", "#3f7f9a", "#c79a48", z=.07); q.win(u(.08), u(.46), T(11.2), T(9.0), 1, "#2a2826", "#7f8b90", z=.0); q.win(u(.52), u(.92), T(11.2), T(9.0), 1, "#2a2826", "#7f8b90", z=.0)
    q.box(-6, L * 100 + 6, T(4.2), T(2.85), .0, .14, M("#dedbd2", "stucco")); pic(q, u(.03), u(.47), 3.1, 3.95, "폴스카시", "#3f8a6a", z=.15); pic(q, u(.50), u(.97), 3.1, 3.95, "인테리어", "#7a4030", z=.15)
    yw = M("#c9a244", "hwood"); q.box(0, L * 100, T(2.85), T(-.05), .0, .05, yw); [q.box(u(a), u(b), T(2.8), T(-.05), .05, .2, M("#d3ad4e", "hwood")) for a, b in ((.0, .07), (.93, 1.0))]; q.box(u(.27), u(.86), T(2.75), T(.55), .05, .11, M("#8a6a4a", "rubble")); [q.win(u(a), u(b), T(2.45), T(.85), 1, "#d9b454", "#8fb0b4", z=.11, bar=.07) for a, b in ((.33, .53), (.60, .82))]; W.sign(f, L / 2 - .17, GG + 1.4, .21, .26, 1.7, "페인트공사", ("#d3ad4e", "#5a3a22"), vertical=True, bare=True)
    x, z = f.uv(-L * .18, .75); g = h.gy(x, z); from paeru_jayu4 import rockw; rg = np.random.default_rng(5); [rockw(G, f.uv(-L * .2 + e, .65), w_, .4, h, rg) for e, w_ in ((-.35, .55), (.2, .45), (.55, .35))]; cx, cz = f.uv(.55, .8); [cone_(D, cx, cz, g + y, r0, r1, hh, PL("#b9c0c4"), n=10) for y, r0, r1, hh in ((0, .22, .15, .4), (.38, .13, .17, .12), (.5, .17, .06, .16))]; [cone_(D, *f.uv(.55 + e, .8), g + .6, .045, .005, .12, PL("#b9c0c4"), n=6) for e in (-.1, .1)]
    # 서쪽(중앙로) 면
    q = P(h, f2, L2, 0, L2 * 100, gy=GG, sc=.01); K_ = 1300; q.box(K_, L2 * 100, T(4.2), T(2.85), .0, .14, M("#dedbd2", "stucco")); [pic(q, a, b, 3.1, 3.9, t_, c, z=.15) for a, b, t_, c in ((K_ + 60, K_ + 330, "조형간판", "#3f7f7a"), (K_ + 370, K_ + 560, "창조아트", "#3a3a38"), (K_ + 620, L2 * 100 - 60, "인테리어", "#8a3a3a"))]; q.box(K_, L2 * 100, T(8.42), T(8.12), .0, .28, led); q.box(0, K_, T(12.6), T(4.3), .0, .03, M("#c9b878", "stucco")); q.box(0, K_, T(4.3), T(-.1), .0, .03, M("#8f8c84", "stucco"))
    for y0, y1 in ((8.9, 11.1), (5.1, 7.2)):
        for k in range(4): q.win(60 + 310 * k, 60 + 310 * k + 270, T(y1), T(y0), 4, "#4a4a46", "#77868a", z=.03)
        [q.win(a, b, T(y1), T(y0), n, "#2a2826", "#7f8b90", z=.0) for a, b, n in ((K_ + 60, K_ + 420, 3), (K_ + 520, L2 * 100 - 80, 3))]
    q.box(K_, L2 * 100, T(2.85), T(-.05), .0, .05, M("#7a5a3a", "hwood")); q.shop(K_ + 40, K_ + 260, T(2.5), T(.1), 2, "black", "#4a3f33", 5, seed=3); q.door(K_ + 300, K_ + 400, T(2.3), T(.05), "black", "#6a5a48"); q.win(K_ + 460, K_ + 560, T(2.2), T(.9), 1, "#3f7fb0", "#8fa3a8", z=.05); q.box(K_ + 620, L2 * 100 - 40, T(2.6), T(.0), .05, .12, M("#a89070", "rubble")); q.awn(100, K_ - 40, T(3.6), T(2.9), 1.3, "#c9c2ae"); [q.shop(a, a + 250, T(2.7), T(.1), 3, "silver", "#5a5650", 5, seed=int(a)) for a in (120, 420, 720, 1000)]; W.sign(f2, K_ / 100 - L2 / 2 + .2, GG + 6.4, .5, .75, 3.6, "타올백화점", ("#2c3f8f", "#e9e4d8"), vertical=True, back=True)
    # 동쪽 골목 면
    q = P(h, f3, L3, 0, L3 * 100, gy=GG, sc=.01); q.box(0, L3 * 100, T(12.6), T(4.3), .0, .03, M("#cfcbbf", "stucco")); q.box(0, L3 * 100, T(4.3), T(4.1), .0, .2, M("#a5a298", "stucco")); q.box(0, L3 * 100, T(8.4), T(8.15), .0, .2, M("#a5a298", "stucco")); q.box(0, L3 * 100, T(4.1), T(-.05), .0, .04, M("#8fa3a8", "stucco")); [q.win(a, b, T(y1), T(y0), n, "#2a2826", "#6f7b80", z=.03) for a, b, n in ((40, 540, 6), (640, 900, 3), (1000, 1100, 1), (1200, 1500, 3), (1650, 1950, 3)) for y0, y1 in ((5.4, 7.6), (9.2, 11.2))]; q.sign(50, 190, T(3.4), T(1.3), "칠", "#d9b98a", "#b03a2c", z=.05, dep=.08); q.box(196, 236, T(2.2), T(1.8), .04, .3, "#b9a98a")
    # ── 흰 타일 4층 ──
    wt = ("#e6e7e8", "gtile"); fs = body(h, X.B4666, GG + .1, GG + 16.0, wt, [(1569.05, 271.75), (1578.15, 269.95), (1561.55, 264.9)], side=("#dfe0e0", "gtile"), par=0, roof="#9a9a96"); (fa, La), (fb, Lb), (fc, Lc) = fs; mar = M("#5a2f30", "stucco")
    def glassw(q, a, b, y0, y1, nx, ny): q.box(a, b, T(y1), T(y0), -.0, .02, "#1f2224"); q.h.W.F.quad(q.f.uv(q.X(a), .025), q.f.uv(q.X(b), .025), GG + y0, GG + y1, M("#3b4348", "plain"), "wide", n=nx, ch=(y1 - y0) / ny, seed=5, sash="black"); [q.box(a, b, T(y0 + (y1 - y0) * k / ny + .05), T(y0 + (y1 - y0) * k / ny - .05), .03, .09, "#23272a", skip="b") for k in range(ny + 1)]; [q.box(a + (b - a) * k / nx - 4, a + (b - a) * k / nx + 4, T(y1), T(y0), .03, .08, "#23272a", skip="b") for k in range(nx + 1)]
    q = P(h, fa, La, 0, La * 100, gy=GG, sc=.01); glassw(q, 70, La * 100, 4.45, 11.6, 5, 3); q.box(60, La * 100 + 4, T(4.45), T(3.0), .0, .16, mar); q.sign(La * 38, La * 92, T(4.0), T(3.5), "(주)유원종합식품", "#5a2f30", "#e9dcd0", z=.165, plate=False); q.shop(300, La * 100 - 20, T(2.9), T(.35), 3, "black", "#3a3f40", 5, seed=5); q.box(60, 290, T(2.9), T(.0), .0, .04, M("#8f9294", "stucco")); [q.win(a, b, T(15.2), T(13.7), 1, "#2a2d30", "#7f8b90", z=.0) for a, b in ((110, 230), (330, 450))]
    q = P(h, fb, Lb, 0, Lb * 100, gy=GG, sc=.01); glassw(q, 0, 530, 4.45, 11.6, 5, 3); q.box(-4, 540, T(4.45), T(3.0), .0, .16, mar); q.sign(150, 500, T(4.05), T(3.5), "Yu Won General Food", "#5a2f30", "#efe9e2", z=.165, plate=False); q.box(0, 530, T(3.0), T(.0), .0, .03, M("#8f9294", "stucco")); q.win(150, 480, T(2.85), T(1.5), 6, "#6a6f72", "#5f6a6e"); q.box(20, 110, T(2.5), T(.05), .03, .08, "#5f666a")
    for a, b in ((665, 730), (800, 865), (940, 1000), (1075, 1135)): [q.box(a - 14, b + 14, T(y1 + .1), T(y0 - .1), .0, .02, "#cfd1d2") or q.win(a, b, T(y1), T(y0), 1, "#24282b", "#4b565c", z=.02) for y0, y1 in ((10.05, 11.65), (5.4, 8.1))]
    [q.win(a, b, T(15.2), T(13.65), 2, "#24282b", "#5f6b70", z=.0) for a, b in ((90, 270), (330, 500), (665, 860), (940, 1140))]
    q = P(h, fc, Lc, 0, Lc * 100, gy=GG, sc=.01); [q.win(300 + 290 * k, 300 + 290 * k + 70, T(y + 1.9), T(y), 1, "#24282b", "#4b565c", z=.0) for k in range(int(Lc / 2.9) - 1) for y in (5.6, 9.6, 13.3)]
    # 앞 화단: 타일 턱과 둥근 나무 줄
    a, b = np.array([1573.9, 273.35]), np.array([1577.9, 271.55]); L = math.dist(a, b); t = (b - a) / L; nn_ = np.array([-t[1], t[0]]); f = Fr(a, t, nn_); g = h.gy(*(a + nn_ * .3)); f.box(G, 0, L, g - .2, g + .38, -.85, .0, M("#e3e4e4", "gtile"), skip="d"); [bush_mark(D, *(lambda q: (q[0], g + 1.05, q[1]))(f.uv(.5 + .85 * k, -.42)), .62, "shrub", 1.35) for k in range(int(L / .85))]; fence_(h, a, b, g - .3, g + 1.2)
    a, b = np.array([1578.4, 271.3]), np.array([1584.9, 268.3]); L = math.dist(a, b); t = (b - a) / L; nn_ = np.array([-t[1], t[0]]); f = Fr(a, t, nn_); f.box(G, 0, L, g - .2, g + .38, -.7, .0, M("#e3e4e4", "gtile"), skip="d"); [bush_mark(D, *(lambda q: (q[0], g + 1.05, q[1]))(f.uv(.5 + .9 * k, -.35)), .58, "shrub", 1.35) for k in range(int(L / .9))]; fence_(h, a, b, g - .3, g + 1.2)
    # ── '혜주' 흰 4층 ──
    f, L = body(h, X.B4678, GG + .1, GG + 14.6, ("#eef1f2", "stucco"), [(1590.25, 265.35)], side=("#e2e5e6", "stucco"), par=0, roof="#9fa3a4")[0]; q = P(h, f, L, 0, L * 100, gy=GG, sc=.01); u = lambda v: v * L * 100
    [q.box(0, L * 100, T(y + .11), T(y - .11), .0, .05, "#7fa9c4") for y in (11.0, 7.9, 14.5)]; [q.win(u(a), u(b), T(y1), T(y0), 2, "#3a4044", "#5f7a82", z=.0, sill="#dfe3e4") for a, b in ((.12, .27), (.47, .64), (.79, .95)) for y0, y1 in ((11.8, 13.3), (8.6, 10.1), (5.6, 7.0))]
    q.sign(u(.05), u(.27), T(5.2), T(3.5), "관공서 납품", "#2f62ae", "#f0f3f4", z=.02, dep=.14); q.sign(u(.28), u(.97), T(5.2), T(3.6), None, "#d3d23a", "#e9e9e4", z=.02, dep=.14); q.sign(u(.30), u(.95), T(5.05), T(3.75), "청목가전가구", "#d3d23a", "#efeee6", z=.17, plate=False); [q.shop(u(a), u(b), T(3.2), T(.1), 3, "silver", "#4a5254", 5, seed=int(a * 90)) for a, b in ((.22, .56), (.60, .96))]; q.door(u(.05), u(.16), T(2.6), T(.1), "silver", "#8fa09a"); q.awn(u(.03), u(.19), T(3.1), T(2.75), .6, "#3f9a86"); W.sign(Fr(np.array(f.uv(-L / 2 + .15, .5)), f.n, -f.t), 0, GG + 6.3, .0, .8, 2.0, "할인매장", ("#e3df4a", "#2f7fb0"), vertical=True, back=True); W.sign(f, -L * .32, GG + 13.6, .03, 1.5, .7, "혜주", ("#eef1f2", "#4a565c"), bare=True)
    [f.box(D, u_, u_ + w_, h.gy(*f.uv(u_, .8)), h.gy(*f.uv(u_, .8)) + hh, .35, .95, PL(c), skip="") for u_, w_, hh, c in ((-.5, .8, 1.0, "#e9e9e6"), (.5, .7, .7, "#d9dbdb"), (2.6, .9, 1.1, "#c9cdd0"), (3.6, .6, .8, "#8f9698"))]
    # 흰 창고(중앙로 서쪽 모퉁이): 셔터 둘과 높은 흰 골판 가림벽
    a, b = np.array([1545.35, 276.75]), np.array([1550.75, 276.15]); L = math.dist(a, b); t = (b - a) / L; nn_ = np.array([-t[1], t[0]]); f = Fr((a + b) / 2, t, nn_); q = P(h, f, L, 0, L * 100, gy=GG, sc=.01); wp = M("#e3e4e2", "stucco"); f.box(G, -L / 2, L / 2, GG - .3, GG + 2.75, -2.0, .0, wp, skip="d"); f.box(G, -L / 2 - .1, L / 2 + .1, GG + 2.75, GG + 2.95, -2.0, .25, M("#6f7272", "stucco"), skip="")
    for a_, b_ in ((20, L * 50 - 12), (L * 50 + 12, L * 100 - 20)): q.box(a_, b_, T(2.4), T(.0), .0, .04, M("#eceded", "stucco")); [q.box(a_, b_, T(y + .02), T(y), .04, .055, "#c3c6c6", skip="b") for y in np.arange(.1, 2.4, .13)]
    f.box(G, -L / 2 + .05, -L / 2 + 4.2, GG + 2.95, GG + 9.6, -2.2, -1.7, wp, skip="d"); [f.box(D, -L / 2 + .05, -L / 2 + 4.2, GG + y, GG + y + .035, -1.7, -1.67, PL("#bfc2c1"), skip="b") for y in np.arange(3.2, 9.5, .3)]; fence_(h, f.uv(-L / 2, .0), f.uv(L / 2, .0), .8, 4.5); fence_(h, f.uv(L / 2, .0), f.uv(L / 2, -2.0), .8, 4.5)
    # 물고기꼴 긴 걸상
    c = np.array([1557.3, 276.8]); g = h.gy(*c); f = Fr(c, np.array([.7, .71])); f.box(D, -1.2, 1.2, g + .5, g + .62, -.22, .22, M("#cfd6d6", "hwood"), skip=""); f.box(D, 1.1, 1.5, g + .48, g + .64, -.3, .3, M("#4f8fc0", "hwood"), skip=""); [f.box(D, x - .12, x + .12, g, g + .5, -.16, .16, M("#b9b6ac", "stone"), skip="") for x in (-.7, .7)]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-1.2, 0), *f.uv(1.4, 0))), round(g - .3, 2), round(g + .7, 2)])
