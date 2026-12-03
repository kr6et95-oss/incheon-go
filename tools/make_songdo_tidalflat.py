"""송도 갯벌(람사르 습지)을 코드로 만듭니다. (AI 생성 아님)

썰물 때 드러난 갯벌, 구불구불한 물길, 관찰 데크, 갈대, 저어새를 단순하게 나타냈습니다.
저어새는 지도에서 보이도록 실제보다 크게 만들었습니다. 원점은 데크 끝입니다.
사용: python3 tools/make_songdo_tidalflat.py assets/songdo-tidalflat/songdo-tidalflat.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(11)
MUD, MUD2, WET, WATER, WATER2, WOOD, WOOD2, REED, REED2, WHITE, BLACK, LEG = [hexcol(c) for c in (
    "#8a7a63", "#7a6b56", "#6f6558", "#6f9fb8", "#86b3c8", "#a07850", "#7d5c3c", "#b9a65a", "#8f9a4e", "#f6f6f2", "#26292b", "#3b3b3b")]
# 갯벌 바닥 (조각마다 높이를 조금씩 달리)
N, SZ = 24, 5.0
H = rng.random((N + 1, N // 3 * 2 + 1)) * 0.12
for i in range(N):
    for j in range(N // 3 * 2):
        x0, z0 = -60 + i * SZ, -40 + j * SZ
        t = rng.random(); col = [MUD[k] * (1 - t) + MUD2[k] * t for k in range(3)]
        P = [np.array([x0, H[i, j], z0]), np.array([x0 + SZ, H[i + 1, j], z0]), np.array([x0 + SZ, H[i + 1, j + 1], z0 + SZ]), np.array([x0, H[i, j + 1], z0 + SZ])]
        m.quad(*P, col)
# 물길: 구불구불한 띠
def channel(z0, amp, w, ph, col):
    xs = np.linspace(-60, 60, 41); zs = z0 + amp * np.sin(xs / 14 + ph)
    for k in range(40):
        a = np.array([xs[k], 0.14, zs[k]]); b = np.array([xs[k + 1], 0.14, zs[k + 1]])
        m.beam(a, b, w, 0.04, col)
        m.beam(a + [0, -0.01, 0], b + [0, -0.01, 0], w + 1.6, 0.04, WET)
channel(-22, 6, 5, 0.0, WATER); channel(14, 4, 3, 1.7, WATER2); channel(30, 3, 2, 3.1, WATER)
# 물웅덩이
for k in range(18):
    m.cyl(((rng.random() - 0.5) * 110, (rng.random() - 0.5) * 70), 1 + rng.random() * 2.5, 1 + rng.random() * 2.5, 0, 0.15, WATER2, seg=10)
# 관찰 데크 (남쪽 둑에서 갯벌로)
for z in np.arange(4, 40, 2.4):
    m.box((0, 1.0, z), (3.0, 0.15, 2.3), WOOD if int(z) % 2 else WOOD2)
    for sx in (-1, 1): m.box((sx * 1.4, -0.4, z), (0.2, 1.4, 0.2), WOOD2)
for sx in (-1, 1):
    m.beam((sx * 1.45, 2.0, 4), (sx * 1.45, 2.0, 40), 0.08, 0.08, WOOD2)
    for z in np.arange(4, 40.1, 2.4): m.box((sx * 1.45, 1.15, z), (0.1, 0.85, 0.1), WOOD2)
m.box((0, 1.0, 0), (8, 0.15, 6), WOOD)                                          # 끝 전망 마루
for sx in (-1, 1): m.box((sx * 3.95, 1.15, 0), (0.1, 0.85, 6), WOOD2)
m.box((0, 1.15, -2.95), (8, 0.85, 0.1), WOOD2)
# 갈대 무리
def reeds(cx, cz, n):
    for _ in range(n):
        x, z = cx + (rng.random() - 0.5) * 8, cz + (rng.random() - 0.5) * 5; h = 1.4 + rng.random() * 1.2
        m.beam((x, 0, z), (x + 0.2, h, z + 0.1), 0.12, 0.12, REED2); m.cyl((x + 0.2, z + 0.1), 0.18, 0.05, h, h + 0.5, REED, seg=5)
for cx, cz in [(-8, 30), (8, 33), (-20, 38), (22, 36), (-6, 10), (7, 18)]: reeds(cx, cz, 24)
# 저어새 (몸 하양, 주걱 부리 검정)
def spoonbill(x, z, yaw, s=3.6):
    c, si = np.cos(yaw), np.sin(yaw); R = lambda u, v, y: np.array([x + u * c + v * si, y, z - u * si + v * c])
    m.beam(R(-0.15, 0, 0), R(-0.15, 0, 0.55 * s), 0.05 * s, 0.05 * s, LEG); m.beam(R(0.15, 0, 0), R(0.15, 0, 0.55 * s), 0.05 * s, 0.05 * s, LEG)
    m.box((x, 0.5 * s, z), (0.35 * s, 0.32 * s, 0.8 * s), WHITE, yaw=yaw)
    m.beam(R(0, 0.35 * s, 0.75 * s), R(0, 0.25 * s, 1.05 * s), 0.1 * s, 0.1 * s, WHITE)          # 목
    m.beam(R(0, 0.25 * s, 1.05 * s), R(0, 0.02 * s, 1.45 * s), 0.05 * s, 0.05 * s, BLACK)        # 부리
    m.box(tuple(R(0, 0, 1.45 * s) * [1, 0, 1] + [0, 0.0, 0]), (0.16 * s, 0.03 * s, 0.16 * s), BLACK, yaw=yaw)  # 주걱
for x, z, a in [(-12, -14, 0.4), (-8, -18, 1.2), (-15, -20, -0.5), (10, -16, 2.6), (14, -12, 2.0), (6, 22, -1.0), (-24, 10, 0.8), (26, -4, 3.5)]:
    spoonbill(x, z, a)
m.save(sys.argv[1] if len(sys.argv) > 1 else "songdo-tidalflat.glb", "songdo-tidalflat")
