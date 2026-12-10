"""소래포구 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진을 보고 모양을 맞춘 어림 모형이에요(실제 거리·크기와 다를 수 있어요).
- 바다와 이어진 갯골(가운데 물길, 양쪽 갯벌, 돌 호안)과 물 위에 뜬 부잔교·건널다리
- 소래철교: 콘크리트 교각 위 좁은 다리, 붉은 난간, 바닥에 남은 협궤 철길
- 북쪽: 소래역사관과 수인선 협궤 증기기관차·객차, 파란 지붕 어시장(좌판·꽃게·상인), 노점, 화물차
- 남쪽(월곶 쪽): 횟집 거리(수족관·차양·간판)
- 동쪽: 소래습지생태공원 — 네모난 염전, 소금 더미, 소금창고, 팔각 나무 풍차 3개, 갈대·칠면초
움직이는 것(sorae-movers.glb): 매어 둔 고깃배(출렁), 물길을 오가는 배 2척, 갈매기(날갯짓), 풍어기, 풍차 날개.
좌표: x = 동쪽(물길 방향), z = 남쪽, 미터. 물높이 WY.
사용: python make_walk_sorae.py ../assets/walk/sorae.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, mix, save_parts
from figures import standing_person, seated_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR, HAIR_STYLES
from walkkit import (add_walkers, car, Rand, shade, tint, ground_rect, skirt, railing, tree, reeds, lamp, bench, crowd_person, buoy, tire,
                     crab_trap, net_pile, water_wheel, water_wheel_frame, salt_cart, fishing_boat, gull_body, gull_wing, windmill_tower, windmill_sails, track,
                     steam_loco, passenger_car, market_stall, fish, crab, basin, truck, place, scaled, cloth_flag, blob, street_row, soft_quad)

rnd = Rand(7)
m = Mesh()
PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

WY = -1.0                     # 물높이
X0, X1, ZN, ZS = -200.0, 240.0, -75.0, 60.0
ZNE = -96.0                   # 동쪽(염전) 북쪽 끝
LAND = 0.1
def zc(x): return 5.0 * np.sin(x / 110.0)          # 갯골 가운데 줄
HW, MUD, QUAY = 15.0, 20.0, 23.0                   # 물 · 갯벌 · 호안 끝 (가운데에서 떨어진 거리)
XA, XB = -460.0, 500.0                             # 물길은 모형 밖까지 이어져요 (바다·습지 쪽)
XS = np.arange(XA, XB + 0.01, 4.0)
C = {k: hexcol(v) for k, v in dict(
    deep="#4b88a1", water="#5793a9", mud="#6f604f", mud2="#7b6b58", mudwet="#5e5244", stone="#9a958a", stone2="#8b867c",
    coping="#c9c3b6", pave="#c7bca6", pave2="#bcb19b", asphalt="#7d8085", line="#f2f0ea", plaza="#c2b8a5", plaza2="#b7ad99",
    grass="#8cb865", grass2="#7fac5a", earth="#b9a67e", dike="#a89470", brine="#9cc0cc", rail="#2e64a8", red="#b8322a",
    concrete="#b8b5ad", concrete2="#a8a59d", plank="#8a6a4c", plank2="#7a5c40", float="#2b4f7a", reed="#c9b46a",
    chil="#b23a3a", chil2="#8f2f3a").items()}

def strip(fa, fb, y, col, col2=None, xa=X0, xb=X1, nz=1, ya=None, yb=None):
    """x 를 따라 z = fa(x) ~ fb(x) 사이 띠. nz 칸으로 나눠요 (col2 가 있으면 부드럽게 섞음). ya/yb 로 양쪽 높이를 따로 줄 수 있어요."""
    xs = XS[(XS >= xa - 1e-6) & (XS <= xb + 1e-6)]
    if xs[0] > xa + 1e-6: xs = np.insert(xs, 0, xa)
    if xs[-1] < xb - 1e-6: xs = np.append(xs, xb)
    y0 = y if ya is None else ya; y1 = y if yb is None else yb
    for i in range(len(xs) - 1):
        xA, xB = xs[i], xs[i + 1]
        for j in range(nz):
            t0, t1 = j / nz, (j + 1) / nz
            zA0, zA1 = fa(xA) + (fb(xA) - fa(xA)) * t0, fa(xA) + (fb(xA) - fa(xA)) * t1
            zB0, zB1 = fa(xB) + (fb(xB) - fa(xB)) * t0, fa(xB) + (fb(xB) - fa(xB)) * t1
            yy0, yy1 = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
            Q = ((xA, yy0, zA0), (xB, yy0, zB0), (xB, yy1, zB1), (xA, yy1, zA1))
            if col2 is None: m.quad(*Q, col)
            else: soft_quad(m, *Q, col, col2, 2.0)                 # 바둑판 대신 부드러운 얼룩
N = lambda off: (lambda x: zc(x) - off)            # 북쪽 (가운데에서 off)
S = lambda off: (lambda x: zc(x) + off)            # 남쪽
K = lambda z: (lambda x: z)                        # 고정 z

# ── 갯골: 물 · 갯벌 · 돌 호안 ─────────────────────────────────────────
strip(N(8), S(8), WY, C["deep"], xa=XA, xb=XB)
for s, F in ((-1, N), (1, S)):
    strip(F(8), F(HW + 1), WY, C["water"], xa=XA, xb=XB)
    strip(F(HW), F(MUD), None, C["mud"], C["mud2"], ya=WY - 0.05, yb=-0.62, nz=2, xa=XA, xb=XB)
    strip(F(MUD), F(QUAY), None, C["stone"], C["stone2"], ya=-0.62, yb=LAND, nz=3, xa=XA, xb=XB)
    strip(F(QUAY), F(QUAY + 0.5), LAND + 0.18, C["coping"], xa=XA, xb=XB)    # 갓돌
    strip(F(QUAY), F(QUAY), None, C["coping"], ya=LAND, yb=LAND + 0.18, xa=XA, xb=XB)  # 갓돌 옆면
# 갯벌 위 물골과 젖은 자리, 칠면초(붉은 풀) 무더기
for _ in range(70):
    x = rnd.u(X0 + 5, X1 - 5); s = rnd.pick([-1, 1]); off = rnd.u(HW + 0.6, MUD - 0.8)
    z = zc(x) + s * off; y = WY - 0.05 + (off - HW) / (MUD - HW) * 0.43 + 0.02
    col = C["mudwet"] if x < 100 else rnd.pick([C["chil"], C["chil2"], C["mudwet"]])
    ellipsoid(m, (x, y, z), (rnd.u(0.8, 2.2), 0.03, rnd.u(0.4, 1.0)), rnd.u(0, 3), col, n=8, k=4)
for _ in range(26):                                                          # 갯벌에 꽂힌 말뚝
    x = rnd.u(X0 + 5, X1 - 5); s = rnd.pick([-1, 1]); z = zc(x) + s * rnd.u(HW - 0.5, MUD - 1)
    m.cyl((x, z), 0.12, 0.1, WY - 0.3, WY + rnd.u(0.8, 1.6), hexcol("#5a4a3a"), seg=6)

# 물길 끝 단면 막기 (안개 속 멀리)
for x in (XA, XB):
    prof = [(zc(x) - QUAY - 0.5, LAND), (zc(x) - QUAY, LAND), (zc(x) - MUD, -0.62), (zc(x) - HW, WY - 0.05)]
    prof2 = [(zc(x) + HW, WY - 0.05), (zc(x) + MUD, -0.62), (zc(x) + QUAY, LAND), (zc(x) + QUAY + 0.5, LAND)]
    for pr in (prof, prof2):
        for (za, ya), (zb, yb) in zip(pr[:-1], pr[1:]):
            m.quad((x, ya, za), (x, yb, zb), (x, WY - 0.05, zb), (x, WY - 0.05, za), C["stone2"])

# ── 북쪽 땅: 산책로 · 도로 · 광장 (서쪽~철교 너머 105m) ───────────────────────
XE = 105.0
# 찻길은 모형 밖 멀리까지 이어져요(차가 먼 곳에서 자연스럽게 사라지게)
strip(N(QUAY + 0.5), N(31), LAND, C["pave"], C["pave2"], xa=XA, xb=XB, nz=2)
strip(N(31), N(39), LAND, C["asphalt"], xa=XA, xb=XB)
strip(N(39), N(42), LAND, C["pave"], C["pave2"], xa=XA, xb=X0)
strip(N(39), N(42), LAND, C["pave"], C["pave2"], xa=X1, xb=XB)
strip(N(39), K(ZN), LAND, C["plaza"], C["plaza2"], xa=X0, xb=XE, nz=8)
for x in np.arange(XA + 2, XB - 2, 6.0):                                     # 도로 가운데 선
    m.box((x, LAND, zc(x) - 35), (3.0, 0.02, 0.15), C["line"], yaw=-np.arctan(5 / 110 * np.cos(x / 110)))
# 도로 가 경계석
for off in (31, 39):
    strip(N(off - 0.12), N(off + 0.12), LAND + 0.12, C["coping"], xa=XA, xb=XB)

# ── 남쪽 땅: 산책로 · 횟집 거리 · 공원 · 갈대밭 ───────────────────────────
strip(S(QUAY + 0.5), S(31), LAND, C["pave"], C["pave2"], xa=XA, xb=XB, nz=2)
# 모형 밖 길가: 서쪽은 논현동(북)·월곶(남) 상가 건물, 동쪽은 소래습지(갈대밭)
TH = lambda x: -np.arctan(5.0 / 110.0 * np.cos(x / 110.0))
street_row(m, rnd, lambda t: (t, zc(t) - 43.5), XA + 10, X0 - 6, TH, floors=(2, 6), gap=(0.0, 3.0))
street_row(m, rnd, lambda t: (t, zc(t) + 33.5), XA + 10, X0 - 6, lambda t: TH(t) + np.pi, floors=(2, 5), gap=(0.0, 4.0))
for x in np.arange(XA + 20, X0 - 8, 26.0):
    lamp(m, x, zc(x) - 24.6, y=LAND); lamp(m, x + 13, zc(x + 13) + 24.6, y=LAND)
for x in np.arange(X1 + 6, XB - 6, 5.0):
    for v in (-1, 1):
        if rnd.chance(0.7): reeds(m, x + rnd.u(-2, 2), zc(x) + (rnd.u(33, 50) if v > 0 else -rnd.u(43.5, 62)), rnd, n=rnd.i(5) + 6, y=LAND - 0.02, h=rnd.u(1.1, 1.7))
strip(S(31), K(ZS), LAND, C["plaza"], C["plaza2"], xa=X0, xb=30, nz=7)
strip(S(31), K(ZS), LAND, C["grass"], C["grass2"], xa=30, xb=XE, nz=6)
strip(S(31), K(ZS), LAND, C["earth"], xa=XE, xb=X1, nz=6)

# ── 동쪽 북쪽 땅: 소래염전 (네모 염전 · 둑 · 소금창고 · 풍차) ───────────────────
# 찻길 건너: 인도, 나무·갈대 띠, 낮은 나무 울타리(입구만 열림) 뒤로 염전이 있어요
DZ = -21.0                                                                   # 염전을 찻길에서 물린 거리
strip(N(39), N(42), LAND, C["pave"], C["pave2"], xa=XE, xb=X1, nz=1)
strip(N(42), K(-27.0 + DZ), LAND, C["grass"], C["grass2"], xa=XE, xb=X1, nz=3)
ENT = 150.0                                                                  # 염전 들어가는 길
ground_rect(m, ENT - 1.6, ENT + 1.6, -27.0 + DZ, zc(ENT) - 42.0, LAND + 0.01, C["earth"])
for xa_, xb_ in ((XE + 1, ENT - 2.2), (ENT + 2.2, X1 - 1)):
    pts = [(x, zc(x) - 47.0) for x in np.arange(xa_, xb_ + 0.01, 2.5)]
    railing(m, pts, LAND, 0.9, hexcol("#7a5c40"), post=2.5, w=0.09, bars=2)
for v in (-1, 1): m.box((ENT + v * 2.2, LAND, zc(ENT) - 47.0), (0.3, 1.6, 0.3), hexcol("#6b4f37"))
for v in (-1, 1): m.box((ENT - 4.6 + v * 1.1, LAND, zc(ENT) - 46.2), (0.14, 2.0, 0.14), hexcol("#6b4f37"))
m.box((ENT - 4.6, LAND + 1.0, zc(ENT) - 46.12), (2.5, 1.0, 0.1), hexcol("#4e6b3a"), top=hexcol("#6b4f37"))   # 생태공원 안내판
for k in range(3): m.box((ENT - 5.4 + k * 0.8, LAND + 1.55 - k * 0.0, zc(ENT) - 46.05), (0.55, 0.1, 0.03), hexcol("#f2efe6"))
for x in np.arange(XE + 6, X1 - 4, 13.0):                                       # 길가 나무
    if abs(x - ENT) < 6: continue
    tree(m, x, zc(x) - 44.5, rnd, y=LAND)
for _ in range(50):
    x = rnd.u(XE + 2, X1 - 2)
    if abs(x - ENT) < 4: continue
    reeds(m, x, zc(x) - rnd.u(43.2, 46.4), rnd, n=rnd.i(4) + 4, y=LAND, h=rnd.u(0.9, 1.4))
PX = np.linspace(108, 236, 11); PZ = np.array([-55.0, -45.5, -36.0, -27.0]) + DZ
DK = 0.7                                                                     # 둑 반폭
ground_rect(m, XE, PX[0] - 0 + DK, PZ[0], PZ[-1], LAND, C["dike"])
ground_rect(m, PX[-1] - DK, X1, PZ[0], PZ[-1], LAND, C["dike"])
for i in range(len(PX) - 1):
    xa, xb = PX[i] + DK, PX[i + 1] - DK
    if i < len(PX) - 2: ground_rect(m, xb, PX[i + 1] + DK, PZ[0], PZ[-1], LAND, C["dike"])
    for j in range(len(PZ) - 1):
        za, zb = PZ[j] + (0 if j == 0 else DK), PZ[j + 1] - (0 if j == len(PZ) - 2 else DK)
        if j > 0: ground_rect(m, xa, xb, PZ[j] - DK, PZ[j] + DK, LAND, C["dike"])
        salty = (i + j) % 3 == 0
        if salty:                                                            # 결정지: 검은 타일 바닥에 얕은 물, 하얀 소금 알갱이
            ground_rect(m, xa, xb, za, zb, -0.05, hexcol("#5d6b72"), hexcol("#4e5b62"), step=1.0)
            for _ in range(36):
                cx, cz = rnd.u(xa + 0.3, xb - 0.3), rnd.u(za + 0.3, zb - 0.3); e = rnd.u(0.08, 0.2)
                m.box((cx, -0.05, cz), (e, 0.03, e * rnd.u(0.6, 1.4)), hexcol("#f4f4f0"), yaw=rnd.u(0, 3))
        else:                                                                # 증발지: 바닷물이 마르는 흙바닥
            ground_rect(m, xa, xb, za, zb, -0.05, C["brine"], hexcol("#a9c4c9"), step=2.0)
        for a, b in (((xa, za), (xb, za)), ((xb, za), (xb, zb)), ((xb, zb), (xa, zb)), ((xa, zb), (xa, za))):
            skirt(m, [a, b], LAND, -0.05, hexcol("#7e6c52"))
        if salty:                                                            # 모아 놓은 소금 더미
            for k in range(rnd.i(3) + 2):
                sx, sz = rnd.u(xa + 1.5, xb - 1.5), rnd.u(za + 1.2, zb - 1.2); r = rnd.u(0.5, 0.9)
                lathe(m, sx, sz, [(r, -0.05), (r * 0.7, -0.05 + r * 0.45), (0.05, -0.05 + r * 0.8)], hexcol("#f6f6f2"), seg=10)
ground_rect(m, XE, X1, ZNE, PZ[0], LAND, C["grass"], C["grass2"], step=5.0)
ground_rect(m, PX[0] - DK, PX[-1] + DK, PZ[-1], PZ[-1] + 1.2, LAND, C["dike"])   # 염전 앞 둑길
strip(K(-55.0 + DZ), K(-58.0 + DZ), LAND + 0.01, C["earth"], xa=XE, xb=X1)  # 풍차 길

def salt_shed(x, z, L=18.0, D=8.0):
    """소금창고: 비바람에 바랜 검은 나무 판자벽, 낮고 긴 박공지붕, 작은 문."""
    wood, wood2, roof = hexcol("#5a4a3d"), hexcol("#6a584a"), hexcol("#4b4f55")
    m.box((x, LAND, z), (L, 3.0, D), wood)
    for k in range(int(L / 0.45)):                                           # 세로 판자 줄
        u = -L / 2 + 0.2 + k * 0.45
        for v in (-1, 1): m.box((x + u, LAND, z + v * (D / 2 + 0.02)), (0.2, 3.0, 0.04), wood2 if k % 2 else shade(wood, 0.1))
    for v in (-1, 1):
        m.quad((x - L / 2 - 0.4, LAND + 3.0, z + v * (D / 2 + 0.6)), (x + L / 2 + 0.4, LAND + 3.0, z + v * (D / 2 + 0.6)),
               (x + L / 2 + 0.4, LAND + 5.0, z), (x - L / 2 - 0.4, LAND + 5.0, z), roof)
    for u in (-1, 1):                                                        # 박공 벽
        m.tri((x + u * L / 2, LAND + 3.0, z - D / 2), (x + u * L / 2, LAND + 3.0, z + D / 2), (x + u * L / 2, LAND + 4.9, z), wood2)
    m.box((x - 3, LAND, z + D / 2 + 0.05), (1.6, 2.2, 0.06), hexcol("#3a2e25"))
    m.box((x + 4, LAND, z + D / 2 + 0.05), (1.6, 2.2, 0.06), hexcol("#3a2e25"))
    for k in range(4):                                                       # 소금 가마니 / 수레
        m.box((x - 7 + k * 0.9, LAND, z + D / 2 + 0.9), (0.8, 0.5, 0.6), hexcol("#e9e3d2"))
    m.box((x + 6.5, LAND + 0.4, z + D / 2 + 1.4), (1.6, 0.35, 0.9), hexcol("#7a5c40"))
    for v in (-1, 1): m.cyl((x + 6.0, z + D / 2 + 1.4 + v * 0.5), 0.35, 0.35, LAND + 0.35, LAND + 0.38, hexcol("#2a2a2a"), seg=10)
salt_shed(150, -67 + DZ); salt_shed(198, -67 + DZ)

WINDMILLS = [(125.0, -66.0 + DZ), (174.0, -66.5 + DZ), (222.0, -66.0 + DZ)]
SAIL = build(windmill_sails, 6.0)
for k, (x, z) in enumerate(WINDMILLS):
    windmill_tower(m, x, LAND, z, -np.pi / 2, h=9.0)
    hub = (x, LAND + 7.9, z + 2.6)
    m.beam((x, hub[1], z + 0.8), hub, 0.3, 0.3, hexcol("#3a2a20"))
    PARTS.append((f"sail{k}", "sail", SAIL, hub, -np.pi / 2, {"kind": "spin", "speed": 0.5 + 0.12 * k, "phase": k * 0.7}))

# 염전 일꾼 (대파로 소금을 모으는 사람)
def salt_worker(x, z, yaw):
    standing_person(m, x, -0.05, z, yaw, hexcol("#e9e5d8"), hexcol("#4a4e69"), skin=SKIN[2], hair=HAIR[0], pose=0,
                    sleeve="long", boots=hexcol("#2f2f35"), cap=hexcol("#f2efe6"))
    R = frame(x, z, yaw)
    a, b = R(0.45, 0.2), R(1.6, 0.0); m.beam((a[0], 0.9, a[1]), (b[0], -0.02, b[1]), 0.05, 0.05, hexcol("#8a6a4c"))
    c1, c2 = R(1.6, -0.5), R(1.6, 0.5); m.beam((c1[0], 0.0, c1[1]), (c2[0], 0.0, c2[1]), 0.08, 0.12, hexcol("#8a6a4c"))
salt_worker(140, -40.5 + DZ, 0.4); salt_worker(185, -31 + DZ, 2.6); salt_worker(208, -50 + DZ, -0.8)
# 나무 수차(돌아가요)와 그 위에서 날개를 밟는 사람, 둑 위 소금 수레
WHEEL = build(water_wheel)
for k, (x, z) in enumerate(((PX[3] + 5.0, PZ[1]), (PX[7] + 4.0, PZ[2]))):
    water_wheel_frame(m, x, LAND, z, 0.0)
    PARTS.append((f"wheel{k}", "wheel", WHEEL, (x, LAND + 1.32, z), 0.0, {"kind": "spin", "speed": -0.9, "phase": k}))
    standing_person(m, x, LAND + 2.32, z - 0.3, np.pi / 2, hexcol("#e9e5d8"), hexcol("#4a4e69"), skin=SKIN[1], hair=HAIR[0], pose=0,
                    sleeve="long", cap=hexcol("#f2efe6"))
for x, z, yaw, full in ((PX[2], -50.0 + DZ, np.pi / 2, True), (PX[5], -31.5 + DZ, -np.pi / 2, True), (PX[8] + 3.0, PZ[1], 0.2, False)):
    salt_cart(m, x, LAND, z, yaw, full)

# 갈대 · 칠면초 (동쪽)
for _ in range(120):
    x = rnd.u(XE + 2, X1 - 2)
    if rnd.chance(0.5):
        z = rnd.u(zc(x) + 32, ZS - 2)
    else:
        z = rnd.u(ZNE + 2, -59 + DZ)
        if any(np.hypot(x - a, z - b) < 4.5 for a, b in WINDMILLS) or any(abs(x - sx) < 11 and abs(z - (-67 + DZ)) < 6 for sx in (150, 198)): continue
    reeds(m, x, z, rnd, n=rnd.i(5) + 6, y=LAND, h=rnd.u(1.1, 1.7))
for _ in range(40):
    x = rnd.u(XE + 2, X1 - 2); z = rnd.u(zc(x) + 31, ZS - 2)
    ellipsoid(m, (x, LAND, z), (rnd.u(0.6, 1.4), 0.12, rnd.u(0.5, 1.0)), rnd.u(0, 3), rnd.pick([C["chil"], C["chil2"]]), n=8, k=4)
# 갈대밭 나무 데크길 (남쪽)
DW = 2.2; dz0 = zc(140) + 31
for (xa, za), (xb, zb) in (((XE + 6, zc(XE + 6) + 33), (160, 44)), ((160, 44), (225, 40))):
    d = np.array([xb - xa, zb - za]); L = np.hypot(*d); u = d / L; yaw = -np.arctan2(u[1], u[0])
    for k in range(int(L / 0.5)):
        c = np.array([xa, za]) + u * (k + 0.5) * 0.5
        m.box((c[0], LAND, c[1]), (0.46, 0.3, DW), C["plank"] if k % 2 else C["plank2"], yaw=yaw)
    nrm = np.array([-u[1], u[0]])
    for s in (-1, 1):
        a = np.array([xa, za]) + nrm * s * DW / 2; b = np.array([xb, zb]) + nrm * s * DW / 2
        railing(m, [tuple(a), tuple(b)], LAND + 0.3, 0.9, hexcol("#6b4f37"), post=2.0, w=0.08, bars=2)

# ── 소래철교 ───────────────────────────────────────────────────────
BX = 40.0; BZ = zc(BX); DECK = 2.6; BW = 3.0
za, zb = BZ - QUAY, BZ + QUAY
m.box((BX, DECK - 0.25, BZ), (BW, 0.25, zb - za), C["concrete"])                     # 바닥판
for k in range(int((zb - za) / 0.5)):                                                # 나무 바닥
    z = za + 0.25 + k * 0.5; m.box((BX, DECK, z), (BW - 0.2, 0.04, 0.44), C["plank"] if k % 2 else C["plank2"])
for v in (-0.381, 0.381):                                                           # 협궤 레일 자국
    m.box((BX + v, DECK + 0.04, BZ), (0.07, 0.05, zb - za), hexcol("#6d6f73"))
for v in (-1, 1):                                                                   # 붉은 철 거더·난간
    m.box((BX + v * (BW / 2 - 0.05), DECK - 1.05, BZ), (0.1, 0.8, zb - za), C["red"])
    m.box((BX + v * (BW / 2 - 0.05), DECK - 1.15, BZ), (0.4, 0.1, zb - za), C["red"])
    m.box((BX + v * (BW / 2 - 0.05), DECK - 0.3, BZ), (0.4, 0.1, zb - za), C["red"])
    railing(m, [(BX + v * (BW / 2 - 0.08), za), (BX + v * (BW / 2 - 0.08), zb)], DECK, 1.15, C["red"], post=1.0, w=0.06, bars=3)
for k in range(-2, 3):                                                              # 교각: 둥근 기둥 두 개 + 머리보
    z = BZ + k * 9.2; base = WY - 0.4 if abs(k) < 2 else -0.9
    for v in (-1, 1): m.cyl((BX + v * 1.0, z), 0.42, 0.42, base, DECK - 1.15, C["concrete2"], seg=10)
    m.box((BX, DECK - 1.75, z), (BW + 0.6, 0.6, 1.0), C["concrete"])
    m.cyl((BX, z), 1.6, 1.4, WY - 0.4, WY + 0.15, C["concrete2"], seg=10)           # 발판(물속)
def ramp(a, b, w, ya, yb, n=24):
    """a(높은 쪽 ya) → b(낮은 쪽 yb)로 내려가는 나무 비탈길: 콘크리트 옆벽과 붉은 난간."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); u = d / L; nr = np.array([-u[1], u[0]])
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        y0, y1 = ya + (yb - ya) * t0, ya + (yb - ya) * t1
        A, B = a + d * t0, a + d * t1
        P = [A - nr * w / 2, A + nr * w / 2, B + nr * w / 2, B - nr * w / 2]
        m.quad((P[0][0], y0, P[0][1]), (P[1][0], y0, P[1][1]), (P[2][0], y1, P[2][1]), (P[3][0], y1, P[3][1]), C["plank"] if k % 2 else C["plank2"])
        for sd in (-1, 1):
            PA, PB = A + nr * sd * w / 2, B + nr * sd * w / 2
            m.quad((PA[0], y0, PA[1]), (PB[0], y1, PB[1]), (PB[0], LAND, PB[1]), (PA[0], LAND, PA[1]), C["concrete"])
    for sd in (-1, 1):
        for k in range(0, n, 4):
            t0, t1 = k / n, min(1, (k + 4) / n)
            PA, PB = a + d * t0 + nr * sd * (w / 2 - 0.08), a + d * t1 + nr * sd * (w / 2 - 0.08)
            y0, y1 = ya + (yb - ya) * t0, ya + (yb - ya) * t1
            for hh in (1.15, 0.6): m.beam((PA[0], y0 + hh, PA[1]), (PB[0], y1 + hh, PB[1]), 0.06, 0.06, C["red"])
            m.beam((PA[0], y0, PA[1]), (PA[0], y0 + 1.15, PA[1]), 0.07, 0.07, C["red"])
        PE = b + nr * sd * (w / 2 - 0.08); m.beam((PE[0], yb, PE[1]), (PE[0], yb + 1.15, PE[1]), 0.07, 0.07, C["red"])
