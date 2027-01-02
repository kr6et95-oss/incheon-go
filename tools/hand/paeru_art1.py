"""구역 ART1: 제물량로 — 인천아트플랫폼 길 쪽(C동 앞마당의 쇠 덱과 게시판 · B동 쌍박공 벽돌 창고 · 담쟁이 철골 뜰 · A동 · 유리 건물)과 '제물포구신포청사' 정류장, 제물량로218번길. (2027-01-02)

자리와 높이: 카카오 거리사진 열네 곳(2025년 7월)에서 바라본 각도를 한꺼번에 풀어 카메라와 모서리를 함께 구했어요(모서리 30곳, 남은 어긋남 0.1° 안팎). 차선과 보도 안쪽은 위성사진으로 맞췄어요.
길 틀: u = B동 길 쪽 벽의 서쪽 모서리에서 벽을 따라 남동쪽으로 잰 거리, v = 벽에서 길 쪽으로 나온 거리.
어림한 것: 마당 안쪽(덱 뒤)과 잿빛 지붕 집의 안, 건물 뒤와 옥상, 길의 오르막(양쪽 구역의 높이를 이었어요). 비운 것: 철문·게시판의 그림(작가의 작품이라 색면으로만), 행사 펼침막, 전화번호, 읽히지 않는 글씨, 앞마당의 꽃다발 조형물.
정류장 이름은 2026년 7월에 바뀐 지금 이름(제물포구신포청사)이에요."""
from cnkit import *
from paeru_china6 import wtext, lamp3, conec
from glbkit import tagged
PANE = tagged(PL("#9cc8ba"), 46); SHEET = tagged(PL("#b9c6c7"), 140)                     # 비쳐 보이는 유리 · 반투명 지붕판
O, T, N = np.array((157.47, 314.33)), np.array((.83246, .55409)), np.array((-.55409, .83246))
F0 = Fr(O, T, N); U = lambda u, v: tuple(float(q) for q in O + T * u + N * v); PU = lambda *q: Polygon([U(*p) for p in q]); uv_ = lambda p: (float((np.array(p) - O) @ T), float((np.array(p) - O) @ N))
_a, _b = np.array((216.3, 322.2)), np.array((243.4, 339.2)); _k = lambda u: tuple(float(q) for q in _a + (_b - _a) * (u - uv_(_a)[0]) / (uv_(_b)[0] - uv_(_a)[0]))
ZONE = [(101.0, 283.5), (103.5, 280.6), (117.6, 290.2), (117.6, 287.9), (120.8, 283.1), (126.9, 274.3), (147.7, 288.1), (154.3, 279.2), U(31.5, -26.8), U(31.5, -17.45), U(47.75, -17.45), U(47.75, -21.85), U(60.35, -21.85), _k(60.35), (243.4, 339.2), U(84.3, -9.0), U(95.9, -9.0), U(95.9, 7.3), U(73.2, 7.3), U(73.2, 29.5), U(-64.1, 29.5)]
GONE = [(PU((-48, -17), (-17, -17), (-17, -27), (31.4, -27), (31.4, -17.5), (60.4, -17.5), (60.4, 1.9), (-48, 1.9)), [(120, 290, .9), (160, 290, 1.2), (200, 345, 1.9)])]
KV = [(-64.1, 6.3), (-53, 6.45), (-40, 6.5), (-10, 6.72), (5, 6.93), (13, 7.03), (35, 7.2), (50, 7.36), (58.6, 7.6)]; kv = lambda u: float(np.interp(u, [p[0] for p in KV], [p[1] for p in KV]))      # 북쪽 보도 턱
CORNER = [(60.3, 7.6), (61.6, 7.25), (62.8, 6.35), (63.75, 4.6), (64.35, 1.6), (64.5, -2.0), (64.5, -30)]
KE = [(72.3, -30), (71.95, -10), (71.95, -4), (72.0, -.5), (72.3, 2.0), (73.0, 4.4), (74.2, 6.2), (76.0, 7.3), (97, 7.5)]                                              # 218번길 동쪽 턱
RD = [(-64, .31), (-50, .46), (-40, .56), (-20, .72), (0, .92), (20, 1.14), (40, 1.42), (60, 1.72), (73, 1.80), (96, 1.66)]; rd = lambda u: float(np.interp(u, [p[0] for p in RD], [p[1] for p in RD]))
CTL = [(*U(u, v), rd(u) + d) for u in (-64, -50, -36, -22, -8, 6, 20, 34, 48, 62, 73) for v, d in ((7.5, 0), (11, .02), (17, -.07 if u < 0 else -.05), (23, -.14 if u < 30 else -.08), (29.5, -.16 if u < 30 else -.1))] + [(*U(u, v), rd(u) + d) for u in (-44, -30, -16, -2, 12, 26, 40, 54) for v, d in ((3.5, .03), (.5, .05))] + [
    (*U(-58, 4), .42), (*U(-50, 3), .5), (*U(-46, -15), .5), (*U(-36, -15), .5), (*U(-24, -15), .5), (*U(-45, -8), .52), (*U(-30, -8), .62), (*U(-15, -8), .74), (*U(-4, -8), .84), (*U(-12, -15), .78), (*U(-3, -15), .9), (*U(-20, -26), .55), (*U(-10, -26), .8), (*U(10, -26), 1.05), (*U(25, -26), 1.25), (*U(25, -13), 1.25), (*U(31, -25), 1.5), (*U(40, -10), 1.55), (*U(55, -12), 1.9),
    (*U(62, 3), 1.84), (*U(62, -6), 2.0), (*U(62, -14), 2.17), (*U(62, -22), 2.36), (*U(68, 3), 1.82), (*U(68, -6), 1.99), (*U(68, -14), 2.17), (*U(68, -22), 2.37), (*U(73.5, 3), 1.95), (*U(73.5, -6), 2.12), (*U(73.5, -14), 2.3), (*U(73.5, -22), 2.5), (*U(80, -4), 2.3), (*U(90, -4), 2.25), (*U(80, -15), 2.5), (*U(82, -24), 2.7), (*U(85, 5), 1.85), (*U(95, 5), 1.72)]
YL, WH = "#dfa926", "#e9e7df"; STL = "#a3adb3"                                     # 덱·게시판 틀의 밝은 잿빛 쇠
BKR, BKD = ("#a05a43", "brick"), ("#864734", "brick"); CNC = ("#b7ad9d", "stucco")
def fence_(h, a, b, y0, y1): h.W.fences.append([*(round(float(v), 2) for v in (*a, *b)), round(float(y0), 2), round(float(y1), 2)])
def spot_(h, p, r, y0, y1): h.W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), r, round(float(y0), 2), round(float(y1), 2)])
def box(h, m, u0, u1, y0, y1, v0, v1, c, **k): F0.box(m, u0, u1, y0, y1, v0, v1, M(*c) if isinstance(c, tuple) else PL(c) if isinstance(c, str) else c, **{"skip": "", **k})
def disc_(D, f, x, y, r, z, c, n=20): [D.tri(f.p(x, y, z), f.p(x + r * math.cos(a), y + r * math.sin(a), z), f.p(x + r * math.cos(b), y + r * math.sin(b), z), c) for a, b in zip(np.linspace(0, 6.2832, n + 1), np.linspace(0, 6.2832, n + 1)[1:])]
SW = Fr(O, T, N); WE = lambda u: Fr(U(u, 0), N * -1, T)                                # WE(u): 동쪽을 보는 벽(218번길 쪽). x = -v

def build():
    h = Hand("art1", ZONE, CTL, seed=2009, join="paeru_art1", smooth=.15); h.snap = 1; W = h.W; Z = h.Z
    BL = unary_union([PU((0, -26.5), (20.24, -26.5), (20.24, 0), (0, 0)), PU((32.7, -17.3), (47.4, -17.3), (47.4, -.3), (32.7, -.3)), PU((47.4, -15.8), (59.7, -15.8), (59.7, 0), (47.4, 0)), PU((47.8, -21.7), (60.15, -21.7), (60.15, -14.7), (47.8, -14.7)), PU((-17.2, -24.5), (-3.8, -24.5), (-3.8, -15.6), (-17.2, -15.6)), PU((74.85, -8.6), (95.3, -8.6), (95.3, -1.6), (74.85, -1.6)), PU((74.85, -26.5), (83.8, -26.5), (83.8, -8.5), (74.85, -8.5))]); h.add("conc", BL.buffer(-.06, join_style=2), lift=-.03, walk=False)
    nk = [(u, kv(u)) for u in np.arange(-64.1, 58.7, 2.)] + CORNER; north = PU(*nk, (30, -30), (-64.1, -30)); east = PU(*KE, (97, -30)); ALL = north.union(east)
    # 앞마당: 갈색 벽돌 바닥, 차 대는 칸(흰 줄·파란 칸), 덱 밑
    yard = PU((-47.9, -16.5), (-3.0, -16.5), (-.05, -16.5), (-.05, .1), (-47.9, .1)).union(PU((-22.9, -16.3), (-.05, -16.3), (-.05, -27.6), (-22.9, -27.6))); brown = PU((-42.6, -9.6), (-29.5, -9.85), (-5.6, -10.7), (-5.5, -4.05), (-42.6, -4.05)); h.add("sett", brown, col="#8a6a55", mat="bpave"); h.add("conc", PU((-42.4, -12.4), (-29.9, -12.6), (-30.2, -9.9), (-42.4, -9.6)), col="#a8aaa8", lift=.0, mat="asph2")
    h.add("wblock", yard.difference(PU((-47.9, -.9), (0, -.9), (0, .2), (-47.9, .2))), col="#a9aba8", mat="slab", lift=.02)
    # 벽 아래 살구빛 판석 띠, 흰 블록 보도
    gard = PU((20.3, -26.9), (29.75, -26.9), (29.75, .15), (20.3, .15)); h.add("soil", gard, col="#6a5d45", lift=.1, walk=False); h.add("walk", PU((29.75, -27), (32.7, -27), (32.7, .3), (29.75, .3)), col="#c9c2b4", mat="slab")
    hedge = [(-52.4, -36.9), (-36.1, -12.3), (3.5, 24.6), (25.5, 47.3)]; HV = lambda u: kv(u) - .95
    bed = unary_union([PU(*[(u, kv(u) - .3) for u in np.linspace(a, b, 9)], *[(u, kv(u) - 1.5) for u in np.linspace(b, a, 9)]) for a, b in hedge]); h.add("soil", bed.intersection(north), col="#6d5f48", lift=.13, walk=False)
    h.add("walk", PU((0, .0), (20.3, .0), (20.3, 1.45), (0, 1.45)).union(PU((32.5, -.4), (47.5, -.4), (47.5, 1.3), (32.5, 1.3))), col="#d2c6b5", mat="slab"); h.add("walk", north.intersection(PU((-64.2, 1.5), (70, 1.5), (70, 9), (-64.2, 9))).union(north.intersection(PU((-64.2, -1), (59.7, -1), (59.7, 2), (-64.2, 2)))), col="#cfd1cf", mat="bpave"); h.add("walk", north, col="#c3c8c9", mat="slab"); h.add("lot", PU((75.5, -8.6), (95, -8.6), (95, -1.4), (75.5, -1.4), (75.5, -13), (74.7, -13), (74.7, -8)), col="#5f8a68", lift=.12, mat="stucco"); h.add("walk", east, col="#cfc4ae", mat="slab")
    r218 = PU((64.5, -30), (72.3, -30), (72, -4), (72.6, -1.0), (64.45, -1.0)); h.add("sett", r218, col="#9a9fa1", mat="slab"); h.add("road", Z.difference(h.used), col="#77787a", mat="asph")
    h.kerbed(("walk",), ("road", "sett"), gutter=.5, col="#bdb9ae"); [h.crossing(*U(u, v), 2.1) for u, v in ((55.2, kv(55) + .1), (64.4, 2.6), (72.4, 2.8), (-63.9, 4.2))]
    marks(h, hedge, brown); h.bake()
    deck(h); boards(h); frames(h); yard_(h); pavil(h); bdong(h); canopy(h); adong(h); glass(h); strip218(h); law(h); shelter(h); street(h, hedge)
    s_ = lambda u, v, y=.08: [round(U(u, v)[0], 2), round(h.gy(*U(u, v)) + y, 2), round(U(u, v)[1], 2)]; h.spots = {"art-stop": s_(-2, 4.3)}
    return h

