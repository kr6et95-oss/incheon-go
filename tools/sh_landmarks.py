"""신흥중학교(인천 신흥동3가) 걸어 보기 장면: 학교 건물·체육관·운동장·교문, 이웃한 신흥여중, 남쪽 물길과 노란 활 다리. make_town.py sinheung 이 불러요. (AI 생성 아님, 2026-12-27)

자리·윤곽: 국토교통부 건물 자료, 길: OpenStreetMap(ODbL), 체육관·운동장·조회대·화단 자리: 위성사진에서 읽은 자리, 겉모습: 거리 사진(2025-07)을 눈으로 보고 적은 기록(사진은 들어 있지 않아요).
교문 밖 길에서 안 보이는 쪽(본관 남쪽 벽, 체육관 옆벽 …)은 옆 건물과 같은 짜임으로 지은 어림이에요. 학교 사진을 받으면 고쳐요.
좌표 = 지도 좌표(x 동쪽 m, z 남쪽 m).
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from glbkit import bush_mark
from townkit import V, M, Fr, PL, ring_cw, out_n, shade, tint
import bd_landmarks as BD
from bd_landmarks import sstep, polys, Kit, decal
HERE = BD.HERE; Y0, YF = 1.6, .95                                                  # 학교 마당 높이, 운동장 높이
OUT = [(868, 2360), (905, 2262), (985, 2212), (1120, 2160), (1236, 2112), (1296, 2140), (1372, 2330), (1366, 2440), (1310, 2540), (1236, 2640), (1090, 2650), (980, 2610), (872, 2520), (840, 2440)]
WALK = [(884, 2368), (918, 2278), (992, 2228), (1124, 2178), (1232, 2130), (1284, 2154), (1354, 2332), (1348, 2436), (1296, 2530), (1226, 2624), (1094, 2632), (990, 2594), (888, 2508), (858, 2440)]
SITE = Polygon([(1000.0, 2266.0), (1088.0, 2309.0), (1141.2, 2334.6), (1140.6, 2342.6), (1112.0, 2347.6), (1106.6, 2364.0), (1111.4, 2461.4), (1104.6, 2466.4), (1071.6, 2481.4), (1030.6, 2497.6), (1011.0, 2503.6), (1000.4, 2300.0)])
FIELD = Polygon([(1007.6, 2374.6), (1103.6, 2372.4), (1108.0, 2453.0), (1104.0, 2461.0), (1067.4, 2471.4), (1063.6, 2460.6), (1023.6, 2477.4), (1025.6, 2474.8), (1009.8, 2476.0)])
GYM = [(998.9, 2283.2), (1019.6, 2283.6), (1019.2, 2326.0), (998.6, 2325.6)]
# 물길 남쪽 자료 맞추기: 지도의 길·아파트 자료가 위성사진(학교 건물에 맞춘 자)보다 6.3 m 북쪽으로 당겨져 있어, 물길 남쪽만 그만큼 내려 실제 물길 너비가 나오게 해요
_VL = LineString([(1400, 2378), (1326, 2402), (1303, 2407), (1050, 2500), (1029, 2519), (1003, 2545), (960, 2603)])
def wdz(x, z):
    if z < float(np.interp(x, [960, 1003, 1029, 1050, 1303, 1326, 1400], [2603, 2545, 2519, 2500, 2407, 2402, 2378])): return 0.
    t = lambda a, b, v: float(np.clip((v - a) / (b - a), 0, 1)); return 6.3 * t(935, 985, x) * (1 - t(1300, 1352, x)) * (1 - t(2590, 2650, z))
wp = lambda P: [(float(x), float(z) + wdz(x, z)) for x, z in P]
ROADS_ = LineString(wp([(1400, 2396), (1326, 2424), (1303, 2428), (1240, 2451.2), (1177, 2474.3), (1113, 2497.8), (1050, 2521), (1029, 2540), (1003, 2566), (960, 2624)]))      # 물길 옆길(지도)
def _off(d): a, b = ROADS_.parallel_offset(d, "left"), ROADS_.parallel_offset(d, "right"); l = a if a.centroid.y < b.centroid.y else b; return LineString(list(l.coords)[::-1]) if l.coords[0][0] < l.coords[-1][0] else l
CHAN = _off(20.0)                                                                   # 물길(용현갯골수로): 풀밭 둔치의 좁은 콘크리트 도랑 가운데
STREAM = _off(23.0)                                                                 # 둔치 전체의 가운데(학교 쪽 풀밭이 더 넓어요)
SW_ = 27.0                                                                          # 두 둑 사이 너비
BRG = np.array([1116.35, 2479.0]); BT = np.array([-.344, -.939]); BT /= np.linalg.norm(BT)      # 노란 활 다리: 남쪽 길 → 학교 쪽(위성사진)
BALL = [(1023.9, 2477.6), (1063.3, 2461.0), (1070.6, 2478.6), (1031.0, 2494.0)]      # 실내야구연습장(위성사진: 자료보다 크게 새로 지은 밤색 지붕)
GONE = [74, 75, 77, 82, 172]                                                         # 건물 자료에는 있으나 위성사진에 없는 작은 집
class Site:
    def __init__(s, D, R):
        s.OUT, s.WALK = OUT, WALK; P2 = lambda q: [tuple(p) for p in q]; R = json.loads(json.dumps(R))
        for r in R: c = Polygon(r[7]).centroid; dz = wdz(c.x, c.y); r[7] = [[p[0], p[1] + dz] for p in r[7]]
        R[156][7] = [list(q) for q in BALL]; s.R = R; s.poly = lambda i: Polygon(R[i][7]).buffer(0); near = prep(Polygon(OUT).buffer(60)); s.roads = []
        for k, r in D["roads"]:
            r = wp(r)
            if len(r) < 2 or not near.intersects(LineString(r)): continue
            t = {}
            if k == "residential" and max(p[1] for p in r) < 2345 and min(p[0] for p in r) > 1130: t = {"_w": (6.5, 0, 2)}
            if k == "unclassified" and min(p[1] for p in r) > 2400: t = {"_w": (7.0, 0, 2)}
            s.roads.append((k, P2(r), t))
        s.areas = [(k, P2(a)) for k, a in D["areas"] if len(a) > 3 and k not in ("railway", "coastline") and not (k == "school" and Polygon(a).buffer(0).intersection(SITE).area > 400)]; s.buildings = [(k, n, h, l, [(p[0], p[1] + wdz(*Polygon(r).centroid.coords[0])) for p in r]) for k, n, h, l, r in D["buildings"]]
        gym = Polygon(GYM); s.water = CHAN.buffer(1.5, cap_style=2); s.bank = STREAM.buffer(SW_ / 2, cap_style=2).difference(s.water)
        own = [157, 160, 83, 84, 161, 156, 159, 81, 158, 79]; s.nobuild = unary_union([s.poly(i).buffer(-.5) for i in own + GONE] + [gym]); s.solid = unary_union([s.poly(i) for i in own if i not in (161,)] + [gym])
        front = Polygon([(1141.2, 2334.6), (1150.0, 2338.0), (1163.0, 2329.0), (1168.0, 2334.0), (1158.0, 2347.0), (1150.0, 2352.0), (1139.0, 2351.0), (1140.6, 2342.6)])
        court = Polygon([(1009.6, 2376.0), (1029.8, 2375.6), (1030.1, 2386.6), (1009.8, 2387.0)]); ybld = SITE.difference(FIELD)
        gard = [Polygon([(1069, 2307.5), (1095, 2317.5), (1102, 2323.5), (1096, 2330.5), (1070, 2330.0), (1066.5, 2325)]), Polygon([(1007, 2361.0), (1048.5, 2360.0), (1048.5, 2367.6), (1007.3, 2368.6)]), Polygon([(1061.0, 2359.6), (1101.5, 2358.6), (1102.0, 2366.4), (1061.2, 2367.4)]), Polygon([(1022, 2284), (1048, 2297), (1040, 2302), (1022, 2310)]), LineString([(1088.0, 2311.0), (1128.0, 2330.4)]).buffer(1.5, cap_style=2), Polygon([(1108.4, 2349.5), (1113.4, 2349.0), (1111.0, 2365), (1115.4, 2452), (1111.8, 2452.6), (1107.2, 2364)]), LineString([(1003.0, 2330), (1006.6, 2372), (1012.0, 2474)]).buffer(1.7, cap_style=2)]
        s.gard = unary_union(gard); s.stand = Polygon([(1007.4, 2368.7), (1102.6, 2366.6), (1103.4, 2372.4), (1007.7, 2374.6)])
        s.cz = dict(fsand=("#c9ae84", "plain"), fsand2=("#c9b18c", "plain"), gcb=("#4d6276", "plain"), gco=("#c98d54", "plain"), glot=("#858688", "asph2"), aturf=("#3f7a4e", "turf"), court=("#6fa9cf", "plain"), yasph=("#8b8c8d", "asph2"), ypave=("#a98a78", "slab"), ygard=("#7d9150", "turf"), bankg=("#86a04e", "turf"), wbed=("#a5a196", "stucco"), lot=("#8b8c8d", "asph2"), pstrip=("#8a8988", "asph2"), wast=("#8f9558", "turf"), deck=("#8a5a4c", "wood"), side_r=("#a5604e", "bpave"))
        deck = LineString([tuple(BRG - BT * 16.3), tuple(BRG + BT * 16.2)]).buffer(3.7, cap_style=2); s.deck = deck
        walk_ = LineString(wp([(1326, 2418.5), (1300, 2425.5), (1250, 2443.5), (1200, 2461.8), (1150, 2480.0), (1100, 2498.6), (1056, 2514.0)]))      # 물길 남쪽 데크·보도
        PX = lambda P: Polygon([(1079.6 + (a - 948) * .317, 2477.8 + (b - 375) * .317) for a, b in P])      # 위성사진 화소 → 지도 자리
        gcb, gco = PX([(1077, 192), (1172, 153), (1190, 198), (1095, 243)]), PX([(1100, 196), (1168, 169), (1179, 198), (1111, 225)]); gsand = PX([(1070, 66), (1298, 60), (1316, 72), (1314, 98), (1243, 138), (1248, 166), (1190, 206), (1078, 250)]); glot = PX([(1078, 250), (1190, 206), (1248, 166), (1268, 150), (1312, 236), (1088, 312), (1076, 308)]).difference(s.poly(79).buffer(.3))
        turf = PX([(937, 351), (977, 337), (982, 353), (942, 369)])                      # 두 컨테이너 사이 인조잔디 연습 자리
        lane = LineString([(1122, 2347), (1117.0, 2362), (1116.4, 2400), (1116.8, 2440), (1115.0, 2455), (1110.6, 2463.4)]).buffer(2.0, cap_style=2, join_style=1); half = Polygon([(a, b) for a, b in ((1000, 2380), *[tuple(q) for q in PX([(1077, 217), (1191, 173), (1190, 180)]).exterior.coords[:2]], (1300, 2380))])      # 여중 서쪽 가장자리를 따라 다리까지 가는 찻길
        z = [("gco", gco), ("gcb", gcb.difference(gco).intersection(half)), ("gcb", gcb.difference(gco).difference(half)), ("glot", lane), ("fsand2", gsand.difference(gcb)), ("glot", glot), ("aturf", turf), ("court", court), ("fsand", FIELD.difference(court)), ("ygard", s.gard), ("ypave", Polygon([(1000.6, 2327), (1022, 2326), (1022, 2340), (1006, 2341), (1003.4, 2360), (1001.4, 2340)])), ("yasph", unary_union([ybld.difference(s.gard).difference(s.stand), front])), ("pstrip", ROADS_.buffer(8.9, single_sided=False).intersection(STREAM.buffer(22)).difference(ROADS_.buffer(3.4)).difference(Polygon([(980, 2520), (1050, 2520), (1050, 2640), (940, 2640)]))), ("lot", unary_union([s.poly(106), s.poly(171)]).buffer(6, join_style=2)), ("wast", Polygon([(1240, 2175), (1375, 2242), (1344, 2289), (1211, 2269)])), ("parking", unary_union([s.poly(162), s.poly(163)]).convex_hull.buffer(3)), ("wbed", s.water), ("bankg", s.bank), ("yasph", Polygon([(1024, 2566), (1064, 2530), (1300, 2443), (1330, 2470), (1262, 2606), (1150, 2640), (1082, 2606)]).difference(ROADS_.buffer(6.0, cap_style=2)).difference(unary_union([Polygon(r[7]).buffer(0) for r in R if Polygon(r[7]).buffer(0).area > 200 and Point(1160, 2540).distance(Polygon(r[7]).buffer(0)) < 170]).buffer(1.6, join_style=2))), ("side_r", LineString([(1146.5, 2333.0), (1156.0, 2326.5), (1241.5, 2147.5)]).buffer(1.3, cap_style=2))]
        done = Polygon(); Z = []
        for k, g in z: g = g.difference(done).buffer(0); Z.append((k, g)); done = unary_union([done, g.buffer(.01)])
        s.areas = [(k, list(q.exterior.coords)) for k, g_ in Z for q in polys(g_) if q.area > 1] + s.areas; s.kindmap = {k: k for k in s.cz}; s.clear = unary_union([g_ for k, g_ in Z] + [deck.buffer(1.0), SITE.buffer(1.0)]); s.gco = gco; s.glot = glot; s.PX = PX; s.nopole = unary_union([SITE.buffer(2), s.clear, front.buffer(2)]); s.gymp = gym; s.front = front; s.walk2 = walk_
    def base(s, x, z):
        """바다를 메운 평평한 땅. 운동장은 한 뼘 낮고, 물길은 둑 사이로 패어 있어요"""
        import shapely; x, z = np.asarray(x, float), np.asarray(z, float); P = shapely.points(x, z); h = np.full(np.shape(x), Y0); df = shapely.distance(P, FIELD); h = h - (Y0 - YF) * np.clip(1 - df / 2.6, 0, 1); d = shapely.distance(P, STREAM); return h - 2.7 * sstep(SW_ / 2, SW_ / 2 - 5.2, d) - .55 * sstep(1.9, 1.3, shapely.distance(P, CHAN))
BRN, WHT, CRM, YEL = M("#6e3430", "brick"), M("#eceae4", "stucco"), M("#e8e2d0", "stucco"), PL("#dcc02a")
def bands(k, f, L, y0, H, floors, bay=4.2, frame="#e9ebea", bars=True, name=None, x0=0., x1=None, low=None, rail=None):
    """교실 벽: 흰 기둥 사이로 층마다 창 한 줄, 창 밑은 밤색 벽돌 띠. 창살은 가로 하나·세로 셋"""
    G, D = k.G, k.D; x1 = L if x1 is None else x1; n = max(1, int(round((x1 - x0) / bay))); w = (x1 - x0) / n; fh = (H - y0) / floors; fr_ = PL(frame)
    for j in range(floors):
        yb = y0 + fh * j; k.wall(f, x0, x1, yb + (.0 if j else -.8), yb + .32, WHT); k.wall(f, x0, x1, yb + .32, yb + 1.05, BRN); k.wall(f, x0, x1, yb + fh - .38, yb + fh, WHT); f.box(G, x0, x1, yb + fh - .2, yb + fh, .0, .07, WHT, skip="b"); f.box(D, x0, x1, yb + 1.0, yb + 1.09, .0, .06, WHT, skip="b")
        for i in range(n):
            a, b = x0 + w * i + .22, x0 + w * (i + 1) - .22; k.wall(f, a - .02, b + .02, yb + 1.05, yb + fh - .38, PL("#7c9094"), "wide", z=-.02, n=4, ch=fh - 1.43, sash="white")
            if bars:
                for q in np.linspace(a, b, 5): f.box(D, q - .03, q + .03, yb + 1.08, yb + fh - .38, .0, .05, fr_, skip="tb")
                for h_ in (1.09, 1.05 + (fh - 1.43) * .62, fh - .44): f.box(D, a, b, yb + h_ - .03, yb + h_ + .03, .0, .05, fr_, skip="b")
    for i in range(n + 1): x = x0 + w * i; f.box(G, max(x0, x - .24), min(x1, x + .24), y0 - .8, H, .0, .12, WHT, skip="b")
def block(k, P, floors, H, frame, roofc, face=7.0, skip=lambda a, b: False, endcol=None, copper=None, rail=None):
    """교사 한 채: 긴 벽은 교실 창 띠, 짧은 벽은 민벽과 작은 창"""
    r = ring_cw(P); n = len(r); y0 = Y0 + .12; G = k.G
    for i in range(n):
        a, b = r[i], r[(i + 1) % n]; f, L = k.fr(a, b)
        if skip(a, b) or L < .25: continue
        if L > face: bands(k, f, L, y0, H, floors, frame=frame, rail=rail)
        else:
            k.wall(f, 0, L, y0 - .8, H, endcol or CRM)
            if L > 3.6: [k.win(f, L / 2 - .7, L / 2 + .7, y0 + (H - y0) / floors * j + 1.2, y0 + (H - y0) / floors * j + 2.3, n=2, glass="#6d8288", frame=frame) for j in range(floors)]
    k.flat(P.buffer(-.02), H - .25, M(roofc, "stucco")); top = M(copper or "#d9d6cc", "stone")
    for i in range(n): f, L = k.fr(r[i], r[(i + 1) % n]); f.box(G, -.05, L + .05, H - .3, H + .55, -.22, .06, WHT if not copper else CRM, skip="b"); f.box(G, -.08, L + .08, H + .55, H + .66, -.26, .1, top)
def tank(k, x, z, w, d, h, y, col="#dfe2e0"): b = sbox(x - w / 2, z - d / 2, x + w / 2, z + d / 2); k.slab(b, y, y + h, M(col, "stucco"), top=M("#4f9a72", "stucco"))
def main_hall(k, S):
    """본관(4층)·뒤 교사동·파란 지붕 다리·체육관·조회대"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; H = Y0 + 13.9; P = S.poly(157).union(S.poly(84)).buffer(.05).buffer(-.05); P = max(polys(P), key=lambda g: g.area); block(k, P.simplify(.2), 4, H, "#e9ebea", "#4f9a72", copper="#b4623c", skip=lambda a, b: min(a[0], b[0]) > 1101.0)
    # 동쪽 끝 벽: 크림색 민벽에 학교 이름, 북쪽 칸만 창
    f, L = k.fr((1102.1, 2356.4), (1102.1, 2348.2)); f = Fr(f.uv(0, .03), f.t, f.n); k.wall(f, 0, L, Y0 - .6, H + .5, CRM)
    f2, L2 = k.fr((1104.6, 2348.2), (1104.2, 2338.2)); f2 = Fr(f2.uv(0, .03), f2.t, f2.n); k.wall(f2, 0, L2, Y0 - .6, H + .5, CRM); m = L2 * .36
    for j in range(4):
        yb = Y0 + .12 + 3.45 * j; f2.box(G, m, L2 - .2, yb + .35, yb + 1.05, .0, .03, BRN, skip="b"); [k.win(f2, a, b, yb + 1.12, yb + 2.45, n=2, glass="#6d8288", frame="#dfe2e2") for a, b in ((m + .25, m + 2.4), (m + 3.1, L2 - .5))]
    [f2.box(G, x - .12, x + .12, Y0 - .5, H + .5, .0, .07, CRM, skip="b") for x in (m, L2 - .12)]
    for i, c in enumerate("신흥중학교"): W.sign(f2, m + .75 + i * (L2 - m - 1.5) / 4, H - .12, .05, .92, .92, c, ("#e8e2d0", "#2f4a63"), bare=True)
    # 남쪽 가운데 현관: 튀어나온 칸, 둥근 파란 비가림, 조회대까지 계단
    f, L = k.fr((1059.2, 2361.4), (1050.1, 2361.5)); k.wall(f, 1.2, L - 1.2, Y0 + .1, Y0 + 2.9, PL("#46585e"), "glass", z=.14, n=5, ch=2.8, sash="silver"); f.box(G, .6, L - .6, Y0 + 2.95, Y0 + 3.35, .0, 1.6, WHT, skip="b"); f.box(G, .8, L - .8, Y0 - .3, Y0 + .14, .0, 2.0, M("#b9b4a8", "slab"), skip="b")
    c = np.array(f.uv(L / 2, 0)); out = f.n; ff = Fr(f.uv(L / 2, 2.2), f.t, f.n); st, bl = PL("#c9cfd2"), M("#4f86b4", "rib"); n = 10; R_, ln = 2.6, 11.0; A = [(R_ * math.cos(math.pi * i / n), 2.6 + 1.25 * math.sin(math.pi * i / n)) for i in range(n + 1)]; yy = Y0
    for (a, b), (c_, d) in zip(A, A[1:]): q = [ff.p(a, yy + b, 0), ff.p(a, yy + b, ln), ff.p(c_, yy + d, ln), ff.p(c_, yy + d, 0)]; G.quad(*q, bl); G.quad(*q[::-1], PL("#9fc0d8"))
    for z in np.arange(.1, ln + .1, 2.7):
        for (a, b), (c_, d) in zip(A, A[1:]): k.beam(ff.p(a, yy + b, z), ff.p(c_, yy + d, z), .06, .06, st)
        [ff.box(G, x - .05, x + .05, yy - .6, yy + 2.62, z - .05, z + .05, st, skip="") for x in (-R_, R_)]
    # 조회대: 운동장 쪽으로 나온 높은 단과 계단
    pz = 7.2; ff.box(G, -4.4, 4.4, YF - .3, Y0 + .32, pz, pz + 5.4, M("#c4c0b6", "stone"), skip="b"); ff.box(G, -4.4, 4.4, Y0 + .32, Y0 + .38, pz, pz + 5.4, M("#a9685a", "slab")); W.raster.append(([ff.uv(-4.4, pz), ff.uv(4.4, pz), ff.uv(4.4, pz + 5.4), ff.uv(-4.4, pz + 5.4)], Y0 + .38))
    for sg in (-1, 1):
        for i in range(5): h_ = Y0 + .3 - .19 * i; ff.box(G, *sorted((sg * (4.4 + .32 * i), sg * (4.4 + .32 * (i + 1)))), YF - .3, h_, pz + .6, pz + 3.4, M("#b9b5aa", "step"), skip="b"); W.raster.append(([ff.uv(sg * (4.4 + .32 * i), pz + .6), ff.uv(sg * (4.4 + .32 * (i + 1)), pz + .6), ff.uv(sg * (4.4 + .32 * (i + 1)), pz + 3.4), ff.uv(sg * (4.4 + .32 * i), pz + 3.4)], h_))
        ff.box(D, *sorted((sg * 4.36, sg * 4.3)), Y0 + .38, Y0 + 1.4, pz + 3.4, pz + 5.36, PL("#cfd4d6"), skip="b")
    [ff.box(D, -4.36, 4.36, Y0 + h_, Y0 + h_ + .05, pz + 5.28, pz + 5.34, PL("#cfd4d6"), skip="") for h_ in (.85, 1.35)]; [ff.box(D, x - .03, x + .03, Y0 + .38, Y0 + 1.4, pz + 5.28, pz + 5.34, PL("#cfd4d6"), skip="b") for x in np.linspace(-4.3, 4.3, 9)]
    a, b = ff.uv(-4.4, pz + 5.31), ff.uv(4.4, pz + 5.31); W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(Y0 - 1, 2), round(Y0 + 2, 2)])
    # 스탠드: 운동장 북쪽 가장자리 세 단과 하늘색·흰색 그늘막
    for x0, x1 in ((1008.6, 1046.6), (1063.4, 1102.6)):
        za = lambda x: 2368.9 - (x - 1007.4) * .0221
        a = (x0, za(x0)); b = (x1, za(x1)); g, L = k.fr(a, b); g = g if g.n[1] > 0 else k.fr(b, a)[0]
        for i in range(3): h_ = Y0 - .02 - .21 * i; g.box(G, 0, L, YF - .4, h_, 1.3 * i, 1.3 * (i + 1) + .25, M("#c0bcb1", "step"), skip="b"); W.raster.append(([g.uv(0, 1.3 * i), g.uv(L, 1.3 * i), g.uv(L, 1.3 * (i + 1) + .25), g.uv(0, 1.3 * (i + 1) + .25)], h_))
        m = int(L / 2.7)
        for i in range(m):
            u0, u1 = L * i / m + .08, L * (i + 1) / m - .08; q = [g.p(u0, Y0 + 2.75, .1), g.p(u1, Y0 + 2.75, .1), g.p(u1, Y0 + 2.35, 2.2), g.p(u0, Y0 + 2.35, 2.2)]; c = PL("#e6ecee" if i % 2 else "#a9c4d6"); G.quad(*q[::-1], c); G.quad(*q, shade(c, .15)); [k.beam(g.p(u, Y0 - .1, .25), g.p(u, Y0 + 2.7, .25), .06, .06, PL("#c9cfd2")) for u in (u0, u1)]