# 남쪽: 곧게 내려가는 비탈길 (뒤는 공원 풀밭)
ramp((BX, zb), (BX, zb + 12.0), BW, DECK, LAND)
# 북쪽: 물가 계단참에서 동쪽으로 꺾어 산책로를 따라 내려가요 (찻길까지 나오지 않게)
LD = 3.2
m.box((BX, LAND, za - LD / 2), (BW, DECK - LAND, LD), C["concrete2"], top=C["plank"])
railing(m, [(BX - BW / 2 + 0.08, za), (BX - BW / 2 + 0.08, za - LD + 0.08), (BX + BW / 2, za - LD + 0.08)], DECK, 1.15, C["red"], post=1.0, w=0.06, bars=3)
ramp((BX + BW / 2, za - LD / 2), (BX + BW / 2 + 15.0, zc(BX + BW / 2 + 15.0) - QUAY - LD / 2 - 0.35), LD, DECK, LAND, n=30)
# 다리 위 표지판 기둥
m.box((BX - 3.4, LAND, za - 5.0), (0.12, 2.2, 0.12), hexcol("#3b4148")); m.box((BX - 3.4, LAND + 1.6, za - 5.0), (1.4, 0.8, 0.08), hexcol("#2f5f8f"))

# ── 호안 난간 (건널다리 자리는 비움) ─────────────────────────────────────
PONTOONS = [(-150.0, -1), (-100.0, -1), (-40.0, -1), (80.0, -1), (-120.0, 1), (-10.0, 1)]
def quay_rail(s, xa, xb, gaps):
    xs = np.arange(xa, xb + 0.01, 3.0); seg = []
    for x in xs:
        if any(abs(x - g) < 1.6 for g in gaps):
            if len(seg) > 1: railing(m, seg, LAND + 0.18, 1.0, C["rail"], post=3.0, w=0.06)
            seg = []
        else: seg.append((x, zc(x) + s * (QUAY + 0.25)))
    if len(seg) > 1: railing(m, seg, LAND + 0.18, 1.0, C["rail"], post=3.0, w=0.06)
