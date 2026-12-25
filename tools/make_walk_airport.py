"""인천국제공항 제1여객터미널 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진(경향신문·코리아버스인포 등 출국장 사진, 인천공항 안내 지도)을 보고 모양을 맞춘 어림 모형이에요.
실제 터미널은 1 km 넘게 활처럼 휘어 있지만, 여기서는 가운데 한 토막(약 200 m)을 곧게 펴서 나타냈어요.
- 3층 출발층 찻길: 한 방향(서쪽으로) 4차로, 하얀 기둥이 받치는 커다란 유리 캐노피, 내려 주는 차·버스
- 체크인 홀: 하얀 격자 철골 아치와 유리 채광창 띠, 섬처럼 놓인 카운터(A~F 글자 기둥), 출발 안내판
- 출국 심사 벽을 지나 면세구역: 가게, 한국 전통 정자, '왕가의 산책' 행렬(움직여요)
- 공항 쪽 큰 유리벽 너머: 탑승교에 붙은 비행기 세 대, 유도로를 달리는 비행기, 관제탑
- 찻길 건너: 교통센터(둥근 유리 지붕)
움직이는 것(airport-movers.glb): 유리(벽·채광창·캐노피), 찻길의 차, 유도로 비행기, 걷는 사람, 왕가의 산책 행렬.
좌표: x = 동쪽(터미널 길이 방향), z = 남쪽(찻길 쪽), 미터. 출발층 바닥 높이 0, 비행기가 있는 바깥 땅은 AY = -3.6.
사용: python make_walk_airport.py ../assets/walk/airport.glb
"""
import os, sys, numpy as np
import glbkit
from glbkit import Mesh, hexcol, mix, save_parts, foliage_on, bush_mark, tree_mark
from figures import standing_person, seated_person, sphere, lathe, ellipsoid, tube, loft, flat, frame, SKIN, HAIR, HAIR_STYLES
from walkkit import (letters, Rand, shade, tint, ground_rect, railing, tree, lamp, bench, crowd_person, place, scaled, cloth_flag,
                     car, add_walkers, walker_parts, mirror_z, hanok_roof, street_row, DAN_G, hangul_text, _GLYPHS, light_person)
car_mesh = car
def V(x, y, z): return np.array([x, y, z], float)

rnd = Rand(51)
m = Mesh(); PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

AY = -3.6                                   # 공항 쪽 땅(계류장) 높이
HX0, HX1 = -102.0, 102.0                    # 체크인 홀 토막
FZ = 30.0                                   # 찻길 쪽 유리벽
SZ_ = -34.0                                 # 출국 심사 벽
AZ = -74.0                                  # 공항 쪽 유리벽
RA, RB = -640.0, 640.0                      # 찻길 길이 (모형 밖 멀리까지)
C = {k: hexcol(v) for k, v in dict(
    floor="#e4e1da", floor2="#d9d6ce", floor3="#cfcbc2", curb="#c6c2b8", walk="#cfcac0", walk2="#c4bfb5",
    asphalt="#5f6266", asph2="#585b5f", line="#f2f0ea", yellow="#e9b425", apron="#b9b8b2", apron2="#b0afa9", grass="#8fa86a",
    white="#f4f5f3", steel="#dfe3e6", steel2="#c9ced3", mull="#9aa3ab", glass="#9fc4d6", roofo="#4f9a96", roofo2="#3f8783",
    pylon="#4a5058", letter="#f2c230", board="#15191e", blue="#1f5fbf", sky="#2a8fd0", counter="#d7dbde", counter2="#8d969e",
    belt="#3a3f45", shop1="#c8322a", shop2="#2f62a8", shop3="#2a8a5a", shop4="#6d4fa0", wood="#8a6a4c", plant="#4f8a3a").items()}

# ── 5x7 점 글꼴 (글자 기둥, 안내판, 문 번호) ─────────────────────────────────────
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"], "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"], "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"], "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"], "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"], "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"], "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"], "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"], "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"], "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"], "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"], "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"], "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"], "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"], "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"], "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"], "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"], "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"], "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"], "i": ["00100", "00000", "01100", "00100", "00100", "00100", "01110"], "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"], " ": ["00000"] * 7,
}
def pixel_text(mm, text, px, col, depth=0.04):
    """점 글꼴 글씨 (왼쪽 아래 = 원점, +x 로, 앞 = +z). 너비를 돌려줘요."""
    for n, ch in enumerate(text):
        for r, row in enumerate(FONT[ch]):
            for c_, v in enumerate(row):
                if v == "1": mm.box((n * 6 * px + (c_ + 0.5) * px, (6 - r) * px, 0.0), (px * 1.02, px * 1.02, depth), col)
    return len(text) * 6 * px - px
def sign_text(text, px, col, x, y, z, yaw=0.0, depth=0.04):
    """가운데 맞춘 글씨를 (x, y, z) 에 (yaw 로 돌려) 붙여요."""
    em = px * 7 / .72; letters(WSIGN, text, x, y + px * 3.5 - em * 1.1 * .47, z, yaw, em * 1.1, col, depth / 2 + .012)      # 대문자 높이를 예전 점 글씨(px × 7)와 같게, 진짜 글꼴로
WSIGN = []
def rot2(u, v, yaw):
    c, s = np.cos(yaw), np.sin(yaw); return np.array([u * c + v * s, -u * s + v * c])
def glass_part(name, mm, x=0.0, y=0.0, z=0.0):
    PARTS.append((name, name, mm, (x, y, z), 0.0, {"kind": "glass"}))

# ── 땅과 바닥 ──────────────────────────────────────────────────────────────
ground_rect(m, HX0, HX1, AZ, FZ, 0.0, C["floor"], C["floor2"], step=3.0)                   # 홀 바닥(돌)
for x in np.arange(HX0 + 6, HX1, 12.0): m.box((x, 0.0, (AZ + FZ) / 2), (0.25, 0.012, FZ - AZ), C["floor3"])   # 바닥 줄눈 띠
ground_rect(m, RA, RB, FZ, 46.0, 0.0, C["walk"], C["walk2"], step=3.0)                     # 출발층 보도
m.box((0.0, 0.0, 45.75), (RB - RA, 0.5, 0.5), C["curb"], top=hexcol("#b5b1a7"))            # 높은 갓돌(찻길로 못 내려가요)
for x in np.arange(RA + 1.0, RB, 2.5): m.cyl((x, 45.3), 0.13, 0.13, 0.0, 0.85, hexcol("#8d959c"), seg=8)   # 볼라드
for x in np.arange(RA, RB - 1.0, 2.5): m.box((x + 1.25, 0.62, 45.3), (2.5, 0.16, 0.1), hexcol("#8d959c"))                                    # 볼라드를 잇는 난간(찻길로 못 나가요)
ground_rect(m, RA, RB, 46.0, 61.0, 0.0, C["asphalt"], C["asph2"], step=6.0)                # 출발층 찻길(한 방향 4차로)
ground_rect(m, RA, RB, 61.0, 63.0, 0.0, C["walk"], C["walk2"], step=2.0)
for z in (49.7, 53.4, 57.1):
    for x in np.arange(RA + 3, RB - 3, 9.0): m.box((x, 0.0, z), (4.0, 0.012, 0.14), C["line"])
for x in np.arange(RA + 8, RB - 8, 40.0):                                                   # 화살표(서쪽으로)
    for z in (51.6, 55.3, 59.0):
        m.box((x, 0.0, z), (3.0, 0.012, 0.25), C["line"]); m.tri((x - 2.4, 0.013, z), (x - 1.5, 0.013, z - 0.7), (x - 1.5, 0.013, z + 0.7), C["line"])
# 출발층은 높이 떠 있는 다리: 가장자리 벽과 기둥(아래 땅은 AY)
m.box((0.0, AY, 63.2), (RB - RA, -AY + 1.1, 0.4), C["curb"], top=C["steel2"])               # 찻길 바깥 난간벽
for x in np.arange(RA + 10, RB - 9, 22.0):
    for z in (40.0, 55.0): m.box((x, AY, z), (1.6, -AY - 0.6, 1.6), C["curb"])
for xa_, xb_ in ((RA, HX0), (HX1, RB)):                                                    # 홀 토막 밖 터미널 앞 벽(아래)
    m.box(((xa_ + xb_) / 2, AY, FZ - 0.1), (xb_ - xa_, -AY, 0.3), C["curb"])
ground_rect(m, -700.0, 700.0, -480.0, AZ - 1.0, AY, C["apron"], C["apron2"], step=12.0)
ground_rect(m, -700.0, 700.0, -560.0, -480.0, AY, C["grass"], hexcol("#86a062"), step=20.0)   # 활주로 바깥 풀밭
m.box((0.0, AY - 3.2, -561.0), (1400.0, 3.2, 2.0), hexcol("#9a968c"), top=hexcol("#b5b1a7"))  # 바다와 맞닿은 둑
for x in np.arange(-690.0, 690.0, 9.0):                                                       # 둑 앞 돌 (테트라포드 느낌)
    ellipsoid(m, (x + rnd.u(-2, 2), AY - 2.6, -563.5 + rnd.u(-0.8, 0.8)), (2.2, 1.1, 1.6), rnd.u(0, 3), hexcol("#8f8b82"), n=6, k=4)
ground_rect(m, -700.0, 700.0, -390.0, -330.0, AY + 0.01, hexcol("#5d6064"), hexcol("#575a5e"), step=20.0)   # 둘째 활주로(내리는 쪽)
for x in np.arange(-680, 680, 40.0): m.box((x, AY + 0.02, -360.0), (18.0, 0.01, 0.6), C["line"])
for zc_ in (-270.0, -360.0):                                                                  # 활주로 가장자리 줄과 끝 줄무늬
    for e in (-28.0, 28.0): m.box((0.0, AY + 0.02, zc_ + e), (1360.0, 0.01, 0.5), C["line"])
    for xe in (-660.0, 660.0):
        for k in range(8): m.box((xe, AY + 0.02, zc_ - 22.0 + k * 6.3), (30.0, 0.01, 1.8), C["line"])
for x in np.arange(-500.0, 520.0, 125.0):                                                     # 유도로 → 활주로 잇는 노란 줄
    m.beam((x, AY + 0.02, -190.0), (x, AY + 0.02, -360.0), 0.3, 0.01, C["yellow"])     # 계류장(콘크리트)
m.box((0.0, AY, AZ - 0.6), (RB - RA, -AY, 1.2), C["curb"])                                  # 공항 쪽 벽 아래
for (a, b) in (((-200.0, -96.0), (200.0, -96.0)), ((-500.0, -190.0), (500.0, -190.0))):    # 노란 유도선
    m.beam((a[0], AY + 0.02, a[1]), (b[0], AY + 0.02, b[1]), 0.3, 0.01, C["yellow"])
m.beam((-700.0, AY + 0.02, -215.0), (700.0, AY + 0.02, -215.0), 0.3, 0.01, C["yellow"])                          # 둘째 유도로
for gx in (-70.0, 0.0, 70.0): m.beam((gx, AY + 0.02, -80.0), (gx, AY + 0.02, -190.0), 0.3, 0.01, C["yellow"])
ground_rect(m, -700.0, 700.0, -300.0, -240.0, AY + 0.01, hexcol("#5d6064"), hexcol("#575a5e"), step=20.0)   # 활주로
for x in np.arange(-680, 680, 40.0): m.box((x, AY + 0.02, -270.0), (18.0, 0.01, 0.6), C["line"])

# ── 출발층 유리 캐노피 (하얀 나무 모양 기둥 + 격자 + 유리) ─────────────────────────
CY = 15.0
for x in np.arange(HX0 - 6, HX1 + 7, 24.0):
    m.cyl((x, 44.0), 0.55, 0.45, 0.0, CY - 3.0, C["white"], seg=14)
    for (dx, dz) in ((-5, -6), (5, -6), (-5, 6), (5, 6), (0, -12)):
        m.beam((x, CY - 3.0, 44.0), (x + dx, CY, 44.0 + dz * 0.9 + (0 if dz > -12 else 2)), 0.22, 0.22, C["white"])
