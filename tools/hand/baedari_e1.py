"""금곡로 동쪽: 배다리헌책방거리 정류장 앞(배다리 사랑방 · DOAHN DESIGN), 길 건너 분홍 집과 명성에스피, 금곡로11번길 어귀(월천 아-트 공장 · 배다리 아트스테이 1930). (2027-01-02)

자리와 높이: 카카오 거리사진 네 곳(2026년 8월)에서 바라본 각도로 풀고 건물 자료(국토교통부)에 맞췄어요. 가까운 줄 오차 0.5 m 안팎.
어림한 것: 집 뒤와 옥상, 담벼락 그림(실제 그림을 베끼지 않고 빛깔 조각으로), 나무 우듬지, 사랑방 옥외 계단의 안쪽.
비운 것: 전화번호, 펼침막과 벽보의 글, 회사·모임 무늬, 읽히지 않는 작은 글씨."""
from cnkit import *
import baedari_book as B1
from baedari_book import Pg, P, body, lampwood
import baedari_zones as BZ
ZONE = BZ.ZE1
GY = 1.73                                                                          # 길 높이(보도는 +0.12)
CTL = [(1683, 322, 1.74), (1685, 315, 1.72), (1690, 316, 1.73), (1690, 323, 1.76), (1690, 330, 1.84), (1695, 316, 1.7), (1700, 313, 1.67), (1700, 320, 1.72), (1705, 313, 1.64), (1710, 311, 1.62), (1708, 317, 1.66), (1690, 308, 1.72), (1696, 307, 1.72), (1702, 305, 1.69), (1709, 304, 1.64), (1680, 305, 1.67), (1680, 298, 1.64), (1686, 300, 1.7), (1684, 308, 1.7), (1677, 308, 1.68), (1676, 300, 1.66)]
GONE = []
def fence_(h, a, b, y0, y1): h.W.fences.append([*(round(float(v), 2) for v in (*a, *b)), round(float(y0), 2), round(float(y1), 2)])
zc = lambda x: 316.8 - .318 * (x - 1690.8)                                         # 노란 가운데 줄(카메라 일곱 곳을 한꺼번에 풀어 다시 구함)
SK = [(1676.0, 324.9), (1681.8, 323.1), (1687.0, 321.95), (1692.1, 320.6), (1703.0, 317.32), (1713.5, 314.17)]      # 남쪽 보도 턱
NK = [(1682.35, 296.0), (1682.3, 301.0), (1682.35, 305.0), (1682.7, 307.4), (1683.4, 309.0), (1684.6, 310.15), (1686.2, 310.5), (1688.2, 310.45), (1693.0, 309.95), (1698.0, 308.75), (1704.0, 307.2), (1713.7, 304.65)]      # 북쪽 보도 턱(옆길 모퉁이부터)
WK = [(1677.9, 295.5), (1678.0, 301.0), (1678.2, 306.0), (1678.6, 310.0), (1678.5, 312.5)]                                    # 옆길 서쪽 보도 턱
T = lambda m: 391.5 - (m - 2.5) * 100                                             # 길 위 m → P 의 화소
YL, WH = "#dfa926", "#e9e7df"
BD, BS, B9E, BP, BM = [(1687.95, 324.0), (1679.4, 326.2), (1681.9, 335.7), (1689.9, 333.0)], [(1693.1, 325.4), (1708.2, 320.7), (1710.8, 329.6), (1706.3, 331.0), (1706.0, 329.9), (1700.4, 331.7), (1694.5, 330.0)], [(1674.7, 304.95), (1674.5, 297.5), (1667.0, 297.4), (1667.0, 304.9)], [(1688.1, 306.0), (1697.5, 305.1), (1696.7, 296.9), (1687.7, 300.0)], [(1697.9, 305.5), (1710.5, 302.9), (1709.0, 294.6), (1697.2, 296.0)]
BR = [(1674.75, 308.55), (1674.7, 305.0), (1667.0, 304.95), (1667.0, 308.35)]

def build():
    h = Hand("bbe1", ZONE, CTL, seed=733, join="baedari_e1", free=[BZ.ZE2]); h.snap = 1; W = h.W; Z = h.Z
    H0 = unary_union([Pg(q).buffer(-.06) for q in (BD, BS, B9E, BP, BM, BR)]); h.add("conc", H0, lift=-.03, walk=False)
    south = Pg([*SK, (1713, 340), (1676, 340)]); north = Pg([*NK, (1713.5, 290), (1682.35, 290)]); west = Pg([*WK, (1676, 312.5), (1660, 312), (1660, 290), (1677.9, 290)])
    bed = Pg([(1684.5, 307.3), (1686.8, 307.9), (1687.5, 306.2), (1687.5, 297.0), (1684.6, 297.0), (1684.3, 303.0)]); h.add("soil", bed.intersection(north), col="#8a7350", lift=.10, walk=False)
    planter = Pg([(1702.2, 321.0), (1707.6, 319.35), (1707.95, 320.55), (1702.55, 322.25)]); h.add("soil", planter.intersection(south), col="#6f5a40", lift=.42, walk=False)
    alley = Pg([(1688.1, 326.6), (1693.6, 326.6), (1694.6, 338), (1689.4, 338)]); h.add("road", alley.intersection(south), col="#5f6062", lift=.06)
    cob = Pg([(1688.0, 325.0), (1687.6, 323.9), (1693.0, 322.35), (1702.2, 319.95), (1702.6, 322.4), (1694, 327), (1688.2, 327)]); h.add("walk", cob.intersection(south), col="#6f7174", mat="bpave")      # 사랑방 앞 짙은 돌블록
    h.add("walk", south, col="#cbc6b8", mat="sq30"); h.add("walk", west, col="#cfc4ae", mat="sq30"); h.add("walk", north, col="#cfc6b0", mat="sq30")
    hexr = Pg([(1677, 290), (1683, 290), (1683, 304.6), (1677, 304.6)]); h.add("road", hexr, col="#77767a", mat="bpave"); h.add("road", Z.difference(h.used), col="#6b6c6e")
    h.kerbed(("walk",), ("road",), gutter=.62, col="#c9c4b6"); h.crossing(1677.9, 308.1, 1.9); h.crossing(1682.8, 307.9, 1.9)
    marks(h); h.bake(); h.late()
    doahn(h); sarang(h); pink(h); ms(h); corner(h); street(h)
    s_ = lambda x, z, y=.08: [round(x, 2), round(h.gy(x, z) + y, 2), round(z, 2)]; h.spots = {"k-stop": s_(1692.0, 322.4)}
    return h

