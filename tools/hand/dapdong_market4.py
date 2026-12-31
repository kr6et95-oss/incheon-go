"""구역 M4: 신포국제시장 아래 아케이드 서쪽(우현로45번길 x 817 → 728)과 남북 골목이 만나는 네거리, 신포로 쪽 서문. (2026-12-28)

건물 자리: 국토교통부 자료. 기둥과 가게 경계: 거리사진(2013년 11월) 다섯 곳에서 잰 화소를 건물 앞선에 맞춰 셈했어요.
잰 기둥 — 북 808.6 803.7 799.1 795.1 769.7 760.6 755.6 752.3 746.8 740.0 · 남 811.9 807.6 803.1 799.6 773.9 761.8 759.2 753.4 745.7 741.8 728.3. 나머지는 건물 경계와 간격으로 어림했어요.
가게는 지금 이름(소상공인시장진흥공단 상가정보 2026년 9월)만 적고, 자리를 확인하지 못한 칸은 간판을 비웠어요. 간판 빛깔은 2013년과 이름이 같은 가게만 그때 빛깔, 나머지는 흰 판에 검은 글씨.
어림한 것: 층 높이(층수 × 3.2 m), 서문 아치의 크기, 가게 안쪽. 거리사진과 나란히 견주어 보기 전까지는 '준비 중' 울타리를 두어요."""
from dapdong_market1 import T, TP, GP, FRY, VEG, SIDE, STEEL
import dapdong_market1 as M1, dapdong_market3 as M3
from dapdong_market2 import hood, fryer, fence, nst, blank as blank0, FRM
from cnkit import *
from market_kit import *
from paeru_china6 import wtext
from paeru_china9 import pane
from baedari_s1h import slab as slab_
NB = [(773, 466), (760, 466), (745, 465), (736, 466)]; SB = [(809, 480), (801, 478), (792, 484), (782, 480), (772, 482), (763, 480), (754, 484), (746, 483), (735.5, 482), (730, 485)]
COR = [(816.65, 463.15), (811.35, 463.4), (807.5, 466.65), (779.95, 468.45), (778.9, 468.25), (767.5, 469.15), (753.5, 470.2), (752.3, 470.35), (738.0, 471.15), (729.7, 471.8), (727.3, 478.25), (733.1, 478.15), (737.7, 477.95), (738.7, 478.4), (753.5, 477.55), (754.4, 477.5), (758.9, 477.3), (767.7, 477.05), (777.1, 476.65), (787.1, 476.5), (796.8, 475.75), (805.6, 475.5), (805.9, 475.0), (812.4, 474.7), (812.35, 480.5), (817.9, 480.5), (818.1, 477.2), (819.9, 474.5), (816.9, 474.7)]
_u = unary_union([GP(*q).buffer(.12, join_style=2) for q in NB + SB] + [Polygon(TP(COR)).buffer(.1, join_style=2)]).buffer(.35, join_style=2).buffer(-.3, join_style=2).difference(unary_union([Polygon(M1.ZONE).buffer(.001), Polygon(M3.ZONE).buffer(.001)])); _u = max(polys(_u), key=lambda p: p.area)
ZONE = [tuple(round(float(v), 2) for v in q) for q in list(Polygon(_u.exterior).simplify(.05).exterior.coords)[:-1]]
AX = lambda x: 475.4 - (x - 728) * .05843                                                                                                   # 골목 가운데 줄
HX = lambda x: float(np.interp(x, (721, 726, 731, 736, 741, 746, 751, 756, 761, 766, 771, 776, 781, 786, 791, 796, 801, 806, 811, 816, 821), (-20.04, -19.96, -19.83, -19.72, -19.62, -19.52, -19.42, -19.35, -19.28, -19.22, -19.16, -19.1, -19.06, -19.02, -18.97, -18.93, -18.9, -18.86, -18.82, -18.78, -18.74)))
CTL = [(*T(x, AX(x) + d), HX(x) - d * .014) for x in range(724, 820, 6) for d in (-4, 0, 4)] + [(*T(814.8 + d, z), y) for z, y in ((463, -18.5), (466, -18.62), (479, -18.92), (483, -19.0), (488, -19.03)) for d in (-2.5, 0, 2.5)]
_GY = [((721, 474), -20.04), ((726, 474), -19.97), ((726, 479), -19.99), ((721, 479), -20.23)]
GONE = [(TP([(722.4, 468.5), (730.3, 468.5), (731.0, 471.0), (765.0, 469.0), (765.0, 477.6), (739.0, 478.6), (729.6, 478.9), (728.0, 480.0), (722.4, 480.0)]), [(*T(*q), v) for q, v in _GY]), (TP([(731.0, 468.0), (732.0, 468.0), (732.0, 469.0), (731.0, 469.0)]), [(*T(*q), -12.9) for q, v in _GY])]      # 자리가 어긋난 옛 시장 간판문(초록 기둥)과 서쪽 벽의 옛 간판
PINK, PIPE = "#cf7f97", "#c98a9c"; WHB = "#f2f0ea"
# 가게 자리 (x0, x1)
O8842 = dict(g1=[(803.95, 807.2), (799.25, 803.5), (795.25, 798.9), (791.1, 794.9), (786.7, 790.8), (780.3, 786.2)], g2=[(808.0, 810.9)])
ON = dict(n3=[(775.0, 778.5), (772.5, 774.6), (768.1, 771.6)], n4=[(765.1, 767.3), (762.7, 764.8), (760.0, 762.4), (757.1, 759.7), (753.7, 756.5)], n5=[(747.7, 751.9), (742.2, 746.9), (738.4, 742.0)], n6=[(730.3, 734.5)])
OS = dict(s1=[(810.2, 812.1), (807.6, 810.0), (806.1, 807.3)], s2=[(804.4, 805.5), (801.2, 804.1), (796.9, 800.9)], s3=[(792.0, 796.5), (787.4, 791.7)], s4=[(782.5, 786.9), (777.4, 780.7)], s5=[(773.5, 776.3), (768.2, 772.6)], s6=[(763.9, 767.4), (759.4, 762.9)], s7=[(754.8, 757.9)], s8=[(749.7, 753.2), (744.4, 748.9), (739.9, 743.1)], s9=[(733.4, 737.4)], s10=[(728.6, 732.9)])
def sides(h):
    S = lambda *a, **k: Side(h, T, *a, **k)
    return dict(g1=S((779.95, 468.5), (807.5, 466.72)), g2=S((807.5, 466.72), (811.3, 463.42)), n3=S((767.75, 469.28), (778.9, 468.32)), n4=S((753.45, 470.18), (767.5, 469.12)), n5=S((738.0, 471.2), (752.3, 470.4)), n6=S((729.7, 471.82), (737.9, 471.22)),
                s1=S((812.4, 474.68), (805.9, 475.0)), s2=S((805.6, 475.48), (796.8, 475.7)), s3=S((796.8, 475.64), (787.1, 476.46)), s4=S((787.1, 476.48), (777.1, 476.6)), s5=S((777.1, 476.58), (767.8, 477.0)), s6=S((767.7, 477.08), (759.0, 477.3)), s7=S((758.9, 477.3), (754.4, 477.5)), s8=S((753.5, 477.5), (738.7, 478.36)), s9=S((737.65, 477.9), (733.1, 478.08)), s10=S((733.1, 478.08), (727.5, 478.2)), se=S((812.35, 486.3), (812.4, 474.7), "z"))
