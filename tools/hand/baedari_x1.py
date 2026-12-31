"""배다리 사거리(동쪽)와 배다리 철교, 다리 밑 광장, 지하도상가 어귀 둘, 조흥수산회와 송림로 북쪽 집들. (2026-12-30)

자리: 카카오 거리사진 열한 곳(2025년 7·8월, 2026년 8월)에서 같은 물건을 두 곳 이상에서 바라본 각도로 풀었어요(기둥·담 모서리 오차 1 m 안). 길 줄무늬는 위성사진과 견주었어요.
높이: 거리사진의 눈높이(길 위 2.5 m)로 재서 옮겼어요. 광장이 금곡로 쪽보다 높은 만큼(실제 0.8 m 쯤)은 둘레 땅이 아직 옛것이라 0.45 m 로 낮춰 지었어요.
어림한 것: 다리 위 방음벽의 물결무늬(실제 그림을 베끼지 않고 단순한 물결과 구슬로), 바위 하나하나, 전선, 다리 서쪽 칸의 안쪽 벽, 집 뒤와 옥상.
비운 것: 전화번호, 펼침막의 글, 읽히지 않는 간판, 사람 얼굴 사진."""
from cnkit import *
from paeru_jayu2 import tw
from paeru_jayu4 import rockw
from paeru_jayu1 import fence_
from baedari_zones import Z2
import baedari_book as B1
from baedari_book import Pg, lampwood
ZONE = Z2()
# ── 다리 네 모서리(북서 끝 0 → 남동 끝 1) ──
N0, N1, S0, S1 = np.array([1525.88, 255.92]), np.array([1588.48, 329.52]), np.array([1509.585, 269.42]), np.array([1568.44, 336.69])      # 북서 끝은 2025년 7월·2026년 8월 거리사진과 위성사진에서 다시 재어 16.5 m 더 갔어요
OVER = [([(1481.0, 235.8), (1519.5, 280.0), (1568.6, 336.0), (1619.5, 394.0), (1635.1, 381.4), (1585.4, 326.8), (1535.4, 268.0), (1496.4, 223.2)], 6.95)]
YD, SOF, PB, PT, BT = 7.1, 6.0, 5.72, 8.35, 11.0                                 # 레일 바닥 · 밑면 · 옆판 아래·위 · 방음벽 위
RD_ = np.array([.944, -.330])                                                    # 교각이 늘어선 쪽
P1C = [(1565.4, 308.0), (1560.7, 309.7), (1556.1, 311.7), (1551.5, 313.4)]; P2C = [(1531.0, 289.5), (1535.4, 287.8), (1540.0, 286.0), (1544.4, 284.3)]
HI = [(1562.65, 315.85), (1570.9, 315.4), (1575.6, 318.8), (1582.6, 319.5), (1584.8, 322.6), (1588.3, 326.6), (1588.9, 330), (1568.5, 337.2), (1557.6, 327.2), (1558.2, 324.2)]      # 높은 광장
CTL = [(1546.5, 315.4, 1.82), (1549.5, 317.2, 1.9), (1552.5, 318.6, 1.93), (1556.6, 326.4, 1.93), (1563, 332.6, 1.92), (1567, 336.2, 1.9), (1558, 322, 1.95), (1562, 318, 1.95), (1566, 324, 1.95), (1575, 326, 1.95), (1584, 326, 1.95), (1555, 316, 1.82), (1562, 314.6, 1.72), (1570.8, 314.4, 1.56), (1576, 316.5, 1.53), (1582, 318, 1.55),
       (1572.6, 304, 1.5), (1566, 304, 1.47), (1558, 306.2, 1.47), (1550, 309.6, 1.52), (1548, 303, 1.46), (1556, 300, 1.42), (1540, 300, 1.48), (1556.9, 288.1, 1.41), (1547.4, 291.7, 1.41), (1536, 293, 1.45), (1575.4, 280, 1.5), (1566, 284, 1.45), (1584.9, 291.6, 1.46), (1576, 294, 1.46), (1583.3, 301.6, 1.5), (1580, 310, 1.5), (1586.5, 312, 1.56), (1590, 285, 1.48), (1600, 278, 1.52), (1595, 268, 1.52), (1586, 272.5, 1.5),
       (1550, 281, 1.45), (1540, 281, 1.5), (1530, 281, 1.55), (1525, 288, 1.55), (1558, 276, 1.42), (1594, 296, 1.55), (1592, 304, 1.56), (1600, 298, 1.6)]
GONE = []
def seg_(p, q, n): return [tuple(np.asarray(p, float) + (np.asarray(q, float) - p) * k / n) for k in range(n + 1)]
KP = [(1590.0, 320.9), (1586.3, 318.2), (1583.0, 316.0), (1580.2, 313.6), (1575.5, 310.0), (1573.0, 307.8), (1571.5, 306.4), (1570.0, 305.3), (1567.2, 304.4), (1564.4, 303.9), (1561.4, 303.8), (1557.3, 304.8), (1554.2, 306.4), (1551.6, 307.7), (1549.4, 308.9), (1548.0, 310.3), (1547.3, 312.2), (1547.5, 314.4), (1548.6, 316.0), (1550.6, 316.8), (1552.0, 318.0), (1553.6, 319.9), (1555.2, 322.6), (1557.4, 326.2), (1562.8, 332.0), (1566.5, 335.95), (1568.35, 337.9)]      # 광장 경계석(금곡로 → 송림로 → 참외전로)
KN2 = [(1522.4, 285.6), (1524.0, 287.6), (1525.9, 289.7), (1528.0, 291.8), (1529.4, 292.9), (1530.7, 293.35), (1532.2, 293.2), (1534.0, 292.45), (1537.8, 291.05), (1541.8, 289.95), (1546.6, 288.5), (1551.6, 287.2), (1553.8, 286.4), (1555.0, 285.0), (1555.3, 283.2), (1554.9, 281.4), (1553.0, 278.6), (1550.8, 275.9), (1550.2, 274.0)]      # 북서 모퉁이
KN3 = [(1557.8, 272.0), (1558.4, 275.6), (1560.4, 279.6), (1562.4, 281.8), (1564.4, 282.3), (1567.4, 281.1), (1572.3, 279.0), (1576.5, 277.2), (1579.4, 275.7), (1587.4, 271.6), (1595.4, 267.5), (1599.0, 265.8)]      # 송림로 북쪽 보도
KE = [(1610.0, 281.2), (1604.0, 283.6), (1596.2, 286.7), (1588.2, 289.75), (1588.12, 291.0), (1588.12, 298.2), (1588.25, 299.6), (1589.05, 303.0), (1589.5, 308.0), (1590.1, 311.2)]      # 입구2 와 동쪽 보도
MED = [(1553.3, 298.2), (1558.0, 295.7), (1563.0, 293.2), (1568.0, 290.8), (1572.6, 288.7), (1577.5, 286.6), (1583.9, 284.0), (1594.0, 280.6), (1603.6, 276.9)]
B4706, B4665, B4666, B4678 = [(1595.0, 297.3), (1608.4, 291.6), (1608.0, 286.4), (1594.7, 292.3)], [(1565.5, 275.9), (1550.6, 256.7), (1546.4, 259.7), (1561.5, 278.0)], [(1573.3, 254.9), (1579.3, 249.9), (1573.7, 243.0), (1567.4, 248.2), (1568.6, 249.7), (1556.9, 259.3), (1566.2, 270.5), (1571.9, 273.0), (1584.4, 266.9), (1582.4, 262.8), (1579.2, 264.0)], [(1582.1, 250.7), (1576.4, 258.0), (1580.2, 262.9), (1582.4, 262.0), (1585.4, 267.5), (1595.1, 263.2), (1586.4, 252.0), (1585.2, 252.9)]
LOWH = [(1595.0, 297.5), (1600.6, 295.4), (1600.9, 299.1), (1594.9, 299.25)]; CAFE = [(1594.9, 299.25), (1600.9, 299.1), (1600.9, 303.0), (1594.6, 302.1)]
E1W = [(1579.0, 272.6), (1580.2, 275.4), (1588.6, 271.6), (1587.4, 268.8)]                                      # 북쪽 입구(①) 둘레
E2W = [(1588.35, 290.45), (1595.9, 287.35), (1596.9, 289.9), (1591.3, 292.2), (1591.3, 298.2), (1588.2, 298.2)]   # 동쪽 입구(②) 둘레
def capsule(C, r, e): a, b = np.array(C[0], float), np.array(C[-1], float); t = (b - a) / math.dist(a, b); return LineString([a - t * e, b + t * e]).buffer(r, 12)

