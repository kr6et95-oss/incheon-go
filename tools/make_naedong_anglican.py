"""대한성공회 인천내동교회(1956년 준공, 화강암 벽 + 붉은 기와 지붕)를 코드로 만듭니다. (AI 생성 아님)

사진을 눈으로 보고 따랐습니다: 세로로 창 네 개가 쌓인 앞쪽 탑, 그 위의 팔각 종탑(아치 루버 창, 기와 지붕, 십자가),
양옆으로 내려오는 붉은 기와 처마, 왼쪽의 낮은 날개, 흰 틀의 긴 아치 창, 뒤쪽의 다각형 제단부.
사진에 보이지 않는 부분(전체 길이, 뒤쪽)은 추정입니다. 앞(탑 쪽)이 +z 입니다.
사용: python3 tools/make_naedong_anglican.py assets/naedong-anglican/naedong-anglican.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol
m = Mesh(); rng = np.random.default_rng(3)
ST = [hexcol(c) for c in ("#7d7d77", "#86867f", "#74746e", "#8d8c85", "#6c6c67")]
MORTAR, TILE, TILE2, WHITE, LOUV, DARK, WOOD = hexcol("#5b5b56"), hexcol("#a4573e"), hexcol("#8c4733"), hexcol("#eeeee8"), hexcol("#cfcfc8"), hexcol("#3a3a37"), hexcol("#5a3d2a")
P = lambda x, y, z: np.array([x, y, z], float)

def stonewall(a, b, y0, y1, th=0.5, course=0.62):
    """화강암 블록 벽: 켜마다 색이 조금씩 다른 블록을 쌓습니다."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; yaw = np.arctan2(-d[1], d[0]); k = 0
    for y in np.arange(y0, y1 - 1e-6, course):
        h = min(course, y1 - y); t = 0.0; k += 1; first = 0.55 if k % 2 else 1.1
        while t < L - 1e-6:
            w = min(first if t == 0 else 1.1, L - t); c = a + d * (t + w / 2)
            m.box((c[0], y, c[1]), (w - 0.03, h - 0.03, th), ST[rng.integers(len(ST))], yaw=yaw); t += w
    c = (a + b) / 2; m.box((c[0], y0, c[1]), (L, y1 - y0, th - 0.06), MORTAR, yaw=yaw)

def gable(x0, x1, z0, z1, ye, yr, along="z", over=0.5):
    """붉은 기와 박공지붕. along=용마루 방향."""
    if along == "z":
        xm = (x0 + x1) / 2
        for xa, s in ((x0 - over, 1), (x1 + over, -1)):
            m.quad(P(xa, ye - 0.25, z0 - over), P(xa, ye - 0.25, z1 + over), P(xm, yr, z1 + over), P(xm, yr, z0 - over), TILE)
            for z in np.arange(z0 - over, z1 + over, 0.7):
                m.beam(P(xa, ye - 0.2, z), P(xm, yr + 0.05, z), 0.14, 0.1, TILE2)
        m.beam(P(xm, yr + 0.1, z0 - over), P(xm, yr + 0.1, z1 + over), 0.3, 0.25, TILE2)
        for z in (z0, z1): m.tri(P(x0, ye, z), P(x1, ye, z), P(xm, yr - 0.1, z), ST[1])
    else:
        zm = (z0 + z1) / 2
        for za, s in ((z0 - over, 1), (z1 + over, -1)):
            m.quad(P(x0 - over, ye - 0.25, za), P(x1 + over, ye - 0.25, za), P(x1 + over, yr, zm), P(x0 - over, yr, zm), TILE)
            for x in np.arange(x0 - over, x1 + over, 0.7): m.beam(P(x, ye - 0.2, za), P(x, yr + 0.05, zm), 0.14, 0.1, TILE2)
        m.beam(P(x0 - over, yr + 0.1, zm), P(x1 + over, yr + 0.1, zm), 0.3, 0.25, TILE2)
        for x in (x0, x1): m.tri(P(x, ye, z0), P(x, ye, z1), P(x, yr - 0.1, zm), ST[1])