def build():
    h = Hand("m4", ZONE, CTL, seed=6161, join="dapdong_market2", smooth=.1)
    global L; L = Lane(h, T, (728., AX(728.)), (817., AX(817.)), 772., 727.5, 819.)
    X0, X1 = 727.0, 817.4; off = lambda x: .28 + (x - 817) * .008; XX = np.linspace(X0, X1, 12); st = lambda c, d: Polygon([L.C(x, off(x) + c) for x in XX] + [L.C(x, off(x) + d) for x in XX[::-1]])      # 물길 두 줄은 가운데에서 1.45 m(동쪽은 남으로, 서쪽은 북으로 조금 치우쳐요)
    h.add("sett", st(-1.45, 1.45), lift=.01, col="#ab9c87", mat="otile"); [h.add("gutter", st(*sorted((s * 1.45, s * 1.61))), lift=.0, col="#504b46", mat="stucco") for s in (1, -1)]; h.add("conc", h.Z, lift=.02, col="#9c907e", mat="stile"); h.bake()
    S = sides(h); houses(h, S); roof(h, S); north(h, S); south(h, S); wgate(h, S)
    [L.lines(a, b, *d) for a, b, d in ((733, 748, (-.4, .5)), (751, 768, (.2, -.6)), (771, 788, (-.3, .6)), (791, 808, (.4, -.5)))]
    a, b = np.array(L.C(728.6)), np.array(L.C(817.)); h.hall = [{"at": [round(float(v), 2) for v in (a + b) / 2], "dir": [round(float(v), 5) for v in (b - a) / np.linalg.norm(b - a)], "half": [round(float(np.linalg.norm(b - a)) / 2, 2), 6.6], "y": [-21.2, -13.4], "day": .5}]
    h.spots = {}; return h
def houses(h, S):
    # (건물 안쪽 점, 높이, 빛깔, 재질, 앞줄, 깊이, 가게 높이). 2층은 uppers 가 거리사진대로 칸마다 그려요
    B = [((773, 466), 6.6, "#8d8171", "stucco", ["n3"], 2.6, 2.4), ((760, 466), 6.6, "#b3a892", "stucco", ["n4"], 2.6, 2.4), ((745, 465), 6.6, "#7c4a3a", "brick", ["n5"], 2.6, 2.4), ((736, 466), 7.3, "#cfc7b2", "stucco", ["n6"], 2.4, 3.2),
         ((809, 480), 3.1, "#80614a", "brick", ["s1"], 2.6, 2.4), ((801, 478), 3.1, "#80614a", "brick", ["s2"], 2.6, 2.4), ((792, 484), 8.0, "#a89c86", "stucco", ["s3"], 2.8, 2.4), ((782, 480), 6.6, "#968d7e", "stucco", ["s4"], 2.6, 2.4), ((772, 482), 9.8, "#c9bfa8", "stucco", ["s5"], 2.8, 2.4), ((763, 480), 6.6, "#7d7264", "stucco", ["s6"], 2.6, 2.4), ((754, 484), 6.6, "#a39680", "stucco", ["s7"], 2.6, 2.4), ((746, 483), 6.6, "#6f4436", "brick", ["s8"], 2.8, 2.4), ((735.5, 482), 9.8, "#a9a08e", "stucco", ["s9"], 2.6, 2.4), ((730, 485), 12.8, "#c4bbaa", "stucco", ["s10"], 2.6, 2.4)]
    OP = {**ON, **OS}
    for q, hh, c, m, ks, dep, lf in B: s = S[ks[0]]; bldg(h, GP(*q) if q != (809, 480) else GP(*q).intersection(Polygon(TP([(800, 470), (820, 470), (820, 477.35), (800, 477.75)]))), [(S[k], dep, OP[k]) for k in ks], s.g(sum(s.span) / 2), hh, c, m, lift=lf, up=False)
    for q in ((809, 480), (801, 478)):                                       # 두 집은 단층이고 2층은 시장 쪽 앞벽뿐이에요(2013년 샛길 거리사진)
        p = GP(*q).intersection(Polygon(TP([(790, 470), (820, 470), (820, 475.25), (805.8, 475.6), (805.7, 476.05), (790, 476.4)]))); r = max(polys(p), key=lambda v: v.area); y = S["s1"].g(809)
        slab_(h, r, y + 2.9, y + 6.2, "#80614a", "brick")
    uppers(h, S)
