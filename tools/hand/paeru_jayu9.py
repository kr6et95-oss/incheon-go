"""구역 J9: 한미수교 100주년 기념탑 서쪽 배드민턴 마당 둘 — I자 보도블록 바닥, 초록 코트, 널벽 창고, 낮은 무대, 등나무 시렁, 쇠살 울타리 — 과 벽돌길 갈림에서 오르는 샛길. (2026-12-30)

자리: 위성사진(카카오 2.5배)과 OSM(way 1541064686·687·688·689)에서 코트·창고·마당 바깥줄을 재고, 블로그 사진 한 장의 카메라 자리를 코트 네 모서리로 풀어 무대·시렁·창고 앞면의 자리를 맞췄어요(어긋남 1 m 안쪽).
높이: 카카오 자전거 길의 고도(기념탑 앞 넓은터 65 · 두 마당 64)에서 두 마당을 거의 같은 높이로 두었어요.
어림한 것: 동쪽 헛간과 잿빛 칸의 벽(지붕만 위성사진으로 보여요), 샛길의 바닥과 계단 단 수, 두 마당 사이 낮은 턱의 난간, 마당 바깥 비탈과 축대, 나무의 자리.
비운 것: 알림판의 글씨."""
from cnkit import *
from paeru_jayu1 import hedge
from paeru_jayu2 import tw
from paeru_jayu4 import rockw
from jayu_zones import Z9
ZONE = Z9
YW, YE = 57.4, 57.8                                                              # 서쪽 마당 · 동쪽(기념탑 쪽) 마당
OUT = [(270.6, -59.4), (265.2, -59.3), (261.7, -62.5), (261.7, -81.8), (263.7, -84.9), (270.5, -85.2), (286.4, -93.1), (294.7, -96.5), (302.3, -100.2), (308.7, -88.7)]      # 울타리 줄: 샛길 어귀 → 서 → 북 → 나가는 계단 옆
INN = [(273.6, -59.5), (280.5, -59.7), (281.8, -63.6)]; INE = [(283.2, -67.9), (286.0, -76.9), (294.3, -79.7), (303.2, -84.9), (304.6, -86.2)]
YARD = OUT + [(306.5, -86.9), *INE[::-1], *INN[::-1]]
WLK = [(289.8, -58.6), (281.8, -63.6), (283.2, -67.9), (292.7, -62.05)]
C1, C2 = [(272.0, -76.4), (278.6, -76.4), (278.6, -62.7), (272.0, -62.7)], [(304.0, -94.4), (306.4, -88.4), (293.6, -83.4), (291.2, -89.4)]
SX = 272.1; SZ = [-34.8, -37.4, -40.9, -48.6, -52.1, -59.4]                      # 샛길: 아래 → 위(꺾이는 z)
_J = json.load(open(os.path.join(HERE, "join_paeru_jayu9.json"))) if os.path.exists(os.path.join(HERE, "join_paeru_jayu9.json")) else []
CTL = [(v[0], v[1], v[2][0]) for v in _J[::3]] + [(262, -70, YW), (280, -70, YW), (290, -90, YE), (300, -92, YE), (272, -44, 53.6), (272, -37, 51.8), (282, -48, 55.6), (290, -72, 58.4)] if _J else [(262, -70, YW), (280, -70, YW), (290, -90, YE), (272, -40, 53)]
GONE = []

def court(h, q, on):
    """배드민턴 코트: 초록 바닥과 흰 줄, 둘레 잿빛 턱, 흰 네트 기둥 둘. q: 네 모서리(짧은 변부터)"""
    q = [np.array(p) for p in q]; a, b = (q[1] - q[0], q[3] - q[0]); a, b = (a, b) if np.hypot(*b) > np.hypot(*a) else (b, a); W_, L_ = np.hypot(*a), np.hypot(*b); a, b = a / W_, b / L_; o = q[0] + a * W_ / 2 + b * L_ / 2; P = lambda u, v: tuple(map(float, o + a * u + b * v)); g = Polygon([P(-W_ / 2, -L_ / 2), P(W_ / 2, -L_ / 2), P(W_ / 2, L_ / 2), P(-W_ / 2, L_ / 2)])
    h.add("stone", g.buffer(.16, join_style=2).difference(g), on=on, col="#a9a59b", mat="stone", lift=.03); h.add("stone", g, on=on, col="#6cab86", mat="stucco", lift=.012)
    ln = lambda p, r: h.paint(LineString([P(*p), P(*r)]).buffer(.028, cap_style=3), "#eef1ec", lift=.02, trim=False)
    for u in (-3.05, -2.59, 2.59, 3.05): ln((u, -6.7), (u, 6.7))
    for v in (-6.7, -5.94, -1.98, 1.98, 5.94, 6.7): ln((-3.05, v), (3.05, v))
    for s in (-1, 1): ln((0, s * 1.98), (0, s * 6.7))
    return [P(s * 3.2, 0) for s in (-1, 1)]

