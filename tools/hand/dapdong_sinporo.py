"""구역 신포로: 블루마켓 앞 횡단보도에서 누들거리 마당 앞 네거리의 남쪽 횡단보도까지 — 답동성당 장면. (2027-01-02)
자리: 국토교통부 건물 자료. 앞면·간판·바닥·길 너비: 거리사진 2025년 7월 다섯 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지·주점과 성인 가게 이름은 빼고, 포스터와 그림은 비슷한 빛깔 무늬로만).
어림한 것: 건물 뒷면과 지붕, 가게 안, 3층 위 창 몇 칸, 길 높이, 입간판·의자 자리(±50 cm)."""
from dapdong_w35w import *
import dapdong_sinporo_geo as GS
from dapdong_sinporo_k import pink, PINK
from dapdong_sinporo_geo import X, D_, N_, kE, oC, oW, kW, FW, FS
ZONE = [tuple(q) for q in GS.ZONE]; GONE = []; WH, YE = "#e6e5df", "#e2b81c"
Y = lambda s: float(np.interp(s, (-6, 8, 20, 60, 70), (-21.69, -21.72, -21.96, -21.97, -21.98)))
CTL = [(*X(s, o), Y(s)) for s in np.arange(-8, 70, 6.) for o in (-9, -2, 1.5, 4, 7, 11, 18, 27)]
LN_ = lambda f, a, b, n=1.: [X(s, f(s)) for s in np.r_[np.arange(a, b, n), b]]
def strip(f, g, a, b, n=1.): return Pg(LN_(f, a, b, n) + LN_(g, a, b, n)[::-1]).buffer(0)
CW = (33.4, 44.3); CN, CS = 36.1, 42.7                                                          # 서쪽으로 갈라지는 길: 집줄(북·남), 턱(북·남)
def arcp(c, r, a0, a1, n=10): return [X(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(a0, a1, n)]
def build():
    import dapdong_sinporo_e as HE, dapdong_sinporo_w as HW
    h = Hand("sinporo", ZONE, CTL, seed=1461, join="dapdong_sinporo"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    # 서쪽 보도: 네거리 북쪽(북·남 모퉁이는 둥글게), 네거리 남쪽
    wn = Pg(LN_(kW, 1.2, 31.5) + arcp((33.1, 11.95), 3.0, -math.pi / 2, 0, 8) + [X(CN, 30), X(1.2, 30)]).buffer(0); ws = Pg([X(CS, 30)] + arcp((45.6, 12.0), 2.9, math.pi, math.pi * 1.5, 8)[0:] + LN_(kW, 46.5, 62) + [X(62, 30)]).buffer(0); nn = Pg([X(-.9, 30), X(-.9, 11.6), X(-.4, 9.7), X(.6, 9.0), X(1.2, kW(1.2)), X(1.3, 30)]).buffer(0)
    A("stone", unary_union([wn, nn]), col="#b9b8b2", mat="stucco", lift=.08); A("wblock", ws, col="#bdbcb5", mat="stucco", lift=.08)
    A("stone", strip(lambda s: -12., lambda s: kE(s), -6, 29.3), col="#c9b6aa", mat="stucco", lift=.03); A("stone", strip(lambda s: -12., lambda s: kE(s), 51.8, 62), col="#c9b6aa", mat="stucco", lift=.03)
    pz = Pg([X(29.2, -3), X(29.2, 30), X(51.9, 30), X(51.9, -3)]).buffer(0); A("sett", pz, col="#a9adae", mat="stucco", lift=.0); A("road", Z.difference(h.used), col="#65686a", mat="asph", lift=.0)
    h.kerbed(("stone", "wblock"), ("road", "sett"), w=.16, gutter=.0, col="#a9aaa6"); marks(h); h.bake(); apron(h); seams(h); HE.houses(h, Y); HW.houses(h, Y); street(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.13, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2, join_style=2), c, trim=False, **k); yk = dict(lift=.008)
    LN(LN_(lambda s: kE(s) + .27, 3.9, 24.5, 2.), .13, YE, **yk); LN([X(29.0, 3.1), X(29.8, 3.08), X(30.6, 2.95)], .13, YE, **yk); LN(LN_(lambda s: kE(s) + .27, -5.2, -.6, 2.), .13, YE, **yk); LN(LN_(lambda s: kE(s) + .27, 51.9, 58.2, 2.), .13, YE, **yk)
    LN(LN_(oW, 3.9, 24.5, 2.), .13, YE, **yk); LN(LN_(oW, 28.9, 32.4, 2.), .13, YE, **yk); LN(LN_(oW, 56.9, 58.2, 2.), .13, YE, **yk); LN(LN_(oW, 50.6, 52.4, 1.), .13, YE, **yk); LN(LN_(oC, 3.9, 24.5, 2.), .2, YE, **yk); LN(LN_(oC, 56.9, 58.2, 1.), .2, YE, **yk); LN(LN_(oC, -5.2, -.6, 2.), .2, YE, **yk)
    LN([X(50.6, oW(50.6)), X(48.0, 8.3), X(45.6, 9.0), X(43.6, 10.2), X(42.3, 11.8), X(41.9, 13.5), X(41.9, 20.4)], .13, YE, **yk)                 # 네거리 남서 모퉁이를 도는 노란 줄
    LN([X(36.9, 14.2), X(36.9, 20.4)], .13, YE, **yk)
    for a, b in ((1.4, 31.2), (47.2, 58.2)): rd = strip(lambda s: oW(s) + .13, lambda s: kW(s) - .14, a, b); P_(rd, "#a4605c", lift=.006, trim=False)     # 붉게 칠한 가장자리
    for a, b, o0, o1 in ((-.3, 3.7, 3.5, 8.0), (24.7, 28.7, 3.25, 8.05), (52.7, 56.7, 2.75, 7.75)):
        n = int((o1 - o0 + .42) / .88); w = (o1 - o0 + .42) / n; [P_(Pg([X(a, o0 + w * k), X(b, o0 + w * k), X(b, o0 + w * k + w - .42), X(a, o0 + w * k + w - .42)]), WH, lift=.008, trim=False) for k in range(n)]
    P_(Pg([X(6.15, 3.5), X(6.6, 3.5), X(6.6, 5.35), X(6.15, 5.35)]), WH, lift=.008, trim=False); P_(Pg([X(22.0, 5.7), X(22.4, 5.7), X(22.4, 8.0), X(22.0, 8.0)]), WH, lift=.008, trim=False)
    def turn(s0, o0, sg, side):
        """길게 늘인 우회전 화살표와 꼬리의 가위표(우회전 금지). sg: 나아가는 쪽(s), side: 꺾이는 쪽(o)"""
        L_ = lambda a, b: X(s0 + sg * a, o0 + side * b); P_(Pg([L_(0, -.08), L_(.95, -.08), L_(.95, .08), L_(0, .08)]), WH, lift=.008, trim=False); P_(Pg([L_(1.75, -.08), L_(3.3, -.08), L_(3.75, .2), L_(4.95, .22), L_(3.75, .92), L_(2.75, .22), L_(3.35, .2), L_(3.1, .08), L_(1.75, .08)]), WH, lift=.008, trim=False)
        [P_(LineString([L_(1.35 - .6, -.5 * k), L_(1.35 + .6, .5 * k)]).buffer(.08, cap_style=2), WH, lift=.01, trim=False) for k in (1, -1)]
    turn(15.3, 4.4, -1, -1); turn(16.6, 6.85, 1, 1); c = X(20.5, 4.25); P_(Point(*c).buffer(1.03, 20).difference(Point(*c).buffer(.88, 20)), WH, lift=.008, trim=False); ftext(h, c, tuple(-D_), "30", 1.05, 1.0, WH, lift=.008)
    c = X(57.6, 4.0)
    for s, o, r in ((29.75, 4.3, .54), (31.2, 4.3, .52), (33.0, 3.4, .36), (45.6, 6.0, .5), (-3.1, 5.0, .36), (12.4, 7.2, .33)): P_(Point(*X(s, o)).buffer(r + .0, 14), "#4d4b49", lift=.012, trim=False); P_(Point(*X(s, o)).buffer(r - .07, 14), "#6f6b66", lift=.016, trim=False); [P_(LineString([X(s - r + .12, o + b), X(s + r - .12, o + b)]).buffer(.02), "#4a4745", lift=.018, trim=False) for b in (-.14, .0, .14)]
    for s, o, a, b in ((8.6, 3.75, .5, .34), (16.9, 3.45, .34, .2), (34.0, 9.3, .42, .3), (51.0, 7.3, .5, .32), (25.6, 8.6, .32, .2)): P_(Pg([X(s - a, o - b), X(s + a, o - b), X(s + a, o + b), X(s - a, o + b)]), "#3f4244", lift=.01, trim=False); [P_(LineString([X(s - a + .1 + (2 * a - .2) * k / 4, o - b + .05), X(s - a + .1 + (2 * a - .2) * k / 4, o + b - .05)]).buffer(.025), "#7f8485", lift=.014, trim=False) for k in range(5)]
    kt = [(37.6, 6.1), (34.5, 5.5), (31.2, 6.15), (34.5, 6.75)]; P_(Pg([X(*q) for q in kt]), "#b0b3b2", lift=.006, trim=False)                                      # 돌에 박은 마름모꼴 방향 무늬
BASE_W = [(-305.91, 240.14), (-380.52, 117.94), (-401.43, -191.72)]                                # 옛 동네 모형의 서쪽 끝
def apron(h):
    """구역 바깥에서 먼 땅까지의 빈틈을 메우는 땅(걷지 않는 곳, 울타리 너머로만 보여요)"""
    import json, struct, importlib; from glbread import raw; import build as BU, os
    b = raw(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "walk", "dapdong-town.glb")); n = struct.unpack("<I", b[12:16])[0]; cut = json.loads(b[20:20 + n])["scenes"][0]["extras"].get("cut")
    Z_ = unary_union([Pg(importlib.import_module(m).ZONE).buffer(.01) for m in BU.ZONES["dapdong"]]); R = Pg(cut).buffer(1.5, join_style=2).difference(Pg(BASE_W + [(0, -191), (0, 240)])).difference(Z_)
    for g in getattr(R, "geoms", [R]):
        if g.geom_type != "Polygon" or g.area < 1.5 or g.bounds[1] < -12 or g.bounds[3] > 100: continue
        for t in shapely.constrained_delaunay_triangles(g.segmentize(4.)).geoms: q = np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]; h.GO.tri(*[V(v[0], (Y((v - GS.O_) @ D_) if v[1] > 20 else -21.7) - .03, v[1]) for v in q], M("#77776f", "asph"))