def face2(h, s, x0, x1, col=None, mat="stucco", wins=(), y0=2.44, y1=6.1):
    """2층 앞면 한 칸(거리사진에서 본 벽 빛깔과 창). wins: (x0, x1, 아래, 위, 꼴) — dark: 어두운 창 · bars: 세로 쇠창살 · open: 기둥 사이로 깊이 들어간 어두운 창 · show: 커다란 진열창"""
    D, G = h.W.D, h.W.G; f = s.f; a, b = s.R(x0, x1); y = s.g((x0 + x1) / 2)
    if col: slab(G, f, a, b, y + y0, y + y1, .0, .05, M(col, mat), skip="b")
    for p, q, v0, v1, kind in wins:
        u0, u1 = s.R(p, q); w = u1 - u0; fr = {"dark": "#5d5143", "bars": "#6b5f4e", "open": "#8d816c", "show": "#c3bda9"}[kind]; gl = {"dark": "#262a2d", "bars": "#1f2325", "open": "#1b1e20", "show": "#6f7f84"}[kind]
        slab(D, f, u0, u1, y + v0, y + v1, .05, .06, gl, skip="b"); [slab(D, f, *e, .05, .1, fr, skip="b") for e in ((u0 - .05, u0, y + v0 - .05, y + v1 + .05), (u1, u1 + .05, y + v0 - .05, y + v1 + .05), (u0, u1, y + v1, y + v1 + .05))]; slab(D, f, u0 - .08, u1 + .08, y + v0 - .09, y + v0, .05, .15, fr, skip="b")
        n = {"dark": 1 if w < 1.05 else 2 if w < 2 else 3, "open": 1, "show": 3}.get(kind, 0); [slab(D, f, u0 + w * i / n - .02, u0 + w * i / n + .02, y + v0, y + v1, .06, .08, fr, skip="b") for i in range(1, n)]
        if kind == "dark" and v1 - v0 > 1.4: slab(D, f, u0, u1, y + v0 + (v1 - v0) * .62, y + v0 + (v1 - v0) * .62 + .035, .06, .08, fr, skip="b")
        if kind == "bars": [slab(D, f, v, v + .016, y + v0, y + v1, .1, .116, "#4a4f4c") for v in np.arange(u0 + .06, u1 - .04, .13)]; [slab(D, f, u0, u1, y + v, y + v + .02, .1, .12, "#4a4f4c", skip="b") for v in (v0 + .25, (v0 + v1) / 2, v1 - .25)]
def uppers(h, S):
    """2층: 2013년 11월 거리사진 열네 곳을 이어 보며 칸마다 적은 벽과 창"""
    D, G = h.W.D, h.W.G; w = lambda *q: tuple(q)
    # 남쪽(동 → 서)
    face2(h, S["s1"], 805.95, 812.4, wins=[w(810.2, 811.8, 3.65, 5.5, "dark"), w(807.4, 809.0, 3.65, 5.5, "dark")])
    face2(h, S["s2"], 796.8, 805.6, wins=[w(803.4, 804.9, 3.62, 5.6, "dark"), w(801.2, 802.7, 3.62, 5.6, "dark"), w(799.0, 800.4, 3.62, 5.6, "dark"), w(797.1, 798.2, 3.62, 5.6, "dark")])
    face2(h, S["s3"], 787.1, 796.8, wins=[w(793.4, 796.2, 3.6, 5.6, "bars"), w(789.7, 791.2, 3.7, 5.5, "dark"), w(787.5, 788.3, 3.8, 5.3, "dark")])
    face2(h, S["s4"], 777.1, 781.2, "#74473a", "brick", [w(779.7, 780.6, 3.75, 5.0, "dark"), w(778.0, 778.9, 3.75, 5.0, "dark")]); face2(h, S["s4"], 781.2, 787.1, wins=[w(783.6, 785.4, 3.7, 5.4, "dark")])
    face2(h, S["s5"], 773.1, 777.1, "#d5cdb9", "stucco", [w(775.4, 776.1, 3.65, 5.3, "dark"), w(774.3, 775.0, 3.65, 5.3, "dark")]); face2(h, S["s5"], 767.8, 773.1, wins=[w(769.9, 771.2, 3.85, 5.3, "dark")])
    face2(h, S["s6"], 763.4, 767.7, wins=[w(764.1, 767.2, 3.6, 5.5, "bars")]); face2(h, S["s6"], 759.0, 763.4, wins=[w(759.6, 762.8, 3.7, 5.4, "open")])
    face2(h, S["s7"], 754.4, 758.9, wins=[w(757.1, 758.2, 3.7, 5.2, "dark"), w(755.0, 756.1, 3.7, 5.2, "dark")])
    face2(h, S["s8"], 738.7, 753.5, wins=[w(751.2, 752.9, 4.0, 5.5, "dark"), w(748.0, 749.7, 4.0, 5.5, "dark"), w(744.4, 746.1, 4.0, 5.5, "dark"), w(740.6, 742.0, 4.0, 5.5, "dark")])
    s = S["s8"]; f = s.f
    for x in np.arange(739.0, 749.6, .115): u = s.u(x); y = s.g(x); slab(D, f, u - .045, u + .045, y + 3.62, y + 3.84, .05, .075, ("#5f382c", "#754a3a", "#683f32")[int(rnd(int(x * 31)) * 2.99)], skip="b")      # 벽돌을 세워 쌓은 띠
    face2(h, S["s9"], 733.1, 737.65, wins=[w(733.6, 737.2, 3.75, 5.5, "show")]); face2(h, S["s10"], 727.5, 733.1, wins=[w(728.6, 732.6, 3.8, 5.4, "show")])
    # 북쪽(동 → 서)
    face2(h, S["g1"], 780.05, 807.45, "#6b6255", "stucco", y1=5.6)
    face2(h, S["n3"], 772.3, 778.9, wins=[w(776.2, 778.0, 3.7, 5.3, "open"), w(772.9, 775.0, 3.7, 5.3, "open")]); face2(h, S["n3"], 767.8, 772.3, "#7d5140", "brick", [w(770.6, 771.7, 3.7, 5.2, "dark"), w(768.6, 769.7, 3.7, 5.2, "dark")])
    face2(h, S["n4"], 762.4, 767.5, "#744436", "brick", [w(766.1, 767.1, 3.65, 5.2, "dark"), w(764.5, 765.6, 3.65, 5.2, "dark"), w(762.8, 763.9, 3.65, 5.2, "dark")])
    face2(h, S["n4"], 756.9, 762.4, wins=[w(a, a + .95, 3.6, 5.7, "open") for a in (761.2, 759.85, 758.5, 757.15)]); face2(h, S["n4"], 753.5, 756.9, "#d3cab4", "stucco", [w(753.9, 756.4, 4.35, 5.4, "dark")])
    face2(h, S["n5"], 738.0, 752.3, wins=[w(749.9, 750.8, 4.25, 5.1, "dark")]); face2(h, S["n6"], 729.8, 734.5, wins=[w(730.0, 734.4, 3.75, 5.6, "show")])
    s = S["n6"]; f = s.f; y = s.g(732.4); a, b = s.R(729.8, 734.7); slab(G, f, a, b, y + 3.2, y + 3.68, .0, .32, M("#d8cfb6", "stucco"), skip="b")       # 셔터 위 크림빛 들보
