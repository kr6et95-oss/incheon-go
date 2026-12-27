"""구역 C3: 짜장면박물관(옛 공화춘) 앞 골목 — 돌 단과 유리 난간, 돌블록 골목, 만향 마라탕까지. (2026-12-28)

자리는 위성사진(1 m 눈금)과 거리사진(2025년 7월)을 맞춰 셈했고 겉모습은 거리사진을 보고 옮겼어요. 박물관 건물은 건물 자료에 없어 위성사진의 지붕으로 쟀어요.
옮기지 않은 것: 전화번호, 창 위 반달 그림·벽화·음식 사진·경극 가면 그림(무늬 없는 판으로 대신), 세워 둔 차. 어림한 것: 뒷벽과 옥상, 층 높이(약 30 cm)."""
from cnkit import *
import paeru_china2 as C2
M0, E3, N3 = np.array([6.2, 72.4]), np.array([.715, .70]), np.array([-.70, .715])
P = lambda s, d: tuple((M0 + E3 * s + N3 * d).tolist())
T = C2.T
ZONE = [T(57.5, 72.4), T(57.5, 84), T(62, 84), T(70, 84), (26.7, 106.9), (18.3, 101.9), (16.1, 104.5), (7.6, 100.1), (4.5, 105.2), (-5.1, 86.2), (-7.3, 80.2), (-9.0, 77.0), (-13.0, 68.0), (-10.1, 67.0), (-5.1, 67.2), (-4.3, 65.2), (.9, 64.0), (1.6, 63.0), (12.9, 62.6), (18.5, 54.6), (32.0, 68.0), (24.9, 79.0), (28.7, 81.6), (29.2, 85.0)]
CTL = [(2, 81, 6.55), (5, 82.6, 6.95), (10, 85.2, 7.8), (14, 88, 8.5), (19.6, 90.6, 9.25), (25, 92.4, 10.05), (30, 94.4, 10.7), (35, 96.2, 11.35), (-2, 80, 5.95), (0, 74, 5.5), (3, 70, 5.4), (6, 66, 5.4), (10, 63, 5.5), (-4.5, 78, 5.35), (-2, 84, 6.35), (12, 90.8, 8.3), (21, 94, 9.6), (26, 97, 10.3), (30.6, 99.4, 11.0), (31, 103, 11.05), (4.3, 80.9, 6.95), (17.8, 87.2, 8.95), (21.5, 88.0, 9.3), (26, 90, 10.0),
       (*P(12, 2), 8.0), (*P(12, 4.4), 8.1), (*P(14.5, 1), 8.1), (*P(14.5, 3.2), 8.45), (*P(18.3, .6), 8.6), (*P(18.3, 2.0), 8.8), (0, 90, 7.4), (6, 97, 8.6), (15, 98, 9.4), (24, 101, 10.6), (-9, 72, 5.2), (-5, 82, 5.8), (20, 60, 6.5), (29, 69, 8.5), (26, 80, 9.6), (28, 85, 10.0)]
