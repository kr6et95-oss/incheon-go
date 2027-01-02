"""월미로 쪽: 찻길과 보도, 자전거길, 버스 승강장, 주차장 들머리, 마당 북쪽 물건들, 초록 탑 — 그리고 박물관역과 바다열차 길(station·rail). wolmi_mus 가 불러 써요.
자리: 카카오맵 하늘사진(±50 cm)과 월미로 거리사진 다섯 곳(2025년 7월: 37.470700,126.597080 · 37.470420,126.597250 · 37.470200,126.597380 · 37.469900,126.597680 · 37.469500,126.597950).
어림한 것: 역의 서쪽 벽(사진 없음)과 지붕 위 마당, 역 높이(±1 m), 기둥 간격, 바다열차 길의 높이. 안내 그림·걸개·회사 표지는 옮기지 않았어요."""
from wolmi_mus import *
import wolmi_mus_geo as GM
Y = Y0; S_ = GM.ST; RD, RE = GM.RD_, GM.RE; MS = math.sqrt
def line_st(f, s0, s1, st=3.): return [S_(s, f(s)) for s in np.linspace(s0, s1, max(2, int(abs(s1 - s0) / st) + 1))]
def fr_(s, t, sg=1): return Fr(S_(s, t), RD * sg, RE * sg)                                                   # x = 길을 따라 남쪽, z = 동쪽
# ── 바닥 ──
def ground(h, A):
    road = Pg(GM.KW0 + GM.KW + GM.KW2 + GM.KE[::-1] + [(-781.6, 617.2)]).buffer(0); mouthN = Pg([GM.KW0[-1], GM.KW[0], GM.KW[1], GM.T(806, 100)]).buffer(.3); mouthS = Pg([GM.KW[-1], GM.KW2[0], GM.T(1109, 618)]).buffer(.3)
    road = road.union(mouthN).union(mouthS).buffer(.01); h.ROAD = road; lot = Pg(GM.LOTP).buffer(0)
    A("road", road.difference(lot), col="#6a6b6d", mat="asph", lift=-.15)
    A("lawn", Pg(GM.BEDN).buffer(0), col="#7d8c4a", mat="turf", lift=.08, walk=False); A("lawn", Pg(GM.TWY).buffer(0), col="#8a9450", mat="turf", lift=.05, walk=False)
    A("lot", LineString(GM.BKE).buffer(GM.BKW / 2, cap_style=2, join_style=2).difference(lot), col="#55585b", mat="asph", lift=.0); A("wblock", Pg(GM.WBN).buffer(0).difference(lot), col="#dcdcd8", mat="wspk", lift=.0)
    east = Pg(GM.KE + [S_(62, 12.3), S_(40, 11.5), S_(20, 9.1), S_(-20, 8.4), S_(-40, 7.5), (-781.6, 617.2)]).buffer(0)
    A("walk", Pg(GM.KE + [(q[0] + RE[0] * 1.7, q[1] + RE[1] * 1.7) for q in GM.KE[::-1]]).buffer(0), col="#c3c3be", mat="bpave", lift=.0); A("lot", Pg([(q[0] + RE[0] * 1.7, q[1] + RE[1] * 1.7) for q in GM.KE] + [(q[0] + RE[0] * 3.5, q[1] + RE[1] * 3.5) for q in GM.KE[::-1]]).buffer(0), col="#686a6b", mat="asph", lift=.0)
    A("lawn", east, col="#7f9a4a", mat="turf", lift=.03, walk=False)
    side = Pg(line_st(lambda s: GM.WW(s), -38, 47) + [S_(47, -12.), S_(20, -12.6), S_(-38, -14.5)]).buffer(0); A("wblock", side.difference(lot), col="#cfcfca", mat="bpave", lift=.0)
    A("wblock", Pg(GM.L_(GM.T, (742, 161), (782, 226), (833, 316), (900, 440), (955, 545), (1000, 545), (930, 430), (870, 316), (822, 222), (790, 140), (770, 128))).buffer(0).difference(lot), col="#b2b5b5", mat="bpave", lift=.0)
    north = Pg(GM.L_(GM.T, (380, 60), (380, 230), (760, 230), (860, 120), (860, -20), (640, -10))).buffer(0)
    tac = LineString(GM.TACY).buffer(.16, cap_style=2, join_style=2); A("sett", tac.intersection(h.Z), col="#d2a83a", mat="bpave", lift=.006)
    band = LineString(GM.L_(GM.T, (404, 112), (470, 100), (560, 88), (640, 82), (712, 78))).buffer(1.1, cap_style=2); A("wblock", band.intersection(h.Z), col="#8d9498", mat="bpave", lift=.0)
    A("wblock", north.intersection(h.Z).difference(lot), col="#a6abac", mat="gspk", lift=.0)
def marks(h):
    """찻길의 줄과 글씨, 횡단보도, 점자 블록"""
    P_ = h.paint; LN = lambda q, w=.12, c="#e9e8e2", **k: P_(LineString(q).buffer(w / 2, cap_style=2, join_style=2) if "dash" not in k else LineString(q), c, **({"w": w, **k} if "dash" in k else k), trim=False); YL = GM.YL; WW, EE = GM.WW, GM.EW_; Y_ = "#d8a92c"
    for e in (-.13, .13): LN(line_st(lambda s: YL(s) + e, -46, 41.5), .13, Y_)
    LN(line_st(lambda s: WW(s) + .42, -12, 41), .13, Y_); LN(line_st(lambda s: EE(s) - .42, -44, 41), .13, Y_)
    hat = lambda s: YL(s) + 2.7 * ss_((s - 22) / 18.); LN(line_st(hat, 22, 41.5), .13, Y_)                          # 빗금 친 노란 섬
    for s in np.arange(25, 41, 1.9): a = hat(s) - YL(s); a > .5 and LN([S_(s, YL(s) + .1), S_(s + .55 * a, hat(s + .5 * a) - .1)], .16, Y_)
    LN([S_(41.6, WW(41.6) + .4), S_(41.6, YL(41.6) - .2)], .3); LN([S_(51., YL(51) + .3), S_(51., EE(51) - .4)], .3)
    for s0 in (46.3,): t0, t1 = WW(s0) + .5, EE(s0) - .5; n = int((t1 - t0) / .95); [P_(Pg([S_(s0 - 2.2, t0 + .95 * k), S_(s0 + 2.2, t0 + .95 * k), S_(s0 + 2.2, t0 + .95 * k + .47), S_(s0 - 2.2, t0 + .95 * k + .47)]), "#e9e8e2", trim=False) for k in range(n)]
    a = math.atan2(.871, .491); h.bars(GM.T(765, 106), a, 6.6, 4.2, 7); h.bars(GM.T(1088, 638), a, 7.6, 4., 8)
    b0, b1 = -36., -23.6; w = lambda s: WW(s) + .5; LN([S_(b0, w(b0)), S_(b0 + 1.5, w(b0) + 2.6), S_(b1 - 1.5, w(b1) + 2.6), S_(b1, w(b1))], .13)
    from paeru_china6 import wtext
    class Flat:
        """길바닥에 눕힌 글씨 틀"""
        def __init__(s, c, up): s.c, s.u = np.array(c, float), np.array(up, float); s.r = np.array((-s.u[1], s.u[0]))
        def p(s, x, y, z): q = s.c + s.r * x + s.u * y; return V(q[0], float(h.gy(*q)) + .012 + z, q[1])
    h.late = lambda: [wtext(h.W.D, Flat(S_(-31.2, WW(-31.2) + 1.85), RD), 0, 0, 0, 1.5, 2.6, "버스", "#e9e8e2", .002), wtext(h.W.D, Flat(S_(34., EE(34) - 1.9), -RD), 0, 0, 0, 1.5, 2.2, "30", "#e9e8e2", .002)]
    P_(Point(*S_(34., EE(34) - 1.9)).buffer(1.3, 12).difference(Point(*S_(34., EE(34) - 1.9)).buffer(1.17, 12)), "#e9e8e2", trim=False)
    for s, t, sg in ((14., -2.9, 1), (-4., -2.9, 1)): ar(h, S_(s, t), RD * sg)
    ar(h, GM.T(722, 146), np.array((-.871, .491))); ar(h, GM.T(1042, 672), np.array((.91, -.42)))
    ty = "#d6ac34"
    for q in (((770, 131), (806, 119), (809, 126), (773, 138)), ((739, 84), (760, 52), (766, 56), (745, 88)), ((1050, 612), (1092, 596), (1094, 603), (1053, 619))): P_(Pg(GM.L_(GM.T, *q)), (ty, "bpave"), lift=.012, trim=False)
    P_(Pg(GM.L_(GM.T, (746, 112), (758, 124), (752, 130), (740, 118))), (ty, "bpave"), lift=.012, trim=False)
ss_ = lambda x: float(max(0., min(1., x)))
def ar(h, c, d, L=3.4): c, t = np.array(c, float), np.array(d, float); n = np.array((-t[1], t[0])); h.paint(Pg([tuple(c + t * u + n * v) for u, v in ((-L / 2, -.08), (L * .12, -.08), (L * .12, -.32), (L / 2, 0), (L * .12, .32), (L * .12, .08), (-L / 2, .08))]), "#e9e8e2", lift=.016, trim=False)
# ── 길가 물건 ──
NAVY, YB = "#1e2a55", "#e2b93a"
def boll(h, x, z):
    """남색 볼라드: 노란 띠 셋, 스텐 밑동"""
    D = h.W.D; g = float(h.gy(x, z)); cone_(D, x, z, g, .085, .085, .2, PL("#b9bdbe"), n=10); cone_(D, x, z, g + .2, .08, .08, .55, PL(NAVY), n=10); cone_(D, x, z, g + .75, .08, .05, .04, PL(NAVY), n=10); [cone_(D, x, z, g + y, .084, .084, .045, PL(YB), n=10) for y in (.42, .53, .64)]; h.W.fences.append([round(x, 2), round(z, 2), .14, round(g - .3, 2), round(g + .9, 2)])