def seams(h):
    """보도의 분홍·붉은 네모돌, 돌바닥의 활꼴 줄눈(멀리서는 안 그려요)"""
    D = h.W.D; rg = np.random.default_rng(31); hh = lambda p, l: V(p[0], float(h.gy(*p)) + l, p[1]); J = PL("#7b8285"); Zb = h.Z.buffer(-.02); shapely.prepare(Zb); okp = lambda *q: all(Zb.contains(Point(*v)) for v in q)
    def ln(a, b, w, c, l, n=1):
        a, b = np.array(a), np.array(b)
        if math.dist(a, b) < .05 or not okp(a, b): return
        t = (b - a) / math.dist(a, b); m = np.array([-t[1], t[0]]) * w / 2
        for k in range(n): p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; D.quad(hh(p + m, l), hh(q + m, l), hh(q - m, l), hh(p - m, l), c)
    def sl(s0, s1, o0, o1, c, l): okp(X(s0, o0), X(s1, o0), X(s1, o1), X(s0, o1)) and D.quad(hh(X(s0, o1), l), hh(X(s1, o1), l), hh(X(s1, o0), l), hh(X(s0, o0), l), PL(c))
    pink(h, -5.2, 29.2, .1, lambda s: kE(s) - .18, seed=31); pink(h, 51.9, 58.2, -.9, lambda s: kE(s) - .18, seed=32)
    # 돌바닥: 네거리 가운데를 도는 활꼴과 바른 줄
    c = (41.0, 4.6)
    for k, r in enumerate(np.arange(.5, 11.4, .42)):
        n = max(8, int(r * 7)); T = np.linspace(0, 2 * math.pi, n + 1); q = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in T]; out = lambda v: not (29.3 < v[0] < 51.8 and v[1] < (kW(v[0]) - .2 if not CN - .3 < v[0] < CS + .3 else 19.9)) or (v[0] < 32.9 and v[1] < 2.9 and False)
        for i in range(n):
            if out(q[i]) or out(q[i + 1]): continue
            ln(X(*q[i]), X(*q[i + 1]), .026, J, .006); rr = min(r + .42, 11.5); p2 = (c[0] + rr * math.cos(T[i] + .1 * (k % 3)), c[1] + rr * math.sin(T[i] + .1 * (k % 3))); p1 = (c[0] + r * math.cos(T[i] + .1 * (k % 3)), c[1] + r * math.sin(T[i] + .1 * (k % 3))); i % 1 == 0 and not out(p2) and not out(p1) and ln(X(*p1), X(*p2), .02, J, .006)
    for s in np.r_[np.arange(29.5, 52, .55)]:
        for o0, o1 in ((2.9, 8.9), (-1.8, 2.9), (9.0, 20.)):
            for m, o in enumerate(np.arange(o0, o1, .7)):
                inside = lambda a, b: math.dist((a, b), c) > 11.3 and 29.3 < a < 51.8 and (b < kW(a) - .2 or CN + .1 < a < CS - .1); o2 = o + (.35 if int(round(s / .55)) % 2 else 0); inside(s, o) and inside(s, o + .7) and ln(X(s, o), X(s, min(o + .7, o1)), .016, J, .006); inside(s, o2) and inside(s + .55, o2) and ln(X(s, o2), X(s + .55, o2), .014, J, .006)
    # 서쪽 보도의 흰 판돌
    K = PL("#93928c")
    for s_, e_, f, e in ((1.3, 4.2, lambda s: max(kW(s), 9.0), 10.15), (26.0, 35.72, lambda s: kW(s) if s < 31.5 else kW(31.5) + .1 + 3 * (1 - math.sqrt(max(0, 1 - ((s - 33.1) / 3.) ** 2))) if s > 33.1 else kW(s) + .1, 19.9), (43.15, 58.2, lambda s: kW(s) + (max(0, 46.4 - s) * .9), 11.0)):
        for i, s in enumerate(np.arange(s_, e_ - .3, .3)):
            a = f(s) + .24; b = min(e, 10.15) if s < 33.4 else (e if s < 36 else (11.0 if s > 44.3 else 19.9)); n = int((b - a) / .3); n > 0 and ln(X(s, a), X(s, b), .014, K, .094, n=1 if b - a < 3 else 3)
            [ln(X(s, a + .3 * m + (.15 if i % 2 else 0)), X(s + .3, a + .3 * m + (.15 if i % 2 else 0)), .013, K, .094) for m in range(n)] if (i % 1 == 0) else None
