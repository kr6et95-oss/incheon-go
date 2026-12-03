"""부평 지하호(함봉산 자락의 땅굴)를 코드로 만듭니다. (AI 생성 아님)

일제강점기 말, 조병창 공장을 땅속으로 옮기려고 산비탈을 수평으로 파 들어간 굴들입니다.
- 북쪽으로 솟은 산비탈과 깎인 바위 절개면
- 나무 기둥과 들보로 입구를 받친 굴 세 곳 (하나는 안전 철문과 안내판이 있는 탐방용 굴)
- 굴 앞 흙마당과 오솔길, 참나무·소나무 숲, 떨어진 낙엽
치수는 어림값입니다. 굴 입구 쪽(남쪽)이 +z, 원점은 탐방용 굴 앞 마당입니다.
사용: python3 tools/make_bupyeong_tunnel.py assets/bupyeong-tunnel/bupyeong-tunnel.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(45)
C = {k: hexcol(v) for k, v in dict(grass="#7c9e55", grass2="#6a8c49", leaf="#a8823f", leaf2="#8f6a35", dirt="#b39a76", dirt2="#a58d6b",
    rock="#8c8479", rock2="#9e968a", rock3="#776f65", dark="#141210", dark2="#24201c", wood="#6a4a30", wood2="#4f3624",
    iron="#3d4448", iron2="#5a6266", sign="#2f4a5a", sign2="#e8e2d4", rope="#d8c9a0", path="#c4b090").items()}

# 산비탈: 북쪽(-z)으로 갈수록 높아짐
def hill(x, z):
    base = 9.0 / (1 + np.exp((z + 15) / 1.8))                      # 바위벽 뒤(z < -12)에서 솟음
    return base + 2.5 * np.exp(-((x + 25) / 14) ** 2 - ((z + 22) / 12) ** 2) + 0.6 * np.sin(x * 0.15) * (base / 9)
def gcol(x, z, t):
    h = hill(x, z)
    if -13 < z < -8 and h > 1.0: c = mix(C["rock"], C["rock2"], 0.5 + 0.5 * np.sin(x * 0.9 + z))   # 절개면
    elif z > -4: c = mix(C["dirt"], C["dirt2"], 0.5 + 0.5 * np.sin(x * 0.6))
    else: c = mix(mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.2)), C["leaf"], 0.35 + 0.25 * np.sin(x * 0.5 - z * 0.4))
    return mix(c, hexcol("#8d9a6a"), max(0, t - 0.86) / 0.14)
ground(m, lambda th: 38 + 3 * np.sin(3 * th + 0.5) + 2 * np.sin(6 * th), C["grass"], C["grass2"], rings=10, seg=60, hfun=hill, colfun=gcol, drop=0.4)

# 바위 절개면: 굴 입구 뒤의 거의 수직인 바위벽
HOLES = [(0.0, 4.4, 3.4), (-15.0, 3.8, 3.0), (14.0, 4.0, 3.2)]
for k in range(28):
    x = -32 + k * 2.4 + rng.uniform(-0.3, 0.3)
    if x * x + 100 > 37 * 37: continue
    top = hill(x, -14) + rng.uniform(0.3, 1.2) + 1.5
    hole = next((hh for hx, hw, hh in HOLES if abs(x - hx) < hw / 2 + 1.0), None)
    y0 = hole + 0.6 if hole else 0.0
    for zz, dd in ((-9.6, 2.6), (-12.0, 2.6)):
        m.box((x, y0, zz - rng.uniform(0, 0.4)), (2.6, top - y0, dd), [C["rock"], C["rock2"], C["rock3"]][(k + int(zz)) % 3], yaw=rng.uniform(-0.08, 0.08))

for k in range(30):                                                                   # 바위벽 위 덤불과 담쟁이
    x = rng.uniform(-30, 30); blob(m, x, hill(x, -14) + 2.0 + rng.uniform(0, 0.8), rng.uniform(-12.5, -9.5), rng.uniform(0.8, 1.5), hexcol(["#5d8a45", "#6f8f42", "#8a6a3a", "#4f7a3a"][rng.integers(0, 4)]), seg=6)
for k in range(18):
    x = rng.uniform(-30, 30)
    if any(abs(x - hx) < hw / 2 + 1.2 for hx, hw, _ in HOLES): continue
    blob(m, x, rng.uniform(1.0, 4.5), -8.4, rng.uniform(0.4, 0.8), hexcol(["#4f7a3a", "#6b8a3e"][k % 2]), seg=5)
def tunnel(x, w=4.4, h=3.4, depth=7.0, gate=False):
    """바위벽에 뚫린 굴. 안은 어둡고, 입구는 나무 틀(가구식)로 받침."""
    z0 = -8.3
    m.box((x, 0, z0 - depth / 2 - 0.4), (w, h, depth), C["dark"])                    # 굴 안 어둠
    m.box((x, 0.01, z0 - 0.6), (w - 0.2, 0.02, 1.8), C["dark2"])
    for k in range(4):                                                                   # 안쪽 나무 틀이 점점 어두워짐
        zz = z0 - 0.3 - k * 1.6; sh = 1 - 0.22 * k; col = mix(C["wood"], C["dark"], 1 - sh)
        for sx in (-1, 1): m.box((x + sx * (w / 2 - 0.25), 0, zz), (0.32, h - 0.1, 0.32), col)
        m.box((x, h - 0.4, zz), (w - 0.1, 0.35, 0.35), col)
    for sx in (-1, 1): m.box((x + sx * (w / 2 + 0.05), 0, z0 + 0.2), (0.45, h + 0.2, 0.45), C["wood2"])
    m.box((x, h + 0.05, z0 + 0.2), (w + 1.1, 0.5, 0.5), C["wood2"])
    for k in range(5): blob(m, x + rng.uniform(-w / 2, w / 2), h + 0.9 + rng.uniform(0, 0.6), z0 - 0.4, rng.uniform(0.6, 1.0), C["rock2"] if k % 2 else C["rock"], seg=5)
    if gate:                                                                             # 안전 철문 (반쯤 열림)
        for k in range(9):
            xx = x - w / 2 + 0.3 + k * 0.24
            m.box((xx, 0, z0 + 0.55), (0.07, h - 0.5, 0.07), C["iron"])
        for yy in (0.3, h - 0.7): m.box((x - w / 4, yy, z0 + 0.55), (w / 2, 0.1, 0.1), C["iron2"])
        m.box((x + w / 4 + 0.6, 0, z0 + 1.6), (0.07, h - 0.5, 2.0), C["iron"], yaw=0.0)
    return z0

tunnel(0.0, gate=True)
tunnel(-15.0, w=3.8, h=3.0, depth=5.0)
tunnel(14.0, w=4.0, h=3.2, depth=6.0)
# 탐방 마당: 굴 앞 흙마당과 줄, 안내판
for sx in (-1, 1):
    for k in range(4):
        x = sx * (3.6 + k * 1.6); m.cyl((x, 1.5), 0.08, 0.08, 0, 0.9, C["wood2"], seg=6)
    m.beam((sx * 3.6, 0.8, 1.5), (sx * (3.6 + 4.8), 0.8, 1.5), 0.04, 0.04, C["rope"])
m.box((-5.5, 0, 3.6), (0.18, 1.3, 0.18), C["sign"]); m.box((-3.9, 0, 3.6), (0.18, 1.3, 0.18), C["sign"])
m.box((-4.7, 1.0, 3.6), (2.2, 1.4, 0.14), C["sign"]); m.box((-4.7, 1.14, 3.68), (1.9, 1.1, 0.04), C["sign2"])
for k in range(6): m.box((-5.3 + k * 0.25, 1.4, 3.72), (0.12, 0.05, 0.02), hexcol("#555555"))   # 글줄 느낌
# 오솔길 (마당 → 남쪽 공원 쪽)
pts = smooth_path([(0, 1), (2, 8), (-1, 15), (-6, 22), (-8, 34)], n=24)
ribbon(m, pts, 2.4, 0.05, C["path"], C["dirt2"], hfun=hill)
pts2 = smooth_path([(-15, -6), (-10, 0), (-4, 2)], n=10); ribbon(m, pts2, 1.4, 0.05, C["path"], hfun=hill)
pts3 = smooth_path([(14, -6), (9, 0), (4, 2)], n=10); ribbon(m, pts3, 1.4, 0.05, C["path"], hfun=hill)
# 숲: 산 위는 참나무와 소나무, 아래는 몇 그루
for _ in range(30):
    x = rng.uniform(-34, 34); z = rng.uniform(-34, -15)
    if x * x + z * z > 36 * 36: continue
    tree(m, x, z, rng, kind=["autumn", "round", "korpine", "dark"][rng.integers(0, 4)], h=rng.uniform(6, 9), y0=hill(x, z) - 0.2)
for x, z, k in [(-22, 10, "autumn"), (20, 12, "round"), (-14, 24, "dark"), (16, 26, "autumn"), (26, 2, "korpine"), (-28, 0, "round")]:
    tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8), y0=hill(x, z) - 0.1)
for _ in range(60):                                                                    # 낙엽
    x = rng.uniform(-30, 30); z = rng.uniform(-3, 30)
    m.cyl((x, z), rng.uniform(0.15, 0.35), 0.05, hill(x, z) + 0.02, hill(x, z) + 0.06, [C["leaf"], C["leaf2"], hexcol("#c07a3a")][rng.integers(0, 3)], seg=5)
for _ in range(14):
    x = rng.uniform(-30, 30); z = rng.uniform(4, 30)
    if abs(x) < 4: continue
    blob(m, x, hill(x, z) + 0.3, z, rng.uniform(0.6, 1.1), hexcol(["#5d8a45", "#6f8f42", "#8a7a3a"][rng.integers(0, 3)]), seg=6)
m.save(sys.argv[1] if len(sys.argv) > 1 else "bupyeong-tunnel.glb", "bupyeong-tunnel")