def guard(h, L, k=2.0):
    """검은 쇠 보행 울타리: 네모 기둥, 위아래 가로대, 세로 살"""
    h.rail(L, 1.02, "#3a3d40", k, 1, .05, pick=.16); D = h.W.D; L = LineString(L); n = max(1, round(L.length / k)); [D.beam(V(p.x, float(h.gy(p.x, p.y)) - .05, p.y), V(p.x, float(h.gy(p.x, p.y)) + 1.1, p.y), .11, .11, PL("#2c2e31")) for i in range(n + 1) for p in (L.interpolate(i * L.length / n),)]
    P = [L.interpolate(i * L.length / n) for i in range(n + 1)]; [D.beam(V(a.x, float(h.gy(a.x, a.y)) + .14, a.y), V(b.x, float(h.gy(b.x, b.y)) + .14, b.y), .045, .045, PL("#3a3d40")) for a, b in zip(P, P[1:])]
def street(h):
    W, G_, D = h.W, h.W.G, h.W.D; gy = lambda p: float(h.gy(*p)); WW, EE = GM.WW, GM.EW_
    guard(h, line_st(lambda s: WW(s) - .28, -20.5, 40.5)); guard(h, line_st(lambda s: EE(s) + .28, -36., 43.)); guard(h, GM.FEN[:-1] + [GM.T(962, 541)], 2.2)
    for s in np.arange(-44, 41.5, 2.3): c = S_(s, GM.YL(s)); g = gy(c); cone_(D, *c, g, .13, .11, .05, PL("#2a2c2e"), n=9); [cone_(D, *c, g + .05 + .1 * k, .045, .045, .1, PL(("#d8432c", "#eeeeea")[k % 3 == 2]), n=7) for k in range(7)]
    for s in np.arange(27, 41, 2.): c = S_(s, GM.YL(s) + 2.7 * ss_((s - 22) / 18.)); g = gy(c); cone_(D, *c, g, .13, .11, .05, PL("#2a2c2e"), n=9); [cone_(D, *c, g + .05 + .1 * k, .045, .045, .1, PL(("#d8432c", "#eeeeea")[k % 3 == 2]), n=7) for k in range(7)]
    for px, py in ((783, 139), (773, 146), (763, 150), (752, 153), (727, 115), (736, 107), (717, 121), (708, 127), (741, 94), (747, 84), (752, 73), (757, 62), (1054, 632), (1057, 624), (1068, 611), (1079, 606)): boll(h, *GM.T(px, py))
    # 버스 승강장: 검은 틀과 지붕, 옅은 청록 유리 석 장, 긴 걸상
    f = fr_(-26.4, WW(-26.4) - 1.45); g = gy(f.uv(0, 0)); bk = M("#23272a", "plain"); L = 2.7; [f.box(G_, u - .05, u + .05, g, g + 2.5, -.62, -.5, bk, skip="d") for u in (-L, -L / 3, L / 3, L)]; f.box(G_, -L - .3, L + .3, g + 2.5, g + 2.66, -.95, .8, bk, skip=""); f.box(G_, -L - .05, L + .05, g + 2.66, g + 2.72, -.7, .55, M("#3b4043", "plain"), skip="")
    for a, b in ((-L, -L / 3), (-L / 3, L / 3), (L / 3, L)): f.box(D, a + .06, b - .06, g + .35, g + 2.35, -.575, -.545, PL("#8fc4b8"), skip=""); f.box(D, a + .06, b - .06, g + 2.0, g + 2.35, -.58, -.54, PL("#2f5a52"), skip="")
    for u in (-L, L): f.box(D, u - .02, u + .02, g + .35, g + 2.2, -.5, .25, PL("#a5d0c6"), skip=""); f.box(D, u - .04, u + .04, g, g + 2.5, .25, .33, PL("#23272a"), skip="d")
    f.box(D, -1.7, 1.7, g + .42, g + .48, -.4, -.02, M("#8a6a4a", "hwood"), skip=""); [f.box(D, u - .04, u + .04, g, g + .42, -.36, -.06, PL("#4a4e52"), skip="d") for u in (-1.5, 1.5)]; q = [f.uv(u, v) for u, v in ((-L, -.56), (L, -.56), (L, .3), (-L, .3))]; fence_(h, q[0], q[1], g - .3, g + 2.5); fence_(h, q[1], q[2], g - .3, g + 2.5); fence_(h, q[3], q[0], g - .3, g + 2.5)
    # 두 갈래 가로등(고깔 갓), 밤빛 밑동의 흰 가로등
    def twin(s, t):
        c = S_(s, t); g = gy(c); f = fr_(s, t); cone_(D, *c, g, .16, .12, .9, PL("#8b9093"), n=12); cone_(D, *c, g + .9, .09, .07, 4.9, PL("#a3a8aa"), n=10)
        for sg in (-1, 1): P = [(0, 5.6), (.35 * sg, 6.0), (.9 * sg, 6.05), (1.2 * sg, 5.75)]; [D.beam(f.p(a, g + b, 0), f.p(c_, g + e, 0), .06, .06, PL("#a3a8aa")) for (a, b), (c_, e) in zip(P, P[1:])]; q = f.uv(1.2 * sg, 0); cone_(D, *q, g + 5.5, .3, .07, .26, PL("#9aa0a3"), n=12); W.lamps.append([round(float(v), 2) for v in f.p(1.2 * sg, g + 5.45, 0)])
        W.fences.append([round(c[0], 2), round(c[1], 2), .2, round(g - .3, 2), round(g + 3, 2)])
    twin(-18.2, WW(-18.2) - 1.5)
    def deco(x, z, yaw=0.):
        g = gy((x, z)); f = Fr((x, z), np.array((math.cos(yaw), math.sin(yaw)))); br = PL("#7e4a34"); [cone_(D, x, z, g + a, r0, r1, b, br, n=12) for a, b, r0, r1 in ((0, .12, .24, .22), (.12, .5, .17, .12), (.62, .1, .16, .16), (.72, .35, .11, .09))]; cone_(D, x, z, g + 1.05, .075, .055, 5.2, PL("#dfe3e4"), n=10); ball3(D, x, g + 6.4, z, .1, "#dfe3e4", 1., 8, 5); cone_(D, x, z, g + 6.46, .05, .01, .3, PL("#dfe3e4"), n=8)
        T_ = np.linspace(0, 6.2832, 13); [D.beam(f.p(.38 + .2 * math.cos(a), g + 5.7 + .2 * math.sin(a), 0), f.p(.38 + .2 * math.cos(b), g + 5.7 + .2 * math.sin(b), 0), .035, .035, PL("#dfe3e4")) for a, b in zip(T_, T_[1:])]; D.beam(f.p(0, g + 5.5, 0), f.p(1.7, g + 5.62, 0), .05, .05, PL("#dfe3e4")); f.box(D, 1.55, 2.25, g + 5.58, g + 5.7, -.13, .13, PL("#5a6064"), skip=""); W.lamps.append([round(float(v), 2) for v in f.p(1.9, g + 5.5, 0)]); W.fences.append([round(x, 2), round(z, 2), .24, round(g - .3, 2), round(g + 3, 2)])
    for px, py in ((664, 84), (560, 98), (470, 118)): deco(*GM.T(px, py), .1)
    # 노란 신호 기둥과 감시 카메라 팔, 짙은 잿빛 신호등 기둥, 노란 배전 상자
    x, z = GM.T(757, 50); g = gy((x, z)); yl = PL("#e2a32a"); cone_(D, x, z, g, .17, .15, 6.4, yl, n=12); f = Fr((x, z), np.array((.86, -.51))); D.beam(f.p(0, g + 5.9, 0), f.p(7.6, g + 6.5, 0), .18, .18, yl); D.beam(f.p(.1, g + 4.7, 0), f.p(2.0, g + 5.95, 0), .1, .1, yl); f.box(D, -.5, -.16, g + 2., g + 2.85, -.22, .22, yl, skip=""); W.fences.append([round(x, 2), round(z, 2), .22, round(g - .3, 2), round(g + 3, 2)])
    W.signal(*GM.T(764, 42), gy(GM.T(764, 42)), np.array((.49, .87)), np.array((.87, -.49)), 5.6, None, np.array((.49, .87)))
    W.signal(*GM.T(1094, 606), gy(GM.T(1094, 606)), np.array((.49, .87)), np.array((.87, -.49)), 6.2, None, np.array((.87, -.49)))
    # 잿빛 배전함 둘과 파란 그림 배전함(그림은 옮기지 않고 빛깔만)
    for px, py, w, d, hh, c in ((713, 67, .55, .5, 1.35, "#7f8586"), (721, 65, .6, .45, 1.3, "#55595b")): x, z = GM.T(px, py); g = gy((x, z)); f = Fr((x, z), np.array((.97, -.24))); f.box(G_, -w / 2, w / 2, g, g + hh, -d / 2, d / 2, M(c, "plain"), skip=""); f.box(D, -w / 2 - .03, w / 2 + .03, g + hh, g + hh + .05, -d / 2 - .03, d / 2 + .03, PL("#6b7072"), skip=""); q = [f.uv(u, v) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]; [fence_(h, q[i], q[(i + 1) % 4], g - .3, g + 1.4) for i in range(4)]
    x, z = GM.T(736, 63); g = gy((x, z)); f = Fr((x, z), np.array((.97, -.24))); f.box(G_, -1.05, 1.05, g, g + .14, -.55, .55, M("#5f7a5a", "stucco"), skip=""); f.box(G_, -.98, .98, g + .14, g + 1.55, -.48, .48, M("#8fa9b4", "plain"), skip=""); f.box(D, .2, .97, g + .2, g + 1.5, .48, .49, PL("#3f7fb0"), skip="b"); f.box(D, -.95, .95, g + 1.55, g + 1.6, -.5, .5, PL("#3f88b8"), skip=""); q = [f.uv(u, v) for u, v in ((-1.05, -.55), (1.05, -.55), (1.05, .55), (-1.05, .55))]; [fence_(h, q[i], q[(i + 1) % 4], g - .3, g + 1.6) for i in range(4)]
    # 보도의 나무(박물관역 남쪽, 정류장 옆)
    for s, t, hh in ((28.5, WW(28.5) - 1.1, 6.2), (36.5, WW(36.5) - 1.1, 4.6)): c = S_(s, t); g = gy(c); tree_mark(G_, c[0], g - .05, c[1], hh, "zelkova", post=False); W.fences.append([round(c[0], 2), round(c[1], 2), .25, 0, 3]); fr_(s, t).box(D, -.6, .6, g - .02, g + .012, -.6, .6, PL("#5d564c"), skip="d")
    # 동쪽: 산울타리와 벚나무 줄, 막돌 가
    rg = np.random.default_rng(14)
    for s in np.arange(-34, 62, 1.25):
        t = EE(s) + 4.3 + .3 * rg.random(); c = S_(s, t); not (-5. < s < 16.5) and bush_mark(D, c[0], gy(c) + .25, c[1], .75 + .25 * rg.random(), "shrub", .95)
        if int((s + 34) / 1.25) % 5 == 2 and not -19 < s < 16: c = S_(s, t + 1.9); tree_mark(G_, c[0], gy(c) - .05, c[1], 5.6 + 1.6 * rg.random(), "cherry" if s > 24 else "pine", post=False)
