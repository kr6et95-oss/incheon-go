"""팔미도 등대(옛 등대 1903년, 새 등대 2003년)를 코드로 만듭니다. (AI 생성 아님)

옛 등대: 높이 7.9m, 지름 2m 하얀 탑과 등롱, 둘레 돌담. 새 등대: 높이 26m 하얀 탑과 전망층.
섬 꼭대기의 바위와 나무는 단순하게 나타냈습니다. 치수 외에는 어림값입니다. 원점은 두 등대 사이입니다.
사용: python3 tools/make_palmido_lighthouse.py assets/palmido-lighthouse/palmido-lighthouse.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(3)
WHITE, WHITE2, GLASS, DARK, RED, STONE, STONE2, ROCK, ROCK2, GRASS, LEAF, LEAF2, TRUNK = [hexcol(c) for c in (
    "#f4f4ef", "#dedfd9", "#4f6872", "#2d3236", "#b8463c", "#b9b2a3", "#9d9686", "#8b8478", "#a39b8c", "#7aa356", "#3f7a3a", "#5a9445", "#6b4f37")]
def tree(x, z, h, r):
    m.cyl((x, z), 0.25, 0.18, 0, h * 0.4, TRUNK, seg=6)
    m.cyl((x, z), r, 0.1, h * 0.3, h * 0.8, LEAF, seg=9); m.cyl((x, z), r * 0.75, 0.05, h * 0.55, h, LEAF2, seg=9)
# 섬 꼭대기 바위 지대
for k in range(14):
    a = rng.random() * 2 * np.pi; d = 16 + rng.random() * 8
    m.cyl((np.cos(a) * d, np.sin(a) * d), 3 + rng.random() * 3, 1 + rng.random(), -1.5, 0.6 + rng.random() * 1.2, ROCK if k % 2 else ROCK2, seg=7)
m.cyl((0, 0), 26, 22, -2, 0.0, ROCK, seg=28, top=GRASS)
m.cyl((0, 0), 21, 20, 0, 0.08, GRASS, seg=28)
# ── 옛 등대 (1903) ─────────────────────────────────────────────────────
OX, OZ = -7.0, 3.0
m.cyl((OX, OZ), 4.2, 4.2, 0, 0.15, STONE2, seg=20)                       # 바닥 돌판
for j in range(28):                                                           # 둘레 돌담
    a0, a1 = j / 28 * 2 * np.pi, (j + 1) / 28 * 2 * np.pi
    if j in (6, 7): continue                                                  # 출입구
    p0 = (OX + 4 * np.cos(a0), OZ + 4 * np.sin(a0)); p1 = (OX + 4 * np.cos(a1), OZ + 4 * np.sin(a1))
    m.beam((p0[0], 0.6, p0[1]), (p1[0], 0.6, p1[1]), 0.45, 1.2, STONE if j % 2 else STONE2)
m.cyl((OX, OZ), 1.25, 1.25, 0, 0.6, STONE2, seg=8)                          # 기단
m.cyl((OX, OZ), 1.0, 0.9, 0.6, 5.6, WHITE, seg=8)                           # 몸통(팔각)
m.cyl((OX, OZ), 1.25, 1.25, 5.6, 5.85, WHITE2, seg=16)                      # 난간 바닥
for j in range(12):
    a = j / 12 * 2 * np.pi; m.beam((OX + 1.2 * np.cos(a), 5.85, OZ + 1.2 * np.sin(a)), (OX + 1.2 * np.cos(a), 6.45, OZ + 1.2 * np.sin(a)), 0.05, 0.05, DARK)
m.cyl((OX, OZ), 1.22, 1.22, 6.4, 6.45, DARK, seg=16, cap=False)
m.cyl((OX, OZ), 0.75, 0.75, 5.85, 7.0, GLASS, seg=10)                      # 등롱
m.cyl((OX, OZ), 0.85, 0.15, 7.0, 7.7, DARK, seg=10); m.cyl((OX, OZ), 0.08, 0.02, 7.7, 7.9, DARK, seg=6)
m.box((OX + 0.0, 0.6, OZ + 0.92), (0.6, 1.4, 0.08), DARK, yaw=0)            # 문
for y in (2.4, 4.0): m.box((OX, y, OZ + 0.92), (0.35, 0.6, 0.06), GLASS)
# ── 새 등대 (2003, 26m) ────────────────────────────────────────────────
NX, NZ = 7.0, -3.0
m.box((NX, 0, NZ), (7.5, 0.4, 7.5), STONE2)
m.cyl((NX, NZ), 3.2, 3.2, 0.4, 3.6, WHITE2, seg=20)                         # 아래층(전시실)
for j in range(8):
    a = j / 8 * 2 * np.pi + 0.2; m.box((NX + 3.22 * np.cos(a), 1.2, NZ + 3.22 * np.sin(a)), (0.9, 1.6, 0.06), GLASS, yaw=-a + np.pi / 2)
m.cyl((NX, NZ), 2.1, 1.6, 3.6, 19.5, WHITE, seg=20)                         # 탑
for y in np.arange(5.5, 19, 3.2): m.box((NX, y, NZ + 1.75), (0.35, 0.9, 0.08), GLASS)
m.cyl((NX, NZ), 3.4, 3.4, 19.5, 19.9, WHITE2, seg=24)                       # 전망층 바닥
m.cyl((NX, NZ), 3.0, 3.0, 19.9, 22.3, GLASS, seg=24)                        # 전망층 유리
m.cyl((NX, NZ), 3.4, 3.4, 22.3, 22.7, WHITE, seg=24)
for j in range(24):
    a = j / 24 * 2 * np.pi; m.beam((NX + 3.35 * np.cos(a), 19.9, NZ + 3.35 * np.sin(a)), (NX + 3.35 * np.cos(a), 20.9, NZ + 3.35 * np.sin(a)), 0.06, 0.06, DARK)
m.cyl((NX, NZ), 3.35, 3.35, 20.85, 20.9, DARK, seg=24, cap=False)
m.cyl((NX, NZ), 1.3, 1.3, 22.7, 24.3, GLASS, seg=12)                        # 등롱
m.cyl((NX, NZ), 1.45, 0.2, 24.3, 25.4, RED, seg=12); m.cyl((NX, NZ), 0.08, 0.03, 25.4, 26.0, DARK, seg=6)
# 길과 나무
m.beam((OX + 2, 0.1, OZ + 3), (NX - 1, 0.1, NZ + 4), 1.6, 0.06, STONE2)
for x, z, h, r in [(-15, -6, 7, 3.2), (-12, 10, 6, 2.8), (14, 8, 6.5, 3), (16, -10, 7, 3.2), (-3, -13, 5.5, 2.6), (2, 13, 5, 2.4), (-17, 3, 5, 2.4)]:
    tree(x, z, h * 0.72, r * 0.85)
m.save(sys.argv[1] if len(sys.argv) > 1 else "palmido-lighthouse.glb", "palmido-lighthouse")