def marks(h):
    """길에 칠한 것: 노란 줄, 버스 자리 흰 네모와 '버스', 세워 두는 자리, 옆길 횡단보도, 점자 블록"""
    Q = h.paint; L = lambda d, a, b, n=12: [(x, zc(x) + d(x) if callable(d) else zc(x) + d) for x in np.linspace(a, b, n)]; kz = lambda x: float(np.interp(x, [p[0] for p in SK], [p[1] for p in SK])); YK = lambda x: kz(x) - zc(x) - float(np.interp(x, [1700, 1740], [1.0, 1.6]))
    Q(L(0, 1688.1, 1712.5), YL, .15)                                             # 가운데 줄은 정지선까지만(네거리 안에는 없어요)
    for e in (0, -.24): Q(L(lambda x: YK(x) + .24 * float(np.clip((1686.5 - x) / 3, 0, 1)) + e, 1681.0, 1686.5), YL, .12)
    Q(L(YK, 1696.4, 1712.7), YL, .15)
    for g in (NK[1:], WK):                                                             # 옆길과 모퉁이의 노란 줄
        ln = LineString(g); s_ = 1 if g is not WK else -1
        for d in (.78, 1.0): q = ln.parallel_offset(d, "left" if s_ < 0 else "left", join_style=1)
        for d in ((.8, 1.03) if g is not WK else (.8,)):
            q = ln.parallel_offset(d, "left" if g is not WK else "right", join_style=1); cut_ = sbox(1670, 306.2, 1690, 309.6).union(sbox(1688.5, 300, 1720, 320)); Q(q.difference(cut_).buffer(.06, cap_style=2).intersection(h.Z), YL)
    # 버스 자리
    u = np.array((.967, -.253)); n = np.array((.253, .967)); o = np.array((1686.45, kz(1686.45) - 3.15)); at = lambda a, b: tuple(o + u * a + n * b); LL = 9.9; WW = 2.2
    for a, b in ((at(0, WW), at(0, 0)), (at(0, 0), at(LL, 0)), (at(LL, 0), at(LL, WW))): Q([a, b], WH, .15)
    from paeru_china6 import wtext
    class Flat:
        """길바닥에 눕힌 글씨 틀"""
        def __init__(s, c, up): s.c, s.u = np.array(c, float), np.array(up, float); s.r = np.array((-s.u[1], s.u[0]))
        def p(s, x, y, z): q = s.c + s.r * x + s.u * y; return V(q[0], float(h.gy(*q)) + .012 + z, q[1])
    h.late = lambda: [wtext(h.W.D, Flat(at(7.3, 1.1), u), 0, 0, 0, 1.25, 2.5, "버", WH, .002), wtext(h.W.D, Flat(at(3.9, 1.1), u), 0, 0, 0, 1.25, 2.5, "스", WH, .002)]
    # 세워 두는 자리 줄과 모퉁이 흰 줄, 화살표
    for a, b in ((1694.4, 1697.4), (1701.6, 1704.3), (1706.2, 1708.8)): Q([(x, float(np.interp(x, [p[0] for p in NK[3:]], [p[1] for p in NK[3:]])) + 1.85) for x in np.linspace(a, b, 3)], WH, .14)
    Q([(1688.2, 317.5), (1689.6, 312.6)], WH, .3); Q(LineString(NK[7:]).parallel_offset(.82, 'right', join_style=1).intersection(sbox(1691, 290, 1713.5, 312)).buffer(.06, cap_style=2), WH)                                 # 서쪽으로 가는 차의 정지선
    c = np.array((1693.2, zc(1693.2) - 1.75)); t = -u; m = np.array((-t[1], t[0])); Q(Pg([tuple(c + t * a + m * b) for a, b in ((-1.7, -.09), (.4, -.09), (.4, -.34), (1.7, 0), (.4, .34), (.4, .09), (-1.7, .09))]), WH)
    for x in (1678.85, 1679.95, 1681.05, 1682.05 - .1): Q(Pg([(x - .27, 306.7), (x + .27, 306.7), (x + .27, 309.2), (x - .27, 309.2)]), WH, lift=.022)
    for q in ([(1676.5, 306.9), (1678.0, 306.9), (1678.0, 308.9), (1676.5, 308.9)], [(1682.9, 306.5), (1684.1, 306.9), (1684.3, 308.4), (1683.2, 308.6)]): Q(Pg(q), ("#d6ac34", "bpave"), lift=.012, trim=False)
    for x, z in ((1697.1, 318.0), (1690.6, 319.4), (1684.4, 314.6)): Q(Point(x, z).buffer(.38, 14), "#5b5550", lift=.01); Q(Point(x, z).buffer(.28, 12), "#6f6a62", lift=.014)
    for x, z, r, c in ((1693.2, 323.2, .36, "#2b2c2f"), (1692.35, 323.5, .36, "#2b2c2f"), (1700.6, 322.35, .24, "#7a5238"), (1699.2, 322.75, .24, "#2b2c2f"), (1702.1, 321.75, .24, "#3a3a3c")): Q(Point(x, z).buffer(r, 12), c, lift=.014, trim=False)
    Q(Pg([(1703.05, 322.35), (1705.1, 321.72), (1705.4, 322.6), (1703.35, 323.25)]), "#1f2023", lift=.014, trim=False) if False else None
    for x, z, a in ((1696.4, 319.6, -.26), (1688.4, 321.75, -.26), (1677.9, 303.2, 1.57)): t = np.array((math.cos(a), math.sin(a))); m = np.array((-t[1], t[0])); Q(Pg([tuple(np.array((x, z)) + t * p + m * q) for p, q in ((-.5, -.2), (.5, -.2), (.5, .2), (-.5, .2))]), "#2f3032", lift=.012)

def px(h, f, L): """왼쪽 끝에서 u m 를 화소로 쓰는 P"""; return P(h, f, L, 0, L * 100, gy=GY, sc=.01)