for z in np.arange(FZ + 1.0, 60.0, 3.2): m.beam((HX0 - 12, CY, z), (HX1 + 12, CY, z), 0.16, 0.24, C["steel"])
for x in np.arange(HX0 - 12, HX1 + 12.1, 4.0): m.beam((x, CY, FZ + 1.0), (x, CY, 58.6), 0.12, 0.2, C["steel"])
cg = Mesh(); cg.quad((HX0 - 12, CY + 0.15, FZ + 1), (HX1 + 12, CY + 0.15, FZ + 1), (HX1 + 12, CY + 0.15, 58.6), (HX0 - 12, CY + 0.15, 58.6), C["glass"])
glass_part("canopy_glass", cg)
# 내려 주는 곳 표지판과 의자, 화분
for x in np.arange(HX0 + 8, HX1, 24.0):
    m.cyl((x, 45.0), 0.08, 0.08, 0.0, 3.6, C["mull"], seg=8)
    m.box((x, 2.6, 45.0), (1.6, 1.0, 0.12), C["blue"]); sign_text(str(int((x - HX0) // 24) + 1), 0.09, C["white"], x, 2.75, 45.07)
for x in np.arange(HX0 + 20, HX1, 24.0):
    bench(m, x, 41.5, np.pi, y=0.0); bench(m, x + 2.2, 41.5, np.pi, y=0.0)
    m.cyl((x - 4, 38.0), 0.7, 0.6, 0.0, 0.7, hexcol("#8f9499"), seg=12, top=hexcol("#5b4a3a"))
    if foliage_on(): bush_mark(m, x - 4, 0.42, 38.0, 0.8, "shrub", 1.35)
    else: ellipsoid(m, (x - 4, 0.7, 38.0), (0.8, 0.9, 0.8), 0.0, C["plant"], n=8, k=5, under=shade(C["plant"], 0.3))

# ── 체크인 홀 지붕: 격자 철골 아치 + 유리 채광창 띠 ─────────────────────────────
def roof_y(z):
    """지붕 아랫면 높이: 찻길 쪽 16 m 에서 공항 쪽으로 올라가 28 m, 다시 20 m 로 내려가는 곡선."""
    t = (FZ + 2 - z) / (FZ + 2 - AZ + 2)
    return 16.0 + 14.0 * np.sin(np.pi * min(1, t) * 0.92) + 2.0 * t
ZS = np.linspace(FZ + 2.0, AZ - 2.0, 27)
ARCH_X = np.arange(HX0, HX1 + 0.1, 12.0)
for ax in ARCH_X:
    top = [np.array([ax, roof_y(z), z]) for z in ZS]; bot = [p - np.array([0, 1.6, 0]) for p in top]
    for a, b in zip(top[:-1], top[1:]): m.beam(a, b, 0.3, 0.3, C["white"])
    for a, b in zip(bot[:-1], bot[1:]): m.beam(a, b, 0.25, 0.25, C["white"])
    for k in range(len(ZS) - 1): m.beam(top[k], bot[k + 1], 0.12, 0.12, C["steel"]); m.beam(bot[k], top[k + 1], 0.12, 0.12, C["steel"])
    for z, h in ((FZ + 2.0, roof_y(FZ + 2.0) - 1.6), (AZ - 2.0, roof_y(AZ - 2.0) - 1.6)):
        m.cyl((ax, z), 0.6, 0.5, 0.0, h, C["white"], seg=14)
    for zc_ in (-4.0, -44.0):                                                                # 홀 안 큰 기둥(가지 둘)
        h = roof_y(zc_) - 1.6
        m.cyl((ax, zc_), 0.7, 0.6, 0.0, h - 5.0, C["white"], seg=14)
        for dz in (-6.0, 6.0): m.beam((ax, h - 5.0, zc_), (ax, roof_y(zc_ + dz) - 1.6, zc_ + dz), 0.3, 0.3, C["white"])
roof_glass = Mesh()
for k in range(len(ZS) - 1):
    z0, z1 = ZS[k], ZS[k + 1]
    sky = k % 3 == 1                                                                          # 세 칸마다 하나는 유리 채광창
    for ax0, ax1 in zip(ARCH_X[:-1], ARCH_X[1:]):
        a = (ax0, roof_y(z0) + 0.05, z0); b = (ax1, roof_y(z0) + 0.05, z0); c = (ax1, roof_y(z1) + 0.05, z1); d = (ax0, roof_y(z1) + 0.05, z1)
        if sky: roof_glass.quad(a, b, c, d, C["glass"])
        else:
            m.quad(a, b, c, d, hexcol("#eef0f1"))                                             # 아랫면(하얀 천장)
            m.quad((a[0], a[1] + 0.4, a[2]), (b[0], b[1] + 0.4, b[2]), (c[0], c[1] + 0.4, c[2]), (d[0], d[1] + 0.4, d[2]), C["roofo"] if k % 2 else C["roofo2"])
    if not sky:
        for x in np.arange(HX0 + 1.5, HX1, 3.0): m.beam((x, roof_y(z0) - 0.15, z0), (x, roof_y(z1) - 0.15, z1), 0.08, 0.12, C["steel2"])   # 천장 루버
glass_part("roof_glass", roof_glass)
for sx in (HX0, HX1):                                                                       # 홀 양 끝 벽(옆 홀로 이어지는 벽)
    pts = [(z, roof_y(z) + 0.4) for z in ZS]
    for (z0, y0), (z1, y1) in zip(pts[:-1], pts[1:]):
        m.quad((sx, 0.0, z0), (sx, 0.0, z1), (sx, y1, z1), (sx, y0, z0), hexcol("#e8e6e1"))
    for z in np.arange(AZ + 4, FZ - 2, 8.0): m.box((sx - np.sign(sx) * 0.1, 0.0, z), (0.2, 4.0, 0.3), C["steel2"])

# ── 유리벽: 찻길 쪽(문 4곳) · 공항 쪽 (멀리온·가로살은 모형, 유리는 비치게) ─────────────
def curtain(z, xa, xb, h_fn, doors=(), face=1, name="g"):
    gl = Mesh()
    for x in np.arange(xa, xb + 0.01, 3.0):
        if any(abs(x - d) < 2.9 for d in doors): continue
        m.box((x, 0.0, z), (0.16, h_fn(x), 0.3), C["mull"])
    segs = []
    x = xa
    for d in sorted(doors) + [xb + 10]:
        segs.append((x, min(d - 3.0, xb))); x = d + 3.0
    for a, b in segs:
        if b <= a: continue
        m.box(((a + b) / 2, 0.0, z), (b - a, 0.42, 0.34), C["mull"], top=C["steel2"])          # 유리 아래 턱(걸어서 못 지나가요)
        for y in (4.0, 8.0, 12.0):
            m.box(((a + b) / 2, y - 0.07, z), (b - a, 0.14, 0.14), C["mull"])
        gl.quad((a, 0.0, z), (b, 0.0, z), (b, h_fn(b), z), (a, h_fn(a), z), C["glass"])
    for d in doors:                                                                         # 자동문: 위 가로대와 번호
        m.box((d, 3.0, z), (6.2, 0.4, 0.5), C["mull"])
        for v in (-1, 1): m.box((d + v * 3.0, 0.0, z), (0.25, 3.2, 0.5), C["mull"])
        gl.quad((d - 3.0, 3.4, z), (d + 3.0, 3.4, z), (d + 3.0, h_fn(d), z), (d - 3.0, h_fn(d), z), C["glass"])
        m.box((d, 3.55, z + face * 0.3), (2.0, 0.9, 0.1), C["blue"])
    glass_part(name, gl)
    return gl
DOORS = (-66.0, -22.0, 22.0, 66.0)
curtain(FZ, HX0, HX1, lambda x: roof_y(FZ + 2) - 1.6, doors=DOORS, name="glass_front")
for k, d in enumerate(DOORS): sign_text(str(k + 6), 0.09, C["white"], d, 3.62, FZ + 0.36)
curtain(AZ, HX0, HX1, lambda x: roof_y(AZ - 2) - 1.6, name="glass_air")
# ── 양쪽 날개 앞면: 유리 너머로 체크인 홀이 이어져 보이고, 번호가 붙은 문·짐 카트·의자·화분·안내판이 놓여요 ─────────
pass      # WSIGN(글자판 목록)은 위에서 만들어요
def tg(c, t=116): return glbkit.tagged(c, t)
def wing_front(sgn, xa_, xb_):
    gl = Mesh(); D_ = 11.0; zb = FZ - D_; mid = (xa_ + xb_) / 2; LEN = xb_ - xa_; wr = Rand(77 + sgn); FL, WL, CE = hexcol("#c9c6be"), tg(hexcol("#ece9e2")), tg(hexcol("#f1f2f1"))
    gates = [(sgn * (110.0 + 88.0 * k), (5 - k) if sgn < 0 else 10 + k) for k in range(5)]
    m.box((mid, 0.0, zb - .3), (LEN, 13.2, .6), WL); m.box((mid, 13.0, FZ - D_ / 2), (LEN, .3, D_), CE)
    ground_rect(m, xa_, xb_, zb, FZ, 0.0, FL, hexcol("#c2bfb6"), step=6.0)
    m.box((mid, 0.0, FZ), (LEN, 0.42, 0.34), C["mull"], top=C["steel2"])                              # 유리 아래 턱(걸어서 못 지나가요)
    for x in np.arange(xa_ + 3.0, xb_, 3.0): m.box((x, 0.0, FZ), (0.14, 14.4, 0.26), C["mull"])
    for y in (4.0, 8.0, 12.0): m.box((mid, y - .06, FZ), (LEN, 0.12, 0.14), C["mull"])
    gl.quad((xa_, 0.0, FZ), (xb_, 0.0, FZ), (xb_, 14.4, FZ), (xa_, 14.4, FZ), C["glass"])
    m.box((mid, 12.6, FZ - .1), (LEN, 1.8, .3), tg(hexcol("#dfe5e8")))
    LGT = tg(hexcol("#fff6dc"))
    for x in np.arange(xa_ + 6, xb_ - 3, 12.0):                                                       # 안쪽: 흰 기둥, 천장 등, 벽의 나무 띠와 조명 액자
        m.cyl((x, zb + 2.2), .42, .42, 0.0, 13.0, C["white"], seg=12); [m.box((x + 6, 12.9, zb + 2.6 + 2.6 * j), (7.0, .12, .5), LGT) for j in range(3)]
    m.box((mid, 0.0, zb + .05), (LEN, 2.6, .16), tg(hexcol("#a98660"))); m.box((mid, 2.6, zb + .05), (LEN, .12, .2), C["steel2"])
    for k, x in enumerate(np.arange(xa_ + 18, xb_ - 12, 30.0)):                                       # 벽 광고 자리: 인천 풍경을 그린 밝은 그림판
        picture(x, 3.4, zb + .16, 9.6, 5.2, k + (3 if sgn > 0 else 0))
    for k, x in enumerate(np.arange(xa_ + 33, xb_ - 20, 30.0)):                                       # 체크인 책상 줄과 줄 서는 사람
        col = (C["sky"], hexcol("#3f8f7a"), hexcol("#c9503f"), hexcol("#5a6fb0"))[k % 4]
        m.box((x, 0.0, zb + 3.0), (13.0, 1.05, .9), C["counter"], top=hexcol("#f2f3f4")); m.box((x, .12, zb + 3.47), (12.8, .75, .04), C["counter2"]); m.box((x, 3.0, zb + 2.6), (13.2, .8, .2), tg(col)); [m.box((x + q * 6.4, 0.0, zb + 2.6), (.16, 3.0, .16), C["mull"]) for q in (-1, 1)]
        for j in range(5): m.box((x - 5.2 + j * 2.6, 1.05, zb + 2.9), (.5, .4, .06), hexcol("#202428")); m.box((x - 5.2 + j * 2.6, 3.2, zb + 2.72), (1.5, .4, .06), tg(hexcol("#eef4f8")))
        for j in range(wr.i(3) + 2): light_person(m, x - 5 + wr.u(0, 10), zb + 4.6 + wr.u(0, 2.6), np.pi / 2 + wr.u(-.4, .4), wr)
        light_person(m, x - 3.9 + 2.6 * wr.i(4), zb + 2.1, -np.pi / 2, wr, shirts=hexcol("#2b3f63"))
    for gx, no in gates:                                                                              # 번호 문: 앞으로 나온 유리 문간
        for u in (-3.1, 3.1): m.box((gx + u, 0.0, FZ + 1.2), (.22, 3.3, 2.5), C["mull"])
        m.box((gx, 3.3, FZ + 1.25), (6.9, .32, 2.9), C["steel2"], top=C["white"]); m.box((gx, 3.62, FZ + 2.62), (6.4, 1.05, .14), tg(C["blue"]))
        for u in (-2.25, -.75, .75, 2.25): m.box((gx + u, 0.0, FZ + 2.4), (.07, 3.2, .07), C["mull"]); m.box((gx + u, .95, FZ + 2.44), (1.36, .10, .05), tg(hexcol("#4fa0d0")))
        for y in (.0, 3.1): m.box((gx, y, FZ + 2.4), (6.1, .44 if y < 1 else .14, .10), C["mull"])
        gl.quad((gx - 3.0, .4, FZ + 2.4), (gx + 3.0, .4, FZ + 2.4), (gx + 3.0, 3.1, FZ + 2.4), (gx - 3.0, 3.1, FZ + 2.4), C["glass"])
        sign_text(str(no), 0.11, C["white"], gx - 2.6, 3.80, FZ + 2.70); WSIGN.append(dict(t="출발 Departures", s=f"{no}번 문", at=[round(gx + .6, 2), 4.14, round(FZ + 2.76, 2)], yaw=0, w=3.6, h=.82, bg="#1f5fa8", fg="#ffffff", edge="#1f5fa8"))
        px = gx + (-5.4 if sgn < 0 else 5.4); WSIGN.append(dict(t="6~9번 문으로 들어가요", s="← 가운데 출발 홀" if sgn > 0 else "가운데 출발 홀 →", at=[round(px, 2), 1.55, round(FZ + 3.06, 2)], yaw=0, w=2.1, h=.95, bg="#fdf6e0", fg="#2b3b52", edge="#d9a23a"))
        m.box((px, 0.0, FZ + 3.0), (.10, 1.1, .08), C["mull"]); m.box((px, 1.05, FZ + 3.0), (2.2, 1.02, .07), tg(hexcol("#d9a23a"))); m.box((px, 0.0, FZ + 3.0), (.9, .06, .5), C["mull"])
        CARTS_.append((gx + (4.4 if sgn < 0 else -4.4), FZ + 1.4, 9))
    for k, x in enumerate(np.arange(xa_ + 26, xb_ - 12, 22.0)):                                       # 보도: 화분·의자·쓰레기통·기다리는 사람
        if min(abs(x - g_) for g_, _ in gates) < 9.0: continue
        m.box((x, 0.0, FZ + 1.5), (3.4, .62, 1.1), hexcol("#a7a39a"), top=hexcol("#5b4a3a"))
        for j in range(4): bush_mark(m, x - 1.2 + j * .8, .52, FZ + 1.5, .46, "shrub", 1.2)
        if k % 2: bench(m, x + 3.6, FZ + 1.3, 0.0, y=0.0); m.cyl((x - 3.0, FZ + 1.3), .30, .30, 0.0, .95, hexcol("#7f8a90"), seg=12, top=hexcol("#50585d")); seated = wr.chance(.6); seated and light_person(m, x + 3.2 + wr.u(0, .8), FZ + 1.42, -np.pi / 2, wr, y=.42, sit=True)
    for x in np.arange(xa_ + 14, xb_ - 6, 9.5):
        if wr.chance(.52): light_person(m, x + wr.u(-3, 3), FZ + wr.u(4.0, 13.0), wr.pick([0.0, np.pi]) + wr.u(-.5, .5), wr)
    for k, x in enumerate(np.arange(xa_ + 40, xb_ - 20, 60.0)):                                       # 길가: 내려 주는 곳 표지와 세워 둔 차
        m.cyl((x, 45.0), .08, .08, 0.0, 3.6, C["mull"], seg=8); m.box((x, 2.6, 45.0), (2.6, .9, .12), tg(C["blue"])); [WSIGN.append(dict(t=("택시", "공항버스", "승용차")[k % 3] + " 내리는 곳", s="Drop-off", at=[round(x, 2), 3.05, round(45.0 + q * .075, 2)], yaw=0 if q > 0 else 3.1416, w=2.5, h=.82, bg="#1f5fa8", fg="#ffffff", edge="#1f5fa8")) for q in (-1, 1)]
        v = Mesh(); car_mesh(v, ("taxi", "bus", "sedan")[k % 3], None if k % 3 != 2 else hexcol(wr.pick(["#e9e9e9", "#2b2f33", "#9aa3ab"]))); place(m, v, x + 7.0, 0.0, 47.7, np.pi)
    for x in np.arange(xa_ + 4, xb_ - 2, 8.0): m.box((x, CY - .02, 44.0), (.22, .30, 27.6), C["white"]); m.box((x + 4, CY + .0, 38.0), (4.2, .10, .5), LGT); m.box((x + 4, CY + .0, 50.0), (4.2, .10, .5), LGT)       # 지붕 밑 살과 등
    glass_part(f"wing_glass{'l' if sgn < 0 else 'r'}", gl)
def picture(x, y, z, w, h, kind, face=1):
    """밝은 그림판: 인천의 풍경을 단순한 모양으로(다리·섬과 등대·산성·한옥·갈매기 바다·도시의 밤)"""
    f = face; P = lambda u, v, o=.0: V(x + f * u * w, y + v * h, z + f * (.10 + o * 5.0));      # 겹마다 5 cm 넘게 띄워요(저장할 때 자리가 2 cm 단위로 다듬어져 얇은 겹은 번쩍여요)
    q4 = lambda a, b, c, d, col, o: m.quad(P(*a, o), P(*b, o), P(*c, o), P(*d, o), tg(col)); poly = lambda pts, col, o: [m.tri(P(*pts[0], o), P(*pts[i], o), P(*pts[i + 1], o), tg(col)) for i in range(1, len(pts) - 1)]
    m.box((x, y - .12, z), (w + .3, h + .24, .16), C["mull"]); k = kind % 6
    top, bot = (("#8fc7e8", "#e8f3f8"), ("#f6b98a", "#fbe7cf"), ("#9ed0ea", "#eef7f4"), ("#c5dcec", "#f6f3e6"), ("#7dbfe6", "#d8eef6"), ("#22335c", "#7a6a9a"))[k]; H_ = hexcol
    for j in range(6): a, b = j / 6, (j + 1) / 6; q4((-.5, a), (.5, a), (.5, b), (-.5, b), mix(H_(bot), H_(top), (j + .5) / 6), .0)
    disc = lambda u, v, r, col, o: poly([(u + r * np.cos(t) * h / w, v + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 17)[:-1]], col, o)
    hill = lambda pts, col, o: poly([(-.5, 0)] + pts + [(.5, 0)], col, o) if False else [q4((a[0], 0), (b[0], 0), b, a, col, o) for a, b in zip(pts[:-1], pts[1:])]
    S_ = lambda b0, amp, fr, ph: [(-.5 + i / 16, b0 + amp * np.sin(i / 16 * fr + ph)) for i in range(17)]
    if k == 0:                                                                                        # 인천대교: 두 주탑과 케이블
        hill(S_(.26, .0, 1, 0), H_("#3f7fa3"), .01); hill(S_(.18, .012, 22, 0), H_("#356f94"), .015); q4((-.5, .335), (.5, .335), (.5, .36), (-.5, .36), H_("#f4f5f2"), .02)
        for u in (-.17, .17):
            poly([(u - .022, .18), (u + .022, .18), (u + .006, .86), (u - .006, .86)], H_("#f7f7f4"), .025)
            for j in range(1, 8):
                for s_ in (-1, 1): e = u + s_ * j * .042; q4((e - .0016, .36), (e + .0016, .36), (u + .0016, .84 - j * .035), (u - .0016, .84 - j * .035), H_("#e6ecee"), .022)
        disc(.36, .78, .07, H_("#fff3c4"), .012)
    elif k == 1:                                                                                      # 노을 진 섬과 흰 등대
        disc(-.22, .46, .13, H_("#ffdf8c"), .006); hill(S_(.34, .035, 5, 1), H_("#b06a5a"), .008); hill(S_(.24, .0, 1, 0), H_("#5a7fa0"), .012); hill([(.02, .16), (.10, .26), (.22, .36), (.34, .40), (.44, .34), (.5, .30)], H_("#3f5a4a"), .016)
        poly([(.285, .38), (.325, .38), (.317, .66), (.293, .66)], H_("#fbfbf8"), .02); q4((.286, .66), (.324, .66), (.324, .68), (.286, .68), H_("#d8483a"), .022); q4((.295, .68), (.315, .68), (.315, .735), (.295, .735), H_("#ffe9a0"), .022); poly([(.288, .735), (.322, .735), (.305, .78)], H_("#d8483a"), .022)
    elif k == 2:                                                                                      # 산성과 봄꽃
        hill(S_(.52, .10, 6, .6), H_("#8fb7a0"), .006); hill(S_(.38, .09, 5, 2.0), H_("#5f9468"), .010); hill(S_(.20, .05, 4, 3.4), H_("#4d8052"), .014)
        for i in range(26): u = -.5 + i / 26; v = .38 + .09 * np.sin((u + .5) * 5 + 2.0); q4((u, v - .02), (u + .034, v - .02), (u + .034, v + .035 + .012 * (i % 2)), (u, v + .035 + .012 * (i % 2)), H_("#cfc7b4") if i % 2 else H_("#bfb6a2"), .017)
        for i in range(30): disc(-.48 + (i * .613) % .96, .04 + (i * .377) % .13, .022, H_("#f3a6c0") if i % 3 else H_("#f7d3df"), .02)
    elif k == 3:                                                                                      # 한옥 지붕과 달
        disc(.30, .74, .10, H_("#fffbe6"), .006); hill(S_(.36, .06, 5, .4), H_("#9fb8b0"), .008); q4((-.34, .10), (.18, .10), (.18, .36), (-.34, .36), H_("#efe6d2"), .014)
        for i in range(8): u = -.34 + i * .52 / 7; q4((u - .006, .10), (u + .006, .10), (u + .006, .36), (u - .006, .36), H_("#7a4a34"), .018)
        poly([(-.42, .37), (.26, .37), (.17, .54), (-.33, .54)], H_("#46505a"), .02); poly([(-.45, .41), (-.42, .37), (-.33, .54)], H_("#3a434c"), .021); poly([(.29, .41), (.26, .37), (.17, .54)], H_("#3a434c"), .021); q4((-.34, .54), (.18, .54), (.18, .565), (-.34, .565), H_("#2f363d"), .022); hill(S_(.10, .012, 9, 0), H_("#b9a98a"), .024)
    elif k == 4:                                                                                      # 갈매기와 연안 바다
        hill(S_(.40, .0, 1, 0), H_("#4f9ac0"), .006); hill(S_(.28, .018, 14, 0), H_("#3f88b0"), .009); hill(S_(.14, .022, 11, 1), H_("#2f769f"), .012); poly([(-.10, .36), (.16, .36), (.12, .29), (-.07, .29)], H_("#f4f4f0"), .016); q4((-.03, .36), (.07, .36), (.07, .42), (-.03, .42), H_("#d8483a"), .016)
        for u, v, r in ((-.34, .72, .06), (-.20, .62, .045), (.24, .78, .05), (.36, .64, .06), (.05, .70, .035)): poly([(u, v), (u - r, v + r * .8), (u - r * .55, v + r * .35)], H_("#ffffff"), .018); poly([(u, v), (u + r * .55, v + r * .35), (u + r, v + r * .8)], H_("#ffffff"), .018)
    else:                                                                                             # 송도의 밤
        disc(-.34, .80, .07, H_("#fff6d8"), .006); hs = (.42, .60, .36, .72, .50, .82, .46, .64, .38, .56, .70, .44)
        for i, a in enumerate(hs):
            u0 = -.48 + i * .08; q4((u0, .16), (u0 + .066, .16), (u0 + .066, a), (u0, a), H_(("#2c3f63", "#34507a", "#263654")[i % 3]), .010)
            for r in range(int((a - .2) / .055)):
                for c_ in range(3):
                    if (i * 7 + r * 5 + c_ * 3) % 4: q4((u0 + .008 + c_ * .019, .2 + r * .055), (u0 + .020 + c_ * .019, .2 + r * .055), (u0 + .020 + c_ * .019, .232 + r * .055), (u0 + .008 + c_ * .019, .232 + r * .055), H_("#ffe08a"), .013)
        hill(S_(.16, .0, 1, 0), H_("#2f5a80"), .015)
CARTS_ = []
# 홀 토막 밖으로 이어지는 터미널 겉모습(멀리 보이는 유리벽과 청록 지붕)
for sgn in (-1, 1):
    xa_, xb_ = (HX1, RB - 40) if sgn > 0 else (RA + 40, HX0)
    wing_front(sgn, xa_, xb_)
    m.quad((xa_, 14.4, FZ + 1.5), (xb_, 14.4, FZ + 1.5), (xb_, 26.0, FZ - 40.0), (xa_, 26.0, FZ - 40.0), C["roofo"])
    m.quad((xa_, 26.0, FZ - 40.0), (xb_, 26.0, FZ - 40.0), (xb_, 20.0, AZ), (xa_, 20.0, AZ), C["roofo2"])
    m.box(((xa_ + xb_) / 2, AY, AZ + 1.0), (xb_ - xa_, 20.0 - AY, 1.0), hexcol("#7fa7bd"))
    for x in np.arange(xa_ + 1.5, xb_, 3.0): m.box((x, AY, AZ + 0.45), (0.18, 20.0 - AY, 0.15), C["mull"])   # 공항 쪽 유리벽 멀리온
    for y in (0.0, 4.5, 9.0, 14.0): m.box(((xa_ + xb_) / 2, y, AZ + 0.43), (xb_ - xa_, 0.25, 0.15), C["mull"])
    xe_ = xb_ if sgn > 0 else xa_; prof = [(FZ - 0.4, 14.7), (FZ - 40.0, 26.0), (AZ + 0.6, 20.1)]                                                   # 끝 벽: 지붕 밑이 뚫려 보이지 않게 막아요
    for (z0, y0), (z1, y1) in zip(prof[:-1], prof[1:]):
        m.quad((xe_, AY, z0), (xe_, AY, z1), (xe_, y1, z1), (xe_, y0, z0), hexcol("#7fa7bd")); m.beam((xe_ + sgn * 0.1, y0 + 0.2, z0), (xe_ + sgn * 0.1, y1 + 0.2, z1), 0.9, 0.7, C["white"])
    yr_ = lambda z: 14.7 + (26.0 - 14.7) * (FZ - 0.4 - z) / 39.6 if z > FZ - 40.0 else 26.0 - 5.9 * (FZ - 40.0 - z) / (FZ - 40.6 - AZ)
    for z in np.arange(AZ + 2.0, FZ - 1.0, 3.0): m.box((xe_ + sgn * 0.1, AY, z), (0.2, yr_(z) - AY - 0.2, 0.18), C["mull"])
    for y in (0.0, 4.0, 8.0, 12.0): m.box((xe_ + sgn * 0.1, y, (AZ + FZ) / 2), (0.2, 0.18 if y else 0.6, FZ - AZ - 1.0), C["mull"])
    ground_rect(m, *sorted((xe_, sgn * 700.0)), AZ - 1.0, 64.0, AY, C["grass"], hexcol("#86a062"), step=12.0)                                        # 터미널 끝 너머 풀밭
    m.box(((xe_ + sgn * 640.0) / 2, 0.0, FZ + 0.15), (abs(sgn * 640.0 - xe_), 1.05, 0.16), hexcol("#aeb7bd"), top=C["steel2"])                        # 높은 보도 가장자리 난간
    m.box((sgn * 639.6, 0.0, (FZ + 46.0) / 2), (0.16, 1.05, 16.0), hexcol("#aeb7bd"), top=C["steel2"])
    for x0 in range(640, 700, 10):                                                                                                                 # 찻길은 끝에서 땅으로 천천히 내려가요
        h0, h1 = (AY * (x0 - 640) / 60 - (0.0 if x0 > 640 else 0.0)), AY * (x0 - 630) / 60 + (0.03 if x0 == 690 else 0.0)
        for za_, zb_, c_ in ((FZ, 46.0, C["walk"]), (46.0, 61.0, C["asphalt"]), (61.0, 63.4, C["walk"])):
            q_ = [(sgn * x0, h0, za_), (sgn * (x0 + 10), h1, za_), (sgn * (x0 + 10), h1, zb_), (sgn * x0, h0, zb_)]; m.quad(*(q_[::-1] if sgn > 0 else q_), c_)
        for z in (FZ, 63.4): m.quad((sgn * x0, AY, z), (sgn * (x0 + 10), AY, z), (sgn * (x0 + 10), h1, z), (sgn * x0, h0, z), C["curb"]); m.beam((sgn * x0, h0 + 0.55, z), (sgn * (x0 + 10), h1 + 0.55, z), 0.3, 1.0, C["curb"])
    for x in np.arange(xa_ + 20, xb_ - 20, 60.0):                                           # 캐노피 기둥(멀리)
        m.cyl((x, 44.0), 0.55, 0.45, 0.0, CY, C["white"], seg=10)
    m.box(((xa_ + xb_) / 2, CY, 44.0), (xb_ - xa_, 0.4, 28.0), hexcol("#dfe8ec"))

# ── 체크인 카운터 섬 (A~F) ──────────────────────────────────────────────────
ISL = [(-75.0, "A"), (-45.0, "B"), (-15.0, "C"), (15.0, "D"), (45.0, "E"), (75.0, "F")]
IZ0, IZ1 = -22.0, 16.0
for ix, L in ISL:
    m.box((ix, 0.0, (IZ0 + IZ1) / 2), (3.2, 2.6, IZ1 - IZ0), hexcol("#e9ebec"), top=hexcol("#d5d8da"))       # 가운데 벽(짐 벨트 뒤)
    for v in (-1, 1):
        m.box((ix + v * 2.0, 0.0, (IZ0 + IZ1) / 2), (0.9, 0.45, IZ1 - IZ0 - 1), C["belt"], top=hexcol("#2b2f33"))   # 짐 벨트
        for z in np.arange(IZ0 + 1.2, IZ1 - 0.5, 2.2):
            m.box((ix + v * 3.0, 0.0, z), (1.1, 1.05, 1.9), C["counter"], top=hexcol("#f2f3f4"))               # 카운터 책상
            m.box((ix + v * 3.56, 0.1, z), (0.04, 0.8, 1.8), C["counter2"])
            m.box((ix + v * 2.8, 1.05, z), (0.06, 0.4, 0.5), hexcol("#202428"))                               # 화면
            m.box((ix + v * 1.7, 2.65, z), (0.12, 0.55, 1.6), C["sky"])                                       # 위 파란 안내 화면
        for z in np.arange(IZ0 + 2.0, IZ1 - 1.0, 4.4):                                                       # 줄 서는 띠(기둥+띠)
            for k in range(3):
                px = ix + v * (5.6 + k * 1.6)
                m.cyl((px, z), 0.05, 0.05, 0.0, 0.95, C["mull"], seg=6); m.cyl((px, z), 0.16, 0.16, 0.0, 0.03, C["mull"], seg=8)
                m.box((px, 0.86, z + 1.1), (0.04, 0.06, 2.2), C["blue"])
    # 글자 기둥 (짙은 회색 탑, 노란 글자 네 면)
    PH = 9.0
    m.box((ix, 0.0, IZ1 + 1.6), (2.4, PH, 2.4), C["pylon"], top=shade(C["pylon"], 0.2))
    for yaw in (0.0, np.pi / 2, np.pi, -np.pi / 2):
        u = rot2(0.0, 1.22, yaw)
        sign_text(L, 0.26, C["letter"], ix + u[0], PH - 2.6, IZ1 + 1.6 + u[1], yaw, depth=0.05)
    m.box((ix, PH - 4.2, IZ1 + 1.6), (2.5, 0.12, 2.5), C["letter"])
# 출발 안내판 두 개 (검은 판, 노랑·하양 줄) – 출국 심사 벽 앞
FIDS = [("09:10", "도쿄", "12", "탑승 중"), ("09:25", "타이베이", "8", "탑승 중"), ("09:40", "오사카", "24", "탑승구 변경"), ("10:05", "방콕", "31", "수속 중"), ("10:20", "싱가포르", "17", "수속 중"), ("10:45", "파리", "42", "수속 중"), ("11:00", "뉴욕", "37", "정시"), ("11:15", "시드니", "28", "정시"), ("11:30", "하노이", "15", "정시")]
def fids(x, z, yaw):
    b = Mesh()
    b.box((0, 0, 0), (0.3, 6.0, 0.3), C["mull"]); b.box((3.6, 0, 0), (0.3, 6.0, 0.3), C["mull"]); b.box((-3.6, 0, 0), (0.3, 6.0, 0.3), C["mull"])
    b.box((0, 2.2, 0.05), (8.0, 3.6, 0.3), C["board"])
    b.box((0, 5.5, 0.05), (8.0, 0.5, 0.32), C["blue"])
    for r in range(9): b.box((0, 4.93 - r * .3 - .13, 0.205), (7.6, .012, .01), hexcol("#2b3646"))        # 줄 사이 가는 선
    for r, (tm, to, gate, st) in enumerate(FIDS):                                                 # 시각 · 도시 · 탑승구 · 안내 (예시 표시. 진짜 운항 정보가 아니에요)
        for u0, t_, c_ in ((-3.15, tm, C["yellow"]), (-1.35, to, C["white"]), (0.75, gate, C["yellow"]), (2.55, st, hexcol("#7cd992") if "탑승" in st else C["white"])):
            u = rot2(u0, .20, yaw); letters(WSIGN, t_, x + u[0], 4.93 - r * .3, z + u[1], yaw, .19, c_, .02)
    place(m, b, x, 0.0, z, yaw); u = rot2(0.0, .21, yaw); sign_text("DEPARTURES", 0.05, C["white"], x + u[0], 5.58, z + u[1], yaw, .02)
fids(-30.0, -27.0, 0.0); fids(30.0, -27.0, 0.0)
# 출국 심사 벽 (가운데 넓은 입구, 위 안내 띠) — 가운데로만 지나가요
for xa_, xb_ in ((HX0, -9.0), (9.0, HX1)):
    m.box(((xa_ + xb_) / 2, 0.0, SZ_), (xb_ - xa_, 6.0, 0.5), hexcol("#e3e8ec"), top=hexcol("#cfd6dc"))
    for x in np.arange(xa_ + 3, xb_, 6.0): m.box((x, 0.0, SZ_ + 0.3), (0.12, 6.0, 0.1), C["steel2"])
    for k, x in enumerate(np.arange(xa_ + 13.0, xb_ - 6, 21.0)):                              # 빈 벽 대신: 인천 풍경 그림판과 나무 띠, 위 조명
        if min(abs(x - f_) for f_ in (-30.0, 30.0)) < 1: continue
        picture(x, 1.35, SZ_ + .32, 8.4, 3.9, k + (0 if xa_ < 0 else 3)); m.box((x, 5.55, SZ_ + .6), (8.0, .10, .34), tg(hexcol("#fff6dc")))
        picture(x + 10.0, 1.35, SZ_ - .32, 6.0, 3.0, k + 2, -1) if False else None
    m.box(((xa_ + xb_) / 2, 0.0, SZ_ + .28), (xb_ - xa_, 1.0, .10), tg(hexcol("#a98660")))
for v in (-1, 1):                                                                           # 보안 검색 문(두 줄)
    for k in range(2):
        gx = v * (2.2 + k * 3.2)
        m.box((gx - 0.7, 0.0, SZ_ - 3.0), (0.2, 2.3, 0.9), C["counter2"]); m.box((gx + 0.7, 0.0, SZ_ - 3.0), (0.2, 2.3, 0.9), C["counter2"])
        m.box((gx, 2.3, SZ_ - 3.0), (1.6, 0.3, 0.9), C["counter2"])
        m.box((gx + 1.5, 0.0, SZ_ - 5.0), (0.7, 0.8, 3.2), C["belt"], top=hexcol("#2b2f33"))

# ── 면세구역: 가게, 전통 정자, 앉을 곳 ─────────────────────────────────────────
SHOP_WORDS = ["BEAUTY", "KOREA", "GIFTS", "SNACKS", "BOOKS", "FASHION", "WATCH", "KIMCHI", "GINSENG", "TOYS"]
def shop(x, z, w, d, col, face, word="SHOP", kind=0):
    """면세점 가게: 앞이 트인 가게 안에 벽 선반·가운데 진열대·계산대, 위 간판 띠 (앞 = +z, face<0 이면 돌려 놓아요)."""
    s = Mesh(); WL, FL = hexcol("#f1efe9"), tint(col, 0.82)
    s.box((0, 0.0, -d / 2), (w, 0.012, d - 0.2), FL)                                            # 가게 바닥(색이 살짝)
    s.box((0, 0.0, -d + 0.1), (w, 4.4, 0.2), WL)                                               # 뒷벽
    for sx in (-1, 1): s.box((sx * (w / 2 - 0.1), 0.0, -d / 2), (0.2, 4.4, d), WL)              # 옆벽
    s.box((0, 4.4, -d / 2), (w, 0.15, d), hexcol("#e9e7e1"))                                    # 천장
    s.box((0, 3.4, 0.0), (w, 1.0, 0.35), col, top=shade(col, 0.15))                            # 간판 띠
    f_ = 0.0 if face > 0 else np.pi; u = rot2(0.0, .175, f_); sign_text(word, 0.085, C["white"], x + u[0], 3.6, z + u[1], f_, .03)
    for sx in (-1, 1): s.box((sx * (w / 2 - 0.25), 0.0, 0.0), (0.5, 3.4, 0.4), hexcol("#dcd9d2"))   # 기둥
    for k in range(int(w / 2.2)):                                                              # 천장 조명
        s.box((-w / 2 + 1.4 + k * 2.2, 4.32, -d / 2), (1.2, 0.06, 0.4), hexcol("#fffbe8"))
    PROD = [hexcol(c) for c in ("#f2c1c8", "#e9b425", "#2f62a8", "#c8322a", "#7cc7e8", "#81b29a", "#f4f5f3", "#6d597a", "#e07a5f", "#3a3f45")]
    for (wx, wd, wyaw) in ((0.0, -d + 0.45, 0.0),):                                            # 뒷벽 선반 4단 + 물건
        for lvl in range(4):
            y = 0.35 + lvl * 0.62
            s.box((wx, y, wd), (w - 0.8, 0.05, 0.5), hexcol("#c9c5bc"))
            u = -w / 2 + 0.6
            while u < w / 2 - 0.6:
                pw = 0.18 + 0.2 * ((int(u * 7 + lvl * 3) % 5) / 4); ph = 0.18 + 0.25 * ((int(u * 5 + lvl) % 4) / 3)
                s.box((u + pw / 2, y + 0.05, wd + 0.05), (pw * 0.9, ph, 0.3), PROD[(int(u * 3) + lvl + kind) % len(PROD)]); u += pw + 0.05
    for sx in (-1, 1):                                                                         # 옆벽 선반
        for lvl in range(3):
            y = 0.4 + lvl * 0.7
            s.box((sx * (w / 2 - 0.45), y, -d / 2 - 0.2), (0.5, 0.05, d - 2.4), hexcol("#c9c5bc"))
            for j in range(int((d - 2.6) / 0.42)):
                s.box((sx * (w / 2 - 0.45), y + 0.05, -d / 2 - 0.2 - (d - 2.6) / 2 + 0.21 + j * 0.42), (0.3, 0.22 + 0.1 * ((j + lvl) % 3), 0.3), PROD[(j * 2 + lvl + kind + sx) % len(PROD)])
    for k in range(2):                                                                         # 가운데 진열대(층층이)
        cx = (-0.5 + k) * w * 0.38
        s.box((cx, 0.0, -d * 0.45), (w * 0.22, 0.85, 1.3), WL, top=hexcol("#e3e0d8"))
        s.box((cx, 0.85, -d * 0.45), (w * 0.14, 0.35, 0.8), WL)
        for j in range(5):
            s.box((cx - w * 0.09 + j * w * 0.045, 0.86, -d * 0.45 + 0.45), (w * 0.03, 0.2, 0.2), PROD[(j + k * 3 + kind) % len(PROD)])
            s.box((cx - w * 0.06 + j * w * 0.03, 1.21, -d * 0.45), (w * 0.022, 0.18, 0.18), PROD[(j * 3 + k + kind) % len(PROD)])
    s.box((w / 2 - 2.2, 0.0, -d + 2.0), (2.4, 1.0, 0.7), shade(col, 0.1), top=hexcol("#f2f3f4"))   # 계산대
    s.box((w / 2 - 2.6, 1.0, -d + 2.0), (0.4, 0.3, 0.3), hexcol("#202428"))
    place(m, s, x, 0.0, z, 0.0 if face > 0 else np.pi)
    sx_ = x + (w / 2 - 2.2) * (1 if face > 0 else -1); sz_ = z + (-d + 1.2) * (1 if face > 0 else -1)
    standing_person(m, sx_, 0.0, sz_, -np.pi / 2 if face > 0 else np.pi / 2, col, hexcol("#2b2f33"), skin=SKIN[kind % 3], hair=HAIR[kind % 4], sleeve="long",
                    style=HAIR_STYLES[kind % len(HAIR_STYLES)])                                 # 점원
SHOPC = [C["shop1"], C["shop2"], C["shop3"], C["shop4"], hexcol("#e07a2a"), hexcol("#1f8fb0")]
for k, x in enumerate(np.arange(-88.0, 90.0, 16.0)):
    if abs(x) < 10: continue
    shop(x, SZ_ - 9.0, 13.0, 8.0, SHOPC[k % len(SHOPC)], -1, SHOP_WORDS[k % len(SHOP_WORDS)], k)                                   # 심사 벽 뒤쪽 줄(공항 쪽을 봐요)
# 한국 전통 정자 (면세구역 전통문화 공간 느낌)
PX_, PZ_ = -56.0, -50.0
m.box((PX_, 0.0, PZ_), (7.4, 0.5, 5.4), hexcol("#b9a88a"), top=hexcol("#cdbd9e"))
for u in (-3.0, 0.0, 3.0):
    for v in (-2.0, 2.0): m.cyl((PX_ + u, PZ_ + v), 0.16, 0.15, 0.5, 3.2, hexcol("#8e3a2a"), seg=10)
hanok_roof(m, PX_, 3.2, PZ_, 6.8, 4.6, yaw=0.0, rise=1.4, oh=0.9)
for (x, z) in ((PX_ - 2, PZ_ + 0.4), (PX_ + 1.5, PZ_ - 0.6)):
    seated_person(m, x, 0.5, z, 0.3, hexcol("#f2cc8f"), hexcol("#2f3b4c"), skin=SKIN[0], hair=HAIR[1], legs="out", sleeve="long")
# 창가 의자 줄과 화분
for x in np.arange(-90.0, 92.0, 7.0):
    if -64 < x < -48: continue
    for k in range(4):
        m.box((x - 1.8 + k * 1.2, 0.42, AZ + 4.0), (1.0, 0.08, 0.6), hexcol("#4d5862")); m.box((x - 1.8 + k * 1.2, 0.5, AZ + 3.72), (1.0, 0.55, 0.06), hexcol("#4d5862"))
    m.box((x, 0.0, AZ + 4.0), (4.8, 0.42, 0.12), C["mull"])
for x in np.arange(-86.0, 90.0, 21.0):
    m.cyl((x, AZ + 7.0), 0.8, 0.7, 0.0, 0.8, hexcol("#8f9499"), seg=12, top=hexcol("#5b4a3a"))
    tree_mark(m, x, 0.78, AZ + 7.0, 3.6 + .5 * (int(x) % 3), "bonsai" if int(x) % 2 else "oldpine", post=False)                       # 실내 화분: 한겨울에도 푸른 나무
TAPSEUNG = []
# 탑승구 번호 기둥
for k, gx in enumerate((-70.0, 0.0, 70.0)):
    m.box((gx + 6.0, 0.0, AZ + 2.0), (1.0, 3.6, 0.5), C["pylon"])
    m.box((gx + 6.0, 3.6, AZ + 2.0), (4.4, 1.2, 0.5), C["letter"])
    st_ = gx + 6.0 - 1.675
    TAPSEUNG.append((st_ + 0.84, 3.88, AZ + 2.27))                                             # '탑승구' 글자는 아래에서(글자 모양을 넣은 뒤) 붙여요
    sign_text(str(k * 2 + 15), 0.12, hexcol("#202020"), st_ + 2.69, 3.82, AZ + 2.27)

# ── 비행기 ────────────────────────────────────────────────────────────────
def airliner(mm, tail, stripe, L=63.0):
    """넓은 동체 여객기 (앞 = +x, 바닥 = 땅). 흰 몸, 밝은 회색 배, 색 꼬리, 엔진 둘, 창 줄, 바퀴."""
    W, G, K = C["white"], hexcol("#c9ced3"), hexcol("#23272c")
    R0, CYb = 2.85, 4.5
    xs = [31.5, 31.0, 30.0, 28.5, 26.5, 24.0, 20.0, 0.0, -18.0, -22.0, -25.5, -28.5, -30.8, -31.8]
    rs = [0.15, 0.9, 1.6, 2.2, 2.6, 2.8, R0, R0, R0, 2.65, 2.2, 1.5, 0.75, 0.25]
    ys = [CYb - 0.6, CYb - 0.45, CYb - 0.3, CYb - 0.15, CYb - 0.05, CYb, CYb, CYb, CYb, CYb + 0.2, CYb + 0.55, CYb + 1.0, CYb + 1.4, CYb + 1.6]
    n = 28; rings = []
    for x, r, y in zip(xs, rs, ys):
        ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
        rings.append(np.array([[x, y + r * np.sin(q) * 1.02, r * np.cos(q)] for q in ph]))
    loft(mm, rings, lambda s, j: G if np.sin(2 * np.pi * j / n + np.pi / n) < -0.45 else W)
    flat(mm, list(rings[0]), W); flat(mm, list(rings[-1]), W)
    for x in np.arange(-24.0, 26.5, 0.85):                                                    # 창 줄
        if any(abs(x - dx) < 0.9 for dx in (22.0, 9.0, -6.0, -21.0)): continue
        for s in (-1, 1): mm.box((x, CYb + 0.55, s * (R0 + 0.005)), (0.32, 0.4, 0.03), K)
    for dx in (22.0, 9.0, -6.0, -21.0):                                                       # 문
        for s in (-1, 1): mm.box((dx, CYb - 0.6, s * (R0 + 0.008)), (1.1, 1.95, 0.02), hexcol("#aab0b6"))
    for s in (-1, 1): mm.box((-2.0, CYb - 0.9, s * (R0 + 0.012)), (40.0, 0.22, 0.02), stripe)   # 띠
    for (dz, dy) in ((0.5, 0.0), (-0.5, 0.0), (1.2, -0.15), (-1.2, -0.15)):                  # 조종석 창
        mm.box((29.4, CYb + 0.55 + dy, dz), (0.5, 0.35, 0.5), K)
    ellipsoid(mm, (-0.5, CYb - 2.35, 0.0), (10.5, 0.95, 2.5), 0.0, G, n=14, k=7, under=G)       # 배 아래 날개 뿌리 덮개
    for s in (1, -1):                                                                         # 빨간 깜빡이 등(위·아래)
        mm.box((2.0, CYb + s * (R0 + 0.02) - (0.12 if s < 0 else 0.0), 0.0), (0.4, 0.12, 0.25), hexcol("#e0302a"))
    def patch(x0, x1, q0, q1, col, rr=R0 + 0.025):                                           # 몸통 겉면에 붙는 띠(곡면을 따라)
        qs = np.linspace(q0, q1, 5)
        for qa, qb in zip(qs[:-1], qs[1:]):
            mm.quad((x0, CYb + rr * np.sin(qa), rr * np.cos(qa)), (x1, CYb + rr * np.sin(qa), rr * np.cos(qa)),
                    (x1, CYb + rr * np.sin(qb), rr * np.cos(qb)), (x0, CYb + rr * np.sin(qb), rr * np.cos(qb)), col)
    for dx in (15.0, -13.0):                                                                  # 짐 싣는 문(오른쪽 = +z, 테두리 + 안쪽)
        patch(dx - 1.0, dx + 1.0, np.radians(-62), np.radians(-22), hexcol("#9aa1a8"))
        patch(dx - 0.9, dx + 0.9, np.radians(-59), np.radians(-25), hexcol("#e6e9eb"), rr=R0 + 0.035)
    mm.box((-31.9, CYb + 1.6, 0.0), (0.3, 0.3, 0.3), hexcol("#5a5f65"))
    mm.box((-15.6, CYb - 0.25, -30.35), (0.45, 0.18, 0.18), hexcol("#e0302a")); mm.box((-15.6, CYb - 0.25, 30.35), (0.45, 0.18, 0.18), hexcol("#2fbf5a"))   # 날개 끝 등(왼쪽 빨강·오른쪽 초록)
    for zz in (-2.2, 2.2): mm.box((20.5, CYb - 2.1, zz), (0.35, 0.2, 0.3), hexcol("#fff6d0"))   # 착륙등                       # 꼬리 끝 보조 동력 장치 배기구
    # 날개 (뒤로 젖힘, 위로 꺾임)
    def wing(sg):
        rootLE, rootTE = np.array([6.0, CYb - 1.9, sg * 2.6]), np.array([-6.5, CYb - 1.9, sg * 2.6])
        tipLE, tipTE = np.array([-15.0, CYb - 0.2, sg * 30.0]), np.array([-18.0, CYb - 0.2, sg * 30.0])
        t0, t1 = 0.55, 0.12
        up = np.array([0, 1.0, 0])
        A, B, Cc, D = rootLE + up * t0 / 2, tipLE + up * t1 / 2, tipTE + up * t1 / 2, rootTE + up * t0 / 2
        A2, B2, C2, D2 = rootLE - up * t0 / 2, tipLE - up * t1 / 2, tipTE - up * t1 / 2, rootTE - up * t0 / 2
        mm.quad(A, B, Cc, D, W); mm.quad(D2, C2, B2, A2, G); mm.quad(A2, B2, B, A, W); mm.quad(D, Cc, C2, D2, G); mm.quad(B, B2, C2, Cc, W)
        mm.quad(tipLE + up * 0.05, tipTE + up * 0.05, tipTE + np.array([-1.6, 3.0, sg * 0.4]), tipLE + np.array([-2.2, 3.0, sg * 0.4]), tail)   # 날개 끝 판
        for f in (0.25, 0.5, 0.75):                                                          # 플랩 줄
            p = rootTE + (tipTE - rootTE) * f; q = p + np.array([1.4, 0, 0])
            mm.beam(p + up * 0.3, q + up * 0.3, 0.05, 0.03, G)
        # 엔진
        ez = sg * 10.0; ex_ = rootLE[0] + (tipLE[0] - rootLE[0]) * (8.0 / 27.4) + 2.4
        ey = CYb - 1.9 + 1.7 * (8.0 / 27.4) - 2.4
        er = 1.4; rings2 = []
        for x, r in ((ex_ + 1.8, er * 0.95), (ex_ + 1.5, er), (ex_ - 1.5, er * 0.95), (ex_ - 3.6, er * 0.6), (ex_ - 4.3, er * 0.35)):
            ph = np.linspace(0, 2 * np.pi, 16, endpoint=False)
            rings2.append(np.array([[x, ey + r * np.sin(q), ez + r * np.cos(q)] for q in ph]))
        loft(mm, rings2, lambda s, j: tail if s == 0 else hexcol("#d5d9dd"))
        flat(mm, list(rings2[0] + np.array([-0.35, 0, 0])), hexcol("#3a3f45"))
        for q in np.linspace(0, 2 * np.pi, 10, endpoint=False):                               # 앞 팬 날개
            mm.beam(np.array([ex_ + 1.4, ey, ez]), np.array([ex_ + 1.4, ey + 1.25 * np.sin(q), ez + 1.25 * np.cos(q)]), 0.05, 0.22, hexcol("#55595f"))
        tube(mm, [(ex_ + 1.85, ey, ez), (ex_ + 1.45, ey, ez)], [0.02, 0.38], hexcol("#d5d9dd"), n=10)   # 가운데 뾰족 마개
        tube(mm, [(ex_ - 4.2, ey, ez), (ex_ - 5.4, ey, ez)], [0.45, 0.05], hexcol("#6a6f75"), n=10)      # 뒤 배기 원뿔
        mm.beam(np.array([ex_ - 0.5, ey + er * 0.8, ez]), np.array([ex_ - 2.5, CYb - 1.7, ez]), 0.3, 0.9, W)   # 엔진 받침
    wing(1); wing(-1)
    # 꼬리 날개
    for sg in (1, -1):
        a, b = np.array([-24.0, CYb + 0.9, sg * 1.4]), np.array([-29.3, CYb + 1.3, sg * 10.0])
        mm.quad(a + np.array([0, 0.18, 0]), b + np.array([0, 0.06, 0]), b + np.array([-2.0, 0.06, 0]), a + np.array([-5.2, 0.18, 0]), W)
        mm.quad(a + np.array([-5.2, -0.18, 0]), b + np.array([-2.0, -0.06, 0]), b + np.array([0, -0.06, 0]), a + np.array([0, -0.18, 0]), G)
    fin = [np.array(p) for p in ((-21.5, CYb + 2.3, 0), (-28.0, CYb + 11.5, 0), (-31.0, CYb + 11.5, 0), (-30.8, CYb + 1.6, 0))]
    for s in (-0.16, 0.16):
        q = [p + np.array([0, 0, s]) for p in fin]
        if s > 0: mm.quad(q[0], q[1], q[2], q[3], tail)
        else: mm.quad(q[3], q[2], q[1], q[0], tail)
    mm.quad(fin[1] + np.array([0, 0, 0.16]), fin[1] + np.array([0, 0, -0.16]), fin[2] + np.array([0, 0, -0.16]), fin[2] + np.array([0, 0, 0.16]), tail)
    mm.quad(fin[0] + np.array([0, 0, -0.16]), fin[1] + np.array([0, 0, -0.16]), fin[1] + np.array([0, 0, 0.16]), fin[0] + np.array([0, 0, 0.16]), tail)
    for s in (-0.17, 0.17):                                                                  # 꼬리 무늬(하얀 띠 + 동그라미)
        sw = [fin[0] + (fin[1] - fin[0]) * 0.35, fin[0] + (fin[1] - fin[0]) * 0.55, fin[3] + (fin[2] - fin[3]) * 0.45, fin[3] + (fin[2] - fin[3]) * 0.3]
        q = [p + np.array([0, 0, s]) for p in sw]
        if s > 0: mm.quad(q[0], q[1], q[2], q[3], stripe)
        else: mm.quad(q[3], q[2], q[1], q[0], stripe)
    # 바퀴
    def wheel(x, z, r=0.62):
        mm.cyl((x, z), r, r, 0.0, 0.01, K, seg=3)  # (자리 표시)
    for (x, z, nn) in ((26.0, 0.0, 1), (-2.0, 5.2, 2), (-2.0, -5.2, 2)):
        h = CYb - (2.4 if x > 0 else 2.2)
        mm.beam(np.array([x, 0.6, z]), np.array([x, h, z * 0.7]), 0.22, 0.22, hexcol("#8a9096"))
        for dx in ([0.0] if nn == 1 else [-0.8, 0.8]):
            for dz in (-0.45, 0.45):
                c0 = np.array([x + dx, 0.6, z + dz])
                rr = []
                for zz in (-0.2, 0.2):
                    ph = np.linspace(0, 2 * np.pi, 12, endpoint=False)
                    rr.append(np.array([[c0[0] + 0.6 * np.cos(q), 0.6 + 0.6 * np.sin(q), c0[2] + zz] for q in ph]))
                loft(mm, rr, lambda s, j: K); flat(mm, list(rr[0]), hexcol("#5a5f65")); flat(mm, list(rr[1]), hexcol("#5a5f65"))
# ── 탑승교 (터미널 2층 문 → 비행기 앞 왼쪽 문) ─────────────────────────────────────
JB, JB2, JBG, JBD = hexcol("#d5d9dd"), hexcol("#c3c8cd"), hexcol("#3d5a73"), hexcol("#3a3f45")
def jet_bridge(a, door, ysill=AY + 2.93):
    R_ = np.array([a[0], a[1] - 7.0])
    m.beam((a[0], 1.5, a[1] + 0.4), (R_[0], 1.5, R_[1]), 3.4, 3.0, JB)                          # 터미널에서 나온 고정 통로
    for s in (-1, 1): m.beam((a[0] + s * 1.72, 1.4, a[1]), (R_[0] + s * 1.72, 1.4, R_[1] + 1.5), 0.04, 0.9, JBG)
    m.cyl((R_[0], R_[1]), 2.6, 2.6, -0.35, 3.3, JB2, seg=18); m.cyl((R_[0], R_[1]), 2.75, 2.75, 3.3, 3.55, JB, seg=18)   # 회전부
    m.cyl((R_[0], R_[1]), 2.62, 2.62, 0.9, 2.1, JBG, seg=18, cap=False)
    m.cyl((R_[0], R_[1]), 0.65, 0.65, AY, -0.35, JB2, seg=12)
    c_ = np.array([door[0] + 2.1, door[1]]); d_ = c_ - R_; L_ = np.hypot(*d_); t_ = d_ / L_; s_ = np.array([-t_[1], t_[0]])
    P3 = lambda p, y: np.array([p[0], y, p[1]])
    yR, yC = 0.0, ysill
    mid = R_ + d_ * 0.52; ym = yR + (yC - yR) * 0.52
    for (p0, y0_, p1, y1_, w, h, col) in ((R_ + t_ * 2.0, yR, mid + t_ * 0.8, ym, 3.4, 3.0, JB), (mid, ym, c_ - t_ * 1.6, yC, 3.05, 2.75, JB2)):
        m.beam(P3(p0, y0_ + h / 2), P3(p1, y1_ + h / 2), w, h, col)
        for sg in (-1, 1):                                                                    # 옆 유리 띠와 갈비살
            m.beam(P3(p0 + s_ * sg * (w / 2 + 0.02), y0_ + 1.55), P3(p1 + s_ * sg * (w / 2 + 0.02), y1_ + 1.55), 0.04, 1.0, JBG)
            n_ = int(np.hypot(*(p1 - p0)) / 2.2)
            for j in range(n_ + 1):
                f = j / max(1, n_); q = p0 + (p1 - p0) * f; yy = y0_ + (y1_ - y0_) * f
                m.beam(P3(q + s_ * sg * (w / 2 + 0.05), yy + 0.05), P3(q + s_ * sg * (w / 2 + 0.05), yy + h - 0.05), 0.1, 0.12, col)
    cyaw = -np.arctan2(t_[1], t_[0])
    m.box((c_[0], yC - 0.15, c_[1]), (3.2, 3.15, 3.7), JB, yaw=0.0, top=JB2)                      # 머리(운전칸)
    for sg in (-1, 1): m.box((c_[0] + 0.3, yC + 1.1, c_[1] + sg * 1.86), (2.2, 1.0, 0.03), JBG)
    m.box((c_[0] + 1.61, yC + 1.1, c_[1]), (0.03, 1.0, 2.4), JBG)
    for k in range(5):                                                                        # 주름막
        m.box((c_[0] - 1.65 - k * 0.11, yC - 0.1 + k * 0.03, c_[1]), (0.09, 3.05 - k * 0.06, 3.55 - k * 0.06), JBD)
    m.box((c_[0] - 2.0, yC + 3.0, c_[1]), (1.0, 0.08, 3.9), JB2)                                  # 차양
    m.box((c_[0] - 2.05, yC - 0.18, c_[1]), (0.5, 0.12, 2.2), hexcol("#8a9096"))                  # 문턱 발판
    q = R_ + d_ * 0.8; yq = yR + (yC - yR) * 0.8                                               # 바퀴 달린 다리
    for sg in (-1, 1):
        lp = q + s_ * sg * 1.15; m.box((lp[0], AY, lp[1]), (0.4, yq - AY - 0.1, 0.4), JB2, yaw=cyaw)
    m.beam(P3(q - s_ * 1.45, yq - 0.25), P3(q + s_ * 1.45, yq - 0.25), 0.45, 0.35, JB2)
    m.box((q[0], AY + 0.35, q[1]), (1.2, 0.5, 3.0), JBD, yaw=cyaw)
    for sg in (-1, 1):
        tp = q + s_ * sg * 1.0; tube(m, [P3(tp - s_ * 0.28, AY + 0.55), P3(tp + s_ * 0.28, AY + 0.55)], [0.55, 0.55], hexcol("#1f2226"), n=12)
    for sg in (-1, 1): m.beam(P3(q + s_ * sg * 1.15, yq - 0.6), P3(q + s_ * sg * 1.15 - t_ * 3.0, yq - 0.9), 0.15, 0.15, JB2)   # 버팀대
    st0 = P3(R_ + np.array([-2.9, 0.0]), -0.35); st1 = P3(R_ + np.array([-2.9, -5.2]), AY)      # 회전부 옆 계단
    for sg in (-0.55, 0.55): m.beam(st0 + [sg, 0, 0], st1 + [sg, 0, 0], 0.08, 0.25, hexcol("#8a9096")); m.beam(st0 + [sg, 1.0, 0], st1 + [sg, 1.0, 0], 0.05, 0.05, hexcol("#8a9096"))
    for k in range(12):
        f = (k + 0.5) / 12; p = st0 + (st1 - st0) * f; m.box((p[0], p[1] - 0.04, p[2]), (1.1, 0.06, 0.38), hexcol("#9aa1a8"))
LIVERY = [(hexcol("#1f4e9c"), hexcol("#7cc7e8")), (hexcol("#2a8a7a"), hexcol("#f2c230")), (hexcol("#c8322a"), hexcol("#f4f5f3"))]
PLANES = [build(airliner, t, s) for t, s in LIVERY]
for k, gx in enumerate((-70.0, 0.0, 70.0)):
    nose_z = -82.0
    place(m, PLANES[k], gx - 0.0, AY, nose_z - 31.5, -np.pi / 2)
    # 탑승교: 터미널 → 둥근 회전부 → 늘었다 줄었다 하는 통로 두 칸 → 문에 붙는 머리(주름막·차양) (사진 참고: 인천공항 1터미널 탑승교)
    jet_bridge(np.array([gx + 9.0, AZ - 1.0]), np.array([gx + 2.9, nose_z - 9.5]))
# ── 계류장 지상 조업: 짐 벨트 차, 기내식 차, 급유차, 견인차, 고깔, 일하는 사람, 조명탑 ─────────────────
DK, ORG, HV = hexcol("#1f2226"), hexcol("#f07f22"), hexcol("#d8e33a")
def wheels(mm, pts, r=0.42, w=0.3):
    for (x, z) in pts:
        tube(mm, [(x, r, z - w / 2), (x, r, z + w / 2)], [r, r], DK, n=10)
        for zz in (z - w / 2, z + w / 2):
            flat(mm, [(x + r * np.cos(q), r + r * np.sin(q), zz) for q in np.linspace(0, 2 * np.pi, 10, endpoint=False)], hexcol("#6a6f75"))
def cab(mm, x, col, h=1.5, w=1.9, L=1.6, y=0.75):
    """작업차 앞 운전칸 (앞 = +x)."""
    mm.box((x, y, 0.0), (L, h, w), col, top=tint(col, 0.15))
    mm.box((x + L / 2 + 0.005, y + h * 0.45, 0.0), (0.02, h * 0.42, w * 0.86), hexcol("#36495a"))
    for s in (-1, 1): mm.box((x + 0.1, y + h * 0.45, s * (w / 2 + 0.005)), (L * 0.6, h * 0.4, 0.02), hexcol("#36495a"))
def belt_loader(h):
    """짐 벨트 차 (앞 = +x, 벨트 끝이 앞에서 높이 h 까지 올라가요)."""
    v = Mesh(); col = hexcol("#e9b425")
    v.box((0.0, 0.45, 0.0), (6.0, 0.55, 1.8), col, top=tint(col, 0.15)); wheels(v, [(-2.0, -0.75), (-2.0, 0.75), (2.0, -0.75), (2.0, 0.75)], r=0.38)
    cab(v, -2.2, col, h=1.2, w=0.9, L=1.2, y=1.0)
    a, b = np.array([-3.2, 1.2, 0.35]), np.array([3.4, h, 0.35])
    v.beam(a, b, 0.95, 0.22, DK)
    for t in np.linspace(0.05, 0.95, 12): q = a + (b - a) * t; v.box((q[0], q[1] + 0.11, q[2]), (0.08, 0.03, 0.9), hexcol("#4a4f55"))
    for s in (-1, 1): v.beam(a + np.array([0, 0.45, s * 0.5]), b + np.array([0, 0.45, s * 0.5]), 0.05, 0.05, col)
    for t in (0.35, 0.7): q = a + (b - a) * t; v.beam((q[0], 0.95, 0.35), q, 0.12, 0.12, hexcol("#8a9096"))
    return v
def catering(lift):
    """기내식 차: 짐칸이 가위 다리를 타고 lift m 높이로 올라가요 (앞 = +x 가 비행기 쪽)."""
    v = Mesh(); W_, col = hexcol("#f4f5f3"), hexcol("#2f62a8")
    v.box((0.0, 0.5, 0.0), (7.0, 0.5, 2.3), DK); wheels(v, [(-2.6, -1.0), (-2.6, 1.0), (2.4, -1.0), (2.4, 1.0)], r=0.45)
    cab(v, -3.0, W_, h=1.6, w=2.3, L=1.4, y=1.0)
    y0 = lift
    v.box((0.9, y0, 0.0), (5.0, 2.5, 2.4), W_, top=hexcol("#dfe3e6"))
    v.box((0.9, y0 + 1.0, 1.205), (4.6, 0.5, 0.02), col); v.box((0.9, y0 + 1.0, -1.205), (4.6, 0.5, 0.02), col)
    v.box((3.6, y0, 0.0), (0.6, 0.12, 2.2), hexcol("#8a9096"))                                   # 문 앞 발판
    for z in (-0.9, 0.9):                                                                     # 가위 다리
            v.beam((-1.2, 1.0, z), (3.0, y0, z), 0.12, 0.12, hexcol("#8a9096")); v.beam((3.0, 1.0, z), (-1.2, y0, z), 0.12, 0.12, hexcol("#8a9096"))
    return v
def fuel_truck():
    v = Mesh(); col = hexcol("#e3e6e8")
    v.box((0.0, 0.5, 0.0), (8.5, 0.45, 2.3), DK); wheels(v, [(-3.0, -1.0), (-3.0, 1.0), (-1.8, -1.0), (-1.8, 1.0), (3.0, -1.0), (3.0, 1.0)], r=0.48)
    cab(v, 3.2, hexcol("#2a8a5a"), h=1.7, w=2.3, L=1.8, y=0.95)
    tube(v, [(-4.0, 2.0, 0.0), (-3.6, 2.0, 0.0), (1.9, 2.0, 0.0), (2.2, 2.0, 0.0)], [0.6, 1.05, 1.05, 0.6], col, n=16)
    v.box((-1.0, 2.0, 1.06), (5.0, 0.3, 0.02), hexcol("#c8322a")); v.box((-1.0, 2.0, -1.06), (5.0, 0.3, 0.02), hexcol("#c8322a"))
    v.box((-1.0, 3.05, 0.0), (4.0, 0.08, 0.5), hexcol("#8a9096"))
    return v
def tug_train(n=3):
    """짐 견인차 + 짐 수레 n 대 (앞 = +x)."""
    v = Mesh(); col = hexcol("#e9b425")
    v.box((0.0, 0.35, 0.0), (2.6, 0.75, 1.5), col, top=tint(col, 0.15)); wheels(v, [(-0.8, -0.65), (-0.8, 0.65), (0.8, -0.65), (0.8, 0.65)], r=0.33, w=0.25)
    v.box((-0.5, 1.1, 0.0), (1.0, 0.1, 1.4), DK)
    for s in (-1, 1): v.beam((-1.0, 1.1, s * 0.65), (-0.6, 2.2, s * 0.65), 0.06, 0.06, DK)
    v.box((-0.8, 2.2, 0.0), (1.2, 0.06, 1.45), col)
    for j in range(n):
        cx = -3.6 - j * 3.3
        v.beam((cx + 1.6, 0.45, 0.0), (cx + 2.2, 0.45, 0.0), 0.08, 0.08, DK)
        v.box((cx, 0.45, 0.0), (2.8, 0.15, 1.5), hexcol("#7d8389")); wheels(v, [(cx - 1.0, -0.65), (cx - 1.0, 0.65), (cx + 1.0, -0.65), (cx + 1.0, 0.65)], r=0.25, w=0.18)
        v.box((cx, 0.6, 0.0), (2.8, 1.5, 1.5), hexcol("#a9b0b6"), top=hexcol("#5b6670"))
        for k_ in range(3):
            b_ = BAGS_[(j * 3 + k_) % len(BAGS_)]
            v.box((cx - 0.9 + k_ * 0.9, 0.6, 0.76), (0.7, 0.5 + 0.1 * k_, 0.02), b_)
    return v
def pushback():
    v = Mesh(); col = hexcol("#e9b425")
    v.box((0.0, 0.35, 0.0), (5.0, 1.0, 2.6), col, top=tint(col, 0.15)); wheels(v, [(-1.6, -1.2), (-1.6, 1.2), (1.6, -1.2), (1.6, 1.2)], r=0.5, w=0.4)
    cab(v, -1.6, col, h=1.0, w=1.2, L=1.2, y=1.35)
    v.beam((2.5, 0.8, 0.0), (6.0, 0.6, 0.0), 0.15, 0.15, DK)                                     # 앞바퀴 잡는 막대
    return v
def cone(x, z, y=AY):
    m.cyl((x, z), 0.2, 0.03, y, y + 0.55, ORG, seg=8); m.cyl((x, z), 0.14, 0.12, y + 0.25, y + 0.33, hexcol("#f4f5f3"), seg=8)
    m.box((x, y, z), (0.45, 0.04, 0.45), ORG)
BAGS_ = [hexcol(c) for c in ("#2f62a8", "#c8322a", "#e9b425", "#3a3f45", "#8a6a4c", "#e07a5f", "#7cc7e8")]
for k, gx in enumerate((-70.0, 0.0, 70.0)):
    nose_z = -82.0; zc0 = nose_z - 31.5
    W = lambda lx, lz: (gx - lz, zc0 + lx)                                                     # 비행기 자리 → 땅 위 자리
    for (lx, h) in ((15.0, 4.5 - 2.0), (-13.0, 4.5 - 2.0)):                                    # 짐 벨트 차(앞·뒤 짐 문)
        x_, z_ = W(lx - 1.0, 6.2); place(m, belt_loader(h + 0.1), x_, AY, z_, -0.2)
    x_, z_ = W(-7.0, 14.0); place(m, tug_train(3), x_, AY, z_, np.pi / 2 - 0.08)              # 짐 수레(뒤 짐 문으로 가는 중)
    x_, z_ = W(-21.0, 6.3); place(m, catering(4.5 - 1.6 - 0.1), x_, AY, z_, 0.0)      # 기내식 차(뒤 오른쪽 문)
    x_, z_ = W(-1.0, 18.0); place(m, fuel_truck(), x_, AY, z_, -np.pi / 2 if k != 1 else np.pi / 2)   # 급유차(오른쪽 날개 밑)
    for (lx, lz) in ((33.5, 0.0), (-17.5, 31.0), (-17.5, -31.0), (-34.0, 0.0), (17.0, 4.0), (17.0, -4.0)):
        x_, z_ = W(lx, lz); cone(x_, z_)
    crew = [(W(-1.0, 6.5), 0.4), (W(-12.0, 6.0), -1.2), (W(30.0, 3.5), np.pi), (W(-24.0, 5.0), 2.0)]
    for (x_, z_), yaw_ in crew:
        standing_person(m, x_, AY, z_, yaw_, HV if rnd.chance(0.5) else ORG, hexcol("#2b3440"), skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(3)],
                        pose=rnd.pick([0, 1, 2]), sleeve="long", cap=hexcol("#2b3440"))
    if k == 1:                                                                                # 가운데 비행기: 앞바퀴에 견인차가 붙었어요
        x_, z_ = W(30.5, 0.0); place(m, pushback(), x_, AY, z_, -np.pi / 2 + np.pi)
    else:                                                                                     # 지상 전원 장치
        x_, z_ = W(24.0, 6.0); gp = Mesh(); gp.box((0, 0.3, 0), (2.4, 1.3, 1.4), hexcol("#e9ecee"), top=hexcol("#c9ced3")); wheels(gp, [(-0.8, -0.6), (-0.8, 0.6), (0.8, -0.6), (0.8, 0.6)], r=0.3, w=0.2)
        place(m, gp, x_, AY, z_, 0.3)
for x in (-105.0, -35.0, 35.0, 105.0):                                                       # 계류장 조명탑
    m.cyl((x, -97.0), 0.45, 0.28, AY, AY + 28.0, hexcol("#c9ced3"), seg=10)
    m.box((x, AY + 28.0, -97.0), (4.2, 1.6, 0.5), hexcol("#8a9096"))
    for u in (-1.4, 0.0, 1.4):
        for v_ in (0.4, 1.2): m.box((x + u, AY + 28.0 + v_ - 0.3, -97.3), (1.1, 0.6, 0.06), hexcol("#f6f2d8"))
# 이웃 탑승구 (홀 토막 밖으로 이어지는 터미널 앞): 탑승교·지상 조업 차 (비행기는 움직이는 조각 파일에서 같은 모양을 나눠 써요)
FAR_GATES = [-295.0, -220.0, -145.0, 145.0, 220.0, 295.0]
for k, gx in enumerate(FAR_GATES):
    nose_z = -82.0; zc0 = nose_z - 31.5
    jet_bridge(np.array([gx + 9.0, AZ - 1.0]), np.array([gx + 2.9, nose_z - 9.5]))
    W = lambda lx, lz: (gx - lz, zc0 + lx)
    x_, z_ = W(14.0, 6.2); place(m, belt_loader(2.6), x_, AY, z_, -0.2)
    if k % 2 == 0: x_, z_ = W(-1.0, 18.0); place(m, fuel_truck(), x_, AY, z_, -np.pi / 2)
    x_, z_ = W(-7.0, 14.0); place(m, tug_train(2 + k % 2), x_, AY, z_, np.pi / 2 - 0.08)
    for (lx, lz) in ((33.5, 0.0), (-17.5, 31.0), (-17.5, -31.0)): cone(*W(lx, lz))
for x in (-257.0, -182.0, 182.0, 257.0):                                                     # 조명탑
    m.cyl((x, -97.0), 0.45, 0.28, AY, AY + 28.0, hexcol("#c9ced3"), seg=10); m.box((x, AY + 28.0, -97.0), (4.2, 1.6, 0.5), hexcol("#8a9096"))
# 서비스 도로(짐 차가 다니는 길): 흰 점선
for z in (-148.0, -156.0):
    for x in np.arange(-640.0, 640.0, 6.0): m.box((x, AY + 0.02, z), (3.0, 0.01, 0.18), C["line"])
# 관제탑 (멀리)
TX, TZ = 230.0, -420.0
m.cyl((TX, TZ), 6.0, 4.2, AY, 70.0, hexcol("#e9ecee"), seg=18)
m.cyl((TX, TZ), 9.0, 9.0, 70.0, 72.0, hexcol("#cfd6dc"), seg=18)
m.cyl((TX, TZ), 9.4, 10.6, 72.0, 78.0, hexcol("#2a3b48"), seg=18)
m.cyl((TX, TZ), 10.6, 6.0, 78.0, 81.0, hexcol("#dfe3e6"), seg=18)
m.cyl((TX, TZ), 0.4, 0.2, 81.0, 92.0, hexcol("#c9ced3"), seg=8)
# 찻길 건너: 교통센터 (둥근 유리 지붕) — 땅은 AY
TCX, TCZ = 0.0, 120.0
m.box((TCX, AY, TCZ), (180.0, 8.0, 80.0), hexcol("#d9dcdf"), top=hexcol("#c9cdd1"))
vault = Mesh()
for k in range(24):
    a0, a1 = np.pi * k / 24, np.pi * (k + 1) / 24
    za0, za1 = TCZ - 40 * np.cos(a0), TCZ - 40 * np.cos(a1); y0_, y1_ = AY + 8 + 22 * np.sin(a0), AY + 8 + 22 * np.sin(a1)
    vault.quad((TCX - 90, y0_, za0), (TCX + 90, y0_, za0), (TCX + 90, y1_, za1), (TCX - 90, y1_, za1), C["glass"])
    m.beam((TCX - 90, y0_, za0), (TCX + 90, y0_, za0), 0.2, 0.3, C["white"])
for x in np.arange(TCX - 90, TCX + 91, 10.0):
    pts = [(TCZ - 40 * np.cos(np.pi * k / 24), AY + 8 + 22 * np.sin(np.pi * k / 24)) for k in range(25)]
    for (za, ya), (zb, yb) in zip(pts[:-1], pts[1:]): m.beam((x, ya, za), (x, yb, zb), 0.35, 0.35, C["white"])
glass_part("tc_glass", vault)
for sgn in (-1, 1): ground_rect(m, TCX + sgn * 90.0 + (0 if sgn > 0 else -200), TCX + sgn * 90.0 + (200 if sgn > 0 else 0), 70.0, 170.0, AY, C["grass"], hexcol("#86a062"), step=10.0)
ground_rect(m, -90.0, 90.0, 64.0, 80.0, AY, C["apron"], C["apron2"], step=8.0)
for x in np.arange(-280.0, 290.0, 14.0):                                                       # 찻길 너머 나무 줄
    if abs(x) < 95: continue
    tree(m, x, 72.0, rnd, y=AY, scale=1.1, puffs=6)

# ── 체크인 홀 살림: 셀프 체크인 기계, 짐 카트, 안내 데스크 ─────────────────────────────
def kiosk():
    """셀프 체크인 기계 (앞 = +x)."""
    v = Mesh(); W_ = hexcol("#f2f3f4")
    v.box((0.0, 0.0, 0.0), (0.55, 0.08, 0.6), hexcol("#8d969e"))
    v.box((-0.05, 0.08, 0.0), (0.4, 1.0, 0.5), W_, top=W_)
    v.box((0.08, 1.08, 0.0), (0.42, 0.06, 0.52), hexcol("#d5d9dd"))
    a, b = np.array([0.22, 1.12, 0.0]), np.array([-0.1, 1.6, 0.0])                             # 기울어진 화면
    v.quad(a + [0, 0, 0.24], a + [0, 0, -0.24], b + [0, 0, -0.24], b + [0, 0, 0.24], hexcol("#2a5f9c"))
    v.quad(a + [-0.02, 0, -0.24], a + [-0.02, 0, 0.24], b + [-0.02, 0, 0.24], b + [-0.02, 0, -0.24], W_)
    v.box((-0.12, 1.6, 0.0), (0.12, 0.55, 0.52), W_)
    v.box((-0.05, 1.9, 0.0), (0.04, 0.18, 0.5), C["sky"])
    v.box((0.2, 0.75, 0.0), (0.05, 0.04, 0.2), hexcol("#202428"))                               # 여권 읽는 곳
    return v
def trolley(bags=0):
    """공항 짐 카트 (손잡이 = -x, 앞 = +x)."""
    v = Mesh(); S_ = hexcol("#aeb4ba"); R_ = hexcol("#c8322a")
    for (x, z) in ((-0.45, -0.25), (-0.45, 0.25), (0.45, -0.25), (0.45, 0.25)): v.cyl((x, z), 0.07, 0.07, 0.0, 0.14, DK, seg=8)
    v.box((0.0, 0.16, 0.0), (1.05, 0.05, 0.6), S_)
    for z in (-0.28, 0.28): v.beam((-0.5, 0.18, z), (-0.62, 1.0, z), 0.04, 0.04, S_); v.beam((0.45, 0.18, z), (0.5, 0.45, z), 0.03, 0.03, S_)
    v.beam((-0.62, 1.0, -0.3), (-0.62, 1.0, 0.3), 0.05, 0.05, R_)                                 # 빨간 손잡이
    v.box((-0.48, 0.55, 0.0), (0.05, 0.4, 0.56), S_)                                           # 위 바구니 뒤판
    for j in range(bags):
        v.box((0.05 - 0.05 * j, 0.22 + j * 0.3, 0.0), (0.75 - 0.1 * j, 0.3, 0.48), BAGS_[(j * 3 + bags) % len(BAGS_)])
    return v
KIO = kiosk()
for ix, _ in ISL:                                                                            # 글자 기둥 양옆 셀프 체크인 기계
    for v_ in (-1, 1):
        for j in range(4): place(m, KIO, ix + v_ * (2.6 + j * 0.85), 0.0, IZ1 + 2.2, -np.pi / 2)
TR = [trolley(0), trolley(1), trolley(2), trolley(3)]
for x_, z_, n_ in CARTS_:                                                                    # 날개 문마다 짐 카트 줄
    for j in range(n_): place(m, TR[0], x_ + j * .42 * (1 if x_ > 0 else -1), 0.0, z_, np.pi / 2)
for d in DOORS:                                                                              # 문 안쪽 짐 카트 줄
    for j in range(6): place(m, TR[0], d + 4.2 + j * 0.42, 0.0, FZ - 2.2, np.pi / 2)
for _ in range(12):                                                                          # 여기저기 세워 둔 짐 카트
    x, z = rnd.u(HX0 + 6, HX1 - 6), rnd.u(19.5, 27.0)
    if any(abs(x - ix) < 7.5 for ix, _ in ISL) and z < 21: continue
    place(m, TR[1 + rnd.i(3)], x, 0.0, z, rnd.u(0, 6.28))
for _ in range(10):
    x, z = rnd.u(HX0 + 4, HX1 - 4), rnd.u(33.0, 44.0)
    place(m, TR[1 + rnd.i(3)], x, 0.0, z, rnd.u(0, 6.28))
# 안내 데스크 (가운데, 'i' 표지)
m.cyl((0.0, 23.5), 2.2, 2.2, 0.0, 1.05, hexcol("#f2f3f4"), seg=24, top=hexcol("#d5d9dd"))
m.cyl((0.0, 23.5), 1.5, 1.5, 0.0, 1.1, hexcol("#e3e6e8"), seg=20)
m.cyl((0.0, 23.5), 2.25, 2.25, 0.55, 0.75, C["sky"], seg=24, cap=False)
for a_ in (0.6, 2.6, 4.6): seated_person(m, 1.0 * np.cos(a_), 0.55, 23.5 - 1.0 * np.sin(a_), a_ + np.pi, hexcol("#2f62a8"), hexcol("#2b2f33"), skin=SKIN[0], hair=HAIR[1], sleeve="long")
m.cyl((0.0, 23.5), 0.08, 0.08, 1.1, 4.2, C["mull"], seg=8)
m.box((0.0, 4.2, 23.5), (1.2, 1.2, 1.2), C["sky"])
for yaw_ in (0.0, np.pi / 2, np.pi, -np.pi / 2):
    u = rot2(0.0, 0.61, yaw_); sign_text("i", 0.14, C["white"], u[0], 4.32, 23.5 + u[1], yaw_)
# ── 공항 쪽: 무빙워크(움직이는 길) 두 쌍, 안내 로봇 자리, 창가 아이들 ───────────────────────────
MW_Z = (-62.55, -64.75)                                                                     # 동쪽으로 · 서쪽으로
MW_X = ((-92.0, -28.0), (28.0, 92.0))
STEEL, RUB = hexcol("#b9c0c6"), hexcol("#1f2226")
mw_glass = Mesh()
for xa_, xb_ in MW_X:
    for zc_ in MW_Z:
        m.box(((xa_ + xb_) / 2, 0.0, zc_), (xb_ - xa_, 0.12, 1.5), hexcol("#8d959c"))                       # 바닥 틀
        m.box(((xa_ + xb_) / 2, 0.12, zc_), (xb_ - xa_ - 2.4, 0.015, 1.1), hexcol("#3a3f45"))               # 움직이는 판
        for k in range(5): m.box(((xa_ + xb_) / 2, 0.137, zc_ - 0.44 + k * 0.22), (xb_ - xa_ - 2.4, 0.004, 0.05), hexcol("#5b6168"))
        for xe in (xa_ + 0.6, xb_ - 0.6): m.box((xe, 0.12, zc_), (1.2, 0.02, 1.2), STEEL)                  # 빗살판
        for sg in (-1, 1):                                                                   # 난간: 스테인리스 아래판 + 유리 + 검은 손잡이
            zr = zc_ + sg * 0.68
            for x in np.arange(xa_ + 0.4, xb_ - 0.4, 8.0):
                x1_ = min(x + 8.0, xb_ - 0.4)
                m.box(((x + x1_) / 2, 0.0, zr), (x1_ - x, 0.45, 0.12), STEEL, top=hexcol("#d5d9dd"))
                m.box(((x + x1_) / 2, 0.98, zr), (x1_ - x, 0.1, 0.1), RUB)
            mw_glass.quad((xa_ + 0.4, 0.45, zr), (xb_ - 0.4, 0.45, zr), (xb_ - 0.4, 0.96, zr), (xa_ + 0.4, 0.96, zr), C["glass"])
            for xe in (xa_ + 0.4, xb_ - 0.4):
                m.cyl((xe, zr), 0.16, 0.16, 0.0, 1.03, STEEL, seg=10)
        e_ = xa_ + 0.9 if zc_ == MW_Z[0] else xb_ - 0.9                                     # 타는 쪽 바닥 화살표
        dirx = 1 if zc_ == MW_Z[0] else -1
        m.box((e_ - dirx * 1.8, 0.0, zc_), (1.2, 0.012, 0.25), C["yellow"])
        m.tri((e_ - dirx * 1.0, 0.013, zc_), (e_ - dirx * 1.6, 0.013, zc_ - 0.45), (e_ - dirx * 1.6, 0.013, zc_ + 0.45), C["yellow"])
glass_part("walkway_glass", mw_glass)
for x in (-14.0, -13.2, 12.0, 12.8, 47.5, -46.0):                                              # 비행기를 구경하는 아이들
    standing_person(m, x, 0.0, AZ + 1.3, -np.pi / 2, hexcol(rnd.pick(["#e63946", "#ffb703", "#2a9d8f", "#3f6fb5"])), hexcol("#2f3b4c"),
                    skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(4)], scale=rnd.u(0.62, 0.72), pose=rnd.pick([0, 1, 1]), style=rnd.pick(HAIR_STYLES))
for _ in range(10):                                                                          # 면세점 안 손님
    x = rnd.pick([v for v in np.arange(-88.0, 90.0, 16.0) if abs(v) > 10]) + rnd.u(-3.5, 3.5); z = rnd.u(-41.5, -38.0)
    crowd_person(m, x, z, rnd.u(0, 6.28), rnd, y=0.0)
# 출국 심사 입구 큰 간판: 출국 DEPARTURES
_GLYPHS.update({
    "출": [(0.5, 0.99, 0.5, 0.93), (0.26, 0.9, 0.74, 0.9), (0.5, 0.88, 0.24, 0.7), (0.5, 0.86, 0.76, 0.7), (0.05, 0.6, 0.95, 0.6), (0.5, 0.6, 0.5, 0.47),
           (0.2, 0.4, 0.8, 0.4), (0.8, 0.4, 0.8, 0.23), (0.8, 0.23, 0.2, 0.23), (0.2, 0.23, 0.2, 0.05), (0.2, 0.05, 0.82, 0.05)],
    "국": [(0.2, 0.95, 0.8, 0.95), (0.8, 0.95, 0.8, 0.72), (0.05, 0.62, 0.95, 0.62), (0.5, 0.62, 0.5, 0.47), (0.2, 0.38, 0.8, 0.38), (0.8, 0.38, 0.8, 0.02)],
    "구": [(0.2, 0.92, 0.8, 0.92), (0.8, 0.92, 0.8, 0.56), (0.05, 0.45, 0.95, 0.45), (0.5, 0.45, 0.5, 0.02)],
    "탑": [(0.1, 0.95, 0.55, 0.95), (0.1, 0.95, 0.1, 0.5), (0.1, 0.73, 0.5, 0.73), (0.1, 0.5, 0.55, 0.5), (0.76, 0.99, 0.76, 0.42), (0.76, 0.7, 0.94, 0.7),
           (0.25, 0.35, 0.25, 0.03), (0.75, 0.35, 0.75, 0.03), (0.25, 0.2, 0.75, 0.2), (0.25, 0.03, 0.75, 0.03)],
    "승": [(0.5, 0.97, 0.18, 0.66), (0.5, 0.9, 0.82, 0.66), (0.05, 0.55, 0.95, 0.55), ("o", 0.5, 0.22, 0.17)],
})
def hangul_at(text, size, col, x, y, z, yaw=0.0, stroke=0.13, depth=0.08):
    return letters(WSIGN, text, x, y, z, yaw, size * 1.02, col, depth / 2 + .012)
m.box((0.0, 6.0, SZ_ + 0.05), (21.0, 2.6, 0.7), C["blue"])
hangul_at("출국", 1.15, C["white"], 0.0, 7.05, SZ_ + 0.45)
sign_text("DEPARTURES", 0.085, hexcol("#cfe3ff"), 0.0, 6.25, SZ_ + 0.42)
for (x, y, z) in TAPSEUNG: hangul_at("탑승구", 0.5, hexcol("#202020"), x, y, z, stroke=0.15, depth=0.04)
# ── 홀 양 끝 벽의 큰 화면 (점 그림): 서쪽 = 한국의 산과 한옥 지붕, 동쪽 = 바다 위 인천대교와 노을 ────────────
def media_wall(sx, face, scene):
    NX, NY, PX = 60, 24, 0.5; z0, y0 = -1.5, 3.4
    def col_at(i, j):                                                                         # i: 가로(0=왼쪽), j: 세로(0=아래)
        u, v = i / (NX - 1), j / (NY - 1)
        if scene == 0:
            sky = mix(hexcol("#9fd3f0"), hexcol("#2f6fb5"), v ** 0.8)
            if (u - 0.78) ** 2 * 6.25 + (v - 0.78) ** 2 < 0.018: return hexcol("#fff2b8")      # 해
            far = 0.42 + 0.12 * np.sin(u * 9.0 + 1.0) + 0.06 * np.sin(u * 23.0)
            near = 0.25 + 0.1 * np.sin(u * 6.0 + 2.5) + 0.05 * np.sin(u * 17.0 + 1.0)
            roof = None
            if 0.18 < u < 0.48:                                                                # 한옥 지붕 (곡선 처마)
                t = (u - 0.33) / 0.15; ry = 0.34 + 0.06 * t * t
                if ry - 0.07 < v < ry: roof = hexcol("#3a3f45")
                if 0.14 < v < ry - 0.07 and abs(t) < 0.75: roof = hexcol("#8e3a2a") if int(i) % 4 == 0 else hexcol("#e9dcc0")
            if roof is not None: return roof
            if v < 0.14: return hexcol("#4f8a3a") if (i + j) % 3 else hexcol("#5d9a44")
            if v < near: return hexcol("#3f7a4a")
            if v < far: return hexcol("#6f9fb0")
            if ((i - 30) % 11 in (0, 1)) and j in (14, 15) and 0.5 < u < 0.7: return hexcol("#f4f5f3")   # 날아가는 새
            return sky
        else:
            sky = mix(hexcol("#ffd08a"), hexcol("#e0607a"), v ** 1.1) if v > 0.35 else hexcol("#ffcf7a")
            if (u - 0.5) ** 2 * 6.25 + (v - 0.45) ** 2 < 0.03 and v > 0.33: return hexcol("#fff0c0")
            if v < 0.33:                                                                       # 바다
                return hexcol("#f2c27a") if abs(u - 0.5) < 0.05 + 0.08 * (0.33 - v) and (i + j) % 2 else (hexcol("#3d6f8f") if j % 2 else hexcol("#36657f"))
            deck = 0.42
            if abs(v - deck) < 0.03 and 0.05 < u < 0.95: return hexcol("#e9ecee")              # 다리 상판
            for tu in (0.33, 0.67):                                                            # 주탑 두 개 (거꾸로 Y 모양 느낌)
                if abs(u - tu) < 0.012 + 0.02 * max(0, 0.5 - v) and 0.33 < v < 0.9: return hexcol("#d5d9dd")
                for k_ in range(1, 6):                                                         # 사장 케이블 (주탑 꼭대기 → 상판)
                    for sgn in (-1, 1):
                        ax_, ay_, bx_, by_ = tu * 2.5, 0.86, (tu + sgn * k_ * 0.03) * 2.5, deck
                        px_, py_ = u * 2.5, v; dx_, dy_ = bx_ - ax_, by_ - ay_
                        tt = np.clip(((px_ - ax_) * dx_ + (py_ - ay_) * dy_) / (dx_ * dx_ + dy_ * dy_), 0, 1)
                        if np.hypot(px_ - ax_ - tt * dx_, py_ - ay_ - tt * dy_) < 0.03: return hexcol("#f4f5f3")
            if abs(v - 0.37) < 0.04 and int(u * 40) % 4 == 0 and 0.05 < u < 0.95: return hexcol("#b9bfc5")   # 다리 기둥
            if 0.78 < u < 0.86 and abs(v - 0.8 + (u - 0.78) * 0.6) < 0.035: return hexcol("#f4f5f3")      # 비행기
            return sky
    W_ = NX * PX; H_ = NY * PX
    m.box((sx, y0 - 0.4, z0 + W_ / 2), (0.3, H_ + 0.8, W_ + 0.8), hexcol("#1f2226"))             # 화면 테
    xs = sx + face * 0.17
    for j in range(NY):
        i = 0
        while i < NX:                                                                         # 같은 색끼리 이어 붙여 면 수를 줄여요
            c0 = col_at(i, j); k_ = i + 1
            while k_ < NX and np.allclose(col_at(k_, j), c0): k_ += 1
            za, zb = z0 + i * PX, z0 + k_ * PX; ya, yb = y0 + j * PX, y0 + (j + 1) * PX
            if face < 0: za, zb = z0 + W_ - i * PX, z0 + W_ - k_ * PX                          # 동쪽 벽은 안에서 볼 때 왼쪽이 남쪽이라 뒤집어요
            m.quad((xs, ya, za), (xs, ya, zb), (xs, yb, zb), (xs, yb, za), c0)
            i = k_
media_wall(HX0 + 0.05, 1, 0)
media_wall(HX1 - 0.05, -1, 1)
# ── 사람들 (서 있는 여행객과 여행 가방) ─────────────────────────────────────────
def suitcase(x, z, col, big=True):
    h = 0.7 if big else 0.5
    m.box((x, 0.06, z), (0.45, h, 0.26), col); m.beam((x - 0.12, 0.06 + h, z), (x - 0.12, 0.06 + h + 0.35, z), 0.03, 0.03, C["mull"])
    m.beam((x + 0.12, 0.06 + h, z), (x + 0.12, 0.06 + h + 0.35, z), 0.03, 0.03, C["mull"]); m.beam((x - 0.12, 0.41 + h, z), (x + 0.12, 0.41 + h, z), 0.03, 0.03, C["mull"])
    for dx in (-0.15, 0.15): m.cyl((x + dx, z), 0.05, 0.05, 0.0, 0.06, hexcol("#222222"), seg=6)
BAGS = [hexcol(c) for c in ("#2f62a8", "#c8322a", "#e9b425", "#3a3f45", "#8a6a4c", "#e07a5f", "#7cc7e8")]
for ix, _ in ISL:                                                                            # 카운터 앞 줄 선 사람
    for v in (-1, 1):
        for k in range(rnd.i(4) + 2):
            z = IZ0 + 3.0 + k * 1.3 + rnd.u(-0.2, 0.2); x = ix + v * 4.4
            crowd_person(m, x, z, np.pi if v > 0 else 0.0, rnd, y=0.0)
            suitcase(x + v * 0.1, z + 0.55, rnd.pick(BAGS), big=rnd.chance(0.6))
for _ in range(26):
    x, z = rnd.u(HX0 + 4, HX1 - 4), rnd.u(18.5, 28.0)
    if any(abs(x - ix) < 3 for ix, _ in ISL): continue
    crowd_person(m, x, z, rnd.u(0, 6.28), rnd, y=0.0)
    if rnd.chance(0.5): suitcase(x + 0.5, z, rnd.pick(BAGS))
for _ in range(16):
    x, z = rnd.u(HX0 + 4, HX1 - 4), rnd.u(AZ + 9, SZ_ - 14)
    if PX_ - 6 < x < PX_ + 6 and abs(z - PZ_) < 5: continue
    crowd_person(m, x, z, rnd.u(0, 6.28), rnd, y=0.0)
for x in np.arange(HX0 + 6, HX1, 7.0):                                                      # 창가에 앉은 사람
    if rnd.chance(0.4) and not (-64 < x < -48):
        seated_person(m, x - 1.2, 0.46, AZ + 4.0, -np.pi / 2, hexcol(rnd.pick(["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#e9edf2"])),
                      hexcol(rnd.pick(["#2f3b4c", "#4a5568"])), skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(4)], style=rnd.pick(HAIR_STYLES), sleeve="long")
