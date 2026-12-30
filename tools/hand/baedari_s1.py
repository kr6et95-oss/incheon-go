"""우각로15번길: 우각로 네거리(물잎·쉼터)에서 창영초등학교 정문을 지나 금곡동 내리막까지. (2026-12-30)

자리: 카카오 거리사진 열세 곳(모두 2026년 8월)과 위성사진을 건물 자료에 맞춰 견주었어요(어긋남 0.5~1 m).
높이: 길의 비탈은 거리사진에서 처마 축대의 윗줄이 길과 이루는 높이(남쪽 4.3 m → 정문 1 m)로 다시 재었어요(8 % 남짓). 꼭대기(정문 북쪽 40 m)는 둘레의 옛 땅과 이으려고 실제보다 0.5 m 쯤 낮춰 지었어요.
어림한 것: 집들의 옆과 뒤·옥상, 나무 한 그루 한 그루의 자리, 운동장 안쪽 그물 기둥 자리, 쉼터 안의 사진(그림은 비움), 세워 둔 차.
단순하게 바꾼 것: 노란 울타리의 그림(글씨와 색 동그라미만 실제대로, 그림은 간단한 모양으로).
비운 것: 전화번호, 현수막, 사람 사진, 기관 무늬, 읽히지 않는 바닥 글씨."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg, P, body, lampwood
from baedari_x1 import disc, arrow
import baedari_s1_geo as Q
from baedari_s1_geo import AW, AE, AN, KE, BW, fp, ofs
ZONE = Q.Z4(); OVER = []; GONE = []
_c = [(1804, 474.4, 1.5), (1808, 475.5, 1.5), (1812, 477, 1.5), (1820, 480, 1.54), (1826, 481.5, 1.68), (1833, 484.5, 1.93), (1836, 484.5, 2.03), (1816, 474, 1.56), (1822, 475, 1.68), (1821.9, 470, 1.9), (1823.8, 464.6, 2.32), (1825.4, 460, 2.66), (1829.2, 450, 3.42), (1833, 440, 4.18), (1835.7, 432, 4.82), (1837.5, 425, 5.36), (1838.8, 420, 5.74), (1840.3, 415, 6.1), (1841.7, 410, 6.4), (1843, 404, 6.68), (1843.6, 400, 6.8), (1844, 395, 6.9), (1845, 390, 6.93), (1846, 384, 6.9), (1846.1, 379, 6.8), (1845.3, 374, 6.6), (1844, 368, 6.3), (1842.6, 362, 5.98), (1840.8, 356, 5.68), (1839, 351, 5.45)]
CTL = _c + [(x - 5.5, z - 1.6, y - .02) for x, z, y in _c[10:22]] + [(x + 5, z + 1.6, y) for x, z, y in _c[9:15]] + [(x + 4.6, z + .6, y + .02) for x, z, y in _c[17:29]] + [(1846, 428, 5.26), (1850, 428, 5.36), (1849, 435, 5.37), (1843, 430, 5.12), (1840.4, 428, 5.12), (1829, 468, 2.12), (1828, 474, 1.93), (1804, 463, 1.8), (1810, 465, 1.85), (1838, 392, 6.62), (1834, 389, 6.1), (1829, 388.5, 5.6), (1825, 388.5, 5.05), (1836, 396, 6.5), (1838, 381, 6.5), (1838, 372, 6.2), (1834, 357, 5.5), (1850, 361, 6.2), (1850, 352, 5.8), (1818, 466, 2.1), (1817, 457, 2.7), (1822, 446, 3.4), (1826, 436, 4.3), (1822, 424, 4.6), (1832, 424, 5.2)]
RW0 = np.array([1839.4, 437.7]); RD = np.array([-.3542, .9352]); RN = np.array([-.9352, -.3542]); RL = 36.2                    # 처마 축대: a = 정문 기둥에서 남쪽으로 잰 거리
PLAY = 5.37; TOP = 6.05; SOF = 4.55
FR = lambda: Fr(RW0, np.array([RN[1], -RN[0]]), RN)
aw = lambda z: float(np.interp(z, [q[1] for q in AW[::-1]], [q[0] for q in AW[::-1]])); ae = lambda z: float(np.interp(z, [q[1] for q in AE[::-1]], [q[0] for q in AE[::-1]])); an = lambda z: float(np.interp(z, [q[1] for q in AN[::-1]], [q[0] for q in AN[::-1]]))
mid = lambda z: np.array([(aw(z) + ae(z)) / 2 if z > 396 else ae(z) - 1.95 if z > 380 else (an(z) + ae(z)) / 2, z])
def tdir(z): d = mid(z - 1.) - mid(z + 1.); return d / np.linalg.norm(d)                       # 북쪽(오르막 쪽)
NK = [(1802.6, 470.4), (1806.5, 471.95), (1811.0, 473.5), (1813.5, 474.4), (1815.3, 474.5), (1816.8, 473.6), (1818.1, 472.0), (1818.75, 469.9)]
SEK = [(1824.05, 474.2), (1823.95, 476.0), (1824.2, 477.3), (1825.0, 478.4), (1826.4, 479.4), (1828.3, 480.4), (1831.2, 481.75), (1835.0, 483.5), (1840.0, 485.8)]                        # 남동 모퉁이 경계석
SHB = [(1831.9, 464.9), (1829.0, 472.3), (1829.35, 478.1)]; MB = [(1829.35, 478.1), (1838.9, 482.0)]                                               # 쉼터 뒷벽 · 민방위교육장 앞벽
def build():
    h = Hand("bb4", ZONE, CTL, seed=907, join="baedari_s1", free=[LineString([(1845.6, 420.6), (1847.8, 409.2), (1849.4, 402.8), (1850.4, 395), (1851.0, 387), (1851.2, 379), (1851.3, 373), (1850.6, 367.9)]).buffer(.7), LineString([(1845.6, 440.0), (1841.2, 452.4), (1836.8, 465.0), (1834.4, 471.4), (1835.2, 474.4), (1837.4, 477.4), (1839.7, 479.4)]).buffer(1.2), LineString([(1803.0, 466.8), (1803.6, 475.2), (1812, 478.6), (1822, 482.6), (1835.4, 487.7), (1837.8, 482.6)]).buffer(1.0)]); h.snap = 1; W = h.W; Z = h.Z
    H0 = unary_union([Pg(fp(i)) for i in Q.IN if i != 4257] + [Pg(Q.E24), Pg(Q.H25)]); zig = lambda x0, x1, z0, z1: sbox(x0, z0, x1, z1)
    yard = Pg([tuple(FR().uv(-1.2, -.62)), tuple(FR().uv(28.6, -.62)), (1832.6, 465.2), (1829.7, 472.4), (1830.1, 477.6), (1840.2, 481.9), (1845, 478), (1852, 438), (1846.6, 438.2), (1843.4, 436.8)]).intersection(Z); yl = h.level(yard, lambda x, z: np.zeros(np.shape(x)) + PLAY - .02, fit=False)
    bi = Pg([(1843.95, 421.9), *[(x + .26, z) for x, z in BW[1:]], (1849.6, 366.6), (1856, 364), (1856, 400), (1850, 421)]).intersection(Z).difference(Pg(Q.E24).buffer(1.0)); zt, yt_ = [366, 372, 379, 387, 402, 409, 412, 415, 422], [6.42, 6.5, 6.62, 6.64, 6.8, 6.78, 6.4, 5.6, 5.25]; bl = h.level(bi, lambda x, z: np.interp(z, zt, yt_), fit=False)
    # ── 바닥 ──
    corner_ = Pg([(1796, 474.4), *NK, (1818.95, 470.05), (1819.2, 469.5), (1823.8, 469.5), (1822.9, 474.0), *SEK[1:], (1840, 492), (1796, 492)]).intersection(Z)
    south = Pg([*AW[4:], (1843.4, 393.0), *[q for q in KE[::-1] if 395 <= q[1] <= 470.6], (1823.8, 470.2)]).intersection(Z); junc = Pg([(1841.4, 396.4), (1840.9, 392.0), (1838.6, 388.2), *AN[1:5], (1847.7, 379.6), *[q for q in KE[::-1] if 383 < q[1] < 396.5]]).intersection(Z)
    north = Pg([(1843.6, 383.6), *AN[3:], *[q for q in AE[::-1] if q[1] < 374.3], *[q for q in KE[::-1] if 373.8 < q[1] < 384.1]]).intersection(Z); road = unary_union([corner_, south, junc]).buffer(.02).buffer(-.02).difference(unary_union([H0, north]))
    h.add("conc", H0.buffer(-.08), lift=-.04, walk=False)
    h.add("soil", yard, col="#b09a72", mat="stucco", lift=.0, on=yl, walk=False); h.add("soil", bi, col="#7d7a55", mat="turf", lift=.0, on=bl, walk=False)
    ap = Pg([(ae(424.6), 424.6), (1843.0, 424.3), (1845.8, 422.7), (1853, 424), (1853, 440), (1846.0, 438.0), (1842.6, 436.6), (1841.4, 432.4), (ae(432.9), 432.9)]).intersection(Z)
    h.add("alley", ap.difference(road), col="#8e8b86"); h.add("road", road, col="#66676a"); h.add("road", north.difference(road), col="#93504a")
    # 동쪽 보도(회색 블록)와 측구: 아스팔트 가에서 1.1 m 가 콘크리트 측구, 그 밖이 경계석과 보도
    ek = [q for q in KE if q[1] < 474]; se = Pg([*SEK, (1840, 482.6), *MB[::-1], *SHB[::-1], tuple(FR().uv(28.1, -2.5)), tuple(FR().uv(28.1, 0)), tuple(FR().uv(-.2, 0)), (1839.0, 436.6), (1840.6, 432.3), *[q for q in ek[::-1] if 374.5 < q[1] <= 433][:0], (1838.6, 432.6), ]) if 0 else None
    eS = Pg([*[q for q in sorted(ek, key=lambda v: v[1]) if 432.6 < q[1] < 473.5], *SEK, (1841, 483.0), (1841, 480), (1836, 470), tuple(FR().uv(20, -3.2)), tuple(FR().uv(-1, -3)), (1841.2, 432.6)]).intersection(Z).difference(unary_union([road, ap, yard])); eN = Pg([*[q for q in sorted(ek, key=lambda v: v[1]) if 374.4 < q[1] < 424.4], (1843.4, 424.3), *[(x + .3, z) for x, z in BW[:-1]], (1850.6, 374.4), (1847.9, 374.4)]).intersection(Z).difference(unary_union([road, ap, bi]))
    h.add("walk", eS, col="#b5b1a8", mat="sq30"); h.add("walk", eN, col="#b5b1a8", mat="sq30")
    nwp = Pg([(1796, 466.0), *NK, (1818.6, 469.4), (1813.1, 469.9), (1803.0, 465.9), (1800, 462)]).intersection(Z).difference(unary_union([road, H0])); h.add("walk", nwp, col="#bdb7ab", mat="sq30")
    hexa = Pg([(1847.4, 374.6), (1849.9, 374.5), (1849.3, 371.4), (1848.5, 368.6), (1848.2, 367.4), (1845.9, 362.0), (1844.8, 359.8), (1843.4, 351.6), (1842.4, 348.6), (1840.6, 348.6), *AE[:18:-1][:0], *[q for q in AE if q[1] < 374.1][::-1]]).intersection(Z).difference(unary_union([road, north, H0])); h.add("bluish", hexa, col="#8cc6dc", mat="stucco", lift=.03)
    side_ = Pg([(1822, 385.2), (1840.4, 386.4), (1838.8, 388.0), (1840.2, 390.6), (1836.5, 391.4), (1830, 391.8), (1822, 391.6)]).intersection(Z).difference(road); h.add("wblock", side_, col="#a9a7a2", mat="sq30", lift=.02)
    park = Pg([(1834.0, 399.0), (1832.4, 392.4), (1836.5, 391.7), (1839.6, 391.4), (1840.6, 395.0), (1840.4, 400.6)]).intersection(Z).difference(unary_union([road, H0])); h.add("lawn", park, col="#7c8a4c", lift=.05)
    lot = Pg([(1835.4, 418.3), (1832.0, 431.3), (1830.2, 434.6), (1822.4, 430.8), (1812.2, 426.2), (1813.6, 417.6)]).intersection(Z); lot = unary_union([lot, Pg([(1835.4, 418.3), (1836.7, 412.2), (1831.0, 409.8), (1828.6, 416.4)]).intersection(Z)]).difference(unary_union([road, Pg(fp(4258)).buffer(.1), Pg(fp(4256)).buffer(.1)])); h.P[0] = (h.P[0][0], h.P[0][1].difference(lot), *h.P[0][2:]) if 0 else h.P[0]; h.add("lot", lot.difference(h.used), col="#77777a", lift=.0)
    h.add("conc", Z.difference(h.used), col="#aaa69b", lift=.02)
    h.kerbed(("walk",), ("road", "alley"), gutter=.82, col="#c9c6be"); h.crossing(1839.2, 433.6, 1.3); h.crossing(1842.6, 423.6, 1.2); h.crossing(1848.4, 374.6, 1.6); h.crossing(1825.6, 478.8, 1.6); h.crossing(1806.6, 471.9, 1.6)
    marks(h, road, north, hexa); h.bake(); import baedari_s1h as SH; east(h); gate(h); fences(h); poles(h); SH.houses(h); h.spots = {k: [x, round(h.gy(x, z), 2), z] for k, x, z in (("n-school", 1848.2, 426.0), ("y-1919", 1826.7, 469.8), ("c-book-to", 1841.2, 429.4), ("f-gate", 1840.2, 431.2), ("f-shade", 1830.3, 470.6))}; return h

def marks(h, road, north, hexa):
    YL, WH, RED, YS = "#dba92c", "#e8e6de", "#9a5048", "#e3b43a"; P_ = h.paint; sub = shapely.ops.substring
    def dbl(L, d, a=0, b=1e9): 
        for e in (d, d + (.24 if d > 0 else -.24)): g = LineString(L).parallel_offset(abs(e), "left" if e > 0 else "right", join_style=1); P_(sub(g, a, min(b, g.length - .05)).buffer(.06, cap_style=2), YL)
    inn = unary_union([Pg([*AW[4:], *[q for q in AE[::-1] if 395 <= q[1] <= 470.1]])]).buffer(-.42)
    def cross(z0, z1, col, cl=None, lift=.008):
        a, b = mid(z0), mid(z1); t0, t1 = tdir(z0), tdir(z1); n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]]); P_(Pg([a - n0 * 4, a + n0 * 4, b + n1 * 4, b - n1 * 4]).intersection(cl or inn), col, lift=lift)
    # 노란 겹선: 양쪽 가
    aw_ = [q for q in AW[4:]]; dbl(aw_, .16, 0, 40.4); dbl(aw_, .16, 45.6, 47.4); dbl(aw_, .16, 48.9, 51.2); dbl(aw_, .16, 62.0, 78.5); dbl([(ae(z), z) for z in np.arange(470, 432.9, -1.)], -.16); dbl([(ae(z), z) for z in np.arange(425.4, 373.6, -1.)], -.16); dbl([(1839.0, 388.0), *AN[1:]], .16, .3)
    P_(LineString([(1802.6, 471.15), (1806.5, 472.65), (1811.0, 474.25), (1813.6, 475.15), (1815.6, 475.15), (1817.2, 474.1), (1818.6, 472.3), (1819.25, 470.0)]).buffer(.07, cap_style=2), YL); P_(LineString([(1822.85, 474.0), (1823.0, 476.6), (1823.85, 478.3), (1825.4, 479.5), (1827.9, 480.95), (1830.9, 482.4), (1834.7, 484.1), (1840, 486.5)]).buffer(.07, cap_style=2), YL)
    # 붉은 띠
    for a, b in ((467.6, 466.6), (463.4, 462.4), (459.8, 458.8), (456.6, 454.8), (452.9, 452.1), (449.6, 448.0), (441.0, 440.1), (437.0, 436.1), (433.3, 432.4), (429.4, 428.3), (424.6, 423.5), (410.7, 409.2), (403.7, 402.2)): cross(a, b, RED)
    cross(422.6, 421.1, RED, sbox(1830, 418, 1838.2, 424).intersection(inn)); cross(420.7, 411.8, "#48494d", inn.buffer(.4), lift=.004)                    # 새로 덮은 검은 아스팔트
    # 노랑·흰 줄 횡단보도 둘(길 방향 줄)
    for z0, z1 in ((447.4, 443.6), (406.3, 403.9)):
        c = mid((z0 + z1) / 2); t = tdir((z0 + z1) / 2); n = np.array([-t[1], t[0]]); w_ = 3.0 if z0 > 420 else 3.3
        for k in range(8): u = -w_ / 2 + w_ * k / 8; q = [c + n * u - t * (z0 - z1) / 2 * 1.05, c + n * (u + w_ / 8) - t * (z0 - z1) / 2 * 1.05, c + n * (u + w_ / 8) + t * (z0 - z1) / 2 * 1.05, c + n * u + t * (z0 - z1) / 2 * 1.05]; P_(Pg(q), YS if k % 2 else WH, lift=.016)
    # 바닥 글씨(북쪽으로 오르는 사람에게 바로 보여요)
    tx = lambda z, s, w, hh, dx=0.: ftext(h, mid(z) + np.array([dx, 0]), tdir(z), s, w, hh, WH)
    def ring(z, s, dx=0.): c = mid(z) + np.array([dx, 0]); P_(Point(c).buffer(.92, 20).difference(Point(c).buffer(.76, 20)), WH, lift=.014); ftext(h, c, tdir(z), s, .95, .95, WH)
    tx(454.2, "어린이", 1.9, 1.7); tx(456.8, "보호구역", 2.3, 1.8); ring(459.3, "30"); arrow(h, tuple(mid(469.0)), tdir(469.0), 2.4)
    tx(473.4, "일방통행", 2.9, 1.5)
    P_(LineString([(1843.3, 397.2), (1845.7, 396.7)]).buffer(.17, cap_style=2), WH); ftext(h, np.array([1844.0, 399.1]), tdir(399.0), "일시정지", 2.9, 1.9, WH); tx(389.0, "일방통행", 2.8, 2.6, .1)
    ring(370.6, "30"); tx(355.6, "어린이", 1.8, 1.7); tx(358.4, "보호구역", 2.2, 1.8)
    # 정문 앞: 청록 미끄럼막이와 노란 빗금 세모
    g_ = Pg([(ae(425.4) + .1, 425.4), (1842.2, 425.0), (1841.0, 431.6), (ae(432.3) + .1, 432.3)]); P_(g_, ("#6fae98", "stucco"), lift=.008, trim=False); tri = Pg([(ae(424.6) - .1, 423.8), (1842.4, 424.6), (ae(427.8) + .2, 427.8)]); [P_(LineString([(1838.4 + .55 * k, 421.8), (1840.4 + .55 * k, 429.5)]).buffer(.11, cap_style=2).intersection(tri), YS, lift=.016, trim=False) for k in range(-3, 8)]
    P_(LineString([(1841.7, 424.8), (1840.4, 432.0)]).buffer(.2, cap_style=2), "#c9c6bd", lift=.012, trim=False)
    # 노란 점자블록: 보도 가운데 줄
    ty = "#dfb23c"; ek = LineString([q for q in KE if 433.6 < q[1] < 473.4]).parallel_offset(.95, "left", join_style=1) if 0 else None
    for A, B in ((434.4, 472.6), (375.4, 423.0)):
        q = [(ae(z) + 1.86 * 1.05 + (.1 if z < 400 else 0), z + .38) for z in np.arange(A, B, 1.5)]; P_(LineString(q).buffer(.15, cap_style=2), ty, lift=.012, trim=False)
    P_(LineString([(1825.3, 472.6), (1825.4, 476.6), (1826.6, 478.0), (1829.0, 479.3), (1839.5, 483.7)]).buffer(.15, cap_style=2), ty, lift=.012, trim=False); P_(LineString([(1802.6, 468.9), (1806.5, 470.4), (1812.4, 472.7)]).buffer(.15, cap_style=2), ty, lift=.012, trim=False)
    # 하늘색 보도의 육각 줄
    r = .30; seg = []; b = hexa.bounds
    for i in range(int((b[2] - b[0]) / (1.5 * r)) + 2):
        for j in range(int((b[3] - b[1]) / (r * 3 ** .5)) + 2):
            c = (b[0] + 1.5 * r * i, b[1] + r * 3 ** .5 * (j + .5 * (i % 2)))
            if hexa.distance(Point(c)) < r: v = [(c[0] + r * math.cos(math.pi / 3 * k), c[1] + r * math.sin(math.pi / 3 * k)) for k in range(4)]; seg += [LineString([v[k], v[k + 1]]) for k in range(3)]
    P_(unary_union([q.buffer(.017, cap_style=2, quad_segs=1) for q in seg]).intersection(hexa.buffer(-.03)), "#5d93ab", lift=.008, trim=False)
    for z, dx in ((461.5, -.9), (446.8, 1.75), (438.6, 1.7), (430.0, -1.2), (399.0, .9), (376.0, -1.0)): c = mid(z) + np.array([dx, 0]); P_(Point(c).buffer(.36, 12), "#4d4a46", lift=.012); P_(Point(c).buffer(.29, 10), "#655f57", lift=.016)
    for x, z in ((1812, 480), (1824, 482.4), (1819.4, 478.6), (1822.6, 477.4)): P_(Point(x, z).buffer(.38, 12), "#54453a", lift=.012); P_(Point(x, z).buffer(.3, 10), "#7d6a56", lift=.016)
    import baedari_s2 as S2; S2.shared(h)

def east(h):
    """학교 서쪽의 처마 축대: 막돌·네모돌·셔터·문·쉼터, 위의 초록 철망과 높은 그물"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; f = FR(); g = lambda a, z=.4: h.gy(*f.uv(a, z)); wh, gy, bs = M("#e2e0da", "stucco"), M("#8f9398", "stucco"), M("#cfccc6", "stucco"); rub, blk = M("#a89a80", "rubble"), M("#b4ac9c", "ashlar")
    f.box(G, .0, 5.45, 3.6, 5.95, -.5, .0, blk, skip="d"); f.box(G, -.04, 5.5, 5.95, 6.07, -.55, .06, M("#c9c1b1", "stone"), skip="")                     # 네모 막돌 축대
    f.box(G, 5.45, 28.1, 1.6, TOP, -.5, .0, bs, skip="d"); [f.box(G, a, b, g((a + b) / 2) - .5, SOF, .0, .09, rub, skip="d") for a, b in ((5.5, 8.35), (14.55, 17.8))]
    f.box(G, 5.45, 35.4, SOF, TOP, -.45, .35, wh, skip=""); f.box(D, 5.45, 35.4, 5.46, 5.76, .35, .36, gy, skip="b"); f.box(G, 5.45, 35.4, TOP, TOP + .07, -.5, .4, M("#cfccc4", "stone"), skip="")
    for a, b in ((8.65, 9.95), (10.25, 11.75), (11.8, 13.2), (13.4, 14.45)): y = g(a) + .15; F.quad(f.uv(a, .03), f.uv(b, .03), y, SOF - .12, M("#b9bcbc", "plain"), "shutter", n=1, ch=2.0); f.box(D, a - .06, a, y, SOF - .05, .0, .07, PL("#a4a8a9"), skip="b"); f.box(D, b, b + .06, y, SOF - .05, .0, .07, PL("#a4a8a9"), skip="b")
    for a in (18.1, 28.0): f.box(D, a - .04, a + .06, g(a), SOF, .0, .1, PL("#c9c7c0"), skip="b")
    y = g(19) + .02; f.box(D, 18.45, 19.4, y, y + 2.0, .0, .04, PL("#d9cfae"), skip="b"); f.box(D, 18.38, 18.45, y, y + 2.05, .0, .06, PL("#57544e"), skip="b"); y = g(26.4) + .05
    for a, b in ((25.55, 26.48), (26.56, 27.5)): f.box(D, a, b, y, y + 1.75, .0, .05, PL("#c5c8c9"), skip="b"); [f.box(D, a + .08, b - .08, y + e, y + e + .035, .05, .065, PL("#8f9395"), skip="b") for e in np.arange(.12, 1.68, .085)]
    f.box(D, 25.55, 27.5, y + 1.8, SOF - .1, .0, .05, PL("#aeb2b3"), skip="b"); fence_(h, np.array(f.uv(0, .05)), np.array(f.uv(28.1, .05)), 1.0, TOP + 1); h.walls.append(LineString([f.uv(0, 0), f.uv(28.1, 0)]))
    # ── 쉼터: 물러난 뒷벽(잿빛·베이지 세모 무늬), 사진판 자리, 처마 ──
    MU = ["#6f6c72", "#d6cba8", "#a9a4a6", "#8b8790", "#c7c0b4", "#57545a", "#b3a2a6"]
    def mural(a, b, y0, y1, seed, eye=(1822., 474.)):
        t = (b - a) / math.dist(a, b); L = math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if n @ (np.array(eye) - (a + b) / 2) > 0 else -n; tt = np.array([n[1], -n[0]]); q = Fr(a if float(tt @ t) > 0 else b, tt, n); rg = np.random.default_rng(seed); q.box(G, 0, L, y0 - .5, y1, -.3, .0, M(MU[4], "stucco"), skip="d"); x = 0.
        while x < L - .1:
            w = min(L - x, rg.uniform(.9, 1.6)); s0, s1 = rg.uniform(.15, .85), rg.uniform(.15, .85); m = y0 + (y1 - y0) * rg.uniform(.3, .7); c = rg.permutation(len(MU))[:3]
            for pts, k in (([(x, y0), (x + w * s0, y0), (x + w * s1, m), (x, m)], c[0]), ([(x + w * s0, y0), (x + w, y0), (x + w, y1), (x + w * s1, m)], c[1]), ([(x, m), (x + w * s1, m), (x + w, y1), (x, y1)], c[2])): q.quad(G, [(u, v, .012) for u, v in pts], M(MU[k], "stucco"))
            x += w
        fence_(h, a, b, y0 - .5, y1 + 1); h.walls.append(LineString([a, b])); return q, L
    p0, p1, p2 = (np.array(v) for v in SHB); y0 = h.gy(1829.6, 468.5)
    q0, _ = mural(np.array(f.uv(28.1, .0)), p0, y0, SOF, 5); q1, L1 = mural(p0, p1, y0, SOF, 7); q2, L2 = mural(p1, p2, y0, SOF, 9)
    q0.box(D, .45, 2.2, y0 + .75, y0 + 1.95, .02, .08, PL("#5a3d2c"), skip="b"); q0.box(D, .53, 2.12, y0 + .83, y0 + 1.8, .08, .085, PL("#e2ddd0"), skip="b"); [q0.box(D, .66 + .36 * (k % 4), .92 + .36 * (k % 4), y0 + (1.45 if k < 4 else 1.0), y0 + (1.65 if k < 4 else 1.2), .085, .09, PL(("#8d8a82", "#a39e92")[k % 2]), skip="b") for k in range(8)]
    for q, xs in ((q1, (1.2, 3.1, 5.1, 6.9)), (q2, (1.1, 3.2))):
        for x in xs: q.box(D, x - .55, x + .55, y0 + .95, y0 + 2.1, .02, .06, PL("#4a3a2e"), skip="b"); q.box(D, x - .5, x + .5, y0 + 1.32, y0 + 2.05, .06, .065, PL("#8d8a82"), skip="b"); q.box(D, x - .5, x + .5, y0 + 1.0, y0 + 1.28, .06, .065, PL("#b9b2a2"), skip="b"); q.box(D, x - .06, x + .06, SOF - .3, SOF - .12, .0, .2, PL("#2a2c2e"), skip="")
    W.sign(q2, 4.3, y0 + 1.35, .03, .95, .3, "창영초등학교", ("#d6cba8", "#3a3632"), bare=True)
    ef = [tuple(f.uv(27.9, .35)), tuple(f.uv(35.4, .35)), (1826.0, 474.5), (1827.0, 477.0), (1829.0, 478.7), (1840.0, 483.2)]; bk = [(1841, 481.4), (1830.2, 477.0), (1829.9, 472.6), (1832.6, 465.4), tuple(f.uv(27.9, -.4))]; slab = Pg([*ef, *bk])
    cap(G, slab, TOP, M("#bcb9b1", "stucco")); from baedari_s1h import flat; flat(G, slab.buffer(-.255, join_style=2).difference(Pg([f.uv(5.4, .36), f.uv(35.45, .36), f.uv(35.45, -.46), f.uv(5.4, -.46)])), SOF, M("#b9b4a8", "stucco"), False)
    for a, b in zip(ef[1:], ef[2:]):
        a, b = np.array(a), np.array(b); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if n @ (np.array([1822., 482.]) - (a + b) / 2) > 0 else -n; tt = np.array([n[1], -n[0]]); q = Fr(a if float(tt @ t) > 0 else b, tt, n); L = math.dist(a, b); q.box(G, -.02, L + .02, SOF, TOP, -.25, .0, wh, skip=""); q.box(D, 0, L, 5.46, 5.76, .0, .012, gy, skip="b"); q.box(G, 0, L, TOP, TOP + .07, -.3, .05, M("#cfccc4", "stone"), skip="")
    h.rail([tuple(np.array(v) + [.5, -.35]) for v in ef[1:4]], 1.0, "#d5d8d8", 2.0, 1, .04, y=lambda u: TOP, pick=.2, block=False)
    # 민방위교육장: 같은 무늬 벽, 흰 문, 이름
    qm, Lm = mural(np.array(MB[0]), np.array(MB[1]), h.gy(1832, 480.2), SOF, 21, (1830., 490.)); ym = h.gy(1832.4, 480.4); s_ = 1 if qm.uv(Lm, 0)[0] > qm.uv(0, 0)[0] else -1; X = lambda u: u if s_ > 0 else Lm - u
    for u0, u1 in ((.1, 2.05), (7.5, 9.4)): a, b = sorted((X(u0), X(u1))); ym = h.gy(*qm.uv((a + b) / 2, .3)); qm.box(D, a - .1, b + .1, ym, ym + 2.3, .02, .06, PL("#6f6c72"), skip="b"); qm.box(D, a, b, ym + .02, ym + 2.15, .06, .1, PL("#eef0ee"), skip="b"); qm.box(D, (a + b) / 2 - .015, (a + b) / 2 + .015, ym, ym + 1.7, .1, .11, PL("#8f9294"), skip="b")
    qs = Fr(np.array(qm.uv(X(3.5), 1.05)), qm.t, qm.n); W.sign(qs, 0, 5.02, .02, 5.4, .62, "제물포구민방위교육장", ("#e2e0da", "#2b4a8c"), bare=True); x, z = qm.uv(X(1.4) if 0 else X(-.2) + .0, .8); W.kerb_item if 0 else None
    # 새집 모양 작은 책장
    x, z = 1829.0, 476.4; y = h.gy(x, z); D.cbox((x - .5, y + .5, z), (.1, 1.0, .1), PL("#7a3f2c")); D.cbox((x - .5, y + 1.2, z), (.42, .4, .36), PL("#a2492f")); D.cbox((x - .5, y + 1.44, z), (.56, .08, .5), PL("#8a3a26"))
    # ── 위쪽: 초록 철망, 덩굴, 나무, 높은 그물 ──
    gr = PL("#3aa583"); n = 15
    for k in range(n + 1): a = .15 + 35.2 * k / n; f.box(D, a - .04, a + .04, TOP, TOP + 2.55, -.28, -.2, gr, skip="b")
    for y in (.08, .85, 1.7, 2.5): f.box(D, .15, 35.35, TOP + y, TOP + y + .045, -.26, -.22, gr, skip="")
    for a in np.arange(.3, 35.3, .16): f.box(D, a - .007, a + .007, TOP + .1, TOP + 2.5, -.245, -.235, gr, skip="tb")
    for y in np.arange(.25, 2.5, .2): f.box(D, .15, 35.35, TOP + y - .006, TOP + y + .006, -.245, -.235, gr, skip="b")
    for a, r in ((13.2, .5), (14.2, .7), (15.1, .8), (16.0, .75), (16.9, .6), (17.8, .45)): x, z = f.uv(a, -.2); bush_mark(D, x, TOP + .5, z, r, "shrub", .8)
    np_, nt = PL("#3f9f86"), PL("#5c8f8a"); A = [3.0, 9.4, 15.8, 22.2, 28.6, 35.0]
    for a in A: x, z = f.uv(a, -1.5); cone_(G, x, z, PLAY - .2, .13, .09, 12.6, np_, n=8)
    for a, b in zip(A, A[1:]): [f.box(D, a, b, y - .008, y + .008, -1.51, -1.49, nt, skip="b") for y in np.arange(9.2, 17.7, .85)]; [f.box(D, u - .008, u + .008, 9.2, 17.7, -1.51, -1.49, nt, skip="tb") for u in np.arange(a + .8, b, .8)]
    for a, t in ((2.2, 5.8), (6.6, 6.2), (11.2, 6.0), (19.6, 5.4), (24.0, 5.6), (27.6, 5.2), (31.8, 5.6)): x, z = f.uv(a, -2.2); tree_mark(G, x, PLAY - .05, z, t, "zelkova", post=False)

