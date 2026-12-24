"""소래포구 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진을 보고 모양을 맞춘 어림 모형이에요(실제 거리·크기와 다를 수 있어요).
- 바다와 이어진 갯골(가운데 물길, 양쪽 갯벌, 돌 호안)과 물 위에 뜬 부잔교·건널다리
- 소래철교: 콘크리트 교각 위 좁은 다리, 붉은 난간, 바닥에 남은 협궤 철길
- 북쪽: 소래역사관과 수인선 협궤 증기기관차·객차, 파란 지붕 어시장(좌판·꽃게·상인), 노점, 화물차
- 남쪽(월곶 쪽): 횟집 거리(수족관·차양·간판)
- 동쪽: 소래습지생태공원 — 네모난 염전, 소금 더미, 소금창고, 팔각 나무 풍차 3개, 갈대·칠면초
움직이는 것(sorae-movers.glb): 매어 둔 고깃배(출렁), 물길을 오가는 배 2척, 갈매기(날갯짓), 풍어기, 풍차 날개.
좌표: x = 동쪽(물길 방향), z = 남쪽, 미터. 물높이 WY.
사용: python make_walk_sorae.py ../assets/walk/sorae.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, mix, save_parts, tagged, tree_mark, bush_mark
from figures import standing_person, seated_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR, HAIR_STYLES
import walkkit as WK
from walkkit import (add_walkers, car, Rand, shade, tint, ground_rect, skirt, railing, tree, reeds, lamp, bench, crowd_person, buoy, tire,
                     crab_trap, net_pile, water_wheel, water_wheel_frame, salt_cart, fishing_boat, gull_body, gull_wing, windmill_tower, windmill_sails, track,
                     steam_loco, passenger_car, market_stall, fish, crab, basin, truck, place, scaled, cloth_flag, blob, street_row, soft_quad)

rnd = Rand(7)
m = Mesh()
PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

# ── 모양 다듬기 도구 (이 장면 전용, 2026-12-12) ─────────────────────────────
# 저장할 때 위치 눈금이 약 1.5 cm 라서, 겹치는 얇은 판은 3 cm 이상 띄우고 테두리는 4 cm 이상 두께로 만들어요.
drng = np.random.default_rng(1234)                 # 꾸밈 전용 난수 (장면의 rnd 순서를 건드리지 않게 따로 써요)
def dr_u(a, b): return float(drng.uniform(a, b))
def P3(R, u, v, y): px, pz = R(u, v); return np.array([px, y, pz])

def cbox(mm, c, size, col, yaw=0.0, e=0.05, top=None, bottom=False):
    """모서리를 비스듬히 깎은 상자 (세로 모서리 4개 + 윗모서리). 날 선 판 대신 테두리에 빛이 맺혀요."""
    cx, y0, cz = c; w, h, d = size; R = frame(cx, cz, yaw)
    e = max(0.0, min(e, w / 4, d / 4, h / 2))
    if e < 0.02: mm.box(c, size, col, yaw=yaw, top=top); return
    def ring(a, b, k): return [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]
    lo = [P3(R, u, v, y0) for u, v in ring(w / 2, d / 2, e)]
    mid = [P3(R, u, v, y0 + h - e) for u, v in ring(w / 2, d / 2, e)]
    hi = [P3(R, u, v, y0 + h) for u, v in ring(w / 2 - e, d / 2 - e, e)]
    tc = top if top is not None else col
    for j in range(8):
        k = (j + 1) % 8
        mm.quad(lo[j], lo[k], mid[k], mid[j], col); mm.quad(mid[j], mid[k], hi[k], hi[j], col)
    c1 = P3(R, 0, 0, y0 + h)
    for j in range(8): mm.tri(c1, hi[j], hi[(j + 1) % 8], tc)
    if bottom:
        c0 = P3(R, 0, 0, y0)
        for j in range(8): mm.tri(c0, lo[(j + 1) % 8], lo[j], col)

def panel(mm, R, u, v, y, w, h, t, col, yaw, e=0.03):
    """앞(로컬 -v 또는 +v)을 보는 세로 판: 가운데 (u, v), 아래 y, 가로 w, 높이 h, 두께 t."""
    px, pz = R(u, v); cbox(mm, (px, y, pz), (w, h, t), col, yaw=yaw, e=e, bottom=True)

def border(mm, R, u, v, y, w, h, b, t, col, yaw, front=1):
    """세로 판 둘레 테두리 (가운데 (u, v), 아래 y, 바깥 크기 w×h, 띠 폭 b, 두께 t, 앞 = 로컬 front·v 쪽).
    뒤는 벽·판에 붙어 안 보이니 앞면 고리·안쪽 턱·바깥 옆면만 그려요."""
    vf, vb = v + front * t / 2, v - front * t / 2
    def Q(uu, yy, vv): return P3(R, uu, vv, yy)
    o = [(u - w / 2, y), (u + w / 2, y), (u + w / 2, y + h), (u - w / 2, y + h)]
    i = [(u - w / 2 + b, y + b), (u + w / 2 - b, y + b), (u + w / 2 - b, y + h - b), (u - w / 2 + b, y + h - b)]
    for k in range(4):
        k2 = (k + 1) % 4
        mm.quad(Q(*o[k], vf), Q(*o[k2], vf), Q(*i[k2], vf), Q(*i[k], vf), col)
        mm.quad(Q(*i[k], vf), Q(*i[k2], vf), Q(*i[k2], vb), Q(*i[k], vb), shade(col, 0.12))
        mm.quad(Q(*o[k], vf), Q(*o[k2], vf), Q(*o[k2], vb), Q(*o[k], vb), col)

def ring_lathe(mm, x, z, prof, col, seg=16, cols=None):
    """lathe 와 같지만 매끈하게 보이도록 칸을 넉넉히 (둥근 통·대야·전등갓)."""
    lathe(mm, x, z, prof, col, seg=seg, cols=cols)

def lamp2(x, z, y=None):
    """바닷가 산책로 가로등: 둥근 받침, 가늘어지는 기둥(마디 띠 하나), 꼭대기 등롱(유리·갓)."""
    y = LAND if y is None else y; dark, glow = hexcol("#3b4148"), hexcol("#fff2b0")
    m.cyl((x, z), 0.17, 0.12, y, y + 0.45, dark, seg=10)
    m.cyl((x, z), 0.08, 0.06, y + 0.45, y + 3.4, dark, seg=10, cap=False)
    m.cyl((x, z), 0.1, 0.1, y + 2.9, y + 2.98, hexcol("#5a636c"), seg=10, cap=False)
    ring_lathe(m, x, z, [(0.06, y + 3.38), (0.15, y + 3.48), (0.2, y + 3.66), (0.17, y + 3.9)], glow, seg=10, cols=[dark, glow, glow])
    ring_lathe(m, x, z, [(0.17, y + 3.9), (0.3, y + 3.96), (0.04, y + 4.18)], dark, seg=10)

def bench2(x, z, yaw, y=None):
    """나무 벤치: 둥근 모서리 앉음판 3쪽 + 등판 2쪽, 무쇠 옆 다리(팔걸이)."""
    y = LAND if y is None else y; R = frame(x, z, yaw); wood, iron = hexcol("#a07a55"), hexcol("#3b4148")
    for k, v in enumerate((-0.15, 0.0, 0.15)):
        px, pz = R(0, v + 0.02); cbox(m, (px, y + 0.42, pz), (1.8, 0.05, 0.13), wood if k != 1 else shade(wood, 0.06), yaw=yaw, e=0.02, bottom=True)
    for k, yy in enumerate((0.55, 0.72)):
        px, pz = R(0, -0.25 - k * 0.03); cbox(m, (px, y + yy, pz), (1.8, 0.11, 0.045), wood, yaw=yaw, e=0.015, bottom=True)
    for u in (-0.75, 0.75):
        a, b = P3(R, u, 0.2, y), P3(R, u, 0.1, y + 0.42); m.beam(a, b, 0.06, 0.06, iron)
        a, b = P3(R, u, -0.2, y), P3(R, u, -0.25, y + 0.85); m.beam(a, b, 0.06, 0.06, iron)
        a, b = P3(R, u, -0.22, y + 0.4), P3(R, u, 0.22, y + 0.4); m.beam(a, b, 0.06, 0.05, iron)
        a, b = P3(R, u, -0.24, y + 0.62), P3(R, u, 0.22, y + 0.62); m.beam(a, b, 0.05, 0.05, iron)
        a, b = P3(R, u, 0.22, y + 0.62), P3(R, u, 0.2, y + 0.4); m.beam(a, b, 0.05, 0.05, iron)

# 간판 글씨 (획 = 네모 막대, ㅇ = 막대 고리). 글자 칸 0~1, 왼쪽 아래가 원점.
_S1 = [(0.5, 0.97, 0.15, 0.55), (0.45, 0.8, 0.85, 0.55)]                       # 위 ㅅ
_O_ = [(0.5, 0.45, 0.5, 0.25), (0.05, 0.22, 0.95, 0.22)]                       # 아래 ㅗ
_AH = [(0.74, 0.98, 0.74, 0.02), (0.74, 0.52, 0.98, 0.52)]                     # ㅏ (긴)
GLYPH = {
    "소": _S1 + _O_,
    "래": [(0.06, 0.9, 0.48, 0.9), (0.48, 0.9, 0.48, 0.55), (0.06, 0.55, 0.48, 0.55), (0.06, 0.55, 0.06, 0.12), (0.06, 0.12, 0.5, 0.12),
          (0.68, 0.98, 0.68, 0.02), (0.9, 0.98, 0.9, 0.02), (0.68, 0.55, 0.9, 0.55)],
    "포": [(0.12, 0.94, 0.88, 0.94), (0.33, 0.94, 0.33, 0.6), (0.67, 0.94, 0.67, 0.6), (0.08, 0.6, 0.92, 0.6), (0.5, 0.48, 0.5, 0.25), (0.05, 0.22, 0.95, 0.22)],
    "구": [(0.12, 0.92, 0.85, 0.92), (0.85, 0.92, 0.85, 0.58), (0.05, 0.46, 0.95, 0.46), (0.5, 0.46, 0.5, 0.04)],
    "종": [(0.16, 0.97, 0.84, 0.97), (0.5, 0.9, 0.2, 0.68), (0.5, 0.86, 0.8, 0.68), (0.5, 0.62, 0.5, 0.5), (0.05, 0.48, 0.95, 0.48), ("o", 0.5, 0.21, 0.16)],
    "합": [(0.3, 0.99, 0.3, 0.93), (0.1, 0.9, 0.52, 0.9), ("o", 0.31, 0.7, 0.12), (0.76, 0.98, 0.76, 0.45), (0.76, 0.72, 0.94, 0.72),
          (0.2, 0.4, 0.2, 0.04), (0.8, 0.4, 0.8, 0.04), (0.2, 0.22, 0.8, 0.22), (0.2, 0.04, 0.8, 0.04)],
    "어": [("o", 0.3, 0.52, 0.22), (0.85, 0.98, 0.85, 0.02), (0.58, 0.52, 0.85, 0.52)],
    "시": [(0.38, 0.92, 0.08, 0.12), (0.3, 0.6, 0.62, 0.12), (0.86, 0.98, 0.86, 0.02)],
    "장": [(0.04, 0.95, 0.6, 0.95), (0.32, 0.88, 0.06, 0.6), (0.32, 0.82, 0.58, 0.6), (0.76, 0.98, 0.76, 0.4), (0.76, 0.7, 0.99, 0.7), ("o", 0.42, 0.2, 0.16)],
    "수": [(0.5, 0.97, 0.15, 0.52), (0.45, 0.78, 0.85, 0.52), (0.05, 0.42, 0.95, 0.42), (0.5, 0.42, 0.5, 0.03)],
    "산": [(0.3, 0.97, 0.06, 0.48), (0.26, 0.76, 0.52, 0.48), (0.72, 0.98, 0.72, 0.38), (0.72, 0.68, 0.98, 0.68), (0.14, 0.36, 0.14, 0.06), (0.14, 0.06, 0.88, 0.06)],
    "회": [(0.38, 0.99, 0.38, 0.92), (0.15, 0.89, 0.62, 0.89), ("o", 0.38, 0.64, 0.14), (0.38, 0.47, 0.38, 0.3), (0.05, 0.26, 0.72, 0.26), (0.9, 0.98, 0.9, 0.02)],
    "센": [(0.3, 0.95, 0.08, 0.5), (0.26, 0.78, 0.5, 0.5), (0.72, 0.98, 0.72, 0.38), (0.92, 0.98, 0.92, 0.38), (0.55, 0.68, 0.72, 0.68),
          (0.12, 0.38, 0.12, 0.06), (0.12, 0.06, 0.9, 0.06)],
    "터": [(0.08, 0.92, 0.58, 0.92), (0.08, 0.92, 0.08, 0.12), (0.08, 0.52, 0.55, 0.52), (0.08, 0.12, 0.6, 0.12), (0.88, 0.98, 0.88, 0.02), (0.65, 0.55, 0.88, 0.55)],
    "바": [(0.1, 0.92, 0.1, 0.1), (0.52, 0.92, 0.52, 0.1), (0.1, 0.55, 0.52, 0.55), (0.1, 0.1, 0.52, 0.1)] + _AH,
    "다": [(0.08, 0.88, 0.58, 0.88), (0.08, 0.88, 0.08, 0.14), (0.08, 0.14, 0.6, 0.14)] + _AH,
    "역": [("o", 0.3, 0.7, 0.19), (0.85, 0.98, 0.85, 0.42), (0.6, 0.82, 0.85, 0.82), (0.6, 0.6, 0.85, 0.6), (0.12, 0.3, 0.86, 0.3), (0.86, 0.3, 0.86, 0.02)],
    "사": [(0.4, 0.92, 0.08, 0.12), (0.32, 0.58, 0.62, 0.12)] + _AH,
    "관": [(0.08, 0.95, 0.5, 0.95), (0.5, 0.95, 0.5, 0.68), (0.3, 0.62, 0.3, 0.5), (0.04, 0.48, 0.62, 0.48), (0.78, 0.98, 0.78, 0.36), (0.78, 0.66, 0.94, 0.66),
          (0.12, 0.34, 0.12, 0.05), (0.12, 0.05, 0.9, 0.05)],
    "게": [(0.06, 0.92, 0.5, 0.92), (0.5, 0.92, 0.5, 0.1), (0.72, 0.98, 0.72, 0.02), (0.92, 0.98, 0.92, 0.02), (0.55, 0.55, 0.72, 0.55)],
    "새": [(0.32, 0.92, 0.06, 0.12), (0.26, 0.58, 0.5, 0.12), (0.68, 0.98, 0.68, 0.02), (0.9, 0.98, 0.9, 0.02), (0.68, 0.55, 0.9, 0.55)],
    "우": [("o", 0.5, 0.74, 0.2), (0.05, 0.42, 0.95, 0.42), (0.5, 0.42, 0.5, 0.03)],
}
def stroke_bar(tm, a, b, depth, w, col):
    """글씨 획 하나: 앞(+z)과 긴 옆면 두 개만 있는 납작한 막대 (뒷면은 간판에 붙고, 끝면은 이웃 획에 가려져요)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d)
    if L < 1e-6: return
    d /= L; nrm = np.array([-d[1], d[0], 0.0]) * w / 2; zf, zb = np.array([0, 0, depth / 2]), np.array([0, 0, -depth / 2])
    A = [a - nrm, b - nrm, b + nrm, a + nrm]
    tm.quad(*(p + zf for p in A), col)
    for k in (0, 2):
        p, q = A[k], A[(k + 1) % 4]; tm.quad(p + zf, p + zb, q + zb, q + zf, col)
def text_mesh(text, size, col, stroke=0.13, depth=0.06, ring_n=12):
    """글자 줄 메시 (+x 로 늘어섬, 앞 = +z, 글자 아래 y = 0). (메시, 전체 폭) 을 돌려줘요. 빈칸은 반 칸."""
    tm = Mesh(); w = stroke * size; ox = 0.0
    for ch in text:
        if ch == " ": ox += size * 0.55; continue
        for s in GLYPH[ch]:
            if s[0] == "o":
                _, cx, cy, r = s
                for j in range(ring_n):
                    a0, a1 = 2 * np.pi * j / ring_n, 2 * np.pi * (j + 1) / ring_n
                    rr = r * size * (1 + np.tan(np.pi / ring_n) ** 2) ** 0.5 * 0.98
                    a0 -= 0.12 * np.pi / ring_n; a1 += 0.12 * np.pi / ring_n
                    stroke_bar(tm, (ox + cx * size + rr * np.cos(a0), cy * size + rr * np.sin(a0) * 1.05, 0),
                               (ox + cx * size + rr * np.cos(a1), cy * size + rr * np.sin(a1) * 1.05, 0), depth, w, col)
            else:
                x0, y0, x1, y1 = s; dd = np.array([x1 - x0, y1 - y0]); dd /= np.linalg.norm(dd); e = dd * stroke * 0.5
                stroke_bar(tm, (ox + (x0 - e[0]) * size, (y0 - e[1]) * size, 0), (ox + (x1 + e[0]) * size, (y1 + e[1]) * size, 0), depth, w, col)
        ox += size * 1.16
    return tm, ox - size * 0.16