def build():
    h = Hand("bb2", ZONE, CTL, seed=611, join="baedari_x1"); h.snap = 1; W, G, D = h.W, h.W.G, h.W.D
    hi = h.level(Pg(HI).intersection(h.Z), 1.95); H0 = unary_union([Pg(q).buffer(-.08) for q in (B4706, B4665, B4666, B4678, LOWH)])
    pit1, pit2 = pits(h)
    plaza = Pg([*KP, (1590, 332)]).intersection(h.Z); nw = Pg([*KN2, (1545.5, 270.0), (1536.8, 266.0), (1526.6, 254.0), (1507.0, 269.6), (1518.9, 283.0)]).intersection(h.Z); nn = Pg([*KN3, (1599, 250), (1573, 240), (1548, 256)]).intersection(h.Z); ea = Pg([*KE, (1590.1, 316), (1612, 316)]).intersection(h.Z)
    b1, b2 = capsule(P1C, 1.95, .5), capsule(P2C, 1.75, .4)
    rows = [("conc", H0, dict(lift=-.03, walk=False))]
    for k, g, kw in rows: h.add(k, g, **kw)
    h.add("conc", pit1, on=pit1, lift=.0, col="#b5b2a8"); h.add("conc", pit2, on=pit2, lift=.0, col="#b5b2a8")
    h.add("soil", b1.intersection(plaza), col="#7c6a52", lift=.10); h.add("soil", b2.intersection(nw), col="#7c6a52", lift=.10)
    tan = unary_union([Pg(q) for q in ([(1557, 306.4), (1569, 306.0), (1571.5, 308.2), (1560, 313.6), (1552, 316.0), (1550, 311.5)], [(1573, 313), (1579.6, 316.4), (1575, 318), (1569.5, 314.6)], [(1556.4, 322.4), (1560.5, 319.6), (1563.5, 324.6), (1558.8, 326.0)])])
    h.add("walk", tan.intersection(hi), on=hi, col="#b7a688", mat="sq30"); h.add("walk", tan.intersection(plaza).difference(b1), col="#bfae8e", mat="sq30"); h.add("walk", hi, on=hi, col="#a5a29a", mat="sq30"); h.add("walk", plaza, col="#b4b0a5", mat="sq30"); h.add("walk", nw, col="#aaa69c", mat="sq30"); h.add("walk", nn.difference(Pg([(1561.5, 278.0), (1573.4, 273.3), (1585.4, 267.5), (1595.6, 263.0), (1600, 240), (1540, 240)])), col="#a9adb0", mat="sq30"); h.add("conc", ea.intersection(unary_union([LineString(KE[:4]).buffer(1.05, cap_style=2), Pg([(1587, 288), (1589, 288), (1589, 297.9), (1587, 297.9)])])), col="#a7a398", lift=.06); h.add("walk", ea.difference(Pg([(1594.7, 285), (1594.9, 305), (1612, 305), (1612, 283)])), col="#c4baa6", mat="sq30"); h.add("walk", ea.intersection(Pg([(1594.4, 292.6), (1608, 286.7), (1612, 285), (1608, 278), (1590, 288)])), col="#b9b3a6", mat="sq30")
    h.add("conc", unary_union([nn, ea]).difference(h.used), col="#8f8c85", lift=.03)
    h.add("road", h.Z.difference(h.used), col="#67686a")
    h.kerbed(("walk",), ("road",), gutter=.38)
    for q in ((1574.4, 309.0, 2.5), (1588.7, 301.0, 2.4), (1553.3, 319.6, 2.4), (1551.0, 317.0, 1.6)): h.crossing(*q)
    marks(h, plaza, hi)
    h.bake()
    bridge(h); square(h); corner(h)
    import baedari_x1h as X; X.houses(h); X.entrances(h)
    s_ = lambda x, z, y=.08: [round(x, 2), round(h.gy(x, z) + y, 2), round(z, 2)]
    h.spots = {"f-under": s_(1586.9, 299.6), "y-bridge": s_(1568.6, 313.6), "p-bridge": s_(1590.4, 304.4)}
    return h

def pits(h):
    """지하도 어귀의 꺼진 바닥: 입구②는 남쪽에서 들어가 북쪽으로 내려가다 동쪽으로 꺾여요. 입구①은 서쪽에서 들어가 동쪽으로 내려가요"""
    import baedari_x1h as X; return X.pit1(h), X.pit2(h)