def ltext(h, o, up, txt, w, hh, col, lift=.014): ftext(h, o, up, txt, w, hh, col=col, lift=lift)
def marks(h, hedge, brown):
    Q = h.paint; L = lambda pts, c=WH, w=.15, **k: Q([U(*p) for p in pts], c, w, **k); rng = np.random.default_rng(7); yv = lambda u: kv(u) + .78
    L([(u, yv(u)) for u in np.linspace(-63.9, 59.2, 60)], YL); L([(59.2, yv(59.2)), (61.6, 8.15), (63.4, 7.1), (64.6, 5.2), (65.15, 2.4)], YL); L([(72.9, 29.0), (58, 28.75), (-20, 28.75), (-64, 28.75)], YL)
    # 차로: 232번길 정지선, 화살표와 길 이름, 흰 점선
    L([(-56.9, 7.45), (-56.9, 16.7)], WH, .38)
    for v in (10.05, 13.25): L([(-56.6, v), (-46.5, v)], WH)
    for a in np.arange(-41.9, 50, 8.05):
        v1, v2 = np.interp(a, (-42, 8), (10.1, 10.65)), np.interp(a, (-42, 8), (13.3, 13.65)); -9.5 < a < 4 or L([(a, v1), (a + 3, v1)]); L([(a - 1.5, v2), (a + 1.5, v2)])
    for v, br in ((8.65, 1), (11.6, 0), (14.95, -1)):                                  # 직진(오른쪽으로 갈라짐) · 직진 · 왼쪽
        b = U(-50.6, v); d = -T; n_ = np.array((-d[1], d[0])); P = lambda a, c: tuple(np.array(b) + d * a + n_ * c); Q(Polygon([P(0, -.08), P(2.6, -.08), P(2.6, -.38), P(4.1, 0), P(2.6, .38), P(2.6, .08), P(0, .08)]), WH)
        if br: Q(Polygon([P(1.0, .05 * br), P(1.9, .55 * br), P(1.7, .8 * br), P(2.9, 1.0 * br), P(2.5, .2 * br), P(2.3, .42 * br), P(1.3, -.1 * br)]), WH)
    ltext(h, U(-48.1, 8.62), -T, "인천역", 2.3, 2.0, "#e6e4dc"); ltext(h, U(-48.1, 11.65), -T, "월미도", 2.5, 2.0, "#e6e4dc")
    for k, c in enumerate("주정차금지"): ltext(h, U(-41.5 + 2.9 * k, yv(-36) + .58), -T, c, .78, 1.9, YL)
    # 가운데 노란 줄 둘, 빗금 섬, 유턴 점선
    for d in (0, .5): L([(u, 16.75 + d) for u in np.linspace(4, 27, 8)], YL); L([(-31, 16.9 + d), (-17.5, 16.75 + d)], YL)
    L([(-17.5, 16.75), (-10.2, 15.2), (-1.2, 15.4), (4.2, 16.75)], YL, .2); L([(-17.5, 17.25), (-4.5, 18.2), (4.2, 17.25)], YL, .2)
    for a in np.arange(-13.2, 2.6, 2.35): lo = float(np.interp(a, [-17.5, -10.2, -1.2, 4.2], [16.75, 15.2, 15.4, 16.75])); hi = float(np.interp(a + 1.5, [-17.5, -4.5, 4.2], [17.25, 18.2, 17.25])); L([(a, lo), (a + 1.5, hi)], YL, .28)
    for a, b in ((-49.6, -31.3), (26.6, 38.5)): [L([(u, 17.0), (u + .55, 17.0)], WH, .22) for u in np.arange(a, b, 1.1)]
    L([(38.8, 16.75), (47.8, 16.75)], YL); L([(38.8, 17.25), (47.8, 17.25)], YL)
    # 남쪽 차로
    for v in (19.85, 22.45, 25.3): [L([(a, v), (a + 3, v)]) for a in np.arange(-52, 46, 8.05)]
    L([(48.1, 17.3), (48.1, 28.3)], WH, .4)
    # 건널목: 제물량로(교차로 서쪽), 218번길
    for v in np.arange(8.35, 28.4, .92): Q(PU((53.0, v), (57.7, v), (57.7, v + .46), (53.0, v + .46)), WH, lift=.022)
    for u in np.arange(65.25, 71.9, .95): Q(PU((u, 1.3), (u + .48, 1.3), (u + .48, 5.6), (u, 5.6)), WH, lift=.022)
    # 버스 자리: 흰 네모와 '정류장'
    L([(-9.3, yv(-9) + .2), (-9.3, 10.2), (5.1, 10.45), (5.1, yv(5) + .1)], WH); ltext(h, U(-2.0, 9.15), -T, "정류장", 2.05, 3.3, WH)
    # 218번길: 양쪽 누런 줄과 붉은 가운데 띠, 노란 오돌토돌 띠(과속방지), '30'
    L([(65.15, 2.4), (65.15, -26.2)], "#cf9a44", .16); L([(71.45, 1.2), (71.5, -8), (71.75, -26.3)], "#cf9a44", .16); L([(68.5, -3.5), (68.55, -26.2)], ("#b4735a", "bpave"), .24, lift=.01); Q(PU((65.3, -17.3), (71.5, -17.3), (71.4, -14.4), (65.3, -14.4)), ("#c8b48a", "bpave"), lift=.009, trim=False); L([(68.6, -3.4), (68.6, -1.2)], YL, .2); ltext(h, U(70.0, -2.4), N, "30", 1.6, 1.9, WH)
    Q(PU((66.9, -19.6), (67.12, -19.6), (67.12, -21.6), (66.9, -21.6)), WH)
    # 218번길 서쪽 보도의 붉은 벽돌 줄, 보도의 짙은 블록, 건널목 노란 유도 블록
    L([(63.3, -1.5), (63.3, -14.2)], ("#8f4a3c", "brick"), .26, lift=.01); L([(63.35, -15.6), (63.8, -26.2)], ("#8f4a3c", "brick"), .26, lift=.01)
    for k in range(420):
        u, v = rng.uniform(-62, 63), rng.uniform(.5, 6.2)
        if any(a - .2 < u < b + .2 for a, b in hedge) and v > 4.6 or -5.4 < u < .6 and v > 4.4 or 0 < u < 20.3 and v < 1.5 or 32.5 < u < 47.5 and v < 1.4: continue
        Q(PU((u, v), (u + .58, v), (u + .58, v + .19), (u, v + .19)), ("#9da1a3", "#b3b6b6", "#8d9193")[k % 3], lift=.006)
    ty = ("#d9ad3a", "bpave"); Q(PU((53.2, kv(55) - .75), (57.5, kv(56) - .72), (57.5, kv(56) - .36), (53.2, kv(54) - .38)), ty, lift=.012, trim=False); Q(PU((55.1, kv(55) - .75), (55.7, kv(55) - .75), (55.7, 2.0), (55.1, 2.0)), ty, lift=.012, trim=False); Q(PU((63.3, 1.5), (63.68, 1.5), (63.5, 4.4), (63.1, 4.4)), ty, lift=.012, trim=False)
    # 앞마당 차 칸
    for u in np.arange(-41.0, -6.5, 2.42): L([(u, -4.0), (u, -1.25)], WH, .12)
    L([(-43.2, -4.0), (-5.7, -4.0)], WH, .12); [Q(PU((u, -12.3), (u + 2.1, -12.35), (u + 2.1, -9.85), (u, -9.75)), "#3f7fb8", lift=.012) for u in (-39.0, -36.3, -33.6)]; [L([(u, -12.4), (u, -9.8)], WH, .12) for u in (-42.0, -39.3, -36.6, -33.9, -31.2, -29.6, -27.2, -24.8, -22.4, -14.0, -11.5)]; L([(-29.6, -9.85), (-22.4, -9.95)], WH, .12); L([(-14.0, -10.2), (-11.5, -10.3)], WH, .12)
    for u in np.arange(-40.3, -7, 2.42): Q(PU((u - .5, -1.05), (u + .5, -1.05), (u + .5, -.9), (u - .5, -.9)), "#2a2c2e", lift=.02, trim=False)
    for u, v in ((-30.2, 2.6), (12.5, 3.3), (26, 3.4), (62.9, -13.6), (48.6, 2.6), (68.2, -24.6), (-8, 12), (33, 11.8)): Q(PU((u - .3, v - .2), (u + .3, v - .2), (u + .3, v + .2), (u - .3, v + .2)), "#8a8780", lift=.012, trim=False)