def doahn(h):
    """DOAHN DESIGN(금곡로 12-1): 긴 잿빛 벽돌 2층, 1층은 쇠판과 까만 유리"""
    W, G, D = h.W, h.W.G, h.W.D; gr = ("#92929a", "brick"); fs = body(h, BD, GY + .1, GY + 8.05, gr, [(1683.7, 325.1), (1688.9, 328.5)], side=gr, par=0, roof="#8f9092"); (f, L), (e, Le) = fs; p = px(h, f, L); q = lambda uw: (L - uw) * 100      # uw: 서쪽 끝에서 잰 m
    p.box(-4, L * 100 + 4, T(8.2), T(8.02), -.3, .08, "#55575b"); [p.box(q(u) - .6, q(u) + .6, T(8.0), T(3.7), .0, .006, "#5a5b60", skip="b") for u in (2.95, 5.95)]
    for a, b, n in ((.5, 2.35, 2), (3.55, 5.5, 2), (6.8, 8.35, 2)): p.box(q(b) - 4, q(a) + 4, T(6.75), T(5.05), .0, .03, "#26282b"); p.win(q(b), q(a), T(6.7), T(5.1), n, "#26282b", "#26282b", z=.03, bar=.07)
    mt = M("#a39f95", "stucco"); md = M("#8b877d", "stucco"); p.box(0, L * 100, T(3.72), T(.0), .0, .03, mt); p.box(0, L * 100, T(3.74), T(3.66), .0, .09, md)
    W.sign(f, p.X(q(4.55)), GY + 3.3, .16, 5.0, .78, "DOAHN DESIGN", ("#a39f95", "#1d1f21"), bare=True)
    f.quad(G, [(-L / 2 - .15, GY + 2.5, 1.0), (L / 2 + .15, GY + 2.5, 1.0), (L / 2 + .15, GY + 3.0, .04), (-L / 2 - .15, GY + 3.0, .04)], M("#4e4640", "stucco")); f.quad(G, [(L / 2 + .15, GY + 2.48, 1.0), (-L / 2 - .15, GY + 2.48, 1.0), (-L / 2 - .15, GY + 2.98, .03), (L / 2 + .15, GY + 2.98, .03)], M("#3a3430", "stucco")); f.box(D, -L / 2 - .15, L / 2 + .15, GY + 2.38, GY + 2.52, .96, 1.04, PL("#3f3833"), skip="")
    for a, b in ((.0, .58), (2.35, 2.8), (6.3, 6.72), (8.3, L)): p.box(q(b), q(a), T(2.95), T(.0), .0, .16, md); [p.box(q(a) - 2 - k * 13, q(a) - 1 - k * 13, T(2.95), T(.1), .16, .165, "#6f6b62", skip="b") for k in range(1, int((b - a) / .13))]
    p.shop(q(2.35), q(.58), T(2.45), T(.62), 1, "silver", "#3c4642", 6, seed=12); p.box(q(2.35), q(.58), T(.62), T(.0), .0, .12, mt); p.shop(q(8.3), q(6.72), T(2.45), T(.62), 1, "silver", "#3c4642", 6, seed=17); p.box(q(8.3), q(6.72), T(.62), T(.0), .0, .12, mt)
    p.box(q(6.3), q(2.8), T(2.62), T(2.42), .0, .1, md); p.shop(q(6.3), q(5.55), T(2.42), T(.1), 1, "silver", "#2a2f31", 4, seed=3); p.shop(q(3.5), q(2.8), T(2.42), T(.1), 1, "silver", "#2a2f31", 4, seed=4); p.box(q(5.55), q(3.5), T(2.42), T(.06), .02, .05, "#15171a"); p.box(q(4.55), q(4.5), T(2.42), T(.06), .05, .09, "#8f8c84"); [p.box(q(u) - 2, q(u) + 2, T(1.5), T(.75), .1, .17, "#c9c5bb") for u in (4.72, 4.33)]
    p.sign(q(8.72), q(8.4), T(2.3), T(1.85), "12-1", "#d9d4c6", "#4a4a48", z=.17, dep=.03, th=.6); p.box(-4, L * 100 + 4, T(.1), T(-.2), .0, .28, M("#bdb8ac", "stone")); glow(h, f, 0, GY + 2.2, 1.0)
    # 골목 쪽 벽: 2층 창 넷, 물받이, 작은 문
    pe = px(h, e, Le); flip = np.dot(np.array(e.uv(1, 0)) - np.array(e.uv(0, 0)), np.array((0., 1.))) > 0; v = lambda s: (s if flip else Le - s) * 100      # s: 앞(북쪽) 모서리에서 안으로
    for a, b in ((.5, 1.8), (3.0, 4.6), (5.3, 6.2), (7.3, 8.3)):
        if b < Le - .1: x0, x1 = sorted((v(a), v(b))); pe.win(x0, x1, T(6.7), T(5.1), 2, "#26282b", "#26282b", z=.0, bar=.07)
    x0, x1 = sorted((v(4.9), v(5.75))); pe.box(x0, x1, T(2.2), T(.1), .0, .05, "#55575b"); x0, x1 = sorted((v(2.5), v(2.56))); pe.box(x0, x1, T(8.0), T(.1), .0, .08, "#4a4c50"); pe.box(0, Le * 100, T(8.2), T(8.02), -.3, .06, "#55575b")

