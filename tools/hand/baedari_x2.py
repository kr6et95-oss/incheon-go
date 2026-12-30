"""배다리사거리의 서쪽(참외전로와 개항로가 만나는 큰 네거리)과 남서쪽 모퉁이 집들. (2026-12-30)

자리: 위성사진을 건물 자료에 맞춰 편 그림(1 m 안팎)과 거리사진 넷(2025년 7월, 2026년 8월)으로 길·횡단보도·보도·교통섬을 쟀어요.
높이: 거리사진의 눈높이로 쟀어요. 땅의 비탈은 옛 모형의 높이를 그대로 이었어요.
어림한 것: 휴먼캐슬아파트의 아래층(사진에 가려 짐작), 노란 집과 밤색 집의 옆·뒤, 교통섬의 나무 자리와 걸상, 신호등 팔의 길이, 주차한 차.
비운 것: 읽히지 않는 간판 글씨, 전화번호. 서쪽(개항로)과 북쪽 길가 집들은 아직 옛 모형 그대로예요."""
from cnkit import *
from paeru_jayu1 import fence_
from paeru_jayu2 import tw
from baedari_zones import Z3
from baedari_book import Pg, P, body
from baedari_x1 import disc, arrow, seg_
ZONE = Z3()
OVER = []
_h = [(1500, 265, 1.46), (1506, 271, 1.46), (1512, 277, 1.44), (1494, 271, 1.56), (1488, 277, 1.68), (1482, 283, 1.8), (1482, 295, 2.02), (1482, 307, 2.22), (1488, 313, 2.2), (1480, 322, 2.4), (1494, 313, 2.12), (1500, 313, 2.04), (1496, 298, 1.86), (1506, 301, 1.8), (1512, 301, 1.69), (1518, 295, 1.54), (1524, 301, 1.53), (1530, 307, 1.58), (1536, 313, 1.65), (1524, 313, 1.76), (1512, 313, 1.9), (1518, 321, 2.02), (1510, 319, 2.08), (1530, 319, 1.82), (1536, 325, 1.88), (1542, 331, 1.94), (1548, 331, 1.9), (1554, 335, 1.92), (1560, 340, 1.93), (1548, 343, 2.1), (1554, 349, 2.1), (1566, 349, 1.95), (1566, 356, 2.02), (1560, 356, 2.12), (1572, 361, 1.97), (1578, 370, 1.95), (1588, 372, 1.86), (1596, 370, 1.86), (1584, 379, 1.95), (1572, 373, 2.16), (1566, 373, 2.34), (1530, 331, 2.1), (1536, 341, 2.28), (1542, 349, 2.3), (1547, 355, 2.36), (1542, 361, 2.52), (1530, 349, 2.55), (1524, 334, 2.24), (1554, 373, 2.6), (1562, 388, 2.75), (1556, 400, 3.1), (1520, 343, 2.55), (1512, 331, 2.35)]
CTL = _h; GONE = []
WN = np.array([-.752, .659])                                                      # 철길 담에서 찻길 쪽
WL = lambda t, d=0.: tuple(np.array([1568.2, 336.4]) + np.array([.659, .752]) * t + WN * d)
KW = [(1481.4, 271.9), (1483.4, 274.6), (1486.0, 278.0), (1487.4, 281.2), (1487.7, 286.0), (1487.6, 292.0), (1487.2, 298.0), (1486.5, 303.0), (1485.5, 307.6), (1483.9, 311.6), (1480.6, 315.0), (1476.6, 317.0)]       # 서쪽 보도 가
ISL = [(1493.4, 289.6), (1494.8, 288.6), (1496.7, 289.6), (1500.6, 293.4), (1505.5, 299.1), (1505.9, 300.6), (1504.6, 302.3), (1500.6, 304.0), (1496.0, 306.4), (1493.4, 307.0), (1492.0, 305.4), (1491.7, 301.0), (1492.5, 294.4)]
KS1 = [(1478.4, 325.8), (1485.0, 323.4), (1492.0, 320.7), (1499.0, 318.2), (1503.6, 317.0), (1508.4, 316.6), (1513.5, 316.3), (1518.0, 316.9), (1522.3, 318.4), (1524.6, 320.4), (1526.6, 323.0), (1530.8, 326.8), (1537.0, 332.8), (1541.2, 337.6), (1544.7, 341.3), (1546.3, 343.4), (1546.0, 345.3), (1544.2, 347.6), (1541.6, 351.4)]      # 남서 보도(개항로 남쪽 → 참외전로 → 골목)
KS2 = [(1546.6, 357.0), (1548.6, 352.4), (1550.2, 350.3), (1552.0, 349.8), (1553.8, 350.9), (1556.7, 353.6), (1562.0, 359.3), (1567.0, 364.6), (1573.0, 371.2), (1579.0, 377.6), (1586.0, 385.0)]      # 골목 → 남쪽
CL = [(1541.6, 323.3), (1554.5, 338.5), (1566.0, 352.0), (1577.0, 363.8), (1590.0, 377.4), (1597.0, 384.6)]; CN = [(1509.6, 283.9), (1500.5, 273.3), (1490.5, 261.6)]
B12862 = [(1542.3, 360.0), (1550.0, 365.5), (1553.7, 359.5), (1547.1, 352.4)]; B12863 = [(1546.4, 363.0), (1538.4, 379.7), (1556.3, 387.5), (1548.0, 404.9), (1563.3, 412.1), (1568.4, 400.6), (1569.6, 399.1), (1571.7, 400.5), (1574.0, 396.5), (1572.8, 395.4), (1575.3, 392.5), (1574.9, 391.7), (1577.1, 389.9), (1552.0, 362.4), (1550.1, 365.7)]
APT = [(1541.5, 345.8), (1519.0, 337.0), (1514.2, 347.4), (1534.0, 359.6)]; COR = [(1510.8, 322.8), (1521.9, 325.1), (1521.2, 327.2), (1518.8, 330.3), (1516.6, 330.0), (1515.2, 336.0), (1512.0, 337.2)]; YEL = [(1500.9, 321.9), (1504.2, 321.4), (1510.7, 322.8), (1511.9, 337.2), (1505.2, 336.9)]
def old_fix(js, e, I):
    """참외전로의 두 찻길: 새 가운데 줄에 맞춰 옮겨요"""
    for nd in js["nodes"]:
        x_ = nd.get("extras") or {}
        if x_.get("kind") != "drive" or x_.get("lane") not in (0, 1): continue
        for q in x_["path"]:
            x, z = q[0], q[2]
            if x < 1470 or z < 250: continue
            if x_["lane"] == 1: k = float(np.interp(z, [292, 318, 382, 398], [0, 3.0, 3.0, 0])); q[0], q[2] = round(x + .752 * k, 2), round(z - .659 * k, 2)
            else: k = float(np.interp(z, [318, 330, 382, 398], [0, .6, .6, 0])); q[0], q[2] = round(x - .752 * k, 2), round(z + .659 * k, 2)

