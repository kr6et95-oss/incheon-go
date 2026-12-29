"""구역 2: 자유공원로 가운데 토막 — 해운사 앞 · 숲 축대 · 나무 널 울타리 · 뒤쪽 자유공원로42번길(제물포고 앞까지). (2026-12-27)

자리는 위성사진에 1 m 눈금을 겹쳐 눈으로 쟀고, 겉모습은 거리사진(2025년 7월). 건물 바닥 모양은 국토교통부 GIS건물통합정보(CC BY), 자료에 없는 빌라 네 채는 위성사진의 지붕 자리를 따랐어요.
어림한 것: 숲 속 땅 높이, 길에서 보이지 않는 벽."""
from handkit import *
from jayu_zones import Z6
ZONE = [(558.9, 35.6), (558.9, 23.4), (563, 22.4), (572, 20.4), (582, 17.4), (589.6, 11), (596.4, 7.5), (605, -2.5), (610.6, -11), (609.4, -20.5), (609.4, -26), (618.6, -26), (620, -22.4), (626, -20.3), (645, -18.7), (666, -17.2), (684, -16.2), (694.6, -13.9), (694.6, .8), (692, 1.6), (692, 14.2), (690.2, 14.2), (690.2, 71.5), (667, 67.6), (644, 63.3), (625, 59.4), (610, 56.5), (588.5, 52.4), (584, 47.3), (572, 47), (572, 36.0)]
C = [(556.9, 31.22), (558.9, 30.9), (563.5, 30.0), (569, 28.8), (575, 27.4), (585, 25.9), (600, 25.6), (615, 26.3), (635, 27.4), (655, 28.7), (675, 29.5), (690.2, 30.0)]      # 자유공원로 가운데 선(서 → 동)
Cy = [41.56, 41.45, 41.18, 40.86, 40.5, 39.9, 38.95, 37.35, 35.1, 32.6, 29.75, 27.62]
CTL = [(x, z, y) for (x, z), y in zip(C, Cy)] + [(x, z - 5.5, y - .15) for (x, z), y in list(zip(C, Cy))[1:]] + [(x, z + 3.4, y + .05) for (x, z), y in zip(C, Cy)] + [
    (694.6, -11.5, 22.3), (685, -13.3, 23.1), (670, -14.4, 24.5), (650, -15.7, 26.6), (630, -17.0, 28.4), (619, -18.4, 29.4), (614, -22, 29.8), (614.5, -26, 29.7), (612, -13, 30.4), (606.5, -4, 32.5), (601.5, 4, 34.4), (597, 11, 36.4), (593, 18, 38.4), (590, 20.4, 38.9),
    (606, 10, 36.5), (612, 0, 33.2), (622, 0, 31.6), (622, 13, 34.6), (632, 6, 31.8), (640, -4, 28.8), (646, -9, 27.6), (640, 14, 32.2), (648, 5, 29.6), (686, 7, 25.6), (688, -3, 23.8), (684, 18, 27.0)]
SC = lambda n=2: curve(C, n)

