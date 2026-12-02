"""영종대교를 코드로 만듭니다. (AI 생성 아님)

알려진 특징을 따랐습니다: 위층은 자동차, 아래층은 자동차와 공항철도가 다니는 2층 다리이고,
가운데 550m(125 + 300 + 125)는 주탑 2개에 케이블을 건 현수교(자정식)입니다. 주탑 높이 약 107m.
다리 방향과 길이(약 3.3km)는 OpenStreetMap 의 철도 다리 선에 맞췄고, 현수교 구간은 그 한가운데에 두었습니다(위치 어림).
사용: python3 tools/make_yeongjong_bridge.py assets/yeongjong-bridge/yeongjong-bridge.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); AXIS = np.array([-0.922, -0.3875]); SIDE = np.array([0.3875, -0.922])   # (동, 북)
HALF = 1638.0; DECK_W = 35.0; Y_TOP, Y_LOW = 38.0, 27.0; TOWER_S, TOWER_H = 150.0, 107.0
STEEL, STEEL2, ROAD, PIER, CABLE, TOWER = hexcol("#8fa1ad"), hexcol("#778a97"), hexcol("#4d5358"), hexcol("#c9ccc9"), hexcol("#e8ecee"), hexcol("#dfe3e4")
def W(s, t, y):
    e, n = AXIS * s + SIDE * t; return np.array([e, y, -n])
def deck_y(s): return -4.0 * (s / HALF) ** 2
STEP = 40.0; ss = np.arange(-HALF, HALF + 1, STEP)
for a, b in zip(ss[:-1], ss[1:]):
    ya, yb = deck_y(a), deck_y(b); h = DECK_W / 2
    for y, col in ((Y_TOP, ROAD), (Y_LOW, STEEL2)):                      # 위층·아래층 바닥
        m.quad(W(a, -h, y + ya), W(a, h, y + ya), W(b, h, y + yb), W(b, -h, y + yb), col)
    m.quad(W(a, -2.5, Y_TOP + ya + 0.3), W(a, 2.5, Y_TOP + ya + 0.3), W(b, 2.5, Y_TOP + yb + 0.3), W(b, -2.5, Y_TOP + yb + 0.3), hexcol("#e9e4c8"))  # 중앙선
    for t in (-h, h):                                                    # 옆면 트러스
        m.beam(W(a, t, Y_TOP + ya), W(b, t, Y_TOP + yb), 1.6, 1.8, STEEL); m.beam(W(a, t, Y_LOW + ya), W(b, t, Y_LOW + yb), 1.6, 1.8, STEEL)
        mid = (a + b) / 2; ym = deck_y(mid)
        m.beam(W(a, t, Y_LOW + ya), W(mid, t, Y_TOP + ym), 1.0, 1.0, STEEL2); m.beam(W(mid, t, Y_TOP + ym), W(b, t, Y_LOW + yb), 1.0, 1.0, STEEL2)
for s in np.arange(-HALF + 60, HALF, 120.0):                             # 교각
    if abs(abs(s) - TOWER_S) < 50: continue
    y = Y_LOW + deck_y(s) - 1.5
    for t in (-10, 10): m.beam(W(s, t, -3), W(s, t, y), 5, 5, PIER)
    m.beam(W(s, -15, y - 2), W(s, 15, y - 2), 6, 4, PIER)
# 주탑: 위로 갈수록 안쪽으로 기우는 두 기둥 + 가로보
for s in (-TOWER_S, TOWER_S):
    for sg in (-1, 1):
        m.beam(W(s, sg * 21, -3), W(s, sg * 16, 60), 7, 7, TOWER); m.beam(W(s, sg * 16, 60), W(s, sg * 4.5, TOWER_H), 6, 6, TOWER)
    m.beam(W(s, -17, 22), W(s, 17, 22), 5, 5, TOWER); m.beam(W(s, -15.5, 62), W(s, 15.5, 62), 5, 4, TOWER); m.beam(W(s, -5, TOWER_H - 2), W(s, 5, TOWER_H - 2), 6, 4, TOWER)
# 주케이블(양쪽 2줄, 포물선)과 행어
def cable_y(s):
    if abs(s) <= TOWER_S: return 52.0 + (TOWER_H - 2 - 52.0) * (s / TOWER_S) ** 2
    u = (abs(s) - TOWER_S) / 125.0; return (TOWER_H - 2) + (Y_TOP + 1 - (TOWER_H - 2)) * (1 - (1 - u) ** 2)
def cable_t(s):                                                           # 탑 꼭대기에선 안쪽, 상판에선 바깥쪽 (3차원 케이블)
    y = cable_y(s); return 4.5 + (DECK_W / 2 - 4.5) * (TOWER_H - 2 - y) / (TOWER_H - 2 - Y_TOP)
cs = np.linspace(-TOWER_S - 125, TOWER_S + 125, 56)
for sg in (-1, 1):
    for a, b in zip(cs[:-1], cs[1:]):
        m.beam(W(a, sg * cable_t(a), cable_y(a)), W(b, sg * cable_t(b), cable_y(b)), 1.6, 1.6, CABLE)
    for s in cs[1:-1:2]:
        if cable_y(s) - Y_TOP > 3: m.beam(W(s, sg * cable_t(s), cable_y(s)), W(s, sg * DECK_W / 2, Y_TOP + deck_y(s)), 0.5, 0.5, CABLE)
m.save(sys.argv[1] if len(sys.argv) > 1 else "yeongjong-bridge.glb", "yeongjong-bridge")