def sarang(h):
    """배다리 사랑방(금곡로 14): 짙은 벽돌 탑, 노란 판 벽, 서쪽은 노란 틀을 두른 옥상 쉼터, 파란 차양과 나무 창틀"""
    W, G, D = h.W, h.W.G, h.W.D; A, B = np.array(BS[0]), np.array(BS[1]); L = math.dist(A, B); t = (A - B) / L; nn = np.array((t[1], -t[0])); nn = nn if nn[1] < 0 else -nn; m = lambda u, d: tuple(A - t * u - nn * d)      # u: 서쪽 끝에서, d: 안으로
    ye = ("#dfa01c", "spanel"); bk = ("#63676a", "brick"); YT, YF = GY + 8.3, GY + 3.95
    wst = [m(.0, .0), m(5.0, .0), BS[5], BS[6]]; est = [m(5.0, .0), BS[1], BS[2], BS[3], BS[4], BS[5]]
    (fw, Lw), = body(h, wst, GY + .12, YF, ("#b9975c", "hwood"), [m(2.5, 0)], side=("#63676a", "brick"), par=0, roof="#9a8f80"); (fe, Le), = body(h, est, GY + .12, YT, ye, [m(10.4, 0)], side=("#c9952a", "spanel"), par=0, roof="#a3a29c")
    f = Fr((A + B) / 2, t, nn); X = lambda u: L / 2 - u; bx = lambda a, b, y0, y1, z0, z1, c, mt=None, **k: f.box(mt or (G if (b - a) * (y1 - y0) > 1 else D), X(b), X(a), GY + y0, GY + y1, z0, z1, M(*c) if isinstance(c, tuple) else (PL(c) if isinstance(c, str) else c), **k); p = px(h, f, L); q = lambda u: (L - u) * 100
    # 벽돌 탑
    bx(4.85, 11.1, .1, 9.0, -4.6, .12, bk, skip=""); bx(4.8, 11.15, 8.98, 9.08, -4.65, .17, "#3a3c40", skip="")
    W.sign(f, X(6.8), GY + 8.35, .17, 3.1, .78, "배다리 사랑방", ("#4c4e52", "#e9eaec"), bare=True); W.sign(f, X(6.75), GY + 8.84, .17, 2.6, .24, "배다리주민공동이용시설", ("#4c4e52", "#dfe1e4"), bare=True)
    W.sign(f, X(7.85), GY + 3.85, .17, 3.7, .62, "배다리 옛 손만두", ("#4c4e52", "#eceae4"), bare=True); disc_(D, f, X(10.25), GY + 3.85, .2, .15, PL("#e9e7e2"))
    # 파란 차양
    f.quad(G, [(X(14.4), GY + 2.95, 1.25), (X(5.5), GY + 2.95, 1.25), (X(5.5), GY + 3.42, .13), (X(14.4), GY + 3.42, .13)], M("#2459b8", "stucco")); f.quad(G, [(X(5.5), GY + 2.93, 1.25), (X(14.4), GY + 2.93, 1.25), (X(14.4), GY + 3.4, .12), (X(5.5), GY + 3.4, .12)], M("#183f86", "stucco")); bx(5.5, 14.4, 2.74, 2.96, 1.22, 1.28, "#1f4fa8", skip="")
    # 1층 유리(나무빛 틀): 아래는 뿌연 유리
    wd = "#b79357"
    def glass(a, b, y0, y1, cols, rails, fr_, z=.0, seed=5):
        f_ = W.F; f_.quad(f.uv(X(b), z + .02), f.uv(X(a), z + .02), GY + y0, GY + y1, M("#3d423f", "plain"), "shop", n=max(1, len(cols) + 1), ch=y1 - y0, seed=seed, sash="wood")
        bx(a, b, y0, fr_, z + .03, z + .05, "#c3c9c8", mt=D, skip="b"); [bx(u - .04, u + .04, y0, y1, z + .04, z + .12, wd, mt=D, skip="b") for u in (a + .04, *cols, b - .04)]; [bx(a, b, y - .04, y + .04, z + .04, z + .12, wd, mt=D, skip="b") for y in (y0 + .04, *rails, y1 - .04)]
    glass(5.75, 10.15, .2, 2.95, (6.85, 7.95, 9.05), (1.2, 2.25), 1.18, z=.12, seed=23); bx(7.2, 7.65, 1.45, 2.05, .2, .22, "#d9d63a", mt=D, skip="b")
    glass(.0, 4.85, .2, 3.3, (.5, 1.6, 2.7, 3.78), (.98, 1.95), .96, z=.0, seed=29); bx(1.7, 2.65, 1.1, 2.0, .12, .14, "#2f6fb5", mt=D, skip="b"); bx(.75, 1.15, 1.25, 1.75, .12, .14, "#e6e8ea", mt=D, skip="b"); bx(4.85, 5.75, .1, 3.4, .0, .16, bk)
    # 문간
    bx(11.1, 12.95, .1, 2.75, .0, .03, "#1b1c1f", mt=G); p.door(q(12.75), q(11.3), T(2.45), T(.12), "black", "#33383a", z=.05); bx(13.0, 13.4, 1.1, 2.1, .0, .05, "#c9b487", mt=D); glow(h, f, X(12), GY + 2.3, .8)
    # 잿빛 처마: 서쪽으로 갈수록 높아지고 골목 위로 내밀어요
    c = PL("#9b9ea1"); a0, a1, y0, y1 = -1.2, 5.6, 3.72, 2.98
    P8 = [f.p(X(u), GY + (y0 + (y1 - y0) * (u - a0) / (a1 - a0)) + e, z) for e in (0, .3) for u, z in ((a0, .62), (a1, .62), (a1, -.1), (a0, -.1))]
    for i in ((0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0), (2, 3, 7, 6)): G.quad(*[P8[k] for k in i], c); G.quad(*[P8[k] for k in i[::-1]], c)
    # 노란 틀(옥상 쉼터)
    Y_ = M(*ye); bx(-.18, .38, 3.6, 7.75, -.62, .04, Y_, skip=""); bx(.38, 4.85, 6.95, 7.75, -.62, .04, Y_, skip=""); bx(.38, 4.85, 3.4, 4.15, -.5, .03, Y_, skip=""); g = Fr(m(-.18, 2.5), -nn, -t) if False else None
    ws = Fr(np.array(m(-.18, 2.3)), nn, np.array(t)); wb = lambda a, b, y0, y1, z0, z1, c_: ws.box(G, a, b, GY + y0, GY + y1, z0, z1, c_, skip="")      # 서쪽 옆 틀(앞에서 안으로 4.6 m)
    wb(-2.3, 2.3, 6.95, 7.75, -.56, .0, Y_); wb(-2.3, -1.75, 3.6, 7.0, -.56, .0, Y_); wb(-2.3, 2.3, 3.6, 4.1, -.5, .0, Y_)
    for a, b in ((-1.7, 1.7),): [ws.box(D, a, b, GY + y, GY + y + .05, -.2, -.14, PL("#8fa7ad"), skip="") for y in (4.5, 4.85, 5.2)]; [ws.box(D, x, x + .05, GY + 4.1, GY + 5.25, -.2, -.14, PL("#8fa7ad"), skip="") for x in np.arange(a, b + .1, .85)]
    bx(.42, 4.8, 4.15, 5.2, -.34, -.3, "#d9dcd8", mt=D, skip="")                            # 난간 안 가림막(펼침막 글은 비웠어요)
    for k in range(9): u = .5 + k * .5; f.quad(G, [(X(u + .46), GY + 6.05, -.7), (X(u), GY + 6.05, -.7), (X(u), GY + 6.75, -4.3), (X(u + .46), GY + 6.75, -4.3)], M("#6a3a30" if k % 2 else "#74433a", "stucco")); f.quad(G, [(X(u), GY + 6.03, -.7), (X(u + .46), GY + 6.03, -.7), (X(u + .46), GY + 6.73, -4.3), (X(u), GY + 6.73, -4.3)], M("#5a3028", "stucco"))
    bx(.4, 4.85, 6.0, 6.12, -.74, -.64, "#3a2b27", mt=D, skip=""); [bx(u, u + .08, 3.95, 6.05, -.74, -.66, "#3a2b27", mt=D, skip="") for u in (.5, 4.7)]
    # 동쪽 노란 벽의 창
    jn = "#b98316"; [bx(u - .008, u + .008, .3, 8.25, .0, .008, jn, mt=D, skip="b") for u in np.arange(11.6, L, .58)]; bx(11.1, L + .03, 8.22, 8.36, -.3, .05, "#c98f1c", skip="")
    bx(11.95, 15.6, 5.28, 6.02, .0, .05, "#8f6b3a", mt=D); [p.win(q(b), q(a), T(5.97), T(5.33), 1, "#8f6b3a", "#8f6b3a", z=.05) for a, b in ((12.0, 13.1), (13.15, 14.3), (14.35, 15.55))]; p.win(q(11.9), q(11.15), T(7.1), T(5.33), 1, "#8f6b3a", "#8f6b3a", z=.02, mid=.38, low=1)
    for a in (10.9, 13.4, 15.7): D.beam(f.p(X(a), YT, -.6), f.p(X(a), YT + .95, -.6), .05, .05, PL("#b9bec2"))
    [D.beam(f.p(X(11.2), YT + y, -.6), f.p(X(15.7), YT + y, -.6), .04, .04, PL("#b9bec2")) for y in (.35, .65, .93)]
    # 서쪽 옆: 유리벽, 뒤로 이어지는 잿빛 처마, 노란 틀의 뒷기둥, 쉼터 뒤쪽 쇠계단
    gw = Fr(np.array(m(.0, 2.4)), nn, np.array(t)); W.F.quad(gw.uv(-2.35, .02), gw.uv(2.35, .02), GY + .15, GY + 3.5, M("#33393a", "plain"), "shop", n=4, ch=3.35, seed=37, sash="wood"); gw.box(D, -2.35, 2.35, GY + .15, GY + .95, .03, .05, PL("#a9b0b0"), skip="b")
    [gw.box(D, x - .045, x + .045, GY + .1, GY + 3.55, .04, .13, PL("#8f6f45"), skip="b") for x in np.linspace(-2.3, 2.3, 5)]; [gw.box(D, -2.35, 2.35, GY + y - .04, GY + y + .04, .04, .12, PL("#8f6f45"), skip="b") for y in (.16, .98, 1.95, 2.9, 3.5)]
    Q8 = [gw.p(x, GY + y + e, z) for e in (0, .28) for x, y, z in ((3.02, 3.72, 1.14), (3.02, 3.72, -.1), (-2.6, 3.5, -.1), (-2.6, 3.5, 1.14))]
    for i in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)): G.quad(*[Q8[k] for k in i], c); G.quad(*[Q8[k] for k in i[::-1]], c)
    sb = lambda u, y: V(*(lambda w: (w[0], GY + y, w[1]))(m(u, 5.2))); dk = PL("#33363a")
    for d in (4.75, 5.6): pa, pb = [V(*(lambda w: (w[0], GY + y, w[1]))(m(u, d))) for u, y in ((.7, 4.0), (4.7, 7.9))]; D.beam(pa, pb, .06, .22, dk); D.beam(pa + V(0, .95, 0), pb + V(0, .95, 0), .05, .05, dk); [D.beam(pa + (pb - pa) * k, pa + (pb - pa) * k + V(0, .95, 0), .035, .035, dk) for k in (.04, .28, .52, .76, .98)]
    for k in range(16): u = .85 + k * .25; w0 = Fr(np.array(m(u, 5.18)), t, nn); w0.box(D, -.13, .13, GY + 4.1 + k * .245, GY + 4.14 + k * .245, -.42, .42, dk, skip="")
    # 화단: 낮은 턱과 소나무 셋, 화분
    R = [(1702.15, 320.95), (1707.65, 319.3), (1708.0, 320.5), (1702.5, 322.2)]; [h.wall([a, b], GY + .5, "#b9b5aa", mat="stone", th=.16, side=1) for a, b in zip(R[:1] + R[1:2], R[1:2] + R[2:3])] if False else None
    for a, b in ((R[3], R[0]), (R[0], R[1]), (R[1], R[2])): c = (np.array(a) + b) / 2; l = math.dist(a, b); tt = (np.array(b) - a) / l; Fr(c, tt).box(G, -l / 2 - .07, l / 2 + .07, GY - .2, GY + .56, -.08, .08, M("#b7b3a8", "stone"), skip="d"); fence_(h, a, b, GY - .3, GY + 1.2)
    for x, z, hh in ((1704.0, 321.0, 3.1), (1705.6, 320.5, 3.6), (1707.0, 320.1, 2.7)): tree_mark(G, x, GY + .35, z, hh, "pine", post=False)
    for x, z, r in ((1703.0, 321.2, .42), (1704.8, 320.7, .4), (1706.4, 320.2, .45), (1707.4, 320.0, .36)): bush_mark(D, x, GY + .62, z, r, "shrub", .9)
    for x, z in ((1701.5, 321.9), (1701.1, 322.3)): g = h.gy(x, z); cone_(D, x, z, g, .15, .2, .36, PL("#8a5a44"), n=9); bush_mark(D, x, g + .62, z, .3, "shrub", 1.2)

