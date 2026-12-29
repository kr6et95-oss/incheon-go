"""구역 J1: 자유공원 동쪽 — 광장에서 정원으로 오르는 계단, 장미정원, 맥아더 동상 앞 반원 마당, 둥근 새우리와 그 둘레길, 학도의용대 호국기념탑, 송학로 쪽 들머리 마당과 관리사무소. (2026-12-29)

자리는 위성사진(카카오, 1 m 가 6.5 화소) 위에 눈금을 겹쳐 재고, 들머리와 새우리로 오르는 돌계단은 거리사진(2025년 7월) 여섯 곳(1199017854·861·864·867·870·873)을 함께 보았어요.
공원 안쪽은 거리사진이 없어 여행 안내 사진과 위성사진을 보고 지었어요. 어림한 것: 안쪽 땅의 높낮이, 새우리 안의 집과 횃대, 나무 아래로 가려진 길의 폭, 관리사무소 뒤편."""
from cnkit import *
from paeru_china6 import wtext
from paeru_china9 import LR, wallp, pane
from paeru_china5 import rock_
from jayu_zones import LOTW, RIM, Z2, Z6, NL6, BL6
A1, B1 = np.array([.9166, .3998]), np.array([.3998, -.9166]); O1 = np.array([429.6, 56.9])       # 정원 틀: a = 동상 쪽, b = 북동쪽
P = lambda a, b: tuple(O1 + A1 * a + B1 * b)
AP = lambda q: Polygon([P(*v) for v in q])
C0, F0, S0 = np.array([485.0, 81.1]), np.array([-.9385, -.3453]), np.array([-.3453, .9385])      # 동상 틀: f = 바라보는 쪽(정원), s = 보는 사람의 오른쪽(남)
Q = lambda f, s: tuple(C0 + F0 * f + S0 * s)
PC, AV = (478.9, 80.45), (507.9, 90.8)                                                            # 반원 마당과 새우리의 가운데
KB = [(571.9, 55.1), (570.7, 61.0), (569.3, 67.4), (562.9, 73.9), (557.8, 79.5), (550.4, 87.0), (543.4, 94.3), (540.2, 101.6), (538.5, 103.9)]      # 찻길 서쪽 턱
ZONE = [P(-9.9, -14.3), P(-8.95, 14.6), P(-1.3, 14.6), P(-1.3, 25.3), (440.6, 32.7), (461.2, 41.8), (482.6, 50.9), (491.8, 54.0), (503.4, 56.2), (530.5, 57.0), (530.5, 47.6), (545.4, 46.0), (560.4, 39.6), (575.4, 39.6), (575.4, 49.4), (583.2, 49.8), (583.2, 61.45), (574.0, 61.6), (570.4, 68.2), (563.8, 74.8), (558.7, 80.2), (551.2, 87.7), (544.3, 94.9), *LOTW, *RIM, (473.2, 99.25), (469.9, 98.7), (469.3, 98.5), (466.6, 97.35), (463.9, 98.4), (438.7, 86.8), (425.5, 80.3), (422.8, 77.4), (423.2, 75.6), P(-1.3, -14.3)]
GONE = [([(560.6, 35.6), (571.6, 35.6), (571.6, 47.6), (560.6, 47.6)], [(562, 36, 44.6), (570, 36, 44.7), (562, 40, 45.1), (570, 40, 45.3), (566, 46, 46.2)]), ([(544.4, 35.5), (553.4, 35.5), (553.4, 47.4), (544.4, 47.4)], [(545, 36, 45.7), (553, 36, 45.4), (545, 47, 46.8), (553, 47, 46.8)]), ([P(-10.35, -.95), P(-9.2, -.95), P(-9.2, 5.6), P(-10.35, 5.6)], [(*P(-10, 0), 49.8), (*P(-9, 0), 49.8), (*P(-10, 5), 49.8), (*P(-9, 5), 49.8)])]          # 자리가 2 m 어긋나 있던 옛 관리사무소, 위성과 거리사진에 없는 옛 네모집
YP, YA, YC = 54.6, 50.2, 45.36                                                                    # 동상 마당 · 새우리 마당 · 기념탑 돌마당 높이
def ring_(c, r, a0, a1, n=24): return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(math.radians(a0), math.radians(a1), n)]
AW = ring_(AV, 11.2, -80, 172, 40)                                                                # 새우리 둘레길 바깥 줄(북 → 동 → 남 → 서)
ARC = curve([(481.6, 66.2), (487.0, 69.2), (494.3, 66.7), (500.0, 64.6), (506.0, 63.6), (511.0, 64.6), (513.4, 69.0), (513.2, 75.5)], 2)
NP = curve([(516.0, 83.0), (516.0, 74.0), (516.2, 66.0), (518.6, 60.5), (523.0, 56.0)], 2)
L2_ = np.array([535.5, 97.3]); STA, STB = np.array([520.9, 87.1]), np.array([530.6, 94.6])                                        # 새우리 마당 동쪽 계단의 위와 아래
def slope_(L, y): return [(x, z, float(v)) for (x, z), v in zip(L, y)]
def lerp(L, ys):
    L_ = LineString(L); return [(*L_.interpolate(L_.length * k / 12).coords[0], float(np.interp(k / 12, np.linspace(0, 1, len(ys)), ys))) for k in range(13)]
FREE = Polygon([(499.6, 110.6), (516.0, 113.4), (529.0, 105.8), (537.6, 102.9), (539.6, 104.4), (537.0, 108.4), (529.6, 114.2), (516.0, 116.6), (499.6, 113.4)])      # J2 가 맞춰 올 줄: 여기서는 옛 땅 높이를 따르지 않아요
NL = LineString([P(-1.3, 25.3), (440.6, 32.7), (461.2, 41.8), (482.6, 50.9), (491.8, 54.0), (503.4, 56.2), (530.5, 57.0)]); SL = LineString([(463.9, 98.4), (438.7, 86.8), (425.5, 80.3)]); _f = os.path.join(HERE, "join_paeru_jayu1.json")      # 산책로와 맞닿은 북쪽 가장자리: 산책로 높이로 내려가는 비탈
NB = [(x, z, min(y)) for x, z, y in (json.load(open(_f)) if os.path.exists(_f) else []) if min(FREE.distance(Point(x, z)), Polygon(Z6).distance(Point(x, z))) > .8][::2] + [(x, z + d, float(np.interp(x, *BL6)) + e) for x, z in [LineString(NL6).interpolate(u).coords[0] for u in np.arange(0, LineString(NL6).length + .1, 5.0)] for d, e in ((.3, .02), (2.4, .22))]      # 벚꽃길(J6) 가장자리
CTL = NB + [(x, z, y) for x, z, y in old("paeru_jayu1", lambda x, z: x < 478 and (x - 429.6) * .9166 + (z - 56.9) * .3998 > .5 and NL.distance(Point(x, z)) > 5.5 and SL.distance(Point(x, z)) > 3)] + [(*P(a, 16.2), 52.72) for a in (3, 9, 15, 21)] + [(*P(a, b), 49.74) for a in (-9.5, -8.8) for b in (-14, -9, -4, 1, 6, 11, 14)] + [(*P(-.6, b), 52.66) for b in (-13, -9, -5, -1, 1, 3, 6, 10, 14)] + [
    (*Q(f, s), YP) for f in (-3, 3, 9, 15) for s in (-9, -3, 4, 10, 15)] + [(478, 97, 54.3), (474, 95, 54.4), (490, 72, YP), (493.4, 66, YP), (482, 59, 54.3), (494, 82, YP), (488, 96, 54.5)] + [
    (AV[0] + r * math.cos(t), AV[1] + r * math.sin(t), YA) for r in (0, 6, 11.4) for t in np.arange(0, 6.28, .7) if r < 11 or math.cos(t) > -.55] + [(512, 78, YA), (513.6, 80, YA), (520, 86, YA)] + [
    (497.4, 91, 51.4), (497.8, 84, 51.6), (498.6, 98, 51.0), (495, 88, 53.6), (495, 98, 53.0), (499, 76, 53.6), (505, 73, 52.3), (509, 70, 51.2)] + lerp(ARC, [YP, YP, 53.6, 52.5, 51.5, 50.9, 50.5, YA]) + lerp(NP, [YA, 49.8, 49.3, 49.0, 48.7]) + [
    (505, 60.5, 50.2), (512, 60.6, 49.7), (500, 61, 50.7)] + [
    (AV[0] + r * math.cos(t), AV[1] + r * math.sin(t), y) for r, y in ((13.6, 48.7), (17.5, 46.6)) for t in (.05, .5, 1.0, 1.5, 2.0)] + [(525.2, 90.4, 48.2), (530.6, 94.6, 46.0), (535.8, 97.2, 44.0), (531, 99, 44.6), (525, 100, 45.0), (529, 88, 46.6), (535, 91, 44.7), (524, 80, 47.9), (524, 70, 48.9), (530, 80, 46.7), (536, 84, 45.0), (532, 70, 47.6), (538, 76, 45.7), (545, 80, 45.0), (524, 62, 49.0), (533, 62, 48.2), (540, 64, 47.2)] + [
    (x, z, YC) for x, z in ((542.8, 66), (547, 67), (551.8, 69.5), (547, 73), (552, 74), (556, 73.6))] + [(x, z, 46.97) for x, z in ((559, 53), (559, 58), (564, 53), (569, 53), (566, 47), (562, 46))] + [(531, 49, 48.2), (531, 54, 48.2), (536, 48.5, 47.8), (536, 53, 47.8), (541, 47.5, 47.3), (541, 54, 47.5), (546, 47, 47.2), (547, 52, 47.2), (547, 56.5, 47.2), (553, 45, 47.1), (553, 52, 47.1), (553, 57, 47.05), (560.4, 40, 47.0), (571, 40, 46.95)] + [
    (564.5, 58, 46.92), (567, 60, 46.85), (565.6, 64, 46.35), (562, 45, 46.9), (572, 45, 46.7), (578, 53, 47.1), (557, 63, 46.7), (560, 65, 46.5), (552, 62, 46.8)] + [
    (x + dx, z + dz, y) for x, z, y in ((571.9, 55.1, 47.02), (570.7, 61.0, 46.9), (569.3, 67.4, 45.6), (562.9, 73.9, 44.62), (557.8, 79.5, 44.0), (550.4, 87.0, 43.25), (543.4, 94.3, 42.45), (540.2, 101.6, 41.5), (538.5, 103.9, 41.3)) for dx, dz in ((0, 0), (-2.1, -2.1), (.7, .6))] + [(561.0, 74.3, 44.56), (558.9, 75.3, 44.42), (556.4, 76.6, 44.12), (555.0, 77.4, 43.95), (550.6, 81.6, 43.55), (547.2, 84.4, 43.3), (543.6, 88.0, 42.95), (540.4, 91.6, 42.6), (540.4, 94.8, 42.5)] + [(578, 57.5, 47.1), (577, 60, 47.15), (583, 56, 46.97)] + [
    (535.2, 105.9, 42.85), (531.5, 107.2, 43.0), (527.9, 108.6, 43.0), (522.4, 111.9, 43.1), (517.0, 116.3, 43.3), (509.0, 114.1, 45.0), (501.0, 112.0, 46.2), (512.0, 107.0, 46.4), (505.0, 105.0, 47.6)]      # 주차장 들머리 축대 위(J2 와 맞닿은 줄)