def yardN(h):
    """마당 북쪽: 흰 비스듬한 그늘막 둘, 초록 지붕 매점, 네모 돌 걸상 줄"""
    W, G_, D = h.W, h.W.G, h.W.D; gy = lambda p: float(h.gy(*p)); wh = PL("#eceeee")
    for x, z, r in GM.TENT:
        g = gy((x, z)); f = Fr((x, z), np.array((.985, -.17))); w, d = 2.9, 2.2; sl = lambda u: 2.35 + .22 * (u + w)
        q = lambda u, v, e: f.p(u, g + sl(u) + e, v); top = [q(-w, d, .1), q(w, d, .1), q(w, -d, .1), q(-w, -d, .1)]; bot = [q(-w, d, 0), q(w, d, 0), q(w, -d, 0), q(-w, -d, 0)]; G_.quad(*top, M("#f1f3f3", "plain")); G_.quad(*bot[::-1], M("#e2eef5", "plain")); [G_.quad(bot[i], bot[(i + 1) % 4], top[(i + 1) % 4], top[i], M("#dfe2e2", "plain")) for i in range(4)]
        for u in (-1.5, 1.3):
            for v in (-.9, .9): c = f.uv(u, v); cone_(D, *c, g, .075, .075, sl(u), wh, n=10); W.fences.append([round(c[0], 2), round(c[1], 2), .13, round(g - .3, 2), round(g + 2.4, 2)])
        f.box(D, -1.5, 1.3, g + .42, g + .5, -.25, .25, M("#9a7350", "hwood"), skip=""); [f.box(D, u - .05, u + .05, g, g + .42, -.2, .2, PL("#8a8f92"), skip="d") for u in (-1.2, 1.)]; fence_(h, f.uv(-1.5, 0), f.uv(1.3, 0), g - .3, g + .6)
    x, z = GM.KIOSK; g = gy((x, z)); f = Fr((x, z), np.array((.975, -.22))); gr = M("#3f8f4a", "plain"); pk = M("#e6a9b8", "plain"); f.box(G_, -1.55, 1.55, g + .1, g + 1.05, -1., 1., gr, skip=""); f.box(G_, -1.5, 1.5, g + 1.05, g + 2.25, -.95, .95, M("#cfe0dc", "plain"), skip=""); [f.box(G_, a, b, g + 1.05, g + 2.25, -.98, .98, pk, skip="") for a, b in ((-1.53, -1.32), (1.32, 1.53), (-.08, .08))]; f.box(G_, -1.75, 1.75, g + 2.25, g + 2.62, -1.3, 1.3, M("#2f7d3c", "plain"), skip=""); f.box(D, -1.77, 1.77, g + 2.32, g + 2.52, -1.32, 1.32, PL("#8fc44a"), skip=""); [f.box(D, a, b, g + 1.2, g + 2.1, z0, z1, PL("#5f8f9a"), skip="") for a, b in ((-1.25, -.15), (.15, 1.25)) for z0, z1 in ((.96, .985), (-.985, -.96))]; f.box(D, -1.5, 1.5, g + 1.02, g + 1.09, .9, 1.3, PL("#d9dcd8"), skip=""); P4 = [f.uv(*v) for v in ((-1.55, 1.), (1.55, 1.), (1.55, -1.), (-1.55, -1.))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .5, g + 2) for i in range(4)]
    L = LineString(GM.CUBES)
    for k in range(int(L.length / 2.6) + 1):
        p = L.interpolate(2.6 * k); g = gy((p.x, p.y))
        if Point(*GM.KIOSK).distance(p) < 2.6 or any(Point(t[0], t[1]).distance(p) < 2.4 for t in GM.TENT): continue
        f = Fr((p.x, p.y), np.array((.985, -.17))); f.box(D, -.3, .3, g - .05, g + .5, -.3, .3, M("#aeb1b0", "stucco"), skip="d"); W.fences.append([round(p.x, 2), round(p.y, 2), .38, round(g - .3, 2), round(g + .6, 2)])
    # 꽃밭의 키 큰 풀과 버팀목 댄 어린나무
    rg = np.random.default_rng(8); bed = Pg(GM.BEDN).buffer(0)
    for c in h.scatter(bed, 1.15, 9, .5): bush_mark(D, c[0], gy(c) + .2, c[1], .5 + .35 * rg.random(), "shrub" if rg.random() < .6 else "grass", 1.1)
    for px, py in ((612, 128), (652, 122), (676, 132), (470, 178), (524, 160)): x, z = GM.T(px, py); g = gy((x, z)); tree_mark(G_, x, g - .05, z, 2.9, "maple", post=False); [D.beam(V(x + .9 * math.cos(a), g, z + .9 * math.sin(a)), V(x, g + 1.7, z), .05, .05, PL("#8a6a48")) for a in (.4, 2.5, 4.6)]
def gate_(h):
    """주차장 들머리 둘: 파란·흰 차단기, 노랑·검정 턱의 섬, 빨간 물막이, 파란 P 표지, 거친 돌담과 검은 가로널 울타리"""
    W, G_, D = h.W, h.W.G, h.W.D; gy = lambda p: float(h.gy(*p))
    a, b = GM.SWALL[0], GM.SWALL[-1]; h.wall(GM.SWALL, Y + 1.2, "#d6cfc0", mat="rubble", th=.3, capc="#e0dccf"); [fence_(h, p, q, Y - .5, Y + 1.6) for p, q in zip(GM.SWALL, GM.SWALL[1:])]
    for p, q in zip(GM.SLAT, GM.SLAT[1:]):
        p, q = np.array(p), np.array(q); L = math.dist(p, q); f = Fr(tuple((p + q) / 2), (q - p) / L); g = gy(f.o); [f.box(D, -L / 2, L / 2, g + .14 + .19 * k, g + .27 + .19 * k, -.025, .025, PL("#26292c"), skip="") for k in range(6)]; [f.box(D, u - .05, u + .05, g - .1, g + 1.4, -.05, .05, PL("#1c1e20"), skip="d") for u in np.linspace(-L / 2, L / 2, max(2, int(L / 2) + 1))]; fence_(h, tuple(p), tuple(q), g - .5, g + 1.6)
    h.shrubs([tuple(np.array(GM.SLAT[i]) + (np.array(GM.SLAT[i + 1]) - GM.SLAT[i]) * k / 9 + RE * .35) for i in (0, 1) for k in range(0, 9, 2)], r=(.25, .4))
    def island(px0, py0, px1, py1, posts):
        a, b = np.array(GM.T(px0, py0)), np.array(GM.T(px1, py1)); L = math.dist(a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t); g = gy(f.o); f.box(G_, -L / 2, L / 2, g - .2, g + .17, -.42, .42, M("#c9c6bb", "stucco"), skip="d"); n = int(L / .45); [f.box(D, -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n, g - .1, g + .175, -.44, .44, PL(("#e0b02a", "#26282a")[k % 2]), skip="td") for k in range(n)]
        for u, kind in posts:
            if kind == "k": f.box(G_, u - .28, u + .28, g + .17, g + 1.65, -.2, .2, M("#2f62b8", "plain"), skip=""); f.box(D, u - .18, u + .18, g + 1.0, g + 1.45, -.215, .215, PL("#15181c"), skip=""); f.box(D, u - .29, u + .29, g + .17, g + .35, -.21, .21, PL("#e9ebec"), skip="")
            else: f.box(G_, u - .2, u + .2, g + .17, g + 1.2, -.18, .18, M("#e6e9ea", "plain"), skip=""); f.box(D, u - .21, u + .21, g + .95, g + 1.1, -.19, .19, PL("#2f62b8"), skip="")
        fence_(h, tuple(a), tuple(b), g - .3, g + 1.5)
    island(714, 158, 672, 181, ((-2.2, "k"), (-.9, "b"), (1.6, "k"))); island(1092, 637, 1060, 652, ((-1.2, "k"), (.6, "b")))
    for px, py in ((703, 131), (696, 135)): x, z = GM.T(px, py); g = gy((x, z)); f = Fr((x, z), np.array((-.871, .491))); [f.box(D, -.6, .6, g + y0, g + y1, -w_, w_, PL(c), skip="") for y0, y1, w_, c in ((0, .3, .26, "#d83a24"), (.3, .62, .16, "#e2472f"), (.62, .84, .1, "#d83a24"))]; fence_(h, f.uv(-.6, 0), f.uv(.6, 0), g - .3, g + .9)
    x, z = GM.T(737, 154); g = gy((x, z)); f = Fr((x, z), np.array((.871, -.491))); f.box(D, -.3, .3, g, g + 2.0, -.06, .06, PL("#20406e"), skip="d"); f.box(D, -.3, .3, g + 1.2, g + 1.9, -.065, .065, PL("#2f72c8"), skip=""); W.sign(f, 0, g + 1.58, .07, .42, .42, "P", ("#2f72c8", "#ffffff"), bare=True); W.sign(Fr(f.o, -f.t, -f.n), 0, g + 1.58, .07, .42, .42, "P", ("#2f72c8", "#ffffff"), bare=True); W.fences.append([round(x, 2), round(z, 2), .32, round(g - .3, 2), round(g + 2, 2)])