YL, WH = "#dba92c", "#e8e6de"
def marks(h, plaza, hi):
    """길에 칠한 것"""
    P_ = h.paint; par = lambda L, d: LineString(L).parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1)
    road = next(q[1] for q in h.P if q[0] == "road"); sh = road.buffer(-.05)
    def off(g, d): L = g.buffer(d).exterior if hasattr(g.buffer(d), "exterior") else g.buffer(d).boundary; return L.intersection(sh)
    for d in (.62, .86): L = off(plaza, d); P_(L.difference(sbox(1546.0, 313.9, 1572, 340)).difference(sbox(1550.2, 303, 1558.5, 309.5)).buffer(.055, cap_style=2), YL)
    for K, a, b in ((KN3, 5.2, 99), (KN2, 12.6, 43), (KN2, .2, 10.4)):
        for d in (-.92, -1.15) if K is KN3 else (-1.12, -1.36):
            L = par(K, -d if K is KN3 else -d); g = shapely.ops.substring(L, a, min(b, L.length - .1)) if L.geom_type == "LineString" else L; P_(g.buffer(.055, cap_style=2).intersection(sh), YL)
    g = shapely.ops.substring(LineString(KE), 0, 23.4)
    for d in (.62, .85): P_(par(list(g.coords), -d).buffer(.055, cap_style=2).intersection(sh), YL)
    for d in (.62, .85): P_(par([(1587.75, 296.0), (1587.75, 291.6), (1588.1, 290.0)], d).buffer(.055, cap_style=2).intersection(sh), YL)
    for d in (.34, -.34): P_(par(MED, d).buffer(.055, cap_style=2), YL)
    # 차로 줄
    for d in (-4.3, 4.3): P_(par(MED, d), WH, .11, dash=(3.0, 5.0))
    P_(par(KN2, .62).buffer(.36, cap_style=2).intersection(sh), ("#a7a39a", "stucco"), lift=.004)      # 송림로 북쪽 가의 넓은 물길
    P_(off(plaza, .8).intersection(sbox(1550.2, 303, 1559.5, 309.5)).buffer(.06, cap_style=2), WH)
    # 다리 밑 서쪽으로 가는 세 차로(2026년 8월): 왼쪽으로 돌기 · 곧게 · 곧게와 오른쪽
    P_([(1534.7, 293.3), (1541.9, 303.0)], WH, .36); P_([(1550.6, 295.6), (1541.0, 299.55)], WH, .12); P_([(1548.6, 293.0), (1537.0, 297.8)], WH, .12)
    for d in (.13, -.13): P_(par([(1553.4, 298.2), (1548.9, 299.95), (1545.9, 301.1), (1541.6, 303.0)], d).buffer(.055, cap_style=2), YL)
    P_([(1553.6, 301.3), (1550.0, 302.7)], WH, .11); P_([(1546.1, 304.6), (1543.5, 306.1)], WH, .11)
    w = np.array([-.922, .387]); m_ = np.array([-w[1], w[0]]); lane = lambda c, L_, q: P_(Pg([np.array(c) + w * a_ + m_ * b_ for a_, b_ in q]), WH, lift=.018)
    turn_ = [(-1.7, .08), (-1.7, -.08), (.75, -.08), (1.05, -.42), (.85, -.55), (1.55, -.95), (1.75, -.2), (1.45, -.32), (.95, .08)]; lane((1545.0, 299.5), 1, turn_); arrow(h, (1543.7, 296.65), w, 2.8); arrow(h, (1540.4, 294.75), w, 2.8); lane((1540.4, 294.75), 1, [(-1.15, .05), (-.75, .05), (-.5, .42), (-.28, .42), (-.55, .95), (-.95, .42), (-.72, .42)])
    # 안전지대: 노란 세모 셋(안으로 작아져요)
    T = np.array([(1570.0, 300.2), (1580.9, 293.9), (1579.4, 303.6)]); c = T.mean(0)
    for k in (1.0, .70, .40): q = c + (T - c) * k; P_(LineString([*map(tuple, q), tuple(q[0])]).buffer(.075, join_style=2), YL)
    P_([(1577.0, 298.0), (1573.6, 300.6)], WH, .1)
    # 금곡로를 건너는 횡단보도: 두 줄이 반 칸씩 어긋나요
    a, b = np.array([1587.75, 301.35]), np.array([1575.3, 309.6]); t = (b - a) / math.dist(a, b); m = np.array([-t[1], t[0]]); m = m if m[1] > 0 else -m; L = math.dist(a, b); p = 1.08; k0 = np.array([.60, .80]); k0 = m
    for j in (0, 1):
        n = int((L - .5) / p)
        for k in range(n + 1):
            u = .25 + k * p + (.54 if j else 0)
            if u + .5 > L: continue
            q0 = a + t * u + m * (-2.62 if j == 0 else .06); q1 = q0 + m * 2.56; P_(Polygon([q0, q0 + t * .5, q1 + t * .5, q1]), WH, lift=.022)
    for c_, s in (((1577.7, 305.0), 1), ((1585.6, 304.7), -1)): arrow(h, c_, t * s, 1.5)
    P_([(1589.0, 307.0), (1580.4, 312.9)], WH, .3); h.bars(B1.HUMP, B1.HUMPA, 7.6, 2.5, 11, "#e6e3d6", .5, "#dba92c")
    import baedari_x2 as X2; X2.shared(h)                                                        # 두 구역에 걸친 길 표시(참외전로 동쪽 가)
    # 동쪽 보도의 빨간 소화전 턱
    g = shapely.ops.substring(par(KE[5:], .1), 5.4, 14.6); P_(g.buffer(.13, cap_style=2), "#c23a34", lift=.03, trim=False)
    # 노란 점자 길
    Y = "#d9ad3a"; g = shapely.ops.substring(par(KP, -.62), 14.0, 22.0); P_(g.buffer(.3, cap_style=2), Y, lift=.012, trim=False)
    P_([(1573.0, 309.0), (1566.6, 312.6), (1560.0, 315.0), (1553.9, 318.9)], Y, .32, lift=.012, trim=False); P_([(1575.8, 311.5), (1573.0, 309.6)], Y, .3, lift=.012, trim=False)
    P_([(1589.5, 300.2), (1594.0, 300.4)], Y, .3, lift=.012, trim=False); P_([(1592.6, 300.6), (1593.0, 307.5), (1593.4, 312.6)], Y, .3, lift=.012, trim=False)
    # 물길 쇠뚜껑, 맨홀
    dg = shapely.ops.substring(par(KN3, -.36), 6.0, 41.0); P_(dg.buffer(.24, cap_style=2).intersection(sh), "#85705a", lift=.012); [P_(LineString([tuple(np.array(dg.interpolate(u).coords[0]) + (np.array([.0, .25]))), tuple(np.array(dg.interpolate(u).coords[0]) - (np.array([.0, .25])))]).buffer(.03, cap_style=2), "#5d5145", lift=.016) for u in np.arange(.5, dg.length, 1.0)]
    for c_, w, d, col in (((1587.2, 298.3), .9, 1.6, "#7e6b50"), ((1587.0, 300.2), .55, 1.9, "#56605c"), ((1584.7, 296.6), 1.0, .8, "#8a7354"), ((1568.9, 297.2), 1.5, 1.0, "#4b4d4e"), ((1562.4, 300.6), 1.1, .8, "#4b4d4e"), ((1567.0, 304.0), 3.2, .55, "#54595a"), ((1554.6, 286.9), .6, 1.6, "#54595a")): P_(shapely.affinity.rotate(sbox(c_[0] - w / 2, c_[1] - d / 2, c_[0] + w / 2, c_[1] + d / 2), 0 if d > w or w < 1 else 20), col, lift=.012) or [P_(shapely.affinity.rotate(sbox(c_[0] - w / 2 + .05, c_[1] - d / 2 + d * (k + .5) / 6 - .025, c_[0] + w / 2 - .05, c_[1] - d / 2 + d * (k + .5) / 6 + .025), 0 if d > w or w < 1 else 20, origin=c_), "#33312d", lift=.016) for k in range(6)]
    for c_ in ((1563.2, 299.0), (1566.2, 300.8), (1583.6, 308.2), (1586.0, 310.4), (1572, 283.4), (1553.8, 294.0), (1549.4, 306.6)): P_(Point(c_).buffer(.36, 12), "#4d4a46", lift=.01); P_(Point(c_).buffer(.28, 10), "#655f57", lift=.014)
    # 초록으로 칠한 중앙로 어귀
    P_(Pg([(1555.2, 285.4), (1555.6, 283.2), (1555.2, 281.3), (1554.0, 279.0), (1560.2, 278.8), (1562.6, 282.4), (1564.2, 283.0), (1559.6, 285.0)]).intersection(sh), ("#2b7f5c", "stucco"), lift=.012); P_(Pg([(1553.6, 278.6), (1560.0, 278.4), (1557.4, 272.4), (1550.9, 274.6), (1551.2, 275.9)]).intersection(sh), "#8a5b4e", lift=.01)

def arrow(h, c, t, L=1.6, col=WH):
    c, t = np.array(c, float), np.array(t, float); n = np.array([-t[1], t[0]]); h.paint(Pg([c + t * a * L / 2 + n * b for a, b in ((-1, -.07), (.2, -.07), (.2, -.26), (1, 0), (.2, .26), (.2, .07), (-1, .07))]), col, lift=.018)

def bowrail(h, Q, col="#6f7f79", hh=.98):
    """굵은 검은 기둥 사이로 위로 살짝 굽은 가는 난간 석 줄"""
    D = h.W.D; bk = PL("#1e2022"); c = PL(col); Y = [h.gy(*q) for q in Q]; h.rails.append(LineString(Q))
    for (x, z), y in zip(Q, Y): cone_(D, x, z, y - .05, .085, .085, hh, bk, n=10); cone_(D, x, z, y + hh - .05, .085, .05, .05, bk, n=10); [cone_(D, x, z, y + e, .089, .089, .03, PL("#4a4e50"), n=10) for e in (.34, .58, .82)]
    for (a, ya), (b, yb) in zip(zip(Q, Y), zip(Q[1:], Y[1:])):
        for e in (.30, .54, .78):
            P = [V(a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + e + .13 * math.sin(math.pi * t), a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 7)]
            for p, q in zip(P, P[1:]): D.beam(p, q, .04, .04, c)

def wave(f, D, L, s0, z, P_, ph, amp, mid, th, cols, side):
    """옆판의 노란 띠: 물마루에서 굵게 시작해 가늘어지며 흘러요. s0: 다리 북서 끝에서 잰 거리의 시작, side=+1: 화면 왼쪽→오른쪽이 북서→남동"""
    n = max(1, int(L / .55))
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n
        def at(u): v = ((s0 + u) / P_ + ph) % 1.0; h_ = (v * 2) % 1.0; e = min(1, h_ / .07); t_ = (.98 * (1 - h_) ** .75 + .1) * e; return mid + amp * math.cos(2 * math.pi * v), max(.02, t_ * th), h_
        (ya, ta, ha), (yb, tb, hb) = at(a), at(b)
        if hb < ha: continue
        f.quad(D, [(a, ya - ta / 2, z), (b, yb - tb / 2, z), (b, yb + tb / 2, z), (a, ya + ta / 2, z)], cols[0]); f.quad(D, [(a, ya + ta / 2 - .035, z + .012), (b, yb + tb / 2 - .035, z + .012), (b, yb + tb / 2 + .02, z + .012), (a, ya + ta / 2 + .02, z + .012)], cols[1])

def disc(D, f, x, y, r, z, c, n=14): [D.tri(f.p(x, y, z), f.p(x + r * math.cos(a), y + r * math.sin(a), z), f.p(x + r * math.cos(b), y + r * math.sin(b), z), c) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]

