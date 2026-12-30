"""구역 J8: 광장 어귀에서 한미수교100주년기념탑으로 오르는 칠한 길 — 하늘색 조각돌 갈림목, 돌벽 사이 비탈길, 탑 서쪽 넓은터, 벽돌길 윗머리, 기념탑(jayu_monument.py). (2026-12-30)

자리: 위성사진(카카오, 2.5배)과 OSM 산책길 도형에서 길·비탈·칠한 터·마당의 줄을 재고, 사진 열다섯 장(신문·블로그·여행 누리집, 구글 이미지 미리보기)으로 벽 높이와 바닥 무늬를 맞췄어요.
높이: 광장 어귀 거리사진의 길 기울기, 비탈길 사진의 소실점(11~14 %), 카카오 자전거 길의 고도(광장 57 · 넓은터 65 · 기념탑 67)를 맞대어 셈했어요.
어림한 것: 칠한 얼룩의 정확한 테두리, 화분벽 안 나무의 자리, 길 북쪽 낮은 담의 높이, 별 그림에서 넓은터까지의 길 바닥(나무에 가려 띄엄띄엄 보여요), 바윗돌의 수, 운동 기구의 자리, 넓은터 북쪽에서 서쪽으로 내려가는 길(첫머리만 지었어요).
비운 것: 비석과 명판의 작은 글씨."""
from cnkit import *
from paeru_jayu1 import fence_, bench, hedge
from paeru_jayu2 import tw
from paeru_jayu4 import rockw, lamp1b
from jayu_zones import Z8, Z9, Z10
import jayu_monument as MN
import jayu_brick as BK
ZONE = Z8
PC = [(395.5, -1.6), (391.4, -3.4), (386, -6.2), (380, -9.3), (373, -12.9), (366, -16.2), (360, -18.9), (352, -22.4), (344, -25.6), (336, -28.6), (328, -31.6), (320, -34.5), (314, -36.8), (306, -40.2)]      # 칠한 길 가운데
HB = ([392.4, 386, 380, 360, 309], [3.15, 2.85, 2.7, 2.75, 2.75])
PY = ([309, 314, 325, 336, 346, 354, 360, 366, 373, 380, 386, 391.4], [59.22, 59.12, 58.75, 58.2, 57.5, 56.8, 56.15, 55.25, 53.85, 52.4, 51.2, 50.35])
W1 = MN.O; WU, WN = MN.A, MN.B; WL = 36.4; W0 = W1 - WU * WL; WW = 1.7                                        # 돌벽 사이 비탈길: 어귀(0) → 마당(WL), WN: 북동
_i = lambda x, y: (lambda s: float(np.interp(s, x, y)))
WY = _i([-7.5, -4.5, -2, 0, 6, 32, 35, 60], [55.72, 56.0, 56.2, 56.42, 57.05, 59.93, 60.1, 60.1]); wp = lambda s, d: tuple(map(float, W0 + WU * s + WN * d))
TE = _i([-9, -2.6, 1.5, 8, 14, 30, 32.8, WL], [57.45, 57.45, 57.95, 58.95, 59.7, 61.55, 61.85, 61.55]); TO = _i([-3, .5, 3, 8, 14, 30, 32.8, WL], [57.4, 57.45, 57.85, 58.65, 59.4, 61.3, 61.65, 61.55])      # 벽 윗면(갓돌 밑): 동쪽 · 서쪽
pf = lambda x, z: np.minimum(57.55 + .12 * ((np.asarray(x, float) - 292.5) * .8 - (np.asarray(z, float) + 37.5) * .6), 60.0)                      # 넓은터: 북동쪽으로 오르는 비탈
PLZ = [(308.6, -36.9), (305.8, -36.5), (302.7, -36.9), (299.3, -36.7), (296.2, -35.5), (291.4, -37.4), (293.0, -40.6), (295.4, -43.8), (298.0, -47.1), (300.2, -50.2), (300.4, -51.4), (309.9, -51.2), (310.0, -49.2), (309.2, -47.4), (308.3, -45.5), (307.2, -43.2), (307.3, -42.0), (308.4, -41.3), (309.8, -40.9)]
NOSE = [(310.2, -40.75), (308.4, -41.3), (307.3, -42.0), (307.2, -43.2), (308.3, -45.5), (309.2, -47.4), (310.0, -49.2), (309.9, -51.2), (308.9, -53.1), (306.9, -54.5), (299.6, -58.8), (292.6, -62.0)]      # 화분벽 코와 서쪽 길 옆 축대(앞면)
WPT = [(300.4, -51.4), (299.6, -52.3), (295.4, -55.4), (289.8, -58.6), (292.7, -62.05), (299.6, -58.8), (306.9, -54.5), (308.9, -53.1), (309.9, -51.2)]                                              # 서쪽으로 내려가는 길 첫머리
BP0, BP1 = np.array([289.1, -29.7]), np.array([293.8, -36.7])                                                  # 벽돌길 가운데 줄(아래 → 위)
CTL = [(392.5, -10, 50.7), (396, -12.6, 50.2), (386, -1.8, 51.2), (389.4, -1.0, 50.45), (382, -3.8, 52.0), (378, -5, 52.6), (370, -7.5, 53.3), (362, -10, 53.8), (355, -13, 54.8), (348, -17, 56.0), (340, -21.5, 57.3), (330, -25.5, 57.9), (320, -29, 58.3), (308, -33, 58.4), (300, -33, 57.8), (292.4, -27.4, 55.75), (292.6, -26.2, 55.75), (293.9, -30.3, 56.7), (294.9, -28.6, 57.0), (296.4, -28.0, 57.4), (295.62, -25.64, 57.03), (295.16, -25.45, 56.54), (294.68, -25.31, 56.12), (294.2, -25.17, 55.78), (293.72, -25.03, 55.4), (293.24, -24.89, 55.14), (297, -31.5, 57.35), (290, -31, 55.6), (289, -36, 56.3), (290, -42, 57.0), (294, -46.5, 57.9), (297.4, -50.8, 58.4), (294, -54, 57.6),
       (325, -42, 61.0), (340, -34, 59.9), (346, -44, 61.0), (352, -38, 59.5), (360, -31, 58.3), (370, -24, 57.2), (380, -18.5, 55.2), (390, -14, 51.4), (325, -62, 60.5), (322, -86, 58.6), (349, -62, 58.6), (302, -72, 58.6), (306, -88.4, 57.8)]
