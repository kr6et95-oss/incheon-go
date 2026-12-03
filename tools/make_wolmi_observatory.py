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

# ── 주변 꾸미기 (2026-12-03 추가): 사람, 나무, 벤치 등 ─────────────────────
from glbkit import ground, blob, tree as _tree, ribbon, smooth_path, mix
_rng2 = np.random.default_rng(99)
def person(x, z, col, y=0.0):
    m.cyl((x, z), 0.3, 0.26, y, y + 1.15, hexcol(col), seg=6); blob(m, x, y + 1.5, z, 0.28, hexcol("#f1c9a5"), seg=5)
def bench(x, z, yaw=0.0):
    m.box((x, 0.4, z), (1.8, 0.08, 0.5), hexcol("#a07a55"), yaw=yaw); m.box((x, 0, z), (1.6, 0.4, 0.35), hexcol("#3b4148"), yaw=yaw)
PCOL = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
def _h(x, z):
    r = np.hypot(x, z); return 0.0 if r < 12 else -min(4.0, ((r - 12) / 20) ** 1.5 * 4)
def _c(x, z, t):
    r = np.hypot(x, z)
    if r < 12.5: return hexcol("#d8d2c4")
    return mix(mix(hexcol("#6f9e4c"), hexcol("#8fbb63"), 0.5 + 0.5 * np.sin(x * 0.3 + z * 0.4)), hexcol("#8d9a6a"), max(0, t - 0.8) / 0.2)
ground(m, lambda th: 34 + 3 * np.sin(3 * th + 1) + 2 * np.sin(7 * th), hexcol("#7fae58"), hexcol("#8d9a6a"), rings=10, seg=56, hfun=_h, colfun=_c, y=-0.05, drop=0.6)
ribbon(m, smooth_path([(0, 11.5), (4, 18), (12, 22), (18, 30)], n=16), 2.4, 0.02, hexcol("#d8cfb8"), hfun=_h)
_sp = []
while len(_sp) < 26:
    a = _rng2.uniform(0, 2 * np.pi); r = _rng2.uniform(15, 31); x, z = r * np.cos(a), r * np.sin(a)
    if any(np.hypot(x - p, z - q) < 4.5 for p, q in _sp) or (abs(np.arctan2(z, x) - 1.2) < 0.25 and r < 26): continue
    _sp.append((x, z)); _tree(m, x, z, _rng2, kind=_rng2.choice(["korpine", "round", "dark", "cherry"]), y0=_h(x, z) - 0.1)
for a in np.linspace(0, 2 * np.pi, 7)[:-1]: bench(10.5 * np.cos(a + 0.3), 10.5 * np.sin(a + 0.3), -(a + 0.3) + np.pi / 2)
for k in range(8):
    a = _rng2.uniform(0, 2 * np.pi); r = _rng2.uniform(8, 11); person(r * np.cos(a), r * np.sin(a), PCOL[k], y=0.5)
m.save(sys.argv[1] if len(sys.argv) > 1 else "wolmi-observatory.glb", "wolmi-observatory")
