"""구역 제물량로166번길 남쪽 토막: 35번길 네거리에서 제물량로 앞 둥근 무늬 마당까지 — 답동성당 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진. 앞면·간판·바닥: 거리사진 2023년 7월(길 가운데)과 2025년 7월(마당) 두 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지·편의점 상표는 빼고, 음식 사진과 그림은 비슷한 빛깔 무늬로만).
어림한 것: 건물 뒷면과 지붕, 가게 안, 3층 위 창, 편의점 남쪽 면, 화단의 돌과 나무 자리, 세워 둔 차."""
from dapdong_w35k import *
from baedari_x1 import arrow
from paeru_china10 import boulder
import dapdong_w16_geo as G6, dapdong_w35b as B5
ZONE = [tuple(q) for q in G6.ZONES]; WH = "#e6e5df"; GONE = []
E0 = np.array((-341.0, 105.8)); V_ = np.array((-7.1, 12.9)) / math.hypot(7.1, 12.9); N_ = np.array((-V_[1], V_[0]))      # E0: 동쪽 집줄의 북쪽 끝, V_: 남쪽으로, N_: 서쪽으로
X = lambda s, d: tuple(E0 + V_ * s + N_ * d); C1 = np.array((-361.3, 128.7)); NW = np.array((-math.sin(math.radians(42.4)), -math.cos(math.radians(42.4)))); NL = np.array((NW[1], -NW[0]))      # NW: 북서 갈래 방향
def YY(x, z):
    a = float(np.interp(z, (104, 107, 112, 118, 124, 130, 140), (-21.42, -21.55, -21.66, -21.82, -21.95, -22.02, -22.0))); return a - .022 * max(0., -356 - x) + .012 * max(0., x + 350)
CTL = [(x, z, YY(x, z)) for x in np.arange(-374, -340, 4.) for z in np.arange(106, 141, 4.)]
ring = lambda r0, r1, a0=0., a1=360., n=96: Pg([tuple(C1 + r1 * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))) for a in np.linspace(a0, a1, n)] + [tuple(C1 + r0 * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))) for a in np.linspace(a1, a0, n)]).buffer(0)
pt = lambda r, a: tuple(C1 + r * np.array((math.sin(math.radians(a)), -math.cos(math.radians(a)))))
BED = [(-363.7, 140.0), (-363.7, 136.8), (-364.6, 133.9), (-365.7, 132.4), (-366.2, 131.0), (-366.9, 130.1), (-368.2, 129.1), (-370.6, 126.6), (-373.6, 127.6), (-374.6, 133.0), (-372.4, 140.1)]
def build():
    import dapdong_w16t as HT
    from dapdong_w35b import R1, R2, R3, R4, R5_, R6, R7, R8
    h = Hand("w16s", ZONE, CTL, seed=1367, join="dapdong_w16s"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw); bed = Pg(BED).buffer(0); walk = Pg([(-343, 132), (-353.8, 133.2), (-356.6, 133.6), (-363.6, 136.9), (-363.6, 140.2), (-343, 140.2)]).buffer(0)
    A("scrub", bed, col="#7a7a48", lift=.1); A("sett", Point(*C1).buffer(R1, 24), col="#8f959a", mat="slab", lift=.0); A("sett", ring(R1, R2), col="#b79c94", mat="stucco", lift=.0)
    for k in range(24): A("sett", ring(R2, R3, 15 * k, 15 * k + 15, 5), col=("#5f686d", "#b5bab9")[k % 2], mat="stucco", lift=.0)
    A("sett", ring(R3, R4), col="#8b9599", mat="slab", lift=.0)
    for k in range(12): t = 11 + 30 * k; A("sett", Pg([pt(R4 * .985, t), pt(R4 * .985, t + 15), pt(R4 * .985, t + 30), pt(R5_ * 1.01, t + 15)]).buffer(0), col=("#b59a90", "#b0948a", "#bba196")[k % 3], mat="stucco", lift=.0)
    A("sett", ring(R4 * .95, R5_), col="#c9c8c0", mat="stucco", lift=.0); A("sett", ring(R5_, R6), col="#5f676c", mat="stucco", lift=.0); A("sett", ring(R6, R7).difference(walk), col="#a9b0b1", mat="slab", lift=.0); A("sett", ring(R7, R8).difference(walk), col="#6b7378", mat="stucco", lift=.0)
    T = lambda s, d: tuple(np.array((-368.0, 123.4)) + NW * s + NL * d); A("sett", Pg([T(-1, -1.75), T(9, -1.75), T(9, 1.75), T(-1, 1.75)]), col="#aeb4b7", mat="slab", lift=.0)
    A("stone", walk, col="#b9b9b2", mat="slab", lift=.0); A("stone", Pg([X(-2, -1), X(19, -1), X(19, 3.0), X(-2, 3.0)]).difference(walk), col="#cdbba2", mat="slab", lift=.02); A("sett", Pg([X(-2, 3.0), X(16.5, 3.0), X(16.5, 7.6), X(-2, 7.6)]), col="#97a0a5", mat="slab", lift=.0); A("stone", Pg([X(-2, 7.6), X(17, 7.6), X(17, 12), X(-2, 12)]), col="#b5b0a6", mat="slab", lift=.02)
    A("sett", Z.difference(h.used), col="#a5abad", mat="slab", lift=.0); marks(h, T, walk); h.bake(); HT.houses(h, YY); street(h, T); return h