def disc_(D, f, u, y, r, z, c, n=14): [D.tri(f.p(u, y, z), f.p(u + r * math.cos(a), y + r * math.sin(a), z), f.p(u + r * math.cos(b), y + r * math.sin(b), z), c) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]
def pink(h):
    """분홍 집(금곡로 13-1): 골진 판 윗벽, 파란 간판 자리, 벽을 타는 빛깔 관"""
    W, G, D = h.W, h.W.G, h.W.D; pk = ("#a9638c", "stucco"); (f, L), (e, Le) = body(h, BP, GY + .1, GY + 6.5, pk, [(1692.8, 305.55), (1687.9, 303.0)], side=pk, par=0, roof="#a8a49c"); flip = f.uv(1, 0)[0] > f.uv(-1, 0)[0]; X = lambda u: (u - L / 2) if flip else (L / 2 - u)      # u: 서쪽 끝에서
    def bx(a, b, y0, y1, z0, z1, c, mt=None, **k): x0, x1 = sorted((X(a), X(b))); f.box(mt or D, x0, x1, GY + y0, GY + y1, z0, z1, M(*c) if isinstance(c, tuple) else PL(c), **k)
    p = px(h, f, L); q = lambda a, b: sorted(((X(a) + L / 2) * 100, (X(b) + L / 2) * 100))
    [bx(u, u + .03, 5.75, 6.5, .0, .05, "#9a4f7a", skip="b") for u in np.arange(.6, L, .78)]; bx(-.05, L + .05, 6.48, 6.6, -.3, .1, "#a85788", mt=G, skip=""); bx(-.03, L + .03, 2.55, 2.72, .0, .22, "#c27aa4", mt=G); bx(-.03, L + .03, 5.68, 5.76, .0, .1, "#c27aa4", mt=G)
    bx(.42, 3.42, 4.25, 5.62, .02, .1, "#2f94b8", mt=G); [bx(u, u + .05, 5.75, 5.95, .05, .4, "#3a3c40") for u in (1.0, 1.9, 2.8)]                             # 파란 간판(그림은 비웠어요)
    W.sign(f, X(2.45), GY + 5.1, .115, 1.5, .42, "잠시섬", ("#2f94b8", "#eaf4f6"), bare=True)
    bx(3.48, 8.95, 4.1, 5.62, .0, .04, "#eceae6", mt=G)
    for a, b, gl in ((3.55, 4.85, "#6f6a68"), (4.9, 6.1, "#b9c3c6"), (6.15, 7.5, "#b9c3c6"), (7.55, 8.88, "#6f6a68")): x0, x1 = q(a, b); p.win(x0, x1, T(5.55), T(4.18), 1, "#f0efec", gl, z=.04)
    def pipe(pts, c, r=.065): [G.beam(f.p(X(a[0]), GY + a[1], .18 + (a[2] if len(a) > 2 else 0)), f.p(X(b[0]), GY + b[1], .18 + (b[2] if len(b) > 2 else 0)), r * 2, r * 2, PL(c)) for a, b in zip(pts, pts[1:])]
    pipe([(.9, 3.1), (.9, 3.58), (3.15, 3.58)], "#e6c42c"); pipe([(3.15, 3.6), (3.15, 3.2)], "#d8622c"); pipe([(3.15, 3.2), (5.3, 3.16), (5.3, 2.85)], "#8a5ab0"); pipe([(4.3, 3.2), (4.3, 3.85), (6.3, 3.85), (6.3, 5.15)], "#2fa79c"); pipe([(5.75, 4.65), (6.75, 4.65), (6.75, 3.22), (8.95, 3.22)], "#e6c42c"); pipe([(6.1, 3.36), (5.42, 3.36), (5.42, .15)], "#d8622c"); pipe([(9.2, .15), (9.2, 4.5)], "#2fa79c"); pipe([(9.2, 4.6), (9.42, 4.6)], "#c8402c")
    x0, x1 = q(.5, 1.38); p.door(x0, x1, T(2.42), T(.12), "silver", "#3d4446", z=.03); p.sign(*q(1.5, 1.82), T(1.95), T(1.5), "13-1", "#e6dcc0", "#4a3a2a", z=.02, dep=.03, th=.6); x0, x1 = q(1.9, 5.05); p.shop(x0, x1, T(2.45), T(.32), 2, "silver", "#3a4143", 5, seed=8); bx(1.9, 5.05, .1, .32, .0, .1, "#c9c4bb", mt=G)
    bx(5.15, 5.65, .1, 2.55, .0, .1, pk, mt=G); x0, x1 = q(5.7, 7.1); p.shop(x0, x1, T(2.45), T(.2), 1, "silver", "#3a4143", 5, seed=9); x0, x1 = q(7.15, 8.5); p.door(x0, x1, T(2.42), T(.12), "white", "#cfd3d2", z=.04); [bx(a, a + .3, 1.9, 2.2, .1, .22, "#8a8f92") for a in (.05, .05)]; bx(.05, .33, 1.35, 1.75, .1, .22, "#b9b2a0"); glow(h, f, X(5), GY + 2.2, .9)
    # 서쪽(화단 쪽) 벽
    bx(-.05, L + .05, -.1, .14, .0, .16, ("#bdb8ac", "stone"), mt=G)