def annex(k, S):
    """뒤 교사동(4층), 파란 지붕 다리, 체육관, 급식실 옆 지붕길"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; H = Y0 + 13.6; block(k, S.poly(160).simplify(.8), 4, H, "#e9ebea", "#4f9a72", copper="#b4623c"); tank(k, 1047, 2309, 12, 5, 2.6, H - .2)
    # 다리: 2층 높이로 두 건물을 이어요. 청록 유리벽, 파란 지붕
    a, b = np.array([1049.6, 2323.0]), np.array([1050.0, 2338.0]); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); L = float(np.linalg.norm(b - a)); y1, y2 = Y0 + 3.4, Y0 + 6.6
    for sg in (-1, 1):
        o = a + n * sg * 1.5; f = Fr(tuple(o), t, n * sg) if False else k.fr(tuple(a + n * sg * 1.5), tuple(b + n * sg * 1.5))[0]; f = f if f.n @ (n * sg) > 0 else k.fr(tuple(b + n * sg * 1.5), tuple(a + n * sg * 1.5))[0]; k.wall(f, 0, L, y1, y2, M("#5f9a9a", "plain"), "glass", cw=1.5, ch=3.2, sash="silver"); f.box(G, 0, L, y1 - .35, y1 + .5, .0, .06, WHT, skip="b")
    pl = Polygon([tuple(a + n * 1.5), tuple(b + n * 1.5), tuple(b - n * 1.5), tuple(a - n * 1.5)]); k.flat(pl, y1 - .35, WHT, down=True); k.slab(pl.buffer(.25, join_style=2), y2, y2 + .22, M("#4a86bd", "rib"))
    for s_ in (.33, .67):
        for sg in (-1, 1): q = a + t * L * s_ + n * sg * 1.2; k.cyl(q[0], q[1], .2, .2, Y0 - .3, y1 - .3, WHT, n=10); W.fences.append([round(float(q[0]), 2), round(float(q[1]), 2), .3, round(Y0 - 1, 2), round(Y0 + 3, 2)])
    # 체육관: 흰 둥근 지붕, 위는 살구색 판에 청록 띠, 아래는 회색 돌
    g0, H = Y0 + .1, Y0 + 10.6; r = ring_cw(Polygon(GYM)); ap, tl = M("#cf8d62", "panel"), PL("#5aa9a8")
    for i in range(4):
        f, L = k.fr(r[i], r[(i + 1) % 4]); k.wall(f, 0, L, g0 - .8, g0 + 5.2, M("#c9c6bf", "panel")); k.wall(f, 0, L, g0 + 5.2, g0 + 7.2, PL("#7c9298"), "wide", cw=1.6, ch=2.0, sash="silver"); k.wall(f, 0, L, g0 + 7.2, H, ap); f.box(G, 0, L, g0 + 7.1, g0 + 7.4, .0, .08, tl, skip="b"); f.box(G, 0, L, H - .32, H, .0, .1, tl, skip="b"); m = max(2, int(round(L / 5.2)))
        for j in range(m + 1): x = L * j / m; f.box(G, max(0, x - .16), min(L, x + .16), g0 + 5.2, H, .0, .09, tl, skip="b")
    n = 10; f, L = k.fr(r[0], r[1]); lng = [k.fr(r[i], r[(i + 1) % 4]) for i in range(4)]; f, L = min(lng, key=lambda q: q[1]); dp = max(q[1] for q in lng); A = [(L / 2 + (L / 2 + .3) * math.cos(math.pi * i / n), H + 1.9 * math.sin(math.pi * i / n)) for i in range(n + 1)]; rf = M("#eef0f0", "rib")
    for (a_, b_), (c_, d_) in zip(A, A[1:]): q = [f.p(a_, b_, .3), f.p(a_, b_, -dp - .3), f.p(c_, d_, -dp - .3), f.p(c_, d_, .3)]; G.quad(*q[::-1], rf) if np.cross(q[1] - q[0], q[3] - q[0])[1] < 0 else G.quad(*q, rf); G.tri(f.p(L / 2, H, .28), f.p(a_, b_, .28), f.p(c_, d_, .28), ap); G.tri(f.p(L / 2, H, -dp - .28), f.p(c_, d_, -dp - .28), f.p(a_, b_, -dp - .28), ap)
    f, L = max(((f_, L_) for f_, L_ in lng if L_ < dp - 2), key=lambda q: q[0].n[1]); k.wall(f, L / 2 - 2.2, L / 2 + 2.2, g0, g0 + 2.6, PL("#3c4a50"), "wide", z=.05, n=4, ch=2.6, sash="silver"); f.box(G, L / 2 - 3, L / 2 + 3, g0 + 2.8, g0 + 3.1, .0, 1.6, M("#dfe2e2", "panel"), skip="b"); k.board(f, L / 2 - 1.7, L / 2 + 1.7, g0 + 3.3, g0 + 4.0, "체육관", "#c9c6bf", "#2f4a63", z=.02, dep=.05)
    q = S.poly(83); k.slab(q.buffer(.2, join_style=2), Y0 + 3.0, Y0 + 3.2, M("#dfe4e4", "rib"), bottom=True); rr = ring_cw(q); [k.cyl(p[0], p[1], .09, .09, Y0 - .2, Y0 + 3.0, PL("#b9c0c3"), n=7) for p in rr]
def outer(k, S):
    """운동장 둘레: 실내 야구 연습장, 창고, 농구 골대, 축구 골문, 야구 그물, 담장, 나무"""
    from shapely.geometry import MultiPoint
    hf, G, D, W = k.hf, k.G, k.D, k.W
    for i, H, wc, rc, nm in ((156, 5.4, "#d8d4c8", "#8a3f3c", "실내야구연습장"), (159, 4.2, "#e2e2dc", "#e6e8e6", None)):
        P = S.poly(i); r = ring_cw(P); yb = min(hf(*p) for p in r) - .5
        for j in range(len(r)): f, L = k.fr(r[j], r[(j + 1) % len(r)]); k.wall(f, 0, L, yb, Y0 + H, M(wc, "rib")); 
        c, t_ = np.array(P.centroid.coords[0]), None; e = max(range(4), key=lambda j: math.dist(r[j], r[(j + 1) % 4])); a, b = np.array(r[e]), np.array(r[(e + 1) % 4]); a2, b2 = np.array(r[(e + 3) % 4]), np.array(r[(e + 2) % 4]); m0, m1 = (a + a2) / 2, (b + b2) / 2; up = 1.5 if i == 156 else .6; t_ = (b - a) / np.linalg.norm(b - a) * .4; rf = M(rc, "rib")
        for p, q in ((a, b), (a2, b2)): Q = [V(p[0] - t_[0], Y0 + H, p[1] - t_[1]), V(q[0] + t_[0], Y0 + H, q[1] + t_[1]), V(m1[0] + t_[0], Y0 + H + up, m1[1] + t_[1]), V(m0[0] - t_[0], Y0 + H + up, m0[1] - t_[1])]; G.quad(*Q, rf); G.quad(*Q[::-1], shade(rf, .25))
        for p, q, m_ in ((a, a2, m0), (b, b2, m1)): T = [V(p[0], Y0 + H, p[1]), V(q[0], Y0 + H, q[1]), V(m_[0], Y0 + H + up, m_[1])]; G.tri(*T, M(wc, "rib")); G.tri(*T[::-1], M(wc, "rib"))
        if nm: f, L = max((k.fr(r[j], r[(j + 1) % len(r)]) for j in range(len(r))), key=lambda q: (q[1] > 15) * 10 - q[0].n[1]); k.board(f, L / 2 - 3.2, L / 2 + 3.2, Y0 + H - 1.3, Y0 + H - .4, nm, "#d8d4c8", "#2b3a55", z=.02, dep=.05); k.wall(f, L / 2 - 1.8, L / 2 + 1.8, YF, YF + 2.7, PL("#8f9698"), "shutter", z=.03, n=1, ch=2.7)
    # 파란 농구장
    for x in (1011.2, 1028.6):
        s_ = 1 if x < 1020 else -1; z = 2381.3; k.beam((x, YF - .2, z), (x, YF + 3.4, z), .16, .16, PL("#4a5c78"), G); k.beam((x, YF + 3.2, z), (x + s_ * 1.1, YF + 3.4, z), .1, .1, PL("#4a5c78"), G); f = Fr((x + s_ * 1.1, z), (0, 1)); f.box(G, -.9, .9, YF + 2.9, YF + 4.0, -.03, .03, PL("#f2f2ee"), skip=""); n = 10
        for i in range(n): a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; k.beam((x + s_ * 1.38 + .23 * math.cos(a0), YF + 3.05, z + .23 * math.sin(a0)), (x + s_ * 1.38 + .23 * math.cos(a1), YF + 3.05, z + .23 * math.sin(a1)), .025, .025, PL("#e0632a"))
        W.fences.append([round(x, 2), round(z, 2), .2, round(YF - 1, 2), round(YF + 3, 2)])
    wl = PL("#eef2f4"); ln = lambda a, b, w=.07: decal(k, LineString([a, b]).buffer(w / 2, cap_style=2), wl, lift=.06, st=6.0); C = [(1010.6, 2376.9), (1029.0, 2376.5), (1029.3, 2385.8), (1010.8, 2386.2)]; [ln(C[i], C[(i + 1) % 4]) for i in range(4)]; ln((1019.8, 2376.7), (1020.0, 2386.0)); decal(k, Point(1019.9, 2381.3).buffer(1.7).difference(Point(1019.9, 2381.3).buffer(1.63)), wl, lift=.03)
    # 축구 골문 둘
    for x, s_ in ((1016.0, 1), (1100.0, -1)):
        z0, z1 = 2412.0, 2418.4
        for p, q in (((x, YF, z0), (x, YF + 2.3, z0)), ((x, YF, z1), (x, YF + 2.3, z1)), ((x, YF + 2.3, z0), (x, YF + 2.3, z1)), ((x, YF + 2.3, z0), (x - s_ * 1.5, YF, z0)), ((x, YF + 2.3, z1), (x - s_ * 1.5, YF, z1))): k.beam(p, q, .11, .11, PL("#f2f4f4"), G)
        for i in range(1, 12): z = z0 + (z1 - z0) * i / 12; k.beam((x, YF + 2.3, z), (x - s_ * 1.5, YF, z), .012, .012, PL("#dfe3e3"))
        for i in range(1, 5): u = i / 5; k.beam((x - s_ * 1.5 * u, YF + 2.3 * (1 - u), z0), (x - s_ * 1.5 * u, YF + 2.3 * (1 - u), z1), .012, .012, PL("#dfe3e3"))
        W.fences.append([round(x, 2), z0, round(x, 2), z1, round(YF - 1, 2), round(YF + 2, 2)])
    # 연습장 옆 흰 컨테이너 둘과 흰 천막(위성사진)
    for c_, d_, w_, l_, h_ in (((1074.4, 2471.9), (.93, -.36), 5.6, 7.2, 2.7), ((1094.0, 2466.0 - 1.2), (.93, -.36), 5.2, 6.6, 2.7)):
        g = Fr(c_, d_); yb = hf(*c_); g.box(G, -w_ / 2, w_ / 2, yb - .3, yb + h_, -l_ / 2, l_ / 2, M("#dfe2e2", "rib"), skip="b", top=M("#eceeee", "rib")); g.box(D, -w_ / 2 - .05, w_ / 2 + .05, yb + h_ - .16, yb + h_ + .05, -l_ / 2 - .05, l_ / 2 + .05, PL("#c6cbcc"), skip="b"); [g.box(D, u, u + 1.1, yb + 1.0, yb + 1.9, z_, z_ + .06, PL("#5f7681"), skip="b") for u in (-1.9, .8) for z_ in (-l_ / 2 - .05, l_ / 2)]; g.box(D, -.5, .5, yb, yb + 2.05, -l_ / 2 - .06, -l_ / 2, PL("#8d979b"), skip="b"); W.raster.append(([g.uv(-w_ / 2, -l_ / 2), g.uv(w_ / 2, -l_ / 2), g.uv(w_ / 2, l_ / 2), g.uv(-w_ / 2, l_ / 2)], yb + h_))
    # 남동쪽 야구 그물: 초록 기둥과 그물
    grn = PL("#2f6a4a")
    for P in ([(1078.6, 2455.9), (1092.0, 2461.0), (1101.8, 2452.4), (1097.3, 2434.4)],):
        l = LineString(P); n = int(l.length / 3.6); pt = [l.interpolate(l.length * i / n) for i in range(n + 1)]
        for q in pt: k.beam((q.x, YF - .2, q.y), (q.x, YF + 7.2, q.y), .12, .12, grn, G)
        for a, b in zip(pt, pt[1:]):
            for h_ in np.arange(.1, 7.21, .59): k.beam((a.x, YF + h_, a.y), (b.x, YF + h_, b.y), .014, .014, grn)
            for u in np.arange(.16, 1, .165): k.beam((a.x + (b.x - a.x) * u, YF + .1, a.y + (b.y - a.y) * u), (a.x + (b.x - a.x) * u, YF + 7.2, a.y + (b.y - a.y) * u), .012, .012, grn)
            W.fences.append([round(a.x, 2), round(a.y, 2), round(b.x, 2), round(b.y, 2), round(YF - 1, 2), round(YF + 4, 2)])
    # 담: 서·남쪽은 회색 벽돌담 위 초록 철망, 북쪽은 황토색 벽돌담
    def fence(P, col, h, mesh=None, step=3.2, cap="#cfc9ba"):
        l = LineString(P); n = max(1, int(round(l.length / step))); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]
        for a, b in zip(pt, pt[1:]):
            L = float(np.linalg.norm(b - a)); f = Fr(tuple(a), (b - a) / L); y = min(hf(*a), hf(*b)); y1 = max(hf(*a), hf(*b)) + h; f.box(G, 0, L, y - .4, y1, -.1, .1, M(col, "brick"), skip="b"); f.box(G, 0, L, y1, y1 + .08, -.14, .14, PL(cap)); f.box(G, -.16, .16, y - .4, y1 + .12, -.16, .16, M(col, "brick"), skip="b"); W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(y - 1, 2), round(y1 + 1, 2)])
            if mesh: f.box(D, -.03, .03, y1, y1 + mesh, -.03, .03, grn); [f.box(D, 0, L, y1 + h_, y1 + h_ + .03, -.015, .015, grn) for h_ in np.arange(.15, mesh, .38)]; [f.box(D, u - .008, u + .008, y1, y1 + mesh, -.01, .01, grn, skip="tb") for u in np.arange(.3, L, .3)]
    fence([(1000.4, 2300.0), (1001.4, 2340.0), (1009.0, 2476.0)], "#b9b2a4", 1.5, 1.2); fence([(1000.4, 2300.0), (1000.0, 2266.0), (1088.0, 2309.0), (1129.0, 2329.0)], "#b0855a", 2.0); fence([(1140.2, 2333.9), (1147.6, 2331.6), (1156.6, 2324.6), (1246.0, 2137.6)], "#b0855a", 2.2); fence([(1010.4, 2504.4), (1030.8, 2498.4), (1071.8, 2482.2), (1105.0, 2467.2), (1112.2, 2462.2)], "#b9b2a4", 1.4, 1.2); fence([(1112.2, 2462.2), (1107.4, 2364.0), (1112.4, 2348.6)], "#b9b2a4", .5, 1.2)
def gates(k, S):
    """교문: 거친 돌을 쌓은 기둥 셋씩, 까만 쇠문, 길 이름판, 현수막 기둥. 왼쪽이 신흥여중(37), 오른쪽이 신흥중(38)"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; st, cp, ir = M("#b9b8b6", "rubble"), M("#cfcecb", "stone"), PL("#1d1f21"); f = Fr((1139.2, 2343.3), (-.12, -.993)); y = Y0; f = f if f.n[0] > 0 else Fr((1139.2, 2343.3), (.12, .993)); sg = 1 if f.t[1] < 0 else -1      # f.t = 남 → 북, f.n = 바깥(동쪽)
    X = lambda u: u * sg
    for u, w, h in ((-7.3, .5, 2.15), (-5.7, .5, 2.15), (-.75, .5, 2.2), (.75, .55, 2.25), (6.9, .8, 2.3)):
        x = X(u); f.box(G, x - w + .05, x + w - .05, y - .4, y + h, -.37, .37, PL("#8f8e8c"), skip="b"); m_ = 6; [f.box(G, x - w - .03 * (i % 2), x + w + .03 * (i % 2), y - .3 * (i == 0) + h * i / m_ + .015, y + h * (i + 1) / m_ - .015, -.42 - .03 * (i % 2), .42 + .03 * (i % 2), M(("#bcbbb9", "#b0afad", "#c4c3c0")[(i + int(abs(u) * 3)) % 3], "stucco"), skip="") for i in range(m_)]; f.box(G, x - w - .1, x + w + .1, y + h, y + h + .2, -.52, .52, cp); W.fences.append([round(float(v), 2) for v in (*f.uv(x - w, 0), *f.uv(x + w, 0))] + [round(y - 1, 2), round(y + 3, 2)])
    f.box(D, *sorted((X(.45), X(1.05))), y + 1.0, y + 1.5, .42, .46, PL("#5b5148"), skip="b"); W.sign(f, X(.75), y + 1.25, .47, .56, .4, "신흥중학교", ("#5b5148", "#e6d9b0")); f.box(D, *sorted((X(-5.85), X(-5.55))), y + .7, y + 1.7, .42, .45, PL("#3f4242"), skip="b")
    for u, t in ((-7.3, "37"), (.75, "38")): x = X(u); f.box(D, x - .5, x + .5, y + 2.5, y + 3.0, -.03, .03, PL("#1f4a3a"), skip=""); W.sign(f, x, y + 2.75, .04, .98, .48, "인항로24번길 " + t, ("#1f4a3a", "#ffffff"))
    for a, b in ((-6.75, -6.25), (-1.2, -1.75), (6.05, 4.6), (1.35, 1.6)):                                              # 까만 쇠문(열어 둔 모습)
        a, b = sorted((X(a), X(b))); [f.box(D, a, b, y + h_, y + h_ + .05, -.1, -.05, ir, skip="") for h_ in (.12, .8, 1.35)]; [f.box(D, x - .015, x + .015, y + .1, y + 1.4, -.09, -.06, ir, skip="") for x in np.arange(a + .04, b, .13)]; W.fences.append([round(float(v), 2) for v in (*f.uv(a, -.08), *f.uv(b, -.08))] + [round(y - 1, 2), round(y + 2, 2)])
    for u in (-5.2, -.7, .75, 7.6): x = X(u); k.cyl(*f.uv(x, .62), .045, .045, y - .1, y + 4.9, PL("#c3c9cc"), n=8)
    for a, b, t, c in ((-5.15, -.75, "신흥여자중학교", "#b03a4a"), (.8, 7.55, "신흥중학교", "#2f4a8a")): a, b = sorted((X(a), X(b))); f.box(D, a, b, y + 3.75, y + 4.65, .6, .63, PL("#f0f1f3"), skip=""); W.sign(f, (a + b) / 2, y + 4.2, .64, b - a - .3, .7, t, ("#f0f1f3", c)); W.sign(f, (a + b) / 2, y + 4.2, .59, b - a - .3, .7, t, ("#f0f1f3", c), back=True)
    # 경비실
    c = (1130.6, 2334.2); g = Fr(c, (.9, .43)); g = g if g.n[1] > 0 else Fr(c, (-.9, -.43)); g.box(G, -1.6, 1.6, y - .3, y + 2.5, -1.1, 1.1, M("#dcd9cf", "panel"), skip="b"); g.box(G, -1.95, 1.95, y + 2.5, y + 2.75, -1.45, 1.45, WHT); k.win(g, .2, 1.4, y + 1.0, y + 2.1, n=2, glass="#5f7f88", frame="#c9cdce") if False else g.box(D, -1.2, .4, y + 1.0, y + 2.1, 1.1, 1.12, PL("#5f7f88"), skip="b"); g.box(D, .7, 1.4, y + .05, y + 2.1, 1.1, 1.12, PL("#7c878a"), skip="b"); W.sign(g, 0, y + 2.32, 1.12, 2.6, .28, "학교 방문은 여기에서", ("#dcd9cf", "#2f6fb0")); W.fences += [[round(float(v), 2) for v in (*g.uv(a, b), *g.uv(c_, d))] + [round(y - 1, 2), round(y + 3, 2)] for a, b, c_, d in ((-1.6, 1.1, 1.6, 1.1), (1.6, 1.1, 1.6, -1.1), (1.6, -1.1, -1.6, -1.1), (-1.6, -1.1, -1.6, 1.1))]
    for i in range(7): decal(k, LineString([(1118.0 + i * .95, 2331.8 + i * .42), (1116.4 + i * .95, 2335.2 + i * .42)]).buffer(.24, cap_style=2), PL("#eceae2"), lift=.03)
