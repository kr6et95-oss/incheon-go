"""구역 월미도 남쪽: 월미테마파크와 그 앞 월미문화로, 학무대와 바닷가 잔디·방파제 길 — 월미도 장면(원점 월미공원역). (2027-01-02)
자리: 카카오맵 하늘사진(가장 큰 확대)에서 쟀어요(±50 cm). 높이와 앞모습: 월미로 거리사진(2025년 7월)과 문화로 쪽 사진들.
어림한 것: 문화로 쪽 1층 가게의 안과 이름 모르는 간판(비워 둠), 놀이기구의 잔 장식, 방파제 난간, 마당 바닥의 무늬. 그림 간판의 캐릭터와 회사 표지는 옮기지 않았어요."""
from dapdong_w35ws import *
import wolmi_park_geo as GW
from wolmi_park_geo import A as GA, B as GB, C as GC
ZONE = [tuple(q) for q in GW.ZONE]; GONE = [([tuple(q) for q in Point(-915.5, 485.2).buffer(1.0, 4).exterior.coords], [(-916.5, 484., .45), (-914.5, 484., .45), (-915.5, 486.5, .45)])]; WH, YE = "#e6e5df", "#e2b81c"; Y0 = .28; SITY = .46
PIERS = (); OVER = []                                                      # 바다열차 길은 wolmi_stn 이 새로 놓아요(기둥 자리는 wolmi_mus_geo.PIER)
CTL = [(x, z, Y0) for x in np.arange(-990, -770, 20.) for z in np.arange(450, 660, 20.) if not (z > 600 and x > -800)] + [(x, z, Y0 - .07) for x in (-800., -785., -770.) for z in (612., 630., 650.)]
def circ(c, r, n=28): return Point(*c).buffer(r, n // 4)
def build():
    import wolmi_park_b as WB, wolmi_park_r as WR
    h = Hand("wpark", ZONE, CTL, seed=1501, join="wolmi_park"); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p).buffer(0), **kw)
    sea = Pg([(-990, 470)] + GW.SEA + [(-990, 660)]).buffer(0); sea = sea.difference(circ(GW.STAGE[:2], GW.STAGE[2], 40)); land = Z.difference(sea); rim = Pg(GW.SEA + GW.RIM[::-1]).buffer(0); W.seaZ = sea.intersection(Z); park = Pg(GW.PARK).buffer(0)
    h.used = h.used.union(W.seaZ)                                                                              # 바다 쪽은 바닥을 깔지 않아요(비탈은 revet 이 그려요)
    A("conc", rim, col="#b9ab97", mat="stucco", lift=.05); [A("lawn", Pg(q).buffer(0), col="#86994c", mat="turf", lift=.02) for q in GW.LAWN]
    A("stone", circ(GW.STAGE[:2], GW.STAGE[2]), col="#c9c9c4", mat="stucco", lift=.03); A("stone", Pg(GW.GRAN).buffer(0), col="#a3a8ab", mat="stucco", lift=.0)
    A("lot", Pg([GB(*q) for q in ((520, 170), (572, 170), (586, 330), (600, 440), (612, 500), (604, 505), (600, 450), (590, 440), (545, 440), (524, 440))]), col="#a19f99", mat="asph2", lift=.0)
    A("sett", Pg([GB(*q) for q in ((928, 380), (928, 310), (988, 304), (1004, 340), (1008, 474), (893, 560), (741, 574), (712, 497), (802, 490), (800, 384))]), col="#a77c6e", mat="stucco", lift=.0)
    A("turfmat", Pg([GB(*q) for q in ((986, 168), (1012, 176), (1010, 300), (1014, 420), (1016, 472), (1008, 474), (1004, 340), (988, 304))]), col="#5f9a78", mat="stucco", lift=.0)
    A("stone", park, col="#bdbbb3", mat="stucco", lift=.0); A("lot", Pg(GW.LOT).buffer(0), col="#8a8a86", mat="asph", lift=.0)
    hedge = Pg([GA(*q) for q in ((842, 428), (1078, 500), (1200, 530), (1262, 540), (1215, 500))]).buffer(0); A("lawn", hedge, col="#7f8a4c", mat="turf", lift=.06, walk=False)
    side = Pg(GW.WALLE + [GC(1222, 300), GC(1240, 330)] + GW.CURB[::-1]).buffer(0).union(Pg([GB(1131, 543)] + GW.CURB[4:] + [GC(1230, 345), GC(1222, 300), GC(1180, 205), GC(1200, 120)]).buffer(0)); A("walk", side.difference(Pg(GW.LOT)), col="#c3c1ba", mat="stucco", lift=.06)
    strip = lambda p, q: Pg(p + q[::-1]).buffer(0); A("road", strip(GW.CW, GW.EK), col="#7f7d77", mat="asph", lift=-.15); A("walk", strip(GW.EK, GW.EV), col="#c6c3bb", mat="slab", lift=.02); A("lawn", strip(GW.EV, GW.EP), col="#7f9148", mat="turf", lift=.03, walk=False); A("wblock", strip(GW.EP, GW.EZ), col="#a6a7a5", mat="bpave", lift=-.07); h.kerbed(("walk",), ("road",)); [h.crossing(*GB(*q), r) for q, r in (((1152, 568), 3.0), ((1149, 504), 2.6))]
    A("sett", Z.difference(h.used), col="#b1aea7", mat="stucco", lift=.0); marks(h); road(h); h.bake(); seams(h); revet(h); WB.houses(h); WR.rides(h); street(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.12, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2, join_style=2), c, trim=False, **k)
    for k in range(13): x0, x1 = 948 + 13.6 * k, 938 + 13.6 * k; y_ = 548 - .8 * k; x0 < 1120 and LN([GB(x0 + 8, y_ + 2), GB(x1 + 16, y_ + 34)], .1)
    for k in range(14): py = 232 + 15.3 * k; LN([GB(532, py), GB(574 + .06 * (py - 232), py)], .1, "#d3d2cb")
    for px, py, r in ((640, 300, .34), (655, 480, .34), (632, 150, .34), (600, 690, .3)): P_(Point(*GB(px, py)).buffer(r, 10), "#6a6a66", lift=.01, trim=False)
