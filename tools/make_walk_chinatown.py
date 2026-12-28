"""인천 차이나타운·개항장 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님, 2026-12-07 대개편)

실제 지도 자료로 땅과 길을 잡았어요(data/chinatown_osm.json, prep_chinatown_data.py 참고).
- 길·건물 자리: OpenStreetMap (© OpenStreetMap 기여자). 지도에 건물이 비어 있는 길가는 상가를 지어 채웠어요.
- 땅 높이: SRTM 30m 높이 자료를 부드럽게 다듬은 값. 인천역(0 m)에서 차이나타운 큰길을 따라 공화춘 앞 갈림길까지
  20 m 남짓 올라가고, 청일조계지 경계계단은 12 m 쯤 올라 자유공원 아래 공자상에 닿아요.
- 길 순서(실제와 같음): 인천역 → 길 건너 제1패루 → 오르막 차이나타운 큰길(붉은 벽돌길, 빨간 등) → 공화춘 앞 갈림길
  → 내리막 차이나타운로(짜장면박물관) → 삼국지 벽화거리 → 경계계단 아래 → 개항장 거리(근대건축전시관·개항박물관·대불호텔)
모양은 인터넷 사진을 보고 맞춘 어림 모형이에요(가게 하나하나·크기는 실제와 다를 수 있어요).
움직이는 것(chinatown-movers.glb): 흔들리는 등 줄, 깃발, 오르막을 오르내리는 사람들(땅 높이를 따라 걸어요), 제물량로를 달리는 차.
좌표: x = 동쪽, z = 남쪽, 미터. 원점 = 위도 37.4755, 경도 126.6180. 인천역 앞 높이 = 0.
사용: python make_walk_chinatown.py ../assets/walk/chinatown.glb
"""
import os, sys, json, math
os.environ.setdefault("GLB_AO_POINTS", "6000000")                                    # 넓은 언덕 장면이라 그늘 굽기 점을 넉넉히
import numpy as np
import shapely
from glbkit import Mesh, hexcol, mix, save_parts, foliage_on
import chinatown_port as PORT_, chinatown_gates as GATE, chinatown_street as STREET, chinatown_sights as SIGHTS, park_sights as PARKS_, park_plaza as PLAZA_, park_ground as GROUND_, park_layout as LAYOUT_, park_corner as CORNER_
import park_hongyemun as HONGYE_                                                                  # 벚꽃길 동쪽 끝에서 송학로를 따라 홍예문까지 (2026-12-19)
HONGYE = True
from walkkit import pavilion
from figures import standing_person, sphere, lathe, ellipsoid, frame, tube, SKIN, HAIR
from walkkit import (hangul_text, car, add_walkers, Rand, shade, tint, railing, tree, lamp, bench, crowd_person, place, cloth_flag,
                     hanok_roof, red_lantern, stone_lantern_cn, stone_lantern_jp, stone_lion, GRANITE, PILLAR, DAN_G, DAN_R, DAN_B,
                     GOLD, shop_building, spoked_wheel, soft_t, soft_quad)

rnd = Rand(33)
m = Mesh(); PARTS = []
MD = Mesh()                                                                                    # 잔손질 층(가게 앞면·창틀·처마돌·가로등): 가까이(약 260 m 안)에서만 그려요 → chinatown-detail.glb
HERE = os.path.dirname(os.path.abspath(__file__))
SIGNS = []
GLOW = {"lamp": [], "red": []}                                                                    # 밤 불빛 자리: 가로등 머리(흰 노랑) · 붉은 등(주황)
D = json.load(open(os.path.join(HERE, "data", "chinatown_osm.json"), encoding="utf-8"))
import realnames as REALN_
REAL = REALN_.merge_osm(D); RNAMES = REALN_.RealNames("harbor"); CUR_AT = [None]                                 # 실제 건물 모양·층수(국토교통부)와 실제 가게 이름(상가정보). CUR_AT: 지금 짓는 건물의 자리
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

OX0, OX1, OZ0, OZ1 = -160.0, 560.0, -160.0, 380.0          # 땅 전체 (높이 자료는 x 480 까지, 그 동쪽은 가장자리 높이로 이어요)
IX0, IX1, IZ0, IZ1 = -150.0, 520.0, -150.0, 330.0          # 자세히 만드는 곳 (2026-12-14: 자유공원 꼭대기·맥아더 동상까지 넓혔어요)
C = {k: hexcol(v) for k, v in dict(
    back="#a9a296", back2="#9f9889", grass="#7fa35a", grass2="#6f9550", brick="#b87565", brick2="#aa6a5b", sett="#b0a89c", sett2="#a39b8f", cobble="#8f8d8c",
    cobble2="#7f7d7d", conc="#b9b2a6", conc2="#aaa397", asph="#56585c", asph2="#4d4f53", step="#c3bcae", step2="#b5ae9f",
    plaza="#b2a894", plaza2="#a69c88", line="#eeeeea", yline="#e2b23a", glass="#3f5664", glass2="#4d6570", lit="#ecd9a2").items()}

# ── 장식 도우미 (2026-12-12 손질: 테두리·창틀·처마·난간을 사진처럼) ─────────────────────
# 새 장식은 따로 된 난수만 써요 → 원래 rnd 의 뽑기 순서(건물 색·창 색·사람)는 그대로예요.
DR = Rand(1234)
WOOD_D, WOOD_R, GOLD2 = hexcol("#3e2620"), hexcol("#6e231c"), hexcol("#c9962e")
STONE_W, STONE_G = hexcol("#e4ddcc"), hexcol("#b9b2a3")
GRAN_B = hexcol("#96948d")                                                                          # 사진 001: 계단 난간은 회색 화강석
def slab(mm, x0, x1, y0, y1, z0, z1, col, top=None, sides=True, bottom=True, back=False):
    """로컬 좌표 상자 (x0~x1, y0~y1, z0~z1). 벽에 붙는 뒷면(z0)은 기본으로 안 그려요 (세모 아끼기)."""
    mm.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), col)
    if top is not False: mm.quad((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), top if top is not None else col)
    if bottom: mm.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), col)
    if sides:
        mm.quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), col)
        mm.quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), col)
    if back: mm.quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), col)
def wbox(mm, o, tx, nz, u0, u1, y0, y1, d0, d1, col, top=None, bottom=True, sides=True, topf=True):
    """sides = True(양쪽) · False · 0(u0 쪽만) · 1(u1 쪽만)."""
    """벽 기준 상자: o = 벽 위 기준점 (x, z), tx = 벽을 따라가는 방향, nz = 바깥 방향. u = 벽을 따라, d = 바깥으로."""
    P = lambda u, y, d: np.array([o[0] + tx[0] * u + nz[0] * d, y, o[1] + tx[1] * u + nz[1] * d])
    mm.quad(P(u0, y0, d1), P(u1, y0, d1), P(u1, y1, d1), P(u0, y1, d1), col)
    if topf: mm.quad(P(u0, y1, d0), P(u0, y1, d1), P(u1, y1, d1), P(u1, y1, d0), top if top is not None else col)
    if bottom: mm.quad(P(u0, y0, d0), P(u1, y0, d0), P(u1, y0, d1), P(u0, y0, d1), col)
    if sides is True or (sides is not False and sides == 0): mm.quad(P(u0, y0, d0), P(u0, y0, d1), P(u0, y1, d1), P(u0, y1, d0), col)
    if sides is True or (sides is not False and sides == 1): mm.quad(P(u1, y0, d1), P(u1, y0, d0), P(u1, y1, d0), P(u1, y1, d1), col)
def win_frame(mm, x0, x1, y0, y1, z, col, t=0.09, d=0.08, mull=1, transom=None, sill=None, head=None):
    """로컬 창틀: 바깥 테(양옆·위·아래) + 가운데 살(mull 개) + 가로 살(transom 높이). z = 유리면."""
    slab(mm, x0 - t, x0, y0, y1, z, z + d, col, bottom=False, top=False); slab(mm, x1, x1 + t, y0, y1, z, z + d, col, bottom=False, top=False)
    slab(mm, x0 - t, x1 + t, y1, y1 + t, z, z + d, col); slab(mm, x0 - t, x1 + t, y0 - t, y0, z, z + d, col, bottom=False)
    zf = z + d * 0.5                                                                                     # 살은 앞면만 (얇아서 옆면이 거의 안 보여요)
    for k in range(mull): u = x0 + (x1 - x0) * (k + 1) / (mull + 1); mm.quad((u - t * 0.3, y0, zf), (u + t * 0.3, y0, zf), (u + t * 0.3, y1, zf), (u - t * 0.3, y1, zf), col)
    if transom is not None: mm.quad((x0, transom - t * 0.3, zf), (x1, transom - t * 0.3, zf), (x1, transom + t * 0.3, zf), (x0, transom + t * 0.3, zf), col)
    if sill is not None: slab(mm, x0 - t - 0.06, x1 + t + 0.06, y0 - t - 0.08, y0 - t, z, z + d + 0.1, sill)
    if head is not None: slab(mm, x0 - t - 0.08, x1 + t + 0.08, y1 + t, y1 + t + 0.12, z, z + d + 0.08, head)
def bordered_sign(mm, cx, y0, w, h, z, face, border, depth=0.12, bw=0.07):
    """테두리가 도드라진 간판: 바탕 판 + 둘레 테 (앞으로 조금 나와요)."""
    slab(mm, cx - w / 2, cx + w / 2, y0, y0 + h, z, z + depth, face)
    for a, b, c, d in ((cx - w / 2, cx + w / 2, y0 + h - bw, y0 + h), (cx - w / 2, cx + w / 2, y0, y0 + bw),
                       (cx - w / 2, cx - w / 2 + bw, y0 + bw, y0 + h - bw), (cx + w / 2 - bw, cx + w / 2, y0 + bw, y0 + h - bw)):
        slab(mm, a, b, c, d, z + depth, z + depth + 0.035, border, bottom=False)
def tile_eave(mm, x0, x1, y_wall, y_edge, z_wall, z_edge, tile, tile2, fascia, under, rib=0.24, ends=True, cap=None, lite=False, curl=1.0):
    """벽에 붙은 기와 처마 (로컬): 기와면 + 골 기와(둥근 줄) + 처마 끝 막새 + 서까래 끝 점 + 밑판 + 양 끝 들린 귀."""
    n = max(2, int((x1 - x0) / rib)); du = (x1 - x0) / n
    for j in range(n):                                                                                   # 기와면 (암키와 줄)
        u0 = x0 + j * du; mm.quad((u0, y_wall, z_wall), (u0 + du, y_wall, z_wall), (u0 + du, y_edge, z_edge), (u0, y_edge, z_edge), tile if j % 2 else tile2)
    for j in range(n + 1 if not lite else 0):                                                            # 수키와 골 (도드라진 줄)
        u = x0 + j * du; rc = shade(tile, 0.12)                                                         # 골 = 지붕 모양 두 면 (세모 4개)
        mm.quad((u - 0.06, y_wall, z_wall), (u, y_wall + 0.07, z_wall), (u, y_edge + 0.07, z_edge + 0.04), (u - 0.06, y_edge, z_edge + 0.04), rc)
        mm.quad((u, y_wall + 0.07, z_wall), (u + 0.06, y_wall, z_wall), (u + 0.06, y_edge, z_edge + 0.04), (u, y_edge + 0.07, z_edge + 0.04), tint(rc, 0.12))
        mm.quad((u - 0.05, y_edge - 0.02, z_edge + 0.05), (u + 0.05, y_edge - 0.02, z_edge + 0.05), (u + 0.05, y_edge + 0.1, z_edge + 0.05), (u - 0.05, y_edge + 0.1, z_edge + 0.05), shade(tile, 0.3))
    mm.beam((x0 - 0.05, y_wall + 0.08, z_wall + 0.06), (x1 + 0.05, y_wall + 0.08, z_wall + 0.06), 0.16, 0.16, cap if cap is not None else shade(tile, 0.2))   # 벽에 붙은 마루
    th = 0.14                                                                                            # 밑판 (처마 밑 단청)
    mm.quad((x0, y_wall - th, z_wall), (x1, y_wall - th, z_wall), (x1, y_edge - th, z_edge), (x0, y_edge - th, z_edge), under)
    slab(mm, x0 - 0.04, x1 + 0.04, y_edge - th - 0.16, y_edge - 0.02, z_edge - 0.12, z_edge, fascia, back=True)  # 처마 도리(띠)
    if ends and not lite:                                                                                # 서까래 끝 (파랑·초록 점)
        for j in range(n):
            u = x0 + (j + 0.5) * du; c = DAN_B if j % 2 else DAN_G
            mm.quad((u - 0.05, y_edge - th - 0.13, z_edge + 0.02), (u + 0.05, y_edge - th - 0.13, z_edge + 0.02), (u + 0.05, y_edge - th - 0.04, z_edge + 0.02), (u - 0.05, y_edge - th - 0.04, z_edge + 0.02), c)
    for s, xe in ((-1, x0), (1, x1)):                                                                    # 귀 끝이 위로 휘어 올라가요
        a = np.array([xe, y_edge + 0.02, z_edge]); mm.beam(a, a + np.array([s * 0.3, 0.26, 0.14]) * curl, 0.12 * min(1, curl + 0.2), 0.12 * min(1, curl + 0.2), shade(tile, 0.15))
def disc(mm, c, axis, r, col, n=16, ring=None):
    """원판 (북돌 면·둥근 장식): c 가운데, axis 바라보는 방향. ring=(반지름, 색) 이면 가운데에 한 겹 더."""
    c = np.asarray(c, float); a = np.asarray(axis, float); a /= np.linalg.norm(a)
    u = np.cross(a, [0, 1.0, 0] if abs(a[1]) < 0.9 else [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(a, u)
    for rr, cc, off in ((r, col, 0.0),) + (((ring[0], ring[1], 0.012),) if ring else ()):
        ph = np.linspace(0, 2 * np.pi, n + 1)
        for k in range(n): mm.tri(c + a * off, c + a * off + rr * (np.cos(ph[k]) * u + np.sin(ph[k]) * v), c + a * off + rr * (np.cos(ph[k + 1]) * u + np.sin(ph[k + 1]) * v), cc)
def glyph(mm, cx, cy, s, z, col, seed):
    """간판 한자처럼 보이는 획 (가로·세로·삐침 막대). 진짜 글자는 아니고 멀리서 글씨로 읽히게만 해요."""
    r = np.random.default_rng(seed + 9001); t = s * 0.12; h = s / 2
    def bar(x0, y0, x1, y1):                                                                             # (x0,y0)→(x1,y1) 굵기 t 획
        d = np.array([x1 - x0, y1 - y0]); L = np.hypot(*d) + 1e-9; n = np.array([-d[1], d[0]]) / L * t / 2
        mm.quad((cx + x0 - n[0], cy + y0 - n[1], z), (cx + x1 - n[0], cy + y1 - n[1], z), (cx + x1 + n[0], cy + y1 + n[1], z), (cx + x0 + n[0], cy + y0 + n[1], z), col)
    kind = r.integers(0, 4)
    if kind == 0:                                                                                        # 口 + 가운데 세로 (中 느낌)
        bar(-h * 0.7, h * 0.35, h * 0.7, h * 0.35); bar(-h * 0.7, -h * 0.3, h * 0.7, -h * 0.3); bar(-h * 0.7, h * 0.35, -h * 0.7, -h * 0.3)
        bar(h * 0.7, h * 0.35, h * 0.7, -h * 0.3); bar(0, h, 0, -h)
    elif kind == 1:                                                                                      # 가로 여럿 + 세로 (華·春 느낌)
        for yy in np.linspace(h * 0.8, -h * 0.5, int(r.integers(3, 5))): ww = h * r.uniform(0.55, 0.95); bar(-ww, yy, ww, yy)
        bar(0, h * 0.95, 0, -h * 0.2); bar(0, -h * 0.2, -h * 0.8, -h); bar(0, -h * 0.2, h * 0.8, -h)
    elif kind == 2:                                                                                      # 왼쪽 변 + 오른쪽 몸 (街·館 느낌)
        bar(-h * 0.55, h, -h * 0.85, h * 0.3); bar(-h * 0.6, h * 0.45, -h * 0.6, -h)
        for yy in (h * 0.8, h * 0.2, -h * 0.4): bar(-h * 0.2, yy, h * 0.85, yy)
        bar(h * 0.32, h, h * 0.32, -h); bar(h * 0.85, h * 0.8, h * 0.85, -h * 0.9)
    else:                                                                                                # 위 지붕 + 아래 두 다리 (家·食 느낌)
        bar(0, h, 0, h * 0.75); bar(-h * 0.85, h * 0.7, h * 0.85, h * 0.7); bar(-h * 0.85, h * 0.7, -h * 0.85, h * 0.45)
        bar(-h * 0.5, h * 0.2, h * 0.5, h * 0.2); bar(0, h * 0.2, -h * 0.75, -h); bar(0, h * 0.2, h * 0.75, -h); bar(-h * 0.5, -h * 0.35, h * 0.5, -h * 0.35)
def lattice_rail(mm, x0, x1, y, h, z, col, post_col=None, step=0.9, cap=None):
    """중국식 난간 (로컬 x 방향): 위아래 가로대, 기둥(머리 장식), 사이마다 '回' 무늬 격자."""
    post_col = post_col if post_col is not None else col
    n = max(1, int(round((x1 - x0) / step))); du = (x1 - x0) / n
    slab(mm, x0, x1, y + h - 0.07, y + h, z - 0.05, z + 0.05, cap if cap is not None else col, back=True)
    slab(mm, x0, x1, y + 0.08, y + 0.15, z - 0.03, z + 0.03, col, back=True)
    for k in range(n + 1):
        u = x0 + k * du; slab(mm, u - 0.06, u + 0.06, y, y + h + 0.1, z - 0.06, z + 0.06, post_col, bottom=False)
        if k < n:
            a, b = u + 0.14, u + du - 0.14; yb, yt = y + 0.25, y + h - 0.17
            q = 0.025                                                                                    # 回 무늬: 얇은 판 띠 (앞면만)
            for x0_, x1_, y0_, y1_ in ((a, b, yb - q, yb + q), (a, b, yt - q, yt + q), (a - q, a + q, yb, yt), (b - q, b + q, yb, yt), ((a + b) / 2 - q, (a + b) / 2 + q, yb, yt)):
                mm.quad((x0_, y0_, z), (x1_, y0_, z), (x1_, y1_, z), (x0_, y1_, z), col)

# ── 땅 높이 ──────────────────────────────────────────────────────────
EL = np.array(D["elev"]["h"], float); EST = float(D["elev"]["step"])
_P = np.pad(EL, 1, mode="edge")
EB = 0.5 * EL + 0.5 * sum(_P[1 + a:1 + a + EL.shape[0], 1 + b:1 + b + EL.shape[1]] for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def G0(x, z):
    """SRTM 높이를 매끈하게 펴고 인천역 앞(바닷가 평지)을 0 으로 맞춘 땅 높이."""
    x = np.asarray(x, float); z = np.asarray(z, float)
    fx = np.clip((x - OX0) / EST, 0, EB.shape[1] - 1.001); fz = np.clip((z - OZ0) / EST, 0, EB.shape[0] - 1.001)
    i = fx.astype(int); j = fz.astype(int); u = fx - i; v = fz - j
    s = EB[j, i] * (1 - u) * (1 - v) + EB[j, i + 1] * u * (1 - v) + EB[j + 1, i] * (1 - u) * v + EB[j + 1, i + 1] * u * v
    return np.maximum(0.0, s - 12.0) * sstep(-62, -34, x) + PARK_BUMP(x, z)
_PB = {}
def PARK_BUMP(x, z):
    """자유공원 언덕을 조금(가운데 최대 6 m) 더 높여요. SRTM(30 m 칸)을 펴면 응봉산 꼭대기와 서쪽 벼랑이 무뎌져
    공원 서쪽 끝에서 차이나타운 지붕 너머 바다가 안 보였어요. 공원 경계에서는 0 이라 둘레 길·건물 높이는 그대로예요."""
    if "g" not in _PB:
        _jp = json.load(open(os.path.join(HERE, "data", "jayu_park_osm.json"), encoding="utf-8"))
        poly = np.array(next(w["p"] for w in _jp["ways"] if w["t"].get("leisure") == "park"), float)
        gx = np.arange(OX0, OX1 + 2.0, 2.0); gz = np.arange(OZ0, OZ1 + 2.0, 2.0); XX, ZZ = np.meshgrid(gx, gz)
        px, pz = XX.ravel(), ZZ.ravel(); inside = np.zeros(px.size, bool); n = len(poly); dmin = np.full(px.size, 1e9)
        for i in range(n):
            (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % n]
            inside ^= ((z1 > pz) != (z2 > pz)) & (px < (x2 - x1) * (pz - z1) / ((z2 - z1) + 1e-12) + x1)
            dx, dz = x2 - x1, z2 - z1; t = np.clip(((px - x1) * dx + (pz - z1) * dz) / (dx * dx + dz * dz + 1e-12), 0, 1)
            dmin = np.minimum(dmin, np.hypot(px - x1 - t * dx, pz - z1 - t * dz))
        b = 6.0 * inside * np.clip(dmin / 40.0, 0, 1) ** 2 * (3 - 2 * np.clip(dmin / 40.0, 0, 1))
        _PB["g"] = b.reshape(XX.shape)
    x = np.asarray(x, float); z = np.asarray(z, float); B = _PB["g"]
    fx = np.clip((x - OX0) / 2.0, 0, B.shape[1] - 1.001); fz = np.clip((z - OZ0) / 2.0, 0, B.shape[0] - 1.001)
    i = fx.astype(int); j = fz.astype(int); u = fx - i; v = fz - j
    return B[j, i] * (1 - u) * (1 - v) + B[j, i + 1] * u * (1 - v) + B[j + 1, i] * (1 - u) * v + B[j + 1, i + 1] * u * v

# ── 길 ────────────────────────────────────────────────────────────
WIDTH = {"primary": 15.0, "secondary": 12.0, "tertiary": 8.0, "residential": 6.0, "unclassified": 6.0, "pedestrian": 5.0,
         "living_street": 5.0, "service": 4.0, "steps": 3.0}
NAMED_W = {"차이나타운로44번길": 9.0, "신포로23번길": 8.0, "신포로27번길": 7.0, "차이나타운로55번길": 5.5, "차이나타운로": 8.0}
def resample(pts, step=2.0):
    P = np.array(pts, float); seg = np.hypot(*np.diff(P, axis=0).T); keep = np.r_[True, seg > 0.05]; P = P[keep]
    if len(P) < 2: return None
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(s[-1] / step) + 1); t = np.linspace(0, s[-1], n)
    return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
def smooth(h, k=7, times=3):
    for _ in range(times):
        hp = np.pad(h, k // 2, mode="edge"); h = np.convolve(hp, np.ones(k) / k, mode="valid")
    return h
def pip(px, pz, poly):
    inside = np.zeros(np.shape(px), bool); n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % n]
        inside ^= ((z1 > pz) != (z2 > pz)) & (px < (x2 - x1) * (pz - z1) / ((z2 - z1) + 1e-12) + x1)
    return inside
# ── 자유공원 평평한 자리(2026-12-14): 기념탑 광장·맥아더 동상 마당·석정루 둘레는 땅을 고르게 펴요 ──
import make_jayu_park as JPK                                                                        # 기념탑 모양은 지도 모형과 같은 코드를 써요
MON = np.array([325.4, -57.5]); MAC = np.array([482.4, 79.7]); SJR = np.array([231.5, 48.0])      # 기념탑·동상: OSM node, 석정루: OSM 팔각 광장 가운데 (구글 지도 표시와도 맞아요)
def _pad_y(c, r):
    a = np.linspace(0, 2 * np.pi, 13)[:-1]; return float(np.mean(G0(c[0] + np.cos(a) * r, c[1] + np.sin(a) * r)))
# 인천연구원 BB0000006659 본문 18–19쪽의 두 부지 표고 차만 사용한다.
# 역 앞이 0인 게임 좌표계에서 두 기존 추정치의 평균은 유지한다.
SITE_DELTA = 65.0 - 62.0
site_mean = (_pad_y(MON, 14.0) + _pad_y(np.array([470., 80.]), 8.0)) / 2
Y_MON, Y_MAC = site_mean + SITE_DELTA / 2, site_mean - SITE_DELTA / 2
Y_SJR = _pad_y(SJR, 9.0)
YEO = np.array([267., -14.]); Y_YEO = 48.75   # 네 갈래 길 바로 북서쪽(거리뷰 2025): 붉은 벽돌 길에서 마주 보여요
print("pads", round(Y_MON, 2), round(Y_MAC, 2), round(Y_SJR, 2), "bump at MAC", round(float(PARK_BUMP(482.4, 79.7)), 2), "SJR", round(float(PARK_BUMP(231.5, 48.0)), 2), "MON", round(float(PARK_BUMP(325.4, -57.5)), 2))
PADS = [(MON, 44.0, 58.0, Y_MON), (MAC, 14.0, 36.0, Y_MAC), (SJR, 12.5, 18.0, Y_SJR)]                # 기념탑: 경사로 끝(약 38 m)까지 평평하게
_RO = MON + JPK.RAMP_O
# make_jayu_park.ramp은 경사로 끝에서 3m 더 뻗는 판석을 이미 갖고 있다.
RAMP_ENTRY = _RO + JPK.RAMP_DIR * (JPK.RAMP_L + 3.)
def VIEW_CUT(x, z):
    """석정루 서쪽 바다 쪽 전망: 누각 앞(서쪽 부채꼴 45 m)은 나무를 세우지 않아요 (월미도·영종도 쪽이 트여 보이게)."""
    # 기념탑 입장 지점에서 뒤로 10 m 물러선 카메라와 광장 사이를 비워요.
    delta = np.array([x,z]) - _RO
    if 19 < delta @ JPK.RAMP_DIR < 44 and abs(delta @ JPK.RAMP_N) < 5.4:
        return True
    dx, dz = x - SJR[0], z - SJR[1]; d = math.hypot(dx, dz)
    return d < 45 and dx < 0 and abs(math.atan2(dz, -dx)) < 0.75
# 칸 중심만 검사하면 대각선 경사로가 풀밭 삼각형에 가려져요.
# 균일한 지형 격자를 수정하는 작업이 끝나면 잘라 둔 경계 조각을 붙여요.
_mon_edges = []
def NEAR_MON(x, z):
    """기념탑 광장·경사로 둘레(길을 그리지 않을 곳): 길이 꺼진 광장 위를 판처럼 덮지 않게."""
    x = np.asarray(x, float); z = np.asarray(z, float)
    sq = (np.abs(x - MON[0]) < JPK.HALF + 1.5) & (np.abs(z - MON[1]) < JPK.HALF + 1.5)
    qx, qz = x - _RO[0], z - _RO[1]; a = qx * JPK.RAMP_DIR[0] + qz * JPK.RAMP_DIR[1]; b = qx * JPK.RAMP_N[0] + qz * JPK.RAMP_N[1]
    return sq | ((a > -2.0) & (a < JPK.RAMP_L + 1.0) & (np.abs(b) < JPK.RAMP_W / 2 + 1.2))
JP = json.load(open(os.path.join(HERE, "data", "jayu_park_osm.json"), encoding="utf-8"))
PARK_POLY = np.array(next(w["p"] for w in JP["ways"] if w["t"].get("leisure") == "park"), float)
PPATHS = []
for w in JP["ways"]:
    if w["t"].get("highway") not in ("footway", "path"): continue
    P = np.array(w["p"], float)
    Q = resample(P.tolist(), 1.5)
    if Q is None: continue
    keep = pip(Q[:, 0], Q[:, 1], PARK_POLY) & (Q[:, 0] > OX0 + 3) & (Q[:, 0] < OX1 - 3) & (Q[:, 1] > OZ0 + 3) & (Q[:, 1] < OZ1 - 3)
    cut_ = np.flatnonzero(np.diff(np.r_[0, keep.astype(int), 0]))                                   # 공원 안 토막만 (밖으로 나간 길은 잘라요)
    for a0, a1 in zip(cut_[::2], cut_[1::2]):
        if a1 - a0 >= 3:
            q_ = Q[a0:a1].copy()
            for _ in range(3): q_[1:-1] = (q_[:-2] + 2 * q_[1:-1] + q_[2:]) / 4                         # 꺾인 선을 부드럽게
            PPATHS.append(q_)
# 중앙광장 → 맥아더 동상. 계단의 연장선에 폭 약 3.8m인 보행 면(1541064669)이 있다.
GARDEN_FOOT, GARDEN_TOP = np.array(next(w["p"] for w in JP["ways"] if w["id"] == 1541064694))
GARDEN_RUN = np.linalg.norm(GARDEN_TOP - GARDEN_FOOT)
GARDEN_AXIS = (GARDEN_TOP - GARDEN_FOOT) / GARDEN_RUN
GARDEN_SIDE = np.array([-GARDEN_AXIS[1], GARDEN_AXIS[0]])
ROADS, RAILS = [], []
PLAZAS = []                                                                       # 닫힌 보행 구역(광장·산책 마당): 선이 아니라 면으로 깔아요
STAIR_PTS = None
for r in D["roads"]:
    if r["kind"] == "rail":                                                       # 인천역 서쪽 땅 위 철길만 (수인선은 땅속 터널)
        P = np.array(r["pts"], float); keep = (P[:, 0] < -60) & (P[:, 0] > OX0 + 3) & (P[:, 1] > OZ0 + 3) & (P[:, 1] < OZ1 - 3)
        if keep.sum() >= 2 and np.all(np.hypot(*np.diff(P[keep], axis=0).T) < 120): RAILS.append(P[keep])
        continue
    if r["kind"] not in WIDTH: continue
    if r["kind"] == "steps" and any(abs(p[0] - 200) < 3 and abs(p[1] - 122) < 3 for p in r["pts"]):
        STAIR_PTS = np.array(r["pts"], float); continue                           # 청일조계지 경계계단은 따로 만들어요
    if r["kind"] == "steps" and len(r["pts"]) <= 3 and any(np.hypot(p[0] - qx, p[1] - qz) < 8 for p in r["pts"] for qx, qz in ((178.5, 157.5), (209.0, 100.0))) \
            and sum(np.hypot(*np.diff(np.array(r["pts"], float), axis=0).T)) < 8: continue   # 경계계단 위아래 끝에 겹치던 짧은 토막
    if r["kind"] == "pedestrian" and len(r["pts"]) >= 4 and np.hypot(*(np.subtract(r["pts"][0], r["pts"][-1]))) < 0.5:
        _pp = np.array(r["pts"][:-1], float)
        if not NEAR_MON(*_pp.mean(0)) and (_pp[:, 0].min() > OX0 + 2) and (_pp[:, 0].max() < OX1 - 2) and (_pp[:, 1].min() > OZ0 + 2) and (_pp[:, 1].max() < OZ1 - 2):
            if np.hypot(*(_pp[0] - (381.7, 30))) < .5: _pp = np.delete(_pp, 5, 0)                # 비탈로 내려가던 모서리
            PLAZAS.append(_pp)
        continue
    P = resample(r["pts"])
    if P is None: continue
    hw = NAMED_W.get(r["name"], WIDTH[r["kind"]]) / 2
    if r["kind"] == "primary": hw = 7.5
    if r["kind"] == "steps" and r["name"] == "차이나타운로": hw = 2.4                   # 선린문 아래 자유공원 오르는 큰 계단 (넓어요)
    if r["kind"] == "steps" and np.linalg.norm(P[0]-GARDEN_FOOT) < .2: hw = 1.9
    parkway = r["kind"] in ("pedestrian", "footway", "path") and pip(P[:, 0], P[:, 1], PARK_POLY).mean() > 0.5
    if parkway: hw = 1.5                                                          # 자유공원 안 보행로: 좁은 산책길로 (넓은 판이 겹쳐 풀밭이 조각나지 않게)
    inside = (P[:, 0] > OX0 + hw + 1) & (P[:, 0] < OX1 - hw - 1) & (P[:, 1] > OZ0 + hw + 1) & (P[:, 1] < OZ1 - hw - 1)   # 땅 밖으로 나간 길은 잘라요
    inside &= ~NEAR_MON(P[:, 0], P[:, 1])                                         # 기념탑의 꺼진 광장·경사로 위로는 길을 깔지 않아요
    cut = np.flatnonzero(np.diff(np.r_[0, inside.astype(int), 0]))
    for a0, a1 in zip(cut[::2], cut[1::2]):
        if a1 - a0 < 2: continue
        Q = P[a0:a1]; ROADS.append({"name": r["name"], "kind": r["kind"], "P": Q, "h": smooth(G0(Q[:, 0], Q[:, 1])), "hw": hw, "park": parkway})
for _r in ROADS:                                                                                  # 예전 장면 끝에서 끊기던 마을 길 셋: 둘레 동네의 같은 길에 닿게 끝까지 늘여요
    if _r["kind"] in ("steps", "stairs"): continue
    for _e in ((225.4, -154.9), (236.4, -155.4), (554.6, 83.1)):
        for _s in (0, -1):
            if np.hypot(*(_r["P"][_s] - _e)) > 1.2: continue
            _p, _q = _r["P"][_s], _r["P"][1 if _s == 0 else -2]; _d = (_p - _q) / np.hypot(*(_p - _q)); _x = _p + _d * np.arange(1.6, 7.0, 1.6)[:, None]; _hx = np.full(len(_x), _r["h"][_s])
            _hx = np.asarray(G0(_x[:, 0], _x[:, 1]), float) + (_r["h"][_s] - float(G0(np.array([_p[0]]), np.array([_p[1]]))[0])); _r["P"], _r["h"] = (np.r_[_x[::-1], _r["P"]], np.r_[_hx[::-1], _r["h"]]) if _s == 0 else (np.r_[_r["P"], _x], np.r_[_r["h"], _hx]); print("road end carried on", _r["name"], _p.round(1).tolist())
for _r in ROADS:                                                                                  # 자유공원로: 광장 앞을 지나 북쪽으로 굽어 내려가는 실제 차로 줄
    if _r["name"] == "자유공원로" and _r["P"][:, 0].max() > 400:
        _q = GROUND_.ROAD[(GROUND_.ROAD[:, 0] < 553.2) & (GROUND_.ROAD[:, 1] > OZ0 + 4.5)][::3]; _r["P"], _r["h"], _r["hw"] = _q, smooth(G0(_q[:, 0], _q[:, 1])), GROUND_.LANE
# 계단: 아래(차이나타운로55번길 끝) → 위(공자상). 쉼터를 둔 네 번의 계단.
SB, SM_, ST_ = np.array([178.5, 157.5]), np.array([200.0, 122.0]), np.array([209.0, 100.0])
SP = np.array([SB, SM_, ST_]); SL = np.r_[0, np.cumsum(np.hypot(*np.diff(SP, axis=0).T))]; STAIR_LEN = SL[-1]
S_BOT = float(G0(*SB)) ; S_TOP = S_BOT + 12.0
def stair_at(s):
    s = np.clip(s, 0, STAIR_LEN); k = 0 if s <= SL[1] else 1; u = (s - SL[k]) / (SL[k + 1] - SL[k])
    p = SP[k] + (SP[k + 1] - SP[k]) * u; d = (SP[k + 1] - SP[k]) / np.hypot(*(SP[k + 1] - SP[k])); return p, d
STAIR_OUT = SB - (SM_ - SB) / np.linalg.norm(SM_ - SB) * 3.4                                        # 계단 어귀 마당 가운데
NFL, NST, RUN = 16, 5, 0.36
RISE = (S_TOP - S_BOT) / (NFL * NST); LAND = (STAIR_LEN - NFL * NST * RUN) / (NFL + 1)
NFC = NFL - 2; PLZ_S = LAND + NFC * (NST * RUN + LAND) - LAND; PLZ_L = 5.0                          # 가운데 계단은 열네 번째 쉼터에서 끝나고, 공자상 마당 뒤 양옆 계단으로 길까지 올라가요
def stair_h(s):
    """계단 길이 s 에서 디딤 높이(쉼터는 평평)."""
    y = S_BOT; t = LAND
    if s > PLZ_S: return S_TOP - 2 * NST * RISE + min(2 * NST, max(0, int((s - PLZ_S - PLZ_L) / RUN) + 1 if s > PLZ_S + PLZ_L else 0)) * RISE
    for f in range(NFL):
        if s < t: return y
        n = min(NST, int((s - t) / RUN) + 1) if s < t + NST * RUN else NST
        if s < t + NST * RUN: return y + n * RISE
        y += NST * RISE; t += NST * RUN + LAND
    return y
ss = np.arange(0, STAIR_LEN + 0.01, 1.0)
ROADS.append({"name": "경계계단", "kind": "stairs", "P": np.array([stair_at(s)[0] for s in ss]), "h": np.array([stair_h(s) - 0.35 for s in ss]), "hw": 3.6})

RS = np.concatenate([r["P"] for r in ROADS]); RH = np.concatenate([r["h"] for r in ROADS])
RW = np.concatenate([np.full(len(r["P"]), r["hw"]) for r in ROADS]); RID = np.concatenate([np.full(len(r["P"]), i) for i, r in enumerate(ROADS)])
def nearest_road(x, z):
    """(x, z) 에서 가장 가까운 길 점: (거리, 길 높이, 길 반폭, 길 번호)."""
    x = np.atleast_1d(np.asarray(x, float)); z = np.atleast_1d(np.asarray(z, float))
    d = np.empty(len(x)); k = np.empty(len(x), int)
    for a in range(0, len(x), 800):
        d2 = (x[a:a + 800, None] - RS[None, :, 0]) ** 2 + (z[a:a + 800, None] - RS[None, :, 1]) ** 2
        k[a:a + 800] = np.argmin(d2, axis=1); d[a:a + 800] = np.sqrt(d2[np.arange(len(k[a:a + 800])), k[a:a + 800]])
    return d, RH[k], RW[k], RID[k]
# 길 높이: 땅 높이를 넓게(약 10 m) 펴 둔 '하나의 판'에서 읽어요. 예전처럼 길마다 따로 높이를 다듬으면
# 갈림길에서 두 길이 서로 다른 높이로 겹쳐 바닥이 조각조각 깨진 것처럼 보였어요(2026-12-14 고침).
_GS = 2.0
_gx = np.arange(OX0, OX1 + _GS, _GS); _gz = np.arange(OZ0, OZ1 + _GS, _GS)
_GG = G0(*np.meshgrid(_gx, _gz))
def _blur(a, sig):
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum(); pad = len(k) // 2
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, pad, mode="edge"), k, mode="valid"), 1, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, pad, mode="edge"), k, mode="valid"), 0, a)
_GSM = _blur(_GG, 3)                                                                              # 2 m 칸 × 3 = 약 6 m 너비로 부드럽게
def GS(x, z):
    x = np.asarray(x, float); z = np.asarray(z, float)
    fx = np.clip((x - OX0) / _GS, 0, len(_gx) - 1.001); fz = np.clip((z - OZ0) / _GS, 0, len(_gz) - 1.001)
    i = fx.astype(int); j = fz.astype(int); u = fx - i; v = fz - j
    return _GSM[j, i] * (1 - u) * (1 - v) + _GSM[j, i + 1] * u * (1 - v) + _GSM[j + 1, i] * (1 - u) * v + _GSM[j + 1, i + 1] * u * v
STAIR_ID = next(i for i, r in enumerate(ROADS) if r["kind"] == "stairs")
# OSM 차이나타운로 계단 → 자유공원서로 → 숲길 교차점 → 벚꽃길.
# SRTM을 보간한 높이를 기준으로 교차점과 중간 쉼터를 평평하게 유지해요.
HILL_X = [157.09, 225.44, 246.74, 270.03]
HILL_Z = [-27.8, -28.4, -28.41, -27.96]
def hill_z(x):
    return np.interp(x, HILL_X, HILL_Z)
# 왕의 길, 황좌, 무릉도원, 만리장성, 도화원. 중간 계단참의 위치는 보간값.
HILL_PADS = [(157.09,0), (171,1.2), (185,1.25), (198,1.25), (210.5,1.25),
             (225.44,4.1), (237,.95), (246.74,2.0), (258,.95), (270.03,1.55)]
HILL_KNOTS = [(x+d, float(GS(x,hill_z(x)))) for x,w in HILL_PADS for d in ((-w,w) if w else (0,))]
def hill_y(x):
    return np.interp(x, *zip(*HILL_KNOTS))

# 서쪽 산책로가 교차하는 곳에서 한쪽 길의 옹벽이 다른 쪽 길을 막지 않도록 해요.
Y_FORK = np.interp(285.3, [273., 294.], [51.5, Y_MON])
TRAIL_JUNCTIONS = [(246.74,-28.41,43.05), (272.8,-27.9,50.86), (285.3,-23.7,Y_FORK)]
def at_trail_junction(q):
    return any((q[0]-x)**2+(q[1]-z)**2 < 2.65**2 for x,z,_ in TRAIL_JUNCTIONS)

# 자유공원남로 → 서쪽 숲길 합류점 → 중앙광장. OSM 계단 축의 거리(m).
CLUB_FOOT = np.array([382.13,96.19])
CLUB_AXIS = np.array([407.67,60.97])-CLUB_FOOT
CLUB_LEN = np.linalg.norm(CLUB_AXIS)
CLUB_AXIS /= CLUB_LEN
CLUB_SIDE = np.array([-CLUB_AXIS[1],CLUB_AXIS[0]])
# 남로, 서쪽 숲길, 구락부 윗층 문턱, 공원 쪽을 별도 높이 기준으로 둔다.
# 계단참과 단높이는 실측값이 아닌 보간값이다.
CLUB_BASE = 33.36
CLUB_PORCH = CLUB_BASE + 4.76
CLUB_ENTRY = 20.65
# 위쪽 세 층계는 지도대로 광장 남쪽 변(407.7, 61)에서 광장 높이에 닿아요 (2026-12-16: 예전에는 광장 안으로 9.6 m 파고들었어요)
CLUB_RUN = [0,1.6,6.2,7.6,12.,15.6,18.9,22.2,28.3,29.5,35.6,36.8,42.95,CLUB_LEN]
CLUB_LEVEL = np.repeat([33.05,34.78,36.5,CLUB_PORCH-.17,41.85,45.75,49.64],2)
def club_point(t,d=0):
    return CLUB_FOOT+t*CLUB_AXIS+d*CLUB_SIDE
def by_porch(t,d):
    return 16.8<t<24.3 and 1.4<d<12.3
TRAIL_JUNCTIONS.append((390.2,85.,36.5))
STONE_LAND = (326.4,28.6,40.0); TRAIL_JUNCTIONS.append(STONE_LAND)                                    # 숲속 돌계단(사진 036) 가운데 쉼터

# 중앙광장 무대와 관람석 사이도 하나의 광장이다. 분리된 포장 면 사이에 숲이 생기지 않도록 묶는다.
STAGE = np.array([396.7,25.3])
PADS.append((STAGE,9.,16.,49.74)); PADS += [(np.array([413., 8.]), 10., 30., 49.5), (np.array([273.5, -72.]), 9.8, 14.5, 54.6), (np.array([299., -91.]), 8.4, 14.5, 57.6)]   # 광장 북쪽 어귀 · 배드민턴장 두 곳은 평평해요
# 지도(OSM)의 광장 변 + 2025년 4월 항공사진(무대와 배 전망대 자리). 바다 쪽 변은 배 갑판 밑으로 1.6 m 들어가요.
PARK_SQUARE = np.array([[380.6,31.4],[376.3,27.7],[372.6,24.6],[373.,21.4],[380.4,8.4],[388,9.6],[399,9],[413,17],[424,23.8],[433,28.7],[421.6,51.4],[415.2,64.2],[407.7,61],[398.8,57.1],[394.8,50.4],[391.4,45.2],[387.2,39.2],[383.4,34.]])
def square_gap(x, z):
    """중앙광장 다각형까지의 거리(안쪽은 0)."""
    x = np.asarray(x, float); z = np.asarray(z, float); d = np.full(x.shape, 1e9)
    for a, b in zip(PARK_SQUARE, np.roll(PARK_SQUARE, -1, 0)):
        e = b - a; t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1]))
    return np.where(pip(x, z, PARK_SQUARE), 0.0, d)
NORTH_YARD = np.array([[397.5, 7.5], [398.5, 2], [402, -3.5], [407.5, -5.5], [416, .5], [425, 10.0], [429.6, 16.4], [427.6, 22.4], [424.5, 24.2], [413, 17.3], [399, 9.2]])
PALE_YARD = np.array([[399, 9], [397.9, 5.6], [401.2, 3.0], [403.4, 2.56], [427.1, 14.3], [432.4, 17.6], [433, 28.7], [424, 23.8], [413, 17]])   # 광장과 화분 줄 사이 흰 바닥(항공사진)
ROAD_YARD = np.array([[402.4, 2.06], [427.1, 14.3], [430.0, 8.4], [405.3, -3.84]])                       # 화분 너머 자유공원로와 주차 칸
CORR = PARKS_.corridors(JP, Y_SJR, Y_FORK, Y_MON)
def line_y(Q, ys, x, z, j):
    """길 가운데 줄 높이를 점과 점 사이까지 이어 읽어요(가장 가까운 점의 높이만 쓰면 바닥이 잔물결처럼 울퉁불퉁해요)."""
    T = np.gradient(Q, axis=0); S = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; u = T[j] / np.maximum(np.hypot(*T[j].T), 1e-9)[:, None]
    return np.interp(S[j] + (x - Q[j, 0]) * u[:, 0] + (z - Q[j, 1]) * u[:, 1], S, ys)
def corridor_pull(h, x, z):
    """벚꽃길·석정루 오르막처럼 계단 없이 완만한 길: 정해 둔 높이로 길 폭을 고르고 둘레 비탈로 이어요."""
    for Q, ys, w0, w1 in CORR:
        lo, hi = Q.min(0) - w1, Q.max(0) + w1; ix = np.flatnonzero((x > lo[0]) & (x < hi[0]) & (z > lo[1]) & (z < hi[1]))
        for a in range(0, len(ix), 4000):
            k = ix[a:a + 4000]; d2 = (x[k, None] - Q[None, :, 0]) ** 2 + (z[k, None] - Q[None, :, 1]) ** 2; j = d2.argmin(1); h[k] += (line_y(Q, ys, x[k], z[k], j) - h[k]) * (1 - sstep(w0, w1, np.sqrt(d2[np.arange(len(k)), j])))
    return h
def east_level(h, x, z):
    """광장 동쪽 벽돌 길: 남쪽 동상 마당의 비탈이 길까지 밀고 들어와 비스듬히 기울지 않게, 길 폭은 끝까지 평평해요."""
    Q, ys = CORR[0][:2]; ix = np.flatnonzero((x > 238) & (x < 398) & (z > -20) & (z < 82))                # 벚꽃길도 옆에서 드는 샛길 때문에 출렁이지 않게
    for a in range(0, len(ix), 4000):
        k = ix[a:a + 4000]; d2 = (x[k, None] - Q[None, :, 0]) ** 2 + (z[k, None] - Q[None, :, 1]) ** 2; j = d2.argmin(1); h[k] += (line_y(Q, ys, x[k], z[k], j) - h[k]) * (1 - sstep(3.6, 5.4, np.sqrt(d2[np.arange(len(k)), j]))) * sstep(238, 244, x[k]) * (1 - sstep(388, 396, x[k]))
    Q, ys = CORR[1][:2]; ix = np.flatnonzero((x > 429) & (x < 560) & (z > 10) & (z < 66))
    for a in range(0, len(ix), 4000):
        k = ix[a:a + 4000]; d2 = (x[k, None] - Q[None, :, 0]) ** 2 + (z[k, None] - Q[None, :, 1]) ** 2; j = d2.argmin(1); h[k] += (line_y(Q, ys, x[k], z[k], j) - h[k]) * (1 - sstep(3.9, 7.8, np.sqrt(d2[np.arange(len(k)), j]))) * sstep(429, 436, x[k])
    return h
def H(x, z):
    """땅 높이: 길 둘레는 부드럽게 편 판(GS), 길에서 멀어지면 원래 땅 높이로 이어져요. 경계계단 둘레만 계단 높이를 따라요.
    어디서나 끊김 없이 이어지는 한 판이라, 길·보도·땅이 서로 뚫고 나오지 않아요."""
    x = np.atleast_1d(np.asarray(x, float)); z = np.atleast_1d(np.asarray(z, float))
    g = G0(x, z); d, rh, hw, rid = nearest_road(x, z)
    w = np.clip((hw + 5.0 - d) / 4.5, 0, 1)
    base = np.where(rid == STAIR_ID, rh, GS(x, z))
    h = g * (1 - w) + base * w
    # 동상 앞 정형화단 길의 횡단면을 평평하게 잡고, 단차는 광장과 만나는 계단에 둔다.
    # 중간 높이 및 비탈의 폭은 추정값이다. 동상 뒤편과 양쪽 사면은 원 지형으로 잇는다.
    dx, dz = x-GARDEN_FOOT[0], z-GARDEN_FOOT[1]
    run = dx*GARDEN_AXIS[0] + dz*GARDEN_AXIS[1]
    side = dx*GARDEN_SIDE[0] + dz*GARDEN_SIDE[1]
    profile = np.interp(run, [0, GARDEN_RUN, 47], [49.74, 52.25, Y_MAC])
    weight = sstep(-9,0,run)*(1-sstep(65,89,run))*(1-sstep(9,30,np.abs(side)))
    h += weight*(profile-h)
    for c, r0, r1, y in PADS:                                                                        # 자유공원 평평한 자리
        t = 1.0 - sstep(r0, r1, np.hypot(x - c[0], z - c[1])); h = h * (1 - t) + y * t
    _sea = sstep(.35, .75, np.cos(np.arctan2(z - 35., x - 401.) - 2.45)); flat = 1 - sstep(1.6 - .9 * _sea, 9.5 - 4.6 * _sea, square_gap(x, z)); h = h * (1 - flat) + 49.74 * flat                   # 사진의 중앙광장은 끝까지 평평해요
    # 기념탑의 평탄한 기단을 서쪽 숲길까지 끌어올리면 절벽이 생겨요.
    # 실제 보행로의 교차점에서 정상 마당까지 오르막을 나눠 이어 줘요.
    ridge = (1-sstep(7,18,np.abs(z+29))) * sstep(267,272,x) * (1-sstep(294,300,x))
    trail = np.interp(x, [270,273,285.3,294], [hill_y(270),51.5,Y_FORK,Y_MON])
    h += ridge * (trail-h)
    _n = sstep(46., 72., -z)                                                                          # 인천역 북쪽 큰길(북성동): 비탈이 찻길을 가로질러 기울지 않게 길은 옆으로 평평하게, 오르막은 길 동쪽 집터에서 시작해요
    if np.any(_n > 0): h = h + _n * (1 - sstep(10.5, 31., np.abs(x + 44.9))) * (np.interp(-z, [60, 75, 90, 100, 110, 120, 130, 140, 165], [.10, .32, .56, .76, .94, 1.12, 1.28, 1.44, 1.7]) - h)
    h = GROUND_.road_pull(h, x, z)                                                                    # 자유공원로: 광장에서 북쪽으로 완만하게 내려가는 길
    h = corridor_pull(h, x, z)
    _k = np.flatnonzero((x > 388) & (x < 440) & (z > -16) & (z < 36))
    if len(_k):
        d_ = np.full(len(_k), 1e9); px, pz = x[_k], z[_k]
        for a, b in zip(NORTH_YARD, np.roll(NORTH_YARD, -1, 0)):
            e = b - a; t = np.clip(((px - a[0]) * e[0] + (pz - a[1]) * e[1]) / (e @ e), 0, 1); d_ = np.minimum(d_, np.hypot(px - a[0] - t * e[0], pz - a[1] - t * e[1]))
        d_ = np.where(pip(px, pz, NORTH_YARD), 0., d_); d_ = np.where(pip(px, pz, PARK_SQUARE), 99., d_); h[_k] += (49.735 - h[_k]) * (1 - sstep(.4, 6.5, d_))
    _k = np.flatnonzero((x > 418) & (x < 470) & (z > 28) & (z < 66))
    if len(_k):                                                                                         # 동상 앞 북쪽 꽃밭 마당: 비탈에 기울어 걸리지 않게 평평한 단으로
        px, pz = x[_k], z[_k]; d_ = np.full(len(_k), 1e9)
        for a, b in zip(LOOP_YARD, np.roll(LOOP_YARD, -1, 0)):
            e = b - a; t = np.clip(((px - a[0]) * e[0] + (pz - a[1]) * e[1]) / (e @ e), 0, 1); d_ = np.minimum(d_, np.hypot(px - a[0] - t * e[0], pz - a[1] - t * e[1]))
        d_ = np.where(pip(px, pz, LOOP_YARD), 0., d_); sd_ = np.abs((px - GARDEN_FOOT[0]) * GARDEN_SIDE[0] + (pz - GARDEN_FOOT[1]) * GARDEN_SIDE[1]); h[_k] += (np.interp(pz, [40, 50, 62], [52.45, 52.6, 53.2]) - h[_k]) * (1 - sstep(.6, 9, d_)) * sstep(3, 8, sd_)
    h += (Y_YEO-h)*(1-sstep(5.2,9.5,np.hypot(x-YEO[0],z-YEO[1])))
    apron = np.interp(x,[207,208.8,222,229,239],[2.9,5.6,6.8,6.8,2.0])
    corridor = (1-sstep(apron,apron+4,np.abs(z-hill_z(x)))) * sstep(154,157,x) * (1-sstep(271.58,275,x))
    h += corridor * (hill_y(x)-h)
    dx,dz=x-CLUB_FOOT[0],z-CLUB_FOOT[1]
    along = dx*CLUB_AXIS[0]+dz*CLUB_AXIS[1]
    across = dx*CLUB_SIDE[0]+dz*CLUB_SIDE[1]
    # 전망용 융기를 남쪽 사면에 그대로 적용하면 계단 위가 과하게 솟는다.
    h -= 1.9*sstep(22,42,along)*(1-sstep(44,62,along))*(1-sstep(5,21,np.abs(across)))
    # 자유공원남로에 면한 기단과 배면 2층 현관 앞의 수평 석재 바닥.
    street = along-.15*across
    h += (CLUB_BASE-h)*(1-sstep(1,5,np.abs(street-2.8)))*sstep(3,7,across)*(1-sstep(25,31,across))
    patio = (1-sstep(1.87,4.65,np.abs(along-CLUB_ENTRY)))*sstep(1.6,3,across)*(1-sstep(10,14,across))
    h += (CLUB_PORCH-.23-h)*patio
    width = 1-sstep(2.25,6.2,np.abs(across))
    h += width*sstep(-3,0,along)*(1-sstep(CLUB_LEN,CLUB_LEN+4,along))*(np.interp(along,CLUB_RUN,CLUB_LEVEL)-h)
    h += (49.74-h)*(1-sstep(.2,1.5+1.9*(1-_sea)*sstep(3.5,6,np.abs(across)),square_gap(x,z)))                                                  # 광장 가장자리까지 수평
    _k = np.flatnonzero((x > 366) & (x < 412) & (z > 22) & (z < 72))
    if len(_k): s_ = np.where(pip(x[_k], z[_k], PARK_SQUARE), -9., PLAZA_.hull_gap(x[_k], z[_k])); h[_k] += (48.45 - .22 * np.maximum(s_, 0) - h[_k]) * sstep(-1.5, -.15, s_) * (1 - sstep(1.8, 9, s_)) * sstep(3.2, 6.5, np.abs(across[_k]))   # 배 전망대 선체 발치: 검은 선체와 붉은 밑동이 드러나는 높이
    for cx,cz,y in TRAIL_JUNCTIONS:
        h += (y-h)*(1-sstep(1.25,3.6,np.hypot(x-cx,z-cz)))
    h = east_level(LAYOUT_.yard_pull(h, x, z), x, z)
    _k = np.flatnonzero((x > 368) & (x < 392) & (z > 8) & (z < 30))
    if len(_k):                                                                                         # 무대 뒤: 화장실 앞에서 완만히 내려와 광장 높이로 평평해요(모퉁이 포장이 비탈로 들리지 않게)
        px, pz = x[_k], z[_k]; w_ = 1 - sstep(.5, 1.8, square_gap(px, pz)); top_ = 49.74 + .84 * (1 - np.clip((pz - 11.3) / 7.2, 0, 1)); h[_k] = np.where(pz > 11.3, np.minimum(h[_k], h[_k] * (1 - w_) + top_ * w_), h[_k])
    h += (S_BOT-.14-h)*(1-sstep(5.2,12.,np.hypot(x-STAIR_OUT[0],z-STAIR_OUT[1])))                      # 경계계단 어귀는 평평한 돌마당
    h += (49.6-h)*(1-sstep(4.,8.,np.hypot(x-GARDEN_FOOT[0]+2*GARDEN_AXIS[0],z-GARDEN_FOOT[1]+2*GARDEN_AXIS[1])))*(1-sstep(-.1,.4,run))   # 동상 계단 첫 단 앞은 수평
    return PORT_.level(h, x, z)                                                                        # 개항장 거리·아트플랫폼은 바닷가를 메운 평지
LOOP_YARD = np.array([[446.6, 61.2], [451.4, 63.4], [450.8, 60.2], [458.1, 44.0], [448.9, 40.0], [445.0, 39.1], [440.5, 39.2], [436.9, 41.0], [434.2, 43.8], [429.8, 53.3]])
def H1(x, z): return float(H(x, z)[0])
# ── 나무·꽃나무: 자리와 종류만 적어 두면 게임(walk-foliage.js)이 잎 무늬가 있는 진짜 나무를 세워요 ──────────
# 줄기가 설 자리에는 가는 기둥만 구워 넣어, 걷는 길 계산이 나무를 피해 가요. 예전 모양 함수는 버리는 판에 한 번 돌려
# 난수 순서를 그대로 지켜요(그래야 나무 자리가 바뀌지 않아요).
FOL_TREE = ("zelkova", "pine", "cherry", "blossom", "maple", "redmaple", "ginkgo", "plane")
FOL_BUSH = ("azalea", "shrub", "hedge", "grass", "bed", "planter")
FOLIAGE = {"trees": [], "bushes": []}; POSTS = []                                                      # 나무마다 구워 둔 줄기 기둥의 점 범위
_pick = np.random.default_rng(20230430)
# 광장과 석정루에서 항구·월미도 쪽이 트여 보이게, 앞 비탈 나무는 눈높이 아래까지만 자라요 (2023-04-30 전망 사진).
OUTLOOKS = [(392.0, 44.0, -.60, .80, 130.0, .74, 46.4), (231.5, 48.0, -.45, .89, 110.0, .62, None)]
def view_top(x, z, far=1.0):
    top = 999.0
    for ax, az, ux, uz, reach, ca, yt in OUTLOOKS:
        dx, dz = x - ax, z - az; d = math.hypot(dx, dz)
        if 3 < d < reach * far and (dx * ux + dz * uz) / d > ca: top = min(top, Y_SJR - .9 if yt is None else yt)
    return top
def plant(kind, x, z, y, h):
    if not isinstance(kind, str): kind = kind[0][int(_pick.choice(len(kind[0]), p=kind[1]))]
    q_ = np.array([x, z], float) - GARDEN_FOOT; t_, d_ = float(q_ @ GARDEN_AXIS), float(q_ @ GARDEN_SIDE)
    if -13 < t_ < 6.4 and abs(d_ + 14.8) < 7.2 or -3 < t_ < GARDEN_RUN + 1 and abs(d_) < 14 or 0 < t_ < 82 and abs(d_) < 6.2: return   # 시계탑 앞 · 꽃밭 · 동상으로 트인 축(사진 024)
    room = view_top(x, z) - y
    if room < 3.4: bush("azalea" if _pick.random() < .6 else "shrub", x, z, y, 1.25, .75, AZALEA[int(x * 7 + z * 3) % 5]); return
    h = min(h, room)
    FOLIAGE["trees"].append([round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(h), 2), FOL_TREE.index(kind)])
    _n0 = len(m.p); m.cyl((x, z), 0.055, 0.05, y - 1.2, y + .78, hexcol("#38291f"), seg=5, cap=False); POSTS.append((m, _n0, len(m.p)))
def bush(kind, x, z, y, r, ratio=0.85, hue=None, yaw=None):
    q_ = np.array([x, z], float) - GARDEN_FOOT
    if kind in ("azalea", "shrub") and .2 < float(q_ @ GARDEN_AXIS) < GARDEN_RUN + .4 and 2.4 < abs(float(q_ @ GARDEN_SIDE)) < 11.2: return
    row = [round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(r), 2), round(float(ratio), 2), FOL_BUSH.index(kind), hue or 0]
    FOLIAGE["bushes"].append(row if yaw is None else row + [round(float(yaw), 2)])
def old_tree(fn, *a, **kw): fn(Mesh(), *a, **kw)
WOODS = (("zelkova", "plane", "maple", "ginkgo", "cherry", "redmaple"), (.46, .2, .14, .06, .1, .04))      # 2023년 4월 말 사진의 나무 구성
WALKSIDE = (("cherry", "maple", "zelkova", "redmaple", "plane"), (.42, .22, .2, .07, .09))
AZALEA = ("#d8447f", "#e2557a", "#f4eef0", "#cf3350", "#ee8fae")
for _r in ROADS:                                                                                  # 길 가운데 높이도 같은 판에서
    if _r["kind"] != "stairs": _r["h"] = H(_r["P"][:, 0], _r["P"][:, 1])
# 걸어 다니며 가까이 보는 길 (자세한 창틀·처마돌은 이 길에서 보이는 건물에만 — 세모 아끼기)
WALK_NAMES = ("차이나타운로44번길", "차이나타운로", "차이나타운로55번길", "신포로23번길", "신포로27번길", "경계계단")
WALK_PTS = np.concatenate([r["P"] for r in ROADS if r["name"] in WALK_NAMES] + [np.array([[-64.0, -40.0], [-64.0, -9.0], [-55.0, -12.0], [-43.0, -12.0]])])
def near_walk(x, z, r=14.0): return bool(((WALK_PTS[:, 0] - x) ** 2 + (WALK_PTS[:, 1] - z) ** 2).min() < r * r)

# ── 공원(자유공원) · 차지한 땅(길·건물) 칸 ───────────────────────────────────
PARKS = [np.array(a["pts"]) for a in D["areas"]]
def in_park(x, z): return any(pip(np.array([x]), np.array([z]), p)[0] for p in PARKS)
GX = np.arange(OX0, OX1, 1.0) + 0.5; GZ = np.arange(OZ0, OZ1, 1.0) + 0.5
OCC = np.zeros((len(GZ), len(GX)), bool)
def cells(x0, x1, z0, z1):
    i0, i1 = max(0, int(x0 - OX0)), min(len(GX), int(x1 - OX0) + 1); j0, j1 = max(0, int(z0 - OZ0)), min(len(GZ), int(z1 - OZ0) + 1)
    return i0, i1, j0, j1
def mark_poly(poly, grid=OCC):
    poly = np.asarray(poly, float); i0, i1, j0, j1 = cells(poly[:, 0].min(), poly[:, 0].max(), poly[:, 1].min(), poly[:, 1].max())
    if i1 <= i0 or j1 <= j0: return
    XX, ZZ = np.meshgrid(GX[i0:i1], GZ[j0:j1]); grid[j0:j1, i0:i1] |= pip(XX, ZZ, poly)
def poly_free(poly, grid=OCC):
    poly = np.asarray(poly, float); i0, i1, j0, j1 = cells(poly[:, 0].min(), poly[:, 0].max(), poly[:, 1].min(), poly[:, 1].max())
    if i1 <= i0 or j1 <= j0: return False
    XX, ZZ = np.meshgrid(GX[i0:i1], GZ[j0:j1]); return not (grid[j0:j1, i0:i1] & pip(XX, ZZ, poly)).any()
for r in ROADS:
    for (x, z) in r["P"]:
        rr = r["hw"] + (3.2 if r["kind"] == "steps" else 0.8); i0, i1, j0, j1 = cells(x - rr, x + rr, z - rr, z + rr)
        if i1 <= i0 or j1 <= j0: continue
        XX, ZZ = np.meshgrid(GX[i0:i1], GZ[j0:j1]); OCC[j0:j1, i0:i1] |= (XX - x) ** 2 + (ZZ - z) ** 2 < rr * rr
for P in RAILS:
    Q = resample(P.tolist())
    if Q is None: continue
    for x, z in Q:
        i0, i1, j0, j1 = cells(x - 3, x + 3, z - 3, z + 3); OCC[j0:j1, i0:i1] = True
PARKOCC = np.zeros_like(OCC)
for p in PARKS: mark_poly(p, PARKOCC)
PLAZOCC = np.zeros_like(OCC)
for p in PLAZAS: mark_poly(p, OCC); mark_poly(p, PLAZOCC)
mark_poly(PARK_SQUARE)
mark_poly(PARK_SQUARE,PLAZOCC)
SCHOOL = np.array(next(w["p"] for w in JP["ways"] if "화교중산" in w["t"].get("name","")))
# 공원과 골목의 경계에 회색 절토면이 남지 않도록 도로 안쪽 사면을 녹지로 잇는다.
BANKS = [np.array(p,float) for p in (
    [(161,-32),(160,-48),(199,-58),(212,-42),(219,-32)],
    [(226,-24),(236,-19),(233,43),(215,49),(195,8)],
    [(176,32),(191,13),(225,43),(218,73),(199,90),(186,85)],
    [(259,65),(273,39),(323,32),(314,61),(304,76)],
    [(169,-95),(186,-103),(205,-60),(187,-57)],
)]
for bank in BANKS: mark_poly(bank,PARKOCC)


# 자유공원 산책길(OSM footway·path): 땅을 그리기 전에 읽어 둬요(길 밑 땅을 살짝 내리려고)
_PPALL = np.concatenate(PPATHS) if PPATHS else np.zeros((1, 2)) + 1e6
def near_path(x, z):
    x = np.asarray(x, float).ravel(); z = np.asarray(z, float).ravel(); d = np.empty(len(x))
    for a in range(0, len(x), 2000):
        d[a:a + 2000] = np.sqrt(((x[a:a + 2000, None] - _PPALL[None, :, 0]) ** 2 + (z[a:a + 2000, None] - _PPALL[None, :, 1]) ** 2).min(1))
    return d
# ── 땅 그리기: 자세한 곳 2.5 m 칸, 둘레 10 m 칸 ─────────────────────────────
FOREST, FOREST2 = hexcol("#5f7a40"), hexcol("#706a45")                                          # 숲 바닥: 그늘진 풀 + 낙엽 (자유공원은 잔디밭보다 숲이에요)
def terrain(x0, x1, z0, z1, step, skip=None):
    xs = np.arange(x0, x1 + 1e-6, step); zs = np.arange(z0, z1 + 1e-6, step)
    XX, ZZ = np.meshgrid(xs, zs); YY = H(XX.ravel(), ZZ.ravel()).reshape(XX.shape)
    # 길 밑 땅은 살짝(최대 15 cm) 내려요: 땅 칸과 길 판이 굴곡을 따라가는 방법이 달라 생기는 몇 cm 차이로
    # 풀밭이 길 위로 삐죽 나오지 않게 (길 가장자리 1 m 바깥에서 0 으로 돌아와요, 경계계단은 빼고)
    _dv, _, _hv, _rv = nearest_road(XX.ravel(), ZZ.ravel())
    _pb = np.zeros(XX.size)
    for c, r0, r1, _y in PADS:                                                                       # 평평한 자리 가장자리(굽은 곳)는 더 내려요
        t_ = sstep(r0, r1, np.hypot(XX.ravel() - c[0], ZZ.ravel() - c[1])); _pb = np.maximum(_pb, 4 * t_ * (1 - t_))
    dip = 0.15 * (1 + 1.5 * _pb) * np.clip((_hv + 1.0 - _dv) / 1.0, 0, 1) * (_rv != STAIR_ID)
    dip = np.maximum(dip, 0.15 * (1 + 1.5 * _pb) * np.clip((1.25 + 1.0 - near_path(XX, ZZ)) / 1.0, 0, 1))
    dip = np.maximum(dip, 0.35 * NEAR_MON(XX.ravel(), ZZ.ravel()))
    _ix = np.clip((XX.ravel() - OX0).astype(int), 0, len(GX) - 1); _jz = np.clip((ZZ.ravel() - OZ0).astype(int), 0, len(GZ) - 1)
    _pl = PLAZOCC[_jz, _ix] | PLAZOCC[np.clip(_jz + 1, 0, len(GZ) - 1), _ix] | PLAZOCC[np.clip(_jz - 1, 0, len(GZ) - 1), _ix] | PLAZOCC[_jz, np.clip(_ix + 1, 0, len(GX) - 1)] | PLAZOCC[_jz, np.clip(_ix - 1, 0, len(GX) - 1)]
    dip = np.maximum(dip, 0.3 * _pl)                                                                       # 광장 밑 땅도 내려요                                      # 기념탑 경사로 끝 둘레                  # 공원 산책길 밑도
    YY = YY - dip.reshape(XX.shape)
    park = PARKOCC[np.clip(((ZZ - OZ0)).astype(int), 0, len(GZ) - 1), np.clip(((XX - OX0)).astype(int), 0, len(GX) - 1)]
    if step == GROUND_CELL:
        # 작은 둔덕과 골. 길의 삼각형을 공유하는 가장자리와 광장, 기념탑 기단은 고정한다.
        x,z=XX.ravel(),ZZ.ravel()
        fade=sstep(4.8,9.,np.minimum(near_path(x,z),_dv-_hv))
        # 3m 연장부에서 사면의 잔물결이 판석을 약 35cm까지 뚫고 올라왔다.
        entry_dist = np.hypot(x-RAMP_ENTRY[0], z-RAMP_ENTRY[1])
        fade *= sstep(4.5,7.,entry_dist)
        YY -= (.1*(1-sstep(3.6,5.,entry_dist))).reshape(XX.shape)
        interior=pip(x,z,PARK_POLY) & ~_pl & ~NEAR_MON(x,z)
        ripple=.27*np.sin(.41*x+.19*z)+.17*np.cos(.35*z-.22*x)+.08*np.sin(.86*z+.33*x)
        YY += (interior*fade*ripple).reshape(XX.shape)
    # 길이 완전히 덮는 칸은 땅을 그리지 않아요: 땅이 길 위로 삐죽 나와 바닥이 깨져 보이지 않게 (경계계단은 빼고)
    CXs, CZs = np.meshgrid((xs[:-1] + xs[1:]) / 2, (zs[:-1] + zs[1:]) / 2)
    _d, _, _hw, _rid = nearest_road(CXs.ravel(), CZs.ravel())
    UNDER = ((_d < _hw - step * 0.75) & (_rid != STAIR_ID)).reshape(CXs.shape)
    for _r, _o in enumerate(ROADS):                                                                  # 길이 끝난 너머까지 아스팔트로 칠하지 않아요
        for _p, _t in ((_o["P"][0], _o["P"][0] - _o["P"][1]), (_o["P"][-1], _o["P"][-1] - _o["P"][-2])):
            UNDER &= ~((_rid.reshape(CXs.shape) == _r) & (((CXs - _p[0]) * _t[0] + (CZs - _p[1]) * _t[1]) / (np.hypot(*_t) + 1e-9) > -step * .55) & (np.hypot(CXs - _p[0], CZs - _p[1]) < 12))
    _U = np.pad(UNDER, 1, constant_values=False); DEEP = _U[:-1, :-1] & _U[:-1, 1:] & _U[1:, :-1] & _U[1:, 1:]      # 네 칸이 모두 길 밑인 점
    YY = YY - .07 * DEEP
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if skip and skip(cx, cz): continue
            if abs(cx - MON[0]) < 32 and abs(cz - MON[1]) < 32:
                cell = [np.array([xs[a], YY[b,a], zs[b]]) for a,b in
                        ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                if JPK.cut_ramp_ground(_mon_edges, cell, MON):
                    continue
            P_ = lambda a, b: np.array([xs[a], YY[b, a], zs[b]])
            Q = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]; n = len(m.p)              # 꼭짓점마다 얼룩 색 (칸마다 끊기는 바둑판 없이)
            m.p += Q; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
            m.c += [C["asph"]] * 4 if UNDER[j, i] else [mix(FOREST, FOREST2, soft_t(q[0] * 1.7, q[2] * 1.7)) if park[b_, a_] else mix(C["back"], C["back2"], soft_t(q[0], q[2]))
                    for q, (a_, b_) in zip(Q, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))]
    return XX, ZZ, YY
# 비탈에서 계단을 가로지르는 지형만 낮추기 위해 원래 삼각형의 높이 격자를 보관해요.
GROUND_CELL = 2.5
GROUND_Z0 = OZ0                                                                                    # 북쪽은 장면 끝까지 촘촘히: 자유공원로가 z -153 까지 내려가요
ground_start = len(m.p)
GX1 = OX1                                                                                          # 땅만은 동쪽 끝까지 촘촘히(비탈길을 풀밭이 덮지 않게)
PORT_.MESH = True; _, _, ground_heights = terrain(IX0, GX1, GROUND_Z0, IZ1, GROUND_CELL); PORT_.MESH = False
ground_end = len(m.p)

def clear_tread(a, b, y):
    """디딤판 앞뒤 가장자리를 따라 지형 삼각형을 검사하고, 튀어나오는 만큼만 깎아요."""
    for x, z in np.linspace(a, b, max(3, math.ceil(np.linalg.norm(b - a) / 0.4) + 1)):
        u, v = (x - IX0) / GROUND_CELL, (z - GROUND_Z0) / GROUND_CELL
        i, j = math.floor(u), math.floor(v)
        if not (0 <= i < ground_heights.shape[1] - 1 and 0 <= j < ground_heights.shape[0] - 1): continue
        u -= i; v -= j
        # terrain()의 왼쪽 위 → 오른쪽 아래 대각선과 같은 두 삼각형. 공유 꼭짓점을 함께 내려 틈을 막아요.
        patch = ground_heights[j:j + 2, i:i + 2]
        weights = np.array([[1 - max(u, v), max(u - v, 0)], [max(v - u, 0), min(u, v)]])
        excess = (patch * weights).sum() - (y - 0.08)
        if excess > 0:
            patch -= weights * (excess / (weights * weights).sum())

terrain(OX0, OX1, OZ0, OZ1, 10.0, skip=lambda x, z: IX0 < x < GX1 and GROUND_Z0 < z < IZ1)
for a, b in (((OX0, OZ0), (OX1, OZ0)), ((OX1, OZ0), (OX1, OZ1)), ((OX1, OZ1), (OX0, OZ1)), ((OX0, OZ1), (OX0, OZ0))):   # 바깥 끝 벽
    for k in range(32):
        p = np.array(a) + (np.array(b) - np.array(a)) * k / 32; q = np.array(a) + (np.array(b) - np.array(a)) * (k + 1) / 32
        m.quad((p[0], H1(*p), p[1]), (q[0], H1(*q), q[1]), (q[0], -0.6, q[1]), (p[0], -0.6, p[1]), hexcol("#8a8378"))

# ── 길 그리기 ───────────────────────────────────────────────────────
def road_style(r):
    n = r["name"]
    if r.get("park"): return "park"
    if r["kind"] in ("primary", "secondary") or n in ("월미로", "인중로"): return "asph"
    if n.startswith("자유공원서로") or n.startswith("차이나타운로55"): return "brick"                  # 붉은 벽돌 길(벽화 담장 앞)
    if n == "신포로15번길" and 128 < r["P"][:, 0].mean() < 245: return "conc"                           # 아트플랫폼 골목은 벽에서 벽까지 밝은 판석
    if n == "차이나타운로51번길": return "asph"                                                           # 삼국지 벽화거리는 아스팔트 길이에요(거리뷰)
    if n.startswith("차이나타운로"): return "sett"                                                       # 회색 돌블록 + 노란 가장자리 선
    if n.startswith("신포로") or n.startswith("제물량로232"): return "cobble"
    return "conc"
def normals(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; return T, np.c_[-T[:, 1], T[:, 0]]
LAYER = {"conc": 0.06, "cobble": 0.08, "sett": 0.10, "brick": 0.10, "asph": 0.12, "park": 0.14}   # 겹치는 갈림길에서 큰길이 위로 (모두 같은 판을 따라 띄워서 뚫고 나오지 않아요)
def edge_line(P, T, N, off):
    """길 가장자리 선. 굽은 곳 안쪽에서 선이 뒤로 접히면(나비 모양 조각) 앞 점에 붙여 접히지 않게 해요."""
    E = P + N * off
    for i in range(1, len(E)):
        if np.dot(E[i] - E[i - 1], T[i]) < 0.05: E[i] = E[i - 1]
    return E
def strip(E0, E1, lift, c1, c2):
    y0 = H(E0[:, 0], E0[:, 1]) + lift; y1 = H(E1[:, 0], E1[:, 1]) + lift
    for i in range(len(E0) - 1):
        soft_quad(m, (E0[i][0], y0[i], E0[i][1]), (E0[i + 1][0], y0[i + 1], E0[i + 1][1]), (E1[i + 1][0], y1[i + 1], E1[i + 1][1]), (E1[i][0], y1[i], E1[i][1]), c1, c2, 0.5)
strip_raw = strip
STEP_C, STEP_C2, RISER_C, CHEEK_C = STEP_TONE = hexcol("#cbc9c3"), hexcol("#bcb9b2"), hexcol("#b5b3ad"), hexcol("#aaa7a0")
# 제물량로와 차이나타운로44번길이 만나는 중심점. 교차로와 횡단보도는 같은 축을 써요.
JUNCTION = np.array([-52.38,-11.08])
ROAD_AXIS = np.array([.192,1.0])
ROAD_AXIS /= np.linalg.norm(ROAD_AXIS)
ROAD_EAST = np.array([ROAD_AXIS[1],-ROAD_AXIS[0]])

def skirt(e, up, down, col=None):
    """포장 가장자리 아래로 내리는 옆면."""
    ya = H(*np.asarray(e).T) + up
    for i in range(len(e) - 1): m.quad((e[i][0], ya[i] - down, e[i][1]), (e[i + 1][0], ya[i + 1] - down, e[i + 1][1]), (e[i + 1][0], ya[i + 1], e[i + 1][1]), (e[i][0], ya[i], e[i][1]), col if col is not None else hexcol("#a39c8f"))
def _dense(P):
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t_ = np.linspace(0, s_[-1], max(2, int(s_[-1] / .3))); return np.c_[np.interp(t_, s_, P[:, 0]), np.interp(t_, s_, P[:, 1])]
SETT = []                                                                                           # (가운데 줄, 차도 반너비, 길 반너비): 돌블록 길끼리 만나는 자리를 다듬을 때 써요
for _r in ROADS:
    if _r["kind"] not in ("stairs", "steps") and not _r.get("park") and road_style(_r) == "sett" and _r["hw"] > 3.0:
        _main = _r["name"] == "차이나타운로44번길" and np.ptp(_r["P"][:, 0]) > 120; SETT.append((_dense(_r["P"]), min(1.75, _r["hw"] * .42) if _main else min(2.7, _r["hw"] * .62), _r["hw"]))
FORKS = [(np.array([134.0, -.6]), 8.6, "sett"), (np.array([64.0, 63.7]), 7.0, "red"), (np.array([142.6, -28.2]), 5.6, "sett"), (np.array([292.9, 232.7]), 7.6, "sett"), (np.array([235.7, -137.9]), 5.0, "brick"), (np.array([256.6, 209.3]), 6.0, "cobble"), (np.array([190., -109.]), 5.0, "brick"), (np.array([115., -115.]), 7.0, "sett"), (np.array([126., 243.]), 7.0, "cobble"), (np.array([271., 168.]), 5.0, "conc"), (np.array([-2., 74.]), 5.0, "sett"), (np.array([38., 100.]), 6.5, "red"), (np.array([23., 123.]), 6.0, "sett"), (np.array([127., -139.]), 5.0, "brick")]                 # 갈림길 (가운데, 반지름, 바닥): 길 조각을 둥글게 잘라 내고 한 장으로 채워요
def off_fork(M_, pad=2.2): return np.all([np.hypot(*(np.atleast_2d(M_) - c_).T) > R_ - pad for c_, R_, _ in FORKS], 0)   # 나머지는 cut_out 이 둥글게 잘라요
def cut_out(M_, polys, t0, t1=None, side=.3):
    """볼록한 다각형 안쪽에 든 조각을 정확히 잘라 내요. 잘린 자리에는 얇은 옆면을 세워 밑이 비치지 않게 해요."""
    t1 = len(M_.i) // 3 if t1 is None else t1; I = np.asarray(M_.i[t0 * 3:t1 * 3]).reshape(-1, 3)
    if not len(I): return
    lo = int(I.min()); P = np.asarray(M_.p[lo:int(I.max()) + 1], float); T = P[I - lo][:, :, [0, 2]]; mn, mx = T.min(1), T.max(1); live = {}; gone = set(); extra = []
    for poly in polys:
        G_ = np.asarray(poly, float); A_ = np.sum(G_[:, 0] * np.roll(G_[:, 1], -1) - np.roll(G_[:, 0], -1) * G_[:, 1]); G_ = G_ if A_ > 0 else G_[::-1]; E_ = np.roll(G_, -1, 0) - G_; O_ = np.c_[E_[:, 1], -E_[:, 0]] / np.hypot(*E_.T)[:, None]   # 바깥 방향
        for t in np.flatnonzero((mx > G_.min(0)).all(1) & (mn < G_.max(0)).all(1)):
            src = live.get(t) or [[(np.asarray(M_.p[v], float), np.asarray(M_.c[v], float)) for v in I[t]]]; out = []
            for tri in src:
                D_ = np.array([[(p[[0, 2]] - g) @ o for p, _ in tri] for g, o in zip(G_, O_)])
                if (D_ > -1e-6).all(1).any(): out.append(tri); continue
                rest, keep = tri, []
                for g, o in zip(G_, O_):
                    a_, b_ = [], []; ds = [(p[[0, 2]] - g) @ o for p, _ in rest]
                    for k in range(len(rest)):
                        (p, c_), d = rest[k], ds[k]; (q, e_), f = rest[(k + 1) % len(rest)], ds[(k + 1) % len(rest)]
                        if d >= -1e-7: a_.append((p, c_))
                        if d <= 1e-7: b_.append((p, c_))
                        if (d > 1e-7 and f < -1e-7) or (d < -1e-7 and f > 1e-7): s = d / (d - f); x = (p + (q - p) * s, c_ + (e_ - c_) * s); a_.append(x); b_.append(x)
                    if len(a_) >= 3: keep.append(a_)
                    rest = b_
                    if len(rest) < 3: break
                if len(rest) < 3: out.append(tri); continue
                out += keep
                for k in range(len(rest)):
                    p, q = rest[k][0], rest[(k + 1) % len(rest)][0]; L_ = np.hypot(*(q - p)[[0, 2]])
                    if side and L_ > .02 and any(abs((p[[0, 2]] - g) @ o) < 1e-4 and abs((q[[0, 2]] - g) @ o) < 1e-4 for g, o in zip(G_, O_)): extra.append((p, q, rest[k][1] * .86))
            live[t] = out
    new = []
    for t, parts in live.items():
        if len(parts) == 1 and len(parts[0]) == 3 and all(parts[0][k][0] is not None and np.allclose(parts[0][k][0], M_.p[I[t][k]]) for k in range(3)): continue
        gone.add(int(t))
        for poly_ in parts:
            n = len(M_.p); M_.p += [p for p, _ in poly_]; M_.c += [c_ for _, c_ in poly_]
            for k in range(1, len(poly_) - 1): new += [n, n + k, n + k + 1]
    for p, q, c_ in extra: n = len(M_.p); M_.p += [p - [0, side, 0], q - [0, side, 0], q, p]; M_.c += [c_] * 4; new += [n, n + 1, n + 2, n, n + 2, n + 3]
    keep = [int(v) for t in range(len(I)) if t not in gone for v in I[t]]; M_.i[t0 * 3:t1 * 3] = keep + new; print("cut", len(gone), "tris ->", len(new) // 3)
def pave_fork(c_, R_, kind):
    lift_ = LAYER["sett"] + .022; n_ = 40; c1, c2 = (hexcol("#a5524c"), hexcol("#9c4d46")) if kind == "red" else (C[kind], C[kind + "2"]); rs = np.linspace(0, R_, 9)
    P_ = lambda r_, k_: (lambda q_: (q_[0], H1(*q_) + lift_, q_[1]))(c_ + r_ * np.array([math.cos(k_ * 2 * math.pi / n_), math.sin(k_ * 2 * math.pi / n_)]))
    for k_ in range(n_):
        for a_, b_ in zip(rs, rs[1:]): soft_quad(m, P_(a_, k_), P_(a_, k_ + 1), P_(b_, k_ + 1), P_(b_, k_), c1, c2, .5)
def sett_street(P, T, N, hw, lift, main):
    P0_ = P
    """차이나타운로: 가운데 회색 돌블록 차도, 노란 가장자리 선, 시멘트 물받이, 밝은 돌판 보도(드문드문 베이지색 판)."""
    # OSM의 길은 차도 중앙까지 겹쳐요. 블록은 인도에서 시작하여 교차로 노면을 침범하지 않게 해요.
    if np.linalg.norm(P[0]-JUNCTION)<1.0:
        i0 = np.flatnonzero((P-JUNCTION)@ROAD_EAST > 9.1)[0]
        P = np.vstack((JUNCTION+ROAD_EAST*7.49-ROAD_AXIS*.61,P[i0:])); T,N = normals(P); N[0] = ROAD_AXIS
    if not main:                                                                                     # 골목은 큰길 보도 바깥에서 시작해요(큰길 위로 튀어나오지 않게)
        big = next(r for r in ROADS if r["name"] == "차이나타운로44번길" and np.ptp(r["P"][:, 0]) > 120); d = np.array([np.hypot(*(big["P"] - p).T).min() for p in P]); keep = np.flatnonzero(d > big["hw"] + .1)
        if not len(keep): return
        if keep[0] > 0 or keep[-1] < len(P) - 1:
            i0, i1 = keep[0], keep[-1]; Q = [P[i0 - 1] + (P[i0] - P[i0 - 1]) * np.clip((big["hw"] - d[i0 - 1]) / max(d[i0] - d[i0 - 1], .01), 0, .98)] if i0 > 0 else []
            R_ = [P[i1 + 1] + (P[i1] - P[i1 + 1]) * np.clip((big["hw"] - d[i1 + 1]) / max(d[i1] - d[i1 + 1], .01), 0, .98)] if i1 < len(P) - 1 else []
            P = np.array(Q + list(P[i0:i1 + 1]) + R_)
            if len(P) < 3: return
            T, N = normals(P)
            for e_, cut in ((0, i0 > 0), (-1, i1 < len(d) - 1)):                                     # 골목 차도를 큰길 차도까지 이어요 (보도 턱을 낮춘 자리)
                if not cut: continue
                c_ = big["P"][np.argmin(np.hypot(*(big["P"] - P[e_]).T))]; o_ = (c_ - P[e_]); o_ /= np.hypot(*o_) + 1e-9; n_ = np.array([-o_[1], o_[0]]); lw_ = min(2.7, hw * .62); far = np.hypot(*(c_ - P[e_])) - min(1.75, big["hw"] * .42) + .35
                g_ = [(P[e_] - o_ * .4 + o_ * (far + .4) * k_ / 6) for k_ in range(7)]
                for q0, q1 in zip(g_, g_[1:]):
                    for w0, w1 in ((-lw_ - .1, 0), (0, lw_ + .1)): soft_quad(m, *[(v[0], H1(*v) + LAYER["sett"] + .002, v[1]) for v in (q0 + n_ * w1, q1 + n_ * w1, q1 + n_ * w0, q0 + n_ * w0)], C["sett"], C["sett2"], .5)
    others = [(Q_, lw, hw_) for Q_, lw, hw_ in SETT if np.hypot(*(Q_[[0, -1]] - P0_[[0, -1]]).T).max() > .01 and np.hypot(*(Q_[:, None] - P[None]).transpose(2, 0, 1)).min() < hw + hw_ + 1]
    if others:                                                                                       # 갈림길 둘레는 40 cm 로 잘게 나눠, 다른 길 차도를 덮는 보도만 잘라 내요
        s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; near_ = lambda t_: min(np.hypot(*(Q_ - [np.interp(t_, s_, P[:, 0]), np.interp(t_, s_, P[:, 1])]).T).min() - hw_ for Q_, lw, hw_ in others) < hw + 1.5
        ss = sorted(set(np.r_[s_, [t_ for t_ in np.arange(0, s_[-1], .4) if near_(t_)]].round(3))); ss = [ss[0]] + [b_ for a_, b_ in zip(ss, ss[1:]) if b_ - a_ > .12 or b_ == ss[-1]]; P = np.c_[np.interp(ss, s_, P[:, 0]), np.interp(ss, s_, P[:, 1])]; T, N = normals(P)
        for _ in range(3): N = np.vstack((N[:1], (N[:-2] + 2 * N[1:-1] + N[2:]) / 4, N[-1:])); N /= np.linalg.norm(N, axis=1, keepdims=True)
    def open_(E0, E1, pad=.0, walk=False):
        """토막마다 그려도 되는지: 다른 길의 차도(walk 이면 보도까지) 위면 False."""
        M_ = (E0[:-1] + E0[1:] + E1[:-1] + E1[1:]) / 4; ok = np.ones(len(M_), bool)
        for Q_, lw, hw_ in others:
            if main: Q_ = Q_[np.hypot(*(Q_[:, None] - P0_[None]).transpose(2, 0, 1)).min(1) > 2.2]
            if not len(Q_): continue
            ok &= np.array([np.hypot(*(Q_ - q_).T).min() for q_ in M_]) > (hw_ if walk else lw + .12) + pad
        return ok & off_fork(M_)
    def strip(E0, E1, lift_, c1, c2, road=False):
        y0, y1 = H(*E0.T) + lift_, H(*E1.T) + lift_; ok = open_(E0, E1, -.6) if road and others and not red and not main else open_(E0, E1) if not road else np.append(off_fork((E0[:-1] + E0[1:] + E1[:-1] + E1[1:]) / 4), True)
        for i in range(len(E0) - 1):
            if ok[i]: soft_quad(m, (E0[i][0], y0[i], E0[i][1]), (E0[i + 1][0], y0[i + 1], E0[i + 1][1]), (E1[i + 1][0], y1[i + 1], E1[i + 1][1]), (E1[i][0], y1[i], E1[i][1]), c1, c2, 0.5)
    def skirt(e, up, down, col=None):
        ya = H(*np.asarray(e).T) + up; ok = open_(np.asarray(e), np.asarray(e), .0, True)
        for i in range(len(e) - 1):
            if ok[i]: m.quad((e[i][0], ya[i] - down, e[i][1]), (e[i + 1][0], ya[i + 1] - down, e[i + 1][1]), (e[i + 1][0], ya[i + 1], e[i + 1][1]), (e[i][0], ya[i], e[i][1]), col if col is not None else CHEEK_C)
    lane = min(1.75, hw * .42) if main else min(2.7, hw * .62); yellow, gutter = hexcol("#dcae2a"), hexcol("#b5aea0")
    E = lambda o: edge_line(P, T, N, o)
    red = not main and np.hypot(*(P - (91, 35)).T).min() < 4                                         # 공화춘에서 짜장면박물관 쪽으로 내려가는 길: 붉은 벽돌 차도 + 노란 回 무늬 띠 (거리뷰 2025-07)
    for o0, o1 in zip(np.linspace(hw, -hw, 6), np.linspace(hw, -hw, 6)[1:]): strip_raw(E(o0), E(o1), lift - .035, C["sett"], C["sett2"])   # 밑바닥: 갈림길에서 보도가 끊긴 자리로 땅속이 보이지 않게
    for o in (-1, 0): strip(E((lane + .1) * (o + 1)), E((lane + .1) * o), lift, hexcol("#a5524c") if red else C["sett"], hexcol("#9c4d46") if red else C["sett2"], road=True)   # 노란 선 밑까지 이어 깔아요
    for s in (-1, 1):
        a = lambda u, v: (E(s * v), E(s * u)) if s > 0 else (E(s * u), E(s * v))
        strip(*a(lane, lane + .13), lift + .016, yellow, yellow); strip(*a(lane + .1, lane + .44), lift, gutter, shade(gutter, .06))
        kerb = hexcol("#c9c2b2"); e = E(s * (lane + .44)); ya = H(*e.T) + lift                          # 화강석 턱: 앞면을 세워 틈이 비치지 않게
        _ok = open_(e, e)
        for i in range(len(e) - 1) if not others else np.flatnonzero(_ok[:len(e) - 1]): m.quad((e[i][0], ya[i] - .05, e[i][1]), (e[i + 1][0], ya[i + 1] - .05, e[i + 1][1]), (e[i + 1][0], ya[i + 1] + .085, e[i + 1][1]), (e[i][0], ya[i] + .085, e[i][1]), hexcol("#a9a294"))
        strip(*a(lane + .44, lane + .58), lift + .085, kerb, hexcol("#c0b9a9"))
        n = max(1, round((hw - lane - .58) / 1.3)); w = (hw - lane - .58) / n
        skirt(E(s * hw), lift + .085, .6)                                                            # 보도 바깥 옆면과 양 끝: 판 밑이 들여다보이지 않게
        for k_ in (0, -1):
            us = np.linspace(lane + .44, hw, n + 2); skirt(np.array([E(s * u_)[k_] for u_ in us]), lift + .085, .5, hexcol("#a9a294")); skirt(np.array([E(s * u_)[k_] for u_ in (0, lane + .44)]), lift, .4, shade(C["sett"], .15))
        for j in range(n): strip(*a(lane + .58 + w * j, lane + .58 + w * (j + 1)), lift + .085, hexcol("#bfb8aa"), hexcol("#b1aa9c"))
        if red:                                                                                      # 보도 가운데를 따라 이어지는 노란 回 무늬와 가는 두 줄
            key, mid_o = hexcol("#e0b83a"), (lane + .58 + hw) / 2; Ls = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
            for o_ in (mid_o - .36, mid_o + .32): strip(*a(o_, o_ + .05), lift + .1, key, key)
            for d_ in np.arange(.6, Ls[-1] - .5, .78):
                c0 = np.array([np.interp(d_, Ls, P[:, 0]), np.interp(d_, Ls, P[:, 1])]); k0 = int(np.clip(np.searchsorted(Ls, d_), 0, len(P) - 1)); tt_, nn_ = T[k0], N[k0] * s; c0 = c0 + nn_ * mid_o
                if others and not open_(np.array([c0, c0]), np.array([c0, c0]), .35)[0] or not off_fork(c0)[0]: continue
                for x0_, x1_, z0_, z1_ in ((-.26, .26, -.26, -.2), (-.26, .26, .2, .26), (-.26, -.2, -.26, .26), (.2, .26, -.1, .26), (-.1, .26, -.1, -.04), (-.1, -.04, -.1, .1), (-.1, .1, .04, .1)):
                    MD.quad(*[(v[0], H1(*v) + lift + .112, v[1]) for v in (c0 + tt_ * e_ + nn_ * f_ for e_, f_ in ((x0_, z0_), (x1_, z0_), (x1_, z1_), (x0_, z1_)))], key)
        for i in range(1, len(P) - 1) if not red else ():                                            # 베이지색 긴 돌판
            for j in range(n * 2):
                h_ = math.sin(i * 12.9898 + j * 78.233 + s) * 43758.5453; h_ -= math.floor(h_)
                if h_ > .22: continue
                o = s * (lane + .72 + (hw - lane - .9) * (j + .5) / (n * 2)); q = P[i] + N[i] * o + T[i] * (h_ - .18) * 2; e0, e1 = T[i] * .14, N[i] * .46
                if not off_fork(q, -.5)[0] or others and not open_(np.array([q, q]), np.array([q, q]), .5, True)[0]: continue
                c_ = [q - e0 - e1, q + e0 - e1, q + e0 + e1, q - e0 + e1]; MD.quad(*[(v[0], H1(*v) + lift + .108, v[1]) for v in c_], hexcol(("#c3b89f", "#b9b09e", "#a39f97")[int(h_ * 100) % 3]))

def berm(pa, pb, ua, ub, ya, yb):
    """길·계단이 비탈 위로 뜬 쪽: 맨 벽 대신 흙을 북돋워 비스듬히 땅에 묻어요. pa, pb = 가장자리, ua, ub = 바깥 방향."""
    if min(np.hypot(*(pa - v)) for v in ((341.9, 50.5), (STONE_LAND[0], STONE_LAND[1]))) < 8: return
    _mid = (np.asarray(pa, float) + pb) / 2
    if any(np.hypot(*(c_[0] - (_mid + np.asarray(ua) * o_)).T).min() < w_ for c_, w_ in zip(CORR[:3], (3.5, 3.5, 2.4)) for o_ in (0, 1.2, 2.4)): return                            # 넓은 길 쪽으로는 흙을 북돋우지 않아요
    mon_ = 325 < pa[0] < 346 and -49 < pa[1] < -34; P0 = np.array([pa, pb], float); U = np.array([ua, ub], float); Y = np.array([ya, yb], float) - .6 * mon_; drop = Y - H(P0[:, 0], P0[:, 1])
    if drop.max() < .3: return
    W_ = np.clip(1.7 * drop, .7, 4.2); ws = np.linspace(.7, 1.0, 5); cand = P0[:, None] + U[:, None] * (W_[:, None, None] * ws[None, :, None] + 1.5); bad = near_path(cand[..., 0].ravel(), cand[..., 1].ravel()).reshape(2, -1) < 1.4
    for i in range(2):                                                                                # 옆으로 지나는 다른 길은 덮지 않아요
        if bad[i].any(): W_[i] = max(.7, W_[i] * ws[max(0, int(np.argmax(bad[i])) - 1)] * .7)
    t = np.linspace(0, 1, 5); Q_ = P0[:, None] + U[:, None] * (W_[:, None] * t[None])[..., None]; g = H(Q_[..., 0].ravel(), Q_[..., 1].ravel()).reshape(2, 5) - np.where(t == 1, .14, .02); s = t * t * (3 - 2 * t); y_ = np.where(Y[:, None] > g, (Y[:, None] - .03) * (1 - s) + g * s, g)
    rows = [[(Q_[i, k, 0], y_[i, k], Q_[i, k, 1]) for k in range(5)] for i in range(2)]
    if pa[0] > 390 and 40 < pa[1] < 66 or mon_: berm_end(rows[0], P0[0] - P0[1]); berm_end(rows[1], P0[1] - P0[0])
    for k in range(4):
        q = [rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1]]; n_ = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); q = q if n_[1] > 0 else q[::-1]
        n = len(m.p); m.p += [np.array(v, float) for v in q]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]; m.c += [mix(FOREST, FOREST2, soft_t(v[0] * 1.7, v[2] * 1.7)) for v in q]

def berm_end(row, out):
    for a, b in zip(row, row[1:]):
        q = [a, b, (b[0], b[1] - .9, b[2]), (a[0], a[1] - .9, a[2])]; n_ = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.quad(*(q if n_[0] * out[0] + n_[2] * out[1] > 0 else q[::-1]), FOREST)
def on_pave(q):
    """광장·찻길·넓은 벚꽃길 포장 위인가: 이런 곳에는 계단 옆 돌턱이 올라타지 않게 해요."""
    if any(np.hypot(*(c_[0] - q).T).min() < w_ for c_, w_ in zip(CORR[:3], (3.2, 3.2, 2.2))): return True
    if any(r["kind"] not in ("stairs", "steps") and not r.get("park") and np.hypot(*(_dense(r["P"]) - q).T).min() < r["hw"] for r in ROADS if np.hypot(*(r["P"] - q).T).min() < r["hw"] + 12): return True
    return any(bool(pip(np.array([q[0]]), np.array([q[1]]), P)[0]) for P in PLAZAS if len(P) > 4 and min(np.hypot(*(P[0] - v)) for v in ((304.9, -3.2), (325.5, 30.8), (262.1, -81.7))) > 1)
def draw_steps(P, hw, lift, sides=None, ends=None, edges=None, tidy=False, tone=None):
    """OSM 계단(highway=steps)·가파른 산책길: 경사로가 아니라 같은 높이(16 cm)의 챌판과 디딤판, 양옆 돌턱으로 그려요.
    디딤판 길이는 땅 기울기를 따라 달라져요(가파르면 짧고, 완만하면 길어 쉼터처럼). 챌판은 살짝 기울여
    걷기 칸 계산에서 벽으로 보지 않게 해요(위에 패루 들보가 있어도 막히지 않게)."""
    T, N = normals(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; STEP_C, STEP_C2, RISER_C, CHEEK_C = tone or STEP_TONE
    if sides is not None: N = sides
    if L[-1] < 1.5: return False
    sd = np.linspace(0, L[-1], max(8, int(L[-1] / 0.25)))
    hd = H(np.interp(sd, L, P[:, 0]), np.interp(sd, L, P[:, 1]))
    if ends is not None: hd[0],hd[-1] = ends
    ya, yb = float(hd[0]), float(hd[-1])
    if abs(yb - ya) < 0.5: return False
    n = max(2, int(round(abs(yb - ya) / 0.16))); rise = (yb - ya) / n; sg = 1.0 if rise > 0 else -1.0
    g = np.maximum.accumulate(sg * hd) + sd * 1e-5
    sk = [0.0] + [float(np.interp(sg * (ya + rise * k), g, sd)) for k in range(1, n)] + [float(L[-1])]
    for k in range(1, n):                                                                            # 디딤판이 너무 짧지 않게 (30 cm 이상)
        sk[k] = max(sk[k], sk[k - 1] + 0.3)
    if sk[n - 1] > L[-1] - 0.3: sk = [L[-1] * k / n for k in range(n + 1)]
    def at(s_):
        x = np.interp(s_, L, P[:, 0]); z = np.interp(s_, L, P[:, 1]); k = int(np.clip(np.searchsorted(L, s_, side="right") - 1, 0, len(N) - 1))
        # 계단이 휘어지는 곳에서도 양옆 돌턱 방향이 점진적으로 바뀌게 해요.
        side = np.array([np.interp(s_, L, N[:, axis]) for axis in (0, 1)])
        length = np.linalg.norm(side)
        return np.array([x, z]), side / length if length > 1e-6 else N[k]
    Y = [ya + rise * (k + 0.5) + lift for k in range(n)]
    if sides is not None: Y[0], Y[-1] = ya + lift, yb + lift
    if edges is not None:
        for t,y in zip(sk[:-1],Y):
            x,z=at(t)[0]
            edges.append([round(float(v),4) for v in (x,y,z)])
        x,z=P[-1]
        edges.append([float(x),yb+lift,float(z)])
    lo_s = list(sk[:-1]); hi_s = list(sk[1:]); NOSE = 0.09
    tidy = tidy or sides is not None; hide = {(k, g): tidy and on_pave((at(lo_s[k])[0] + at(hi_s[k])[0]) / 2 + g * (at(lo_s[k])[1] + at(hi_s[k])[1]) / 2 * (hw + .15)) for k in range(n) for g in (1, -1)}
    # 디딤판은 끝까지 이어 깔고(걷기 칸이 칸 가운데 한 점으로 바닥을 읽어서, 틈이 있으면 막혀요), 챌판은 위 디딤판 코 밑으로 살짝 들어가게 기울여요
    for k in range(n):
        (a_, na), (b_, nb) = at(lo_s[k]), at(hi_s[k]); y = Y[k]
        A0, A1, B1, B0 = a_ + na * hw, b_ + nb * hw, b_ - nb * hw, a_ - na * hw
        clear_tread(A0, B0, y)
        clear_tread(A1, B1, y)
        if tone:                                                                                    # 다듬은 돌단: 단마다 조금 다른 빛깔에 밝은 코 띠, 위에서 내려다봐도 단이 보여요
            c_ = STEP_C if k % 2 else STEP_C2; cuts_ = [(lo_s[k], GROUND_.cut_stone(.90)), (lo_s[k] + .06, c_), (hi_s[k] - .07, GROUND_.cut_stone(.62))] if rise > 0 else [(lo_s[k], GROUND_.cut_stone(.62)), (lo_s[k] + .07, c_), (hi_s[k] - .06, GROUND_.cut_stone(.90))]
            for (u0, cc_), u1 in zip(cuts_, [cuts_[1][0], cuts_[2][0], hi_s[k]]):                     # 세 쪽을 한 평면에 이어 깔아요(겹치면 멀리서 깜빡여요)
                (a1_, n1_), (a2_, n2_) = at(u0), at(u1); m.quad(*[(p_[0], y, p_[1]) for p_ in (a1_ + n1_ * hw, a2_ + n2_ * hw, a2_ - n2_ * hw, a1_ - n1_ * hw)], cc_)
        else: soft_quad(m, (A0[0], y, A0[1]), (A1[0], y, A1[1]), (B1[0], y, B1[1]), (B0[0], y, B0[1]), STEP_C, STEP_C2, 0.5)
        if k + 1 < n:                                                                               # 챌판: 아래 디딤판 끝 → 위 디딤판 앞 (살짝 기울게)
            sj = hi_s[k]                                                                            # 챌판 밑은 낮은 디딤판 끝, 위는 높은 디딤판 쪽으로 9 cm 들어간 곳
            if rise > 0: s_lo, s_hi, y_lo, y_hi = sj, sj + NOSE, Y[k], Y[k + 1]
            else: s_lo, s_hi, y_lo, y_hi = sj, sj - NOSE, Y[k + 1], Y[k]
            (p0, n0), (p1, n1) = at(s_lo), at(s_hi)
            # 양면 재질이므로 한 겹만 그려요. 챌판은 디딤판 코 안쪽에서 이어요.
            m.quad((p0[0] + n0[0] * hw, y_lo, p0[1] + n0[1] * hw), (p0[0] - n0[0] * hw, y_lo, p0[1] - n0[1] * hw),
                   (p1[0] - n1[0] * hw, y_hi, p1[1] - n1[1] * hw), (p1[0] + n1[0] * hw, y_hi, p1[1] + n1[1] * hw), RISER_C)
        if sides is not None and at_trail_junction((a_+b_)/2): continue
        # 양옆 돌턱: 윗면은 디딤판 가운데 높이를 잇는 비스듬한 선(+40 cm) — 톱니처럼 튀어나오지 않고 난간턱처럼 매끈하게
        ta = (Y[k - 1] + y) / 2 + 0.4 if k > 0 else y + 0.4; tb = (y + Y[k + 1]) / 2 + 0.4 if k + 1 < n else y + 0.4
        for sgn_, (pa, pb, ua, ub) in ((1, (A0, A1, na, nb)), (-1, (B0, B1, na, nb))):
            if hide[k, sgn_]: continue
            q0, q1 = pa + ua * sgn_ * 0.3, pb + ub * sgn_ * 0.3
            ga, gb = min(H1(*q0) - 0.4, ta - 0.65), min(H1(*q1) - 0.4, tb - 0.65)
            m.quad((pa[0], ta, pa[1]), (pb[0], tb, pb[1]), (q1[0], tb, q1[1]), (q0[0], ta, q0[1]), CHEEK_C)
            for (u0, u1) in ((pa, pb), (q0, q1)):
                m.quad((u0[0], ta, u0[1]), (u1[0], tb, u1[1]), (u1[0], gb, u1[1]), (u0[0], ga, u0[1]), CHEEK_C)
            for c0, c1, t_, g_ in ([(pa, q0, ta, ga)] if k == 0 or hide[k - 1, sgn_] else []) + ([(pb, q1, tb, gb)] if k == n - 1 or hide[k + 1, sgn_] else []): MD.quad((c0[0], t_, c0[1]), (c1[0], t_, c1[1]), (c1[0], g_, c1[1]), (c0[0], g_, c0[1]), CHEEK_C)
            if in_park(*q0): clear_tread(q0 + ua * sgn_ * .25, q1 + ub * sgn_ * .25, min(ta, tb) + .02); berm(q0, q1, ua * sgn_, ub * sgn_, ta - .2, tb - .2)
    return True
def steep_runs(Q, lim=0.17):
    """산책길에서 기울기가 lim(약 10°)보다 가파른 토막: 계단으로 그려요. [(시작, 끝, 가파름?)]"""
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; y = H(Q[:, 0], Q[:, 1])
    sl = np.abs(np.gradient(y, L + np.arange(len(L)) * 1e-6)); sl = np.convolve(np.pad(sl, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    st = sl > lim; out = []; a = 0
    for i in range(1, len(Q) + 1):
        if i == len(Q) or st[i] != st[a]:
            out.append((a, min(i, len(Q) - 1), bool(st[a]) and L[i - 1] - L[a] >= 3.0)); a = i
    return out

def park_walk(Q, hw, lift, c1, c2, curb=False):
    # 계단과 포장길이 접하는 단면을 공유해요. 급한 옆비탈에서도 길 양끝은 중앙 높이를 따릅니다.
    T, N = normals(Q)
    left, right = (edge_line(Q, T, N, sign * hw) for sign in (1, -1))
    heights = H(*Q.T) + lift
    # 다른 방향의 긴 계단이 같은 갈림길을 지날 때 각각의 평균 기울기로
    # 교차점을 지나치지 않도록 공통 높이의 짧은 포장 구간에서 계단을 끊어요.
    breaks = set()
    for cx,cz,y in TRAIL_JUNCTIONS:
        dist = np.hypot(Q[:,0]-cx,Q[:,1]-cz)
        if dist.min() > .9: continue
        joint = np.flatnonzero(dist <= 1.85)
        heights[joint] = y+lift
        breaks.update(map(int,joint))
    runs = []
    for a,b,steep in steep_runs(Q):
        knots = [a] + sorted(j for j in breaks if a<j<b) + [b]
        for start,end in zip(knots,knots[1:]):
            runs.append((start,end,steep and not (start in breaks and end in breaks)))
    for a, b, steep in runs:
        if b <= a: continue
        if steep and draw_steps(Q[a:b+1], hw, lift, N[a:b+1], (heights[a]-lift, heights[b]-lift)): continue
        for i in range(a, b):
            y0, y1 = heights[i:i+2]
            A, B = left[i], right[i]
            C_, D_ = left[i+1], right[i+1]
            clear_tread(A, B, y0)
            clear_tread(C_, D_, y1)
            soft_quad(m, (A[0], y0, A[1]), (C_[0], y1, C_[1]), (D_[0], y1, D_[1]), (B[0], y0, B[1]), c1, c2, 0.5)
            if at_trail_junction((Q[i]+Q[i+1])/2): continue
            for edge, sign in ((left, 1), (right, -1)):
                u, v = edge[i:i+2]
                if np.linalg.norm(v - u) < 0.05: continue
                lip = 0.08 if curb and not (NEAR_MON(*u) or NEAR_MON(*v)) else 0
                x, z = u + sign * N[i] * lip
                xx, zz = v + sign * N[i+1] * lip
                # 낮은 쪽에 드러나는 포장 옆면도 흙 속까지 이어 공중에 뜨지 않게 해요.
                top0, top1 = (x, y0 + lip, z), (xx, y1 + lip, zz)
                MD.quad(top0, top1, (xx, min(y1, H1(xx, zz)) - 0.8, zz), (x, min(y0, H1(x, z)) - 0.8, z), CHEEK_C)
                if lip:
                    MD.quad((u[0], y0, u[1]), (v[0], y1, v[1]), top1, top0, STEP_C)
                if in_park(x, z): berm(np.array([x, z]), np.array([xx, zz]), sign * N[i], sign * N[i+1], top0[1] - .07, top1[1] - .07)
STAIR_ART = []
def hill_stairs():
    """쉼터가 있는 황제의 계단. 계단 옆 석축과 난간은 길찾기를 방해하지 않게 나눠 그려요."""
    stone, edge, gold, red, pine = map(hexcol, ["#d0c5b1","#978e82","#f2b644","#ac3326","#31564c"])
    def point(x,y,d):
        return (x,y,hill_z(x)+d)
    wide = lambda x: float(np.interp(x, [211.6, 216, 221.4], [4.9, 5.6, 6.3]))                          # 선린문 앞 넓은 화강석 계단(아래로 갈수록 좁아져요)
    for i,((a,h0),(b,h1)) in enumerate(zip(HILL_KNOTS,HILL_KNOTS[1:])):
        town = a < 222
        plaza = town and a > 211 and h0 != h1
        landing = h0 == h1
        hw = 2.4 if town else 1.65
        if landing and a < 225 < b: hw = 6.8
        if landing and a < 210.5 < b: hw = 4.9
        if landing and a < 247 < b: hw = 2.15
        if landing and a < 270 < b: hw = 1.85
        n = max(1,round((h1-h0)/.16))
        rail = red if town else pine
        for k in range(n):
            x = a+(b-a)*k/n
            xx = a+(b-a)*(k+1)/n
            y = h0+.205+(h1-h0)*(k+.5)/n
            for u in (x,xx):
                clear_tread(np.array([u,hill_z(u)-hw]),np.array([u,hill_z(u)+hw]),y)
            if plaza: hw = wide(x)
            hx = wide(xx) if plaza else hw
            m.quad(point(x,y,-hw),point(x,y,hw),point(xx,y,hx),point(xx,y,-hx),stone if landing else STEP_C)
            if landing:                                                                                # 계단참 앞뒤의 세로 면(마지막 단과 높이가 달라 밑이 비치던 곳)
                for u in (x+.002,xx-.002): m.quad(point(u,y-.34,-hw),point(u,y-.001,-hw),point(u,y-.001,hw),point(u,y-.34,hw),RISER_C)
                continue
            # 챌판을 안쪽으로 눕혀서 보행 격자가 수직 벽으로 판정하지 않아요.
            lo = y-(h1-h0)/n if k else h0+.11
            # Store the actual lower and upper edges so the continuous mural follows each riser.
            m.quad(point(x,lo,-hw),point(x+.095,y,-hw),point(x+.095,y,hw),point(x,lo,hw),red if town and not plaza else RISER_C)
            if plaza:                                                                                  # 화강석 이음매
                for d_ in np.arange(-hw + .6 + (k % 2) * .6, hw - .2, 1.2): MD.quad(point(x-.012,lo,d_-.012),point(x-.012,lo,d_+.012),point(x+.083,y,d_+.012),point(x+.083,y,d_-.012),hexcol("#8d8a84"))
            if town and not plaza:
                if k == 0: STAIR_ART.append([])
                STAIR_ART[-1].append([x,lo,hill_z(x),x+.095,y,hill_z(x+.095),hw])
            for side in (-1,1):
                d, e = side*hw, side*hx
                top = float(hill_y(x))+.44
                end = float(hill_y(xx))+.44
                m.quad(point(x,top,d),point(xx,end,e),point(xx,end,e+side*.24),point(x,top,d+side*.24),stone)
                for off in (0,side*.24):
                    m.quad(point(x,top,d+off),point(xx,end,e+off),point(xx,end-1.1,e+off),point(x,top-1.1,d+off),edge)
                for u_,t_,o_ in ([(x,top,d)] if k == 0 else [])+([(xx,end,e)] if k == n-1 else []): MD.quad(point(u_,t_,o_),point(u_,t_,o_+side*.24),point(u_,t_-1.1,o_+side*.24),point(u_,t_-1.1,o_),edge)      # 옆벽 끝막음
        if landing or plaza: continue
        # 사진: 화강석 난간 — 네모 기둥마다 둥근 머리, 둥근 가로대 두 줄
        for side in (-1,1):
            d=side*(hw+.12); posts=np.linspace(a+.1,b-.1,2+math.ceil((b-a)/2.1))
            for x in posts:
                y=float(hill_y(x)); z=hill_z(x)+d
                MD.box((x,y+.1,z),(.2,1.12,.2),GRAN_B); MD.cyl((x,z),.07,.1,y+1.22,y+1.28,GRAN_B,seg=8); sphere(MD,x,y+1.38,z,.125,tint(GRAN_B,.12),seg=10,rings=7)
            for u,v in zip(posts,posts[1:]):
                for high in (.62,1.04): MD.beam((u,float(hill_y(u))+high,hill_z(u)+d),(v,float(hill_y(v))+high,hill_z(v)+d),.1,.1,GRAN_B)
            if town:
                x=a+.1; GLOW["lamp"] += GATE.globe_lamp(MD,x,float(hill_y(x))+.1,hill_z(x)+side*(hw+.55),math.pi/2)
hill_stairs()

CLUB_EDGES = []
def club_stairs():
    # 돌턱과 손잡이가 합류하는 숲길을 막지 않도록 각 계단참에서 끊어요.
    bronze, cap = hexcol("#40574e"), hexcol("#c3ac80")
    for a,b,ya,yb in zip(CLUB_RUN,CLUB_RUN[1:],CLUB_LEVEL,CLUB_LEVEL[1:]):
        P = CLUB_FOOT + np.linspace(a,b, max(3,math.ceil(b-a)+1))[:,None]*CLUB_AXIS
        if ya == yb:
            for u,v in zip(P,P[1:]):
                p,q = u-2*CLUB_SIDE, u+2*CLUB_SIDE
                r,t = v+2*CLUB_SIDE, v-2*CLUB_SIDE
                if a==0: continue                                            # 맨 아래 참은 찻길 포장이 그대로 이어져요
                clear_tread(p,q,ya+.215)
                clear_tread(r,t,ya+.215)
                soft_quad(m,*[(x,ya+.215,z) for x,z in (p,q,r,t)],STEP_C,STEP_C2,.5)
            for side in (-1,1) if a else ():                                  # 숲길이 들어오지 않는 쪽은 난간과 돌턱을 이어, 참이 허공으로 열려 있지 않게 해요
                e0,e1=(CLUB_FOOT+v*CLUB_AXIS+side*2.09*CLUB_SIDE for v in (a,b)); seg_=shapely.LineString([e0,e1])
                if any(shapely.LineString(Q_).distance(seg_)<.9 for Q_ in PPATHS): continue
                y_=ya+.215; c_=(e0+e1)/2+side*.1*CLUB_SIDE; m.box((c_[0],y_-.95,c_[1]),(.30,1.13,b-a+.02),hexcol("#aaa7a0"),yaw=math.atan2(*CLUB_AXIS),top=hexcol("#c9c4ba"))
                for off,w_,c in ((1.13,.072,WOOD_D),(.73,.072,bronze)): MD.beam((e0[0],ya+off,e0[1]),(e1[0],ya+off,e1[1]),w_,.078,c)
                for d in np.arange(a+.24,b-.13,.31): q_=CLUB_FOOT+d*CLUB_AXIS+side*2.09*CLUB_SIDE; MD.box((q_[0],ya+.565,q_[1]),(.034,.54,.034),bronze)
            continue
        draw_steps(P,2.,.17,ends=(ya,yb),edges=CLUB_EDGES)
        for side in (-1,1):
            def rail(t,offset):
                x,z=CLUB_FOOT+t*CLUB_AXIS+side*2.09*CLUB_SIDE
                return (x,ya+(yb-ya)*(t-a)/(b-a)+offset,z)
            for off in (.73,1.13):
                MD.beam(rail(a,off),rail(b,off),.072,.078,WOOD_D if off>1 else bronze)
            for d in np.arange(a+.24,b-.13,.31):
                MD.box(rail(d,.565),(.034,.54,.034),bronze)
            for d in np.linspace(a,b,1+math.ceil((b-a)/1.65)):
                MD.box(rail(d,.12),(.095,1.4,.095),bronze)
                MD.box(rail(d,1.17),(.125,.06,.125),cap)
club_stairs()
# 마지막 디딤판과 광장 포장 사이의 열린 챌판을 돌로 닫는다.
m.box((GARDEN_TOP[0], H1(*GARDEN_TOP)-.09, GARDEN_TOP[1]), (3.8,.23,.24),
      STEP_C, yaw=math.atan2(*GARDEN_AXIS))
ROAD_T0 = len(m.i) // 3, len(MD.i) // 3
def on_sheet(r): return r["name"] == "자유공원로" and r["P"][:, 0].max() > 400                        # 광장 앞을 지나 북쪽으로 내려가는 길
def flat_road(r): return r["kind"] not in ("stairs", "steps") and not r.get("park")
def trim_steps(P, me):
    """계단 두 끝이 큰길 안으로 삐져나오지 않게, 길 가장자리에서 끊어요."""
    Q = _dense(P); out_ = np.ones(len(Q), bool)
    for o in ROADS:
        if o is me or not flat_road(o): continue
        R_ = _dense(o["P"])
        if np.hypot(*(R_[:, None] - Q[[0, -1]][None]).transpose(2, 0, 1)).min() > o["hw"]: continue
        out_ &= np.array([np.hypot(*(R_ - q).T).min() for q in Q]) > o["hw"] + .05
    k = np.flatnonzero(out_)
    if not len(k) or (k[0] == 0 and k[-1] == len(Q) - 1): return P
    Q = Q[k[0]:k[-1] + 1]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    if L[-1] < 1.6: return P
    t = np.linspace(0, L[-1], max(3, int(round(L[-1] / 2)) + 1)); return np.c_[np.interp(t, L, Q[:, 0]), np.interp(t, L, Q[:, 1])]
ROADSEEN = {}; ST_FENCE = []; _ST = [q for q in (json.load(open(os.path.join(HERE, "data", "looks_harbor.json"), encoding="utf-8")).get("st") or []) if len(q) > 6]; C["redroad"], C["redroad2"] = hexcol("#8f6a62"), hexcol("#8a665e")
def seen_st(x, z, t):
    """거리 사진을 본 자리 가운데 17 m 안, 같은 방향인 것"""
    b = min(_ST, key=lambda q: (q[0] - x) ** 2 + (q[1] - z) ** 2, default=None)
    if b is None or math.hypot(b[0] - x, b[1] - z) > 17 or not (b[4] or b[5]): return None
    h = math.radians(b[6]); return b if abs(math.sin(h) * t[0] - math.cos(h) * t[1]) > .85 else None
for k, r in enumerate(ROADS):
    if r["kind"] == "stairs": continue
    P, hw = r["P"], r["hw"]; P = trim_steps(P, r) if r["kind"] == "steps" and not in_park(*P.mean(0)) else P; T, N = normals(P); st = road_style(r); lift = LAYER[st] + 0.004 * (k % 7)
    if r["kind"] == "steps" and any(np.linalg.norm(r["P"][0]-[x,hill_z(x)]) < .3 for x in HILL_X[:2]): continue
    if r["kind"] == "steps" and np.linalg.norm(r["P"][0]-CLUB_FOOT)<.3: continue
    if r["kind"] == "steps" and min(np.hypot(*(r["P"][e_] - (340.84, 44.93))) for e_ in (0, -1)) < .5: continue          # 숲속 돌계단(stone_stairs)이 함께 그려요
    if r["kind"] == "steps" and in_park(*P.mean(0)) and np.hypot(*(P[0] - GARDEN_FOOT)) > 1.2 or on_sheet(r): continue     # 공원 안 계단과 자유공원로는 '한 장 바닥'(park_layout)이 함께 깔아요
    if r["kind"] == "steps" and draw_steps(P, hw, lift): continue
    if r.get("park") and float(np.median(near_path(P[:, 0], P[:, 1]))) < 1.2: continue          # 공원 산책길과 같은 길(OSM 두 벌): 한 번만 (아래 산책길에서 계단까지 그려요)
    if r.get("park") and any(np.median([np.hypot(*(q_ - p_).T).min() for p_ in P]) < 1.2 for q_ in (CORR[0][0], CORR[1][0])): continue   # 벚꽃길(넓은 붉은 벽돌 길)은 park_sights 가 깔아요
    if r.get("park") and pip(P[:, 0], P[:, 1], PALE_YARD).mean() > .5: continue                        # 광장 어귀는 '한 장 바닥'이 깔아요
    if r.get("park"):
        park_walk(P, hw, lift, hexcol("#c4baa6"), hexcol("#b2a893"))
        continue
    c1, c2 = {"asph": (C["asph"], C["asph2"]), "brick": (C["brick"], C["brick2"]), "sett": (C["sett"], C["sett2"]), "cobble": (C["cobble"], C["cobble2"]), "conc": (C["conc"], C["conc2"]),
              "park": (hexcol("#c4baa6"), hexcol("#b2a893"))}[st]
    walk = st in ("brick", "sett") and hw > 3.0                                                             # 붉은 벽돌길 가장자리 회색 보도
    inner = hw - 1.6 if walk else hw
    if st == "sett" and walk:
        sett_street(P, T, N, hw, lift, r["name"] == "차이나타운로44번길" and np.ptp(P[:, 0]) > 120)
        continue
    for e_ in (0, -1):                                                                              # 길 토막이 만나는 끝: 둥근 바닥으로 벌어진 틈을 메워요
        near_o = [o for o in ROADS if o is not r and flat_road(o) and np.hypot(*(o["P"] - P[e_]).T).min() < 2.2]
        if not near_o or any(road_style(o) == "sett" for o in near_o) or not off_fork(P[e_])[0]: continue
        n_ = max(16, int(inner * 5)); rs_ = np.linspace(0, inner, max(2, int(inner / 2.5) + 1)); pt = lambda r_, a_: (lambda q_: (q_[0], H1(*q_) + lift - .006, q_[1]))(P[e_] + r_ * np.array([math.cos(a_), math.sin(a_)]))
        for a_ in np.arange(n_) * 2 * math.pi / n_:
            for r0, r1 in zip(rs_, rs_[1:]): b_ = a_ + 2 * math.pi / n_; soft_quad(m, pt(r0, a_), pt(r0, b_), pt(r1, b_), pt(r1, a_), c1, c2, .5)
    nc = max(1, int(math.ceil(2 * inner / 3.5)))                                                  # 너비도 3.5 m 쯤씩 나눠 땅 굴곡을 따라가요
    offs = np.linspace(inner, -inner, nc + 1); E = [edge_line(P, T, N, o) for o in offs]
    for j in range(nc): strip(E[j], E[j + 1], lift, c1, c2)
    if walk:
        for sgn in (1, -1): skirt(edge_line(P, T, N, sgn * hw), lift - .008, .7)
        for sgn in (1, -1): strip(edge_line(P, T, N, sgn * hw), edge_line(P, T, N, sgn * inner), lift - 0.008, C["conc"], C["conc2"])
    if st == "asph" and r["name"] != "차이나타운로51번길":                                                                               # 가운데 노란 두 줄 · 흰 점선
        lane_ok = np.ones(len(P), bool)                                                               # 갈림길 안과, 겹쳐 지나는 나란한 길에는 차선을 긋지 않아요
        for k2, o in enumerate(ROADS):
            if o is r or not flat_road(o) or o["hw"] < 2.4: continue
            To = normals(o["P"])[0]; D2 = np.hypot(*(P[:, None] - o["P"][None]).transpose(2, 0, 1)); j2 = D2.argmin(1); d2 = D2[np.arange(len(P)), j2]; same = abs((T * To[j2]).sum(1)) > .9
            lane_ok &= ~((d2 < o["hw"] + 1.2) & ~same) & ~((d2 > .9) & (d2 < o["hw"] + hw - 1.0) & same & (k2 < k) & (road_style(o) == "asph"))
        for k_ in range(len(P) - 1): lane_ok[k_] &= lane_ok[k_ + 1]
        def line(off, col, dash=False):
            A, B = edge_line(P, T, N, off + 0.07), edge_line(P, T, N, off - 0.07)
            ya = H(A[:, 0], A[:, 1]) + lift + 0.012; yb = H(B[:, 0], B[:, 1]) + lift + 0.012
            for i in range(len(P) - 1):
                if dash and i % 5 >= 2 or not lane_ok[i]: continue
                m.quad((A[i][0], ya[i], A[i][1]), (A[i + 1][0], ya[i + 1], A[i + 1][1]), (B[i + 1][0], yb[i + 1], B[i + 1][1]), (B[i][0], yb[i], B[i][1]), col)
        for i in range(len(P) - 1):                                          # 거리 사진에서 본 붉은 노면·붉은 띠, 가운데 난간·주황 차선봉
            q_ = seen_st(*P[i], T[i]) if lane_ok[i] else None
            if q_ is None: continue
            ci = ROADSEEN[k] = ROADSEEN.get(k, -1) + 1
            if q_[5] == 1 or q_[5] == 2 and ci % 4 == 0:
                for sg in (1, -1):
                    u0, u1 = sorted((sg * .55, sg * (hw - .75)), reverse=True); a, b, c, d = [P[i + e] + N[i + e] * u for e, u in ((0, u0), (1, u0), (1, u1), (0, u1))]; m.quad(*[(float(v[0]), H1(*v) + lift + .006, float(v[1])) for v in (a, b, c, d)], C["redroad"] if ci % 2 else C["redroad2"])
            if q_[4] and hw > 4.2:
                p_ = P[i]; y_ = H1(*p_) + lift; e_ = T[i] * .17
                if q_[4] == "o":
                    if ci % 3 == 0: m.cyl((float(p_[0]), float(p_[1])), .10, .10, y_, y_ + .04, hexcol("#3a3c3e"), seg=7); m.cyl((float(p_[0]), float(p_[1])), .04, .04, y_, y_ + .72, hexcol("#e0632a"), seg=7); [m.cyl((float(p_[0]), float(p_[1])), .043, .043, y_ + h_, y_ + h_ + .08, C["line"], seg=7) for h_ in (.42, .58)]
                elif lane_ok[i + 1]:
                    kc_ = hexcol("#d9a321" if q_[4] == "y" else "#2c2f32"); b_ = P[i + 1]; yb_ = H1(*b_) + lift
                    m.cyl((float(p_[0]), float(p_[1])), .07, .06, y_, y_ + .84, kc_, seg=6); [m.beam((float(p_[0]), y_ + h_, float(p_[1])), (float(b_[0]), yb_ + h_, float(b_[1])), .05, .05, kc_) for h_ in (.26, .5, .74)]; ST_FENCE.append([p_[0], p_[1], b_[0], b_[1], min(y_, yb_) - 1, max(y_, yb_) + 3])
        for off in (0.18, -0.18): line(off, C["yline"])
        for off in (hw * 0.5, -hw * 0.5): line(off, C["line"], dash=True)
def end_ramp(P, hw, lift):
    """막다른 길: 잘린 길 옆면이 턱으로 드러나지 않게 경계석을 두르고 마당까지 비스듬히 이어요."""
    t = P[-1] - P[-2]; t = t / np.hypot(*t); n = np.array([-t[1], t[0]]); w = np.linspace(-hw, hw, 9); y = lambda q, o: (float(q[0]), H1(*q) + o, float(q[1]))
    for u, v in zip(w, w[1:]):
        a, b = P[-1] + n * u, P[-1] + n * v
        for s0, s1, h0, h1, c_ in ((-.05, .3, lift + .012, lift + .012, hexcol("#b9b6ad")), (.3, 2.1, lift + .012, -.04, C["conc2"])):
            q = [y(a + t * s0, h0), y(b + t * s0, h0), y(b + t * s1, h1), y(a + t * s1, h1)]; k = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); m.quad(*(q if k[1] > 0 else q[::-1]), c_)
for _i, _r in enumerate(ROADS):
    if not flat_road(_r) or on_sheet(_r) or in_park(*_r["P"].mean(0)): continue
    for _Q in (_r["P"], _r["P"][::-1]):
        _e = _Q[-1]
        if not (OX0 + 6 < _e[0] < OX1 - 6 and OZ0 + 6 < _e[1] < OZ1 - 6) or any(o is not _r and flat_road(o) and np.hypot(*(_dense(o["P"]) - _e).T).min() < o["hw"] + 2.5 for o in ROADS): continue
        end_ramp(_Q, _r["hw"], LAYER[road_style(_r)] + .004 * (_i % 7)); print("dead end", _r["name"], _e.round(1).tolist())
_discs = [np.array([c_ + R_ * np.array([math.cos(k * 2 * math.pi / 40), math.sin(k * 2 * math.pi / 40)]) for k in range(40)]) for c_, R_, _ in FORKS]
for _M, _t in ((m, ROAD_T0[0]), (MD, ROAD_T0[1])): cut_out(_M, _discs, _t)
for _f in FORKS: pave_fork(*_f)
# 철길 (인천역 서쪽)
for P in RAILS:
    Q = resample(P.tolist(), 3.0)
    if Q is None: continue
    T, N = normals(Q)
    for i in range(len(Q) - 1):
        y0, y1 = H1(*Q[i]) + 0.04, H1(*Q[i + 1]) + 0.04
        a0, a1, b0, b1 = Q[i] + N[i] * 1.6, Q[i] - N[i] * 1.6, Q[i + 1] + N[i + 1] * 1.6, Q[i + 1] - N[i + 1] * 1.6
        m.quad((a0[0], y0, a0[1]), (b0[0], y1, b0[1]), (b1[0], y1, b1[1]), (a1[0], y0, a1[1]), hexcol("#7a736b"))
        for s in (0.72, -0.72):
            a, b = Q[i] + N[i] * s, Q[i + 1] + N[i + 1] * s; m.beam((a[0], y0 + 0.12, a[1]), (b[0], y1 + 0.12, b[1]), 0.08, 0.14, hexcol("#5c5f63"))

# ── 지울 자리: 랜드마크를 직접 지을 곳 ─────────────────────────────────────
def poly_of(name=None, near=None):
    for b in D["buildings"]:
        P = np.array(b["pts"]);
        if name and b["name"] == name: return P
        if near is not None and pip(np.array([near[0]]), np.array([near[1]]), P)[0]: return P
    return None
GONGHWA = poly_of("공화춘"); JJAJANG = poly_of(near=(17, 72)); BANK18 = poly_of("인천개항장근대건축전시관"); PORTMUS = poly_of(near=(227, 246))
# 황제의 계단을 올려다봤을 때 오른쪽 연경 본점, 왼쪽 중국제과담.
# 연경은 인접 OSM 건물 외곽, 건물 데이터가 없는 제과점은 길가 추정 외곽.
YEONGYEONG = poly_of(near=(159,-17))
BAKERY = np.array([[147.,-42.8],[147.,-31.7],[156.6,-31.7],[156.6,-42.8]])
STATION = np.array([[-96.0, -74.0], [-76.0, -74.0], [-76.0, -8.0], [-96.0, -8.0]])
SKIP_NEAR = [(402.1, 95.6)]                                                                        # + 제물포구락부(자유공원 쪽에서 따로 지어요)                                                                            # 대불호텔 자리의 작은 건물
# 대불호텔·생활사전시관·아트플랫폼·인천역은 chinatown_port.py 가 실제 자리에 지어요 (실제 주소 순서: 근대건축전시관 77 → 개항박물관 89 → 대불호텔 101, 서쪽으로 갈수록 커져요)
def along(rname, x_target):
    r = next(r for r in ROADS if r["name"] == rname and r["P"][:, 0].min() - 1 < x_target < r["P"][:, 0].max() + 1)
    i = int(np.argmin(abs(r["P"][:, 0] - x_target))); T, N = normals(r["P"]); return r, i, r["P"][i], T[i], N[i]
PORT_.reserve(globals())
for P in (GONGHWA, JJAJANG, BANK18, PORTMUS, STATION, YEONGYEONG, BAKERY): mark_poly(P)
# 계단 꼭대기 광장 · 인천역 앞 광장 · 패루 둘레는 비워 둬요
TOP_DIR = (ST_ - SM_) / np.hypot(*(ST_ - SM_)); TOP_N = np.array([-TOP_DIR[1], TOP_DIR[0]])
TOPC = ST_ + TOP_DIR * 5.5
TOPPLAZA = np.array([TOPC - TOP_DIR * 6 - TOP_N * 8, TOPC - TOP_DIR * 6 + TOP_N * 8, TOPC + TOP_DIR * 6 + TOP_N * 8, TOPC + TOP_DIR * 6 - TOP_N * 8])
BEHIND = np.array([TOPC + TOP_DIR * 6 - TOP_N * 14, TOPC + TOP_DIR * 6 + TOP_N * 14, TOPC + TOP_DIR * 30 + TOP_N * 14, TOPC + TOP_DIR * 30 - TOP_N * 14])
for P in (TOPPLAZA, BEHIND, np.array([[-74, -70], [-62, -70], [-62, 10], [-74, 10]]), np.array([[-50, -24], [-30, -24], [-30, 2], [-50, 2]])): mark_poly(P)
for s in np.arange(0, STAIR_LEN, 1.0):                                                            # 계단 양옆 돌담
    p, d = stair_at(s); nn = np.array([-d[1], d[0]])
    for q in (p + nn * 4.6, p - nn * 4.6):
        i0, i1, j0, j1 = cells(q[0] - 1.2, q[0] + 1.2, q[1] - 1.2, q[1] + 1.2); OCC[j0:j1, i0:i1] = True

# ── 건물 ──────────────────────────────────────────────────────────
def district(x, z, rname=""):
    if rname == "차이나타운로55번길": return "mural"
    if x < -40: return "kr"
    if x < 182 and z < 175: return "cn" if math.sin(x * .7 + z * 1.3) > -.15 else "kr"               # 중국집과 보통 집이 섞여 있어요
    if x >= 150 and z >= 140: return "jp"
    return "kr"
WALLS = {"cn": ["#ddd5c6", "#b5502f", "#e3dfd5", "#8a4f3e", "#5f4434", "#cdb896", "#a4593f", "#b5502f", "#6b4a3a", "#c9b08a", "#a8483a"],   # 사진: 주황 벽돌·갈색 벽돌·짙은 나무 판벽 사이에 흰 타일과 베이지가 섞여 있어요
         "jp": ["#d8d0bf", "#54402f", "#5a4636", "#c9c1b0", "#4b382c", "#6b5442", "#8a5a44"],                                   # 개항장 거리: 짙은 나무 판벽이 많아요
         "kr": ["#d9d4c8", "#c9c3b5", "#b8b2a6", "#e2ddd2", "#a9b3bd", "#cfc6b4", "#bfb6a6", "#9fa8a0"],
         "mural": ["#e4dccb", "#d9cfba", "#cfc4ae"]}
def tri_poly(pts):
    """귀 자르기로 다각형을 세모로 나눠요."""
    n = len(pts); idx = list(range(n))
    A = 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); sg = 1 if A > 0 else -1
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    out, guard = [], 0
    while len(idx) > 3 and guard < 4000:
        guard += 1; done = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]; a, b, c = pts[i0], pts[i1], pts[i2]
            if cr(a, b, c) * sg <= 1e-9: continue
            if any(cr(a, b, pts[j]) * sg >= 0 and cr(b, c, pts[j]) * sg >= 0 and cr(c, a, pts[j]) * sg >= 0 for j in idx if j not in (i0, i1, i2)): continue
            out.append((i0, i1, i2)); idx.pop(k); done = True; break
        if not done: break
    if len(idx) == 3: out.append(tuple(idx))
    return out, sg

# 실제로 읽어야 하는 현판과 수레 메뉴는 12칸짜리 획으로 그려요. 왼쪽 위가 (0, 0).
# 각 튜플은 이어 그릴 점들. 평면에 그려 글꼴 파일이나 추가 재질이 필요 없어요.
_CN_STROKES = {
    "탕": [(5,1,0,1,0,6,5,6),(0,3.5,5,3.5),(8,0,8,7),(8,3,11,3),("o",5,9.6,2.3)],
    "후": [(4,0,8,0),(1,2,11,2),("o",6,5,2),(0,9,12,9),(6,9,6,12)],
    "루": [(2,1,10,1,10,3.5,2,3.5,2,6,10,6),(0,8.5,12,8.5),(6,8.5,6,12)],
    "월": [("o",3,2,2),(0,5.2,6.5,5.2),(3.5,5,3.5,7),(6,6.5,10,6.5),(10,0,10,8),(2,8,10,8,10,10,2,10,2,12,10,12)],
    "병": [(0,0,0,6,5,6,5,0),(0,3,5,3),(6.5,2,10,2),(6.5,5,10,5),(10,0,10,7),("o",5,9.7,2.3)],
    "자": [(0,1,7,1),(4,1,4,6,0,10),(4,6,7,10),(9,0,9,12),(9,5,12,5)],
    "장": [(0,1,6,1),(3,1,3,3,0,6),(3,3,6,6),(9,0,9,7),(9,3,12,3),("o",5.5,9.6,2.4)],
    "면": [(0,1,5,1,5,6,0,6,0,1),(6,2,10,2),(6,5,10,5),(10,0,10,9),(2,8,2,12,10,12)],
    "선": [(3,0,3,3,0,7),(3,3,6,7),(6,4,10,4),(10,0,10,9),(2,8,2,12,10,12)],
    "린": [(0,1,6,1,6,3.5,0,3.5,0,6,6,6),(10,0,10,8),(2,8,2,12,10,12)],
    "문": [(2,0,10,0,10,4,2,4,2,0),(0,6,12,6),(6,6,6,9),(2,8,2,12,10,12)],

    "中": [(1,3,11,3,11,9,1,9,1,3), (6,0,6,12)],
    "華": [(1,1.5,11,1.5), (3.5,0,3.5,3), (8.5,0,8.5,3), (1,4,11,4), (0,6,12,6),
          (1,8,11,8), (1,10,11,10), (6,4,6,12), (3,4,3,8), (9,4,9,8)],
    "街": [(2,0,0,2.5), (2,3,0,6), (1.4,4,1.4,12), (3.5,2,7.5,2), (5.5,0,5.5,4),
          (3,4,8,4), (3.5,7,7.5,7), (5.5,5.5,5.5,10), (3,10.5,8,9.5),
          (9,1,12,1), (8.8,4.5,12,4.5), (10.5,4.5,10.5,11.6,9,11)],
    "共": [(1,3,11,3), (4,0,4,7), (8,0,8,7), (0,7,12,7), (4,9,1,12), (8,9,11,12)],
    "和": [(0,2,5,0.5), (0,5,5.5,5), (3,1.5,3,12), (3,5,0,10), (3,5,5,8), (7,2.5,11.5,2.5,11.5,10,7,10,7,2.5)],
    "春": [(1.5,1.5,10.5,1.5), (2,3.5,10,3.5), (0,5.5,12,5.5), (6,0,5,4,3,7,0,9),
          (8,5.5,9,7,12,9), (3,7.5,9,7.5,9,12,3,12,3,7.5), (3,9.7,9,9.7)],
    "화": [(2,0,5,0), (0,2,7,2), (3.5,7,3.5,10), (0,10,7.5,9.5), (9,0,9,12), (9,5,12,5), ("o",3.5,5.1,1.9)],
    "덕": [(5,1,0,1,0,6,5,6), (6,3.5,10,3.5), (10,0,10,7), (1,8.5,10,8.5,10,12)],
    "만": [(0,1,5,1,5,6,0,6,0,1), (9,0,9,8), (9,3.5,12,3.5), (2,8,2,12,10,12)],
    "두": [(10,0,2,0,2,5,10,5), (0,8,12,8), (6,8,6,12)],
    "공": [(2,0,10,0,10,4), (5,2.5,5,5.5), (0,5.5,12,5.5), ("o",6,9.5,2.4)],
    "갈": [(0,0,5,0,5,4), (9,0,9,5), (9,2,12,2), (1,6.5,9,6.5,9,9.2,1,9.2,1,12,10,12)],
    "빵": [(0,0,0,5.5,3,5.5,3,0), (0,2.5,3,2.5), (4.6,0,4.6,5.5,7.6,5.5,7.6,0), (4.6,2.5,7.6,2.5),
          (10,0,10,6), (10,3,12,3), ("o",5.5,9.7,2.3)],
}
def cn_label(mm, text, cy, size, pitch, z, col, weight=0.95, cx=0):
    unit = size / 12
    for i, ch in enumerate(text):
        x = cx + (i - (len(text) - 1) / 2) * pitch
        for path in _CN_STROKES[ch]:
            if path[0] == "o":
                _, u, v, r = path
                pts = [(u + r * math.cos(a), v + r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 11)]
            else:
                pts = list(zip(path[::2], path[1::2]))
            for (u, v), (a, b) in zip(pts, pts[1:]):
                d = np.array([a - u, v - b, 0]) * (weight * unit / (2 * math.hypot(a - u, v - b)))
                n = np.array([-d[1], d[0], 0])
                p0 = np.array([x + (u - 6) * unit, cy + (6 - v) * unit, z]) - d
                p1 = np.array([x + (a - 6) * unit, cy + (6 - b) * unit, z]) + d
                mm.quad(p0 - n, p1 - n, p1 + n, p0 + n, col)

# 인천투어 중화가 사진의 파란 과자점 간판, 차양, 가게 밖 매대를 참고한 가상 점포.
SHOP_MENU = [
    ("화덕만두", "화덕만두 · 월병", "#124297", "#ffdf45", "#12604c"),
    ("공갈빵", "공갈빵 · 중국과자", "#183985", "#ffea6a", "#277354"),
    ("월병", "수제 월병", "#662432", "#ffe1a1", "#96383b"),
    ("탕후루", "과일 탕후루", "#b22c26", "#fff4dd", "#c94432"),
    ("자장면", "中華料理  짜장면", "#20252b", "#f7ca72", "#713128"),
    ("만두", "딤섬 · 만두", "#145751", "#fff1c5", "#16756b"),
]
STEAM = []

def shop_display(M,w,k):
    kind=k%6
    cream,tea,red=map(hexcol,("#ffeec2","#8d4c2b","#b72520"))
    cloth=hexcol(SHOP_MENU[kind][4])
    edge=w/2-.42
    # 양쪽 진열창의 불빛과 진열 선반. 문 앞은 비워요.
    for side in (-1,1):
        a,b=sorted((side*1.08,side*edge))
        if b-a<.5: continue
        M.quad((a,1,.065),(b,1,.065),(b,2.29,.065),(a,2.29,.065),hexcol("#e8b574" if kind<4 else "#c78960"))
        M.box(((a+b)/2,1.55,.19),(b-a,.045,.22),tea,top=cream)
        for j in range(max(1,int((b-a)/.33))):
            u=a+.16+j*.33
            M.box((u,1.6,.212),(.235,.255+.045*(j%3),.115),[red,tea,cloth][j%3],top=GOLD2)
            M.box((u,1.68,.276),(.16,.088,.012),cream)
    if kind==4 or w<3.95: return
    # 1층 경사 차양, 짧은 장식단, 처마 아래 전구
    for j in range(8):
        x=(w-.56)*(j/8-.5)
        xx=x+(w-.56)/8
        c=cream if kind==3 and j%2 else cloth
        M.quad((x,2.87,.16),(xx,2.87,.16),(xx,2.48,1.12),(x,2.48,1.12),c)
        M.quad((x,2.48,1.12),(xx,2.48,1.12),(xx,2.29,1.12),(x,2.29,1.12),c)
        if j%2: sphere(M,(x+xx)/2,2.28,.98,.067,cream,seg=6,rings=4)
    M.box((0,2.3,1.12),(w-.55,.027,.032),GOLD2)
    for u in (-edge,edge): M.beam((u,2.05,.18),(u,2.46,1.06),.04,.048,WOOD_D)
    # 장식 상자와 선물용 포장 과자
    if edge<1.5: return
    u=(1.04+edge)/2*(-1 if k%2 else 1)
    width=edge-1.04
    M.box((u,-.23,.43),(width,1.07,.52),cloth,top=tea)
    M.box((u,.84,.44),(width+.06,.055,.56),tea,top=cream)
    for j in range(max(1,int(width/.29))):
        x=u-width/2+.147+j*.29
        for i in range(2):
            sphere(M,x,.993+i*.092,.55-.22*i,.137,hexcol("#f2bb6a" if kind!=5 else "#ffedc8"),seg=7,rings=4,sy=.8)

def facade(mm, w, style, k, floors_h, top_h, rname=""):
    """가게 앞면 한 칸(로컬: 가운데 x = 0, 앞면 z = 0, 앞 = +z, 바닥 y = 0). w = 칸 너비."""
    if style == "cn":                                                                                    # 사진: 붉은 기둥·금색 글씨 간판·초록 기와 처마·홍등
        fr = WOOD_R if k % 3 else WOOD_D; near = LOD["near"]                                             # 가게 문틀 색 · 가까이 보이는 가게인지
        mm.box((0, 0.0, 0.03), (w - 0.5, 2.9, 0.06), C["glass"])                                         # 1층 유리 (안쪽)
        slab(mm, -w / 2 + 0.3, w / 2 - 0.3, 0.0, 0.3, 0.0, 0.16, STONE_G, top=STONE_W)                   # 돌 기단 띠
        dw = min(1.7, w * 0.38)                                                                          # 가운데 문 폭
        for s in (-1, 1) if near else ():                                                                # 양옆 진열창: 아래 붉은 판 + 창살
            a, b = sorted((s * (dw / 2 + 0.12), s * (w / 2 - 0.4)))
            if b - a < 0.5: continue
            slab(mm, a, b, 0.3, 0.95, 0.06, 0.13, fr, top=GOLD2)
            if near: slab(mm, a + 0.1, b - 0.1, 0.4, 0.85, 0.13, 0.15, shade(fr, 0.25), sides=False)    # 판 가운데 오목한 칸 느낌
            win_frame(mm, a + 0.09, b - 0.09, 1.04, 2.3, 0.06, fr, t=0.09, d=0.07, mull=(1 if b - a < 1.6 else 2) if near else 0)
        for s in (-1, 1) if near else (): slab(mm, s * dw / 2 - 0.07, s * dw / 2 + 0.07, 0.0, 2.45, 0.06, 0.18, fr, bottom=False)   # 문설주
        slab(mm, -w / 2 + 0.3, w / 2 - 0.3, 2.3, 2.5, 0.06, 0.2, fr)                                       # 문 위 가로대
        if near: mm.quad((-w / 2 + 0.35, 2.5, 0.075), (w / 2 - 0.35, 2.5, 0.075), (w / 2 - 0.35, 2.88, 0.075), (-w / 2 + 0.35, 2.88, 0.075), C["lit"])   # 교창 뒤 따뜻한 불빛
        for i in range(max(2, int((w - 0.8) / 0.32)) if near else 0):                                    # 문 위 창살 (교창)
            u = -w / 2 + 0.55 + i * 0.32
            if u > w / 2 - 0.5: break
            mm.quad((u - 0.025, 2.5, 0.09), (u + 0.025, 2.5, 0.09), (u + 0.025, 2.88, 0.09), (u - 0.025, 2.88, 0.09), fr)
        for u in (-w / 2 + 0.2, w / 2 - 0.2):                                                            # 붉은 기둥: 돌 받침 · 금색 띠
            mm.box((u, 0.0, 0.18), (0.32, 3.4, 0.32), PILLAR)
            slab(mm, u - 0.23, u + 0.23, 0.0, 0.36, -0.05, 0.41, STONE_G, top=STONE_W, bottom=False)
            if near: slab(mm, u - 0.18, u + 0.18, 2.72, 2.86, 0.0, 0.36, GOLD, bottom=False)
        slab(mm, -w / 2, w / 2, 2.9, 3.02, 0.0, 0.36, DAN_G, top=DAN_B)                                  # 간판 아래 단청 들보
        slab(mm, -w / 2 + 0.05, w / 2 - 0.05, 2.93, 2.97, 0.36, 0.375, GOLD, sides=False, bottom=False)
        sign = hexcol(["#c8312c", "#1f3f6f", "#1c1c1e", "#c8312c", "#2f6a4f"][k % 5])
        if near: bordered_sign(mm, 0, 3.02, w - 0.3, 0.83, 0.13, sign, GOLD if k % 5 != 1 else hexcol("#e9e1cc"), depth=0.14, bw=0.07)   # 가로 간판 (금테)
        else: mm.box((0, 3.02, 0.2), (w - 0.3, 0.83, 0.14), sign)
        name = ("화덕만두","공갈빵","월병","탕후루","자장면","만두")[k % 6]
        if RNAMES.ok: name = ""                                                                          # 먼 가게: 지어낸 글씨를 쓰지 않아요
        if not name: rname = rname or "-"
        size = min(.49,(w-.72)/(1.22*max(1,len(name))))
        gc = hexcol("#fff2bc") if k % 5 != 3 else hexcol("#fffbea")
        if not rname: cn_label(mm, name, 3.44, size, size*1.22, .305, gc, weight=1.21)
        if near:
            # 두 짝 유리문, 황동 손잡이와 무늬 띠
            slab(mm,-.038,.038,.28,2.31,.07,.14,fr)
            for side in (-1,1):
                mm.box((side*.135,.98,.16),(.037,.42,.065),GOLD)
                mm.box((side*dw*.25,.88,.083),(dw*.41,.046,.02),GOLD2)
        tiles = (hexcol("#2f7a5a"), hexcol("#3a8a66")) if k % 3 else (hexcol("#c9a23a"), hexcol("#b8902e"))
        tile_eave(mm, -w / 2 - 0.04, w / 2 + 0.04, 4.2, 3.86, 0.05, 1.05, tiles[0], tiles[1], hexcol("#c8312c"), DAN_G, rib=0.36, lite=not near)   # 1층 위 기와 처마
        for u in (-w / 2 + 0.2, w / 2 - 0.2):                                                            # 처마 받침 까치발 (금·초록)
            mm.beam((u, 3.4, 0.34), (u, 3.72, 0.92), 0.12, 0.12, DAN_G)
        for u in (-.33*w,.33*w) if near else (.33*w,): red_lantern(mm,u,3.76,.85,r=.227,segments=10)
        if floors_h > 6.0 and k % 2 == 0:                                                                 # 2층 발코니: 단청 바닥판 · 까치발 · 회(回)무늬 난간
            rc = hexcol("#2f7a5a") if k % 4 else hexcol("#c8312c")
            slab(mm, -w / 2 + 0.2, w / 2 - 0.2, 4.45, 4.6, 0.0, 0.95, hexcol("#6a2a22"), top=hexcol("#8a3a2e"))
            slab(mm, -w / 2 + 0.2, w / 2 - 0.2, 4.47, 4.58, 0.95, 0.99, GOLD, sides=False, top=GOLD)
            if near: lattice_rail(mm, -w / 2 + 0.3, w / 2 - 0.3, 4.6, 0.85, 0.88, rc, post_col=hexcol("#c8312c"), step=1.0, cap=GOLD2)
            else: railing(mm, [(-w / 2 + 0.3, 0.88), (w / 2 - 0.3, 0.88)], 4.6, 0.85, rc, post=0.9, w=0.05, bars=2)
        if k % 4 == 1 and top_h > 7.0 and not rname:                                                                     # 세로 간판 (팔걸이로 벽에 매달아요)
            u = w / 2 - 0.45; hh = min(3.6, top_h - 5.0); vc = hexcol("#c8312c") if k % 2 else hexcol("#e0b23a")
            # 길을 따라 걸을 때도 읽히도록 세로 간판을 벽과 직각으로 달아요.
            mm.box((u,4.5,.68),(.15,hh,1.1),vc)
            for yy in (4.5,4.5+hh-.07): mm.box((u,yy,.61),(.2,.07,1.26),GOLD)
            pitch = min(.78,(hh-.24)/len(name))
            for side in (-1,1):
                letters=Mesh()
                for idx,ch in enumerate(name):
                    cn_label(letters,ch,4.5+hh/2+pitch*((len(name)-1)*.5-idx),pitch*.75,0,0,gc,weight=1.26)
                place(mm,letters,u+side*.105,0,.68,side*np.pi/2)
    elif style == "jp":
        kind = k % 3
        if kind < 2:                                                                                     # 일본식 목조 상점
            wood = hexcol(["#5a4636", "#6b5442", "#4f3e31"][k % 3])
            mm.box((0, 0.0, 0.03), (w - 0.2, 3.0, 0.08), wood)
            slab(mm, -w / 2 + 0.1, w / 2 - 0.1, 0.0, 0.22, 0.0, 0.16, STONE_G, top=STONE_W)                # 돌 문턱
            for u in (-w / 2 + 0.16, w / 2 - 0.16): slab(mm, u - 0.12, u + 0.12, 0.0, 3.1, 0.06, 0.22, shade(wood, 0.3), bottom=False)   # 굵은 나무 기둥
            for y_ in (0.22, 2.62): slab(mm, -w / 2 + 0.28, w / 2 - 0.28, y_, y_ + 0.12, 0.06, 0.16, shade(wood, 0.3))       # 문틀 위아래
            st_ = 0.25 if LOD["near"] else 0.5
            for i in range(int((w - 0.6) / st_)): slab(mm, -w / 2 + 0.375 + i * st_, -w / 2 + 0.425 + i * st_, 0.34, 2.62, 0.11, 0.15, shade(wood, 0.25), bottom=False, sides=False)   # 격자 살 (고시)
            if k % 2 == 0:                                                                                # 쪽빛 노렌 (가게 천 가림막)
                for j in range(3): u0 = -0.75 + j * 0.5; mm.quad((u0 + 0.02, 2.0, 0.2), (u0 + 0.48, 2.0, 0.2), (u0 + 0.48, 2.6, 0.2), (u0 + 0.02, 2.6, 0.2), hexcol("#2c3e63"))
                mm.beam((-0.85, 2.6, 0.2), (0.85, 2.6, 0.2), 0.04, 0.04, hexcol("#2a2a2a"))
            tile_eave(mm, -w / 2 - 0.02, w / 2 + 0.02, 3.4, 3.02, 0.0, 0.9, hexcol("#4a4e54"), hexcol("#575b62"), shade(wood, 0.2), shade(wood, 0.1), rib=0.36, ends=False, lite=not LOD["near"])
            for u in (-w / 2 + 0.16, w / 2 - 0.16): mm.beam((u, 2.7, 0.2), (u, 2.85, 0.75), 0.1, 0.12, shade(wood, 0.3))   # 처마 까치발
            if LOD["near"]: bordered_sign(mm, 0, 3.55, min(2.6, w - 0.6), 0.55, 0.06, hexcol("#e8e4d8"), hexcol("#2a2a2a"), depth=0.08, bw=0.08)
            else: mm.box((0, 3.55, 0.1), (min(2.6, w - 0.6), 0.55, 0.08), hexcol("#e8e4d8"))
        else:                                                                                            # 서양식 돌집 (아치 창)
            stone = hexcol("#d4cdbd")
            mm.box((0, 0.0, 0.02), (w, 0.6, 0.12), hexcol("#b3ab9b"))
            for u in (-w / 2 + 0.25, w / 2 - 0.25):                                                       # 붙임 기둥: 받침 · 머리
                mm.box((u, 0.0, 0.1), (0.4, 4.0, 0.2), tint(stone, 0.2)); mm.box((u, 0.0, 0.1), (0.52, 0.7, 0.28), STONE_G, top=STONE_W)
                mm.box((u, 3.9, 0.1), (0.54, 0.12, 0.3), STONE_W); mm.box((u, 4.02, 0.1), (0.62, 0.1, 0.36), tint(stone, 0.3))
            slab(mm, -w / 2, w / 2, 4.42, 4.62, 0.0, 0.32, tint(stone, 0.25), top=STONE_W)                 # 처마돌 띠
            slab(mm, -w / 2, w / 2, 4.12, 4.42, 0.0, 0.06, shade(stone, 0.04), sides=False)
            cx = 0.0; mm.box((cx, 0.7, 0.05), (min(1.6, w - 1.2), 2.6, 0.06), C["glass"])
            gw_ = min(1.6, w - 1.2) / 2; win_frame(mm, cx - gw_, cx + gw_, 0.7, 3.3, 0.08, hexcol("#f2ede2"), t=0.08, d=0.07, mull=1, transom=2.4, sill=STONE_W)
            slab(mm, cx - 0.14, cx + 0.14, 4.02, 4.38, 0.08, 0.3, STONE_W)                                   # 아치 쐐기돌
            for kk in range(6):
                a0, a1 = np.pi * kk / 6, np.pi * (kk + 1) / 6
                P = lambda a, r_: (cx + r_ * np.cos(a), 3.3 + r_ * np.sin(a), 0.08)
                mm.quad(P(a0, 0.8), P(a1, 0.8), P(a1, 1.05), P(a0, 1.05), stone if kk % 2 else hexcol("#e2dccf"))
                mm.tri((cx, 3.3, 0.06), P(a0, 0.8), P(a1, 0.8), C["glass"])
    elif style == "mural":                                                                              # 삼국지 벽화 타일
        mm.box((0, -.4, 0.03), (w + .1, .98, 0.12), hexcol("#a8674a"), top=hexcol("#b9a58e"))
        pw = min(2.6, w - 0.5); X = 0.0; y0, y1 = 0.7, 2.6
        mm.box((X, y0 - 0.12, 0.05), (pw + 0.24, y1 - y0 + 0.24, 0.06), hexcol("#c9b093"))
        for a, b, c, d in ((-pw / 2 - 0.2, pw / 2 + 0.2, y1 + 0.02, y1 + 0.2), (-pw / 2 - 0.2, pw / 2 + 0.2, y0 - 0.22, y0 - 0.04),
                           (-pw / 2 - 0.2, -pw / 2 - 0.02, y0 - 0.04, y1 + 0.02), (pw / 2 + 0.02, pw / 2 + 0.2, y0 - 0.04, y1 + 0.02)):
            slab(mm, a, b, c, d, 0.08, 0.11, hexcol("#d6c2a6"))                                        # 벽과 같은 베이지 테 (사진 009)
        slab(mm, -pw / 2 - 0.02, pw / 2 + 0.02, y1, y1 + 0.03, 0.08, 0.16, GOLD, sides=False)
        tile_eave(mm, -pw / 2 - 0.35, pw / 2 + 0.35, y1 + 0.62, y1 + 0.38, 0.02, 0.55, hexcol("#c99a45"), hexcol("#b58433"), hexcol("#7a4630"), hexcol("#8a5238"), rib=0.3, curl=0.45)   # 벽화 위 작은 기와 처마
        mm.quad((X - pw / 2, y0, 0.09), (X + pw / 2, y0, 0.09), (X + pw / 2, y1, 0.09), (X - pw / 2, y1, 0.09), hexcol("#efe9dc"))   # 그림은 MURALS 차례대로 붙여요
        mm.box((X, y0 - 0.42, 0.06), (1.4, 0.22, 0.05), hexcol("#2a2a2a"))   # 장면 이름판 (글씨는 SIGNS)
    else:                                                                                                # 한국 길가 상가
        mm.box((0, 0.0, 0.02), (w - 0.4, 2.9, 0.06), hexcol("#33414c"))
        al = hexcol("#c9ccd0")
        for u in np.arange(-w / 2 + 0.2, w / 2 - 0.1, 1.6) if LOD["near"] else (): slab(mm, u - 0.04, u + 0.04, 0.0, 2.9, 0.08, 0.13, al, bottom=False)   # 알루미늄 문살
        slab(mm, -w / 2 + 0.2, w / 2 - 0.2, 2.2, 2.27, 0.08, 0.13, al); slab(mm, -w / 2 + 0.2, w / 2 - 0.2, 0.0, 0.25, 0.04, 0.12, hexcol("#8f939a"))
        sc = hexcol(["#2f6db5", "#c8312c", "#2a9d6a", "#e8a33a", "#7a4fb0", "#f2f2ee"][k % 6])
        if LOD["near"]: bordered_sign(mm, 0, 3.0, w - 0.2, 0.7, 0.02, sc, tint(sc, 0.45) if k % 6 != 5 else hexcol("#9aa0a6"), depth=0.16, bw=0.05)
        else: mm.box((0, 3.0, 0.1), (w - 0.2, 0.7, 0.16), sc)
        tx = hexcol("#f6f4ee") if k % 6 != 5 else hexcol("#2b2b2b"); nl = 3 + k % 3; lw = min(0.8, (w - 1.2) / nl * 0.8)
        for i in range(nl): mm.box((-(nl - 1) * lw * 0.6 + i * lw * 1.2, 3.16, 0.19), (lw, 0.36, 0.02), tx)
        if k % 3 == 0:                                                                                   # 천 차양 + 늘어진 띠 + 받침 팔
            mm.quad((-w / 2 + 0.3, 2.9, 0.12), (w / 2 - 0.3, 2.9, 0.12), (w / 2 - 0.3, 2.5, 1.1), (-w / 2 + 0.3, 2.5, 1.1), sc)
            mm.quad((-w / 2 + 0.3, 2.5, 1.1), (w / 2 - 0.3, 2.5, 1.1), (w / 2 - 0.3, 2.3, 1.12), (-w / 2 + 0.3, 2.3, 1.12), tint(sc, 0.5))
            for u in (-w / 2 + 0.35, w / 2 - 0.35): mm.beam((u, 2.45, 0.05), (u, 2.52, 1.08), 0.04, 0.04, hexcol("#6a6e74"))

MURALS = [(b_, c_) for k_ in range(12) for b_, c_ in ((("sam", (k_ * 5 + 2) % 12), ("chu", (k_ * 7 + 4) % 12)) if k_ % 2 else (("sam", (k_ * 5 + 2) % 12),))]; MURAL_AT = []
BUILT = []; LOD = {'near': True}; LOD_LIST = []
BOCC = np.zeros_like(OCC)                                                                            # 건물이 선 칸 (옆집과 붙은 벽엔 창을 안 그려요)
ALL_PTS = np.concatenate([r["P"] for r in ROADS] + PPATHS)
def near_any(p, r): return bool((((ALL_PTS - p) ** 2).sum(1)).min() < r * r)
def _occ(q): return bool(BOCC[int(np.clip(q[1] - OZ0, 0, len(GZ) - 1)), int(np.clip(q[0] - OX0, 0, len(GX) - 1))])
_NB = []
def _nbr(q, poly):
    """그 자리에 (이 집 말고) 다른 집이 붙어 있는지"""
    if not _NB: P_ = [shapely.Polygon(b["pts"]).buffer(0) for b in D["buildings"]]; _NB.extend([P_, shapely.STRtree(P_)])
    c = shapely.Point(np.mean(np.asarray(poly), 0)); return any(_NB[0][int(i)].contains(shapely.Point(q)) and not _NB[0][int(i)].buffer(.3).contains(c) for i in _NB[1].query(shapely.Point(q)))
def _slope_base(a, t_, nn, L, col):
    """벽 밑 굽도리: 두 걸음마다 땅 높이를 읽어 비탈을 따라 35 cm 높이로 두른 띠."""
    n_ = max(1, int(L / 1.6)); P = [a + t_ * (L * k / n_) for k in range(n_ + 1)]; Y = [float(H1(*(p + nn * .3))) for p in P]
    for p, q, y0, y1 in zip(P, P[1:], Y, Y[1:]):
        o, r = p + nn * .07, q + nn * .07; f_ = [(o[0], y0 - .5, o[1]), (r[0], y1 - .5, r[1]), (r[0], y1 + .35, r[1]), (o[0], y0 + .35, o[1])]; c_ = np.cross(np.subtract(f_[1], f_[0]), np.subtract(f_[2], f_[0])); MD.quad(*(f_ if c_[0] * nn[0] + c_[2] * nn[1] > 0 else f_[::-1]), col)
        g_ = [(o[0], y0 + .35, o[1]), (r[0], y1 + .35, r[1]), (q[0], y1 + .35, q[1]), (p[0], y0 + .35, p[1])]; c_ = np.cross(np.subtract(g_[1], g_[0]), np.subtract(g_[2], g_[0])); MD.quad(*(g_ if c_[1] > 0 else g_[::-1]), tint(col, .15))
def draw_building(poly, levels, style, fronts, detail=True, wall=None, roof_kind=None, bare=(), plain=False):
    CUR_AT[0] = tuple(np.mean(np.asarray(poly, float), 0))
    """poly = [(x, z)], fronts = {변 번호: 길 높이}. 비탈에선 낮은 쪽 벽이 땅 아래까지 내려가요."""
    poly = [tuple(map(float, p)) for p in poly]; n = len(poly)
    look_ = STREET.LOOKS_.at(poly) if style != "mural" else None; style = "cn" if look_ and look_.get("st") == "cn" else style      # 거리 사진에서 중국식으로 꾸민 집
    g = H(np.array([p[0] for p in poly]), np.array([p[1] for p in poly])); yb = float(g.min()) - 0.8; gt = float(g.max())
    levels = max(1, min(levels, int((view_top(np.mean([p[0] for p in poly]), np.mean([p[1] for p in poly]), 2.2) - gt - 3.6) // 3.2) + 1))   # 공원 전망을 가리지 않게
    fh = 3.2; Ht = (3.8 if style == "cn" else 3.4) + (levels - 1) * fh; top = gt + Ht
    mat = 0
    cng_ = [n_ for n_ in look_.get("signs", {})][:1] or [""] if look_ and look_.get("st") == "cn" and look_.get("win") in ("curtain", "strip") and look_.get("m") in ("panel", "glass", "tile", "stucco") and hexcol(look_["w"])[0] > 1.6 * hexcol(look_["w"])[1] else None
    STREET.LOOK[0] = look_                       # 거리 사진을 보고 적어 둔 벽이 있으면 그 색과 재료로
    if look_ and look_.get("w"): _c, mat = look_.get("w2") or look_["w"], STREET.LOOKS_.MAT.get(look_.get("m2") or look_.get("m"), 0); wall = hexcol(_c)
    if wall is None and style in STREET.TONES: _c, mat = STREET.tone(style, *np.mean(poly, 0)); wall = hexcol(_c)
    wall = wall if wall is not None else hexcol(rnd.pick(WALLS[style])); trim = shade(wall, 0.25) if style != "jp" else hexcol("#4a3a2e")
    if style == "mural": wall = hexcol(("#e4dccb", "#c9b596", "#b9664a", "#d9c9ae", "#9fb0a2", "#d8a98c", "#e9e4d8", "#a88a6c")[int(abs(math.sin(np.mean(poly, 0)[0] * 1.7 + np.mean(poly, 0)[1])) * 997) % 8]); trim = shade(wall, .25)   # 골목 집마다 벽 색이 달라요
    tris, sg = tri_poly(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        m.quad((a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), wall)
        m.quad((a[0], top, a[1]), (b[0], top, b[1]), (b[0], top + 0.45, b[1]), (a[0], top + 0.45, a[1]), trim)   # 옥상 난간
    LOD_LIST.append((poly, top, wall))
    _rc = hexcol(rnd.pick(["#4e8f5e", "#58976a", "#6a8a72"])) if (style in ("kr", "cn") and rnd.chance(0.55)) else shade(wall, 0.3)   # 옥상: 초록 방수 칠(우레탄)이 흔해요
    for t in tris: m.tri(*[np.array([poly[j][0], top + 0.02, poly[j][1]]) for j in t], _rc)
    if not detail: return top
    _late = rnd.r.bit_generator.state if detail == "late" else None                                     # 나중에 창을 단 집: 뒤에 오는 집들의 난수는 그대로
    cx, cz = np.mean([p[0] for p in poly]), np.mean([p[1] for p in poly])
    near = near_walk(cx, cz); LOD['near'] = near; COP = []; roofed = False                                                                             # 걷는 길에서 보이는 건물만 창틀·처마돌을 자세히
    fcol = {"cn": hexcol("#efe6d2") if wall[0] + wall[1] + wall[2] < 1.9 else WOOD_R, "jp": hexcol("#f0ebe0") if wall[0] + wall[1] > 1.0 else hexcol("#2e241d"),
            "kr": hexcol("#d7dadc"), "mural": hexcol("#d7dadc")}[style]
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n]); d = b - a; L = float(np.hypot(*d))
        t0 = d / max(L, 1e-6); n0 = np.array([t0[1], -t0[0]]) * sg; q0 = (a + b) / 2 + n0 * 1.2
        if near and L > 0.5 and not BOCC[int(np.clip(q0[1] - OZ0, 0, len(GZ) - 1)), int(np.clip(q0[0] - OX0, 0, len(GX) - 1))]:   # 옥상 난간 머릿돌 (옆집과 붙은 벽은 빼요)
            COP.append((a, t0, n0, L))                                                                   # 지붕을 얹지 않을 때만 마지막에 그려요
        if L < 2.4: continue
        t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg                                                    # 바깥쪽
        yaw = math.atan2(nn[0], nn[1]); enear = near and near_walk(*((a + b) / 2 + nn * 1.0), r=14.0)     # 걷는 길 쪽을 보는 벽만 창틀까지
        far_ = not near_walk(*((a + b) / 2 + nn * 1.0), r=60.0) and not near_walk(cx, cz, r=60.0)          # 걷는 길에서 60 m 넘게 먼 건물(공원에서 내려다보는 지붕 바다): 가게 앞면 대신 창 줄만 (세모 아끼기)
        if cng_ and L > 3.0 and not far_ and not any(_nbr(a + t_ * L * k_ + nn * .7, poly) for k_ in (.2, .5, .8)):      # 통유리 중국음식점: 드러난 벽마다 붉은 기둥과 유리
            A_, B_ = (a, b) if np.dot([-t_[1], t_[0]], nn) > 0 else (b, a); y0 = max(yb + .2, max(H1(*(A_ + (B_ - A_) * k_ + nn * .8)) for k_ in (.1, .5, .9)) - .04)
            if top - y0 > 2.9: E_ = STREET.Front(globals(), A_, B_, y0, top - y0); STREET.cnglass(E_, max(1, int((top - y0 + .4) / fh)), [v for v in cng_ if v] if i in fronts else []); E_.done(); continue
        if i in fronts and not far_:                                                                     # 길 쪽: 칸마다 그 자리 땅 높이에 가게 앞면
            nb = max(1, int(L / 4.2)); bw = L / nb
            if style in ("cn", "kr", "jp") and (enear or near_walk(*((a + b) / 2 + nn * 1.0), r=64.0)):                                                # 보통 가게: 자리마다 다른 앞면 (chinatown_street.generic)
                A_, B_ = (a, b) if np.dot([-t_[1], t_[0]], nn) > 0 else (b, a); y0 = max(yb + .2, max(H1(*(A_ + (B_ - A_) * k_ + nn * 1.2)) for k_ in (.15, .5, .85)) - .04)
                if top - y0 > 3.9: E_ = STREET.Front(globals(), A_, B_, y0, top - y0); STREET.generic(E_, style, mat, np.asarray(wall), max(1, int((top - y0 - 3.3) / fh) + 1)); E_.done(); [rnd.i(97) for _ in range(0 if enear else nb)]; continue
            for q in range(nb):
                u = (q + 0.5) * bw; p = a + t_ * u; y0 = max(yb + 0.2, H1(*(p + nn * 1.5)))
                k = rnd.i(97)
                sub = Mesh()
                market = not RNAMES.ok and style=="cn" and -39<p[0]<145 and abs(p[1]-(p[0]*.075-9))<15 and bw>3.3
                if market: k = int((p[0]+42)/4.7) + (3 if nn[1]>0 else 0)
                facade(sub,bw-.1,style,k,Ht,top-y0,rname="market" if market else "")
                if style=="mural":
                    pw_=min(2.6,bw-.6); book,c_=MURALS[len(MURAL_AT)%len(MURALS)]; MURAL_AT.append(c_); x,z=p+nn*.148
                    SIGNS.append(dict(at=[float(x),y0+1.65,float(z)],yaw=yaw,w=round(pw_-.08,2),h=1.82,art=book,uv=SIGHTS.uv(book,c_)))
                    x,z=p+nn*.135
                    SIGNS.append(dict(at=[float(x),y0+.39,float(z)],yaw=yaw,w=1.34,h=.18,t=(SIGHTS.SAM if book=="sam" else SIGHTS.CHU)[c_],bg="#2a2a2a",fg="#efe6cf",edge="#2a2a2a",atlas=True))
                if market:
                    shop_display(sub,bw-.1,k)
                    name,title,bg,fg,_ = SHOP_MENU[k%6]
                    x,z=p+nn*.34
                    SIGNS.append(dict(at=[float(x),y0+3.44,float(z)],yaw=yaw,w=bw-.54,h=.69,
                                      t=title,bg=bg,fg=fg,edge="#efc270",market=True))
                    if k%3!=1 and top-y0>7.65:
                        # 양방향 돌출 간판. 기와와 기존 간판을 피해 위층에 고정.
                        u=bw/2-.56
                        for yy in (4.68,7.33): sub.box((u,yy,.76),(.12,.09,1.51),WOOD_D)
                        sub.box((u,4.74,1.11),(.17,2.58,.83),hexcol(bg))
                        for d in (-1,1):
                            x,z=p+nn*1.12+np.array([nn[1],-nn[0]])*(u+d*.093)
                            SIGNS.append(dict(at=[float(x),y0+6.03,float(z)],yaw=yaw+d*math.pi/2,
                                              w=.824,h=2.57,t=name,bg=bg,fg=fg,edge="#efc270",vertical=True,market=True))
                place(MD,sub,p[0]+nn[0]*.01,y0,p[1]+nn[1]*.01,yaw)
            ymin = max(H1(*(a + nn * 1.5)), H1(*(b + nn * 1.5))) + 4.4
        else:
            q = (a + b) / 2 + nn * 1.2
            if i in bare and not (near_walk(*((a + b) / 2 + nn * 1.0), r=60.0) or detail and not BOCC[tuple(np.clip((((a + b) / 2 + nn * 3.0)[::-1] - (OZ0, OX0)).astype(int), 0, np.array(BOCC.shape) - 1))]): continue
            if _occ(q): _part = rnd.r.bit_generator.state                                               # 옆집이 벽 가운데에 붙은 집: 가려지지 않은 칸에만 창을 달아요(벽 전체를 비워 두지 않게)
            else: _part = None
            ymin = float(H1(*((a + b) / 2 + nn * 1.5))) + 0.9
        if i in fronts: _part = None
        e0 = ymin; nw = max(1, int(L / 2.7)); wd = L / nw; near2 = not enear and near_any((a + b) / 2 + nn, 24.0)
        if near2 and i not in fronts: g0_, g1_ = H1(*(a + nn * .3)), H1(*(b + nn * .3)); _slope_base(a, t_, nn, L, shade(wall, .3))   # 굽도리: 땅을 따라 비스듬히(높은 쪽에 맞춘 네모 띠가 낮은 쪽 창을 덮던 것)
        f = 0 if i in fronts else -int(max(0., ymin - .28 - min(H1(*(a + nn * .5)), H1(*(b + nn * .5)))) // fh)          # 비탈 아래쪽은 드러난 만큼 창 줄을 더 내려요
        while e0 + f * fh + 1.6 < top - 0.3:                                                             # 창 줄
            y = e0 + f * fh; _keep = rnd.r.bit_generator.state if f < 0 else None
            for q in range(nw):
                u = (q + 0.5) * wd; p = a + t_ * u + nn * 0.04; hw_ = min(0.62, wd * 0.3)
                if _part is not None and (_occ(p + nn * .9) or _occ(p + nn * 1.9) or _occ(p + t_ * hw_ + nn * .9) or _occ(p - t_ * hw_ + nn * .9)): continue
                col = C["lit"] if rnd.chance(0.06) else (C["glass"] if rnd.chance(0.7) else C["glass2"])
                p0, p1 = p - t_ * hw_, p + t_ * hw_
                if y < H1(*(p + nn * .5)) + .62: continue
                m.quad((p0[0], y, p0[1]), (p1[0], y, p1[1]), (p1[0], y + 1.4, p1[1]), (p0[0], y + 1.4, p0[1]), col)
                if enear and f < 3:                                                                       # 창틀(아래 세 줄): 양옆 · 머리돌 · 창턱 · 가운데 살
                    tf = 0.09
                    for u0, u1, sd in ((-hw_ - tf, -hw_, 1), (hw_, hw_ + tf, 0)): wbox(MD, p, t_, nn, u0, u1, y - 0.02, y + 1.42, 0.0, 0.08, fcol, bottom=False, topf=False, sides=sd)
                    wbox(MD, p, t_, nn, -hw_ - 0.16, hw_ + 0.16, y + 1.42, y + 1.58, 0.0, 0.13, fcol if style != "cn" else trim, top=tint(trim, 0.2), bottom=False, sides=False)
                    wbox(MD, p, t_, nn, -hw_ - 0.13, hw_ + 0.13, y - 0.12, y - 0.02, -0.02, 0.16, tint(wall, 0.4), sides=False)
                    q0, q1 = p - t_ * 0.03 + nn * 0.03, p + t_ * 0.03 + nn * 0.03                         # 가운데 살 (앞면만)
                    m.quad((q0[0], y, q0[1]), (q1[0], y, q1[1]), (q1[0], y + 1.4, q1[1]), (q0[0], y + 1.4, q0[1]), fcol)
                    if style == "cn": q0, q1 = p0 + nn * 0.03, p1 + nn * 0.03; m.quad((q0[0], y + 0.98, q0[1]), (q1[0], y + 0.98, q1[1]), (q1[0], y + 1.04, q1[1]), (q0[0], y + 1.04, q0[1]), fcol)
                else:                                                                                    # 높은 층·먼 건물: 창턱 + (가까우면) 머리 띠만
                    s0, s1 = p0 - t_ * 0.08 + nn * 0.04, p1 + t_ * 0.08 + nn * 0.04
                    m.quad((s0[0], y - 0.08, s0[1]), (s1[0], y - 0.08, s1[1]), (s1[0], y, s1[1]), (s0[0], y, s0[1]), tint(wall, 0.4))
                    if near2 and f < 4:                                                                  # 납작한 창틀 넷 + 가운데 살 + 창턱
                        fr_ = fcol if style != "jp" or wall[0] + wall[1] < 1.0 else hexcol("#4a3a2e"); w0 = lambda u, v, d=.05: (lambda g_: (g_[0], y + v, g_[1]))(p + t_ * u + nn * d)
                        for u0, u1, v0, v1 in ((-hw_ - .09, -hw_, -.06, 1.46), (hw_, hw_ + .09, -.06, 1.46), (-hw_, hw_, 1.36, 1.46), (-hw_, hw_, -.06, .03), (-.03, .03, .03, 1.36)): MD.quad(w0(u0, v0), w0(u1, v0), w0(u1, v1), w0(u0, v1), fr_)
                        wbox(MD, p, t_, nn, -hw_ - .14, hw_ + .14, y - .16, y - .06, 0, .15, tint(wall, .4), sides=False)
                    if enear: m.quad((s0[0], y + 1.4, s0[1]), (s1[0], y + 1.4, s1[1]), (s1[0], y + 1.52, s1[1]), (s0[0], y + 1.52, s0[1]), fcol if style != "cn" else trim)
            if _keep is not None: rnd.r.bit_generator.state = _keep
            if enear and style in ("cn", "kr") and f > 0:                                                 # 층마다 가로 띠
                wbox(MD, a, t_, nn, 0.0, L, y - 0.95, y - 0.8, -0.02, 0.07, tint(trim, 0.15) if style == "kr" else trim, top=tint(trim, 0.3), sides=False, bottom=False)
            f += 1
        if _part is not None: rnd.r.bit_generator.state = _part; continue
        if near:                                                                                          # 꼭대기 처마돌 (cn 은 초록·금 띠 위에)
            wbox(MD, a, t_, nn, -0.24, L + 0.24, top - 0.24, top, -0.02, 0.24, tint(trim, 0.4), top=tint(trim, 0.5))
            if style == "cn":
                wbox(MD, a, t_, nn, 0.0, L, top - 0.5, top - 0.24, -0.02, 0.05, DAN_G, sides=False, bottom=False)
                wbox(MD, a, t_, nn, 0.0, L, top - 0.53, top - 0.47, -0.02, 0.08, GOLD, sides=False)
    # 지붕 위
    area = abs(0.5 * sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)))
    _lr = (look_ or {}).get("roof") or ""; roof_ = hexcol(_lr.split(":")[1]) if ":#" in _lr and area < 900 and (style == "cn" or _lr.startswith("tile")) and area > .8 * shapely.Polygon(poly).minimum_rotated_rectangle.area else None
    if plain: roofed = True
    elif (look_ is None or roof_ is not None) if style == "cn" and n == 4 and area < 260 and rnd.chance(0.45) else roof_ is not None:      # 초록·노란 기와 지붕(거리 사진에서 본 집은 본 대로)
        R4 = poly if n == 4 else [tuple(v) for v in shapely.Polygon(poly).minimum_rotated_rectangle.exterior.coords[:4]]; cx, cz = np.mean([p[0] for p in R4]), np.mean([p[1] for p in R4])
        e = [np.hypot(R4[(i + 1) % 4][0] - R4[i][0], R4[(i + 1) % 4][1] - R4[i][1]) for i in range(4)]
        i = int(np.argmax(e)); d = np.array(R4[(i + 1) % 4]) - np.array(R4[i]); yaw_r = -math.atan2(d[1], d[0])
        tile = (roof_, tint(roof_, .1)) if roof_ is not None else (hexcol("#2f7a5a"), hexcol("#3a8a66")) if rnd.chance(0.6) else (hexcol("#f9b631"), hexcol("#e3901b"))
        hanok_roof(m, cx, top + 0.45, cz, e[i] - 0.6, min(e[(i + 1) % 4], e[(i + 3) % 4]) - 0.6, yaw=yaw_r, rise=1.5, oh=0.7, tile=tile[0], tile2=tile[1],
                   under=hexcol("#c8312c") if style == "cn" else hexcol("#8a7a66"), curl=0.55 if style == "cn" else .25, ridge=hexcol("#c9a23a") if style == "cn" else shade(tile[0], .2), hip=False); roofed = True
    elif style == "jp" and n == 4 and area < 300 and rnd.chance(0.6):                                    # 박공 기와지붕
        e = [np.hypot(poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]) for i in range(4)]
        i = int(np.argmax(e)); A_, B_, C_, D_ = [np.array(poly[(i + j) % 4]) for j in range(4)]
        mid0, mid1 = (A_ + D_) / 2, (B_ + C_) / 2; rid = top + 0.45 + 2.2; ov = (B_ - A_) / np.hypot(*(B_ - A_)) * 0.4
        for E0, E1 in ((A_, B_), (D_, C_)):
            m.quad((E0[0] - ov[0], top + 0.4, E0[1] - ov[1]), (E1[0] + ov[0], top + 0.4, E1[1] + ov[1]), (mid1[0] + ov[0], rid, mid1[1] + ov[1]), (mid0[0] - ov[0], rid, mid0[1] - ov[1]), hexcol("#4a4e54"))
        for E0, E1, M_ in ((A_, D_, mid0), (B_, C_, mid1)): m.tri((E0[0], top + 0.45, E0[1]), (E1[0], top + 0.45, E1[1]), (M_[0], rid - 0.1, M_[1]), wall)
        roofed = True
    elif style in ("kr", "cn") and rnd.chance(0.5):                                                   # 옥상 물탱크 (파랑·흰 둥근 통, 다리 위)
        tx_, tz_ = cx + rnd.u(-1.5, 1.5), cz + rnd.u(-1.5, 1.5); tc = hexcol(rnd.pick(["#3f7fc0", "#5a8fb5", "#e6e6e2"]))
        for dx_, dz_ in ((-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6)): m.box((tx_ + dx_, top + 0.45, tz_ + dz_), (0.12, 0.6, 0.12), hexcol("#6a6e74"))
        m.cyl((tx_, tz_), 0.95, 0.95, top + 1.05, top + 2.6, tc, seg=10, top=tint(tc, 0.15))
    if not roofed:                                                                                       # 옥상 난간 머릿돌 (두께가 보이게)
        for a_, t0, n0, L_ in COP: wbox(MD, a_, t0, n0, -0.1, L_ + 0.1, top + 0.45, top + 0.56, -0.14, 0.1, tint(trim, 0.35), bottom=False)
    if _late is not None: rnd.r.bit_generator.state = _late; return top
    BUILT.append((poly, top)); mark_poly(poly, BOCC); return top

def low_house(P, args, kw):
    """경계계단 양옆은 사진처럼 낮은 집: 원래 층수로 한 번 그려 난수 순서를 지키고, 지운 뒤 한두 층으로 다시 그려요."""
    c = np.mean(P, 0); dd = min(np.hypot(*(stair_at(s)[0] - c)) for s in np.arange(8, STAIR_LEN, 2.0))
    if dd > 21: return draw_building(P, *args, **kw)
    s0 = rnd.r.bit_generator.state; keep = [(len(M_.p), len(M_.c), len(M_.i)) for M_ in (m, MD)], [len(v) for v in (SIGNS, LOD_LIST, BUILT, MURAL_AT)], {k_: len(v_) for k_, v_ in GLOW.items()}
    draw_building(P, *args, **kw); s1 = rnd.r.bit_generator.state
    for M_, (a_, b_, c_) in zip((m, MD), keep[0]): del M_.p[a_:], M_.c[b_:], M_.i[c_:]
    for v, n_ in zip((SIGNS, LOD_LIST, BUILT, MURAL_AT), keep[1]): del v[n_:]
    for k_, v_ in keep[2].items(): del GLOW[k_][v_:]
    rnd.r.bit_generator.state = s0; top = draw_building(P, 1 if int(abs(c[0] * 3 + c[1])) % 3 else 2, "jp", *args[2:], **kw); rnd.r.bit_generator.state = s1; print("low house", c.round(0).tolist()); return top

def front_edges(poly):
    """길을 보는 변: 변 가운데에서 바깥으로 3.5 m 나간 곳이 길 위면."""
    poly = [tuple(map(float, p)) for p in poly]; n = len(poly)
    _, sg = tri_poly(poly); out = {}
    for i in range(n):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % n]); d = b - a; L = float(np.hypot(*d))
        if L < 3.0: continue
        t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg; q = (a + b) / 2 + nn * 3.5
        dd, rh, hw, rid = nearest_road(q[0], q[1])
        if dd[0] < hw[0] + 1.5 and ROADS[rid[0]]["kind"] not in ("stairs",): out[i] = ROADS[rid[0]]["name"]
    return out

# 제물포구락부 앞마당: 정면(길을 보는 변) 앞 13 m 안의 작은 건물은 짓지 않아요 — 현관과 돌계단이 길에서 보이게 (검수 6차)
_CLUBP = np.array(next(b["pts"] for b in D["buildings"] if b.get("name") == "제물포구락부"), float)
def _club_front_zone():
    poly = [tuple(p) for p in _CLUBP]; _, sg = tri_poly(poly); best = None
    for i in range(len(poly)):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % len(poly)]); d = b - a; L = np.hypot(*d); t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg
        q = (a + b) / 2 + nn * 4.0; dd = nearest_road(q[0], q[1])[0][0]
        if best is None or dd < best[0]: best = (dd, a, b, nn)
    _, a, b, nn = best; t_ = (b - a) / np.hypot(*(b - a))
    # 정면 마당에서 시작할 때 카메라 뒤로 이어지는 좁은 시야도 비운다.
    center = (a + b) / 2
    return np.array([a-t_*2,b+t_*2,b+t_*2+nn*13,center+t_*4+nn*13,
                     center+t_*4+nn*28,center-t_*4+nn*28,center-t_*4+nn*13,a-t_*2+nn*13])
CLUB_FRONT = _club_front_zone()
# 패루 양옆 모서리 건물(사진 002): 오른쪽은 살구색 벽에 파란 기와, 왼쪽은 분홍빛 벽돌에 붉은 기둥
CORNER_C = [hexcol("#e3b98f"), hexcol("#b49a8c")]; CORNER_DONE = set()
def corner_of(P):
    c = np.mean(P, 0)
    for k, at in ((1, (-35.0, 10.3)), (2, (-40.0, -28.9))):
        if k not in CORNER_DONE and np.hypot(*(c - at)) < 6.5: return k
    return 0
def corner_dress(P, k, top):
    CORNER_DONE.add(k); P = np.asarray(P, float); c = P.mean(0); e = P[1] - P[0]; L_, W_ = np.linalg.norm(e), np.linalg.norm(P[2] - P[1]); print("gate corner", k, P.round(1).tolist())
    if k == 1: hanok_roof(m, c[0], top + .4, c[1], L_ + .2, W_ + .2, yaw=-math.atan2(e[1], e[0]), rise=1.7, oh=.8, tile=hexcol("#2f6f9f"), tile2=hexcol("#3a7fb0"), under=hexcol("#b3262a"), curl=.3, ridge=hexcol("#24567c"), eave_c=hexcol("#24567c"))
    for p in P: m.cyl((p[0], p[1]), .24, .24, H1(*p) - .5, top + .3, hexcol("#b3262a"), seg=12)
    if k == 1: SIGHTS.police(globals(), P, top)
# 1) 지도에 있는 건물
mark_poly(np.array([[15 + 11 * math.cos(a), 231 + 11 * math.sin(a)] for a in np.arange(12) * math.pi / 6]))        # 로터리 섬
SPECIAL = [GONGHWA, JJAJANG, BANK18, PORTMUS, YEONGYEONG]
for lot in (BAKERY, YEONGYEONG):
    mark_poly(lot, BOCC)
# 0) 거리뷰를 보고 하나하나 지은 실제 건물들 (chinatown_street.py). 행정복지센터 앞마당은 비워요.
STREET_LOTS = STREET.build(globals()) + SIGHTS.reserve(globals()) + PORT_.lots(globals()); mark_poly(np.array([[56.5, 1.5], [75.6, 2.6], [75.2, 16.8], [60.0, 15.4]]))
STREET_BUSY = lambda P: max(pip(*(P.mean(0) + (P - P.mean(0)) * k).T, Q).mean() for _, Q in STREET_LOTS for k in (.35, .8)) > .2
for b in D["buildings"]:
    P = np.array(b["pts"], float); cx, cz = P.mean(0)
    if any(S is not None and S.shape == P.shape and np.allclose(P, S) for S in SPECIAL): continue
    if any(np.hypot(cx - sx, cz - sz) < 4 for sx, sz in SKIP_NEAR): continue
    if pip(np.r_[P[:, 0], cx], np.r_[P[:, 1], cz], CLUB_FRONT).any(): continue                      # 구락부 앞마당
    if not (P[:, 0].min() > OX0 + 1 and P[:, 0].max() < OX1 - 1 and P[:, 1].min() > OZ0 + 1 and P[:, 1].max() < OZ1 - 1): continue
    if OCC[int(np.clip(cz - OZ0, 0, len(GZ) - 1)), int(np.clip(cx - OX0, 0, len(GX) - 1))]: continue      # 길·랜드마크·광장 자리
    if STREET_BUSY(P): continue                                                                      # 손으로 지은 건물과 겹치는 자리
    inner = IX0 < cx < IX1 and IZ0 < cz < IZ1
    _gate = corner_of(P); fr = front_edges(P) if inner and _gate != 1 else {}
    rname = next(iter(fr.values()), "")
    st = district(cx, cz, rname)
    lv = int(b["levels"]) if b["levels"].isdigit() else (rnd.i(3) + 2 if st in ("cn", "jp", "mural") else rnd.i(4) + 2)
    lv = min(lv, 16)
    _out = not inner and near_any(np.array([cx, cz]), 45.0)
    if _out: fr = front_edges(P)
    _top = low_house(P, ((2, 3)[_gate - 1] if _gate else lv, st, {i: 0 for i in fr}), dict(detail="late" if _out else inner, wall=CORNER_C[_gate - 1] if _gate else hexcol("#a5553f") if SIGHTS.in_art(cx, cz) else None, plain=_gate > 0))
    if _gate: corner_dress(P, _gate, _top)
    mark_poly(P)
def harbor_hotel():
    """하버파크호텔: 공원에서 항구를 볼 때 가장 눈에 띄는 건물. 밤에는 푸른 LED 줄과 객실 불빛이 켜져요 (park_plaza.hotel)."""
    day, night = PLAZA_.hotel(); q, ya = (143.0, 361.0), math.atan2(.566, -.824); y = -.10                                            # 둘레 동네의 땅 높이(-0.1 ~ -0.4)에 맞춰요: 옛 땅 높이를 쓰면 2 m 떠 있어요
    day.box((.5, -1.2, -1.75), (49., 1.21, 31.4), hexcol("#6d6f73"))
    PARTS.append(("hotel-clear", "hotel", day, (q[0], y, q[1]), ya, {})); PARTS.append(("hotel-clear-nightlit", "hotelNight", night, (q[0], y, q[1]), ya, {}))   # 안개에 묻히지 않는 먼 건물
    mark_poly(HOTEL_LOT(-47, 12, 31, 27))                                                              # 앞마당: 지도의 빈 길가를 채우는 집이 현관을 가리지 않게
def HOTEL_LOT(x0, z0, x1, z1): return np.array([(143.0 - .824 * x + .566 * z, 361.0 - .566 * x - .824 * z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])      # 호텔에서 본 (가로, 앞쪽) 네모 → 땅 좌표
harbor_hotel()
# 2) 지도에 건물이 비어 있는 길가: 상가를 지어 채워요
GEN_KINDS = ("primary", "secondary", "tertiary", "residential", "unclassified", "pedestrian", "living_street")
for r in ROADS:
    if r["kind"] not in GEN_KINDS: continue
    P = r["P"]; T, N = normals(P); L = len(P) * 2.0
    for side in (1, -1):
        t = 1.0
        while t < L - 4:
            w = rnd.u(6.5, 11.5)
            i0, i1 = int(t / 2), min(len(P) - 1, int((t + w) / 2))
            im = (i0 + i1) // 2
            if i1 <= i0 or np.dot(T[i0], T[i1]) < 0.92: t += 2.0; continue
            tt, nn = T[im], N[im] * side; F = P[im] + nn * (r["hw"] + 1.3)
            if not (OX0 + 6 < F[0] < OX1 - 6 and OZ0 + 6 < F[1] < OZ1 - 6) or F[0] < -62: t += 3.0; continue
            if PARKOCC[int(F[1] - OZ0), int(F[0] - OX0)]: t += 3.0; continue
            if r["name"] == "차이나타운로44번길" and -21 < F[0] < 136 and -26 < F[1] < 14: t += 2.0; continue     # 거리뷰대로 지은 구간
            if r["name"] == "차이나타운로" and 48 < F[0] < 140 and -4 < F[1] < 84: t += 2.0; continue
            ok = False
            for d in (rnd.u(10, 15), 8.0, 6.0):
                poly = np.array([F - tt * w / 2, F + tt * w / 2, F + tt * w / 2 + nn * d, F - tt * w / 2 + nn * d])
                if poly_free(poly) and not pip(np.r_[poly[:, 0], poly[:, 0].mean()], np.r_[poly[:, 1], poly[:, 1].mean()], CLUB_FRONT).any(): ok = True; break   # 구락부 앞마당은 비워요
            if not ok: t += 2.5; continue
            inner = IX0 < F[0] < IX1 and IZ0 < F[1] < IZ1
            st = district(F[0], F[1], r["name"])
            lv = {"cn": rnd.pick([2, 2, 3, 3, 4]), "jp": rnd.pick([2, 2, 3]), "mural": 2, "kr": rnd.pick([2, 3, 3, 4, 5])}[st]
            sg_poly = [tuple(p) for p in poly]
            _, sg = tri_poly(sg_poly)
            fi = 0 if np.dot(np.array([tt[1], -tt[0]]) * sg, -nn) > 0 else 2                          # 길 쪽 변 찾기
            ed = {}
            for i in range(4):
                a_, b_ = poly[i], poly[(i + 1) % 4]; dd = b_ - a_; nrm = np.array([dd[1], -dd[0]]) / np.hypot(*dd) * sg
                if np.dot(nrm, -nn) > 0.9: ed[i] = 0
            _art = SIGHTS.in_art(*poly.mean(0)); _cut = _art or F[0] > 340 and (-125 < F[1] < 110 or F[0] < 432 and F[1] < -100) and r["kind"] != "tertiary"; _keep = [(len(M_.p), len(M_.c), len(M_.i)) for M_ in (m, MD)], len(SIGNS), {k_: len(v_) for k_, v_ in GLOW.items()}   # 학교 담과 비탈 숲 자리(거리뷰): 건물이 없어요
            fi = next(iter(ed), 0); _gate = corner_of(poly) if F[0] < -28 else 0; _top = low_house(poly, ((2, 3)[_gate - 1] if _gate else lv, st, {} if _gate == 1 else ed), dict(detail=inner or "late", bare=((fi + 1) % 4, (fi + 3) % 4), wall=CORNER_C[_gate - 1] if _gate else None, plain=_gate > 0))
            if _gate: corner_dress(poly, _gate, _top)
            if _cut:
                for M_, (a_, b_, c_) in zip((m, MD), _keep[0]): del M_.p[a_:], M_.c[b_:], M_.i[c_:]
                del SIGNS[_keep[1]:]; [GLOW[k_].__delitem__(slice(v_, None)) for k_, v_ in _keep[2].items()]; _art or mark_poly(poly, PARKOCC)
            else: mark_poly(poly)
            t += w + rnd.u(0.0, 0.7)

# 건물 수가 바뀌어도 뒤에 오는 나무·사람 자리는 그대로: 난수 상태를 정해진 값으로 맞춰요
rnd.r.bit_generator.state = {"bit_generator": "PCG64", "state": {"state": 318066601366420820460269127504175405950, "inc": 188490382446918006255810903505410875475}, "has_uint32": 1, "uinteger": 2098666230}
# ── 랜드마크 ───────────────────────────────────────────────────────
def edge_facing_road(P, rname=None):
    """다각형에서 길(rname 을 주면 그 길)을 가장 잘 보는 변: (a, b, 바깥 방향, 길이)."""
    poly = [tuple(p) for p in P]; _, sg = tri_poly(poly); best = None
    RP = np.concatenate([r["P"] for r in ROADS if r["name"] == rname]) if rname else None
    for i in range(len(poly)):
        a, b = np.array(poly[i]), np.array(poly[(i + 1) % len(poly)]); d = b - a; L = np.hypot(*d); t_ = d / L; nn = np.array([t_[1], -t_[0]]) * sg
        q = (a + b) / 2 + nn * 4.0; dd = nearest_road(q[0], q[1])[0][0] if RP is None else float(np.hypot(*(RP - q).T).min())
        if best is None or dd < best[0]: best = (dd, a, b, nn, L)
    return best[1:]
def body(P, h_extra, wall, roofc=None, sink=0.8):
    poly = [tuple(map(float, p)) for p in P]; g = H(np.array([p[0] for p in poly]), np.array([p[1] for p in poly]))
    yb, top = float(g.min()) - sink, float(g.max()) + h_extra
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; m.quad((a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), wall)
    tris, _ = tri_poly(poly)
    for t in tris: m.tri(*[np.array([poly[j][0], top, poly[j][1]]) for j in t], roofc if roofc is not None else shade(wall, 0.3))
    return yb, top
SPOT = {}; LANTERNS, RING_FENCE, MURALS, KEEP_PLANTS = [], [], [], []; ART_WALL = []                                                                             # ART_WALL: 밤에 가을 숲이 비치는 벚꽃길 축대 토막들

def stair_shops(lot, restaurant):
    # 건물의 높이 기준을 길가 입구로 잡아 경사면 위쪽에서 층 하나가 더 생기지 않게 한다.
    crimson, deep, amber, glass = map(hexcol,["#b83825","#712524","#efaa4a","#253947"])
    floors = 4 if restaurant else 2
    storey = 3.52
    entry = H1(*((lot[0]+lot[1])/2))+.08
    roof = entry + storey*floors
    body(lot,roof-max(H(*lot.T)),crimson if restaurant else deep,hexcol("#66554d"))
    # 보행로를 향하는 두 면. 같은 층의 띠와 창호는 모퉁이에서 높이를 맞춘다.
    for edge in (0,3 if restaurant else 1):
        a,b = lot[edge],lot[(edge+1)%4]
        w = np.linalg.norm(b-a)
        u = (b-a)/w
        n = np.array([-u[1],u[0]])
        yaw = math.atan2(n[0],n[1])
        center=(a+b)/2
        wall,detail=Mesh(),Mesh()
        bays = max(3,round(w/3.05))
        spans=np.linspace(-w/2+.2,w/2-.2,bays+1)
        def sign(x,y,z,width,height,label,bg,fg,vertical=False):
            q=center+x*u+z*n
            wall.box((x,y-height/2,z-.11),(width+.1,height,.18),deep)
            SIGNS.append(dict(at=[q[0],entry+y,q[1]],yaw=yaw,t=label,w=width,h=height,
                              bg=bg,fg=fg,edge="#d7a75a",vertical=vertical))
        for x in spans:
            wall.box((x,-.38,.12),(.29,storey*floors+.38,.29),crimson)
            for f in range(floors):
                detail.box((x,storey*f+.23,.13),(.32,.09,.32),amber)
        for f in range(floors):
            y = f*storey
            for i,(l,r) in enumerate(zip(spans,spans[1:])):
                x = (l+r)/2
                # 계단 뒤로 묻히는 아래층 창문은 생략한다.
                if H1(*(center+x*u)) > entry+y+1.5: continue
                bottom = y+(.16 if f==0 else .73)
                wall.box((x,bottom,.044),(r-l-.45,y+2.86-bottom,.06),glass)
                win_frame(detail,l+.23,r-.23,bottom,y+2.86,.083,amber if restaurant else WOOD_R,
                          t=.08,d=.095,mull=3,transom=y+2.32)
                if f==0 and not restaurant:
                    for k in range(3):
                        detail.box((x,.46+.43*k,.26),(r-l-.38,.08,.34),amber)
                        for dx in np.linspace(-.75,.75,5):
                            detail.box((x+dx,.54+.43*k,.26),(.32,.28,.24),[WOOD_R,STONE_W,GOLD2][k])
                if (f==0 or restaurant and f==2) and not (edge==0 and abs(x)<2.1):
                    red_lantern(detail,x,y+3.05,.48,.255,segments=10)
                    q=center+x*u+.48*n
                    GLOW["red"].append([float(q[0]),float(entry+y+2.8),float(q[1])])
            wall.box((0,y+3.04,.13),(w,.29,.45),deep)
            wall.box((0,y+3.03,.36),(w,.065,.06),amber)
            if restaurant and f:
                lattice_rail(detail,-w/2+.2,w/2-.2,y+.42,.66,.5,hexcol("#f0ece2"),step=.8,cap=hexcol("#ffffff"))
            if restaurant or f==0 or f==floors-1:
                tile_eave(wall,-w/2-.22,w/2+.22,y+3.87,y+3.34,-.04,.81,
                          hexcol("#2f6b52") if restaurant else DAN_G,hexcol("#3a7d61") if restaurant else DAN_B,
                          amber,WOOD_R,rib=.24,curl=.35)
        if restaurant:
            if edge==0:
                sign(0,4.14,1.,6.2,1.48,"연 경","#241919","#fcdd89")
                sign(-w/2+1.6,8.82,.64,1.86,5.85,"燕京","#952a1e","#ffe195",True)
            else:
                sign(w/2-5.4,4.52,.94,7.96,1.27,"연경  燕京","#93211e","#ffe5a1")
        else:
            sign(0,3.08,.94,w-1.05,1.04,"중국제과담  譚","#842822","#ffe3a0")
        place(m,wall,center[0],entry,center[1],yaw)
        place(MD,detail,center[0],entry,center[1],yaw)
stair_shops(YEONGYEONG,True)
stair_shops(BAKERY,False)

# 인천역: 지도 모형과 같은 코드로 실제 자리에 (chinatown_port.py)
for z0 in np.arange(-70.0, 10.0, 2.0):
    for x0 in np.arange(-76.0, -62.5, 2.0): soft_quad(m, (x0, 0.045, z0), (x0 + 2, 0.045, z0), (x0 + 2, 0.045, z0 + 2), (x0, 0.045, z0 + 2), C["plaza"], C["plaza2"], 0.4)
PORT_.station(globals())
for z in (-60.0, -50.0, -32.0, -22.0, 0.0): old_tree(tree, -66.0, z, rnd, y=0.06, scale=0.85)                          # 난수 순서를 지켜요
plant("plane", -66.0, 0.0, 0.06, 7.2)
SPOT["start"] = (-64.0, 0.06, -9.0)                                                    # 역 앞 광장 남쪽, 패루가 보이는 곳

# 횡단보도 (역 앞 → 패루) · 신호등
CWZ = -11.5
# 제물량로의 포장과 중앙선보다 높게 노면을 따라가며 그려요.
for offset in np.linspace(-6.95,6.95,15):
    center = JUNCTION - ROAD_AXIS*.42 + ROAD_EAST*offset
    stripe = center + np.linspace(-2.48,2.48,6)[:,None]*ROAD_AXIS
    strip(stripe-.26*ROAD_EAST,stripe+.26*ROAD_EAST,LAYER["asph"]+.068,C["line"],hexcol("#faf7e9"))

def ped_signal(x, z, yaw):
    m.cyl((x, z), 0.07, 0.07, 0.06, 3.3, hexcol("#8e9297"), seg=8); R = frame(x, z, yaw); cx, cz = R(0.18, 0)
    m.box((cx, 2.3, cz), (0.32, 1.0, 0.42), hexcol("#1e1f22"), yaw=yaw); fx_, fz_ = R(0.35, 0)
    m.box((fx_, 2.85, fz_), (0.03, 0.34, 0.3), hexcol("#4a2522"), yaw=yaw); m.box((fx_, 2.4, fz_), (0.03, 0.34, 0.3), hexcol("#7cf0a0"), yaw=yaw)
ped_signal(-61.2, -19.4, 0.0); ped_signal(-43.95, -1.9, np.pi)
for _s in (-1, 1):                                                                                   # 사진 002: 노란 띠를 두른 검은 보행자 난간
    _tt = np.arange(3.7, 16.5, 1.6); _rq = [JUNCTION + ROAD_EAST * 7.62 + ROAD_AXIS * _s * t for t in _tt]
    for _k, _q in enumerate(_rq):
        _h = H1(*_q) + .1; MD.cyl((_q[0], _q[1]), .075, .075, _h - .3, _h + .95, hexcol("#26282b"), seg=10)
        for _y in (.3, .55, .8): MD.cyl((_q[0], _q[1]), .085, .085, _h + _y, _h + _y + .035, hexcol("#e0a82c"), seg=10)
        if _k:
            for _y in (.42, .82): MD.beam((_rq[_k - 1][0], _ph + _y, _rq[_k - 1][1]), (_q[0], _h + _y, _q[1]), .06, .09, hexcol("#26282b"))
        _ph = _h

# 역 앞 중화가와 선린문. 2025년 조사와 2018년 사진 설명을 각각 참고한 근사 모형.
MAIN = next(r for r in ROADS if r["name"] == "차이나타운로44번길")
def road_point(r, x_target):
    i = int(np.argmin(abs(r["P"][:, 0] - x_target))); T, N = normals(r["P"]); return r["P"][i], float(r["h"][i]), T[i], N[i]
gp, gh, gt, gn = road_point(MAIN, -43.0)
_gyaw = -math.atan2(gt[1], gt[0]); _gax = np.array([math.cos(_gyaw), -math.sin(_gyaw)])
place(m, build(GATE.first_gate), gp[0], gh, gp[1], yaw=_gyaw)
for s_ in (-1, 1):                                                                                  # 현판은 오른쪽에서 왼쪽으로 읽어요: 中이 오른쪽
    q_ = np.array(gp) + _gax * s_ * .235; SIGNS.append(dict(at=[float(q_[0]), gh + 7.0, float(q_[1])], yaw=_gyaw + s_ * math.pi / 2, w=3.3, h=1.3, t="街華中", img="plaque-junghwaga.webp", bg="#2346b5", fg="#f3e7b0", edge="#d8b04a", brush=True))
SPOT["gate"] = (gp[0] + gt[0] * 6, gh + 0.06, gp[1] + gt[1] * 6)
# 선린문(善鄰門): 자유공원서로 건너, 공원으로 오르는 돌계단 앞. 넓은 화강석 계단 위에 서요. 계단은 동쪽(+x)으로 올라가요.
_sl = np.array([HILL_X[1], HILL_Z[1]]); _sly = H1(*_sl) + 0.2; place(m, build(GATE.seonrinmun), _sl[0], _sly, _sl[1], yaw=0.0)
for s_ in (-1, 1): SIGNS.append(dict(at=[float(_sl[0] + s_ * .2), _sly + 6.16, float(_sl[1])], yaw=s_ * math.pi / 2, w=2.34, h=1.72, t="善鄰門", img="plaque-seonrinmun.webp", bg="#ecd46e", fg="#7d2420", edge="#3c7d5a", brush=True))
_bi = int(np.argmin(np.abs(MAIN["P"][:, 0] + 34.0))); _bn = normals(MAIN["P"])[1][_bi]; _bn = _bn if _bn[1] > 0 else -_bn   # 제1패루 뒤 오른쪽 안내판
_bp = MAIN["P"][_bi] + _bn * (MAIN["hw"] - .55); _by = H1(*_bp) + .5; _byaw = math.atan2(-_bn[0], -_bn[1])
GLOW["lamp"] += GATE.dragon_board(m, float(_bp[0]), _by, float(_bp[1]), _byaw); _bq = _bp - _bn * .19
SIGNS.append(dict(at=[float(_bq[0]), _by + 2.22, float(_bq[1])], yaw=_byaw, w=1.5, h=.2, t="인천차이나타운 관광 안내도", bg="#c9303a", fg="#ffffff", edge="#c9303a"))
mark_poly(np.array([_sl + [-2, -7], _sl + [2, -7], _sl + [2, 7], _sl + [-2, 7]]))

# 큰길 위 빨간 등 줄 (흔들려요) · 가게 앞 깃발 · 요리사 · 판매대
def lantern_string(mm, span, n, sag=0.5):
    zs = np.linspace(-span / 2, span / 2, n + 2)[1:-1]
    pts = [(0.0, -sag * (1 - (2 * z / span) ** 2), z) for z in np.linspace(-span / 2, span / 2, 12)]
    for a, b in zip(pts[:-1], pts[1:]): mm.beam(a, b, 0.025, 0.025, hexcol("#2a2a2a"))
    for j,z in enumerate(zs):
        y=-sag*(1-(2*z/span)**2)
        r=.37 if j==len(zs)//2 else .303
        red_lantern(mm,0,y,z,r=r,segments=16)
        # 둥근 등살과 금띠, 끝에 달린 붉은 술
        cy=y-.26-r*.85
        for h in (-.52,.52):
            mm.cyl((0,z),r*.865,r*.865,cy+h*r*.85-.013,cy+h*r*.85+.013,GOLD,seg=16,cap=False)
        for angle in np.arange(8)*math.pi/4:
            pts=[(r*math.cos(a)*math.cos(angle),cy+r*.85*math.sin(a),z+r*math.cos(a)*math.sin(angle)) for a in np.linspace(-1.18,1.18,7)]
            for a,b in zip(pts,pts[1:]): mm.beam(a,b,.014,.014,hexcol("#a51b16"))
        end=y-.26-1.7*r
        mm.cyl((0,z),.069,.033,end-.36,end-.13,hexcol("#df271e"),seg=8)
        mm.cyl((0,z),.051,.051,end-.17,end-.12,GOLD,seg=8)
STR = build(lantern_string, 2 * MAIN["hw"] + 3.0, 5)
li = 0
for rr in [MAIN]:
    for i in range(3, len(rr["P"]) - 2, 4):
        p, h = rr["P"][i], rr["h"][i]
        if abs(p[0] - 88.0) > 17: continue                                                          # 등 이야기 자리 둘레에만: 실제 거리는 하늘이 트여 있어요
        T, N = normals(rr["P"]); yaw = -math.atan2(T[i][1], T[i][0])
        PARTS.append((f"lan{li}", "lanterns", STR, (p[0], h + 6.6, p[1]), yaw, {"kind": "sway", "phase": li * 0.7})); li += 1
        for z_ in np.linspace(-(MAIN["hw"] + 1.5), MAIN["hw"] + 1.5, 7)[1:-1]:                           # 밤: 매단 등롱도 빛나게
            q_ = p + N[i] * z_; GLOW["red"].append([round(float(q_[0]), 2), round(float(h + 6.6 - 0.5 * (1 - (2 * z_ / (2 * MAIN["hw"] + 3.0)) ** 2)), 2), round(float(q_[1]), 2)])
for k, x in enumerate(np.arange(-24.0, 128.0, 9.0)):
    p, h, t_, n_ = road_point(MAIN, x); s = 1 if k % 2 else -1; q = p + n_ * s * (MAIN["hw"] - 1.2); hq = H1(*q)
    yaw = -math.atan2(t_[1], t_[0])
    if k % 3 == 0 and k != 12: continue                                                                  # 패루 쪽 거리는 판매대 없이 비어 있어요
    if k % 3 == 0:                                                                                      # 만두·월병 판매대
        # 중화가 판매대. 인도 쪽을 향한 메뉴와 과일 꼬치, 월병, 김 나는 찜통.
        kind=(k//3)%3
        food=("탕후루","월병","만두")[kind]
        face=hexcol(("#ba3025","#124999","#922f28")[kind])
        cream=hexcol("#fff1c6")
        front=-s*n_
        angle=math.atan2(*front)
        m.box((q[0],hq,q[1]),(1.6,.9,.8),face,yaw=angle,top=WOOD_D)
        stall=Mesh()
        stall.box((0,.9,0),(1.72,.08,.9),WOOD_D,top=GOLD2)
        for x in (-.76,.76):
            stall.box((x,.96,-.3),(.066,1.35,.066),WOOD_R)
            stall.beam((x,2.27,-.31),(x,2.08,.63),.06,.06,WOOD_D)
        for j in range(6):
            a=-.99+.33*j
            c=face if j%2==0 else cream
            stall.quad((a,2.34,-.61),(a+.33,2.34,-.61),(a+.33,2.1,.66),(a,2.1,.66),c)
            stall.quad((a,2.1,.66),(a+.33,2.1,.66),(a+.33,1.96,.66),(a,1.96,.66),c)
        stall.box((0,1.78,.65),(1.31,.31,.055),face)
        cn_label(stall,food,1.935,.226,.32,.69,cream,weight=1.3)
        for j in range(3):
            x=(j-1)*.5
            if kind==0:
                stall.cyl((x,0),.14,.19,.98,1.2,WOOD_R,seg=10,top=GOLD)
                for dx in (-.118,0,.118):
                    stall.cyl((x+dx,0),.011,.011,1.17,1.72,cream,seg=5)
                    for i in range(4):
                        sphere(stall,x+dx,1.28+i*.113,0,.061,hexcol(("#ec3433","#fb9827","#99b439")[j]),seg=7,rings=4)
            elif kind==1:
                for dz in (-.17,.15):
                    for row in range(2+(j%2)):
                        h=.98+row*.118
                        stall.cyl((x,dz),.155,.155,h,h+.111,hexcol("#c97a31"),seg=12,top=GOLD2)
                        stall.cyl((x,dz),.081,.075,h+.111,h+.12,hexcol("#f9cf74"),seg=8)
            else:
                h=1.24+.16*(j%2)
                stall.cyl((x,0),.241,.241,.98,h,GOLD2,seg=14,top=WOOD_D)
                for y in (1.04,h-.04): stall.cyl((x,0),.25,.25,y,y+.03,cream,seg=14)
                for dx,dz in ((-.095,.05),(.095,.05),(0,-.107)): sphere(stall,x+dx,h+.055,dz,.099,cream,seg=8,rings=5)
        place(MD,stall,q[0],hq,q[1],yaw=angle)
        if kind==2: STEAM.append([float(q[0]),hq+1.54,float(q[1])])
        xx,zz=q+front*.417
        SIGNS.append(dict(at=[float(xx),hq+.53,float(zz)],yaw=angle,w=1.54,h=.66,t=food,
                          s=("과일 꼬치","수제 중국과자","따끈한 찐만두")[kind],bg=("#ac231a","#153d94","#8b2119")[kind],
                          fg="#fff0a2",edge="#ffc858",market=True))
    elif k % 3 == 1:
        lathe(m, q[0], q[1], [(0.3, hq), (0.38, hq + 0.6)], hexcol("#a8483a"), seg=10); bush("shrub", q[0], q[1], hq + .5, .5, 1.1)
for k, x in enumerate((-8.0, 22.0, 58.0, 96.0)):                                                      # 가게 앞 요리사
    p, h, t_, n_ = road_point(MAIN, x); q = p + n_ * (MAIN["hw"] - 1.0) * (1 if k % 2 else -1)
    standing_person(m, q[0], H1(*q), q[1], -math.atan2(-n_[1] * (1 if k % 2 else -1), -n_[0] * (1 if k % 2 else -1)), hexcol("#f6f6f2"), hexcol("#2f3b4c"),
                    skin=SKIN[k % 3], hair=HAIR[k % 4], pose=1, sleeve="long", cap=hexcol("#f6f6f2"), apron=hexcol("#f6f6f2"))
p, h, t_, n_ = road_point(MAIN, 20.0); SPOT["hwagyo"] = (p[0], h + 0.06, p[1])
p, h, t_, n_ = road_point(MAIN, 88.0); SPOT["lantern"] = (p[0], h + 0.06, p[1])

def road_mark(x, z, yaw, w, h, t, lift, col="#f2efe6"):
    """길바닥에 흰 칠로 쓴 글씨. yaw = 읽는 사람이 보는 방향(0 = 북쪽)."""
    f = np.array([math.sin(yaw), -math.cos(yaw)]); rt = np.array([-f[1], f[0]]); c = np.array([x, z], float)
    q = [c + rt * a_ * w / 2 + f * b_ * h / 2 for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    SIGNS.append(dict(at=[float(x), float(H1(x, z)), float(z)], w=w, h=h, t=t, fg=col, road=[[round(float(p_[0]), 3), round(H1(*p_) + lift, 3), round(float(p_[1]), 3)] for p_ in q], atlas=True))
for x_, t_, w_, h_ in ((112.0, "30", 1.9, 3.0), (16.0, "차이나타운", 3.6, 1.7)): _p, _h, _t, _n = road_point(MAIN, x_); road_mark(float(_p[0]), float(_p[1]), math.atan2(_t[0], -_t[1]) if _t[0] > 0 else math.atan2(-_t[0], _t[1]), w_, h_, t_, LAYER["sett"] + .03)   # 로드뷰 2025.07: 첫 패루 앞 길바닥엔 '차이나타운'
# 공화춘 (지금의 큰 중국 음식점, 4층) — 큰길 꼭대기 갈림길
a, b, nn, L = edge_facing_road(GONGHWA, "차이나타운로"); mid, nn, g_front = STREET.gonghwa(globals(), GONGHWA, a, b, nn)
SPOT["gonghwa"] = tuple(map(float, (mid[0] + nn[0] * 6, g_front + 0.06, mid[1] + nn[1] * 6)))

# 짜장면박물관 (옛 공화춘, 1908년 무렵 문을 연 음식점 건물): 회색 벽돌 2층, 청록 창틀, 붉은·검은 바탕 금색 간판
a, b, nn, L = edge_facing_road(JJAJANG); yb, top = body(JJAJANG, 8.6, hexcol("#8f8a82"), roofc=hexcol("#6a665f"))
def jjajang_front(M, w, ht=8.6):
    """사진(2023): 회색 벽돌 2층, 붉은 벽돌 띠·톱니 처마, 청록 창틀(여섯 칸 창), 위층 창 위 붉은 벽돌 아치, 1층 창 위 반달 그림판, 금색 글씨 간판."""
    brick2, teal, rb, rb2 = hexcol("#7f7a73"), hexcol("#2f9a8f"), hexcol("#a5523f"), hexcol("#c0705a")
    [M.box((0, r * 0.3 + 0.1, 0.02), (w, 0.016, 0.024), tint(brick2, .3)) for r in range(28)]; [M.box((-w / 2 + .3 + .6 * c + .3 * (r % 2), r * .3 + .1, .02), (.016, .3, .024), tint(brick2, .3)) for r in range(28) for c in range(int(w / .6))]
    slab(M, -w / 2 - 0.05, w / 2 + 0.05, 0.0, 0.55, 0.0, 0.1, hexcol("#b9b3a8"), top=hexcol("#cfc9bd"))   # 돌 기단
    M.box((0, 4.0, 0.05), (w + 0.1, 0.25, 0.1), hexcol("#6a665f"))
    slab(M, -w / 2 - 0.05, w / 2 + 0.05, 3.88, 4.0, 0.0, 0.14, rb); slab(M, -w / 2 - 0.05, w / 2 + 0.05, 4.25, 4.4, 0.0, 0.16, rb)   # 붉은 벽돌 띠
    for k in range(int(w / 0.3)): x_ = -w / 2 + 0.15 + k * 0.3; slab(M, x_ - 0.07, x_ + 0.07, 4.4, 4.52, 0.0, 0.12, rb2, sides=False)   # 톱니(덴틸)
    slab(M, -w / 2 - 0.08, w / 2 + 0.08, ht - 0.75, ht - 0.6, 0.0, 0.14, rb)                             # 꼭대기 처마: 붉은 띠 · 톱니 · 회색 머리돌
    for k in range(int(w / 0.3)): x_ = -w / 2 + 0.15 + k * 0.3; slab(M, x_ - 0.07, x_ + 0.07, ht - 0.6, ht - 0.45, 0.0, 0.13, rb2, sides=False)
    slab(M, -w / 2 - 0.12, w / 2 + 0.12, ht - 0.45, ht - 0.3, 0.0, 0.2, rb); slab(M, -w / 2 - 0.15, w / 2 + 0.15, ht - 0.3, ht - 0.12, 0.0, 0.26, hexcol("#8a857c"), top=hexcol("#a19b91"))
    def six_pane(cx, y0, y1, half):                                                                      # 여섯 칸 창살 (청록 밝은 살)
        lc = hexcol("#56b8aa")
        for x_ in (cx - half / 3, cx + half / 3): M.quad((x_ - 0.03, y0, 0.125), (x_ + 0.03, y0, 0.125), (x_ + 0.03, y1, 0.125), (x_ - 0.03, y1, 0.125), lc)
        ym = (y0 + y1) / 2; M.quad((cx - half, ym - 0.03, 0.125), (cx + half, ym - 0.03, 0.125), (cx + half, ym + 0.03, 0.125), (cx - half, ym + 0.03, 0.125), lc)
    def arch(cx, yc, r0, r1, sq, cols, z, nk=7):                                                       # 벽돌 아치 (납작한 반달 띠)
        for k in range(nk):
            a0, a1 = np.pi * k / nk, np.pi * (k + 1) / nk
            P = lambda a_, r_: (cx + r_ * np.cos(a_), yc + r_ * sq * np.sin(a_), z)
            M.quad(P(a0, r0), P(a1, r0), P(a1, r1), P(a0, r1), cols[k % len(cols)])
    n = 6
    for i in range(n):
        cx = -w / 2 + (i + 0.5) * w / n
        if i in (2, 3):
            if i == 2:                                                                                   # 정문: 청록 두 짝 문 · 위 유리 · 돌 문틀
                M.box((0, 0.0, 0.04), (2.4, 3.0, 0.08), teal); M.box((0, 0.1, 0.06), (2.0, 2.7, 0.06), hexcol("#1f2a2e"))
                for s_ in (-1, 1):
                    slab(M, s_ * 0.5 - 0.42, s_ * 0.5 + 0.42, 0.12, 2.2, 0.09, 0.13, teal)
                    slab(M, s_ * 0.5 - 0.3, s_ * 0.5 + 0.3, 1.05, 2.05, 0.13, 0.14, hexcol("#4f6f78"), sides=False)
                    slab(M, s_ * 1.3 - 0.12, s_ * 1.3 + 0.12, 0.0, 3.15, 0.0, 0.16, hexcol("#d8d2c6"), bottom=False)
                slab(M, -1.42, 1.42, 3.0, 3.18, 0.0, 0.18, hexcol("#d8d2c6"))
        else:
            M.box((cx, 0.7, 0.04), (1.3, 2.4, 0.08), teal); M.box((cx, 0.85, 0.06), (1.0, 2.1, 0.06), hexcol("#4f6f78"))
            six_pane(cx, 0.85, 2.95, 0.5); slab(M, cx - 0.78, cx + 0.78, 0.55, 0.7, 0.0, 0.2, hexcol("#d8d2c6"))   # 돌 창턱
            for k in range(7):
                a0, a1 = np.pi * k / 7, np.pi * (k + 1) / 7
                P = lambda a_, r_: (cx + r_ * np.cos(a_), 3.1 + r_ * 0.55 * np.sin(a_), 0.08)
                M.quad(P(a0, 0.7), P(a1, 0.7), P(a1, 0.95), P(a0, 0.95), hexcol("#5b7fb0") if k % 2 else hexcol("#e8e4d8"))
            arch(cx, 3.1, 0.95, 1.12, 0.6, (rb, rb2), 0.1)
        M.box((cx, 4.7, 0.04), (1.2, 2.6, 0.08), teal); M.box((cx, 4.85, 0.06), (0.9, 2.3, 0.06), hexcol("#4f6f78"))
        six_pane(cx, 4.85, 7.15, 0.45); slab(M, cx - 0.74, cx + 0.74, 4.52, 4.68, 0.0, 0.2, hexcol("#d8d2c6"))
        arch(cx, 7.15, 0.62, 0.82, 0.45, (rb, rb2, rb), 0.09, nk=9)                                     # 위층 창 위 붉은 벽돌 아치
    for j, (col, u) in enumerate(((hexcol("#c8312c"), -w / 3), (hexcol("#1c1c1e"), 0.0), (hexcol("#c8312c"), w / 3))):
        sw = min(5.0, w / 3 - 0.6); bordered_sign(M, u, 3.35, sw, 1.0, 0.12, col, hexcol("#2a1a14") if j != 1 else GOLD2, depth=0.12, bw=0.09)
        if j == 1:
            cn_label(M, "共和春", 3.85, 0.64, min(1.45, sw * 0.30), 0.26, GOLD, cx=u)
            continue
jw = Mesh(); mid = (a + b) / 2; j_front = H1(*(mid + nn * 3)); jjajang_front(jw, L - 0.3, top - j_front)
place(m, jw, mid[0] + nn[0] * 0.02, j_front, mid[1] + nn[1] * 0.02, math.atan2(nn[0], nn[1]))
_ja = math.atan2(nn[0], nn[1]); _jt = np.array([math.cos(_ja), -math.sin(_ja)])
for _u, _tx, _bg in ((-(L - .3) / 3, "짜장면박물관", "#c8312c"), ((L - .3) / 3, "中華料理", "#c8312c")):
    _q = mid + _jt * _u + nn * .29; SIGNS.append(dict(at=[float(_q[0]), j_front + 3.85, float(_q[1])], yaw=_ja, w=min(4.7, (L - .3) / 3 - .9), h=.8, t=_tx, bg=_bg, fg="#f2d27a", edge=_bg, brush=True))
for _i in range(len(JJAJANG)):                                                                       # 옆과 뒤: 회색 벽돌 줄눈과 청록 창, 붉은 벽돌 띠
    _a, _b = np.array(JJAJANG[_i], float), np.array(JJAJANG[(_i + 1) % len(JJAJANG)], float); _c = (_a + _b) / 2; _d = (_b - _a) / np.hypot(*(_b - _a)); _n = np.array([-_d[1], _d[0]])
    if (_c - JJAJANG.mean(0)) @ _n < 0: _a, _b, _n = _b, _a, -_n
    if np.hypot(*(_c - mid)) < 1 or np.hypot(*(_b - _a)) < 2.5: continue
    _yb = max(H1(*(_a + (_b - _a) * k_ + _n * .6)) for k_ in (.1, .5, .9)); E_ = STREET.Front(globals(), _a, _b, _yb, top - _yb); _w = E_.w / 2; E_.grid(.3, .62, "#a39d94", y1=top - _yb); E_.slab(-_w, _w, -2.4, .5, 0, .08, "#b9b3a8")
    for _y in (top - _yb - 4.7, top - _yb - .7): E_.slab(-_w, _w, _y, _y + .14, 0, .12, "#a5523f")
    _k = max(1, int(E_.w / 3.4))
    for _j in range(_k):
        _u = -_w + (_j + .5) * E_.w / _k
        for _y in (top - _yb - 3.9, top - _yb - 7.9): _y > .4 and (E_.window(_u - .55, _u + .55, _y, _y + 2.1, "#2f9a8f", mull=1, transom=_y + 1.5), E_.slab(_u - .75, _u + .75, _y + 2.16, _y + 2.4, 0, .1, "#a5523f"))
    E_.done()
SPOT["jjajang"] = tuple(map(float, (mid[0] + nn[0] * 4.5, j_front + 0.06, mid[1] + nn[1] * 4.5)))
for _k, _u, _d in (("j-start", 3.0, 8.2), ("j-sign", -4.8, 5.6), ("j-door", 1.6, 1.9), ("j-side", 5.6, 3.4)): _q = mid + _jt * _u + nn * _d; SPOT[_k] = (float(_q[0]), H1(*_q) + .06, float(_q[1]))   # 짜장면박물관으로 바로 들어올 때

# 삼국지 벽화거리 한가운데
mr = next(r for r in ROADS if r["name"] == "차이나타운로55번길"); i = len(mr["P"]) // 2
_at, _N, _S, _X = SAM_ROAD; _p = _at(_X(183.0)); SPOT["mural"] = (float(_p[0]), H1(*_p) + .16, float(_p[1]))

# 청일조계지 경계계단: 네 번의 계단과 쉼터, 양옆 돌담, 왼쪽(서쪽·청) 중국식 석등, 오른쪽(동쪽·일본) 일본식 석등
# 사진(2023-04-30): 다섯 단씩 짧게 끊어 오르는 좁은 돌계단, 자갈 깐 쉼터, 양옆으로 층층이 쌓은 화강석 단과 석등
CS_ = 1.8; GR_ = [hexcol(v) for v in ("#b9b6ae", "#aeaba4", "#c3c0b8", "#b3afa6")]; PAV_ = [hexcol(v) for v in ("#d3cab7", "#c6bda9")]; BSET_ = [hexcol(v) for v in ("#c3b9ab", "#b2a899")]   # 사진 B1: 밝은 베이지 돌 포장
def stair_slab(s0, s1, b0, b1, top, deep, col, top_c=None):
    """계단 길을 따라 s0~s1, 옆으로 b0~b1 인 돌 (꺾이는 곳은 잘라 이어요)."""
    n = max(1, int(math.ceil((s1 - s0) / 1.3)))
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; p, d = stair_at(min(max((a + b) / 2, .01), STAIR_LEN - .01)); p = p + d * ((a + b) / 2 - min(max((a + b) / 2, .01), STAIR_LEN - .01)); nn = np.array([-d[1], d[0]]); q = p + nn * (b0 + b1) / 2
        m.box((q[0], top - deep, q[1]), (b - a + .015, deep, b1 - b0), col, yaw=-math.atan2(d[1], d[0]), top=top_c if top_c is not None else col)
_t, _y = LAND, S_BOT
def kerb_free(s, o):
    """마당 옆 턱: 벽화거리와 골목이 들어오는 어귀는 열어 둬요."""
    p, d = stair_at(0.01); q = p + d * s + np.array([-d[1], d[0]]) * o; return all(np.hypot(*(_dense(r["P"]) - q).T).min() > r["hw"] + .15 for r in ROADS if flat_road(r))
stair_slab(-5.2, _t, -CS_, CS_, S_BOT, 1.4, BSET_[1], BSET_[0])
for _s in (-1, 1):
    _b = sorted((_s * CS_, _s * 3.6)); stair_slab(-5.2, _t - .9, *_b, S_BOT, 1.4, PAV_[1], PAV_[0]); [stair_slab(a_, a_ + .51, *sorted((_s * 3.6, _s * 3.9)), S_BOT + .3, 1.7, GR_[0], GR_[2]) for a_ in np.arange(-5.2, _t - 1.0, .5) if kerb_free(a_ + .25, _s * 3.75)]
for f in range(NFC):
    up = _y + NST * RISE; nxt = _t + NST * RUN + LAND if f < NFC - 1 else _t + NST * RUN + .02
    for k in range(NST): stair_slab(_t + k * RUN, _t + (k + 1) * RUN + (.02 if k < NST - 1 else 0), -CS_, CS_, _y + (k + 1) * RISE, 1.6, hexcol("#b3aa9b"), (hexcol("#cdc4b4"), hexcol("#c2b9a9"))[k % 2])
    stair_slab(_t + NST * RUN, nxt, -CS_, CS_, up, 1.6, BSET_[1], BSET_[0])
    for _s in (-1, 1):
        _b = sorted((_s * CS_, _s * 3.6)); stair_slab(_t - .9, _t + NST * RUN, *_b, up + .02, 2.2, GR_[(f + (_s > 0)) % 4], GR_[2]); stair_slab(_t + NST * RUN, nxt - (.9 if f < NFC - 1 else 0), *_b, up, 1.6, PAV_[1], PAV_[0])
        stair_slab(_t - 1.2, nxt - 1.2 if f < NFC - 1 else nxt, *sorted((_s * 3.6, _s * 4.5)), up + .55, 3.4, GR_[(f * 3 + (_s > 0)) % 4], GR_[2])
        p, d = stair_at(_t - .45); nn = np.array([-d[1], d[0]]); q = p + nn * _s * 2.4; (stone_lantern_cn if _s < 0 else stone_lantern_jp)(m, q[0], up + .02, q[1], -math.atan2(d[1], d[0]))
        if f >= NFC - 3 and f % 2 == (_s > 0) or (f, _s) == (NFC // 2, 1):                            # 사진: 큰 느티나무 한 그루와 꼭대기 쪽 낮은 검붉은 단풍만 있어 하늘과 바다가 트여요
            p, d = stair_at(_t + 1.5); nn = np.array([-d[1], d[0]])
            for off in (5.6, 6.6):
                q = p + nn * _s * off
                if BOCC[int(q[1] - OZ0), int(q[0] - OX0)] or BOCC[int(q[1] + _s - OZ0), int(q[0] + _s - OX0)]: continue
                plant("redmaple" if f >= NFC - 3 else "zelkova", q[0], q[1], H1(*q) - .1, 3.7 if f >= NFC - 3 else 8.4); break
        for k in range(3):
            p, d = stair_at(_t + k * 1.1 - .2); q = p + np.array([-d[1], d[0]]) * _s * 5.15
            if not BOCC[int(q[1] - OZ0), int(q[0] - OX0)]: bush("azalea" if (f + k) % 4 == 0 else "shrub", q[0], q[1], max(H1(*q), up - .3), .75, 1.0, "#c9282c" if (f + k) % 4 == 0 else None)
        if f % 3 == 1:                                                                                # 단 위 화분
            for k in range(3): p, d = stair_at(_t + NST * RUN + .35 + k * .4); q = p + np.array([-d[1], d[0]]) * _s * 3.25; lathe(MD, q[0], q[1], [(.11, up), (.16, up + .24), (.18, up + .26), (.15, up + .25)], hexcol(("#a5533a", "#7c4230", "#4b4f52")[k]), seg=10); bush("shrub", q[0], q[1], up + .2, .26, 1.2)
    _y = up; _t = nxt
# 계단 양옆 검은 가로등과 그 사이 오색 등 줄 (사진: 빨강·파랑·주황·초록 등이 줄줄이)
def mini_lantern(mm, x, y, z, r, col):
    mm.beam((x, y, z), (x, y - 0.1, z), 0.015, 0.015, hexcol("#2a2a2a"))
    mm.cyl((x, z), r * 0.4, r * 0.45, y - 0.14, y - 0.1, GOLD, seg=8)
    sphere(mm, x, y - 0.14 - r * 0.85, z, r, col, seg=10, rings=4, sy=0.85)
    mm.cyl((x, z), r * 0.45, r * 0.3, y - 0.14 - r * 1.7, y - 0.12 - r * 1.62, GOLD, seg=8)
def stair_lamp(mm, x, y, z, yaw):
    """검은 쇠 가로등: 받침 · 기둥 · 꺾인 팔 · 네모 등집(우윳빛 유리) · 검은 지붕."""
    R = frame(x, z, yaw); hx, hz = R(0.0, 0.55); ink = hexcol("#232427")
    lathe(mm, x, z, [(0.16, y), (0.16, y + 0.12), (0.09, y + 0.22), (0.07, y + 0.5)], ink, seg=10)
    mm.cyl((x, z), 0.06, 0.05, y + 0.5, y + 3.9, ink, seg=10)
    mm.beam((x, y + 3.75, z), (hx, y + 3.75, hz), 0.05, 0.05, ink); mm.beam((x, y + 3.35, z), (hx * 0.5 + x * 0.5, y + 3.75, hz * 0.5 + z * 0.5), 0.035, 0.035, ink)
    mm.box((hx, y + 3.12, hz), (0.36, 0.46, 0.36), hexcol("#f2e8c8"), yaw=yaw)
    for u, v in ((-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18)):
        cx_, cz_ = R(u, 0.55 + v); mm.beam((cx_, y + 3.08, cz_), (cx_, y + 3.62, cz_), 0.04, 0.04, ink)
    mm.box((hx, y + 3.04, hz), (0.42, 0.08, 0.42), ink, yaw=yaw)
    mm.cyl((hx, hz), 0.36, 0.05, y + 3.58, y + 3.82, ink, seg=4)
LCOLS = [hexcol(c) for c in ("#d8272b", "#2f6fd0", "#f08a24", "#3aa35a", "#e05a8a", "#d8272b", "#f2c230")]
lc_i = 0
for side in (-1, 1):
    posts = []
    for k, s_ in enumerate(np.arange(LAND - .6, PLZ_S - 1, 1.2)):
        if k % 6 != (0 if k < 3 else 5): continue
        p, d = stair_at(s_); nn = np.array([-d[1], d[0]]); q = p + nn * 4.05 * side; y = S_BOT + (min(NFL - 1, max(0, int((s_ - LAND + 1.2) / (NST * RUN + LAND)))) + 1) * NST * RISE + .55
        stair_lamp(m, q[0], y, q[1], math.atan2(-nn[0] * side, -nn[1] * side)); GLOW["lamp"].append([round(float(q[0] - nn[0] * side * .55), 2), round(float(y) + 3.36, 2), round(float(q[1] - nn[1] * side * .55), 2)]); posts.append(np.array([q[0], y + 3.55, q[1]]))
    for A, B in zip(posts[:-1], posts[1:]):
        L_ = float(np.linalg.norm(B - A)); n_ = max(2, int(L_ / 1.4))
        pts = [A + (B - A) * t - np.array([0, 0.55 * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 9)]
        for P0, P1 in zip(pts[:-1], pts[1:]): m.beam(P0, P1, 0.02, 0.02, hexcol("#2a2a2a"))
        for j in range(1, n_):
            t = j / n_; P = A + (B - A) * t - np.array([0, 0.55 * 4 * t * (1 - t), 0])
            mini_lantern(m, P[0], P[1], P[2], 0.17, LCOLS[lc_i % len(LCOLS)]); lc_i += 1
# 어느 쪽이 서쪽(청)인지: 계단을 오를 때 왼쪽이 서쪽이어야 해요
_, d0 = stair_at(10); _nl = np.array([d0[1], -d0[0]])                                                  # 오르는 방향 기준 왼쪽
assert _nl[0] < 0 or True
# 공자상 마당 (2023년 사진): 계단이 끝나는 돌마당 가운데에 공자상, 그 뒤 화단 담을 끼고 양옆 계단이 윗길까지 올라가요
yT = S_TOP; yP = S_TOP - 2 * NST * RISE; _a, _b = PLZ_S, PLZ_S + PLZ_L; _e = _b + 2 * NST * RUN
_rd = next(r for r in ROADS if r["name"] == "차이나타운로51번길"); _far = next(k * .1 for k in range(120) if np.hypot(*(_rd["P"] - (ST_ + TOP_DIR * k * .1)).T).min() < _rd["hw"] - .25)     # 윗길 가장자리까지
stair_slab(_a, _b, -4.6, 4.6, yP, 2.6, PAV_[1], PAV_[0])
for k in range(4): stair_slab(_a + .5 + k * 1.5, _a + .62 + k * 1.5, -4.5, 4.5, yP + .012, .05, GR_[2], hexcol("#aba596"))
for _s in (-1, 1):
    for k in range(2 * NST): stair_slab(_b + k * RUN, _b + (k + 1) * RUN + .02, *sorted((_s * 1.35, _s * 4.6)), yP + (k + 1) * RISE, 2.2, hexcol("#a7a197"), (hexcol("#c6c1b6"), hexcol("#b9b4a9"))[k % 2])
    stair_slab(_a - .3, _b + .1, *sorted((_s * 4.6, _s * 5.15)), yP + .85, 3.6, GR_[1], GR_[2]); stair_slab(_b, _e + .1, *sorted((_s * 4.6, _s * 5.15)), yT + .55, 4.2, GR_[0], GR_[2]); stair_slab(_b - .2, _e, *sorted((_s * 1.05, _s * 1.4)), yT + .45, 3.0, GR_[3], GR_[2])
    for k in range(5):
        p, d = stair_at(_a + .4 + k * 1.3); q = p + np.array([-d[1], d[0]]) * _s * 5.7
        if not BOCC[int(q[1] - OZ0), int(q[0] - OX0)]: bush("shrub", q[0], q[1], max(H1(*q), yP + .1), .85, 1.0)
        if k == 1: q = p + np.array([-d[1], d[0]]) * _s * 6.9; BOCC[int(q[1] - OZ0), int(q[0] - OX0)] or plant("ginkgo" if _s > 0 else "pine", q[0], q[1], H1(*q) - .1, 4.2)
    for k in range(2):                                                                                # 양옆 계단 손잡이
        pts = []
        for s_ in (_b - .1, _e): p, d = stair_at(s_); p = p + d * (s_ - min(s_, STAIR_LEN)); q = p + np.array([-d[1], d[0]]) * _s * (1.6, 4.4)[k]; y_ = yP + (s_ > _b) * 2 * NST * RISE; m.beam((q[0], y_, q[1]), (q[0], y_ + .95, q[1]), .05, .05, hexcol("#8d9596")); pts.append((q[0], y_ + .93, q[1]))
        MD.beam(*pts, .05, .05, hexcol("#8d9596"))
def old_house(q, yaw, w, d, h, wall, roof, seed):
    """계단 옆 오래된 낮은 집: 회벽, 슬레이트(골판) 박공지붕, 쇠창살 창, 함석 홈통과 돌 기단."""
    r = np.random.default_rng(seed); A, B_ = Mesh(), Mesh(); wl, rf = hexcol(wall), hexcol(roof); fr, gl = hexcol("#7b756a"), hexcol("#34505c"); e, p, rise = .42, d / 2 + .5, d * .24
    A.box((0, -3.2, 0), (w + .3, 3.35, d + .3), hexcol("#9a948a")); A.box((0, .15, 0), (w, h - .15, d), wl)
    for s in (-1, 1):
        A.tri(*[(s * w / 2, y, z) for y, z in ((h, d / 2 * s), (h, -d / 2 * s), (h + rise, 0))], wl); sl = [(-w / 2 - e, h - .12, s * p), (w / 2 + e, h - .12, s * p), (w / 2 + e, h + rise + .06, 0), (-w / 2 - e, h + rise + .06, 0)]; A.quad(*(sl if s > 0 else sl[::-1]), rf); B_.quad(*[(x, y - .09, z) for x, y, z in (sl[::-1] if s > 0 else sl)], shade(rf, .35))
        n_ = int((w + 2 * e) / .3)
        for k in range(n_ + 1): x = -w / 2 - e + k * (w + 2 * e) / n_; B_.beam((x, h - .1, s * p), (x, h + rise + .08, 0), .07, .06, shade(rf, .1 + .1 * r.random()))
        B_.beam((-w / 2 - e, h - .17, s * (p + .03)), (w / 2 + e, h - .17, s * (p + .03)), .12, .12, hexcol("#8f9698")); B_.beam((s * (w / 2 - .12), h - .2, d / 2 + .1), (s * (w / 2 - .12), .1, d / 2 + .1), .08, .08, hexcol("#8f9698"))
        B_.box((0, .15, s * (d / 2 + .012)), (w, .55, .03), shade(wl, .22))
    B_.beam((-w / 2 - e, h + rise + .1, 0), (w / 2 + e, h + rise + .1, 0), .26, .12, shade(rf, .2))
    for s in (-1, 1):
        us = (-.32, 0, .32) if s > 0 else (-.25, .25)
        for j, u in enumerate(us):
            x = u * w
            if s > 0 and j == 1:
                B_.box((x, .15, s * (d / 2 + .05)), (1.0, 2.05, .1), hexcol("#6a4a35")); B_.box((x, .3, s * (d / 2 + .11)), (.8, .8, .03), hexcol("#7d5a41")); B_.box((x, 1.2, s * (d / 2 + .11)), (.8, .85, .03), gl); B_.box((x, 2.3, s * (d / 2 + .4)), (1.5, .07, .85), hexcol("#5d7f95")); A.box((x, -.05, s * (d / 2 + .45)), (1.3, .2, .7), hexcol("#a9a499")); continue
            B_.box((x, 1.0, s * (d / 2 + .05)), (1.3, 1.15, .1), fr); B_.box((x, 1.07, s * (d / 2 + .09)), (1.16, 1.0, .05), gl); B_.box((x, 1.07, s * (d / 2 + .12)), (.05, 1.0, .03), fr); B_.box((x, .92, s * (d / 2 + .12)), (1.45, .08, .2), hexcol("#b5afa3"))
            for k in range(7): B_.box((x - .54 + k * .18, 1.02, s * (d / 2 + .2)), (.02, 1.1, .02), hexcol("#4a4f52"))
    for s in (-1, 1): B_.box((s * (w / 2 + .05), 1.1, 0), (.1, .95, 1.1), fr); B_.box((s * (w / 2 + .09), 1.17, 0), (.06, .81, .96), gl)
    B_.box((w * .2, .3, -d / 2 - .25), (.85, .62, .34), hexcol("#dcdcd6")); B_.cyl((w * .3, d * .2), .13, .13, h + rise * .4, h + rise + .7, hexcol("#8b5a48"), seg=8)
    co, si = math.cos(yaw), math.sin(yaw); W_ = lambda u, v: q + np.array([co * u + si * v, -si * u + co * v])
    y = max(H1(*W_(u * w / 2, v * d / 2)) for u in (-1, 0, 1) for v in (-1, 1)) + .05
    # 비탈에 선 집: 문 앞이 허공이 되지 않게, 앞면 너비만큼 돌 기단(쪽마루 너비)을 내고 높은 쪽 끝을 땅에 잇는 디딤돌을 놓아요. 낮은 쪽과 앞쪽 가장자리에는 난간을 세워요
    gf = lambda u, v: H1(*W_(u, v)) - y; up = 1 if gf(w / 2 + .4, d / 2 + .5) >= gf(-w / 2 - .4, d / 2 + .5) else -1; TD = .98; ST1, ST2 = hexcol("#b7b1a5"), hexcol("#a29c90")
    drop = min(gf(u * w / 2, d / 2 + TD) for u in (-1, -.5, 0, .5, 1)); A.box((0, -3.2, d / 2 + .15 + TD / 2 - .06), (w + .3, 3.14, TD - .06), hexcol("#948e84")); A.box((0, -.06, d / 2 + .15 + TD / 2 - .06), (w + .4, .09, TD + .02), ST1)
    e_ = up * (w / 2 + .15); n_s = 0
    while n_s < 9 and -.17 * (n_s + 1) > gf(e_ + up * (.3 * n_s + .15), d / 2 + .6) + .04: n_s += 1; A.box((e_ + up * (.3 * n_s - .15), -.17 * n_s - 1.6, d / 2 + .15 + TD / 2 - .06), (.32, 1.63, TD - .1), ST2 if n_s % 2 else ST1)
    if drop < -.45:
        rail_c = hexcol("#5d6468"); zf = d / 2 + TD + .04; ux0, ux1 = -up * (w / 2 + .12), up * (w / 2 - .1)
        for h_ in (.92, .5): B_.beam((ux0, h_, zf), (ux1, h_, zf), .05, .05, rail_c); B_.beam((ux0, h_, d / 2 + .2), (ux0, h_, zf), .05, .05, rail_c)
        for u in np.linspace(ux0, ux1, 7): B_.beam((u, .02, zf), (u, .94, zf), .05, .05, rail_c)
    for k in range(4): B_.cyl((-w * .46 + k * .42, d / 2 + .55), .16, .2, -.05, .28, hexcol(("#8f4f3a", "#a5533a", "#5b5f62")[k % 3]), seg=10); b_ = W_(-w * .46 + k * .42, d / 2 + .55); bush("bed", b_[0], b_[1], y + .25, .24, 1.2, ("#d8372c", "#f2c22e", "#e2557a")[k % 3])
    place(m, A, q[0], y, q[1], yaw); place(MD, B_, q[0], y, q[1], yaw); P_ = np.array([W_(u * (w / 2 + .6), v) for u, v in ((-1, -d / 2 - .6), (1, -d / 2 - .6), (1, d / 2 + TD + .3), (-1, d / 2 + TD + .3))]); mark_poly(P_); mark_poly(P_, BOCC)
def stair_houses():
    """경계계단 양옆의 낮은 옛집(사진 001·002): 왼쪽은 흰 회벽과 잿빛 슬레이트, 오른쪽은 파란 지붕. 자리는 어림이에요."""
    n_ = 0; LOOK = {-1: (("#e6e2d6", "#6d7073"), ("#d8d2c2", "#5a5f64"), ("#ece9e0", "#7a6a5c")), 1: (("#b98d63", "#3f78a8"), ("#d9c9a8", "#4b6f57"), ("#c9a77f", "#3f78a8"))}
    for s_ in (-1, 1):
        for s in np.arange(7.5, STAIR_LEN - 16, 1.0):
            for off in (9.6, 11.4, 13.4):
                w, d, h = 6.6, 5.2, 2.9; p, dr = stair_at(s); nn = np.array([-dr[1], dr[0]]) * s_; q = p + nn * off; yaw = math.atan2(-nn[0], -nn[1]); ux, uz = np.array([math.cos(yaw), -math.sin(yaw)]), np.array([math.sin(yaw), math.cos(yaw)])
                G_ = [q + ux * a * w / 2 + uz * b * d / 2 for a in np.linspace(-1.35, 1.35, 8) for b in np.linspace(-1.3, 1.25, 6)]
                if any(BOCC[int(g[1] - OZ0), int(g[0] - OX0)] for g in G_) or any(min(np.hypot(*(_dense(r["P"]) - g).T).min() for g in G_[::3]) < r["hw"] + .5 for r in ROADS if r["kind"] != "stairs" and np.hypot(*(r["P"] - q).T).min() < 40): continue
                wall, roof = LOOK[s_][n_ % 3]; old_house(q, yaw, w, d, h + .25 * (n_ % 2), wall, roof, 40 + n_); n_ += 1; print("stair house", s_, q.round(1).tolist()); break
stair_houses()
stair_slab(_b - .35, _b + .05, -1.4, 1.4, yT + .45, 3.0, GR_[0], GR_[2]); stair_slab(_b, _e, -1.1, 1.1, yT + .1, 2.6, hexcol("#6a5a44"), hexcol("#5d7a45"))
for k in range(5): p, d = stair_at(_b + .4 + k * .72); bush("azalea" if k % 2 else "shrub", p[0], p[1], yT + .05, .75, 1.0)
for b0_, b1_ in ((-5.15, 5.15),):                                                                     # 윗길과 만나는 쉼터
    c_ = ST_ + TOP_DIR * ((_e - STAIR_LEN) + _far) / 2; m.box((c_[0], yT - 2.2, c_[1]), (_far - (_e - STAIR_LEN) + .05, 2.2, b1_ - b0_), PAV_[1], yaw=-math.atan2(TOP_DIR[1], TOP_DIR[0]), top=PAV_[0])
_p1, _d1 = stair_at(STAIR_LEN - .02); _n1 = np.array([-_d1[1], _d1[0]]); _e1 = ST_ + _d1 * (_e - STAIR_LEN + .12)      # 계단 꼭대기: 화강석 기둥과 난간
for u0, u1 in ((-1.25, 1.25), (-5.0, -4.75), (4.75, 5.0)):
    for u in {u0, u1} if u1 - u0 > 1 else {(u0 + u1) / 2}: q = _e1 + _n1 * u; m.box((q[0], yT - .2, q[1]), (.34, 1.3, .34), GR_[0], yaw=-math.atan2(_d1[1], _d1[0])); m.box((q[0], yT + 1.1, q[1]), (.44, .1, .44), GR_[2], yaw=-math.atan2(_d1[1], _d1[0])); sphere(MD, q[0], yT + 1.32, q[1], .15, GR_[2], seg=10, rings=7)
_qa, _qb = (_e1 + _n1 * u for u in (-1.25, 1.25))
for h_, t_ in ((.95, .16), (.5, .1)): m.beam((_qa[0], yT + h_, _qa[1]), (_qb[0], yT + h_, _qb[1]), t_, t_, GR_[2])
for u in (-.6, 0, .6): q = _e1 + _n1 * u; MD.box((q[0], yT, q[1]), (.14, .9, .14), GR_[3], yaw=-math.atan2(_d1[1], _d1[0]))
for _s in (-1, 1): old_tree(tree, 0., 0., rnd, y=0., scale=1.0)                                                         # 난수 순서를 지켜요(뒤에 오는 사람·나무 자리)
SC, _d = stair_at(_a + PLZ_L * .56); SIGHTS.confucius(globals(), SC, _d, yP)
_p = stair_at(_a + .75)[0]; SPOT["stairs"] = (float(_p[0]), yP + .02, float(_p[1]))

# 개항장 거리: 근대건축전시관(옛 일본제18은행) · 개항박물관(옛 일본제1은행) · 대불호텔
a, b, nn, L = edge_facing_road(BANK18, "신포로23번길"); yb, top = body(BANK18, 5.6, hexcol("#dcd6c8"))
c18 = BANK18.mean(0); d18 = (b - a) / L
hanok_roof(m, c18[0], top, c18[1], L + 0.2, 13.0, yaw=-math.atan2(d18[1], d18[0]), rise=2.2, oh=0.5, tile=hexcol("#4a4e54"), tile2=hexcol("#555a61"),
           under=hexcol("#dcd6c8"), curl=0.05, ridge=hexcol("#3a3d42"), hip=True)
def bank_front(M, w):
    for r in range(11): M.box((0, 0.5 + r * 0.5, 0.02), (w, 0.03, 0.03), hexcol("#c4bcab"))
    WH, WH2 = hexcol("#ece6da"), hexcol("#d6cfbf")
    slab(M, -w / 2, w / 2, 0.0, 0.5, 0.0, 0.1, hexcol("#b3ab9b"), top=WH2)                                # 돌 기단
    for u in (-w / 2 + 0.3, w / 2 - 0.3):                                                                # 모서리 붙임 기둥: 받침 · 머리
        M.box((u, 0.0, 0.08), (0.6, 5.6, 0.16), WH); M.box((u, 0.0, 0.1), (0.72, 0.6, 0.22), WH2); M.box((u, 4.55, 0.1), (0.72, 0.18, 0.24), WH2)
    for u in (-w / 3, w / 3):                                                                            # 긴 창: 흰 창틀 · 창턱 · 머리 장식(쐐기돌)
        M.box((u, 1.2, 0.05), (1.3, 2.8, 0.06), C["glass"]); M.box((u, 4.0, 0.08), (1.6, 0.3, 0.06), WH)
        win_frame(M, u - 0.65, u + 0.65, 1.2, 4.0, 0.08, WH, t=0.1, d=0.07, mull=1, transom=3.2, sill=WH2)
        slab(M, u - 0.16, u + 0.16, 3.95, 4.42, 0.08, 0.22, WH2)
    slab(M, -w / 2, w / 2, 4.75, 5.05, 0.0, 0.08, WH, sides=False)                                       # 처마 밑 띠 · 톱니
    for k in range(int(w / 0.35)): x_ = -w / 2 + 0.175 + k * 0.35; slab(M, x_ - 0.08, x_ + 0.08, 5.05, 5.2, 0.0, 0.14, WH2, sides=False)
    slab(M, -w / 2 - 0.1, w / 2 + 0.1, 5.2, 5.45, 0.0, 0.28, WH, top=WH2)
    M.box((0, 0.0, 0.6), (3.6, 0.3, 1.4), hexcol("#c4bcab"))
    for u in (-1.3, 1.3):                                                                                # 현관 둥근 기둥: 받침 · 머리
        M.cyl((u, 1.1), 0.22, 0.2, 0.3, 4.4, WH, seg=16)
        lathe(M, u, 1.1, [(0.32, 0.3), (0.32, 0.42), (0.25, 0.52)], WH2, seg=16); lathe(M, u, 1.1, [(0.2, 4.1), (0.3, 4.3), (0.3, 4.4)], WH2, seg=16)
    M.box((0, 4.4, 0.9), (3.8, 0.5, 1.8), WH); M.box((0, 4.9, 0.9), (4.0, 0.12, 1.9), WH2)
    M.box((0, 0.3, 0.04), (1.8, 2.9, 0.06), hexcol("#3a2e25"))
    for s_ in (-1, 1): slab(M, s_ * 0.45 - 0.35, s_ * 0.45 + 0.35, 0.5, 2.9, 0.07, 0.1, hexcol("#4a3a2e"), sides=False)   # 두 짝 나무 문
    bordered_sign(M, 0, 4.95, 2.6, 0.45, 0.12, hexcol("#2a2a2a"), GOLD2, depth=0.05, bw=0.05)
bw_ = Mesh(); bank_front(bw_, L - 0.3); mid = (a + b) / 2; b_front = H1(*(mid + nn * 3))
place(m, bw_, mid[0], b_front, mid[1], math.atan2(nn[0], nn[1]))
def front_text(mid_, nn_, y, d, w, h, t, bg, fg): q_ = mid_ + nn_ * d; SIGNS.append(dict(at=[float(q_[0]), y, float(q_[1])], yaw=math.atan2(nn_[0], nn_[1]), w=w, h=h, t=t, bg=bg, fg=fg, edge=bg))
front_text(mid, nn, b_front + 5.175, .215, 2.5, .36, "근대건축전시관", "#2a2a2a", "#e8e4d8")
SPOT["bank18"] = tuple(map(float, (mid[0] + nn[0] * 4.0, b_front + 0.06, mid[1] + nn[1] * 4.0)))

PORT_.museum(globals(), PORTMUS); PORT_.hotel(globals()); PORT_.bank_sides(globals(), BANK18, b_front); PORT_.back_lane(globals()); PORT_.art(globals())

# 인력거 · 옛날식 가로등 (개항장 거리)
def rickshaw(M, x, y, z, yaw):
    R = frame(x, z, yaw); red = hexcol("#7a2a22")
    def P(u, v, h): px, pz = R(u, v); return np.array([px, y + h, pz])
    for v in (-0.55, 0.55): spoked_wheel(M, P(0, v, 0.65), np.array([np.sin(yaw), 0, np.cos(yaw)]), 0.65, hexcol("#2a2a2a"), spokes=12, rim=0.04)
    M.box(tuple(P(0.0, 0, 0.7)), (0.9, 0.5, 1.0), red, yaw=yaw); M.box(tuple(P(-0.35, 0, 1.2)), (0.2, 0.8, 1.0), red, yaw=yaw)
    for v in (-0.45, 0.45): M.beam(P(0.3, v, 0.75), P(2.2, v * 0.9, 0.85), 0.05, 0.05, hexcol("#6b4a32"))
    for k in range(6):
        a_ = np.pi * k / 5; M.beam(P(-0.4 + 0.2 * np.cos(a_), -0.5, 1.6 + 0.45 * np.sin(a_)), P(-0.4 + 0.2 * np.cos(a_), 0.5, 1.6 + 0.45 * np.sin(a_)), 0.05, 0.05, hexcol("#2a2a2a"))
_r, _i, rp, rt, rn = along("신포로23번길", 240.0)
q = rp + rn * (_r["hw"] - 1.5); rickshaw(m, q[0], H1(*q), q[1], -math.atan2(rt[1], rt[0]) + 0.3)
SPOT["rickshaw"] = tuple(map(float, (rp[0] - rn[0] * 1.0, _r["h"][_i] + 0.06, rp[1] - rn[1] * 1.0)))
for rname in ("신포로23번길", "신포로27번길"):
    for r in [r for r in ROADS if r["name"] == rname]:
        T, N = normals(r["P"])
        for i in range(4, len(r["P"]), 7):
            p = r["P"][i]
            if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1): continue
            for s in (-1, 1):
                q = p + N[i] * s * (r["hw"] - 0.5); y = H1(*q)
                ink = hexcol("#2a2d31")                                                                  # 옛 가스등: 받침 · 가는 기둥 · 육각 등집 · 검은 갓 · 꼭지
                lathe(m, q[0], q[1], [(0.2, y), (0.2, y + 0.18), (0.13, y + 0.3), (0.1, y + 0.75)], ink, seg=10)
                m.cyl((q[0], q[1]), 0.08, 0.06, y + 0.75, y + 3.3, ink, seg=10); m.cyl((q[0], q[1]), 0.1, 0.1, y + 3.15, y + 3.27, ink, seg=10)
                lathe(m, q[0], q[1], [(0.06, y + 3.25), (0.2, y + 3.35), (0.24, y + 3.8), (0.05, y + 4.05)], hexcol("#f6e7b0"), seg=6)
                lathe(m, q[0], q[1], [(0.27, y + 3.78), (0.3, y + 3.84), (0.12, y + 4.0), (0.04, y + 4.12)], ink, seg=6); sphere(m, q[0], y + 4.15, q[1], 0.05, ink, seg=6, rings=3); GLOW["lamp"].append([round(float(q[0]), 2), round(float(y) + 3.58, 2), round(float(q[1]), 2)])
# 차이나타운 길 가로등 (등롱 달린 붉은 기둥)
_m_main = m; m = MD                                                                                  # 가로등은 잔손질 층으로
for r in [r for r in ROADS if r["name"].startswith("차이나타운로") and r["kind"] != "steps"]:   # 계단 위에는 세우지 않아요(걷는 길 · 계단 높이와 어긋나요)
    T, N = normals(r["P"])
    for i in range(3, len(r["P"]), 8):
        p = r["P"][i]
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1) or p[0] < -36 or np.linalg.norm(p - SB) < 11: continue
        q = p + N[i] * (r["hw"] + (.42 if road_style(r) in ("asph", "brick") else -0.4)) * (1 if i % 16 < 8 else -1); y = H1(*q)
        if road_style(r) in ("asph", "brick") and (BOCC[int(q[1] - OZ0), int(q[0] - OX0)] or min(np.hypot(*(stair_at(s_)[0] - q)) for s_ in np.arange(0, STAIR_LEN, 1.5)) < 6.5): continue
        # 거리뷰(2025-07): 붉은 네모 기둥 · 금빛 용무늬 판 · 격자 팔 · 노란 육각 등 둘
        GLOW["lamp"] += GATE.street_lamp(m, (float(q[0]), float(q[1])), (float(N[i][0]), float(N[i][1])), y)

m = _m_main
# ── 자유공원 (2026-12-14) ───────────────────────────────────────────────────
# 차이나타운 장면에 자유공원을 이어 붙였어요: OSM 산책길(footway·path) · 한미수교100주년기념탑 광장(지도 모형과 같은 코드) ·
# 맥아더 장군 동상 자리(동상은 게임이 지도 모형을 그대로 세워요 — data/world.js 의 neighbors) · 석정루(팔각정, 자리는 어림) ·
# 제물포구락부(1901, 2층 벽돌집) · 벚나무 길 · 소나무·느티 숲 · 벤치·가로등 · 산책하는 사람들.
PATH_C, PATH_C2 = hexcol("#c4baa6"), hexcol("#b2a893"); PATH_R, PATH_R2 = hexcol("#b57361"), hexcol("#a76756")                                              # 포장 산책길 (위성 사진·현장 사진: 밝은 돌·블록 포장)
# 광장: OSM 의 닫힌 보행 구역을 면으로 깔아요 (맥아더 동상 마당 · 중앙광장과 둥근 화단 · 석정루 팔각 마당 · 긴 산책 마당).
def _earcut(P):
    """작은 다각형(점 40개 안쪽)을 세모로 나눠요 (귀 자르기). P: (n,2), 반시계(xz 넓이 +)."""
    idx = list(range(len(P))); tris = []
    def area2(a, b, c): return (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
    def inside(p, a, b, c):
        d1, d2, d3 = area2(a, b, p), area2(b, c, p), area2(c, a, p); return d1 >= 0 and d2 >= 0 and d3 >= 0
    guard = 0
    while len(idx) > 3 and guard < 4000:
        guard += 1; n = len(idx); cut = False
        for k in range(n):
            a, b, c = idx[k - 1], idx[k], idx[(k + 1) % n]
            if area2(a, b, c) <= 1e-9: continue
            if any(inside(q, a, b, c) for q in idx if q not in (a, b, c)): continue
            tris.append((a, b, c)); idx.pop(k); cut = True; break
        if not cut: idx.pop(0)
    if len(idx) == 3: tris.append(tuple(idx))
    return tris
def fill_poly(P, lift, c1, c2, step=2.0, top=None):
    P = np.asarray(P, float)
    if (np.roll(P[:, 0], -1) - P[:, 0]) @ (np.roll(P[:, 1], -1) + P[:, 1]) > 0: P = P[::-1]      # 반시계(xz)로
    for a, b, c in _earcut(P):
        todo = [(P[a], P[b], P[c])]                                                                   # 긴 변은 늘 한가운데서 나눠요: 이웃 조각과 점이 같아 틈이 벌어지지 않아요
        while todo:
            t = todo.pop(); cut = [np.hypot(*(t[(k + 1) % 3] - t[k])) > step for k in range(3)]; n = sum(cut)
            if not n:
                i = len(m.p); m.i += [i, i + 1, i + 2]
                for q in t: m.p.append(np.array([q[0], top(*q) if top else H1(*q) + lift, q[1]])); m.c.append(mix(c1, c2, soft_t(q[0], q[1], 0.5)))
                continue
            M = [(t[k] + t[(k + 1) % 3]) / 2 if cut[k] else None for k in range(3)]
            if n == 3: todo += [(t[0], M[0], M[2]), (M[0], t[1], M[1]), (M[2], M[1], t[2]), (M[0], M[1], M[2])]; continue
            k = cut.index(True) if n == 1 else next(k for k in range(3) if not cut[(k + 2) % 3])       # n=2: k, k+1 번째 변을 나눠요
            a0, b0, c0 = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
            if n == 1: todo += [(a0, M[k], c0), (M[k], b0, c0)]
            else: todo += [(M[k], b0, M[(k + 1) % 3]), (a0, M[k], M[(k + 1) % 3]), (a0, M[(k + 1) % 3], c0)]
PLAZA_C, PLAZA_C2 = hexcol("#d3cab7"), hexcol("#c1b7a2"); BED_C, BED_C2 = hexcol("#6d9148"), hexcol("#7f9e52")
_pa = [abs(float((np.roll(P[:, 0], -1) - P[:, 0]) @ (np.roll(P[:, 1], -1) + P[:, 1]))) / 2 for P in PLAZAS]
def fold_under(poly, t0, t1):
    """광장 포장 밑에 깔린 길·계단 조각이 위로 비치지 않게 접어 없애요."""
    P, I = np.asarray(m.p, float), np.asarray(m.i[t0 * 3:t1 * 3]).reshape(-1, 3); ins = pip(P[:, 0], P[:, 2], np.asarray(poly, float)); k = ins[I].all(1) & (I.min(1) >= ground_end)
    gone = np.zeros(len(P), bool); gone[I[k]] = True; k |= gone[I].any(1) & (ins[I].sum(1) >= 2) & (I.min(1) >= ground_end)      # 점은 그대로 두고 세모만 지워요: 점을 나눠 쓰는 이웃이 길게 찌그러지지 않게
    for t in np.flatnonzero(k): q = (t0 + int(t)) * 3; m.i[q + 1] = m.i[q + 2] = m.i[q]
    print("folded under plaza", int(k.sum()))
fold_under(PARK_SQUARE, 0, len(m.i) // 3)
_dp, _di = np.asarray(MD.p, float), np.asarray(MD.i).reshape(-1, 3); _lo = _dp[:, 1] < H1(_dp[:, 0], _dp[:, 2]) + .34; _n = 0      # 옛 산책길 경계석 같은 낮은 세부 조각도 함께 접어요
for _q in (PARK_SQUARE,):
    _in = pip(_dp[:, 0], _dp[:, 2], np.asarray(_q, float)) & _lo
    for _t in np.flatnonzero(_in[_di].all(1)): MD.i[_t * 3 + 1] = MD.i[_t * 3 + 2] = MD.i[_t * 3]; _n += 1
print("folded detail under plaza", _n)
SLAB_C, SLAB_C2 = hexcol("#cfc9bf"), hexcol("#c3bcb1")
fill_poly(PARK_SQUARE, .10, SLAB_C, SLAB_C2, step=1.6)
for rank, k in enumerate(np.argsort(_pa)[::-1]):                                                     # 큰 마당부터 (작은 것이 위로)
    P = PLAZAS[k]; ctr = P.mean(0); round_ = len(P) >= 9 and np.ptp(np.hypot(P[:, 0] - ctr[0], P[:, 1] - ctr[1])) < 1.5 and _pa[k] < 120
    lift = 0.10 + 0.0015 * min(rank, 12)
    if ctr[0] > 215: continue                                                                        # 공원 마당은 모두 '한 장 바닥'이 깔아요 (park_layout)
    if square_gap(np.array([ctr[0]]), np.array([ctr[1]]))[0] < .01 or PLAZA_.hull_gap(*ctr) < .5: continue                          # 중앙광장 안의 구획: park_plaza 가 무늬로 그려요
    if np.hypot(*(P[0] - (305, -3))) < 2 or np.hypot(*(P[0] - (325.5, 30.8))) < 2: continue            # 숲속 돌계단과 샛계단: stone_stairs
    if np.hypot(*(P[0] - (262, -82))) < 2: fill_poly(P, .09, FOREST, FOREST2, step=1.6); continue       # 배드민턴장 둘레: 포장이 아니라 풀밭이에요
    if round_:                                                                                       # 둥근 화단 (중앙광장 가운데): 낮은 돌테 + 꽃
        fill_poly(P, lift + 0.25, BED_C, BED_C2)
        for i in range(len(P)):
            a_, b_ = P[i], P[(i + 1) % len(P)]; m.quad((a_[0], H1(*a_) + lift + 0.27, a_[1]), (b_[0], H1(*b_) + lift + 0.27, b_[1]), (b_[0], H1(*b_) + lift - 0.1, b_[1]), (a_[0], H1(*a_) + lift - 0.1, a_[1]), hexcol("#bdb4a2"))
        _fr = np.random.default_rng(int(ctr[0] * 7))
        for _ in range(int(_pa[k] / 1.5)):
            q = ctr + _fr.uniform(-1, 1, 2) * (np.ptp(P[:, 0]) / 2 - 0.6) * 0.7
            sphere(m, q[0], H1(*q) + lift + 0.4, q[1], _fr.uniform(0.18, 0.3), hexcol(["#e85d75", "#f2c14e", "#f7f0e8", "#c86fc9"][int(_fr.integers(4))]), seg=5, rings=3)
    else:
        _g = []                                                                                   # 기울기: 다각형 안 점들의 높이 차 / 거리
        _ev, _evec = np.linalg.eigh(np.cov((P - ctr).T)); ax_ = _evec[:, 1]; mn_ = _evec[:, 0]
        _u = (P - ctr) @ ax_; _w = (P - ctr) @ mn_
        _a, _b = ctr + ax_ * _u.min(), ctr + ax_ * _u.max(); _len = float(_u.max() - _u.min())
        _slope = abs(H1(*_b) - H1(*_a)) / max(_len, 1.0)
        if _slope > 0.16 and _len > 8 and np.ptp(_w) < 14:                                         # 비탈길 마당: 실제로도 계단·경사 산책로예요
            _cl = np.array([_a + (_b - _a) * t for t in np.linspace(0, 1, max(3, int(_len / 1.5)))])
            if draw_steps(_cl, 1.7 if np.hypot(*(P[0] - (305, -3))) < 2 else float(min(5.0, max(1.6, np.ptp(_w) / 2 - 0.4))), lift): nsteep = globals().get("nsteep", 0) + 1; globals()["nsteep"] = nsteep; continue
        fill_poly(P, lift, *((hexcol("#a6a19a"), hexcol("#95908a")) if np.hypot(*(P[0] - (291, -37))) < 2 or np.hypot(*(P[0] - (308.5, -45.6))) < 1 else (PATH_R, PATH_R2) if np.hypot(*(P[0] - (399, 3))) < 2.5 and len(P) > 20 else (PLAZA_C, PLAZA_C2)), step=.9 if np.hypot(*(ctr - (404, 0))) < 2 else 2.0)   # 색칠한 산책로 바탕 · 광장 북쪽 어귀 붉은 벽돌
def stone_stairs():
    """숲속 돌계단(사진 036): 길가 엇결 축대 사이에서 올라, 가운데 쉼터에서 갈라져 연오정 쪽 길까지 이어져요. 검은 기둥에 노란 나무 손잡이."""
    lx, lz, ly = STONE_LAND; c = np.array([lx, lz]); post, wood = hexcol("#33363a"), hexcol("#c99a55"); up, dn, side = (np.array(v, float) for v in ([306.9, -4.2], [341.0, 45.2], [311.8, 34.8]))
    def run(pts, hw, rail=True):
        pts = np.array(pts, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; s = np.linspace(0, L[-1], max(3, int(L[-1] / 1.2))); Q = np.c_[np.interp(s, L, pts[:, 0]), np.interp(s, L, pts[:, 1])]
        for _ in range(3): Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
        at_ = lambda q: ly if np.hypot(*(q - c)) < 2.8 else H1(*q); cs_ = GROUND_.cut_stone; draw_steps(Q, hw, .17, ends=(at_(Q[0]), at_(Q[-1])), tone=(cs_(.82), cs_(.74), hexcol("#918d85"), cs_(.70))); T, N = normals(Q); k = max(2, int(L[-1] / 1.9)); ss = np.linspace(0, len(Q) - 1.001, k)
        top_ = CORNER_.surf(m, (Q[:, 0].min() - 3, Q[:, 1].min() - 3, Q[:, 0].max() + 3, Q[:, 1].max() + 3))
        for e, i_ in ((0, 1), (-1, -2)):                                                               # 맨 끝 단의 앞면: 발치에서 속이 들여다보이지 않게
            d_ = (Q[e] - Q[i_]) / np.hypot(*(Q[e] - Q[i_])); y_ = top_(*(Q[e] - d_ * .1)); n_ = np.array([-d_[1], d_[0]]) * (hw + .02); a_, b_ = Q[e] + n_ + d_ * .004, Q[e] - n_ + d_ * .004
            if y_ is None: continue
            m.quad((a_[0] + d_[0] * .05, y_ - .6, a_[1] + d_[1] * .05), (b_[0] + d_[0] * .05, y_ - .6, b_[1] + d_[1] * .05), (b_[0], y_ - .001, b_[1]), (a_[0], y_ - .001, a_[1]), hexcol("#918d85")); v_ = n_ / np.hypot(*n_)
            us_, ws_ = np.r_[np.linspace(-.95, -.19, 5), np.linspace(0, 1.8, 10)], np.linspace(-hw - 1.8, hw + 1.8, 27); xz_ = Q[e] + us_[:, None, None] * d_ + ws_[:, None] * v_; sf_ = np.array([[top_(*(Q[e] + d_ * max(u_, .06) + v_ * w_)) or np.nan for w_ in ws_] for u_ in us_]); h1_ = np.array([[float(H1(*q_)) for q_ in r_] for r_ in xz_])      # 옆으로 기운 길: 첫 단 앞 포장을 북돋아 단 높이를 고르게 하고, 발치 둘레 1.8 m에 걸쳐 길로 잦아들게 해요
            off_ = float(np.nanmedian((sf_ - h1_)[5:])); gr_ = np.where((np.abs(sf_ - h1_ - off_) < .05) & (us_[:, None] >= 0), sf_, h1_ + off_); rise_ = np.maximum(0., y_ - .165 - gr_[5]) * .78; far_ = np.hypot(np.where(us_ < 0, us_ * 1.9, us_)[:, None], np.maximum(np.abs(ws_) - hw, 0)); up_ = np.interp(np.clip(ws_, -hw, hw), ws_, rise_)[None, :] * (1 - GROUND_.ss(0., 1.75, far_))
            if abs(off_) < .3 and rise_.max() > .05:
                pc_ = np.array([.706, .679, .632])
                for i in range(len(us_) - 1):
                    for j in range(len(ws_) - 1):
                        if up_[i:i + 2, j:j + 2].max() < .005: continue
                        q4_ = [(float(xz_[k, l, 0]), float(gr_[k, l] + up_[k, l] - .006), float(xz_[k, l, 1])) for k, l in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; n4_ = np.cross(np.subtract(q4_[1], q4_[0]), np.subtract(q4_[2], q4_[0])); m.quad(*(q4_ if n4_[1] > 0 else q4_[::-1]), pc_)
        hs = np.array([at_(Q[0])] + [H1(*q) for q in Q[1:-1]] + [at_(Q[-1])]); hs = np.maximum.accumulate(hs) if hs[-1] > hs[0] else np.minimum.accumulate(hs)
        for g in (-1, 1) if rail else ():
            prev = None
            for u in ss:
                i = int(u); f = u - i; q = Q[i] * (1 - f) + Q[i + 1] * f + (N[i] * (1 - f) + N[i + 1] * f) * g * (hw + .15); y = hs[i] * (1 - f) + hs[i + 1] * f + .5; MD.box((q[0], y - .2, q[1]), (.07, 1.1, .07), post); p = np.array([q[0], y, q[1]])
                if prev is not None: [MD.beam(prev + [0, h, 0], p + [0, h, 0], w_, .05, wood) for h, w_ in ((.88, .09), (.48, .06))]
                prev = p
        mark_poly(np.r_[Q + N * (hw + .9), (Q - N * (hw + .9))[::-1]])
    d1, d2, d3 = ((v - c) / np.hypot(*(v - c)) for v in (np.array([322.6, 22.6]), dn, side)); R_ = 2.66
    run([c + d1 * R_, [318.6, 18.4], [314.4, 13.2], [311.2, 7.6], [309.0, 1.4], up], 1.7); run([c + d2 * R_, dn, [341.95, 51.9]], 1.7); run([c + d3 * R_, [317.4, 32.4], side], 1.5)
    ring = [c + 2.7 * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 25)[:-1]]
    for p, q in zip(ring, ring[1:] + ring[:1]):                                                        # 쉼터 바닥과 흙 묻은 옆면
        clear_tread(p, q, ly + .17); pi_, qi_ = c + (p - c) * .885, c + (q - c) * .885; m.tri((c[0], ly + .175, c[1]), (qi_[0], ly + .175, qi_[1]), (pi_[0], ly + .175, pi_[1]), STEP_C); m.quad((pi_[0], ly + .175, pi_[1]), (qi_[0], ly + .175, qi_[1]), (q[0], ly + .175, q[1]), (p[0], ly + .175, p[1]), hexcol("#8d8880")); m.quad((p[0], ly + .175, p[1]), (q[0], ly + .175, q[1]), (q[0], min(ly, H1(*q)) - .7, q[1]), (p[0], min(ly, H1(*p)) - .7, p[1]), CHEEK_C)
    d4 = np.array([328.3, 26.7]) - c; d4 = d4 / np.hypot(*d4); open_ = lambda k: (lambda u_: max(u_ @ d1, u_ @ d2, u_ @ d3, u_ @ d4) > .755)(np.array([math.cos((k + .5) * math.pi / 24), math.sin((k + .5) * math.pi / 24)])); on_ = lambda k: c + 2.6 * np.array([math.cos(k * math.pi / 24), math.sin(k * math.pi / 24)])
    starts = [k for k in range(48) if not open_(k) and open_(k - 1)]; ends_ = [c + d_ * 2.66 + np.array([-d_[1], d_[0]]) * g * (w_ + .15) for d_, w_ in ((d1, 1.7), (d2, 1.7), (d3, 1.5)) for g in (-1, 1)]
    for k0 in starts:                                                                                  # 쉼터 가장자리 난간: 길이 드나드는 곳만 열고, 끝은 기둥으로 맺거나 계단 난간과 이어요
        k1 = k0
        while not open_(k1): k1 += 1
        if k1 - k0 < 3: continue
        R_l = [on_(k) for k in range(k0, k1 + 1)]
        for e_, at_e in ((0, 0), (-1, len(R_l))):
            near_ = min(ends_, key=lambda v: np.hypot(*(v - R_l[e_])))
            if .08 < np.hypot(*(near_ - R_l[e_])) < 1.7: R_l.insert(at_e if e_ == 0 else len(R_l), near_)
        for i_, (p, q) in enumerate(zip(R_l, R_l[1:])):
            for h, w_ in ((.88, .09), (.48, .06)): MD.beam((p[0], ly + .5 + h, p[1]), (q[0], ly + .5 + h, q[1]), w_, .05, wood)
            if i_ % 3 == 0: MD.box((p[0], ly + .1, p[1]), (.07, 1.3, .07), post)
        MD.box((R_l[-1][0], ly + .1, R_l[-1][1]), (.07, 1.3, .07), post)
    # 계단 발치: 길을 따라 선 엇결 돌 축대, 붉은 철쭉, 긴 의자, 떨어진 꽃잎
    rd = next(r for r in ROADS if r["name"] == "자유공원남로" and np.hypot(*(r["P"] - (341.9, 53)).T).min() < 4); i = int(np.argmin(np.hypot(*(rd["P"] - (341.9, 53)).T))); T, N = normals(rd["P"]); sg = 1 if N[i] @ (dn - rd["P"][i]) > 0 else -1; L = np.r_[0, np.cumsum(np.hypot(*np.diff(rd["P"], axis=0).T))]
    at = lambda s, o: np.array([np.interp(s, L, rd["P"][:, 0] + N[:, 0] * sg * o), np.interp(s, L, rd["P"][:, 1] + N[:, 1] * sg * o)])
    for g in (-1, 1):
        for k in range(6):
            s0, s1 = sorted((L[i] + g * (2.35 + k * 2.0), L[i] + g * (2.35 + (k + 1) * 2.0))); A, B = at(s0, rd["hw"] + .55), at(s1, rd["hw"] + .55); mid, out_ = (A + B) / 2, at((s0 + s1) / 2, rd["hw"] + 2.2)
            if not (0 < s0 and s1 < L[-1]) or BOCC[int(out_[1] - OZ0), int(out_[0] - OX0)] or BOCC[int(mid[1] - OZ0), int(mid[0] - OX0)]: continue
            o = (at(s0, 5) - at(s0, 4)); PARKS_.lattice_wall(globals(), A, B, H1(*A) + .05, H1(*B) + .05, 1.25, o)
            q = [at(s0, rd["hw"] + .95), at(s1, rd["hw"] + .95), at(s1, rd["hw"] + 3.75), at(s0, rd["hw"] + 3.75)]; ys = [H1(*A) + 1.2, H1(*B) + 1.2, H1(*q[2]) + .02, H1(*q[3]) + .02]
            for i0_, i1_ in ((0, 3), (1, 2)): m.tri((*q[i0_][:1], ys[i0_], q[i0_][1]), (*q[i1_][:1], ys[i1_], q[i1_][1]), (*q[i0_][:1], ys[i0_] - 1.5, q[i0_][1]), mix(FOREST, FOREST2, .3))      # 둔덕 옆면
            v_ = [(p[0], y, p[1]) for p, y in zip(q, ys)]; n_ = np.cross(np.subtract(v_[1], v_[0]), np.subtract(v_[2], v_[0])); m.quad(*(v_ if n_[1] > 0 else v_[::-1]), mix(FOREST, FOREST2, .3))
            for j in range(2): p = A + (B - A) * (.25 + .5 * j) + o * 1.0; bush("azalea" if g < 0 and k in (0, 1) or k == 4 else "shrub", p[0], p[1], max(H1(*p), H1(*A) + .95), 1.1, .95, "#d8372c" if g < 0 and k in (0, 1) or k == 4 else None)
            mark_poly(np.array([A, B, B + o * 2.4, A + o * 2.4]))
    b_ = at(L[i] - 5.4, rd["hw"] - .72); PLAZA_.bench(m, MD, b_, -N[i] * sg, CORNER_.surf(m, (b_[0] - 2, b_[1] - 2, b_[0] + 2, b_[1] + 2))(*b_) or H1(*b_) + .05)
    rr = np.random.default_rng(36)
    for _ in range(420):
        p = at(L[i] + rr.normal(0, 5.5), rd["hw"] - abs(rr.normal(0, 1.1)) + .3); a, r = rr.uniform(0, 6.28), rr.uniform(.02, .036); MD.quad(*[(p[0] + r * f_ * math.cos(a + v), H1(*p) + .13, p[1] + r * f_ * math.sin(a + v)) for v, f_ in PARKS_.PETAL], hexcol(("#f7d5de", "#f3c1cf", "#fbe4ea")[int(rr.integers(3))]))
stone_stairs()
print("plazas", len(PLAZAS), "steep plazas as stairs", globals().get("nsteep", 0))
# 제물포고등학교 운동장(공원 북동쪽, 위성 사진의 넓은 흙 마당): 비어 보이던 회색 땅을 흙 운동장 + 둘레 나무로
_fld = np.array([[436.0, -108.0], [540.0, -116.0], [544.0, -56.0], [440.0, -48.0]])
_okf = all(not OCC[int(z - OZ0), int(x - OX0)] for x, z in [(_fld[:, 0].mean(), _fld[:, 1].mean())])
if _okf:
    fill_poly(_fld, 0.08, hexcol("#c9ad83"), hexcol("#bea179"), step=4.0)
    _c = _fld.mean(0); _rr = np.random.default_rng(77)
    for t in np.linspace(0, 2 * np.pi, 41)[:-1]:                                                       # 흰 트랙 선 (둥근 네모)
        q = _c + np.array([math.cos(t) * 40, math.sin(t) * 20]); q2 = _c + np.array([math.cos(t + 0.157) * 40, math.sin(t + 0.157) * 20])
        for o in (0.0, 1.2):
            e1 = _c + (q - _c) * (1 + o / 40); e2 = _c + (q2 - _c) * (1 + o / 40)
        m.quad((q[0], H1(*q) + 0.12, q[1]), (q2[0], H1(*q2) + 0.12, q2[1]), (e2[0], H1(*e2) + 0.12, e2[1]), (e1[0], H1(*e1) + 0.12, e1[1]), hexcol("#ece7dc"))
    for k in range(len(_fld)):                                                                          # 운동장 둘레 나무
        A_, B_ = _fld[k], _fld[(k + 1) % len(_fld)]
        for t in np.linspace(0.05, 0.95, 9):
            q = A_ + (B_ - A_) * t + (_c - (A_ + B_) / 2) / np.linalg.norm(_c - (A_ + B_) / 2) * -3.0
            j, i = int(q[1] - OZ0), int(q[0] - OX0)
            if 0 <= j < len(GZ) and 0 <= i < len(GX) and not OCC[j, i]:
                _h = _rr.uniform(7.5, 10.0); old_tree(JPK.broad_tree, q[0], q[1], 0.0, _h, _rr); plant(WOODS, q[0], q[1], H1(*q) - 0.1, _h); OCC[max(0, j - 2):j + 3, max(0, i - 2):i + 3] = True
    mark_poly(_fld)
print("school field", _okf)
# 연오정(然吾亭). 육각 평면과 벚꽃길 쪽 배치는 답사 기록에 따른다. 세부 치수는 추정.
def f_yaw(o): return math.atan2(o[0], o[1])                                                          # 바깥 방향 (x, z) 을 보는 각
YARD_Y = []
def yeonojeong():
    """사진(2023-04-30): 검은 육각 기와지붕, 붉은 기둥 여섯, 초록 단청, 흰 현판 '然吾亭'(오른쪽부터 읽어요), 화강석 기단과 계단, 벽돌 앞마당."""
    x, z = YEO; y = Y_YEO + .34; wood, stone = hexcol("#74261f"), hexcol("#b9b5ab")
    pts = np.concatenate(PPATHS); d = np.hypot(pts[:, 0] - x, pts[:, 1] - z); near = np.array([269.6, 2.6])
    f = round((math.atan2(near[1] - z, near[0] - x) - math.pi / 6) / (math.pi / 3)) * math.pi / 3 + math.pi / 6; rot = f + math.pi / 6
    o = np.array([math.cos(f), math.sin(f)]); t = np.array([-o[1], o[0]])
    six = lambda r: [(x + r * math.cos(rot + k * math.pi / 3), z + r * math.sin(rot + k * math.pi / 3)) for k in range(6)]
    for r, a, b, c in ((3.75, -.6, .17, stone), (3.35, .17, .34, shade(stone, .06))):
        P = six(r)
        for k in range(6):
            p, q = P[k], P[(k + 1) % 6]; m.quad((q[0], y + a, q[1]), (p[0], y + a, p[1]), (p[0], y + b, p[1]), (q[0], y + b, q[1]), c)
            m.tri((x, y + b, z), (q[0], y + b, q[1]), (p[0], y + b, p[1]), tint(c, .14))
    for k, (r_, up_) in enumerate(((3.55, .52), (3.92, .38), (4.29, .24))):                              # 넓은 화강석 계단: 마당에서 기단까지 한 단씩
        c_ = YEO + o * r_; m.box((c_[0], Y_YEO - .5, c_[1]), (4.3, .5 + up_, .385), shade(stone, .05 * (k % 2)), yaw=f_yaw(o), top=tint(stone, .12))
    for s_ in (-1, 1): c_ = YEO + o * 3.9 + t * s_ * 2.32; m.box((c_[0], Y_YEO - .5, c_[1]), (.34, 1.04, 1.15), stone, yaw=f_yaw(o), top=tint(stone, .12))
    for px, pz in six(2.62):
        m.cyl((px, pz), .24, .21, y + .34, y + .52, stone, seg=12); m.cyl((px, pz), .155, .145, y + .52, y + 3.0, wood, seg=16); m.cyl((px, pz), .162, .162, y + 2.55, y + 2.95, GATE.DC_G, seg=16)
        for h in (2.55, 2.92): MD.cyl((px, pz), .17, .17, y + h, y + h + .05, hexcol("#d9c38a"), seg=16)
    GATE.dancheong_ring(m, MD, x, z, 6, rot, 2.62, y + 2.95, y + 3.3); GATE.poly_roof(m, MD, x, z, 6, rot, y + 3.62, 4.15, 2.15, lift=.5, seg=12)
    q = YEO + o * 2.78; SIGNS.append(dict(at=[float(q[0]), y + 3.2, float(q[1])], yaw=f_yaw(o), w=1.75, h=.62, t="亭吾然", img="plaque-yeonojeong.webp", bg="#efece2", fg="#1c1b1a", edge="#57705f", brush=True))
    mark_poly(np.array(six(6.4))); far = float((near - YEO) @ o)
    walk = np.array([YEO + o * a for a in np.linspace(4.4, far, 2 + int(far / .6))]); YARD_Y.append((YEO + o * 4.2, YEO + o * far, 2.5))
    _sb = YEO + o * 8.6 - t * 4.1; _ln = shapely.LineString(CORR[2][0])
    for _ in range(40):                                                                                # 받침돌 모서리가 석정루 오르막 경계석을 뚫고 나오지 않게 물려 놓아요
        if min(_ln.distance(shapely.Point(_sb + t * u_ + o * v_)) for u_ in (-1.3, 1.3) for v_ in (-.85, .85)) > 2.75: break
        _c = np.array(_ln.interpolate(_ln.project(shapely.Point(_sb))).coords[0]); _sb = _sb + (_sb - _c) / np.hypot(*(_sb - _c)) * .08
    m.box((_sb[0], H1(*_sb) - .4, _sb[1]), (2.6, .62, 1.7), stone, yaw=f_yaw(o), top=tint(stone, .1)); _st = Mesh(); _st.box((0, .2, 0), (1.5, .16, .8), hexcol('#8d8b87')); _st.quad((-.68, .36, .3), (.68, .36, .3), (.68, 1.2, -.12), (-.68, 1.2, -.12), hexcol('#4b4e52')); _st.quad((.68, .36, -.3), (-.68, .36, -.3), (-.68, 1.2, -.2), (.68, 1.2, -.2), hexcol('#5d6064')); _st.beam((-.68, 1.2, -.16), (.68, 1.2, -.16), .12, .08, hexcol('#5d6064'))
    for _u in (-.68, .68): _st.quad(*((_u, .36, .3), (_u, 1.2, -.12), (_u, 1.2, -.2), (_u, .36, -.3))[::1 if _u < 0 else -1], hexcol('#55585c'))
    for _i in range(7): _st.beam((-.52, .5 + _i * .09, .24 - _i * .045), (.52 - .1 * (_i % 3), .5 + _i * .09, .24 - _i * .045), .012, .02, hexcol('#b9bcbe'))
    place(m, _st, _sb[0], H1(*_sb), _sb[1], f_yaw(o)); mark_poly(np.array([_sb + [-1.4, -1.1], _sb + [1.4, -1.1], _sb + [1.4, 1.1], _sb + [-1.4, 1.1]]))   # 사진 044: 마당 오른쪽의 검은 빗돌
    pass                                                                                            # 敬天愛人 빗돌은 기념탑 오르는 벽돌 길 오른쪽에 있어요(사진 004): park_sights
    for s_ in (-1, 1):
        for a in np.arange(4.4, far - 2.4, .95): b_ = YEO + o * a + t * s_ * 2.8; (s_ < 0 and 6.9 < a < 10.4) or near_path(*b_)[0] > 2.1 and bush("hedge", b_[0], b_[1], H1(*b_), .62, .9, yaw=-math.atan2(o[1], o[0]))
        for k in range(3): b_ = YEO + o * (2.2 - 1.9 * k) + t * s_ * (5.0 + .3 * k); near_path(*b_)[0] > 2.3 and bush("azalea", b_[0], b_[1], H1(*b_) - .05, 1.1, .85, "#c9282c")
yeonojeong()
for Q in PPATHS:                                                                                     # 산책길 바닥도 '한 장 바닥'이 깔아요. 여기서는 나무가 서지 않게 자리만 적어요
    for (x, z) in Q: i0, i1, j0, j1 = cells(x - 2.4, x + 2.4, z - 2.4, z + 2.4); OCC[j0:j1, i0:i1] = True
fill_poly(HOTEL_LOT(-42, 12.5, 27, 20.6), .12, hexcol("#cdc7bb"), hexcol("#c0b9ad"), step=1.6)           # 하버파크호텔 앞마당과 가로수(사진: 길에서 현관과 간판이 바로 보여요)
for _x in (-36, -24, 10, 18, 25): _p = HOTEL_LOT(_x, 19.4, _x, 19.4)[0]; FOLIAGE["trees"].append([round(float(_p[0]), 2), round(float(H1(*_p)) + .1, 2), round(float(_p[1]), 2), 6.4, FOL_TREE.index("zelkova")]); _n0 = len(m.p); m.cyl(_p, .12, .1, H1(*_p) - .6, H1(*_p) + .95, hexcol("#5e4a3c"), seg=5, cap=False); POSTS.append((m, _n0, len(m.p)))
if not HONGYE:                                                                                        # 벚꽃길 동쪽 끝(장면 끝) — 홍예문 길을 이으면 막지 않아요
    for z in np.arange(49.6, 56.9, 1.2): m.box((553.35, float(H1(553.35, z)) - .4, z), (.32, .82, 1.2), hexcol("#b9b3a6")); bush("hedge", 554.6, z, float(H1(554.6, z)), .8, .95, yaw=math.pi / 2)      # 벚꽃길 동쪽 끝(장면 끝)
# ── 공원 바닥 한 장 (2026-12-17) ── 산책길·마당·찻길·계단을 겹치지 않는 면으로 한꺼번에 깔고, 그 둘레에만 경계석과 흙을 둘러요
STONE_RUNS = LAYOUT_.stone_runs(globals()); LAYOUT_.monument_steps(globals()); SHEET = LAYOUT_.layout(globals()); SHEET.mesh()
SHEET.draw_stairs(m, MD, rail=lambda s: s["name"] == "산책길6" and s["P"][:, 0].min() > 290 or len(s["P"]) > 30); _loops = SHEET.emit(m, MD)
SHEET.kerbs(m, MD, _loops, lambda P, N: (lambda q: (shapely.distance(q, SHEET.feet) < .1) | (shapely.distance(q, SHEET.nearU) < .1))(shapely.points(P + N * .06)))
def yard_y(x, z): return float(SHEET.Y(x, z)[0])
SHEET.soil_prep(); H1_RAW = H1; H1 = SHEET.ground_fn(H1_RAW)                                             # 여기부터 땅 높이는 길 둘레에 북돋운 흙까지 쳐서 물어요
CORNER_.occupy(globals(), SHEET); PLAZA_.ground(globals()); PARKS_.build(globals())
# 마지막 계단까지 검사한 뒤 지형에만 반영해요. 건물과 길, 조각 위치의 기준 높이 H는 그대로예요.
for vertex in m.p[ground_start:ground_end]:
    vertex[1] = ground_heights[round((vertex[2] - GROUND_Z0) / GROUND_CELL), round((vertex[0] - IX0) / GROUND_CELL)]

def ground_tint():
    """땅 빛깔을 점마다 부드럽게 이어요: 공원 안팎이 톱니로 갈리지 않고 10 m 에 걸쳐 섞여요. 길 밑 아스팔트 칠은 둘레 풀빛으로 되돌려요."""
    P = np.array([[v[0], v[2]] for v in m.p[ground_start:ground_end]]); q = shapely.points(P); poly = shapely.Polygon(PARK_POLY); sh = shapely.buffer(poly, 0); d = np.where(shapely.contains_xy(sh, P[:, 0], P[:, 1]), -1, 1) * shapely.distance(q, sh.boundary); near_ = np.flatnonzero(d < 14); asph_ = np.array(C["asph"][:3])
    for k in near_:
        i = ground_start + int(k); c = m.c[i]; on_ = abs(float(c[2]) - asph_[2]) < .004 and abs(float(c[0]) - asph_[0]) < .004
        if on_ and shapely.distance(q[k], SHEET.S) > 3: continue
        x, z = P[k]; t = min(1., max(0., (d[k] + 4) / 14)); t = t * t * (3 - 2 * t); m.c[i] = mix(mix(FOREST, FOREST2, soft_t(x * 1.7, z * 1.7)), mix(C["back"], C["back2"], soft_t(x, z)), t)
ground_tint()
_gc = {}
def earth_c(x, z):
    """그 자리 땅 빛깔(네 점 사이를 이어서): 길가에 북돋운 흙이 둘레 땅과 한 빛이 돼요."""
    if not _gc: _gc.update({(round((m.p[i][0] - IX0) / GROUND_CELL), round((m.p[i][2] - GROUND_Z0) / GROUND_CELL)): np.asarray(m.c[i], float) for i in range(ground_start, ground_end)})
    u, v = (x - IX0) / GROUND_CELL, (z - GROUND_Z0) / GROUND_CELL; i, j = math.floor(u), math.floor(v); u -= i; v -= j; q = [(_gc.get((i + a, j + b)), w) for a, b, w in ((0, 0, (1 - u) * (1 - v)), (1, 0, u * (1 - v)), (0, 1, (1 - u) * v), (1, 1, u * v))]; q = [(c, w) for c, w in q if c is not None]
    return sum(c * w for c, w in q) / max(1e-9, sum(w for c, w in q)) if q else mix(FOREST, FOREST2, soft_t(x * 1.7, z * 1.7))
CORNER_.toilet(globals(), SHEET); CORNER_.roadside(globals(), SHEET); SHEET.soil_prep(CORNER_.SOLIDS); CORNER_.boulders(globals(), SHEET); CORNER_.side_rest(globals(), SHEET); CORNER_.junction(globals(), SHEET); CORNER_.village_kerbs(globals(), SHEET); CORNER_.monument(globals(), SHEET)
# 기념탑 광장: 꺼진 네모 광장 · 경사로 · 삼각 날 8개 (make_jayu_park.py 와 같은 모양)
MON_EDGE = [len(m.p), 0]
for _tri in _mon_edges:
    m.tri(*_tri, mix(FOREST, FOREST2, .46))
MON_EDGE[1] = len(m.p); _mon_edges.clear()
mon = Mesh(); JPK.plaza(mon, steps=False); JPK.ramp(mon, bank=False, joints=False); JPK.blades(mon)
place(m, mon, MON[0], Y_MON - JPK.GND, MON[1])
def ramp_bank(s):
    """옹벽 뒤 흙 둔덕: 아래 끝은 실제 땅에 묻고, 입구 쪽은 폭을 줄여 산책로를 덮지 않게."""
    q0_ = MON + JPK.RAMP_O + s * JPK.RAMP_N * (JPK.RAMP_W / 2 + .5) - MON; ax_ = int(abs(q0_[1]) > abs(q0_[0])); lim_ = 12.86; As = np.r_[np.linspace(-3.2, -.8, 7) if ax_ else [], np.linspace(-.4, JPK.RAMP_L, 33)]; rows = []      # 광장 담 바깥면에 바짝 붙이고, 남쪽은 담을 따라 낮아지며 땅으로 잦아들게
    for a in As:
        wd = .35 + 2.3 * float(JPK._smooth(0, 1, np.clip((JPK.RAMP_L - a) / 7.5, 0, 1))); top = Y_MON - JPK.GND + JPK.ramp_top(a) - .12 - .62 * float(np.clip((JPK.ramp_top(a) - JPK.GND - .62) / .9, 0, 1)) - .28 * (1 - float(JPK._smooth(.5, 3.2, a))); row = []      # 담이 높은 쪽은 돌이 보이게 흙을 낮춰요
        for k in range(6):
            t = k / 5; q = MON + JPK.RAMP_O + JPK.RAMP_DIR * max(a, -.4) + s * JPK.RAMP_N * (JPK.RAMP_W / 2 + .5 + wd * t)
            if a < -.4: q = q + np.array([(a + .4) * 1.0, 0.])
            if q[ax_] - MON[ax_] < lim_: q[ax_] = MON[ax_] + lim_
            g_ = float(H1(*q)); fd_ = float(JPK._smooth(-3.2, -.4, a))
            h_ = top + (g_ - .22 - top) * (t * t * (3 - 2 * t)) if g_ < top else top; row.append((q[0], (g_ - .22) + (h_ - g_ + .22) * fd_, q[1]))
        rows.append(row)
    for k in range(5):                                                                              # 광장 쪽 끝도 흙으로 닫아요
        (a0, a1, a2), (b0, b1, b2) = rows[0][k], rows[0][k + 1]; m.quad((a0, a1, a2), (b0, b1, b2), (b0, min(b1, H1(b0, b2)) - .6, b2), (a0, min(a1, H1(a0, a2)) - .6, a2), mix(FOREST, FOREST2, .4))
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(5):
            q = [r0[k], r1[k], r1[k + 1], r0[k + 1]]; n = len(m.p); m.p += [np.array(v) for v in q]; m.i += [n, n + 1, n + 2, n, n + 2, n + 3] if s > 0 else [n, n + 2, n + 1, n, n + 3, n + 2]
            m.c += [mix(FOREST, FOREST2, soft_t(v[0] * 1.7, v[2] * 1.7)) for v in q]
for _s in (-1, 1): ramp_bank(_s)
_mr = np.random.default_rng(1882)                                                                   # 옹벽 위: 다듬은 상록수 사이 흰·분홍·붉은 철쭉 (2023-04-30 사진)
for _s in (-1, 1):
    for _i in range(17):
        _p = MON + JPK.RAMP_O + JPK.RAMP_DIR * (2.85 + _i * 1.16) + _s * JPK.RAMP_N * _mr.uniform(3.35, 3.7); _az = _i % 5 == 2
        bush("azalea" if _az else "shrub", _p[0], _p[1], Y_MON + JPK.ramp_top(2.85 + _i * 1.16) - JPK.GND - .42 - .35 * float(np.clip((JPK.ramp_top(2.85 + _i * 1.16) - JPK.GND - .62) / .9, 0, 1)), 1.05, .95, ("#f3eef2", "#e2557a", "#c9282c")[_i % 3] if _az else None)
mark_poly(np.array([MON + [-26, -26], MON + [26, -26], MON + [26, 26], MON + [-26, 26]]))
_ra = RAMP_ENTRY
_q = MON + JPK.RAMP_O + JPK.RAMP_DIR * 13.5 - JPK.RAMP_N * (JPK.RAMP_W / 2 - .05)                    # 옹벽의 회색 화강석 이름판
SIGNS.append(dict(at=[float(_q[0]), Y_MON - JPK.GND + 1.85, float(_q[1])], yaw=f_yaw(JPK.RAMP_N), w=4.4, h=.92, t="한미수교 100주년 기념탑", s="THE KOREA-U.S.A. CENTENNIAL MONUMENT", bg="#a9a9a6", fg="#24272a", edge="#8b8b88"))
SPOT["p-monument"] = (float(MON[0] + 4.5), float(Y_MON - JPK.GND + JPK.PLZ + 0.05), float(MON[1] + 6.5))
SPOT["p-start"] = (float(_ra[0]), H1(*_ra) + 0.06, float(_ra[1]))
# 맥아더 장군 동상 자리: 동상·받침·마당은 지도 모형(macarthur-statue.glb)을 게임이 세워요. 여기엔 걸어서 뚫고 지나가지 않게 받침 속 돌 덩이만.
m.box((MAC[0], Y_MAC - 0.2, MAC[1]), (2.1, 2.4, 2.1), hexcol("#a8a298"))
mark_poly(np.array([MAC + [-8, -9], MAC + [6, -9], MAC + [6, 9], MAC + [-8, 9]]))
_mf = np.array([-0.92, 0.39])                                                                       # 동상이 보는 쪽(서남서, 월미도)
_mq = MAC + _mf * 10; SPOT["p-mac"] = (float(_mq[0]), H1(*_mq) + 0.06, float(_mq[1]))
_mq = MAC + _mf * 19; SPOT["p-mac-start"] = (float(_mq[0]), H1(*_mq) + 0.06, float(_mq[1]))       # 동상 앞 조금 떨어진 곳에서 시작(조각을 바로 줍지 않게)
# 석정루(1966): 2층 팔각 누각 — 사진(위키미디어 공용 '인천 자유공원 석정루.jpg', 잉여빵, CC BY-SA 3.0)을 보고 모양을 맞췄어요.
#   아래층: 굵은 돌기둥 8개와 가운데 나선 계단, 위층: 난간(살창) 두른 팔각 마루 · 붉은 기둥 · 현판 · 끝이 들린 팔각 기와지붕 · 꼭대기 장식.
#   자리: 공원 남서쪽 언덕 끝(월미도·영종도 쪽 바다가 보이는 곳)으로 어림했어요 — 지도 자료에 정확한 점이 없어요.
yS = Y_SJR; cx_, cz_ = float(SJR[0]), float(SJR[1])
STONE, STONE2 = hexcol("#b9b2a4"), hexcol("#cfc8b8"); DARKW = hexcol("#3e3a36"); STEEL = hexcol("#b9bcba"); RED = hexcol("#9e3a2c")
oct_ = lambda r, k, rot=np.pi / 8: (cx_ + np.cos(k * np.pi / 4 + rot) * r, cz_ + np.sin(k * np.pi / 4 + rot) * r)
m.cyl((cx_, cz_), 6.6, 6.8, yS - 1.2, yS + 0.25, STONE, seg=8, top=STONE2)                          # 돌 마당(팔각)
_ang = [math.atan2(oct_(6.5, k)[1] + oct_(6.5, k + 1)[1] - 2 * cz_, oct_(6.5, k)[0] + oct_(6.5, k + 1)[0] - 2 * cx_) for k in range(8)]
_nearp = _PPALL[np.argmin(np.hypot(_PPALL[:, 0] - cx_, _PPALL[:, 1] - cz_))]; _ga = math.atan2(38.2 - cz_, 239.9 - cx_); _gb = math.atan2(_nearp[1] - cz_, _nearp[0] - cx_)   # 현판은 나무 산책길 쪽을 봐요(사진 037)
_gap = {int(np.argmin([abs(math.remainder(a - _ga, 2 * np.pi)) for a in _ang])), int(np.argmin([abs(math.remainder(a - _ga - np.pi, 2 * np.pi)) for a in _ang])), int(np.argmin([abs(math.remainder(a - _gb, 2 * np.pi)) for a in _ang]))}
# 나선 계단(올라갈 수 있어요): 가운데 기둥을 한 바퀴 감아 오르는 돌계단. 걷기 칸이 바닥을 읽도록 디딤면은 이어진 나선면이고,
# 디딤판 코(3 cm 턱)와 바깥 난간을 붙여 계단처럼 보여요. 입구는 산책길 쪽 돌기둥 사이, 위층 마루에는 계단 구멍을 뚫어요.
_gaps = [k * np.pi / 4 for k in range(8)]; A0 = min(_gaps, key=lambda a: abs(math.remainder(a - _ga, 2 * np.pi)))   # 산책길 쪽 기둥 사이
Y0, Y1, TURN, RI, RO = yS + 0.25, yS + 3.95, 2 * np.pi, 0.3, 2.15
m.cyl((cx_, cz_), 0.22, 0.22, yS + 0.25, Y1 + 1.0, hexcol("#8c867c"), seg=10)
for k in range(4):                                                                                   # 사진: 아래가 벌어진 굵은 화강석 다리 넷
    a_ = A0 + math.pi / 4 + k * math.pi / 2; u_, v_ = np.array([math.cos(a_), math.sin(a_)]), np.array([-math.sin(a_), math.cos(a_)]); lg = hexcol("#957a6c")
    def _lp(r, w, y_): return [np.array([cx_ + u_[0] * (r + i * w) + v_[0] * j * w, y_, cz_ + u_[1] * (r + i * w) + v_[1] * j * w]) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for lo, hi, c_ in ((_lp(3.25, .8, yS + .25), _lp(3.25, .8, yS + .62), shade(lg, .12)), (_lp(3.2, .5, yS + .62), _lp(3.05, .42, yS + 3.62), lg)):
        for i in range(4): j = (i + 1) % 4; m.quad(lo[j], lo[i], hi[i], hi[j], c_)
        m.quad(*hi[::-1], tint(c_, .12))
    for h_ in np.arange(1.0, 3.5, .5):
        q_ = _lp(3.2 - .15 * (h_ - .62) / 3, .5 - .08 * (h_ - .62) / 3 + .004, yS + h_)
        for i in range(4): MD.beam(q_[i], q_[(i + 1) % 4], .012, .018, shade(lg, .3))
NS_, ST_ = 72, hexcol("#9d978c"); STN = hexcol("#8d958a")
SPIRAL_RAIL = [[cx_ + 2.5 * math.cos(A0 + TURN * t), cz_ + 2.5 * math.sin(A0 + TURN * t), cx_ + 2.5 * math.cos(A0 + TURN * (t + .041)), cz_ + 2.5 * math.sin(A0 + TURN * (t + .041)), Y0 + (Y1 - Y0) * t + .1, Y0 + (Y1 - Y0) * t + 1.0] for t in np.linspace(.11, .89, 20)]   # 나선 계단 바깥 난간: 바닥을 눌러 내려올 때도 난간 밖으로 떨어지지 않게
def _hp(t, r): a = A0 + TURN * t; return np.array([cx_ + math.cos(a) * r, Y0 + (Y1 - Y0) * t, cz_ + math.sin(a) * r])
for k in range(NS_):
    t0, t1 = k / NS_, (k + 1) / NS_
    for r0_, r1_ in ((RI, 0.7), (0.7, 1.1), (1.1, 1.6), (1.6, RO)):                                     # 반지름 띠로 나눠요: 세모가 가파르게 기울면 걷기 칸이 바닥으로 안 읽어요
        a0, a1, b1, b0 = [v - [0, .11, 0] for v in (_hp(t0, r0_), _hp(t1, r0_), _hp(t1, r1_), _hp(t0, r1_))]
        m.quad(a0, b0, b1, a1, ST_); m.quad(a0, a1, b1, b0, STN)                                         # 디딤면(위) · 밑면
nst = 18                                                                                             # 사진 038: 한 단씩 또렷한 콘크리트 디딤돌과 층진 밑면, 촘촘한 스테인리스 난간
for j in range(nst):
    ta, tb = j / nst - .012, (j + 1) / nst; yt = Y0 + (Y1 - Y0) * (j + .5) / nst; yb = yt - .36 if j else Y0 - .1; cs_ = hexcol(("#c4bdb0", "#bab3a6")[j % 2])
    for i in range(3):
        u0, u1 = ta + (tb - ta) * i / 3, ta + (tb - ta) * (i + 1) / 3; pts = [_hp(u, r) for u, r in ((u0, RI - .06), (u1, RI - .06), (u1, RO + .04), (u0, RO + .04))]
        top_, bot_ = [np.array([p[0], yt, p[2]]) for p in pts], [np.array([p[0], yb, p[2]]) for p in pts]
        MD.quad(top_[0], top_[3], top_[2], top_[1], tint(cs_, .12)); MD.quad(*bot_, hexcol("#8d958a")); MD.quad(bot_[2], bot_[3], top_[3], top_[2], shade(cs_, .06))
        if i == 0: MD.quad(bot_[3], bot_[0], top_[0], top_[3], shade(cs_, .16))
        if i == 2: MD.quad(bot_[1], bot_[2], top_[2], top_[1], shade(cs_, .16))
SS_ = hexcol("#b4bab9")
for j in range(0, 37):
    t = j / 36; p = _hp(t, RO - .06); MD.cyl((p[0], p[2]), .02, .02, p[1], p[1] + .95, SS_, seg=6)
    if j < 36:
        q = _hp((j + 1) / 36, RO - .06); m.beam(p + [0, .95, 0], q + [0, .95, 0], .05, .05, SS_); MD.beam(p + [0, .5, 0], q + [0, .5, 0], .03, .03, SS_)
# 위층 마루: 팔각 판에서 계단이 올라오는 자리(나선의 뒤쪽 반 바퀴 남짓, 반지름 2.3 m 안)를 비워요
DY0, DY1, DR = yS + 3.6, Y1, 4.95; HOLE_T0 = 0.42
def _deck_r(a):                                                                                      # 팔각 둘레 반지름
    f = (a - np.pi / 8) % (np.pi / 4) - np.pi / 8; return DR * math.cos(np.pi / 8) / math.cos(f)
for k in range(96):
    a0_, a1_ = 2 * np.pi * k / 96, 2 * np.pi * (k + 1) / 96; am = (a0_ + a1_) / 2
    tt = ((am - A0) % (2 * np.pi)) / TURN
    rin = 2.3 if tt >= HOLE_T0 else 0.22
    P_ = lambda a, r, y: np.array([cx_ + math.cos(a) * r, y, cz_ + math.sin(a) * r])
    r0o, r1o = _deck_r(a0_), _deck_r(a1_)
    m.quad(P_(a0_, rin, DY1), P_(a0_, r0o, DY1), P_(a1_, r1o, DY1), P_(a1_, rin, DY1), hexcol("#8a837a"))   # 윗면
    m.quad(P_(a0_, rin, DY0), P_(a1_, rin, DY0), P_(a1_, r1o, DY0), P_(a0_, r0o, DY0), hexcol("#99a196"))   # 밑면
    m.quad(P_(a0_, r0o, DY1), P_(a0_, r0o, DY0), P_(a1_, r1o, DY0), P_(a1_, r1o, DY1), hexcol("#7d776e"))   # 바깥 테
    if tt >= HOLE_T0:
        m.quad(P_(a1_, rin, DY1), P_(a1_, rin, DY0), P_(a0_, rin, DY0), P_(a0_, rin, DY1), hexcol("#7d776e"))   # 구멍 테
        if tt < 0.97: m.beam(P_(a0_, rin + 0.06, DY1 + 0.95), P_(a1_, rin + 0.06, DY1 + 0.95), 0.05, 0.05, DARKW)  # 구멍 둘레 난간
        if k % 4 == 0 and tt < 0.97: m.cyl((P_(a0_, rin + 0.06, 0)[0], P_(a0_, rin + 0.06, 0)[2]), 0.025, 0.025, DY1, DY1 + 0.95, DARKW, seg=4)
# (구멍 시작 쪽 곧은 난간은 두지 않아요: 계단 위를 가로질러 걷기 칸이 막혀요)
CONC, CONC2, GRID = hexcol("#a59d90"), hexcol("#bdb5a6"), hexcol("#3d4a45")
for k in range(48):                                                                                  # 마루 밑 한 단 들어간 콘크리트 턱
    a0_, a1_ = 2 * np.pi * k / 48, 2 * np.pi * (k + 1) / 48; s0_, s1_ = .84 * _deck_r(a0_), .84 * _deck_r(a1_); yb_ = DY0 - .3
    m.quad(P_(a0_, s0_, DY0), P_(a0_, s0_, yb_), P_(a1_, s1_, yb_), P_(a1_, s1_, DY0), CONC); m.quad(P_(a0_, 2.95, yb_), P_(a1_, 2.95, yb_), P_(a1_, s1_, yb_), P_(a0_, s0_, yb_), hexcol("#99a196"))
    m.quad(P_(a1_, 2.35, DY0), P_(a1_, 2.95, yb_), P_(a0_, 2.95, yb_), P_(a0_, 2.35, DY0), CONC)   # 비스듬히: 곧은 벽이면 걷기 칸이 머리 위 창방과 한 벽으로 묶어 막아요
for k in range(8):                                                                                   # 콘크리트 난간: 굵은 손잡이·모서리 기둥 사이에 쇠로 짠 회(回)무늬 살
    a_, b_ = np.array(oct_(4.82, k)), np.array(oct_(4.82, k + 1)); y_ = DY1; m.box((a_[0], y_, a_[1]), (.26, 1.08, .26), CONC2, yaw=-(k * math.pi / 4 + math.pi / 8))
    m.beam((a_[0], y_ + 1.04, a_[1]), (b_[0], y_ + 1.04, b_[1]), .3, .16, CONC2); m.beam((a_[0], y_ + .08, a_[1]), (b_[0], y_ + .08, b_[1]), .22, .18, CONC)
    q = lambda t, h: (a_[0] + (b_[0] - a_[0]) * t, y_ + h, a_[1] + (b_[1] - a_[1]) * t)
    for j in range(3):
        t0, t1 = .05 + j * .3167, .05 + j * .3167 + .2667; m.beam(q(t0 - .025, .15), q(t0 - .025, .98), .16, .1, CONC); p_ = lambda u, h: q(t0 + (t1 - t0) * u, h)
        for (u0_, h0_), (u1_, h1_) in (((0, .18), (0, .96)), ((1, .18), (1, .96)), ((0, .2), (1, .2)), ((0, .94), (1, .94))): MD.beam(p_(u0_, h0_), p_(u1_, h1_), .035, .035, GRID)
        fl_ = (k + j) % 2; br_ = lambda *V_, w=.017: [MD.beam(p_(1 - a_ if fl_ else a_, b_), p_(1 - c_ if fl_ else c_, d_), w, w, GRID) for (a_, b_), (c_, d_) in zip(V_, V_[1:])]
        br_((0, .34), (.16, .46), (.3, .44), (.46, .62), (.62, .6), (.8, .78), (1, .84), w=.03); br_((.16, .46), (.22, .66), (.34, .76), (.4, .94)); br_((.3, .44), (.42, .3), (.58, .34), (.7, .2)); br_((.62, .6), (.74, .46), (.9, .5), (1, .4)); br_((.46, .62), (.5, .8), (.62, .94)); br_((.22, .66), (.1, .78), (0, .8)); br_((.58, .34), (.82, .32)); br_((.16, .46), (.08, .3), (.14, .2)); br_((.34, .76), (.44, .74)); br_((.8, .78), (.84, .94)); br_((.74, .46), (.86, .26)); br_((.3, .44), (.26, .24)); br_((.62, .6), (.7, .72), (.68, .9))
        for u, h_ in ((.22, .66), (.34, .78), (.5, .8), (.42, .3), (.74, .46), (.9, .52), (.8, .78), (.1, .78), (.82, .32), (.62, .62), (.08, .3), (.44, .74), (.84, .92), (.86, .27), (.26, .25), (.69, .88), (.58, .36), (.3, .46)): sphere(MD, *p_(1 - u if fl_ else u, h_), .03, GRID, seg=5, rings=3)
for k in range(8):                                                                                   # 위층 기둥
    px, pz = oct_(2.85, k); MD.cyl((px, pz), .215, .205, DY1, DY1 + .05, hexcol("#5b201a"), seg=14)      # 사진 042: 붉은 기둥이 마루에서 곧바로 올라가요
    m.cyl((px, pz), .19, .18, DY1 - .02, yS + 7.1, hexcol("#8e2a20"), seg=14); m.cyl((px, pz), .198, .198, yS + 6.65, yS + 7.05, GATE.DC_G, seg=14)
GATE.dancheong_ring(m, MD, cx_, cz_, 8, np.pi / 8, 2.85, yS + 7.0, yS + 7.65)
GATE.poly_roof(m, MD, cx_, cz_, 8, np.pi / 8, yS + 7.95, 4.35, 2.35, lift=.42, curl=.8, seg=8, finial=1.35)
_su = np.array([math.cos(A0), math.sin(A0)])                                                         # 현판 '石汀樓': 오른쪽부터 읽어요
for s_ in (1, -1):
    _hq = SJR + _su * s_ * 3.2; m.box((_hq[0], yS + 6.92, _hq[1]), (2.0, .86, .08), hexcol("#46605a"), yaw=f_yaw(_su * s_))
    _hq = SJR + _su * s_ * 3.26; SIGNS.append(dict(at=[float(_hq[0]), yS + 7.35, float(_hq[1])], yaw=f_yaw(_su * s_), w=1.9, h=.78, t="樓汀石", img="plaque-seokjeongnu.webp", bg="#e9e5d8", fg="#1d1c1a", edge="#57705f", brush=True))
mark_poly(np.array([SJR + [-7.5, -7.5], SJR + [7.5, -7.5], SJR + [7.5, 7.5], SJR + [-7.5, 7.5]]))
_aw = np.pi                                                                                          # 위층 서쪽 마루(바다 쪽, 난간 앞 r 3.9 m)
_sq = SJR + np.array([math.cos(_aw), math.sin(_aw)]) * 3.9; SPOT["p-sjr"] = (float(_sq[0]), float(DY1 + 0.06), float(_sq[1]))   # 위층 마루 위 (올라가야 주워요)
_sq0 = SJR + [9.0, 0.0]
SPOT["p-sjr-start"] = (float(_sq0[0]), H1(*_sq0) + 0.06, float(_sq0[1]))
# 제물포구락부. 인천투어 외관 사진과 길 쪽에서 본 구락부를 참고한 축약 모형.
# https://itour.incheon.go.kr/ssst/ssst/detail.do?cotId=ITD21122909382535100
# https://en.trippose.com/tour/jemulpo-gurakbu
FCOL0 = [hexcol("#567f40")] * 4
def jemulpo_club():
    P = _CLUBP
    mark_poly(P)
    mark_poly(CLUB_FRONT)
    a, b, N, width = edge_facing_road(P)
    F = (a + b) / 2
    right = np.array([N[1], -N[0]])
    yaw = math.atan2(*N)
    def site(u, v):
        return F + right*u + N*v

    # 비탈 윗변의 높이를 기준으로 잡으면 길 쪽에 5 m 넘는 빈 벽이 생긴다.
    # 정면을 기준으로 뒤층이 언덕에 묻히는 구조를 잡고, 창은 노출된 층에만 낸다.
    base = CLUB_BASE
    eaves = 9.0
    body(P, base + eaves - H(P[:,0], P[:,1]).max(), hexcol("#f2ebdf"))
    cream, ivory, stone, ochre, sill, wood, oak, glass, zinc, seam, iron = map(hexcol, (
        "#f2ebdf", "#fff9ed", "#b3a48b", "#dec8a2", "#ded6c8", "#42281f", "#80503a",
        "#40505a", "#72827f", "#465958", "#374041"))

    # 사각 마루와 네 모서리 접합부, 함석판의 세로 이음매.
    roof = Mesh()
    center = P.mean(0)
    half = width/2 + .53
    deep = max(abs((P-center) @ N)) + .53
    def ring(x, z, y):
        return np.array([[-x,y,z],[x,y,z],[x,y,-z],[-x,y,-z]])
    low = ring(half, deep, eaves+.08)
    high = ring(half-deep+1.12, 1.12, eaves+2.97)
    roof.box((0,eaves-.09,0), (2*half,.16,2*deep), seam)
    roof.quad(*high, zinc)
    for k in range(4):
        l, r = low[k-1], low[k]
        u, v = high[k-1], high[k]
        roof.quad(l,r,v,u,zinc)
        roof.beam(r,v,.113,.113,seam)
        roof.beam(u,v,.087,.087,seam)
        run = np.linalg.norm(r-l)
        inset = (run-np.linalg.norm(v-u))/2
        for t in np.arange(.45, run-.2, .55):
            ratio = min(t/inset, (run-t)/inset, 1.)
            start = l+(r-l)*(t/run)
            end = start+(u+v-l-r)*(.5*ratio)
            roof.beam(start,end,.031,.035,seam)
    place(m, roof, center[0], base, center[1], yaw)

    def window(M, x, y, z, h, w=1.2):
        # 유리와 창틀은 중앙의 돌출 벽을 기준으로 같은 깊이에 붙인다.
        x0,x1 = x-w/2,x+w/2
        slab(M,x0-.16,x1+.16,y-.14,y+h+.18,z,z+.056,sill)
        slab(M,x0,x1,y,y+h,z+.05,z+.082,glass,sides=False,top=False,bottom=False)
        M.quad((x0,y+h*.68,z+.09),(x1,y+h*.68,z+.09),(x1,y+h,z+.09),(x0,y+h,z+.09),hexcol("#829598"))
        win_frame(M,x0,x1,y,y+h,z+.096,wood,t=.085,d=.09,mull=3,transom=y+.68*h)
        slab(M,x0,x1,y+.32*h,y+.32*h+.043,z+.111,z+.13,wood,sides=False,top=False,bottom=False)
        slab(M,x0-.23,x1+.23,y-.17,y-.088,z,z+.26,stone,top=ivory)
        slab(M,x0-.18,x1+.18,y+h+.12,y+h+.20,z,z+.2,ivory)

    for i,p in enumerate(P):
        q = P[(i+1)%4]
        mid = (p+q)/2
        w = np.linalg.norm(p-q)
        out = np.array([q[1]-p[1],p[0]-q[0]]) / w
        if (mid-center) @ out < 0: out = -out
        front = out @ N > .99
        M = Mesh()
        def course(left,right,z):
            for y0,y1,d,c in ((-1.6,1.26,.09,ochre),(1.26,1.4,.18,stone),(1.4,1.48,.21,sill),
                              (4.54,4.68,.12,sill),(4.68,4.76,.17,ivory),(8.34,8.47,.13,stone),
                              (8.47,8.78,.22,sill),(8.78,8.87,.35,ivory)):
                slab(M,left,right,y0,y1,z-.02,z+d,c)
        course(-w/2,w/2,0)
        # 언덕에 드러나는 기단에 엇갈린 줄눈과 서로 다른 빛깔의 장대석을 깐다.
        blocks = [hexcol(c) for c in ("#ae9981","#bca98e","#b29f87","#c4b299","#ab9986")]
        for row in range(8):
            y = 1.24-(row+1)*.365
            for col in range(math.ceil(w/.94)+1):
                x = -w/2 + .94*col - .47*(row%2)
                l,r=max(x,-w/2)+.012,min(x+.94,w/2)-.012
                if r<=l: continue
                slab(M,l,r,y,y+.342,.088,.114,blocks[(col*7+row*3)%5],bottom=False)
        for s in (-1,1):
            for j in range(14):
                M.box((s*(w/2-.27),1.49+j*.49,.036),(.54,.455,.13),ivory if j%2 else sill)
            M.cyl((s*(w/2-.72),.136),.058,.058,-.95,8.92,seam,seg=7)
        if front:
            slab(M,-3.12,3.12,-1.45,8.93,-.04,.58,cream)
            course(-3.12,3.12,.58)
            for x in (-1.88,0,1.88): window(M,x,5.33,.58,2.6,1.04)
            for s in (-1,1):
                window(M,2.13*s,2.0,.58,1.88,.92)
                M.box((s*2.97,1.48,.62),(.28,6.86,.18),ivory)
                # 박공과 처마 끝은 뒤쪽 함석면에 닿게 닫는다.
                M.tri((0,8.87,.89),(3.42*s,8.87,.89),(0,10.24,.89),ivory)
                M.quad((0,10.24,1.04),(3.46*s,8.93,1.04),(3.46*s,8.93,-3.1),(0,10.24,-3.1),zinc)
                M.beam((0,10.24,1.04),(3.46*s,8.93,1.04),.15,.16,seam)
                M.beam((0,10.03,.92),(2.69*s,9.01,.92),.084,.084,stone)
            M.box((0,9.18,.94),(.97,.5,.13),wood)
            for j in range(4): M.box((0,9.21+.117*j,1.02),(.9,.052,.07),oak)
            xs = [s*x for s in (-1,1) for x in (4.48,6.46,8.43)]
        else:
            xs = np.linspace(-w/2+1.87,w/2-1.87,7 if w>16 else 5)
        for x in xs:
            if out @ N < -.99 and x>4: continue  # 뒤쪽 현관의 박공과 창이 겹치지 않게 한다.
            window(M,x,5.33,0,2.6)
            g = H1(*(mid + np.array([out[1],-out[0]])*x + out*.25))-base
            if g < 1.82: window(M,x,2.0,0,1.88)
        place(m,M,mid[0],base,mid[1],math.atan2(*out))

    M = Mesh()
    # 도로 쪽은 닫힌 옛 출입구. 관람객은 계단 중간에서 북쪽 윗층으로 접근한다.
    for side in (-1,1):
        slab(M,min(0,side*.86),max(0,side*.86),1.48,3.95,.59,.72,wood)
        for j in range(3):
            slab(M,side*.44-.32,side*.44+.32,1.7+j*.71,2.28+j*.71,.72,.77,oak)
    place(m,M,F[0],base,F[1],yaw)
    rear=(P[0]+P[1])/2-right*6.1
    door=Mesh()
    door.box((0,-.3,.44),(3.24,3.27,.88),ivory)
    door.box((0,0,.94),(2.18,2.61,.19),wood)
    for side in (-1,1):
        door.box((side*.493,.025,1.06),(.95,2.46,.1),hexcol("#a34329"))
        for j in range(3):
            for k in range(2):
                door.box((side*(.29+k*.395),1.11+j*.411,1.118),(.34,.349,.028),glass)
        for off in (.29,.68):
            door.box((side*off,.16,1.12),(.32,.73,.045),oak)
        door.box((side*.108,.87,1.18),(.043,.45,.062),GOLD2)
        door.quad((0,3.68,-.15),(0,3.68,1.68),(side*1.97,2.95,1.68),(side*1.97,2.95,-.15),zinc)
        door.tri((0,3.61,1.5),(side*1.89,2.91,1.5),(0,2.91,1.5),oak)
        door.beam((0,3.68,1.68),(side*1.97,2.95,1.68),.115,.15,wood)
        door.box((side*1.41,2.37,1.02),(.11,.6,.14),wood)
        door.beam((side*1.41,2.56,1.06),(side*1.41,2.92,1.44),.093,.093,wood)
    door.box((0,2.63,1.1),(1.92,.37,.12),wood)
    place(m,door,rear[0],CLUB_PORCH,rear[1],yaw+math.pi)
    px,pz=rear-N*1.18
    SIGNS.append(dict(at=[px,CLUB_PORCH+2.81,pz],yaw=yaw+math.pi,w=1.88,h=.34,t="제물포구락부",
                      bg="#42271e",fg="#fff5cc",edge="#c99d65"))
    # 연결로의 포장과 아래쪽 석축, 목재 손스침. 하단 숲길은 그대로 통과 가능하다.
    for j in range(10):
        d=1.99+j*.84
        for k in range(4):
            t=18.99+k*.83
            wbox(m,CLUB_FOOT,CLUB_AXIS,CLUB_SIDE,t,t+.83,CLUB_PORCH-1.48,CLUB_PORCH,d,d+.84,
                 stone,top=sill if (j+k)%3 else hexcol("#d2c8b8"))
            wbox(MD,CLUB_FOOT,CLUB_AXIS,CLUB_SIDE,t,t+.018,CLUB_PORCH,CLUB_PORCH+.007,d,d+.84,stone)
    def rail(t,d,y):
        x,z=club_point(t,d)
        return (x,CLUB_PORCH+y,z)
    for t,end in ((19.1,6.7),(22.18,10.22)):
        for d in np.linspace(2.24,end,6):
            MD.box(rail(t,d,-.1),(.085,1.05,.085),iron)
        for y in (.43,.94):
            MD.beam(rail(t,2.24,y),rail(t,end,y),.083,.078,oak if y>.8 else iron)
    for j in range(3):
        for k in range(5):
            d=2.08+k*.88+.28*(j%2)
            wbox(MD,CLUB_FOOT,CLUB_AXIS,CLUB_SIDE,18.89,19.,CLUB_PORCH-1.17+j*.38,
                 CLUB_PORCH-.81+j*.38,d,d+.855,stone if (k+j)%2 else sill)

    # 경사진 마당을 따라 꽃과 화강석을 놓고 중앙 통행로는 비운다.
    rng = np.random.default_rng(1901)
    for s in (-1,1):
        for i in range(12):
            x,z = site(s*(2.17+i*.60),3.12+rng.uniform(-.24,.24))
            g = H1(x,z)
            for j in range(3): rng.uniform(-.38,.38),rng.uniform(.64,.82)
            row_=np.array(site(1,0),float)-site(0,0); out_=np.array(site(0,3.12),float)-site(0,2.12); out_=out_*(1 if out_[1]>0 else -1)      # 공원과 같은 산울타리와 노란 꽃
            if i%2==0: bush("hedge",x-out_[0]*.12,z-out_[1]*.12,g-.04,.62,.9,yaw=-math.atan2(row_[1],row_[0]))
            bush("bed",x+out_[0]*.36,z+out_[1]*.36,g-.02,.40,.95,"#f7cb2a" if i%3 else "#ffe286")
        x,z = site(s*8.65,5.85)
        old_tree(JPK.broad_tree,x,z,0.0,7.35,rng,cols=FCOL0)
        plant("cherry",x,z,H1(x,z)-.14,7.35)
    for key,t,d,y in [("p-club",CLUB_ENTRY,8.5,CLUB_PORCH),("club-turn",CLUB_ENTRY,0,CLUB_PORCH),
                      ("p-club-start",CLUB_ENTRY,2.5,CLUB_PORCH)]:
        x,z=club_point(t,d)
        SPOT[key]=(float(x),float(y),float(z))
    mark_poly(np.array([club_point(t,d) for t,d in [(17,1),(24,1),(24,12),(17,12)]]))
jemulpo_club()
# 산책길 이야기 자리: 길 위 점 중 정한 곳에 가장 가까운 점
_PP = np.concatenate(PPATHS) if PPATHS else np.array([[300.0, -40.0]])
def path_spot(x, z):
    q = _PP[int(np.argmin(np.hypot(_PP[:, 0] - x, _PP[:, 1] - z)))]; return (float(q[0]), H1(*q) + 0.06, float(q[1]))
SPOT["p-first"] = path_spot(280.0, 5.0)        # 공자상 계단 위에서 공원으로 들어서는 길
SPOT["p-hill"] = path_spot(300.0, -110.0)      # 꼭대기 북쪽 숲길(응봉산)
SPOT["p-names"] = path_spot(395.0, -30.0)      # 동쪽 숲길
SPOT["p-sabatin"] = path_spot(355.0, 48.0)     # 남쪽 산책길
SPOT["p-cherry"] = path_spot(270.0, -40.0)     # 서쪽 벚나무 길
# 벚나무 길: 서쪽·남쪽 산책길 양옆 (봄마다 벚꽃 축제가 열려요)
CHERRY = [hexcol(c) for c in ("#efb8c9", "#e8a3b9", "#f3c7d4", "#f6d3de")]
cherry_trees = []  # 꽃잎이 흩날릴 실제 나무 밑동과 키
_rng = np.random.default_rng(1888)
def off_road(q, gap=.5): return all((((r["P"] - q) ** 2).sum(1)).min() > (r["hw"] + gap) ** 2 for r in ROADS)      # 찻길 포장 밖
nc = 0
for Q in PPATHS:
    T, N = normals(Q)
    for i in range(0, len(Q), 6):
        if not (240 < Q[i][0] < 400): continue
        for s_ in (1, -1):
            q = Q[i] + N[i] * s_ * (3.0 + _rng.uniform(0, 1.0))
            j_, i_ = int(q[1] - OZ0), int(q[0] - OX0)
            if not (0 <= j_ < len(GZ) and 0 <= i_ < len(GX)) or OCC[j_, i_] or VIEW_CUT(*q): continue
            height = _rng.uniform(6.5, 8.5)
            old_tree(JPK.broad_tree, q[0], q[1], 0.0, height, _rng, cols=CHERRY, close=True); nc += 1
            late = np.hypot(q[0] - 272.0, q[1] + 40.0) < 34                                          # 벚나무 길 이야기 자리 둘레만 늦은 꽃이 남아 있어요
            plant("blossom" if late else WALKSIDE, q[0], q[1], H1(*q) - 0.1, height * 1.12)
            if late: cherry_trees.append((q[0], H1(*q), q[1], height))
            OCC[max(0, j_ - 1):j_ + 2, max(0, i_ - 1):i_ + 2] = True
    for i in range(3, len(Q), 14):                                                                   # 벤치 · 가로등
        q = Q[i] + N[i] * (2.6 if (i // 14) % 2 else -2.6); j_, i_ = int(q[1] - OZ0), int(q[0] - OX0)
        if 0 <= j_ < len(GZ) and 0 <= i_ < len(GX) and not BOCC[j_, i_] and not PLAZOCC[j_, i_] and float(near_path(q[0], q[1])[0]) > 1.9 and off_road(q) and SHEET.own.distance(shapely.Point(q)) > .5 and all(math.hypot(q[0] - a_, q[1] - b_) > 1.0 for a_, b_ in CORNER_.BOULDERS):   # 길 옆(다른 길·마당·건물 위가 아닌 곳)
            if i % 28 == 3:
                if max(abs(H1(q[0] + a_, q[1] + b_) - H1(*q)) for a_, b_ in ((.8, 0), (-.8, 0), (0, .8), (0, -.8))) > .26: continue      # 비탈에 기울어 선 벤치는 두지 않아요
                qb = q + T[i] * 1.4; PLAZA_.bench(m, MD, q, Q[i] - q, H1(*q)) and MD.cyl(              # 앉으면 길을 봐요
                    (qb[0], qb[1]), 0.24, 0.22, H1(*qb), H1(*qb) + 0.85, hexcol("#2f5d3a"), seg=8, top=hexcol("#24472c"))   # 초록 쓰레기통
            else: lamp(m, q[0], q[1], y=H1(*q)); GLOW["lamp"].append([round(float(q[0]), 2), round(H1(*q) + 3.78, 2), round(float(q[1]), 2)])
            OCC[max(0, j_ - 1):j_ + 2, max(0, i_ - 1):i_ + 2] = True
print("park paths", len(PPATHS), "cherry", nc)

# ── 자유공원 비탈 나무 ────────────────────────────────────────────────
nt = 0                                                                                              # 소나무·느티 숲 (자유공원 지도 모형과 같은 나무 모양)
for _ in range(9000):
    if nt >= 170: break
    x, z = rnd.u(OX0 + 4, OX1 - 4), rnd.u(OZ0 + 4, OZ1 - 4)
    j, i = int(z - OZ0), int(x - OX0)
    if not PARKOCC[j, i] or OCC[max(0, j - 2):j + 3, max(0, i - 2):i + 3].any() or VIEW_CUT(x, z): continue
    if rnd.u(0, 1) < 0.45: _h = _rng.uniform(8.0, 11.0); old_tree(JPK.red_pine, x, z, 0.0, _h, _rng); plant("pine" if _pick.random() < .62 else WOODS, x, z, H1(x, z) - 0.1, _h * 1.08)
    else: _h = _rng.uniform(8.5, 12.0); old_tree(JPK.broad_tree, x, z, 0.0, _h, _rng); plant(WOODS, x, z, H1(x, z) - 0.1, _h * 1.08)
    OCC[max(0, j - 2):j + 3, max(0, i - 2):i + 3] = True; nt += 1
# 빽빽한 숲 지붕: 위성 사진에서 자유공원은 길·마당 말고는 나무 지붕이 거의 이어져 있어요.
# 길에서 먼 숲 안쪽은 가벼운 나무(줄기 + 큰 잎 덩이 둘셋)를 5~6 m 간격으로 채워 지붕이 겹치게 해요.
from glbkit import leaf_clump, _trunk
FCOL = [hexcol(c) for c in ("#3f6a35", "#4b7a3c", "#567f40", "#3d5f37", "#5f8a45")]
_fr = np.random.default_rng(1957); nf = 0
_ys, _xs = np.nonzero(PARKOCC)
for gz in np.arange(OZ0 + 3, OZ1 - 3, 4.7):
    for gx in np.arange(OX0 + 3, OX1 - 3, 4.7):
        x, z = gx + _fr.uniform(-1.6, 1.6), gz + _fr.uniform(-1.6, 1.6); j, i = int(z - OZ0), int(x - OX0)
        if not (0 <= j < len(GZ) and 0 <= i < len(GX)) or not PARKOCC[j, i] or OCC[max(0, j - 2):j + 3, max(0, i - 2):i + 3].any(): continue
        if VIEW_CUT(x, z) or NEAR_MON(x, z) or any(np.hypot(x - c[0], z - c[1]) < (r0 if c is not MON else 0.0) for c, r0, r1, _y in PADS) or near_walk(x, z, 4.0): continue
        if bool(NEAR_MON(x + 3.5, z)) or bool(NEAR_MON(x - 3.5, z)) or bool(NEAR_MON(x, z + 3.5)) or bool(NEAR_MON(x, z - 3.5)): continue
        h = _fr.uniform(9.0, 14.0); y0 = H1(x, z) - 0.1; col = FCOL[int(_fr.integers(len(FCOL)))]
        plant(WOODS if _pick.random() < .85 else "pine", x, z, y0, h)
        _fr.uniform(-0.4, 0.4), _fr.uniform(-0.4, 0.4)
        for k in range(2 + int(_fr.random() < 0.6)):
            a = _fr.uniform(0, 6.28); d = _fr.uniform(0.3, 1.6); rr = _fr.uniform(2.8, 3.9)
            c = (x + math.cos(a) * d, y0 + h * _fr.uniform(0.62, 0.82), z + math.sin(a) * d)
            _fr.uniform(0.85, 1.1), _fr.integers(999), _fr.integers(1 << 30)
        OCC[max(0, j - 1):j + 2, max(0, i - 1):i + 2] = True; nf += 1
print("forest trees", nt, "canopy", nf)
def outlook_woods():
    """석정루에서 내려다보이는 비탈: 나무 꼭대기가 눈높이 바로 아래에서 빽빽하게 이어져요."""
    g = np.random.default_rng(39); n = 0
    for z in np.arange(44, 86, 3.9):
        for x in np.arange(190, 240, 3.9):
            q = np.array([x, z]) + g.uniform(-1.1, 1.1, 2); j, i = int(q[1] - OZ0), int(q[0] - OX0); d, _, hw_, _ = nearest_road(q[0], q[1])
            if d[0] < hw_[0] + 2.0 or near_path(*q)[0] < 2.6 or BOCC[j - 2:j + 3, i - 2:i + 3].any() or PLAZOCC[j - 2:j + 3, i - 2:i + 3].any() or np.hypot(*(q - SJR)) < 10: continue
            y = H1(*q) - .1; top = Y_SJR - .7 - 2.2 * max(0., min(1., float((q - SJR) @ [-.573, .819] - 12) / 30))
            if any(np.hypot(t[0] - q[0], t[2] - q[1]) < 2.4 for t in FOLIAGE["trees"]): continue
            if top - y > 3.4: plant(("zelkova", "maple", "zelkova", "plane")[int(g.integers(4))], q[0], q[1], y, min(13.5, top - y)); OUT_TREES.append(tuple(q)); n += 1
    print("outlook woods", n)
OUT_TREES = []; outlook_woods()

# ── 길 위 나무 지붕 (2026-12-19, 사진 001·007·035·046 과 항공사진 대조) ──────────────────────────────
# 항공사진의 자유공원은 광장·마당 말고는 길 위까지 나무 지붕이 이어지고(나무 사이 4~6 m), 산책길·계단은 그늘 속이에요.
# 길가(길 가운데서 3.0~5.2 m) · 기념탑 경사로 양옆 · 숲 속 빈 풀밭에 키 큰 나무를 더 심어요.
# 바다 전망(OUTLOOKS · VIEW_CUT), 광장·건물·찻길·평평한 마당은 비워요. 잎은 인스턴스라 모형 크기는 거의 안 늘어요.
def path_canopy():
    g = np.random.default_rng(1219); TA = np.array([[t[0], t[2]] for t in FOLIAGE["trees"]]); cnt = [0, 0, 0]
    def kind(): k_ = "pine" if g.random() < .15 else WOODS[0][int(g.choice(len(WOODS[0]), p=WOODS[1]))]; return "zelkova" if k_ == "redmaple" else k_   # 사진 036: 길가 한가운데 붉은 단풍은 없어요
    def ok(q, gap, r_=1):                                                                            # r_=0: 길가는 길 둘레 2.4 m 표시 칸 바로 밖이라 한 칸만 봐요
        j, i = int(q[1] - OZ0), int(q[0] - OX0)
        if not (3 <= j < len(GZ) - 3 and 3 <= i < len(GX) - 3) or not PARKOCC[j, i] or OCC[j - r_:j + r_ + 1, i - r_:i + r_ + 1].any(): return False
        if BOCC[j - 2:j + 3, i - 2:i + 3].any() or PLAZOCC[j - 2:j + 3, i - 2:i + 3].any() or float(np.hypot(*(TA - q).T).min()) <= gap: return False
        if VIEW_CUT(*q) or bool(NEAR_MON(*q)) or view_top(*q) - H1(*q) < 9.0 or not off_road(q, 1.4): return False
        return not any(np.hypot(*(q - c)) < r0 for c, r0, r1, _y in PADS if c is not MON)
    def put(q, h, k_):
        nonlocal TA
        plant(kind(), q[0], q[1], H1(*q) - .1, h); TA = np.vstack((TA, q)); cnt[k_] += 1
    for Q in PPATHS:
        if len(Q) < 3: continue
        T, N = normals(Q)
        for i in range(int(g.integers(0, 4)), len(Q), 4):
            for s_ in (1, -1):
                for off in (g.uniform(3.0, 3.6), 4.4, 5.2):                                                # 비스듬한 길은 표시 칸이 넓어서 한 번 더 바깥을 봐요
                    q = Q[i] + N[i] * s_ * off
                    if cnt[0] < 210 and ok(q, 4.0, 0) and float(near_path(*q)[0]) > 2.6: put(q, g.uniform(11.0, 15.0), 0); break
    for a_ in np.arange(1.5, 19.0, 5.2):                                                             # 기념탑 경사로 양옆 (사진 007: 돌담 위로 나무가 덮여요)
        for sb in (-1, 1):
            q = _RO + JPK.RAMP_DIR * a_ + JPK.RAMP_N * sb * (JPK.RAMP_W / 2 + g.uniform(3.0, 3.8)); j, i = int(q[1] - OZ0), int(q[0] - OX0)
            if BOCC[j - 1:j + 2, i - 1:i + 2].any() or PLAZOCC[j, i] or VIEW_CUT(*q) or bool(NEAR_MON(*q)) or float(np.hypot(*(TA - q).T).min()) < 3.6: continue
            put(q, g.uniform(12.0, 15.0), 1)
    cand = [np.array([x, z]) + g.uniform(-1.5, 1.5, 2) for z in np.arange(OZ0 + 4, OZ1 - 4, 5.0) for x in np.arange(OX0 + 4, OX1 - 4, 5.0)]
    for k in g.permutation(len(cand)):                                                                # 숲 속 빈 풀밭
        q = cand[k]
        if cnt[2] < 150 and ok(q, 4.4) and float(near_path(*q)[0]) > 3.0: put(q, g.uniform(10.0, 14.0), 2)
    print("path canopy", cnt)
path_canopy()

# ── 중앙광장 꽃밭과 '#월미도' 사진 틀 (사진 018·019, 2023-04-30) ───────────────────────────────────
# 광장 북동쪽 어귀: 갈색 벽돌로 두른 콩팥 모양 꽃밭(높이 약 0.4 m, 튤립·데이지), 가운데 파란 사각 틀과 뒤로 기운 흰 틀.
def plaza_bed():
    import shapely.ops
    c = np.array([401.5, 16.0]); u = np.array([-.669, .743]); v = np.array([.743, .669])           # u: 광장 안쪽(남서, 바다 쪽) · v: 옆
    E_ = lambda cv, cu, a, b: shapely.Polygon([c + v * (cv + a * math.cos(t)) + u * (cu + b * math.sin(t)) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)])
    K_ = E_(-2.1, 0, 2.6, 1.9).union(E_(2.3, .15, 2.4, 1.7)).buffer(.7).buffer(-.7).difference(shapely.Point(*(c - u * 2.75)).buffer(1.35)).buffer(.35).buffer(-.35).simplify(.04)
    P = np.array(K_.exterior.coords)[:-1]
    if (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum() < 0: P = P[::-1]          # 위에서 볼 때 각도가 느는 쪽(다른 둥근 테와 같은 감김)
    n_ = len(P); EN = []
    for i in range(n_):
        d = P[(i + 1) % n_] - P[i]; nn = np.array([d[1], -d[0]]) / (np.hypot(*d) + 1e-9); mid = (P[i] + P[(i + 1) % n_]) / 2
        if K_.contains(shapely.Point(*(mid + nn * .05))): nn = -nn
        EN.append(nn)
    EN = np.array(EN); VN = EN + np.roll(EN, 1, 0); VN /= np.linalg.norm(VN, axis=1, keepdims=True)
    y0 = min(H1(*p) for p in P); yt = max(H1(*p) for p in P) + .42; ys = yt - .09; W_ = .3
    BR = [hexcol(s) for s in ("#8e5843", "#7f4d3a", "#985f48")]; CAP = hexcol("#a06b53"); SOIL = hexcol("#4b3a2b")
    for i in range(n_):
        a, b = P[i], P[(i + 1) % n_]; ai, bi = a - VN[i] * W_, b - VN[(i + 1) % n_] * W_
        m.quad((a[0], yt, a[1]), (a[0], y0 - .15, a[1]), (b[0], y0 - .15, b[1]), (b[0], yt, b[1]), BR[i % 3])          # 벽돌 바깥 면
        m.quad((ai[0], yt, ai[1]), (a[0], yt, a[1]), (b[0], yt, b[1]), (bi[0], yt, bi[1]), CAP)                         # 갓돌
        m.quad((bi[0], yt, bi[1]), (bi[0], ys, bi[1]), (ai[0], ys, ai[1]), (ai[0], yt, ai[1]), BR[(i + 1) % 3])          # 안쪽 면
    Pi = np.array([p - VN[i] * W_ for i, p in enumerate(P)]); KI = shapely.Polygon(Pi).buffer(0)
    for tri in shapely.ops.triangulate(KI):
        if not KI.contains(tri.centroid): continue
        t_ = np.array(tri.exterior.coords)[:3]
        if (t_[1][0] - t_[0][0]) * (t_[2][1] - t_[0][1]) - (t_[1][1] - t_[0][1]) * (t_[2][0] - t_[0][0]) > 0: t_ = t_[[0, 2, 1]]
        m.tri(*[(p[0], ys, p[1]) for p in t_], SOIL)
    fr = np.random.default_rng(418); inner = K_.buffer(-.45); nb = 0
    for x in np.arange(c[0] - 6, c[0] + 6, .55):
        for z in np.arange(c[1] - 6, c[1] + 6, .55):
            q = np.array([x, z]) + fr.uniform(-.12, .12, 2)
            if not inner.contains(shapely.Point(*q)): continue
            front = K_.exterior.distance(shapely.Point(*q)) < 1.05 and float((q - c) @ u) < 0                        # 앞줄은 흰 데이지
            bush("bed", q[0], q[1], ys - .02, .3, .9, "#f4f2ec" if front else ("#f2c230", "#e8b21e", "#d9342b", "#c8327a", "#f08a2c", "#f4f2ec")[int(fr.integers(6))]); nb += 1
    fc = c + u * .45 - v * .6; BL, WH = hexcol("#1f4f9e"), hexcol("#eef0f2"); P3_ = lambda q, h: (float(q[0]), yt + h, float(q[1]))
    for s in (-1, 1): MD.beam(P3_(fc + v * s * 1.25, -.35), P3_(fc + v * s * 1.25, 2.4), .16, .12, BL)            # 파란 사진 틀 (ㄇ자)
    MD.beam(P3_(fc - v * 1.33, 2.27), P3_(fc + v * 1.33, 2.27), .12, .32, BL)
    q_ = fc - u * .075; SIGNS.append(dict(at=[float(q_[0]), yt + 2.27, float(q_[1])], yaw=f_yaw(-u), w=1.3, h=.25, t="#월미도", bg="#1f4f9e", fg="#ffffff", edge="#1f4f9e"))
    wc = fc + u * .6 + v * .75; co, si = math.cos(math.radians(14)), math.sin(math.radians(14))                   # 뒤로 비스듬히 기운 흰 틀
    pts = [P3_(wc + v * (a * co - b * si), 1.3 + a * si + b * co) for a, b in ((-1.45, -1.3), (1.45, -1.3), (1.45, 1.3), (-1.45, 1.3))]
    for k in range(4): MD.beam(pts[k], pts[(k + 1) % 4], .11, .11, WH)
    j0, i0 = int(c[1] - OZ0), int(c[0] - OX0); OCC[j0 - 5:j0 + 6, i0 - 5:i0 + 6] = True
    print("plaza bed", n_, "flowers", nb, "top", round(yt, 2))
plaza_bed()


# ── 잔손질(2026-12-15, 디테일 검토 반영) ───────────────────────────────────────────
# B) 벚나무 길을 공원 전체 산책길로 넓혀요 (4월 벚꽃 축제 — 자유공원의 대표 풍경) + 나무 밑 떨어진 꽃잎
_cr = np.random.default_rng(415); ncb = 0; PETAL = [hexcol(c) for c in ("#f7d5de", "#f3c1cf", "#fbe4ea")]
for Q in PPATHS:
    T, N = normals(Q)
    for i in range(2, len(Q), 7):
        if 240 < Q[i][0] < 400: continue                                                               # 이미 심은 구간
        for s_ in (1, -1):
            q = Q[i] + N[i] * s_ * (3.2 + _cr.uniform(0, 0.8)); j2, i2 = int(q[1] - OZ0), int(q[0] - OX0)
            if not (0 <= j2 < len(GZ) and 0 <= i2 < len(GX)) or OCC[j2, i2] or not PARKOCC[j2, i2] or VIEW_CUT(*q) or NEAR_MON(*q): continue
            height = _cr.uniform(6.0, 8.0)
            old_tree(JPK.broad_tree, q[0], q[1], 0.0, height, _cr, cols=CHERRY, close=True); plant(WALKSIDE, q[0], q[1], H1(*q) - 0.1, height * 1.15); ncb += 1
            OCC[max(0, j2 - 1):j2 + 2, max(0, i2 - 1):i2 + 2] = True
            for _ in range(14):                                                                         # 꽃잎 (땅 위 작은 분홍 조각)
                pp = q + _cr.normal(0, 1.6, 2); yy = H1(*pp) + 0.04; rr_ = _cr.uniform(0.12, 0.25); a_ = _cr.uniform(0, 6.28)
                MD.quad(*[(pp[0] + math.cos(a_ + v) * rr_ * .2 * f_, yy, pp[1] + math.sin(a_ + v) * rr_ * .2 * f_) for v, f_ in PARKS_.PETAL], PETAL[int(_cr.integers(3))])
print("more cherry", ncb)

# 남쪽 산책길. 충돌 격자와 난수 순서를 바꾸지 않도록 작은 장식은 근경 레이어에 그린다.
def south_garden():
    rng = np.random.default_rng(190104)
    greens = [hexcol(c) for c in ("#426a42","#608340","#779c47","#3c704d","#92a948")]
    petals = [hexcol(c) for c in ("#f05e82","#ff96a3","#f9dfbe","#d74a75","#fff0d9")]
    stone = [np.array([v, v * .934, v * .747]) for v in (.60, .55, .64, .68)]                          # 자연석 빛깔비(바위 결이 그려지는 색)
    iron, brass, milk = map(hexcol, ("#29423d","#b69756","#fff2bb"))
    def point(t,d):
        return CLUB_FOOT+t*CLUB_AXIS+d*CLUB_SIDE
    def shrub(q,r,bloom=None):
        x,z=q
        y=H1(x,z)
        c=greens[rng.integers(len(greens))]
        rng.uniform(0,6.28),rng.integers(100000)
        bush("shrub" if bloom is None else "azalea",x,z,y,r*1.12,.86,None if bloom is None else AZALEA[bloom])
        if bloom is None: return
        for i in range(10): rng.uniform(.115,.195)
        return
        # 잎 표면에 작은 꽃송이를 나선형으로 흩어 놓는다.
        for i in range(10):
            a=i*2.4+x
            d=.74*math.sqrt((i+.5)/10)
            u,v=x+math.cos(a)*d*r,z+math.sin(a)*d*r*.9
            h=y+r*(.29+.76*math.sqrt(1-d*d))
            sphere(MD,u,h,v,r*rng.uniform(.115,.195),petals[bloom if i%4 else (bloom+1)%5],seg=5,rings=3,sy=.82)
    def light(q):
        x,z=q
        y=H1(x,z)
        lo_=[H1(x+.34*math.cos(a),z+.34*math.sin(a)) for a in np.arange(8)*math.pi/4]; y=max(y,max(lo_)-.02)+.07; MD.cyl((x,z),.36,.34,min(lo_)-.25,y+.015,GROUND_.cut_stone(.72),seg=12)
        # 주철 받침과 황동 띠, 유백색 육각 유리 갓
        for a,b,h,k,c in [(.25,.24,-.42,.19,iron),(.21,.14,.19,.68,iron),(.16,.16,.66,.73,brass),
                           (.09,.062,.72,2.87,iron),(.105,.105,2.7,2.78,brass),(.1,.23,2.84,2.96,iron),
                           (.2,.29,2.96,3.49,milk),(.34,.34,3.49,3.55,iron),(.34,.065,3.55,3.76,iron)]:
            MD.cyl((x,z),a,b,y+h,y+k,c,seg=6 if h>2.8 else 10)
        for a in np.arange(6)*math.pi/3:
            MD.beam((x+.205*math.cos(a),y+2.95,z+.205*math.sin(a)),
                    (x+.296*math.cos(a),y+3.5,z+.296*math.sin(a)),.035,.035,iron)
        sphere(MD,x,y+3.8,z,.081,brass,seg=8,rings=4)
        GLOW["lamp"].append([float(x),y+3.22,float(z)])
    # 양쪽 돌단 사이에 철쭉을 심고, 서쪽 숲길과 만나는 곳은 여유 있게 연다.
    for sign in (-1,1):
        for t in np.arange(3.2,41.6,.86):
            if 11<t<16.6 or 30<t<32.5 or by_porch(t,sign*3): continue
            q=point(t,sign*rng.uniform(2.87,3.28))
            shrub(q,rng.uniform(.48,.76),[0,1,None,3,2,None][int(t/3)%6])
            u=point(t,sign*rng.uniform(3.7,4.35))
            shrub(u,rng.uniform(.7,1.13))
            x,z=point(t,sign*2.47)
            ellipsoid(MD,(x,H1(x,z)+.08,z),(.33,.24,.51),-.63,stone[rng.integers(4)],n=7,k=4)
        for t in (3.1,16.2,29.3,41.0):
            light(point(t,sign*2.62))
    # 수관 사이로 정자와 구락부 지붕을 볼 수 있도록 높이와 수종을 섞는다.
    for t,d,h,pink in [(7,-5.3,8,True),(20,-6,10,False),(27,-8,8,True),(34,-5.8,9,False),
                       (39,-11,11,False),(26,6.1,9,False),(31,5.6,8,True),(38,6.4,10,False)]:
        x,z=point(t,d)
        old_tree(JPK.broad_tree,x,z,0.0,h,rng,cols=CHERRY if pink else FCOL,close=True)
        plant("cherry" if pink else WOODS,x,z,H1(x,z)-.16,h*1.08)
    for _ in range(86):
        t,d=rng.uniform(18,41),rng.uniform(5,13)
        if rng.random()<.55: d=-d
        x,z=point(t,d)
        if d>0 and t<25 or near_path(np.array([x]),np.array([z]))[0]<2.4: continue
        shrub((x,z),rng.uniform(.62,1.48))
    # 구락부 앞 화단의 바깥쪽에 낮은 돌 테와 주철 울타리를 둔다.
    a,b,N,width=edge_facing_road(_CLUBP)
    F=(a+b)/2
    right=np.array([N[1],-N[0]])
    for sign in (-1,1):
        def site(u,v):
            return F+right*sign*u+N*v
        for x in np.arange(2.25,9.75,.63):
            q=site(x,4.02)
            g=H1(*q)
            wbox(MD,q,right,N,-.309,.309,g-.35,g+.26,-.16,.16,stone[rng.integers(4)],top=stone[3])
            shrub(site(x,4.65),rng.uniform(.39,.54),3 if x<5 else 2)
        light(site(2.34,5.55))
        for x in (3.1,5.05,7.0,8.95):
            q=site(x,5.35)
            g=H1(*q)
            wbox(MD,q,right,N,-.15,.15,g-.26,g+.74,-.15,.15,stone[1])
            wbox(MD,q,right,N,-.2,.2,g+.74,g+.83,-.2,.2,stone[3])
            if x>8: continue
            r=site(x+1.95,5.35)
            y=H1(*r)
            for h in (.18,.64):
                MD.beam((q[0],g+h,q[1]),(r[0],y+h,r[1]),.055,.055,iron)
            for f in np.arange(1,10)/10:
                u,v=q*(1-f)+r*f
                MD.box((u,g*(1-f)+y*f+.41,v),(.035,.49,.035),iron)
    # 정상 산책길의 숲 경계. 광장과 보행로는 피한다.
    for _ in range(190):
        x,z=rng.uniform(349,435),rng.uniform(-26,54)
        i,j=int(x-OX0),int(z-OZ0)
        if not PARKOCC[j,i] or OCC[j,i] or VIEW_CUT(x,z): continue
        d,_,w,_=nearest_road(np.array([x]),np.array([z]))
        if d[0]<w[0]+1 or d[0]>w[0]+5: continue
        shrub((x,z),rng.uniform(.5,1.05),rng.choice([0,2,3]) if rng.random()<.35 else None)
south_garden()

def neighbourhood():
    if REAL: print("infill 0 (실제 건물 자료를 써요)"); return
    # 지도에서 빠진 안쪽 필지에만 소규모 건물을 추정 배치한다. 길과 기존 건물은 그대로 둔다.
    rng = np.random.default_rng(1884)
    blocked = OCC | PARKOCC
    mark_poly(SCHOOL,blocked)
    for x,y,z in SPOT.values():
        i,I,j,J=cells(x-4,x+4,z-4,z+4)
        blocked[j:J,i:I]=True
    count = 0
    for depth in (10,7):
        for z in np.arange(-127,168,5.2):
            for x in np.arange(-44,216,5.2):
                if x>170 and z>62 or x>150 and -34<z<-20: continue
                if blocked[int(z-OZ0),int(x-OX0)]: continue
                center=np.array([x,z])+rng.uniform(-.7,.7,2)
                dist,_,hw,idx=nearest_road(*center)
                if dist[0]-hw[0]>36 or dist[0]-hw[0]<4: continue
                r=ROADS[int(idx[0])]
                i=np.argmin(np.linalg.norm(r["P"]-center,axis=1))
                T,N=normals(r["P"])
                a,b=T[i],N[i]
                if (center-r["P"][i])@b>0: a,b=-a,-b
                w=rng.uniform(.83,1.27)*depth
                def corners(extra):
                    return np.array([center+u*a*(w/2+extra)+v*b*(depth/2+extra) for u,v in ((-1,1),(1,1),(1,-1),(-1,-1))])
                if not poly_free(corners(1.55),blocked): continue
                P=corners(0)
                if np.ptp(H(*P.T))>4.1: continue
                levels=int(rng.choice([1,2,2,2,3]))
                wall=hexcol(rng.choice(["#c09d7b","#ab6251","#e1d3be","#b68669","#cfb699","#e4dbcb"]))
                roof=hexcol(rng.choice(["#626d6b","#557b70","#6e6257","#867d71"]))
                _,top=body(P,levels*3.05,wall,roof)
                # 옥상 두겁과 계단실, 담장 쪽에도 얇은 창턱을 낸다.
                for j,A in enumerate(P):
                    B=P[(j+1)%4]; L=np.linalg.norm(B-A); t=(B-A)/L; n=np.array([-t[1],t[0]])
                    wbox(m,A,t,n,0,L,top,top+.32,-.2,.05,shade(wall,.24),top=STONE_W,bottom=False)
                    for u in np.linspace(1.55,L-1.55,max(2,int(L/2.9))):
                        for f in range(levels):
                            y=top-2.28-f*3.05
                            wbox(m,A,t,n,u-.69,u+.69,y,y+1.36,0,.05,C["glass2"] if f%2 else C["glass"],bottom=False,sides=False,topf=False)
                            wbox(MD,A,t,n,u-.79,u+.79,y-.1,y,0,.18,STONE_W,bottom=False)
                            wbox(MD,A,t,n,u-.03,u+.03,y,y+1.36,.05,.08,STONE_W,bottom=False,sides=False,topf=False)
                if levels>1:
                    wbox(m,center,a,b,-w*.4,-w*.4+2.5,top,top+1.78,-depth*.38,-depth*.38+2.4,wall,top=roof)
                mark_poly(P,blocked);mark_poly(P);mark_poly(P,BOCC)
                count+=1
    print("infill",count)

def historic_walk():
    # 자유공원서로의 선린문 북쪽 담. 타일판 수평을 유지하고 기단 단차로 오르막을 따라간다.
    start=np.array([217.38,-42.23]); end=np.array([190.1,-108.72])
    T=(end-start)/np.linalg.norm(end-start)
    N=np.array([T[1],-T[0]])
    angle=math.atan2(*N)
    for i in range(16):
        q=start+T*(2.2+i*4.28)-N*3.34
        mural_bay(q,N,i)
        for d_,kind_ in ((2.3,"zelkova"),(4.6,"maple")):                                              # 담 뒤로 이어지는 짙은 나무(사진 003·004)
            x,z=q-N*d_+T*(1.2 if d_>3 else 0)
            if (i+(d_>3))%2==0 and not BOCC[int(z-OZ0),int(x-OX0)]: plant(kind_,x,z,H1(x,z)-.2,8.6)
    # 선린문 양옆으로 이어지는 벽화 담(사진 001·010): 문 너머로 붉은 벽이 보여요
    a,b=np.array([228.9,-33.4]),np.array([220.9,-43.4]); t=(b-a)/np.linalg.norm(b-a)
    for i in range(3): mural_bay(a+t*(2.15+i*4.28),np.array([t[1],-t[0]]),i+3)
    mural_corner(np.array([220.46,-43.42]),math.atan2(-.86,.51))
    a,b=np.array([228.0,-21.9]),np.array([206.0,-2.5]); t=(b-a)/np.linalg.norm(b-a)
    for i in range(5):
        q=a+t*(2.15+i*4.28)
        if near_path(*q)[0]>1.8 and not BOCC[int(q[1]-OZ0),int(q[0]-OX0)]: mural_bay(q,np.array([-t[1],t[0]]),i+5)
    for x,z in ((231.5,-36.),(230.,-41.5),(231.,-19.5),(227.4,-15.),(233.,-23.3),(234.5,-33.)):      # 문 뒤 짙은 숲
        if near_path(x,z)[0]>2.2: plant("pine" if x>232 else "zelkova",x,z,H1(x,z)-.2,8.6)
    for s in (-1,1):                                                                                 # 계단 아래 붉은 돌 화분
        z=hill_z(212.4)+s*6.15; y=H1(212.4,z); m.box((212.4,y-.3,z),(.62,.86,1.6),hexcol("#b3302c"),top=hexcol("#8a2422")); m.box((212.4,y+.5,z),(.74,.1,1.72),hexcol("#c9463c"),top=hexcol("#5d4a35"))
        for k in range(3): bush("bed",212.4,z-.5+k*.5,y+.52,.3,1.1,"#f2c22e" if k%2 else "#df4a2c")
        for k in range(4): m.box((212.07,y+.06,z-.57+k*.38),(.04,.34,.24),hexcol("#d9a24a"))

def mural_corner(q,yaw):
    """두 벽화 담이 꺾여 만나는 모서리 기둥: 담 사이가 벌어져 길이 들여다보이지 않게."""
    y=H1(*q); m.box((q[0],y-1.4,q[1]),(.78,5.42,.78),hexcol("#cf3f37"),yaw=yaw,top=GROUND_.cut_stone(.78)); m.box((q[0],y+4.02,q[1]),(.94,.14,.94),GROUND_.cut_stone(.74),yaw=yaw,top=GROUND_.cut_stone(.80)); m.box((q[0],y-.85,q[1]),(.86,.98,.86),hexcol("#b5332d"),yaw=yaw,top=hexcol("#d65247"))
def mural_bay(q,N,i):
    """붉은 타일 벽화 담 한 칸: 그림 네 점과 인물 둘(walk-3d.js 가 그려요), 초록 밑면에 붉은 서까래, 둥근 막새, 앞쪽 붉은 걸상."""
    angle=math.atan2(*N); y=H1(*(q+N*.6)); wall=Mesh(); MURALS.append((np.array(q, float), float(y), np.array(N, float), 2.12)); red=hexcol("#cf3f37"); wall.box((0,-1.35,-.21),(4.30,4.58,.16),GROUND_.cut_stone(.60),top=GROUND_.cut_stone(.78))      # 뒷면은 공원 비탈에서 내려다보이는 돌담
    wall.box((0,-1.15,0),(4.29,4.4,.26),red); wall.box((0,-.85,.14),(4.28,.98,.14),hexcol("#b5332d"),top=hexcol("#d65247"))
    for r_ in range(7): wall.box((0,.3+r_*.42,.14),(4.2,.016,.03),hexcol("#e39a8c"))                 # 밝은 타일 줄눈
    for c_ in range(11): wall.box((-2.1+c_*.42,.15,.14),(.016,2.95,.03),hexcol("#e39a8c"))
    place(m,wall,q[0],y,q[1],yaw=angle)
    roof=Mesh(); clay=hexcol("#b5714a")
    tile_eave(roof,-2.15,2.15,3.56,3.26,-.19,.85,hexcol("#bd6f45"),hexcol("#a05a34"),hexcol("#27523f"),hexcol("#27523f"),rib=.17,ends=False,curl=.1)
    for h_ in (2.86,1.82):
        for u_ in (-1.25,1.25): roof.box((u_,h_-.62,.16),(1.5,.07,.02),hexcol("#e9dcc0"))             # 그림 밑 설명띠
    for k in range(12): roof.beam((-2.0+k*.364,3.3,.1),(-2.0+k*.364,3.06,.8),.07,.09,hexcol("#c0392f"))
    wall_g=hexcol("#234a3a"); roof.box((0,2.98,.2),(4.28,.3,.1),wall_g); roof.box((0,2.9,.24),(4.28,.07,.12),hexcol("#c0392f"))
    for u in (-1.05,1.05): roof.box((u,2.99,.5),(1.2,.07,.1),hexcol("#f2f1ea"))                      # 처마 밑 형광등
    for k in range(18): roof.cyl((-2.03+k*.239,.88),.062,.062,3.26,3.36,tint(clay,.12),seg=8)
    if i%2==0:                                                                                       # 칸 이음매의 작은 용 장식
        for p0,p1,r0,r1 in (((-.4,3.66,.1),(-.12,3.86,.14),.07,.09),((-.12,3.86,.14),(.16,3.72,.14),.09,.1),((.16,3.72,.14),(.34,3.98,.16),.1,.09),((.34,3.98,.16),(.54,3.92,.2),.1,.05)): tube(roof,[np.array(p0)-[2.1,0,0],np.array(p1)-[2.1,0,0]],[r0,r1],hexcol("#cf7c4c"),n=7)
        for s in (-1,1): roof.beam((-1.76,4.02,.16+s*.05),(-1.94,4.2,.16+s*.1),.03,.03,hexcol("#e0b548"))
    for u in (-.95,.95): tube(roof,[(u,-.2,.95),(u,.36,.95),(u,.4,.9),(u,.4,.62),(u,.36,.56),(u,-.2,.56)],[.05]*6,hexcol("#d8262b"),n=8)   # 붉은 쇠 걸상
    roof.box((0,.42,.76),(2.1,.07,.4),hexcol("#8a6a55"))
    place(MD,roof,q[0],y,q[1],yaw=angle)
    T_=np.array([N[1],-N[0]])
    def pic(u,h,w_,h_,**k): x,z=q+N*k.pop("d",.2)+T_*u; SIGNS.append(dict(at=[round(float(x),3),round(float(y+h),3),round(float(z),3)],yaw=round(angle,4),w=w_,h=h_,**k))
    for a in (0,1):
        for b in (0,1):
            c=(i*4+a*2+b)%12; u0,v0,u1,v1=SIGHTS.uv("chu",c); u=(a-.5)*2.5; h=2.3-b*1.04                # 그림 네 점과 이름표, 가운데 인물 둘
            pic(u,h,1.44,.95,art="chu",uv=[u0,round(v0+(v1-v0)*.2,4),u1,round(v0+(v1-v0)*.9,4)]); w_=max(.56,.094*len(SIGHTS.CHU[c])); pic(u-.70+w_/2,h-.41,w_,.12,d=.212,t=SIGHTS.CHU[c],bg="#f4efe2",fg="#2f2a26",edge="#f4efe2",atlas=True)
    for b in (0,1): pic(0,2.3-b*1.04,.6,.95,art="big",uv=SIGHTS.uv("big","face%d"%((i*2+b*3)%8)))

def freedom_square():
    """중앙광장(2025년 모습)은 park_plaza.py 가 짓고, 여기서는 꽃 언덕 위 시계탑과 게임에 넘길 조각만 챙겨요."""
    global PLAZA_OUT
    ct = GARDEN_FOOT - GARDEN_SIDE * 14.2 + GARDEN_AXIS * 4.6; y = H1(*ct) + .16
    m.cyl((ct[0], ct[1]), 2.75, 2.62, y - 1.9, y, hexcol("#b9b4a8"), seg=28, top=hexcol("#c4beb2"))
    for k in range(28):                                                                              # 비탈 쪽까지 둥글게 쌓은 풀 둔덕
        a0, a1 = k * math.pi / 14, (k + 1) * math.pi / 14; D_ = lambda a, r: (ct[0] + r * math.cos(a), ct[1] + r * math.sin(a)); gh_ = lambda a, r: H1(*D_(a, r)); rows = []
        for a in (a0, a1): h_ = max(gh_(a, 2.8) + .02, y - .42); rows.append([(D_(a, r), h_ * (1 - f_) + (gh_(a, r) - .12) * f_ if f_ < 1 else gh_(a, r) - .25) for r, f_ in ((2.68, 0.), (3.15, .05), (3.8, .34), (4.6, .72), (5.6, 1.))])
        for j in range(4): q = [rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]]; p_ = [np.array([v[0][0], v[1], v[0][1]]) for v in q]; p_ = p_ if np.cross(p_[1] - p_[0], p_[2] - p_[0])[1] > 0 else p_[::-1]; m.quad(*p_, mix(FOREST, FOREST2, soft_t(p_[0][0] * 1.7, p_[0][2] * 1.7)))
    for k in range(9): a = k * .7 + .3; q = ct + np.array([math.cos(a), math.sin(a)]) * 3.35; bush("shrub" if k % 3 else "azalea", q[0], q[1], max(H1(*q), y - .5) - .05, .8, .8, None if k % 3 else "#b5443a")
    GATE.clock_tower(m, float(ct[0]), y, float(ct[1]), f_yaw(STAGE - ct)); print("clock tower", ct.round(1))
    PLAZA_OUT = PLAZA_.build(globals())
    PARTS.append(("plaza-glass", "plazaGlass", PLAZA_OUT["glass"], (0., 0., 0.), 0., {"kind": "glass"}))
    PARTS.append(("plaza-nightlit", "plazaNight", PLAZA_OUT["night"], (0., 0., 0.), 0., {})); PLAZA_OUT["mul"] = Mesh(); PARTS.append(("plaza-mul-nightlit", "plazaMulNight", PLAZA_OUT["mul"], (0., 0., 0.), 0., {}))

def park_planting():
    # 동상에 이르는 산책로 양옆 네모 화단과 해안 전망을 향한 낮은 꽃수레.
    rng=np.random.default_rng(195710)
    colors=[hexcol(v) for v in ("#dc3741","#ef9a29","#f9dd70","#eb6677","#f9e9cd")]
    def flower(q,c):
        x,z=q; h=H1(x,z)
        for i in range(4): rng.uniform(-.27,.27),rng.uniform(.44,.59),rng.uniform(-.28,.28),rng.uniform(.092,.156)
        bush("bed",x,z,h-.05,.46,1.1,"#%02x%02x%02x"%tuple(int(255*min(1,max(0,v))) for v in c[:3]))
    T,N=GARDEN_AXIS,GARDEN_SIDE
    # 광장 쪽에서 층계 양옆으로 보이는 띠 화단. 식재와 보행면은 겹치지 않게 한다.
    for sign in (-1,1):
        tone=[hexcol(v) for v in ("#f2c22e","#f2c22e","#f09a2a","#f09a2a","#f3f1ea","#f3f1ea","#f2c22e","#f3f1ea")]   # 사진 024: 광장과 나란한 노랑·주황·흰 띠
        for d in np.arange(2.9,13.2,.95):
            q=GARDEN_FOOT+T*.35+N*sign*d
            if near_path(*q)[0]>1.5 and square_gap(*q[:,None])[0]>.3: bush("hedge",q[0],q[1],H1(*q),.55,.95,yaw=-math.atan2(N[1],N[0]))
        # 꽃 띠: 흙 위에 봉긋한 색 띠를 빈틈없이 깔고 그 위에 꽃송이를 얹어요
        rows_=np.linspace(.95,GARDEN_RUN-.1,13); bands=["#e0607e","#ea7a3c","#f0a21f","#f5c21f","#f7cb2a","#ee9a2c","#f4f1e8","#f1ede2","#f6f4ec","#f4f1e8","#f6f4ec","#f1ede2"]; mound=lambda t,u:.62*max(0.,math.sin(math.pi*min(1,max(0,(u-2.6)/8.8))))**.6*max(0.,math.sin(math.pi*min(1,max(0,(t+.6)/(GARDEN_RUN+1.2)))))**.6
        low_=lambda c,u: GROUND_.ss(.25,2.,min(float(SHEET.S.distance(shapely.Point(c[0],c[1]))),float(near_path(*c)[0])-1.1))*GROUND_.ss(0.,.9,min(u-2.5,11.45-u))          # 길가와 화단 양 끝으로 갈수록 흙 높이로 낮아져요
        for i,(t0_,t1_) in enumerate(zip(rows_,rows_[1:])):
            base_=mix(hexcol(bands[i]),hexcol("#3f5c2c"),.95)                                           # 꽃송이 사이 틈은 잎 그늘 빛
            for d in np.arange(2.75,11.2,.65):
                cs=[GARDEN_FOOT+T*t+N*sign*u for t,u in ((t0_,d),(t1_,d),(t1_,d+.65),(t0_,d+.65),((t0_+t1_)/2,d),((t0_+t1_)/2,d+.65))]
                if min(near_path(*c)[0] for c in cs)<1.5 or min(SHEET.S.distance(shapely.Point(c[0],c[1])) for c in cs)<.02: continue
                P_=[(c[0],H1(*c)+(h+mound(*tu)+.10)*low_(c,tu[1])-.10,c[1]) for c,h,tu in zip(cs,(.05,.05,.05,.05,.24,.24),((t0_,d),(t1_,d),(t1_,d+.65),(t0_,d+.65),((t0_+t1_)/2,d),((t0_+t1_)/2,d+.65)))]
                for q in ((P_[0],P_[4],P_[5],P_[3]),(P_[4],P_[1],P_[2],P_[5])): m.quad(*(q if sign<0 else q[::-1]),base_)
                q=(cs[4]+cs[5])/2; bush("bed",q[0],q[1],H1(*q)+.02+mound((t0_+t1_)/2,d+.3)*low_(q,d+.3),.46,.9,bands[i] if i>1 or int(d*7+i)%3 else "#f4f1e8")
            for d in (11.7,12.5): q=GARDEN_FOOT+T*(t0_+t1_)/2+N*sign*d; i%2==0 and bush("azalea",q[0],q[1],H1(*q)-.1,.8,.8,"#d32f2f")
        for t in np.arange(.9,GARDEN_RUN,.8):                                                         # 계단 옆 산울타리와 쇠 난간
            q=GARDEN_FOOT+T*t+N*sign*2.62; bush("hedge",q[0],q[1],H1(*q),.6,1.0,yaw=-math.atan2(T[1],T[0]))
        _rp=[GARDEN_FOOT+T*t+N*sign*2.02 for t in (.1,GARDEN_RUN/2,GARDEN_RUN+.3)]; _ry=[H1(*(GARDEN_FOOT+T*t))+.1 for t in (.1,GARDEN_RUN/2,GARDEN_RUN+.3)]
        for q,y_ in zip(_rp,_ry): MD.box((q[0],y_-.2,q[1]),(.07,1.25,.07),hexcol("#b9bec0"))
        for q,v,y0_,y1_ in zip(_rp,_rp[1:],_ry,_ry[1:]): [MD.beam((q[0],y0_+h,q[1]),(v[0],y1_+h,v[1]),.06,.06,hexcol("#b9bec0")) for h in (.55,1.0)]
        for k in range(13):                                                                           # 언덕 위 둥글게 다듬은 철쭉
            t,d=GARDEN_RUN+.8+(k*37%11)*.62,3.6+(k*5%13)*.98; q=GARDEN_FOOT+T*t+N*sign*d
            if t>GARDEN_RUN+1.9 and 3.1<d<10.1: continue                                           # 무늬 꽃밭 위에는 얹지 않아요
            if near_path(*q)[0]>2.6 and not OCC[int(q[1]-OZ0),int(q[0]-OX0)]: bush("azalea",q[0],q[1],H1(*q)-.15,1.2+(k%4)*.22,.55,("#d32f2f","#e2557a","#c9282c")[k%3])
    for sign in (-1,1):
        for k in range(3):
            q=GARDEN_TOP+T*(5.39+k*9.37)+N*sign*6.6
            for i in range(-4,5):
                for j in range(-4,5):
                    p=q+T*i*.67+N*j*.66
                    iz,ix=int(p[1]-OZ0),int(p[0]-OX0)
                    if max(abs(i),abs(j))!=4 and i*i+j*j>=10: continue
                    c_=colors[(k+(2 if sign<0 else 0)+(1 if i*i+j*j<10 else 0))%5]; n_=len(FOLIAGE["bushes"])
                    if not (PLAZOCC[iz,ix] or not PARKOCC[iz,ix]): flower(p,c_)
                    del FOLIAGE["bushes"][n_:]                                                       # 1 m 격자 대신 실제 포장선으로 가려, 꽃밭 한 변이 통째로 빠지지 않게 해요
                    if SHEET.S.distance(shapely.Point(p))>.42: bush("bed",p[0],p[1],H1(*p)-.05,.46,1.1,"#%02x%02x%02x"%tuple(int(255*min(1,max(0,v))) for v in c_[:3]))
    # 길 경계를 따라 키 작은 관목과 자연석을 무리 지어 배치한다.
    for P in PPATHS+[r["P"] for r in ROADS if r["kind"]=="steps" and 150<r["P"][0,0]<240]:
        T,N=normals(P)
        for i in range(1,len(P),2):
            for side in (-1,1):
                q=P[i]+side*N[i]*rng.uniform(3.7,5.2)
                x,z=q; iz,ix=int(z-OZ0),int(x-OX0)
                if not PARKOCC[iz,ix] or OCC[iz,ix] or NEAR_MON(x,z) or VIEW_CUT(x,z): continue
                if near_path(x,z)[0]<2.25: continue
                h=H1(x,z); r=rng.uniform(.64,1.2)
                bush("azalea" if i%3==1 else "shrub",x,z,h-.1,r*1.15,.82,AZALEA[(i//9)%5] if i%3==1 else None)
                if i%3==0:flower(q+N[i]*.52,colors[i%5])
                _d,_,_w,_=nearest_road(np.array([x]),np.array([z]))
                if i%5==0 and _d[0]>_w[0]+1.7 and np.hypot(*(CORR[0][0]-q).T).min()>5.2:CORNER_.rock(MD,(x+.55,h+.02,z),(.82,.44,.6),i*1.7,CORNER_.ROCKS[i%len(CORNER_.ROCKS)],np.random.default_rng(i))
    # Low evergreen groups behind the stage. Keep the uphill walk and sightline open.
    for i,a in enumerate(np.linspace(1.95,5.33,49)):
        q=STAGE+np.array([math.cos(a),math.sin(a)])*rng.uniform(10.6,12.2)
        x,z=q; iz,ix=int(z-OZ0),int(x-OX0)
        if OCC[iz,ix] or near_path(x,z)[0]<2.2: continue
        h=H1(x,z)
        bush("azalea" if i%4==0 else "shrub",x,z,h-.1,1.2,.8,AZALEA[(i//5)%5] if i%4==0 else None)
        if i%3: flower(STAGE+(q-STAGE)*.91,colors[(i//7)%5])
    # 황제의 계단 서측 돌축대와 비탈의 초목
    for x in np.arange(161,210,1.0):
        z=hill_z(x)-3.17; h=H1(x,z)
        if BOCC[int(z-OZ0),int(x-OX0)]: continue
        for j in range(3): MD.box((x,h-.56+j*.33,z),(.987,.316,.55),STONE_G if j%2 else STONE_W)
        flower((x,z-.14),colors[int(x//7)%5])

def rotary():
    """인화문 쪽 로터리 섬: 화강석 테, 둥근 산울타리와 꽃, 가운데 소나무."""
    c, r = np.array([15., 231.]), 9.2; R = lambda q, a: c + q * np.array([math.cos(a), math.sin(a)]); A = np.linspace(0, 2 * math.pi, 41); y = max(H1(*R(r, a)) for a in A) + .3; g0, g1 = hexcol("#6f9a45"), hexcol("#5f8a3c")
    for a, b in zip(A, A[1:]):
        p, q = R(r, a), R(r, b); m.beam((p[0], y - .22, p[1]), (q[0], y - .22, q[1]), .34, .62, hexcol("#bdb9ae"))
        for u, v, hu, hv in ((r, 5., 0, .3), (5., 0., .3, .42)):
            w = [(*R(u, a), hu), (*R(u, b), hu), (*R(v, b), hv), (*R(v, a), hv)]; w = [(e[0], y + e[2], e[1]) for e in w]; m.quad(*w[::-1], g0 if u == r else g1) if v else m.tri(w[1], w[0], w[2], g1)
    for k, a in enumerate(A[:-1]): q = R(6.6, a); bush("hedge", q[0], q[1], y + .12, .62, .8, yaw=-a - math.pi / 2)
    for k in range(26): a = k * 2 * math.pi / 26; q = R(5.5, a); bush("bed", q[0], q[1], y + .22, .6, .9, ("#e2557a", "#f5c21f", "#f4f1e8")[k % 3])
    for k in range(9): a = k * 2.4; q = R(1.5 + k * .33, a); bush("azalea" if k % 2 else "shrub", q[0], q[1], y + .3, 1.0, .8, AZALEA[k % 5] if k % 2 else None)
    plant("pine", 15., 231., y + .3, 6.5); plant("pine", 17.6, 229.2, y + .3, 5.2)
def plain_end_windows():
    """제물포 벽화 골목 끝 흰 건물의 빈 옆벽에 낮은 창."""
    Q = np.array([[197.9, 100.1], [183.5, 96.6], [181.9, 103.5], [196.3, 107.0]]); ce = Q.mean(0); fr, gl = hexcol("#6f6a60"), hexcol("#2f4a5c")
    for a, b, n in ((Q[3], Q[0], 2), (Q[2], Q[3], 4)):
        t = (b - a) / np.hypot(*(b - a)); o = np.array([-t[1], t[0]]); o = o if (a - ce) @ o > 0 else -o; L = np.hypot(*(b - a))
        for k in range(n):
            q = a + t * L * (k + .5) / n; y = max(H1(*(q + o)), 23.6) + 1.15
            if y + 1.3 > 27.6: continue
            B = Mesh(); B.box((0, 0, 0), (1.5, 1.3, .16), fr); B.box((0, .08, .05), (1.34, 1.14, .16), gl); B.box((0, .08, .1), (.07, 1.14, .13), fr); B.box((0, -.1, .06), (1.7, .1, .3), hexcol("#c9c4b8")); place(MD, B, q[0], y, q[1], f_yaw(o))
def garden_windows():
    # Stepped tiled garden wall along the north retaining bank, clear of the landings.
    blue,teal,cream=map(hexcol,("#23474c","#427672","#f2dfb6"))
    for index,flight in enumerate(STAIR_ART):
        a,b=flight[0][0],flight[-1][0]
        for j in range(3):
            w=(b-a-.5)/3
            x=a+.25+w*(j+.5)
            z=hill_z(x)-3.25
            y=float(hill_y(x))
            if BOCC[int(z-OZ0),int(x-OX0)]: continue
            wall=Mesh()
            wall.box((0,-1.35,0),(w,3.68,.26),hexcol("#ae3725"))
            wall.box((0,.44,.14),(w-.2,1.51,.06),cream)
            wall.box((0,.36,.17),(w,.105,.11),WOOD_R)
            for u in (-w/2+.09,w/2-.09):
                wall.box((u,-.75,.135),(.19,3.15,.18),WOOD_R)
                wall.box((u,1.88,.18),(.23,.09,.23),GOLD2)
            tile_eave(wall,-w/2,w/2,2.56,2.31,-.18,.43,blue,teal,WOOD_R,DAN_G,rib=.19,curl=.12)
            place(MD,wall,x,y,z)
            SIGNS.append(dict(at=[x,y+1.21,z+.195],yaw=0,w=1.46,h=1.46,story="garden",panel=index*3+j))
_street_rng=np.random.default_rng(212)
historic_walk(); SIGHTS.finish(globals())
neighbourhood()
freedom_square()
park_planting(); rotary(); plain_end_windows()
def town_stair_beds():
    """동네 계단 양옆: 화강석 턱을 두른 좁은 화단과 스테인리스 손잡이 — 비탈 마당과 계단이 또렷이 나뉘어요."""
    gr, st_, soil = hexcol("#b7b3a9"), hexcol("#a9b0b3"), hexcol("#6b5a45")
    for r in ROADS:
        if r["kind"] != "steps" or in_park(*r["P"].mean(0)) or min(np.hypot(*(r["P"][0] - [x, hill_z(x)])) for x in HILL_X[:2]) < .3: continue
        P = trim_steps(r["P"], r); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s_ = np.linspace(0, L[-1], max(4, int(L[-1] / .9))); Q = np.c_[np.interp(s_, L, P[:, 0]), np.interp(s_, L, P[:, 1])]; T, N = normals(Q); hw = r["hw"]; nb = 0
        if abs(H1(*Q[0]) - H1(*Q[-1])) < .5: continue
        for g in (-1, 1):
            at = lambda i, o: Q[i] + N[i] * g * (hw + o); prev = None
            for i in range(0, len(Q), 2):
                p = at(i, .15); y = H1(*Q[i]) + .55; MD.cyl((p[0], p[1]), .028, .028, y - .1, y + .85, st_, seg=8)
                if prev is not None: [MD.beam((prev[0][0], prev[1] + h, prev[0][1]), (p[0], y + h, p[1]), .05, .05, st_) for h in (.45, .85)]
                prev = (p, y)
            for i in range(1, len(Q) - 2):
                c_ = [at(i, .9), at(i + 1, .9), at(i, 1.5), at(i + 1, 1.5)]
                if any(BOCC[int(v[1] - OZ0), int(v[0] - OX0)] for v in c_) or min(np.hypot(*(_dense(o["P"]) - c_[2]).T).min() - o["hw"] for o in ROADS if flat_road(o)) < .5: continue
                a, b, a1, b1 = at(i, .3), at(i + 1, .3), at(i, 1.45), at(i + 1, 1.45); y = lambda v, h: (v[0], H1(*v) + h, v[1]); q_ = [y(a, .3), y(b, .3), y(b1, .26), y(a1, .26)]; m.quad(*(q_ if np.cross(np.subtract(q_[1], q_[0]), np.subtract(q_[2], q_[0]))[1] > 0 else q_[::-1]), soil); m.beam(y(a1, .1), y(b1, .1), .18, .56, gr); nb += 1
                for e_ in ([i] if i == 1 else []) + ([i + 1] if i == len(Q) - 3 else []): m.beam(y(at(e_, .3), .1), y(at(e_, 1.5), .1), .18, .56, gr)
                v = (at(i, .85) + at(i + 1, .85)) / 2; k = (i + (g > 0)) % 5; bush("azalea" if k == 0 else "hedge", v[0], v[1], H1(*v) + .2, .52, 1.05, "#d8447f" if k == 0 else None, yaw=None if k == 0 else -math.atan2(T[i][1], T[i][0]))
        print("town stair bed", P[0].round(0).tolist(), nb)
def gate_yard():
    """선린문 계단 북쪽 옆: 벽돌 길과 계단 사이의 잔디 화단 — 화강석 턱과 자연석, 관목(사진 001)."""
    r = next(r for r in ROADS if r["name"] == "자유공원서로" and np.hypot(*(r["P"] - [217, -42]).T).min() < 5); R_ = _dense(r["P"]); e = []
    for z in np.linspace(-41.5, -35.6, 6):
        c = R_[np.argmin(abs(R_[:, 1] - z))]; e.append([min(c[0] - 3.75, 222.5), z])
    P = np.array([[204.2, -35.7], [210.0, -35.7]] + [[x, hill_z(x) - float(np.interp(x, [211.6, 216, 221.4], [4.9, 5.6, 6.3])) - .55] for x in np.linspace(213.6, max(214, e[-1][0]), 4)] + e[::-1][1:] + [[204.2, -41.5]], float)
    P = np.array([p for p in P if not BOCC[int(p[1] - OZ0), int(p[0] - OX0)]]); fill_poly(P, .2, mix(FOREST, FOREST2, .25), mix(FOREST, FOREST2, .75), step=.9)
    for a, b in zip(P, np.roll(P, -1, 0)):
        n = max(1, int(np.hypot(*(b - a)) / 1.2))
        for k in range(n): u, v = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; m.beam((u[0], H1(*u) + .08, u[1]), (v[0], H1(*v) + .08, v[1]), .2, .5, hexcol("#b9b5ab"))
    c = P.mean(0); g = np.random.default_rng(8)
    for k in range(26):
        q = P[k % len(P)] + (c - P[k % len(P)]) * g.uniform(.16, .5) + g.normal(0, .3, 2)
        if not pip(np.array([q[0]]), np.array([q[1]]), P)[0]: continue
        if k % 4 == 3: CORNER_.rock(m, (q[0], H1(*q) + .12, q[1]), (g.uniform(.4, .75), g.uniform(.3, .5), g.uniform(.35, .6)), g.uniform(0, 3), CORNER_.ROCKS[k % 2], np.random.default_rng(k))
        else: bush("azalea" if k % 4 == 0 else "shrub", q[0], q[1], H1(*q) + .12, g.uniform(.6, 1.0), .85, ("#d8447f" if k % 8 else "#f4eef0") if k % 4 == 0 else None)
    print("gate yard", P.round(1).tolist())
def mural_end():
    """삼국지 벽화거리 첫 벽돌 건물의 서쪽 옆벽: 창과 처마 띠, 거리 이름판."""
    a, b = np.array([147.6, 71.9]), np.array([145.9, 78.9]); t = (b - a) / np.hypot(*(b - a)); o = np.array([-1., -.24]) / np.hypot(1, .24); yw = f_yaw(o); g = max(H1(*(a + o)), H1(*(b + o))); L = np.hypot(*(b - a)); fr, gl = hexcol("#e4ddcc"), hexcol("#2f4a5c")
    for f_ in range(2):
        for k in range(3):
            q = a + t * L * (k + .5) / 3; y = g + (1.0, 4.95)[f_]
            if f_ == 0 and k == 1 or y + 1.6 > 30.5: continue
            B = Mesh(); B.box((0, 0, 0), (1.35, 1.6, .16), fr); B.box((0, .1, .05), (1.15, 1.4, .16), gl); B.box((0, .1, .1), (.07, 1.4, .13), fr); B.box((0, .85, .1), (1.15, .07, .13), fr); B.box((0, -.12, .08), (1.6, .13, .34), fr); B.box((0, 1.6, .06), (1.6, .2, .24), hexcol("#1f6f58")); place(MD, B, q[0], y, q[1], yw)
    c = (a + b) / 2; B = Mesh(); B.box((0, 3.05, .06), (L + .1, .26, .22), hexcol("#1f6f58")); B.box((0, 3.31, .06), (L + .1, .08, .3), hexcol("#d9a741")); B.box((0, 30.45 - g, .1), (L + .2, .3, .4), hexcol("#3f7a5a")); place(MD, B, c[0], g, c[1], yw)
    p = c + o * .2; SIGNS.append(dict(at=[float(p[0]), g + 4.05, float(p[1])], yaw=yw, w=4.6, h=.86, t="삼국지 벽화거리", bg="#7c1f1c", fg="#f2d480", edge="#d9a741", brush=True))
def corridor_clean():
    """벚꽃길 바닥과 배수로 위로 넘어온 덤불을 걷어 내요(사진 046: 벽 앞은 빈 회색 띠)."""
    R_ = _dense(CORR[0][0]); k0 = {FOL_BUSH.index(k) for k in ("azalea", "shrub", "grass")}; B = FOLIAGE["bushes"]; n0 = len(B)
    B[:] = [b for b in B if b[5] not in k0 or np.hypot(*(R_ - (b[0], b[2])).T).min() > 3.5 + b[3] * .75]; print("corridor cleaned", n0 - len(B))
town_stair_beds(); gate_yard(); mural_end(); corridor_clean()
garden_windows()
# D) 차이나타운 큰길 먹거리 수레. 진열대 앞을 열어 둬서 빵이 불투명한 유리에 가리지 않아요.
def food_cart(M, dumplings, body=False):
    face = hexcol("#a32221" if dumplings else "#165a53")
    trim = hexcol("#ffdda0")
    iron = hexcol("#352e2b")
    if body:   # 걷기 충돌 검사에 쓰는 본 장면에 몸체만 남겨요.
        M.box((0, 0.32, 0), (1.6, 0.68, 0.8), face)
        return
    M.box((0, 1, 0), (1.68, 0.08, 0.88), WOOD_D, top=GOLD2)
    for y in (0.37, 0.93):
        slab(M, -0.78, 0.78, y, y + 0.035, 0.40, 0.415, trim, bottom=False, top=False)
    cn_label(M, "화덕만두" if dumplings else "공갈빵", 0.67, 0.27, 0.36, 0.415, trim, weight=1.25)
    for sx in (-0.73, 0.73):
        for sz in (-0.32, 0.32):
            M.box((sx, -0.14, sz), (0.08, 0.46, 0.08), iron)
        M.box((sx, 1.08, 0), (0.055, 0.96, 0.055), iron)
    # 두 단짜리 대나무 찜통과 만두, 노릇한 공갈빵을 담은 나무 쟁반
    if dumplings:
        for x, h in ((-0.34, 1.24), (0.34, 1.37)):
            M.cyl((x, 0), 0.30, 0.30, 1.08, h, hexcol("#ce8746"), seg=14, top=WOOD_D)
            for y in ([h] if x < 0 else [h - 0.14, h]):
                M.cyl((x, 0), 0.31, 0.31, y - 0.035, y + 0.015, trim, seg=14, cap=False)
            for dx, dz in ((0, -0.13), (-0.125, 0.09), (0.125, 0.09)):
                lathe(M, x + dx, dz, [(0.095, h), (0.11, h + 0.045), (0.097, h + 0.09), (0.062, h + 0.125)], STONE_W, seg=10)
                M.cyl((x + dx, dz), 0.063, 0.02, h + 0.125, h + 0.14, STONE_W, seg=10, top=trim)
    else:
        M.box((0, 1.08, 0), (1.36, 0.06, 0.68), WOOD_R, top=WOOD_D)
        for i, (x, z) in enumerate(((-0.44, 0.11), (0, 0.11), (0.44, 0.11), (-0.22, -0.13), (0.22, -0.13))):
            lathe(M, x, z, [(0.155, 1.14), (0.19, 1.17), (0.20, 1.215), (0.18, 1.27), (0.12, 1.315)], GOLD2, seg=12,
                  cols=[GOLD2, GOLD2, hexcol("#e9b460" if i % 2 else "#da9743"), hexcol("#edb860")])
            M.cyl((x, z), 0.121, 0.052, 1.315, 1.33, hexcol("#edb860"), seg=12, top=trim)
    for k in range(6):
        x = -0.96 + k * 0.32
        c = trim if k % 2 else face
        M.quad((x, 2.10, -0.55), (x + 0.32, 2.10, -0.55), (x + 0.32, 1.95, 0.6), (x, 1.95, 0.6), c)
        # 줄무늬 차양 끝을 둥글게 말아요.
        hem = [(x + 0.16 - 0.16 * math.cos(t), 1.95 - 0.13 * math.sin(t), 0.6) for t in np.linspace(0, math.pi, 7)]
        for a, b in zip(hem, hem[1:]): M.tri((x + 0.16, 1.95, 0.6), a, b, c)
CARTS = [(build(food_cart, kind, body=True), build(food_cart, kind)) for kind in (True, False)]
# 건물 돌출부·기둥·가로등을 피해 길 가장자리에 놓아요. 위치 후보 주변만 검사해요.
cart_obstacles = {}
for mesh in (m, MD):
    points = np.asarray(mesh.p)
    points = points[(points[:, 0] > -35) & (points[:, 0] < 300) & (points[:, 2] < 185)]
    for x, y, z in points:
        cart_obstacles.setdefault((math.floor(x / 5), math.floor(z / 5)), []).append((x, y, z))

def cart_site(p, tangent, front, hw, lift):
    base = p - front * (hw - 1.0)
    ix, iz = np.floor(base / 5).astype(int)
    nearby = np.array([v for i in range(ix - 1, ix + 2) for j in range(iz - 1, iz + 2)
                       for v in cart_obstacles.get((i, j), ())])
    for shift in (0, 0.6, -0.6, 1.2, -1.2, 1.8, -1.8):
        for inset in (0, 0.35, 0.65):
            if hw - 1.0 - inset < 1.65: continue
            q = base + tangent * shift + front * inset
            y = H1(*q) + lift
            if nearby.size:
                delta = nearby[:, ::2] - q
                hit = (abs(delta @ tangent) < 1.04) & (abs(delta @ front) < 0.72)
                if np.any(hit & (nearby[:, 1] > y + 0.22) & (nearby[:, 1] < y + 2.35)): continue
            if BOCC[int(q[1] - OZ0), int(q[0] - OX0)]: continue
            return q, y
    return None

ncart = 0
for road_idx, r in enumerate(ROADS):
    if r["name"] not in ("차이나타운로", "차이나타운로44번길") or r["kind"] in ("steps", "stairs") or r["hw"] < 3.0: continue
    T, N = normals(r["P"]); L_ = 0.0
    for i in range(1, len(r["P"])):
        L_ += float(np.hypot(*(r["P"][i] - r["P"][i - 1])))
        if L_ < 60: continue
        L_ = 0.0; p = r["P"][i]
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1) or p[0] < -30: continue
        sd = 1 if (i // 7) % 2 else -1
        # 수레의 +z 면이 도로 중앙을 향하도록 돌리고 보도 높이를 더해요.
        front = -sd * N[i]
        lift = LAYER[road_style(r)] + 0.004 * (road_idx % 7) - (0.008 if r["hw"] > 3.5 else 0)
        site = cart_site(p, T[i], front, r["hw"], lift)
        if site is None:
            front = -front
            site = cart_site(p, T[i], front, r["hw"], lift)
        if site is None: continue
        q, cart_y = site
        for layer, part in zip((m, MD), CARTS[ncart % 2]):
            place(layer, part, q[0], cart_y, q[1], yaw=math.atan2(*front))
        if ncart%2==0 and q[0]<155: STEAM.append([float(q[0]),cart_y+1.52,float(q[1])])
        ncart += 1
del cart_obstacles, points
print("food carts", ncart)
# F) 표지판의 몸체는 걷기 격자에 포함하고 글씨는 makeSigns로 그려요.
def info_board(M):
    navy, brass = hexcol("#193e42"), hexcol("#d9b670")
    for sx in (-0.55, 0.55):
        M.box((sx, -0.32, 0), (0.08, 2.22, 0.08), navy)
        M.box((sx, 0.77, 0), (0.1, 0.09, 0.1), brass)
    slab(M, -0.66, 0.66, 0.9, 1.9, -0.055, 0.055, navy, back=True)
    slab(M, -0.7, 0.7, 1.9, 1.95, -0.1, 0.1, brass, back=True)

BOARD = build(info_board)
for x,z,yaw,up,down in [
    (393.6,-5.4,-2.05,"중앙광장 · 구락부","한미수교 기념탑"),
    (411.9,66.4,-.62,"맥아더 동상","제물포구락부"),
    (392.7,86.8,-.62,"자유공원","구락부 2층 ↑"),
    (384.9,96.8,-.62,"자유공원","구락부 2층 ↑")]:
    y=H1(x,z)
    place(m,BOARD,x,y,z,yaw=yaw)
    for angle,title in ((yaw,up),(yaw+math.pi,down)):
        SIGNS.append(dict(at=[x+.08*math.sin(angle),y+1.4,z+.08*math.cos(angle)],yaw=angle,
                          w=1.23,h=.89,t=title,s="자유공원 남쪽 산책길",bg="#24463c",fg="#fff6d2",edge="#cfac61"))
for name,d in [("club-foot",0),("club-fork",13.8),("club-top",CLUB_LEN)]:
    x,z=CLUB_FOOT+d*CLUB_AXIS
    SPOT[name]=(float(x),float(np.interp(d,CLUB_RUN,CLUB_LEVEL))+.17,float(z))
# 표지판은 길 밖, 양방향 모두 읽을 수 있게 설치해요.
for x,z,up,down in [
    (143.1,-24.8,"황제의 계단 →","← 인천역 · 중화가"),
    (157.4,-30.95,"황제의 계단","차이나타운"),
    (208.2,-34.9,"선린문 · 자유공원","황제의 계단"),
    (269.9,-30.25,"자유공원 · 기념탑","선린문 · 차이나타운"),
    (290.4,-25.0,"기념탑 ↖","차이나타운 ↘")]:
    y = H1(x,z)
    yaw = 0 if x<150 else -math.pi/2
    place(m,BOARD,x,y,z,yaw=yaw)
    for turn,title,sub in [(0,up,"차이나타운  →  자유공원"),(math.pi,down,"자유공원  →  차이나타운")]:
        angle=yaw+turn
        SIGNS.append(dict(at=[x+.08*math.sin(angle),y+1.4,z+.08*math.cos(angle)],yaw=angle,w=1.23,h=.89,
                          t=title,s=sub,bg="#164740",fg="#fff6d2",edge="#cfac61"))
# 지형을 갱신할 때 자동 산책과 인접 모형도 같은 높이를 사용한다.
SPOT["mac-base"] = (float(MAC[0]), float(Y_MAC), float(MAC[1]))
for key,(x,z) in {
    "west-fork": (285.3,-23.7), "west-turn": (294,-36.4), "west-square": (306,-39),
    "west-ramp": (328,-32), "park-east": (366,-17), "garden-foot": GARDEN_FOOT,
    "garden-top": GARDEN_TOP, "garden-path": GARDEN_TOP + 22*GARDEN_AXIS,
}.items():
    SPOT[key]=(float(x),H1(x,z)+.14,float(z))
for name,x in [("emperor",157.09), ("seonrin",225.44), ("park-west",270.03)]:
    SPOT[name]=(x,H1(x,hill_z(x))+.2,float(hill_z(x)))
for key, tgt, title, hint in (
    ("p-sjr-start", SJR, "석정루", "나선 계단 위로 펼쳐지는 바다"),
    ("p-start", MON, "한미수교 100주년 기념탑", "여덟 개의 날을 올려다보세요"),
    ("p-mac-start", MAC, "맥아더 장군 동상", "동상 앞 인천항 전망"),
    ("p-club-start", np.array(SPOT["p-club"])[::2], "제물포구락부", "1901년에 지은 벽돌 건물"),
    ("p-first", None, "자유공원", "1888년에 문을 연 만국공원"),
):
    sp_ = np.array(SPOT[key])[::2]
    d_ = tgt - sp_ if tgt is not None else np.array([0., -1.])
    d_ /= np.linalg.norm(d_)
    # 길 옆에서 진입 지점을 비스듬히 바라봐요. 판과 글씨의 정면은 모두 로컬 +Z.
    q = sp_ + np.array([-d_[1], d_[0]]) * 2.6 + d_ * 2.0
    if key == "p-first": q = min((sp_ + r_ * np.array([math.cos(a_), math.sin(a_)]) for r_ in np.arange(2.2, 6, .2) for a_ in np.arange(0, 6.28, .2)), key=lambda v: abs(np.hypot(*(v - sp_)) - 3.2) + 50 * (SHEET.own.distance(shapely.Point(v)) < .45 or SHEET.nearU.distance(shapely.Point(v)) < .45) + 3 * abs(H1(*v) - H1(*sp_)) + (v[1] > sp_[1]) * 2)      # 벽돌 길 위가 아니라 길섶에
    front = (sp_ - q) / np.linalg.norm(sp_ - q)
    yaw = math.atan2(*front)
    y = H1(*q)
    place(m, BOARD, q[0], y, q[1], yaw=yaw)
    x, z = q + front * 0.075
    SIGNS.append({"at": [x, y + 1.4, z], "yaw": yaw, "w": 1.22, "h": 0.88,
                  "t": title, "s": hint, "bg": "#fffae9", "fg": "#143c40", "edge": "#c79a55"})
    SIGNS.append(dict(SIGNS[-1], at=[q[0] - front[0] * .075, y + 1.4, q[1] - front[1] * .075], yaw=yaw + math.pi))      # 뒤에서도 읽혀요
# H) 비둘기 떼: 기념탑 광장 · 중앙광장 · 맥아더 동상 마당
PIG = [hexcol("#8d8f9a"), hexcol("#9a9ca6"), hexcol("#7f8290")]
for flock, (c_, n_) in enumerate((((MON[0] - 6, MON[1] + 5), 9), ((414.0, 42.0), 10), ((MAC[0] - 10, MAC[1] + 6), 8))):
    for k in range(n_):
        q = np.array(c_) + _cr.normal(0, 1.8, 2); y = H1(*q); a_ = _cr.uniform(0, 6.28)
        # 기념탑 광장은 공원 땅보다 1.15m 낮아요. 통로·조각·담에서 떨어져 모이를 쪼게 해요.
        if flock == 0:
            q = MON + [-6 + 1.8 * math.cos(k*2.4), 5 + 1.55 * math.sin(k*2.4)]
            y = Y_MON - JPK.GND + JPK.PLZ
        else: y += .105                                                                             # 흙이 아니라 포장 위에 서요
        def bird_point(u, h, v=0.):
            return (q[0]+u*math.cos(a_)-v*math.sin(a_),y+h,q[1]+u*math.sin(a_)+v*math.cos(a_))
        feather = PIG[k%3]
        dark, slate, bill = hexcol(("#6f7686", "#7d8494", "#5c6373")[k%3]), hexcol("#4e5767"), hexcol("#a9665a")
        ellipsoid(MD, bird_point(0,.168), (.135,.082,.08), -a_, feather, n=9,k=6)
        ellipsoid(MD, bird_point(-.165,.148), (.10,.017,.045), -a_, slate, n=8,k=4)
        ellipsoid(MD, bird_point(.098,.232), (.046,.075,.046), -a_, hexcol(("#55776d", "#6b5f80")[k%2]), n=8,k=4); sphere(MD, *bird_point(.118,.308), .043, hexcol("#5f687a"), seg=9,rings=5)
        MD.beam(bird_point(.152,.304),bird_point(.188,.290),.016,.016,hexcol("#3c4048"))
        for side in (-1,1):
            ellipsoid(MD,bird_point(-.045,.172,side*.06),(.125,.056,.032),-a_,dark,n=7,k=4)
            MD.beam(bird_point(.005,.105,side*.034),bird_point(.015,.008,side*.034),.014,.014,bill); MD.beam(bird_point(-.02,.006,side*.034),bird_point(.06,.006,side*.034),.026,.01,bill)
            sphere(MD,*bird_point(.130,.316,.038*side),.0095,hexcol("#c0542c"),seg=5,rings=3)
            for b_ in (-.05,-.1): MD.beam(bird_point(b_,.212,side*.076),bird_point(b_-.03,.15,side*.095),.02,.008,slate)

# ── 사람들 ────────────────────────────────────────────────────────────
# 제물량로 찻길 위(횡단보도 둘레)에 뽑힌 사람은 차가 뚫고 지나가요 → 패루 쪽 횡단보도 끝 보도에서 신호를 기다리게 옮겨요.
# 자리는 찻길 기준(t = JUNCTION 에서 찻길 따라, co = 찻길 가운데에서 동쪽으로): 줄무늬 띠(t -2.90 ~ 2.06) 양옆 바깥,
# 난간 끝 기둥(t ±3.7 부터, co 7.62)과 패루 돌받침 사이 보도. 패루가 찻길과 12° 비스듬해서 패루 축으로 잡으면 찻길·줄무늬 끝에 걸려요.
# 한 자리에 한 사람만(앞뒤 0.8 m 넘게), 줄무늬를 건너 패루로 걷는 길은 비워요. 높이는 그 자리 보도 윗면을 모형에서 직접 읽어요.
_cf = np.array(gt, float) / np.linalg.norm(gt); _cf = -_cf if _cf @ (JUNCTION - np.array(gp)) < 0 else _cf   # 패루 → 찻길 쪽
_cl = np.array([-_cf[1], _cf[0]])
CW0 = JUNCTION - ROAD_AXIS * .42                                                                    # 횡단보도 가운데(줄무늬와 같은 축)
CW_SLOTS = [(t_, co_, back_, JUNCTION + ROAD_AXIS * t_ + ROAD_EAST * co_) for t_, co_, back_ in
            ((-3.3, 8.1, 0), (-3.45, 8.95, 1), (2.6, 8.0, 0), (-3.35, 9.8, 2))]   # 남쪽(t+)은 난간·돌받침 사이가 좁아 한 자리만
def _cw_check():
    """기다리는 자리가 찻길·줄무늬·패루 돌받침·난간 기둥과 겹치지 않는지 만들 때 확인해요(어기면 멈춰요)."""
    posts = [JUNCTION + ROAD_EAST * 7.62 + ROAD_AXIS * s_ * t_ for s_ in (-1, 1) for t_ in np.arange(3.7, 16.5, 1.6)]
    bases = [(s_ * 2.9, .625, .85) for s_ in (-1, 1)] + [(s_ * 6.1, .75, .875) for s_ in (-1, 1)]            # (옆 l, 반너비, 반깊이) — chinatown_gates.first_gate
    for k_, (t_, co_, _, q_) in enumerate(CW_SLOTS):
        rel = q_ - np.array(gp, float); l_, d_ = float(rel @ _cl), float(rel @ _cf)
        gap_b = min(math.hypot(max(0., abs(l_ - bl) - bw), max(0., abs(d_) - bd)) for bl, bw, bd in bases)
        gap_p = min(float(np.hypot(*(q_ - pp))) for pp in posts)
        gap_o = min([float(np.hypot(*(q_ - o_[3]))) for o_ in CW_SLOTS if o_ is not CW_SLOTS[k_]])
        print(f"crosswalk slot t {t_:+.2f} co {co_:.2f} -> ({q_[0]:.2f}, {q_[1]:.2f}) base {gap_b:.2f} post {gap_p:.2f} other {gap_o:.2f}")
        assert co_ >= 7.9 and (t_ <= -2.9 - .3 or t_ >= 2.06 + .25), "자리가 찻길이나 줄무늬 위예요"
        assert gap_b >= .5 and gap_p >= .45 and gap_o >= .8, "자리가 돌받침·난간 기둥·다른 사람과 너무 가까워요"
_cw_check()
_SURF = []
def surface_y(x, z, near):
    """(x, z) 를 덮는 눕힌 면 가운데 near 둘레(아래 1 m ~ 위 0.6 m)의 가장 높은 윗면 높이. 없으면 None.
    처음 부를 때의 m·MD 면을 봐요(다 쓰면 _SURF.clear() 로 비워요). 큰 삼각형도 놓치지 않게 삼각형 테두리 상자로 골라요."""
    if not _SURF:
        for M_ in (m, MD):
            P_ = np.asarray(M_.p, np.float32); I_ = np.asarray(M_.i, np.int64).reshape(-1, 3)
            X_, Z_ = P_[:, 0][I_], P_[:, 2][I_]; _SURF.append((P_, I_, X_.min(1), X_.max(1), Z_.min(1), Z_.max(1)))
    best = None
    for P_, I_, x0_, x1_, z0_, z1_ in _SURF:
        T_ = I_[(x0_ <= x + 1e-4) & (x1_ >= x - 1e-4) & (z0_ <= z + 1e-4) & (z1_ >= z - 1e-4)]
        if not len(T_): continue
        A, B, C_ = (P_[T_[:, j]].astype(float) for j in range(3))
        v0, v1, v2 = B[:, [0, 2]] - A[:, [0, 2]], C_[:, [0, 2]] - A[:, [0, 2]], np.array([x, z]) - A[:, [0, 2]]
        den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]; ok = np.abs(den) > 1e-9; dd = np.where(ok, den, 1.0)
        u = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / dd; v = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / dd
        y = A[:, 1] + u * (B[:, 1] - A[:, 1]) + v * (C_[:, 1] - A[:, 1])
        nrm = np.cross(B - A, C_ - A); ny = np.abs(nrm[:, 1]) / (np.linalg.norm(nrm, axis=1) + 1e-12)
        sel = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (ny > .7) & (y < near + .6) & (y > near - 1.0)
        if sel.any(): yy = float(y[sel].max()); best = yy if best is None else max(best, yy)
    return best
def people_on(r, n, spread=0.8):
    T, N = normals(r["P"])
    for _ in range(n):
        i = rnd.i(len(r["P"])); p = r["P"][i] + N[i] * rnd.u(-r["hw"] * spread, r["hw"] * spread)
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1): continue
        yaw = -math.atan2(T[i][1], T[i][0]) + rnd.pick([0.0, np.pi]) + rnd.u(-0.4, 0.4)
        cw_ = p - CW0; co_, ct_ = float(cw_ @ ROAD_EAST), float(cw_ @ ROAD_AXIS); mm_ = m; moved_ = False
        if abs(co_) < 7.9 and abs(ct_) < 14:
            if CW_SLOTS:                                                                               # 가장 가까운 쪽 자리, 같은 쪽이면 앞줄부터 (t 는 둘 다 JUNCTION 기준)
                k_ = min(range(len(CW_SLOTS)), key=lambda j: abs(CW_SLOTS[j][0] - (ct_ - .42)) + .3 * CW_SLOTS[j][2]); p = CW_SLOTS.pop(k_)[3]
                yaw = math.atan2(ROAD_EAST[1], -ROAD_EAST[0]) + .25 * math.sin(p[0] * 2.1 + p[1])            # 찻길(역) 쪽을 봐요
                i = int(np.argmin(np.hypot(*(r["P"] - p).T))); moved_ = True
            else: mm_ = Mesh()                                                                         # 자리가 다 찼으면 세우지 않아요(뽑기 순서는 그대로 — 다른 사람·나무 자리가 안 바뀌게)
        st_ = road_style(r); o_ = abs(float((p - r["P"][i]) @ N[i])); main_ = r["name"] == "차이나타운로44번길" and np.ptp(r["P"][:, 0]) > 120
        edge_ = (min(1.75, r["hw"] * .42) if main_ else min(2.7, r["hw"] * .62)) + .44
        y_ = H1(*p) + LAYER.get(st_, .06) + (.085 if st_ == "sett" and r["hw"] > 3 and o_ > edge_ else 0)
        if moved_:
            sy_ = surface_y(float(p[0]), float(p[1]), y_); print("crosswalk waiter", np.round(p, 2).tolist(), "y", round(y_, 3), "->", None if sy_ is None else round(sy_, 3))
            if sy_ is not None: y_ = sy_
        crowd_person(mm_, p[0], p[1], yaw, rnd, y=y_)
people_on(MAIN, 26)
_SURF.clear()                                                                                       # 높이 읽기용 면 복사본은 이제 필요 없어요(메모리)
for nm, n in (("차이나타운로", 14), ("차이나타운로55번길", 8), ("신포로23번길", 14), ("신포로27번길", 6)):
    _rs = [r for r in ROADS if r["name"] == nm and r["kind"] != "steps"]                                 # 계단 위에는 서 있는 사람을 두지 않아요(걷는 길을 막지 않게)
    for r in _rs: people_on(r, n // max(1, len(_rs)) + 1)
for k in range(6):                                                                                      # 계단을 오르내리는 사람
    s = rnd.u(1, STAIR_LEN - 1); p, d = stair_at(s); nn = np.array([-d[1], d[0]]); q = p + nn * rnd.u(-1.2, 1.2)
    if s > PLZ_S - .4: q = p + nn * 2.9 * (1 if (q - p) @ nn > 0 else -1)
    crowd_person(m, q[0], q[1], -math.atan2(d[1], d[0]) + rnd.pick([0.0, np.pi]), rnd, y=stair_h(s))
for k in range(6): crowd_person(m, -70 + rnd.u(-3, 3), rnd.u(-60, 0), rnd.u(0, 6), rnd, y=0.06)

if os.environ.get("PROBE"):                                                                           # 디버그: 걷기 칸을 막는 세로 면 찾기 (PROBE="x,z")
    px_, pz_ = map(float, os.environ["PROBE"].split(",")); Pp = np.array(m.p, float); Ii = np.array(m.i).reshape(-1, 3)
    A, B, Cc = Pp[Ii[:, 0]], Pp[Ii[:, 1]], Pp[Ii[:, 2]]; nrm = np.cross(B - A, Cc - A); ln = np.linalg.norm(nrm, axis=1) + 1e-12; ny = np.abs(nrm[:, 1]) / ln
    mnx = np.minimum(np.minimum(A[:, 0], B[:, 0]), Cc[:, 0]); mxx = np.maximum(np.maximum(A[:, 0], B[:, 0]), Cc[:, 0])
    mnz = np.minimum(np.minimum(A[:, 2], B[:, 2]), Cc[:, 2]); mxz = np.maximum(np.maximum(A[:, 2], B[:, 2]), Cc[:, 2])
    sel = (mnx < px_ + 0.3) & (mxx > px_ - 0.3) & (mnz < pz_ + 0.3) & (mxz > pz_ - 0.3) & (ny < 0.35)
    for k in np.flatnonzero(sel)[:40]:
        print("PROBE wall", np.round([A[k], B[k], Cc[k]], 2).tolist(), "ny", round(float(ny[k]), 2))
    sys.exit(0)
out = sys.argv[1] if len(sys.argv) > 1 else "chinatown.glb"
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
SAVED_AT = len(m.p), len(MD.p)                                                                        # 저장은 맨 뒤 정리(clear_paved · far_boxes) 다음에 해요

# ── 움직이는 것 ────────────────────────────────────────────────────────
# 걷는 사람: 땅 높이를 따라 걸어요(ground) — 큰길 오르막, 벽화거리, 개항장 거리, 계단
def walk_line(r, x_from, length):
    i = int(np.argmin(abs(r["P"][:, 0] - x_from))); T, N = normals(r["P"]); p = r["P"][i] + N[i] * rnd.u(-r["hw"] * 0.5, r["hw"] * 0.5)
    return (float(p[0]), float(p[1]), -math.atan2(T[i][1], T[i][0]), length, float(r["h"][i]))
WL = []
for x in (-34, -20, -5, 10, 25, 40, 55, 70, 85, 100): WL.append(walk_line(MAIN, x, rnd.u(18, 34)))
for x in (60, 95, 125): WL.append(walk_line(mr, x, 22.0))
for r in [r for r in ROADS if r["name"] == "신포로23번길"]:
    for x in (175, 215, 255, 295):
        if r["P"][:, 0].min() < x < r["P"][:, 0].max(): WL.append(walk_line(r, x, 30.0))
_, d0 = stair_at(2.0); p0, _ = stair_at(2.0); WL.append((float(p0[0]) + 1.2, float(p0[1]), -math.atan2(d0[1], d0[0]), 30.0, stair_h(2.0)))
_, d1 = stair_at(PLZ_S - 1); p1, _ = stair_at(PLZ_S - 1); WL.append((float(p1[0]) - 1.2, float(p1[1]), -math.atan2(d1[1], d1[0]) + np.pi, 18.0, stair_h(PLZ_S - 1)))
WL.append((-69.0, -60.0, -np.pi / 2, 50.0, 0.06)); WL.append((-66.0, 0.0, np.pi / 2, 50.0, 0.06))
for Q in sorted(PPATHS, key=len, reverse=True)[:5]:                                                 # 자유공원 산책길을 걷는 사람들
    T_, _ = normals(Q); i = len(Q) // 3; L = min(18.0, float(np.hypot(*(Q[min(len(Q) - 1, i + 12)] - Q[i]))))
    if L > 8: WL.append((float(Q[i][0]), float(Q[i][1]), -math.atan2(T_[i][1], T_[i][0]), L, H1(*Q[i])))
for k, (x, z, yaw, L, y) in enumerate(WL):
    add_walkers(PARTS, [(x, z, yaw, L)], rnd, y=y + 0.04, prefix=f"w{k}_", ground=True)

# 자동차: 제물량로를 따라 굽은 길로 달려요(path). 오른쪽 통행 — 남쪽으로 가는 차는 서쪽 차선.
JM = [r for r in ROADS if r["name"] == "제물량로" and r["kind"] == "primary"]
segs = [r["P"] for r in JM]
chain = list(min(segs, key=lambda P: min(P[0][1], P[-1][1])))
if chain[0][1] > chain[-1][1]: chain = chain[::-1]
used = {id(min(segs, key=lambda P: min(P[0][1], P[-1][1])))}
while True:
    end = np.array(chain[-1]); best = None
    for P in segs:
        if id(P) in used: continue
        for Q in (P, P[::-1]):
            dd = np.hypot(*(Q[0] - end))
            if dd < 3.0 and (best is None or dd < best[0]): best = (dd, Q, P)
    if best is None: break
    used.add(id(best[2])); chain += list(best[1][1:])
CH = np.array(chain); CH = CH[(CH[:, 1] > -330) & (CH[:, 1] < 212)]
CH = resample(CH.tolist(), 4.0); T, N = normals(CH)
CHY = smooth(H(CH[:, 0], CH[:, 1]), 5, 2)
CAR = {}
for name, kind, col in (("car_w", "sedan", "#eceeef"), ("car_s", "sedan", "#a9aeb4"), ("car_k", "sedan", "#26292e"), ("car_b", "sedan", "#2f4f7f"),
                        ("car_r", "sedan", "#9e2b2b"), ("taxi", "taxi", "#d98a3a"), ("bus", "bus", "#2f8fd0"), ("bus_g", "bus", "#3f9a5a")):
    CAR[name] = build(car, kind, hexcol(col))
zone = [-63.0, CWZ - 3.0, -45.0, CWZ + 3.0]
for li, (off, rev, names, spd) in enumerate(((-5.0, False, ["bus", "car_w", "taxi", "car_s", "bus_g", "car_k", "taxi"], 9.0),
                                             (-1.8, False, ["car_k", "car_s", "taxi", "car_r", "car_w", "car_b"], 11.0),
                                             (1.8, True, ["car_b", "taxi", "car_w", "car_s", "car_r", "car_k"], 11.5),
                                             (5.0, True, ["bus_g", "car_s", "car_k", "taxi", "bus", "car_w"], 8.5))):
    # 북→남으로 갈 때 진행 방향 오른쪽 = 서쪽. N 은 (−Tz, Tx) 라 남쪽으로 갈 때 동쪽을 가리켜요 → 남행은 off < 0 쪽.
    pts = CH + N * off; ys = CHY
    if rev: pts, ys = pts[::-1], ys[::-1]
    path = [[round(float(p[0]), 2), round(float(y), 2), round(float(p[1]), 2)] for p, y in zip(pts, ys)]
    sl = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    k_cw = int(np.argmin(abs(pts[:, 1] - CWZ) + 1e3 * (abs(pts[:, 0] + 55) > 15))); stop = float(sl[k_cw]) - 4.5
    for j, nm in enumerate(names):
        PARTS.append((f"drv{li}_{j}", nm, CAR[nm], tuple(path[0]), 0.0, {"kind": "drive", "path": path, "speed": spd, "phase": (j + 0.37 * li) / len(names),
                      "half": 5.5 if nm.startswith("bus") else 2.3, "lane": li, "stop": round(stop, 2), "zone": zone}))

def sp(p): return [round(float(p[0]), 2), round(float(p[1]), 2), round(float(p[2]), 2)]
HONGYE_INFO = HONGYE_.make(m, MD, globals()) if HONGYE else None                                   # 홍예문 가는 길: 땅·문·절개지·계단·집·나무·차·사람·밤빛
SPOTS = {k: sp(v) for k, v in SPOT.items()}
xs_ = [b for b in (OX0, OX1)]; zs_ = [OZ0, OZ1]
# 먼 풍경: 자유공원(해발 약 60 m)에서 서쪽으로 인천항·월미도·영종도 바다가 내려다보여요. 자리는 실제 위·경도에서 장면 미터로 바꿨어요(어림).
#   바다: 인천역 서쪽 북성포구 바깥 · 북쪽 만석·화수부두 바깥, 남서쪽 내항 부두(땅)는 비워요. 월미도(월미산 약 105 m) · 작약도 · 영종도 산줄기 · 내항 크레인.
SEA = [[-560, -360], [-300, -520], [300, -950], [700, -1200], [1400, -1650], [2600, -2400], [2600, -6200], [-6500, -6200], [-6500, 6000], [-950, 6000], [-950, 150], [-560, 150]]
FAR = {"from": [330, 0], "seaY": -1.8, "sea": SEA, "seaCell": 150, "craneScale": 1.5,
       "islands": [{"x": -1640, "z": 100, "rx": 430, "rz": 640, "h": 104, "color": "#4f7a45"},
                   {"x": -2830, "z": -2300, "rx": 200, "rz": 150, "h": 45, "color": "#56704f"},
                   {"x": -5300, "z": -3200, "rx": 900, "rz": 700, "h": 130, "color": "#6f8a83"}, {"x": -6100, "z": -2300, "rx": 1300, "rz": 900, "h": 250, "color": "#6f8a83"},
                   {"x": -5600, "z": -600, "rx": 1000, "rz": 900, "h": 120, "color": "#6f8a83"}, {"x": -5500, "z": 1300, "rx": 1000, "rz": 1100, "h": 90, "color": "#6f8a83"},
                   {"x": -5900, "z": 3300, "rx": 1300, "rz": 1000, "h": 70, "color": "#6f8a83"}],
       "cranes": [[-905, 260, 1.5708], [-905, 420, 1.5708], [-905, 590, 1.5708], [-905, 780, 1.5708], [-905, 960, 1.5708]]}
def _clamp(P):
    Q = []
    for x, z in P:
        q = [max(-1990, min(1990, x)), max(-1990, min(1990, z))]
        if not Q or q != Q[-1]: Q.append(q)
    return Q[:-1] if Q[0] == Q[-1] else Q
# 밤 조명: 기념탑은 광장 네 귀퉁이에서 날을 비추는 투광등(실제 자유공원도 밤에 탑과 산책로를 밝혀요), 석정루·연오정·선린문 처마 불빛
_mon_y = Y_MON + 0.3
NIGHT = {"glow": GLOW, "spots": [{"at": [float(MON[0] + sx * 9), _mon_y, float(MON[1] + sz * 9)], "to": [float(MON[0]), _mon_y + 14, float(MON[1])], "color": "#cfe6ff", "power": 1.0}
                                 for sx, sz in ((-1, -1), (1, 1), (-1, 1), (1, -1))],              # 앞 둘(대각선)만 진짜 빛: 양쪽 무리를 다 비춰요
         "warm": [[float(SJR[0]), Y_SJR + 6.9, float(SJR[1])], [float(YEO[0]), Y_YEO + 3., float(YEO[1])], [float(gp[0]), gh + 6.5, float(gp[1])]]}
if HONGYE_INFO: NIGHT["gate"] = HONGYE_INFO["gate"]; print("harborDrop", json.dumps(HONGYE_INFO["drop"]))
print("night glows", {k: len(v) for k, v in GLOW.items()})
def occ_mark(q, r): OCC[int(q[1] - OZ0) - r:int(q[1] - OZ0) + r + 1, int(q[0] - OX0) - r:int(q[0] - OX0) + r + 1] = True
LIGHT_FOREST = []
NIGHT["art"] = PLAZA_.night(globals(), PLAZA_OUT)                                                     # 자유공원 야간경관(walk-night.js)
def on_yard(x, z):                                                                                    # 연오정 앞 벽돌 마당
    for a, b, w in YARD_Y:
        t = (b - a) / np.hypot(*(b - a)); q = np.array([x, z]) - a
        if -1 < q @ t < np.hypot(*(b - a)) + 1.2 and abs(q[0] * t[1] - q[1] * t[0]) < w + .6: return True
    return False
def woodland_sites():
    # 나무 아래에도 심되 도로, 시설물, 계단 옆 보행 공간을 비운다.
    rng=np.random.default_rng(19570915)
    u,v=np.meshgrid(np.arange(225,554,2.4),np.arange(-139,126,2.4))
    q=np.column_stack((u.ravel(),v.ravel()))+rng.uniform(-.92,.92,(u.size,2))
    x,z=q[pip(*q.T,PARK_POLY)].T
    d,_,hw,_=nearest_road(x,z)
    dist=np.minimum(near_path(x,z)-1.25,d-hw)
    dist=np.where((x>225)&(x<272),np.minimum(dist,np.abs(z-hill_z(x))-1.65),dist)
    near_court=np.logical_or.reduce([NEAR_MON(x+a,z+b) for a in (-1.7,0,1.7) for b in (-1.7,0,1.7)])            # 풀잎 끝이 기념탑 마당 담을 뚫지 않게
    dist=np.minimum(dist,shapely.distance(shapely.points(x,z),shapely.union_all([SHEET.S,SHEET.feet,*[p_ for p_,_ in CORNER_.SOLIDS]]))-.12)                  # 담과 계단 옆막이 앞뒤도 비워, 덤불이 담 앞 허공에 걸리지 않게 해요
    good=(dist>1.26)&(dist<20)&~near_court
    _bb=np.array([[b_[0],b_[2],b_[3]+(1.5 if FOL_BUSH[b_[5]]=="bed" else .55)] for b_ in FOLIAGE["bushes"] if b_[0]>215]+[[*map(float,p_),1.7] for p_ in CORNER_.BOULDERS])                # 이미 심은 화단·덤불·바위와 겹치지 않게
    for i_ in range(0,len(x),400): good[i_:i_+400]&=(np.hypot(x[i_:i_+400,None]-_bb[None,:,0],z[i_:i_+400,None]-_bb[None,:,1])>_bb[None,:,2]).all(1)
    good&=shapely.distance(shapely.points(x,z),shapely.union_all([SHEET.S,SHEET.feet,LAYOUT_.HUT,LAYOUT_.WC_HOLE]))>.5      # 쉼터·어귀의 포장과 화장실 위에는 풀을 심지 않아요
    for bx_,bz_,fx_,fz_,bw_ in PLAZA_.BENCHES:                                                          # 걸상과 앉을 자리를 덮지 않게
        good&=~((np.abs((x-bx_)*fz_-(z-bz_)*fx_)<bw_/2+1.3)&(np.abs((x-bx_)*fx_+(z-bz_)*fz_-.85)<2.1))
    def sample(x,z):
        # clear_tread 이후의 실제 지형 삼각형에서 높이를 읽는다.
        if SHEET.zone_[min(max(int((z-SHEET.gz0)*2),0),SHEET.zone_.shape[0]-1),min(max(int((x-SHEET.gx0)*2),0),SHEET.zone_.shape[1]-1)]: return H1(x,z)                  # 길 둘레에 북돋운 흙 위
        a,b=(x-IX0)/GROUND_CELL,(z-GROUND_Z0)/GROUND_CELL
        i,j=int(a),int(b)
        a-=i; b-=j
        y=ground_heights[j:j+2,i:i+2]
        return y[0,0]*(1-max(a,b))+y[1,1]*min(a,b)+y[1,0]*max(0,b-a)+y[0,1]*max(0,a-b)
    sites=[]
    for i in np.flatnonzero(good):
        a,b=x[i],z[i]
        delta=np.array([a,b])-CLUB_FOOT
        if by_porch(delta@CLUB_AXIS,delta@CLUB_SIDE): continue
        ix,iz=int(a-OX0),int(b-OZ0)
        if (BOCC[iz-1:iz+2,ix-1:ix+2].any() or PLAZOCC[iz-1:iz+2,ix-1:ix+2].any()
                or not PARKOCC[iz,ix] or VIEW_CUT(a,b)): continue
        if np.linalg.norm([a-SJR[0],b-SJR[1]])<10 or np.linalg.norm([a-424,b-51])<5: continue
        if np.linalg.norm([a-YEO[0],b-YEO[1]])<6.6 or abs(a-MAC[0]+1)<9 and abs(b-MAC[1])<10: continue
        if square_gap(np.array([a]),np.array([b]))[0]<2.4: continue
        _q=np.array([a,b])-GARDEN_FOOT
        if -1<_q@GARDEN_AXIS<GARDEN_RUN+.6 and abs(_q@GARDEN_SIDE)<13.4: continue
        # 숲 안은 군락 사이로 낙엽 바닥이 보이도록 간격을 둔다.
        patch=math.sin(.28*a+.19*b)*math.cos(.24*b-.06*a)
        if rng.random()>(.94 if dist[i]<5 else .57)+.41*patch+(.3 if a>436 and b>24 else 0): continue                    # 동쪽 벽돌길 옆 언덕은 더 빽빽하게
        dx=sample(a+.5,b)-sample(a-.5,b)
        dz=sample(a,b+.5)-sample(a,b-.5)
        if math.hypot(dx,dz)>(1.5 if a>436 and b>24 else 1.25): continue
        if -1<delta@CLUB_AXIS<CLUB_LEN+1.5 and abs(delta@CLUB_SIDE)<3.5 or on_yard(a,b): continue
        sites.append([round(float(t),2) for t in (a,sample(a,b),b,dx,dz,dist[i])])
    print("woodland sites",len(sites))
    return sites

def move_post(t, dx, dy, dz):
    """나무 한 그루를 옮길 때, 걷는 길 계산에 쓰는 줄기 기둥도 함께 옮겨요."""
    mm_, a, b = POSTS[t]
    for k in range(a, b): mm_.p[k] = np.array(mm_.p[k], float) + [dx, dy, dz]
def step_aside(kept):
    """덤불·풀·나무가 포장이나 계단, 담, 울타리, 바위에 겹치지 않게 제 몸집만큼 비켜 세워요. 비킬 자리가 없으면 걷어요."""
    hard = shapely.union_all([SHEET.S.buffer(.17), SHEET.feet.buffer(.31), SHEET.nearU, *[p for p, _ in CORNER_.SOLIDS]]); shapely.prepare(hard); edge = hard.boundary; shapely.prepare(edge)
    lines = shapely.union_all([shapely.LineString([a, b]) for a, b, *_ in RING_FENCE] + [shapely.LineString([f[:2], f[2:4]]) for f in PLAZA_.FENCES if len(f) == 6 and f[0] > 226]); shapely.prepare(lines); rocks = np.array(CORNER_.BOULDERS or [(0, 0)], float)
    def settle(x, z, need, far):
        q = np.array([x, z], float)
        for _ in range(5):
            p = shapely.Point(q); d = hard.distance(p); push = np.zeros(2)
            if d < need:
                e = shapely.get_coordinates(shapely.shortest_line(p, edge))[1]; v = q - e if d > 1e-6 else e - q; l = np.hypot(*v)
                if l < 1e-6: return None
                push += v / l * (need - d if d > 1e-6 else need + l)
            dl = lines.distance(p); nl = min(need, .3 + need * .55)
            if dl < nl: e = shapely.get_coordinates(shapely.shortest_line(p, lines))[1]; v = q - e; l = np.hypot(*v); push += v / l * (nl - dl) if l > 1e-6 else 0
            dr = np.hypot(*(rocks - q).T); k = int(dr.argmin())
            if dr[k] < need * .6 + .35: push += (q - rocks[k]) / max(dr[k], 1e-6) * (need * .6 + .35 - dr[k])
            if np.hypot(*push) < .02: return q
            q = q + push
            if np.hypot(*(q - (x, z))) > far: return None
        return q if hard.distance(shapely.Point(q)) > need * .8 else None
    n_ = [0, 0]; out = []
    for b in FOLIAGE["bushes"]:
        kd = FOL_BUSH[b[5]]
        if b[0] < 226 or b[2] > 112 or kd == "planter" or kept(b[0], b[2]) or kd in ("hedge", "bed") and hard.contains(shapely.Point(b[0], b[2])) and edge.distance(shapely.Point(b[0], b[2])) > .5: out.append(b); continue
        need = b[3] * {"grass": .55, "hedge": .62}.get(kd, .82) + .04; q = settle(b[0], b[2], need, 1.7)
        if q is None: n_[1] += 1; continue
        if abs(q[0] - b[0]) + abs(q[1] - b[2]) > .02: b[1] = round(b[1] + H1(*q) - H1(b[0], b[2]), 2); b[0], b[2] = round(float(q[0]), 2), round(float(q[1]), 2); n_[0] += 1
        out.append(b)
    FOLIAGE["bushes"][:] = out; nt = [0, 0]; keep = []
    for t, T in enumerate(FOLIAGE["trees"]):
        ok = True
        if T[0] > 226 and T[2] < 112 and not kept(T[0], T[2]) and not (FOL_TREE[T[4]] == "cherry" and min(np.hypot(*(c[0] - (T[0], T[2])).T).min() for c in CORR[:2]) < 3.4):
            q = settle(T[0], T[2], .42 + .022 * T[3], 2.2); ok = q is not None
            if ok and np.hypot(q[0] - T[0], q[1] - T[2]) > .02: dy = float(H1(*q) - H1(T[0], T[2])); move_post(t, float(q[0]) - T[0], dy, float(q[1]) - T[2]); T[0], T[1], T[2] = round(float(q[0]), 2), round(T[1] + dy, 2), round(float(q[1]), 2); nt[0] += 1
            if not ok: move_post(t, 0, -30, 0); nt[1] += 1
        keep.append(ok)
    FOLIAGE["trees"][:] = [T for T, k in zip(FOLIAGE["trees"], keep) if k]; POSTS[:] = [p for p, k in zip(POSTS, keep) if k]; print("stepped aside: bushes", n_, "trees", nt)
def seat_plants():
    """마지막으로, 다 만들어진 땅에 나무와 덤불을 앉혀요: 떠 있으면 내리고 묻혔으면 올려요."""
    P_ = np.asarray(m.p, float); I_ = np.asarray(m.i).reshape(-1, 3); soil = np.zeros(len(P_), bool)
    c_ = np.asarray(m.c, float)[:, :3]; soil |= (c_[:, 1] > c_[:, 0] * .92) & (c_[:, 2] < c_[:, 1] * .74) & (c_[:, 0] < .62)      # 흙빛·풀빛 면(기념탑 옹벽 뒤 둔덕 같은 것)
    for a, b in ((ground_start, ground_end), MON_EDGE, SOIL_V): soil[a:b] = True
    q = P_[I_]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); k = (np.abs(n[:, 1]) > .3 * np.linalg.norm(n, axis=1)) & (np.abs(n[:, 1]) > 1e-6) & (q[:, :, 0].max(1) > 205) & (q[:, :, 2].min(1) < 141); q, so = q[k], soil[I_[k]].all(1); tr = shapely.STRtree(shapely.polygons(q[:, [0, 1, 2, 0]][..., [0, 2]]))
    def tops(x, z):
        r = []
        for t in tr.query(shapely.Point(x, z), predicate="intersects"):
            a, b, c = q[t]; d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(d) > 1e-9: u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d; v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d; r.append((u * a[1] + v * b[1] + (1 - u - v) * c[1], bool(so[t])))
        return r
    mv, worst = [0, 0, 0, 0], 0.
    def seat(x, y, z, r, sink, kind):
        s = tops(x, z); under = [h for h, g in s if h < y + .8]; g_ = [h for h, g in s if g and abs(h - y) < 3.5]
        if not g_: return y
        g = max([h for h in g_ if h < y + .9] or g_); h = max(under) if under else g
        if h > g + .12 and h > y - .35: return y                                                     # 화단 돌이나 화분 위에 앉은 것은 그대로
        lo = [max([h_ for h_, w in tops(x + r * a, z + r * b) if w and abs(h_ - g) < 1.6] or [g]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if kind == "tree": return min(g - sink, min([max([h_ for h_, w in tops(x + .5 * a, z + .5 * b) if w and abs(h_ - g) < 1.6] or [g]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]) + .05)      # 비탈에 선 나무: 낮은 쪽 밑동이 드러나 뾰족하게 매달려 보이지 않게
        return min(g - sink, sum(lo) / 4 + .04, min(lo) + sink * 3 + .12)
    for b in FOLIAGE["bushes"]:
        kd = FOL_BUSH[b[5]]
        if b[0] < 206 or kd == "planter": continue
        y = seat(b[0], b[1], b[2], b[3] * (.3 if kd == "grass" else .6), .02 if kd == "grass" else .05 + .04 * b[3], kd)
        if abs(y - b[1]) > .06: mv[int(y > b[1])] += 1; worst = max(worst, abs(y - b[1])); b[1] = round(float(y), 2)
    pav_ = SHEET.S.buffer(-.05)                                                                       # 포장 한가운데로 꽃만 삐죽 나온 덤불도 걷어요
    def sunk(b):                                                                                     # 담이나 바닥 속에 통째로 묻힌 덤불
        top_ = b[1] + b[3] * b[4] * .8; return b[0] > 206 and FOL_BUSH[b[5]] not in ("planter", "grass") and (any(top_ < h < b[1] + 3 for h, _ in tops(b[0], b[2])) or FOL_BUSH[b[5]] != "hedge" and shapely.contains_xy(pav_, b[0], b[2]) and float(SHEET.Y(b[0], b[2])[0]) > b[1] + .1)
    hill_ = shapely.union_all([p for p, _, nm in SHEET.near if nm == "황제의 계단"] + [SHEET.feet]).buffer(.12); n_ = len(FOLIAGE["bushes"]); FOLIAGE["bushes"][:] = [b for b in FOLIAGE["bushes"] if not sunk(b) and not (b[0] > 206 and FOL_BUSH[b[5]] == "grass" and shapely.dwithin(shapely.Point(b[0], b[2]), hill_, .45))]; print("buried bushes dropped", n_ - len(FOLIAGE["bushes"]))
    for t, T in enumerate(FOLIAGE["trees"]):
        if T[0] < 206: continue
        y = seat(T[0], T[1], T[2], .3, .06, "tree")
        if abs(y - T[1]) > .06: mv[2 + int(y > T[1])] += 1; move_post(t, 0, float(y) - T[1], 0); T[1] = round(float(y), 2)
    print("seated: bushes down/up", mv[:2], "trees down/up", mv[2:], "max", round(worst, 2))
def bank_plants(wood):
    """길에서 보이는 가파른 흙비탈이 민둥하지 않게, 나지막한 관목과 철쭉을 떨기로 심어요 (사진 009·036의 비탈)."""
    P_ = np.asarray(m.p, float); I_ = np.asarray(m.i).reshape(-1, 3); c_ = np.asarray(m.c, float)[:, :3]; so = (c_[:, 1] > c_[:, 0] * .80) & (c_[:, 2] < c_[:, 0] * .56)
    for a, b in ((ground_start, ground_end), MON_EDGE, SOIL_V): so[a:b] = True
    q = P_[I_]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = np.linalg.norm(n, axis=1); ny = np.abs(n[:, 1]) / np.maximum(ar, 1e-9); k = so[I_].all(1) & (ny > .27) & (ny < .85) & (ar > .2) & (q[:, :, 0].min(1) > 208) & (q[:, :, 0].max(1) < 552) & (q[:, :, 2].min(1) > -156) & (q[:, :, 2].max(1) < 138)
    rng = np.random.default_rng(909); q, ar = q[k], ar[k] / 2; num = np.maximum(1, (ar * 2.2).astype(int)); q = np.repeat(q, num, axis=0); r = rng.random((len(q), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; p = q[:, 0] + (q[:, 1] - q[:, 0]) * r[:, :1] + (q[:, 2] - q[:, 0]) * r[:, 1:]; p = p[rng.permutation(len(p))]
    pts = shapely.points(p[:, [0, 2]]); hard = shapely.union_all([SHEET.S, SHEET.feet, SHEET.nearU, LAYOUT_.HUT, LAYOUT_.WC_HOLE]); d = shapely.distance(pts, hard); sd = shapely.distance(pts, shapely.union_all([p_ for p_, _ in CORNER_.SOLIDS])); keep = (d > .95) & (d < 17) & (sd > .95) & (BOCC[np.clip((p[:, 2] - OZ0).astype(int), 0, BOCC.shape[0] - 1), np.clip((p[:, 0] - OX0).astype(int), 0, BOCC.shape[1] - 1)] == 0); p, d = p[keep], d[keep]
    cell = {}; add = lambda x, z, r_: cell.setdefault((int(x // 3), int(z // 3)), []).append((x, z, r_))
    for b in FOLIAGE["bushes"]: add(b[0], b[2], b[3] * (.78 if FOL_BUSH[b[5]] != "bed" else 1.5))
    for t in FOLIAGE["trees"]: add(t[0], t[2], .55)
    for w in wood: add(w[0], w[2], .75)
    for b in CORNER_.BOULDERS: add(float(b[0]), float(b[1]), .8)
    for b in PLAZA_.BENCHES: add(b[0], b[1], 1.5)
    cnt = 0
    for (x, y, z), d_ in zip(p, d):
        big = .5 + .5 * math.sin(.31 * x + .23 * z) * math.cos(.27 * z - .12 * x); r_ = min(.62 + .46 * rng.random() * (.6 + .8 * big), d_ - .25); gap = .08 + .5 * (1 - big)
        if any(math.hypot(x - a, z - b) < c + r_ * .9 + gap for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, c in cell.get((int(x // 3) + i, int(z // 3) + j), ())): continue
        if TOPS_.gap(x, z, y, 1.5) < r_ * .7: continue                                                # 넓은 계단·포장 밑에 묻힌 흙에는 심지 않아요(계단 위로 덤불이 솟던 것)
        az = big > .52 and rng.random() < .75; bush("azalea" if az else "shrub", x, z, y - r_ * .24, r_, .62 + .16 * rng.random(), AZALEA[int(abs(math.sin(.09 * x + .13 * z)) * 4.99)] if az else None); add(x, z, r_); cnt += 1
    print("bank plants", cnt)
def clear_paved():
    """공원 안에서 길·마당 포장 위에 선 나무와 덤불을 걷어요 (벚꽃길 화단 나무는 남겨요)."""
    P_ = np.asarray(m.p, float); I_ = np.asarray(m.i).reshape(-1, 3); C_ = np.asarray(m.c, float); A, B, D_ = P_[I_[:, 0]], P_[I_[:, 1]], P_[I_[:, 2]]; n_ = np.cross(B - A, D_ - A); ln = np.linalg.norm(n_, axis=1) + 1e-12; c_ = C_[I_].mean(1)
    k_ = (np.abs(n_[:, 1]) / ln > .8) & (I_[:, 0] >= ground_end) & ~((c_[:, 1] > c_[:, 0] * .8) & (c_[:, 2] < c_[:, 0] * .6)) & (A[:, 0] > 226) & (A[:, 2] < 106) & (A[:, 2] > -158); A, B, D_ = A[k_], B[k_], D_[k_]; cells_ = {}
    for t, (a, b, d) in enumerate(zip(A, B, D_)):
        x0, z0 = np.floor(np.minimum(np.minimum(a, b), d)[[0, 2]]).astype(int); x1, z1 = np.floor(np.maximum(np.maximum(a, b), d)[[0, 2]]).astype(int)
        for i in range(x0, x1 + 1):
            for j in range(z0, z1 + 1): cells_.setdefault((i, j), []).append(t)
    def paved(x, y, z):
        for t in cells_.get((math.floor(x), math.floor(z)), ()):
            a, b, d = A[t], B[t], D_[t]; det = (b[0] - a[0]) * (d[2] - a[2]) - (d[0] - a[0]) * (b[2] - a[2])
            if abs(det) < 1e-9: continue
            u = ((x - a[0]) * (d[2] - a[2]) - (d[0] - a[0]) * (z - a[2])) / det; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / det
            if u >= 0 and v >= 0 and u + v <= 1 and abs(a[1] + u * (b[1] - a[1]) + v * (d[1] - a[1]) - y) < .7: return True
        return False
    ok_t = lambda t: t[0] < 226 or any(math.hypot(t[0] - a, t[2] - b) < r for a, b, r in KEEP_PLANTS) or FOL_TREE[t[4]] == "cherry" and min(np.hypot(*(c[0] - (t[0], t[2])).T).min() for c in CORR[:2]) < 3.4 or not any(paved(t[0] + a, t[1], t[2] + b) for a, b in ((0, 0), (.5, 0), (-.5, 0), (0, .5), (0, -.5)))
    kept = lambda x, z: any(math.hypot(x - a, z - b) < r for a, b, r in KEEP_PLANTS)                    # 화분에 심은 나무
    def seat_clear(b):                                                                                # 걸상과 그 앞 발 디딜 자리를 덮는 덤불은 걷어요
        if b[0] < 226: return True
        hedge = FOL_BUSH[b[5]] == "hedge"
        for x, z, fx, fz, w_ in PLAZA_.BENCHES:
            dx, dz = b[0] - x, b[2] - z
            if abs(dx) > 3.2 or abs(dz) > 3.2: continue
            v, u = dx * fx + dz * fz, abs(dx * fz - dz * fx)
            if (u < w_ / 2 + .45 and -.48 < v < 1.6) if hedge else (u < w_ / 2 + 1.05 and -1.0 < v < 2.4): return False
        return True
    ok_b = lambda b: seat_clear(b) and (b[0] < 226 or kept(b[0], b[2]) or FOL_BUSH[b[5]] not in ("azalea", "shrub") or not paved(b[0], b[1], b[2]))
    n0, n1 = len(FOLIAGE["trees"]), len(FOLIAGE["bushes"]); club_ = lambda x, z: -1 < (np.array([x, z]) - CLUB_FOOT) @ CLUB_AXIS < CLUB_LEN + 1 and abs((np.array([x, z]) - CLUB_FOOT) @ CLUB_SIDE) < (2.9 if (np.array([x, z]) - CLUB_FOOT) @ CLUB_AXIS < CLUB_LEN - .5 else 3.75)
    def grove(b, a1, a2):                                                                            # 빛 구슬 숲: 구슬을 가리는 나무와 덤불을 비워요
        if not LIGHT_FOREST: return False
        c, t, o = LIGHT_FOREST; q = np.array([b[0], b[2]]) - c; return (q @ t) ** 2 / a1 ** 2 + (q @ o) ** 2 / a2 ** 2 < 1
    for t, (mm_, a, b) in zip(FOLIAGE["trees"], POSTS):                                                # 무대 화면과 뱃머리 돛대를 뚫던 나무는 뒤로 물리거나 작게
        v = np.array([t[0] - 376.2, t[2] - 16.96]); f_, s_ = np.array([.931, .366]), np.array([.366, -.931]); d_, e_ = float(v @ f_), float(v @ s_); far_ = -(.46 * t[3] + 1.3)
        if abs(e_) < 10 and far_ < d_ < 3: mv = f_ * (far_ - d_)
        elif math.hypot(t[0] - 396.1, t[2] - 58.2) < 2.5: mv = np.array([-1.6, 2.2]); t[3] = 6.4; t[4] = FOL_TREE.index("blossom")
        else: continue
        dy = float(H1(t[0] + mv[0], t[2] + mv[1]) - H1(t[0], t[2])); t[0], t[1], t[2] = round(t[0] + float(mv[0]), 2), round(t[1] + dy, 2), round(t[2] + float(mv[1]), 2); print("tree moved", t)
        for k in range(a, b): mm_.p[k] = np.array(mm_.p[k], float) + [mv[0], dy, mv[1]]
    keep = [ok_t(t) and not grove(t, 9., 7.) for t in FOLIAGE["trees"]]; assert len(POSTS) == len(keep)
    for (mm_, a, b), k in zip(POSTS, keep):
        if not k: mm_.p[a:b] = [np.array(mm_.p[a], float) - [0, 3, 0]] * (b - a)                       # 줄기 기둥도 함께 지워요
    POSTS[:] = [p_ for p_, k in zip(POSTS, keep) if k]
    FOLIAGE["trees"][:] = [t for t, k in zip(FOLIAGE["trees"], keep) if k]; FOLIAGE["bushes"][:] = [b for b in FOLIAGE["bushes"] if ok_b(b) and not grove(b, 9.8, 6.8) and not club_(b[0], b[2]) and not (FOL_BUSH[b[5]] != "hedge" and on_yard(b[0], b[2]))]
    _on = [FOL_BUSH[b[5]] in ("azalea", "shrub", "grass") and not kept(b[0], b[2]) and SHEET.S.distance(shapely.Point(b[0], b[2])) < .3 and b[1] < SHEET.Y(b[0], b[2])[0] + .25 for b in FOLIAGE["bushes"]]; FOLIAGE["bushes"][:] = [b for b, k in zip(FOLIAGE["bushes"], _on) if not k]; print("bushes off the sheet", sum(_on))      # 새로 깐 포장 위
    for q_, a, b in globals().get("PLANTERS", []):                                                     # 나무가 빠진 화단은 흙 둔덕과 울타리도 함께 치워요
        if any(math.hypot(t[0] - q_[0], t[2] - q_[1]) < .9 for t in FOLIAGE["trees"]): continue
        m.p[a:b] = [np.array(m.p[a], float) - [0, 3, 0]] * (b - a); FOLIAGE["bushes"][:] = [b_ for b_ in FOLIAGE["bushes"] if math.hypot(b_[0] - q_[0], b_[2] - q_[1]) > 1.5 or FOL_BUSH[b_[5]] not in ("hedge", "bed", "planter")]; print("empty planter", np.round(q_, 1))
    sl_ = lambda x, z: math.hypot(H1(x + .5, z) - H1(x - .5, z), H1(x, z + .5) - H1(x, z - .5))
    for b in FOLIAGE["bushes"]:                                                                       # 가파른 비탈에 걸터앉은 덤불은 아래쪽이 뜨지 않게 흙 속으로 더 앉혀요
        if b[0] > 226 and FOL_BUSH[b[5]] not in ("hedge", "bed", "planter") and (g_ := sl_(b[0], b[2])) > .35: b[1] = round(b[1] - min(.75, g_ * b[3] * .5), 2)
        elif FOL_BUSH[b[5]] in ("hedge", "bed") and (g_ := sl_(b[0], b[2])) > .10: b[1] = round(b[1] - min(.34, g_ * b[3] * .85), 2)      # 비탈의 생울타리: 아래쪽 밑면이 뜨지 않게
    for t in FOLIAGE["trees"]:
        if t[0] > 226 and (g_ := sl_(t[0], t[2])) > .4: t[1] = round(t[1] - min(.6, (g_ - .2) * .38), 2)
    FOLIAGE["bushes"][:] = [b for b in FOLIAGE["bushes"] if not any(abs(b[0] - x) < .55 and abs(b[2] - z) < .55 for x, z in CORNER_.BOULDERS)]
    step_aside(kept)
    n_h = len(FOLIAGE["bushes"]); FOLIAGE["bushes"][:] = [b for b in FOLIAGE["bushes"] if FOL_BUSH[b[5]] != "hedge" or b[0] < 226 or b[2] < -150 or not SHEET.S.contains(shapely.Point(b[0], b[2])) or SHEET.S.boundary.distance(shapely.Point(b[0], b[2])) < .3]; print("hedges off paving", n_h - len(FOLIAGE["bushes"]))
    print("cleared from paving: trees", n0 - len(FOLIAGE["trees"]), "bushes", n1 - len(FOLIAGE["bushes"]))
clear_paved()
_tr = np.array([[t[0], t[2]] for t in FOLIAGE["trees"] if t[0] > 226 and t[2] < 112] + OUT_TREES)                # 나무가 선 땅은 회색 맨땅이 아니라 숲 바닥이에요 (8 m 에 걸쳐 부드럽게)
for _i in range(ground_start, ground_end):
    _v = m.p[_i]
    if (_v[0] > 224 and _v[2] < 114 or _v[0] > 186 and 40 < _v[2] < 90) and m.c[_i][0] > .02 and abs(m.c[_i][2] - C["asph"][2]) > .004:
        _w = 1 - sstep(5., 13., float(np.hypot(_tr[:, 0] - _v[0], _tr[:, 1] - _v[2]).min()))
        if _w > 0: m.c[_i] = mix(m.c[_i], mix(FOREST, FOREST2, soft_t(_v[0] * 1.7, _v[2] * 1.7)), float(_w))
_gc.clear(); SHEET.plug(m, CORNER_.SOLIDS); SOIL_V = [len(m.p), 0]; CORNER_.cut_ground(globals(), SHEET.apron(m, earth_c, cuts=CORNER_.CUTS)); SOIL_V[1] = len(m.p); seat_plants()                                     # 길 둘레를 흙 띠로 이어 묻고, 그 밑의 원래 땅은 도려내요
def far_boxes():
    """멀리서(휴대폰) 대신 보일 건물 상자: [바닥 네모, 지붕 높이, 벽 색]. make_harbor_view.py 가 써요."""
    P_, C_ = np.asarray(m.p, float), np.asarray(m.c, float); K_ = set(map(tuple, np.round(P_).astype(int).tolist()))
    real = lambda q, t: any((round(q[0]) + i, round(t) + j, round(q[1]) + k) in K_ for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1))
    out_ = [[np.round(p, 1).tolist(), round(float(t), 1), [round(float(v), 3) for v in w]] for p, t, w in LOD_LIST if sum(real(q, t) for q in p) > len(p) * .6]
    for nm_, P in STREET_LOTS:
        k = np.flatnonzero((P_[:, 0] > P[:, 0].min() - .2) & (P_[:, 0] < P[:, 0].max() + .2) & (P_[:, 2] > P[:, 1].min() - .2) & (P_[:, 2] < P[:, 1].max() + .2)); q = P_[k]; g = H1(*P.mean(0)); hi = q[:, 1] > g + 2.2
        if hi.sum() < 8 or len(P) > 12: continue
        out_.append([np.round(P, 1).tolist(), round(float(np.percentile(q[hi, 1], 70)), 1), [round(float(v), 3) for v in np.median(C_[k][hi], 0)]])
    import json as _json; _json.dump(out_, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "chinatown_lod.json"), "w"), separators=(",", ":")); print("far boxes", len(out_))
PORT_.open_ground(globals()); far_boxes(); TOPS_ = GROUND_.HardTops([(m.p, m.i, m.c), (MD.p, MD.i, MD.c)], box=(200, 552, -157, 138))
assert np.isfinite(np.asarray(m.p, float)).all() and np.isfinite(np.asarray(MD.p, float)).all(), "좌표가 깨진 점이 있어요"
if os.environ.get("WALK_DUMP"): np.savez(os.environ["WALK_DUMP"], p=np.asarray(m.p, np.float32), i=np.asarray(m.i, np.int32), c=np.asarray(m.c, np.float32), dp=np.asarray(MD.p, np.float32), di=np.asarray(MD.i, np.int32), dc=np.asarray(MD.c, np.float32))
if os.environ.get("WALK_DUMP"):
    import pickle; pickle.dump(dict(soil=[(ground_start, ground_end), tuple(MON_EDGE), tuple(SOIL_V)], S=SHEET.S, feet=SHEET.feet, near=SHEET.nearU, own=SHEET.own, thin=[t["Q"] for t in SHEET.thin], stairs=[(s_["name"], s_["P"], s_["hw"]) for s_ in SHEET.stairs], off=SHEET.off, zone=SHEET.zone_, g0=(SHEET.gx0, SHEET.gz0), gh=ground_heights, cell=GROUND_CELL, x0=IX0, z0=GROUND_Z0, corr=[c_[0] for c_ in CORR], road=LAYOUT_.ROAD), open(os.environ["WALK_DUMP"].replace(".npz", ".pkl"), "wb"))
print("verts added after main build", len(m.p) - SAVED_AT[0], len(MD.p) - SAVED_AT[1])
if foliage_on():                                                                                      # 나무 자리의 가는 심: 이제 잎나무 모형이 줄기까지 그려요. 카메라 앞의 나무가 옅어질 때 심만 검은 말뚝처럼 남던 것
    for _M in (m, MD):
        _r = [(a_, b_) for M_, a_, b_ in POSTS if M_ is _M]
        if _r: _o = np.zeros(len(_M.p), bool); [_o.__setitem__(slice(a_, b_), True) for a_, b_ in _r]; _t = np.asarray(_M.i, np.int64).reshape(-1, 3); _t = _t[~_o[_t].any(1)]; print("tree cores removed", len(_M.i) // 3 - len(_t)); _M.i = _t.ravel().tolist()
def compact(M):
    """점마다 따로 있던 작은 배열을 한 판으로 모아요 (그늘을 구울 때 메모리를 1 GB 넘게 아껴요)."""
    M.p = np.asarray(M.p, float); M.c = np.asarray([v[:3] for v in M.c], float); M.i = np.asarray(M.i, np.int64)
import gc
for _M in (m, MD): compact(_M)
gc.collect()
if os.environ.get("CT_FULL") != "1":                                                                 # 자세히 지은 자리만 남기고, 나머지는 실제 지도로 짓는 동네(make_town.py paeru)에 넘겨요
    import chinatown_cut as CUT_
    _lod = json.load(open(os.path.join(HERE, "data", "chinatown_lod.json"))); _full = lambda s_: s_ if isinstance(s_, (list, tuple)) else s_["at"]
    OWN_ = [[(47, 198.5), (88.5, 203), (99, 208.5), (108, 207.8), (127, 217.5), (115.5, 238.5), (121, 247), (98, 279), (86, 270), (70.5, 260), (58.5, 252), (53, 242), (47, 229)], [(150, 308), (172, 288), (192, 302), (176, 330)]]       # 한중문화관·화교역사관과 그 앞 광장(전광판·仁華門·정자)
    CUT_RING = (14.4, 232., 29.); _ka = dict(D=D, park=shapely.Polygon(PARK_POLY).buffer(0), spots=SPOTS, signs=[(s_["at"][0], s_["at"][2]) for s_ in SIGNS if s_["at"][0] < 556], lod=_lod, main=[tuple(q_) for q_ in CH if q_[1] > -170], ring=CUT_RING, east=shapely.Polygon(), sta=PORT_.station_lot(), ways=[(LAYOUT_.ROAD, 7.2)] + [(r_["P"], r_["hw"] + 1.2) for r_ in ROADS if len(r_["P"]) > 3 and r_["kind"] != "steps"], own=OWN_)
    if os.environ.get("CT_CUTDUMP"): import pickle; pickle.dump((_ka, HONGYE_INFO["keep"] if HONGYE_INFO else []), open(os.environ["CT_CUTDUMP"] + ".keep.pkl", "wb"))
    KEEP_ = CUT_.whole(CUT_.keep(**_ka), HONGYE_INFO["keep"] if HONGYE_INFO else [])                  # 남길 자리(다각형 여럿): 둘레 동네(make_town.py paeru)도 이 선을 그대로 써요. 두 울타리가 다르면 땅과 집이 두 벌로 겹쳐요
    KEEP_ = CUT_.seal(m, KEEP_)                                                                       # 울타리에 걸친 건물·담은 통째로 품거나 통째로 내줘요(벽에 세모 구멍이 나지 않게)
    CUT_.write(KEEP_, os.path.join(HERE, "data", "chinatown_keep.json"))
    _K = KEEP_; shapely.prepare(_K); _in = lambda x_, z_, r_=0.: bool(_K.contains(shapely.Point(x_, z_))) and (r_ <= 0 or _K.boundary.distance(shapely.Point(x_, z_)) > r_)
    if os.environ.get("CT_CUTDUMP"): np.savez(os.environ["CT_CUTDUMP"], p=m.p, c=m.c, i=m.i, dp=MD.p, dc=MD.c, di=MD.i)
    CUT_.cut(m, _K, "walk"); CUT_.cut(MD, _K, "detail"); gc.collect()
    n_ = [len(FOLIAGE["trees"]), len(FOLIAGE["bushes"]), len(SIGNS), len(PARTS)]
    FOLIAGE["trees"][:] = [t for t in FOLIAGE["trees"] if _in(t[0], t[2])]; FOLIAGE["bushes"][:] = [b for b in FOLIAGE["bushes"] if _in(b[0], b[2])]; SIGNS[:] = [s_ for s_ in SIGNS if _in(s_["at"][0], s_["at"][2])]
    for k_ in GLOW: GLOW[k_][:] = [g_ for g_ in GLOW[k_] if _in(*((g_["at"][0], g_["at"][2]) if isinstance(g_, dict) else (g_[0], g_[2])))]
    STEAM[:] = [g_ for g_ in STEAM if _in(g_[0], g_[2])]; _bad = set()
    for P_ in PARTS:
        e_ = P_[5] if len(P_) > 5 and isinstance(P_[5], dict) else {}
        if e_.get("kind") == "cruise":
            a_, l_ = np.array([P_[3][0], P_[3][2]]), e_["len"]; dirs = [np.array([math.sin(P_[4]), math.cos(P_[4])]), np.array([math.cos(P_[4]), -math.sin(P_[4])])]
            if not any(all(_in(*(a_ + d_ * l_ * f_ * s_)) for f_ in (0, .5, 1)) for d_ in dirs for s_ in (1, -1)): _bad.add(P_[0])
        elif e_.get("kind") in ("sway", "drive"):
            q_ = e_.get("path") or [P_[3]]
            if not all(_in(t_[0], t_[2]) for t_ in q_ if -136 < t_[2]): _bad.add(P_[0])
    PARTS[:] = [P_ for P_ in PARTS if P_[0] not in _bad and not (len(P_) > 5 and isinstance(P_[5], dict) and P_[5].get("boat") in _bad)]
    print("cut foliage/signs/parts", n_, "->", [len(FOLIAGE["trees"]), len(FOLIAGE["bushes"]), len(SIGNS), len(PARTS)], sorted(_bad)[:20])
m.save(out, "chinatown-walk")
_dout = os.path.join(os.path.dirname(out) or ".", "chinatown-detail.glb"); print("detail tris", len(MD.i) // 3)
MD.save(_dout, "chinatown-detail")
from retile_glb import retile
_thin = [(t["name"], t["hw"], g_) for t in SHEET.thin for g_ in getattr(shapely.LineString(t["Q"]).difference(SHEET.nearU.buffer(.1)), "geoms", [shapely.LineString(t["Q"]).difference(SHEET.nearU.buffer(.1))]) if g_.length > 1.2]
retile(out, smooth_leaves=True, tag=SHEET.tags([("벚꽃길", shapely.LineString(CORR[0][0])), ("벚꽃길", shapely.LineString(CORR[1][0])), ("석정루 오르막", shapely.LineString(CORR[2][0])), ("찻길", shapely.LineString(LAYOUT_.ROAD))] + [(n_, g_) for n_, _, g_ in _thin], math.atan2(28.7 - 8.95, 433 - 398.9)))
retile(_dout, 60.0)
flat_ = lambda P: [round(float(v), 2) for q in np.asarray(P, float)[::2 if len(P) > 60 else 1].tolist() + [np.asarray(P, float)[-1].tolist()] for v in q]
PAVING = [[3.2, 2, flat_(c[0])] for c in CORR[:2]] + [[2.15, 1, flat_(CORR[2][0])], [5.9, 3, flat_(LAYOUT_.ROAD)]] + [[h_, 0, flat_(np.array(g_.coords))] for _, h_, g_ in _thin]      # 길 가운데 선: 바닥 무늬가 길 방향을 따라가게 해요 (walk-3d.js setPaving)
def clear_tops(wood):
    """숲 바닥의 덤불 자리에서 돌 윗면(기념탑 받침·화단 턱·표석)까지의 거리도 재어, 풀과 꽃이 돌을 뚫고 나오지 않게 해요."""
    out_ = []
    for w in wood:
        g_ = TOPS_.gap(w[0], w[2], w[1]); c_ = min(w[5], g_) if g_ < 3 else w[5]
        if c_ >= 1.: out_.append(w[:5] + [round(float(c_), 2)])
    print("wood off stone", len(wood) - len(out_)); return out_
WOOD_ = clear_tops(woodland_sites()); bank_plants(WOOD_)
def last_look():
    """덤불 마무리: 걸상을 뚫거나 경계석을 넘는 풀포기는 걷고, 비탈의 덤불은 땅 기울기만큼 기울여 밑면이 뜨지 않게 해요 (walk-foliage.js 가 아홉·열째 값을 읽어요)."""
    edge = SHEET.S.union(SHEET.feet).buffer(KERB_); shapely.prepare(edge); out_, n_ = [], [0, 0]; trunk_ = shapely.STRtree(shapely.points([(t[0], t[2]) for t in FOLIAGE["trees"]]))
    for b in FOLIAGE["bushes"]:
        kd = FOL_BUSH[b[5]]
        if b[0] > 226 and kd in ("grass", "azalea", "shrub"):
            if any(abs(v_) < 2.4 and -.2 - b[3] * .8 < v_ < .9 + b[3] * .8 and u_ < w_ / 2 + b[3] * .8 for v_, u_, w_ in (((b[0] - x) * fx + (b[2] - z) * fz, abs((b[0] - x) * fz - (b[2] - z) * fx), w_) for x, z, fx, fz, w_ in PLAZA_.BENCHES if abs(b[0] - x) < 3 and abs(b[2] - z) < 3)): n_[0] += 1; continue
            if kd == "grass" and shapely.dwithin(shapely.Point(b[0], b[2]), edge, .34 * max(.6, b[3])): n_[0] += 1; continue
            if kd == "grass" and len(trunk_.query(shapely.Point(b[0], b[2]), predicate="dwithin", distance=.3 + .3 * b[3])): n_[0] += 1; continue      # 나무 줄기를 뚫는 풀포기
            if TOPS_.gap(b[0], b[2], b[1] + .1 * b[3], 1.5) < b[3] * .45: n_[0] += 1; continue                          # 돌 받침 속에 묻힌 덤불
            if kd != "grass" and abs(b[2]) < 158 and b[0] < 552:
                r = b[3] * .62; gx, gz = ((H1(b[0] + r, b[2]) - H1(b[0] - r, b[2])) / (2 * r), (H1(b[0], b[2] + r) - H1(b[0], b[2] - r)) / (2 * r)); g_ = math.hypot(gx, gz); y_ = H1(b[0], b[2])
                if 1.6 <= g_ < 6 and -1.1 < y_ - b[1] < .9 and b[0] > 226: n_[0] += 1; continue             # 낭떠러지 같은 비탈에서는 밑동이 잘린 듯 보여요
                if .16 < g_ < 1.6 and -1.1 < y_ - b[1] < .9:
                    k_ = min(1., .85 / g_); b = (b + [0] * 9)[:8] if len(b) < 8 else b[:8]
                    if len(b) == 8 and b[7] == 0: b[7] = round(float(abs(math.sin(b[0] * 12.9 + b[2] * 78.2)) * 6.28), 2)
                    b[1] = round(float(y_ - b[3] * (.10 + .12 * g_ * (1 - k_) + .05 * g_)), 2); b = b + [round(float(gx * k_), 2), round(float(gz * k_), 2)]; n_[1] += 1
        out_.append(b)
    FOLIAGE["bushes"][:] = out_; print("last look: dropped", n_[0], "leaned", n_[1])
KERB_ = GROUND_.KERB_W; last_look()
extras = {"phase": [0., .2918], "paving": PAVING, "clubEdges": CLUB_EDGES, "foliage": FOLIAGE, "woodland": WOOD_, "stairArt": STAIR_ART, "twoDeck": [[round(float(SJR[0]), 2), round(float(SJR[1]), 2), 5.6], [round(float(YEO[0]), 2), round(float(YEO[1]), 2), 5.4]], "spirals": [{"a0": round(float(A0), 4), "x": round(float(SJR[0]), 3), "z": round(float(SJR[1]), 3), "r": 2.9, "ro": RO, "rm": 1.25, "y0": round(float(Y0), 3), "y1": round(float(Y1), 3), "turn": 1}], "fences": [[round(float(v), 2) for v in F] for F in ST_FENCE] + [[round(float(v), 2) for v in F] for F in PLAZA_.FENCES + SPIRAL_RAIL], "steam": STEAM, "water": -50.0, "minWalkY": -0.5, "spots": SPOTS, "signs": SIGNS, "backdrop": "town", "camCollide": 1, "camFar": 7000, "farView": FAR, "night": NIGHT, "peopleFar": 190,
          "cherry": [sp(p) + [round(float(p[3]), 2)] for p in cherry_trees],
          "ground": {"y": -0.6, "color": "#a49d90", "hole": [[OX0, OZ0], [OX1, OZ0], [OX1, OZ1], [OX0, OZ1]], "holes": [_clamp(SEA)]}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "chinatown-movers.glb"), "chinatown movers", extras)
print("spots", SPOTS)
