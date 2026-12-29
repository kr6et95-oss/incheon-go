"""구역 C2: 붉은 길 끝 삼거리 — 중국성 · 풍미와 대창반점이 있는 초록 난간 연립상가 거리. (2026-12-27)

자리는 위성사진(1 m 눈금)과 거리사진(2025년 7월)의 기둥 간격을 맞춰 셈했고, 겉모습은 거리사진을 보고 옮겼어요. 연립상가 북서 줄은 건물 자료에 없어 위성사진의 지붕으로 쟀어요.
옮기지 않은 것: 전화번호, 메뉴 사진, 세워 둔 차, 매대의 상표. 어림한 것: 뒷벽, 지붕 물매, 층 높이(약 30 cm)."""
from cnkit import *
U2, N2 = np.array([-.569, .822]), np.array([.822, .569])                       # 거리: 남서로 가는 쪽, 남동쪽
T = lambda t, d: tuple((U2 * t + N2 * d).tolist())
ZONE = [(74.3, 61.3), (79.6, 62.75), (84.7, 64.25), (83.6, 71.6), (82.4, 71.9), (74.4, 85.0), T(27.2, 103.2), T(52.4, 103.2), T(52.6, 106), T(57.5, 106), T(57.5, 84), T(57.5, 72.4), T(21.2, 72.4), (45.6, 58.3), (46.8, 55.0), (62.0, 60.0), (66.0, 61.2)]
CTL = [(66, 62, 13.35), (62, 62, 12.95), (58, 60, 12.35), (54, 59.5, 11.7), (50, 58.5, 11.0), (46.5, 57, 10.4), (70, 63, 13.95), (74, 64, 14.7), (78, 65.5, 15.45), (82, 67, 16.2), (71, 66.5, 14.15), (76, 68, 15.15), (82, 70.5, 16.2), (68.5, 66, 13.75), (64, 66, 13.2), (60, 65, 12.95), (63.4, 69, 13.2), (57.8, 64.4, 12.85),
       (*T(24, 88), 12.95), (*T(28, 88), 12.85), (*T(34, 88), 12.7), (*T(40, 88), 12.5), (*T(46, 88), 12.25), (*T(52, 88), 11.95), (*T(57, 88), 11.6), (*T(28, 93), 13.0), (*T(40, 93), 12.65), (*T(50, 93), 12.35), (*T(28, 84), 12.85), (*T(40, 84), 12.5), (*T(50, 84), 12.1), (*T(57, 84), 11.5), (*T(55, 93), 12.35), (*T(55, 98), 13.05), (*T(55, 105), 13.9),
       (*T(22, 73), 10.6), (*T(36, 73), 10.5), (*T(50, 73), 10.4), (*T(57, 73), 10.5), (*T(57, 79), 11.0), (*T(28, 102), 14.2), (*T(40, 102), 14.0), (*T(51, 102), 13.8), (73, 83, 14.8), (80, 74, 16.2)]