class Flat:
    """길바닥에 눕힌 글씨 틀: u 는 읽는 오른쪽, v 는 글자 위쪽(차가 나아가는 쪽)"""
    def __init__(s, h, c, up): s.h, s.c, s.u = h, np.array(c, float), np.array(up, float) / np.hypot(*up); s.r = np.array((-s.u[1], s.u[0]))
    def p(s, x, y, z): q = s.c + s.r * x + s.u * y; return V(q[0], float(s.h.gy(*q)) - .15 + .02 + z, q[1])
def road(h):
    """월미로 찻길: 노란 가운데 줄, 양쪽 세우는 칸, 노란 횡단보도, 남쪽의 버스 칸과 빨간 봉 (거리사진 두 곳과 하늘사진)"""
    from shapely.ops import substring; P_, D = h.paint, h.W.D; CW = LineString(GW.CW); S = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(GW.CW), axis=0).T))]; of = lambda d: LineString(GW.east(GW.CW, d)); at_z = lambda z: float(np.interp(z, [q[1] for q in GW.CW], S)); k_ = lambda s: GW.WR(s) / 12.5
    def pt(s, d): a = np.array(CW.interpolate(s).coords[0]); b = np.array(CW.interpolate(min(CW.length, s + .4)).coords[0]) if s < CW.length - .5 else a + (a - np.array(CW.interpolate(s - .4).coords[0])); t = (b - a) / np.hypot(*(b - a)); n = np.array((t[1], -t[0])); n = n if n[0] > 0 else -n; return a + n * d, t, n
    def line(d, z0, z1, c=WH, w=.13, dash=None): q = [pt(s, d(s) if callable(d) else d)[0] for s in np.linspace(at_z(z0), at_z(z1), max(2, int(abs(z1 - z0) / 2.5)))]; P_(LineString(q), c, w=w, dash=dash, trim=False)
    mid = lambda s: 6.25 * k_(s); ZC = 567.4                                                                  # 횡단보도 가운데
    line(mid, 471, ZC - 3.4, YE, .15); [line(lambda s, e=e: mid(s) + e, ZC + 3.4, 606.5, YE, .13) for e in (-.14, .14)]; line(2.05, 486, ZC - 5, WH); line(lambda s: GW.WR(s) - 2.4, 486, ZC - 5, WH); [line(lambda s, e=e: mid(s) + e, 616.5, 630, YE, .13) for e in (-.14, .14)]; line(lambda s: GW.WR(s) - 2.3, ZC + 5, 606, WH); line(3.2, ZC + 5, 606, WH, .12, (3., 3.)); line(.42, ZC + 4, 606, YE, .12)
    for z in np.arange(489, ZC - 5, 6.1):
        for a, b in ((.45, 2.05), (None, None)): s = at_z(z); W_ = GW.WR(s); a, b = (a, b) if a else (W_ - 2.4, W_ - .45); P_(LineString([pt(s, a)[0], pt(s, b)[0]]), WH, w=.12, trim=False)
    s0 = at_z(ZC); W_ = GW.WR(s0)
    for k in range(13): d = .55 + .92 * k; d < W_ - .7 and P_(Pg([pt(s0 - 2.1, d)[0], pt(s0 - 2.1, d + .46)[0], pt(s0 + 2.1, d + .46)[0], pt(s0 + 2.1, d)[0]]), "#e6c93a", trim=False)
    for e, lo, hi in ((-3.3, None, 1), (3.3, 1, None)): m = mid(s0); P_(LineString([pt(s0 + e, .4 if lo is None else m + .2)[0], pt(s0 + e, m - .2 if lo is None else W_ - .4)[0]]), WH, w=.3, trim=False)
    s1 = at_z(611.5); W1 = GW.WR(s1)
    for k in range(13): d = .5 + .9 * k; d < W1 - .7 and P_(Pg([pt(s1 - 2.6, d)[0], pt(s1 - 2.6, d + .46)[0], pt(s1 + 2.6, d + .46)[0], pt(s1 + 2.6, d)[0]]), WH, trim=False)
    for e, lo, hi in ((-4.6, .4, mid(s1) - .2), (4.6, mid(s1) + .2, W1 - .4)): P_(LineString([pt(s1 + e, lo)[0], pt(s1 + e, hi)[0]]), WH, w=.35, trim=False)
    c, t, n = pt(at_z(583.5), 4.4); P_(Pg([c - t * 2.2, c + n * .65, c + t * 2.2, c - n * .65]).difference(Pg([c - t * 1.6, c + n * .42, c + t * 1.6, c - n * .42])), WH, trim=False)
    from paeru_china6 import wtext
    for z, d, tx, w, hh in ((604., lambda s: GW.WR(s) - 1.25, "버스", 1.5, 2.6), (583., lambda s: mid(s) + 1.7, "30", 1.5, 2.2), (585.8, lambda s: mid(s) + 1.7, "생활도로", 2.3, 1.1)): s = at_z(z); c, t, n = pt(s, d(s)); wtext(D, Flat(h, c, -t), 0, 0, 0, w, hh, tx, WH, .002)
    c, t, n = pt(at_z(583.), mid(at_z(583.)) + 1.7); P_(Point(*c).buffer(1.25, 12).difference(Point(*c).buffer(1.12, 12)), WH, trim=False)
    for z in np.arange(590, 605.5, 2.1): c, t, n = pt(at_z(z), mid(at_z(z))); y = float(h.gy(*c)) - .15; cone_(D, c[0], c[1], y, .13, .11, .05, PL("#2a2c2e"), n=10); [cone_(D, c[0], c[1], y + .05 + .1 * k, .045, .045, .1, PL(("#e0442a", "#f2f2ee")[k % 3 == 2]), n=8) for k in range(7)]
    rg = np.random.default_rng(6); CL = ("#1f2226", "#e9ebec", "#8f9498", "#2c2f34", "#dfe1e3", "#3a3d42", "#f0f1f1", "#5a6a7a")
    for z, e in [(z, 0) for z in (502., 508., 528.4, 534., 541., 546.8)] + [(z, 1) for z in (506., 521.4, 527., 533., 539.6, 545.6, 551.6, 557.6)]: s = at_z(z); c, t, n = pt(s, GW.WR(s) - 1.25 if e else 1.12); h.car(*c, math.atan2(-t[1], t[0]) + (math.pi if e else 0), "suv" if rg.random() < .4 else "sedan", CL[int(rg.random() * 8)])
    # 동쪽 보도: 벚나무 줄, 반구 돌, 하늘빛 가로등
    for k, z in enumerate(np.arange(475, 615, 8.2)):
        if abs(z - ZC) < 3.5: continue
        c, t, n = pt(at_z(z), GW.WR(at_z(z)) + 2.6); tree_mark(h.W.G, c[0], float(h.gy(*c)) - .05, c[1], 6.0 + .9 * math.sin(k * 2.3), "cherry", post=False); h.W.fences.append([round(float(c[0]), 2), round(float(c[1]), 2), .25, 0, 3])
    for z in (543.5, 545.3, 547.1, 548.9, 550.7, 552.5): c, t, n = pt(at_z(z), GW.WR(at_z(z)) + 1.98); y = float(h.gy(*c)) + .02; ball3(D, c[0], y, c[1], .42, "#c2ab8e", .8, 14, 8)
    for z in (488., 516., 545.9, 578., 606.): c, t, n = pt(at_z(z), GW.WR(at_z(z)) + 2.1); lampW(h, c[0], c[1], math.atan2(-n[1], -n[0]))