def build():
    h = Hand("j1", ZONE, CTL, seed=1888, join="paeru_jayu1", smooth=.1, free=[FREE, Z6]); W = h.W
    dk = Polygon([Q(5.9, -4.6), Q(5.9, 8.1), Q(6.6, 8.3), Q(6.6, 12.8), Q(-2.4, 12.9), Q(-2.9, -4.8)])
    disc = lambda r: Point(*PC).buffer(r, quad_segs=24); half = Polygon([Q(5.7, -40), Q(5.7, 40), Q(40, 40), Q(40, -40)])
    court = Polygon([(541.6, 64.4), (544.4, 63.6), (551.9, 68.2), (557.6, 72.6), (556.0, 75.4), (547.4, 75.3), (543.0, 70.2)]); av = Polygon([(AV[0] + 8.9 * math.cos(t), AV[1] + 8.9 * math.sin(t)) for t in np.arange(16) * math.pi / 8 + .19])
    apl = Polygon(AW + [(AV[0] - 8.6, AV[1] + 1.2), AV]).buffer(0).union(Polygon([(507.4, 80.4), (507.9, 79.0), (511.4, 75.4), (514.4, 74.6), (514.8, 78.0), (514.3, 80.4), (516.6, 82.6), (521.4, 86.4), (520.6, 88.6), (517.6, 92.6), AV]))
    h.crossing(530.4, 53.4, 5.6); h.level(apl.union(av).buffer(.05), YA); h.level(court, YC)
    # 동상 마당: 반원 돌바닥(고리 셋과 가는 붉은 띠)
    h.add("sett", dk, col="#c6c1b6", mat="slab")
    for r0, r1, c in ((0, 2.35, "#c2bcb0"), (2.35, 2.6, "#8d7466"), (2.6, 5.25, "#c1b39e"), (5.25, 5.5, "#8d7466"), (5.5, 8.0, "#bdb4a5"), (8.0, 8.25, "#8d7466"), (8.25, 9.7, "#c0b9ab"), (9.7, 10.0, "#d8cdb6")): h.add("sett", disc(r1).difference(disc(r0)).intersection(half), col=c, mat="slab")
    # 정원 길
    mid = AP([(-.7, 3.2), (1.6, 3.1), (4.9, 1.95), (26, 1.85), (35, 1.6), (42, 1.25), (45.4, 1.6), (50, -.6), (50, -4), (45.3, -4.8), (42, -3.25), (34, -3.05), (26, -2.7), (18.6, -2.1), (5, -1.5), (1.6, -1.6), (-.7, -1.5)])
    ps, tan = "#bfb9ab", "#bfb198"; h.add("wblock", mid, col=ps, mat="slab", lift=.02)
    sw = LineString([P(-3.4, .85), P(-9.4, .85)])
    for q, c in (([(19.1, 1.5), (21.9, 1.5), (21.9, 17), (19.1, 17)], ps), ([(18.6, -1.8), (21.2, -1.8), (21.6, -17), (18.6, -17)], ps), ([(10.5, 1.6), (11.6, 1.6), (11.6, 12), (10.5, 12)], ps), ([(8.7, -1.5), (11.3, -1.5), (11.5, -12), (8.8, -12)], ps), ([(24.5, 1.5), (26.4, 1.5), (26.2, 12.6), (24.4, 12.6)], tan), ([(23.95, -2.3), (25.75, -2.3), (25.9, -11.2), (24.0, -11.2)], tan),
                 ([(32.7, 1.4), (35.0, 1.4), (34.7, 13.9), (32.9, 13.9)], tan), ([(32.5, -2.8), (34.4, -2.8), (34.2, -13.2), (32.4, -13.2)], tan), ([(42.4, 1.0), (44.5, 1.0), (44.4, 6.2), (42.4, 6.2)], tan), ([(41.9, -3.0), (43.9, -3.0), (43.7, -14.6), (41.8, -14.6)], tan),
                 ([(.6, 11.5), (24.0, 11.4), (22.6, 16.6), (19.4, 18.7), (12, 16.4), (5.8, 15.7), (2.4, 14.6), (.6, 12.8)], ps), ([(.4, -11.4), (24.6, -11.6), (24.0, -16.2), (19.0, -17.6), (8, -17.2), (2.2, -16.6), (.3, -13.4)], ps)): h.add("wblock", AP(q), col=c, mat="slab", lift=.02)
    # 남쪽 길과 계단 위 마당, 동상을 도는 길, 북쪽 샛길
    for L, w, c in (([(454.2, 81.4), (455.0, 84.4), (457.6, 86.7), (462.1, 88.3), (468.5, 90.0), (472.8, 91.0), (476.2, 91.8)], 1.8, ps), ([P(33.8, 13.2), (469.6, 59.0), (475.6, 61.3), (481.4, 65.0)], 1.5, tan)): h.add("wblock", h.strip(curve(L, 2), w), col=c, mat="slab", lift=.02)
    isl = shapely.affinity.rotate(shapely.affinity.scale(Point(464.6, 92.4).buffer(1, quad_segs=8), 2.9, 1.8), 24); h.add("lawn", isl, col="#6d6f48", lift=.05)
    h.add("wblock", [(458.4, 90.7), (460.8, 88.4), (468.5, 90.6), (475.9, 91.9), Q(6.7, 12.9), (477.6, 95.3), (483.6, 96.9), (485.4, 95.9), (486.6, 97.2), (483.8, 98.5), (474.4, 96.7), (473.2, 99.3), (469.8, 98.75), (466.2, 97.0), (459.0, 93.8)], col=ps, mat="slab", lift=.02)
    loop = [(480.6, 71.0), (481.7, 70.4), (488.8, 68.7), (490.8, 69.2), (491.9, 70.6), (492.2, 72.4), (492.0, 73.8), (486.4, 94.0), (485.4, 95.9), (486.6, 97.2), (487.0, 96.8), (487.5, 95.8), (494.4, 74.3), (496.4, 67.6), (495.0, 64.6), (491.6, 62.6), (485.4, 60.6), (481.6, 60.4), (479.2, 66.0), (477.6, 70.2)]
    h.add("wblock", loop, col=ps, mat="slab", lift=.02); h.add("wblock", disc(10.0).buffer(.05).union(Polygon([(478.8, 70.4), (481.6, 66), (482, 72), Q(5.8, -4.6), (472, 72)])).intersection(half.union(Polygon([Q(9, -12), Q(3, -12), Q(3, -4.7), Q(9, -4.7)]))), col=ps, mat="slab", lift=.0)
    h.add("wblock", h.strip(ARC, 2.1), col="#c1b7a6", mat="slab", lift=.02)
    # 새우리 마당과 둘레길, 북쪽 길, 동쪽 비탈의 돌 깔린 둑
    h.add("soil", av, col="#8d8468", on=h.levels[0][0]); h.add("wblock", apl, col="#c3bba9", mat="slab", lift=.02, on=h.levels[0][0]); h.add("wblock", h.strip(NP, 2.0), col="#b9b6ae", mat="slab", lift=.02); bank = Polygon(ring_(AV, 11.35, -8, 78) + ring_(AV, 13.6, 78, -8)); h.add("stone", bank, col="#b5ad9c", mat="rubble", lift=.02, walk=False)
    # 들머리: 회백 돌 마당, 관리사무소 옆 마당, 벽돌 비탈길과 벽돌 보도, 기념탑 돌마당, 찻길
    ramp = Polygon([(563.4, 73.4), (561.6, 75.2), (552.9, 70.9), (553.9, 68.9)]); island = Polygon(curve([(540.6, 59.2), (546, 58.8), (554.6, 58.7), (559.9, 60.0), (562.8, 62.8), (563.7, 66.0), (562.4, 69.4), (560.6, 71.8), (557.0, 70.6), (552.6, 67.6), (546.2, 62.4), (541.6, 61.0)], 1)); steps = Polygon([(557.7, 73.3), (556.2, 75.5), (554.6, 74.6), (556.1, 72.4)])
    kb = Polygon([*KB[:7], (541.9, 97.9), (540.62, 95.35), (538.95, 93.6), (539.9, 91.8), (547.0, 84.2), (554.8, 76.2), (556.2, 75.4), (561.6, 75.2)])
    h.add("sett", court, col="#c5c2b8", mat="slab", on=h.levels[1][0]); h.add("red", ramp, col="#ad8a5c", mat="bpave", lift=.02); h.add("lawn", island, col="#5f6b3e", lift=.08)
    pit = lambda x, z, r=1.15: Polygon([(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]); [h.add("soil", pit(*q), col="#6d5f4a", lift=.1) for q in ((566.6, 59.2), (546.4, 57.4), (568.3, 64.6, .7))]
    h.add("stone", [(541.4, 47.6), (546.9, 45.2), (547.4, 46.4), (547.2, 50.7), (541.2, 50.7)], col="#bdb9ae", lift=.06)      # 자유공원로에서 올라온 계단 위 마당
    h.add("wblock", [(530.4, 50.6), (539, 50.6), (567.0, 50.2), (571.4, 52.0), KB[0], KB[1], KB[2], (563.4, 73.4), (560.4, 72.0), (561.4, 69.0), (556, 66), (541, 60.4), (539.9, 57.2), (530.4, 56.2)], col="#c5c6c2", mat="bpave", lift=.28); h.add("wblock", [(545.6, 46.0), (553.4, 44.0), (553.4, 50.8), (545.6, 50.8)], col="#cdc7b8", mat="stucco", lift=.28)
    h.add("walk", kb.union(Polygon([(556.2, 75.6), (561.6, 75.2), (563.4, 73.4), (556.1, 72.4)])), col="#9a5c4c", mat="bpave", lift=.28)
    h.add("stone", LineString(KB).buffer(.36, cap_style=2, single_sided=False).difference(h.used), col="#bfbeb9", mat="stone", lift=.14); h.add("walk", [(540.2, 101.6), (538.5, 103.9), (536.8, 102.9), (538.5, 100.6)], col="#b3afa5", mat="slab", lift=.28); road = Polygon([*KB, (538, 106), (546, 98), (556, 87), (566, 76), (574, 68), (584, 61), (584, 55.6), (576.7, 55.0), (572.4, 54.9)]); h.add("gutter", LineString(KB).buffer(.86, cap_style=2).intersection(road), col="#b1aca1"); h.add("road", road, col="#7f7f7d")
    # 나머지: 꽃밭·흙·잔디
    for q in ([(24.6 - 2.6, 2.3), (24.4, 2.6), (24.4, 12.4), (22.0, 11.2)], [(21.5, -3.1), (23.9, -2.8), (24.0, -11.2), (21.7, -11.3)], [(26.5, 1.9), (32.6, 1.7), (32.8, 12.6), (26.3, 12.6)], [(35.1, 1.6), (42.3, 1.3), (42.3, 9.4), (34.9, 12.4)], [(25.8, -2.75), (32.4, -3.0), (32.3, -12.6), (25.9, -12.4)], [(34.5, -3.1), (41.8, -3.3), (41.7, -13.0), (34.3, -13.0)], [(44.6, 1.9), (50.8, 7.4), (49.6, 10.4), (44.5, 7.6)], [(43.9, -4.2), (46.8, -10.4), (50.8, -13.0), (43.8, -13.6)]): h.add("soil", AP(q), col="#6b5b43", lift=.05)
    h.used = h.used.union(AP([(-8.85, -1.32), (-.62, -1.32), (-.62, 3.12), (-8.85, 3.12)])); h.used = unary_union([h.used, *[LineString(q).buffer(w, cap_style=2) for q, w in (([STA, STB], 1.2), ([STB, L2_], 1.28), ([(539.2, 101.6), (537.1, 98.5)], 1.14), ([(539.7, 94.1), (537.3, 96.6)], 1.19))]]); h.add("sett", AP([(-10, -1.6), (-8.8, -1.6), (-8.8, 3.4), (-10, 3.4)]), col="#c6c1b6", mat="slab", lift=.0)
    h.add("lawn", AP([(-10, -14.3), (-10, 14.6), (-.7, 14.6), (-.7, -14.3)]), col="#7d7c4e", lift=.04)
    h.add("lawn", h.Z.buffer(0), col="#6f6d49", lift=.0)
    h.kerbed("lawn", "wblock", w=.14, gutter=0, up=.07, col="#bdb8ac"); h.kerbed("soil", "wblock", w=.12, gutter=0, up=.06, col="#bdb8ac"); h.kerbed("lawn", "sett", w=.2, gutter=0, up=.08, col="#d3cab6"); h.kerbed("wblock", "stone", w=.32, gutter=0, up=.01, col="#c9c8c3"); h.kerbed("walk", "stone", w=.32, gutter=0, up=.01, col="#c9c8c3"); h.kerbed("wblock", "red", w=.22, gutter=0, up=.02, col="#c4c3bd"); h.kerbed("walk", "red", w=.2, gutter=0, up=.02, col="#c4c3bd")
    marks(h); h.bake(); stairs(h); garden(h); terrace(h); aviary(h); monument(h); office(h); entrance(h); woods(h)
    old_spots(h); auto(h, skip=[(519.0, 64.7), (505.4, 87.0), (565.7, 43.2)]); return h

def yaw_(d): return math.atan2(-d[1], d[0])
def fence_(h, a, b, y0, y1): h.W.fences.append([*(round(float(v), 2) for v in (*a, *b)), round(float(y0), 2), round(float(y1), 2)])
def marks(h):
    """바닥의 물길 쇠덮개, 돌 마당의 검은 점, 벽돌 비탈길의 붉은·노란 무늬"""
    for a in (21.95, 33.55, 43.45): h.paint(AP([(a - .1, -2.9), (a + .1, -2.9), (a + .1, 1.7), (a - .1, 1.7)]), "#666967", lift=.03, trim=False)
    rg = np.random.default_rng(7); pl = unary_union([q[1] for q in h.P if q[3] == "#c5c6c2"]).buffer(-.3)
    for x, z in h.scatter(pl, 2.0, 4, .2): t = rg.uniform(-.1, .1) + .75; u, v = np.array([math.cos(t), math.sin(t)]) * .2, np.array([-math.sin(t), math.cos(t)]) * .1; c = np.array([x, z]); h.paint(Polygon([c - u - v, c + u - v, c + u + v, c - u + v]), rg.choice(["#5b5d60", "#6b6d70", "#4b4d52"]), lift=.012, trim=False)
    a, b = np.array([562.5, 74.3]), np.array([553.4, 69.9]); t = (b - a) / np.hypot(*(b - a)); n = np.array([-t[1], t[0]]); L = float(np.hypot(*(b - a)))
    for k in range(int(L / .9)): [h.paint(Polygon([a + t * (.9 * k + p) + n * q for p, q in ((0, u0), (.86, u0), (.86, u1), (0, u1))]), c, lift=.01) for u0, u1, c in (((-1.1, -.45, "#a2584a"), (.45, 1.1, "#c39a4e")) if k % 4 < 2 else ((-1.1, -.45, "#b9b4a2"), (.45, 1.1, "#a2584a")))]
    wk = unary_union([q[1] for q in h.P if q[3] == "#9a5c4c"]).buffer(-.25); [h.paint(shapely.affinity.rotate(sbox(x - .22, z - .11, x + .22, z + .11), -44), rg.choice(["#8d908c", "#a9a596", "#b28b52"]), lift=.01, trim=False) for x, z in h.scatter(wk, .8, 9, .1)]
def stringer(h, a, b, w, ya, yb, col):
    """계단 양옆 콘크리트 옆판: 땅속까지 내려가 단 밑이 비어 보이지 않게"""
    from paeru_jayu2 import tw; a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; m = np.array([-t[1], t[0]])
    for s in (-1, 1):
        q = [tuple(a + m * s * (w / 2) - t * .1), tuple(b + m * s * (w / 2))]; h.wall(q, lambda v: ya + (yb - ya) * min(1, max(0, v - .1) / L) + .2, M("#bdb8ad", "stucco"), y0=lambda v: min(ya + (yb - ya) * min(1, max(0, v - .1) / L), h.hf(*(np.array(LineString(q).interpolate(v).coords[0]) + m * s * .3))) - .7, th=.16, side=tw(q, tuple(np.array(LineString(q).interpolate(L / 2).coords[0]) + m * s * 5)), step=.6)
def stairs(h):
    """정원으로 오르는 두 단 계단, 새우리로 오르는 돌계단, 기념탑 뒤 계단"""
    GR = "#c3bfb5"; y0, ym, y1 = 49.74, 51.2, 52.66; h.flight(P(-8.8, .9), P(-5.7, .9), 4.4, y0, ym, 9, col=GR); h.flight(P(-5.7, .9), P(-4.1, .9), 4.4, ym, ym, 1, col=GR); h.flight(P(-4.1, .9), P(-.7, .9), 4.4, ym, y1, 9, col=GR); yy = lambda q: float(np.interp(q, (0, 3.1, 4.7, 8.1), (y0, ym, ym, y1)))
    for b, sd in ((-1.32, 1), (3.12, -1)): L_ = LineString([P(-9.0, b), P(-.6, b)]); h.wall(list(L_.coords), lambda q, b=b, sd=sd: max(yy(q) + .16, h.gy(*P(-9.0 + q, b - sd * .5)) + .12), M("#bdb8ad", "stone"), y0=49.3, th=.24, side=sd)
    for b0, b1 in ((3.36, 14.5), (-14.2, -1.56)): L_ = LineString([P(-9.42 + (b0 + 14.3) * .0329, b0), P(-9.42 + (b1 + 14.3) * .0329, b1)]); h.wall(list(L_.coords), lambda q: 50.16, M("#bab5aa", "stone"), y0=49.2, th=.24, side=-1)
    for b in (-1.2, 3.0): h.rail([P(-8.8, b), P(-.7, b)], .95, "#a39a8e", 1.6, 3, .05, y=yy)
    def st(a, b, w, ya, yb, n, col="#aaa79f"): stringer(h, a, b, w, ya, yb, col); h.flight(a, b, w, ya, yb, n, col=col, mat="stucco"); a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.hypot(*(b - a)); m = np.array([-t[1], t[0]]); L = float(np.hypot(*(b - a))); [h.rail([tuple(a + m * s * (w / 2 - .06)), tuple(b + m * s * (w / 2 - .06))], .95, "#8d7a68", 1.5, 2, .05, y=lambda q: ya + (yb - ya) * q / L) for s in (-1, 1)]
    A, B = np.array(STA), np.array(STB); u = (A - B) / np.hypot(*(A - B)); at = lambda d: tuple(B + u * d); D = float(np.hypot(*(A - B))); st(at(0), at(5.4), 2.3, 46.0, 47.94, 12); st(at(5.4), at(6.8), 2.3, 47.94, 47.94, 1); st(at(6.8), at(D), 2.3, 47.94, YA + .02, 14)
    L2 = np.array([535.5, 97.3]); v = (B - L2) / np.hypot(*(B - L2)); C1 = B - v * 1.3; C2 = L2 + v * .9; h.flight(tuple(C1), tuple(B + v * .3), 2.5, 46.0, 46.0, 1, col="#b3afa5"); st(tuple(C2), tuple(C1), 2.3, 44.3, 46.0, 10)
    G = h.W.G; fr = Fr(L2, v, np.array([-v[1], v[0]])); h.flights.append(Polygon([fr.uv(*q) for q in ((-2.6, -1.9), (1.0, -1.9), (1.0, 1.9), (-2.6, 1.9))])); fr.box(G, -2.6, 1.0, 41.4, 44.3, -1.9, 1.9, M("#b5b1a7", "stucco"), skip="d")
    for q in ([(-2.6, .9), (-2.6, 1.85)], [(-.05, 1.85), (.95, 1.85)], [(-2.55, -1.45), (-2.55, -1.85), (.95, -1.85), (.95, -1.3)]): h.rail([fr.uv(*p) for p in q], .95, "#8d7a68", 1.4, 2, .05, y=lambda _: 44.3)
    # 두 계단 사이 세모 비탈: 담쟁이로 덮인 자리(거리사진)
    rg_ = np.random.default_rng(18); wd = Polygon([(540.45, 95.3), (541.75, 97.7), (540.45, 101.2), (538.45, 98.6)]).buffer(-.12); [bush_mark(h.W.D, x, max(h.gy(x, z), 0) + .05, z, rg_.uniform(.32, .5), "shrub", .62) for x, z in h.scatter(wd, .36, 19, .05)]
    st((539.2, 101.6), (537.1, 98.5), 2.2, h.gy(539.3, 101.9), 44.3, 15); st((539.7, 94.1), (537.3, 96.6), 2.3, h.gy(540.0, 93.8), 44.3, 8, "#b5b1a7")
    a, b = np.array([539.7, 94.1]), np.array([537.3, 96.6]); t = (b - a) / np.hypot(*(b - a)); n = np.array([-t[1], t[0]]); g = h.gy(540.0, 93.8); [h.wall([tuple(a - t * .25 + n * s * 1.3), tuple(b + n * s * 1.3)], lambda q: g + .35 + (44.3 - g) * min(1, max(0, q - .25) / 3.4), M("#c2beb4", "stone"), y0=42.0, th=.24, side=s) for s in (-1, 1)]
    m1, m2 = np.array([558.3, 75.0]), np.array([556.75, 74.05]); g = h.gy(*(m1 + (.3, .2))); h.flight(tuple(m1 + (.25, .14)), tuple(m2), 2.7, g, YC, 4, col="#bdbab1"); t_ = (m2 - m1) / np.hypot(*(m2 - m1)); n_ = np.array([-t_[1], t_[0]]); h.wall([tuple(m1 + (.3, .17) - n_ * -1.42), tuple(m2 + t_ * .3 + n_ * 1.42)], lambda q: YC + .12, M("#bdbab1", "stone"), y0=g - .5, th=.2, side=1)
    h.flight((543.2, 65.2), (540.9, 60.6), 2.0, YC, h.gy(540.6, 60.0), 12, col="#a9a59b"); g = h.gy(540.6, 60.0); [h.rail([(543.2 + s, 65.2), (540.9 + s, 60.6)], .9, "#8f8b84", 1.5, 2, .05, y=lambda q: YC + (g - YC) * q / 5.14) for s in (-.98, .98)]
def hedge(h, pts, w=.6, H=.6, step=.42, kind="juniper"): L = LineString(pts); [bush_mark(h.W.D, q[0], h.gy(*q) + H * .35, q[1], w * .62, kind, H / w) for q in (L.interpolate(v).coords[0] for v in np.arange(0, L.length + .1, step))]
def cone(h, x, z, H=2.8, r=.55, stake=True):
    """뾰족한 향나무와 받침목 셋"""
    D = h.W.D; g = h.gy(x, z); bush_mark(D, x, g + .15, z, r, "juniper", H / r); bush_mark(D, x, g + .1, z, r * 1.15, "juniper", H * .5 / r)
    stake and [D.beam(V(x + .75 * math.cos(a), g - .05, z + .75 * math.sin(a)), V(x, g + 1.3, z), .045, .045, PL("#a5865e")) for a in (.3, 2.4, 4.5)]
def bench(h, x, z, d):
    """등받이 걸상. d: 앞쪽"""
    D = h.W.D; n = np.array(d, float) / np.hypot(*d); f = Fr((x, z), np.array([-n[1], n[0]]), n); g = h.gy(x, z); w = M("#8a5a38", "hwood"); [f.box(D, -.85, .85, g + .42, g + .46, -.2 + .13 * k, -.1 + .13 * k, w, skip="") for k in range(4)]; [f.box(D, -.85, .85, g + .58 + .14 * k, g + .68 + .14 * k, -.3, -.26, w, skip="") for k in range(3)]; [f.box(D, u, u + .06, g, g + (.98 if v < 0 else .44), v, v + .06, PL("#26292b"), skip="") for u in (-.8, .74) for v in (-.3, .22)]; fence_(h, f.uv(-.85, 0), f.uv(.85, 0), g - .4, g + 1)
def pergola(h, a0, a1, b0, b1, n, H=2.45):
    """등나무 시렁: 기둥 넷과 도리 둘, 가로 살 n 개, 밑에 걸상"""
    G, D = h.W.G, h.W.D; f = Fr(P(a0, (b0 + b1) / 2), A1, B1); L, w = a1 - a0, abs(b1 - b0) / 2; g = max(h.gy(*f.uv(u, v)) for u in (0, L) for v in (-w, w)); c = M("#c9c4b8", "stone"); k = max(2, round(L / 2.6) + 1)
    for u in np.linspace(.2, L - .2, k): [(f.box(G, u - .1, u + .1, g - .9, g + H, v - .1, v + .1, c, skip=""), h.W.fences.append([*(round(float(q), 2) for q in f.uv(u, v)), .16, round(g - .5, 2), round(g + H, 2)])) for v in (-w + .15, w - .15)]
    [f.box(G, -.1, L + .1, g + H, g + H + .16, v - .08, v + .08, c, skip="") for v in (-w + .15, w - .15)]; [f.box(D, u - .06, u + .06, g + H + .16, g + H + .3, -w - .25, w + .25, c, skip="") for u in np.linspace(.1, L - .1, n)]; [bush_mark(D, *(lambda q: (q[0], g + H + .22, q[1]))(f.uv(u, v)), .42, "shrub", .5) for u, v in zip(np.linspace(.3, L - .3, int(L * 1.3)), [-.5, .4, .0, .6, -.3] * 9)]
def lampS(h, x, z, d, sail=True, H=5.2):
    """정원 등: 금빛 고리를 두른 잿빛 기둥, 물결처럼 뻗은 두 팔에 접시 등, 꼭대기에 초록 돛배"""
    D, G = h.W.D, h.W.G; g = h.gy(x, z); t = np.array(d, float) / np.hypot(*d); f = Fr((x, z), t); c, au = PL("#a9adad"), PL("#c2a24a"); cone_(G, x, z, g - .1, .11, .06, H + .1, c, n=8); [cone_(D, x, z, g + y, r, r * .8, .1, au, n=8) for y, r in ((.75, .15), (.95, .12), (H - .62, .11), (H - .42, .1))]
    for s in (-1, 1):
        q = [(0, H - .45), (s * .4, H - .25), (s * .8, H - .5), (s * 1.15, H - .42), (s * 1.45, H - .2)]; [D.beam(f.p(a[0], g + a[1], 0), f.p(b[0], g + b[1], 0), .04, .04, c) for a, b in zip(q, q[1:])]; e = f.uv(s * .8, 0); D.beam(V(e[0], g + H - .78, e[1]), V(e[0], g + H - .5, e[1]), .03, .03, c); cone_(D, *e, g + H - .9, .3, .1, .14, c, n=10); cone_(D, *e, g + H - .98, .2, .3, .08, PL("#eeece2"), n=10); h.W.lamps.append([round(e[0], 2), round(g + H - 1.0, 2), round(e[1], 2)])
    if sail:
        f.box(D, -.32, .32, g + H, g + H + .14, -.09, .09, PL("#3f7fa8"), skip=""); D.beam(V(x, g + H + .1, z), V(x, g + H + 1.75, z), .035, .035, c); gr, wh = PL("#3f8f6a"), PL("#e9e9e4")
        for o in (.012, -.012): v = [(.04, .22), (.52, .3), (.56, .7), (.36, 1.2), (.04, 1.6)]; [D.tri(*(lambda T: T if o > 0 else T[::-1])([f.p(.04, g + H + .22, o), f.p(a[0], g + H + a[1], o), f.p(b[0], g + H + b[1], o)]), gr) for a, b in zip(v[1:], v[2:])]; D.tri(*(lambda T: T if o < 0 else T[::-1])([f.p(-.04, g + H + .25, o), f.p(-.42, g + H + .3, o), f.p(-.04, g + H + 1.05, o)]), wh)
        f.box(D, .02, .26, g + H + 1.6, g + H + 1.76, -.01, .01, PL("#e2b93a"), skip="")
    h.W.fences.append([round(x, 2), round(z, 2), .2, round(g - .4, 2), round(g + 4, 2)])
def garden(h):
    """비탈 꽃밭과 소나무, 네모 칸 넷의 나무, 장미 이랑"""
    D, R = h.W.D, h.R; q = np.random.default_rng(3)
    for s, b0, b1 in ((1, 3.75, 13.6), (-1, -1.95, -13.2)):
        hedge(h, [P(-8.7, b0), P(-1.0, b0)], .75, .8); hedge(h, [P(-8.7, b0), P(-8.7, b1)], .6, .5); hedge(h, [P(-1.1, b0), P(-1.1, b1)], .6, .6); hedge(h, [P(-8.7, b1), P(-1.1, b1)], .6, .5)
        for a in np.arange(-7.9, -1.6, .72):
            for b in np.arange(min(b0, b1) + .8, max(b0, b1) - .6, .72):
                w = math.sin(a * 1.1 + b * .5) + math.cos(b * .9 - a * .4)
                if w > -.35: x, z = P(a + q.uniform(-.12, .12), b + q.uniform(-.12, .12)); bush_mark(D, x, h.gy(x, z) + .02, z, .3, "bed" if w > .55 else "shrub", .7)
    [cone(h, *P(a, b), H) for a, b, H in ((-5.2, 5.6, 2.9), (-3.2, 7.9, 2.6), (-6.3, 10.4, 2.8), (-5.0, -4.1, 2.9), (-3.0, -6.6, 2.6), (-6.4, -9.6, 2.7))]
    for a, b, H, k in ((5.0, 7.4, 9.0, "oldpine"), (8.4, 4.9, 7.4, "oldpine"), (15.0, 6.3, 8.4, "oldpine"), (5.6, -3.9, 7.2, "oldpine"), (15.5, -6.7, 8.8, "oldpine"), (3.0, 9.9, 6.4, "bonsai"), (12.9, 9.4, 5.4, "bonsai"), (17.6, 9.7, 4.6, "bonsai")): h.tree(*P(a, b), H, k)
    for a, b, r in ((4.7, -8.3, 1.9), (2.9, -5.9, 1.0), (13.2, -9.9, .9), (17.4, -3.6, .8)): x, z = P(a, b); bush_mark(D, x, h.gy(x, z), z, r, "juniper", .95)
    for a0, a1, b0, b1 in ((1.9, 10.2, 2.4, 11.1), (12.0, 18.8, 2.2, 11.1), (1.9, 8.4, -2.0, -11.1), (11.8, 18.2, -2.4, -11.2)): hedge(h, [P(a0, b0), P(a1, b0)], .5, .45); hedge(h, [P(a1, b0), P(a1, b1)], .5, .45, .5); hedge(h, [P(a0, b0), P(a0, b1)], .5, .45, .5)
    for a0, a1, b0, b1 in ((22.4, 24.0, 3.4, 10.8), (22.2, 23.5, -4.0, -10.6), (26.8, 32.3, 2.3, 12.2), (35.5, 42.0, 1.9, 9.0), (26.2, 32.1, -3.3, -12.2), (34.8, 41.4, -3.7, -12.6), (45.0, 47.6, 3.6, 7.4), (44.3, 46.2, -5.6, -13.0)):
        n = max(1, round(abs(b1 - b0) / 1.15)); m = max(1, round((a1 - a0) / .95))
        for i in range(n + 1):
            for j in range(m + 1): x, z = P(a0 + (a1 - a0) * j / m + q.uniform(-.14, .14), b0 + (b1 - b0) * i / n + q.uniform(-.1, .1)); bush_mark(D, x, h.gy(x, z) + .02, z, q.uniform(.3, .42), "azalea" if (i * 3 + j) % 4 == 0 else "shrub", q.uniform(.95, 1.35))
    [bench(h, *P(a, b), d) for a, b, d in ((4.6, 12.1, B1), (7.6, 12.1, B1), (14.0, 12.1, B1), (16.8, 12.1, B1), (4.4, -11.95, -B1), (13.4, -12.0, -B1), (16.6, -12.0, -B1))]; pergola(h, 10.2, 14.2, 15.2, 17.1, 7); pergola(h, 5.6, 13.2, -16.6, -18.3, 9)
    [lampS(h, *P(a, b), B1) for a, b in ((22.2, 2.35), (22.0, -3.2), (44.2, 2.3), (43.9, -4.9))]; [lampS(h, *P(a, b), B1, False, 4.6) for a, b in ((-6.9, 4.7), (-6.9, -2.9), (1.2, 12.4), (1.0, -12.4))]
def terrace(h):
    """동상 단 둘레: 북쪽의 두 층 향나무 섬과 비스듬한 돌 표지, 뒤편 떨기나무, 남쪽 마당의 섬과 난간"""
    D = h.W.D; q = np.random.default_rng(5); hedge(h, [Q(5.1, -5.4), Q(5.1, -8.6), Q(3.6, -9.6), Q(1.4, -9.4)], .8, .5); [bush_mark(D, *(lambda c: (c[0], h.gy(*c) + .1, c[1]))(Q(f + q.uniform(-.15, .15), s + q.uniform(-.15, .15))), q.uniform(.6, .8), "juniper", 1.05) for f in (4.1, 3.2, 2.3) for s in (-5.6, -6.6, -7.6, -8.5)]
    f = LR(Q(5.6, -6.2), F0); g = h.gy(*Q(5.7, -6.7)); f.box(h.W.G, 0, 1.0, g - .1, g + .3, -.35, .2, M("#c2bdb2", "stone")); f.quad(h.W.G, [(0, g + .3, .2), (1.0, g + .3, .2), (1.0, g + .5, -.35), (0, g + .5, -.35)], M("#d3cfc5", "stone"))
    [bush_mark(D, *(lambda c: (c[0], h.gy(*c) + .05, c[1]))((x, z)), r, k, .9) for x, z, r, k in ((488.0, 84.1, .9, "azalea"), (487.3, 86.3, .8, "azalea"), (485.8, 90.2, .8, "azalea"), (485.2, 92.2, .7, "azalea"), (489.6, 78.6, .9, "juniper"), (490.2, 76.4, .8, "shrub"), (478.6, 94.4, .7, "azalea"), (480.2, 95.0, .8, "azalea"), (482.0, 95.4, 1.0, "juniper"), (484.0, 95.6, .9, "juniper"), (466.9, 88.1, 1.35, "juniper"), (471.4, 88.9, 1.0, "juniper"))]
    for k in range(9): a = k * .7; x, z = 464.6 + 2.2 * math.cos(a), 92.4 + 1.2 * math.sin(a); bush_mark(D, x, h.gy(x, z) + .05, z, .5, "juniper" if k % 3 else "azalea", .9)
    f = Fr((464.3, 92.2), A1, -B1); g = h.gy(464.3, 92.2); rock_(h.W.G, (464.3, 92.2), .55, .22, g - .1, g + .95, .4, np.random.default_rng(2)); h.tree(464.9, 92.9, 4.2, "bonsai")
    L = [(459.0, 93.8), (466.2, 97.0), (469.4, 98.5)]; h.rail(L, .95, "#a39a8e", 1.7, 3, .05); [bench(h, x, z, d) for x, z, d in ((462.0, 94.3, -B1 * -1), (467.6, 91.2, -B1))]
    [h.tree(x, z, H, k) for x, z, H, k in ((488.2, 74.2, 8.0, "redmaple"), (489.2, 80.4, 5.4, "maple"), (469.0, 101.0, 0, "") if False else (490.6, 71.8, 5.0, "oldpine"),)]
def logfence(h, L, H=1.05, col="#b3a58f"):
    """통나무꼴 콘크리트 울타리: 둥근 기둥과 촘촘한 세로 살"""
    D = h.W.D; L = LineString(L); c = PL(col); n = max(1, round(L.length / 1.9)); T = [np.array(L.interpolate(L.length * k / n).coords[0]) for k in range(n + 1)]; Y = [h.gy(*p) for p in T]; [cone_(D, p[0], p[1], y - .15, .075, .07, H + .25, c, n=7) for p, y in zip(T, Y)]
    for a, b, ya, yb in zip(T, T[1:], Y, Y[1:]):
        e = lambda t, v: V(*(lambda q, y: (q[0], y, q[1]))(a + (b - a) * t, ya + (yb - ya) * t + v)); [D.beam(e(0, v), e(1, v), .055, .055, c) for v in (.3, H - .22)]; m = max(2, int(math.dist(a, b) / .21)); [D.beam(e(j / m, .12), e(j / m, H + .02), .06, .045, c) for j in range(1, m)]; fence_(h, a, b, min(ya, yb) - .6, max(ya, yb) + H)
def aviary(h):
    """둥근 새우리: 초록 쇠틀과 그물, 고깔 지붕, 박공 달린 문, 안의 집과 못. 둘레길 바깥의 통나무 울타리"""
    G, D = h.W.G, h.W.D; g = YA; gn, dk, net = PL("#1f7a4a"), PL("#1a6540"), PL("#4f7d68"); r = 8.72; n = 16; an = [.196 + math.pi * k / 8 for k in range(n)]; V_ = [np.array([AV[0] + r * math.cos(a), AV[1] + r * math.sin(a)]) for a in an]; H, Hc = 3.3, 5.9; ap = np.array(AV); up = lambda t, k: ap + (V_[k % n] - ap) * t
    cone_(G, *AV, g, .12, .1, Hc, gn, n=8); [cone_(G, p[0], p[1], g - .3, .07, .07, H + .35, gn, n=6) for p in V_]; dr = 13                                                       # 문이 난 칸(북동쪽)
    for k in range(n):
        a, b = V_[k], V_[(k + 1) % n]; e = lambda t, y: V(*(lambda q: (q[0], y, q[1]))(a + (b - a) * t)); [G.beam(e(0, g + y), e(1, g + y), .07, .07, gn) for y in (H, 1.05, .06)]; G.beam(V(a[0], g + H, a[1]), V(ap[0], g + Hc, ap[1]), .06, .06, gn)
        for t in (.34, .67): a_, b_ = up(t, k), up(t, k + 1); G.beam(V(a_[0], g + Hc - (Hc - H) * t, a_[1]), V(b_[0], g + Hc - (Hc - H) * t, b_[1]), .04, .04, gn)
        m = (a + b) / 2; D.beam(V(m[0], g + H, m[1]), V(*(lambda q: (q[0], g + Hc - (Hc - H) * .34, q[1]))((up(.34, k) + up(.34, k + 1)) / 2)), .03, .03, dk)
        if k != dr: [D.beam(e(t, g + .08), e(t, g + H), .014, .014, net) for t in np.arange(1, 12) / 12]; [D.beam(e(0, g + y), e(1, g + y), .014, .014, net) for y in np.arange(.35, H, .3)]
        for t in np.arange(.12, 1, .11): a_, b_ = up(t, k), up(t, k + 1); y = g + Hc - (Hc - H) * t + .02; D.beam(V(a_[0], y, a_[1]), V(b_[0], y, b_[1]), .013, .013, net)
        for s in (.25, .5, .75): c_ = a + (b - a) * s; D.beam(V(c_[0], g + H + .02, c_[1]), V(*(lambda q: (q[0], g + Hc - (Hc - H) * .3, q[1]))(ap + (c_ - ap) * .3)), .013, .013, net)
        fence_(h, a, b, g - .5, g + 3)
    a, b = V_[dr], V_[(dr + 1) % n]; m = (a + b) / 2; nn = (m - ap) / np.hypot(*(m - ap)); f = LR(m + nn * .9 + np.array([-nn[1], nn[0]]) * 1.35, nn); f = Fr(m + nn * .9, np.array([nn[1], -nn[0]]), nn); f.box(G, -1.35, 1.35, g, g + .1, -1.0, .2, PL("#b8b4a8"))
    [f.box(G, u - .06, u + .06, g, g + 2.45, -.06, .06, gn, skip="") for u in (-1.3, -.55, .55, 1.3)]; f.box(G, -1.36, 1.36, g + 2.1, g + 2.25, -.06, .06, gn, skip=""); [f.box(D, u0, u1, y, y + .07, -.03, .03, gn, skip="") for u0, u1 in ((-1.3, -.55), (.55, 1.3), (-.55, .55)) for y in (g + .1, g + 1.05)]; [f.box(D, u - .025, u + .025, g + .1, g + 2.1, -.03, .03, gn, skip="") for u in (-.03, .03)]; [f.quad(D, [(u0, g + .15, -.05), (u1, g + .15, -.05), (u1, g + 2.05, -.05), (u0, g + 2.05, -.05)], PL("#7c8a83")) for u0, u1 in ((-1.25, -.6), (.6, 1.25))]
    G.tri(f.p(-1.5, g + 2.25, .07), f.p(1.5, g + 2.25, .07), f.p(0, g + 3.05, .07), PL("#2a8a58")); G.tri(f.p(1.5, g + 2.25, -1.1), f.p(-1.5, g + 2.25, -1.1), f.p(0, g + 3.05, -1.1), PL("#2a8a58")); [G.quad(*(lambda T: T if s > 0 else T[::-1])([f.p(s * 1.62, g + 2.2, .2), f.p(s * 1.62, g + 2.2, -1.2), f.p(0, g + 3.1, -1.2), f.p(0, g + 3.1, .2)]), dk) for s in (1, -1)]; [G.quad(*(lambda T: T if s < 0 else T[::-1])([f.p(s * 1.62, g + 2.18, .2), f.p(s * 1.62, g + 2.18, -1.2), f.p(0, g + 3.08, -1.2), f.p(0, g + 3.08, .2)]), dk) for s in (1, -1)]; wtext(D, f, 0, g + 2.47, .072, 1.5, .26, "자유공원새우리", "#eef2ec", .02)
    # 안: 가운데 초록 지붕 집, 둘레의 낮은 집 셋, 둥근 못, 나무
    for x, z, w, d, hh, c, a in ((507.2, 88.8, 3.4, 3.2, 2.2, "#2f6f52", .35), (501.4, 87.6, 2.6, 2.6, 1.7, "#8f9597", .3), (513.9, 94.3, 3.0, 2.8, 1.7, "#8f9597", .4), (505.4, 97.2, 2.2, 2.4, 1.7, "#e6e6e1", .45)):
        q = Fr((x, z), np.array([math.cos(a), math.sin(a)])); [q.box(D, u - .05, u + .05, g, g + hh, v - .05, v + .05, PL("#7a6a55"), skip="") for u in (-w / 2, w / 2) for v in (-d / 2, d / 2)]; q.box(D, -w / 2, w / 2, g, g + hh * .62, -d / 2, -d / 2 + .06, PL("#a08c6c"), skip=""); G.quad(q.p(-w / 2 - .2, g + hh - .15, d / 2 + .25), q.p(w / 2 + .2, g + hh - .15, d / 2 + .25), q.p(w / 2 + .2, g + hh + .3, -d / 2 - .2), q.p(-w / 2 - .2, g + hh + .3, -d / 2 - .2), PL(c)); G.quad(q.p(w / 2 + .2, g + hh - .2, d / 2 + .25), q.p(-w / 2 - .2, g + hh - .2, d / 2 + .25), q.p(-w / 2 - .2, g + hh + .25, -d / 2 - .2), q.p(w / 2 + .2, g + hh + .25, -d / 2 - .2), PL("#6d6a62"))
    cone_(D, 505.1, 94.2, g, 1.15, 1.1, .16, PL("#b1ab9c"), n=18); cone_(D, 505.1, 94.2, g + .06, .95, .95, .11, PL("#5d7f86"), n=18); [D.beam(V(509.6, g, 92.4), V(509.9, g + 2.3, 92.1), .1, .1, PL("#7a6248")), D.beam(V(509.2, g + 1.7, 91.2), V(510.5, g + 1.9, 93.0), .06, .06, PL("#7a6248"))]
    logfence(h, AW[13:]) if False else logfence(h, [q for q in ring_(AV, 11.1, 6, 176, 40)]); logfence(h, [(516.6, 82.2), (515.0, 80.4), (514.9, 77.0), (515.1, 72.6), (515.2, 67.2)])
    wl = ring_(AV, 9.05, 178, 268, 22); h.wall(wl[::-1], lambda q: YA + 1.15 + .5 * math.sin(math.pi * min(1, q / 14)), "#a39c8e", mat="rubble", th=.4, side=-1, capc=None)
    bench(h, 512.6, 77.4, (.3, 1)); f = LR((511.0, 79.2), np.array([.5, .866])); gg = h.gy(511.4, 79.2); [f.box(D, u, u + .07, gg, gg + 1.7, -.03, .04, PL("#5a4a3a"), skip="") for u in (0, 1.5)]; f.box(D, -.05, 1.62, gg + .8, gg + 1.6, .0, .05, PL("#d9d5c8"), skip="")
def monument(h):
    """인천학도의용대 호국기념탑: 끝이 뾰족한 흰 화강석 기둥과 한자를 새긴 잿빛 기둥, 앞의 낮은 돌 단과 이름돌, 군인 셋 군상(간단한 모양으로)"""
    G, D = h.W.G, h.W.D; g = YC; n = np.array([.891, .454]); f = Fr((545.0, 70.3), np.array([n[1], -n[0]]), n); wh, gy_ = M("#d9d7cf", "stone"), M("#a7a8a6", "stone"); jt = PL("#8f8d86")
    f.box(G, -3.4, 3.4, g - .2, g + .28, -2.0, 2.2, M("#c4c1b7", "stone")); f.box(G, -2.6, 2.6, g + .28, g + .52, -1.7, 1.5, M("#cbc8be", "stone")); f.box(G, -1.5, 1.5, g - .2, g + .22, 2.2, 3.1, M("#c9c6bc", "stone"))
    def shaft(u, v, w0, w1, y0, y1, m, tip=0):
        """가운데 능선이 선 여섯 모 기둥(앞뒤로 볼록)"""
        S_ = lambda w: [(-w, -.28 * w), (-.42 * w, -w * .8), (.42 * w, -w * .8), (w, -.28 * w), (w, .28 * w), (.42 * w, w * .8), (-.42 * w, w * .8), (-w, .28 * w)] if tip else [(-w, -w * .82), (w, -w * .82), (w, w * .82), (-w, w * .82)]
        A, B = S_(w0), S_(w1); k = len(A)
        for i in range(k): j = (i + 1) % k; G.quad(f.p(u + A[j][0], y0, v + A[j][1]), f.p(u + A[i][0], y0, v + A[i][1]), f.p(u + B[i][0], y1, v + B[i][1]), f.p(u + B[j][0], y1, v + B[j][1]), m); tip and G.tri(f.p(u + B[j][0], y1, v + B[j][1]), f.p(u + B[i][0], y1, v + B[i][1]), f.p(u, y1 + tip, v), m)
        for q in np.arange(y0 + .72, y1 - .1, .72): t = (q - y0) / (y1 - y0); w = w0 + (w1 - w0) * t; f.box(D, u - w * (.42 if tip else 1) - .004, u + w * (.42 if tip else 1) + .004, q, q + .018, v - w * .82 - .004, v + w * (.8 if tip else .82) + .006, jt, skip="")
    shaft(-.78, .1, .6, .5, g + .52, g + 7.2, wh, 1.9); shaft(.82, -.35, .56, .5, g + .52, g + 10.2, gy_); [f.box(G, .82 + a - .09, .82 + a + .09, g + 10.2, g + 10.42, -.35 + b - .09, -.35 + b + .09, gy_) for a in (-.36, 0, .36) for b in (-.3, .3)]
    for k, c in enumerate("仁川學徒義勇隊護國記念塔"): y = g + 9.5 - .7 * k; w = .56 - .06 * (y - g - .52) / 9.7; wtext(D, f, .82, y, -.35 + .82 * w, .4, .42, c, "#3a3c3e", .018)
    f.box(G, -1.62, .1, g + .52, g + 1.35, .75, 1.35, gy_); [f.box(D, -.76 + u - .05, -.76 + u + .05, g + 1.0, g + 1.12, 1.35, 1.356, PL("#5f6163"), skip="b") for u in (-.3, 0, .3)]; f.box(D, -1.2, -.32, g + .74, g + .77, 1.35, 1.356, PL("#6f7173"), skip="b"); [cone_(D, *f.uv(u, 2.55), g + .22, .16, .24, .2, PL("#c2562f"), n=10) for u in (-1.9, 1.9)]; [bush_mark(D, *(lambda c: (c[0], g + .4, c[1]))(f.uv(u, 2.55)), .24, "azalea", .9) for u in (-1.9, 1.9)]
    P4 = [f.uv(*q) for q in ((-3.4, -2.0), (3.4, -2.0), (3.4, 2.2), (-3.4, 2.2))]; [fence_(h, a, b, g - .4, g + .9) for a, b in zip(P4, P4[1:] + P4[:1])]
    # 군상 받침(위로 좁아지는 흰 돌, 앞에 검은 글판)과 군인 셋
    s = Fr(f.uv(4.6, 1.5), f.t, f.n); a, b = 1.35, 1.0; [s.quad(G, q, wh) for q in ([(-a, g, a * .8), (a, g, a * .8), (b, g + 1.55, b * .8), (-b, g + 1.55, b * .8)], [(a, g, a * .8), (a, g, -a * .8), (b, g + 1.55, -b * .8), (b, g + 1.55, b * .8)], [(a, g, -a * .8), (-a, g, -a * .8), (-b, g + 1.55, -b * .8), (b, g + 1.55, -b * .8)], [(-a, g, -a * .8), (-a, g, a * .8), (-b, g + 1.55, b * .8), (-b, g + 1.55, -b * .8)], [(-b, g + 1.55, b * .8), (b, g + 1.55, b * .8), (b, g + 1.55, -b * .8), (-b, g + 1.55, -b * .8)])]
    e = lambda u, v, o=.012: s.p(u, g + v, .8 * (a - (a - b) * v / 1.55) + o); D.quad(e(-.85, .5), e(.85, .5), e(.8, 1.3), e(-.8, 1.3), PL("#232527")); [D.quad(e(u0, 1.18 - .1 * k, .018), e(u0 + .62, 1.18 - .1 * k, .018), e(u0 + .62, 1.215 - .1 * k, .018), e(u0, 1.215 - .1 * k, .018), PL("#8f9294")) for u0 in (-.72, .1) for k in range(7)]
    import figures as FG; bz = FG.hexcol("#4d5a53") if hasattr(FG, "hexcol") else np.array([.25, .3, .28]); yw = math.atan2(-n[1], n[0]); m0 = len(D.p)
    for u, v, sc, ps, ro in ((-.45, .25, 1.12, 0, .3), (.42, .2, 1.15, 2, -.35), (.02, -.35, 1.2, 0, 0)):
        x, z = s.uv(u, v); FG.standing_person(D, x, g + 1.55, z, yw + ro, bz, bz, skin=bz, hair=bz, scale=sc, pose=ps, boots=bz); D.beam(V(x, g + 2.35, z), V(x + n[0] * .55, g + 3.15, z + n[1] * .55 - .1), .06, .06, PL("#3f4a45")); FG.sphere(D, x, g + 1.55 + 1.74 * sc, z,   .135 * sc, bz, seg=10, rings=6, sy=.8)
    for i in range(m0, len(D.p)): D.c[i] = PL("#4d5a53")
    q = [s.uv(*v) for v in ((-1.35, -1.1), (1.35, -1.1), (1.35, 1.1), (-1.35, 1.1))]; [fence_(h, a_, b_, g - .4, g + 2) for a_, b_ in zip(q, q[1:] + q[:1])]
    # 돌마당 둘레: 뒤와 남쪽의 통나무 울타리, 앞의 막돌 화단
    logfence(h, [(544.9, 64.9), (550.8, 67.9)][::-1]) if False else None; logfence(h, [(542.0, 65.4), (543.3, 70.0), (547.6, 75.1), (555.0, 75.2)]); rg = np.random.default_rng(12)
    for k in range(17): t = k / 16; x, z = 554.4 - 6.6 * t + rg.uniform(-.2, .2), 75.9 + 1.0 * t + rg.uniform(-.25, .4) + (k % 2) * .35; gg = h.gy(x, z); rock_(G, (x, z), rg.uniform(.22, .42), rg.uniform(.2, .32), gg - .2, gg + rg.uniform(.3, .62), rg.uniform(0, 3), rg)
    for k in range(9): x, z = 541.0 + rg.uniform(-1, .4) - k * .1, 66.0 + k * 1.0; gg = h.gy(x, z); rock_(G, (x, z), rg.uniform(.35, .6), rg.uniform(.3, .4), gg - .2, gg + rg.uniform(.4, .7), rg.uniform(0, 3), rg)
def dish(h, x, z, H=4.2):
    """파란 밑동의 접시 갓 등"""
    D, G = h.W.D, h.W.G; g = h.gy(x, z); c = PL("#8f979b"); cone_(G, x, z, g - .1, .13, .11, 1.15, PL("#2b4fae"), n=9); cone_(G, x, z, g + 1.05, .06, .045, H - 1.05, c, n=7); cone_(D, x, z, g + H, .16, .2, .28, PL("#eceade"), n=10); cone_(D, x, z, g + H + .28, .42, .12, .16, c, n=12); cone_(D, x, z, g + H + .44, .12, .03, .14, c, n=8); h.W.lamps.append([round(x, 2), round(g + H + .1, 2), round(z, 2)]); h.W.fences.append([round(x, 2), round(z, 2), .2, round(g - .4, 2), round(g + 4, 2)])
def office(h):
    """관리사무소: 크림빛 두 층, 밤빛 상자 창틀, 유리 모임지붕, 동쪽 문 위 잿빛 차양, 뒤의 통신탑, 앞의 낮은 쇠울타리"""
    G, D = h.W.G, h.W.D; x0, x1, z0, z1 = 562.6, 572.4, 40.9, 49.3; pts = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; y0 = h.gy(567, 50.0) - .02; yt = y0 + 6.3; cr = M("#d9cba8", "stucco"); wallp(h, pts, y0 - 2.4, yt, cr, "#cfcabd"); S_, E_, W_ = LR((x0, z1), np.array([0., 1.])), LR((x1, z1), np.array([1., 0.])), LR((x0, z0), np.array([-1., 0.])); br = PL("#4a3228")
    for q, L in ((S_, x1 - x0), (E_, z1 - z0), (W_, z1 - z0), (LR((x1, z0), np.array([0., -1.])), x1 - x0)): q.box(G, -.12, L + .12, yt, yt + .45, -.3, .12, M("#cbbf9f", "stucco"), skip=""); q.box(D, 0, L, y0 + 3.1, y0 + 3.16, .0, .02, PL("#b9a987"), skip="b")
    c = ((x0 + x1) / 2, yt + 1.7, (z0 + z1) / 2); q = [(x0 + .6, z0 + .6), (x1 - .6, z0 + .6), (x1 - .6, z1 - .6), (x0 + .6, z1 - .6)]
    for a, b in zip(q, q[1:] + q[:1]): G.tri(V(b[0], yt + .3, b[1]), V(a[0], yt + .3, a[1]), V(*c), PL("#8fa9b4")); [D.beam(V(*(np.array([a[0] + (b[0] - a[0]) * t, yt + .32, a[1] + (b[1] - a[1]) * t]))), V(c[0], c[1] + .03, c[2]), .05, .05, PL("#dfe4e4")) for t in (0, .33, .67)]
    def bw(f, x, y, w=1.05, hh=1.15): f.box(G, x - w / 2 - .14, x + w / 2 + .14, y - .16, y + hh + .16, .0, .3, br, skip="b"); pane(h, f, x - w / 2, x + w / 2, y, y + hh, 2, "#6f7f86", "black", z=.31, frame="#3a2820")
    [bw(S_, x, y0 + y) for x in (2.4, 6.3) for y in (1.25, 4.3)]; [bw(E_, x, y0 + 4.3) for x in (2.2, 5.8)]; bw(W_, 4.0, y0 + 4.3); E_.box(G, .3, 3.2, y0 + 2.45, y0 + 2.62, .0, 1.5, M("#8f8f8a", "stucco"), skip=""); E_.box(D, 1.0, 2.0, y0, y0 + 2.1, .0, .04, PL("#5d5248")); E_.box(D, 4.4, 5.9, y0 + 1.2, y0 + 2.2, .0, .03, PL("#6f7f86")); S_.box(D, 8.3, 8.95, y0 + 1.0, y0 + 1.6, .0, .03, PL("#e9e8e2"), skip="b")
    [cone_(D, x, 50.35, h.gy(x, 50.35) - .1, .035, .035, .85, PL("#8fae3c"), n=6) for x in np.arange(556.2, 572.5, 1.8)]; [D.beam(V(556.2, h.gy(556.2, 50.35) + y, 50.35), V(572.4, h.gy(572.4, 50.35) + y, 50.35), .04, .04, PL("#cfae35" if y > .5 else "#8fae3c")) for y in (.35, .7)]; fence_(h, (556.2, 50.35), (572.4, 50.35), y0 - .5, y0 + .9)
    # 통신탑
    tx, tz, H = 564.6, 40.25, 19.0; g = h.gy(tx, tz); wd = lambda y: .75 - .5 * y / H
    for i in range(10):
        ya, yb = H * i / 10, H * (i + 1) / 10; c = PL("#d8d8d4" if i % 2 else "#b9bcbd")
        for (u, v), (p, r) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): a, b = wd(ya), wd(yb); D.beam(V(tx + u * a, g + ya, tz + v * a), V(tx + u * b, g + yb, tz + v * b), .09, .09, c); D.beam(V(tx + u * a, g + ya, tz + v * a), V(tx + p * b, g + yb, tz + r * b), .05, .05, c); D.beam(V(tx + u * b, g + yb, tz + v * b), V(tx + p * b, g + yb, tz + r * b), .05, .05, c)
    [cone_(D, tx + .6 * math.cos(a), tz + .6 * math.sin(a), g + y, .12, .12, 1.5, PL("#e4e6e6"), n=7) for a, y in ((0, 15.6), (2.1, 15.8), (4.2, 15.6), (1, 12.6))]
