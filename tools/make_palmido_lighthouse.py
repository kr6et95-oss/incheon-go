"""팔미도 등대(옛 등대 1903년, 새 등대 2003년)를 코드로 만듭니다. (AI 생성 아님)

옛 등대: 높이 7.9m, 지름 2m 하얀 탑과 등롱, 둘레 돌담. 새 등대: 높이 26m 하얀 탑과 전망층.
섬 꼭대기의 바위와 나무는 단순하게 나타냈습니다. 치수 외에는 어림값입니다. 원점은 두 등대 사이입니다.
사용: python3 tools/make_palmido_lighthouse.py assets/palmido-lighthouse/palmido-lighthouse.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(3)
WHITE, WHITE2, GLASS, DARK, RED, STONE, STONE2, ROCK, ROCK2, GRASS, LEAF, LEAF2, TRUNK = [hexcol(c) for c in (
    "#f4f4ef", "#dedfd9", "#4f6872", "#2d3236", "#b8463c", "#b9b2a3", "#9d9686", "#8b8478", "#a39b8c", "#7aa356", "#3f7a3a", "#5a9445", "#6b4f37")]
# 섬 꼭대기: 가운데는 평평한 잔디 마당, 바깥으로 갈수록 바위 절벽으로 떨어짐
def hgt(x, z):
    r = np.hypot(x, z)
    return 0.0 if r < 17 else -min(4.0, ((r - 17) / 9.0) ** 1.6 * 4.0) + 0.5 * np.sin(x * 0.5) * np.sin(z * 0.4) * min(1, (r - 17) / 6)
def gcol(x, z, t):
    r = np.hypot(x, z); g = 0.5 + 0.5 * np.sin(x * 0.35 + z * 0.5)
    if r < 18: return mix(GRASS, hexcol("#8fbb63"), g * 0.6)
    if r < 22: return mix(hexcol("#6f9a4c"), ROCK2, (r - 18) / 4 * (0.5 + 0.5 * g))
    return mix(ROCK, ROCK2, g)
ground(m, lambda th: 30 + 3 * np.sin(3 * th + 0.5) + 2.5 * np.sin(7 * th + 1), GRASS, ROCK, rings=12, seg=64, hfun=hgt, colfun=gcol, drop=1.5)
for k in range(30):                                                       # 물가 바위
    a = rng.random() * 2 * np.pi; d = 24 + rng.random() * 7
    blob(m, np.cos(a) * d, hgt(np.cos(a) * d, np.sin(a) * d) + 0.2, np.sin(a) * d, 1.2 + rng.random() * 2.2, ROCK if k % 2 else ROCK2, seg=6)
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
# 길, 벤치, 기념비, 나무와 덤불
pts = smooth_path([(OX + 3, OZ + 3), (0, 4), (NX - 3, NZ + 4)], n=16); ribbon(m, pts, 1.8, 0.06, STONE)
pts2 = smooth_path([(NX + 3, NZ + 2), (12, 8), (8, 16), (0, 20), (-6, 24)], n=20); ribbon(m, pts2, 1.6, 0.06, hexcol("#cbbfa5"), hfun=hgt)
for x, z, yaw in [(-1, 6.5, 0.2), (3, 6.0, -0.2)]:
    m.box((x, 0.4, z), (1.6, 0.08, 0.45), hexcol("#a07a55"), yaw=yaw); m.box((x, 0, z), (1.4, 0.4, 0.3), DARK, yaw=yaw)
m.box((-2, 0, -8), (2.4, 0.5, 1.4), STONE2); m.box((-2, 0.5, -8), (1.6, 2.4, 0.5), hexcol("#7f7c76"))   # 기념비
for x, z, k in [(-15, -6, "korpine"), (-12, 10, "round"), (14, 8, "korpine"), (16, -10, "dark"), (-3, -14, "korpine"), (2, 14, "round"),
                (-17, 3, "korpine"), (-9, -16, "round"), (10, -15, "korpine"), (18, 2, "round")]:
    tree(m, x, z, rng, kind=k, h=rng.uniform(5, 7.5), y0=hgt(x, z))
for _ in range(20):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(10, 19); x, z = r * np.cos(a), r * np.sin(a)
    blob(m, x, hgt(x, z) + 0.4, z, rng.uniform(0.6, 1.1), [LEAF, LEAF2, hexcol("#e9c46a")][rng.integers(0, 3)], seg=6)
m.save(sys.argv[1] if len(sys.argv) > 1 else "palmido-lighthouse.glb", "palmido-lighthouse")
