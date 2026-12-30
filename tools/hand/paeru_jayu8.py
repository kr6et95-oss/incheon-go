"""구역 J8: 광장 어귀에서 한미수교100주년기념탑으로 오르는 칠한 길 — 하늘색 조각돌 갈림목, 다듬돌 벽 사이 길, 탑 서쪽 넓은터. (2026-12-30)

자리: 위성사진(카카오, 2.5배)에서 길·돌벽 사이 길·칠한 터의 줄을 재고, 사진 다섯 장(여행 누리집·신문·블로그, 구글 이미지 미리보기)으로 벽 높이와 바닥 무늬를 맞췄어요. 기념탑의 푸른 날과 마당은 전에 지은 그대로예요.
높이: 광장 어귀 거리사진에서 본 길 기울기와 카카오 자전거 길의 고도(광장 57 · 넓은터 65 · 기념탑 67)를 맞대어 셈했어요.
어림한 것: 칠한 조각돌 한 장 한 장의 모양과 빛깔 자리, 화분벽 안 나무의 자리, 길 북쪽 낮은 담의 높이, 별 그림에서 넓은터까지의 길 바닥(나무에 가려 띄엄띄엄 보여요), 넓은터 둘레 바윗돌의 수.
비운 것: 돌벽의 다른 글씨."""
from cnkit import *
from paeru_jayu1 import fence_, bench, hedge
from paeru_jayu2 import tw
from paeru_jayu4 import rockw, lamp1b
from jayu_zones import Z8
ZONE = Z8
PC = [(395.5, -1.6), (391.4, -3.4), (386, -6.2), (380, -9.3), (373, -12.9), (366, -16.2), (360, -18.9), (352, -22.4), (344, -25.6), (336, -28.6), (328, -31.6), (320, -34.5), (314, -36.8), (309, -39.0)]      # 칠한 길 가운데
HW = ([392.4, 386, 380, 360, 309], [3.15, 2.85, 2.7, 2.75, 2.75])
PY = ([309, 322, 346, 354, 360, 366, 373, 380, 386, 391.4], [57.7, 57.7, 57.6, 57.15, 56.5, 55.4, 53.9, 52.4, 51.2, 50.35])
W0, W1 = np.array([357.6, -25.0]), np.array([336.0, -47.7]); WU = (W1 - W0) / np.hypot(*(W1 - W0)); WN = np.array([-WU[1], WU[0]]); WN = WN if WN[0] > 0 else -WN; WL = float(np.hypot(*(W1 - W0))); WW = 1.65                      # 돌벽 사이 길: 어귀 → 마당, WN: 동쪽
WY = lambda s: float(np.interp(s, [-7.5, -4.5, -2, 0, 6, 13, 18, 25, WL, 40], [56.1, 56.4, 56.6, 56.72, 57.1, 57.42, 57.36, 56.75, 56.4, 56.4])); wp = lambda s, d: tuple(map(float, W0 + WU * s + WN * d)); TOP = lambda s: float(np.interp(s, [0, 13, WL], [58.05, 58.15, 58.2]))
PLZ = [(309.0, -36.3), (306.6, -36.7), (300.2, -36.3), (295.9, -35.4), (291.5, -37.4), (292.4, -40.6), (294.9, -43.4), (298.2, -46.4), (298.6, -50), (307, -52), (309.4, -50.3), (308.4, -46.4), (308.6, -41.7)]
CTL = [(392.5, -10, 50.7), (396, -12.6, 50.2), (386, -1.8, 51.2), (389.4, -1.0, 50.45), (382, -3.8, 52.0), (378, -5, 52.6), (370, -7.5, 53.2), (362, -10, 53.5), (355, -13, 54.4), (348, -17, 56.4), (340, -21.5, 57.2), (330, -25.5, 57.5), (320, -29, 57.5), (308, -33, 57.4), (300, -33, 57.4), (292.4, -27.4, 55.75), (292.6, -26.2, 55.75), (293.9, -30.3, 56.7), (294.9, -28.6, 57.0), (296.4, -28.0, 57.4), (297, -31.5, 57.35), (290, -31, 55.6), (289, -36, 56.3), (290, -42, 57.0), (296, -46.5, 57.5), (303, -45, 57.7), (310, -44, 57.4), (314, -46.5, 56.45),
       (325, -42, 57.7), (340, -34, 57.7), (346, -44, 57.7), (352, -38, 57.7), (360, -31, 57.7), (370, -24, 57.4), (380, -18.5, 55.2), (390, -14, 51.4)]
