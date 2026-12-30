"""구역 J5: 선린문 위 돌계단, 연오정 앞 갈림마당, 석정루로 가는 길과 석정루. (2026-12-29)

자리: 위성사진(카카오), 선린문 앞 둥근사진(돌계단 아래쪽), 석정루 위층 둥근사진 둘(2016·2022), 누리집 사진으로 짝맞춤해 셈했어요.
높이: 카카오 자전거 길의 고도. 석정루 마당과 갈림마당은 사진 속 길과 바다 수평선이 나란해 거의 평평하게 놓았어요.
어림한 것: 첫 계단 위 계단들의 수와 기울기(방향은 첫 계단과 갈림목이 한 줄이라 그대로 이었어요), 연오정 뒤와 숲속 땅, 석정루 남서쪽 비탈, 나무 하나하나의 자리.
비운 것: 읽히지 않는 안내판 글씨, 흰 기둥 조각의 글자, 펼침막. 매점은 지금 있는지 알 수 없어 짓지 않았어요."""
import jayu_brick as BK
from cnkit import *
from paeru_china9 import LR
from paeru_jayu1 import hedge, fence_, bench
from paeru_jayu2 import tw
from paeru_jayu4 import rockw
from paeru_china11 import balus
import chinatown_gates as GATE
from glbkit import Mesh as Ms, hexcol
from figures import sphere
R2 = math.sqrt(.5); S0 = np.array([229.95, 47.45]); YS, YY = 45.0, 46.0; YD1 = YS + .35 + 3.7
SP = lambda s, p: (S0[0] + (p - s) * R2, S0[1] - (p + s) * R2)                                       # 석정루 가운데에서 북서로 s, 북동으로 p
OCT = lambda ap, c=S0: [(c[0] + ap / math.cos(math.pi / 8) * math.sin(math.radians(22.5 + 45 * k)), c[1] - ap / math.cos(math.pi / 8) * math.cos(math.radians(22.5 + 45 * k))) for k in range(8)]
# ── 돌계단 ──
TH = math.radians(4.6); C0, AX, AN = np.array([229.55, -29.1]), np.array([math.cos(TH), math.sin(TH)]), np.array([-math.sin(TH), math.cos(TH)])      # 계단 줄: 선린문 앞에서 동쪽(남으로 4.6도)으로 곧게. a = 줄을 따라, w = 남쪽(+)·북쪽(-)
Q = lambda a, w=0.: (float(C0[0] + AX[0] * a + AN[0] * w), float(C0[1] + AX[1] * a + AN[1] * w)); AT = lambda p: float((np.asarray(p, float)[:2] - C0) @ AX); QB = lambda a, b, u, v: Polygon([Q(a, u), Q(b, u), Q(b, v), Q(a, v)])
YA = 35.55; N1, T1, R1 = 54, .3426, .185; AB = N1 * T1; YB = YA + N1 * R1                                       # 첫 계단: 쉰네 단
FL2 = [(22.5, 29.3, YB, YB + 3.6, 20), (32.9, 41.9, 49.14, 52.44, 20), (44.4, 49.8, 52.44, 53.94, 12)]          # 그 위 계단(어림): 스무 단·스무 단·열두 단, 사이마다 참
YS1 = lambda a: float(np.interp(a, [0, AB], [YA, YB])); PRF = lambda a: float(np.interp(a, [0, AB, 22.5, 29.3, 32.9, 41.9, 44.4, 49.8, 56.2], [YA, YB, YB, 49.14, 49.14, 52.44, 52.44, 53.94, 54.1]))
WN = [Q(.45, -3.98), Q(3.0, -3.86), Q(11.7, -3.45)]; WS = [Q(.3, 2.45), Q(3.0, 2.4), Q(10.6, 2.2)]; WT = lambda p: 35.5 + (3.1 + .27 * AT(p) if (np.asarray(p, float)[:2] - C0) @ AN < 0 else 2.7 + .288 * AT(p))      # 옹벽 윗면(둥근사진 속 울타리 밑 높이로 셈)
TP = [Q(49.8), Q(53.0), (285.5, -24.7)]; TY = [53.94, 53.95, 54.1]
# ── 갈림목에서 갈림마당까지, 석정루 길 ──
MC = [(274.4, -1.0), (276.4, -6.0), (278.2, -11.0), (280.3, -16.5), (282.9, -21.3), (285.5, -24.7)]; MY = [46.95, 48.2, 49.75, 51.6, 53.45, 54.1]
PA, PB = np.array(SP(-1.1, 14.3)), np.array([262.8, 14.6]); PD = (PB - PA) / np.hypot(*(PB - PA)); PN = np.array([PD[1], -PD[0]])      # PN: 길 북서쪽
OC = np.array([268.4, 8.7])                                                                             # 팔각 고리 가운데
YC = np.array([265.6, -11.6]); FO = np.array([math.sin(math.radians(152)), -math.cos(math.radians(152))]); FT = np.array([-FO[1], FO[0]]); YG = 48.3      # 연오정: 가운데, 앞쪽
SA, SB = np.array([275.9, 8.0]), np.array([272.2, 12.7]); SD = (SB - SA) / np.hypot(*(SB - SA)); SN = np.array([SD[1], -SD[0]]); SN = SN if SN[0] > 0 else -SN      # 벚꽃길에서 오르는 잿빛 단
AP_ = YC + FO * 4.55
YARD = [tuple(PB + PN * 2.2), (260.7, 9.0), (261.1, 4.0), (262.3, -1.0), (264.2, -4.6), tuple(AP_ + FT * 2.15), tuple(AP_ - FT * 2.15), (270.6, -5.2), (272.15, -1.9), (276.6, -2.0), (275.5, .8), (275.2, 6.4), tuple(SA), tuple(SB), (267.9, 17.2), tuple(PB - PN * 2.2)]
YARD = YARD if Point(*(AP_ + FT * 2.15)).distance(Point(264.2, -4.6)) < Point(*(AP_ - FT * 2.15)).distance(Point(264.2, -4.6)) else [*YARD[:5], YARD[6], YARD[5], *YARD[7:]]
CW = [(277.6, 7.6), (280.5, 3.0), (283.6, -.8), (287.6, -4.6)]                                              # 벚꽃길 서쪽 가장자리
RWL = [(276.45, 7.3), (277.52, 7.5), (278.62, 5.85)]                                                          # 벚꽃길 옹벽의 끝 토막: 단 옆에서 시작해 옛 옹벽에 이어져요
ZONE = [(229.35, -26.4), (230.2, -26.4), (229.9, -23.3), (236.0, -21.5), (246.0, -20.0), (250.0, -12.0), (251.5, -2.0), (247.0, 10.0), (238.0, 20.0), (226.0, 25.5), (216.0, 30.5), (211.5, 40.0), (210.5, 52.0), (212.6, 62.0), (214.3, 65.5), (227.0, 75.2), (236.0, 68.6), (246.6, 53.4), (258.6, 37.4), (265.6, 26.0), (273.2, 15.2), (277.6, 7.6), (280.5, 3.0), (283.6, -.8), (287.6, -4.6), (291.0, -8.4), (293.2, -14.0), (292.4, -19.0), (291.3, -23.6), (291.4, -28.2), (287.4, -31.3), (279.0, -33.4), (272.6, -34.8), (266.0, -36.0), (250.0, -36.8), (236.0, -36.8), (230.1, -33.2), (229.35, -32.4)]
LOWL = [(217.4, 30.2), (214.4, 38.0), (213.5, 48.0), (213.9, 57.0), (219.6, 64.4), (228.0, 68.4), (235.4, 65.4), (240.2, 60.4)]      # 남서쪽 비탈 아래 옹벽 줄
CTL = [(231, -28, 35.6), (247, -28, 45.0), (270, -28, 51), (285, -24, 54.6), (276, -6, 48.2), (268, 8, 46), (240, 38, 45), (230, 47, 45), (214, 60, 34), (212, 40, 35.3), (228, 72, 31), (246, 54, 34.6), (259, 38, 38.9), (273, 15, 44.2), (290, -10, 50), (240, 20, 43.7), (250, 0, 46.3), (236, -22, 39.2)]
GONE = []
W3_ = [tuple(np.array(p) + np.array([.05, .06])) for p in (tuple(SB + SD * .04), (267.9, 17.2), tuple(PB - PN * 2.2 + PD * .3))]
SQ = [SP(s, p) for s, p in ((.95, 5.0), (.98, 4.35), (1.15, 3.85), (1.22, 3.25), *[(.42 + .8 * math.cos(a), 3.2 - .8 * math.sin(a)) for a in np.linspace(.2, math.pi / 2, 6)], (-.4, 2.4), (-1.25, 2.4), (-1.9, 2.4))]      # 누각 계단 가운데 줄(아래→위). 첫·끝 토막은 평평한 곳
_L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(SQ[1:-1], SQ[2:-1])])]; SY = [YS + .35, *[YS + .35 + 3.7 * v / _L[-1] for v in _L], YD1]
def old_fix(js, e, I):
    """누각 자리가 옮겨졌으니 층을 나눠 재는 자리와 계단 식도 새 누각에 맞춰요"""
    e["twoDeck"] = [[round(float(S0[0]), 2), round(float(S0[1]), 2), 5.8], [round(float(YC[0]), 2), round(float(YC[1]), 2), 5.4]]; c = SP(.3, 3.1)
    e["spirals"] = [dict(x=round(c[0], 3), z=round(c[1], 3), r=2.5, ro=2.9, rm=0, hw=.56, turn=1, y0=round(YS + .35, 3), y1=round(YD1, 3), path=[[round(float(p[0]), 3), round(float(p[1]), 3), round(float(y), 3)] for p, y in zip(SQ, SY)])]
    w = (e.get("night") or {}).get("warm")
    if w: e["night"]["warm"] = [q for q in w if not (abs(q[0] - 231.5) < 2 and abs(q[2] - 48) < 2 or abs(q[0] - 267) < 2 and abs(q[2] + 14) < 2)] + [[float(S0[0]), YD1 + 3.0, float(S0[1])], [float(YC[0]), YG + 3.4, float(YC[1])]]
    if e.get("lines"): e["lines"] = [q for q in e["lines"] if not I(q[0], q[1])]

def nrm_(P):
    q = [np.array(p, float) for p in P]; o = []
    for k in range(len(q)): t = q[min(len(q) - 1, k + 1)] - q[max(0, k - 1)]; t /= np.hypot(*t); o.append(np.array([-t[1], t[0]]))
    return o
def interp_(P, Y):
    L = LineString(P); u = [L.project(Point(p)) for p in P]; return lambda x, z: float(np.interp(L.project(Point(x, z)), u, Y))