for _ in range(14):                                                                         # 출발층 보도
    x, z = rnd.u(HX0, HX1), rnd.u(33.0, 44.5)
    crowd_person(m, x, z, rnd.u(0, 6.28), rnd, y=0.0)
    if rnd.chance(0.6): suitcase(x + 0.5, z + 0.3, rnd.pick(BAGS))
# 갓길에 선 차(내려 주는 중)
CARS = {nm: build(car, kd, hexcol(cl)) for nm, kd, cl in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"),
                                                       ("car_b", "sedan", "#2f4f7f"), ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#2f8fd0"), ("bus_g", "bus", "#3f9a5a"))}
for (x, nm) in ((-80.0, "taxi"), (-52.0, "car_w"), (-30.0, "bus"), (8.0, "car_k"), (40.0, "taxi"), (70.0, "bus_g"), (92.0, "car_s")):
    place(m, CARS[nm], x, 0.0, 47.9, np.pi)

out = sys.argv[1] if len(sys.argv) > 1 else "airport.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
m.save(out, "airport-walk")

# ── 움직이는 것 ────────────────────────────────────────────────────────────
# 출발층 찻길: 한 방향(서쪽으로). 갓길 차선은 비워 두고 세 차선으로 달려요.
L_RUN = RB - RA - 10.0
RUN = ["car_w", "taxi", "bus", "car_s", "car_k", "taxi", "car_b", "bus_g", "car_w", "taxi"]
for li, (z, spd) in enumerate(((51.6, 8.0), (55.3, 10.0), (59.0, 11.0))):
    names = RUN[li:] + RUN[:li]
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CARS[nm], (RB - 5.0, 0.0, z), np.pi, {"kind": "drive", "len": L_RUN, "speed": spd, "phase": (j + 0.31 * li) / len(names),
                      "half": 5.5 if nm.startswith("bus") else 2.3, "lane": li}))
