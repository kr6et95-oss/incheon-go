"""구역 J7: 자유공원 광장 북쪽 자락 — 카페 023 앞 어귀, 자유공원서로 들머리, 꽃상자 줄과 조명 기둥, 광장으로 오르는 돌계단, 야외무대. (2026-12-30)

자리: 카카오 거리사진(2025년 7월) 네 곳에서 본 백마흔일곱 점을 한꺼번에 맞춰(어긋남 1° 안쪽) 자리와 높이를 풀고, 위성사진과 맞댔어요. 두 자료 모두 게임 자리보다 동쪽 1.1 m · 남쪽 1.5 m 밀려 있어 그만큼 옮겼어요.
어림한 것: 무대 뒤 건물의 옆면과 뒷면, 무대 북쪽 옆길의 서쪽 끝, 안내판 뒤 숲의 높낮이, 카페 뒤쪽 벽, 바닥 돌 한 장 한 장의 빛깔.
비운 것: 글씨가 읽히지 않는 표지(전광판, 갈색 안내판, 흰 안내판, 파란 도로 이름판)와 울타리에 걸린 펼침막."""
from cnkit import *
from paeru_jayu1 import stringer, fence_
from paeru_jayu2 import tw
from paeru_china6 import fence_iron
import paeru_jayu6 as J6
from jayu_zones import Z7, Z11
ZONE = Z7
KS = [(404.4, -18.5), (404.85, -15.5), (405.25, -13.2), (405.7, -11), (406.1, -9), (406.5, -6.3), (406.55, -3), (406.1, -1.2), (405.4, .4), (404.75, 1.9), (404.4, 3.4), (404.45, 4.6), (405.1, 5.5), (406.7, 6.3), (408.6, 7.15), (410.7, 8.1), (412.6, 9.0), (415.4, 10.2), (419.1, 11.8), (421.8, 13.0), (424.3, 13.95), (425.5, 14.05), (426.5, 13.45), (427.4, 12.2), (428.4, 11.25), (429.6, 11.05), (431.0, 11.7), (432.6, 12.7)]      # 찻길 남서쪽 경계석
KN = [(409.95, -18.5), (409.5, -15.5), (409.2, -13.2), (409.35, -11.5), (409.8, -9.6), (410.6, -6.3), (411.55, -3.4), (412.25, -1.4), (413.1, -.3), (414.6, .55), (417.5, 1.85), (422.0, 4.0), (426.5, 6.05), (430.3, 7.35), (432.6, 7.95)]      # 찻길 북동쪽 경계석
SA, SB = np.array([430.95, 13.42]), np.array([430.08, 15.28]); SW_ = 2.6; SD = (SB - SA) / np.hypot(*(SB - SA)); SN = np.array([SD[1], -SD[0]]) * (1 if SD[1] > 0 else -1)      # 광장으로 오르는 돌계단(아래 → 위), SN: 동쪽
P1, P2, PW = np.array([415.6, -2.4]), np.array([423.97, 1.5]), np.array([414.3, -4.9]); CU = (P2 - P1) / np.hypot(*(P2 - P1)); CN = np.array([CU[1], -CU[0]])                             # 카페 앞면과 뒤쪽
CAFE = [tuple(P1), tuple(P2), tuple(P2 + CN * 5.4), tuple(PW + CN * 3.9), tuple(PW)]
SO, ST, SNn = np.array([387.1, 12.9]), np.array([-.387, .922]), np.array([.922, .387]); sp = lambda x, z: tuple(map(float, SO + ST * x + SNn * z))      # 무대 앞줄 틀: x 앞줄을 따라(북 → 남), z 앞으로
PY = 49.81                                                                    # 광장 바닥 높이
rise = lambda x, z: PY + np.maximum(0, 391.5 - np.asarray(x, float)) * .05 * np.clip((12.5 - np.asarray(z, float)) / 3.5, 0, 1)
CTL = [(413.5, 3.2, 49.64), (418, 5, 49.5), (423.1, 6.8, 49.28), (427.5, 8.4, 49.0), (430.5, 9.4, 48.8), (432.6, 10.3, 48.6), (434.5, 11, 48.45), (408.6, 2, 49.66), (408, 5, 49.7),
       (405, 5, 49.72), (409, 7, 49.74), (413, 9, 49.74), (417, 11, 49.73), (421, 12.4, 49.7), (424.3, 13.9, 49.67), (425.1, 14.0, 49.72), (423, 13.35, 49.72), (424.6, 12.9, 49.6), (426.3, 13.4, 49.46), (427.6, 11.8, 49.12), (429.5, 11.0, 48.92), (431, 11.7, 48.74), (433, 12.8, 48.54), (430.6, 13.2, 48.76), (432.6, 14.4, 48.62), (434.4, 15.0, 48.5),
       (412, -2, 49.62), (414.4, .6, 49.62), (417.5, 1.9, 49.55), (422, 4, 49.34), (426.5, 6.1, 49.08), (430.3, 7.4, 48.82), (434.5, 8.2, 48.5), (415.6, -2.5, 49.74), (420, -.2, 49.65), (424, 1.6, 49.5), (427, 3, 49.25), (429.2, 3.6, 49.05), (431.8, 5, 48.85), (434.8, 5.9, 48.6),
       (408.6, -5.8, 49.47), (407.9, -9.5, 49.3), (407.2, -13, 49.1), (407.2, -18.5, 48.87), (413.5, -6, 49.58), (414.5, -10, 49.52), (413.2, -14, 49.3), (412, -18.3, 48.95), (405, -8, 49.52), (404, -13, 49.25), (402.4, -18.3, 48.92), (404, -3, 49.7), (401, -3, 49.74), (400.5, 1, 49.75), (402, 4, 49.75),
       (397, -1.5, 49.86), (394, -2.5, 50.1), (391.6, -3.5, 50.35), (393, 2.4, 49.95), (388, 4.5, 50.05), (416, -13, 48.7), (420, -9, 48.9), (425, -7, 48.6), (430, -4, 48.2), (433.6, -1.3, 47.9), (427, -1, 48.95), (418, -8, 49.2), (429, 1, 48.9)]
GONE = []
WH, YL, YT = "#e9e7df", "#dfb233", "#cf9a3a"

