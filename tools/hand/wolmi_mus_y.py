"""국립인천해양박물관 둘레의 마당·못·정자·물가·주차장·등대길 어귀 (wolmi_mus 가 불러 써요)"""
from wolmi_mus import *
import wolmi_mus_geo as GM
Y = Y0
def paving(h, A, dk, lt, mid, full):
    """블록 바닥: 짙은 줄과 옅은 줄이 번갈아 흘러요(하늘사진의 짙고 옅은 자리)"""
    M_, S_ = GM.M, GM.S; z5 = GM._z5; z3 = GM._z3; B = lambda q: Pg(q).buffer(0)
    A("wblock", B(GM.WDK), **dk); wp = B(GM.WPATH); A("wblock", wp.intersection(B(L_(M_, (600, 537), (720, 520), (720, 600), (600, 620)))), **lt); A("wblock", wp.intersection(B(L_(S_, (620, 205), (720, 185), (760, 240), (690, 300)))), **lt); A("wblock", wp.union(B(L_(S_, (700, 270), (745, 245), (790, 330), (815, 400), (786, 405), (735, 352)))), **dk)
    for q in (((150, 60), (200, 88), (260, 76), (300, 100), (260, 105), (205, 120), (170, 100)), ((240, 120), (262, 190), (230, 230), (205, 200), (215, 150)), ((70, 70), (92, 70), (100, 190), (70, 215), (76, 140)), ((470, 200), (545, 232), (400, 285), (280, 335), (240, 330), (380, 262)), ((430, 66), (480, 66), (440, 108), (415, 104)), ((250, 250), (330, 262), (290, 300), (252, 300)), ((120, 352), (180, 352), (240, 300), (270, 340), (190, 392), (130, 392))): A("wblock", B(z5(*q)), **dk)
    A("wblock", B(L_(M_, (790, -5), (900, -5), (935, 150), (948, 245), (940, 345), (885, 345), (880, 320), (800, 322), (768, 300), (800, 215), (868, 96), (835, 30))), **lt)
    for q, k in ((((-10, 190), (210, 190), (218, 252), (170, 258), (95, 246), (30, 225)), dk), (((218, 190), (302, 190), (306, 242), (218, 252)), lt), (((306, 190), (490, 150), (492, 212), (306, 242)), dk), (((490, 130), (620, 130), (612, 205), (492, 212)), lt), (((28, 240), (205, 290), (205, 344), (100, 318), (30, 285)), dk), (((205, 292), (306, 300), (306, 346), (205, 346)), lt), (((306, 300), (420, 300), (545, 262), (585, 250), (580, 285), (450, 320), (410, 345), (306, 346)), dk), (((612, 165), (700, 168), (705, 120), (735, 170), (640, 225), (604, 240)), dk)): A("wblock", B(z3(*q)), **k)
    A("sett", B(L_(S_, (785, 400), (830, 388), (930, 425), (905, 470), (900, 488), (820, 440), (800, 440))), col="#c4c2ba", mat="stucco", lift=.0)
    SHl = LineString(GM.SHORE); A("walk", SHl.buffer(3.0).difference(h.sea).difference(B(GM.LAWS)), col="#cbc8be", mat="stucco", lift=.03)
    A("wblock", full.buffer(3.).intersection(h.Z), col="#8b9196", mat="bpave", lift=.0)
L_ = GM.L_
def bays(h, a, b, n, d, fill, kind, rg):
    """세우는 칸 한 줄: 흰 금, 장애인 칸(파란 바닥과 바퀴 표시 대신 흰 네모), 전기차 칸(초록), 세운 차"""
    P_ = h.paint; a, b = np.array(a), np.array(b); L = math.dist(a, b); t = (b - a) / L; m = np.array((-t[1], t[0])) * d / 2; w = L / (n - 1); ln = lambda p, q, c="#e9e8e2", w_=.11: P_(LineString([tuple(p), tuple(q)]).buffer(w_ / 2, cap_style=2), c, trim=False)
    if kind: P_(Pg([tuple(q) for q in (a - t * w / 2 - m, b + t * w / 2 - m, b + t * w / 2 + m, a - t * w / 2 + m)]), "#3f86c8" if kind == "hc" else "#3f8f5a", lift=.01, trim=False)
    for k in range(n + 1): c = a + t * w * (k - .5); ln(c - m, c + m)
    ln(a - t * w / 2 + m, b + t * w / 2 + m); ln(a - t * w / 2 - m, b + t * w / 2 - m) if kind else None
    for k in range(n):
        c = a + t * w * k
        if kind == "hc": P_(Point(*c).buffer(.75, 10).difference(Point(*c).buffer(.58, 10)), "#eef2f4", lift=.022, trim=False); P_(Pg([tuple(c + t * u * w + m * v) for u, v in ((.3, -.95), (.48, -.95), (.48, .95), (.3, .95))]), "#dfe8ee", lift=.02, trim=False)
        if rg.random() < fill: s = 1 if rg.random() < .5 else -1; h.car(*(c + m * .02), math.atan2(-m[1] * s, m[0] * s), "suv" if rg.random() < .42 else "sedan", CARC[int(rg.random() * len(CARC))])