def tower(h):
    """초록 쇠뼈대 탑: 격자 다리 둘이 나란히 서고, 바다 쪽 위쪽을 커다란 격자판 하나가 이어요(배에 물살을 알리는 조류신호소로 보여요). 길 쪽 기둥은 30 m 남짓에서 비스듬히 잘려요"""
    W, G_, D = h.W, h.W.G, h.W.D; gc, gd, dk = PL("#86c43e"), PL("#69a234"), PL("#3f6a34"); ax = GM.AXT / np.hypot(*GM.AXT); sw = np.array((-ax[1], ax[0])); H_, HB, HF0, HF1, g = 43., 27.5, 29.5, 33.5, Y; w = 1.6; V0, V1, V2 = -3.6, -.6, 3.6     # 길 쪽(-) → 바다 쪽(+)
    for c in GM.TWR:
        c = np.array(c); P = lambda u, v, y: V(c[0] + ax[0] * u + sw[0] * v, g + y, c[1] + ax[1] * u + sw[1] * v); n = 13
        for u in (-w, w): G_.beam(P(u, V0, -.3), P(u, V0, HF0), .24, .24, gc); G_.beam(P(u, V1, -.3), P(u, V1, H_), .24, .24, gc); G_.beam(P(u, V2, -.3), P(u, V2, H_), .24, .24, gc); G_.beam(P(u, V0, HF0), P(u, V1, HF1), .2, .2, gc)
        for k in range(n):
            y0, y1 = H_ * k / n, H_ * (k + 1) / n; faces = [((-w, V1), (-w, V2)), ((w, V1), (w, V2)), ((-w, V2), (w, V2)), ((-w, V1), (w, V1))] + ([((-w, V0), (-w, V1)), ((w, V0), (w, V1)), ((-w, V0), (w, V0))] if y1 <= HF0 + .2 else [])
            for p, q in faces: G_.beam(P(*p, y1), P(*q, y1), .12, .12, gc); G_.beam(P(*p, y0), P(*q, y1), .09, .09, gd); D.beam(P(*q, y0), P(*p, y1), .09, .09, gd)
        D.beam(P(-w, V0, HF0), P(w, V0, HF0), .12, .12, gc); [D.beam(P(w + .25, .6, y), P(w + .25, 1.2, y), .04, .04, dk) for y in np.arange(.5, H_, .5)]; [D.beam(P(w + .25, e, 0), P(w + .25, e, H_), .06, .06, dk) for e in (.6, 1.2)]
        q = [P(u * 1.06, v, 0) for u, v in ((-w, V0), (w, V0), (w, V2), (-w, V2))]; [fence_(h, (q[i][0], q[i][2]), (q[(i + 1) % 4][0], q[(i + 1) % 4][2]), g - .5, g + 3) for i in range(4)]
        for u in (-w, w):
            for v in (V0, V1, V2): p = P(u, v, 0); D.cbox((p[0], g + .2, p[2]), (.7, .5, .7), M("#b9b6ac", "stucco"))
    m = (np.array(GM.TWR[0]) + GM.TWR[1]) / 2; B = lambda u, v, y: V(m[0] + ax[0] * u + sw[0] * v, g + y, m[1] + ax[1] * u + sw[1] * v); U = np.linspace(-9.6, 9.6, 17); R_ = np.linspace(HB, H_, 9)
    for v in (V2 + .15, V2 + .95): [(G_ if v < V2 + .5 else D).beam(B(u, v, HB), B(u, v, H_), .09, .09, gc) for u in U]; [(G_ if v < V2 + .5 else D).beam(B(U[0], v, y), B(U[-1], v, y), .1, .1, gc) for y in R_]
    [D.beam(B(u, V2 + .15, y), B(u, V2 + .95, y), .07, .07, gd) for u in U[::2] for y in R_]; [D.beam(B(a, V2 + .95, R_[j]), B(b, V2 + .95, R_[j + 1]), .05, .05, gd) for i, (a, b) in enumerate(zip(U, U[1:])) for j in range(8) if (i + j) % 2]
    for i, (a, b) in enumerate(zip(U, U[1:])):                                                                       # 신호판: 격자 칸마다 작은 네모 판
        for j in range(8): u, y = (a + b) / 2, (R_[j] + R_[j + 1]) / 2; q = [B(u - .28, V2 + 1.0, y - .3), B(u + .28, V2 + 1.0, y - .3), B(u + .28, V2 + 1.0, y + .3), B(u - .28, V2 + 1.0, y + .3)]; D.quad(*q, dk); D.quad(*q[::-1], dk)
    [D.beam(B(a, V2 + .5, H_ + .9), B(b, V2 + .5, H_ + .9), .05, .05, gc) for a, b in ((-9.6, 9.6),)]; [D.beam(B(u, V2 + .5, H_), B(u, V2 + .5, H_ + .9), .05, .05, gc) for u in U[::2]]; [D.beam(B(3. + e, 1.5, H_), B(3. + e, 1.5, H_ + 2.6), .08, .08, gc) for e in (-.6, .6)]; [D.beam(B(2.4, 1.5, H_ + y), B(3.6, 1.5, H_ + y), .06, .06, gc) for y in (.6, 1.3, 2., 2.6)]; D.beam(B(-2., 1.5, H_), B(-2., 1.5, H_ + 4.), .05, .05, PL("#9aa0a0"))
    # 두 다리 사이 작은 집: 분홍 벽, 낮은 밤빛 지붕
    x, z = GM.HUT; (v, *_), _ = up(h, [(x + ax[0] * u + sw[0] * q, z + ax[1] * u + sw[1] * q) for u, q in ((-3.1, 4.4), (3.1, 4.4), (3.1, -4.4), (-3.1, -4.4))], 2.9, ("#d9b59a", "stucco"), [(x - sw[0] * 4.4, z - sw[1] * 4.4)], y=Y, side=("#d9b59a", "stucco"), par=0, roof="#4f4a46"); face(v); f = Fr((x, z), sw, ax); l, e = 5.1, 3.8; r_ = [f.p(-l, Y + 2.85, -e), f.p(l, Y + 2.85, -e), f.p(l, Y + 2.85, e), f.p(-l, Y + 2.85, e), f.p(-2., Y + 4., 0), f.p(2., Y + 4., 0)]; sh = M("#6a564a", "tiles")
    [G_.quad(*q, sh) for p in ((3, 2, 5, 4), (1, 0, 4, 5)) for q in ([r_[i] for i in p], [r_[i] for i in p[::-1]])]; [G_.tri(*q, sh) for p in ((2, 1, 5), (0, 3, 4)) for q in ([r_[i] for i in p], [r_[i] for i in p[::-1]])]; v.b(1.2, 2.2, .0, 2.1, .0, .06, "#7a6a5a", skip="b"); fe = Fr(f.uv(0, 3.1), sw * 1., ax); fe.box(D, -.6, .6, Y + .9, Y + 1.7, 0, .22, PL("#2f7a4f"), skip="b")
# ── 박물관역 ──
OCH, WPN, WPL = ("#d2953c", "panel"), ("#eceeee", "wpanel"), ("#e6e9e9", "plain")
def extrude(m, prof, s0, s1, t_of, c, both=True):
    """길 방향으로 뽑은 면: prof = [(t, y), …]"""
    for (a, ya), (b, yb) in zip(prof, prof[1:]):
        p = [V(S_(s0, a)[0], ya, S_(s0, a)[1]), V(S_(s1, a)[0], ya, S_(s1, a)[1]), V(S_(s1, b)[0], yb, S_(s1, b)[1]), V(S_(s0, b)[0], yb, S_(s0, b)[1])]
        m.quad(*p, c); both and m.quad(*p[::-1], c)