def build():
    h = Hand("j7", ZONE, CTL, seed=1907, join="paeru_jayu7", free=[Z11]); h.snap = 1; W, R, G, D, F = h.W, h.R, h.W.G, h.W.D, h.W.F; Pg = lambda q: Polygon(q).buffer(0)
    s6 = [p for p in J6.off(-J6.RW) if p[0] > 434.0]; n6 = [p for p in J6.off(J6.RW) if p[0] > 434.0]; ks, kn = curve(KS, 2) + s6[:6], curve(KN, 2) + n6[:6]
    road = Pg([(404.4, -21), *ks, *kn[::-1], (409.95, -21)]).intersection(h.Z); LS, LN = LineString(ks), LineString(kn)
    inr = lambda L, d: [g for g in lines(L.parallel_offset(d, "right" if L is LS else "left", join_style=1))]                            # 찻길 안쪽으로 d
    out = lambda L, d: max(lines(L.parallel_offset(d, "left" if L is LS else "right", join_style=1)), key=lambda g: g.length)          # 찻길 바깥쪽으로 d
    rim = lambda L, d=.22: LineString(L).buffer(d, cap_style=2)
    # ── 단 ──
    bedL = [(403.75, -4.55), (403.6, -7.0), (403.05, -10.0), (402.2, -13.6), (401.3, -18.6)]                # 안내판 화단의 낮은 돌담(길가)
    bedS = [(403.75, -4.55), (402.6, -4.3), (400.5, -4.2), (396.5, -4.3), (394.0, -4.7), (391.7, -6.4)]      # 화단 남쪽 경계석
    HA, HB, HN = np.array([393.95, -4.8]), np.array([396.25, -7.1]), np.array([-.7071, -.7071]); HC = HB + np.array([.7071, -.7071]) * 1.75                      # 헌수비 낮은 담(HA→HB)과 돌계단(HB→HC), HN: 오르는 쪽
    apr = h.level(Pg([tuple(HA), tuple(HB), tuple(HC), (399.0, -7.55), (401.0, -7.3), (402.6, -6.3), (403.4, -4.75), (400.5, -4.35), (396.5, -4.45)]).intersection(h.Z), [(403.2, -5.0, 50.1), (402.4, -6.1, 50.12), (399.6, -7.2, 50.2), (397.4, -8.2, 50.2), (396.2, -6.9, 50.16), (394.3, -4.8, 50.1), (397.0, -4.7, 50.06), (400.5, -4.7, 50.05)], fit=False)
    hst = Pg([tuple(HB), tuple(HC), tuple(HC + HN * 1.4), tuple(HB + HN * 1.4)]); h.level(hst, lambda x, z: 50.2 + .6 * np.clip(((np.asarray(x, float) - HB[0]) * HN[0] + (np.asarray(z, float) - HB[1]) * HN[1]) / 1.4, 0, 1), fit=False)
    hil = h.level(Pg([tuple(HA), tuple(HB), tuple(HB + HN * 1.4), tuple(HC + HN * 1.4), (394.6, -9.7), (391.8, -6.7), (391.7, -6.4), (394.0, -4.7)]).intersection(h.Z), [(394.0, -5.2, 50.72), (395.8, -7.2, 50.74), (396.4, -9.0, 50.84), (395.2, -8.2, 50.82), (394.6, -9.5, 51.0), (392.2, -6.8, 50.95), (393.4, -7.6, 51.0)], fit=False)
    bed = h.level(Pg([*bedS[::-1][:-1], *bedL, (400.9, -18.6), (398.4, -13.5), (394.6, -9.7), (391.0, -7.2)]).intersection(h.Z), [(403.5, -4.9, 50.12), (403.2, -8, 50.1), (402.6, -11, 49.85), (401.8, -14.5, 49.62), (400.5, -4.6, 50.05), (397, -4.7, 50.05), (394, -5.1, 50.3), (397.7, -6.7, 50.75), (400.9, -8.9, 50.85), (399.5, -11, 50.6), (394.6, -8, 50.75), (399.5, -14.5, 49.7)])
    hb = h.level(Pg([(399.15, 3.5), (396.8, 2.3), (393.2, .7), (390.9, -.4), (390.9, 3.35), (394.7, 3.95), (398.9, 5.0)]).intersection(h.Z), [(398.8, 4.2, 50.0), (396, 3, 50.05), (393, 2, 50.12), (391.2, 1.4, 50.2), (394.5, 3.7, 50.05), (391.1, 3.1, 50.12)])
    mound = h.level(Pg([(426.0, 14.6), *[p for p in ks if 425.6 < p[0] < 428.7 and p[1] > 11], (429.05, 12.2), tuple(SA - SN * 1.52), tuple(SB - SN * 1.52), (427.6, 14.95)]), [(425.7, 14.1, 49.68), (426.5, 13.6, 49.5), (427.4, 12.4, 49.25), (428.4, 11.5, 49.1), (429.1, 12.5, 48.98), (428.6, 14.2, 49.78), (427.6, 14.7, 49.82), (428.0, 13.8, 49.62)], fit=False)
    ebk = h.level(Pg([tuple(SA + SN * 1.52), (434.7, 15.05), (432.0, 16.4), (431.4, 16.0), tuple(SB + SN * 1.52)]).intersection(h.Z), [(432.6, 14.35, 48.72), (434.4, 15.1, 48.52), (432.0, 16.2, 49.75), (431.6, 15.8, 49.78), (433.0, 15.5, 49.3)])
    stp = Pg([tuple(SA - SN * 1.5), tuple(SA + SN * 1.5), tuple(SB + SN * 1.5), tuple(SB - SN * 1.5)]); h.level(stp, lambda x, z: 48.55 + .75 * np.clip(((np.asarray(x, float) - SA[0]) * SD[0] + (np.asarray(z, float) - SA[1]) * SD[1]) / 2.05, 0, 1), fit=False)
    dk = Pg([sp(0, 0), sp(14.97, 0), sp(14.97, -9.2), sp(-.35, -9.2), sp(-.35, -6.9)]); DY = 50.42; deck = h.level(dk, DY, fit=False)
    plaza = h.level(Pg([*[p for p in ks if p[1] > 4.3 and p[0] < 426.1], (426.0, 14.6), (427.6, 14.95), tuple(SB - SN * 1.52), tuple(SB), tuple(SB + SN * 1.52), (431.4, 16.0), (432.0, 16.4), (433.5, 20), (437, 40), (365, 40), (365, 3.4), (390.9, 3.4), (394.7, 4.0), (398.95, 5.05), (399.4, 3.4), (401.5, 4.4), (404.4, 4.4)]).intersection(h.Z).difference(unary_union([dk, hb, mound, ebk, stp])), rise)
    # ── 바닥 ──
    h.add("road", road, col="#7b7a78")
    walkS = Pg([(428.6, 11.0), *[p for p in ks if p[0] > 428.5], (434.75, 15.3), (432.55, 14.2), tuple(SA + SN * 1.6), tuple(SA - SN * 1.6), (429.05, 12.25)])
    h.add("walk", walkS.difference(stp), col="#b9b5ab", mat="stucco"); h.add("conc", stp, lift=-.05, walk=False); h.add("soil", mound, on=mound, col="#9a7d52"); ek = [tuple(SA + SN * 1.56 - SD * .12), (433.5, 14.62), (434.62, 15.12)]; h.add("soil", ebk.difference(rim(ek, .2)), on=ebk, col="#5d5038")
    c0 = Point(396.7, 25.2); ringg = c0.buffer(8.95, 48).difference(c0.buffer(8.3, 48)).intersection(plaza)
    mast_line = LineString([(389.2, 8.6), (392.5, 9.2), (396.5, 9.7), (401.7, 11.35), (411.2, 16.6), (420.6, 21.8), (424.9, 24.2), (429, 26.6)]); h.add("stone", ringg.union(mast_line.buffer(.18, cap_style=2)).intersection(plaza), on=plaza, col="#7b7872", mat="slab", lift=.045)
    tan = plaza.intersection(Pg([(402.5, 0), (402.3, 5.5), (400.4, 10.2), (401.7, 11.1), (411.2, 16.4), (420.6, 21.6), (424.9, 24.0), (431.6, 19), (431.4, 16.0), *[tuple(p) for p in ks[::-1] if p[0] < 429.5 and p[1] > 3]])); h.add("stone", tan, on=plaza, col="#ccc5b8", mat="slab"); h.add("stone", plaza, on=plaza, col="#cfcbc1", mat="slab")
    hbN, hbS = [(399.15, 3.5), (396.8, 2.3), (393.2, .7), (390.95, -.4)], [(398.9, 5.05), (394.7, 4.0), (390.9, 3.4)]; h.add("soil", hb.difference(unary_union([rim(hbN), rim(hbS, .26)])), on=hb, col="#6f6246"); h.add("stone", deck, on=deck, col="#7d655c", mat="hwood", lift=0.0)
    cafe = Pg(CAFE); shed = Pg([(424.25, 1.72), (429.1, 3.75), (430.1, 1.35), (425.25, -.7)]); yardc = Pg([(414.6, -9.65), (412.85, -6.2), (414.2, -5.1), tuple(PW), tuple(PW + CN * 3.9)])
    turf = Pg([(412.95, -5.75), (413.1, -4.2), (413.8, -2.05), (415.6, -1.15), (419.6, .95), (422.6, 2.4), (424.35, 2.35), tuple(P2 + CU * .3), tuple(P1), tuple(PW), (414.2, -5.1)]); h.add("turfmat", turf.difference(cafe), col="#35c22c", mat="stucco", lift=.135)
    slabW = Pg([(404.4, -21), *[p for p in ks if p[1] < 4.7 and p[0] < 408], (404.5, 4.7), (401.5, 4.7), (399.2, 3.55), (399.55, -4.2), *bedS[:3][::-1], *bedL[1:], (401.3, -21)]).intersection(h.Z); h.add("walk", slabW, col="#cfcdc9", lift=.06)
    ns = [(412.2, -21), (412.35, -18.5), (412.75, -15.2), (413.35, -13.2), (414.0, -11.5), (414.7, -9.7), (412.85, -6.2), (414.2, -5.1), *CAFE[:1], tuple(P2), (424.25, 1.72), (429.2, 3.72), (431.9, 5.2), (435.3, 6.4)]
    h.add("walk", Pg([*kn, (436, 8), *ns[::-1], (409.95, -21)]).difference(road), col="#cfcdc9"); h.add("conc", yardc, lift=.1); h.add("conc", unary_union([cafe, shed]).buffer(-.1), lift=-.02, walk=False)
    path = Pg([(399.6, -4.2), (399.2, 3.55), (396.8, 2.3), (393.2, .7), (390.8, -.5), (391.0, -7.0), *bedS[::-1][:4]]).intersection(h.Z); inp = path.buffer(-.3); g_ = LineString([(392.4, -4.1), (393.6, -3.6), (395.7, -2.6), (397.4, -1.5), (398.6, -.2), (399.2, 1.3)]).buffer(.62); b_ = LineString([(389.6, -6.5), (391.6, -5.6), (393.8, -4.5)]).buffer(.85); h.add("alley", b_.intersection(inp), col="#83a8bf", mat="cobp"); h.add("alley", g_.intersection(inp), col="#85a88c", mat="cobp"); h.add("alley", path, col="#97928f", mat="cobp")      # 기념탑 가는 칠한 길 들머리: 하늘빛 띠 끝과 풀빛 띠(위성)
    brk = Pg([(403.45, -4.85), (400.5, -4.5), (396.5, -4.6), (394.4, -4.9), (396.6, -6.5), (400.9, -7.4), (402.6, -6.4), (403.4, -5.8)]); brk = brk.union(apr); h.add("stone", brk.intersection(apr), on=apr, col="#a58d72", mat="bpave", lift=.02); h.add("conc", hst, lift=-.05, walk=False); trl = LineString([tuple((HB + HC) / 2 + HN * 1.3), (394.9, -10.2)]).buffer(.75, cap_style=2).intersection(hil); h.add("soil", trl, on=hil, col="#8d7a5c"); h.add("soil", hil.difference(LineString([tuple(HA), tuple(HB)]).buffer(.3, cap_style=2)), on=hil, col="#6f5f42"); h.add("stone", brk, on=bed, col="#a58d72", mat="bpave", lift=.02); AW = [tuple(HC), (399.0, -7.55), (401.0, -7.3), (402.5, -6.4)]; dead = unary_union([LineString(AW).buffer(.3, cap_style=2, join_style=2), LineString([tuple(HA), tuple(HB)]).buffer(.3, cap_style=2)]); bed_ = bed.difference(unary_union([rim(bedL, .24), rim(bedS), dead])); h.used = h.used.union(dead); h.add("soil", bed_, on=bed, col="#665a42")
    h.add("scrub", h.Z.difference(h.used), col="#665c3e")
    h.kerbed(("walk", "stone", "soil"), ("road",), gutter=.42); h.crossing(432.9, 12.6, 2.2); h.crossing(432.9, 7.9, 2.2)
    # ── 칠: 노란 줄, 글씨, 횡단보도 ──
    y6 = lambda s: [p for p in J6.off(s * 1.74) if p[0] > 434.0]
    for L, s, dy in ((LS, -1, .62), (LN, 1, .56)):
        for g in inr(L, dy): c = [p for p in g.coords if p[1] > -19 and p[0] < 432.2]; h.paint(c + y6(s), YL, .14)
    dE = np.array([.927, .375])
    for t, x, z in (("주", 408.0, 5.75), ("정", 410.75, 6.95), ("차", 413.55, 8.1), ("금", 416.35, 9.3), ("지", 419.15, 10.45)): ftext(h, (x, z), -dE, t, 1.15, 1.95, YL)
    ftext(h, (416.35, 3.75), -dE, "30", 1.45, 2.7, WH); ftext(h, (419.15, 4.95), dE, "금지", 1.75, 1.3, WH); ftext(h, (421.45, 5.9), dE, "진입", 1.75, 1.3, WH)
    ar = lambda c, t, L=1.35: (lambda c, t, m: Pg([c + t * a + m * b for a, b in ((-L, -.08), (.1, -.08), (.1, -.36), (L, 0), (.1, .36), (.1, .08), (-L, .08))]))(np.array(c, float), np.array(t, float) / np.hypot(*t), np.array([-t[1], t[0]]) / np.hypot(*t))
    h.paint(ar((427.3, 8.15), dE), WH); c = np.array([425.9, 7.55]); [h.paint([tuple(c - v * .85), tuple(c + v * .85)], WH, .13) for v in (np.array([.99, -.1]), np.array([.1, .99]))]
    ftext(h, (409.25, -3.05), (-.14, -.99), "통행", 2.35, 1.95, WH); ftext(h, (408.75, -5.75), (-.17, -.985), "일방", 2.35, 1.95, WH); h.paint(ar((407.6, -11.1), (-.17, -.985), 1.3), WH)
    a_ = math.atan2(.927, -.375); h.bars((432.95, 10.3), a_, 3.9, 3.1, 5, WH, .55)
    # 점자 블록: 카페 앞 굽은 띠, 광장 어귀 띠, 꽃상자 줄 앞 좁은 띠
    tl = out(LN, .52); q0, q1 = tl.project(Point(411.6, -4.7)), tl.project(Point(423.6, 4.3)); h.paint(shapely.ops.substring(tl, min(q0, q1), max(q0, q1)).buffer(.29, cap_style=2, join_style=2), YT, lift=.013, trim=False)
    h.paint([(404.2, 5.35), (401.9, 4.55), (399.1, 3.3), (396.7, 2.1), (393.4, .55)], "#d3a552", .3, lift=.012, trim=False); ts = out(LS, .5); q0, q1 = sorted((ts.project(Point(405.6, 6.1)), ts.project(Point(424.6, 14.7)))); h.paint(shapely.ops.substring(ts, q0, q1), "#d8b273", .28, lift=.012, trim=False)
    # 바닥 무늬: 분홍 돌 띠, 좁은 널돌 사이 황토 줄
    for a, b, w in (((405.4, -1.0), (402.4, .5), .5), ((404.0, 1.5), (401.4, 2.7), .45), ((403.2, -2.9), (401.6, -2.2), .4), ((420.0, 1.75), (420.8, 2.1), .4), ((417.3, .5), (418.0, .8), .4), ((413.0, -7.9), (412.5, -8.8), .5)): h.paint(LineString([a, b]).buffer(w / 2, cap_style=2), "#d3c0b4", lift=.006, trim=False)
    q = np.random.default_rng(77); gx, gz = dE, np.array([-dE[1], dE[0]])
    for i in range(-3, 14):
        for j in range(0, 5):
            o = np.array([405.2, 6.6]) + gx * (i * 1.9 + .95 * (j % 2)) + gz * (j * 1.25 + .9)
            if tan.buffer(-1.0).contains(Point(*o)) and q.uniform() < .62: a, b = q.uniform(.4, .62), q.uniform(.26, .4); r_ = Pg([o + gx * u * a + gz * v * b for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); h.paint(r_.exterior.buffer(.035, join_style=2), "#cbbda2", lift=.004, trim=False)
    dots(h, unary_union([tan, plaza]).intersection(Pg([(376.3, 6.4), (386, 5.4), (390.9, 3.7), (399.2, 5.2), (401.4, 7.2), (400.6, 10.7), (396.5, 9.3), (389.2, 8.1), (384.6, 9.9), (377.6, 7.6)])), h.top)
    c16 = Point(396.7, 25.2); h.paint(c16.buffer(16.5, 64).difference(c16.buffer(15.8, 64)).intersection(Pg([(385.7, 12.9), (386.6, 13.9), (391.0, 10.9), (390.0, 9.7)])), "#7b7872", lift=.012, trim=False)
    h.paint(Pg([tuple(SB - SN * 1.5 + SD * .08), tuple(SB + SN * 1.5 + SD * .08), tuple(SB + SN * 1.5 + SD * 1.05), tuple(SB - SN * 1.5 + SD * 1.05)]), "#96948f", lift=.006, trim=False)
    h.bake()
    # ── 광장으로 오르는 돌계단 여덟 단 ──
    ya, yb = h.gy(*(SA - SD * .35)), h.gy(*(SB + SD * .35)); h.flight(SA, SB, SW_, ya, yb, 8, "#c4bfb3", "slab", .6); stringer(h, SA, SB, SW_ + .4, ya, yb, "#b9b4a8")
    # ── 화단의 낮은 돌담 ──
    yw = lambda L, d: (lambda q: h.gy(*(np.array(LineString(L).interpolate(q).coords[0]) + d)) + .06); h.wall(bedL, yw(bedL, (-.5, 0)), "#8a7f6e", mat="dia", th=.36, side=tw(bedL, (398, -9)), capc="#b7b1a5", caph=.09, y0=lambda q: h.gy(*(np.array(LineString(bedL).interpolate(q).coords[0]) + (.35, 0))) - .5, step=1.0)
    h.wall(bedS, yw(bedS, (0, -.5)), "#c1bdb2", mat="stone", th=.2, side=tw(bedS, (398, -9)), y0=lambda q: h.gy(*(np.array(LineString(bedS).interpolate(q).coords[0]) + (0, .3))) - .4, step=1.2)
    rb = [(398.9, 5.05), (394.7, 4.0), (390.9, 3.4)]; h.wall(rb, lambda q: 50.2, "#96543f", mat="brick", th=.22, side=tw(rb, (394, 1)), capc="#a9a498", caph=.05, y0=49.4)
    hn = [(399.15, 3.5), (396.8, 2.3), (393.2, .7), (390.95, -.4)]; h.wall(hn, yw(hn, (.1, .5)), "#c1bdb2", mat="stone", th=.16, side=tw(hn, (394, 3)), y0=49.3, step=1.2)
    mk = [(426.0, 14.6), (427.6, 14.95), tuple(SB - SN * 1.56)]; h.wall(mk, lambda q: 49.9, "#b9b4a8", mat="stone", th=.16, side=tw(mk, (428, 13.5)), y0=49.2, step=1.0)
    h.wall(ek, lambda q: float(np.interp(q, [0, 2.4], [49.02, 48.78])), "#b9b4a8", mat="stone", th=.18, side=tw(ek, (433, 16)), y0=48.1, step=.8)
    aw = AW; h.wall(aw, yw(aw, (-.25, -.5)), "#a8a297", mat="ashlar", th=.26, side=tw(aw, (399, -11)), y0=lambda q: 49.7, capc="#b9b5aa", capw=.03, caph=.06, step=1.0); heonsu(h, HA, HB, HC, HN); cafe023(h); stage(h, DY); things(h, LS, out)
    # ── 나무 ──
    q = np.random.default_rng(91); fo = h.Z.intersection(Pg([(414.5, -19), (414.6, -12.5), (416.6, -10.2), tuple(np.array(CAFE[3]) + CN * 1.8), tuple(np.array(CAFE[2]) + CN * 1.6), (427.0, -1.6), (431.0, .8), (433.2, 3.6), (437, 4.6), (437, -8), (424, -14), (414, -24)])).buffer(-.4)
    for x, z, H in ((418.6, -10.3, 10.5), (422.6, -7.8, 11.5), (426.6, -5.6, 11.0), (428.8, -1.4, 9.6), (432.0, .4, 10.4), (416.2, -13.2, 10.8), (430.6, -3.2, 9.2)): h.tree(x, z, H, "zelkova")
    for x, z in h.scatter(fo, 2.5, 92, .3): q.uniform() < .5 and bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.35, .7), "shrub", .75)
    bd = bed.difference(brk.buffer(.5)).buffer(-.55); near = LineString([(401.9, -6.4), (402.3, -9), (401.4, -13), (400.6, -17.6)])
    for x, z in h.scatter(bd, 1.15, 93, .1): bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.5, .85) if near.distance(Point(x, z)) < 1.6 else q.uniform(.4, .65), "shrub", .9)
    for x, z, H, k in ((398.6, -10.6, 10.5, "zelkova"), (400.0, -13.2, 9.5, "pine"), (392.9, -7.1, 9.8, "cherry"), (400.4, -16.2, 9.0, "pine"), (392.1, 8.6, 4.2, "cherry")): h.tree(x, z, H, k)
    for a in np.arange(0, 6.28, .7): bush_mark(D, 392.1 + .72 * math.cos(a), h.gy(392.1, 8.6) + .12, 8.6 + .72 * math.sin(a), .36, "shrub", .8)
    LH = LineString([(398.2, 4.3), (396.2, 3.1), (393.4, 1.9), (391.4, 1.0)])
    for v in np.arange(1.4, LH.length, .85): p = LH.interpolate(v); bush_mark(D, p.x, h.gy(p.x, p.y) + .15, p.y, .82 if v < 4 else .7, "shrub", .95)
    p = LH.interpolate(.1); bush_mark(D, p.x, h.gy(p.x, p.y) + .1, p.y, .5, "shrub", .9)
    for x, z in h.scatter(hb.buffer(-.3), .95, 94, .1): bush_mark(D, x, h.gy(x, z) + .08, z, q.uniform(.35, .55), "shrub", .8)
    h.W.lines += [[round(a[0], 2), round(a[1], 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)] for a, b in (((401.5, 7.5), (421.5, 16.2)), ((402.0, -1.5), (398, 8.0)), ((414.4, .0), (426.0, 5.3)))]
    return h