def seams(h):
    """문화로의 비스듬한 줄눈, 점박이 돌길의 흰 점(멀리서는 안 그려요)"""
    D = h.W.D; rg = np.random.default_rng(5); hh = lambda p, l: V(p[0], float(h.gy(*p)) + l, p[1]); J, K = PL("#94918a"), PL("#8b6155")
    def ln(a, b, w, c, l=.013):
        a, b = np.array(a), np.array(b); L = math.dist(a, b)
        if L < .05: return
        t = (b - a) / L; m = np.array([-t[1], t[0]]) * w / 2; D.quad(hh(a + m, l), hh(b + m, l), hh(b - m, l), hh(a - m, l), c)
    road = Pg(ZONE).difference(unary_union([Pg(GW.SEA + GW.RIM[::-1]).buffer(0), Pg(GW.GRAN).buffer(0), Pg(GW.PARK).buffer(0), Pg(GW.LOT).buffer(0), Pg(GW.SHOPS).buffer(.2), Pg(GW.SRES).buffer(.2), Pg(GW.SLOT).buffer(.2), Pg(GW.WC).buffer(.2), circ(GW.STAGE[:2], GW.STAGE[2])] + [Pg(q).buffer(0) for q in GW.LAWN])).intersection(Pg([GA(742, 330), GA(840, 330), GB(662, 66), GB(708, 497), GB(742, 578), GC(806, 150), GC(920, 312), GC(1000, 322), GC(1215, 306), GC(1290, 434), GC(930, 424), GC(765, 300), GC(650, 190), GB(620, 480), GB(590, 300), GB(576, 160)]).buffer(0)); road = road.buffer(-.1)
    for u, w, c, sp_ in (((.62, .785), .05, J, 1.5), ((-.785, .62), .04, J, 1.5)):
        u = np.array(u); n = np.array((-u[1], u[0]))
        for v in np.arange(-120, 120, sp_):
            g = LineString([tuple(np.array((-868., 560.)) + n * v - u * 130), tuple(np.array((-868., 560.)) + n * v + u * 130)]).intersection(road); [ln(s_.coords[0], s_.coords[-1], w, c) for s_ in getattr(g, "geoms", [g]) if s_.geom_type == "LineString" and s_.length > .4]
    gr = Pg(GW.GRAN).buffer(-.3); shapely.prepare(gr); b = gr.bounds
    for _ in range(2600):
        p = np.array((b[0] + (b[2] - b[0]) * rg.random(), b[1] + (b[3] - b[1]) * rg.random())); r = .05 + .05 * rg.random()
        if gr.contains(Point(*p)) and p[1] < 590: D.quad(hh(p + (-r, r), .006), hh(p + (r, r), .006), hh(p + (r, -r), .006), hh(p + (-r, -r), .006), PL("#cfd3d3"))
    pk = Pg([GB(*q) for q in ((928, 380), (928, 310), (988, 304), (1004, 340), (1008, 474), (893, 560), (741, 574), (712, 497), (802, 490), (800, 384))]).buffer(-.1)
    for u in ((1., 0.), (0., 1.)):
        u = np.array(u); n = np.array((-u[1], u[0]))
        for v in np.arange(-40, 40, .8): g = LineString([tuple(np.array((-862., 560.)) + n * v - u * 45), tuple(np.array((-862., 560.)) + n * v + u * 45)]).intersection(pk); [ln(s_.coords[0], s_.coords[-1], .03, K) for s_ in getattr(g, "geoms", [g]) if s_.geom_type == "LineString" and s_.length > .3]