def build():
    h = Hand("c3", ZONE, CTL, seed=1912, join="paeru_china3", smooth=.3); W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; YT = 7.95
    tr = Polygon([P(-1.6, -.3), P(-1.6, 6.0), P(-1.35, 6.75), P(-.9, 7.2), P(-.2, 7.4), P(4.7, 7.4), P(4.7, 6.5), P(10.6, 4.55), P(11.6, 4.5), P(11.6, -.3)]); h.level(tr, YT)
    al = Polygon([(-4.2, 78.6), (-1.9, 83.8), (5, 87.0), (12.4, 90.5), (21.3, 93.9), (30.6, 99.2), (31.6, 100.4), T(62, 84.2), T(57.4, 84.2), T(57.4, 72.2), (26.4, 89.6), (23.6, 89.2), (20.2, 87.8), (17.8, 87.35), (11, 84.1), (4.35, 80.95), P(2, 7.4), P(-.2, 7.4), P(-1.4, 6.8), P(-1.6, 6.0), P(-1.6, -.2), (12.6, 63.2), (1.7, 63.2), (.4, 65.6), (-3.5, 76.3)])
    h.add("deck", tr, lift=.0, col="#b9b3a6", on=tr, mat="slab"); pk = Polygon([(-1.9, 83.8), (5, 87.0), (12.4, 90.5), (21.3, 93.9), (30.6, 99.2), (30.2, 99.95), (21.1, 94.6), (12.2, 91.2), (-2.1, 84.5)]); h.add("walk", pk, lift=.09, col="#c9a59c")
    h.add("sett", al.difference(tr), col="#dcd6c6"); h.add("walk", Polygon([P(11.6, 4.5), (17.8, 87.35), (20.0, 87.7), P(18.9, .0), P(11.6, -.3)]), lift=.03, col="#b9b3a6"); h.add("walk", Polygon([T(62, 84.1), T(70, 84.1), (26.9, 106.6), (30.7, 99.8), (31.6, 100.4)]), lift=.08, col="#aaa79f"); h.add("conc", h.Z.difference(h.used), lift=.03, col="#a5a29a")
    h.kerbed(("walk",), ("sett",), w=.18, gutter=.0, up=.01, col="#a9a69e"); [h.crossing(*q, 1.5) for q in ((13.6, 85.6), (16, 86.6), (22, 94.2), (26, 96.4), (16, 92))]
    for x, z, a, b, c in ((-.5, 79.6, .75, .45, "#7a5a40"), (-2.6, 77.6, .55, .3, "#6f5440"), (24.4, 91.8, .5, .35, "#5c5e60"), (14.8, 87.6, .35, .3, "#6a6b6a")): h.paint(Polygon([(x - a, z - b), (x + a, z - b + .3), (x + a - .2, z + b + .3), (x - a - .2, z + b)]), c, lift=.012)
    h.paint(LineString([(17.0, 88.0), (20.4, 89.4)]).buffer(.16, cap_style=2), "#4a4c4e", lift=.012)
    h.bake()
    # 돌 단: 막 자른 화강석 축대 · 유리 난간 · 계단
    st = M("#b7b0a0", "ashlar"); edge = [P(-1.6, .6), P(-1.6, 6.0), P(-1.35, 6.75), P(-.9, 7.2), P(-.2, 7.4), P(4.7, 7.4)]; h.wall(edge, YT + .04, st, th=.4, side=1, capc="#c4beb0", capw=.05, caph=.09)
    LW = LineString(edge); q0 = LW.length; gl = K.tagged(PL("#bfe0d4"), 78); ps = np.linspace(2.4, q0 - .3, 7)
    for u in ps: q = LW.interpolate(u); fr = Fr((q.x, q.y), E3); fr.box(D, -.05, .05, YT + .1, YT + 1.2, -.22, -.12, PL("#8f9aa6"), skip=""); fr.box(D, -.1, .1, YT + .12, YT + .17, -.27, -.07, PL("#8a5a3a"), skip="")
    for u, v in zip(ps, ps[1:]):
        a, b = (np.array(LW.interpolate(k).coords[0]) for k in (u + .08, v - .08)); m = (a + b) / 2; n_ = np.array(LineString([P(4, 0), P(4, 1)]).coords[1]) * 0; c = np.array(P(2, 3)); d_ = (c - m) / np.linalg.norm(c - m) * .17; a, b = a + d_, b + d_
        h.PN.quad(V(a[0], YT + .22, a[1]), V(b[0], YT + .22, b[1]), V(b[0], YT + 1.08, b[1]), V(a[0], YT + 1.08, a[1]), gl)
        out = m - c; g_ = Fr(m + d_, (b - a) / np.linalg.norm(b - a)); g_ = g_ if g_.n @ out > 0 else Fr(m + d_, (a - b) / np.linalg.norm(b - a)); W.sign(g_, 0, YT + .72, .012, .8, .15, "짜장면박물관", ("#c4d6d0", "#4c5a58"), bare=True)
        W.fences.append([*(round(float(k), 2) for k in (*a, *b)), YT - 1.5, YT + 1.3])
    e0, e1 = np.array(P(4.9, 7.25)), np.array(P(10.5, 5.35)); t = (e1 - e0) / np.linalg.norm(e1 - e0); nn = np.array([t[1], -t[0]]); nn = nn if nn @ (np.array(P(7, 0)) - e0) > 0 else -nn; L = np.linalg.norm(e1 - e0)
    for k in range(6):                                                         # 골목이 비탈이라 칸마다 단 수가 달라요
        a = e0 + t * L * (k + .5) / 6; g = h.gy(*(a - nn * .3)); y1 = YT; h.flight(tuple(a), tuple(a + nn * 1.0), L / 6 + .01, g, y1, max(1, round((y1 - g) / .17)), "#c4beb0", "stone", .7)
    museum(h); north(h); south(h); street(h); return h