def marks(h, T, walk):
    from dapdong_w35b import R3, R4, R6, R7
    P_ = h.paint; J = "#6f777b"; LN = lambda q, wd=.12, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, trim=False, **k)
    [LN([X(s, 3.0), X(s, 7.6)], .035, J, lift=.005) for s in np.arange(-.4, 16, .95)]; [LN([X(-.4 + .95 * k, 3.0 + b), X(-.4 + .95 * (k + 1), 3.0 + b)], .03, J, lift=.005) for k in range(17) for b in np.arange(.5 + .45 * (k % 2), 4.5, .98)]; [LN([X(-1, d), X(16.4, d)], .06, "#8a8478", lift=.022) for d in (3.0, 7.6)]
    [LN([pt(R3, 7.5 + 30 * k), pt(R4, 7.5 + 30 * k)], .024, J, lift=.006) for k in range(12)]; [LN([pt(R6, 11 + 15 * k), pt(R7, 11 + 15 * k)], .028, J, lift=.006) for k in range(24)]
    for s_ in (-1, 1): LN([T(.6, s_ * 1.6), T(8.5, s_ * 1.6)], .13, "#e2c21c"); LN([T(.6, s_ * 1.36), T(8.5, s_ * 1.36)], .08, "#e2c21c")
    LN([(-362.1, 136.4), (-362.6, 131.6)], .13, "#d9c04a"); LN([(-343.2, 137.0), (-363.2, 137.0)], .3, "#d9b98f", lift=.006); LN([(-343.2, 138.6), (-363.2, 138.6)], .3, "#d9c04a", lift=.006); LN([(-343.0, 139.95), (-363.6, 139.95)], .16, "#b9bab6", lift=.03)
    # 갈림 화살표(왼쪽으로)
    P0 = X(1.6, 4.4); arrow(h, X(1.4, 5.5), N_ * .8 - V_ * .2, 1.5, WH); LN([X(3.4, 4.4), X(2.1, 4.4), X(1.55, 5.0)], .2, WH)
    for x, z, r, c in ((*X(4.4, 3.6), .33, "#83888a"), (*X(9.0, 5.6), .34, "#83888a"), (-352.0, 135.0, .36, "#8a8f8f"), (-358.6, 136.2, .34, "#8a8f8f"), (*pt(2.9, 200), .3, "#8a8f8f")): P_(Point(x, z).buffer(r), "#5a5f61", lift=.024, trim=False); P_(Point(x, z).buffer(r - .06), c, lift=.028, trim=False)
