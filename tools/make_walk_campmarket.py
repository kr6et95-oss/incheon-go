"""부평 캠프마켓 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-06)

인터넷 사진(경인일보·인천투데이·중부일보 보도 사진, 인천시 캠프마켓 누리집)을 보고 모양을 맞춘 어림 모형이에요.
실제 배치·거리와 다를 수 있어요.
- 옛 정문: 회색 블록 담장 위 철조망(둥근 가시철사), 하얀 경비실, 차단기, 한글·영어 '정지 STOP' 표지판
- 허물어진 담장 자리: 역사 사진을 건 철망 담, 남은 담장 토막과 부서진 블록
- 조병창 주물공장: 크림색 벽, 네모 창 두 줄, 잿빛 박공지붕과 환기 지붕, 뒤로 솟은 가는 콘크리트 굴뚝 두 개
  (아직 정화 중인 D구역이라 철조망 철망 담 너머로만 볼 수 있어요)
- 미군 빵 공장(제빵공장): 넓고 낮은 평지붕 건물, 짐 싣는 문과 단, 빵 상자, 화물차
- 시민에게 열린 곳: 은행나무 길(가을), 잔디 운동장과 작은 골대, 천막·무대가 있는 광장, 벤치와 가로등
- 바깥 찻길과 횡단보도, 길 건너 아파트(배경)
움직이는 것(campmarket-movers.glb): 찻길의 차, 걷는 사람, 무대 깃발, 풍선, 까치.
좌표: x = 동쪽, z = 남쪽(찻길 쪽), 미터. 땅 높이 0.
사용: python make_walk_campmarket.py ../assets/walk/campmarket.glb
"""
import os, sys, numpy as np
from glbkit import Mesh, hexcol, mix, save_parts, tagged
from figures import standing_person, seated_person, sphere, lathe, ellipsoid, tube, flat, frame, SKIN, HAIR, HAIR_STYLES
from walkkit import (Rand, shade, tint, ground_rect, railing, tree, reeds, lamp, bench, crowd_person, place, scaled, cloth_flag,
                     tuft, wildflower, car, add_walkers, bicycle, truck, hangul_text, _GLYPHS, gull_wing, street_row)

rnd = Rand(39)
m = Mesh(); PARTS = []
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

X0, X1, Z0, Z1 = -150.0, 150.0, -125.0, 116.0
RA, RB = -620.0, 620.0                      # 찻길은 모형 밖 멀리까지 (차가 먼 곳에서 자연스럽게 사라지게)
WZ = 86.0                                   # 남쪽 담장 줄
GATE = (-6.0, 6.0)                          # 정문 자리
GAP = (18.0, 62.0)                          # 허문 담장 자리
DZ_FENCE = -30.0                            # D구역(정화 중) 철망 담
C = {k: hexcol(v) for k, v in dict(
    grass="#8fae62", grass2="#86a65a", grass3="#9bb86c", lawn="#83b356", lawn2="#7aaa4f", earth="#b7a27f", earth2="#a99472", dust="#c4b393",
    pave="#c9c1b0", pave2="#bfb6a4", walk="#d3cbb9", walk2="#c8c0ad", asphalt="#6f7378", asph2="#686c71", line="#f2f0ea", yellow="#f2c230",
    gravel="#cfc5b1", gravel2="#c4baa5", conc="#a8a49b", conc2="#9a968d", conc3="#b8b4ab", wire="#c9ccd0", steel="#7d8389",
    cream="#e6dcc6", cream2="#d8ccb2", stain="#bcae93", roof="#6d7074", roof2="#5d6064", win="#3a4550", wframe="#efe9dc",
    chim="#948b7e", chim2="#827a6e", soot="#4a4642", ply="#9a7a56", tarp="#eef0f1", tarp2="#d9dde0", blue="#3f78c8", blue2="#2f62a8",
    bake="#e9e1cf", bake2="#b98a5a", shutter="#c8ccd0", red="#c8322a", white="#f6f6f2").items()}
GINKGO = [hexcol(c) for c in ("#f2c230", "#e9b425", "#f5d04a", "#dca21c", "#f0c83c")]
ZELKOVA = [hexcol(c) for c in ("#d9822b", "#c8642a", "#e3a23a", "#9aa53a")]
GREEN = [hexcol(c) for c in ("#4f8a3a", "#5d9a44", "#47803a")]

def rot(x, z, yaw):
    c, s = np.cos(yaw), np.sin(yaw); return np.array([x * c + z * s, -x * s + z * c])

for _k in ("tarp", "tarp2", "blue", "blue2"): C[_k] = tagged(C[_k], 116)                          # 덮개 천이라고 적어 둬요(돌판 줄눈이 그려지던 것)

# ── 땅 ─────────────────────────────────────────────────────────────
ground_rect(m, X0, X1, -28.0, WZ, 0.0, C["grass"], C["grass2"], step=4.0)          # 열린 구역(A·B): 풀밭
ground_rect(m, X0, X1, Z0, -28.0, 0.0, C["earth"], C["earth2"], step=4.0)          # D구역: 흙(정화 중)
ground_rect(m, X0, X1, WZ, 97.0, 0.0, C["walk"], C["walk2"], step=1.5)             # 담장 밖 보도
for xa_, xb_ in ((RA, X0), (X1, RB)): ground_rect(m, xa_, xb_, WZ, 97.0, 0.0, C["walk"], C["walk2"], step=3.0)
ground_rect(m, RA, RB, 97.0, 107.0, 0.0, C["asphalt"], C["asph2"], step=6.0)       # 찻길
ground_rect(m, RA, RB, 107.0, Z1, 0.0, C["walk"], C["walk2"], step=3.0)            # 길 건너 보도
for z in (97.0, 107.0): m.box((0.0, 0.0, z), (RB - RA, 0.16, 0.25), C["conc3"])    # 갓돌
for x in np.arange(RA + 2, RB - 2, 8.0):                                           # 가운데 노란 두 줄 · 차선
    if abs(x) < 7: continue
    for dz in (-0.12, 0.12): m.box((x + 2.0, 0.0, 102.0 + dz), (4.0, 0.012, 0.1), C["yellow"])
for x in np.arange(-3.0, 3.01, 1.0): m.box((x, 0.0, 102.0), (0.5, 0.014, 9.6), C["line"])   # 횡단보도
m.box((-6.0, 0.0, 99.5), (0.4, 0.012, 4.6), C["line"]); m.box((6.0, 0.0, 104.5), (0.4, 0.012, 4.6), C["line"])   # 정지선
# 정문 안 광장 · 큰길 · 갈림길
ground_rect(m, -14.0, 14.0, 58.0, WZ, 0.02, C["pave"], C["pave2"], step=2.0)
ground_rect(m, -3.0, 3.0, DZ_FENCE + 1.5, 58.0, 0.02, C["pave"], C["pave2"], step=2.0)
ground_rect(m, -30.0, -3.0, 38.5, 41.5, 0.02, C["gravel"], C["gravel2"], step=1.5)          # 운동장 가는 길
ground_rect(m, 3.0, 24.0, 44.5, 47.5, 0.02, C["gravel"], C["gravel2"], step=1.5)            # 광장 가는 길
ground_rect(m, 3.0, 52.0, -10.5, -7.5, 0.02, C["gravel"], C["gravel2"], step=1.5)           # 빵 공장 가는 길
ground_rect(m, -40.0, -3.0, DZ_FENCE + 1.5, DZ_FENCE + 5.0, 0.02, C["gravel"], C["gravel2"], step=1.5)
ground_rect(m, 3.0, 40.0, DZ_FENCE + 1.5, DZ_FENCE + 5.0, 0.02, C["gravel"], C["gravel2"], step=1.5)
ground_rect(m, 24.0, 82.0, 28.0, 68.0, 0.02, C["gravel"], C["gravel2"], step=2.0)           # 행사 광장
ground_rect(m, 52.0, 124.0, -32.0, 8.0, 0.02, C["pave"], C["conc3"], step=3.0)              # 빵 공장 마당(콘크리트)
# 잔디 운동장과 흰 줄
FX0, FX1, FZ0, FZ1 = -122.0, -34.0, 12.0, 72.0
ground_rect(m, FX0, FX1, FZ0, FZ1, 0.02, C["lawn"], C["lawn2"], step=4.0)
for (a, b) in (((FX0 + 2, FZ0 + 2), (FX1 - 2, FZ0 + 2)), ((FX1 - 2, FZ0 + 2), (FX1 - 2, FZ1 - 2)), ((FX1 - 2, FZ1 - 2), (FX0 + 2, FZ1 - 2)),
               ((FX0 + 2, FZ1 - 2), (FX0 + 2, FZ0 + 2)), (((FX0 + FX1) / 2, FZ0 + 2), ((FX0 + FX1) / 2, FZ1 - 2))):
    m.beam((a[0], 0.035, a[1]), (b[0], 0.035, b[1]), 0.14, 0.01, C["line"])
FCX, FCZ = (FX0 + FX1) / 2, (FZ0 + FZ1) / 2
for j in range(28):
    a0, a1 = 2 * np.pi * j / 28, 2 * np.pi * (j + 1) / 28
    m.beam((FCX + 7 * np.cos(a0), 0.035, FCZ + 7 * np.sin(a0)), (FCX + 7 * np.cos(a1), 0.035, FCZ + 7 * np.sin(a1)), 0.14, 0.01, C["line"])
def goal(x, z, face):
    """작은 축구 골대: 흰 관 틀과 그물(마름모 줄)."""
    W, H, D = 5.0, 2.0, 1.6; s = face
    for v in (-1, 1): m.beam((x, 0, z + v * W / 2), (x, H, z + v * W / 2), 0.1, 0.1, C["white"])
    m.beam((x, H, z - W / 2), (x, H, z + W / 2), 0.1, 0.1, C["white"])
    for v in (-1, 1): m.beam((x, H, z + v * W / 2), (x - s * D, 0.05, z + v * W / 2), 0.06, 0.06, C["white"])
    m.beam((x - s * D, 0.05, z - W / 2), (x - s * D, 0.05, z + W / 2), 0.06, 0.06, C["white"])
    net = hexcol("#e4e6e8")
    for k in range(11):
        t = k / 10; zz = z - W / 2 + W * t
        m.beam((x, H, zz), (x - s * D, 0.05, zz), 0.015, 0.015, net)
    for k in range(1, 5):
        t = k / 5; m.beam((x - s * D * t, H * (1 - t) + 0.05 * t, z - W / 2), (x - s * D * t, H * (1 - t) + 0.05 * t, z + W / 2), 0.015, 0.015, net)
goal(FX0 + 2.2, FCZ, -1); goal(FX1 - 2.2, FCZ, 1)

# ── 철조망 · 담장 · 철망 담 ─────────────────────────────────────────────
def coil(a, b, y, r=0.3, pitch=0.42, col=None):
    """둥근 가시철사(콘서티나): 길을 따라 감긴 나선. 얇은 띠로 만들어 가벼워요."""
    col = C["wire"] if col is None else col
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); u = d / L; nr = np.array([-u[1], u[0]])
    n = int(L / pitch * 8); prev = None
    for k in range(n + 1):
        t = k / n; th = 2 * np.pi * L * t / pitch
        p2 = a + d * t + u * 0.12 * np.sin(th); c2 = nr * r * np.cos(th)
        p = np.array([p2[0] + c2[0], y + r + r * np.sin(th), p2[1] + c2[1]])
        if prev is not None:
            off = np.array([u[0], 0, u[1]]) * 0.025
            m.quad(prev - off, p - off, p + off, prev + off, col)
        prev = p
