"""배다리 헌책방 골목(노란 한미서점과 옆 벽돌 가게)을 코드로 만듭니다. (AI 생성 아님)

사진을 눈으로 보고 따랐습니다: 노란 2층 앞면, 위의 회색 골함석 벽, 층 사이 노란 처마, 세 칸짜리 1층(문·나무틀 유리 진열창·나무 그림 벽),
둥근 등, 에어컨 실외기, 작은 간판, 길가 칠판과 책 상자. 왼쪽에는 갈색 벽돌 2층 가게를 붙였습니다.
치수는 어림값이고 뒷면은 단순하게 만들었습니다. 앞(길 쪽)이 +z, 원점은 한미서점 가운데입니다.
사용: python3 tools/make_baedari.py assets/baedari/baedari.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(5)
YEL, YEL2, TIN, TIN2, WOODF, GLASS, DARK, WHITE = hexcol("#f1cf3b"), hexcol("#dcb92c"), hexcol("#8f979c"), hexcol("#7b8388"), hexcol("#6b4a34"), hexcol("#3c4a50"), hexcol("#2b2b2b"), hexcol("#efefe9")
BRICK, BRICK2, SIDE, ROOF, PAVE = hexcol("#8a5a44"), hexcol("#a8694f"), hexcol("#c9ccc9"), hexcol("#5f6468"), hexcol("#b9b6ae")
BOOKS = [hexcol(c) for c in ("#c0392b", "#2e6da4", "#e0a526", "#3d8b5a", "#f2efe4", "#7a4b8c")]
W, D, H1, H2 = 11.0, 9.0, 3.4, 6.4
# ── 한미서점 ───────────────────────────────────────────────────────────
m.box((0, 0, -D / 2), (W, H2, D), SIDE, top=ROOF)
m.box((0, 0, 0.05), (W, H2, 0.2), YEL)                                                 # 노란 앞면
m.box((0, H2, -0.6), (W, 1.5, 1.2), TIN, top=ROOF)                                     # 골함석 윗벽
for x in np.arange(-W / 2 + 0.15, W / 2, 0.3): m.box((x, H2, 0.02), (0.08, 1.5, 0.06), TIN2)
m.box((0, H1, 0.45), (W + 0.3, 0.22, 0.9), YEL2, top=YEL)                              # 층 사이 처마
for x in (-W / 2 + 0.25, -1.9, 1.9, W / 2 - 0.25): m.box((x, H1 + 0.2, 0.2), (0.35, H2 - H1 - 0.2, 0.14), YEL2)   # 2층 벽기둥
m.box((0, H2 - 0.2, 0.2), (W, 0.2, 0.16), YEL2)
m.box((-0.2, 4.7, 0.2), (1.9, 0.45, 0.06), YEL); 
for k, x in enumerate(np.linspace(-0.95, 0.55, 4)): m.box((x, 4.72, 0.24), (0.3, 0.36, 0.04), DARK)       # 간판 글자 네 개
m.beam((1.2, 5.3, 0.2), (1.2, 5.3, 0.7), 0.05, 0.05, DARK); m.cyl((1.2, 0.75), 0.24, 0.24, 4.85, 5.3, WHITE, seg=10)   # 둥근 등
m.box((-4.6, H1 + 0.25, 0.55), (1.3, 0.9, 0.6), hexcol("#d9dcdc")); m.cyl((-4.6, 0.86), 0.33, 0.33, 3.9, 3.92, hexcol("#9aa0a2"), seg=12)   # 실외기
# 1층 세 칸: 문 / 유리 진열창 / 나무 그림 벽
for x in (-W / 2 + 0.3, -3.2, 0.9, W / 2 - 0.3): m.box((x, 0, 0.22), (0.6, H1, 0.2), YEL)
m.box((-4.3, 0, 0.12), (1.5, 2.9, 0.1), DARK); m.box((-4.3, 0, 0.2), (1.1, 2.6, 0.08), WOODF); m.box((-4.3, 1.1, 0.26), (0.7, 1.2, 0.04), GLASS)
m.cyl((-4.3, 0.3), 0.22, 0.22, 2.0, 2.05, hexcol("#c9b458"), seg=10)
m.box((-1.15, 0, 0.12), (3.5, 3.0, 0.1), GLASS)
for x in np.linspace(-2.9, 0.6, 5): m.box((x, 0, 0.2), (0.14, 3.0, 0.1), WOODF)
for y in (0.0, 0.8, 2.3, 2.9): m.box((-1.15, y, 0.2), (3.5, 0.12, 0.1), WOODF)
for i in range(3):                                                                     # 진열창 안의 책
    for j in range(8): m.box((-2.6 + j * 0.42, 0.95 + i * 0.45, 0.16), (0.3, 0.36, 0.05), BOOKS[rng.integers(len(BOOKS))])
m.box((3.1, 1.5, 0.2), (1.9, 1.1, 0.08), GLASS); m.box((3.1, 1.45, 0.24), (2.0, 0.08, 0.08), WOODF)
m.box((2.6, 0.5, 0.22), (1.1, 0.8, 0.05), hexcol("#e9d9c8"))
for a, b in (((4.2, 0.2), (4.2, 2.9)), ((4.2, 1.6), (3.5, 2.5)), ((4.2, 2.0), (4.8, 2.7)), ((4.2, 1.2), (4.9, 1.9))):   # 벽의 나무 그림
    m.beam((a[0], a[1], 0.34), (b[0], b[1], 0.34), 0.09, 0.05, hexcol("#caa64a"))
m.box((-3.0, 2.3, 0.3), (0.35, 0.5, 0.25), hexcol("#c0392b"))                          # 빨간 우체통
# 길가: 칠판, 책 상자, 화분
m.beam((-5.6, 0, 1.9), (-5.3, 1.1, 1.6), 0.7, 0.06, DARK); m.beam((-5.0, 0, 1.3), (-5.3, 1.1, 1.6), 0.7, 0.06, WOODF)
for i in range(4):
    x = 2.2 + i * 0.8; m.box((x, 0, 1.0), (0.7, 0.45, 0.5), hexcol("#9a7a55"))
    for j in range(5): m.box((x - 0.24 + j * 0.12, 0.45, 1.0), (0.09, 0.3, 0.4), BOOKS[rng.integers(len(BOOKS))])
m.box((-5.5, -0.02, 1.2), (23, 0.12, 2.6), PAVE)
# ── 왼쪽 갈색 벽돌 가게 ────────────────────────────────────────────────
BX, BW, BH = -W / 2 - 5.5, 11.0, 7.2
m.box((BX, 0, -D / 2), (BW, BH, D), BRICK, top=ROOF)
for y in np.arange(0.3, BH, 0.3): m.box((BX, y, 0.02), (BW, 0.04, 0.05), hexcol("#75493a"))
m.box((BX, BH, 0.1), (BW + 0.3, 0.3, 0.5), hexcol("#5a3c30"))
for x in (-3.8, -1.2, 1.4, 4.0): m.box((BX + x, 4.3, 0.06), (1.0, 1.7, 0.1), GLASS); 
for x in (-3.8, -1.2, 1.4, 4.0): m.box((BX + x, 4.2, 0.12), (1.2, 0.12, 0.2), hexcol("#d8d2c4"))
m.box((BX + 2.8, 0, 0.1), (4.6, 3.0, 0.14), BRICK2); m.box((BX + 2.8, 0.5, 0.2), (2.2, 2.0, 0.08), GLASS); m.box((BX + 2.8, 3.0, 0.5), (4.8, 0.2, 1.0), hexcol("#7c4a3a"))
m.box((BX - 2.6, 0, 0.1), (5.0, 3.0, 0.12), hexcol("#e7e2d2")); m.box((BX - 2.6, 0.2, 0.18), (2.6, 2.4, 0.08), GLASS)
m.box((BX - 2.6, 3.0, 0.45), (3.0, 0.9, 0.2), hexcol("#f0ead6")); m.box((BX - 2.6, 0, 0.2), (1.4, 2.4, 0.06), hexcol("#d98a2b"))
for i in range(3):
    for j in range(5): m.box((BX + 2.0 + j * 0.4, 0.7 + i * 0.5, 0.25), (0.3, 0.4, 0.04), BOOKS[rng.integers(len(BOOKS))])
# 전봇대
m.cyl((2.6, 2.3), 0.18, 0.14, 0, 8.6, hexcol("#8e8a80"), seg=8); m.beam((1.6, 8.0, 2.3), (3.6, 8.0, 2.3), 0.1, 0.1, hexcol("#6b6b66"))
m.box((2.6, 6.0, 2.5), (0.5, 0.7, 0.1), hexcol("#f1cf3b"))

# ── 주변 꾸미기 (2026-12-03 추가): 사람, 나무, 벤치 등 ─────────────────────
from glbkit import ground, blob, tree as _tree, ribbon, smooth_path, mix
_rng2 = np.random.default_rng(99)
def person(x, z, col, y=0.0):
    m.cyl((x, z), 0.3, 0.26, y, y + 1.15, hexcol(col), seg=6); blob(m, x, y + 1.5, z, 0.28, hexcol("#f1c9a5"), seg=5)
def bench(x, z, yaw=0.0):
    m.box((x, 0.4, z), (1.8, 0.08, 0.5), hexcol("#a07a55"), yaw=yaw); m.box((x, 0, z), (1.6, 0.4, 0.35), hexcol("#3b4148"), yaw=yaw)
PCOL = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
m.box((-5.5, -0.05, 6.0), (30, 0.06, 7.0), hexcol("#7b7f82"))                 # 골목 길
for x in np.arange(-19, 9, 3.0): m.box((x, -0.02, 6.0), (1.4, 0.03, 0.15), hexcol("#e9e4cf"))
m.box((-5.5, -0.02, 10.6), (30, 0.12, 2.4), PAVE)                              # 맞은편 보도
for x, c in [(-8.5, "#7a5c3e"), (-1.5, "#7a5c3e")]:                              # 책 수레
    m.box((x, 0.6, 3.2), (1.8, 0.6, 0.9), hexcol(c))
    for j in range(8): m.box((x - 0.75 + j * 0.2, 1.2, 3.2), (0.16, 0.32, 0.6), BOOKS[_rng2.integers(len(BOOKS))])
    for u in (-0.7, 0.7): m.cyl((x + u, 3.65), 0.3, 0.3, 0, 0.08, hexcol("#3b4148"), seg=8)
for x, z, c in [(-7.5, 3.9, 0), (-0.5, 4.0, 1), (3.4, 2.4, 2), (-12, 2.6, 3), (5.5, 7.2, 4), (-15, 8, 5)]: person(x, z, PCOL[c])
_tree(m, -17.5, 10.6, _rng2, kind="round", h=6.5); _tree(m, 6.5, 10.6, _rng2, kind="round", h=6.0)
m.cyl((7.5, 2.5), 0.35, 0.35, 0, 0.08, hexcol("#3b4148"), seg=8); m.cyl((8.6, 2.5), 0.35, 0.35, 0, 0.08, hexcol("#3b4148"), seg=8)
m.beam((7.5, 0.45, 2.5), (8.6, 0.45, 2.5), 0.06, 0.06, hexcol("#2a9d8f")); person(8.0, 2.5, "#ffb703", y=0.35)
m.save(sys.argv[1] if len(sys.argv) > 1 else "baedari.glb", "baedari")