def gate(h):
    """정문: 돌기둥 셋, 관리실, 접이문"""
    W, G, D = h.W, h.W.G, h.W.D; st, cp = M("#c6c0b3", "ashlar"), M("#b7afa1", "stone"); f = Fr(np.array([1840.75, 433.75]), np.array([-.196, .981]), np.array([-.981, -.196]))
    def pil(u, w, hh, z0=-.72, z1=.0, n=4):
        g = min(h.gy(*f.uv(u - w / 2, .2)), h.gy(*f.uv(u + w / 2, .2)), h.gy(*f.uv(u, -.6))); f.box(G, u - w / 2, u + w / 2, g - .3, g + hh, z0, z1, st, skip="d")
        for k in range(1, n): f.box(D, u - w / 2 - .005, u + w / 2 + .005, g + hh * k / n - .02, g + hh * k / n + .02, z0 - .005, z1 + .005, PL("#97907f"), skip="")
        for k in range(n): x = u + (.0 if k % 2 else -.22) ; f.box(D, x - .018, x + .018, g + hh * k / n, g + hh * (k + 1) / n, z1 - .01, z1 + .006, PL("#97907f"), skip="b")
        f.box(G, u - w / 2 - .14, u + w / 2 + .14, g + hh, g + hh + .3, z0 - .14, z1 + .14, cp, skip=""); f.box(G, u - w / 2 + .05, u + w / 2 - .05, g + hh + .3, g + hh + .42, z0 + .05, z1 - .05, cp, skip="d"); a, b = np.array(f.uv(u - w / 2, -.35)), np.array(f.uv(u + w / 2, -.35)); fence_(h, a, b, g - .3, g + hh); fence_(h, np.array(f.uv(u, .0)), np.array(f.uv(u, -.7)), g - .3, g + hh); return g
    g = pil(0, 1.55, 2.2); pil(2.95, 1.6, 2.62)
    pl = lambda u0, u1, y0, y1, bg, fg, t: (f.box(D, u0, u1, g + y0, g + y1, .0, .05, PL(bg), skip="b"), W.sign(f, (u0 + u1) / 2, g + (y0 + y1) / 2, .064, (u1 - u0) * .9, (y1 - y0) * .8, t, (bg, fg), bare=True))
    pl(-.52, .32, 1.42, 1.92, "#2f6a52", "#e9ecdf", "인천창영초등학교"); pl(-.42, .32, .9, 1.32, "#a88a3a", "#3a2f14", ""); f.box(D, 2.6, 3.3, g + 1.6, g + 2.05, .0, .05, PL("#2f6a52"), skip="b")
    # 두 기둥 사이 스텐 접이문
    for k in range(9): u = .88 + .145 * k; y = g + .08; D.beam(f.p(u, y, -.3), f.p(u, y + 1.35, -.3), .03, .03, PL("#c3c8c9")); k < 8 and (D.beam(f.p(u, y + .1, -.3), f.p(u + .145, y + 1.2, -.3), .016, .016, PL("#c3c8c9")), D.beam(f.p(u + .145, y + .1, -.3), f.p(u, y + 1.2, -.3), .016, .016, PL("#c3c8c9")))
    fence_(h, np.array(f.uv(.7, -.3)), np.array(f.uv(2.2, -.3)), g - .3, g + 1.6); fence_(h, np.array(f.uv(3.7, -.3)), np.array(f.uv(4.7, -.3)), g - .3, g + 2.5); f.box(G, 3.7, 4.5, g - .4, 5.95, -.6, -.05, M("#b4ac9c", "ashlar"), skip="d")
    # 북쪽 기둥(쪽문 자리)
    f = Fr(np.array([1842.45, 424.5]), np.array([RN[1], -RN[0]]), RN); g = pil(0, 1.45, 1.75); [f.box(D, .78 + .02, .8 + .02, g + .1, g + 1.5, z, z + .02, PL("#c3c8c9"), skip="") for z in np.arange(-.62, -.08, .1)]
    # 관리실: 밤색 나무벽, 흰 지붕, 청록 차양, 창
    c = np.array([1843.7, 434.5]); n = np.array([.1, -.995]); q = Fr(c, np.array([n[1], -n[0]]), n); y = h.gy(*q.uv(0, 1.5)); wd = M("#6b4a34", "wood"); q.box(G, -1.4, 1.4, y - .3, y + 2.3, -1.2, 1.1, wd, skip="d"); q.box(G, -1.65, 1.65, y + 2.3, y + 2.42, -1.45, 1.4, M("#dfe3e2", "stucco"), skip=""); c_ = [(-1.65, -1.45), (1.65, -1.45), (1.65, 1.4), (-1.65, 1.4)]
    for i in range(4): a, b = c_[i], c_[(i + 1) % 4]; [G.tri(*v, M("#e6e9e8", "rib")) for v in ((q.p(a[0], y + 2.42, a[1]), q.p(b[0], y + 2.42, b[1]), q.p(0, y + 3.0, 0)), (q.p(b[0], y + 2.42, b[1]), q.p(a[0], y + 2.42, a[1]), q.p(0, y + 3.0, 0)))]
    q.box(D, -1.05, .95, y + 1.05, y + 1.75, 1.1, 1.14, PL("#eceeee"), skip="b"); [q.box(D, a, a + .58, y + 1.11, y + 1.69, 1.14, 1.146, PL("#51626a"), skip="b") for a in (-.99, -.35, .29)]; q.quad(G, [(-1.7, y + 1.9, 1.75), (1.4, y + 1.9, 1.75), (1.4, y + 2.08, 1.1), (-1.7, y + 2.08, 1.1)], PL("#2f9a94")); q.quad(G, [(1.4, y + 1.89, 1.75), (-1.7, y + 1.89, 1.75), (-1.7, y + 2.07, 1.1), (1.4, y + 2.07, 1.1)], PL("#27807b"))
    W.sign(q, 0, y + 2.19, 1.115, 2.0, .17, "인천창영초등학교", ("#6b4a34", "#f0ece0"), bare=True); q.box(D, -1.1, .7, y + .42, y + .48, 1.2, 1.6, PL("#3a2e26"), skip=""); [q.box(D, a, a + .06, y, y + .42, 1.25, 1.55, PL("#2a2624"), skip="") for a in (-1.0, .55)]
    for a, b in (((-1.4, 1.1), (1.4, 1.1)), ((1.4, 1.1), (1.4, -1.2)), ((-1.4, -1.2), (-1.4, 1.1)), ((-1.4, -1.2), (1.4, -1.2))): fence_(h, np.array(q.uv(*a)), np.array(q.uv(*b)), y - .3, y + 2.4)
    # ── 붉은 벽돌 담: 기둥 6.5 m 마다, 마디마다 계단꼴로 높아지는 윗줄, 화강석 네모 셋, 세로 틈, 벽돌 갓 ──
    L = LineString(BW); br, cb, cc, gn = M("#a9553c", "brick"), M("#b5603f", "brick"), M("#c9c6bd", "stucco"), PL("#cbc7bb"); N = 5; st_ = 0.; S = [0., 6.6, 13.1, 19.6, 26.2]
    for i in range(4):
        u0, u1 = S[i], S[i + 1]; a, b = np.array(L.interpolate(u0).coords[0]), np.array(L.interpolate(u1).coords[0]); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if n[0] < 0 else -n; tt = np.array([n[1], -n[0]]); fl = float(tt @ t) > 0; q = Fr(a if fl else b, tt, n); l = math.dist(a, b); X = (lambda u: u) if fl else (lambda u: l - u)
        ga, gb = h.gy(*(a + n * .4)), h.gy(*(b + n * .4)); y1 = max(ga, gb) + 1.32; q.box(G, 0, l, min(ga, gb) - .4, y1, -.24, .0, br, skip="d"); m = 8
        for k in range(m): u, v = l * k / m, l * (k + 1) / m; gg = h.gy(*q.uv((u + v) / 2, .3)); q.box(G, u, v, gg - .3, gg + .22, .0, .05, cc, skip="d")
        q.quad(G, [(0, y1 - .02, .16), (l, y1 - .02, .16), (l, y1 + .2, -.12), (0, y1 + .2, -.12)], cb); q.quad(G, [(l, y1 - .02, -.4), (0, y1 - .02, -.4), (0, y1 + .2, -.12), (l, y1 + .2, -.12)], cb); q.quad(G, [(l, y1 - .02, .16), (0, y1 - .02, .16), (0, y1 - .03, -.4), (l, y1 - .03, -.4)], cb)
        for w_ in (.2, .5, .78): x = X(l * w_); q.box(D, x - .22, x + .22, y1 - .62, y1 - .2, .0, .05, M("#d0ccc0", "rubble"), skip="b")
        for w_ in (.12, .36, .62, .9): x = X(l * w_); gg = h.gy(*q.uv(x, .3)); [q.box(D, x + e, x + e + .035, gg + .28, gg + .75, .0, .012, PL("#4a2a22"), skip="b") for e in (-.09, .07)]
        fence_(h, a, b, min(ga, gb) - .4, y1 + .4); h.walls.append(LineString([a, b]))
        if i or 1: g = min(ga, h.gy(*(a + n * .4))); yp = max(y1, prev) + .22 if i else y1 + .3; q0 = Fr(a, tt, n); q0.box(G, -.33, .33, g - .4, yp, -.45, .14, br, skip="d"); q0.box(G, -.42, .42, yp, yp + .1, -.54, .23, M("#c6c3bb", "stone"), skip=""); [q0.box(D, e - .05, e + .05, g + .45 + .45 * j, g + .53 + .45 * j, .14, .15, PL("#4a2a22"), skip="b") for j in range(3) for e in (-.14, .14)]
        prev = y1
    # 북쪽 긴 담: 윗줄이 판판한 2 m 벽돌 담, 흰 굽
    u = 26.2; g = h.gy(*(np.array(L.interpolate(u).coords[0]) + [-.4, 0])); a = np.array(L.interpolate(u).coords[0]); q0 = Fr(a, np.array([0., 1.]) * -1 if 0 else np.array([.0, 1.]), np.array([-1., .0])); q0.box(G, -.38, .38, g - .4, g + 1.95, -.5, .16, br, skip="d"); q0.box(G, -.5, .5, g + 1.95, g + 2.08, -.6, .26, M("#c6c3bb", "stone"), skip="")
    n_ = int((L.length - u) / 2.4); us = np.linspace(u, L.length, n_ + 1); Y = [h.gy(*(np.array(L.interpolate(v).coords[0]) + [-.45, 0])) for v in us]
    for i in range(n_):
        a, b = np.array(L.interpolate(us[i]).coords[0]), np.array(L.interpolate(us[i + 1]).coords[0]); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if n[0] < 0 else -n; tt = np.array([n[1], -n[0]]); fl = float(tt @ t) > 0; q = Fr(a if fl else b, tt, n); l = math.dist(a, b); y1 = max(Y[i], Y[i + 1]) + 1.95; q.box(G, 0, l, min(Y[i], Y[i + 1]) - .4, y1, -.24, .0, br, skip="d"); q.box(G, 0, l, y1, y1 + .07, -.26, .02, cb, skip="d"); q.box(G, 0, l, min(Y[i], Y[i + 1]) - .3, max(Y[i], Y[i + 1]) + .3, .0, .05, M("#e6e4de", "stucco"), skip="d"); q.box(D, -.02, .03, Y[i], y1, .0, .015, PL("#5a3226"), skip="b"); fence_(h, a, b, min(Y[i], Y[i + 1]) - .4, y1 + .4); h.walls.append(LineString([a, b]))
    # 담 끝의 알록달록 블록 화단 턱
    A = [(1849.95, 374.3), (1849.35, 371.4), (1848.55, 368.7)]; h.wall(A, [h.gy(1849.6, 374) + .32, h.gy(1849, 371.4) + .6, h.gy(1848.2, 368.7) + .75], "#b08a6c", mat="gabion", th=.95, side=-1, capc="#a39a8c", capw=.04, caph=.07); [fence_(h, np.array(a), np.array(b), 5.5, 8.5) for a, b in zip(A, A[1:])]