def rock(h, p, yy, r, rg, wet):
    """윗면이 편평한 돌덩이 하나"""
    G_ = h.W.G; th, K_ = rg.random() * 6.3, 6; B_ = [np.array((p[0] + r * (.8 + .4 * rg.random()) * math.cos(th + k * 1.0472), p[1] + r * (.8 + .4 * rg.random()) * math.sin(th + k * 1.0472))) for k in range(K_)]; hh = r * (.5 + .3 * rg.random()); tl = (rg.random(2) - .5) * .35; T_ = [p + (q - p) * .66 for q in B_]; ty = [yy + hh + float(np.dot(q - p, tl)) for q in T_]
    c_ = M((("#6f6d66", "#64635d", "#7a776e", "#5b5b57", "#6a675f") if wet else ("#98948a", "#8a877e", "#a39e92", "#7f7c74", "#918a7c"))[int(rg.random() * 5)], "stone"); R_ = range(K_ - 1, -1, -1)
    for k in range(K_): i0, i1 = R_[k], R_[(k + 1) % K_]; G_.quad(V(B_[i0][0], yy - .25, B_[i0][1]), V(B_[i1][0], yy - .25, B_[i1][1]), V(T_[i1][0], ty[i1], T_[i1][1]), V(T_[i0][0], ty[i0], T_[i0][1]), c_)
    for k in range(1, K_ - 1): i0, i1, i2 = R_[0], R_[k], R_[k + 1]; G_.tri(V(T_[i0][0], ty[i0], T_[i0][1]), V(T_[i1][0], ty[i1], T_[i1][1]), V(T_[i2][0], ty[i2], T_[i2][1]), c_)