def beam_(D, a, b, w, c): D.beam(F0.p(*a), F0.p(*b), w, w, PL(c) if isinstance(c, str) else c)
G0 = lambda h, u, v: h.gy(*U(u, v))
DB, DT = 2.88, 3.28                                                                    # 덱 들보 아래·위(땅에서)
def deck(h):
    """C동 앞마당을 두르는 쇠 덱: 길 쪽 · 창고 쪽 · 서쪽 · 동쪽, 난간 넷, 서쪽 꺾은 계단"""
    G, D = h.W.G, h.W.D; g = .72; y0, y1 = g + DB, g + DT; s = M(STL, "plain"); fl = M("#8f979b", "rib"); P = []
    for a, b, c, d in ((-47.7, -.15, -1.75, .32), (-45.7, -.15, -16.3, -14.4), (-47.7, -45.7, -16.3, -1.75), (-2.4, -.15, -14.4, -1.75)):
        box(h, G, a, b, y0 + .06, y1, c, d, s, top=fl); P.append((a, b, c, d))
        for v in (c, d - .1): box(h, D, a, b, y0, y1 + .02, v, v + .1, STL)
    up = lambda u, v, y=y0, w=.11: (box(h, D, u - w / 2, u + w / 2, G0(h, u, v) - .1, y, v - w / 2, v + w / 2, STL), spot_(h, U(u, v), .12, G0(h, u, v) - .3, G0(h, u, v) + 2.6))
    for u in (-47.4, -44.9, -36.3, -28.2, -20.1, -11.6, -3.4, -.5): up(u, .2)
    for u in np.arange(-44.9, 0, 8.3): up(u, -1.65)
    for u in np.arange(-41, -2, 6.4): up(u, -14.5)
    for v in (-5, -9.5, -13.8): up(-45.8, v); up(-2.3, v)
    def rl(a, b, y=None, y2=None):
        a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); n = max(1, round(L_ / 1.5)); q0 = y1 if y is None else y; q1 = q0 if y2 is None else y2
        for k in range(n + 1): q = a + (b - a) * k / n; yy = q0 + (q1 - q0) * k / n; beam_(D, (q[0], yy - .05, q[1]), (q[0], yy + 1.05, q[1]), .045, STL)
        for e, w in ((1.05, .055), (.8, .03), (.57, .03), (.34, .03), (.12, .03)): beam_(D, (a[0], q0 + e, a[1]), (b[0], q1 + e, b[1]), w, STL)
    for a, b in (((-47.6, .26), (-.2, .26)), ((-45.65, -1.7), (-2.5, -1.7)), ((-45.65, -1.7), (-45.65, -14.35)), ((-45.65, -14.35), (-2.5, -14.35)), ((-2.5, -14.35), (-2.5, -1.7)), ((-.2, .26), (-.2, -1.0)), ((-47.65, .26), (-47.65, -4.4))): rl(a, b)
    # 서쪽 계단: 아래 아홉 단(길 쪽에서 올라가) → 참 → 위 아홉 단(동쪽 덱으로)
    gs = h.gy(*U(-48, .6)) if h.Z.contains(Point(U(-48, .6))) else .46; ym = gs + 1.62; n = 9; tr = M("#8d9498", "rib")
    for k in range(n): v = -2.45 - 2.1 * (k + 1) / n; y = gs + 1.62 * (k + 1) / n; box(h, D, -52.35, -51.0, y - .05, y, v, v + .26, tr)
    for u in (-52.38, -50.97): beam_(D, (u, gs + .02, -2.3), (u, ym - .06, -4.6), .1, STL); beam_(D, (u, gs + .95, -2.35), (u, ym + 1.0, -4.6), .05, STL); [beam_(D, (u, gs + e, -2.35), (u, ym + e + .05, -4.6), .03, STL) for e in (.35, .62)]; beam_(D, (u, gs, -2.35), (u, gs + .95, -2.35), .05, STL)
    box(h, G, -52.4, -50.95, ym - .12, ym, -5.95, -4.55, s, top=tr); [beam_(D, (u, gs - .1, v), (u, ym, v), .09, STL) for u in (-52.35, -51.0) for v in (-5.9, -4.6)]; rl((-52.38, -4.6), (-52.38, -5.92), ym); rl((-52.38, -5.92), (-51.0, -5.92), ym)
    for k in range(n): u = -50.95 + 3.25 * k / n; y = ym + (y1 - ym) * (k + 1) / n; box(h, D, u, u + .4, y - .05, y, -5.9, -4.6, tr)
    for v in (-4.55, -5.92): beam_(D, (-50.95, ym - .08, v), (-47.7, y1 - .08, v), .1, STL); beam_(D, (-50.95, ym + 1.0, v), (-47.7, y1 + 1.05, v), .05, STL); [beam_(D, (-50.95, ym + e, v), (-47.7, y1 + e + .05, v), .03, STL) for e in (.35, .62)]
    box(h, G, -47.7, -45.7, y0 + .06, y1, -5.95, -4.5, s, top=fl); [fence_(h, U(*a), U(*b), gs - .4, gs + 2.0) for a, b in (((-52.4, -2.3), (-50.9, -2.3)), ((-50.9, -2.3), (-50.9, -4.5)), ((-50.9, -4.5), (-47.8, -4.5)), ((-52.4, -2.3), (-52.4, -6.0)))]
    # 덱 밑 등과 B동 벽 쪽 실외기, 작은 헛간
    for u in np.arange(-43, -2, 4.1): box(h, D, u - .35, u + .35, y0 - .05, y0 + .06, -.75, -.65, "#e6ecee")
    for k in range(5): u = -2.05; v = -1.9 - 1.25 * k; box(h, D, u, u + 1.05, y1 + .02, y1 + 1.0, v - 1.05, v, ("#e3e6e4", "stucco")); [box(h, D, u - .012, u, y1 + .12 + .1 * j, y1 + .17 + .1 * j, v - .98, v - .06, "#b9bfc1") for j in range(8)]
    gg = G0(h, -1.5, -.3); box(h, G, -2.6, -.42, gg - .1, gg + 2.1, -2.3, -.32, ("#b3a79a", "wood")); [F0.quad(G, q, M("#a39a90", "rib")) for q in ([(-2.72, gg + 2.05, -.2), (-1.5, gg + 2.6, -.2), (-1.5, gg + 2.6, -2.4), (-2.72, gg + 2.05, -2.4)][::-1], [(-1.5, gg + 2.6, -.2), (-.3, gg + 2.05, -.2), (-.3, gg + 2.05, -2.4), (-1.5, gg + 2.6, -2.4)][::-1])]; D.tri(F0.p(-2.6, gg + 2.1, -.32), F0.p(-.42, gg + 2.1, -.32), F0.p(-1.5, gg + 2.58, -.32), M("#b3a79a", "wood")); [box(h, D, a, b, gg + .05, gg + 1.95, -.32, -.29, ("#8f8175", "wood"), skip="b") for a, b in ((-1.72, -1.13), (-1.1, -.52))]; fence_(h, U(-2.6, -.3), U(-.4, -.3), gg - .3, gg + 2.3)

