"""강화 갑곶돈대를 코드로 만듭니다. (AI 생성 아님)

염하(강화해협)를 내려다보는 낮은 언덕 위의 네모난 돌 돈대입니다.
- 크기가 조금씩 다른 돌을 층층이 쌓은 성벽, 총구멍이 뚫린 여장(낮은 담), 앞면의 무지개(아치) 문
- 안마당의 잔디와 나무 바퀴 수레에 얹힌 옛 대포 3문, 깃발
- 언덕을 오르는 돌계단과 흙길, 안내판, 굽은 소나무와 덤불, 동쪽(바다 쪽) 갯바위
치수는 어림값입니다. 바다 쪽(동쪽)이 +x, 원점은 돈대 가운데입니다.
사용: python3 tools/make_gapgotdon.py assets/gapgotdon/gapgotdon.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(4)
C = {k: hexcol(v) for k, v in dict(grass="#7fae58", grass2="#6c9c4b", edge="#8d9a6a", dirt="#c2b28f", path="#cbbfa5",
    st1="#bdb4a2", st2="#a69d8b", st3="#cfc7b6", st4="#958c7b", cap="#8f877a", dark="#2b2a28", iron="#3a3d40", wood="#7a5838",
    wood2="#5e4329", flag="#c8322d", flag2="#f2e6c8", rock="#8f877a", rock2="#a39b8c", sign="#4b3a2a", sea="#6f9fb8").items()}

# 언덕 (바다 쪽은 조금 더 가파르게 떨어짐)
def hill(x, z): return max(0.0, 2.2 * np.exp(-((x / 26) ** 2 + (z / 22) ** 2)) - 0.1)
def gcol(x, z, t):
    c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.4 + z * 0.3))
    return mix(c, C["edge"], max(0, t - 0.7) / 0.3)
ground(m, lambda th: 40 + 5 * np.sin(3 * th + 1) + 3 * np.sin(7 * th), C["grass"], C["edge"], rings=8, seg=56, hfun=hill, colfun=gcol, drop=0.5)
# 바다 쪽 갯바위
for k in range(16):
    a = rng.uniform(-0.9, 0.9); r = rng.uniform(34, 41)
    blob(m, r * np.cos(a), -0.2, r * np.sin(a), rng.uniform(1.0, 2.4), C["rock"] if k % 2 else C["rock2"], seg=6)

# 돈대 성벽: 돌 하나하나를 조금씩 다르게
S, H, T = 20.0, 4.4, 2.2; base = hill(0, 0) - 0.3
m.box((0, base, 0), (S - 2 * T + 0.2, 0.9, S - 2 * T + 0.2), C["dirt"], top=C["grass"])
def wall(a, b, gap=None):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; yaw = -np.arctan2(d[1], d[0])
    rows = 5; rh = H / rows
    for r in range(rows):
        off = 0.0 if r % 2 == 0 else 0.6; t = -off
        while t < L:
            w = rng.uniform(0.9, 1.6); t1 = min(L, t + w); t0 = max(0, t)
            mid = (t0 + t1) / 2
            if not (gap and gap[0] < mid < gap[1] and r < 4):
                c = a + d * mid; col = [C["st1"], C["st2"], C["st3"], C["st4"]][rng.integers(0, 4)]
                m.box((c[0], base + r * rh, c[1]), (t1 - t0 - 0.06, rh - 0.05, T + rng.uniform(-0.05, 0.12)), col, yaw=yaw)
            t = t1
    # 여장: 총구멍(가운데 틈)이 있는 낮은 담
    n = int(L // 2.5)
    for k in range(n):
        c = a + d * (k + 0.5) * L / n; seglen = L / n
        for s in (-1, 1):
            cc = c + d * s * seglen * 0.28
            m.box((cc[0], base + H, cc[1]), (seglen * 0.42, 1.2, 0.8), C["st3"], yaw=yaw, top=C["cap"])
        m.box((c[0], base + H, c[1]), (seglen * 0.16, 0.45, 0.8), C["st3"], yaw=yaw)
h = S / 2 - T / 2
wall((-h, -h), (h, -h)); wall((h, -h), (h, h)); wall((-h, h), (-h, -h))
wall((h, h), (-h, h), gap=(8.0, 12.0))
# 무지개 문 (아치 돌을 반원으로)
for k in range(11):
    a = np.pi * k / 10; x = 1.85 * np.cos(a); y = base + 2.3 + 1.1 * np.sin(a)
    m.box((x, y, h), (0.55, 0.6, T + 0.25), C["st3"], yaw=-a + np.pi / 2)
for sx in (-1, 1): m.box((sx * 2.0, base, h), (0.55, 2.4, T + 0.25), C["st4"])
m.box((0, base + 2.6, h), (5.0, 1.8, T + 0.2), C["st2"])
m.box((0, base, h + 0.05), (3.4, 2.5, 0.1), C["dark"])
# 대포 (나무 바퀴 수레)
def cannon(x, z, yaw):
    c, s = np.cos(yaw), np.sin(yaw); R = lambda u, v, y: (x + u * c + v * s, y, z - u * s + v * c)
    y0 = base + 0.9
    m.box((x, y0 + 0.35, z), (1.9, 0.35, 1.0), C["wood"], yaw=yaw)
    for u in (-0.55, 0.55):
        for v in (-0.62, 0.62):
            p = R(u, v, 0); m.cyl((p[0], p[2]), 0.38, 0.38, y0, y0 + 0.12, C["wood2"], seg=10)
            ww = R(u, v * 1.02, 0)
            for kk in range(8):
                ang = kk * np.pi / 4
                m.beam((ww[0], y0 + 0.38, ww[2]), (ww[0] + 0.36 * np.cos(ang) * c, y0 + 0.38 + 0.36 * np.sin(ang), ww[2] - 0.36 * np.cos(ang) * s), 0.06, 0.06, C["wood2"])
    m.beam(R(-1.0, 0, y0 + 0.95), R(1.5, 0, y0 + 1.12), 0.42, 0.42, C["iron"]); m.beam(R(1.4, 0, y0 + 1.12), R(1.6, 0, y0 + 1.13), 0.55, 0.55, C["iron"])
    m.beam(R(-1.0, 0, y0 + 0.95), R(-1.25, 0, y0 + 0.92), 0.22, 0.22, C["iron"])
for x, z, a in [(5.5, -3.5, 0), (5.5, 3.0, 0), (-1, -5.6, np.pi / 2)]: cannon(x, z, a)
# 깃발
m.cyl((-5.5, -5.5), 0.08, 0.06, base + 0.9, base + 9, C["wood2"], seg=6)
m.quad(np.array([-5.5, base + 8.8, -5.5]), np.array([-3.0, base + 8.5, -5.3]), np.array([-3.0, base + 7.1, -5.3]), np.array([-5.5, base + 7.3, -5.5]), C["flag"])
# 언덕을 오르는 돌계단과 흙길 (남쪽 문 앞 → 아래로)
pts = smooth_path([(0, 13), (1, 18), (-3, 24), (-8, 30), (-12, 38)], n=24)
ribbon(m, pts, 2.6, 0.05, C["path"], C["dirt"], hfun=hill)
for k in range(6):
    z = h + 1.6 + k * 0.9; y = hill(0, z)
    m.box((0, y - 0.1, z), (3.4, 0.3 + (5 - k) * 0.0, 0.85), C["st3"] if k % 2 else C["st2"])
# 안내판
m.box((3.5, hill(3.5, 17), 17), (0.15, 1.2, 0.15), C["wood2"]); m.box((3.5, hill(3.5, 17) + 1.1, 17), (1.6, 1.0, 0.12), C["sign"])
# 나무와 덤불
spots = [(-20, -10, "korpine"), (-24, 4, "korpine"), (-16, 20, "korpine"), (14, 22, "round"), (-28, -18, "pine"), (20, -22, "korpine"),
         (-8, -24, "round"), (8, -26, "korpine"), (-30, 14, "pine"), (25, 12, "round")]
for x, z, k in spots: tree(m, x, z, rng, kind=k, y0=hill(x, z) - 0.1)
for _ in range(22):
    a = rng.uniform(0, 2 * np.pi); r = rng.uniform(15, 30); x, z = r * np.cos(a), r * np.sin(a)
    if abs(x) < 4 and z > 10: continue
    blob(m, x, hill(x, z) + 0.3, z, rng.uniform(0.7, 1.3), hexcol(["#4f8f4a", "#5ea64c", "#6aa84f"][rng.integers(0, 3)]), seg=6)
m.save(sys.argv[1] if len(sys.argv) > 1 else "gapgotdon.glb", "gapgotdon")