def entrance(h):
    """들머리 마당: 느티나무와 네모 흙자리, 둥근 떨기 섬과 깃대 셋, 전봇대, 볼라드, 재활용함, 보도의 물건들"""
    G, D, W = h.W.G, h.W.D, h.W; T = h.tree; T(566.6, 59.2, 10.5, "zelkova"); T(546.4, 57.4, 9.0, "zelkova"); T(568.3, 64.6, 3.6, "maple"); T(556.5, 62.6, 8.5, "cherry"); T(549.6, 61.0, 7.5, "cherry"); T(560.4, 64.6, 6.5, "cherry"); q = np.random.default_rng(9); isl = [p[1] for p in h.P if p[3] == "#5f6b3e"][0]
    ed = isl.buffer(-.45); [bush_mark(D, *(lambda c: (c[0], h.gy(*c) + .1, c[1]))(E.interpolate(v).coords[0]), .42, "juniper", .95) for E in [max(polys(ed), key=lambda g: g.area).exterior] for v in np.arange(0, E.length, .5)]; [bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.6, .95), "juniper" if k % 2 else "azalea", .85) for k, (x, z) in enumerate(h.scatter(isl, 1.5, 6, 1.3))]
    for x, z in ((561.6, 66.6), (560.0, 67.6), (558.3, 68.2)): g = h.gy(x, z); cone_(G, x, z, g - .1, .06, .035, 9.2, PL("#c3c7c8"), n=7); cone_(D, x, z, g + 9.1, .07, .05, .1, PL("#d2b24a"), n=7); h.W.fences.append([round(x, 2), round(z, 2), .12, round(g - .4, 2), round(g + 3, 2)])
    dish(h, 562.6, 69.3); dish(h, 553.2, 67.9); dish(h, 547.0, 76.0); g = h.gy(553.4, 66.4); f = Fr((553.4, 66.4), np.array([.88, .47])); [f.box(D, u, u + .08, g, g + 2.1, -.04, .04, PL("#6b5a48"), skip="") for u in (-1.0, .92)]; f.box(D, -.95, .95, g + .95, g + 1.9, -.03, .03, PL("#4a4d4a"), skip="")
    # 전봇대(검노 띠), 볼라드, 거울, 등
    for x, z, H in ((566.7, 69.6, 8.4), (552.0, 84.7, 8.8)): g = h.gy(x, z); cone_(G, x, z, g - .2, .17, .12, H, M("#b3b0a8", "stucco"), n=10); [cone_(D, x, z, g + .75 + .2 * k, .178, .178, .2, PL("#e0b72c" if k % 2 else "#1f2022"), n=10) for k in range(6)]; W.fences.append([round(x, 2), round(z, 2), .25, round(g - .5, 2), round(g + 4, 2)])
    [h.bollard(x, z, "#2f3a34", .75, .12, None) for x, z in ((571.0, 55.6), (570.6, 58.0))]; h.bollard(570.2, 60.4, "#d9782c", .8, .05, "#1f2022"); h.bollard(530.9, 51.6, "#8f8d86", .8, .12, None); h.bollard(530.9, 53.4, "#8f8d86", .8, .12, None); h.bollard(530.9, 55.2, "#8f8d86", .8, .12, None)
    # 재활용함: 파란 네 칸과 잿빛 지붕, 옆의 초록 통
    f = Fr((575.6, 54.0), np.array([1., .06]) / math.hypot(1, .06)); g = h.gy(575.6, 55.0); f.box(G, -1.9, 1.9, g - .3, g + 1.75, -.9, .0, PL("#dfe2e2")); f.box(G, -2.0, 2.0, g + 2.05, g + 2.15, -1.1, .5, PL("#7f8688"), skip=""); [f.box(D, u - .04, u + .04, g, g + 2.05, .3, .38, PL("#8f979b"), skip="") for u in (-1.9, 1.9)]; f.box(D, -1.9, 1.9, g + 1.78, g + 2.02, .02, .08, PL("#c9b23a"), skip="")
    for k in range(4): u = -1.83 + .93 * k; f.box(D, u, u + .86, g + .06, g + 1.7, .0, .05, PL("#2f63a8")); f.box(D, u + .2, u + .66, g + .95, g + 1.25, .05, .06, PL("#14181c"), skip="b"); f.box(D, u + .1, u + .76, g + 1.34, g + 1.5, .05, .056, PL("#dfe8ef"), skip="b")
    f.box(G, 2.2, 3.0, g - .2, g + 1.0, -.7, .1, PL("#35513a")); f.box(D, 2.28, 2.92, g + .35, g + .8, .1, .12, PL("#6fbf4a"), skip="b"); fence_(h, f.uv(-1.9, 0), f.uv(3.0, 0), g - .5, g + 2)
    x, z = 579.3, 54.6; g = h.gy(x, z); cone_(G, x, z, g - .1, .07, .06, 4.2, PL("#9aa1a4"), n=8); m = Fr((x, z), np.array([-.8, .6]) * -1, np.array([-.6, .8]) * 1.0); f = LR((x - .1, z), np.array([-.5, .866])); W.disc(D, f, .3, g + 2.35, .12, .46, PL("#d98a34"), 20); W.disc(D, f, .3, g + 2.35, .13, .41, PL("#a9bcc4"), 20)
    f = LR((x, z), np.array([0., 1.])); f.box(D, .05, 1.35, g + 3.45, g + 3.85, -.02, .02, PL("#1f4a9a"), skip=""); [W.sign(Fr(f.uv(.7, .03 * s), f.t * s, f.n * s), 0, g + 3.65, .0, 1.1, .32, "송학로", ("#1f4a9a", "#f2f4f6"), sub="Songhak-ro", bare=True) for s in (1, -1)]
    # 보도: 물병 배급함(남색), 갈림길 표지, 볼록거울 둘, 살구빛 카메라 기둥, 쇠 상자
    t = np.array([.72, -.694]); n = np.array([.694, .72]); f = Fr((541.6, 91.6), t, n); g = h.gy(542.0, 92.0); f.box(G, -.8, .8, g - .1, g + .15, -.55, .45, M("#b9b6ae", "stucco")); f.box(G, -.7, .7, g + .15, g + 1.75, -.42, .32, PL("#2b3563")); f.box(D, -.78, .78, g + 1.75, g + 1.83, -.5, .42, PL("#232b4c"), skip=""); D.quad(f.p(-.7, g + .2, .325), f.p(.7, g + .2, .325), f.p(.7, g + 1.0, .325), f.p(-.7, g + .6, .325), PL("#3f62b0")); fence_(h, f.uv(-.7, 0), f.uv(.7, 0), g - .4, g + 2)
    x, z = 546.4, 86.9; g = h.gy(x, z); G.beam(V(x, g - .1, z), V(x, g + 2.75, z), .09, .09, PL("#1f2123")); f = Fr((x, z), t, n); [f.box(D, -.95, .0, g + y, g + y + .17, -.03, .03, PL("#3a3e42"), skip="") for y in (1.75, 1.97, 2.19, 2.41)]; f.box(D, .05, .85, g + 2.36, g + 2.54, -.03, .03, PL("#1f2123"), skip=""); D.beam(V(x, g + 2.6, z), V(x, g + 2.78, z), .1, .1, PL("#e0b72c"))
    x, z = 548.2, 87.0; g = h.gy(x, z); cone_(G, x, z, g - .1, .045, .045, 2.0, PL("#c9743a"), n=7)
    for d in ((.99, .1), (.2, .98)): f = LR((x, z), np.array(d) / np.hypot(*d)); W.disc(D, f, -.2, g + 2.0, .1, .46, PL("#8f979b"), 22); W.disc(D, f, -.2, g + 2.0, .115, .42, PL("#a9bcc4"), 22)
    x, z = 549.6, 85.9; g = h.gy(x, z); cone_(G, x, z, g - .1, .11, .09, 6.0, PL("#d98a56"), n=9); D.beam(V(x, g + 5.6, z), V(x + n[0] * 3.2, g + 6.3, z + n[1] * 3.2), .1, .1, PL("#d98a56")); f = Fr((x, z), t, n); f.box(D, -.2, .2, g + 2.6, g + 3.2, .1, .25, PL("#dfe0dc"), skip="")
    f = Fr((553.4, 83.4), t, n); g = h.gy(553.4, 83.4); f.box(G, -.45, .45, g - .1, g + 1.75, -.35, .35, PL("#a9a08c")); f.box(D, -.55, .55, g + 1.75, g + 1.82, -.45, .45, PL("#8f8874"), skip=""); fence_(h, f.uv(-.4, 0), f.uv(.4, 0), g - .4, g + 2)
    # 화단의 낮은 콘크리트 턱(통나무 끝 무늬)
    L = [(539.1, 92.6), (547.0, 84.2), (554.8, 76.2)]; h.wall(L, lambda q: float(h.HF(*LineString(L).interpolate(q).coords[0])) + .66, M("#8f8a80", "stucco"), th=.2, side=1, step=1.4); [cone_(D, *(lambda c: (c[0], c[1]))(LineString(L).interpolate(v).coords[0]), float(h.HF(*LineString(L).interpolate(v).coords[0])) + .6, .1, .1, .08, PL("#b0835a"), n=8) for v in np.arange(1.2, LineString(L).length, 1.6)]
    f = Fr((537.0, 55.2), np.array([1., 0.])); g = h.gy(537, 54.4); [G.beam(V(537 + 2.3 * math.cos(a), g + .22, 55.6 + 2.3 * math.sin(a)), V(537 + 2.3 * math.cos(b), g + .22, 55.6 + 2.3 * math.sin(b)), .35, .46, M("#cdb9ad", "stone")) for a, b in zip(np.linspace(math.pi, 2 * math.pi, 11), np.linspace(math.pi, 2 * math.pi, 11)[1:])]; [bush_mark(D, 537 + u, g + .15, 55.6 - v, .6, "juniper", .8) for u, v in ((-1.2, .5), (0, .9), (1.2, .5), (0, .2))]; fence_(h, (534.8, 54.6), (539.2, 54.6), g - .4, g + 1)
    h.car(576.0, 56.7, .05, "sedan", "#eef0ef")
