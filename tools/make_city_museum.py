"""송도 인천도시역사관을 코드로 만듭니다. (AI 생성 아님)

곡선으로 휘어진 큰 지붕, 유리벽과 밝은 돌벽, 앞마당 광장과 나무를 단순하게 나타냈습니다.
치수는 어림값입니다. 정면(유리벽)이 남쪽(+z)입니다.
사용: python3 tools/make_city_museum.py assets/city-museum/city-museum.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(5)
GR, GR2, PLAZA, PLAZA2, STONE, STONE2, GLASS, GLASS2, ROOF, ROOF2, FRAME, TRUNK, LEAF, LEAF2, BENCH = [hexcol(c) for c in (
    "#8cbf62", "#76ab52", "#ddd6c8", "#cbc3b3", "#d9d3c7", "#c3bcae", "#7fb3cc", "#9fcade", "#b7bcc2", "#9ea4ab", "#5d6670", "#6b4f37", "#3f8a42", "#62a550", "#a07a55")]
def gcol(x, z, t): return mix(mix(GR, GR2, 0.5 + 0.5 * np.sin(x * 0.25 + z * 0.3)), hexcol("#8d9a6a"), max(0, t - 0.8) / 0.2)
ground(m, lambda th: 47 + 3 * np.sin(4 * th + 0.5) + 2 * np.sin(7 * th), GR, GR2, rings=8, seg=60, colfun=gcol, drop=0.3)
m.box((0, 0, 12), (56, 0.06, 22), PLAZA)
for k in range(8): m.box((-24 + k * 7, 0.06, 12), (0.25, 0.02, 22), PLAZA2)
# 본체: 동쪽은 돌벽, 서쪽은 유리벽 (부채꼴 평면)
W, D, H = 48, 26, 12
m.box((12, 0, -10), (22, H, D), STONE)
for k in range(6): m.box((12, 1.8 + k * 1.9, -10 + D / 2 + 0.02), (22, 0.08, 0.06), STONE2)
for k in range(10):
    x = -22 + k * 2.6; z = -10 + 4 * np.sin(k / 9 * np.pi)
    m.box((x, 0, z), (2.62, H - 0.5, D - 2 * 4 * np.sin(k / 9 * np.pi) * 0.2), GLASS if k % 2 else GLASS2)
    m.box((x - 1.3, 0, z + (D - 8 * np.sin(k / 9 * np.pi) * 0.2) / 2), (0.18, H - 0.5, 0.2), FRAME)
for k in range(4): m.box((-9, 2.8 + k * 2.6, -10 + D / 2 + 0.1), (26, 0.15, 0.25), FRAME)
# 곡선 지붕: 앞쪽(남쪽)으로 갈수록 내려오며 튀어나온 처마
NR = 30
for k in range(NR):
    t = k / (NR - 1); z = -10 - D / 2 - 1 + t * (D + 7); y = H + 1.4 * np.sin(t * np.pi * 0.85) - 2.2 * t * t
    m.box((-2, y, z), (W + 4 - 6 * t, 0.42, (D + 7) / (NR - 1) + 0.12), ROOF if (k // 3) % 2 else ROOF2)
    if k % 3 == 0: m.box((-2 - (W + 4 - 6 * t) / 2, y - 0.25, z), (0.4, 0.5, (D + 7) / (NR - 1) + 0.12), FRAME)
for sx in (-20, -8, 4, 16): m.cyl((sx, 6.8), 0.35, 0.35, 0, H - 2, FRAME, seg=8)
# 입구
m.box((-6, 0, 3.3), (6, 3.4, 0.4), FRAME); m.box((-6, 0, 3.5), (5, 3, 0.1), GLASS2)
# 벤치와 나무
for k in range(5): m.box((-24 + k * 12, 0, 20), (3, 0.5, 0.8), BENCH)
for k in range(14):
    x = -34 + k * 5.2; tree(m, x, 26 + rng.uniform(-1, 1), rng, kind="cherry" if k % 4 == 0 else "round", h=rng.uniform(5, 7))
for z in (-20, -10, 0): tree(m, -34, z, rng, kind="round"); tree(m, 36, z, rng, kind="dark")
for x in (-26, -14, 2, 14):
    blob(m, x, 0.5, 6.5, 0.9, hexcol("#5ea64c"), seg=6); blob(m, x + 1.4, 0.4, 6.8, 0.6, hexcol("#f2c94c"), seg=6)
m.cyl((10, 14), 3.2, 3.2, 0.06, 0.2, hexcol("#c9c2b2"), seg=24); m.cyl((10, 14), 2.7, 2.7, 0.1, 0.22, hexcol("#6aa7c8"), seg=24)   # 분수대
m.save(sys.argv[1] if len(sys.argv) > 1 else "city-museum.glb", "city-museum")
