"""부평 캠프마켓(옛 조병창 벽돌 건물, 굴뚝, 열린 담장, 잔디밭)을 코드로 만듭니다. (AI 생성 아님)

남아 있는 붉은 벽돌 공장 건물과 높은 벽돌 굴뚝, 문이 열린 담장, 앞마당 잔디를 단순하게 나타냈습니다.
치수는 어림값입니다. 앞(담장 쪽)이 +z, 원점은 마당 가운데입니다.
사용: python3 tools/make_camp_market.py assets/camp-market/camp-market.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(8)
BRICK, BRICK2, BRICK3, ROOF, ROOF2, WIN, FRAME, WALL, WALL2, GATE, GRASS, GRASS2, PATH, LEAF, LEAF2, TRUNK = [hexcol(c) for c in (
    "#a5553c", "#8e4732", "#b9684c", "#5c5f63", "#4b4e52", "#3a4a52", "#e8e2d4", "#cfc8b8", "#b4ad9c", "#2f3a35", "#7fb05a", "#6c9c4b", "#c9bfa8", "#3f7a3a", "#5a9445", "#6b4f37")]
# 땅: 둥근 잔디 마당 (공장 앞은 흙빛 포장, 가운데 길)
def gcol(x, z, t):
    c = mix(GRASS, GRASS2, 0.5 + 0.5 * np.sin(x * 0.2 + z * 0.33))
    if -26 < x < 26 and -24 < z < -4: c = mix(hexcol("#b9b1a0"), hexcol("#a9a090"), 0.5 + 0.5 * np.sin(x))
    return mix(c, hexcol("#8d9a6a"), max(0, t - 0.82) / 0.18)
ground(m, lambda th: 50 + 4 * np.sin(3 * th + 1) + 3 * np.sin(5 * th), GRASS, GRASS2, rings=9, seg=64, colfun=gcol, drop=0.3)
ribbon(m, smooth_path([(0, 36), (0, 24), (-1, 14), (0, 0), (0, -6)], n=20), 5.0, 0.05, PATH, hexcol("#bfb49c"))
ribbon(m, smooth_path([(0, 12), (-12, 10), (-24, 4), (-32, -4)], n=16), 2.4, 0.04, PATH)
ribbon(m, smooth_path([(0, 12), (12, 13), (24, 9), (33, 2)], n=16), 2.4, 0.04, PATH)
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
# 나무, 벤치, 꽃밭, 공원을 즐기는 시민 (단순한 사람 모양)
for x, z, k in [(-30, 14, "round"), (-20, 18, "cherry"), (20, 17, "round"), (30, 12, "cherry"), (-38, -2, "dark"), (38, 4, "round"),
                (-12, 4, "round"), (14, 6, "dark"), (-34, 24, "round"), (32, 26, "dark"), (-44, 10, "autumn"), (44, -8, "round"), (-26, -28, "dark"), (26, -30, "dark")]:
    tree(m, x, z, rng, kind=k, h=rng.uniform(7, 10))
for x, z in [(-8, 18), (8, 18), (-8, 8), (8, 8)]:
    m.box((x, 0.4, z), (2.0, 0.08, 0.5), hexcol("#a07a55")); m.box((x, 0, z), (1.8, 0.4, 0.35), hexcol("#3b4148"))
for x, z, c in [(-18, 8, "#e2574c"), (18, 10, "#f3c64b"), (-6, 28, "#9a6cc8"), (6, 28, "#e2574c")]:
    m.cyl((x, z), 2.6, 2.6, 0, 0.14, GRASS2, seg=12); m.cyl((x, z), 2.2, 2.0, 0.1, 0.4, hexcol(c), seg=12)
def person(x, z, col):
    m.cyl((x, z), 0.28, 0.25, 0, 1.1, hexcol(col), seg=6); blob(m, x, 1.45, z, 0.28, hexcol("#f1c9a5"), seg=6)
for x, z, c in [(-3, 20, "#3f6fb5"), (2, 16, "#e07a5f"), (-15, 12, "#81b29a"), (16, 14, "#f2cc8f"), (5, 2, "#6d597a")]: person(x, z, c)
m.save(sys.argv[1] if len(sys.argv) > 1 else "camp-market.glb", "camp-market")