# 유도로를 달리는 비행기 (멀리서 나타나 멀리로 사라져요)
TAXI = build(airliner, hexcol("#4a3f9c"), hexcol("#f2c230"))
PARTS.append(("taxi_plane", "taxi_plane", TAXI, (-650.0, AY, -190.0), 0.0, {"kind": "drive", "len": 1300.0, "speed": 9.0, "phase": 0.35, "half": 32.0}))
# 걷는 여행객
WALKS = [(-90.0, 24.0, 0.0, 170.0), (80.0, 21.0, np.pi, 160.0), (-30.0, 27.0, 0.0, 60.0), (-2.0, 14.0, np.pi / 2, 40.0), (2.5, -28.0, -np.pi / 2, 30.0),
         (-85.0, -60.6, 0.0, 170.0), (85.0, -59.4, np.pi, 170.0), (-95.0, 35.5, 0.0, 190.0), (95.0, 33.0, np.pi, 190.0), (-30.0, -2.0, -np.pi / 2, 14.0),
         (30.0, -2.0, np.pi / 2, 14.0), (52.0, 24.0, 0.0, 20.0)]
add_walkers(PARTS, WALKS, rnd, y=0.0)
# 왕가의 산책 행렬: 깃발 든 사람 · 임금(붉은 옷) · 일산(붉은 양산) · 왕비 · 호위 무사, 다 같이 오가요
PZ0, PL = -57.0, 120.0
ROLES = [("flag", "#2f62a8", "#2f62a8", "#1d1f24"), ("flag", "#c8322a", "#c8322a", "#1d1f24"), ("guard", "#3a5f9c", "#2b2f33", "#1d1f24"),
         ("king", "#b8232a", "#b8232a", "#1d1f24"), ("lady", "#e9b425", "#2f62a8", None), ("queen", "#3a6e5a", "#c8467a", None),
         ("guard", "#3a5f9c", "#2b2f33", "#1d1f24"), ("guard", "#7d4f9c", "#2b2f33", "#1d1f24")]