CARC = ("#1f2226", "#e9ebec", "#8f9498", "#2c2f34", "#dfe1e3", "#3a3d42", "#f0f1f1", "#5a6a7a", "#eceef0", "#26282c", "#b3b8bc", "#a02c2c")
def lot(h):
    P_ = h.paint; rg = np.random.default_rng(31); [bays(h, *q, rg) for q in GM.BAY]
    for q in GM.BLUE: P_(LineString(q).buffer(.55, cap_style=2, join_style=2), "#4a8fcc", lift=.008, trim=False)
    from paeru_china6 import wtext
    ar = lambda c, ang, L=3.2: (lambda t: (lambda n: P_(Pg([tuple(c + t * u + n * v) for u, v in ((-L / 2, -.07), (L * .12, -.07), (L * .12, -.3), (L / 2, 0), (L * .12, .3), (L * .12, .07), (-L / 2, .07))]), "#e9e8e2", lift=.016, trim=False))(np.array((-t[1], t[0]))))(np.array((math.cos(ang), math.sin(ang))))
    u = math.atan2(.895, .447); v = math.atan2(-.447, .895)
    for p, a in ((GM.Q(868, 175), u), (GM.Q(945, 290), u), (GM.Q(905, 380), v), (GM.Q(812, 412), v + math.pi), (GM.Q(938, 140), u + math.pi), (GM.Q(1125, 200), u), (GM.Q(700, 520), u), (GM.Q(782, 505), u), (GM.Q(880, 500), u + math.pi), (GM.Q(850, 590), v + math.pi), (GM.Q(1040, 440), u), (GM.Q(1180, 466), v), (GM.Q(1262, 418), v), (GM.Q(1020, 330), v)): ar(np.array(p), a)
    c = np.array(GM.Q(1230, 418)); P_(LineString([GM.Q(1095, 490), GM.Q(1165, 462), GM.Q(1235, 437), GM.Q(1345, 380)]), YE, w=.14, trim=False)
    for k in range(7): q = np.array(GM.Q(812 + 7.5 * k, 156 - 4.2 * k)); t = np.array((.895, -.447)); m = np.array((.447, .895)); P_(Pg([tuple(q + t * a + m * b) for a, b in ((-.28, -1.), (.28, -1.), (.28, 1.), (-.28, 1.))]), "#e9e8e2", lift=.016, trim=False)
def marks(h):
    pass
RL = "#eef0f0"
def rail_(h, P, y=None, H=1.08, col=RL, wave=True):
    """바닷가의 흰 쇠 난간: 둥근 구슬을 얹은 기둥, 위아래 가로대, 물결 모양 살"""
    D = h.W.D; c = PL(col)
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b)
        if L < .2: continue
        n = max(1, round(L / 2.)); g = (lambda q: y if y is not None else float(h.gy(*q))); V_ = lambda t, e: (lambda q: V(q[0], g(a + (b - a) * min(.98, max(.02, t))) + e, q[1]))(a + (b - a) * t); [D.beam(V_(0, e), V_(1, e), .05, .05, c) for e in (.16, H - .1)]
        for k in range(n + 1):
            q = V_(k / n, 0); D.beam(V_(k / n, -.05), V_(k / n, H), .1, .1, c); ball3(D, q[0], q[1] + H + .03, q[2], .085, col, 1., 8, 5)
            if k < n and wave: M_ = 6; pts = [V_((k + j / M_) / n, .2 + (H - .36) * (.5 - .5 * math.cos(j / M_ * 6.2832))) for j in range(M_ + 1)]; [D.beam(p, q_, .03, .03, c) for p, q_ in zip(pts, pts[1:])]; pts = [V_((k + j / M_) / n, .2 + (H - .36) * (.5 + .5 * math.cos(j / M_ * 6.2832))) for j in range(M_ + 1)]; [D.beam(p, q_, .03, .03, c) for p, q_ in zip(pts, pts[1:])]
        gy = g((a + b) / 2); fence_(h, tuple(a), tuple(b), gy - .5, gy + 1.3)