def zebra(h, a, b, s, r, p, w=.48, gap=.12, col="#e8e6de"):
    """두 줄이 반 칸 어긋난 횡단보도. a→b: 가운데 축, s: 줄이 놓인 쪽, r: 한 줄의 길이, p: 간격"""
    a, b, s = np.array(a, float), np.array(b, float), np.array(s, float) / np.hypot(*s); t = (b - a) / math.dist(a, b); L = math.dist(a, b)
    for j in (0, 1):
        for k in range(int(L / p) + 1):
            u = .1 + k * p + (p / 2 if j else 0)
            if u + w > L: continue
            q = a + t * u + s * (gap / 2 if j else -gap / 2 - r); h.paint(Polygon([q, q + t * w, q + t * w + s * r, q + s * r]), col, lift=.02)

def build():
    h = Hand("bb3", ZONE, CTL, seed=733, join="baedari_x2"); h.snap = 1; W = h.W; sp_ = [Pg(q).buffer(-.08) for q in (B12862, B12863, APT, COR, YEL)]; H0 = unary_union(sp_); Z = h.Z
    wp = Pg([*KW, (1470, 317.5), (1470, 268)]).intersection(Z); isl = Pg(ISL); s1 = Pg([*KS1, (1535, 366), (1498, 352), (1470, 334)]).intersection(Z); s2 = Pg([*KS2, (1580, 395), (1566, 420), (1530, 400), (1540, 360)]).intersection(Z)
    ew = Pg([WL(-.2, .97), *[WL(t, .9) for t in range(1, 50, 4)], WL(50, -3), WL(-.2, -3)]).intersection(Z); nw = Pg([(1522.7, 286.4), (1520.6, 283.5), (1518.2, 281.0), (1512.0, 274.2), (1505.0, 266.3), (1498.6, 259.0), (1503, 254), (1526, 281)]).intersection(Z)
    lot = Pg([(1522.6, 330.2), (1525.4, 328.4), (1534.4, 337.6), (1541.8, 345.0), (1541.5, 346.0), (1519.2, 337.0), (1516.4, 336.5), (1517.2, 331.6)]).intersection(Z).difference(H0)
    h.add("conc", H0, lift=-.03, walk=False); h.add("conc", unary_union([Pg(COR), Pg(YEL), Pg(APT)]).buffer(.02).difference(H0), lift=.0, walk=False)
    ih = Pg([(1494.4, 291.6), (1496.6, 291.6), (1503.2, 299.0), (1502.4, 301.6), (1496.6, 304.2), (1493.6, 304.2), (1493.4, 297.0)]); h.add("soil", ih.difference(Pg([(1496.5, 296.5), (1499.5, 296.5), (1500, 300.5), (1496.8, 301.5)])), col="#7a7048", mat="turf", lift=.14); h.add("walk", isl, col="#b9ad98", mat="sq30")
    h.add("lot", lot, col="#77777a"); h.add("soil", Pg([(1513.9, 316.95), (1518.1, 317.45), (1521.6, 318.55), (1523.2, 319.7), (1522.4, 320.7), (1520.4, 319.9), (1517.6, 318.9), (1514.0, 318.4)]), col="#8b8a4e", mat="turf", lift=.13); h.add("walk", wp, col="#bfae93", mat="sq30"); h.add("walk", ew, col="#a9a59a", mat="sq30"); h.add("walk", nw, col="#aba79c", mat="sq30")
    front = unary_union([LineString(KS1[:-2]).buffer(5.4), LineString(KS2[1:]).buffer(5.2)]); h.add("walk", s1.intersection(front), col="#9db5aa", mat="sq30"); h.add("walk", s2.intersection(front), col="#9db5aa", mat="sq30"); h.add("conc", unary_union([s1, s2]).difference(h.used), col="#918e87", lift=.05)
    al = Pg([(1541.6, 351.4), (1544.2, 347.6), (1546.2, 345.2), (1550.2, 350.3), (1548.6, 352.4), (1546.6, 357.0), (1541.6, 361.0), (1534, 361)]).intersection(Z); h.add("alley", al, col="#8a5a4c"); h.add("road", Z.difference(h.used), col="#6b6c6e")
    h.kerbed(("walk",), ("road", "alley"), gutter=.4)
    for q in ((1504.2, 296.4, 2.6), (1521.6, 283.2, 2.6), (1502.6, 303.6, 2.2), (1511.0, 316.5, 2.4), (1528.0, 324.6, 3.0), (1492.0, 297.2, 1.9), (1487.4, 297.2, 1.9), (1545.6, 345.6, 1.6), (1549.6, 351.0, 1.6)): h.crossing(*q)
    marks(h, unary_union([wp, isl, s1, s2, ew, nw])); h.bake(); corner(h); things(h)
    return h

