"""구역 우현로35번길 서쪽: 별미여의 옆 흰 가게에서 제물량로166번길 네거리(둥근 무늬 바닥)까지 — 답동성당 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진. 앞면·간판·바닥: 거리사진(2025년 7월) 일곱 곳의 네 방향, 네거리 남쪽 2023년 7월 한 곳.
간판은 실제 상호예요(전화번호·회사 표지·술집 이름은 빼고, 음식 사진과 만화 그림은 옮기지 않고 비슷한 빛깔 무늬만 그렸어요).
어림한 것: 건물 뒷면과 지붕 위 물건, 가게 안, 3층 위 창의 줄, 네거리 무늬의 바퀴 자리에 가려 흐린 가운데, 세워 둔 차."""
from dapdong_w35k import *
from baedari_x1 import arrow
import dapdong_w35 as E5
ZONE = [tuple(q) for q in G5.ZONEB]; WH, YE = "#e6e5df", "#e2c21c"; GONE = []; RW = 1.75; line = E5.line
C0 = np.array((-341.2, 96.5)); AX = np.array((-12.1, -5.6)) / math.hypot(12.1, 5.6)          # 둥근 무늬의 가운데, 35번길이 서쪽으로 이어지는 방향
NX = np.array((-AX[1], AX[0])); W0 = np.array((-344.8, 92.6))                                     # NX: 북동쪽. W0: 서쪽 길 노란 줄 시작점의 가운데
yb = lambda x, z: yc(max(x, -352)) - .045 * max(0., -343 - x) - .03 * max(0., 92 - z) - .035 * max(0., z - 101)      # 네거리에서 서·북·남으로 조금씩 내려가요
CTL = [(x, zc(x) + d, yc(x) - .006 * max(0, abs(d) - 1.8)) for x in np.arange(-335, -285, 5.) for d in (-3.6, -1.8, 0, 1.8, 3.6)] + [(C0[0] + r * math.cos(a), C0[1] + r * math.sin(a), yb(C0[0] + r * math.cos(a), C0[1] + r * math.sin(a))) for r in (0, 3., 6., 9.) for a in np.arange(0, 6.28, .785)] + [(-333.6, 85, yb(-333, 85)), (-336.6, 85, yb(-336, 85)), (-352.4, 88.2, yb(-352, 88))]
ring = lambda r0, r1, a0=0., a1=360., n=96: Pg([tuple(C0 + r1 * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))) for a in np.linspace(a0, a1, n)] + [tuple(C0 + r0 * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))) for a in np.linspace(a1, a0, n)]).buffer(0)
pt = lambda r, a: tuple(C0 + r * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)))))
R1, R2, R3, R4, R5_, R6, R7, R8 = 1.28, 1.8, 2.45, 3.4, 4.62, 4.84, 5.95, 6.17
def build():
    import dapdong_w35bn as HN, dapdong_w35bs as HS
    h = Hand("w35b", ZONE, CTL, seed=1353, join="dapdong_w35b"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw); a, b = -284.9, -335.4; disc_ = Point(*C0).buffer(R8, 48)
    # 네거리 둥근 무늬. 북서쪽 넷에 하나는 아스팔트로 때운 자국
    pat = Pg([pt(R5_, 296), pt(R5_, 303), pt(R5_, 312), pt(R5_, 325), pt(R5_, 340), pt(R5_, 354), pt(R5_, 3), pt(R4, 6), pt(R3 + .15, 10), pt(R1 + .1, 20), pt(R1 + .1, 330), pt(R1 + .1, 300), pt(R3, 293), pt(R4, 288)]).buffer(0)
    A("sett", pat, col="#6a6c6e", mat="asph", lift=.0); A("sett", Point(*C0).buffer(R1, 24), col="#94845a", mat="stucco", lift=.0); A("sett", ring(R1, R2), col="#ab9893", mat="stucco", lift=.0)
    for k in range(24): A("sett", ring(R2, R3, 15 * k, 15 * k + 15, 5), col=("#5f686d", "#a9b1b2")[k % 2], mat="stucco", lift=.0)
    A("sett", ring(R3, R4), col="#8b9599", mat="slab", lift=.0)
    for k in range(12): t = 17 + 30 * k; A("sett", Pg([pt(R4 * .985, t), pt(R4 * .985, t + 15), pt(R4 * .985, t + 30), pt(R5_ * 1.01, t + 15)]).buffer(0), col=("#ab938b", "#a68e86", "#b0988f")[k % 3], mat="stucco", lift=.0)
    A("sett", ring(R4 * .95, R5_), col="#c3c5bf", mat="stucco", lift=.0); [A("sett", ring(p, q), col="#6b7378", mat="stucco", lift=.0) for p, q in ((R5_, R6), (R7, R8))]; A("sett", ring(R6, R7), col="#a9b0b1", mat="slab", lift=.0)
    road = Pg(line(lambda x: zc(x) - RW, a, b) + line(lambda x: zc(x) + RW, a, b)[::-1]); gN = Pg(line(lambda x: zc(x) - RW - .3, a, b) + line(lambda x: zc(x) - RW, a, b)[::-1]); gS = Pg(line(lambda x: zc(x) + RW, a, b) + line(lambda x: zc(x) + RW + .3, a, b)[::-1])
    T = lambda s, d: tuple(W0 + AX * s + NX * d); rw2 = Pg([T(-.2, -RW), T(12, -RW), T(12, RW), T(-.2, RW)]); bw = Pg([T(-2.6, RW), T(12, RW), T(12, 6), T(-2.6, 6)])
    A("sett", road.difference(disc_), col="#aeb4b7", mat="slab", lift=.0); A("sett", gN.difference(disc_), col="#d6b81f", mat="stucco", lift=.0); A("sett", gS.difference(disc_), col="#d6b81f", mat="stucco", lift=.0); A("sett", rw2.difference(disc_), col="#aeb4b7", mat="slab", lift=.0)
    A("stone", Pg(line(lambda x: zN(x) - .8, a, -335.0) + [(-336.4, 93.6), (-336.4, zc(-336) - RW - .3)] + line(lambda x: zc(x) - RW - .3, a, b)[::-1]).buffer(0).difference(disc_), col="#cfc2aa", mat="slab", lift=.03); A("stone", bw.difference(disc_), col="#cfc2aa", mat="slab", lift=.02)
    A("stone", Pg(line(lambda x: zc(x) + RW + .3, a, b) + [(-336.4, 104)] + line(lambda x: zS(x) + 1.4, a, -335.6)[::-1]).buffer(0).difference(disc_), col="#b1b1ac", mat="slab", lift=.03)
    A("sett", Z.difference(h.used), col="#a3a9ac", mat="slab", lift=.0); marks(h, T); h.bake(); HN.houses(h); HS.houses(h); street(h); return h