def vec(f): return lambda x, z: np.vectorize(f, otypes=[float])(np.asarray(x, float), np.asarray(z, float)) if np.ndim(x) else f(float(x), float(z))
def build():
    h = Hand("j5", ZONE, CTL, seed=1966, join="paeru_jayu5", smooth=.08); W = h.W; Pg = lambda q: Polygon(q).buffer(0)
    plz = Pg(OCT(11.1)); mouth = Pg([OCT(11.1)[0], OCT(11.1)[1], tuple(PA - PN * 2.2), tuple(PA + PN * 2.2)]).buffer(.01); way = Pg([tuple(PA + PN * 2.2), tuple(PB + PN * 2.2), tuple(PB - PN * 2.2), tuple(PA - PN * 2.2)]); yd = Pg(YARD); mn = LineString(MC).buffer(2.3, cap_style=2, join_style=1); fork = unary_union([Point(285.5, -24.7).buffer(3.1), LineString([(285.5, -24.7), (289.2, -22.7), (293.5, -20.9)]).buffer(1.9, cap_style=2), LineString([(285.5, -24.7), (290.6, -31.6)]).buffer(2.3, cap_style=2), Pg([Q(51.4, 1.8), Q(55, 1.8), (283.4, -21.0), (281.2, -20.6)])]); top = LineString(TP).buffer(1.85, cap_style=2, join_style=1); mn = max(polys(mn.difference(top)), key=lambda g: g.area)
    f1 = QB(0, AB, -1.62, 1.62); f2 = [QB(a, b, -1.55, 1.55) for a, b, *_ in FL2]; stp = Pg([tuple(SA), tuple(SB), tuple(SB + SN * 2.5), tuple(SA + SN * 2.5)])
    plin = h.level(Pg(OCT(5.27)), YS + .35, fit=False); pl = h.level(unary_union([plz, mouth, way]), vec(lambda x, z: float(np.interp((np.array([x, z]) - S0) @ [R2, -R2], [14.0, 46.4], [YS, YY - .05]))), fit=False)
    my = interp_(MC, MY); FL_ = [(x, z, YY - .03) for x, z in ((262.8, 14.6), (261.2, 13.1), (264.4, 16.2), (260.8, 9), (264, 8), (268.4, 8.7), (272, 8), (275.4, 6.4), (275.9, 8), (274, 10.4), (272.2, 12.7), (267.9, 17.2), (268, 13), (261.2, 4.4), (265, 4), (270, 4), (275.3, 3.6), (264.6, 11.6))] + [(261.9, .6, 46.18), (266, .4, 46.32), (270.4, .4, 46.5), (275.5, .8, 46.72), (262.4, -1.2, 46.5), (267, -3.2, 47.0), (264.4, -4.9, 47.3), (269.4, -5.6, 47.45), (270.7, -5.3, 47.4), (266.4, -7.2, 47.72), (268.6, -7.2, 47.75), (269.8, -8.4, 47.95), (271.6, -3.2, 47.1)] + [(*(np.array(p) + m * w), y) for (p, y), m in zip(list(zip(MC, MY)), nrm_(MC)) for w in (-2.3, 0, 2.3)]
    tri = Pg([tuple(AP_ - FT * 2.15), tuple(AP_ + FT * 2.15), (270.6, -5.2), (272.15, -1.9), (274.6, -4.6), (276.0, -8.4), (272.8, -9.6)]).difference(yd).difference(mn); uni = unary_union([yd, mn.difference(yd), tri]).buffer(.01).difference(fork); yl = ml = h.level(uni, [[*v] for v in FL_], fit=False); fk = h.level(fork, [[285.5, -24.7, 54.1], [*Q(53.1, -1.7), 53.96], [*Q(53.1, 0), 53.96], [*Q(53.1, 1.7), 53.92], [283.6, -22.2, 53.7], [285.3, -21.0, 53.75], [*Q(51.6, 1.85), 53.93], [281.4, -20.8, 53.2], [282.4, -21.9, 53.62], [288.6, -22.8, 54.3], [291.4, -21.6, 54.5], [287.4, -27.4, 54.8], [289.4, -29.8, 55.9], [290.4, -31.2, 56.5]]); tl = h.level(top, vec(interp_(TP, TY)), fit=False)
    ap = h.level(Pg([(276.6, 7.35), tuple(SA), tuple(SB), tuple(SB + SD * .9), (273.2, 15.2), (277.6, 7.6)]).difference(yd), [[277.4, 7.6, 45.75], [275.7, 11.0, 45.2], [273.4, 15.0, 44.25], [276.1, 8.2, 45.75], [273.6, 12.6, 44.75], [271.6, 14.0, 44.4]])
    fnt = h.level(Pg([(229.3, -26.3), (229.3, -32.5), (229.9, -33.1), Q(.15, -4.0), Q(.15, -2.3), Q(.02, -2.3), Q(.02, 1.62), Q(.3, 1.62), Q(.3, 2.45), (229.9, -26.3)]), YA - .02, fit=False); l1 = h.level(QB(AB, 22.5, -2.95, 2.75), YB, fit=False); l2 = h.level(QB(29.3, 32.9, -1.85, 1.85), 49.14, fit=False); l3 = h.level(QB(41.9, 44.4, -2.0, 1.85), 52.44, fit=False)
    ya = lambda e: vec(lambda x, z: YS1(AT((x, z))) + e); dit = h.level(QB(.05, 11.8, -2.3, -1.62), ya(-.42), fit=False); slb = h.level(Pg([Q(.15, -2.3), Q(11.8, -2.3), WN[2], WN[1], WN[0], Q(.15, -4.02)]), ya(.06), fit=False); sst = h.level(Pg([Q(.0, 1.62), Q(10.7, 1.62), WS[2], WS[1], WS[0]]), ya(-.16), fit=False); co = unary_union([dit, slb, sst])
    lowp = h.Z.intersection(Pg([*LOWL, (246.0, 54.4), (246.6, 53.4), (236, 68.6), (227, 75.2), (214.3, 65.5), (212.6, 62), (210.5, 52), (211.5, 40), (216.0, 30.4)])); lw = h.level(lowp, [[216.4, 30.6, 36.0], [212.4, 40, 35.4], [211.4, 52, 34.4], [213, 60, 33.4], [216.6, 65.6, 32.2], [222, 69.6, 31.4], [227, 74, 30.6], [234, 68.6, 31.8], [238.6, 64, 32.6], [243.6, 57, 33.9], [219, 66, 32.6], [228, 70, 31.6]])
    P_ = [(*Q(a, w), WT(Q(a, w)) - .12) for w in (-4.75, 3.1) for a in (.7, 3, 6, 9)] + [(*Q(a, w), WT(Q(a, w)) + .15) for a in (1.5, 5, 9) for w in (-7.0, 5.6)] + [(*Q(a, w), YS1(a) + .06) for a, w in ((12.6, -2.5), (15, -2.4), (17.6, -2.4), (11.8, 2.4), (14, 2.4), (17.6, 2.4))] + [(*Q(a, w), PRF(a) + .08) for a in (24, 26, 28, 34.5, 37, 39, 41, 45.4, 47, 49) for w in (-2.6, 2.6)] + [(*Q(16.5, -6.0), 46.3), (252.6, -34.0, 47.0), (257, -33.2, 48.4), (262, -32.8, 49.8), (267, -32.6, 51.0), (272.4, -33.4, 51.7), (283, -29.6, 54.3), (278, -30.6, 53.3),
        (238, -21.6, 40.6), (244, -21, 42.6), (250, -19, 44.6), (256, -19, 46.3), (262, -19, 47.9), (268, -18.6, 49.4), (274, -18.6, 50.8), (277.6, -20, 52.0), (256, -10, 46.8), (260, -8, 47.4), (261, -14, 48.0), (265.6, -16.6, 48.7), (270.6, -14.6, 49.0), (273.5, -8, 48.6), (275, -13, 49.6), (258, -2, 46.7), (259.4, 5, 45.9), (258.8, 11, 45.8), (254, 8, 45.6),
        (279.6, -4, 48.6), (278.8, .5, 47.0), (277.4, 4.0, 46.4), (281.6, -1.6, 48.2), (285.4, -4.8, 49.4), (282, -9, 50.0), (284, -15, 51.8), (287, -19, 53.4), (289, -12, 51.6), (291.6, -16, 53.0), (287.4, -21.6, 54.0)] + [(*(PA + PD * u + PN * v), YS + (YY - YS) * u / 32 + e) for u in (0, 8, 16, 24, 31) for v, e in ((2.7, .12), (6, -.1), (11, -.9), (-2.7, .12), (-5.6, -.35))] + [(*(S0 + 11.6 / math.cos(math.radians(d)) * np.array([math.sin(math.radians(b + d)), -math.cos(math.radians(b + d))])), YS - .04) for b in (90, 135, 180, 225, 270, 315, 360) for d in (-21, -10, 0, 10, 21)] + [(*(S0 + 13.2 * np.array([math.sin(math.radians(b)), -math.cos(math.radians(b))])), YS - .75) for b in range(95, 350, 22)] + [(*(S0 + 15.6 * np.array([math.sin(math.radians(b)), -math.cos(math.radians(b))])), y) for b, y in ((100, 43.0), (135, 42.4), (165, 41.8), (190, 41.6), (215, 41.8), (240, 41.8), (265, 41.8), (290, 42.0), (320, 43.4), (350, 44.0))] + [(*np.array(LineString(LOWL).interpolate(u).coords[0]), y) for u, y in ((1, 38.6), (9, 39.4), (19, 39.6), (28, 39.2), (38, 38.8), (46, 38.8), (54, 39.0), (61, 38.6))] + [(246, 44, 41.6), (252, 38, 42.2), (262.4, 22.6, 44.9), (264.0, 17.6, 45.7), (266.2, 19.6, 44.5), (268.4, 18.0, 44.0), (270.8, 15.0, 44.4), (271.7, 14.05, 44.5), (272.3, 14.5, 44.38), (240, 26, 44.0), (232, 28, 42.0), (224, 32, 40.8), (246, 16, 45.0)]
    # 길과 마당 가장자리에서는 풀밭이 바닥과 거의 같은 높이로 이어져요(걷는 길 옆에 까닭 없는 턱이 서지 않게)
    lv_ = [(g, h.lv(g) if g is not way else h.lv(pl)) for g in (uni, fk, tl, ap, l1, l2, l3, way)]; al = unary_union([g for g, _ in lv_] + [pl, co, f1, *f2, stp, Point(*(AP_ + FO * -1.5)).buffer(3.2)]); E_ = []
    for g, f in lv_:
        o = g.buffer(.5, join_style=1).exterior
        for u in np.arange(0, o.length, 1.8):
            p = o.interpolate(u)
            if al.distance(p) > .4 and h.Z.buffer(-.6).contains(p) and LineString(W3_).distance(p) > 1.0 and LineString(RWL).distance(p) > 1.2: q = shapely.ops.nearest_points(g, p)[0]; E_.append((p.x, p.y, f(q.x, q.y) - .03))
    ed = unary_union([Point(p[:2]) for p in E_]); P_ = [p for p in P_ if ed.distance(Point(p[:2])) > 1.7] + E_
    hill = h.level(h.Z.buffer(0), [[*v] for v in P_])
    h.used = unary_union([f1, *f2, LineString(WN).buffer(.1, cap_style=2), LineString(WS).buffer(.1, cap_style=2), stp.intersection(h.Z), Pg(OCT(5.27))])
    paving(h, plin, pl, yl, ml, fk, tl, ap, (l1, l2, l3, dit, slb, sst, fnt), plz, mouth, way, yd, mn, fork, top, hill); h.add("lawn", tri, col="#6d6a45", lift=.0, on=yl); h.add("lawn", hill, col="#6d6a45", lift=.0, on=hill); h.add("lawn", lowp, col="#77745a", lift=.0, on=lw); h.add("lawn", h.Z.buffer(0), col="#6d6a45", lift=.0)
    h.walls += [LineString([*OCT(5.35), OCT(5.35)[0]]), LineString(WN), LineString(WS), LineString([Q(.1, -2.3), Q(11.8, -2.3)]), LineString([Q(.1, -3.9), Q(.1, -2.3)]), LineString([SA, SB]), LineString(RWL)]
    h.bake(); stair1(h); stair2(h); pavilion(h); plaza(h); wayside(h); yardside(h); yeonoh(h); woods(h, hill, lowp); spots(h); return h