quay_rail(-1, X0 + 1, X1 - 1, [p for p, s in PONTOONS if s == -1] + list(np.arange(BX - 1.5, BX + 15.1, 1.5)))   # 북쪽 비탈길 자리는 비움
railing(m, [(x, zc(x) - QUAY - 0.25) for x in np.arange(BX + 16.6, BX + 19.01, 0.6)], LAND + 0.18, 1.0, C["rail"], post=2.4, w=0.06)   # 비탈길 끝 ~ 난간 잇기
quay_rail(1, X0 + 1, X1 - 1, [p for p, s in PONTOONS if s == 1] + [BX - 1.5, BX, BX + 1.5])

# ── 부잔교(물 위에 뜬 다리)와 건널다리 ──────────────────────────────────
PY = -0.45; POFF = 13.0; PL, PD = 16.0, 3.6
FLAG = build(cloth_flag, 2.4, 1.5, [hexcol(c) for c in ("#e63946", "#f2c230", "#2a9d8f", "#3f6fb5", "#f4f4f0")])
for k, (px, s) in enumerate(PONTOONS):
    pz = zc(px) + s * POFF
    m.box((px, PY - 0.35, pz), (PL, 0.35, PD), hexcol("#c9c6be"), top=hexcol("#d6d2c8"))
    for u in np.linspace(-PL / 2 + 1.5, PL / 2 - 1.5, 5):                       # 부력통
        for v in (-1, 1): m.cyl((px + u, pz + v * 1.0), 0.55, 0.55, WY - 0.3, PY - 0.35, C["float"], seg=8)
    for u in np.linspace(-PL / 2 + 1, PL / 2 - 1, 4):                           # 계선주·타이어
        m.cyl((px + u, pz - s * (PD / 2 - 0.3)), 0.12, 0.15, PY, PY + 0.35, hexcol("#3a3a40"), seg=8)
        tire(m, (px + u, PY - 0.3, pz - s * (PD / 2 + 0.1)), (1, 0, 0), (0, 1, 0), r=0.3, tube_r=0.1)
    railing(m, [(px - PL / 2, pz + s * (PD / 2 - 0.1)), (px - 0.9, pz + s * (PD / 2 - 0.1))], PY, 1.0, C["rail"])
    railing(m, [(px + 0.9, pz + s * (PD / 2 - 0.1)), (px + PL / 2, pz + s * (PD / 2 - 0.1))], PY, 1.0, C["rail"])
    for u in (-PL / 2 + 0.1, PL / 2 - 0.1): railing(m, [(px + u, pz - PD / 2 + 0.1), (px + u, pz + PD / 2 - 0.1)], PY, 1.0, C["rail"])
    # 건널다리: 호안 끝(LAND)에서 부잔교(PY)로
    q0, q1 = zc(px) + s * (QUAY + 0.5), pz + s * (PD / 2 - 0.05)
    for j in range(12):
        t0, t1 = j / 12, (j + 1) / 12
        m.quad((px - 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t0, q0 + (q1 - q0) * t0), (px + 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t0, q0 + (q1 - q0) * t0),
               (px + 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t1, q0 + (q1 - q0) * t1), (px - 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t1, q0 + (q1 - q0) * t1),
               hexcol("#9aa1a8") if j % 2 else hexcol("#8d949b"))
    for v in (-1, 1):
        a, b = (px + v * 0.75, LAND + 0.18, q0), (px + v * 0.75, PY, q1)
        for hh in (1.0, 0.5): m.beam((a[0], a[1] + hh, a[2]), (b[0], b[1] + hh, b[2]), 0.06, 0.06, C["rail"])
        for t in np.linspace(0, 1, 5): m.beam((a[0], a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t), (a[0], a[1] + (b[1] - a[1]) * t + 1.0, a[2] + (b[2] - a[2]) * t), 0.06, 0.06, C["rail"])
    # 부잔교 위 물건: 통발 더미, 부표, 그물
    for j in range(3): crab_trap(m, px - 5 + j * 0.7, PY, pz + s * 0.6, 0.0, hexcol("#3d8a4a") if j % 2 else hexcol("#e07a2a"))
    net_pile(m, px + 4.5, PY, pz + s * 0.4, hexcol("#3d8a4a"), r=0.9)
    for j in range(4): buoy(m, px + 6 + (j % 2) * 0.6, PY, pz - s * 0.3 + (j // 2) * 0.6 * s, hexcol("#f06a2a") if j % 2 else hexcol("#f2f2ee"))
    # 풍어기 깃대
    fx, fz = px - PL / 2 + 0.6, pz + s * (PD / 2 - 0.5)
    m.cyl((fx, fz), 0.06, 0.05, PY, PY + 5.0, hexcol("#d9d9d4"), seg=6)
    PARTS.append((f"flag{k}", "flag", FLAG, (fx, PY + 4.9, fz), rnd.u(-0.6, 0.6) + (np.pi if s > 0 else 0), {"kind": "flag", "len": 2.4, "phase": k * 1.3}))

# ── 고깃배 ─────────────────────────────────────────────────────────
STRIPES = ["#2c5fa8", "#1f7a5a", "#b8322a", "#2c5fa8", "#d98a1f"]
BOATS = {}
def boat_variant(key, stripe, people=()):
    def draw(mm):
        fishing_boat(mm, 0.0, stripe=hexcol(stripe), rnd=rnd)
        for (u, v, yaw, shirt, pose) in people:
            standing_person(mm, u, 0.95, v, yaw, hexcol(shirt), hexcol("#3a3f4a"), skin=SKIN[2], hair=HAIR[0], pose=pose,
                            sleeve="long", boots=hexcol("#e8c23a"), apron=hexcol("#f06a2a"), cap=hexcol("#2f2f35"))
    BOATS[key] = build(draw); return BOATS[key]
for k, st in enumerate(STRIPES): boat_variant(f"boat{k}", st)
boat_variant("boatman", "#2c5fa8", [(0.9, 0.3, 2.6, "#e9e5d8", 0)])
boat_variant("cruiser", "#b8322a", [(-0.4, 0.5, 0.2, "#3f6fb5", 1)])
boat_variant("cruiser2", "#1f7a5a", [(0.8, -0.3, -0.3, "#e07a5f", 0)])
# 부잔교 옆에 매어 둔 배 (출렁)
n = 0
for px, s in PONTOONS:
    for du in (-5.2, 5.4):
        x = px + du; z = zc(x) + s * 9.6; yaw = 0.0 if (n % 2) else np.pi
        key = "boatman" if n % 5 == 2 else f"boat{n % len(STRIPES)}"
        PARTS.append((f"moored{n}", key, BOATS[key], (x, WY, z), yaw + rnd.u(-0.05, 0.05), {"kind": "bob", "phase": n * 0.9})); n += 1
# 물이 빠진 갯벌에 기우뚱 앉은 배 (멈춰 있음)
for x, s, yaw, roll in ((-175, -1, 0.3, 0.12), (-70, 1, 2.9, -0.1), (10, -1, -0.2, 0.09), (130, 1, 0.4, -0.13), (175, -1, 3.3, 0.11), (205, 1, -0.3, 0.1)):
    off = 17.0; z = zc(x) + s * off; ymud = WY - 0.05 + (off - HW) / (MUD - HW) * 0.43
    place(m, BOATS[f"boat{rnd.i(len(STRIPES))}"], x, ymud + 0.55, z, yaw, roll=roll)
# 물길을 오가는 배 (철교 서쪽 · 동쪽 따로)
PARTS.append(("cruise0", "cruiser", BOATS["cruiser"], (X0 + 6, WY, 0.0), 0.0, {"kind": "cruise", "len": 196.0, "speed": 2.4, "phase": 0.2}))
PARTS.append(("cruise1", "cruiser2", BOATS["cruiser2"], (X1 - 8, WY, zc(X1 - 8) + 0.5), np.pi, {"kind": "cruise", "len": 172.0, "speed": 2.0, "phase": 0.9}))

# ── 갈매기 ─────────────────────────────────────────────────────────
GB = scaled(build(gull_body), 1.4); GW = {s: scaled(build(gull_wing, s), 1.4) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(-120, 0, 14, 9), (-40, 6, 10, 7), (30, -10, 16, 11), (-160, 10, 9, 6), (150, -20, 18, 12), (90, 8, 12, 8)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, LAND, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": 0.28 + 0.04 * (k % 3), "phase": k * 0.37}))
    for s in (-1, 1):
        PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, LAND, z), 0.0,
                      {"kind": "flap", "boat": f"gull{k}", "pivot": [0.03, 0.06, 0.1 * s], "phase": k + (np.pi if s < 0 else 0)}))