def ms(h):
    """(주)명성에스피(금곡로 15): 흰 잿빛 돌판 2층, 서쪽 끝만 한 층 높아요"""
    W, G, D = h.W, h.W.G, h.W.D; st = ("#cbcbcd", "stucco"); (f, L), = body(h, BM, GY + .1, GY + 7.0, st, [(1704.2, 304.2)], side=("#b9b8b8", "stucco"), par=0, roof="#a5a5a3"); flip = f.uv(1, 0)[0] > f.uv(-1, 0)[0]; X = lambda u: (u - L / 2) if flip else (L / 2 - u); p = px(h, f, L); q = lambda a, b: sorted(((X(a) + L / 2) * 100, (X(b) + L / 2) * 100))
    def bx(a, b, y0, y1, z0, z1, c, mt=None, **k): x0, x1 = sorted((X(a), X(b))); f.box(mt or D, x0, x1, GY + y0, GY + y1, z0, z1, M(*c) if isinstance(c, tuple) else PL(c), **k)
    bx(-.0, 2.5, 6.95, 8.5, -5.2, .0, st, mt=G, skip="d"); bx(-.05, 2.55, 8.48, 8.58, -5.25, .05, "#8f9194", mt=G, skip=""); bx(2.5, L + .05, 6.98, 7.08, -.3, .05, "#8f9194", mt=G, skip="")
    [bx(-.0, L if y < 6.9 else 2.5, y - .008, y + .008, .0, .008, "#a2a2a5", skip="b") for y in (3.7, 4.3, 4.9, 5.5, 6.1, 6.7, 7.3, 7.9)]; [bx(u - .008, u + .008, 3.2, 6.95, .0, .008, "#a2a2a5", skip="b") for u in (1.95, 3.95, 7.1, 9.8)]
    for a, b, y0, y1 in ((.75, 1.65, 6.15, 7.9), (.75, 1.65, 3.9, 5.55)): x0, x1 = q(a, b); p.win(x0, x1, T(y1), T(y0), 1, "#24272a", "#24272a", z=.02, bar=.07, mid=.28, low=1)
    for a, b, y0, y1 in ((2.5, 3.5, 4.5, 5.6), (4.55, 6.5, 4.5, 5.65), (7.95, 10.2, 4.45, 5.65)): x0, x1 = q(a, b); p.win(x0, x1, T(y1), T(y0), 2, "#24272a", "#24272a", z=.02, bar=.06); bx(a + .06, (a + b) / 2, y0 + .06, y1 - .06, .035, .045, "#8f8c88", skip="b")
    x0, x1 = q(11.45, 12.0); p.win(x0, x1, T(5.7), T(4.5), 1, "#24272a", "#24272a", z=.02, bar=.06)
    W.sign(f, X(5.0), GY + 3.55, .07, 3.0, .62, "(주)명성에스피", ("#c3c3c6", "#3a3c40"), bare=True); bx(-.05, L + .05, 2.62, 3.1, .0, .16, ("#b2b2b4", "stone"), mt=G)
    for a, b in ((.0, .85), (1.7, 1.85), (3.65, 4.15), (6.7, 7.9), (10.6, L)): bx(a, b, .0, 2.65, .0, .08, ("#c2c2c4", "stucco"), mt=G)
    x0, x1 = q(.9, 1.7); p.door(x0, x1, T(2.3), T(.1), "black", "#54504a", z=.02); bx(1.85, 3.65, .1, 2.55, .0, .05, ("#d9d9d6", "rib"), mt=G); [bx(1.85, 3.65, y, y + .03, .05, .07, "#b9b9b6", skip="b") for y in np.arange(.25, 2.5, .16)]; p.sign(*q(3.75, 4.05), T(2.5), T(1.95), "15", "#e6dcc0", "#4a3a2a", z=.1, dep=.03, th=.7)
    x0, x1 = q(4.2, 6.65); p.shop(x0, x1, T(2.55), T(.25), 2, "silver", "#58605c", 5, seed=31); x0, x1 = q(7.95, 10.55); p.shop(x0, x1, T(2.55), T(.25), 2, "silver", "#58605c", 5, seed=33); bx(7.1, 7.5, 1.5, 1.8, .08, .26, "#b8607a"); bx(-.05, L + .05, -.1, .14, .0, .16, ("#bdb8ac", "stone"), mt=G)
    o = np.array(f.uv(X(5.4), 1.0)); g = h.gy(*o); cone_(D, o[0], o[1], g, .14, .2, .42, PL("#b0694a"), n=9); [cone_(D, *(f.uv(X(u), .6)), h.gy(*f.uv(X(u), .6)), .14, .03, .5, PL("#d8432c"), n=9) for u in (4.5, 6.3)]
