"""자유공원 한미수교100주년기념탑(인천 중구, 1982년)과 둘레 광장을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

자유공원 꼭대기 숲속의 기념탑 광장만 만들어요 (맥아더 장군 동상은 게임에 따로 있어서 넣지 않았어요).
생김새 (사진은 모양만 보고 모델에 넣지 않았어요):
  - 뾰족한 삼각 날 8개: 넷씩 두 무리가 동쪽·서쪽에서 서로 마주 보며 기울어, 날 끝이 광장 가운데 하늘의 한 점(약 21 m)에 거의 모여요.
    무리마다 바깥쪽 큰 날 2개 + 안쪽 조금 작은 날 2개. 날은 아래가 넓고 위가 뾰족한 가늘고 긴 삼각뿔이에요.
    광장 쪽 면은 짙은 녹흑색에 밝은 회색 줄눈이 삼각형·마름모 격자로, 바깥(위) 면은 햇빛에 바랜 청록 녹빛, 모서리는 청록 띠.
  - 날 사이 낮게 꺼진 네모 광장(연회색 정사각 타일), 둘레 높이 약 1.2 m 타일 담과 검은 명판(글자 없이),
    가운데 낮은 네모 받침 위 검은 청동 추상 조각(굵은 고리가 서로 얽힌 모양), 받침 뒤 계단.
  - 남동쪽 모서리로 들어오는 경사로(양옆 돌 타일 옹벽, 걷기 장면의 옹벽에는 두 줄로 기념문 새김), 두 갈래 등,
    북서쪽·서쪽으로 나가는 계단, 둘레 숲(느티·소나무·벚나무), 길가를 따라 낮고 넓은 진달래·회양목 덤불, 공원 산책길.
    땅 받침 가장자리는 매끈한 곡선으로 자르고 마지막 약 7 m 는 지도 바탕색(#fff5e7)으로 스며들어요.

참고 자료 (치수는 어림값):
  - 자리: OpenStreetMap node 928023010 '한미수교백주년기념탑' (ODbL) — 37.476020, 126.621684.
    광장 보행 구역 way 1541064683, 남동쪽 경사로 way 1541064693, 서쪽 길 way 1541064703, 북서쪽 계단 way 1541064690·1541064691,
    남쪽 산책길 way 1541064692 (tools/ref/jayu-park-osm.json).
  - 생김새: 위키미디어 공용 "Jayu Park 20230430 007~016.jpg"(Mobius6, CC BY-SA 4.0) — 경사로·광장·날 올려다본 모습·이름판,
    "인천 자유공원 한미수교백주년기념탑.jpg"(잉여빵, CC BY-SA 3.0) — 경사로에서 본 전체 모습.
    경사로가 남동쪽에서 들어와 광장을 비스듬히 보므로, 사진에서 오른쪽(동쪽) 무리는 바깥 면이, 왼쪽(서쪽) 무리는 안쪽 면이 보여요.
  - 크기: 동서 약 30 m(위성 사진 판단, 조사 노트), 높이는 공식 수치가 없어 사진 속 둘레 큰 나무(약 15 m)보다 높게 약 21 m.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.621684, 37.476020] (기념탑 OSM node).
경도·위도 → 미터: x = (경도 - 126.621684) × 111320·cos(37.476020°), z = -(위도 - 37.476020) × 110540.
공원 땅은 지도 바탕보다 1.3 m 높게 두고(광장을 그만큼 꺼지게), 가장자리에서 지도 높이로 내려가요.
사용: python tools/make_jayu_park.py assets/jayu-park/jayu-park.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, tree, blob, ribbon, smooth_path, _soft, leaf_clump, shade_, _trunk
from figures import tube, standing_person, sphere

C = {k: hexcol(v) for k, v in dict(
    inner="#2a3a33", inner2="#2d3d36", outer="#b9c6a6", outer2="#c9d3b4", outer3="#a9b999", band="#4f9784", band2="#3f7f6e",
    gridi="#8fa097", grido="#8d9c84", tile="#cbc6bc", tile2="#bfbab0", tile3="#d4cfc5", wall="#bab5ab", wall2="#ada89e", wjoint="#8d887e",
    cope="#cbc7be", plaque="#24272a", gran="#cfcbc1", gran2="#bdb8ad", bronze="#3a362f", bronze2="#524b40", ramp="#b9b3a7", ramp2="#aaa498",
    grass="#7aa653", grass2="#6a9a4b", forest="#5c8a45", path="#cfc5ae", path2="#bfb39a", soil="#6b5a45", hedge="#4f7d3c", hedge2="#5f8f45",
    azalea="#d9809f", azalea2="#e7a6bf", lamp="#3a3f44", globe="#f4f1e4", bench="#9d7a55", bench2="#3b4148", sign="#cfcbc1").items()}

PLZ = 0.15        # 광장 바닥
GND = 1.3         # 둘레 공원 땅 (광장보다 약 1.2 m 높음)
HALF = 12.0       # 광장 반 너비
WALL_T = 0.45
TIP = np.array([0.0, 21.0, 0.0])


def P3(x, y, z): return np.array([x, y, z], float)


def _smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)


def rho(x, z):
    return ((abs(x) / 50.0) ** 4 + (abs(z - 2.0) / 48.0) ** 4) ** 0.25


RAMP_DIR = np.array([math.sin(math.radians(137)), -math.cos(math.radians(137))])   # 광장 → 남동쪽 (x, z)
RAMP_N = np.array([-RAMP_DIR[1], RAMP_DIR[0]])
RAMP_O = np.array([HALF - 1.6, HALF - 1.6])      # 경사로가 광장에 닿는 곳 (남동 모서리)
RAMP_L, RAMP_W = 24.0, 3.6


def ramp_coord(x, z):
    d = np.array([x, z]) - RAMP_O; return float(d @ RAMP_DIR), float(d @ RAMP_N)


def H(x, z):
    """공원 땅 높이: 기념탑 둘레는 GND, 가장자리로 가며 지도 바탕(0)으로 내려가요. 경사로 자리는 경사로 높이."""
    y = GND * (1.0 - _smooth(0.6, 0.86, rho(x, z))) + 0.25 * math.sin(x * 0.13 + 1.1) * math.sin(z * 0.11) * (1 - _smooth(0.55, 0.84, rho(x, z)))
    a, b = ramp_coord(x, z)
    if -2 < a < RAMP_L + 4 and abs(b) < RAMP_W / 2 + 0.6: y = min(y, ramp_y(a) - 0.3)
    if max(abs(x), abs(z)) < HALF + 0.3: y = min(y, PLZ - 0.05)
    return y


def ramp_y(a):
    return PLZ + (GND - PLZ) * _smooth(0.0, RAMP_L, a) if a > 0 else PLZ


# ── 삼각 날 ────────────────────────────────────────────────────
def seg_quad(m, a, b, n, w, col):
    """면 위 a→b 를 잇는 가는 줄눈(폭 w), 면 법선 n 쪽으로 살짝 띄움."""
    d = b - a; L = np.linalg.norm(d)
    if L < 1e-6: return
    side = np.cross(n, d / L) * w / 2; off = n * 0.018
    m.quad(a - side + off, b - side + off, b + side + off, a + side + off, col)


def grid_face(m, A, B, T, base_col, line_col, rows, cols, seed, vary=None, inside=None, w=0.03, diag=True):
    """삼각 면 A-B(밑변)-T(끝): 짙은 판 + 줄눈(가로 줄 + 두 방향 빗금 = 삼각·마름모 격자). inside = 날 속 점(줄눈을 바깥으로 띄우려고)."""
    n = np.cross(B - A, T - A); n /= np.linalg.norm(n)
    if inside is not None and n @ ((A + B + T) / 3 - inside) < 0: n = -n
    rr = np.random.default_rng(seed)
    def Pt(a, t): return (1 - t) * (A + a * (B - A)) + t * T
    ts = np.linspace(0, 1, rows + 1) ** 0.9
    for j in range(rows):                                                     # 판: 줄마다 아주 조금씩 다른 색(녹 얼룩)
        t0, t1 = ts[j], ts[j + 1]
        col = mix(base_col, vary, rr.uniform(0, 0.35)) if vary is not None else base_col
        # 구리판마다 산화된 정도를 다르게 하고 마지막 줄은 삼각형으로 닫아요.
        for k in range(cols):
            lo, hi = k / cols, (k + 1) / cols
            panel = tone(col, seed * 100 + j * cols + k, 0.115)
            if j == rows - 1:
                m.tri(Pt(lo, t0), Pt(hi, t0), T, panel)
            else:
                m.quad(Pt(lo, t0), Pt(hi, t0), Pt(hi, t1), Pt(lo, t1), panel)
    for j in range(1, rows):                                                  # 가로 줄
        seg_quad(m, Pt(0, ts[j]), Pt(1, ts[j]), n, w, line_col)
    for j in range(rows-1 if diag else 0):                                                   # 빗금 두 방향 (칸마다 한 번씩)
        for k in range(cols):
            a0, a1 = k / cols, (k + 1) / cols
            if (j + k) % 2 == 0: seg_quad(m, Pt(a0, ts[j]), Pt(a1, ts[j + 1]), n, w, line_col)
            else: seg_quad(m, Pt(a1, ts[j]), Pt(a0, ts[j + 1]), n, w, line_col)
    for k in range(1, cols):                                                   # 끝으로 모이는 세로 줄
        seg_quad(m, Pt(k / cols, 0), Pt(k / cols, 0.97), n, w * 0.8, line_col)


def blade(m, base_mid, tip, wb, db, inward, seed):
    """삼각뿔 날: 밑면 삼각형(광장 쪽 두 모서리 + 바깥 모서리 하나)에서 끝(tip)으로.
    inward = 광장 쪽 수평 방향(+x 또는 -x 단위벡터). 광장 쪽 면은 짙은 녹흑색, 바깥 두 면은 바랜 청록 녹빛."""
    along = np.array([0.0, 0.0, 1.0])
    A = base_mid - along * wb / 2; B = base_mid + along * wb / 2; Bk = base_mid - inward * db
    if inward[0] < 0: A, B = B, A                                              # 감은 방향 맞추기 (광장 쪽 면이 바깥을 보게)
    core = (A + B + Bk) / 3 * 0.75 + tip * 0.25
    grid_face(m, A, B, tip, C["inner"], C["gridi"], 24, 6, seed, vary=C["inner2"], inside=core, w=0.032)
    grid_face(m, B, Bk, tip, C["outer"], C["grido"], 22, 5, seed + 1, vary=C["outer2"], inside=core, diag=False)
    grid_face(m, Bk, A, tip, C["outer3"], C["grido"], 22, 5, seed + 2, vary=C["outer"], inside=core, diag=False)
    # 광장 쪽 면 두 모서리를 따라 청록 띠 (바깥 면 위, 폭 약 0.35 m → 끝으로 가늘게)
    for E0, F in ((A, Bk), (B, Bk)):
        q0, q1 = E0, tip
        inn = (F - E0) / np.linalg.norm(F - E0)
        for t0, t1 in ((0.0, 0.5), (0.5, 1.0)):
            a0 = q0 + (q1 - q0) * t0; a1 = q0 + (q1 - q0) * t1
            w0, w1 = 0.38 * (1 - t0) + 0.04, 0.38 * (1 - t1) + 0.04
            nn = np.cross(F - E0, tip - E0); nn /= np.linalg.norm(nn)
            if nn @ ((E0 + F + tip) / 3 - core) < 0: nn = -nn
            m.quad(a0 + nn * 0.04, a1 + nn * 0.04, a1 + inn * w1 + nn * 0.04, a0 + inn * w0 + nn * 0.04, C["band"])
    # 밑동: 흙에 묻히는 콘크리트 받침
    cen = (A + B + Bk) / 3; return [tuple((cen + (p - cen) * 1.17)[[0, 2]]) for p in (A, B, Bk)]


def blade_base(m, rings):
    """날 네 장을 함께 받치는 콘크리트 단: 바깥선을 하나로 잇고 윗면을 덮어, 모서리마다 얇은 판이 어긋나 보이지 않아요."""
    import shapely
    U = shapely.union_all([shapely.Polygon(r).buffer(.10, join_style="mitre", mitre_limit=1.6) for r in rings]).buffer(.35, join_style="mitre").buffer(-.35, join_style="mitre")
    for g in getattr(U, "geoms", [U]):
        g = shapely.geometry.polygon.orient(shapely.Polygon(g.exterior).simplify(.01), 1.0); top, lip = g.buffer(-.07, join_style="mitre"), GND + .26; R, r = np.array(g.exterior.coords), np.array(shapely.geometry.polygon.orient(top, 1.0).exterior.coords)
        for a, b in zip(R, R[1:]): m.quad(P3(a[0], GND - 1.5, a[1]), P3(b[0], GND - 1.5, b[1]), P3(b[0], lip - .07, b[1]), P3(a[0], lip - .07, a[1]), C["gran2"])
        bev = g.difference(top)
        for part, hy in ((bev, None), (top, lip)):
            for t in shapely.constrained_delaunay_triangles(part).geoms:
                q = np.array(shapely.geometry.polygon.orient(t, -1.0).exterior.coords)[:3]; y = [lip if hy is not None or top.boundary.distance(shapely.Point(p)) < 1e-6 else lip - .07 for p in q]
                m.tri(*[P3(p[0], h, p[1]) for p, h in zip(q, y)], C["gran"])


def blades(m):
    """동·서 두 무리 × (바깥 큰 날 2 + 안쪽 작은 날 2). 큰 날 끝은 가운데 하늘의 한 점 가까이, 작은 날은 그 아래쪽에서 멈춰요."""
    k = 0
    for sx in (1, -1):
        inward = np.array([-sx, 0.0, 0.0]); rings = []
        for sz in (-1, 1):
            # 바깥 큰 날
            bm = P3(sx * (HALF + 1.5), GND - 0.3, sz * 6.4)
            tip = TIP + P3(sx * 0.9, -0.2, sz * 0.75)
            rings.append(blade(m, bm, tip, 5.6, 3.2, inward, 100 + k)); k += 1
            # 안쪽 작은 날 (끝은 같은 점을 향하지만 2/3쯤에서 멈춤)
            bm2 = P3(sx * (HALF + 1.1), GND - 0.3, sz * 2.2)
            aim = TIP + P3(sx * 0.6, 0.0, sz * 0.3)
            tip2 = bm2 + (aim - bm2) * 0.68
            rings.append(blade(m, bm2, tip2, 3.9, 2.3, inward, 200 + k)); k += 1
        blade_base(m, rings)


# ── 광장 · 담 · 조각 ───────────────────────────────────────────
def wall_run(m, p0, p1, y0, y1, inner_n, plaques=()):
    """타일 담 한 토막: 몸통 + 안쪽 면 타일 줄눈(0.6 m) + 갓돌. inner_n = 광장 쪽 수평 법선."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); t = d / L; n = np.asarray(inner_n, float)
    out = -n * WALL_T
    q = [P3(p0[0], y0, p0[1]), P3(p1[0], y0, p1[1]), P3(p1[0], y1, p1[1]), P3(p0[0], y1, p0[1])]
    m.quad(*q, C["wjoint"])
    qo = [P3(p0[0] + out[0], y0, p0[1] + out[1]), P3(p1[0] + out[0], y0, p1[1] + out[1]), P3(p1[0] + out[0], y1, p1[1] + out[1]), P3(p0[0] + out[0], y1, p0[1] + out[1])]
    m.quad(*qo, C["wall2"])
    for a, b in ((q[0], qo[0]), (q[1], qo[1])):
        m.quad(a, b, b + [0, y1 - y0, 0], a + [0, y1 - y0, 0], C["wall2"])
    # 갓돌 (양쪽으로 살짝 나옴)
    e = np.array([n[0], 0, n[1]]) * 0.08; oo = np.array([out[0], 0, out[1]]) - np.array([n[0], 0, n[1]]) * 0.08
    c0 = [P3(p0[0], y1, p0[1]) + e, P3(p1[0], y1, p1[1]) + e, P3(p1[0], y1, p1[1]) + oo, P3(p0[0], y1, p0[1]) + oo]
    m.quad(*c0, C["cope"])
    for cc in (c0[:2], c0[2:]):
        m.quad(cc[0], cc[1], cc[1] + [0, 0.14, 0], cc[0] + [0, 0.14, 0], C["cope"])
    m.quad(*[c + np.array([0, 0.14, 0]) for c in c0], C["cope"])
    # 안쪽 면: 작은 혹두기 돌(한 변 약 24 cm)과 짙은 줄눈
    nu, nv = max(1, round(L / .3)), max(1, round((y1 - y0) / .24)); nn = np.array([n[0], 0, n[1]]) * 0.02
    for a in range(nu):
        for b in range(nv):
            u0, u1 = L * (a + .04) / nu, L * (a + .96) / nu; v0, v1 = y0 + (y1 - y0) * (b + .05) / nv, y0 + (y1 - y0) * (b + .95) / nv; e, f = p0 + t * u0, p0 + t * u1
            m.quad(P3(e[0], v0, e[1]) + nn, P3(f[0], v0, f[1]) + nn, P3(f[0], v1, f[1]) + nn, P3(e[0], v1, e[1]) + nn, tone(C["wall"], int(a * 31 + b * 7 + L * 10), .11))
    for (s0, w) in plaques:                                                    # 검은 명판 (글자 없이)
        a = p0 + t * s0; b = p0 + t * (s0 + w); off = np.array([n[0], 0, n[1]]) * 0.05
        yl, yh = y0 + 0.35, y1 - 0.15
        m.quad(P3(a[0], yl - 0.06, a[1]) + off * 0.6, P3(b[0], yl - 0.06, b[1]) + off * 0.6, P3(b[0], yh + 0.06, b[1]) + off * 0.6, P3(a[0], yh + 0.06, a[1]) + off * 0.6, C["cope"])
        m.quad(P3(a[0], yl, a[1]) + off, P3(b[0], yl, b[1]) + off, P3(b[0], yh, b[1]) + off, P3(a[0], yh, a[1]) + off, C["plaque"])
        for r in range(3):
            yy = yh - 0.18 - r * 0.17; aa = a + t * 0.15; bb = b - t * (0.15 + (0.4 if r == 2 else 0))
            m.quad(P3(aa[0], yy, aa[1]) + off * 1.4, P3(bb[0], yy, bb[1]) + off * 1.4, P3(bb[0], yy + 0.04, bb[1]) + off * 1.4, P3(aa[0], yy + 0.04, aa[1]) + off * 1.4, mix(C["plaque"], C["cope"], 0.25))


