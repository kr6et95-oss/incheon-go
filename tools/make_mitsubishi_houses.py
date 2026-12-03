"""부평 미쓰비시 줄사택을 코드로 만듭니다. (AI 생성 아님)

일제강점기 미쓰비시제강 인천제작소 노무자 숙소로 지은, 여러 집이 한 지붕 아래 줄지어 붙은 단층 연립주택입니다.
- 길게 늘어선 집 네 채(10호짜리 2채, 4호짜리 2채): 한 지붕 아래 칸막이로 나뉜 작은 집들
- 오래되어 고쳐 쓴 지붕(검은 기와 + 군데군데 함석), 집마다 다른 문과 작은 창, 굴뚝
- 집 사이의 좁은 골목, 화분, 기억을 위한 안내판
치수는 어림값입니다. 남쪽이 +z, 원점은 골목 가운데입니다.
사용: python3 tools/make_mitsubishi_houses.py assets/mitsubishi-houses/mitsubishi-houses.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(33)
C = {k: hexcol(v) for k, v in dict(grass="#8aa866", grass2="#7a9858", lane="#bdb7a8", lane2="#aea898", wall="#d9d0bd", wall2="#c9bfa9",
    wall3="#b8ad96", plaster="#e6dfcf", base="#8d877b", roof="#4b4f55", roof2="#3d4146", tin="#6e8aa0", tin2="#a0564a", rust="#8d5a3a",
    wood="#7a5a3d", wood2="#5c4330", door1="#6f8f9a", door2="#a8785a", door3="#5d6f55", win="#3c4a52", frame="#e9e4d8", chim="#9a8f80",
    pot="#b5643c", plant="#4f8f4a", sign="#3b4148", sign2="#e8e2d4").items()}

def gcol(x, z, t):
    c = mix(C["lane"], C["lane2"], 0.5 + 0.5 * np.sin(x * 0.5 + z * 0.3))
    if t > 0.62: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.3))
    return mix(c, hexcol("#9a9a7a"), max(0, t - 0.88) / 0.12)
ground(m, lambda th: 40 + 3 * np.sin(3 * th) + 2 * np.sin(4 * th + 1), C["lane"], C["grass"], rings=8, seg=56, colfun=gcol, drop=0.3)

def row_house(cx, cz, n, unit=3.6, depth=6.0, h=2.7, flip=False, seed=0):
    """한 지붕 아래 n 칸의 집. 앞(문 쪽)은 flip=False 면 +z."""
    r = np.random.default_rng(seed); L = n * unit; s = -1 if flip else 1
    m.box((cx, 0, cz), (L + 0.4, 0.35, depth + 0.4), C["base"])
    m.box((cx, 0.35, cz), (L, h - 0.35, depth), C["wall2"])
    fz = cz + s * depth / 2
    for i in range(n):
        x0 = cx - L / 2 + i * unit; ux = x0 + unit / 2
        col = [C["wall"], C["plaster"], C["wall3"], C["wall"]][r.integers(0, 4)]
        m.box((ux, 0.35, fz), (unit - 0.08, h - 0.35, 0.12), col)                       # 집마다 조금씩 다른 앞벽
        m.box((x0, 0.35, fz + s * 0.05), (0.14, h - 0.2, 0.14), C["wood2"])            # 칸막이 기둥
        dx = ux - unit * 0.22
        m.box((dx, 0.35, fz + s * 0.08), (0.95, 1.9, 0.06), [C["door1"], C["door2"], C["door3"]][r.integers(0, 3)])
        m.box((dx, 2.25, fz + s * 0.1), (1.2, 0.08, 0.5), C["wood2"])                  # 문 위 작은 차양
        wx = ux + unit * 0.25
        m.box((wx, 1.15, fz + s * 0.08), (1.0, 0.9, 0.06), C["frame"]); m.box((wx, 1.22, fz + s * 0.11), (0.86, 0.76, 0.04), C["win"])
        m.box((wx, 1.58, fz + s * 0.14), (0.86, 0.05, 0.03), C["frame"]); m.box((wx, 1.22, fz + s * 0.14), (0.05, 0.76, 0.03), C["frame"])
        if r.random() < 0.6:                                                             # 문 앞 화분
            px = ux + r.uniform(-0.2, 0.9); pz = fz + s * 0.6
            m.cyl((px, pz), 0.22, 0.28, 0, 0.4, C["pot"], seg=6); blob(m, px, 0.62, pz, 0.32, C["plant"], seg=5)
    for x in (cx - L / 2, cx + L / 2):
        m.box((x, 0.35, cz), (0.14, h - 0.35, depth), C["wall3"])
    # 박공 지붕: 칸마다 기와/함석이 섞여 고쳐 쓴 흔적
    ye, yr, ov = h, h + 1.6, 0.6
    for i in range(n):
        x0 = cx - L / 2 + i * unit - (ov if i == 0 else 0); x1 = cx - L / 2 + (i + 1) * unit + (ov if i == n - 1 else 0)
        kind = r.choice(["tile", "tile", "tile", "tin", "tin2"])
        for sd in (1, -1):
            col = {"tile": C["roof"] if sd == 1 else C["roof2"], "tin": C["tin"], "tin2": C["tin2"]}[kind]
            a = np.array([x0, ye - 0.2, cz + sd * (depth / 2 + ov)]); b = np.array([x1, ye - 0.2, cz + sd * (depth / 2 + ov)])
            c = np.array([x1, yr, cz]); d = np.array([x0, yr, cz]); m.quad(a, b, c, d, col)
            if kind == "tile":
                for xx in np.arange(x0 + 0.3, x1, 0.45): m.beam((xx, ye - 0.15, cz + sd * (depth / 2 + ov)), (xx, yr + 0.05, cz), 0.08, 0.08, C["roof2"])
            else:
                for xx in np.arange(x0 + 0.25, x1, 0.5): m.beam((xx, ye - 0.15, cz + sd * (depth / 2 + ov)), (xx, yr + 0.05, cz), 0.05, 0.06, mix(col, [0, 0, 0], 0.2))
        if i % 2 == 0:                                                                   # 굴뚝
            m.box((x0 + unit * 0.7, yr - 0.6, cz - s * 1.2), (0.45, 1.3, 0.45), C["chim"], top=hexcol("#3a3a3a"))
    m.beam((cx - L / 2 - ov, yr + 0.05, cz), (cx + L / 2 + ov, yr + 0.05, cz), 0.3, 0.25, C["roof2"])
    for x in (cx - L / 2, cx + L / 2):                                                     # 박공벽
        m.tri(np.array([x, ye, cz - depth / 2]), np.array([x, ye, cz + depth / 2]), np.array([x, yr - 0.1, cz]), C["wall3"])

# 네 채: 위 두 채는 남쪽을, 아래 두 채는 북쪽을 보고 골목을 사이에 둠
row_house(-6.0, -9.0, 10, flip=False, seed=1)
row_house(10.0, 9.0, 4, flip=True, seed=2)
row_house(-14.0, 9.0, 4, flip=True, seed=3)
row_house(-4.0, -24.0, 10, flip=False, seed=4)
# 공동 수도와 빨랫줄
m.box((2.0, 0, 0.5), (0.9, 0.9, 0.6), hexcol("#9aa3a8")); m.cyl((2.0, 0.6), 0.05, 0.05, 0.9, 1.5, hexcol("#7b8288"), seg=6)
for x in (-16, -8): m.cyl((x, 2.2), 0.06, 0.06, 0, 2.3, C["wood2"], seg=6)
m.beam((-16, 2.2, 2.2), (-8, 2.2, 2.2), 0.03, 0.03, hexcol("#dddddd"))
for k, cc in enumerate(["#e07a5f", "#f2cc8f", "#81b29a", "#ffffff", "#3d5a80"]):
    m.box((-15 + k * 1.5, 1.4, 2.2), (0.9, 0.75, 0.04), hexcol(cc))
# 기억을 위한 안내판과 작은 꽃밭
m.box((18.0, 0, -2.0), (0.18, 1.2, 0.18), C["sign"]); m.box((19.4, 0, -2.0), (0.18, 1.2, 0.18), C["sign"])
m.box((18.7, 1.0, -2.0), (2.0, 1.2, 0.14), C["sign"]); m.box((18.7, 1.12, -1.92), (1.7, 0.9, 0.04), C["sign2"])
for x, z, c in [(16.5, 1.5, "#e2574c"), (21.0, 1.0, "#f3c64b")]:
    m.cyl((x, z), 1.2, 1.2, 0, 0.12, C["grass2"], seg=10); m.cyl((x, z), 1.0, 0.9, 0.1, 0.35, hexcol(c), seg=10)
# 둘레 나무 (동네 느낌)
for x, z, k in [(-30, -6, "round"), (-28, 20, "dark"), (26, 18, "round"), (28, -14, "dark"), (22, -28, "round"), (-24, -30, "dark"), (6, 26, "round")]:
    tree(m, x, z, rng, kind=k, h=rng.uniform(6, 8))
m.save(sys.argv[1] if len(sys.argv) > 1 else "mitsubishi-houses.glb", "mitsubishi-houses")