RB, BG, GRY, GR = "#a5644f", "#c9ad83", "#c3c2bb", "#77726c"                  # 붉은 벽돌 · 베이지 벽돌 · 화강석 줄 · 짙은 회색 띠
def checker(h, poly, lv, o, d, size=2.0, half=2.0, bands=6.0, cr=RB, cb=BG):
    """바둑판 길: 붉은 칸과 베이지 칸, 몇 칸마다 가로지르는 짙은 회색 띠"""
    d = np.array(d, float) / np.hypot(*d); n = np.array([-d[1], d[0]]); b = poly.bounds; R = int(max(b[2] - b[0], b[3] - b[1]) * 1.5 / size) + 2; sq = lambda a0, a1, c0, c1: Polygon([np.array(o) + d * a + n * c for a, c in ((a0, c0), (a1, c0), (a1, c1), (a0, c1))]); m = int(math.ceil(half / size)); red = []
    if bands: h.add("brickred", unary_union([sq(k * bands - .2, k * bands + .2, -half * 2, half * 2) for k in range(-R, R)]).intersection(poly), col=GR, mat="bpave", lift=.0, on=lv)
    for i in range(-R, R):
        for j in range(-m, m):
            if (i + j) % 2 == 0: red.append(sq(i * size, (i + 1) * size, j * size, (j + 1) * size))
    h.add("brickred", unary_union(red).intersection(poly), col=cr, mat="bpave", lift=.0, on=lv); h.add("walk", poly, col=cb, mat="bpave", lift=.0, on=lv)
def kerbs(h, L, lv, w=.18, sd=None): h.add("kerb", LineString(L).buffer(w / 2, cap_style=2, join_style=2), col="#bdbbb3", lift=.03, on=lv)
def paving(h, plin, pl, yl, ml, fk, tl, ap, LS, plz, mouth, way, yd, mn, fork, top, hill):
    Pg = lambda q: Polygon(q).buffer(0); l1, l2, l3, dit, slb, sst, fnt = LS
    # 석정루 마당: 변마다 벽돌 띠가 엇갈리고, 띠와 띠·변과 변 사이는 화강석 줄
    ray = unary_union([LineString([S0, OCT(11.3)[k]]).buffer(.15, cap_style=2) for k in range(8)]); rim = Pg(OCT(11.1)).difference(Pg(OCT(10.82))); gate_ = LineString([OCT(11.1)[0], OCT(11.1)[1]]).buffer(.6); h.add("kerb", rim.difference(gate_), col="#bdbbb3", lift=.03, on=pl); h.add("walk", ray.intersection(plz), col=GRY, mat="stone", lift=.0, on=pl)
    for k in range(8):
        a, b = OCT(20)[(k + 7) % 8], OCT(20)[k]; w = Pg([tuple(S0), a, b]); u = 5.65
        for t, c in (((1.05, RB), (.2, GRY), (2.65, BG), (.2, GRY), (1.1, RB)) if k % 2 else ((1.1, BG), (.2, GRY), (1.95, RB), (.2, GRY), (1.75, BG))): h.add("brickred" if c == RB else "walk", Pg(OCT(u + t)).difference(Pg(OCT(u))).intersection(w), col=c, mat="stone" if c == GRY else "bpave", lift=.0, on=pl); u += t
    h.add("walk", plz, col="#cbc8bf", mat="slab", lift=.0, on=pl)
    for s in (1, -1): kerbs(h, [tuple(PA + PN * s * 2.11), tuple(PB + PN * s * 2.11)], pl); kerbs(h, [tuple(PA + PN * s * 2.11), OCT(11.0)[0 if s > 0 else 1]], pl)
    checker(h, unary_union([way, mouth]), pl, tuple(PA), PD, 2.0, 2.2, 0, "#a8786a", "#b3a48f")
    # 갈림마당: 잿빛 팔각 고리와 부채꼴 바닥
    ring = Point(*OC); o8 = lambda r: Pg(OCT(r * math.cos(math.pi / 8), OC)); h.add("walk", o8(2.35).difference(o8(1.75)), col="#8f9492", mat="slab", lift=.01, on=yl); h.add("brickred", o8(1.75), col="#8f4a3c", mat="bpave", lift=.0, on=yl)
    edge = [Q for Q in (YARD,)][0]; L = LineString([*edge, edge[0]])
    for a, b in ((0, 5), (6, 8), (9, 12), (14, 15)): kerbs(h, edge[a:b + 1], yl)
    ap_ = LineString([YC + FO * 4.5, YC + FO * 13]).buffer(2.15, cap_style=2).intersection(yd); fan = [math.radians(v) for v in (-22.5, 22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5)]
    h.add("walk", unary_union([LineString([OC, OC + 14 * np.array([math.sin(a), -math.cos(a)])]).buffer(.13, cap_style=2) for a in fan]).intersection(yd).difference(ap_), col=GRY, mat="stone", lift=.0, on=yl); h.add("walk", LineString([YC + FO * 12.86 + FT * 2.15, YC + FO * 12.86 - FT * 2.15]).buffer(.14, cap_style=2).intersection(Pg([tuple(OC), *[tuple(OC + 22 * np.array([math.sin(t), -math.cos(t)])) for t in (-math.pi / 8, 0, math.pi / 8)]])).union(unary_union([LineString([YC + FO * 4.5 + FT * s * 1.2, YC + FO * 13 + FT * s * 1.2]).buffer(.1, cap_style=2) for s in (-1, 1)])).intersection(yd), col=GRY, mat="stone", lift=.0, on=yl); h.add("brickred", ap_, col=RB, mat="bpave", lift=.0, on=yl)
    for k, a in enumerate(fan):
        b = a + math.pi / 4; q = Pg([tuple(OC), *[tuple(OC + 22 * np.array([math.sin(t), -math.cos(t)])) for t in np.linspace(a, b, 4)]]); h.add("brickred" if k % 2 == 0 else "walk", q.intersection(yd), col=RB if k % 2 == 0 else BG, mat="bpave", lift=.0, on=yl)
    h.add("walk", yd, col=BG, mat="bpave", lift=.0, on=yl)
    # 탑 쪽으로 오르는 길, 갈림목, 돌계단 위 길
    for s in (1, -1): kerbs(h, [p for p in LineString(TP).parallel_offset(1.76, "left" if s > 0 else "right", join_style=1).coords if not fork.contains(Point(p))], tl)
    BK.brickpath(h, fork.intersection(BK.CL.buffer(2.45)), fk); h.add("brickred", fork.intersection(LineString([(287.0, -23.9), (289.2, -22.7), (294.5, -20.6)]).buffer(2.4, cap_style=2)), col="#a5665a", mat="bpave", lift=.0, on=fk); h.add("walk", fork, col="#b9aa94", mat="bpave", lift=.0, on=fk)
    BK.brickpath(h, mn.difference(yd).difference(fork), ml)
    h.add("walk", mn, col=BG, mat="bpave", lift=.0, on=ml); h.add("walk", LineString([Q(43.15, -1.9), (272.3, -30.6), (272.2, -34.9)]).buffer(1.1, cap_style=2, join_style=1).difference(l3), col="#b3a48a", mat="stucco", lift=.0, on=hill)
    h.add("walk", top, col="#aaa79f", mat="bpave", lift=.0, on=tl); h.add("walk", l1, col="#b5b2a8", mat="slab", lift=.0, on=l1); [h.add("walk", l, col="#aeb0ae", mat="bpave", lift=.0, on=l) for l in (l2, l3)]
    # 돌계단 양옆: 콘크리트 비탈과 물길 / 벚꽃길 옆 물길 쇠덮개
    h.add("conc", fnt, col="#a39a8a", lift=.0, on=fnt); h.add("gutter", dit, col="#5f5b54", lift=.0, on=dit); h.add("conc", slb, col="#9c9281", lift=.0, on=slb); h.add("conc", sst, col="#a29a8c", lift=.0, on=sst); g = LineString([SA + SN * 2.1 - SD * .3, SB + SN * 3.0 + SD * .8]).buffer(.22, cap_style=2); h.add("gutter", g, col="#8d9293", lift=.0, on=ap); h.add("walk", Pg([(276.6, 7.35), tuple(SA), tuple(SB), tuple(SB + SN * 3.6), (277.6, 7.6)]).intersection(ap), col="#a9a498", mat="stucco", lift=.0, on=ap); [h.paint(LineString([p - SN * .16, p + SN * .16]).buffer(.012, cap_style=2), "#55595a", lift=.012, trim=False) for p in (SA + SN * (2.1 + .9 * v) - SD * .3 + (SB - SA + SD * 1.1) * v for v in np.linspace(.02, .98, 60))]; h.add("lawn", ap, col="#6d6a45", lift=.0, on=ap)

