"""구역 우현로35번길 동쪽: 우현로 어귀에서 신포청년몰 눈꽃마을 마당까지 — 답동성당 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진. 앞면·간판·바닥: 거리사진(2025년 7월) 여덟 곳의 네 방향.
간판은 실제 상호예요(전화번호·회사 표지·술집 이름은 빼고, 음식 사진과 만화 그림은 옮기지 않고 비슷한 빛깔 무늬만 그렸어요).
어림한 것: 건물 뒷면과 지붕 위 물건, 가게 안, 2층 위 창의 줄, 은행 주차장 안쪽, 마당의 오르막, 어귀의 두 집(8910·8925), 세워 둔 차."""
from dapdong_w35k import *
ZONE = [tuple(q) for q in G5.ZONE]; WH, YE = "#e6e5df", "#e2c21c"; GONE = []
RW = 1.75                                                                      # 노란 줄 사이의 절반
SV = lambda a, b, n=2.: np.r_[np.arange(a, b, -n), b]
def line(f, a, b, n=2.): return [(float(x), f(x)) for x in SV(a, b, n)]
YD = lambda x, z: float(np.interp(z, (70, 74, 80, 90.6), (-20.27, -20.3, -20.42, yc(x) + .02)))      # 마당: 북쪽으로 완만한 오르막
CTL = [(x, zc(x) + d, yc(x) - .006 * max(0, abs(d) - 1.8)) for x in np.arange(-290, -178, 5.) for d in (-3.6, -1.8, 0, 1.8, 3.6)] + [(x, z, YD(x, z)) for x in np.arange(-282, -250, 5.) for z in (70, 74, 78, 82, 86, 89.5)] + [(x, z, yc(-265) - .012 * (z - 97)) for x in (-271, -266, -261) for z in (101, 105, 110, 115, 120)] + [(x, 78, -20.35) for x in (-178, -186)] + [(-190, 95, -20.6), (-185, 95, -20.5)] + [(x, zN(x) - .5, yc(x)) for x in np.arange(-252, -186, 6.)]
def build():
    import dapdong_w35n as HN, dapdong_w35s as HS, dapdong_w35y as HY
    h = Hand("w35", ZONE, CTL, seed=1351, join="dapdong_w35"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw); a, b = -177.5, -287.5
    road = Pg(line(lambda x: zc(x) - RW, a, b) + line(lambda x: zc(x) + RW, a, b)[::-1]); gN = Pg(line(lambda x: zc(x) - RW - .3, a, b) + line(lambda x: zc(x) - RW, a, b)[::-1]); gS = Pg(line(lambda x: zc(x) + RW, a, -258.6) + line(lambda x: zc(x) + RW + .3, a, -258.6)[::-1])
    mouth = Pg([(-259.4, zc(-259.4) + RW - .1), (-260.4, 98.6), (-262.6, 100.2), (-262.3, 104), (-261.2, 122), (-270.5, 122), (-270.2, 110.6), (-270.9, 104.4), (-273.4, 101.9), (-274.2, 100.4), (-275.6, zc(-275.6) + RW + .02), (-275.6, zc(-275.6) + RW - .1)]); wS = Pg(line(lambda x: zc(x) + RW + .3, -275.7, b) + line(lambda x: zS(x) + 1.2, -274.4, b)[::-1] + [(-273.9, 101.6), (-274.6, 100.3)]).buffer(0); gS2 = Pg(line(lambda x: zc(x) + RW, -275.6, b) + line(lambda x: zc(x) + RW + .3, -275.6, b)[::-1])
    ramp = Pg([(-227.7, zS(-227.7) + 6), (-227.9, zS(-227.9) - .1), (-227.2, zc(-227.2) + RW), (-234.6, zc(-234.6) + RW), (-232.2, zS(-232.2) - .1), (-232.2, zS(-232.2) + 6)])
    yard = Pg([(-260.6, 69), (-259.0, 91.9), (-275.4, 93.9), (-276.6, 84), (-277.4, 69)]); lane = Pg([(-275.4, 93.9), (-276.6, 84), (-277.4, 69), (-282, 69), (-281, 75), (-278.0, 94.3), (-277.9, zc(-278) - RW - .3), (-275.0, zc(-275) - RW - .3)])
    A("sett", road, col="#b2b7bc", mat="slab", lift=.0); A("sett", gN, col="#d6b81f", mat="stucco", lift=.0); A("sett", gS, col="#d6b81f", mat="stucco", lift=.0); A("sett", mouth, col="#a3a8ad", mat="slab", lift=.0); A("sett", gS2, col="#d6b81f", mat="stucco", lift=.0); A("stone", wS, col="#b4b3ae", mat="slab", lift=.04); A("sett", ramp.difference(road), col="#5f6164", mat="asph", lift=.0)
    A("stone", lane, col="#a7abae", mat="slab", lift=.02); A("stone", yard, col="#c2bdb4", mat="slab", lift=.02)
    A("stone", Pg(line(lambda x: zN(x) - .8, a, b) + line(lambda x: zc(x) - RW - .3, a, b)[::-1]).buffer(0), col="#cdbfa6", mat="slab", lift=.05); A("stone", Pg(line(lambda x: zc(x) + RW + .3, a, -260.4) + [(-262.4, 100.4), (-262.3, 104)] + line(lambda x: zS(x) + 1.2, a, -259.8)[::-1]).buffer(0), col="#b4b3ae", mat="slab", lift=.05)
    A("conc", Z.difference(h.used), col="#a9a7a1", lift=-.02); h.crossing(-265, 104, 3.0) if False else None; marks(h); h.bake(); HN.houses(h); HS.houses(h); HY.houses(h); street(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.12, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, trim=False, **k); rg = np.random.default_rng(3)
    for s_, a, b in ((-1, -186, -285.2), (1, -186, -226.6), (1, -235, -257.6), (1, -275.9, -285.2)): LN(line(lambda x: zc(x) + s_ * (RW - .22), a, b), .1, YE); [P_(LineString([(x, zc(x) + s_ * (RW + .06)), (x, zc(x) + s_ * (RW + .25))]).buffer(.012), "#8a7a2a", lift=.006, trim=False) for x in np.arange(a, b, -.45)]
    [LN(q, .12, YE) for q in ([(-226.6, zc(-226.6) + 1.53), (-227.6, zc(-227.6) + 2.3), (-227.9, zS(-227.9) - .8)], [(-257.6, zc(-257.6) + 1.53), (-260.2, 98.2), (-262.1, 100.0), (-262.0, 106), (-261.2, 120)], [(-270.4, 120), (-270.7, 110)])]
    # 보도에 드문드문 섞인 짙은 판돌
    for x in np.arange(-187, -285, -1.05):
        for k in range(3):
            if rg.random() < .42: z = zc(x) - RW - .62 - .62 * k; z > zN(x) + .3 and P_(shapely.box(x - .48, z - .29, x + .48, z + .29), ("#8f9294", "#a49a88")[int(rg.random() < .3)], lift=.055, trim=False)
            if rg.random() < .42 and (x > -258 or x < -276.4): z = zc(x) + RW + .65 + .62 * k; z < zS(x) - .3 and P_(shapely.box(x - .48, z - .29, x + .48, z + .29), ("#7f8486", "#9a9a94")[int(rg.random() < .4)], lift=.055, trim=False)
    # 마당 바닥: 흰 줄눈의 조각돌, 물 얼룩, 물길
    L_ = [LineString([(x + .25 * math.sin(k * 2.1 + x), z) for k, z in enumerate(np.arange(81.5, 92.8, .5))]) for x in np.arange(-274.6, -261.0, .62)] + [LineString([(x, z + .12 * math.sin(k * 1.7 + z * 3)) for k, x in enumerate(np.arange(-275.2, -260.6, .5))]) for z in np.arange(81.6, 92.6, .5)]; Yd = Pg([(-260.7, 81.4), (-259.7, 91.6), (-275.2, 93.3), (-276.3, 84), (-276.4, 81.4)]); [P_(q.intersection(Yd).buffer(.014, cap_style=2), "#dedad2", lift=.024, trim=False) for q in L_]
    [P_(Point(x, z).buffer(r, 10), c, lift=.027, trim=False) for x, z, r, c in ((-266.4, 88.6, .7, "#b3ada2"), (-265.2, 87.2, .5, "#a9a398"), (-269.0, 90.2, .55, "#b9c0c0"), (-263.6, 89.6, .45, "#b9c4c6"))]; P_(LineString([(-275.7, 93.6), (-276.7, 84), (-277.3, 72)]).buffer(.1, cap_style=2), "#6f7478", lift=.026, trim=False)
    [(P_(Point(x, z).buffer(r), "#6a6562", lift=.056 if s_ else .012, trim=False), P_(Point(x, z).buffer(r - .07), "#8a8580", lift=.06 if s_ else .016, trim=False)) for x, z, r, s_ in ((-222.4, 92.3, .36, 1), (-206.4, 86.4, .33, 0), (-228.6, 90.7, .33, 0), (-248.8, 97.0, .34, 1), (-268.4, 97.6, .36, 0), (-240.8, 91.2, .33, 0), (-254.6, 93.8, .33, 0))]
    [P_(Pg([(x - .7, z - .5), (x + .7, z - .4), (x + .6, z + .5), (x - .8, z + .4)]).boundary.buffer(.03), "#6f6c68", lift=.056, trim=False) for x, z in ((-220.6, 92.1), (-203.6, 88.9), (-256.6, 91.6))]
    [ftext(h, (-229.0 + .1 * i, 92.6 + .9 * i), (1., .1), c, .7, .75, WH, lift=.016) for i, c in enumerate("입구")]; [P_(LineString([(-232.0 + .48 * k, 96.4), (-231.4 + .48 * k, 98.8)]).buffer(.13, cap_style=2), WH, lift=.012, trim=False) for k in range(8)]
    [ftext(h, (-246.6, 93.2 - .62 * i), (0, -1.), t, .55, .5, "#c9ccce", lift=.012) for i, t in ()]