GONE = [([(293.1, -28.5), (294.8, -28.5), (294.8, -26.6), (293.1, -26.6)], [(293, -28.5, 57.3), (295, -28.5, 57.3), (294, -26.5, 57.3)])]          # 아래에서 새로 세우는 비석

def build():
    h = Hand("j8", ZONE, CTL, seed=1982, join="paeru_jayu8", free=[Z9, Z10]); h.snap = 1; W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; Pg = lambda q: Polygon(q).buffer(0)
    pc = curve(PC, 3); T_ = np.gradient(np.array(pc), axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]; N_ = np.where((N_[:, 1] < 0)[:, None], N_, -N_)      # N_: 북쪽
    hw = lambda x: float(np.interp(x, HB[0][::-1], HB[1][::-1])); off = lambda e, s: [tuple(np.array(p) + n * s * (hw(p[0]) + e)) for p, n in zip(pc, N_)]; py = lambda x: float(np.interp(x, *PY))
    pn, ps = off(0, 1), off(0, -1); LN, LC = LineString(pn), LineString(pc)
    far = lambda d: LineString([wp(-13, d), wp(WL, d)]); mW, mE = (far(s * WW).intersection(LN) for s in (-1, 1)); mW, mE = (np.array((g if g.geom_type == "Point" else g.geoms[0]).coords[0]) for g in (mW, mE)); sW, sE = float((mW - W0) @ WU), float((mE - W0) @ WU)
    wW, wE = [tuple(mW), wp(WL - .55, -WW), MN.SWL[0]], [tuple(mE), wp(WL - .55, WW), MN.NEL[0]]
    # ── 단 ──
    plz0 = Pg(PLZ); path_ = Pg([*off(.3, 1), *off(.3, -1)[::-1]]).difference(plz0.union(Pg(NOSE[:8] + [(318, -49), (318, -41)]))).intersection(h.Z); walk_ = Pg([tuple(mW), wp(WL + .3, -WW), wp(WL + .3, WW), tuple(mE)]).buffer(.01).union(unary_union([LineString([tuple(mW + WU * .3), wp(WL + .3, -WW)]), LineString([tuple(mE + WU * .3), wp(WL + .3, WW)])]).buffer(.3, cap_style=2)).difference(MN.COURT).intersection(h.Z); path_ = path_.difference(walk_)
    ct, tr = MN.levels(h)
    pl = h.level(path_, [(p[0] + n[0] * d, p[1] + n[1] * d, py(p[0])) for p, n in list(zip(pc, N_))[::2] for d in (-2.6, 0, 2.6)]); wl = h.level(walk_, [(*wp(s, d), WY(s)) for s in np.r_[np.linspace(sE - .5, 8, 7), np.linspace(11, WL, 9)] for d in (-WW, WW)], fit=False)
    plz = h.level(plz0.buffer(.25, join_style=2).union(Pg(WPT).buffer(.25, join_style=2)).difference(path_).intersection(h.Z), lambda x, z: np.minimum(pf(x, z), 59.9 - .09 * np.maximum(0, (305.5 - np.asarray(x, float)) * .9 + (-52.5 - np.asarray(z, float)) * .45))); wpt = Pg(WPT).buffer(.25, join_style=2).intersection(plz)
    br = Pg([(286.9, -31.8), (291.9, -27.7), (296.1, -33.4), (295.9, -35.4), (291.5, -37.4)]).intersection(h.Z).difference(plz)
    brl = h.level(br, [(289.3, -29.9, 55.55), (287.3, -31.5, 55.5), (291.6, -28.2, 55.6), (291.3, -33.0, 56.6), (289.4, -34.4, 56.5), (293.6, -31.2, 56.7), (293.6, -36.6, 57.55), (291.7, -37.2, 57.45), (295.7, -35.6, 57.65), (295.9, -33.6, 57.3)])
    st = LineString([MN.ST_B, MN.ST_T]); t_ = np.array(MN.ST_B) - np.array(MN.ST_T); t_ /= np.hypot(*t_); land = h.level(LineString([tuple(np.array(MN.ST_B) - t_ * .1), tuple(np.array(MN.ST_B) + t_ * 1.6)]).buffer(1.7, cap_style=2).intersection(h.Z), 57.8); stz = st.buffer(1.6, cap_style=2).difference(tr.union(land)); h.level(stz, [(*MN.ST_B, 57.55), (*MN.ST_T, MN.YT - .25), (MN.ST_B[0] + .9, MN.ST_B[1] - .42, 57.55), (MN.ST_T[0] + .9, MN.ST_T[1] - .42, MN.YT - .25)], fit=False)
    # 심은 땅: 비탈 벽·마당 담·날 밑동·북쪽 담 뒤의 높이를 이은 한 언덕
    nh = _i([mE[0], mE[0] + 1.6, mE[0] + 5, 374, 384, 391.6], [TE(sE) - py(mE[0]), TE(sE) - py(mE[0] + 1.6), 1.35, .95, .75, .55]); lowb = _i([309, 312.5, 320, 345, mW[0]], [.42, .34, .30, .42, .5])      # 길 북쪽 담 높이
    n2 = [p for p in pn if mE[0] - .01 <= p[0] < 391.7]; n2 = [tuple(mE), *n2[::-1]]; ns = [p for p in pn if 310.4 < p[0] <= mW[0] - .05]; ns = [tuple(mW), *ns]
    outp = lambda L, d, n: [(p.x, p.y) for q in [max((LineString(L).parallel_offset(d, s_, join_style=2) for s_ in ("left", "right")), key=lambda g: g.distance(Point(MN.ab(13, 2.85))) + g.length * 1e-3)] for p in [q.interpolate(e, normalized=True) for e in np.linspace(.02, .98, n)]]
    SP = [(*wp(s, k * (WW + .55)), f(s) + .04) for f, k, s0 in ((TE, 1, 2), (TO, -1, 3)) for s in np.arange(s0, 34, 4.)] + [(*wp(s, WW + .6), TE(s) + .02) for s in (sE + .6, -3)]
    SP += [(p[0], p[1] - .5, py(p[0]) + lowb(p[0]) + .02) for p in ns[2::3]] + [(p[0] + .1, p[1] - .5, py(p[0]) + nh(p[0]) - .08) for p in n2[2::3]]
    SP += [(*p, MN.YB - .05) for L, n in ((MN.SWL[1:6], 5), (MN.SWL[5:7], 4), (MN.NEL[1:3], 3), (MN.NEL[2:4], 5)) for p in outp(L, 1.1, n)] + [(*MN.SIDE[s](p + e, (a + b) / 2), MN.YB - .02 - (e > 2) * .9) for s, p, a, b, _ in MN.BLADES for e in (.5, 3.4)] + [(*p, MN.YT + .5) for p in outp(MN.NWL, 1.0, 4)] + [(*p, 61.15) for p in ((309.4, -43.6), (310.6, -45.6))] + [(296.4, -63.2, 59.2), (302.0, -68.6, 60.0), (293.2, -62.7, 58.5), (292.0, -58.0, 58.4), (290.8, -57.6, 58.2), (293.0, -54.0, 58.2), (303.2, -74.0, 60.2), (303.0, -80.0, 59.8), (304.2, -84.0, 58.9), (309, -71.5, 61.6), (304.2, -74.4, 60.6), (304.0, -79.5, 60.2), (312.6, -84.4, 60.4), (303.8, -87.6, 57.85), (308.9, -88.5, 57.85)]
    m_ = np.array([-t_[1], t_[0]]); SP += [(*map(float, np.array(MN.ST_B) - t_ * 5.2 * u + m_ * k * 2.25), 57.8 + 2.75 * u + .12) for u in (0, .25, .5, .75, 1.0) for k in (-1, 1)]
    SP += [(366, -26.4, 57.4), (372, -22.6, 56.6), (378, -20.4, 55.4), (382.0, -18.0, 54.6), (388.0, -11.0, 52.2), (391.2, -7.6, 51.05), (330, -40, 60.5), (320, -42.5, 61.0), (344, -33.4, 59.0)]
    LNO = LineString(NOSE); u1 = LNO.project(Point(NOSE[4])) + .4; ntop = lambda v: 61.12 if v < u1 else min(60.55, h.gy(*(np.array(LNO.interpolate(v).coords[0]) + np.array([-.35, .45]))) + 1.25)
    for v in np.arange(3.5, LNO.length, 1.6): a, b = (np.array(LNO.interpolate(min(LNO.length, max(0, v + e))).coords[0]) for e in (-.2, .2)); t = (b - a) / np.hypot(*(b - a)); m = np.array([-t[1], t[0]]) * (1 if np.array([-t[1], t[0]]) @ (np.array([314, -60]) - a) > 0 else -1); SP.append((*map(float, (a + b) / 2 + m * .75), ntop(v) - .02)); SP.append((*map(float, (a + b) / 2 + m * 2.2), ntop(v) + .06))
    NZ = Pg([*[(p[0], p[1] - .0) for p in pn if p[0] > 309], (309.6, -40.6), (308.3, -41.2), (307.0, -41.9), (306.9, -43.4), (300, -57), (288, -64), (296, -92), (362, -92), (362, -40), (400, -16), (400, -2)]).buffer(.01)
    SP += [(x, z, v[0]) for x, z, v in h.J[::3] if NZ.contains(Point(x, z)) and x < 390]
    soil = h.level(NZ.difference(unary_union([path_, walk_, plz, ct, tr, stz, land, br])).intersection(h.Z), SP)
    # ── 바닥 ──
    q = np.random.default_rng(82); blob = lambda x, z, a, b, r=0.: shapely.affinity.rotate(shapely.affinity.scale(Point(x, z).buffer(1, 24), a, b), math.degrees(r)); lob = lambda *g: unary_union(g).buffer(.5).buffer(-1.0).buffer(.5)
    BL, GN, GY = "#83a8bf", "#85a88c", "#97928f"
    star = lob(*[Pg([(360.0 + .9 * math.cos(t + .5), -20.2 + .9 * math.sin(t + .5)), (360.0 + 4.2 * math.cos(t), -20.2 + 3.2 * math.sin(t)), (360.0 + .9 * math.cos(t - .5), -20.2 + .9 * math.sin(t - .5))]).buffer(.45) for t in (.25, 1.3, 2.35, 3.4, 4.45, 5.5)], blob(360.0, -20.2, 1.9, 1.5)); inn = path_.buffer(-.32)
    b1 = LineString([(380.6, -10.3), (385.7, -8.4), (389.7, -6.5), (393.8, -4.5)]).buffer(.75).union(blob(391.6, -5.6, 2.0, 1.25, .46)); g2 = LineString([(372.5, -14.6), (378.5, -10.9), (384.0, -7.4)]).buffer(.6)                                                 # 어귀 쪽의 휘어진 띠(위성)
    for g_, c in ((star, BL), (b1, BL), (g2.difference(b1), GN), (lob(blob(325, -33.4, 4.6, 1.5, .35), blob(331.5, -30.6, 2.6, 1.2, .35)), BL), (blob(313.2, -37.8, 3.6, 1.5, .4), GN)): h.add("alley", g_.intersection(inn), on=pl, col=c, mat="cobp", lift=.0)
    h.add("alley", path_, on=pl, col=GY, mat="cobp"); a0 = np.array([.909, -.416]); r0 = math.atan2(a0[1], a0[0])
    gn = lob(blob(297.2, -39.3, 3.0, 1.25, r0), blob(298.8, -40.3, 1.7, 1.45, r0)).union(lob(blob(303.9, -44.2, 2.7, 1.9, r0 + .35), blob(302.8, -43.2, 1.7, 1.7, r0))); sq_ = plz.difference(wpt)
    h.add("alley", gn.intersection(sq_.buffer(-.3)), on=plz, col=GN, mat="cobp", lift=.0); h.add("alley", sq_, on=plz, col=BL, mat="cobp"); h.add("stone", wpt, on=plz, col="#b5a491", mat="slab")
    WZ = LineString([wp(-14, 0), wp(WL + 1, 0)]); dark = unary_union([LineString([wp(s, 0), wp(s + .55, 0)]).buffer(WW + .4, cap_style=2) for s in np.arange(7.0, 32.5, 1.1)]); gut = LineString([wp(6.0, 0), wp(6.3, 0)]).buffer(WW + .4, cap_style=2)
    h.add("stone", walk_.intersection(gut), on=wl, col="#d2cec4", mat="stone"); h.add("stone", walk_.intersection(dark), on=wl, col="#a9a59b", mat="rslab"); h.add("stone", walk_, on=wl, col="#bcb7ab", mat="rslab"); MN.floors(h, ct, tr); h.add("stone", land, on=land, col="#b5b1a7", mat="slab"); h.add("stone", stz, on=stz, col="#b5b1a7", mat="slab")
    BK.brickpath(h, br, brl, lift=.02)
    wl_ = unary_union([LineString(L).buffer(.17, cap_style=2, join_style=2) for L in (wW, wE, n2, ns, NOSE, MN.SWL, MN.NEL, MN.NWL, MN.PAD[:2], MN.PAD[4:])]).union(st.buffer(1.72, cap_style=2)); h.add("soil", soil.difference(wl_), on=soil, col="#6b5f42"); h.used = h.used.union(wl_.intersection(soil)); h.add("scrub", h.Z.difference(h.used), col="#6d6840")
    h.paint(LineString([tuple(mW + WU * .1), tuple(mE + WU * .1)]).buffer(.085, cap_style=2), "#d9d5ca", lift=.012, trim=False)                                     # 칠한 길과 비탈 사이 흰 돌 띠
    for g_, k in ((star, 0), (b1, 0), (gn, 0)): h.paint(g_.intersection(inn.union(sq_.buffer(-.3))).boundary.buffer(.018), "#4a4b4a", lift=.006, trim=False)
    h.bake()
    # ── 돌벽 ──
    ST, CAP = "#b9b4aa", "#bdb9ae"; LW, LE = LineString(wW), LineString(wE); wk = dict(mat="gran", capc=CAP, capw=.05, caph=.16)
    for L, s0, f, sd in ((wW, sW, TO, -1), (wE, sE, TE, 1)): h.wall(L, lambda v, s0=s0, f=f: f(s0 + v), ST, th=.42, side=tw(L, wp(12, sd * 6)), y0=lambda v, s0=s0: WY(s0 + v) - .5, step=1.1, **wk)
    h.wall(ns, lambda v: (lambda x: py(x) + lowb(x) - .12)(LineString(ns).interpolate(v).x), "#a99f8c", mat="gran", th=.35, side=tw(ns, (335, -44)), y0=lambda v: py(LineString(ns).interpolate(v).x) - .5, capc="#b1a998", capw=.03, caph=.12, step=1.4)
    u0, u1 = LNO.project(Point(NOSE[8])), LNO.project(Point(NOSE[4])) + .4; h.wall(NOSE, ntop, ST, th=.42, side=tw(NOSE, (314, -46)), y0=lambda v: min(float(pf(*LNO.interpolate(v).coords[0])) - 1.6, h.gy(*(np.array(LNO.interpolate(v).coords[0]) + np.array([-.35, .45]))) - .7), step=1.2, **wk)
    h.wall(n2, lambda v: (lambda x: py(x) + nh(x) - .14)(LineString(n2).interpolate(v).x), ST, th=.4, side=tw(n2, (372, -24)), y0=lambda v: py(LineString(n2).interpolate(v).x) - .5, step=1.2, **wk)
    KB = "#b4b1a8"
    for L, dd in ((ps, .3), (PLZ[1:5], .3), (PLZ[5:11], .3), (WPT[1:4], .3)): h.wall(L, lambda v, L=L: (lambda c: max(h.gy(*c) + .16, h.gy(*(c + (np.array((-.25, .55)) if L is ps else 0))) + .06))(np.array(LineString(L).interpolate(v).coords[0])), KB, mat="stone", th=.2, side=tw(L, (340, -10) if L is ps else (300, -28) if L is not WPT[1:4] and L[0][0] > 305 else (283, -48)), y0=lambda v, L=L: h.gy(*(np.array(LineString(L).interpolate(v).coords[0]))) - .9, step=1.3)
    [h.wall(L, lambda v, L=L: h.gy(*LineString(L).interpolate(v).coords[0]) + .2, KB, mat="stone", th=.18, side=tw(L, t), y0=lambda v, L=L: h.gy(*LineString(L).interpolate(v).coords[0]) - .6, step=1.2) for L, t in (([(287.5, -31.4), (291.4, -37.2)], (285, -37)), ([(291.7, -28.0), (296.0, -33.6), (296.1, -35.3)], (300, -30)))]
    MN.build(h, tw)
    # 이름판: 북동쪽 벽 어귀에 박은 잿빛 돌판과 검은 돋을글자
    s1 = sE + 1.95; f = Fr(np.array(wp(s1, WW)), -WU, -WN); y = WY(sE + .95) + .97; f.box(G, -1.02, 1.02, y - .2, y + .2, -.02, .035, M("#96948f", "stone"), skip="b"); W.sign(f, 0, y + .06, .042, 1.9, .24, "한미수교 100 주년기념탑", ("#96948f", "#1d1b19"), bare=True); W.sign(f, 0, y - .12, .042, 1.7, .11, "THE KOREA-U.S.A. CENTENNIAL MONUMENT", ("#96948f", "#1d1b19"), bare=True)
    f = Fr(np.array(wp(WL - 3.6, WW)), -WU, -WN); y = WY(WL - 3.6); f.box(G, -.2, .2, y + .1, y + 1.4, -.02, .05, M("#5d5c59", "stone"), skip="b")                       # 마당 어귀 오른쪽 벽의 세로 돌판
    # 敬天愛人 비석(벽돌길 동쪽)
    c = np.array([293.9, -27.6]); n = BP0 - BP1; n = np.array([n[1], -n[0]]) / np.hypot(*n); n = n if n @ (BP0 - c) > 0 else -n; f = Fr(c, np.array([n[1], -n[0]]), n); f = f if cr2(f.t, f.n) > 0 else Fr(c, -f.t, n); g = h.gy(*c) - .05; gc = M("#b8b4a9", "stone"); f.box(G, -1.05, 1.05, g - .5, g + .45, -.62, .62, gc, skip=""); f.box(G, -.85, .85, g + .45, g + .95, -.47, .47, gc, skip=""); f.box(G, -.65, .65, g + .95, g + 1.93, -.2, .2, M("#1d2023", "stone"), skip="")
    [f.box(D, -.5 + k * .125 - .009, -.5 + k * .125 + .009, g + 1.83 - (.72 - .05 * (k % 3)), g + 1.83, .2, .208, PL("#8d9499"), skip="b") for k in range(9)]; W.sign(f, 0, g + .26, .63, 1.4, .3, "敬天愛人", ("#b8b4a9", "#33312d"), bare=True); W.fences.append([round(c[0], 2), round(c[1], 2), 1.1, round(g - .4, 2), round(g + 2, 2)])
    RL = LineString([wp(-9, 0), wp(WL, 0)])
    # ── 나무와 떨기나무, 바윗돌, 등, 걸상 ──
    for x, z, H, k in ((354.0, -29.6, 12.5, "plane"), (361.8, -27.6, 13.5, "plane"), (346.4, -37.4, 11.0, "pine"), (352.6, -35.2, 11.5, "pine"), (339.6, -35.4, 10.5, "zelkova"), (346.8, -44.6, 11.0, "pine"), (334.0, -38.6, 12.0, "plane"), (328.4, -40.6, 10.5, "zelkova"), (322.2, -42.6, 9.5, "pine"), (315.4, -44.4, 8.0, "pine"), (367.4, -24.4, 12.0, "zelkova"), (374.4, -20.4, 11.5, "zelkova"), (379.8, -18.0, 11.0, "zelkova"), (340.4, -46.6, 11.5, "plane"), (331.6, -44.8, 10.5, "zelkova"),
                       (385.0, -2.4, 9.5, "cherry"), (376.8, -6.0, 10.5, "zelkova"), (368.6, -9.6, 10.0, "plane"), (360.6, -12.6, 11.0, "zelkova"), (352.4, -16.6, 11.0, "plane"), (344.0, -21.2, 10.5, "zelkova"), (333.6, -25.4, 10.5, "zelkova"), (323.6, -29.2, 10.0, "plane"), (311.6, -33.4, 11.5, "plane"), (301.0, -33.4, 11.0, "zelkova"), (289.6, -40.4, 11.0, "plane"), (287.6, -34.8, 10.0, "zelkova"), (294.4, -48.4, 10.5, "zelkova"),
                       (318.6, -83.4, 12.0, "pine"), (323.4, -84.4, 10.0, "pine"), (328.8, -83.6, 12.5, "pine"), (334.6, -84.0, 11.0, "zelkova"), (340.4, -80.0, 11.5, "pine"), (344.6, -74.6, 12.0, "zelkova"), (347.4, -67.0, 11.0, "zelkova"), (348.6, -58.4, 12.0, "plane"), (346.4, -51.6, 11.0, "zelkova"), (304.4, -66.4, 11.0, "zelkova"), (303.6, -61.6, 10.0, "cherry"), (308.6, -72.6, 9.5, "pine"), (313.8, -84.6, 11.0, "pine"), (298.0, -61.4, 9.5, "zelkova")): (lambda q_: h.tree(*q_, H, k))((lambda p_: (x, z) if Point(p_).distance(RL) > 3.3 else tuple(map(float, np.array(RL.interpolate(RL.project(Point(p_))).coords[0]) + WN * (3.6 if (np.array(p_) - W0) @ WN > 0 else -3.6))))((x, z)))
    foot = unary_union(MN.FOOT).buffer(.5); lay = unary_union([LineString(L).buffer(.75, cap_style=2) for L in (wW, wE, n2, ns, NOSE, MN.SWL, MN.NEL, MN.NWL, MN.PAD[:2], MN.PAD[4:])]); m0 = soil.difference(lay.union(foot)).buffer(-.1)
    nearw = unary_union([LineString(L).buffer(9) for L in (wW, wE, MN.SWL, MN.NEL)])
    for g_, s, dn, r0, r1, pr in ((m0.intersection(nearw), 11, 1.75, .45, .9, .72), (m0.difference(nearw), 12, 2.5, .45, .9, .7)):
        for x, z in h.scatter(g_, dn, s, .1): q.uniform() < pr and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(r0, r1), "azalea" if q.uniform() < .12 else "shrub", .85)
    for L, sd in ((LW, -1), (LE, 1)):
        for v in np.arange(1.2, L.length - 3, 1.15): p = np.array(L.interpolate(v).coords[0]) + WN * sd * .95; bush_mark(D, float(p[0]), h.gy(*p) + .12, float(p[1]), q.uniform(.5, .8), "shrub", .9)
    hedge(h, [(308.5, -42.4), (308.4, -43.3), (309.4, -45.5), (310.6, -48.2), (311.0, -50.8), (309.8, -53.6), (306.4, -56.0), (301.0, -59.2)], .7, .55, .5, "shrub")
    sv = h.Z.difference(unary_union([path_, plz, walk_, soil, br, ct, tr, stz, land])).buffer(-.7)
    for x, z in h.scatter(sv, 2.3, 13, .1): q.uniform() < .62 and math.dist((x, z), c) > 1.7 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.38, .75), "shrub", .75)
    for x, z in ((308.4, -35.6), (306.4, -35.4), (304.2, -35.7), (302.2, -35.9), (299.8, -35.6), (297.6, -34.8), (290.4, -38.0), (291.2, -40.0), (292.4, -42.0), (294.0, -44.0), (295.8, -46.0), (311.8, -39.9), (313.4, -39.2), (315.2, -38.5), (317.2, -37.7), (319.4, -36.9)): rockw(G, (x, z), q.uniform(.6, 1.1), q.uniform(.45, .75), h, q)
    e = (BP1 - BP0) / np.hypot(*(BP1 - BP0)); m = np.array([-e[1], e[0]]); m = m if m[0] > 0 else -m
    for v in np.arange(.6, 8.2, .95):                                                                                                      # 벽돌길 양옆의 자연석 줄(사진)
        for k, w in ((1, 3.05), (-1, 2.95)): p = BP0 + e * v + m * k * (w + q.uniform(0, .3)); (br.distance(Point(p)) > .35 and not plz.contains(Point(p))) and rockw(G, tuple(map(float, p)), q.uniform(.45, .85), q.uniform(.35, .55), h, q)
    lamp1b(h, 371.0, -10.6, 4.2); lamp1b(h, 340.6, -23.4, 4.2); lamp1b(h, 315.8, -33.8, 4.2)
    p = wp(sE + 1.3, WW + 1.2); y = h.gy(*p); cone_(G, p[0], p[1], y - .1, .16, .13, 1.0, PL("#c9ccc9"), n=10); cone_(G, p[0], p[1], y + .9, .09, .06, 4.6, PL("#c9ccc9"), n=10); cone_(D, p[0], p[1], y + 5.4, .14, .2, .42, PL("#eceade"), n=8); cone_(D, p[0], p[1], y + 5.82, .24, .05, .18, PL("#8f9698"), n=8); W.lamps.append([round(p[0], 2), round(y + 5.6, 2), round(p[1], 2)])      # 모서리 벽 뒤 흰 등
    p = wp(27.5, -WW - 1.6); y = h.gy(*p); c_ = PL("#d3d7d6"); cone_(G, p[0], p[1], y - .1, .11, .07, 6.2, c_, n=10); cone_(D, p[0], p[1], y + 3.9, .13, .13, .25, PL("#5f9a63"), n=10)
    for k in (-1, 1): D.beam(V(p[0], y + 5.9, p[1]), V(p[0] + WN[0] * k * .75, y + 5.95, p[1] + WN[1] * k * .75), .05, .05, c_); cone_(D, p[0] + WN[0] * k * .9, p[1] + WN[1] * k * .9, y + 5.86, .3, .3, .1, PL("#8d9090"), n=12); W.lamps.append([round(p[0] + WN[0] * k * .9, 2), round(y + 5.84, 2), round(p[1] + WN[1] * k * .9, 2)])      # 둥근 등 둘 달린 흰 기둥
    p = wp(32.6, -WW - 1.0); y = h.gy(*p); cone_(G, p[0], p[1], y - .1, .07, .055, 4.4, PL("#c5caca"), n=9); D.cbox((p[0], y + 2.5, p[1]), (.42, .5, .26), PL("#d9dad4"), .6); D.beam(V(p[0], y + 3.9, p[1]), V(p[0] + WN[0] * 1.1, y + 3.95, p[1] + WN[1] * 1.1), .045, .045, PL("#c5caca")); D.cbox((p[0] + WN[0] * 1.1, y + 3.78, p[1] + WN[1] * 1.1), (.18, .2, .18), PL("#eceeee"), 0)      # 방범 카메라와 함
    p = wp(29.6, WW + .95); y = h.gy(*p); cone_(G, p[0], p[1], y - .1, .07, .07, 1.7, PL("#3a332e"), n=9); from_ = Fr(np.array(p), WU, WN); from_.box(G, -.42, .42, y + 1.6, y + 2.0, -.22, .22, M("#4a3f38", "stone"), skip=""); from_.box(G, -.3, .34, y + 1.98, y + 2.2, -.18, .18, M("#544840", "stone"), skip="")      # 돌 모양 스피커
    for x, z, dd in ((377.6, -7.2, (.45, -.9)), (346.8, -20.9, (.38, -.92)), (322.6, -30.6, (.35, -.94))): bench(h, x, z, dd)
    f = Fr((303.6, -55.75), np.array([-.86, .51])); f = Fr(f.o, f.t, np.array([.51, .86])); g = h.gy(303.6, -55.75); wd = M("#8a5a42", "hwood"); [f.box(G, k * .7 - .07, k * .7 + .07, g - .1, g + .38, -.17, .17, M("#a09a8f", "stone"), skip="") for k in (-1, 1)]; [f.box(G, -.95, .95, g + .38, g + .43, -.2 + .105 * k, -.11 + .105 * k, wd, skip="") for k in range(4)]      # 축대 앞의 등받이 없는 나무 걸상
    # 운동 기구 셋(모서리 벽 뒤, 흰빛·초록)
    for i, (x, z) in enumerate(((365.6, -26.0), (368.6, -24.6), (371.4, -23.4))):
        y = h.gy(x, z); wc, gc_ = PL("#dfe6e8"), PL("#3f8f63"); cone_(D, x, z, y - .1, .06, .06, 1.9, gc_ if i % 2 else wc, n=8); f = Fr((x, z), np.array([.9, .43]))
        for k in (-1, 1): W.disc(D, f, k * .45, y + 1.35, .1, .3, wc, 14) if i != 1 else D.beam(f.p(k * .5, y - .05, 0), f.p(k * .5, y + 1.9, 0), .06, .06, gc_)
        D.beam(f.p(-.5, y + (1.35 if i != 1 else 1.85), .05), f.p(.5, y + (1.35 if i != 1 else 1.85), .05), .05, .05, wc)
    h.W.lines += [[round(a_[0], 2), round(a_[1], 2), round(math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0]), 3), round(math.dist(a_, b_), 1)] for a_, b_ in (((386, -6.4), (366, -16.0)), ((350, -23.2), (314, -36.6)), (wp(3, -.6), wp(33, -.6)))]
    s_ = lambda x, z: [round(x, 2), round(h.gy(x, z) + .05, 2), round(z, 2)]; h.spots = {"p-start": s_(361.6, -19.4), "p-monument": s_(*MN.ab(7.4, 2.4))}
    return h

def shade_(c, k):
    c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return "#%02x%02x%02x" % tuple(int(np.clip(v * (1 + k), 0, 255)) for v in c)
