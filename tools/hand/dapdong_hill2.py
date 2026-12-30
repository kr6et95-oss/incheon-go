"""우현로50번길(답동성당 언덕 북쪽 길, 우현로 ~ 교구청 앞): 아스팔트와 노란 줄, 북쪽 보도와 청사초롱 가로등, 남쪽 발담 턱, 네거리와 붉은 바닥, 요철 턱, 담과 문. (2026-12-31)

자리·높이: 카카오 거리사진(2025년 7월) 열네 곳의 기울기를 바로잡아 재고, 위성사진으로 확인했어요.
어림한 것: 동쪽 끝(교구청 담 동쪽)과 북쪽 골목 안, 빈터 뒤쪽 집들(울타리로 막음), 서쪽 끝의 높이(옛 길에 이으려고 실제보다 1.3 m 낮게), 나무 크기, 세워 둔 차.
비운 것: 전화번호, 차 번호판, 현수막, 다 지워져 읽히지 않는 바닥 글씨."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
from baedari_x1 import disc, arrow
from dapdong_hill1 import fr2, unit
import dapdong_hill2_geo as G2
from dapdong_hill2_geo import yc, yl
ZONE = G2.ZONE; CTL = G2.CTL; GONE = [([(-49.9, -54.4), (-43.9, -54.6), (-43.9, -53.3), (-49.9, -53.14)], [(-49, -54, -14.9), (-48, -53.2, -14.9), (-49.5, -53.5, -14.9)]), ([(-13, -56), (28, -50), (29.5, -57), (-13, -64.5)], [(-10, -62, -11.2), (27, -54, -8.4), (0, -58, -10.4)]), ([(-49.6, -60.5), (-46.5, -62.5), (-41, -62.5), (-41, -44.5), (-43.6, -44.5), (-43.6, -53.3), (-49.6, -53.6)], [(-45, -60, -15.0), (-43, -53, -13.4), (-43, -46, -8.8)]), ([(-49, -97.5), (-13, -95.5), (-13, -91), (-49, -88)], [(-45, -92, -12.4), (-15, -92, -12.4), (-30, -97, -12.5)]), ([(20.5, -105), (47, -105), (48, -95), (20.5, -95)], [(24, -98, -12.7), (45, -97, -10.5), (30, -104, -12.0)]), ([(79, -44), (90, -39), (87, -31), (80, -34)], [(82, -41, -4.8), (88, -38, -4.4), (84, -32, -4.6)])]
WH, YE = "#dfe0dc", "#e3b52e"
def build():
    import dapdong_hill2h as HH; h = Hand("dh2", ZONE, CTL, seed=1232, join="dapdong_hill2", free=[[(-49.6, -54.8), (-42.4, -55.0), (-42.4, -45.8), (-45.8, -45.8), (-46.5, -53.0), (-49.6, -53.0)]]); h.snap = .004; W, Z = h.W, h.Z; A = lambda k, p, **kw: h.add(k, p if hasattr(p, "geom_type") else Pg(p), **kw)
    HB = unary_union([Pg(p) for p in (G2.STONE, G2.WEST9, G2.N96, G2.JAMO, G2.V47, G2.V48, G2.NEWV, G2.PINK, G2.E34, G2.BIG, G2.COLD, G2.H88, G2.H92, G2.H90, G2.H91)]); kg = Pg([(-8.35, -60.75), (-.1, -60.4), (-.1, -58.9), (27.16, -54.58), (26.9, -50), (-13, -44)]); cw = Pg([(47.2, -37.7), (77.8, -20.4), (90, -14), (60, -10)])
    bk_ = h.level(Pg([(-42.9, -45.5), (-31.7, -45.5), (-31.7, -48.75), (-19.7, -48.55), (-19.7, -45.6), (-11.6, -45.6), (-11.6, -49.6), (-42.9, -49.8)]), -2.1, fit=False)      # 돌집 뒤(언덕 쪽) 좁은 땅
    ld = h.level(Pg(G2.LEDGE), lambda x, z: np.interp(np.asarray(x, float), *zip(*G2.YL)), fit=False); h.add("conc", unary_union([HB, kg, cw]).buffer(-.08), lift=-.05, walk=False)
    A("stone", [(-49.3, -53.6), (-42.8, -53.6), (-42.8, -62.4), (-46.2, -60.0), (-49.3, -58.55)], col="#c9cac6", mat="slab", lift=.02); A("soil", bk_, col="#8a8a5c", mat="turf", lift=.0, walk=False, on=bk_); A("conc", G2.LEDGE, col="#a89f8e", mat="stucco", lift=.0, walk=False, on=ld)
    # 북쪽 보도 두 도막
    KN, KE = G2.KN, G2.KE; bw = [(-46, -67.7), (-40, -69.9), (-31, -71.2), (-25.6, -71.95), (-19.9, -71.5), (-15.6, -70.75), (-13.6, -70.5), (-6.4, -69.6), (-5.2, -69.3), (11.15, -66.45), (15.8, -68.5), (17.8, -79.3), (18.8, -86), (20.3, -98.6)]; sw = Pg(KN + bw[::-1]); fl = [(22.4, -69.4), (22.7, -66.4), (23.8, -63.7), (25.3, -62.25), (27.65, -61.4), (29.85, -60.6), (31.65, -59.9), (33.9, -58.95), (35.9, -58.05), (38.3, -57.25), (41.2, -55.7), *G2.WALLV, *G2.WALLV2, *G2.WALLN, (72.3, -34.0), (87, -26.6)]; se = Pg(KE[2:] + fl[::-1] + [(23.8, -79)])
    tri = Pg([(20.9, -65.4), (21.5, -63.5), (22.9, -62.1), (24.7, -61.4), (24.9, -62.6), (23.4, -64.1), (22.4, -66.8), (22.1, -69.2), (21.3, -68.2)])
    A("wblock", tri, col="#4fa88c", mat="bpave", lift=.12); A("wblock", sw, col="#a7a79f", mat="bpave", lift=.12); A("wblock", se, col="#a7a79f", mat="bpave", lift=.12)
    # 빈터와 마당
    A("lot", [(-46, -69.0), (-40, -69.7), (-31, -71.2), (-26.0, -72), (-23, -80), (-23, -96.6), (-49, -96.6), (-49, -70)], col="#a59e8c", mat="asph2", lift=.02); A("lot", [(-15.6, -70.7), (-5.2, -69.2), (-3.1, -80.0), (-3.4, -93), (-24, -96), (-24, -80)], col="#aaa79c", mat="stucco", lift=.02)
    A("soil", [(41.4, -56.0), (43.2, -54.7), (49.9, -50.6), (52.4, -48.4), (55.4, -46.5), (60, -42.9), (62.4, -40.7), (69.9, -36.0), (72, -40), (68, -54), (42.5, -64)], col="#9a968c", mat="stucco", lift=.02, walk=False); A("conc", [(37.9, -57.5), (41.3, -55.7), (43.2, -60.5), (42.4, -66.5), (39.6, -60.2)], col="#8f8d86", mat="stucco", lift=.02)
    A("soil", [(23.9, -63.6), (25.3, -62.2), (38.2, -57.2), (40.2, -59), (33.2, -61.6), (26.3, -62.8), (23.6, -69), (25.3, -79.4), (23.7, -79), (22.3, -69)], col="#8d8a80", mat="stucco", lift=.02, walk=False); A("lawn", [(39.6, -69.6), (42.8, -62.6), (47.5, -65.8), (57, -63.4), (63, -66.2), (68.2, -58), (68.3, -78), (62.6, -79), (62.6, -92), (22, -99.2), (24.6, -80), (39.4, -78)], col="#7d8a4c", mat="turf", lift=.02, walk=False); A("lot", [(72, -34.7), (90, -24), (90, -42), (68.6, -53), (71, -40)], col="#918f88", mat="stucco", lift=.02, walk=False)
    # 교구청 담 안쪽(차단봉 안)과 담 밑 흙
    A("lot", [(52.0, -41.2), *G2.WALLS, (83, -17), (47, -36), (47.5, -38.1), (50.7, -39.8)], col="#77766f", mat="asph", lift=.0); A("soil", Pg(G2.WALLS + [(82.2, -22.3), (66.0, -31.6), (60.4, -34.75), (57.0, -37.5), (53.6, -40.2)]), col="#9a9382", mat="stucco", lift=.012)
    A("road", Z.difference(h.used), col="#85837e", mat="asph", lift=.0)
    h.kerbed(("wblock",), ("road",), w=.17, gutter=.0, col="#b9bab6"); h.crossing(-34.8, -68.6, 3.6); h.crossing(-11, -67.7, 3.2); h.crossing(39.8, -54.3, 1.9); h.crossing(14.6, -66.9, 1.6); marks(h); h.bake(); street(h); HH.houses(h); return h
def marks(h):
    P_ = h.paint; LN = lambda q, wd=.13, c=WH, **k: P_(LineString(q).buffer(wd / 2, cap_style=2), c, **k); rg = np.random.default_rng(5)
    red = Pg([(9.6, -60.75), (12.4, -60.05), (15.7, -59.2), (19, -58.35), (22.3, -57.45), (25.5, -56.4), (26.9, -55.85), (27.4, -59.45), (23.4, -61.0), (22.2, -61.7), (20.6, -63.1), (19.2, -64.6), (16.5, -65.3), (13.0, -65.35), (11.4, -64.4), (9.9, -63.75)]); txt = [Pg([(14.9, -59.5), (17.4, -58.9), (17.9, -61.7), (15.4, -62.3)]), Pg([(18.3, -58.6), (20.6, -57.95), (21.2, -60.6), (18.9, -61.3)])]; red = red.difference(unary_union(txt)); P_(red, "#a35a55", lift=.008)
    P_(Pg([(50.2, -46.6), (51.2, -45.9), (49.0, -43.9), (48.2, -44.2)]), "#8d4a48", lift=.008)
    # 노란 줄
    for L, w_ in ((G2.YS, .16), (G2.YS2, .15), (G2.YN, .16), (G2.YN2, .16), ([(8.3, -64.25), (10.4, -64.15), (12.5, -64.65), (14.4, -65.6), (16.2, -67.0), (17.4, -69.1), (19.4, -79), (20.5, -87), (21.9, -98)], .14), ([(23.4, -61.1), (22.3, -61.75), (20.95, -63.2), (20.35, -65.2), (20.7, -68.0), (21.5, -72), (22.8, -80), (24.4, -89), (25.4, -98)], .14)): LN(L, w_, YE, lift=.012)
    # 골목 어귀 횡단보도(흰 다섯 줄)
    for k in range(5): c = np.array((16.0 + 1.0 * k, -66.75 + .3 * k)); t = unit((-.3, 1)); n = np.array([t[1], -t[0]]); P_(Pg([tuple(c + t * a + n * b) for a, b in ((-1.05, -.24), (1.05, -.24), (1.05, .24), (-1.05, .24))]), WH, lift=.014)
    # 요철 턱(노랑 바탕에 흰 빗금 네모)
    def hump(q0, q1, L, strip=0):
        a, b = np.array(q0, float), np.array(q1, float); u = unit(b - a); t = np.array([-u[1], u[0]]); t = t if t[0] > 0 else -t; B = math.dist(a, b); P_(Pg([tuple(p) for p in (a, b, b + t * L, a + t * L)]), "#d9ab33", lift=.012); n = 5
        for k in range(n): s0, s1 = B * (k + .22) / n, B * (k + .7) / n; P_(Pg([tuple(a + u * s + t * v) for s, v in ((s0 + .2, .25), (s1 + .2, .25), (s1 - .15, L - .25), (s0 - .15, L - .25))]), "#e7e6df", lift=.017)
        strip and P_(Pg([tuple(p) for p in (a - t * strip, b - t * strip, b - t * .05, a - t * .05)]), "#7d3a3a", lift=.012)
    hump((28.35, -55.35), (29.6, -58.5), 3.5); hump((57.15, -37.3), (59.4, -39.75), 3.7, 1.0); hump((-18.2, -65.2), (-18.3, -68.8), 3.1)
    # 바닥 글씨(동쪽으로 가는 차가 읽어요). 거의 지워진 것은 뺐어요
    ML = [(-46, -63), (-30, -66.7), (-20, -67.0), (-9, -65.4), (1, -64.0), (10, -62.2), (20, -60.3), (25, -58.6), (31, -56), (36, -53.4), (40, -51.2), (47.2, -46.95), (55, -41.4), (63, -35.4)]; mz = lambda x: float(np.interp(x, *zip(*ML))); E = lambda x: unit((3.0, mz(x + 1.5) - mz(x - 1.5)))
    TX = lambda x, t, w_, hh, c=WH: ftext(h, (x, mz(x)), E(x), t, w_, hh, c, lift=.016)
    TX(-1.4, "어린이", 2.5, 2.3); TX(-4.2, "보호구역", 2.6, 2.1); TX(-22.0, "천천히", 2.4, 1.9, "#cfcec8"); TX(36.6, "천천히", 2.5, 2.2); [TX(39.9 + 1.95 * k, c, .95, 1.4, YE) for k, c in enumerate("지금행통")]; TX(54.0, "어린이", 2.2, 1.7); TX(51.6, "보호구역", 2.4, 1.7); ftext(h, (16.35, -60.6), E(16), "주차장", 2.5, 2.1, WH, lift=.017)
    for x, r_ in ((1.7, 1.25), (56.3, 1.3)):                                    # 제한 속도 동그라미(숫자는 많이 지워졌어요)
        c, u = np.array((x, mz(x))), E(x); n = np.array([-u[1], u[0]]); el = lambda a, b: Pg([tuple(c + u * a * math.cos(q) + n * b * math.sin(q)) for q in np.linspace(0, 6.2, 26)]); P_(el(r_, r_ * .85).difference(el(r_ * .84, r_ * .68)), "#d5d4cd", lift=.014); ftext(h, tuple(c), u, "30", r_ * .95, r_ * .95, "#d5d4cd", lift=.015)
    arrow(h, (24.0, -58.75), E(24), 3.6, WH); q = [(5.2, -63.4), (7.0, -63.1), (7.7, -63.4), (8.0, -64.1)]; LN(q, .16, WH, lift=.016); P_(Pg([(7.6, -64.0), (8.4, -64.1), (8.1, -64.75)]), WH, lift=.016)
    ftext(h, (19.6, -74.0), unit((.17, -1)), "일방통행", 2.6, 2.4, WH, lift=.016)
    # 보도: 붉은 블록 띠와 잿빛 무늬
    for L, off0, ex in ((G2.KN[:11], -1, 0), (G2.KE[7:], 1, 0)):
        ls = LineString(L); s = .8
        while s < ls.length - 1:
            a, b = np.array(ls.interpolate(s).coords[0]), np.array(ls.interpolate(s + .2).coords[0]); t = unit(b - a); n = np.array([t[1], -t[0]]); n = n if n[1] < 0 else -n; w_ = 1.15 if int(s) % 2 else .9; P_(Pg([tuple(a + t * u + n * v) for u, v in ((0, .3), (w_, .3), (w_, 1.35), (0, 1.35))]), ("#a5665c", "bpave"), lift=.128, trim=False); s += 2.3
def lantern(h, x, z, yaw):
    """청사초롱 가로등(중구 옛길): 살구빛 돌 받침, 붉은 기둥의 흰 살창·꽃 무늬, 위에 흰 등 셋"""
    G, D = h.W.G, h.W.D; y = h.gy(x, z) - .02; t = np.array([math.cos(yaw), math.sin(yaw)]); f = Fr((x, z), t); cr, rd, iv = M("#d8c9a0", "stone"), PL("#8e1f32"), PL("#ece6d4"); f.box(G, -.3, .3, y - .1, y + .14, -.3, .3, cr, skip="d"); f.box(G, -.2, .2, y + .14, y + .78, -.2, .2, cr, skip="d"); f.box(G, -.2, .2, y + .78, y + 1.9, -.2, .2, M("#8e1f32", "plain"), skip="d"); f.box(D, -.235, .235, y + 1.86, y + 1.98, -.235, .235, iv, skip=""); f.box(G, -.12, .12, y + 1.98, y + 4.9, -.12, .12, M("#8e1f32", "plain"), skip="d")
    for v, r in ((Fr(f.uv(0, 0), f.t, f.n), 0), (Fr(f.uv(0, 0), f.n, -f.t), 0), (Fr(f.uv(0, 0), -f.t, -f.n), 0), (Fr(f.uv(0, 0), -f.n, f.t), 0)):
        for a, b in ((.84, 1.12), (1.52, 1.82)): v.box(D, -.15, .15, y + a, y + b, .2, .208, iv, skip="b"); [v.box(D, u - .007, u + .007, y + a, y + b, .208, .212, PL("#b9a98c"), skip="b") for u in (-.07, 0, .07)]
        disc(D, v, 0, y + 1.32, .13, .206, iv, 10); disc(D, v, 0, y + 1.32, .05, .21, PL("#c9a35a"), 8)
        for k in range(5): a = y + 2.1 + .56 * k; v.box(D, -.085, .085, a, a + .3, .12, .127, iv, skip="b"); v.box(D, -.006, .006, a, a + .3, .127, .13, PL("#b9a98c"), skip="b"); disc(D, v, 0, a + .43, .075, .126, iv, 8)
    f.box(D, -.16, .16, y + 4.9, y + 5.0, -.16, .16, iv, skip=""); [f.box(D, *sorted((0, s * .42)), y + 4.72, y + 4.78, -.02, .02, iv, skip="") for s in (-1, 1)]; f.box(D, -.02, .02, y + 5.0, y + 5.12, -.02, .02, iv, skip="")
    for u, b in ((0, 5.1), (-.42, 4.78), (.42, 4.78)): p = f.uv(u, 0); cone_(D, *p, y + b, .13, .15, .06, iv, n=8); cone_(D, *p, y + b + .06, .13, .13, .34, PL("#f6f1de"), n=10); cone_(D, *p, y + b + .4, .19, .06, .12, iv, n=8); h.W.lampglow.append([round(p[0], 2), round(y + b + .2, 2), round(p[1], 2)]) if hasattr(h.W, "lampglow") else None
    h.W.fences.append([round(x, 2), round(z, 2), .3, round(y - .3, 2), round(y + 3, 2)])
def upole(h, x, z, H=8.6, band=True, tr=False):
    """전봇대: 시멘트 기둥, 아래 노랑·검정 빗금 띠"""
    D = h.W.D; y = h.gy(x, z); cone_(h.W.G, x, z, y - .2, .17, .12, H, M("#aaa69c", "stone"), n=10); band and [cone_(D, x, z, y + .55 + .22 * k, .175, .175, .22, PL("#e0b82c" if k % 2 else "#25272a"), n=10) for k in range(5)]
    [D.beam(V(x - .55, y + H - v, z + .1), V(x + .55, y + H - v, z - .1), .07, .07, PL("#8a8d8f")) for v in (.6, 1.3)]; tr and cone_(D, x + .32, z, y + H - 2.6, .2, .2, .75, PL("#b9bcbc"), n=10); h.W.fences.append([round(x, 2), round(z, 2), .25, round(y - .3, 2), round(y + 3, 2)]); return y
def spole(h, x, z, H, col="#9aa0a3", r=.04): D = h.W.D; y = h.gy(x, z); cone_(D, x, z, y - .05, r, r, H, PL(col), n=8); h.W.fences.append([round(x, 2), round(z, 2), .1, round(y - .3, 2), round(y + 2.2, 2)]); return y
def hedge_g(h, pts, r=(.2, .34), seed=2): rg = np.random.default_rng(seed); [bush_mark(h.W.D, x + rg.uniform(-.12, .12), h.gy(x, z) + .1, z + rg.uniform(-.12, .12), rg.uniform(*r), "shrub", .8) for x, z in pts]
def street(h):
    W, G, D = h.W, h.W.G, h.W.D; rg = np.random.default_rng(11)
    # 발담: 거친 돌 앞면과 시멘트 윗턱
    L = LineString(G2.LF); top = lambda q: (lambda p: yl(p[0]) + .03)(L.interpolate(q).coords[0]); h.wall(G2.LF, top, "#9c9282", mat="rubble", th=.3, side=-1); cp = [np.array(L.interpolate(u).coords[0]) for u in np.linspace(0, L.length, 26)]; [D.beam(V(a[0], yl(a[0]) - .05, a[1]), V(b[0], yl(b[0]) - .05, b[1]), .4, .2, M("#a9a294", "stucco")) for a, b in zip(cp, cp[1:])]; h.walls.append(L)
    h.wall([(-8.7, -63.8), (-8.5, -60.8)], yl(-8.7) + .03, "#9c9282", mat="rubble", th=.3, side=-1); [fence_(h, a, b, min(yl(a[0]), yl(b[0])) - 1.4, max(yl(a[0]), yl(b[0])) + 1.4) for a, b in zip(G2.LF, G2.LF[1:])]; fence_(h, (-8.7, -63.8), (-8.45, -60.6), -12, -9.2)
    hedge_g(h, [(x, float(np.interp(x, *zip(*G2.LF))) - .16) for x in np.arange(12.6, 26.6, .7)] + [(x, float(np.interp(x, [-38.7, -8.4], [-63.5, -63.45]))) for x in np.arange(-37.5, -10, 2.1)] + [(x, float(np.interp(x, *zip(*G2.WALLS))) - .28) for x in np.arange(55.2, 68, .9)], (.12, .24))
    # 청사초롱 여섯과 ㄷ자 볼라드(무지개 띠)
    for x, z, a in ((-28.4, -69.85, .03), (-16.4, -69.75, .12), (-3.6, -67.3, .2), (10.4, -65.0, .1), (30.0, -59.65, .4), (48.6, -49.4, .62), (65.4, -37.15, .55)): lantern(h, x, z, a)
    kz = lambda L, x: float(np.interp(x, *zip(*L))) - .4                       # 경계석 안쪽 자리
    for L, x, w_ in (*[(G2.KN[:11], x, 1.6) for x in (-24.4, -21.9, -14.6, -8.4, -1.6, 3.0, 6.9)], *[(G2.KE[7:], x, 1.4) for x in (24.4, 27.3, 32.0, 35.4, 42.6, 46.4, 60.6, 63.2, 66.8)]):
        a, b = np.array((x, kz(L, x))), np.array((x + w_, kz(L, x + w_)))
        h.hoop(a, b, .62, "#c4c8c9", .07)
        for p in (a, b): y = h.gy(*p); [cone_(D, p[0], p[1], y + .2 + .035 * k, .045, .045, .035, PL(c), n=8) for k, c in enumerate(("#c8352c", "#e8b82c", "#3a8a4a", "#2f5fb0"))]
    # 전봇대와 표지
    y = upole(h, -7.9, -62.95, 8.4); f = fr2((-8.3, -62.9), (-7.6, -63.55), (-.5, -.8))[0]; y0 = y + 2.3
    def trisign(f, y, w_, bg, fg, lines, edge=None): D.tri(f.p(-w_ / 2, y, .2), f.p(w_ / 2, y, .2), f.p(0, y + w_ * .8, .2), PL(edge or bg)); D.tri(f.p(-w_ * .4, y + .05, .207), f.p(w_ * .4, y + .05, .207), f.p(0, y + w_ * .7, .207), PL(bg)); D.tri(f.p(w_ / 2, y, .19), f.p(-w_ / 2, y, .19), f.p(0, y + w_ * .8, .19), PL("#9a9fa1")); [W.sign(f, 0, y + .13 + .16 * k, .215, w_ * (.6 - .13 * k), .15, t, (bg, fg), bare=True) for k, t in enumerate(lines)]
    trisign(f, y0 + .85, .9, "#2a55b0", "#ffffff", ("어린이보호",)); g_ = fr2((9.5, -59.6), (10.5, -59.4), (-.3, -1))[0]; yq = spole(h, 10.0, -59.45, 3.1, "#b9bcb8"); trisign(g_, yq + 2.5, .85, "#2a55b0", "#ffffff", ("어린이보호",)); trisign(f, y0 - .1, 1.05, "#e6d53a", "#26282a", ("보행자, 차량", "낙빙주의"), "#c9cdc9")
    for x, z, H, k in ((24.4, -62.75, 8.2, 1), (27.4, -55.85, 8.6, 1), (56.2, -38.3, 8.8, 0), (70.1, -35.3, 7.6, 0), (-19.0, -71.05, 7.4, 0), (15.6, -58.9, 7.6, 0)): upole(h, x, z, H, bool(k), k == 1)
    y = spole(h, 26.75, -55.95, 5.0, "#7d8083", .06); D.beam(V(26.75, y + 4.6, -55.95), V(26.4, y + 4.6, -57.1), .05, .05, PL("#c9cdcf")); v = Fr((26.5, -56.8), unit((-.36, -.93)), unit((-.93, .36))); v2 = Fr((26.5, -56.8), -v.t, -v.n)
    for g, sg in ((v, 1), (v2, -1)): g.quad(D, [(-.62, y + 4.18, .02), (.62, y + 4.18, .02), (.62, y + 4.56, .02), (-.62, y + 4.56, .02)], PL("#3f8fc4")); W.sign(g, .0, y + 4.33, .03, 1.0, .26, "인천자모원", ("#3f8fc4", "#ffffff"), bare=True); x_ = -.62 if sg < 0 else .62; q = [g.p(x_, y + 4.1, .02), g.p(x_, y + 4.64, .02), g.p(x_ * 1.42, y + 4.37, .02)]; D.tri(*q, PL("#3f8fc4")); D.tri(*q[::-1], PL("#3f8fc4"))
    y = spole(h, 15.2, -59.05, 2.7); f = fr2((15.0, -59.6), (15.0, -58.6), (-1, -.25))[0]; disc(D, f, 0, y + 2.3, .3, .05, PL("#c8302a"), 18); disc(D, f, 0, y + 2.3, .23, .056, PL("#f1f1ee"), 18); f.box(D, -.03, .03, y + 2.16, y + 2.36, .056, .062, PL("#26282a"), skip="b"); f.box(D, -.03, .13, y + 2.33, y + 2.39, .056, .062, PL("#26282a"), skip="b"); D.beam(f.p(-.17, y + 2.47, .066), f.p(.17, y + 2.13, .066), .05, .01, PL("#c8302a"))
    y = h.gy(24.4, -62.75) + 2.2; f = fr2((23.9, -62.7), (24.9, -62.45), (-.45, 1))[0]; f.box(D, -.32, .32, y + 2.45, y + 2.75, .04, .06, PL("#2a63b8"), skip="b"); D.beam(f.p(-.2, y + 2.6, .066), f.p(.24, y + 2.6, .066), .07, .01, PL("#f2f4f4")); D.tri(f.p(-.28, y + 2.6, .068), f.p(-.12, y + 2.5, .068), f.p(-.12, y + 2.7, .068), PL("#f2f4f4")); D.tri(f.p(-.28, y + 2.6, .068), f.p(-.12, y + 2.7, .068), f.p(-.12, y + 2.5, .068), PL("#f2f4f4"))
    # 볼록거울(붉은 기둥), 노란 기둥, 검은 길 안내판
    y = spole(h, 55.7, -45.5, 2.3, "#b5302a", .05); f = fr2((55.3, -45.2), (56.1, -45.7), (-.6, .8))[0]; disc(D, f, 0, y + 2.55, .46, .06, PL("#c8602a"), 22); disc(D, f, 0, y + 2.55, .41, .075, M("#8fb0c4", "plain"), 22); y = spole(h, 56.6, -44.8, 2.6, "#e0b22a", .05); y = spole(h, 57.4, -44.2, 3.0, "#26282a", .04); [D.beam(V(57.4 - .45 * s, y + v, -44.2 + .3 * s), V(57.4 + .1 * s, y + v, -44.2 - .07 * s), .03, .13, PL("#26282a")) for v, s in ((2.75, 1), (2.6, -1))]
    [cone_o_(h, x, z, c) for x, z, c in ((40.9, -54.6, "#c8322e"),)]; [barrel(h, x, z, c, r) for x, z, c, r in ((14.7, -59.0, "#5a5652", .3), (-14.6, -64.0, "#2a55a8", .17), (-16.0, -64.1, "#2a55a8", .17), (-18.2, -64.2, "#2a55a8", .17), (-13.4, -63.9, "#2a55a8", .19), (28.5, -55.1, "#8a6a58", .26))]
    x, z = 32.7, -53.3; y = h.gy(x, z); cone_(D, x, z, y, .26, .4, .26, PL("#2a2c2e"), n=14); cone_(D, x, z, y + .2, .36, .2, .07, PL("#8a7a5a"), n=12)
    # 교구청 어귀: 벽돌 기둥(나무 현판), 둥근 등, 차단봉, 흰 경비실, 담
    bk = M("#9d4a36", "pbrick"); f, L_ = fr2((52.15, -41.25), (53.4, -38.75), (-.88, -.46)); y = h.gy(52.2, -40.0) - .05; f.box(G, -L_ / 2, L_ / 2, y - .3, y + 1.82, -.6, .0, bk, skip="d"); f.box(D, -L_ / 2 - .03, L_ / 2 + .03, y + 1.82, y + 1.95, -.63, .03, M("#8a4030", "brick"), skip=""); s = 1 if f.t[1] < 0 else -1
    for u, w_, t in ((.78, .26, "답동주교좌성당"), (.5, .24, "박문유치원")): X = s * u; f.box(D, X - w_ / 2, X + w_ / 2, y + .28, y + 1.76, .0, .05, M("#7a5c44", "hwood"), skip="b"); W.sign(f, X, y + 1.02, .056, w_ * .95, 1.4, t, ("#7a5c44", "#1d1a18"), vertical=True, bare=True)
    X = s * 1.02; f.box(D, X - .09, X + .09, y + .4, y + 1.72, .0, .045, M("#7a5c44", "hwood"), skip="b"); W.sign(f, X, y + 1.05, .05, .17, 1.1, "천주교인천교구", ("#7a5c44", "#1d1a18"), vertical=True, bare=True); x, z = f.uv(s * .75, -.3); [cone_(D, x, z, y + 1.95 + .2 - .2 * math.cos(a), .2 * math.sin(a), .2 * math.sin(b), .2 * (math.cos(a) - math.cos(b)), PL("#efe9d2"), n=12) for a, b in zip(np.linspace(.3, 3.1, 7), np.linspace(.3, 3.1, 7)[1:])]
    q = [f.uv(*v) for v in ((-L_ / 2, 0), (L_ / 2, 0), (L_ / 2, -.6), (-L_ / 2, -.6))]; [fence_(h, q[i], q[(i + 1) % 4], y - .5, y + 2.2) for i in range(4)]
    from dapdong_hill1b import bar; bar(h, (52.2, -40.0), (50.3, -37.6), .62); fence_(h, (50.3, -37.6), (49.5, -36.4), -6.6, -4.2); x0, x1 = (51.7, -37.9), (55.4, -35.2); v, l = fr2(x0, x1, (-.5, -.85)); y = h.gy(53.6, -37.0); v.box(G, -l / 2, l / 2, y - .2, y + 2.25, -1.2, .0, M("#d9d3bf", "panel"), skip="d"); v.box(D, -l / 2 - .3, l / 2 + .3, y + 2.25, y + 2.37, -1.4, .35, PL("#e4e2da"), skip=""); v.box(D, l / 2 - 1.0 if v.t[0] < 0 else -l / 2 + .3, l / 2 - .3 if v.t[0] < 0 else -l / 2 + 1.0, y + .02, y + 1.95, .0, .04, PL("#e6e3d8"), skip="b"); q = [v.uv(*p) for p in ((-l / 2, 0), (l / 2, 0), (l / 2, -1.2), (-l / 2, -1.2))]; [fence_(h, q[i], q[(i + 1) % 4], y - .4, y + 2.5) for i in range(4)]
    f = fr2((50.5, -37.4), (51.1, -36.9), (-.7, -.7))[0]; y = h.gy(50.7, -37.2); f.box(D, -.3, .3, y + .05, y + .85, .0, .05, PL("#eef0ee"), skip=""); f.box(D, -.33, .33, y, y + .05, -.15, .2, PL("#3a3c3e"), skip="")
    WL = LineString(G2.WALLS); yb = lambda q: (lambda p: h.gy(p[0] - .5, p[1] - .6))(WL.interpolate(q).coords[0]); h.wall(G2.WALLS, lambda q: yb(q) + .62, "#a39a86", mat="rubble", th=.36, side=-1); h.wall(G2.WALLS, lambda q: yb(q) + .82, "#bdb9ae", y0=lambda q: yb(q) + .6, mat="stucco", th=.34, side=-1); pw = [tuple(np.array(p) + (.03, .04)) for p in G2.WALLS]; h.wall(pw, lambda q: yb(q) + 2.78, "#a5502f", y0=lambda q: yb(q) + .8, mat="pbrick", th=.24, side=-1); [fence_(h, a, b, -7, -2) for a, b in zip(G2.WALLS, G2.WALLS[1:])]
    fence_(h, (52.15, -41.25), (54.0, -39.4), -7, -3); h.wall([(52.6, -40.9), (54.1, -39.4)], h.gy(53, -41) + 1.9, "#9d4a36", mat="pbrick", th=.24, side=-1)
def cone_o_(h, x, z, c): D = h.W.D; y = h.gy(x, z); Fr((x, z), np.array([1., 0])).box(D, -.18, .18, y, y + .04, -.18, .18, PL("#26282a"), skip="d"); cone_(D, x, z, y + .04, .15, .03, .62, PL(c), n=9); h.W.fences.append([round(x, 2), round(z, 2), .2, round(y - .2, 2), round(y + .7, 2)])
def barrel(h, x, z, c, r): D = h.W.D; y = h.gy(x, z); H_ = .72 if r > .25 else .46; cone_(D, x, z, y, r * .92, r, H_ * .5, PL(c), n=12); cone_(D, x, z, y + H_ * .5, r, r * .9, H_ * .5, PL(c), n=12); cone_(D, x, z, y + H_, r * .9, .01, .02, PL(c), n=12); h.W.fences.append([round(x, 2), round(z, 2), round(r, 2), round(y - .2, 2), round(y + H_, 2)])
