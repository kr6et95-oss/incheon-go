"""마니산 참성단을 코드로 만듭니다. (AI 생성 아님)

알려진 모양을 따랐습니다: 자연석을 쌓아 만든 제단으로 아래는 둥글고 위는 네모납니다. 크기(아래 지름 약 8.7m, 위 한 변 약 6.6m)는 자료마다 달라 어림값입니다.
산꼭대기 바위 둔덕과 오르는 돌계단은 지도에서 알아보기 쉽게 덧붙인 것입니다.
사용: python3 tools/make_chamseongdan.py assets/chamseongdan/chamseongdan.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
rng = np.random.default_rng(7); m = Mesh()
ROCK = [hexcol(c) for c in ("#8d8a80", "#9a968a", "#7f7c73", "#a39f92", "#88857b")]
# 산꼭대기 바위 둔덕
for r, y in [(10.5, 0.0), (8.8, 1.0), (7.2, 2.0)]:
    ring = [((r + rng.uniform(-0.8, 0.8)) * np.cos(a), (r + rng.uniform(-0.8, 0.8)) * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 15)[:-1]]
    m.prism(ring, y - 3, y + 1.2, hexcol("#6f7466"), top=hexcol("#7c8270"))
Y = 3.2
def stone_ring(radius, y0, y1, rows):
    hh = (y1 - y0) / rows
    for k in range(rows):
        n = int(2 * np.pi * radius / 1.1); off = rng.uniform(0, 1)
        for j in range(n):
            a = 2 * np.pi * (j + off) / n; rr = radius - 0.35 + rng.uniform(-0.08, 0.08)
            m.box((rr * np.cos(a), y0 + k * hh, rr * np.sin(a)), (1.0, hh * 0.96, 0.8), ROCK[rng.integers(5)], yaw=-a + np.pi / 2)
# 아래 둥근 단 (지름 8.7m)
stone_ring(4.35, Y, Y + 1.5, 4); m.cyl((0, 0), 4.0, 4.0, Y, Y + 1.5, hexcol("#8a877d"), seg=28, top=hexcol("#a19d8f"))
# 위 네모 단 (한 변 6.6m) — 둥근 단 뒤쪽에 걸쳐 올라갑니다
SQ, H2 = 6.6, 2.6; cz = -1.2; hh = H2 / 6
for k in range(6):
    for side in range(4):
        n = 6
        for j in range(n):
            t = (j + 0.5 + (k % 2) * 0.5 - 0.25) / n * SQ - SQ / 2; t = float(np.clip(t, -SQ / 2 + 0.5, SQ / 2 - 0.5))
            x, z = [(t, -SQ / 2 + 0.35), (SQ / 2 - 0.35, t), (t, SQ / 2 - 0.35), (-SQ / 2 + 0.35, t)][side]
            m.box((x, Y + 1.5 + k * hh, z + cz), (1.1, hh * 0.96, 0.75), ROCK[rng.integers(5)], yaw=0 if side % 2 == 0 else np.pi / 2)
m.box((0, Y + 1.5, cz), (SQ - 0.8, H2, SQ - 0.8), hexcol("#8a877d"), top=hexcol("#a8a496"))
# 돌계단 (앞쪽 = 남쪽)
for s in range(9):
    m.box((0, Y + 1.5 + s * H2 / 9, cz + SQ / 2 + 2.6 - s * 0.3), (1.8, H2 / 9, 0.32), hexcol("#b0ac9e"))
# 향로와 소사나무
m.box((0, Y + 1.5 + H2, cz), (0.9, 0.5, 0.9), hexcol("#5d5a52")); m.cyl((0, cz), 0.35, 0.45, Y + 2.0 + H2, Y + 2.5 + H2, hexcol("#4a4741"), seg=10)
m.cyl((2.4, cz - 2.2), 0.14, 0.1, Y + 1.5 + H2, Y + 3.3 + H2, hexcol("#5b4a3a"), seg=6)
for dx, dy, dz, r in [(0, 0, 0, 1.1), (0.7, 0.3, 0.2, 0.8), (-0.6, 0.2, -0.3, 0.85), (0.1, 0.7, -0.1, 0.7)]:
    m.cyl((2.4 + dx, cz - 2.2 + dz), r, r * 0.4, Y + 3.0 + H2 + dy, Y + 3.9 + H2 + dy, hexcol("#4f7a45"), seg=8, top=hexcol("#5e8a52"))
m.save(sys.argv[1] if len(sys.argv) > 1 else "chamseongdan.glb", "chamseongdan")
