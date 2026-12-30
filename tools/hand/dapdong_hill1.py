"""답동성당 언덕 위: 돌바닥 광장과 잔디, 십자가의 길 벽돌 기둥, 성당 옆 화단과 막돌 축대, 유치원 앞마당과 주차장, 붉은 비탈, 남쪽 들머리와 뒤뜰(경당·큰 십자가). (2026-12-31)

자리: 위성사진(건물 자료와 0.6 m 안)과 거리사진(2025년 7월). 모양: 2023~2025년 사진(신문·잡지·여행 글)을 보고 그렸어요.
어림한 것: 주차장 동쪽 안(울타리로 막음), 나무의 크기, 세워 둔 차, 교구청의 층 높이, 뒤뜰 담의 자리.
비운 것: 전화번호, 현수막, 읽히지 않는 글자. 십자가의 길 청동판과 성인상은 모양을 간단히."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc
import dapdong_hill1_geo as G1
from dapdong_hill1_geo import S, w
ZONE = G1.Z1(); OVER = [([(-9, -12.6), (51, -12.6), (51, 12.8), (-9, 12.8)], 1.35)]; GONE = [([(-12.6, -62.5), (29, -57), (28.4, -40), (-12.6, -44)], [(-10, -62, -9.6), (27, -54, -3.9), (13, -45, -3.2)]), ([(43.5, -38.6), (105, -5.5), (118, 1.5), (98.5, 33), (86, 28), (60, -10), (36, -26)], [(46, -38, -2.4), (103, -5, -3.8), (90, 28, -1.8)])]; CTL = G1.CT
unit = lambda v: np.array(v, float) / np.linalg.norm(v); cr = lambda a, b: float(a[0] * b[1] - a[1] * b[0])
BR, GRN = M("#a04f36", "brick"), M("#c9c5bb", "stone")
def fr2(a, b, out):
    """a–b 줄 틀. out: 바깥쪽 어림 방향"""
    a, b = np.array(a, float), np.array(b, float); t = unit(b - a); n = np.array([-t[1], t[0]]); n = n if n @ np.array(out, float) > 0 else -n; return Fr(tuple((a + b) / 2), np.array([n[1], -n[0]]), n), math.dist(a, b)
def archp(m, f, x, y, wd, hh, z, c, n=9):
    """무지개 꼴 판(가운데 x, 아래 y, 폭, 온 높이)"""
    r = wd / 2; ys = y + hh - r; P_ = [(x + r * math.cos(a), ys + r * math.sin(a)) for a in np.linspace(0, math.pi, n)]; f.quad(m, [(x - r, y, z), (x + r, y, z), (x + r, ys, z), (x - r, ys, z)], c); [m.tri(f.p(x, ys, z), f.p(*p, z), f.p(*q, z), c) for p, q in zip(P_, P_[1:])]
def archr(m, f, x, y, wd, hh, t, z0, z1, c, n=9, legs=True):
    """무지개 꼴 테두리(폭 t)"""
    r = wd / 2; ys = y + hh - r; A = np.linspace(0, math.pi, n)
    for a, b in zip(A, A[1:]): q = lambda k, u: (x + k * math.cos(u), ys + k * math.sin(u)); f.quad(m, [(*q(r, a), z1), (*q(r + t, a), z1), (*q(r + t, b), z1), (*q(r, b), z1)], c); f.quad(m, [(*q(r + t, a), z1), (*q(r + t, a), z0), (*q(r + t, b), z0), (*q(r + t, b), z1)], c)
    if legs: [f.box(m, *sorted((x + s * r, x + s * (r + t))), y, ys, z0, z1, c, skip="db") for s in (-1, 1)]
def build():
    import dapdong_hill1h as HH; h = Hand("dh1", ZONE, CTL, seed=1231, join="dapdong_hill1", free=HH.free()); h.snap = .004; W, Z = h.W, h.Z; HB = unary_union([Pg(p) for p in (G1.OFF, G1.KG, G1.KW, G1.HUT, G1.MU, G1.CH1, G1.CH2, G1.CHW, G1.CH4, G1.CH5)]).buffer(.03, join_style=2).buffer(-.03, join_style=2)
    keep = Pg(G1.KEEP); up_ = h.level(Pg(G1.UP), [(0, -16, -.5), (12, -16, -.5), (24, -16, -.48), (36, -16, -.45), (46, -9.6, -.32), (50.5, -4.4, -.15), (0, -8.4, -.1), (10, -8.4, -.1), (30, -8.4, -.05), (48, 0, 0), (45, 9, 0), (35, 12, 0), (35, 16, .02), (20, 12, 0), (5, 12, -.02), (1.6, 13, -.06), (1.6, 20, .1), (12, 21, -.1), (30, 20, -.05), (52, 2, -.05), (56, 6, -.1), (60, 16, -.1), (45, 24, -.1), (36, 26, -.1)], fit=False)
    rp = h.level(Pg(G1.RP), [(-11.6, 11.6, -2.0), (-11.6, 15.0, -2.0), (1.6, 11.5, -.06), (1.6, 15.0, -.06)], fit=False); bk = h.level(Pg(G1.BK), [(-15, 15.05, -2.0), (-15, 17, -2.0), (-11.6, 15.05, -1.8), (-11.6, 19, -1.9), (-4, 15.05, -.7), (-4, 19.1, -.4), (-5, 23, -.8), (-9.4, 23.2, -2.4), (1.6, 15.05, .15), (1.2, 21.1, .1), (3, 23.2, -.2)])
    bn = h.level(Pg(G1.BN), [(-7.5, -13.6, -1.2), (-7.5, -9, -1.2), (-2.7, -13.6, -.15), (-2.7, -9, -.15)], fit=False); bs = h.level(Pg(G1.BS), [(-7.5, 9, -1.2), (-7.5, 11.3, -1.2), (-2.7, 9, -.15), (-2.7, 11.3, -.15)], fit=False); nb = h.level(Pg(G1.NB), lambda x, z: np.vectorize(lambda a, b: G1.nby(a, b, .06), otypes=[float])(np.asarray(x, float), np.asarray(z, float)), fit=False)
    pl = h.level(Pg(G1.PLAY), -5.2, fit=False)
    h.add("conc", HB.buffer(-.08), lift=-.05, walk=False); A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p), **kw)
    A("soil", G1.BN, col="#6d5138", mat="stucco", lift=.0, walk=False, on=bn); A("soil", G1.BS, col="#6d5138", mat="stucco", lift=.0, walk=False, on=bs); A("soil", G1.BK, col="#8a6f4c", mat="turf", lift=.0, walk=False, on=bk); A("walk", G1.RP, col="#c3c2bb", mat="cobp", lift=.0, on=rp)
    pit = unary_union([sbox(x - .75, z - .75, x + .75, z + .75) for x, z in PITS]); A("soil", pit, col="#9a7f58", mat="stucco", lift=.0); rnd = shapely.affinity.scale(Point(-4.75, -15.95).buffer(1, 20), 3.2, 1.95).difference(Pg(G1.BN).buffer(.05)).difference(Pg(G1.UP)); A("soil", rnd, col="#6f6a4a", mat="turf", lift=.1, walk=False)
    for q in PLANT: A("soil", q[0], col=q[1], mat=q[2], lift=.02, walk=False)
    A("brickred", G1.BAND, col="#a4634c", mat="bpave", lift=.0); A("lawn", G1.LAWN, col="#a99a58", lift=.03); A("lawn", G1.LAWN_W, col="#a99a58", lift=.03); A("lawn", G1.LAWN_N, col="#a99a58", lift=.03); wl = unary_union([LineString(S(q)).buffer(.15, cap_style=2) for q in ([(-53.15, -7.15), (-53.15, 3.45)], [(-53.3, 3.45), (-14.2, 3.45)])]); A("stone", wl, col="#cfcdc6", mat="stone", lift=.035)
    A("stone", Pg(G1.SWALK), col="#c2c4c2", mat="slab", lift=.0); hed = Pg([(-19.5, -36.1), (-7.9, -36.0), (-7.9, -34.0), (-19.5, -34.1)]); A("soil", hed, col="#7b6a48", mat="turf", lift=.05, walk=False)
    sg = Pg([(-15, 12.55), (-15, 14.2), (-52.0, 14.2), (-56.3, 12.75), (-55.7, 12.55)]); A("soil", sg, col="#8a7450", mat="turf", lift=.0, walk=False); lw = Pg([(-19.7, -45.6), (-3.6, -45.4), (-2.8, -44.2), (-1.4, -36.0), (-7.9, -36.0), (-19.7, -36.1)]).difference(HB); A("lawn", lw, col="#6f8a44", lift=.03, walk=False); psg = Pg([(-6.2, -44.9), (-4.4, -44.9), (-4.4, -34.2), (-6.2, -34.2)]); br_ = Pg([(-43.3, -45.4), (-31.7, -45.4), (-31.4, -37.0), (-43.9, -37.0)]); A("lot", br_, col="#7d7468", lift=.0, walk=False)
    plz = Pg([(-57.4, -34.5), (-44, -36.3), (-43.9, -37.0), (-31.2, -37.0), (-31.2, -35.9), (-19.7, -35.9), (-19.5, -34.1), (G1.EDGE, -34.0), (G1.EDGE, 11.6), (-11.6, 11.6), (-11.6, 15.05), (-15.0, 15.05), (-15.0, 12.55), (-56.3, 12.8), (-56.3, -23.2), (-57.4, -23.2)]); A("walk", plz.difference(keep), col="#a9adae", mat="slab", lift=.0)
    A("lot", Pg([(G1.EDGE, -13.7), (-7.4, -13.7), (-7.4, 11.6), (G1.EDGE, 11.6)]), col="#a9adae", mat="slab", lift=.0)
    # 위 마당(성당 둘레): 네모돌 길, 박물관 앞, 마른 잔디와 떨기밭
    A("walk", G1.PATH, col="#cbc9c1", mat="cobp", lift=.0, on=up_); A("stone", G1.FC, col="#bdb9ae", mat="slab", lift=.0, on=up_); leaf = Pg([(1.6, 15.05), (20, 16.0), (33.0, 16.2), (33.2, 16.4), (33.1, 21.0), (35.4, 28.6), (34.6, 27.9), (33, 23.75), (6.0, 22.75), (3.0, 23.3), (1.25, 21.15)]); A("soil", leaf, col="#8d6a48", mat="turf", lift=.0, on=up_)
    A("lawn", Pg(G1.UP), col="#9a9152", lift=.0, on=up_)
    # 유치원 앞 자주빛 바닥, 붉은 비탈, 북쪽 보도, 놀이터
    A("lot", G1.FORE, col="#8f756a", mat="asph", lift=.0); A("red", G1.RED, col="#a04338", mat="asph", lift=.0); A("walk", G1.NB, col="#b9b6ab", mat="stucco", lift=.0, on=nb); A("soil", G1.PLAY, col="#b79a68", mat="stucco", lift=.0, walk=False, on=pl)
    el = Pg(S([(76.4, .0), (80.0, -.4), (90.2, 4.2), (88, 27), (84, 21), (80, 14.6), (70, 16), (67.6, 12.6), (71.4, 8.9)])); A("lawn", el, col="#8f8a50", lift=.04, walk=False); A("lot", Z.difference(h.used), col="#6f706d", mat="asph", lift=.0)
    h.kerbed(("lawn",), ("walk", "stone", "brickred"), w=.14, gutter=0, col="#c9c7bf"); marks(h); h.bake(); import dapdong_hill1b as B1; plaza(h); piers(h); B1.beds(h); B1.yard(h); B1.south(h); HH.houses(h); return h
PITS = [w(*q) for q in ((-28.9, -31.2), (-28.7, -26.3), (-21.8, -26.4), (-22.6, -31.4), (-16.4, -29.3))]
PLANT = [(S([(-43.0, -33.3), (-37.8, -33.3), (-37.8, -30.1), (-43.0, -30.1)]), "#c4c0b2", "stucco"), (S([(-41.7, -28.2), (-37.6, -28.2), (-37.6, -25.4), (-41.7, -25.4)]), "#7a5f3e", "turf"), (S([(-55.9, -33.6), (-50.8, -33.4), (-50.8, -25.1), (-55.9, -25.1)]), "#8a8a4c", "turf"), (S([(-50.4, -26.5), (-47.0, -26.4), (-47.0, -25.3), (-50.4, -25.3)]), "#8a7450", "turf")]

def marks(h):
    P_ = h.paint; LN = lambda q, wd=.13, c="#e6e4dc", **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, **k)
    rg = np.random.default_rng(4); tones = ("#9ca1a2", "#a2a7a8", "#b2b5b5", "#969b9d")                    # 회색 돌: 짙고 옅은 판이 섞여요
    z0 = Pg([(-57.2, -34.2), (-20, -34.5), (-8.2, -33.8), (-8.2, 6.2), (-13.4, 6.2), (-13.4, -8.6), (-56.0, -8.4), (-56.0, -23.3), (-57.2, -23.3)]).difference(unary_union([Pg(q[0]).buffer(.3) for q in PLANT] + [sbox(x - 1, z - 1, x + 1, z + 1) for x, z in PITS] + [Pg(G1.LAWN_N).buffer(.3), Pg(G1.BAND).buffer(.2), Pg(G1.BN).buffer(.5), Point(-4.75, -15.95).buffer(3.6), Pg(G1.OFF).buffer(.5), Pg(G1.KEEP).buffer(.4)]))
    pr = shapely.prepared.prep(z0); b = z0.bounds
    for i, z in enumerate(np.arange(b[1], b[3], .4)):
        for x in np.arange(b[0] + (i % 2) * .3, b[2], .6):
            if rg.uniform() < .30:
                q = sbox(x + .02, z + .02, x + .58, z + .38)
                if pr.contains(q): P_(q, (tones[int(rg.integers(4))], "slab"), lift=.008, trim=False)
    # 벽돌 띠: 흰 줄눈이 많이 남은 낡은 벽돌
    bd = Pg(G1.BAND).bounds
    for x in np.arange(bd[0] + .2, bd[2] - .3, .30):
        for z in np.arange(bd[1] + .12, bd[3] - .1, .11):
            if rg.uniform() < .10: P_(sbox(x, z, x + rg.uniform(.08, .24), z + .06), "#d2c6b8", lift=.008, trim=False)
    # 유치원 앞 물받이(콘크리트 띠와 쇠격자)
    g = S([(0.2, -34.8), (3.6, -35.7), (25.5, -33.1)]); LN(g, .62, "#b5b1a6"); LN(g, .22, "#4a4d4f", lift=.02); LN(S([(12.4, -33.6), (12.9, -29.6)]), .12); LN(S([(17.6, -33.0), (18.1, -29.0)]), .12); LN(S([(8.2, -34.0), (8.7, -30.0)]), .12)
    # 주차장: 흰 줄, 장애인 자리(파랑), 노란 선
    d = unit((.871, .491)); n = unit((-.491, .871)); o = np.array(w(50.4, -20.4)); [LN([tuple(o + d * 2.55 * k), tuple(o + d * 2.55 * k + n * 4.9)]) for k in range(0, 12)]; LN([tuple(o + n * 4.9), tuple(o + d * 28.0 + n * 4.9)])
    q = [tuple(o + d * a + n * c) for a, c in ((-3.7, .3), (-.1, .3), (-.1, 4.8), (-3.7, 4.8))]; P_(Pg(q), "#5f8fc4"); LN(q + q[:1], .14); LN([w(43.7, -21.0), w(41.9, -17.4)], .14)
    r0 = np.array(w(71.6, -3.9)); [LN([tuple(r0 + n * 2.45 * k), tuple(r0 + n * 2.45 * k + d * 5.4)]) for k in range(6)]; LN([tuple(r0), tuple(r0 + n * 12.25)]); LN([w(36.0, -16.4), w(44.6, -11.0), w(50.6, -4.6)], .12, "#d9b13a", lift=.02)

def lampG(h, x, z, H=3.4, col="#1d1f21"):
    """검은 쇠기둥에 흰 공 등"""
    D = h.W.D; y = h.gy(x, z); c = PL(col); cone_(h.W.G, x, z, y, .13, .1, .5, c, n=8); cone_(D, x, z, y + .5, .055, .045, H - .5, c, n=8); cone_(D, x, z, y + H, .1, .12, .08, c, n=8); r = .21; [cone_(D, x, z, y + H + .08 + r * (1 - math.cos(a)), r * math.sin(a), r * math.sin(b), r * (math.cos(a) - math.cos(b)), PL("#f4f1e4"), n=10) for a, b in zip(np.linspace(.35, math.pi, 6), np.linspace(.35, math.pi, 6)[1:])]
    h.W.fences.append([round(x, 2), round(z, 2), .16, round(y - .3, 2), round(y + 3, 2)]); h.W.lampglow.append([round(x, 2), round(y + H + .28, 2), round(z, 2)]) if hasattr(h.W, "lampglow") else None
def plaza(h):
    """광장 북쪽의 화단·걸상·나무와 잔디 가의 낮은 네모 등"""
    W, G, D = h.W, h.W.G, h.W.D; f = Fr((0, 0), np.array([1., 0]), np.array([0, 1.])); bk = PL("#26282a"); rg = np.random.default_rng(8)
    for x, z in G1.LOWS:                                                       # 검은 돌 네모 등: 성당 그림(간단히)
        y = h.gy(x, z); f.box(G, x - .14, x + .14, y - .1, y + .62, z - .14, z + .14, M("#3c4044", "plain"), skip="d"); W.fences.append([round(x, 2), round(z, 2), .2, round(y - .3, 2), round(y + .8, 2)])
        for s_, fr in ((1, Fr((x, z + .142), np.array([1., 0]), np.array([0, 1.]))), (-1, Fr((x, z - .142), np.array([-1., 0]), np.array([0, -1.])))): c = PL("#cfcabb"); fr.box(D, -.07, .07, y + .16, y + .3, .0, .004, c, skip="b"); fr.box(D, -.03, .03, y + .3, y + .42, .0, .004, c, skip="b"); fr.box(D, -.006, .006, y + .42, y + .5, .0, .004, c, skip="b"); fr.box(D, -.022, .022, y + .458, y + .47, .0, .004, c, skip="b")
    # 화단 둘(짙은 돌 걸상 테두리)과 환기함
    def rim(a, b, wd=.45, hh=.45, col="#4a4644"): a, b = np.array(a), np.array(b); t = unit(b - a); g = Fr(tuple((a + b) / 2), t); L = math.dist(a, b); y = h.gy(*a); g.box(G, -L / 2, L / 2, y - .2, y + hh, -wd / 2, wd / 2, M(col, "gran"), skip="d"); fence_(h, a, b, y - .3, y + .7)
    q = [w(*p) for p in ((-43.2, -33.4), (-37.6, -33.4), (-37.6, -30.0))]; rim(q[0], q[1]); rim(q[1], q[2]); q = [w(*p) for p in ((-41.8, -28.2), (-37.5, -28.2), (-37.5, -25.3), (-41.8, -25.3))]; rim(q[0], q[1]); [rim(q[i], q[(i + 1) % 4], .16, .3, "#8a857a") for i in (1, 2, 3)]
    x0, z0 = w(-50.6, -29.9); x1, z1 = w(-47.0, -26.6); y = h.gy((x0 + x1) / 2, (z0 + z1) / 2); f.box(G, x0, x1, y - .2, y + .5, z0, z1, M("#d9d8d2", "stone"), skip="d"); f.box(D, (x0 + x1) / 2 - .85, (x0 + x1) / 2 + .85, y + .5, y + .54, (z0 + z1) / 2 - .75, (z0 + z1) / 2 + .75, PL("#8a7a62"), skip="d"); [f.box(D, (x0 + x1) / 2 - .85, (x0 + x1) / 2 + .85, y + .54, y + .56, (z0 + z1) / 2 - .75 + .25 * k, (z0 + z1) / 2 - .65 + .25 * k, PL("#5a4e3e"), skip="d") for k in range(6)]; r = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; [fence_(h, r[i], r[(i + 1) % 4], y - .3, y + .8) for i in range(4)]
    x, z = w(-45.2, -29.4); y = h.gy(x, z); f.box(G, x - .7, x + .7, y - .1, y + .42, z - .28, z + .28, M("#dcd9d0", "stone"), skip="d"); f.box(G, x - .3, x + .3, y - .1, y + .42, z + .5, z + 1.1, M("#dcd9d0", "stone"), skip="d"); W.fences.append([round(x, 2), round(z + .3, 2), .8, round(y - .3, 2), round(y + .7, 2)])
    for i, (x, z) in enumerate(PITS): tree_mark(G, x, h.gy(x, z), z, (5.0, 4.6, 4.8, 5.2, 6.4)[i], ("cherry", "cherry", "cherry", "cherry", "zelkova")[i]); y = h.gy(x, z); [f.box(D, a, b, y - .02, y + .06, c, d, PL("#8f8a7e"), skip="d") for a, b, c, d in ((x - .8, x + .8, z - .8, z - .72), (x - .8, x + .8, z + .72, z + .8), (x - .8, x - .72, z - .72, z + .72), (x + .72, x + .8, z - .72, z + .72))]
    for x, z, H, k in (*[(*w(a, b), H, k) for a, b, H, k in ((-41.8, -31.5, 4.4, "oldpine"), (-54.2, -31.6, 4.6, "oldpine"), (-52.8, -25.9, 3.8, "pine"), (-39.7, -26.9, 1.8, "bonsai"))],): tree_mark(G, x, h.gy(x, z), z, H, k)
    [bush_mark(D, *(lambda p: (p[0], h.gy(*p) + .2, p[1]))(w(rg.uniform(-55.4, -51.2), rg.uniform(-33.0, -25.6))), rg.uniform(.25, .5), "shrub", .9) for _ in range(20)]; [bush_mark(D, *(lambda p: (p[0], h.gy(*p) + .15, p[1]))(w(rg.uniform(-41.4, -38.0), rg.uniform(-27.8, -25.7))), rg.uniform(.22, .4), "shrub", .9) for _ in range(9)]
    q = [w(*p) for p in ((-55.9, -33.6), (-50.8, -33.4), (-50.8, -25.1), (-55.9, -25.1))]; [fence_(h, q[i], q[(i + 1) % 4], h.gy(*q[i]) - .3, h.gy(*q[i]) + 1.0) for i in range(4)]
    [lampG(h, *w(*p)) for p in ((-44.3, -34.7), (-19.4, -33.4), (-9.0, -33.2), (-13.0, 12.9))]
    # 사무실 동쪽: 상록수 줄과 연두 철망
    for x in np.arange(-19.0, -8.2, 1.15): tree_mark(G, x, h.gy(x, -35.1), -35.1, 2.3 + .3 * math.sin(x * 3), "bonsai") if 0 else bush_mark(D, x, h.gy(x, -35.0) + .85, -35.0 + .1 * math.sin(x * 5), .62, "juniper", 1.7)
    h.rail([(-19.5, -34.25), (-7.95, -34.15)], 1.15, "#7fb08a", 2.0, 2, .045, pick=.18); h.rail([(-7.95, -34.15), (-6.3, -34.3)], 1.15, "#7fb08a", 1.6, 2, .045, pick=.18); h.rail([(-4.3, -34.4), (-1.3, -34.7)], 1.15, "#7fb08a", 1.6, 2, .045, pick=.18); fence_(h, (-6.3, -34.3), (-4.3, -34.4), -2.4, -.6)
    # 바오로관과 사무실 사이: 옅은 나무 살 울타리(안은 들어갈 수 없어요)
    a, b = np.array((-43.7, -36.75)), np.array((-31.3, -36.75)); g = Fr(tuple((a + b) / 2), unit(b - a)); L = math.dist(a, b); y = h.gy(*a) - .05; [g.box(D, x, x + .1, y, y + 1.75, -.03, .03, PL("#cdbb97"), skip="d") for x in np.arange(-L / 2, L / 2 - .05, .2)]; [g.box(D, -L / 2, L / 2, y + v, y + v + .09, -.06, -.03, PL("#a8946c"), skip="") for v in (.3, 1.4)]; fence_(h, a, b, y - .3, y + 2)
    # 광장 남쪽 가: 떨기밭과 밤색 널난간, 나무 마루와 긴 걸상, 큰 나무
    rl = [(-55.6, 13.6), (-46, 13.75), (-36, 13.8), (-26, 13.8), (-15.4, 13.8)]; W3 = PL("#4a3228")
    for a, b in zip(rl, rl[1:]):
        a, b = np.array(a), np.array(b); L = math.dist(a, b); n = max(1, round(L / 1.9))
        for k in range(n + 1): p = a + (b - a) * k / n; y = h.gy(*p); f.box(D, p[0] - .06, p[0] + .06, y - .1, y + 1.05, p[1] - .06, p[1] + .06, W3, skip="d")
        [D.beam(V(a[0], h.gy(*a) + v, a[1]), V(b[0], h.gy(*b) + v, b[1]), .05, .13, W3) for v in (.55, .92)]; fence_(h, a, b, h.gy(*a) - .4, h.gy(*a) + 1.2)
    [bush_mark(D, x, h.gy(x, z) + .16, z, r, k, .9) for x, z, r, k in ((rg.uniform(-55, -15.6), rg.uniform(12.8, 13.5), rg.uniform(.24, .44), "shrub") for _ in range(95))]; f.box(G, -55.6, -15.0, -2.12, -1.93, 12.5, 12.62, GRN, skip="d")
    for x, z, H, k in ((-46.6, 13.6, 7.2, "oldpine"), (-38.6, 13.9, 6.6, "pine"), (-33.6, 13.7, 7.4, "oldpine"), (-26.4, 14.0, 5.8, "cherry"), (-20.4, 13.8, 6.4, "zelkova"), (-52.8, 13.8, 5.4, "pine")): tree_mark(G, x, h.gy(x, z), z, H, k)
    x0, x1 = -24.8, -21.6; f.box(G, x0, x1, -2.1, -1.94, 11.2, 12.45, M("#6a5040", "hwood"), skip="d"); f.box(G, x0 + .1, x1 - .1, -1.94, -1.5, 11.95, 12.4, M("#7a4a38", "hwood"), skip="d"); [f.box(D, x0 + .1, x1 - .1, -1.94 + .11 * k, -1.93 + .11 * k, 11.935, 11.95, PL("#4a3228"), skip="b") for k in (1, 2, 3)]; fence_(h, (x0, 12.0), (x1, 12.0), -2.4, -1.2)

NAMES = ("예수 그리스도", "베드로")
def piers(h):
    """십자가의 길: 벽돌 기둥 일곱(앞뒤 두 처씩), 빛기둥 열셋(예수와 열두 사도)"""
    W, G, D = h.W, h.W.G, h.W.D; rg = np.random.default_rng(12); bz, bz2 = M("#8a6236", "plain"), M("#6d4a26", "plain")
    for k, (x, z) in enumerate(G1.PIERS):
        y = h.gy(x, z); f = Fr((x, z), np.array([-1., 0]), np.array([0, -1.])); a, d, H_ = .82, .30, 2.85; f.box(G, -a, a, y - .3, y + H_, -d, d, M("#b5623f", "pbrick"), skip="d")
        for i in range(13): u = -a + 2 * a * i / 13; f.box(D, u + .008, u + 2 * a / 13 - .008, y + H_, y + H_ + .19 + .012 * (i % 3), -d - .015, d + .015, M(("#a9573a", "#8f4630", "#b8674a")[i % 3], "pbrick"), skip="d")      # 세워 얹은 벽돌 갓
        for v in (Fr((x, z - d), np.array([-1., 0]), np.array([0, -1.])), Fr((x, z + d), np.array([1., 0]), np.array([0, 1.]))):
            archr(D, v, 0, y + .92, 1.06, 1.42, .2, .0, .03, M("#8f4630", "pbrick"), n=11, legs=False); archp(D, v, 0, y + .92, 1.06, 1.42, .012, M("#b9bab8", "gran"), n=11); archp(D, v, 0, y + 1.06, .72, 1.08, .05, bz, n=10); archr(D, v, 0, y + 1.06, .64, 1.0, .05, .05, .07, bz2, n=10)
            # 청동 부조(간단히): 십자가와 둥근 어깨
            t = .12 * (k % 3 - 1); v.box(D, -.03 + t, .03 + t, y + 1.25, y + 1.98, .05, .085, bz2, skip="b"); v.box(D, -.2 + t, .2 + t, y + 1.68, y + 1.74, .05, .085, bz2, skip="b"); disc(D, v, -t, y + 1.52, .11, .09, bz, 10); disc(D, v, -t * 1.5, y + 1.28, .19, .08, bz2, 12)
        p = [f.uv(*q) for q in ((-a, -d), (a, -d), (a, d), (-a, d))]; [fence_(h, p[i], p[(i + 1) % 4], y - .4, y + 3) for i in range(4)]
    c = M("#565c61", "plain")
    for i, (x, z) in enumerate(G1.LITES[::-1]):
        y = h.gy(x, z); f = Fr((x, z), np.array([0., -1.]), np.array([1., 0])); f.box(G, -.12, .12, y - .2, y + 2.8, -.12, .12, c, skip="d"); f.box(D, -.11, .11, y + 2.8, y + 3.02, -.11, .11, PL("#e9ecec"), skip="d"); f.box(D, -.13, .13, y + 3.02, y + 3.06, -.13, .13, PL("#2c2f31"), skip="")
        if i < 2: W.sign(Fr((x + .122, z), np.array([0., -1.]), np.array([1., 0])), 0, y + 2.05, .006, .26, 1.25 if i == 0 else .75, NAMES[i], ("#565c61", "#e6e8e8"), vertical=True, bare=True)
        else: [f.box(D, -.03, .03, y + 1.7 + .17 * j, y + 1.79 + .17 * j, .12, .124, PL("#8f9396"), skip="b") for j in range(3)]
        W.fences.append([round(x, 2), round(z, 2), .18, round(y - .3, 2), round(y + 3, 2)])
