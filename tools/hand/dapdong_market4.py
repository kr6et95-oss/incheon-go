"""구역 M4: 신포국제시장 아래 아케이드 서쪽(우현로45번길 x 817 → 728)과 남북 골목이 만나는 네거리, 신포로 쪽 서문. (2026-12-28)

건물 자리: 국토교통부 자료. 기둥과 가게 경계: 거리사진(2013년 11월) 다섯 곳에서 잰 화소를 건물 앞선에 맞춰 셈했어요.
잰 기둥 — 북 808.6 803.7 799.1 795.1 769.7 760.6 755.6 752.3 746.8 740.0 · 남 811.9 807.6 803.1 799.6 773.9 761.8 759.2 753.4 745.7 741.8 728.3. 나머지는 건물 경계와 간격으로 어림했어요.
가게는 지금 이름(소상공인시장진흥공단 상가정보 2026년 9월)만 적고, 자리를 확인하지 못한 칸은 간판을 비웠어요. 간판 빛깔은 2013년과 이름이 같은 가게만 그때 빛깔, 나머지는 흰 판에 검은 글씨.
어림한 것: 층 높이(층수 × 3.2 m), 서문 아치의 크기, 가게 안쪽. 거리사진과 나란히 견주어 보기 전까지는 '준비 중' 울타리를 두어요."""
from dapdong_market1 import T, TP, GP, FRY, VEG, SIDE, STEEL
import dapdong_market1 as M1, dapdong_market3 as M3
from dapdong_market2 import hood, fryer, fence, nst, blank, FRM
from cnkit import *
from market_kit import *
from paeru_china6 import wtext
from paeru_china9 import pane
NB = [(773, 466), (760, 466), (745, 465), (736, 466)]; SB = [(809, 480), (801, 478), (792, 484), (782, 480), (772, 482), (763, 480), (754, 484), (746, 483), (735.5, 482), (730, 485)]
COR = [(816.65, 463.15), (811.35, 463.4), (807.5, 466.65), (779.95, 468.45), (778.9, 468.25), (767.5, 469.15), (753.5, 470.2), (752.3, 470.35), (738.0, 471.15), (729.7, 471.8), (727.3, 478.25), (733.1, 478.15), (737.7, 477.95), (738.7, 478.4), (753.5, 477.55), (754.4, 477.5), (758.9, 477.3), (767.7, 477.05), (777.1, 476.65), (787.1, 476.5), (796.8, 475.75), (805.6, 475.5), (805.9, 475.0), (812.4, 474.7), (812.35, 480.5), (817.9, 480.5), (818.1, 477.2), (819.9, 474.5), (816.9, 474.7)]
_u = unary_union([GP(*q).buffer(.12, join_style=2) for q in NB + SB] + [Polygon(TP(COR)).buffer(.1, join_style=2)]).buffer(.35, join_style=2).buffer(-.3, join_style=2).difference(unary_union([Polygon(M1.ZONE).buffer(.001), Polygon(M3.ZONE).buffer(.001)])); _u = max(polys(_u), key=lambda p: p.area)
ZONE = [tuple(round(float(v), 2) for v in q) for q in list(Polygon(_u.exterior).simplify(.05).exterior.coords)[:-1]]
AX = lambda x: 475.4 - (x - 728) * .05843                                                                                                   # 골목 가운데 줄
HX = lambda x: float(np.interp(x, (721, 726, 731, 736, 741, 746, 751, 756, 761, 766, 771, 776, 781, 786, 791, 796, 801, 806, 811, 816, 821), (-20.04, -19.96, -19.83, -19.72, -19.62, -19.52, -19.42, -19.35, -19.28, -19.22, -19.16, -19.1, -19.06, -19.02, -18.97, -18.93, -18.9, -18.86, -18.82, -18.78, -18.74)))
CTL = [(*T(x, AX(x) + d), HX(x) - d * .014) for x in range(724, 820, 6) for d in (-4, 0, 4)] + [(*T(814.8 + d, z), y) for z, y in ((463, -18.5), (466, -18.62), (479, -18.92), (483, -19.0), (488, -19.03)) for d in (-2.5, 0, 2.5)]
_GY = [((721, 474), -20.04), ((726, 474), -19.97), ((726, 479), -19.99), ((721, 479), -20.23)]
GONE = [(TP([(722.4, 468.5), (729.2, 468.5), (729.9, 471.9), (727.5, 478.3), (726.0, 480.0), (722.4, 480.0)]), [(*T(*q), v) for q, v in _GY]), (TP([(731.0, 468.0), (732.0, 468.0), (732.0, 469.0), (731.0, 469.0)]), [(*T(*q), -12.9) for q, v in _GY])]      # 자리가 어긋난 옛 시장 간판문(초록 기둥)과 서쪽 벽의 옛 간판
PINK, PIPE = "#cf7f97", "#c98a9c"; WHB = "#f2f0ea"
# 가게 자리 (x0, x1)
O8842 = dict(g1=[(803.95, 807.2), (799.25, 803.5), (795.25, 798.9), (791.1, 794.9), (786.7, 790.8), (780.3, 786.2)], g2=[(808.0, 810.9)])
ON = dict(n3=[(773.1, 778.6), (770.0, 772.9)], n4=[(764.0, 767.2), (760.8, 763.8), (757.2, 760.4), (753.9, 756.9)], n5=[(749.4, 752.0), (747.0, 749.2), (743.4, 746.6), (740.2, 743.2), (738.2, 739.9)], n6=[(733.9, 737.5), (731.0, 733.7)])
ON["n3"].append((768.0, 769.8))
OS = dict(s1=[(810.2, 812.1), (807.8, 810.0), (806.1, 807.5)], s2=[(803.3, 805.4), (799.0, 802.9), (797.0, 798.7)], s3=[(792.9, 796.6), (787.3, 792.6)], s4=[(784.7, 786.9), (780.8, 784.4), (777.3, 780.5)], s5=[(774.1, 776.9), (771.2, 773.8), (768.0, 770.9)], s6=[(762.0, 767.4), (759.3, 761.6)], s7=[(754.7, 758.7)], s8=[(749.4, 753.2), (745.9, 749.2), (742.0, 745.5), (739.0, 741.6)], s9=[(733.4, 737.4)], s10=[(728.6, 732.9)])
def sides(h):
    S = lambda *a, **k: Side(h, T, *a, **k)
    return dict(g1=S((779.95, 468.5), (807.5, 466.72)), g2=S((807.5, 466.72), (811.3, 463.42)), n3=S((767.75, 469.28), (778.9, 468.32)), n4=S((753.45, 470.18), (767.5, 469.12)), n5=S((738.0, 471.2), (752.3, 470.4)), n6=S((729.7, 471.82), (737.9, 471.22)),
                s1=S((812.4, 474.68), (805.9, 475.0)), s2=S((805.6, 475.48), (796.8, 475.7)), s3=S((796.8, 475.64), (787.1, 476.46)), s4=S((787.1, 476.48), (777.1, 476.6)), s5=S((777.1, 476.58), (767.8, 477.0)), s6=S((767.7, 477.08), (759.0, 477.3)), s7=S((758.9, 477.3), (754.4, 477.5)), s8=S((753.5, 477.5), (738.7, 478.36)), s9=S((737.65, 477.9), (733.1, 478.08)), s10=S((733.1, 478.08), (727.5, 478.2)), se=S((812.35, 486.3), (812.4, 474.7), "z"))