def sitting_gull(x, y, z, yaw):
    g = Mesh(); gull_body(g); ellipsoid(g, (-0.05, 0.06, 0), (0.25, 0.06, 0.12), 0, hexcol("#a9b2ba"), n=8, k=5)
    g.beam((0.02, -0.1, 0.04), (0.02, -0.25, 0.04), 0.025, 0.025, hexcol("#f2c230")); g.beam((0.02, -0.1, -0.04), (0.02, -0.25, -0.04), 0.025, 0.025, hexcol("#f2c230"))
    place(m, g, x, y + 0.25 * 1.3, z, yaw, scale=1.3)

# ── 북쪽: 소래역사관과 협궤열차 ───────────────────────────────────────
def building(x, z, w, d, floors, wall, trim, yaw=0.0, glass=None, roof=None, sign=None, fh=3.2):
    R = frame(x, z, yaw); H = floors * fh + 0.5
    glass = glass if glass is not None else hexcol("#7fa9bd"); roof = roof if roof is not None else shade(wall, 0.25)
    m.box((x, LAND, z), (w, H, d), wall, yaw=yaw, top=roof)
    for f in range(1, floors):                                                         # 층 띠
        m.box((x, LAND + f * fh - 0.1, z), (w + 0.12, 0.2, d + 0.12), trim, yaw=yaw)
    m.box((x, LAND + H, z), (w + 0.1, 0.5, d + 0.1), trim, yaw=yaw)                    # 난간벽
    m.box((x, LAND + H - 0.01, z), (w - 0.4, 0.52, d - 0.4), roof, yaw=yaw)
    for f in range(floors):                                                            # 창문 (네 면)
        y = LAND + f * fh + 0.9
        for (L, nrm, off) in ((w, (0, 1), d / 2), (w, (0, -1), d / 2), (d, (1, 0), w / 2), (d, (-1, 0), w / 2)):
            nwin = max(1, int((L - 1.0) / 2.4))
            for i in range(nwin):
                t = -L / 2 + (i + 0.5) * L / nwin
                if nrm[1] != 0: u, v, sz = t, nrm[1] * (off + 0.02), (1.3, 1.4, 0.05)
                else: u, v, sz = nrm[0] * (off + 0.02), t, (0.05, 1.4, 1.3)
                cx, cz = R(u, v)
                if f == 0 and nrm == (0, -1): continue
                m.box((cx, y, cz), sz, glass, yaw=yaw)
    return R, H

