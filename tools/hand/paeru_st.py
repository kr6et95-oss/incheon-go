"""구역 인천역 앞: 역 광장 · 유리 역사(수인분당선) 앞 버스 정류장 · 제물량로 · 길 건너 가게 줄과 3번 출구 — 차이나타운 장면. (2026-12-31)
자리: 국토교통부 건물 자료와 위성사진. 앞면·간판·바닥·쉼터: 거리사진(2025년 7월) 열 곳의 여러 방향.
간판은 실제 상호예요(전화번호·회사 표지·점집 이름은 빼고, 광고·현수막·사진은 글 없이 비슷한 빛깔로만).
어림한 것: 건물 뒷면과 지붕 위, 가게 안, 유리 역사 안쪽, 역 건물의 높이, 세워 둔 차."""
from cnkit import *
import paeru_st_geo as G8
from market_kit import LIT
from paeru_china9 import LR, wallp, pane
from paeru_jayu1 import fence_
Pg0 = lambda q: [tuple(map(float, p)) for p in Polygon(q).buffer(.6, join_style=2).exterior.coords[:-1]]
ZONE = [tuple(q) for q in G8.ZONE]; WC, EC, BX = G8.WC, G8.EC, G8.BX; WH, YE = "#e9e7e0", "#e0b01e"
_g = [(-60, 15, .1), (-100, 0, .05), (-150, 20, .05), (-100, 90, .1), (-60, 60, .1)]; GONE = [(G8.BRICK_, _g), (list(Pg0(G8.WB)), _g), (list(Pg0(G8.TOWER)), _g), ([(-47, -113.5), (-33.4, -113.5), (-33.4, -101.5), (-47, -101.5)], [(-46, -112, 1.4), (-34, -112, 1.7), (-34, -102, 1.5), (-46, -102, 1.1)]), ([(-92.9, -140.8), (-83.2, -140.2), (-93.2, -54.6), (-102.2, -55.4)], [(-90, -140, 1.25), (-97, -56, 1.25), (-85, -138, 1.25)]), ([(-82, -116), (-66.5, -116), (-66.5, -111.6), (-82, -111.6)], [(-80, -114, .3), (-68, -115, .55), (-68, -112, .5)])]      # 다시 짓는 먼 건물 둘과 없는 집 하나
RY = lambda z: float(np.interp(z, [q[0] for q in G8.RY], [q[1] for q in G8.RY])); wx = lambda z: float(np.interp(z, [q[1] for q in WC], [q[0] for q in WC])); ex = lambda z: float(np.interp(z, [q[1] for q in EC], [q[0] for q in EC]))
UPW = lambda x, z: RY(z) + .10 + .04 * sstep(2, 14, wx(z) - x)                              # 서쪽 보도와 광장
KX = lambda z: .036 * sstep(0, 1, (-z - 62) / 48)                                     # 북쪽으로 갈수록 동쪽이 높은 옛 땅에 맞춘 기울기
CTL = [(x, z, RY(z) + float(KX(z)) * (x + 57) + (.02 if x < -65 else .06 if x > -47 else 0)) for z in np.arange(-112, 5, 7.) for x in (-97, -90, -84, -78, -72, -67, -64, -60, -56, -52, -48, -44, -38, -30)]
Pg = lambda q: Polygon(q).buffer(0); bx = lambda a, b, c, d: sbox(min(a, c), min(b, d), max(a, c), max(b, d))
def old_fix(js, e, I):
    """옛 자동차는 왼쪽으로 달리고 있었어요: 줄을 뒤집고, 새 차로 가운데로 옮기고, 정지선과 건널목 자리를 맞춰요"""
    for n in js["nodes"]:
        for w, dx in (("w19_0", -2.), ("w20_0", -1.7)): n.get("name", "").startswith(w) and n.get("translation") and n["translation"].__setitem__(0, n["translation"][0] + dx)      # 광장을 오가는 두 사람: 사진판·나무와 부딪치지 않게
        x = n.get("extras") or {}
        if x.get("kind") != "drive": continue
        P = sorted(x["path"], key=lambda q: q[2]); L = G8.LANE[x["lane"]]; zs = [q[1] for q in L]; Q = [[round(float(np.interp(z, zs, [q[0] for q in L])), 2), round((RY(z) + float(KX(z)) * (np.interp(z, zs, [q[0] for q in L]) + 57) if z > -112 else y), 2), round(z, 2)] if z < -2.5 else [a, y, z] for a, y, z in P]
        y9 = next(q[1] for q in reversed(Q) if q[2] <= -108); y8 = next(q for q in P if q[2] > -112)[1]
        for q in Q: q[1] = round(q[1] + (y9 - y8) * max(0., min(1., (q[2] + 150) / 38)), 2) if q[2] <= -112 else q[1]
        south = x["lane"] > 1; Q = Q if south else Q[::-1]; x["path"] = Q; d = 0; zs_ = -34.6 if south else -17.4
        for a, b in zip(Q, Q[1:]):
            if min(a[2], b[2]) <= zs_ <= max(a[2], b[2]): x["stop"] = round(d + math.hypot(b[0] - a[0], b[2] - a[2]) * abs(zs_ - a[2]) / max(1e-6, abs(b[2] - a[2])), 2)
            d += math.hypot(b[0] - a[0], b[2] - a[2])
        x["zone"] = [-65.5, -31.0, -46.0, -20.4]