def revet(h):
    """방파제: 낮은 콘크리트 턱과 은빛 난간, 바다로 내려가는 쌓은 돌 비탈. 학무대가 나온 둥근 자리에는 난간을 두지 않아요"""
    W, G_, D = h.W, h.W.G, h.W.D; S = [np.array(q) for q in GW.SEA if 482 < q[1] < 592]; S = [np.array(GW.A(690, 322))] + S; rg = np.random.default_rng(11); S = [S[0]] + [q for q in S[1:] if q[1] > S[0][1] + .5]; cir = Point(*GW.STAGE[:2]).buffer(GW.STAGE[2], 24)
    pn = None
    for a, b in zip(S, S[1:]):
        L = math.dist(a, b); t = (b - a) / L; n = np.array([-t[1], t[0]]); n = n if n[0] < 0 else -n; w = 12.5; g = Y0 + .05
        if pn is not None and not cir.contains(Point(*a)): q = [V(a[0], g - .16, a[1]), V(a[0] + pn[0] * w, -2.4, a[1] + pn[1] * w), V(a[0] + n[0] * w, -2.4, a[1] + n[1] * w)]; G_.tri(*q, M("#6c6b65", "rubble")); G_.tri(*q[::-1], M("#6c6b65", "rubble"))      # 꺾인 자리에서 벌어진 부채꼴 틈
        pn = n
        for s_ in getattr(LineString([a, b]).difference(cir), "geoms", [LineString([a, b]).difference(cir)]):
            if s_.is_empty: continue
            p, r_ = np.array(s_.coords[0]), np.array(s_.coords[-1]); l = math.dist(p, r_); q = [V(p[0], g - .16, p[1]), V(r_[0], g - .16, r_[1]), V(r_[0] + n[0] * w, -2.4, r_[1] + n[1] * w), V(p[0] + n[0] * w, -2.4, p[1] + n[1] * w)]; [G_.quad(*(q if k else q[::-1]), M("#6c6b65", "rubble")) for k in (0, 1)]
            f = Fr(tuple((p + r_) / 2), t, n) if t[0] * n[1] - t[1] * n[0] > 0 else Fr(tuple((p + r_) / 2), -t, n); f.box(G_, -l / 2, l / 2, g - .6, g + .28, -.32, .05, M("#c3bfb5", "stucco"), skip=""); [D.beam(f.p(-l / 2, g + yy, -.14), f.p(l / 2, g + yy, -.14), .05, .05, PL("#b9bec0")) for yy in (.62, .86, 1.12)]; [D.beam(f.p(u, g + .28, -.14), f.p(u, g + 1.14, -.14), .06, .06, PL("#b9bec0")) for u in np.linspace(-l / 2, l / 2, max(2, round(l / 1.8) + 1))]; fence_(h, tuple(p - n * .1), tuple(r_ - n * .1), g - .6, g + 1.2)
        for _ in range(int(L * 5.6)):                                                                    # 쌓은 돌: 윗면이 편평한 덩이. 물가로 갈수록 젖어 짙어요
            u, v = rg.random(), rg.random() ** .85; p = a + (b - a) * u + n * (.5 + (w - .5) * v); yy = Y0 - .1 - (Y0 + 2.45) * (.04 + .96 * v); r = .42 + .48 * rg.random()
            if yy < -1.35 or math.dist(p, GW.STAGE[:2]) < GW.STAGE[2] + .9: continue
            rock(h, p, yy, r, rg, v >= .45)
    x, z, R = GW.STAGE; sea = Pg([(-1000, 440)] + GW.SEA + [(-1000, 690)]).buffer(0); N_ = 48; P_ = lambda k, r: np.array((x + r * math.cos(k * 2 * math.pi / N_), z + r * math.sin(k * 2 * math.pi / N_)))
    for k in range(N_):
        if not sea.contains(Point(*P_(k + .5, R + .3))): continue
        a, b, c, d = P_(k, R - .05), P_(k + 1, R - .05), P_(k + 1, R + 6.5), P_(k, R + 6.5); q = [V(a[0], -.55, a[1]), V(b[0], -.55, b[1]), V(c[0], -2.4, c[1]), V(d[0], -2.4, d[1])]; [G_.quad(*(q if r else q[::-1]), M("#65645e", "rubble")) for r in (0, 1)]
        for _ in range(4): r_ = R + .5 + 3.2 * rg.random(); s = P_(k + rg.random(), r_); rock(h, s, -.55 - 1.85 * (r_ - R) / 6.5 - .05, .45 + .4 * rg.random(), rg, r_ - R > 1.2)