def endcap(m, prof, y0, s, c, sg):
    """끝벽: 지붕 곡선 아래를 막아요(y0 은 수 또는 t 의 함수)"""
    f0 = y0 if callable(y0) else (lambda t: y0)
    for (a, ya), (b, yb) in zip(prof, prof[1:]):
        if min(ya - f0(a), yb - f0(b)) < .01: continue
        p = [V(S_(s, a)[0], f0(a), S_(s, a)[1]), V(S_(s, b)[0], f0(b), S_(s, b)[1]), V(S_(s, b)[0], yb, S_(s, b)[1]), V(S_(s, a)[0], ya, S_(s, a)[1])]; m.quad(*(p if sg > 0 else p[::-1]), c)
def wallS(m, s0, s1, t, y0, y1, c, sg):
    """길과 나란한 벽(sg: +1 동쪽을 봄)"""
    a, b = S_(s0, t), S_(s1, t); p = [V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1])]; m.quad(*(p[::-1] if sg > 0 else p), c)
def wallT(m, t0, t1, s, y0, y1, c, sg):
    """길을 가로지르는 벽(sg: +1 남쪽을 봄)"""
    a, b = S_(s, t0), S_(s, t1); p = [V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1])]; m.quad(*(p if sg > 0 else p[::-1]), c)