def build():
    import paeru_stw as W_, paeru_ste as E_
    h = Hand("st", ZONE, CTL, seed=1899, join="paeru_st", smooth=.3); Z = h.Z; A = lambda k, p, **kw: h.add(k, p, **kw)
    road = Pg(WC + EC[::-1]); A("road", road.buffer(.02), col="#77797a")
    # 서쪽: 역 앞마당(붉은 벽돌)과 유리 역사 앞(밝은 판석), 줄무늬 바닥, 풀밭, 둥근 화단
    pl = Pg([(-66.4, -54.6), (-83.0, -56.0), (-86.5, -28), (-92, -9.6), (-78.4, -9.4), (-74.2, -14.4), (-66.0, -14.0)]); circ = Point(-79.6, -1.0).buffer(4.5, quad_segs=14); inner = Point(-79.6, -1.0).buffer(2.7, quad_segs=12)
    st = LineString([(-99, -10), (-70, -10)]).buffer(30, single_sided=False).intersection(bx(-99, -10.2, -66.6, 4.7)); grass = unary_union([Pg([(-75.2, -8.2), (-68.4, -10.6), (-67.0, -6), (-67.4, 4.7), (-75.6, 4.7), (-73.4, 0)]), Pg([(-98.7, -5.4), (-88.6, -5.2), (-86.8, -.6), (-87.6, 4.7), (-98.7, 4.7)])]).difference(circ.buffer(.2))
    A("soil", inner, col="#6d6248", lift=.42); A("lawn", grass, col="#7f8a45", lift=.10); A("stone", circ, col="#a39c8f", mat="slab", lift=.06)
    n = np.array([.52, .854]); t = np.array([.854, -.52]); band = unary_union([Pg([tuple(np.array([-84., -3.]) + n * (1.9 * k) + t * u + n * v) for u, v in ((-30, 0), (30, 0), (30, .95), (-30, .95))]) for k in range(-16, 17)])      # 북동쪽으로 비스듬한 흰·검은 줄
    A("stone", st.intersection(band), col="#d9d7d0", mat="slab", lift=.06); A("stone", st, col="#77787a", mat="slab", lift=.06)
    A("walk", pl, col="#a98a80", mat="bpave", lift=.06)
    cc = Pg([(-66.4, -46), (-66.4, -66.0), (-72.6, -66.4), (-78.6, -63.4), (-84.2, -62.6), (-83.0, -56.0), (-66.4, -54.6)]).difference(pl); A("patch", LineString([(-66.4, -60.6), (-70.5, -59.6), (-75.6, -57.6), (-83.6, -57.8)]).buffer(1.15, cap_style=2, join_style=1).intersection(cc), col="#75767a", lift=.08); A("conc", cc, col="#b9b1a2", lift=.08)      # 금 간 콘크리트와 아스팔트로 때운 자리
    E_.ground(h, A)
    west = Pg(WC + [(-66.0, -2), (-66.0, 4.6), (-99, 4.6), (-99, -112)]); A("stone", west, col="#c9c4b9", mat="slab", lift=.08)
    A("conc", Z.difference(h.used), col="#a7a49c", lift=.04)
    h.kerbed(("walk", "stone", "lawn"), ("road",), gutter=.36, up=.012, col="#bdbab2"); [h.crossing(x, z, 2.6) for x, z in ((-64.0, -25.7), (-47.0, -25.7))]
    marks(h); h.bake(); W_.station(h); W_.hall(h); W_.plaza(h); E_.houses(h); road_props(h); W_.stop(h); E_.stop(h); W_.far(h); return h
