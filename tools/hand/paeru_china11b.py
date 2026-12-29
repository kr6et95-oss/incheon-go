"""구역 C11 의 동쪽: 선린문 앞 자유공원서로 — 붉은 육각 돌길, 초한지 벽화담, 벽돌 카페(캐슬)와 흑백사진관. (2026-12-29)

자리와 높이는 거리사진 넷(카카오, 2025년 7월)을 짝맞춤해 셈하고 위성사진으로 맞췄어요.
새로 그린 것: 벽화(실제 그림을 옮기지 않고 전에 새로 그린 초한지 그림을 같은 자리·크기로), 가게 앞 사진판. 비운 것: 읽히지 않는 글씨, 전화번호, 세워 둔 차.
어림한 것: 건물 뒤쪽과 옥상, 울타리 북쪽의 내리막."""
from cnkit import *
from figures import sphere
from chinatown_sights import uv as art_uv
from paeru_china4 import face_
from paeru_china6 import wtext
from paeru_china9 import LR, wallp, pane, arcq
from paeru_jayu1 import fence_
from paeru_jayu2 import tw
KA, DN, DW = np.array([217.4, -37.9]), np.array([-.3511, -.9363]), np.array([-.9363, .3511])
P = lambda s, o=0.: tuple(KA + DN * s + DW * o)
P1, WD = np.array([225.9, -35.55]), np.array([-.3805, -.9248]); WN = np.array([-.9248, .3805])        # 벽화담: 남쪽 끝, 북쪽 방향, 길 쪽
Q = lambda s, o=0.: tuple(P1 + WD * s + WN * o)
N0, S0, S1, S2, S3 = (229.0, -32.95), (229.3, -26.4), (228.95, -23.7), (226.5, -21.2), (222.6, -18.35)
END = 21.6                                                                      # 여기까지 걸어요
# 길 터: 경계석(서) ~ 벽화담(동)
ROAD = [(219.4, -34.7), (218.55, -34.95), (218.45, -35.3), P(0), P(END + .1), Q(24.9), Q(0), N0, (229.35, -32.4), (229.35, -26.4), S0, S1, S2, S3, (221.4, -16.9), (216.6, -19.5), (218.2, -20.2), (219.4, -22.5)]
RH = [[219.6, -34.5, 35.47], [222, -34.8, 35.33], [226, -34.9, 35.3], [228.6, -32.8, 35.45], [229.2, -28, 35.56], [226, -28, 35.53], [222.3, -28.5, 35.5], [222.3, -23, 35.49], [226, -24, 35.46], [228.6, -24.2, 35.46], [222.5, -20.5, 35.36], [226, -21.2, 35.36], [219.3, -22, 35.42], [218.4, -20.6, 35.3], [221.6, -17.4, 35.12], [223, -18.7, 35.2],
      [218.5, -35.4, 35.24], [217.4, -37.9, 35.08], [215.3, -43.6, 35.0], [213.2, -49.2, 34.97], [210.3, -57, 34.9], [209.8, -58.2, 34.88], [224.4, -39, 35.12], [222.4, -44, 35.02], [220.4, -49, 34.99], [218, -54.6, 34.94], [216.5, -58.4, 34.9]]
RAMP = [P(END + .1), P(33.0), Q(35.6), Q(24.9)]
BAND = [(218.45, -35.3), (218.55, -34.95), (217.3, -34.3), (215.6, -34.6), P(-.8, 1.9), P(END, 1.9), P(END), P(0)]        # 경계석 안쪽(카페 앞 마당·좁은 보도)
rh = lambda x, z: float(np.average([q[2] for q in RH], weights=[1 / ((q[0] - x) ** 2 + (q[1] - z) ** 2 + .3) ** 2 for q in RH]))

def ground(h):
    """길과 보도의 높이, 바닥 겉모습"""
    Pg = lambda q: Polygon(q).buffer(0)
    dk1 = h.level(Pg([P(6.25, .35), P(6.25, .8), P(7.1, .8), P(7.1, .35)]), 35.32, fit=False); dk2 = h.level(Pg([P(6.25, .8), P(6.25, 1.7), P(9.85, 1.7), P(9.85, .35), P(7.1, .35), P(7.1, .8)]), 35.5, fit=False)
    pv = h.level(Pg(BAND), [[*P(s, o), rh(*P(s, 0)) + .12] for s in (-2.6, 0, 5, 10, 15, 21) for o in (0, 1.8)], fit=False); rd = h.level(Pg(ROAD), RH, fit=False)
    rp = h.level(Pg(RAMP), [[*P(END, 0), 34.88], [*Q(24.9), 34.9], [*P(33, 0), 31.2], [*Q(35.6), 31.2]], fit=False)
    h.add("walk", dk1, col="#3f2620", mat="hwood", lift=.0, on=dk1); h.add("walk", dk2, col="#3f2620", mat="hwood", lift=.0, on=dk2)
    h.add("conc", pv, col="#a8a59d", lift=.0, on=pv)
    slab = sbox(219.4, -34.7, 222.2, -22.5); h.add("walk", slab, col="#c9c8c3", mat="slab", lift=.02, on=rd)
    tri = Pg([(218.45, -34.7), (222.2, -34.7), P(.35, -.05), P(0), (218.45, -35.3)]); h.add("road", tri, col="#8f8d88", lift=.0, on=rd)
    gut = Pg([P(-.1, -.38), P(-.1), P(END), P(END, -.38)]); h.add("conc", gut, col="#8d8a83", lift=.0, on=rd)
    egu = Pg([Q(24.9), Q(24.9, .86), Q(.4, .86), (228.2, -32.2), N0, Q(0)]); h.add("conc", egu, col="#aaa497", lift=.0, on=rd)
    sgu = Pg([S0, S1, S2, S3, (222.0, -17.6), (221.0, -18.6), (222.6, -20.0), (222.2, -22.5), (225.0, -22.2), (227.0, -22.9), (228.2, -24.1), (228.45, -26.4)]); s2 = Pg([(219.4, -22.5), (222.2, -22.5), (222.6, -20.0), (221.0, -18.6), (222.0, -17.6), (221.4, -16.9), (216.6, -19.5), (218.2, -20.2)]); h.add("road", unary_union([sgu, s2]), col="#8b8985", lift=.0, on=rd)
    stp = Pg([Q(8.4, .86), Q(24.9, .86), Q(24.9, 2.3), Q(8.4, 2.3)]); h.add("road", stp, col="#96463c", lift=.0, on=rd)
    h.add("red", rd, col="#8c423c", mat="rtile", lift=.0, on=rd); h.add("red", rp, col="#8c423c", mat="rtile", lift=.0, on=rp)
    h.walls += [LineString([Q(24.9, -.1), Q(0, -.1), N0]), LineString([S0, S1, S2, S3]), LineString([P(6.25, .35), P(9.85, .35), P(9.85, 1.2)])]      # 벽화담과 나무 마루는 따로 세우니 저절로 생기는 옹벽·난간은 두지 않아요
    return rd