def post_(h, x, z):
    """붉고 흰 말뚝"""
    D = h.W.D; g = h.gy(x, z); cone_(D, x, z, g, .12, .1, .05, PL("#b8362a"), n=10); [cone_(D, x, z, g + .05 + .16 * k, .045, .045, .16, PL("#d8402c" if k % 2 == 0 else "#eceae6"), n=9) for k in range(5)]; h.W.fences.append([x, z, .1, round(g - .2, 2), round(g + .9, 2)])
def noodle(h):
    """누들거리 어귀의 쇠틀과 연두 담"""
    D, G_ = h.W.D, h.W.G; a, b = np.array((-366.1, 130.75)), np.array((-368.1, 129.2)); g = h.gy(*b); u = (b - a) / math.dist(a, b); f = Fr(tuple(a), u); f = f; L = math.dist(a, b); st = (("#5f5a55", 2.35), ("#d97a4a", 2.5), ("#4f7a5a", 2.65))
    for k, (c, y_) in enumerate(st): D.beam(V(*(lambda p: (p[0], g + y_, p[1]))(a - u * .15)), V(*(lambda p: (p[0], g + y_, p[1]))(b + u * (-.35 + .15 * k))), .3, .14, PL(c)); D.beam(V(*(lambda p: (p[0], g + y_ - .02, p[1]))(b + u * (-.35 + .15 * k))), V(*(lambda p: (p[0], g + y_ - .4, p[1]))(b + u * (-.05 + .15 * k))), .3, .14, PL(c)); D.beam(V(*(lambda p: (p[0], g + y_ - .38, p[1]))(b + u * (-.05 + .15 * k))), V(*(lambda p: (p[0], g, p[1]))(b + u * (-.05 + .15 * k))), .3, .14, PL(c))
    for s_ in (.55, .95): p = a + u * s_; D.beam(V(p[0], g - .1, p[1]), V(p[0], g + 2.4, p[1]), .26, .26, PL("#2f2522")); h.W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), .2, round(g - .3, 2), round(g + 2.4, 2)])
    m = a + u * 1.62; n = np.array([-u[1], u[0]]); n = n if n[0] > 0 else -n; v = Fr(tuple(m + n * .16), np.array([-n[1], n[0]]) * (1 if True else -1), n); v = v if v.t[0] * n[1] - v.t[1] * n[0] > 0 else Fr(v.o, -v.t, n); [h.W.sign(z_, 0, g + 2.86, .01, .98, .17, "Noodle Road", ("#4f7a5a", "#5fc03a"), bare=True) for z_ in (v, Fr(v.o, -v.t, -v.n))]
    p, q = np.array((-368.45, 128.85)), np.array((-370.5, 126.35)); w = (q - p) / math.dist(p, q); n = np.array([w[1], -w[0]]); n = n if n[0] > 0 else -n; f = Fr(tuple((p + q) / 2), w, n) if w[0] * n[1] - w[1] * n[0] > 0 else Fr(tuple((p + q) / 2), -w, n); H_ = math.dist(p, q) / 2; f.box(G_, -H_, H_, g - .3, g + 2.3, -.18, .0, M("#a5b83a", "stucco"), skip=""); f.box(D, -H_ - .02, H_ + .02, g + 2.3, g + 2.42, -.22, .04, PL("#5fae8a"), skip="")
    T = np.linspace(.0, math.pi / 2, 9); [f.quad(D, [(H_ - .1 - r * math.cos(t0), g + .4 + r * math.sin(t0) * .95, .012), (H_ - .1 - r * math.cos(t1), g + .4 + r * math.sin(t1) * .95, .012), (H_ - .1 - (r - .22) * math.cos(t1), g + .4 + (r - .22) * math.sin(t1) * .95, .012), (H_ - .1 - (r - .22) * math.cos(t0), g + .4 + (r - .22) * math.sin(t0) * .95, .012)], PL(c)) for r, c in ((1.75, "#e6b82a"), (1.5, "#e6d25a")) for t0, t1 in zip(T, T[1:])]; f.box(D, -.9, -.45, g + 1.75, g + 1.95, .0, .02, PL("#26408a"), skip="b"); fence_(h, tuple(p), tuple(q), g - .4, g + 2.3)
