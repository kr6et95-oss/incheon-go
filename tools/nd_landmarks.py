"""내동 성공회성당(1956) 걸어 보기 장면의 땅 높이와 자리: make_town.py naedong 과 make_walk_naedong.py 가 함께 써요. (AI 생성 아님, 2026-12-27)

자리·윤곽: 국토교통부 건물 자료, 길: OpenStreetMap(ODbL), 땅 높이: Copernicus GLO-30 에 거리 사진(2025-07)에서 읽은 높이 차이를 얹음.
좌표 = 지도 좌표(x 동쪽 m, z 남쪽 m). 성당 좌표: u = 후진(북동) → 종탑(남서), v = 동쪽 옆, y = 위.
"""
import json, math, os
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from townkit import V, M, Fr, PL, ring_cw, out_n, shade, tint
import bd_landmarks as BD
from bd_landmarks import sstep, polys
HERE = BD.HERE
OUT = [(690, 96), (742, -44), (850, -62), (1010, -58), (1160, -52), (1178, 60), (1166, 128), (1010, 214), (948, 322), (840, 346), (722, 296), (690, 190)]
WALK = [(706, 100), (752, -28), (852, -46), (1010, -42), (1146, -36), (1162, 60), (1150, 116), (1000, 200), (938, 306), (842, 330), (734, 284), (706, 188)]
# ── 성당 좌표 ─────────────────────────────────────────────────────────────────────
A_, B_, O_ = np.array([-.453, .891]), np.array([.891, .453]), np.array([842.2, 156.05]); FL = 29.15; YARD = 29.0
W = lambda u, v: tuple(float(q) for q in O_ + A_ * u + B_ * v)
def UV(x, z): d = np.array([x, z], float) - O_; return float(d @ A_), float(d @ B_)
KEEP = [(813.6, 192.9), (815.2, 185.4), (819.2, 165.8), (820.6, 156.4), (819.3, 149.6), (824.6, 151.2), (833.8, 147.4), (835.5, 144.0), (846.0, 143.8), (852.5, 147.0), (857.8, 152.5), (857.6, 157.0), (855.2, 163.5), (852.6, 168.9), (847.8, 177.8), (845.2, 183.2), (842.4, 189.6), (834.2, 184.0), (821.2, 202.0), (816.4, 196.5)]
WEST = LineString([(813.6, 192.9), (815.2, 185.4), (819.2, 165.8), (820.6, 156.4), (819.3, 149.6)]); GATE = np.array([815.0, 194.7])
def yard_y(x, z):
    """마당: 성당 둘레는 평평하고, 서쪽 담 밑과 정문 쪽으로 비스듬히 올라가요"""
    x, z = np.asarray(x, float), np.asarray(z, float)
    if x.shape == (): d = WEST.distance(Point(float(x), float(z))); g = math.hypot(float(x) - GATE[0], float(z) - GATE[1]); return YARD + max(1.45 * float(sstep(5.2, .4, d)), 1.75 * float(sstep(17, 1.0, g)))
    return np.array([float(yard_y(a, b)) for a, b in zip(x.ravel(), z.ravel())]).reshape(x.shape)
CTL = [(812.4, 137.5, 29.6), (815.2, 146.8, 30.1), (816.9, 156.5, 30.45), (815.5, 165.7, 30.6), (811.6, 185.2, 30.8), (810.0, 197.3, 30.75), (801.5, 204.5, 31.1), (789.9, 221.0, 30.7), (786.7, 229.1, 30.2), (823.1, 207.1, 28.9), (829.5, 213.5, 27.4), (836.4, 226.4, 25.0), (845.6, 245.6, 22.6), (851.0, 265.4, 21.2),
       (859.1, 167.9, 26.1), (866.0, 166.9, 25.5), (880.9, 169.9, 23.5), (910.2, 178.6, 20.4), (916.6, 180.3, 20.0), (892.3, 203.3, 21.4), (864.8, 245.7, 21.6), (799.4, 107.8, 27.4), (788.3, 86.4, 25.6), (824.0, 141.0, 30.0), (850.0, 183.0, 27.0), (828.0, 200.0, 29.2), (850.8, 112.5, 21.5), (857.9, 145.6, 24.6), (846.0, 135.0, 25.8)]