def build():
    h = Hand("c2", ZONE, CTL, seed=1884, join="paeru_china2", smooth=.3); W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F
    # ── 바닥: 삼거리와 거리는 바랜 잿빛 아스팔트, 51번 길은 붉은 아스팔트 ──
    AS = "#8b8a86"; st = Polygon([T(20.8, 84.6), T(57.6, 84.6), T(57.6, 90.6), T(28.5, 90.6), T(25.5, 90.8), T(23.2, 92.2), (68.0, 65.6), (69.6, 65.0), (70.9, 61.2), (62.0, 59.9), (54, 57.3), (46.7, 55.0), (45.5, 58.4), (52.6, 60.9), T(20.9, 82.0)])
    up = Polygon([(69.6, 65.0), (72.0, 65.55), (77.6, 67.0), (84.2, 69.4), (84.65, 64.95), (79.4, 63.5), (74.0, 61.9), (71.8, 61.25), (70.9, 61.2)]); sr = Polygon([T(52.9, 91.6), T(57.6, 91.6), T(57.6, 106.2), T(52.9, 106.2)])
    h.add("road", st, col=AS); h.add("road", up.intersection(Polygon([(72.4, 60.5), (79.3, 62.4), (75.8, 68.6), (69.0, 66.6), (70.0, 65.2)])), col="#a8523f"); h.add("road", up, col=AS); h.add("road", sr.intersection(Polygon([T(52.5, 91.6), T(58, 91.6), T(58, 99.7), T(52.5, 99.7)])), col="#a8523f"); h.add("road", sr, col=AS); h.add("road", Polygon([T(52, 90.5), T(57.6, 90.5), T(57.6, 91.7), T(52, 91.7)]), col=AS)
    h.add("brickred", Polygon([T(20.8, 82.9), T(54.6, 82.9), T(54.6, 84.5), T(20.8, 84.5)]), lift=.07, col="#8a4a40")        # 풍미 쪽 붉은 벽돌 보도
    h.add("conc", Polygon([T(27.0, 90.6), T(40.0, 90.6), T(40.0, 94.6), T(27.0, 94.6)]), lift=.07, col="#a29e95"); h.add("brickred", Polygon([T(40.0, 90.7), T(52.7, 90.7), T(52.7, 94.6), T(40.0, 94.6)]), lift=.07, col="#a8563c")
    h.add("walk", Polygon([(71.8, 61.25), (74.0, 61.9), (79.4, 63.5), (84.65, 64.95), (84.8, 64.2), (79.7, 62.7), (74.3, 61.25)]), lift=.08, col="#a9a8a2"); h.add("conc", h.Z.difference(h.used), lift=.04, col="#a5a29a")
    h.kerbed(("walk", "brickred", "conc"), ("road",), w=.16, gutter=.0, up=.012, col="#b9b8b2"); [h.crossing(*T(*q), 1.6) for q in ((49, 90.6), (47.5, 84.5), (30, 90.6), (31, 84.5))]
    # ── 칠: 노란 실선, 바랜 붉은 가로 띠, 주차선, 맨홀, 빗물받이 ──
    Y, WH, RB = "#d3a92e", "#dddbd3", "#8f6865"
    h.paint([T(25.5, 85.1), T(57.5, 85.1)], Y, .12); h.paint([T(29, 90.1), T(51.2, 90.1)], Y, .12); h.paint([T(52.2, 91.2), T(52.6, 93), T(53.2, 105)], Y, .12); h.paint([(64.5, 60.95), (70.9, 61.65), (74.0, 62.35), (79.4, 63.95), (84.4, 65.4)], Y, .12); h.paint([(68.3, 65.4), (69.8, 64.6), (72.0, 65.1), (77.6, 66.55), (83.9, 68.85)], Y, .12); h.paint([T(28.2, 90.0), T(24.6, 90.6), (66.6, 66.6)], Y, .12); h.paint([(47, 58.4), (52.8, 60.5), T(21.4, 81.8), T(21.6, 84.2), T(23, 84.9)], Y, .12)
    for t in (26.5, 32.4, 38.3, 44.2, 50.1, 55.6): h.paint(Polygon([T(t, 85.3), T(t, 89.9), T(t + 1.7, 89.9), T(t + 1.7, 85.3)]), RB, lift=.008)
    for a, b in ((36, 39.4), (42, 45.2), (47, 49)): h.paint([T(a, 87.0), T(b, 87.0)], WH, .1)
    for x, z, r in ((62.4, 62.6, .42), (59.2, 61.6, .38), (*T(47.2, 87.4), .3), (*T(30.4, 86.6), .34), (*T(41, 88.6), .3)): h.paint(Point(x, z).buffer(r), "#5f6163", lift=.012); h.paint(Point(x, z).buffer(r * .84).difference(Point(x, z).buffer(r * .70)), "#83857f", lift=.016)
    for t, d in ((52.1, 91.0), (33.0, 90.2)): h.paint(Polygon([T(t - .8, d - .3), T(t + .8, d - .3), T(t + .8, d + .3), T(t - .8, d + .3)]), "#b5b3ab", lift=.012); h.paint(Polygon([T(t - .65, d - .2), T(t + .65, d - .2), T(t + .65, d + .2), T(t - .65, d + .2)]), "#2f3133", lift=.016)
    # 바닥 글씨(2025년 7월 거리사진과 위성사진). 55번길 들머리: 들어가지 말라는 '진입금지'와 가위표 화살. 52번길: 서쪽으로 내려가는 차에게 '30·생활도로'. 51번길: 올라가는 차에게 '천천히·학교앞'
    ftext(h, T(55.2, 93.4), N2, "진입금지", 3.6, 2.3); h.paint(Polygon([T(55.11, 95.2), T(55.29, 95.2), T(55.29, 98.1), T(55.11, 98.1)]), WH, lift=.016); h.paint(Polygon([T(54.75, 98.0), T(55.65, 98.0), T(55.2, 99.5)]), WH, lift=.016); [h.paint(LineString([T(55.2 - .55 * k, 96.0), T(55.2 + .55 * k, 97.0)]).buffer(.08, cap_style=2), WH, lift=.018) for k in (1, -1)]
    for d, a, b in ((101.2, 52.95, 55.2), (103.2, 55.25, 57.5), (105.0, 52.95, 55.2)): h.paint(Polygon([T(a, d - .55), T(b, d - .55), T(b, d + .55), T(a, d + .55)]), "#a8604f", lift=.008)
    w_, m_ = np.array([-.95, -.31]), np.array([-.31, .95]); C_ = lambda x: np.array([x, 57.0 + (x - 46.7) * .32 + .15]); bd = lambda p, r, l=1.05, wd=1.75: h.paint(Polygon([p + w_ * u + m_ * v for u, v in ((-l / 2, -wd / 2), (l / 2, -wd / 2), (l / 2, wd / 2), (-l / 2, wd / 2))]), r, lift=.008)
    [bd(C_(x) - m_ * .95, "#a8604f") for x in (49.6, 53.4, 57.3)]; [bd(C_(x) + m_ * .95, "#a8604f") for x in (47.1, 50.9, 54.6)]; ftext(h, C_(55.4) - m_ * .95, w_, "생활도로", 1.75, 1.9, "#c9c7bf"); h.paint(LineString([C_(52.0) - m_ * 1.9, C_(52.0) + m_ * 1.9]), "#54575a", .34, lift=.012)
    ring = Point(59.3, 60.2); h.paint(ring.buffer(1.1, quad_segs=12).difference(ring.buffer(.95, quad_segs=12)), WH, lift=.016); ftext(h, (59.3, 60.2), w_, "30", 1.25, 1.0, lift=.016)
    e_ = np.array([.965, .26]); ftext(h, (81.2, 67.0), e_, "천천히", 2.5, 2.2); ftext(h, (83.9, 67.9), e_, "학교앞", 2.4, 2.2); h.paint(Polygon([(82.1, 64.5), (83.1, 64.75), (82.65, 66.4), (81.65, 66.15)]), "#a8604f", lift=.008); h.bake(); castle(h); rows(h); street(h); auto(h, skip=[(71.9, 74.4), (55.9, 93.8), (65.1, 91.5), (59.5, 100), (68.8, 83.2), (60.1, 51.2), (85.5, 60.2)]); return h

