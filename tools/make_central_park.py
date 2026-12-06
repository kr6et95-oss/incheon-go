"""송도 센트럴파크(해수 공원)의 서쪽 수로 구간을 코드로 만듭니다. (AI 생성 아님)

바닷물을 끌어온 수로의 서쪽 끝(웨스트보트하우스 부근)에서 동쪽으로 약 600m 를 지도의 실제 물길에 맞춰 만들었습니다.
수로 중심선과 폭은 지도(OpenStreetMap)의 물 영역을 재서 잡았고, 나머지는 어림값입니다.
- 땅보다 낮게 파인 물길(가운데 짙은 물), 계단식 돌 호안과 갓돌, 양쪽 산책로·잔디밭
- 웨스트보트하우스(물결 지붕)와 선착장·카약, 수상택시, 달 보트, 토끼섬, 분수, 물가 계단 테라스
- 아치 다리 2개, 가로등·벤치·갈대·수련, 줄지은 벚나무와 숲, 꽃밭, 사슴 우리, 산책하는 시민
좌표: x = 동쪽, z = 남쪽 (미터), 원점 = 지도 위 기준점(웨스트보트하우스 부근).
배(카약·수상택시·달 보트)와 분수 물줄기는 '걸어 보기'에서 움직이도록 따로 central-park-movers.glb 에 노드 하나씩 저장합니다(2026-12-06).
지도에서는 두 파일을 함께 붙여 예전과 같은 모습으로 보이고, 걸어 보기(walk-3d.js)는 노드를 움직입니다.
movers 파일의 extras 에는 수로 중심선(canal)과 걸어 보기 장소(spots)도 들어 있어요.
사용: python3 tools/make_central_park.py assets/central-park/central-park.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, save_parts
from figures import (standing_person, seated_person, paddle_arms, kayak_hull, canoe_shell, canoe_trim, moon_boat,
                     water_taxi, water_taxi_glass, family_boat, fountain_jet, deer as deer_model, rabbit as rabbit_model, sphere, lathe, HAIR, SKIN, HAIR_STYLES)
from walkkit import Rand, shade, tree as wtree, reeds as wreeds, tuft, wildflower, add_walkers, bicycle
m = Mesh(); rng = np.random.default_rng(11); WR = Rand(77)
PARTS = []                                                        # 움직이는 조각: (이름, 모양 키, Mesh, 위치, yaw, extras)
def build(fn, *a):
    """fn 이 그리는 모양을 공원(m) 대신 새 Mesh 에 그려 돌려줍니다(제자리 기준 좌표로)."""
    global m
    keep, m = m, Mesh(); fn(*a); out = m; m = keep; return out
C = {k: hexcol(v) for k, v in dict(
    grass="#8cc063", grass2="#7db456", deep="#2f7fa8", water="#4597bf", shallow="#6bb3cf", foam="#d9eef5",
    stone="#b9b2a4", stone2="#a39c8f", coping="#dcd6c9", path="#e2d8c2", path2="#d3c7ae", deck="#9a7350", deck2="#7e5c3f",
    white="#f4f2ee", roof="#e9e6df", glass="#8cc2d8", glass2="#a9d3e3", frame="#4e5a66", hull="#2a6ea6", stripe="#f2b134",
    trunk="#6b4f37", leaf="#3f8a42", leaf2="#5ea64c", leaf3="#7cbf5a", pink="#f2b5c8", pink2="#e898b2", pine="#2f6a3a",
    reed="#9cb85a", flowerR="#e2574c", flowerY="#f3c64b", flowerV="#9a6cc8", lamp="#3b4148", light="#fff2b0",
    bench="#a07a55", fence="#8b6a48", deer="#b07c4f", deer2="#8d5f3a", kayakR="#e4533f", kayakY="#f1c232").items()}

# ── 수로 중심선 (지도에서 잰 값: 경도·위도 → 기준점에서의 미터) ────────────
LON0, LAT0 = 126.63046, 37.39391; KX, KY = 88402.0, 110950.0
REAL = [(126.6287, 37.393955, 32), (126.6292, 37.39403, 33), (126.6296, 37.39408, 35), (126.6300, 37.39415, 37), (126.6304, 37.39421, 38),
        (126.6308, 37.39426, 39), (126.6312, 37.39434, 32), (126.6316, 37.39446, 24), (126.6320, 37.39452, 22), (126.6324, 37.39458, 22),
        (126.6328, 37.39465, 20), (126.6332, 37.39469, 18), (126.6336, 37.39475, 18), (126.6340, 37.39482, 20), (126.6344, 37.39484, 25),
        (126.6348, 37.39490, 27), (126.6352, 37.39496, 27), (126.6356, 37.39501, 28)]
ctrl = np.array([((lo - LON0) * KX, -(la - LAT0) * KY) for lo, la, _ in REAL]); wid = np.array([w for _, _, w in REAL], float)
d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ctrl, axis=0), axis=1))])
S = np.arange(0, d[-1] + 0.01, 4.0)
PX = np.interp(S, d, ctrl[:, 0]); PZ = np.interp(S, d, ctrl[:, 1]); HWs = np.interp(S, d, wid) / 2 + 1.0
for _ in range(4):                                                # 부드럽게
    PX[1:-1] = (PX[:-2] + 2 * PX[1:-1] + PX[2:]) / 4; PZ[1:-1] = (PZ[:-2] + 2 * PZ[1:-1] + PZ[2:]) / 4; HWs[1:-1] = (HWs[:-2] + 2 * HWs[1:-1] + HWs[2:]) / 4
TX, TZ = np.gradient(PX), np.gradient(PZ); L = np.hypot(TX, TZ); TX, TZ = TX / L, TZ / L
NX, NZ = -TZ, TX                                                  # 남쪽(+z) 을 향하는 법선
NS = len(S)
def at(i, dd):                                                    # i 번째 점에서 dd 만큼 떨어진 곳 (x, z)
    return np.array([PX[i] + NX[i] * dd, PZ[i] + NZ[i] * dd])
def near(x):                                                      # x 에 가장 가까운 중심선 번호
    return int(np.argmin(np.abs(PX - x)))
def yaw_at(i): return -np.arctan2(TZ[i], TX[i])
WY = -0.75
def band(f0, f1, y0, y1, col, col2=None, i0=0, i1=None):
    """f(i) = 중심에서 떨어진 거리(함수). 두 거리 사이의 띠를 수로를 따라 붙입니다."""
    i1 = NS - 1 if i1 is None else i1
    for i in range(i0, i1):
        a0, a1 = at(i, f0(i)), at(i + 1, f0(i + 1)); b1, b0 = at(i + 1, f1(i + 1)), at(i, f1(i))
        m.quad(np.array([a0[0], y0, a0[1]]), np.array([a1[0], y0, a1[1]]), np.array([b1[0], y1, b1[1]]), np.array([b0[0], y1, b0[1]]), col2 if (col2 and i % 2) else col)
H = lambda off, s: (lambda i: s * (HWs[i] + off))
for s in (-1, 1):
    band(lambda i: 0, H(-HWs.min() * 0.55, s) if False else (lambda i, s=s: s * HWs[i] * 0.45), WY - 0.02, WY - 0.02, C["deep"])
    band(lambda i, s=s: s * HWs[i] * 0.45, H(-1.5, s), WY - 0.02, WY, C["water"])
    band(H(-1.5, s), H(0, s), WY, WY, C["shallow"])
    band(H(0, s), H(0.6, s), WY - 0.1, -0.35, C["stone"], C["stone2"])
    band(H(0.6, s), H(1.0, s), -0.35, -0.35, C["stone2"])
    band(H(1.0, s), H(1.4, s), -0.35, 0.08, C["stone"], C["stone2"])
    band(H(1.4, s), H(2.0, s), 0.08, 0.08, C["coping"])
    band(H(2.0, s), H(2.6, s), 0.02, 0.02, C["grass2"])
    band(H(2.6, s), H(6.0, s), 0.04, 0.04, C["path"], C["path2"])
    band(H(6.0, s), H(26, s), 0.0, 0.0, C["grass"])
    band(H(26, s), H(29, s), 0.0, -0.3, C["grass2"])
# 서쪽 끝(수로가 시작되는 곳) 돌 벽과 넓은 계단 광장
for k in range(-12, 13):
    q = at(0, k * (HWs[0] + 2) / 12) - np.array([TX[0], TZ[0]]) * 0.5
    m.box((q[0], WY, q[1]), (1.2, 0.9, (HWs[0] + 2) / 12 * 1.05), C["stone2"] if k % 2 else C["stone"], yaw=yaw_at(0))
for st in range(4):
    q0 = np.array([PX[0], PZ[0]]) - np.array([TX[0], TZ[0]]) * (2 + st * 1.6)
    m.box((q0[0], 0.02 + st * 0.0, q0[1]), (1.6, 0.1 + (3 - st) * 0.05, 2 * HWs[0] + 6), C["coping"] if st % 2 else C["path"], yaw=yaw_at(0))
# 물결
for _ in range(110):
    i = rng.integers(0, NS); q = at(i, rng.uniform(-0.85, 0.85) * HWs[i])
    m.box((q[0], WY + 0.005, q[1]), (rng.uniform(0.8, 2.2), 0.01, 0.12), C["foam"], yaw=yaw_at(i) + rng.uniform(-0.15, 0.15))

# ── 작은 도구 ───────────────────────────────────────────────
def blob(x, y, z, r, col, seg=6):
    ys = [-1, -0.55, 0.15, 0.75, 1]; rs = [0, 0.82, 1, 0.66, 0]
    for k in range(4):
        m.cyl((x, z), r * rs[k] + 1e-3, r * rs[k + 1] + 1e-3, y + r * ys[k], y + r * ys[k + 1], col, seg=seg, cap=False)
CHERRY = [hexcol(c) for c in ("#f4c1d0", "#eeaac0", "#f8d6df")]
def tree(x, z, kind, simple=False):
    """나무 (walkkit): 둥근 나무·벚나무는 가지가 갈라지고 잎 덩이가 모인 모양. 소나무는 층층 원뿔(아래는 그늘색)."""
    if kind == "pine":
        h = rng.uniform(6, 8.5)
        m.cyl((x, z), 0.26, 0.18, 0, h * 0.35, C["trunk"], seg=6)
        for k in range(4):
            y0 = h * (0.2 + k * 0.17); rr = 2.4 * (1 - k * 0.21); col = C["pine"] if k % 2 else hexcol("#3a7a45")
            m.cyl((x, z), rr, rr * 0.9, y0 - 0.25, y0, shade(col, 0.3), seg=9, cap=False)
            m.cyl((x, z), rr, 0.05, y0, y0 + 2.2 * (1 - k * 0.12), col, seg=9)
        return
    wtree(m, x, z, WR, kind="round", leaves=CHERRY if kind == "cherry" else None, puffs=4 if simple else 7)
def lamp(x, z):
    """공원 가로등: 가늘어지는 검은 기둥, 위에 유리 등과 둥근 갓."""
    lathe(m, x, z, [(0.11, 0.0), (0.085, 0.4), (0.065, 3.35), (0.05, 3.5)], C["lamp"], seg=8)
    lathe(m, x, z, [(0.1, 3.45), (0.19, 3.6), (0.19, 3.95), (0.1, 4.04)], C["light"], seg=10)
    lathe(m, x, z, [(0.05, 3.98), (0.3, 4.03), (0.28, 4.1), (0.04, 4.28)], C["lamp"], seg=10)
def bench(x, z, yaw):
    m.box((x, 0.4, z), (1.8, 0.08, 0.5), C["bench"], yaw=yaw); m.box((x, 0, z), (1.6, 0.4, 0.35), C["lamp"], yaw=yaw)
PANT_COLS = [hexcol(c) for c in ("#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#c9b79c")]
def person(x, z, col, y=0.0, sit=False, face=None):
    """산책하는 시민 (figures.standing_person). sit=True 면 돗자리·계단에 앉은 사람."""
    yaw = rng.uniform(0, 2 * np.pi) if face is None else np.arctan2(-(face[1] - z), face[0] - x) + rng.uniform(-0.3, 0.3); kid = rng.random() < 0.25; sc = rng.uniform(0.68, 0.76) if kid else rng.uniform(0.95, 1.05)
    skin, hair, pants = SKIN[rng.integers(0, 3)], HAIR[rng.integers(0, 4)], PANT_COLS[rng.integers(0, 5)]
    style = str(rng.choice(HAIR_STYLES)); sleeve = "long" if rng.random() < 0.4 else "short"
    if sit:
        seated_person(m, x, y, z, yaw, hexcol(col), pants, skin=skin, hair=hair, scale=sc, style=style, sleeve=sleeve)
    else:
        bag = hexcol(str(rng.choice(["#6b4f3a", "#2f2f35", "#c7a27c"]))) if rng.random() < 0.3 else None
        standing_person(m, x, y, z, yaw, hexcol(col), pants, skin=skin, hair=hair, scale=sc,
                        pose=int(rng.choice([0, 0, 1, 2, 2])), skirt=bool(style in ("long", "pony") and rng.random() < 0.5),
                        style=style, sleeve=sleeve, bag=bag)
# ── 배에 탄 사람·배 모양 (tools/figures.py, 2026-12-06 다시 만듦) ──────────────
PADDLE_BLADE = hexcol("#f2c230"); PANTS = hexcol("#2f3b4c")                # 사진처럼 노란 노 날, 검은 자루
CANOE_GLASS, CANOE_RIM, CANOE_SEAT = hexcol("#cdeaf2"), hexcol("#2c3036"), hexcol("#3a3f46")
def kayak_empty(col):
    """선착장에 묶인 빈 카약: 갑판 위에 노가 비스듬히 놓여 있어요."""
    kayak_hull(m, col, y0=WY)
    m.beam((-0.95, WY + 0.31, 0.16), (0.95, WY + 0.31, -0.16), 0.04, 0.04, hexcol("#2a2d31"))
    for u, v in ((-1.15, 0.2), (1.15, -0.2)):
        m.box((u, WY + 0.29, v), (0.42, 0.025, 0.15), PADDLE_BLADE, yaw=0.17)
def canoe_empty():
    """선착장에 묶인 빈 투명 카약의 테두리·좌석 (투명 몸통은 따로)."""
    canoe_trim(m, CANOE_RIM, CANOE_SEAT, WY)
    m.beam((-1.0, WY + 0.04, 0.12), (1.0, WY + 0.04, -0.12), 0.04, 0.04, hexcol("#2a2d31"))
    for u, v in ((-1.2, 0.15), (1.2, -0.15)):
        m.box((u, WY + 0.03, v), (0.42, 0.02, 0.16), PADDLE_BLADE, yaw=0.12)
CANOE_SEATS = (-0.8, 0.55)
def canoe_paddlers(riders):
    """두 사람이 탄 투명 카약: 테두리·좌석·사람(다리까지 비쳐 보여요). riders = [(옷색, 조끼색, 머리색, 머리모양, 모자), ...] 뒤→앞."""
    canoe_trim(m, CANOE_RIM, CANOE_SEAT, WY, seats=CANOE_SEATS)
    for u, (shirt, vest, hair, style, cap) in zip(CANOE_SEATS, riders):
        seated_person(m, u, WY + 0.03, 0.0, 0.0, shirt, PANTS, hair=hair, vest=vest, cap=cap, arms=None, legs="out", style=style)
def kayak_paddler(col, shirt, vest, hair, cap):
    """노 젓는 사람이 탄 카약 (노와 팔은 따로 움직이는 조각)."""
    kayak_hull(m, col, y0=WY, cockpit=-0.1)
    seated_person(m, -0.1, WY + 0.1, 0.0, 0.0, shirt, PANTS, hair=hair, vest=vest, cap=cap, arms=None, legs=False, style="short")
PADDLE_PIVOT = (-0.1, WY + 0.1 + 0.45, 0.0)                     # 노 젓는 팔이 도는 자리 (카약 기준: 앞, 높이, 옆)

# ── 산책로: 가로등, 벤치, 갈대, 수련, 시민, 자전거 ─────────────────
for i in range(0, NS, 6):
    for s in (-1, 1):
        q = at(i, s * (HWs[i] + 5.4)); lamp(q[0], q[1])
        if i % 12 == 0: q = at(i + 1 if i + 1 < NS else i, s * (HWs[i] + 6.8)); bench(q[0], q[1], yaw_at(i))
for _ in range(70):                                                           # 물가 갈대 무리
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(2.1, 2.45)))
    wreeds(m, q[0], q[1], WR, n=5 + int(rng.integers(0, 4)), y=0.02, col=hexcol("#c9b46a"), h=rng.uniform(0.9, 1.3))
for _ in range(60):
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] - rng.uniform(0.6, 3)))
    m.cyl((q[0], q[1]), rng.uniform(0.35, 0.6), 0.5, WY + 0.01, WY + 0.04, C["leaf2"] if rng.random() < 0.5 else C["leaf"], seg=6)
    if rng.random() < 0.3: blob(q[0], WY + 0.15, q[1], 0.16, hexcol("#f6a6c1"), seg=5)
COLS = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
for k in range(34):
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(3, 5.6))); person(q[0], q[1], COLS[k % 8])
# 자전거: 산책로 가 자전거 거치대에 세워 둔 공공자전거, 그 옆 사람
for k, x in enumerate((-90, 60, 170, 300)):
    i = near(x); s = 1 if k % 2 else -1; yw = yaw_at(i) + np.pi / 2
    for j in range(4):
        q = at(i, s * (HWs[i] + 6.6)) + np.array([TX[i], TZ[i]]) * (j * 0.75 - 1.1)
        bicycle(m, q[0], q[1], yw, col=hexcol(["#2f8f4f", "#2f6db5"][k % 2]), y=0.0, basket=True)
    q = at(i, s * (HWs[i] + 6.6)) + np.array([TX[i], TZ[i]]) * 2.2; person(q[0], q[1], COLS[(k + 3) % 8])

# ── 웨스트보트하우스 (남쪽 물가) + 선착장 + 카약 ────────────────────
ib = near(0); yb = yaw_at(ib); tb = np.array([TX[ib], TZ[ib]]); nb = np.array([NX[ib], NZ[ib]])
bc = at(ib, HWs[ib] + 14)
def B(u, v): return bc + tb * u + nb * v
m.box((bc[0], 0, bc[1]), (16, 0.25, 9), C["coping"], yaw=yb)
m.box((bc[0], 0.25, bc[1]), (14, 3.4, 7.2), C["glass"], yaw=yb, top=C["white"])
for k in range(9):
    q = B(-7 + k * 14 / 8, -3.62); m.box((q[0], 0.25, q[1]), (0.14, 3.4, 0.14), C["frame"], yaw=yb)
for k in range(18):
    q = B(-8.5 + k + 0.5, 0); y = 3.75 + 0.5 * np.sin(k / 17 * np.pi * 1.5)
    m.box((q[0], y, q[1]), (1.05, 0.22, 10.2), C["roof"], yaw=yb)
for u in (-8, 8):
    for v in (-4.6, 4.6): q = B(u, v); m.cyl((q[0], q[1]), 0.14, 0.14, 0, 3.8, C["white"], seg=6)
dc = at(ib, HWs[ib] - 1.0)                                          # 물 위로 나온 데크
m.box((dc[0], -0.1, dc[1]), (16, 0.22, 3.6), C["deck"], yaw=yb)
for k in range(17):
    q = dc + tb * (-8 + k) - nb * 1.7; m.box((q[0], 0.12, q[1]), (0.06, 0.8, 0.06), C["deck2"])
KAYAK = {"r": build(kayak_empty, C["kayakR"]), "y": build(kayak_empty, C["kayakY"]), "c": build(canoe_empty)}
CANOE_SHELL = build(lambda: canoe_shell(m, CANOE_GLASS, WY))
for k, ck in enumerate("rcycc"):
    q = dc + tb * (-5.2 + k * 1.45) - nb * 4.2; yw = yb + np.pi / 2 + 0.1 * k
    PARTS.append((f"kayak-dock-{k}", f"kayak-{ck}", KAYAK[ck], (q[0], 0, q[1]), yw, {"kind": "bob", "phase": k * 0.9}))
    if ck == "c":
        PARTS.append((f"kayak-dock-{k}-glass", "canoe-glass", CANOE_SHELL, (q[0], 0, q[1]), yw,
                      {"kind": "glass", "boat": f"kayak-dock-{k}", "pivot": [0, 0, 0]}))

# ── 수상택시 ───────────────────────────────────────────────
TAXI_PEOPLE = [(-2.2, -0.42, hexcol("#e07a5f"), HAIR[1], "long"), (-2.2, 0.42, hexcol("#3f6fb5"), HAIR[0], "short"),
               (-1.45, 0.82, hexcol("#2a9d8f"), HAIR[3], "short"), (-0.7, -0.82, hexcol("#f2cc8f"), HAIR[2], "pony"),
               (-0.7, -0.42, hexcol("#6d597a"), HAIR[0], "short"), (0.05, 0.42, hexcol("#e9edf2"), HAIR[1], "bun"),
               (0.8, -0.82, hexcol("#81b29a"), HAIR[0], "short")]
TAXI = build(lambda: water_taxi(m, WY, TAXI_PEOPLE)); TAXI_GLASS = build(lambda: water_taxi_glass(m, WY))
for k, (x, side, rev) in enumerate([(-60, 6, False), (90, -5, True), (260, 3, False), (380, -4, True)]):
    i = near(x); q = at(i, side)
    PARTS.append((f"taxi-{k}", "taxi", TAXI, (q[0], 0, q[1]), yaw_at(i) + (np.pi if rev else 0), {"kind": "taxi", "i": i, "side": side, "rev": rev}))
    PARTS.append((f"taxi-{k}-glass", "taxi-glass", TAXI_GLASS, (q[0], 0, q[1]), yaw_at(i) + (np.pi if rev else 0),
                  {"kind": "glass", "boat": f"taxi-{k}", "pivot": [0, 0, 0]}))
VESTS = [hexcol("#25282d"), hexcol("#f28c28"), hexcol("#25282d"), hexcol("#e4533f")]      # 사진 속 구명조끼는 대부분 검은색
SHIRTS = [hexcol(c) for c in ("#3f6fb5", "#2a9d8f", "#6d597a", "#e9edf2", "#81b29a", "#e07a5f", "#f2cc8f")]
def paddle_part(name, boat, pivot, yaw, q, shirt, sleeve, phase):
    """노와 팔: 지도에서는 제자리에 보이도록 실제 자리에, 걸어 보기는 배에 붙여 노를 저어요."""
    pu, py, pv = pivot; c_, s_ = np.cos(yaw), np.sin(yaw)
    PARTS.append((name, name, build(lambda: paddle_arms(m, shirt, SKIN[0], PADDLE_BLADE, sleeve)),
                  (q[0] + pu * c_ + pv * s_, py, q[1] - pu * s_ + pv * c_), yaw,
                  {"kind": "paddle", "boat": boat, "pivot": [pu, py, pv], "phase": phase}))
kk = 0
for k, (x, f, a, kind) in enumerate([(-110, -0.4, 0.2, "c"), (-100, -0.2, -0.1, "r"), (140, 0.3, 3.0, "c"), (200, -0.3, 0.1, "c"), (330, 0.2, 0.3, "y")]):
    i = near(x); q = at(i, f * HWs[i]); yaw = yaw_at(i) + a
    if kind == "c":                                                         # 투명 카약에 두 사람
        riders = []
        for j in range(2):
            riders.append((SHIRTS[kk % 7], VESTS[kk % 4], HAIR[kk % 4], HAIR_STYLES[(kk * 3) % 5], hexcol("#f2f2f2") if kk % 3 == 1 else None)); kk += 1
        PARTS.append((f"kayak-{k}", f"canoe-{k}", build(canoe_paddlers, riders), (q[0], 0, q[1]), yaw, {"kind": "drift", "phase": k * 1.7}))
        PARTS.append((f"kayak-{k}-glass", "canoe-glass", CANOE_SHELL, (q[0], 0, q[1]), yaw, {"kind": "glass", "boat": f"kayak-{k}", "pivot": [0, 0, 0]}))
        for j, u in enumerate(CANOE_SEATS):
            paddle_part(f"paddle-{k}-{j}", f"kayak-{k}", (u, WY + 0.03 + 0.45, 0.0), yaw, q, riders[j][0], "long" if (k + j) % 2 else "short", k * 0.8 + j * 0.35)
    else:                                                                   # 1인 카약
        shirt, vest, hair = SHIRTS[kk % 7], VESTS[(kk + 1) % 4], HAIR[kk % 4]; kk += 1
        PARTS.append((f"kayak-{k}", f"kayak-paddler-{k}", build(kayak_paddler, C["kayakR"] if kind == "r" else C["kayakY"], shirt, vest, hair, None),
                      (q[0], 0, q[1]), yaw, {"kind": "drift", "phase": k * 1.7}))
        paddle_part(f"paddle-{k}", f"kayak-{k}", PADDLE_PIVOT, yaw, q, shirt, "short", k * 0.8)
def moonboat(outer, people):
    """문보트(송도 센트럴파크 사진 참고): 초승달 모양 배. 안쪽은 주황빛 나무, 받침배 위에 떠 있어요."""
    seat = moon_boat(m, WY, outer, hexcol("#d08a4e"), hexcol("#5d6670"))
    for v, shirt, sc, hair, style in people:
        seated_person(m, -0.12, seat + 0.01, v, 0.0, hexcol(shirt), PANTS, hair=hair, scale=sc, style=style, legs="up")
MOON_PEOPLE = [[(-0.3, "#e07a5f", 1.0, HAIR[1], "long"), (0.3, "#3f6fb5", 1.0, HAIR[0], "short")],
               [(-0.3, "#2a9d8f", 1.0, HAIR[3], "short"), (0.28, "#ffb703", 0.72, HAIR[2], "pony")],
               [(-0.3, "#6d597a", 1.0, HAIR[0], "bun"), (0.3, "#f2cc8f", 0.95, HAIR[1], "short")]]
for k, (x, f, col, rot) in enumerate([(-40, -0.55, "#f6eedb", 0.6), (-25, -0.2, "#fbe7a1", 2.4), (-50, 0.3, "#f7d6de", 4.0)]):
    i = near(x); q = at(i, f * HWs[i])
    PARTS.append((f"moonboat-{k}", f"moonboat-{k}", build(moonboat, hexcol(col), MOON_PEOPLE[k]), (q[0], 0, q[1]), rot, {"kind": "drift", "phase": 2 + k * 2.3}))
# 패밀리보트 (흰 차양 페달 보트)
FAMILY = [[(-0.45, -0.3, hexcol("#3f6fb5"), 1.0, HAIR[0], "short"), (-0.45, 0.3, hexcol("#e07a5f"), 1.0, HAIR[1], "long"),
           (0.35, 0.0, hexcol("#ffb703"), 0.7, HAIR[2], "pony")],
          [(-0.45, -0.3, hexcol("#2a9d8f"), 1.0, HAIR[3], "short"), (-0.45, 0.3, hexcol("#f2cc8f"), 0.72, HAIR[0], "bun")]]
for k, (x, f, a) in enumerate([(60, 0.35, 0.4), (255, -0.3, 2.8)]):
    i = near(x); q = at(i, f * HWs[i])
    PARTS.append((f"family-{k}", f"family-{k}", build(lambda k=k: family_boat(m, WY, hexcol("#f6f6f3"), FAMILY[k])),
                  (q[0], 0, q[1]), yaw_at(i) + a, {"kind": "drift", "phase": 5 + k * 1.9}))

# ── 토끼섬 (넓은 서쪽 물에 있는 작은 섬) ─────────────────────────
ii = near(-75); ic = at(ii, -0.35 * HWs[ii])
_th = np.linspace(0, 2 * np.pi, 19)
_rr = [5.5 + 1.0 * np.sin(3 * a + 0.6) + 0.5 * np.sin(5 * a) for a in _th[:-1]]
for j in range(len(_rr)):
    a0, a1 = _th[j], _th[j + 1]; r0, r1 = _rr[j], _rr[(j + 1) % len(_rr)]
    A_ = np.array([ic[0] + r0 * np.cos(a0), WY, ic[1] + r0 * 0.7 * np.sin(a0)]); B_ = np.array([ic[0] + r1 * np.cos(a1), WY, ic[1] + r1 * 0.7 * np.sin(a1)])
    A2 = np.array([ic[0] + r0 * 0.85 * np.cos(a0), 0.15, ic[1] + r0 * 0.6 * np.sin(a0)]); B2 = np.array([ic[0] + r1 * 0.85 * np.cos(a1), 0.15, ic[1] + r1 * 0.6 * np.sin(a1)])
    m.quad(A_, B_, B2, A2, C["stone"] if j % 2 else C["stone2"]); m.tri(np.array([ic[0], 0.5, ic[1]]), A2, B2, C["grass"] if j % 3 else C["grass2"])
for dx, dz, k in [(-1.5, -0.3, "cherry"), (2, 0.6, "round")]: tree(ic[0] + dx, ic[1] + dz, k)
for x, z, a, col in [(1, 1.6, 0.3, C["white"]), (-2.5, 1.8, 2.0, hexcol("#c9b49a")), (3.0, -1.5, 4.0, C["white"]), (0, -2.0, 1.0, hexcol("#8a6a4f"))]:
    rabbit_model(m, ic[0] + x, 0.5 - 0.35 * min(1.0, np.hypot(x, z / 0.7) / 4.7) - 0.02, ic[1] + z, a, col, scale=1.8)

# ── 분수: 물줄기가 줄지어 솟음 ─────────────────────────────────
for k, x in enumerate(np.arange(150, 230, 8)):
    i = near(x); h = 3.5 + 1.8 * np.sin(k * 1.3)
    R = 1.0 + 0.25 * h
    PARTS.append((f"jet-{k}", f"jet-{k}", build(lambda h=h, R=R: fountain_jet(m, h, R)), (PX[i], WY, PZ[i]), 0.0,
                  {"kind": "jet", "phase": k * 0.7, "h": round(float(h), 2), "R": round(float(R), 2)}))
    m.cyl((PX[i], PZ[i]), 2.0, 2.0, WY + 0.01, WY + 0.03, C["shallow"], seg=10)

# ── 남쪽 물가 계단 테라스 ───────────────────────────────────────
for i in range(near(20), near(70)):
    for st in range(4):
        q = at(i, HWs[i] + 1.2 - st * 0.9)
        m.box((q[0], WY + 0.05 + (3 - st) * 0.25 - 0.4, q[1]), (4.1, 0.45, 0.9), C["coping"] if st % 2 else C["stone"], yaw=yaw_at(i))
    if rng.random() < 0.5: q = at(i, HWs[i] + 0.3); person(q[0], q[1], COLS[rng.integers(0, 8)], y=WY + 0.375, sit=True, face=at(i, 0))

# ── 아치 다리 2개 ────────────────────────────────────────────
def bridge(i, W2=2.4):
    span = HWs[i] + 4.5; T_ = np.linspace(-1, 1, 21)
    pts = [(at(i, t * span), 4.2 * (1 - t * t) + 0.08) for t in T_]; tv = np.array([TX[i], TZ[i]]) * W2
    for k in range(len(T_) - 1):
        (a, ya), (b, yb_) = pts[k], pts[k + 1]
        A = [np.array([a[0] - tv[0], ya, a[1] - tv[1]]), np.array([a[0] + tv[0], ya, a[1] + tv[1]])]
        Bq = [np.array([b[0] - tv[0], yb_, b[1] - tv[1]]), np.array([b[0] + tv[0], yb_, b[1] + tv[1]])]
        m.quad(A[0], A[1], Bq[1], Bq[0], C["white"])
        for j in (0, 1):
            m.quad(A[j], Bq[j], Bq[j] - [0, 0.45, 0], A[j] - [0, 0.45, 0], C["coping"])
            m.beam(A[j] + [0, 1.0, 0], Bq[j] + [0, 1.0, 0], 0.1, 0.1, C["frame"])
            if k % 2 == 0: m.beam(A[j], A[j] + [0, 1.0, 0], 0.08, 0.08, C["frame"])
bridge(near(120)); bridge(near(330))

# ── 꽃밭과 사슴 우리 (북쪽 잔디밭) ──────────────────────────────
for x, f, col in [(-60, -22, "flowerR"), (-40, -24, "flowerY"), (40, 20, "flowerV"), (110, 22, "flowerY"), (230, -22, "flowerR"), (300, 20, "flowerV")]:
    i = near(x); q = at(i, np.sign(f) * (HWs[i] + abs(f)))
    m.cyl((q[0], q[1]), 2.6, 2.6, 0, 0.12, C["grass2"], seg=10); m.cyl((q[0], q[1]), 2.2, 2.0, 0.1, 0.35, C[col], seg=10)
ifp = near(250); fc = at(ifp, -(HWs[ifp] + 19)); yf = yaw_at(ifp); tf = np.array([TX[ifp], TZ[ifp]]); nf = np.array([NX[ifp], NZ[ifp]])
FW, FD = 12, 7
corners = [fc + tf * u + nf * v for u, v in [(-FW / 2, -FD / 2), (FW / 2, -FD / 2), (FW / 2, FD / 2), (-FW / 2, FD / 2)]]
for k in range(4):
    a, b = corners[k], corners[(k + 1) % 4]; n_ = int(np.linalg.norm(b - a))
    for t in np.linspace(0, 1, n_ + 1): q = a + (b - a) * t; m.box((q[0], 0, q[1]), (0.1, 1.1, 0.1), C["fence"])
    for y in (0.45, 0.95): m.beam((a[0], y, a[1]), (b[0], y, b[1]), 0.07, 0.07, C["fence"])
m.box((fc[0], 0.01, fc[1]), (FW - 0.2, 0.02, FD - 0.2), C["path2"], yaw=yf)
deer_model(m, fc[0] - 2, 0.0, fc[1], 0.4, antlers=True); deer_model(m, fc[0] + 2.5, 0.0, fc[1] + 1, 2.6, scale=0.92, graze=True)
deer_model(m, fc[0], 0.0, fc[1] - 2, 1.4, scale=0.9); deer_model(m, fc[0] + 1.2, 0.0, fc[1] + 2.4, 4.2, scale=0.62, col=hexcol("#b77a48"))  # 아기 사슴

# ── 나무: 남쪽 산책로의 벚나무 줄, 북쪽 둥근 나무 줄, 잔디밭 숲 ─────────
for i in range(1, NS, 3):
    q = at(i, HWs[i] + 8.0)
    if np.linalg.norm(q - bc) < 12: continue
    tree(q[0], q[1], "cherry", simple=(i % 2 == 0))
    q = at(i, -(HWs[i] + 8.0)); tree(q[0], q[1], "round", simple=True)
spots = []
while len(spots) < 70:
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(12, 25)))
    if np.linalg.norm(q - bc) < 12 or np.linalg.norm(q - fc) < 9: continue
    if any(np.hypot(q[0] - a, q[1] - b) < 5 for a, b in spots): continue
    spots.append((q[0], q[1])); tree(q[0], q[1], rng.choice(["round", "round", "pine", "cherry"]), simple=len(spots) % 3 != 0)
# 잔디밭 풀 포기·들꽃 (걸음은 막지 않게 낮게)
GT = [hexcol(c) for c in ("#7bb158", "#93c46a", "#6aa24c", "#a3cf78")]
FLW = [hexcol(c) for c in ("#f7f3e8", "#f3d24a", "#e8a1c0", "#f7f3e8")]
for _ in range(1600):
    i = int(rng.integers(0, NS)); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(6.6, 25.5)))
    if np.linalg.norm(q - bc) < 12 or np.linalg.norm(q - fc) < 9: continue
    if rng.random() < 0.13: wildflower(m, q[0], 0.0, q[1], WR, FLW[int(rng.integers(0, 4))], n=2 + int(rng.integers(0, 3)))
    else:
        for _ in range(1 + int(rng.integers(0, 3))): tuft(m, q[0] + rng.uniform(-0.3, 0.3), 0.0, q[1] + rng.uniform(-0.3, 0.3), WR, GT[int(rng.integers(0, 4))])
# 잔디밭 돗자리 소풍
for x, f, col in [(-90, 20, "#e76f51"), (-20, 26, "#2a9d8f"), (70, -20, "#f4a261"), (180, 20, "#e9c46a"), (280, 24, "#e76f51")]:
    i = near(x); q = at(i, np.sign(f) * (HWs[i] + abs(f)))
    m.box((q[0], 0.02, q[1]), (3.2, 0.04, 2.4), hexcol(col), yaw=yaw_at(i)); person(q[0] - 0.6, q[1], "#457b9d", y=0.04, sit=True); person(q[0] + 0.7, q[1] + 0.3, "#ffb4a2", y=0.04, sit=True)
out = sys.argv[1] if len(sys.argv) > 1 else "central-park.glb"
m.save(out, "central-park")

# ── 걸어 보기 장소 (x, y, z): 출발점과 기억 조각 자리 ─────────────────────
def spot(q, y=0.1): return [round(float(q[0]), 2), y, round(float(q[1]), 2)]
ibr = near(120)
SPOTS = {
    "start": spot(at(near(-120), HWs[near(-120)] + 4)),
    "intake": spot(np.array([PX[0], PZ[0]]) - np.array([TX[0], TZ[0]]) * 6),
    "boathouse": spot(at(ib, HWs[ib] + 4.5)),
    "rabbit": spot(at(ii, -(HWs[ii] + 4))),
    "bridge": spot(at(ibr, 0), 4.3),
    "deer": spot(fc + nf * (FD / 2 + 2.5)),
    "fountain": spot(at(near(190), HWs[near(190)] + 4)),
    "fish": spot(at(near(45), HWs[near(45)] + 4)),
    "canoe": spot(at(near(145), -(HWs[near(145)] + 4))),
    "lawn": spot(at(near(74), -(HWs[near(74)] + 15))),
    "landfill": spot(at(near(342), HWs[near(342)] + 4)),
}
# 산책로를 걷는 사람들 (팔다리를 흔들며 오가요)
WALK = []
for k in range(12):
    i = int(rng.integers(4, NS - 8)); s = 1 if k % 2 else -1; q = at(i, s * (HWs[i] + rng.uniform(3.4, 5.2)))
    WALK.append((float(q[0]), float(q[1]), float(yaw_at(i)), 20.0))
add_walkers(PARTS, WALK, WR, y=0.04)
extras = {"water": WY, "spots": SPOTS,
          "canal": {"x": PX.round(2).tolist(), "z": PZ.round(2).tolist(), "hw": HWs.round(2).tolist()}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "central-park-movers.glb"), "central-park movers", extras)