GAPS = [0.0, 2.4, 2.4, 2.6, 1.15, 1.9, 2.4, 2.4]                                            # 앞사람과의 거리(일산은 임금 바로 뒤)
for k, (role, shirt, pants, cap) in enumerate(ROLES):
    kk = 1.0 if role != "lady" else 0.95
    body, arm, leg = walker_parts(hexcol(shirt), hexcol(pants), skin=SKIN[0], hair=HAIR[0], style="long" if role in ("queen", "lady") else "short",
                                  sleeve="long", cap=hexcol(cap) if cap else None, k=kk)
    if role in ("king", "queen"):                                                             # 긴 옷자락, 가슴 장식(흉배)
        body.cyl((0, 0), 0.34, 0.24, 0.05, 0.9, hexcol(shirt if role == "king" else pants), seg=12)
        body.box((0.18, 1.1, 0.0), (0.04, 0.24, 0.24), C["letter"])
        body.cyl((0, 0), 0.25, 0.25, 0.86, 0.93, C["letter"] if role == "king" else hexcol("#e9b425"), seg=12)   # 허리띠
    if role == "king": body.cyl((0, 0), 0.13, 0.13, 1.72, 1.92, hexcol("#1d1f24"), seg=10)   # 익선관
    if role in ("queen", "lady"): body.box((0.0, 1.78, 0.0), (0.18, 0.12, 0.42), hexcol("#1d1f24"))   # 큰머리
    name = f"royal{k}"; spd = 0.75; x0 = -60.0 - sum(GAPS[:k + 1])
    PARTS.append((name, name + "b", body, (x0, 0.0, PZ0), 0.0, {"kind": "cruise", "len": PL, "speed": spd, "phase": 0.0, "steady": 1}))
    freq = spd / (0.75 * kk) * np.pi
    for s in (-1, 1):
        PARTS.append((f"{name}l{s}", name + "l", leg, (x0, 0.86 * kk, PZ0 + 0.09 * s * kk), 0.0, {"kind": "stride", "boat": name, "pivot": [0.0, 0.86 * kk, 0.09 * s * kk], "speed": freq, "amp": 0.3, "phase": 0 if s > 0 else np.pi}))
        PARTS.append((f"{name}a{s}", name + "a" + ("r" if s > 0 else "l"), arm if s > 0 else mirror_z(arm), (x0, 1.39 * kk, PZ0 + 0.21 * s * kk), 0.0,
                      {"kind": "stride", "boat": name, "pivot": [0.0, 1.39 * kk, 0.21 * s * kk], "speed": freq, "amp": 0.15, "phase": np.pi if s > 0 else 0}))
    if role == "flag":                                                                        # 깃대와 깃발(사람에게 붙음)
        fl = Mesh(); fl.cyl((0, 0), 0.03, 0.03, 0.0, 3.4, hexcol("#6b4f37"), seg=6)
        fl.quad((0, 3.3, 0.0), (0, 3.3, 0.9), (0, 2.2, 0.9), (0, 2.2, 0.0), hexcol(shirt)); fl.quad((0, 2.2, 0.0), (0, 2.2, 0.9), (0, 3.3, 0.9), (0, 3.3, 0.0), hexcol(shirt))
        fl.box((0.0, 2.75, 0.45), (0.02, 0.4, 0.4), C["letter"])
        PARTS.append((f"{name}f", f"{name}f", fl, (x0, 0.0, PZ0), 0.0, {"kind": "stride", "boat": name, "pivot": [0.25, 0.0, 0.32], "speed": freq, "amp": 0.04, "phase": 0.5}))
    if role == "lady":                                                                        # 임금 뒤 붉은 일산
        um = Mesh(); um.cyl((0, 0), 0.03, 0.03, 0.0, 2.6, hexcol("#6b4f37"), seg=6)
        um.cyl((0, 0), 0.05, 0.95, 2.55, 2.4, hexcol("#b8232a"), seg=14, cap=False); um.cyl((0, 0), 0.95, 0.95, 2.4, 2.15, hexcol("#e9b425"), seg=14, cap=False)
        PARTS.append((f"{name}u", f"{name}u", um, (x0, 0.0, PZ0), 0.0, {"kind": "stride", "boat": name, "pivot": [0.55, 0.0, 0.0], "speed": freq, "amp": 0.03, "phase": 1.0}))