def build():
    h = Hand("m4", ZONE, CTL, seed=6161, join="dapdong_market2", smooth=.1)
    global L; L = Lane(h, T, (728., AX(728.)), (817., AX(817.)), 772., 727.5, 819.)
    st = lambda a, b, c, d: Polygon([L.C(a, c), L.C(b, c), L.C(b, d), L.C(a, d)])
    X0, X1 = 727.0, 817.4; h.add("sett", st(X0, X1, -2.12, 2.12), lift=.01, col="#9d9386", mat="rtile"); [h.add("gutter", st(X0, X1, *sorted((s * 2.12, s * 2.3))), lift=.0, col="#4b4640", mat="stucco") for s in (1, -1)]; h.add("conc", h.Z, lift=.02, col="#8b857d", mat="stucco"); h.bake()
    S = sides(h); houses(h, S); roof(h, S); north(h, S); south(h, S); wgate(h, S)
    [L.lines(a, b, *d) for a, b, d in ((733, 748, (-.4, .5)), (751, 768, (.2, -.6)), (771, 788, (-.3, .6)), (791, 808, (.4, -.5)))]
    a, b = np.array(L.C(728.6)), np.array(L.C(817.)); h.hall = [{"at": [round(float(v), 2) for v in (a + b) / 2], "dir": [round(float(v), 5) for v in (b - a) / np.linalg.norm(b - a)], "half": [round(float(np.linalg.norm(b - a)) / 2, 2), 6.6], "y": [-21.2, -14.0], "day": .5}]
    h.spots = {}; return h