def outward(h, a, b): n = np.array((-(b - a)[1], (b - a)[0])) / math.dist(a, b); c = (a + b) / 2; return n if h.sea.contains(Point(*(c + n * .6))) else -n
def shore(h):
    W, G_, D = h.W, h.W.G, h.W.D; rg = np.random.default_rng(17); CC = M("#b9b6ac", "stucco"); g = Y0 + .03
    def q2(m, p, c): [m.quad(*(p if k else p[::-1]), c) for k in (0, 1)]
    def wall(P, y0, y1, c=CC, m=None):
        for a, b in zip(P, P[1:]): q2(m or G_, [V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1])], c)
    def cope(P):
        for a, b in zip(P, P[1:]):
            a, b = np.array(a), np.array(b); L = math.dist(a, b)
            if L < .15: continue
            n = outward(h, a, b); t = (b - a) / L; f = Fr(tuple((a + b) / 2), t, n) if t[0] * n[1] - t[1] * n[0] > 0 else Fr(tuple((a + b) / 2), -t, n); f.box(G_, -L / 2 - .05, L / 2 + .05, g - .7, g + .16, -.3, .06, M("#c6c3b9", "stucco"), skip="")
    inr = lambda P: [tuple(np.array(p) - outward(h, np.array(P[max(0, i - 1)]), np.array(P[min(len(P) - 1, i + 1)])) * .12) for i, p in enumerate(P)]
    for P in (GM.SH1, GM.SH2, GM.SHA, GM.SH3, GM.SH4, GM.SH5 + GM.SHR[1:] + GM.SH6[1:]): cope(P); rail_(h, inr(P), y=g + .14)
    wall(GM.SH2, -3., g - .1); wall(GM.SH3, -3., g - .1)
    # 쌓은 돌 물가
    def rocks(P, w=9., y1=-2.4):
        for a, b in zip(P, P[1:]):
            a, b = np.array(a), np.array(b); L = math.dist(a, b); n = outward(h, a, b); q2(G_, [V(a[0], g - .2, a[1]), V(b[0], g - .2, b[1]), V(b[0] + n[0] * w, y1, b[1] + n[1] * w), V(a[0] + n[0] * w, y1, a[1] + n[1] * w)], M("#65645e", "rubble"))
            for _ in range(int(L * 4.2)):
                u, v = rg.random(), rg.random() ** .85; p = a + (b - a) * u + n * (.5 + (w - .5) * v); yy = g - .15 - (g - y1) * (.04 + .96 * v)
                if yy > -1.4 and h.sea.contains(Point(*p)): rock(h, p, yy, .42 + .45 * rg.random(), rg, v >= .42)
    rocks(GM.SH1, 11.); rocks(GM.SH5, 8.); rocks(GM.SH6, 9.)
    # 층층 돌 물가: 다리 남쪽(다섯 단)
    def tiers(P, n, w, hh, c="#a9a595"):
        for a, b in zip(P, P[1:]):
            a, b = np.array(a), np.array(b); nn = outward(h, a, b)
            for k in range(n):
                y_ = g - .35 - hh * k; p0, p1, p2, p3 = a + nn * w * k, b + nn * w * k, b + nn * w * (k + 1), a + nn * w * (k + 1); cc = M(shade(H(c), .05 * k + (.18 if y_ < -1. else 0)), "ashlar"); q2(G_, [V(p0[0], y_, p0[1]), V(p1[0], y_, p1[1]), V(p2[0], y_, p2[1]), V(p3[0], y_, p3[1])], cc); q2(G_, [V(p3[0], y_ - hh - .02, p3[1]), V(p2[0], y_ - hh - .02, p2[1]), V(p2[0], y_, p2[1]), V(p3[0], y_, p3[1])], cc)
    tiers(smooth_(GM.SH4[1:]), 5, 1.0, .52)
    # 둥근 계단 물가: 등대 기둥(조명탑) 둘레의 반원 계단과 아래 걷는 단, 바깥 물막이 벽
    B = Pg(GM.BULGE + GM.SHA[::-1]).buffer(0); lo = g - .95; cx, cz = GM.AMC
    for gq in polys(B):
        for t in shapely.constrained_delaunay_triangles(gq).geoms: v = np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]; G_.tri(*[V(a[0], lo, a[1]) for a in v], M("#b3afa3", "stucco"))
    wall(GM.BULGE, -3., lo + .1); rail_(h, GM.BULGE[1:-1], y=lo + .05, wave=False)
    for k in range(5):
        r = 3.2 + 1.25 * k; y_ = g - .17 * (k + .2); d = Point(cx, cz).buffer(r, 20).intersection(B)
        for gq in polys(d):
            for t in shapely.constrained_delaunay_triangles(gq).geoms: v = np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]; G_.tri(*[V(a[0], y_, a[1]) for a in v], M(("#a59e8c", "#b3ad9c")[k % 2], "stucco"))
        arc = [p for p in Point(cx, cz).buffer(r, 20).exterior.coords if B.buffer(.05).contains(Point(p))]
        arc and [q2(G_, [V(a[0], y_ - .2, a[1]), V(b[0], y_ - .2, b[1]), V(b[0], y_, b[1]), V(a[0], y_, a[1])], M("#8f8979", "stucco")) for a, b in zip(arc, arc[1:]) if math.dist(a, b) < 1.5]
    x, z = GM.MAST; f = Fr((x, z), np.array((1., 0.))); f.box(G_, -1., 1., g - .4, g + .7, -1., 1., M("#cfccc2", "stucco"), skip=""); cone_(D, x, z, g + .7, .22, .13, 11.5, PL("#b9bdbc"), n=12); [f.box(D, -.95 + .5 * k, -.6 + .5 * k, g + 11.9, g + 12.35, -.35, .05, PL("#c9cdcd"), skip="") for k in range(4)]; W.fences += [[round(x, 2), round(z, 2), 1.3, round(g - .5, 2), round(g + 3, 2)]]
    # 남쪽 둥근 물가 마당(주차장 아래): 반원 단 셋과 바깥 벽
    cx, cz = GM.RPC; C_ = lambda r: Point(cx, cz).buffer(r, 30).intersection(h.sea).intersection(Pg([(-870, 742), (-765, 742), (-765, 800), (-870, 800)])); RS = [(19., g - .45, "#b8b3a5")] + [(21.2 + 2.25 * k, g - .8 - .4 * k, ("#a9a595", "#9f9b8b")[k % 2]) for k in range(6)]
    for k, (r, y_, c) in enumerate(RS):
        ring = C_(r).difference(Point(cx, cz).buffer(RS[k - 1][0] - .05, 30)) if k else C_(r)
        for gq in polys(ring):
            for t in shapely.constrained_delaunay_triangles(gq).geoms: v = np.array(shapely.geometry.polygon.orient(t, -1).exterior.coords)[:3]; G_.tri(*[V(a[0], y_, a[1]) for a in v], M(shade(H(c), .16 if y_ < -1.3 else 0), "ashlar" if k else "stucco"))
        arc = [p for p in Point(cx, cz).buffer(r, 30).exterior.coords if C_(r + .2).buffer(.05).contains(Point(p))]; [q2(G_, [V(a[0], y_ - (1.4 if k == 6 else .42), a[1]), V(b[0], y_ - (1.4 if k == 6 else .42), b[1]), V(b[0], y_, b[1]), V(a[0], y_, a[1])], M(shade(H("#a39f90"), .1 if y_ < -1.3 else 0), "ashlar")) for a, b in zip(arc, arc[1:]) if math.dist(a, b) < 3.2]
def smooth_(P): return GM.smooth(P, 3)
def deckring(h, x, z, r0, r1, a0, a1, y, c, n=40):
    """나무 마루 고리"""
    G_ = h.W.G; T = np.linspace(a0, a1, max(3, int(n * abs(a1 - a0) / 6.2832) + 1)); p = lambda r, a: (x + r * math.cos(a), z + r * math.sin(a)); g = float(h.gy(x, z))
    for i, (a, b) in enumerate(zip(T, T[1:])): q = [p(r0, a), p(r1, a), p(r1, b), p(r0, b)]; v = [V(u[0], g + y, u[1]) for u in q]; v = v if np.cross(v[1] - v[0], v[2] - v[0])[1] > 0 else v[::-1]; G_.quad(*v, M(c[i % len(c)], "hwood")); o = [V(p(r1, a)[0], g - .1, p(r1, a)[1]), V(p(r1, b)[0], g - .1, p(r1, b)[1]), V(p(r1, b)[0], g + y, p(r1, b)[1]), V(p(r1, a)[0], g + y, p(r1, a)[1])]; [G_.quad(*(o if k else o[::-1]), M("#6a4f3a", "hwood")) for k in (0, 1)]