def station(h):
    W, G_, D = h.W, h.W.G, h.W.D; gy = lambda s, t: float(h.gy(*S_(s, t))); g = .1; S0, S1, TW, TM, TE = GM.S0, GM.S1, GM.TW0, GM.TM0, GM.TE0; WP, WL = M(*WPN), M(*WPL); YF, YB_, YD = 9.35, 4.75, 11.9                              # 승강장 바닥 밑 · 밑면 · 위층 창턱
    F = lambda s, t: fr_(s, t)
    # 기둥: 주황 타일 네모기둥, 눈높이의 물빛 띠(안내 그림은 옮기지 않음)
    for s in GM.COLS:
        for t in (GM.TWC, GM.TEC):
            f = F(s, t); y = gy(s, t); f.box(G_, -.5, .5, y - .2, YB_ + .27, -.5, .5, M(*OCH), skip="td"); f.box(D, -.515, .515, y + 1.25, y + 2.05, -.515, .515, PL("#86bfd6"), skip=""); q = [f.uv(u, v) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]; [fence_(h, q[i], q[(i + 1) % 4], y - .5, y + 3) for i in range(4)]
    # 밑면: 검은 콘크리트 보와 초록 그물, 북쪽 앞은 짙은 가로 살
    c_ = [V(S_(s, t)[0], YB_ + .25, S_(s, t)[1]) for s, t in ((S0 + 3.4, TW + .6), (S1 - .5, TW + .6), (S1 - .5, TE - .2), (S0 + 3.4, TE - .2))]; G_.quad(*c_[::-1], M("#3c5a4c", "stucco")) if np.cross(c_[1] - c_[0], c_[2] - c_[0])[1] > 0 else G_.quad(*c_, M("#3c5a4c", "stucco"))
    for t in np.linspace(TW + 1.6, TE - 1., 7): F((S0 + S1) / 2 + 1.5, t).box(D, -(S1 - S0) / 2 + 2., (S1 - S0) / 2 - .6, YB_ - .1, YB_ + .25, -.16, .16, PL("#30463c"), skip="t")
    for s in np.arange(S0 + 5, S1, 3.8): F(s, (TW + TE) / 2).box(D, -.15, .15, YB_ - .22, YB_ + .25, (TW - TE) / 2 + .8, (TE - TW) / 2 - .4, PL("#2c4038"), skip="t")
    for t in np.arange(TW + .7, TE - .3, .3): F(S0 + 1.8, t).box(D, -1.5, 1.6, YB_ + .02, YB_ + .12, -.1, .1, PL("#4a4440" if int(t * 3.4) % 2 else "#403a37"), skip="t")
    F(S0 + 1.8, (TW + TE) / 2).box(G_, -1.7, 1.7, YB_ + .12, YB_ + .2, (TW - TE) / 2 + .2, (TE - TW) / 2 - .2, M("#2b2826", "plain"), skip="t")
    # 아랫띠(흰 쇠판 벽): 네 면. 서쪽 모서리는 비스듬히 접혀요
    lo, hi = YB_ - .12, YF - .1
    wallT(G_, TW, TE, S0, lo, hi, WP, -1); wallT(G_, TW, TE, S1, lo, hi, WP, 1); wallS(G_, S0, S1, TE, lo, hi, WP, 1); wallS(G_, S0, S1, TW, lo, hi, WP, -1); [F(s, (TW + TE) / 2).box(G_, -.22, .22, lo - .1, lo + .02, (TW - TE) / 2 - .02, (TE - TW) / 2 + .02, M("#8d9294", "plain"), skip="t") for s in (S0 + .2, S1 - .2)]; [F((S0 + S1) / 2, t).box(G_, (S0 - S1) / 2, (S1 - S0) / 2, lo - .1, lo + .02, -.22, .22, M("#8d9294", "plain"), skip="t") for t in (TW + .2, TE - .2)]
    # 승강장 바닥(활꼴 지붕 집은 바다열차가 지나가요)
    for s0, s1, t0, t1 in ((S0, S1, -7.8, TE), (S0, S1, TW, -11.35)): F((s0 + s1) / 2, (t0 + t1) / 2).box(G_, (s0 - s1) / 2, (s1 - s0) / 2, hi - .1, hi, (t0 - t1) / 2, (t1 - t0) / 2, M("#a9a8a2", "stucco"), skip="")
    F((S0 + S1) / 2, (TM - 7.8) / 2).box(G_, (S0 - S1) / 2 + .1, (S1 - S0) / 2 - .1, hi, 11.25, (-7.8 - TM) / 2, (TM + 7.8) / 2, M("#b9b8b2", "stucco"), skip="d"); F((S0 + S1) / 2, -7.75).box(D, (S0 - S1) / 2 + .1, (S1 - S0) / 2 - .1, 11.25, 11.27, -.0, .3, PL("#dcae34"), skip="d")
    # 활꼴 지붕 집(서쪽): 주황 기둥 사이가 트인 벽, 흰 지붕 네 칸의 청록 유리와 주황 살
    arc = [(TW, 13.9), (TW + .35, 14.8), (TW + 1.2, 15.7), (TW + 2.6, 16.35), (TW + 4.4, 16.7), (TM, 16.8)]; rf = lambda t: float(np.interp(t, *zip(*arc))); wallS(G_, S0, S1, TW, 13.2, 13.9, WL, -1); wallS(G_, S0, S1, TW + .25, 13.2, 13.9, WL, 1)
    for s in GM.COLS: F(s, TW + .2).box(G_, -.45, .45, hi, 13.25, -.18, .3, M(*OCH), skip="td")
    for a, b in zip((S0,) + GM.COLS, GM.COLS + (S1,)):
        a_, b_ = a + (.45 if a > S0 else 0), b - (.45 if b < S1 else 0); f = F((a_ + b_) / 2, TW + .12); L = (b_ - a_) / 2; L > .3 and ([f.box(G_, -L, L, hi + y, hi + y + .06, -.05, .05, PL("#8d9598"), skip="") for y in (.45, .9, 1.35)], [f.box(D, u - .025, u + .025, hi, hi + 1.4, -.03, .03, PL("#8d9598"), skip="") for u in np.linspace(-L, L, max(2, int(2 * L / 1.1)))])
    extrude(G_, arc, S0 - .35, S1 + .35, None, M("#eef0f0", "plain")); SG = ((-10.3, -5.2), (-1., 4.1), (8.3, 13.4), (17.6, 22.7))
    for a, b in SG:
        extrude(D, [(t, y + .05) for t, y in arc[2:5]], a, b, None, PL("#7fb9bd"), False) if False else [wall_roof(D, [(t, y + .05) for t, y in arc[2:5]], a + (b - a) * k / 5 + .05, a + (b - a) * (k + 1) / 5 - .05, PL(("#7fb9bd", "#8fc6c8")[k % 2])) for k in range(5)]
        for s in (a - .55, b + .55): [D.beam(V(*(lambda q: (q[0], y0 + .06, q[1]))(S_(s, t0))), V(*(lambda q: (q[0], y1 + .06, q[1]))(S_(s, t1))), .7, .1, PL("#d8923a")) for (t0, y0), (t1, y1) in zip(arc, arc[1:])]
    for s, sg in ((S0 - .33, -1), (S1 + .33, 1)):                                                                    # 지붕 끝: 흰 판에 난 바다열차 길 문
        o0, o1 = -11.25, -7.95; top = lambda t: rf(t) - .34 if o0 - .01 <= t <= o1 + .01 else hi; pr = sorted(set([t for t, _ in arc] + [o0 - .011, o0, o1, o1 + .011, TW + .01, -10.4, -9.6, -8.8])); endcap(G_, [(t, rf(t)) for t in pr], top, s, WP, sg); endcap(G_, [(t, rf(t)) for t in pr], top, s - sg * .12, WL, -sg)
        [D.beam(V(*(lambda q: (q[0], y0, q[1]))(S_(s, t0))), V(*(lambda q: (q[0], y1, q[1]))(S_(s, t1))), .16, .2, PL("#dfe3e4")) for (t0, y0), (t1, y1) in zip(arc, arc[1:])]
    f = Fr(S_(S1 + .35, -8.9), RE, RD); W.sign(f, 2.05, 15.3, .03, 2.3, .8, "박물관역", (WPL[0], "#2a4f9c"), bare=True); W.sign(f, 2.05, 14.75, .03, 1.9, .36, "Museum Stn.", (WPL[0], "#2a4f9c"), bare=True)
    # 동쪽 높은 집(남쪽 20 m): 끝이 둥글게 말린 지붕과 노란 주황 테
    R_ = [(TM, 18.1), (TM + 2.5, 18.7), (TM + 5.5, 19.2), (TM + 8.3, 19.5), (TE - 1.3, 19.45), (TE - .5, 19.1), (TE - .1, 18.5), (TE + .05, 17.8)]; A0 = 3.2; top = lambda t: float(np.interp(t, *zip(*R_)))
    extrude(G_, R_, A0 - .3, S1 + .5, None, M("#e9ebeb", "wpanel")); wallS(G_, A0, S1, TE, hi, 18.1, WP, 1); wallS(G_, A0, S1, TM, 15.6, 18.1, WP, -1); hall(h, hi); extrude(G_, [(t, y - .14) for t, y in arc], S0, S1, None, M("#8f999d", "plain")); endcap(G_, R_, hi, S1, WP, 1); endcap(G_, R_, 13.2, A0, WP, -1); wallS(G_, S0, A0, TM, 15.6, 16.8, WP, -1)
    [D.beam(V(*(lambda q: (q[0], y0, q[1]))(S_(s, t0))), V(*(lambda q: (q[0], y1, q[1]))(S_(s, t1))), .5, .34, PL("#dd9a2e")) for s in (S1 + .35,) for (t0, y0), (t1, y1) in zip(R_, R_[1:])]
    F(S1 + .06, (TM + TE) / 2).box(D, -.05, .05, 12.15, 12.3, (TM - TE) / 2, (TE - TM) / 2, PL("#9aa1a4"), skip="")
    fS = Fr(S_(S1, 0), RE, RD); fS = fS if np.dot(np.array(fS.p(0, 0, 1))[[0, 2]] - np.array(S_(S1, 0)), RD) > 0 else Fr(S_(S1, 0), -RE, RD); sx = 1 if np.dot(fS.t, RE) > 0 else -1; U = lambda t: sx * t
    W.sign(fS, U(-.4), 17.1, .04, 5.6, 1.2, "월미바다열차", (WPN[0], "#2a4f9c"), bare=True); W.sign(fS, U(-.4), 16.35, .04, 4.6, .62, "Wolmi Sea Train", (WPN[0], "#2a4f9c"), bare=True)
    def win_(f, x, y0, w, hh, c="#4f7f88", n=1): f.box(D, x - w / 2 - .06, x + w / 2 + .06, y0 - .06, y0 + hh + .06, .0, .05, PL("#c3c9cb"), skip="b"); [f.box(D, x - w / 2 + w * k / n + .03, x - w / 2 + w * (k + 1) / n - .03, y0, y0 + hh, .05, .07, PL(c), skip="b") for k in range(n)]
    for t, y in ((-2.2, 14.1), (2.4, 14.1), (2.4, 10.2), (-2.2, 6.4)): win_(fS, U(t), y, .85, 1.5)
    [win_(fS, U(-4.3), 9.9 + .95 * k, 1.9, .8, "#4f8f98", 3) for k in range(3)]
    fE = Fr(S_(0, TE), -RD, RE); [win_(fE, -s, y, 1.1, 1.3) for s in (6., 10., 14., 18., 22.) for y in (13.2, 9.9)]; f = fS; f.box(D, U(3.2) - 1.25, U(3.2) + 1.25, 5.5, 7.1, .04, .12, PL("#1f5fb4"), skip=""); [D.beam(f.p(U(3.2) + a, 6.3, .0), f.p(U(3.2) + a, 6.3, .1), .1, .1, PL("#8a9194")) for a in (-.8, .8)]; [D.beam(f.p(U(3.2) + x0, y0, .135), f.p(U(3.2) + x1, y1, .135), .07, .02, PL("#f2f4f4")) for x0, y0, x1, y1 in ((.1, 5.6, .1, 6.1), (.1, 6.1, -.45, 6.45), (.1, 6.1, .6, 6.45))]; f.box(D, U(3.2) - 1.15, U(3.2) - .15, 6.62, 6.98, .12, .135, PL("#7a5230"), skip="b")
    # 북쪽: 트인 복도와 윗띠, 지붕 마당(붉은 밤빛 낮은 집, 주황 테)
    yl, yh = 11.95, lambda t: float(np.interp(t, (TM, TE), (14.9, 13.7))); pr = [(TM, yh(TM)), (TE, yh(TE))]; endcap(G_, pr, lambda t: yl, S0, WP, -1); endcap(G_, pr, lambda t: yl, S0 + .3, WL, 1); wallS(G_, S0, A0, TE, yl, 13.7, WP, 1); wallS(G_, S0 + 2.6, A0, TE, hi, yl, WP, 1); wallT(G_, TM, TE, S0 + 2.6, hi, yl + .2, M("#3f4a4e", "plain"), -1); F(S0 + 1.3, (TM + TE) / 2).box(D, -1.3, 1.4, yl + .15, yl + .25, (TM - TE) / 2 + .1, (TE - TM) / 2 - .1, PL("#cfeaff"), skip="t")
    f = Fr(S_(S0, 0), -RE, -RD); [f.box(D, -TE, -TM, hi + y, hi + y + .06, -.1, -.04, PL("#eef1f1"), skip="") for y in (.35, .7, 1.05)]; [f.box(D, u - .03, u + .03, hi, hi + 1.1, -.1, -.04, PL("#eef1f1"), skip="") for u in np.linspace(-TE + .05, -TM - .05, 9)]; [f.box(D, u - .12, u + .12, hi, yl + .1, -2.58, -2.5, PL("#8fb4bd"), skip="b") for u in np.linspace(-TE + 1.2, -TM - 1., 6)]
    W.sign(f, 2.2, 13.4, .04, 5.6, 1.2, "월미바다열차", (WPN[0], "#2a4f9c"), bare=True); W.sign(f, 2.2, 12.62, .04, 4.6, .62, "Wolmi Sea Train", (WPN[0], "#2a4f9c"), bare=True); W.sign(f, 2.6, 7.95, .04, 4.2, 1.15, "박물관역", (WPN[0], "#2a4f9c"), bare=True); W.sign(f, 2.6, 7.2, .04, 3.4, .55, "Museum Stn.", (WPN[0], "#2a4f9c"), bare=True); win_(f, 5.9, 6.3, .8, 1.6)
    x0 = 2.6; T_ = np.linspace(0, 6.2832, 25); ringq(D, f, x0, 6.1, .44, .56, .05, PL("#d8392c")); ringq(D, f, x0, 6.1, 0., .44, .045, PL("#f4f4f0")); W.sign(f, x0, 6.12, .07, .62, .34, "4.5m", ("#f4f4f0", "#1c1e20"), bare=True)
    TI = -2.2; wallS(G_, S0 + .3, A0, TI + .06, 13., 16.6, WP, 1); F((S0 + A0) / 2, (TM + TI) / 2).box(G_, (S0 - A0) / 2, (A0 - S0) / 2, 16.5, 16.8, (TM - TI) / 2 - .1, (TI - TM) / 2 + .1, M("#dfe2e2", "plain"), skip="")
    F((S0 + A0) / 2, (TI + TE) / 2).box(G_, (S0 - A0) / 2 + .15, (A0 - S0) / 2, 12.9, 13.05, (TI - TE) / 2 + .06, (TE - TI) / 2 - .1, M("#5a5f60", "stucco"), skip=""); wallS(G_, S0, A0, TM + .1, 12., 16.7, WP, 1)
    for s0, s1, t0, t1 in ((-9.8, -9.4, TI + .3, TE - .4), (1.2, 1.6, TI + .3, TE - .4), (-9.8, 1.6, TE - .8, TE - .4), (-9.8, 1.6, TI + .3, TI + .7)): F((s0 + s1) / 2, (t0 + t1) / 2).box(G_, (s0 - s1) / 2, (s1 - s0) / 2, 13.05, 14.25, (t0 - t1) / 2, (t1 - t0) / 2, M("#a8673f", "panel"), skip="d")
    F(1.9, 1.5).box(G_, -1.3, 1.2, 13.05, 16.1, -3.3, 3.4, M("#55392f", "panel"), skip="d"); F(1.9, 1.5).box(G_, -1.5, 1.3, 16.1, 16.45, -3.5, 3.6, M("#c2573a", "plain"), skip=""); [F(-9.9, t).box(D, -.03, .03, 14.25, 15.1, -.03, .03, PL("#5d6467"), skip="") for t in np.linspace(TI + .4, TE - .5, 6)]; F(-9.9, (TI + TE) / 2).box(D, -.03, .03, 15.05, 15.12, (TI - TE) / 2 + .4, (TE - TI) / 2 - .5, PL("#5d6467"), skip="")
    # 승강기 탑(북동쪽)과 동쪽 유리 계단집
    def glasst(s0, s1, t0, t1, y1, door=None):
        a, b = (s1 - s0) / 2, (t1 - t0) / 2; f = F((s0 + s1) / 2, (t0 + t1) / 2); y = gy(f.o @ np.array((0, 0)) if False else (s0 + s1) / 2, (t0 + t1) / 2); f.box(G_, -a - .12, a + .12, y - .3, y + .45, -b - .12, b + .12, M("#c9cbc8", "stucco"), skip="d"); f.box(G_, -a, a, y + .45, y + 3.3, -b, b, M("#17191c", "panel"), skip="d"); f.box(G_, -a, a, y + 3.3, y1, -b, b, M("#4d7694", "plain"), skip="d"); f.box(G_, -a - .15, a + .15, y1, y1 + .3, -b - .15, b + .15, M("#e6e9ea", "plain"), skip="")
        for yy in np.arange(y + 3.3, y1, 1.65): f.box(G_, -a - .03, a + .03, yy - .035, yy + .035, -b - .03, b + .03, PL("#22282c"), skip="")
        for u in np.linspace(-a, a, 3): [f.box(G_, u - .05, u + .05, y + 3.3, y1, v - .03, v + .03, PL("#22282c"), skip="") for v in (-b, b)]
        for v in np.linspace(-b, b, 3): [f.box(G_, u - .03, u + .03, y + 3.3, y1, v - .05, v + .05, PL("#22282c"), skip="") for u in (-a, a)]
        for i, (yy, u0, w_) in enumerate((q, a * (((i_ * 37) % 10) / 5. - 1) * .5, .5) for i_, q in enumerate(np.arange(y + 4.2, y1 - 1, 1.65))): f.box(D, u0 - w_, u0 + w_, yy - .5, yy + .5, b + .005, b + .02, PL(("#7da3b8", "#3f6580")[i % 2]), skip="b"); f.box(D, u0 - w_, u0 + w_, yy - .5, yy + .5, -b - .02, -b - .005, PL(("#3f6580", "#7da3b8")[i % 2]), skip="b")
        if door is not None: f.box(D, -a - .16, -a + .02, y + .02, y + 2.5, -.85, .85, PL("#c9b79a"), skip=""); f.box(D, -a - .18, -a - .14, y + .05, y + 2.25, -.55, .55, PL("#8f979a"), skip="")
        q = [f.uv(u, v) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))]; [fence_(h, q[i], q[(i + 1) % 4], y - .5, y + 4) for i in range(4)]
    glasst(S0 - 3.9, S0 - .25, 4.75, 8.2, 20., 1); glasst(10.2, 14.4, TE + .15, TE + 3.2, 11.6)
    F(5., TE + 1.5).box(G_, -5.2, 5.2, 11.3, 11.5, -1.5, 1.5, M("#8fb9bc", "plain"), skip=""); F(5., TE + 1.5).box(G_, -5.2, 5.2, YB_, YB_ + .35, -1.5, 1.5, M("#c9cccb", "plain"), skip=""); f = F(5., TE + 2.95); f.box(D, -5.2, 5.2, YB_ + .35, 11.3, -.03, .03, PL("#4f7f8a"), skip=""); [f.box(D, u - .04, u + .04, YB_ + .35, 11.3, -.05, .05, PL("#c9d0d2"), skip="") for u in np.linspace(-5.2, 5.2, 8)]; [f.box(D, -5.2, 5.2, y - .03, y + .03, -.05, .05, PL("#c9d0d2"), skip="") for y in (6.6, 8.2, 9.8)]; wallT(D, TE, TE + 3., -.2, YB_, 11.3, PL("#4f7f8a"), -1)
    # 계단: 서쪽(보도에서 북쪽으로 오름) · 동쪽(한 번 꺾어 오름)
    stc, rc = M("#8a8d8c", "stucco"), PL("#3c4043")
    def flight(s0, s1, t, w, y0, y1, col=stc):
        n = max(2, round(abs(y1 - y0) / .17)); d = (s1 - s0) / n; r = (y1 - y0) / n; f = F(0, t)
        for k in range(n): a, b = sorted((s0 + d * k, s0 + d * (k + 1))); f.box(D, a, b + .02, y0 + r * (k + 1) - .1, y0 + r * (k + 1), -w / 2, w / 2, col, skip="")
        for v in (-w / 2, w / 2):
            D.beam(f.p(s0, y0 - .05, v), f.p(s1, y1 - .05, v), .1, .34, PL("#c3c6c4")); [D.beam(f.p(s0, y0 + e + .1, v), f.p(s1, y1 + e + .1, v), .05, .05, rc) for e in (.3, .95)]; m = max(2, int(abs(s1 - s0) / .3)); [D.beam(f.p(s0 + (s1 - s0) * k / m, y0 + (y1 - y0) * k / m + .1, v), f.p(s0 + (s1 - s0) * k / m, y0 + (y1 - y0) * k / m + 1.05, v), .03 if k % 4 else .06, .03 if k % 4 else .06, rc) for k in range(m + 1)]
            q = f.uv(s0, v), f.uv(s1, v); fence_(h, q[0], q[1], min(y0, y1) - .5, max(y0, y1) + 1.2)
    y = gy(3., -7.6); flight(3., -5.2, -7.6, 1.4, y, YB_ + .1); q = [S_(3., -8.35), S_(3., -6.85)]; fence_(h, q[0], q[1], y - .3, y + 2); F(-.9, -7.6).box(D, -.2, .2, y, 2.4, -.65, .65, PL("#4a4e50"), skip="d"); F(1.3, -7.6).box(G_, -1.1, 1.1, y, y + .85, -.7, .7, M("#dfe2e2", "plain"), skip="d")
    t0, t1 = TE + .95, TE + 2.6; y = gy(3., t0); flight(2.6, -2.4, t0, 1.45, y, 2.7); F(-3.3, (t0 + t1) / 2).box(G_, -.95, .95, 2.5, 2.7, -1.55, 1.55, M("#c3c6c4", "plain"), skip=""); flight(-2.4, 2.4, t1, 1.45, 2.7, YB_ + .1); f = F(-3.3, (t0 + t1) / 2); [D.beam(f.p(a, 2.7 + e, b), f.p(c, 2.7 + e, d), .05, .05, rc) for (a, b), (c, d) in (((-.95, -1.55), (-.95, 1.55)), ((-.95, -1.55), (.95, -1.55)), ((-.95, 1.55), (.95, 1.55))) for e in (.35, .7, 1.05)]; [f.box(D, a - .09, a + .09, y, 2.5, b - .09, b + .09, PL("#c3c6c4"), skip="d") for a in (-.7, .7) for b in (-1.3, 1.3)]; fence_(h, S_(2.6, t0 - .75), S_(2.6, t0 + .75), y - .3, y + 2)
    # 서쪽 벽 아래 처마 등: 밑면 등불
    for s in np.arange(S0 + 4, S1 - 1, 5.2): [W.lamps.append([round(float(v), 2) for v in (S_(s, t)[0], YB_ - .15, S_(s, t)[1])]) for t in (-9.5, .5)]