def wavefence(h, L, y, H=1.0):
    """흰 물결 살 울타리: 연두 기둥 2 m 마다, 가는 세로 살과 물결 줄, 잎사귀 조각"""
    D = h.W.D; L = LineString(L); n = max(1, round(L.length / 2.0)); P = [np.array(L.interpolate(L.length * k / n).coords[0]) for k in range(n + 1)]; Y = [y(p) for p in P]; gn, wt, lf = PL("#8cc63f"), PL("#e4e6e2"), PL("#7fc87a")
    for p, v in zip(P, Y): D.beam(V(p[0], v - .05, p[1]), V(p[0], v + H + .1, p[1]), .1, .1, gn)
    for k in range(n):
        a, b = P[k], P[k + 1]; q = lambda u, e: V(a[0] + (b[0] - a[0]) * u, Y[k] + (Y[k + 1] - Y[k]) * u + e, a[1] + (b[1] - a[1]) * u); [D.beam(q(.03, e), q(.97, e), .045, .045, wt) for e in (.12, H - .06)]; [D.beam(q(j / 13, .02 if j % 6 == 1 else .12), q(j / 13, H - .06), .022, .022, wt) for j in range(1, 13)]
        for c, p_ in ((.38, 0), (.55, 1.1)): W_ = [q(u, H * c + .08 * math.sin(u * 6.3 + p_ + k)) for u in np.linspace(.03, .97, 8)]; [D.beam(s, t, .025, .025, wt) for s, t in zip(W_, W_[1:])]
        for u, e in ((.22, .5), (.55, .36), (.8, .6)): c = q(u, H * e); t = (b - a) / np.hypot(*(b - a)) * .07; o = np.array([-t[1], t[0]]) * .5; [D.tri(c + [t[0] + s * o[0], 0, t[1] + s * o[1]], c + [-t[0] + s * o[0], .07, -t[1] + s * o[1]], c + [-t[0] + s * o[0], -.07, -t[1] + s * o[1]], lf) if s > 0 else D.tri(c + [t[0] + s * o[0], 0, t[1] + s * o[1]], c + [-t[0] + s * o[0], -.07, -t[1] + s * o[1]], c + [-t[0] + s * o[0], .07, -t[1] + s * o[1]], lf) for s in (1, -1)]
        fence_(h, a, b, min(Y[k], Y[k + 1]) - 1, max(Y[k], Y[k + 1]) + H)
def pipefence(h, L, y, H=1.05, col="#2f6b4a"):
    """초록 쇠관 울타리: 굽은 모서리 칸, 세로 살"""
    D = h.W.D; L = LineString(L); n = max(1, round(L.length / 1.9)); P = [np.array(L.interpolate(L.length * k / n).coords[0]) for k in range(n + 1)]; Y = [y(p) for p in P]; c = PL(col)
    for k in range(n):
        a, b = P[k], P[k + 1]; q = lambda u, e: V(a[0] + (b[0] - a[0]) * u, Y[k] + (Y[k + 1] - Y[k]) * u + e, a[1] + (b[1] - a[1]) * u); [D.beam(q(s, -.1), q(s, H - .08), .05, .05, c) for s in (.03, .97)]; [D.beam(q(s, H - .08), q(t, H), .05, .05, c) for s, t in ((.03, .07), (.97, .93))]; D.beam(q(.07, H), q(.93, H), .05, .05, c); D.beam(q(.03, .16), q(.97, .16), .035, .035, c); [D.beam(q(j / 11, .16), q(j / 11, H), .02, .02, c) for j in range(1, 11)]; fence_(h, a, b, min(Y[k], Y[k + 1]) - .6, max(Y[k], Y[k + 1]) + H)
def stairs_(h, a0, a1, w, y0, y1, n, tr, ri, nose=None):
    G = h.W.G; t, r = (a1 - a0) / n, (y1 - y0) / n; P = lambda a, v, y: V(Q(a, v)[0], y, Q(a, v)[1])
    for k in range(n):
        a, y = a0 + t * k, y0 + r * (k + 1); G.quad(P(a, -w, y - r - .06), P(a, w, y - r - .06), P(a, w, y - .05), P(a, -w, y - .05), ri); G.quad(P(a, -w, y - .05), P(a, w, y - .05), P(a, w, y), P(a, -w, y), nose or tr); e = min(.12, t * .3)
        if nose: G.quad(P(a, -w, y), P(a, w, y), P(a + e, w, y), P(a + e, -w, y), nose); G.quad(P(a + e, -w, y), P(a + e, w, y), P(a + t, w, y), P(a + t, -w, y), tr)
        else: G.quad(P(a, -w, y), P(a, w, y), P(a + t, w, y), P(a + t, -w, y), tr)
        for v, s in ((-w, 1), (w, -1)): q = [P(a, v, y - 1.2), P(a + t, v, y - 1.2), P(a + t, v, y), P(a, v, y)]; G.quad(*(q[::-1] if s > 0 else q), ri)
    h.flights.append(QB(a0, a1, -w, w))
def stair1(h):
    """선린문 위 돌계단: 쉰네 단, 세 단마다 공 머리 화강석 기둥과 굵은 돌난간, 양옆 엇결 견치석 옹벽 위 흰 물결 울타리(계단이 옹벽 높이를 따라잡는 데서 끝나요)"""
    G, D = h.W.G, h.W.D; stairs_(h, 0, AB, 1.62, YA, YB, N1, M("#b3ada1", "stucco"), M("#87827a", "stucco"), M("#c3beb3", "stucco"))
    for s in (-1, 1): balus(h, [(*(lambda p, y: (p[0], y, p[1]))(Q(.17 + T1 * 3 * j, s * 1.465), YA + R1 * 3 * j + R1),) for j in range(18)] + [(Q(AB + .2, s * 1.465)[0], YB, Q(AB + .2, s * 1.465)[1])], 1.0)
    rb = M("#8f8b82", "dia")
    for L, o in ((WN, -1), (WS, 1)):
        ln = LineString(L); at = lambda q, ln=ln: ln.interpolate(q).coords[0]; h.wall(L, lambda q, at=at: max(WT(at(q)), YS1(AT(at(q))) + .1), rb, y0=lambda q, at=at: YS1(AT(at(q))) - .9, th=.4, side=tw(L, Q(5, o * 9)), capc="#b5b1a6", capw=.03, caph=.1, step=.8); F = [tuple(np.array(p) + AN * o * .2) for p in L]; wavefence(h, F, lambda p: max(WT(p), YS1(AT(p)) + .1) + .1); hedge(h, [tuple(np.array(p) + AN * o * 1.0) for p in L], .8, .8, .55, "shrub")
    for (x, z), o in ((Q(.12, -3.98), -1), (Q(.12, 2.45), 1)): G.cbox((x, YA + 1.25, z + o * .2), (.46, 3.2, .4), rb, -TH)
    # 북쪽 콘크리트 비탈판의 도랑 쪽 옆면과 앞면
    cc = M("#a79e8e", "stucco"); P = lambda a, v, y: V(Q(a, v)[0], y, Q(a, v)[1])
    for k in range(12): a, b = .15 + 11.65 * k / 12, .15 + 11.65 * (k + 1) / 12; G.quad(P(b, -2.3, YS1(b) - .5), P(a, -2.3, YS1(a) - .5), P(a, -2.3, YS1(a) + .06), P(b, -2.3, YS1(b) + .06), cc)
    G.quad(P(.15, -2.3, YA - .4), P(.15, -3.95, YA - .4), P(.15, -3.95, YS1(.15) + .06), P(.15, -2.3, YS1(.15) + .06), cc)
def stair2(h):
    """그 위 계단(어림): 잿빛 네모 블록 디딤과 화강석 앞코, 양옆 막돌 턱, 회양목, 초록 울타리. 맨 위에 네모 돌화분과 큰 나무"""
    G, D = h.W.G, h.W.D; rg = np.random.default_rng(8); rb = M("#a39a8c", "rubble")
    for a0, a1, y0, y1, n in FL2: stairs_(h, a0, a1, 1.55, y0, y1, n, M("#a9abaa", "bpave"), M("#9d9a92", "stone"), M("#c6c3b9", "stone"))
    for s in (-1, 1):
        for a, b, *_ in FL2: L = [Q(a - .1, s * 1.55), Q(b + .05, s * 1.55)]; J = rg.uniform(-.09, .1, 60); h.wall(L, lambda q, a=a, J=J: PRF(a - .1 + q) + .28 + J[int(q / .62) % 60], rb, y0=lambda q, a=a: PRF(a - .1 + q) - .8, th=.46, side=tw(L, Q(a + 1, s * 9)), step=.6)
        for a, b in (((22.7, 40.6), (44.9, 49.4)) if s < 0 else ((22.7, 49.4),)): L = [Q(a, s * 2.85), Q(b, s * 2.85)]; pipefence(h, L, lambda p: h.gy(*p)); hedge(h, [Q(a + .4, s * 2.45), Q(b - .4, s * 2.45)], .62, .75, .42, "shrub")
    for w, o in ((-3.0, -1), (2.8, 1)): L = [Q(AB + .1, w), Q(22.6, w)]; pipefence(h, L, lambda p: YB + .02); hedge(h, [Q(AB + .3, w + o * .5), Q(22.3, w + o * .5)], .8, .9, .5, "shrub")
    x, z = Q(51.6, -2.7); g = h.gy(x, z); G.cbox((x, g + .1, z), (2.4, .9, 1.0), M("#b3b1aa", "panel"), -TH); a_, b_ = Q(50.4, -2.7), Q(52.8, -2.7); h.W.fences.append([*(round(v, 2) for v in (*a_, *b_)), round(g - .4, 2), round(g + 1.4, 2)]); [bush_mark(h.W.D, *(lambda p: (p[0], g + .62, p[1]))(Q(51.6 + u, -2.7 + v)), .42, "shrub", 1.0) for u in (-.85, -.3, .3, .85) for v in (-.2, .2)]; h.tree(*Q(49.6, -4.4), 9.5, "zelkova")
    # 계단 위 등 둘과 북쪽 비탈의 흰 두 줄 난간(밤 둥근사진)
    ledlamp(h, *Q(21.6, 2.35), -AN, 5.0); ledlamp(h, *Q(16.6, -4.9), AN, 5.2); wt = PL("#e8e9e6"); L = LineString([Q(16.4, -7.4), Q(17.6, -4.3)]); n = 2; K = [np.array(L.interpolate(L.length * k / n).coords[0]) for k in range(n + 1)]
    for p in K: D.beam(V(p[0], h.gy(*p) - .1, p[1]), V(p[0], h.gy(*p) + 1.05, p[1]), .12, .12, wt)
    for p, q in zip(K, K[1:]): [D.beam(V(p[0], h.gy(*p) + e, p[1]), V(q[0], h.gy(*q) + e, q[1]), .07, .09, wt) for e in (.5, .92)]; fence_(h, p, q, min(h.gy(*p), h.gy(*q)) - .4, max(h.gy(*p), h.gy(*q)) + 1.1)

def absorb(h, m, dx=(0, 0, 0)):
    G = h.W.G; n = len(G.p); G.p += [np.asarray(p, float) + dx for p in m.p]; G.c += [list(c) if len(c) > 3 else M(list(c), "plain") for c in m.c]; G.i += [n + i for i in m.i]
def teal(f):
    """기와 빛깔을 청록으로 잠깐 바꿔 지붕을 지어요"""
    k = ("ROOF_K", "ROOF_K2", "ROOF_HI", "ROOF_END"); o = [getattr(GATE, v) for v in k]
    try: [setattr(GATE, v, hexcol(c)) for v, c in zip(k, ("#2f6e6c", "#285f5e", "#4b908c", "#3f807c"))]; f()
    finally: [setattr(GATE, v, c) for v, c in zip(k, o)]