def castle(h):
    """중국성: 분홍빛 네모 돌판 3층, 모서리 붉은 세로 간판 / 동쪽 별채는 담쟁이와 회색 기와 처마"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; pk = M("#cdb3a2", "panel"); y0 = 13.75; yt = y0 + 10.0; gl = M("#4f6a70", "plain")
    main = Polygon([(66.5, 69.1), (61.6, 77.1), (74.3, 84.7), (79.2, 76.6), (75.0, 74.2), (69.7, 71.4)]); o = shell(h, main, y0, yt, pk, lambda f, l: f.n[0] < -.6 or f.n[1] < -.6, st=0, roof="#5f6f69", par=.9, capcol="#c9b78e")
    for fr, L, a, b in o:
        F.quad(a, b, y0 - 1.6, y0, M("#8f8a84", "stone"), 0); F.quad(a, b, y0, yt, pk, 0, seed=2); fr.box(G, -L / 2, L / 2, yt + .35, yt + .9, .0, .05, M("#c2a878", "stucco"))
        if fr.n[0] < -.6:                                                       # 거리 쪽(북서)
            F.quad(fr.uv(-L / 2 + 2.4, .03), fr.uv(L / 2 - 1.0, .03), y0 + 4.0, y0 + 5.7, gl, "glass", n=5, ch=1.7, seed=4, sash="black"); F.quad(fr.uv(L / 2 - 2.6, .03), fr.uv(L / 2 - 1.4, .03), y0 + 7.6, y0 + 8.7, gl, "glass", n=1, ch=1.1, seed=9, sash="black"); shopglass(h, fr, -L / 2 + 2.3, L / 2 - .6, y0 + .5, 2.1, 4, 5, "black"); [fr.box(D, u - .04, u + .04, yy - .04, yy + .04, .05, .11, PL("#fff0c4")) for u in np.arange(-L / 2 + 2.3, L / 2 - .5, .32) for yy in (y0 + .42, y0 + 2.68)]
            W.sign(fr, 1.0, y0 + 6.75, .04, 5.4, .5, "CHINA CASTLE", ("#cdb3a2", "#a8842e"), bare=True); W.sign(fr, 1.0, y0 + 6.2, .04, 5.8, .4, "CHINESE RESTAURANT", ("#cdb3a2", "#a8842e"), bare=True)
            blade(h, fr, -L / 2 + .35, y0 + 6.7, 1.55, 5.6, "中國城", "#b8202e", "#ffffff", z=.25, t=.28); pent(h, fr, -L / 2 - .2, -L / 2 + 2.2, y0 + 3.2, .8, .45, "#4a4d50", under="#7a3a30"); doorq(h, fr, -L / 2 + 1.1, 1.3, y0 + .05, 2.3, "black", col="#5a4038")
            q = [fr.uv(u, v) for u, v in ((-3.6, 2.0), (2.4, 2.0))]; yw = math.atan2(fr.t[1], fr.t[0]); stall(h, *fr.uv(-1.2, 1.9), yw, 5.6, 1.2, 1.1, "#c02430", roof="#efe3df", goods=("#e6e2da", "#d8584a", "#e8b23a"), rh=2.5)
        elif L < 7: F.quad(fr.uv(-L / 2 + .5, .03), fr.uv(L / 2 - .5, .03), y0 + 4.0, y0 + 5.7, gl, "glass", n=2, ch=1.7, seed=3, sash="black"); F.quad(fr.uv(-L / 2 + .5, .03), fr.uv(L / 2 - .5, .03), y0 + 1.0, y0 + 2.5, M("#2c2e30", "plain"), "glass", n=2, ch=1.5, seed=6, sash="black"); fr.box(D, -L / 2 + 1.0, L / 2 - 1.2, y0 + 8.0, y0 + 8.45, .0, .05, PL("#5a3038"))
        else: F.quad(fr.uv(-L / 2 + .5, .03), fr.uv(L / 2 - .5, .03), y0 + 7.3, y0 + 8.8, gl, "glass", n=3, ch=1.5, seed=3, sash="black")
    # 별채(51번 길 쪽)
    an = Polygon([(71.6, 67.6), (77.8, 69.4), (82.1, 71.7), (79.2, 76.6), (75.0, 74.2), (69.9, 71.2)]); y1 = 14.3; yb = y1 + 7.0; o = shell(h, an, y1, yb, pk, lambda f, l: f.n[1] < -.6 or f.n[0] < -.6, st=0, side=pk, roof="#6b6f68", par=.2)
    for fr, L, a, b in o:
        F.quad(a, b, y1 - 1.4, y1, M("#8f8a84", "stone"), 0); F.quad(a, b, y1, yb, pk, 0, seed=5); pent(h, fr, -L / 2 - .2, L / 2 + .2, yb - .1, .7, .5, "#55585a", under="#6a5a50", ends="#7b7e80")
        if fr.n[0] < -.6: board(h, fr, 0, y1 + 5.6, L - .6, 1.5, "中國城", "#e8e6e2", "#b8202e", d=.1); F.quad(fr.uv(-L / 2 + .5, .03), fr.uv(L / 2 - .5, .03), y1 + 3.3, y1 + 4.5, gl, "glass", n=2, ch=1.2, seed=3, sash="black"); board(h, fr, 0, y1 + 1.6, 2.0, 1.4, "", "#5f8fb8", "#ffffff", d=.05)
        else: vines(h, [tuple(np.array(a) + fr.n * .15), tuple(np.array(b) + fr.n * .15)], lambda q: yb + .15, lambda q: 5.2, .55, (.4, .58), seed=11); L < 5.5 and board(h, fr, 0, y1 + 1.3, 1.1, 1.8, "", "#c9c4b8", "#ffffff", d=.04)

NWP, SEP = [22.0 + 4.05 * k for k in range(9)], [27.4 + 6.2 * k for k in range(5)]     # 기둥 자리(t)
def row(h, fr, xs, dep, out, y0, lo, hi, rail, eave, ridge, brick, paint, band, roofs, dens):
    """초록 난간 연립상가 한 줄: 벽돌 2층, 앞으로 나온 발코니와 붉은 둥근 기둥, 처마 밑 나무 아치, 기와 박공지붕. xs: 기둥 자리(왼→오른)"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; x0, x1 = xs[0] - .15, xs[-1] + .15; bk = M(brick, "pbrick"); pt = PL(paint); e_, r_ = y0 + eave, y0 + ridge; q = [fr.uv(x0, 0), fr.uv(x1, 0), fr.uv(x1, -dep), fr.uv(x0, -dep)]
    F.quad(q[0], q[1], y0 - 1.2, y0, M("#6f625c", "stone"), 0); F.quad(q[0], q[1], y0, e_ + .5, bk, 0, seed=3)
    for a, b, s in ((q[3], q[0], 0), (q[1], q[2], 1), (q[2], q[3], 2)):
        F.quad(a, b, y0 - 3.2, y0, M("#7a7068", "stone"), 0); F.quad(a, b, y0, e_, bk if s < 2 else M("#8f857c", "stucco"), "home", cw=3.2, ch=eave / 2, seed=6 + s, sash="white"); 
        if s < 2: c = (np.array(a) + np.array(b)) / 2; G.quad(V(a[0], e_, a[1]), V(b[0], e_, b[1]), V(c[0], r_ - .1, c[1]), V(c[0], r_ - .1, c[1]), bk)
    W.raster.append((np.array(q + [q[0]]), e_)); W.inside[len(W.raster) - 1] = y0
    # 지붕: 앞 물매는 발코니까지 덮어요. 빛깔 조각마다
    zr = -dep / 2; zf = out + .75
    for a, b, c in roofs:
        t = TILE_(c); fr.quad(G, [(a, e_, zf), (b, e_, zf), (b, r_, zr), (a, r_, zr)], t); fr.quad(G, [(b, e_ - .1, -dep - .5), (a, e_ - .1, -dep - .5), (a, r_, zr), (b, r_, zr)], shade(t, .12)); fr.box(G, a, b, r_ - .06, r_ + .14, zr - .14, zr + .14, shade(t, .2)); fr.quad(G, [(a, e_ - .12, zf), (b, e_ - .12, zf), (b, e_, zf), (a, e_, zf)], shade(t, .25)); fr.quad(G, [(b, e_ - .1, zf - .02), (a, e_ - .1, zf - .02), (a, e_ + .42, .02), (b, e_ + .42, .02)], M("#b9c4b0", "wood"))
        for u in np.arange(a + .14, b - .1, .28): fr.box(D, u - .05, u + .05, e_ - .1, e_ + .05, zf - .03, zf + .04, shade(t, .3), skip="b")
    for x_, s in ((roofs[0][0], -1), (roofs[-1][1], 1)): [G.beam(fr.p(x_, e_ + .02, z0), fr.p(x_, r_ + .04, zr), .12, .14, PL("#6f8f80")) for z0 in (zf, -dep - .5)]
    # 발코니
    fr.box(G, x0 - .1, x1 + .1, y0 + lo, y0 + hi, .0, out + .16, M(band, "stucco"), top=M("#8f857a", "hwood")); fr.box(D, x0, x1, y0 + rail - .05, y0 + rail + .04, out - .06, out + .06, pt, skip=""); fr.box(D, x0, x1, y0 + hi + .14, y0 + hi + .21, out - .04, out + .04, pt, skip="")
    for u in np.arange(x0 + .12, x1, dens): fr.box(D, u - .03, u + .03, y0 + hi + .2, y0 + rail - .04, out - .03, out + .03, pt, skip="bdt")
    fr.box(D, x0, x1, e_ - .24, e_ - .06, out - .07, out + .07, pt, skip="")
    for x in xs: post(h, fr, x, out, y0 - 1.0, e_ - .05, .15, "#b0263a"); fr.box(D, x - .19, x + .19, y0 + hi - .02, y0 + hi + .16, out - .19, out + .19, PL("#8e1d2e"))
    for u0, u1 in zip(xs, xs[1:]):
        m = (u0 + u1) / 2
        for a, b in ((u0 + .12, m), (m, u1 - .12)):                            # 처마 밑 아치 둘
            n = 9; X = np.linspace(a, b, n + 1); c = [e_ - .22 - .46 * (1 - math.sin(math.pi * (i + .0) / n) ** .8) for i in range(n + 1)]
            for i in range(n): fr.quad(D, [(X[i], c[i], out), (X[i + 1], c[i + 1], out), (X[i + 1], e_ - .2, out), (X[i], e_ - .2, out)], shade(pt, .06)); D.beam(fr.p(X[i], c[i], out + .02), fr.p(X[i + 1], c[i + 1], out + .02), .05, .06, pt)
        fr.box(D, m - .05, m + .05, e_ - .82, e_ - .2, out - .05, out + .05, pt, skip="")
        # 2층 문과 창(초록 틀)
        k = min(1.45, (u1 - u0) / 2 - .75); F.quad(fr.uv(m - .55, .03), fr.uv(m + .55, .03), y0 + hi + .02, y0 + hi + 2.05, M(paint, "plain"), "door", n=1, ch=2.03, seed=4, sash="white"); [fr.box(D, *v, .02, .09, pt) for v in ((m - .64, m - .55, y0 + hi, y0 + hi + 2.12), (m + .55, m + .64, y0 + hi, y0 + hi + 2.12), (m - .64, m + .64, y0 + hi + 2.05, y0 + hi + 2.15))]
        [win(h, fr, m + s * k, y0 + hi + .8, .8, 1.25, 2, paint) for s in (-1, 1)]; [fr.box(D, m + s * k - .52, m + s * k + .52, y0 + hi + 2.1, y0 + hi + 2.2, .0, .05, PL("#8a7a70")) for s in (-1, 1)]