def marks(h, T):
    P_ = h.paint; LN = lambda q, wd=.12, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, trim=False, **k); rg = np.random.default_rng(5)
    for s_ in (-1, 1): LN(line(lambda x: zc(x) + s_ * (RW - .22), -285, -335.1), .1, YE); [P_(LineString([(x, zc(x) + s_ * (RW + .06)), (x, zc(x) + s_ * (RW + .25))]).buffer(.012), "#8a7a2a", lift=.006, trim=False) for x in np.arange(-285.2, -335, -.45)]; LN([T(.9, s_ * (RW - .1)), T(8.6, s_ * (RW - .1))], .13, YE); LN([T(.9, s_ * (RW - .34)), T(8.6, s_ * (RW - .34))], .1, YE)
    # 보도에 섞인 짙은 판돌
    for x in np.arange(-285.6, -334.6, -1.05):
        for k in range(4):
            if rg.random() < .3: z = zc(x) - RW - .62 - .62 * k; z > zN(x) + .35 and P_(shapely.box(x - .48, z - .29, x + .48, z + .29), ("#a8a08e", "#b8a488", "#9a9a94")[int(rg.random() * 3)], lift=.036, trim=False)
            if rg.random() < .4: z = zc(x) + RW + .65 + .62 * k; z < zS(x) - .3 and P_(shapely.box(x - .48, z - .29, x + .48, z + .29), ("#7d8284", "#94948e", "#c3bdae")[int(rg.random() * 3)], lift=.036, trim=False)
    # 둥근 무늬의 줄눈
    J = "#7f878a"; [P_(LineString([pt(R3, 7.5 + 30 * k), pt(R4, 7.5 + 30 * k)]).buffer(.012), J, lift=.006, trim=False) for k in range(12) if not 285 < (7.5 + 30 * k) % 360 or (7.5 + 30 * k) % 360 > 358]; [P_(LineString([pt(R6, 2 + 15 * k), pt(R7, 2 + 15 * k)]).buffer(.014), J, lift=.006, trim=False) for k in range(24)]; [P_(LineString([pt((R6 + R7) / 2 + (.12 if k % 2 else -.12), 2 + 15 * k), pt((R6 + R7) / 2 + (.12 if k % 2 else -.12), 17 + 15 * k)]).buffer(.012), J, lift=.006, trim=False) for k in range(24)]
    c = lambda r, a: Point(*pt(r, a)); [P_(ring(r - .02, r + .02), "#7a6638", lift=.006, trim=False) for r in (.35, .75, 1.1, 1.24)]; [P_(LineString([pt(.78, 22.5 * k), pt(1.07, 22.5 * k + 8)]).buffer(.03), "#7a6638", lift=.006, trim=False) for k in range(16)]; [P_(LineString([pt(.05, 45 * k), pt(.7, 45 * k)]).buffer(.05), "#8a7444", lift=.007, trim=False) for k in range(8)]
    for x, z, r, col in ((-341.2 - 2.7, 96.5 - 3.1, .36, "#5f7f98"), (*pt(3.0, 318), .3, "#8a7a4a"), (*pt(3.1, 60), .32, "#8a9294"), (*pt(5.6, 52), .36, "#9a988c"), (-330.6, 101.0, .33, "#8a8f90"), (-318.2, 98.9, .36, "#6a6e70"), (-303.8, 97.8, .34, "#6a6e70"), (-292.0, 99.2, .34, "#6a6e70"), (-336.2, 88.6, .34, "#6a6e70")): P_(Point(x, z).buffer(r), "#4f5356", lift=.04 if z > 100.9 else .012, trim=False); P_(Point(x, z).buffer(r - .06), col, lift=.044 if z > 100.9 else .016, trim=False)
    # 흰 글씨 '일방통행'과 화살표
    [ftext(h, (-333.9 + 1.05 * j, zc(-333.5) - .55 + 1.1 * i), (1., .0), ch, .85, .8, WH, lift=.014) for j, row in enumerate(("일방", "통행")) for i, ch in enumerate(row)]; arrow(h, (-330.6, zc(-330)), np.array((1., .02)), 2.6, WH); arrow(h, (-337.9, 88.9), np.array((.43, -.9)), 2.4, WH)