def sign_text(mm, text, R, u, v, y, size, col, yaw, **kw):
    """글자 줄을 (u, v) 가운데, 아래 y 에 세워요. yaw 쪽(로컬 +z)을 봐요."""
    tm, W = text_mesh(text, size, col, **kw)
    tm.p = [np.asarray(p, float) - np.array([W / 2, 0, 0]) for p in tm.p]
    px, pz = R(u, v); place(mm, tm, px, y, pz, yaw)

WY = -1.0                     # 물높이
X0, X1, ZN, ZS = -200.0, 240.0, -75.0, 60.0
ZNE = -96.0                   # 동쪽(염전) 북쪽 끝
LAND = 0.1
def zc(x): return 5.0 * np.sin(x / 110.0)          # 갯골 가운데 줄
HW, MUD, QUAY = 15.0, 20.0, 23.0                   # 물 · 갯벌 · 호안 끝 (가운데에서 떨어진 거리)
XA, XB = -460.0, 500.0                             # 물길은 모형 밖까지 이어져요 (바다·습지 쪽)
XS = np.arange(XA, XB + 0.01, 4.0)
C = {k: hexcol(v) for k, v in dict(
    deep="#4b88a1", water="#5793a9", mud="#6f604f", mud2="#7b6b58", mudwet="#5e5244", stone="#9a958a", stone2="#8b867c",
    coping="#c9c3b6", pave="#c7bca6", pave2="#bcb19b", asphalt="#7d8085", line="#f2f0ea", plaza="#c2b8a5", plaza2="#b7ad99",
    grass="#8cb865", grass2="#7fac5a", earth="#b9a67e", dike="#a89470", brine="#9cc0cc", rail="#2e64a8", red="#b8322a",
    concrete="#b8b5ad", concrete2="#a8a59d", plank="#8a6a4c", plank2="#7a5c40", float="#2b4f7a", reed="#c9b46a",
    chil="#b23a3a", chil2="#8f2f3a").items()}

def strip(fa, fb, y, col, col2=None, xa=X0, xb=X1, nz=1, ya=None, yb=None, into=None):
    """x 를 따라 z = fa(x) ~ fb(x) 사이 띠. nz 칸으로 나눠요 (col2 가 있으면 부드럽게 섞음). ya/yb 로 양쪽 높이를 따로 줄 수 있어요."""
    xs = XS[(XS >= xa - 1e-6) & (XS <= xb + 1e-6)]
    if xs[0] > xa + 1e-6: xs = np.insert(xs, 0, xa)
    if xs[-1] < xb - 1e-6: xs = np.append(xs, xb)
    y0 = y if ya is None else ya; y1 = y if yb is None else yb
    for i in range(len(xs) - 1):
        xA, xB = xs[i], xs[i + 1]
        for j in range(nz):
            t0, t1 = j / nz, (j + 1) / nz
            zA0, zA1 = fa(xA) + (fb(xA) - fa(xA)) * t0, fa(xA) + (fb(xA) - fa(xA)) * t1
            zB0, zB1 = fa(xB) + (fb(xB) - fa(xB)) * t0, fa(xB) + (fb(xB) - fa(xB)) * t1
            yy0, yy1 = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
            Q = ((xA, yy0, zA0), (xB, yy0, zB0), (xB, yy1, zB1), (xA, yy1, zA1))
            o = m if into is None else into
            if col2 is None: o.quad(*Q, col)
            else: soft_quad(o, *Q, col, col2, 2.0)                 # 바둑판 대신 부드러운 얼룩
N = lambda off: (lambda x: zc(x) - off)            # 북쪽 (가운데에서 off)
S = lambda off: (lambda x: zc(x) + off)            # 남쪽
K = lambda z: (lambda x: z)                        # 고정 z

# ── 갯골: 물 · 갯벌 · 돌 호안 ─────────────────────────────────────────
BANK = Mesh(); PARTS.append(("bank", "bank", BANK, (0, 0, 0), 0.0, None))         # 난간 밖 돌 비탈·갯벌: 보이기만 하고 걷지는 못해요(움직이는 것들 파일에 담겨 걸을 곳 지도에서 빠져요)
strip(N(8), S(8), WY, C["deep"], xa=XA, xb=XB)
for s, F in ((-1, N), (1, S)):
    strip(F(8), F(HW + 1), WY, C["water"], xa=XA, xb=XB)
    strip(F(HW), F(MUD), None, C["mud"], C["mud2"], ya=WY - 0.05, yb=-0.62, nz=2, xa=XA, xb=XB, into=BANK)
    strip(F(MUD), F(QUAY), None, C["stone"], C["stone2"], ya=-0.62, yb=LAND, nz=3, xa=XA, xb=XB, into=BANK)
    strip(F(QUAY), F(QUAY + 0.5), LAND + 0.18, C["coping"], xa=XA, xb=XB)    # 갓돌
    strip(F(QUAY), F(QUAY), None, C["coping"], ya=LAND, yb=LAND + 0.18, xa=XA, xb=XB)  # 갓돌 옆면
CHILC = [hexcol(c) for c in ("#8f2f45", "#a63c4a", "#7a2a3e", "#b5524f", "#93485a")]
_cr = np.random.default_rng(77)
def chilmyeoncho(mm, x, y, z, r):
    """칠면초 무더기: 한 뼘 남짓한 붉은 줄기가 빽빽이 서요(갯벌 위쪽과 습지에서 자라는 소금기 식물)."""
    for _ in range(int(26 * r)):
        a, d = _cr.uniform(0, 6.283), r * np.sqrt(_cr.uniform(0, 1)); bx, bz = x + np.cos(a) * d, z + np.sin(a) * d * .7; h = _cr.uniform(.12, .27) * (1.15 - .4 * d / r); w = h * .30; c = CHILC[_cr.integers(0, 5)]; q = _cr.uniform(0, 3.14); ux, uz = np.cos(q) * w, np.sin(q) * w; lx, lz = _cr.uniform(-.04, .04), _cr.uniform(-.04, .04)
        for sx, sz in ((ux, uz), (-uz, ux)):                                # 밑은 넓고 끝은 가늘게 모이는 줄기 셋(네모난 색종이처럼 보이지 않게)
            for o_, f_ in ((-.7, .72), (0, 1.), (.7, .84)):
                p_, q_, t_ = (bx + sx * (o_ - .34), y, bz + sz * (o_ - .34)), (bx + sx * (o_ + .34), y, bz + sz * (o_ + .34)), (bx + sx * o_ * 1.7 + lx, y + h * f_, bz + sz * o_ * 1.7 + lz); mm.tri(p_, q_, t_, c); mm.tri(q_, p_, t_, c)
# 갯벌 위 칠면초(붉은 풀) 무더기
for _ in range(70):
    x = rnd.u(X0 + 5, X1 - 5); s = rnd.pick([-1, 1]); off = rnd.u(HW + 0.6, MUD - 0.8)
    z = zc(x) + s * off; y = WY - 0.05 + (off - HW) / (MUD - HW) * 0.43 + 0.02
    if x > 60 and off > HW + 2.2: chilmyeoncho(m, x, y - .03, z, rnd.u(.7, 1.6))
for _ in range(26):                                                          # 갯벌에 꽂힌 말뚝
    x = rnd.u(X0 + 5, X1 - 5); s = rnd.pick([-1, 1]); z = zc(x) + s * rnd.u(HW - 0.5, MUD - 1)
    m.cyl((x, z), 0.12, 0.1, WY - 0.3, WY + rnd.u(0.8, 1.6), hexcol("#5a4a3a"), seg=6)

# 물길 끝 단면 막기 (안개 속 멀리)
for x in (XA, XB):
    prof = [(zc(x) - QUAY - 0.5, LAND), (zc(x) - QUAY, LAND), (zc(x) - MUD, -0.62), (zc(x) - HW, WY - 0.05)]
    prof2 = [(zc(x) + HW, WY - 0.05), (zc(x) + MUD, -0.62), (zc(x) + QUAY, LAND), (zc(x) + QUAY + 0.5, LAND)]
    for pr in (prof, prof2):
        for (za, ya), (zb, yb) in zip(pr[:-1], pr[1:]):
            m.quad((x, ya, za), (x, yb, zb), (x, WY - 0.05, zb), (x, WY - 0.05, za), C["stone2"])

# ── 북쪽 땅: 산책로 · 도로 · 광장 (서쪽~철교 너머 105m) ───────────────────────
XE = 105.0
# 찻길은 모형 밖 멀리까지 이어져요(차가 먼 곳에서 자연스럽게 사라지게)
strip(N(QUAY + 0.5), N(31), LAND, C["pave"], C["pave2"], xa=XA, xb=XB, nz=2)
strip(N(31), N(39), LAND, C["asphalt"], xa=XA, xb=XB)
strip(N(39), N(42), LAND, C["pave"], C["pave2"], xa=XA, xb=X0)
strip(N(39), N(42), LAND, C["pave"], C["pave2"], xa=X1, xb=XB)
strip(N(39), K(ZN), LAND, C["plaza"], C["plaza2"], xa=X0, xb=XE, nz=8)
for x in np.arange(XA + 2, XB - 2, 6.0):                                     # 도로 가운데 선
    m.box((x, LAND, zc(x) - 35), (3.0, 0.02, 0.15), C["line"], yaw=-np.arctan(5 / 110 * np.cos(x / 110)))
# 도로 가 경계석
for off in (31, 39):
    strip(N(off - 0.12), N(off + 0.12), LAND + 0.12, C["coping"], xa=XA, xb=XB)

# ── 남쪽 땅: 산책로 · 횟집 거리 · 공원 · 갈대밭 ───────────────────────────
strip(S(QUAY + 0.5), S(31), LAND, C["pave"], C["pave2"], xa=XA, xb=XB, nz=2)
# 모형 밖 길가: 서쪽은 논현동(북)·월곶(남) 상가 건물, 동쪽은 소래습지(갈대밭)
TH = lambda x: -np.arctan(5.0 / 110.0 * np.cos(x / 110.0))
street_row(m, rnd, lambda t: (t, zc(t) - 43.5), XA + 10, X0 - 6, TH, floors=(2, 6), gap=(0.0, 3.0))
street_row(m, rnd, lambda t: (t, zc(t) + 33.5), XA + 10, X0 - 6, lambda t: TH(t) + np.pi, floors=(2, 5), gap=(0.0, 4.0))
for x in np.arange(XA + 20, X0 - 8, 26.0):
    lamp(m, x, zc(x) - 24.6, y=LAND); lamp(m, x + 13, zc(x + 13) + 24.6, y=LAND)
for x in np.arange(X1 + 6, XB - 6, 5.0):
    for v in (-1, 1):
        if rnd.chance(0.7): reeds(m, x + rnd.u(-2, 2), zc(x) + (rnd.u(33, 50) if v > 0 else -rnd.u(43.5, 62)), rnd, n=rnd.i(5) + 6, y=LAND - 0.02, h=rnd.u(1.1, 1.7))
strip(S(31), K(ZS), LAND, C["plaza"], C["plaza2"], xa=X0, xb=30, nz=7)
strip(S(31), K(ZS), LAND, C["grass"], C["grass2"], xa=30, xb=XE, nz=6)
strip(S(31), K(ZS), LAND, C["earth"], xa=XE, xb=X1, nz=6)

# ── 동쪽 북쪽 땅: 소래염전 (네모 염전 · 둑 · 소금창고 · 풍차) ───────────────────
# 찻길 건너: 인도, 나무·갈대 띠, 낮은 나무 울타리(입구만 열림) 뒤로 염전이 있어요
DZ = -21.0                                                                   # 염전을 찻길에서 물린 거리
strip(N(39), N(42), LAND, C["pave"], C["pave2"], xa=XE, xb=X1, nz=1)
strip(N(42), K(-27.0 + DZ), LAND, C["grass"], C["grass2"], xa=XE, xb=X1, nz=3)
ENT = 150.0                                                                  # 염전 들어가는 길
ground_rect(m, ENT - 1.6, ENT + 1.6, -27.0 + DZ, zc(ENT) - 42.0, LAND + 0.01, C["earth"])
for xa_, xb_ in ((XE + 1, ENT - 2.2), (ENT + 2.2, X1 - 1)):
    pts = [(x, zc(x) - 47.0) for x in np.arange(xa_, xb_ + 0.01, 2.5)]
    railing(m, pts, LAND, 0.9, hexcol("#7a5c40"), post=2.5, w=0.09, bars=2)
for v in (-1, 1): m.box((ENT + v * 2.2, LAND, zc(ENT) - 47.0), (0.3, 1.6, 0.3), hexcol("#6b4f37"))
for v in (-1, 1): m.box((ENT - 4.6 + v * 1.1, LAND, zc(ENT) - 46.2), (0.14, 2.0, 0.14), hexcol("#6b4f37"))
m.box((ENT - 4.6, LAND + 1.0, zc(ENT) - 46.12), (2.5, 1.0, 0.1), hexcol("#4e6b3a"), top=hexcol("#6b4f37"))   # 생태공원 안내판
for k in range(3): m.box((ENT - 5.4 + k * 0.8, LAND + 1.55 - k * 0.0, zc(ENT) - 46.05), (0.55, 0.1, 0.03), hexcol("#f2efe6"))
for x in np.arange(XE + 6, X1 - 4, 13.0):                                       # 길가 나무
    if abs(x - ENT) < 6: continue
    tree(m, x, zc(x) - 44.5, rnd, y=LAND)
for _ in range(50):
    x = rnd.u(XE + 2, X1 - 2)
    if abs(x - ENT) < 4: continue
    reeds(m, x, zc(x) - rnd.u(43.2, 46.4), rnd, n=rnd.i(4) + 4, y=LAND, h=rnd.u(0.9, 1.4))
PX = np.linspace(108, 236, 11); PZ = np.array([-55.0, -45.5, -36.0, -27.0]) + DZ
DK = 0.7                                                                     # 둑 반폭
ground_rect(m, XE, PX[0] - 0 + DK, PZ[0], PZ[-1], LAND, C["dike"])
ground_rect(m, PX[-1] - DK, X1, PZ[0], PZ[-1], LAND, C["dike"])
for i in range(len(PX) - 1):
    xa, xb = PX[i] + DK, PX[i + 1] - DK
    if i < len(PX) - 2: ground_rect(m, xb, PX[i + 1] + DK, PZ[0], PZ[-1], LAND, C["dike"])
    for j in range(len(PZ) - 1):
        za, zb = PZ[j] + (0 if j == 0 else DK), PZ[j + 1] - (0 if j == len(PZ) - 2 else DK)
        if j > 0: ground_rect(m, xa, xb, PZ[j] - DK, PZ[j] + DK, LAND, C["dike"])
        salty = (i + j) % 3 == 0
        if salty:                                                            # 결정지: 검은 타일 바닥에 얕은 물, 하얀 소금 알갱이
            ground_rect(m, xa, xb, za, zb, -0.05, tagged(hexcol("#4a565c"), 125), tagged(hexcol("#414c52"), 125), step=1.0)
            for _ in range(36):
                cx, cz = rnd.u(xa + 0.3, xb - 0.3), rnd.u(za + 0.3, zb - 0.3); e = rnd.u(0.08, 0.2)
                m.box((cx, -0.05, cz), (e, 0.03, e * rnd.u(0.6, 1.4)), hexcol("#f4f4f0"), yaw=rnd.u(0, 3))
        else:                                                                # 증발지: 바닷물이 마르는 흙바닥
            ground_rect(m, xa, xb, za, zb, -0.05, tagged(hexcol("#938671"), 111), tagged(hexcol("#7d7362"), 111), step=2.0)
        for a, b in (((xa, za), (xb, za)), ((xb, za), (xb, zb)), ((xb, zb), (xa, zb)), ((xa, zb), (xa, za))):
            skirt(m, [a, b], LAND, -0.05, hexcol("#7e6c52"))
        if salty:                                                            # 모아 놓은 소금 더미
            for k in range(rnd.i(3) + 2):
                sx, sz = rnd.u(xa + 1.5, xb - 1.5), rnd.u(za + 1.2, zb - 1.2); r = rnd.u(0.5, 0.9)
                lathe(m, sx, sz, [(r, -0.05), (r * 0.7, -0.05 + r * 0.45), (0.05, -0.05 + r * 0.8)], hexcol("#f6f6f2"), seg=10)