def bridge(h):
    W, G, D = h.W, h.W.G, h.W.D; grey, rust = PL("#7b8286"), PL("#a8583a"); LN, LS = math.dist(N0, N1), math.dist(S0, S1); EX = 16.5; q3 = lambda p, y: V(p[0], y, p[1])
    # 바닥판: 위(자갈 밑)와 밑면(누런 콘크리트 상자보와 검은 쇠 테)
    E = lambda s, u: (N0 + (N1 - N0) * s) * (1 - u) + (S0 + (S1 - S0) * s) * u; NS = 10; bal = M("#8b857a", "heap"); tan = [M(c, "stucco") for c in ("#a89a74", "#b0a27b", "#9f9270", "#ab9d79")]; dark = [PL(c) for c in ("#1b2836", "#2a211d", "#1c2b27", "#242424", "#3a2620")]
    for i in range(NS): a, b = i / NS, (i + 1) / NS; G.quad(q3(E(a, 0), YD - .16), q3(E(a, 1), YD - .16), q3(E(b, 1), YD - .16), q3(E(b, 0), YD - .16), bal)
    nb = 11; w = 1 / nb
    for k in range(nb):
        for i in range(NS):
            a, b = i / NS, (i + 1) / NS; u0, u1 = k * w + (.0 if k == 0 else .11 * w), (k + 1) * w - (.0 if k == nb - 1 else .11 * w); c = tan[(k * 5 + i // 3) % 4]; G.quad(q3(E(a, u0), SOF), q3(E(b, u0), SOF), q3(E(b, u1), SOF), q3(E(a, u1), SOF), c)
            if k < nb - 1:
                v0, v1 = u1, (k + 1) * w + .11 * w; dc = dark[(k * 3) % 5]; G.quad(q3(E(a, v0), SOF - .07), q3(E(b, v0), SOF - .07), q3(E(b, v1), SOF - .07), q3(E(a, v1), SOF - .07), dc)
                for v, fl in ((v0, 0), (v1, 1)): q = [q3(E(a, v), SOF - .07), q3(E(b, v), SOF - .07), q3(E(b, v), SOF + .0), q3(E(a, v), SOF + .0)]; G.quad(*(q if fl else q[::-1]), dc)
    # 옆판과 방음벽
    for (A, B_, L, n_, se) in ((N0, N1, LN, np.array([.762, -.648]), 0), (S0, S1 + (S1 - S0) / LS * 1.7, LS + 1.7, np.array([-.7526, .6585]), 1)):      # 남서쪽 옆판은 다리 끝에서 옹벽 앞으로 1.7 m 더 나와요
        t = np.array([n_[1], -n_[0]]); d_ = (B_ - A) / L; fwd = float(t @ d_) > 0; m = int(round(L / (3.64 if se else 2.9))); pn = M("#cfcad0", "stucco") if not se else M("#e6e8ea", "stucco"); pn2 = shade(pn, .32); lil = M("#b7bee0", "stucco"); gl = M("#8f989c", "stucco"); gl2 = shade(gl, .3)
        for i in range(m):
            s0, s1 = L * i / m, L * (i + 1) / m; p, q = A + d_ * s0, A + d_ * s1; f = Fr(p if fwd else q, t, n_); l = s1 - s0; R = 8; hh = (PT - PB) / R; c = lil if se and EX + 22.6 < (s0 + s1) / 2 < EX + 29.4 else pn
            f.box(G, 0, l, PB, PT, -.12, .10, c, skip=""); f.box(G, 0, l, PB - .12, PB + .02, -.3, .2, PL("#b9bfc4"), skip="")
            for r in range(R): y = PB + hh * r; f.quad(D, [(0, y, .155), (l, y, .155), (l, y + hh - .03, .105), (0, y + hh - .03, .105)], c); f.quad(D, [(l, y, .155), (0, y, .155), (0, y, .10), (l, y, .10)], pn2)
            sv = s0 if fwd else L - s1; wave(f, D, l, sv, .172, 17.4, ((-1.3 - EX) / 17.4 if se else -19.62 / 17.4), .92, PB + 1.22, .92, (PL("#dcae45" if se else "#c9a13f"), PL("#8a5a24")), 1)
            # 방음벽: 북동쪽은 회색 널, 남서쪽은 투명한 큰 유리 넉 장
            f.box(D, -.07, .07, PB + .1, BT + .1, .0 if se else .02, .2, grey, skip="d")
            if se:
                gls = M("#b9ccd4", "plain"); f.box(G, .07, l - .07, PT, BT, .02, .05, gls, skip="d"); [f.box(D, .07, l - .07, y - .03, y + .03, .0, .09, grey, skip="b") for y in (PT + .05, (PT + BT) / 2)]; f.box(D, l / 2 - .03, l / 2 + .03, PT, BT, .0, .09, grey, skip="b")
            else:
                f.box(G, .07, l - .07, PT, BT, -.05, .05, gl, skip="d")
                for r in range(9): y = PT + (BT - PT) / 9 * r; f.quad(D, [(.07, y, .085), (l - .07, y, .085), (l - .07, y + .26, .052), (.07, y + .26, .052)], gl); f.quad(D, [(l - .07, y, .085), (.07, y, .085), (.07, y, .05), (l - .07, y, .05)], gl2)
            f.box(D, 0, l, BT, BT + .13, -.08, .14, rust, skip="d"); f.box(D, 0, l, BT, BT + .1, -.09, -.06, rust, skip="")
            wh = PL("#e9ebe8"); og = PL("#d99c46")
            for (P_, ph, amp, mid, th, c2) in ((8.7, .15, .5, PT + .62, .44, wh),) + (((11.6, .55, .62, PT + .62, .26, og),) if not se else ()):
                k = 6
                for j in range(k):
                    a, b = .08 + (l - .16) * j / k, .08 + (l - .16) * (j + 1) / k; g_ = lambda u: (mid + amp * math.sin(2 * math.pi * ((sv + u) / P_ + ph)), th * (.35 + .65 * abs(math.cos(math.pi * ((sv + u) / P_ + ph))))); (ya, ta), (yb, tb) = g_(a), g_(b); z = .1 if c2 is wh else .115; f.quad(D, [(a, ya - ta / 2, z), (b, yb - tb / 2, z), (b, yb + tb / 2, z), (a, ya + ta / 2, z)], c2)
        # 구슬(동그라미)
        ff = Fr(A if fwd else B_, t, n_); X = lambda s: s if fwd else L - s
        for k in range(-1, 7):
            s = EX + (64.6 if se else 52.2) - 17.4 * (k - 1)
            if 1 < s < L - 1: disc(D, ff, X(s), PB + 1.42, .34, .2, PL("#8a5a24"), 16); disc(D, ff, X(s), PB + 1.42, .29, .205, PL("#e9d9a8" if se else "#c9a13f"), 16)
        for k in range(1, int(L / 4.35)): disc(D, ff, 4.35 * k - 1.2, PT + .62 + .18 * (-1) ** k, .2, .125, PL("#f1f2ee"), 12)
        fence_(h, A + n_ * .1, B_ + n_ * .1, PB - .1, BT)
    # 교각 두 줄: 둥근 기둥 넷씩과 가로보
    for C, r, col, capc, e0, e1, cm in ((P1C, 1.25, "#b7b0a0", "#b3a98f", (1568.0, 306.95), (1548.6, 313.75), "stucco"), (P2C, 1.15, "#b8894c", "#a78f8f", (1548.2, 283.0), (1528.9, 290.4), "ashlar")):
        a, b = np.array(e0), np.array(e1); L = math.dist(a, b); t = (b - a) / L; nn_ = np.array([-t[1], t[0]]); f = Fr(a, t, nn_); cc = M(capc, "stucco"); f.box(G, 0, L, 4.3, SOF - .06, -.8, .8, cc, skip="")
        for x, z in C: g = h.gy(x, z); cone_(G, x, z, g - .3, r, r, 4.35 - g + .3, M(col, cm), n=20); h.W.fences.append([round(x, 2), round(z, 2), round(r, 2), round(g - .4, 2), 4.3])
        for u in (.35, L - .35):                                                        # 물받이관
            for v in ((1.0,) if C is P1C else (-1.0,)): x, z = f.uv(u, v * .95); g = h.gy(x, z); pc = PL("#9f8a5a" if C is P2C else "#8d8b84"); cone_(D, x, z, g, .08, .08, 4.2 - g, pc, n=8); D.beam(V(x, 4.15, z), f.p(u + (.9 if u < 1 else -.9), SOF - .15, v * .95), .15, .15, pc)
        if C is P2C:                                                                    # 가로보 옆의 둥근 볼트 줄
            for k in range(int(L / .95)):
                for v in (-.82, .82): u = .7 + k * .95; x, z = f.uv(u, v); disc(D, Fr(np.array(f.uv(u, v)), t * (1 if v > 0 else -1), nn_ * (1 if v > 0 else -1)), 0, 4.62, .1, .012, PL("#6f5f60"), 8)
        else: f.box(D, .9, 1.9, 4.5, 5.0, .8, .81, PL("#c98f2c"), skip="b"); f.box(D, L - 2.2, L - .6, 4.5, 5.1, -.81, -.8, PL("#cdb14e"), skip="")
    rg = np.random.default_rng(12)
    for C, n in ((P1C, 11), (P2C, 13)):
        a, b = np.array(C[0], float), np.array(C[-1], float); t = (b - a) / math.dist(a, b); m = np.array([-t[1], t[0]])
        for k in range(n): u = rg.uniform(-.8, math.dist(a, b) + .8); v = rg.choice([-1, 1]) * rg.uniform(1.0, 1.5); c = a + t * u + m * v; min(math.dist(c, q) for q in C) > 1.35 and rockw(G, tuple(c), rg.uniform(.3, .6), rg.uniform(.25, .5), h, rg)
    # 남동쪽 끝벽: 널 자국이 난 콘크리트, 검은 문
    a, b = np.array([1588.35, 329.45]), np.array([1568.5, 336.6]); L = math.dist(a, b); t = (b - a) / L; n_ = np.array([-t[1], t[0]]); n_ = n_ if n_[1] < 0 else -n_; f = Fr(a if float(np.array([n_[1], -n_[0]]) @ t) > 0 else b, np.array([n_[1], -n_[0]]), n_); g0 = 1.4; cw = M("#8d897f", "stucco")
    f.box(G, 0, L, g0, SOF + .02, -.4, .0, cw, skip="d"); rg = np.random.default_rng(3)
    for x in np.arange(.2, L - .1, .34): f.box(D, x, x + .22, 2.1, SOF - .25 - .3 * rg.uniform(), .0, .03, M(("#827d73", "#96918690"[:7], "#7a766d")[int(rg.integers(3))], "stucco"), skip="b")
    for x, w_ in ((5.0, 1.8), (L - 4.6, 2.2)): f.box(D, x, x + w_, 2.05, 4.1, .02, .07, PL("#3f4244"), skip="b"); f.box(D, x + .1, x + w_ - .1, 2.1, 4.0, .07, .08, PL("#2f3233"), skip="b")
    h.walls.append(LineString([tuple(a), tuple(b)])); fence_(h, a, b, 1.2, SOF)
    # 북서쪽 끝벽: 분홍빛 벽, 막아 놓은 활꼴 굴 하나, 앞의 가는 기둥들. 북동쪽 뒤는 막힌 벽(어림)
    pk, tr_, dk = M("#a78c7d", "stucco"), M("#cbb99d", "stucco"), PL("#4a443e")
    def side(a, b, inn, col):
        L = math.dist(a, b); t = (b - a) / L; n_ = np.array([-t[1], t[0]]); n_ = n_ if n_ @ np.array(inn) > 0 else -n_; tt = np.array([n_[1], -n_[0]]); f = Fr(a if float(tt @ t) > 0 else b, tt, n_); f.box(G, 0, L, 1.1, SOF + .02, -.4, .0, col, skip="d"); fence_(h, a, b, 1.0, SOF); h.walls.append(LineString([tuple(a), tuple(b)])); return f, L, (lambda u: u if float(tt @ t) > 0 else L - u)
    side(N0, np.array([1536.57, 268.49]), (-.76, .65), M("#7f776d", "stucco")); f, L, X = side(S0, N0, (.65, .76), pk)
    c = X(4.4); R0, R1 = 1.75, 2.2; yb = 3.35
    for k in range(14):
        u, v = math.pi * k / 14, math.pi * (k + 1) / 14; e = .8; f.quad(G, [(c + R0 * math.cos(u), yb + e * R0 * math.sin(u), .07), (c + R1 * math.cos(u), yb + e * R1 * math.sin(u), .07), (c + R1 * math.cos(v), yb + e * R1 * math.sin(v), .07), (c + R0 * math.cos(v), yb + e * R0 * math.sin(v), .07)], tr_); D.tri(f.p(c, yb, .02), f.p(c + R0 * math.cos(u), yb + e * R0 * math.sin(u), .02), f.p(c + R0 * math.cos(v), yb + e * R0 * math.sin(v), .02), dk)
    f.box(D, c - R0, c + R0, 1.3, yb, .0, .02, dk, skip="b"); f.box(D, c - R0 + .15, c - .1, 1.4, yb + .1, .02, .05, PL("#7f8688"), skip="b"); f.box(D, c + .1, c + R0 - .15, 1.4, yb + .1, .02, .05, PL("#767d80"), skip="b"); f.box(D, c - .22, c + .22, yb + 1.33, yb + 1.86, .06, .12, tr_, skip="b")
    for u in (c - R1, c + R0): f.box(G, u, u + .45, 1.2, yb, .0, .12, tr_, skip="b")
    for u, w_, z_, col in ((.0, .95, .55, "#8d5a4a"), (7.4, .4, .4, "#a89284"), (11.0, .4, .4, "#a89284"), (15.0, .4, .4, "#a89284")): u0, u1 = sorted((X(u), X(u + w_))); f.box(G, u0, u1, 1.1, SOF, .0, z_, M(col, "stucco"), skip="d")
    d_ = (S1 - S0) / LS; ns = np.array([-.7526, .6585]); tq = np.array([ns[1], -ns[0]]); fw = Fr(S0, tq, ns); sg = 1 if float(tq @ d_) > 0 else -1; q0, q1 = sorted((-sg * 1.5, sg * .05)); fw.box(G, q0, q1, 1.1, 7.5, -.6, .36, M("#c9b793", "gtile"), skip="d")      # 옛 축대와 다리 끝 사이 틈막이
    u0, u1 = sorted((X(7.8), X(12.4))); f.box(G, u0, u1, 1.3, 1.86, .5, 1.7, M("#a9a498", "stucco"), top=M("#6a5c48", "turf"), skip=""); h.walls.append(LineString([f.uv(u0, 1.7), f.uv(u1, 1.7)])); fence_(h, np.array(f.uv(u0, 1.7)), np.array(f.uv(u1, 1.7)), 1.0, 2.2); h.shrubs([tuple(f.uv(u0 + .6 + .75 * k, 1.1)) for k in range(5)], (.2, .34))
    # 높이 제한 문: 길 위를 가로지르는 격자 보와 두 기둥, 파란 표지·신호등
    a, b = np.array([1568.75, 305.05]), np.array([1550.3, 283.2]); st = PL("#a9b0b4"); L = math.dist(a, b); t = (b - a) / L; n_ = np.array([.762, -.648]); f = Fr(a, t, n_); y0, y1 = 6.35, 7.75
    for y in (y0, y1): f.box(D, -.4, L + .4, y - .07, y + .07, -.07, .07, st, skip="")
    m = int(L / 1.35)
    for k in range(m): u0, u1 = L * k / m, L * (k + 1) / m; D.beam(f.p(u0, y0 if k % 2 else y1, 0), f.p(u1, y1 if k % 2 else y0, 0), .06, .06, st); D.beam(f.p(u1, y0, 0), f.p(u1, y1, 0), .05, .05, st)
    for u in (0.0, L):
        for v in (-.28, .28): x, z = f.uv(u, v); g = h.gy(x, z); cone_(G, x, z, g, .14, .13, 9.6 - g, st, n=10)
        x, z = f.uv(u, 0); g = h.gy(x, z); f.box(G, u - .45, u + .45, g - .1, g + .22, -.7, .7, M("#b5b1a6", "stucco"), skip=""); [f.box(D, u - .05, u + .05, y, y + .08, -.3, .3, st, skip="") for y in np.arange(g + 1, 9.4, 1.4)]; W.fences.append([round(x, 2), round(z, 2), .5, round(g - .3, 2), 6.0])
    fo = Fr(np.array(f.uv(0, 0)), np.array([-.648, -.762]), n_); W.sign(Fr(np.array(f.uv(L * .52, .12)), fo.t, n_), 0, 7.05, 0, 2.0, .85, "제한높이 4.2m", ("#2a62b0", "#f3f5f4"), sub=None); disc(D, Fr(np.array(f.uv(L * .66, .12)), fo.t, n_), 0, 7.05, .42, .0, PL("#c8322c"), 18); disc(D, Fr(np.array(f.uv(L * .66, .13)), fo.t, n_), 0, 7.05, .32, .0, PL("#f2f2ee"), 18); W.sign(Fr(np.array(f.uv(L * .66, .14)), fo.t, n_), 0, 7.05, 0, .5, .34, "4.2", ("#f2f2ee", "#22262a"), bare=True)
    for u in (.59, .73):
        g_ = Fr(np.array(f.uv(L * u, .14)), fo.t, n_); g_.box(D, -.62, .62, 6.86, 7.24, .0, .16, PL("#24282a"), skip=""); [disc(D, g_, x, 7.05, .14, .165, PL(c), 12) for x, c in ((-.4, "#5a2320"), (0, "#5a4a20"), (.4, "#37c26a"))]
    # 다리 옆 보조등
    for s in np.linspace(.12, .9, 7): c = E(s, .5); W.lamps.append([round(float(c[0]), 2), round(SOF - .3, 2), round(float(c[1]), 2)])

def square(h):
    """광장: 낮은 세모 단과 난간, 돌계단, 바위 샘, 게시판, 표지"""
    W, G, D = h.W, h.W.G, h.W.D; hi_ = 1.95 + .12
    # 돌계단 두 자락
    for a, b in (((1570.9, 315.4), (1575.6, 318.8)), ((1575.9, 318.85), (1582.6, 319.5))):
        a, b = np.array(a), np.array(b); L = math.dist(a, b); t = (b - a) / L; n_ = np.array([-t[1], t[0]]); n_ = n_ if n_[1] < 0 else -n_; m = (a + b) / 2; lo = m + n_ * 1.05; g = h.gy(*lo); h.flight(tuple(lo), tuple(m - n_ * .02), L, g, hi_, 3, "#a3a19b", "stone", .4)
        for k in range(3): c0, c1 = a + n_ * (1.05 - .35 * k), b + n_ * (1.05 - .35 * k); y = g + (hi_ - g) * (k + 1) / 3 + .006; D.beam(V(c0[0], y, c0[1]), V(c1[0], y, c1[1]), .06, .012, PL("#6f6e6a"))
    c = (1575.75, 318.4); f = Fr(c, np.array([.985, .17])); f.box(G, -.28, .28, h.gy(*c) - .1, hi_ + .32, -.35, .35, M("#8b8780", "stone"), skip="")
    # 세모난 낮은 단과 난간, 빈 펼침막 틀
    T_ = [(1562.65, 315.85), (1570.75, 315.45), (1569.3, 319.6)]; top = hi_ + .42; cc = M("#c3c1ba", "stucco")
    for (a, b) in zip(T_, T_[1:] + T_[:1]):
        a, b = np.array(a), np.array(b); t = (b - a) / math.dist(a, b); n_ = np.array([-t[1], t[0]]); cen = np.mean(T_, 0); n_ = n_ if (n_ @ (cen - a)) < 0 else -n_; f = Fr(a if float(np.array([n_[1], -n_[0]]) @ t) > 0 else b, np.array([n_[1], -n_[0]]), n_); L = math.dist(a, b); f.box(G, 0, L, 1.3, top, -.2, .0, cc, skip="d"); fence_(h, a, b, 1.2, top + .9)
    cap(G, Pg(T_), top + .012, M("#a9a69e", "slab")); h.rail([(1570.4, 315.65), (1563.1, 316.05), (1566.0, 318.0)], .95, "#2b2d2e", 1.5, 4, .035, y=lambda u: top, block=False)
    f = Fr((1566.9, 315.5), np.array([-.9988, .049]), np.array([-.049, -.9988])); f.box(D, -2.4, 2.4, top + .1, top + 1.05, -.02, .02, PL("#dcdcd4"), skip=""); f.box(D, -2.2, -.9, top + .2, top + .95, .02, .025, PL("#6f7470"), skip="b")
    # 바위 샘(물 없는 둥근 못)
    c = np.array([1566.4, 328.6]); g = h.gy(*c); P_ = [(c[0] + 2.1 * math.cos(a), c[1] + 1.8 * math.sin(a)) for a in np.linspace(0, 6.2832, 19)]; h.wall(P_, g + .3, "#8a8780", mat="stone", th=.22, side=tw(P_, tuple(c)), y0=g - .3, step=.6); cap(G, Pg(P_), g + .1, M("#6d6a62", "heap")); rg = np.random.default_rng(8)
    from paeru_china4 import boulder
    for x, z, w_, hh in ((0, 0, .85, 1.75), (.8, .35, .7, 1.05), (-.8, .2, .6, .8), (.2, -.8, .6, .7), (1.2, -.4, .45, .6), (-.3, .85, .6, .55)): a = rg.uniform(0, 3); boulder(G, Fr(c + (x, z), np.array([math.cos(a), math.sin(a)])), w_, w_ * .8, g - .1, g + hh, rg)
    W.fences.append([round(float(c[0]), 2), round(float(c[1]), 2), 2.0, round(g - .3, 2), round(g + 1.4, 2)])
    # 바닥에 새긴 놀이판
    f = Fr((1576.0, 328.9), np.array([.78, .62])); b_ = [f.uv(x, z) for x, z in ((-1.9, -1.4), (1.9, -1.4), (1.9, 1.4), (-1.9, 1.4))]; y = h.gy(1576, 328.9) + .012; [D.beam(V(p[0], y, p[1]), V(q[0], y, q[1]), .06, .01, PL("#d3d1ca")) for p, q in zip(b_, b_[1:] + b_[:1])]; [disc_flat(D, f.uv(x, z), .14, y + .004, "#d3d1ca") for x in (-1.2, -.4, .4, 1.2) for z in (-.6, .6)]
    # 참외전로 쪽 난간, 신호 기둥
    L = LineString(KP[-7:]).parallel_offset(.42, "left"); h.rail(list(shapely.ops.substring(L, 7.0, L.length - .4).coords), .85, "#222426", 1.7, 4, .04)
    # 볼라드
    for x, z in ((1574.2, 309.9), (1572.8, 308.8), (1571.6, 307.9), (1551.8, 317.9), (1553.2, 319.2), (1554.5, 320.9)): h.bollard(x, z, col="#26292b", h=.85, r=.085, band="#e6e6e2")
    # 가로등, 회색 안내 기둥, 파란 틀 지도판, 표지, 이름판
    lampwood(h, 1576.6, 311.9, math.radians(-45)); g = h.gy(1575.8, 310.9); f = Fr((1575.9, 311.0), np.array([-.80, -.60]), np.array([.60, -.80])); f.box(G, -.38, .38, g, g + 2.15, -.09, .09, PL("#7f878b"), skip=""); f.box(D, -.3, .3, g + .25, g + 1.95, .09, .1, PL("#4b5358"), skip="b"); disc(D, f, 0, g + 1.7, .15, .11, PL("#e2b93a"), 14); W.fences.append([1575.9, 311.0, .4, round(g - .3, 2), round(g + 2, 2)])
    def panel(x, z, d, w_, hh, base, frame, face, legs=PL("#8d9396"), t_="", th=.1, title=None):
        d = np.array(d, float); d /= np.hypot(*d); f = Fr((x, z), np.array([d[1], -d[0]]), d); g = h.gy(x, z); [f.box(D, e * w_ / 2 - .04, e * w_ / 2 + .04, g, g + base + hh, -.04, .04, legs, skip="") for e in (-1, 1)]; f.box(G, -w_ / 2, w_ / 2, g + base, g + base + hh, -th / 2, th / 2, PL(frame), skip=""); [f.box(D, -w_ / 2 + .08, w_ / 2 - .08, g + base + .08, g + base + hh - (.3 if title else .08), s * th / 2, s * th / 2 + .006, PL(face), skip="b") if s > 0 else f.box(D, -w_ / 2 + .08, w_ / 2 - .08, g + base + .08, g + base + hh - .08, -th / 2 - .006, -th / 2, PL(face), skip="") for s in (1, -1)]
        title and W.sign(f, 0, g + base + hh - .16, th / 2 + .012, w_ * .8, .2, title, (frame, "#f4f5f2"), bare=True); W.fences.append([*(round(float(v), 2) for v in (*f.uv(-w_ / 2, 0), *f.uv(w_ / 2, 0))), round(g - .3, 2), round(g + base + hh, 2)]); return f, g
    f, g = panel(1579.0, 314.6, (.6, -.8), 1.5, 1.75, .35, "#2f62b0", "#e3e8ea", title="배다리 안내"); rg = np.random.default_rng(6)
    for k in range(9): a, b = rg.uniform(-.6, .6, 2), rg.uniform(.55, 1.6, 2); D.beam(f.p(a[0], g + b[0], .066), f.p(a[1], g + b[1], .066), .03, .004, PL(("#c9b06a", "#8fae7a", "#9ab4cc")[k % 3]))
    f, g = panel(1580.4, 316.2, (.6, -.8), 1.9, .75, .55, "#e9e9e4", "#dfe6ee"); f.box(D, -.85, .85, g + 1.0, g + 1.14, .06, .066, PL("#3f7fc0"), skip="b")
    for x, z, w_, hh, face in ((1587.4, 322.0, 1.15, 1.7, "#aeb8ba"), (1588.35, 323.3, 1.15, 1.7, "#c9cdc6")): panel(x, z, (.45, -.89), w_, hh, .35, "#6f7678", face)
    def pole(x, z, hh, col="#8d9294", r=.035): g = h.gy(x, z); cone_(D, x, z, g - .05, r, r, hh, PL(col), n=8); W.fences.append([round(x, 2), round(z, 2), .1, round(g - .3, 2), round(g + 2.2, 2)]); return g
    def to(x, z, ax, az): n = np.array([ax - x, az - z], float); n /= np.hypot(*n); return Fr((x, z), np.array([n[1], -n[0]]), n)
    x, z = 1582.0, 317.4; g = pole(x, z, 2.9); f = to(x, z, 1572, 303); [D.tri(*[f.p(a, g + 2.35 + b, zz) for a, b in ((-r, -r * .58), (r, -r * .58), (0, r * 1.16))], PL(c)) for r, zz, c in ((.44, .04, "#c8322c"), (.34, .05, "#e8b82a"))]; f.box(D, -.16, .16, g + 2.24, g + 2.32, .055, .06, PL("#22262a"), skip="b")
    x, z = 1583.0, 318.4; g = pole(x, z, 2.9); f = to(x, z, 1572, 303); disc(D, f, 0, g + 2.6, .32, .04, PL("#c8322c"), 18); disc(D, f, 0, g + 2.6, .25, .05, PL("#f4f4f0"), 18); W.sign(f, 0, g + 2.6, .06, .4, .3, "30", ("#f4f4f0", "#22262a"), bare=True)
    x, z = 1586.9, 321.4; g = h.gy(x, z); bl = PL("#3f78a8"); cone_(G, x, z, g, .16, .13, .5, bl, n=10); cone_(G, x, z, g + .4, .09, .07, 5.6, bl, n=10); D.beam(V(x, g + 5.6, z), V(x + 3.4, g + 5.9, z - 3.2), .08, .08, bl); W.fences.append([x, z, .16, round(g - .3, 2), round(g + 2.4, 2)]); D.cbox((x + 3.4, g + 5.7, z - 3.2), (.22, .3, .22), PL("#2b2f31"))
    # 배전함 둘, 나무 두 그루, 낮은 철망
    for x, z, w_, hh in ((1585.4, 323.6, 1.7, 1.1), (1587.3, 325.0, 1.5, 1.1)): f = Fr((x, z), np.array([-.83, -.55]), np.array([.55, -.83])); g = h.gy(x, z); f.box(G, -w_ / 2, w_ / 2, g, g + hh, -.35, .35, M("#8d9288", "stucco"), skip=""); f.box(D, -w_ / 2 - .04, w_ / 2 + .04, g + hh, g + hh + .05, -.4, .4, PL("#a9aca4"), skip=""); [f.box(D, -w_ / 2 + e, -w_ / 2 + e + .02, g + .08, g + hh - .08, .35, .36, PL("#6f7470"), skip="b") for e in (w_ / 3, w_ * 2 / 3)]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-w_ / 2, 0), *f.uv(w_ / 2, 0))), round(g - .3, 2), round(g + 1.3, 2)])
    for x, z, t_ in ((1587.2, 327.4, 6.4), (1585.0, 326.4, 4.6)): h.tree(x, z, t_, "pine"); W.fences.append([x, z, .3, 1.6, 4])
    h.shrubs([(1583.4 + .7 * k, 324.8 + .5 * k) for k in range(6)], (.35, .6)); h.rail([(1580.9, 320.8), (1584.2, 323.4)], 1.0, "#9fb08f", 1.1, 5, .03)