def marks(h):
    P = h.paint; L = lambda q, w=.12, c=WH, d=None: P(q, c, w, d)
    for s in (-1, 1): L([(BX + .42 * s, -112), (BX + .42 * s, -33.2)], .14, YE); L([(G8.CX(z) + .22 * s, z) for z in np.arange(-19.4, -1.9, 1.74)], .13, YE)
    L([(-57.9, -112), (-57.9, -47)], .13, WH, (3, 5)); L([(-61.2, -112), (-61.2, -47)], .13, WH, (3, 5)); L([(-51.0, -112), (-51.0, -34)], .13, WH, (3, 5))
    L([(-57.6, -46), (-57.6, -34.4)], .13); L([(-60.7, -46), (-60.7, -34.4)], .13); L([(-57.9, -18.6), (-57.0, -10), (-55.0, -2.2)], .13, WH, (3, 4)); L([(-50.6, -16.6), (-49.4, -9), (-47.9, -2.2)], .13, WH, (3, 4))
    for off, P_ in ((.55, WC), (-.55, EC)):                                              # 길가 노란 두 줄
        for e in (0, .22): L([(x + off + math.copysign(e, off), z) for x, z in P_ if z > -72 or off < 0 and z > -78], .10, YE)
    for z0, z1 in ((-29.6, -25.95), (-25.35, -21.7)):                                     # 두 줄 건널목
        for x in np.arange(-63.2, -47.8, 1.18): P(bx(x, z0, x + .62, z1), WH, lift=.02)
    L([(-63.4, -34.2), (-55.2, -34.2)], .38); L([(-53.6, -17.8), (-46.4, -17.8)], .38)
    def arrow(x, z, d, turn=0, S=4.4):                                                    # d: 가는 쪽(z 부호). turn: 가는 사람의 오른쪽 +1, 왼쪽 -1
        r = -d; P(bx(x - .08, z, x + .08, z + d * (S - 1.5)), WH) ; tip = z + d * S
        if not turn: P(Pg([(x - .42, tip - d * 1.6), (x + .42, tip - d * 1.6), (x, tip)]), WH); return
        y = z + d * (S - 1.5); P(Pg([(x - .08, y - d * .2), (x - .08, y), (x + r * turn * .75, y + d * .9), (x + r * turn * .85, y + d * .55), (x + .08, y - d * .3)]), WH); P(Pg([(x + r * turn * .55, y + d * 1.25), (x + r * turn * 1.35, y + d * 1.0), (x + r * turn * .95, y + d * .05)]), WH)
    arrow(-56.1, -44.5, 1); arrow(-59.2, -44.5, 1, 1); arrow(-62.3, -44.5, 1, 1); arrow(-56.2, -83, 1); arrow(-52.8, -40, -1); arrow(-49.3, -60, -1); arrow(-52.8, -99, -1)
    for x, t_, z in ((-56.2, "중구청", -73.5), (-59.5, "월미도", -73.5)): ftext(h, (x, z), (0, -1), t_, 2.5, 2.4)
    for a, b, z0, z1, tx in ((-61.35, -64.55, -97.5, -73.8, (-62.95, -76.2, -1)), (-50.4, -47.9, -98.2, -80.4, (-49.2, -93.2, 1))):      # 정류장 칸과 '버스' 글씨(사진에서 잰 자리)
        L([(b, z0 - .4), (a, z0 + 1.0), (a, z1 - 1.0), (b, z1 + .4)], .13); ftext(h, tx[:2], (0, tx[2]), "버스", 1.7, 2.6)
    for x, z in ((-59.4, -52), (-52.6, -71), (-50.2, -34), (-60.2, -88), (-56, -103)): P(Point(x, z).buffer(.36), "#5d5f61", lift=.010); P(Point(x, z).buffer(.30).difference(Point(x, z).buffer(.25)), "#7f8183", lift=.014)
    P(Pg([(-51.6, -58), (-49.8, -58.6), (-49.2, -57.7), (-50.9, -57.2)]), "#4b4c4c", lift=.008); P(bx(-61.6, -70.4, -58.4, -66.4), "#6b6c6c", lift=.006)
    for x, z, _ in G8.TW + G8.TE: P(bx(x - .5, z - .75, x + .5, z + .75), "#6a6352", lift=.012, trim=False); P(bx(x - .56, z - .81, x + .56, z + .81).difference(bx(x - .48, z - .73, x + .48, z + .73)), "#9b978d", lift=.014, trim=False)
    # 역 앞마당의 파란·분홍 길 안내 줄
    bl, pk = "#5b8fc4", "#d98a8a"
    for off, c in ((0, bl), (-.55, pk)): h.paint(LineString([(-70.0 + off, -53.6), (-70.6 + off, -46), (-71.5 + off, -38.6 + off)]).buffer(.17, cap_style=2, join_style=2), c, lift=.012); h.paint(LineString([(-71.5 + off, -38.6 + off), (-81.6, -39.9 + off)]).buffer(.17, cap_style=2, join_style=2), c, lift=.013)
    h.paint(LineString([(-71.5, -38.6), (-72.6, -30), (-73.5, -24.2), (-74.6, -17), (-76.2, -12.8), (-78.2, -10.2)]).buffer(.17, cap_style=2, join_style=2), bl, lift=.012)
