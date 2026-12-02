"""월미전망대(월미산 꼭대기의 둥근 유리 전망대, 높이 약 23m)를 코드로 만듭니다. (AI 생성 아님)

실제 모습의 큰 특징만 따랐습니다: 둥근 유리 몸통, 바깥을 감아 오르는 경사로, 위로 갈수록 넓어지는 전망층과 지붕.
치수는 사진을 보고 어림한 값입니다.
사용: python3 tools/make_wolmi_observatory.py assets/wolmi-observatory/wolmi-observatory.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); GLASS, GLASS2, STEEL, WHITE, DECK = hexcol("#7fc4d6"), hexcol("#5aa7bd"), hexcol("#e9eef0"), hexcol("#f7f8f8"), hexcol("#c9d1d4")
R, H = 6.5, 23.0
m.cyl((0, 0), 11.5, 11.0, -1.0, 0.5, hexcol("#b9b3a6"), seg=32, top=hexcol("#d8d2c4"))            # 바닥 광장
m.cyl((0, 0), R, R, 0.5, 15.5, GLASS, seg=32)                                                      # 유리 몸통
for k in range(16):                                                                                 # 세로 창틀
    a = 2 * np.pi * k / 16; m.box(((R + 0.05) * np.cos(a), 0.5, (R + 0.05) * np.sin(a)), (0.25, 15.0, 0.25), STEEL, yaw=-a)
for y in (5.5, 10.5):                                                                               # 층 띠
    m.cyl((0, 0), R + 0.15, R + 0.15, y, y + 0.5, WHITE, seg=32, cap=False)
# 바깥을 감아 오르는 경사로 (한 바퀴 반)
N = 60; RR = R + 2.6
for j in range(N):
    a0, a1 = 3 * np.pi * j / N, 3 * np.pi * (j + 1) / N; y0, y1 = 0.6 + 14.4 * j / N, 0.6 + 14.4 * (j + 1) / N
    A = np.array([RR * np.cos(a0), y0, RR * np.sin(a0)]); B = np.array([RR * np.cos(a1), y1, RR * np.sin(a1)])
    Ai = np.array([R * np.cos(a0), y0, R * np.sin(a0)]); Bi = np.array([R * np.cos(a1), y1, R * np.sin(a1)])
    m.quad(Ai, A, B, Bi, DECK); m.beam(A + [0, 1.1, 0], B + [0, 1.1, 0], 0.12, 0.12, WHITE)
    if j % 4 == 0: m.beam(A, A + [0, 1.1, 0], 0.1, 0.1, WHITE); m.beam(A - [0, y0 - 0.5, 0], A, 0.22, 0.22, STEEL)
# 넓어지는 전망층과 지붕
m.cyl((0, 0), R + 0.3, R + 3.4, 15.5, 16.3, WHITE, seg=32)
m.cyl((0, 0), R + 3.0, R + 3.0, 16.3, 19.6, GLASS2, seg=32)
for k in range(24):
    a = 2 * np.pi * k / 24; m.box(((R + 3.05) * np.cos(a), 16.3, (R + 3.05) * np.sin(a)), (0.2, 3.3, 0.2), STEEL, yaw=-a)
m.cyl((0, 0), R + 4.4, R + 3.6, 19.6, 20.2, WHITE, seg=32)
m.cyl((0, 0), R + 3.6, 1.2, 20.2, 22.2, hexcol("#dfe5e7"), seg=32, top=WHITE)
m.cyl((0, 0), 0.25, 0.1, 22.2, H + 3.0, STEEL, seg=8)
m.save(sys.argv[1] if len(sys.argv) > 1 else "wolmi-observatory.glb", "wolmi-observatory")