GONE = [([(293.1, -28.5), (294.8, -28.5), (294.8, -26.6), (293.1, -26.6)], [(293, -28.5, 57.3), (295, -28.5, 57.3), (294, -26.5, 57.3)])]          # 받침 없이 떠 있던 옛 판

def build():
    h = Hand("j8", ZONE, CTL, seed=1982, join="paeru_jayu8"); h.snap = 1; W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; Pg = lambda q: Polygon(q).buffer(0)
    pc = curve(PC, 3); T_ = np.gradient(np.array(pc), axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]; N_ = np.where((N_[:, 1] < 0)[:, None], N_, -N_)      # N_: 북쪽
    hw = lambda x: float(np.interp(x, HW[0][::-1], HW[1][::-1])); off = lambda e, s: [tuple(np.array(p) + n * s * (hw(p[0]) + e)) for p, n in zip(pc, N_)]; py = lambda x: float(np.interp(x, *PY))
    pn, ps = off(0, 1), off(0, -1); LN, LC = LineString(pn), LineString(pc)
    # 돌벽 줄: 어귀에서 길 북쪽 턱과 만나는 자리
    far = lambda d: LineString([wp(-13, d), wp(WL, d)]); mW, mE = (far(s * WW).intersection(LN) for s in (-1, 1)); mW, mE = (np.array((g if g.geom_type == "Point" else g.geoms[0]).coords[0]) for g in (mW, mE)); sW, sE = float((mW - W0) @ WU), float((mE - W0) @ WU)
    wW, wE = [tuple(mW), wp(WL - .55, -WW)], [tuple(mE), wp(WL + .3, WW)]
    # ── 단 ──
    gapf = lambda x, z: 56.4 + 1.3 * np.clip((np.hypot(np.asarray(x, float) - 314.2, np.asarray(z, float) + 46.4) - .6) / 9.6, 0, 1)                # 넓은터: 마당 들어가는 틈으로 비스듬히 낮아져요
    path_ = Pg([*off(.3, 1), *off(.3, -1)[::-1]]).intersection(h.Z); walk_ = Pg([tuple(mW - WU * 1.2), wp(WL - .9, -WW), (333.2, -45.6), (333.2, -47.2), (336.3, -49.7), wp(WL + .3, WW), tuple(mE - WU * 1.2)]).buffer(.3, join_style=2).difference(path_).intersection(h.Z)
    pl = h.level(path_, [(p[0] + n[0] * d, p[1] + n[1] * d, min(py(p[0]), float(gapf(p[0] + n[0] * d, p[1] + n[1] * d)))) for p, n in list(zip(pc, N_))[::2] for d in (-2.6, 0, 2.6)]); wl = h.level(walk_, [(*wp(s, d), WY(s)) for s in np.linspace(sE - .5, WL, 12) for d in (-WW, WW)] + [(334.2, -46.6, 56.4)], fit=False)
    plz = h.level(Pg(PLZ).buffer(.2, join_style=2).union(Pg([(308.4, -42.2), (307.9, -36.4), (309.2, -38.4), (311.8, -40.2), (311.0, -40.95), (314.3, -44.5), (314.6, -44.9), (314.6, -48), (312.1, -47.8), (309.4, -50.3), (308.4, -46.4)])).union(LineString([(311.0, -40.9), (314.3, -44.5)]).buffer(.3, cap_style=2)).difference(path_).intersection(h.Z), gapf); ent = Pg([(310, -43), (312, -43), (314.6, -44.9), (314.6, -48), (310.5, -47.5)]).intersection(plz)
    m1 = h.level(Pg([*wW, wp(WL - .9, -WW - .5), (334.6, -45.2), (314.6, -45.2), (311.0, -40.9), *[p for p in pn if p[0] < mW[0] and p[0] > 310.8][::-1]]).difference(unary_union([walk_, path_, plz])).intersection(h.Z), [(*wp(s, -WW - .4), TOP(s) - .12) for s in (sW, 6, 13, 20, 28)] + [(p[0], p[1] - .3, 57.98) for p in pn if 311 < p[0] < mW[0]][::3] + [(330, -40, 58.2), (320, -42, 58.15), (340, -37, 58.25), (316, -43.6, 58.0), (326, -43.6, 58.0), (333, -44, 58.02), (316, -45, 57.97), (326, -45, 57.97), (333, -45, 57.98)], fit=False)
    nh = lambda x: float(np.interp(x, [mE[0], mE[0] + 8, 374, 384, 391.6], [TOP(0) - py(mE[0]), 1.3, .95, .75, .55]))                                     # 길 북쪽 담 높이
    n2 = [p for p in pn if mE[0] - .01 <= p[0] < 391.7]; n2 = [tuple(mE), *n2[::-1]]
    m2 = h.level(Pg([*wE[::-1], *n2[1:], (391.9, -7.4), (394.6, -9.9), (398.4, -13.6), (392.4, -16.5), (385, -19.7), (377, -23.7), (370, -27.3), (363.5, -30.7), (357.6, -35.9), (351.5, -42.5), (346, -47.7), (340.6, -49.7), wp(WL + .3, WW + .4)]).difference(unary_union([walk_, path_])).intersection(h.Z), [(*wp(s, WW + .4), TOP(s) - .12) for s in (0, 6, 13, 20, 28)] + [(p[0] + .1, p[1] - .4, py(p[0]) + nh(p[0]) - .1) for p in n2[2::3]] + [(352, -36, 57.95), (362, -28, 57.75), (370, -23.5, 57.4), (378, -18.5, 55.8), (386, -14.2, 53.0), (391.4, -12.4, 51.0), (388, -18.1, 51.3), (391.6, -16.4, 50.4), (384, -19.6, 52.8), (378, -22.9, 54.9), (395.2, -12.6, 50.35)])
    br = Pg([(286.9, -31.8), (291.9, -27.7), (296.1, -33.4), (295.9, -35.4), (291.5, -37.4)]).intersection(h.Z).difference(plz)
    brl = h.level(br, [(289.3, -29.9, 55.55), (287.3, -31.5, 55.5), (291.6, -28.2, 55.6), (291.3, -33.0, 56.7), (289.4, -34.4, 56.65), (293.6, -31.2, 56.7), (293.6, -36.6, 57.66), (291.7, -37.2, 57.66), (295.7, -35.6, 57.66), (295.9, -33.6, 57.4)])
    # ── 바닥 ──
    h.add("alley", path_, on=pl, col="#8a8681", mat="asph"); h.add("stone", walk_, on=wl, col="#aeaca5", mat="bpave", lift=.02); h.add("alley", plz, on=plz, col="#8a8681", mat="asph")
    o, d = np.array([289.4, -29.8]), np.array([4.0, -6.6]); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); red = [Pg([o + d * a_ + n * c_ for a_, c_ in ((i * 2, j * 2), (i * 2 + 2, j * 2), (i * 2 + 2, j * 2 + 2), (i * 2, j * 2 + 2))]) for i in range(-3, 7) for j in range(-3, 3) if (i + j) % 2 == 0]
    h.add("brickred", unary_union(red).intersection(br), on=brl, col="#a5644f", mat="bpave", lift=.02); h.add("walk", br, on=brl, col="#c9ad83", mat="bpave", lift=.02)
    h.walls.append(LineString([(314.2, -45.0), (334.6, -45.0)])); w1 = unary_union([LineString(q).buffer(.24, cap_style=2, join_style=2) for q in (wW, wE, n2, [p for p in pn if 311 < p[0] <= mW[0]], [(311.0, -40.9), (314.3, -44.5)], [(314.6, -44.6), (334.6, -44.6)])]); h.add("soil", m1, on=m1, col="#6b5b3f"); h.add("soil", m2, on=m2, col="#6b5f42")
    h.add("scrub", h.Z.difference(h.used), col="#6d6840")
    # ── 칠: 하늘색 조각돌(불규칙한 네모·다섯모) ──
    q = np.random.default_rng(82)
    def crazy(g, cols, s=.52, gap=.035, keep=1.0, tone=.06):
        if g.is_empty: return
        b = g.bounds; P = np.array([(x + q.uniform(-.34, .34) * s, z + q.uniform(-.34, .34) * s) for x in np.arange(b[0] - s, b[2] + s, s) for z in np.arange(b[1] - s, b[3] + s, s * .8)])
        for c in shapely.voronoi_polygons(shapely.MultiPoint(P)).geoms:
            k = c.representative_point()
            if not g.contains(k) or q.uniform() > keep: continue
            t = c.buffer(-gap, join_style=2).intersection(g)
            if t.area > .02: h.paint(t, shade_(cols[int(q.integers(len(cols)))], q.uniform(-tone, tone)), lift=.006, trim=False)
    BL, GN = ("#86aeb6", "#93bbc0", "#7aa4ae"), ("#aebd9c", "#bcc4a0", "#a2b99d"); blob = lambda x, z, a, b, r=0.: shapely.affinity.rotate(shapely.affinity.scale(Point(x, z).buffer(1, 24), a, b), math.degrees(r))
    star = unary_union([Pg([(360.6 + .9 * math.cos(t + .5), -20.0 + .9 * math.sin(t + .5)), (360.6 + 4.3 * math.cos(t), -20.0 + 3.3 * math.sin(t)), (360.6 + .9 * math.cos(t - .5), -20.0 + .9 * math.sin(t - .5))]) for t in (.25, 1.3, 2.35, 3.4, 4.45, 5.5)]).union(blob(360.6, -20.0, 1.9, 1.5)); inn = path_.buffer(-.35)
    crazy(star.intersection(inn), BL); crazy(blob(325, -33.4, 4.6, 1.5, .35).union(blob(331.5, -30.6, 2.6, 1.2, .35)).intersection(inn), BL); crazy(blob(313.2, -37.6, 4.0, 1.5, .4).intersection(inn), GN)
    top_ = plz.buffer(-.45).difference(Pg([(290, -48.3), (311, -48.3), (311, -60), (290, -60)])); gr = blob(306.4, -42.2, 3.0, 2.4, .5); crazy(top_.difference(gr), BL, .6); crazy(top_.intersection(gr), GN, .6)
    for a_, b_, c_ in (((388.5, -4.4), (382.0, -9.6), "#a9bda9"), ((383.0, -6.3), (376.5, -12.4), "#9fb7bd"), ((377.0, -10.0), (370.0, -15.6), "#a9bda9")): h.paint(Pg([a_, b_, (b_[0] + 1.4, b_[1] + .9)]).intersection(inn), c_, lift=.005, trim=False)
    for s in np.arange(sE + 1.2, WL, 2.3): h.paint(LineString([wp(s, -WW), wp(s, WW)]).buffer(.11, cap_style=2).intersection(walk_.buffer(-.32)), "#c9c6bd", lift=.005, trim=False)
    h.bake()
    # ── 돌벽 ──
    ST, CAP = "#c3bba9", "#b9b3a6"; LW, LE = LineString(wW), LineString(wE)
    for L, s0, sd in ((wW, sW, -1), (wE, sE, 1)): h.wall(L, lambda v, s0=s0: TOP(max(0, s0 + v)), ST, mat="ashlar", th=.42, side=tw(L, wp(12, sd * 6)), y0=lambda v, s0=s0: WY(s0 + v) - .5, capc=CAP, caph=.12, step=1.1)
    a = [p for p in pn if 311.2 < p[0] <= mW[0] - .05]; a = [tuple(mW), *a]; h.wall(a, lambda v: 58.1, ST, mat="ashlar", th=.4, side=tw(a, (335, -40)), y0=lambda v: py(LineString(a).interpolate(v).x) - .9, capc=CAP, caph=.12, step=1.4)
    ce = [(314.2, -44.35), (314.2, -45.66)]; h.wall(ce, lambda v: 58.1, ST, mat="ashlar", th=.3, side=tw(ce, (320, -45)), y0=56.0, capc=CAP, caph=.12, step=1.0); pb = [a[-1], (314.3, -44.5)]; h.wall(pb, lambda v: 58.1, ST, mat="ashlar", th=.42, side=tw(pb, (322, -41)), y0=56.0, capc=CAP, caph=.12, step=1.0); sb = [(314.6, -44.4), (334.6, -44.4)]; h.walls.append(LineString(sb))
    h.wall(n2, lambda v: (lambda x: py(x) + nh(x))(LineString(n2).interpolate(v).x), ST, mat="ashlar", th=.4, side=tw(n2, (372, -24)), y0=lambda v: py(LineString(n2).interpolate(v).x) - .5, capc=CAP, caph=.1, step=1.2)
    for L, dd in ((ps, .3), ([p for p in PLZ[:4]], .3), (PLZ[4:8], .3)): h.wall(L, lambda v, L=L: (lambda c: max(h.gy(*c) + .14, h.gy(*(c + (np.array((-.25, .55)) if L is ps else 0))) + .06))(np.array(LineString(L).interpolate(v).coords[0])), "#bdb9ae", mat="stone", th=.2, side=tw(L, (340, -10) if L is ps else (300, -28) if L[0][0] > 305 else (285, -46)), y0=lambda v, L=L: h.gy(*(np.array(LineString(L).interpolate(v).coords[0]))) - .6, step=1.3)
    e = np.array([4.0, -6.6]); e /= np.hypot(*e); [h.wall(L, lambda v, L=L: h.gy(*LineString(L).interpolate(v).coords[0]) + .13, "#bdb9ae", mat="stone", th=.2, side=tw(L, t_), y0=lambda v, L=L: h.gy(*LineString(L).interpolate(v).coords[0]) - .6, step=1.2) for L, t_ in (([(287.5, -31.4), (291.5, -37.4)], (285, -37)), ([(291.7, -28.0), (296.0, -33.6), (295.9, -35.4)], (300, -30)))]
    # 북동쪽 벽 어귀의 검은 돋을글자
    s1 = sE + 2.5; o = np.array(wp(s1, WW)); f = Fr(o, -WU, -WN); y = (WY(s1) + TOP(s1)) / 2; W.sign(f, 0, y + .16, .03, 4.3, .5, "한미수교100주년기념탑", ("#c3bba9", "#24221f"), bare=True); W.sign(f, 0, y - .2, .03, 3.6, .2, "The Korea-U.S.A. Centennial Monument", ("#c3bba9", "#24221f"), bare=True)
    # ── 나무와 떨기나무, 바윗돌, 등, 걸상 ──
    for x, z, H, k in ((352.6, -26.2, 12.5, "plane"), (360.4, -26.8, 13.5, "plane"), (347.4, -33.0, 10.5, "pine"), (356.2, -33.2, 11.5, "pine"), (341.6, -36.2, 10.5, "zelkova"), (349.6, -40.6, 11.0, "pine"), (335.6, -35.0, 11.0, "plane"), (328.4, -38.6, 10.0, "zelkova"), (321.2, -40.4, 9.5, "pine"), (315.4, -41.2, 7.5, "pine"), (366.6, -24.4, 12.0, "zelkova"), (373.6, -21.0, 11.5, "zelkova"), (381.2, -17.2, 11.0, "zelkova"), (388.4, -13.6, 10.5, "zelkova"),
                       (385.0, -2.4, 9.5, "cherry"), (376.8, -6.0, 10.5, "zelkova"), (368.6, -9.6, 10.0, "plane"), (360.6, -12.6, 11.0, "zelkova"), (352.4, -16.6, 11.0, "plane"), (344.0, -21.2, 10.5, "zelkova"), (333.6, -25.0, 10.5, "zelkova"), (323.6, -28.8, 10.0, "plane"), (311.6, -33.0, 11.5, "plane"), (301.0, -33.8, 11.0, "zelkova"), (290.2, -40.6, 11.0, "plane"), (288.6, -35.4, 10.0, "zelkova"), (296.0, -47.4, 10.5, "zelkova"), (393.6, -12.2, 9.8, "zelkova")): h.tree(x, z, H, k)
    ok = lambda g, d: g.difference(w1.buffer(.35)).buffer(-d)
    for g, s, dn, r0, r1 in ((m1, 11, 1.7, .5, .95), (m2, 12, 2.1, .45, .9)):
        for x, z in h.scatter(ok(g, .15), dn, s, .1): q.uniform() < .8 and bush_mark(D, x, h.gy(x, z) + .12, z, q.uniform(r0, r1), "shrub", .85)
    for L in (LW, LE):
        for v in np.arange(1.2, L.length - 2, 1.15): p = np.array(L.interpolate(v).coords[0]) + WN * (-1 if L is LW else 1) * .95; bush_mark(D, float(p[0]), h.gy(*p) + .15, float(p[1]), q.uniform(.55, .85), "shrub", .9)
    sv = h.Z.difference(unary_union([path_, plz, walk_, m1, m2, ent, br])).buffer(-.7)
    for x, z in h.scatter(sv, 2.3, 13, .1): q.uniform() < .62 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.38, .75), "shrub", .75)
    for x, z in ((309.8, -35.6), (308.4, -35.2), (306.6, -35.5), (304.4, -35.0), (302.2, -35.2), (299.8, -34.9), (297.6, -34.3), (290.6, -37.6), (290.9, -39.4), (291.4, -41.2), (292.6, -42.8), (294.0, -44.4), (295.8, -46.0), (289.6, -36.0), (288.6, -34.4)): rockw(G, (x, z), q.uniform(.7, 1.2), q.uniform(.5, .8), h, q)
    lamp1b(h, *wp(sE + .2, WW + 1.0), 4.4); lamp1b(h, *wp(WL - 4, WW + 1.1), 3.4); lamp1b(h, 371.0, -10.6, 4.2); lamp1b(h, 340.6, -23.6, 4.2); lamp1b(h, 315.8, -33.4, 4.2)
    for x, z, dd in ((377.6, -7.2, (.45, -.9)), (346.8, -20.9, (.38, -.92)), (322.6, -30.2, (.35, -.94))): bench(h, x, z, dd)
    h.W.lines += [[round(a_[0], 2), round(a_[1], 2), round(math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0]), 3), round(math.dist(a_, b_), 1)] for a_, b_ in (((386, -6.4), (366, -16.0)), ((350, -23.2), (314, -36.6)), (wp(3, -.6), wp(26, -.6)))]
    return h

rim = lambda L, d=.2: LineString(L).buffer(d, cap_style=2, join_style=2)
def shade_(c, k):
    c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return "#%02x%02x%02x" % tuple(int(np.clip(v * (1 + k), 0, 255)) for v in c)