WD = ("#7d5f48", "#86674e", "#755843")
def pergola(h, x, z, r, H_=2.9):
    """둥근 나무 정자: 잿빛 쇠 기둥과 부챗살 지붕 살, 안쪽 둥근 걸상"""
    D = h.W.D; g = float(h.gy(x, z)); st = PL("#a9adac"); wd = PL("#8a6a50"); n = 16 if r > 4 else 12; P = lambda a, q: (x + q * math.cos(a), z + q * math.sin(a))
    for k in range(n):
        a = 6.2832 * k / n; p, q = P(a, r), P(a, r * .34)
        if k % 2 == 0: cone_(D, *p, g, .07, .06, H_, st, n=8); h.W.fences.append([round(p[0], 2), round(p[1], 2), .12, round(g - .3, 2), round(g + 3, 2)])
        D.beam(V(*(p[0] + .5 * math.cos(a), g + H_, p[1] + .5 * math.sin(a))), V(q[0], g + H_ + .5, q[1]), .07, .13, st)
    for e, yy in ((1., H_), (.68, H_ + .25), (.36, H_ + .48)): [D.beam(V(*(lambda p: (p[0], g + yy, p[1]))(P(6.2832 * k / 24, r * e))), V(*(lambda p: (p[0], g + yy, p[1]))(P(6.2832 * (k + 1) / 24, r * e))), .08, .1, st if e != .68 else wd) for k in range(24)]
def yard(h):
    W, G_, D = h.W, h.W.G, h.W.D; gy = lambda x, z: float(h.gy(x, z)); sm = lambda c, m="plain": M(c, m)
    # 파란 표지: V 자로 팬 두꺼운 판에 박물관 이름
    x, z = GM.SIGN; g = gy(x, z); f = Fr((x, z), np.array((math.cos(.28), math.sin(.28))) * -1.); bl = sm("#1f6fc4"); w, H_, d = 1.45, 2.5, .45
    for s_ in (-1, 1): z0, z1 = -d, d; q = [(s_ * w, 0.), (0., 0.), (0., H_ * .62), (s_ * w * .55, H_), (s_ * w, H_)]; n_ = len(q); [[G_.tri(*(v if k else v[::-1]), bl) for k in (0, 1)] for zz in (z0, z1) for i in range(1, n_ - 1) for v in ([f.p(q[0][0], g + q[0][1], zz), f.p(q[i][0], g + q[i][1], zz), f.p(q[i + 1][0], g + q[i + 1][1], zz)],)]; [[G_.quad(*(v if k else v[::-1]), sm("#1a5fac")) for k in (0, 1)] for i in range(n_) if i != 1 for v in ([f.p(q[i][0], g + q[i][1], z0), f.p(q[(i + 1) % n_][0], g + q[(i + 1) % n_][1], z0), f.p(q[(i + 1) % n_][0], g + q[(i + 1) % n_][1], z1), f.p(q[i][0], g + q[i][1], z1)],)]
    for f_ in (f, Fr(f.o, -f.t, -f.n)): W.sign(f_, 0, g + 1.12, d + .02, 1.7, .5, "국립인천", ("#1f6fc4", "#eef4fa"), bare=True); W.sign(f_, 0, g + .72, d + .02, 2.1, .5, "해양박물관", ("#1f6fc4", "#eef4fa"), bare=True)
    P4 = [f.uv(*v) for v in ((-w, d), (w, d), (w, -d), (-w, -d))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .5, g + 2) for i in range(4)]
    # 자전거 세우는 초록 고리 줄
    a, b = np.array(GM.BIKE[0]), np.array(GM.BIKE[1]); L = math.dist(a, b); t = (b - a) / L; n = np.array((-t[1], t[0])); m = int(L / .8)
    for k in range(m + 1):
        c = a + t * k * L / m; g = gy(*c); p = lambda u, y: V(c[0] + n[0] * u, g + y, c[1] + n[1] * u); S_ = [p(-.75, 0), p(-.75, .55), p(-.45, .78), p(.45, .78), p(.75, .55), p(.75, 0)]; [D.beam(u, v, .05, .05, PL("#2f8f86")) for u, v in zip(S_, S_[1:])]
    fence_(h, tuple(a), tuple(b), Y - .3, Y + 1)
    # 물놀이 못: 낮은 턱과 분수 꼭지(물이 잔잔한 철)
    pl = Pg(GM.POOL); r = np.array(pl.exterior.coords); [D.beam(V(p[0], Y + .03, p[1]), V(q[0], Y + .03, q[1]), .22, .1, PL("#cfccc2")) for p, q in zip(r, r[1:])]; rg = np.random.default_rng(4)
    for c in h.scatter(pl, 3.6, 5, .8)[:16]: k = int(rg.random() * 4); x, z = c; g = Y - .06; cone_(D, x, z, g, .16, .05, .5 + .4 * rg.random(), PL(("#e0a83a", "#d85a4a", "#eceae4", "#5fb04a")[k]), n=10); ball3(D, x, g + .7, z, .14, ("#f0d04a", "#e88a7a", "#f2f4f2", "#8fd06a")[k], 1., 10, 6)
    # 둥근 나무 정자와 마루 길
    x, z, r = GM.RD1; deckring(h, x, z, 3.0, 5.7, 0, 6.2832, .32, WD); deckring(h, x, z, 0., 3.0, 0, 6.2832, .06, ("#a7a39a", "#b0aca2")); pergola(h, x, z, 2.9, 3.1); [deckring(h, x, z, 5.8 + .7 * k, 6.4 + .7 * k, 2.6, 5.4, .18 - .06 * k, ("#b5b0a4", "#aaa598")) for k in range(3)]; x2, z2, r2 = GM.RD2; deckring(h, x2, z2, 0., 3.4, 0, 6.2832, .32, WD); pergola(h, x2, z2, 3.0, 2.8)
    A_ = np.array(GM.ARC); S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(A_, axis=0).T))]; T_ = np.gradient(A_, axis=0); T_ /= np.hypot(*T_.T)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]; g = Y; [G_.quad(*(lambda v: v if np.cross(v[1] - v[0], v[2] - v[0])[1] > 0 else v[::-1])([V(p[0], g + .3, p[1]) for p in (A_[i] - N_[i] * 1.5, A_[i] + N_[i] * 1.5, A_[i + 1] + N_[i + 1] * 1.5, A_[i + 1] - N_[i + 1] * 1.5)]), M(WD[i % 3], "hwood")) for i in range(len(A_) - 1)]
    for s_ in (-1, 1): e = [A_[i] + N_[i] * 1.5 * s_ for i in range(len(A_))]; [[G_.quad(*(v if k else v[::-1]), M("#6a4f3a", "hwood")) for k in (0, 1)] for p, q in zip(e, e[1:]) for v in ([V(p[0], g - .1, p[1]), V(q[0], g - .1, q[1]), V(q[0], g + .3, q[1]), V(p[0], g + .3, p[1])],)]
    u = .6
    while u < S_[-1]:                                                                                             # 마루 길을 덮은 활꼴 쇠 틀
        c = np.array([np.interp(u, S_, A_[:, k]) for k in (0, 1)]); nn = np.array([np.interp(u, S_, N_[:, k]) for k in (0, 1)]); Q_ = [V(c[0] + nn[0] * 1.75 * math.cos(a), Y + .2 + 2.9 * math.sin(a) ** .8, c[1] + nn[1] * 1.75 * math.cos(a)) for a in np.linspace(0, math.pi, 11)]; [D.beam(p, q, .07, .07, PL("#e3e5e3")) for p, q in zip(Q_, Q_[1:])]; u += 1.25
    fn = GM._z5; x, z = GM.D(505, 190); [G_.quad(*(lambda v: v if np.cross(v[1] - v[0], v[2] - v[0])[1] > 0 else v[::-1])([V(*(lambda p: (p[0], Y + .22, p[1]))(GM.D(456 + rr * math.cos(a), 300 + rr * math.sin(a)))) for rr, a in ((92, a0), (142, a0), (142, a1), (92, a1))]), M(WD[i % 3], "hwood")) for i, (a0, a1) in enumerate((lambda T: list(zip(T, T[1:])))(np.linspace(-1.28, -.62, 15)))]
    for c, yaw in ((GM.M(845, 195), 1.5), (GM.M(852, 248), 1.5), (GM.M(790, 128), .4), (GM.M(806, 128), .4)): seat(h, c, yaw)
    for c in ((GM.M(888, 380)), (GM.M(1075, 420)), (GM.M(1080, 560)), (GM.M(1330, 470)), GM.S(840, 405), GM.S(1010, 470), GM.S(1180, 520), GM.S(1290, 450), GM.M(690, 300), GM.S(690, 150), GM.M(960, 300)): lampM(h, *c)
    # 물놀이 못 둘레의 낮은 산울타리
    hd = [GM._z5((178, 38), (270, 30), (318, 72), (395, 60)), GM._z5((500, 28), (530, 45), (556, 72))]
    for q in hd: h.shrubs([tuple(np.array(a) + (np.array(b) - a) * k / 9 + (.4 * math.sin(k * 7.), .4 * math.cos(k * 5.))) for a, b in zip(q, q[1:]) for k in range(9)], r=(.5, .85))