def arch(h, fr, x, y, w, rise, col, z=.02, t=.12, d=.07, n=7):
    """활꼴 이마: 벽돌을 부챗살로"""
    D = h.W.D; A = [(x - w / 2 + w * i / n, y + rise * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]; c = PL(col)
    for (a, ya), (b, yb) in zip(A, A[1:]): fr.quad(D, [(a, ya, z + d), (b, yb, z + d), (b, yb + t, z + d), (a, ya + t, z + d)], c); fr.quad(D, [(b, yb, z), (b, yb, z + d), (a, ya, z + d), (a, ya, z)][::-1], shade(c, .2)); fr.quad(D, [(a, ya + t, z + d), (b, yb + t, z + d), (b, yb + t, z), (a, ya + t, z)], c)
def lunette(h, fr, x, y, w, rise, col, z=.05, n=8):
    D = h.W.D; X = np.linspace(x - w / 2, x + w / 2, n + 1); Y = [y + rise * (1 - ((u - x) / (w / 2)) ** 2) for u in X]; [fr.quad(D, [(X[i], y, z), (X[i + 1], y, z), (X[i + 1], Y[i + 1], z), (X[i], Y[i], z)], PL(col)) for i in range(n)]
def museum(h):
    """짜장면박물관: 잿빛 벽돌 2층, 붉은 벽돌 띠와 활꼴 이마, 청록 창틀, 처마 밑 간판 셋"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; y0, ye = 8.05, 16.8; br = M("#a4a19b", "brick"); red = M("#a8563e", "brick"); sto = M("#cdc7ba", "stone"); TQ = "#3f9a94"; Lw, dep = 18.7, 21.4; base = Polygon([P(0, 0), P(Lw, 0), P(Lw, -dep), P(0, -dep)]); r = ring_cw(base)
    for i in range(4):
        fr, L, a, b = face(r, i); front = fr.n @ N3 > .9; back = fr.n @ N3 < -.9; F.quad(a, b, y0 - 3.2, y0 + .55, M("#b5aea0", "ashlar"), 0, seed=2); F.quad(a, b, y0 + .55, ye, br, 0, seed=3)
        fr.box(G, -L / 2, L / 2, y0 + 3.72, y0 + 3.98, .0, .05, red); fr.box(G, -L / 2 - .05, L / 2 + .05, ye - .62, ye - .5, .0, .1, red); fr.box(G, -L / 2 - .1, L / 2 + .1, ye - .22, ye, .0, .3, red); [fr.box(D, u, u + .14, ye - .5, ye - .22, .0, .2, PL("#a8563e"), skip="bt") for u in np.arange(-L / 2, L / 2, .3)]
        X = (lambda s: s - Lw / 2) if front else None
        def upw(x):
            F.quad(fr.uv(x - .52, .03), fr.uv(x + .52, .03), y0 + 5.05, y0 + 7.0, M("#5a7274", "plain"), "glass", n=2, ch=1.95, seed=int(abs(x) * 7) % 50, sash="white"); [fr.box(D, *q, .02, .1, PL(TQ)) for q in ((x - .62, x - .52, y0 + 4.98, y0 + 7.08), (x + .52, x + .62, y0 + 4.98, y0 + 7.08), (x - .62, x + .62, y0 + 7.0, y0 + 7.1), (x - .52, x + .52, y0 + 5.98, y0 + 6.06))]; fr.box(D, x - .75, x + .75, y0 + 4.86, y0 + 4.98, .0, .16, sto); arch(h, fr, x, y0 + 7.12, 1.5, .24, "#b05c40", t=.24)
        def low(x, w=1.0):
            F.quad(fr.uv(x - w / 2, .03), fr.uv(x + w / 2, .03), y0 + 1.0, y0 + 2.6, M("#6a8280", "plain"), "glass", n=2, ch=1.6, seed=int(abs(x) * 5) % 40, sash="white"); [fr.box(D, *q, .02, .1, PL(TQ)) for q in ((x - w / 2 - .1, x - w / 2, y0 + .95, y0 + 2.7), (x + w / 2, x + w / 2 + .1, y0 + .95, y0 + 2.7), (x - w / 2 - .1, x + w / 2 + .1, y0 + 2.6, y0 + 2.7), (x - w / 2, x + w / 2, y0 + 1.8, y0 + 1.86))]
            [fr.box(D, *q, .0, .07, sto) for q in ((x - w / 2 - .34, x - w / 2 - .1, y0 + .8, y0 + 2.75), (x + w / 2 + .1, x + w / 2 + .34, y0 + .8, y0 + 2.75), (x - w / 2 - .4, x + w / 2 + .4, y0 + .72, y0 + .92))]; lunette(h, fr, x, y0 + 2.78, w + .7, .52, "#bccadd"); arch(h, fr, x, y0 + 2.78, w + .75, .54, "#8f4a38", t=.13)
        if front:
            [upw(X(2.4 + 2.5 * k)) for k in range(7)]; [low(X(s)) for s in (2.4, 8.4, 10.8, 16.2)]
            x = X(5.7); [fr.box(D, *q, .0, .12, sto) for q in ((x - 1.35, x - .85, y0, y0 + 2.75), (x + .85, x + 1.35, y0, y0 + 2.75), (x - 1.35, x + 1.35, y0 + 2.6, y0 + 2.8))]; F.quad(fr.uv(x - .85, .05), fr.uv(x + .85, .05), y0 + .05, y0 + 2.6, M("#7fb0aa", "plain"), "door", n=2, ch=2.55, seed=6, sash="white"); [fr.box(D, x + s_ * .43 - .3, x + s_ * .43 + .3, y0 + 1.0, y0 + 2.35, .06, .08, PL("#c79a3a")) for s_ in (-1, 1)]; [fr.box(D, *q, .05, .12, PL(TQ)) for q in ((x - .87, x - .77, y0, y0 + 2.6), (x + .77, x + .87, y0, y0 + 2.6), (x - .05, x + .05, y0, y0 + 2.6))]; lunette(h, fr, x, y0 + 2.82, 2.7, .62, "#bccadd"); arch(h, fr, x, y0 + 2.82, 2.75, .64, "#8f4a38", t=.13)
            [fr.box(G, x - 1.5 - .3 * k, x + 1.5 + .3 * k, y0 - .3 - .0, y0 - .02 - .0 * k - .001 * k, .0, .55 + .32 * k, sto) if k == 0 else fr.box(G, x - 1.7, x + 1.7, y0 - .5, y0 - .12, .0, .9, sto) for k in (0, 1)]
            x = X(13.4); F.quad(fr.uv(x - .75, .03), fr.uv(x + .75, .03), y0 + .02, y0 + 2.55, M("#33423f", "plain"), "door", n=2, ch=2.5, seed=9, sash="black"); [fr.box(D, *q, .02, .14, PL("#2f9a88")) for q in ((x - .87, x - .75, y0, y0 + 2.65), (x + .75, x + .87, y0, y0 + 2.65), (x - .87, x + .87, y0 + 2.55, y0 + 2.7))]
            for s_ in (-1, 1): g = Fr(fr.uv(x + s_ * .82, .55), fr.n * s_, fr.t * s_); [Fr(g.o, k * g.t, k * g.n).box(D, -.5, .5, y0 + .05, y0 + 2.5, -.03, .03, PL("#2f9a88"), skip="") for k in (1,)]      # 활짝 열린 초록 문짝
            lunette(h, fr, x, y0 + 2.78, 2.3, .56, "#bccadd"); arch(h, fr, x, y0 + 2.78, 2.35, .58, "#8f4a38", t=.13); glow(h, fr, x, y0 + 2.0)
            for s_, t, bg, fg in ((13.05, "理料等特", "#d9b32a", "#a8242a"), (15.1, "春和共", "#23211f", "#d9b04a"), (17.2, "席會辦包", "#d9b32a", "#a8242a")): board(h, fr, X(s_), y0 + 4.35, 2.0, 1.05, t, bg, fg, d=.12, z=.35, tw=1.85, th=.85); fr.quad(D, [(X(s_) - 1.0, y0 + 3.85, .06), (X(s_) - 1.0, y0 + 4.85, .06), (X(s_) - 1.0, y0 + 4.87, .4), (X(s_) - 1.0, y0 + 3.84, .4)], PL("#3a302a"))
            fr.box(D, X(12.0), X(18.25), y0 + 4.9, y0 + 5.0, .05, .7, PL("#3a302a")); q = fr.uv(X(15.0), 1.5); y = h.gy(*q); Fr(q, fr.t, fr.n).box(D, -.35, .35, y, y + 1.75, -.09, .09, PL("#4c4f50"), skip=""); W.fences.append([round(q[0], 2), round(q[1], 2), .4, round(y - .3, 2), round(y + 1.8, 2)]); stand(h, *fr.uv(X(11.7), 1.7), math.atan2(fr.t[1], fr.t[0]), "관람 안내", "#2fa0b0", "#ffffff", w=.7, hh=1.5)
            cone_(G, *fr.uv(L / 2 - .12, .12), y0 - .2, .09, .09, ye - y0, PL("#26282a"), n=8)
        elif not back: [upw(x) for x in np.arange(-L / 2 + 2.4, L / 2 - 1.5, 2.9)]; [low(x) for x in np.arange(-L / 2 + 2.4, L / 2 - 1.5, 2.9)] if fr.n @ E3 < 0 else None
    # 지붕: 앞쪽은 가로 용마루, 뒤로 길게 뻗은 낮은 지붕과 빛받이 창 네 줄
    fr = Fr(P(Lw / 2, 0), E3, N3); t = TILE_("#8b8b86"); yr = ye + 2.3; a, b = -Lw / 2 - .25, Lw / 2 + .25; fr.quad(G, [(a, ye, .35), (b, ye, .35), (b, yr, -5), (a, yr, -5)], t); fr.quad(G, [(b, ye + .4, -dep - .2), (a, ye + .4, -dep - .2), (a, yr, -5), (b, yr, -5)], shade(t, .08)); fr.box(G, a, b, yr - .05, yr + .12, -5.12, -4.88, shade(t, .2)); [G.quad(*[fr.p(*q) for q in (((x, ye, .3), (x, yr, -5), (x, ye + .4, -dep), (x, ye - .1, -dep)) if x > 0 else ((x, ye - .1, -dep), (x, ye + .4, -dep), (x, yr, -5), (x, ye, .3)))], br) for x in (-Lw / 2, Lw / 2)]
    for x in (-6.4, -2.4, 1.6, 5.6): fr.box(G, x - .6, x + .6, ye + .6, yr + .35, -19.5, -7.0, M("#a7abaa", "rib"))
    W.raster.append((np.array(base.exterior.coords), ye)); W.inside[len(W.raster) - 1] = y0

def north(h):
    """박물관 동쪽: 흰 철문 · 쓰리나인 인테리어 · 회색 벽 · 둥근 붉은 문이 있는 벽돌담 / 서쪽: 산호빛 4층 건물과 파란 집"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F
    p = Polygon([(20.55, 86.45), (22.3, 83.8), (25.6, 86.2), (23.85, 88.85)]); y0 = 9.3; yt = y0 + 3.9; yb = M("#cbb489", "brick"); (fr, L, a, b), = shell(h, p, y0, yt, yb, lambda f, l: f.n @ np.array([-.58, .81]) > .8, st=0, roof="#9a978e", par=.1); F.quad(a, b, y0 - 1.0, y0, M("#a9a59b", "stucco"), 0); F.quad(a, b, y0, yt, yb, 0, seed=4)
    board(h, fr, 0, y0 + 3.35, L + .2, 1.1, "쓰리나인 인테리어", "#3e2a22", "#eeeae0", d=.12, tw=3.2, th=.5, sub="실내장치 · 리모델링"); F.quad(fr.uv(-1.75, .03), fr.uv(.45, .03), y0 + .95, y0 + 2.2, M("#55666c", "plain"), "glass", n=4, ch=1.25, seed=4, sash="white"); [fr.box(D, *q, .02, .08, PL("#eeece6")) for q in ((-1.83, .53, y0 + .87, y0 + .95), (-1.83, .53, y0 + 2.2, y0 + 2.28))]; fr.box(D, .8, 1.75, y0 + .02, y0 + 2.25, .02, .1, PL("#b8202e")); F.quad(fr.uv(1.0, .11), fr.uv(1.55, .11), y0 + .3, y0 + 2.05, M("#3a4446", "plain"), 0); [W.ac(D, fr, -.6, y0 - .55, .2)]
    fr.quad(G, [(-L / 2 + .2, yt + 1.1, .1), (L / 2 - .2, yt + 1.1, .1), (L / 2 - .2, yt + 1.7, -2.2), (-L / 2 + .2, yt + 1.7, -2.2)], M("#c9cfcc", "plain")); [fr.box(D, u - .03, u + .03, yt, yt + 1.1, .05, .1, PL("#b9bdc0"), skip="") for u in (-L / 2 + .25, 0, L / 2 - .25)]; fr.box(D, L / 2 + .0, L / 2 + .95, y0 + 2.9, y0 + 3.5, .5, .62, PL("#1f2224"), skip="")
    g = Fr((20.0, 85.95), np.array([.81, .58]), np.array([-.58, .81])); g.box(D, -.5, .5, y0 - .8, y0 + 1.75, .0, .06, PL("#e6e5e0"), skip=""); [g.box(D, u - .015, u + .015, y0 + 1.75, y0 + 2.05, .0, .04, PL("#a83a34")) for u in np.arange(-.45, .5, .1)]; W.fences.append([19.55, 85.6, 20.6, 86.4, y0 - 1.5, y0 + 2.5])
    q = Polygon([(24.4, 88.9), (26.2, 86.3), (28.9, 82.4), (30.6, 83.5), T(54.5, 73.6), T(55.0, 73.6), (27.4, 90.3)]).buffer(0); q = Polygon([(24.3, 88.9), (26.0, 86.4), (28.4, 88.0), (26.9, 90.4)]); shell(h, q, 10.0, 17.6, M("#a3a4a3", "stucco"), None, st=0, roof="#8f8f8a", par=.2)
    # 달문(둥근 붉은 문)이 있는 벽돌담과 붉은 판
    f = Fr(T(55.3, 77.0), N_2, U_2); y = h.gy(*T(55.6, 77.0)); rb = M("#a85c3e", "brick"); f.box(G, -3.4, 2.4, y - .8, y + 3.0, -.25, .0, rb); X = np.linspace(-3.5, 2.5, 13); [D.beam(f.p(a, y + 3.1 + .16 * math.sin(a * 2.1), -.12), f.p(b, y + 3.1 + .16 * math.sin(b * 2.1), -.12), .42, .2, PL("#33363a")) for a, b in zip(X, X[1:])]; W.disc(D, f, .6, y + 1.35, .03, 1.12, PL("#cfc8ba"), 24); W.disc(D, f, .6, y + 1.35, .05, .95, PL("#b8222c"), 24); f.box(D, .58, .62, y + .42, y + 2.28, .05, .07, PL("#7a1418"))
    f = Fr(T(55.5, 81.9), N_2, U_2); y = h.gy(*T(55.9, 81.9)); f.box(G, -2.3, 1.9, y - .3, y + 1.9, -.12, .0, PL("#b81e28")); [W.disc(D, f, u, y + v, .02, .14, PL("#e9dfcf"), 10) for u in np.arange(-2.0, 1.8, .42) for v in (.55, .98, 1.41)]; [f.box(D, u - .05, u + .05, y - .2, y + 1.0, .9, 1.0, PL("#b81e28"), skip="") for u in np.arange(-2.2, 1.9, .8)]; [f.box(D, -2.25, 1.85, y + v, y + v + .07, .92, .98, PL("#b81e28"), skip="") for v in (.45, .85)]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-2.3, .95), *f.uv(1.9, .95))), round(y - 1, 2), round(y + 1.4, 2)])
    # 산호빛 4층
    p = Polygon([(-5.1, 67.6), (-10.0, 67.4), (-12.6, 68.1), (-8.5, 76.5), (-6.3, 76.1), (-3.8, 76.1), (-0.4, 67.0), (-4.2, 65.6)]); y0 = 5.6; yt = y0 + 12.2; co = M("#cf8379", "stucco"); o = shell(h, p, y0, yt, co, lambda f, l: f.n[0] > .8 and l > 8 or f.n[1] > .9, st="home", cw=3.0, ch=3.05, roof="#a8a49c")
    for fr, L, a, b in o:
        F.quad(a, b, y0 - 1, yt, co, 0, seed=3); [fr.box(G, -L / 2, L / 2, y0 + q_, y0 + q_ + .12, .0, .06, M("#bb7169", "stucco")) for q_ in (3.2, 6.2, 9.2)]; n = max(2, round(L / 2.4))
        for k in (1, 2, 3): [win(h, fr, -L / 2 + L * (i + .5) / n, y0 + 3.05 * k + .95, 1.2 if i % 2 else .8, 1.2 if i % 2 else .7, 2) for i in range(n)]
        if L > 8: awn(D, fr, -2.6, 3.4, y0 + 3.05, 1.2, .55, ("#d9d3c6", "#8f8a80")); F.quad(fr.uv(-1.2, .04), fr.uv(3.2, .04), y0 + .3, y0 + 2.4, M("#c9963a", "plain"), "shop", n=3, ch=2.1, seed=4, sash=4 + 8 * 5, opt=3); win(h, fr, -2.2, y0 + 1.3, .7, .6, 1); W.ac(D, fr, 1.2, y0 + 3.7, .05); W.ac(D, fr, -2.4, y0 + 4.0, .05); doorq(h, fr, -L / 2 + 1.1, 1.3, y0 + .05, 2.3, "black"); q = fr.uv(3.8, .5); W.disc(D, Fr(q, fr.n, fr.t), 0, y0 + 2.5, .06, .3, PL("#efece4"), 14)
    # 파란 집과 흰 말뚝 울타리
    p = Polygon([(-3.9, 79.2), (-6.9, 80.5), (-4.7, 85.7), (-1.6, 83.9)]); y0 = 6.1; bl = M("#7591a9", "stucco"); (fr, L, a, b), = shell(h, p, y0, y0 + 6.2, bl, lambda f, l: f.n[0] > .8, st="home", roof="#d9dad6"); F.quad(a, b, y0 - 1, y0 + 6.2, bl, 0, seed=2); [win(h, fr, x, y0 + v, w_, hh_, 2, "#a8283a") for x, v, w_, hh_ in ((-1.3, .7, 1.7, 1.7), (1.4, 1.1, 1.3, 1.2), (.0, 3.9, 1.3, 1.2))]; fr.quad(D, [(-L / 2, y0 + 2.75, .7), (L / 2, y0 + 2.75, .7), (L / 2, y0 + 3.05, .02), (-L / 2, y0 + 3.05, .02)], PL("#4f6f8c"))
    for u in np.arange(-L / 2 + .1, L / 2 - .2, .19): q = fr.uv(u, 1.0); g_ = h.gy(*q); fr.box(D, u - .05, u + .05, g_ - .05, g_ + .82, .97, 1.0, PL("#eef0ee"), skip="")
    fr.box(D, -L / 2 + .1, L / 2 - .2, h.gy(*fr.uv(0, 1.0)) + .3, h.gy(*fr.uv(0, 1.0)) + .37, .94, .97, PL("#eef0ee"), skip=""); [bush_mark(D, *(lambda q: (q[0], h.gy(*q) + r, q[1]))(fr.uv(u, .5)), r, "shrub", 1.4) for u, r in ((-1.9, .5), (-1.0, .4), (.4, .45), (1.7, .55))]; W.fences.append([*(round(float(v), 2) for v in (*fr.uv(-L / 2, 1.0), *fr.uv(L / 2, 1.0))), 4.5, 7.6])
    rv = np.random.default_rng(5); [bush_mark(D, *(lambda q: (q[0], y0 + v, q[1]))(fr.uv(u, .12)), r_, "ivy" if False else "shrub", .5) for u, v, r_ in ((rv.uniform(-L / 2, L / 2 - .6), 2.75 + rv.uniform(-.1, .7), rv.uniform(.25, .42)) for _ in range(13))]                       # 앞면 처마를 덮은 덩굴
    [D.beam(fr.p(u, y0 + 2.9, .1), fr.p(u + rv.uniform(-.7, .7), y0 + rv.uniform(.9, 2.0), .14), .025, .025, PL("#4a3b30")) for u in np.linspace(-L / 2 + .2, L / 2 - .3, 14)]