def museum():
    x, z = -136.0, -63.0
    R, H = building(x, z, 26, 16, 2, hexcol("#d9d6cf"), hexcol("#8e8a82"), glass=hexcol("#6f97ab"), fh=4.2)
    fx, fz = R(0, -8.05); m.box((fx, LAND, fz), (18, 3.6, 0.1), hexcol("#5f8aa0"))      # 1층 유리벽
    m.box((fx, LAND + 3.7, fz - 1.2), (20, 0.25, 2.6), hexcol("#8e8a82"))               # 차양
    for u in (-9.5, 9.5): m.box((fx + u, LAND, fz - 2.3), (0.3, 3.7, 0.3), hexcol("#8e8a82"))
    m.box((x - 12.5, LAND, z - 6), (5, 11.5, 5), hexcol("#a0523f"), top=hexcol("#7f3f31"))  # 붉은 벽돌 탑
    for k in range(9): m.box((x - 12.5, LAND + 0.6 + k * 1.25, z - 8.53), (4.6, 0.06, 0.06), hexcol("#8a4535"))
    m.box((x + 4, LAND + 4.9, fz - 0.06), (11, 1.2, 0.12), hexcol("#2f4f6f"))           # 간판 판
    for k in range(5): m.box((x - 0.2 + k * 2.0, LAND + 5.1, fz - 0.14), (1.4, 0.8, 0.04), hexcol("#f4f2ea"))  # 글자 자리(소래역사관)