def woods(h):
    """비탈의 나무와 떨기나무: 위성에서 본 갓 자리와, 그 사이를 메운 숲"""
    D = h.W.D; pv = unary_union([q[1] for q in h.P if q[0] not in ("lawn", "soil")] + [q for q in h.flights]).buffer(1.3); gz = AP([(-9.4, -13.6), (-9.4, 14.4), (-.7, 14.6), (.5, 17.5), (24.8, 19.0), (48, 13), (51, 8), (51, -14), (24.6, -14), (24, -18), (-.7, -17)]); isl = [p[1] for p in h.P if p[3] == "#5f6b3e"][0]; bl = unary_union([sbox(561, 39, 574, 51), sbox(572, 52, 583.5, 56), Point(*AV).buffer(10.2), Polygon([Q(6.8, -10), Q(6.8, 13.2), Q(-4.2, 13.2), Q(-4.2, -10)])]); R_ = h.Z.buffer(-.8).difference(unary_union([pv, gz, isl.buffer(.5), bl])); S = []
    for x, z, H, k in ((451.4, 82.6, 8.4, "zelkova"), (469.0, 101.4, 8.0, "cherry"), (457.6, 90.0, 7.6, "zelkova"), (450.0, 86.0, 7.0, "cherry"), (442.5, 81.6, 7.5, "zelkova"), (434.0, 80.2, 7.4, "zelkova"), (466.8, 54.4, 8.6, "zelkova"), (460.6, 53.6, 8.2, "zelkova"), (474.0, 57.6, 9.0, "cherry"), (482.5, 56.2, 9.0, "redmaple"), (471.4, 63.0, 6.0, "oldpine"), (468.5, 65.4, 5.6, "oldpine"), (483.8, 62.0, 0, ""), (493.6, 99.8, 7.0, "cherry"), (531.4, 88.4, 11.0, "ginkgo"), (537.6, 90.2, 7.0, "zelkova"), (529.6, 100.6, 8.0, "zelkova"), (551.4, 78.4, 6.5, "cherry"), (547.4, 81.6, 6.0, "oldpine"), (544.0, 85.0, 5.6, "oldpine"), (502.6, 67.6, 6.4, "redmaple"), (489.4, 62.0, 0, "")):
        if H and h.Z.contains(Point(x, z)): S.append((x, z)); h.tree(x, z, H, k)
    far = unary_union([Point(*q).buffer(3.4) for q in S]); [h.wood(g, 5.0, k, hh, sd, .3) for g, k, hh, sd in ((R_.difference(far).intersection(sbox(400, 30, 497, 120)), ("zelkova", "cherry", "zelkova", "maple"), (6.5, 9), 21), (R_.difference(far).intersection(sbox(497, 30, 534, 120)), ("zelkova", "cherry", "maple", "zelkova", "redmaple"), (6.5, 9.5), 22), (R_.difference(far).intersection(sbox(534, 30, 590, 120)), ("zelkova", "cherry", "oldpine"), (6, 8.5), 23))]
    q = np.random.default_rng(31); [bush_mark(D, x, h.gy(x, z) + .02, z, q.uniform(.4, .8), ("shrub", "shrub", "azalea", "grass")[k % 4], .8) for k, (x, z) in enumerate(h.scatter(R_, 2.1, 33, .2))]
    # 찻길 쪽 비탈을 빽빽이 덮은 떨기나무(거리사진 1199017854)
    st = Polygon([(536.8, 100.2), (538.2, 102.4), (535.4, 106.0), (530.6, 110.0), (526, 109), (529, 102), (533, 98.6)]); [bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.7, 1.0), "shrub", 1.0) for x, z in h.scatter(st.difference(pv), .95, 35, .1)]; st = Polygon([(538.6, 92.2), (546.4, 84.0), (554.0, 76.8), (551.6, 77.4), (544.0, 83.4), (536.8, 90.6)]); [bush_mark(D, x, h.gy(x, z) + .1, z, q.uniform(.5, .75), "shrub", 1.0) for x, z in h.scatter(st, .9, 36, .1)]
def old_spots(h):
    s_ = lambda x, z, d=.05: [round(float(x), 2), round(float(h.gy(x, z)) + d, 2), round(float(z), 2)]; h.spots = {"mac-base": s_(*C0, .0), "p-mac": s_(*Q(9.4, 1.2), .06), "p-mac-start": s_(*Q(18.6, 2.0), .06), "garden-foot": s_(*P(-9.2, .9), .0), "garden-top": s_(*P(-.4, .9), .0), "garden-path": s_(*P(20, -.3), .0)}
    [h.W.lines.append([round(a[0], 2), round(a[1], 2), round(math.atan2(-(b[1] - a[1]), b[0] - a[0]), 3), round(math.dist(a, b), 1)]) for a, b in ((P(2, .2), P(43, -1.2)), (P(3, 13.6), P(20, 13.8)), (P(4, -14.2), P(21, -14.4)), ((533, 53.4), (562, 55.6)), ((519.4, 88.5), (512.6, 100.4)), ((545, 90.4), (556.6, 78.6)))]