def marks(h, hi):
    YL, WH, BL = "#dba92c", "#e8e6de", "#4b8fc4"; P_ = h.paint; par = lambda L, d: LineString(L).parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1); sub = shapely.ops.substring; ln = lambda g, w, c, **k: P_(g.buffer(w / 2, cap_style=2, join_style=2), c, **k)
    # 노란 가장자리 겹선: 보도를 따라
    for K, sg, a, b in ((KW, 1, .5, 47), (KS1, 1, 30.5, 74), (KS2, 1, 6.5, 48)):
        for d in (.66, .90): g = par(K, -d * -1 * sg); g = g if g.distance(hi) > .3 else par(K, d * -1 * sg); ln(sub(g, a, min(b, g.length - .2)), .11, YL)
    for q0, q1 in (((1516.7, 280.2), (1499.0, 260.0)),):
        for d in (0, .24): n = np.array([-.752, .659]); ln(LineString([np.array(q0) + n * d, np.array(q1) + n * d]), .11, YL)
    # 남쪽 길: 가운데 노란 겹선(정지선에서 20 m) → 흰 토막줄(유턴하는 곳) → 노란 겹선과 안전지대. 동쪽 네 차로(북쪽으로), 서쪽 세 차로(남쪽으로)
    C_ = LineString(CL); u0, u1 = C_.project(Point(1555.2, 338.9)), C_.project(Point(1576.2, 362.4)); u2 = C_.project(Point(1583.0, 370.4))
    for d in (.13, -.13): ln(sub(par(CL, d), 2.6, u0), .11, YL); ln(sub(par(CL, d), u1, u2), .11, YL)
    P_(sub(C_, u0 + .3, u1), WH, .2, dash=(.62, .62))
    isl_ = Pg([(1583.0, 370.4), (1589.4, 375.4), (1598.4, 385.8), (1603.4, 392.4), (1594.6, 384.2), (1587.6, 376.0)]).intersection(h.Z); P_(isl_.boundary.intersection(h.Z.buffer(-.2)).buffer(.09), YL); [P_(LineString([(x, 366), (x - 14, 392)]).buffer(.11, cap_style=2).intersection(isl_), YL) for x in np.arange(1586, 1612, 1.5)]
    for d in (-3.0, -5.65): g = par(CL, d); ln(sub(g, 4.6, 25), .12, WH); ln_ = sub(g, 28, g.length); P_(ln_, WH, .11, dash=(3, 5))
    for d in (3.2, 6.3): g = par(CL, d); P_(sub(g, 8.0, g.length), WH, .11, dash=(3, 5))
    t = np.array([-.655, -.755])
    for d, k in ((-1.5, "s"), (-4.3, "s"), (-7.0, "s")):
        c = np.array(par(CL, d).interpolate(11.2).coords[0]); arrow(h, tuple(c), t, 2.6)
    shared(h)
    for d in (1.7, 4.8): c = np.array(par(CL, d).interpolate(30).coords[0]); arrow(h, tuple(c), -t, 2.6)
    # 북쪽 길
    ln(LineString([(1498.7, 290.9), (1509.3, 283.4)]), .4, WH)
    for d in (-3.15, -6.25, -9.35): g = par(CN[::-1], -d * -1); g = par(CN, d); ln(sub(g, 1.6, 13), .11, WH); P_(sub(g, 13, g.length), WH, .11, dash=(3, 5))
    for d in (3.1, 6.2): P_(par(CN, d), WH, .11, dash=(3, 5))
    for d in (-1.6, -4.7, -7.8): c = np.array(par(CN, d).interpolate(6.5).coords[0]); arrow(h, tuple(c), (.655, .755), 2.6)
    # 횡단보도 넷
    zebra(h, (1503.5, 296.1), (1521.4, 283.5), (.66, .75), 4.0, .95, .46); zebra(h, (1502.7, 303.9), (1510.9, 315.9), (.93, -.38), 2.45, 1.02, .5); zebra(h, (1528.9, 324.1), (1553.0, 318.3), (.66, .75), 4.6, .95, .46)
    for k in range(4): x = 1488.35 + 1.05 * k; P_(Polygon([(x, 295.1), (x + .5, 295.1), (x + .5, 299.4), (x, 299.4)]), WH, lift=.02)
    # 네거리 안의 휘어 도는 안내 점선
    for q in ([(1511.0, 309.4), (1521.0, 304.9), (1536.2, 298.2)], [(1511.0, 309.8), (1522.0, 307.4), (1532.0, 304.9)], [(1511.0, 310.2), (1521.0, 310.4), (1529.6, 313.2)], [(1518.8, 292.6), (1523.6, 298.6), (1529.6, 302.4), (1533.4, 303.2)], [(1535.6, 304.6), (1533.6, 311.0), (1533.4, 317.6)], [(1541.2, 303.9), (1538.2, 309.6), (1537.4, 316.8)]): P_(LineString(curve(q)), WH, .13, dash=(.8, .8))
    ln(LineString([(1491.0, 309.3), (1494.6, 307.6), (1501.0, 304.9)]), .13, YL); ln(LineString([(1491.0, 309.3), (1490.6, 302.0)]), .13, YL); ln(LineString([(1492.6, 288.3), (1494.6, 287.2), (1497.6, 288.4), (1501.6, 292.2)]), .13, YL)
    # 개항로의 붉은 길과 30 동그라미
    P_(Pg([(1500.6, 313.0), (1501.6, 315.9), (1490, 319.6), (1477.4, 324.2), (1476.8, 321.0), (1488, 316.8)]), ("#8a4a40", "stucco"), lift=.008); ln(LineString([(1500.2, 312.9), (1488, 316.7), (1477, 320.8)]), .13, YL); ln(LineString([(1501.0, 312.4), (1503.0, 317.0)]), .35, WH)
    c = (1493.3, 313.0); P_(Point(c).buffer(.95, 16).difference(Point(c).buffer(.72, 16)), "#c8622c", lift=.014); P_(Point(c).buffer(.72, 16), "#e9e6dc", lift=.012)
    for x, z in ((1512, 296), (1526, 311), (1520, 314.5), (1532, 310), (1545, 312.4), (1538, 332), (1558, 346)): P_(Point(x, z).buffer(.36, 12), "#4d4a46", lift=.01); P_(Point(x, z).buffer(.28, 10), "#655f57", lift=.014)
    for t_ in range(14, 48, 9): P_(LineString([WL(t_, 1.2), WL(t_ + 1.0, 1.2)]).buffer(.2, cap_style=2), "#5b5f5e", lift=.03, trim=False)