# 짐 벨트 위를 흘러가는 가방 (카운터 앞에서 올려 뒤쪽 구멍으로 사라져요)
BELT_BAGS = []
for j, col in enumerate(("#2f62a8", "#c8322a", "#e9b425", "#3a3f45", "#7cc7e8")):
    b_ = Mesh(); L_, W2 = (0.75, 0.48) if j % 2 == 0 else (0.6, 0.4)
    b_.box((0.0, 0.0, 0.0), (L_, 0.26, W2), hexcol(col), top=tint(hexcol(col), 0.12))
    b_.beam((-0.15, 0.26, 0.0), (0.15, 0.26, 0.0), 0.04, 0.05, hexcol("#222222"))
    BELT_BAGS.append(b_)
for n_, (ix, _) in enumerate(ISL):
    for v_ in (-1, 1):
        for j in range(4):
            bi = (n_ * 3 + j * 2 + (v_ > 0)) % len(BELT_BAGS)
            PARTS.append((f"belt{n_}{v_}_{j}", f"beltbag{bi}", BELT_BAGS[bi], (ix + v_ * 2.0, 0.46, IZ1 - 1.0), np.pi / 2,
                          {"kind": "drive", "len": IZ1 - IZ0 - 1.6, "speed": 0.55, "phase": (j + 0.37 * n_ + (0.5 if v_ > 0 else 0)) / 4, "half": 0.4, "edge": 0.45}))