# 인천광역시교육청 학생교육문화회관(인현동): 둥근 지붕 공연장, 둥근 로비, 휘어진 돌벽 전시관, 체육관, 교실동, 타원 건물. 자리는 지도 윤곽과 위성사진
_arc = lambda c, r, a0, a1, n=18, r2=None: [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + (r2 or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
HALL = {"east": Polygon([(1052.0, -48.0), (1085.0, -55.0), (1096.0, -10.2), (1062.6, -2.4)]), "west": Polygon([(972.1, -36.8), (1018.0, -45.0), (1025.4, -15.5), (978.9, -3.6)]), "north": Polygon([(964.4, -59.6), (1051.6, -79.8), (1055.0, -67.2), (1050.4, -66.0), (1052.4, -49.0), (1017.6, -45.4), (969.0, -40.2)]), "oval": Polygon(_arc((1036.2, -34.4), 8.8, 0, 360, 28, 12.0)[:-1])}
HALL["drum"] = Polygon(_arc((1075.0, -3.6), 10.0, 0, 360, 30)[:-1]).difference(HALL["east"]).buffer(0); HALL["ann"] = Polygon([(1056.4, 2.6), (1058.4, 7.2), (1061.6, 10.8), (1065.8, 13.2), (1070.6, 14.4), (1076.7, 13.6), (1079.2, 7.8), (1078.0, 2.0), (1066.0, 0.0)]).difference(unary_union([HALL["east"], HALL["drum"]])).buffer(0)
HALL = {k_: max(g_.geoms, key=lambda q: q.area) if g_.geom_type != "Polygon" else g_ for k_, g_ in HALL.items()}
DAISO = Polygon([(1066.6, 36.2), (1090.0, 37.5), (1091.0, 55.5), (1066.4, 54.6)])
class Site:
    def __init__(s, HB, D):
        s.OUT, s.WALK = OUT, WALK; P2 = lambda q: [tuple(p) for p in q]; h = BD.Heights.__new__(BD.Heights)
        from scipy.ndimage import gaussian_filter as gf
        h.HB = HB; h.g = gf(HB.gnd, .8); P = np.array(CTL, float); h.P = P[:, :2]; d = P[:, 2] - HB.val(h.g, P[:, 0], P[:, 1]); r = np.linalg.norm(h.P[:, None] - h.P[None], axis=-1); h.k = 26.0; h.w = np.linalg.solve(np.exp(-r / h.k) + np.eye(len(P)) * .03, d); s.H = h
        s.roads = [(k, P2(r), {}) for k, r in D["roads"] if len(r) > 1]; s.areas = [(k, P2(a)) for k, a in D["areas"] if len(a) > 3]; s.buildings = [(k, n, h_, l, P2(r)) for k, n, h_, l, r in D["buildings"]]
        s.R = json.load(open(os.path.join(HERE, "data", "real_harbor.json"), encoding="utf-8"))["b"]; s.poly = lambda i: Polygon(s.R[i][7]).buffer(0); s.yard = Polygon(KEEP).buffer(0); s.keep = [s.yard]
        own = [12485, 12483, 12486, 12487]; dai = [13716, 13717, 13718, 13719, 13720, 13721, 13722]; s.nobuild = unary_union([s.poly(i).buffer(-.5) for i in own + dai + [13687]] + [q.buffer(-.4) for q in HALL.values()] + [DAISO.buffer(-.4)]); s.solid = unary_union([s.poly(i) for i in own] + list(HALL.values()) + [DAISO]); s.nopole = unary_union([s.yard.buffer(1.0), Point(814.5, 195.5).buffer(8.5)]); s.trees = []
        # 바닥 구역: 학생교육문화회관 앞 광장(붉은 벽돌), 물결 벽돌 보도 · 자리는 위성사진에서 읽음(한 화소 0.158 m)
        PX = lambda P: Polygon([(1037.4 + (x - 948) * .158, -22.3 + (y - 375) * .158) for x, y in P]).buffer(0); blt = unary_union(list(HALL.values()) + [DAISO])
        plz = PX([(520, 560), (585, 505), (640, 488), (660, 600), (860, 590), (880, 560), (960, 545), (1040, 545), (1060, 500), (1270, 480), (1340, 560), (1412, 632), (1398, 668), (1085, 626), (880, 606), (520, 592)]).difference(blt); crt = unary_union([PX([(862, 350), (1035, 310), (1088, 522), (1060, 548), (960, 545), (880, 560), (862, 440)]), PX([(645, 495), (790, 465), (870, 440), (884, 560), (862, 592), (655, 602)])]).difference(unary_union([blt, plz])); rd_ = LineString([(971.7, 17.1), (1119.3, 28.6), (1139.3, 32.2)]).buffer(2.7, cap_style=2)
        wav = PX([(330, 588), (520, 592), (880, 606), (1085, 626), (1398, 668), (1412, 650), (1420, 690), (1398, 720), (1000, 700), (500, 670), (330, 660)]).difference(unary_union([plz, blt, rd_, Polygon([(970, 17.1), (1120, 28.7), (1140, 32.2), (1140, 60), (970, 60)])])); pk = Polygon([(1066.6, 31.4), (1091.6, 33.4), (1091.7, 37.4), (1066.9, 36.1)]).difference(blt)
        s.cz = dict(ndplz=("#c98a66", "bpave"), ndwav=("#9b9a94", "bpave"), ndcrt=("#b3b2ac", "slab"), ndpk=("#7f8284", "asph2")); s.kindmap = {k: k for k in s.cz}; s.areas = [(k, list(q.exterior.coords)) for k, g in (("ndplz", plz), ("ndwav", wav), ("ndcrt", crt), ("ndpk", pk)) for q in polys(g)] + s.areas; s.clear = unary_union([plz, wav, crt, pk]).buffer(.4); s.plz = plz
    def base(s, x, z): return s.H(np.asarray(x, float), np.asarray(z, float))
def post(W, hf, S, zone):
    """성당 앞 갈림(축대와 흰 울타리, 사제관 앞 붉은 벽돌담), 어린이보호구역 붉은 길, 광장의 반원 계단과 나무, 노란 횡단보도"""
    from glbkit import bush_mark
    k = BD.Kit(W, hf); G, D = k.G, k.D; S.trees = getattr(S, "trees", []); red, ye, wh = M("#b8604e", "asph2"), PL("#e2b33a"), PL("#ecebe4"); dc = lambda P, c, l=.05: BD.decal(k, P, c, lift=l, st=3.0)
    along = lambda P, st: [(np.array(l.interpolate(l.length * i / n).coords[0]), np.array(l.interpolate(l.length * (i + 1) / n).coords[0])) for l in [LineString(P)] for n in [max(1, int(round(l.length / st)))] for i in range(n)]
    fence = lambda a, b, y0, y1: W.fences.append([round(float(v), 2) for v in (*a, *b)] + [round(float(y0), 2), round(float(y1), 2)])
    # 송학로 서쪽 축대: 무늬 찍은 콘크리트 벽 위에 흰 쇠 울타리
    con, wt = M("#a9aaa6", "ashlar"), PL("#eceeee")
    for a, b in along([(803.2, 197.0), (805.4, 190.0), (808.8, 177.0), (811.6, 163.0)], 2.2):
        f, L = k.fr(a, b); f = f if f.n[0] > 0 else k.fr(b, a)[0]; g = min(hf(*a), hf(*b)); t = max(0., min(1., (a[1] - 163) / 34)); h = 1.1 + 1.5 * t; yt = hf(*((a + b) / 2)) + h; f.box(G, -.01, L + .01, g - .6, yt, -.35, .0, con, skip="b"); f.box(G, 0, L, yt, yt + .1, -.38, .04, M("#c4c4be", "stone")); f.box(D, -.04, .04, yt + .1, yt + 1.25, -.2, -.12, wt)
        for h_ in (.2, .62, 1.1): f.box(D, 0, L, yt + h_, yt + h_ + .05, -.18, -.14, wt, skip="")
        [f.box(D, u - .018, u + .018, yt + .2, yt + 1.12, -.175, -.145, wt, skip="tb") for u in np.arange(.16, L, .17)]; fence(a, b, g - 1, yt + 1.4)
    # 사제관 앞: 붉은 나무 울타리 한 칸, 마름모 구멍을 낸 붉은 벽돌담
    br, cp, wd = M("#a8553c", "brick"), M("#b9674c", "brick"), PL("#c23a30"); seg = along([(819.0, 199.0), (826.4, 204.0), (833.4, 209.2)], 2.3)
    for i, (a, b) in enumerate(seg):
        f, L = k.fr(a, b); f = f if f.n @ np.array([-.6, .8]) > 0 else k.fr(b, a)[0]; g = min(hf(*a), hf(*b)); y = hf(*((a + b) / 2)); f.box(G, -.2, .2, g - .4, y + 1.42, -.2, .2, br, skip="b"); f.box(G, -.25, .25, y + 1.42, y + 1.52, -.25, .25, cp); fence(a, b, g - 1, y + 1.6)
        if i < 2: f.box(G, 0, L, g - .4, y + .35, -.12, .12, br, skip="b"); [f.box(D, 0, L, y + h_, y + h_ + .07, -.03, .03, wd, skip="") for h_ in (.6, 1.1)]; [f.box(D, u - .04, u + .04, y + .35, y + 1.32, -.02, .05, wd, skip="b") for u in np.arange(.3, L - .1, .2)]
        else: f.box(G, 0, L, g - .4, y + 1.12, -.12, .12, br, skip="b"); f.box(G, 0, L, y + 1.12, y + 1.22, -.16, .16, cp); [f.quad(D, [(u - .1, y + h_, z), (u, y + h_ - .1, z), (u + .1, y + h_, z), (u, y + h_ + .1, z)][::(1 if z > 0 else -1)], PL("#5e2f24")) for u in np.arange(.45, L - .3, .34) for h_ in (.5, .8) for z in (.125, -.125)]
    # 붉은 칠을 한 어린이보호구역 길(개항로45번길 내리막, 송학로 남서쪽, 개항로53번길)
    def band(P, w, runs):
        l = LineString(P)
        for a, b in runs:
            if b < l.length: q = [l.interpolate(s_) for s_ in np.arange(a, b + .1, 1.0)]; dc(LineString([(p.x, p.y) for p in q]).buffer(w / 2, cap_style=2, join_style=2), red)
    band([(810.0, 197.3), (823.1, 207.1), (829.5, 213.5), (832.8, 219.8), (836.4, 226.4), (845.6, 245.6), (851.0, 265.4)], 4.7, [(5, 14), (17, 20), (22, 31), (33, 36), (38, 41), (43, 52), (54, 57), (59, 70)])
    band([(806.5, 201.0), (801.5, 204.5), (789.9, 221.0), (786.7, 229.1)], 4.6, [(3, 9), (15, 22), (25, 29)])
    band([(925.9, 232.0), (924.8, 254.0), (921.2, 267.7), (914.0, 298.0)], 4.6, [(4, 15), (18, 21), (24, 27), (31, 44)])
    # 용동 길(우현로67번길): 양쪽 노란 줄과 노랑·하양 횡단보도, 자유공원로 노란 횡단보도 둘
    l = LineString([(991.2, 120.4), (1001.0, 175.0), (1011.4, 232.8)])
    for sg in ("left", "right"): dc(l.parallel_offset(1.95, sg).buffer(.065, cap_style=2), ye, .055)
    def cross(c, t, half, n, step, w, L_, two=False):
        c, t = np.array(c, float), np.array(t, float); t /= np.linalg.norm(t); m = np.array([-t[1], t[0]])
        for i in range(n): o = c + m * ((i - (n - 1) / 2) * step); dc(LineString([tuple(o - t * L_ / 2), tuple(o + t * L_ / 2)]).buffer(w / 2, cap_style=2), wh if two and i % 2 else ye, .06)
    cross((992.7, 128.6), (.178, .984), 2, 7, .56, .5, 3.3, True)
    for c in ((1064.5, 24.3), (1002.2, 19.5)): cross(c, (.997, .078), 4, 7, .86, .45, 4.0)
    hall(k, S); daiso(k, S)
    for x, z, h in ((1070.0, 17.7, 8.0), (1078.7, 17.6, 5.4), (1087.4, 18.3, 8.6), (1093.0, 19.0, 7.6), (1100.5, 19.4, 7.4), (1050.0, 13.6, 7.0), (1036.0, 12.4, 6.6), (1020.0, 11.0, 6.6)): S.trees.append((x, float(hf(x, z)), z, h, "zelkova"))
    for P in ([(1083.4, 15.4), (1089.4, 17.0), (1101.0, 16.6), (1099.0, 11.0), (1092.0, 6.6), (1088.4, 9.0)], [(1012.0, 7.6), (1031.0, 5.4), (1031.4, 9.0), (1012.4, 11.2)]):      # 돌화단
        p = Polygon(P); r = ring_cw(p); y = max(hf(*q) for q in r) + .7; n = len(r)
        for i in range(n): f, L = k.fr(r[i], r[(i + 1) % n]); f.box(G, -.02, L + .02, y - 1.4, y, -.32, .0, M("#cbbfa8", "stone"), skip="d"); f.box(G, -.05, L + .05, y, y + .1, -.4, .06, M("#a5604a", "bpave")); fence(r[i], r[(i + 1) % n], y - 1.6, y + .8)
        k.flat(p.buffer(-.25), y - .04, M("#6f7a45", "turf")); b = p.bounds; [bush_mark(G, x, y + .35, z, .7, "shrub") for x in np.arange(b[0] + .8, b[2] - .4, 1.05) for z in np.arange(b[1] + .8, b[3] - .4, 1.05) if p.buffer(-.6).contains(Point(x, z))]
    x, z = 1074.6, 18.5; y = hf(x, z); bl = PL("#3f8fd0"); f = Fr((x, z), (.98, .2)); f.box(G, -.42, .42, y - .3, y + .5, -.42, .42, bl); f.box(G, -.3, .3, y + .5, y + 4.6, -.3, .3, bl); k.cyl(x, z, .14, .14, y + 4.6, y + 5.0, PL("#2f6fb0"), n=8, m=G); k.cyl(x, z, .75, .6, y + 5.0, y + 5.16, PL("#d5dbe0"), n=18, m=G); fence((x - .4, z), (x + .4, z), y - 1, y + 3)      # 파란 안내 기둥
    return k
def hall(k, S):
    """학생교육문화회관: 은빛 판을 두른 큰 공연장(완만한 활 모양 지붕), 둥근 로비, 휘어진 돌벽 전시관, 체육관, 교실동"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; sv, sv2, gl, stn, wh = M("#c2ccd8", "panel"), M("#aeb9c6", "panel"), M("#5f8fae", "plain"), M("#cdb49a", "slab"), M("#eceeef", "panel"); g0 = hf(1072, 15)
    def ring(P, y1, mat, style="plain", cw=3.2, ch=3.6, y0=None, sash="silver"):
        r = ring_cw(P); n = len(r)
        for i in range(n): f, L = k.fr(r[i], r[(i + 1) % n]); L > .02 and k.wall(f, 0, L, (min(hf(*r[i]), hf(*r[(i + 1) % n])) - .6) if y0 is None else y0, y1, mat, style if L > 2 else "plain", cw=cw, ch=ch, sash=sash)
        W.raster.append((np.array(r), y1)); return r
    # 큰 공연장
    P = HALL["east"]; y1 = g0 + 22.0; r = ring(P, y1, sv); c = [np.array(q) for q in list(P.exterior.coords)[:4]]; nw, ne, se, sw = c; N = 14; rise = 2.4; H_ = lambda u: y1 + .5 + rise * (1 - (2 * u - 1) ** 2); L2 = lambda a, b, u: a + (b - a) * u; ex = .8
    for i in range(N):
        u0, u1 = i / N, (i + 1) / N; a, b, c_, d = L2(nw, ne, u0), L2(nw, ne, u1), L2(sw, se, u1), L2(sw, se, u0); ax = (sw - nw) / np.linalg.norm(sw - nw) * ex; a, b, c_, d = a - ax, b - ax, c_ + ax, d + ax; G.quad(V(a[0], H_(u0), a[1]), V(d[0], H_(u0), d[1]), V(c_[0], H_(u1), c_[1]), V(b[0], H_(u1), b[1]), M("#e4e8ec", "rib"))
        for p, q, s_ in ((d, c_, 1), (a, b, -1)): T = [V(p[0], H_(u0) - .7, p[1]), V(q[0], H_(u1) - .7, q[1]), V(q[0], H_(u1), q[1]), V(p[0], H_(u0), p[1])]; G.quad(*(T if s_ > 0 else T[::-1]), PL("#d3d9df")); p0, q0 = p - ax * s_ * .98, q - ax * s_ * .98; T = [V(p0[0], y1 - .2, p0[1]), V(q0[0], y1 - .2, q0[1]), V(q0[0], H_(u1) - .3, q0[1]), V(p0[0], H_(u0) - .3, p0[1])]; G.quad(*(T if s_ > 0 else T[::-1]), sv2)
    for a, b in ((nw, sw), (se, ne)): f, L = k.fr(a, b); f = f if f.n @ (np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) - np.array(P.centroid.coords[0])) > 0 else k.fr(b, a)[0]; f.box(G, -.8, L + .8, y1 - .2, y1 + .55, -.4, .6, PL("#d3d9df"))
    f, L = k.fr(sw, se); f = f if f.n[1] > 0 else k.fr(se, sw)[0]; w = lambda x0, x1, y0, y1_, st="glass", n=4, m=gl: k.wall(f, x0, x1, g0 + y0, g0 + y1_, m, st, z=.06, n=n, ch=(y1_ - y0), sash="silver"); w(L * .30, L * .64, 11.6, 18.4, n=7); [w(L * a, L * b, 20.0, 21.3, n=5) for a, b in ((.05, .27), (.33, .62), (.68, .95))]
    for a, b in ((.04, .27), (.67, .96)): [f.box(D, L * a, L * b, g0 + 14.4 + i * .3, g0 + 14.58 + i * .3, .02, .12, PL("#8d98a4"), skip="b") for i in range(12)]
    for u in (0, .28, .655, 1): f.box(G, L * u - .3, L * u + .3, g0 - .5, y1, -.1, .35, sv2, skip="b")
    for a, b in ((se, ne), (nw, sw)):
        f, L = k.fr(a, b); f = f if f.n @ (np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) - np.array(P.centroid.coords[0])) > 0 else k.fr(b, a)[0]
        for u in np.arange(2.0, L - 1.5, 6.4): f.box(G, u - .2, u + .2, g0 - .5, y1, -.05, .28, sv2, skip="b"); u + 5.6 < L and k.wall(f, u + 1.2, u + 5.2, g0 + 3.6, g0 + 6.4, gl, "glass", z=.05, n=3, ch=2.8, sash="silver")
    # 둥근 로비와 휘어진 돌벽 전시관
    P = HALL["drum"]; ring(P, g0 + 12.4, sv); k.flat(P, g0 + 12.4, M("#c9ced2", "stucco")); r = ring_cw(P); n = len(r)
    for i in range(n):
        f, L = k.fr(r[i], r[(i + 1) % n])
        if L < 3 and f.n[1] > -.2 and f.uv(L / 2, 0)[1] > -4: [k.wall(f, .06, L - .06, g0 + a, g0 + b, gl, "glass", z=.04, n=2, ch=b - a, sash="silver") for a, b in ((1.0, 2.8), (5.0, 7.6)) if f.n[0] > -.1]; f.box(G, -.02, L + .02, g0 + 12.3, g0 + 12.8, -.2, .16, sv2)
    P = HALL["ann"]; ring(P, g0 + 5.3, stn); k.flat(P, g0 + 5.0, M("#b9b2a6", "slab")); r = ring_cw(P); n = len(r)
    for i in range(n):
        f, L = k.fr(r[i], r[(i + 1) % n]); q = f.uv(L / 2, 1.2)
        if P.buffer(.6).contains(Point(q)) or HALL["drum"].contains(Point(q)) or HALL["east"].contains(Point(q)): continue
        f.box(G, -.02, L + .02, g0 + 5.2, g0 + 5.5, -.3, .08, M("#bfa58a", "stone")); [f.box(D, 0, L, g0 + h_, g0 + h_ + .05, -.12, -.07, PL("#6f8296"), skip="") for h_ in (5.75, 6.05, 6.4)]; [f.box(D, u - .03, u + .03, g0 + 5.5, g0 + 6.45, -.13, -.06, PL("#6f8296"), skip="b") for u in np.arange(.3, L, 1.1)]
    f, L = k.fr((1070.6, 14.4), (1076.7, 13.6)); f = f if f.n[1] > 0 else k.fr((1076.7, 13.6), (1070.6, 14.4))[0]
    for i in range(3): f.box(D, .5 + i * 1.6, 1.6 + i * 1.6, g0 + 1.2, g0 + 2.6, .02, .1, PL("#1f2326"), skip="b"); f.box(D, .62 + i * 1.6, 1.48 + i * 1.6, g0 + 1.32, g0 + 2.48, .1, .11, PL(("#8fb4c9", "#d8b98a", "#a9b98f")[i]), skip="b")      # 알림판(그림은 빈 색판)
    f, L = k.fr((1076.7, 13.6), (1079.2, 7.8)); f = f if f.n[0] > 0 else k.fr((1079.2, 7.8), (1076.7, 13.6))[0]; f.box(G, L * .2, L * .72, g0 - .1, g0 + 3.1, .02, .06, PL("#3a3f45"), skip="b"); f.box(G, L * .16, L * .76, g0 + 3.1, g0 + 3.5, .0, .7, M("#bfa58a", "stone"))
    # 휘어진 벽의 파랑·하양·분홍 줄무늬(색 면)
    r0 = [(1056.4, 2.6), (1058.4, 7.2), (1061.6, 10.8)]
    for a, b, c1 in ((r0[0], r0[1], "#6fa3cf"), (r0[1], r0[2], "#d98a96")): f, L = k.fr(a, b); f = f if f.n @ np.array([-1., .5]) > 0 else k.fr(b, a)[0]; f.box(D, .1, L * .5, g0, g0 + 5.2, .02, .05, PL(c1), skip="b"); f.box(D, L * .55, L * .72, g0, g0 + 5.2, .02, .05, PL("#eef0f0"), skip="b")
    # 체육관·교실동·타원 건물
    P = HALL["west"]; ring(P, g0 + 13.5, wh, "plain"); q = [np.array(v) for v in list(P.exterior.coords)[:4]]; m0, m1 = (q[0] + q[3]) / 2, (q[1] + q[2]) / 2
    for a, b, c_, d in ((q[0], q[1], m1, m0), (m0, m1, q[2], q[3])): T = [V(a[0], g0 + (13.5 if a is q[0] else 15.0), a[1]), V(d[0], g0 + (15.0 if d is m0 else 13.5), d[1]), V(c_[0], g0 + (15.0 if c_ is m1 else 13.5), c_[1]), V(b[0], g0 + (13.5 if b is q[1] else 15.0), b[1])]; G.quad(*T, M("#f0f1f0", "rib"))
    for a, b, m in ((q[1], q[2], m1), (q[3], q[0], m0)): T = [V(a[0], g0 + 13.5, a[1]), V(b[0], g0 + 13.5, b[1]), V(m[0], g0 + 15.0, m[1])]; G.tri(*T, wh); G.tri(*T[::-1], wh)
    f, L = k.fr(q[3], q[2]); f = f if f.n[1] > 0 else k.fr(q[2], q[3])[0]; k.wall(f, 2, L - 2, g0 + 1.2, g0 + 4.6, gl, "glass", z=.05, n=16, ch=3.4, sash="silver"); k.wall(f, 2, L - 2, g0 + 9.6, g0 + 11.6, gl, "glass", z=.05, n=16, ch=2.0, sash="silver")
    P = HALL["north"]; ring(P, g0 + 15.0, wh, "shopup", cw=3.4, ch=3.7); k.flat(P, g0 + 15.0, M("#dfe2e2", "stucco"))
    P = HALL["oval"]; ring(P, g0 + 16.5, M("#9fc0d2", "plain"), "glass", cw=1.9, ch=3.6); k.flat(P.buffer(.7), g0 + 16.6, M("#e6e9ea", "stucco")); r = ring_cw(P.buffer(.7)); [k.fr(r[i], r[(i + 1) % len(r)])[0].box(G, -.02, k.fr(r[i], r[(i + 1) % len(r)])[1] + .02, g0 + 15.9, g0 + 17.0, -.3, .0, PL("#dfe4e8")) for i in range(len(r))]
    # 체육관 앞: 격자 바닥 쉼터와 흰 네모뿔 지붕
    PX = lambda P: Polygon([(1037.4 + (x - 948) * .158, -22.3 + (y - 375) * .158) for x, y in P]); p = PX([(652, 508), (776, 478), (784, 570), (664, 598)]); BD.decal(k, p, M("#6e675f", "slab"), lift=.05, st=3.0); q = [np.array(v) for v in list(p.exterior.coords)[:4]]
    for i in range(9): a, b = L2(q[0], q[1], i / 8), L2(q[3], q[2], i / 8); BD.decal(k, LineString([a, b]).buffer(.07, cap_style=2), PL("#a59d92"), lift=.075, st=3.0); a, b = L2(q[0], q[3], i / 8), L2(q[1], q[2], i / 8); BD.decal(k, LineString([a, b]).buffer(.07, cap_style=2), PL("#a59d92"), lift=.075, st=3.0)
    c = [np.array(v) for v in list(PX([(786, 462), (836, 453), (852, 528), (800, 538)]).exterior.coords)[:4]]; m = sum(c) / 4; y = hf(*m)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; T = [V(a[0], y + 3.0, a[1]), V(b[0], y + 3.0, b[1]), V(m[0], y + 5.2, m[1])]; G.tri(*T, PL("#f1f2f0")); G.tri(*T[::-1], PL("#d9dbd8")); o = a + (m - a) * .07; k.cyl(o[0], o[1], .11, .11, y - .3, y + 3.0, PL("#d5dadd"), n=8, m=G); W.fences.append([round(float(o[0]), 2), round(float(o[1]), 2), .2, round(y - 1, 2), round(y + 3, 2)])
def daiso(k, S):
    """길 안쪽으로 물러앉은 단층 큰 가게: 흰 앞벽에 빨간 테, 짙은 회색 위띠, 빨간 차양(이름은 글자로만)"""
    hf, G, D, W = k.hf, k.G, k.D, k.W; P = DAISO; r = ring_cw(P); g = max(hf(1068, 36), hf(1091, 37)) + .5; wh, gy, rd = M("#eceeee", "panel"), M("#4a5157", "rib"), PL("#c8283a")
    for i in range(4): f, L = k.fr(r[i], r[(i + 1) % 4]); k.wall(f, 0, L, min(hf(*r[i]), hf(*r[(i + 1) % 4])) - .8, g + 4.7, wh if f.n[1] < -.5 else M("#b9bec2", "rib")); k.wall(f, 0, L, g + 4.7, g + 5.7, gy)
    k.flat(P, g + 5.3, M("#8f979d", "rib")); W.raster.append((np.array(r), g + 5.7)); f, L = k.fr((1090.0, 37.5), (1066.6, 36.2)); f = f if f.n[1] < 0 else k.fr((1066.6, 36.2), (1090.0, 37.5))[0]
    f.box(G, 0, L, g + 4.55, g + 4.72, .0, .12, rd); [f.box(G, u, u + .16, g - .6, g + 4.6, .0, .12, rd) for u in (0, L - .16)]; [k.wall(f, a, b, g, g + 2.9, PL("#5f7f86"), "wide", z=.05, n=n, ch=2.9, sash="white") for a, b, n in ((1.3, 7.8, 5), (8.7, 14.6, 4), (15.5, 22.0, 5))]; W.sign(f, L / 2, g + 3.85, .1, 5.2, 1.1, "다이소", ("#eceeee", "#c8283a"), bare=True)
    for a, b in ((8.5, 14.8), (15.3, 22.2)): q = [f.p(a, g + 3.1, .05), f.p(b, g + 3.1, .05), f.p(b, g + 2.75, 1.3), f.p(a, g + 2.75, 1.3)]; G.quad(*q[::-1], PL("#b8303c")); G.quad(*q, PL("#b8303c"))
    f.box(G, 0, L, g - .9, g, .0, 1.5, M("#b3b1aa", "slab"), skip="b"); [f.box(D, a, b, g + h_, g + h_ + .05, 1.4, 1.45, PL("#2c3034"), skip="") for a, b in ((.3, 6), (8, 12.5)) for h_ in (.35, .7, 1.05)]; [f.box(D, u - .025, u + .025, g, g + 1.1, 1.4, 1.45, PL("#2c3034"), skip="b") for u in list(np.arange(.3, 6.1, .5)) + list(np.arange(8, 12.6, .5))]
    for u in np.arange(1.0, L - 1, 2.5): a, b = f.uv(u, 1.8), f.uv(u, 6.4); BD.decal(k, LineString([a, b]).buffer(.06, cap_style=2), PL("#ecebe4"), lift=.05, st=3.0)
