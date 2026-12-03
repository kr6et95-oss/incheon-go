"""연수구 능허대 공원을 코드로 만듭니다. (AI 생성 아님)

바위 언덕 위의 작은 기와 정자(능허정), 앞쪽 연못과 돌다리, 기념비, 소나무를 단순하게 나타냈습니다.
치수는 어림값입니다. 원점은 정자 아래 언덕 가운데입니다.
사용: python3 tools/make_neungheodae.py assets/neungheodae/neungheodae.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(7)
GR, GR2, RK, RK2, RK3, WAT, POST, RED, GRN, TILE, TILE2, STONE, TRUNK, PINE, PINE2, PATH = [hexcol(c) for c in (
    "#86b45e", "#73a250", "#a39a8c", "#8d857a", "#b8b0a2", "#5b9fc0", "#8a3b2a", "#b4523a", "#3f7f6b", "#4a4d52", "#5d6168", "#d6d0c2", "#6b4f37", "#2f6a3a", "#3f7e45", "#cdbf9f")]
def gcol(x, z, t): return mix(mix(GR, GR2, 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.4)), hexcol("#8d9a6a"), max(0, t - 0.75) / 0.25)
ground(m, lambda th: 26 + 3 * np.sin(3 * th + 1) + 2 * np.sin(6 * th), GR, GR2, rings=8, seg=56, colfun=gcol, drop=0.4)
# 바위 언덕: 크기가 다른 바위를 겹쳐 쌓기
for k in range(26):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(1, 7.5); x, z = r * np.cos(a), r * np.sin(a) * 0.8 - 2
    h = max(0.8, 3.4 - r * 0.38) + rng.uniform(-0.3, 0.4); s = rng.uniform(1.6, 3.2)
    m.cyl((x, z), s, s * 0.7, 0, h, [RK, RK2, RK3][k % 3], seg=6)
m.cyl((0, -2), 5.6, 5.0, 0, 3.2, RK2, seg=10, top=GR)
# 돌계단
for k in range(6):
    m.box((0, k * 0.5, 4.6 - k * 0.6), (2.4, 0.5, 0.8), STONE)
# 정자 (사각 정자, 팔작 느낌의 모임지붕)
Y = 3.2; S = 3.4
m.box((0, Y, -2), (S + 1.2, 0.5, S + 1.2), STONE)
for sx in (-1, 1):
    for sz in (-1, 1):
        m.cyl((sx * S / 2, -2 + sz * S / 2), 0.17, 0.17, Y + 0.5, Y + 3.4, POST, seg=8)
for sz in (-1, 1):
    m.box((0, Y + 0.5, -2 + sz * S / 2), (S, 0.55, 0.12), RED)
    m.box((0, Y + 3.0, -2 + sz * S / 2), (S + 0.3, 0.4, 0.2), GRN)
for sx in (-1, 1):
    m.box((sx * S / 2, Y + 0.5, -2), (0.12, 0.55, S), RED, )
    m.box((sx * S / 2, Y + 3.0, -2), (0.2, 0.4, S + 0.3), GRN)
# 지붕: 겹친 판으로 처마가 들린 모양
for k, (w, y) in enumerate([(6.4, 3.4), (5.6, 3.65), (4.6, 3.95), (3.5, 4.3), (2.4, 4.65), (1.3, 4.95)]):
    m.box((0, Y + y, -2), (w, 0.32, w), TILE if k % 2 else TILE2)
for sx in (-1, 1):
    for sz in (-1, 1):
        m.beam((sx * 2.6, Y + 3.5, -2 + sz * 2.6), (sx * 3.4, Y + 3.95, -2 + sz * 3.4), 0.3, 0.25, TILE2)
m.box((0, Y + 5.2, -2), (0.9, 0.35, 0.3), TILE2)
# 연못과 돌다리
ground(m, lambda th: 5 + 0.8 * np.sin(3 * th) + 0.5 * np.sin(5 * th + 1), WAT, hexcol("#7fb4cf"), rings=3, seg=24, y=0.06, drop=0.0) if False else None
for k in range(3):
    pass
_th = np.linspace(0, 2 * np.pi, 25)
_ring = [(9 + (5 + 0.8 * np.sin(3 * a) + 0.5 * np.sin(5 * a + 1)) * np.cos(a), 8 + (5 + 0.8 * np.sin(3 * a) + 0.5 * np.sin(5 * a + 1)) * 0.8 * np.sin(a)) for a in _th[:-1]]
for j in range(len(_ring)):
    a, b = _ring[j], _ring[(j + 1) % len(_ring)]
    m.tri(np.array([9, 0.06, 8]), np.array([a[0], 0.06, a[1]]), np.array([b[0], 0.06, b[1]]), WAT if j % 2 else hexcol("#6aa7c8"))
for j in range(8): blob(m, 9 + 2.5 * np.cos(j), 0.1, 8 + 1.5 * np.sin(j * 1.7), 0.45, hexcol("#5ea64c"), seg=5) if j % 3 == 0 else None
for j in range(0, len(_ring), 2):
    a = _ring[j]; d = np.array(a) - [9, 8]; d = d / np.linalg.norm(d) * 0.5; blob(m, a[0] + d[0], 0.15, a[1] + d[1], rng.uniform(0.4, 0.7), RK3 if j % 4 else RK3, seg=5)
for k in range(4):
    m.cyl((5 + k * 1.3, 8 + (k % 2) * 0.6), 0.55, 0.5, 0, 0.25, STONE, seg=7)
# 기념비
m.box((-6, 0, 6), (2.0, 0.5, 1.2), STONE)
m.box((-6, 0.5, 6), (1.2, 2.6, 0.5), RK3)
m.box((0, 0.0, 9), (2.6, 0.04, 10), PATH)
# 굽은 소나무와 둥근 나무, 꽃 덤불
for x, z, k in [(-10, -6, "korpine"), (-13, 3, "korpine"), (8, -9, "korpine"), (14, -2, "round"), (-3, -11, "korpine"), (17, 12, "cherry"),
                (-18, 10, "round"), (-20, -4, "dark"), (4, 18, "round"), (-9, 17, "korpine"), (20, 2, "korpine")]:
    tree(m, x, z, rng, kind=k, h=rng.uniform(6, 9))
for _ in range(18):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(9, 22); x, z = r * np.cos(a), r * np.sin(a) * 0.9
    if abs(x) < 2 and z > 3: continue
    blob(m, x, 0.4, z, rng.uniform(0.6, 1.1), hexcol(["#5ea64c", "#e49ab0", "#f2c94c", "#4f8f4a"][rng.integers(0, 4)]), seg=6)
m.save(sys.argv[1] if len(sys.argv) > 1 else "neungheodae.glb", "neungheodae")