def archwin(c, yaw, w, y0, h, depth=0.3):
    """흰 틀의 긴 아치 창. c=(x,z) 벽면 위의 점, yaw=벽 방향."""
    co, si = np.cos(yaw), np.sin(yaw); nx, nz = si, co
    cx, cz = c[0] + nx * depth, c[1] + nz * depth
    m.box((cx, y0, cz), (w, h, 0.12), hexcol("#93a7b5"), yaw=yaw)
    m.cyl((cx, cz), w / 2, w / 2, y0 + h - 0.01, y0 + h, WHITE, seg=4, cap=False)
    for k in range(7):                                             # 반원 머리
        a0, a1 = np.pi * k / 7, np.pi * (k + 1) / 7
        q = lambda a, r: P(cx + co * r * np.cos(a), y0 + h + r * np.sin(a), cz - si * r * np.cos(a))
        m.tri(q(a0, w / 2), q(a1, w / 2), P(cx, y0 + h, cz), hexcol("#93a7b5")); m.beam(q(a0, w / 2 + 0.08), q(a1, w / 2 + 0.08), 0.16, 0.16, WHITE)
    for s in (-w / 2, 0, w / 2): m.box((cx + co * s, y0, cz - si * s), (0.12, h, 0.16), WHITE, yaw=yaw)
    for y in (y0, y0 + h * 0.5, y0 + h): m.box((cx, y - 0.06, cz), (w + 0.2, 0.12, 0.18), WHITE, yaw=yaw)
    m.box((cx, y0 - 1.0, cz), (w + 0.2, 1.0, 0.14), WHITE, yaw=yaw)
    for s in np.linspace(-w / 2 + 0.15, w / 2 - 0.15, 5): m.box((cx + co * s, y0 - 1.0, cz - si * s), (0.07, 1.0, 0.18), LOUV, yaw=yaw)

# ── 본당 (z: 앞 +8 → 뒤 -12) ───────────────────────────────────────────
NW, ZF, ZB, EH, RH = 4.6, 6.0, -12.0, 6.8, 10.0
stonewall((-NW, ZF), (-NW, ZB), 0, EH); stonewall((NW, ZB), (NW, ZF), 0, EH)
stonewall((-NW, ZF), (NW, ZF), 0, EH); stonewall((-NW, ZB), (NW, ZB), 0, EH)
gable(-NW, NW, ZB, ZF, EH, RH, along="z")
for z in (-9.0, -5.0, -1.0, 3.0):
    archwin((-NW, z), -np.pi / 2, 1.3, 2.4, 2.6); archwin((NW, z), np.pi / 2, 1.3, 2.4, 2.6)
# 뒤쪽 다각형 제단부
AP = [(-NW, ZB), (-3.2, ZB - 3.0), (0, ZB - 4.2), (3.2, ZB - 3.0), (NW, ZB)]
for a, b in zip(AP[:-1], AP[1:]): stonewall(b, a, 0, EH - 0.6, th=0.45)
top = P(0, RH - 0.8, ZB)
for a, b in zip(AP[:-1], AP[1:]): m.tri(P(a[0] * 1.08, EH - 0.7, a[1] - 0.3), P(b[0] * 1.08, EH - 0.7, b[1] - 0.3), top, TILE)
for (a, b) in zip(AP[:-1], AP[1:]):
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); yaw = np.arctan2(-(b[1] - a[1]), b[0] - a[0]) + np.pi
    archwin(c, yaw, 1.1, 2.6, 2.2, depth=0.28)
# 양옆 날개 (앞쪽이 낮은 날개 — 사진 왼쪽에 보이는 부분)
for s in (-1, 1):
    x0, x1 = (s * NW, s * (NW + 4.2)) if s > 0 else (s * (NW + 4.2), s * NW)
    stonewall((x0, 4.0), (x1, 4.0), 0, 4.4); stonewall((x0, -1.5), (x1, -1.5), 0, 4.4)
    xe = s * (NW + 4.2); stonewall((xe, -1.5), (xe, 4.0), 0, 4.4)
    m.quad(P(xe + s * 0.5, 4.2, -2.0), P(xe + s * 0.5, 4.2, 4.5), P(s * NW, 6.4, 4.5), P(s * NW, 6.4, -2.0), TILE)
    for z in np.arange(-2.0, 4.6, 0.7): m.beam(P(xe + s * 0.5, 4.25, z), P(s * NW, 6.45, z), 0.14, 0.1, TILE2)