def fences(h):
    """보도 가의 노란 울타리: 1.9 m 마다 노란 기둥, 세 가지 판(3.1운동 발상지 / 해 숫자 / 아이들)"""
    W, D = h.W, h.W.D; ye, og, cr, red, mint, blue, wt = PL("#ecc81e"), PL("#d9692b"), PL("#e8d9a4"), PL("#c8242c"), PL("#84cfa6"), PL("#2450a0"), PL("#f3f1e8")
    def ringd(q, x, y, r, c, rim): disc(D, q, x, y, r, .0, rim, 14); disc(D, q, x, y, r * .82, .012, c, 14); qb = Fr(q.o if hasattr(q, "o") else np.array(q.uv(0, 0)), -q.t, -q.n); disc(D, qb, -x, y, r, .0, rim, 14); disc(D, qb, -x, y, r * .82, .012, c, 14)
    def panel(a, b, kind):
        a, b = np.array(a), np.array(b); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if n[0] < 0 else -n; tt = np.array([n[1], -n[0]]); fl = float(tt @ t) > 0; o = a if fl else b; e = b if fl else a; ya, yb = h.gy(*o), h.gy(*e); q = Fr(o, tt, n); L = math.dist(a, b); Y = lambda x: ya + (yb - ya) * x / L; bar = lambda x0, y0, x1, y1, c, w=.03: D.beam(q.p(x0, Y(x0) + y0, 0), q.p(x1, Y(x1) + y1, 0), w, w, c)
        both = lambda x, y, w_, hh, s, col: [W.sign(g_, u, Y(x) + y, .026, w_, hh, s, col, bare=True) for g_, u in ((q, x), (Fr(np.array(q.uv(0, 0)), -q.t, -q.n), -x))]
        if kind == "A":
            for k, y in enumerate((.18, .34, .5, .66, .82)): [bar(L * i / 6, y + .05 * math.sin(i * 1.1 + k), L * (i + 1) / 6, y + .05 * math.sin((i + 1) * 1.1 + k), og, .022) for i in range(6)]
            D_ = [(.22, .3), (.3, .22), (.9, .2), (1.3, .24), (1.62, .3), (1.6, .62), (1.42, .8), (1.0, .72), (.5, .78), (.3, .6)]; c = (.95, .5)
            for g_, s_ in ((1, .012), (-1, -.012)):
                for i in range(len(D_)): p_, r_ = D_[i], D_[(i + 1) % len(D_)]; v = [q.p(c[0], Y(c[0]) + c[1], s_), q.p(p_[0], Y(p_[0]) + p_[1], s_), q.p(r_[0], Y(r_[0]) + r_[1], s_)]; D.tri(*(v if g_ > 0 else v[::-1]), og); D.tri(*(v[::-1] if g_ > 0 else v), og)
            for x in (.42, 1.45): ringd(q, x, Y(x) + .68, .14, wt, wt)
            both(.95, .6, .62, .2, "인천의", ("#d9692b", "#ffffff")); both(.95, .37, 1.15, .2, "3.1운동발상지", ("#d9692b", "#ffffff"))
            for x, y, r, c_ in ((.28, .98, .075, blue), (.8, 1.0, .1, mint), (1.52, 1.06, .13, red)): ringd(q, x, Y(x) + y, r, c_, og)
        elif kind == "B":
            for y in (.16, .4, .7, .95): bar(0, y, L, y, ye, .024)
            v = [(.06, .98), (.62, .92), (.72, .62), (.5, .2), (.3, .16), (.12, .4)]
            for s_ in (.012, -.012):
                for i in range(1, len(v) - 1): w_ = [q.p(x, Y(x) + y, s_) for x, y in (v[0], v[i], v[i + 1])]; c_ = mint if i == 1 else ye; D.tri(*w_, c_); D.tri(*w_[::-1], c_)
            both(.92, .86, .42, .17, "1937", ("#6b6b6b", "#e0b800")); both(1.2, .68, .5, .2, "1965", ("#6b6b6b", "#e0b800")); v = [(1.02, .12), (1.14, .46), (1.26, .12)]; [D.tri(*w_, red) for w_ in ([q.p(x, Y(x) + y, .014) for x, y in v], [q.p(x, Y(x) + y, -.014) for x, y in v[::-1]])]; q.box(D, 1.56, 1.76, Y(1.66) + .3, Y(1.66) + .86, -.012, .012, wt, skip="")
        else:
            for y in (.14, .36, .6, .86): bar(0, y, L, y + .02, cr, .022)
            for x, hh, c_ in ((.32, .42, mint), (.74, .72, red), (1.1, .4, blue), (1.36, .36, red), (1.62, .48, mint)):
                q.box(D, x - .05 - hh * .05, x + .05 + hh * .05, Y(x) + .1, Y(x) + .1 + hh * .55, -.014, .014, cr, skip=""); q.box(D, x - .07 - hh * .06, x + .07 + hh * .06, Y(x) + .1 + hh * .34, Y(x) + .1 + hh * .64, -.02, .02, c_, skip=""); ringd(q, x, Y(x) + .1 + hh * .82, .05 + hh * .055, cr, cr); [D.beam(q.p(x, Y(x) + .1 + hh * .56, 0), q.p(x + s_ * (.1 + hh * .14), Y(x) + .1 + hh * .88, 0), .03, .03, c_) for s_ in (-1, 1)]
            for x, y in ((1.0, .92), (1.52, .8)): q.box(D, x - .1, x + .1, Y(x) + y - .07, Y(x) + y + .07, -.01, .01, wt, skip=""); [ringd(q, x + e, Y(x) + y, .032, c_, c_) for e, c_ in ((-.018, red), (.018, blue))]
            for x, y, r, c_ in ((.28, 1.04, .13, red), (.9, 1.08, .1, mint), (1.55, 1.04, .075, blue)): ringd(q, x, Y(x) + y, r, c_, cr)
        fence_(h, a, b, min(ya, yb) - .3, max(ya, yb) + 1.2)
    def post(p): x, z = p; y = h.gy(x, z); D.cbox((x, y + .58, z), (.1, 1.18, .1), ye); D.cbox((x, y + 1.19, z), (.15, .05, .15), ye); D.cbox((x, y + 1.23, z), (.09, .04, .09), ye)
    def run(z0, z1, seq, gaps=()):
        L = LineString([(ae(z) + 1.2 * 1.05, z + .3) for z in np.arange(z0, z1 + .01, .8 if z1 > z0 else -.8)]); n = int(round(L.length / 1.92)); P = [np.array(L.interpolate(L.length * i / n).coords[0]) for i in range(n + 1)]
        for i in range(n):
            if i in gaps: continue
            panel(P[i], P[i + 1], seq[i % 4])
        [post(p) for i, p in enumerate(P)]; return P
    a = run(436.6, 471.8, "ACAB", gaps=(8,)); b = run(421.4, 376.4, "CABA")
    # 남쪽 끝의 노랑·붉은 안내 기둥판(글씨는 비움)
    x, z = a[-1] + np.array([-.12, .55]); y = h.gy(x, z); q = Fr((x, z), np.array([RN[1], -RN[0]]), RN); q.box(D, -.34, .34, y, y + 1.25, -.1, .1, PL("#c8303c"), skip=""); q.box(D, -.28, .28, y + .08, y + 1.2, .1, .11, PL("#f0dc7a"), skip="b"); W.fences.append([round(float(x), 2), round(float(z), 2), .35, round(y - .3, 2), round(y + 1.3, 2)])