def disc_flat(D, c, r, y, col, n=12): [D.tri(V(c[0], y, c[1]), V(c[0] + r * math.cos(b), y, c[1] + r * math.sin(b)), V(c[0] + r * math.cos(a), y, c[1] + r * math.sin(a)), PL(col)) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]

def corner(h):
    """길 가운데 난간, 주황 봉, 북서 모퉁이의 전통혼수거리 문·말·등대·기둥들"""
    W, G, D = h.W, h.W.G, h.W.D; L = LineString(MED); L = shapely.ops.substring(L, .3, L.length - .2); P_, Y_ = h.rail(list(L.coords), .82, "#2b2927", 2.3, 2, .05)
    for p, y in zip(P_, Y_):
        t = np.array([.92, -.4])
        for e in (-.09, .09): q = np.array(p) + t * e; cone_(D, q[0], q[1], y, .07, .07, .98, PL("#2b2927"), n=8); cone_(D, q[0], q[1], y + .8, .076, .076, .07, PL("#e0b72e"), n=8)
    for x, z in ((1580.9, 294.6), (1580.7, 296.3), (1580.5, 298.0), (1580.3, 299.7), (1580.1, 301.3), (1579.8, 302.9)):
        g = h.gy(x, z); cone_(D, x, z, g, .17, .13, .06, PL("#2a2c2d"), n=10); cone_(D, x, z, g + .05, .05, .045, .75, PL("#dd4a26"), n=8); [cone_(D, x, z, g + y, .054, .054, .07, PL("#f1eee6"), n=8) for y in (.42, .6)]; W.fences.append([x, z, .1, round(g - .3, 2), round(g + .9, 2)])
    # 전통혼수거리 문
    a, b = np.array([1554.5, 282.4]), np.array([1561.7, 279.8]); L = math.dist(a, b); t = (b - a) / L; n_ = np.array([-t[1], t[0]]); n_ = n_ if n_[1] > 0 else -n_; f = Fr(a, t, n_); br, ye = PL("#7a4a3e"), PL("#e2bd3a")
    for u in (0, L):
        for v in (-.22, .22): x, z = f.uv(u, v); g = h.gy(x, z); cone_(G, x, z, g, .09, .09, 1.9, ye, n=10); cone_(G, x, z, g + 1.9, .085, .085, 2.5 if (u == 0) == (v < 0) or True else 3.0, br, n=10)
        x, z = f.uv(u, 0); W.fences.append([round(x, 2), round(z, 2), .32, 1.1, 4.0])
    N_ = 16; yb = lambda u: 4.85 + .75 * math.sin(math.pi * u / L); yt = lambda u: 6.35 + .8 * math.sin(math.pi * u / L); pc = M("#9a5648", "stucco")
    for k in range(N_):
        u0, u1 = L * k / N_, L * (k + 1) / N_
        for s in (1, -1): q = [(u0, yb(u0), s * .16), (u1, yb(u1), s * .16), (u1, yt(u1), s * .16), (u0, yt(u0), s * .16)]; f.quad(G, q if s > 0 else q[::-1], pc)
        f.quad(D, [(u0, yt(u0), .16), (u1, yt(u1), .16), (u1, yt(u1), -.16), (u0, yt(u0), -.16)], shade(pc, .2)); f.quad(D, [(u0, yb(u0), -.16), (u1, yb(u1), -.16), (u1, yb(u1), .16), (u0, yb(u0), .16)], shade(pc, .35))
    for s in (1, -1):
        fs = f if s > 0 else Fr(np.array(f.uv(L, 0)), -t, -n_)
        for i, (c, col) in enumerate(zip("전통혼수거리", ("#e9b93a", "#e9b93a", "#4f93d6", "#e9b93a", "#d9d4c4", "#d9d4c4"))): u = L * .36 + .72 * i; W.sign(fs, u, (yb(u) + yt(u)) / 2, .18, .66, .8, c, ("#9a5648", col), bare=True)
        for u in (1.15, L - .9): disc(D, fs, u, (yb(u) + yt(u)) / 2, .46, .165, PL("#4e2b26"), 20); disc(D, fs, u, (yb(u) + yt(u)) / 2, .39, .17, PL("#9a5648"), 20); [fs.box(D, u - .22 + .15 * k, u - .15 + .15 * k, (yb(u) + yt(u)) / 2 - .24, (yb(u) + yt(u)) / 2 + .24, .17, .176, PL("#4e2b26"), skip="b") for k in range(4)]
        disc(D, fs, 2.0, (yb(2.0) + yt(2.0)) / 2 + .05, .42, .18, PL("#d0366a"), 20); disc(D, fs, 2.0, (yb(2.0) + yt(2.0)) / 2 + .05, .3, .185, PL("#f0c9b8"), 18)
    for u in (-.45, L - .15):                                                            # 양 끝의 색동 판
        f.box(G, u, u + .6, 4.55, 7.0, -.24, .24, PL("#d99ab8"), skip=""); [f.box(D, u + .02, u + w_, 4.6, y, s0, s1, PL(c), skip="") for w_, y, c in ((.5, 6.3, "#4f93d6"), (.38, 5.7, "#e2bd3a")) for s0, s1 in ((.24, .25), (-.25, -.24))]
    f.box(D, L * .42, L * .42 + 2.6, 3.95, 4.75, -.02, .02, PL("#e2b33a"), skip="")
    # 말 조각
    c = np.array([1560.4, 279.2]); g = h.gy(*c); f = Fr(c, np.array([.94, .34])); hb = PL("#7c3524"); dk_ = PL("#3a2019")
    def ell(x, y, z, rx, ry, rz, col, n=10, m=7):
        for i in range(m):
            p0, p1 = math.pi * i / m - math.pi / 2, math.pi * (i + 1) / m - math.pi / 2
            for j in range(n): a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; v = lambda p, a: f.p(x + rx * math.cos(p) * math.cos(a), y + ry * math.sin(p), z + rz * math.cos(p) * math.sin(a)); q = [v(p0, a1), v(p0, a0), v(p1, a0), v(p1, a1)]; G.quad(*q, col)
    ell(0, g + 1.12, 0, .72, .3, .26, hb); ell(-.5, g + 1.2, 0, .32, .33, .25, hb); D.beam(f.p(.5, g + 1.2, 0), f.p(.92, g + 1.85, 0), .26, .3, hb); ell(1.08, g + 1.86, 0, .3, .13, .11, hb); D.beam(f.p(.44, g + 1.45, 0), f.p(.86, g + 1.98, 0), .07, .16, dk_); D.beam(f.p(-.78, g + 1.3, 0), f.p(-.98, g + .55, 0), .12, .14, dk_); ell(-.1, g + 1.3, .02, .3, .14, .25, PL("#d9b8a0"))
    for x, z in ((.45, .15), (.45, -.15), (-.52, .15), (-.52, -.15)): D.beam(f.p(x, g, z), f.p(x, g + 1.0, z), .1, .12, hb); D.beam(f.p(x, g, z), f.p(x, g + .1, z), .12, .14, dk_)
    W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.8, 0), *f.uv(.8, 0))), round(g - .3, 2), round(g + 1.8, 2)])
    # 등대 꼬마, 가로등·감시 기둥, 붉은 상자, 신호 기둥
    x, z = 1549.2, 284.0; g = h.gy(x, z); [cone_(G, x, z, g + y, r0, r1, hh, PL(c), n=12) for y, r0, r1, hh, c in ((0, .42, .42, .16, "#b9b4a8"), (.16, .3, .22, 1.35, "#efece4"), (1.51, .28, .28, .07, "#3f8f8a"), (1.58, .2, .2, .28, "#d8dcd8"), (1.86, .27, .27, .06, "#b8322c"), (1.92, .24, .03, .3, "#b8322c"))]; W.fences.append([x, z, .4, round(g - .3, 2), round(g + 1.9, 2)])
    for x, z, r, hh in ((1554.0, 285.0, .13, 8.2), (1574.3, 277.9, .08, 8.0), (1576.7, 276.7, .11, 8.6), (1553.3, 283.6, .08, 7.6)):
        g = h.gy(x, z); st = PL("#9aa3a8" if r != .11 else "#5b6266"); cone_(G, x, z, g, r + .1, r + .06, .25, st, n=10); cone_(G, x, z, g + .2, r, r * .7, hh, st, n=10); W.fences.append([x, z, .22, round(g - .3, 2), round(g + 2.4, 2)])
    g = h.gy(1574.3, 277.9); D.beam(V(1574.3, g + 7.6, 277.9), V(1574.9, g + 8.0, 280.3), .07, .07, PL("#9aa3a8")); D.cbox((1575.0, g + 8.0, 280.6), (.3, .1, .6), PL("#3a3f42")); g = h.gy(1576.7, 276.7); D.beam(V(1576.7, g + 7.0, 276.7), V(1579.6, g + 7.2, 283.0), .1, .1, PL("#5b6266")); f = Fr((1578.6, 280.8), np.array([-.42, -.91]), np.array([.91, -.42])); f.box(D, -1.0, 1.0, g + 6.75, g + 7.1, -.1, .1, PL("#24282a"), skip=""); [disc(D, f, -.75 + .5 * k, g + 6.92, .13, .105, PL(c), 12) for k, c in enumerate(("#5a2320", "#5a4a20", "#2f8f55", "#37c26a"))]
    f = Fr((1576.5, 277.0), np.array([.91, -.42]), np.array([.42, .91])); f.box(G, -.5, .1, g + 2.6, g + 3.9, -.25, .25, PL("#5d6468"), skip=""); W.sign(Fr((1554.0, 285.0), np.array([-.42, .91]) * -1.0, np.array([.91, .42])), .75, 1.5 + 5.6, .06, 1.3, .36, "중앙로", ("#2a62b0", "#f3f5f4"), back=True); W.sign(Fr((1574.3, 277.9), np.array([.91, -.42]), np.array([.42, .91])), -.8, 1.5 + 5.4, .1, 1.3, .36, "송림로", ("#2a62b0", "#f3f5f4"), back=True)
    g = h.gy(1553.3, 283.6); D.cbox((1553.0, g + 3.4, 283.9), (.5, .75, .35), PL("#d9431f"))
    x, z = 1564.0, 281.0; g = h.gy(x, z); cone_(D, x, z, g, .04, .04, 2.9, PL("#8d9294"), n=8); f = Fr((x, z), np.array([.42, -.91]), np.array([.91, .42])); disc(D, f, 0, g + 2.6, .32, .05, PL("#c8322c"), 18); disc(D, f, 0, g + 2.6, .25, .06, PL("#2a55a0"), 18); W.sign(f, 0, g + 1.95, .05, .5, .55, "주정차금지", ("#eceeec", "#2a55a0"), bare=True)
    for e in (-.5, .5): x_, z_ = 1564.0 + e * .9, 281.0 - e * .42; g = h.gy(x_, z_); [cone_(D, x_, z_, g + .16 * k, .06, .06, .16, PL(("#e0b72e", "#c8322c")[k % 2]), n=8) for k in range(5)]
    # P2 옆 둥근 난간과 볼라드
    bowrail(h, [(1523.9, 286.7), (1525.9, 289.0), (1528.1, 291.3), (1531.1, 292.75)])
    # 다리 북동쪽 밑의 낮은 담과 조각돌 받침
    a, b = np.array([1537.2, 268.9]), np.array([1543.4, 276.2]); h.wall([tuple(a), tuple(b)], 2.75, "#a5a49c", mat="stucco", th=.22, side=1, y0=1.1, capc="#b9b6ac"); fence_(h, a, b, 1.1, 2.9); h.walls.append(LineString([tuple(a), tuple(b)]))
    c = np.array([1544.5, 277.7]); g = h.gy(*c); f = Fr(c, np.array([.98, -.2])); bz = M("#cdb98e", "stucco"); w0, w1, hh = .95, .55, 1.35
    for (x0, z0, x1, z1) in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1)): f.quad(G, [(x0 * w0, g, z0 * .5), (x1 * w0, g, z1 * .5), (x1 * w1, g + hh, z1 * .32), (x0 * w1, g + hh, z0 * .32)], bz)
    f.quad(G, [(-w1, g + hh, .32), (w1, g + hh, .32), (w1, g + hh, -.32), (-w1, g + hh, -.32)], bz); rg = np.random.default_rng(2)
    for k in range(26): u, v = rg.uniform(-.85, .85), rg.uniform(.06, .94); w_ = w0 + (w1 - w0) * v; z = .5 - .18 * v; disc(D, f, u * w_, g + hh * v, rg.uniform(.05, .09), z + .012, PL(("#a8643f", "#b5744a", "#8f5236")[k % 3]), 7)
    W.fences.append([round(float(c[0]), 2), round(float(c[1]), 2), .9, round(g - .3, 2), round(g + 1.5, 2)])
