"""송도 센트럴파크(해수 공원)의 일부를 코드로 만듭니다. (AI 생성 아님)

바닷물을 끌어온 긴 수로, 서쪽 보트하우스 선착장, 수상택시, 아치 다리, 잔디와 나무를 단순하게 나타냈습니다.
치수는 어림값입니다. 수로는 동서(x) 방향으로 흐릅니다.
사용: python3 tools/make_central_park.py assets/central-park/central-park.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(3)
GR, GR2, WAT, WAT2, BANK, DECK, ROOF, WALL, GLASS, BOAT, BOAT2, BRG, TRUNK, LEAF, LEAF2, PATH = [hexcol(c) for c in (
    "#8cc063", "#76ab52", "#3f8fb6", "#5aa6c8", "#c9c2b2", "#9a7350", "#e8e4dc", "#f2efe8", "#86b8cf", "#ffffff", "#2e6fa3", "#efece6", "#6b4f37", "#3f8a42", "#62a550", "#ddd3bd")]
m.box((0, -0.3, 0), (90, 0.3, 50), GR2)
# 수로 (약간 휘어지게 조각으로)
for k in range(18):
    x = -42 + k * 5; z = 3 * np.sin(k / 3.0)
    m.box((x, -0.25, z), (5.3, 0.3, 14), WAT if k % 2 else WAT2)
    for s in (-1, 1): m.box((x, -0.3, z + s * 7.6), (5.3, 0.55, 1.2), BANK)
    for s in (-1, 1): m.box((x, 0.0, z + s * 10), (5.3, 0.03, 2.6), PATH)
# 보트하우스 (흰 지붕이 얇게 떠 있는 건물)
bx, bz = -26, -15.5
m.box((bx, 0, bz), (14, 3.4, 6), GLASS, top=WALL)
m.box((bx, 3.4, bz), (16, 0.35, 8), ROOF)
for sx in (-7, 7): m.box((bx + sx, 0, bz + 3.6), (0.3, 3.4, 0.3), WALL)
# 선착장 데크
m.box((-26, 0.0, -9.5), (12, 0.35, 3), DECK)
for k in range(5): m.box((-31 + k * 2.5, -0.3, -8.2), (0.3, 0.7, 0.3), TRUNK)
# 수상택시
def boat(x, z, yaw=0.0):
    m.box((x, -0.1, z), (6.5, 0.9, 2.4), BOAT2, yaw=yaw, top=BOAT)
    m.box((x + 0.3 * np.cos(yaw), 0.8, z - 0.3 * np.sin(yaw)), (4.0, 1.2, 2.0), GLASS, yaw=yaw)
    m.box((x + 0.3 * np.cos(yaw), 2.0, z - 0.3 * np.sin(yaw)), (4.6, 0.2, 2.3), BOAT, yaw=yaw)
boat(-22, -5); boat(8, 3.5, 0.15)
# 아치 다리
cx = 18
for k in range(13):
    t = (k - 6) / 6; z = t * 9; y = 2.2 * (1 - t * t)
    m.box((cx, y, z), (3.2, 0.35, 1.6), BRG)
    for s in (-1, 1): m.box((cx + s * 1.5, y + 0.35, z), (0.15, 0.9, 1.6), BRG)
# 나무
def tree(x, z, h, r):
    m.cyl((x, z), 0.3, 0.22, 0, h * 0.5, TRUNK, seg=6)
    m.cyl((x, z), r, r * 0.4, h * 0.4, h, LEAF if (x + z) % 2 > 1 else LEAF2, seg=9)
    m.cyl((x, z), r * 0.85, r * 0.85, h * 0.4 - 0.6, h * 0.4, LEAF2, seg=9)
for k in range(30):
    x = rng.uniform(-43, 43); s = rng.choice([-1, 1]); z = s * rng.uniform(13, 23) + 3 * np.sin((x + 42) / 15)
    if abs(x - bx) < 10 and z < 0: continue
    tree(x, z, rng.uniform(5, 8), rng.uniform(1.8, 2.8))
m.save(sys.argv[1] if len(sys.argv) > 1 else "central-park.glb", "central-park")