def shared(h):
    """참외전로 동쪽 가의 길 표시: 두 구역(bb2·bb3)이 똑같이 그려 이음매 없이 이어져요. 물받이 쇠뚜껑, 노란 겹선, 버스 차로의 파란 토막줄, '동구청', 오른쪽 화살, 정지선"""
    from baedari_x1 import KP
    par = lambda L, d: LineString(L).parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1); sub = shapely.ops.substring; t = np.array([-.655, -.755]); K = LineString([*KP[19:], *[WL(q, .9) for q in (4, 8, 14, 20, 30, 50)]]); P_ = h.paint
    for d in (.66, .90): L = par(K, d); P_(sub(L, 2.2, L.length).buffer(.055, cap_style=2), "#dba92c")
    dg = sub(par(K, .30), 4.4, 19.5); P_(dg.buffer(.21, cap_style=2), "#7c766e", lift=.02)
    for o in (.1, -.1): q = dg.parallel_offset(abs(o), "left" if o > 0 else "right", join_style=1); q = q if q.length > 5 else dg; P_(q, "#2f2f2f", .15, dash=(.045, .055), lift=.026)
    g = par(CL, -8.35); P_(sub(g, 6.6, 36), "#4b8fc4", .2, dash=(1.8, 1.8)); ftext(h, np.array(par(CL, -9.4).interpolate(17.4).coords[0]), t, "동구청", 1.75, 2.3, "#dcdad2"); turn(h, np.array(par(CL, -9.35).interpolate(11.0).coords[0]), t, 1)
    P_(LineString([(1545.2, 326.75), (1557.75, 323.86)]).buffer(.2, cap_style=2), "#e8e6de")

def turn(h, c, t, s, L=2.6, col="#e8e6de"):
    """오른쪽(s=1)으로 꺾인 화살표"""
    t = np.array(t, float); n = np.array([-t[1], t[0]]) * s; q = [(-1.3, -.09), (.5, -.09), (.5, .35), (.25, .35), (.62, .95), (1.0, .35), (.75, .35), (.75, -.09 + .0), (.75, .09), (-1.3, .09)]; h.paint(Pg([c + t * a + n * b for a, b in q[:7] + [(.75, .13), (-1.3, .13)]]), col, lift=.018)