def ironbay(D, p, fl, c):
    """난간 칸의 검은 쇠 꽃나무 판. p(가로 0~1, 높이)"""
    for (a, b), (e, f) in (((0, .18), (0, .84)), ((1, .18), (1, .84)), ((0, .2), (1, .2)), ((0, .82), (1, .82))): D.beam(p(a, b), p(e, f), .032, .032, c)
    X = lambda u: 1 - u if fl else u; br = lambda *V_, w=.017: [D.beam(p(X(a), b), p(X(e), f), w, w, c) for (a, b), (e, f) in zip(V_, V_[1:])]
    br((0, .32), (.16, .43), (.3, .4), (.46, .56), (.62, .54), (.8, .7), (1, .75), w=.03); br((.16, .43), (.22, .6), (.34, .69), (.4, .82)); br((.3, .4), (.42, .28), (.58, .32), (.7, .2)); br((.62, .54), (.74, .42), (.9, .45), (1, .37)); br((.46, .56), (.5, .72), (.62, .82)); br((.22, .6), (.1, .7), (0, .72)); br((.16, .43), (.08, .28), (.14, .2)); br((.8, .7), (.84, .82)); br((.74, .42), (.86, .25))
    for u, v in ((.22, .6), (.34, .7), (.5, .72), (.42, .28), (.74, .42), (.9, .46), (.8, .7), (.1, .7), (.62, .56), (.08, .28), (.86, .26), (.3, .42)): sphere(D, *p(X(u), v), .032, c, seg=5, rings=3)
def pavilion(h):
    """석정루: 팔각 화강석 기단, 네 다리, 콘크리트 마루와 쇠 꽃나무 난간, 굽은 계단, 네 기둥, 청록 팔각 지붕"""
    G, D, W = h.W.G, h.W.D, h.W; yb = YS + .35; yt, yu = YD1, YD1 - .3; gst, con, cn2 = M("#8d7f73", "panel"), M("#b9ae9b", "stucco"), M("#b1aea3", "stucco"); PV = lambda s, p, y: V(SP(s, p)[0], y, SP(s, p)[1])
    P, P2 = OCT(5.35), OCT(5.27); ye = yb - .08                                 # 윗모서리는 비스듬히 깎아요(발이 걸리지 않게)
    for a, b, c, d in zip(P, P[1:] + P[:1], P2[1:] + P2[:1], P2):
        if cr2(np.array(a) - S0, np.array(b) - S0) < 0: a, b, c, d = b, a, d, c
        G.quad(V(a[0], YS - .3, a[1]), V(b[0], YS - .3, b[1]), V(b[0], ye, b[1]), V(a[0], ye, a[1]), M("#c2c0b8", "stone")); G.quad(V(a[0], ye, a[1]), V(b[0], ye, b[1]), V(c[0], yb, c[1]), V(d[0], yb, d[1]), M("#c2c0b8", "stone")); G.tri(V(d[0], yb, d[1]), V(c[0], yb, c[1]), V(S0[0], yb, S0[1]), M("#c7c5bd", "slab"))
    # 다리 넷: 아래가 벌어진 네모 화강석, 밑 둘레 검은 네모돌
    for s0, p0 in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        q = lambda c, w: [PV(s0 * c + i * w, p0 * c + j * w, 0) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; lo, hi = q(2.12, .62), q(1.72, .43); lv_ = lambda P_, y: [v + [0, y, 0] for v in P_]; A, B = lv_(lo, yb - .02), lv_(hi, yu + .02)
        cc = np.mean(A, 0)
        for i in range(4):
            j = (i + 1) % 4; n = np.cross(A[j] - A[i], B[i] - A[i]); f = (A[i], A[j], B[j], B[i]) if n @ ((A[i] + A[j]) / 2 - cc) > 0 else (A[j], A[i], B[i], B[j]); G.quad(*f, gst)
            for v in np.arange(.75, 3.2, .75): e = [a_ + (b_ - a_) * v / (yu - yb) for a_, b_ in ((A[i], B[i]), (A[j], B[j]))]; o_ = (e[0] + e[1]) / 2 - cc; o_[1] = 0; o_ = o_ / np.linalg.norm(o_) * .004; D.beam(e[0] + o_, e[1] + o_, .012, .02, PL("#6d6259"))
            for u in (.2, .5, .8): c_ = A[i] + (A[j] - A[i]) * u; o_ = (A[i] + A[j]) / 2 - cc; o_[1] = 0; o_ /= np.linalg.norm(o_); w = c_ + o_ * .3; G.cbox((w[0], yb + .2, w[2]), (.33, .4, .33), PL("#33343a"), math.pi / 4)
        c = SP(s0 * 1.75, p0 * 1.75); G.cbox((c[0], yu - .16, c[1]), (1.5, .32, 1.5), con, math.pi / 4)
        fq = [SP(s0 * 2.12 + a * .95, p0 * 2.12 + b * .95) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [fence_(h, a, b, yb - .5, yu - .4) for a, b in zip(fq, fq[1:] + fq[:1])]
    # 마루: 계단 구멍을 뺀 팔각 판
    s1, s2, p1, p2 = -1.25, 1.5, 1.82, 2.98; hole = Polygon([SP(s1, p1), SP(s2, p1), SP(s2, p2), SP(s1, p2)]); dk = Polygon(OCT(4.57)).difference(hole); fl_ = M("#bcb9af", "stucco")
    for t in shapely.constrained_delaunay_triangles(dk).geoms:
        v = [np.array(c) for c in list(t.exterior.coords)[:3]]; v = v if cr2(v[1] - v[0], v[2] - v[0]) < 0 else v[::-1]; G.tri(*[V(c[0], yt, c[1]) for c in v], fl_); G.tri(*[V(c[0], yu, c[1]) for c in v[::-1]], con)
    sm = PL("#8f8c83")
    for k in range(8):
        a_, b_ = np.array(OCT(3.0)[k]), np.array(OCT(3.0)[(k + 1) % 8]); e_ = np.array(OCT(4.4)[k]); m_ = (np.array(OCT(4.4)[k]) + np.array(OCT(4.4)[(k + 1) % 8])) / 2; i_ = (a_ + b_) / 2
        for p, q in ((a_, b_), (a_, e_), (i_, m_), (a_, S0)):
            ln = LineString([p, q]).difference(hole.buffer(.05)); [D.beam(V(g.coords[0][0], yt + .001, g.coords[0][1]), V(g.coords[-1][0], yt + .001, g.coords[-1][1]), .014, .006, sm) for g in getattr(ln, "geoms", [ln]) if not g.is_empty]
    for R in [dk.exterior, *dk.interiors]:
        C = [np.array(c) for c in R.coords]
        for a, b in zip(C, C[1:]): m = (a + b) / 2; n = np.array([b[1] - a[1], a[0] - b[0]]); n /= np.hypot(*n); a, b = (a, b) if dk.contains(Point(m - n * .02)) else (b, a); G.quad(V(b[0], yu, b[1]), V(a[0], yu, a[1]), V(a[0], yt, a[1]), V(b[0], yt, b[1]), cn2) if np.cross(V(a[0], yu, a[1]) - V(b[0], yu, b[1]), V(0, 1, 0)) @ V(n[0], 0, n[1]) > 0 or True else None
    O, I = OCT(4.62), OCT(3.9)
    for k in range(8):                                                          # 판 밑테와 한 단 들어간 보
        a, b, c, d = O[k], O[(k + 1) % 8], I[(k + 1) % 8], I[k]; D.beam(V(a[0], yt - .1, a[1]), V(b[0], yt - .1, b[1]), .08, .2, cn2); D.beam(V(d[0], yu - .1, d[1]), V(c[0], yu - .1, c[1]), .3, .2, con) if k != 0 else None
    # 난간: 모서리 기둥, 굵은 윗가로대, 칸마다 검은 쇠 꽃나무 판
    ir = PL("#2c3431"); T = OCT(4.44)
    for k in range(8):
        a, b = np.array(T[k]), np.array(T[(k + 1) % 8]); q = lambda u, e: V(a[0] + (b[0] - a[0]) * u, yt + e, a[1] + (b[1] - a[1]) * u); yaw = -math.atan2(b[1] - a[1], b[0] - a[0]); D.beam(q(0, .1), q(1, .1), .2, .16, con); G.beam(q(-.01, .9), q(1.01, .9), .3, .16, cn2)
        for u in (0, 1 / 3, 2 / 3): c = q(u, 0); G.cbox((c[0], yt + .46, c[2]), (.24, .92, .24), cn2, yaw)
        for j in range(3): u0, u1 = j / 3 + .045, (j + 1) / 3 - .045; ironbay(D, lambda u, e, u0=u0, u1=u1, q=q: q(u0 + (u1 - u0) * u, e), (k + j) % 2, ir)
        fence_(h, a, b, yt - .3, yt + 1.0)
    ss = PL("#b9bdbf"); rl = [(s1, p1 - .06), (s2 + .06, p1 - .06), (s2 + .06, p2 + .06), (s1, p2 + .06)]
    for a, b in zip(rl, rl[1:]):
        n = max(1, round(math.dist(a, b) / .55)); q = lambda u, e: PV(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, yt + e); [D.beam(q(j / n, 0), q(j / n, .92), .035, .035, ss) for j in range(n + 1)]; [D.beam(q(0, e), q(1, e), w, w, ss) for e, w in ((.92, .05), (.5, .03))]; fence_(h, SP(*a), SP(*b), yt - .1, yt + .95)
    steps_(h, yb, ss)
    # 네 기둥과 단청 띠, 도리, 지붕
    wd = M("#5a211b", "plain")
    for b in range(0, 360, 90):
        x, z = S0[0] + 2.42 * math.sin(math.radians(b)), S0[1] - 2.42 * math.cos(math.radians(b)); cone_(G, x, z, yt, .3, .29, .07, M("#8d8a84", "stone"), n=14); cone_(G, x, z, yt + .05, .25, .24, 2.6, wd, n=16)
        for e, r_, hh, c in ((1.62, .256, .04, "#d8b23f"), (1.66, .258, .12, "#3d62a8"), (1.78, .258, .1, "#cf6a48"), (1.88, .258, .05, "#e8dcc0"), (1.93, .258, .36, "#2f8a5c"), (2.29, .258, .05, "#d8b23f"), (2.34, .259, .12, "#22262b"), (2.46, .258, .05, "#b13a2c")): cone_(D, x, z, yt + e, r_, r_, hh, PL(c), n=16)
        W.fences.append([round(x, 2), round(z, 2), .3, round(yt - .2, 2), round(yt + 3, 2)])
    m, md = Ms(), Ms(); CP = [np.array([S0[0] + 2.42 * math.cos(k * math.pi / 2), S0[1] + 2.42 * math.sin(k * math.pi / 2)]) for k in range(4)]; [dance(h, CP[k], CP[(k + 1) % 4], yt + 2.42, yt + 2.9) for k in range(4)]; GATE.dancheong_ring(m, md, S0[0], S0[1], 8, math.pi / 8, 2.72, yt + 3.1, yt + 3.5)
    A = [S0 + 2.42 * np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)]) for k in range(4)]; E = [S0 + 2.8 * np.array([math.cos(math.pi / 8 + k * math.pi / 4), math.sin(math.pi / 8 + k * math.pi / 4)]) for k in range(8)]; dg = hexcol("#2f6a56")
    for t in shapely.constrained_delaunay_triangles(Polygon(E)).geoms: v = [np.array(c) for c in list(t.exterior.coords)[:3]]; v = v if cr2(v[1] - v[0], v[2] - v[0]) > 0 else v[::-1]; m.tri(*[V(c[0], yt + 3.06, c[1]) for c in v], dg)
    teal(lambda: GATE.poly_roof(m, md, S0[0], S0[1], 8, math.pi / 8, yt + 3.98, 4.2, 2.9, lift=.4, curl=.8, seg=8, finial=.9)); absorb(h, m); D_ = h.W.D; n = len(D_.p); D_.p += [np.asarray(p, float) for p in md.p]; D_.c += [list(c) if len(c) > 3 else PL("#%02x%02x%02x" % tuple(int(max(0, min(1, v)) ** (1 / 2.2) * 255 + .5) for v in c[:3])) if False else (list(c) if len(c) > 3 else M(list(c), "plain")) for c in md.c]; D_.i += [n + i for i in md.i]
    for sg in (1, -1):                                                          # 현판 '石汀樓'(오른쪽부터 읽어요)
        o = np.array(SP(0, sg * 3.02)); n_ = np.array([R2, -R2]) * sg; f = Fr(o, np.array([-n_[1], n_[0]]) * 1., n_); f = f if cr2(f.t, f.n) != 0 else f; f.box(G, -1.03, 1.03, yt + 3.2, yt + 4.02, -.08, .02, PL("#4a645c"), skip=""); c = f.p(0, yt + 3.61, .04); W.signs.append(dict(at=[round(float(v), 3) for v in c], yaw=round(math.atan2(n_[0], n_[1]), 4), w=1.92, h=.72, t="樓汀石", img="plaque-seokjeongnu.webp", bg="#e9e5d8", fg="#1d1c1a", edge="#57705f", brush=True))
