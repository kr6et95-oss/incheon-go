"""동인천역 북광장: 순환로와 버스 정류장 둘, 택시 분리섬, 가운데 화단(DONG♥GU), 광장 바닥, 길 건너(화도진로43번길) 가게 줄. (2026-12-31)

자리: 위성사진과 카카오 거리사진 두 곳(2025년 8월, 여러 방향). 정류장·말뚝·깃대·등·횡단보도·버스 칸은 두 사진의 카메라를 풀어 쟀어요.
거리사진: https://map.kakao.com/link/roadview/37.47615,126.63266 · https://map.kakao.com/link/roadview/37.47640,126.63245
어림한 것: 광장 북쪽 절반의 물건(위성사진으로 바닥만), 길 건너 가게의 1층과 낮은 집들, 바닥 그림(단순한 고리와 소용돌이로), 나무의 크기, 세워 둔 차.
비운 것: 현수막, 광고, 읽히지 않는 간판과 노선도. 걸어서 갈 수 있는 곳은 거리사진으로 확인한 정류장 둘레까지예요."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc
from glbkit import tagged, bush_mark
import baedari_n1_geo as G9
from baedari_n1_geo import CT, pol, arc, row, LD, LN, U, W_
ZONE = G9.zone(); OVER = []; GONE = []
Y0 = lambda x, z: .13 - .0012 * (x - 1240) + .0016 * max(0., -z - 160)
CTL = [(x, z, Y0(x, z)) for x in range(1190, 1392, 9) for z in range(-212, -34, 9)]
WH, YE, TAC = "#e9e7e0", "#dba92c", "#d3a63c"; un = unary_union
def checks(P, o, a, k):
    """광장 축을 따라 늘어선 바둑판의 한 색(칸 a m). k: 0/1"""
    o = np.array(o, float); b = P.bounds; n = int(math.hypot(b[2] - b[0], b[3] - b[1]) / a) + 2; c0 = np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]); i0, j0 = int(round((c0 - o) @ U / a)), int(round((c0 - o) @ W_ / a)); Q = []
    for i in range(i0 - n, i0 + n):
        for j in range(j0 - n, j0 + n):
            if (i + j) % 2 != k: continue
            c = o + U * a * i + W_ * a * j
            if abs(c[0] - c0[0]) > (b[2] - b[0]) / 2 + a * 2 or abs(c[1] - c0[1]) > (b[3] - b[1]) / 2 + a * 2: continue
            Q.append(Polygon([tuple(c + U * p + W_ * q) for p, q in ((0, 0), (a, 0), (a, a), (0, a))]))
    return un([q.buffer(.004, join_style=2) for q in Q]).intersection(P)
def joints(P, o, a, w=.17):
    """큰 바둑판 사이의 누런 줄눈"""
    o = np.array(o, float); c = np.array(P.centroid.coords[0]); L = 170; out = []
    for d, e in ((U, W_), (W_, U)):
        k0 = int(round((c - o) @ e / a))
        for k in range(k0 - 40, k0 + 40): p = o + e * a * k + d * ((c - o) @ d); out.append(LineString([tuple(p - d * L), tuple(p + d * L)]).buffer(w / 2, cap_style=2))
    return un(out).intersection(P)
def build():
    h = Hand("bn1", ZONE, CTL, seed=1905, join="baedari_n1", smooth=.3); Z = h.Z; A = h.add; C = Point(*CT)
    road = Pg(G9.KO + [(1352, -131), (1336, -145)]).intersection(Z); bed = C.buffer(G9.BED, quad_segs=24); isl = G9.ISL; road = road.difference(un([bed, isl]))
    A("soil", bed.buffer(-.16), col="#c3a787", lift=.22, walk=False); A("walk", bed, col="#c8c5bc", mat="stone", lift=.15); A("walk", isl, col="#b5aca0", mat="bpave", lift=.13)
    street = Pg([(1293.0, -49.4), (1296.6, -52.2), *[row(s, 9.2) for s in (8, 30, 60, 81)], (1372, -97), row(92, 5), row(90, .1), row(-.6, .1), (1296.0, -47.0)]).intersection(Z)
    A("road", road.buffer(.02), col="#73767a"); A("road", street.difference(road), col="#5f6266"); R = un([road, street])
    ring = un([C.buffer(G9.RO + 4.1, quad_segs=40).intersection(Pg([(1262, -108), (1255, -84), (1270, -60), (1296, -50), (1322, -66), (1330, -86), (1300, -94)])), Pg([(1286.5, -66.6), (1286.0, -57.6), (1293.2, -51.6), *[row(s, 9.2) for s in (4, 20, 31.5)], (1322.4, -86.0), (1319.6, -82.0)])]).intersection(Z)
    big = Pg(G9.BIGL + [(1290, -60), (1360, -60), (1390, -140), (1268, -220), (1206, -152)]).intersection(Z)
    ep = Pg(G9.EPL); A("wblock", ring.difference(ep), col="#a99a8b", mat="bpave", lift=.125)
    A("walk", ep, col="#b5806a", mat="bpave", lift=.125); A("wblock", big.intersection(Pg([(1296, -96), (1352, -146), (1392, -90), (1300, -50)])).difference(un([ep, ring])), col="#a8a49c", mat="bpave", lift=.125)
    e1, e2 = Pg(G9.EMB1), Pg(G9.EMB2); fr_ = un([e.buffer(5.4, join_style=2) for e in (e1, e2)]).intersection(big); [A("stone", e, col="#d5cbb5", mat="slab", lift=.127) for e in (e1, e2)]; A("stone", fr_, col="#8d8a82", mat="slab", lift=.125)
    pz = big.difference(un([ring, fr_, ep, R, bed, isl])); A("walk", big, col="#b5806a", mat="bpave", lift=.125); A("walk", Z.difference(h.used), col="#b3aba0", mat="slab", lift=.12)
    sm = Z.difference(un([big, ring, R])); o = G9.S(642, 336)
    # 바둑판: 광장은 3 m 칸(붉은 벽돌빛·회색, 누런 줄눈), 역 쪽은 1.6 m 칸(분홍·회색)
    N_ = dict(trim=False); ep = ep.difference(R)
    for P in (pz, ep): h.paint(checks(P, o, 3.0, 0), "#8f8a80", lift=.006, **N_); h.paint(joints(P, o, 3.0), "#cdb079", lift=.014, **N_)
    h.paint(checks(sm, (1240, -100), 1.6, 0), "#b7948a", lift=.006, **N_); h.paint(LineString(G9.BIGL[:2]).buffer(.35, cap_style=2), "#c3c0b8", lift=.021, **N_); h.paint(ep.difference(ep.buffer(-.45)), "#c3c0b8", lift=.021, **N_)
    emblems(h, e1, e2); marks(h, road, street); h.kerbed(("walk", "wblock", "stone"), ("road",), gutter=.42, up=.01, col="#b3b0a8")
    for p in (pol(133, G9.RO), pol(133, 19.6)): h.crossing(*p, 3.2)
    h.bake(); [shelter(h, *q) for q in (G9.SHW, G9.SHS)]; island(h); bedding(h); things(h); plaza_board(h); trees(h); rows(h); return h
def emblems(h, e1, e2):
    """밝은 네모판 둘: 풀빛 고리와 밤색 동그라미 / 물빛 소용돌이(모양은 단순하게)"""
    P = lambda g, c, lift: h.paint(g, c, lift=lift, trim=False); a = np.array(e1.centroid.coords[0]); q = lambda c, x, y: (c[0] + x, c[1] + y); gr, br, bl = "#93a58c", "#a5715f", "#8ea6ad"
    c1 = Point(*q(a, -3.0, 1.1)); g = c1.buffer(8.2).difference(Point(*q(a, -2.4, .6)).buffer(5.7)); dot = Point(*q(a, 3.6, -4.6)); P(g.difference(un([dot.buffer(4.9), LineString([q(a, -3, 1), q(a, -9, 9)]).buffer(.7)])), gr, lift=.012); P(dot.buffer(4.1), br, lift=.012); P(Pg([q(a, -7.4, 4.0), q(a, -3.4, 3.0), q(a, -1.6, 4.4), q(a, -4.6, 5.6)]), gr, lift=.013)
    b = np.array(e2.centroid.coords[0]); g = Point(*q(b, -.6, 0)).buffer(9.4).difference(Point(*q(b, 2.2, -1.6)).buffer(5.6)); cut = [LineString([q(b, 1, 5.2 + k * 1.9), q(b, 6, 3.6 + k * 1.6), q(b, 10.5, -1 + k * 1.2)]).buffer(.42) for k in range(3)]; P(g.difference(un([Pg([q(b, 3, -12), q(b, 12, -12), q(b, 12, 0), q(b, 6.4, -1)])] + cut)).intersection(e2.buffer(-.3)), bl, lift=.012)
def marks(h, road, street):
    P = h.paint; L = lambda q, w=.13, c=WH, d=None: P(LineString(q), c, w, d); inn = road.buffer(-.5)
    ow = arc(-92, -180, ([-180, -150, -120, -92], [27.4, 27.4, 26.8, 26.2]), 22) + arc(180, 22, 27.4, 40)[1:]; L(ow, .12)                      # 바깥 가장자리 흰 줄
    L(arc(-140, -182, 24.3), .14); L(arc(180, 148, 24.3), .14); L(arc(118, 40, 24.3), .14)                                                       # 버스 칸 안쪽 줄
    for a in (-141, -169.5, 163, 116, 79, 43): L([pol(a, 24.3), pol(a + (2 if a in (-141,) else 0), 27.35)], .13)
    for a in (-155, 176, 97, 61): c = np.array(pol(a, 25.85)); ftext(h, c, c - np.array(pol(a + 1, 25.85)), "버스", 2.1, 2.7)
    yo = [p for p in G9.IO]; L(LineString(yo).parallel_offset(.42, "right" if LineString(yo).parallel_offset(.42, "right").distance(Point(*CT)) > LineString(yo).distance(Point(*CT)) else "left").coords, .14, YE)
    ii = LineString(G9.II[2:-2]); a, b = ii.parallel_offset(.4, "left"), ii.parallel_offset(.4, "right"); P((a if a.distance(Point(*CT)) < b.distance(Point(*CT)) else b), YE, .14)
    P(Point(*CT).buffer(G9.BED + .62).difference(Point(*CT).buffer(G9.BED + .48)), YE, lift=.012);
    # 횡단보도(4번 출구 쪽 보도 → 분리섬), 화도진로 어귀 횡단보도와 정지선
    P(un([LineString([pol(a, 15.4), pol(a, 21.8)]).buffer(.21, cap_style=2) for a in np.arange(6, 280, 7.4)]).intersection(G9.ISL.buffer(-.16)), "#b0604c", lift=.008, trim=False)      # 분리섬의 붉은 벽돌 띠
    c, t = np.array(pol(133, 23.8)), np.array(pol(133, 1)) - CT; n = np.array([-t[1], t[0]])
    for k in range(7): v = -3.9 + 1.15 * k; P(Pg([c + t * v - n * 2.4, c + t * (v + .6) - n * 2.4, c + t * (v + .6) + n * 2.4, c + t * v + n * 2.4]), WH, lift=.02)
    a, b = np.array([1327.0, -131.6]), np.array([1341.4, -121.6]); d = (b - a) / np.linalg.norm(b - a); m = np.array([-d[1], d[0]])
    for k in range(int(np.linalg.norm(b - a) / 1.05)): p = a + d * 1.05 * k; [P(Pg([p + m * u, p + d * .55 + m * u, p + d * .55 + m * (u + 2.7), p + m * (u + 2.7)]).intersection(inn.buffer(.3)), WH, lift=.02) for u in (-3.2, .3)]
    # 두 갈래를 나누는 누런 빗금
    hz = Pg([G9.S(980, 320), G9.S(1053, 294), G9.S(1098, 288), G9.S(1200, 215), G9.S(1206, 222), G9.S(1106, 298), G9.S(1080, 326), G9.S(1044, 392), G9.S(1022, 356)]).intersection(inn); P(hz.boundary.buffer(.07), YE); P(un([LineString([(1296 + k * 1.3, -120), (1310 + k * 1.3, -80)]).buffer(.13) for k in range(-8, 44)]).intersection(hz), YE, lift=.012)
    L([row(3, 4.6), row(90, 4.6)], .12, YE)
def F_(a, b, out):
    a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
    if n @ (np.array(out, float) - a) < 0: n = -n
    t = np.array([n[1], -n[0]]); return Fr(tuple((a + b) / 2), t, n), math.dist(a, b)
def shelter(h, a, b):
    """긴 버스 정류장: 양 끝 유리방, 등받이 나무 의자가 있는 벤치 칸 둘, 가운데 통로. 짙은 회색 틀, 앞으로 나온 유리 지붕. 유리는 비쳐 보여요"""
    W, D, G = h.W, h.W.D, h.W.G; f, L = F_(a, b, CT); H = L / 2; g = min(h.gy(*f.uv(u, -1)) for u in (-H + .3, 0, H - .3)); dk, dk2, wd = PL("#4b5053"), PL("#3b3f42"), PL("#7c5138"); DP = 2.1; room, bay = 4.5, 4.3; gl, gf = tagged(PL("#9fbdc0"), 40), tagged(PL("#c9dcdc"), 100)
    P = [-H, -H + room, -H + room + bay, H - room - bay, H - room, H]
    bx = lambda x0, x1, y0, y1, z0, z1, c=dk, m=D, sk="": f.box(m, x0, x1, g + y0, g + y1, z0, z1, c, skip=sk)
    def pane(p, q, n, y0=.12, y1=2.34):                                                  # 비치는 유리 한 면: 살, 가운데 흐린 띠, 막는 줄
        p, q = np.array(p), np.array(q); h.PN.quad(f.p(p[0], g + y0, p[1]), f.p(q[0], g + y0, q[1]), f.p(q[0], g + y1, q[1]), f.p(p[0], g + y1, p[1]), gl); [h.PN.quad(f.p(p[0], g + u, p[1] + .006), f.p(q[0], g + u, q[1] + .006), f.p(q[0], g + v, q[1] + .006), f.p(p[0], g + v, p[1] + .006), gf) for u, v in ((1.0, 1.08), (1.42, 1.47))]
        for k in range(n + 1): r = p + (q - p) * k / n; bx(r[0] - .03, r[0] + .03, 0, y1, r[1] - .03, r[1] + .03)
        for y in (y0 - .06, y1 - .04): D.beam(f.p(p[0], g + y, p[1]), f.p(q[0], g + y, q[1]), .07, .08, dk)
        fence_(h, np.array(f.uv(*p)), np.array(f.uv(*q)), g - .4, g + 2.6)
    for x in P: [bx(x - .06, x + .06, -.1, 2.62, z - .06, z + .06) for z in (0, -DP)]; bx(x - .05, x + .05, 2.5, 2.62, -DP, 0)
    for x0, x1 in zip(P, P[1:]):
        if (x0, x1) != (P[2], P[3]): bx(x0, x1, 2.34, 2.5, -DP - .05, -DP + .05); pane((x0, -DP), (x1, -DP), max(2, round((x1 - x0) / 1.1)))
    for x0, x1, e, dr in ((P[0], P[1], P[0], P[1]), (P[4], P[5], P[5], P[4])):              # 유리방: 앞면 네 짝, 바깥 옆면. 안쪽 옆은 드나드는 문
        pane((x0, 0), (x1, 0), 4); bx(x0, x1, 2.34, 2.5, -.05, .05); pane((e, 0), (e, -DP), 2); [pane((dr, z0), (dr, z1), 1) for z0, z1 in ((-DP, -DP + .5), (-.5, 0))]; bx(dr - .05, dr + .05, 2.38, 2.5, -DP, 0)
        c0, c1 = x0 + .5, x1 - .5; bx(c0, c1, .42, .48, -DP + .15, -DP + .6, wd); [bx(u - .04, u + .04, 0, .42, -DP + .2, -DP + .55) for u in (c0 + .3, c1 - .3)]; W.fences.append([round(float(v), 2) for v in (*f.uv(c0, -DP + .4), *f.uv(c1, -DP + .4))] + [round(g - .4, 2), round(g + .9, 2)])
    for q, (x0, x1) in enumerate(((P[1], P[2]), (P[3], P[4]))):                          # 벤치 칸: 등받이 의자, 시간표 판, 밝은 광고판
        us = (x0 + .6, (x0 + x1) / 2 - .3, x1 - 1.2); bx(x0 + .35, x1 - .9, .42, .48, -1.55, -1.1, wd); bx(x0 + .35, x1 - .9, .68, .9, -1.62, -1.57, wd); [(bx(u - .03, u + .03, 0, .9, -1.62, -1.55), bx(u - .03, u + .03, 0, .42, -1.2, -1.12)) for u in us]
        bx(x0 + .5, x0 + 2.5, 1.15, 2.05, -DP + .06, -DP + .1, PL("#eef0f2")); bx(x0 + .5, x0 + 2.5, 1.93, 2.05, -DP + .1, -DP + .11, PL("#3e6fb0"), sk="b"); [bx(x0 + .6, x0 + 2.4, 1.2 + .075 * k, 1.225 + .075 * k, -DP + .1, -DP + .105, PL("#b9bfc6"), sk="b") for k in range(9)]; bx(x0 + .48, x0 + 2.52, 1.13, 2.07, -DP - .06, -DP - .03, dk2)
        if not q: bx(x1 - .98, x1 - .06, .5, 2.2, -.16, -.02, dk2); bx(x1 - .92, x1 - .12, .6, 2.1, -.02, -.01, tagged(PL("#e9edf0"), 89), sk="b"); bx(x1 - .92, x1 - .12, .6, 2.1, -.17, -.16, tagged(PL("#e9edf0"), 89), sk="f"); fence_(h, np.array(f.uv(x1 - .98, -.09)), np.array(f.uv(x1, -.09)), g - .4, g + 2.6)
        W.fences.append([round(float(v), 2) for v in (*f.uv(x0 + .5, -1.4), *f.uv(x1 - 1.05, -1.4))] + [round(g - .4, 2), round(g + .9, 2)])
    # 이마 띠와 이름, 유리 지붕(살대)
    bx(-H + room, H - room, 2.42, 2.66, -.05, .05, dk2); W.sign(f, 0, g + 2.54, .062, 2.6, .17, "동인천역북광장", ("#3b3f42", "#e6e9ea"), bare=True)
    h.PN.quad(f.p(-H - .3, g + 2.72, .75), f.p(H + .3, g + 2.72, .75), f.p(H + .3, g + 2.98, -DP - .55), f.p(-H - .3, g + 2.98, -DP - .55), tagged(PL("#7f999d"), 140))
    for u in np.arange(-H - .2, H + .3, .92): D.beam(f.p(u, g + 2.75, .78), f.p(u, g + 3.01, -DP - .57), .05, .05, dk)
    for z, y in ((.75, 2.72), (-DP - .55, 2.98), (-.9, 2.87)): D.beam(f.p(-H - .32, g + y, z), f.p(H + .32, g + y, z), .07, .07, dk)
    [D.beam(f.p(x, g + 2.6, z), f.p(x, g + (2.74 if z == 0 else 2.92), z), .06, .06, dk) for x in P for z in (0, -DP)]; [W.lamps.append([round(float(v), 2) for v in f.p(x, g + 2.4, -1.0)]) for x in (-H * .6, 0, H * .6)]
def wave(h, Q, y=1.0):
    """분리섬 난간: 은색 기둥 둘씩, 물결치는 가는 관 다섯 줄, 노란·풀빛 고리"""
    D = h.W.D; sv, bl = PL("#c3c9cc"), PL("#7f9db8"); l = LineString(Q); n = max(1, round(l.length / 2.3)); pt = lambda s: np.array(l.interpolate(s).coords[0]); st = l.length / n
    for i in range(n + 1):
        p = pt(i * st); t = pt(min(l.length, i * st + .2)) - pt(max(0, i * st - .2)); t /= np.linalg.norm(t); g = h.gy(*p); [cone_(D, *(p + t * e), g, .045, .045, y + .08, sv, n=8) for e in (-.09, .09)]
    for i in range(n):
        for k in range(5):
            y0 = .16 + .17 * k; m = 6; R_ = [(pt((i + j / m) * st), y0 + .07 * math.sin(math.pi * 2 * j / m + (0 if k % 2 else math.pi))) for j in range(m + 1)]
            for (p, u), (q, v) in zip(R_, R_[1:]): D.beam(V(p[0], h.gy(*p) + u, p[1]), V(q[0], h.gy(*q) + v, q[1]), .028, .028, bl if k == 4 else sv)
        p = pt((i + .5) * st); t = pt((i + .5) * st + .1) - p; t /= np.linalg.norm(t); g = h.gy(*p) + .5 + .16 * (i % 2); c = PL("#e2b42c" if i % 3 else "#6fae5a"); A_ = np.linspace(0, 2 * math.pi, 13); [D.beam(V(p[0] + t[0] * .13 * math.cos(a), g + .15 * math.sin(a), p[1] + t[1] * .13 * math.cos(a)), V(p[0] + t[0] * .13 * math.cos(b), g + .15 * math.sin(b), p[1] + t[1] * .13 * math.cos(b)), .045, .045, c) for a, b in zip(A_, A_[1:])]
    for a, b in zip(Q, Q[1:]): fence_(h, np.array(a), np.array(b), h.gy(*a) - .4, h.gy(*a) + 1.2)
def dlamp(h, x, z, sign=None):
    """접시 갓 갈색 가로등(4.2 m)"""
    D = h.W.D; g = h.gy(x, z); br = PL("#6e4a3a"); cone_(h.W.G, x, z, g, .085, .075, 3.9, br, n=10); cone_(D, x, z, g + 3.9, .05, .05, .22, PL("#d9dcdb"), n=8); cone_(D, x, z, g + 4.08, .12, .46, .09, PL("#c9cccb"), n=14); cone_(D, x, z, g + 4.17, .46, .10, .10, PL("#b9bcba"), n=14); cone_(D, x, z, g + 4.0, .13, .12, .09, tagged(PL("#fff0cf"), 89), n=10); h.W.lamps.append([round(x, 2), round(g + 4.05, 2), round(z, 2)]); h.W.fences.append([round(x, 2), round(z, 2), .16, round(g - .4, 2), round(g + 3, 2)])
    if sign: f = Fr((x, z), np.array(sign, float) / np.linalg.norm(sign)); [(f_.box(D, -.33, .33, g + 2.25, g + 3.35, .09, .13, PL("#1f2f63"), skip=""), h.W.sign(f_, 0, g + 3.0, .142, .5, .34, "심야", ("#1f2f63", "#ffffff"), bare=True), D.tri(*[f_.p(u, g + v, .142) for u, v in ((-.05, 2.45), (.14, 2.62), (-.05, 2.79))], PL("#f0c93a"))) for f_ in (f, Fr((x, z), -f.t, -f.n))]
def island(h):
    W, D, G = h.W, h.W.D, h.W.G; IO = LineString(G9.IO); q = IO.parallel_offset(.3, "left"); q2 = IO.parallel_offset(.3, "right"); q = q if q.distance(Point(*CT)) < q2.distance(Point(*CT)) else q2; Q = [tuple(p) for p in q.simplify(.05).coords]; ang = lambda p: math.degrees(math.atan2(p[1] - CT[1], p[0] - CT[0])) % 360
    seg = lambda a0, a1: [pol(a, float(np.interp(a, *zip(*sorted((ang(p), math.dist(p, CT)) for p in Q))))) for a in np.arange(a0, a1 + .1, 6)]
    wave(h, seg(140, 262)); wave(h, seg(24, 126))
    # 택시 승강장 작은 유리 정류장
    c = np.array([1310.0, -86.2]); t = np.array(pol(24, 1)) - CT; f = Fr(tuple(c), np.array([-t[1], t[0]]), t); g = h.gy(*c); dk = PL("#6b7073"); [f.box(D, x - .05, x + .05, g, g + 2.4, z - .05, z + .05, dk, skip="") for x in (-1.5, 1.5) for z in (-.6, .6)]; f.box(G, -1.75, 1.75, g + 2.4, g + 2.52, -.85, .85, M("#8f9b9e", "plain"), skip="")
    h.PN.quad(f.p(-1.5, g + .25, -.6), f.p(1.5, g + .25, -.6), f.p(1.5, g + 2.3, -.6), f.p(-1.5, g + 2.3, -.6), tagged(PL("#9fbdc0"), 46)); [f.box(D, x - .025, x + .025, g, g + 2.4, -.625, -.575, dk, skip="") for x in (-.5, .5)]; [f.box(D, -1.5, 1.5, g + v, g + v + .05, -.63, -.57, dk, skip="") for v in (.2, 2.28)]
    fence_(h, np.array(f.uv(-1.5, -.6)), np.array(f.uv(1.5, -.6)), g - .4, g + 2.6)
    f.box(D, -1.2, 1.2, g + .42, g + .48, -.5, -.1, PL("#8a5a3a"), skip="")
    [h.car(*pol(a, 14.4), math.pi / 2 - math.radians(a), k, c) for a, k, c in ((172, "sedan", "#e9ebec"), (150, "sedan", "#e9ebec"), (126, "sedan", "#b9bfc3"), (104, "sedan", "#e9ebec"), (82, "sedan", "#3f4346"))]
def letters(h, f, txt, x, y, hh, d, col, heart="#d8262e", kx=1., draw=True):
    """땅에 세운 두꺼운 입체 글자"""
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    D = h.W.G; u = x
    for ch in txt:
        if ch == "♥": t = np.linspace(0, 2 * math.pi, 41)[:-1]; g = Polygon(np.c_[16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)]); c = heart
        else:
            g = Polygon(); c = col
            for q in TextPath((0, 0), ch, size=100, prop=FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc")).to_polygons(closed_only=True): g = g.symmetric_difference(Polygon(q).buffer(0)) if len(q) > 3 else g
        b = g.bounds; k = hh / (b[3] - b[1]); g = shapely.affinity.affine_transform(g, [k * kx, 0, 0, k, u - b[0] * k * kx, y - b[1] * k]).simplify(.015); u += (b[2] - b[0]) * k * kx + .12
        if not draw: continue
        cc, sd = PL(c), shade(PL(c), .18)
        for p in polys(g):
            for tri in shapely.constrained_delaunay_triangles(p).geoms: v = list(tri.exterior.coords)[:3]; a_ = (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (v[1][1] - v[0][1]); v = v if a_ > 0 else v[::-1]; D.tri(*[f.p(*q, d) for q in v], cc); D.tri(*[f.p(*q, 0) for q in v[::-1]], cc)
            for r in [p.exterior, *p.interiors]:
                Q = list(r.coords); Q = Q if (r.is_ccw) == (r is p.exterior) else Q[::-1]
                for a, e in zip(Q, Q[1:]): D.quad(f.p(*a, d), f.p(*a, 0), f.p(*e, 0), f.p(*e, d), sd)
    return u
def bedding(h):
    """가운데 화단: 마사토 둔덕, 낮은 회양목 두 겹, 흰 입체 글자 DONG♥GU(동쪽을 봐요), 회전교차로 표지"""
    W, D, G = h.W, h.W.D, h.W.G; g0 = h.gy(*CT); n, m = 28, 7; hg = lambda r: g0 + .02 + .5 * max(0., 1 - (r / 9.0) ** 2); c = M("#c3a787", "stucco"); at = lambda r, a: V(CT[0] + r * math.cos(a), hg(r), CT[1] + r * math.sin(a))
    for j in range(m):
        for i in range(n): r0, r1 = 9.0 * j / m, 9.0 * (j + 1) / m; a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; G.quad(at(r1, a), at(r0, a), at(r0, b), at(r1, b), c) if j else G.tri(at(r1, a), at(0, a), at(r1, b), c)
    R = h.R
    for r, a0, a1, rr in ((10.3, 0, 360, .40), (9.65, 0, 360, .36), (6.4, 118, 246, .36), (5.8, 122, 242, .33), (6.2, -52, 48, .32)):
        for a in np.arange(a0, a1, math.degrees(.52 / r)): p = pol(a, r + R.u(-.05, .05)); bush_mark(D, p[0], hg(r) + .12, p[1], rr * R.u(.9, 1.08), "shrub", .82)
    f = Fr((CT[0] + 1.6, CT[1]), np.array([0., -1.]), np.array([1., 0.])); g = hg(2) - .1; kx = .72; L_ = letters(h, None, "DONG♥GU", 0, 0, 1.9, 0, "#ffffff", kx=kx, draw=False) - .12; f.box(G, -L_ / 2 - .3, L_ / 2 + .3, g, g + .5, -.35, .55, M("#d9d6cd", "stone"), skip="d"); letters(h, Fr(f.uv(-L_ / 2, 0), f.t, f.n), "DONG♥GU", 0, g + .47, 1.93, .34, "#f3f2ee", kx=kx); fence_(h, np.array(f.uv(-L_ / 2, 0)), np.array(f.uv(L_ / 2, 0)), g, g + 3)
    for a in (205, 25): x, z = pol(a, 10.9); y = h.gy(x, z); cone_(D, x, z, y, .035, .035, 2.5, PL("#8f9598"), n=8); t = np.array(pol(a, 1)) - CT; k = Fr((x, z), np.array([-t[1], t[0]]), t); [(disc(D, q, 0, y + 2.35, .33, .045, PL("#1f5fb4"), 18), [D.tri(*[q.p(.17 * math.cos(b) + u, y + 2.35 + .17 * math.sin(b) + v, .055) for u, v in ((.10 * math.cos(b + 1.57), .10 * math.sin(b + 1.57)), (-.07 * math.cos(b), -.07 * math.sin(b)), (.07 * math.cos(b), .07 * math.sin(b)))], PL("#ffffff")) for b in (.5, 2.6, 4.7)]) for q in (k, Fr((x, z), -k.t, -k.n))]
    for i in range(36): a, b = 10 * i, 10 * (i + 1); fence_(h, np.array(pol(a, 11.0)), np.array(pol(b, 11.0)), g0 - .5, g0 + 1.4)
def things(h):
    """연석을 따라 놓인 것: 노란 점자블록 두 줄, 초록 말뚝, 깃대, 가로등과 심야버스 표지, 관광안내도"""
    W, D, G = h.W, h.W.D, h.W.G; C = Point(*CT); tac = lambda r0, r1, a0, a1: Pg(arc(a0, a1, r0, 40) + arc(a1, a0, r1, 40)); RO = G9.RO
    for r0, r1 in ((RO + .35, RO + .75), (RO + 1.25, RO + 1.65)):
        for a0, a1 in ((-150, -212), (118, 44)): h.drape(tac(r0, r1, a0, a1).intersection(h.Z), .012, PL(TAC))
    for a, b, c in (((1262.6, -85.6), (1268.4, -79.6), 0), ((1274.6, -72.3), (1262.5, -76.4), 0)): h.drape(LineString([a, b]).buffer(.16, cap_style=2).intersection(h.Z), .012, PL(TAC))
    for x, z in G9.BOL: y = h.gy(x, z); cone_(D, x, z, y - .05, .13, .13, .92, PL("#2f6b58"), n=12); [cone_(D, x, z, y + v, .135, .135, .11, PL("#e2c02c"), n=12) for v in (.52, .72)]; cone_(D, x, z, y + .87, .13, .06, .06, PL("#2f6b58"), n=12); W.fences.append([round(x, 2), round(z, 2), .17, round(y - .3, 2), round(y + .95, 2)])
    for x, z in G9.FLAG: y = h.gy(x, z); cone_(G, x, z, y, .075, .05, 6.1, PL("#c9ced0"), n=10); cone_(D, x, z, y, .17, .17, .06, PL("#b5babc"), n=10); cone_(D, x, z, y + 6.1, .06, .02, .09, PL("#d9dcdc"), n=8); W.fences.append([round(x, 2), round(z, 2), .14, round(y - .3, 2), round(y + 3, 2)])
    for i, (x, z) in enumerate(G9.LAMP): dlamp(h, x, z, sign=((.98, .2) if i == 1 else None))
    # 관광안내도: 밤색 틀, 위의 검은 띠, 하늘빛 지도와 사진판(그림 없이)
    f = Fr((1265.6, -116.2), np.array([.62, -.785]), np.array([.785, .62])); y = h.gy(1265.6, -116.2); b, k = PL("#5a4334"), PL("#231f1e"); f.box(D, -1.75, -1.5, y, y + 2.2, -.12, .12, b, skip=""); f.box(D, .5, 1.6, y, y + .5, -.2, .2, b, skip=""); f.box(D, -1.8, 1.8, y + .45, y + 2.2, -.09, .09, b, skip=""); f.box(D, -1.7, 1.75, y + 1.86, y + 2.36, -.11, .13, k, skip="")
    for q in (f, Fr((1265.6, -116.2), -f.t, -f.n)): q.box(D, -1.35, .25, y + .75, y + 1.75, .09, .1, PL("#a9d3e6"), skip="b"); q.box(D, .4, 1.55, y + .75, y + 1.75, .09, .1, PL("#4a3a30"), skip="b"); [q.box(D, .48 + .37 * i, .8 + .37 * i, y + .82 + .3 * j, y + 1.06 + .3 * j, .1, .105, PL(("#8fa3a0", "#b5a68c", "#7d8f9b")[(i + j) % 3]), skip="b") for i in range(3) for j in range(3)]; W.sign(q, -.1, y + 2.1, .142, 1.5, .3, "관광안내도", ("#231f1e", "#ffffff"), bare=True)
    p, r = f.uv(-1.8, 0), f.uv(1.8, 0); fence_(h, np.array(p), np.array(r), y - .4, y + 2.4)
    [h.car(*row(s, d), math.atan2(-LD[1], LD[0]), k, c) for s, d, k, c in ((13.6, 7.9, "sedan", "#c9cdd0"), (19.8, 7.9, "suv", "#3f464b"), (26.4, 7.9, "sedan", "#eef0f0"), (33.0, 7.9, "van", "#e3e6e6"), (41.4, 7.9, "sedan", "#8f979c"), (49.0, 7.9, "suv", "#eceeee"), (58, 7.9, "sedan", "#2f3336"), (6.8, 1.5, "sedan", "#b5bbbf"), (24.6, 1.4, "sedan", "#dfe2e3"), (37.6, 1.4, "suv", "#5b6468"))]
def plaza_board(h):
    """광장 서쪽: 기와지붕을 얹은 큰 전광판(광장을 봐요)"""
    G, D = h.W.G, h.W.D; c = (1250.5, -97.2); f = Fr(c, np.array([-.684, -.73]), np.array([.73, -.684])); y = h.gy(*c); wd, bk, tl = PL("#4a3f3a"), PL("#1b1d20"), M("#3a3d42", "tiles")
    for x in (-3.9, 3.9): f.box(G, x - .28, x + .28, y - .2, y + 5.3, -.35, .35, wd, skip="d"); q = f.uv(x, 0); h.W.fences.append([round(q[0], 2), round(q[1], 2), .5, round(y - .4, 2), round(y + 3, 2)])
    f.box(G, -4.2, 4.2, y - .2, y + 1.0, -.45, .45, M("#6b6560", "stone"), skip="d"); f.box(G, -3.65, 3.65, y + 1.0, y + 5.0, -.25, .25, bk, skip=""); f.box(D, -3.4, 3.4, y + 1.25, y + 4.75, .25, .27, PL("#2c3642"), skip="b"); f.box(G, -4.6, 4.6, y + 5.0, y + 5.3, -.5, .5, PL("#6e4a36"), skip="")
    for s_ in (1, -1): q = [f.p(-5.1, y + 5.27, s_ * 1.25), f.p(5.1, y + 5.27, s_ * 1.25), f.p(4.6, y + 6.45, 0), f.p(-4.6, y + 6.45, 0)]; G.quad(*(q if s_ > 0 else q[::-1]), tl); G.quad(*[v - V(0, .12, 0) for v in (q[::-1] if s_ > 0 else q)], PL("#7a5240"))
    for s_ in (1, -1): q = [f.p(5.1 * s_, y + 5.27, 1.25), f.p(5.1 * s_, y + 5.27, -1.25), f.p(4.6 * s_, y + 6.45, 0)]; G.tri(*(q if s_ > 0 else q[::-1]), PL("#5a4438"))
    f.box(G, -4.7, 4.7, y + 6.38, y + 6.62, -.14, .14, PL("#2b2e32"), skip=""); fence_(h, np.array(f.uv(-4.2, 0)), np.array(f.uv(4.2, 0)), y - .4, y + 3)
def trees(h):
    for x, z, hh in G9.TREE:
        if h.Z.contains(Point(x, z)): h.tree(x, z, hh, "zelkova"); y = h.gy(x, z); h.W.fences.append([round(x, 2), round(z, 2), .25, round(y - .4, 2), round(y + 3, 2)])
def rows(h):
    import baedari_n1h as B9; B9.houses(h)