def marks(h):
    """길 글씨와 줄: 흰 빗금선, 닳은 화살표, 과속턱, 노란 두 줄, 노란 '주차금지', 붉은 테 두른 30"""
    wl, yl = "#e3e1da", "#dcb23a"; pt = lambda g, c, l=.014: h.paint(g, c, lift=l, trim=False)
    pt(LineString([P(.35, -.05), (222.1, -34.85)]).buffer(.075, cap_style=2), wl)
    A, B, C, E = (np.array(q) for q in ((217.5, -39.7), (216.2, -42.85), (220.95, -44.6), (222.15, -41.25))); n = 11; L = lambda t: A + (E - A) * t; R = lambda t: B + (C - B) * t
    pt(Polygon([A, B, C, E]), "#d6d8d8", .02); [pt(Polygon([L((i + .02) / n), R((i + .02) / n), R((i + .98) / n), L((i + .98) / n)]), "#d8b440", .024) for i in range(0, n, 2)]
    [pt(LineString([Q(.5, o), Q(24.7, o)]).buffer(.05, cap_style=2), yl) for o in (.93, 1.1)]
    for t, s in (("지", 11.6), ("금", 15.0), ("차", 18.6), ("주", 22.1)): ftext(h, Q(s, 1.68), tuple(WD), t, .82, 2.1, yl, lift=.016)
    # 닳은 화살표: 남쪽을 가리키는 흰 화살의 남은 조각들
    rg = np.random.default_rng(5); k = "#cfcdc7"
    for z in np.arange(-31.0, -28.5, .17): pt(sbox(224.42 + rg.uniform(-.03, .03), z, 224.5 + rg.uniform(.0, .07), z + rg.uniform(.05, .11)), k)
    hd = Polygon([(224.35, -28.5), (223.75, -28.1), (223.62, -27.5), (223.9, -26.35), (224.25, -27.1), (224.3, -27.8)]); holes = unary_union([Point(rg.uniform(223.6, 224.4), rg.uniform(-28.5, -26.4)).buffer(rg.uniform(.03, .09), 2) for _ in range(26)]); pt(hd.difference(holes), k)
    c = (222.4, -20.95); up = np.array([-.72, .69]); r = Point(*c).buffer(.86, 14); pt(r, "#b5483f"); pt(Point(*c).buffer(.72, 14), "#d9d7d0", .017); ftext(h, c, tuple(up), "30", .95, .62, "#4a4846", lift=.02)
    for (x, z), a, w, d in ((P(2.1, -.2), DN, .62, .3), (P(8.3, -.2), DN, .62, .3), ((228.4, -29.2), (.35, .94), 1.1, .26), ((229.0, -27.9), (.35, .94), .7, .34)):            # 빗물받이
        a = np.array(a, float); a /= np.hypot(*a); q = np.array([-a[1], a[0]]); o = np.array([x, z]); bq = lambda u0, u1, v0, v1: Polygon([o + a * u + q * v for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]); pt(bq(-w / 2, w / 2, -d / 2, d / 2), "#b9b7b1"); [pt(bq(u - .022, u + .022, v - d * .19, v + d * .19), "#33322f", .017) for u in np.arange(-w / 2 + .06, w / 2 - .03, .085) for v in (-d * .22, d * .22)]
    pt(Point(225.35, -30.5).buffer(.33, 10), "#6f4a44"); pt(Point(225.35, -30.5).buffer(.26, 10), "#7d544c", .017)