def poles(h):
    """전봇대·신호등·거울·이름판, 볼라드"""
    W, G, D = h.W, h.W.G, h.W.D; pk, cg = PL("#e07fae"), PL("#b4b1a8")
    def pole(x, z, t=10.5, r=.17, wrap=True, arm=True, y0=None, sgn=None):
        y = h.gy(x, z) if y0 is None else y0; cone_(G, x, z, y - .2, r, r * .68, t, cg, n=12); wrap and cone_(G, x, z, y + .28, r + .03, r + .02, 1.6, pk, n=12); wrap and [cone_(D, x, z, y + .02 + .09 * k, r + .032, r + .032, .09, PL("#e2b422" if k % 2 else "#24262a"), n=12) for k in range(3)]
        arm and [D.beam(V(x - .9 * c, y + e, z - .9 * s), V(x + .9 * c, y + e, z + .9 * s), .09, .09, PL("#8a8f92")) for e in (t - .9, t - 1.6) for c, s in ((.93, .36),)]; W.fences.append([round(x, 2), round(z, 2), r + .05, round(y - .3, 2), round(y + 2.5, 2)]); return y
    f = FR()
    for a, z in ((16.6, 1.62), (21.4, 1.62)): x, zz = f.uv(a, z); pole(float(x), float(zz))
    y = pole(1842.5, 419.7); n = np.array([-.75, .66]); q = Fr(np.array([1842.5, 419.7]) + n * .22, np.array([n[1], -n[0]]), n); q.box(D, -.42, .42, y + 2.15, y + 3.55, .0, .04, PL("#e9c51e"), skip=""); disc(D, q, 0, y + 3.02, .33, .045, PL("#c8252c"), 20); disc(D, q, 0, y + 3.02, .25, .05, PL("#2450a0"), 20); W.sign(q, 0, y + 3.02, .055, .44, .12, "주정차금지", ("#2450a0", "#ffffff"), bare=True); q.box(D, -.32, .32, y + 2.22, y + 2.62, .04, .05, PL("#f2f2ee"), skip="b"); W.sign(q, 0, y + 2.42, .055, .5, .2, "견인지역", ("#f2f2ee", "#22262a"), bare=True)
    y = pole(1849.0, 386.4); n = np.array([-.1, .995]); q = Fr(np.array([1849.0, 386.4]) + n * .2, np.array([n[1], -n[0]]), n); q.box(D, -.42, .42, y + 3.5, y + 4.35, .0, .03, PL("#2450a0"), skip=""); q.box(D, -.06, .06, y + 3.66, y + 4.0, .03, .036, PL("#f2f4f6"), skip="b"); D.tri(q.p(-.17, y + 3.98, .036), q.p(.17, y + 3.98, .036), q.p(0, y + 4.24, .036), PL("#f2f4f6")); W.sign(q, 0, y + 3.36, .03, .84, .2, "일방통행", ("#2450a0", "#ffffff")); y = pole(1849.1, 375.3, 11.5, .24, False); [cone_(D, 1849.1, 375.3, y + .5 + .16 * k, .25, .25, .16, PL("#e07a2a" if k % 2 else "#24262a"), n=14) for k in range(8)]
    pole(1825.6, 451.2, 9.5, .15); pole(1837.4, 411.3, 9.0, .14); pole(1845.5, 360.3, 9.5, .15)
    # 네거리: 주황 신호 기둥 둘, 볼록거울, 이름판
    og, yo = PL("#d9622a"), PL("#e6a02c"); x, z = 1824.9, 477.1; y = h.gy(x, z); cone_(G, x, z, y - .1, .16, .12, 7.0, og, n=12); cone_(G, x, z, y, .3, .16, .35, og, n=12); D.beam(V(x, y + 6.2, z), V(x - 3.6, y + 6.6, z - .4), .1, .1, og); D.cbox((x - .05, y + 2.9, z + .2), (.42, .62, .16), PL("#e6b422")); W.fences.append([x, z, .25, round(y - .3, 2), round(y + 2.5, 2)])
    x, z = 1824.45, 476.4; y = h.gy(x, z); cone_(D, x, z, y, .045, .045, 2.0, og, n=8); n = np.array([-.55, .83]); q = Fr((x, z), np.array([n[1], -n[0]]), n); disc(D, q, 0, y + 2.45, .47, .0, PL("#d9a02c"), 22); disc(D, q, 0, y + 2.45, .43, .03, PL("#7f98a8"), 22); disc(D, Fr((x, z), -q.t, -q.n), 0, y + 2.45, .47, .02, PL("#d9a02c"), 22)
    x, z = 1824.55, 473.8; y = h.gy(x, z); cone_(G, x, z, y - .1, .11, .08, 5.6, PL("#8d9296"), n=10); cone_(G, x, z, y + .02, .13, .125, 1.7, pk, n=10); n = np.array([.36, .93]); q = Fr((x, z), np.array([n[1], -n[0]]), n); D.beam(q.p(0, y + 4.9, 0), q.p(-1.9, y + 4.9, 0), .06, .06, PL("#8d9296")); [W.sign(k_, u, y + 4.4, .02, 1.6, .72, "창영초등학교", ("#eef2f4", "#2450a0")) for k_, u in ((q, -1.0), (Fr((x, z), -q.t, -q.n), 1.0))]; W.fences.append([x, z, .18, round(y - .3, 2), round(y + 2.5, 2)])
    x, z = 1813.6, 473.4; y = h.gy(x, z); cone_(G, x, z, y - .1, .15, .11, 6.6, yo, n=12); D.beam(V(x, y + 5.3, z), V(x + 1.4, y + 5.4, z + 4.4), .11, .11, yo); [D.cbox((x + 1.4 * k, y + 5.42, z + 4.4 * k), (.3, .32, .95), yo) for k in (.45, .92)]; n = np.array([.93, -.36]); q = Fr((x + .2, z), np.array([n[1], -n[0]]), n); [W.sign(k_, u, y + 4.6, .02, 1.25, .4, "우각로", ("#2a62b0", "#ffffff")) for k_, u in ((q, .8), (Fr((x + .2, z), -q.t, -q.n), -.8))]; W.fences.append([x, z, .22, round(y - .3, 2), round(y + 2.5, 2)])
    lampwood(h, 1809.8, 471.6, np.array([.42, .9])) if 0 else None
    for x, z in ((1808.0, 471.6), (1805.0, 470.4), (1815.4, 473.7), (1825.3, 478.1), (1826.9, 478.9), (1828.5, 479.7)): h.bollard(x, z, col="#3a3d40", h=.85, r=.08, band="#c9ccca")
    import baedari_s2 as S2; S2.rail2(h, (1829.6, 480.45), (1839.45, 484.75))
    # 소화전과 노랑·흰 줄 보호대, 붉은 경계석, 나무등 기둥
    h.paint(LineString([(1804.4, 471.3), (1806.5, 472.12), (1811.0, 473.68), (1813.5, 474.55), (1815.2, 474.62)]), "#b8262c", .3, lift=.03, trim=False); import baedari_s2 as S2; S2.lantern(h, 1811.7, 472.6, (.93, .37))
    for a, b in (((1809.7, 472.1), (1810.0, 471.4)), ((1811.0, 472.5), (1811.25, 471.8))): h.hoop(a, b, h=.75, col="#e6b422", w=.09)
    x, z = 1810.5, 471.95; y = h.gy(x, z); cone_(D, x, z, y, .12, .11, .62, PL("#c0262c"), n=10); cone_(D, x, z, y + .62, .13, .05, .12, PL("#c0262c"), n=10); D.beam(V(x - .2, y + .42, z), V(x + .2, y + .42, z), .11, .11, PL("#c0262c")); D.beam(V(1809.7, y + .5, 472.05), V(1811.0, y + .5, 472.45), .06, .06, PL("#eeeeea"))
    # 정지 표지(일시정지 줄 옆), 안내판, 느티나무, 걸상, 세워 둔 차
    x, z = ae(394.0) + 1.5, 393.6; y = h.gy(x, z); cone_(D, x, z, y, .035, .035, 2.4, PL("#a9adae"), n=8); n = np.array([-.1, .995]); q = Fr((x, z), np.array([n[1], -n[0]]), n); disc(D, q, 0, y + 2.45, .38, .02, PL("#f2f2ee"), 8); disc(D, q, 0, y + 2.45, .35, .026, PL("#c8252c"), 8); W.sign(q, 0, y + 2.52, .03, .42, .2, "정지", ("#c8252c", "#ffffff"), bare=True); W.sign(q, 0, y + 2.32, .03, .42, .13, "STOP", ("#c8252c", "#ffffff"), bare=True); disc(D, Fr((x, z), -q.t, -q.n), 0, y + 2.45, .38, .0, PL("#b9bdbe"), 8)
    h.tree(1836.8, 395.6, 7.6, "zelkova"); W.fences.append([1836.8, 395.6, .4, 5.8, 9.0]); n = np.array([.96, -.28]); q = Fr((1838.0, 392.9), np.array([n[1], -n[0]]), n); y = h.gy(1838.0, 392.9); q.box(G, -.95, .95, y, y + 1.75, -.14, .14, PL("#33353a"), skip=""); q.box(D, -1.02, -.92, y, y + 1.82, -.16, .16, PL("#b0282e"), skip=""); q.box(D, -1.02, .95, y + 1.72, y + 1.82, -.16, .16, PL("#b0282e"), skip=""); [q.box(D, a, a + .48, y + .55, y + 1.3, .14, .15, PL(c), skip="b") for a, c in ((-.78, "#e6e3d8"), (-.2, "#dfe6ea"), (.38, "#e6e3d8"))]; W.sign(q, .35, y + 1.52, .155, 1.0, .16, "INFORMATION", ("#33353a", "#f0f0ec"), bare=True); fence_(h, np.array(q.uv(-1, 0)), np.array(q.uv(1, 0)), y - .3, y + 1.9)
    for x, z, a in ((1838.6, 396.6, .3), (1836.0, 398.0, .3), (1835.4, 393.6, .3)): t = np.array([math.cos(a), math.sin(a)]); n = np.array([-t[1], t[0]]); q = Fr((x, z), np.array([n[1], -n[0]]), n); y = h.gy(x, z); q.box(D, -.8, .8, y + .36, y + .43, -.22, .22, M("#a8765a", "hwood"), skip=""); [q.box(D, u - .12, u + .12, y - .05, y + .36, -.18, .18, PL("#5f6366"), skip="") for u in (-.55, .55)]; W.fences.append([*(round(float(v), 2) for v in (*q.uv(-.8, 0), *q.uv(.8, 0))), round(y - .3, 2), round(y + .5, 2)])
    h.car(1840.9, 397.2, 1.42, "sedan", "#20242c"); h.car(1840.6, 391.4, 1.62, "sedan", "#4a4c52")