def plaza(m, steps=True):
    # 바닥: 연회색 정사각 타일 (1.2 m 칸, 칸마다 조금씩 다른 색)
    # (받침은 옆면만, 타일과 줄눈은 한 겹으로 같은 높이에 겹치지 않게 깔아 깜빡임이 없어요)
    for (ax, az), (bx, bz) in zip([(-HALF, -HALF), (HALF, -HALF), (HALF, HALF), (-HALF, HALF)], [(HALF, -HALF), (HALF, HALF), (-HALF, HALF), (-HALF, -HALF)]):
        m.quad(P3(ax, -0.3, az), P3(bx, -0.3, bz), P3(bx, PLZ, bz), P3(ax, PLZ, az), C["tile2"])
    n = 32; s = 2 * HALF / n; jw = 0.025; jc = mix(C["tile2"], C["wjoint"], 0.5)
    for i in range(n):
        for j in range(n):
            x0, z0 = -HALF + i * s, -HALF + j * s
            t = _soft(x0 * 3.1, z0 * 2.7, 1.0)
            col = mix(C["tile"], C["tile3"] if (i + j) % 2 else C["tile2"], 0.5 + 0.5 * t)
            xa = x0 + s - (jw if i < n - 1 else 0); za = z0 + s - (jw if j < n - 1 else 0)
            m.quad(P3(x0, PLZ, z0), P3(xa, PLZ, z0), P3(xa, PLZ, za), P3(x0, PLZ, za), col)
            if i < n - 1: m.quad(P3(xa, PLZ, z0), P3(x0 + s, PLZ, z0), P3(x0 + s, PLZ, z0 + s), P3(xa, PLZ, z0 + s), jc)
            if j < n - 1: m.quad(P3(x0, PLZ, za), P3(xa, PLZ, za), P3(xa, PLZ, z0 + s), P3(x0, PLZ, z0 + s), jc)
    y0, y1 = PLZ, GND + 0.42
    H_ = HALF
    # 담: 동·서·남·북. 남동 모서리(경사로), 북서 모서리(계단), 서쪽 가운데(계단)는 열려 있어요.
    gap_se = RAMP_W / 2 + 0.35
    wall_run(m, (H_, -H_), (H_, H_ - 3.2), y0, y1, (-1, 0), plaques=((4.0, 2.4), (13.0, 2.4)))                  # 동
    wall_run(m, (H_ - 3.2, H_), (-H_, H_), y0, y1, (0, -1), plaques=((7.5, 2.4),))                              # 남
    if steps:
        wall_run(m, (-H_, H_), (-H_, 3.0), y0, y1, (1, 0))                                                      # 서 (남쪽 토막)
        wall_run(m, (-H_, -1.5), (-H_, -H_ + 3.4), y0, y1, (1, 0), plaques=((2.5, 2.4),))                       # 서 (북쪽 토막)
    else: wall_run(m, (-H_, H_), (-H_, -H_ + 3.4), y0, y1, (1, 0), plaques=((13.6, 2.4),))                      # 걷기 장면: 사진 008·009 처럼 서쪽 담이 끊기지 않아요
    wall_run(m, (-H_ + 3.4, -H_), (H_, -H_), y0, y1, (0, 1), plaques=((6.0, 2.4), (14.5, 2.4)))                # 북
    # 남동 모서리: 경사로 양옆 날개 담 (모서리를 비스듬히 자름)
    a = RAMP_O + RAMP_N * gap_se; b = RAMP_O - RAMP_N * gap_se
    wall_run(m, (H_, H_ - 3.2), (b[0], b[1]), y0, y1, (-0.7, -0.7))         # (2026-12-14 고침: 두 날개 담의 끝점이 바뀌어 경사로 입구를 막고 있었어요)
    wall_run(m, (a[0], a[1]), (H_ - 3.2, H_), y0, y1, (-0.7, -0.7))
    for px, pz in ((-H_, H_), (H_, -H_), (H_, H_ - 3.2), (H_ - 3.2, H_)):                               # 담이 꺾이는 모서리마다 네모 기둥: 두 담의 끝이 어긋나 보이지 않게
        ox, oz = np.sign(px) * WALL_T / 2 if abs(px) == H_ else 0., np.sign(pz) * WALL_T / 2 if abs(pz) == H_ else 0.
        m.box((px + ox, GND - 0.5, pz + oz), (WALL_T + .24, y1 - GND + 0.5 + .14, WALL_T + .24), C["wall2"]); m.box((px + ox, y1 + .14, pz + oz), (WALL_T + .4, .12, WALL_T + .4), C["cope"])
    # 서쪽 계단 (광장 → 서쪽 숲길) · 북서 모서리 계단
    for k in range(6 if steps else 0):                                                                 # 걷기 장면은 park_corner.monument 가 흙막이 담까지 갖춘 계단을 놓아요
        yy = PLZ + (GND - PLZ) * (k + 1) / 6
        m.box((-H_ + 0.3 - k * 0.38 - 0.2, 0.0, 0.75), (0.42, yy, 4.4), C["gran2"], top=C["gran"])
    pts = [(-H_ + 3.4, -H_), (-H_, -H_ + 3.4)]
    d = np.array([-0.7071, -0.7071]); cpt = np.array([-H_ + 1.7, -H_ + 1.7])
    for k in range(6 if steps else 0):
        yy = PLZ + (GND - PLZ) * (k + 1) / 6; c = cpt + d * (0.4 + k * 0.38)
        m.box((c[0], 0.0, c[1]), (0.42, yy, 4.6), C["gran2"], yaw=math.radians(45), top=C["gran"])
    # 가운데: 낮은 네모 단 + 받침 + 청동 고리 조각, 단 뒤(북서) 계단 두 단
    def prism(Q, y0_, y1_, side, top, seam=.62):                                                      # 각진 화강석 단(사진 009): 옆면은 판석 이음매
        for a, b in zip(Q, Q[1:] + Q[:1]):
            a, b = np.array(a, float), np.array(b, float); n_ = max(1, int(round(np.hypot(*(b - a)) / seam)))
            for k in range(n_):
                p, q = a + (b - a) * k / n_, a + (b - a) * ((k + 1) / n_ - .003); c_ = mix(side, C["gran2"], .25 + .5 * ((k * 7) % 4) / 3)
                m.quad(P3(p[0], y0_, p[1]), P3(p[0], y1_, p[1]), P3(q[0], y1_, q[1]), P3(q[0], y0_, q[1]), c_); e = a + (b - a) * (k + 1) / n_; m.quad(P3(q[0], y0_, q[1]), P3(q[0], y1_, q[1]), P3(e[0], y1_, e[1]), P3(e[0], y0_, e[1]), C["wjoint"])
        for k in range(1, len(Q) - 1): m.tri(P3(Q[0][0], y1_, Q[0][1]), P3(Q[k + 1][0], y1_, Q[k + 1][1]), P3(Q[k][0], y1_, Q[k][1]), top)
    prism([(-3.3, -2.5), (2.9, -2.9), (3.5, 2.2), (-1.0, 3.3)], PLZ, PLZ + .5, C["gran"], hexcol("#d9d5cb")); prism([(.35 + (x - .35) * .62, (z + .1) * .62 - .1) for x, z in ((-3.3, -2.5), (2.9, -2.9), (3.5, 2.2), (-1.0, 3.3))], PLZ + .5, PLZ + .68, C["gran"], hexcol("#d2cdc1"))      # 윗단은 아랫단과 나란한 모양
    rings_sculpture(m, (0.0, PLZ + 0.68, 0.0))