def pergw(h, o, t, L, w, n, H=2.3):
    """등나무 시렁(사진): 밤빛 나무 기둥 두 줄, 도리와 가로 살, 위로 덮인 덩굴, 밑에 긴 걸상"""
    G, D = h.W.G, h.W.D; t = np.array(t, float); f = Fr(np.array(o, float), t); g = h.gy(*f.uv(L / 2, w / 2)); c, c2 = M("#6d4c36", "wood"), M("#5d412f", "hwood")
    for u in np.linspace(.15, L - .15, n):
        for v in (.12, w - .12): f.box(G, u - .1, u + .1, g - .3, g + H, v - .1, v + .1, c, skip=""); p = f.uv(u, v); h.W.fences.append([round(p[0], 2), round(p[1], 2), .16, round(g - .4, 2), round(g + H, 2)])
    for v in (.12, w - .12): f.box(G, -.2, L + .2, g + H, g + H + .18, v - .07, v + .07, c2, skip="")
    for u in np.arange(.1, L, .55): f.box(D, u - .04, u + .04, g + H + .18, g + H + .28, -.35, w + .35, c2, skip="")
    q = np.random.default_rng(int(L * 10)); [bush_mark(D, *(lambda p: (p[0], g + H + .30, p[1]))(f.uv(u, q.uniform(.1, w - .1))), q.uniform(.45, .7), "shrub", .45) for u in np.arange(.2, L, .5)]
    for v in (.32, w - .32):
        for u in np.arange(.6, L - .4, 1.5): f.box(D, u - .05, u + .05, g - .02, g + .4, v - .14, v + .14, c2, skip="")
        [f.box(D, .3, L - .3, g + .4, g + .44, v - .17 + .12 * k, v - .07 + .12 * k, c, skip="") for k in range(3)]

def slatshed(h, x0, x1, z0, z1, g, H=2.3):
    """널벽 창고(사진): 잿빛 쇠 틀 사이 밤빛 세로 널, 잿빛 골판 지붕. 남쪽 앞면에 파란 표지와 흰 알림판"""
    G, D, W = h.W.G, h.W.D, h.W; fm, bk, rf = PL("#6b7073"), PL("#4a3527"), M("#a3a5a3", "rib"); q = np.random.default_rng(5)
    for a, t, n, L in (((x0, z1), (1, 0), (0, 1), x1 - x0), ((x1, z1), (0, -1), (1, 0), z1 - z0), ((x1, z0), (-1, 0), (0, -1), x1 - x0), ((x0, z0), (0, 1), (-1, 0), z1 - z0)):
        f = Fr(np.array(a, float), np.array(t, float), np.array(n, float)); f.box(G, 0, L, g - .1, g + H, -.06, .0, bk, skip="b"); k = max(1, round(L / 1.75))
        [f.box(G, u + .015, u + .125, g + .1, g + H - .1, .0, .025, M(("#a9734d", "#b07b54", "#9d6a47")[int(q.integers(3))], "wood"), skip="b") for u in np.arange(.06, L - .12, .14)]
        for i in range(k + 1): u = L * i / k; f.box(G, u - .045, u + .045, g - .1, g + H, -.02, .06, fm, skip="b")
        for y in (g + .02, g + H - .1): f.box(G, 0, L, y, y + .09, .0, .055, fm, skip="b")
        W.fences.append([round(a[0], 2), round(a[1], 2), round(a[0] + t[0] * L, 2), round(a[1] + t[1] * L, 2), round(g - .4, 2), round(g + H, 2)])
    G.cbox(((x0 + x1) / 2, g + H + .06, (z0 + z1) / 2), (x1 - x0 + .3, .1, z1 - z0 + .3), rf); f = Fr(np.array([x0, z1]), np.array([1., 0.]), np.array([0., 1.]))
    f.box(D, 1.35, 1.8, g + 1.5, g + 1.82, .05, .075, PL("#2f74b8"), skip="b"); f.box(D, 2.35, 3.35, g + 1.25, g + 1.95, .05, .08, PL("#f0f1ee"), skip="b"); f.box(D, 2.35, 3.35, g + 1.8, g + 1.95, .08, .084, PL("#4d86bf"), skip="b"); [f.box(D, 2.45, 3.25 - .12 * (k % 3), g + 1.68 - .075 * k, g + 1.695 - .075 * k, .08, .084, PL("#8b9095"), skip="b") for k in range(5)]
    return f