def rows(h):
    W, G, D, F, R = h.W, h.W.G, h.W.D, h.W.F, h.R; RED, GOLD = "#a5202e", "#e6bd4e"
    # ── 북서 줄(풍미 쪽) ──
    tm = (NWP[0] + NWP[-1]) / 2; fr = Fr(T(tm, 83.1), -U2, N2); X = lambda t: -(t - tm); y0 = 12.85; xs = sorted(X(t) for t in NWP); a, b = xs[0] - .9, xs[-1] + .9
    row(h, fr, xs, 9.6, .95, y0, 2.75, 3.35, 4.2, 6.0, 8.4, "#51423e", "#a9c4b0", "#a8bfae", [(a, b, "#6f6a64")], .16); bay = lambda k: (X(NWP[k + 1]) + .15, X(NWP[k]) - .15); yw = math.atan2(fr.t[1], fr.t[0]); gy = lambda x, z: h.gy(*fr.uv(x, z))
    for k in (3, 4, 5, 6, 7): u0, u1 = bay(k); fr.box(G, u0 - .3, u1 + .3, y0 + 2.7, y0 + 3.4, 1.0, 1.16, PL(RED))                     # 풍미·나예 앞은 띠가 붉어요
    # 나예(끝 칸)
    u0, u1 = bay(7); board(h, fr, (u0 + u1) / 2, y0 + 3.02, u1 - u0 - .2, .72, "CAFE NAYE", "#2b2b2f", "#e6e4df", d=.12, z=1.16); awn(D, fr, u0 - .1, u1 + .2, y0 + 2.55, 2.5, .8, ("#2c2a2e",)); shopglass(h, fr, u0 + .2, u1 - .2, y0 + .05, 2.3, 5, 3, "black"); blade(h, fr, u0 - .5, y0 + 2.2, .85, 2.5, "CAFE NAYE", "#232326", "#f0eee8", z=.9, t=.3)
    stall(h, *fr.uv(u0 + 1.9, 2.7), yw, 3.0, 1.1, 1.05, "#e9e6e0", roof="#5f6468", txt="사탕수수쥬스", fg="#1d1f22", goods=("#c9d08a", "#b84038"), rh=2.35); [stand(h, *fr.uv(u0 + x, 3.7), yw + .2, "사탕수수쥬스", "#ece9e2", "#1d1f22", w=.62, hh=1.45) for x in (.3, 1.1)]
    v = [fr.uv(u0 - 1.6, 2.6), fr.uv(u0 - .5, 2.6), fr.uv(u0 - .5, .9), fr.uv(u0 - 1.6, .9)]; [h.wall([v[i], v[(i + 1) % 4]], lambda q, i=i: h.gy(*v[i]) + 1.15, M("#7a2230", "wood"), th=.08, side=1) for i in range(4)]; c_ = fr.uv(u0 - 1.05, 1.75); [bush_mark(D, c_[0] + dx, h.gy(*c_) + dy, c_[1] + dz, r, "shrub", 1.3) for dx, dy, dz, r in ((0, 1.5, 0, .6), (.4, 1.3, .4, .45), (-.4, 1.35, -.4, .5), (.1, 2.0, .1, .45))]
    # 풍미 본점(7·6째 칸)
    u0, u1 = bay(6); w0, w1 = bay(5); W.sign(fr, (u0 + w1) / 2, y0 + 3.04, 1.175, w1 - u0 - 1.6, .58, "豐美正統中國料理", (RED, GOLD), bare=True)
    board(h, fr, (u0 + u1) / 2, y0 + 2.35, u1 - u0 - .1, .72, "豐 美", "#8e2a24", GOLD, d=.1, frame="#5a1a16", tw=1.8); doorq(h, fr, (u0 + u1) / 2, 1.7, y0 + .02, 1.95, "brown", col="#4a3a34")
    for s in (-1, 1):
        x = (u0 + u1) / 2 + s * 1.5; W.disc(D, fr, x, y0 + 1.35, .05, .5, PL("#a5202e"), 8); W.disc(D, fr, x, y0 + 1.35, .08, .38, PL("#1f3034"), 8); fr.box(D, x - .02, x + .02, y0 + .97, y0 + 1.73, .08, .11, PL("#a5202e")); fr.box(D, x - .38, x + .38, y0 + 1.33, y0 + 1.37, .08, .11, PL("#a5202e"))
        q = fr.uv((u0 + u1) / 2 + s * 1.15, .75); y = h.gy(*q); cone_(D, *q, y, .27, .25, .45, M("#9a4a38", "brick"), n=4); [cone_(D, q[0], q[1], y + p0, r0, r1, hh, PL("#dcdad2"), n=9) for p0, r0, r1, hh in ((.45, .2, .17, .28), (.72, .19, .13, .16), (.86, .15, .15, .16), (1.0, .15, .06, .1))]; W.fences.append([round(q[0], 2), round(q[1], 2), .28, round(y - .5, 2), round(y + 1.2, 2)])
    board(h, fr, (w0 + w1) / 2 + .1, y0 + 2.3, 2.5, .55, "豐美", "#8e2a24", GOLD, d=.1, tw=1.1); [fr.box(D, *p, .02, .1, PL("#a5202e")) for p in ((w0 + .2, w0 + .5, y0 + .1, y0 + 1.95), (w0 + 1.5, w0 + 1.8, y0 + .1, y0 + 1.95), (w0 + .2, w0 + 1.8, y0 + 1.85, y0 + 2.0))]; F.quad(fr.uv(w0 + .5, .04), fr.uv(w0 + 1.5, .04), y0 + .1, y0 + 1.85, M("#20302c", "plain"), "glass", n=1, ch=1.75, seed=4, sash="black"); fr.box(D, w0 + 2.1, w0 + 3.1, y0 + .1, y0 + 1.5, .05, .8, PL("#b9bdc0")); [W.ac(D, fr, w0 + x, y0 + .05, .05) for x in (3.3,)]
    stand(h, *fr.uv(w0 - .1, 1.4), yw, "코스요리", "#c0282e", "#f2d84a", w=.7, hh=1.5); stand(h, *fr.uv(w1 - .3, 1.5), yw, "정통 중국요리", "#8e2438", "#f2ead6", w=.6, hh=1.3); blade(h, fr, w1 + .0, y0 + 2.45, 1.0, .5, "풍미", "#e8eaf0", "#23408e", z=1.2, vertical=False)
    lanterns(h, fr, [X(t) for t in (51.5, 48.3, 45.4, 42.0, 38.4)], y0 + 5.2, 1.05, r=.24)
    # 가운데와 북동쪽 칸들
    u0, u1 = bay(4); shopglass(h, fr, u0 + .3, u1 - .3, y0 + .05, 2.3, 4, 3, "brown"); board(h, fr, (u0 + u1) / 2, y0 + 3.04, 2.6, .5, "豐美", RED, GOLD, d=.04, z=1.16, tw=1.1)
    u0, u1 = bay(3); shopglass(h, fr, u0 + .3, u1 - .3, y0 + .05, 2.3, 0, 3, "brown", seed=9); [bush_mark(D, *(lambda q: (q[0], h.gy(*q) + b_, q[1]))(fr.uv(u0 + a_, 1.3)), r, "shrub", 1.6) for a_, b_, r in ((1.0, .9, .5), (1.6, 1.5, .55), (2.2, .8, .45))]
    u0, u1 = bay(2); awn(D, fr, u0 - .1, u1 + .1, y0 + 2.6, 2.2, .6, ("#7a2436",)); shopglass(h, fr, u0 + .3, u1 - .3, y0 + .05, 2.2, 4, 3, "brown", seed=5); stall(h, *fr.uv(u0 + 2.4, 2.5), yw, 2.7, 1.1, 1.05, "#b8202c", roof="#4a4d52", txt="탕후루", fg="#ffffff", goods=("#e0565a", "#c9b06a"), rh=2.3); stand(h, *fr.uv(u0 + .5, 2.7), yw, "사탕수수", "#e6d9a8", "#9a2a26", w=.6, hh=1.2)
    u0, u1 = bay(1); F.quad(fr.uv(u0 + .3, .04), fr.uv(u1 - .3, .04), y0 + .05, y0 + 2.4, M("#5a4a40", "plain"), "glass", n=4, ch=2.35, seed=7, sash="brown")
    u0, u1 = bay(0); F.quad(fr.uv(u0 + .3, .04), fr.uv(u1 - .3, .04), y0 + .05, y0 + 2.4, M("#4f4640", "plain"), "glass", n=4, ch=2.35, seed=8, sash="brown"); stall(h, *fr.uv(u1 - 1.0, 2.0), yw, 2.8, 1.3, 1.0, "#c23a32", roof="#7f9a80", txt="사탕수수쥬스", fg="#ffffff", goods=("#c9d08a", "#8a8d90"), rh=2.35); stand(h, *fr.uv(u0 + .4, 2.6), yw + .3, "탕후루", "#efece4", "#c8282e", w=.6, hh=1.3)
    # ── 남동 줄(상하이 · 대창반점) ──
    tm = (SEP[0] + SEP[-1]) / 2; fr = Fr(T(tm, 94.4), U2, -N2); X = lambda t: t - tm; y0 = 13.0; xs = [X(t) for t in SEP]; a, b = xs[0] - .7, xs[-1] + .7; MT = "#86bfa6"
    row(h, fr, xs, 8.6, .95, y0, 2.6, 3.2, 4.15, 6.0, 8.3, "#4d413f", MT, MT, [(a, X(33.4), "#3f7fae"), (X(33.4), X(45.7), "#9fbccb"), (X(45.7), b, "#5f9a80")], .2); yw = math.atan2(fr.t[1], fr.t[0]); B = [(xs[i] + .2, xs[i + 1] - .2) for i in range(4)]
    for i in (1, 2, 3): fr.box(D, xs[i] - .04, xs[i] + .04, y0 + 3.2, y0 + 5.2, .02, .85, PL(MT))
    u0, u1 = B[0]; fr.box(G, u0 - .3, u1 + .3, y0 + 2.55, y0 + 3.25, 1.0, 1.16, PL(RED)); W.sign(fr, (u0 + u1) / 2, y0 + 2.92, 1.175, 2.9, .62, "상하이", (RED, GOLD), bare=True); [W.disc(D, fr, (u0 + u1) / 2 + s * 2.2, y0 + 2.9, 1.18, .28, PL(GOLD), 14) or W.disc(D, fr, (u0 + u1) / 2 + s * 2.2, y0 + 2.9, 1.2, .19, PL(RED), 12) for s in (-1, 1)]
    wd = M("#a06a38", "wood"); [fr.box(D, *p, .02, .12, wd) for p in ((u0 + 1.0, u0 + 1.15, y0, y0 + 2.2), (u1 - 1.15, u1 - 1.0, y0, y0 + 2.2), (u0 + 1.0, u1 - 1.0, y0 + 2.05, y0 + 2.3))]; F.quad(fr.uv(u0 + 1.15, .04), fr.uv(u1 - 1.15, .04), y0 + .05, y0 + 2.05, M("#8a5a34", "plain"), "shop", n=4, ch=2.0, seed=5, sash=4 + 8 * 5, opt=4); glow(h, fr, (u0 + u1) / 2, y0 + 2.0)
    u0, u1 = B[1]; board(h, fr, u0 + 1.0, y0 + 2.9, 2.1, .42, "현대세탁", "#3f7fc0", "#ffffff", d=.04, z=1.1); awn(D, fr, u0 - .1, u1 - .8, y0 + 2.5, 3.0, .7, ("#1fa0a0",)); shopglass(h, fr, u0 + .3, u1 - .3, y0 + .05, 2.2, 5, 4, "brown"); stall(h, *fr.uv(u0 + 1.5, 3.1), yw, 2.7, 1.2, 1.05, "#e8e6e0", txt="천연 사탕수수 쥬스", fg="#1d1f22", goods=("#c9d08a", "#b84038")); cone_(G, *fr.uv(u1 - .2, 1.2), y0 + 3.2, .16, .16, 3.4, PL("#c9ced2"), n=10); G.beam(fr.p(u1 - .2, y0 + 6.5, 1.2), fr.p(u1 - .2, y0 + 6.5, 2.1), .3, .3, PL("#c9ced2"))
    q = fr.uv(u1 - 1.4, 3.6); y = h.gy(*q); cone_(D, *q, y, .03, .03, 2.4, PL("#5a4a40"), n=6); [D.tri(V(q[0], y + 2.6, q[1]), V(q[0] + 1.4 * math.cos(a1), y + 2.15, q[1] + 1.4 * math.sin(a1)), V(q[0] + 1.4 * math.cos(a0), y + 2.15, q[1] + 1.4 * math.sin(a0)), PL("#e0a8a0")) for a0, a1 in ((k * math.pi / 4, (k + 1) * math.pi / 4) for k in range(8))]; W.fences.append([round(q[0], 2), round(q[1], 2), .15, round(y - .5, 2), round(y + 2, 2)])
    u0, u1 = B[2]; awn(D, fr, u0 - .1, u1 + .1, y0 + 2.55, 1.9, .6, ("#e08a68",)); shopglass(h, fr, u0 + .5, u1 - .5, y0 + .3, 2.0, 5, 4, "black"); [fr.box(D, *p, .02, .14, PL("#c0262e")) for p in ((u0 + .25, u0 + .5, y0, y0 + 2.4), (u1 - .5, u1 - .25, y0, y0 + 2.4), (u0 + .25, u1 - .25, y0 + 2.3, y0 + 2.5))]
    yd = y0 + .1; fr.box(G, u0 - .1, u1 + .1, h.gy(*fr.uv(u1, 3.0)) - .4, yd, .02, 3.0, M("#c8682c", "stucco"), top=M("#c06a34", "hwood")); [fr.box(D, *p, PL("#b8202c"), skip="") for v_ in (yd + .45, yd + .85) for p in ((u0, u1, v_ - .03, v_ + .03, 2.88, 2.94), (u0 - .03, u0 + .03, v_ - .03, v_ + .03, 1.0, 2.9))]; [fr.box(D, u - .035, u + .035, yd, yd + .9, 2.87, 2.95, PL("#b8202c"), skip="") for u in np.linspace(u0, u1, 6)]; W.fences.append([*(round(float(v), 2) for v in (*fr.uv(u0, 3.0), *fr.uv(u1, 3.0))), round(y0 - 1.2, 2), round(yd + 1, 2)])
    for a_, r in ((.7, .42), (1.7, .38), (3.0, .5), (4.0, .45), (5.0, .5)): q = fr.uv(u0 + a_, 2.3); cone_(D, *q, yd, .2, .26, .4, PL("#e9e7e0"), n=9); bush_mark(D, q[0], yd + .85 + r * .5, q[1], r, "shrub", 1.5)
    stand(h, *fr.uv(u0 - .1, 3.5), yw, "밀크티", "#7a2430", "#f0e4d0", w=.6, hh=1.7)
    u0, u1 = B[3]; m = (u0 + u1) / 2; board(h, fr, m, y0 + 2.2, 2.6, .55, "大昌飯店", "#5f3a2a", GOLD, d=.12, frame="#7a2424", tw=2.2); doorq(h, fr, m, 1.5, y0 + .02, 1.85, "brown", col="#23403a"); [fr.box(D, m + s * 1.05 - .3, m + s * 1.05 + .3, y0 + .05, y0 + 1.95, .1, .16, PL("#b8263a")) for s in (-1, 1)]; [win(h, fr, m + s * 1.95, y0 + .85, .8, 1.35, 2, "#b0283a") for s in (-1, 1)]; [(cone_(D, *fr.uv(m + s * 1.35, .8), y0 + 2.0, .1, .19, .16, PL("#f6e6b8"), n=9), cone_(D, *fr.uv(m + s * 1.35, .8), y0 + 2.16, .19, .08, .16, PL("#f6e6b8"), n=9), W.lamps.append([round(float(v), 2) for v in fr.p(m + s * 1.35, y0 + 2.1, .85)])) for s in (-1, 1)]
    bs = M("#a8563c", "brick"); g0 = min(h.gy(*fr.uv(x, 3.2)) for x in (u0, u1)); n = max(2, round((y0 - g0) / .17)); [fr.box(G, u0 + .1, u1 - .3, g0 - .3, y0 - (y0 - g0) * k / (n + 0.), .02, 1.5 + .36 * k, bs, top=M("#a8563c", "bpave")) for k in range(n - 1, -1, -1)]; W.raster.append((np.array([fr.uv(u0 + .1, .0), fr.uv(u1 - .3, .0), fr.uv(u1 - .3, 1.4), fr.uv(u0 + .1, 1.4), fr.uv(u0 + .1, .0)]), y0)) if False else None
    blade(h, fr, xs[-1] + .1, y0 + 1.6, .55, 2.3, "大昌飯店", "#a5202e", GOLD, z=1.1, t=.5); fr.box(D, u1 - .75, u1 + .1, y0 - .1, y0 + .75, .1, .8, PL("#b4b8bb"))