def boards(h):
    """덱 위로 솟은 게시판 다섯: 흰 판 · 유리 · 전광판 · 유리 · 검은 판. 뒤로 유리 지붕"""
    G, D, W = h.W.G, h.W.D, h.W; g = .72
    for kind, a, b in (("white", -42.2, -39.15), ("glass", -33.62, -30.82), ("led", -25.33, -22.35), ("glass", -17.2, -14.3), ("black", -8.95, -5.97)):
        c = STL if kind != "led" else "#2a2d30"; y0, y1 = g + 2.95, g + 6.12; fr = {"white": "#9aa4a8", "black": "#23262a", "led": "#1d1f22", "glass": STL}[kind]
        for u in (a + .06, b - .06): box(h, D, u - .07, u + .07, G0(h, u, .3) - .1, y1 + .05, .24, .38, STL); box(h, D, u - .05, u + .05, y0, y1, -2.35, -2.25, STL); spot_(h, U(u, .31), .13, .2, 3.4)
        box(h, D, a, b, y1, y1 + .09, .22, .36, STL); box(h, D, a, b, y0 - .03, y0 + .06, .24, .36, STL)
        if kind == "glass": q = [(a + .1, y0, .31), (b - .1, y0, .31), (b - .1, y1, .31), (a + .1, y1, .31)]; F0.quad(h.PN, q, PANE); F0.quad(h.PN, [(u, y - (1.9 if y > y0 + 1 else 0), v + .01) for u, y, v in q], tagged(PL("#d3e6df"), 46)); box(h, D, a, b, y0 + 1.25, y0 + 1.31, .28, .34, STL)
        else:
            box(h, G, a + .1, b - .1, y0 + .05, y1, .2, .34, fr)
            if kind == "white": box(h, D, a + .14, b - .14, y0 + .1, y1 - .05, .34, .35, "#f2f3f1", skip="b"); W.sign(F0, (a + b) / 2, y0 + 1.85, .36, 2.1, .62, "예술놀이터", ("#f2f3f1", "#1f7a5a"), bare=True); [box(h, D, a + .35 + .42 * k, a + .6 + .42 * k, y0 + .35, y0 + .6 + .12 * (k % 3), .35, .357, c2, skip="b") for k, c2 in enumerate(("#2f6fb8", "#e0a62a", "#2f8a5a", "#d8582e", "#2f6fb8", "#e6c24a"))]
            if kind == "black":
                box(h, D, a + .14, b - .14, y0 + .1, y1 - .05, .34, .35, "#1e2226", skip="b"); [W.sign(F0, a + .25 + w / 2, y0 + y, .36, w, hh, t, ("#1e2226", "#f0f0ec"), bare=True) for y, w, hh, t in ((2.72, .85, .24, "시민과"), (2.42, 1.05, .24, "함께하는"), (1.0, 1.5, .26, "인천아트플랫폼"))]; W.sign(F0, (a + b) / 2 + .2, y0 + 1.8, .36, 1.9, .5, "예술놀이터", ("#1e2226", "#5fb89a"), bare=True)
                z_ = [(a + .14, .1), (a + .14, .52), (a + .7, .34), (a + 1.2, .6), (a + 1.75, .36), (a + 2.3, .58), (b - .14, .4), (b - .14, .1)]; p = Polygon(z_); [D.tri(*[F0.p(q[0], y0 + q[1], .358) for q in (v if (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (v[1][1] - v[0][1]) > 0 else v[::-1])], PL("#2456b8")) for t in shapely.constrained_delaunay_triangles(p).geoms for v in [list(t.exterior.coords)[:3]]]
            if kind == "led": box(h, D, a + .3, b - .3, y0 + .75, y1 - .55, .34, .35, "#9fbfdf", skip="b"); [box(h, D, a + .3, b - .3, y0 + .85 + .2 * k, y0 + .93 + .2 * k, .35, .353, "#d7e6f2", skip="b") for k in range(8)]; [h.W.lamps.append([round(U((a + b) / 2, 1.2)[0], 2), round(y0 + 1.4, 2), round(U((a + b) / 2, 1.2)[1], 2)])]
        # 뒤로 낸 유리 지붕(뒤가 조금 낮아요)
        q = [(a, y1 + .14, .5), (b, y1 + .14, .5), (b, y1 - .1, -2.5), (a, y1 - .1, -2.5)]; F0.quad(h.PN, q, SHEET); [beam_(D, (u, y1 + .08, .45), (u, y1 - .16, -2.5), .07, STL) for u in (a + .05, (a + b) / 2, b - .05)]; [beam_(D, (a, y1 + .08 - .24 * k, .45 - 2.9 * k), (b, y1 + .08 - .24 * k, .45 - 2.9 * k), .06, STL) for k in (0, .5, 1)]

def frames(h):
    """덱 앞에 늘어선 둥근 모서리 쇠 게시틀(포스터는 색면으로)과 검정 칠판, 긴 나무 화분"""
    G, D = h.W.G, h.W.D; cols = ("#3f6a8a", "#b9c9d6", "#4a5f86", "#dfe3ea", "#8a6aa0", "#3a3550", "#c86aa0", "#1f2224")
    for k, (a, b) in enumerate((((-44.74, -.81), (-43.43, -.34)), ((-42.88, -.7), (-41.66, -.13)), ((-41.16, -.66), (-40.09, -.3)), ((-38.55, -.31), (-37.52, .1)), ((-36.9, 0), (-35.92, .31)), ((-35.13, .1), (-34.2, .33)), ((-33.3, .55), (-32.3, .7)), ((-31.75, .55), (-30.75, .7)))):
        a, b = np.array(U(*a)), np.array(U(*b)); c = (a + b) / 2; t = (b - a) / np.linalg.norm(b - a); f = Fr(c, t, np.array((-t[1], t[0]))); g = h.gy(*c); w = .5; st = PL("#8e969b")
        [f.box(D, s * w - .045, s * w + .045, g - .02, g + 1.62, -.03, .03, st, skip="") for s in (-1, 1)]; Pt = [(-w, 1.62), (-w + .07, 1.76), (-w + .2, 1.83), (w - .2, 1.83), (w - .07, 1.76), (w, 1.62)]; [D.beam(f.p(p[0], g + p[1], 0), f.p(q[0], g + q[1], 0), .08, .06, st) for p, q in zip(Pt, Pt[1:])]; f.box(D, -w, w, g + .05, g + .13, -.16, .16, st, skip="")
        f.box(D, -w + .07, w - .07, g + .3, g + 1.62, -.035, .035, PL("#23262a"), skip=""); [f.box(D, -w + .13, w - .13, g + .36, g + 1.56, z0, z1, PL(cols[k]), skip="") for z0, z1 in ((.035, .042), (-.042, -.035))]; f.box(D, -w + .18, w - .18, g + 1.22, g + 1.44, .042, .046, PL("#eceae4" if k != 7 else "#3a3d40"), skip="b"); k == 7 and [f.box(D, -w + .2, w - .24 - .1 * (j % 3), g + .5 + .16 * j, g + .54 + .16 * j, .042, .046, PL("#d9dcd8"), skip="b") for j in range(5)]
        fence_(h, a, b, g - .3, g + 1.8)
    for u, v, L in ((-47.45, .1, 1.1), (-45.6, .1, 1.1), (-38.9, .78, 1.15), (-28.9, .72, 1.3), (-27.3, .68, 1.3), (-25.1, .6, 1.3), (-23.4, .6, 1.3), (-19.2, .7, 1.25), (-16.6, .75, 1.25), (-12.6, .7, 1.25), (-10.4, .75, 1.25), (-7.6, .75, 1.3), (-4.6, .7, 1.2)): woodpot(h, u, v, L)
def woodpot(h, u, v, L, col="#a9653f"):
    G, D = h.W.G, h.W.D; g = G0(h, u, v); [box(h, G, u - L / 2 + .02 * k, u + L / 2 - .02 * k, g + .03 + .15 * k, g + .17 + .15 * k, v - .24 + .01 * k, v + .24 - .01 * k, (col, "hwood")) for k in range(3)]; box(h, D, u - L / 2 - .02, u + L / 2 + .02, g + .46, g + .5, v - .26, v + .26, "#8a5234"); [bush_mark(D, *(lambda q: (q[0], g + .6, q[1]))(U(u + e, v)), .27, "shrub", .75) for e in np.arange(-L / 2 + .22, L / 2, .33)]; fence_(h, U(u - L / 2, v), U(u + L / 2, v), g - .3, g + .9)

def yard_(h):
    """마당 안: 세워 둔 차, C동 창고의 마당 쪽 벽(벽돌 · 노란 쇠문)"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; ya = math.atan2(-N[1], N[0]); [h.car(*U(u, v), ya, k, c) for u, v, k, c in ((-27.1, -3.3, "van", "#eceded"), (-19.9, -3.3, "truck", "#e9eaea"), (-15.0, -3.2, "suv", "#e6e7e6"), (-12.6, -3.2, "suv", "#eceded"), (-28.3, -11.0, "truck", "#e9eaea"))]
    f = Fr(U(-35, -16.38), T, N); g = .5; X = lambda u: u + 35
    for a, b in ((-40.5, -37.45), (-29.35, -26.2)): f.box(D, X(a) - .2, X(b) + .2, g, g + 3.1, .0, .05, M(*CNC), skip="b"); [f.box(D, X(p), X(q), g + .12, g + 2.9, .05, .1, PL("#dba91e"), skip="b") for p, q in ((a, (a + b) / 2 - .015), ((a + b) / 2 + .015, b))]; [f.box(D, X(a) + .06, X(b) - .06, g + y, g + y + .07, .1, .13, PL("#c2931a"), skip="b") for y in (.35, 1.5, 2.6)]
    for a in (-39.3, -28.35): f.box(D, X(a), X(a) + .8, g + 4.1, g + 5.05, .0, .07, PL("#dba91e"), skip="b")
    for a in np.arange(-46, -23, 3.9): f.box(G, X(a) - .2, X(a) + .2, g - .2, g + 5.9, .0, .14, M("#7d3f2e", "brick"), skip="b")

def pavil(h):
    """마당 북동쪽 잿빛 지붕 집: 쇠기둥과 박공지붕, 안쪽 벽돌 벽과 유리"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; a, b, c, d = -17.3, -3.6, -24.6, -14.9; g = .8; ye, yr = g + 5.75, g + 7.35; m = (c + d) / 2; gr = M("#8e989d", "rib"); st = PL("#9aa4a9"); inb = PU((a + .6, c), (b - .2, c), (b - .2, -18.4), (a + .6, -18.4)); r = ring_cw(inb)
    for i in range(4): fr, L, p, q = face(r, i); F.quad(p, q, g - .4, ye, M("#8a4a38", "brick"), 0, seed=3); L > 5 and fr.n @ N > .8 and [F.quad(fr.uv(x - 1.5, .03), fr.uv(x + 1.5, .03), g + y, g + y + 2.1, M("#5f7076", "plain"), "glass", n=3, ch=2.1, seed=int(x + 9), sash="black") for x in (-3.9, .1, 3.9) for y in (.3, 3.4)]
    o = .6; A = [(a - o, ye, d + o), (b + o, ye, d + o), (b + o, yr, m), (a - o, yr, m)]; B = [(b + o, ye, c - o), (a - o, ye, c - o), (a - o, yr, m), (b + o, yr, m)]
    for q in (A, B): F0.quad(G, q, gr); F0.quad(G, [(x, y - .12, z) for x, y, z in q[::-1]], M("#767e83", "rib"))
    for v in (d + o, c - o): box(h, D, a - o, b + o, ye - .2, ye, v - .06, v + .06, "#9aa4a9")
    for u in (a - o + .05, b + o - .05): beam_(D, (u, ye - .08, d + o), (u, yr - .08, m), .18, st); beam_(D, (u, ye - .08, c - o), (u, yr - .08, m), .18, st); beam_(D, (u, ye - .1, c - o), (u, ye - .1, d + o), .14, st); beam_(D, (u, ye - .1, m), (u, yr - .1, m), .12, st); [beam_(D, (u, ye - .1, m + s * 2.6), (u, yr - .85, m + s * 2.3), .09, st) for s in (-1, 1)]
    for u in np.linspace(a + .1, b - .1, 5): box(h, G, u - .16, u + .16, G0(h, u, d) - .1, ye, d - .3, d + .02, ("#a9b2b6", "plain")); spot_(h, U(u, d - .14), .24, .3, 3.5)
    box(h, D, a, b, g + 3.55, g + 3.75, d - .22, d - .04, "#9aa4a9"); W.raster.append((np.array(inb.exterior.coords), ye)); W.inside[len(W.raster) - 1] = g; fence_(h, U(a, -18.3), U(b, -18.3), .3, 4)

def bdong(h):
    """B동(1948년 창고): 박공 둘을 이은 벽돌 벽, 두 줄 벽돌 띠와 벽기둥, 쇠문 둘, 환기창, 밝은 잿빛 지붕"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; rb, rd_, cn = M(*BKR), M(*BKD), M(*CNC); g = 1.02; ye, yv = g + 6.25, g + 8.55; X = [(0., 10.0), (10.0, 20.24)]; cg = M("#9a5a44", "brick")
    F.quad(U(0, -26.5), U(0, 0), .3, ye, rb, 0, seed=5); F.quad(U(20.24, 0), U(20.24, -26.5), .5, ye, rb, 0, seed=6); F.quad(U(20.24, -26.5), U(0, -26.5), .4, ye, rb, 0, seed=8)
    for k, (a, b) in enumerate(X):
        m = (a + b) / 2; F.quad(U(a, 0), U(b, 0), .3, ye, rb, 0, seed=9 + k); G.tri(F0.p(a, ye, 0), F0.p(b, ye, 0), F0.p(m, yv, 0), rb); G.tri(F0.p(b, ye, -26.5), F0.p(a, ye, -26.5), F0.p(m, yv, -26.5), rb)
        for p0, p1 in (((a, ye), (m, yv)), ((b, ye), (m, yv))): beam_(G, (p0[0], p0[1] + .1, -.1), (p1[0], p1[1] + .12, -.1), .34, cg); beam_(D, (p0[0], p0[1] - .17, .03), (p1[0], p1[1] - .2, .03), .1, rd_); beam_(D, (p0[0], p0[1] - .36, .02), (p1[0], p1[1] - .42, .02), .06, rd_)
        box(h, D, a, b, g + 5.34, g + 5.5, .0, .1, rd_, skip="b"); box(h, D, a, b, g + 5.16, g + 5.24, .0, .05, rd_, skip="b"); [box(h, D, u, u + .1, g + 5.24, g + 5.34, .0, .08, rd_, skip="b") for u in np.arange(a + .1, b - .1, .24)]
    for a, b in ((-.02, .5), (6.9, 7.4), (12.85, 13.3), (19.72, 20.26)): box(h, G, a, b, .3, g + (5.34 if 1 < a < 19 else 6.3), -.1, .13, cg)
    cone_(D, *U(10.0, .1), .8, .06, .06, g + 5.3, PL("#8d8378"), n=8); box(h, D, 9.86, 10.14, g + 6.0, g + 6.3, .02, .24, "#8d8378")
    for a, b, c1, c2, c3 in ((2.42, 5.52, "#d8552c", "#4fa9c8", "#e9ddc0"), (14.8, 17.95, "#3f9fc4", "#d8552c", "#3f6fae")):                                  # 쇠문: 그림은 옮기지 않고 색면으로
        box(h, D, a - .2, b + .2, g + 2.93, g + 3.1, .0, .1, cn, skip="b"); box(h, D, a, b, g + .02, g + 2.93, .0, .04, c1, skip="b"); w = b - a
        for q, c_ in (([(0, .1), (w, .1), (w, 1.0), (w * .6, 1.35), (w * .25, .9), (0, 1.2)], c2), ([(0, 1.9), (w * .35, 2.3), (w * .75, 1.95), (w, 2.4), (w, 2.9), (0, 2.9)], c3)):
            for t in shapely.constrained_delaunay_triangles(Polygon(q)).geoms: v = list(t.exterior.coords)[:3]; v = v if (v[1][0] - v[0][0]) * (v[2][1] - v[0][1]) - (v[2][0] - v[0][0]) * (v[1][1] - v[0][1]) > 0 else v[::-1]; D.tri(*[F0.p(a + x, g + y, .045) for x, y in v], PL(c_))
        box(h, D, (a + b) / 2 - .02, (a + b) / 2 + .02, g + .02, g + 2.93, .04, .06, "#5a4a42", skip="b")
    for a in (4.8, 14.76): box(h, D, a, a + .52, g + 6.02, g + 6.68, .0, .05, "#4a3f3a", skip="b"); [box(h, D, a + .03, a + .49, g + 6.08 + .1 * k, g + 6.12 + .1 * k, .05, .08, "#6b5a50", skip="b") for k in range(6)]
    box(h, D, 19.6, 20.45, g + .6, g + .72, .05, .5, "#c9ccca"); [box(h, D, u, u + .1, g - .1, g + .6, .1, .45, "#b9bcba") for u in (19.68, 20.27)]; fence_(h, U(19.6, .3), U(20.4, .3), g - .3, g + .8)
    mt = M("#c8cccc", "rib")
    for a, b in X:
        m = (a + b) / 2; [F0.quad(G, q, mt) for q in ([(a - .02, ye + .02, -.3), (m, yv + .02, -.3), (m, yv + .02, -26.4), (a - .02, ye + .02, -26.4)][::-1], [(m, yv + .02, -.3), (b + .02, ye + .02, -.3), (b + .02, ye + .02, -26.4), (m, yv + .02, -26.4)][::-1])]; [box(h, D, x - .8, x + .8, y + .02, y + .1, v - 1.3, v + 1.3, "#4d5357") for v in (-6, -12.5, -19) for x, y in ((m - 2.3, yv - 2.3 * (yv - ye) / (m - a)), (m + 2.3, yv - 2.3 * (yv - ye) / (m - a)))]
    p = PU((0, -26.5), (20.24, -26.5), (20.24, 0), (0, 0)); W.raster.append((np.array(p.exterior.coords), ye)); W.inside[len(W.raster) - 1] = .6
    # 동쪽 모서리를 타고 오른 담쟁이
    L = [U(u, .02) for u in np.linspace(17.4, 20.3, 9)]; h.ivy(L, lambda q: g + 6.15 - .18 * q - (3.6 if q > 2.0 else .25 + .55 * (q > 1)), lambda q: g + 6.5 - .1 * (2.9 - q), ragged=.5, tufts=.8); h.ivy([U(20.26, v) for v in np.linspace(.0, -26.2, 20)], lambda q: g + .3, lambda q: g + 5.3 + .5 * math.sin(q * .5), ragged=1.0, tufts=1.6)
    h.ivy([U(u, .02) for u in np.linspace(18.1, 20.2, 6)], lambda q: g + 2.1 + .2 * q, lambda q: g + 2.95 + .35 * q, ragged=.6, tufts=0)

def canopy(h):
    """담쟁이 철골 뜰: 쇠기둥과 박공 뼈대, 반투명 지붕판, 키 작은 나무와 수국, '제물포개항장 1883' 글자"""
    W, G, D = h.W, h.W.G, h.W.D; g = 1.22; a, b, m = 20.5, 29.6, 24.8; ye, yr = g + 5.6, g + 8.0; st = PL("#8d9599"); VV = (.0, -5.2, -10.4, -15.6, -20.8, -26.0)
    for v in VV:
        for u in (a, b): box(h, D, u - .09, u + .09, G0(h, u, v) - .1, ye, v - .09, v + .09, "#8d9599"); spot_(h, U(u, v), .16, g - .5, g + 3)
        beam_(D, (a, ye, v), (m, yr, v), .14, st); beam_(D, (b, ye, v), (m, yr, v), .14, st); beam_(D, (a, ye - .05, v), (b, ye - .05, v), .11, st); [beam_(D, (x, ye, v), (x, ye + (yr - ye) * (1 - abs(x - m) / (m - a)), v), .07, st) for x in (m - 2.2, m, m + 2.3)]
    for x in np.linspace(a, m, 5).tolist() + np.linspace(m, b, 6)[1:].tolist(): y = ye + (yr - ye) * (1 - abs(x - m) / (m - a if x < m else b - m)); beam_(D, (x, y + .09, .3), (x, y + .09, -26.3), .06, st)
    for i in range(9):
        v0, v1 = .3 - 2.95 * i, .3 - 2.95 * i - 2.9
        for q in ([(a - .1, ye + .14, v0), (m, yr + .15, v0), (m, yr + .15, v1), (a - .1, ye + .14, v1)], [(m, yr + .15, v0), (b + .1, ye + .14, v0), (b + .1, ye + .14, v1), (m, yr + .15, v1)]): F0.quad(h.PN, q[::-1], SHEET)
    rng = np.random.default_rng(1883); [bush_mark(D, *(lambda q: (q[0], h.gy(*q) + .35 * r, q[1]))(U(u, v)), r, "shrub", 1.0) for u, v, r in [(rng.uniform(20.9, 29.0), rng.uniform(-24, -1.4), rng.uniform(.4, .8)) for _ in range(46)] + [(21.5, -.9, .75), (22.3, -1.1, .8), (23.1, -.9, .6), (27.9, -1.3, .9), (28.7, -1.6, .8)]]; h.tree(*U(27.9, -2.4), 3.6, "maple"); h.tree(*U(23.5, -9), 3.8, "maple"); [h.W.fences.append([*(round(v, 2) for v in (*U(*p), *U(*q))), .6, 2.4]) for p, q in (((20.3, .15), (29.75, .15)), ((29.75, .15), (29.75, -26)))]
    def rail_(p, q, gy=None):
        p, q = np.array(p, float), np.array(q, float); n = max(1, round(np.linalg.norm(q - p) / 1.3)); Y = lambda s: G0(h, *s)
        for k in range(n + 1): s = p + (q - p) * k / n; beam_(D, (s[0], Y(s) - .05, s[1]), (s[0], Y(s) + .95, s[1]), .045, "#9aa2a6")
        for e, w in ((.95, .05), (.72, .03), (.5, .03), (.28, .03)): beam_(D, (p[0], Y(p) + e, p[1]), (q[0], Y(q) + e, q[1]), w, "#9aa2a6")
        fence_(h, U(*p), U(*q), g - .4, g + 1.1)
    rail_((28.5, .2), (29.7, .2)); rail_((29.75, .15), (29.75, -25.8)); rail_((20.4, .2), (21.7, .2)); rail_((32.3, .1), (32.3, -4))
    # 글자: 흰 덩이 글자를 받침에 세움
    gl_ = max(G0(h, 22, 1), G0(h, 28, 1)); box(h, G, 21.85, 28.45, gl_ - .25, gl_ + .17, .72, 1.3, ("#c3c6c6", "stucco"))
    for k, c in enumerate("제물포개항장"): u = 22.42 + 1.07 * k; box(h, D, u - .48, u + .48, gl_ + .17, gl_ + 1.3, .8, .96, "#b9bfc3"); wtext(D, F0, u, gl_ + .74, .96, .92, 1.08, c, "#f4f4f1", .12)
    for k, c in enumerate("1883"): u = 26.55 + .5 * k; box(h, D, u - .22, u + .22, gl_ + 1.3, gl_ + 1.95, .82, .95, "#d9c9c4"); wtext(D, F0, u, gl_ + 1.63, .95, .36, .58, c, "#c23a30" if k % 2 else "#f4f4f1", .1)
    fence_(h, U(21.85, 1.0), U(28.45, 1.0), gl_ - .3, gl_ + 2)

def wnd(h, f, x0, x1, y0, y1, n=2, sill=True, c="#3a3230", gl="#6f8a88"):
    D = h.W.D; h.W.F.quad(f.uv(x0, .03), f.uv(x1, .03), y0, y1, M(gl, "plain"), "glass", n=n, ch=y1 - y0, seed=int(abs(x0 * 7)) % 90, sash="black"); [f.box(D, *q, .0, .07, PL(c), skip="b") for q in ((x0 - .05, x0, y0, y1), (x1, x1 + .05, y0, y1), (x0 - .05, x1 + .05, y1, y1 + .05), (x0 - .05, x1 + .05, y0 - .05, y0), *[(x0 + (x1 - x0) * k / n - .03, x0 + (x1 - x0) * k / n + .03, y0, y1) for k in range(1, n)], (x0, x1, y0 + (y1 - y0) * .34, y0 + (y1 - y0) * .34 + .05))]
    if sill: f.box(D, x0 - .2, x1 + .2, y1 + .06, y1 + .22, .0, .1, M(*CNC), skip="b"); f.box(D, x0 - .2, x1 + .2, y0 - .2, y0 - .05, .0, .13, M(*CNC), skip="b")
def adong(h):
    """A동 벽돌 2층: 아래층 띠창 넷과 콘크리트 기둥, 위층 옆으로 긴 창, 옥상 파란 난간"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; g = 1.4; yt = g + 8.6; f = Fr(U(0, -.35), T, N); p = PU((32.7, -17.3), (47.4, -17.3), (47.4, -.35), (32.7, -.35)); rb = M("#a35c44", "brick"); cn = M(*CNC)
    for fr, L, a, b in shell(h, p, g - .1, yt, rb, lambda q, l: True, st=0, roof="#9b9a94", par=.0): F.quad(a, b, .6, yt, rb, 0, seed=4); fr.box(G, -L / 2 - .04, L / 2 + .04, yt - .02, yt + .14, -.35, .07, cn, skip="")
    f.box(D, 33.24, 38.13, g + 3.16, g + 3.42, .0, .14, cn, skip="b"); [f.box(G, x, x + .24, g - .3, g + 3.2, .0, .1, cn, skip="b") for x in (33.24, 34.36, 35.54, 36.69, 37.89)]; [(wnd(h, f, a, b, g + 1.34, g + 3.12, 2, False, gl="#8fc2b4"), f.box(D, a, b, g + 1.16, g + 1.3, .0, .07, cn, skip="b")) for a, b in ((33.5, 34.34), (34.62, 35.5), (35.8, 36.66), (36.95, 37.86))]
    wnd(h, f, 37.14, 38.94, g + 4.88, g + 6.42, 2, gl="#7fb5a8"); [wnd(h, f, a, a + .84, g + y, g + y + 1.5, 2) for a in (40.5, 45.07) for y in (1.3, 5.0)]; cone_(D, *f.uv(39.62, .1), g - .2, .07, .07, 8.6, PL("#9a7a6a"), n=8); f.box(D, 39.35, 39.66, g + .02, g + .12, .05, .5, PL("#b9bcba"), skip="")
    f.box(D, 32.9, 33.9, g + .3, g + .42, .05, .35, PL("#c9ccca"), skip=""); [D.beam(f.p(a, yt + e, -.3), f.p(b, yt + e, -.3), .05, .05, PL("#5f93b0")) for a, b in ((32.8, 39.3),) for e in (.35, .62, .88)]; [D.beam(f.p(x, yt + .1, -.3), f.p(x, yt + .9, -.3), .05, .05, PL("#5f93b0")) for x in np.linspace(32.8, 39.3, 6)]
    w = Fr(U(32.7, 0), N, -T); [wnd(h, w, -v - .5, -v + .5, g + y, g + y + 1.5, 2) for v in (4, 9, 14) for y in (1.3, 5.0)]

def glass(h):
    """유리 건물(옛 '크리스탈 큐브'): 네 켜 유리판과 검은 줄눈, 화강석 굽, 잿빛 글자 INCHEON · ART · PLATFORM · 1~7"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; g = 1.72; yt = g + 10.4; p = PU((47.4, -15.8), (59.7, -15.8), (59.7, 0), (47.4, 0)); E = WE(59.7); gr = M("#a9a296", "stone"); wc = M("#dcdcd6", "stucco"); R = [g + .42, g + 2.85, g + 5.2, g + 7.65, yt]; r = ring_cw(p)
    for i in range(4):
        fr, L, a, b = face(r, i); S_, E_ = fr.n @ N > .9, fr.n @ T > .9
        if S_ or E_: F.quad(a, b, .9, R[0], gr, 0, seed=1)
        else: F.quad(a, b, .9, yt, M("#a8573e" if fr.n @ T < -.9 else "#9fb0b0", "brick" if fr.n @ T < -.9 else "panel"), 0, seed=2)
    cap(G, p, yt + .02, M("#9fb3b3", "plain")); dk = PL("#2f4446"); rg = np.random.default_rng(46); XS = (47.4, 48.95, 50.75, 52.6, 54.42, 56.25, 58.05, 59.7); XE = (0, 1.45, 3.1, 4.75, 6.5, 8.2, 9.95, 11.75, 13.5, 15.8)
    for fr, X_, base in ((F0, XS, "#66aeb2"), (E, XE, "#88b2ba")):
        for a, b in zip(X_, X_[1:]):
            for y0, y1 in zip(R, R[1:]): fr.quad(G, [(a, y0, 0), (b, y0, 0), (b, y1, 0), (a, y1, 0)], tagged(shade(PL(base), float(rg.uniform(-.04, .12)) + .05 * (y0 < R[1])), 46))
    F0.box(G, 47.9, 59.82, .9, R[0], .0, .12, gr, skip="b"); [F0.box(D, u - .008, u + .008, .9, R[0], .12, .125, PL("#7d776c"), skip="b") for u in np.arange(48.9, 59.8, 1.1)]; E.box(G, -.1, 5.9, .9, R[0], .0, .12, gr, skip="b"); E.box(G, 5.9, 15.8, .9, g + 1.42, .0, .42, wc, skip="b", top=M("#c9c9c2", "stucco"))
    for a, b in ((7.3, 9.3), (9.9, 11.5), (12.4, 14.5)): E.box(D, a, b, g + .34, g + 1.02, .42, .43, PL("#23282a"), skip="b"); [E.box(D, a + .04, b - .04, g + .4 + .09 * k, g + .43 + .09 * k, .43, .45, PL("#4a5154"), skip="b") for k in range(7)]
    for y in R[1:4]: F0.box(D, 47.5, 59.75, y - .03, y + .03, .0, .05, dk, skip="b"); E.box(D, 0, 15.8, y - .03, y + .03, .0, .05, dk, skip="b")
    for y in (yt,): F0.box(D, 47.4, 59.75, y - .05, y + .05, -.05, .06, dk, skip=""); E.box(D, -.05, 15.8, y - .05, y + .05, -.05, .06, dk, skip="")
    for u in (47.55, 48.95, 50.75, 52.6, 54.42, 56.25, 58.05, 59.68): F0.box(D, u - .03, u + .03, R[0], yt, .0, .05, dk, skip="b")
    for x in (.03, 1.45, 3.1, 4.75, 6.5, 8.2, 9.95, 11.75, 13.5, 15.2): E.box(D, x - .03, x + .03, R[0] if x < 5.9 else g + 1.42, yt, .0, .05, dk, skip="b")
    gy_ = "#b3b9ba"                                                                     # 글자: 모서리를 돌아 이어져요
    for row, y, hh, S, Ee in (("INCHEON", 9.05, 1.15, (49.5, 51.5, 54.2, 57.0), (2.4, 5.5, 8.9)), ("ART", 6.25, 1.15, (49.85, 53.4, 57.05), ()), ("PLATFORM", 3.95, 1.1, (48.5, 51.55, 55.3, 58.6), (2.3, 5.6, 9.1, 12.65)), ("1234567", 1.65, 1.1, (49.85, 53.5, 57.25), (.75, 4.2 if False else 5.3, 8.1, 10.9))):
        for k, c in enumerate(row): fr, x = (F0, S[k]) if k < len(S) else (E, Ee[k - len(S)]); yy = g + y + (.62 if fr is E and y < 2 and x > 5.6 else 0); wtext(D, fr, x, yy, .07, .3 if c in "I1" else 1.05 if c in "MN" else .82, hh, c, gy_, .1)
    # 218번길 쪽 쌍여닫이문
    E.box(D, 3.15, 4.85, g + .1, g + 2.8, .05, .1, PL("#1b1f21"), skip="b"); [E.box(D, a, b, y0, y1, .1, .11, PL("#9fb9b9"), skip="b") for a, b in ((3.27, 3.95), (4.05, 4.73)) for y0, y1 in ((g + .3, g + 1.35), (g + 1.5, g + 2.65))]
    W.raster.append((np.array(p.exterior.coords), yt)); W.inside[len(W.raster) - 1] = 1.2

def strip218(h):
    """유리 건물 뒤 벽돌 토막: 218번길 쪽 작은 창 넷, 길 안쪽(북)은 잿빛 벽과 띠창"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; p = PU((47.8, -21.7), (60.15, -21.7), (60.15, -14.8), (47.8, -14.8)); g = 2.2; yt = g + 8.95; E = WE(60.15); rb = M("#9c4f3c", "brick"); cn = M(*CNC)
    for fr, L, a, b in shell(h, p, g - .1, yt, rb, lambda q, l: True, st=0, roof="#9b9a94", par=.0):
        nn = fr.n @ N < -.9; F.quad(a, b, 1.2, yt, M("#a9acab", "stucco") if nn else rb, 0, seed=7); fr.box(G, -L / 2 - .04, L / 2 + .04, yt - .02, yt + .13, -.3, .07, cn, skip="")
        if nn: fr.box(D, -L / 2, L / 2, g + 3.2, g + 3.55, .0, .1, M("#d5d6d2", "stucco"), skip="b"); [wnd(h, fr, x - 1.3, x + 1.3, g + 4.6, g + 6.3, 3, False) for x in (-4.2, -1.1, 2.0, 4.6) if abs(x) + 1.3 < L / 2]; [fr.box(G, x - .14, x + .14, g - .2, g + 3.2, .25, .5, M("#e6e6e2", "stucco"), skip="") for x in np.linspace(-L / 2 + .3, L / 2 - .3, 5)]; fr.box(G, -L / 2, L / 2, g + 3.1, g + 3.3, .0, .55, M("#c9cbc8", "stucco"), skip="b"); [wnd(h, fr, x - 1.1, x + 1.1, g + .2, g + 2.9, 2, False) for x in (-4.3, -1.4, 1.5, 4.4)]
    [wnd(h, E, x, x + .72, g + y, g + y + 1.5, 2) for x in (15.75, 20.15) for y in (1.4, 5.25)]
    x, v = 61.1, -18.6; q = U(x, v); gg = h.gy(*q); [D.tri(*[V(q[0] + math.cos(a_) * .12 * k, gg + .12 + .0 * k, q[1]) for a_, k in ((0, 0), (1, 1), (2, 1))], PL("#2a2c2e"))]; W.scooter(*U(61.0, -18.7), gg, math.atan2(-N[1], N[0]), "#3a3d40")

def law(h):
    """218번길 동쪽 살구빛 3층: 길 쪽 큰 유리벽, 1층은 기둥만 선 주차장, 앞에 세운 황토빛 가림벽"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; w = ("#e0cdb4", "stucco"); g = 2.05; w_ = M(*w); yb, yt = g + 2.75, g + 9.55; Wf = Fr(U(74.85, 0), N, -T); Sf = Fr(U(0, -1.6), T, N)
    A, B = PU((74.85, -8.6), (95.3, -8.6), (95.3, -1.6), (74.85, -1.6)), PU((74.85, -26.5), (83.8, -26.5), (83.8, -8.5), (74.85, -8.5)); p = A.union(B).buffer(.01, join_style=2).buffer(-.01, join_style=2); r = ring_cw(p)
    for i in range(len(r)): fr, L, a, b = face(r, i); west, south = fr.n @ T < -.9 and L > 12, fr.n @ N > .9 and L > 12; lo = yb if west or south else 1.3; west and F.quad(Wf.uv(-26.5, 0), Wf.uv(-13.2, 0), 1.3, yb, w_, 0, seed=6); F.quad(a, b, lo, yt, w_, 0 if west or south or L < 3 else "home", cw=3.4, ch=3.2, seed=6, sash="silver"); fr.box(G, -L / 2 - .05, L / 2 + .05, yt - .45, yt + .12, -.3, .55 if south or west else .06, M("#d6bf9f", "stucco"), skip="")
    cap(G, p, yt + .05, M("#a5a198", "stucco")); cap(G, p.buffer(-.05), yb - .01, M("#b9a78e", "stucco")); W.raster.append((np.array(p.exterior.coords), yt)); W.inside[len(W.raster) - 1] = yb
    # 서쪽 벽(218번길): 남쪽 끝 큰 푸른 유리, 가운데·북쪽 띠창. x = -v 가 아니라 v 그대로
    [Wf.quad(G, [(x0, y0, .02), (x0 + 1.05, y0, .02), (x0 + 1.05, y0 + 1.683, .02), (x0, y0 + 1.683, .02)], tagged(shade(PL("#2f93ab"), .05 * ((i * 3 + j) % 4)), 46)) for i in range(5) for j in range(3) for x0, y0 in ((-7.0 + 1.05 * i, g + 3.95 + 1.683 * j),)]; nvy = PL("#2b4a78"); [Wf.box(D, x - .05, x + .05, g + 3.95, g + 9.0, .02, .1, nvy, skip="b") for x in np.linspace(-7.0, -1.75, 6)]; [Wf.box(D, -7.05, -1.7, y - .05, y + .05, .02, .1, nvy, skip="b") for y in (g + 3.95, g + 5.6, g + 7.3, g + 9.0)]
    for a, b, y0, y1, n in ((-14.1, -9.5, 7.15, 8.85, 4), (-21.6, -16.2, 7.15, 8.85, 4)): [Wf.quad(G, [(x, g + y0, .02), (x + (b - a) / n, g + y0, .02), (x + (b - a) / n, g + y1, .02), (x, g + y1, .02)], tagged(shade(PL("#4a98a4"), .06 * (i % 3)), 46)) for i in range(n) for x in (a + (b - a) * i / n,)]; [Wf.box(D, x - .04, x + .04, g + y0, g + y1, .02, .08, nvy, skip="b") for x in np.linspace(a, b, n + 1)]; [Wf.box(D, a, b, g + y - .04, g + y + .04, .02, .08, nvy, skip="b") for y in (y0, y1)]
    Wf.box(D, -6.2, -1.7, g + 3.02, g + 3.42, .02, .09, PL("#2a3f86"), skip="b"); W.sign(Wf, -3.7, g + 3.22, .1, 3.3, .34, "법무사남인홍사무소", ("#2a3f86", "#f2f0ea"), bare=True)
    F.quad(Sf.uv(75.6, .03), Sf.uv(94.6, .03), g + 5.6, g + 7.3, M("#3f8f9c", "plain"), "glass", n=12, ch=1.7, seed=5, sash="black")
    for u, v in ((75.25, -2.0), (75.25, -8.3), (82.0, -2.0), (88.6, -2.0), (94.9, -2.0), (82.0, -8.2), (88.6, -8.2)):
        box(h, G, u - .32, u + .32, 1.5, yb, v - .32, v + .32, w); spot_(h, U(u, v), .42, 1.3, yb); gk = G0(h, u, v); [box(h, D, u - .33, u + .33, gk + .02 + .22 * k, gk + .13 + .22 * k, v - .33, v + .33, "#22262a" if k % 2 else "#e0b326") for k in range(5)]; box(h, D, u - .326, u + .326, gk, gk + 1.1, v - .326, v + .326, "#e0b326")
    box(h, G, 83.8, 95.2, 1.5, yb, -8.6, -8.4, ("#b3a48d", "stucco")); box(h, G, 74.9, 83.8, 1.5, yb, -13.3, -13.1, ("#b3a48d", "stucco")); [h.car(*U(u, v), math.atan2(-N[1], N[0]), k, c) for u, v, k, c in ((78.6, -4.7, "suv", "#26292d"), (85.2, -4.7, "sedan", "#e6e7e6"))]; fence_(h, U(74.9, -13.2), U(83.8, -13.2), 1.4, 4); fence_(h, U(83.8, -8.5), U(95.3, -8.5), 1.4, 4)
    # 황토빛 가림벽(네모 구멍)과 그 뒤 계단실
    o = ("#b98a58", "stucco"); f = Fr(U(73.55, -16.3), (np.array(U(73.1, -13.4)) - U(74.0, -19.2)) / math.dist(U(73.1, -13.4), U(74.0, -19.2))); gb = g + .2; x0, x1, hx0, hx1 = -2.95, 2.95, -1.55, .15
    [f.box(G, a, b, y0, y1, -.15, .15, M(*o), skip="") for a, b, y0, y1 in ((x0, hx0, 1.4, gb + 6.6), (hx1, x1, 1.4, gb + 6.6), (hx0, hx1, 1.4, gb + 4.05), (hx0, hx1, gb + 5.85, gb + 6.6))]; fence_(h, f.uv(x0, 0), f.uv(x1, 0), 1.4, 5); wnd(h, Wf, -18.1, -17.2, g + 4.2, g + 5.1, 2, False); [Wf.box(D, *sorted((v, v + .9)), g + .9, g + 2.9, .02, .06, PL("#4f5a5c"), skip="b") for v in (-24.6, -23.6)]
    bl = Fr(U(75.6, -26.0), -N, -T); [Fr(U(74.8, -25.6), N, -T).box(D, -.4, .4, g + 6.2, g + 8.9, .5 * 0, .5, PL("#23407e"), skip="") for _ in (0,)]; [W.sign(Fr(U(74.5, -25.6), T * s, N * s), 0, g + 8.35 - .75 * k, .43, .5, .6, c, ("#23407e", "#f2f0ea"), bare=True) for s in (1, -1) for k, c in enumerate("인성")]
    for u, v in ((73.9, -12.4), (74.0, -7.3)): q = U(u, v); y = h.gy(*q); [cone_(D, *q, y + .14 * k, .07, .07, .15, PL("#e0b326" if k % 2 else "#22262a"), n=10) for k in range(6)]; spot_(h, q, .1, y - .3, y + .9)
    conec(h, *U(74.4, -4.2))

def shelter(h):
    """정류장: 검은 쇠기둥 두 칸 쉼터(초록빛 유리), 나무 걸상 둘, 검은 안내판"""
    W, G, D = h.W, h.W.G, h.W.D; k = "#24272b"; g = min(G0(h, -4.8, 5.5), G0(h, 0, 5.5)); top = g + 2.66; v0, v1 = 4.8, 6.38
    def pane(a, b, y0=.18, y1=2.3, strip=True):
        a, b = np.array(a, float), np.array(b, float); q = [(*a[:1], g + y0, a[1]), (b[0], g + y0, b[1]), (b[0], g + y1, b[1]), (a[0], g + y1, a[1])]; F0.quad(h.PN, q, PANE); [beam_(D, (a[0], g + y, a[1]), (b[0], g + y, b[1]), .06, k) for y in (y0, y1)]; c = (a + b) / 2; t = (b - a) / np.linalg.norm(b - a); n_ = np.array((-t[1], t[0])); [beam_(D, (*(c - t * .28 + n_ * s * .012)[:1], g + 1.38, (c - t * .28 + n_ * s * .012)[1]), (*(c + t * .28 + n_ * s * .012)[:1], g + 1.38, (c + t * .28 + n_ * s * .012)[1]), .03, "#c8d23a") for s in (-1, 1) if strip]; fence_(h, U(*a), U(*b), g - .3, g + 2.4)
    for u, v in ((-4.85, v1), (-3.3, v1), (-1.62, v1), (-.1, v1), (-4.85, v0), (-2.45, v0), (-.1, v0)): box(h, D, u - .05, u + .05, G0(h, u, v) - .1, g + 2.45, v - .05, v + .05, k); spot_(h, U(u, v), .09, g - .3, g + 2.5)
    pane((-4.85, v1), (-3.3, v1)); pane((-1.62, v1), (-.1, v1)); pane((-.1, v1), (-.1, v0)); pane((-4.85, v0), (-4.85, v1)); pane((-4.85, v0), (-2.45, v0), strip=False); pane((-2.45, v0), (-.1, v0), strip=False)
    box(h, G, -5.25, .6, g + 2.45, g + 2.62, v0 - .25, v1 + .32, k); box(h, D, -5.3, .65, g + 2.62, g + 2.67, v0 - .3, v1 + .37, "#3a3e43"); W.sign(F0, -2.4, g + 2.54, v1 + .33, 1.5, .13, "제물포구신포청사", ("#24272b", "#eceae4"), bare=True); [W.sign(Fr(F0.uv(0, 0), -T, -N), 2.4, g + 2.3, -(v0 + .06), 1.5, .13, "제물포구신포청사", ("#24272b", "#eceae4"), bare=True) for _ in (0,)]
    for a in (-4.1, -1.95): box(h, D, a, a + 1.55, g + .42, g + .48, 4.95, 5.35, ("#7a5a44", "hwood")); [box(h, D, a + e, a + e + .12, g - .05, g + .42, 5.0, 5.3, k) for e in (.12, 1.3)]; fence_(h, U(a, 5.15), U(a + 1.55, 5.15), g - .3, g + .5)
    box(h, D, -3.75, -2.7, g + .95, g + 2.05, v0 - .05, v0 - .02, "#eceae2"); box(h, D, -3.68, -2.77, g + 1.02, g + 1.98, v0 + .0, v0 + .03, "#3a4a4a"); box(h, D, .45, .58, g - .05, g + 2.45, v0 - .05, v0 + .2, "#d8b62a"); W.lamps.append([round(U(-2.4, 5.6)[0], 2), round(g + 2.35, 2), round(U(-2.4, 5.6)[1], 2)])
    # 안내판(검은 두 쪽)
    a, b = np.array(U(-11.4, 5.95)), np.array(U(-9.5, 5.85)); t = (b - a) / np.linalg.norm(b - a); f = Fr((a + b) / 2, t, np.array((-t[1], t[0]))); gg = h.gy(*(a + b) / 2); f.box(D, -.97, .97, gg, gg + 2.35, -.05, .05, PL("#8d9599"), skip=""); [f.box(D, x0, x1, gg + .12, gg + 2.28, z0, z1, PL("#1f2326"), skip="") for x0, x1 in ((-.93, -.2), (-.17, .93)) for z0, z1 in ((.05, .065), (-.065, -.05))]; disc_(D, f, -.56, gg + 1.62, .15, .068, PL("#f2f2ee")); f.box(D, -.585, -.535, gg + 1.53, gg + 1.66, .068, .072, PL("#1f2326"), skip="b"); f.box(D, -.585, -.535, gg + 1.69, gg + 1.73, .068, .072, PL("#1f2326"), skip="b"); f.box(D, -.72, -.4, gg + 1.1, gg + 1.24, .065, .07, PL("#2f86c8"), skip="b"); f.box(D, -.02, .8, gg + 1.0, gg + 1.85, .065, .07, PL("#9fc0dd"), skip="b"); f.box(D, .05, .6, gg + 1.05, gg + 1.45, .07, .073, PL("#dfe6ea"), skip="b"); fence_(h, a, b, gg - .3, gg + 2.3)

def street(h, hedge):
    W, G, D = h.W, h.W.G, h.W.D; blk = PL("#1f2225")
    # 산울타리
    for a, b in hedge:
        us = np.arange(a, b, .5); gr = M("#5f7d3c", "turf")
        for u in us: v = kv(u) - .92; g = h.hf(*U(u, v)); box(h, G, u, min(b, u + .52), g + .1, g + .74 + .05 * math.sin(u * 3.1), v - .3, v + .3, gr, skip="d")
        for u in np.arange(a + .15, b, .4): v = kv(u) - .92; g = h.hf(*U(u, v)); [bush_mark(D, *(lambda q: (q[0], g + .62 + .05 * math.sin(u * 5), q[1]))(U(u, v + s * .16)), .27, "shrub", .8) for s in (-1, 1)]; [bush_mark(D, *(lambda q: (q[0], g + .36 + .05 * math.cos(u * 4), q[1]))(U(u + .2, v + s * .26)), .25, "shrub", .95) for s in (-1, 1)]
        for p, q in zip(us[::6], list(us[6::6]) + [b]): fence_(h, U(p, kv(p) - .92), U(q, kv(q) - .92), .0, 2.4)
    # 은행나무 일곱 그루와 어린 나무
    for u, v, hh in ((-48.07, 5.17, 8.4), (-30.95, 5.62, 9.4), (-13.9, 5.9, 8.6), (7.97, 5.2, 9.2), (22.0, 5.4, 9.2), (37.5, 5.6, 9.0), (47.9, 5.0, 8.8), (57.3, -24.9, .1)): hh > 1 and h.tree(*U(u, v), hh, "ginkgo")
    for u, v in ((-48.7, 2.9), (-32.4, 3.3), (-20.6, 4.0), (5.8, 3.95), (10.8, 3.8), (18.1, 4.1), (26.6, 4.2), (33.0, 4.2), (43.5, 4.1)): q = U(u, v); g = h.gy(*q); cone_(D, *q, g, .03, .022, 1.0, PL("#7a6a52"), n=6); [bush_mark(D, q[0] + a, g + y, q[1] + b, r, "shrub", 1.0) for a, b, y, r in ((0, 0, 1.15, .34), (.14, .1, 1.3, .24), (-.14, .06, 1.02, .24), (.02, -.15, 1.24, .24))]; spot_(h, q, .1, g - .3, g + 1.5)
    # 검은 가로등(길 쪽으로 뻗은 외팔)과 깃발
    def lamp(u, v, H_=9.2, flag=None, sign=None, bell=False):
        q = U(u, v); g = h.gy(*q); cone_(G, *q, g - .05, .14, .14, .9, blk, n=12); cone_(G, *q, g + .8, .1, .085, H_ - 1.3, blk, n=12); cone_(D, *q, g + H_ - .5, .09, .09, .5, PL("#c9953a"), n=10); beam_(D, (u, g + H_ - 1.0, v), (u, g + H_ - .05, v + 1.5), .05, blk); beam_(D, (u, g + H_ - .5, v), (u, g + H_ - .05, v + 2.3), .07, blk); beam_(D, (u, g + H_ - .1, v + 1.9), (u, g + H_ + .02, v + 2.9), .17, PL("#2a2d31")); W.lamps.append([round(U(u, v + 2.5)[0], 2), round(g + H_ - .15, 2), round(U(u, v + 2.5)[1], 2)]); spot_(h, q, .2, g - .3, g + 3)
        if flag: [box(h, D, u - .012, u + .012, g + 1.75, g + 3.35, *sorted((v + s * .12, v + s * .72)), c) for s, c in ((1, flag[0]), (-1, flag[1]))]; [box(h, D, u - .02, u + .02, g + 3.35, g + 3.39, *sorted((v, v + s * .8)), "#8d9294") for s in (1, -1)]
        if sign: [Fr(q, t_, n_).box(D, -1.05, 1.05, g + 6.0, g + 6.62, .1, .14, PL("#5a3a24"), skip="b") or W.sign(Fr(q, t_, n_), 0, g + 6.32, .145, 1.9, .42, s_, ("#5a3a24", "#f2f0ea"), bare=True) for t_, n_, s_ in ((N * -1, T, sign[0]), (N, -T, sign[1])) if s_]
        if bell: beam_(D, (u, g + 3.95, v), (u, g + 3.95, v - .75), .04, blk); c = U(u, v - .68); cone_(D, *c, g + 3.42, .1, .14, .36, PL("#d9a63a"), n=6); cone_(D, *c, g + 3.78, .19, .03, .14, blk, n=6); W.lamps.append([round(c[0], 2), round(g + 3.55, 2), round(c[1], 2)])
    lamp(-58.65, 5.01, 9.4, ("#6a4a9a", "#b0402f")); lamp(-28.65, 5.97, 9.0); lamp(-6.4, 6.12, 9.6, ("#c86a9a", "#6a4a9a"), None, True); lamp(23.61, 6.1, 9.3, ("#6a4a9a", "#b9a0c8"), ("신포국제시장", "월미테마파크"), True); lamp(49.06, 6.5, 9.2)
    # 대한통운 모퉁이 나무 전봇대
    q = U(-48.0, -4.27); g = .47; cone_(G, *q, g, .13, .1, 7.3, M("#4a3a30", "hwood"), n=10); [box(h, D, -48.5, -47.5, g + y, g + y + .1, -4.33, -4.21, "#5a4638") for y in (6.5, 6.9)]; spot_(h, q, .2, g - .3, g + 3)
    # 주정차 금지 표지, 전광판 기둥, 큰 안내 표지(232번길 어귀)
    q = U(-28.65, 5.97); g = h.gy(*q); f = Fr(q, -N, T); [disc_(D, Fr(q, *s), 0, g + 2.95, .3, .12 + .004 * k, PL(c)) for s in ((-N, T), (N, -T)) for k, (c) in enumerate(("#c8322c",))]; [disc_(D, Fr(q, *s), 0, g + 2.95, .235, .127, PL("#2458b0")) for s in ((-N, T), (N, -T))]; [Fr(q, *s).box(D, -.33, .33, g + 2.25, g + 2.58, .11, .125, PL("#f2f2ee"), skip="b") for s in ((-N, T), (N, -T))]
    q = U(-8.82, 6.0); g = h.gy(*q); cone_(G, *q, g - .1, .2, .17, 8.9, M("#2c2724", "hwood"), n=12); spot_(h, q, .28, g - .3, g + 3); [beam_(D, (-8.82 - .5 * 0, g + y, 6.0), (-8.82, g + y, 7.2), .09, blk) for y in (6.0, 7.9)]; box(h, G, -8.98, -8.66, g + 5.75, g + 8.05, 6.3, 8.9, "#17191c"); [box(h, D, a, b, g + 6.0, g + 7.7, 6.5, 8.7, "#2c3238") for a, b in ((-8.99, -8.98), (-8.66, -8.65))]; box(h, D, -8.95, -8.7, g + 8.05, g + 8.3, 6.6, 8.6, "#22262a")
    q = U(-61.43, 4.64); g = h.gy(*q) if h.Z.contains(Point(q)) else .42; gp = M("#b9bdbe", "plain"); cone_(G, *q, g - .1, .15, .12, 8.0, gp, n=12); spot_(h, q, .22, g - .3, g + 3); [beam_(D, (-61.43, g + y, 4.64), (-61.43, g + y, 9.7), .11, gp) for y in (7.0, 7.95)]; f = Fr(q, -N, T)      # f: 동쪽(남동)을 보는 판, x = -(v-4.64)
    f.box(D, -4.95, -1.3, g + 7.35, g + 8.3, .08, .13, PL("#5a3a24"), skip=""); W.sign(f, -3.35, g + 7.83, .135, 2.5, .6, "공영주차장", ("#5a3a24", "#f2f0ea"), bare=True); W.sign(f, -1.66, g + 7.83, .135, .55, .6, "P", ("#5a3a24", "#f2f0ea"), bare=True)
    f.box(D, -4.98, -1.35, g + 5.8, g + 7.05, .08, .13, PL("#1f6b4a"), skip=""); f.box(D, -4.9, -3.35, g + 5.9, g + 6.95, .13, .135, PL("#5a3a24"), skip="b"); W.sign(f, -4.4, g + 6.6, .14, .95, .32, "차이나타운", ("#5a3a24", "#f2f0ea"), bare=True); W.sign(f, -4.4, g + 6.2, .14, .9, .26, "China Town", ("#5a3a24", "#f2f0ea"), bare=True); W.sign(f, -2.3, g + 6.7, .14, 1.45, .36, "한중문화관", ("#1f6b4a", "#f2f0ea"), bare=True); D.beam(f.p(-2.9, g + 6.2, .14), f.p(-1.75, g + 6.2, .14), .07, .01, PL("#f2f0ea")); [D.beam(f.p(-1.72, g + 6.2, .14), f.p(-1.95, g + 6.2 + s, .14), .07, .01, PL("#f2f0ea")) for s in (.16, -.16)]
    D.beam(f.p(-3.75, g + 6.05, .142), f.p(-3.75, g + 6.35, .142), .07, .01, PL("#f2f0ea")); [D.beam(f.p(-3.75, g + 6.35, .142), f.p(-3.75 + s * .2, g + 6.7, .142), .07, .01, PL("#f2f0ea")) for s in (-1, 1)]
    f.box(D, -2.9, -.75, g + 5.1, g + 5.58, .08, .12, PL("#1f4fa8"), skip=""); W.sign(f, -1.85, g + 5.35, .125, 1.9, .34, "제물량로232번길", ("#1f4fa8", "#f2f0ea"), bare=True); f.box(D, -.3, .3, g + 5.9, g + 7.2, .13, .16, PL("#eceae6"), skip="")
    # 붉은 쇠관 조형물(물줄기 모양)
    u, v = -40.67, 5.44; g = G0(h, u, v); rd2 = PL("#c8281f"); P_ = [(u, g - .05), (u, g + 4.25), (u - .1, g + 4.5), (u - .35, g + 4.62), (u - 2.45, g + 4.62), (u - 2.7, g + 4.52), (u - 2.78, g + 4.3)]; [beam_(G, (p[0], p[1], v), (q_[0], q_[1], v), .17, rd2) for p, q_ in zip(P_, P_[1:])]; cone_(D, *U(u - 2.78, v), g + 4.05, .2, .1, .25, rd2, n=12); cone_(D, *U(u, v), g + 3.5, .13, .13, .12, rd2, n=12); beam_(D, (u, g + 3.55, v), (u - .28, g + 3.55, v), .07, rd2); spot_(h, U(u, v), .18, g - .3, g + 3)
    # 까만 탑: 아트플랫폼 이름
    q = U(-57.7, -.72); g = .44; f = Fr(q, np.array((.745, .667)) , np.array((-.667, .745))); f.box(G, -.5, .5, g - .1, g + 5.25, -.16, .16, PL("#1b1d20"), skip=""); W.sign(f, 0, g + 2.35, .17, .8, .3, "인천", ("#1b1d20", "#f2f2ee"), bare=True); W.sign(f, 0, g + 2.02, .17, .86, .26, "아트플랫폼", ("#1b1d20", "#f2f2ee"), bare=True); [W.sign(f, -.08, g + 1.5 - .17 * k, .17, .55, .13, t, ("#1b1d20", "#dfe0dc"), bare=True) for k, t in enumerate(("INCHEON", "ART", "PLATFORM"))]; fence_(h, f.uv(-.5, 0), f.uv(.5, 0), g - .3, g + 4)
    # 모퉁이: 신호등, 접이 그늘막, 안내판, 주물 등
    q = U(53.24, 6.5); g = h.gy(*q); W.signal(*q, g, tuple(T), tuple(N), 8.9, None, tuple(N)); f = Fr(np.array(q) + N * 3.6, -N, T)      # 팔에 눈 셋 신호등 둘(바깥 것은 signal 이, 안쪽 것은 여기서)
    f.box(G, -.64, .64, g + 5.72, g + 6.2, .07, .27, PL("#24282b"), skip=""); f.box(D, -.78, .78, g + 5.58, g + 6.34, .05, .07, PL("#24282b"), skip=""); [(W.disc(D, f, -.42 + .42 * k, g + 5.96, .285, .155, PL(c)), f.box(D, -.42 + .42 * k - .17, -.42 + .42 * k + .17, g + 6.12, g + 6.15, .27, .47, PL("#24282b"), skip="")) for k, c in enumerate(("#ff4a3a", "#7a5a1c", "#1f5a3a"))]
    Fr(q, -N, T).box(D, -2.7, -1.1, g + 5.35, g + 5.8, .07, .11, PL("#1f4fa8"), skip=""); W.sign(Fr(q, -N, T), -1.9, g + 5.58, .115, 1.45, .32, "제물량로218번길", ("#1f4fa8", "#f2f0ea"), bare=True)
    u, v = 60.0, 5.1; g = G0(h, u, v); box(h, G, u - .17, u + .17, g - .1, g + 2.7, v - .17, v + .17, "#1b1d20"); box(h, D, u - .75, u + .75, g + 2.62, g + 2.78, v - .22, v + .22, "#1b1d20"); [(F0.quad(D, [(u + s * .5, g + 2.66, v - .5), (u + s * .5, g + 2.66, v + .5), (u + s * 3.3, g + 2.42, v + .28), (u + s * 3.3, g + 2.42, v - .28)][::int(s)], PL("#c9cfd1")), F0.quad(D, [(u + s * .5, g + 2.62, v - .5), (u + s * .5, g + 2.62, v + .5), (u + s * 3.3, g + 2.38, v + .28), (u + s * 3.3, g + 2.38, v - .28)][::-int(s)], PL("#b5bcbf"))) for s in (-1, 1)]; spot_(h, U(u, v), .3, g - .3, g + 2.8)
    u, v = 60.0, 6.35; g = G0(h, u, v); box(h, D, u - .33, u + .33, g - .05, g + 2.15, v - .07, v + .07, "#24272b"); box(h, D, u - .36, u - .26, g - .05, g + 2.2, v - .08, v + .08, "#b9c3cc"); box(h, D, u - .18, u + .28, g + 1.2, g + 1.55, v + .07, v + .075, "#c9a08a", skip="b"); box(h, D, u - .1, u + .22, g + .8, g + 1.1, v + .07, v + .075, "#dfe3e4", skip="b"); [box(h, D, u - .2, u + .25 - .06 * (k % 2), g + 1.65 + .07 * k, g + 1.68 + .07 * k, v + .07, v + .075, "#c9ccca", skip="b") for k in range(5)]; fence_(h, U(u - .33, v), U(u + .33, v), g - .3, g + 2.2)
    for u, v, t_ in ((63.55, -2.1, 0), (73.0, -.45, 0), (73.2, -25.4, 0)): lamp3(h, *U(u, v), math.atan2(T[1], T[0]), 2, 4.6)
    q = U(63.9, -.9); g = h.gy(*q); cone_(D, *q, g - .05, .035, .035, 3.5, PL("#9a9da0"), n=8); f = Fr(q, T * -1, -N); D.tri(f.p(-.45, g + 2.72, .04), f.p(.45, g + 2.72, .04), f.p(0, g + 3.45, .04), PL("#2458b0")); f.box(D, -.45, .45, g + 2.55, g + 2.74, .03, .04, PL("#2458b0"), skip="b"); D.beam(f.p(0, g + 3.1, .05), f.p(0, g + 2.9, .05), .05, .01, PL("#f2f2ee")); disc_(D, f, 0, g + 3.2, .05, .05, PL("#f2f2ee"), 8); [D.beam(f.p(0, g + 2.92, .05), f.p(s * .1, g + 2.78, .05), .035, .01, PL("#f2f2ee")) for s in (-1, 1)]; f.box(D, -.34, .34, g + 1.85, g + 2.48, .03, .04, PL("#f2f2ee"), skip="b"); disc_(D, f, 0, g + 2.2, .24, .045, PL("#c8322c")); disc_(D, f, 0, g + 2.2, .18, .05, PL("#f2f2ee")); W.sign(f, 0, g + 2.2, .055, .26, .22, "30", ("#f2f2ee", "#1a1c1e"), bare=True); spot_(h, q, .1, g - .3, g + 2.5)
    h.tree(*U(79.2, 5.4), 8.2, "ginkgo"); [h.bollard(*U(u, v), col="#22262a", h=.8, r=.08, band="#e0b326") for u, v in ((73.9, 4.9), (74.9, 6.0), (59.0, -25.6), (57.6, -25.9))]
    # 보이지 않는 막이: 건널목이 아닌 곳에서 찻길로 내려서지 않게, 차들이 선 앞마당 안으로 들어가지 않게
    inv = lambda *P_: [fence_(h, U(*p), U(*q), -1., 4.) for p, q in zip(P_, P_[1:])]
    for a_, b_ in ((-64.0, -52.4), (-36.95, -36.05), (-12.35, 3.55), (24.55, 25.55), (47.25, 52.9)): inv(*[(u, kv(u) - .05) for u in np.linspace(a_, b_, max(2, int((b_ - a_) / 4) + 1))])
    inv((-64, 6.3), (-66, 6.9), (-72, 8.2), (-80, 9.8), (-90, 11), (-100, 12.8), (-110, 14.6), (-120, 17), (-132, 20.5), (-152, 22.5))      # 232번길 서쪽 찻길(아직 거리사진과 맞추지 않은 곳)
    inv((57.8, kv(57.8) - .05), (58.6, 7.5), *CORNER[:5]); inv((-47.7, -5.8), (-47.7, -1.0), (-.1, -1.0))
    ln = lambda a, b: W.lines.append([round(U(*a)[0], 2), round(U(*a)[1], 2), round(math.atan2(-(U(*b)[1] - U(*a)[1]), U(*b)[0] - U(*a)[0]), 3), round(math.dist(U(*a), U(*b)), 1)]); ln((-44, 2.6), (-14, 2.7)); ln((2, 2.5), (28, 2.6)); ln((34, 2.6), (54, 2.7)); ln((62, -4), (62.2, -23))