def barrel(k, C, H, rise, wall, roof, base):
    """둥근 지붕 강당"""
    G = k.G; r = ring_cw(Polygon(C)); E = [k.fr(r[i], r[(i + 1) % 4]) for i in range(4)]; f, L = min(E, key=lambda q: q[1]); dp = max(q[1] for q in E); n = 12
    for g, L_ in E:
        k.wall(g, 0, L_, Y0 - .6, Y0 + 3.4, base); k.wall(g, 0, L_, Y0 + 3.4, H, wall); k.wall(g, .6, L_ - .6, H - 2.4, H - .9, PL("#6f868c"), "wide", z=.03, cw=1.6, ch=1.5, sash="white"); m = max(2, int(L_ / 5.5)); [g.box(G, max(0, L_ * j / m - .2), min(L_, L_ * j / m + .2), Y0 - .5, H, .0, .16, base, skip="b") for j in range(m + 1)]
    A = [(L / 2 + (L / 2 + .4) * math.cos(math.pi * i / n), H + rise * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a_, b_), (c_, d_) in zip(A, A[1:]): q = [f.p(a_, b_, .4), f.p(a_, b_, -dp - .4), f.p(c_, d_, -dp - .4), f.p(c_, d_, .4)]; G.quad(*(q[::-1] if np.cross(q[1] - q[0], q[3] - q[0])[1] < 0 else q), roof); G.tri(f.p(L / 2, H, .38), f.p(a_, b_, .38), f.p(c_, d_, .38), wall); G.tri(f.p(L / 2, H, -dp - .38), f.p(c_, d_, -dp - .38), f.p(a_, b_, -dp - .38), wall)
def girls(k, S):
    """신흥여자중학교 교사: 흰 벽, 밤색 벽돌 띠, 노란 창틀. 북쪽 담은 물결무늬 흰 쇠 울타리에 파란 조각"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; P = S.poly(81); block(k, P.simplify(.5), 4, Y0 + 14.2, "#5a5e62", "#8f9ea6", rail="#e0c22a"); f, L = k.fr((1221.0, 2374.9), (1187.8, 2361.2)); f = f if f.n[1] < 0 else k.fr((1187.8, 2361.2), (1221.0, 2374.9))[0]; W.sign(f, L * .5, Y0 + 14.35, .1, 9.5, 1.1, "신흥여자중학교", ("#eceae4", "#2b3a58"), bare=True); q = S.poly(158).difference(P); [k.slab(g, Y0 - .5, Y0 + 3.5, M("#d9dcdc", "panel"), top=M("#5f8fb0", "stucco")) or k.slab(g.buffer(.12, join_style=2).difference(g.buffer(-.25)), Y0 + 3.3, Y0 + 3.75, PL("#3f7fb0")) for g in polys(q) if g.area > 8]
    b_ = S.poly(79); mr = list(b_.minimum_rotated_rectangle.buffer(-1.6, join_style=2).exterior.coords)[:4]; barrel(k, mr, Y0 + 10.2, 2.6, M("#c98a4a", "panel"), M("#3f8f68", "rib"), M("#d9d6cc", "stucco"))
    F_ = [(1137.8, 2350.9), (1146.0, 2354.0), (1147.6, 2349.4), (1163.2, 2348.4), (1166.4, 2350.8), (1182.0, 2357.0), (1208.0, 2367.4), (1236.0, 2378.6)]; l = LineString(F_); n = int(l.length / 2.4); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]; wh, bl = PL("#f2f4f4"), PL("#3f86b8"); rng = np.random.default_rng(37)
    for a, b in zip(pt, pt[1:]):
        L = float(np.linalg.norm(b - a)); f = Fr(tuple(a), (b - a) / L); y = min(hf(*a), hf(*b)); f.box(G, 0, L, y - .4, y + .45, -.13, .13, M("#c6c3ba", "stone"), skip="b"); f.box(D, -.04, .04, y + .45, y + 1.85, -.04, .04, wh); W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(y - 1, 2), round(y + 2, 2)])
        for h_ in (.5, 1.75): f.box(D, 0, L, y + h_, y + h_ + .04, -.02, .02, wh, skip="")
        for j in range(5):                                                      # 물결살
            P_ = [(L * u, y + .58 + .22 * j + .13 * math.sin(u * 2 * math.pi + j * .9)) for u in np.linspace(0, 1, 7)]; [k.beam(f.p(p[0], min(p[1], y + 1.74), 0), f.p(q_[0], min(q_[1], y + 1.74), 0), .022, .022, wh) for p, q_ in zip(P_, P_[1:])]
        for _ in range(3): u, h_ = rng.uniform(.2, L - .5), y + rng.uniform(.65, 1.5); f.box(D, u, u + .34, h_, h_ + .09, -.03, .03, bl, skip="")
def girls_yard(k, S):
    """신흥여중 남쪽 마당: 농구장 흰 줄과 골대, 두 줄 주차칸(위성사진)"""
    wl = PL("#eef0ee"); r = list(S.gco.exterior.coords)[:4]; ln = lambda a, b, w=.07: decal(k, LineString([a, b]).buffer(w / 2, cap_style=2), wl, lift=.07, st=6.0); [ln(r[i], r[(i + 1) % 4]) for i in range(4)]; r = [np.array(q) for q in r]; m0, m1 = (r[0] + r[1]) / 2, (r[2] + r[3]) / 2; ln(tuple(m0), tuple(m1)); c = (m0 + m1) / 2; decal(k, Point(c).buffer(1.8).difference(Point(c).buffer(1.73)), wl, lift=.07)
    for e, o in ((( r[0] + r[3]) / 2, c), ((r[1] + r[2]) / 2, c)):
        d = (o - e) / np.linalg.norm(o - e); p = e - d * .6; y = k.hf(*p); q = p + d * 1.3; k.beam((p[0], y - .2, p[1]), (p[0], y + 3.3, p[1]), .16, .16, PL("#3c4a5c"), k.G); k.beam((p[0], y + 3.2, p[1]), (q[0], y + 3.4, q[1]), .1, .1, PL("#3c4a5c"), k.G); f = Fr(tuple(q), (-d[1], d[0])); f.box(k.G, -.9, .9, y + 2.9, y + 4.0, -.03, .03, PL("#f2f2ee"), skip=""); k.W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), .2, round(y - 1, 2), round(y + 3, 2)])
    for A, B, L_ in (((1084, 268), (1254, 203), 17), ((1088, 308), (1282, 236), 16)):
        a, b = (np.array(S.PX([q, (q[0] + 1, q[1]), (q[0], q[1] + 1)]).exterior.coords[0]) for q in (A, B)); t = (b - a) / np.linalg.norm(b - a); n = np.array([t[1], -t[0]]); n = n if n[1] < 0 else -n; d = 0.
        while d < np.linalg.norm(b - a):
            q = a + t * d; g = LineString([tuple(q), tuple(q + n * 5)]).buffer(.06, cap_style=2)
            if S.glot.contains(g): decal(k, g, wl, lift=.06, st=8.0)
            d += 2.5
def stream(k, S):
    """물길(용현갯골수로): 풀밭 둔치 가운데의 좁은 콘크리트 도랑, 학교 쪽은 막돌 비탈, 길 쪽은 돌벽과 나무 데크 보도, 자줏빛 바닥에 노란 활 아치가 솟은 걷는 다리"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; l = CHAN; clip = Polygon(OUT).buffer(-1); n = int(l.length / 3.2); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]; wt = M("#6d8a84", "plain"); rng = np.random.default_rng(38)
    k.flat(l.buffer(1.0, cap_style=2).intersection(clip), 0, wt, hf=lambda a, b: hf(a, b) + .10)
    st = [M(c, "stone") for c in ("#c9bda0", "#b7ad98", "#d4c9ae", "#aea48e")]
    for i in range(n):
        a, b = pt[i], pt[i + 1]; t = (b - a) / np.linalg.norm(b - a); m = np.array([-t[1], t[0]]); m = m if m[1] < 0 else -m; L = float(np.linalg.norm(b - a))
        if not clip.contains(Point(a)): continue
        for sg in (-1, 1): q = a + m * 1.35 * sg; f = Fr(tuple(q), t); y = hf(*(a + m * 2.4 * sg)); f.box(G, 0, L, y - .7, y + .06, -.12, .12, M("#b5b1a6", "stucco"), skip="b")
    # 학교 쪽 둑: 비탈을 따라 비스듬히 박힌 막돌(돌마다 네 귀를 비탈 높이에 맞춰요)
    n2 = int(STREAM.length / 3.0); p2 = [np.array(STREAM.interpolate(STREAM.length * i / n2).coords[0]) for i in range(n2 + 1)]
    for a, b in zip(p2, p2[1:]):
        t = (b - a) / np.linalg.norm(b - a); m = np.array([-t[1], t[0]]); m = m if m[1] < 0 else -m; L = float(np.linalg.norm(b - a))
        if not clip.contains(Point(a)) or S.deck.distance(Point(*(a + m * 11))) < 1.6: continue
        for j in range(6):
            u = rng.uniform(0, .5)
            while u < L:
                w, d_ = rng.uniform(.5, 1.05), rng.uniform(.34, .46); o = a + t * (u + w / 2) + m * (SW_ / 2 - 4.7 + j * .86 + rng.uniform(-.1, .1)); u += w + rng.uniform(.02, .3)
                if rng.random() < .12: continue
                r_ = rng.uniform(-.16, .16); t2, m2 = t * math.cos(r_) + m * math.sin(r_), m * math.cos(r_) - t * math.sin(r_); up = rng.uniform(.05, .17); C = [o + t2 * w * sx * .5 * rng.uniform(.8, 1.05) + m2 * d_ * sy * rng.uniform(.8, 1.05) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = [V(c[0], hf(*c) + up * rng.uniform(.7, 1.1), c[1]) for c in C]; Bt = [V(c[0] + (c[0] - o[0]) * .12, hf(*c) - .12, c[1] + (c[1] - o[1]) * .12) for c in C]; col = st[int(rng.integers(4))]
                if np.cross(np.subtract(T[1], T[0]), np.subtract(T[2], T[0]))[1] < 0: T, Bt = T[::-1], Bt[::-1]
                G.quad(*T, col); [G.quad(Bt[i], Bt[(i + 1) % 4], T[(i + 1) % 4], T[i], shade(col, .12)) for i in range(4)]
    br, br2, ye = M("#8a5a58", "wood"), PL("#5b2f28"), PL("#e6b52a"); a, b = BRG - BT * 16.7, BRG + BT * 16.7; f = Fr(tuple(a), BT); L = 33.4; y = Y0 + .12; hw = 3.6
    f.box(G, 0, L, y - .55, y, -hw, hw, PL("#5d5f5c"), top=br); [f.box(D, u, u + .02, y, y + .006, -hw, hw, PL("#5d3f3e"), skip="b") for u in np.arange(.3, L, .3)]
    for sg in (-1, 1):
        N = 18; A = [(5.4 + 22.6 * i / N, y + 3.4 * math.sin(math.pi * i / N) - .25) for i in range(N + 1)]; zz = lambda v: sg * (hw + .22 - .5 * max(0, (v - y) / 3.4)); [k.beam(f.p(p[0], p[1], zz(p[1])), f.p(q[0], q[1], zz(q[1])), .26, .36, ye, G) for p, q in zip(A, A[1:])]; [k.beam(f.p(p[0], p[1], zz(p[1])), f.p(p[0], y, sg * (hw - .05)), .05, .05, ye) for p in A[2:-2:2]]
        for u in np.arange(0, L + .1, 2.25): f.box(D, u - .07, u + .07, y, y + 1.15, sg * (hw - .15) - .07, sg * (hw - .15) + .07, br2)
        [f.box(D, 0, L, y + h_, y + h_ + .08, sg * (hw - .15) - .03, sg * (hw - .15) + .03, M("#5a3a2c", "wood"), skip="") for h_ in (.28, .55, .82, 1.1)]; W.fences.append([round(float(v), 2) for v in (*f.uv(0, sg * (hw - .15)), *f.uv(L, sg * (hw - .15)))] + [round(y - 1.5, 2), round(y + 2, 2)])
    for u in (13.5, 19.9): top = y + 3.4 * math.sin(math.pi * (u - 5.4) / 22.6) - .25; k.beam(f.p(u, top, -hw + .3), f.p(u + 3.2 if u < 16 else u - 3.2, top + .1, hw - .3), .16, .2, ye, G)      # 위에서 엇갈려 잇는 살
    [k.cyl(*f.uv(-1.6, z), .24, .2, y - .3, y + .42, M("#b9b6ae", "stone"), n=10) for z in (-1.9, 0, 1.9)]
    # 길 쪽: 나무 데크 보도와 갈색 가로살 울타리, 학교 쪽: 흰 쇠난간
    for side in (1, -1):
        off = SW_ / 2 + (.25 if side > 0 else .3); a_, b_ = STREAM.parallel_offset(off, "left"), STREAM.parallel_offset(off, "right"); ln = a_ if (a_.centroid.y > b_.centroid.y) == (side > 0) else b_; m = int(ln.length / 2.1); p = [np.array(ln.interpolate(ln.length * i / m).coords[0]) for i in range(m + 1)]
        for a, b in zip(p, p[1:]):
            seg = LineString([a, b])
            if not clip.contains(seg) or S.deck.buffer(.6).intersects(seg) or SITE.buffer(.4).intersects(seg): continue
            g_ = Fr(tuple(a), (b - a) / np.linalg.norm(b - a)); L_ = float(np.linalg.norm(b - a)); sz = 1 if g_.n[1] > 0 else -1; y = Y0; W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(y - 2, 2), round(y + 2, 2)])
            if side > 0:
                g_.box(D, -.08, .08, y - .3, y + 1.14, -.08, .08, PL("#8a4034")); [g_.box(D, 0, L_, y + h_, y + h_ + .09, -.03, .03, PL("#4a3026"), skip="") for h_ in (.28, .56, .84)]; g_.box(G, 0, L_ + .02, y - .1, y + .07, *sorted((sz * .1, sz * 2.1)), PL("#6b5a4c"), top=M("#8d7460", "wood")); W.raster.append(([g_.uv(0, sz * .1), g_.uv(L_, sz * .1), g_.uv(L_, sz * 2.1), g_.uv(0, sz * 2.1)], y + .07))
                g_.box(G, 0, L_ + .02, y - 2.6, y - .05, *sorted((-sz * .15, sz * .1)), M("#b9ae96", "ashlar"), skip="bt")
            else: g_.box(D, -.03, .03, y - .3, y + 1.1, -.03, .03, PL("#e6e9e9")); [g_.box(D, 0, L_, y + h_, y + h_ + .05, -.02, .02, PL("#e6e9e9"), skip="") for h_ in (.4, .75, 1.05)]
