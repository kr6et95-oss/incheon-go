"""강화 갑곶돈대를 코드로 만듭니다. (AI 생성 아님)

네모난 돌 성벽 위에 여장(낮은 담), 앞면의 무지개 모양 문, 안쪽 잔디 마당과 옛 대포, 바깥의 큰 나무를 단순하게 나타냈습니다.
치수는 어림값입니다. 바다 쪽(동쪽)이 +x, 원점은 돈대 가운데입니다.
사용: python3 tools/make_gapgotdon.py assets/gapgotdon/gapgotdon.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(4)
ST, ST2, ST3, CAP, GRASS, GRASS2, DARK, IRON, WOOD, LEAF, LEAF2, TRUNK, PATH = [hexcol(c) for c in (
    "#bdb4a2", "#a69d8b", "#cfc7b6", "#8f877a", "#7fae58", "#6c9c4b", "#2b2a28", "#3a3d40", "#7a5838", "#3f7a3a", "#5a9445", "#6b4f37", "#cbbfa5")]
m.box((0, -0.3, 0), (60, 0.3, 50), GRASS2)
S, H, T = 20.0, 4.2, 2.0                                            # 한 변, 성벽 높이, 두께
m.box((0, 0, 0), (S - 2 * T, 0.6, S - 2 * T), ST2, top=GRASS)       # 안마당 (흙을 돋운 높이)
def wall(a, b, gap=None):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L
    yaw = -np.arctan2(d[1], d[0]); n = int(L // 1.2)
    for k in range(n):                                                  # 돌 쌓기 (조금씩 다른 색)
        c = a + d * (k + 0.5) * L / n; t = (k + 0.5) * L / n
        if gap and gap[0] < t < gap[1]:
            m.box((c[0], 2.6, c[1]), (L / n + 0.02, H - 2.6, T), ST3, yaw=yaw); continue
        for r in range(3):
            m.box((c[0], r * H / 3, c[1]), (L / n + 0.02, H / 3 + 0.01, T + 0.06 * (r % 2)), [ST, ST2, ST3][(k + r) % 3], yaw=yaw)
    for k in range(int(L // 2.4)):                                      # 여장: 낮은 담 + 총안
        c = a + d * (k + 0.5) * L / int(L // 2.4)
        m.box((c[0], H, c[1]), (L / int(L // 2.4) - 0.5, 1.1, 0.7), ST3, yaw=yaw, top=CAP)
h = S / 2 - T / 2
wall((-h, -h), (h, -h)); wall((h, -h), (h, h)); wall((-h, h), (-h, -h))
wall((h, h), (-h, h), gap=(8.2, 11.8))                              # 앞(남쪽)면의 문
# 무지개 문(아치)
for k in range(9):
    a = np.pi * k / 8; x = 1.8 * np.cos(a); y = 1.9 + 1.0 * np.sin(a)
    m.box((x, y, h), (0.55, 0.5, T + 0.2), ST3)
m.box((0, 0, h), (3.6, 2.6, 0.1), DARK)
for sx in (-1, 1): m.box((sx * 1.95, 0, h), (0.6, 2.8, T + 0.2), ST3)
m.box((0, 0.0, h + 3), (3.2, 0.06, 6), PATH)
# 대포
def cannon(x, z, yaw):
    c, s = np.cos(yaw), np.sin(yaw); R = lambda u, y: (x + u * c, y, z - u * s)
    m.box((x, 0.6, z), (1.6, 0.35, 0.9), WOOD, yaw=yaw)
    for sv in (-1, 1):
        m.beam((x - s * sv * 0.5 + c * 0.4, 0.95, z - c * sv * 0.5 - s * 0.4), (x - s * sv * 0.55 + c * 0.4, 0.95, z - c * sv * 0.55 - s * 0.4), 0.6, 0.6, WOOD)
    m.beam(R(-0.9, 1.15), R(1.4, 1.3), 0.38, 0.38, IRON); m.beam(R(1.3, 1.3), R(1.5, 1.32), 0.48, 0.48, IRON)
for x, z, a in [(5.5, -3, 0), (5.5, 3, 0), (-5.5, -3, np.pi), (0, -5.5, np.pi / 2)]: cannon(x, z, a)
# 바깥 나무
def tree(x, z, hgt, r):
    m.cyl((x, z), 0.5, 0.35, 0, hgt * 0.5, TRUNK, seg=7)
    for k, (yy, rr) in enumerate([(0.5, 1.0), (0.7, 0.85), (0.88, 0.55)]):
        m.cyl((x, z), r * rr, r * rr * 0.6, hgt * yy - 0.5, hgt * yy + 2.0, LEAF if k % 2 else LEAF2, seg=9)
tree(-17, 12, 11, 5); tree(-20, -8, 9, 4); tree(16, 16, 8, 3.5)
m.save(sys.argv[1] if len(sys.argv) > 1 else "gapgotdon.glb", "gapgotdon")