def dance(h, A, B, y0, y1, th=.15):
    """단청 들보: 초록 바탕, 양 끝에 겹겹 둥근 꽃과 띠, 가운데 판에 작은 국화 몇 송이(무늬는 새로 그린 것), 밑면은 옅은 살구빛"""
    G, D, W = h.W.G, h.W.D, h.W; L = float(np.hypot(*(B - A))); t = (B - A) / L; H = y1 - y0; ym = (y0 + y1) / 2; rg = np.random.default_rng(int(abs(A[0] * 7 + B[1] * 3)))
    G.beam(V(A[0], ym, A[1]), V(B[0], ym, B[1]), th * 2, H, PL("#1f4a35")); D.beam(V(A[0], y0 - .02, A[1]), V(B[0], y0 - .02, B[1]), th * 2 + .02, .05, PL("#cdb7a4"))
    for n in (np.array([-t[1], t[0]]), np.array([t[1], -t[0]])):
        f = LR(tuple((A + B) / 2), n); f = Fr(tuple((A + B) / 2 - f.t * L / 2 + n * th), f.t, n); bx = lambda a, b, u, v, d, c: f.box(D, a, b, u, v, .0, d, PL(c), skip="b")
        bx(.24, L - .24, y1 - .035, y1, .012, "#b13a2c"); bx(.24, L - .24, y0 + .03, y0 + .06, .012, "#b13a2c"); bx(.98, L - .98, y0 + .08, y1 - .06, .006, "#2d6a4c")
        for e in (0, 1):
            X = lambda a, b: (a, b) if not e else (L - b, L - a)
            for a, b, c in ((.24, .33, "#22262b"), (.33, .37, "#d8b23f"), (.37, .42, "#2f57a5"), (.42, .455, "#e8dcc0"), (.86, .9, "#b5483a"), (.9, .925, "#e8dcc0"), (.925, .96, "#4aa574")): bx(*X(a, b), y0 + .06, y1 - .035, .01, c)
            [W.disc(D, f, X(.285, .285)[0], y0 + .1 + .085 * k, .014, .016, PL("#e6e2d4"), 6) for k in range(4)]; c = X(.655, .655)[0]
            for r, k in ((.195, "#46a372"), (.17, "#17382b"), (.15, "#d98a86"), (.112, "#b5382e"), (.072, "#e0c04a"), (.036, "#b5382e")): W.disc(D, f, c, ym, .012 + (.2 - r) * .05, r, PL(k), 14)
        for k in range(5):
            u, v, c = 1.12 + (L - 2.24) * (k + .5) / 5 + rg.uniform(-.06, .06), ym + rg.uniform(-.07, .07), ("#e4c85a", "#ece6cf")[k % 2]; [W.disc(D, f, u + a, v + b, .009, .034, PL("#16402c"), 6) for a, b in ((-.1, -.05), (.1, -.06), (.02, -.11))]
            [W.disc(D, f, u + .05 * math.cos(q), v + .04 * math.sin(q), .013, .024, PL(c), 6) for q in np.arange(0, 6.2, .9)]; W.disc(D, f, u, v, .017, .02, PL("#b98a35"), 6)
def steps_(h, yb, ss):
    """누각의 굽은 계단: 콘크리트 열아홉 단, 매끈한 밑면과 옆판, 은빛 난간"""
    G, D = h.W.G, h.W.D; Q = LineString(SQ[1:-1]); n = 19; w = .5; con, st, sd = M("#aaa391", "stucco"), M("#c0bcb0", "stucco"), M("#a39b88", "stucco"); r = 3.7 / n
    def at(t):
        u = t * Q.length; c = np.array(Q.interpolate(u).coords[0]); a, b = (np.array(Q.interpolate(min(Q.length, max(0, u + e))).coords[0]) for e in (-.12, .12)); d = (b - a) / np.hypot(*(b - a)); return c, np.array([-d[1], d[0]])
    E = [[at((k + j / 2) / n) for j in range(3)] for k in range(n)]; pt = lambda e, s, y: V(e[0][0] + e[1][0] * s * w, y, e[0][1] + e[1][1] * s * w); sf = lambda t: yb + 3.7 * t - .26 + .0
    def quad(a, b, c, d, m, up): n_ = np.cross(b - a, d - a); G.quad(*((a, b, c, d) if n_ @ up > 0 else (b, a, d, c)), m)
    for k in range(n):
        y = yb + r * (k + 1); e0, e1, e2 = E[k]; f = at(max(0, (k - .5) / n))[0]; back = V(f[0] - e0[0][0], 0, f[1] - e0[0][1]) if k else V(at(0)[0][0] - at(.05)[0][0], 0, at(0)[0][1] - at(.05)[0][1]); quad(pt(e0, -1, y - r), pt(e0, 1, y - r), pt(e0, 1, y), pt(e0, -1, y), con, back)
        for i, (a, b) in enumerate(((e0, e1), (e1, e2))):
            ta, tb = (k + i / 2) / n, (k + (i + 1) / 2) / n; quad(pt(a, -1, y), pt(b, -1, y), pt(b, 1, y), pt(a, 1, y), st, V(0, 1, 0)); la, lb = max(yb - .02, sf(ta)), max(yb - .02, sf(tb)); quad(pt(a, -1, la), pt(b, -1, lb), pt(b, 1, lb), pt(a, 1, la), con, V(0, -1, 0))
            for s in (-1, 1): o = V(a[1][0] * s, 0, a[1][1] * s); quad(pt(a, s, la), pt(b, s, lb), pt(b, s, y), pt(a, s, y), sd, o)
    c0 = at(1)[0]; quad(pt(at(1), -1, yb + 3.4), pt(at(1), 1, yb + 3.4), pt(at(1), 1, yb + 3.7), pt(at(1), -1, yb + 3.7), con, V(*(lambda v: (v[0], 0, v[1]))(at(1)[0] - at(.95)[0])))
    for s in (-1, 1):
        R_ = [(at(k / n), yb + 3.7 * k / n + r) for k in range(n + 1)]
        for k, (e, y) in enumerate(R_):
            y = min(y, yb + 3.7); p = pt(e, s * .94, y); k % 2 == 0 and D.beam(p, p + [0, .9, 0], .032, .032, ss)
            if k < n: e2, y2 = R_[k + 1]; q = pt(e2, s * .94, min(y2, yb + 3.7)); [D.beam(p + [0, v, 0], q + [0, v, 0], t_, t_, ss) for v, t_ in ((.9, .045), (.46, .028))]
LB = lambda h, x, y, z: h.W.lamps.append([round(float(x), 2), round(float(y), 2), round(float(z), 2)])
def archfence(h, P, y, H=1.05, skip=()):
    """마당 둘레 울타리: 위가 활처럼 굽은 은빛 가로대, 두 겹 기둥, 가는 세로 살"""
    D = h.W.D; a_, b_ = PL("#a9adab"), PL("#7d746b")
    for a, b in zip(P, P[1:]):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); q = lambda u, e: V(a[0] + (b[0] - a[0]) * u, y + e, a[1] + (b[1] - a[1]) * u); cv = lambda u: H - .1 + .1 * math.sin(math.pi * min(1, max(0, u)))
        for u in (.03, .97): D.beam(q(u, 0), q(u, H), .055, .055, a_)
        U = np.linspace(.03, .97, 7); [D.beam(q(u, cv(u)), q(v, cv(v)), .055, .05, a_) for u, v in zip(U, U[1:])]; D.beam(q(.03, .14), q(.97, .14), .035, .035, b_); m = max(4, int(L / .15)); [D.beam(q(j / m, .14), q(j / m, cv(j / m)), .02, .02, b_) for j in range(1, m)]; fence_(h, a, b, y - 1, y + H)
def plaza(h):
    """석정루 마당 둘레: 굽은 가로대 울타리, 등받이 걸상, 어귀의 갈색 울타리"""
    C = OCT(10.72)
    for k in range(1, 8): a, b = np.array(C[k]), np.array(C[(k + 1) % 8]); n = 4 if k in (1, 7) else 5; archfence(h, [tuple(a + (b - a) * j / n) for j in range(n + 1)], YS + .02)
    for b in (112, 158, 202, 248, 292): d = np.array([math.sin(math.radians(b)), -math.cos(math.radians(b))]); p = S0 + d * (9.95 if (b - 22) % 45 else 9.95); bench(h, p[0], p[1], -d)
    for s, k in ((1, 0), (-1, 1)):                                              # 어귀 양쪽: 나무꼴 갈색 쇠울타리
        a, b = np.array(OCT(10.9)[k]), PA + PN * s * 2.55; L = [tuple(a), tuple(b), tuple(b + PD * 3.6)]; slat(h, L)
def slat(h, L, H=1.0):
    D = h.W.D; L = LineString(L); n = max(1, round(L.length / 1.5)); P = [np.array(L.interpolate(L.length * k / n).coords[0]) for k in range(n + 1)]; c, k_ = PL("#8a6a4e"), PL("#6e523c")
    for a, b in zip(P, P[1:]):
        ya, yb = h.gy(*a), h.gy(*b); q = lambda u, e: V(a[0] + (b[0] - a[0]) * u, ya + (yb - ya) * u + e, a[1] + (b[1] - a[1]) * u); [D.beam(q(u, -.05), q(u, H + .05), .09, .09, k_) for u in (.0, 1.)]; [D.beam(q(0, e), q(1, e), .06, .06, k_) for e in (.16, H - .04)]; [D.beam(q(j / 10, .16), q(j / 10, H - .04), .055, .03, c) for j in range(1, 10)]; fence_(h, a, b, min(ya, yb) - .5, max(ya, yb) + H)