def hall(h, hi):
    """승강장: 활꼴 지붕 아래 선로 옆 마루와 안벽(안 모습은 사진이 없어 어림 — 노란 선, 낮은 유리 울타리, 긴 걸상, 역 이름판만)"""
    W, G_, D = h.W, h.W.G, h.W.D; S0, S1, TM = GM.S0, GM.S1, GM.TM0; TI, SB, PF, CE = -2.2, GM.S0 + 2.7, 11.25, 15.6; IW = M("#dfe3e2", "plain"); F = fr_
    F((SB + S1) / 2, (TM + TI) / 2).box(G_, (SB - S1) / 2, (S1 - SB) / 2 - .05, PF - .3, PF, (TM - TI) / 2, (TI - TM) / 2, M("#b9b8b2", "stucco"), skip="d"); wallS(G_, SB, S1, TI, PF, CE, IW, -1); wallT(G_, TM, TI, SB, PF, CE, IW, 1); wallT(G_, TM, TI, S1 - .06, PF, CE, IW, -1); wallS(G_, S0, SB, TM + .05, hi, CE, IW, -1)
    F((SB + S1) / 2, (TM + TI) / 2).box(G_, (SB - S1) / 2, (S1 - SB) / 2, CE, CE + .1, (TM - TI) / 2, (TI - TM) / 2, M("#cfeaff", "plain"), skip="t"); [F(s, TM + 1.7).box(D, -.9, .9, CE - .06, CE - .01, -.12, .12, M("#f6f4ea", "plain"), skip="t") for s in np.arange(SB + 2, S1 - 1, 3.6)]; [W.lamps.append([round(float(v), 2) for v in (S_(s, TM + 1.2)[0], CE - .4, S_(s, TM + 1.2)[1])]) for s in np.arange(SB + 3, S1 - 1, 7.2)]
    f = F(0, -7.62)
    for a in np.arange(S0 + .5, S1 - 2.2, 3.35): f.box(D, a, a + 2.1, PF + .12, PF + 1.15, -.02, .02, PL("#a9ccd0"), skip=""); [f.box(D, u - .03, u + .03, PF, PF + 1.2, -.035, .035, PL("#8d9598"), skip="d") for u in (a, a + 2.1)]; f.box(D, a, a + 2.1, PF + 1.15, PF + 1.2, -.035, .035, PL("#8d9598"), skip="")
    y = PF; [fence_(h, S_(a, t0), S_(b, t1), y - .6, y + 2.2) for (a, t0), (b, t1) in (((S0, -7.7), (S1, -7.7)), ((S0 + .15, -7.8), (S0 + .15, TM)), ((S1 - .15, -7.8), (S1 - .15, TI)), ((S0, TM), (SB, TM)), ((SB, TM), (SB, TI)), ((SB, TI - .05), (S1, TI - .05)))]
    g = Fr(S_(0, TI), RD, -RE)
    for s in (-5., 4., 18.): g.box(D, s - 1.1, s + 1.1, PF + .42, PF + .5, .2, .6, M("#b98a5a", "hwood"), skip=""); [g.box(D, s + u - .04, s + u + .04, PF, PF + .42, .25, .55, PL("#7f878a"), skip="d") for u in (-.9, .9)]; fence_(h, g.uv(s - 1.1, .4), g.uv(s + 1.1, .4), PF - .2, PF + .6)
    g = Fr(S_(0, TI), -RD, -RE); g.box(D, -13.4, -8.6, PF + 1.75, PF + 2.65, .02, .07, PL("#2a5fa8"), skip="b"); W.sign(g, -11., PF + 2.3, .08, 2.4, .5, "박물관역", ("#2a5fa8", "#ffffff"), bare=True); W.sign(g, -11., PF + 1.93, .08, 1.9, .26, "Museum Stn.", ("#2a5fa8", "#ffffff"), bare=True)
    V_ = h.__dict__.setdefault("vendors", [])
    for s, t, k, c, pt, hr, sk, st, lo, ski in ((8.6, -4.6, .98, "#3f6fb5", "#3a3f4b", "#1f1c1a", "#f1c9a5", "short", 1, 0), (9.3, -4.4, .74, "#e9c46a", "#4a4e69", "#2a221d", "#f1c9a5", "bun", 1, 0), (15.2, -3.8, .96, "#81b29a", "#2e3440", "#3d2b20", "#e8b88f", "long", 1, 1), (-3.2, -4.2, 1.0, "#6d597a", "#264653", "#1f1c1a", "#d9a27a", "short", 1, 0)): x, z = S_(s, t); V_.append([0, x, PF, z, round(math.atan2(-RE[0], -RE[1]), 3), k, "0_0", c, pt, hr, sk, st, lo, ski, None, None, 1, None, None, None])
