"""부평 캠프마켓(옛 조병창 벽돌 건물, 굴뚝, 열린 담장, 잔디밭)을 코드로 만듭니다. (AI 생성 아님)

남아 있는 붉은 벽돌 공장 건물과 높은 벽돌 굴뚝, 문이 열린 담장, 앞마당 잔디를 단순하게 나타냈습니다.
치수는 어림값입니다. 앞(담장 쪽)이 +z, 원점은 마당 가운데입니다.
사용: python3 tools/make_camp_market.py assets/camp-market/camp-market.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(8)
BRICK, BRICK2, BRICK3, ROOF, ROOF2, WIN, FRAME, WALL, WALL2, GATE, GRASS, GRASS2, PATH, LEAF, LEAF2, TRUNK = [hexcol(c) for c in (
    "#a5553c", "#8e4732", "#b9684c", "#5c5f63", "#4b4e52", "#3a4a52", "#e8e2d4", "#cfc8b8", "#b4ad9c", "#2f3a35", "#7fb05a", "#6c9c4b", "#c9bfa8", "#3f7a3a", "#5a9445", "#6b4f37")]
def tree(x, z, h, r):
    m.cyl((x, z), 0.3, 0.2, 0, h * 0.45, TRUNK, seg=6)
    for k, (yy, rr) in enumerate([(0.45, 1.0), (0.65, 0.8), (0.82, 0.55)]):
        m.cyl((x, z), r * rr, r * rr * 0.6, h * yy - 0.4, h * yy + 1.6, LEAF if k % 2 else LEAF2, seg=8)
# 땅
m.box((0, -0.3, 0), (90, 0.3, 60), GRASS)
m.box((0, 0, 8), (80, 0.06, 26), GRASS2)
m.box((0, 0.02, 14), (6, 0.08, 34), PATH)
# ── 벽돌 공장 건물 ────────────────────────────────────────────────────
BW, BD, BH, BZ = 44.0, 14.0, 9.0, -14.0
m.box((0, 0, BZ), (BW, BH, BD), BRICK2)
m.box((0, 0, BZ + BD / 2), (BW, BH, 0.3), BRICK)
for x in np.arange(-BW / 2, BW / 2 + 0.1, 4.0): m.box((x, 0, BZ + BD / 2 + 0.2), (0.7, BH + 0.3, 0.3), BRICK3)   # 벽기둥
for x in np.arange(-BW / 2 + 2, BW / 2, 4.0):
    for y in (1.2, 5.0):
        m.box((x, y, BZ + BD / 2 + 0.16), (2.2, 2.6, 0.12), FRAME); m.box((x, y + 0.15, BZ + BD / 2 + 0.24), (1.9, 2.3, 0.08), WIN)
        m.box((x, y + 1.2, BZ + BD / 2 + 0.3), (1.9, 0.08, 0.06), FRAME); m.box((x, y + 0.15, BZ + BD / 2 + 0.3), (0.08, 2.3, 0.06), FRAME)
m.box((0, BH, BZ + BD / 2 + 0.2), (BW + 0.4, 0.6, 0.5), BRICK3)            # 처마 띠
# 박공지붕
y0, y1 = BH + 0.5, BH + 4.5
A = [np.array(p) for p in ((-BW / 2 - 0.5, y0, BZ + BD / 2 + 0.6), (BW / 2 + 0.5, y0, BZ + BD / 2 + 0.6), (BW / 2 + 0.5, y1, BZ), (-BW / 2 - 0.5, y1, BZ))]
m.quad(*A, ROOF)
B = [np.array(p) for p in ((-BW / 2 - 0.5, y0, BZ - BD / 2 - 0.6), (BW / 2 + 0.5, y0, BZ - BD / 2 - 0.6), (BW / 2 + 0.5, y1, BZ), (-BW / 2 - 0.5, y1, BZ))]
m.quad(*B, ROOF2)
for sx in (-1, 1):
    m.tri(np.array([sx * BW / 2, y0 - 0.5, BZ + BD / 2]), np.array([sx * BW / 2, y0 - 0.5, BZ - BD / 2]), np.array([sx * BW / 2, y1 - 0.2, BZ]), BRICK)
m.box((0, y1 - 0.2, BZ), (BW * 0.6, 1.2, 2.4), ROOF2, top=ROOF)            # 환기 지붕
m.box((0, 0, BZ + BD / 2 + 0.5), (4, 4.2, 0.4), FRAME); m.box((0, 0, BZ + BD / 2 + 0.7), (3.4, 3.8, 0.2), GATE)   # 큰 문
# ── 굴뚝 ─────────────────────────────────────────────────────────────
CX, CZ = BW / 2 + 6, BZ - 2
m.box((CX, 0, CZ), (4.2, 2.0, 4.2), BRICK2)
m.cyl((CX, CZ), 1.8, 1.1, 2.0, 32.0, BRICK, seg=14)
for y in (10, 20, 30): m.cyl((CX, CZ), 1.8 - 0.7 * (y - 2) / 30 + 0.12, 1.8 - 0.7 * (y - 2) / 30 + 0.12, y, y + 0.5, BRICK3, seg=14, cap=False)
m.cyl((CX, CZ), 1.3, 1.3, 32.0, 32.6, BRICK3, seg=14, top=hexcol("#2a2a2a"))
# ── 담장과 열린 문 ─────────────────────────────────────────────────────
WZ = 24.0
for x0, x1 in ((-42, -4.5), (4.5, 42)):
    m.box(((x0 + x1) / 2, 0, WZ), (x1 - x0, 2.6, 0.4), WALL, top=WALL2)
    for x in np.arange(x0, x1 + 0.1, 3.5): m.box((x, 0, WZ), (0.6, 2.9, 0.6), WALL2)
for sx in (-1, 1):
    m.box((sx * 4.0, 0, WZ), (1.0, 3.6, 1.0), WALL2, top=WALL)
    a = sx * 1.25; L = 3.4                                                   # 안쪽으로 활짝 열린 철문
    m.box((sx * 3.5 - sx * np.sin(abs(a)) * 0 , 0.2, WZ - L / 2), (0.12, 2.4, L), GATE, yaw=0)
    for y in (0.4, 2.4): m.box((sx * 3.5, y, WZ - L / 2), (0.16, 0.12, L), GATE)
    for z in np.arange(WZ - L + 0.3, WZ, 0.4): m.box((sx * 3.5, 0.2, z), (0.2, 2.4, 0.06), GATE)
# 나무
for x, z in [(-30, 14), (-20, 18), (20, 17), (30, 12), (-36, -2), (36, 4), (-12, 4), (14, 6)]:
    tree(x, z, 8 + rng.random() * 3, 3 + rng.random())
m.save(sys.argv[1] if len(sys.argv) > 1 else "camp-market.glb", "camp-market")