N_2, U_2 = C2.N2, C2.U2

def south(h):
    """골목 남쪽 줄: 분홍 시멘트 2층 · 돼지가 소풍가는 날 · 붉은 나무 울타리 · 만향 마라탕"""
    W, G, D, F, R = h.W, h.W.G, h.W.D, h.W.F, h.R; nf = lambda f, l: f.n[1] < -.8 and l > 6
    p = Polygon([(12.2, 91.0), (-2.0, 84.2), (-4.3, 85.9), (4.6, 104.6)]); y0 = 7.6; yt = 14.2; pk = M("#c4938a", "stucco"); (fr, L, a, b), = shell(h, p, y0, yt, pk, nf, st="home", roof="#6f9a78", par=.25); F.quad(a, b, 5.4, yt, pk, 0, seed=3); fr.box(G, -L / 2, L / 2, y0 + 2.9, y0 + 3.15, .0, .28, M("#a87a70", "stucco")); [fr.box(D, -L / 2, L / 2, y0 + v, y0 + v + .06, .3, .36, PL("#8f3f38"), skip="") for v in (3.2, 3.36)]
    [win(h, fr, x, y0 + 4.2, w_, 1.15, 2) for x, w_ in ((-6.6, 1.0), (-3.9, 1.3), (-.9, 1.5), (3.6, 1.6), (6.4, 1.0))]
    for x, w_, hh_, k in ((-6.4, 1.2, 1.3, "g"), (-4.2, .9, 2.1, "d"), (-1.8, 1.4, 1.2, "w"), (2.4, .95, 2.1, "b"), (5.0, .7, .6, "w")):
        gg = h.gy(*fr.uv(x, .6)); yy = gg + (.25 if k in "db" else 1.15); (win(h, fr, x, yy, w_, hh_, 2) if k in "gw" else doorq(h, fr, x, w_, yy, hh_, "black" if k == "d" else "white", col="#3a3230" if k == "d" else "#cdbf9c")); k == "g" and grille(h, fr, x, yy, w_ + .1, hh_, "#4a3a36", z=.12); k in "db" and fr.box(G, x - .7, x + .7, gg - .3, yy, .0, .6, M("#a5a098", "stone"))
    for i in range(18): u0, u1 = -L / 2 + L * i / 18, -L / 2 + L * (i + 1) / 18; q_ = max(h.gy(*fr.uv(u, .8)) for u in (u0, u1)); [fr.box(G, u0, u1, q_ - .5, q_ + v, .0, d, M(("#b4aea2", "#a9a398")[(i + k) % 2], "stone")) for k, (v, d) in enumerate(((.17, .75), (.36, .42)))]        # 벽 밑을 따라 두 단으로 놓인 돌
    D.beam(fr.p(-L / 2, y0 + 2.75, .1), fr.p(L / 2, y0 + 2.75, .1), .05, .05, PL("#7d3f3a")); [D.beam(fr.p(u, y0 + 3.2, .1), fr.p(u, h.gy(*fr.uv(u, .3)) + .3, .1), .06, .06, PL("#7d3f3a")) for u in (-7.4, -5.2, .9, 6.0)]
    # 돼지가 소풍가는 날!
    p = Polygon([(12.9, 91.2), (22.3, 95.0), (17.2, 104.2), (7.9, 99.7)]); y0 = 9.0; yt = y0 + 6.4; cb = M("#d6dcdd", "hwood"); (fr, L, a, b), = shell(h, p, y0, yt, cb, nf, side=M("#c9cbc8", "stucco"), st="home", roof="#5f5d5a", par=.2); F.quad(a, b, y0 - 1.4, y0, M("#8f8a82", "stone"), 0); F.quad(a, b, y0, yt, cb, 0, seed=3)
    for v in np.arange(y0 + .2, yt, .19): fr.box(D, -L / 2, L / 2, v, v + .02, .0, .025, PL("#b3bbbd"), skip="b")
    for s_ in (-1, 1): post(h, fr, s_ * (L / 2 - .3), .35, y0 - 1.0, yt + .1, .42, "#c2607a"); W.sign(fr, s_ * (L / 2 - .3), y0 + 3.6, .79, .4, 2.6, "民以食爲天", ("#c2607a", "#d9b04a"), vertical=True, bare=True)
    for x in (-2.6, 2.9): win(h, fr, x, y0 + 4.25, 1.15, 1.35, 2, "#6a4238"); arch(h, fr, x, y0 + 5.62, 1.35, .42, "#6a4238", t=.12) if x > 0 else arch(h, fr, x, y0 + 5.62, 1.35, .02, "#6a4238", t=.1)
    board(h, fr, .2, y0 + 5.05, 2.7, 1.25, "돼지가 소풍가는 날!", "#efece4", "#b8262c", d=.18, frame="#4a4640", tw=2.4, th=.6); pent(h, fr, -1.4, 1.8, y0 + 5.75, .45, .22, "#6f716c", ends=None, lift=.05); awn(D, fr, -3.2, 3.1, y0 + 3.75, 1.4, .5, ("#23407a",)); board(h, fr, -.2, y0 + 3.0, 5.4, .55, "炸博茶店", "#e6cf2a", "#c2302a", d=.06, z=.7, tw=1.6)
    for x0, x1 in ((-2.6, -.6), (.6, 2.3)): F.quad(fr.uv(x0, .05), fr.uv(x1, .05), y0 + .05, y0 + 2.6, M("#b8304a", "plain"), "shutter", n=1, ch=2.55, seed=3)
    fr.box(D, -.55, .55, y0, y0 + 2.6, .03, .1, M("#b0803c", "wood")); awn(D, fr, -4.1, -2.7, y0 + 2.75, 1.0, .3, ("#55585c",)); doorq(h, fr, -3.4, 1.0, y0 + .05, 2.2, "black"); g0 = min(h.gy(*fr.uv(x, 1.1)) for x in (-3.8, 3.4)); fr.box(G, -3.9, 3.6, g0 - .3, y0 - .02, .0, .95, M("#4a423c", "stucco"), top=M("#4f463f", "hwood"))
    # 붉은 나무 울타리 + 궁중타래 세로 간판
    f = Fr((22.55, 95.25), np.array([-.87, -.5]), np.array([.5, -.87])); y = h.gy(22.8, 94.8); [f.box(D, u - .07, u + .07, y - .2, y + 2.0, -.03, .03, PL("#7a3034"), skip="") for u in np.arange(-.7, .75, .16)]
    # 만향 마라탕
    p = Polygon([(23.2, 95.6), (30.4, 99.9), (26.8, 106.3), (18.6, 101.4)]); y0 = 11.0; yt = y0 + 7.2; br = M("#6b453b", "hwood"); o = shell(h, p, y0, yt, br, lambda f, l: f.n[0] > .7 or f.n[1] < -.7, side=M("#5a4038", "stucco"), st=0, roof="#5f8f74", par=.3)
    for fr, L, a, b in o:
        F.quad(a, b, y0 - 1.6, y0, M("#6f6a64", "stone"), 0); F.quad(a, b, y0, yt, br, 0, seed=3); [fr.box(D, -L / 2, L / 2, v, v + .02, .0, .03, PL("#38221c"), skip="b") for v in np.arange(y0 + 3.6, yt, .16)]
        if fr.n[0] > .7:                                                        # 거리 쪽 앞면
            fr.box(G, -.4, .5, y0 + 3.4, yt + .2, .0, .07, M("#8d959b", "panel")); board(h, fr, 0, y0 + 3.95, 5.4, 1.15, "滿香麻辣燙", "#a88a90", "#e6e9ea", d=.2, tw=3.6, th=.8, sub="만향 마라탕"); fr.box(G, -L / 2 - .3, L / 2 + .5, y0 + 3.05, y0 + 3.25, .0, .8, M("#5f625c", "stone")); awn(D, fr, -L / 2 - .4, .5, y0 + 3.05, 1.7, .6, ("#3a2c2e",)); awn(D, fr, 1.5, L / 2 + .7, y0 + 3.05, 1.7, .6, ("#3a2c2e",)); [fr.quad(D, [(.5 + 1.0 * i / 5, y0 + 2.6 + .35 * math.sin(math.pi * i / 5), 1.4), (.5 + 1.0 * (i + 1) / 5, y0 + 2.6 + .35 * math.sin(math.pi * (i + 1) / 5), 1.4), (.5 + 1.0 * (i + 1) / 5, y0 + 2.75 + .35 * math.sin(math.pi * (i + 1) / 5), .1), (.5 + 1.0 * i / 5, y0 + 2.75 + .35 * math.sin(math.pi * i / 5), .1)], PL("#3c3f46")) for i in range(5)]
            shopglass(h, fr, -L / 2 + .3, .4, y0 + .1, 2.3, 4, 4, "black"); shopglass(h, fr, 1.6, L / 2 - .3, y0 + .1, 2.3, 4, 2, "black"); doorq(h, fr, 1.0, 1.0, y0 + .05, 2.2, "black"); g0 = min(h.gy(*fr.uv(x, 1.6)) for x in (-L / 2, L / 2)); [fr.box(G, u0, u1, g0 - .3, y0 + .05, .0, 1.5, M("#43342c", "stucco"), top=M("#4d3c32", "hwood")) for u0, u1 in ((-L / 2 - .2, .4), (1.6, L / 2 + .2))]; blade(h, fr, L / 2 + .1, y0 + 5.2, 1.0, 2.9, "滿香麻辣燙", "#8e1f34", "#e9e29a", z=.2, t=.24)
        else: fr.box(D, -L / 2 + 1.6, L / 2 - 1.2, y0 + .9, y0 + 2.5, .0, .08, PL("#c9bfae")); blade(h, fr, L / 2 - .25, y0 + 3.4, .85, 3.3, "궁중타래 궁중호떡", "#191a1c", "#f2f2ee", z=.3, t=.26)
    auto(h, skip=[(14.5, 97.1), (4.9, 97.8), (24.5, 100.6), (22.3, 85.8), (25.3, 82.5), (-6.5, 72.1), (-4.3, 82.2), (-6.7, 64.8)])