def bike(h, x, z, yaw, c="#2a2c2e"):
    """자전거"""
    D = h.W.D; g = h.gy(x, z); f = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); bk = PL("#1f2124"); T = np.linspace(0, 2 * math.pi, 15)
    for s_ in (-.52, .52): [D.beam(f.p(s_ + .32 * math.cos(a), g + .33 + .32 * math.sin(a), 0), f.p(s_ + .32 * math.cos(b), g + .33 + .32 * math.sin(b), 0), .035, .035, bk) for a, b in zip(T, T[1:])]; [D.beam(f.p(s_ - .3 * math.cos(a), g + .33 - .3 * math.sin(a), 0), f.p(s_ + .3 * math.cos(a), g + .33 + .3 * math.sin(a), 0), .008, .008, PL("#9a9da0")) for a in (0, .8, 1.6, 2.4)]
    [D.beam(f.p(a, g + b, 0), f.p(c_, g + d, 0), .035, .035, PL(c)) for a, b, c_, d in ((-.52, .33, -.1, .3), (-.1, .3, -.22, .82), (-.1, .3, .38, .78), (-.2, .74, .38, .8), (-.52, .33, -.2, .74), (.52, .33, .36, .98))]; f.box(D, -.34, -.1, g + .84, g + .9, -.07, .07, bk, skip=""); D.beam(f.p(.34, g + 1.0, -.27), f.p(.34, g + 1.0, .27), .03, .03, bk); h.W.fences.append([x, z, .35, round(g - .2, 2), round(g + 1, 2)])