def wall_roof(m, prof, s0, s1, c):
    for (a, ya), (b, yb) in zip(prof, prof[1:]): p = [V(S_(s0, a)[0], ya, S_(s0, a)[1]), V(S_(s1, a)[0], ya, S_(s1, a)[1]), V(S_(s1, b)[0], yb, S_(s1, b)[1]), V(S_(s0, b)[0], yb, S_(s0, b)[1])]; m.quad(*(p if np.cross(p[1] - p[0], p[2] - p[0])[1] > 0 else p[::-1]), c)
def ringq(m, f, x, y, r0, r1, z, c, n=24):
    T_ = np.linspace(0, 6.2832, n + 1); e = 1e-3
    for a, b in zip(T_, T_[1:]): m.quad(f.p(x + max(r0, e) * math.cos(a), y + max(r0, e) * math.sin(a), z), f.p(x + r1 * math.cos(a), y + r1 * math.sin(a), z), f.p(x + r1 * math.cos(b), y + r1 * math.sin(b), z), f.p(x + max(r0, e) * math.cos(b), y + max(r0, e) * math.sin(b), z), c)
# ── 바다열차 길 ──
def rail(h):
    """연하늘 쇠 보(밑에 어두운 긴 구멍), 위의 레일 셋, 육지 쪽으로 내민 그물 발판과 난간, 크림빛 둥근 기둥"""
    W, G_, D = h.W, h.W.G, h.W.D; P = np.array(GM.RAILZ, float); T_ = np.gradient(P[:, [0, 2]], axis=0); T_ /= np.hypot(*T_.T)[:, None]; N = np.c_[T_[:, 1], -T_[:, 0]]; S = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, [0, 2]], axis=0).T))]      # N: 남쪽을 보고 왼쪽(동쪽)
    blu, blu2, und, slot, gry, gry2 = M("#86bedb", "plain"), M("#5f9fc4", "plain"), M("#8fb4c8", "plain"), PL("#2a221e"), PL("#9aa2a5"), PL("#717a7e"); pt = lambda i, l, y: V(P[i][0] + N[i][0] * l, P[i][1] + y, P[i][2] + N[i][1] * l)
    at = lambda s, l, y: V(*[np.interp(s, S, P[:, 0]) + np.interp(s, S, N[:, 0]) * l, np.interp(s, S, P[:, 1]) + y, np.interp(s, S, P[:, 2]) + np.interp(s, S, N[:, 1]) * l])
    Wb, yt, yb = .74, -.1, -1.95; RI = [(-.84, .16), (0., .32), (.84, .16)]
    sec = [(Wb, yb), (Wb, yt), (-Wb, yt), (-Wb, yb)]; cs = [blu, M("#9aa7ad", "plain"), blu, und]
    ins = lambda s: S_IN[0] < s < S_IN[1]; sm = S[int(np.argmin(np.hypot(P[:, 0] - S_(0, -9.6)[0], P[:, 2] - S_(0, -9.6)[1])))]; S_IN = (sm + GM.S0 - .4, sm + GM.S1 + .4)
    for i in range(len(P) - 1):
        for (a, c), b in zip(zip(sec, cs), sec[1:] + sec[:1]): q = [pt(i, *a), pt(i, *b), pt(i + 1, *b), pt(i + 1, *a)]; G_.quad(*q, c)
        for sg in (-1, 1): q = [pt(i, sg * Wb, yb), pt(i + 1, sg * Wb, yb), pt(i + 1, sg * (Wb + .14), yb), pt(i, sg * (Wb + .14), yb)]; [D.quad(*(q if k else q[::-1]), blu2) for k in (0, 1)]; q = [pt(i, sg * (Wb + .005), yt - .25), pt(i + 1, sg * (Wb + .005), yt - .25), pt(i + 1, sg * (Wb + .005), yt), pt(i, sg * (Wb + .005), yt)]; D.quad(*(q if sg < 0 else q[::-1]), blu2)
        for l, hh in RI: w_ = .09; A_ = [(l - w_, yt), (l - w_, hh), (l + w_, hh), (l + w_, yt)]; [D.quad(pt(i, *b), pt(i, *a), pt(i + 1, *a), pt(i + 1, *b), gry2) for a, b in zip(A_, A_[1:])]
    s = 1.2
    while s < S[-1] - 4.:                                                                                           # 밑면의 긴 구멍 · 보 옆 이음판
        q = [at(s, -.46, yb - .012), at(s + 3.3, -.46, yb - .012), at(s + 3.3, .46, yb - .012), at(s, .46, yb - .012)]; D.quad(*(q if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0 else q[::-1]), slot); s += 3.9
    for s in np.arange(6., S[-1] - 2, 11.7): [D.quad(*(q if k else q[::-1]), blu2) for sg in (-1, 1) for q in ([at(s - .4, sg * (Wb + .012), yb + .1), at(s + .4, sg * (Wb + .012), yb + .1), at(s + .4, sg * (Wb + .012), yt - .28), at(s - .4, sg * (Wb + .012), yt - .28)],) for k in (0, 1)]
    st = 2.; n = int(S[-1] / st); wy = -.42
    for k in range(n + 1):
        s = k * st
        if ins(s) : continue
        D.beam(at(s, Wb, -1.15), at(s, Wb + .55, -.62), .07, .2, gry2); D.beam(at(s, Wb + .55, -.62), at(s, 2.28, wy - .06), .07, .16, gry2); D.beam(at(s, 2.26, wy - .05), at(s, 2.26, wy + 1.15), .05, .05, gry)
        if k < n and not ins(s + st):
            for l0, l1 in ((.84, 1.5), (1.58, 2.2)): q = [at(s, l0, wy), at(s + st, l0, wy), at(s + st, l1, wy), at(s, l1, wy)]; [D.quad(*(q if j else q[::-1]), PL("#a5adb0" if (k + int(l0)) % 2 else "#9ba3a6")) for j in (0, 1)]
            for l, y in ((.84, wy), (1.54, wy), (2.24, wy), (2.26, wy + .38), (2.26, wy + .76), (2.26, wy + 1.15)): D.beam(at(s, l, y), at(s + st, l, y), .05, .05, gry2 if y == wy else gry)
    # 기둥
    cr, cp = M("#e9e2c4", "stucco"), M("#d9d6bd", "stucco"); W2 = h
    for x, z in GM.PIER:
        i = int(np.argmin(np.hypot(P[:, 0] - x, P[:, 2] - z))); j = min(len(P) - 2, max(1, i)); a, b = P[j - 1][[0, 2]], P[j + 1][[0, 2]]; t = (b - a) / math.dist(a, b); q = a + t * float((np.array((x, z)) - a) @ t); x, z = float(q[0]), float(q[1]); top = float(P[j][1]) + yb; near = h.inz(x, z); gr = float(h.gy(x, z)) if near else .0; gg = gr - .4 if near else -3.2; cone_(G_, x, z, gg, .6, .56, top - 1.25 - gg, cr, n=18); cone_(G_, x, z, top - 1.25, .57, 1.02, .8, cp, n=8); cone_(G_, x, z, top - .45, 1.05, 1.05, .28, cp, n=8); cone_(G_, x, z, top - .17, .5, .5, .2, M("#6f8a95", "plain"), n=8)
        if near: W.fences.append([round(x, 2), round(z, 2), .68, round(gr - .3, 2), round(gr + 4, 2)])
        if near and GM.st((x, z))[0] > 30: [D.quad(V(x + .668 * math.cos(a0), gr + .75 + .24 * k_ + .1 * m, z + .668 * math.sin(a0)), V(x + .668 * math.cos(a1), gr + .75 + .24 * k_ + .1 * (m + 1), z + .668 * math.sin(a1)), V(x + .668 * math.cos(a1), gr + .87 + .24 * k_ + .1 * (m + 1), z + .668 * math.sin(a1)), V(x + .668 * math.cos(a0), gr + .87 + .24 * k_ + .1 * m, z + .668 * math.sin(a0)), PL(("#e07a2a", "#26282a")[0])) for k_ in range(5) for m, (a0, a1) in enumerate(zip(np.linspace(6.2832, 0, 13)[:-1] , np.linspace(6.2832, 0, 13)[1:])) ]; cone_(D, x, z, gr + .6, .635, .635, 1.5, PL("#26282a"), n=18)