def ylamp(h, x, z, yaw):
    """이 거리의 등 기둥: 붉은 점무늬 줄기에 노란 밑동, 위가 두 갈래로 갈라지고 붉은 네모 등 둘"""
    W, D = h.W, h.W.D; y = h.gy(x, z); c = PL("#b8263a"); fr = Fr((x, z), np.array([math.cos(yaw), math.sin(yaw)])); cone_(D, x, z, y - .1, .27, .16, .34, PL("#d8a838"), n=10); cone_(D, x, z, y + .22, .11, .085, 3.0, c, n=9)
    for k in range(14): a = k * 2.4; fr.box(D, .1 * math.cos(a) - .018, .1 * math.cos(a) + .018, y + .6 + k * .18, y + .64 + k * .18, .1 * math.sin(a) - .018, .1 * math.sin(a) + .018, PL("#efd9c0"), skip="")
    for s in (-1, 1):
        P = [(0, y + 3.15), (s * .22, y + 3.65), (s * .5, y + 3.95), (s * .95, y + 4.0)]; [D.beam(fr.p(a[0], a[1], 0), fr.p(b[0], b[1], 0), .09, .09, c) for a, b in zip(P, P[1:])]; u = s * .78; fr.box(D, u - .13, u + .13, y + 3.2, y + 3.72, -.13, .13, PL("#f4ead2"), skip=""); [fr.box(D, u + i * .14 - .018, u + i * .14 + .018, y + 3.14, y + 3.78, j * .14 - .018, j * .14 + .018, c, skip="") for i in (-1, 1) for j in (-1, 1)]; [fr.box(D, u - .18, u + .18, yy - .025, yy + .025, -.18, .18, c, skip="") for yy in (y + 3.16, y + 3.76)]; fr.box(D, u - .015, u + .015, y + 3.76, y + 3.98, -.015, .015, c, skip=""); q = fr.uv(u, 0); W.lamps.append([round(float(q[0]), 2), round(y + 3.45, 2), round(float(q[1]), 2)])
    W.fences.append([round(x, 2), round(z, 2), .25, round(y - .5, 2), round(y + 4, 2)])

def street(h):
    W, G, D = h.W, h.W.G, h.W.D; yw = math.atan2(U2[1], U2[0]); [ylamp(h, *T(t, d), yw) for t, d in ((26.6, 91.2), (21.4, 84.0), (56.6, 84.2), (56.9, 91.0))]
    ln = lambda a, b: W.lines.append([round(a[0], 2), round(a[1], 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)])
    [ln(T(a, d), T(b, d)) for a, b, d in ((24, 40, 86.2), (56, 40, 86.8), (26, 42, 89.2), (55, 40, 89.6))]; ln((74, 64.6), (64, 62.4)); ln((60, 61.6), (68, 63.6))
    [W.pole(*T(t, d), h.gy(*T(t, d)), yw, lamp=False) for t, d in ((57.0, 91.4),)]; W.pole(80.4, 63.3, h.gy(80.4, 63.3), .3, lamp=False)