ground_rect(m, XE, X1, ZNE, PZ[0], LAND, C["grass"], C["grass2"], step=5.0)
ground_rect(m, PX[0] - DK, PX[-1] + DK, PZ[-1], PZ[-1] + 1.2, LAND, C["dike"])   # 염전 앞 둑길
strip(K(-55.0 + DZ), K(-58.0 + DZ), LAND + 0.01, C["earth"], xa=XE, xb=X1)  # 풍차 길

def salt_shed(x, z, L=18.0, D=8.0):
    """소금창고: 비바람에 바랜 검은 나무 판자벽, 낮고 긴 박공지붕, 작은 문."""
    wood, wood2, roof = tagged(hexcol("#5a4a3d"), 116), tagged(hexcol("#6a584a"), 116), tagged(hexcol("#4b4f55"), 116)      # 세로 판자는 모형으로 있으니 무늬는 그리지 않아요(벽돌 줄눈이 조각조각 나오던 것)
    m.box((x, LAND, z), (L, 3.0, D), wood)
    for k in range(int(L / 0.45)):                                           # 세로 판자 줄
        u = -L / 2 + 0.2 + k * 0.45
        for v in (-1, 1): m.box((x + u, LAND, z + v * (D / 2 + 0.02)), (0.2, 3.0, 0.04), wood2 if k % 2 else tagged(shade(wood, 0.1), 116))
    for v in (-1, 1):
        m.quad((x - L / 2 - 0.4, LAND + 3.0, z + v * (D / 2 + 0.6)), (x + L / 2 + 0.4, LAND + 3.0, z + v * (D / 2 + 0.6)),
               (x + L / 2 + 0.4, LAND + 5.0, z), (x - L / 2 - 0.4, LAND + 5.0, z), roof)
    for u in (-1, 1):                                                        # 박공 벽
        m.tri((x + u * L / 2, LAND + 3.0, z - D / 2), (x + u * L / 2, LAND + 3.0, z + D / 2), (x + u * L / 2, LAND + 4.9, z), wood2)
    ov = 0.4; zr = D / 2 + 0.6
    for v in (-1, 1):                                                        # 함석 골 (경사를 따라)
        for u in np.arange(-L / 2 - ov + 0.3, L / 2 + ov - 0.1, 0.6):
            for sd in (-1, 1):
                m.quad((x + u + sd * 0.07, LAND + 3.0, z + v * zr), (x + u, LAND + 3.04, z + v * (zr + 0.02)), (x + u, LAND + 5.04, z + v * 0.02), (x + u + sd * 0.07, LAND + 5.0, z), shade(roof, 0.12))
    m.beam((x - L / 2 - ov, LAND + 5.02, z), (x + L / 2 + ov, LAND + 5.02, z), 0.32, 0.14, hexcol("#3b3f45"))       # 용마루
    for v in (-1, 1):
        m.beam((x - L / 2 - ov, LAND + 2.95, z + v * (zr + 0.02)), (x + L / 2 + ov, LAND + 2.95, z + v * (zr + 0.02)), 0.08, 0.16, hexcol("#3a2e25"))  # 처마 판
        for u in (-1, 1):                                                    # 박공 널
            m.beam((x + u * (L / 2 + ov - 0.04), LAND + 2.95, z + v * (zr + 0.02)), (x + u * (L / 2 + ov - 0.04), LAND + 5.0, z), 0.08, 0.2, hexcol("#3a2e25"))
    m.box((x, LAND, z), (L + 0.12, 0.35, D + 0.12), hexcol("#7d7a74"))      # 시멘트 굽
    for su in (-1, 1):
        for sv in (-1, 1): m.box((x + su * (L / 2 - 0.05), LAND + 0.35, z + sv * (D / 2 - 0.05)), (0.22, 2.65, 0.22), hexcol("#3a2e25"))
    m.beam((x - L / 2, LAND + 2.85, z + D / 2 + 0.06), (x + L / 2, LAND + 2.85, z + D / 2 + 0.06), 0.12, 0.08, hexcol("#3a2e25"))
    for dx in (-3, 4):                                                       # 미닫이 나무 문: 문틀 + 엇댄 띠 + 레일
        m.box((x + dx, LAND, z + D / 2 + 0.05), (1.6, 2.2, 0.06), hexcol("#3a2e25"))
        Rd = frame(x + dx, z + D / 2 + 0.08, 0.0)
        border(m, Rd, 0, 0.0, LAND, 1.8, 2.35, 0.1, 0.08, hexcol("#6e5a48"), 0.0, front=1)
        m.beam((x + dx - 0.7, LAND + 0.3, z + D / 2 + 0.11), (x + dx + 0.7, LAND + 1.9, z + D / 2 + 0.11), 0.1, 0.04, hexcol("#6e5a48"))
        for yy in (0.3, 1.9): m.box((x + dx, LAND + yy - 0.05, z + D / 2 + 0.1), (1.5, 0.1, 0.04), hexcol("#6e5a48"))
        m.box((x + dx, LAND + 2.36, z + D / 2 + 0.1), (2.6, 0.06, 0.08), hexcol("#2b2b2b"))
    for u in (-1, 1):                                                        # 박공 환기창
        m.box((x + u * (L / 2 + 0.03), LAND + 3.4, z), (0.06, 0.7, 1.2), hexcol("#2b2622"))
        for yy in (3.5, 3.7, 3.9): m.box((x + u * (L / 2 + 0.07), LAND + yy, z), (0.04, 0.06, 1.2), hexcol("#6e5a48"))
    for k in range(4):                                                       # 소금 가마니 / 수레
        cbox(m, (x - 7 + k * 0.9, LAND, z + D / 2 + 0.9 + (k % 2) * 0.08), (0.8, 0.42 + 0.05 * (k % 3), 0.6), tint(hexcol("#e2dbc8"), 0.1 * (k % 2)), yaw=0.08 * (k - 1.5), e=0.12)
        if k < 2: cbox(m, (x - 6.55 + k * 0.9, LAND + 0.46, z + D / 2 + 0.95), (0.78, 0.36, 0.58), hexcol("#e9e3d2"), yaw=0.15 - 0.2 * k, e=0.12)
    m.box((x + 6.5, LAND + 0.4, z + D / 2 + 1.4), (1.6, 0.35, 0.9), hexcol("#7a5c40"))
    for v in (-1, 1): m.cyl((x + 6.0, z + D / 2 + 1.4 + v * 0.5), 0.35, 0.35, LAND + 0.35, LAND + 0.38, hexcol("#2a2a2a"), seg=10)
salt_shed(150, -67 + DZ); salt_shed(198, -67 + DZ)

WINDMILLS = [(125.0, -66.0 + DZ), (174.0, -66.5 + DZ), (222.0, -66.0 + DZ)]
SAIL = build(windmill_sails, 6.0)
for k, (x, z) in enumerate(WINDMILLS):
    windmill_tower(m, x, LAND, z, -np.pi / 2, h=9.0)
    hub = (x, LAND + 7.9, z + 2.6)
    m.beam((x, hub[1], z + 0.8), hub, 0.3, 0.3, hexcol("#3a2a20"))
    PARTS.append((f"sail{k}", "sail", SAIL, hub, -np.pi / 2, {"kind": "spin", "speed": 0.5 + 0.12 * k, "phase": k * 0.7}))

# 염전 일꾼 (대파로 소금을 모으는 사람)
def salt_worker(x, z, yaw):
    standing_person(m, x, -0.05, z, yaw, hexcol("#e9e5d8"), hexcol("#4a4e69"), skin=SKIN[2], hair=HAIR[0], pose=0,
                    sleeve="long", boots=hexcol("#2f2f35"), cap=hexcol("#f2efe6"))
    R = frame(x, z, yaw)
    a, b = R(0.45, 0.2), R(1.6, 0.0); m.beam((a[0], 0.9, a[1]), (b[0], -0.02, b[1]), 0.05, 0.05, hexcol("#8a6a4c"))
    c1, c2 = R(1.6, -0.5), R(1.6, 0.5); m.beam((c1[0], 0.0, c1[1]), (c2[0], 0.0, c2[1]), 0.08, 0.12, hexcol("#8a6a4c"))
salt_worker(140, -40.5 + DZ, 0.4); salt_worker(185, -31 + DZ, 2.6); salt_worker(208, -50 + DZ, -0.8)
# 나무 수차(돌아가요)와 그 위에서 날개를 밟는 사람, 둑 위 소금 수레
WHEEL = build(water_wheel)
for k, (x, z) in enumerate(((PX[3] + 5.0, PZ[1]), (PX[7] + 4.0, PZ[2]))):
    water_wheel_frame(m, x, LAND, z, 0.0)
    PARTS.append((f"wheel{k}", "wheel", WHEEL, (x, LAND + 1.32, z), 0.0, {"kind": "spin", "speed": -0.9, "phase": k}))
    standing_person(m, x, LAND + 2.32, z - 0.3, np.pi / 2, hexcol("#e9e5d8"), hexcol("#4a4e69"), skin=SKIN[1], hair=HAIR[0], pose=0,
                    sleeve="long", cap=hexcol("#f2efe6"))
for x, z, yaw, full in ((PX[2], -50.0 + DZ, np.pi / 2, True), (PX[5], -31.5 + DZ, -np.pi / 2, True), (PX[8] + 3.0, PZ[1], 0.2, False)):
    salt_cart(m, x, LAND, z, yaw, full)

# 갈대 · 칠면초 (동쪽)
BOARDS = [((XE + 6, zc(XE + 6) + 33), (160, 44)), ((160, 44), (225, 40))]
def on_boards(x, z, r):
    for (xa, za), (xb, zb) in BOARDS:
        d = np.array([xb - xa, zb - za]); t = np.clip(((x - xa) * d[0] + (z - za) * d[1]) / (d @ d), 0, 1)
        if np.hypot(x - xa - d[0] * t, z - za - d[1] * t) < r: return True
    return False
for _ in range(120):
    x = rnd.u(XE + 2, X1 - 2)
    if rnd.chance(0.5):
        z = rnd.u(zc(x) + 32, ZS - 2)
    else:
        z = rnd.u(ZNE + 2, -59 + DZ)
        if any(np.hypot(x - a, z - b) < 4.5 for a, b in WINDMILLS) or any(abs(x - sx) < 11 and abs(z - (-67 + DZ)) < 6 for sx in (150, 198)): continue
    if on_boards(x, z, 2.1): continue                                                       # 데크 길을 뚫고 자라지 않게
    reeds(m, x, z, rnd, n=rnd.i(5) + 6, y=LAND, h=rnd.u(1.1, 1.7))
for _ in range(70):
    x = rnd.u(XE + 2, X1 - 2); z = rnd.u(zc(x) + 31, ZS - 2)
    if not on_boards(x, z, 2.3): chilmyeoncho(m, x, LAND - .02, z, rnd.u(.8, 1.8))
# 갈대밭 나무 데크길 (남쪽)
DW = 2.2; dz0 = zc(140) + 31; PLK_ = [tagged(C["plank2"], 110), tagged(C["plank"], 110)]
m.cyl((160, 44), DW * .72, DW * .72, LAND, LAND + .302, PLK_[0], seg=18, cap=True, top=PLK_[1])                   # 꺾이는 곳: 둥근 이음 판(두 토막 사이로 세모 틈이 벌어지던 것)
for (xa, za), (xb, zb) in (((XE + 6, zc(XE + 6) + 33), (160, 44)), ((160, 44), (225, 40))):
    d = np.array([xb - xa, zb - za]); L = np.hypot(*d); u = d / L; yaw = -np.arctan2(u[1], u[0])
    for k in range(int(L / 0.5)):
        c = np.array([xa, za]) + u * (k + 0.5) * 0.5
        m.box((c[0], LAND, c[1]), (0.46, 0.3, DW), PLK_[k % 2], yaw=yaw)
    nrm = np.array([-u[1], u[0]])
    for s in (-1, 1):
        a = np.array([xa, za]) + nrm * s * DW / 2; b = np.array([xb, zb]) + nrm * s * DW / 2
        railing(m, [tuple(a), tuple(b)], LAND + 0.3, 0.9, hexcol("#6b4f37"), post=2.0, w=0.08, bars=2)

# ── 소래철교 ───────────────────────────────────────────────────────
BX = 40.0; BZ = zc(BX); DECK = 2.6; BW = 3.0
za, zb = BZ - QUAY, BZ + QUAY
m.box((BX, DECK - 0.25, BZ), (BW, 0.25, zb - za), C["concrete"])                     # 바닥판
for k in range(int((zb - za) / 0.5)):                                                # 나무 바닥
    z = za + 0.25 + k * 0.5; m.box((BX, DECK, z), (BW - 0.2, 0.04, 0.44), C["plank"] if k % 2 else mix(C["plank"], C["plank2"], 0.4))   # 판자 색 차이는 은은하게
for v in (-0.381, 0.381):                                                           # 협궤 레일 자국
    m.box((BX + v, DECK + 0.04, BZ), (0.07, 0.05, zb - za), hexcol("#6d6f73"))
for v in (-1, 1):                                                                   # 붉은 철 거더·난간
    m.box((BX + v * (BW / 2 - 0.05), DECK - 1.05, BZ), (0.1, 0.8, zb - za), C["red"])
    m.box((BX + v * (BW / 2 - 0.05), DECK - 1.15, BZ), (0.4, 0.1, zb - za), C["red"])
    m.box((BX + v * (BW / 2 - 0.05), DECK - 0.3, BZ), (0.4, 0.1, zb - za), C["red"])
    railing(m, [(BX + v * (BW / 2 - 0.08), za), (BX + v * (BW / 2 - 0.08), zb)], DECK, 1.15, C["red"], post=1.0, w=0.06, bars=3)
    for zz in np.arange(za + 0.6, zb - 0.3, 1.2):                                   # 거더 보강판
        m.box((BX + v * (BW / 2 + 0.03), DECK - 1.05, zz), (0.06, 0.8, 0.12), shade(C["red"], 0.12))
for k in range(-2, 3):                                                              # 교각: 둥근 기둥 두 개 + 머리보
    z = BZ + k * 9.2; base = WY - 0.4 if abs(k) < 2 else -0.9
    for v in (-1, 1): m.cyl((BX + v * 1.0, z), 0.42, 0.42, base, DECK - 1.15, C["concrete2"], seg=10)
    m.box((BX, DECK - 1.75, z), (BW + 0.6, 0.6, 1.0), C["concrete"])
    m.cyl((BX, z), 1.6, 1.4, WY - 0.4, WY + 0.15, C["concrete2"], seg=10)           # 발판(물속)