def block_wall(a, b, h=2.6, top_coil=True):
    """회색 콘크리트 블록 담장: 3 m 마다 기둥, 블록 줄눈, 위에 Y자 받침과 가시철사."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); u = d / L; yaw = -np.arctan2(u[1], u[0])
    n = max(1, int(round(L / 3.0)))
    for k in range(n):
        p = a + d * (k + 0.5) / n; seg = L / n
        col = mix(C["conc"], C["conc2"], rnd.u(0, 1)); col = mix(col, C["stain"], rnd.u(0, 0.25))
        m.box((p[0], 0.0, p[1]), (seg, h, 0.25), col, yaw=yaw, top=C["conc3"])
        for j in range(1, int(h / 0.4)):                                                 # 줄눈
            for sd in (-1, 1):
                q = p + np.array([-u[1], u[0]]) * sd * 0.13
                m.box((q[0], j * 0.4, q[1]), (seg - 0.05, 0.03, 0.01), shade(col, 0.12), yaw=yaw)
    for k in range(n + 1):
        p = a + d * k / n
        m.box((p[0], 0.0, p[1]), (0.42, h + 0.25, 0.42), C["conc2"], yaw=yaw, top=C["conc3"])
        if top_coil:
            for sd in (-1, 1):
                q = p + np.array([-u[1], u[0]]) * sd * 0.45
                m.beam((p[0], h + 0.2, p[1]), (q[0], h + 0.75, q[1]), 0.05, 0.05, C["steel"])
    if top_coil:
        for sd in (-1, 1):
            for hh in (0.4, 0.6):
                q0 = a + np.array([-u[1], u[0]]) * sd * 0.45 * hh / 0.55; q1 = b + np.array([-u[1], u[0]]) * sd * 0.45 * hh / 0.55
                m.beam((q0[0], h + 0.2 + hh, q0[1]), (q1[0], h + 0.2 + hh, q1[1]), 0.02, 0.02, C["steel"])
        coil(a, b, h + 0.25, r=0.28)
def chainlink(pts, h=2.2, post=3.0, col=None, top=True, gaps=()):
    """철망 담: 기둥·위아래 가로대·마름모 철망(가는 띠), 위에 가시철사."""
    col = C["steel"] if col is None else col; mesh = hexcol("#9aa0a6")
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); u = d / L
        n = max(1, int(round(L / post)))
        for k in range(n):
            p0 = a + d * k / n; p1 = a + d * (k + 1) / n; pl = L / n
            mid = (p0 + p1) / 2
            if any(g0 < (mid[0] if abs(u[0]) > 0.5 else mid[1]) < g1 for g0, g1 in gaps): continue
            m.cyl((p0[0], p0[1]), 0.05, 0.05, 0.0, h + 0.1, col, seg=6)
            m.cyl((p1[0], p1[1]), 0.05, 0.05, 0.0, h + 0.1, col, seg=6)
            for yy in (0.05, h): m.beam((p0[0], yy, p0[1]), (p1[0], yy, p1[1]), 0.04, 0.04, col)
            s = 0.32; w = 0.012
            def W(uu, vv): q = p0 + u * uu; return np.array([q[0], vv, q[1]])
            for c0 in np.arange(-h, pl, s):                                              # u - v = c0
                ua, va = (c0, 0.0) if c0 >= 0 else (0.0, -c0)
                ub = min(pl, c0 + h); vb = ub - c0
                if ub <= ua: continue
                A, B = W(ua, va + 0.05), W(ub, vb + 0.05); o = np.array([0, w, 0])
                m.quad(A - o, B - o, B + o, A + o, mesh)
            for c0 in np.arange(s, pl + h, s):                                            # u + v = c0
                ua = max(0.0, c0 - h); va = c0 - ua; ub = min(pl, c0); vb = c0 - ub
                if ub <= ua: continue
                A, B = W(ua, va + 0.05), W(ub, vb + 0.05); o = np.array([0, w, 0])
                m.quad(A - o, B - o, B + o, A + o, mesh)
            if top:
                for sd in (-1, 1):
                    q = p0 + np.array([-u[1], u[0]]) * sd * 0.35
                    m.beam((p0[0], h + 0.05, p0[1]), (q[0], h + 0.5, q[1]), 0.04, 0.04, col)
                coil(p0, p1, h + 0.1, r=0.25)

# 남쪽 담장 (정문과 허문 자리는 비움) · 동서쪽 담장
for xa, xb in ((X0 + 1, GATE[0] - 1.2), (GATE[1] + 1.2, GAP[0]), (GAP[1], X1 - 1)):
    block_wall((xa, WZ), (xb, WZ))
block_wall((X0 + 1, WZ), (X0 + 1, -27.0)); block_wall((X1 - 1, WZ), (X1 - 1, -27.0))
# 허문 담장 자리: 남은 토막, 부서진 블록 더미, 기둥 자국
for x in (GAP[0] + 2.5, GAP[1] - 3.0):
    m.box((x, 0.0, WZ), (2.2, rnd.u(0.8, 1.4), 0.25), C["conc"], top=C["conc2"])
for _ in range(26):
    x = rnd.u(GAP[0] + 1, GAP[1] - 1)
    if rnd.chance(0.6) and 30 < x < 50: continue
    e = rnd.u(0.3, 0.6); m.box((x, 0.0, WZ + rnd.u(-0.9, 0.9)), (e, rnd.u(0.15, 0.35), e * rnd.u(0.6, 1.3)), mix(C["conc"], C["conc2"], rnd.u(0, 1)), yaw=rnd.u(0, 3))
for x in np.arange(GAP[0] + 5, GAP[1] - 4, 3.0): m.box((x, 0.0, WZ), (0.5, 0.06, 0.5), C["conc2"])
# 허문 자리 안쪽: 역사 사진을 건 철망 담(가운데는 드나드는 길)
PF = 79.0
chainlink([(GAP[0] + 1, PF), (GAP[1] - 1, PF)], h=2.0, top=False, gaps=((36.0, 42.0),))
PANELS = [("1939년", "조병창이 들어서다", "일제가 무기를 만드는 공장을 세웠어요", "factory"), ("광복 뒤", "미군 기지가 되다", "애스컴(ASCOM)이 자리 잡았어요", "gate"),
          ("애스컴시티", "음악이 흐르던 거리", "기지 옆에 음악 클럽이 20곳 넘게 있었어요", "music"), ("미군 빵 공장", "빵 굽던 큰 공장", "2021년 무렵 평택으로 옮겨 갔어요", "bread"),
          ("2019년 12월", "땅이 돌아오다", "A·B구역을 먼저 돌려받았어요", "map"), ("2020년 10월", "담장이 열리다", "시민에게 처음으로 문을 열었어요", "open"),
          ("2021년 11월", "흙을 깨끗하게", "A구역의 다이옥신 흙을 고쳤어요", "sprout"), ("2023년 12월", "모두 돌아오다", "마지막 D구역까지 돌아왔어요", "tree")]
PSIGN = []; PK = [0]
def photo_board(x, z, face):
    """역사 판: 짙은 틀 안에 왼쪽은 단순하게 그린 그림, 오른쪽은 그때 있었던 일(글은 이 장면의 기억 조각과 같은 내용)."""
    yr, t_, s_, kd = PANELS[PK[0] % len(PANELS)]; PK[0] += 1; f = face
    m.box((x, 0.50, z), (1.9, 1.20, 0.05), hexcol("#2f3438")); B = lambda u, v, w, h, c, o=0: m.box((x + f * u, .58 + v, z + f * (.045 + .03 * o)), (w, h, .02), hexcol(c)); T_ = lambda a, b, c, col, o=0: m.tri(*[(x + f * q[0], .58 + q[1], z + f * (.06 + .03 * o)) for q in ((a, b, c) if f > 0 else (a, c, b))], hexcol(col))
    B(-.60, 0, .60, 1.04, "#e6dcc4"); B(-.60, .10, .54, .30, "#c9b98f", 1)                                                       # 누런 종이 빛 그림 바탕
    if kd == "factory": [T_((-.84 + q * .15, .52), (-.69 + q * .15, .52), (-.84 + q * .15, .68), "#6b5a4a", 1) for q in range(3)]; B(-.62, .34, .45, .18, "#6b5a4a", 1); B(-.42, .34, .06, .54, "#5a4a3d", 1); B(-.39, .90, .16, .05, "#a89c88", 1)
    elif kd in ("gate", "open"):
        for e in (-.80, -.40): B(e, .30, .07, .46, "#6f6a5e", 1)
        if kd == "gate": [B(-.60, .36 + .13 * q, .36, .03, "#b04a3a" if q % 2 else "#f2efe6", 1) for q in range(3)]; B(-.60, .80, .46, .09, "#4a6b58", 1)
        else: B(-.70, .34, .10, .36, "#8a8474", 1); B(-.50, .34, .10, .36, "#8a8474", 1); T_((-.68, .82), (-.52, .82), (-.60, .97), "#e0a93a", 1)
    elif kd == "music": B(-.66, .42, .11, .08, "#4a3a30", 1); B(-.46, .38, .11, .08, "#4a3a30", 1); B(-.615, .42, .025, .40, "#4a3a30", 1); B(-.415, .38, .025, .44, "#4a3a30", 1); B(-.515, .78, .225, .06, "#4a3a30", 1)
    elif kd == "bread": B(-.60, .40, .42, .20, "#c98f4a", 1); B(-.60, .58, .36, .07, "#b57836", 1); [B(-.73 + .13 * q, .48, .03, .12, "#f0d7a6", 2) for q in range(3)]
    elif kd == "map": B(-.70, .56, .22, .28, "#8fae6a", 1); B(-.46, .56, .20, .28, "#a9c27f", 1); B(-.60, .30, .42, .22, "#cfc6b2", 1)
    elif kd == "sprout": B(-.60, .30, .46, .14, "#7a5a40", 1); B(-.60, .44, .025, .26, "#4f7f3a", 1); T_((-.60, .62), (-.44, .70), (-.58, .78), "#6fa24a", 1); T_((-.60, .58), (-.62, .74), (-.77, .68), "#7fb257", 1)
    else: B(-.60, .30, .06, .28, "#6b4d36", 1); [T_((-.82 + .05 * q, .50 + .14 * q), (-.38 - .05 * q, .50 + .14 * q), (-.60, .78 + .12 * q), "#5f8f45" if q % 2 else "#6fa050", 1 + (q == 1)) for q in range(2)]
    PSIGN.append((yr + " " + t_ if len(yr) < 8 else t_, s_, x + f * .33, 1.10, z + f * .03, 0.0 if f > 0 else np.pi, 1.18, 1.02))
for x in np.arange(GAP[0] + 2.5, GAP[1] - 1.5, 2.2):
    if 35.5 < x < 42.5: continue
    for face in (-1, 1): photo_board(x, PF + face * 0.04, face)

# ── 옛 정문: 경비실, 차단기, 정지 STOP 표지판, 환영 간판 ──────────────────────
_GLYPHS.update({
    "정": [(0.08, 0.93, 0.5, 0.93), (0.29, 0.9, 0.06, 0.52), (0.29, 0.8, 0.52, 0.53), (0.8, 0.99, 0.8, 0.4), (0.58, 0.72, 0.8, 0.72), ("o", 0.47, 0.18, 0.17)],
    "지": [(0.08, 0.9, 0.58, 0.9), (0.33, 0.87, 0.06, 0.1), (0.33, 0.62, 0.64, 0.12), (0.84, 0.99, 0.84, 0.0)],
})
FONT = {  # 5x7 점 글꼴 (위 줄부터)
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"], "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"], "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"], "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"], "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"], "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    " ": ["00000"] * 7,
}
def pixel_text(mm, text, px, col, depth=0.04):
    """점 글꼴 글씨 (왼쪽 아래 = 원점, +x 로, 앞 = +z)."""
    for n, ch in enumerate(text):
        rows = FONT[ch]
        for r, row in enumerate(rows):
            for c_, v in enumerate(row):
                if v == "1": mm.box((n * 6 * px + (c_ + 0.5) * px, (6 - r) * px, 0.0), (px * 1.02, px * 1.02, depth), col)
    return len(text) * 6 * px - px
def stop_sign(mm):
    """정지 STOP 표지판 (앞 = +z, 기둥 바닥 = 원점): 빨간 팔각형, 흰 테, 위 '정지' 아래 'STOP'."""
    mm.cyl((0.0, -0.06), 0.045, 0.045, 0.0, 2.3, hexcol("#9aa0a6"), seg=8)
    R0, Y = 0.5, 2.3
    ang = [np.pi / 8 + k * np.pi / 4 for k in range(8)]
    for r, z, col in ((R0, 0.0, C["white"]), (R0 * 0.9, 0.012, C["red"])):
        ring = [np.array([r * np.cos(a), Y + r * np.sin(a), z]) for a in ang]
        for k in range(8): mm.tri(np.array([0, Y, z]), ring[k], ring[(k + 1) % 8], col)
    back = [np.array([R0 * np.cos(a), Y + R0 * np.sin(a), -0.02]) for a in ang]
    for k in range(8): mm.tri(np.array([0, Y, -0.02]), back[(k + 1) % 8], back[k], hexcol("#8e9297"))
    t = Mesh(); w = hangul_text(t, "정지", 0.26, C["white"], stroke=0.16, depth=0.02, gap=0.2)
    place(mm, t, -w / 2, Y + 0.02, 0.03)
    t2 = Mesh(); w2 = pixel_text(t2, "STOP", 0.034, C["white"], depth=0.02)
    place(mm, t2, -w2 / 2, Y - 0.27, 0.03)
STOP = build(stop_sign)
place(m, STOP, 7.6, 0.02, 83.0, 0.0)                                                  # 들어오는 쪽(찻길)을 봐요
place(m, STOP, -7.6, 0.02, 60.5, np.pi)                                               # 안에서 나가는 쪽
def guard_booth(x, z):
    """하얀 경비실: 둘레 창, 파란 띠, 처마가 나온 평지붕."""
    W, D, H = 2.6, 2.4, 2.6
    m.box((x, 0.0, z), (W, H, D), C["white"], top=hexcol("#dfe2e3"))
    m.box((x, 0.0, z), (W + 0.04, 0.9, D + 0.04), hexcol("#d6d9da"))
    for (dx, dz, w, d) in ((0, D / 2, W - 0.5, 0.04), (0, -D / 2, W - 0.5, 0.04), (W / 2, 0, 0.04, D - 0.5), (-W / 2, 0, 0.04, D - 0.9)):
        m.box((x + dx, 1.1, z + dz), (w + 0.02 if w > 0.1 else 0.05, 1.05, d + 0.02 if d > 0.1 else 0.05), C["win"])
    m.box((x, H - 0.35, z), (W + 0.05, 0.18, D + 0.05), C["blue"])
    m.box((x, H, z), (W + 0.8, 0.22, D + 0.8), hexcol("#cfd3d5"), top=hexcol("#bfc3c6"))
    m.box((x - W / 2 - 0.02, 0.0, z + 0.5), (0.05, 2.05, 0.8), hexcol("#8c939a"))      # 문
guard_booth(-9.0, 78.5)
def barrier(x, z, ang):
    """차단기: 기둥 상자와 노랑·검정 줄무늬 막대(들어 올린 모습)."""
    m.box((x, 0.0, z), (0.5, 1.0, 0.5), hexcol("#e9c23a"), top=hexcol("#3b3b3b"))
    L = 6.0
    for k in range(12):
        t0, t1 = k / 12, (k + 1) / 12
        a = np.array([x + 0.3 + L * t0 * np.cos(ang), 0.95 + L * t0 * np.sin(ang), z]); b = np.array([x + 0.3 + L * t1 * np.cos(ang), 0.95 + L * t1 * np.sin(ang), z])
        m.beam(a, b, 0.12, 0.12, C["yellow"] if k % 2 == 0 else hexcol("#222222"))
barrier(-6.4, 82.0, 1.2)
for v in (-1, 1):                                                                     # 정문 기둥
    m.box((v * 6.6, 0.0, WZ), (1.1, 3.4, 1.1), C["conc2"], top=C["conc3"])
# 환영 간판: 정문 위에 걸린 아치 대신 기둥 두 개 사이의 간판 'CAMP MARKET'
for v in (-1, 1): m.box((v * 6.6, 3.4, WZ), (0.3, 2.0, 0.3), C["steel"])
m.box((0.0, 4.6, WZ), (13.6, 1.1, 0.25), hexcol("#2e5a46"))
# 길 건너: 부평 상가 건물 줄 (앞 = 북쪽 찻길), 담장 밖 먼 곳: 담장이 이어지다 상가
street_row(m, rnd, lambda t: (t, Z1 + 0.5), RA + 10, RB - 10, lambda t: np.pi, floors=(3, 6), gap=(0.0, 3.0), skip=lambda t: abs(t) < 9)
for xa_, xb_ in ((X0 - 150.0, X0 + 1), (X1 - 1, X1 + 150.0)): block_wall((xa_, WZ), (xb_, WZ))
street_row(m, rnd, lambda t: (t, WZ - 1.0), RA + 10, X0 - 160, lambda t: 0.0, floors=(2, 5), gap=(0.0, 3.0))
street_row(m, rnd, lambda t: (t, WZ - 1.0), X1 + 160, RB - 10, lambda t: 0.0, floors=(2, 5), gap=(0.0, 3.0))
for x in np.arange(RA + 10, RB - 10, 24.0):
    if abs(x) < X1: continue
    lamp(m, x, 95.5, y=0.0); lamp(m, x + 12, 108.5, y=0.0)
for x in np.arange(X0 + 10, X1 - 10, 24.0): lamp(m, x + 12, 108.5, y=0.0)
# 보도 볼라드
for x in np.arange(-5.0, 5.1, 2.5): m.cyl((x, 95.0), 0.11, 0.12, 0.0, 0.85, hexcol("#6c7076"), seg=8)

# ── 건물 만들기 도구 ─────────────────────────────────────────────────────
def window(mm, x, y, z, w, h, face_x=False, broken=False, sign=1):
    """창: 밝은 틀, 짙은 유리, 십자 창살. 깨진 창은 합판으로 막았어요."""
    if face_x:
        mm.box((x, y - 0.06, z), (0.08, h + 0.12, w + 0.12), C["wframe"])
        mm.box((x + sign * 0.03, y, z), (0.06, h, w), C["ply"] if broken else C["win"])
        if not broken:
            mm.box((x + sign * 0.06, y, z), (0.03, h, 0.05), C["wframe"]); mm.box((x + sign * 0.06, y + h / 2, z), (0.03, 0.05, w), C["wframe"])
    else:
        mm.box((x, y - 0.06, z), (w + 0.12, h + 0.12, 0.08), C["wframe"])
        mm.box((x, y, z + sign * 0.03), (w, h, 0.06), C["ply"] if broken else C["win"])
        if not broken:
            mm.box((x, y, z + sign * 0.06), (0.05, h, 0.03), C["wframe"]); mm.box((x, y + h / 2, z + sign * 0.06), (w, 0.05, 0.03), C["wframe"])
def gable_roof(mm, L, D, y0, rise, col, col2, oh=0.5, ribs=True):
    """x 로 긴 박공지붕 (가운데 = 원점). 골함석 줄을 얹어요."""
    for s, cc in ((1, col), (-1, col2)):
        mm.quad((-L / 2 - oh, y0 - 0.25, s * (D / 2 + oh)), (L / 2 + oh, y0 - 0.25, s * (D / 2 + oh)), (L / 2 + oh, y0 + rise, 0), (-L / 2 - oh, y0 + rise, 0), cc)
        if ribs:
            for x in np.arange(-L / 2, L / 2 + 0.01, 0.9):
                mm.beam((x, y0 - 0.2, s * (D / 2 + oh - 0.05)), (x, y0 + rise + 0.03, 0.0), 0.06, 0.05, shade(cc, 0.12))
    mm.box((0, y0 + rise - 0.05, 0), (L + 2 * oh, 0.18, 0.4), shade(col, 0.2))
def gabled_hall(mm, L, D, H, rise, wall, wall2, rows=((1.2, 1.4, 2.4),), bay=4.0, broken=0.1, door=True, stains=True, roofc=None):
    """크림색 벽의 긴 박공집 (가운데 = 원점, 긴 쪽 = x). rows = (창 높이, 창 폭, 창 키)."""
    rc = roofc or (C["roof"], C["roof2"])
    mm.box((0, 0, 0), (L, H, D), wall)
    mm.box((0, 0, 0), (L + 0.06, 0.8, D + 0.06), shade(wall, 0.18))                   # 아래 띠(굽도리)
    for s in (-1, 1):
        for x in np.arange(-L / 2, L / 2 + 0.01, bay):                                 # 벽기둥
            mm.box((x, 0, s * (D / 2 + 0.06)), (0.45, H, 0.14), wall2)
        for x in np.arange(-L / 2 + bay / 2, L / 2, bay):
            for (y, w, h) in rows: window(mm, x, y, s * (D / 2 + 0.06), w, h, broken=rnd.chance(broken), sign=s)
            if stains and rnd.chance(0.6):                                            # 빗물 얼룩
                w_ = rnd.u(0.15, 0.4); mm.box((x + rnd.pick([-1, 1]) * (bay / 2 - .28 - w_ / 2), H * 0.2, s * (D / 2 + 0.03)), (w_, H * 0.75, 0.05), mix(wall, C["stain"], 0.42))      # 벽기둥 옆을 타고 흐른 자국(창을 가리지 않게)
    for u in (-1, 1):                                                                   # 박공 벽
        mm.tri((u * L / 2, H, -D / 2), (u * L / 2, H, D / 2), (u * L / 2, H + rise, 0), wall)
        mm.tri((u * (L / 2 + 0.02), H, D / 2), (u * (L / 2 + 0.02), H, -D / 2), (u * (L / 2 + 0.02), H + rise, 0), wall)
        mm.box((u * (L / 2 + 0.05), H + rise * 0.4, 0), (0.06, 0.8, 1.2), hexcol("#6e6a62"))   # 박공 환기창
        if door:
            mm.box((u * (L / 2 + 0.06), 0, 0), (0.1, 3.6, 3.4), hexcol("#5b6670"))
            for k in range(1, 9): mm.box((u * (L / 2 + 0.12), k * 0.4, 0), (0.02, 0.03, 3.3), hexcol("#4c565f"))
    gable_roof(mm, L, D, H, rise, rc[0], rc[1])
def tarp_wrap(mm, x0, x1, D, H, col=None):
    """하얀 천으로 감싼 부분 (x0~x1, 높이 H): 주름 줄이 보여요."""
    col = C["tarp"] if col is None else col
    mm.box(((x0 + x1) / 2, 0, 0), (x1 - x0, H, D + 0.5), tagged(shade(col, .16), 116), top=C["tarp2"])
    for s in (-1, 1):                                                          # 물결치는 천: 0.35 m 마다 볼록·오목, 아래로 갈수록 부풀고 끝단은 들쭉날쭉
        xs = np.arange(x0, x1 + .01, .35); f_ = lambda k, h_: s * (D / 2 + .30 + (.10 + .07 * (1 - h_)) * (k % 2) + .05 * np.sin(k * 1.7 + h_ * 4)); lo = [.05 + .16 * abs(np.sin(k * 2.3)) for k in range(len(xs))]; L4 = (0., .33, .66, 1.)
        for k in range(len(xs) - 1):
            for a_, b_ in zip(L4[:-1], L4[1:]):
                P_ = [np.array((xs[j], lo[j] * (1 - h_) + H * h_, f_(j, h_))) for j, h_ in ((k, a_), (k + 1, a_), (k + 1, b_), (k, b_))]; c_ = tagged(shade(col, .02 + .13 * (k % 2) + .05 * (1 - b_)), 116); mm.quad(*(P_ if s > 0 else P_[::-1]), c_)
        for h_ in (.28, .62, .93): mm.box(((x0 + x1) / 2, H * h_, s * (D / 2 + .46)), (x1 - x0, .045, .03), tagged(hexcol("#6f7a80"), 116))      # 천을 동여맨 밧줄

# ── 조병창 주물공장과 굴뚝 두 개 (D구역, 철망 담 너머) ───────────────────────
FOX, FOZ = 0.0, -62.0
fo = Mesh()
gabled_hall(fo, 50.0, 17.0, 9.0, 4.2, C["cream"], C["cream2"], rows=((1.3, 1.6, 2.8), (5.4, 1.3, 1.6)), bay=5.0, broken=0.18)
fo.box((0, 13.0, 0), (30.0, 1.4, 3.0), C["cream2"], top=C["roof2"])                     # 환기 지붕(꼭대기 작은 지붕)
for x in np.arange(-14.5, 15.0, 1.0):
    for s in (-1, 1): fo.box((x, 13.2, s * 1.52), (0.7, 1.0, 0.04), hexcol("#59544c"))
fo.quad((-15.4, 14.4, 2.0), (15.4, 14.4, 2.0), (15.4, 15.3, 0), (-15.4, 15.3, 0), C["roof"])
fo.quad((-15.4, 14.4, -2.0), (15.4, 14.4, -2.0), (15.4, 15.3, 0), (-15.4, 15.3, 0), C["roof2"])
place(m, fo, FOX, 0.0, FOZ, 0.0)
def chimney(x, z, H, r0=1.9, r1=1.15):
    """가는 콘크리트 굴뚝: 위로 갈수록 가늘고, 위쪽은 그을음, 꼭대기 테두리와 사다리."""
    m.box((x, 0.0, z), (r0 * 2 + 1.2, 1.6, r0 * 2 + 1.2), C["conc2"], top=C["conc3"])
    n = 7
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        col = mix(C["chim"], C["chim2"], rnd.u(0, 1))
        if t0 > 0.7: col = mix(col, C["soot"], (t0 - 0.7) / 0.3 * 0.6)
        m.cyl((x, z), r0 + (r1 - r0) * t0, r0 + (r1 - r0) * t1, 1.6 + (H - 1.6) * t0, 1.6 + (H - 1.6) * t1, col, seg=22, cap=False)
    for y in (H * 0.45, H * 0.75, H - 1.4):                                             # 둘레 띠
        t = (y - 1.6) / (H - 1.6); r = r0 + (r1 - r0) * t + 0.08
        m.cyl((x, z), r, r, y, y + 0.45, C["chim2"], seg=22, cap=False)
    m.cyl((x, z), r1 + 0.15, r1 + 0.15, H - 0.5, H, shade(C["chim2"], 0.15), seg=22, top=C["soot"])
    for y in np.arange(2.5, H - 1.0, 0.5):                                              # 사다리
        t = (y - 1.6) / (H - 1.6); r = r0 + (r1 - r0) * t + 0.18
        m.beam((x - 0.25, y, z + r), (x + 0.25, y, z + r), 0.03, 0.03, C["steel"])
    for v in (-0.25, 0.25):
        m.beam((x + v, 2.5, z + r0 + 0.18), (x + v, H - 1.0, z + r1 + 0.18), 0.04, 0.04, C["steel"])
chimney(16.0, -77.0, 38.0); chimney(23.5, -79.0, 34.5, r0=1.8, r1=1.1)
# 굴뚝 곁 작은 보일러실
bo = Mesh(); gabled_hall(bo, 12.0, 8.0, 5.0, 2.0, C["cream2"], C["cream"], rows=((1.2, 1.2, 1.8),), bay=3.0, broken=0.3, door=False)
place(m, bo, 19.0, 0.0, -71.0, 0.0)
# D구역의 다른 낡은 건물들 (하얀 천을 감은 것도 있어요)
for (x, z, L, D, H, yaw, tarp) in ((-55.0, -60.0, 26.0, 11.0, 5.5, 0.0, True), (-95.0, -48.0, 30.0, 12.0, 6.0, 0.0, False),
                                    (-100.0, -92.0, 34.0, 12.0, 6.0, 0.0, True), (68.0, -64.0, 30.0, 12.0, 6.0, 0.0, False),
                                    (95.0, -100.0, 36.0, 14.0, 6.5, 0.0, True), (-40.0, -104.0, 24.0, 10.0, 5.0, 0.0, False),
                                    (40.0, -108.0, 28.0, 11.0, 5.5, 0.0, False)):
    h_ = Mesh(); gabled_hall(h_, L, D, H, 2.6, mix(C["cream"], C["stain"], rnd.u(0, 0.3)), C["cream2"], rows=((1.3, 1.3, 2.0),), bay=4.0, broken=0.35)
    if tarp: tarp_wrap(h_, L / 2 - rnd.u(7, 11), L / 2 + 0.3, D, H - 0.12)
    place(m, h_, x, 0.0, z, yaw)
# 정화 중인 흙더미: 파란·하얀 덮개와 누름 타이어, 노란 굴착기
FENCES = []                                                                     # 못 올라가는 자리(덮개 더미 둘레): [x0, z0, x1, z1, 아래, 위]
def covered_pile(x, z, rx, rz, h, col):
    """덮개를 씌운 흙더미: 울퉁불퉁한 더미 위로 천이 주름지고, 가장자리는 모래주머니로, 위는 누름 타이어로 눌러요."""
    ph = [rnd.u(0, 6.28) for _ in range(5)]; n, K_ = 30, 9
    def hy(a, r): w = .10 * np.sin(3 * a + ph[0]) + .07 * np.sin(5 * a + ph[1] + 3 * r) + .05 * np.sin(2 * a + 7 * r + ph[2]); return h * max(0.0, 1 - r ** 2.1) ** .72 * (1 + w) + .05 * np.sin(14 * a + ph[3]) * r * (1 - r) * 4 * .5
    def R_(a): return 1 + .08 * np.sin(3 * a + ph[4]) + .05 * np.sin(4 * a + ph[1])
    P = lambda a, r: np.array([x + np.cos(a) * rx * R_(a) * r, hy(a, r) + .02, z + np.sin(a) * rz * R_(a) * r])
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n; c0 = shade(col, .10) if i % 5 == 0 else col
        for k in range(K_): r0, r1 = k / K_, (k + 1) / K_; m.quad(P(a0, r0), P(a1, r0), P(a1, r1), P(a0, r1), c0) if k else m.tri(P(a0, 0), P(a1, r1), P(a0, r1), c0)
    for i in range(int((rx + rz) * 2.2)): a = 2 * np.pi * i / int((rx + rz) * 2.2); p = P(a, 1.0); ellipsoid(m, (p[0], .10, p[2]), (.38, .13, .20), -a + np.pi / 2 + rnd.u(-.3, .3), hexcol(rnd.pick(["#d9d2bf", "#cfc6af", "#e2dccb"])), n=7, k=5)
    for _ in range(int(rx * rz / 3.4)):
        a, r = rnd.u(0, 6.28), rnd.u(.15, .78); p = P(a, r); tire_flat(p[0], p[1] + .02, p[2])
def tire_flat(x, y, z):
    """눕혀 놓은 타이어(가운데가 뚫린 고리)"""
    K_ = hexcol("#2a2a2a"); K2 = hexcol("#3a3a3a"); n = 12
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n; q = lambda a, r, h_: np.array([x + np.cos(a) * r, y + h_, z + np.sin(a) * r])
        m.quad(q(a0, .32, -.06), q(a0, .33, .10), q(a1, .33, .10), q(a1, .32, -.06), K_); m.quad(q(a0, .33, .10), q(a0, .17, .14), q(a1, .17, .14), q(a1, .33, .10), K2); m.quad(q(a0, .17, .14), q(a0, .17, -.04), q(a1, .17, -.04), q(a1, .17, .14), K_)
for (x, z, rx, rz, h, col) in ((-20.0, -95.0, 9.0, 6.0, 2.4, C["blue"]), (-70.0, -80.0, 7.0, 5.0, 2.0, C["tarp"]), (60.0, -88.0, 8.0, 6.0, 2.2, C["blue2"]),
                               (110.0, -60.0, 6.0, 4.5, 1.8, C["tarp"]), (-125.0, -65.0, 6.5, 5.0, 2.0, C["blue"])):
    covered_pile(x, z, rx, rz, h, col); e_ = [(x + np.cos(a) * (rx * 1.08 + .1), z + np.sin(a) * (rz * 1.08 + .1)) for a in np.linspace(0, 2 * np.pi, 17)]; FENCES += [[round(float(v), 2) for v in (*p, *q)] + [-1.0, 6.0] for p, q in zip(e_[:-1], e_[1:])]
def excavator(x, z, yaw):
    ex = Mesh(); Y, K, G_, D_ = hexcol("#e3b02c"), hexcol("#2b2b2b"), hexcol("#31424d"), hexcol("#8d9499")
    for s_ in (-1, 1):                                                                       # 무한궤도: 양 끝이 둥근 띠, 바퀴, 발판 마디
        zc_ = s_ * 1.08; cap_ = [(np.cos(a) * .42, np.sin(a) * .42) for a in np.linspace(-np.pi / 2, np.pi / 2, 9)]; prof = [(1.55 + a, .44 + b) for a, b in cap_] + [(-1.55 - a, .44 - b) for a, b in cap_]
        for (a0, b0), (a1, b1) in zip(prof, prof[1:] + prof[:1]): ex.quad((a0, b0, zc_ - .27), (a0, b0, zc_ + .27), (a1, b1, zc_ + .27), (a1, b1, zc_ - .27), K)
        for e in (-1, 1):
            c = (0.0, .44, zc_ + e * .27)
            for (a0, b0), (a1, b1) in zip(prof, prof[1:] + prof[:1]): ex.tri(*((c, (a0, b0, c[2]), (a1, b1, c[2])) if e > 0 else (c, (a1, b1, c[2]), (a0, b0, c[2]))), hexcol("#3a3a3a"))
        for q in (-1.55, -.78, 0, .78, 1.55): tube(ex, [np.array([q, .40, zc_ - .30]), np.array([q, .40, zc_ + .30])], [.27, .27], D_, n=10)
        for q in np.linspace(-1.5, 1.5, 11):
            for y_ in (.02, .85): ex.box((q, y_ - .02, zc_), (.10, .05, .58), hexcol("#1f1f1f"))
    ex.cyl((0, 0), .62, .62, .72, 1.02, K, seg=16); ex.box((-.35, 1.02, 0), (3.1, .22, 2.4), hexcol("#4a4d50"))
    ex.box((-1.05, 1.24, 0), (1.75, .95, 2.36), Y, top=shade(Y, .06)); ex.box((-1.98, 1.16, 0), (.42, 1.10, 2.36), shade(Y, .16)); ex.box((.55, 1.24, -.72), (1.4, .55, .9), Y)                      # 엔진실·균형추
    for q in range(5): ex.box((-1.55 + q * .22, 1.62, 1.19), (.10, .42, .04), K)
    tube(ex, [np.array([-1.3, 2.18, -.7]), np.array([-1.3, 2.75, -.7])], [.07, .07], K, n=8)
    ex.box((.55, 1.24, .66), (1.45, .62, 1.0), Y); ex.box((.52, 2.95, .66), (1.5, .10, 1.06), Y)                                                     # 운전실: 기둥과 유리
    for a in (-.18, 1.24):
        for b in (.18, 1.14): ex.box((a, 1.86, b), (.08, 1.10, .08), Y)
    ex.box((.53, 1.86, .66), (1.34, 1.08, .90), G_)
    B0, B1, B2, B3 = (np.array(q, float) for q in ((.85, 1.7, -.42), (2.35, 3.75, -.42), (4.1, 3.55, -.42), (4.75, 1.35, -.42)))                       # 붐(꺾인 팔)·암·버킷
    for a, b, w0 in ((B0, B1, .44), (B1, B2, .38), (B2 + np.array([-.35, .25, 0]), B3, .30)): ex.beam(a, b, .30, w0, Y)
    for a, b in ((np.array([1.2, 1.5, -.42]), (B0 + B1) / 2 + np.array([.18, .1, 0])), (B1 + np.array([.1, .28, 0]), B2 + np.array([-.3, .42, 0])), (B2 + np.array([.12, -.1, 0]), B3 + np.array([.2, .35, 0]))): ex.beam(a, b, .11, .11, D_); ex.beam(a, a + (b - a) * .55, .17, .17, K)
    for q in (B1, B2, B3): tube(ex, [q + np.array([0, 0, -.24]), q + np.array([0, 0, .24])], [.13, .13], K, n=9)
    bk = [(4.62, 1.32), (5.18, 1.22), (5.42, .80), (5.18, .34), (4.70, .22), (4.36, .42)]
    for (a0, b0), (a1, b1) in zip(bk[1:], bk[2:]): ex.quad((a0, b0, -.92), (a0, b0, .08), (a1, b1, .08), (a1, b1, -.92), hexcol("#4b4f52")); ex.quad((a1, b1, -.92), (a1, b1, .08), (a0, b0, .08), (a0, b0, -.92), hexcol("#3b3f42"))
    for zz in (-.92, .08):
        for (a0, b0), (a1, b1) in zip(bk[1:-1], bk[2:]): ex.tri((bk[0][0], bk[0][1], zz), (a0, b0, zz), (a1, b1, zz), hexcol("#55595c")); ex.tri((bk[0][0], bk[0][1], zz), (a1, b1, zz), (a0, b0, zz), hexcol("#55595c"))
    for q in range(4): ex.box((4.28, .36, -.80 + q * .25), (.22, .07, .09), D_)
    place(m, ex, x, 0.0, z, yaw)
excavator(-30.0, -84.0, 0.6)
# D구역 철망 담 (가운데 문은 닫혀 있어요) · 출입금지 판
chainlink([(X0 + 1.5, DZ_FENCE), (X1 - 1.5, DZ_FENCE)], h=2.4, post=3.0)
for x in (-60.0, -20.0, 25.0, 70.0, 115.0):
    m.box((x, 1.0, DZ_FENCE + 0.08), (1.0, 0.7, 0.04), C["white"])
    m.box((x, 1.47, DZ_FENCE + 0.13), (1.0, 0.22, 0.04), C["red"])
    for k in range(3): m.box((x - 0.3 + k * 0.3, 1.1, DZ_FENCE + 0.11), (0.2, 0.06, 0.02), hexcol("#444444"))
# 철망 앞 전망 자리: 안내판 두 개와 벤치
for x in (-6.0, 6.0):
    m.box((x, 0.02, DZ_FENCE + 3.2), (0.12, 1.0, 0.12), C["steel"])
    m.beam((x - 0.7, 1.0, DZ_FENCE + 3.0), (x + 0.7, 1.0, DZ_FENCE + 3.0), 0.5, 0.05, hexcol("#2e5a46"))
    m.box((x, 1.0, DZ_FENCE + 2.74), (1.2, 0.05, 0.36), hexcol("#e8e2d0"))
bench(m, -12.0, DZ_FENCE + 4.0, np.pi / 2, y=0.02); bench(m, 12.0, DZ_FENCE + 4.0, np.pi / 2, y=0.02)

# ── 미군 빵 공장 (제빵공장) ───────────────────────────────────────────────
BX, BZ, BL, BD, BH = 92.0, -12.0, 46.0, 30.0, 7.5
m.box((BX, 0.0, BZ), (BL, BH, BD), C["bake"], top=hexcol("#bdb8ad"))
m.box((BX, BH, BZ), (BL + 0.3, 0.7, BD + 0.3), C["bake"], top=C["bake"])               # 난간벽
m.box((BX, BH - 1.0, BZ), (BL + 0.1, 0.5, BD + 0.1), C["bake2"])                      # 갈색 띠
m.box((BX, 0.0, BZ), (BL + 0.08, 0.7, BD + 0.08), shade(C["bake"], 0.15))
for z in np.arange(BZ - BD / 2 + 3, BZ + BD / 2 - 2, 4.0):                              # 동쪽·남쪽 창
    window(m, BX + BL / 2 + 0.05, 3.4, z, 2.2, 1.4, face_x=True, sign=1, broken=rnd.chance(0.1))
for x in np.arange(BX - BL / 2 + 4, BX + BL / 2 - 3, 4.5):
    for s in (-1, 1): window(m, x, 3.4, BZ + s * (BD / 2 + 0.05), 2.2, 1.4, sign=s, broken=rnd.chance(0.1))
# 서쪽: 짐 싣는 단과 셔터 문, 차양
DX = BX - BL / 2
m.box((DX - 1.6, 0.0, BZ), (3.2, 1.2, BD - 4), C["conc3"], top=C["conc"])
for z in np.arange(BZ - BD / 2 + 4.5, BZ + BD / 2 - 3, 4.6):
    m.box((DX - 0.04, 1.2, z), (0.1, 3.0, 3.0), C["shutter"])
    for k in range(1, 14): m.box((DX - 0.1, 1.2 + k * 0.21, z), (0.02, 0.03, 2.95), shade(C["shutter"], 0.12))
    for v in (-1, 1): m.box((DX - 3.25, 0.5, z + v * 1.0), (0.12, 0.5, 0.35), hexcol("#202020"))   # 고무 범퍼
    m.box((DX - 3.22, 0.0, z), (0.08, 1.2, 3.6), hexcol("#e6c23a"))
m.box((DX - 2.2, 4.6, BZ), (4.4, 0.25, BD - 2), hexcol("#bfc3c6"))                      # 차양
for z in (BZ - BD / 2 + 2, BZ, BZ + BD / 2 - 2): m.beam((DX - 4.2, 0.0, z), (DX - 4.2, 4.6, z), 0.15, 0.15, C["steel"])
# 지붕 위 기계·환기통
for (dx, dz, w, d, h) in ((-12, -6, 4.0, 3.0, 1.6), (6, 5, 3.0, 3.0, 1.2), (14, -8, 5.0, 2.5, 1.4)):
    m.box((BX + dx, BH, BZ + dz), (w, h, d), hexcol("#c5c8ca"), top=hexcol("#aeb2b5"))
for (dx, dz) in ((-4, 2), (2, -9), (18, 7)): m.cyl((BX + dx, BZ + dz), 0.35, 0.35, BH, BH + 3.0, hexcol("#9ea3a8"), seg=10, top=hexcol("#555555"))
# 빈 간판틀과 빵 상자 더미(파랑·초록 플라스틱), 수레
m.box((BX, BH - 2.2, BZ + BD / 2 + 0.1), (10.0, 1.0, 0.1), hexcol("#f2eee4"))
m.box((BX - 3.5, BH - 2.05, BZ + BD / 2 + 0.17), (2.0, 0.7, 0.03), C["bake2"]); m.box((BX + 1.0, BH - 2.05, BZ + BD / 2 + 0.17), (5.0, 0.18, 0.03), hexcol("#8a6a4c"))
for (x, z) in ((DX - 5.0, BZ - 6.0), (DX - 5.6, BZ + 3.0), (DX - 4.8, BZ + 9.0)):
    for k in range(rnd.i(3) + 3):
        for j in range(2):
            m.box((x + j * 0.62, k * 0.3, z), (0.58, 0.28, 0.42), C["blue"] if (k + j) % 3 else hexcol("#3e9a5a"), top=hexcol("#2a4f86"))
truck(m, DX - 8.0, BZ - 2.0, np.pi, col=hexcol("#f2f2ee"), y=0.02)
truck(m, DX - 8.5, BZ + 10.0, np.pi, col=hexcol("#3a6fb0"), y=0.02)
lamp(m, DX - 10.0, BZ - 12.0, y=0.02); lamp(m, DX - 10.0, BZ + 18.0, y=0.02)

# ── 행사 광장: 하얀 천막, 무대, 의자 줄, 만국기 ─────────────────────────────
T_ = lambda c: tagged(hexcol(c), 116)                                        # 천·칠한 판·쇠: 돌판 줄눈이 그려지지 않게 "무늬 없음"이라고 적어요
def canopy(x, z, w=3.0):
    """접이식 하얀 천막: 네 기둥, 뾰족한 지붕, 둘레 늘어진 천."""
    for u in (-1, 1):
        for v in (-1, 1): m.beam((x + u * w / 2, 0.02, z + v * w / 2), (x + u * w / 2, 2.4, z + v * w / 2), 0.05, 0.05, T_("#c9ccd0"))
    pts = [(x - w / 2, z - w / 2), (x + w / 2, z - w / 2), (x + w / 2, z + w / 2), (x - w / 2, z + w / 2)]
    for k in range(4):
        a, b = pts[k], pts[(k + 1) % 4]
        m.tri((a[0], 2.4, a[1]), (b[0], 2.4, b[1]), (x, 3.2, z), T_("#f2f3f1") if k % 2 else T_("#e9ecef"))
        m.quad((a[0], 2.4, a[1]), (b[0], 2.4, b[1]), (b[0], 2.15, b[1]), (a[0], 2.15, a[1]), T_("#3f78c8"))
    m.box((x, 0.02, z), (w * 0.7, 0.75, 0.7), T_("#f4f4f0"))                         # 탁자
    for k in range(rnd.i(3) + 2): m.box((x - 0.6 + k * 0.4, 0.77, z + rnd.u(-0.2, 0.2)), (0.28, 0.05, 0.36), tagged(rnd.pick([C["blue"], C["red"], hexcol("#f2c230"), C["white"]]), 116))
for k, x in enumerate(np.arange(30.0, 76.0, 4.2)): canopy(x, 33.0)
# 무대
SX, SZ = 53.0, 62.0
m.box((SX, 0.02, SZ), (14.0, 0.9, 6.0), hexcol("#3b4148"), top=hexcol("#5a6068"))
for k in range(3): m.box((SX - 7.6 + k * 0.0, 0.02 + k * 0.3, SZ - 3.6 + k * 0.35 - 1.0), (1.2, 0.3, 0.35), hexcol("#4a5058"))
for v in (-1, 1): m.box((SX + v * 7.2, 0.92, SZ + 2.4), (0.25, 4.8, 0.25), hexcol("#2b2f34"))
m.box((SX, 3.0, SZ + 2.5), (14.2, 2.8, 0.15), hexcol("#2b2f34"))
for k, col in enumerate(("#e07a5f", "#f2cc8f", "#81b29a", "#3f78c8", "#f2c230")):          # 알록달록 현수막
    m.box((SX - 5.6 + k * 2.8, 3.2, SZ + 2.4), (2.7, 2.4, 0.05), hexcol(col))
m.box((SX, 5.72, SZ + 2.4), (14.6, 0.22, 0.3), hexcol("#2b2f34"))
for v in (-1, 1):                                                                      # 스피커
    m.box((SX + v * 8.2, 0.02, SZ - 1.0), (0.8, 1.6, 0.7), hexcol("#1f2226"))
    m.cyl((SX + v * 8.2, SZ - 1.36), 0.25, 0.25, 0.9, 0.91, hexcol("#3a3f45"), seg=10)
def chair(x, z, yaw, col):
    R = frame(x, z, yaw)
    m.box((x, 0.45, z), (0.44, 0.05, 0.44), col, yaw=yaw)
    bx, bz = R(-0.2, 0.0); m.box((bx, 0.5, bz), (0.05, 0.45, 0.42), col, yaw=yaw)
    for u in (-0.18, 0.18):
        for v in (-0.18, 0.18):
            lx, lz = R(u, v); m.box((lx, 0.02, lz), (0.04, 0.43, 0.04), hexcol("#9aa0a6"))
SEATS = []
for r in range(4):
    for c_ in range(10):
        x = SX - 6.3 + c_ * 1.4; z = SZ - 8.0 - r * 1.5
        if c_ in (4, 5): continue
        chair(x, z, np.pi / 2, hexcol("#3a3f45")); SEATS.append((x, z))
for (x, z) in rnd.sample(SEATS, 14) if hasattr(rnd, "sample") else SEATS[::2][:14]:
    seated_person(m, x, 0.47, z, np.pi / 2, hexcol(rnd.pick(["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e9edf2"])),
                  hexcol(rnd.pick(["#2f3b4c", "#4a5568", "#6b4f3a"])), skin=SKIN[rnd.i(3)], hair=HAIR[rnd.i(4)], style=rnd.pick(HAIR_STYLES),
                  sleeve="long", scale=rnd.u(0.9, 1.0))
standing_person(m, SX + 1.0, 0.92, SZ + 0.5, np.pi / 2, hexcol("#f2f2ee"), hexcol("#2f3b4c"), skin=SKIN[1], hair=HAIR[0], pose=1, sleeve="long")
# 만국기 줄
BUNT = [hexcol(c) for c in ("#e63946", "#f2c230", "#2a9d8f", "#3f6fb5", "#f4f4f0", "#e07a5f")]
poles = [(26.0, 30.0), (26.0, 66.0), (80.0, 66.0), (80.0, 30.0)]
for (x, z) in poles: m.cyl((x, z), 0.06, 0.06, 0.02, 5.0, C["steel"], seg=6)
for a, b in zip(poles, poles[1:] + poles[:1]):
    a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); n = int(L / 0.9)
    for k in range(n):
        t0, t1 = k / n, (k + 0.6) / n; sag = lambda t: 5.0 - 1.2 * 4 * t * (1 - t)
        p0, p1 = a + (b - a) * t0, a + (b - a) * t1; pm = (p0 + p1) / 2
        m.tri((p0[0], sag(t0), p0[1]), (p1[0], sag(t1), p1[1]), (pm[0], sag((t0 + t1) / 2) - 0.45, pm[1]), BUNT[k % len(BUNT)])
    for k in range(20):
        t0, t1 = k / 20, (k + 1) / 20; sag = lambda t: 5.0 - 1.2 * 4 * t * (1 - t)
        p0, p1 = a + (b - a) * t0, a + (b - a) * t1
        m.beam((p0[0], sag(t0), p0[1]), (p1[0], sag(t1), p1[1]), 0.015, 0.015, hexcol("#888888"))

# ── 나무: 은행나무 길(노랑), 느티나무(주황), 둘레 숲 ───────────────────────────
TREES = []
for z in np.arange(-22.0, 56.0, 8.0):
    for v in (-1, 1): TREES.append((v * 6.5 + rnd.u(-0.3, 0.3), z, "ginkgo"))
for x in np.arange(X0 + 6, X1 - 4, 11.0):                                                # 담장 밖 보도 가로수
    if abs(x) < 10 or GAP[0] - 2 < x < GAP[1] + 2: continue
    TREES.append((x, 91.5, "ginkgo"))
for x in np.arange(X0 + 8, X1 - 6, 13.0): TREES.append((x, 111.5, "ginkgo"))
for (x, z) in ((-128, 2), (-128, 30), (-128, 58), (-128, 80), (-20, 76), (-34, 80), (-58, 80), (-82, 80), (-106, 80), (-24, 4), (-24, 24),
               (-136, -14), (-110, -14), (-84, -14), (-58, -14), (-32, -14), (22, 4), (22, 18), (36, 8), (86, 76), (100, 60), (118, 76),
               (132, 40), (132, 16), (110, 30), (88, 22), (132, 62), (-46, -22), (30, -22), (52, -22)):
    TREES.append((x + rnd.u(-1.5, 1.5), z + rnd.u(-1.5, 1.5), rnd.pick(["zelkova", "zelkova", "green", "ginkgo"])))
for (x, z, kind) in TREES:
    if kind == "ginkgo": tree(m, x, z, rnd, y=0.02, scale=rnd.u(0.95, 1.15), leaves=GINKGO, puffs=8)
    elif kind == "zelkova": tree(m, x, z, rnd, y=0.0, scale=rnd.u(1.1, 1.35), leaves=ZELKOVA, puffs=8)
    else: tree(m, x, z, rnd, y=0.0, scale=rnd.u(1.0, 1.25), leaves=GREEN, puffs=7)
    if kind == "ginkgo":                                                                  # 떨어진 은행잎
        for _ in range(46):
            a = rnd.u(0, 2 * np.pi); r = rnd.u(0.3, 3.4)
            px, pz = x + np.cos(a) * r, z + np.sin(a) * r; e = rnd.u(0.045, 0.07); c = rnd.pick(GINKGO)
            m.quad((px - e, 0.045, pz), (px, 0.045, pz - e), (px + e, 0.045, pz), (px, 0.045, pz + e), c)
for x in np.arange(RA + 8, RB - 8, 16.0):                                                # 모형 밖 가로수 (은행나무)
    if X0 - 4 < x < X1 + 4: continue
    tree(m, x, 91.5, rnd, y=0.0, scale=rnd.u(0.95, 1.1), leaves=GINKGO, puffs=6); tree(m, x + 8, 111.5, rnd, y=0.0, scale=rnd.u(0.95, 1.1), leaves=GINKGO, puffs=6)
# D구역 쪽 덤불과 갈대(정화 전 빈 땅)
for _ in range(40):
    x, z = rnd.u(X0 + 4, X1 - 4), rnd.u(Z0 + 4, DZ_FENCE - 4)
    if abs(x - FOX) < 30 and abs(z - FOZ) < 14 or abs(x - 20) < 7 and abs(z + 76) < 7: continue
    reeds(m, x, z, rnd, n=rnd.i(4) + 5, y=0.0, h=rnd.u(0.9, 1.5), col=hexcol("#b9a76a"))
# 풀 포기 · 들꽃 (열린 구역)
for _ in range(1500):
    x, z = rnd.u(X0 + 3, X1 - 3), rnd.u(DZ_FENCE + 2, WZ - 2)
    if -15 < x < 15 or FX0 - 1 < x < FX1 + 1 and FZ0 - 1 < z < FZ1 + 1 or 23 < x < 83 and 27 < z < 69 or 50 < x < 126 and -34 < z < 10: continue
    if rnd.chance(0.85): tuft(m, x, 0.0, z, rnd, mix(C["grass"], hexcol("#6f9a45"), rnd.u(0, 1)), h=rnd.u(0.14, 0.26))
    else: wildflower(m, x, 0.0, z, rnd, rnd.pick([hexcol("#f4f1e8"), hexcol("#f2c230"), hexcol("#c9a3e0")]))

_hx0 = hexcol
def hexcol(c):                                                               # 여기부터는 자잘한 물건: 흰·잿빛 판에 돌판 줄눈이 그려지지 않게 "무늬 없음"이라고 적어요
    v = _hx0(c); return tagged(v, 116) if max(v[:3]) - min(v[:3]) < .14 * max(v[:3]) + .01 and max(v[:3]) > .3 else v
# ── 벤치 · 가로등 · 자전거 ───────────────────────────────────────────────
for z in np.arange(-18.0, 56.0, 16.0):
    lamp(m, -4.2, z, y=0.02); lamp(m, 4.2, z + 8, y=0.02)
    bench(m, -4.0, z + 4.0, -np.pi / 2, y=0.02); bench(m, 4.0, z + 12.0, np.pi / 2, y=0.02)
for x in np.arange(-110.0, -40.0, 14.0): bench(m, x, FZ1 + 3.0, np.pi, y=0.0)
for k, x in enumerate(np.arange(-12.0, -6.0, 1.0)): bicycle(m, x, 64.0, np.pi / 2, col=hexcol(rnd.pick(["#3f6fb5", "#e63946", "#2a9d8f", "#f2c230"])), y=0.02, basket=k % 2 == 0)

# ── 사람들 ──────────────────────────────────────────────────────────────
for _ in range(10): crowd_person(m, rnd.u(-110, -46), rnd.u(18, 66), rnd.u(0, 6.28), rnd, y=0.02)      # 운동장
for _ in range(8): crowd_person(m, rnd.u(28, 78), rnd.u(36, 54), rnd.u(0, 6.28), rnd, y=0.02)          # 광장
for x in (26.0, 31.0, 47.0, 52.0): crowd_person(m, x, PF + rnd.pick([-1.2, 1.2]), -np.pi / 2 if rnd.chance(0.5) else np.pi / 2, rnd, y=0.0)   # 사진 담
for x in (-3.4, 3.2, 9.0): crowd_person(m, x, DZ_FENCE + 2.2, np.pi / 2, rnd, y=0.02)                   # 굴뚝 구경
sphere(m, -78.0, 0.13, 40.0, 0.13, C["white"], seg=10, rings=6)                                          # 공
for (x, z, yaw) in ((-80.0, 37.5, 0.3), (-75.0, 42.0, 3.4)):
    crowd_person(m, x, z, yaw, rnd, y=0.02, scale=0.72, pose=2)

# ── 공원 꾸미기 (2026-12-23, 어림): 정문 광장 화단과 둥근 바닥 무늬, 안내 쉼터, 먹거리 트럭과 파라솔, 잔디 위 돗자리, 놀이터, 그네 의자, 들꽃 길 ──
r2 = Rand(1939); SIGNS = []
def sign(x, z, y, yaw, w, h, t_, s_="", bg="#f4efe2", fg="#2b2a28", edge="#8a6a48", off=.05):
    SIGNS.append({"t": t_, "s": s_, "at": [round(x + np.sin(yaw) * off, 3), round(y, 3), round(z + np.cos(yaw) * off, 3)], "yaw": round(float(yaw), 3), "w": w, "h": h, "bg": bg, "fg": fg, "edge": edge})
for f_ in (1, -1): sign(0.0, WZ, 5.15, 0.0 if f_ > 0 else np.pi, 12.6, .92, "CAMP MARKET", "", "#2e5a46", "#ffffff", "#2e5a46", .16)                # 정문 간판 글씨(점 글꼴은 멀리서 뭉개져 글자판으로)
for t_, s_, x_, y_, z_, yw_, w_, h_ in PSIGN: sign(x_, z_, y_, yw_, w_, h_, t_, s_, "#f3ecd8", "#3a3026", "#8a7a5c", .035)
FLW = [hexcol(c) for c in ("#e85f93", "#f39ab8", "#f6f0f2", "#ffcf4a", "#b98ad6", "#e8563a")]
def flowers(x, z, y, r, n):
    for _ in range(n):
        a, q = r2.u(0, 6.28), r * r2.u(0, 1) ** .5; ellipsoid(m, (x + q * np.cos(a), y + r2.u(.04, .16), z + q * np.sin(a)), (.13, .11, .13), 0.0, r2.pick(FLW), n=6, k=4)
def planter(x, z, r=1.9, tree_kind=None):
    """둥근 화단: 화강석 턱에 걸터앉을 수 있고 가운데 나무, 둘레 꽃."""
    m.cyl((x, z), r, r, .02, .46, hexcol("#b8b2a6"), seg=20, top=hexcol("#6f5a42")); m.cyl((x, z), r + .12, r + .12, .40, .50, hexcol("#cfc9bd"), seg=20, cap=False)
    for k in range(20):
        a0, a1 = 2 * np.pi * k / 20, 2 * np.pi * (k + 1) / 20; q = lambda a, rr: (x + rr * np.cos(a), .50, z + rr * np.sin(a)); m.quad(q(a0, r - .30), q(a0, r + .12), q(a1, r + .12), q(a1, r - .30), hexcol("#d8d3c8"))
    flowers(x, z, .46, r - .4, 46)
    if tree_kind: tree(m, x, z, r2, y=.46, scale=r2.u(.8, .95), leaves=GINKGO if tree_kind == "ginkgo" else ZELKOVA, puffs=7)
for r0, r1, c in ((6.6, 7.0, "#a5553f"), (4.2, 4.5, "#a5553f"), (0.0, 1.5, "#a5553f")):                      # 정문 광장 바닥의 둥근 벽돌 무늬
    for k in range(48): a0, a1 = 2 * np.pi * k / 48, 2 * np.pi * (k + 1) / 48; q = lambda a, rr: (rr * np.cos(a), .034, 69.5 + rr * np.sin(a)); m.quad(q(a0, r0), q(a0, r1), q(a1, r1), q(a1, r0), hexcol(c))
for (x, z, k) in ((-10.6, 75.5, "ginkgo"), (10.6, 75.5, "ginkgo"), (10.6, 63.0, "zelkova")): planter(x, z, 1.9, k)
def board(x, z, yaw, t_, s_, w=2.4, h=1.3):
    c, s = np.cos(yaw), np.sin(yaw)
    for q in (-w / 2 - .06, w / 2 + .06): m.box((x + q * c, .02, z - q * s), (.12, h + 1.15, .12), hexcol("#3b4148"), yaw=yaw)
    m.box((x, .82, z), (w + .1, h + .06, .07), hexcol("#3b4148"), yaw=yaw); m.box((x, h + 1.12, z), (w + .5, .08, .4), hexcol("#1f6b46"), yaw=yaw)
    sign(x, z, .85 + h / 2, yaw, w, h, t_, s_, "#f2f4ee", "#22332a", "#1f6b46")
board(-8.4, 81.6, np.pi, "캠프마켓 안내", "가로수 길 · 잔디 운동장 · 옛 빵 공장 · 조병창 터"); board(-5.4, 60.4, np.pi / 2 * .9, "80년 만에 열린 땅", "2020년 10월, 시민에게 문을 열었어요", 2.2, 1.1)
# 안내 쉼터: 나무 벽과 큰 유리, 넓은 처마
def info_center(x, z):
    m.box((x, .02, z), (9.6, .22, 6.6), hexcol("#a9a59b")); m.box((x, .24, z - .4), (8.0, 3.0, 4.6), hexcol("#8a5f3e")); m.box((x, 3.24, z), (10.4, .26, 7.4), hexcol("#3b4148"), top=hexcol("#565d63"))
    for k in range(27): m.box((x - 3.9 + k * .3, .24, z + 1.92), (.05, 3.0, .04), hexcol("#74502f"))
    m.box((x + .9, .24, z + 1.95), (5.0, 2.5, .08), hexcol("#35586a"))
    for k in range(5): m.box((x - 1.6 + k * 1.25, .24, z + 2.0), (.08, 2.5, .08), hexcol("#e8ecee"))
    for v in (-1, 1): m.box((x + v * 4.6, .24, z + 3.1), (.16, 3.0, .16), hexcol("#3b4148"))
    for u in (-3.2, 3.4): bench(m, x + u, z + 2.75, 0.0, y=.24)
    sign(x, z + 1.99, 3.0, 0.0, 3.6, .42, "캠프마켓 쉼터", "", "#1f6b46", "#ffffff", "#1f6b46", .06)
info_center(-22.0, 64.0)
ground_rect(m, -28.0, -14.0, 67.4, 71.5, .02, C["pave"], C["pave2"], step=2.0)
# 먹거리 트럭과 파라솔 탁자
def food_truck(x, z, yaw, col, t_):
    c, s = np.cos(yaw), np.sin(yaw); P = lambda u, v: (x + u * c + v * s, z - u * s + v * c); B = lambda u, y, v, w, h, d, cc: m.box((P(u, v)[0], y, P(u, v)[1]), (w, h, d), cc, yaw=yaw)
    co = hexcol(col); B(-.4, .55, 0, 3.8, 2.1, 1.9, co); B(2.0, .55, 0, 1.3, 1.45, 1.8, tint(co, .15)); B(2.62, 1.2, 0, .08, .7, 1.6, hexcol("#35586a")); B(-.4, 2.65, 0, 4.0, .12, 2.1, hexcol("#f4f4f0")); B(-.5, 1.25, .955, 2.6, 1.05, .03, hexcol("#8fa9b4")); B(-.5, 2.22, .985, 2.6, .10, .05, hexcol("#e8ecee")); B(-.5, 1.18, 1.15, 2.8, .07, .4, hexcol("#c9a77c"))
    for k in range(9): a, b = P(-1.9 + k * .31, .97), P(-1.9 + (k + 1) * .31, .97); a2, b2 = P(-1.9 + k * .31, 2.0), P(-1.9 + (k + 1) * .31, 2.0); m.quad((a[0], 2.55, a[1]), (b[0], 2.55, b[1]), (b2[0], 2.2, b2[1]), (a2[0], 2.2, a2[1]), co if k % 2 else hexcol("#ffffff"))
    for u in (1.9, -1.5):
        for v in (-.82, .82): q = P(u, v); w = np.array([s, 0, c]) * .11; q3 = np.array([q[0], .36, q[1]]); tube(m, [q3 - w, q3 + w], [.36, .36], hexcol("#1f2023"), n=14); tube(m, [q3 - w * 1.05, q3 + w * 1.05], [.18, .18], hexcol("#b8bcc2"), n=10)
    q = P(-.5, .98); sign(q[0], q[1], .84, yaw, 2.4, .42, t_, "", "#fff7e6", "#5b2f1c", col, .03)
    q = P(-.6, 1.55 - .4); w0 = P(-.95, .972); [m.box((P(u, .978)[0], y_, P(u, .978)[1]), (.34, .22, .02), hexcol(cc), yaw=yaw) for u, y_, cc in ((-1.45, 1.42, "#e9b45c"), (-1.0, 1.42, "#c9733a"), (.42, 1.42, "#f0d9a0"))]   # 창 안 진열대의 먹거리
for (x, z, yaw, col, t_) in ((29.5, 41.0, np.pi / 2, "#e8563a", "빵 공장 토스트"), (29.5, 48.0, np.pi / 2, "#2f8f83", "은행잎 와플"), (29.5, 55.0, np.pi / 2, "#e0a21f", "떡볶이 · 어묵")): food_truck(x, z, yaw, col, t_)
def parasol(x, z, col):
    m.cyl((x, z), .035, .035, .02, 2.4, hexcol("#e8ecee"), seg=6); m.cyl((x, z), .55, .55, .70, .75, hexcol("#f4f4f0"), seg=14)
    for k in range(10): a0, a1 = 2 * np.pi * k / 10, 2 * np.pi * (k + 1) / 10; m.tri((x + 1.45 * np.cos(a0), 2.12, z + 1.45 * np.sin(a0)), (x + 1.45 * np.cos(a1), 2.12, z + 1.45 * np.sin(a1)), (x, 2.62, z), hexcol(col) if k % 2 else hexcol("#f6f6f2"))
    for k in range(3): a = 2 * np.pi * k / 3 + .4; m.cyl((x + 1.0 * np.cos(a), z + 1.0 * np.sin(a)), .2, .2, .02, .46, hexcol("#c9a77c"), seg=8)
for k, (x, z) in enumerate(((35.0, 39.5), (38.6, 43.2), (35.0, 47.4), (38.8, 51.0), (35.4, 55.2))): parasol(x, z, ("#e8563a", "#2f8f83", "#e0a21f", "#3f78c8", "#d8447f")[k]); crowd_person(m, x + 1.6, z + .5, r2.u(0, 6.28), r2, y=.02)
# 잔디 위 돗자리에서 쉬는 가족
for (x, z) in ((-20.0, 12.0), (-26.5, 17.5), (16.5, 24.0), (20.0, 36.0), (-16.0, 30.0), (92.0, 50.0), (100.0, 42.0)):
    yaw = r2.u(0, 3.1); ca, cb = [hexcol(c) for c in r2.pick([("#e2413b", "#f6f6f2"), ("#2f7fc4", "#f6f6f2"), ("#e0a21f", "#fff3d0"), ("#2f8f83", "#e9f4f0")])]; c, s = np.cos(yaw), np.sin(yaw)
    for i in range(8):
        for j in range(6): u, v = -1.2 + i * .3, -.9 + j * .3; Q = lambda a, b: (x + a * c + b * s, .045, z - a * s + b * c); m.quad(Q(u, v), Q(u, v + .3), Q(u + .3, v + .3), Q(u + .3, v), ca if (i + j) % 2 else cb)
    m.box((x + .3 * c, .05, z - .3 * s), (.42, .28, .30), hexcol("#a9744a"), yaw=yaw); m.cyl((x - .4 * c, z + .4 * s), .05, .05, .05, .30, hexcol("#7ec8d8"), seg=8)
    for a, b in ((-.75, -.4), (.8, .35)): seated_person(m, x + a * c + b * s, .06, z - a * s + b * c, r2.u(0, 6.28), hexcol(r2.pick(["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f"])), hexcol("#4a5568"), skin=SKIN[r2.i(3)], hair=HAIR[r2.i(4)], style=r2.pick(HAIR_STYLES), sleeve="long", scale=r2.u(.8, .95))
# 놀이터: 모랫바닥, 나무 오름대와 미끄럼틀, 그네
def playground(x, z):
    m.cyl((x, z), 8.4, 8.4, .0, .10, hexcol("#b08a5c"), seg=30, top=hexcol("#d9c08f"))
    WD, RD, YL_ = hexcol("#9a6b45"), hexcol("#e2413b"), hexcol("#f2c230")
    for a in (-1.3, 1.3):
        for b in (-1.1, 1.1): m.box((x - 2 + a, .1, z + b), (.18, 3.0, .18), WD)
    m.box((x - 2, 1.45, z), (2.8, .12, 2.4), tint(WD, .1)); m.tri((x - 3.6, 3.1, z - 1.4), (x - .4, 3.1, z - 1.4), (x - 2, 4.2, z), RD); m.tri((x - .4, 3.1, z + 1.4), (x - 3.6, 3.1, z + 1.4), (x - 2, 4.2, z), RD); m.tri((x - 3.6, 3.1, z + 1.4), (x - 3.6, 3.1, z - 1.4), (x - 2, 4.2, z), shade(RD, .1)); m.tri((x - .4, 3.1, z - 1.4), (x - .4, 3.1, z + 1.4), (x - 2, 4.2, z), shade(RD, .1))
    for k in range(9):
        f0, f1 = k / 9, (k + 1) / 9; y = lambda f: 1.55 * (1 - f) ** 1.25 + .22; xx = lambda f: x - .6 + f * 3.6; m.quad((xx(f0), y(f0), z - .36), (xx(f0), y(f0), z + .36), (xx(f1), y(f1), z + .36), (xx(f1), y(f1), z - .36), YL_)
        for v in (-.4, .4): m.beam((xx(f0), y(f0) + .16, z + v), (xx(f1), y(f1) + .16, z + v), .08, .32, shade(YL_, .08))
    for k in range(6): m.box((x - 3.5 - k * .28, .1, z), (.28, 1.35 - k * .22, 1.0), WD)
    for a in (2.0, 6.0):
        for s in (-1, 1): m.beam((x + a, .1, z + 4.4 + s * 1.1), (x + a, 2.7, z + 4.4), .12, .12, hexcol("#3f78c8"))
    m.beam((x + 2.0, 2.7, z + 4.4), (x + 6.0, 2.7, z + 4.4), .12, .12, hexcol("#3f78c8"))
    for a in (3.1, 4.9):
        for d in (-.24, .24): m.beam((x + a + d, 2.68, z + 4.4), (x + a + d, .62, z + 4.7), .03, .03, hexcol("#8d9399"))
        m.box((x + a, .58, z + 4.7), (.6, .06, .28), hexcol("#1f2023"))
    for _ in range(7): a, r = r2.u(0, 6.28), r2.u(3.4, 7.4); crowd_person(m, x + r * np.cos(a), z + r * np.sin(a), r2.u(0, 6.28), r2, y=.10, scale=r2.pick([.68, .72, 1.0]))
playground(104.0, 60.0 - 28.0)
# 들꽃이 핀 띠: 가로수 길 양옆과 허문 담장 앞
for _ in range(900):
    side = r2.pick([-1, 1]); x = side * r2.u(8.4, 11.5); z = r2.u(-24, 55)
    if r2.chance(.4): x, z = r2.u(20, 60), 74 + r2.u(-1.8, 1.8)
    wildflower(m, x, 0.0, z, r2, r2.pick([hexcol("#f4f1e8"), hexcol("#f2c230"), hexcol("#c9a3e0"), hexcol("#f08fb0"), hexcol("#ff9a5a")]))
# 구경 온 사람들: 정문 광장, 가로수 길, 가게 앞
for _ in range(14): crowd_person(m, r2.u(-9, 9), r2.u(60, 82), r2.u(0, 6.28), r2, y=.02)
for _ in range(16): crowd_person(m, r2.u(-2.4, 2.4), r2.u(-24, 56), r2.pick([np.pi / 2, -np.pi / 2]) + r2.u(-.3, .3), r2, y=.02, pose=2)
for z in (39.6, 41.4, 46.8, 48.8, 53.9, 55.6): crowd_person(m, 31.6 + r2.u(0, .8), z, np.pi, r2, y=.02)

out = sys.argv[1] if len(sys.argv) > 1 else "campmarket.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
m.save(out, "campmarket-walk")
from retile_glb import retile; retile(out)   # 120 m 칸으로 나눠 화면 밖 칸은 안 그리게 (tools/retile_glb.py)

# ── 움직이는 것 ──────────────────────────────────────────────────────────
# 찻길의 차 (오른쪽 통행: 동쪽으로 가는 차 = 남쪽 차선 아님, 담장 쪽 차선). 횡단보도에 미추가 있으면 정지선 앞에서 서요.
CAR = {nm: build(car, kd, hexcol(cl)) for nm, kd, cl in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"),
                                                       ("car_r", "sedan", "#9e2b2b"), ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#2f8fd0"))}
L_RUN = RB - RA - 10.0
RUN = ["car_w", "bus", "taxi", "car_k", "car_s", "car_r", "car_w", "taxi", "car_s", "car_k"]
for li, (z, yaw, x0, names, spd) in enumerate(((99.5, 0.0, RA + 5.0, RUN, 9.5),
                                                 (104.5, np.pi, RB - 5.0, RUN[::-1], 10.0))):
    for j, nm in enumerate(names):
        stop = (-6.0 - x0) if yaw == 0.0 else (x0 - 6.0)
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], (x0, 0.0, z), yaw, {"kind": "drive", "len": L_RUN, "speed": spd, "phase": (j + 0.37 * li) / len(names),
                      "half": 5.5 if nm == "bus" else 2.3, "lane": li, "stop": round(float(stop), 2), "zone": [-4.0, 96.5, 4.0, 107.5]}))
# 걷는 사람 (팔다리를 흔들며 오가요)
WALKS = [(-1.2, 50.0, np.pi / 2, 60.0), (1.4, -15.0, -np.pi / 2, 55.0), (-120.0, 9.5, 0.0, 80.0), (-36.0, 74.0, np.pi, 80.0),
         (-140.0, 89.5, 0.0, 120.0), (140.0, 93.5, np.pi, 110.0), (-130.0, 110.5, 0.0, 120.0), (10.0, -7.0, 0.0, 40.0), (30.0, 46.0, 0.0, 45.0)]
add_walkers(PARTS, WALKS, rnd, y=0.02)
# 무대 깃발 (펄럭)
FLAG = build(cloth_flag, 1.6, 1.0, [hexcol(c) for c in ("#3f78c8", "#f4f4f0", "#2a9d8f")])
for k, (x, z) in enumerate(((SX - 7.2, SZ + 2.4), (SX + 7.2, SZ + 2.4))):
    m2 = Mesh(); m2.cyl((0, 0), 0.04, 0.04, 0, 1.6, C["steel"], seg=6)
    PARTS.append((f"flag{k}", "flag", FLAG, (x, 5.6, z), np.pi / 2, {"kind": "flag", "len": 1.6, "phase": k * 1.3}))
# 풍선 다발 (흔들)
def balloons(mm):
    for k, col in enumerate(("#e63946", "#f2c230", "#3f78c8", "#2a9d8f", "#f4a3c0")):
        a = k * 1.25; px, pz, py = 0.35 * np.cos(a), 0.35 * np.sin(a), 2.6 + 0.25 * (k % 2)
        sphere(mm, px, py, pz, 0.28, hexcol(col), seg=10, rings=7, sy=1.15)
        mm.beam((0, 0, 0), (px, py - 0.3, pz), 0.01, 0.01, hexcol("#dddddd"))
BAL = build(balloons)
for k, (x, z) in enumerate(((SX - 9.0, SZ - 3.0), (SX + 9.0, SZ - 3.0), (8.0, 70.0))):
    PARTS.append((f"bal{k}", "balloons", BAL, (x, 0.02, z), 0.0, {"kind": "sway", "phase": k * 0.9}))
# 까치 (검은 머리·하얀 배, 날개 퍼덕)
def magpie_body(mm):
    K, W, B = hexcol("#1d1f24"), hexcol("#f2f2ee"), hexcol("#2a3c5c")
    ellipsoid(mm, (0, 0, 0), (0.22, 0.09, 0.08), 0.0, K, n=8, k=6)
    ellipsoid(mm, (-0.02, -0.03, 0), (0.12, 0.06, 0.075), 0.0, W, n=8, k=5)
    sphere(mm, 0.2, 0.05, 0, 0.065, K, seg=8, rings=4)
    mm.beam((0.25, 0.04, 0), (0.33, 0.035, 0), 0.025, 0.02, hexcol("#222222"))
    flat(mm, [(-0.18, 0.02, -0.035), (-0.5, 0.05, 0.0), (-0.18, 0.02, 0.035)], B)
def magpie_wing(mm, side):
    s = side; K, W = hexcol("#1d1f24"), hexcol("#f2f2ee")
    flat(mm, [(0.06, 0, 0), (0.08, 0, s * 0.18), (0.0, 0, s * 0.4), (-0.1, 0, s * 0.34), (-0.08, 0, 0)], K)
    flat(mm, [(0.02, 0.003, s * 0.12), (0.04, 0.003, s * 0.24), (-0.04, 0.003, s * 0.26), (-0.05, 0.003, s * 0.13)], W)
MB = scaled(build(magpie_body), 1.3); MW = {s: scaled(build(magpie_wing, s), 1.3) for s in (-1, 1)}
for k, (x, z, r, h) in enumerate([(-60, 20, 16, 9), (40, 10, 14, 11), (-10, -50, 20, 14)]):
    PARTS.append((f"mag{k}", "magpie", MB, (x, 0.0, z), 0.0, {"kind": "fly", "r": r, "h": h, "speed": 0.3 + 0.05 * (k % 2), "phase": k * 0.7}))
    for s in (-1, 1):
        PARTS.append((f"mag{k}w{s}", f"mwing{s}", MW[s], (x, 0.0, z), 0.0, {"kind": "flap", "boat": f"mag{k}", "pivot": [0.03, 0.05, 0.08 * s], "phase": k + (np.pi if s < 0 else 0)}))

def sp(x, y, z): return [round(float(x), 2), round(float(y), 2), round(float(z), 2)]
SPOTS = {
    "start": sp(0.6, 0.02, 94.5),
    "gate": sp(4.0, 0.02, 80.5),
    "wall": sp(39.0, 0.02, 82.5),
    "field": sp(FCX, 0.02, FCZ),
    "bakery": sp(DX - 6.5, 0.02, BZ + 4.5),
    "foundry": sp(0.0, 0.02, DZ_FENCE + 2.2),
    "soil": sp(40.0, 0.02, DZ_FENCE + 3.5),
    "dbuild": sp(-58.0, 0.02, DZ_FENCE + 3.5),
    "ascom": sp(SX + 17.0, 0.02, SZ - 6.0),
    "area": sp(-14.0, 0.02, 20.0),
}
extras = {"water": -50.0, "minWalkY": -1.0, "fences": FENCES, "spots": SPOTS, "signs": SIGNS, "backdrop": "towers",
          "ground": {"y": -0.02, "color": "#8fa66a", "hole": [[X0, Z0], [X1, Z0], [X1, Z1], [X0, Z1]]}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "campmarket-movers.glb"), "campmarket movers", extras)
print("spots", SPOTS)