def houses(h, S):
    B = [((773, 466), 6.6, "#a89a86", "stucco", ["n3"], 2.6), ((760, 466), 6.6, "#8a5a48", "brick", ["n4"], 2.6), ((745, 465), 6.6, "#b5a894", "stucco", ["n5"], 2.6), ((736, 466), 7.3, "#c3beb2", "stucco", ["n6"], 2.4),
         ((809, 480), 3.9, "#a39a8c", "stucco", ["s1"], 2.6), ((801, 478), 3.9, "#b0a694", "stucco", ["s2"], 2.6), ((792, 484), 8.0, "#9a8f7c", "stucco", ["s3"], 2.8), ((782, 480), 6.6, "#a59a88", "stucco", ["s4"], 2.6), ((772, 482), 9.8, "#c9c0ae", "stucco", ["s5"], 2.8), ((763, 480), 6.6, "#8f5a46", "brick", ["s6"], 2.6), ((754, 484), 6.6, "#b8ab96", "stucco", ["s7"], 2.6), ((746, 483), 6.6, "#a8a090", "stucco", ["s8"], 2.8), ((735.5, 482), 9.8, "#b3aa9a", "stucco", ["s9"], 2.6), ((730, 485), 12.8, "#c4bbaa", "stucco", ["s10"], 2.6)]
    OP = {**ON, **OS}
    for q, hh, c, m, ks, dep in B: s = S[ks[0]]; bldg(h, GP(*q), [(S[k], dep, OP[k]) for k in ks], s.g(sum(s.span) / 2), hh, c, m, lift=min(2.4, hh - .4), up=hh > 5)