def lampM(h, x, z):
    """마당 가로등: 곧은 잿빛 기둥 끝에 납작한 등"""
    D = h.W.D; g = float(h.gy(x, z)); cone_(D, x, z, g, .11, .06, 5.6, PL("#8f9699"), n=10); f = Fr((x, z), np.array((1., 0.))); f.box(D, -.1, .95, g + 5.5, g + 5.6, -.12, .12, PL("#7d8487"), skip=""); h.W.lamps.append([round(float(v), 2) for v in f.p(.6, g + 5.4, 0)]); h.W.fences.append([round(float(x), 2), round(float(z), 2), .16, round(g - .3, 2), round(g + 3, 2)])
def bridge(h):
    """월미빛등대로 가는 다리: 계단 다섯 단, 붉은 밤빛 널 바닥, 흰 난간과 청록 판, 남동쪽 콘크리트 경사로"""
    W, G_, D = h.W, h.W.G, h.W.D; b0 = [np.array(q) for q in GM.BR0]; ca, cb = (b0[0] + b0[1]) / 2, (b0[2] + b0[3]) / 2; t = (np.array(GM.BRG[1]) - GM.BRG[0]); t /= np.hypot(*t); n = np.array((-t[1], t[0])); hb = .78; WN = M("#7a4434", "hwood"); WN2 = M("#6b3a2c", "hwood"); wd = GM.BW / 2; f = Fr(tuple(ca), n if n[0] > 0 else -n, t); g = Y
    for k in range(5): f.box(G_, -2.95, 2.95, g - .3, g + hb * (k + 1) / 5, .34 * k, .34 * (k + 1) + .02 if k < 4 else 7.4, WN if k % 2 else WN2, skip="")
    o = ca + t * 7.4; ln = float((np.array(GM.LHT) - o) @ t) - 4.6; f2 = Fr(tuple(o), f.t, t); pl_ = M("#6c5950", "hwood"); pl2 = M("#77635a", "hwood"); stn = M("#a8a294", "ashlar"); sN = 1 if f.t[0] < 0 else -1                                   # sN: 등대를 보고 오른쪽(북서쪽)
    f2.box(G_, -wd, wd, g + hb - .3, g + hb, 0, ln, pl_, skip=""); f2.box(G_, -wd - .15, wd + .15, -4., g + hb - .28, .8, ln + .2, stn, skip=""); U0 = 16.
    lo_, hi_ = sorted((sN * .2, sN * (wd - .25))); f2.box(G_, lo_, hi_, g + hb - .1, g + hb + .17, U0, ln, pl2, skip="d"); lo2, hi2 = sorted((sN * .62, sN * (wd - .25))); f2.box(G_, lo2, hi2, g + hb - .1, g + hb + .34, U0 + .4, ln, pl2, skip="d")      # 오른쪽은 두 단 높은 마루
    for u in np.arange(.3, ln, .42): f2.box(D, -wd, wd, g + hb, g + hb + .008, u, u + .03, PL("#43342c"), skip="d")
    for s_ in (-1, 1):
        m = int(ln / 2.1); gl = s_ == sN; top = lambda u: g + hb + (.34 if gl and u > U0 + .4 else 0.)
        for k in range(m + 1): u = ln * k / m; D.beam(f2.p(s_ * (wd + .02), g + hb - .2, u), f2.p(s_ * (wd - .1), top(u) + 1.18, u), .08, .14, PL("#dfe3e4"))
        for yy, w_, c in ((1.2, .1, "#b9bfc1"), (.98, .045, "#dfe3e4"), (.78, .045, "#dfe3e4"), (.2, .045, "#dfe3e4")):
            for u0, u1 in ((0, U0 + .4), (U0 + .4, ln)): D.beam(f2.p(s_ * (wd - .1), top(u0 + .01 if u0 else 0) + yy if u0 else g + hb + yy, u0), f2.p(s_ * (wd - .1), (top(ln) if u0 else g + hb) + yy, u1), w_, w_, PL(c))
        for k in range(m): u0, u1 = ln * k / m + .12, ln * (k + 1) / m - .12; (k % 4 < 2 or not gl) and f2.box(D, s_ * (wd - .08) - .02, s_ * (wd - .08) + .02, top(u0) + .26, top(u0) + .74, u0, u1, PL("#a9d2cf" if gl else "#c3dcd9"), skip="")
        fence_(h, f2.uv(s_ * (wd - .12), 0), f2.uv(s_ * (wd - .12), ln), g - .5, g + 2.6)
        [D.beam(f.p(s_ * 2.9, g + yy + .1, .1), f.p(s_ * 2.9, g + hb + yy, 1.7), .05, .05, PL("#4a3a34")) for yy in (.5, .95)]; [D.beam(f.p(s_ * 2.9, g + hb + yy, 1.7), f.p(s_ * 2.9, g + hb + yy, 7.4), .05, .05, PL("#4a3a34")) for yy in (.5, .95)]; [D.beam(f.p(s_ * 2.9, g + hb * min(1, u / 1.7), u), f.p(s_ * 2.9, g + hb * min(1, u / 1.7) + .97, u), .07, .07, PL("#4a3a34")) for u in (.1, 1.7, 3.1, 4.5, 5.9, 7.3)]; fence_(h, f.uv(s_ * 2.9, .0), f.uv(s_ * 2.9, 5.0 if s_ > 0 else 7.4), g - .5, g + 2.2)
    for k in range(4): c = f2.uv(-sN * (wd - .45), 20. + 24 * k); h.W.lamps.append([round(c[0], 2), round(g + hb + 1.3, 2), round(c[1], 2)])
    light(h, f2, ln, g + hb)
    # 경사로: 콘크리트 벽 사이로 두 번 꺾어 올라요
    R_ = [np.array(q) for q in GM.RAMP]; tr = (R_[1] - R_[0]) / math.dist(R_[0], R_[1]); nr = (R_[3] - R_[0]) / math.dist(R_[3], R_[0]); L = math.dist(R_[0], R_[1]); wr = math.dist(R_[3], R_[0]) / 2; cn = M("#bdbab0", "stucco"); pt = lambda u, v: R_[0] + tr * u + nr * v
    def slab(u0, u1, v0, v1, y0, y1): q = [pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)]; yy = [y0, y1, y1, y0]; v_ = [V(p[0], g + y, p[1]) for p, y in zip(q, yy)]; G_.quad(*(v_ if np.cross(v_[1] - v_[0], v_[2] - v_[0])[1] > 0 else v_[::-1]), cn)
    slab(1.2, L - 1.6, 0, wr, 0.02, hb / 2); slab(L - 1.6, L, 0, 2 * wr, hb / 2, hb / 2); slab(.0, L - 1.6, wr, 2 * wr, hb, hb / 2); slab(-.2, 1.2, 0, wr, .02, .02)
    for (u0, v0), (u1, v1), y0, y1 in (((1.2, 0.), (L, 0.), .5, hb / 2 + .5), ((L, 0.), (L, 2 * wr), hb / 2 + .5, hb / 2 + .5), ((L, 2 * wr), (0., 2 * wr), hb / 2 + .5, hb + .4), ((1.2, wr), (L - 1.6, wr), hb + .2, hb / 2 + .3)):
        a, b = pt(u0, v0), pt(u1, v1); l = math.dist(a, b); fr = Fr(tuple((a + b) / 2), (b - a) / l); q = lambda s_, z_: [fr.p(-l / 2, g - .5, z_), fr.p(l / 2, g - .5, z_), fr.p(l / 2, g + y1, z_), fr.p(-l / 2, g + y0, z_)]; [G_.quad(*(q(0, z_) if r else q(0, z_)[::-1]), cn) for z_ in (-.1, .1) for r in (0, 1)]; top = [fr.p(-l / 2, g + y0, -.1), fr.p(l / 2, g + y1, -.1), fr.p(l / 2, g + y1, .1), fr.p(-l / 2, g + y0, .1)]; [G_.quad(*(top if r else top[::-1]), cn) for r in (0, 1)]; [D.beam(fr.p(-l / 2, g + y0 + e, 0), fr.p(l / 2, g + y1 + e, 0), .05, .05, PL("#9aa0a0")) for e in (.35, .7)]; [D.beam(fr.p(-l / 2 + l * k / 6, g + y0 + (y1 - y0) * k / 6, 0), fr.p(-l / 2 + l * k / 6, g + y0 + (y1 - y0) * k / 6 + .7, 0), .05, .05, PL("#9aa0a0")) for k in range(7)]; fence_(h, tuple(a), tuple(b), g - .5, g + 2.2)
