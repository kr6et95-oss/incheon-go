"""계양산성과 계양산성박물관을 코드로 만듭니다. (AI 생성 아님)

계양산 기슭의 산성 전문 박물관과, 뒤쪽 산비탈을 따라 이어지는 삼국시대 돌성벽을 함께 나타냈습니다.
- 박물관: 돌성벽처럼 가로 줄눈이 있는 낮은 2층 건물, 유리 입구, 넓은 앞마당
- 앞마당의 둥근 집수정(물을 모으던 돌 우물) 모형과 『논어』 목간 조형물
- 뒤 산비탈: 능선을 따라 굽이치는 돌성벽과 바깥으로 튀어나온 치(雉), 소나무 숲
치수는 어림값입니다. 박물관 정면(남쪽)이 +z, 원점은 박물관 가운데입니다. 실제 산성은 박물관보다 더 산 위에 있습니다.
사용: python3 tools/make_gyeyang_fortress.py assets/gyeyang-fortress/gyeyang-fortress.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, ground, blob, tree, ribbon, smooth_path, mix
m = Mesh(); rng = np.random.default_rng(57)
C = {k: hexcol(v) for k, v in dict(grass="#7fae58", grass2="#6c9c4b", forest="#5f8f4a", forest2="#4f7f42", plaza="#d3cbb8", plaza2="#c3bba8",
    st1="#bdb4a2", st2="#a69d8b", st3="#cfc7b6", st4="#958c7b", facade="#b9ad98", facade2="#a39782", line="#8c806c", glass="#4b6f86",
    glass2="#7aa5bd", frame="#2f3438", roof="#6b6f72", wood="#a77d55", wood2="#7a5838", water="#5f8fa6", sign="#3b4148", sign2="#e8e2d4",
    path="#cbbfa5").items()}

# 산비탈: 북쪽(-z)으로 높아지는 계양산 기슭
def hill(x, z):
    return 14.0 / (1 + np.exp((z + 26) / 5.0)) + 1.5 * np.sin(x * 0.08) / (1 + np.exp((z + 22) / 4.0))
def gcol(x, z, t):
    if abs(x) < 30 and -14 < z < 24: c = mix(C["plaza"], C["plaza2"], 0.5 + 0.5 * np.sin(x * 0.8 + z * 0.5))
    elif z < -16: c = mix(C["forest"], C["forest2"], 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.2))
    else: c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.4))
    return mix(c, hexcol("#8d9a6a"), max(0, t - 0.86) / 0.14)
ground(m, lambda th: 48 + 3 * np.sin(3 * th + 0.3) + 2 * np.sin(5 * th), C["grass"], C["grass2"], rings=10, seg=64, hfun=hill, colfun=gcol, drop=0.4)

# ── 박물관 건물 ───────────────────────────────────────────────────────
BW, BD, BZ = 40.0, 16.0, -4.0
def stone_block(cx, cz, w, h, d, y0=0.0):
    m.box((cx, y0, cz), (w, h, d), C["facade"], top=C["roof"])
    for y in np.arange(y0 + 0.6, y0 + h - 0.2, 0.6):                                   # 성돌처럼 가로 줄눈
        m.box((cx, y, cz + d / 2 + 0.01), (w, 0.06, 0.04), C["line"])
    for k in range(int(w / 1.2)):                                                       # 엇갈린 세로 줄눈
        x = cx - w / 2 + (k + 0.5) * 1.2
        for j, y in enumerate(np.arange(y0, y0 + h - 0.6, 0.6)):
            m.box((x + (0.6 if j % 2 else 0), y + 0.05, cz + d / 2 + 0.01), (0.05, 0.5, 0.04), C["facade2"] if (k + j) % 3 else C["line"])
stone_block(-11.0, BZ, 18.0, 8.4, BD)                                                   # 왼쪽 큰 덩어리(전시실)
stone_block(13.0, BZ - 1.5, 14.0, 6.6, BD - 3)                                          # 오른쪽 낮은 덩어리
# 가운데 유리 로비
m.box((2.0, 0, BZ + 1.0), (10.0, 7.2, BD - 2), C["glass"], top=C["roof"])
for x in np.arange(-3.0, 7.1, 1.25): m.box((x, 0, BZ + 1.0 + (BD - 2) / 2 + 0.02), (0.1, 7.2, 0.1), C["frame"])
for y in (2.6, 5.0): m.box((2.0, y, BZ + 1.0 + (BD - 2) / 2 + 0.02), (10.0, 0.1, 0.1), C["frame"])
m.box((2.0, 0, BZ + 1.0 + (BD - 2) / 2 + 0.06), (3.0, 2.5, 0.06), C["glass2"])          # 입구 문
m.box((2.0, 7.2, BZ + 2.0), (12.0, 0.4, BD + 1), C["roof"])                              # 처마 판
m.box((2.0, 3.0, BZ + BD / 2 + 2.6), (12.0, 0.25, 3.4), C["roof"])                      # 입구 차양
for x in (-3.4, 7.4): m.cyl((x, BZ + BD / 2 + 4.0), 0.15, 0.15, 0, 3.0, C["frame"], seg=6)
# 왼쪽 덩어리 위 성가퀴(여장) 모양 장식
for k in range(12):
    x = -19.5 + k * 1.5
    m.box((x, 8.4, BZ + BD / 2 - 0.4), (1.0, 0.8, 0.8), C["st3"])
# 이름판
m.box((-11.0, 4.6, BZ + BD / 2 + 0.05), (9.0, 1.2, 0.1), C["sign"])
for k in range(7): m.box((-14.6 + k * 1.2, 4.9, BZ + BD / 2 + 0.12), (0.8, 0.6, 0.04), C["sign2"])

# ── 앞마당: 집수정 모형, 목간 조형물, 나무 데크 ─────────────────────────
WX, WZ = -12.0, 14.0
for k, r in enumerate((3.6, 3.0)):
    m.cyl((WX, WZ), r, r, -0.3 + 0.0 * k, 0.5 + 0.3 * k, C["st2"] if k == 0 else C["st1"], seg=20, cap=False)
m.cyl((WX, WZ), 2.6, 2.6, -0.2, 0.35, C["water"], seg=20)
for k in range(20):                                                                     # 돌 테두리
    a = 2 * np.pi * k / 20
    m.box((WX + 3.3 * np.cos(a), 0.6, WZ + 3.3 * np.sin(a)), (1.1, 0.35, 0.7), [C["st1"], C["st3"], C["st4"]][k % 3], yaw=-a)
# 『논어』 목간: 길쭉한 나무 막대 조형물
for k, (dx, h) in enumerate(((0, 5.0), (1.3, 4.2), (-1.3, 3.6))):
    m.box((14.0 + dx, 0.4, 14.0), (0.9, h, 0.25), C["wood"] if k == 0 else C["wood2"])
    for y in np.arange(0.9, h, 0.45): m.box((14.0 + dx, y, 14.14), (0.4, 0.12, 0.03), hexcol("#3a2a1c"))   # 글자 줄
m.box((14.0, 0, 14.0), (4.4, 0.4, 1.6), C["st2"], top=C["st3"])
# 가로수와 벤치
for x in (-26, -20, 20, 26):
    tree(m, x, 20, rng, kind="round", h=6.5)
for x in (-4, 8):
    m.box((x, 0.4, 18), (2.4, 0.08, 0.5), C["wood"]); m.box((x, 0, 18), (2.2, 0.4, 0.35), C["frame"])
ribbon(m, smooth_path([(2, 10), (2, 24), (0, 34), (-4, 46)], n=18), 5.0, 0.04, C["path"])

# ── 뒤 산비탈의 계양산성 돌성벽 ─────────────────────────────────────────
wall_pts = smooth_path([(-44, -26), (-30, -30), (-16, -27), (-4, -31), (10, -29), (22, -33), (36, -28), (44, -22)], n=60)
for k in range(len(wall_pts) - 1):
    a, b = np.array(wall_pts[k]), np.array(wall_pts[k + 1]); mid = (a + b) / 2; d = b - a; L = np.linalg.norm(d)
    if np.linalg.norm(mid) > 46: continue
    yaw = -np.arctan2(d[1], d[0]); y0 = hill(*mid) - 1.2
    for r in range(4):                                                                  # 돌을 층층이
        off = 0.3 * (r % 2)
        m.box((mid[0] + off * np.cos(yaw), y0 + r * 0.75, mid[1] - off * np.sin(yaw)), (L + 0.05, 0.72, 1.8 - 0.1 * r),
              [C["st1"], C["st2"], C["st3"], C["st4"]][(k + r) % 4], yaw=yaw)
    if k % 3 == 0: m.box((mid[0], y0 + 3.0, mid[1]), (L * 0.7, 0.6, 1.2), C["st3"], yaw=yaw)
# 치(雉): 성벽 바깥으로 네모나게 튀어나온 곳 두 군데
for cx, cz in ((-16, -24.5), (10, -26.0)):
    y0 = hill(cx, cz) - 1.0
    for r in range(4):
        m.box((cx, y0 + r * 0.75, cz), (6.0 - 0.15 * r, 0.72, 5.0 - 0.15 * r), [C["st2"], C["st1"], C["st4"], C["st3"]][r])
# 숲 (소나무와 참나무), 성벽 앞 산책로
for _ in range(38):
    x = rng.uniform(-44, 44); z = rng.uniform(-46, -18)
    if x * x + z * z > 46 * 46: continue
    if any(np.hypot(x - p[0], z - p[1]) < 2.6 for p in wall_pts[::3]): continue
    tree(m, x, z, rng, kind=["korpine", "korpine", "round", "dark", "autumn"][rng.integers(0, 5)], h=rng.uniform(6, 9), y0=hill(x, z) - 0.2)
ribbon(m, smooth_path([(2, -12), (6, -18), (2, -24), (-2, -30), (-6, -40)], n=20), 1.8, 0.06, C["path"], hfun=hill)
for x, z in [(-34, 6), (34, 2), (-38, -8), (36, -12), (-30, 30), (32, 28)]:
    tree(m, x, z, rng, kind=["round", "dark", "cherry"][rng.integers(0, 3)], h=rng.uniform(6, 8), y0=hill(x, z) - 0.1)
m.save(sys.argv[1] if len(sys.argv) > 1 else "gyeyang-fortress.glb", "gyeyang-fortress")
