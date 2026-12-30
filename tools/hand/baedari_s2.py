"""우각로 큰길: 공사터 앞(간판집)에서 우각로15번길 네거리, 쇠뿔마을 주민커뮤니티센터, 창제금속·대창당을 지나 어린이공원 앞까지 110 m. (2026-12-30)

자리: 카카오 거리사진 열네 곳(모두 2026년 8월)과 위성사진. 건물 자료와 0.5 m 안에서 맞아요.
높이: 길은 네거리 서쪽이 판판하고 동쪽으로 4 % 남짓 올라요. 실제 네거리는 둘레 옛 땅에 맞추느라 0.3~0.5 m 높게 지었어요.
어림한 것: 집들의 뒤와 옥상, 흰 줄무늬 집의 높이, 천막 건물의 안, 세워 둔 차, 화분의 수.
비운 것: 전화번호, 현수막, 사진과 포스터, 또렷이 읽히지 않는 간판, 기관·가게 무늬."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc, arrow
import baedari_s2_geo as G2
from baedari_s2_geo import NYW, NYM, NYE, SYW, SY, FL
ZONE = G2.Z5(); OVER = []; GONE = []
RX = [1743, 1750, 1758, 1768, 1777, 1785, 1792, 1800, 1812, 1822, 1828, 1835, 1845, 1851, 1857, 1863]; RYV = [1.9, 1.84, 1.76, 1.7, 1.64, 1.6, 1.54, 1.5, 1.49, 1.56, 1.72, 1.96, 2.36, 2.6, 2.86, 3.14]
RY = lambda x: float(np.interp(x, RX, RYV))
_syz = lambda x: float(np.interp(x, [q[0] for q in SY[3:]], [q[1] for q in SY[3:]])); _nyz = lambda x: float(np.interp(x, [q[0] for q in NYW[:6]] + [q[0] for q in NYM[4:]] + [1825.4] + [q[0] for q in NYE[1:]], [q[1] for q in NYW[:6]] + [q[1] for q in NYM[4:]] + [480.2] + [q[1] for q in NYE[1:]]))
CTL = [(x, (_syz(x) + _nyz(x)) / 2 + d, RY(x)) for x in (1748, 1754, 1762, 1770, 1778, 1786, 1794, 1802, 1810, 1818, 1826, 1834, 1842, 1850, 1856, 1861) for d in (-1.2, 1.2)] + [(x, _syz(x) + 2.6, RY(x) + .02) for x in (1764, 1772, 1780, 1788, 1796, 1804, 1812, 1820, 1828, 1836, 1844, 1852, 1857)] + [(x, _nyz(x) - 2.6, RY(x) + .02) for x in (1752, 1760, 1768, 1776, 1784)] + [(x, _nyz(x) - 1.8, RY(x) + .02) for x in (1840, 1846, 1852, 1858)] + \
      [(1791.6, 458, 1.68), (1792.4, 454, 1.8), (1793.4, 450, 1.95), (1755, 462, 1.76), (1752.6, 466.5, 1.86), (1803, 490, 1.74), (1812, 494, 1.86), (1806, 499, 1.9), (1798, 488, 1.68), (1796.4, 493, 1.85), (1821.4, 492, 1.8), (1841.5, 480.6, 2.4), (1846.5, 483, 2.5), (1799, 463, 1.7), (1772, 449, 1.8), (1784, 454, 1.75)]
TOP, SOF, SO2, PLAY = 6.05, 4.55, 5.02, 5.37
YL, WH, YS, RED = "#dba92c", "#e8e6de", "#e3b43a", "#b8262c"
AX = np.array([.9250, .3800]); AN_ = np.array([-.3800, .9250])                     # 길 방향(동쪽)·남쪽
on = lambda x, d=0.: np.array([x, (_syz(x) + _nyz(x)) / 2]) + AN_ * d               # 길 가운데에서 남쪽으로 d
def lantern(h, x, z, d, sign=None):
    """갈색 밑동에 은빛 윗기둥, 네모 나무등을 단 가로등"""
    G, D = h.W.G, h.W.D; g = h.gy(x, z); d = np.array(d, float); d /= np.linalg.norm(d); cone_(G, x, z, g - .1, .17, .15, 2.75, PL("#6f6462"), n=12); cone_(D, x, z, g + 2.6, .19, .19, .14, PL("#8b8f92"), n=12); cone_(G, x, z, g + 2.7, .12, .11, 1.0, PL("#b9bdc0"), n=12); cone_(G, x, z, g + 3.65, .085, .07, 3.7, PL("#a7adb1"), n=10); e = np.array([x, z]) + d * 1.15; D.beam(V(x, g + 6.75, z), V(e[0], g + 6.75, e[1]), .06, .1, PL("#5a5f63")); D.beam(V(e[0], g + 6.75, e[1]), V(e[0], g + 6.5, e[1]), .04, .04, PL("#3a3d40")); cone_(D, *e, g + 5.85, .13, .17, .55, PL("#e9e2c9"), n=6); cone_(D, *e, g + 6.4, .22, .05, .14, PL("#3a3431"), n=6); [D.beam(V(e[0] + .16 * math.cos(k), g + 5.85, e[1] + .16 * math.sin(k)), V(e[0] + .18 * math.cos(k), g + 6.42, e[1] + .18 * math.sin(k)), .025, .025, PL("#3a3431")) for k in np.arange(0, 6.2, 1.0472)]; cone_(D, *e, g + 5.8, .14, .14, .06, PL("#3a3431"), n=6); h.W.fences.append([round(x, 2), round(z, 2), .2, round(g - .3, 2), round(g + 2.5, 2)])
    if sign: t = d; q = Fr((x, z), t, np.array([-t[1], t[0]])); D.beam(q.p(0, g + 4.0, 0), q.p(1.9, g + 4.0, 0), .04, .04, PL("#8d9296")); [h.W.sign(k_, u, g + 3.72, .03, 1.1, .34, sign, ("#2a62b0", "#ffffff")) for k_, u in ((q, 1.2), (Fr((x, z), -q.t, -q.n), -1.2))]
def rail2(h, p, q):
    """길가 난간: 잿빛 살 사이에 노란 판(둘에 하나는 '어린이보호구역')"""
    from baedari_s1h import side_
    W, D = h.W, h.W.D; gy_ = PL("#7d8287"); L_ = lambda a, b: side_(h, a, b)
    def fr_(p, q, eye): f = L_(p, q); return f if f.f.n @ (np.array(eye) - (np.array(p) + q) / 2) > 0 else L_(q, p)
    p, q = np.array(p), np.array(q); f = fr_(p, q, (p + q) / 2 + AN_); n = max(1, round(f.L / 2.03)); Lb = f.L / n
    for i in range(n + 1): s = Lb * i; y = f.g(s, 0); f.b(s - .045, s + .045, y - .05, y + 1.05, -.045, .045, "#7d8287", skip=""); f.b(s - .055, s + .055, y + 1.05, y + 1.1, -.055, .055, "#e3bf3a", skip="")
    for i in range(n):
        s0, s1 = Lb * i, Lb * (i + 1); y, yy = f.g(s0, 0), f.g(s1, 0); at = lambda s: y + (yy - y) * (s - s0) / Lb
        for v_ in (.14, .98): D.beam(f.f.p(f.X(s0 * 100), y + v_, 0), f.f.p(f.X(s1 * 100), yy + v_, 0), .05, .05, gy_)
        for k in range(1, 12): s = s0 + Lb * k / 12; f.b(s - .011, s + .011, at(s) + .14, at(s) + .98, -.011, .011, "#7d8287", skip="tb")
        for k, t_ in ((3.5, ""), (8.5, "어린이보호구역")):
            s = s0 + Lb * k / 12; f.b(s - .075, s + .075, at(s) + .17, at(s) + .95, -.015, .015, "#e3bf3a", skip="")
            if t_: [W.sign(k_, u, at(s) + .56, .02, .13, .76, t_, ("#e3bf3a", "#2a2a2a"), vertical=True, bare=True) for k_, u in ((f.f, f.X(s * 100)), (Fr(np.array(f.f.uv(0, 0)), -f.f.t, -f.f.n), -f.X(s * 100)))]
    fence_(h, p, q, h.gy(*p) - .4, h.gy(*q) + 1.2)
def shared(h):
    """네거리 횡단보도(두 구역에 걸침): 물잎 앞(노랑)·네거리 동쪽(노랑·흰)·창영초 쪽 어귀"""
    for x0, x1, nb, two in ((1805.4, 1809.2, 6, False), (1823.6, 1827.2, 7, True)):
        a, b = on((x0 + x1) / 2), (x1 - x0) / 2; w = 4.6
        for k in range(nb): u = -w / 2 + w * (k + .5) / nb; bw = w / nb * (.27 if two else .24); h.paint(Pg([tuple(a + AX * (s * b) + AN_ * (u + e * bw)) for s, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), YS, lift=.014)
def build():
    P4 = Pg(G2.Q1.Z4()); h = Hand("bb5", ZONE, CTL, seed=911, join="baedari_s2", free=[P4.buffer(.9), Pg([(1838.4, 481.9), (1839.6, 477.8), (1853.2, 483.4), (1863.4, 487.6), (1863.2, 491.0), (1852.0, 486.9)]).buffer(.8)]); h.snap = 1; W, Z = h.W, h.Z; import baedari_s2h as SH
    H0 = unary_union([Pg(p) for p in G2.ALL if p is not G2.CEN]); deck = Pg([(1838.6, 481.6), (1839.8, 477.4), (1854, 483.4), (1864, 487.6), (1864, 492.5), (1851.4, 487.3), (1850.3, 486.6), (1846.9, 482.7), (1839.4, 479.4)]).intersection(Z); dl = h.level(deck, lambda x, z: np.zeros(np.shape(x)) + PLAY - .02, fit=False)
    road = Pg([*NYW, *NYM, *[(q[0], q[1] + .02) for q in ((1806.5, 472.6), (1815, 476.2), (1824.6, 479.6))], *NYE, (1866, 500), *SY[::-1], (1755.2, 474), (1744.5, 474), *SYW[::-1], (1740, 451), (1740, 445)]).buffer(.62, join_style=1).intersection(Z).difference(unary_union([H0, Pg([(1789.0, 460.4), (1794.6, 462.6), (1801, 448), (1792, 444)])])); h.add("conc", H0.buffer(-.08), lift=-.04, walk=False); h.add("soil", deck, col="#7d7a55", mat="turf", on=dl, walk=False)
    h.add("road", road, col="#6b6c6e"); lane = Pg([(1788.6, 462.6), (1789.6, 459.9), (1791.2, 453.4), (1793.2, 446.5), (1799, 449), (1796.2, 455), (1794.0, 460.8), (1793.4, 461.4), (1790.3, 460.6), (1789.7, 462.2)]).intersection(Z).difference(unary_union([road, H0])); h.add("wblock", lane, col="#aeb0b0", mat="bpave", lift=.03)
    pk = Pg([(1797.6, 478.9), (1802.1, 481.0), (1820.6, 488.4), (1812.8, 505), (1792.6, 497), (1793.4, 492), (1798.6, 476.9)]).intersection(Z).difference(Pg([(1812.2, 484.6), (1822, 488.7), (1816.5, 503), (1811.0, 500.7), (1814.4, 492.0), (1810.4, 490.2)])).difference(H0); park = pk.difference(LineString(SY).buffer(3.2)); h.add("lot", park, col="#5d5f62")
    nk = Pg([*NYW[:-1], (1789.2, 463.4), (1788.9, 461.8), (1779.7, 457.5), (1765.4, 451.9), (1747.0, 444.9)]).intersection(Z).difference(unary_union([road, lane, H0])); ne = Pg([(1793.4, 461.4), *NYM, (1806.8, 466.9), (1803.2, 465.8), (1800.6, 466.4), (1795.2, 464.5), (1794.3, 460.7)]).intersection(Z).difference(unary_union([road, lane, H0])); h.add("walk", nk, col="#c3beb2", mat="sq30"); h.add("walk", ne, col="#c3beb2", mat="sq30")
    sk = Pg([*SY[1:], (1864, 503), (1856.4, 500.2), (1842.1, 494.7), (1834.4, 492.2), (1823.5, 486.8), (1822.4, 494), (1819.0, 497), (1811.0, 500.6), (1814.4, 492.0), (1810.4, 490.2), (1812.2, 484.6), (1802.5, 480.4), (1798.4, 476.6), (1789, 472.6), (1776.3, 467.2), (1769.9, 464.9), (1760.2, 461.0), (1757.2, 467.6)]).intersection(Z).difference(unary_union([road, H0, park])); h.add("walk", sk, col="#8f979d", mat="bpave")
    n3 = Pg([*[(q[0], q[1] - .02) for q in NYE[::-1]], (1838.0, 482.0), (1838.8, 482.0), (1839.4, 479.4), (1846.9, 482.7), (1850.3, 486.7), (1851.4, 487.2), (1864, 492.4)]).intersection(Z).difference(unary_union([road, deck])); h.add("walk", n3, col="#bdb9ae", mat="sq30"); h.add("conc", Z.difference(h.used), col="#aaa69b", lift=.02)
    h.kerbed(("walk",), ("road",), gutter=.6, col="#c6c4bd"); h.crossing(1807.4, 477.6, 2.0); h.crossing(1825.4, 484.6, 1.9); h.crossing(1794.2, 473.0, 2.2); h.crossing(1794.6, 467.4, 1.6); h.crossing(1759.6, 460.6, 1.3)
    marks(h); h.bake(); wall(h); poles(h); SH.houses(h); h.spots = {}; return h

def marks(h):
    P_ = h.paint; LN = lambda q, w=.13, c=YL, **k: P_(LineString(q).buffer(w / 2, cap_style=2), c, **k); ins = lambda L, d: list(LineString(L).parallel_offset(abs(d), "left" if d > 0 else "right", join_style=1).coords)
    LN(ins(NYW, .1)); LN(ins(NYE[1:], .1)); LN(ins(SY[1:], -.1)); LN(ins(SYW, .1)); LN(ins([(1756, 455.6), (1757, 456.0)], .1)) if 0 else None; shared(h)
    # 9번길 어귀 서쪽의 노랑·흰 횡단보도
    a = on(1794.2); w = 4.7
    for k in range(8): u = -w / 2 + w * k / 8; P_(Pg([tuple(a + AX * s + AN_ * (u + e)) for s, e in ((-2.2, 0), (2.2, 0), (2.2, w / 8), (-2.2, w / 8))]), YS if k % 2 else WH, lift=.014)
    tx = lambda x, s, w, hh, d=0.: ftext(h, on(x, d), AX, s, w, hh, WH)
    tx(1762.9, "일방통행", 2.6, 2.9); arrow(h, tuple(on(1767.2)), AX, 3.2); c = on(1777.9); P_(Point(c).buffer(1.0, 20).difference(Point(c).buffer(.83, 20)), WH, lift=.014); ftext(h, c, AX, "30", 1.05, 1.05, WH); tx(1781.0, "보호구역", 2.5, 2.0); tx(1784.0, "어린이", 2.0, 1.9); arrow(h, tuple(on(1800.6)), AX, 3.2); P_(LineString([on(1804.2, -1.8), on(1804.2, 1.8)]).buffer(.15, cap_style=2), WH); tx(1830.4, "일방통행", 2.7, 2.9); arrow(h, tuple(on(1835.6)), AX, 3.2)
    # 노란 점자블록
    ty = "#dfb23c"; LN([(1749.6, 447.6), (1758.7, 451.1), (1768.2, 454.6), (1777.5, 458.6), (1786.6, 462.7)], .3, ty, trim=False); LN([(1796.0, 466.6), (1799.6, 468.0), (1803.0, 469.1)], .3, ty, trim=False)
    LN([(1761.6, 460.35), (1765.6, 462.0), (1774.8, 466.0), (1784.0, 470.0), (1794.6, 474.6), (1801.8, 477.7), (1811.2, 481.6), (1820.4, 485.3), (1829.8, 488.9), (1839.1, 492.6), (1848.3, 496.5), (1858.6, 500.9)], .32, "#d9b04a", trim=False); LN([(1839.4, 484.0), (1849.8, 488.35), (1862, 493.7)], .3, ty, trim=False)
    rg = np.random.default_rng(12); sk = LineString(SY[4:]).parallel_offset(2.4, "right" if 0 else "left", join_style=1)
    for k in range(70):                                                              # 남쪽 보도에 드문드문 박힌 붉은·흰 블록
        q = np.array(sk.interpolate(rg.uniform(.02, .98), normalized=True).coords[0]) + AN_ * rg.uniform(-1.3, 1.3); P_(Pg([tuple(q + AX * a + AN_ * b) for a, b in ((-.15, -.1), (.15, -.1), (.15, .1), (-.15, .1))]), ("#a5665a", "#c9ccce", "#6b757d")[k % 3], lift=.009, trim=False)
    for x, d in ((1756.5, -1.5), (1757.6, .6), (1752.4, 3.4), (1815, -.6), (1829.4, .8), (1845, .4), (1790.6, -2.0)): c = on(x, d); P_(Point(c).buffer(.36, 12), "#54453a", lift=.012); P_(Point(c).buffer(.29, 10), "#7d6a56", lift=.016)
    for x, z in ((1786.0, 463.75), (1806.5, 473.0), (1784.4, 468.3), (1842.4, 487.35)): P_(Pg([tuple(np.array([x, z]) + AX * a + AN_ * b) for a, b in ((-.55, -.22), (.55, -.22), (.55, .22), (-.55, .22))]), "#6f7780", lift=.03, trim=False)

def wall(h):
    """민방위교육장의 물러난 칸(사진 자리), 처마, 흰 천막 건물, 블록 옹벽과 그 위 나무·그물"""
    from baedari_s1h import flat, slab, side_
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; wh, gy, bs = M("#e2e0da", "stucco"), M("#8f9398", "stucco"), M("#d3cfc6", "stucco"); a, b, c, e = (np.array(v) for v in FL); k0, k1 = np.array([1839.35, 479.5]), np.array([1846.9, 482.75]); g = lambda p: h.gy(*p) + .0
    L = lambda p, q: side_(h, p, q)
    def fr_(p, q, eye): f = L(p, q); return f if f.f.n @ (np.array(eye) - (np.array(p) + q) / 2) > 0 else L(q, p)
    eye = (1846., 490.); y0 = h.gy(1843, 481.6)
    for p, q in ((a, k0), (k0, k1), (k1, b)): v = fr_(p, q, (1844.5, 484.5)); v.f.box(G, -v.L / 2, v.L / 2, y0 - .7, SO2 + .05, -.3, .0, bs, skip="d"); fence_(h, p, q, y0 - .7, 5.9); h.walls.append(LineString([p, q]))
    v = fr_(k0, k1, eye); y0 = h.gy(*v.uv(v.L / 2, .5))
    for s, w_ in ((1.35, .62), (4.0, .6), (6.3, .56)): v.b(s - w_, s + w_, y0 + 1.42, y0 + 2.12, .0, .05, "#8d8a82", skip="b"); v.b(s - w_, s + w_, y0 + 1.05, y0 + 1.38, .0, .05, "#b9b2a2", skip="b"); v.b(s - .06, s + .06, SO2 - .3, SO2 - .12, .0, .2, "#2a2c2e")
    v.b(6.9, 7.05, y0, y0 + .75, .15, .3, "#b8262c", skip=""); v.b(6.87, 7.08, y0 + .62, y0 + .8, .12, .34, "#b8262c", skip="")
    r_ = fr_(k1, b, (1844.5, 484.5)); y1 = h.gy(*r_.uv(1.8, .5)); [r_.louver(s, s + 1.0, y1 + 1.05, y1 + 2.0, "#a9aaa6", 9, .0) for s in (.8, 1.86)]
    l_ = fr_(a, k0, (1844.5, 484.5)); y1 = h.gy(*l_.uv(1.2, .5)); W.sign(l_.f, l_.X(120), y1 + 1.75, .03, 1.1, .2, "인천의 3·1운동 발상지", ("#d3cfc6", "#3a3632"), bare=True)
    x, z = v.uv(.55, .55); y1 = h.gy(x, z); q = Fr((x, z), v.f.t, v.f.n); q.box(D, -.36, .36, y1 + .1, y1 + 1.15, -.3, .3, PL("#2a5f9c"), skip=""); q.box(D, -.38, .38, y1 + 1.15, y1 + 1.32, -.32, .32, PL("#24508a"), skip=""); q.box(D, -.2, .2, y1 + .85, y1 + 1.0, .3, .31, PL("#e6c93a"), skip="b"); W.fences.append([round(x, 2), round(z, 2), .4, round(y1 - .2, 2), round(y1 + 1.4, 2)])
    x, z = v.uv(7.0, 1.1); y1 = h.gy(x, z); q = Fr((x, z), v.f.t, v.f.n); q.box(D, -.95, .75, y1, y1 + .62, -.3, .3, PL("#3a3d40"), skip=""); q.box(D, -1.0, .8, y1 + .6, y1 + .72, -.36, .36, PL("#e6cf52"), skip=""); [q.box(D, s, s + .1, y1 + .05, y1 + .6, .3, .31, PL("#d9842a"), skip="b") for s in (-.9, .6)]; W.fences.append([*(round(float(u), 2) for u in (*q.uv(-.95, 0), *q.uv(.75, 0))), round(y1 - .2, 2), round(y1 + .8, 2)])
    # 처마(앞면 0.75 m 내밀고 끝은 벽 기둥), 물러난 칸 천장
    n_ = AN_; f0, f1 = np.array([1839.9, 483.15]), c + n_ * .62; E_ = fr_(f0, f1, eye); E_.b(0, E_.L, SO2, TOP, -.3, .0, wh, skip=""); E_.b(0, E_.L, 5.46, 5.76, .0, .012, gy, skip="b"); E_.b(0, E_.L, TOP, TOP + .07, -.35, .05, M("#cfccc4", "stone"), skip="")
    sl = Pg([tuple(f0), tuple(f1), tuple(c), (1852.4, 484.6), (1840.6, 479.4), (1838.6, 481.6)]); cap(G, sl, TOP, M("#bcb9b1", "stucco")); flat(G, sl.buffer(-.28, join_style=2), SO2 + .02, M("#c9c5ba", "stucco"), False)
    P_ = fr_(b, c, eye); y1 = h.gy(*P_.uv(.5, .6)); P_.f.box(G, -P_.L / 2 - .05, P_.L / 2 + .15, y1 - .5, SO2 + .1, -.9, .55, wh, skip="d"); fence_(h, b + n_ * .5, c + n_ * .5, y1 - .5, 6); fence_(h, c, c + n_ * .55, y1 - .5, 6)
    # 흰 천막 건물(야구 연습장): 처마 위에 얹혀 있어요
    T_ = [np.array(v) for v in ((1829.3, 479.0), (1851.0, 487.75), (1852.7, 483.4), (1831.0, 474.6))]; yt = 10.5; tp = PL("#eceeee")
    for i in range(4): p, q = T_[i], T_[(i + 1) % 4]; f = fr_(p, q, (p + q) / 2 + ((p + q) / 2 - sum(T_) / 4)); f.f.box(G, -f.L / 2, f.L / 2, TOP - .75, yt, -.05, .0, M("#e9ebeb", "plain"), skip=""); f.f.box(G, -f.L / 2 - .25, f.L / 2 + .25, yt, yt + .28, -.3, .25, PL("#1f9f7c"), skip=""); [f.f.box(D, s, s + .03, TOP + .1, yt, .0, .012, PL("#d5d8d9"), skip="b") for s in np.arange(-f.L / 2 + 2, f.L / 2 - .5, 2.6)]; f.f.box(D, -f.L / 2, f.L / 2, TOP + .35, TOP + .37, .0, .015, PL("#b9bdbe"), skip="b")
    A_, B_, C_, D_ = (V(q[0], yt + .28, q[1]) for q in T_); m0, m1 = (T_[0] + T_[3]) / 2, (T_[1] + T_[2]) / 2; R0, R1 = V(m0[0], yt + 1.25, m0[1]), V(m1[0], yt + 1.25, m1[1]); gr = M("#27a583", "rib"); [G.tri(*v, gr) for t_ in ((A_, B_, R1), (A_, R1, R0), (C_, D_, R0), (C_, R0, R1), (B_, C_, R1), (D_, A_, R0)) for v in (t_, t_[::-1])]
    # 베이지 블록 옹벽
    X_ = fr_(c, e, eye); yb = [h.gy(*X_.uv(s, .4)) for s in np.linspace(0, X_.L, 7)]
    X_.f.box(G, -X_.L / 2, X_.L / 2, min(yb) - .5, 6.15, -.4, .0, M("#d3c8b6", "ashlar"), skip="d"); X_.f.box(G, -X_.L / 2, X_.L / 2, 6.15, 6.27, -.45, .04, M("#c3b9a8", "stone"), skip=""); fence_(h, c, e, min(yb) - .5, 8); h.walls.append(LineString([c, e])); rg = np.random.default_rng(6)
    for k in range(34): s = X_.L * (k + .5) / 34; x, z = X_.uv(s, -.5 + rg.uniform(-.2, .2)); bush_mark(D, x, 6.7 + rg.uniform(0, .5), z, rg.uniform(.55, .85), "shrub", 1.35)
    for k in range(20): s = rg.uniform(.1, X_.L); x, z = X_.uv(s, .02); bush_mark(D, x, rg.uniform(5.2, 6.2), z, rg.uniform(.22, .36), "shrub", 1.0)
    for s in np.arange(.5, X_.L, 2.6): x, z = X_.uv(s, -1.5); cone_(G, x, z, PLAY - .2, .05, .05, 5.6, PL("#dfe2e2"), n=8)
    for y in np.arange(6.3, 10.7, .75): D.beam(V(*(lambda p: (p[0], y, p[1]))(X_.uv(.3, -1.5))), V(*(lambda p: (p[0], y, p[1]))(X_.uv(X_.L, -1.5))), .025, .025, PL("#8fa9c0"))
    # 길가 난간: 잿빛 살과 노란 판 '어린이보호구역', 분전함 둘
    rail2(h, (1839.6, 484.8), (1849.9, 489.3)); rail2(h, (1854.6, 491.3), (1862.2, 494.6))
    for x, z, w_, d_, hh, c_ in ((1851.35, 489.95, .82, .42, 1.42, "#c9c6b4"), (1853.3, 490.8, .95, .5, 1.12, "#c3c6bd")): y = h.gy(x, z); q = Fr((x, z), AX, AN_); q.box(G, -w_, w_, y - .1, y + .12, -d_ - .04, d_ + .04, M("#a9a69a", "stone"), skip="d"); q.box(G, -w_ + .03, w_ - .03, y + .12, y + hh, -d_, d_, M(c_, "stucco"), skip=""); [q.box(D, -w_ + .12, w_ - .12, y + .35 + .09 * k, y + .39 + .09 * k, d_, d_ + .012, PL("#a5a698"), skip="b") for k in range(6)] if hh < 1.3 else q.box(D, -.01, .01, y + .14, y + hh - .05, d_, d_ + .01, PL("#8f8c7c"), skip="b"); fence_(h, np.array(q.uv(-w_, d_)), np.array(q.uv(w_, d_)), y - .2, y + hh + .2); fence_(h, np.array(q.uv(-w_, -d_)), np.array(q.uv(w_, -d_)), y - .2, y + hh + .2)

def poles(h):
    """가로등, 표지, 볼라드, 신호 기둥, 세워 둔 차"""
    W, G, D = h.W, h.W.G, h.W.D; st = PL("#a9aeb1")
    lantern(h, 1772.6, 457.7, AX); lantern(h, 1797.6, 466.9, AX, "우각로9번길"); lantern(h, 1834.4, 481.95 + .1, AX) if 0 else None; lantern(h, 1857.0, 490.9, AX); lantern(h, 1750.6, 447.6, -AX, "서해대로513번길")
    def nopark(x, z, face, txt="주정차금지", sub=None, y2=2.35):
        y = h.gy(x, z); cone_(D, x, z, y - .05, .035, .035, y2 + .5, st, n=8); n = np.array(face, float); n /= np.linalg.norm(n); q = Fr((x, z), np.array([n[1], -n[0]]), n); disc(D, q, 0, y + y2, .31, .03, PL("#c8252c"), 20); disc(D, q, 0, y + y2, .24, .036, PL("#2450a0"), 20); W.sign(q, 0, y + y2, .042, .46, .13, txt, ("#2450a0", "#ffffff"), bare=True); disc(D, Fr((x, z), -q.t, -q.n), 0, y + y2, .31, .0, PL("#b9bdbe"), 20); W.fences.append([x, z, .08, round(y - .3, 2), round(y + 2.5, 2)])
        if sub: q.box(D, -.27, .27, y + y2 - .78, y + y2 - .36, .03, .04, PL("#f2f2ee"), skip=""); W.sign(q, 0, y + y2 - .57, .045, .5, .2, sub, ("#f2f2ee", "#22262a"), bare=True)
    nopark(1762.9, 452.6, -AN_ * -1); nopark(1764.6, 460.6, -AN_); nopark(1859.6, 492.6, AN_, sub="견인지역"); nopark(1854.6, 498.4, -AN_)
    # 볼록거울(남쪽 골목 모퉁이), 어린이보호구역 30 표지
    x, z = 1761.4, 459.9; y = h.gy(x, z); cone_(D, x, z, y, .04, .04, 2.1, st, n=8); n = np.array([-.35, -.94]); q = Fr((x, z), np.array([n[1], -n[0]]), n); disc(D, q, 0, y + 2.25, .4, .0, PL("#c8362c"), 22); disc(D, q, 0, y + 2.2, .36, .03, PL("#7f98a8"), 22); disc(D, Fr((x, z), -q.t, -q.n), 0, y + 2.25, .4, .01, PL("#8f9396"), 22); W.fences.append([x, z, .08, round(y - .3, 2), round(y + 2.5, 2)])
    x, z = 1847.6, 487.75; y = h.gy(x, z); cone_(D, x, z, y, .055, .055, 3.6, st, n=8); n = -AX; q = Fr((x, z), np.array([n[1], -n[0]]), n); q.box(D, -.5, .5, y + 1.75, y + 3.1, .05, .09, PL("#ecd21c"), skip=""); q.box(D, -.44, .44, y + 2.78, y + 3.05, .09, .095, PL("#1c1d1f"), skip="b"); W.sign(q, 0, y + 2.915, .1, .84, .2, "어린이보호구역", ("#1c1d1f", "#ecd21c"), bare=True); D.tri(q.p(-.34, y + 2.3, .096), q.p(.34, y + 2.3, .096), q.p(0, y + 2.74, .096), PL("#2450a0")); disc(D, q, 0, y + 2.02, .24, .094, PL("#c8252c"), 18); disc(D, q, 0, y + 2.02, .19, .1, PL("#1c1d1f"), 18); W.sign(q, 0, y + 2.02, .106, .3, .24, "30", ("#1c1d1f", "#ffffff"), bare=True); D.quad(*[q.p(a, y + 3.62 + e, b) for a, e, b in ((-.42, 0, .3), (.42, 0, .3), (.42, .2, -.25), (-.42, .2, -.25))], PL("#2b3f5f")); W.fences.append([x, z, .1, round(y - .3, 2), round(y + 2.5, 2)])
    # 신호 기둥(센터 앞 카메라 기둥), 볼라드
    x, z = 1818.2, 484.2; y = h.gy(x, z); cone_(G, x, z, y, .11, .09, 6.8, PL("#b3b7b9"), n=10); D.cbox((x, y + 2.7, z + .15), (.6, .75, .3), PL("#d5d3c8")); D.cbox((x, y + 5.6, z), (.35, .3, .35), PL("#33373a")); D.beam(V(x, y + 6.3, z), V(x - 2.6, y + 6.4, z - 1.0), .06, .06, PL("#8d9296")); cone_(D, x - 1.2, z - .45, y + 5.9, .02, .16, .3, PL("#e6e8e8"), n=10); W.fences.append([x, z, .18, round(y - .3, 2), round(y + 2.5, 2)])
    for x, z in ((1766.4, 454.75), (1770.4, 456.45), (1774.6, 458.3), (1779.6, 460.5), (1783.2, 462.15), (1812.4, 481.0), (1816.0, 482.4), (1820.6, 484.4), (1824.2, 485.85), (1828.0, 487.3), (1831.8, 488.9)): h.bollard(x, z, col="#3a3d40", h=.85, r=.08, band="#c9ccca")
    k = math.atan2(-AX[1], AX[0])
    h.car(1799.0, 475.0 + .1, k + math.pi, "suv", "#e9eaea") if 0 else None; h.car(1788.4, 468.1, k, "suv", "#eceeee"); h.car(1852.0, 494.3, k, "suv", "#eef0f0"); kk = math.atan2(-(-AN_)[1], (-AN_)[0]); h.car(1799.7, 487.0, kk, "sedan", "#1f2226"); h.car(1797.6, 492.4, kk, "suv", "#2a2e33")
