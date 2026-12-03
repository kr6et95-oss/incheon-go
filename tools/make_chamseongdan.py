"""마니산 참성단을 코드로 만듭니다. (AI 생성 아님)

알려진 모양을 따랐습니다: 자연석을 쌓아 만든 제단으로 아래는 둥글고(지름 약 8.7m) 위는 네모(한 변 약 6.6m)입니다.
그 둘레에 지도에서 알아보기 쉽도록 마니산 꼭대기의 바위 능선(풀과 굽은 소나무), 제단을 두른 낮은 울타리,
능선을 따라 오르는 나무 계단길과 쉼터 데크를 덧붙였습니다. 높이는 실제(472m)보다 훨씬 낮게 줄였습니다.
사용: python3 tools/make_chamseongdan.py assets/chamseongdan/chamseongdan.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
rng = np.random.default_rng(7); m = Mesh()
ROCK = [hexcol(c) for c in ("#8d8a80", "#9a968a", "#7f7c73", "#a39f92", "#88857b")]
G = {k: hexcol(v) for k, v in dict(rock="#8f8c82", rock2="#a5a196", rock3="#77746b", grass="#7fa055", grass2="#93b36a", edge="#8d9a6a",
     wood="#9a7350", wood2="#6e5036", fence="#5d4a38").items()}
# 바위 능선: 동서로 길게 이어지는 봉우리, 꼭대기는 제단 자리로 평평
PEAK = 3.2
def hgt(x, z):
    ridge = np.exp(-(z / 14.0) ** 2) * np.exp(-(x / 36.0) ** 2)
    h = 9.0 * ridge - 6.0 + 0.7 * np.sin(x * 0.45) * np.sin(z * 0.6) + 0.5 * np.sin(x * 0.9 + z * 0.3)
    if np.hypot(x, z) < 7.5: h = PEAK - 0.05
    return max(h, -6.0)
def gcol(x, z, t):
    h = hgt(x, z); g = 0.5 + 0.5 * np.sin(x * 0.23 + z * 0.41) * np.cos(x * 0.13 - z * 0.2)
    if h > 0.5 or g < 0.35: c = mix(G["rock"], G["rock2"], g)
    else: c = mix(G["grass"], G["grass2"], g)
    if np.hypot(x, z) < 7.5: c = mix(G["rock2"], G["rock"], 0.3)
    return mix(c, G["edge"], max(0, t - 0.8) / 0.2)
ground(m, lambda th: 44 * (0.55 + 0.45 * abs(np.cos(th))) + 4 * np.sin(5 * th), G["rock"], G["edge"], rings=18, seg=72, hfun=hgt, colfun=gcol, y=0.0, drop=0.4)
for _ in range(40):                                              # 튀어나온 바위
    x, z = rng.uniform(-36, 36), rng.uniform(-14, 14)
    if np.hypot(x, z) < 9: continue
    blob(m, x, hgt(x, z) + 0.2, z, rng.uniform(0.8, 2.2), [G["rock"], G["rock2"], G["rock3"]][rng.integers(0, 3)], seg=5)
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
# 제단 둘레 낮은 나무 울타리
for k in range(28):
    a = 2 * np.pi * k / 28; r = 7.2; x, z = r * np.cos(a), r * np.sin(a)
    if abs(a - np.pi / 2) < 0.2: continue
    m.box((x, Y, z), (0.15, 1.0, 0.15), G["fence"])
    a2 = 2 * np.pi * (k + 1) / 28
    if abs(a2 - np.pi / 2) >= 0.2: m.beam((x, Y + 0.9, z), (r * np.cos(a2), Y + 0.9, r * np.sin(a2)), 0.08, 0.08, G["fence"])
# 능선을 따라 오르는 나무 계단길 (남동쪽에서 제단 앞으로)
pts = smooth_path([(0, 7.5), (6, 11), (16, 10), (26, 6), (38, 3)], n=36)
for i in range(len(pts) - 1):
    a, b = np.array(pts[i]), np.array(pts[i + 1]); c = (a + b) / 2; d = b - a; yaw = -np.arctan2(d[1], d[0])
    y = max(hgt(*c), -5.5) + 0.25
    m.box((c[0], y, c[1]), (np.linalg.norm(d) + 0.05, 0.18, 1.9), G["wood"] if i % 2 else G["wood2"], yaw=yaw)
    if i % 3 == 0:
        n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6)
        for s_ in (-1, 1):
            p = c + n * s_ * 1.0; m.box((p[0], y, p[1]), (0.1, 1.0, 0.1), G["wood2"])
# 쉼터 데크
dx_, dz_ = 18, 13; dy = hgt(dx_, dz_) + 0.3
m.box((dx_, dy, dz_), (6, 0.2, 4), G["wood"]); [m.box((dx_ + u, dy - 1.2, dz_ + v), (0.25, 1.4, 0.25), G["wood2"]) for u in (-2.7, 2.7) for v in (-1.8, 1.8)]
# 굽은 소나무와 덤불 (바위 틈)
for x, z in [(-14, 6), (-20, -5), (-28, 4), (12, -7), (22, -4), (-8, -10), (30, -6), (-34, -2), (8, 14), (-18, 12)]:
    tree(m, x, z, rng, kind="korpine", h=rng.uniform(4.5, 6.5), y0=hgt(x, z) - 0.1)
for _ in range(26):
    x, z = rng.uniform(-38, 38), rng.uniform(-16, 16)
    if np.hypot(x, z) < 9: continue
    blob(m, x, hgt(x, z) + 0.3, z, rng.uniform(0.6, 1.2), hexcol(["#4f8f4a", "#5ea64c", "#6f9a45"][rng.integers(0, 3)]), seg=6)
m.save(sys.argv[1] if len(sys.argv) > 1 else "chamseongdan.glb", "chamseongdan")