RT, CR = "#c8452e", "#bf1330"
def cpic(h, fr, x0, x1, y0, y1, k, strip=.3, side=1):
    """벽화 한 점(새로 그린 초한지 그림)과 세로 글줄 띠. side=1: 띠가 오른쪽"""
    D = h.W.D; fr.box(D, x0, x1, y0, y1, .0, .03, PL("#eceae3"), skip="b"); a, b = (x0, x1 - strip) if side > 0 else (x0 + strip, x1); s0, s1 = (x1 - strip, x1) if side > 0 else (x0, x0 + strip)
    if strip:
        fr.box(D, s0 + .02, s1 - .02, y1 - .13, y1 - .02, .03, .034, PL("#e2cf5a"), skip="b"); m = max(2, int((strip - .04) / .06)); [fr.box(D, u - .011, u + .011, y0 + .06 + .12 * ((i * 7) % 3), y1 - .18, .03, .033, PL("#96938c"), skip="b") for i, u in enumerate(np.linspace(s0 + .05, s1 - .05, m))]
    pw, ph = b - a - .03, y1 - y0 - .03; u = art_uv("chu", k % 12); want = pw / ph; asp = 1.129; du, dv = u[2] - u[0], u[3] - u[1]
    if want > asp: f = asp / want; o = (.55, .8, .35)[(k // 12) % 3] * (1 - f); u = [u[0], u[1] + dv * o, u[2], u[1] + dv * (o + f)]
    else: f = want / asp; o = (.5, .25, .75)[(k // 12) % 3] * (1 - f); u = [u[0] + du * o, u[1], u[0] + du * (o + f), u[3]]
    if (k // 12) % 2: u = [u[2], u[1], u[0], u[3]]
    q = fr.p((a + b) / 2, (y0 + y1) / 2, .042); h.W.signs.append(dict(art="chu", uv=[round(float(v), 4) for v in u], at=[round(float(v), 3) for v in q], yaw=round(fr.face(), 4), w=round(pw, 2), h=round(ph, 2)))
def mwall(h, A, B, ye, items, y0=None, ends=(1, 1), roof="#c4953f", tip="#d9b05c"):
    """벽화담 한 칸. A·B: 마주 본 사람의 왼쪽·오른쪽 끝, ye: 처마 밑 높이. items 의 x 는 왼쪽 끝에서"""
    G, D = h.W.G, h.W.D; A, B = np.array(A, float), np.array(B, float); L = float(np.hypot(*(B - A))); t = (B - A) / L; n = np.array([-t[1], t[0]]); fr = Fr(A, t, n); g = min(h.gy(*fr.uv(u, .35)) for u in (.1, L / 2, L - .1)); tl = M(RT, "spanel"); red = PL(CR)
    fr.box(G, 0, L, g - 2.2, ye + .12, -.3, .0, tl, skip=""); fr.box(D, .12, L - .12, g - .3, g + .16, .0, .02, M("#7a4030", "tile"), skip="b"); fr.box(D, .1, L - .1, g + .16, g + .29, .0, .09, red, skip="b"); fr.box(D, .1, L - .1, ye - .1, ye + .1, .0, .06, red, skip="b")
    [fr.box(G, *q, g - .3, ye + .1, .0, .11, red, skip="b") for q, e in (((.0, .17), ends[0]), ((L - .17, L), ends[1])) if e]
    fc = Fr((A + B) / 2, t, n); w = L / 2 + .02; GR_ = "#2f5f4c"; pent(h, fc, -w, w, ye + .14, .78, .44, roof, under=GR_, lift=.03, ends=tip, z=.0); fc.quad(G, [(w, ye + .2, -.62), (-w, ye + .2, -.62), (-w, ye + .58, .0), (w, ye + .58, .0)], TILE_(roof)); [fc.quad(G, [(e, ye + .02, -.5), (e, ye + .02, .0), (e, ye + .55, .0), (e, ye + .17, -.55)][::s], PL(GR_)) for e, s in ((-w, 1), (w, -1))]
    [D.beam(fc.p(u, ye + .0, .7), fc.p(u, ye + .2, .03), .07, .09, PL("#b5392c")) for u in np.arange(-w + .3, w - .1, .62)]; cl = [PL(c) for c in ("#3f6fb0", "#d9a23a", "#d8d2c0")]
    for i, u in enumerate(np.arange(-w + .61, w - .3, .62)): [D.beam(fc.p(u + a, ye + .02 + .2 * (1 - v / .7), v), fc.p(u + b, ye + .02 + .2 * (1 - v2 / .7), v2), .05, .02, cl[j]) for j, (a, v, b, v2) in enumerate(((-.12, .42, .1, .46), (-.08, .34, .13, .36), (-.1, .5, .06, .53)))]        # 처마 밑 구름무늬
    for s, e in ((1, -w), (-1, w)):
        fc.box(G, *sorted((e, e + s * .24)), ye + .58, ye + .84, -.12, .14, M(roof, "stucco"), skip=""); [D.beam(fc.p(e + s * a, ye + y, .0), fc.p(e + s * b, ye + y2, .0), .1, .1, PL(roof)) for a, y, b, y2 in ((.12, .8, -.02, 1.06), (.3, .74, .24, .98))]
    for it in items:
        if it[0] == "p": cpic(h, fr, it[1], it[2], g + it[3], g + it[4], it[5], *(it[6:]))
        else: face_(h, fr, it[1], g + it[2], it[3], w=it[4], hh=it[5], z=.0)
    fence_(h, fr.uv(0, .02), fr.uv(L, .02), g - .8, ye); W = h.W; q = [fr.uv(0, 0), fr.uv(L, 0), fr.uv(L, -.3), fr.uv(0, -.3)]; W.raster.append((np.array(q, float), ye)); W.inside[len(W.raster) - 1] = g + .5
def murals(h):
    n = 0
    for i in range(4):                                                          # 북쪽 긴 담: 6.3 m 칸
        a, b = 6.3 * i, min(6.3 * (i + 1), 24.9); L = b - a; X = lambda s: L - s; it = []
        for r, (y0, y1) in enumerate(((2.12, 3.42), (.48, 1.8))):
            it.append(("p", X(2.9), X(.62), y0, y1, n, .32, 1)); n += 5
            if L > 4: it.append(("f", X(3.55), (y0 + y1) / 2, n % 8, .6, 1.0))
            if L > 6: it.append(("p", X(6.05), X(4.12), y0, y1, n, .24, 1)); n += 5
        mwall(h, Q(b), Q(a), 38.75, it, roof="#c4953f" if i < 1 else "#d6a03a")
    mwall(h, P1, N0, 38.75, [("p", .45, 2.44, 2.12, 3.42, 3, .16), ("p", .45, 2.44, .42, 1.72, 14, .16), ("f", 2.72, 2.72, 2, .44, .86), ("f", 2.72, 1.05, 5, .44, .86), ("p", 3.12, 3.58, 2.12, 3.4, 8, .0), ("p", 3.12, 3.58, .42, 1.7, 16, .0)])
    mwall(h, S0, S1, 39.2, [("p", .35, 2.3, 2.1, 3.42, 9, .22), ("p", .4, 2.35, .55, 1.86, 0, .24)], roof="#a98650", tip="#c6a66c"); mwall(h, S1, S2, 39.2, [("p", .42, 2.5, 2.05, 3.42, 18, .0), ("p", .47, 2.62, .5, 1.72, 11, .22)], roof="#a98650", tip="#c6a66c"); mwall(h, S2, S3, 38.1, [("p", .25, 2.3, .72, 2.1, 7, .3), ("f", 2.55, 2.0, 1, .4, .72), ("f", 2.55, 1.1, 6, .4, .72), ("p", 2.86, 4.15, .7, 2.2, 13, .2)], roof="#a98650", tip="#c6a66c")
def eastside(h):
    """담 밑의 콘크리트 턱, 붉은 굽은 막대, 붉은 등과 갈색 길 안내판, 검은 이정표, 볼록거울, 은빛 굽은 봉"""
    G, D, W = h.W.G, h.W.D, h.W; rd = PL("#c2182c"); cn = M("#b3aea3", "stone")
    for s in np.arange(7.2, 24.2, 2.0):
        a, b = Q(s, .5), Q(min(s + 1.96, 24.6), .5); y = h.gy(*a); D.beam(V(a[0], y + .09, a[1]), V(b[0], h.gy(*b) + .09, b[1]), .2, .18, cn)
    for s in np.arange(5.4, 24.4, 2.3): p, q = Q(s, .72), Q(s, .98); y = h.gy(*p); D.beam(V(p[0], y - .1, p[1]), V(p[0], y + .52, p[1]), .1, .1, rd); D.beam(V(p[0], y + .5, p[1]), V((p[0] + q[0]) / 2, y + .6, (p[1] + q[1]) / 2), .1, .1, rd); D.beam(V((p[0] + q[0]) / 2, y + .6, (p[1] + q[1]) / 2), V(q[0], y + .58, q[1]), .1, .1, rd); W.fences.append([round(p[0], 2), round(p[1], 2), .1, round(y - .4, 2), round(y + .9, 2)])
    x, z = Q(19.4, .62); g = h.gy(x, z); cone_(G, x, z, g - .1, .1, .07, .5, rd, n=8); cone_(G, x, z, g + .4, .055, .045, 3.5, rd, n=8); lk = PL("#2b2826"); D.cbox((x, g + 4.0, z), (.3, .06, .3), lk); D.cbox((x, g + 4.24, z), (.24, .42, .24), PL("#efe0b2")); [D.beam(V(x + a * .13, g + 4.02, z + b * .13), V(x + a * .13, g + 4.46, z + b * .13), .03, .03, rd) for a in (-1, 1) for b in (-1, 1)]; cone_(D, x, z, g + 4.45, .24, .03, .2, rd, n=4); W.fences.append([round(x, 2), round(z, 2), .16, round(g - .4, 2), round(g + 3, 2)])
    f = Fr(tuple(np.array([x, z]) + WN * .62), WN * -1, -WD); br = PL("#4f3323"); f.box(D, -.56, .56, g + 3.0, g + 3.75, -.03, .03, br, skip=""); D.beam(V(x, g + 3.7, z), V(*(lambda p: (p[0], g + 3.7, p[1]))(f.uv(-.5, 0))), .05, .05, rd); W.sign(f, 0, g + 3.56, .042, 1.0, .19, "송월동 동화마을", ("#4f3323", "#f3efe4"), bare=True); W.sign(f, 0, g + 3.4, .042, .92, .09, "Songwol-dong Fairy Tale Village", ("#4f3323", "#e4dfd0"), bare=True); W.sign(f, .1, g + 3.17, .042, .72, .17, "차량진입가능", ("#4f3323", "#f0c63a"), bare=True); D.tri(f.p(-.46, g + 3.1, .035), f.p(-.32, g + 3.1, .035), f.p(-.39, g + 3.26, .035), PL("#f0c63a"))
    # 검은 이정표(읽히는 이름만)
    x, z = 228.72, -31.75; g = h.gy(x, z); bk = PL("#1d1e20"); cone_(G, x, z, g - .1, .07, .06, 3.1, bk, n=8); D.cbox((x, g + 3.08, z), (.14, .2, .14), PL("#d9a52a")); W.fences.append([x, z, .14, round(g - .4, 2), round(g + 3, 2)])
    for j, (y, a, t_) in enumerate(((2.72, WD, "송월동 동화마을"), (2.5, (-1., 0.), "인천차이나타운"), (2.76, (.3, .95), ""), (2.56, (.3, .95), "1883 시간여행길"), (2.36, (.3, .95), ""), (2.66, (.94, -.35), ""), (2.44, (.94, -.35), ""))):
        a = np.array(a, float); a /= np.hypot(*a); c = np.array([x, z]) + a * .52
        for s in (1, -1):
            q = Fr(tuple(c), a * s, np.array([-a[1], a[0]]) * s); s > 0 and q.box(D, -.42, .42, g + y - .08, g + y + .08, -.018, .018, bk, skip=""); t_ and W.sign(q, -.04 * s, g + y, .026, .66, .1, t_, ("#1d1e20", "#e9e7e0"), bare=True)
        e = np.array([x, z]) + a * .94; n_ = np.array([-a[1], a[0]]); [D.beam(V(e[0], g + y + s * .08, e[1]), V(e[0] + a[0] * .09, g + y, e[1] + a[1] * .09), .036, .03, bk) for s in (-1, 1)]
    x, z = 229.0, -26.62; g = h.gy(x, z); cone_(G, x, z, g - .1, .045, .045, 2.55, PL("#c2502c"), n=8); f = Fr((x, z), np.array([.0, 1.]), np.array([-1., 0.])); W.disc(D, f, 0, g + 2.2, .06, .44, PL("#c9552e"), 20); W.disc(D, f, 0, g + 2.2, .085, .38, PL("#8fa0a6"), 20); f.box(D, -.22, .22, g + 1.5, g + 1.62, .04, .06, PL("#e6e4dc"), skip="b"); W.fences.append([x, z, .12, round(g - .4, 2), round(g + 2, 2)])
    h.hoop((221.95, -34.3), (221.45, -34.3), .72, "#d3d6d8", .08); h.hoop((221.95, -22.85), (221.45, -22.85), .72, "#d3d6d8", .08)

BK = M("#9a6450", "brick")
def cafe(h):
    """캐슬 카페(3층)와 흑백사진관(2층): 능소화 덩굴, 활꼴 창, 모서리의 둥근 유리창과 둥근 계단, 나무 울, 벽돌 현관, 철난간 옥상"""
    G, D, W, F = h.W.G, h.W.D, h.W, h.W.F; dk, gl, tm = PL("#1b1c1e"), "#25383a", "#2a2624"; A = P(-.6, 1.7); B = (214.8, -35.1); T3, T2 = 44.0, 41.75
    wallp(h, [A, B, (212.4, -35.8), (211.4, -37.5), (206.9, -37.8), P(6.2, 9.0), P(6.2, 1.7)], 29, T3, BK, "#7f8a86"); wallp(h, [P(6.2, 1.7), P(6.2, 8.6), P(20.7, 8.6), P(20.7, 1.28), P(12.0, 1.28), P(12.0, 1.7)], 29, T2, BK, "#6f8a62")
    n = -DW; f = LR(P(-.6, 1.7), n); X = lambda s: s + .6                          # 앞벽: 왼쪽 끝(남) → 북쪽
    pn = lambda f_, a, b, y0, y1, k=1, c=gl, fr_=tm: pane(h, f_, a, b, y0, y1, k, c, "black", .02, fr_)
    for a, b, y0, y1 in ((-.25, .7, 42.0, 43.2), (2.35, 2.87, 42.45, 43.2), (3.47, 3.96, 42.1, 43.2), (4.57, 5.02, 41.9, 43.2), (-.35, .6, 39.1, 40.62), (2.05, 2.74, 39.02, 40.6), (3.45, 3.95, 39.1, 40.6), (4.55, 5.0, 39.1, 40.6), (3.03, 3.62, 36.12, 37.68), (4.1, 4.7, 36.12, 37.68)): pn(f, X(a), X(b), y0, y1)
    xc = X(0); w = .46; ys = 37.5; pn(f, xc - w, xc + w, 36.06, ys); N_ = 10; [G.tri(f.p(xc, ys, .035), f.p(xc + w * math.cos(a), ys + w * math.sin(a), .035), f.p(xc + w * math.cos(b), ys + w * math.sin(b), .035), PL("#33474c")) for a, b in zip(np.linspace(0, math.pi, N_ + 1), np.linspace(0, math.pi, N_ + 1)[1:])]; arcq(D, f, xc, ys, w, w + .06, 0, math.pi, .07, .07, PL(tm)); arcq(D, f, xc, ys, w + .06, w + .3, 0, math.pi, .05, .05, M("#a8705a", "brick"))
    for y in (38.75, 41.6, 43.55): f.box(D, 0, X(6.2), y, y + .1, .0, .05, M("#8a5644", "brick"), skip="b")                       # 벽돌 띠
    for u in (.12, X(1.05)): f.box(D, u - .06, u + .06, 35.1, T3 - .3, .0, .06, M("#a46d58", "brick"), skip="b")
    f.box(G, -.05, X(6.2) + .03, T3, T3 + .16, -.3, .1, M("#8a5644", "brick"), skip="b"); f.box(D, .1, X(4.4), T3 + .16, T3 + .3, -.05, .14, PL("#3fae86"), skip="b"); wtext(D, f, X(2.3), T3 + .85, .12, 3.7, 1.05, "Castle", "#c4383a", d=.1); [D.beam(f.p(X(s), T3 + .1, .05), f.p(X(s), T3 + .5, .05), .04, .04, dk) for s in (.6, 1.8, 3.0, 4.0)]
    # 벽의 사진판(그림은 새로 만든 무늬)
    f.box(D, X(1.92), X(2.45), 36.12, 37.75, .0, .06, PL("#2a2320"), skip="b"); [f.box(D, X(2.0), X(2.37), y0, y1, .06, .066, PL(c), skip="b") for y0, y1, c in ((37.2, 37.66, "#8a7350"), (36.86, 37.1, "#e6e0d2"), (36.52, 36.76, "#6b3f2c"), (36.2, 36.42, "#e6e0d2"))]
    f.box(D, X(4.92), X(5.6), 35.78, 37.55, .0, .05, PL("#eceae6"), skip="b"); f.box(D, X(4.97), X(5.55), 37.0, 37.45, .05, .055, PL("#8d9296"), skip="b"); [f.box(D, X(4.99) + .19 * i, X(4.99) + .19 * i + .16, 36.1 + .3 * j, 36.36 + .3 * j, .05, .055, PL("#5f6367"), skip="b") for i in range(3) for j in range(2)]
    # 튀어나온 둥근 간판
    q = Fr(f.uv(X(-.38), .55), -DW, -DN); [W.disc(D, Fr(q.o, q.t * s, q.n * s), 0, 38.62, .07, .44, PL("#c9a54a"), 24) for s in (1, -1)]; [W.disc(D, Fr(q.o, q.t * s, q.n * s), 0, 38.62, .085, .4, PL("#ece9df"), 24) for s in (1, -1)]; [(wtext(D, Fr(q.o, q.t * s, q.n * s), 0, 38.82, .09, .3, .12, "Cafe", "#35322f"), wtext(D, Fr(q.o, q.t * s, q.n * s), 0, 38.58, .09, .56, .26, "캐슬", "#23324f")) for s in (1, -1)]; D.beam(f.p(X(-.38), 38.62, .0), f.p(X(-.38), 38.62, .2), .05, .05, dk)
    # 능소화 덩굴
    rg = np.random.default_rng(7)
    for _ in range(120):
        u, y = X(rg.normal(4.0, .72)), rg.uniform(38.0, 42.9); 1.3 < u - .6 < 5.9 and bush_mark(D, *(lambda p: (p[0], y, p[1]))(f.uv(u, .1)), rg.uniform(.22, .4), "shrub", .7)
    for _ in range(26): u, y = X(rg.uniform(2.4, 5.4)), rg.uniform(38.4, 42.4); sphere(D, *f.p(u, y, rg.uniform(.38, .5)), .06, PL("#e0702a"), seg=6, rings=4)
    [D.beam(f.p(X(a), y0, .06), f.p(X(b), y1, .06), .06, .06, PL("#5b4636")) for a, y0, b, y1 in ((3.85, 35.1, 3.8, 36.9), (3.8, 36.9, 3.95, 38.6), (3.95, 38.6, 3.6, 40.4))]
    # 모서리: 활꼴 유리문, 둥근 계단, 두 층 높이 둥근 유리창
    ln = np.array(A) - np.array(B); Lc = float(np.hypot(*ln)); tc = ln / Lc; nc = np.array([-tc[1], tc[0]]); c = Fr(B, tc, nc); m = Lc / 2; pn(c, m - .72, m + .72, 35.78, 37.35, 2, "#1f2728"); [G.tri(c.p(m, 37.35, .035), c.p(m + .72 * math.cos(a), 37.35 + .62 * math.sin(a), .035), c.p(m + .72 * math.cos(b), 37.35 + .62 * math.sin(b), .035), PL("#222b2c")) for a, b in zip(np.linspace(0, math.pi, 11), np.linspace(0, math.pi, 11)[1:])]; arcq(D, c, m, 37.3, .74, .98, 0, math.pi, .06, .06, M("#a8705a", "brick")); c.box(D, m - .02, m + .02, 35.8, 37.9, .03, .06, dk, skip="b"); [D.beam(c.p(m + s * .1, 36.5, .08), c.p(m + s * .1, 37.0, .08), .03, .03, PL("#c9a54a")) for s in (-1, 1)]
    r0, th = .86, np.linspace(0, math.pi, 13); ring = [(m + r0 * math.cos(a), .52 * math.sin(a)) for a in th][::-1]
    for y0, y1, mt in ((38.62, 38.9, M("#a8604a", "brick")), (38.9, 41.1, PL("#4d8790")), (41.1, 41.2, PL("#33464a")), (41.2, 43.5, PL("#5b97a0")), (43.5, 43.75, M("#8a5644", "brick"))):
        for (u0, v0), (u1, v1) in zip(ring, ring[1:]): G.quad(c.p(u0, y0, v0), c.p(u1, y0, v1), c.p(u1, y1, v1), c.p(u0, y1, v0), mt)
    for y, mt, s_ in ((38.62, M("#8a5644", "brick"), 1), (43.75, M("#7f8a86", "stucco"), -1)): [G.tri(*[c.p(*q) for q in ((m, y, 0), (u1, y, v1), (u0, y, v0))][::s_], mt) for (u0, v0), (u1, v1) in zip(ring, ring[1:])]
    g = h.gy(*c.uv(m, 1.9)); K_ = 4; tp, sd = M("#b7b2a6", "stone"), M("#9a5a46", "brick")
    for k in range(K_):                                                         # 계단: 아래로 갈수록 넓은 반달
        y1 = 35.76 - k * (35.76 - g) / K_; r = .95 + .3 * k; a = np.linspace(0, math.pi, 15); R_ = [(m + r * math.cos(v), r * .95 * math.sin(v)) for v in a][::-1]
        for (u0, v0), (u1, v1) in zip(R_, R_[1:]): G.quad(c.p(u0, g - .3, v0), c.p(u1, g - .3, v1), c.p(u1, y1 - .05, v1), c.p(u0, y1 - .05, v0), sd); D.quad(c.p(u0, y1 - .05, v0), c.p(u1, y1 - .05, v1), c.p(u1, y1, v1), c.p(u0, y1, v0), tp); G.tri(c.p(m, y1, 0), c.p(u0, y1, v0), c.p(u1, y1, v1), tp)
    [fence_(h, c.uv(m + 1.85 * math.cos(a), 1.75 * math.sin(a)), c.uv(m + 1.85 * math.cos(b), 1.75 * math.sin(b)), g - .5, g + 1.6) for a, b in zip(np.linspace(0, math.pi, 7), np.linspace(0, math.pi, 7)[1:])]
    # 남쪽 옆벽(윗마당 쪽)
    s = LR((212.4, -35.8), reg_n((212.4, -35.8), (214.8, -35.1))); [pn(s, u, u + .8, y, y + 1.4) for u in (.5, 1.5) for y in (36.1, 39.1, 42.0)]
    s = LR((206.9, -37.8), reg_n((206.9, -37.8), (211.4, -37.5))); [pn(s, u, u + w_, y, y + 1.2, k_) for u, w_, k_ in ((.7, 1.2, 2), (2.9, .8, 1)) for y in (36.3, 39.3, 42.1)]
    # 나무 울(벽돌 밑단과 나무판이 번갈아)
    w = LR(P(-.9, .4), n); wd = M("#4e2c22", "hwood"); L = 7.0; gs = [h.gy(*w.uv(u, .1)) for u in np.linspace(0, L, 5)]; g0 = min(gs); [w.box(G, a, b, g0 - .3, g0 + .5, -.12, .0, M("#94604e", "brick") if j % 2 == 0 else wd, skip="") for j, (a, b) in enumerate(((0, 1.8), (1.8, 3.5), (3.5, 5.1), (5.1, L)))]
    [w.box(D, .0, L, y, y + .15, -.1, .03, wd, skip="") for y in (g0 + .5, g0 + .67, g0 + .84)]; w.box(D, -.03, L + .03, 36.12, 36.2, -.16, .08, wd, skip=""); [w.box(D, u - .05, u + .05, g0 + .4, 36.14, -.12, .05, wd, skip="") for u in (.05, 3.5, L - .05)]; fence_(h, w.uv(0, .02), w.uv(L, .02), g0 - .5, 36.6); e = P(-.9, .4); fence_(h, e, P(-.9, 1.7), g0 - .5, 36.6); fence_(h, w.uv(L, 0), P(6.1, 1.7), g0 - .5, 36.6); w.box(D, L - .08, L, g0 - .3, 36.14, -1.25, .0, wd, skip="")
    # ── 흑백사진관 ──
    w = LR(P(6.25, .35), n); wd = M("#3a221c", "hwood"); g = min(h.gy(*w.uv(u, .12)) for u in (0, 1.8, 3.5)); w.box(G, .85, 3.6, g - .4, 35.49, -.05, .0, wd, skip="b"); w.box(G, .0, .85, g - .4, 35.31, -.05, .0, wd, skip="b"); w.box(G, .0, .85, 35.2, 35.49, -.5, -.45, wd, skip="b"); w.box(G, .83, .88, 35.2, 35.49, -.45, .0, wd, skip="b"); w.box(G, 3.56, 3.61, g - .4, 35.49, -.5, .0, wd, skip=""); w.box(D, .83, 3.63, 35.46, 35.5, -.04, .03, PL("#5a382e"), skip="b"); w.box(D, .0, .85, 35.28, 35.32, -.04, .03, PL("#5a382e"), skip="b")
    bw = PL("#43201b"); W2 = f; y0 = 35.5; W2.box(G, X(6.22), X(9.8), y0 - .5, y0 + .22, .0, .08, bw, skip="b"); W2.box(G, X(6.22), X(9.8), 37.5, 37.84, .0, .08, bw, skip="b"); [W2.box(D, X(a) - .05, X(a) + .05, y0, 37.5, .0, .1, bw, skip="b") for a in (6.28, 7.3, 9.25, 9.78)]
    shopglass(h, W2, X(7.35), X(9.2), y0 + .22, 1.76, n=2, sash="black", back="#6e5a4c", z=.03); W2.box(D, X(6.34), X(7.25), y0 + .02, y0 + .75, .03, .07, bw, skip="b"); pn(W2, X(6.45), X(7.15), y0 + .8, 37.4, 1, "#5a5048", "#43201b"); W2.box(D, X(9.3), X(9.75), y0 + .22, 37.5, .02, .05, PL("#3a2a26"), skip="b")
    for a, s_ in ((7.45, 1), (9.05, -1)):                                      # 묶은 커튼
        q = [W2.p(X(a + u), y, .075) for u, y in ((0, 36.5), (.16 * s_, 36.5), (.5 * s_, 37.4), (0, 37.4))]; D.quad(*(q if s_ > 0 else q[::-1]), PL("#e4dcc8"))
    [W2.box(D, X(8.0) + .17 * i, X(8.0) + .17 * i + .13, 36.55 + .2 * j, 36.71 + .2 * j, .07, .076, PL("#d9d6cf" if (i + j) % 2 else "#7d7a76"), skip="b") for i in range(4) for j in range(4)]
    W2.box(G, X(6.18), X(9.82), 37.9, 38.56, .0, .22, PL("#ecdcd6"), skip="b"); W2.box(D, X(6.1), X(9.84), 37.82, 37.9, .0, .55, PL("#c9c6c2"), skip="b"); wtext(D, W2, X(8.55), 38.2, .225, 1.25, .25, "흑백사진관", "#3a3432"); [(D.beam(W2.p(X(u) - .2, 38.62, .24), W2.p(X(u), 38.5, .5), .03, .03, dk), W2.box(D, X(u) - .1, X(u) + .1, 38.36, 38.46, .4, .56, dk, skip="")) for u in (7.95, 8.75)]
    fg = PL("#c9cbc9"); F.quad(W2.uv(X(6.32), .03), W2.uv(X(9.52), .03), 38.92, 40.6, M("#3c5550", "plain"), "glass", n=2, ch=1.68, seed=4, sash="black"); F.quad(W2.uv(X(6.32), .03), W2.uv(X(9.52), .03), 38.62, 38.86, M("#3c5550", "plain"), "glass", n=4, ch=.24, seed=6, sash="black"); [W2.box(D, *q, .0, .07, fg, skip="b") for q in ((X(6.25), X(9.58), 40.6, 40.68), (X(6.25), X(9.58), 38.86, 38.93), (X(6.25), X(9.58), 38.56, 38.62), (X(6.25), X(6.32), 38.6, 40.62), (X(9.52), X(9.58), 38.6, 40.62), (X(7.98), X(8.03), 38.92, 40.6))]
    # 옥상 방과 살구빛 지붕판, 물결 철난간과 등
    wallp(h, [P(6.25, 2.5), P(6.25, 6.5), P(9.6, 6.5), P(9.6, 2.5)], T2 - .2, 43.25, M("#5a4a44", "stucco"), "#c9a98c"); r = LR(P(6.25, 2.5), n); pn(r, .1, 3.2, T2 + .1, 43.1, 3, "#33505a"); r.box(G, -.2, 3.9, 43.25, 43.42, -4.4, .55, M("#d0ae90", "stucco"), skip="")
    f2 = LR(P(6.2, 1.7), n); fN = LR(P(12.0, 1.28), n); f2.box(D, 0, 5.8, T2 - .42, T2 - .3, .0, .06, M("#8a5644", "brick"), skip="b"); fN.box(D, 0, 8.7, T2 - .5, T2 - .36, .0, .07, M("#b3806a", "brick"), skip="b"); [q.box(G, 0, l, T2, T2 + .08, -.22, .06, M("#8a5644", "brick"), skip="b") for q, l in ((f2, 5.8), (fN, 8.7))]
    for q, l in ((f2, 5.7), (fN, 8.6)):
        z_ = -.08; [D.beam(q.p(.1, y, z_), q.p(l, y, z_), .035, .035, dk) for y in (T2 + .2, T2 + .62)]; [D.beam(q.p(u, T2 + .08, z_), q.p(u, T2 + .66, z_), .02, .02, dk) for u in np.arange(.2, l, .16)]
    for s_, o_ in ((11.75, 1.6), (12.2, 1.2), (20.5, 1.25)): p = P(s_, o_); G.cbox((p[0], T2 + .32, p[1]), (.34, .62, .34), BK); cone_(D, p[0], p[1], T2 + .63, .05, .04, .2, dk, n=6); D.cbox((p[0], T2 + .93, p[1]), (.17, .2, .17), PL("#e8e4d2")); cone_(D, p[0], p[1], T2 + 1.03, .15, .02, .12, dk, n=6)
    # ── 벽돌 현관과 그 위의 검은 유리 상자 ──
    k = LR(P(9.85, .82), n); wx = 2.4; pg = h.gy(*P(11, .7)); [k.box(G, a, b, pg - .4, 38.42, -.88, .0, BK, skip="") for a, b in ((0, .45), (2.0, wx))]; k.box(G, .45, 2.0, 37.97, 38.42, -.88, .0, BK, skip=""); k.box(G, -.05, wx + .05, 38.42, 38.56, -.9, .05, M("#8a5644", "brick"), skip=""); k.box(G, .45, 2.0, pg - .3, 37.98, -.88, -.62, M("#6d4638", "brick"), skip="b"); k.box(D, .8, 1.92, pg + .05, 37.95, -.62, -.56, PL("#17181a"), skip="b"); [k.box(D, .95, 1.77, a, b, -.56, -.545, PL("#8d7a45"), skip="b") for a, b in ((36.95, 37.0), (35.35, 35.4), (37.2, 37.23))]; [arcq(D, k, 1.36, y, .16, .2, 0, 2 * math.pi, -.54, .02, PL("#8d7a45"), n=14) for y in (35.75, 36.2, 36.65)]; k.box(D, .1, .34, 36.95, 37.17, .0, .02, PL("#2c4a8a"), skip="b"); W.sign(k, .22, 37.03, .026, .15, .09, "17", ("#2c4a8a", "#f2f2ee"), bare=True); k.box(D, .5, .74, 36.2, 36.42, -.6, -.5, PL("#3a3b3d"), skip="b")
    fence_(h, k.uv(0, .02), k.uv(wx, .02), pg - .5, 38); fence_(h, k.uv(0, .02), k.uv(0, -.9), pg - .5, 38); fence_(h, k.uv(wx, .02), k.uv(wx, -.5), pg - .5, 38)
    b = LR(P(10.3, .98), n); bw_ = 1.63; pn(b, .04, bw_ - .04, 38.72, 40.5, 2, "#40585a", "#17181a"); b.box(G, 0, bw_, 40.5, 40.66, -.72, .04, dk, skip=""); b.box(G, 0, bw_, 38.56, 38.72, -.72, .03, dk, skip="")
    [F.quad(a, e, 38.72, 40.5, M("#40585a", "plain"), "glass", n=1, ch=1.78, seed=2, sash="black") for a, e in ((P(10.3, 1.7), P(10.3, .98)), (P(10.3 + bw_, .98), P(10.3 + bw_, 1.7)))]
    # ── 북쪽 벽돌 벽: 창 넷, 물받이, 실외기, 낮은 벽돌 화단과 나무들 ──
    Y = lambda s: s - 12.0; pn(fN, Y(12.87), Y(14.95), 38.62, 40.55); pn(fN, Y(14.5), Y(15.45), 36.82, 37.83); fN.box(D, Y(14.42), Y(15.53), 36.72, 36.8, .0, .1, PL("#e4e2dc"), skip="b"); pn(fN, Y(16.5), Y(18.6), 39.5, 40.45, 2); fN.box(D, Y(18.65), Y(19.05), 39.5, 40.45, .0, .12, PL("#e4e2dc"), skip="b"); pn(fN, Y(16.6), Y(18.3), 36.4, 37.8, 2)
    D.beam(fN.p(.32, 35.1, .07), fN.p(.32, T2 - .1, .07), .09, .09, dk); [D.beam(fN.p(u, 38.3, .04), fN.p(u, T2 - .6, .04), .05, .05, M("#a46d58", "brick")) for u in (Y(16.2), Y(19.3))]
    u0, u1 = Y(12.45), Y(13.4); y_ = h.gy(*fN.uv(u0, .3)); fN.box(G, u0, u1, y_ + .12, y_ + 1.65, .1, .45, PL("#d5d6d3"), skip=""); [W.disc(D, fN, (u0 + u1) / 2 - .12, y_ + v, .455, .3, PL("#5a5d5e"), 18) for v in (.52, 1.22)]; [W.disc(D, fN, (u0 + u1) / 2 - .12, y_ + v, .46, .07, PL("#d5d6d3"), 10) for v in (.52, 1.22)]
    lw = LR(P(12.5, .06), n); a = h.gy(*P(13, .3)); lw.box(G, 0, 8.1, a - .3, a + .3, -.14, .0, M("#8f5a48", "brick"), skip=""); rg = np.random.default_rng(3); [bush_mark(D, *(lambda p: (p[0], a + rg.uniform(.3, .55), p[1]))(P(s_, rg.uniform(.35, .7))), rg.uniform(.28, .42), "shrub", .9) for s_ in np.arange(13.7, 16.2, .4)]
    for s_, hh, r in ((16.7, 1.9, .75), (17.7, 2.2, .85), (18.8, 2.1, .8)): p = P(s_, .72); [bush_mark(D, p[0], a + .35 + hh * v, p[1], r * (1.05 - .55 * v), "shrub", 1.1) for v in (.12, .42, .72, .95)]
    fence_(h, P(12.5, .02), P(20.6, .02), a - .5, a + 1.6)
    # 화분: 계단 왼쪽의 나무들, 울 끝의 붉은 화분
    for (x, z), hh, r, c_ in (((215.55, -34.05), 1.5, .5, "#9a5a3c"), ((216.55, -34.0), 1.1, .5, "#9a5a3c"), ((216.9, -36.55), .75, .5, "#c4202c"), (P(-1.0, 1.35), .7, .36, "#6c7278")):
        g = h.gy(x, z); cone_(G, x, z, g, .2, .27, .42, PL(c_), n=12); [bush_mark(D, x, g + .45 + hh * v, z, r * (1 - .35 * v), "shrub", 1.0) for v in (.1, .5, .85)]; W.fences.append([round(x, 2), round(z, 2), .34, round(g - .4, 2), round(g + 1.4, 2)])
    x, z = P(3.1, -.25); g = h.gy(x, z); cone_(D, x, z, g, .2, .04, .3, dk, n=8); D.beam(V(x, g + .2, z), V(x, g + .95, z), .06, .06, dk); q = Fr((x, z), DN, -DW); q.box(D, -.09, .09, g + .55, g + 1.0, -.04, .04, dk, skip=""); q.box(D, -.07, .07, g + .72, g + .96, .04, .045, PL("#e9e7e2"), skip="b"); W.fences.append([round(x, 2), round(z, 2), .16, round(g - .4, 2), round(g + 1, 2)])
def reg_n(a, b):
    """a→b 를 왼쪽→오른쪽으로 볼 때 바깥 방향"""
    t = np.array(b, float) - np.array(a, float); t /= np.hypot(*t); return np.array([-t[1], t[0]])