def lamp35(h, x, plate=0, z=None, u=(.14, 1.), flag=True, box=(.1, .13)):
    """개항누리길 조명 기둥: 남색 밑동에 노란 활꼴 팔, 끝에 그림판. 포차거리 자주 깃발"""
    D, W = h.W.D, h.W; z = zc(x) + RW + .5 if z is None else z; g = h.gy(x, z); y_, nv = PL("#e2bd14"), PL("#1f4a9a"); u = np.array(u) / np.hypot(*u); cone_(h.W.G, x, z, g - .1, .11, .1, 1.65, M("#1f4a9a", "plain"), n=12); cone_(D, x, z, g + 1.55, .1, .085, 2.5, y_, n=12); P = [(0, 4.05), (.06, 4.4), (.24, 4.7), (.52, 4.9), (.9, 4.97), (1.75, 5.02)]
    [D.beam(V(x - u[0] * a, g + b, z - u[1] * a), V(x - u[0] * c, g + d, z - u[1] * c), .15, .15, y_) for (a, b), (c, d) in zip(P, P[1:])]; D.beam(V(x - u[0] * .85, g + 4.88, z - u[1] * .85), V(x - u[0] * 1.8, g + 4.92, z - u[1] * 1.8), .22, .05, PL("#e9e6d8")); f = Fr((x - u[0] * 1.35, z - u[1] * 1.35), -u, np.array([u[1], -u[0]]))
    for v in (f, Fr(f.o, -f.t, -f.n)):
        if plate == 1: [D.tri(v.p(-.42 + .07 * k, g + 5.1 + .26 * k, .02), v.p(.42 - .07 * k, g + 5.1 + .26 * k, .02), v.p(0, g + 5.52 + .26 * k, .02), PL(("#2f5f4a", "#37705a", "#2f5f4a")[k])) for k in range(3)]
        else: [disc(D, v, a, g + b, r, .02 + .001 * k, PL("#e3e8ec"), 14) for k, (a, b, r) in enumerate(((-.36, 5.24, .19), (.0, 5.36, .3), (.36, 5.24, .19)))]; v.box(D, -.42, .42, g + 5.06, g + 5.25, .0, .024, PL("#e3e8ec"), skip=""); v.box(D, -.06, .06, g + 5.18, g + 5.36, .026, .03, PL("#3f4a5a"), skip="b"); disc(D, v, 0, g + 5.42, .07, .03, PL("#c8483a"), 8)
    W.lamps.append([round(float(x - u[0] * 1.3), 2), round(float(g) + 4.8, 2), round(float(z - u[1] * 1.3), 2)]); [D.beam(V(x + box[0], g + b, z + box[1]), V(x + box[0], g + b + .62, z + box[1]), .24, .16, PL("#d3d6d6")) for b in (3.4, 2.65)]
    W.fences.append([round(float(x), 2), round(float(z), 2), .17, round(float(g) - .3, 2), round(float(g) + 3, 2)])
    if not flag: return g
    f2 = Fr((x - .42, z - .1), np.array([1., .12]) / np.hypot(1, .12)); f2 = f2 if f2.n[1] < 0 else Fr(f2.o, -f2.t, -f2.n)
    for v in (f2, Fr(f2.o, -f2.t, -f2.n)): v.box(D, -.3, .3, g + 1.75, g + 3.45, .0, .012, PL("#5a4aa0"), skip=""); [W.sign(v, 0, g + yy, .018, .5, hh, t, ("#5a4aa0", c), bare=True) for yy, hh, t, c in ((2.98, .24, "개항", "#efe46a"), (2.7, .24, "누리길", "#e9a0d0"), (2.42, .22, "포차거리", "#eceaf4"))]; [disc(D, v, a, g + b, .07, .016, PL(c), 8) for a, b, c in ((-.14, 2.05, "#c86a9a"), (.1, 1.98, "#e0a04a"), (.02, 3.26, "#e9e2f4"))]
    D.beam(V(x, g + 3.48, z), V(x - .75, g + 3.48, z - .1), .03, .03, PL("#8f979c")); return g