def corner(h):
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; GG = h.gy(1521, 319.5); T = lambda m: 391.5 - (m - 2.5) * 100
    # ── 모퉁이집: 붉은 헌벽돌과 위로 물러난 검붉은 3층 ──
    br = ("#7c4a3e", "pbrick"); fs = body(h, COR, GG + .05, GG + 7.3, ("#cfccc4", "stucco"), [(1516.35, 323.95), (1520.0, 328.75), (1521.55, 326.15)], side=br, par=0, roof="#8a8780"); (f, L), (f2, L2), (f3, L3) = fs; cp = M("#b7b3a8", "stucco")
    for g_, l_ in ((f2, L2), (f3, L3)): F.quad(g_.uv(-l_ / 2, .02), g_.uv(l_ / 2, .02), GG - .3, GG + 7.3, M(*br), 0, seed=4); g_.box(G, -l_ / 2 - .05, l_ / 2 + .05, GG + 7.2, GG + 8.6, -.35, .06, cp, skip="")
    f2.box(D, -.9, .7, GG + 1.3, GG + 3.6, .02, .06, PL("#e4e6e6"), skip="b"); [f2.box(D, x - .05, x + .05, GG, GG + 7.2, .03, .14, PL("#d9d6cd"), skip="b") for x in (-L2 / 2 + .5, L2 / 2 - .4)]
    q = P(h, f, L, 0, L * 100, gy=GG, sc=.01); W_ = L * 100; q.box(0, W_, T(7.9), T(6.35), -.3, .06, M("#dcdcd6", "stucco")); q.box(0, W_, T(4.6), T(3.1), .0, .32, M("#6a2230", "stucco")); q.box(0, W_, T(3.1), T(2.72), .0, .4, "#c9ccca"); q.sign(60, W_ - 170, T(4.42), T(3.28), None, "#7a2434", "#e9e0d0", z=.33, dep=.03)
    [q.box(20 + 21 * k, 26 + 21 * k, T(5.25), T(4.6), .1, .16, "#2c2a2c") for k in range(int((W_ - 40) / 21))]; q.box(10, W_ - 10, T(5.3), T(5.2), .08, .18, "#2c2a2c")
    for k in range(5): q.win(50 + 215 * k, 50 + 215 * k + 170, T(6.25), T(4.95), 2, "#d5d6d2", "#56656b", z=.0)
    for k in range(5): a = 20 + (W_ - 40) * k / 5; b = a + (W_ - 40) / 5 - 34; q.shop(a, b, T(2.65), T(.1), 2, "silver", ("#4a4038", "#5a4a44")[k % 2], 5, seed=20 + k); q.box(b + 4, b + 30, T(2.7), T(.0), .0, .16, "#dcdcd4"); q.box(a + 12, b - 12, T(2.15), T(1.75), .05, .07, "#b8344c") if k in (0, 1, 3) else None
    # 모퉁이에서 길 쪽으로 튀어나온 간판들: 자주 세로 펼침(글씨 안 읽힘), 노란 '어민옥', 흰 세로 간판
    e = L / 2 if f.uv(L / 2, 0)[0] > f.uv(-L / 2, 0)[0] else -L / 2; s_ = 1 if e > 0 else -1; g0 = Fr(np.array(f.uv(e - s_ * .25, .85)), f.n, -f.t); g1 = Fr(np.array(f.uv(e - s_ * .25, .85)), -f.n, f.t); cone_(G, *f.uv(e - s_ * .1, .22), GG + 4.6, .13, .13, 4.4, M("#c9c7bf", "stucco"), n=10)
    for g_ in (g0, g1): W.sign(g_, 0, GG + 7.05, .03, 1.2, 2.3, "", ("#8a2a4c", "#e9dce0")); W.sign(g_, 0, GG + 5.5, .03, 1.2, .75, "", ("#d3dde2", "#d3dde2")); W.sign(g_, 0, GG + 4.35, .05, 1.7, .55, "어민옥", ("#f0d23c", "#3a2f14")); W.sign(g_, 0, GG + 3.2, .04, 1.2, 1.5, "", ("#e6e8e4", "#5a6a62")); W.sign(g_, 0, GG + 1.25, .04, .5, 2.2, "", ("#e6e8e4", "#5a6a62"))
    f2.box(D, -L2 / 2 + .55, -L2 / 2 + .75, GG + 1, GG + 1.1, .02, .05, PL("#d9d6cd"), skip="b")
    up = Pg(COR).buffer(-.9, join_style=2); up = max(polys(up), key=lambda g: g.area); dr = M("#6b2a2c", "stucco"); r = ring_cw(up)
    for i in range(len(r)): fr, l_, a, b = face(r, i); F.quad(a, b, GG + 7.2, GG + 11.6, dr, 0, seed=3); [(fr.box(D, x - .62, x + .62, GG + 9.3, GG + 10.6, .0, .05, wh_, skip="b"), fr.box(D, x - .52, x + .52, GG + 9.4, GG + 10.5, .05, .06, PL("#6f7b80"), skip="b"), fr.box(D, x - .03, x + .03, GG + 9.4, GG + 10.5, .06, .08, wh_, skip="b")) for wh_ in (PL("#eceae4"),) for x in np.arange(-l_ / 2 + 1.4, l_ / 2 - .8, 2.7)]
    cap(G, up.buffer(.12, join_style=2), GG + 11.6, M("#5f6467", "rib")); W.inside.update({})
    # 누런 3층
    f, L = body(h, YEL, GG + .05, GG + 12.2, ("#dcc37a", "stucco"), [(1507.45, 322.1)], side=("#d3ba74", "stucco"), par=.4, capcol="#cfc3a0", roof="#a5a196")[0]; q = P(h, f, L, 0, L * 100, gy=GG, sc=.01)
    for y in (4.6, 7.4, 10.1):
        for a, b in ((60, 210), (270, 420), (480, L * 100 - 50)): q.win(a, b, T(y + 1.6), T(y), 2, "#6a5a3a", "#5f6b6e", z=.0, sill="#c9b98a")
    q.box(0, L * 100, T(4.1), T(3.2), .0, .25, "#d8dcdc"); [q.box(a, a + 60, T(4.0), T(3.3), .25, .28, c) for a, c in ((30, "#c8323c"), (110, "#2f62ae"), (190, "#c8323c"), (270, "#3f8a5a"), (350, "#2f62ae"))]; [q.shop(a, a + 170, T(3.0), T(.1), 2, "silver", "#6a6258", 5, seed=int(a)) for a in (20, 210, 400)]
    # ── 휴먼캐슬아파트 ──
    ga = h.gy(1530, 340.5); H_ = 45.2; n0 = 3; wc, bn, orb = M("#e4e5e8", "stucco"), M("#a08564", "stucco"), M("#b98a62", "stucco"); f_h = 2.78; y0 = ga + 5.9; NF = 14; r = ring_cw(Pg(APT)); fcs = [face(r, i) for i in range(4)]; K_ = lambda fr, n_: float(fr.n @ np.array(n_)); main = max(fcs, key=lambda q: K_(q[0], (.36, -.93))); se = max(fcs, key=lambda q: K_(q[0], (.9, .45)))
    for fr, L, a, b in fcs:
        F.quad(a, b, ga - .5, ga + 5.9, M("#4b4d51", "vpanel"), 0, seed=2); F.quad(a, b, y0, ga + H_, wc, 0, seed=3); fr.box(G, -L / 2 - .03, L / 2 + .03, y0 - .12, y0 + .1, -.1, .1, PL("#3b3d40"), skip=""); fr.box(G, -L / 2, L / 2, ga + H_, ga + H_ + .9, -.25, .02, bn if fr is not main[0] else wc, skip="")
    cap(G, Pg(APT), ga + H_ + .1, M("#a9a8a2", "stucco")); W.inside_apt = 1
    def pane(fr, x, y, w, hh, n):
        z = .06; fr.quad(G, [(x - w / 2 - .09, y - .09, z), (x + w / 2 + .09, y - .09, z), (x + w / 2 + .09, y + hh + .09, z), (x - w / 2 - .09, y + hh + .09, z)], PL("#f1f2f2")); [fr.quad(G, [(x - w / 2 + w * k / n + .04, y, z + .012), (x - w / 2 + w * (k + 1) / n - .04, y, z + .012), (x - w / 2 + w * (k + 1) / n - .04, y + hh, z + .012), (x - w / 2 + w * k / n + .04, y + hh, z + .012)], PL("#6d8290")) for k in range(n)]
    fr, L, a, b = main; X = lambda u: -L / 2 + L * u; bq = lambda u0, u1, k0, k1, c, z=.03: fr.quad(G, [(X(u0), y0 + f_h * k0, z), (X(u1), y0 + f_h * k0, z), (X(u1), min(y0 + f_h * k1, ga + H_ + .9), z), (X(u0), min(y0 + f_h * k1, ga + H_ + .9), z)], c)
    bq(.19, .79, 13, 15, bn); bq(.47, .79, 11, 13, bn); fr.box(G, X(.79), X(1.0), y0 + f_h * 3, ga + H_ + 1.7, .0, .5, bn, skip="b"); bq(.0, .79, 0, 3, orb); fr.box(G, X(.79), X(1.0), y0, y0 + f_h * 3, .0, .5, wc, skip="b")
    for k in range(NF):
        y = y0 + f_h * k; pane(fr, X(.31), y + .75, 2.3, 1.6, 2); pane(fr, X(.43), y + 1.05, 1.15, 1.1, 2); pane(fr, X(.585), y + 1.05, 1.15, 1.1, 2); pane(fr, X(.705), y + .75, 2.3, 1.6, 2); pane(fr, X(.07), y + 1.3, .45, .5, 1)
        q0 = Fr(np.array(fr.uv(0, .5)), fr.t, fr.n); pane(q0, X(.875), y + 1.0, 1.4, 1.15, 2); k < NF - 1 and q0.box(D, X(.875) - .75, X(.875) + .75, y + .72, y + .95, .02, .3, PL("#d3d2cc"), skip="b")
    fr, L, a, b = se; Xs = lambda u: -L / 2 + L * u; fr.quad(G, [(Xs(.45), y0 + f_h * 6, .03), (Xs(1), y0 + f_h * 6, .03), (Xs(1), ga + H_, .03), (Xs(.45), ga + H_, .03)], bn); fr.quad(G, [(Xs(0), y0 + f_h * 12, .03), (Xs(.45), y0 + f_h * 12, .03), (Xs(.45), ga + H_, .03), (Xs(0), ga + H_, .03)], bn)
    for k in range(NF): [pane(fr, Xs(u), y0 + f_h * k + .95, w, 1.3, 2) for u, w in ((.2, 1.6), (.45, 1.1), (.72, 1.9), (.9, 1.0))]
    fr, L, a, b = main                                                              # 필로티: 어두운 안쪽과 기둥
    fr.box(G, -L / 2 + .3, L / 2 - .3, ga - .2, ga + 3.3, .0, .03, PL("#1f2022"), skip="b"); [fr.box(G, x - .3, x + .3, ga - .3, ga + 3.4, .0, .35, M("#6b6d70", "stucco"), skip="b") for x in np.linspace(-L / 2 + .3, L / 2 - .3, 6)]; fr.box(G, -L / 2, L / 2, ga + 3.3, ga + 5.8, .0, .3, M("#55575b", "vpanel"), skip="b")
    for x, z, yw, k, c in ((1529.6, 334.2, .82, "sedan", "#d9dcde"), (1532.2, 336.9, .82, "suv", "#2a2c30"), (1535.0, 339.7, .82, "sedan", "#a8262e"), (1537.8, 342.5, .82, "van", "#c9cdd0")): h.car(x, z, -yw + math.pi / 2 * 0 + .0, k, c)
    h.shrubs([(1526.4 + .75 * k, 330.4 + .77 * k) for k in range(5)] + [(1540.2, 344.6), (1540.9, 345.3)], (.45, .7))
    # ── 밤색 6층 ──
    gb = h.gy(1551.5, 354.5); bw = ("#45302c", "vpanel"); fs = body(h, B12862, gb + .05, gb + 19.0, bw, [(1550.4, 355.95), (1544.7, 356.2)], side=("#4a3531", "vpanel"), par=.35, capcol="#3a2a27", roof="#a0583f")
    for i, (f, L) in enumerate(fs):
        q = P(h, f, L, 0, L * 100, gy=gb, sc=.01); W_ = L * 100
        for y0_, y1_ in ((3.7, 6.35), (7.7, 9.45), (10.95, 13.1)): q.box(0, W_, T(y1_), T(y0_), -.02, .05, "#23282a"); F.quad(f.uv(-L / 2 + .05, .055), f.uv(L / 2 - .05, .055), gb + y0_ + .05, gb + y1_ - .05, M("#5f7f7c", "plain"), "wide", n=max(3, round(L / 1.35)), ch=y1_ - y0_, seed=7, sash="black")
        for y0_, y1_, bg in ((6.35, 7.7, "#dcdce0"), (9.45, 10.95, "#dcdce0")): q.box(-8, W_ + 8, T(y1_), T(y0_), .0, .22, bg); q.box(-8, W_ + 8, T(y0_ + .22), T(y0_), .22, .235, "#d9cf6a")
        for y in (6.6, 9.75): u = .62 if i == 0 else .76; q.sign(W_ * u - 45, W_ * u + 50, T(y + .95), T(y + .1), "국비", "#dcdce0", "#c9a020", z=.23, plate=False)
        q.box(-6, W_ + 6, T(3.55), T(2.45), .0, .32, "#dfe6ea" if i == 0 else "#e4e2de")
        if i == 0:
            q.box(20, W_ * .42, T(3.45), T(2.55), .32, .34, "#8fc3dc"); q.shop(30, W_ * .38, T(2.35), T(.1), 2, "silver", "#6a7f86", 5, seed=3); q.shop(W_ * .42, W_ * .82, T(2.35), T(.1), 3, "black", "#4a4540", 5, seed=4); q.sign(W_ * .86, W_ * .95, T(2.3), T(.4), None, "#c2264c", "#f0e0e4", z=.03, dep=.08); q.box(W_ * .55, W_ * .64, T(2.3), T(.05), .03, .1, "#2a2624")
            fv = Fr(np.array(f.uv(-L / 2 + .1, .55)), f.n, -f.t); [W.sign(k_, 0, gb + 8.7, .06, .75, 4.4, "", ("#d8d2dc", "#8a7f92")) for k_ in (fv, Fr(np.array(f.uv(-L / 2 + .1, .55)), -f.n, f.t))]
            for a, b, y0_, y1_ in ((.16, .27, 13.9, 15.2), (.36, .48, 14.3, 15.6), (.60, .75, 14.4, 15.7), (.29, .40, 17.0, 18.0), (.62, .77, 16.7, 18.2)): q.win(a * W_, b * W_, T(y1_), T(y0_), 2, "#eceae6", "#6f8086", z=.0, bar=.07)
        else:
            q.sign(W_ * .12, W_ * .62, T(3.45), T(2.6), "덕성종합", "#e4e2de", "#2a2624", z=.33, plate=False); q.shop(20, W_ * .3, T(2.35), T(.1), 2, "silver", "#7a7468", 5, seed=6); q.box(W_ * .34, W_ - 30, T(2.4), T(.0), .0, .05, M("#a9aca8", "stucco"))
            for a, b, y0_, y1_ in ((.14, .24, 14.1, 15.5), (.42, .52, 14.0, 15.3), (.68, .78, 14.0, 15.2), (.16, .28, 17.0, 18.4)): q.win(a * W_, b * W_, T(y1_), T(y0_), 1, "#eceae6", "#6f8086", z=.0, bar=.07)
            q.box(W_ * .08, W_ * .56, T(16.8), T(15.75), .0, .1, "#c9ced2")
    # ── 노란 4층 ──
    gy_ = h.gy(1565, 374); fs = body(h, B12863, gy_ + .05, gy_ + 13.6, ("#e3b81c", "stucco"), [(1564.55, 376.15)], side=("#d9b01c", "stucco"), par=.5, capcol="#e8c43a", roof="#5f9a7a"); f, L = fs[0]; q = P(h, f, L, 0, L * 100, gy=gy_, sc=.01); W_ = L * 100; bk = "#26262a"
    q.box(0, W_, T(3.9), T(-.3), .0, .12, bk); fl = 1 if f.uv(-L / 2, 0)[1] < 376 else -1
    for y0_ in (4.9, 8.0, 11.0):
        for k in range(11): a = 60 + (W_ - 120) * k / 11; q.win(a + 30, a + (W_ - 120) / 11 - 40, T(y0_ + 1.65), T(y0_), 3, "#e9e9e6", "#7f95a0", mid=.35, z=.0, bar=.06)
    for k in range(8): a = 80 + (W_ - 160) * k / 8; q.shop(a + 20, a + (W_ - 160) / 8 - 30, T(2.6), T(.1), 3, "black", "#5a4a3a", 5, seed=40 + k); q.awn(a + 20, a + (W_ - 160) / 8 - 30, T(3.1), T(2.6), .6, "#b8653a")
    fy = math.atan2(389.9 - 362.4, 1577.1 - 1552.0); h.car(1558.4, 364.6, -fy, "sedan", "#e4e6e6"); h.car(1561.9, 368.6, -fy, "sedan", "#24272b"); h.car(1573.4, 381.0, -fy, "suv", "#24272b"); f.box(G, (L / 2 - 6.0) if fl > 0 else -L / 2, L / 2 if fl > 0 else -L / 2 + 6.0, gy_ + 13.6, gy_ + 17.4, -6.5, -.3, M("#e6dfae", "stucco"), skip="d")