def torus(m, c, axis_u, axis_v, R, r, col, n=32, k=12, col2=None):
    c = np.asarray(c, float); U = np.asarray(axis_u, float); V = np.asarray(axis_v, float); W = np.cross(U, V)
    rings = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        ctr = c + R * (math.cos(a) * U + math.sin(a) * V); rad = math.cos(a) * U + math.sin(a) * V
        rings.append([ctr + r * (math.cos(b) * rad + math.sin(b) * W) for b in np.linspace(0, 2 * math.pi, k, endpoint=False)])
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        for j in range(k):
            j2 = (j + 1) % k
            up = (A[j][1] + B[j2][1]) / 2 > c[1] + R * 0.3
            m.quad(A[j], B[j], B[j2], A[j2], col2 if (col2 is not None and up) else col)


def rings_sculpture(m, base):
    """올리브빛 청동 추상 조각(높이 약 1.75 m, 사진 008·009): 굵은 덩어리 둘이 앞뒤로 얽히고, 위로 가는 팔이 접혀 올라가요."""
    bx, by, bz = base; k = 18; c0, c1, c2 = hexcol("#4a4637"), hexcol("#6f6950"), hexcol("#a39b76"); q = math.radians(52); s = .74
    o = lambda p: P3(bx + s * (p[0] * math.cos(q) + p[2] * math.sin(q)), by + s * p[1], bz + s * (-p[0] * math.sin(q) + p[2] * math.cos(q)))
    def limb(P, n=10):
        P = np.array(P, float); Z = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); R = []
        for i in range(len(P) - 1):
            for t in np.arange(n) / n:
                a, b, c, d = Z[i:i + 4]; R.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        R = np.array(R + [P[-1]]); t0, t1 = R[0] - R[1], R[-1] - R[-2]; cap = []
        for e, t, sg in ((R[0], t0, 1), (R[-1], t1, -1)):                                              # 둥근 끝
            t = t[:3] / np.linalg.norm(t[:3]); cap.append([np.r_[e[:3] + t * e[3] * math.sin(a), e[3] * math.cos(a)] for a in (np.array([1.45, 1.1, .7, .35]) if sg > 0 else np.array([.35, .7, 1.1, 1.45]))])
        R = np.vstack([cap[0], R, cap[1]]); T = np.gradient(R[:, :3], axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], (.3, .2, 1.)); rows = []
        for p, d in zip(R, T): u = u - d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); rows.append([p[:3] + p[3] * (math.cos(a) * u + math.sin(a) * v) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
        for A, B in zip(rows, rows[1:]):
            for j in range(k):
                f = (A[j], A[(j + 1) % k], B[(j + 1) % k], B[j]); c = np.mean(f, 0); nn = np.cross(f[1] - f[0], f[3] - f[0]); up = nn[1] / (np.linalg.norm(nn) + 1e-9); m.quad(*[o(p) for p in f], mix(c1, c2, up) if up > 0 else mix(c1, c0, -up))
    limb([(-.78, 1.83, .02, .20), (-.42, 2.12, .0, .25), (.02, 2.2, -.05, .25), (.36, 1.82, -.1, .27), (.62, 1.36, -.12, .30), (.5, .95, -.12, .34)])     # 위로 접힌 팔
    limb([(-.38, 1.34, .34, .17), (-.1, 1.22, .36, .27), (.3, 1.1, .36, .38), (.68, .78, .34, .34), (1.0, .46, .3, .27), (1.2, .33, .26, .26)])              # 앞의 굵은 덩어리
    limb([(-1.06, 1.14, .05, .25), (-1.0, .8, .06, .22), (-.78, .46, .08, .34), (-.4, .4, .06, .4), (.05, .4, 0, .38), (.5, .36, -.1, .33)])                 # 왼쪽 아래
    limb([(-.42, 1.05, -.2, .2), (-.1, .75, -.2, .3), (.25, .45, -.15, .32)])


# ── 경사로 ────────────────────────────────────────────────────
def ramp_top(a):
    """옹벽 윗선: 들어갈 때는 허리 높이, 안으로 갈수록 머리 위로 높아져요(사진 014)."""
    return GND + 0.62 + 0.9 * (1 - _smooth(RAMP_L - 6.5, RAMP_L - 1.0, a)) if a > 0 else GND + 1.52


def ramp(m, bank=True, joints=True):
    """남동쪽에서 광장으로 내려오는 경사로: 판석 바닥, 양옆 돌 타일 옹벽(광장 쪽이 높음), 입구 벽 이름판 자리, 두 갈래 등."""
    def W(a, b, y): p = RAMP_O + RAMP_DIR * a + RAMP_N * b; return P3(p[0], y, p[1])
    n = 32; As = np.linspace(-0.4, RAMP_L, n + 1)
    def floor(u, v, l, r, col):
        m.quad(W(u, l, ramp_y(u)+.01), W(v, l, ramp_y(v)+.01),
               W(v, r, ramp_y(v)+.01), W(u, r, ramp_y(u)+.01), col)
    for i in range(n):
        a0, a1 = As[i], As[i + 1]
        # 석재 판석과 배수띠. 판과 줄눈은 서로 겹치지 않게 한 평면에 깔아요.
        if not joints: floor(a0, a1, -RAMP_W/2, RAMP_W/2, C["tile2"])                           # 걷기 장면은 바닥 무늬를 셰이더가 그려요
        for jb in range(6 if joints else 0):
            b0 = RAMP_W * (jb/6 - .5)
            b1 = b0 + RAMP_W/6
            col = tone(C["tile2"] if 0 < jb < 5 else C["ramp2"], i*6+jb, .055)
            floor(a0, a1-.019, b0, b1-.017, col)
            floor(a0, a1-.019, b1-.017, b1, C["wjoint"])
        if joints: floor(a1-.019, a1, -RAMP_W/2, RAMP_W/2, C["wjoint"])
        m.quad(W(a0, -RAMP_W / 2, -0.3), W(a1, -RAMP_W / 2, -0.3), W(a1, RAMP_W / 2, -0.3), W(a0, RAMP_W / 2, -0.3), C["ramp2"])
    for sb in (-1, 1):                                                            # 옹벽: 위 끝은 땅보다 0.5 m 높은 담
        b_in, b_out = sb * (RAMP_W / 2 + 0.02), sb * (RAMP_W / 2 + 0.5)
        for i in range(n):
            a0, a1 = As[i], As[i + 1]; t0, t1 = ramp_top(a0), ramp_top(a1)
            fl0, fl1 = ramp_y(a0), ramp_y(a1)
            m.quad(W(a0, b_in, fl0), W(a1, b_in, fl1), W(a1, b_in, t1), W(a0, b_in, t0), C["wjoint"])
            m.quad(W(a0, b_out, fl0 - 0.3), W(a1, b_out, fl1 - 0.3), W(a1, b_out, t1), W(a0, b_out, t0), C["wall2"])
            for y_, h_ in ((0, 0), (0.1, 0.1)): m.quad(W(a0, b_in - sb * 0.07, t0 + y_), W(a1, b_in - sb * 0.07, t1 + y_), W(a1, b_out + sb * 0.06, t1 + y_), W(a0, b_out + sb * 0.06, t0 + y_), C["cope"])
            for b_ in (b_in - sb * 0.07, b_out + sb * 0.06): m.quad(W(a0, b_, t0), W(a1, b_, t1), W(a1, b_, t1 + 0.1), W(a0, b_, t0 + 0.1), C["cope"])
            if bank: m.quad(W(a0, b_out, t0 - 0.12), W(a1, b_out, t1 - 0.12), W(a1, b_out + sb * 2.6, GND - 0.04), W(a0, b_out + sb * 2.6, GND - 0.04), C["grass2"])   # 담 뒤로 북돋운 흙 (걷기 장면은 실제 땅에 맞춰 따로 만들어요)
            nv = 16                                                                # 작은 혹두기 돌 (사진 014: 담 높이에 스무 켜 가까이 쌓인 잔돌이라 열여섯 켜로 나눠요)
            for r in range(nv):
                for c in range(4):
                    u0, u1 = a0 + (a1 - a0) * (c + .04) / 4, a0 + (a1 - a0) * (c + .96) / 4; f = lambda u, k: ramp_y(u) + (ramp_top(u) - ramp_y(u)) * k
                    bb = b_in - sb * 0.02; k0, k1 = (r + .05) / nv, (r + .95) / nv
                    m.quad(W(u0, bb, f(u0, k0)), W(u1, bb, f(u1, k0)), W(u1, bb, f(u1, k1)), W(u0, bb, f(u0, k1)), tone(C["wall"], i * 131 + r * 17 + c * 5 + (sb > 0), .11))
        e = W(RAMP_L, b_in, 0)                                                     # 끝 막음
        m.quad(W(RAMP_L, b_in, GND - 0.3), W(RAMP_L, b_out, GND - 0.3), W(RAMP_L, b_out, ramp_top(RAMP_L) + .1), W(RAMP_L, b_in, ramp_top(RAMP_L) + .1), C["cope"])
        c = W(-.42, sb * (RAMP_W / 2 + .26), 0); y_ = ramp_top(-.4) + .16                             # 광장 담과 만나는 모서리: 돌기둥으로 닫아요
        m.box((c[0], PLZ - .3, c[2]), (.66, y_ - PLZ + .3, .66), C["wall2"], yaw=math.radians(45)); m.box((c[0], y_, c[2]), (.78, .12, .78), C["cope"], yaw=math.radians(45))
    # 깎아 낸 잔디 지형과 높이 차가 생기지 않게 끝단을 연장해요.
    for j in range(6):
        b = -1.8+j*.6
        m.quad(W(RAMP_L,b,GND+.01),W(RAMP_L+3,b,GND+.035),W(RAMP_L+3,b+.6,GND+.035),W(RAMP_L,b+.6,GND+.01), C["tile2" if j%2 else "tile"])
    # 두 갈래 등 (경사로 입구 왼쪽)
    p = W(RAMP_L - 1.0, -RAMP_W / 2 - 1.2, 0)
    m.cyl((p[0], p[2]), 0.09, 0.07, GND, GND + 4.3, C["lamp"], seg=8)
    for y, r, h in ((0,.195,.12),(.12,.145,.38),(.5,.16,.055),(3.83,.109,.12),(4.26,.108,.08)):
        m.cyl((p[0],p[2]),r,r*.93,GND+y,GND+y+h,C["lamp"],seg=12)
    for sgn in (-1, 1):
        q = p + np.array([sgn * 0.55, 0, 0])
        m.beam(P3(p[0], GND + 3.9, p[2]), P3(q[0], GND + 4.05, q[2]), 0.05, 0.05, C["lamp"])
        m.cyl((q[0],q[2]),.155,.052,GND+4.0,GND+4.09,C["lamp"],seg=12)
        sphere(m, q[0], GND + 3.85, q[2], 0.2, C["globe"], seg=16, rings=9)


# ── 공원 땅 · 나무 · 길 ─────────────────────────────────────────
MAPBG = hexcol("#fff5e7")      # 게임 지도 바탕색 (make_baedari.py 와 같은 값): 땅 받침 가장자리가 이 색으로 스며들어요
FADE0 = 0.86                   # rho 0.86 → 1.0 (약 7 m) 동안 지도 바탕색으로


def clip_cell(x0, x1, z0, z1, f):
    """네모 칸을 f(x, z) <= 0 인 쪽만 남기고 잘라요 (가장자리가 계단처럼 깨지지 않고 매끈한 곡선이 되게)."""
    cs = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; fs = [f(*c) for c in cs]
    if max(fs) <= 0: return cs
    if min(fs) > 0: return []
    out = []
    for k in range(4):
        a, b = cs[k], cs[(k + 1) % 4]; fa, fb = fs[k], fs[(k + 1) % 4]
        if fa <= 0: out.append(a)
        if (fa <= 0) != (fb <= 0):
            lo, hi = (a, b) if fa <= 0 else (b, a)
            for _ in range(14):
                mid = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
                if f(*mid) <= 0: lo = mid
                else: hi = mid
            out.append(lo)
    return out


def site(m):
    """공원 땅: 2 m 격자, 바깥 테두리는 매끈한 곡선으로 잘라요 (가장자리 색은 edge_fade)."""
    du = 2.0; xs = np.arange(-52.0, 52.0 + du, du); zs = np.arange(-48.0, 52.0 + du, du)
    f = lambda x, z: rho(x, z) - 1.0
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            x0, x1, z0, z1 = xs[i], xs[i + 1], zs[j], zs[j + 1]
            if max(abs(x0), abs(x1)) <= HALF and max(abs(z0), abs(z1)) <= HALF: continue
            poly = clip_cell(x0, x1, z0, z1, f)
            if len(poly) < 3: continue
            i0 = len(m.p)
            for (x, z) in poly:
                m.p.append(P3(x, H(x, z) - 0.03, z)); m.c.append(mix(C["grass2"], C["forest"], _soft(x, z, 1.3)))
            for k in range(1, len(poly) - 1): m.i += [i0, i0 + k, i0 + k + 1]


def edge_fade(m):
    """땅 높이 가까이 있는 점(땅·길·덤불 밑)은 가장자리 약 7 m 동안 지도 바탕색으로 바꿔, 지도 위에 띠가 남지 않게 해요."""
    for k, p in enumerate(m.p):
        r = rho(p[0], p[2])
        if r < FADE0 or p[1] > H(p[0], p[2]) + 0.8: continue
        m.c[k] = mix(m.c[k], MAPBG, _smooth(FADE0, 1.0, r))


def paths(m):
    hf = lambda x, z: H(x, z)
    # 남쪽 산책길 (OSM way 1541064692: 서북서 → 동남동), 경사로 입구와 이어짐
    ribbon(m, smooth_path([(-48.0, 18.4), (-30.0, 21.0), (-18.0, 23.5), (0.0, 28.0), (20.0, 32.0), (30.0, 35.0), (41.0, 40.5)], n=40), 4.0, 0.06, C["path"], C["path2"], hfun=hf)
    e = RAMP_O + RAMP_DIR * (RAMP_L + 0.5)
    ribbon(m, smooth_path([(e[0], e[1]), (e[0] + 2.5, e[1] + 2.5), (e[0] + 3.5, e[1] + 6.0)], n=8), 3.6, 0.07, C["path"], C["path2"], hfun=hf)
    # 서쪽 길 (OSM way 1541064703) · 북서 계단 쪽 길 (way 1541064691)
    ribbon(m, smooth_path([(-HALF - 2.4, 0.8), (-22.0, -1.0), (-32.0, -6.0), (-48.0, -12.5)], n=24), 3.0, 0.06, C["path"], C["path2"], hfun=hf)
    ribbon(m, smooth_path([(-HALF - 0.6, -HALF - 0.6), (-17.0, -18.0), (-20.0, -26.0), (-24.0, -36.0), (-26.0, -44.0)], n=24), 2.6, 0.06, C["path"], C["path2"], hfun=hf)
    # 산책길 가 의자·등
    for x, z, yaw in ((-24.0, 19.0, 0.1), (-8.0, 22.8, 0.2), (8.0, 27.0, 0.22), (24.0, 30.5, 0.3)):
        y = H(x, z)
        m.box((x, y + 0.42, z), (1.8, 0.08, 0.5), C["bench"], yaw=-yaw); m.box((x, y, z), (1.6, 0.42, 0.35), C["bench2"], yaw=-yaw)
    for x, z in ((-16.0, 26.5), (14.0, 33.5), (-36.0, 24.0)):
        y = H(x, z); m.cyl((x, z), 0.08, 0.07, y, y + 4.0, C["lamp"], seg=6)
        for sgn in (-1, 1):
            m.beam(P3(x, y + 3.65, z), P3(x + sgn * 0.5, y + 3.8, z), 0.05, 0.05, C["lamp"]); sphere(m, x + sgn * 0.5, y + 3.6, z, 0.19, C["globe"], seg=8, rings=5)


def tone(col, seed, k=0.08):
    t = (math.sin(seed * 12.9898) * 43758.5453) % 1.0
    return mix(col, np.zeros(3) if t < 0.5 else np.ones(3), k * abs(t - 0.5) * 2)


PINE_LEAF = [hexcol(c) for c in ("#2e5634", "#386340", "#2b4f33", "#41703f")]
BROAD_LEAF = [hexcol(c) for c in ("#4f8a3f", "#5e9649", "#467c3b", "#6a9e50")]
CHERRY = [hexcol(c) for c in ("#efb8c9", "#e8a3b9", "#f3c7d4")]


def red_pine(m, x, z, y0, h, rng):
    """우리 소나무(적송): 붉은 줄기가 한쪽으로 비스듬히 굽어 오르고, 위쪽에만 크기가 다른 잎 뭉치가 불규칙하게 몰린 머리.
    (층층 접시나 원뿔이 아니라 가지 끝마다 뭉친 구름 같은 잎 덩이 — make_landing_memorial.py 와 같은 모양)"""
    ang = rng.uniform(0, 2 * math.pi); lean = rng.uniform(0.3, 1.5)
    dx, dz = math.cos(ang) * lean, math.sin(ang) * lean; wob = rng.uniform(0, 6.28)
    def tr(t): return np.array([x + dx * t ** 1.4 + 0.3 * t * math.sin(t * 4 + wob), y0 + h * 0.8 * t, z + dz * t ** 1.4 + 0.2 * t * math.cos(t * 3 + wob)])
    lo, hi = hexcol("#6e5446"), hexcol("#a9583a")
    ts = (0.0, 0.55, 1.0)
    for a, b in zip(ts, ts[1:]):
        _trunk(m, tr(a) - np.array([0, 0.15 if a == 0 else 0, 0]), tr(b), 0.27 * (1 - 0.5 * a), 0.27 * (1 - 0.5 * b), mix(lo, hi, (a + b) / 2), n=6)
    col0 = PINE_LEAF[int(rng.integers(4))]; top = tr(1.0); W = h * 0.3
    for k in range(int(rng.integers(3, 6))):
        if k == 0: c = top + np.array([0, 0.25, 0]); r = h * 0.15
        else:
            a = ang + rng.uniform(-2.4, 2.4); t = rng.uniform(0.6, 0.9); base = tr(t)
            d = W * rng.uniform(0.45, 1.0)
            c = np.array([base[0] + math.cos(a) * d, y0 + h * (0.8 * t + rng.uniform(-0.02, 0.1)), base[2] + math.sin(a) * d])
            r = h * rng.uniform(0.09, 0.14)
            m.beam(base, c - np.array([0, r * 0.3, 0]), 0.13, 0.13, hi)
        col = tone(col0, int(rng.integers(999)), 0.12)
        leaf_clump(m, c, (r * rng.uniform(1.1, 1.4), r * rng.uniform(0.55, 0.72), r * rng.uniform(0.95, 1.2)), rng.uniform(0, 6.28),
                   mix(col, [1, 1, 1], 0.04), under=shade_(col, 0.38), seed=int(rng.integers(1 << 30)), n=9, k=5, lump=1.3)


def broad_tree(m, x, z, y0, h, rng, cols=None, *, close=False, root_depth=0.15):
    """활엽수(느티·은행·벚): 줄기 + 세 갈래 가지 + 크기 다른 잎 덩이 서넛 (가벼운 판)."""
    cols = BROAD_LEAF if cols is None else cols
    fork = np.array([x + rng.uniform(-0.3, 0.3), y0 + h * 0.42, z + rng.uniform(-0.3, 0.3)])
    _trunk(m, (x, y0 - root_depth, z), fork, 0.26, 0.17, hexcol("#6b5442"), n=6)
    ang0 = rng.uniform(0, 6.28)
    for k in range(3 + int(rng.random() < 0.5)):
        a = ang0 + k * 2.1 + rng.uniform(-0.4, 0.4); d = h * rng.uniform(0.12, 0.24)
        c = np.array([fork[0] + math.cos(a) * d, y0 + h * rng.uniform(0.62, 0.8), fork[2] + math.sin(a) * d])
        if k < 3: m.beam(fork, c - np.array([0, 0.6, 0]), 0.14, 0.14, hexcol("#6b5442"))
        r = h * rng.uniform(0.19, 0.25); col = tone(cols[int(rng.integers(len(cols)))], int(rng.integers(999)), 0.08)
        leaf_clump(m, c, (r, r * 0.78, r * rng.uniform(0.85, 1.1)), a, mix(col, [1, 1, 1], 0.05), under=shade_(col, 0.34),
                   seed=int(rng.integers(1 << 30)), n=12 if close else 10, k=7 if close else 6, lump=0.62 if close else 1.0)


def shrub_mass(m, x, z, yaw, L, W, hgt, col, seed):
    """낮고 넓은 덤불 덩이 (길가·담 따라 길게)."""
    leaf_clump(m, (x, H(x, z) + hgt * 0.45, z), (L / 2, hgt * 0.62, W / 2), yaw, mix(col, [1, 1, 1], 0.04), under=shade_(col, 0.36), seed=seed, n=10, k=5)
    g = np.random.default_rng(seed); d = g.uniform(-0.3, 0.3) * L; e = g.uniform(-0.25, 0.25) * W     # 덩이 하나 더 겹쳐 울퉁불퉁하게
    cx, cz = x + d * math.cos(yaw) + e * math.sin(yaw), z - d * math.sin(yaw) + e * math.cos(yaw)
    leaf_clump(m, (cx, H(cx, cz) + hgt * 0.55, cz), (L * 0.3, hgt * 0.6, W * 0.42), yaw + 0.3, mix(col, [1, 1, 1], 0.08), under=shade_(col, 0.36), seed=seed + 7, n=9, k=5)


def greenery(m, rng):
    def blocked(x, z):
        if max(abs(x), abs(z)) < HALF + 1.5: return True
        a, b = ramp_coord(x, z)
        if -1 < a < RAMP_L + 3 and abs(b) < RAMP_W / 2 + 2.5: return True
        for sx in (1, -1):                                                       # 날 밑동
            if abs(x - sx * (HALF + 1.8)) < 3.5 and abs(z) < 9.5: return True
        if abs(z - (0.3 * x + 26.0)) < 4.0 and abs(x) < 52: return True          # 산책길
        if -52 < x < -12 and abs(z - (-0.25 * (x + 12) - 0.5)) < 3.0: return True
        return rho(x, z) > 0.84
    pts = []; tries = 0
    while len(pts) < 35 and tries < 20000:
        tries += 1; x, z = rng.uniform(-50, 50), rng.uniform(-46, 50)
        if blocked(x, z) or any((x - a) ** 2 + (z - b) ** 2 < 5.2 ** 2 for a, b in pts): continue
        pts.append((x, z))
    for k, (x, z) in enumerate(pts):
        kind = ["broad", "pine", "broad", "pine", "broad", "cherry", "pine", "broad"][k % 8]
        if kind == "pine": red_pine(m, x, z, H(x, z), rng.uniform(8.0, 11.0), rng)
        else: broad_tree(m, x, z, H(x, z), rng.uniform(8.5, 12.0), rng, cols=CHERRY if kind == "cherry" else None)
    # 날 밑동 화단과 담 위: 다듬은 회양목이 길게 이어진 낮은 생울타리
    for sx in (1, -1):
        for k, z in enumerate((-6.9, -2.3, 2.3, 6.9)):
            shrub_mass(m, sx * (HALF + 0.9), z, math.pi / 2, 4.6, 1.3, 0.95, C["hedge"] if k % 2 else C["hedge2"], 300 + k + (sx > 0) * 10)
    for sz in (1, -1):
        for k, x in enumerate((-7.6, -2.8, 2.0, 6.8)):
            if sz > 0 and x > 6.0: continue
            shrub_mass(m, x, sz * (HALF + 0.9), 0.0, 4.6, 1.3, 0.9, C["hedge2"] if k % 2 else C["hedge"], 400 + k + (sz > 0) * 10)
    # 진달래·회양목 덤불: 길 가장자리에 붙어 길게 이어지는 낮은 생울타리 (높이 약 0.8 m, 윗면이 납작한 초록 덩이 여럿이 겹침).
    # 진달래 줄은 초록 잎 위에 작은 분홍 꽃 무더기가 군데군데 얹혀요 (통째로 분홍인 덩이는 없어요).
    lines = [(smooth_path([(-48.0, 18.4), (-30.0, 21.0), (-18.0, 23.5), (0.0, 28.0), (20.0, 32.0), (30.0, 35.0), (41.0, 40.5)], n=60), 2.0),
             (smooth_path([(-HALF - 2.4, 0.8), (-22.0, -1.0), (-32.0, -6.0), (-48.0, -12.5)], n=30), 1.5)]
    props = [(-24.0, 19.0), (-8.0, 22.8), (8.0, 27.0), (24.0, 30.5), (-16.0, 26.5), (14.0, 33.5), (-36.0, 24.0)]   # 의자·등 자리
    greens = [C["hedge"], C["hedge2"], hexcol("#4a7a3b")]; pinks = [C["azalea"], C["azalea2"]]
    seed = 500
    for pl, half in lines:
        pl = np.asarray(pl, float); seg = np.linalg.norm(np.diff(pl, axis=0), axis=1); acc = np.concatenate([[0], np.cumsum(seg)])
        def at(d):
            k = min(int(np.searchsorted(acc, d)) - 1, len(pl) - 2); k = max(k, 0); f = (d - acc[k]) / max(seg[k], 1e-6)
            t = pl[k + 1] - pl[k]; t = t / np.linalg.norm(t); return pl[k] + (pl[k + 1] - pl[k]) * f, t
        for sd in (-1, 1):
            d = rng.uniform(1.0, 6.0)
            while d < acc[-1] - 2.0:
                run = rng.uniform(9.0, 16.0); azalea = rng.random() < 0.55; e = d
                while e < min(d + run, acc[-1] - 1.0):
                    p, t = at(e); nrm = np.array([-t[1], t[0]])
                    q = p + nrm * sd * (half + 0.85 + rng.uniform(-0.1, 0.15)); x, z = float(q[0]), float(q[1])
                    e += rng.uniform(1.6, 1.95)
                    if max(abs(x), abs(z)) < HALF + 1.6 or rho(x, z) > 0.84: continue
                    a_, b_ = ramp_coord(x, z)
                    if -1 < a_ < RAMP_L + 3 and abs(b_) < RAMP_W / 2 + 1.5: continue
                    if any((x - u) ** 2 + (z - w) ** 2 < 2.2 ** 2 for u, w in props): continue
                    yaw = math.atan2(-t[1], t[0]) + rng.uniform(-0.25, 0.25); col = tone(greens[int(rng.integers(3))], seed, 0.08)
                    leaf_clump(m, (x, H(x, z) + 0.36, z), (rng.uniform(1.15, 1.4), rng.uniform(0.42, 0.5), rng.uniform(0.75, 0.95)), yaw,
                               mix(col, [1, 1, 1], 0.05), under=shade_(col, 0.36), seed=seed, n=8, k=5); seed += 1
                    if azalea:                                                            # 윗면에 작은 분홍 꽃 무더기 1~2개
                        for _ in range(1 + int(rng.random() < 0.25)):
                            bx, bz = x + rng.uniform(-0.55, 0.55), z + rng.uniform(-0.4, 0.4); r = rng.uniform(0.28, 0.4)
                            pc = tone(pinks[int(rng.integers(2))], seed, 0.06)
                            leaf_clump(m, (bx, H(x, z) + 0.7, bz), (r, r * 0.42, r * 0.85), rng.uniform(0, 3.1), pc, under=shade_(pc, 0.2), seed=seed, n=6, k=4); seed += 1
                d = e + rng.uniform(4.0, 8.0)

def visitors(m, rng):
    SH = [hexcol(c) for c in ("#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f")]
    PT = [hexcol(c) for c in ("#2b2d42", "#3d405b", "#5c4d3c")]
    for k, (x, z, yaw) in enumerate(((5.5, 6.0, 2.3), (-4.0, 7.5, 0.8), (8.0, -5.0, 3.6))):
        standing_person(m, x, PLZ, z, yaw, SH[k], PT[k % 3], pose=2 if k == 1 else 0, style=["short", "long", "pony"][k])


SUN = np.array([-90.0, 130.0, 95.0]) / np.linalg.norm([-90.0, 130.0, 95.0])   # landmarks-3d.js 의 SUN_DIRECTION 과 같은 값


def save_sunward(m, path, name):
    """save_small 로 저장하되, 굽기가 끝난 뒤 삼각형 감은 방향을 해 쪽으로 맞춰요 (make_incheon_station.py 와 같은 방법)."""
    import bake as bake_mod
    orig = bake_mod.bake
    def bake_sunward(*a, **k):
        res = orig(*a, **k); T, Cc, gl = res[:3]
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flip = n @ SUN < 0
        T[flip] = T[flip][:, [0, 2, 1]]; Cc[flip] = Cc[flip][:, [0, 2, 1]]
        if len(res) > 3: N = res[3]; N[flip] = -N[flip][:, [0, 2, 1]]
        return (T, Cc, gl) + tuple(res[3:])
    bake_mod.bake = bake_sunward
    try: save_small(m, path, name)
    finally: bake_mod.bake = orig


def build():
    rng = np.random.default_rng(1982)
    m = Mesh()
    site(m); plaza(m); ramp(m); blades(m); paths(m); greenery(m, rng); visitors(m, rng)
    edge_fade(m)
    return m


# 걷기 장면에만 들어가는 경사로 지형, 식재와 벽면 기념문
def cut_ramp_ground(triangles, cell, center):
    """광장, 경사로 옹벽 안쪽을 뺀 지형. 사선으로 자른 부분도 원래 땅의 높이와 맞춰요."""
    def clip(poly, distance):
        outside, inside = [], []
        a = poly[-1]
        da = distance(a)
        for b in poly:
            db = distance(b)
            if (da < 0) != (db < 0):
                p = a + da / (da-db) * (b-a)
                outside.append(p)
                inside.append(p)
            (outside if db < 0 else inside).append(b)
            a, da = b, db
        return outside, inside

    def subtract(polys, distances):
        result = []
        for poly in polys:
            for distance in distances:
                outer, poly = clip(poly, distance)
                if len(outer) >= 3:
                    result.append(outer)
                if len(poly) < 3:
                    break
        return result

    cx, cz = center
    x, _, z = (cell[0]+cell[2])/2
    a, b = ramp_coord(x-cx, z-cz)
    square = max(abs(x-cx),abs(z-cz)) < HALF+2
    ramp_area = -3 < a < RAMP_L+3 and abs(b) < RAMP_W/2+3
    if not (square or ramp_area):
        return False
    polys = [cell[:3], [cell[0],cell[2],cell[3]]]
    if square:
        polys = subtract(polys, (lambda p: HALF+p[0]-cx, lambda p: HALF-p[0]+cx,
                                 lambda p: HALF+p[2]-cz, lambda p: HALF-p[2]+cz))
    if ramp_area:
        def uv(p):
            return ramp_coord(p[0]-cx, p[2]-cz)
        polys = subtract(polys, (lambda p: uv(p)[0]+.4, lambda p: RAMP_L-uv(p)[0],
                                 lambda p: RAMP_W/2+.18+uv(p)[1], lambda p: RAMP_W/2+.18-uv(p)[1]))
    for poly in polys:
        for i in range(2,len(poly)):
            if np.linalg.norm(np.cross(poly[i-1]-poly[0],poly[i]-poly[0])) > 1e-5:
                triangles.append((poly[0],poly[i-1],poly[i]))
    return True


def walk_garden(m, clumps=True):
    """경사로 옆에 키 낮은 상록수와 철쭉을 심고, 중앙 통로와 산책로를 비워요."""
    rng = np.random.default_rng(1882)
    for side in (-1,1) if clumps else ():              # 걷기 장면은 잎 무늬 관목(walk-foliage.js)을 대신 심어요
        for i in range(17):
            a = 2.85+i*1.16
            x,z = RAMP_O + RAMP_DIR*a + side*RAMP_N*rng.uniform(3.27,3.61)
            h = rng.uniform(.46,.75)
            col = tone(C["hedge2"] if i%3 else C["hedge"],i,.13)
            leaf_clump(m,(x,GND+.12,z),(1.02,h,.8),-.82,col,under=shade_(col,.33),seed=i,n=10,k=6)
            if i%6 in (1,2,3):
                for j in range(6):
                    theta = j*2.4
                    bx,bz = x+.52*math.cos(theta), z+.44*math.sin(theta)
                    pink = tone(C["azalea2"] if j%2 else C["azalea"], i+j,.1)
                    leaf_clump(m,(bx,GND+h*.84+.12,bz),(.23,.14,.22),theta,pink,
                               under=shade_(pink,.23),seed=i+j,n=7,k=4)

    # AURUM 한미수교 100주년 기념탑 사진에 보이는 옹벽의 두 줄 표기.
    # https://www.aurum.re.kr/Bits/BuildingDoc.aspx?mm=4&num=538&ss=1
    # 글꼴을 포함하지 않고 빌드 환경에 설치된 한글 글꼴을 사용해요.
    from PIL import Image, ImageDraw, ImageFont
    def plate(u,v,h,k,offset,col):
        def P(a,y):
            x,z = RAMP_O+RAMP_DIR*a-RAMP_N*(RAMP_W/2-offset)
            return P3(x,y,z)
        m.quad(P(u,h),P(v,h),P(v,k),P(u,k),col)
    # 경사로에서 가장 높은 쪽의 영문까지 바닥에 묻히지 않게 벽 높이에 맞춰요.
    plate(11,16,.98,1.73,.021,C["cope"])
    for text, size, y, height in (("한미수교 100주년 기념탑",28,1.32,.30),
                                  ("KOREA·U.S.A. CENTENNIAL MONUMENT",15,1.09,.14)):
        for fontfile in ("malgunbd.ttf","AppleGothic.ttf","NotoSansCJK-Bold.ttc"):
            try:
                font = ImageFont.truetype(fontfile,size)
                break
            except OSError:
                continue
        else:
            continue
        image = Image.new("L",(600,60))
        ImageDraw.Draw(image).text((1,1),text,font=font,fill=255)
        mask = np.array(image.crop(image.getbbox())) > 107
        for i,row in enumerate(mask):
            y1 = y+height*(1-i/len(mask))
            for a,b in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
                plate(11.32+4.36*a/len(row),11.32+4.36*b/len(row),y1-height/len(mask),y1,.045,C["plaque"])


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "jayu-park", "jayu-park.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    os.environ.setdefault("GLB_BAKE_LMAX", "6")
    if os.environ.get("JP_DEBUG"):                     # 확인용: 광장·날·경사로만
        m = Mesh(); plaza(m); ramp(m); blades(m); os.environ["GLB_BAKE"] = "0"; save_small(m, out, "debug"); sys.exit()
    m = build()
    print("tris", len(m.i) // 3)
    save_sunward(m, out, "jayu-park")