def corner(h):
    """금곡로11번길 서쪽: 월천 아-트 공장(붉은 벽돌과 남색 앞면, 흰 산 물결), 배다리 아트스테이 1930(붉은 벽돌 2층, 빛깔 조각 담벼락)"""
    W, G, D = h.W, h.W.G, h.W.D; rb = ("#8c3a32", "brick"); (f, L), = body(h, BR, GY + .1, GY + 7.0, rb, [(1674.7, 306.8)], side=rb, par=0, roof="#9a978f"); flip = f.uv(1, 0)[1] < f.uv(-1, 0)[1]; X = lambda u: (u - L / 2) if flip else (L / 2 - u); p = px(h, f, L); q = lambda a, b: sorted(((X(a) + L / 2) * 100, (X(b) + L / 2) * 100))      # u: 남쪽 끝에서
    def bx(a, b, y0, y1, z0, z1, c, mt=None, **k): x0, x1 = sorted((X(a), X(b))); f.box(mt or D, x0, x1, GY + y0, GY + y1, z0, z1, M(*c) if isinstance(c, tuple) else PL(c), **k)
    bx(.0, L, 6.98, 7.1, -.25, .06, "#7a342c", mt=G, skip=""); x0, x1 = q(1.35, 2.55); p.win(x0, x1, T(6.1), T(4.35), 2, "#3a3a3a", "#54565a", z=.0); [bx(u, u + .025, 4.3, 6.15, .08, .11, "#c9c6c0", skip="") for u in np.arange(1.32, 2.6, .115)]; [bx(1.3, 2.6, y, y + .03, .08, .11, "#c9c6c0", skip="") for y in (4.32, 5.2, 6.1)]
    nv = ("#1f2b44", "stucco"); bx(.0, L, 2.92, 3.45, .0, .08, nv, mt=G); bx(.0, .28, .0, 2.95, .0, .08, nv, mt=G); bx(2.62, L, .0, 2.95, .0, .08, nv, mt=G); u = np.linspace(0, L, 15); top = [3.75, 3.95, 3.85, 4.15, 4.3, 4.1, 4.35, 4.5, 4.3, 4.15, 4.3, 4.05, 3.9, 4.05, 3.85]
    for a, b, ya, yb in zip(u, u[1:], top, top[1:]):
        for lo, c, z_, k in ((3.4, "#e9ecee", .012, 1.), (3.4, "#3f6f9a", .02, .42), (3.4, "#26406a", .028, .2)): v = [f.p(X(a), GY + lo, z_), f.p(X(b), GY + lo, z_), f.p(X(b), GY + lo + (yb - lo) * k, z_), f.p(X(a), GY + lo + (ya - lo) * k, z_)]; G.quad(*(v if flip else v[::-1]), PL(c))
    bx(-.02, L + .02, 2.98, 3.42, .0, .3, nv, mt=G); W.sign(f, X(1.6), GY + 3.2, .32, 2.1, .44, "월천 아-트 공장", ("#1f2b44", "#eef0f2"), bare=True)
    x0, x1 = q(.3, 2.6); p.shop(x0, x1, T(2.9), T(.12), 4, "white", "#5a6266", 5, seed=14); p.box(x0, x1, T(2.95), T(2.85), .05, .12, "#eceeee"); v = [f.p(X(L - .05), GY + .05, .09), f.p(X(2.85), GY + .05, .09), f.p(X(L - .05), GY + 1.5, .09)]; G.tri(*(v if not flip else v[::-1]), PL("#d9a11c")); G.tri(*(v[::-1] if not flip else v), PL("#d9a11c"))
    bx(-.0, L, -.1, .14, .0, .2, ("#b5b0a4", "stone"), mt=G); glow(h, f, X(1.5), GY + 2.4, .9)
    # 배다리 아트스테이 1930
    br = ("#7f4034", "brick"); (f, L), = body(h, B9E, GY + .1, GY + 6.9, br, [(1674.6, 301.2)], side=br, par=.35, roof="#9a978f", capcol="#8a7f70"); flip = f.uv(1, 0)[1] < f.uv(-1, 0)[1]; p = px(h, f, L)
    bx(.0, L, 3.3, 3.55, .0, .14, ("#b9b09a", "stucco"), mt=G)
    for a, b in ((1.1, 2.2), (3.3, 4.4), (5.5, 6.6)): x0, x1 = q(a, b); p.win(x0, x1, T(5.9), T(4.35), 2, "#e6e4df", "#4f5a5e", z=.0, bar=.07, sill="#a59a88")
    bx(.15, 3.0, 2.85, 3.3, .0, .12, "#d9dfe4", mt=G); W.sign(f, X(1.6), GY + 3.07, .14, 2.7, .42, "배다리 아트스테이 1930", ("#d9dfe4", "#4a5260"), bare=True)
    bx(.25, 2.0, .05, 2.8, .0, .03, "#17181a", mt=G); bx(.0, .25, .0, 2.85, .0, .1, br, mt=G); bx(2.0, L, .0, 2.85, .0, .06, "#d9dcde", mt=G)
    rg = np.random.default_rng(1930); cs = ("#2f4f8a", "#c9566a", "#7fb3cf", "#e6e8ea", "#1f2b44", "#e0a0a8", "#4f86b5")                      # 빛깔 조각(실제 그림을 베끼지 않은 세모 무늬)
    for k in range(64):
        a, y = rg.uniform(2.1, L - .3), rg.uniform(.25, 2.5); s = rg.uniform(.16, .42); an = rg.uniform(0, 6.28); v = [(a + s * math.cos(an + w) * (1 if j else 1.5), y + s * .8 * math.sin(an + w)) for j, w in enumerate((0, 2.3, 4.0))]
        if any(not (2.02 < c[0] < L - .02 and .1 < c[1] < 2.82) for c in v): continue
        v = [f.p(X(c[0]), GY + c[1], .065 + .0006 * k) for c in v]; c_ = PL(cs[k % 7]); D.tri(*v, c_); D.tri(*v[::-1], c_)
    for k in range(34):                                                                                                   # 굵은 꺾은선
        a, y = rg.uniform(2.2, L - 1.2), rg.uniform(.35, 2.5); c_ = PL(("#1c2030", "#c23a52", "#2f6fb0", "#eef0f2")[k % 4]); z_ = .11 + .0005 * k; w_ = rg.uniform(.04, .08)
        for j in range(3): d_ = .3 * (1 if j % 2 else -1) * rg.uniform(.7, 1.3); a2, y2 = a + rg.uniform(.12, .34), float(np.clip(y + d_, .15, 2.75)); v = [f.p(X(a), GY + y - w_, z_), f.p(X(a2), GY + y2 - w_, z_), f.p(X(a2), GY + y2 + w_, z_), f.p(X(a), GY + y + w_, z_)]; D.quad(*v, c_); D.quad(*v[::-1], c_); a, y = a2, y2
    for a, b in ((2.6, 4.3), (5.0, 6.7)): x0, x1 = q(a, b); p.win(x0, x1, T(2.25), T(.95), 3, "#2a2724", "#8f6a3c" if a < 3 else "#54585a", z=.14); [bx(u, u + .03, .9, 2.3, .21, .24, "#2a2724", skip="") for u in np.arange(a, b + .02, .17)]
    bx(-.0, L, -.1, .12, .0, .18, ("#a9a497", "stone"), mt=G)