def light(h, f, ln, yd):
    """월미빛등대(인천항 갑문 북방파제 등대): 돛단배 모양 — 붉은 밤빛 배, 둥글게 감싼 흰 돛 넷, 둥근 난간 마루와 검은 유리 등실, 흰 둥근 지붕, 배의 키 (2026년 사진들)"""
    W, G_, D = h.W, h.W.G, h.W.D; wh = M("#eef0f0", "plain"); stn = M("#b3aea2", "stucco"); w = 4.9; f.box(G_, -w, w, -4., yd - .02, ln - .02, ln + 9.4, M("#a39d90", "ashlar"), top=stn, skip=""); c = np.array(f.uv(0, ln + 5.2)); x, z = c; P4 = [f.uv(*v) for v in ((-w + .2, ln), (-w + .2, ln + 9.2), (w - .2, ln + 9.2), (w - .2, ln))]; rc = ("#eceeee", "#3f7fb8")
    for a, b in list(zip(P4, P4[1:])) + [(P4[0], f.uv(-GM.BW / 2, ln)), (f.uv(GM.BW / 2, ln), P4[3])]:
        a, b = np.array(a), np.array(b); L = math.dist(a, b); m = max(1, round(L / 1.6)); [D.beam(V(a[0], yd + yy, a[1]), V(b[0], yd + yy, b[1]), .05, .05, PL(rc[0])) for yy in (.4, .75, 1.1)]; [D.beam(V(*(lambda q: (q[0], yd - .05, q[1]))(a + (b - a) * k / m)), V(*(lambda q: (q[0], yd + 1.12, q[1]))(a + (b - a) * k / m)), .07, .07, PL(rc[k % 2])) for k in range(m + 1)]; fence_(h, tuple(a), tuple(b), yd - .8, yd + 1.4)
    az = math.radians(-22.); ax = np.array((math.sin(az), -math.cos(az))); ay = np.array((-ax[1], ax[0])); PT = lambda u, v, y: V(x + ax[0] * u + ay[0] * v, yd + y, z + ax[1] * u + ay[1] * v)
    U = np.linspace(-1, 1, 15); hw = lambda u: 1.95 * (1 - abs(u) ** (2.2 if u > 0 else 5.)) ** .8 if abs(u) < 1 else 0.; Ln = lambda u: 3.9 * u + (.5 if u > .99 else 0); ty = lambda u: 1.55 + .75 * max(0, u) ** 2.2 + .25 * max(0, -u) ** 3
    for s_ in (-1, 1):
        for a, b in zip(U, U[1:]):
            for y0, y1, k0, k1, col in ((0., .75, .62, .8, "#2f6fb0"), (.75, 1.0, .8, .87, "#e9ecec"), (1.0, None, .87, 1., "#6a2024")): q = [PT(Ln(a) * (.86 + .14 * k0), s_ * hw(a) * k0, y0), PT(Ln(b) * (.86 + .14 * k0), s_ * hw(b) * k0, y0), PT(Ln(b) * (.86 + .14 * k1), s_ * hw(b) * k1, y1 or ty(b)), PT(Ln(a) * (.86 + .14 * k1), s_ * hw(a) * k1, y1 or ty(a))]; [G_.quad(*(q if k else q[::-1]), M(col, "plain")) for k in (0, 1)]
    for a, b in zip(U, U[1:]): q = [PT(Ln(a), -hw(a), ty(a) - .12), PT(Ln(b), -hw(b), ty(b) - .12), PT(Ln(b), hw(b), ty(b) - .12), PT(Ln(a), hw(a), ty(a) - .12)]; [G_.quad(*(q if k else q[::-1]), M("#8a6a50", "hwood")) for k in (0, 1)]
    cone_(G_, x, z, yd + 1.3, .62, .6, 8.2, wh, n=16); TT = np.linspace(0, 1, 11); rr = lambda t: .98 + 1.1 * (1 - t) ** 1.9 + .12 * math.sin(t * 3.1)
    for k in range(4):                                                                                            # 돛 넷: 아래가 벌어지고 위로 모여요
        am = az + math.pi / 4 + k * math.pi / 2; wa = lambda t: .60 - .16 * math.sin(t * 3.1)
        for t0, t1 in zip(TT, TT[1:]):
            A = np.linspace(-1, 1, 7)
            for p0, p1 in zip(A, A[1:]):
                if t0 < .18 and abs((p0 + p1) / 2) < .34: continue                                                # 돛 아랫단의 아치
                Q_ = lambda t, e: V(x + rr(t) * math.sin(am + wa(t) * e), yd + 1.45 + 8.0 * t, z - rr(t) * math.cos(am + wa(t) * e)); q = [Q_(t0, p0), Q_(t0, p1), Q_(t1, p1), Q_(t1, p0)]; [G_.quad(*(q if r else q[::-1]), wh) for r in (0, 1)]
    cone_(G_, x, z, yd + 9.3, 1.1, 1.75, .35, wh, n=24); cone_(G_, x, z, yd + 9.65, 1.78, 1.78, .16, wh, n=24); bk = PL("#26292c")
    for k in range(20): a, b = k * .31416, (k + 1) * .31416; P = lambda q, y: V(x + 1.68 * math.cos(q), yd + y, z + 1.68 * math.sin(q)); D.beam(P(a, 9.8), P(a, 10.75), .035, .035, bk); [D.beam(P(a, y), P(b, y), .035, .035, bk) for y in (10.3, 10.75)]
    cone_(G_, x, z, yd + 9.8, .78, .78, .5, wh, n=16); cone_(G_, x, z, yd + 10.3, .7, .7, 1.15, M("#2a3136", "plain"), n=12); [D.beam(V(x + .72 * math.cos(a), yd + 10.3, z + .72 * math.sin(a)), V(x + .72 * math.cos(a), yd + 11.45, z + .72 * math.sin(a)), .05, .05, PL("#eef0f0")) for a in np.arange(0, 6.28, .7854)]; cone_(G_, x, z, yd + 11.45, .92, .88, .16, wh, n=20); [cone_(G_, x, z, yd + 11.61 + .2 * k, .84 * math.cos(k * .36), .84 * math.cos((k + 1) * .36), .2, wh, n=20) for k in range(4)]; cone_(D, x, z, yd + 12.4, .1, .03, 1.1, PL("#c9cdce"), n=8); W.lamps.append([round(float(x), 2), round(yd + 10.9, 2), round(float(z), 2)])
    wn = np.array((-f.n[0], -f.n[1])) * .93 + np.array((f.t[0], f.t[1])) * .36 * (1 if f.t[0] < 0 else -1); wn /= np.hypot(*wn); wf = Fr(tuple(c + wn * 1.72), np.array((-wn[1], wn[0]))); gd = PL("#8a6224"); y = yd + 4.9; P = lambda a, r: wf.p(r * math.cos(a), y + r * math.sin(a), .12)                # 배의 키
    [D.beam(P(k * .3927, .72), P((k + 1) * .3927, .72), .11, .11, gd) for k in range(16)]; [D.beam(P(k * .7854, .0), P(k * .7854, 1.02), .07, .07, gd) for k in range(8)]; [D.beam(P(k * .3927, .16), P((k + 1) * .3927, .16), .1, .1, gd) for k in range(16)]; T = [(x + 3.9 * ax[0] * u + 2.0 * ay[0] * v, z + 3.9 * ax[1] * u + 2.0 * ay[1] * v) for u, v in ((-1, -.8), (.55, -1), (1.1, 0), (.55, 1), (-1, .8))]; [fence_(h, T[i], T[(i + 1) % 5], yd - .5, yd + 2.5) for i in range(5)]