WN = [(728, 3.5), (738, 3.55), (752, 3.65), (767.5, 3.8), (779, 4.05), (800, 4.0), (807.5, 4.0)]; WS = [(728, 2.8), (737.7, 3.1), (739, 3.6), (753.5, 3.6), (760, 3.75), (770, 3.95), (787, 4.5), (796, 4.4), (806, 4.2), (812.4, 4.2)]
wn, ws = (lambda x: float(np.interp(x, *zip(*WN)))), (lambda x: float(np.interp(x, *zip(*WS))))                                               # 가운데 줄 → 벽 거리
NCOL = (808.6, 802.3, 797.2, 792.2, 786.4, 781.9, 775.5, 767.5, 764.9, 760.0, 756.3, 747.8, 740.3, 734.6, 730.6); SCOL = (811.9, 807.8, 804.6, 801.9, 797.0, 792.2, 782.3, 776.6, 773.3, 768.0, 764.6, 759.9, 756.0, 745.9, 738.4, 733.1, 728.4)      # 거리사진 열네 장을 한꺼번에 풀어(tools-keep/m4ba.py) 건물 경계에 맞춘 자리
UP = lambda x: float(np.interp(x, (728, 732, 749, 766, 790, 805, 817), (.87, .87, .8, .68, .48, .3, 0.)))                                   # 바닥은 서쪽으로 1.3 m 낮아지는데 지붕은 거의 반듯해요: 기둥 꼭대기 4.45 m(동) → 5.3 m(서)
def roof(h, S):
    G, D = h.W.G, h.W.D
    def oe(x, s): return wn(x) - .55 if s < 0 else ws(x) - .55
    vault(h, L, 730.0, 816.7, [(x, wn(x) - 1.2) for x in NCOL], [(x, ws(x) - 1.2) for x in SCOL], 2.8, 1.7, oe, col=PINK, pipe=PIPE, so="#b7ab95", ends=(1, 0), lamps=(735, 743, 752, 761, 770, 779, 788, 797, 806), up_=UP, gapN=((807.4, 817.),), gapS=((812.2, 817.),), eave=.5)
    # 네거리: 북쪽은 남북 골목 지붕이 시작하는 곳까지, 남쪽은 남쪽 골목 들머리까지 널 천장
    so = M("#b7ab95", "rib"); yc = lambda q: (lambda x: L.fl(x) + 4.45 + UP(x))(float(np.clip((np.array(q) - np.array(L.C(772.))) @ L.tE + 772., 728, 819)))
    for P in ([L.C(807.4, .56 - wn(807.4)), T(807.5, 466.75), T(811.35, 463.5), T(816.9, 463.3), L.C(816.75, .56 - wn(816.7))], [L.C(812.2, ws(812.2) - .56), L.C(816.75, ws(816.7) - .56), T(817.0, 475.6), T(812.4, 475.6)]):
        for t in shapely.constrained_delaunay_triangles(Polygon(P)).geoms: q = [V(v[0], yc(v), v[1]) for v in list(t.exterior.coords)[:3]]; q = q if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0 else q[::-1]; G.tri(*q, so); G.tri(*[v + V(0, .5, 0) for v in q[::-1]], PL("#8f9698"))
    for A, B in ((T(811.5, 463.45), T(816.8, 463.25)), (T(816.95, 475.6), T(812.45, 475.6))): f = LR(A, B) if False else Fr(np.array(A), (np.array(B) - np.array(A)) / math.dist(A, B)); w = math.dist(A, B); y = yc(A); f.box(G, 0, w, y - .02, y + .55, -.06, .06, PL("#cdc8ba"), skip="")
def plain(h, f, a, b, y, z, name, tw=.6, bg=WHB, fg="#26282a", y0=2.45, y1=3.4, **k): sgnb(h, f, a, b, y + y0, y + y1, z, bg, ((name, fg, 0, 0, tw, .46),), edge=k.pop("edge", "#b9bab4"), **k)
FRU = ("#e8902a", "#d8301e", "#e6c22a", "#e6d9a0", "#c8402a", "#f0b050")
CLO = (("#2a2d3a", "#8a3a4a", "#c8c0b2", "#4a5a6a", "#d9b0a8"), ("#3a4a5a", "#c8a08a", "#6a3a4a", "#e6e0d4", "#2c3a34"), ("#1f2230", "#a8505a", "#d9cdb8", "#5a6a5a", "#7a6a8a"))
def wear(h, S, k, p, q, k0, n=2, wall="#cfc6b6"):
    """옷가게: 앞이 트인 가게와 앞에 내놓은 옷걸이 줄(업종: 의류 소매)"""
    D = h.W.D; s = S[k]; f = s.f; y = s.g((p + q) / 2); a, b = s.R(p, q); C_ = CLO[k0 % 3]; room(h, f, a, b, y, 2.4, 0, 2.2, goods=C_, k0=k0, kind="clothes", wall=wall); w = (b - a - .3) / n
    for j in range(n):
        u0, u1 = a + .15 + w * j + .12, a + .15 + w * (j + 1) - .12; [slab(D, f, v - .015, v + .015, y, y + 1.38, .5, .53, "#8a8d90") for v in (u0, u1)]; [slab(D, f, v - .02, v + .02, y, y + .04, .25, .8, "#8a8d90", skip="") for v in (u0, u1)]; slab(D, f, u0, u1, y + 1.36, y + 1.39, .5, .53, "#8a8d90", skip="")
        for i, v in enumerate(np.arange(u0 + .08, u1 - .06, .095)): e = .08 * rnd(k0 * 7 + i + j * 31); slab(D, f, v - .022, v + .022, y + .45 + e, y + 1.33, .3, .73, C_[int(rnd(k0 + i * 3 + j) * 4.99)])
        fence(h, f, u0, u1, .25, .8, y)
    return f, y, a, b