def dlamp(h, x, z, yaw):
    """용이 감긴 붉은 등 기둥: 밑동은 파랑·노랑, 위는 그물 무늬 Y꼴과 네모 등 둘"""
    C2.ylamp(h, x, z, yaw); D = h.W.D; y = h.gy(x, z); cone_(D, x, z, y + .22, .13, .12, .42, PL("#4a8ab8"), n=9); A = [(x + .13 * math.cos(k * .75), y + .7 + k * .085, z + .13 * math.sin(k * .75)) for k in range(26)]; [D.beam(V(*a), V(*b), .075, .06, PL("#c79a34")) for a, b in zip(A, A[1:])]
def street(h):
    W, D, G = h.W, h.W.D, h.W.G; dlamp(h, 17.5, 86.75, 1.1); C2.ylamp(h, *T(63.5, 85.0), .9)
    # 박물관 들머리의 붉은·검은 ㄷ자 표지
    f = Fr(P(.55, 4.6), np.array([-.70, .715]), np.array([-.715, -.70])); y = 7.95; [f.box(G, *q, -.4, .4, PL("#1f2022"), skip="") for q in ((-.75, -.5, y, y + 3.0), (.5, .75, y, y + 3.0), (-.75, .75, y + 2.75, y + 3.0))]; [f.box(D, *q, -.42, .42, PL("#c2262e"), skip="") for q in ((-.79, -.75, y, y + 3.04), (.75, .79, y, y + 3.04), (-.79, .79, y + 3.0, y + 3.06))]; [W.sign(Fr(f.o, f.t * k_, f.n * k_), 0, y + 2.87, .41, .95, .18, "짜장면박물관", ("#1f2022", "#efece4"), bare=True) for k_ in (1, -1)]; [W.fences.append([round(float(q[0]), 2), round(float(q[1]), 2), .3, y - .5, y + 3.0]) for q in (f.uv(-.62, 0), f.uv(.62, 0))]
    for (x, z) in ((7.4, 83.1), (9.6, 84.1), (12.0, 85.3), (14.4, 86.4)): h.hoop((x - .3, z - .14), (x + .3, z + .14), .75, "#2a2b2d", .06)
    for x, z in ((16.0, 87.2), (18.9, 88.2)): h.bollard(x, z, "#e0602a", .7, .06, "#f2f0ea")
    ln = lambda a, b: W.lines.append([round(a[0], 2), round(a[1], 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)]); ln((1, 82.6), (15, 89.2)); ln((30, 95.2), (17, 89.2)); ln(P(1, 4), P(11, 3))