def trees(h):
    """잔디의 어린나무들(버팀목을 댄 것은 사진에서 센 자리)"""
    W = h.W; T = [(GM._z5(q)[0], hh, k) for q, hh, k in (((300, 205), 3.5, "zelkova"), ((330, 180), 3.9, "zelkova"), ((352, 212), 3.3, "zelkova"), ((470, 165), 3.7, "zelkova"), ((492, 190), 3.4, "zelkova"), ((455, 200), 3.8, "zelkova"), ((520, 150), 3.2, "zelkova"), ((125, 90), 3.5, "zelkova"), ((150, 120), 3.3, "zelkova"), ((118, 130), 3.7, "zelkova"), ((180, 100), 3.4, "zelkova"), ((125, 300), 3.1, "zelkova"), ((205, 262), 2.9, "zelkova"))]
    T += [(GM.M(*q), hh, k) for q, hh, k in (((742, 90), 3.6, "pine"), ((765, 175), 3.4, "pine"), ((700, 210), 3.5, "pine"), ((690, 285), 3.3, "pine"), ((742, 262), 3.6, "pine"), ((960, 130), 3.8, "zelkova"), ((955, 215), 4.2, "zelkova"), ((980, 240), 3.9, "zelkova"))]
    T += [(GM._z3(q)[0], hh, k) for q, hh, k in (((140, 262), 3.0, "pine"), ((220, 276), 3.2, "pine"), ((270, 255), 3.0, "pine"), ((335, 262), 3.3, "pine"), ((440, 240), 3.6, "zelkova"), ((500, 245), 3.4, "zelkova"), ((560, 225), 3.6, "zelkova"), ((500, 320), 3.4, "zelkova"), ((545, 345), 3.5, "zelkova"))]
    for (x, z), hh, k in T: tree_mark(W.G, x, float(h.gy(x, z)) - .05, z, hh, k, post=False); W.fences.append([round(x, 2), round(z, 2), .22, 0, 3])
    h.shrubs([GM._z3(q)[0] for q in ((390, 292), (395, 286), (400, 293), (230, 292), (160, 268), (640, 162), (655, 160), (668, 160))], r=(.5, .9)); x, z, r = GM.BUSH; h.shrubs([(x + r * .7 * math.cos(a) * q, z + r * .5 * math.sin(a) * q) for a in np.arange(0, 6.28, .7) for q in (.45, 1.)], r=(.6, 1.0))