def oldlamp(h, x, z, d, H=4.4):
    """검은 옛 등: 곧은 기둥, 위로 뻗은 등갓과 둥근 등 셋"""
    G, D = h.W.G, h.W.D; g = h.gy(x, z); c = PL("#212427"); d = np.array(d, float) / np.hypot(*d); cone_(G, x, z, g - .1, .12, .1, .5, c, n=9); cone_(G, x, z, g + .4, .06, .055, H - .4, c, n=8); q = lambda u, e: V(x + d[0] * u, g + e, z + d[1] * u); D.beam(q(0, H - .05), q(1.5, H + .05), .05, .05, c); D.beam(q(1.1, H + .02), q(1.65, H + .06), .22, .07, c); LB(h, *q(1.4, H - .08))
    for u, e in ((.28, H - 1.5), (-.28, H - 1.8), (.3, .95)): D.beam(q(0, e + .1), q(u, e + .1), .03, .03, c); sphere(D, *q(u, e), .13, PL("#3a3e41"), seg=9, rings=6)
    h.W.fences.append([round(x, 2), round(z, 2), .16, round(g - .4, 2), round(g + H, 2)])
def ledlamp(h, x, z, d, H=5.6):
    """은빛 등: 곧은 기둥과 짧은 팔, 납작한 등"""
    G, D = h.W.G, h.W.D; g = h.gy(x, z); c = PL("#b4babd"); d = np.array(d, float) / np.hypot(*d); cone_(G, x, z, g - .1, .1, .06, H, c, n=9); q = lambda u, e: V(x + d[0] * u, g + e, z + d[1] * u); D.beam(q(0, H - .15), q(1.0, H + .05), .05, .05, c); D.beam(q(.9, H + .04), q(1.5, H + .1), .24, .07, PL("#4d5356")); LB(h, *q(1.2, H - .05)); h.W.fences.append([round(x, 2), round(z, 2), .16, round(g - .4, 2), round(g + H, 2)])
def wayside(h):
    """석정루 길 양옆: 산울타리, 걸상 둘, 검은 옛 등 둘, 안내함"""
    D = h.W.D; q = lambda u, v: PA + PD * u + PN * v; rg = np.random.default_rng(12)
    for s in (1, -1): hedge(h, [tuple(q(4.2, s * 2.75)), tuple(q(31.5, s * 2.75))], .85, .8, .5, "shrub"); [bush_mark(D, *(lambda p: (p[0], h.gy(*p) + .3, p[1]))(q(u, s * (3.9 + rg.uniform(-.2, .7)))), rg.uniform(.55, .85), ("azalea", "shrub")[int(rg.random() < .4)], .95) for u in np.arange(5, 31, 1.5)]
    for u in (24.5, 26.6): p = q(u, -2.62); bench(h, p[0], p[1], PN)
    oldlamp(h, *q(15.5, -3.1), PN); oldlamp(h, *q(6.5, 3.1), -PN); oldlamp(h, *q(27.5, 3.2), -PN)
    p = q(30.6, 2.7); g = h.gy(*p); D.beam(V(p[0], g, p[1]), V(p[0], g + 1.3, p[1]), .06, .06, PL("#8b9195")); D.cbox((p[0], g + 1.5, p[1]), (.42, .46, .14), PL("#e8e4d8"), -math.atan2(PD[1], PD[0]) + math.pi / 2); h.W.fences.append([round(p[0], 2), round(p[1], 2), .14, round(g - .4, 2), round(g + 1.7, 2)])
def yardside(h):
    """갈림마당 둘레: 벚꽃길로 내려가는 잿빛 단, 견치석 옹벽, 흰 기둥, 안내판, 바윗돌, 오르는 길 옆 바윗돌 줄"""
    G, D, W = h.W.G, h.W.D, h.W; rg = np.random.default_rng(31); gr, gt = M("#8f948f", "stone"), M("#a7aba7", "stone"); L = float(np.hypot(*(SB - SA))); n = 8; r, t = .172, .31; ty = YY - .02
    for k in range(n):                                                          # 땅이 북쪽으로 높아져 아랫단부터 묻혀요
        a, b = SA + SN * t * k, SB + SN * t * k; c, d = b + SN * t, a + SN * t; y = ty - r * k; G.quad(V(d[0], y - r - 1.6 if k == n - 1 else y - r - .05, d[1]), V(c[0], y - r - 1.6 if k == n - 1 else y - r - .05, c[1]), V(c[0], y, c[1]), V(d[0], y, d[1]), gr) if cr2(c - d, SN) > 0 else G.quad(V(c[0], y - r - .05, c[1]), V(d[0], y - r - .05, d[1]), V(d[0], y, d[1]), V(c[0], y, c[1]), gr); q = [V(a[0], y, a[1]), V(b[0], y, b[1]), V(c[0], y, c[1]), V(d[0], y, d[1])]; G.quad(*(q if np.cross(q[1] - q[0], q[3] - q[0])[1] > 0 else q[::-1]), gt)
        for e, s in ((SB, 1), (SA, -1)): a, b = e + SN * t * k, e + SN * t * (k + 1); q = [V(a[0], y - 1.8, a[1]), V(b[0], y - 1.8, b[1]), V(b[0], y, b[1]), V(a[0], y, a[1])]; nn = np.cross(q[1] - q[0], q[3] - q[0]); G.quad(*(q if (nn[0] * SD[0] + nn[2] * SD[1]) * s > 0 else q[::-1]), gr)
    h.flights.append(Polygon([tuple(SA), tuple(SB), tuple(SB + SN * t * n), tuple(SA + SN * t * n)])); W3 = W3_; h.wall(W3, YY + .35, M("#8b8880", "rubble"), y0=43.0, th=.35, side=tw(W3, (268, 12)), capc="#b5b1a6", capw=.04, caph=.1, step=.9); [fence_(h, a, b, 43, YY + 1.0) for a, b in zip(W3, W3[1:])]; hedge(h, [(271.6, 12.3), (267.9, 16.4)], .6, .8, .42, "shrub")
    ln = LineString(RWL); h.wall(RWL, lambda q: float(np.interp(q, [0, ln.length], [46.62, 47.62])), M("#8e9488", "dia"), y0=lambda q: 45.0, th=.36, side=tw(RWL, (277.2, 4)), capc="#b9b5a9", capw=.04, caph=.08, step=.5); hedge(h, [(276.7, 5.9), (279.4, 2.2), (282.6, -1.7), (286.2, -5.2)], .8, .8, .5, "shrub")
    # 네모 화분 속 벚나무
    c = SA + SD * 2.6 + SN * 3.05; g = h.gy(*c) if h.Z.contains(Point(*c)) else 45.2; f = Fr(c, SD, SN); h.Z.buffer(-.7).contains(Point(*c)) and (f.box(G, -.75, .75, g - .4, g + .16, -.75, .75, M("#b9b7ae", "stone"), skip=""), [bush_mark(D, *(lambda p: (p[0], g + .42, p[1]))(f.uv(u, v)), .42, "shrub", 1.0) for u in (-.5, 0, .5) for v in (-.5, 0, .5)], h.tree(c[0], c[1], 7.0, "cherry"), W.fences.append([round(c[0], 2), round(c[1], 2), .95, round(g - .5, 2), round(g + 1.2, 2)]))
    # 흰 돌기둥(풍경이 달린 조각, 간단히)과 안내판, 바윗돌
    x, z = 276.7, 2.4; g = h.gy(x, z); cone_(G, x, z, g - .2, .34, .24, 6.2, M("#dcd6c4", "stucco"), n=18); cone_(D, x, z, g + 6.0, .42, .42, .09, PL("#26282a"), n=20); [D.beam(V(x + .38 * math.cos(a), g + 6.0, z + .38 * math.sin(a)), V(x + .38 * math.cos(a), g + 6.0 - l, z + .38 * math.sin(a)), .02, .02, PL("#c9cccd")) for a, l in zip(np.linspace(.3, 5.8, 9), (2.6, 1.9, 2.9, 1.6, 2.4, 3.0, 1.8, 2.7, 2.1))]; W.fences.append([x, z, .5, round(g - .4, 2), round(g + 4, 2)])
    x, z = 275.9, -.35; g = h.gy(x, z); f = Fr((x, z), np.array([-.8, -.6]), np.array([-.6, .8])); f.box(G, -.36, .36, g - .1, g + 1.75, -.05, .05, PL("#a9b0ae"), skip=""); f.box(D, -.31, .31, g + .15, g + 1.45, .05, .056, PL("#e9e4d6"), skip="b"); W.fences.append([x, z, .4, round(g - .4, 2), round(g + 2, 2)])
    [rockw(G, p, w, d, h, rg) for p, w, d in (((277.4, .6), .85, .5), ((277.9, -1.4), .6, .4), ((278.0, 3.6), .5, .4))]; hedge(h, [(275.95, 5.6), (276.0, 1.6), (276.9, -1.0)], .7, .75, .42, "shrub")
    ledlamp(h, 277.2, -2.6, (-.9, .4)); mc = LineString(MC); E, WQ = (mc.parallel_offset(3.05, s, join_style=1) for s in ("right", "left")); E, WQ = (E, WQ) if E.centroid.x > WQ.centroid.x else (WQ, E)
    for sd in (1, -1):                                                         # 벽돌길 양옆의 화강석 턱(사진: 길보다 한 뼘 높아요)
        q_ = BK.side(sd * 2.3); K = [q_.interpolate(u) for u in np.arange(0, q_.length, .5)]; K = [(p.x, p.y) for p in K if h.Z.buffer(-.3).contains(p) and p.distance(Point(285.5, -24.7)) > 3.5 and p.y > -23 and not Polygon(YARD).buffer(.4).contains(p)]; LK = LineString(K); LK.length > 3 and h.wall(K, lambda v, LK=LK: h.gy(*LK.interpolate(v).coords[0]) + .2, M("#b4b1a8", "stone"), y0=lambda v, LK=LK: h.gy(*LK.interpolate(v).coords[0]) - .5, th=.17, side=tw(LK, mc.centroid.coords[0]) * -1, step=1.2)
    hedge(h, [tuple(E.interpolate(u).coords[0]) for u in np.arange(3.4, 12.6, 1.0)], .8, .7, .46, "shrub"); [bush_mark(D, p[0] + 1.25, h.gy(p[0] + 1.25, p[1] - .5) + .15, p[1] - .5, .95, "juniper", .9) for u in (5.6, 8.8, 12.0) for p in (E.interpolate(u).coords[0],)]
    for u in np.arange(13.2, E.length - 3.2, .95): p = np.array(E.interpolate(u).coords[0]); rockw(G, tuple(p + rg.uniform(-.12, .2, 2)), rg.uniform(.45, .8), rg.uniform(.3, .5), h, rg); bush_mark(D, p[0] + 1.0, h.gy(p[0] + 1.0, p[1] - .4) + .1, p[1] - .4, rg.uniform(.4, .6), "grass", 1.1)
    hedge(h, [tuple(WQ.interpolate(u).coords[0]) for u in np.arange(4.2, WQ.length - 3.4, 1.0)], .95, .9, .5, "shrub"); [rockw(G, tuple(np.array(WQ.interpolate(u).coords[0]) + rg.uniform(-.1, .1, 2)), .45, .32, h, rg) for u in np.arange(12, WQ.length - 4, 2.3)]
    ledlamp(h, *Q(49.4, 3.4), -AN); hedge(h, [(260.1, 12.6), (259.95, 9.0), (260.3, 4.0), (261.5, -1.0), (263.3, -4.4)], .85, .8, .5, "shrub"); 