def blank(h, f, a, b, y, wl, k=0, glass=True):
    """가게를 확인하지 못한 칸: 어둑한 안쪽이 비치는 유리문이나 셔터(문틀은 거리사진처럼 은빛과 밤빛이 섞여 있어요)"""
    if not glass: return blank0(h, f, a, b, y, wl, k, False)
    D = h.W.D; fr, sash = (("#a9aba6", "silver"), ("#4a3d32", "brown"), ("#8e8f8a", "silver"))[k % 3]; slab(D, f, a, b, y, y + 2.42, wl - .06, wl - .01, fr, skip="b"); n = max(2, round((b - a) / 1.05)); w = (b - a) / n
    for i in range(n):
        lo = .08 if i in (n // 2, n // 2 - 1) else .5; pane(h, f, a + w * i + .06, a + w * (i + 1) - .06, y + lo, y + 1.92, 1, ("#4f5a5a", "#48504f", "#566060")[(i + k) % 3], sash=sash, z=wl + .01, frame=fr, k=5 + 2 * (i % 4)); pane(h, f, a + w * i + .06, a + w * (i + 1) - .06, y + 1.99, y + 2.34, 1, "#5b6666", sash=sash, z=wl + .01, frame=fr, k=5)
        lo > .1 and slab(D, f, a + w * i + .02, a + w * (i + 1) - .02, y + .02, y + .46, wl - .01, wl + .03, ("#7f827c", "#5a4a3c", "#8a8172")[k % 3], skip="b")
def bare(h, f, a, b, y, z, bg="#cfc7b4", y0=2.45, y1=3.3): sgnb(h, f, a, b, y + y0, y + y1, z, bg, (), edge="#a9a290")                          # 지금 이름을 확인하지 못한 가게의 간판 상자: 글씨를 비워 둬요
def sinpo(h, f, a, b, y, z, l1, l2): sgnb(h, f, a, b, y + 2.45, y + 3.5, z, "#e9e2cc", (("SINPO MARKET", "#8a4a3a", -.06, .34, .7, .14), (l1, "#2a2a2c", -.02, .06, .8, .15), (l2, "#2a2a2c", -.08, -.18, .64, .15), ("새롭게 발돋움하는 관광특구 지역", "#5a5a5c", 0, -.39, .84, .09)))
def north(h, S):
    D, G = h.W.D, h.W.G; Z = .9; cnt = lambda f, a, b, y, z0, z1, hh, c, top: (slab(D, f, a, b, y, y + hh, z0, z1, c, top=top), fence(h, f, a, b, z0, z1, y))
    # 큰 건물(3층) 남쪽: 지금 가게 자리를 확인하지 못해 간판 글씨를 비워 두어요. 셔터는 거리사진의 줄무늬 셔터
    s = S["g1"]; f = s.f
    for k, ((a, b), kind) in enumerate(zip(O8842["g1"], ("stripe", "stripe", "glass", "glass", "glass", "wide"))):
        y = s.g((a + b) / 2); u, v = s.R(a, b)
        if kind == "stripe": m = (u + v) / 2; [shutter(h, f, *q, y, y + 2.1, .05, "#a8a498", KENN) for q in ((u, m - .03), (m + .03, v))]; slab(D, f, m - .03, m + .03, y, y + 2.4, .0, .08, "#8f9698", skip="b")
        elif kind == "wide": m = u + (v - u) * .55; blank(h, f, u, m - .05, y, 0, k); blank(h, f, m + .05, v, y, 0, k + 1, False)
        else: blank(h, f, u, v, y, 0, k)
        bare(h, f, u, v, y, Z, ("#d5cdb8", "#c9c0aa", "#d9d2c0", "#c4bba6", "#d2c9b4", "#cbc3b0")[k])
    s = S["g2"]; blank(h, s.f, *s.R(*O8842["g2"][0]), s.g(809.4), 0, 1, False)
    # 24번지 고기시장(붉은 간판)과 골목 어귀 위의 24-1 경남횟집(파란 간판과 모서리 판)
    s = S["n3"]; f = s.f; y = s.g(776.8); a, b = s.R(775.0, 778.5); room(h, f, a, b, y, 2.4, -.05, 2.2, goods=("#e6e2d8", "#c8302a", "#d9d4c6"), k0=1, kind="kitchen", wall="#e0d2cc"); sgnb(h, f, a, b, y + 2.45, y + 3.45, Z, "#b81f22", (("김박사고기시장", "#f6f0e6", 0, .0, .8, .5),), edge="#8a1a1c"); slab(D, f, a + .15, b - .9, y + .05, y + .8, .1, .95, "#c8302a", top="#d3dadc"); slab(D, f, a + .15, b - .9, y + .5, y + .8, .95, .96, "#e6e8e7", skip="b"); pane(h, f, a + .17, b - .92, y + .8, y + 1.25, 1, "#b9c8cc", sash="silver", z=.94, frame="#c3c7c8"); fence(h, f, a + .15, b - .9, .1, .98, y)
    [slab(D, f, a + .3 + .3 * i, a + .54 + .3 * i, y + .81, y + .87, .25 + .3 * j, .5 + .3 * j, ("#b8302a", "#c84a3a", "#d9857a")[(i + j) % 3]) for i in range(int((b - a - 1.4) / .3)) for j in range(2)]; vendor(h, f, s.u(776.4), -.3, y, shirt="#e6e4de", apron="#a8231f", style="short", cap="#e6e4de")
    c, e = s.u(778.62), s.L + .95; sgnb(h, f, c, e - .55, y + 2.45, y + 3.5, Z, "#2a3f7a", (("경남횟집", "#f4f6f8", -.03, -.04, .72, .42),), edge="#1c2c58"); p0, p1 = f.uv(e - .55, Z), f.uv(e, Z - .5); w = math.dist(p0, p1); g = Fr(np.array(p0), (np.array(p1) - np.array(p0)) / w); g.box(D, 0, w, y + 2.35, y + 3.75, -.08, .0, PL("#2f5fae"), skip=""); [wtext(D, g, w / 2, y + 3.56 - .32 * k, .004, .3, .28, t, "#f4f6f8" if t != "횟" else "#ffd9c8", .008) for k, t in enumerate("경남횟집")]
    # 26번지 더해장(건강식품)과 이름을 확인하지 못한 옆 칸
    y = s.g(773.5); a, b = s.R(772.5, 774.6); room(h, f, a, b, y, 2.4, -.1, 2.2, goods=("#8a2a22", "#d9b04a", "#6a3a24", "#e6dcc4", "#2f6a3a"), k0=4, wall="#d9cfbc"); [pane(h, f, a + (b - a) * i / 3 + .05, a + (b - a) * (i + 1) / 3 - .05, y + .08, y + 2.25, 1, "#a8b4b2", sash="silver", z=.0, frame="#b4b6b2") for i in (0, 2)]; plain(h, f, a, b, y, Z, "더해장신포", .8)
    y = s.g(769.8); a, b = s.R(768.1, 771.6); blank(h, f, a, b, y, 0, 2); bare(h, f, a, b, y, Z, "#d8cdb8")
    # 26-2 신포과일(벽돌 건물 동쪽 끝): 천 간판에 파란 글씨, 길 쪽으로 내놓은 과일 매대
    s = S["n4"]; f = s.f; y = s.g(766.2); a, b = s.R(765.1, 767.3); room(h, f, a, b, y, 2.4, 0, 2.2, goods=VEG, k0=6, wall="#a89a80"); cloth(h, f, a - .05, b + .1, y + 2.4, y + 3.45, Z, "#e8a860", (("신포과일", "#2c4a86", .0, .06, .8, .6),), low=("#d8882a", .16))
    n = int((b - a - .1) / .46)
    for i in range(n):
        for j in range(3): crate(D, f, a + .05 + .46 * i, a + .48 + .46 * i, 1.55 - .44 * j, 1.97 - .44 * j, y, .3 + .2 * j, ("#c9a06a", "#e6e2d6")[(i + j) % 2], FRU[(i * 2 + j * 3) % 6], .1)
    fence(h, f, a + .05, a + .05 + .46 * n, .6, 2.0, y); vendor(h, f, s.u(766.2), .1, y, shirt="#4a6a5a", apron="#2f5a8a", style="bun")
    # 이름을 확인하지 못한 두 칸, 28-2 인생역전, 30-2 띠용튀김
    for k, (p, q, g) in enumerate(((762.7, 764.8, False), (760.0, 762.4, True))): y = s.g((p + q) / 2); a, b = s.R(p, q); blank(h, f, a, b, y, 0, k, g); bare(h, f, a, b, y, Z, ("#ddd6c6", "#c3cfc9")[k])
    y = s.g(758.4); a, b = s.R(757.1, 759.7); blank(h, f, a, b, y, 0, 1); plain(h, f, a, b, y, Z, "인생역전", .6)
    y = s.g(755.1); a, b = s.R(753.7, 756.5); room(h, f, a, b, y, 2.4, 0, 2.2, goods=FRY, k0=11, kind="kitchen", wall="#d9ccb0"); fryer(h, f, a + .1, b - .1, .95, y, ("#b8641e", "#c98a3a"), 7); fence(h, f, a, b, .3, 1.1, y); plain(h, f, a, b, y, Z, "띠용튀김·강정", .82)
    # 벽돌 건물: 30-3 유노이아(네일숍), 32 대박의류(옷걸이를 길 쪽에 내놓은 옷가게)와 이름 모를 옆 칸
    s = S["n5"]; f = s.f; y = s.g(749.8); a, b = s.R(747.7, 751.9); blank(h, f, a, b, y, 0, 2); plain(h, f, a, b, y, Z, "유노이아", .42)
    f, y, a, b = wear(h, S, "n5", 742.2, 746.9, 13, 3); plain(h, f, a, b, y, Z, "대박의류", .5); y = s.g(740.2); a, b = s.R(738.4, 742.0); blank(h, f, a, b, y, 0, 0); bare(h, f, a, b, y, Z, "#c9bda8")
    # 신포천냥: 줄무늬 셔터 앞에 그릇과 살림살이를 쌓아 둔 매대
    s = S["n6"]; f = s.f; y = s.g(732.4); a, b = s.R(730.3, 734.5); shutter(h, f, a, b, y, y + 3.15, .05, "#b9b8b2", KENN); plain(h, f, a + .3, b - .3, y, .36, "신포천냥", .5, y0=3.22, y1=3.66); K_ = ("#c83a2a", "#2f8ac0", "#3a9a5a", "#e0b83a", "#d87aa0", "#e6e4dc"); a, b = a + .2, b - .5; [slab(D, f, a, b, y + v, y + v + .03, .3, 1.35, "#9a9c98", skip="") for v in (.45, 1.05)]; [slab(D, f, p, p + .04, y, y + 1.5, q, q + .04, "#8a8d8a") for p in (a, (a + b) / 2, b - .04) for q in (.3, 1.31)]
    for i in range(int((b - a - .2) / .4)):
        for j in range(2):
            u, z = a + .26 + .4 * i, .55 + .5 * j
            for t, y_ in enumerate((y, y + .48, y + 1.08)): [cone_(D, *f.uv(u, z), y_ + .07 * m, .12, .18, .1, PL(K_[(i * 2 + j + t * 3 + m) % 6]), n=10) for m in range(1 + (i + j * 2 + t) % 3)]
    fence(h, f, a, b, .3, 1.4, y); s = S["n6"]; y = s.g(736.2)
def south(h, S):
    D, G = h.W.D, h.W.G; Z = .9
    s = S["s1"]; f = s.f; [blank(h, f, *s.R(p, q), s.g((p + q) / 2), 0, k, g) for k, (p, q, g) in enumerate(((810.2, 812.1, True), (807.6, 810.0, True), (806.1, 807.3, False)))]; y = s.g(808.8); plain(h, f, *s.R(807.6, 810.0), y, Z, "웰빙세상", .7); bare(h, f, *s.R(810.2, 812.1), s.g(811.1), Z, "#c7b9a4")
    # 해주상회: 하늘빛 시장 간판에 노란 글씨, 앞에 내놓은 마른안주 매대, 흰 냉장고 (2013년과 같은 이름)
    s = S["s2"]; f = s.f; y = s.g(802.6); a, b = s.R(801.2, 804.1); room(h, f, a, b, y, 2.4, 0, 2.2, goods=("#d9b06a", "#c8a05a", "#e6dcc0", "#b8642a", "#8a5a34"), k0=21, wall="#cfc6b4"); sgnb(h, f, a, b, y + 2.45, y + 3.45, Z, "#3f86a8", (("해주상회", "#f2d63a", -.14, .02, .5, .46),), inpo="#3f86a8"); nst(h, f, a + .1, b - .1, 1.75, .85, y, ("#e0b040", "#d9a03a", "#e6c878", "#c88a3a", "#b8764a", "#efe0b0"), "#c9a878", "#8a8478", hh=.72, n=6, rows=2, row=False); fence(h, f, a + .1, b - .1, .85, 1.75, y); vendor(h, f, s.u(802.2), .35, y, shirt="#6a4a5a", apron="#2f7aa8", style="bun")
    y = s.g(804.95); a, b = s.R(804.4, 805.5); blank(h, f, a, b, y, 0, 0, False); slab(D, f, a + .1, b - .1, y, y + 1.9, .12, .82, "#e9e6d6"); slab(D, f, (a + b) / 2 - .008, (a + b) / 2 + .008, y + .05, y + 1.85, .82, .83, "#b9b5a4", skip="b"); fence(h, f, a + .1, b - .1, .1, .9, y)
    y = s.g(798.9); a, b = s.R(796.9, 800.9); m = a + (b - a) * .55; blank(h, f, a, m - .05, y, 0, 1); blank(h, f, m + .05, b, y, 0, 2, False); bare(h, f, a, b, y, Z, "#6a5a6a")
    s = S["s3"]; f = s.f
    for k, (p, q, c) in enumerate(((792.0, 796.5, "#8a4a48"), (787.4, 791.7, "#e6e0d2"))): y = s.g((p + q) / 2); u, v = s.R(p, q); m = u + (v - u) * .5; blank(h, f, u, m - .05, y, 0, k + 1); blank(h, f, m + .05, v, y, 0, k, k == 0); bare(h, f, u, v, y, Z, c)
    # 23번지: 참맛(반찬) · 신성상회 자리의 줄무늬 셔터
    s = S["s4"]; f = s.f; y = s.g(784.7); a, b = s.R(782.5, 786.9); room(h, f, a, b, y, 2.4, 0, 2.2, goods=SIDE, k0=32, kind="kitchen", wall="#d9ccb0"); slab(D, f, a + .1, b - .1, y, y + .7, .55, 1.55, "#8a8c8e", top="#d3d5d3"); [tray(D, f, a + .15 + .42 * i, a + .53 + .42 * i, .6 + .31 * j, .88 + .31 * j, y + .7, "#e9e9e6", SIDE[(i * 3 + j * 5) % len(SIDE)], .05, .04) for i in range(int((b - a - .25) / .42)) for j in range(3)]; fence(h, f, a + .1, b - .1, .55, 1.55, y); vendor(h, f, s.u(784.6), .1, y, shirt="#6a4a5a", apron="#b8482a", style="bun"); plain(h, f, a, b, y, Z, "참맛", .26)
    y = s.g(781.6); sinpo(h, f, *s.R(780.9, 782.3), y, Z + .05, "정과 꿈이 넘치는", "관광 재래시장"); y = s.g(779.0); a, b = s.R(777.4, 780.7); m = (a + b) / 2; [shutter(h, f, *q, y, y + 2.1, .05, "#a8a498", KENN) for q in ((a, m - .03), (m + .03, b))]; slab(D, f, m - .03, m + .03, y, y + 2.4, .0, .08, "#8f9698", skip="b"); bare(h, f, a, b, y, Z, "#4a5560")
    # 25번지 속옷 미경상회, 23-3 천씨네 숯불닭꼬치(베이지 돌로 두른 칸: 2013년 시장 지원센터 자리)
    s = S["s5"]; f = s.f; y = s.g(774.9); a, b = s.R(773.5, 776.3); room(h, f, a, b, y, 2.4, 0, 2.2, goods=("#f0e6e0", "#d9a8a8", "#e6d8c8", "#a88a9a", "#3a3a44"), k0=33, wall="#e0d6cc"); plain(h, f, a, b, y, Z, "속옷 미경상회", .78); table(D, f, a + .15, b - .15, .45, 1.45, y, y + .72, "#cfc8b8", skirt="#b8a898"); [slab(D, f, a + .2 + .3 * i, a + .46 + .3 * i, y + .72, y + .78 + .05 * ((i + j) % 3), .5 + .32 * j, .78 + .32 * j, ("#f2ece4", "#d9a8b0", "#c8b8a8", "#8a8a9a", "#e6d0c8")[(i * 2 + j) % 5]) for i in range(int((b - a - .4) / .3)) for j in range(3)]; fence(h, f, a + .15, b - .15, .45, 1.45, y)
    y = s.g(770.4); a, b = s.R(768.2, 772.6); st_ = M("#d3c5a8", "stucco"); [slab(G, f, *q, .0, .12, st_, skip="b") for q in ((a - .3, a + .35, y - .1, y + 3.55), (b - .3, b + .3, y - .1, y + 3.55), (a + .35, b - .3, y + 2.4, y + 3.55))]; [slab(D, f, *q, v, v + .015, .12, .125, "#b3a488", skip="b") for v in np.arange(y + .5, y + 3.5, .5) for q in (((a - .3, b + .3),) if v > y + 2.45 else ((a - .3, a + .35), (b - .3, b + .3)))]
    c = a + .35 + (b - a - .65) * .5; pane(h, f, c + .05, b - .32, y + .05, y + 2.35, 2, "#a8b8b0", sash="silver", z=.02, frame="#b9bab4"); a2, b2 = a + .35, c; room(h, f, a2, b2, y, 2.4, 0, 2.2, goods=FRY, k0=25, kind="kitchen", wall="#cbb89a"); sgnb(h, f, a + .2, b - .2, y + 2.55, y + 3.35, .3, WHB, (("천씨네숯불닭꼬치", "#26282a", 0, 0, .78, .5),), edge="#b9bab4"); slab(D, f, a2 + .1, b2 - .1, y, y + .85, .5, 1.1, "#a9adae", top="#5a5652"); hood(h, f, a2 + .15, b2 - .15, y, .3, 1.2, y + 1.95, y + 2.35, "#c6c8c6")
    [(D.beam(f.p(a2 + .3 + .22 * i, y + .9, .55), f.p(a2 + .3 + .22 * i, y + .9, 1.05), .012, .012, PL("#d9c08a")), [ball(D, f, a2 + .3 + .22 * i, y + .93, .64 + .11 * j, .05, ("#b8641e", "#8a4a1c")[(i + j) % 2]) for j in range(4)]) for i in range(int((b2 - a2 - .5) / .22))]; fence(h, f, a2 + .1, b2 - .1, .5, 1.1, y); vendor(h, f, (a2 + b2) / 2, .1, y, shirt="#2a2c30", apron="#8a2a22", style="short", cap="#2a2c30")
    # 27번지: 민국이네(옷)와 이름 모를 칸(진열창)
    s = S["s6"]; f = s.f; y = s.g(765.6); a, b = s.R(763.9, 767.4); blank(h, f, a, b, y, 0, 2); bare(h, f, a, b, y, Z, "#b9c6c8"); f, y, a, b = wear(h, S, "s6", 759.4, 762.9, 34, 2); plain(h, f, a, b, y, Z, "민국이네", .56)
    # 김포상회: 벽에 건 세로 나무 간판(2013년에도, 2026년 12월에도 그 자리), 연두빛 벽과 창살 창
    s = S["s7"]; f = s.f; y = s.g(756.6); a, b = s.R(754.8, 757.9); slab(G, f, s.R(754.4, 758.9)[0] + .02, s.R(754.4, 758.9)[1] - .02, y + 2.4, y + 3.5, .0, .05, M("#8f8a4a", "stucco"), skip="b"); K2 = ("#d9b06a", "#c8a05a", "#b8302a", "#e6dcc0", "#8a5a34", "#3a6a4a"); room(h, f, a, b, y, 2.4, 0, 2.2, goods=K2, k0=31, wall="#cfc6b4")
    u = s.u(758.4); slab(D, f, u - .19, u + .19, y + .75, y + 2.75, .05, .1, "#3a2a1c", skip="b"); slab(D, f, u - .15, u + .15, y + .79, y + 2.71, .1, .106, "#4a3626", skip="b"); [wtext(D, f, u, y + 2.44 - .46 * k, .11, .25, .36, t, "#efe9da", .008) for k, t in enumerate("김포상회")]
    n = int((b - a - .2) / .5); [crate(D, f, a + .1 + .5 * i, a + .56 + .5 * i, 1.5 - .46 * j, 1.92 - .46 * j, y, .3 + .2 * j, ("#c9a06a", "#a8282a", "#8a5a34")[(i + j) % 3], K2[(i * 2 + j) % 6], .08) for i in range(n) for j in range(3)]; fence(h, f, a + .1, a + .1 + .5 * n, .55, 1.95, y); vendor(h, f, s.u(756.4), .05, y, shirt="#5a5a4a", apron="#4a4a52", style="short"); sinpo(h, f, *s.R(754.7, 757.8), y, Z, "정과 인심이 함께하는 곳", "마음과 마음이 모이는 곳")
    # 29번지 벽돌 건물: 이름 모를 옷가게 자리(진열창), 크림빛 간판판의 영타운, 제이콥스 핏제리아(검은 간판)
    s = S["s8"]; f = s.f; y = s.g(751.4); a, b = s.R(749.7, 753.2); blank(h, f, a, b, y, 0, 0); bare(h, f, a, b, y, Z, "#c98a5a")
    y = s.g(746.6); a, b = s.R(744.4, 748.9); wear(h, S, "s8", 744.4, 748.9, 35, 2); slab(D, f, a - .05, b + .05, y + 2.42, y + 3.5, .05, .16, "#e6dcc0", skip="b"); wtext(D, f, (a + b) / 2, y + 2.96, .17, 1.9, .5, "영타운", "#6a4a3a", .012)
    y = s.g(741.5); a, b = s.R(739.9, 743.1); blank(h, f, a, b, y, 0, 1); sgnb(h, f, a, b, y + 2.45, y + 3.45, Z, "#1f1e1e", (("제이콥스 핏제리아", "#f0ece2", 0, 0, .82, .42),), edge="#3a3836")
    s = S["s9"]; f = s.f; y = s.g(735.4); a, b = s.R(733.4, 737.4); blank(h, f, a, b, y, 0, 0); bare(h, f, a, b, y, Z, "#e6e2d4"); [(slab(D, f, u - .02, u + .02, y + 3.3, y + 3.5, Z - .08, Z - .04, "#8f9698"), slab(D, f, u - .02, u + .02, y + 3.46, y + 3.5, Z - .04, Z + .2, "#8f9698", skip=""), ball(D, f, u, y + 3.62, Z + .18, .15, "#efece2")) for u in (a + .5, b - .6)]
    s = S["s10"]; f = s.f; y = s.g(730.7); a, b = s.R(728.6, 732.9); blank(h, f, a, b, y, 0, 1); sgnb(h, f, a, b, y + 2.45, y + 3.5, Z, "#b8222a", (("BHC 치킨", "#f6f0e2", 0, 0, .56, .5),), edge="#7a181c")
def wgate(h, S):
    """신포로 쪽 서문: 노란 아치에 '新 신포국제시장'(2019년 이후 공개 사진). 크기는 어림"""
    D, G = h.W.D, h.W.G; p, q = np.array(T(728.75, 472.0)), np.array(T(726.7, 478.0)); W = float(np.hypot(*(q - p))); f = Fr(p, (q - p) / W); y = h.gy(*f.uv(W / 2, .0)); yl, yd = PL("#e8b21e"), PL("#c8921a")
    for u in (.18, W - .18): f.box(G, u - .16, u + .16, y - .2, y + 4.2, -.2, .16, yl); q_ = f.uv(u, 0); h.W.fences.append([round(float(q_[0]), 2), round(float(q_[1]), 2), .24, round(y - .5, 2), round(y + 3, 2)])
    n = 18; A = [(W / 2 - (W / 2 - .02) * math.cos(t), y + 4.1 + 1.55 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; B_ = [(u, max(y + 4.1, v)) for u, v in [(W / 2 - (W / 2 - .5) * math.cos(t), y + 4.1 + .45 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]]
    for (a0, a1), (b0, b1), (c0, c1), (d0, d1) in zip(A, A[1:], B_, B_[1:]):
        f.quad(G, [(c0, c1, .14), (d0, d1, .14), (b0, b1, .14), (a0, a1, .14)], yl); f.quad(G, [(d0, d1, -.14), (c0, c1, -.14), (a0, a1, -.14), (b0, b1, -.14)], yl); f.quad(G, [(a0, a1, .14), (b0, b1, .14), (b0, b1, -.14), (a0, a1, -.14)], yd); f.quad(G, [(c0, c1, -.14), (d0, d1, -.14), (d0, d1, .14), (c0, c1, .14)], yd)
    for e, g in ((1, f), (-1, Fr(p + (q - p), (p - q) / W))): wtext(D, g, W / 2, y + 5.02, .145, W * .62, .56, "新 신포국제시장", "#2a2622", .02)