def build():
    h = Hand("j9", ZONE, CTL, seed=1009, join="paeru_jayu9"); h.snap = 1; W, R, G, D = h.W, h.R, h.W.G, h.W.D; Pg = lambda q: Polygon(q).buffer(0); J = [(v[0], v[1], v[2][0]) for v in h.J]
    near = lambda x, z: min(J, key=lambda v: math.dist(v[:2], (x, z)))[2]; y0 = near(SX, SZ[0])
    ye = lambda x, z: YW + (YE - YW) * sstep(279., 288., np.asarray(x, float) - (np.asarray(z, float) + 82) * .45)
    yard = h.level(Pg(YARD).intersection(h.Z), ye, fit=False)
    e0, e1 = near(*WLK[0]), near(*WLK[3]); wk = h.level(Pg(WLK).buffer(.3, join_style=2).difference(yard).intersection(h.Z), [(*WLK[0], e0), (*WLK[3], e1), (*WLK[1], YW), (*WLK[2], YW)])
    SY = [y0, y0 + .2]; SY += [SY[1] + 12 * .165]; SY += [YW - .5 - 12 * .165]; SY += [YW - .5, YW]; sy = lambda z: float(np.interp(-z, [-v for v in SZ], SY)); lnk = lambda a, b, w=1.55: Pg([(SX - w, a), (SX + w, a), (SX + w, b), (SX - w, b)])
    path = h.level(lnk(SZ[0] + .5, SZ[5], 1.8).difference(yard).intersection(h.Z), lambda x, z: np.interp(-np.asarray(z, float), [-v for v in SZ], SY), fit=False)
    # 바깥 땅: 마당 둘레 축대 밑과 언덕을 이은 고른 비탈
    SP = [v for v in J[::2] if not (abs(v[0] - SX) < 2.4 and v[1] > -36)] + [(*p, y) for p, y in (((260.4, -64), 55.6), ((260.4, -72), 55.6), ((260.4, -80.5), 55.7), ((262.6, -86.2), 55.9), ((270.2, -86.6), 56.8), ((278, -90.4), 57.6), ((286, -94.5), 58.3), ((294.4, -98.0), 58.5), ((302.8, -101.9), 58.3), ((310.4, -90.5), 58.2), ((264, -57.8), 55.9), ((268.4, -58.0), 56.6),
          ((276.6, -58.2), 57.3), ((281.6, -58.6), 57.6), ((283.8, -61), 57.7), ((285.6, -68.5), 57.9), ((287.6, -74.5), 58.1), ((296, -78.2), 58.7), ((290, -68.4), 58.5), ((296, -70), 59.2), ((288.4, -64.9), 58.1), ((303.4, -83.2), 58.7), ((280.5, -50), 56.4), ((286.5, -52), 57.3), ((264.5, -52), 54.6))]
    SP += [(SX + s * 2.6, z, sy(z) + .12) for z in np.arange(-36.5, -58, -3.2) for s in (-1, 1)]
    soil = h.level(h.Z.difference(unary_union([yard, wk, path])), SP)
    # ── 바닥 ──
    P1, P2 = court(h, C1, yard), court(h, C2, yard); mid = LineString([(279.3, -85.2), (284.9, -78.6)])
    h.add("walk", yard, on=yard, col="#8d7767", mat="unip"); h.add("stone", wk, on=wk, col="#b5a491", mat="slab"); h.add("walk", path, on=path, col="#a39d92", mat="bpave")
    lay = unary_union([LineString(L).buffer(.17, cap_style=2, join_style=2) for L in (OUT, INN, INE)]); h.add("soil", soil.difference(lay), on=soil, col="#6b5f42"); h.used = h.used.union(lay); h.add("scrub", h.Z.difference(h.used), col="#6d6840"); h.bake()
    # ── 축대와 턱, 울타리 ──
    cen = (278, -78); KB = M("#b1ada3", "stone"); LO = LineString(OUT); yo = lambda v, L=LO: float(ye(*L.interpolate(v).coords[0]))
    h.wall(OUT, lambda v: yo(v) + .16, M("#a5a096", "rubble"), th=.32, side=-tw(LO, cen), y0=lambda v: yo(v) - 2.4, capc="#b7b3a9", capw=.03, caph=.09, step=1.4); h.rail(OUT, 1.15, "#8f9698", 2.0, 2, .045, y=lambda v: yo(v) + .24, pick=.13)
    for L in (INN, INE): l_ = LineString(L); h.wall(L, lambda v, l_=l_: yo(v, l_) + .2, KB, th=.2, side=-tw(l_, cen), y0=lambda v, l_=l_: yo(v, l_) - .8, step=1.4)
    for s in (-1, 1):
        L = [(SX + s * 1.55, SZ[0]), (SX + s * 1.55, SZ[5])]; l_ = LineString(L); h.wall(L, lambda v, l_=l_: sy(l_.interpolate(v).y) + .17, KB, th=.18, side=tw(l_, (SX + s * 9, -45)), y0=lambda v, l_=l_: sy(l_.interpolate(v).y) - .8, step=.9)
        for a, b in ((1, 2), (3, 4)): h.rail([(SX + s * 1.4, SZ[a] + .3), (SX + s * 1.4, SZ[b] - .3)], .9, "#b4babd", 1.5, 2, .05, y=lambda v, a=a: sy(SZ[a] + .3 - v))
    for a, b in ((1, 2), (3, 4)): h.flight((SX, SZ[a]), (SX, SZ[b]), 3.1, SY[a], SY[b], 12, col="#b5b1a7", mat="stone")
    for L, t in (([WLK[0], WLK[1]], (284, -56)), ([WLK[3], WLK[2]], (290, -70))): l_ = LineString(L); h.wall(L, lambda v, l_=l_: h.gy(*l_.interpolate(v).coords[0]) + .18, KB, th=.18, side=tw(l_, t), y0=lambda v, l_=l_: h.gy(*l_.interpolate(v).coords[0]) - .8, step=1.2)
    h.wall(mid, lambda v: yo(v, mid) + .34, KB, th=.22, side=1, y0=lambda v: yo(v, mid) - .4, step=1.4); h.rail(list(mid.coords), .85, "#8f9698", 1.9, 2, .045, y=lambda v: yo(v, mid) + .34)
    # ── 물건 ──
    for p in (*P1, *P2): g = float(ye(*p)); cone_(G, p[0], p[1], g, .1, .1, .04, PL("#c9ccca"), n=10); cone_(G, p[0], p[1], g + .02, .038, .034, 1.53, PL("#e9ebe8"), n=9); W.fences.append([round(p[0], 2), round(p[1], 2), .1, round(g - .3, 2), round(g + 1.6, 2)])
    g = YW + .02; slatshed(h, 274.1, 281.1, -82.8, -78.4, g); G.cbox((277.8, g + 1.05, -84.0), (3.0, 2.1, 2.1), M("#9ea09c", "rib")); W.fences += [[276.3, -85.05, 279.3, -85.05, g - .4, g + 2.1], [276.3, -85.05, 276.3, -82.8, g - .4, g + 2.1], [279.3, -85.05, 279.3, -82.8, g - .4, g + 2.1]]; cone_(D, 281.7, -83.6, g - .1, .05, .04, 6.2, PL("#b03a2e"), n=8)
    f = Fr(np.array([266.0, -67.8]), np.array([0., 1.]), np.array([-1., 0.])); og, dk = PL("#c4572d"), M("#7f8468", "hwood")                                 # 낮은 무대: 주황 쇠틀에 풀빛 널
    f = Fr(np.array([267.6, -67.8]), np.array([0., 1.]), np.array([1., 0.]))
    [f.box(G, 0, 5.1, g + .44, g + .49, -1.6 + .2 * k + .01, -1.4 + .2 * k - .01, dk, skip="") for k in range(8)]; [f.box(G, 0, 5.1, g + a, g + b, z_ - .03, z_ + .03, og, skip="") for z_ in (-1.6, .0) for a, b in ((.36, .46), (.03, .08))]; [f.box(G, u - .035, u + .035, g - .02, g + .46, z_ - .035, z_ + .035, og, skip="") for u in (0, 1.7, 3.4, 5.1) for z_ in (-1.6, -.8, .0)]; [f.box(G, u - .03, u + .03, g + .36, g + .44, -1.6, 0, og, skip="") for u in (0, 5.1)]
    f.box(G, -.42, -.04, g + .2, g + .25, -1.2, -.4, dk, skip=""); [f.box(G, -.42, -.38, g - .02, g + .24, v - .02, v + .02, og, skip="") for v in (-1.2, -.4)]; W.fences += [[267.6, -67.8, 267.6, -62.7, g - .4, g + .5], [266.0, -67.8, 266.0, -62.7, g - .4, g + .5], [266.0, -67.8, 267.6, -67.8, g - .4, g + .5], [266.0, -62.7, 267.6, -62.7, g - .4, g + .5]]
    pergw(h, (264.7, -74.6), (0, 1), 8.0, 2.2, 5) if 0 else pergw(h, (262.5, -66.6), (0, -1), 8.0, 2.2, 5); pergw(h, (266.8, -84.4), (1, 0), 6.2, 2.0, 4)
    f = Fr(np.array([262.0, -63.9]), np.array([0., -1.]), np.array([1., 0.])); [f.box(D, u - .03, u + .03, g, g + 1.75, -.03, .03, PL("#8f9698"), skip="") for u in (0, 1.1)]; f.box(D, -.05, 1.15, g + .95, g + 1.7, .03, .06, PL("#eff0ed"), skip=""); f.box(D, -.05, 1.15, g + 1.55, g + 1.7, .06, .065, PL("#4d86bf"), skip="b"); [f.box(D, .05, 1.0 - .1 * (k % 3), g + 1.43 - .09 * k, g + 1.445 - .09 * k, .06, .064, PL("#8b9095"), skip="b") for k in range(5)]
    # 동쪽 헛간(붉은 밤빛 골판 지붕)과 잿빛 칸: 지붕 자리만 위성사진으로 확인
    a, b = np.array([286.4, -77.6]), np.array([293.7, -80.2]); t = (b - a) / np.hypot(*(b - a)); L = float(np.hypot(*(b - a))); f = Fr(a, t, np.array([-t[1], t[0]])); f = f if f.n[1] > 0 else Fr(a, t, -f.n); g = YE; wl = M("#c4c1b6", "stucco"); f.box(G, 0, L, g - .4, g + 2.25, -3.2, 0, wl, skip="")
    Q = [f.p(-.25, g + 2.25, .3), f.p(L + .25, g + 2.25, .3), f.p(L + .25, g + 2.75, -3.5), f.p(-.25, g + 2.75, -3.5)]; rf = M("#8a4b3c", "tiles"); n_ = np.cross(Q[1] - Q[0], Q[3] - Q[0]); G.quad(*(Q if n_[1] > 0 else Q[::-1]), rf); G.quad(*[q_ - V(0, .06, 0) for q_ in (Q[::-1] if n_[1] > 0 else Q)], PL("#6d3c31")); f.box(G, 0, L, g + 2.2, g + 2.68, -3.2, -3.12, wl, skip="")
    fb = Fr(np.array(f.uv(L, -3.2)), -t, -f.n); fb.box(D, .9, 1.8, g, g + 2.0, .0, .04, PL("#7d868a"), skip="b"); [fb.box(D, u, u + 1.1, g + .95, g + 1.75, .0, .03, PL("#55636b"), skip="b") for u in (2.8, 5.0)]; q4 = [f.uv(u, v) for u, v in ((0, 0), (L, 0), (L, -3.2), (0, -3.2))]; W.fences += [[*(round(v, 2) for v in (*q4[i], *q4[(i + 1) % 4])), round(g - .5, 2), round(g + 2.3, 2)] for i in range(4)]
    G.cbox((287.3, g + 1.1, -83.2), (2.0, 2.2, 2.4), M("#a9aba7", "rib"), .35); W.fences.append([287.3, -83.2, 1.15, g - .4, g + 2.2])
    # ── 나무 ──
    q = np.random.default_rng(909); ring = list(LO.parallel_offset(2.6, "left" if tw(LO, cen) < 0 else "right", join_style=1).coords) if 0 else None
    lo = max((LO.parallel_offset(2.7, s, join_style=1) for s in ("left", "right")), key=lambda g_: g_.distance(Point(cen)) + g_.length * .01)
    for i, v in enumerate(np.arange(2.0, lo.length - 1, 4.3)): p = lo.interpolate(v); h.Z.buffer(-.8).contains(p) and h.tree(p.x, p.y, q.uniform(10.5, 14), ("plane", "zelkova", "zelkova", "cherry", "plane")[i % 5])
    for x, z, H, k in ((276.6, -56.4, 12, "plane"), (281.6, -55.0, 11, "zelkova"), (285.4, -61.4 + 4, 10.5, "zelkova"), (286.8, -70.8, 11.5, "plane"), (290.6, -73.6, 11, "pine"), (295.6, -74.6, 11.5, "zelkova"), (299.2, -78.4, 10, "pine"), (292.4, -67.4, 10.5, "zelkova"), (297.6, -68.8, 9.5, "cherry"), (267.6, -54.4, 11.5, "plane"), (263.2, -53.6, 11, "zelkova"), (267.6, -48.2, 10.5, "cherry"), (276.4, -50.4, 10.5, "cherry"), (268.2, -41.8, 10, "cherry"), (276.2, -43.2, 10.5, "cherry"), (281.4, -44.6, 11, "zelkova"), (284.4, -49.6, 11.5, "zelkova"), (282.6, -38.4, 10.5, "plane"), (277.0, -37.0, 9.5, "cherry"), (256.4, -60.4, 11, "zelkova"), (255.2, -70.6, 12, "plane"), (255.6, -80.2, 11.5, "zelkova"), (270.0, -89.8, 10.5, "pine"), (289.6, -98.2, 11, "pine"), (298.6, -102.2, 11.5, "pine"), (307.6, -100.0, 11, "zelkova"), (311.6, -93.0, 10.5, "pine")): h.tree(x, z, H, k)
    m0 = soil.difference(unary_union([LineString(L).buffer(1.0) for L in (OUT, INN, INE)] + [path.buffer(.9), wk.buffer(.9)])).buffer(-.3)
    for x, z in h.scatter(m0, 2.5, 31, .1): q.uniform() < .55 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.4, .8), "azalea" if q.uniform() < .15 else "shrub", .8)
    hedge(h, [(274.0, -58.7), (280.9, -58.9), (282.4, -62.4)], .65, .6, .48, "shrub"); hedge(h, [(284.2, -69.2), (286.8, -76.0), (294.6, -78.8)], .65, .6, .48, "shrub"); hedge(h, [(295.2, -79.4), (302.6, -83.8)], .65, .6, .48, "shrub")
    for x, z in ((269.4, -38.5), (275.0, -40.6), (269.5, -46.2), (274.9, -49.4), (275.0, -55.4), (269.2, -55.0)): rockw(G, (x, z), q.uniform(.5, .9), q.uniform(.35, .6), h, q)
    W.lines += [[272.0, -60.8, round(math.atan2(15.0, 0.), 3), 15.0], [284.0, -90.0, round(math.atan2(5.2, 16.0), 3), 16.0]]
    h.spots = {"p-cherry": [272.1, round(h.gy(272.1, -45.0) + .05, 2), -45.0]}
    return h