def lampS(h, s, o):
    """신포로 가로등: 붉은 네모 밑동 위에 활처럼 휜 흰 돛 판(붉은 테), 노란 꼭대기와 길 쪽으로 뻗은 등, 가운데의 붉은 세모와 노란 살"""
    W, D = h.W, h.W.D; x, z = X(s, o); g = float(h.gy(x, z)); f = Fr((x, z), N_, D_ if N_[0] * D_[1] - N_[1] * D_[0] > 0 else -D_); rd, wh, yl = PL("#c4203a"), PL("#e6e3da"), PL("#e0b41c"); f.box(h.W.G, -.1, .1, g - .1, g + 2.5, -.1, .1, M("#c4203a", "plain"), skip=""); f.box(D, -.16, .16, g + 2.45, g + 2.56, -.13, .13, rd, skip=""); [f.box(D, a, b, g + 2.1, g + 2.5, -.09, .09, PL("#b9bbba"), skip="") for a, b in ((-.3, -.1), (.1, .26))]
    H = np.linspace(0, 1, 15); y = lambda t: g + 2.55 + 3.5 * t; L = lambda t: -.17 - .27 * math.sin(math.pi * min(1, t * 1.02)) + .38 * t ** 3; R = lambda t: .17 + .03 * math.sin(math.pi * t) + .18 * t ** 4
    for a, b in zip(H, H[1:]):
        for d_ in (-.035, .035): v = [f.p(L(a), y(a), d_), f.p(R(a), y(a), d_), f.p(R(b), y(b), d_), f.p(L(b), y(b), d_)]; [D.quad(*u, wh) for u in (v, v[::-1])]
        D.beam(f.p(L(a), y(a), 0), f.p(L(b), y(b), 0), .09, .05, rd); D.beam(f.p(R(a), y(a), 0), f.p(R(b), y(b), 0), .08, .025, PL("#b5b1a6"))
    D.beam(f.p((L(1) + R(1)) / 2 - .05, y(.97), 0), f.p(.42, y(1) + .62, 0), .2, .13, yl); D.beam(f.p(.22, y(1) - .05, 0), f.p(1.2, y(1) + .08, 0), .3, .09, PL("#8a7434")); D.beam(f.p(.55, y(1) - .075, 0), f.p(1.12, y(1) + .0, 0), .22, .03, PL("#efe9d2")); W.lamps.append([round(float(v), 2) for v in f.p(.85, y(1) - .1, 0)])
    m = y(.47); [D.quad(*u, rd) for v in ([f.p(-.36, m + .22, d_), f.p(-.36, m - .18, d_), f.p(.08, m - .02, d_), f.p(.08, m + .02, d_)] for d_ in (-.045, .045)) for u in (v, v[::-1])]; D.beam(f.p(-.05, m, 0), f.p(.72, m - .02, 0), .1, .05, yl)
    for yy, c in ((y(.7), "#3a3c40"), (y(.24), "#3a6ab8")):                                                              # 판에 그린 춤추는 사람(막대 꼴로만)
        for d_ in (-.04, .04): z_ = f if d_ > 0 else Fr(f.o, -f.t, -f.n); u0 = -.08 if d_ > 0 else .08; disc(D, z_, u0, yy + .2, .035, .04, PL(c), 8); z_.box(D, u0 - .03, u0 + .03, yy - .05, yy + .16, .036, .042, PL(c), skip="b"); [D.beam(z_.p(u0, yy + a, .04), z_.p(u0 + b, yy + e, .04), .025, .006, PL(c)) for a, b, e in ((.12, .11, .2), (.12, -.1, .02), (-.05, .09, -.18), (-.05, -.07, -.2))]
    W.fences.append([round(float(x), 2), round(float(z), 2), .18, round(g - .3, 2), round(g + 3, 2)])
