"""문학산 꼭대기(산성 터, 봉수대, 전망 데크, 표지석)를 코드로 만듭니다. (AI 생성 아님)

낮은 봉우리, 돌로 쌓은 문학산성 성벽 일부, 둥근 봉수대, 나무 전망 데크와 표지석, 둘레 숲을 단순하게 나타냈습니다.
지형은 어림값이고 실제 산 높이(213m)보다 훨씬 낮게 줄였습니다. 원점은 봉우리 가운데입니다.
사용: python3 tools/make_munhaksan.py assets/munhaksan/munhaksan.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(6)
G1, G2, G3, SOIL, ST, ST2, ST3, WOOD, WOOD2, LEAF, LEAF2, LEAF3, TRUNK, MARK, FIRE = [hexcol(c) for c in (
    "#6f9e4c", "#7fae58", "#8fbb63", "#b9a27c", "#bdb4a2", "#a69d8b", "#cfc7b6", "#9a7350", "#7a5838", "#3f7a3a", "#5a9445", "#2f6a34", "#6b4f37", "#8d8a84", "#e0702a")]
# 봉우리: 층층이 쌓은 원뿔대
lv = [(45, 38, 0, 2.5, G1), (38, 30, 2.5, 5.5, G2), (30, 20, 5.5, 8.5, G1), (20, 13, 8.5, 10.0, G3)]
for r0, r1, y0, y1, c in lv: m.cyl((0, 0), r0, r1, y0 - 0.01, y1, c, seg=30)
TOP = 10.0
m.cyl((0, 0), 12.5, 12.5, TOP, TOP + 0.05, SOIL, seg=24)
# 문학산성: 봉우리 둘레를 따라 남은 돌 성벽 조각
def ring_wall(R, y, a0, a1, hgt):
    n = int((a1 - a0) * R / 1.4)
    for k in range(n):
        a = a0 + (a1 - a0) * (k + 0.5) / n
        x, z = R * np.cos(a), R * np.sin(a)
        for r in range(2):
            m.box((x, y + r * hgt / 2, z), ((a1 - a0) * R / n + 0.05, hgt / 2 + 0.02, 1.4), [ST, ST2, ST3][(k + r) % 3], yaw=-a + np.pi / 2)
ring_wall(31, 5.3, 0.3, 1.9, 2.6); ring_wall(31, 5.3, 2.6, 3.7, 2.2); ring_wall(38.5, 2.3, 4.2, 5.6, 2.0)
# 봉수대: 둥근 돌 단 + 굴뚝 모양 화구
BX, BZ = -3.0, -2.0
m.cyl((BX, BZ), 4.0, 3.6, TOP, TOP + 1.4, ST2, seg=20, top=ST3)
m.cyl((BX, BZ), 1.5, 1.2, TOP + 1.4, TOP + 3.4, ST, seg=12, top=hexcol("#3b3532"))
m.cyl((BX, BZ), 0.8, 0.2, TOP + 3.4, TOP + 4.4, FIRE, seg=8)
for k in range(5):                                                         # 오르는 돌계단
    m.box((BX + 4.4 + k * 0.6, TOP, BZ), (0.6, 1.4 - k * 0.28, 1.6), ST3)
# 전망 데크
DX, DZ = 6.5, 4.0
for x in np.arange(DX - 3.5, DX + 3.6, 1.0):
    m.box((x, TOP + 0.6, DZ), (0.95, 0.12, 6), WOOD)
for sx in (-1, 1):
    for sz in (-1, 1): m.box((DX + sx * 3.4, TOP - 1.5, DZ + sz * 2.8), (0.3, 2.2, 0.3), WOOD2)
for sz in (-1, 1): m.beam((DX - 3.5, TOP + 1.6, DZ + sz * 3), (DX + 3.5, TOP + 1.6, DZ + sz * 3), 0.1, 0.1, WOOD2)
m.beam((DX + 3.5, TOP + 1.6, DZ - 3), (DX + 3.5, TOP + 1.6, DZ + 3), 0.1, 0.1, WOOD2)
for x in np.arange(DX - 3.5, DX + 3.6, 1.0):
    for sz in (-1, 1): m.box((x, TOP + 0.7, DZ + sz * 3), (0.1, 0.9, 0.1), WOOD2)
# 표지석
m.box((-2, TOP, 7), (1.4, 0.3, 1.0), ST2); m.box((-2, TOP + 0.3, 7), (0.9, 1.6, 0.5), MARK)
# 둘레 숲
def tree(x, z, y, h, r):
    m.cyl((x, z), 0.3, 0.2, y, y + h * 0.4, TRUNK, seg=6)
    m.cyl((x, z), r, 0.1, y + h * 0.3, y + h, rng.choice([0, 1, 2]) and LEAF or LEAF3, seg=8)
for k in range(70):
    a = rng.random() * 2 * np.pi; d = 14 + rng.random() * 30
    if 31 - 2 < d < 31 + 2 and (0.3 < a < 1.9 or 2.6 < a < 3.7): continue
    y = np.interp(d, [0, 13, 20, 30, 38, 45], [TOP, TOP, 8.5, 5.5, 2.5, 0])
    tree(d * np.cos(a), d * np.sin(a), y - 0.2, 4 + rng.random() * 3, 1.6 + rng.random())
m.save(sys.argv[1] if len(sys.argv) > 1 else "munhaksan.glb", "munhaksan")