def folks(h):
    """나들이 온 사람들(선 사람은 화면에서 걸어 다녀요)"""
    rg = np.random.default_rng(33); V_ = h.__dict__.setdefault("vendors", []); pk = lambda a: a[int(rg.random() * len(a))]; TP, PT, HR, SK = ("#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#c9514a", "#2a9d8f", "#eceae4", "#3a4a5f"), ("#2e3440", "#3a3f4b", "#4a4e69", "#264653", "#8a7a64"), ("#1f1c1a", "#2a221d", "#3d2b20"), ("#e8b88f", "#d9a27a", "#f0c6a0")
    def put(x, z, k): st = pk(("short", "long", "pony", "bun", "short")); V_.append([0, round(x, 2), round(float(h.gy(x, z)), 2), round(z, 2), round(6.28 * float(rg.random()), 3), round(k, 3), "0_0", pk(TP), pk(PT), pk(HR), pk(SK), st, int(rg.random() < .6), int(st != "short" and rg.random() < .35), None, None, 0, None, None, None])
    for c, n in ((GM.M(850, 120), 2), (GM.M(870, 260), 3), (GM.M(920, 380), 2), (GM.M(930, 470), 2), (GM.M(1090, 400), 2), (GM.M(1120, 560), 2), (GM.M(960, 640), 3), (GM.S(900, 440), 3), (GM.S(1060, 452), 2), (GM.S(1000, 530), 2), (GM.S(1210, 520), 2), (GM.M(640, 380), 2), (GM.S(880, 300), 3), (GM.S(930, 250), 2), (GM.M(1290, 450), 2), (GM.Q(905, 350), 1)):
        for k in range(n): put(c[0] + .9 * k, c[1] + .5 * math.sin(k * 2.), .74 if k == 2 else .94 + .1 * float(rg.random()))
    [h.W.lines.append([*(round(float(v), 2) for v in p), a, L]) for p, a, L in ((GM.M(870, 200), 1.45, 34.), (GM.M(920, 420), 1.5, 30.), (GM.S(1050, 455), .05, 40.), (GM.S(905, 270), .6, 16.))]
