"""동인천역 민자역사(1989년 준공, 옛 인천백화점 건물)를 코드로 만듭니다. (AI 생성 아님)

북광장 쪽 사진을 눈으로 보고 따랐습니다: 타일 줄눈이 있는 베이지색 본관, 앞으로 나온 주황 덩어리와 주황 띠,
오른쪽 1층 필로티 기둥, 철제 비상계단, 옥상의 회색 루버 탑과 역 이름판,
왼쪽의 돌 마감 건물 + 초록 유리벽 + 나뭇잎 모양 큰 캐노피.
남광장 쪽은 넓은 계단과 파란 기둥 캐노피로 단순하게 만들었습니다(참고 사진 없음).
평면 크기(약 84 x 41 m + 남쪽 돌출부)는 지도 건물 윤곽에 맞췄고 높이 등은 어림값입니다. 앞(북광장 쪽)이 +z 입니다.
사용: python3 tools/make_dongincheon_station.py assets/dongincheon-station/dongincheon-station.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh()
BEIGE, JOINT, PARAPET = hexcol("#d8bd84"), hexcol("#c2a770"), hexcol("#cdb47e")
ORANGE, ORANGE2 = hexcol("#d2944a"), hexcol("#b97a35")
STONE, STONE2, GLASS, GLASS2, MULL = hexcol("#b9b3a8"), hexcol("#a39d92"), hexcol("#6fa79a"), hexcol("#4f8a80"), hexcol("#dfe6e2")
GREY, DARK, STEEL, BLUE, WHITE, PAVE = hexcol("#8f918e"), hexcol("#33383c"), hexcol("#9aa0a3"), hexcol("#2a63c2"), hexcol("#f1f1ee"), hexcol("#bdb9ae")
ZF, ZB, H = 20.5, -20.5, 25.5

# ── 본관 ──────────────────────────────────────────────────────────────
m.box((7.5, 5.2, 0), (67, H - 5.2, 41), BEIGE, top=GREY)
m.box((7.5, 0, -1.5), (67, 5.2, 38), STONE2)                                           # 1층(안쪽으로 들어감)
m.box((7.5, H, 0), (67.4, 1.0, 41.4), PARAPET, top=GREY); m.box((7.5, H + 0.6, 0), (65.8, 0.5, 39.8), GREY)
for y in np.arange(7.2, H, 2.0):                                                       # 타일 가로 줄눈 (앞·뒤·오른쪽)
    m.box((7.5, y, ZF + 0.03), (67, 0.07, 0.06), JOINT); m.box((7.5, y, ZB - 0.03), (67, 0.07, 0.06), JOINT)
    m.box((41.03, y, 0), (0.06, 0.07, 41), JOINT)
for x in np.arange(-24, 41, 4.0):                                                      # 세로 줄눈
    m.box((x, 5.2, ZF + 0.03), (0.07, H - 5.2, 0.06), JOINT); m.box((x, 5.2, ZB - 0.03), (0.07, H - 5.2, 0.06), JOINT)
for z in np.arange(-18, 20, 4.0): m.box((41.03, 5.2, z), (0.06, H - 5.2, 0.07), JOINT)
m.box((20, 4.4, ZF + 0.9), (42, 1.5, 2.0), ORANGE, top=ORANGE2)                        # 오른쪽 주황 띠(처마)
for x in np.arange(3, 41, 5.4):                                                        # 필로티 기둥
    m.box((x, 0, ZF - 0.2), (1.1, 4.4, 1.1), STONE)
m.box((21, 0.2, ZF - 2.6), (38, 4.0, 0.3), DARK)
# 앞으로 나온 주황 덩어리
m.box((-7, 0, ZF + 1.6), (16, 22.0, 3.4), ORANGE, top=ORANGE2)
m.box((-7, 0, ZF + 3.35), (12, 3.6, 0.2), DARK)
m.box((-15.05, 4.4, ZF + 0.9), (0.3, 1.5, 2.0), ORANGE2)
# 철제 비상계단 (주황 덩어리 왼쪽 위)
for y in np.arange(10.5, 24.0, 2.7):
    m.box((-17.0, y, ZF + 1.0), (3.0, 0.15, 2.0), STEEL)
    m.beam((-18.4, y, ZF + 0.2), (-15.6, y + 2.7, ZF + 1.8), 0.12, 0.3, STEEL)
for sx in (-18.5, -15.5):
    for sz in (ZF + 0.1, ZF + 1.95): m.beam((sx, 9.5, sz), (sx, 24.2, sz), 0.14, 0.14, STEEL)
# 옥상: 회색 루버 탑, 역 이름판, 설비
m.box((-17, H + 1.0, -4), (15, 8.5, 12), GREY, top=DARK)
for k in range(9):
    m.box((-17, H + 1.9 + k * 0.85, 2.05), (13.6, 0.5, 0.15), DARK); m.box((-24.55, H + 1.9 + k * 0.85, -4), (0.15, 0.5, 10.6), DARK)
for x in np.arange(-23, -10.5, 2.3): m.box((x, H + 1.5, 2.1), (0.2, 7.6, 0.2), WHITE)
m.box((4, H + 1.0, ZF - 1.2), (3.6, 1.6, 0.5), DARK); m.box((4, H + 1.35, ZF - 0.93), (3.0, 0.9, 0.06), WHITE)
m.box((30, H + 1.0, -8), (6, 2.4, 5), GREY); m.box((18, H + 1.0, -12), (4, 1.6, 4), STEEL)

# ── 왼쪽 유리 건물 + 나뭇잎 캐노피 ────────────────────────────────────
m.box((-33.5, 0, 6), (15, 14.0, 34), STONE, top=GREY)
m.box((-33.5, 0, 22.0), (15.6, 3.2, 2.0), STONE2)                                      # 1층 출입구부
m.box((-33.5, 0.2, 23.05), (9, 2.7, 0.15), DARK)
m.box((-32.5, 3.2, 23.3), (13.0, 9.2, 0.5), GLASS)                                     # 초록 유리벽
for y in np.arange(3.2, 12.5, 1.15): m.box((-32.5, y, 23.6), (13.0, 0.09, 0.1), MULL)
for x in np.arange(-39, -25.9, 1.3): m.box((x, 3.2, 23.6), (0.09, 9.2, 0.1), MULL)
m.box((-33.5, 3.2, 23.1), (1.0, 9.2, 0.1), GLASS2)
# 캐노피: 나뭇잎(양 끝이 뾰족한) 모양, 앞쪽이 살짝 들림
CX, CZ, A, B = -32.0, 19.5, 17.5, 7.5
def leaf(t, s):   # t: -1..1 (긴 쪽), s: -1/+1 (앞·뒤 가장자리)
    w = B * (1 - t * t) ** 0.8; x = CX + A * t; z = CZ + s * w
    return np.array([x, 15.2 + 0.28 * (z - CZ) + 0.6 * (1 - t * t), z])
T = np.linspace(-1, 1, 25)
for a, b in zip(T[:-1], T[1:]):
    for dy, col in ((0.0, DARK), (0.45, hexcol("#585e62"))):
        up = np.array([0, dy, 0])
        m.quad(leaf(a, -1) + up, leaf(a, 1) + up, leaf(b, 1) + up, leaf(b, -1) + up, col)
    m.quad(leaf(a, 1), leaf(b, 1), leaf(b, 1) + [0, 0.45, 0], leaf(a, 1) + [0, 0.45, 0], STEEL)
    m.quad(leaf(a, -1), leaf(b, -1), leaf(b, -1) + [0, 0.45, 0], leaf(a, -1) + [0, 0.45, 0], STEEL)
for t in T[2:-2:2]: m.beam(leaf(t, -1) + [0, 0.5, 0], leaf(t, 1) + [0, 0.5, 0], 0.18, 0.12, STEEL)   # 갈빗대
for x in (-38, -27): m.beam((x, 14.0, 17), (x, 15.6, 18), 0.4, 0.4, STEEL)
m.box((-33.0, 12.6, 24.0), (6.4, 2.2, 0.5), DARK); m.box((-33.0, 13.0, 24.28), (5.4, 1.3, 0.06), WHITE)   # 역 이름판

# ── 남광장 쪽: 돌출부, 넓은 계단, 파란 기둥 캐노피 ────────────────────
m.box((-3, 0, -26.2), (50, 5.2, 11.5), STONE, top=PAVE)
m.box((-3, 5.2, ZB - 0.2), (30, 4.0, 0.3), DARK)                                       # 2층 출입구
for x in np.arange(-16, 11, 4.4): m.box((x, 5.2, ZB - 0.4), (0.25, 4.0, 0.2), MULL)
for k in range(13):                                                                    # 넓은 계단
    m.box((-3, 0, -32.0 - 0.45 * (12 - k) - 0.22), (32, 0.4 * (k + 1), 0.46), PAVE if k % 2 else hexcol("#aeaa9f"))
m.box((-3, 9.4, -27.5), (40, 0.6, 12), BLUE, top=hexcol("#d7dde2"))                    # 캐노피
for x in (-21, -11, 5, 15):
    m.box((x, 5.2, -31.6), (0.8, 4.2, 0.8), BLUE)
m.box((-3, 10.4, -32.9), (8, 1.8, 0.4), DARK); m.box((-3, 10.75, -33.12), (7, 1.1, 0.06), WHITE)
for y in (12.5, 17.0, 21.5):                                                           # 남쪽 벽 창 띠
    m.box((7.5, y, ZB - 0.06), (56, 1.4, 0.1), DARK)
m.save(sys.argv[1] if len(sys.argv) > 1 else "dongincheon-station.glb", "dongincheon-station")