def tree(h, x, z, hh, kind="zelkova"): h.tree(x, z, hh, kind); g = float(h.gy(x, z)); h.W.fences.append([round(x, 2), round(z, 2), .22, round(g - .4, 2), round(g + 3, 2)])
def redlamp(h, x, z, d, flag=True):
    """차이나타운 어귀의 붉은 가로등: 위에 격자 살과 길 쪽 긴 팔, 아래에 작은 육각 등과 나부끼는 깃발(글 없음). d: 팔이 뻗는 쪽(x 부호)"""
    G, D = h.W.G, h.W.D; g = float(h.gy(x, z)); R = PL("#b52a33"); f = Fr((x, z), np.array([float(d), 0.])); cone_(G, x, z, g, .15, .13, 1.2, R, n=10); cone_(G, x, z, g + 1.2, .09, .06, 7.4, R, n=8); f.box(D, -.9, .55, g + 7.9, g + 7.96, -.03, .03, R, skip=""); f.box(D, -.75, .45, g + 7.45, g + 7.5, -.03, .03, R, skip="")
    [f.box(D, u - .02, u + .02, g + 7.45, g + 7.95, -.02, .02, R, skip="") for u in (-.7, -.45, -.2, .2, .42)]; D.beam(f.p(.1, g + 7.95, 0), f.p(2.0, g + 8.5, 0), .06, .06, R); D.beam(f.p(1.9, g + 8.47, 0), f.p(2.75, g + 8.62, 0), .30, .12, PL("#a8323a")); D.beam(f.p(1.95, g + 8.41, 0), f.p(2.7, g + 8.56, 0), .24, .03, PL("#efe9d6")); h.W.lamps.append([round(float(v), 2) for v in f.p(2.3, g + 8.4, 0)])
    f.box(D, -.7, -.05, g + 4.35, g + 4.39, -.02, .02, R, skip=""); q = f.uv(-.55, 0); cone_(D, q[0], q[1], g + 3.72, .15, .24, .36, PL("#efdca6"), n=6); cone_(D, q[0], q[1], g + 4.08, .30, .05, .18, R, n=6)
    if flag:
        for s_, c0, c1 in ((-1, "#7d5fa8", "#a884c0"), (1, "#d98f8a", "#e4b0a0")): v = Fr((x, z), np.array([.3 * d, float(s_)]) / math.hypot(.3, 1)); pts = [(.1, g + 3.2), (.85, g + 3.05), (.8, g + 1.75), (.12, g + 2.0)]; [v.quad(D, [(*p, zz) for p in (pts if zz > 0 else pts[::-1])][::-1], PL(c0 if zz > 0 else c1)) for zz in (.012, -.012)]
    h.W.fences.append([round(x, 2), round(z, 2), .2, round(g - .4, 2), round(g + 4, 2)])
def barrier(h, z0, z1, x=BX):
    """검은 쌍기둥에 노란 띠, 가로 관 세 줄"""
    D = h.W.D; dk, yl = PL("#3b3f42"), PL("#e6c02a"); n = max(1, round((z1 - z0) / 2.0)); Zs = [z0 + (z1 - z0) * i / n for i in range(n + 1)]
    for z in Zs:
        g = float(h.gy(x, z))
        for e in (-.13, .13): cone_(D, x, z + e, g, .075, .07, .86, dk, n=8); [cone_(D, x, z + e, g + y, .079, .079, .05, yl, n=8) for y in (.28, .56)]; cone_(D, x, z + e, g + .86, .085, .05, .05, dk, n=8)
    for a, b in zip(Zs, Zs[1:]): ga, gb = float(h.gy(x, a)), float(h.gy(x, b)); [D.beam(V(x, ga + y, a + .13), V(x, gb + y, b - .13), .045, .045, PL("#4a4f54")) for y in (.30, .52, .74)]
    fence_(h, (x, z0), (x, z1), RY(z0) - .3, RY(z0) + 1.5)