def things(h):
    """교통섬의 나무와 노란 신호 기둥, 모퉁이 나무, 신호등, 가로수, 철길 담의 타일"""
    W, G, D = h.W, h.W.G, h.W.D
    for x, z, t_, k in ((1496.2, 294.4, 9.5, "zelkova"), (1495.0, 299.4, 10.5, "zelkova"), (1500.4, 299.0, 10.0, "zelkova"), (1497.6, 303.0, 9.0, "zelkova"), (1521.2, 319.5, 11.5, "ginkgo"), (1516.2, 318.6, 10.0, "ginkgo"), (1564.2, 363.8, 7.6, "ginkgo"), (1568.4, 368.2, 7.2, "ginkgo"), (1572.6, 372.8, 7.4, "ginkgo"), (1577.0, 377.4, 7.2, "ginkgo")): h.tree(x, z, t_, k); W.fences.append([x, z, .35, round(h.gy(x, z) - .3, 2), round(h.gy(x, z) + 2.2, 2)])
    h.shrubs([(1514.6 + .62 * k + (.35 if k % 3 == 0 else 0), 317.55 + .15 * k + .22 * ((k * 7) % 3 - 1)) for k in range(13)], (.18, .3)); h.shrubs([(1494.4, 292.4), (1496.0, 292.2), (1501.4, 299.6), (1501.8, 301.0), (1494.2, 303.4), (1495.8, 303.9)], (.4, .6))
    for a, b in (((1493.2, 291.0), (1492.6, 295.2)), ((1492.4, 299.6), (1492.6, 304.6)), ((1497.4, 291.2), (1502.2, 296.4))): h.rail([a, b], .8, "#8a9a78", 1.3, 3, .035)
    for x, z in ((1498.4, 297.3), (1498.7, 300.2)): g = h.gy(x, z); f = Fr((x, z), np.array([.3, .95])); f.box(D, -.8, .8, g + .4, g + .47, -.22, .22, M("#8a5a38", "hwood"), skip=""); [f.box(D, u - .05, u + .05, g, g + .4, -.18, .18, PL("#4a4d4f"), skip="") for u in (-.6, .6)]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.8, 0), *f.uv(.8, 0))), round(g - .3, 2), round(g + .5, 2)])
    x, z = 1504.4, 299.6; g = h.gy(x, z); ye = PL("#e0a81c"); cone_(G, x, z, g, .2, .16, .4, ye, n=10); cone_(G, x, z, g + .3, .11, .1, 5.6, ye, n=10); D.cbox((x, g + 3.4, z), (.34, .8, .3), ye); D.cbox((x + .2, g + 4.7, z), (.36, .7, .3), PL("#24282a")); W.fences.append([x, z, .22, round(g - .3, 2), round(g + 2.5, 2)])
    g_ = lambda x, z: h.gy(x, z)
    for x, z, face_, arm, L, nm, wk in ((1524.4, 321.6, (.66, -.75), (.75, -.66), 5.0, None, (.97, -.23)), (1559.2, 323.1, (-.66, .75), (-.97, .23), 1.6, None, (-.97, .23)), (1505.0, 301.8, (.93, .37), (.82, -.57), 7.0, None, (.82, -.57)), (1523.4, 285.7, (.66, .75), (-.80, .60), 8.6, "배다리사거리", (-.80, .60))): W.signal(x, z, g_(x, z), face_, arm, L, nm, wk)
    # 북쪽 기둥의 가로대: 흰 동그라미 50, 파란 유턴 표지와 '좌회전시 보행신호시', 화살 이름판 '송림로'
    x, z = 1523.4, 285.7; y = g_(x, z); ar, fa = np.array([-.80, .60]), np.array([.66, .75]) / np.hypot(.66, .75); tt = np.array([fa[1], -fa[0]]); at = lambda u, o=.2: Fr(np.array([x, z]) + ar * u + fa * o, tt, fa)
    for r_, z_, c_ in ((.45, .0, "#f2f2ee"), (.42, .01, "#c8252c"), (.31, .02, "#f2f2ee")): disc(D, at(4.6), 0, y + 5.96, r_, z_, PL(c_), 20)
    W.sign(at(4.6), 0, y + 5.96, .03, .46, .36, "50", ("#f2f2ee", "#22262a"), bare=True); W.sign(at(6.35), 0, y + 5.96, .02, 1.25, .8, "좌회전시|보행신호시", ("#f2f2ee", "#2a2d30")) if 0 else None
    disc(D, at(7.15 - .1), 0, y + 5.96 + 1.0, .5, .0, PL("#2050a8"), 22); f_ = at(7.05); wh = PL("#f2f4f4"); [f_.box(D, a_, b_, y + 6.96 + c0, y + 6.96 + c1, .01, .02, wh, skip="b") for a_, b_, c0, c1 in ((-.2, -.1, -.12, .2), (.1, .2, -.28, .2), (-.2, .2, .12, .24))]; D.tri(f_.p(-.3, y + 6.86, .015), f_.p(-.15, y + 6.64, .015), f_.p(.0, y + 6.86, .015), wh)
    W.sign(at(5.7), 0, y + 7.2, .0, 1.35, .34, "좌회전시", ("#f2f2ee", "#2a2d30")); W.sign(at(5.7), 0, y + 6.86, .0, 1.35, .34, "보행신호시", ("#f2f2ee", "#2a2d30")); W.sign(at(1.0), 0, y + 5.35, .0, 1.3, .3, "송림로", ("#2a62b0", "#f3f5f4"))
    for x, z in ((1527.4, 325.6), (1529.2, 327.2), (1488.0 - .9, 294.4), (1487.0, 300.2)): h.bollard(x, z, col="#2a2c2e", h=.85, r=.085, band="#e6e6e2")
    # 철길 담에 붙은 누런 타일(다리 끝에서 7 m)
    a, b = np.array(WL(.35, .34)), np.array(WL(7.6, .34)); t = np.array([.659, .752]); tt = np.array([WN[1], -WN[0]]); s = float(tt @ t); f = Fr(a if s > 0 else b, tt, WN); L = math.dist(a, b); g = 1.7; tl, bn = M("#dccdb0", "gtile"), M("#a9774f", "gtile"); u_ = (0, 1.4) if s > 0 else (L - 1.4, L); f.box(G, *u_, g, 5.62, -.3, .0, tl, skip="d"); f.box(G, *((1.4, L) if s > 0 else (0, L - 1.4)), g, 8.35, -.3, .0, tl, skip="d")
    for y in (2.2, 3.8, 5.8): f.box(D, 0, L, y, y + .16, .0, .012, bn, skip="b")
    for u in ((.05, 4.6, 5.3) if s > 0 else (L - .25, L - 4.8, L - 5.5)): f.box(D, u, u + .2, g, 5.6 if abs(u - (0 if s > 0 else L)) < 1 else 8.3, .0, .012, bn, skip="b")
    W.kerb_item(1513.4, 317.6, h.gy(1513.4, 317.6), np.array([1., 0.]), np.array([0., -1.]), 1)
    x, z = 1552.6, 351.2; g = h.gy(x, z); cone_(G, x, z, g, .11, .07, 8.0, PL('#6f777a'), n=9); D.beam(V(x, g + 7.8, z), V(x + 1.3, g + 8.2, z - 1.5), .07, .07, PL('#6f777a')); D.cbox((x + 1.6, g + 8.2, z - 1.8), (.3, .1, .6), PL('#3a3f42')); W.fences.append([x, z, .2, round(g - .3, 2), round(g + 2.4, 2)])
    x, z = 1546.2, 346.6; g = h.gy(x, z); cone_(G, x, z, g, .17, .12, 9.5, PL('#8d8c86'), n=10); D.beam(V(x - .8, g + 8.6, z + .5), V(x + .8, g + 8.6, z - .5), .09, .09, PL('#5b6266')); W.fences.append([x, z, .25, round(g - .3, 2), round(g + 2.4, 2)])
    fence_(h, a, b, 1.4, 7); c = np.array(WL(.2, .55)); cone_(G, c[0], c[1], h.gy(*c), .075, .075, 3.7, PL("#6f7f8c"), n=8)
