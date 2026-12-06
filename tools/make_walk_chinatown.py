"""인천 차이나타운·개항장 거리 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진을 보고 모양을 맞춘 어림 모형이에요(실제 거리 배치·크기와 다를 수 있어요).
- 패루(중화가 대문): 붉은 기둥 네 개, 단청 들보, '中華街' 현판 자리, 처마가 크게 들린 노란 기와지붕 세 개, 돌사자
- 차이나타운 거리: 붉은 중국풍 가게(간판·발코니·처마), 길 위로 줄줄이 걸린 빨간 등
- 짜장면박물관(옛 공화춘): 회색 벽돌 2층, 청록 창틀, 아치 창, 붉은·금색 간판 세 개
- 청일조계지 경계계단: 화강암 계단, 왼쪽 중국식·오른쪽 일본식 석등, 꼭대기 공자상
- 개항장 거리: 개항박물관(옛 일본제1은행, 돌집과 둥근 지붕), 붉은 벽돌 대불호텔, 일본식 2층 목조 상점
움직이는 것(chinatown-movers.glb): 흔들리는 등 줄, 가게 앞 깃발.
좌표: x = 동쪽(거리 방향), z = 남쪽, 미터. 거리 높이 0.
사용: python make_walk_chinatown.py ../assets/walk/chinatown.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, mix, save_parts
from figures import standing_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR, HAIR_STYLES
from walkkit import (hangul_text, car, add_walkers, Rand, shade, tint, ground_rect, skirt, railing, tree, lamp, bench, crowd_person, place, cloth_flag,
                     hanok_roof, red_lantern, stone_lantern_cn, stone_lantern_jp, stone_lion, GRANITE, PILLAR, DAN_G, DAN_R, DAN_B,
                     GOLD, LANTERN_R, street_row)

rnd = Rand(33)
m = Mesh(); PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

X0, X1, Z0, Z1 = -95.0, 128.0, -72.0, 40.0
SW = 5.0                                    # 길 반폭 (건물 앞면까지 7)
FRONT = 7.0
C = {k: hexcol(v) for k, v in dict(
    road="#9a5a4c", road2="#8f5246", walk="#b9b2a6", walk2="#aaa397", cobble="#8d8c8e", cobble2="#7f7e81",
    plaza="#b2a894", plaza2="#a69c88", back="#a9a296", grass="#7fa35a", grass2="#749a52", step="#c3bcae", step2="#b5ae9f").items()}

# ── 땅 ────────────────────────────────────────────────────────────
XA, XB = -52.0, 38.0                        # 차이나타운 거리 · 교차로 · 개항장 거리
ground_rect(m, X0, XA, -16, 16, 0.0, C["plaza"], C["plaza2"], step=3.0)               # 패루 앞 광장
ground_rect(m, XA, XB + 10, -2.6, 2.6, 0.0, C["road"], C["road2"], step=1.3)            # 붉은 벽돌 찻길
for z0, z1 in ((-FRONT, -2.6), (2.6, FRONT)): ground_rect(m, XA, XB + 10, z0, z1, 0.0, C["walk"], C["walk2"], step=1.5)
ground_rect(m, XB + 10, X1, -FRONT, FRONT, 0.0, C["cobble"], C["cobble2"], step=1.2)    # 개항장 돌길
ground_rect(m, X0, X1, FRONT, Z1, -0.01, C["back"])                                     # 뒷골목 (건물 아래)
ground_rect(m, X0, X1, -22, -FRONT, -0.01, C["back"])
skirt(m, [(X0, Z1), (X1, Z1)], 0.0, -2.0, hexcol("#8a8378"))
skirt(m, [(X1, -22), (X1, Z1)], 0.0, -2.0, hexcol("#8a8378"))

# ── 건물 도우미 ─────────────────────────────────────────────────────
def building(x, z, w, d, floors, wall, trim, face=-1, glass=None, roof=None, fh=3.3, win=True, y=0.0):
    """네모 건물. face = 앞면 방향(-1 북쪽 길을 봄 = -z, +1 = +z). 앞면 1층은 비워 둠(가게 앞)."""
    glass = glass if glass is not None else hexcol("#6f8f9f"); roof = roof if roof is not None else shade(wall, 0.25)
    H = floors * fh + 0.4
    m.box((x, y, z), (w, H, d), wall, top=roof)
    for f in range(1, floors): m.box((x, y + f * fh - 0.1, z), (w + 0.1, 0.2, d + 0.1), trim)
    m.box((x, y + H, z), (w + 0.12, 0.45, d + 0.12), trim)
    if win:
        for f in range(1, floors):
            for i in range(max(1, int((w - 1) / 2.2))):
                n = max(1, int((w - 1) / 2.2)); u = -w / 2 + (i + 0.5) * w / n
                for s in (-1, 1):
                    m.box((x + u, y + f * fh + 0.8, z + s * (d / 2 + 0.02)), (1.1, 1.5, 0.05), glass)
    return H

def chinese_shop(x, z, w, floors, face, k):
    """중국풍 가게: 붉은 벽 · 1층 붉은 기둥과 금색 글씨 간판 · 2층 발코니 난간 · 위 초록 기와 처마 · 세로 간판 · 등."""
    walls = ["#b33a2e", "#c9b08a", "#a8483a", "#e2d6bf", "#9c3a30", "#d9c7a5"]
    d = 13.0; zc_ = z - face * d / 2              # face = 길 쪽 방향(+1 = +z)
    wall = hexcol(walls[k % len(walls)])
    H = building(x, zc_, w, d, floors, wall, hexcol("#5a2a22"), fh=3.4)
    fz = z                                                                           # 앞면 z
    m.box((x, 0.0, fz + face * 0.03), (w - 0.8, 2.8, 0.1), hexcol("#5f7f8f"))          # 1층 유리문
    for u in (-w / 2 + 0.3, w / 2 - 0.3, -w / 6, w / 6):
        m.cyl((x + u, fz + face * 0.25), 0.18, 0.18, 0.0, 3.2, PILLAR, seg=8)
    sign = hexcol(["#c8312c", "#1f3f6f", "#2a2a2a", "#c8312c"][k % 4])
    m.box((x, 3.0, fz + face * 0.12), (w - 0.6, 0.9, 0.16), sign)                      # 가로 간판
    for i in range(4): m.box((x - w / 2 + 1.4 + i * (w - 2.8) / 3, 3.15, fz + face * 0.22), (0.6, 0.6, 0.04), GOLD)
    if floors >= 2:                                                                  # 2층 발코니
        m.box((x, 3.4, fz + face * 0.6), (w - 0.4, 0.15, 1.2), hexcol("#6a2a22"))
        railing(m, [(x - w / 2 + 0.3, fz + face * 1.15), (x + w / 2 - 0.3, fz + face * 1.15)], 3.55, 0.9, hexcol("#2f7a5a") if k % 2 else hexcol("#c8312c"), post=0.5, w=0.05, bars=2)
        for i in range(3): red_lantern(m, x - w / 3 + i * w / 3, 6.4, fz + face * 0.9, r=0.26)
    if k % 3 != 1:
        hanok_roof(m, x, H + 0.1, zc_, w - 0.6, d - 0.6, rise=1.6, oh=0.8, tile=hexcol("#2f7a5a"), tile2=hexcol("#3a8a66"),
                   under=hexcol("#c8312c"), curl=0.55, ridge=hexcol("#c9a23a"), hip=False)
    else:                                                                    # 납작 지붕 + 앞 처마
        for j in range(6):
            u0 = -w / 2 + j * w / 6
            m.quad((x + u0, H - 0.5, fz), (x + u0 + w / 6, H - 0.5, fz), (x + u0 + w / 6, H - 1.1, fz + face * 1.0), (x + u0, H - 1.1, fz + face * 1.0),
                   hexcol("#2f7a5a") if j % 2 else hexcol("#3a8a66"))
    vx = x + (w / 2 - 0.6) * (1 if k % 2 else -1)                                   # 세로 간판
    m.box((vx, 3.8, fz + face * 0.5), (0.5, 2.6, 0.12), hexcol("#c8312c") if k % 2 else hexcol("#e0b23a"))
    for i in range(4): m.box((vx, 4.0 + i * 0.6, fz + face * 0.57), (0.3, 0.35, 0.03), GOLD if k % 2 else hexcol("#c8312c"))

def machiya(x, z, w, face, k):
    """일본식 2층 목조 상점(개항장): 짙은 나무 판벽, 1층 격자문, 1·2층 사이 작은 처마, 박공 기와지붕."""
    d = 12.0; zc_ = z - face * d / 2
    wood = hexcol(["#5a4636", "#6b5442", "#4f3e31"][k % 3]); plaster = hexcol("#e9e2d2")
    m.box((x, 0.0, zc_), (w, 6.4, d), plaster)
    m.box((x, 0.0, z + face * 0.03), (w, 3.0, 0.1), wood)                                 # 1층 앞 판벽
    for i in range(int(w / 0.18)):                                                     # 격자
        m.box((x - w / 2 + 0.2 + i * 0.18, 0.2, z + face * 0.05), (0.05, 2.5, 0.05), shade(wood, 0.2))
    for j in range(6):                                                                 # 1층 위 작은 처마
        u0 = -w / 2 + j * w / 6
        m.quad((x + u0, 3.3, z), (x + u0 + w / 6, 3.3, z), (x + u0 + w / 6, 2.95, z + face * 0.9), (x + u0, 2.95, z + face * 0.9), hexcol("#4a4e54") if j % 2 else hexcol("#575b62"))
    for i in range(3): m.box((x - w / 3 + i * w / 3, 4.0, z + face * 0.05), (1.4, 1.4, 0.08), hexcol("#cdbf9e"))  # 2층 창(종이창)
    for i in range(3):
        for j in range(4): m.box((x - w / 3 + i * w / 3 - 0.6 + j * 0.4, 4.0, z + face * 0.1), (0.04, 1.4, 0.04), wood)
    for s in (-1, 1):                                                                  # 박공지붕 (용마루 = x 방향)
        m.quad((x - w / 2 - 0.4, 6.4, zc_ + s * (d / 2 + 0.6)), (x + w / 2 + 0.4, 6.4, zc_ + s * (d / 2 + 0.6)), (x + w / 2 + 0.4, 8.6, zc_), (x - w / 2 - 0.4, 8.6, zc_), hexcol("#4a4e54"))
    for u in (-1, 1): m.tri((x + u * w / 2, 6.4, zc_ - d / 2), (x + u * w / 2, 6.4, zc_ + d / 2), (x + u * w / 2, 8.5, zc_), plaster)
    m.beam((x - w / 2 - 0.5, 8.65, zc_), (x + w / 2 + 0.5, 8.65, zc_), 0.3, 0.25, hexcol("#33363b"))
    m.box((x, 3.5, z + face * 0.2), (2.4, 0.5, 0.08), hexcol("#2a2a2a")); m.box((x, 3.58, z + face * 0.25), (2.0, 0.34, 0.02), hexcol("#e8e4d8"))  # 간판

# ── 패루 ──────────────────────────────────────────────────────────
PX = -62.0
def paeru():
    gold_tile, gold2 = hexcol("#d9a43a"), hexcol("#c8932e")
    zs = (-6.0, -2.9, 2.9, 6.0)
    for z in zs:
        h = 7.2 if abs(z) < 3 else 5.6
        m.box((PX, 0.0, z), (1.3, 0.9, 1.3), hexcol("#cfcac0"))                              # 받침돌
        m.cyl((PX, z), 0.36, 0.34, 0.9, h, PILLAR, seg=12)
        for s in (-1, 1): m.box((PX + s * 0.75, 0.0, z), (0.25, 1.6, 0.5), hexcol("#cfcac0"))   # 버팀돌
    def beams(z0, z1, ytop, n=3):
        for i in range(n):
            y = ytop - i * 0.55
            m.box((PX, y, (z0 + z1) / 2), (0.55, 0.45, abs(z1 - z0) + 0.7), [DAN_G, DAN_B, DAN_R][i % 3])
            for k in range(int(abs(z1 - z0) / 0.7)):                                         # 그림 칸
                zz = min(z0, z1) + 0.35 + k * 0.7
                for s in (-1, 1): m.box((PX + s * 0.285, y + 0.08, zz), (0.02, 0.3, 0.5), [GOLD, hexcol("#f2efe6"), hexcol("#2f6a8f")][(i + k) % 3])
    beams(-2.9, 2.9, 6.3); beams(-6.0, -2.9, 4.8, 2); beams(2.9, 6.0, 4.8, 2)
    m.box((PX, 4.9, 0), (0.4, 1.5, 3.0), hexcol("#1f3f6f"))                                   # 현판 中華街
    for s in (-1, 1): m.box((PX + s * 0.22, 5.0, 0), (0.02, 1.3, 2.8), hexcol("#1f3f6f"))
    for i in range(3):
        for s in (-1, 1): m.box((PX + s * 0.24, 5.2, -0.9 + i * 0.9), (0.02, 0.9, 0.6), GOLD)
    m.box((PX, 6.85, 0), (1.1, 0.5, 6.8), DAN_G)                                             # 공포 띠
    hanok_roof(m, PX, 7.5, 0.0, 6.6, 1.4, yaw=-np.pi / 2, rise=1.3, oh=1.0, tile=gold_tile, tile2=gold2, under=DAN_G, curl=0.9, ridge=hexcol("#2f7a5a"), hip=False)
    for s in (-1, 1):
        zc_ = s * 4.45; m.box((PX, 5.35, zc_), (0.9, 0.4, 3.6), DAN_G)
        hanok_roof(m, PX, 5.95, zc_, 3.2, 1.2, yaw=-np.pi / 2, rise=1.0, oh=0.8, tile=gold_tile, tile2=gold2, under=DAN_G, curl=0.9, ridge=hexcol("#2f7a5a"), hip=False)
    for s in (-1, 1): stone_lion(m, PX - 2.4, 0.0, s * 4.4, 0.0)
paeru()

# ── 인천역 · 역 앞 찻길 · 횡단보도 (사진 참고: 1960년 역사, 2층 세로 창 줄, 지붕 위 파란 '인천역' 글자) ──────
RX0, RX1, RZ0, RZ1 = -112.0, -96.0, -150.0, 110.0           # 4차로 찻길 (남북)
FX = -138.0                                                 # 역 건물 앞면 x
ASPH, ASPH2, LINE_W, LINE_Y = hexcol("#56585c"), hexcol("#4d4f53"), hexcol("#eeeeea"), hexcol("#e2b23a")
ground_rect(m, RX0, RX1, RZ0, RZ1, 0.0, ASPH, ASPH2, step=4.0)
def walkway(x0, x1, z0, z1, h=0.15, col=None, col2=None):
    """보도: 턱(연석) 높이 h 의 블록, 위는 얼룩 보도블록."""
    col = col if col is not None else hexcol("#b9b2a4"); col2 = col2 if col2 is not None else hexcol("#aaa294")
    m.box(((x0 + x1) / 2, 0.0, (z0 + z1) / 2), (x1 - x0, h - 0.005, z1 - z0), hexcol("#c9c6be"))
    ground_rect(m, x0, x1, z0, z1, h, col, col2, step=1.0 if (x1 - x0) < 6 else 2.0)
walkway(RX1, X0, RZ0, -16.0); walkway(RX1, X0, 16.0, RZ1)                                # 패루 쪽 보도
walkway(RX1, X0, -16.0, 16.0, h=0.02)                                                   # 광장 앞은 턱 없이
walkway(-116.0, RX0, RZ0, RZ1)                                                          # 역 쪽 보도
ground_rect(m, FX - 2, -116.0, -40.0, 40.0, 0.02, hexcol("#bdb6a8"), hexcol("#aea798"), step=2.0)   # 역 앞 광장
for zz in (RZ0, -40.0), (40.0, RZ1):
    ground_rect(m, -160.0, -116.0, zz[0], zz[1], 0.0, C["back"])
ground_rect(m, -160.0, FX - 2, -40.0, 40.0, 0.0, C["back"])
# 차선: 가운데 노란 두 줄, 흰 점선, 정지선, 횡단보도(흰 줄무늬)
CW = 3.2                                                                                # 횡단보도 반폭
for zz in ((RZ0, -CW - 1.6), (CW + 1.6, RZ1)):
    for dx in (-0.18, 0.18): m.box(((RX0 + RX1) / 2 + dx, 0.0, sum(zz) / 2), (0.14, 0.012, zz[1] - zz[0]), LINE_Y)
    for lx in (RX0 + 4.0, RX1 - 4.0):
        for z in np.arange(zz[0] + 2, zz[1] - 3, 9.0): m.box((lx, 0.0, z + 1.5), (0.14, 0.012, 3.0), LINE_W)
m.box((((RX0 + RX1) / 2 + RX1) / 2, 0.0, CW + 1.2), (8.0, 0.012, 0.4), LINE_W)          # 정지선 (북쪽으로 가는 차)
m.box((((RX0 + RX1) / 2 + RX0) / 2, 0.0, -CW - 1.2), (8.0, 0.012, 0.4), LINE_W)
for x in np.arange(RX0 + 0.7, RX1 - 0.4, 1.0): m.box((x, 0.0, 0.0), (0.5, 0.014, 2 * CW), LINE_W)
# 찻길은 모형 밖 멀리(북쪽 인천항 쪽 · 남쪽 신포동 쪽)까지 이어져요. 차가 먼 곳에서 자연스럽게 사라지게.
RZ0E, RZ1E = -560.0, 540.0
for za_, zb_ in ((RZ0E, RZ0), (RZ1, RZ1E)):
    ground_rect(m, RX0, RX1, za_, zb_, 0.0, ASPH, ASPH2, step=8.0)
    walkway(RX1, RX1 + 5.0, za_, zb_); walkway(RX0 - 5.0, RX0, za_, zb_)
    for dx in (-0.18, 0.18): m.box(((RX0 + RX1) / 2 + dx, 0.0, (za_ + zb_) / 2), (0.14, 0.012, zb_ - za_), LINE_Y)
    for lx in (RX0 + 4.0, RX1 - 4.0):
        for z in np.arange(za_ + 2, zb_ - 3, 9.0): m.box((lx, 0.0, z + 1.5), (0.14, 0.012, 3.0), LINE_W)
    for z in np.arange(za_ + 6, zb_ - 4, 24.0):
        lamp(m, RX1 + 4.2, z, y=0.15); lamp(m, RX0 - 4.2, z + 12, y=0.15)
# 길 동쪽: 북성동·신포동 쪽 낮은 상가 (앞 = 서쪽 찻길)
walkway(X0, RX1 + 5.0, RZ0, Z0); walkway(X0, RX1 + 5.0, Z1, RZ1)
street_row(m, rnd, lambda t: (RX1 + 5.2, t), Z1 + 4, RZ1E - 8, lambda t: -np.pi / 2, floors=(2, 4), gap=(0.0, 2.0))
street_row(m, rnd, lambda t: (RX1 + 5.2, t), RZ0E + 8, Z0 - 4, lambda t: -np.pi / 2, floors=(2, 4), gap=(0.0, 2.0))
# 길 서쪽: 남쪽은 상가, 북쪽은 인천항(내항) 철망 담과 긴 창고
street_row(m, rnd, lambda t: (RX0 - 5.2, t), 46.0, RZ1E - 8, lambda t: np.pi / 2, floors=(2, 5), gap=(0.0, 2.5))
railing(m, [(RX0 - 5.6, RZ0E + 4), (RX0 - 5.6, -46.0)], 0.15, 2.0, hexcol("#7d8389"), post=3.0, w=0.05, bars=4)
for k, z in enumerate(np.arange(RZ0E + 20, -110.0, 70.0)):
    L_, D_, H_ = rnd.u(50, 62), rnd.u(26, 34), rnd.u(9, 12); cx = RX0 - 12 - D_ / 2; col_ = hexcol(rnd.pick(["#8fa3b3", "#a9b0b6", "#7f98ad", "#b8b2a6"]))
    m.box((cx, 0.0, z + L_ / 2), (D_, H_, L_), col_, top=shade(col_, 0.2))
    for j in range(int(L_ / 4)): m.box((cx + D_ / 2 + 0.02, 0.0, z + 2 + j * 4), (0.05, H_, 0.12), shade(col_, 0.15))
    for j in range(3): m.box((cx + D_ / 2 + 0.05, 0.0, z + 8 + j * 16), (0.06, 5.0, 6.0), hexcol("#5d6670"))
def ped_signal(x, z, yaw):
    """보행 신호등: 회색 기둥, 검은 함 두 칸(위 빨강 꺼짐 · 아래 초록 사람 켜짐)."""
    m.cyl((x, z), 0.07, 0.07, 0.15, 3.3, hexcol("#8e9297"), seg=8)
    R = frame(x, z, yaw); cx, cz = R(0.18, 0)
    m.box((cx, 2.3, cz), (0.32, 1.0, 0.42), hexcol("#1e1f22"), yaw=yaw)
    fx_, fz_ = R(0.35, 0)
    m.box((fx_, 2.85, fz_), (0.03, 0.34, 0.3), hexcol("#4a2522"), yaw=yaw)                 # 빨강(꺼짐)
    m.box((fx_, 2.4, fz_), (0.03, 0.34, 0.3), hexcol("#7cf0a0"), yaw=yaw)                  # 초록(켜짐)
for x, yaw in ((RX1 + 0.6, np.pi), (RX0 - 0.6, 0.0)):                                   # 길 건너 사람을 보게
    for z in (-CW - 0.4, CW + 0.4): ped_signal(x, z, yaw)
for z in np.arange(-60, 61, 2.2):                                                          # 보도 쪽 볼라드
    if abs(z) > CW + 0.6 and abs(z) > 17:
        m.cyl((RX1 + 0.35, z), 0.1, 0.11, 0.15, 0.95, hexcol("#6c7076"), seg=8)

def station(S):
    """인천역 역사 (앞면 = 로컬 +z, 가운데 = 원점, 폭 48 m · 깊이 14 m)."""
    WT, WT2, GLS, BL = hexcol("#ecebe6"), hexcol("#d9d8d2"), hexcol("#3f5664"), hexcol("#1f5fbf")
    S.box((0, 0.0, -7.0), (48.0, 8.2, 14.0), WT, top=hexcol("#c9c9c4"))
    S.box((0, 8.2, -7.0), (48.4, 0.45, 14.4), WT2)                                       # 지붕 테
    S.box((0, 0.0, 0.0), (44.0, 3.2, 0.1), hexcol("#2c3a44"))                             # 1층 유리 벽
    for u in np.arange(-22.0, 22.1, 2.2): S.box((u, 0.0, 0.06), (0.16, 3.2, 0.12), WT)     # 1층 문살
    for u in (-3.3, 0.0, 3.3): S.box((u, 0.0, 0.08), (2.6, 2.6, 0.06), hexcol("#1e262c"))  # 출입문
    S.box((0, 3.2, 1.4), (46.0, 0.32, 2.9), WT, top=hexcol("#dcdbd6"))                    # 차양
    S.box((0, 3.18, 2.84), (46.0, 0.36, 0.06), WT2)
    S.box((0, 3.24, 2.9), (8.0, 0.28, 0.05), BL)                                         # 차양 위 작은 역 이름판
    sm = Mesh(); wd = hangul_text(sm, "인천역", 0.22, hexcol("#ffffff"), depth=0.03)
    place(S, sm, -wd / 2, 3.27, 2.94)
    # 2층: 앞으로 나온 네모 틀 안에 키 큰 세로 창이 줄지어 있어요
    S.box((0, 3.75, 0.35), (44.6, 0.35, 0.7), WT2); S.box((0, 7.25, 0.35), (44.6, 0.45, 0.7), WT2)
    for s in (-1, 1): S.box((s * 22.1, 3.75, 0.35), (0.4, 3.9, 0.7), WT2)
    S.box((0, 4.1, 0.02), (43.6, 3.15, 0.06), GLS)
    n = 28
    for i in range(n + 1):
        u = -21.8 + i * 43.6 / n; S.box((u, 4.1, 0.25), (0.34, 3.15, 0.5), WT)          # 세로 날개벽
    for i in range(n):
        u = -21.8 + (i + 0.5) * 43.6 / n; S.box((u, 5.55, 0.06), (1.2, 0.06, 0.06), hexcol("#c9ccd0"))   # 창 가로살
    # 지붕 위 파란 글자 '인천역' + 'Incheon Station 仁川驛' 띠
    for u in (-5.6, 0.0, 5.6): S.beam((u, 8.65, -1.6), (u, 9.0, -1.6), 0.12, 0.12, hexcol("#9aa0a6"))
    big = Mesh(); wd = hangul_text(big, "인천역", 3.0, BL, stroke=0.14, depth=0.35, gap=0.2)
    place(S, big, -wd / 2, 9.9, -1.5)
    S.box((0, 9.0, -1.5), (8.2, 0.62, 0.1), hexcol("#f4f4f2"))
    for i in range(18): S.box((-3.6 + i * 0.42, 9.12, -1.43), (0.26, 0.36, 0.03), BL if i < 14 else hexcol("#2a2a2a"))
    # 옆 날개(낮은 단층)와 뒤 지붕 시설
    for s in (-1, 1):
        S.box((s * 30.0, 0.0, -7.0), (12.0, 4.4, 13.0), WT2, top=hexcol("#bdbdb8"))
        for j in range(4): S.box((s * 30.0 - 4.5 + j * 3.0, 1.0, -0.48), (2.0, 2.2, 0.06), GLS)
    S.box((12.0, 8.6, -9.0), (4.0, 1.6, 3.0), hexcol("#b9bab6")); S.box((-14.0, 8.6, -10.0), (3.0, 1.2, 2.4), hexcol("#b9bab6"))
ST = build(station); place(m, ST, FX, 0.0, 0.0, yaw=np.pi / 2)
# 역 앞 광장: 가로수 · 가로등 · 벤치 · 버스 정류장
for x in (-121.0, -131.0):
    for z in (-34.0, -24.0, 24.0, 34.0): tree(m, x, z, rnd, y=0.02, scale=0.9)
for z in (-30.0, -12.0, 12.0, 30.0): lamp(m, -117.0, z, y=0.15)
for z in (-18.0, 18.0):
    bench(m, -124.0, z, -np.pi / 2, y=0.02); bench(m, -129.0, z, np.pi / 2, y=0.02)
for z in (-10.0, 10.0):                                                                   # 둥근 화단
    m.cyl((-127.0, z), 1.6, 1.6, 0.02, 0.5, hexcol("#bdb6a8"), seg=16); m.cyl((-127.0, z), 1.45, 1.45, 0.5, 0.56, hexcol("#5b4a3a"), seg=16)
    for j in range(7):
        a = j * 0.9; ellipsoid(m, (-127.0 + np.cos(a) * 0.9, 0.75, z + np.sin(a) * 0.9), (0.4, 0.3, 0.4), a, hexcol(["#c8312c", "#e0b23a", "#4f8a45"][j % 3]), n=7, k=4)
def bus_stop(x, z):
    """버스 정류장: 지붕 · 뒤 유리판 · 의자 · 노선 표지."""
    m.box((x, 2.5, z), (1.6, 0.12, 4.2), hexcol("#3d6f8f"))
    for dz in (-1.9, 1.9): m.cyl((x - 0.6, z + dz), 0.05, 0.05, 0.15, 2.5, hexcol("#7a8088"), seg=6)
    m.box((x - 0.65, 0.4, z), (0.05, 1.9, 3.8), hexcol("#a9c3cf")); m.box((x - 0.3, 0.55, z), (0.4, 0.06, 2.6), hexcol("#8a6a4a"))
    m.cyl((x + 0.6, z + 2.4), 0.05, 0.05, 0.15, 2.8, hexcol("#7a8088"), seg=6); m.box((x + 0.6, 2.3, z + 2.4), (0.06, 0.6, 0.5), hexcol("#2f8fd0"))
bus_stop(-114.5, -22.0)
# 달리는 자동차: 한국은 오른쪽 통행. 북쪽으로 가는 차(+z → -z)는 동쪽 두 차선, 남쪽으로 가는 차는 서쪽 두 차선.
CAR = {}
for name, kind, col in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "sedan", "#2f4f7f"),
                        ("car_r", "sedan", "#9e2b2b"), ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#2f8fd0"), ("bus_g", "bus", "#3f9a5a")):
    CAR[name] = build(car, kind, hexcol(col))
L_RUN = RZ1E - RZ0E - 10.0
lanes = [(RX1 - 2.0, np.pi / 2, RZ1E - 5.0, ["bus", "car_w", "taxi", "car_s", "bus_g", "car_k", "taxi", "car_w"], 7.5),
         (RX1 - 6.0, np.pi / 2, RZ1E - 5.0, ["car_k", "car_s", "taxi", "car_r", "car_w", "car_b", "taxi", "car_s", "car_k"], 10.5),
         (RX0 + 6.0, -np.pi / 2, RZ0E + 5.0, ["car_b", "taxi", "car_w", "car_s", "car_r", "car_k", "taxi", "car_w", "car_s"], 11.0),
         (RX0 + 2.0, -np.pi / 2, RZ0E + 5.0, ["bus_g", "car_s", "car_k", "taxi", "bus", "car_w", "car_r", "car_b"], 8.0)]
for li, (x, yaw, z0, names, spd) in enumerate(lanes):
    for j, nm in enumerate(names):
        stop = (z0 - (CW + 1.2)) if yaw > 0 else ((-CW - 1.2) - z0)                       # 정지선까지 달린 거리
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], (x, 0.0, z0), yaw, {"kind": "drive", "len": L_RUN, "speed": spd, "phase": (j + 0.37 * li) / len(names),
                      "half": 5.5 if nm.startswith("bus") else 2.3, "lane": li, "stop": round(float(stop), 2),
                      "zone": [RX0 - 1.0, -CW - 1.0, RX1 + 1.0, CW + 1.0]}))

# ── 차이나타운 거리: 가게 줄 · 짜장면박물관 ─────────────────────────────────
MX0, MX1 = 12.0, 34.0                                       # 짜장면박물관 (북쪽)
def jjajang_museum():
    """옛 공화춘: 회색 벽돌 2층, 청록 창틀의 키 큰 창, 1층 아치 창 위 파란 무늬, 붉은·검은 바탕 금색 간판 셋."""
    x = (MX0 + MX1) / 2; w = MX1 - MX0; d = 14.0; zc_ = -FRONT - d / 2
    brick, brick2, teal = hexcol("#8f8a82"), hexcol("#7f7a73"), hexcol("#2f9a8f")
    m.box((x, 0.0, zc_), (w, 8.4, d), brick, top=hexcol("#6a665f"))
    for r in range(int(8.4 / 0.42)):                                                   # 벽돌 줄무늬
        m.box((x, r * 0.42 + 0.2, -FRONT + 0.02), (w, 0.04, 0.03), brick2)
    m.box((x, 8.4, zc_), (w + 0.2, 0.5, d + 0.2), hexcol("#6a665f"))
    m.box((x, 4.0, -FRONT + 0.05), (w + 0.1, 0.25, 0.1), hexcol("#6a665f"))
    n = 6
    for i in range(n):
        u = -w / 2 + (i + 0.5) * w / n; cx = x + u
        if i in (2, 3):                                                                # 가운데 문
            if i == 2:
                m.box((x, 0.0, -FRONT + 0.04), (2.4, 3.0, 0.08), teal)
                m.box((x, 0.1, -FRONT + 0.06), (2.0, 2.7, 0.06), hexcol("#1f2a2e"))
            continue
        m.box((cx, 0.7, -FRONT + 0.04), (1.3, 2.4, 0.08), teal)                         # 1층 창
        m.box((cx, 0.85, -FRONT + 0.06), (1.0, 2.1, 0.06), hexcol("#4f6f78"))
        for k in range(7):                                                             # 아치 머리 파란 무늬
            a0, a1 = np.pi * k / 7, np.pi * (k + 1) / 7
            P = lambda a, r_: (cx + r_ * np.cos(a), 3.1 + r_ * 0.55 * np.sin(a), -FRONT + 0.08)
            m.quad(P(a0, 0.7), P(a1, 0.7), P(a1, 0.95), P(a0, 0.95), hexcol("#5b7fb0") if k % 2 else hexcol("#e8e4d8"))
    for i in range(n):                                                                 # 2층 키 큰 창
        cx = x - w / 2 + (i + 0.5) * w / n
        m.box((cx, 4.7, -FRONT + 0.04), (1.2, 2.6, 0.08), teal); m.box((cx, 4.85, -FRONT + 0.06), (0.9, 2.3, 0.06), hexcol("#4f6f78"))
        m.box((cx, 6.0, -FRONT + 0.08), (0.9, 0.06, 0.04), teal)
    for j, (col, u) in enumerate(((hexcol("#c8312c"), -6.5), (hexcol("#1c1c1e"), 0.0), (hexcol("#c8312c"), 6.5))):   # 간판 셋
        m.box((x + u, 3.35, -FRONT + 0.12), (5.0, 1.0, 0.12), col)
        for k in range(4 if j != 1 else 3):
            kk = 4 if j != 1 else 3
            m.box((x + u - 1.8 + k * 3.6 / (kk - 1), 3.45, -FRONT + 0.2), (0.75, 0.75, 0.04), GOLD)
jjajang_museum()
k = 0
for side, xs in ((-1, np.arange(XA + 6, MX0 - 5, 11.0)), (1, np.arange(XA + 6, XB - 2, 11.0))):
    for x in xs:
        fl = 2 + (k % 3 == 0)
        chinese_shop(x, side * FRONT, 10.4, fl, -side, k); k += 1

# 길 위 빨간 등 줄 (흔들려요)
def lantern_string(mm, span, n, sag=0.5):
    zs = np.linspace(-span / 2, span / 2, n + 2)[1:-1]
    pts = [(0.0, -sag * (1 - (2 * z / span) ** 2), z) for z in np.linspace(-span / 2, span / 2, 12)]
    for a, b in zip(pts[:-1], pts[1:]): mm.beam(a, b, 0.025, 0.025, hexcol("#2a2a2a"))
    for z in zs:
        y = -sag * (1 - (2 * z / span) ** 2); red_lantern(mm, 0.0, y, z, r=0.3)
STR = build(lantern_string, 2 * FRONT, 5)
for i, x in enumerate(np.arange(XA + 2, XB + 6, 6.5)):
    PARTS.append((f"lan{i}", "lanterns", STR, (x, 6.6, 0.0), 0.0, {"kind": "sway", "phase": i * 0.7}))
    for s in (-1, 1): m.beam((x, 6.4, s * FRONT), (x, 6.8, s * (FRONT - 0.3)), 0.06, 0.06, hexcol("#2a2a2a"))
# 가게 앞 붉은 깃발
BAN = build(cloth_flag, 0.8, 2.2, [hexcol("#c8312c")] * 4, cols=4)
for i, x in enumerate(np.arange(XA + 10, XB, 22.0)):
    for s in (-1, 1):
        px, pz = x + 3 * s, s * (FRONT - 0.6)
        m.cyl((px, pz), 0.05, 0.05, 0.0, 4.6, hexcol("#2a2a2a"), seg=6)
        PARTS.append((f"ban{i}_{s}", "ban", BAN, (px, 4.5, pz), np.pi / 2 * (1 if s < 0 else -1) + 0.3, {"kind": "flag", "len": 0.8, "phase": i + s}))
# 길가 노점·화분·벤치
for x in np.arange(XA + 4, XB, 9.0):
    for s in (-1, 1):
        z = s * (FRONT - 1.6)
        if rnd.chance(0.4):
            m.box((x, 0.0, z), (1.6, 0.9, 0.8), hexcol("#b9c0c6"), top=hexcol("#e9e3d2"))      # 만두·월병 판매대
            for j in range(4): sphere(m, x - 0.55 + j * 0.37, 0.98, z, 0.13, hexcol("#f2ead8"), seg=8, rings=3, sy=0.8)
            for j in range(3): m.cyl((x - 0.4 + j * 0.4, z), 0.18, 0.18, 0.9, 1.05, hexcol("#b0844a"), seg=8)
        elif rnd.chance(0.5):
            lathe(m, x, z, [(0.3, 0.0), (0.38, 0.6)], hexcol("#a8483a"), seg=10); ellipsoid(m, (x, 0.9, z), (0.5, 0.45, 0.5), 0, hexcol("#4f8a45"), n=8, k=5)

# ── 교차로 · 청일조계지 경계계단 ───────────────────────────────────────
SX0, SX1 = 39.5, 46.5; SZ0 = -FRONT; TOPY = 12.0
FLIGHTS = [(16, 2.0), (16, 2.5), (16, 2.5), (16, 0)]      # (계단 수, 다음 쉼터 길이)
RISE, RUN = TOPY / sum(n for n, _ in FLIGHTS), 0.34
z = SZ0; y = 0.0; STEPS = []
for n, land in FLIGHTS:
    for i in range(n):
        STEPS.append((z, y)); m.box(((SX0 + SX1) / 2, -0.2, z - RUN / 2), (SX1 - SX0, y + RISE + 0.2, RUN), C["step"] if i % 2 else C["step2"])
        z -= RUN; y += RISE
    if land:
        m.box(((SX0 + SX1) / 2, -0.2, z - land / 2), (SX1 - SX0, y + 0.2, land), C["plaza"]); z -= land
STAIR_TOP_Z = z
for s, X in ((-1, SX0), (1, SX1)):                                                       # 양쪽 돌담 + 석등
    for zz, yy in STEPS[::3]:
        m.box((X + s * 0.45, -0.2, zz - 0.5), (0.9, yy + 1.1, 1.05), GRANITE[(int(zz) + s) % 4])
    for j, (zz, yy) in enumerate(STEPS[1::6]):
        (stone_lantern_cn if s < 0 else stone_lantern_jp)(m, X + s * 0.45, yy + 0.95, zz - 0.5, 0.0)
# 계단 양옆 언덕 (집과 나무가 있는 비탈)
def hill_y(z): return float(np.clip((-z - 22.0) / (abs(STAIR_TOP_Z) - 22.0), 0, 1)) * TOPY
HX0, HX1 = 0.0, 92.0
zs = np.arange(-22.0, Z0 - 0.01, -2.0)
for x0, x1 in ((HX0, SX0 - 0.9), (SX1 + 0.9, HX1)):
    xs_ = np.linspace(x0, x1, max(2, int((x1 - x0) / 3) + 1))
    for i in range(len(xs_) - 1):
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            m.quad((xs_[i], hill_y(za), za), (xs_[i + 1], hill_y(za), za), (xs_[i + 1], hill_y(zb), zb), (xs_[i], hill_y(zb), zb), C["grass"] if (i + j) % 2 else C["grass2"])
    skirt(m, [(x0, -22), (x1, -22)], 0.0, -0.5, hexcol("#8a8378"))
for X in (HX0, HX1):
    for j in range(len(zs) - 1):
        za, zb = zs[j], zs[j + 1]
        m.quad((X, hill_y(za), za), (X, hill_y(zb), zb), (X, -0.2, zb), (X, -0.2, za), hexcol("#8a8378"))
m.quad((HX0, TOPY, Z0), (HX1, TOPY, Z0), (HX1, -0.2, Z0), (HX0, -0.2, Z0), hexcol("#8a8378"))
for _ in range(40):                                                                        # 비탈의 나무
    x = rnd.u(HX0 + 2, HX1 - 2); z = rnd.u(Z0 + 2, -26)
    if SX0 - 4 < x < SX1 + 4: continue
    tree(m, x, z, rnd, y=hill_y(z) - 0.1, scale=rnd.u(0.8, 1.1))
# 꼭대기: 공자상과 작은 광장 (자유공원 아래)
TZ = (STAIR_TOP_Z + Z0) / 2
ground_rect(m, SX0 - 8, SX1 + 8, Z0 + 1, STAIR_TOP_Z, TOPY + 0.02, C["plaza"], C["plaza2"], step=2.0)
m.box(((SX0 + SX1) / 2, TOPY, TZ - 2), (2.6, 1.6, 2.6), hexcol("#a9a49a"))
standing_person(m, (SX0 + SX1) / 2, TOPY + 1.6, TZ - 2, np.pi / 2, hexcol("#e9e6de"), hexcol("#e9e6de"), skin=hexcol("#ecebe6"),
                hair=hexcol("#dcd9d1"), scale=2.3, pose=0, skirt=True, style="bun", sleeve="long")
ellipsoid(m, ((SX0 + SX1) / 2 + 0.25, TOPY + 1.6 + 2.3 * 1.5, TZ - 2), (0.12, 0.2, 0.14), np.pi / 2, hexcol("#dcd9d1"), n=8, k=5)   # 수염

# ── 개항장 거리 ───────────────────────────────────────────────────────
def port_museum(x0, x1):
    """개항박물관(옛 일본제1은행 인천지점, 1899): 화강암 돌집, 가운데 현관과 둥근 지붕, 아치 창, 처마 돌림띠."""
    x = (x0 + x1) / 2; w = x1 - x0; d = 13.0; zc_ = -FRONT - d / 2 - 1.0; stone, stone2 = hexcol("#d4cdbd"), hexcol("#c4bcab")
    m.box((x, 0.0, zc_), (w, 0.8, d + 1.6), hexcol("#b3ab9b"))                              # 기단
    m.box((x, 0.8, zc_), (w - 0.6, 7.2, d), stone)
    for r in range(13): m.box((x, 0.8 + r * 0.55, -FRONT - 1.0 + 0.02), (w - 0.6, 0.03, 0.03), stone2)
    m.box((x, 7.8, zc_), (w, 0.5, d + 0.4), hexcol("#bdb5a3")); m.box((x, 8.3, zc_), (w - 0.8, 0.8, d - 0.4), stone)
    for u in (-w / 2 + 2.2, -w / 2 + 4.6, w / 2 - 4.6, w / 2 - 2.2):                      # 아치 창
        cx = x + u; fz = -FRONT - 1.0 + 0.05
        m.box((cx, 2.0, fz), (1.4, 3.6, 0.1), hexcol("#4a5f6a"))
        for k in range(6):
            a0, a1 = np.pi * k / 6, np.pi * (k + 1) / 6
            P = lambda a, r_: (cx + r_ * np.cos(a), 5.6 + r_ * np.sin(a), fz + 0.02)
            m.quad(P(a0, 0.7), P(a1, 0.7), P(a1, 1.0), P(a0, 1.0), stone2 if k % 2 else hexcol("#e2dccf"))
            m.tri((cx, 5.6, fz), P(a0, 0.7), P(a1, 0.7), hexcol("#4a5f6a"))
    cxp = x; fz = -FRONT - 1.0
    m.box((cxp, 0.8, fz + 0.7), (5.4, 6.4, 1.4), stone)                                      # 현관 내민 곳
    for u in (-2.0, -1.2, 1.2, 2.0): m.cyl((cxp + u, fz + 1.3), 0.25, 0.22, 0.8, 6.6, hexcol("#e2dccf"), seg=10)   # 기둥
    m.box((cxp, 0.8, fz + 1.42), (1.9, 3.2, 0.06), hexcol("#3a2e25"))                          # 문
    m.box((cxp, 6.6, fz + 0.9), (5.8, 0.6, 1.8), hexcol("#bdb5a3"))
    for i in range(4): m.box((cxp, 0.0, fz + 1.6 + 0.35 * (3 - i)), (3.6, 0.2 * (i + 1), 0.35), stone2)   # 계단
    lathe(m, cxp, zc_ + 1.0, [(2.2, 9.1), (2.2, 10.0), (2.0, 10.6), (1.6, 11.4), (0.9, 12.0), (0.2, 12.3)], hexcol("#6f8f86"), seg=16,
          cols=[hexcol("#bdb5a3"), hexcol("#6f8f86"), hexcol("#6f8f86"), hexcol("#7f9f96"), hexcol("#7f9f96")])          # 둥근 지붕
    m.cyl((cxp, zc_ + 1.0), 0.08, 0.06, 12.3, 13.2, hexcol("#3a3a3a"), seg=6)
    m.box((cxp, 5.2, fz + 1.45), (3.0, 0.6, 0.06), hexcol("#2a2a2a"))                         # 이름판
def daebul_hotel(x0, x1):
    """대불호텔(우리나라 첫 서양식 호텔 자리): 붉은 벽돌 3층, 흰 돌림띠, 아치 창."""
    x = (x0 + x1) / 2; w = x1 - x0; d = 12.0; zc_ = FRONT + d / 2
    H = building(x, zc_, w, d, 3, hexcol("#a5523f"), hexcol("#efe9dc"), glass=hexcol("#4f6670"), fh=3.6, win=False)
    for f in range(3):
        for i in range(5):
            cx = x - w / 2 + (i + 0.5) * w / 5
            m.box((cx, f * 3.6 + 0.9, FRONT - 0.04), (1.1, 1.9, 0.08), hexcol("#4f6670"))
            m.box((cx, f * 3.6 + 2.8, FRONT - 0.06), (1.4, 0.3, 0.06), hexcol("#efe9dc"))
    m.box((x, 0.0, FRONT - 0.05), (2.2, 2.8, 0.08), hexcol("#3a2e25"))
port_museum(64.0, 84.0)
building(96.0, -FRONT - 7, 14.0, 14, 2, hexcol("#e9e5dc"), hexcol("#a9a294"))            # 근대건축전시관(옛 은행)
for u in (-5, -2.5, 2.5, 5): m.cyl((96.0 + u, -FRONT + 0.3), 0.22, 0.22, 0.0, 6.6, hexcol("#f2efe6"), seg=10)
daebul_hotel(58.0, 76.0)
k = 0
for side, xs in ((-1, (54.0, 110.0, 121.0)), (1, (46.0, 85.0, 96.0, 107.0, 118.0))):
    for x in xs: machiya(x, side * FRONT, 10.4, -side, k); k += 1
for x in np.arange(52, X1 - 2, 12.0):                                                       # 옛날식 가로등
    for s in (-1, 1):
        z = s * (FRONT - 0.8)
        m.cyl((x, z), 0.1, 0.08, 0.0, 3.8, hexcol("#2a2d31"), seg=8)
        m.beam((x, 3.8, z), (x, 3.8, z - s * 0.6), 0.05, 0.05, hexcol("#2a2d31"))
        lathe(m, x, z - s * 0.6, [(0.05, 3.85), (0.22, 3.6), (0.18, 3.2), (0.05, 3.1)], hexcol("#f6e7b0"), seg=6)
# 인력거 (개항장 거리 장식)
def rickshaw(x, z, yaw):
    R = frame(x, z, yaw); red = hexcol("#7a2a22")
    def P(u, v, h): px, pz = R(u, v); return np.array([px, h, pz])
    for v in (-0.55, 0.55):
        c = P(0, v, 0.65); ax = np.array([np.sin(yaw), 0, np.cos(yaw)])
        from walkkit import spoked_wheel
        spoked_wheel(m, c, ax, 0.65, hexcol("#2a2a2a"), spokes=12, rim=0.04)
    m.box(tuple(P(0.0, 0, 0.7)), (0.9, 0.5, 1.0), red, yaw=yaw); m.box(tuple(P(-0.35, 0, 1.2)), (0.2, 0.8, 1.0), red, yaw=yaw)
    for v in (-0.45, 0.45):
        m.beam(P(0.3, v, 0.75), P(2.2, v * 0.9, 0.85), 0.05, 0.05, hexcol("#6b4a32"))
    for k in range(6):
        a = np.pi * k / 5
        m.beam(P(-0.4 + 0.5 * np.cos(a) * 0.4, -0.5, 1.6 + 0.45 * np.sin(a)), P(-0.4 + 0.5 * np.cos(a) * 0.4, 0.5, 1.6 + 0.45 * np.sin(a)), 0.05, 0.05, hexcol("#2a2a2a"))
rickshaw(88.0, 3.0, 0.3)

# ── 사람들 ────────────────────────────────────────────────────────────
for _ in range(46):
    x = rnd.u(X0 + 4, X1 - 4); z = rnd.u(-FRONT + 1.0, FRONT - 1.0) if x > XA else rnd.u(-12, 12)
    if abs(x - PX) < 2.5 or (SX0 - 1 < x < SX1 + 1 and z < -FRONT + 2): continue
    crowd_person(m, x, z, rnd.pick([0.0, np.pi]) + rnd.u(-0.5, 0.5), rnd)
for _ in range(6):
    zz, yy = STEPS[rnd.i(len(STEPS))]; crowd_person(m, rnd.u(SX0 + 0.8, SX1 - 0.8), zz - 0.17, rnd.pick([np.pi / 2, -np.pi / 2]), rnd, y=yy + RISE)
for k in range(3): crowd_person(m, (SX0 + SX1) / 2 + rnd.u(-6, 6), TZ + rnd.u(1, 3), rnd.u(0, 6), rnd, y=TOPY + 0.02)
for k, x in enumerate((-20.0, 5.0, 30.0)):                                                 # 가게 앞 요리사
    standing_person(m, x, 0.0, -FRONT + 1.2, np.pi / 2, hexcol("#f6f6f2"), hexcol("#2f3b4c"), skin=SKIN[k % 3], hair=HAIR[k % 4], pose=1,
                    sleeve="long", cap=hexcol("#f6f6f2"), apron=hexcol("#f6f6f2"))

out = sys.argv[1] if len(sys.argv) > 1 else "chinatown.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
m.save(out, "chinatown-walk")
# 걸어 다니는 사람들 (팔다리를 흔들며 거리를 오가요)
add_walkers(PARTS, [(-48.0, -5.0, 0.0, 60.0), (-40.0, 5.2, 0.0, 70.0), (-30.0, 1.4, 0.0, 50.0), (-20.0, -1.6, 0.0, 45.0), (-46.0, 3.8, 0.0, 34.0),
                    (-92.0, -9.0, 0.0, 26.0), (-90.0, 10.0, 0.0, 24.0), (52.0, -4.2, 0.0, 62.0), (58.0, 4.4, 0.0, 56.0), (66.0, 0.6, 0.0, 42.0),
                    (-120.0, -30.0, -np.pi / 2, 24.0), (-118.5, 20.0, np.pi / 2, 22.0)], rnd)
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
SPOTS = {
    "start": sp(-121.0, 0.02, 0.0),                       # 인천역에서 내려 길을 건너요
    "gate": sp(PX + 4.0, 0.0, 0.0),
    "lantern": sp(-14.0, 0.0, 0.0),
    "jjajang": sp((MX0 + MX1) / 2, 0.0, -3.6),
    "stairs": sp((SX0 + SX1) / 2, TOPY + 0.02, STAIR_TOP_Z - 2.0),
    "museum": sp(74.0, 0.0, -3.0),
    "hwagyo": sp(3.0, 0.0, -2.5),
    "hotel": sp(60.0, 0.0, FRONT - 3.0),
    "rickshaw": sp(84.5, 0.0, 3.5),
    "bank18": sp(98.0, 0.0, -2.5),
}
extras = {"water": -50.0, "minWalkY": -0.5, "spots": SPOTS, "backdrop": "town",
          "ground": {"y": -0.05, "color": "#a49d90", "hole": [[X0, -16], [0, -16], [0, -22], [HX0, Z0], [HX1, Z0], [HX1, -22], [X1, -22], [X1, Z1], [X0, Z1]]}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "chinatown-movers.glb"), "chinatown movers", extras)
print("spots", SPOTS)