def yeonoh(h):
    """연오정(然吾亭): 화강석 기단 두 단, 붉은 기둥 여섯, 단청, 검은 기와 육각 지붕, 흰 현판, 앞마당의 검은 빗돌"""
    G, D, W = h.W.G, h.W.D, h.W; x, z = YC; y = YG; f_ = math.atan2(FO[1], FO[0]); rot = f_ + math.pi / 6; st, s2 = M("#b9b5ab", "stone"), M("#c9c6bc", "slab"); six = lambda r: [np.array([x + r * math.cos(rot + k * math.pi / 3), z + r * math.sin(rot + k * math.pi / 3)]) for k in range(6)]
    for r, a, b in ((3.75, -.7, .5), (3.35, .5, .68)):
        P = six(r)
        for k in range(6):
            p, q = P[k], P[(k + 1) % 6]; Q = [V(p[0], y + a, p[1]), V(q[0], y + a, q[1]), V(q[0], y + b, q[1]), V(p[0], y + b, p[1])]; nn = np.cross(Q[1] - Q[0], Q[3] - Q[0]); o = (p + q) / 2 - YC; G.quad(*(Q if nn[0] * o[0] + nn[2] * o[1] > 0 else Q[::-1]), st); T = [V(x, y + b, z), V(p[0], y + b, p[1]), V(q[0], y + b, q[1])]; G.tri(*(T if np.cross(T[1] - T[0], T[2] - T[0])[1] > 0 else T[::-1]), s2)
    f = Fr(YC + FO * 3.25, FT, FO); ga = h.gy(*(YC + FO * 4.8)); m = 4; [f.box(G, -2.1, 2.1, ga - .5, ga + (y + .5 - ga) * (1 - k / m), .3 * k - .02, .3 * (k + 1), st, skip="") for k in range(m)]; [f.box(G, s * 2.27 - .17, s * 2.27 + .17, ga - .5, y + .56, -.02, 1.24, st, skip="") for s in (-1, 1)]; h.flights.append(Polygon([f.uv(-2.4, -.1), f.uv(2.4, -.1), f.uv(2.4, 1.2), f.uv(-2.4, 1.2)]))
    yf = y + .68; ms, md = Ms(), Ms(); wd = M("#74261f", "plain")
    for p in six(2.62): cone_(G, p[0], p[1], yf, .24, .21, .16, st, n=12); cone_(G, p[0], p[1], yf + .15, .155, .145, 2.5, wd, n=16); cone_(D, p[0], p[1], yf + 2.2, .162, .162, .4, PL("#2f7a63"), n=16); [cone_(D, p[0], p[1], yf + e, .17, .17, .05, PL("#d9c38a"), n=16) for e in (2.18, 2.58)]; W.fences.append([round(float(p[0]), 2), round(float(p[1]), 2), .22, round(yf - .3, 2), round(yf + 2.6, 2)])
    GATE.dancheong_ring(ms, md, x, z, 6, rot, 2.62, yf + 2.62, yf + 2.95); GATE.poly_roof(ms, md, x, z, 6, rot, yf + 3.27, 3.95, 2.15, lift=.5, seg=12); absorb(h, ms); n = len(D.p); D.p += [np.asarray(p, float) for p in md.p]; D.c += [list(c) if len(c) > 3 else M(list(c), "plain") for c in md.c]; D.i += [n + i for i in md.i]
    q = YC + FO * 2.84; W.signs.append(dict(at=[round(float(q[0]), 3), round(yf + 2.86, 3), round(float(q[1]), 3)], yaw=round(math.atan2(FO[0], FO[1]), 4), w=1.75, h=.62, t="亭吾然", img="plaque-yeonojeong.webp", bg="#efece2", fg="#1c1b1a", edge="#57705f", brush=True))
    # 검은 빗돌: 오르는 길 쪽(보는 사람의 오른쪽)
    s = 1 if (FT @ np.array([1., 0])) > 0 else -1; c = YC + FO * 7.4 + FT * s * 2.9; g = h.gy(*c); f = Fr(c, FT, FO); f.box(G, -1.1, 1.1, g - .4, g + .22, -.6, .6, st, skip=""); bk, bt = M("#3c4146", "stone"), M("#4b5157", "stone"); P = [(-.68, .22, .38), (.68, .22, .38), (.68, 1.0, -.12), (-.68, 1.0, -.12)]; b = [f.p(u, g + v, w) for u, v, w in P]; k_ = [f.p(u, g + v, w) for u, v, w in ((-.68, .22, -.28), (.68, .22, -.28), (.68, 1.0, -.24), (-.68, 1.0, -.24))]
    quad = lambda a, b_, c_, d_, col, o: G.quad(*((a, b_, c_, d_) if np.cross(b_ - a, d_ - a) @ o > 0 else (b_, a, d_, c_)), col); fo, ft = V(FO[0], 0, FO[1]), V(FT[0], 0, FT[1]); quad(*b, bt, fo + [0, .5, 0]); quad(*k_, bk, -fo); quad(b[3], b[2], k_[2], k_[3], bk, V(0, 1, 0)); quad(b[1], k_[1], k_[2], b[2], bk, ft); quad(b[0], k_[0], k_[3], b[3], bk, -ft); W.fences.append([*(round(float(v), 2) for v in (*f.uv(-1.1, 0), *f.uv(1.1, 0))), round(g - .4, 2), round(g + 1.2, 2)])
    rg = np.random.default_rng(4); [hedge(h, [tuple(YC + FO * a + FT * e * 2.75) for a in (4.6, 7.0 if e * s > 0 else 6.2)], .7, .75, .4, "shrub") for e in (-1, 1)]; [bush_mark(D, *(lambda p: (p[0], h.gy(*p) + .3, p[1]))(YC + 5.4 * np.array([math.cos(a), math.sin(a)])), rg.uniform(.6, .9), ("azalea", "shrub")[i % 2], .95) for i, a in enumerate(np.arange(f_ + 1.0, f_ + 5.4, .24))]
def woods(h, hill, lowp):
    """나무: 사진에서 본 큰 나무들과 그 사이를 메운 숲"""
    D = h.W.D; pv = unary_union([q[1] for q in h.P if q[0] not in ("lawn", "soil", "conc", "gutter")] + list(h.flights)).buffer(1.2); keep = unary_union([pv, Point(*YC).buffer(5.4), Point(*S0).buffer(12.0), LineString([PA, PB]).buffer(5.2), QB(-1, 23, -4.9, 3.8), QB(20, 52, -3.6, 3.6)]); R_ = h.Z.buffer(-.9).difference(keep); S = []
    for x, z, H, k in ((219.4, 58.2, 7.5, "cherry"), (214.6, 53.0, 7.0, "zelkova"), (221.6, 33.8, 7.0, "redmaple"), (230.0, 32.0, 7.5, "zelkova"), (236.0, 30.0, 8.0, "oldpine"), (240.0, 58.6, 6.5, "oldpine"), (233.0, 62.4, 6.5, "cherry"), (227.0, 62.6, 6.0, "redmaple"), (216.0, 41.0, 6.5, "cherry"), (248.6, 40.2, 7.5, "zelkova"), (253.0, 36.2, 7.5, "zelkova"), (257.4, 31.4, 7.5, "zelkova"), (240.4, 27.4, 7.5, "oldpine"), (245.4, 21.6, 7.5, "zelkova"), (250.6, 15.0, 7.5, "zelkova"), (261.6, 26.4, 7.5, "zelkova"), (265.6, 22.0, 7.0, "cherry"), (257.6, 4.6, 9.0, "oldpine"), (260.4, -4.6, 8.5, "zelkova"), (258.8, -12.0, 9.0, "zelkova"), (266.0, -18.6, 9.0, "oldpine"), (271.6, -10.2, 9.5, "ginkgo"), (273.4, -14.6, 9.0, "zelkova"), (279.6, 1.0, 7.5, "cherry"), (283.8, -6.4, 8.5, "zelkova"), (284.6, -12.6, 9.0, "zelkova"), (287.8, -15.8, 8.5, "cherry"), (276.6, -20.0, 9.0, "zelkova"),
        (234.0, -35.4, 9.0, "maple"), (238.6, -35.6, 9.5, "zelkova"), (243.6, -35.4, 9.0, "maple"), (247.6, -35.5, 9.0, "cherry"), (233.6, -24.2, 8.0, "maple"), (238.4, -23.8, 9.0, "zelkova"), (243.4, -23.4, 9.0, "zelkova"), (248.0, -23.4, 9.0, "maple"), (255.4, -32.2, 9.5, "zelkova"), (261.0, -32.0, 9.0, "maple"), (266.4, -31.4, 9.0, "zelkova"), (256.0, -22.2, 9.5, "zelkova"), (261.4, -21.6, 9.0, "zelkova"), (267.0, -20.8, 9.0, "maple"), (272.4, -20.6, 9.0, "zelkova")):
        if h.Z.contains(Point(x, z)): S.append((x, z)); h.tree(x, z, H, k)
    far = unary_union([Point(*q).buffer(3.6) for q in S]); h.wood(R_.difference(far), 4.6, ("zelkova", "cherry", "maple", "zelkova", "oldpine"), (7, 9.5), 41, .4); rg = np.random.default_rng(52); [bush_mark(D, x, h.gy(x, z) + .02, z, rg.uniform(.4, .8), ("shrub", "shrub", "azalea", "grass")[k % 4], .85) for k, (x, z) in enumerate(h.scatter(R_, 2.0, 53, .2))]
def spots(h):
    r = lambda p, y: [round(float(p[0]), 2), round(float(y), 2), round(float(p[1]), 2)]; a = SP(0, -3.55); b = PA + PD * 5.0; h.spots = {"p-sjr": r(a, YD1 + .06), "p-sjr-start": r(b, h.gy(*b) + .06)}
    [h.W.lines.append([round(float(a[0]), 2), round(float(a[1]), 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)]) for a, b in ((PA + PD * 6 + PN * .9, PA + PD * 27 + PN * .9),)]
