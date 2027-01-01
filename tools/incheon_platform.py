"""인천역 1호선 승강장을 걷는 거리(차이나타운·자유공원)에서도 보이게: 승강장·나비꼴 지붕·초록 처마·선로·지붕 없는 옛 승강장. (AI 생성 아님, 2027-01-02)
재어 둔 자리와 꼴은 transit-station-incheon.js(열차를 타는 승강장)와 똑같아요. 여기서는 언덕과 유리문 너머로만 보이니 잔손질을 줄였어요. tools/incheon_hall.py 가 불러 써요.
틀: x = 지붕 남쪽 끝에서 북쪽으로, z = 동쪽(광장)이 +"""
import math
import numpy as np
from townkit import V, M, Fr, PL, shade, cone_
from glbkit import tagged
U_ = np.array([.1256, -.9921]); W_ = np.array([-.9921, -.1256]); P0 = np.array([-106.13, -7.2]) - W_ * 4.175; FP = Fr(P0, U_, -W_)
YP, YT = .15, -.97; HW = 4.175; CZ = -1.175; GR, RN = 46.0, 155.8; OLD0, OLD1 = -12.1, -18.0; TR = (-5.775, -10.075)
CARVE = [(-1.5, 302.0, -1.55, 14.0, -12.15, -4.17), (-2.0, 302.0, .05, 14.0, -20.0, -12.15), (-2.0, 24.5, .05, 14.0, -4.17, 2.62), (24.5, 302.0, .05, 14.0, -4.17, 4.17), (24.7, 49.6, .05, 4.6, 4.17, 4.96)]
def platform(G, D):
    f = FP; sil, wht, conc, blk = PL("#c3c8cb"), PL("#e4e5e1"), M("#9b978e", "stucco"), PL("#26292b"); dk = M("#6d7276", "fgran"); yel = PL("#c9a227"); grn, grn2, pan = M("#5d8a77", "rib"), PL("#4f7c6b"), M("#d5d7d4", "panel"); roofT, roofB = M("#d9dbd8", "rib"), M("#877e77", "rib"); rust, rail_ = PL("#6b4a39"), PL("#8b8782"); gravel, old = M("#9a958c", "pebble") if False else M("#98938a", "stucco"), M("#b5afa4", "slab")
    flat = lambda m, x0, x1, z0, z1, y, c, up=True: f.quad(m, (lambda q: q if up else q[::-1])([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]), c)
    def bar(p, q, w, c, m=D): m.beam(np.array(f.p(*p), float), np.array(f.p(*q), float), w, w, c)
    # 바닥과 옆면 · 점자줄
    step = lambda a, b, d: [(x, min(b, x + d)) for x in np.arange(a, b - .01, d)]
    for a, b in step(0, 300, 30): flat(G, a, b, -HW, HW, YP, dk)
    flat(G, 24.6, 49.8, HW, 5.05, YP, dk); f.box(G, 0, 300, YT - .3, YP - .005, -HW, -HW + .3, conc, skip="dt"); f.box(G, 0, 300, YT - .3, YP - .005, HW - .3, HW, conc, skip="dt"); f.box(G, -.15, .1, YT - .3, YP, -HW, HW, conc, skip="d"); f.box(G, 299.8, 300, YT - .3, YP, -HW, HW, conc, skip="d")
    for a, b in step(1, 290, 24): flat(G, a, b, -3.455, -3.155, YP + .008, yel)
    for a, b in step(47, 296, 24): flat(G, a, b, 1.05, 1.35, YP + .008, yel)
    # 나비꼴 지붕
    zw, ze, yV, yW, yE = -5.035, 2.625, YP + 3.72, YP + 4.72, YP + 4.62
    for a, b in step(GR, RN, 18.3):
        for (z0, y0), (z1, y1) in (((zw, yW), (CZ, yV)), ((CZ, yV), (ze, yE))): f.quad(G, [(a, y0 + .1, z0), (a, y1 + .1, z1), (b, y1 + .1, z1), (b, y0 + .1, z0)][::1], roofT); f.quad(G, [(b, y0, z0), (b, y1, z1), (a, y1, z1), (a, y0, z0)], roofB)
    for z, y in ((zw, yW), (ze, yE)): f.box(G, GR, RN, y - .34, y + .2, z - .06, z + .06, wht, skip="")
    for x in (GR, RN):
        for (z0, y0), (z1, y1) in (((zw, yW), (CZ, yV)), ((CZ, yV), (ze, yE))): q = [(x, y0 - .3, z0), (x, y1 - .3, z1), (x, y1 + .18, z1), (x, y0 + .18, z0)]; f.quad(G, q, wht); f.quad(G, q[::-1], wht)
    f.box(G, GR, RN, yV - .5, yV - .1, CZ - .12, CZ + .12, PL("#d9dcd8"), skip="t")
    for x in np.arange(GR + 1.3, RN, 2.6): bar((x, yV - .12, CZ), (x, yW - .12, zw), .13, PL("#d9dcd8"), G if x < 90 else D); bar((x, yV - .12, CZ), (x, yE - .12, ze), .13, PL("#d9dcd8"), G if x < 90 else D)
    cols = [GR + 2.0 + 7.7 * k for k in range(14) if GR + 2 + 7.7 * k < RN - 2]
    for k, x in enumerate(cols):
        if k % 3 != 1: q = f.uv(x, CZ); cone_(G, *q, YP, .42, .42, yV - .45 - YP, pan, n=16); cone_(G, *q, YP, .435, .435, .25, blk, n=16); cone_(D, *q, YP + .96, .426, .426, .72, PL("#aab4b6"), n=16)
        else: f.box(G, x - .42, x + .42, YP, yV - .45, CZ - .5, CZ + .5, pan, skip="dt"); f.box(G, x - .43, x + .43, YP, YP + .25, CZ - .51, CZ + .51, blk, skip="dt"); [f.box(D, *sorted((x + d * .42, x + d * .435)), YP + 1.0, YP + 1.9, CZ - .31, CZ + .31, PL("#2a5db0"), skip="") for d in (-1, 1)]; [f.box(D, *sorted((x + d * .435, x + d * .44)), YP + 1.06, YP + 1.76, CZ - .27, CZ + .27, PL("#e9eff4"), skip="") for d in (-1, 1)]
    for x in [67.3, 82.7, 98.1, 113.5, 128.9, 144.3, 192, 224, 256]: f.box(G, x - .95, x + .95, YP + .4, YP + .47, CZ - .14, CZ + .34, M("#8a4f2a", "hwood"), skip=""); [f.box(G, x + q - .13, x + q + .13, YP, YP + .4, CZ - .1, CZ + .3, sil, skip="dt") for q in (-.66, .66)]
    # 초록 처마(역 건물 뒤)
    gw, ge, gm = -4.725, 5.0, .2; gy = lambda z: YP + 3.15 + .85 * (1 - abs(z - gm) / (gm - gw if z < gm else ge - gm))
    for a, b in step(-.4, GR, 11.6):
        for z0, z1 in ((gw, gm), (gm, ge if a > 24 else 2.6)): f.quad(G, [(a, gy(z0) + .09, z0), (a, gy(z1) + .09, z1), (b, gy(z1) + .09, z1), (b, gy(z0) + .09, z0)], roofT); f.quad(G, [(b, gy(z0), z0), (b, gy(z1), z1), (a, gy(z1), z1), (a, gy(z0), z0)], grn)
    f.box(G, -.4, GR, gy(gw) - .12, gy(gw) + .1, gw - .05, gw + .03, grn2, skip=""); f.box(G, 24.6, GR, 3.1, 4.5, 4.9, 4.96, M("#e6e6e0", "stucco"), skip="") if False else None
    for x in np.arange(4.5, GR, 5.0):
        f.box(G, x - .09, x + .09, YP, gy(-3.325) - .05, -3.415, -3.235, grn2, skip="dt"); f.box(D, x - .11, x + .11, YP, YP + .14, -3.435, -3.215, blk, skip="d"); f.box(D, x - .095, x + .095, YP + 1.18, YP + 1.3, -3.42, -3.23, PL("#d9a92c"), skip=""); f.box(D, x - .095, x + .095, YP + 1.3, YP + 1.38, -3.42, -3.23, PL("#c0392b"), skip="")
        bar((x, gy(gw) - .1, gw + .1), (x, gy(gm) - .1, gm), .13, grn2, G); bar((x, gy(gm) - .1, gm), (x, gy(ge if x > 24 else 2.6) - .1, ge if x > 24 else 2.6), .13, grn2, G); bar((x, YP + 2.35, -3.325), (x, gy(-2) - .12, -2), .07, grn2)
    for z in (-4.4, -2.4, -1.0, 1.6, 3.4): f.box(G, 0, GR, gy(z) - .1, gy(z) - .02, z - .04, z + .04, grn2, skip="t") if z < 2.6 else f.box(G, 24.6, GR, gy(z) - .1, gy(z) - .02, z - .04, z + .04, grn2, skip="t")
    for x in np.arange(6.5, GR - 2, 5): [f.box(D, x - .6, x + .6, gy(z) - .34, gy(z) - .26, z - .05, z + .05, tagged(PL("#fbfcf6"), 89), skip="t") for z in (-1.7, 2.4)]
    f.box(D, 44.6, 44.72, YP + 2.6, YP + 3.1, -.4, 2.6, PL("#24539c"), skip="")
    for x in (40.2, 42.5): f.box(D, x - .85, x + .85, YP + 2.35, YP + 2.85, -2.9, -2.68, PL("#17191b"), skip=""); [f.box(D, x - .62, x + .62 - .2 * i, YP + 2.72 - .13 * i, YP + 2.78 - .13 * i, -2.68, -2.675, tagged(PL(c), 89), skip="") for i, c in enumerate(("#3fe06a", "#3fe06a", "#ffc63a"))]; [bar((x + v, YP + 2.85, -2.8), (x + v, YP + 3.5, -2.8), .04, PL("#6f7578")) for v in (-.5, .5)]
    f.box(D, 40.24, 40.36, YP + 2.55, YP + 3.01, .3, 2.7, PL("#24539c"), skip=""); f.box(D, 40.23, 40.37, YP + 2.56, YP + 3.0, .31, 1.36, PL("#f0b81e"), skip=""); f.box(G, 40.5, 41.3, YP, YP + 1.75, 4.25, 4.95, PL("#2b2f33"), skip="db"); f.box(D, 40.6, 41.2, YP + 1.0, YP + 1.5, 4.235, 4.25, PL("#5b646a"), skip="")
    # 난간: 은색 관 아치꼴. 열차 문이 서는 북쪽은 5 m 마다 1.5 m 틈
    def arch(x0, x1, z, full):
        m = G if full else D
        for x in (x0, x1): bar((x, YP, z), (x, YP + 1.1, z), .06, sil, m)
        bar((x0, YP + 1.1, z), (x1, YP + 1.1, z), .06, sil, m); bar((x0, YP + .14, z), (x1, YP + .14, z), .04, sil, D); full and [bar((x, YP + .14, z), (x, YP + 1.1, z), .025, sil, D) for x in np.arange(x0 + .16, x1 - .05, .16)]
    for x in np.arange(1.3, 89, 2.42): arch(x, x + 2.3, -HW + .28, x < 72)
    for k in range(39): x = 97.4 + 5 * k - 2.5; arch(x - 1.73, x + 1.73, -HW + .28, False)
    for x in np.arange(74, 296, 2.42): arch(x, x + 2.3, HW - .22, False)
    # 선로: 자갈 · 침목 · 레일 · 끝 막이
    for a, b in step(-1.5, 302, 30): flat(G, a, b, OLD0 + .05, -HW, YT - .05, gravel)
    for z in TR:
        for s in (-.7175, .7175): f.box(G, -1.4, 302, YT - .02, YT + .16, z + s - .045, z + s + .045, rust, top=rail_, skip="d")
        for x in np.arange(-1, 302, .62): flat(G if x < 110 else D, x - .12, x + .12, z - 1.22, z + 1.22, YT + .005, PL("#a8a49b"))
        [f.box(G, -1.9, -1.5, YT, YT + 1.35, z + s - .14, z + s + .14, PL("#b53a2c"), skip="d") for s in (-.75, .75)]; f.box(G, -1.75, -1.45, YT + .75, YT + 1.15, z - 1.15, z + 1.15, PL("#dcae2b"), skip="")
        for y, w in ((5.2, .02), (6.15, .02)): [bar((a, YT + y, z), (b, YT + y, z), w, blk, G) for a, b in step(-1, 302, 50)]
    for a, b in step(-1.5, 302, 30): f.box(G, a, b, YT - .1, .02, -12.18, -12.1, conc, skip="dt")
    f.box(G, -1.6, -1.45, YT - .1, .02, OLD0, -HW, conc, skip="d")
    lat = PL("#a3aaad")
    for x in (50.6, 77.8, 124.7, 166.6, 207.8, 245.1, 276.7, 300.2):                    # 전차선 빔
        zE = 6.2 if x < 60 else 4.9 if x < 100 else 4.6
        for z in (zE, -20.4): f.box(G, x - .2, x + .2, YT, YT + 8.6, z - .2, z + .2, lat, skip="d")
        f.box(G, x - .2, x + .2, YT + 7.7, YT + 8.2, -20.4, zE, lat, skip=""); [(bar((x, YT + 7.7, z - .93), (x, YT + 6.2, z), .05, lat), bar((x, YT + 6.3, z - .93), (x, YT + 5.25, z + .3), .04, lat)) for z in TR]
    # 지붕 없는 옛 승강장
    for a, b in step(-1, 297, 30): flat(G, a, b, OLD1, OLD0, YP, old)
    f.box(G, -1, 297, YT, YP - .005, OLD0 - .3, OLD0, conc, skip="dt"); f.box(G, -1, 297, -.1, YP - .005, OLD1, OLD1 + .3, conc, skip="dt")
    for x in np.arange(38, 294, 5.0): arch(x - 1.73, x + 1.73, OLD0 - .4, x < 75)
    for a, b in step(36, 296, 20): bar((a, YP + 1.0, OLD1 + .25), (b, YP + 1.0, OLD1 + .25), .05, sil, G); bar((a, YP + .14, OLD1 + .25), (b, YP + .14, OLD1 + .25), .04, sil, G)
    for x in np.arange(36, 110, .5): bar((x, YP, OLD1 + .25), (x, YP + 1.0, OLD1 + .25), .025, sil, D)
    for x in np.arange(58, 290, 22): q = f.uv(x, -15.2); cone_(G, *q, YP, .06, .05, 5.0, wht, n=8); bar((x, YP + 5.2, -13.9), (x, YP + 5.2, -16.5), .05, wht, G); [f.box(G, x - .12, x + .12, YP + 5.14, YP + 5.26, z - .3, z + .3, wht, skip="") for z in (-13.8, -16.6)]
    for x in np.arange(184, 297, 16): q = f.uv(x, CZ); cone_(G, *q, YP, .07, .06, 5.2, wht, n=8); [f.box(G, x - .13, x + .13, YP + 5.3, YP + 5.42, CZ + s * 1.45 - .35, CZ + s * 1.45 + .35, wht, skip="") for s in (-1, 1)]; bar((x, YP + 5.3, CZ - 1.3), (x, YP + 5.3, CZ + 1.3), .05, wht, G)
    for x in np.arange(37, 57, 3.9):
        for z in (-13.2, -16.9): q = f.uv(x, z); cone_(G, *q, YP, .11, .11, 3.5, wht, n=10)
        bar((x, YP + 3.5, -12.5), (x, YP + 3.5, -17.6), .09, wht, G); bar((x, YP + 3.85, -12.5), (x, YP + 3.85, -17.6), .06, wht, G)
    [bar((37, YP + 3.7, z), (56.6, YP + 3.7, z), .07, wht, G) for z in (-13.2, -16.9)]
    f.box(G, 1.0, 34.3, YP, YP + 2.9, -17.7, -13.6, M("#c9cdcc", "rib"), skip="dt"); f.quad(G, [(.7, YP + 2.95, -13.2), (34.6, YP + 2.95, -13.2), (34.6, YP + 3.55, -18.4), (.7, YP + 3.55, -18.4)], M("#3f8fc6", "rib")); f.box(G, .7, 34.6, YP + 2.85, YP + 2.96, -13.3, -13.2, PL("#3a7fb0"), skip="b"); [f.box(G, x - .6, x + .6, YP + 1.1, YP + 2.1, -13.6, -13.57, PL("#5f6f79"), skip="b") for x in (12, 22, 28.2, 31)]
    # 대기실(파란 지붕과 유리 상자)
    f.box(G, 158.9, 176.9, YP + 2.75, YP + 2.93, CZ - 2.05, CZ + 2.65, M("#3b86c4", "rib"), skip=""); [f.box(G, a, b, YP + .1, YP + 2.65, c, d, tagged(PL("#7f9d97"), 255 - 255 + 60) if False else PL("#8fb0aa"), skip="") for a, b, c, d in ((165.4, 172.6, CZ - 1.52, CZ - 1.48), (165.4, 172.6, CZ + 2.18, CZ + 2.22), (165.38, 165.42, CZ - 1.5, CZ + 2.2), (172.58, 172.62, CZ - 1.5, CZ + 2.2))]; [bar((x, YP, z), (x, YP + 2.75, z), .09, grn2, G) for x in (159.6, 161.8, 165.4, 169, 172.6, 174.4, 176.2) for z in (CZ - 1.5, CZ + 2.2)]
    # 나무 띠(옛 승강장 서쪽)는 잎나무로: 자리만 돌려줘요
    R = np.random.default_rng(5); return [[round(float(v), 2) for v in (f.uv(x, z)[0], -.05, f.uv(x, z)[1], h)] + [0] for x, z, h in [(x + R.uniform(-1, 1), R.uniform(-22.8, -20.4), R.uniform(3.6, 5.6)) for x in np.arange(44, 296, 6.5)]]