def build():
    h = Hand("z2", ZONE, CTL, seed=1202, join="paeru_jayuro", free=[Z6]); W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; hf = h.hf; L0 = SC()
    wS = lambda x: float(np.interp(x, [559, 575, 600, 615, 640, 690], [1.35, 1.35, 1.36, 1.42, 1.48, 1.53])); wN = lambda x: float(np.interp(x, [559, 575, 585, 600, 612, 640, 690], [2.25, 2.23, 2.4, 3.1, 3.3, 3.03, 3.33])); rw = lambda x: float(np.interp(x, [559, 575, 600, 690], [2.6, 2.52, 2.42, 2.4]))
    road = vbuf([(x, z, rw(x), rw(x)) for x, z in L0]); full = vbuf([(x, z, rw(x) + wN(x), rw(x) + wS(x)) for x, z in L0]); T = np.gradient(np.array(L0), axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; off = lambda d: [tuple(np.array(p) + n * d(p[0])) for p, n in zip(L0, N)]      # d > 0 북쪽
    WL = (lambda q: [(558.9, q[0][1] + (q[0][0] - 558.9) * .157), *[p for p in q if p[0] > 559.1]])([p for p in off(lambda x: -(rw(x) + wS(x))) if p[0] < 689]) + [(690.2, 33.9)]; FN = [p for p in off(lambda x: rw(x) + wN(x))]; wt = lambda x: float(np.interp(x, [559, 565.5, 571, 582, 585, 594, 606, 620, 640, 662, 676, 690.2], [3.05, 3.0, 2.95, 2.85, 2.3, 2.1, 1.5, 1.25, .95, 1.0, 1.5, 2.05]))
    # ── 단 ──
    S_ = [p for p in ZONE if p[1] > 47]; park = Polygon(WL + [(690.3, WL[-1][1] + .03), (690.3, 71.5), (667, 67.6), (644, 63.3), (625, 59.4), (610, 56.5), (588.5, 52.4), (584, 47.3), (572, 47), (572, 36.0), (558.9, 35.6)]).buffer(0)
    top = [(p[0], p[1] + .4, h.HF(*p) + wt(p[0]) - .06) for p in WL[::2]]; inn = old("paeru_jayuro", lambda x, z: z > 43 and x < 652 or z > 53); h.level(park, [tuple(map(float, q)) for q in top] + inn + [(664, 38.5, 34.0), (674, 38.5, 32.6), (650, 40, 35.6), (664, 52, 35.4), (676, 50, 33.4), (684, 42, 31.0), (640, 40, 36.9), (620, 40, 39.6), (600, 39, 42.3), (590, 38, 43.2), (682, 60, 34.6)])
    PK = h.lv(park)
    yard = Polygon([(652.4, -12.2), (681.8, -10.7), (682, 1.2), (679.6, 2), (677.4, 13), (677.2, 22.6), (665, 22.35), (652.6, 21.7)]); h.level(yard, [(653, -12, 28.6), (681, -10.8, 26.1), (653, 4, 29.4), (680, 1, 26.6), (653, 21, 30.6), (677, 21, 28.0), (665, 8, 28.6), (665, 21, 29.4)])
    # ── 바닥 ──
    a2 = curve([(694.6, -11.5, 2.1), (684, -13.5, 2.0), (668, -14.4, 1.85), (650, -15.7, 1.8), (634, -16.8, 1.9), (625, -17.6, 2.2), (617, -19.6, 3.0)], 2); alley = vbuf([(p[0], p[1], p[2], p[2]) for p in a2]); fore = Polygon([(622, -20.6), (618.6, -23), (618.0, -26), (612.6, -26), (612.4, -21.4), (610.2, -16.5), (611.4, -11.6), (615.6, -14.2), (620, -15.2), (626, -15.3)])
    lane = vbuf([(p[0], p[1], 1.55, 1.55) for p in curve([(613.6, -13), (608.6, -5.2), (603.2, 2.6), (598.6, 8.8)], 2)])
    h.add("alley", unary_union([alley, fore, lane]).buffer(1).buffer(-1), col="#8a8882"); h.add("road", road, col="#6f6e6c")
    north = vbuf([(x, z, rw(x) + wN(x), 0) for x, z in L0]); south = vbuf([(x, z, 0, rw(x) + wS(x)) for x, z in L0])
    for x, k in ((676, "brickred"), (657, "brickred"), (634, "brickred"), (618, "brickred"), (603.6, "brickred")): h.add(k, sbox(x, 15, x + .9, 40).intersection(north))
    h.add("wblock", north.intersection(sbox(594, 0, 622, 40)), col="#a9acb2"); h.add("walk", north, col="#c6c1b6")
    for x in np.arange(566, 690, 6.4): h.paint(sbox(x, 10, x + 1.3, 40).intersection(south.difference(road).buffer(-.2)), "#a19c93", lift=.005, trim=False)
    h.add("walk", south, col="#bcb8ae")
    h.add("wblock", Polygon([(597.6, 21.2), (597.9, 18.4), (601, 16.8), (618.8, 17.6), (621, 20.4), (621, 22.4), (610, 23)]).difference(full), col="#b4afa3", lift=.03)          # 해운사 앞마당
    h.add("lawn", Polygon([(618.9, 15.6), (623.4, 16.6), (622.4, 20.6), (618.8, 20.2)]), lift=.14)
    face_ = unary_union([LineString(WL).buffer(.2, cap_style=2, join_style=2)])
    h.add("stone", Polygon([(652.6, 37.6), (676, 38.4), (676.4, 51.2), (652.4, 50.4)]), lift=.06, on=park, col="#b9b3a6"); h.add("soil", Polygon([(640, 34.4), (662, 35.0), (662, 38), (652, 40.6), (641, 38.8)]).difference(face_).intersection(park), lift=.05, on=park, col="#8a7352")
    h.add("scrub", park.difference(face_), on=park, col="#6d6338"); h.add("conc", yard, on=yard, col="#aaa69c")
    h.add("soil", Polygon([(633, 9.5), (650.4, 7.6), (651.4, 20.4), (637, 20.9), (631.4, 16.4)]), col="#94794f"); st = LineString([(598.2, 9.3), (591.4, 20.6)]).buffer(1.13, cap_style=2); h.add("conc", st, lift=-.4)
    h.add("scrub", Polygon([(558, 27), (566, 26), (575, 24), (583, 21.4), (589.8, 20.2), (597, 8), (604.4, -2), (605, -3), (596, 6), (588, 10), (575, 17), (558, 22)]), lift=.1); h.add("conc", h.Z.difference(h.used).difference(face_), lift=.02)
    h.kerbed(("walk", "wblock", "brickred"), ("road",), gutter=.7); h.crossing(600.5, 21.8, 2.4)
    # ── 칠 ──
    Y, WH = "#dfb233", "#e9e7df"; [h.paint(off(lambda x, s_=s_: s_ * (rw(x) - .87)), Y, .14) for s_ in (1, -1)]
    for x in (688.9, 607.6, 645.5): k = min(range(len(L0)), key=lambda i: abs(L0[i][0] - x)); h.bars((x, float(np.interp(x, [p[0] for p in L0], [p[1] for p in L0]))), math.atan2(N[k][1], N[k][0]), 2.4, 3.2, 5, "#e2b43c", .55, WH)
    for s_ in (1, -1): P = [(p[0], p[1]) for p in a2]; g = LineString(P).parallel_offset(1.62, "left" if s_ > 0 else "right"); h.paint(list(g.coords), Y, .1); s_ > 0 and h.paint(list(LineString(P).parallel_offset(1.42, "left").coords), Y, .1)
    h.bake()
    # ── 숲 축대: 엇결로 쌓은 견치석, 위에 밤색 통나무 울 ──
    y1 = lambda q: float(h.HF(*LineString(WL).interpolate(q).coords[0])) + wt(LineString(WL).interpolate(q).x); LL = LineString(WL); WS = [p for p in WL if p[0] > 558]; k0 = LL.project(Point(WS[0])); h.wall(WS, lambda q: y1(q + k0), "#9a968b", mat="dia", th=.45, side=-1, capc="#c9c5ba", caph=.09, behind=PK)
    u0, u1 = LL.project(Point(584, 29)), LL.project(Point(632, 31.4)); lg = shapely.ops.substring(LL, u0, u1); lg = LineString([(x, z + .3) for x, z in lg.coords]); h.wall(list(lg.coords), lambda q: y1(u0 + q) + .52, M("#5f3a2c", "rib"), y0=lambda q: y1(u0 + q) - .1, th=.14, side=-1)
    lo, hi = LL.project(Point(634, 31.5)), LL.length
    for q in np.arange(lo, hi - .4, .8): p = LL.interpolate(q); bush_mark(D, p.x, y1(q) + .28, p.y + .65 + R.u(-.1, .25), R.u(.45, .7), "shrub", .9)
    # ── 고리 울: 찻길 양쪽 ──
    seg = lambda d, a, b: [p for p in off(d) if a <= p[0] <= b]; h.chain(seg(lambda x: -(rw(x) + .1), 558.5, 686)); h.chain(seg(lambda x: rw(x) + .13, 558.5, 592)); h.chain(seg(lambda x: rw(x) + .13, 622, 642.6)); h.chain(seg(lambda x: rw(x) + .13, 647, 686))
    # ── 북쪽: 나무 널 울타리와 그 아래 축대 ──
    fn = [p for p in FN if 637 < p[0] < 677.6]; fn = [(x, z + .12) for x, z in fn]; h.planks(fn); h.wall([(x, z - .1) for x, z in fn], lambda q: h.gy(*LineString(fn).interpolate(q).coords[0]) + .05, "#a59f93", y0=lambda q: h.gy(*(LineString(fn).interpolate(q).x, LineString(fn).interpolate(q).y)) - 3.2, mat="stucco", th=.25, side=1)
    fw = [p for p in FN if 558.5 < p[0] < 586]; h.pfence([(x, z) for x, z in fw]) if len(fw) > 2 else None
    # 계단: 자유공원로에서 제물포고 쪽 골목으로
    a, b = np.array([598.2, 9.3]), np.array([591.4, 20.6]); ya, yb = h.gy(599.4, 7.6), min(h.gy(590.2, 20.2), h.gy(592.4, 21.4)) + .02; h.flight(a, b, 2.3, ya, yb, None, "#bdb8ac", "slab", .6); t = (b - a) / np.linalg.norm(b - a); m = np.array([-t[1], t[0]]); L = float(np.linalg.norm(b - a))
    for e in (-1.2, 1.2): h.rail([tuple(a + m * e), tuple(b + m * e)], .95, "#d9a92a", 1.4, 2, .045, y=lambda q: ya + (yb - ya) * min(1, q / L) + .06)
    # 노란 기둥 신호 카메라, 전봇대, 배전함, 검은 공원등
    x, z = 596.4, 21.2; y = h.gy(x, z); cone_(G, x, z, y - .1, .11, .1, 5.4, PL("#e8b41c"), n=8); G.beam(V(x, y + 5.0, z), V(x + .4, y + 5.5, z + 3.6), .1, .1, PL("#e8b41c")); D.cbox((x, y + 1.6, z + .12), (.3, 1.1, .2), PL("#e8b41c")); cone_(D, x + .4, z + 3.6, y + 5.1, .16, .16, .28, PL("#3a3d40"), n=8); W.fences.append([x, z, .22, round(y - 1, 2), round(y + 4, 2)])
    for x, z in ((580.4, 21.9), (594.6, 13.2), (651.6, 22.6), (623.8, -14.6), (653.2, -13.1), (676.6, -11.7)): W.pole(x, z, h.gy(x, z), .3, lamp=z < 0)
    x, z = 577.4, 22.6; y = h.gy(x, z); G.cbox((x, y + .8, z), (1.3, 1.6, .7), PL("#6d6a63")); W.fences.append([x, z, .7, round(y - 1, 2), round(y + 2, 2)])
    for u in (578, 597, 614, 632, 652, 671, 686): p = LL.interpolate(LL.project(Point(u, 31))); W.street_lamp(p.x, p.y + .9, PK(p.x, p.y + .9), math.pi / 2, 4.6, 1.2, "#1f2224")
    # ── 숲 ──
    hs = Polygon([(653, 37), (677, 37.6), (677, 52), (651, 51)]); fo = park.difference(hs.buffer(1.5)).intersection(unary_union([sbox(573, 0, 691, 100)])); w = [q for g in polys(fo) for q in h.scatter(g, 3.7, 31, 1.3)]
    for x, z in w:
        k = R.u(); d = LL.distance(Point(x, z)); h.tree(x, z, R.u(8.5, 12.5) if d > 3 else R.u(8, 11), "zelkova" if k < .62 else "maple" if False else "cherry" if k < .85 else "pine")
    for x, z in h.scatter(fo, 2.3, 77, .9): bush_mark(D, x, h.hf(x, z) + .12, z, R.u(.35, .75), "shrub", .75) if R.ch(.55) else None
    for x, z, q, k in ((586.4, 21.2, 7, "zelkova"), (573.5, 22.8, 7.5, "zelkova"), (569.4, 24.4, 8, "zelkova"), (579.4, 21.3, 7, "zelkova"), (588, 18.6, 6.4, "zelkova"), (622, 18.4, 3.0, "pine"), (609.8, -14.6, 9, "zelkova"), (607.2, -10.2, 9, "zelkova")): h.tree(x, z, q, k)
    houses(h, LL); return h

def houses(h, LL):
    W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; br = M("#d29a62", "brick"); br2 = M("#c08850", "brick"); wt = M("#dcdad4", "stucco")
    # ── 해운사: 살구빛 벽돌 세 층, 왼쪽 아래는 기둥만 세운 주차장, 긴 세로 창, 돌에 새긴 이름 ──
    p = gov(608, 12); r = ring_cw(p); y0 = h.gy(608, 20.2) + .1; ya = y0 + 2.75; yt = ya + 6.7
    for i in range(len(r)):
        fr, L, a, b = face(r, i); g_ = min(h.hf(*a), h.hf(*b)) - .5; so = fr.n[1] > .7 and L > 8; F.quad(a, b, g_, y0, M("#b5b0a5", "stucco"), 0, seed=3)
        if so:
            xm = -L / 2 + L * .52; F.quad(fr.uv(xm, 0), fr.uv(L / 2, 0), y0, ya, br, 0, seed=3); F.quad(fr.uv(-L / 2, -5), fr.uv(xm, -5), y0, ya, M("#8d8778", "stucco"), 0, seed=3); [fr.box(G, x_ - .22, x_ + .22, y0 - .3, ya, -.5, -.06, wt) for x_ in (-L / 2 + .3, (xm - L / 2) / 2, xm - .3)]; fr.quad(G, [(-L / 2, y0 + .02, 0), (xm, y0 + .02, 0), (xm, y0 + .02, -5), (-L / 2, y0 + .02, -5)], M("#8f8c85", "asph2")); fr.quad(G, [(-L / 2, ya - .02, -5), (xm, ya - .02, -5), (xm, ya - .02, 0), (-L / 2, ya - .02, 0)], wt); fr.box(G, -L / 2, L / 2, ya - .1, ya + .55, -.05, .12, wt)
            F.quad(a, b, ya + .4, yt, br, 0, seed=4); [win(h, fr, x_, ya + q, w_, 1.35, 2, "#2f4a3e") for x_, w_ in ((-L / 2 + 2.6, 2.6), (-L / 2 + 7.0, 2.4), (xm + 1.4, 1.8)) for q in (1.2, 4.3)]; F.quad(fr.uv(L / 2 - 3.9, .05), fr.uv(L / 2 - 2.2, .05), y0 + 1.2, yt - 1.4, M("#23493f", "plain"), "glass", cw=.6, ch=1.35, seed=6, sash="green"); fr.box(D, L / 2 - 6.0, L / 2 - 4.5, y0 + 2.1, y0 + 2.9, .02, .1, PL("#f0eee8")); W.sign(fr, L / 2 - 5.25, y0 + 2.5, .11, 1.4, .7, "해운사", ("#f0eee8", "#2a2320")); fr.box(D, -L / 2 + 3.0, xm + .8, ya + 2.95, ya + 3.2, .0, .7, wt)
        else: F.quad(a, b, y0, yt, br if L > 3 else br2, "home" if L > 4 else 0, cw=3.6, ch=3.15, seed=9 + i, sash="green")
        fr.box(G, -L / 2 - .1, L / 2 + .1, yt, yt + .5, -.3, .28, M("#6f4a38", "tiles"))
    cap(G, p, yt + .1, M("#e2e4e4", "stucco")); W.raster.append((np.array(p.exterior.coords), yt)); W.inside[len(W.raster) - 1] = y0
    x, z = 600.4, 20.9; y = h.gy(x, z); G.cbox((x, y + .2, z), (1.5, .4, .8), M("#9a968c", "stone")); q = [(-.55, 0), (.5, 0), (.62, .9), (.35, 2.1), (-.1, 2.35), (-.5, 1.7), (-.66, .8)]; pf = [V(x + a, y + .4 + b, z + .16) for a, b in q]; pb = [V(x + a, y + .4 + b, z - .16) for a, b in q]; cg = M("#77756f", "rock"); [G.tri(pf[0], pf[i], pf[i + 1], cg) or G.tri(pb[0], pb[i + 1], pb[i], cg) for i in range(1, 6)]; [G.quad(pf[i], pb[i], pb[(i + 1) % 7], pf[(i + 1) % 7], cg) for i in range(7)]; W.sign(Fr((x, z), np.array([1., 0.]), np.array([0., 1.])), 0, y + 1.6, .175, .5, 1.5, "海雲寺", ("#77756f", "#1f1f1e"), vertical=True, bare=True)
    h.rail([(609.4, 20.4), (617.8, 21.0), (618.3, 18.9)], .95, "#1f2122", 1.5, 1, .04, pick=.22)
    # ── 길가 낮은 집: 흰 벽, 슬레이트, 줄무늬 셔터 ──
    for q, k, w, rf in (((621, 18.7), 5, "#dcd9d0", "#5f6467"), ((628.4, 19.4), 6, "#d9d5ca", "#7d7a74"), ((633.8, 20.1), 7, "#cfcabd", "#8c8b86")):
        p = gov(*q); r = ring_cw(p); y0 = max(h.gy(*c) for c in r) + .02 if False else h.gy(q[0], q[1] + 2.6) + .06; yt = y0 + 2.5
        for i in range(len(r)): fr, L, a, b = face(r, i); so = fr.n[1] > .7 and L > 2.5; F.quad(a, b, min(h.hf(*a), h.hf(*b)) - .5, yt, M(w, "stucco"), 0, seed=k); so and F.quad(fr.uv(-L / 2 + .5, .04), fr.uv(min(L / 2 - .5, -L / 2 + 3.6), .04), y0 + .05, y0 + 2.15, M(("#d8b98a", "#8fb0b8", "#c98a6a")[k - 5], "plain"), "shutter" if k != 5 else "door", n=1, ch=2.1, seed=k, sash="white")
        cap(G, p.buffer(.28, join_style=2), yt + .12, M(rf, "tiles")); W._band(F, p.buffer(.28, join_style=2), yt - .02, yt + .12, M(rf, "stucco")); W.raster.append((np.array(p.exterior.coords), yt)); W.inside[len(W.raster) - 1] = y0
    # ── 빌라 네 채(위성사진의 지붕 자리) ──
    rb = dict(m="brick", win="punched", sash="white", roof="flat", x={"balc": 1, "gril": "#d9dcdc"})
    for q, w, rc, fr_, y_ in (([(655.1, -11.0), (664.7, -10.8), (664.5, .2), (655.0, 0)], "#7c3a2e", "#3f9a72", [], None), ([(668.4, -10.4), (677.5, -10.2), (677.6, 1.3), (668.4, 1.2)], "#8a3f33", "#3f9a72", [], None), ([(654.2, 4.0), (663.4, 3.8), (663.4, 16.4), (653.8, 16.2)], "#8a4234", "#e3e7ea", [], None), ([(667.4, 5.0), (676.6, 5.2), (676.4, 17.2), (667.0, 17.0)], "#8a4234", "#e3e7ea", [], None)): put(h, Polygon(q), "villa", 3 if q[0][1] < 0 else 2, dict(w=w, rc=rc, **rb), fr_, y0=float(h.hf(*np.mean(q, 0))) + .15, year=1992, struct="벽돌구조")
    # 자유공원로42번길 남쪽: 꽃을 그린 흰 담
    a, b = (652.6, -12.35), (681.6, -10.95); L = LineString([a, b]); yy = lambda q: 29.0 - 2.55 * q / L.length; h.wall([a, b], yy, M("#f4f1e9", "stucco"), th=.3, side=-1, capc="#b7b2a6", caph=.1); t = np.array([b[0] - a[0], b[1] - a[1]]) / L.length; fr = Fr(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), -t, np.array([t[1], -t[0]]))
    for k in range(17):
        u = -L.length / 2 + 1 + k * 1.7; q = fr.uv(u, 0); y = h.gy(q[0], q[1] - .6) + .7 + .5 * math.sin(k * 2.4) ** 2; c = PL(("#efc94a", "#f2dfa0", "#e9b93a")[k % 3])
        for j in range(6): an = j * 1.047 + k; ca, sa = math.cos(an), math.sin(an); s_ = .26 + .06 * (k % 3); D.tri(fr.p(u, y, .02), fr.p(u + s_ * math.cos(an - .28), y + s_ * math.sin(an - .28), .02), fr.p(u + s_ * math.cos(an + .28), y + s_ * math.sin(an + .28), .02), c)
    # 북쪽: 굽은 벽돌담
    h.wall([(619.4, -22.6), (621.6, -20.9), (625.0, -20.0), (630, -19.55), (645, -18.3), (663.8, -16.95)], lambda q: h.gy(*LineString([(619.4, -22.6), (621.6, -20.9), (625.0, -20.0), (630, -19.55), (645, -18.3), (663.8, -16.95)]).interpolate(q).coords[0]) + 1.55, M("#9c5238", "brick"), th=.2, side=1, capc="#8a4630", caph=.08)
    # 제물포고 옛 교문 기둥
    for x, z, w in ((610.4, -21.2, .9), (610.9, -24.6, .9)): y = h.gy(x, z); G.cbox((x, y + 1.35, z), (w, 2.7, w), M("#a9a59a", "stone")); G.cbox((x, y + 2.78, z), (w + .16, .16, w + .16), M("#b9b5aa", "stone")); W.fences.append([x, z, .6, round(y - 1, 2), round(y + 3, 2)])
    G.cbox((610.65, h.gy(610.6, -23) + 2.55, -22.9), (.5, .42, 3.4), M("#b1ada2", "stone")); W.sign(Fr((610.4, -21.2), np.array([0., -1.]), np.array([1., 0.])), 0, h.gy(610.4, -21.2) + 1.5, .47, .4, 1.8, "제물포고등학교", ("#2a2a28", "#e9e2cc"), vertical=True)
    # ── 나머지: 자료대로 ──
    auto(h, skip=[(608, 12), (621, 18.7), (628.4, 19.4), (633.8, 20.1), (640, 16), (641, 9), (647, 11), (690, -34), (611, 72), (584, 67), (601, 70)], roofs={(633, -3): "#4f9a78", (645, -1.5): "#4f9a78", (645, -10): "#d9dcda", (623, -9): "#8f8f8b", (617, 1): "#4a4d50", (629.6, 10): "#4f9a78", (624.8, 5.5): "#4f9a78", (664, 45): "#a9aeb2", (686, 8): "#6f9a5a", (688, -4): "#6a7076", (684, 18): "#dfe2e2"},
         looks={(633, -3): dict(w="#6f3a2e", m="brick", win="punched", sash="white", roof="flat", k="shop", x={"shut": 1}, fl=2), (623, -9): dict(w="#7a3f32", m="brick", win="punched", sash="white", roof="flat", k="shop", x={"shut": 1}, fl=2), (645, -10): dict(w="#e8e2da", m="stucco", win="strip", sash="silver", roof="flat", fl=2), (664, 45): dict(w="#b9b2a4", m="stucco", win="strip", sash="dark", roof="flat", fl=2, k="house2", x={"rail": "#2a2c2e"}), (688, -4): dict(w="#8a4636", m="brick", win="punched", sash="white", roof="flat", fl=2), (645, -1.5): dict(w="#8f4a3a", m="brick", win="punched", sash="brown", roof="flat", fl=2)})