def ramp(a, b, w, ya, yb, n=24):
    """a(높은 쪽 ya) → b(낮은 쪽 yb)로 내려가는 나무 비탈길: 콘크리트 옆벽과 붉은 난간."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); u = d / L; nr = np.array([-u[1], u[0]])
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        y0, y1 = ya + (yb - ya) * t0, ya + (yb - ya) * t1
        A, B = a + d * t0, a + d * t1
        P = [A - nr * w / 2, A + nr * w / 2, B + nr * w / 2, B - nr * w / 2]
        m.quad((P[0][0], y0, P[0][1]), (P[1][0], y0, P[1][1]), (P[2][0], y1, P[2][1]), (P[3][0], y1, P[3][1]), C["plank"] if k % 2 else C["plank2"])
        for sd in (-1, 1):
            PA, PB = A + nr * sd * w / 2, B + nr * sd * w / 2
            m.quad((PA[0], y0, PA[1]), (PB[0], y1, PB[1]), (PB[0], LAND, PB[1]), (PA[0], LAND, PA[1]), C["concrete"])
    for sd in (-1, 1):
        for k in range(0, n, 4):
            t0, t1 = k / n, min(1, (k + 4) / n)
            PA, PB = a + d * t0 + nr * sd * (w / 2 - 0.08), a + d * t1 + nr * sd * (w / 2 - 0.08)
            y0, y1 = ya + (yb - ya) * t0, ya + (yb - ya) * t1
            for hh in (1.15, 0.6): m.beam((PA[0], y0 + hh, PA[1]), (PB[0], y1 + hh, PB[1]), 0.06, 0.06, C["red"])
            m.beam((PA[0], y0, PA[1]), (PA[0], y0 + 1.15, PA[1]), 0.07, 0.07, C["red"])
        PE = b + nr * sd * (w / 2 - 0.08); m.beam((PE[0], yb, PE[1]), (PE[0], yb + 1.15, PE[1]), 0.07, 0.07, C["red"])
# 남쪽: 곧게 내려가는 비탈길 (뒤는 공원 풀밭)
ramp((BX, zb), (BX, zb + 12.0), BW, DECK, LAND)
# 북쪽: 물가 계단참에서 동쪽으로 꺾어 산책로를 따라 내려가요 (찻길까지 나오지 않게)
LD = 3.2
m.box((BX, LAND, za - LD / 2), (BW, DECK - LAND, LD), C["concrete2"], top=C["plank"])
railing(m, [(BX - BW / 2 + 0.08, za), (BX - BW / 2 + 0.08, za - LD + 0.08), (BX + BW / 2, za - LD + 0.08)], DECK, 1.15, C["red"], post=1.0, w=0.06, bars=3)
ramp((BX + BW / 2, za - LD / 2), (BX + BW / 2 + 15.0, zc(BX + BW / 2 + 15.0) - QUAY - LD / 2 - 0.35), LD, DECK, LAND, n=30)
# 다리 위 표지판 기둥
m.box((BX - 3.4, LAND, za - 5.0), (0.12, 2.2, 0.12), hexcol("#3b4148")); m.box((BX - 3.4, LAND + 1.6, za - 5.0), (1.4, 0.8, 0.08), hexcol("#2f5f8f"))

# ── 호안 난간 (건널다리 자리는 비움) ─────────────────────────────────────
PONTOONS = [(-150.0, -1), (-100.0, -1), (-40.0, -1), (80.0, -1), (-120.0, 1), (-10.0, 1)]
def quay_rail(s, xa, xb, gaps):
    xs = np.arange(xa, xb + 0.01, 3.0); seg = []
    for x in xs:
        if any(abs(x - g) < 1.6 for g in gaps):
            if len(seg) > 1: railing(m, seg, LAND + 0.18, 1.0, C["rail"], post=3.0, w=0.06)
            seg = []
        else: seg.append((x, zc(x) + s * (QUAY + 0.25)))
    if len(seg) > 1: railing(m, seg, LAND + 0.18, 1.0, C["rail"], post=3.0, w=0.06)
quay_rail(-1, XA + 1, XB - 1, [p for p, s in PONTOONS if s == -1] + list(np.arange(BX - 1.5, BX + 15.1, 1.5)))   # 북쪽 비탈길 자리는 비움
railing(m, [(x, zc(x) - QUAY - 0.25) for x in np.arange(BX + 16.6, BX + 19.01, 0.6)], LAND + 0.18, 1.0, C["rail"], post=2.4, w=0.06)   # 비탈길 끝 ~ 난간 잇기
quay_rail(1, XA + 1, XB - 1, [p for p, s in PONTOONS if s == 1] + [BX - 1.5, BX, BX + 1.5])

# ── 부잔교(물 위에 뜬 다리)와 건널다리 ──────────────────────────────────
PY = -0.45; POFF = 13.0; PL, PD = 16.0, 3.6
FLAG = build(cloth_flag, 2.4, 1.5, [hexcol(c) for c in ("#f0b93a", "#2f6db0", "#f0b93a")])
for k, (px, s) in enumerate(PONTOONS):
    pz = zc(px) + s * POFF
    m.box((px, PY - 0.35, pz), (PL, 0.35, PD), hexcol("#c9c6be"), top=hexcol("#d6d2c8"))
    for u in np.linspace(-PL / 2 + 1.5, PL / 2 - 1.5, 5):                       # 부력통
        for v in (-1, 1): m.cyl((px + u, pz + v * 1.0), 0.55, 0.55, WY - 0.3, PY - 0.35, C["float"], seg=8)
    for u in np.linspace(-PL / 2 + 1, PL / 2 - 1, 4):                           # 계선주·타이어
        m.cyl((px + u, pz - s * (PD / 2 - 0.3)), 0.12, 0.15, PY, PY + 0.35, hexcol("#3a3a40"), seg=8)
        tire(m, (px + u, PY - 0.3, pz - s * (PD / 2 + 0.1)), (1, 0, 0), (0, 1, 0), r=0.3, tube_r=0.1)
    railing(m, [(px - PL / 2, pz + s * (PD / 2 - 0.1)), (px - 0.9, pz + s * (PD / 2 - 0.1))], PY, 1.0, C["rail"])
    railing(m, [(px + 0.9, pz + s * (PD / 2 - 0.1)), (px + PL / 2, pz + s * (PD / 2 - 0.1))], PY, 1.0, C["rail"])
    for u in (-PL / 2 + 0.1, PL / 2 - 0.1): railing(m, [(px + u, pz - PD / 2 + 0.1), (px + u, pz + PD / 2 - 0.1)], PY, 1.0, C["rail"])
    # 건널다리: 호안 끝(LAND)에서 부잔교(PY)로
    q0, q1 = zc(px) + s * (QUAY + 0.5), pz + s * (PD / 2 - 0.05)
    for j in range(12):
        t0, t1 = j / 12, (j + 1) / 12
        m.quad((px - 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t0, q0 + (q1 - q0) * t0), (px + 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t0, q0 + (q1 - q0) * t0),
               (px + 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t1, q0 + (q1 - q0) * t1), (px - 0.7, LAND + 0.18 + (PY - LAND - 0.18) * t1, q0 + (q1 - q0) * t1),
               hexcol("#9aa1a8") if j % 2 else hexcol("#8d949b"))
    for v in (-1, 1):
        a, b = (px + v * 0.75, LAND + 0.18, q0), (px + v * 0.75, PY, q1)
        for hh in (1.0, 0.5): m.beam((a[0], a[1] + hh, a[2]), (b[0], b[1] + hh, b[2]), 0.06, 0.06, C["rail"])
        for t in np.linspace(0, 1, 5): m.beam((a[0], a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t), (a[0], a[1] + (b[1] - a[1]) * t + 1.0, a[2] + (b[2] - a[2]) * t), 0.06, 0.06, C["rail"])
    # 부잔교 위 물건: 통발 더미, 부표, 그물
    for j in range(3): crab_trap(m, px - 5 + j * 0.7, PY, pz + s * 0.6, 0.0, hexcol("#3d8a4a") if j % 2 else hexcol("#e07a2a"))
    net_pile(m, px + 4.5, PY, pz + s * 0.4, hexcol("#2f7f74"), r=0.9)
    for j in range(4): buoy(m, px + 6 + (j % 2) * 0.6, PY, pz - s * 0.3 + (j // 2) * 0.6 * s, hexcol("#f06a2a") if j % 2 else hexcol("#f2f2ee"))
    # 풍어기 깃대
    fx, fz = px - PL / 2 + 0.6, pz + s * (PD / 2 - 0.5)
    m.cyl((fx, fz), 0.06, 0.05, PY, PY + 5.0, hexcol("#d9d9d4"), seg=6)
    PARTS.append((f"flag{k}", "flag", FLAG, (fx, PY + 4.9, fz), rnd.u(-0.6, 0.6) + (np.pi if s > 0 else 0), {"kind": "flag", "len": 2.4, "phase": k * 1.3}))

# ── 고깃배 ─────────────────────────────────────────────────────────
STRIPES = ["#2c5fa8", "#1f7a5a", "#b8322a", "#2c5fa8", "#d98a1f"]
BOATS = {}
def boat_variant(key, stripe, people=()):
    def draw(mm):
        fishing_boat(mm, 0.0, stripe=hexcol(stripe), rnd=rnd)
        for (u, v, yaw, shirt, pose) in people:
            standing_person(mm, u, 0.95, v, yaw, hexcol(shirt), hexcol("#3a3f4a"), skin=SKIN[2], hair=HAIR[0], pose=pose,
                            sleeve="long", boots=hexcol("#e8c23a"), apron=hexcol("#f06a2a"), cap=hexcol("#2f2f35"))
    BOATS[key] = build(draw); return BOATS[key]
for k, st in enumerate(STRIPES): boat_variant(f"boat{k}", st)
boat_variant("boatman", "#2c5fa8", [(0.9, 0.3, 2.6, "#e9e5d8", 0)])
boat_variant("cruiser", "#b8322a", [(-0.4, 0.5, 0.2, "#3f6fb5", 1)])
boat_variant("cruiser2", "#1f7a5a", [(0.8, -0.3, -0.3, "#e07a5f", 0)])
# 부잔교 옆에 매어 둔 배 (출렁)
n = 0
for px, s in PONTOONS:
    for du in (-5.2, 5.4):
        x = px + du; z = zc(x) + s * 9.6; yaw = 0.0 if (n % 2) else np.pi
        key = "boatman" if n % 5 == 2 else f"boat{n % len(STRIPES)}"
        PARTS.append((f"moored{n}", key, BOATS[key], (x, WY, z), yaw + rnd.u(-0.05, 0.05), {"kind": "bob", "phase": n * 0.9})); n += 1
# 물이 빠진 갯벌에 기우뚱 앉은 배 (멈춰 있음)
for x, s, yaw, roll in ((-175, -1, 0.3, 0.12), (-70, 1, 2.9, -0.1), (10, -1, -0.2, 0.09), (130, 1, 0.4, -0.13), (175, -1, 3.3, 0.11), (205, 1, -0.3, 0.1)):
    off = 17.0; z = zc(x) + s * off; ymud = WY - 0.05 + (off - HW) / (MUD - HW) * 0.43
    place(m, BOATS[f"boat{rnd.i(len(STRIPES))}"], x, ymud + 0.55, z, yaw, roll=roll)
# 물길을 오가는 배 (철교 서쪽 · 동쪽 따로)
PARTS.append(("cruise0", "cruiser", BOATS["cruiser"], (X0 + 6, WY, 0.0), 0.0, {"kind": "cruise", "len": 196.0, "speed": 2.4, "phase": 0.2}))
PARTS.append(("cruise1", "cruiser2", BOATS["cruiser2"], (X1 - 8, WY, zc(X1 - 8) + 0.5), np.pi, {"kind": "cruise", "len": 172.0, "speed": 2.0, "phase": 0.9}))

# ── 갈매기 ─────────────────────────────────────────────────────────
GB = scaled(build(gull_body), 1.4); GW = {s: scaled(build(gull_wing, s), 1.4) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(-120, 0, 14, 9), (-40, 6, 10, 7), (30, -10, 16, 11), (-160, 10, 9, 6), (150, -20, 18, 12), (90, 8, 12, 8)]):
    PARTS.append((f"gull{k}", "gull", GB, (x, LAND, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": 0.28 + 0.04 * (k % 3), "phase": k * 0.37}))
    for s in (-1, 1):
        PARTS.append((f"gull{k}w{s}", f"wing{s}", GW[s], (x, LAND, z), 0.0,
                      {"kind": "flap", "boat": f"gull{k}", "pivot": [0.03, 0.06, 0.1 * s], "phase": k + (np.pi if s < 0 else 0)}))
def sitting_gull(x, y, z, yaw):
    g = Mesh(); gull_body(g); ellipsoid(g, (-0.05, 0.06, 0), (0.25, 0.06, 0.12), 0, hexcol("#a9b2ba"), n=8, k=5)
    g.beam((0.02, -0.1, 0.04), (0.02, -0.25, 0.04), 0.025, 0.025, hexcol("#f2c230")); g.beam((0.02, -0.1, -0.04), (0.02, -0.25, -0.04), 0.025, 0.025, hexcol("#f2c230"))
    place(m, g, x, y + 0.25 * 1.3, z, yaw, scale=1.3)

# ── 북쪽: 소래역사관과 협궤열차 ───────────────────────────────────────
def building(x, z, w, d, floors, wall, trim, yaw=0.0, glass=None, roof=None, sign=None, fh=3.2, framed=((0, 1), (0, -1)), skip_front=True, faces=((0, 1), (0, -1), (1, 0), (-1, 0))):
    """네모 건물: 굽(걸레받이), 모서리 기둥, 층 띠(물끊기 턱), 처마 돌림띠, 난간벽(갓돌), 창 (framed 쪽 면은 알루미늄 테·가운데 살·창턱으로 쑥 들어가 보이게)."""
    R = frame(x, z, yaw); H = floors * fh + 0.5
    glass = glass if glass is not None else hexcol("#7fa9bd"); roof = roof if roof is not None else shade(wall, 0.25)
    m.box((x, LAND, z), (w, H, d), wall, yaw=yaw, top=roof)
    m.box((x, LAND, z), (w + 0.1, 0.5, d + 0.1), shade(wall, 0.32), yaw=yaw)                       # 굽
    pil = mix(wall, trim, 0.35)
    for su in (-1, 1):                                                                             # 모서리 기둥
        for sv in (-1, 1):
            px, pz = R(su * (w / 2 - 0.12), sv * (d / 2 - 0.12)); m.box((px, LAND + 0.5, pz), (0.44, H - 0.5, 0.44), pil, yaw=yaw)
    for f in range(1, floors):                                                                     # 층 띠 + 위 턱
        m.box((x, LAND + f * fh - 0.12, z), (w + 0.14, 0.22, d + 0.14), trim, yaw=yaw)
        m.box((x, LAND + f * fh + 0.1, z), (w + 0.2, 0.05, d + 0.2), tint(trim, 0.35), yaw=yaw)
    m.box((x, LAND + H - 0.16, z), (w + 0.28, 0.16, d + 0.28), trim, yaw=yaw)                      # 처마 돌림띠
    for (L, D, nv) in ((w, d, (0, 1)), (w, d, (0, -1)), (d, w, (1, 0)), (d, w, (-1, 0))):           # 난간벽 4면 + 갓돌 (옥상이 안으로 들어가 보이게)
        if nv[1]: px, pz = R(0, nv[1] * (D / 2 - 0.12)); sz, sz2 = (L, 0.6, 0.24), (L + 0.26, 0.08, 0.4)
        else: px, pz = R(nv[0] * (D / 2 - 0.12), 0); sz, sz2 = (0.24, 0.6, L), (0.4, 0.08, L + 0.26)
        m.box((px, LAND + H, pz), sz, trim, yaw=yaw); m.box((px, LAND + H + 0.6, pz), sz2, tint(trim, 0.45), yaw=yaw)
    alu, sill = hexcol("#5a636c"), tint(trim, 0.4)
    for f in range(floors):                                                                        # 창문 (네 면)
        y = LAND + f * fh + 0.9
        for (L, nrm, off) in ((w, (0, 1), d / 2), (w, (0, -1), d / 2), (d, (1, 0), w / 2), (d, (-1, 0), w / 2)):
            nwin = max(1, int((L - 1.0) / 2.4))
            if (f == 0 and nrm == (0, -1) and skip_front) or nrm not in faces: continue
            fr = nrm in framed; wy = yaw if nrm[1] != 0 else yaw + np.pi / 2
            for i in range(nwin):
                t = -L / 2 + (i + 0.5) * L / nwin
                def at(e): return R(t, nrm[1] * (off + e)) if nrm[1] != 0 else R(nrm[0] * (off + e), t)
                cx, cz = at(0.02); m.box((cx, y, cz), (1.3, 1.4, 0.05), glass, yaw=wy)
                if fr:
                    cx, cz = at(0.06); m.box((cx, y - 0.12, cz), (1.62, 0.08, 0.24), sill, yaw=wy)         # 창턱
                    Rw = frame(*at(0.06), wy)
                    border(m, Rw, 0, 0, y - 0.04, 1.46, 1.48, 0.08, 0.12, alu, wy, front=nrm[1] if nrm[1] else nrm[0])
                    cx, cz = at(0.05); m.box((cx, y, cz), (0.06, 1.4, 0.07), alu, yaw=wy)                 # 가운데 살
    return R, H

def museum():
    """소래역사관: 사진처럼 크림색 벽에 갈색 가로 띠를 두르고, 북쪽 1층은 유리벽·차양, 붉은 벽돌 탑."""
    x, z = -136.0, -63.0
    R, H = building(x, z, 26, 16, 2, hexcol("#e3ddd0"), hexcol("#8e8a82"), glass=hexcol("#6f97ab"), fh=4.2,
                    framed=((0, 1), (0, -1), (1, 0), (-1, 0)))
    for yy in (2.6, 3.4, 6.8, 7.6):                                                     # 갈색 가로 띠
        m.box((x, LAND + yy, z), (26.06, 0.42, 16.06), hexcol("#8a4b3a"), yaw=0.0)
    fx, fz = R(0, -8.05); m.box((fx, LAND, fz), (18, 3.6, 0.1), hexcol("#5f8aa0"))      # 1층 유리벽
    Rg = frame(fx, fz, 0.0)
    for u in np.linspace(-9, 9, 11): m.box((fx + u, LAND, fz - 0.06), (0.1, 3.6, 0.1), hexcol("#4a525a"))   # 유리벽 살
    m.box((fx, LAND + 2.7, fz - 0.06), (18, 0.08, 0.1), hexcol("#4a525a"))
    m.box((fx, LAND, fz - 0.06), (18.1, 0.2, 0.14), hexcol("#4a525a"))
    cbox(m, (fx, LAND + 3.7, fz - 1.2), (20, 0.25, 2.6), hexcol("#8e8a82"), e=0.06, bottom=True)   # 차양
    m.box((fx, LAND + 3.62, fz - 2.47), (20.1, 0.4, 0.08), hexcol("#e9e6df"))                  # 차양 앞 돌림띠
    for u in (-9.5, 9.5):
        m.box((fx + u, LAND, fz - 2.3), (0.5, 0.12, 0.5), hexcol("#5a5e63"))
        cbox(m, (fx + u, LAND + 0.12, fz - 2.3), (0.3, 3.58, 0.3), hexcol("#8e8a82"), e=0.05)
    tx, tz = x - 12.5, z - 6                                                                   # 붉은 벽돌 탑
    m.box((tx, LAND, tz), (5, 11.5, 5), hexcol("#a0523f"), top=hexcol("#7f3f31"))
    m.box((tx, LAND, tz), (5.12, 0.6, 5.12), hexcol("#6e3a2e"))
    for k in range(9): m.box((tx, LAND + 0.6 + k * 1.25, tz), (5.08, 0.08, 5.08), hexcol("#8a4535"))
    m.box((tx, LAND + 11.3, tz), (5.4, 0.3, 5.4), hexcol("#e3ddd0")); m.box((tx, LAND + 11.6, tz), (5.2, 0.5, 5.2), hexcol("#a0523f"))
    m.box((tx, LAND + 12.1, tz), (5.4, 0.1, 5.4), hexcol("#e3ddd0"))
    for yy in (5.6, 8.1):                                                                        # 탑의 좁은 창 (동·남·서·북)
        for (u, v, wy) in ((0, 2.52, 0.0), (0, -2.52, 0.0), (2.52, 0, np.pi / 2), (-2.52, 0, np.pi / 2)):
            m.box((tx + u, LAND + yy, tz + v), (0.7, 1.7, 0.08), hexcol("#4f6f82"), yaw=wy)
            m.box((tx + u * 1.02, LAND + yy - 0.1, tz + v * 1.02), (0.9, 0.1, 0.16), hexcol("#e3ddd0"), yaw=wy)
    panel(m, R, 4, -8.12, LAND + 4.85, 11, 1.3, 0.14, hexcol("#2f4f6f"), 0.0)                  # 간판 판 + 테 + '소래역사관'
    border(m, R, 4, -8.21, LAND + 4.85, 11, 1.3, 0.07, 0.05, hexcol("#e9e6df"), 0.0, front=-1)
    sign_text(m, "소래역사관", R, 4, -8.24, LAND + 5.1, 0.8, hexcol("#f4f2ea"), np.pi, depth=0.06)
museum()
TZ = -49.5
track(m, -148, -116, TZ, y=LAND + 0.06)
m.box((-132, LAND, TZ), (34, 0.06, 4.6), hexcol("#9b9488"))                          # 전시 자갈판
steam_loco(m, -126.5, LAND + 0.29, TZ, 0.0)
passenger_car(m, -135.6, LAND + 0.29, TZ, 0.0, L=7.2)
passenger_car(m, -143.2, LAND + 0.29, TZ, 0.0, L=7.2)
railing(m, [(-150, TZ + 2.6), (-114, TZ + 2.6)], LAND, 0.8, hexcol("#3b4148"), post=2.0)
m.box((-118, LAND, TZ + 3.4), (0.1, 1.2, 0.1), hexcol("#3b4148")); m.box((-118, LAND + 0.9, TZ + 3.4), (1.2, 0.8, 0.06), hexcol("#2f5f8f"))  # 안내판
# 옛 소래역 승강장 표지 (작은 지붕 정자)
for u in (-1, 1):
    for v in (-1, 1):
        m.box((-106 + u * 2, LAND, -50 + v * 1.4), (0.36, 0.3, 0.36), hexcol("#9a958a"))
        cbox(m, (-106 + u * 2, LAND + 0.3, -50 + v * 1.4), (0.2, 2.3, 0.2), tagged(hexcol("#7a5a40"), 110), e=0.03)
for u in (-1, 1): m.beam((-106 + u * 2, LAND + 2.45, -51.4), (-106 + u * 2, LAND + 2.45, -48.6), 0.16, 0.2, tagged(hexcol("#6a4e38"), 117))
for v in (-1, 1): m.beam((-108, LAND + 2.45, -50 + v * 1.4), (-104, LAND + 2.45, -50 + v * 1.4), 0.16, 0.2, tagged(hexcol("#6a4e38"), 117))
m.box((-106, LAND + 2.55, -50), (5.3, 0.14, 3.7), hexcol("#e9e6df"))                       # 처마 판
cR = [(-108.7, -51.9), (-103.3, -51.9), (-103.3, -48.1), (-108.7, -48.1)]; ap = [(-106.8, -50.0), (-105.2, -50.0)]
rf = hexcol("#4a5a6a"); yb_, yt_ = LAND + 2.69, LAND + 3.5
m.quad((cR[0][0], yb_, cR[0][1]), (cR[1][0], yb_, cR[1][1]), (ap[1][0], yt_, ap[1][1]), (ap[0][0], yt_, ap[0][1]), rf)
m.quad((cR[2][0], yb_, cR[2][1]), (cR[3][0], yb_, cR[3][1]), (ap[0][0], yt_, ap[0][1]), (ap[1][0], yt_, ap[1][1]), rf)
m.tri((cR[1][0], yb_, cR[1][1]), (cR[2][0], yb_, cR[2][1]), (ap[1][0], yt_, ap[1][1]), shade(rf, 0.08))
m.tri((cR[3][0], yb_, cR[3][1]), (cR[0][0], yb_, cR[0][1]), (ap[0][0], yt_, ap[0][1]), shade(rf, 0.08))
m.beam((ap[0][0] - 0.05, yt_ + 0.02, -50.0), (ap[1][0] + 0.05, yt_ + 0.02, -50.0), 0.14, 0.12, hexcol("#33363b"))
bench2(-106.0, -50.75, 0.0)

# ── 북쪽: 파란 지붕 어시장 ───────────────────────────────────────────
# 사진 참고: 둥근 파란 철판 지붕(골 진 이음매)·흰 철골 아치 트러스, 앞 간판 띠의 큰 파란 글씨,
# 좌판마다 스테인리스 진열대·얼음·빨간 갓 전등·색 간판, 벽 쪽 활어 수조, 스티로폼 상자·파란 상자·빨간 고무 대야.
HX0, HX1, HZ0, HZ1 = -92.0, -30.0, -72.0, -52.0                         # 시장 건물 (앞 = 남쪽 HZ1)
EAVE, CROWN = 6.0, 9.0
hx = (HX0 + HX1) / 2
WALLC, STEEL, TRUSS = hexcol("#e6e2da"), hexcol("#c9ccd1"), hexcol("#b4bec8")
ROOF, ROOF_RIB, ROOF_IN = hexcol("#3d6fae"), hexcol("#5b8ccb"), hexcol("#d9dde2")
PLINTH, FASCIA, ALU = hexcol("#9a978f"), hexcol("#eef0f1"), hexcol("#59626b")
m.box((hx, LAND, HZ0 + 0.2), (HX1 - HX0, EAVE, 0.4), WALLC)           # 뒷벽
for X in (HX0, HX1): m.box((X, LAND, (HZ0 + HZ1) / 2), (0.4, EAVE, HZ1 - HZ0), WALLC)
# 벽 아래 굽(걸레받이)과 벽 위 띠
m.box((hx, LAND, HZ0 + 0.2), (HX1 - HX0 + 0.12, 0.6, 0.52), PLINTH)
for X in (HX0, HX1): m.box((X, LAND, (HZ0 + HZ1) / 2), (0.52, 0.6, HZ1 - HZ0 + 0.12), PLINTH)
m.box((hx, LAND + EAVE - 0.45, HZ0 + 0.2), (HX1 - HX0 + 0.12, 0.25, 0.52), FASCIA)
# 높은 창 (안팎 모두 유리 + 알루미늄 테 + 창턱)
for k in range(12):
    wx = HX0 + 3 + k * 5.2
    for sd, zf in ((1, HZ0 + 0.42), (-1, HZ0 - 0.02)):
        m.box((wx, LAND + 4.2, zf), (3.6, 1.2, 0.05), hexcol("#86aabd"))
        Rw = frame(wx, zf + sd * 0.03, 0.0)
        border(m, Rw, 0, 0, LAND + 4.12, 3.76, 1.36, 0.08, 0.1, ALU, 0.0, front=sd)
        m.box((wx, LAND + 4.12, zf + sd * 0.06), (0.06, 1.3, 0.08), ALU)          # 가운데 창살
        m.box((wx, LAND + 4.04, zf + sd * 0.1), (3.95, 0.08, 0.2), FASCIA)        # 창턱
# 앞 기둥: 모서리 깎은 철 기둥 + 받침판 + 머리 까치발
COLX = np.linspace(HX0, HX1, 9)
for X in COLX:
    m.box((X, LAND, HZ1 - 0.2), (0.82, 0.14, 0.82), ALU)
    cbox(m, (X, LAND + 0.14, HZ1 - 0.2), (0.5, EAVE - 1.34, 0.5), STEEL, e=0.07)
    m.box((X, LAND + 0.14, HZ1 - 0.2), (0.62, 0.4, 0.62), PLINTH)
    for s in (-1, 1):
        if HX0 < X + s * 0.8 < HX1: m.beam((X + s * 0.2, LAND + EAVE - 2.1, HZ1 - 0.2), (X + s * 1.1, LAND + EAVE - 1.22, HZ1 - 0.2), 0.1, 0.1, STEEL)
# 앞 간판 띠: 흰 띠 + 위아래 파란 테 + 큰 글씨 '소래포구 종합어시장' + 양쪽 가게 간판
m.box((hx, LAND + EAVE - 1.2, HZ1 - 0.2), (HX1 - HX0 + 0.4, 1.2, 0.5), hexcol("#f4f2ea"))
m.box((hx, LAND + EAVE - 1.32, HZ1 - 0.2), (HX1 - HX0 + 0.5, 0.14, 0.62), hexcol("#2f5f9f"))
m.box((hx, LAND + EAVE - 0.06, HZ1 - 0.2), (HX1 - HX0 + 0.5, 0.14, 0.62), hexcol("#2f5f9f"))
RF = frame(hx, HZ1 + 0.05, 0.0)
sign_text(m, "소래포구 종합어시장", RF, 0, 0.03, LAND + EAVE - 1.1, 0.76, hexcol("#2a5aa6"), 0.0, depth=0.08, stroke=0.14)
for k, (u, txt, col) in enumerate(((-9.8, "바다수산", "#c8312c"), (-16.4, "새우", "#e9a21f"), (-23.0, "회센터", "#1f7a5a"), (-28.6, "수산", "#c8312c"),
                                   (9.8, "소래수산", "#c8312c"), (16.4, "포구수산", "#2f5f8f"), (23.0, "어시장", "#e9a21f"), (28.6, "회센터", "#c8312c"))):
    pw = 4.6 if abs(u) < 25 else 3.2
    panel(m, RF, u, 0.04, LAND + EAVE - 1.1, pw, 0.8, 0.06, hexcol(col), 0.0)
    border(m, RF, u, 0.09, LAND + EAVE - 1.1, pw, 0.8, 0.05, 0.04, hexcol("#f8f6ee"), 0.0, front=1)
    sign_text(m, txt, RF, u, 0.11, LAND + EAVE - 0.94, 0.48, hexcol("#f8f6ee"), 0.0, depth=0.05)
# 둥근 지붕: 법선 쪽으로 두께를 띄운 겉(파란 철판)·안(밝은 천장), 골 진 이음매(세로 골), 처마 돌림띠·물받이
ZC0, DZR, HC = (HZ0 + HZ1) / 2, HZ1 - HZ0 + 1.2, CROWN - EAVE
def arc_pt(a): return np.array([HZ0 - 0.6 + DZR * (1 - np.cos(a)) / 2, EAVE + HC * np.sin(a)])      # (z, y)
def arc_n(a): n = np.array([-HC * np.cos(a), DZR / 2 * np.sin(a)]); return n / np.linalg.norm(n)
def roof_y(z):                                                                                         # 지붕 안쪽 높이 (천장에 매달 때)
    a = np.arccos(np.clip(1 - 2 * (z - (HZ0 - 0.6)) / DZR, -1, 1)); return LAND + arc_pt(a)[1]
AA = np.linspace(0, np.pi, 17)
OUT = [arc_pt(a) + arc_n(a) * 0.15 for a in AA]; INN = [arc_pt(a) for a in AA]
XR0, XR1 = HX0 - 0.6, HX1 + 0.6
for i in range(len(AA) - 1):
    for X in np.arange(XR0, XR1 - 0.01, 6.4):
        Xb = min(X + 6.4, XR1)
        (za_, ya_), (zb_, yb_) = OUT[i], OUT[i + 1]
        m.quad((X, LAND + ya_, za_), (Xb, LAND + ya_, za_), (Xb, LAND + yb_, zb_), (X, LAND + yb_, zb_), ROOF)
        (za_, ya_), (zb_, yb_) = INN[i], INN[i + 1]
        m.quad((X, LAND + ya_, za_), (Xb, LAND + ya_, za_), (Xb, LAND + yb_, zb_), (X, LAND + yb_, zb_), ROOF_IN)
for X in np.arange(XR0 + 0.55, XR1 - 0.3, 1.1):                                                       # 철판 골 (지붕 위 세로 이음매)
    pk = [arc_pt(a) + arc_n(a) * 0.23 for a in AA]
    for i in range(len(AA) - 1):
        for s in (-1, 1):
            m.quad((X + s * 0.06, LAND + OUT[i][1], OUT[i][0]), (X, LAND + pk[i][1], pk[i][0]), (X, LAND + pk[i + 1][1], pk[i + 1][0]),
                   (X + s * 0.06, LAND + OUT[i + 1][1], OUT[i + 1][0]), ROOF_RIB)
def arc_band(xc, hw, t0, t1, col, aa=AA):
    """지붕 곡선을 따라가는 네모 띠 (xc ± hw, 법선 방향 t0~t1)."""
    A = [(arc_pt(a) + arc_n(a) * t0, arc_pt(a) + arc_n(a) * t1) for a in aa]
    for (p0, p1), (q0, q1) in zip(A[:-1], A[1:]):
        for (a_, b_) in ((p1, q1), (p0, q0)):
            m.quad((xc - hw, LAND + a_[1], a_[0]), (xc + hw, LAND + a_[1], a_[0]), (xc + hw, LAND + b_[1], b_[0]), (xc - hw, LAND + b_[1], b_[0]), col)
        for xs in (xc - hw, xc + hw):
            m.quad((xs, LAND + p0[1], p0[0]), (xs, LAND + p1[1], p1[0]), (xs, LAND + q1[1], q1[0]), (xs, LAND + q0[1], q0[0]), col)
for X in (XR0 + 0.12, XR1 - 0.12): arc_band(X, 0.14, -0.05, 0.32, FASCIA)                            # 박공 끝 흰 테
for X in (HX0, HX1):                                                                                     # 지붕 끝 막이 (박공 벽)
    for (za_, ya_), (zb_, yb_) in zip(INN[:-1], INN[1:]):
        m.quad((X, LAND + EAVE, za_), (X, LAND + ya_, za_), (X, LAND + yb_, zb_), (X, LAND + EAVE, zb_), WALLC)
    xo = X + (-0.06 if X == HX0 else 0.06)                                                              # 둥근 환기창 (박공 가운데)
    c = np.array([ZC0, LAND + EAVE + 1.45])
    for j in range(14):
        a0, a1 = 2 * np.pi * j / 14, 2 * np.pi * (j + 1) / 14
        m.beam((xo, c[1] + 0.85 * np.sin(a0), c[0] + 0.85 * np.cos(a0)), (xo, c[1] + 0.85 * np.sin(a1), c[0] + 0.85 * np.cos(a1)), 0.16, 0.14, FASCIA)
    for t in np.linspace(-0.6, 0.6, 5):
        hw_ = np.sqrt(max(0.0, 0.78 ** 2 - t ** 2))
        m.beam((xo, c[1] + t, c[0] - hw_), (xo, c[1] + t, c[0] + hw_), 0.08, 0.1, ALU)
# 처마: 밑판(소핏) · 돌림띠 · 물받이 · 선홈통
for zf, zs, sd in ((HZ1 - 0.45, HZ1 + 0.75, 1), (HZ0 - 0.75, HZ0 + 0.4, -1)):
    m.box((hx, LAND + EAVE - 0.12, (zf + zs) / 2), (XR1 - XR0, 0.12, abs(zs - zf)), FASCIA)
    ze = HZ1 + 0.78 if sd > 0 else HZ0 - 0.78
    m.box((hx, LAND + EAVE - 0.12, ze), (XR1 - XR0 + 0.1, 0.36, 0.07), FASCIA)                           # 돌림띠
    m.box((hx, LAND + EAVE - 0.12, ze + sd * 0.17), (XR1 - XR0 + 0.1, 0.06, 0.3), hexcol("#c4c9cd"))     # 물받이 바닥
    m.box((hx, LAND + EAVE - 0.12, ze + sd * 0.31), (XR1 - XR0 + 0.1, 0.24, 0.05), hexcol("#c4c9cd"))    # 물받이 바깥 턱
    for X in (XR0 + 0.5, XR1 - 0.5):
        pz = ze + sd * 0.17
        m.cyl((X, pz), 0.07, 0.07, LAND + 0.25, LAND + EAVE - 0.08, hexcol("#c4c9cd"), seg=10)
        for yy in (1.2, 3.0, 4.8): m.cyl((X, pz), 0.09, 0.09, LAND + yy, LAND + yy + 0.06, ALU, seg=10)
        m.beam((X, LAND + 0.28, pz), (X, LAND + 0.08, pz + sd * 0.3), 0.14, 0.14, hexcol("#c4c9cd"))
# 안쪽 철골 아치 트러스 (기둥 줄마다) + 도리
A9 = np.linspace(0, np.pi, 9)
TOP = [arc_pt(a) - arc_n(a) * 0.12 for a in A9]
BOT = [np.array([ZC0 + (p[0] - ZC0) * 0.94, EAVE + (p[1] - EAVE) * 0.78]) for p in TOP]
for X in COLX[1:-1]:
    for i in range(8):
        m.beam((X, LAND + TOP[i][1], TOP[i][0]), (X, LAND + TOP[i + 1][1], TOP[i + 1][0]), 0.14, 0.14, TRUSS)
        m.beam((X, LAND + BOT[i][1], BOT[i][0]), (X, LAND + BOT[i + 1][1], BOT[i + 1][0]), 0.14, 0.14, TRUSS)
        a_, b_ = (TOP[i], BOT[i + 1]) if i % 2 == 0 else (BOT[i], TOP[i + 1])
        m.beam((X, LAND + a_[1], a_[0]), (X, LAND + b_[1], b_[0]), 0.08, 0.08, TRUSS)
        if 0 < i: m.beam((X, LAND + TOP[i][1], TOP[i][0]), (X, LAND + BOT[i][1], BOT[i][0]), 0.07, 0.07, TRUSS)
for i in range(1, 8, 2):
    p = TOP[i] + arc_n(A9[i]) * 0.02
    m.beam((HX0 + 0.25, LAND + p[1], p[0]), (HX1 - 0.25, LAND + p[1], p[0]), 0.1, 0.1, TRUSS)
# 천장 형광등: 갓 + 불빛 + 지붕에 매단 줄
for X in np.linspace(HX0 + 4, HX1 - 4, 6):
    for z in (-66, -58):
        m.box((X, LAND + 5.62, z), (1.6, 0.1, 0.32), FASCIA)
        m.box((X, LAND + 5.55, z), (1.46, 0.07, 0.14), hexcol("#fff6d0"))
        for s in (-1, 1): m.beam((X + s * 0.6, LAND + 5.72, z), (X + s * 0.6, roof_y(z) - 0.02, z), 0.03, 0.03, ALU)
# 바닥 가운데 배수로 (철 뚜껑)
m.box((hx, LAND, -64.6), (HX1 - HX0 - 2.0, 0.03, 0.34), hexcol("#aaa69c"))
for zz in (-64.75, -64.45): m.box((hx, LAND, zz), (HX1 - HX0 - 2.0, 0.045, 0.05), hexcol("#9a968d"))
# 옆벽(박공 쪽) 바깥: 세로 골 판넬, 닫힌 셔터 문, 글씨
for X, sd in ((HX0, -1), (HX1, 1)):
    xo = X + sd * 0.2
    for z in np.arange(HZ0 + 0.8, HZ1 - 0.5, 0.7): m.box((xo + sd * 0.02, LAND + 0.6, z), (0.05, EAVE - 1.05, 0.08), hexcol("#d7d3cb"))
    Rs = frame(xo, -62.0, sd * np.pi / 2)                                                   # 로컬 +v = 바깥쪽
    panel(m, Rs, 0, 0.06, LAND, 4.6, 3.7, 0.1, hexcol("#a9aeb3"), sd * np.pi / 2, e=0.02)
    for yy in np.arange(LAND + 0.25, LAND + 3.6, 0.22): px, pz = Rs(0, 0.13); m.box((px, yy, pz), (4.4, 0.05, 0.04) if sd > 0 else (4.4, 0.05, 0.04), hexcol("#8f959b"), yaw=sd * np.pi / 2)
    panel(m, Rs, 0, 0.16, LAND + 3.7, 4.9, 0.45, 0.32, ALU, sd * np.pi / 2)                    # 셔터 통
    for u in (-2.45, 2.45): panel(m, Rs, u, 0.08, LAND, 0.16, 3.7, 0.16, ALU, sd * np.pi / 2, e=0.02)
    sign_text(m, "소래포구 어시장", Rs, 0, 0.1, LAND + 4.3, 0.62, hexcol("#2a5aa6"), sd * np.pi / 2, depth=0.06)
# 뒷벽 바깥(북쪽 광장 쪽): 세로 골 판넬, 셔터 문 두 개, 벽에 붙은 선홈통, 실외기
SHUT = (-70.8, -49.6)
for X in np.arange(HX0 + 0.9, HX1 - 0.5, 0.8):
    if any(abs(X - sx) < 2.6 for sx in SHUT): continue
    m.box((X, LAND + 0.6, HZ0 - 0.02), (0.08, 3.3, 0.05), hexcol("#d7d3cb"))
for sx in SHUT:
    Rb = frame(sx, HZ0, np.pi)
    panel(m, Rb, 0, 0.06, LAND, 3.8, 3.3, 0.1, hexcol("#a9aeb3"), np.pi, e=0.02)
    for yy in np.arange(LAND + 0.25, LAND + 3.2, 0.22): px, pz = Rb(0, 0.13); m.box((px, yy, pz), (3.6, 0.05, 0.04), hexcol("#8f959b"), yaw=np.pi)
    panel(m, Rb, 0, 0.16, LAND + 3.3, 4.1, 0.4, 0.32, ALU, np.pi)
    for u in (-2.05, 2.05): panel(m, Rb, u, 0.08, LAND, 0.16, 3.3, 0.16, ALU, np.pi, e=0.02)
for X in (-81.2, -60.4, -39.6):
    m.beam((X, LAND + EAVE - 0.08, HZ0 - 0.95), (X, LAND + EAVE - 0.75, HZ0 - 0.12), 0.12, 0.12, hexcol("#c4c9cd"))
    m.cyl((X, HZ0 - 0.12), 0.07, 0.07, LAND + 0.2, LAND + EAVE - 0.7, hexcol("#c4c9cd"), seg=10)
    for yy in (1.4, 3.2): m.box((X, LAND + yy, HZ0 - 0.06), (0.2, 0.06, 0.14), ALU)
for X in (-86.0, -55.0):                                                                  # 실외기 두 대
    cbox(m, (X, LAND, HZ0 - 0.55), (1.1, 0.85, 0.6), hexcol("#e9e9e4"), e=0.04)
    flat(m, [(X - 0.12 + 0.28 * np.cos(t), LAND + 0.45 + 0.28 * np.sin(t), HZ0 - 0.87) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], hexcol("#3b4148"))
    m.beam((X + 0.4, LAND + 0.6, HZ0 - 0.25), (X + 0.4, LAND + 0.6, HZ0 - 0.02), 0.05, 0.05, ALU)
# 좌판 두 줄 (가운데 통로): 원래 market_stall 과 똑같은 순서로 rnd 를 써서(생선·꽃게·대야 자리 그대로) 모양만 다듬어요
STALL_NAMES = ["소래수산", "바다수산", "포구수산", "새우수산", "회센터", "어시장수산", "구포수산", "소래회센터", "다래수산", "장수산"]
FISHC = [hexcol("#9fb0bb"), hexcol("#7a8c99"), hexcol("#c7cfd4")]
TANK2 = Mesh(); TANK2.box((0, 0, 0), (3.44, 0.9, 0.76), hexcol("#9cc6d8"))
def basin2(bx, y, bz, col, r=0.35, h=0.18):
    """빨간·파란 고무 대야: 둥근 바닥, 벌어진 옆면, 말린 테두리."""
    ring_lathe(m, bx, bz, [(0.02, y + 0.015), (r * 0.8, y + 0.015), (r, y + h), (r * 1.08, y + h + 0.02), (r * 0.98, y + h + 0.04)], col, seg=10,
               cols=[shade(col, 0.25), col, tint(col, 0.12), tint(col, 0.12)])
def styro(sx, y, sz, yaw, n):
    """스티로폼 상자 더미 (뚜껑 이음 줄, 맨 위는 빨간 테이프)."""
    for k in range(n):
        m.box((sx, y + k * 0.27, sz), (0.62, 0.26, 0.42), hexcol("#f4f4ef"), yaw=yaw)
        m.box((sx, y + k * 0.27 + 0.19, sz), (0.64, 0.03, 0.44), hexcol("#dcdcd4"), yaw=yaw)
    m.box((sx, y + n * 0.27 - 0.03, sz), (0.08, 0.04, 0.44), hexcol("#d9342b"), yaw=yaw)
def crate(cx, y, cz, yaw, col):
    """플라스틱 상자 (옆에 손잡이 구멍·가로 홈)."""
    cbox(m, (cx, y, cz), (0.56, 0.3, 0.38), col, yaw=yaw, e=0.03)
    R = frame(cx, cz, yaw)
    for v in (-1, 1):
        for yy in (0.08, 0.16):
            px, pz = R(0, v * 0.2); m.box((px, y + yy, pz), (0.44, 0.035, 0.04), shade(col, 0.35), yaw=yaw)
def stall(x, z, yaw, idx, w=4.0, d=1.5, back_tank=False):
    """어시장 좌판: 스테인리스 진열대(굽·테두리·얼음), 간판 틀(받침판 기둥·테두리·글씨판), 빨간 갓 전등, 대야·상자."""
    R = frame(x, z, yaw); y = LAND
    s0 = rnd.r.bit_generator.state
    market_stall(Mesh(), x, z, yaw, rnd, y=y, w=w, d=d)                      # 원래 좌판이 rnd 를 쓰고 난 뒤 상태 (맞춰 보기용)
    s1 = rnd.r.bit_generator.state; rnd.r.bit_generator.state = s0
    for k in range(int(w / 0.5)):                                                                    # 생선 줄 (원래 자리 그대로)
        for j in range(2):
            fx, fz = R(-w / 2 + 0.3 + k * 0.5, -0.4 + j * 0.45)
            if rnd.chance(0.35): crab(m, fx, y + 0.8, fz, yaw + rnd.u(-0.5, 0.5))
            else: fish(m, fx, y + 0.8, fz, yaw + np.pi / 2 + rnd.u(-0.2, 0.2), rnd.pick(FISHC))
    for k in range(3):                                                                               # 앞 대야
        bx, bz = R(-w / 2 + 0.5 + k * 1.0, d / 2 + 0.5)
        col = rnd.pick([hexcol("#d9342b"), hexcol("#2f6db5"), hexcol("#d9342b")])
        basin2(bx, y, bz, col)
        if rnd.chance(0.7):
            for _ in range(3): crab(m, bx + rnd.u(-0.12, 0.12), y + 0.08, bz + rnd.u(-0.12, 0.12), rnd.u(0, 6))
    sc = rnd.pick([hexcol("#f2c230"), hexcol("#2f6db5"), hexcol("#d9342b"), hexcol("#2a9d8f")])
    if rnd.r.bit_generator.state != s1:
        print("  [경고] market_stall 의 rnd 사용이 바뀌었어요 — 원래 상태로 맞춰요"); rnd.r.bit_generator.state = s1
    steel, steel2, ice = hexcol("#b9c0c6"), hexcol("#9aa3ab"), hexcol("#dfeef3")
    # 진열대: 어두운 굽 + 모서리 깎은 몸통 + 얼음 + 테두리
    m.box((x, y, z), (w - 0.16, 0.12, d - 0.16), hexcol("#5d646b"), yaw=yaw)
    cbox(m, (x, y + 0.12, z), (w, 0.62, d), steel, yaw=yaw, e=0.05)
    m.box((x, y + 0.74, z), (w - 0.1, 0.05, d - 0.1), ice, yaw=yaw)
    for v0, v1 in ((-(d / 2 - 0.05), -0.05), (0.05, d / 2 - 0.05)):                                    # 봉긋한 얼음 두 둑
        vm = (v0 + v1) / 2
        for va, ya, vb, yb in ((v0, 0.79, vm, 0.83), (vm, 0.83, v1, 0.79)):
            m.quad(P3(R, -w / 2 + 0.05, va, y + ya), P3(R, w / 2 - 0.05, va, y + ya), P3(R, w / 2 - 0.05, vb, y + yb), P3(R, -w / 2 + 0.05, vb, y + yb), tint(ice, 0.35))
    for u in (-w / 3, w / 3 - 0.2):                                                                   # 노란 값표
        px, pz = R(u, -d / 2 + 0.12); m.box((px, y + 0.8, pz), (0.16, 0.11, 0.03), hexcol("#f2d43a"), yaw=yaw)
    for v in (-1, 1):
        px, pz = R(0, v * (d / 2 - 0.03)); m.box((px, y + 0.74, pz), (w, 0.1, 0.06), tint(steel, 0.25), yaw=yaw)
    px, pz = R(0, -d / 2 - 0.015); m.box((px, y + 0.16, pz), (0.05, 0.5, 0.04), steel2, yaw=yaw)              # 통로 쪽 판 이음 줄
    px, pz = R(0, -d / 2 - 0.02); m.box((px, y + 0.6, pz), (w - 0.16, 0.08, 0.05), sc, yaw=yaw)        # 값표 띠
    # 간판 틀: 받침판 + 네모 철 기둥 + 위 가로대
    pv = -d / 2 - 0.1
    for u in (-w / 2 + 0.1, w / 2 - 0.1):
        px, pz = R(u, pv); m.box((px, y, pz), (0.2, 0.04, 0.2), steel2, yaw=yaw)
        m.beam((px, y, pz), (px, y + 2.92, pz), 0.08, 0.08, steel2)
    a, b = R(-w / 2 + 0.1, pv), R(w / 2 - 0.1, pv); m.beam((a[0], y + 2.9, a[1]), (b[0], y + 2.9, b[1]), 0.07, 0.07, steel2)
    panel(m, R, 0, pv, y + 2.25, w, 0.6, 0.1, sc, yaw)
    border(m, R, 0, pv - 0.06, y + 2.25, w, 0.6, 0.05, 0.04, hexcol("#f8f6ee"), yaw, front=-1)
    px, pz = R(0.2, pv - 0.06); m.box((px, y + 2.36, pz), (w * 0.64, 0.38, 0.04), hexcol("#f8f6ee"), yaw=yaw)
    dark = shade(sc, 0.35) if sc[0] + sc[1] < 1.4 else hexcol("#2b2b2b")
    sign_text(m, STALL_NAMES[idx % len(STALL_NAMES)], R, 0.2, pv - 0.09, y + 2.42, 0.25, dark, yaw + np.pi, depth=0.04, ring_n=10, stroke=0.12)
    px, pz = R(0, pv + 0.06); m.box((px, y + 2.36, pz), (w * 0.64, 0.38, 0.04), hexcol("#f8f6ee"), yaw=yaw)  # 뒷면 글씨판
    if not back_tank: sign_text(m, STALL_NAMES[(idx + 3) % len(STALL_NAMES)], R, 0, pv + 0.09, y + 2.42, 0.25, dark, yaw, depth=0.04, ring_n=10, stroke=0.12)
    fx, fz = R(-w / 2 + 0.42, pv - 0.08); fc = hexcol("#f8f6ee")                                     # 물고기 그림 (간판 왼쪽)
    tm = Mesh(); flat(tm, [(np.cos(t) * 0.17, 0.12 + np.sin(t) * 0.08, 0) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], fc)
    tm.tri((-0.12, 0.12, 0), (-0.27, 0.22, 0), (-0.27, 0.02, 0), fc); tm.tri((0.1, 0.14, 0.001), (0.12, 0.16, 0.001), (0.12, 0.13, 0.001), dark)
    place(m, tm, fx, y + 2.33, fz, yaw + np.pi)
    # 전등: 간판 기둥에서 진열대 위로 뻗은 팔 + 가로대 + 빨간 갓 전등 두 개
    for u in (-w / 4, w / 4):
        a, b = R(u, pv + 0.05), R(u, 0.0); m.beam((a[0], y + 2.3, a[1]), (b[0], y + 2.3, b[1]), 0.04, 0.04, steel2)    # 간판에서 뻗은 팔
        lx, lz = b
        m.beam((lx, y + 2.2, lz), (lx, y + 2.3, lz), 0.03, 0.03, hexcol("#2b2b2b"))
        ring_lathe(m, lx, lz, [(0.03, y + 2.22), (0.09, y + 2.18), (0.16, y + 2.06)], hexcol("#d9342b"), seg=12)
        sphere(m, lx, y + 2.09, lz, 0.06, hexcol("#fff1c2"), seg=8, rings=3)
    # 대야 옆: 스티로폼 상자 더미와 파란 상자
    sx, sz = R(w / 2 - 0.42, d / 2 + 0.45)
    styro(sx, y, sz, yaw + dr_u(-0.08, 0.08), 2 + int(drng.integers(0, 2)))
    if idx % 3 == 1:
        cx_, cz_ = R(-w / 2 - 0.02, -d / 2 - 0.45); crate(cx_, y, cz_, yaw + dr_u(-0.2, 0.2), hexcol("#2f6db5"))
    if back_tank:                                                                                    # 벽 쪽 활어 수조 (유리는 movers 'glass')
        tv = 2.9; tx, tz = R(0, tv)
        m.box((tx, y, tz), (3.4, 0.08, 0.72), hexcol("#5d646b"), yaw=yaw)
        cbox(m, (tx, y + 0.08, tz), (3.56, 0.47, 0.84), steel, yaw=yaw, e=0.04)
        for u in (-0.85, 0.85):
            px, pz = R(u, tv - 0.43); m.box((px, y + 0.15, pz), (1.5, 0.32, 0.04), tint(steel, 0.2), yaw=yaw)
        px, pz = R(0, tv + 0.36); m.box((px, y + 0.55, pz), (3.44, 0.9, 0.04), hexcol("#6fa3bf"), yaw=yaw)       # 뒤판(물빛)
        px, pz = R(0, 0); m.quad(P3(R, -1.7, tv - 0.36, y + 1.3), P3(R, 1.7, tv - 0.36, y + 1.3), P3(R, 1.7, tv + 0.34, y + 1.3), P3(R, -1.7, tv + 0.34, y + 1.3), hexcol("#7fb8cf"))
        for su in (-1, 1):
            for sv in (-1, 1):
                px, pz = R(su * 1.73, tv + sv * 0.39); m.beam((px, y + 0.55, pz), (px, y + 1.47, pz), 0.06, 0.06, ALU)
        for yy in (0.57, 1.45):
            a, b = R(-1.73, tv - 0.39), R(1.73, tv - 0.39); m.beam((a[0], y + yy, a[1]), (b[0], y + yy, b[1]), 0.06, 0.06, ALU)
        for su in (-1, 1):
            a, b = R(su * 1.73, tv - 0.39), R(su * 1.73, tv + 0.39); m.beam((a[0], y + 1.45, a[1]), (b[0], y + 1.45, b[1]), 0.06, 0.06, ALU)
        px, pz = R(-0.88, tv); m.box((px, y + 1.48, pz), (1.76, 0.05, 0.82), steel2, yaw=yaw)                  # 반쯤 덮은 뚜껑
        for q in range(3):
            fx_, fz_ = R(dr_u(-1.4, 1.4), tv + dr_u(-0.2, 0.2))
            fish(m, fx_, y + dr_u(0.62, 1.1), fz_, yaw + np.pi / 2 + dr_u(-0.5, 0.5), FISHC[int(drng.integers(0, 3))], L=0.42)
        a = P3(R, 1.4, tv + 0.2, y + 1.48); b = P3(R, 1.4, tv + 0.2, y + 2.6); c = P3(R, 1.4, 3.35, y + 2.6)
        tube(m, [a, b, c], [0.045, 0.045, 0.045], hexcol("#2f6db5"), n=8)                                  # 물 대는 파란 관
        px, pz = R(1.0, tv + 0.25); m.box((px, y + 1.48, pz), (0.32, 0.18, 0.22), hexcol("#2f4f7f"), yaw=yaw)   # 산소 펌프
        tube(m, [P3(R, 0.9, tv + 0.25, y + 1.6), P3(R, 0.6, tv + 0.1, y + 1.62), P3(R, 0.5, tv, y + 0.9)], [0.015] * 3, hexcol("#e9e9e4"), n=5)
        PARTS.append((f"htank{idx}", "tank2", TANK2, (tx, y + 0.55, tz), yaw, {"kind": "glass"}))
for k, X in enumerate(np.arange(HX0 + 3.0, HX1 - 2.5, 4.3)):
    stall(X, -68.2, np.pi, 2 * k, back_tank=True)
    stall(X, -61.0, 0.0, 2 * k + 1)
# 통로 바닥 호스 (노란 물 호스가 둥글게 감긴 것)
for hxp, hzp in ((-80.3, -64.0), (-48.6, -65.1), (-36.0, -64.2)):
    pts = [(hxp + 0.28 * np.cos(t), LAND + 0.035 + 0.011 * t, hzp + 0.28 * np.sin(t)) for t in np.linspace(0, 6 * np.pi, 31)]
    pts += [(hxp + 0.28 + 0.4, LAND + 0.035, hzp + 0.25), (hxp + 1.4, LAND + 0.035, hzp + 0.5)]
    tube(m, pts, [0.035] * len(pts), hexcol("#e8c23a"), n=6)
# 상인과 손님
for k, X in enumerate(np.arange(HX0 + 3.0, HX1 - 2.5, 6.8)):
    standing_person(m, X + 0.4, LAND, -69.9, -np.pi / 2, hexcol("#f2efe6"), hexcol("#3a3f4a"), skin=SKIN[k % 3], hair=HAIR[k % 4],
                    style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol(rnd.pick(["#2f6db5", "#d9342b", "#2a9d8f"])),
                    boots=hexcol("#e8c23a") if k % 2 else hexcol("#2f2f35"), pose=k % 2)
    standing_person(m, X + 2.0, LAND, -62.6, -np.pi / 2, hexcol("#f2efe6"), hexcol("#3a3f4a"), skin=SKIN[(k + 1) % 3], hair=HAIR[(k + 2) % 4],
                    style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol(rnd.pick(["#2f6db5", "#d9342b", "#2a9d8f"])),
                    boots=hexcol("#2f2f35"), pose=1 if k % 3 == 0 else 0)
for k in range(14):
    X = rnd.u(HX0 + 2, HX1 - 2); z = rnd.pick([-65.3, -58.2]) + rnd.u(-0.4, 0.4)
    crowd_person(m, X, z, rnd.pick([np.pi / 2, -np.pi / 2]) + rnd.u(-0.4, 0.4), rnd, y=LAND)
# 시장 앞 광장: 파라솔 노점 · 통발 · 화물차
def parasol(X, z, col, R1=1.85):
    """노점 파라솔: 16쪽 천(색·흰색 번갈아), 가장자리 물결 술, 살대, 꼭지 구슬, 무거운 받침."""
    white = hexcol("#f8f6ee"); n = 16; ya, ym, ye = LAND + 2.95, LAND + 2.68, LAND + 2.36
    cbox(m, (X, LAND, z), (0.5, 0.12, 0.5), hexcol("#4a5058"), e=0.04)
    m.cyl((X, z), 0.09, 0.07, LAND + 0.12, LAND + 0.3, hexcol("#4a5058"), seg=12)
    m.cyl((X, z), 0.035, 0.035, LAND + 0.3, ya + 0.05, hexcol("#c9ccd1"), seg=10)
    m.cyl((X, z), 0.06, 0.06, LAND + 1.95, LAND + 2.05, hexcol("#8f959b"), seg=10)
    for j in range(n):
        a0, a1 = 2 * np.pi * j / n, 2 * np.pi * (j + 1) / n; c = col if j % 2 else white
        P = lambda a, r, y: (X + r * np.cos(a), y, z + r * np.sin(a))
        m.tri((X, ya, z), P(a0, 0.95, ym), P(a1, 0.95, ym), c)
        m.quad(P(a0, 0.95, ym), P(a0, R1, ye), P(a1, R1, ye), P(a1, 0.95, ym), c)
        m.quad(P(a0, R1, ye), P(a0, R1, ye - 0.12), P(a1, R1, ye - 0.12), P(a1, R1, ye), c)       # 술 (드리운 천)
        m.tri(P(a0, R1, ye - 0.12), P((a0 + a1) / 2, R1, ye - 0.22), P(a1, R1, ye - 0.12), c)
        if j % 2 == 0: m.beam(P(a0, 0.05, LAND + 2.02), P(a0, R1 * 0.97, ye - 0.04), 0.025, 0.025, hexcol("#8f959b"))   # 살대
    sphere(m, X, ya + 0.06, z, 0.06, hexcol("#f2f2ee"), seg=10, rings=5)
def cart(X, z):
    """얼음 진열 수레: 굽 + 모서리 깎은 스테인리스 몸통 + 얼음 + 테두리 + 작은 바퀴."""
    steel = hexcol("#b9c0c6")
    m.box((X, LAND + 0.1, z), (2.45, 0.06, 0.65), hexcol("#5d646b"))
    for su in (-1, 1):
        for sv in (-1, 1):
            m.cyl((X + su * 1.1, z + sv * 0.28), 0.05, 0.05, LAND, LAND + 0.1, hexcol("#2b2b2b"), seg=8)
    cbox(m, (X, LAND + 0.13, z), (2.6, 0.56, 0.8), steel, e=0.05)
    m.box((X, LAND + 0.69, z), (2.5, 0.06, 0.7), hexcol("#dfeef3"))
    for sv in (-1, 1): m.box((X, LAND + 0.69, z + sv * 0.37), (2.6, 0.1, 0.06), tint(steel, 0.25))
    for su in (-1, 1): m.box((X + su * 1.27, LAND + 0.69, z), (0.06, 0.1, 0.68), tint(steel, 0.25))
    for u in (-0.65, 0.65): m.box((X + u, LAND + 0.2, z - 0.415), (0.05, 0.42, 0.04), hexcol("#9aa3ab"))
for k, X in enumerate(np.arange(-88, -32, 7.0)):
    z = -47.5
    col = hexcol(["#d9342b", "#2f6db5", "#f2c230", "#2a9d8f"][k % 4])
    parasol(X, z, col)
    for j in range(3):
        bx = X - 1.1 + j * 1.1; basin2(bx, LAND, z + 0.8, hexcol("#d9342b") if j != 1 else hexcol("#2f6db5"), r=0.4, h=0.22)
        if j != 1:
            for _ in range(2): crab(m, bx + rnd.u(-0.12, 0.12), LAND + 0.1, z + 0.8 + rnd.u(-0.12, 0.12), rnd.u(0, 6))
        else:
            for _ in range(3): fish(m, bx + rnd.u(-0.1, 0.1), LAND + 0.12, z + 0.8 + rnd.u(-0.1, 0.1), rnd.u(0, 6), hexcol("#9fb0bb"), L=0.35)
    cart(X, z - 0.6)
    for j in range(4): fish(m, X - 0.9 + j * 0.6, LAND + 0.75, z - 0.6, np.pi / 2, hexcol(rnd.pick(["#9fb0bb", "#c7cfd4", "#d9a86a"])), L=0.42)
    if k % 2 == 0:
        standing_person(m, X + 0.2, LAND, z - 1.4, -np.pi / 2, hexcol("#e9e5d8"), hexcol("#3a3f4a"), skin=SKIN[k % 3], hair=HAIR[k % 4],
                        style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol("#2f6db5"), boots=hexcol("#e8c23a"), cap=hexcol("#d9342b") if k % 4 == 0 else None)
for k, X in enumerate((-115.0, -100.0, -20.0, 0.0, 65.0)):
    truck(m, X, zc(X) - 41.6, np.pi if k % 2 else 0.0, col=hexcol("#2f6db5") if k != 3 else hexcol("#e9e9e4"), y=LAND)
for X in np.arange(-196, XE - 2, 9.0):                                                # 산책로: 통발 더미, 그물, 부표
    if any(abs(X - p) < 4 for p, s in PONTOONS if s == -1) or abs(X - BX) < 6: continue
    z = zc(X) - 29.5
    r = rnd.i(4)
    if r == 0:
        for j in range(3):
            for i in range(2 - j // 2): crab_trap(m, X + i * 0.75 + j * 0.2, LAND + (j // 2) * 0.5, z + (j % 2) * 0.62, 0.0, hexcol("#3d8a4a"))
    elif r == 1: net_pile(m, X, LAND, z, hexcol(rnd.pick(["#2f7f74", "#c9682c", "#2f6db5"])), r=1.0)
    elif r == 2:
        for j in range(5): buoy(m, X + (j % 3) * 0.6, LAND, z + (j // 3) * 0.6, hexcol(rnd.pick(["#f06a2a", "#f2f2ee", "#f2c230"])))
    else: bench2(X, z, 0.0)
for X in np.arange(-190, XE, 18.0):                                                  # 가로등
    if BX - 4 < X < BX + 20: continue
    lamp2(X, zc(X) - 24.6); lamp2(X + 9, zc(X + 9) + 24.6)
for X in (-170, -60, 60): sitting_gull(X + 0.0, LAND + 1.2, zc(X) - QUAY - 0.25, 0.4)

# ── 남쪽: 횟집 거리 ─────────────────────────────────────────────────
TANK = Mesh()
TANK.box((0, 0, 0), (1.8, 1.0, 1.0), hexcol("#9cc6d8"))
WALLS = ["#f2efe6", "#e8e1d0", "#dfe7ec", "#f4e9d8", "#e9ecef", "#efe0d6"]
SIGNS = ["#c8312c", "#2f5f8f", "#e9a21f", "#1f7a5a", "#7a3b8f", "#c8312c"]
SHOP_NAMES = ["소래회센터", "바다수산", "포구회센터", "새우수산", "어시장회센터", "소래수산", "바다회센터", "구포수산", "회센터", "포구수산",
              "장수산", "다래회센터", "새우바다"]
ALU2, STEEL1 = hexcol("#9aa3ab"), hexcol("#b9c0c6")
def awning(X, fz, col, w=11.2, n=8):
    """줄무늬 천 차양: 살짝 볼록한 천, 앞에 늘어진 물결 술, 양 끝 옆판, 밑의 철 까치발."""
    white = hexcol("#f8f6ee"); prof = [(0.1, 2.97), (0.62, 2.88), (1.15, 2.7), (1.7, 2.44)]   # (벽에서 나온 거리, 높이)
    sw = w / n
    for j in range(n):
        c = col if j % 2 else white; u0 = -w / 2 + j * sw; u1 = u0 + sw
        for (va, ya), (vb, yb) in zip(prof[:-1], prof[1:]):
            m.quad((X + u0, LAND + ya, fz - va), (X + u1, LAND + ya, fz - va), (X + u1, LAND + yb, fz - vb), (X + u0, LAND + yb, fz - vb), c)
        ve, ye = prof[-1]
        m.quad((X + u0, LAND + ye, fz - ve), (X + u1, LAND + ye, fz - ve), (X + u1, LAND + ye - 0.2, fz - ve), (X + u0, LAND + ye - 0.2, fz - ve), c)
        for q in range(2):                                                                    # 물결 술 (한 줄에 둥근 혀 두 개)
            ua, ub = u0 + q * sw / 2, u0 + (q + 1) * sw / 2
            m.quad((X + ua, LAND + ye - 0.2, fz - ve), (X + ub, LAND + ye - 0.2, fz - ve), (X + ub - sw * 0.08, LAND + ye - 0.29, fz - ve), (X + ua + sw * 0.08, LAND + ye - 0.29, fz - ve), c)
    for s_ in (-1, 1):                                                                        # 옆판
        uu = X + s_ * w / 2; ve, ye = prof[-1]
        flat(m, [(uu, LAND + 2.55, fz - 0.1)] + [(uu, LAND + y_, fz - v_) for v_, y_ in prof] + [(uu, LAND + ye - 0.2, fz - ve)], col)
    for u in (-w / 2 + 0.4, 0.0, w / 2 - 0.4):                                                 # 까치발
        m.beam((X + u, LAND + 2.2, fz - 0.06), (X + u, LAND + prof[-1][1] - 0.04, fz - prof[-1][0] + 0.05), 0.05, 0.05, hexcol("#3b4148"))
        m.beam((X + u, LAND + prof[0][1] - 0.04, fz - 0.06), (X + u, LAND + prof[-1][1] - 0.04, fz - prof[-1][0] + 0.05), 0.05, 0.05, hexcol("#3b4148"))
def shop_tank(tx, tz):
    """횟집 앞 수조 받침과 틀 (유리 상자 TANK 는 movers 'glass'): 스테인리스 장, 알루미늄 모서리 기둥·테, 물낯, 뚜껑, 물 관·산소 펌프."""
    m.box((tx, LAND, tz), (1.8, 0.1, 1.0), hexcol("#5d646b"))
    cbox(m, (tx, LAND + 0.1, tz), (1.94, 0.5, 1.12), STEEL1, e=0.04)
    for u in (-0.45, 0.45): m.box((tx + u, LAND + 0.17, tz - 0.565), (0.82, 0.34, 0.04), tint(STEEL1, 0.2))
    m.quad((tx - 0.88, LAND + 1.45, tz - 0.48), (tx + 0.88, LAND + 1.45, tz - 0.48), (tx + 0.88, LAND + 1.45, tz + 0.48), (tx - 0.88, LAND + 1.45, tz + 0.48), hexcol("#7fb8cf"))
    m.box((tx, LAND + 0.6, tz + 0.47), (1.78, 0.98, 0.04), hexcol("#6fa3bf"))                # 뒤판(물빛)
    for su in (-1, 1):
        for sv in (-1, 1): m.beam((tx + su * 0.93, LAND + 0.6, tz + sv * 0.53), (tx + su * 0.93, LAND + 1.62, tz + sv * 0.53), 0.06, 0.06, ALU2)
    for yy in (0.62, 1.6): m.beam((tx - 0.93, LAND + yy, tz - 0.53), (tx + 0.93, LAND + yy, tz - 0.53), 0.06, 0.06, ALU2)
    for su in (-1, 1): m.beam((tx + su * 0.93, LAND + 1.6, tz - 0.53), (tx + su * 0.93, LAND + 1.6, tz + 0.53), 0.06, 0.06, ALU2)
    m.box((tx + 0.45, LAND + 1.62, tz), (0.96, 0.07, 1.1), STEEL1)
    m.box((tx + 0.5, LAND + 1.69, tz + 0.2), (0.34, 0.2, 0.24), hexcol("#2f4f7f"))
    tube(m, [(tx + 0.4, LAND + 1.78, tz + 0.2), (tx + 0.1, LAND + 1.8, tz + 0.1), (tx - 0.1, LAND + 1.0, tz)], [0.015] * 3, hexcol("#e9e9e4"), n=5)
    return (tx - 0.6, LAND + 1.62, tz + 0.35)
for k, X in enumerate(np.arange(-190, 22, 13.0)):
    z = zc(X) + 31.5 + 7.0; fl = 2 + (k % 3 == 0) + (k % 5 == 1)
    wc, sc = hexcol(WALLS[k % 6]), hexcol(SIGNS[k % 6])
    ends = (((-1, 0),) if k == 0 else ()) + (((1, 0),) if X + 13.0 >= 22 else ())
    R, H = building(X, z, 12.0, 14.0, fl, wc, hexcol("#8e8a82"), yaw=0.0, fh=3.4, framed=((0, -1),), faces=((0, 1), (0, -1)) + ends)
    fz = z - 7.05
    m.box((X, LAND, fz), (10.5, 2.9, 0.08), hexcol("#7aa3b8"))                         # 1층 유리문
    for u in np.linspace(-5.25, 5.25, 7): m.box((X + u, LAND, fz - 0.03), (0.09, 2.9, 0.14), ALU2)   # 유리 칸 살
    m.box((X, LAND + 2.2, fz - 0.03), (10.5, 0.08, 0.14), ALU2)
    m.box((X, LAND, fz - 0.04), (10.6, 0.3, 0.16), hexcol("#5d646b"))                    # 아래 걸레받이
    m.box((X, LAND + 2.9, fz + 0.0), (10.9, 0.16, 0.2), shade(wc, 0.2))                 # 문 위 인방
    for u in (-0.2, 0.2): m.box((X + u, LAND + 0.85, fz - 0.14), (0.04, 0.6, 0.05), hexcol("#d9dde2"))   # 가운데 문 손잡이
    # 간판: 모서리 깎은 판 + 흰 테 + 흰 글씨 (가게 이름) + 오른쪽 전화번호 띠
    RS = frame(X, fz, 0.0)
    panel(m, RS, 0, -0.14, LAND + 3.0, 11.6, 1.15, 0.2, sc, 0.0)
    border(m, RS, 0, -0.26, LAND + 3.0, 11.6, 1.15, 0.07, 0.05, hexcol("#f8f6ee"), 0.0, front=-1)
    name = SHOP_NAMES[k % len(SHOP_NAMES)]
    tcol = hexcol("#f8f6ee") if k % 6 != 2 else hexcol("#7a2a1f")
    sign_text(m, name, RS, -0.9, -0.28, LAND + 3.2, 0.68, tcol, np.pi, depth=0.07)
    fc = hexcol("#f8f6ee"); tm = Mesh()
    flat(tm, [(np.cos(t) * 0.42, np.sin(t) * 0.2, 0) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)], fc)     # 물고기 그림
    tm.tri((-0.3, 0, 0), (-0.68, 0.24, 0), (-0.68, -0.24, 0), fc); tm.tri((0.22, 0.05, 0.01), (0.28, 0.1, 0.01), (0.28, 0.02, 0.01), sc)
    fx_, fz_ = RS(4.3, -0.3); place(m, tm, fx_, LAND + 3.68, fz_, np.pi)
    panel(m, RS, 4.3, -0.27, LAND + 3.14, 1.9, 0.16, 0.04, tint(sc, 0.75), 0.0, e=0.02)
    awning(X, fz - 0.02, sc)
    for j, u in enumerate((-3.6, 3.6)):                                               # 수족관 (유리) + 받침 + 안의 물고기
        tx, tz = X + u, fz - 2.6
        pipe0 = shop_tank(tx, tz)
        PARTS.append((f"tank{k}_{j}", "tank", TANK, (tx, LAND + 0.6, tz), 0.0, {"kind": "glass"}))
        for q in range(4):
            fish(m, tx + rnd.u(-0.6, 0.6), LAND + 0.7 + rnd.u(0, 0.5), tz + rnd.u(-0.3, 0.3), rnd.u(0, 6),
                 hexcol(rnd.pick(["#9fb0bb", "#d98a6a", "#c7cfd4", "#5a6d7a"])), L=0.4)
        if j == 0: crab(m, tx + 0.3, LAND + 0.62, tz, 1.0)
        tube(m, [pipe0, (pipe0[0], LAND + 2.02, pipe0[2]), (pipe0[0], LAND + 2.02, fz - 0.1)], [0.04] * 3, hexcol("#2f6db5"), n=8)   # 물 대는 파란 관
    if k % 2 == 0:                                                                    # 호객하는 주인
        standing_person(m, X, LAND, fz - 2.2, np.pi / 2, hexcol("#f2efe6"), hexcol("#2f3b4c"), skin=SKIN[k % 3], hair=HAIR[k % 4],
                        style=rnd.pick(HAIR_STYLES), sleeve="long", apron=hexcol(SIGNS[k % 6]), pose=1)
    if k % 2 == 1:                                                                    # 세로 돌출 간판 (위층 모서리)
        sx_, sy_ = X + 5.5, LAND + 4.3; chars = ["수산", "회센터"][(k // 2) % 2]
        cbox(m, (sx_, sy_, fz - 0.55), (0.24, 2.5, 1.0), sc, e=0.04, bottom=True)
        for sd in (-1, 1):
            Rv = frame(sx_ + sd * 0.12, fz - 0.55, sd * np.pi / 2)
            border(m, Rv, 0, 0.02, sy_, 1.0, 2.5, 0.06, 0.04, hexcol("#f8f6ee"), sd * np.pi / 2, front=1)
            for q, ch in enumerate(chars):
                yq = sy_ + 2.35 - (q + 1) * 0.66 - q * 0.1 - (3 - len(chars)) * 0.38
                sign_text(m, ch, Rv, 0, 0.04, yq, 0.62, hexcol("#f8f6ee"), sd * np.pi / 2, depth=0.05)
        for yy in (0.3, 2.1): m.beam((sx_, sy_ + yy, fz - 0.05), (sx_, sy_ + yy, fz + 0.06), 0.08, 0.08, hexcol("#3b4148"))
    # 옥상: 스테인리스 물탱크와 실외기 (걸어 다니며 거의 안 보여서 간단히)
    yr = LAND + H
    m.box((X - 3, yr, z + 3), (1.2, 0.35, 1.2), hexcol("#5d646b"))
    m.cyl((X - 3, z + 3), 0.65, 0.6, yr + 0.35, yr + 1.75, STEEL1, seg=10, top=hexcol("#9aa3ab"))
    cbox(m, (X + 3, yr, z + 3), (1.2, 0.9, 0.7), hexcol("#e9e9e4"), e=0.05)
    flat(m, [(X + 2.85 + 0.3 * np.cos(t), yr + 0.45 + 0.3 * np.sin(t), z + 3 - 0.38) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], hexcol("#3b4148"))
# 남쪽 공원 나무와 벤치
for k in range(16):
    x = rnd.u(34, XE - 3); z = rnd.u(zc(x) + 33, ZS - 3)
    if abs(x - BX) < 4 and z < zc(BX) + 37: continue
    tree(m, x, z, rnd, y=LAND)
for X in np.arange(36, XE, 12.0): bench2(X, zc(X) + 25.5, np.pi)
def tree_pit(x, z, r=.75):
    """돌바닥에 선 나무의 흙자리: 쇠 덮개와 테두리 돌"""
    m.box((x, LAND - .1, z), (2 * r + .24, .125, 2 * r + .24), tagged(hexcol("#a8a498"), 121)); m.box((x, LAND, z), (2 * r, .04, 2 * r), tagged(hexcol("#4b3f33"), 111))
    for k in range(-3, 4): m.box((x + k * r / 3.6, LAND + .02, z), (.05, .035, 2 * r), tagged(hexcol("#3d4042"), 116))
def planter(x, z, yaw, hue):
    """길가의 돌 화단: 낮은 돌 테두리 속 흙과 꽃 덤불"""
    m.box((x, LAND, z), (2.0, .40, .95), tagged(hexcol("#b3aea2"), 121), yaw=yaw); m.box((x, LAND + .40, z), (1.76, .02, .71), tagged(hexcol("#5a4838"), 111), yaw=yaw)
    for u in (-.55, 0., .55): bush_mark(m, x + np.cos(yaw) * u, LAND + .38, z - np.sin(yaw) * u, .36, "azalea" if hue % 3 else "shrub", .9)
for k, x in enumerate(np.linspace(-190, 100, 23)): z = -50.5 + _cr.uniform(-.3, .3); tree_pit(x, z); tree_mark(m, x, LAND, z, 6.6 * _cr.uniform(.9, 1.1), "ginkgo")
for (xa, za), (xb, zb), n_ in (((-188, -36.4), (-64, -32.4), 13), ((-58, -32.1), (8, -29.9), 7), ((14, -29.6), (100, -24.4), 9)):
    for k in range(n_ + 1):
        t_ = k / n_; x, z = xa + (xb - xa) * t_, za + (zb - za) * t_
        if abs(x - BX) > 6: planter(x, z, -np.arctan2(zb - za, xb - xa), k)
# 북쪽 광장 나무
for x, z in ((-110, -66), (-100, -70), (-20, -66), (-10, -58), (0, -70), (20, -62), (60, -66), (80, -58), (95, -70)):
    tree(m, x, z, rnd, y=LAND); tree_pit(x, z, .9)

# ── 걷는 사람들 ─────────────────────────────────────────────────────
def free(x, z):
    return not (abs(x - BX) < 3.5 and abs(z - zc(BX)) < QUAY + 13)
placed = 0
while placed < 34:
    x = rnd.u(X0 + 6, XE - 6); s = rnd.pick([-1, 1]); off = rnd.u(QUAY + 2.0, 30.0) if s < 0 else rnd.u(QUAY + 1.5, 30.0)
    z = zc(x) + s * off
    if not free(x, z) or any(abs(x - p) < 2 for p, _ in PONTOONS): continue
    crowd_person(m, x, z, rnd.u(0, 2 * np.pi), rnd, y=LAND); placed += 1
for k in range(4): crowd_person(m, BX + rnd.u(-0.8, 0.8), BZ + rnd.u(-15, 15), rnd.pick([np.pi / 2, -np.pi / 2]), rnd, y=DECK + 0.04)
for k in range(5): crowd_person(m, -130 + rnd.u(-12, 12), TZ + rnd.u(3.5, 6), rnd.u(0, 6), rnd, y=LAND)
for k in range(6):
    x = rnd.u(XE + 8, X1 - 10); crowd_person(m, x, zc(x) - QUAY - 2.0, rnd.pick([0.0, np.pi]), rnd, y=LAND)
crowd_person(m, -38, zc(-40) - 12.8, 0.3, rnd, y=PY)                            # 부잔교 위
crowd_person(m, -101, zc(-100) - 12.6, 2.0, rnd, y=PY, pose=1)

out = sys.argv[1] if len(sys.argv) > 1 else "sorae.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
m.save(out, "sorae-walk")
from retile_glb import retile; retile(out)   # 120 m 칸으로 나눠 화면 밖 칸은 안 그리게 (tools/retile_glb.py)

# ── 걸어 보기 장소 ───────────────────────────────────────────────────
# 찻길을 달리는 차 (물길을 따라 굽은 길, 오른쪽 통행: 동쪽으로 = 남쪽 차선)
CAR = {nm: build(car, kd, hexcol(cl)) for nm, kd, cl in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_b", "sedan", "#2f4f7f"),
                                                       ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#3f9a5a"))}
RUN = ["car_w", "bus", "taxi", "car_b", "car_s", "car_w", "taxi", "car_s", "car_b"]
for li, (yaw, xs0, off, names, spd) in enumerate(((0.0, XA + 5, 33.2, RUN, 9.0), (np.pi, XB - 5, 36.6, RUN[::-1], 9.5))):
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], (xs0, LAND, zc(xs0) - off), yaw, {"kind": "drive", "len": XB - XA - 10, "speed": spd,
                      "phase": (j + 0.3 * li) / len(names), "half": 5.5 if nm == "bus" else 2.3, "lane": li, "wave": [5.0, 110.0]}))
# 산책로를 걷는 사람들 (팔다리를 흔들며 오가요)
WALKS = []
for x0, L, s_, off in ((-150.0, 36.0, -1, 26.0), (-92.0, 30.0, -1, 28.5), (-20.0, 34.0, -1, 27.0), (-140.0, 40.0, 1, 27.5), (55.0, 36.0, 1, 26.5), (100.0, 30.0, 1, 28.0)):
    xm = x0 + L / 2; WALKS.append((x0, zc(xm) + s_ * off, -np.arctan2(zc(x0 + L) - zc(x0), L), L))
add_walkers(PARTS, WALKS, rnd, y=LAND)
def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
SPOTS = {
    "start": sp(-112.0, LAND, zc(-112) - 27.0),
    "train": sp(-128.0, LAND, TZ + 4.5),
    "market": sp(-52.0, LAND, -58.6),
    "port": sp(-40.0 + 3.0, PY, zc(-40) - POFF),
    "bridge": sp(BX, DECK + 0.04, BZ),
    "saltpan": sp(174.0, LAND, -60.5 + DZ),
    "museum": sp(-117.0, LAND, -62.0),
    "shrimp": sp(-150.0 + 1.0, PY, zc(-150) - POFF),
    "muja": sp(200.0, LAND, PZ[-1] + 2.5),
    "wetland": sp(190.0, LAND + 0.3, 44.0 - 4.0 * 30.0 / 65.0),
}
# 둘레 땅(들판)에서 모형 자리와 물길(양쪽 갓돌까지)을 오려 내요
Q = QUAY + 0.5
xw = np.arange(XA, X0 + 0.01, 20.0); xe = np.arange(X1, XB + 0.01, 20.0)
hole = ([[float(x), round(float(zc(x) - Q), 2)] for x in xw] + [[X0, ZN], [XE, ZN], [XE, ZNE], [X1, ZNE]] + [[float(x), round(float(zc(x) - Q), 2)] for x in xe]
        + [[float(x), round(float(zc(x) + Q), 2)] for x in xe[::-1]] + [[X1, ZS], [X0, ZS]] + [[float(x), round(float(zc(x) + Q), 2)] for x in xw[::-1]])
extras = {"water": WY, "minWalkY": -0.55, "spots": SPOTS, "backdrop": "towers",
          "fences": WK.RAILS,                                                    # 난간을 뚫고 물가로 나가지 않게
          "ground": {"y": LAND - 0.02, "color": "#93a873", "hole": hole}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "sorae-movers.glb"), "sorae movers", extras)
