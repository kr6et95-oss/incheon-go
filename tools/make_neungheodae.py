"""연수구 능허대 공원을 코드로 만듭니다. (AI 생성 아님)

바위 언덕 위의 작은 기와 정자(능허정), 앞쪽 연못과 돌다리, 기념비, 소나무를 단순하게 나타냈습니다.
치수는 어림값입니다. 원점은 정자 아래 언덕 가운데입니다.
사용: python3 tools/make_neungheodae.py assets/neungheodae/neungheodae.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(7)
GR, GR2, RK, RK2, RK3, WAT, POST, RED, GRN, TILE, TILE2, STONE, TRUNK, PINE, PINE2, PATH = [hexcol(c) for c in (
    "#86b45e", "#73a250", "#a39a8c", "#8d857a", "#b8b0a2", "#5b9fc0", "#8a3b2a", "#b4523a", "#3f7f6b", "#4a4d52", "#5d6168", "#d6d0c2", "#6b4f37", "#2f6a3a", "#3f7e45", "#cdbf9f")]
m.box((0, -0.3, 0), (46, 0.3, 40), GR2)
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
m.cyl((9, 8), 5, 5, 0.0, 0.08, WAT, seg=20)
for k in range(14):
    a = 2 * np.pi * k / 14; m.cyl((9 + 5.2 * np.cos(a), 8 + 5.2 * np.sin(a)), 0.6, 0.45, 0, 0.6, RK3, seg=6)
for k in range(4):
    m.cyl((5 + k * 1.3, 8 + (k % 2) * 0.6), 0.55, 0.5, 0, 0.25, STONE, seg=7)
# 기념비
m.box((-6, 0, 6), (2.0, 0.5, 1.2), STONE)
m.box((-6, 0.5, 6), (1.2, 2.6, 0.5), RK3)
m.box((0, 0.0, 9), (2.6, 0.04, 10), PATH)
# 소나무
def pine(x, z, h, r, lean=0.0):
    m.beam((x, 0, z), (x + lean, h * 0.65, z), 0.5, 0.5, TRUNK)
    for k, (yy, rr) in enumerate([(0.55, 1.0), (0.72, 0.8), (0.88, 0.5)]):
        m.cyl((x + lean, z), r * rr, r * rr * 0.5, h * yy, h * yy + 1.3, PINE if k % 2 else PINE2, seg=8)
for x, z, h, r, l in [(-10, -6, 11, 3.4, 0.8), (-13, 3, 9, 3, -0.5), (8, -9, 10, 3.2, 1), (14, -2, 8, 2.6, 0), (-3, -11, 9, 3, -0.6), (17, 12, 7, 2.4, 0)]:
    pine(x, z, h, r, l)
m.save(sys.argv[1] if len(sys.argv) > 1 else "neungheodae.glb", "neungheodae")