def street(h):
    W, G_, D = h.W, h.W.G, h.W.D; from dapdong_w35 import lamp35
    lamp35(h, -299.1, 0); g = lamp35(h, -315.5, 0); lamp35(h, -335.1, 1, z=100.75, flag=False, box=(.17, -.02)); g2 = lamp35(h, -348.2, 0, z=93.3, u=tuple(-NX), flag=False, box=tuple(AX * .17))
    a, b = np.array((-348.2, 93.3)), np.array((-348.2, 93.3)) + NX * 2.1; D.beam(V(a[0], g2 + 3.6, a[1]), V(b[0], g2 + 3.6, b[1]), .06, .06, PL("#d98a1c")); cone_(D, *b, g2 + 3.25, .1, .1, .16, PL("#e3e5e6"), n=10); cone_(D, *b, g2 + 3.12, .05, .1, .13, PL("#26282a"), n=10); D.beam(V(*(lambda c: (c[0], g2 + 3.68, c[1]))(a + NX * 1.8)), V(*(lambda c: (c[0], g2 + 3.68, c[1]))(a + NX * 2.05)), .16, .16, PL("#d98a1c"))
    f = Fr(tuple(a + NX * 1.0), NX); [u.box(D, -.4, .4, g2 + 3.3, g2 + 3.54, .0, .02, PL("#b5b23a"), skip="") for u in (f, Fr(f.o, -f.t, -f.n))]
    x, z = -315.5, zc(-315.5) + RW + .5; f = Fr((x - .14, z - .02), np.array([.05, 1.]), np.array([-1., .05])); disc(D, f, 0, g + 2.75, .3, .0, PL("#c8252c"), 20); disc(D, f, 0, g + 2.75, .23, .008, PL("#eef0f0"), 20); W.sign(f, 0, g + 2.75, .014, .28, .26, "30", ("#eef0f0", "#1f2124"), bare=True)
    # 네거리 남동쪽 기둥의 노란 '차 없는 거리' 판
    for x, z, n in ((-335.1, 100.75, (-.86, .5)),):
        n = np.array(n) / np.hypot(*n); f = Fr((x + n[0] * .13, z + n[1] * .13), np.array([-n[1], n[0]]), n); f = f if f.t[0] * n[1] - f.t[1] * n[0] > 0 else Fr(f.o, -f.t, n); g = h.gy(x, z); f.box(D, -.42, .42, g + 2.5, g + 3.6, .0, .02, PL("#ecd21c"), skip=""); [W.sign(f, 0, g + y_, .026, w, hh, t, ("#ecd21c", "#26282a"), bare=True) for y_, w, hh, t in ((3.47, .7, .15, "여기부터 117m"), (3.29, .66, .17, "차 없는 거리"), (3.1, .7, .16, "11:00~23:00"))]; [D.tri(f.p(0, g + 2.8, .026), f.p(.3 * math.cos(a), g + 2.8 + .16 * math.sin(a), .026), f.p(.3 * math.cos(a + .35), g + 2.8 + .16 * math.sin(a + .35), .026), PL("#c8252c")) for a in np.arange(0, 6.28, .35)]; f.box(D, -.17, .17, g + 2.77, g + 2.83, .03, .035, PL("#f0e6e2"), skip="b")
    # 알전구 줄: 남쪽 집 앞을 따라
    for P0, P1, n in (((-335.1, 5.1, 100.6), (-326.6, 4.6, 101.9), 8), ((-326.6, 4.6, 101.9), (-313.0, 4.7, 102.1), 12), ((-313.0, 4.7, 102.1), (-299.1, 5.0, 100.9), 12), ((-299.1, 5.0, 100.9), (-289.0, 4.9, 102.6), 9), ((-335.1, 5.2, 100.5), (-315.5, 5.3, 100.7), 16), ((-299.1, 5.2, 100.6), (-279.1, 5.2, 99.8), 16)):
        a, b = np.array(P0), np.array(P1); g = float(yc((a[0] + b[0]) / 2)); P = [a + (b - a) * k / n + (0, g - .55 * math.sin(math.pi * k / n), 0) for k in range(n + 1)]; [D.beam(V(*p), V(*q), .018, .018, PL("#26282a")) for p, q in zip(P, P[1:])]; [(cone_(D, p[0], p[2], p[1] - .12, .03, .03, .12, PL("#26282a"), n=6), cone_(D, p[0], p[2], p[1] - .26, .03, .065, .1, PL("#efe9d2"), n=7), cone_(D, p[0], p[2], p[1] - .16, .065, .03, .06, PL("#efe9d2"), n=7)) for p in P[1:-1]]
    # 네거리 북동쪽의 세움 간판 둘, 주황 주차금지
    for x, z, bg, fg, t, dots in ((-336.2, 94.3, "#d3c08a", "#5a3a20", "인절미 팥빙수", ("#e6dcc0", "#c98a4a", "#8a5a34", "#e9d9a8")), (-335.4, 94.65, "#3a2a26", "#e9dcc0", "한방쌍화차", ("#4a6a7a", "#8a3a2a", "#c9a24a", "#5a3a2a"))):
        f = Fr((x, z), np.array([.94, .34])); f = f if f.n[1] > 0 else Fr(f.o, -f.t, -f.n); g = h.gy(x, z); f.box(D, -.34, .34, g, g + .12, -.28, .28, PL("#1f2124"), skip="")
        for v in (f, Fr(f.o, -f.t, -f.n)): v.box(D, -.33, .33, g + .12, g + 1.75, .0, .02, PL(bg), skip=""); W.sign(v, 0, g + 1.42, .026, .54, .3, t, (bg, fg), bare=True); [disc(D, v, (-.13, .13, -.1, .12)[k], g + (.95, .9, .55, .5)[k], .15, .024 + .001 * k, PL(dots[k]), 14) for k in range(4)]
        W.fences.append([x, z, .36, round(g - .2, 2), round(g + 1.8, 2)])
    nopark(h, -335.75, 92.0, .5, c="#e8682a")
    for x, z, y_, c in ((-287.6, 100.95, .3, "#d8432e"), (-297.6, 101.0, .2, "#d8432e"), (-304.2, 100.6, .1, "#d8432e"), (-305.6, 100.4, .0, "#d8432e"), (-331.5, 101.0, .1, "#d8432e")): nopark(h, x, z, y_, c=c)
    x, z = -306.4, 96.35; g = h.gy(x, z); cone_(G_, x, z, g - .05, .27, .2, .5, M("#a59a80", "stone"), n=14); cone_(D, x, z, g + .45, .2, .19, .06, PL("#b5aa90"), n=14); W.fences.append([x, z, .28, round(g - .2, 2), round(g + .9, 2)])
    for i, c in enumerate(("#c8283a", "#c8283a")): stool(h, -325.35 - .62 * i, 101.75, c, stack=5, yaw=math.pi)
    cone(h, -325.7, 101.15); bike(h, -326.5, 101.55, .15)
    for k in range(3): boxu(h, -327.2, 101.85, .5, .36, .3, (1, 0), "#2f5a44", legs=.31 * k, block=k == 0)
    x, z = -309.1, 101.6; f = Fr((x, z), np.array([1., .05])); g = h.gy(x, z); [(v.box(D, -.3, .3, g + .02, g + 1.0, .1, .13, PL("#c9a24a"), skip=""), W.sign(v, 0, g + .8, .14, .46, .16, "주차금지", ("#c9a24a", "#2a2624"), bare=True)) for v in (f, Fr(f.o, -f.t, -f.n))]; W.fences.append([x, z, .32, round(g - .2, 2), round(g + 1, 2)])
    h.car(-327.6, 95.35, math.pi, "suv", "#17181b"); h.car(-295.3, 101.05 if False else 100.95, 0., "suv", "#26282c"); h.car(-335.3, 84.6 if False else 86.2, 1.12, "sedan", "#b9bec2") if False else None
    [W.lines.append([x, z, a, L_]) for x, z, a, L_ in ((-310.0, 98.4, 0.0, 40.0), (-343.5, 95.6, 2.7, 9.0))]
