"""송도 센트럴파크(해수 공원)의 서쪽 수로 구간을 코드로 만듭니다. (AI 생성 아님)

바닷물을 끌어온 수로의 서쪽 끝(웨스트보트하우스 부근)에서 동쪽으로 약 600m 를 지도의 실제 물길에 맞춰 만들었습니다.
수로 중심선과 폭은 지도(OpenStreetMap)의 물 영역을 재서 잡았고, 나머지는 어림값입니다.
- 땅보다 낮게 파인 물길(가운데 짙은 물), 계단식 돌 호안과 갓돌, 양쪽 산책로·잔디밭
- 웨스트보트하우스(물결 지붕)와 선착장·카약, 수상택시, 달 보트, 토끼섬, 분수, 물가 계단 테라스
- 트라이볼 물마당(지도 연못 모양)과 다리·물가 보행로 (사진 참고)
- 아치 다리 2개, 가로등·벤치·갈대·수련, 줄지은 벚나무와 숲, 꽃밭, 사슴 우리, 산책하는 시민
좌표: x = 동쪽, z = 남쪽 (미터), 원점 = 지도 위 기준점(웨스트보트하우스 부근).
배(카약·수상택시·달 보트)와 분수 물줄기는 '걸어 보기'에서 움직이도록 따로 central-park-movers.glb 에 노드 하나씩 저장합니다(2026-12-06).
지도에서는 두 파일을 함께 붙여 예전과 같은 모습으로 보이고, 걸어 보기(walk-3d.js)는 노드를 움직입니다.
movers 파일의 extras 에는 수로 중심선(canal)과 걸어 보기 장소(spots)도 들어 있어요.
사용: python3 tools/make_central_park.py assets/central-park/central-park.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, mix, save_parts
from figures import (standing_person, seated_person, paddle_arms, kayak_hull, canoe_shell, canoe_trim, moon_boat,
                     water_taxi, water_taxi_glass, family_boat, fountain_jet, deer as deer_model, rabbit as rabbit_model, sphere, lathe, HAIR, SKIN, HAIR_STYLES)
from walkkit import Rand, shade, soft_quad, soft_t, tree as wtree, reeds as wreeds, tuft, wildflower, add_walkers, bicycle
m = Mesh(); rng = np.random.default_rng(11); WR = Rand(77)
PARTS = []                                                        # 움직이는 조각: (이름, 모양 키, Mesh, 위치, yaw, extras)
def build(fn, *a):
    """fn 이 그리는 모양을 공원(m) 대신 새 Mesh 에 그려 돌려줍니다(제자리 기준 좌표로)."""
    global m
    keep, m = m, Mesh(); fn(*a); out = m; m = keep; return out
C = {k: hexcol(v) for k, v in dict(
    grass="#86b35d", grass2="#7aa853", deep="#2f7fa8", water="#4597bf", shallow="#6bb3cf", foam="#d9eef5",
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
        Q = (np.array([a0[0], y0, a0[1]]), np.array([a1[0], y0, a1[1]]), np.array([b1[0], y1, b1[1]]), np.array([b0[0], y1, b0[1]]))
        if col2 is not None: soft_quad(m, *Q, col, col2, 0.6)                    # 두 색을 번갈아 칠하면 바둑판처럼 보여서 부드러운 얼룩으로
        else: m.quad(*Q, col)
H = lambda off, s: (lambda i: s * (HWs[i] + off))

# ── 트라이볼 물마당 자리 (OpenStreetMap 연못 way 448332288 · 둘레 보행로, 기준점에서의 미터) ─────────
# 사진(항공·다리 위·물가)을 보면: 건물이 기운 네모 물마당 북쪽에 떠 있고, 남쪽 인도에서 긴 다리가 건물 허리 밑으로,
# 서쪽 인도에서 짧은 다리가 들어가요. 동쪽 물가는 넓은 보행로, 남서쪽 물가는 가는 난간이 있는 산책로예요.
TB_POND = np.array([(392.6, -85.8), (438.6, -3.6), (402.0, 33.9), (354.3, -51.4)])   # 북 · 동 · 남 · 서 모서리
TB_WY = -0.12                                                         # 물마당 물 높이 (수로보다 높고 들판보다 위)
TB_RIM = 0.8                                                          # 둘레 갓돌 폭
def _edge_line(P, k, d):
    """k 번째 변(P[k]→P[k+1])을 안쪽으로 d 만큼 민 직선 (점, 방향)."""
    a, b = P[k], P[(k + 1) % len(P)]; t = (b - a) / np.linalg.norm(b - a); c = P.mean(0)
    n = np.array([-t[1], t[0]]); n = n if np.dot(c - a, n) > 0 else -n
    return a + n * d, t
def _offset_poly(P, ds):
    """변마다 ds[k] 만큼 안쪽으로 민 볼록 다각형."""
    L = [_edge_line(P, k, ds[k]) for k in range(len(P))]; out = []
    for k in range(len(P)):
        (p1, t1), (p2, t2) = L[k - 1], L[k]
        A_ = np.array([[t1[0], -t2[0]], [t1[1], -t2[1]]]); u = np.linalg.solve(A_, p2 - p1); out.append(p1 + t1 * u[0])
    return np.array(out)
def _inside(P, x, z, pad=0.0):
    """볼록 다각형 P 안(pad 만큼 넓혀서)에 있나."""
    c = P.mean(0)
    for k in range(len(P)):
        a, b = P[k], P[(k + 1) % len(P)]; t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
        if np.dot(c - a, n) < 0: n = -n
        if np.dot(np.array([x, z]) - a, n) < -pad: return False
    return True
TB_WATER = _offset_poly(TB_POND, [5.5, 0.0, 0.6, 0.0])                # 북동쪽은 보행로 폭만큼 물을 줄여요
TB_CLIP = _offset_poly(TB_WATER, [-TB_RIM - 0.3] * 4)                 # 이 안의 잔디는 그리지 않아요
LAWN_A, LAWN_B = hexcol("#7cab53"), hexcol("#8fbb63")                         # 잔디: 너무 형광이 아닌 자연스러운 초록, 둘레 들판과 같은 색
def lawn_col(x, z):
    """잔디 얼룩: 몇 m~수십 m 크기로 천천히 바뀌는 밝기(둘레 들판의 얼룩 무늬와 같은 느낌)."""
    n = 0.5 + 0.24 * np.sin(x * 0.11 + z * 0.07) + 0.16 * np.sin(x * 0.23 - z * 0.19 + 1.3) + 0.1 * np.sin(x * 0.47 + z * 0.41 + 2.1)
    return mix(LAWN_A, LAWN_B, float(np.clip(n, 0, 1)))
def lawn(f0, f1, y0, y1):
    """band 와 같지만 꼭짓점마다 잔디 얼룩 색을 칠해요."""
    for i in range(NS - 1):
        a0, a1 = at(i, f0(i)), at(i + 1, f0(i + 1)); b1, b0 = at(i + 1, f1(i + 1)), at(i, f1(i))
        P = [np.array([a0[0], y0, a0[1]]), np.array([a1[0], y0, a1[1]]), np.array([b1[0], y1, b1[1]]), np.array([b0[0], y1, b0[1]])]
        near_pond = any(_inside(TB_CLIP, q[0], q[2], 6.0) for q in P)
        for P_ in (_split_quad(P, 8) if near_pond else [P]):
            if near_pond and _inside(TB_CLIP, *np.mean(P_, 0)[[0, 2]]): continue            # 트라이볼 물마당 자리는 비워요
            n = len(m.p); m.p += P_; m.c += [lawn_col(q[0], q[2]) for q in P_]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]   # 꼭짓점마다 색: 칸 경계 없이 부드럽게
def _split_quad(P, k):
    """네 점 P 를 k×k 작은 네모로 나눠요(쌍선형)."""
    out = []
    for a in range(k):
        for b in range(k):
            def q(u, v): return (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v
            u0, u1, v0, v1 = a / k, (a + 1) / k, b / k, (b + 1) / k
            out.append([q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)])
    return out
for s in (-1, 1):
    band(lambda i: 0, H(-HWs.min() * 0.55, s) if False else (lambda i, s=s: s * HWs[i] * 0.45), WY - 0.02, WY - 0.02, C["deep"])
    band(lambda i, s=s: s * HWs[i] * 0.45, H(-1.5, s), WY - 0.02, WY, C["water"])
    band(H(-1.5, s), H(0, s), WY, WY, C["shallow"])
    band(H(0, s), H(0.6, s), WY - 0.1, -0.35, C["stone"], C["stone2"])
    band(H(0.6, s), H(1.0, s), -0.35, -0.35, C["stone2"])
    band(H(1.0, s), H(1.4, s), -0.35, 0.08, C["stone"], C["stone2"])
    band(H(1.4, s), H(2.0, s), 0.08, 0.08, C["coping"])
    lawn(H(2.0, s), H(2.6, s), 0.02, 0.02)
    band(H(2.6, s), H(6.0, s), 0.04, 0.04, C["path"], C["path2"])
    for k in range(5): lawn(H(6.0 + 4 * k, s), H(10.0 + 4 * k, s), 0.0, 0.0)
    lawn(H(26, s), H(29, s), 0.0, -0.3)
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

# ── 트라이볼 물마당 · 다리 · 둘레 보행로 (사진 참고: 밝은 콘크리트 다리, 가는 원기둥, 유리 난간) ─────────
TBC = {k: hexcol(v) for k, v in dict(deck="#e6e3dc", deck2="#dad6cd", fascia="#c9c4ba", under="#8f8c86", pier="#bcb7ad",
       rim="#d6d0c4", rim2="#c6c0b3", pave="#dcd6c9", pave2="#cdc6b7", walk="#cfc7b6", walk2="#c2baa8",
       steel="#5d636b", glass="#a9cdd9", water="#3f86ad").items()}
DECK_Y, LAND_Y, RAMP = 0.55, 0.04, 4.0
# 물: 물마당 네모 (물결은 걸어 보기에서 셰이더가 그려요 — extras.water2)
n0 = len(m.p); m.p += [np.array([x, TB_WY, z]) for x, z in TB_WATER]; m.c += [TBC["water"]] * 4; m.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]
# 둘레 갓돌: 물 위로 22 cm, 바깥은 들판까지 내려가는 옆면
for k in range(4):
    a, b = TB_WATER[k], TB_WATER[(k + 1) % 4]; t = (b - a) / np.linalg.norm(b - a); c = TB_WATER.mean(0)
    no = np.array([-t[1], t[0]]); no = no if np.dot(a - c, no) > 0 else -no
    a_, b_ = a - t * TB_RIM, b + t * TB_RIM; ao, bo = a_ + no * TB_RIM, b_ + no * TB_RIM
    P3 = lambda q, y: np.array([q[0], y, q[1]])
    soft_quad(m, P3(a_, 0.1), P3(b_, 0.1), P3(bo, 0.1), P3(ao, 0.1), TBC["rim"], TBC["rim2"], 2.0)
    m.quad(P3(a_, TB_WY - 0.03), P3(b_, TB_WY - 0.03), P3(b_, 0.1), P3(a_, 0.1), TBC["rim2"])
    m.quad(P3(ao, 0.1), P3(bo, 0.1), P3(bo, -0.3), P3(ao, -0.3), TBC["rim2"])

def tb_route(pts, w, col, col2, deck_y=DECK_Y, rails=True, piers=True):
    """보행로·다리 한 줄. 물 위를 지나는 곳은 다리(높이 deck_y, 두께 30 cm, 원기둥·유리 난간), 땅은 낮은 포장길.
    물가에서 RAMP m 동안 경사로로 부드럽게 오르내려요."""
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    S_ = np.arange(0, cum[-1] + 1e-6, 0.5)
    if S_[-1] < cum[-1] - 1e-3: S_ = np.append(S_, cum[-1])
    Q = np.stack([np.interp(S_, cum, P[:, 0]), np.interp(S_, cum, P[:, 1])], 1)
    T_ = np.gradient(Q, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)
    over = np.array([_inside(TB_CLIP, x, z) for x, z in Q])
    if over.any():
        ds = np.array([np.min(np.abs(S_[over] - s_)) for s_ in S_]); e = np.clip(1 - ds / RAMP, 0, 1)
        Hh = LAND_Y + (deck_y - LAND_Y) * e * e * (3 - 2 * e)
    else: Hh = np.full(len(S_), LAND_Y)
    up = Hh > LAND_Y + 0.12
    L_ = Q + N_ * (w / 2); R_ = Q - N_ * (w / 2)
    V = lambda q, y: np.array([q[0], y, q[1]])
    for j in range(len(S_) - 1):
        h0, h1 = Hh[j], Hh[j + 1]; b0, b1 = (h0 - 0.3, h1 - 0.3) if up[j] or up[j + 1] else (-0.3, -0.3)
        soft_quad(m, V(L_[j], h0), V(L_[j + 1], h1), V(R_[j + 1], h1), V(R_[j], h0), col, col2, 1.5)
        for E in (L_, R_): m.quad(V(E[j], h0), V(E[j + 1], h1), V(E[j + 1], b1), V(E[j], b0), TBC["fascia"])
        if up[j] and up[j + 1]: m.quad(V(L_[j], b0), V(L_[j + 1], b1), V(R_[j + 1], b1), V(R_[j], b0), TBC["under"])
    if not rails: return
    # 유리 난간: 기둥 1.6 m 마다, 위에 손잡이, 사이에 유리판
    last = -9.0
    for j in range(len(S_) - 1):
        if not (up[j] and up[j + 1]): continue
        for E, sgn in ((L_, -1), (R_, 1)):
            a = E[j] + N_[j] * sgn * 0.12; b = E[j + 1] + N_[j + 1] * sgn * 0.12
            m.quad(V(a, Hh[j] + 0.1), V(b, Hh[j + 1] + 0.1), V(b, Hh[j + 1] + 0.98), V(a, Hh[j] + 0.98), TBC["glass"])
            m.beam(V(a, Hh[j] + 1.03), V(b, Hh[j + 1] + 1.03), 0.07, 0.06, TBC["steel"])
        if S_[j] - last >= 1.6:
            last = S_[j]
            for E, sgn in ((L_, -1), (R_, 1)):
                a = E[j] + N_[j] * sgn * 0.12; m.box((a[0], Hh[j], a[1]), (0.07, 1.06, 0.07), TBC["steel"])
    if not piers: return
    lastp = -9.0
    for j in range(len(S_)):
        if over[j] and Hh[j] > deck_y - 0.01 and S_[j] - lastp >= 6.0:
            lastp = S_[j]
            for sgn in (-1, 1):
                q = Q[j] + N_[j] * sgn * (w / 2 - 0.7); m.cyl((q[0], q[1]), 0.2, 0.2, TB_WY - 0.05, Hh[j] - 0.3, TBC["pier"], seg=10)

# 동쪽 물가 넓은 보행로 (공원 남쪽 산책로 → 물마당 동쪽 → 남동쪽 광장)
tb_route([(393.7, -90.8), (406.2, -68.1), (422.2, -39.7), (441.1, -5.2), (455.5, 21.9), (453.5, 24.2)], 4.6, TBC["walk"], TBC["walk2"])
# 서쪽 물가 길 (공원 → 서쪽 인도)
tb_route([(393.7, -90.8), (384.2, -82.8), (379.6, -78.9), (374.0, -74.1), (364.9, -66.5), (346.9, -50.7)], 3.0, TBC["walk"], TBC["walk2"])
# 길가 인도 (인천타워대로 쪽) 와 남동쪽 광장으로 잇는 길
tb_route([(346.9, -50.7), (362.2, -19.0), (388.4, 31.9), (394.0, 42.9)], 3.6, TBC["pave"], TBC["pave2"])
tb_route([(388.4, 31.9), (402.4, 34.5)], 4.0, TBC["pave"], TBC["pave2"])
TB_PLAZA = [(439.0, -2.9), (453.5, 24.2), (418.2, 63.1), (402.4, 34.5)]
V3 = lambda q, y: np.array([q[0], y, q[1]])
soft_quad(m, *[V3(q, LAND_Y) for q in TB_PLAZA], TBC["pave"], TBC["pave2"], 2.0)
for k in range(4): a, b = TB_PLAZA[k], TB_PLAZA[(k + 1) % 4]; m.quad(V3(a, LAND_Y), V3(b, LAND_Y), V3(b, -0.3), V3(a, -0.3), TBC["pave2"])
# 남서쪽 물가 산책로 (가는 쇠 난간, 사진처럼 물가를 따라)
_sw_a, _sw_b = TB_WATER[2], TB_WATER[3]; _t = (_sw_b - _sw_a) / np.linalg.norm(_sw_b - _sw_a); _c = TB_WATER.mean(0)
_no = np.array([-_t[1], _t[0]]); _no = _no if np.dot(_sw_a - _c, _no) > 0 else -_no
# 물가에서 길가 인도까지 넓은 포장 마당 (항공 사진처럼 빈 풀밭 없이). 위에 지나는 길과 겹쳐 깜빡이지 않게 1.5 cm 낮게
TERR_Y = LAND_Y - 0.015
_terr = [_sw_a + _no * TB_RIM - _t * TB_RIM, _sw_b + _no * TB_RIM + _t * TB_RIM, np.array([346.9, -50.7]), np.array([362.2, -19.0]), np.array([388.4, 31.9])]
_tc = np.mean(_terr, 0)
for k in range(len(_terr)):
    a, b = _terr[k], _terr[(k + 1) % len(_terr)]; n0 = len(m.p)
    m.p += [V3(_tc, TERR_Y), V3(a, TERR_Y), V3(b, TERR_Y)]
    m.c += [mix(TBC["pave"], TBC["pave2"], soft_t(q[0], q[1], 2.0)) for q in (_tc, a, b)]; m.i += [n0, n0 + 1, n0 + 2]
    if k >= 1: m.quad(V3(a, TERR_Y), V3(b, TERR_Y), V3(b, -0.3), V3(a, -0.3), TBC["pave2"])
_L = np.linalg.norm(_sw_b - _sw_a)
for u in np.arange(1.0, _L - 0.9, 2.0):
    q = _sw_a + _t * u + _no * (TB_RIM * 0.5)
    if abs(q[0] - 389.6) < 3.5: continue                                    # 남쪽 긴 다리가 지나는 곳은 비워요
    m.box((q[0], 0.1, q[1]), (0.05, 0.95, 0.05), TBC["steel"])
    q2 = _sw_a + _t * min(u + 2.0, _L - 1.0) + _no * (TB_RIM * 0.5)
    if abs(q2[0] - 389.6) >= 3.5:
        for yy in (0.55, 1.03): m.beam(V3(q, yy), V3(q2, yy), 0.04, 0.04, TBC["steel"])
# 동쪽 물가: 갓돌부터 보행로 바깥까지 한 판으로 포장 (풀밭 틈 없이)
_ne_a, _ne_b = TB_POND[0], TB_POND[1]; _nt = (_ne_b - _ne_a) / np.linalg.norm(_ne_b - _ne_a)
_nn = np.array([-_nt[1], _nt[0]]); _nn = _nn if np.dot(TB_POND.mean(0) - _ne_a, _nn) > 0 else -_nn      # 안쪽
_ne = [_ne_a - _nn * 1.2 - _nt * 2.0, _ne_b - _nn * 1.2 + _nt * 1.0, _ne_b + _nn * 5.0 + _nt * 1.0, _ne_a + _nn * 5.0 - _nt * 2.0]
soft_quad(m, *[V3(q, TERR_Y) for q in _ne], TBC["pave"], TBC["pave2"], 2.0)
m.quad(V3(_ne[0], TERR_Y), V3(_ne[1], TERR_Y), V3(_ne[1], -0.3), V3(_ne[0], -0.3), TBC["pave2"])
for u in np.arange(6.0, _L, 16.0):
    q = _sw_a + _t * u + _no * 5.6
    if abs(q[0] - 389.3) > 4.5: lamp(q[0], q[1])
# 다리: 남쪽 인도에서 그릇 밑으로 긴 다리, 서쪽·동쪽 물가에서 짧은 다리. 지도 길은 건물 안(1층 복도)까지 이어지지만
# 걸어 보기에서는 건물 벽(트라이볼 모형에서 잰 자리)의 유리 출입구 앞에서 멈춰요.
def tb_door(p, t, y0, depth, w=3.6, h=2.7):
    """다리 끝 유리 출입구: 어두운 유리 + 쇠 틀 + 세로 살.
    트라이볼 아랫벽은 밑으로 갈수록 안쪽으로 비스듬히 들어가서(바닥에선 문보다 2~4 m 안쪽) 문만 세우면 벽과 떨어져 보여요.
    그래서 문 뒤로 현관(양옆 벽·지붕·바닥)을 depth m 만큼 건물 벽 속까지 붙여, 문이 건물에서 나온 입구처럼 보이게 해요."""
    t = np.asarray(t, float); t = t / np.linalg.norm(t); n = np.array([-t[1], t[0]]); c = np.asarray(p, float) + t * 0.55
    yaw = -np.arctan2(t[1], t[0])
    vc = np.asarray(p, float) + t * (0.3 + depth / 2)                                      # 현관 가운데 (문 바로 뒤부터 벽 속까지)
    m.box((vc[0], y0 - 0.13, vc[1]), (depth, 0.12, w + 0.9), TBC["deck2"], yaw=yaw)        # 바닥
    m.box((vc[0], y0 + h, vc[1]), (depth, 0.45, w + 0.9), TBC["vest"], yaw=yaw)           # 지붕
    for s in (-1, 1):
        q = vc + n * s * (w / 2 + 0.22); m.box((q[0], y0, q[1]), (depth, h, 0.44), TBC["vest"], yaw=yaw)   # 양옆 벽
    q = np.asarray(p, float) + t * 0.27                                                    # 앞 테두리(지붕 끝 띠)
    m.box((q[0], y0 + h + 0.45, q[1]), (0.1, 0.06, w + 0.9), TBC["steel"], yaw=yaw)
    m.box((c[0], y0, c[1]), (0.5, h, w), TBC["doorglass"], yaw=yaw)
    for u in np.linspace(-w / 2, w / 2, 5):
        q = c - t * 0.27 + n * u; m.box((q[0], y0, q[1]), (0.08, h, 0.08), TBC["steel"])
    for yy in (y0 + h - 0.08, y0 + 0.0):
        a, b = c - t * 0.27 + n * (w / 2), c - t * 0.27 - n * (w / 2); m.beam(V3(a, yy + 0.04), V3(b, yy + 0.04), 0.09, 0.09, TBC["steel"])
    q = c - t * 0.4 + n * 0.25; m.box((q[0], y0 + 0.95, q[1]), (0.06, 0.9, 0.04), TBC["frame2"])          # 문 손잡이
    q = c - t * 0.4 - n * 0.25; m.box((q[0], y0 + 0.95, q[1]), (0.06, 0.9, 0.04), TBC["frame2"])
TBC.update(doorglass=hexcol("#4a6470"), frame2=hexcol("#c9ccd0"), vest=hexcol("#cfd1d2"))   # vest: 트라이볼 벽빛 현관
# 셋째 값: 현관 깊이 = 문 자리에서 바닥 높이의 벽까지 거리(걸어 보기에서 트라이볼 모형에 쏴서 잰 값 2.8/2.7/3.7 m) + 1 m
_ends = [([(388.4, 31.9), (389.0, 18.1), (389.4, 3.7), (389.66, -1.7)], 3.6, 3.8),     # 남쪽 긴 다리 (벽: 389.8, -2.8)
         ([(364.9, -66.5), (366.55, -64.85)], 3.6, 3.7),                                # 서쪽 (벽: 367.2, -64.2)
         ([(422.2, -39.7), (415.9, -39.75)], 4.6, 4.7)]                                 # 동쪽 (벽: 415.0, -39.8)
for pts, w, dep in _ends:
    a, b = np.array(pts[-2]), np.array(pts[-1]); on_water = _inside(TB_CLIP, *b)
    if on_water: tb_route(pts, w, TBC["deck"], TBC["deck2"])              # 땅 위 출입구는 보행로에 바로 붙어 있어 따로 마루를 깔지 않아요
    tb_door(b, b - a, DECK_Y if on_water else LAND_Y, dep)
# 길가 가로수
_sd = np.array([(346.9, -50.7), (362.2, -19.0), (388.4, 31.9)])
for k in range(len(_sd) - 1):
    a, b = _sd[k], _sd[k + 1]; t = (b - a) / np.linalg.norm(b - a); nrm = np.array([-t[1], t[0]])
    for u in np.arange(4.0, np.linalg.norm(b - a), 9.0):
        q = a + t * u - nrm * 3.4
        if not _inside(TB_CLIP, q[0], q[1], 3.0) and abs(q[0] - 389.0) > 5.0: tree(q[0], q[1], "round", simple=True)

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
    if np.linalg.norm(q - bc) < 12 or _inside(TB_CLIP, q[0], q[1], 7.0): continue
    tree(q[0], q[1], "cherry", simple=(i % 2 == 0))
    q = at(i, -(HWs[i] + 8.0)); tree(q[0], q[1], "round", simple=True)
spots = []
while len(spots) < 70:
    i = rng.integers(0, NS); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(12, 25)))
    if np.linalg.norm(q - bc) < 12 or np.linalg.norm(q - fc) < 9 or _inside(TB_CLIP, q[0], q[1], 7.0): continue
    if any(np.hypot(q[0] - a, q[1] - b) < 5 for a, b in spots): continue
    spots.append((q[0], q[1])); tree(q[0], q[1], rng.choice(["round", "round", "pine", "cherry"]), simple=len(spots) % 3 != 0)
# 잔디밭 풀 포기·들꽃 (걸음은 막지 않게 낮게)
GT = [hexcol(c) for c in ("#7bb158", "#93c46a", "#6aa24c", "#a3cf78")]
FLW = [hexcol(c) for c in ("#f7f3e8", "#f3d24a", "#e8a1c0", "#f7f3e8")]
for _ in range(1600):
    i = int(rng.integers(0, NS)); s = rng.choice([-1, 1]); q = at(i, s * (HWs[i] + rng.uniform(6.6, 25.5)))
    if np.linalg.norm(q - bc) < 12 or np.linalg.norm(q - fc) < 9 or _inside(TB_CLIP, q[0], q[1], 5.0): continue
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
extras = {"water": WY, "water2": TB_WY, "spots": SPOTS, "ground": {"y": -0.3, "color": "#78a453", "mottle": 1},   # 둘레 들판 = 공원 잔디와 같은 색·얼룩
          "canal": {"x": PX.round(2).tolist(), "z": PZ.round(2).tolist(), "hw": HWs.round(2).tolist()}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "central-park-movers.glb"), "central-park movers", extras)