def ypole(h, x, z, d):
    """노란 단속·표지 기둥"""
    D = h.W.D; g = float(h.gy(x, z)); Y = PL("#e0a92a"); f = Fr((x, z), np.array([float(d), 0.])); cone_(h.W.G, x, z, g, .12, .10, 5.4, Y, n=8); f.box(D, -.22, .22, g + 2.1, g + 3.0, -.2, .2, Y, skip=""); D.beam(f.p(0, g + 5.0, 0), f.p(1.7, g + 5.0, 0), .06, .06, Y); f.box(D, 1.5, 1.9, g + 4.62, g + 4.98, -.12, .12, PL("#d8a22a"), skip=""); h.W.fences.append([round(x, 2), round(z, 2), .22, round(g - .4, 2), round(g + 3, 2)])
def road_props(h):
    W, D = h.W, h.W.D; barrier(h, -111.6, -33.4)
    for z in np.arange(-18.6, -2.5, 1.9): bx_ = G8.CX(z); g = float(h.gy(bx_, z)); cone_(D, bx_, z, g, .08, .07, .85, PL("#2f3336"), n=8); [cone_(D, bx_, z, g + y, .083, .083, .05, PL("#e6c02a"), n=8) for y in (.3, .58)]; W.fences.append([round(bx_, 2), round(float(z), 2), .12, round(g - .2, 2), round(g + 1, 2)])
    [tree(h, x, z, hh) for x, z, hh in G8.TW + G8.TE]
    [redlamp(h, *q) for q in ((-66.0, -77.4, 1), (-66.0, -104.6, 1), (-65.3, -39.9, 1), (-65.1, -20.4, 1), (-46.4, -59.3, -1), (-46.4, -84.8, -1), (-46.4, -106.8, -1), (-46.0, -33.4, -1))]
    ypole(h, -65.8, -99.4, 1); ypole(h, -46.3, -70.3, -1)
    # 신호등(서쪽 건널목 북쪽 끝, 북쪽을 봐요)과 30 표지, 길 이름판
    x, z = -65.0, -30.2; g = float(h.gy(x, z)); W.signal(x, z, g, (0, -1), (1, 0), 6.4, None); f = Fr((x + 3.6, z), np.array([-1., 0.])); W.disc(D, f, 0, g + 5.95, .10, .42, PL("#c8322c"), 16); W.disc(D, f, 0, g + 5.95, .112, .33, PL("#f3f2ee"), 16); W.sign(f, 0, g + 5.95, .125, .5, .4, "30", ("#f3f2ee", "#1d1f21"), bare=True); W.fences.append([x, z, .25, round(g - .4, 2), round(g + 3, 2)])
    f = Fr((x, z), np.array([-1., 0.])); W.sign(f, -.95, g + 3.35, .06, 1.35, .30, "제물량로", ("#1f4fa0", "#ffffff")); f = Fr((x, z), np.array([0., 1.])); f.box(D, -.16, .16, g + 2.3, g + 3.1, .12, .34, PL("#24282b"), skip=""); f.box(D, -.11, .11, g + 2.74, g + 3.0, .34, .36, LIT("#d63a35"), skip="b"); f.box(D, -.11, .11, g + 2.4, g + 2.66, .34, .36, PL("#1f4a38"), skip="b")
    for x, z in ((-65.6, -38.9), (-45.9, -38.5)):                                          # 전봇대(아래에 노랑·검정 띠)
        g = float(h.gy(x, z)); cone_(h.W.G, x, z, g, .17, .12, 9.6, PL("#a9a69c"), n=9); [cone_(D, x, z, g + .5 + .22 * k, .176, .175, .11, PL("#e2b51e" if k % 2 else "#26282a"), n=9) for k in range(7)] if x < -50 else Fr((x, z), np.array([0., 1.])).box(D, -.2, .2, g + .7, g + 1.2, .12, .34, PL("#cfd0cb"), skip=""); W.fences.append([x, z, .25, round(g - .4, 2), round(g + 4, 2)])
    for x, z, yw, k, c in ((-63.6, -47.0, 1.57, "sedan", "#eef0f1"), (-63.6, -53.4, 1.57, "sedan", "#c3c8cc"), (-63.6, -60.2, 1.57, "suv", "#b9c3c4"), (-48.9, -38.2, 1.57, "suv", "#eef0ee")): h.car(x, z, yw, k, c)