def street(h):
    W, G, D = h.W, h.W.G, h.W.D
    # 정류장 표지: 파란 기둥과 세로 판, 빛깔 널 걸상
    x, z = 1690.95, 321.55; g = h.gy(x, z); u = np.array((.967, -.253)); n = np.array((-.253, -.967)); bl = PL("#2c62b0"); cone_(D, x, z, g, .11, .11, .04, PL("#2a2c30"), n=10); cone_(D, x, z, g, .055, .055, 2.95, bl, n=10); W.fences.append([round(x, 2), round(z, 2), .12, round(g - .3, 2), round(g + 2.9, 2)])
    b = Fr(np.array((x, z)) + n * .0, -u, n)
    b = Fr((x, z), n, u); cone_(D, x, z, g + 2.9, .05, .05, .6, bl, n=10)                     # 판은 길과 직각: 동쪽·서쪽에서 읽혀요
    for s_ in (1, -1):
        k = b if s_ > 0 else Fr((x, z), -n, -u); y0 = g + 1.72
        if s_ > 0: k.box(D, -.4, .4, y0, y0 + 1.75, -.062, .062, bl, skip="")
        k.box(D, -.35, .35, y0 + 1.14, y0 + 1.7, 0.062, .068, PL("#e8c12c"), skip="b"); k.box(D, -.35, .35, y0 + .62, y0 + 1.1, 0.062, .068, PL("#eef1f4"), skip="b"); k.box(D, -.35, .35, y0 + .05, y0 + .58, 0.062, .068, PL("#e3d6e6"), skip="b"); disc_(D, k, -.17, y0 + 1.42, .15, .073, PL("#1f4a9a")); k.box(D, -.26, -.08, y0 + 1.37, y0 + 1.49, .075, .08, PL("#eef1f4"), skip="b"); disc_(D, k, .17, y0 + 1.42, .15, .073, PL("#1f4a9a")); k.box(D, .04, .3, y0 + 1.38, y0 + 1.46, .075, .08, PL("#eef1f4"), skip="b")
        W.sign(k, 0, y0 + .97, .078, .66, .2, "배다리헌책방거리", ("#eef1f4", "#1f3a6a"), bare=True); W.sign(k, 0, y0 + .76, .078, .4, .24, "10", ("#eef1f4", "#1f4a9a"), bare=True)
    W.fences.append([round(x, 2), round(z, 2), .14, round(g - .3, 2), round(g + 3.4, 2)])
    o = np.array((x, z)) + u * .62 + n * -.05; s = Fr(o, u); [s.box(D, -.45, .45, g + .4, g + .44, a, a + .085, PL(c), skip="") for a, c in ((-.2, "#c8332c"), (-.105, "#e0b42a"), (-.01, "#2f9a8f"), (.085, "#2f74b8"))]; [s.box(D, e - .03, e + .03, g, g + .4, -.19, .16, PL(c), skip="d") for e, c in ((-.4, "#c8332c"), (.4, "#d8a326"))]; fence_(h, s.uv(-.45, 0), s.uv(.45, 0), g - .2, g + .5)
    # 가로등: 분홍 집 동쪽, 배전함과 모퉁이 나무, 말뚝
    lampwood(h, 1697.0, 307.6, math.atan2(1, .2), flags=False); g = h.gy(1697, 307.6); k = Fr((1697.0, 307.6), np.array((.97, -.24))); k.box(D, .1, .95, g + 4.3, g + 4.34, -.015, .015, PL("#8d9294"), skip=""); k.box(D, .18, .8, g + 2.75, g + 4.3, -.01, .01, PL("#e6e0ea"), skip=""); k.box(D, .18, .8, g + 2.75, g + 3.1, -.014, .014, PL("#b58ac0"), skip="")      # 깃발 글은 비웠어요
    c = Fr((1686.6, 306.3), np.array((.93, .37))); g = h.gy(1686.6, 307.9); c.box(G, -.75, .75, g, g + 1.55, -.3, .3, M("#8f9088", "stucco"), skip="d"); c.box(D, -.02, .02, g + .1, g + 1.45, .3, .31, PL("#6f7068"), skip="b"); q = [c.uv(*v) for v in ((-.75, -.3), (.75, -.3), (.75, .3), (-.75, .3))]; [fence_(h, q[i], q[(i + 1) % 4], g - .3, g + 1.6) for i in range(4)]
    g = h.gy(1684.0, 303.0) - .0
    for x, z, hh, kd in ((1686.2, 303.6, 8.6, "zelkova"), (1685.6, 306.0, 4.0, "zelkova")): tree_mark(G, x, g, z, hh, kd, post=False); W.fences.append([x, z, .3, round(g - .3, 2), round(g + 3, 2)])
    rg = np.random.default_rng(77); [bush_mark(D, rg.uniform(1684.7, 1687.1), g + .18, rg.uniform(297.6, 306.8), rg.uniform(.22, .5), "shrub", .7) for _ in range(20)]
    for x, z in ((1682.95, 305.9), (1683.75, 308.5)): h.bollard(x, z, "#4a4e52", .85, .08, "#e9e9e6")
    for a, b in ((NK[2], NK[0]),): pass
    for p0, p1 in (((1684.45, 307.25), (1684.3, 303.0)), ((1684.3, 303.0), (1684.55, 297.1)), ((1684.45, 307.25), (1686.8, 307.85))): fence_(h, p0, p1, 1.4, 2.6)