def street(h):
    W, D = h.W, h.W.D; [lampS(h, s, o) for s, o in ((12.0, 2.45), (28.9, 2.35))]
    for s, o, a in ((19.0, 9.3, -.5), (29.2, 8.75, -.5), (32.3, 8.75, -.5)): nopark(h, *X(s, o), a)
    for s, o in ((3.0, 2.2), (-.2, 9.3)): cone(h, *X(s, o))
    bar = lambda s, o, H_=.72: (lambda x, z, g: (cone_(D, x, z, g, .05, .05, H_, PL("#d8502e"), n=10), [cone_(D, x, z, g + y_, .054, .054, .09, PL("#eceae4"), n=10) for y_ in (.3, .5)], cone_(D, x, z, g, .15, .1, .05, PL("#c8452a"), n=12), W.fences.append([round(float(x), 2), round(float(z), 2), .12, round(g - .2, 2), round(g + .9, 2)])))(*X(s, o), float(h.gy(*X(s, o))))
    [bar(s, o) for s, o in ((36.9, 11.9), (37.4, 13.6), (41.6, 12.4), (41.3, 15.0))]
    # 블루마켓·호수꼬치·청록 가게 앞 까만 둥근 통, 노란 물통
    for s, o in ((9.9, .85), (18.6, .55)): x, z = X(s, o); g = float(h.gy(x, z)); cone_(D, x, z, g, .34, .4, .3, PL("#1f2124"), n=18); cone_(D, x, z, g + .3, .4, .18, .05, PL("#2a2c2f"), n=18); W.fences.append([round(float(x), 2), round(float(z), 2), .42, round(g - .2, 2), round(g + .6, 2)])
    x, z = X(33.5, 9.1); f = Fr((x, z), D_); g = float(h.gy(x, z)); f.box(D, -.14, .14, g, g + .36, -.1, .1, PL("#d9c02a"), skip=""); f.box(D, -.04, .04, g + .36, g + .42, -.03, .03, PL("#b8302a"), skip=""); W.fences.append([round(float(x), 2), round(float(z), 2), .2, round(g - .2, 2), round(g + .6, 2)])
    # 기와 처마집 앞: 붉은 플라스틱 의자 셋, 까만 탁자와 의자
    for s, o, a in ((8.6, 9.5, 1.2), (9.5, 9.45, 1.35), (10.45, 9.5, 1.1)): chair2(h, *X(s, o), a, "#c42236")
    x, z = X(12.6, 9.45); g = float(h.gy(x, z)); f = Fr((x, z), D_); f.box(D, -.55, .55, g + .68, g + .72, -.35, .35, PL("#26282a"), skip=""); [D.beam(f.p(a, g, b), f.p(a, g + .68, b), .04, .04, PL("#26282a")) for a in (-.5, .5) for b in (-.3, .3)]; W.fences.append([round(float(x), 2), round(float(z), 2), .55, round(g - .2, 2), round(g + .9, 2)]); [chair2(h, *X(s, o), a, "#2a2c2e") for s, o, a in ((11.6, 9.5, .3), (13.6, 9.5, -.4))]
    # 진입금지 표지(모퉁이), 까만 배전함과 노란 막대
    x, z = X(35.2, 11.6); g = float(h.gy(x, z)) + .08; cone_(D, x, z, g, .04, .04, 2.5, PL("#4a4e52"), n=10); nn_ = D_ * .87 - N_ * .5; tt_ = np.array((nn_[1], -nn_[0])); tt_ = tt_ if tt_[0] * nn_[1] - tt_[1] * nn_[0] > 0 else -tt_; f = Fr((x + nn_[0] * .05, z + nn_[1] * .05), tt_, nn_)
    disc(D, f, 0, g + 2.2, .33, .0, PL("#b8232c"), 24); f.box(D, -.25, .25, g + 2.13, g + 2.27, .004, .01, PL("#eceef0"), skip="b"); W.sign(f, 0, g + 2.2, .014, .46, .13, "진입금지", ("#eceef0", "#26282c"), bare=True); disc(D, Fr(f.o, -f.t, -f.n), 0, g + 2.2, .33, .03, PL("#8f9396"), 24); W.fences.append([round(float(x), 2), round(float(z), 2), .1, round(g - .3, 2), round(g + 3, 2)])
    x, z = X(36.4, 17.2); g = float(h.gy(x, z)); f = Fr((x, z), N_, D_ if N_[0] * D_[1] - N_[1] * D_[0] > 0 else -D_); f.box(h.W.G, -1.05, 1.05, g, g + 1.35, -.6, .6, M("#2c2e31", "plain"), skip=""); f.box(D, -1.1, 1.1, g + 1.3, g + 1.38, -.65, .65, PL("#3a3c40"), skip=""); [f.box(D, a, a + .02, g + .1, g + 1.28, .6, .61, PL("#17181a"), skip="b") for a in (-.5, .0, .5)]; P4 = [f.uv(*v) for v in ((-1.1, .65), (1.1, .65), (1.1, -.65), (-1.1, -.65))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + 1.6) for i in range(4)]
    a, b = np.array(X(37.5, 15.8)), np.array(X(37.5, 18.2)); [D.beam(V(p[0], g, p[1]), V(p[0], g + .5, p[1]), .12, .12, PL("#26282a")) for p in (a, b)]; n = 8; [D.beam(V(*(lambda q: (q[0], g + .5, q[1]))(a + (b - a) * k / n)), V(*(lambda q: (q[0], g + .5, q[1]))(a + (b - a) * (k + 1) / n)), .13, .13, PL(("#e0b41c", "#26282a")[k % 2])) for k in range(n)]; fence_(h, tuple(a), tuple(b), g - .3, g + .8)
    from dapdong_w39w import lampG
    # 네거리 남서 모퉁이: 붉은 소화전, 쇠기둥
    x, z = X(43.9, 13.7); g = float(h.gy(x, z)) + .08; cone_(D, x, z, g, .11, .1, .5, PL("#c4281e"), n=12); cone_(D, x, z, g + .5, .13, .03, .14, PL("#b8241c"), n=12); [D.beam(V(x, g + .36, z), V(x + N_[0] * k * .2, g + .36, z + N_[1] * k * .2), .1, .1, PL("#c4281e")) for k in (-1, 1)]; W.fences.append([round(float(x), 2), round(float(z), 2), .2, round(g - .3, 2), round(g + .8, 2)])
    for s, o in ((46.9, 9.5), (49.3, 9.45)): x, z = X(s, o); g = float(h.gy(x, z)) + .08; cone_(D, x, z, g, .05, .05, .8, PL("#26282c"), n=10); [cone_(D, x, z, g + y_, .053, .053, .05, PL("#d9b83a"), n=10) for y_ in (.45, .65)]; W.fences.append([round(float(x), 2), round(float(z), 2), .1, round(g - .3, 2), round(g + .9, 2)])
    h.car(*X(22.4, 3.9), math.atan2(-D_[1], D_[0]), "sedan", "#eef0f2")
    [W.lines.append([*(round(float(v), 2) for v in X(s, o)), round(math.atan2(D_[1], D_[0]), 3), L_]) for s, o, L_ in ((16.0, 1.3, 22.0), (42.0, 5.5, 14.0), (20.0, 9.5, 10.0))]