m.box((-NW - 2.1, 1.3, 4.3), (1.5, 1.0, 0.12), hexcol("#d8d2b8"))                      # 머릿돌 명판

# ── 앞쪽 탑: 세 면으로 꺾인 돌 탑 + 팔각 종탑 ─────────────────────────
TW, TZ, TH = 3.3, ZF + 3.6, 11.2
F = [(-NW + 0.4, ZF), (-TW, TZ - 1.4), (-1.9, TZ), (1.9, TZ), (TW, TZ - 1.4), (NW - 0.4, ZF)]
for a, b in zip(F[:-1], F[1:]): stonewall(a, b, 0, TH, th=0.5)
lo = [P(x, TH, z) for x, z in F]; c = P(0, TH, ZF + 1.5)
for a, b in zip(lo[:-1], lo[1:]): m.tri(c, a, b, MORTAR)
for k in range(4):                                                                     # 세로로 쌓인 창 네 개
    y = 2.6 + k * 1.95; m.box((0, y, TZ + 0.27), (1.05, 1.6, 0.1), hexcol("#dfe7ea")); m.box((0, y - 0.08, TZ + 0.3), (1.25, 0.1, 0.14), WHITE); m.box((0, y + 1.6, TZ + 0.3), (1.25, 0.1, 0.14), WHITE)
    for s in np.linspace(-0.52, 0.52, 5): m.box((s, y, TZ + 0.32), (0.07, 1.6, 0.1), WHITE)
m.box((0, 0, TZ + 0.28), (1.5, 2.2, 0.1), WOOD)                                        # 문
for s in (-1, 1):                                                                      # 탑 옆으로 내려오는 처마
    m.quad(P(s * TW, 9.9, ZF - 0.2), P(s * TW, 9.9, ZF + 0.9), P(s * (NW + 0.6), 6.5, ZF + 0.9), P(s * (NW + 0.6), 6.5, ZF - 0.2), TILE)
    m.beam(P(s * TW, 9.75, ZF + 0.9), P(s * (NW + 0.6), 6.35, ZF + 0.9), 0.3, 0.3, DARK)
# 팔각 종탑
BC, BR = (0, ZF + 1.3), 2.75
m.cyl(BC, BR + 0.25, BR + 0.25, TH, TH + 0.3, MORTAR, seg=8)
for j in range(8):
    a0, a1 = np.pi / 8 + j * np.pi / 4, np.pi / 8 + (j + 1) * np.pi / 4
    p0, p1 = (BC[0] + BR * np.cos(a0), BC[1] + BR * np.sin(a0)), (BC[0] + BR * np.cos(a1), BC[1] + BR * np.sin(a1))
    stonewall(p1, p0, TH + 0.3, TH + 4.6, th=0.4)
    mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); am = (a0 + a1) / 2; yaw = np.pi / 2 - am
    ox, oz = np.cos(am) * 0.24, np.sin(am) * 0.24
    m.box((mid[0] + ox, TH + 2.0, mid[1] + oz), (0.95, 1.5, 0.08), WHITE, yaw=yaw)
    m.cyl((mid[0] + ox, mid[1] + oz), 0.0, 0.0, TH + 3.5, TH + 3.5, WHITE, seg=3, cap=False)
    co, si = np.cos(yaw), np.sin(yaw)
    for k in range(6):
        b0, b1 = np.pi * k / 6, np.pi * (k + 1) / 6
        q = lambda b: P(mid[0] + ox + co * 0.475 * np.cos(b), TH + 3.5 + 0.475 * np.sin(b), mid[1] + oz - si * 0.475 * np.cos(b))
        m.tri(q(b0), q(b1), P(mid[0] + ox, TH + 3.5, mid[1] + oz), WHITE)
    for y in np.arange(TH + 2.1, TH + 3.6, 0.22): m.box((mid[0] + ox * 1.15, y, mid[1] + oz * 1.15), (0.85, 0.06, 0.06), LOUV, yaw=yaw)
    m.box((p0[0], TH + 0.3, p0[1]), (0.5, 4.3, 0.5), ST[3], yaw=np.pi / 2 - a0)        # 모서리 기둥