WN = [(728, 3.5), (738, 3.55), (752, 3.65), (767.5, 3.8), (779, 4.05), (800, 4.0), (807.5, 4.0)]; WS = [(728, 2.8), (737.7, 3.1), (739, 3.6), (753.5, 3.6), (760, 3.75), (770, 3.95), (787, 4.5), (796, 4.4), (806, 4.2), (812.4, 4.2)]
wn, ws = (lambda x: float(np.interp(x, *zip(*WN)))), (lambda x: float(np.interp(x, *zip(*WS))))                                               # 가운데 줄 → 벽 거리
NCOL = (808.6, 803.7, 799.1, 795.1, 790.95, 786.45, 780.2, 773.0, 769.9, 763.9, 760.6, 757.05, 752.6, 746.8, 740.0, 733.8, 730.2); SCOL = (811.9, 807.6, 803.1, 799.6, 796.8, 792.75, 787.1, 784.5, 780.65, 777.1, 773.95, 767.7, 761.8, 759.1, 753.6, 749.3, 745.7, 741.8, 738.2, 733.2, 728.6)
def roof(h, S):
    G, D = h.W.G, h.W.D
    def oe(x, s): return wn(x) - .55 if s < 0 else ws(x) - .55
    vault(h, L, 730.0, 816.7, [(x, wn(x) - 1.2) for x in NCOL], [(x, ws(x) - 1.2) for x in SCOL], 2.8, 1.7, oe, col=PINK, pipe=PIPE, so="#b7ab95", ends=(1, 0), lamps=(735, 743, 752, 761, 770, 779, 788, 797, 806), gapN=((807.4, 817.),), gapS=((812.2, 817.),), eave=.5)
    # 네거리: 북쪽은 남북 골목 지붕이 시작하는 곳까지, 남쪽은 남쪽 골목 들머리까지 널 천장
    so = M("#b7ab95", "vpanel"); yc = lambda q: L.fl(float(np.clip((np.array(q) - np.array(L.C(772.))) @ L.tE + 772., 728, 819))) + 4.45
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
def north(h, S):
    D, G = h.W.D, h.W.G; Z = .9
    # 큰 건물(3층) 남쪽: 지금 가게 자리를 확인하지 못해 간판을 비워 두어요. 셔터는 거리사진의 줄무늬 셔터
    s = S["g1"]; f = s.f
    for k, ((a, b), kind) in enumerate(zip(O8842["g1"], ("stripe", "stripe", "glass", "glass", "glass", "wide"))):
        y = s.g((a + b) / 2); u, v = s.R(a, b)
        if kind == "stripe": m = (u + v) / 2; [shutter(h, f, *q, y, y + 2.1, .05, "#a8a498", KENN) for q in ((u, m - .03), (m + .03, v))]; slab(D, f, m - .03, m + .03, y, y + 2.4, .0, .08, "#8f9698", skip="b")
        elif kind == "wide": m = u + (v - u) * .55; blank(h, f, u, m - .05, y, 0, k); blank(h, f, m + .05, v, y, 0, k + 1, False)
        else: blank(h, f, u, v, y, 0, k)
    s = S["g2"]; blank(h, s.f, *s.R(*O8842["g2"][0]), s.g(809.4), 0, 1, False)
    # 고기시장과 횟집: 붉은 간판, 건물 틈에 파란 세로 간판
    s = S["n3"]; f = s.f; y = s.g(775.8); a, b = s.R(773.1, 778.6); room(h, f, a, b, y, 2.4, -.05, 2.2, goods=("#e6e2d8", "#c8302a", "#d9d4c6"), k0=1, kind="kitchen", wall="#e0d2cc"); sgnb(h, f, a, b, y + 2.45, y + 3.45, Z, "#b81f22", (("김박사고기시장", "#f6f0e6", 0, .0, .66, .5),), edge="#8a1a1c"); slab(D, f, a + .2, b - 1.4, y + .05, y + .8, .1, .85, "#e6e8e7", top="#d3dadc"); pane(h, f, a + .22, b - 1.42, y + .8, y + 1.25, 1, "#b9c8cc", sash="silver", z=.84, frame="#c3c7c8"); fence(h, f, a + .2, b - 1.4, .1, .9, y)
    v = s.L + .55; [slab(D, f, v - .04, v + .04, y + w0, y + w0 + .06, .1, 1.1, "#8f9496", skip="") for w0 in (2.6, 4.1)]; slab(D, f, v - .09, v + .09, y + 2.5, y + 4.3, 1.1, 1.75, "#1f5aa8", skip=""); W_ = lambda e: type("R", (), {"p": lambda s_, x, y_, z: f.p(v + e * z, y + 3.4 - x, 1.425 - e * y_)})()
    [[wtext(D, type("R", (), {"p": lambda s_, x, y_, z, e=e, k=k: f.p(v + e * z, y + 4.05 - .43 * k + y_, 1.425 + e * x * -1)})(), 0, 0, .092, .42, .4, c, "#f4f6f8", .008) for k, c in enumerate("경남횟집")] for e in (1, -1)]
    y = s.g(771.4); a, b = s.R(770.0, 772.9); room(h, f, a, b, y, 2.4, -.1, 2.2, goods=("#8a2a22", "#d9b04a", "#6a3a24", "#e6dcc4", "#2f6a3a"), k0=4, wall="#d9cfbc"); [pane(h, f, a + (b - a) * i / 3 + .05, a + (b - a) * (i + 1) / 3 - .05, y + .08, y + 2.25, 1, "#a8b4b2", sash="silver", z=.0, frame="#b4b6b2") for i in (0, 2)]; plain(h, f, a, b, y, Z, "더해장신포", .7)
    blank(h, f, *s.R(768.0, 769.8), s.g(768.9), 0, 2)
    # 신포과일(8851 건물 동쪽): 천 간판에 파란 글씨, 과일 매대
    s = S["n4"]; f = s.f; y = s.g(765.6); a, b = s.R(764.0, 767.2); room(h, f, a, b, y, 2.4, 0, 2.2, goods=VEG, k0=6, wall="#a89a80"); cloth(h, f, a, b, y + 2.4, y + 3.35, Z, "#f1ead2", (("신포과일", "#1f55a8", .0, .1, .6, .52),), low=("#d8882a", .16))
    for g, u0, n, yy in ((f, a + .1, 6, y),):
        for i in range(n):
            for j in range(3): crate(D, g, u0 + .5 * i, u0 + .46 + .5 * i, 1.35 - .44 * j, 1.77 - .44 * j, yy, .3 + .2 * j, ("#c9a06a", "#e6e2d6")[(i + j) % 2], FRU[(i * 2 + j * 3) % 6], .1)
        fence(h, g, u0, u0 + .5 * n, .4, 1.8, yy)
    vendor(h, f, s.u(765.4), .0, y, shirt="#4a6a5a", apron="#2f5a8a", style="bun")
    # 이름을 확인하지 못한 칸 둘과 인생역전
    s = S["n4"]; f = s.f; [blank(h, f, *s.R(p, q), s.g((p + q) / 2), 0, k, g) for k, (p, q, g) in enumerate(((760.8, 763.8, True), (757.2, 760.4, False), (753.9, 756.9, True)))]; plain(h, f, *s.R(753.9, 756.9), s.g(755.4), Z, "인생역전", .6)
    # 지금 이름만 아는 가게들: 흰 판에 이름
    s = S["n5"]; f = s.f
    for k, (p, q, n, w) in enumerate(((749.4, 752.0, "", .7), (747.0, 749.2, "띠용튀김·강정", .86), (743.4, 746.6, "유노이아", .56), (740.2, 743.2, "대박의류", .62), (738.2, 739.9, "", .84))):
        y = s.g((p + q) / 2); a, b = s.R(p, q)
        if k == 1: room(h, f, a, b, y, 2.4, 0, 2.2, goods=FRY, k0=11, kind="kitchen", wall="#d9ccb0"); fryer(h, f, a + .1, b - .1, .95, y, ("#b8641e", "#c98a3a"), 7); fence(h, f, a, b, .3, 1.1, y)
        elif k == 3: wear(h, S, "n5", p, q, 13)
        elif k == 9: room(h, f, a, b, y, 2.4, 0, 2.2, goods=("#2a2d3a", "#8a3a4a", "#c8c0b2", "#4a5a6a", "#d9b0a8"), k0=13, kind="clothes", wall="#cfc6b6"); slab(D, f, a + .2, b - .2, y + 1.3, y + 1.33, .5, .53, "#8a8d90", skip=""); [slab(D, f, v, v + .03, y, y + 1.3, .5, .53, "#8a8d90") for v in (a + .2, b - .23)]; [slab(D, f, v - .02, v + .03, y + .45, y + 1.29, .32, .72, ("#8a3a4a", "#2a2d3a", "#c8b8a0", "#5a6a8a", "#b0506a")[i % 5]) for i, v in enumerate(np.arange(a + .3, b - .3, .1))]; fence(h, f, a + .2, b - .2, .3, .75, y)
        else: blank(h, f, a, b, y, 0, k)
        n and plain(h, f, a, b, y, Z, n, w)
    s = S["n6"]; f = s.f; y = s.g(735.7); a, b = s.R(733.9, 737.5); room(h, f, a, b, y, 2.4, 0, 2.0, goods=("#c8302a", "#2f6ab0", "#e0b02a", "#3a8a4a", "#e6e2d6", "#d86aa0"), k0=15, wall="#cfc8b8"); plain(h, f, a, b, y, Z, "신포천냥", .56); K_ = ("#c83a2a", "#2f8ac0", "#3a9a5a", "#e0b83a", "#d87aa0", "#e6e4dc"); slab(D, f, a + .1, b - .1, y, y + .55, .7, 1.7, "#b8b5ae", top="#cfccc4")
    for i in range(7):
        for j in range(2): u, z = a + .38 + .47 * i, .96 + .48 * j; [cone_(D, *f.uv(u, z), y + .55 + .08 * m, .13, .2, .12, PL(K_[(i + j * 2 + m) % 6]), n=12) for m in range(1 + (i * 3 + j) % 3)]
    fence(h, f, a + .1, b - .1, .7, 1.7, y); y = s.g(732.4); blank(h, f, *s.R(731.0, 733.7), y, 0, 2)