def street(h, T):
    W, G_, D = h.W, h.W.G, h.W.D; noodle(h)
    for k, (x, z) in enumerate(((-363.9, 138.9), (-363.95, 137.3), (-364.2, 135.8), (-364.8, 134.3), (-365.6, 133.0), (-366.3, 131.9), (-366.6, 139.0), (-368.2, 134.0), (-370.0, 137.2))): boulder(h, x, z, .62 + .12 * (k % 3), .42 + .1 * (k % 2), k, col=("#a9a49a", "#9a958a", "#b5b0a4"))
    [fence_(h, a, b, -22.5, -20.9) for a, b in zip(BED[1:6], BED[2:7])]
    for x, z, t, k in ((-367.4, 135.4, 8.2, "zelkova"), (-370.2, 132.2, 8.8, "zelkova"), (-371.4, 137.4, 8.0, "zelkova"), (-349.1, 137.5, 8.6, "ginkgo")): h.tree(x, z, t, k); g = h.gy(x, z); W.fences.append([x, z, .35, round(g - .3, 2), round(g + 2.5, 2)])
    [bush_mark(D, x, h.gy(x, z) + .12, z, r, "shrub", .7) for x, z, r in ((-365.4, 136.2, .5), (-366.4, 134.2, .45), (-368.4, 131.6, .5), (-369.8, 129.6, .55), (-369.2, 138.6, .5), (-372.6, 130.4, .6))]
    x, z = -349.1, 137.5; g = h.gy(x, z); [D.beam(V(x + .7 * a, g + y_, z - .7), V(x + .7 * a, g + y_, z + .7), .08, .08, PL("#e6b81c")) for a in (-1, 1) for y_ in (.35,)]; [D.beam(V(x - .7, g + .35, z + .7 * a), V(x + .7, g + .35, z + .7 * a), .08, .08, PL("#e6b81c")) for a in (-1, 1)]
    x, z = -347.6, 138.4; g = h.gy(x, z); cone_(G_, x, z, g - .1, .17, .14, 1.2, M("#d98f1c", "plain"), n=12); cone_(D, x, z, g + 1.0, .14, .1, 6.4, PL("#e09a1c"), n=12); D.beam(V(x, g + 6.9, z), V(x - 2.2, g + 7.2, z + 1.2), .1, .1, PL("#e09a1c")); W.fences.append([x, z, .2, round(g - .3, 2), round(g + 3, 2)]); boxu(h, -346.2, 137.9, .9, .6, 1.2, (1, 0), "#b9bfbc")
    [post_(h, x, z) for x, z in ((-362.35, 135.6), (-362.5, 134.0), (-362.75, 132.6), (-366.0, 128.5), (-366.4, 127.5))]
    # 청록 활꼴 기둥(북서 갈래 어귀)
    x, z = T(1.2, 2.5); g = h.gy(x, z); aq = PL("#2fa88a"); cone_(D, x, z, g, .11, .1, 3.6, aq, n=10); [D.beam(V(x + NL[0] * -a, g + b, z + NL[1] * -a), V(x + NL[0] * -c, g + d, z + NL[1] * -c), .17, .17, aq) for (a, b), (c, d) in zip(((0, 3.55), (.12, 3.95), (.45, 4.2), (.95, 4.25)), ((.12, 3.95), (.45, 4.2), (.95, 4.25), (1.5, 4.25)))]; W.fences.append([round(float(x), 2), round(float(z), 2), .18, round(g - .3, 2), round(g + 3, 2)]); W.lamps.append([round(float(x - NL[0] * 1.3), 2), round(g + 4.1, 2), round(float(z - NL[1] * 1.3), 2)])
    # 편의점 앞 탁자와 보라 의자, 바퀴꼴 화분, 하늘빛 원반
    x, z = -355.6, 134.5; g = h.gy(x, z); f = Fr((x, z), np.array([.97, .22])); f.box(D, -.55, .55, g + .7, g + .74, -.36, .36, PL("#e9e9e6"), skip=""); [D.beam(V(*f.p(a, g, b)), V(*f.p(-a, g + .7, b)), .035, .035, PL("#b9bcbf")) for a in (-.42, .42) for b in (-.28, .28)]; W.fences.append([x, z, .5, round(g - .2, 2), round(g + .9, 2)]); [stool(h, x + dx, z + dz, "#6a3f9a", yaw=w_) for dx, dz, w_ in ((-1.0, -.25, 1.5), (.95, .3, -1.6), (1.05, -.45, -1.5), (-.2, .85, 3.1))]
    x, z = -357.4, 131.9; g = h.gy(x, z); cone_(D, x, z, g, .5, .5, .24, PL("#1f2123"), n=20); cone_(D, x, z, g + .24, .38, .34, .12, PL("#3a3c3e"), n=18); W.fences.append([x, z, .52, round(g - .2, 2), round(g + .7, 2)]); cone_(D, -358.0, 132.7, h.gy(-358.0, 132.7), .24, .24, .07, PL("#2f7fc8"), n=16); stool(h, -357.5, 130.9, "#e6e6e2", yaw=.5)
    # 166번길: 화분 둘, 주차금지, 판매대, 세워 둔 차, 붉은 장막 천막
    f = Fr(X(-.4 + .0, 7.9) if False else X(1.0, 7.7), V_, -N_); boxx = f; g = h.gy(*f.o); f.box(D, -.95, .95, g + .15, g + .75, -.35, .3, PL("#a59478"), skip=""); f.box(D, -.9, .9, g + .7, g + .76, -.3, .25, PL("#c9b48f"), skip="b"); [f.box(D, a - .04, a + .04, g, g + .15, -.3, .25, PL("#3a3c3e"), skip="") for a in (-.8, .8)]; fence_(h, f.uv(-.95, 0), f.uv(.95, 0), g - .3, g + 1.0)
    f = Fr(X(20.0, 1.9), V_, N_); g = h.gy(*f.o); [f.box(D, a, b, g, g + 1.9, c, d, PL("#b8202e"), skip="") for a, b, c, d in ((-1.1, 1.1, -.9, -.86), (-1.1, -1.06, -.9, .7), (1.06, 1.1, -.9, .7))]; [f.quad(D, q if k else q[::-1], PL("#4a5ab0")) for q in ([(-1.4, g + 2.0, 1.1), (1.4, g + 2.0, 1.1), (1.2, g + 2.55, 0), (-1.2, g + 2.55, 0)], [(1.4, g + 2.0, -1.1), (-1.4, g + 2.0, -1.1), (-1.2, g + 2.55, 0), (1.2, g + 2.55, 0)]) for k in (0, 1)]; P4 = [f.uv(*c) for c in ((-1.1, .7), (1.1, .7), (1.1, -.9), (-1.1, -.9))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + 1.9) for i in range(4)]
    h.car(*X(26.3, 4.6), math.atan2(-V_[1], V_[0]), "suv", "#b5b9bd"); h.car(*X(3.3, 2.0) if False else X(-1.0, 2.0), math.atan2(V_[1], -V_[0]), "suv", "#eceef0") if False else None; h.car(-363.4, 122.55, math.atan2(-.16, -.98), "suv", "#eef0f2")
    for a, b, n in (((-341.5, 5.4, 107.0), (-352.5, 5.6, 108.6), 12), ((-343.6, 5.6, 110.8), (-358.6, 5.8, 118.0), 16)): a, b = np.array(a), np.array(b); g = YY(a[0], a[2]); P = [a + (b - a) * k / n + (0, g - .6 * math.sin(math.pi * k / n), 0) for k in range(n + 1)]; [D.beam(V(*p), V(*q), .018, .018, PL("#26282a")) for p, q in zip(P, P[1:])]; [(cone_(D, p[0], p[2], p[1] - .12, .03, .03, .12, PL("#26282a"), n=6), cone_(D, p[0], p[2], p[1] - .26, .03, .065, .1, PL("#efe9d2"), n=7)) for p in P[1:-1]]
    W.lines.append([*(round(float(v), 2) for v in X(9.0, 5.0)), round(math.atan2(V_[1], V_[0]), 3), 20.0])