def lampW(h, x, z, yaw=0.):
    """월미로·문화로의 하늘빛 꺾인 가로등"""
    D = h.W.D; g = float(h.gy(x, z)); f = Fr((x, z), np.array((math.cos(yaw), math.sin(yaw)))); bl = PL("#3fb0c8"); cone_(D, x, z, g, .12, .08, 5.0, PL("#cfd6d8"), n=12); P = [(0, 5.0), (.02, 6.4), (.12, 7.0), (.4, 7.45), (.9, 7.7), (1.9, 7.85)]; [D.beam(f.p(a, g + b, 0), f.p(c, g + e, 0), .13, .13, bl) for (a, b), (c, e) in zip(P, P[1:])]; D.beam(f.p(1.5, g + 7.74, 0), f.p(2.5, g + 7.86, 0), .26, .09, PL("#c9cfd2")); h.W.lamps.append([round(float(v), 2) for v in f.p(2.1, g + 7.6, 0)]); h.W.fences.append([round(float(x), 2), round(float(z), 2), .16, round(g - .3, 2), round(g + 3, 2)])
def square_tent(h, c, r, H=2.5):
    """흰 네모 그늘막: 기둥 넷, 처진 네 귀"""
    G_, D = h.W.G, h.W.D; x, z = c; g = float(h.gy(x, z)); n = 6
    for i in range(n):
        for j in range(n):
            q = [(u / n * 2 - 1, v / n * 2 - 1) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; yy = lambda u, v: g + H + .9 * (1 - max(abs(u), abs(v))) ** 1.3 - .25 * (abs(u) * abs(v)); P_ = [V(x + u * r * (1 - .12 * (1 - v * v)), yy(u, v), z + v * r * (1 - .12 * (1 - u * u))) for u, v in q]; [G_.quad(*(P_ if k else P_[::-1]), M("#eef0f0", "plain")) for k in (0, 1)]
    for a in (-1, 1):
        for b in (-1, 1): cone_(D, x + a * r * .96, z + b * r * .96, g, .05, .05, H - .2, PL("#c9cdcf"), n=8); h.W.fences.append([round(float(x + a * r * .96), 2), round(float(z + b * r * .96), 2), .1, round(g - .3, 2), round(g + 2, 2)])
def street(h):
    W, D = h.W, h.W.D; square_tent(h, GB(542, 200), 2.5)
    for x, z, hh_, r in GW.TREE: tree_mark(W.G, x, float(h.gy(x, z)) - .05, z, hh_, "zelkova", post=False); W.fences.append([round(x, 2), round(z, 2), .35, 0, 3])
    for px, py, up_, c in GW.CARS: h.car(*GB(px, py), math.pi / 2 if up_ else 0., "suv" if (px + py) % 3 == 0 else "sedan", c)
    for px, py, a in ((1106, 210, 0.), (1113, 330, 0.), (1124, 440, 0.), (1142, 530, 0.)): lampW(h, *GB(px, py), a)
    for px, py, a in ((583, 250, 0.), (604, 410, 0.), (636, 560, 0.), (700, 680, 0.)): lampW(h, *GB(px, py), a)
    hedge = [GA(*q) for q in ((855, 434), (930, 458), (1010, 482), (1100, 512), (1190, 532))]; h.shrubs([tuple(np.array(a) + (np.array(b) - a) * k / 9 + (.5 * math.sin(k * 7.), .6 * math.cos(k * 5.))) for a, b in zip(hedge, hedge[1:]) for k in range(9)], r=(.5, .9))
    B9 = (GB(470, 300), GB(432, 340), GB(420, 430), GB(440, 520), GB(470, 600), GB(395, 300), GB(345, 420), GB(300, 510), GB(262, 590)); yb = math.atan2(-4., -10.); [seat(h, c, yb) for c in B9]; folks(h, B9, yb)
    [W.lines.append([*(round(float(v), 2) for v in GB(*p)), a, L]) for p, a, L in (((640, 260), 1.52, 40.), ((665, 480), 1.25, 30.), ((380, 400), 2.03, 44.), ((960, 400), 1.57, 16.), ((820, 515), .0, 14.))]
def folks(h, B9, yb):
    """나들이 온 사람들: 걸상에 바다를 보고 앉은 사람과 서성이는 사람(선 사람은 화면에서 걸어 다녀요)"""
    rg = np.random.default_rng(21); V_ = h.__dict__.setdefault("vendors", []); pk = lambda a: a[int(rg.random() * len(a))]; TP, PT, HR, SK = ("#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#c9514a", "#2a9d8f", "#eceae4", "#3a4a5f"), ("#2e3440", "#3a3f4b", "#4a4e69", "#264653", "#8a7a64"), ("#1f1c1a", "#2a221d", "#3d2b20"), ("#e8b88f", "#d9a27a", "#f0c6a0")
    def put(sit, x, y, z, yaw, k): st = pk(("short", "long", "pony", "bun", "short")); V_.append([sit, round(x, 2), round(y, 2), round(z, 2), round(yaw, 3), round(k, 3), "0_0", pk(TP), pk(PT), pk(HR), pk(SK), st, int(rg.random() < .6), int(st != "short" and rg.random() < .35), None, None, 0, None, None, None])
    t = np.array((math.cos(yb + math.pi / 2), math.sin(yb + math.pi / 2)))
    for i, a in ((1, -.4), (1, .4), (3, .0), (6, -.38), (6, .42), (7, .1)): p = np.array(B9[i]) + t * a; put(1, p[0], SEATY(h, B9[i]), p[1], math.atan2(-math.sin(yb), math.cos(yb)), .96 if a > -.39 else .78)
    for px, py, n in ((625, 150, 2), (648, 220, 2), (640, 300, 3), (652, 380, 2), (668, 470, 2), (690, 560, 2), (760, 660, 2), (600, 90, 2), (450, 250, 2), (400, 330, 2), (350, 470, 2), (300, 590, 1), (480, 560, 2), (960, 330, 2), (985, 420, 3), (900, 515, 2), (830, 560, 2), (1005, 200, 2), (780, 520, 1)):
        for k in range(n): x, z = GB(px + 9 * k, py + 4 * math.sin(k * 2.)); put(0, x, float(h.gy(x, z)), z, 6.28 * float(rg.random()), .74 if k == 2 else .94 + .1 * float(rg.random()))
def SEATY(h, c): return float(h.gy(*c)) + SITY
def seat(h, c, yaw, L=1.6):
    """등받이 없는 돌·나무 걸상"""
    D = h.W.D; g = float(h.gy(*c)); f = Fr(c, np.array((math.cos(yaw + math.pi / 2), math.sin(yaw + math.pi / 2)))); [f.box(D, a - .14, a + .14, g, g + .4, -.2, .2, PL("#b5b2aa"), skip="") for a in (-L * .36, L * .36)]; [f.box(D, -L / 2, L / 2, g + .4, g + .46, -.24 + .125 * k, -.24 + .125 * k + .1, PL(("#8a6a4a", "#7d5f42")[k % 2]), skip="") for k in range(4)]; P4 = [f.uv(*v) for v in ((-L / 2, .26), (L / 2, .26), (L / 2, -.26), (-L / 2, -.26))]; [fence_(h, P4[i], P4[(i + 1) % 4], g - .3, g + .5) for i in range(4)]