museum()
TZ = -49.5
track(m, -148, -116, TZ, y=LAND + 0.06)
m.box((-132, LAND, TZ), (34, 0.06, 4.6), hexcol("#9b9488"))                          # 전시 자갈판
steam_loco(m, -126.5, LAND + 0.29, TZ, 0.0)
passenger_car(m, -135.6, LAND + 0.29, TZ, 0.0, L=7.2)
passenger_car(m, -143.2, LAND + 0.29, TZ, 0.0, L=7.2)
railing(m, [(-150, TZ + 2.6), (-114, TZ + 2.6)], LAND, 0.8, hexcol("#3b4148"), post=2.0)
m.box((-118, LAND, TZ + 3.4), (0.1, 1.2, 0.1), hexcol("#3b4148")); m.box((-118, LAND + 0.9, TZ + 3.4), (1.2, 0.8, 0.06), hexcol("#2f5f8f"))  # 안내판
# 옛 소래역 승강장 표지 (작은 지붕 정자)
for u in (-1, 1):
    for v in (-1, 1): m.box((-106 + u * 2, LAND, -50 + v * 1.4), (0.18, 2.6, 0.18), hexcol("#6b4f37"))
m.box((-106, LAND + 2.6, -50), (5.2, 0.2, 3.6), hexcol("#4a5a6a"))

# ── 북쪽: 파란 지붕 어시장 ───────────────────────────────────────────
HX0, HX1, HZ0, HZ1 = -92.0, -30.0, -72.0, -52.0                         # 시장 건물 (앞 = 남쪽 HZ1)
EAVE, CROWN = 6.0, 9.0
hx = (HX0 + HX1) / 2
m.box((hx, LAND, HZ0 + 0.2), (HX1 - HX0, EAVE, 0.4), hexcol("#e6e2da"))           # 뒷벽
for X in (HX0, HX1): m.box((X, LAND, (HZ0 + HZ1) / 2), (0.4, EAVE, HZ1 - HZ0), hexcol("#e6e2da"))
for k in range(12): m.box((HX0 + 3 + k * 5.2, LAND + 4.2, HZ0 + 0.42), (3.6, 1.2, 0.05), hexcol("#86aabd"))  # 높은 창
for X in np.linspace(HX0, HX1, 9):                                                   # 앞 기둥
    m.box((X, LAND, HZ1 - 0.2), (0.5, EAVE, 0.5), hexcol("#c9ccd1"))
m.box((hx, LAND + EAVE - 1.2, HZ1 - 0.2), (HX1 - HX0 + 0.4, 1.2, 0.5), hexcol("#f4f2ea"))  # 앞 간판 띠
for k in range(9): m.box((hx - 13 + k * 3.2, LAND + EAVE - 1.0, HZ1 + 0.06), (2.2, 0.8, 0.04), hexcol("#c8312c") if k % 4 else hexcol("#2f5f8f"))
arc = [(HZ0 - 0.6 + (HZ1 - HZ0 + 1.2) * (1 - np.cos(a)) / 2, EAVE + (CROWN - EAVE) * np.sin(a)) for a in np.linspace(0, np.pi, 9)]
for (za_, ya_), (zb_, yb_) in zip(arc[:-1], arc[1:]):
    for X in np.arange(HX0 - 0.6, HX1 + 0.6, 6.4):
        Xb = min(X + 6.4, HX1 + 0.6)
        m.quad((X, LAND + ya_ + 0.15, za_), (Xb, LAND + ya_ + 0.15, za_), (Xb, LAND + yb_ + 0.15, zb_), (X, LAND + yb_ + 0.15, zb_), hexcol("#3d6fae"))
        m.quad((X, LAND + ya_, za_), (Xb, LAND + ya_, za_), (Xb, LAND + yb_, zb_), (X, LAND + yb_, zb_), hexcol("#d9dde2"))
for X in (HX0, HX1):                                                                  # 지붕 끝 막이
    for (za_, ya_), (zb_, yb_) in zip(arc[:-1], arc[1:]):
        m.quad((X, LAND + EAVE, za_), (X, LAND + ya_, za_), (X, LAND + yb_, zb_), (X, LAND + EAVE, zb_), hexcol("#e6e2da"))