def parking_row(k, S):
    """물길 옆길 북쪽의 직각 주차칸과 세워 둔 차"""
    hf, W = k.hf, k.W; rng = np.random.default_rng(66); l = ROADS_; ln = [q for q in (l.parallel_offset(3.6, "left"), l.parallel_offset(3.6, "right"))]; ln = min(ln, key=lambda q: q.centroid.y); d = 30.0
    while d < ln.length - 90:
        p, q = ln.interpolate(d), ln.interpolate(d + .5); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); n = n if n[1] < 0 else -n; a = np.array([p.x, p.y])
        if LineString([tuple(BRG), tuple(BRG - BT * 40)]).distance(Point(*(a + t * 1.2 + n * 2.6))) > 7.6:
            decal(k, LineString([tuple(a), tuple(a + n * 5.0)]).buffer(.06, cap_style=2), PL("#ecebe4"), lift=.03, st=8.0)
            if rng.random() < .62: c = a + t * 1.2 + n * 2.6; W.car(float(c[0]), hf(*c), float(c[1]), math.atan2(-n[1], n[0]) + (math.pi if rng.random() < .3 else 0))
        d += 2.4
def roadside(k, S):
    """인항로24번길 둘레: 은빛 금속 덩이 더미, 흰 블록 담과 관목, 회색 골판 가림막, 파란 지붕 초소, 콘크리트 담"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; P = S.poly(106); sil = [M(c, "stucco") for c in ("#c9cdd0", "#b9bec2", "#d6d9da")]; rng = np.random.default_rng(106); u = np.array([.884, .467]); v = np.array([-.467, .884]); c = np.array(P.centroid.coords[0])
    for i in range(-9, 10):
        for j in range(-6, 7):
            o = c + u * (i * 8.2) + v * (j * 5.6 + (1.5 if i % 3 == 0 else 0)); f = Fr(tuple(o), u); q = Polygon([f.uv(-2.6, -2.5), f.uv(2.6, -2.5), f.uv(2.6, 2.5), f.uv(-2.6, 2.5)])
            if P.buffer(1).contains(q) and rng.random() < .9: h = float(rng.choice([1.9, 2.4, 2.8])); f.box(G, -2.6, 2.6, Y0 - .1, Y0 + h, -2.5, 2.5, sil[int(rng.integers(3))]); [f.box(D, -2.62, 2.62, Y0 + h * w - .02, Y0 + h * w + .02, -2.52, 2.52, PL("#8f9599"), skip="tb") for w in (.25, .5, .75)]; W.raster.append(([tuple(z) for z in list(q.exterior.coords)[:4]], Y0 + h))
    def line(P_, step, fn):
        l = LineString(P_); n = max(1, int(round(l.length / step))); pt = [np.array(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]
        for a, b in zip(pt, pt[1:]): L = float(np.linalg.norm(b - a)); fn(Fr(tuple(a), (b - a) / L), L, max(hf(*a), hf(*b)), min(hf(*a), hf(*b))); W.fences.append([round(float(v_), 2) for v_ in (*a, *b)] + [round(min(hf(*a), hf(*b)) - 1, 2), round(max(hf(*a), hf(*b)) + 3, 2)])
    cw = M("#a9aeb0", "rib"); line([(1178.5, 2327.0), (1216.0, 2250.0), (1251.0, 2176.0)], 2.4, lambda f, L, y, y_: (f.box(G, 0, L, y_ - .3, y + 3.0, -.04, .04, cw, skip="b"), f.box(D, -.07, .07, y_ - .3, y + 3.1, -.12, .12, PL("#7a6248"))))
    line([(916.0, 2262.0), (876.0, 2338.0), (858.0, 2374.0)], 4.0, lambda f, L, y, y_: (f.box(G, 0, L, y_ - .3, y + 2.5, -.12, .12, M("#d9d8d2", "stucco"), skip="b"), f.box(G, 0, L, y + 2.5, y + 2.58, -.16, .16, M("#c5c3bb", "stone"))))
    for a, b in (((1172.6, 2326.5), (1211.0, 2247.5)),):
        l = LineString([a, b]); [bush_mark(G, l.interpolate(d).x + rng.uniform(-.6, .6), hf(*l.interpolate(d).coords[0]) + rng.uniform(.6, 1.6), l.interpolate(d).y + rng.uniform(-.6, .6), rng.uniform(.8, 1.4), "shrub", 1.1) for d in np.arange(0, l.length, .9)]
    g = Fr((1159.0, 2306.0), (.44, -.9)); y = Y0; g.box(G, -1.8, 1.8, y - .2, y + .9, -1.8, 1.8, M("#b9b6ae", "stone")); g.box(G, -1.5, 1.5, y + .9, y + 3.2, -1.5, 1.5, M("#e8e2d0", "stucco"), skip="b"); g.box(D, -1.1, 1.1, y + 1.7, y + 2.8, -1.53, 1.53, PL("#5f7f88"), skip="b")
    for i in range(4): q = [(-2, -2), (2, -2), (2, 2), (-2, 2)]; a, b = q[i], q[(i + 1) % 4]; T = [g.p(a[0], y + 3.2, a[1]), g.p(b[0], y + 3.2, b[1]), g.p(0, y + 4.4, 0)]; G.tri(*T, M("#2f62a8", "tiles")); G.tri(*T[::-1], M("#2f62a8", "tiles"))
    W.fences += [[round(float(v_), 2) for v_ in (*g.uv(-1.8, z), *g.uv(1.8, z))] + [round(y - 1, 2), round(y + 3, 2)] for z in (-1.8, 1.8)]
def trees(S):
    """나무 [x, z, 키, 갈래]: 위성사진에서 읽은 자리"""
    T = []; add = lambda L, h, k, st: [T.append((float(q.x), float(q.y), h, k)) for q in (LineString(L).interpolate(d) for d in np.arange(st * .4, LineString(L).length, st))]
    add([(1003.2, 2335), (1006.0, 2372), (1011.6, 2470)], 7.5, "zelkova", 6.2); add([(1110.6, 2352), (1109.4, 2366), (1113.4, 2450)], 7.0, "zelkova", 5.6); add([(1010, 2364.6), (1046, 2363.8)], 5.0, "maple", 5.0); add([(1064, 2363.2), (1099, 2362.4)], 5.2, "zelkova", 5.4); add([(1026, 2288), (1030, 2306)], 7.0, "zelkova", 5.5); add([(1090, 2313.4), (1124, 2329.6)], 5.0, "pine", 5.0)
    T += [(1038, 2298, 7.5, "maple"), (1044, 2299, 7, "zelkova"), (1073, 2312, 6.5, "zelkova"), (1086, 2318, 6, "oldpine"), (1093, 2325, 5.5, "oldpine"), (1072, 2328, 6, "maple"), (1117, 2349, 8.5, "pine"), (1121, 2346.5, 6.5, "zelkova"), (1125, 2352, 3.6, "oldpine"), (1129, 2354, 3.4, "oldpine"), (1132.6, 2347.6, 3.8, "oldpine"), (1130.0, 2345.4, 3.6, "oldpine")]
    ln = STREAM.parallel_offset(SW_ / 2 + 2.3, "left"); ln = ln if ln.centroid.y > STREAM.centroid.y else STREAM.parallel_offset(SW_ / 2 + 2.3, "right"); T += [(q.x, q.y, 7.6, "cherry") for q in (ln.interpolate(d) for d in np.arange(6, ln.length - 40, 9.0)) if S.deck.distance(q) > 3.5]
    return T
def post(W, hf, S, zone):
    k = Kit(W, hf); S.trees = [(x, float(hf(x, z)), z, h, t) for x, z, h, t in trees(S)]; main_hall(k, S); annex(k, S); outer(k, S); gates(k, S); girls(k, S); girls_yard(k, S); stream(k, S); roadside(k, S); parking_row(k, S)
    c = (1077.5, 2322.0); k.slab(Point(c).buffer(3.1), Y0 - .1, Y0 + .3, M("#a5a296", "stone"), top=M("#6b5a42", "stucco"))                      # 북쪽 뜰의 둥근 꽃밭
    for r_, n, kd in ((2.5, 14, "azalea"), (1.5, 9, "azalea"), (.5, 3, "shrub")): [bush_mark(k.G, c[0] + r_ * math.cos(a), Y0 + .5, c[1] + r_ * math.sin(a), .42, kd, .9) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    return k