def south(h, S):
    D, G = h.W.D, h.W.G; Z = .9
    s = S["s1"]; f = s.f; [blank(h, f, *s.R(p, q), s.g((p + q) / 2), 0, k, g) for k, (p, q, g) in enumerate(((810.2, 812.1, True), (807.8, 810.0, True), (806.1, 807.5, False)))]; y = s.g(808.9); plain(h, f, *s.R(807.8, 810.0), y, Z, "웰빙세상", .7)
    # 해주상회: 하늘빛 시장 간판, 마른안주 매대, 흰 냉장고 (2013년과 같은 이름)
    s = S["s2"]; f = s.f; y = s.g(801); a, b = s.R(799.0, 802.9); room(h, f, a, b, y, 2.4, 0, 2.2, goods=("#d9b06a", "#c8a05a", "#e6dcc0", "#b8642a", "#8a5a34"), k0=21, wall="#cfc6b4"); sgnb(h, f, a, b, y + 2.45, y + 3.5, Z, "#4aa0cc", (("해주상회", "#f6f6f0", -.12, .0, .54, .46),), inpo="#4aa0cc"); nst(h, f, a + .1, b - 1.1, 1.75, .85, y, ("#e0b040", "#d9a03a", "#e6c878", "#c88a3a", "#b8764a", "#efe0b0"), "#c9a878", "#8a8478", hh=.72, n=5, rows=2, row=False); fence(h, f, a + .1, b - 1.1, .85, 1.75, y)
    slab(D, f, b - .95, b - .1, y, y + 1.9, .15, .85, "#e9ebea"); slab(D, f, b - .88, b - .17, y + .35, y + 1.78, .85, .87, LIT("#dbe8e8"), skip="b"); fence(h, f, b - .95, b - .1, .1, .9, y); vendor(h, f, s.u(801.4), .35, y, shirt="#6a4a5a", apron="#2f7aa8", style="bun")
    [blank(h, f, *s.R(p, q), s.g((p + q) / 2), 0, k, g) for k, (p, q, g) in enumerate(((803.3, 805.4, True), (797.0, 798.7, False)))]
    s = S["s3"]; f = s.f; blank(h, f, *s.R(792.9, 796.6), s.g(794.7), 0, 1); u, v = s.R(787.3, 792.6); m = u + (v - u) * .5; blank(h, f, u, m - .05, s.g(791.2), 0, 2); blank(h, f, m + .05, v, s.g(788.6), 0, 0)
    s = S["s4"]; f = s.f; blank(h, f, *s.R(784.7, 786.9), s.g(785.8), 0, 0, False); y = s.g(782.6); a, b = s.R(780.8, 784.4); K2 = ("#c8302a", "#2f6ab0", "#e0b02a", "#e6e2d6", "#3a8a4a", "#8a5a34"); room(h, f, a, b, y, 2.4, 0, 2.2, goods=K2, k0=31, wall="#cfc6b4"); plain(h, f, a, b, y, Z, "김포상회", .56); [crate(D, f, a + .15 + .55 * i, a + .65 + .55 * i, 1.0 - .46 * j, 1.42 - .46 * j, y, .3 + .24 * j, ("#c9a06a", "#e6e2d6", "#2f6ab0")[(i + j) % 3], K2[(i * 2 + j) % 6], .08) for i in range(int((b - a - .2) / .55)) for j in range(2)]; fence(h, f, a + .1, b - .1, .5, 1.45, y)
    y = s.g(778.9); a, b = s.R(777.3, 780.5); room(h, f, a, b, y, 2.4, 0, 2.2, goods=SIDE, k0=32, kind="kitchen", wall="#d9ccb0"); slab(D, f, a + .1, b - .1, y, y + .7, .55, 1.55, "#8a8c8e", top="#d3d5d3"); [tray(D, f, a + .15 + .42 * i, a + .53 + .42 * i, .6 + .31 * j, .88 + .31 * j, y + .7, "#e9e9e6", SIDE[(i * 3 + j * 5) % len(SIDE)], .05, .04) for i in range(int((b - a - .25) / .42)) for j in range(3)]; fence(h, f, a + .1, b - .1, .55, 1.55, y); vendor(h, f, s.u(778.8), .1, y, shirt="#6a4a5a", apron="#b8482a", style="bun"); plain(h, f, a, b, y, Z, "참맛", .36)
    s = S["s5"]; f = s.f; y = s.g(775.5); blank(h, f, *s.R(774.1, 776.9), y, 0, 1); y = s.g(772.5); a, b = s.R(771.2, 773.8); room(h, f, a, b, y, 2.4, 0, 2.2, goods=FRY, k0=25, kind="kitchen", wall="#cbb89a"); plain(h, f, a, b, y, Z, "천씨네숯불닭꼬치", .88); slab(D, f, a + .1, b - .1, y, y + .85, .5, 1.1, "#a9adae", top="#5a5652"); hood(h, f, a + .15, b - .15, y, .3, 1.2, y + 1.95, y + 2.35, "#c6c8c6")
    [(D.beam(f.p(a + .3 + .22 * i, y + .9, .55), f.p(a + .3 + .22 * i, y + .9, 1.05), .012, .012, PL("#d9c08a")), [ball(D, f, a + .3 + .22 * i, y + .93, .64 + .11 * j, .05, ("#b8641e", "#8a4a1c")[(i + j) % 2]) for j in range(4)]) for i in range(int((b - a - .5) / .22))]; fence(h, f, a + .1, b - .1, .5, 1.1, y); vendor(h, f, s.u(772.5), .1, y, shirt="#2a2c30", apron="#8a2a22", style="short", cap="#2a2c30")
    # 베이지 돌로 두른 칸(2013년 시장 지원센터 자리)
    y = s.g(769.4); a, b = s.R(768.0, 770.9); st_ = M("#d3c5a8", "stucco"); [slab(G, f, *q, .0, .1, st_, skip="b") for q in ((a - .1, a + .3, y - .1, y + 3.4), (b - .3, b + .1, y - .1, y + 3.4), (a + .3, b - .3, y + 2.4, y + 3.4))]; [slab(D, f, a - .1, b + .1, v, v + .015, .1, .105, "#b3a488", skip="b") for v in np.arange(y + .5, y + 3.3, .55)]; room(h, f, a + .3, b - .3, y, 2.4, 0, 2.2, goods=("#f0e6e0", "#d9a8a8", "#e6d8c8", "#a88a9a", "#3a3a44"), k0=33, wall="#e0d6cc"); plain(h, f, a, b, y, Z, "속옷 미경상회", .72); table(D, f, a + .45, b - .45, .45, 1.15, y, y + .72, "#cfc8b8", skirt="#b8a898"); [slab(D, f, a + .5 + .3 * i, a + .76 + .3 * i, y + .72, y + .78 + .05 * ((i + j) % 3), .5 + .32 * j, .78 + .32 * j, ("#f2ece4", "#d9a8b0", "#c8b8a8", "#8a8a9a", "#e6d0c8")[(i * 2 + j) % 5]) for i in range(int((b - a - 1.0) / .3)) for j in range(2)]; fence(h, f, a + .45, b - .45, .45, 1.15, y)
    s = S["s6"]; f = s.f; u, v = s.R(762.0, 767.4); m = (u + v) / 2; blank(h, f, u, m - .05, s.g(766), 0, 2); blank(h, f, m + .05, v, s.g(763.4), 0, 0, False); f, y, a, b = wear(h, S, "s6", 759.3, 761.6, 34, 1); plain(h, f, a, b, y, Z, "민국이네", .7)
    s = S["s7"]; f = s.f; blank(h, f, *s.R(754.7, 758.7), s.g(756.7), 0, 1)
    s = S["s8"]; f = s.f; blank(h, f, *s.R(749.4, 753.2), s.g(751.3), 0, 0); wear(h, S, "s8", 745.9, 749.2, 35); y = s.g(743.7); a, b = s.R(742.0, 745.5); m = (a + b) / 2; [shutter(h, f, *q, y, y + 2.1, .05, "#a8a498", KENN) for q in ((a, m - .03), (m + .03, b))]; slab(D, f, m - .03, m + .03, y, y + 2.4, .0, .08, "#8f9698", skip="b"); plain(h, f, *s.R(745.9, 749.2), s.g(747.5), Z, "영타운", .5); y = s.g(740.3); a, b = s.R(739.0, 741.6); blank(h, f, a, b, y, 0, 1); plain(h, f, a, b, y, Z, "제이콥스 핏제리아", .84)
    s = S["s9"]; blank(h, s.f, *s.R(733.4, 737.4), s.g(735.4), 0, 0)
    s = S["s10"]; f = s.f; y = s.g(730.7); a, b = s.R(728.6, 732.9); blank(h, f, a, b, y, 0, 1); sgnb(h, f, a, b, y + 2.45, y + 3.5, Z, "#b8222a", (("BHC 치킨", "#f6f0e2", 0, 0, .56, .5),), edge="#7a181c")