# 짐 카트를 미는 여행객
for n_, (x, z, yaw_, L_) in enumerate(((-95.0, 26.0, 0.0, 70.0), (95.0, 19.6, np.pi, 60.0), (-70.0, 34.2, 0.0, 55.0), (60.0, 38.0, np.pi, 50.0), (-40.0, -60.0, 0.0, 45.0))):
    sh = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a"][n_]
    body, arm, leg = walker_parts(hexcol(sh), hexcol(["#2f3b4c", "#4a5568"][n_ % 2]), skin=SKIN[n_ % 3], hair=HAIR[n_ % 4], style=HAIR_STYLES[n_ % len(HAIR_STYLES)], sleeve="long")
    name = f"cart{n_}"; spd = 0.85
    PARTS.append((name, name + "b", body, (x, 0.0, z), yaw_, {"kind": "cruise", "len": L_, "speed": spd, "phase": n_ * 0.37, "steady": 1}))
    freq = spd / 0.75 * np.pi
    for s in (-1, 1):
        PARTS.append((f"{name}l{s}", name + "l", leg, (x, 0.86, z + 0.09 * s), yaw_, {"kind": "stride", "boat": name, "pivot": [0.0, 0.86, 0.09 * s], "speed": freq, "amp": 0.38, "phase": 0 if s > 0 else np.pi}))
        src_ = arm if s > 0 else mirror_z(arm); th = 1.05; c_, s_ = np.cos(th), np.sin(th)            # 팔: 앞으로 뻗어 손잡이를 잡아요
        aa = Mesh(); aa.p = [np.array([p_[0] * c_ - p_[1] * s_, p_[0] * s_ + p_[1] * c_, p_[2] * 0.8]) for p_ in src_.p]; aa.c = list(src_.c); aa.i = list(src_.i)
        PARTS.append((f"{name}a{s}", name + "a" + ("r" if s > 0 else "l"), aa, (x, 1.39, z + 0.21 * s), yaw_,
                      {"kind": "stride", "boat": name, "pivot": [0.0, 1.39, 0.21 * s], "speed": freq, "amp": 0.06, "phase": -1.1}))
    PARTS.append((f"{name}t", f"cartt{n_ % 3}", TR[1 + n_ % 3], (x, 0.0, z), yaw_, {"kind": "stride", "boat": name, "pivot": [1.05, 0.0, 0.0], "speed": freq, "amp": 0.004, "phase": 0.0}))