for X in np.linspace(HX0 + 4, HX1 - 4, 6):                                          # 천장 등
    for z in (-66, -58): m.box((X, LAND + 5.6, z), (1.6, 0.12, 0.3), hexcol("#fff6d0"))
# 좌판 두 줄 (가운데 통로)
for X in np.arange(HX0 + 3.0, HX1 - 2.5, 4.3):
    market_stall(m, X, -68.2, np.pi, rnd, y=LAND, w=4.0, d=1.5)
    market_stall(m, X, -61.0, 0.0, rnd, y=LAND, w=4.0, d=1.5)
# 상인과 손님
for k, X in enumerate(np.arange(HX0 + 3.0, HX1 - 2.5, 6.8)):
    standing_person(m, X + 0.4, LAND, -69.9, -np.pi / 2, hexcol("#f2efe6"), hexcol("#3a3f4a"), skin=SKIN[k % 3], hair=HAIR[k % 4],
                    style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol(rnd.pick(["#2f6db5", "#d9342b", "#2a9d8f"])),
                    boots=hexcol("#e8c23a") if k % 2 else hexcol("#2f2f35"), pose=k % 2)
    standing_person(m, X + 2.0, LAND, -62.6, -np.pi / 2, hexcol("#f2efe6"), hexcol("#3a3f4a"), skin=SKIN[(k + 1) % 3], hair=HAIR[(k + 2) % 4],
                    style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol(rnd.pick(["#2f6db5", "#d9342b", "#2a9d8f"])),
                    boots=hexcol("#2f2f35"), pose=1 if k % 3 == 0 else 0)
for k in range(14):
    X = rnd.u(HX0 + 2, HX1 - 2); z = rnd.pick([-65.3, -58.2]) + rnd.u(-0.4, 0.4)
    crowd_person(m, X, z, rnd.pick([np.pi / 2, -np.pi / 2]) + rnd.u(-0.4, 0.4), rnd, y=LAND)
# 시장 앞 광장: 파라솔 노점 · 통발 · 화물차
for k, X in enumerate(np.arange(-88, -32, 7.0)):
    z = -47.5
    m.cyl((X, z), 0.05, 0.05, LAND, LAND + 2.5, hexcol("#9aa1a8"), seg=6)
    col = hexcol(["#d9342b", "#2f6db5", "#f2c230", "#2a9d8f"][k % 4])
    for j in range(8):
        a0, a1 = j * np.pi / 4, (j + 1) * np.pi / 4
        m.tri((X, LAND + 2.9, z), (X + 1.8 * np.cos(a0), LAND + 2.35, z + 1.8 * np.sin(a0)), (X + 1.8 * np.cos(a1), LAND + 2.35, z + 1.8 * np.sin(a1)),
              col if j % 2 else hexcol("#f8f6ee"))
    for j in range(3):
        bx = X - 1.1 + j * 1.1; basin(m, bx, LAND, z + 0.8, hexcol("#d9342b") if j != 1 else hexcol("#2f6db5"), r=0.4, h=0.22)
        if j != 1:
            for _ in range(2): crab(m, bx + rnd.u(-0.12, 0.12), LAND + 0.1, z + 0.8 + rnd.u(-0.12, 0.12), rnd.u(0, 6))
        else:
            for _ in range(3): fish(m, bx + rnd.u(-0.1, 0.1), LAND + 0.12, z + 0.8 + rnd.u(-0.1, 0.1), rnd.u(0, 6), hexcol("#9fb0bb"), L=0.35)
    m.box((X, LAND, z - 0.6), (2.6, 0.75, 0.8), hexcol("#b9c0c6"), top=hexcol("#dfeef3"))
    for j in range(4): fish(m, X - 0.9 + j * 0.6, LAND + 0.75, z - 0.6, np.pi / 2, hexcol(rnd.pick(["#9fb0bb", "#c7cfd4", "#d9a86a"])), L=0.42)
    if k % 2 == 0:
        standing_person(m, X + 0.2, LAND, z - 1.4, -np.pi / 2, hexcol("#e9e5d8"), hexcol("#3a3f4a"), skin=SKIN[k % 3], hair=HAIR[k % 4],
                        style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol("#2f6db5"), boots=hexcol("#e8c23a"), cap=hexcol("#d9342b") if k % 4 == 0 else None)
for k, X in enumerate((-115.0, -100.0, -20.0, 0.0, 65.0)):
    truck(m, X, zc(X) - 41.6, np.pi if k % 2 else 0.0, col=hexcol("#2f6db5") if k != 3 else hexcol("#e9e9e4"), y=LAND)
