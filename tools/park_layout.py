"""자유공원 포장 구역 배치: 어느 자리가 무슨 바닥인지 정하고 park_ground 의 '한 장'으로 넘겨요.
자리는 OSM(길·광장), 2025년 4월 항공사진, 2023-04-30 현장 사진을 따랐고 세부 치수는 어림이에요."""
import math
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from glbkit import mix
from walkkit import shade, tint
from street_front import hexcol
import park_ground as PG
from park_ground import Ground, ROAD, LANE, strip, side_strip, spline, polys

# ── 무대 뒤 지하 화장실 자리 (s = 무대 벽을 따라 남쪽으로, w = 벽에서 서쪽으로) ──────────────
WC_T, WC_F, WC_O = np.array([-.3657, .9308]), np.array([.9308, .3657]), np.array([374.12, 16.14])
def wc(s, w): return WC_O + WC_T * s - WC_F * w
def wc_rect(s0, s1, w0, w1): return Polygon([wc(s0, w0), wc(s1, w0), wc(s1, w1), wc(s0, w1)])
WC_TOP, WC_FOOT, WC_END = -8.0, -2.6, 3.3                                                              # 계단 윗단 · 아랫단 · 복도 끝
WC_W = (.28, 2.2)                                                                                      # 계단 폭 (벽 쪽, 바깥쪽)
WC_COURT = (-4.1, 2.3, 3.75, 9.1)                                                                      # 꺼진 마당
WC_HOLE = unary_union([wc_rect(WC_TOP, WC_END, *WC_W), wc_rect(WC_FOOT, WC_COURT[1], WC_W[1] - .1, WC_COURT[2] + .1), wc_rect(*WC_COURT)]).buffer(0)
WC_DOORS = ((-1.95, -.75), (.95, 2.15))                                                                 # 무대 밑 여자·남자 화장실 어귀 (s 범위)
HUT_C = np.array([368.9, 5.75])                                       # 장애인 화장실: 벽돌 길 남쪽 가장자리
_u, _v = np.array([.957, .291]), np.array([-.291, .957])                                               # 벽돌 길 방향 · 길에서 남쪽으로
HUT_L, HUT_D = 4.3, 3.5
HUT = Polygon([HUT_C + _u * a * HUT_L / 2 + _v * b * HUT_D / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


RED_C, RED_T = np.array([389.2, -150.6]), np.array([.262, -.965]) / np.hypot(.262, .965)                # 북쪽 길가의 빨간 지붕 집 둘: 가운데 · 길 방향
RED_N = np.array([-RED_T[1], RED_T[0]]) * -1                                                           # 집에서 서쪽(산)으로
def red_rect(a0, a1, b0, b1): return Polygon([RED_C + RED_T * a + RED_N * b for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])
RED_A, RED_B = (-4.6, 2.6, -1.4, 4.8), (4.4, 8.2, -4.2, 2.2)                                            # 길 방향 범위, 길에서 산 쪽 범위
RED_YARD = red_rect(-5.6, 9.0, -8.0, 5.6); RED_PAVE = unary_union([red_rect(-1.4, 9.0, -8.4, -4.3), red_rect(-1.4, 4.6, -4.4, -1.5), red_rect(2.4, 4.6, -1.6, 1.0)])


def flushy(x, z):
    """찻길의 높이 차: 광장 어귀에서는 턱이 거의 없고, 북쪽 길에서는 보도보다 10 cm 낮아요."""
    return -.10 + .075 * (1 - PG.ss(6.5, 15, np.hypot(np.asarray(x) - 404.6, np.asarray(z) + 1.0)))


_RL = LineString(ROAD); SJ_YARD = Polygon([(218.3, 43.4), (218.3, 53.0), (225.2, 59.7), (234.8, 59.6), (236.9, 57.5), (239.3, 55.0), (241.5, 52.8), (241.7, 40.0), (238.4, 36.6), (225.0, 36.6)])
BAD_YARD = Polygon([(262.1, -81.7), (264.9, -84.3), (269.4, -84.4), (301.1, -99.7), (305.6, -97.5), (310.1, -88.3), (306.5, -86.8), (286.6, -78.6), (283.2, -67.9), (281.9, -63.6), (280.6, -59.6), (272.1, -59.4), (265.3, -59.2), (261.8, -62.5)])
def yard_pull(h, x, z):
    """평평해야 하는 마당들: 배드민턴장, 석정루, 화장실 둘레."""
    k = np.flatnonzero((x > 250) & (x < 320) & (z > -112) & (z < -46))                                 # 배드민턴장: 아래 코트와 위 코트를 고른 흙 비탈로 잇고, 기념탑에서 내려오는 길은 길게 펴서 완만하게
    if len(k):
        a, d = np.array([300.4, -54.2]), np.array([-18.4, -11.6]) / np.hypot(18.4, 11.6); u, v = x[k] - a[0], z[k] - a[1]; t = u * d[0] + v * d[1]; s_ = np.abs(u * d[1] - v * d[0])
        h[k] += (np.interp(t, [1., 20.5], [57.55, 54.6]) - h[k]) * (1 - PG.ss(3.5, 8., s_)) * PG.ss(-1.5, 1.5, t) * (1 - PG.ss(21.5, 25., t))
        t = (x[k] - 280.) * .759 - (z[k] + 80.) * .651; h[k] += (np.interp(t, [0, 15.5], [54.6, 57.6]) - h[k]) * (1 - PG.ss(.4, 6.5, shapely.distance(shapely.points(x[k], z[k]), BAD_YARD)))
    k = np.flatnonzero((x > 208) & (x < 252) & (z > 28) & (z < 70))                                     # 석정루 마당: 가장자리까지 평평하게
    if len(k): h[k] += (37.87 - h[k]) * (1 - PG.ss(.25, 4.6, shapely.distance(shapely.points(x[k], z[k]), SJ_YARD)))
    k = np.flatnonzero((x > 370) & (x < 412) & (z > -172) & (z < -128))
    if len(k): h[k] += (44.33 - h[k]) * (1 - PG.ss(.4, 7.5, shapely.distance(shapely.points(x[k], z[k]), RED_YARD))) * PG.ss(4.2, 6.2, shapely.distance(shapely.points(x[k], z[k]), _RL))
    k = np.flatnonzero((x > 352) & (x < 384) & (z > -4) & (z < 32))
    if not len(k): return h
    P = Polygon([(364.2, 4.2), (378.2, 8.0), (376.5, 13.), tuple(wc(4.2, 0)), tuple(wc(4.2, 9.9)), tuple(wc(-5., 10.2))]); d = shapely.distance(shapely.points(x[k], z[k]), P); h[k] += (np.interp(x[k], [362, 378], [51.0, 50.62]) - h[k]) * (1 - PG.ss(.3, 6.5, d)); return h


def layout(G):
    A = Ground(G); JP, PLAZAS, ROADS, CORR = G["JP"], G["PLAZAS"], G["ROADS"], G["CORR"]; way = G["PARKS_"].way; Z = lambda p: next(Polygon(q) for q in PLAZAS if np.hypot(*(q[0] - p)) < 1.2)
    sand, sand2, red, red2, grey, grey2, slab, slab2 = ("#c4baa6", "#b2a893", "#b57361", "#a76756", "#a6a19a", "#95908a", "#cfc9bf", "#c0b9ae"); C = G["C"]
    sq = Polygon(G["PARK_SQUARE"])

    # ── 자유공원로와 광장 북쪽 어귀 ─────────────────────────────
    cut = box(340, -200, 553.4, 70); lane = strip(ROAD, LANE).intersection(cut); yard = Polygon([(403.3, 2.5), (427.1, 14.3), (430.6, 7.2), (406.1, -5.0), (404.6, -2.2)]); asph = unary_union([lane, yard]).buffer(1.6).buffer(-1.6).buffer(-1.2).buffer(1.2).difference(sq.buffer(1.))
    i_n = np.flatnonzero((ROAD[:, 1] < -7.5) & (ROAD[:, 0] < 415)); i_e = np.flatnonzero(ROAD[:, 0] > 431.5); north, east = ROAD[i_n], ROAD[i_e]
    inner = yard.buffer(1.2); ring = asph.buffer(-.46).difference(asph.buffer(-.58)); k = int(np.argmin(np.hypot(*(ROAD - (402.4, -146.5)).T))); t2 = ROAD[k + 1] - ROAD[k - 1]; t2 /= np.hypot(*t2); yel = ring.difference(strip([ROAD[k] - t2 * 2.1, ROAD[k] + t2 * 2.1], 4)).intersection(box(340, -158.6, 551.6, 70)); A.mat("선", yel, "#d9ae2e", level=flushy, grow=0)      # 노란 선은 턱을 따라 한 줄로 이어져요
    k = int(np.argmin(np.hypot(*(ROAD - (395.4, -55.0)).T))); t = ROAD[k + 1] - ROAD[k - 1]; t /= np.hypot(*t); hn = np.array([-t[1], t[0]]); hump = strip([ROAD[k] - t * 1.5, ROAD[k] + t * 1.5], 1.72); hk, ht = ROAD[k].copy(), t.copy(); hl = lambda x, z: flushy(x, z) + .07 * np.clip(1 - (((np.asarray(x) - hk[0]) * ht[0] + (np.asarray(z) - hk[1]) * ht[1]) / 1.5) ** 2, 0, 1)
    A.mat("방지턱 흰 빗금", unary_union([Polygon([hk + hn * (o + .0) - t * 1.6, hk + hn * (o + .46) - t * 1.6, hk + hn * (o + 1.5) + t * 1.6, hk + hn * (o + 1.04) + t * 1.6]) for o in np.arange(-3.2, 2.2, .95)]).intersection(hump), "#e9e6dc", level=hl, grow=0); A.mat("방지턱", hump, "#d6ab2c", level=hl, grow=0)      # 노랑·하양 빗금 방지턱 (거리뷰 2025-07)
    k = int(np.argmin(np.hypot(*(ROAD - (402.4, -146.5)).T))); t2 = ROAD[k + 1] - ROAD[k - 1]; t2 /= np.hypot(*t2); n2 = np.array([-t2[1], t2[0]]); zeb = [strip([ROAD[k] + n2 * o - t2 * 1.5, ROAD[k] + n2 * o + t2 * 1.5], .22) for o in np.arange(-1.76, 1.77, .88)]; A.mat("건널목", unary_union(zeb), "#e9e6dc", level=flushy, grow=0)
    gut = asph.buffer(.042, join_style="mitre").difference(asph.buffer(-.38));      # 길턱 앞까지 꽉 채워, 둘 사이로 아스팔트가 실처럼 비치지 않게
    A.mat("물받이", gut, "#8c8479", "#7f776d", level=flushy, grow=0)
    A.mat("찻길", asph, C["asph"], C["asph2"], level=flushy)
    kerb = asph.buffer(.2, quad_segs=6).difference(asph); A.mat("길턱", kerb.difference(sq), "#c2beb4", "#b7b2a7")
    terr = Polygon([(399.4, -3.95), (404.3, -7.0), (403.6, -11.4), (398.6, -12.2), (393.6, -10.4), (390.6, -6.75), (394.1, -4.85)]); tkerb = terr.difference(terr.buffer(-.26, join_style="mitre"))
    A.mat("단턱", tkerb, "#c6c2b7", level=.16, grow=0); A.mat("안내판 단", terr, "#c39c83", "#b48c73", level=.16, grow=0)
    apron = Polygon([(399., 10.2), (395.5, 10.4), (397.9, 2.4), (399.8, -4.2), (404.4, -8.2), (409., -4.), (411., 3.), (431., 13.), (432.4, 17.6), (433., 28.7), (424., 23.8), (413., 17.)])
    A.mat("어귀", apron, "#d0cabf", "#c3bcb0", scale=.3)
    cafe = Polygon([(412.9, -7.6), (415.3, -6.3), (424.2, 1.3), (431.6, 4.9), (428., 8.5), (412., 2.)])      # 카페 앞도 같은 보도블록으로 이어요
    A.mat("보도", unary_union([cafe.difference(asph.buffer(.2)), side_strip(north, LANE, 5.3), side_strip(ROAD[(ROAD[:, 0] > 431) | (ROAD[:, 1] < -5.5)], -LANE, -4.7), side_strip(east, LANE, 4.6)]).intersection(cut), "#bab7af", "#aeaaa1")
    mid_ = Polygon([(392, 14), (392, -10.5), (416, -9.5), (433.5, 2), (433.5, 24), (410, 20)]); A.zone(strip(ROAD, 5.6).difference(mid_), ROAD, 2.0, 5.9)

    # ── 벚꽃길 · 석정루 오르막 · 색칠한 산책로 ──────────────────
    cor = [strip(c[0], 3.2) for c in CORR[:2]]; br, br2 = hexcol("#c07f68"), hexcol("#b4745d"); c0 = CORR[0][0]
    tac = unary_union([strip(c[0], .15) for c in CORR[:2]]).intersection(Point(410, 12).buffer(62)); A.mat("유도 블록", tac, "#d9b873", "#d2ae66", grow=0)
    band = unary_union([unary_union([strip(c[0], 3.2).difference(strip(c[0], 2.86))]) for c in CORR[:2]]); band = band.difference(unary_union([strip([p, np.array(p) + np.array(d) / np.hypot(*d) * 4.2], 1.62) for p, d in (((245.2, 55.3), (1, .04)),)])); A.mat("벚꽃길 테", band, "#b9b1a6", "#aea69b", fill=.22); A.mat("벚꽃길", unary_union(cor), br, br2, scale=.16, fill=.7)
    for c in CORR[:2]: A.zone(strip(c[0], 3.3).difference(apron.buffer(.05)), c[0], 1.6, 3.6)
    ck = CORR[2][0]; L2 = LineString(ck); P4665 = way(JP, "4665"); Lf = float(np.hypot(*np.diff(P4665[:int(np.argmin(np.hypot(*(P4665 - (285.3, -23.7)).T))) + 1], axis=0).T).sum()); MIX = [hexcol(c) for c in ("#b8705f", "#bd8f6c", "#b0664f", "#b98a70", "#b97563", "#b9907c", "#b36b58", "#ad6a58")]; MIX = [c * .42 + np.mean(MIX, axis=0) * .58 for c in MIX]; PINK, GREY = hexcol("#bea5a0"), hexcol("#b8b1aa"); Le = math.floor((Lf - 1.75) / 2.1) * 2.1; BAND = hexcol("#8d8880")      # 분홍·회색 바둑판은 갈림길 앞에서 짙은 돌띠로 반듯하게 끝내고, 갈림길은 통째로 붉은 벽돌이에요
    T2 = np.gradient(ck, axis=0); T2 /= np.hypot(*T2.T)[:, None]; N2 = np.c_[-T2[:, 1], T2[:, 0]]; S2 = np.r_[0, np.cumsum(np.hypot(*np.diff(ck, axis=0).T))]
    def su(x, z): j = int(np.argmin(np.hypot(ck[:, 0] - x, ck[:, 1] - z))); d = np.array([x, z]) - ck[j]; return S2[j] + d @ T2[j], d @ N2[j]
    def check(x, z):
        s, u = su(x, z); i, j = int(s // 1.05), int((u + 2.15) // 1.075)
        return (PINK if (i // 2 + j) % 2 else GREY) if s < Le else BAND
    at = lambda s: np.array([np.interp(s, S2, ck[:, 0]), np.interp(s, S2, ck[:, 1])]); an = lambda s: (lambda v: v / np.hypot(*v))(np.array([np.interp(s, S2, N2[:, 0]), np.interp(s, S2, N2[:, 1])]))
    lines = [LineString([at(s) - an(s) * 3.2, at(s) + an(s) * 3.2]) for s in [*np.arange(0, S2[-1], 1.05), Le + .34] if s > Le or int(round(s / 1.05)) % 2 == 0] + [LineString(ck + N2 * o) for o in (-1.075, 0, 1.075)]
    k_ = int(np.searchsorted(S2, Le + .34)); A.mat("갈림길 벽돌", strip(np.vstack((at(Le + .34), ck[k_:])), 2.15), red, red2, fill=0.)
    A.mat("석정루 오르막", strip(np.vstack((ck[:k_], at(Le + .345))), 2.15), PINK, tiles=check); A.zones.append((strip(ck, 2.2), lines))
    ga = np.array(G["SJR"], float); A.mat("팔각 벽돌", Polygon([ga + 9.3 * np.array([math.cos(k * math.pi / 4 + math.pi / 8), math.sin(k * math.pi / 4 + math.pi / 8)]) for k in range(8)]), red, red2)
    P = way(JP, "4692"); nth = P[:int(np.argmin(np.hypot(*(P - (400, -3)).T))) + 1]; sth = P[int(np.argmin(np.hypot(*(P - (396, 2)).T))):]; arc = G["PARKS_"].arc; atn, _, Ln = arc(nth); ats, _, Ls = arc(sth[::-1]); painted = Z((291.4, -37.4))
    cen = lambda u: (atn(u * Ln) + ats(u * Ls)) / 2; half = lambda u: np.hypot(*(atn(u * Ln) - ats(u * Ls))) / 2; us = np.linspace(.04, .975, 190)
    Lm = (Ln + Ls) / 2; uv = lambda u, v: (lambda c_, e: c_ + e / (np.hypot(*e) + 1e-6) * half(u) * v)(cen(u), ats(u * Ls) - atn(u * Ln)); edge_ = painted.buffer(-.2); BLUE, GREEN, TEAL = "#86c6d6", "#a6cb9c", "#86c2b0"; u1, k = .985, 0      # 사진 034: 길 한쪽에서 부풀어 나온 넓은 초록·하늘 무늬가 번갈아 이어져요
    ell = lambda uc, v, a, b, rot: Polygon([uv(uc + (a * math.cos(w) * math.cos(rot) - b * math.sin(w) * math.sin(rot)) / Lm, v + (a * math.cos(w) * math.sin(rot) + b * math.sin(w) * math.cos(rot)) / half(uc)) for w in np.linspace(0, 2 * math.pi, 41)[:-1]]).buffer(0)
    umin = next(u for u in np.linspace(.05, .4, 141) if cen(u)[0] > 311)                                    # 탑 앞 너른 마당에는 칠하지 않아요
    def uv(u, v):                                                                                                                           # 길 중심선에 직각인 자리(두 가장자리 선은 길이가 달라 그대로 이으면 무늬가 비스듬히 밀려요)
        t_ = cen(u + .012) - cen(u - .012); n_ = np.array([-t_[1], t_[0]]) / np.hypot(*t_); d_ = ats(u * Ls) - atn(u * Ln); w_ = abs(d_ @ n_) / 2; return cen(u) + n_ * (1 if d_ @ n_ > 0 else -1) * w_ * v
    while u1 - umin > 5.5 / Lm:
        side, len_ = (1, -1)[k % 2], (10.5, 9.0, 8.4, 9.8)[k % 4] / Lm; u0 = max(umin, u1 - len_); q = np.linspace(0, 1, 49); D = 1.50 * np.sin(math.pi * q ** 1.16) ** 1.25 * (1 + .10 * np.sin(2 * math.pi * q + k * 1.3))
        F = Polygon([uv(u0 + (u1 - u0) * t_, side * 1.2) for t_ in q] + [uv(u0 + (u1 - u0) * t_, side * (1.04 - d_)) for t_, d_ in zip(q[::-1], D[::-1])]).buffer(0).intersection(edge_).buffer(-.16, quad_segs=6).buffer(.30, quad_segs=6).buffer(-.14, quad_segs=6)
        F = max(getattr(F, "geoms", [F]), key=lambda g: g.area).simplify(.012); L_ = u1 - u0; in_ = F.buffer(-.22)
        T_ = ell(u0 + L_ * .40, side * .60, 1.25, .34, .05 * side).intersection(in_)                                                          # 안쪽의 짙은 청록 타원 하나, 칠하지 않은 회색 타원 하나
        F = F.difference(ell(u0 + L_ * .60, side * .22, 1.0, .40, -.10 * side).intersection(in_).buffer(0)) if k % 2 == 0 else F
        A.mat("물결", T_, TEAL if k % 2 == 0 else "#6fb2c8", grow=0); A.mat("물결", F, (GREEN, BLUE)[k % 2], grow=0); u1 = u0 + 1.6 / Lm; k += 1
    A.mat("색칠한 길 테", painted.difference(painted.buffer(-.13)).difference(LineString([(298.3, -47.15), (308.0, -45.85)]).buffer(.4)), "#cbc5ba", grow=0)
    foot = G["_RO"] + G["JPK"].RAMP_DIR * G["JPK"].RAMP_L; dr = G["JPK"].RAMP_DIR; hits = painted.intersection(LineString([foot, foot + dr * 12])); reach = foot + dr * (hits.distance(Point(foot)) + 1.2); tile, tile2 = G["JPK"].C["tile"], G["JPK"].C["tile2"]; nr = G["JPK"].RAMP_N
    def chk(x, z): q = np.array([x, z]) - foot; return tile2 if (int(q @ dr // .75) + int((q @ nr + 1.8) // .6)) % 2 else tile
    A.mat("색칠한 길", painted, grey, grey2)
    A.mat("경사로 어귀", strip([foot, reach], 1.8), tile, tiles=chk, lines=[LineString([foot + dr * a - nr * 2, foot + dr * a + nr * 2]) for a in np.arange(.75, 9, .75)] + [LineString([foot + nr * b, reach + nr * b]) for b in (-1.2, -.6, 0, .6, 1.2)])

    # ── 마당들 ────────────────────────────────────────────────
    A.mat("기념탑 서쪽 길", Z((308.5, -45.6)), grey, grey2)
    nw = G["MON"] - G["JPK"].HALF; land = Polygon([(301.9, -81.0), (309.6, -84.6), (316.4, -79.2), (317.2, -74.6), (312.2, -69.6), (308.2, -70.9), (304.6, -74.6)]); A.mat("기념탑 북서 쉼터", unary_union([land, Z((308.6, -71.6)), G["NW_LAND"]]), "#cbc5b8", "#bfb8aa")
    A.mat("석정루 마당", unary_union([Z((218.3, 43.4)), strip([(236.6, 54.8), (239.6, 55.01)], 1.5)]), "#d3cab7", "#c1b7a2")
    A.mat("산책로 어귀", side_strip(ROAD[(ROAD[:, 1] < -133.6) & (ROAD[:, 1] > -144.6)], -4.5, -8.6), "#b58a76", "#a87e6b", scale=.2); A.mat("빨간 지붕 집 앞", unary_union([side_strip(ROAD[ROAD[:, 1] < -146.4], -4.5, -8.2), RED_PAVE.intersection(box(340, -158.8, 420, -100))]), slab, slab2)
    for q in ((429.8, 53.3), (491.9, 73.7), (471.5, 89.1), (446.6, 61.2), (449.7, 66.9), (474.8, 90.2)): A.mat("동상 마당", Z(q), "#d3cab7", "#c1b7a2")
    A.mat("화장실 앞", unary_union([Polygon([wc(WC_TOP, -.6), wc(WC_TOP, 3.0), wc(-13.5, 3.0), wc(-13.5, -1.6), (380.4, 8.4)]), Polygon([(380.2, 8.6), (388.0, 9.8), (394.0, 9.6), (391.0, 8.4), (386.0, 6.8), (380.8, 5.6)]), Polygon([HUT_C + _u * a + _v * b for a, b in ((-2.5, -1.9), (7.2, -1.9), (7.2, -3.2), (-2.5, -3.2))]), wc_rect(WC_TOP - .2, -6.3, -4.2, WC_W[0])]).difference(sq).difference(box(368, 21.2, 377, 30)), slab, slab2)
    A.mat("배드민턴장 마당", unary_union([Z((262.1, -81.7)), *[Polygon([np.array(c_) + np.array([math.cos(a_), math.sin(a_)]) * x_ + np.array([-math.sin(a_), math.cos(a_)]) * z_ for x_, z_ in ((-8.5, -4.6), (8.5, -4.6), (8.5, 4.6), (-8.5, 4.6))]) for c_, a_ in (((273.5, -72.0), math.radians(80)), ((299.0, -91.0), math.radians(22)))]]).buffer(1.4).buffer(-1.4), "#b39a7c", "#a88f71", scale=.35)
    Y = G["YEO"]; f = round((math.atan2(2.6 - Y[1], 269.6 - Y[0]) - math.pi / 6) / (math.pi / 3)) * math.pi / 3 + math.pi / 6; o = np.array([math.cos(f), math.sin(f)]); A.mat("연오정 앞", strip([Y + o * 4.49, Y + o * (float((np.array([269.6, 2.6]) - Y) @ o) + .8)], 2.1).difference(Polygon([(261., -.37), (271., 4.53), (271., 9.), (261., 9.)])), "#c79d6a", "#bd935f")
    up = np.array([306.9, -4.2]); c_ = c0[np.argmin(np.hypot(*(c0 - up).T))]; A.mat("돌계단 어귀", strip([up, c_], 1.75), sand, sand2)
    s1, s0 = np.array([311.8, 34.8]), np.array([317.4, 32.4]); d = (s1 - s0) / np.hypot(*(s1 - s0)); n = np.array([-d[1], d[0]]); A.mat("샛계단 쉼터", unary_union([strip([s1, s1 + d * 2.6], 1.85), Point(s1 + d * 2.5).buffer(2.1)]), sand, sand2); G["SIDE_REST"] = (s1 + d * 2.5, d); A.pins.append((A.mats[-1]["poly"], float(np.ravel(G["H"](np.array([s1[0]]), np.array([s1[1]])))[0]) - .11, 1.2))      # 계단 폭 전체가 같은 높이로 닿게 쉼터를 평평하게
    cf, ca = G["CLUB_FOOT"], G["CLUB_AXIS"]; A.mat("구락부 계단 어귀", strip([cf - ca * 2.2, cf + ca * G["CLUB_RUN"][1]], 2.35), slab, slab2)

    A.mat("북쪽 계단 발치", Polygon([(306.2, -157.0), (306.9, -153.0), (308.6, -153.9), (310.2, -155.5), (313.5, -156.4), (314.5, -156.9), (314.6, -158.3), (310.5, -158.74), (306.52, -159.35), (306.5, -158.74)]), slab, slab2)      # 벽돌 길 끝과 북쪽 긴 계단을 이어요: 계단 발치가 풀밭에서 끊기지 않게

    # ── 산책길 ────────────────────────────────────────────────
    ramp = way(JP, "4665")
    for j, Q in enumerate(G["PPATHS"]):
        if np.hypot(*(Q[0] - ramp[0])) < 3 and np.hypot(*(Q[-1] - ramp[-1])) < 3: continue            # 석정루 오르막은 위에서 깔았어요
        if np.hypot(*(Q[0] - (529, 39))) < 4 or np.hypot(*(Q[0] - (391, -58))) < 4: continue          # 자유공원로의 보도
        if np.hypot(*(Q[0] - (396, -139.6))) < 1:                                                      # 북쪽 길: 건물 벽에서 비켜 찻길 보도까지
            Q = np.vstack(([399.2, -140.3], [397.6, -139.9], Q)); bi = np.argwhere(G["BOCC"]) if "BOCC" in G else np.zeros((0, 2)); bq = bi[:, ::-1] + .5 + [G["OX0"], G["OZ0"]]
            for _ in range(4 if len(bq) else 0):
                for v in range(1, 40):
                    w = Q[v] - bq; dd = np.hypot(*w.T); z_ = int(dd.argmin())
                    if .05 < dd[z_] < 2.5: Q[v] = Q[v] + w[z_] / dd[z_] * (2.5 - dd[z_]) * .6
                Q[1:40] = (Q[:39] + 2 * Q[1:40] + Q[2:41]) / 4
        if np.hypot(*(Q[-1] - (272.1, -59.4))) < 1: Q = np.vstack((Q, [272.3, -61.0], [272.55, -62.75]))
        for e in (0, -1):                                                                             # 넓은 길 바로 앞에서 끝난 길은 길까지 이어요
            in_ = Q[e] - Q[1 if e == 0 else -2]; in_ = in_ / np.hypot(*in_); best = min((c[0][np.argmin(np.hypot(*(c[0] - Q[e]).T))] for c in CORR[:3]), key=lambda q: np.hypot(*(q - Q[e]))); g = best - Q[e]; D = np.hypot(*g)
            if .5 < D < 6.2 and g @ in_ > .5 * D: Q = np.vstack((best, Q)) if e == 0 else np.vstack((Q, best))
        if np.hypot(*(Q[0] - (239.3, 55.0))) < 1: Q = np.vstack(([237.8, 54.9], Q))         # 석정루 옆 계단: 마당이 꺾이는 자리부터 단을 놓아요
        run = (1.75, 8.6) if np.hypot(*(Q[0] - (237.8, 54.9))) < .5 else None; mid = Q.mean(0); rd = mid[0] < 338 and -75 < mid[1] < 70; A.path(Q, 1.25, *((red, red2) if rd else (sand, sand2)), f"산책길{j}", run)
    for r in ROADS:
        if r["kind"] == "steps" and G["in_park"](*r["P"].mean(0)):
            P = r["P"]
            if any(np.hypot(*(P[0] - q)) < 1.2 for q in ((225.4, -28.4), (382.1, 96.2), (421.6, 51.4), (342.0, 54.2))): continue           # 황제의 계단·구락부·동상·숲속 돌계단은 따로 지어요
            for e, i in ((0, 1), (-1, -2)):                                                            # 마을 길 바로 앞에서 끝나는 계단: 길까지 포장을 이어, 발치에 턱이 가로놓이지 않게
                ou = (P[e] - P[i]) / np.hypot(*(P[e] - P[i])); best = None
                for o in ROADS:
                    if o["kind"] in ("steps", "stairs") or o.get("park") or o["name"] == "자유공원로" and o["P"][:, 0].max() > 400: continue
                    L_ = LineString(o["P"]); d_ = L_.distance(Point(P[e]))
                    if .3 < d_ < o["hw"] + 3.2 and (best is None or d_ < best[0]): best = (d_, np.array(L_.interpolate(L_.project(Point(P[e]))).coords[0]))
                if best and (best[1] - P[e]) @ ou > .25 * best[0]: A.mat("계단 어귀", strip([P[e] - ou * .2, P[e] + ou * .5, best[1]], r["hw"] + .25), sand, sand2, wide=False)
            A.mat("계단 어귀", strip(P, r["hw"]), sand, sand2, wide=False); A.stair(P, r["hw"], f"계단{P[0].round().astype(int).tolist()}")

    rim_ = sq.buffer(.34, join_style="mitre").difference(sq).intersection(unary_union([q["poly"] for q in A.mats]).buffer(.01)); A.mat("광장 둘레 띠", unary_union([p for p in polys(rim_) if p.area > .3]), "#8d8880", "#837e76", grow=0, fill=False, wide=False); A.mats.insert(0, A.mats.pop())      # 광장 돌판과 길이 만나는 선: 짙은 화강석 띠로 또렷하게 맺어요
    # ── 이미 있는 바닥과 맞닿는 곳 ────────────────────────────
    A.flush(sq, .10, "광장"); hz = G["hill_z"]
    A.flush(Polygon([(x, hz(x) + s * (1.92 if not 244 < x < 249.5 else 2.2)) for s, xs in ((-1, np.arange(222, 271.7, .8)), (1, np.arange(222, 271.7, .8)[::-1])) for x in xs]).buffer(0), .205, "황제의 계단", y=lambda x, z: G["hill_y"](x) + .205)
    for Q, hw in G.get("STONE_RUNS", []): A.flush(strip(Q, hw + .3), .17, "숲속 돌계단")
    lx, lz, ly = G["STONE_LAND"]; A.flush(Point(lx, lz).buffer(2.69), .175, "돌계단 쉼터", y=ly + .175)
    cs = G["CLUB_SIDE"]; A.flush(strip([cf + ca * G["CLUB_RUN"][1], cf + ca * G["CLUB_LEN"]], 2.3).difference(Polygon([(387.62, 85.22), (389.61, 82.47), (389.2, 82.17), (387.2, 84.92)])), .215, "구락부 계단")      # 옆 산책길이 드는 쉼터 옆변은 옆막이가 없으니 바로 맞대요
    gf, gt, gs = G["GARDEN_FOOT"], G["GARDEN_TOP"], G["GARDEN_AXIS"]; A.flush(strip([gf, gt], 2.2), .15, "동상 계단")
    A.flush(strip([G["_RO"] - dr * 1., foot], G["JPK"].RAMP_W / 2 + .62), .012, "경사로"); A.flush(box(*(G["MON"] - 12.6), *(G["MON"] + 12.6)).difference(G["NW_LAND"].buffer(.02)), .15, "기념탑 광장"); A.flush(G["NW_STEPS"], .15, "기념탑 북서 계단")
    J = G["JPK"]
    for sx in (1, -1):                                                                                # 기념탑 날의 콘크리트 받침: 경계석과 포장이 그 앞에서 반듯하게 끝나요
        for sz, px, w_, d_ in ((-6.4, 1.5, 5.6, 3.2), (6.4, 1.5, 5.6, 3.2), (-2.2, 1.1, 3.9, 2.3), (2.2, 1.1, 3.9, 2.3)):
            b_ = G["MON"] + np.array([sx * (J.HALF + px), sz]); q_ = np.array([b_ - [0, w_ / 2], b_ + [0, w_ / 2], b_ + [sx * d_, 0]]); q_ = q_.mean(0) + (q_ - q_.mean(0)) * 1.12; A.flush(Polygon(q_).buffer(.01), .15, "기념탑 받침")
    A.flush(WC_HOLE.buffer(.02), .15, "화장실 계단"); A.flush(HUT, .15, "장애인 화장실"); A.flush(wc_rect(-6.35, 6.35, -3., .02), .12, "무대 벽")
    for c_, a, w, l in (((273.5, -72.0), math.radians(80), 6.1, 13.4), ((299.0, -91.0), math.radians(22), 6.1, 13.4)):   # 배드민턴장
        c_ = np.array(c_); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); A.flush(Polygon([c_ + u * x + v * z for x, z in ((-l / 2 - .9, -w / 2 - .7), (l / 2 + .9, -w / 2 - .7), (l / 2 + .9, w / 2 + .7), (-l / 2 - .9, w / 2 + .7))]), .17, "코트")
    for k, r in enumerate(ROADS):                                                                     # 마을 찻길
        if r["kind"] in ("steps", "stairs") or r.get("park") or r["name"] == "자유공원로" and r["P"][:, 0].max() > 400: continue
        P = r["P"]; L = LineString(P)
        if L.distance(box(215, -160, 560, 140)) > 0 or any(np.median([np.hypot(*(c[0] - p).T).min() for p in P]) < 1.2 for c in CORR[:2]): continue
        st = G["road_style"](r); A.flush(strip(P, r["hw"] + .02), G["LAYER"][st] + .004 * (k % 7) + (.085 if st == "sett" else 0), f"찻길{k}")
    A.mon_c = G["MON"]; A.solve(); return A


def stone_runs(G):
    """숲속 돌계단 세 갈래의 가운데 줄과 반너비 (사진 036)."""
    lx, lz, ly = G["STONE_LAND"]; c = np.array([lx, lz]); up, dn, side = (np.array(v, float) for v in ([306.9, -4.2], [341.0, 45.2], [311.8, 34.8])); d1, d2, d3 = ((v - c) / np.hypot(*(v - c)) for v in (np.array([322.6, 22.6]), dn, side)); out = []
    for pts, hw in (([c + d1 * 2.66, [318.6, 18.4], [314.4, 13.2], [311.2, 7.6], [309.0, 1.4], up], 1.7), ([c + d2 * 2.66, dn, [341.95, 51.9]], 1.7), ([c + d3 * 2.66, [317.4, 32.4], side], 1.5)):
        pts = np.array(pts, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; s = np.linspace(0, L[-1], max(3, int(L[-1] / 1.2))); Q = np.c_[np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])]
        for _ in range(3): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        out.append((Q, hw))
    return out


def monument_steps(G):
    """기념탑 광장의 북서 모서리: 열린 자리를 꽉 채우는 넓은 계단(사진 009)과 그 위 마당. 서쪽은 사진처럼 담이 이어져요."""
    M = G["MON"]; h = G["JPK"].HALF; d = np.array([-1., -1.]) / math.sqrt(2); G["MON_STEPS"] = [(M + [-h, -h + 3.4], M + [-h + 3.4, -h], d, 2.52)]
    poly = lambda a, b, d, r0, r1: Polygon([a + d * r0, b + d * r0, b + d * r1, a + d * r1])
    a, b, d, n = G["MON_STEPS"][0]; G["NW_STEPS"], G["NW_LAND"] = poly(a, b, d, 0, n), poly(a, b, d, n, 6.5)