# 활주로: 떠오르는 비행기(동 → 서), 내려앉는 비행기(서 → 동, 둘째 활주로)
UP = build(airliner, hexcol("#4a3f9c"), hexcol("#f2c230"))
PARTS.append(("takeoff", "takeoff", UP, (650.0, AY, -270.0), np.pi, {"kind": "drive", "len": 3200.0, "speed": 78.0, "phase": 0.05, "half": 32.0, "air": {"at": 620.0, "slope": 0.17, "up": 1}}))
PARTS.append(("landing", "landing", PLANES[2], (-2600.0, AY, -360.0), 0.0, {"kind": "drive", "len": 3500.0, "speed": 72.0, "phase": 0.55, "half": 32.0, "air": {"at": 2420.0, "slope": 0.07, "up": 0}}))
# 서비스 도로: 짐 수레 기차와 '따라오세요' 차
TT = tug_train(3); TT2 = tug_train(2)
FOLLOW = build(car, "sedan", hexcol("#e9b425"))
for n_, (z, yaw_, mesh_, nm_, spd) in enumerate(((-150.0, 0.0, TT, "tugtrain3", 6.5), (-154.0, np.pi, TT2, "tugtrain2", 7.5), (-150.0, 0.0, TT2, "tugtrain2", 6.5), (-154.0, np.pi, FOLLOW, "follow", 9.0))):
    x0_ = -640.0 if yaw_ == 0.0 else 640.0
    PARTS.append((f"svc{n_}", nm_, mesh_, (x0_, AY, z), yaw_, {"kind": "drive", "len": 1280.0, "speed": spd, "phase": n_ * 0.29, "half": 6.0, "lane": 10 + (n_ % 2)}))

# 무빙워크에 서서 가는 사람들 (끝에 닿으면 내려서 사라져요)
RIDERS = []
for j in range(5):
    r_ = Mesh(); standing_person(r_, 0.0, 0.0, 0.0, 0.0, hexcol(["#3f6fb5", "#e07a5f", "#81b29a", "#6d597a", "#e9edf2"][j]), hexcol(["#2f3b4c", "#4a5568"][j % 2]),
                                 skin=SKIN[j % 3], hair=HAIR[j % 4], style=HAIR_STYLES[j % len(HAIR_STYLES)], sleeve="long", scale=0.72 if j == 3 else 1.0)
    bc = BAGS_[j]; r_.box((0.55, 0.06, 0.0), (0.26, 0.6, 0.42), bc); r_.beam((0.55, 0.66, -0.1), (0.55, 0.95, -0.1), 0.03, 0.03, C["mull"]); r_.beam((0.55, 0.66, 0.1), (0.55, 0.95, 0.1), 0.03, 0.03, C["mull"])
    RIDERS.append(r_)
n_ = 0
for xa_, xb_ in MW_X:
    for zi, zc_ in enumerate(MW_Z):
        yaw_ = 0.0 if zi == 0 else np.pi; x0_ = xa_ + 1.2 if zi == 0 else xb_ - 1.2
        for j in range(3):
            ri = (n_ + j) % len(RIDERS)
            PARTS.append((f"ride{n_}_{j}", f"rider{ri}", RIDERS[ri], (x0_, 0.14, zc_), yaw_, {"kind": "drive", "len": xb_ - xa_ - 2.4, "speed": 0.65, "phase": (j + 0.3 * n_) / 3, "half": 0.4, "edge": 0.5}))
        n_ += 1
# 안내 로봇 (하얀 몸통 + 큰 화면 얼굴, 천천히 오가요)
def guide_robot():
    v = Mesh(); W_ = hexcol("#f4f5f3")
    v.cyl((0, 0), 0.42, 0.45, 0.04, 0.32, hexcol("#c9ced3"), seg=16)
    v.cyl((0, 0), 0.4, 0.3, 0.32, 1.05, W_, seg=16)
    v.cyl((0, 0), 0.31, 0.3, 1.05, 1.12, C["sky"], seg=16)
    v.cyl((0, 0), 0.26, 0.2, 1.12, 1.45, W_, seg=14)
    v.box((0.0, 1.45, 0.0), (0.34, 0.5, 0.62), W_, top=W_)
    v.box((0.175, 1.52, 0.0), (0.02, 0.36, 0.52), hexcol("#1f4e9c"))                                  # 화면 얼굴
    for zz in (-0.1, 0.1): v.box((0.19, 1.74, zz), (0.01, 0.07, 0.07), hexcol("#9ff0ff"))
    v.box((0.19, 1.6, 0.0), (0.01, 0.03, 0.14), hexcol("#9ff0ff"))
    v.box((0.32, 0.65, 0.0), (0.1, 0.32, 0.42), hexcol("#202428"))                                   # 앞 화면(가슴)
    return v
ROBOT = guide_robot()
for n_, (x, z, yaw_, L_) in enumerate(((-64.0, 22.2, 0.0, 34.0), (18.0, -51.6, 0.0, 32.0), (40.0, 41.0, np.pi, 26.0))):
    PARTS.append((f"robot{n_}", "robot", ROBOT, (x, 0.0, z), yaw_, {"kind": "cruise", "len": L_, "speed": 0.45, "phase": n_ * 0.6, "steady": 1}))
# 이웃 탑승구의 비행기 (같은 모양을 나눠 써서 파일이 커지지 않아요)
FAR_MESH = [("plane0", PLANES[0]), ("plane1", PLANES[1]), ("landing", PLANES[2]), ("takeoff", UP), ("taxi_plane", TAXI)]
for k, gx in enumerate(FAR_GATES):
    key, mesh_ = FAR_MESH[(k * 2 + 1) % len(FAR_MESH)]
    PARTS.append((f"gate_plane{k}", key, mesh_, (gx, AY, -82.0 - 31.5), -np.pi / 2, {"kind": "still"}))
# 둘째 유도로: 반대쪽으로 달리는 비행기
PARTS.append(("taxi_plane2", "plane0", PLANES[0], (650.0, AY, -215.0), np.pi, {"kind": "drive", "len": 1300.0, "speed": 8.0, "phase": 0.8, "half": 32.0}))

def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
SPOTS = {
    "start": sp(-28.0, 0.0, 37.0),
    "doors": sp(-22.0, 0.0, 33.5),
    "counter": sp(-35.0, 0.0, 2.0),
    "board": sp(-30.0, 0.0, -20.0),
    "parade": sp(-20.0, 0.0, -53.0),
    "window": sp(0.0, 0.0, AZ + 9.5),
    "security": sp(0.0, 0.0, SZ_ + 5.0),
    "robot": sp(34.0, 0.0, -48.0),
    "baggage": sp(45.0, 0.0, IZ0 - 3.5),
    "tower": sp(96.0, 0.0, AZ + 8.0),
}
extras = {"water": -50.0, "minWalkY": -1.0, "spots": SPOTS, "backdrop": "hills", "backdropArc": [3.5, 5.9], "signs": WSIGN,
          "sea": {"rect": [-3000.0, -3000.0, 3000.0, -556.0], "y": AY - 2.4, "color": "#5f8796"},          # 공항을 둘러싼 바다(메운 땅 끝)
          "ground": {"y": AY - 0.02, "color": "#8fa86a",
                     "hole": [[-700.0, 64.0], [700.0, 64.0], [700.0, -560.0], [1999.0, -560.0], [1999.0, -1999.0], [-1999.0, -1999.0], [-1999.0, -560.0], [-700.0, -560.0]]}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "airport-movers.glb"), "airport movers", extras)
print("spots", SPOTS)