def cafe023(h):
    """카페 023: 흰 가슴벽 띠에 자줏빛 글자, 밤색 말이 차양, 흰 기둥 사이 큰 유리"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; y0, yt = 49.95, 53.05; wh = "#efede7"; H = PY + .04
    fs = shell(h, Pg_(CAFE), y0, yt, M(wh, "stucco"), front=lambda fr, L: (abs(L - 9.24) < .2 and fr.n[1] > .5) or abs(L - math.dist(P1, PW)) < .1 and fr.n[0] < -.3, st=0, side=M("#efede6", "stucco"), par=.35, roof="#4a6b48", capcol="#dcdad3")
    for fr, L, a, b in fs:
        X = lambda u: u - L / 2; big = L > 5; lo = min(h.gy(*fr.uv(X(e * L), .3)) for e in (0, 1)) - .3
        e0, e1 = (-.123, .38) if big else (-.34, .123); fr.box(G, X(e0), X(L + e1), H + 2.71, H + 3.87, -.3, .36, M(wh, "stucco"), top=M("#e3e1da", "stucco"), skip=""); fr.box(D, X(-.36), X(L + .36), H + 2.68, H + 2.72, -.1, .34, PL("#8d8a84"), skip="")
        fr.box(G, X(-.14 if big else -.2), X(L + (.2 if big else .14)), H + 2.36, H + 2.62, .02, .42, PL("#5b403b"), skip=""); fr.box(D, X(-.1), X(L + .1), H + 2.4, H + 2.44, .42, .44, PL("#7a5a52")); G.quad(*[fr.p(X(u), y, .0) for u, y in ((0, H + 2.5), (L, H + 2.5), (L, H + 2.75), (0, H + 2.75))], M(wh, "stucco"))
        for u0, u1 in (((0, .3), (1.55, 1.95), (3.3, 3.8), (6.3, 6.75)) if big else ((0, .3), (2.35, L))): fr.box(G, X(u0), X(u1), lo, H + 2.52, -.12, .02, M(wh, "stucco"))
        if big:
            shopglass(h, fr, X(.3), X(1.55), H + .1, 2.4, n=1, sash="white", back="#5d5f58", kd=5); shopglass(h, fr, X(1.95), X(3.3), H + .1, 2.4, n=1, sash="white", back="#4a3a2e", kd=5, seed=9); shopglass(h, fr, X(3.8), X(6.3), H + .1, 2.4, n=2, sash="silver", back="#6d7474", kd=5, seed=12)
            fr.box(D, X(5.06), X(6.26), H + .16, H + 1.3, .045, .05, PL("#b4d3cf")); fr.box(D, X(4.92), X(4.98), H + .8, H + 1.5, .05, .1, PL("#c9cccd"), skip=""); fr.box(D, X(5.3), X(5.5), H + 1.75, H + 1.95, .05, .056, PL("#2c6fb5"))
            for u in (2.2, 2.75): fr.box(D, X(u), X(u + .34), H + .75, H + .79, -.02, .06, PL("#8a5a34")); [fr.box(D, X(u + e), X(u + e + .03), H + .12, H + .75, .0, .05, PL("#b0703c")) for e in (.03, .28)]      # 나무 걸상
            fr.box(G, X(3.8), X(6.75), lo, H + .1, -.1, .03, PL("#4a4845")); fr.box(G, X(0), X(3.8), lo, H + .1, -.1, .02, M(wh, "stucco")); fr.box(G, X(6.75), X(8.95), lo, H + .02, -.1, .03, PL("#4a4845"))
            fr.box(G, X(6.75), X(8.95), H + .02, H + .58, -.08, .02, M("#8d5a3b", "hwood")); F.quad(fr.uv(X(6.8), .02), fr.uv(X(8.9), .02), H + .62, H + 2.48, M("#4d5148", "plain"), "shop", n=3, ch=1.86, seed=5, sash=0 + 8 * 6, opt=3); [fr.box(D, X(a_), X(b_), H + c_, H + d_, .02, .09, PL("#f1efe9")) for a_, b_, c_, d_ in ((6.75, 8.95, .56, .66), (6.75, 8.95, 1.78, 1.87), (6.75, 8.95, 2.42, 2.52), (6.75, 6.83, .6, 2.5), (7.45, 7.52, .6, 2.5), (8.15, 8.22, .6, 2.5), (8.87, 8.95, .6, 2.5))]
            fr.box(G, X(8.95), X(L), lo, H + 2.52, -.12, .02, M("#9a5a46", "stucco")); fr.box(D, X(9.0), X(9.2), H + 1.2, H + 1.5, .02, .03, PL("#e9e6e4"))
            W.sign(fr, X(5.15), H + 3.3, .375, 3.7, 1.0, "cafe 023", (wh, "#6b4650"), bare=True)
            fr.box(D, X(3.42), X(3.68), H + 1.12, H + 1.36, .02, .16, PL("#c23a30"), skip=""); fr.box(D, X(3.44), X(3.66), H + 1.36, H + 1.42, .03, .14, PL("#b03027"), skip=""); fr.box(D, X(3.5), X(3.7), H + .9, H + 1.08, .02, .1, PL("#33312f"), skip="")      # 빨간 우편함
            for u in (3.55,): fr.box(D, X(u - .02), X(u + .02), H + 1.62, H + 1.95, .02, .05, PL("#2b2a29")); cone_(D, *fr.uv(X(u), .16), H + 1.62, .05, .09, .2, PL("#d9d3bf"), n=6); cone_(D, *fr.uv(X(u), .16), H + 1.82, .1, .02, .08, PL("#2b2a29"), n=6)
            for u in (1.0, 4.3, 7.3): fr.box(D, X(u - .02), X(u + .02), H + 3.87, H + 4.0, .1, .14, PL("#c9c9c6"), skip=""); fr.box(D, X(u - .22), X(u + .22), H + 3.98, H + 4.05, .1, .55, PL("#e6e6e2"), skip=""); W.lamps.append([round(float(v), 2) for v in fr.p(X(u), H + 3.9, .6)])
            pts = [(-.1, -.4), (2.4, -.4), (5.6, -.4), (8.9, -.4), (8.9, -4.6), (4.6, -4.8), (.8, -4.4)]                                                       # 옥상의 전구 줄 기둥
            for k, (u, v) in enumerate(pts): q = fr.uv(X(u), v); cone_(D, q[0], q[1], yt, .025, .02, 2.35, PL("#4a4c4e"), n=5)
            for (u, v), (u2, v2) in zip(pts, pts[1:] + pts[:1]):
                for i in range(6): e0, e1 = i / 6, (i + 1) / 6; sg = lambda e: yt + 2.3 - .5 * (1 - (2 * e - 1) ** 2); p, p2 = (fr.uv(X(u + (u2 - u) * e), v + (v2 - v) * e) for e in (e0, e1)); D.beam(V(p[0], sg(e0), p[1]), V(p2[0], sg(e1), p2[1]), .014, .014, PL("#2e2f30")); i % 2 and D.cbox((p[0], sg(e0) - .07, p[1]), (.06, .09, .06), PL("#f1e6b8"))
            for u, v, c_ in ((2.0, -2.0, "#e9e6df"), (4.4, -1.8, "#c25a45"), (6.6, -2.2, "#e9e6df"), (3.2, -3.8, "#c25a45")): fr.box(D, X(u - .4), X(u + .4), yt + .66, yt + .71, v - .4, v + .4, PL(c_), skip=""); fr.box(D, X(u - .04), X(u + .04), yt + .05, yt + .66, v - .04, v + .04, PL("#c9c9c6"), skip=""); [fr.box(D, X(u + e - .18), X(u + e + .18), yt + .05, yt + .42, v - .18, v + .18, PL(c_), skip="") for e in (-.75, .75)]
        else:
            F.quad(fr.uv(X(.32), .02), fr.uv(X(1.3), .02), H + .1, H + 2.5, M("#eceae4", "plain"), "door", n=1, ch=2.4, seed=3, sash="white"); shopglass(h, fr, X(1.35), X(2.35), H + .1, 2.4, n=1, sash="white", back="#59584f", kd=5, seed=14); fr.box(D, X(1.3), X(1.36), H + .1, H + 2.5, .0, .06, PL("#f1efe9"))
            q = fr.uv(X(.05), .62); cone_(D, q[0], q[1], H + 1.55, .02, .02, .3, PL("#d9d9d4"), n=5); cone_(D, q[0], q[1], H + 1.35, .06, .12, .2, PL("#e6e3d8"), n=6)
        glow(h, fr, 0, H + 2.0)
    q = PW + CN * 1.0 - CU * -.6; cone_(D, q[0], q[1], yt + .3, .03, .03, .9, PL("#9a9c9d"), n=5); fd = Fr(q, np.array([.6, .8])); [fd.box(D, -r, r, yt + 1.2 + a_, yt + 1.2 + b_, .05, .1, PL("#e4e4e1"), skip="") for r, a_, b_ in ((.2, -.42, .42), (.34, -.3, .3), (.42, -.16, .16))]      # 접시 안테나
    # 동쪽 붉은 흙빛 창고: 갈색 문, 낮은 문
    or_, H2 = "#b3643c", 51.72; A, B = np.array([424.25, 1.72]), np.array([429.1, 3.75]); t = (B - A) / np.hypot(*(B - A)); fr = Fr(A, t); L = float(np.hypot(*(B - A)))
    for u0, u1, yy, c in ((0, 1.35, 51.8, "#a5654f"), (1.35, 3.45, 51.8, or_), (3.45, L, 51.42, or_)): fr.box(G, u0, u1, 48.6, yy, -2.6, 0, M(c, "stucco"), top=M("#8d8a84", "stucco"), skip="d")
    fr.box(D, 1.3, 3.5, 51.8, 51.86, -2.62, .05, PL("#8f5434")); fr.box(D, 3.45, L + .03, 51.42, 51.47, -2.62, .05, PL("#8f5434")); [fr.box(D, *q_, .0, .025, PL("#9c5534")) for q_ in ((1.9, 1.94, 49.6, 50.75), (2.75, 2.79, 49.6, 50.75), (1.9, 2.79, 50.73, 50.78), (1.35, 1.38, 49.3, 51.8))]; fr.box(D, 1.98, 2.04, 50.1, 50.25, .0, .06, PL("#d5d3cc"), skip=""); fr.box(D, .2, .28, 50.35, 50.43, .0, .06, PL("#d9b34a"), skip="")
    W.sign(fr, 3.7, 51.15, .03, .3, .22, "76", ("#2456a8", "#f2f2ee"), bare=True); q = fr.uv(4.1, -.5); cone_(D, q[0], q[1], 51.4, .06, .06, 1.2, PL("#e9e9e5"), n=7); fr.box(G, -.05, 1.0, 49.2, H + .02, .0, .42, M("#dfe2e4", "stucco"), skip="d")
    # 서쪽 마당 울: 초록 기둥에 밤색 널, 초록 틀 문
    gn = PL("#3f9f63"); pl = [M(c, "hwood") for c in ("#6b342a", "#743a2f", "#632f26")]; Q = [(414.6, -9.6), (414.02, -8.47), (413.44, -7.33), (412.85, -6.2)]
    for a, b in zip(Q, Q[1:]):
        ga, gb = h.gy(*a) , h.gy(*b); [G.beam(V(a[0], ga + .12 + .145 * k, a[1]), V(b[0], gb + .12 + .145 * k, b[1]), .03, .125, pl[k % 3]) for k in range(9)]; D.beam(V(a[0], ga + 1.44, a[1]), V(b[0], gb + 1.44, b[1]), .05, .05, PL("#cfd6cf")); fence_(h, a, b, min(ga, gb) - .4, max(ga, gb) + 1.5)
    for p in Q: g = h.gy(*p); cone_(D, p[0], p[1], g - .1, .06, .06, 1.62, gn, n=8); cone_(D, p[0], p[1], g + 1.52, .065, .065, .05, PL("#e4e4df"), n=8)
    a, b = np.array([412.95, -6.1]), np.array([414.2, -5.12]); g = h.gy(*a); fr = Fr(a, (b - a) / np.hypot(*(b - a))); L = float(np.hypot(*(b - a))); [fr.box(G, L * k / 6 + .02, L * (k + 1) / 6 - .01, g + .1, g + 1.62, -.02, .02, pl[k % 3], skip="") for k in range(6)]; [fr.box(D, *q_, -.035, .035, gn, skip="") for q_ in ((0, L, g + .06, g + .13), (0, L, g + 1.6, g + 1.68), (0, .07, g, g + 1.68), (L - .07, L, g, g + 1.68), (0, L, g + .85, g + .91))]; fence_(h, a, b, g - .4, g + 1.7)
    for a, b in ((PW + CN * 3.9, Q[0]),): fence_(h, a, b, 49.0, 51.2); d_ = Fr(np.array(b, float), (np.array(a) - np.array(b)) / math.dist(a, b)); [d_.box(G, 0, math.dist(a, b), 49.6 + .15 * k, 49.72 + .15 * k, -.015, .015, pl[k % 3], skip="") for k in range(9)]
    x, z = 413.0, -5.35; g = h.gy(x, z); fr = Fr((x, z), np.array([.3, .95])); bl = PL("#79bfe0"); fr.box(D, -.24, .24, g + .4, g + .44, -.24, .22, bl, skip=""); [fr.box(D, a_ - .02, a_ + .02, g, g + .42, b_ - .02, b_ + .02, bl, skip="") for a_ in (-.21, .21) for b_ in (-.2, .19)]; fr.box(D, -.24, .24, g + .5, g + .84, -.26, -.22, bl, skip=""); [fr.box(D, a_ - .02, a_ + .02, g + .6, g + .64, -.24, .2, bl, skip="") for a_ in (-.24, .24)]; h.W.fences.append([x, z, .25, round(g - .3, 2), round(g + .9, 2)])      # 하늘색 걸상

def dots(h, G, top=None):
    """판돌길에 박힌 작은 검은 네모(하늘에서 찍은 사진: 길 방향 1.1 m, 줄 사이 .95 m, 한 줄씩 어긋남)"""
    d = np.array([.96, .28]); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); o = np.array([376.0, 3.0]); g = G.buffer(-.2)
    for i in range(-16, 26):
        for j in range(-6, 14):
            c = o + d * (1.1 * i + .55 * (j % 2)) + n * .95 * j
            if g.contains(Point(*c)): h.paint(Polygon([c + d * a + n * b for a, b in ((-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1))]), "#54555a", lift=.008, trim=False)

def Pg_(q): return Polygon(q).buffer(0)

def stage(h, DY):
    """야외무대: 밤색 마루와 앞판, 북쪽 옆 계단, 흰 트러스, 어두운 옆막이 둘, 흰 뒷건물"""
    W, G, D, F = h.W, h.W.G, h.W.D, h.W.F; fr = Fr(SO, ST * -1.0); X = lambda x: -x                         # fr: 앞에서 볼 때 오른쪽이 북쪽
    br = M("#5b4038", "hwood"); g0 = PY - .5; T = DY + .005
    h.walls += [LineString([sp(0, .0), sp(14.97, .0)]), LineString([sp(14.97, 0), sp(14.97, -9.2)]), LineString([sp(-.35, -9.2), sp(14.4, -9.2)]), LineString([sp(-.35, -4.4), sp(-.35, -9.2)]), LineString([sp(0, 0), sp(0, -4.6)])]
    fr.box(G, X(14.97), X(0), g0, T, -.06, .015, br, skip="db"); fr.box(D, X(14.97), X(0), T - .05, T + .02, -.02, .05, PL("#8b7268"), skip="b")
    for x, s in ((0, 1), (14.97, -1)): f = Fr(sp(x, -4.6), SNn * -s if s > 0 else SNn, ST * -s if s > 0 else ST); f.box(G, -4.6, 4.6, g0, T, -.06, .015, br, skip="db")
    n = SNn; a, b = np.array(sp(-1.24, -2.35)), np.array(sp(-.02, -2.35)); h.flight(a, b, 4.5, h.gy(*np.array(sp(-1.5, -2.35))), DY, 4, "#6d5148", "hwood", .5)
    for k in range(4): y = h.gy(*sp(-1.5, -2.35)); y += (DY - y) * (k + 1) / 4; p, q = sp(-1.24 + 1.22 * k / 4, -.1), sp(-1.24 + 1.22 * k / 4, -4.6); D.beam(V(p[0], y - .02, p[1]), V(q[0], y - .02, q[1]), .05, .04, PL("#a58d82"))
    # 트러스
    w = PL("#eef0f0"); zt, x0, x1, TY, GH, GW = -6.7, -.35, 13.9, 59.8, .72, .3; pt = lambda x, y, z: V(*(lambda q: (q[0], y, q[1]))(sp(x, z)))
    for x in (x0, x1):
        q_ = sp(x, zt); yb = h.gy(*q_) - .05; cone_(G, q_[0], q_[1], yb, .27, .27, TY - GH - yb + .05, M("#eceeee", "stucco"), n=16); cone_(D, q_[0], q_[1], yb, .42, .42, .09, PL("#c9cdce"), n=16)
        q = sp(x, zt); W.fences.append([round(q[0], 2), round(q[1], 2), .34, round(yb - .5, 2), round(yb + 3, 2)])
    for y in (TY - GH, TY): [G.beam(pt(x0 - .32, y, zt + v), pt(x1 + .32, y, zt + v), .075, .075, w) for v in (-GW, GW)]
    m = 15
    for i in range(m):
        a_, b_ = x0 + (x1 - x0) * i / m, x0 + (x1 - x0) * (i + 1) / m
        for v in (-GW, GW): D.beam(pt(a_, TY - GH, zt + v), pt(b_, TY, zt + v) if i % 2 else pt(b_, TY - GH, zt + v), .03, .03, w) if i % 2 else D.beam(pt(a_, TY, zt + v), pt(b_, TY - GH, zt + v), .03, .03, w)
        D.beam(pt(a_, TY - GH, zt + GW), pt(a_, TY, zt + GW), .03, .03, w); D.beam(pt(a_, TY, zt - GW), pt(a_, TY, zt + GW), .03, .03, w)
    for x in (2.2, 4.6, 7.0, 9.4, 11.8): D.beam(pt(x, TY - GH - .01, zt + .2), pt(x, TY - GH - .25, zt + .3), .16, .16, PL("#3b3d40"))
    # 흰 뒷건물(무대 뒤 가림벽, 회색 문)과 지붕
    yt = 53.6; q = Polygon([sp(-.2, -9.2), sp(14.2, -9.2), sp(14.2, -12.06), sp(-.2, -12.06)]); fs = shell(h, q, PY + .02, yt - .16, M("#eceded", "stucco"), front=lambda f, L: abs(L - 14.4) < .1 and f.n[0] > .5, st=0, side=M("#eceeee", "stucco"), par=.3, roof="#8ea6c2", capcol="#c3ccd2")
    fw = Fr(sp(0, -12.06), ST, SNn * -1.0)                                                                       # 서쪽(화장실 쪽) 벽: 1 m 마다 이음, 어두운 작은 창 둘, 은빛 갓
    for x in np.arange(.9, 14.2, 1.0): fw.box(D, x - .01, x + .01, 50.6, yt - .05, .0, .015, PL("#c2c8cb"), skip="b")
    for x in (3.3, 11.6): fw.box(D, x - .42, x + .42, 51.75, 52.65, .0, .03, PL("#cfd4d6"), skip="b"); fw.box(D, x - .36, x + .36, 51.81, 52.59, .02, .045, PL("#2f3a42"), skip="b")
    for f, L, a, b in fs:
        F.quad(a, b, DY - .3, yt, M("#e8e9e8", "stucco"), 0, seed=4); X2 = lambda x: L / 2 - (x + .2)
        for x in np.arange(1.0, 14.1, 1.22): f.box(D, X2(x) - .012, X2(x) + .012, DY, yt - .02, .0, .02, PL("#b9bcbd"))
        f.box(D, X2(12.4) - .47, X2(12.4) + .47, DY, DY + 2.0, .0, .04, PL("#a9adb0")); f.box(D, X2(12.4) + .3, X2(12.4) + .36, DY + .95, DY + 1.05, .04, .08, PL("#5c6063"))
    ry = yt - .1; f = Fr(sp(7.0, -9.95), ST); f.box(D, -6.7, 6.7, ry - .05, ry + .03, -.1, .1, PL("#39424b"), skip="b")                                              # 지붕 물받이 줄
    for x, z in ((.75, -11.0), (13.3, -11.1)):                                                                 # 지붕 양 끝의 에어컨 바깥 틀
        f = Fr(sp(x, z), ST); f.box(G, -.45, .45, ry + .1, ry + .95, -.2, .2, M("#e4e6e4", "stucco"), skip=""); f.box(D, -.33, .2, ry + .22, ry + .84, .2, .215, PL("#5a6165"), skip="b"); [f.box(D, -.33, .2, ry + .22 + .1 * k, ry + .235 + .1 * k, .215, .225, PL("#c9cdce"), skip="b") for k in range(7)]
    f = Fr(sp(14.2, -10.7), SNn * -1.0, ST)                                                                    # 남쪽 옆면: 배관과 배전함
    for u, w_ in ((-1.15, .05), (-.75, .07), (.2, .05), (.95, .09)): f.box(D, u - w_, u + w_, PY + .1, yt - .3, .0, .1, PL("#8e979d"), skip="b")
    f.box(G, .1, .85, PY + .2, PY + 1.5, .0, .32, M("#cfd3d4", "stucco"), skip="d"); f.box(D, -.55, .0, PY + 1.0, PY + 1.7, .0, .16, PL("#b9bec0"), skip="d")
    for x0_, x1_ in ((-.2, 3.3), (10.9, 14.6)): f = Fr(sp((x0_ + x1_) / 2, -8.1), ST * -1); f.box(G, -(x1_ - x0_) / 2, (x1_ - x0_) / 2, DY - .02, DY + 2.5, -.12, .12, M("#4a3632", "hwood"), top=PL("#4b3b3b"), skip="d"); f.box(D, -(x1_ - x0_) / 2 - .03, (x1_ - x0_) / 2 + .03, DY + 2.46, DY + 2.53, -.14, .14, PL("#7a6868"), skip=""); fence_(h, sp(x0_, -8.1), sp(x1_, -8.1), DY - .3, DY + 2.5)
    f = Fr(sp(-.25, -10.6), SNn, ST * -1.0)                                                                  # 북쪽 옆면: 배전함과 환기창
    for u in (-.9, .1): f.box(G, u, u + .8, PY + .3, PY + 1.9, .0, .3, M("#d9dbd9", "stucco"), skip="d"); [f.box(D, u + .15, u + .65, PY + 1.35 + .1 * k, PY + 1.39 + .1 * k, .3, .315, PL("#9da1a2")) for k in range(3)]

def planter(h, c, t, L=1.35, cols=("#7a55b8", "#9a7ad0"), seed=1):
    """나무 살 꽃상자: 세로 살 상자에 꽃 한가득. t: 긴 쪽 방향"""
    D, G = h.W.D, h.W.G; fr = Fr(np.array(c, float), np.array(t, float) / np.hypot(*t)); g = h.gy(*c); w = [M(k, "hwood") for k in ("#b57a3c", "#a96f35", "#bd8443")]; d = .3; q = np.random.default_rng(seed)
    fr.box(G, -L / 2, L / 2, g + .02, g + .5, -d, d, w[0], top=PL("#3d4a2c"), skip="d"); fr.box(D, -L / 2 - .04, L / 2 + .04, g + .47, g + .53, -d - .04, d + .04, w[2], top=PL("#4a5a33"), skip="d")
    for k in range(int(L / .13)): u = -L / 2 + .02 + k * .13; [fr.box(D, u, u + .1, g + .03, g + .47, *z, w[k % 3], skip="d") for z in ((d, d + .02), (-d - .02, -d))]
    for k in range(9): p = fr.uv(-L / 2 + .12 + (L - .24) * k / 8, q.uniform(-.1, .1)); bush_mark(D, p[0], g + .5, p[1], .24, "shrub", .8)
    for k in range(46): p = fr.uv(q.uniform(-L / 2 + .04, L / 2 - .04), q.uniform(-d + .02, d - .02)); y = g + q.uniform(.64, .8); s = q.uniform(.035, .06); cone_(D, p[0], p[1], y, s, s * .3, .05, PL(cols[int(q.integers(len(cols)))]), n=5)
    a, b = fr.uv(-L / 2, 0), fr.uv(L / 2, 0); [h.W.fences.append([*(round(float(v), 2) for v in (*fr.uv(-L / 2, z), *fr.uv(L / 2, z))), round(g - .3, 2), round(g + .85, 2)]) for z in (-.2, .2)]

def barrier(h, a, b, feet):
    """노랑검정 막대 울"""
    D = h.W.D; a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; n = max(3, round(L / .36)); ga, gb = h.gy(*a), h.gy(*b); Y = lambda u: ga + (gb - ga) * u / L + .5
    for k in range(n): p, q = a + t * L * k / n, a + t * L * (k + 1) / n; D.beam(V(p[0], Y(L * k / n), p[1]), V(q[0], Y(L * (k + 1) / n), q[1]), .11, .11, PL("#e2b321" if k % 2 else "#26272a"))
    for u in feet: p = a + t * u; g = h.gy(*p); D.beam(V(p[0], g - .05, p[1]), V(p[0], Y(u), p[1]), .08, .08, PL("#26272a")); m = np.array([-t[1], t[0]]) * .22; D.beam(V(p[0] - m[0], g + .02, p[1] - m[1]), V(p[0] + m[0], g + .02, p[1] + m[1]), .1, .04, PL("#26272a"))
    fence_(h, a, b, min(ga, gb) - .3, max(ga, gb) + .62)

def mast(h, x, z, face):
    """광장 조명 기둥: 잿빛 굵은 기둥, 가운데 이음 고리, 위에 큰 투광등과 작은 등들, 가는 안테나. face: 등이 비추는 쪽"""
    G, D = h.W.G, h.W.D; g = h.gy(x, z); c = PL("#6a6562"); dk = PL("#4b4a4c"); G.cbox((x, g + .03, z), (.62, .06, .62), PL("#5b5754")); cone_(G, x, z, g, .2, .185, 5.0, c, n=12); cone_(D, x, z, g + 4.92, .25, .25, .2, c, n=12); cone_(G, x, z, g + 5.1, .165, .13, 4.75, c, n=12); f = np.array(face, float) / np.hypot(*face); fr = Fr((x, z), np.array([f[1], -f[0]]), f)
    for u in (-.42, .42): fr.quad(G, [(u - .38, g + 9.35, .52), (u + .38, g + 9.35, .52), (u + .38, g + 10.15, .3), (u - .38, g + 10.15, .3)], PL("#dfe3e6")); fr.box(G, u - .4, u + .4, g + 9.42, g + 10.2, -.2, .3, dk, skip=""); D.beam(fr.p(u - .4, g + 9.33, .54), fr.p(u + .4, g + 9.33, .54), .05, .05, dk)
    fr.box(D, -.5, .5, g + 9.2, g + 9.3, -.08, .08, dk, skip=""); fr.box(D, -.72, .72, g + 8.35, g + 8.42, -.04, .04, c, skip="")
    for u in (-.75, .75): fr.box(D, u - .16, u + .16, g + 8.2, g + 8.44, .0, .3, dk, skip="")
    for y, s in ((7.25, 1), (6.65, 1), (7.6, -1)): fr.box(D, *sorted((s * .14, s * .5)), g + y, g + y + .26, -.05, .26, dk, skip="")
    q = fr.uv(.1, -.28); cone_(D, q[0], q[1], g + 9.8, .02, .012, 2.2, PL("#bfc3c4"), n=5); h.W.lamps.append([round(x + f[0] * .8, 2), round(g + 9.4, 2), round(z + f[1] * .8, 2)]); h.W.fences.append([round(x, 2), round(z, 2), .3, round(g - .5, 2), round(g + 4, 2)])

def things(h, LS, out):
    W, G, D = h.W, h.W.G, h.W.D
    # 꽃상자
    pu, rd, mx = ("#7d58bb", "#9d80d3", "#6a47a8"), ("#e0447c", "#d8306a", "#ef7aa2"), ("#e6cf3c", "#8a63c4", "#f0e08a"); ed = out(LS, 1.18)
    for k, (x, z, c) in enumerate(((425.3, 15.4, pu), (422.4, 14.4, rd), (419.5, 13.1, pu), (417.0, 12.0, rd), (414.6, 11.0, mx), (412.1, 9.9, rd), (410.1, 9.0, pu), (407.4, 7.7, pu), (405.0, 6.6, rd))):
        q = ed.project(Point(x, z)); p = np.array(ed.interpolate(q).coords[0]); a, b = (np.array(ed.interpolate(q + e).coords[0]) for e in (-.5, .5)); planter(h, tuple(p), b - a if 0 < k < 8 else (.927, .375), 1.35, c, 40 + k)
    planter(h, (405.55, -3.9), (.25, .97), 1.4, pu, 60)
    e2 = out(LS, .36); P = lambda x, z: tuple(np.array(e2.interpolate(e2.project(Point(x, z))).coords[0])); barrier(h, P(422.7, 13.8), P(417.2, 11.4), (.45, 5.5)); barrier(h, P(415.5, 10.7), P(410.6, 8.5), (.8, 4.4))
    # 말뚝
    dk = "#3a3a3d"; [h.bollard(x, z, dk, .92, .075, "#8a7a4c") for x, z in ((403.55, 3.75), (404.15, 1.75), (404.6, 6.05), (406.75, 6.85), (408.6, 7.65), (410.35, 8.4))]; [h.bollard(x, z, "#4a5158", .9, .08, "#d7dadb") for x, z in ((405.85, -6.7), (405.5, -8.9), (405.1, -11.0), (404.65, -13.2), (410.55, -9.3), (410.15, -10.6), (409.75, -12.5), (410.0, -14.6))]; [h.bollard(x, z, "#54565a", .85, .075, "#c9a640") for x, z in ((428.0, 6.15), (429.75, 6.7), (432.4, 7.25))]
    def cone(x, z, H=.72): g = h.gy(x, z); cone_(D, x, z, g, .2, .2, .04, PL("#b8261f"), n=8); cone_(D, x, z, g + .04, .13, .03, H, PL("#d23a2c"), n=9); cone_(D, x, z, g + .32, .095, .075, .1, PL("#ece9e2"), n=9); W.fences.append([round(x, 2), round(z, 2), .16, round(g - .3, 2), round(g + .7, 2)])
    cone(428.5, 6.25); x, z = P(409.4, 8.0); g = h.gy(x, z); cone_(D, x, z, g, .06, .06, .85, PL("#d8432f"), n=8); [cone_(D, x, z, g + y, .064, .064, .08, PL("#ece9e2"), n=8) for y in (.45, .65)]; cone_(D, x, z, g, .14, .1, .05, PL("#c23a2a"), n=8); W.fences.append([round(x, 2), round(z, 2), .12, round(g - .3, 2), round(g + .9, 2)])
    x, z = 412.85, -3.0; g = h.gy(x, z); [cone_(G, x, z, g - .04 + y0, r0, r1, dy, PL("#85888b"), n=14) for y0, r0, r1, dy in ((0, .29, .285, .1), (.1, .285, .24, .1), (.2, .24, .15, .08), (.28, .15, .0, .04))]; W.fences.append([x, z, .3, round(g - .3, 2), round(g + .4, 2)])      # 둥근 돌
    for x, z in ((420.6, 21.8), (411.1, 16.75), (401.7, 11.75)): mast(h, x, z, (-.42, .9) if x > 405 else (.2, .98))
    # 어귀 기둥 넷: 감시 카메라와 전광판, 통신함, 푸른 이름판 등, 갈색 안내판
    st = PL("#9aa0a3"); x, z = 399.6, 5.15; g = h.gy(x, z); cone_(D, x, z, g - .1, .085, .06, 5.95, st, n=9); a = np.array([.12, .99]); e = np.array([x, z]) + a * 2.7; D.beam(V(x, g + 5.0, z), V(e[0], g + 5.2, e[1]), .06, .06, st); W.fences.append([x, z, .16, round(g - .4, 2), round(g + 3, 2)])
    fr = Fr(np.array([x, z]) + a * 1.25, a, np.array([a[1], -a[0]])); fr.box(D, -.5, .5, g + 4.68, g + 4.92, -.06, .06, PL("#3a3d35"), skip=""); fr.box(D, -.46, .46, g + 4.71, g + 4.89, .06, .066, PL("#8d9a3c")); fr.box(D, -.46, .46, g + 4.71, g + 4.89, -.066, -.06, PL("#8d9a3c"), skip=""); cone_(D, e[0], e[1], g + 4.85, .1, .12, .22, PL("#e4e6e6"), n=9); cone_(D, e[0], e[1], g + 4.72, .02, .1, .14, PL("#2b2d30"), n=9)
    for n_ in ((.93, -.37), (-.93, .37)):                                      # 금연 둥근 표지
        n_ = np.array(n_); f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); R_ = .3
        for r, c_, d in ((R_, "#d23a35", .09), (R_ * .78, "#f2f1ec", .096)):
            for k in range(14): a0, a1 = 6.2832 * k / 14, 6.2832 * (k + 1) / 14; D.quad(f.p(0, g + 3.72, d), f.p(r * math.cos(a0), g + 3.72 + r * math.sin(a0), d), f.p(r * math.cos(a1), g + 3.72 + r * math.sin(a1), d), f.p(0, g + 3.72, d), PL(c_))
        f.box(D, -.15, .1, g + 3.69, g + 3.74, .097, .103, PL("#3a3a3c")); D.beam(f.p(-.2, g + 3.92, .104), f.p(.2, g + 3.52, .104), .045, .01, PL("#d23a35")); f.box(D, -.24, .24, g + 3.28, g + 3.4, .08, .09, PL("#f0efe9"))
    f = Fr((x, z), np.array([-.37, -.93])); f.box(D, -.17, .17, g + 2.65, g + 3.12, .06, .22, PL("#e0b33a"), skip="")
    x, z = 398.15, 3.85; g = h.gy(x, z); cone_(D, x, z, g - .1, .11, .08, 6.4, PL("#5a5d60"), n=9); f = Fr((x, z), np.array([-.5, -.87])); W.fences.append([x, z, .2, round(g - .4, 2), round(g + 3, 2)])
    for y, w_, hh, c_ in ((3.6, .42, .5, "#dcdedb"), (3.05, .3, .32, "#c9ccca"), (2.55, .34, .24, "#e4e4df"), (1.4, .4, .55, "#b9bdbb"), (4.6, .22, .3, "#c9ccca")): f.box(D, -w_ / 2, w_ / 2, g + y, g + y + hh, .08, .3, PL(c_), skip="")
    for s in (-1, 1): f.box(D, *sorted((s * .1, s * .62)), g + 5.2, g + 5.24, -.02, .02, st, skip=""); f.box(D, *sorted((s * .5, s * .78)), g + 5.05, g + 5.2, -.08, .1, PL("#d7dadb"), skip="")
    x, z = 397.35, 3.35; g = h.gy(x, z); c = PL("#7d8f8c"); cone_(D, x, z, g - .1, .19, .13, .55, c, n=10); cone_(D, x, z, g + .45, .15, .15, .08, c, n=10); cone_(D, x, z, g + .53, .1, .055, 4.2, c, n=10); D.beam(V(x, g + 4.7, z), V(x + .75, g + 4.95, z - .35), .05, .05, c); D.beam(V(x + .55, g + 4.9, z - .26), V(x + 1.15, g + 5.0, z - .54), .16, .08, PL("#dfe3e4")); W.lamps.append([round(x + .9, 2), round(g + 4.85, 2), round(z - .42, 2)]); W.fences.append([x, z, .22, round(g - .4, 2), round(g + 3, 2)])
    f = Fr((x, z), np.array([.93, -.37]) * -1.0); [f.box(D, .08, .72, g + 3.72, g + 3.92, *zz, PL("#2563b0"), skip="") for zz in ((-.012, .012),)]; f.box(D, .14, .5, g + 3.79, g + 3.85, .012, .016, PL("#e9eef2"))
    x, z = 396.45, 2.75; g = h.gy(x, z); n_ = np.array([.5, -.87]); f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); cone_(D, x, z, g - .1, .07, .07, 2.6, PL("#4a3b33"), n=8); f.box(G, -.38, .38, g + 2.4, g + 3.6, -.05, .05, PL("#4b3a32"), skip=""); f.box(D, -.32, .32, g + 2.72, g + 3.5, .05, .055, PL("#6b574a")); [f.box(D, a_, a_ + .26, g + 2.46, g + 2.66, .05, .056, PL("#dcd8cd")) for a_ in (-.32, .06)]; W.fences.append([x, z, .14, round(g - .4, 2), round(g + 3, 2)])
    x, z = 397.0, 2.95; x, z = 396.95, 3.0; f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); g = h.gy(x, z); [f.box(D, u - .025, u + .025, g - .1, g + 1.55, -.025, .025, PL("#e6e6e2"), skip="") for u in (-.46, .46)]; f.box(D, -.46, .46, g + .62, g + 1.52, -.02, .02, PL("#dfe2e1"), skip=""); f.box(D, -.4, .4, g + .7, g + 1.44, .02, .026, PL("#c4cfc6")); f.box(D, -.34, .1, g + .78, g + 1.3, .026, .03, PL("#9fb39c")); fence_(h, f.uv(-.46, 0), f.uv(.46, 0), g - .3, g + 1.55)
    # 일방통행 표지(돌담 위)
    x, z = 403.45, -5.75; g = h.gy(x, z); cone_(D, x, z, g - .1, .04, .04, 3.0, PL("#b9bdbd"), n=8); n_ = np.array([.97, .24]); f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); y = g + 2.3; f.box(D, -.34, .34, y, y + .72, .03, .055, PL("#eceeee"), skip=""); f.box(D, -.31, .31, y + .22, y + .69, .055, .06, PL("#1f56b0")); f.box(D, -.22, .08, y + .425, y + .485, .06, .064, PL("#f4f5f4")); D.quad(f.p(.06, y + .34, .0645), f.p(.23, y + .455, .0645), f.p(.06, y + .57, .0645), f.p(.06, y + .57, .0645), PL("#f4f5f4")); W.sign(f, 0, y + .115, .062, .9, .26, "일방통행", ("#eceeee", "#26272a"), bare=True); f.box(D, -.13, .13, y - .16, y - .02, .03, .05, PL("#b98a55")); W.fences.append([x, z, .1, round(g - .3, 2), round(g + 2, 2)])
    parkboard(h)
    # 전화 부스
    x, z = 411.25, -14.35; g = h.gy(x, z); f = Fr((x, z), np.array([.98, .2])); cy = PL("#55b7c9"); s = .45
    for a_ in (-s, s):
        for b_ in (-s, s): f.box(D, a_ - .04, a_ + .04, g, g + 2.2, b_ - .04, b_ + .04, cy, skip="d")
    f.box(G, -s - .05, s + .05, g + 2.12, g + 2.32, -s - .05, s + .05, cy, skip=""); f.box(G, -s, s, g, g + .06, -s, s, PL("#8d9496"), skip="d")
    for n__, m_ in ((np.array([.98, .2]), 1), (np.array([-.98, -.2]), 0), (np.array([-.2, .98]), 0), (np.array([.2, -.98]), 1)):
        e = Fr((x + n__[0] * s, z + n__[1] * s), np.array([n__[1], -n__[0]]), n__); [e.box(D, *q_, -.02, .025, cy, skip="") for q_ in ((-s, s, g + .06, g + .2), (-s, s, g + 1.05, g + 1.13), (-s, s, g + 1.98, g + 2.12), (-.03, .03, g + .2, g + 2.0))]; m_ and e.box(D, -s, s, g + .2, g + 2.0, -.02, .0, PL("#a9ccd1"), skip="")
    f.box(D, -.16, .16, g + 1.05, g + 1.6, -.36, -.16, PL("#4a5a62"), skip=""); h.W.fences += [[*(round(float(v), 2) for v in (*f.uv(a_, b_), *f.uv(c_, d_))), round(g - .3, 2), round(g + 2.3, 2)] for a_, b_, c_, d_ in ((-s, -s, s, -s), (-s, -s, -s, s), (s, -s, s, s), (-s, s, s, s))]
    # 울타리: 자유공원로 북쪽(흰 기둥 밤색 널), 자유공원서로 동쪽(검은 쇠울타리와 돌기둥)
    n6 = [p for p in J6.off(J6.RW + J6.WN + .02) if p[0] > 435.1][:1]; h.pfence([(429.3, 3.72), (431.9, 5.2), (433.9, 5.85), *n6]); fi = [(414.62, -9.75), (414.0, -11.5), (413.35, -13.2), (412.75, -15.2), (412.3, -18.4)]; fence_iron(h, fi, 1.15, .15)
    LF = LineString(fi)
    for v in np.arange(.0, LF.length, 3.5): p = LF.interpolate(v); g = h.gy(p.x, p.y); G.cbox((p.x, g + .6, p.y), (.26, 1.4, .26), M("#8d8a82", "stone"))
    o = LineString([(432.6, 12.55), (434.95, 13.65)]); h.chain(list(o.coords))
    x, z = 432.75, 15.0; g = h.gy(x, z); c = PL("#6f7f7b"); cone_(D, x, z, g - .1, .2, .13, .8, c, n=10); cone_(D, x, z, g + .7, .15, .15, .08, c, n=10); cone_(D, x, z, g + .78, .1, .055, 4.4, c, n=10); cone_(D, x, z, g + 1.5, .105, .105, .3, PL("#2d5a9c"), n=10); D.beam(V(x, g + 5.0, z), V(x - .5, g + 5.35, z - 1.0), .05, .05, c); D.beam(V(x - .35, g + 5.28, z - .75), V(x - .66, g + 5.4, z - 1.35), .16, .08, PL("#dfe3e4")); W.lamps.append([round(x - .5, 2), round(g + 5.2, 2), round(z - 1.1, 2)]); W.fences.append([x, z, .22, round(g - .4, 2), round(g + 3, 2)])
    n_ = np.array([-.3, -.95]); f = Fr((x, z), np.array([n_[1], -n_[0]]), n_); f.box(D, .1, .5, g + 1.9, g + 2.2, .02, .06, PL("#e6e4dc"), skip="")

def heonsu(h, A, B, C, N):
    """대한민국 임시정부 수립 기념 헌수비(사진): 거친 화강석 두 켜 낮은 담 위의 검은 빗돌과 흰 받침, 뒤에 둥근 반송, 오른쪽에 돌계단 네 단과 스텐 손잡이. 비문은 제목만"""
    from paeru_jayu1 import hedge
    G, D, W = h.W.G, h.W.D, h.W; st = M("#a8a297", "ashlar"); h.wall([tuple(A), tuple(B)], 50.76, st, th=.34, side=tw(LineString([A, B]), A + N * 3), y0=49.7, capc="#b9b5aa", capw=.05, caph=.08, step=1.0)
    t = (B - A) / np.hypot(*(B - A)); c = A + t * 2.35 + N * .62; f = Fr(c, t if cr2(t, -N) > 0 else -t, -N); g = 50.78; f.box(G, -.75, .75, g - .2, g + .36, -.28, .28, M("#c9c6bd", "stone"), skip="d"); f.box(G, -.55, .55, g + .36, g + 1.24, -.09, .09, M("#24272a", "stone"), skip="d")
    W.sign(f, 0, g + 1.08, .1, .92, .1, "대한민국 임시정부 수립 기념 헌수비", ("#24272a", "#d9dcdb"), bare=True); [f.box(D, -.46, .46 - .05 * (k % 3), g + .97 - .065 * k, g + .982 - .065 * k, .09, .095, PL("#9aa0a1"), skip="b") for k in range(8)]; W.fences.append([*(round(float(v), 2) for v in (*f.uv(-.75, 0), *f.uv(.75, 0))), round(g - .5, 2), round(g + 1.3, 2)])
    p = A + t * .9 + N * 1.5; y = h.gy(*p); cone_(G, p[0], p[1], y - .1, .16, .11, 1.0, M("#6e5a48", "wood"), n=8); [bush_mark(D, p[0] + r * math.cos(a), y + e, p[1] + r * math.sin(a), s, "juniper", .8) for r, a, e, s in ((0, 0, 1.75, 1.15), (.85, .3, 1.3, .85), (.85, 1.6, 1.35, .85), (.8, 2.9, 1.3, .85), (.85, 4.2, 1.35, .85), (.8, 5.3, 1.3, .8), (.3, 1.0, 2.15, .8))]
    m = (B + C) / 2; h.flight(m, m + N * 1.4, float(np.hypot(*(C - B))), 50.2, 50.8, 4, col="#b3ada1", mat="stone"); s = t * .12; P_ = [B + s + N * v for v in (.05, .85, 1.5)]; Y = (50.2, 50.55, 50.8); c_ = PL("#c3c9cb"); [D.beam(V(q[0], y0 - .05, q[1]), V(q[0], y0 + .85, q[1]), .045, .045, c_) for q, y0 in ((P_[0], Y[0]), (P_[2], Y[2]))]; D.beam(V(P_[0][0], Y[0] + .85, P_[0][1]), V(P_[2][0], Y[2] + .85, P_[2][1]), .05, .05, c_)
    hedge(h, [tuple(C + t * .35 + N * 1.7), tuple(C + t * 1.6 + N * 2.6)], .7, .7, .42, "shrub"); hedge(h, [tuple(A + N * 2.3 + t * .2), tuple(A + N * 1.2 - t * .6)], .7, .7, .42, "shrub")
def parkboard(h):
    """자유공원 관광안내도: 밤색 나무 기둥 둘, 머리 가로살에 초록 글자, 그림 지도와 사진 칸"""
    W, G, D = h.W, h.W.G, h.W.D; a, b = np.array([397.7, -6.5]), np.array([401.0, -8.75]); L = float(np.hypot(*(b - a))); t = (b - a) / L; fr = Fr(a, t); g = max(h.gy(*a), h.gy(*b)); w = M("#5f3a2b", "hwood"); lo = min(h.gy(*a), h.gy(*b)) - .4
    for u in (-.16, L + .16): [fr.box(G, u + e - .11, u + e + .11, lo, g + 3.55, -.12, .12, w, skip="d") for e in (-.1, .13)]; D.cbox(tuple(fr.p(u, g + 3.75, 0)), (.1, .5, .1), PL("#8d8a80"))
    fr.box(G, 0, L, g + 1.3, g + 3.2, -.09, .05, PL("#3b4148"), skip=""); fr.box(D, -.15, L + .15, g + 2.98, g + 3.3, .04, .16, PL("#3c2f2b"), skip=""); W.sign(fr, L / 2, g + 3.14, .175, L * 1.15, .32, "인천광역시 중구 관광안내도", ("#3c2f2b", "#f0ede4"), bare=True)
    fr.box(D, .12, L - .12, g + 1.42, g + 2.92, .05, .06, PL("#7f97a8")); x1 = L * .47; fr.box(D, .24, x1, g + 1.72, g + 2.8, .06, .066, PL("#d5dfe0"))
    q = np.random.default_rng(5); cols = ("#e8c9a0", "#bcd3a8", "#e3b2b0", "#c9c2dd", "#f0e2a8")
    for i in range(6):
        for j in range(4): u, v = .32 + (x1 - .46) * i / 6, g + 1.8 + .235 * j; q.uniform() < .8 and fr.box(D, u, u + .2, v, v + .17, .066, .07, PL(cols[int(q.integers(5))]))
    for i in range(2):
        for j in range(2): u, v = x1 + .14 + i * .86, g + 1.74 + j * .56; fr.box(D, u, u + .76, v, v + .46, .06, .067, PL(("#9fb7a0", "#c8b79c", "#a7b6c6", "#b8a49a")[i + 2 * j])); fr.box(D, u + .06, u + .7, v + .05, v + .22, .067, .071, PL(("#6f8a6b", "#9a7f63", "#7b8ea3", "#8d766c")[i + 2 * j]))
    for i in range(8): fr.box(D, .3 + i * .42, .3 + i * .42 + .2, g + 1.48, g + 1.64, .06, .067, PL("#e9ecec"))
    for k in range(4): fr.box(D, -.3, L + .3, g + 3.58 + k * .11, g + 3.62 + k * .11, -.03, .02, PL("#a9a698"), skip="")
    W.sign(fr, L / 2 + .15, g + 3.8, .1, L * 1.1, .74, "자유공원", ("#ffffff", "#3f8a5c"), bare=True); [fr.box(D, L * .1 + e, L * .1 + e + .16, g + 3.62 + f_, g + 3.86 + f_, .02, .05, PL("#3f8a5c")) for e, f_ in ((.0, .06), (.12, .0))]
    fence_(h, fr.uv(-.3, 0), fr.uv(L + .3, 0), lo, g + 3.2)