def wgate(h, S):
    """신포로 쪽 서문: 노란 아치에 '新 신포국제시장'(2019년 이후 공개 사진). 크기는 어림"""
    D, G = h.W.D, h.W.G; p, q = np.array(T(728.75, 472.0)), np.array(T(726.7, 478.0)); W = float(np.hypot(*(q - p))); f = Fr(p, (q - p) / W); y = h.gy(*f.uv(W / 2, .0)); yl, yd = PL("#e8b21e"), PL("#c8921a")
    for u in (.18, W - .18): f.box(G, u - .16, u + .16, y - .2, y + 4.2, -.2, .16, yl); q_ = f.uv(u, 0); h.W.fences.append([round(float(q_[0]), 2), round(float(q_[1]), 2), .24, round(y - .5, 2), round(y + 3, 2)])
    n = 18; A = [(W / 2 - (W / 2 - .02) * math.cos(t), y + 4.1 + 1.55 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]; B_ = [(u, max(y + 4.1, v)) for u, v in [(W / 2 - (W / 2 - .5) * math.cos(t), y + 4.1 + .45 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]]
    for (a0, a1), (b0, b1), (c0, c1), (d0, d1) in zip(A, A[1:], B_, B_[1:]):
        f.quad(G, [(c0, c1, .14), (d0, d1, .14), (b0, b1, .14), (a0, a1, .14)], yl); f.quad(G, [(d0, d1, -.14), (c0, c1, -.14), (a0, a1, -.14), (b0, b1, -.14)], yl); f.quad(G, [(a0, a1, .14), (b0, b1, .14), (b0, b1, -.14), (a0, a1, -.14)], yd); f.quad(G, [(c0, c1, -.14), (d0, d1, -.14), (d0, d1, .14), (c0, c1, .14)], yd)
    for e, g in ((1, f), (-1, Fr(p + (q - p), (p - q) / W))): wtext(D, g, W / 2, y + 5.02, .145, W * .62, .56, "新 신포국제시장", "#2a2622", .02)