for X in np.arange(-196, XE - 2, 9.0):                                                # 산책로: 통발 더미, 그물, 부표
    if any(abs(X - p) < 4 for p, s in PONTOONS if s == -1) or abs(X - BX) < 6: continue
    z = zc(X) - 29.5
    r = rnd.i(4)
    if r == 0:
        for j in range(3):
            for i in range(2 - j // 2): crab_trap(m, X + i * 0.75 + j * 0.2, LAND + (j // 2) * 0.5, z + (j % 2) * 0.62, 0.0, hexcol("#3d8a4a"))
    elif r == 1: net_pile(m, X, LAND, z, hexcol(rnd.pick(["#3d8a4a", "#e07a2a", "#2f6db5"])), r=1.0)
    elif r == 2:
        for j in range(5): buoy(m, X + (j % 3) * 0.6, LAND, z + (j // 3) * 0.6, hexcol(rnd.pick(["#f06a2a", "#f2f2ee", "#f2c230"])))
    else: bench(m, X, z, 0.0, y=LAND)
for X in np.arange(-190, XE, 18.0):                                                  # 가로등
    if BX - 4 < X < BX + 20: continue
    lamp(m, X, zc(X) - 24.6, y=LAND); lamp(m, X + 9, zc(X + 9) + 24.6, y=LAND)
for X in (-170, -60, 60): sitting_gull(X + 0.0, LAND + 1.2, zc(X) - QUAY - 0.25, 0.4)

# ── 남쪽: 횟집 거리 ─────────────────────────────────────────────────
TANK = Mesh()
TANK.box((0, 0, 0), (1.8, 1.0, 1.0), hexcol("#9cc6d8"))
WALLS = ["#f2efe6", "#e8e1d0", "#dfe7ec", "#f4e9d8", "#e9ecef", "#efe0d6"]
SIGNS = ["#c8312c", "#2f5f8f", "#e9a21f", "#1f7a5a", "#7a3b8f", "#c8312c"]
for k, X in enumerate(np.arange(-190, 22, 13.0)):
    z = zc(X) + 31.5 + 7.0; fl = 2 + (k % 3 == 0) + (k % 5 == 1)
    R, H = building(X, z, 12.0, 14.0, fl, hexcol(WALLS[k % 6]), hexcol("#8e8a82"), yaw=0.0, fh=3.4)
    fz = z - 7.05
    m.box((X, LAND, fz), (10.5, 2.9, 0.08), hexcol("#7aa3b8"))                         # 1층 유리문
    m.box((X, LAND + 3.0, fz - 0.06), (11.5, 1.1, 0.12), hexcol(SIGNS[k % 6]))          # 간판
    for j in range(4): m.box((X - 3.6 + j * 2.4, LAND + 3.2, fz - 0.14), (1.6, 0.7, 0.04), hexcol("#f8f6ee"))
    for j in range(8):                                                                # 줄무늬 차양
        u0 = -5.6 + j * 1.4
        m.quad((X + u0, LAND + 2.95, fz - 0.1), (X + u0 + 1.4, LAND + 2.95, fz - 0.1), (X + u0 + 1.4, LAND + 2.45, fz - 1.7), (X + u0, LAND + 2.45, fz - 1.7),
               hexcol(SIGNS[k % 6]) if j % 2 else hexcol("#f8f6ee"))
    for j, u in enumerate((-3.6, 3.6)):                                               # 수족관 (유리) + 받침 + 안의 물고기
        tx, tz = X + u, fz - 2.6
        m.box((tx, LAND, tz), (1.9, 0.6, 1.1), hexcol("#b9c0c6"))
        m.box((tx, LAND + 1.6, tz), (1.9, 0.08, 1.1), hexcol("#b9c0c6"))
        PARTS.append((f"tank{k}_{j}", "tank", TANK, (tx, LAND + 0.6, tz), 0.0, {"kind": "glass"}))
        for q in range(4):
            fish(m, tx + rnd.u(-0.6, 0.6), LAND + 0.7 + rnd.u(0, 0.5), tz + rnd.u(-0.3, 0.3), rnd.u(0, 6),
                 hexcol(rnd.pick(["#9fb0bb", "#d98a6a", "#c7cfd4", "#5a6d7a"])), L=0.4)
        if j == 0: crab(m, tx + 0.3, LAND + 0.62, tz, 1.0)
    if k % 2 == 0:                                                                    # 호객하는 주인
        standing_person(m, X, LAND, fz - 2.2, np.pi / 2, hexcol("#f2efe6"), hexcol("#2f3b4c"), skin=SKIN[k % 3], hair=HAIR[k % 4],
                        style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol(SIGNS[k % 6]), pose=1)
    for j in range(2):                                                                # 옥상 물탱크·실외기
        m.box((X - 3 + j * 6, LAND + fl * 3.4 + 0.5, z + 3), (1.4, 1.2, 1.0), hexcol("#c9ccd1"))
# 남쪽 공원 나무와 벤치
for k in range(16):
    x = rnd.u(34, XE - 3); z = rnd.u(zc(x) + 33, ZS - 3)
    if abs(x - BX) < 4 and z < zc(BX) + 37: continue
    tree(m, x, z, rnd, y=LAND)
for X in np.arange(36, XE, 12.0): bench(m, X, zc(X) + 25.5, np.pi, y=LAND)
# 북쪽 광장 나무
for x, z in ((-110, -66), (-100, -70), (-20, -66), (-10, -58), (0, -70), (20, -62), (60, -66), (80, -58), (95, -70)):
    tree(m, x, z, rnd, y=LAND)

# ── 걷는 사람들 ─────────────────────────────────────────────────────
def free(x, z):
    return not (abs(x - BX) < 3.5 and abs(z - zc(BX)) < QUAY + 13)
placed = 0
while placed < 34:
    x = rnd.u(X0 + 6, XE - 6); s = rnd.pick([-1, 1]); off = rnd.u(QUAY + 2.0, 30.0) if s < 0 else rnd.u(QUAY + 1.5, 30.0)
    z = zc(x) + s * off
    if not free(x, z) or any(abs(x - p) < 2 for p, _ in PONTOONS): continue
    crowd_person(m, x, z, rnd.u(0, 2 * np.pi), rnd, y=LAND); placed += 1
for k in range(4): crowd_person(m, BX + rnd.u(-0.8, 0.8), BZ + rnd.u(-15, 15), rnd.pick([np.pi / 2, -np.pi / 2]), rnd, y=DECK + 0.04)
for k in range(5): crowd_person(m, -130 + rnd.u(-12, 12), TZ + rnd.u(3.5, 6), rnd.u(0, 6), rnd, y=LAND)
for k in range(6):
    x = rnd.u(XE + 8, X1 - 10); crowd_person(m, x, zc(x) - QUAY - 2.0, rnd.pick([0.0, np.pi]), rnd, y=LAND)
crowd_person(m, -38, zc(-40) - 12.8, 0.3, rnd, y=PY)                            # 부잔교 위
crowd_person(m, -101, zc(-100) - 12.6, 2.0, rnd, y=PY, pose=1)

out = sys.argv[1] if len(sys.argv) > 1 else "sorae.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
m.save(out, "sorae-walk")
from retile_glb import retile; retile(out)   # 120 m 칸으로 나눠 화면 밖 칸은 안 그리게 (tools/retile_glb.py)

# ── 걸어 보기 장소 ───────────────────────────────────────────────────
# 찻길을 달리는 차 (물길을 따라 굽은 길, 오른쪽 통행: 동쪽으로 = 남쪽 차선)
CAR = {nm: build(car, kd, hexcol(cl)) for nm, kd, cl in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_b", "sedan", "#2f4f7f"),
                                                       ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#3f9a5a"))}
RUN = ["car_w", "bus", "taxi", "car_b", "car_s", "car_w", "taxi", "car_s", "car_b"]
for li, (yaw, xs0, off, names, spd) in enumerate(((0.0, XA + 5, 33.2, RUN, 9.0), (np.pi, XB - 5, 36.6, RUN[::-1], 9.5))):
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], (xs0, LAND, zc(xs0) - off), yaw, {"kind": "drive", "len": XB - XA - 10, "speed": spd,
                      "phase": (j + 0.3 * li) / len(names), "half": 5.5 if nm == "bus" else 2.3, "lane": li, "wave": [5.0, 110.0]}))
# 산책로를 걷는 사람들 (팔다리를 흔들며 오가요)
WALKS = []
for x0, L, s_, off in ((-150.0, 36.0, -1, 26.0), (-92.0, 30.0, -1, 28.5), (-20.0, 34.0, -1, 27.0), (-140.0, 40.0, 1, 27.5), (55.0, 36.0, 1, 26.5), (100.0, 30.0, 1, 28.0)):
    xm = x0 + L / 2; WALKS.append((x0, zc(xm) + s_ * off, -np.arctan2(zc(x0 + L) - zc(x0), L), L))
add_walkers(PARTS, WALKS, rnd, y=LAND)
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
SPOTS = {
    "start": sp(-112.0, LAND, zc(-112) - 27.0),
    "train": sp(-128.0, LAND, TZ + 4.5),
    "market": sp(-52.0, LAND, -58.6),
    "port": sp(-40.0 + 3.0, PY, zc(-40) - POFF),
    "bridge": sp(BX, DECK + 0.04, BZ),
    "saltpan": sp(174.0, LAND, -60.5 + DZ),
    "museum": sp(-117.0, LAND, -62.0),
    "shrimp": sp(-150.0 + 1.0, PY, zc(-150) - POFF),
    "muja": sp(200.0, LAND, PZ[-1] + 2.5),
    "wetland": sp(190.0, LAND + 0.3, 44.0 - 4.0 * 30.0 / 65.0),
}
# 둘레 땅(들판)에서 모형 자리와 물길(양쪽 갓돌까지)을 오려 내요
Q = QUAY + 0.5
xw = np.arange(XA, X0 + 0.01, 20.0); xe = np.arange(X1, XB + 0.01, 20.0)
hole = ([[float(x), round(float(zc(x) - Q), 2)] for x in xw] + [[X0, ZN], [XE, ZN], [XE, ZNE], [X1, ZNE]] + [[float(x), round(float(zc(x) - Q), 2)] for x in xe]
        + [[float(x), round(float(zc(x) + Q), 2)] for x in xe[::-1]] + [[X1, ZS], [X0, ZS]] + [[float(x), round(float(zc(x) + Q), 2)] for x in xw[::-1]])
extras = {"water": WY, "minWalkY": -0.55, "spots": SPOTS, "backdrop": "towers",
          "ground": {"y": LAND - 0.02, "color": "#93a873", "hole": hole}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "sorae-movers.glb"), "sorae movers", extras)
