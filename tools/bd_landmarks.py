"""동인천역·배다리·창영초 걸어 보기 장면의 땅 높이와 랜드마크 건물 (AI 생성 아님, 2026-12-27)

모양·색·간판은 거리 사진(2025-07 ~ 2026-08)을 눈으로 보고 적은 기록을 따랐어요. 사진 자체는 들어 있지 않아요.
자리와 윤곽은 국토교통부 건물 자료, 길과 철길은 OpenStreetMap(ODbL), 땅 높이는 Copernicus GLO-30 위에
사진에서 읽은 높이 차이(축대·언덕길·다리 밑 통과 높이)를 얹었습니다. 좌표 = 지도 좌표(x 동쪽 m, z 남쪽 m).
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from shapely import affinity
from glbkit import Mesh
import bd_rooms as RM
import dongin_station as DS
from townkit import V, M, Fr, PL, ST, ring_cw, out_n, shade, tint, bush_mark
HERE = os.path.dirname(os.path.abspath(__file__))
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def polys(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [p for q in getattr(g, "geoms", []) for p in polys(q)]

OUT = [(1104, -150), (1200, -186), (1262, -214), (1345, -178), (1420, -90), (1620, 150), (1800, 190), (1990, 250), (2010, 420), (1990, 520), (1890, 590), (1760, 560), (1560, 420), (1380, 330), (1180, 130), (1104, 60)]
WALK = [(1122, -130), (1205, -162), (1262, -196), (1336, -160), (1405, -78), (1608, 168), (1795, 212), (1968, 268), (1985, 420), (1965, 500), (1885, 566), (1770, 538), (1570, 400), (1392, 312), (1196, 116), (1122, 48)]

# ── 철길: 네 선로의 자리(OSM)와 레일 바닥 높이 ─────────────────────────────────────────
TR = dict(
    A=[(1112, -187), (1148, -146), (1212, -73), (1253, -25), (1264, -13), (1399, 138), (1483, 234), (1522, 278), (1571, 334), (1622, 392), (1647, 417), (1696, 462), (1724, 484), (1773, 517), (1900, 596)],
    B=[(1120, -186), (1162, -140), (1217, -77), (1262, -32), (1273, -20), (1367, 85), (1406, 132), (1444, 179), (1487, 231), (1523, 272), (1575, 332), (1626, 389), (1651, 414), (1697, 458), (1726, 480), (1776, 513), (1893, 586)],
    C=[(1123, -189), (1165, -143), (1221, -80), (1264, -35), (1369, 83), (1391, 109), (1424, 148), (1490, 228), (1527, 270), (1580, 330), (1629, 387), (1654, 412), (1698, 453), (1728, 476), (1778, 510), (1895, 582)],
    D=[(1139, -181), (1145, -174), (1227, -85), (1271, -42), (1377, 75), (1399, 102), (1447, 166), (1494, 225), (1533, 270), (1583, 329), (1633, 384), (1658, 409), (1699, 448), (1729, 472), (1781, 506), (1898, 578)])
TL = {k: LineString(v) for k, v in TR.items()}
MID = LineString([(1140, -170), (1219, -80), (1266, -28), (1372, 91), (1420, 148), (1489, 230), (1526, 272), (1577, 332), (1627, 388), (1652, 413), (1698, 456), (1727, 478), (1777, 512), (1897, 584)])
def deck_y(x, z):
    """레일 바닥(자갈 윗면) 높이: 역 5.4 → 배다리 다리 7.1 → 창영동 8.6"""
    s = MID.project(Point(x, z)); return float(np.interp(s, [0, 170, 330, 560, 700, 900, 1020], [5.2, 5.5, 6.0, 7.05, 7.2, 8.3, 8.9]))
CORR = unary_union([l.buffer(3.7, cap_style=2, join_style=1) for l in TL.values()]).buffer(4.2).buffer(-4.2)
# 배다리 사거리 다리: 길(찻길 방향)과 나란한 두 끝벽 사이
RD = np.array([.963, -.269]); NW_, PI_, SE_ = np.array([1530., 293.]), np.array([1549., 314.]), np.array([1565., 332.])
def side_of(p, q): return (p[0] - q[0]) * .269 + (p[1] - q[1]) * .963          # 끝벽 선에서 남동쪽으로 얼마나
BR = Polygon([tuple(NW_ - RD * 60), tuple(NW_ + RD * 60), tuple(SE_ + RD * 60), tuple(SE_ - RD * 60)])

# ── 땅 높이 고침: 거리 사진에서 읽은 자리(지도 x, z, 높이) ────────────────────────────────
CTL = [(1190, 20, .75), (1180, -20, .55), (1200, -40, .5), (1168, 30, .8), (1240, 45, .9), (1245, 102, 1.2), (1300, 145, 1.6), (1294, -95, .1), (1330, -60, .1), (1260, -110, .1), (1291, -45, .2), (1355, 30, .5), (1420, 80, .8), (1470, 165, 1.0), (1512, 183, 1.1), (1559, 250, 1.3), (1567, 293, 1.45), (1524, 305, 1.55), (1483, 269, 1.7),
       (1400, 215, 1.9), (1350, 195, 1.8), (1600, 320, 1.6), (1640, 327, 1.7), (1690, 317, 1.75), (1757, 296, 1.9), (1814, 279, 2.6), (1588, 377, 1.7), (1626, 419, 1.9), (1680, 471, 2.2), (1641, 258, 1.5), (1676, 242, 1.6), (1722, 438, 1.9), (1654, 370, 1.7), (1760, 455, 1.7),
       (1803, 474, 1.5), (1824, 477, 1.7), (1831, 452, 3.0), (1838, 431, 4.4), (1842, 412, 5.5), (1847, 383, 6.6), (1849, 366, 6.4), (1846, 345, 5.6), (1832, 331, 4.7), (1822, 305, 3.6), (1870, 500, 3.2), (1916, 517, 4.6), (1940, 545, 5.2), (1873, 550, 3.6), (1927, 335, 5.7), (1933, 308, 5.7), (1960, 300, 6.2), (1990, 293, 7.1), (1880, 318, 5.0)]
class Heights:
    """위성 높이를 부드럽게 다듬고, 고침 자리의 차이를 가까운 곳부터 스며들게 더해요"""
    def __init__(s, HB):
        from scipy.ndimage import gaussian_filter as gf
        s.HB = HB; s.g = gf(HB.gnd, .9); P = np.array(CTL, float); s.P = P[:, :2]; d = P[:, 2] - HB.val(s.g, P[:, 0], P[:, 1])
        r = np.linalg.norm(s.P[:, None] - s.P[None], axis=-1); s.k = 46.0; s.w = np.linalg.solve(np.exp(-r / s.k) + np.eye(len(P)) * .02, d)
    def __call__(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); h = s.HB.val(s.g, x, z); r = np.sqrt((x[..., None] - s.P[:, 0]) ** 2 + (z[..., None] - s.P[:, 1]) ** 2); return h + (np.exp(-r / s.k) * s.w).sum(-1)

# ── 창영초: 옛 교사 모형(make_changyeong_school.py)을 실제 자리에 ─────────────────────────────
SO = np.array([1894.237, 406.187]); PLAY = 5.35                                # 원점(지도), 운동장 높이
SU, SN = np.array([.9009, .4340]), np.array([-.4340, .9009]); S0_ = SO + np.array([.45, .375])
sg = lambda s, t: tuple(float(v) for v in S0_ + SU * s + SN * t)                # 학교 좌표(s 동남동, t 남남서) → 지도

MKT = [(1303.5, -30.5), (1331, -3), (1370.6, 42.3), (1390.8, 65.0), (1411, 87.7), (1429.7, 111.5), (1448.1, 135.7), (1483.6, 184.9), (1501.4, 209.5), (1520.0, 233.0), (1541.0, 259.5)]      # 중앙시장 중앙로(벽돌 바닥 길)
MKB = LineString(MKT).buffer(2.6, cap_style=2)
class Site:
    def __init__(s, HB, D):
        s.HB, s.D, s.OUT, s.WALK = HB, D, OUT, WALK; P2 = lambda q: [tuple(p) for p in q]; s.H = Heights(HB)
        near = prep(Polygon(OUT).buffer(60)); s.roads = []
        for k, r in D["roads"]:
            if len(r) < 2: continue
            t = {}; L = LineString(r)
            if k == "secondary" and near.intersects(L) and L.intersects(sbox(1160, 20, 1535, 312)) and max(p[0] for p in r) <= 1526: t = {"oneway": "yes", "lanes": "3"}      # 참외전로: 가운데 난간을 두고 한쪽 세 줄씩
            if k in ("service", "residential", "pedestrian", "footway") and L.intersects(MKB):                      # 중앙시장 중앙로는 찻길이 아니라 벽돌 바닥 길
                for g_ in getattr(L.difference(MKB), "geoms", [L.difference(MKB)]):
                    if g_.length > 6: s.roads.append((k, P2(g_.coords), t))
                continue
            s.roads.append((k, P2(r), t))
        s.areas = [(k, P2(a)) for k, a in D["areas"] if len(a) > 3 and k not in ("railway",)]; s.buildings = [(k, n, h, l, P2(r)) for k, n, h, l, r in D["buildings"]]
        # 학교 앞마당(옛 교사·축대·운동장)은 여기서 땅까지 직접 만들어요
        s.yard = Polygon([sg(-50.5, -7.25), sg(48.5, -7.25), sg(48.5, 25.5), (1919, 462), (1919, 490), (1907, 497), (1889, 499), (1864, 494), (1836, 482), (1831, 474), (1836, 452), (1842.5, 431), (1845.5, 416), (1847.5, 400), (1850.6, 384)]).buffer(0)
        s.keep = [s.yard]; s.edge = []; s.trees = []; s.mesh = None
        R = json.load(open(os.path.join(HERE, "data", "real_harbor.json"), encoding="utf-8"))["b"]; s.R = R; s.poly = lambda i: Polygon(R[i][7]).buffer(0)
        s.head = Polygon([(1191.9, -25.5), (1222.1, -53.4), (1233.5, -41.5), (1206.6, -9.8)])
        own = [10369, 13531, 13524, 13668, 13519, 4709, 4708, 4707, 4713, 4712, 4711, 4350, 4352, 4789] + [i for i, b in enumerate(R) if CORR.buffer(-1.5).intersects(Polygon(b[7]).buffer(0)) and Polygon(b[7]).buffer(0).intersection(CORR).area > .35 * Polygon(b[7]).buffer(0).area]
        s.nobuild = unary_union([s.poly(i).buffer(-.6) for i in own] + [s.head.buffer(-.5), Polygon([(1301, 62), (1317, 47.5), (1331.5, 63.5), (1315.5, 78)]), CORR.difference(BR).buffer(-2.2)]); s.solid = unary_union([s.poly(i) for i in own if i not in (4350, 13531)] + [s.head, Polygon([(1300, 62), (1317, 46.5), (1332.5, 63.5), (1315.5, 79)]), Polygon([(1586, 297), (1597, 293), (1599, 298), (1588, 302)]), CORR.difference(BR)]); s.solid = s.solid.difference(unary_union(RM.ROOMS + DS.ROOMS)); s.nobuild = unary_union([s.nobuild] + [q.buffer(.4) for q in RM.ROOMS])
        # 바닥 구역: 북광장·역 앞마당·학교 앞 보도·공사터·빈터·주차장(하늘 사진에서 읽은 자리)
        s.cz = dict(pgr=("#5f9a82", "asph2"), por=("#c9a45e", "asph2"), prd=("#b06a56", "asph2"), fcrt=("#838486", "asph2"), gplz=("#b9bab8", "slab"), isl=("#7f9a4c", "turf"), mpl=("#a4a094", "bpave"), npl=("#b4765c", "bpave"), gpl=("#b3aba0", "slab"), spl=("#c9b19c", "slab"), swalk=("#bab5a9", "slab"), nyard=("#a3a097", "asph2"), site=("#b79a72", "stucco"), vlot=("#8f8f5c", "turf"), embl=("#d3c9b2", "slab"), hedge=("#6f8a45", "turf"))
        s.emb = [Polygon([(1258.4, -157.3), (1277.9, -173.9), (1297.4, -158.8), (1277.9, -141.4)]), Polygon([(1230.2, -134.5), (1249.4, -150.6), (1269.0, -133.0), (1249.6, -116.6)])]; hd = Polygon([(1216.4, -113.8), (1220.0, -117.5), (1291.5, -51.0), (1287.0, -47.5)]).difference(CORR.buffer(.4)).difference(DS.quad4(DS.FS, 6.4, 16.6, -92, -74)).buffer(0)
        z = [("mpl", LineString(MKT).buffer(3.3, cap_style=2)), ("isl", Point(1181.2, 8.2).buffer(4.2)), ("gplz", Polygon([(1210.4, 47.0), (1213.0, 44.4), (1228, 42.5), (1246.5, 50.4), (1240.0, 57.0), (1228, 69.4), (1217, 66), (1212, 55)])), ("gplz", Polygon([(1192, 42), (1200, 50), (1204, 57), (1203, 61), (1194, 54), (1189, 46)])),
             ("fcrt", Polygon([(1168, 3), (1176, -3), (1186, 6), (1196, 13), (1207, 20), (1222, 28.5), (1243, 35), (1262, 40.5), (1268, 47), (1247, 51), (1240, 58), (1228, 70), (1216, 68), (1204, 66), (1186, 48), (1172, 28), (1164, 14)]))] + [("hedge", hd)] + [("embl", q) for q in s.emb] + [("npl", Polygon([(1217.9, -143.8), (1268.9, -206.8), (1326.0, -142.0), (1352.0, -112.0), (1362.0, -98.0), (1330.0, -68.0), (1291.0, -52.0), (1250.9, -107.8)]).buffer(1.5)), ("gpl", Polygon([(1196.0, -141.0), (1217.9, -143.8), (1251.5, -108.0), (1292.0, -52.0), (1284.0, -44.0), (1240.0, -90.0)]).buffer(1.0)),
             ("spl", Polygon([(1160, -44), (1176, -50), (1194, -30), (1212, -8), (1216, 6), (1230, 24), (1243, 30), (1258, 32), (1262, 44), (1236, 48), (1206, 40), (1172, 8)])), ("parking", Polygon([(1320, 101), (1344, 87), (1391, 140), (1367, 158)])), ("vlot", Polygon([(1392, 138), (1398, 130), (1459, 212), (1440, 222), (1420, 190)]).difference(CORR.buffer(.5))),
             ("site", Polygon([(1777.6, 299.5), (1806, 293), (1804.6, 324.5), (1753.6, 435.5), (1735.6, 446.5), (1711, 426.5), (1750.6, 339.5)])), ("parking", Polygon([(1507.5, 131), (1521, 124), (1579, 186), (1564, 196), (1541, 188)])),
             ("swalk", Polygon([(1845.4, 420.0), (1840.6, 432.0), (1835.6, 452.0), (1828.8, 476.0), (1822.0, 480.0), (1828.0, 452.0), (1838.0, 420.0), (1843.0, 396.0), (1847.0, 366.0), (1853.0, 352.0), (1866.0, 331.0), (1870.0, 334.0), (1849.0, 368.0), (1851.0, 384.0), (1847.0, 402.0)]).buffer(0)), ("swalk", Polygon([(1826.0, 480.0), (1830.0, 474.0), (1836.0, 482.0), (1864.0, 494.5), (1889.0, 499.5), (1907.0, 497.5), (1919.0, 490.0), (1922.0, 500.0), (1908.0, 503.5), (1889.0, 505.0), (1862.0, 500.5), (1832.0, 488.0)])),
             ("nyard", Polygon([(1851, 384), (1849.5, 367), (1866, 333), (1892, 336.5), (1925, 350), (1976, 382), (1962, 402), (1946, 412), (1941.5, 421.3), (1896.8, 399.5), (1851.8, 378)]))]
        # 창영초 정문 앞 색칠한 어린이보호구역 길(초록·주황·붉은 칠)
        pt_ = [("pgr", Polygon([(1836.4, 424.6), (1843.2, 423.6), (1841.6, 433.0), (1834.0, 431.6)])), ("por", Polygon([(1831.6, 423.4), (1836.4, 424.6), (1834.0, 431.6), (1829.6, 430.2)])), ("prd", Polygon([(1829.6, 430.2), (1834.0, 431.6), (1837.4, 432.3), (1834.6, 440.0), (1826.6, 437.4)])), ("prd", Polygon([(1833.6, 415.0), (1838.4, 416.2), (1836.4, 424.6), (1831.6, 423.4)]))]; pu_ = unary_union([g_ for _, g_ in pt_]).buffer(.01)
        z = pt_ + [(k, g_.difference(pu_) if k == "swalk" else g_) for k, g_ in z]
        s.areas = [(k, list(q.exterior.coords)) for k, g_ in z for q in polys(g_)] + s.areas; s.kindmap = {k: k for k in s.cz}; s.clear = unary_union(RM.ROOMS + DS.ROOMS + [g_ for k, g_ in z if k not in ("parking", "vlot", "nyard")] + [LineString([(1592, 314), (1606, 317), (1619, 320), (1643, 322.5), (1653, 323), (1664, 320)]).buffer(3.2)]).buffer(.5)
        s.sidecut = Polygon([(1166, 2), (1176, -3), (1196, 13), (1222, 28.5), (1262, 40.5), (1268, 47), (1247, 51), (1240, 58), (1229, 71), (1204, 72), (1184, 56), (1160, 20)]); s.nopole = unary_union([CORR.buffer(1), s.yard.buffer(3), s.head.buffer(6), s.clear])
    def base(s, x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); h = s.H(x, z); return h

# ── 짓기 도우미 ─────────────────────────────────────────────────────────────────
class Kit:
    """W(동네)의 벽 모음·큰 물건·잔손질·간판에 바로 그려 넣어요. 틀 f 는 x = 바깥에서 볼 때 오른쪽, z = 바깥"""
    def __init__(k, W, hf): k.W, k.hf, k.F, k.G, k.D, k.sd = W, hf, W.F, W.G, W.D, 400
    def fr(k, a, b): a, b = np.array(a, float), np.array(b, float); n, t = out_n(a, b); return Fr(a, t, n), float(np.linalg.norm(b - a))      # a 왼쪽 → b 오른쪽
    def wall(k, f, x0, x1, y0, y1, col, st="plain", z=0.0, cw=3.0, ch=3.0, n=None, sash="silver", kind=None, v0=0.0, opt=1):
        k.sd += 7; from townkit import SASH; sa = SASH[sash] + (0 if kind is None else 8 * (kind + 1)); k.F.quad(f.uv(x0, z), f.uv(x1, z), y0, y1, col, st, cw=cw, ch=ch, n=n, sash=sa, v0=v0, seed=k.sd, opt=opt if st != "shop" else (n or 1))
    def joints(k, f, x0, x1, y0, y1, dx, dy, col, w=.035, z=.02, off=0.):
        """판벽 줄눈: 실제 판 크기대로 긋는 가는 줄"""
        c = PL(col); w = max(w, .045); z = z + .03; [f.quad(k.D, [(x0, y - w / 2, z), (x1, y - w / 2, z), (x1, y + w / 2, z), (x0, y + w / 2, z)], c) for y in np.arange(y0 + dy, y1 - .1, dy)]; [f.quad(k.D, [(x - w / 2, y0, z), (x + w / 2, y0, z), (x + w / 2, y1, z), (x - w / 2, y1, z)], c) for x in np.arange(x0 + dx + off, x1 - .1, dx)]
    def win(k, f, x0, x1, y0, y1, n=2, frame="#3a3c3e", glass="#7fa2a6", dep=.16, sill=None, mid=None, curtain=None, bar=.05):
        """들어간 창: 유리 + 틀 + 세로살(+ 가로살 mid)"""
        g = M(glass, "plain"); c = PL(frame); m = k.G; D = k.D
        k.F.quad(f.uv(x0, .015), f.uv(x1, .015), y0, y1, g, "wide", n=n, ch=y1 - y0, seed=k.sd, sash="black"); k.sd += 3
        for a, b, p, q in ((x0 - .03, x1 + .03, y0 - .03, y0 + bar), (x0 - .03, x1 + .03, y1 - bar, y1 + .03), (x0 - .03, x0 + bar, y0, y1), (x1 - bar, x1 + .03, y0, y1)): f.box(D, a, b, p, q, .0, .06, c, skip="b")
        for i in range(1, n): x = x0 + (x1 - x0) * i / n; f.box(D, x - bar / 2, x + bar / 2, y0, y1, .0, .055, c, skip="b")
        if mid is not None: f.box(D, x0, x1, y0 + (y1 - y0) * mid - .025, y0 + (y1 - y0) * mid + .025, .0, .055, c, skip="b")
        if sill: f.box(m, x0 - .08, x1 + .08, y0 - .12, y0 - .02, .0, .10, sill, skip="b")
    def board(k, f, x0, x1, y0, y1, txt, bg, fg, z=.0, dep=.14, edge=None, sub=None, vertical=False, w=None, h=None, dx=0., dy=0.):
        """간판판 + 글자"""
        f.box(k.G, x0, x1, y0, y1, z, z + dep, PL(edge or bg), skip="b")
        if txt: k.W.sign(f, (x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, z + dep + .012, w or (x1 - x0) * .985, h or (y1 - y0) * .96, txt, (bg, fg), sub=sub, vertical=vertical)
    def letters(k, f, x, y, z, w, h, txt, bg, fg): k.W.sign(f, x, y, z, w, h, txt, (bg, fg))
    def slab(k, poly, y0, y1, col, top=None, m=None, bottom=False):
        """기둥꼴(다각형 바닥)"""
        m = m or k.G
        for p in polys(poly):
            r = ring_cw(p); n = len(r)
            for i in range(n):
                a, b = r[i], r[(i + 1) % n]; m.quad(V(a[0], y0, a[1]), V(b[0], y0, b[1]), V(b[0], y1, b[1]), V(a[0], y1, a[1]), col)
            k.flat(p, y1, top if top is not None else col, m); bottom and k.flat(p, y0, col, m, down=True)
    def flat(k, poly, y, col, m=None, down=False, hf=None):
        import shapely; m = m or k.G
        for p in polys(poly):
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                q = list(t.exterior.coords)[:3]; up = (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) - (q[1][0] - q[0][0]) * (q[2][1] - q[0][1])
                if (up < 0) != down: q = [q[0], q[2], q[1]]
                m.tri(*[V(a, y if hf is None else hf(a, b), b) for a, b in q], col)
    def cyl(k, x, z, r0, r1, y0, y1, col, n=10, m=None):
        m = m or k.G; A = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
        for (a, b), (c, d) in zip(A, A[1:]): m.quad(V(x + a * r0, y0, z + b * r0), V(x + c * r0, y0, z + d * r0), V(x + c * r1, y1, z + d * r1), V(x + a * r1, y1, z + b * r1), col); m.tri(V(x, y1, z), V(x + a * r1, y1, z + b * r1), V(x + c * r1, y1, z + d * r1), col)
    def beam(k, a, b, w, h, col, m=None): (m or k.D).beam(np.array(a, float), np.array(b, float), w, h, col)
    def low(k, f, x0, x1, z=.0): return min(k.hf(*f.uv(x0 + (x1 - x0) * i / 4, z)) for i in range(5))
    def high(k, f, x0, x1, z=.3): return max(k.hf(*f.uv(x0 + (x1 - x0) * i / 4, z)) for i in range(5))
    def door(k, x, z): k.W.doorat((x, z))

# ── 1. 철길과 배다리 철교 ─────────────────────────────────────────────────────────
def railway(k):
    W, hf, G, D = k.W, k.hf, k.G, k.D; conc, conc2, cream = M("#b9b2a2", "stucco"), M("#9a958b", "stucco"), M("#cfc4aa", "panel"); clip = Polygon(OUT).buffer(-1.0)
    white, band, clear, rust, grey = M("#e4e4de", "rib"), PL("#e0a63c"), M("#a9bcc4", "rib"), PL("#b4683a"), PL("#8e9498")
    body = CORR.intersection(clip).difference(BR); rng = np.random.default_rng(7)
    def runs(ring_poly):
        """길쭉한 덩이의 긴 두 옆선만 돌려줘요: [(점들, 옆 이름)]"""
        out = []
        for p in polys(ring_poly):
            r = ring_cw(p); n = len(r); cur = []
            for i in range(n):
                a, b = r[i], r[(i + 1) % n]; m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = MID.interpolate(MID.project(Point(m_))); q = MID.interpolate(MID.project(Point(m_)) + 1.0); t = np.array([q.x - d.x, q.y - d.y]); e = np.array(b) - np.array(a); L = np.linalg.norm(e)
                along_ = L > .05 and abs(float(e @ t)) / L > .72 and MID.distance(Point(m_)) > 4
                if along_: cur = cur + [tuple(b)] if cur and np.hypot(*(np.array(cur[-1]) - a)) < .01 else (out.append(cur) if len(cur) > 1 else None, [tuple(a), tuple(b)])[1]
            if len(cur) > 1: out.append(cur)
        return [c for c in out if LineString(c).length > 6]
    def split(c, step): L = LineString(c); n = max(1, int(round(L.length / step))); return [(L.interpolate(L.length * i / n).coords[0], L.interpolate(L.length * (i + 1) / n).coords[0]) for i in range(n)]
    # 자갈과 레일
    for q in polys(CORR.intersection(clip)):
        for c in polys(q.intersection(sbox(1100, -200, 2100, 700))): k.flat(c.simplify(.25).buffer(-.25), 0, M("#8b857a", "heap"), hf=lambda a, b: deck_y(a, b) - .12)
    for nm, l in TL.items():
        for off in (-.7175, .7175):
            q = l.intersection(clip).parallel_offset(abs(off), "left" if off > 0 else "right")
            for ln in ([q] if q.geom_type == "LineString" else list(getattr(q, "geoms", []))):
                pts = [ln.interpolate(s_) for s_ in np.linspace(0, ln.length, max(2, int(ln.length / 22)))]
                for a, b in zip(pts, pts[1:]): k.beam((a.x, deck_y(a.x, a.y) + .02, a.y), (b.x, deck_y(b.x, b.y) + .02, b.y), .07, .15, PL("#6d5a4c"))
    # 흙둑·축대 옆벽과 방음벽
    for c in runs(body):
        for a, b in split(c, 4.0):
            f, L = k.fr(a, b); x_, z_ = f.uv(L / 2, 0); ya, yb = deck_y(*a), deck_y(*b); y1 = (ya + yb) / 2; g0 = min(hf(*f.uv(0, .4)), hf(*f.uv(L, .4)), hf(*f.uv(L / 2, .4))) - .5; se = side_of((x_, z_), SE_) > 0; north = f.n[0] > 0
            sta = x_ < 1330; q_ = np.array([x_, z_]) - DS.A_; hx_, hz_ = float(q_ @ DS.FS.t), float(q_ @ DS.FS.n)
            if -84 < hz_ < -36 and (DS.HX0 - .8 < hx_ < DS.HX1 + .8 if hz_ > -60 else DS.LX0 - .3 < hx_ < DS.LX1 + .3): g0 = 3.62      # 동인천역 맞이방이 둑 속에 있어요
            if se or x_ > 1484 and not north:                                   # 다리 남동쪽과 참외전로 북쪽: 네모 칸이 파인 크림빛 콘크리트 벽
                f.box(G, 0, L, g0, y1 + .05, -.5, -.18, shade(cream, .10), skip="bd"); f.box(G, 0, .55, g0, y1 - .5, -.2, .0, cream, skip="bd"); f.box(G, 0, L, y1 - .75, y1 + .10, -.2, .04, cream, skip="b"); f.box(G, 0, L, g0, g0 + 1.15, -.2, .0, cream, skip="bd")
            elif sta and north: f.box(G, 0, L, g0, y1 + .05, -.5, .0, conc, skip="bd"); f.box(G, 0, L, y1 - .22, y1 + .10, -.1, .12, conc2, skip="b")
            else: f.box(G, 0, L, g0, y1 + .05, -.5, .0, M("#d0c6b0", "ashlar") if not sta else conc, skip="bd"); f.box(G, 0, L, y1 - .2, y1 + .10, -.1, .10, conc2, skip="b")
            pl = 1258 < x_ < 1400 and z_ < 104                                    # 승강장 옆은 낮은 난간, 그 밖은 방음벽
            hb = 1.5 if pl else 2.6; f.box(D, -.07, .07, y1, y1 + hb + .1, -.08, .06, grey, skip="d")
            if pl: [f.box(D, 0, L, y1 + h_, y1 + h_ + .06, -.03, .03, grey) for h_ in (.5, 1.0, 1.45)]
            else: f.box(G, 0, L, y1 + .1, y1 + hb, -.05, .03, clear if (se or x_ > 1480) else M("#a3a9a8", "rib"), skip="d"); f.box(D, 0, L, y1 + hb, y1 + hb + .12, -.08, .06, rust if x_ > 1470 else grey, skip="d")
            if sta and north and rng.random() < .75 and g0 < 3: ivy(k, f, .2, L - .2, g0 + .5, y1 - .3, rng)
    # 다리 덱: 밑판·옆면(흰 골판에 물결 무늬)·방음벽
    dk = CORR.intersection(BR); cen = dk.centroid; yd = deck_y(cen.x, cen.y); soff = yd - 1.25
    k.slab(dk.buffer(-.02), yd - .62, yd - .15, M("#4d4740", "stucco"), bottom=True)
    for o_, cc in ((-5.6, "#cdb98e"), (-3.0, "#8d8069"), (-1.0, "#8d8069"), (1.0, "#8d8069"), (3.0, "#8d8069"), (5.6, "#cdb98e")):
        l_ = MID.parallel_offset(abs(o_), "left" if o_ > 0 else "right").intersection(dk)
        for q_ in ([l_] if l_.geom_type == "LineString" else list(getattr(l_, "geoms", []))):
            if q_.length < 6: continue
            a_, b_ = q_.coords[0], q_.coords[-1]; g_, L_ = k.fr(a_, b_); g_.box(G, 0, L_, soff, yd - .6, -.16, .16, M(cc, "stucco"), skip=""); g_.box(G, 0, L_, soff - .06, soff, -.28, .28, M(cc, "stucco"), skip=""); abs(o_) > 5 and [g_.box(D, 0, L_, soff + .1, soff + .3, *sorted((s_ * .16, s_ * .17)), PL("#27355e"), skip="") for s_ in (-1, 1)]; [g_.box(D, u - .03, u + .03, soff, yd - .6, -.26, .26, M(cc, "stucco"), skip="b") for u in np.arange(1.5, L_, 3.0)]
    for j in np.linspace(.12, .88, 7):                                          # 밑의 거더
        l = LineString([tuple(np.array(TL["A"].interpolate(TL["A"].project(Point(*(NW_ + RD * 11)) )).coords[0])), (0, 0)]) if False else None
    for c in runs(dk):
        LL = LineString(c); s0 = 0.0
        for a, b in split(c, 3.0):
            f, L = k.fr(a, b); f.box(G, 0, L, soff - .35, yd + .95, .0, .16, white, skip="b"); f.box(G, 0, L, soff - .42, soff - .33, .0, .2, conc2, skip="b"); f.box(D, -.06, .06, yd + .95, yd + 3.65, .0, .12, grey, skip="d"); f.box(G, 0, L, yd + .95, yd + 3.5, .02, .09, clear, skip="d"); f.box(D, 0, L, yd + 3.5, yd + 3.64, -.02, .14, rust, skip="d")
            for j in range(4):
                u0, u1 = L * j / 4, L * (j + 1) / 4; w = lambda u, ph: math.sin((s0 + u) * .30 + ph) * .55
                for ph, th, cc, yy in ((0., .26, band, yd + .1), (1.9, .10, PL("#eed28a"), yd - .25)): f.quad(D, [(u0, yy + w(u0, ph), .172), (u1, yy + w(u1, ph), .172), (u1, yy + w(u1, ph) + th, .172), (u0, yy + w(u0, ph) + th, .172)], cc)
                ww = lambda u: abs(math.sin((s0 + u) * .55)) * .55; f.quad(D, [(u0, yd + 1.0, .10), (u1, yd + 1.0, .10), (u1, yd + 1.05 + ww(u1), .10), (u0, yd + 1.05 + ww(u0), .10)], PL("#f0f0ec"))
            s0 += L
    # 끝벽과 가운데 기둥 줄
    axis = lambda P0: LineString([tuple(P0 - RD * 40), tuple(P0 + RD * 40)]).intersection(CORR)
    for P0, sgn in ((NW_, 1), (SE_, -1)):
        l = axis(P0); a, b = l.coords[0], l.coords[-1]; f, L = k.fr(*( (a, b) if sgn < 0 else (b, a))); g0 = min(hf(*a), hf(*b)) - .5
        f = f if (f.n @ np.array([.269, .963])) * sgn > 0 else k.fr(*((b, a) if sgn < 0 else (a, b)))[0]
        f.box(G, 0, L, g0, soff, -.6, -.45, shade(conc2, .35), skip="bd")
        if sgn > 0:                                                             # 북서쪽: 촘촘한 기둥이 선 옛 콘크리트 다리 칸
            n = int(L / 1.7)
            for i in range(n + 1): x = L * i / n; f.box(G, x - .19, x + .19, g0, soff, -.45, .0, conc2, skip="bd")
            f.box(G, 0, L, soff - .5, soff, -.45, .02, conc2, skip="bd")
        else: f.box(G, 0, L, g0, soff, -.45, .0, cream, skip="bd")
    l = axis(PI_); a, b = l.coords[0], l.coords[-1]; f, L = k.fr(a, b); g0 = min(hf(*a), hf(*b)) - .4
    f.box(G, .3, L - .3, soff - .95, soff + .02, -.75, .75, conc, skip="")
    for i in range(4): x, z = f.uv(1.6 + (L - 3.2) * i / 3, 0); k.cyl(x, z, .62, .62, g0, soff - .9, conc, n=12); k.beam((x, hf(x, z) + .02, z), (x, hf(x, z) + 1.1, z), 1.29, 1.29, PL("#d9b53a") if i in (0, 3) else conc)
    # 전차선 철탑: 문틀 모양 격자
    s = 30.
    while s < MID.length - 10:
        p = MID.interpolate(s); q = MID.interpolate(s + 1); t = np.array([q.x - p.x, q.y - p.y]); n = np.array([-t[1], t[0]]); cr = LineString([(p.x - n[0] * 30, p.y - n[1] * 30), (p.x + n[0] * 30, p.y + n[1] * 30)]).intersection(CORR)
        if cr.geom_type == "LineString" and clip.buffer(-4).contains(p) and not (1262 < p.x < 1402 and p.y < 104):
            a, b = np.array(cr.coords[0]), np.array(cr.coords[-1]); e = (b - a) / np.linalg.norm(b - a); a, b = a + e * .7, b - e * .7; y0 = deck_y(p.x, p.y); yt = y0 + 7.4
            for c in (a, b): lattice(k, c, y0, yt)
            for h_ in (0, .7): k.beam((a[0], yt - h_, a[1]), (b[0], yt - h_, b[1]), .09, .09, grey)
            m_ = int(np.linalg.norm(b - a) / 1.2)
            for i in range(m_): c0, c1 = a + (b - a) * i / m_, a + (b - a) * (i + 1) / m_; k.beam((c0[0], yt - (.7 if i % 2 else 0), c0[1]), (c1[0], yt - (0 if i % 2 else .7), c1[1]), .05, .05, grey)
        s += 44.
    # 승강장: 파란 지붕 섬 승강장 둘과 짙은 초록 육교
    for (p0, p1) in (((1258, -28.5), (1391, 121)), ((1272.5, -37.5), (1405, 111))):
        pass
    plat(k)
def ivy(k, f, x0, x1, y0, y1, rng):
    """축대에 붙은 담쟁이: 벽에 납작 붙은 잎 덩이가 위에서 늘어지거나 밑에서 기어올라요"""
    from glbkit import bush_mark
    if rng.random() < .35: return
    up = rng.random() < .55
    for x in np.arange(x0 + .4, x1, .95):
        for i in range(int(rng.integers(1, 4))): r = rng.uniform(.5, .8); y = (y0 + .3 + i * .95) if up else (y1 - .2 - i * .95); y0 - .2 < y < y1 + .2 and bush_mark(k.G, *(lambda q: (q[0], y, q[1]))(f.uv(x + rng.uniform(-.2, .2), -.22)), r, "shrub", 1.05)
def lattice(k, c, y0, y1, w=.45):
    g = PL("#8e9498")
    for sx in (-1, 1):
        for sz in (-1, 1): k.beam((c[0] + sx * w / 2, y0, c[1] + sz * w / 2), (c[0] + sx * w / 2 * .8, y1, c[1] + sz * w / 2 * .8), .06, .06, g)
    n = int((y1 - y0) / .9)
    for i in range(n):
        ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; s_ = 1 if i % 2 else -1
        for z_ in (-1, 1): k.beam((c[0] - s_ * w / 2, ya, c[1] + z_ * w / 2), (c[0] + s_ * w / 2, yb, c[1] + z_ * w / 2), .035, .035, g); k.beam((c[0] + z_ * w / 2, ya, c[1] - s_ * w / 2), (c[0] + z_ * w / 2, yb, c[1] + s_ * w / 2), .035, .035, g)
def plat(k):
    """동인천역 승강장 두 개(지붕 파란 골판·흰 유리판)와 선로 위 육교"""
    G, D = k.G, k.D; blue, white, steel = M("#4f86b8", "rib"), PL("#e6e8e8"), PL("#c9cdd0")
    for l0, l1 in (("A", "B"), ("C", "D")):
        s0, s1 = (TL[l0].project(Point(1258, -21)), TL[l0].project(Point(1392, 131))) if l0 == "A" else (TL[l0].project(Point(1266, -33)), TL[l0].project(Point(1384, 101))); L = TL[l0]; n = int((s1 - s0) / 7.0); prv = None
        for i in range(n + 1):
            p = L.interpolate(s0 + (s1 - s0) * i / n); q = TL[l1].interpolate(TL[l1].project(p)); a, b = np.array(p.coords[0]), np.array(q.coords[0]); w = np.linalg.norm(b - a); e = (b - a) / w; m = (a + b) / 2; hw = max(1.2, w / 2 - 1.75); y = deck_y(*m); cur = (m, e, hw, y)
            if prv is not None:
                m0, e0, h0, y0_ = prv; c = [m0 - e0 * h0, m0 + e0 * h0, m + e * hw, m - e * hw]
                P = Polygon([tuple(v) for v in c]); k.slab(P.buffer(0), min(y0_, y) - .3, (y0_ + y) / 2 + 1.05, M("#b5b1a6", "slab"), top=M("#b9b5aa", "slab"))
                for o_ in (-1, 1): r0, r1 = m0 + e0 * (h0 - .55) * o_, m + e * (hw - .55) * o_; k.beam((r0[0], (y0_ + y) / 2 + 1.055, r0[1]), (r1[0], (y0_ + y) / 2 + 1.055, r1[1]), .32, .02, PL("#e0b83a"))
                if h0 > 1.9:
                    ty = (y0_ + y) / 2 + 1.05; hh = hw + .9; hh0 = h0 + .9; pan = white if i % 5 == 0 else blue
                    A0, B0, A1, B1 = m0 - e0 * hh0, m0 + e0 * hh0, m - e * hh, m + e * hh
                    for (u, v), (yu, yv) in ((((A0, A1), (m0, m)), (3.9, 3.35)), (((m0, m), (B0, B1)), (3.35, 3.9))):
                        for dy, cc in ((0, pan), (-.08, PL("#dfe3e4"))): G.quad(V(u[0][0], ty + yu + dy, u[0][1]), V(u[1][0], ty + yu + dy, u[1][1]), V(v[1][0], ty + yv + dy, v[1][1]), V(v[0][0], ty + yv + dy, v[0][1]), cc)
                    k.beam((m[0], ty, m[1]), (m[0], ty + 3.35, m[1]), .24, .24, steel, G)
            prv = cur
    a, b = np.array([1307., 72.]), np.array([1352., 34.]); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); y = deck_y(1328, 53) + 6.0; P = Polygon([tuple(a - v * 3.2), tuple(b - v * 3.2), tuple(b + v * 3.2), tuple(a + v * 3.2)])
    k.slab(P, y, y + .5, M("#9a9c98", "panel"), bottom=True); r = ring_cw(P)
    for i in range(4): k.F.quad(r[i], r[(i + 1) % 4], y + .5, y + 3.4, M("#8fa9ae", "plain"), "glass", cw=1.6, ch=2.9, seed=90 + i, sash="silver")
    k.slab(P.buffer(.5, join_style=2), y + 3.4, y + 3.75, M("#3f5a4c", "rib"))
    for e in (a, b): Q = Polygon([tuple(e + u * p_ + v * q_) for p_, q_ in ((-2.6, -3.2), (2.6, -3.2), (2.6, 3.2), (-2.6, 3.2))]); g_ = k.hf(*e) - .3; r = ring_cw(Q); [k.F.quad(r[i], r[(i + 1) % 4], g_, y + 3.4, M("#c9c8c0", "panel"), "glass" if i % 2 else "plain", cw=1.6, ch=3.0, seed=70 + i, sash="silver") for i in range(4)]

# ── 2. 동인천역 ─────────────────────────────────────────────────────────────────
def station(k, S):
    W, hf, G, D = k.W, k.hf, k.G, k.D; g0 = .55; cream, gold, eave = M("#dcddd6", "stucco"), M("#d3a44e", "stucco"), M("#a98c5c", "panel"); wp = M("#d6d8d8", "stucco"); teal = M("#5fa3ae", "plain"); H = g0 + 23.4
    P = S.poly(13524); r = ring_cw(P); n = len(r)
    # 큰 몸채(옛 백화점): 창이 거의 없는 크림색 네모판, 남서쪽 아래에 띠 유리와 금빛 처마띠
    body = Polygon([(1229.1, 22.9), (1241.9, 28.1), (1249.2, 21.2), (1256.6, 29.4), (1278.5, 9.9), (1231.2, -43.7), (1216.5, -31.0), (1216.5, -15.6), (1216.8, .4), (1212.5, 4.2)]).buffer(0); r = ring_cw(body); n = len(r)
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]; f, L = k.fr(a, b); nn = f.n; yb = min(hf(*a), hf(*b)) - .6; low = nn[1] > .3 and L > 6 and a[1] > 2
        if low:                                                                  # 남쪽 면들: 1~2층 띠 유리 + 처마띠
            k.wall(f, 0, L, yb, g0 + .5, M("#9c978c", "stone")); k.wall(f, 0, L, g0 + .5, g0 + 6.6, M("#38536e", "plain"), "glass", cw=1.6, ch=3.05, sash="silver"); f.box(G, -.3, L + .3, g0 + 6.6, g0 + 7.35, -.1, 1.15, eave, skip="b"); k.wall(f, 0, L, g0 + 7.3, H, cream); k.joints(f, 0, L, g0 + 7.35, H, 1.5, 1.35, "#b4b6b0")
            if L > 14: W.sign(f, L * .62, H - 1.0, .06, 6.0, 1.3, "동인천역", ("#dcddd6", "#1f4fa8"), bare=True)
            if L > 14: k.win(f, L * .30, L * .30 + 6.4, g0 + 8.3, g0 + 10.2, n=6, glass="#33475c", frame="#c9cccc", mid=.72)
        else:
            k.wall(f, 0, L, yb, H, cream); k.joints(f, 0, L, g0 + .5, H, 1.5, 1.35, "#b4b6b0")
            if nn[0] > .5 and L > 40:                                            # 북동면(선로 쪽): 가는 세로 창 줄
                for x in np.arange(6, L - 6, 7.2): [k.win(f, x, x + .7, g0 + y_, g0 + y_ + 2.6, n=1, glass="#3a4a58", frame="#a9aca8") for y_ in (8.4, 12.6, 16.8)]
            if nn[1] > .3 and 6 < L < 14: pass
        f.box(G, -.12, L + .12, H - .12, H + .25, -.3, .10, M("#c6bfab", "stone"), skip="d")
    k.flat(body.buffer(-.25), H - .5, M("#8f8d84", "slab"))
    # 황금빛 판 덩어리
    gp = Polygon([(1209.0, -8.9), (1217.0, -16.0), (1224.0, -7.0), (1216.8, .4)]); rr = ring_cw(gp)
    for i in range(4): f, L = k.fr(rr[i], rr[(i + 1) % 4]); k.wall(f, 0, L, hf(*rr[i]) - .5, g0 + 21.4, gold); k.joints(f, 0, L, g0 + .3, g0 + 21.4, 1.6, .8, "#9a7c48")
    k.flat(gp, g0 + 21.4, M("#8f8d84", "slab"))
    # 옥상: 짙은 루버 탑(흰 틀)과 기계실
    c0 = np.array([1226.0, -22.0]); u, v = np.array([.66, .75]), np.array([-.75, .66]); T = Polygon([tuple(c0 + u * a + v * b) for a, b in ((-7, -5), (7, -5), (7, 5), (-7, 5))]); rt = ring_cw(T); yt = g0 + 31.4
    for i in range(4):
        f, L = k.fr(rt[i], rt[(i + 1) % 4]); f.box(G, 0, L, H - .4, yt, -.35, -.3, PL("#2d3236"), skip="d"); f.box(G, -.05, .5, H - .4, yt + .2, -.3, .1, wp, skip="d"); f.box(G, L - .5, L + .05, H - .4, yt + .2, -.3, .1, wp, skip="d"); f.box(G, 0, L, yt - .5, yt + .2, -.3, .1, wp); f.box(G, 0, L, H - .4, H + .5, -.3, .1, wp)
        for y_ in np.arange(H + .9, yt - .6, .62): f.box(D, .5, L - .5, y_, y_ + .12, -.28, .02, PL("#4b5156"))
        for x in np.arange(2.4, L - .6, 1.9): f.box(D, x - .06, x + .06, H + .5, yt - .5, -.28, .05, PL("#d8dbdb"))
    k.flat(T, yt, M("#8f8d84", "slab"))
    b0 = c0 + u * 26; Q = Polygon([tuple(b0 + u * a + v * b) for a, b in ((-6, -6), (6, -6), (6, 6), (-6, 6))]); k.slab(Q, H - .5, H + 3.4, cream, top=M("#8f8d84", "slab")); b1 = c0 + u * 40 + v * 2; Q = Polygon([tuple(b1 + u * a + v * b) for a, b in ((-7, -8), (7, -8), (7, 7), (-7, 7))]); k.slab(Q, H - .5, H + 2.2, M("#c9c7bd", "stucco"), top=M("#5f9bc4", "rib"))
    head_house(k, S, g0, wp, teal); exit4(k)
def vine(k, f, rng, x0, x1, y0, y1):
    """벽에 얇게 붙어 옆으로 번진 담쟁이: 작은 잎 뭉치를 고르지 않게 흩어요"""
    from glbkit import bush_mark
    for _ in range(int(10 + 14 * (x1 - x0) * (y1 - y0))):
        t = rng.random() ** 1.5; x = x0 + (x1 - x0) * t; y = (y0 + y1) / 2 + (y1 - y0) * (rng.random() - .5) * (1 - .75 * t); q = f.p(x, y, .05); bush_mark(k.G, q[0], q[1], q[2], rng.uniform(.13, .24), "shrub", .5)
def exit4(k):
    """북광장 쪽 4번 출구: 회색 콘크리트 건물과 흰 차양(2025년 8월 거리사진). 옛 이름 '축현역'이 벽에 붙어 있어요"""
    k.W.fences.append([round(float(v), 2) for v in (*DS.FS.uv(DS.GX, DS.HZ0), *DS.FS.uv(DS.GX, DS.HZ1))] + [-.5, DS.YH + 1.0])      # 개찰구 줄: 교통카드 없이는 못 지나가요(높이는 허리까지만 — 카메라는 넘겨다봐요)
    G, D, W, hf = k.G, k.D, k.W, k.hf; f = Fr(DS.FS.uv(15.6, DS.LZ0), -DS.FS.t, -DS.FS.n); L = 8.3; g0 = .1; dp = 5.7; con, con2 = M("#b7b3aa", "stucco"), M("#a7a39a", "stucco"); H = 10.4      # f: 북광장에서 볼 때 왼쪽(남동) 끝이 0
    f.box(G, 0, 1.7, g0 - .5, H, -.35, .0, con, skip="d"); f.box(G, 1.7, L, 3.25, H, -.35, .0, con, skip=""); f.box(G, -.35, .0, g0 - .5, H + .55, -dp, .55, con2, skip="d"); f.box(G, 0, L, 3.4, H, -dp, -dp + .3, con, skip="")
    for x0 in (L - .3,): f.box(G, x0, x0 + .3, g0 - .5, H, -dp, .0, con, skip="d"); f.box(G, L - 1.3, L, H, H + .5, -1.6, -.4, con2)
    k.flat(Polygon([f.uv(0, 0), f.uv(L, 0), f.uv(L, -dp), f.uv(0, -dp)]), H - .3, M("#8f8d84", "slab")); [f.box(D, 1.9, 2.0, 3.9 + .3 * i, 4.1 + .3 * i, .0, .05, PL("#8d9296")) for i in range(9)]; f.box(D, 2.1, 5.2, 4.3, 7.4, .0, .05, PL("#9c9a94")); f.box(D, 2.2, 5.1, 4.4, 7.3, .05, .07, PL("#8a8f93")); [f.box(D, x, x + .05, 4.4, 7.3, .07, .1, PL("#b9bdbf")) for x in (3.1, 4.1)]
    # 차양과 유리문
    wh, dk = PL("#eceeee"), PL("#33383c"); f.box(G, 1.0, L + .15, 3.05, 4.0, .0, 2.3, wh, skip=""); W.sign(f, 3.0, 3.53, 2.315, 2.7, .72, "동인천역", ("#eceeee", "#1b1d1f")); W.sign(f, 5.35, 3.62, 2.315, 1.7, .32, "Dongincheon Sta.", ("#eceeee", "#1b1d1f")); W.sign(f, 7.35, 3.55, 2.315, 1.5, .5, "4 출입구", ("#eceeee", "#1b1d1f")); [k.cyl(*f.uv(x, 2.05), .11, .11, g0 - .3, 3.05, wh, n=10) for x in (1.25, L - .15)]
    for x0, x1 in ((1.7, 4.2), (4.9, 8.0)):                                           # 유리문 두 무리(가운데 두 짝은 열려 있어요)
        n = 3 if x1 - x0 < 2.8 else 4; w = (x1 - x0) / n; f.box(G, x0, x1, 2.55, 3.25, -.3, -.02, PL("#4b5257"), skip=""); [f.box(D, x0 + w * i - .035, x0 + w * i + .035, g0, 2.55, -.2, -.1, dk, skip="") for i in range(n + 1) if not (n == 4 and i == 2)]
        for i in range(n):
            if (n == 3 and i == 1) or (n == 4 and i in (1, 2)): continue
            k.F.quad(f.uv(x0 + w * i + .03, -.15), f.uv(x0 + w * (i + 1) - .03, -.15), g0 + .06, 2.52, M("#4f6266", "plain"), "wide", n=1, ch=2.46, seed=3 + i, sash="black"); f.box(D, x0 + w * i, x0 + w * (i + 1), 1.05, 1.15, -.14, -.12, PL("#2f6fc0"), skip=""); k.W.fences.append([round(float(v), 2) for v in (*f.uv(x0 + w * i, -.15), *f.uv(x0 + w * (i + 1), -.15))] + [-1, 3])
    f.box(G, 4.2, 4.9, g0 - .3, 3.25, -.35, -.02, con, skip="d"); f.box(G, 8.0, L, g0 - .3, 3.25, -.35, .0, con, skip="d")
    W.sign(f, L - 1.75, H - 1.05, .02, 1.7, .6, "축현역", ("#b7b3aa", "#3b3a38"), bare=True); rng = np.random.default_rng(16); [vine(k, f, rng, *q) for q in ((.05, 1.5, 7.2, 9.3), (.05, 2.3, 7.6, 8.3), (.05, 1.3, 5.2, 6.6), (.4, 2.6, 5.0, 5.7), (.05, .9, 3.6, 5.2), (.05, 1.4, 1.2, 3.2))]
    cw = M("#b9b2a2", "stucco"); bx = lambda x0, x1, z0, z1, a_, b_, **q: k.slab(Polygon([DS.FS.uv(x0, z0), DS.FS.uv(x1, z0), DS.FS.uv(x1, z1), DS.FS.uv(x0, z1)]), a_, b_, cw, top=M("#8f8d84", "slab"), **q)      # 맞이방이 둑 밖으로 나온 자리: 바깥벽과 지붕
    bx(2.7, 7.35, -73.85, -70.6, g0 - .5, 3.78); bx(15.55, 21.9, -73.85, -70.6, g0 - .5, 3.78); bx(7.3, 7.62, -75.9, -73.8, g0 - .5, 3.78); bx(15.28, 15.6, -75.9, -73.8, g0 - .5, 3.78); bx(7.3, 15.6, -75.9, -70.6, 3.5, 3.78, bottom=True)
    # 보랏빛 문틀 전광판(기관차와 출구 사이), 길 안내판
    h = Fr(DS.FS.uv(23.4, -78.0), -DS.FS.t, -DS.FS.n); y = hf(*h.uv(2, 0)); pu = PL("#a79ac0"); [h.box(G, *q, -.3, .3, pu, skip="") for q in ((0, .65, y - .2, y + 3.75), (3.65, 4.3, y - .2, y + 3.75), (-.12, 4.42, y + 3.1, y + 3.7), (0, .65, y + 3.7, y + 4.0), (3.65, 4.3, y + 3.7, y + 4.0))]; h.box(G, .65, 3.65, y + .5, y + 3.1, -.12, .12, PL("#26282b"), skip=""); h.box(G, .65, 3.65, y - .2, y + .5, -.2, .2, pu, skip="")
    h = Fr(DS.FS.uv(17.7, -81.8), -DS.FS.t, -DS.FS.n); y = hf(*h.uv(.7, 0)); [h.box(G, x, x + .08, y - .2, y + 2.1, -.05, .05, PL("#4a3a30"), skip="") for x in (0, 1.4)]; h.box(G, .08, 1.4, y + .75, y + 2.05, -.04, .04, PL("#e6e3da"), skip=""); W.sign(h, .74, y + 1.4, .05, 1.2, 1.1, "동인천역 둘레 안내", ("#e6e3da", "#3a3f44"))
    # 맞이방 지붕: 역 건물 뒤와 둑 사이
    r = Polygon([DS.FS.uv(DS.HX0 - .5, -40.8), DS.FS.uv(DS.HX1 + .5, -40.8), DS.FS.uv(DS.HX1 + .5, -46), DS.FS.uv(DS.HX0 - .5, -46)]); k.slab(r, .1, 4.4, M("#b9b2a2", "stucco"), top=M("#8f8d84", "slab"), m=G) if False else [k.slab(q, a_, 4.4, M("#b9b2a2", "stucco"), top=M("#8f8d84", "slab")) for q, a_ in ((r, 3.62), (Polygon([DS.FS.uv(DS.HX0 - .5, -40.8), DS.FS.uv(DS.HX0 - .15, -40.8), DS.FS.uv(DS.HX0 - .15, -46), DS.FS.uv(DS.HX0 - .5, -46)]), -.4), (Polygon([DS.FS.uv(DS.HX1 + .15, -40.8), DS.FS.uv(DS.HX1 + .5, -40.8), DS.FS.uv(DS.HX1 + .5, -46), DS.FS.uv(DS.HX1 + .15, -46)]), -.4))]
    # 찻길가 초록 기둥(노란 띠 둘)
    o, fw, rt = np.array([1276.31, -78.8]), np.array([-.5736, .8192]), np.array([-.8192, -.5736])
    for a, b in ((-8.7, 5.95), (-5.22, 6.43), (-3.43, 6.63), (-1.81, 6.73), (-.63, 6.7), (.64, 6.63), (1.89, 6.48), (3.59, 6.34), (5.7, 5.8), (7.8, 5.0)):
        q = o + fw * b + rt * a; y = hf(*q); k.cyl(*q, .16, .16, y - .1, y + .92, PL("#1f4f42"), n=12); [k.cyl(*q, .166, .166, y + v, y + v + .1, PL("#e8c22c"), n=12, m=D) for v in (.6, .78)]; W.fences.append([round(float(q[0]), 2), round(float(q[1]), 2), .2, round(y - .3, 2), round(y + .9, 2)])
def head_house(k, S, g0, wp, teal):
    """유리 역사: 불룩한 청록 유리벽과 잎 모양 은색 지붕, 그 아래 깊은 입구"""
    W, hf, G, D = k.W, k.hf, k.G, k.D; A, B, C, E = (np.array(p) for p in ((1191.9, -25.5), (1222.1, -53.4), (1233.5, -41.5), (1206.6, -9.8))); fl = g0 + .8; yg0, yg1, ye = g0 + 6.85, g0 + 15.2, g0 + 16.5; steel, dark = PL("#c6cbcd"), PL("#23282c"); H_ = ye
    f, L = k.fr(A, E); k.head = (f, L, fl)                                      # 남서면(광장 쪽)
    # 왼쪽 기둥벽 · 오른쪽 끝 기둥벽
    k.wall(f, 0, 2.45, hf(*A) - .6, H_, wp); k.joints(f, 0, 2.45, g0, H_, 1.22, .62, "#a7abac"); f.box(G, 0, 2.45, fl, H_, -.9, .02, wp, skip="d"); f.box(G, L - .9, L, fl - 1.2, H_, -1.2, .02, wp, skip="d")
    # 불룩한 유리: 활꼴로 9칸 × 5단
    bow = lambda x: 1.55 * (1 - ((x - (2.45 + (L - .9 - 2.45) / 2)) / ((L - .9 - 2.45) / 2)) ** 2); xs = np.linspace(2.45, L - .9, 11); ys = np.linspace(yg0, yg1, 6)
    for i in range(10):
        x0, x1 = xs[i], xs[i + 1]; p, q = f.uv(x0, bow(x0)), f.uv(x1, bow(x1)); k.F.quad(p, q, yg0, yg1, teal, "glass", n=2, ch=(yg1 - yg0) / 5, seed=30 + i * 3, sash="silver")
        for y_ in ys: k.beam(f.p(x0, y_, bow(x0) + .10), f.p(x1, y_, bow(x1) + .10), .16, .14, PL("#e6e9e9"), G)
        k.beam(f.p(x0, yg0, bow(x0) + .02), f.p(x0, yg1, bow(x0) + .02), .05, .05, steel)
        G.quad(f.p(x0, yg0 - .85, bow(x0) + .25), f.p(x1, yg0 - .85, bow(x1) + .25), f.p(x1, yg0 - .05, bow(x1) + .25), f.p(x0, yg0 - .05, bow(x0) + .25), wp); G.quad(f.p(x1, yg0 - .85, bow(x1) + .25), f.p(x0, yg0 - .85, bow(x0) + .25), f.p(x0, yg0 - .85, DS.ST0 - .3), f.p(x1, yg0 - .85, DS.ST0 - .3), PL("#b9bdbd"))      # 유리 밑 흰 띠와 입구 천장
        G.quad(f.p(x0, yg0 - .05, bow(x0) + .25), f.p(x1, yg0 - .05, bow(x1) + .25), f.p(x1, yg0 - .05, bow(x1)), f.p(x0, yg0 - .05, bow(x0)), wp)
    # 입구 안: 짙은 돌벽에 밝은 가로 줄, 왼쪽은 지하 통로로 내려가는 계단. 오른쪽 절반은 2025년 7월 거리사진처럼 흰 가림벽과 회색 골판으로 막혀 있어요
    dw, lt = M("#5a5c5e", "panel"), PL("#a9a9a4"); yt_ = yg0 - .85; z0_ = DS.ST0; f.box(G, DS.SX1, 13.8, fl, yt_, z0_ - .3, z0_, dw, skip="bd"); f.box(G, 2.45, DS.SX1, 4.12, yt_, z0_ - .3, z0_, dw, skip="b"); f.box(G, 2.45, DS.SX0, fl, 4.12, z0_ - .3, z0_, dw, skip="bd"); [f.box(D, DS.SX1 if y_ < 4.1 else 2.5, 13.8, y_, y_ + .16, z0_, z0_ + .02, lt, skip="b") for y_ in (fl + .95, fl + 2.05, fl + 3.15)]
    f.box(G, 2.40, 2.5, fl, yt_, z0_, .0, dw, skip="d"); [f.box(D, 2.5, 2.52, y_, y_ + .16, z0_, -.05, lt, skip="") for y_ in (fl + .95, fl + 2.05, fl + 3.15)]; f.box(D, 8.6, 11.2, fl + 1.2, fl + 2.0, z0_ + .02, z0_ + .05, PL("#3a3d40"), skip="b"); [f.box(D, x, x + .04, fl + 1.2, fl + 2.0, z0_ + .05, z0_ + .07, PL("#8a8f92"), skip="b") for x in np.arange(8.7, 11.2, .22)]
    pa, pb = f.uv(13.6, z0_), f.uv(17.7, 3.0); fp, Lp = k.fr(pb, pa) if k.fr(pb, pa)[0].n @ f.t < 0 else k.fr(pa, pb); wp_ = M("#e9ebea", "stucco"); fp.box(G, 0, Lp, g0 - .3, fl + 2.35, -.12, .0, M("#a9adb0", "rib"), skip="d"); fp.box(G, 0, Lp, fl + 2.35, yt_ + .4, -.12, .03, wp_, skip="d"); fp.box(D, Lp * .62, Lp * .62 + 1.0, fl + .75, fl + 1.45, .0, .05, PL("#8f9598")); fp.box(D, Lp * .2, Lp * .2 + .9, fl + .02, fl + 2.0, .0, .04, PL("#b4b8ba"))
    k.W.fences.append([round(float(v), 2) for v in (*pa, *pb)] + [-1.0, 60]); [f.box(D, x - .45, x + .45, yt_ - .06, yt_ - .02, z - .12, z + .12, DS.LIT("#fbf6e6"), skip="t") for x in (4.6, 9.4) for z in (-1.9, -4.6)]
    for x in (6.6, 12.8):
        q = f.uv(x, -1.1); k.cyl(q[0], q[1], .52, .52, fl - .1, yt_, M("#b3b3ad", "stone"), n=16); [k.cyl(q[0], q[1], .535, .535, y_, y_ + .14, PL("#4b4d50"), n=16) for y_ in (fl + .9, fl + 1.9, fl + 2.9)]
    F_ = Polygon([f.uv(2.45, DS.ST0), f.uv(L - .9, DS.ST0), f.uv(L - .9, .6), f.uv(L - .9, 2.2), f.uv(8.0, 2.2), f.uv(2.45, .6)]); k.slab(F_, g0 - .8, fl, M("#b9b2a6", "slab"), top=M("#b4a79a", "slab"))
    for i in range(5):                                                           # 돌계단 다섯 단
        y_ = fl - .16 * (i + 1); z0 = 2.2 + .36 * i; f.box(G, 8.0 - .36 * i, L - .9, g0 - .8, y_ + .0, z0, z0 + .36, M("#a3a099", "step"), skip="bd")
    # 휠체어 비탈길과 은색 난간
    for x0, x1, y0, y1, z0, z1 in ((-2.2, 2.45, g0 + .05, fl, .55, 2.1),):
        pts = [f.p(x0 - 3.2, hf(*f.uv(x0 - 3.2, 1.3)) + .03, z0), f.p(x0 - 3.2, hf(*f.uv(x0 - 3.2, 1.3)) + .03, z1), f.p(8.0, fl, z1), f.p(8.0, fl, z0)]; G.quad(*pts, M("#a9a59b", "slab")); [G.quad(f.p(x0 - 3.2, g0 - .8, z), f.p(8.0, g0 - .8, z), f.p(8.0, fl, z), f.p(x0 - 3.2, pts[0][1], z), M("#a3a099", "stone")) for z in (z1,)]
        for z in (z0 + .06, z1 - .06):
            for h_ in (.45, .9): k.beam(f.p(x0 - 3.2, pts[0][1] + h_, z), f.p(8.0, fl + h_, z), .05, .05, steel)
            for t in np.linspace(0, 1, 7): y_ = pts[0][1] + (fl - pts[0][1]) * t; q = f.p(x0 - 3.2 + (8.0 - x0 + 3.2) * t, 0, z); k.beam((q[0], y_, q[2]), (q[0], y_ + .92, q[2]), .05, .05, steel)
    k.board(f, .35, 2.35, fl + .3, fl + .95, "동인천역   3", "#1f4fa0", "#ffffff", z=.02, dep=.06, sub="Dongincheon Sta.   출입구"); q = f.uv(-2.6, .15)
    # 북서면: 흰 판 10 m, 그 뒤로 세로 날개판과 유리 띠
    f2, L2 = k.fr(B, A); yl = min(hf(*A), hf(*B)) - .6; k.wall(f2, L2 - 10, L2, yl, H_, wp); k.joints(f2, L2 - 10, L2, g0, H_, 1.25, .62, "#a7abac"); k.wall(f2, 0, L2 - 10, yl, g0 + 4.6, M("#a7a69f", "panel")); k.wall(f2, 0, L2 - 10, g0 + 4.6, H_ - .3, M("#5b8f9c", "plain"), "glass", cw=1.45, ch=3.0, sash="silver")
    for x in np.arange(.5, L2 - 10.2, 1.45): f2.box(G, x - .09, x + .09, g0 + 4.6, H_ - .2, 0, .62, wp, skip="b")
    f2.box(G, 0, L2 - 10, g0 + 4.3, g0 + 4.75, 0, .7, wp, skip="b")
    for (p, q) in ((C, B), (E, C)): f3, L3 = k.fr(p, q); k.wall(f3, 0, L3, 3.6 if p is C else min(hf(*p), hf(*q)) - .6, H_, wp); k.joints(f3, 0, L3, g0, H_, 1.25, .62, "#a7abac")
    k.flat(Polygon([tuple(A), tuple(B), tuple(C), tuple(E)]).buffer(-.1), H_ - .05, M("#9b9c97", "slab"))
    # 잎(렌즈) 모양 은색 타공 지붕: 앞으로 내밀어 조금 들려요
    Ln = L + 4.6; x0 = -1.7; N = 22; top, bot, rim = M("#8e979b", "rib"), M("#a9b1b4", "rib"), PL("#d6dadc")
    def leaf(t, s_): w = math.sin(math.pi * t) ** .8; return x0 + Ln * t, (3.9 * w + .35 if s_ > 0 else -(4.6 * w + .2))
    ylf = lambda t, s_: ye + .6 + 1.55 * math.sin(math.pi * t) + (.55 * math.sin(math.pi * t) if s_ > 0 else 0)
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        for j in range(4):
            v0, v1 = j / 4, (j + 1) / 4; P_ = lambda t, v_: (lambda a, b: (a[0], ylf(t, -1) * (1 - v_) + ylf(t, 1) * v_ + .35 * math.sin(math.pi * v_) * math.sin(math.pi * t), a[1] * (1 - v_) + b[1] * v_))(leaf(t, -1), leaf(t, 1))
            q = [P_(t0, v1), P_(t1, v1), P_(t1, v0), P_(t0, v0)]; G.quad(*[f.p(a, y_, z) for a, y_, z in q], top); G.quad(*[f.p(a, y_ - .34, z) for a, y_, z in q[::-1]], bot)
        for s_ in (-1, 1): (xa, za), (xb, zb) = leaf(t0, s_), leaf(t1, s_); q = [f.p(xa, ylf(t0, s_) - .36, za), f.p(xb, ylf(t1, s_) - .36, zb), f.p(xb, ylf(t1, s_) + .04, zb), f.p(xa, ylf(t0, s_) + .04, za)]; G.quad(*(q if s_ > 0 else q[::-1]), rim)
    for x in (5.2, 11.0, 16.8): k.beam(f.p(x, yg1 - .1, bow(x)), f.p(x, ye + 1.4, 3.0), .16, .16, steel, G)
    # 처마 앞 파란 판 간판 "동인천역"
    f.box(G, 7.7, 13.5, yg1 - .9, yg1 + .75, 2.3, 2.55, PL("#eef0f0")); k.W.sign(f, 10.6, yg1 - .07, 2.57, 5.5, 1.38, "동인천역", ("#1f55b4", "#ffffff"), sub="DONGINCHEON STATION")

# ── 3. 배다리 헌책방 거리(금곡로 북쪽 줄) ────────────────────────────────────────────
BOOKC = ["#c9b48a", "#8a3b34", "#2f4a6a", "#e8e2d2", "#4a6a4a", "#b8863b", "#6b4a6a", "#d8d2c0", "#a34d3a", "#3c3c44", "#7a8c9a", "#e0c46a"]
def books(k, f, x0, x1, y, z0, z1, rng, h=.26, m=None):
    """책 한 줄: 책등 색이 다른 얇은 토막들"""
    x = x0; m = m or k.D
    while x < x1 - .05: w = min(rng.uniform(.05, .16), x1 - x); hh = h * rng.uniform(.72, 1.0); f.box(m, x, x + w * .94, y, y + hh, z0, z1, PL(BOOKC[rng.integers(len(BOOKC))]), skip="bd"); x += w
def shelf(k, f, x0, x1, y0, h, z0, dep, rng, wood="#a8622c", rows=5, back=True):
    c = PL(wood); m = k.D; back and f.box(m, x0, x1, y0, y0 + h, z0, z0 + .03, PL("#5b3a20"), skip="d")
    for i in range(rows + 1): y = y0 + h * i / rows; f.box(m, x0, x1, y - .02, y + .02, z0, z0 + dep, c); i < rows and books(k, f, x0 + .05, x1 - .05, y + .02, z0 + .04, z0 + dep - .05, rng, h=h / rows * .82)
    for x in np.linspace(x0, x1, max(2, int((x1 - x0) / 1.0) + 1)): f.box(m, x - .02, x + .02, y0, y0 + h, z0, z0 + dep, c, skip="d")
def globe(k, f, x, y, z, r=.19): q = f.p(x, y, z); W = k.W; [k.cyl(q[0], q[2], r * a, r * b, q[1] + r * c, q[1] + r * d, PL("#f4efe0"), n=10, m=k.D) for a, b, c, d in ((.45, .95, -.9, -.35), (.95, .95, -.35, .35), (.95, .45, .35, .9))]; W.shopglow.append([round(float(v), 2) for v in q])
def rest(k, P, skip, H, col, y0=None, win=True, roof=None):
    """앞면을 뺀 나머지 벽과 옥상. skip(a, b) 가 참이면 앞면"""
    r = ring_cw(P); n = len(r); ylo = min(k.hf(*p) for p in r) - .6
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]
        if skip(a, b): continue
        f, L = k.fr(a, b); fl = max(1, int(round((H - ylo - .8) / 3.1))); k.wall(f, 0, L, ylo, H, col, "home" if win and L > 4 else "plain", cw=3.2, ch=(H - ylo) / fl)
    k.flat(P.buffer(-.02), H - .45, roof or M("#7fa08a", "stucco"))
    for i in range(n): f, L = k.fr(r[i], r[(i + 1) % n]); f.box(k.G, 0, L, H - .5, H + .03, -.18, -.0, col, skip="d")
def bookstreet(k, S):
    W, hf, G, D = k.W, k.hf, k.G, k.D; rng = np.random.default_rng(1953); g = lambda f, x0, x1: k.high(f, x0, x1, .4) + .12
    # 앞줄 꼭짓점(서→동): 실제 건물 자료의 앞변을 따라요
    p0, p1, p2, p3, p4, p5, p6, p7 = (1593.4, 312.0), (1605.2, 314.3), (1618.3, 317.3), (1625.6, 318.2), (1628.2, 318.4), (1642.6, 319.6), (1651.6, 320.6), (1662.2, 317.6)
    back = lambda a, b, d: Polygon([a, b, tuple(np.array(b) - out_n(np.array(a), np.array(b))[0] * d), tuple(np.array(a) - out_n(np.array(a), np.array(b))[0] * d)])
    isf = lambda a, b: (lambda q: lambda u, v: LineString([a, b]).buffer(.6).contains(LineString([u, v])))(0)
    # ① 4709: 흰 이층 · 대창서림 · 집현전
    f, L = k.fr(p0, p1); y0 = g(f, 0, L); w1, w2 = 3.5, 3.5 + 5.1; wt = M("#e9e9e5", "panel"); H1, H2, H3 = y0 + 6.1, y0 + 7.1, y0 + 8.5
    k.wall(f, 0, w1, y0 - 1, H1, wt); f.box(G, w1 - .55, w1 - .1, y0 + 3.2, H1 + .15, .0, .16, wt, skip="b"); f.box(G, -.15, w1 - .1, y0 + 2.95, y0 + 3.2, .0, .75, wt, skip="b")
    for x in (.75, 2.0): k.win(f, x, x + .62, y0 + 3.75, y0 + 5.05, n=1, glass="#3b4a52", frame="#2e3032", sill=wt)
    k.wall(f, .5, w1 - .75, y0 + .35, y0 + 2.7, PL("#dfe6e4"), "shop", z=.02, n=2, ch=2.35, sash="white", kind=1); f.box(G, .4, w1 - .65, y0 - .5, y0 + .35, .0, .08, wt, skip="b")
    k.wall(f, w1, w2, y0 + 2.75, H2, M("#d6d5d3", "brick")); f.box(G, w1, w2, H2 - .12, H2 + .12, -.2, .10, M("#cfcfcb", "stone"), skip="d"); k.wall(f, w1, w2, y0 - 1, y0 + 2.75, M("#c9c6bd", "stucco"))
    k.win(f, w1 + .75, w2 - .95, y0 + 4.35, y0 + 5.95, n=4, glass="#6f8f98", frame="#9aa0a2"); W.sign(f, (w1 + w2) / 2 - .1, y0 + 5.2, .08, 3.2, .85, "서점조합", ("#6f8f98", "#e8eef0"))
    f.box(G, w1 - .05, w2 + .02, y0 + 2.72, y0 + 3.12, .0, .34, M("#a9a59c", "stone"), skip="b")
    f.box(G, w1 - .1, w2 + .0, y0 + 3.15, y0 + 4.3, .05, .36, PL("#e9b45c"), skip="b"); f.box(D, w1 - .1, w2, y0 + 3.15, y0 + 3.38, .06, .375, PL("#1f9d92"), skip="b"); W.sign(f, w1 + 2.1, y0 + 3.86, .38, 3.6, .78, "대창서림", ("#f0be6e", "#138a86")); f.box(D, w2 - 1.25, w2 - .3, y0 + 3.55, y0 + 4.15, .06, .385, PL("#d8344a"), skip="b"); W.sign(f, w2 - .78, y0 + 3.85, .392, .62, .5, "책", ("#d8344a", "#ffffff"))
    k.wall(f, w1 + .35, w2 - .55, y0, y0 + 2.7, PL("#3c4a4c"), "shop", z=.02, n=3, ch=2.7, sash="silver", kind=0); f.box(D, w1 + .4, w1 + 1.9, y0 + .4, y0 + 2.6, .03, .05, PL("#a9cfca"), skip="b"); k.door(*f.uv(w1 + 3.2, 0))
    # 집현전: 세로 나무판
    wd, wd2 = M("#a3622f", "wood"), M("#8c5327", "wood"); k.wall(f, w2, L, y0 - 1, H3, wd); x0, x1 = w2 + .95, w2 + 3.35
    for x in np.arange(w2 + .02, L - .1, .19):
        if x0 - .1 < x < x1 + .05: f.box(D, x, x + .165, y0 + 8.05, H3, .0, .05, wd if int(x * 7) % 3 else wd2, skip="b"); continue
        f.box(D, x, x + .165, y0 + .1, H3, .0, .05, wd if int(x * 7) % 3 else wd2, skip="b")
    for a, b, cu in ((2.95, 4.35, .0), (4.4, 5.35, .0), (5.4, 6.6, 1), (6.65, 7.95, 1)): k.win(f, x0, x1, y0 + a, y0 + b, n=2, glass="#d8ccb0" if cu else "#39434a", frame="#1f2022", bar=.07)
    W.sign(f, w2 + 2.4, y0 + 8.25, .07, 2.5, .5, "집현전", ("#8c5327", "#f2efe6"), bare=True); f.box(D, w2 + .7, w2 + 1.12, y0 + 8.05, y0 + 8.45, .05, .12, PL("#f2efe6")); W.sign(f, w2 + .91, y0 + 8.25, .13, .34, .34, "책", ("#f2efe6", "#a03038"))
    f.box(G, w2 + .75, w2 + 3.9, y0 + 2.6, y0 + 2.88, .05, .55, PL("#c8405a"), skip="b"); k.wall(f, w2 + .95, w2 + 3.4, y0, y0 + 2.6, PL("#2d2a26"), "shop", z=.03, n=2, ch=2.6, sash="black", kind=0); k.door(*f.uv(w2 + 2.7, 0))
    k.board(f, w2 + 3.75, w2 + 4.15, y0 + 3.25, y0 + 3.85, "책", "#f0e2c4", "#b0302c", z=.05, dep=.35, edge="#5b3a20"); [globe(k, f, w2 + x, y0 + 2.55, .32, r=.13) for x in (.45, 4.05)]
    P = S.poly(4709); F0 = LineString([p0, p1]).buffer(1.6); rest(k, Polygon([p0, p1, (1605.8, 300.8), (1595.0, 298.0)]), lambda a, b: F0.contains(LineString([a, b])), H2, M("#c2bcae", "stucco")); k.slab(back(f.uv(w2, -.05), f.uv(L, -.05), 5.0), H2 - .6, H3, wd2, top=M("#8f8d84", "slab"))
    # ② 4708: 활처럼 불룩한 4층(만물경매장·스튜디오 이티씨)
    f, L = k.fr(p1, p2); y0 = g(f, 0, L) + .30; pb, gs, tl = M("#5a3f3e", "brick"), M("#b5b8b8", "stone"), M("#8e5a4c", "rtile"); H4 = y0 + 12.6; bow = lambda x: 1.15 * (1 - ((x - L / 2) / (L / 2)) ** 2); xs = np.linspace(0, L, 13); Lv = [y0 + 3.55, y0 + 6.6, y0 + 9.6, H4]
    for i in range(12):
        x0, x1 = xs[i], xs[i + 1]; a, b = f.uv(x0, bow(x0)), f.uv(x1, bow(x1))
        k.F.quad(a, b, y0 + 2.85, H4 + .3, pb, 0, seed=5)
        for j, yl in enumerate(Lv[:3]):
            yb, yt = yl + .75, yl + 2.35; ff = Fr(a, (np.array(b) - a) / np.linalg.norm(np.array(b) - a)); l_ = float(np.linalg.norm(np.array(b) - a)); k.F.quad(ff.uv(0, .02), ff.uv(l_, .02), yb, yt, M("#6f9a9c", "plain"), "wide", n=1, ch=1.6, seed=11 * j + i, sash="brown")
            for y_, d_ in ((yb - .16, .34), (yt, .34)): ff.box(G, -.02, l_ + .02, y_, y_ + .16, .0, d_, gs, skip="b")
            ff.box(D, l_ - .04, l_ + .04, yb, yt, .0, .07, PL("#5b4436"), skip="b"); ff.box(D, 0, l_, yb + .48, yb + .53, .0, .06, PL("#5b4436"), skip="b")
        ff.box(G, -.02, l_ + .02, H4 + .15, H4 + .42, -.25, .10, gs, skip="d")
        G.quad(V(a[0], y0 + 2.85, a[1]), V(b[0], y0 + 2.85, b[1]), f.p(x1, y0 + 2.85, -.0), f.p(x0, y0 + 2.85, -.0), PL("#4a3a38"))
    k.wall(f, 0, L, y0 - 1.2, y0 + 2.9, M("#6d5750", "rtile"))
    for x in (.0, 3.75, 8.55, L - .45): f.box(G, x, x + .45, y0 - .8, y0 + 2.9, .0, .5, tl, skip="b")
    for x0, x1, kd, n in ((.5, 3.7, 12, 2), (4.25, 8.5, 1, 4), (9.05, L - .5, 1, 3)): k.wall(f, x0, x1, y0, y0 + 2.6, PL("#33383a"), "shop", z=.06, n=n, ch=2.6, sash="black", kind=kd)
    f.box(G, 9.1, 11.2, y0 + .1, y0 + 2.7, .06, .12, PL("#5a4a86"), skip="b"); f.box(D, 9.25, 11.05, y0 + 1.4, y0 + 2.6, .12, .13, PL("#e8743c"), skip="b"); f.box(D, 9.5, 10.8, y0 + 1.4, y0 + 2.35, .13, .14, PL("#f2c23e"), skip="b"); f.box(D, 9.75, 10.55, y0 + 1.4, y0 + 2.1, .14, .15, PL("#2f9a8c"), skip="b")
    k.board(f, .9, 8.45, y0 + 2.72, y0 + 3.55, "배다리 만물경매장", "#f2dc1e", "#1f3fa8", z=.62, dep=.10); k.board(f, 8.6, L - .05, y0 + 2.6, y0 + 3.62, "스튜디오 이티씨", "#e3d6b4", "#22201c", z=.55, dep=.16)
    W.sign(f, L * .60, Lv[0] + 1.55, bow(L * .6) + .1, 1.7, 1.0, "여권 증명", ("#6f9a9c", "#f2f4f4")); W.sign(f, L * .83, Lv[0] + 1.55, bow(L * .83) + .16, 1.9, .95, "사진관", ("#58b4c8", "#1c2a40"))
    for i in range(2): f.box(G, .4, L - .3, y0 - 1.0, y0 - .16 * i - .02, .5 if i == 0 else 1.0, 1.0 if i == 0 else 1.45, M("#a7a398", "step"), skip="bd")
    k.door(*f.uv(6.4, 0)); W.ac(D, f, 2.9, y0 + .02, .35); F0 = LineString([p1, p2]).buffer(1.2); P = Polygon([p1, p2, (1619.4, 307.0), (1608.4, 305.6)]); rest(k, P, lambda a, b: F0.contains(LineString([a, b])), H4 + .3, M("#7c4a40", "brick")); k.flat(Polygon([p1] + [f.uv(x, bow(x) - .05) for x in xs[1:-1]] + [p2]), H4 - .15, M("#7fa08a", "stucco"))
    # ③ 4707: 검회색 벽돌에 흰 테
    f, L = k.fr(p2, p3); y0 = g(f, 0, L); H5 = y0 + 6.5; bk = M("#4a4d52", "brick"); wh = M("#dfe0dc", "stucco"); k.wall(f, 0, L, y0 - 1, H5, bk)
    for x0, x1, a, b in ((0, .28, y0, H5 + .1), (L - .28, L, y0, H5 + .1), (L * .52, L * .52 + .22, y0 + 3.3, H5), (0, L, H5 - .22, H5 + .12), (0, L, H5 - 1.05, H5 - .85), (0, L, y0 + 2.75, y0 + 3.5)): f.box(G, x0, x1, a, b, .0, .14, wh, skip="b")
    for x in (.75, L * .52 + .55): k.win(f, x, x + 2.2, y0 + 4.05, y0 + 5.2, n=2, glass="#8fa3a8", frame="#c9cdce", sill=wh)
    k.wall(f, .45, L * .5, y0, y0 + 2.6, PL("#8f9290"), "shop", z=.03, n=3, ch=2.6, sash="silver", kind=1); k.wall(f, L * .5 + .3, L - .4, y0, y0 + 2.6, PL("#c9cfc4"), "shop", z=.03, n=2, ch=2.6, sash="white", kind=1); k.door(*f.uv(2.2, 0))
    for i in range(12): u0, u1 = .05 + (L - .1) * i / 12, .05 + (L - .1) * (i + 1) / 12; c = PL("#b8b2a2") if i % 2 else PL("#a9a394"); f.quad(D, [(u0, y0 + 2.45, 1.35), (u1, y0 + 2.45, 1.35), (u1, y0 + 3.0, .14), (u0, y0 + 3.0, .14)], c); f.quad(D, [(u0, y0 + 2.18, 1.35), (u1, y0 + 2.18, 1.35), (u1, y0 + 2.45, 1.35), (u0, y0 + 2.45, 1.35)], c)
    F0 = LineString([p2, p3]).buffer(1.); rest(k, Polygon([p2, p3, (1626.4, 308.6), (1619.6, 307.2)]), lambda a, b: F0.contains(LineString([a, b])), H5, M("#c9c6bd", "stucco"))
    # ④ 4713: 갈색 벽돌 긴 이층 — 행복공작소 · 머리방 · 아벨서점 · 책방
    f, L = k.fr(p4, p5); y0 = g(f, 0, L); H6 = y0 + 7.1; br, dk = M("#8f6647", "brick"), M("#5b4335", "stucco"); dA, dB, dH = RM.DOORA; k.wall(f, 0, dA, y0 - 1, H6, br); k.wall(f, dB, L, y0 - 1, H6, br); k.wall(f, dA, dB, y0 + dH, H6, br); k.wall(f, dA, dB, y0 - 1, y0 - .06, br); f.box(G, 0, L, H6 - .95, H6 - .74, .0, .16, dk, skip="b"); f.box(G, -.02, L + .02, H6 - .1, H6 + .16, -.22, .12, M("#a39c8e", "stone"), skip="d"); f.box(G, .0, .22, H6 - .95, H6, .0, .12, dk, skip="b")
    for i, x in enumerate((.35, 2.0, 3.75, 5.6, 8.35, 10.35, 11.9, 13.3)): w = .62 if i == 0 else .95; k.win(f, x, x + w, y0 + 4.0, y0 + 5.45, n=1, glass="#3f5a60" if i < 4 else "#d2d3cc", frame="#2c2a28", mid=.24)
    f.box(G, -.3, 8.0, y0 + 2.62, y0 + 3.05, .0, .95, M("#5b4038", "stucco"), skip="b")                 # 처마띠 위 까만 장식 난간
    for x in np.arange(-.2, 8.0, .16): k.beam(f.p(x, y0 + 3.05, .88), f.p(x, y0 + 3.85, .88), .018, .018, PL("#1f1f20"))
    for y_ in (3.12, 3.85): k.beam(f.p(-.25, y0 + y_, .88), f.p(8.0, y0 + y_, .88), .035, .035, PL("#1f1f20"))
    for x in np.arange(.3, 7.9, .8): k.beam(f.p(x, y0 + 3.2, .90), f.p(x + .4, y0 + 3.75, .90), .02, .02, PL("#1f1f20")); k.beam(f.p(x + .4, y0 + 3.75, .90), f.p(x + .8, y0 + 3.2, .90), .02, .02, PL("#1f1f20"))
    k.board(f, 1.55, 4.0, y0 + 3.1, y0 + 3.85, "행복공작소", "#f2dc1e", "#4a3a18", z=.96, dep=.08, edge="#2f9a8c"); k.board(f, 5.0, 7.7, y0 + 3.12, y0 + 3.7, "머리방", "#138a7a", "#0f2f2c", z=.96, dep=.08, edge="#e6dca0")
    for i in range(6): q = f.uv(7.95, 1.2); k.cyl(q[0], q[1], .16, .16, y0 + 3.15 + i * .22, y0 + 3.37 + i * .22, PL(("#c8323c", "#f2f2ee", "#2a58b0")[i % 3]), n=9, m=D)
    for y_ in (3.05, 4.47): q = f.uv(7.95, 1.2); k.cyl(q[0], q[1], .2, .2, y0 + y_, y0 + y_ + .1, PL("#c9cdce"), n=9, m=D)
    k.wall(f, .3, 3.95, y0, y0 + 2.6, PL("#4a4038"), "shop", z=.03, n=3, ch=2.6, sash="silver", kind=5); f.box(G, 3.95, 4.3, y0 - .5, y0 + 2.6, .0, .14, M("#5b332c", "brick"), skip="b"); k.wall(f, 4.3, 7.75, y0, y0 + 2.6, PL("#cfcabc"), "shop", z=.03, n=3, ch=2.6, sash="silver", kind=6); k.door(*f.uv(2.6, 0)); k.door(*f.uv(6.0, 0))
    a0, a1 = 8.05, 11.9; f.box(G, a0, a1 + .1, y0 + 3.0, y0 + 3.72, .0, .3, M("#3d2c22", "hwood"), skip="b"); W.sign(f, (a0 + a1) / 2, y0 + 3.36, .315, 3.5, .66, "아벨서점", ("#3d2c22", "#f4f1e8"), bare=True)
    for i in range(9):                                                         # 나무 기와 처마
        u0, u1 = a0 + (a1 + .1 - a0) * i / 9, a0 + (a1 + .1 - a0) * (i + 1) / 9
        for j in range(3): f.quad(D, [(u0, y0 + 2.46 + .17 * j, 1.05 - .35 * j), (u1, y0 + 2.46 + .17 * j, 1.05 - .35 * j), (u1, y0 + 2.66 + .17 * j, .72 - .35 * j), (u0, y0 + 2.66 + .17 * j, .72 - .35 * j)], PL(("#a8a196", "#8f887c", "#b5afa3")[(i + j) % 3]))
    f.box(D, a0, a1 + .1, y0 + 2.36, y0 + 2.48, .98, 1.08, PL("#c9cdd2")); k.wall(f, a0 + .05, dA - .06, y0, y0 + 2.6, PL("#3a2a1e"), "shop", z=.03, n=3, ch=2.6, sash="wood", kind=0); [f.box(G, x - .06, x + .06, y0 - .1, y0 + dH + .08, .0, .12, M("#7a4a28", "hwood"), skip="b") for x in (dA, dB)]; f.box(G, dA - .06, dB + .06, y0 + dH, y0 + dH + .1, .0, .12, M("#7a4a28", "hwood"), skip="b"); shelf(k, f, a0 + .15, a0 + 2.5, y0 + .75, 1.6, .06, .26, rng, wood="#a85c28", rows=5)
    f.box(G, a0 + .1, a0 + 2.35, y0 + .02, y0 + .62, .1, .95, M("#b8752f", "hwood"), skip="bd"); books(k, f, a0 + .2, a0 + 2.25, y0 + .62, .25, .55, rng, h=.24); books(k, f, a0 + .2, a0 + 2.2, y0 + .62, .6, .88, rng, h=.2); [globe(k, f, x, y0 + 2.22, .8) for x in (a0 + 1.0, a0 + 3.0)]; k.door(*f.uv(a0 + 3.3, 0))
    b0 = 12.05; f.box(G, b0 - .1, L + .02, y0 + 2.75, y0 + 3.35, .0, .55, M("#b8683c", "brick"), skip="b"); k.wall(f, b0, L - .1, y0, y0 + 2.6, PL("#5d4f40"), "shop", z=.03, n=3, ch=2.6, sash="wood", kind=0); [globe(k, f, x, y0 + 2.5, .5, r=.16) for x in (b0 + .35, L - .45)]; f.box(D, b0 + .02, L - .05, y0 + 2.4, y0 + 2.7, .05, .14, M("#7a5634", "hwood"), skip="b"); W.sign(f, (b0 + L) / 2, y0 + 2.55, .15, 1.7, .24, "배다리 작은책방", ("#7a5634", "#f2ead8")); k.door(*f.uv(b0 + 1.5, 0)); W.sign(f, b0 - .22, y0 + 1.35, .2, .26, 1.7, "헌책 사고팝니다", ("#f4f2ea", "#1e1e1e"), vertical=True); f.box(D, b0 - .36, b0 - .08, y0 + .4, y0 + 2.3, .05, .19, PL("#f4f2ea"))
    for i in range(5): W.ac(D, f, 9.0 + i * .82, y0 + 3.75, .02) if i in (1, 3) else None
    F0 = LineString([p4, p5]).buffer(1.); rest(k, Polygon([p4, p5, (1643.0, 307.4), (1637.4, 306.2), (1637.0, 311.5), (1628.6, 312.0)]), lambda a, b: F0.contains(LineString([a, b])), H6, M("#8a6a52", "brick"))
    # ⑤ 4712 한미서점: 형광 노랑
    f, L = k.fr(p5, p6); y0 = g(f, 0, L); ye, yg = M("#eae01e", "stucco"), M("#d9cf1a", "stucco"); Hy, Hc = y0 + 4.75, y0 + 6.2; k.wall(f, 0, L, y0 - 1, Hy, ye); k.wall(f, .05, L - .05, Hy, Hc, M("#8f9499", "rib"), z=-.12); f.box(G, -.05, L + .05, Hc - .04, Hc + .06, -.4, .05, PL("#6d7276"))
    P_ = (.05, 2.75, 5.95, L - .42)
    for x in P_: f.box(G, x, x + .42, y0 - .6, Hy + .06, .0, .22, ye, skip="b")
    f.box(G, 0, L, y0 + 2.62, y0 + 2.88, .0, .46, ye, skip="b"); f.box(G, 0, L, Hy - .08, Hy + .06, -.1, .12, yg, skip="b"); f.box(D, .5, L - .5, y0 + 2.46, y0 + 2.62, .05, .3, PL("#6d6a62"), skip="b")
    W.sign(f, 4.35, y0 + 3.98, .02, 1.5, .55, "한미서점", ("#eae01e", "#14807c"), bare=True); W.sign(f, L - 1.3, y0 + 3.02, .03, 1.1, .2, "since 1953", ("#eae01e", "#22221e"), bare=True); k.board(f, L - .33, L - .06, y0 + 1.7, y0 + 2.3, "9", "#efece0", "#6a5a48", z=.22, dep=.03)
    f.box(D, .5, 2.75, y0, y0 + 2.46, .01, .03, yg, skip="b"); k.wall(f, 1.15, 2.1, y0, y0 + 2.2, PL("#2b2f30"), "door", z=.05, n=1, ch=2.2, sash="black"); k.wall(f, 3.2, 5.95, y0, y0 + 2.46, PL("#5d574c"), "shop", z=.04, n=5, ch=2.46, sash="wood", kind=0); f.box(D, 3.2, 5.95, y0, y0 + .75, .05, .10, M("#6e675b", "wood"), skip="b"); k.door(*f.uv(4.6, 0))
    f.box(D, 6.4, L - .42, y0, y0 + 2.46, .01, .03, ye, skip="b"); k.win(f, 6.75, 8.1, y0 + 1.35, y0 + 1.95, n=3, glass="#3a464c", frame="#6b3f22"); f.box(D, 6.42, 6.95, y0, y0 + 1.05, .06, .42, M("#6e4022", "wood")); 
    for i in range(6): q = f.uv(7.15 + i * .22, .3 + (i % 2) * .16); k.cyl(q[0], q[1], .09, .11, y0 - .02, y0 + .2, PL(("#a8532f", "#7a5a48", "#c9a27a")[i % 3]), n=7, m=D); [k.beam((q[0], y0 + .2, q[1]), (q[0] + dx, y0 + .2 + hh, q[1] + dz), .05, .02, PL(("#4f8a3a", "#6aa348")[j % 2])) for j, (dx, dz, hh) in enumerate(((.10, .02, .34), (-.09, .05, .42), (.02, -.08, .5), (.05, .09, .3)))]
    f.box(D, 5.98, 6.3, y0 + 1.15, y0 + 1.5, .22, .38, PL("#c03028")); globe(k, f, 6.15, y0 + 4.5, .55, r=.22); k.beam(f.p(6.35, y0 + 4.75, .1), f.p(6.15, y0 + 4.72, .55), .03, .03, PL("#22221e")); W.ac(D, f, .75, y0 + 2.9, .1)
    F0 = LineString([p5, p6]).buffer(1.); rest(k, Polygon([p5, p6, (1652.0, 312.0), (1643.6, 310.8)]), lambda a, b: F0.contains(LineString([a, b])), Hc - .3, M("#9aa0a4", "rib"), win=False, roof=M("#8f9499", "rib"))
    # ⑥ 4711 삼성서림: 회색 화강석과 물결 처마
    f, L = k.fr(p6, p7); y0 = g(f, 0, L); gr = M("#bdbdba", "panel"); Hs = y0 + 7.0; k.wall(f, 0, L, y0 - 1, Hs, gr); N = 20; wave = lambda t: Hs + .1 + 1.35 * math.exp(-((t - .5) / .2) ** 2)
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N; x0, x1 = L * t0, L * t1; G.quad(f.p(x0, Hs, 0), f.p(x1, Hs, 0), f.p(x1, wave(t1), 0), f.p(x0, wave(t0), 0), gr); G.quad(f.p(x1, Hs, -.35), f.p(x0, Hs, -.35), f.p(x0, wave(t0), -.35), f.p(x1, wave(t1), -.35), gr)
        q = [(x0, wave(t0) - .02), (x1, wave(t1) - .02)]; k.beam(f.p(q[0][0], q[0][1], -.05), f.p(q[1][0], q[1][1], -.05), .62, .22, M("#a9977c", "stone"), G); k.beam(f.p(q[0][0], q[0][1] - .2, .0), f.p(q[1][0], q[1][1] - .2, .0), .30, .16, M("#bfae92", "stone"), G)
    q = f.p(L * .56, Hs - .35, .06); k.W.disc(D, f, L * .56, Hs - .35, .07, .52, PL("#5f7f9a"), n=18); k.W.disc(D, f, L * .56, Hs - .35, .085, .44, PL("#f2f2ee"), n=18); k.beam(f.p(L * .56, Hs - .35, .10), f.p(L * .56 - .2, Hs - .12, .10), .035, .02, PL("#22262a")); k.beam(f.p(L * .56, Hs - .35, .10), f.p(L * .56 + .28, Hs - .52, .10), .03, .02, PL("#22262a")); k.W.disc(D, f, L * .52, Hs + .72, .07, .26, PL("#55595c"), n=14)
    for x0, x1 in ((1.05, 4.1), (5.0, 7.5), (8.3, 10.1)): k.win(f, x0, min(x1, L - .5), y0 + 4.3, y0 + 5.9, n=3 if x1 < 5 else 2, glass="#2f4f72", frame="#7a5a44")
    for i, c in enumerate("삼성서림"): W.sign(f, 2.0 + i * 2.05, y0 + 3.42, .05, .82, .82, c, ("#b9b8b2", "#2a58a8"), bare=True)
    f.box(G, .9, 4.1, y0 + .55, y0 + 2.7, .0, .12, M("#a8703c", "hwood"), skip="b"); f.box(G, .9, 4.1, y0 - .5, y0 + .55, .0, .2, gr, skip="b")
    for x, y_, w, h_, c in ((1.1, 1.5, .8, 1.0, "#3f6a44"), (2.1, 1.75, .7, .75, "#d8cfb8"), (3.0, 1.9, .9, .6, "#e2ddd0"), (2.2, .75, 1.0, .6, "#dfe6ea"), (3.4, .8, .5, .9, "#f0ece0"), (1.2, .7, .7, .6, "#c9a878")): f.box(D, x, x + w, y0 + y_, y0 + y_ + h_, .12, .135, PL(c), skip="b")
    k.wall(f, 4.95, 7.35, y0, y0 + 2.6, M("#b9bcbc", "plain"), "shutter", z=.03, n=1, ch=2.6)
    for (xa, ya, xb, yb, w) in ((6.2, .1, 6.1, 1.3, .16), (6.1, 1.3, 5.6, 1.9, .09), (6.1, 1.2, 6.7, 2.0, .09), (5.8, 1.65, 5.4, 1.75, .05), (6.5, 1.75, 6.95, 1.8, .05), (6.05, 1.5, 6.1, 2.2, .06)): k.beam(f.p(xa, y0 + ya, .06), f.p(xb, y0 + yb, .06), w, .02, PL("#4d5a50"))
    k.wall(f, 8.2, L - .5, y0, y0 + 2.6, PL("#2f3a3a"), "shop", z=.03, n=2, ch=2.6, sash="silver", kind=0); f.box(D, 8.1, L - .4, y0 + 2.6, y0 + 2.85, .0, .25, PL("#a8453a"), skip="b"); k.door(*f.uv(9.2, 0))
    F0 = LineString([p6, p7]).buffer(1.); rest(k, Polygon([p6, p7, (1662.0, 308.8), (1653.2, 308.2)]), lambda a, b: F0.contains(LineString([a, b])), Hs, M("#b9b7b0", "stucco"))
    # 길가 물건: 빨간 자전거, 화분, 빨간 소화전
    f, L = k.fr(p0, p1); W.bicycle(*f.uv(4.7, 1.0), hf(*f.uv(4.7, 1.0)), f.yaw(), "#c0302c"); f2, L2 = k.fr(p5, p6); W.bicycle(*f2.uv(1.6, .9), hf(*f2.uv(1.6, .9)), f2.yaw(), "#e6e6e2")
    x, z = f2.uv(11.2, 3.6); y = hf(x, z); k.cyl(x, z, .15, .15, y, y + .5, PL("#c83028"), n=9); k.cyl(x, z, .19, .08, y + .5, y + .72, PL("#c83028"), n=9); k.beam((x - .26, y + .36, z), (x + .26, y + .36, z), .13, .13, PL("#c83028"))

# ── 4. 창영초등학교 ─────────────────────────────────────────────────────────────────
def school(k, S):
    """옛 교사(1924)는 지도 모형의 벽돌·창·현관을 그대로 쓰고, 땅·담·문·축대는 거리 사진대로 새로 만들어요"""
    import make_changyeong_school as Q; W, hf, G, D = k.W, k.hf, k.G, k.D; tr = S.trees
    at = lambda x, z: sg(x, z)
    def leafy(m, x, z, y0, h, rng, kind="leaf"): p = at(x, z); tr.append((p[0], PLAY + y0, p[1], float(h), "cherry" if kind == "cherry" else "zelkova"))
    def pine(m, x, z, y0, h, rng, props=True, seg=6): p = at(x, z); tr.append((p[0], PLAY + y0, p[1], float(h) * .92, "oldpine"))
    def shrub(m, x, z, y0, r, rng): p = at(x, z); from glbkit import bush_mark; bush_mark(G, p[0], PLAY + y0 + r * .5, p[1], r)
    old = Q.leafy_tree, Q.cloud_pine, Q.shrub; Q.leafy_tree, Q.cloud_pine, Q.shrub = leafy, pine, shrub; m = Q.GMesh(); rng = np.random.default_rng(1924); brk, chm = Q.bricks, Q.chimney; WR = (1.78, 3.75, 5.60, 7.45); WA = (3.80, 5.65, 7.55); w_ = 1.28; wy = (Q.B + 5.72, Q.B + 7.98); cuts_ = [(a - w_ / 2, a + w_ / 2, *wy) for a in WR] + [(a - w_ / 2 - .23, a + w_ / 2 + .23, Q.B + 1.42, Q.B + 2.95 + w_ / 2 + .23) for a in WA] + [(.95, 2.65, Q.B + .1, Q.B + 1.95)]
    def bricks_(m, F, a0, a1, y0, y1, cuts=(), seed=0, **kw): brk(m, F, a0, a1, y0, y1, cuts=cuts_ if seed == 10 and a1 - a0 > 10 else cuts, seed=seed, **({**kw, "size": None} if seed == 10 else kw))
    Q.bricks = bricks_; Q.chimney = lambda m, x, z, y0, y1, seed: None if x < -40 else chm(m, x, z, y0, y1, seed); Q.building(m); Q.bricks, Q.chimney = brk, chm; Fw = Q.Face(Q.V(-Q.HL, 0, -Q.HD), (0, 0, 1), (-1, 0, 0))      # 서쪽 끝 벽: 거리 사진대로 창 넷·아치 창 셋·갈색 나무문·바깥 굴뚝
    for j_, a in enumerate(WR): Q.win_rect(m, Fw, a, *wy, 60 + j_, w=w_)
    for j_, a in enumerate(WA): Q.win_arch(m, Fw, a, Q.B + 1.42, Q.B + 2.95, 70 + j_, w=w_)
    Q.reveal(m, Fw, [(.95, Q.B + .1), (.95, Q.B + 1.95), (2.65, Q.B + 1.95), (2.65, Q.B + .1)], .16, Q.C["reveal"]); m.quad(Fw.P(.95, Q.B + .1, -.16), Fw.P(2.65, Q.B + .1, -.16), Fw.P(2.65, Q.B + 1.95, -.16), Fw.P(.95, Q.B + 1.95, -.16), Q.C["door2"]); Q.slab(m, Fw, 1.78, 1.82, Q.B + .1, Q.B + 1.95, -.16, -.13, Q.C["door3"])
    for (p_, q_, d_) in (((8.45, 0), (10.05, 0), .42),):                      # 굴뚝: 벽에서 도톰하게 나와 지붕 위까지, 꼭대기는 벌어지고 돌띠
        Yc = Q.E + 2.5
        for a0, a1, y0, y1, dd in ((8.45, 10.05, 0, Yc, .42), (8.33, 10.17, Yc, Yc + .5, .54), (8.45, 10.05, Yc + .5, Yc + .95, .42)):
            o_ = Fw.P(a0, 0, dd); L_ = a1 - a0; Q.bricks(m, Q.Face(o_, (0, 0, 1), (-1, 0, 0)), 0, L_, y0, y1, seed=80); bk = dd if y1 < Q.E else dd
            for a_, s__ in ((a0, -1), (a1, 1)): Q.bricks(m, Q.Face(Fw.P(a_, 0, 0) if s__ < 0 else Fw.P(a_, 0, dd), (-1, 0, 0) if s__ < 0 else (1, 0, 0), (0, 0, s__)), 0, dd, y0, y1, seed=81)
            if y1 > Q.E: Q.bricks(m, Q.Face(Fw.P(a1, 0, -.5), (0, 0, -1), (1, 0, 0)), 0, L_, max(y0, Q.E - .5), y1, seed=82); [Q.bricks(m, Q.Face(Fw.P(a_, 0, -.5) if s__ < 0 else Fw.P(a_, 0, 0), (-1, 0, 0) if s__ < 0 else (1, 0, 0), (0, 0, s__)), 0, .5, max(y0, Q.E - .5), y1, seed=83) for a_, s__ in ((a0, -1), (a1, 1))]
        Q.slab(m, Fw, 8.30, 10.20, Yc - .12, Yc, -.55, .58, Q.C["stone"]); Q.slab(m, Fw, 8.36, 10.14, Yc + .95, Yc + 1.07, -.56, .5, Q.C["cement"])
    Q.terrace(m, rng); Q.garden(m, rng); Q.leafy_tree, Q.cloud_pine, Q.shrub = old
    asph = [np.array(Q.C[c][:3]) for c in ("asph", "asph2")]; b = len(G.p)
    for p in m.p: q = at(p[0], p[2]); G.p.append(V(q[0], p[1] + PLAY, q[1]))
    for c in m.c: c3 = np.array(c[:3], float); G.c.append(M([float(v) for v in c3], "asph2" if min(np.abs(c3 - a).max() for a in asph) < .035 else "turf" if c3[1] > c3[0] * 1.12 and c3[1] > c3[2] * 1.3 and c3[1] < .7 else "plain"))
    G.i += [b + j for j in m.i]
    # 모래 운동장과 나머지 마당(축대 앞 길 → 정문)
    rim = S.yard; ter = Polygon([sg(-50.5, -7.25), sg(48.5, -7.25), sg(48.5, 21.0), sg(-43.3, 21.0)]).buffer(.02); lowy = rim.difference(ter); gate = np.array([1840.6, 425.5]); sand = Polygon([sg(-31.9, 25.5), sg(48.5, 25.5), (1918, 462), (1918, 489), (1907, 496), (1889, 498), (1865, 493), (1838, 481.5), (1834, 474), (1839, 452), (1846, 436), (1853, 434), (1857, 431)]).buffer(0).intersection(lowy.buffer(-.3))
    road = Polygon([(1840.4, 428.5), (1842.6, 420.0), sg(-43.3, 9.0), sg(-43.3, 14.4), (1852, 420), (1849.5, 430)]).buffer(1.2).intersection(lowy); sand = sand.difference(road)
    def yh(x, z):                                                               # 정문 길은 문턱(길 높이)에서 축대 위로 비스듬히 올라가요
        d = math.hypot(x - gate[0], z - gate[1]); q = np.array([x, z]) - S0_; s_, t_ = float(q @ SU), float(q @ SN); r_ = road.contains(Point(x, z)) if False else 0
        up = float(sstep(26, 5, math.hypot(x - sg(-43.3, 11.7)[0], z - sg(-43.3, 11.7)[1]))) if road.buffer(.4).contains(Point(x, z)) else 0.0; dn = float(sstep(9, 0, d)); return (PLAY + .02) * (1 - dn) + (hf(*gate) + .05) * dn + up * 1.8 * (1 - dn)
    def tiles(P, col, st=3.0):
        for x in np.arange(math.floor(P.bounds[0]), P.bounds[2], st):
            for z in np.arange(math.floor(P.bounds[1]), P.bounds[3], st): k.flat(P.intersection(sbox(x, z, x + st, z + st)), 0, col(x, z) if callable(col) else col, hf=yh)
    tiles(sand, lambda x, z: M(tuple(float(v) for v in Q.sand_col(x * .6, z * .6)[:3]), "plain")); tiles(road, M("#6f7072", "asph2")); tiles(lowy.difference(unary_union([sand, road]).buffer(.01)), M("#7f8f52", "turf"))
    retaining(k, S, yh); gym(k, S)
def retaining(k, S, yh):
    """학교 둘레: 남서 모퉁이 지붕 있는 보도와 축대, 초록 철망, 정문 돌기둥, 붉은 벽돌 담과 노란 울타리"""
    W, hf, G, D = k.W, k.hf, k.G, k.D; wh, gy, brick, cope, green, gran = M("#dcd9d0", "stucco"), M("#8e9194", "stucco"), M("#a3503a", "brick"), M("#b5644c", "brick"), PL("#2f9a6a"), M("#b3aca0", "rubble")
    # 바깥 선: 정문 남쪽 → 남서 모퉁이 → 우각로
    west = [(1841.2, 431.5), (1836.6, 450.0), (1832.4, 465.0), (1829.6, 475.0)]; south = [(1829.6, 475.0), (1835.0, 482.2), (1864.0, 494.4), (1889.0, 499.6), (1907.0, 497.4), (1919.0, 490.5)]; y1 = PLAY + .12
    def along(L, step): l = LineString(L); n = max(1, int(round(l.length / step))); return [(np.array(l.interpolate(l.length * i / n).coords[0]), np.array(l.interpolate(l.length * (i + 1) / n).coords[0]), l.length * i / n) for i in range(n)]
    def out(a, b, s_): f, L = k.fr(a, b); c = Point(f.uv(L / 2, .8)); return (f, L) if not S.yard.contains(c) else k.fr(b, a)
    def mesh_fence(f, L, y, h=4.0):
        f.box(D, -.05, .05, y, y + h, -.32, -.22, green); [f.box(D, 0, L, y + h_, y + h_ + .05, -.29, -.25, green) for h_ in (.05, h / 2, h - .05)]
        for x in np.arange(.18, L, .24): f.box(D, x - .009, x + .009, y, y + h, -.275, -.257, green, skip="tb")
        for y_ in np.arange(.4, h, .4): f.box(D, 0, L, y + y_ - .008, y + y_ + .008, -.275, -.257, green, skip="tb")
    cum = 0.0
    for a, b, s_ in along(west, 2.6):                                          # 서쪽: 위쪽은 막돌 축대, 아래로 갈수록 처마처럼 내민 흰 콘크리트
        f, L = out(a, b, 0); g = min(hf(*f.uv(0, .4)), hf(*f.uv(L, .4))); hang = s_ > 14
        if not hang: f.box(G, 0, L, g - .6, y1, -.6, .0, gran, skip="bd"); f.box(G, 0, L, y1 - .02, y1 + .16, -.5, .08, wh, skip="b")
        else: f.box(G, 0, L, y1 - 1.35, y1 + .16, -.5, .0, wh, skip="b"); f.box(D, 0, L, y1 - .75, y1 - .42, .0, .015, gy, skip="b"); f.box(G, 0, L, y1 - 1.40, y1 - 1.30, -3.0, .0, shade(wh, .12), skip="b"); f.box(G, 0, L, g - .8, y1 - 1.3, -3.2, -3.0, M("#a7a2a4", "stucco"), skip="bd"); c0 = f.p(0, 0, 0); 
        if hang:                                                                # 들어간 보도 바닥, 세모 무늬 벽, 옛 사진 자리(빈 갈색 판)
            G.quad(f.p(0, hf(*f.uv(0, .2)) + .03, .0), f.p(L, hf(*f.uv(L, .2)) + .03, .0), f.p(L, hf(*f.uv(L, .2)) + .03, -3.0), f.p(0, hf(*f.uv(0, .2)) + .03, -3.0), M("#b5b1a6", "slab")); i = int(s_ / 2.6); cc = PL(("#8b878c", "#d9d3a8", "#6f6b70", "#c4c0b8")[i % 4]); f.quad(D, [(0, g + .1, -2.985), (L, g + .1, -2.985), (L if i % 2 else 0, y1 - 1.45, -2.985), (L if i % 2 else 0, y1 - 1.45, -2.985)], cc)
            if i % 2 == 0: f.box(D, .5, L - .5, g + 1.25, g + 2.25, -2.99, -2.93, PL("#4a3a2e"), skip="b"); f.box(D, .58, L - .58, g + 1.55, g + 2.19, -2.93, -2.925, PL("#8d8a82"), skip="b"); f.box(D, .58, L - .58, g + 1.30, g + 1.50, -2.93, -2.925, PL("#d8d2c2"), skip="b")
        mesh_fence(f, L, y1 + .14)
        if s_ > 3 and int(s_ / 2.6) % 3 == 1: q = f.uv(L / 2, -1.6); S.trees.append((q[0], PLAY, q[1], 5.6, "zelkova"))
    # 가운데 흰 기둥(처마 받침)과 모퉁이
    for a, b, s_ in along(south, 2.8):
        f, L = out(a, b, 0); g = min(hf(*f.uv(0, .4)), hf(*f.uv(L, .4))); f.box(G, 0, L, g - .6, y1 - .4, -.6, .0, M("#cbbfa6", "ashlar"), skip="bd"); f.box(G, 0, L, y1 - .42, y1 + .02, -.62, .06, M("#bdb096", "stone"), skip="b"); mesh_fence(f, L, y1, 5.0)
        from glbkit import bush_mark
        for x in np.arange(.5, L, 1.0): q = f.uv(x, -.75); bush_mark(G, q[0], y1 + .5, q[1], .85)
        rng = np.random.default_rng(int(s_ * 10) + 3); ivy(k, f, .1, L - .1, y1 - 1.7, y1 + .1, rng)
    # 정문: 큰 화강석 토막 기둥
    f, L = k.fr((1842.8, 418.2), (1840.9, 431.2)); f, L = (f, L) if not S.yard.contains(Point(f.uv(L / 2, 1.0))) else k.fr((1840.9, 431.2), (1842.8, 418.2)); st, st2 = M("#c4beb2", "ashlar"), M("#a9a397", "stone"); lx = 0 if f.uv(0, 0)[1] > 425 else 1
    def pillar(x, w, h, plaque=None):
        g = hf(*f.uv(x, 0)); f.box(G, x - w / 2, x + w / 2, g - .4, g + h, -w / 2, w / 2, st); f.box(G, x - w / 2 - .12, x + w / 2 + .12, g + h, g + h + .32, -w / 2 - .12, w / 2 + .12, st2); f.box(G, x - w / 2 - .06, x + w / 2 + .06, g - .4, g + .35, -w / 2 - .06, w / 2 + .06, st2)
        if plaque: k.board(f, x - .55, x + .55, g + 1.35, g + 1.8, plaque, "#1f6a50", "#f2f2ea", z=w / 2, dep=.05)
    south_x = 0.8 if lx == 0 else L - .8; other = L - .8 if lx == 0 else .8; s1 = 1 if lx == 0 else -1
    pillar(south_x, 1.5, 2.15, "인천창영초등학교"); pillar(south_x + s1 * 2.3, 1.35, 2.05); pillar(other, 1.5, 1.75); bar = south_x + s1 * 1.15
    # 두 기둥 사이 둥근 쇠살 쪽문, 안쪽 경비실(밤색 나무벽·흰 창·청록 차양·연한 모임지붕)
    g = hf(*f.uv(bar, .3)); f.box(D, bar - .36, bar + .36, g + .1, g + 1.55, -.05, .0, PL("#22302c"), skip="b")
    for i in range(7): xx = bar - .33 + i * .11; f.box(D, xx - .012, xx + .012, g + .1, g + 1.35 + .2 * math.sin(math.pi * i / 6), .0, .025, PL("#aeb4b4"), skip="b")
    for h_ in (.25, .8, 1.3): f.box(D, bar - .36, bar + .36, g + h_, g + h_ + .03, .0, .03, PL("#aeb4b4"), skip="b")
    bz = -2.6; bx = south_x - s1 * 2.4; g = hf(*f.uv(bx, bz)); wd_, roof_ = M("#6b4a36", "wood"), M("#dfe3e2", "rib"); f.box(G, bx - 1.35, bx + 1.35, g - .2, g + 2.35, bz - 1.1, bz + 1.1, wd_, skip="b"); W.raster.append(([f.uv(bx - 1.35, bz - 1.1), f.uv(bx + 1.35, bz - 1.1), f.uv(bx + 1.35, bz + 1.1), f.uv(bx - 1.35, bz + 1.1)], g + 2.35))
    f.box(D, bx - 1.0, bx + .7, g + 1.05, g + 1.75, bz + 1.1, bz + 1.13, PL("#e9ecec"), skip="b"); f.box(D, bx - .94, bx + .64, g + 1.11, g + 1.69, bz + 1.13, bz + 1.135, PL("#5a7078"), skip="b"); f.box(D, bx - .2, bx - .14, g + 1.05, g + 1.75, bz + 1.13, bz + 1.15, PL("#e9ecec"), skip="b"); W.sign(f, bx, g + 2.12, bz + 1.12, 2.3, .26, "인천창영초등학교", ("#3a2a20", "#efe6c8"))
    q = [f.p(bx - 1.5, g + 2.0, bz + 1.1), f.p(bx + 1.5, g + 2.0, bz + 1.1), f.p(bx + 1.5, g + 1.86, bz + 1.95), f.p(bx - 1.5, g + 1.86, bz + 1.95)]; G.quad(*q, PL("#2f9a94")); G.quad(*q[::-1], PL("#27807b"))
    c_ = [(bx - 1.6, bz - 1.35), (bx + 1.6, bz - 1.35), (bx + 1.6, bz + 1.35), (bx - 1.6, bz + 1.35)]; tp = f.p(bx, g + 3.05, bz)
    for i in range(4): a_, b_ = f.p(c_[i][0], g + 2.35, c_[i][1]), f.p(c_[(i + 1) % 4][0], g + 2.35, c_[(i + 1) % 4][1]); G.tri(a_, b_, tp, roof_); G.tri(b_, a_, tp, roof_)
    f.box(D, bx - 1.6, bx + 1.6, g + 2.27, g + 2.37, bz - 1.35, bz + 1.35, PL("#c8cdcc"), skip="")
    # 운동장 서쪽의 높은 그물: 초록 쇠기둥(약 14 m)과 청록 그물(거리 사진 각도로 어림한 자리)
    gp, gn = PL("#2f9a78"), PL("#3f8f92"); NP = [(1851.0, 426.0), (1844.6, 438.0), (1840.7, 445.3), (1837.6, 453.0), (1834.0, 462.0), (1830.0, 471.0)]
    for x, z in NP: g = hf(x, z); k.cyl(x, z, .13, .09, g - .3, g + 13.6, gp, n=8, m=G); W.fences.append([x, z, .2, round(g - 1, 2), round(g + 3, 2)])
    for (x0, z0), (x1, z1) in zip(NP[1:], NP[2:]):
        g = max(hf(x0, z0), hf(x1, z1)); g = max(g, PLAY); L_ = math.hypot(x1 - x0, z1 - z0)
        for h_ in np.arange(4.9, 13.5, .86): k.beam((x0, g + h_, z0), (x1, g + h_, z1), .014, .014, gn)
        for u in np.arange(.5, L_, .86): k.beam((x0 + (x1 - x0) * u / L_, g + 4.9, z0 + (z1 - z0) * u / L_), (x0 + (x1 - x0) * u / L_, g + 13.4, z0 + (z1 - z0) * u / L_), .012, .012, gn)
    for i in range(5): a_ = (1836.9 + i * .55, 426.0 + i * .12); decal(k, LineString([a_, (a_[0] - 1.3, a_[1] + 2.6)]).buffer(.09, cap_style=2), PL("#e2c25a"), lift=.05, st=3.0)
    # 길 건너 인형극장 집: 남쪽 벽은 붉은 분홍 칠, 그 앞에 꽃을 그린 하늘색 단층
    a_, b_ = (1830.3, 407.8), (1836.9, 410.3); f2, L2 = k.fr(a_, b_); f2 = f2 if f2.n[1] > 0 else k.fr(b_, a_)[0]; g = max(hf(*a_), hf(*b_)); pk, bl_ = PL("#d8455c"), M("#7cc3dc", "stucco"); f2.box(D, 0, L2, g - .4, g + 6.3, .0, .05, pk, skip="b")
    for x in (L2 * .36, L2 * .72): f2.box(D, x - .42, x + .42, g + 3.9, g + 4.5, .05, .08, PL("#8e2430"), skip="b"); f2.box(D, x - .34, x + .34, g + 3.97, g + 4.43, .08, .09, PL("#dfe6e8"), skip="b")
    f2.box(G, .2, L2 - .8, g - .5, g + 2.5, .05, 2.3, bl_, skip="b"); f2.box(G, .1, L2 - .7, g + 2.5, g + 2.6, .05, 2.45, PL("#5aa6c4"), skip=""); W.raster.append(([f2.uv(.2, 0), f2.uv(L2 - .8, 0), f2.uv(L2 - .8, 2.3), f2.uv(.2, 2.3)], g + 2.6)); rng = np.random.default_rng(15)
    for _ in range(16): x, h_ = rng.uniform(.5, L2 - 1.1), rng.uniform(.25, 1.15); c = PL(("#e8574c", "#f2c230", "#e88ab0", "#ffffff")[int(rng.integers(4))]); f2.box(D, x - .012, x + .012, g, g + h_, 2.3, 2.31, PL("#4f8f4a"), skip="b"); W.disc(D, f2, x, g + h_, 2.32, rng.uniform(.07, .13), c, n=8)
    # 붉은 벽돌 담: 정문 북쪽 → 강당 앞 (길을 따라 오르며 층층이)
    wl = [(1843.0, 416.0), (1845.2, 401.5), (1848.9, 383.5), (1849.6, 376.0), (1847.9, 366.8), (1860.0, 340.0)]
    for a, b, s_ in along(wl, 4.8):
        f, L = k.fr(a, b); f = f if (f.n @ np.array([-1, 0.])) > 0 else k.fr(b, a)[0]; g = min(hf(*f.uv(0, .3)), hf(*f.uv(L, .3))); gt = max(hf(*f.uv(0, .3)), hf(*f.uv(L, .3))); yt = gt + 1.75; f.box(G, 0, L, g - .6, yt, -.24, .0, brick, skip="d"); f.box(G, -.02, L + .02, yt, yt + .13, -.28, .05, cope); f.box(G, -.26, .26, g - .6, yt + .28, -.38, .10, brick, skip="d"); f.box(G, -.30, .30, yt + .28, yt + .38, -.42, .14, cope)
        if s_ < 26: [f.box(D, x, x + .42, gt + .95, gt + 1.32, .0, .03, M("#cfc8b8", "stone"), skip="b") for x in (1.2, 3.2)]
    # 보도 앞 노란 철 울타리 (동그라미와 아이들)
    yl, og, lg = PL("#e8cf2a"), PL("#d8703a"), PL("#8fc79a"); yf = [(1838.6, 408.0), (1841.6, 394.0), (1845.0, 378.0), (1845.6, 369.0)]; yf2 = [(1833.8, 440.0), (1829.6, 455.0), (1825.4, 470.0)]
    for line in (yf, yf2):
        for a, b, s_ in along(line, 2.4):
            f, L = k.fr(a, b); f = f if (f.n @ np.array([-1, 0.])) > 0 else k.fr(b, a)[0]; g0_, g1_ = hf(*f.uv(0, 0)), hf(*f.uv(L, 0)); i = int(round(s_ / 2.4)); Y = lambda x, h: (g0_ * (1 - x / L) + g1_ * x / L) + h; c = og if i % 3 == 0 else yl; f.box(G, -.06, .06, g0_ - .1, g0_ + 1.12, -.06, .06, yl); f.box(D, -.085, .085, g0_ + 1.12, g0_ + 1.2, -.085, .085, yl)
            for h_ in (.28, .52, .8): k.beam(f.p(.06, Y(.06, h_), 0), f.p(L - .06, Y(L - .06, h_), 0), .035, .035, c)
            if i % 3 == 0: f.box(D, .5, L - .5, Y(L / 2, .22), Y(L / 2, .74), .02, .04, PL("#d8703a")); W.sign(f, L / 2, Y(L / 2, .48), .046, L - 1.15, .44, "인천의 3·1 운동 발상지", ("#d8703a", "#ffffff"))
            elif i % 3 == 1: f.quad(D, [(.12, Y(.12, .1), .02), (1.0, Y(1.0, .1), .02), (1.0, Y(1.0, .5), .02), (.12, Y(.12, .95), .02)], lg); f.quad(D, [(.5, Y(.5, .1), .025), (1.3, Y(1.3, .1), .025), (1.0, Y(1.0, .45), .025), (.7, Y(.7, .5), .025)], yl)
            else:
                for j, x in enumerate((.55, .95, 1.4, 1.85)): c2 = PL(("#3f7fc0", "#c8303a", "#3f7fc0", "#8fc79a")[j]); f.box(D, x - .07, x + .07, Y(x, .12), Y(x, .42), .02, .04, c2); W.disc(D, f, x, Y(x, .52), .04, .08, PL("#e8c8a0"), n=9)
            for j, x in enumerate((.35, 1.2, 2.05)): W.disc(D, f, x, Y(x, .95), .03, .15, PL(("#c8242c", "#8fd0a0", "#2f5aa8")[(j + i) % 3]), n=12)
def gym(k, S):
    """행복드림관(강당): 흰 콘크리트 뼈대에 벽돌을 채운 벽, 낮은 흰 박공지붕, 파란 간판"""
    W, hf, G, D = k.W, k.hf, k.G, k.D; P = [(1864.7, 340.7), (1853.2, 367.6), (1867.4, 374.0), (1879.1, 346.9)]; wh, br = M("#e6e6e0", "stucco"), M("#a3543c", "brick"); g0 = max(hf(*p) for p in P) + .1; H = g0 + 6.4; r = ring_cw(Polygon(P))
    ridge = None
    for i in range(4):
        a, b = r[i], r[(i + 1) % 4]; f, L = k.fr(a, b); yb = min(hf(*a), hf(*b)) - .6; k.wall(f, 0, L, yb, H, br); n = max(2, int(round(L / 4.6)))
        for j in range(n + 1): x = L * j / n; f.box(G, max(0, x - .25), min(L, x + .25), yb, H, .0, .22, wh, skip="b")
        for y_, h_ in ((g0 + 2.9, .45), (H - .5, .5), (g0 - .2, .4)): f.box(G, 0, L, y_, y_ + h_, .0, .20, wh, skip="b")
        for j in range(n): x0, x1 = L * j / n + .7, L * (j + 1) / n - .7; k.win(f, x0, x1, g0 + 1.2, g0 + 2.6, n=2, glass="#4a5a62", frame="#c9cdce") if L > 20 else None; k.win(f, x0, x1, H - 1.7, H - .8, n=3, glass="#4a5a62", frame="#c9cdce") if L > 20 else None
        if L < 20: top = V(*[(f.p(0, 0, 0)[q] + f.p(L, 0, 0)[q]) / 2 for q in (0, 1, 2)]); top[1] = H + 2.6; G.tri(f.p(0, H, 0), f.p(L, H, 0), top, wh); ridge = (ridge or []) + [(f, L, top)]
    f0, L0, t0 = ridge[0]; f1, L1, t1 = ridge[1]; rib = M("#dfe2e2", "rib"); o0, o1 = f0.n * .7, f1.n * .7; T0, T1 = t0 + V(o0[0], .1, o0[1]), t1 + V(o1[0], .1, o1[1])
    for a, b in ((f0.p(-.5, H - .02, .7), f1.p(L1 + .5, H - .02, .7)), (f0.p(L0 + .5, H - .02, .7), f1.p(-.5, H - .02, .7))): G.quad(a, b, T1, T0, rib) if np.cross(b - a, T1 - a)[1] > 0 else G.quad(b, a, T0, T1, rib)
    fs = min(ridge, key=lambda q: q[2][0]) if False else max(ridge, key=lambda q: q[2][2])
    f, L, _ = fs; k.board(f, L / 2 - 3.6, L / 2 + 3.6, g0 + 2.75, g0 + 3.5, "행복드림관", "#1f4fb0", "#ffffff", z=.9, dep=.2); f.box(G, L / 2 - 3.8, L / 2 + 3.8, g0 + 2.6, g0 + 2.75, .2, 1.3, wh); k.wall(f, L / 2 - 2.6, L / 2 + 2.6, g0, g0 + 2.5, PL("#23282a"), "wide", z=.24, n=4, ch=2.5, sash="black")

# ── 5. 광장과 공사터 ─────────────────────────────────────────────────────────────
def decal(k, P, col, lift=.055, st=5.0):
    """바닥 위에 얇게 덮는 무늬(땅 모양을 따라 칸마다 나눠요)"""
    for p in polys(P):
        b = p.bounds
        for x in np.arange(math.floor(b[0] / st) * st, b[2], st):
            for z in np.arange(math.floor(b[1] / st) * st, b[3], st): k.flat(p.intersection(sbox(x, z, x + st, z + st)), 0, col, hf=lambda a, c: k.hf(a, c) + lift)
def grid_lines(k, Z, O, u, st, w, col, lift=.06):
    v = np.array([-u[1], u[0]]); L = 160
    for a, b in ((u, v), (v, u)):
        for i in range(-40, 41):
            c = np.array(O) + b * st * i; l = LineString([tuple(c - a * L), tuple(c + a * L)]).intersection(Z)
            for q in ([l] if l.geom_type == "LineString" else list(getattr(l, "geoms", []))):
                if q.length < .8: continue
                n = max(1, int(q.length / 6)); P = [np.array(q.interpolate(q.length * j / n).coords[0]) for j in range(n + 1)]
                for p0, p1 in zip(P, P[1:]): d = (p1 - p0) / np.linalg.norm(p1 - p0); m = np.array([-d[1], d[0]]) * w / 2; Q = [p0 - m, p1 - m, p1 + m, p0 + m]; Q = [V(a_, k.hf(a_, b_) + lift, b_) for a_, b_ in Q]; k.G.quad(Q[3], Q[2], Q[1], Q[0], col) if (Q[1][2] - Q[0][2]) * (Q[2][0] - Q[0][0]) - (Q[1][0] - Q[0][0]) * (Q[2][2] - Q[0][2]) < 0 else k.G.quad(*Q, col)
def hedge(k, P, h, w_step=.95, kind="shrub"):
    from glbkit import bush_mark
    for p in polys(P):
        b = p.bounds
        for x in np.arange(b[0] + .3, b[2], w_step):
            for z in np.arange(b[1] + .3, b[3], w_step):
                if p.buffer(-.25).contains(Point(x, z)): bush_mark(k.G, x, k.hf(x, z) + h * .42, z, h * .75, kind)
def shelter(k, c, t, L, name=None, dark="#3a4044", W_=1.9):
    """긴 유리 버스 승강장: 짙은 틀·유리 뒷벽·납작 지붕·긴 의자"""
    G, D = k.G, k.D; t = np.array(t, float) / np.linalg.norm(t); f = Fr(np.array(c, float) - t * L / 2, t); y = max(k.hf(*f.uv(x, 0)) for x in (0, L / 2, L)) + .05; d = PL(dark)
    for x in np.arange(0, L + .1, L / max(1, round(L / 3.0))): f.box(G, x - .06, x + .06, y - .4, y + 2.6, -.06, .06, d); f.box(D, x - .05, x + .05, y + 2.5, y + 2.6, .0, W_ - .2, d)
    k.F.quad(f.uv(0, 0), f.uv(L, 0), y + .35, y + 2.35, M("#9fb8bc", "plain"), "glass", n=int(L / 1.5), ch=2.0, seed=9, sash="black"); f.box(G, -.25, L + .25, y + 2.6, y + 2.74, -.35, W_, M("#565d60", "panel")); f.box(D, 0, L, y + .3, y + .36, -.03, .03, d)
    for x in np.arange(1.0, L - 2.4, 4.2): f.box(D, x, x + 2.3, y + .42, y + .48, .25, .65, PL("#8a5a34")); [f.box(D, x + e, x + e + .06, y, y + .42, .3, .6, d) for e in (.2, 2.0)]
    if name: k.W.sign(f, L / 2, y + 2.67, W_ + .01, min(3.4, L * .4), .16, name, ("#565d60", "#ffffff"))
    r = [f.uv(0, -.1), f.uv(L, -.1), f.uv(L, .15), f.uv(0, .15)]; k.W.fences.append([round(v, 2) for v in (*f.uv(0, 0), *f.uv(L, 0))] + [-40, 60])
def twin_lamp(k, x, z, yaw, col="#3f6fa8"):
    y = k.hf(x, z); c = PL(col); k.cyl(x, z, .19, .15, y - .1, y + 1.1, c, n=10); k.cyl(x, z, .10, .07, y + 1.1, y + 8.2, c, n=8); d = np.array([math.cos(yaw), math.sin(yaw)])
    for s_, h_, l_ in ((1, 7.9, 1.7), (-1, 5.6, 1.1)): k.beam((x, y + h_, z), (x + d[0] * s_ * l_, y + h_ + .45, z + d[1] * s_ * l_), .06, .06, c); e = (x + d[0] * s_ * (l_ + .25), y + h_ + .42, z + d[1] * s_ * (l_ + .25)); k.beam((e[0] - d[0] * .3, e[1], e[2] - d[1] * .3), (e[0] + d[0] * .3, e[1], e[2] + d[1] * .3), .26, .12, PL("#c9ced2")); k.W.lamps.append([round(float(v), 2) for v in e])
def plazas(k, S, zone):
    W, hf, G, D = k.W, k.hf, k.G, k.D; u = np.array([.755, -.656]); npl = zone("npl").buffer(-.05); grid_lines(k, npl, (1290, -140), u, 2.4, .32, M("#cdbda4", "slab"))
    gpl = zone("gpl")                                                         # 회색·분홍 바둑판
    v = np.array([-u[1], u[0]])
    for i in range(-40, 41):
        for j in range(-40, 41):
            if (i + j) % 2: continue
            c = np.array([1240., -100.]) + u * 1.6 * i + v * 1.6 * j; q = Polygon([tuple(c + u * a + v * b) for a, b in ((0, 0), (1.6, 0), (1.6, 1.6), (0, 1.6))]).intersection(gpl)
            for p in polys(q): k.flat(p, 0, M("#b7948a", "slab"), hf=lambda a, b: hf(a, b) + .055)
    for q in S.emb:                                                           # 광장 바닥의 밝은 네모판: 둥근 돌림무늬
        c = q.centroid; [decal(k, c.buffer(r1).difference(c.buffer(r0)), M(cc, "slab"), .06) for r0, r1, cc in ((9.2, 9.7, "#9a9488"), (5.6, 6.0, "#b0725c"), (2.4, 2.8, "#9a9488"))]
    # 역 앞마당: 분홍·베이지 큰 판석
    spl = zone("spl"); a = np.array([.684, .73]); b = np.array([-.73, .684]); rng = np.random.default_rng(12)
    for i in range(-60, 61):
        for j in range(-60, 61):
            if rng.random() > .40: continue
            c = np.array([1200., 0.]) + a * .9 * i + b * .9 * j
            if not spl.contains(Point(c)): continue
            q = Polygon([tuple(c + a * p_ + b * q_) for p_, q_ in ((.02, .02), (.88, .02), (.88, .88), (.02, .88))]).intersection(spl); [k.flat(p, 0, M(("#d8a792", "#ddc6ae", "#c98f7a")[int(rng.integers(3))], "slab"), hf=lambda x, z: hf(x, z) + .05) for p in polys(q)]
    # 북광장 물건: 버스 승강장 둘, 증기기관차, 물결 난간, 생울타리
    shelter(k, (1262.8, -103.5), (.05, 1.0), 16.5, "동인천역 북광장"); shelter(k, (1301.0, -64.5), (-1.0, .06), 17.5, "동인천역 북광장"); hedge(k, zone("hedge"), 1.0); loco(k, DS.FS.uv(35.8, -79.5), tuple(-DS.T_)); extras_np(k)
    rd = Point(1296, -96).buffer(47).difference(Point(1272, -74).buffer(13))
    for g_ in polys(npl):
        l = g_.exterior.intersection(rd); l = [l] if l.geom_type == "LineString" else list(getattr(l, "geoms", []))
        for q in l: q.length > 5 and wave_rail(k, q.parallel_offset(.35, "left") if g_.contains(q.parallel_offset(.35, "left").interpolate(.5, normalized=True)) else q.parallel_offset(.35, "right"))
    front(k, S, zone); site(k, zone("site"))
    vl = zone("vlot"); rng = np.random.default_rng(4)
    from glbkit import bush_mark
    for g_ in polys(vl):
        b_ = g_.bounds; [bush_mark(G, x, hf(x, z), z, rng.uniform(.35, .8), "grass") for x, z in zip(rng.uniform(b_[0], b_[2], int(g_.area / 9)), rng.uniform(b_[1], b_[3], int(g_.area / 9))) if g_.buffer(-1).contains(Point(x, z))]
        fence_line(k, list(g_.exterior.simplify(1.0).coords), 2.0)
def fence_line(k, P, h=1.8, col="#6fa08a"):
    """초록 철망 울타리"""
    c = PL(col); l = LineString(P); n = max(1, int(l.length / 2.4))
    for i in range(n):
        a, b = l.interpolate(l.length * i / n).coords[0], l.interpolate(l.length * (i + 1) / n).coords[0]; ya, yb = k.hf(*a), k.hf(*b); k.beam((a[0], ya - .1, a[1]), (a[0], ya + h, a[1]), .06, .06, c)
        for e in (.12, h * .5, h - .05): k.beam((a[0], ya + e, a[1]), (b[0], yb + e, b[1]), .035, .035, c)
        for j in range(1, 10): t = j / 10; k.beam((a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + .1, a[1] + (b[1] - a[1]) * t), (a[0] + (b[0] - a[0]) * t, ya + (yb - ya) * t + h, a[1] + (b[1] - a[1]) * t), .016, .016, c)
        k.W.fences.append([round(float(v), 2) for v in (*a, *b)] + [-40, 60])
def wave_rail(k, l):
    """북광장 둘레의 은색 물결 난간"""
    s, leaf = PL("#c3c8ca"), PL("#4f9a5a"); n = max(1, int(l.length / 2.0))
    for i in range(n):
        a, b = np.array(l.interpolate(l.length * i / n).coords[0]), np.array(l.interpolate(l.length * (i + 1) / n).coords[0]); ya, yb = k.hf(*a), k.hf(*b); k.beam((a[0], ya - .1, a[1]), (a[0], ya + 1.02, a[1]), .07, .07, s)
        for h_ in (.3, .55, .8):
            P = [a + (b - a) * t for t in np.linspace(0, 1, 5)]; Y = [ya + (yb - ya) * t + h_ + .09 * math.sin(t * 2 * math.pi) for t in np.linspace(0, 1, 5)]
            for j in range(4): k.beam((P[j][0], Y[j], P[j][1]), (P[j + 1][0], Y[j + 1], P[j + 1][1]), .03, .03, s)
        k.beam((a[0], ya + 1.0, a[1]), (b[0], yb + 1.0, b[1]), .05, .05, s)
        if i % 3 == 1: m = (a + b) / 2; k.beam((m[0] - .08, (ya + yb) / 2 + .5, m[1]), (m[0] + .08, (ya + yb) / 2 + .78, m[1]), .14, .05, leaf)
        k.W.fences.append([round(float(v), 2) for v in (*a, *b)] + [-40, 60])
def loco(k, c, t):
    """북광장에 전시된 검은 증기기관차(생울타리 안, 짧은 철길 위)"""
    t = np.array(t, float) / np.linalg.norm(t); f = Fr(np.array(c, float) - t * 5.9, t); y = k.hf(*c) + .25; G, D = k.G, k.D; bk, ir, rd = PL("#1f2225"), PL("#34383b"), PL("#a8332c"); f.box(G, -.6, 12.4, y - .6, y, -1.6, 1.6, M("#8b857a", "heap"))
    for z in (-.72, .72): f.box(G, -.4, 12.2, y, y + .14, z - .04, z + .04, PL("#6d5a4c"))
    y += .14; f.box(G, .3, 11.1, y + 1.05, y + 1.35, -1.25, 1.25, bk, skip="")
    n = 14; A = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    for x0, x1, r, h_ in ((.5, 7.8, .78, 2.2), (.2, 1.5, .86, 2.2)):
        for (a, b), (c_, d) in zip(A, A[1:]): G.quad(f.p(x0, y + h_ + b * r, a * r), f.p(x0, y + h_ + d * r, c_ * r), f.p(x1, y + h_ + d * r, c_ * r), f.p(x1, y + h_ + b * r, a * r), bk); G.tri(f.p(x0, y + h_, 0), f.p(x0, y + h_ + d * r, c_ * r), f.p(x0, y + h_ + b * r, a * r), ir)
    for x, r, h_ in ((1.2, .22, 1.1), (3.5, .34, .55), (5.6, .3, .5)): q = f.uv(x, 0); k.cyl(q[0], q[1], r, r * (1.15 if x < 2 else .8), y + 2.85, y + 2.95 + h_, bk, n=10)
    f.box(G, 7.7, 10.9, y + 1.35, y + 3.7, -1.35, 1.35, bk); f.box(G, 7.4, 11.3, y + 3.7, y + 3.85, -1.55, 1.55, ir); [f.box(G, 3.2, 7.4, y + 1.35, y + 2.35, *q, bk, skip="") for q in ((-1.3, -.85), (.85, 1.3))]
    for z in (-1.36, 1.36): f.box(D, 8.2, 9.3, y + 2.4, y + 3.3, z - .01, z + .01, PL("#7d929a"), skip="")
    for x, r in ((1.9, .42), (4.1, .72), (5.9, .72), (7.7, .72), (9.8, .42)):
        for z in (-.80, .80):
            for (a, b), (c_, d) in zip(A, A[1:]): s_ = 1 if z > 0 else -1; q = [f.p(x, y + r, z + .08 * s_), f.p(x + a * r, y + r + b * r, z + .08 * s_), f.p(x + c_ * r, y + r + d * r, z + .08 * s_)]; G.tri(*(q if s_ > 0 else q[::-1]), ir); G.quad(f.p(x + a * r, y + r + b * r, z - .08), f.p(x + a * r, y + r + b * r, z + .08), f.p(x + c_ * r, y + r + d * r, z + .08), f.p(x + c_ * r, y + r + d * r, z - .08), PL("#c9c9c4"))
    for z in (-.95, .95): f.box(D, 3.9, 8.0, y + .62, y + .74, z - .03, z + .03, rd, skip="")
    P = [f.uv(-1.4, -2.7), f.uv(13.2, -2.7), f.uv(13.2, 2.7), f.uv(-1.4, 2.7)]; yb = k.hf(*c)
    for x in (-.9, 3.6, 8.2, 12.7): [f.box(G, x - .09, x + .09, yb - .3, yb + 5.0, z - .09, z + .09, PL("#5b6266")) for z in (-2.4, 2.4)]; k.beam(f.p(x, yb + 5.0, -2.6), f.p(x, yb + 5.5, 0), .12, .16, PL("#5b6266")); k.beam(f.p(x, yb + 5.5, 0), f.p(x, yb + 5.0, 2.6), .12, .16, PL("#5b6266"))
    for z0, z1 in ((-2.9, 0), (0, 2.9)): q = [f.p(-1.4, yb + (5.02 if z0 < 0 else 5.58), z0), f.p(13.2, yb + (5.02 if z0 < 0 else 5.58), z0), f.p(13.2, yb + (5.58 if z0 < 0 else 5.02), z1), f.p(-1.4, yb + (5.58 if z0 < 0 else 5.02), z1)]; G.quad(q[3], q[2], q[1], q[0], M("#8d979c", "rib")); G.quad(q[0], q[1], q[2], q[3], PL("#c9cdcf"))
    for (a, b) in zip(P, P[1:] + P[:1]):
        l = LineString([a, b]); n = max(2, int(l.length / .3)); [k.beam((q.x, yb, q.y), (q.x, yb + 1.1, q.y), .025, .025, PL("#1f2123")) for q in (l.interpolate(l.length * i / n) for i in range(n + 1))]; [k.beam((a[0], yb + h_, a[1]), (b[0], yb + h_, b[1]), .04, .04, PL("#1f2123"), G) for h_ in (.12, 1.08)]
    P = P; [k.W.fences.append([round(float(v), 2) for v in (*P[i], *P[(i + 1) % 4])] + [-40, 60]) for i in range(4)]
def extras_np(k):
    """북광장: 한옥 지붕을 얹은 큰 전광판, 중앙시장 들머리의 붉은 아치"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; f = Fr((1262.0, -95.0), np.array([.66, .75])); y = hf(1262, -95)
    for x in (-2.2, 2.2): f.box(G, x - .18, x + .18, y - .3, y + 2.2, -.18, .18, PL("#4a3f38"))
    f.box(G, -3.1, 3.1, y + 2.2, y + 5.4, -.3, .3, PL("#1b1c1f")); [f.box(D, -2.9, 2.9, y + 2.35, y + 5.25, z, z + .02, PL("#2c3642")) for z in (.3, -.32)]
    for s_ in (-1, 1): q = [f.p(-3.9, y + 5.5, s_ * 1.0), f.p(3.9, y + 5.5, s_ * 1.0), f.p(3.4, y + 6.4, 0), f.p(-3.4, y + 6.4, 0)]; G.quad(*(q if s_ > 0 else q[::-1]), M("#3a3d42", "tiles")); G.quad(*[p_ - V(0, .12, 0) for p_ in (q[::-1] if s_ > 0 else q)], PL("#6e4a36"))
    f = Fr((1296.0, -40.0), np.array([.755, -.656])); y = hf(1296, -40); red, red2 = M("#a8604c", "stucco"), PL("#c98a72"); n = 20; A = [(3.2 * math.cos(math.pi * i / n), 1.5 + 3.4 * math.sin(math.pi * i / n)) for i in range(n + 1)]; B = [(2.45 * math.cos(math.pi * i / n), 1.5 + 2.65 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        for z, o in ((.35, 1), (-.35, -1)): q = [f.p(B[i][0], y + B[i][1], z), f.p(A[i][0], y + A[i][1], z), f.p(A[i + 1][0], y + A[i + 1][1], z), f.p(B[i + 1][0], y + B[i + 1][1], z)]; G.quad(*(q if o > 0 else q[::-1]), red)
        G.quad(f.p(A[i][0], y + A[i][1], .35), f.p(A[i][0], y + A[i][1], -.35), f.p(A[i + 1][0], y + A[i + 1][1], -.35), f.p(A[i + 1][0], y + A[i + 1][1], .35), red); G.quad(f.p(B[i][0], y + B[i][1], -.35), f.p(B[i][0], y + B[i][1], .35), f.p(B[i + 1][0], y + B[i + 1][1], .35), f.p(B[i + 1][0], y + B[i + 1][1], -.35), red2)
    for x in (-2.82, 2.82): f.box(G, x - .4, x + .4, y - .3, y + 1.5, -.36, .36, red if x < 0 else PL("#5a9ac0"))
    for i in range(5): f.box(D, 2.42, 3.22, y + .1 + i * .28, y + .24 + i * .28, -.37, .37, PL("#e8c84a"), skip="")
    for i in range(9): a = math.pi * (i + .5) / 9; W.disc(D, f, 2.83 * math.cos(a), y + 1.5 + 3.03 * math.sin(a), .36, .24, red2, n=10)
    for z, bk in ((.40, False), (-.40, True)): f.box(D, -1.35, 1.35, y + 4.05, y + 4.55, min(z, z * .8), max(z, z * .8), PL("#8e4c3a"), skip=""); W.sign(f, 0, y + 4.3, z + (.02 if z > 0 else -.02), 2.6, .44, "중앙시장", ("#8e4c3a", "#ffffff"), back=bk)
def crafts(k):
    """배다리 지하도상가 들머리: 둥근 초록 유리 지붕과 돌담"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; f = Fr((1592.5, 297.5), np.array([.93, -.37])); y = hf(1592.5, 297.5); st, gr, fr_ = M("#a9a08f", "ashlar"), M("#5fae9a", "rib"), PL("#e2e6e4"); L, w = 5.6, 2.1
    for z in (-w, w): f.box(G, -L, L, y - .4, y + 1.0, z - .16, z + .16, st); f.box(G, -L - .05, L + .05, y + 1.0, y + 1.12, z - .2, z + .2, M("#c3bcae", "stone"))
    f.box(G, L - .1, L + .22, y - .4, y + 1.0, -w, w, st); n = 10; A = [(w * math.cos(math.pi * i / n), 2.15 + 1.25 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        q = [f.p(-L, y + A[i][1], A[i][0]), f.p(L, y + A[i][1], A[i][0]), f.p(L, y + A[i + 1][1], A[i + 1][0]), f.p(-L, y + A[i + 1][1], A[i + 1][0])]; G.quad(*q[::-1], gr); G.quad(*q, PL("#9fd0c2")); G.tri(f.p(L, y + 2.15, 0), f.p(L, y + A[i][1], A[i][0]), f.p(L, y + A[i + 1][1], A[i + 1][0]), PL("#8fc8b8"))
        for x in np.arange(-L, L + .1, 1.4): k.beam(f.p(x, y + A[i][1], A[i][0]), f.p(x, y + A[i + 1][1], A[i + 1][0]), .06, .06, fr_)
    for x in np.arange(-L, L + .1, 2.8): [f.box(G, x - .06, x + .06, y + 1.1, y + 2.2, z - .06, z + .06, fr_) for z in (-w, w)]
    f.quad(G, [(-L, y + .05, w - .2), (L, y + .05, w - .2), (L, y + .05, -w + .2), (-L, y + .05, -w + .2)], PL("#222528"))
    for i in range(12): f.box(D, -L + i * .4, -L + (i + 1) * .4, y + .04, y + .07 + .002 * i, -w + .2, w - .2, shade(M("#a8a59c", "step"), min(.82, i * .08)), skip="d")
    ff = Fr(f.uv(-L, 0), -f.n); f.box(D, -L - .1, -L + .02, y + 2.5, y + 3.1, -1.5, 1.5, PL("#2f6a5a"), skip=""); W.sign(Fr(f.uv(-L - .1, 0), f.n), 0, y + 2.8, .02, 2.9, .5, "배다리 지하도상가", ("#2f6a5a", "#ffffff")); W.sign(f, .5, y + .55, w + .175, 4.6, .55, "배다리 전통공예상가", ("#a9a08f", "#3a3a38")); k.W.fences.append([round(v, 2) for v in (*f.uv(-L + .5, -w), *f.uv(-L + .5, w))] + [-40, 60])
def museum(k, S):
    """배다리성냥마을박물관(옛 우체국 자리): 크림색 돌 기둥·처마가 액자처럼 두르고 사이는 붉은 벽돌, 튀어나온 크림색 입구 처마, 주황 세로 안내판, 성냥개비 화단"""
    W, hf, G, D = k.W, k.hf, k.G, k.D; f = RM.FM; L = RM.MW; y0 = max(k.high(f, 0, L, .4), k.high(f, 0, L, -5)) + .07; cr, br, dkb = M("#dcd4bf", "panel"), M("#8e5a48", "brick"), PL("#27303c"); H = y0 + 7.1; x0, x1, dh = RM.DOORM; cc = PL("#cfc6ae")
    for a, b, lo, hi in ((0, x0, y0 - 1, H - .75), (x1, L, y0 - 1, H - .75), (x0, x1, y0 + dh, H - .75), (x0, x1, y0 - 1, y0 - .05)): k.wall(f, a, b, lo, hi, br)
    f.box(G, -.12, L + .12, H - .75, H - .15, -.3, .28, cr, skip="b"); f.box(G, -.22, L + .22, H - .15, H + .12, -.3, .4, cr); f.box(G, -.12, L + .12, H + .12, H + .55, -.3, .1, cr)
    for a, b in ((-.05, .5), (4.0, 4.7), (7.9, 8.5), (L - .5, L + .05)): f.box(G, a, b, y0 - .6, H - .75, -.05, .24, cr, skip="b"); f.box(D, a - .02, b + .02, y0 + 3.55, y0 + 3.58, .24, .25, cc, skip="b")
    for a, b in ((.5, 4.0), (4.7, 7.9), (8.5, L - .5)):                           # 벽돌 칸 꼭대기의 가운데가 볼록한 선
        c_, n_ = (a + b) / 2, 14; X_ = np.linspace(a, b, n_ + 1); up = lambda x: H - 1.12 + .30 * math.exp(-((x - c_) / .42) ** 4)
        for u0, u1 in zip(X_, X_[1:]): f.quad(G, [(u0, up(u0), .06), (u1, up(u1), .06), (u1, H - .7, .06), (u0, H - .7, .06)], cr)
    for a, b, lo, hi, n in ((1.12, 3.85, 4.3, 5.75, 2), (5.15, 7.5, 4.3, 5.75, 2), (8.62, 9.35, 4.3, 5.7, 1), (9.95, 10.65, 4.3, 5.7, 1), (1.4, 3.42, .95, 2.75, 1), (8.95, 10.75, .95, 2.75, 2)):
        k.win(f, a, b, y0 + lo, y0 + hi, n=n, glass="#1f3a5c", frame="#1b1e22"); m = max(6, int((b - a) / .17))
        for i in range(m): u0 = a - .1 + (b - a + .2) * i / m; [f.box(D, u0 + .012, u0 + (b - a + .2) / m - .012, y0 + q, y0 + q + .17, .0, .035, PL("#a0694f" if i % 2 else "#7c4a3c"), skip="b") for q in (hi + .05, lo - .23)]
    f.box(G, 2.9, 9.25, y0 + 2.62, y0 + 3.52, .0, 1.35, cr, skip="b"); f.box(D, 2.9, 9.25, y0 + 2.6, y0 + 2.62, .0, 1.35, PL("#f0ead8"), skip="t")                     # 입구 처마와 이름
    W.disc(D, f, 4.42, y0 + 3.07, 1.36, .24, PL("#4a5c74"), n=8); W.disc(D, f, 4.42, y0 + 3.07, 1.365, .15, PL("#8fa3b5"), n=8); W.sign(f, 6.5, y0 + 3.07, 1.37, 3.7, .44, "배다리성냥마을박물관", ("#dcd4bf", "#3a3d42"), bare=True)
    for a, b in ((3.45, 4.6), (8.1, 8.9)): f.box(G, a, b, y0 - .5, y0 + 2.62, .24, 1.05, cr, skip="")
    for a, b in ((4.6, x0), (x1, 8.1)): k.wall(f, a, b, y0, y0 + dh, PL("#5f7f88"), "glass", z=.03, n=1, ch=dh, sash="silver")
    f.box(G, 4.6, 8.1, y0 + dh, y0 + 2.62, .0, .1, PL("#8f989c"), skip="b"); k.board(f, 8.2, 8.75, y0 + 1.95, y0 + 2.42, "19", "#f2f0ea", "#3a3a3a", z=1.05, dep=.03)
    for a, b in ((3.5, 4.12), (8.18, 8.72)):                                       # 주황 세로 안내판: 엮은 성냥개비 무늬
        f.box(D, a, b, y0 + .75, y0 + 1.9, 1.05, 1.11, PL("#4a2a1c"), skip="b"); f.box(D, a + .05, b - .05, y0 + .8, y0 + 1.85, 1.11, 1.12, PL("#e0a070"), skip="b")
        for i in range(8): u = a + .14 + (i % 2) * (b - a - .34); k.beam(f.p(a + .14, y0 + .92 + i * .1, 1.125), f.p(b - .14, y0 + .98 + i * .1, 1.125), .018, .012, PL("#f2ead8")); f.box(D, u, u + .06, y0 + .9 + i * .1, y0 + .96 + i * .1, 1.12, 1.14, PL("#c02a2a"), skip="")
    # 앞 화단: 붉은 벽돌 턱, 회양목, 빨간 머리 성냥개비
    for a, b in ((.0, 3.3), (9.0, L + .1)):
        yb = k.low(f, a, b, 1.2); f.box(G, a, b, yb - .3, y0 + .38, .45, 1.35, M("#9a5a48", "brick"), skip="b", top=M("#6b5a42", "stucco"))
        for x in np.arange(a + .3, b - .1, .42): q = f.uv(x, .8); bush_mark(G, q[0], y0 + .62, q[1], .34, "shrub", .9)
        for i, x in enumerate(np.linspace(a + .3, b - .3, 7) if a < 1 else []): q = f.uv(x, 1.12); hh = .85 + .22 * (i % 3); k.cyl(q[0], q[1], .028, .028, y0 + .35, y0 + .35 + hh, PL("#f2f0ea"), n=6, m=D); k.cyl(q[0], q[1], .03, .062, y0 + .35 + hh, y0 + .42 + hh, PL("#b3242c"), n=8, m=D); k.cyl(q[0], q[1], .062, .02, y0 + .42 + hh, y0 + .56 + hh, PL("#b3242c"), n=8, m=D)
    st_ = PL("#b9a98c"); f.box(G, 5.2, L + .2, y0 - .6, y0 - .06, 1.4, 2.6, M("#b5b0a4", "slab"), skip="b"); W.raster.append(([f.uv(5.2, 1.4), f.uv(L + .2, 1.4), f.uv(L + .2, 2.6), f.uv(5.2, 2.6)], y0 - .06))
    for z_ in (1.45, 2.55): [f.box(D, u - .02, u + .02, y0 - .06, y0 + .85, z_ - .02, z_ + .02, st_, skip="b") for u in np.arange(7.3 if z_ < 2 else 5.3, L + .1, 1.25)]; [f.box(D, 7.3 if z_ < 2 else 5.3, L + .1, y0 + h_, y0 + h_ + .04, z_ - .02, z_ + .02, st_, skip="") for h_ in (.45, .83)]
    a_, b_ = f.uv(5.3, 2.55), f.uv(L + .1, 2.55); W.fences.append([round(float(v), 2) for v in (*a_, *b_)] + [round(y0 - 1, 2), round(y0 + 2, 2)])
    P = S.poly(4789); a_, b_ = f.uv(0, 0), f.uv(L, 0); F0 = LineString([a_, b_]).buffer(.7); rest(k, P, lambda a, b: F0.contains(LineString([a, b])), H, M("#d9cfb4", "stucco"))
    # 동쪽 옆벽: 금빛 붓질과 성냥갑 그림
    e = Fr(f.uv(L + .01, -8.6), f.n, f.t) if False else Fr(f.uv(L + .02, .0), -f.n, f.t); rng = np.random.default_rng(3)
    for i in range(16): u, v, w = rng.uniform(.8, 6.2), y0 + rng.uniform(1.6, 5.2), rng.uniform(1.2, 2.6); e.box(D, u, min(8.6, u + w), v, v + rng.uniform(.18, .42), .0, .012 + .0006 * i, PL(("#cfa24a", "#d8b060", "#c4943c")[i % 3]), skip="b")
    for i, (u, v, c) in enumerate(((1.6, 2.2, "#b8402f"), (3.0, 3.1, "#2f6f9a"), (4.4, 2.4, "#d8a23c"), (5.8, 3.4, "#3f7d5a"), (2.2, 4.2, "#c8602f"), (4.9, 4.5, "#4a5a7a"), (6.6, 2.3, "#8a3a4a"), (3.7, 5.0, "#b8402f"))): e.box(D, u, u + .52, y0 + v, y0 + v + .36, .0, .035, PL("#efe6cc"), skip="b"); e.box(D, u + .05, u + .47, y0 + v + .05, y0 + v + .31, .035, .04, PL(c), skip="b")
    k.door(*f.uv(L / 2, .6))
def market(k, S):
    """중앙시장 중앙로: 붙박이 지붕은 없고, 가게마다 천막 차양을 길 위로 길게 내어요. 줄에 매단 둥근 등, 가운데 색무늬 띠"""
    from shapely import STRtree
    hf, G, D = k.hf, k.G, k.D; L = LineString(MKT); Bp = [Polygon(b[4]).buffer(0) for b in S.buildings]; T_ = STRtree(Bp); R = np.random.default_rng(71); cloth = ("#e9e4d6", "#e4dcc6", "#ded3b8", "#eceae4", "#d9b04a", "#e2dac8", "#b8c4b0"); iron = PL("#b9bdbf"); s = 62.0; tot = L.length
    pt = lambda u: (lambda p, q: (np.array([p.x, p.y]), (lambda v: v / np.linalg.norm(v))(np.array([q.x - p.x, q.y - p.y]))))(L.interpolate(u), L.interpolate(min(u + .6, tot)))
    for sg in (-1, 1):
        s = 58.0 + (sg > 0) * 2.3
        while s < tot - 6:
            w = float(R.choice([3.4, 4.2, 4.8, 5.4])); (p0, t), (p1, _) = pt(s), pt(s + w); n = np.array([-t[1], t[0]]) * sg; hit = []
            for p in (p0, p1):
                ray = LineString([tuple(p), tuple(p + n * 7.5)]); d = [Bp[int(i)].distance(Point(*p)) for i in T_.query(ray) if Bp[int(i)].intersects(ray)]; hit.append(min(d) if d else 99)
            if max(hit) < 6.8 and min(hit) > 1.4 and abs(hit[0] - hit[1]) < 1.6 and R.random() < .86:
                y = max(hf(*p0), hf(*p1)); dw = [h_ - .02 for h_ in hit]; out = float(R.uniform(1.7, 2.5)); c = PL(str(R.choice(cloth))); c2 = shade(c, .1); hi, lo = y + float(R.uniform(3.05, 3.35)), y + float(R.uniform(2.45, 2.7))
                a0, a1 = p0 + n * dw[0], p1 + n * dw[1]; b0, b1 = p0 + n * max(.35, dw[0] - out), p1 + n * max(.35, dw[1] - out); A0, A1, B0, B1 = V(a0[0], hi, a0[1]), V(a1[0], hi, a1[1]), V(b0[0], lo, b0[1]), V(b1[0], lo, b1[1]); q = (A0, A1, B1, B0) if sg > 0 else (A1, A0, B0, B1); G.quad(*q[::-1], c); G.quad(*q, c2); vz = V(0, -.22, 0); q = (B0, B1, B1 + vz, B0 + vz); G.quad(*q, c); G.quad(*q[::-1], c)
                for a, b in ((A0, B0), (A1, B1)): k.beam(a - V(0, .06, 0), b - V(0, .04, 0), .035, .035, iron)
                k.beam(B0 - V(0, .03, 0), B1 - V(0, .03, 0), .035, .035, iron); k.beam(V(a0[0], lo - .5, a0[1]), B0 - V(0, .04, 0), .025, .025, iron); k.beam(V(a1[0], lo - .5, a1[1]), B1 - V(0, .04, 0), .025, .025, iron)
            s += w + float(R.choice([.1, .3, .6, 1.4]))
    u = 66.0
    while u < tot - 8:
        p, t = pt(u); n = np.array([-t[1], t[0]]); y = hf(*p) + 5.3; a, b = p + n * 3.6, p - n * 3.6; k.beam((a[0], y + .25, a[1]), (p[0], y, p[1]), .02, .02, PL("#33363a")); k.beam((p[0], y, p[1]), (b[0], y + .25, b[1]), .02, .02, PL("#33363a"))
        for o in (-1.5, 0, 1.5): q = p + n * o; yy = y - .28 + abs(o) * .06; k.cyl(q[0], q[1], .10, .20, yy - .2, yy, PL("#f4efdf"), n=8, m=D); k.cyl(q[0], q[1], .20, .08, yy, yy + .16, PL("#f4efdf"), n=8, m=D)
        u += 14.5
    for u in np.arange(64, tot - 6, 7.2):                                                                        # 바닥 가운데의 붉은·초록 마름모무늬
        p, t = pt(u); n = np.array([-t[1], t[0]])
        for o, c in ((0, "#8f5f50"), (1.1, "#7c8a72"), (-1.1, "#7c8a72")): q = [p + t * (o + .5), p + n * .42 + t * o, p + t * (o - .5), p - n * .42 + t * o]; q = [V(v[0], hf(*v) + .035, v[1]) for v in q]; D.quad(q[0], q[1], q[2], q[3], M(c, "bpave")); D.quad(*q[::-1], M(c, "bpave"))
def play_corner(k):
    hf, G, D, W = k.hf, k.G, k.D, k.W; decal(k, Polygon([(1552.0, 277.0), (1563.5, 271.0), (1568.0, 279.0), (1556.5, 285.5)]), M("#3f8f68", "plain"), lift=.045); br, dk_ = PL("#8a5a34"), PL("#4a2f1c")
    for (x, z), a_ in (((1557.5, 277.6), .5), ((1561.6, 275.6), .9)):              # 말 모형
        f = Fr((x, z), (math.cos(a_), math.sin(a_))); y = hf(x, z); f.box(G, -.55, .55, y + .62, y + 1.05, -.2, .2, br, skip=""); [f.box(G, u - .07, u + .07, y, y + .65, v - .06, v + .06, dk_, skip="") for u in (-.45, .45) for v in (-.13, .13)]; k.beam(f.p(.45, y + .9, 0), f.p(.8, y + 1.45, 0), .2, .2, br, G); k.beam(f.p(.74, y + 1.42, 0), f.p(1.08, y + 1.28, 0), .15, .17, br, G); k.beam(f.p(-.55, y + 1.0, 0), f.p(-.75, y + .5, 0), .07, .07, dk_, G); k.beam(f.p(.4, y + 1.1, 0), f.p(.76, y + 1.56, 0), .06, .1, dk_, G); W.fences.append([round(x, 2), round(z, 2), .7, round(y - 1, 2), round(y + 2, 2)])
    f = Fr((1565.4, 279.0), (.6, .8)); y = hf(1565.4, 279); ye = PL("#e6b52a"); f.box(G, -.4, .4, y + 1.2, y + 1.28, -.4, .4, ye, skip=""); [f.box(G, u - .04, u + .04, y, y + 1.9, v - .04, v + .04, PL("#c8323c"), skip="") for u in (-.4, .4) for v in (-.4, .4)]; k.beam(f.p(.4, y + 1.22, 0), f.p(2.1, y + .25, 0), .62, .06, ye, G); [k.beam(f.p(.4, y + 1.36, s_ * .3), f.p(2.1, y + .39, s_ * .3), .05, .2, ye, G) for s_ in (-1, 1)]; [k.beam(f.p(-.4 - .15 * i, y + 1.2 - .3 * i, -.35), f.p(-.4 - .15 * i, y + 1.2 - .3 * i, .35), .06, .06, PL("#c8323c"), G) for i in range(4)]
    W.fences.append([round(v, 2) for v in (*f.uv(-.6, 0), *f.uv(2.0, 0))] + [round(y - 1, 2), round(y + 2, 2)])
    for x, z in ((1548.6, 289.4), (1553.4, 287.2)):                               # 등대 모양 볼라드
        y = hf(x, z); k.cyl(x, z, .42, .36, y - .1, y + .35, PL("#c9c4b6"), n=12); [k.cyl(x, z, .26 - .02 * i, .24 - .02 * i, y + .35 + .28 * i, y + .63 + .28 * i, PL("#c8323c" if i % 2 == 0 else "#f2f2ee"), n=12) for i in range(4)]; k.cyl(x, z, .24, .24, y + 1.47, y + 1.53, PL("#2a2c2e"), n=12); k.cyl(x, z, .13, .13, y + 1.53, y + 1.75, PL("#f2d98a"), n=10); k.cyl(x, z, .2, .02, y + 1.75, y + 1.95, PL("#c8323c"), n=12); W.fences.append([x, z, .4, round(y - 1, 2), round(y + 2, 2)])
def median(k):
    """참외전로·송림로 가운데의 까만 쇠 난간(노란 머리 기둥)"""
    hf, D = k.hf, k.D; bk, ye = PL("#232527"), PL("#e0b83a")
    a = LineString([(1168, 30), (1186, 57), (1188, 59), (1218, 91), (1259, 128), (1302, 166), (1334, 194), (1366, 213), (1413, 237), (1462, 258), (1483, 269)]); b = LineString([(1482, 255), (1427, 234), (1391, 215), (1351, 193), (1318, 167), (1245, 102)])
    for l0, rng_, off in ((None, (62, 372), 0), (LineString([(1567, 293), (1641, 258), (1676, 242)]), (10, 112), 0)):
        s = rng_[0]; pr = None
        while s < rng_[1]:
            if l0 is None: p = a.interpolate(s); q = b.interpolate(b.project(p)); g_ = b.distance(p); p = ((p.x + q.x) / 2, (p.y + q.y) / 2) if 6 < g_ < 16 else None
            else: p = l0.interpolate(s).coords[0]
            if p is not None:
                y = hf(*p); k.beam((p[0], y, p[1]), (p[0], y + .82, p[1]), .13, .13, bk); k.beam((p[0], y + .82, p[1]), (p[0], y + .92, p[1]), .15, .15, ye); k.beam((p[0], y + .55, p[1]), (p[0], y + .62, p[1]), .14, .14, ye)
                if pr is not None and math.dist(p, pr) < 3.4: y0 = hf(*pr); [k.beam((pr[0], y0 + h_, pr[1]), (p[0], y + h_, p[1]), .045, .045, bk) for h_ in (.3, .52, .74)]; k.W.fences.append([round(float(v), 2) for v in (*pr, *p)] + [-40, 60])
            pr = p; s += 2.4
    # 파란 길 안내줄(교차로 안내 유도선): 북동쪽 찻길의 첫 차로 경계를 따라
    g_ = b.parallel_offset(1.85, "left"); g2 = b.parallel_offset(1.85, "right"); g_ = g_ if g_.centroid.y < g2.centroid.y else g2; decal(k, g_.buffer(.13, cap_style=2, join_style=1), PL("#3f9fd0"), lift=.05, st=3.0)
    # 송림로 가운데의 노란 쇠 울타리와 노란 빗금, 학교 앞 노란 횡단보도
    yl = LineString([(1698.0, 235.2), (1716.0, 227.6), (1752.0, 213.6)]); pr = None
    for s in np.arange(0, yl.length, 1.9):
        p = yl.interpolate(s).coords[0]; y = hf(*p); k.beam((p[0], y, p[1]), (p[0], y + .95, p[1]), .1, .1, ye)
        if pr is not None: y0 = hf(*pr); [k.beam((pr[0], y0 + h_, pr[1]), (p[0], y + h_, p[1]), .04, .04, ye) for h_ in (.3, .85)]; k.beam((pr[0], y0 + .3, pr[1]), ((pr[0] + p[0]) / 2, (y0 + y) / 2 + .85, (pr[1] + p[1]) / 2), .035, .035, ye); k.beam(((pr[0] + p[0]) / 2, (y0 + y) / 2 + .85, (pr[1] + p[1]) / 2), (p[0], y + .3, p[1]), .035, .035, ye); k.W.fences.append([round(float(v), 2) for v in (*pr, *p)] + [-40, 60])
        pr = p
    t = np.array([.923, -.385]); n = np.array([.385, .923]); o = np.array([1693.6, 235.2]); yw = PL("#e2b33a")
    for i in range(9): c = o + n * (i * .92); decal(k, LineString([tuple(c - t * 1.9), tuple(c + t * 1.9)]).buffer(.23, cap_style=2), yw, lift=.045, st=3.0)
def front(k, S, zone):
    """역 앞마당: 소나무 화단, 흰 가림막, 지하도 2번 출입구, 택시 승강장, 파란 두 팔 가로등"""
    W, hf, G, D = k.W, k.hf, k.G, k.D; gr, cap_ = M("#b9b6ae", "stone"), M("#b5705c", "stone"); from glbkit import bush_mark
    for P in ([(1181.9, -10.4), (1191.0, -4.2), (1203.5, 6.4), (1213.5, 17.5), (1209.0, 22.0), (1197.5, 12.0), (1186.0, 1.0)], [(1220.0, 30.5), (1233.0, 36.0), (1246.0, 38.5), (1244.5, 43.0), (1231.0, 41.0), (1217.5, 35.0)]):
        p = Polygon(P).buffer(1.2).buffer(-1.0); r = ring_cw(p); n = len(r); ys = [hf(*q) for q in r]; yt = max(ys) + .42
        for i in range(n): f, L = k.fr(r[i], r[(i + 1) % n]); f.box(G, -.02, L + .02, min(ys) - .4, yt, -.22, .0, gr, skip="d"); f.box(G, -.03, L + .03, yt, yt + .12, -.30, .06, cap_)
        k.flat(p.buffer(-.2), yt - .03, M("#6f7a45", "turf")); b = p.bounds; i = 0
        for x in np.arange(b[0], b[2], .9):
            for z in np.arange(b[1], b[3], .9):
                if p.buffer(-.55).contains(Point(x, z)): bush_mark(G, x, yt + .35, z, .72, "shrub"); i += 1; i % 26 == 9 and S.trees.append((x, yt, z, 4.6 + (i % 5) * .35, "pine"))
    wh = M("#eceeed", "rib")                                                  # 흰 가림막(문 닫은 백화점 둘레)
    l = [(1201.5, -10.5), (1191.5, -6.0), (1203.0, 4.5), (1215.0, 16.5), (1222.0, 26.0), (1236.0, 33.0), (1250.0, 34.5), (1257.5, 30.5)]
    for a, b in zip(l, l[1:]):
        f, L = k.fr(a, b); n = max(1, int(L / 3))
        for i in range(n): x0, x1 = L * i / n, L * (i + 1) / n; y = min(hf(*f.uv(x0, 0)), hf(*f.uv(x1, 0))); f.box(G, x0, x1, y - .3, y + 3.0, -.05, .05, wh if a[0] > 1192 or b[0] > 1192 else M("#a9adb0", "rib"), skip="d")
    f = Fr((1178.0, -11.6), np.array([.91, .41]) / np.hypot(.91, .41)); y = hf(*f.uv(5, 0)); L = 10.0; bl = PL("#1f4fa8"); [f.box(G, x - .17, x + .17, y - .4, y + 2.75, z - .17, z + .17, M("#e4e2da", "stone")) for x in (13.2, 16.6, 19.8) for z in (-1.7, 1.7)]; f.box(G, L + .4, 20.4, y + 2.75, y + 3.55, -2.1, 2.1, PL("#1c1e20"))     # 지하도 2번 출입구
    for x in (.2, 3.4, 6.6, 9.8):
        for z in (-1.7, 1.7): f.box(G, x - .17, x + .17, y - .4, y + 2.75, z - .17, z + .17, M("#e4e2da", "stone"))
    for z0, z1 in ((-1.85, -1.6), (1.6, 1.85)): f.box(G, 0, L, y - .4, y + 1.0, z0, z1, M("#c9c4b8", "stone"))
    f.box(G, L - .2, L, y - .4, y + 1.0, -1.85, 1.85, M("#c9c4b8", "stone")); f.box(G, -.5, L + .4, y + 2.75, y + 3.55, -2.1, 2.1, PL("#1c1e20")); f.box(G, .4, 6.6, y + 2.8, y + 3.5, 2.1, 2.16, bl, skip="b"); W.sign(f, 3.5, y + 3.15, 2.175, 6.0, .66, "동인천역 나가는 곳 2", ("#1f4fa8", "#ffffff")); fb = Fr(f.uv(L, 0), -f.t); fb.box(G, 3.4, 9.6, y + 2.8, y + 3.5, 2.1, 2.16, bl, skip="b"); W.sign(fb, 6.5, y + 3.15, 2.175, 6.0, .66, "동인천역 나가는 곳 2", ("#1f4fa8", "#ffffff"))
    f.quad(G, [(.2, y + .06, 1.6), (L - .2, y + .06, 1.6), (L - .2, y + .06, -1.6), (.2, y + .06, -1.6)], PL("#24272a"))
    for i in range(9): f.box(D, .5 + i * .42, .5 + (i + 1) * .42, y + .05, y + .07 + .004 * i, -1.55, 1.55, shade(M("#a8a59c", "step"), min(.8, i * .1)), skip="d")
    for z in (-1.5, 1.5): k.beam(f.p(.3, y + 1.0, z), f.p(L - 2, y + 1.0, z), .05, .05, PL("#c9cdd0"))
    k.W.fences.append([round(v, 2) for v in (*f.uv(.6, -1.6), *f.uv(.6, 1.6))] + [-40, 60])
    f = Fr((1223.4, 48.6), np.array([.22, .975])); f = f if f.n[0] < 0 else Fr((1223.4, 48.6), -np.array([.22, .975])); y = hf(1223.4, 48.6); pk, sl, dk_ = M("#b9aca2", "stone"), PL("#9fb0bb"), PL("#39424a")      # 시계탑(서쪽을 봐요)
    for i in range(6): t0, t1 = i / 6, (i + 1) / 6; w0 = 1.45 - .4 * t0; f.box(G, -w0, w0, y - .3 + 5.4 * t0, y - .3 + 5.4 * t1 - .03, -.75 + .15 * t0, .5 - .12 * t0, pk)
    f.box(G, -1.0, 1.0, y + 5.1, y + 5.75, -.6, .38, PL("#3a3f43")); [f.box(D, x, x + .05, y + 5.15, y + 5.7, .38, .42, PL("#1f2326"), skip="") for x in np.arange(-.95, .95, .12)]
    for i in range(11):                                                         # 은빛 판 층계와 까만 옆날개
        t0 = i / 11; yb, w0, z0 = y + .08 + 3.75 * t0, .86 - .58 * t0, 1.95 - 1.5 * t0; f.box(G, -w0, w0, yb, yb + .3, z0 - .42, z0, sl if i % 2 else PL("#c3ced5"), skip="")
    for sg in (-1, 1): q = [f.p(sg * .98, y, .4), f.p(sg * .98, y, 2.05), f.p(sg * .34, y + 4.1, .45)]; G.tri(*q, dk_); G.tri(*q[::-1], dk_); q2 = [f.p(sg * .88, y, 2.05), f.p(sg * .98, y, 2.05), f.p(sg * .34, y + 4.1, .45), f.p(sg * .28, y + 4.1, .45)]; G.quad(*q2, dk_); G.quad(*q2[::-1], dk_)
    W.disc(D, f, 0, y + 4.5, .47, .72, PL("#8d9599"), n=24); W.disc(D, f, 0, y + 4.5, .485, .6, PL("#f4f2ea"), n=24); W.disc(D, f, 0, y + 4.5, .50, .05, PL("#1c1e20"), n=8); [f.box(D, .5 * math.sin(a) - .02, .5 * math.sin(a) + .02, y + 4.5 + .5 * math.cos(a) - .035, y + 4.5 + .5 * math.cos(a) + .035, .485, .495, PL("#1c1e20"), skip="b") for a in np.linspace(0, 2 * math.pi, 13)[:-1]]; k.beam(f.p(0, y + 4.5, .505), f.p(.26, y + 4.72, .505), .05, .015, PL("#1c1e20")); k.beam(f.p(0, y + 4.5, .505), f.p(-.2, y + 4.92, .505), .035, .015, PL("#1c1e20")); W.fences.append([1223.4, 48.6, 1.7, round(y - 1, 2), round(y + 4, 2)])
    for (x, z), a_ in (((1219.0, 57.4), (.79, .61)), ((1221.4, 59.3), (.79, .61))):                                                     # 까만 안내판 둘
        g_ = Fr((x, z), np.array(a_)); g_ = g_ if g_.n[0] < 0 else Fr((x, z), -np.array(a_)); yy = hf(x, z); g_.box(G, -.75, .75, yy + .45, yy + 2.2, -.05, .05, PL("#1f2325"), skip=""); [g_.box(D, u - .04, u + .04, yy - .1, yy + 2.2, -.05, .05, PL("#9aa2a6")) for u in (-.8, .8)]
    W.sign(g_, 0, yy + 1.5, .056, .5, .5, "i", ("#1f2325", "#f2f4f4")); f3 = Fr((1229.6, 58.4), np.array([.79, .61])); y3 = hf(1229.6, 58.4)
    [k.beam(f3.p(u, y3 - .1, -.9), f3.p(u, y3 + 2.3, -.9), .06, .06, PL("#8f979b")) for u in (-5, -1.7, 1.7, 5)]; f3.quad(G, [(-5.2, y3 + 2.3, .9), (5.2, y3 + 2.3, .9), (5.2, y3 + 2.55, -1.1), (-5.2, y3 + 2.55, -1.1)], PL("#c9a07a")); f3.quad(G, [(5.2, y3 + 2.28, .9), (-5.2, y3 + 2.28, .9), (-5.2, y3 + 2.53, -1.1), (5.2, y3 + 2.53, -1.1)], PL("#a9896a")); [W.bicycle(*f3.uv(-4.4 + i * .95, 0), y3, f3.yaw() + 1.45, c) for i, c in enumerate(("#3a4a5c", "#8a2f2f", "#2c2f33", "#5c7f8a", "#c9ccd0", "#3f5f3f", "#2f4a8a", "#7a7f84", "#b0302a", "#2c2f33"))]
    for a_, b_ in (((1205.5, 41.5), (1213.5, 36.5)), ((1207.5, 43.5), (1214.0, 39.2)), ((1209.5, 45.2), (1214.6, 41.6))): decal(k, LineString([a_, b_]).buffer(.09, cap_style=2), PL("#e2b13a"), lift=.03)
    for q in ((1203.5, 40.5), (1207.0, 38.2), (1210.5, 36.0), (1214.0, 34.2), (1217.5, 32.8)): yy = hf(*q); k.cyl(*q, .1, .1, yy, yy + .04, PL("#3a3c3e"), n=8, m=D); k.cyl(*q, .042, .042, yy, yy + .75, PL("#e0632a"), n=8, m=D); [k.cyl(*q, .045, .045, yy + h_, yy + h_ + .08, PL("#f4f4f0"), n=8, m=D) for h_ in (.4, .56)]
    for i in range(7): bush_mark(G, 1181.2 + 2.6 * math.cos(i * .9), hf(1181, 8) + .35, 8.2 + 2.6 * math.sin(i * .9), .55, "shrub" if i % 2 else "azalea", .9)
    f = Fr((1163.5, -36.5), np.array([.80, .60])); y = hf(*f.uv(6, 0)); wt, wo = M("#eef0f0", "stucco"), M("#4e3228", "wood")        # 새동인천 지하쇼핑센터 들머리
    f.box(G, 0, 13, y - .4, y + 2.6, -.2, .0, wt); f.box(G, 0, 13, y + 2.6, y + 4.0, -.35, -.2, wo); [f.box(D, x, x + .12, y + 2.5, y + 4.1, -.2, -.08, wo) for x in np.arange(.05, 13, .3)]
    for x in (.3, 5.2): f.box(G, x - .14, x + .14, y - .3, y + 3.3, 2.9, 3.18, PL("#f0f2f2"))
    f.box(G, .1, 5.4, y + 2.9, y + 3.5, 2.85, 3.2, PL("#f0f2f2")); W.sign(f, 2.75, y + 3.2, 3.22, 5.0, .5, "새동인천 지하쇼핑센터", ("#f0f2f2", "#138a8a")); f.quad(G, [(.4, y + .05, 2.9), (5.1, y + .05, 2.9), (5.1, y + .05, .1), (.4, y + .05, .1)], PL("#2a2d30")); [f.box(D, .5, 5.0, y + .04, y + .07 + .003 * i, 2.8 - i * .34, 3.1 - i * .34, shade(M("#a8a59c", "step"), min(.8, i * .11)), skip="d") for i in range(8)]; [f.box(G, x - .06, x + .06, y - .3, y + 1.05, .1, 2.9, PL("#c9cdd0")) for x in (.35, 5.15)]; k.W.fences.append([round(v, 2) for v in (*f.uv(.4, 2.6), *f.uv(5.1, 2.6))] + [-40, 60])
    for i in range(4): q = f.uv(7.2 + i * 1.5, 1.1); k.cyl(q[0], q[1], .42, .48, y - .2, y + .45, PL("#8a8f92"), n=12); bush_mark(G, q[0], y + .85, q[1], .52, "shrub", 1.0)
    crafts(k); median(k); concourse(k); market(k, S); museum(k, S); play_corner(k)
    shelter(k, (1207.0, 17.6), (.77, .64), 6.2, "택시 타는 곳", W_=1.5); [twin_lamp(k, x, z, yw) for x, z, yw in ((1186.5, 6.5), (1206.0, 25.5), (1236.0, 45.5)) for yw in (2.4,)] if False else [twin_lamp(k, *q) for q in ((1184.5, 5.5, 2.4), (1204.5, 24.0, 2.4), (1235.0, 46.0, 1.9))]
def concourse(k):
    """역 동쪽 역무 시설: 회색 줄무늬 판 벽에 파란 철골 테, 위층 청록 유리 띠와 기운 지붕"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; P = Polygon([(1300, 62), (1317, 46.5), (1332.5, 63.5), (1315.5, 79)]); r = ring_cw(P); g0 = max(hf(*p) for p in r) + .1; bl = PL("#3f6fae"); rb = M("#b9bec2", "rib")
    for i in range(4):
        f, L = k.fr(r[i], r[(i + 1) % 4]); k.wall(f, 0, L, g0 - .8, g0 + 4.3, rb); k.wall(f, 0, L, g0 + 4.3, g0 + 7.4, M("#6fa6a8", "plain"), "glass", cw=1.5, ch=3.1, sash="silver")
        for x in np.linspace(.15, L - .15, max(2, int(L / 4.4) + 1)): f.box(G, x - .13, x + .13, g0 - .6, g0 + 7.5, .0, .2, bl, skip="b")
        for y in (4.2, 7.35): f.box(G, 0, L, g0 + y, g0 + y + .25, .0, .22, bl, skip="b")
        if f.n[1] > .3 and f.n[0] < .3: k.wall(f, L * .32, L * .68, g0, g0 + 2.9, PL("#2f3638"), "wide", z=.05, n=6, ch=2.9, sash="silver"); k.board(f, L * .28, L * .72, g0 + 3.0, g0 + 3.75, "동인천역 1번 나가는 곳", "#1f4fa8", "#ffffff", z=.2)
    c = P.centroid; roof = P.buffer(.9, join_style=2); rr = ring_cw(roof); hi = lambda p: g0 + 7.9 + .05 * ((p[0] - c.x) * .755 - (p[1] - c.y) * .656); k.flat(roof, 0, M("#8f979b", "rib"), hf=lambda a, b: hi((a, b))); k.flat(roof, 0, PL("#c9cdcf"), down=True, hf=lambda a, b: hi((a, b)) - .3)
    for i in range(4): a, b = rr[i], rr[(i + 1) % 4]; G.quad(V(a[0], hi(a) - .3, a[1]), V(b[0], hi(b) - .3, b[1]), V(b[0], hi(b), b[1]), V(a[0], hi(a), a[1]), PL("#d6dadc"))
def site(k, Z):
    """배다리 공사터(동서를 잇는 길 공사): 흰·파랑 가림막, 주황·흰 물막이, 파란 덮개, 흙더미, 사무실 상자"""
    W, hf, G, D = k.W, k.hf, k.G, k.D; rng = np.random.default_rng(31)
    for g in polys(Z):
        if g.area < 200: continue
        q = g.buffer(-.5).simplify(.6); c = list(q.exterior.coords)
        for a, b in zip(c, c[1:]):
            f, L = k.fr(a, b); n = max(1, int(round(L / 2.4)))
            for i in range(n):
                x0, x1 = L * i / n, L * (i + 1) / n; y = min(hf(*f.uv(x0, 0)), hf(*f.uv(x1, 0))); blue = a[1] < 330 and b[1] < 330; f.box(G, x0, x1, y - .2, y + (2.0 if blue else 3.0), -.04, .04, M("#2f4f9a" if blue else "#e6e8e7", "rib"), skip="d"); blue and f.box(D, x0, x1, y + .9, y + 1.15, -.05, .05, PL("#d8dde6"), skip="d")
            W.fences.append([round(float(v), 2) for v in (*a, *b)] + [-40, 60])
        in_ = prep(q.buffer(-6)); b = q.bounds
        for x, z in zip(rng.uniform(b[0], b[2], 90), rng.uniform(b[1], b[3], 90)):
            if not in_.contains(Point(x, z)): continue
            r = rng.integers(6); y = hf(x, z); f = Fr((x, z), (.42, -.907))
            if r < 3: from_ = rng.uniform(2, 4.5); k.cyl(x, z, from_, .4, y - .2, y + rng.uniform(.8, 2.2), M("#a98b62" if r else "#3f7ab8", "stucco"), n=11)
            elif r == 3: f.box(G, -3, 3, y, y + 2.6, -1.2, 1.2, M(("#3f6fa8", "#dfe2e2")[int(rng.integers(2))], "rib"))
            elif r == 4: decal(k, Point(x, z).buffer(6, resolution=3).intersection(q.buffer(-2)), M("#4f86c0", "stucco"), .07)
    for i in range(16):                                                       # 남쪽 찻길 가의 주황·흰 방호벽
        x, z = 1712.5 + i * 1.5, 429.5 + i * 1.12; f = Fr((x, z), (.8, .6)); y = hf(x, z); f.box(G, -.72, .72, y, y + .95, -.22, .22, PL("#e8642c" if i % 2 else "#f0f0ec"))
def post(W, hf, S, zone):
    k = Kit(W, hf); railway(k); station(k, S); bookstreet(k, S); school(k, S); plazas(k, S, zone); return k