def street(h):
    W, G_, D = h.W, h.W.G, h.W.D; [lamp35(h, x, k) for x, k in ((-198.8, 0), (-213.8, 1), (-238.9, 0), (-258.4, 0), (-279.1, 1))]
    for a, b, n in (((-201.0, 5.6, 91.2), (-227.0, 5.9, 94.6), 17), ((-227.0, 5.9, 94.6), (-240.0, 6.0, 96.2), 9), ((-240.0, 6.0, 96.2), (-258.6, 5.6, 97.2), 13), ((-213.8, 5.0, 89.9), (-231.5, 6.4, 86.5), 12), ((-238.9, 5.0, 93.7), (-252.4, 6.6, 90.2), 9)):      # 알전구 줄
        a, b = np.array(a), np.array(b); g = float(h.gy(a[0], a[2] - 1.2)); P = [np.array((*(a + (b - a) * k / n),)) + (0, g - 1.1 * math.sin(math.pi * k / n) * .6, 0) for k in range(n + 1)]; [D.beam(V(*p), V(*q), .018, .018, PL("#26282a")) for p, q in zip(P, P[1:])]; [(cone_(D, p[0], p[2], p[1] - .12, .03, .03, .12, PL("#26282a"), n=6), cone_(D, p[0], p[2], p[1] - .26, .03, .065, .1, PL("#efe9d2"), n=7), cone_(D, p[0], p[2], p[1] - .16, .065, .03, .06, PL("#efe9d2"), n=7)) for p in P[1:-1]]
    for x in (-233.6, -240.8, -245.6, -250.2, -254.8): z = zc(x) + RW + .75; g = h.gy(x, z); cone_(D, x, z, g, .055, .055, .95, PL("#26282a"), n=9); cone_(D, x, z, g + .8, .058, .058, .06, PL("#cfd2d2"), n=9); W.fences.append([x, round(z, 2), .12, round(g - .2, 2), round(g + 1, 2)])
    for x, z in ((-262.0, 100.9), (-262.6, 103.0)): g = h.gy(x, z); cone_(D, x, z, g, .055, .055, .95, PL("#26282a"), n=9); W.fences.append([x, z, .12, round(g - .2, 2), round(g + 1, 2)])
    # 담 앞의 의자 줄, 오토바이, 회색 함
    for i, x in enumerate((-240.9, -241.7, -242.5, -243.2, -243.9, -244.6)): z = zS(x) - .75; stool(h, x, z, ("#3a2a26", "#dba0a8", "#c8283a", "#c8283a", "#c8283a", "#c8283a")[i], stack=(1, 1, 1, 2, 4, 5)[i], yaw=math.pi + .1)
    boxu(h, -259.9, 99.0, .5, .4, 1.5, (1, .1), "#5f6468")
    for x, z in ((-246.6, 96.7), (-253.4, 97.6)):
        g = h.gy(x, z); f = Fr((x, z), np.array([1., .14]) / np.hypot(1, .14)); bk = PL("#1f2124"); [[D.beam(f.p(s_ * .62 + .28 * math.cos(t), g + .29 + .28 * math.sin(t), 0), f.p(s_ * .62 + .28 * math.cos(t + .6283), g + .29 + .28 * math.sin(t + .6283), 0), .1, .11, bk) for t in np.arange(0, 6.28, .6283)] for s_ in (-1, 1)]; D.beam(f.p(-.6, g + .45, 0), f.p(.45, g + .5, 0), .26, .3, PL("#2c2e32")); D.beam(f.p(-.75, g + .78, 0), f.p(.1, g + .76, 0), .26, .12, bk); D.beam(f.p(.62, g + .3, 0), f.p(.42, g + 1.05, 0), .1, .08, PL("#3a3d42")); D.beam(f.p(.42, g + 1.02, -.33), f.p(.42, g + 1.02, .33), .04, .04, bk); f.box(D, -.98, -.6, g + .85, g + 1.18, -.2, .2, PL("#26282a"), skip=""); W.fences.append([x, z, .6, round(g - .2, 2), round(g + 1.1, 2)])
    pot_(h, -260.6, 91.6, r=.2, c="#6a6e70", s=.35)
    for x, z in ((-222.0, 84.9), (-258.9, 94.2)): pass
    for x, z, d, k, c in ((-206.4, 84.75, 1, "sedan", "#eceef0"), (-191.8, 83.0, 1, "suv", "#26282b"), (-196.4, 88.05, -1, "suv", "#1f2124"), (-187.4, 87.1, -1, "suv", "#e3e6e8"), (-210.6, 90.2, -1, "suv", "#1b1d20"), (-219.3, 91.6, -1, "suv", "#c3c6c9"), (-223.4, 86.95, 1, "sedan", "#eceef0"), (-229.6, 88.0, 1, "sedan", "#c9ccd0")): park(h, x, z, d, -.13 * d if False else (-.13 * d), k, c)
    h.car(-268.9, 106.6, math.pi * .5, "sedan", "#eceef0"); h.car(-263.6, 113.6, math.pi * .5, "suv", "#7a1f2c")
    [W.lines.append([x, z, round(math.atan2(-(-.0), -1.) if False else math.atan2(-.14, -1.), 3), L_]) for x, z, L_ in ((-190.0, 85.2, 24.0), (-226.0, 90.0, 26.0))]; W.lines.append([-264.6, 86.8, 0.4, 9.0])
    # 좁은 틈 막기
    fence_(h, (-259.0, 73.0), (-260.9, 74.8), -21, -17.5); fence_(h, (-281.4, 73.7), (-280.6, 75.4), -21, -17.5)
    [fence_(h, a, b, -21.4, -17.8) for a, b in (((-202.2, 82.2), (-201.7, 82.35)), ((-208.7, 83.0), (-209.3, 83.0)), ((-242.7, 88.2), (-243.5, 88.4)), ((-252.4, 90.0), (-253.5, 90.4)), ((-205.95, 91.4), (-206.1, 91.4)), ((-215.6, 92.9), (-216.4, 93.1)))]