m.cyl(BC, BR + 0.55, BR + 0.55, TH + 4.6, TH + 4.9, DARK, seg=8)                       # 처마
m.cyl(BC, BR + 0.7, 0.25, TH + 4.9, TH + 6.3, TILE, seg=8, top=TILE2)                  # 기와 지붕
m.box((0, TH + 6.3, BC[1]), (0.14, 1.9, 0.14), DARK); m.box((0, TH + 7.5, BC[1]), (1.1, 0.14, 0.14), DARK)   # 십자가

# ── 주변 꾸미기 (2026-12-03 추가): 사람, 나무, 벤치 등 ─────────────────────
from glbkit import ground, blob, tree as _tree, ribbon, smooth_path, mix
_rng2 = np.random.default_rng(99)
def person(x, z, col, y=0.0):
    m.cyl((x, z), 0.3, 0.26, y, y + 1.15, hexcol(col), seg=6); blob(m, x, y + 1.5, z, 0.28, hexcol("#f1c9a5"), seg=5)
def bench(x, z, yaw=0.0):
    m.box((x, 0.4, z), (1.8, 0.08, 0.5), hexcol("#a07a55"), yaw=yaw); m.box((x, 0, z), (1.6, 0.4, 0.35), hexcol("#3b4148"), yaw=yaw)
PCOL = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
def _c(x, z, t):
    if -2 < x < 2 and z > 6: return hexcol("#d3c7ae")
    return mix(mix(hexcol("#7fae58"), hexcol("#6c9c4b"), 0.5 + 0.5 * np.sin(x * 0.5 + z * 0.3)), hexcol("#8d9a6a"), max(0, t - 0.8) / 0.2)
ground(m, lambda th: 22 + 2 * np.sin(3 * th + 1) + 1.5 * np.sin(5 * th), hexcol("#7fae58"), hexcol("#8d9a6a"), rings=7, seg=48, colfun=_c, y=-0.04, drop=0.3)
ribbon(m, [(0, 7), (0, 21)], 2.6, 0.0, hexcol("#d3c7ae"))
for x, z, k in [(-10, 8, "round"), (10, 9, "cherry"), (-12, -6, "dark"), (11, -8, "round"), (-9, -16, "korpine"), (9, -17, "dark"), (-15, 14, "korpine"), (14, 15, "round")]:
    _tree(m, x, z, _rng2, kind=k, h=_rng2.uniform(6, 8.5))
for x, z, c in [(-5, 13, "#e2574c"), (5, 13, "#f3c64b"), (-7, 3, "#9a6cc8")]:
    m.cyl((x, z), 1.8, 1.6, 0, 0.35, hexcol(c), seg=10)
for k in range(24):                                                # 낮은 돌담
    a = 2 * np.pi * k / 24
    if abs(a - np.pi / 2) < 0.18: continue
    r = 20.5 + 1.2 * np.sin(3 * a + 1); a2 = a + 2 * np.pi / 24; r2 = 20.5 + 1.2 * np.sin(3 * a2 + 1)
    m.beam((r * np.cos(a), 0.4, r * np.sin(a)), (r2 * np.cos(a2), 0.4, r2 * np.sin(a2)), 0.6, 0.9, hexcol("#8d8c85"))
bench(-4, 17, 0); bench(4, 17, 0); person(-1, 15, PCOL[0]); person(1.3, 11, PCOL[1]); person(-4, 17.3, PCOL[4], y=0.1)
m.save(sys.argv[1] if len(sys.argv) > 1 else "naedong-anglican.glb", "naedong-anglican")
