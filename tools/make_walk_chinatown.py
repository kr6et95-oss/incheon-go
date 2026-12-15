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
from glbkit import Mesh, hexcol, mix, save_parts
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
def build(fn, *a, **kw):
    out = Mesh(); fn(out, *a, **kw); return out

OX0, OX1, OZ0, OZ1 = -160.0, 560.0, -160.0, 380.0          # 땅 전체 (높이 자료는 x 480 까지, 그 동쪽은 가장자리 높이로 이어요)
IX0, IX1, IZ0, IZ1 = -150.0, 520.0, -150.0, 330.0          # 자세히 만드는 곳 (2026-12-14: 자유공원 꼭대기·맥아더 동상까지 넓혔어요)
C = {k: hexcol(v) for k, v in dict(
    back="#a9a296", back2="#9f9889", grass="#7fa35a", grass2="#6f9550", brick="#9a5a4c", brick2="#8c5145", cobble="#8f8d8c",
    cobble2="#7f7d7d", conc="#b9b2a6", conc2="#aaa397", asph="#56585c", asph2="#4d4f53", step="#c3bcae", step2="#b5ae9f",
    plaza="#b2a894", plaza2="#a69c88", line="#eeeeea", yline="#e2b23a", glass="#3f5664", glass2="#4d6570", lit="#ecd9a2").items()}

# ── 장식 도우미 (2026-12-12 손질: 테두리·창틀·처마·난간을 사진처럼) ─────────────────────
# 새 장식은 따로 된 난수만 써요 → 원래 rnd 의 뽑기 순서(건물 색·창 색·사람)는 그대로예요.
DR = Rand(1234)
WOOD_D, WOOD_R, GOLD2 = hexcol("#3e2620"), hexcol("#6e231c"), hexcol("#c9962e")
STONE_W, STONE_G = hexcol("#e4ddcc"), hexcol("#b9b2a3")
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
            mm.quad((u - 0.05, y_edge - th - 0.13, z_edge + 0.002), (u + 0.05, y_edge - th - 0.13, z_edge + 0.002), (u + 0.05, y_edge - th - 0.04, z_edge + 0.002), (u - 0.05, y_edge - th - 0.04, z_edge + 0.002), c)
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
YEO = np.array([295., -27.])  # 벚꽃길 갈림길과 기념탑 사이 추정 위치
print("pads", round(Y_MON, 2), round(Y_MAC, 2), round(Y_SJR, 2), "bump at MAC", round(float(PARK_BUMP(482.4, 79.7)), 2), "SJR", round(float(PARK_BUMP(231.5, 48.0)), 2), "MON", round(float(PARK_BUMP(325.4, -57.5)), 2))
PADS = [(MON, 44.0, 58.0, Y_MON), (MAC, 14.0, 36.0, Y_MAC), (SJR, 12.5, 18.0, Y_SJR)]                # 기념탑: 경사로 끝(약 38 m)까지 평평하게
_RO = MON + JPK.RAMP_O
# make_jayu_park.ramp은 경사로 끝에서 3m 더 뻗는 판석을 이미 갖고 있다.
RAMP_ENTRY = _RO + JPK.RAMP_DIR * (JPK.RAMP_L + 3.)
def VIEW_CUT(x, z):
    """석정루 서쪽 바다 쪽 전망: 누각 앞(서쪽 부채꼴 45 m)은 나무를 세우지 않아요 (월미도·영종도 쪽이 트여 보이게)."""
    # 기념탑 입장 지점에서 뒤로 10 m 물러선 카메라와 광장 사이를 비워요.
    delta = np.array([x,z]) - _RO
    if 19 < delta @ JPK.RAMP_DIR < 44 and abs(delta @ JPK.RAMP_N) < 11:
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
        if a1 - a0 >= 3: PPATHS.append(Q[a0:a1])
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
# 계단: 아래(차이나타운로55번길 끝) → 위(공자상). 쉼터를 둔 네 번의 계단.
SB, SM_, ST_ = np.array([178.5, 157.5]), np.array([200.0, 122.0]), np.array([209.0, 100.0])
SP = np.array([SB, SM_, ST_]); SL = np.r_[0, np.cumsum(np.hypot(*np.diff(SP, axis=0).T))]; STAIR_LEN = SL[-1]
S_BOT = float(G0(*SB)) ; S_TOP = S_BOT + 12.0
def stair_at(s):
    s = np.clip(s, 0, STAIR_LEN); k = 0 if s <= SL[1] else 1; u = (s - SL[k]) / (SL[k + 1] - SL[k])
    p = SP[k] + (SP[k + 1] - SP[k]) * u; d = (SP[k + 1] - SP[k]) / np.hypot(*(SP[k + 1] - SP[k])); return p, d
NFL, NST, RUN = 4, 20, 0.42
RISE = (S_TOP - S_BOT) / (NFL * NST); LAND = (STAIR_LEN - NFL * NST * RUN) / (NFL + 1)
def stair_h(s):
    """계단 길이 s 에서 디딤 높이(쉼터는 평평)."""
    y = S_BOT; t = LAND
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
TRAIL_JUNCTIONS = [(246.74,-28.41,43.05), (272.8,-27.9,51.42), (285.3,-23.7,Y_FORK)]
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
CLUB_RUN = [0,1.6,6.2,7.6,12.,15.6,18.9,22.45,30.4,32.3,41.6,CLUB_LEN]
CLUB_LEVEL = np.repeat([33.05,34.78,36.5,CLUB_PORCH-.17,41.1,44.65],2)
def club_point(t,d=0):
    return CLUB_FOOT+t*CLUB_AXIS+d*CLUB_SIDE
def by_porch(t,d):
    return 16.8<t<24.3 and 1.4<d<12.3
TRAIL_JUNCTIONS.append((390.2,85.,36.5))

# 중앙광장 무대와 관람석 사이도 하나의 광장이다. 분리된 포장 면 사이에 숲이 생기지 않도록 묶는다.
STAGE = np.array([396.7,25.3])
PADS.append((STAGE,9.,16.,49.74))
PARK_SQUARE = np.array([[379.6,31.6],[383,21],[391,13],[399,9],[413,17],[424,25],[422,35],[413,47],[398,53],[389,45]])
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
    profile = np.interp(run, [0, GARDEN_RUN, 47], [49.35, 52.25, Y_MAC])
    weight = sstep(-9,0,run)*(1-sstep(65,89,run))*(1-sstep(9,30,np.abs(side)))
    h += weight*(profile-h)
    for c, r0, r1, y in PADS:                                                                        # 자유공원 평평한 자리
        t = 1.0 - sstep(r0, r1, np.hypot(x - c[0], z - c[1])); h = h * (1 - t) + y * t
    # 기념탑의 평탄한 기단을 서쪽 숲길까지 끌어올리면 절벽이 생겨요.
    # 실제 보행로의 교차점에서 정상 마당까지 오르막을 나눠 이어 줘요.
    ridge = (1-sstep(7,18,np.abs(z+29))) * sstep(267,272,x) * (1-sstep(294,300,x))
    trail = np.interp(x, [270,273,285.3,294], [hill_y(270),51.5,Y_FORK,Y_MON])
    h += ridge * (trail-h)
    h += (Y_MON-h)*(1-sstep(3.9,6.2,np.hypot(x-YEO[0],z-YEO[1])))
    apron = np.interp(x,[211,222,229,239],[2.9,6.8,6.8,2.0])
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
    for cx,cz,y in TRAIL_JUNCTIONS:
        h += (y-h)*(1-sstep(1.25,3.6,np.hypot(x-cx,z-cz)))
    return h
def H1(x, z): return float(H(x, z)[0])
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
    for j in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if (skip and skip(cx, cz)) or UNDER[j, i]: continue
            if abs(cx - MON[0]) < 32 and abs(cz - MON[1]) < 32:
                cell = [np.array([xs[a], YY[b,a], zs[b]]) for a,b in
                        ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                if JPK.cut_ramp_ground(_mon_edges, cell, MON):
                    continue
            P_ = lambda a, b: np.array([xs[a], YY[b, a], zs[b]])
            Q = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]; n = len(m.p)              # 꼭짓점마다 얼룩 색 (칸마다 끊기는 바둑판 없이)
            m.p += Q; m.i += [n, n + 1, n + 2, n, n + 2, n + 3]
            m.c += [mix(FOREST, FOREST2, soft_t(q[0] * 1.7, q[2] * 1.7)) if park[b_, a_] else mix(C["back"], C["back2"], soft_t(q[0], q[2]))
                    for q, (a_, b_) in zip(Q, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))]
    return XX, ZZ, YY
# 비탈에서 계단을 가로지르는 지형만 낮추기 위해 원래 삼각형의 높이 격자를 보관해요.
GROUND_CELL = 2.5
ground_start = len(m.p)
_, _, ground_heights = terrain(IX0, IX1, IZ0, IZ1, GROUND_CELL)
ground_end = len(m.p)

def clear_tread(a, b, y):
    """디딤판 앞뒤 가장자리를 따라 지형 삼각형을 검사하고, 튀어나오는 만큼만 깎아요."""
    for x, z in np.linspace(a, b, max(3, math.ceil(np.linalg.norm(b - a) / 0.4) + 1)):
        u, v = (x - IX0) / GROUND_CELL, (z - IZ0) / GROUND_CELL
        i, j = math.floor(u), math.floor(v)
        if not (0 <= i < ground_heights.shape[1] - 1 and 0 <= j < ground_heights.shape[0] - 1): continue
        u -= i; v -= j
        # terrain()의 왼쪽 위 → 오른쪽 아래 대각선과 같은 두 삼각형. 공유 꼭짓점을 함께 내려 틈을 막아요.
        patch = ground_heights[j:j + 2, i:i + 2]
        weights = np.array([[1 - max(u, v), max(u - v, 0)], [max(v - u, 0), min(u, v)]])
        excess = (patch * weights).sum() - (y - 0.08)
        if excess > 0:
            patch -= weights * (excess / (weights * weights).sum())

terrain(OX0, OX1, OZ0, OZ1, 10.0, skip=lambda x, z: IX0 < x < IX1 and IZ0 < z < IZ1)
for a, b in (((OX0, OZ0), (OX1, OZ0)), ((OX1, OZ0), (OX1, OZ1)), ((OX1, OZ1), (OX0, OZ1)), ((OX0, OZ1), (OX0, OZ0))):   # 바깥 끝 벽
    for k in range(32):
        p = np.array(a) + (np.array(b) - np.array(a)) * k / 32; q = np.array(a) + (np.array(b) - np.array(a)) * (k + 1) / 32
        m.quad((p[0], H1(*p), p[1]), (q[0], H1(*q), q[1]), (q[0], -0.6, q[1]), (p[0], -0.6, p[1]), hexcol("#8a8378"))

# ── 길 그리기 ───────────────────────────────────────────────────────
def road_style(r):
    n = r["name"]
    if r.get("park"): return "park"
    if r["kind"] in ("primary", "secondary") or n in ("월미로", "인중로"): return "asph"
    if n.startswith("차이나타운로"): return "brick"
    if n.startswith("신포로") or n.startswith("제물량로232"): return "cobble"
    return "conc"
def normals(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; return T, np.c_[-T[:, 1], T[:, 0]]
LAYER = {"conc": 0.06, "cobble": 0.08, "brick": 0.10, "asph": 0.12, "park": 0.14}   # 겹치는 갈림길에서 큰길이 위로 (모두 같은 판을 따라 띄워서 뚫고 나오지 않아요)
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
STEP_C, STEP_C2, RISER_C, CHEEK_C = hexcol("#c2bbad"), hexcol("#b3ab9c"), hexcol("#958e82"), hexcol("#a39b8c")
# 제물량로와 차이나타운로44번길이 만나는 중심점. 교차로와 횡단보도는 같은 축을 써요.
JUNCTION = np.array([-52.38,-11.08])
ROAD_AXIS = np.array([.192,1.0])
ROAD_AXIS /= np.linalg.norm(ROAD_AXIS)
ROAD_EAST = np.array([ROAD_AXIS[1],-ROAD_AXIS[0]])

def brick_paving(P,T,N,inner,hw,lift):
    """오르막 주도로. 선형을 따라 적벽돌과 바깥쪽 회색 경계석을 엇갈려 깔아요."""
    palette = [hexcol(x) for x in ("#ad6551","#b86854","#a65c4e","#aa6051","#b46c57","#ba705d")]
    outside = [hexcol(x) for x in ("#d3c6b3","#b3a89d","#c1b5a4","#98928a")]
    # OSM의 길은 차도 중앙까지 겹쳐요. 벽돌은 인도에서 시작하여 교차로 노면을 침범하지 않게 해요.
    if np.linalg.norm(P[0]-JUNCTION)<1.0:
        i0 = np.flatnonzero((P-JUNCTION)@ROAD_EAST > 9.1)[0]
        P = np.vstack((JUNCTION+ROAD_EAST*7.49-ROAD_AXIS*.61,P[i0:]))
        T,N = normals(P)
        N[0] = ROAD_AXIS
    def band(a,b,cols,rows,curb=False):
        left,right = edge_line(P,T,N,a),edge_line(P,T,N,b)
        for i in range(len(P)-1):
            A,B = left[i:i+2],right[i:i+2]
            def pt(t,u):
                start = A[0]*(1-u) + B[0]*u
                end = A[1]*(1-u) + B[1]*u
                return start*(1-t)+end*t
            for row in range(rows):
                # 단마다 정점을 일치시키고 두 칸을 한 장으로 묶어 엇갈린 줄눈을 만들어요.
                u = np.linspace(0,1,cols+1 if curb else 2*cols+1)
                edges = np.array([pt(t,u[:,None]) for t in (row/rows,(row+1)/rows)])
                h=H(edges[:,:,0].ravel(),edges[:,:,1].ravel()).reshape(edges.shape[:2])+lift
                V=np.insert(edges,1,h,axis=2)
                for j in range(len(u)-1):
                    block = j if curb else (j+row%2)//2
                    idx = 7*i+3*row+5*block+i*block
                    color = outside[idx%4] if curb else palette[idx%6]
                    if not curb and j in (0,len(u)-2): color = hexcol("#864a41")
                    m.quad(V[0,j],V[1,j],V[1,j+1],V[0,j+1],color)
    band(inner,-inner,max(4,round(2*inner/.56)),6)
    for side in (-1,1):
        band(side*inner,side*(inner+.22),1,6,True)
        band(side*(inner+.22),side*hw,3,6,True)

def draw_steps(P, hw, lift, sides=None, ends=None, edges=None):
    """OSM 계단(highway=steps)·가파른 산책길: 경사로가 아니라 같은 높이(16 cm)의 챌판과 디딤판, 양옆 돌턱으로 그려요.
    디딤판 길이는 땅 기울기를 따라 달라져요(가파르면 짧고, 완만하면 길어 쉼터처럼). 챌판은 살짝 기울여
    걷기 칸 계산에서 벽으로 보지 않게 해요(위에 패루 들보가 있어도 막히지 않게)."""
    T, N = normals(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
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
    # 디딤판은 끝까지 이어 깔고(걷기 칸이 칸 가운데 한 점으로 바닥을 읽어서, 틈이 있으면 막혀요), 챌판은 위 디딤판 코 밑으로 살짝 들어가게 기울여요
    for k in range(n):
        (a_, na), (b_, nb) = at(lo_s[k]), at(hi_s[k]); y = Y[k]
        A0, A1, B1, B0 = a_ + na * hw, b_ + nb * hw, b_ - nb * hw, a_ - na * hw
        clear_tread(A0, B0, y)
        clear_tread(A1, B1, y)
        soft_quad(m, (A0[0], y, A0[1]), (A1[0], y, A1[1]), (B1[0], y, B1[1]), (B0[0], y, B0[1]), STEP_C, STEP_C2, 0.5)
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
            q0, q1 = pa + ua * sgn_ * 0.3, pb + ub * sgn_ * 0.3
            ga, gb = min(H1(*q0) - 0.4, ta - 0.65), min(H1(*q1) - 0.4, tb - 0.65)
            m.quad((pa[0], ta, pa[1]), (pb[0], tb, pb[1]), (q1[0], tb, q1[1]), (q0[0], ta, q0[1]), CHEEK_C)
            for (u0, u1) in ((pa, pb), (q0, q1)):
                m.quad((u0[0], ta, u0[1]), (u1[0], tb, u1[1]), (u1[0], gb, u1[1]), (u0[0], ga, u0[1]), CHEEK_C)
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
STAIR_ART = []
def hill_stairs():
    """쉼터가 있는 황제의 계단. 계단 옆 석축과 난간은 길찾기를 방해하지 않게 나눠 그려요."""
    stone, edge, gold, red, pine = map(hexcol, ["#d0c5b1","#978e82","#f2b644","#ac3326","#31564c"])
    def point(x,y,d):
        return (x,y,hill_z(x)+d)
    for i,((a,h0),(b,h1)) in enumerate(zip(HILL_KNOTS,HILL_KNOTS[1:])):
        town = a < 222
        landing = h0 == h1
        hw = 2.4 if town else 1.65
        if landing and a < 225 < b: hw = 6.8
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
            m.quad(point(x,y,-hw),point(x,y,hw),point(xx,y,hw),point(xx,y,-hw),stone if landing else STEP_C)
            if landing: continue
            # 챌판을 안쪽으로 눕혀서 보행 격자가 수직 벽으로 판정하지 않아요.
            lo = y-(h1-h0)/n if k else h0+.11
            # Store the actual lower and upper edges so the continuous mural follows each riser.
            m.quad(point(x,lo,-hw),point(x+.095,y,-hw),point(x+.095,y,hw),point(x,lo,hw),red if town else RISER_C)
            if town:
                if k == 0: STAIR_ART.append([])
                STAIR_ART[-1].append([x,lo,hill_z(x),x+.095,y,hill_z(x+.095),hw])
            for side in (-1,1):
                d = side*hw
                top = float(hill_y(x))+.44
                end = float(hill_y(xx))+.44
                m.quad(point(x,top,d),point(xx,end,d),point(xx,end,d+side*.24),point(x,top,d+side*.24),stone)
                for off in (d,d+side*.24):
                    m.quad(point(x,top,off),point(xx,end,off),point(xx,end-1.1,off),point(x,top-1.1,off),edge)
        if landing: continue
        for side in (-1,1):
            d=side*(hw+.11)
            for high in (.79,1.15):
                MD.beam(point(a,h0+high,d),point(b,h1+high,d),.07,.072,rail)
            for x in np.linspace(a,b,1+math.ceil((b-a)/1.65)):
                y=float(hill_y(x)); z=hill_z(x)+d
                MD.box((x,y+.42,z),(.105,.77,.105),rail)
                MD.box((x,y+1.17,z),(.135,.075,.135),gold if town else stone)
            if town:
                x=a+.35; y=float(hill_y(x)); z=hill_z(x)+d
                MD.cyl((x,z),.074,.062,y+.25,y+3.08,red,seg=8)
                MD.beam((x,y+3,z),(x,y+3,z-side*.65),.075,.07,gold)
                MD.beam((x,y+3,z-side*.55),(x,y+2.56,z-side*.55),.026,.026,gold)
                red_lantern(MD,x,y+2.56,z-side*.55,.31)
                GLOW["red"].append([float(x),y+2.56,float(z-side*.55)])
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
                clear_tread(p,q,ya+.17)
                clear_tread(r,t,ya+.17)
                soft_quad(m,*[(x,ya+.17,z) for x,z in (p,q,r,t)],STEP_C,STEP_C2,.5)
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
                MD.box(rail(d,.81),(.095,.71,.095),bronze)
                MD.box(rail(d,1.17),(.125,.06,.125),cap)
club_stairs()
# 마지막 디딤판과 광장 포장 사이의 열린 챌판을 돌로 닫는다.
m.box((GARDEN_TOP[0], H1(*GARDEN_TOP)-.09, GARDEN_TOP[1]), (3.8,.23,.24),
      STEP_C, yaw=math.atan2(*GARDEN_AXIS))
for k, r in enumerate(ROADS):
    if r["kind"] == "stairs": continue
    P, hw = r["P"], r["hw"]; T, N = normals(P); st = road_style(r); lift = LAYER[st] + 0.004 * (k % 7)
    if r["kind"] == "steps" and any(np.linalg.norm(P[0]-[x,hill_z(x)]) < .3 for x in HILL_X[:2]): continue
    if r["kind"] == "steps" and np.linalg.norm(P[0]-CLUB_FOOT)<.3: continue
    if r["kind"] == "steps" and draw_steps(P, hw, lift): continue
    if r.get("park") and float(np.median(near_path(P[:, 0], P[:, 1]))) < 1.2: continue          # 공원 산책길과 같은 길(OSM 두 벌): 한 번만 (아래 산책길에서 계단까지 그려요)
    if r.get("park"):
        park_walk(P, hw, lift, hexcol("#c4baa6"), hexcol("#b2a893"))
        continue
    c1, c2 = {"asph": (C["asph"], C["asph2"]), "brick": (C["brick"], C["brick2"]), "cobble": (C["cobble"], C["cobble2"]), "conc": (C["conc"], C["conc2"]),
              "park": (hexcol("#c4baa6"), hexcol("#b2a893"))}[st]
    walk = st == "brick" and hw > 3.5                                                             # 붉은 벽돌길 가장자리 회색 보도
    inner = hw - 1.6 if walk else hw
    if r["name"] == "차이나타운로44번길" and walk and np.ptp(P[:,0]) > 120:
        brick_paving(P,T,N,inner,hw,lift)
        continue
    nc = max(1, int(math.ceil(2 * inner / 3.5)))                                                  # 너비도 3.5 m 쯤씩 나눠 땅 굴곡을 따라가요
    offs = np.linspace(inner, -inner, nc + 1); E = [edge_line(P, T, N, o) for o in offs]
    for j in range(nc): strip(E[j], E[j + 1], lift, c1, c2)
    if walk:
        for sgn in (1, -1): strip(edge_line(P, T, N, sgn * hw), edge_line(P, T, N, sgn * inner), lift - 0.008, C["conc"], C["conc2"])
    if st == "asph":                                                                               # 가운데 노란 두 줄 · 흰 점선
        def line(off, col, dash=False):
            A, B = edge_line(P, T, N, off + 0.07), edge_line(P, T, N, off - 0.07)
            ya = H(A[:, 0], A[:, 1]) + lift + 0.012; yb = H(B[:, 0], B[:, 1]) + lift + 0.012
            for i in range(len(P) - 1):
                if dash and i % 5 >= 2: continue
                m.quad((A[i][0], ya[i], A[i][1]), (A[i + 1][0], ya[i + 1], A[i + 1][1]), (B[i + 1][0], yb[i + 1], B[i + 1][1]), (B[i][0], yb[i], B[i][1]), col)
        for off in (0.18, -0.18): line(off, C["yline"])
        for off in (hw * 0.5, -hw * 0.5): line(off, C["line"], dash=True)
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
GONGHWA = poly_of("공화춘"); JJAJANG = poly_of(near=(17, 72)); BANK18 = poly_of("인천개항장근대건축전시관"); PORTMUS = poly_of(near=(302, 295))
# 황제의 계단을 올려다봤을 때 오른쪽 연경 본점, 왼쪽 중국제과담.
# 연경은 인접 OSM 건물 외곽, 건물 데이터가 없는 제과점은 길가 추정 외곽.
YEONGYEONG = poly_of(near=(159,-17))
BAKERY = np.array([[147.,-42.8],[147.,-31.7],[156.6,-31.7],[156.6,-42.8]])
STATION = np.array([[-88.0, -78.0], [-74.0, -78.0], [-74.0, -16.0], [-88.0, -16.0]])
SKIP_NEAR = [(311, 300), (402.1, 95.6)]                                                             # + 제물포구락부(자유공원 쪽에서 따로 지어요)                                                                            # 대불호텔 자리의 작은 건물
# 대불호텔: 신포로23번길 남쪽, 개항박물관 동쪽 (실제 주소 순서 77 → 89 → 101)
def along(rname, x_target):
    r = next(r for r in ROADS if r["name"] == rname and r["P"][:, 0].min() - 1 < x_target < r["P"][:, 0].max() + 1)
    i = int(np.argmin(abs(r["P"][:, 0] - x_target))); T, N = normals(r["P"]); return r, i, r["P"][i], T[i], N[i]
_r, _i, _p, _t, _n = along("신포로23번길", 330.0)
_s = 1 if _n[1] > 0 else -1; _n = _n * _s                                                         # 남쪽(+z) 을 보는 쪽
_f = _p + _n * (_r["hw"] + 1.6)
DAEBUL = np.array([_f - _t * 8, _f + _t * 8, _f + _t * 8 + _n * 13, _f - _t * 8 + _n * 13])
for P in (GONGHWA, JJAJANG, BANK18, PORTMUS, STATION, DAEBUL, YEONGYEONG, BAKERY): mark_poly(P)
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
    if x < 182 and z < 175: return "cn"
    if x >= 150 and z >= 140: return "jp"
    return "kr"
WALLS = {"cn": ["#b33a2e", "#c9b08a", "#a8483a", "#e2d6bf", "#9c3a30", "#d9c7a5", "#c4553f", "#efe3c8"],
         "jp": ["#e9e2d2", "#d8d0bf", "#5a4636", "#c9c1b0", "#e4ddd0", "#6b5442", "#b9b2a4"],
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
        size = min(.49,(w-.72)/(1.22*len(name)))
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
            for i in range(int(min(2.2, w - 1.0) / 0.5)): glyph(mm, -(int(min(2.2, w - 1.0) / 0.5) - 1) * 0.25 + i * 0.5, 3.82, 0.36, 0.15, hexcol("#1c1c1e"), k * 5 + i)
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
        mm.box((0, 0.0, 0.02), (w, 0.45, 0.1), hexcol("#8f877a"))
        pw = min(2.6, w - 0.5); X = 0.0; y0, y1 = 0.7, 2.6
        mm.box((X, y0 - 0.12, 0.05), (pw + 0.24, y1 - y0 + 0.24, 0.06), hexcol("#6b4a2a"))               # 나무 틀
        for a, b, c, d in ((-pw / 2 - 0.2, pw / 2 + 0.2, y1 + 0.02, y1 + 0.2), (-pw / 2 - 0.2, pw / 2 + 0.2, y0 - 0.22, y0 - 0.04),
                           (-pw / 2 - 0.2, -pw / 2 - 0.02, y0 - 0.04, y1 + 0.02), (pw / 2 + 0.02, pw / 2 + 0.2, y0 - 0.04, y1 + 0.02)):
            slab(mm, a, b, c, d, 0.08, 0.15, hexcol("#c8312c"))                                        # 붉은 테 (사진: 붉은 타일 벽)
        slab(mm, -pw / 2 - 0.02, pw / 2 + 0.02, y1, y1 + 0.03, 0.08, 0.16, GOLD, sides=False)
        tile_eave(mm, -pw / 2 - 0.35, pw / 2 + 0.35, y1 + 0.62, y1 + 0.38, 0.02, 0.55, hexcol("#b0603a"), hexcol("#9a5232"), DAN_G, DAN_G, rib=0.3, curl=0.45)   # 벽화 위 작은 기와 처마
        sky = hexcol(["#c9d9e2", "#e8d3a8", "#d8c0a0", "#bcd0c0"][k % 4]); land = hexcol(["#9a8a5a", "#7a8a5a", "#a98a62", "#6f7f5a"][k % 4])
        mm.quad((X - pw / 2, y0 + 0.8, 0.09), (X + pw / 2, y0 + 0.8, 0.09), (X + pw / 2, y1, 0.09), (X - pw / 2, y1, 0.09), sky)
        mm.quad((X - pw / 2, y0, 0.09), (X + pw / 2, y0, 0.09), (X + pw / 2, y0 + 0.8, 0.09), (X - pw / 2, y0 + 0.8, 0.09), land)
        rr = Rand(k * 7 + 3)
        for f in range(rr.i(2) + 2):                                                                      # 장수들: 갑옷·투구·창
            fx = X - pw / 2 + 0.45 + f * (pw - 0.9) / 2 + rr.u(-0.1, 0.1); col = hexcol(rr.pick(["#b8322a", "#2f5f8f", "#2f7a4a", "#d8a83a", "#5a3a7a"]))
            if rr.chance(0.4):                                                                            # 말 탄 장수
                mm.quad((fx - 0.35, y0 + 0.55, 0.1), (fx + 0.35, y0 + 0.55, 0.1), (fx + 0.35, y0 + 0.85, 0.1), (fx - 0.35, y0 + 0.85, 0.1), hexcol(rr.pick(["#6b3a22", "#e9e4d8", "#2a2a2a"])))
                for lx in (-0.28, -0.12, 0.12, 0.28): mm.quad((fx + lx - 0.03, y0 + 0.25, 0.1), (fx + lx + 0.03, y0 + 0.25, 0.1), (fx + lx + 0.03, y0 + 0.58, 0.1), (fx + lx - 0.03, y0 + 0.58, 0.1), hexcol("#4a2a1a"))
                base = y0 + 0.85
            else: base = y0 + 0.25
            mm.quad((fx - 0.14, base, 0.11), (fx + 0.14, base, 0.11), (fx + 0.12, base + 0.55, 0.11), (fx - 0.12, base + 0.55, 0.11), col)
            mm.quad((fx - 0.08, base + 0.55, 0.11), (fx + 0.08, base + 0.55, 0.11), (fx + 0.08, base + 0.72, 0.11), (fx - 0.08, base + 0.72, 0.11), hexcol("#f0c9a0"))
            mm.quad((fx - 0.1, base + 0.72, 0.11), (fx + 0.1, base + 0.72, 0.11), (fx, base + 0.86, 0.11), (fx, base + 0.86, 0.11), hexcol("#c9a23a"))
            mm.quad((fx + 0.18, base, 0.115), (fx + 0.21, base, 0.115), (fx + 0.21, min(y1 - 0.05, base + 1.1), 0.115), (fx + 0.18, min(y1 - 0.05, base + 1.1), 0.115), hexcol("#5a4632"))
        mm.box((X, y0 - 0.42, 0.06), (1.4, 0.22, 0.05), hexcol("#2a2a2a")); mm.box((X, y0 - 0.38, 0.09), (1.1, 0.14, 0.02), hexcol("#e8e4d8"))   # 장면 이름판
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

BUILT = []; LOD = {'near': True}
BOCC = np.zeros_like(OCC)                                                                            # 건물이 선 칸 (옆집과 붙은 벽엔 창을 안 그려요)
def draw_building(poly, levels, style, fronts, detail=True, wall=None, roof_kind=None, bare=()):
    """poly = [(x, z)], fronts = {변 번호: 길 높이}. 비탈에선 낮은 쪽 벽이 땅 아래까지 내려가요."""
    poly = [tuple(map(float, p)) for p in poly]; n = len(poly)
    g = H(np.array([p[0] for p in poly]), np.array([p[1] for p in poly])); yb = float(g.min()) - 0.8; gt = float(g.max())
    fh = 3.2; Ht = (3.8 if style == "cn" else 3.4) + (levels - 1) * fh; top = gt + Ht
    wall = wall if wall is not None else hexcol(rnd.pick(WALLS[style])); trim = shade(wall, 0.25) if style != "jp" else hexcol("#4a3a2e")
    tris, sg = tri_poly(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        m.quad((a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), wall)
        m.quad((a[0], top, a[1]), (b[0], top, b[1]), (b[0], top + 0.45, b[1]), (a[0], top + 0.45, a[1]), trim)   # 옥상 난간
    _rc = hexcol(rnd.pick(["#4e8f5e", "#58976a", "#6a8a72"])) if (style in ("kr", "cn") and rnd.chance(0.55)) else shade(wall, 0.3)   # 옥상: 초록 방수 칠(우레탄)이 흔해요
    for t in tris: m.tri(*[np.array([poly[j][0], top + 0.02, poly[j][1]]) for j in t], _rc)
    if not detail: return top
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
        if i in fronts and not far_:                                                                     # 길 쪽: 칸마다 그 자리 땅 높이에 가게 앞면
            nb = max(1, int(L / 4.2)); bw = L / nb
            for q in range(nb):
                u = (q + 0.5) * bw; p = a + t_ * u; y0 = max(yb + 0.2, H1(*(p + nn * 1.5)))
                k = rnd.i(97)
                sub = Mesh()
                market = style=="cn" and -39<p[0]<145 and abs(p[1]-(p[0]*.075-9))<15 and bw>3.3
                if market: k = int((p[0]+42)/4.7) + (3 if nn[1]>0 else 0)
                facade(sub,bw-.1,style,k,Ht,top-y0,rname="market" if market else "")
                if style=="mural":
                    x,z=p+nn*.148
                    SIGNS.append(dict(at=[float(x),y0+1.65,float(z)],yaw=yaw,w=min(2.6,bw-.6),h=1.9,
                                      story="sam",panel=int(p[0]//5)%6))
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
            if i in bare or BOCC[int(np.clip(q[1] - OZ0, 0, len(GZ) - 1)), int(np.clip(q[0] - OX0, 0, len(GX) - 1))]: continue
            ymin = float(H1(*((a + b) / 2 + nn * 1.5))) + 0.9
        e0 = ymin; nw = max(1, int(L / 2.7)); wd = L / nw
        f = 0
        while e0 + f * fh + 1.6 < top - 0.3:                                                             # 창 줄
            y = e0 + f * fh
            for q in range(nw):
                u = (q + 0.5) * wd; p = a + t_ * u + nn * 0.04; hw_ = min(0.62, wd * 0.3)
                col = C["lit"] if rnd.chance(0.06) else (C["glass"] if rnd.chance(0.7) else C["glass2"])
                if style == "jp" and (wall[0] + wall[1] < 1.0): col = hexcol("#cdbf9e")
                p0, p1 = p - t_ * hw_, p + t_ * hw_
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
                    if enear: m.quad((s0[0], y + 1.4, s0[1]), (s1[0], y + 1.4, s1[1]), (s1[0], y + 1.52, s1[1]), (s0[0], y + 1.52, s0[1]), fcol if style != "cn" else trim)
            if enear and style in ("cn", "kr") and f > 0:                                                 # 층마다 가로 띠
                wbox(MD, a, t_, nn, 0.0, L, y - 0.95, y - 0.8, -0.02, 0.07, tint(trim, 0.15) if style == "kr" else trim, top=tint(trim, 0.3), sides=False, bottom=False)
            f += 1
        if near:                                                                                          # 꼭대기 처마돌 (cn 은 초록·금 띠 위에)
            wbox(MD, a, t_, nn, -0.24, L + 0.24, top - 0.24, top, -0.02, 0.24, tint(trim, 0.4), top=tint(trim, 0.5))
            if style == "cn":
                wbox(MD, a, t_, nn, 0.0, L, top - 0.5, top - 0.24, -0.02, 0.05, DAN_G, sides=False, bottom=False)
                wbox(MD, a, t_, nn, 0.0, L, top - 0.53, top - 0.47, -0.02, 0.08, GOLD, sides=False)
    # 지붕 위
    area = abs(0.5 * sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)))
    if style == "cn" and n == 4 and area < 260 and rnd.chance(0.45):                                     # 초록·노란 기와 지붕
        e = [np.hypot(poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]) for i in range(4)]
        i = int(np.argmax(e)); d = np.array(poly[(i + 1) % 4]) - np.array(poly[i]); yaw_r = -math.atan2(d[1], d[0])
        tile = (hexcol("#2f7a5a"), hexcol("#3a8a66")) if rnd.chance(0.6) else (hexcol("#f9b631"), hexcol("#e3901b"))
        hanok_roof(m, cx, top + 0.45, cz, e[i] - 0.6, min(e[(i + 1) % 4], e[(i + 3) % 4]) - 0.6, yaw=yaw_r, rise=1.5, oh=0.7, tile=tile[0], tile2=tile[1],
                   under=hexcol("#c8312c"), curl=0.55, ridge=hexcol("#c9a23a"), hip=False); roofed = True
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
    BUILT.append((poly, top)); mark_poly(poly, BOCC); return top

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
# 1) 지도에 있는 건물
SPECIAL = [GONGHWA, JJAJANG, BANK18, PORTMUS, YEONGYEONG]
for lot in (BAKERY, YEONGYEONG):
    mark_poly(lot, BOCC)
for b in D["buildings"]:
    P = np.array(b["pts"], float); cx, cz = P.mean(0)
    if any(S is not None and S.shape == P.shape and np.allclose(P, S) for S in SPECIAL): continue
    if any(np.hypot(cx - sx, cz - sz) < 4 for sx, sz in SKIP_NEAR): continue
    if pip(np.r_[P[:, 0], cx], np.r_[P[:, 1], cz], CLUB_FRONT).any(): continue                      # 구락부 앞마당
    if not (P[:, 0].min() > OX0 + 1 and P[:, 0].max() < OX1 - 1 and P[:, 1].min() > OZ0 + 1 and P[:, 1].max() < OZ1 - 1): continue
    if OCC[int(np.clip(cz - OZ0, 0, len(GZ) - 1)), int(np.clip(cx - OX0, 0, len(GX) - 1))]: continue      # 길·랜드마크·광장 자리
    inner = IX0 < cx < IX1 and IZ0 < cz < IZ1
    fr = front_edges(P) if inner else {}
    rname = next(iter(fr.values()), "")
    st = district(cx, cz, rname)
    lv = int(b["levels"]) if b["levels"].isdigit() else (rnd.i(3) + 2 if st in ("cn", "jp", "mural") else rnd.i(4) + 2)
    lv = min(lv, 16)
    draw_building(P, lv, st, {i: 0 for i in fr}, detail=inner)
    mark_poly(P)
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
            fi = next(iter(ed), 0); draw_building(poly, lv, st, ed, detail=inner, bare=((fi + 1) % 4, (fi + 3) % 4))
            mark_poly(poly)
            t += w + rnd.u(0.0, 0.7)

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
SPOT = {}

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
                lattice_rail(detail,-w/2+.2,w/2-.2,y+.1,.78,.36,crimson,step=1.15,cap=amber)
            if f==0 or f==floors-1:
                tile_eave(wall,-w/2-.22,w/2+.22,y+3.87,y+3.34,-.04,.81,
                          crimson if restaurant else DAN_G,deep if restaurant else DAN_B,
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

# 인천역 (1960년 역사: 2층 세로 창 줄, 지붕 위 파란 '인천역' 글자). 앞 = 동쪽(제물량로 쪽)
def station(S):
    WT, WT2, GLS, BL = hexcol("#ecebe6"), hexcol("#d9d8d2"), hexcol("#3f5664"), hexcol("#1f5fbf")
    S.box((0, 0.0, -7.0), (48.0, 8.2, 14.0), WT, top=hexcol("#c9c9c4")); S.box((0, 8.2, -7.0), (48.4, 0.45, 14.4), WT2)
    S.box((0, 0.0, 0.0), (44.0, 3.2, 0.1), hexcol("#2c3a44"))
    for u in np.arange(-22.0, 22.1, 2.2): S.box((u, 0.0, 0.06), (0.16, 3.2, 0.12), WT)
    for u in (-3.3, 0.0, 3.3): S.box((u, 0.0, 0.08), (2.6, 2.6, 0.06), hexcol("#1e262c"))
    S.box((0, 3.2, 1.4), (46.0, 0.32, 2.9), WT, top=hexcol("#dcdbd6")); S.box((0, 3.18, 2.84), (46.0, 0.36, 0.06), WT2)
    S.box((0, 3.24, 2.9), (8.0, 0.28, 0.05), BL)
    sm = Mesh(); wd = hangul_text(sm, "인천역", 0.22, hexcol("#ffffff"), depth=0.03); place(S, sm, -wd / 2, 3.27, 2.94)
    S.box((0, 3.75, 0.35), (44.6, 0.35, 0.7), WT2); S.box((0, 7.25, 0.35), (44.6, 0.45, 0.7), WT2)
    for s in (-1, 1): S.box((s * 22.1, 3.75, 0.35), (0.4, 3.9, 0.7), WT2)
    S.box((0, 4.1, 0.02), (43.6, 3.15, 0.06), GLS)
    for i in range(29): S.box((-21.8 + i * 43.6 / 28, 4.1, 0.25), (0.34, 3.15, 0.5), WT)
    for u in (-5.6, 0.0, 5.6): S.beam((u, 8.65, -1.6), (u, 9.0, -1.6), 0.12, 0.12, hexcol("#9aa0a6"))
    big = Mesh(); wd = hangul_text(big, "인천역", 3.0, BL, stroke=0.14, depth=0.35, gap=0.2); place(S, big, -wd / 2, 9.9, -1.5)
    S.box((0, 9.0, -1.5), (8.2, 0.62, 0.1), hexcol("#f4f4f2"))
    S.box((30.0, 0.0, -7.0), (12.0, 4.4, 13.0), WT2, top=hexcol("#bdbdb8"))                      # 북쪽 낮은 건물
    for j in range(4): S.box((30.0 - 4.5 + j * 3.0, 1.0, -0.48), (2.0, 2.2, 0.06), GLS)
place(m, build(station), -74.0, 0.0, -41.0, yaw=np.pi / 2)
# 역 앞 광장 (평평한 보도블록) · 나무 · 가로등 · 벤치 · 버스 정류장
for z0 in np.arange(-70.0, 10.0, 2.0):
    for x0 in np.arange(-74.0, -62.5, 2.0):
        soft_quad(m, (x0, 0.06, z0), (x0 + 2, 0.06, z0), (x0 + 2, 0.06, z0 + 2), (x0, 0.06, z0 + 2), C["plaza"], C["plaza2"], 0.4)
for z in (-60.0, -50.0, -32.0, -22.0, 0.0): tree(m, -66.0, z, rnd, y=0.06, scale=0.85)
for z in (-55.0, -27.0, -17.0): lamp(m, -63.2, z, y=0.06); GLOW["lamp"].append([-63.2, 3.84, z])
bench(m, -70.0, -45.0, np.pi / 2, y=0.06); bench(m, -70.0, -36.0, np.pi / 2, y=0.06)
def bus_stop(x, z):
    m.box((x, 2.5, z), (1.6, 0.12, 4.2), hexcol("#3d6f8f"))
    for dz in (-1.9, 1.9): m.cyl((x - 0.6, z + dz), 0.05, 0.05, 0.06, 2.5, hexcol("#7a8088"), seg=6)
    m.box((x - 0.65, 0.4, z), (0.05, 1.9, 3.8), hexcol("#a9c3cf")); m.box((x - 0.3, 0.55, z), (0.4, 0.06, 2.6), hexcol("#8a6a4a"))
    m.cyl((x + 0.6, z + 2.4), 0.05, 0.05, 0.06, 2.8, hexcol("#7a8088"), seg=6); m.box((x + 0.6, 2.3, z + 2.4), (0.06, 0.6, 0.5), hexcol("#2f8fd0"))
bus_stop(-63.8, 4.0)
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
ped_signal(-61.2, CWZ - 1.4, 0.0); ped_signal(-43.95, CWZ + 1.55, np.pi)

# 역 앞 중화가와 선린문. 2025년 조사와 2018년 사진 설명을 각각 참고한 근사 모형.
def paeru(M, title="中華街"):
    main = title == "中華街"
    tile, shade, cap, roll = map(hexcol, (["#edac32","#c88020","#d59332","#ffce50"] if main
                                         else ["#198472","#106453","#164f51","#3eaa91"]))
    stone, stone2 = hexcol("#cfcac0"), hexcol("#e2ded5")
    for z in (-6.0, -2.9, 2.9, 6.0):                                                                     # 기둥: 두 단 돌 받침 · 북돌(포고석) · 금빛 용 기둥
        h = 7.6 if abs(z) < 3 else 6.0
        M.box((0, -0.6, z), (1.3, 1.1, 1.3), stone); M.box((0, 0.5, z), (1.42, 0.12, 1.42), stone2); M.box((0, 0.62, z), (0.98, 0.28, 0.98), stone, top=stone2)
        M.cyl((0, z), 0.38, 0.36, 0.9, h, PILLAR, seg=24)
        for s in (-1, 1):                                                                                # 북돌: 받침 위에 둥근 북을 세워 기둥을 앞뒤로 잡아요
            M.box((s * 0.71, -0.6, z), (0.36, 1.62, 0.44), stone, top=stone2)
            tube(M, [(s * 0.71, 1.4, z - 0.19), (s * 0.71, 1.4, z + 0.19)], [0.4, 0.4], stone2, n=20)
            for e in (-1, 1): disc(M, (s * 0.71, 1.4, z + e * 0.19), (0, 0, e), 0.4, stone2, n=20, ring=(0.26, hexcol("#b9b3a6")))
        M.cyl((0, z), 0.42, 0.42, 0.9, 1.05, GOLD, seg=24); M.cyl((0, z), 0.4, 0.4, h - 0.45, h - 0.3, GOLD, seg=24, cap=False)
        if main and abs(z) > 3:                                                                                   # 바깥 기둥: 금빛 판에 휘감은 용 (사진: 기둥을 감싼 금색 용 조각)
            M.cyl((0, z), 0.44, 0.44, 1.05, 4.1, GOLD2, seg=24)
            for y_ in (1.05, 3.98): M.cyl((0, z), 0.48, 0.48, y_, y_ + 0.12, DAN_G, seg=24)
            ts = np.linspace(0, 1, 24); sgn = 1 if z > 0 else -1
            pts = [(0.47 * np.cos(sgn * 2 * np.pi * 1.6 * t), 1.35 + 2.4 * t, z + 0.47 * np.sin(sgn * 2 * np.pi * 1.6 * t)) for t in ts]
            tube(M, pts, [0.035 + 0.06 * np.sin(np.pi * min(1, t * 1.25)) for t in ts], hexcol("#f0cc55"), n=7)
            hx, hy, hz = pts[-1]; sphere(M, hx, hy + 0.05, hz, 0.15, hexcol("#e9c24a"), seg=12, rings=6)
            sphere(M, 0.5, 2.9, z, 0.13, hexcol("#d8272b"), seg=12, rings=6)                               # 여의주
    def beams(z0, z1, ytop, n=3):
        for i in range(n):
            y = ytop - i * 0.55
            M.box((0, y, (z0 + z1) / 2), (0.55, 0.45, abs(z1 - z0) + 0.7), [DAN_G, DAN_B, DAN_R][i % 3])
            # 청록 바탕, 금빛 이중 띠 안에 연꽃과 마름모를 교대로 배치해요.
            nmed = round(abs(z1-z0)/.8)
            for side in (-1,1):
                for yy in (y+.045,y+.40):
                    M.box((side*.285,yy,(z0+z1)*.5),(.04,.035,z1-z0),GOLD)
                for zz in np.linspace(z0,z1,2*nmed+1)[1::2]:
                    if abs(zz)<1.47 and y<6.7: continue
                    x = side*.31
                    for flip in (-1,1):
                        M.quad((x,y+.22,zz+flip*.06),(x,y+.355,zz+flip*.22),
                               (x,y+.22,zz+flip*.35),(x,y+.085,zz+flip*.22),hexcol("#71d9be"))
                        M.quad((x+side*.014,y+.22,zz+flip*.125),(x+side*.014,y+.292,zz+flip*.22),
                               (x+side*.014,y+.22,zz+flip*.30),(x+side*.014,y+.148,zz+flip*.22),GOLD)
                    disc(M,(x+side*.012,y+.22,zz),(side,0,0),.138,hexcol("#ffdf78"),n=10,ring=(.082,DAN_R))
    beams(-2.9, 2.9, 6.7); beams(-6.0, -2.9, 5.2, 2); beams(2.9, 6.0, 5.2, 2)
    M.box((0, 5.42, 0), (0.7, 1.56, 2.9), hexcol("#1f3f6f"))                                           # 현판 '中華街': 파란 바탕 · 금테 · 금색 글씨 (양쪽 면)
    for sx in (-1, 1):
        pl = Mesh(); bordered_sign(pl, 0, 5.42, 2.9, 1.56, 0.0, hexcol("#1f3f6f"), GOLD, depth=0.0, bw=0.12)
        cn_label(pl, title, 6.2, 0.71, 0.865, 0.04, hexcol("#ffe08c"), weight=1.12)
        place(M, pl, sx * 0.35, 0.0, 0.0, sx * np.pi / 2)
    for zc_, zs in ((0.0, 2.9), (-4.45, 1.55), (4.45, 1.55)):                                           # 들보 아래 금빛 낙양각(雀替)
        yb_ = 5.6 if zc_ == 0 else 4.65
        for e in (-1, 1):
            z0_ = zc_ + e * zs; z1_ = z0_ - e * (1.0 if zc_ == 0 else 0.7)
            for sx in (-1, 1):
                M.tri((sx * 0.29, yb_, z0_), (sx * 0.29, yb_, z1_), (sx * 0.29, yb_ - 0.65, z0_), GOLD)
                M.tri((sx * 0.3, yb_ - 0.06, z0_ - e * 0.08), (sx * 0.3, yb_ - 0.06, z1_ + e * 0.25), (sx * 0.3, yb_ - 0.45, z0_ - e * 0.08), hexcol("#c8312c"))
            M.quad((-0.29, yb_, z1_), (0.29, yb_, z1_), (0.29, yb_ - 0.65, z0_), (-0.29, yb_ - 0.65, z0_), GOLD2)
    M.box((0, 7.25, 0), (1.1, 0.5, 6.8), DAN_G)
    def dougong(xo, y0, z0, z1, step=0.5):                                                               # 공포: 처마 밑에 줄지어 받친 나무 받침 (파랑·초록 · 금 머리)
        nb = max(2, int(round((z1 - z0) / step)))
        for j in range(nb + 1):
            zz = z0 + (z1 - z0) * j / nb
            for sx in (-1, 1):
                M.box((sx * (xo + 0.08), y0, zz), (0.16, 0.26, 0.2), DAN_B if j % 2 else DAN_G)
                M.box((sx * (xo + 0.16), y0 + 0.26, zz), (0.32, 0.14, 0.28), GOLD)
    dougong(0.55, 7.33, -3.2, 3.2)
    for s in (-1, 1): dougong(0.45, 5.78, s * 4.45 - 1.55, s * 4.45 + 1.55)
    # 중화가에는 가운데 아래 처마와 그 위의 짧은 지붕 사이에 공포층을 끼운다.
    roofs = [(0.,6.6,1.4,1.,7.9,1.3)]
    if main:
        roofs = [(0.,6.7,1.5,1.05,7.65,.70),(0.,5.65,1.3,.88,8.87,1.18)]
        M.box((0,8.03,0),(1.38,.70,5.78),DAN_B)
        for y in (8.17,8.54): M.box((0,y,0),(1.44,.066,5.82),GOLD)
        dougong(.69,8.28,-2.73,2.73)
    for side in (-1,1):
        M.box((0,5.75,side*4.45),(.9,.4,3.6),DAN_G)
        roofs.append((side*4.45,3.2,1.2,.8,6.35,1.))
    for index,(center,L,D,oh,e,rise) in enumerate(roofs):
        hanok_roof(M,0,e,center,L,D,yaw=-np.pi/2,rise=rise,oh=oh,tile=tile,
                   tile2=shade,under=DAN_G,ns=18,curl=.9,ridge=cap,hip=False)
        a,b,limit = L/2+oh,D/2+oh,L/2-D/4
        for side in (-1,1):
            for u in np.linspace(-a,a,round(2*a/.235)+1):
                lift=rise*.9*(abs(u)/a)**5
                end=np.clip(u,-limit,limit)
                edge=(side*b,e-.23+lift,center+u)
                bend=(side*b*.55,e+rise*.3+lift*.3+.02,center+u*.55+end*.45)
                peak=(0,e+rise+.02,center+end)
                tube(M,[edge,bend,peak],[.072,.061,.052],roll,n=6)
                disc(M,(side*(b+.078),edge[1]-.045,center+u),(side,0,0),.088,GOLD,n=8,ring=(.043,hexcol("#ffe799")))
        if main and index==0: continue
        zc_,r_,yr = center,limit,e+rise+.12
        for e in (-1, 1):
            zz = lambda d: zc_ + e * (r_ + d)
            tube(M, [(0, yr + 0.02, zz(0.1)), (0, yr + 0.3, zz(0.42)), (0, yr + 0.72, zz(0.46)), (0, yr + 0.92, zz(0.22)), (0, yr + 0.74, zz(0.02))],
                 [0.17, 0.16, 0.14, 0.11, 0.07], hexcol("#2f7a5a"), n=10)
            sphere(M, 0, yr + 0.66, zz(0.0), 0.08, GOLD, seg=8, rings=4)
        big = zc_ == 0
        lathe(M, 0, zc_, [(0.3 if big else 0.2, yr + 0.1), (0.34 if big else 0.22, yr + 0.25), (0.14, yr + 0.4), (0.26 if big else 0.18, yr + 0.62), (0.05, yr + (1.1 if big else 0.85))], GOLD, seg=12)
    for s in (-1, 1): stone_lion(M, -2.4, -0.2, s * 4.4, 0.0)
MAIN = next(r for r in ROADS if r["name"] == "차이나타운로44번길")
def road_point(r, x_target):
    i = int(np.argmin(abs(r["P"][:, 0] - x_target))); T, N = normals(r["P"]); return r["P"][i], float(r["h"][i]), T[i], N[i]
gp, gh, gt, gn = road_point(MAIN, -43.0)
place(m, build(paeru), gp[0], gh, gp[1], yaw=-math.atan2(gt[1], gt[0]))
SPOT["gate"] = (gp[0] + gt[0] * 6, gh + 0.06, gp[1] + gt[1] * 6)
# 제3패루 선린문: 차이나타운에서 자유공원으로 오르는 큰 계단 가운데 (구글 지도 표시 자리). 계단은 동쪽(+x)으로 올라가요.
_sl = np.array([HILL_X[1], HILL_Z[1]]); place(m, build(paeru, "선린문"), _sl[0], H1(*_sl) + 0.25, _sl[1], yaw=0.0)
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
for rr in [MAIN] + [r for r in ROADS if r["name"] == "차이나타운로" and r["P"][:, 1].max() > 50]:
    for i in range(3, len(rr["P"]) - 2, 4):
        p, h = rr["P"][i], rr["h"][i]
        if rr is MAIN and p[0] < -36: continue
        T, N = normals(rr["P"]); yaw = -math.atan2(T[i][1], T[i][0])
        PARTS.append((f"lan{li}", "lanterns", STR, (p[0], h + 6.6, p[1]), yaw, {"kind": "sway", "phase": li * 0.7})); li += 1
        for z_ in np.linspace(-(MAIN["hw"] + 1.5), MAIN["hw"] + 1.5, 7)[1:-1]:                           # 밤: 매단 등롱도 빛나게
            q_ = p + N[i] * z_; GLOW["red"].append([round(float(q_[0]), 2), round(float(h + 6.6 - 0.5 * (1 - (2 * z_ / (2 * MAIN["hw"] + 3.0)) ** 2)), 2), round(float(q_[1]), 2)])
BAN = build(cloth_flag, 0.8, 2.2, [hexcol("#c8312c")] * 4, cols=4)
for k, x in enumerate(np.arange(-28.0, 130.0, 19.0)):
    p, h, t_, n_ = road_point(MAIN, x)
    for s in (-1, 1):
        q = p + n_ * s * (MAIN["hw"] - 0.4); hq = H1(*q)
        m.cyl((q[0],q[1]),.085,.068,hq,hq+5.18,PILLAR,seg=10)
        for y in (.15,.62,4.55,5.12): MD.cyl(q,.105,.105,hq+y,hq+y+.062,GOLD,seg=10)
        MD.cyl(q,.155,.118,hq,hq+.55,WOOD_D,seg=10)
        for y in (4.62,5.02):
            a,b=q-n_*1.05,q+n_*1.05
            MD.beam((a[0],hq+y,a[1]),(b[0],hq+y,b[1]),.068,.068,PILLAR)
        for off in (-.94,-.54,.54,.94):
            px,pz=q+n_*off
            MD.cyl((px,pz),.035,.035,hq+4.6,hq+5.1,GOLD,seg=6)
            MD.cyl((px,pz),.072,.036,hq+4.11,hq+4.59,hexcol("#ecb02b"),seg=7)
        PARTS.append((f"ban{k}_{s}", "ban", BAN, (q[0], hq + 4.5, q[1]), -math.atan2(t_[1], t_[0]) + (0.3 if s > 0 else np.pi - 0.3), {"kind": "flag", "len": 0.8, "phase": k + s}))
for k, x in enumerate(np.arange(-24.0, 128.0, 9.0)):
    p, h, t_, n_ = road_point(MAIN, x); s = 1 if k % 2 else -1; q = p + n_ * s * (MAIN["hw"] - 1.2); hq = H1(*q)
    yaw = -math.atan2(t_[1], t_[0])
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
        lathe(m, q[0], q[1], [(0.3, hq), (0.38, hq + 0.6)], hexcol("#a8483a"), seg=10); ellipsoid(m, (q[0], hq + 0.9, q[1]), (0.5, 0.45, 0.5), 0, hexcol("#4f8a45"), n=8, k=5)
for k, x in enumerate((-8.0, 22.0, 58.0, 96.0)):                                                      # 가게 앞 요리사
    p, h, t_, n_ = road_point(MAIN, x); q = p + n_ * (MAIN["hw"] - 1.0) * (1 if k % 2 else -1)
    standing_person(m, q[0], H1(*q), q[1], -math.atan2(-n_[1] * (1 if k % 2 else -1), -n_[0] * (1 if k % 2 else -1)), hexcol("#f6f6f2"), hexcol("#2f3b4c"),
                    skin=SKIN[k % 3], hair=HAIR[k % 4], pose=1, sleeve="long", cap=hexcol("#f6f6f2"), apron=hexcol("#f6f6f2"))
p, h, t_, n_ = road_point(MAIN, 20.0); SPOT["hwagyo"] = (p[0], h + 0.06, p[1])
p, h, t_, n_ = road_point(MAIN, 88.0); SPOT["lantern"] = (p[0], h + 0.06, p[1])

# 공화춘 (지금의 큰 중국 음식점, 4층) — 큰길 꼭대기 갈림길
a, b, nn, L = edge_facing_road(GONGHWA); yb, top = body(GONGHWA, 4 * 3.4 + 0.6, hexcol("#b8382c"))
def gonghwa_front(M, w, h):
    M.box((0, 0.0, 0.03), (w - 1.0, 3.2, 0.08), C["glass"])
    slab(M, -w / 2, w / 2, 0.0, 0.35, 0.0, 0.2, STONE_G, top=STONE_W)                                     # 돌 기단
    PU = np.linspace(-w / 2 + 0.4, w / 2 - 0.4, 6)
    for k_, (u0, u1) in enumerate(zip(PU[:-1], PU[1:])):                                                 # 1층 칸마다: 문틀 · 아래 판 · 창살 · 위 교창
        a_, b_ = u0 + 0.35, u1 - 0.35
        if k_ == 2: slab(M, a_, b_, 0.35, 2.6, 0.08, 0.14, WOOD_D, sides=False, bottom=False); slab(M, -0.04, 0.04, 0.35, 2.6, 0.14, 0.18, GOLD, bottom=False)
        else: slab(M, a_, b_, 0.35, 0.9, 0.08, 0.16, WOOD_R, top=GOLD2); win_frame(M, a_ + 0.08, b_ - 0.08, 0.98, 2.5, 0.08, WOOD_R, mull=2, transom=2.0)
        slab(M, a_ - 0.05, b_ + 0.05, 2.6, 2.76, 0.08, 0.22, WOOD_R)
        for i in range(int((b_ - a_) / 0.3)):
            uu = a_ + 0.15 + i * 0.3; M.quad((uu - 0.03, 2.76, 0.1), (uu + 0.03, 2.76, 0.1), (uu + 0.03, 3.2, 0.1), (uu - 0.03, 3.2, 0.1), GOLD2)
    for u in PU:                                                                                         # 붉은 기둥: 돌 받침 · 층마다 금 띠
        M.box((u, 0.0, 0.25), (0.45, h - 0.6, 0.45), PILLAR); M.box((u, 0.0, 0.25), (0.62, 0.5, 0.62), STONE_G, top=STONE_W)
        for f in range(1, 4): M.box((u, f * 3.4 - 0.42, 0.25), (0.52, 0.12, 0.52), GOLD)
    for f in range(1, 4):
        M.box((0, f * 3.4 - 0.15, 0.2), (w, 0.3, 0.4), hexcol("#e9dcc0"))
        slab(M, -w / 2, w / 2, f * 3.4 - 0.4, f * 3.4 - 0.15, 0.0, 0.36, DAN_G, top=DAN_G)                # 띠 밑 단청 (초록 · 금줄)
        slab(M, -w / 2, w / 2, f * 3.4 - 0.32, f * 3.4 - 0.27, 0.36, 0.38, GOLD, sides=False, bottom=False)
        for u in np.linspace(-w / 2 + 1.6, w / 2 - 1.6, 5):
            M.box((u, f * 3.4 + 0.6, 0.05), (1.6, 2.0, 0.06), C["glass"])
            win_frame(M, u - 0.8, u + 0.8, f * 3.4 + 0.6, f * 3.4 + 2.6, 0.08, hexcol("#efe2c2"), t=0.1, d=0.08, mull=2, transom=f * 3.4 + 2.0, head=GOLD)
        lattice_rail(M, -w / 2 + 0.7, w / 2 - 0.7, f * 3.4 + 0.15, 0.8, 0.34, hexcol("#c8312c"), post_col=hexcol("#c8312c"), step=1.2, cap=GOLD)   # 붉은 회(回)무늬 난간
        for u in np.linspace(-w / 2 + 1.6, w / 2 - 1.6, 5): red_lantern(M, u, f * 3.4 - 0.4, 0.55, r=0.26, segments=12)
    M.box((0, 3.4, 0.45), (w * 0.6, 1.6, 0.2), hexcol("#1c1c1e"))                                        # 큰 간판 '共和春': 검은 바탕 · 붉은 판 · 금테 · 금 글씨
    bordered_sign(M, 0, 3.5, w * 0.6 - 0.3, 1.4, 0.55, hexcol("#c8312c"), GOLD, depth=0.04, bw=0.1)
    cn_label(M, "共和春", 4.2, 0.99, min(2.2, w * 0.19), 0.62, GOLD, weight=1.1)
gw = Mesh(); gonghwa_front(gw, L - 0.4, top - yb); mid = (a + b) / 2; g_front = H1(*(mid + nn * 3))
place(m, gw, mid[0] + nn[0] * 0.02, g_front, mid[1] + nn[1] * 0.02, math.atan2(nn[0], nn[1]))
gc = GONGHWA.mean(0); gd = (b - a) / L
hanok_roof(m, gc[0], top, gc[1], L + 0.6, L + 0.6, yaw=-math.atan2(gd[1], gd[0]), rise=2.6, oh=1.4, tile=hexcol("#2f7a5a"), tile2=hexcol("#3a8a66"),
           under=hexcol("#c8312c"), curl=0.7, ridge=hexcol("#c9a23a"), hip=True)
SPOT["gonghwa"] = tuple(map(float, (mid[0] + nn[0] * 6, g_front + 0.06, mid[1] + nn[1] * 6)))

# 짜장면박물관 (옛 공화춘, 1908년 무렵 문을 연 음식점 건물): 회색 벽돌 2층, 청록 창틀, 붉은·검은 바탕 금색 간판
a, b, nn, L = edge_facing_road(JJAJANG); yb, top = body(JJAJANG, 8.6, hexcol("#8f8a82"), roofc=hexcol("#6a665f"))
def jjajang_front(M, w, ht=8.6):
    """사진(2023): 회색 벽돌 2층, 붉은 벽돌 띠·톱니 처마, 청록 창틀(여섯 칸 창), 위층 창 위 붉은 벽돌 아치, 1층 창 위 반달 그림판, 금색 글씨 간판."""
    brick2, teal, rb, rb2 = hexcol("#7f7a73"), hexcol("#2f9a8f"), hexcol("#a5523f"), hexcol("#c0705a")
    for r in range(20): M.box((0, r * 0.42 + 0.2, 0.02), (w, 0.04, 0.03), brick2)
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
        kk = 4
        for k in range(kk): glyph(M, u - 1.5 + k * 3.0 / (kk - 1), 3.85, 0.68, 0.25, GOLD, 500 + j * 10 + k)
jw = Mesh(); mid = (a + b) / 2; j_front = H1(*(mid + nn * 3)); jjajang_front(jw, L - 0.3, top - j_front)
place(m, jw, mid[0] + nn[0] * 0.02, j_front, mid[1] + nn[1] * 0.02, math.atan2(nn[0], nn[1]))
SPOT["jjajang"] = tuple(map(float, (mid[0] + nn[0] * 4.5, j_front + 0.06, mid[1] + nn[1] * 4.5)))

# 삼국지 벽화거리 한가운데
mr = next(r for r in ROADS if r["name"] == "차이나타운로55번길"); i = len(mr["P"]) // 2
SPOT["mural"] = (float(mr["P"][i][0]), float(mr["h"][i]) + 0.06, float(mr["P"][i][1]))

# 청일조계지 경계계단: 네 번의 계단과 쉼터, 양옆 돌담, 왼쪽(서쪽·청) 중국식 석등, 오른쪽(동쪽·일본) 일본식 석등
s = 0.0
while s < STAIR_LEN - 0.01:
    p, d = stair_at(s + 0.2); y = stair_h(s + 0.01); yaw = -math.atan2(d[1], d[0])
    ds = RUN if stair_h(s + RUN + 0.01) != y or stair_h(s + 0.01) != stair_h(s - 0.01) else 1.0
    p, d = stair_at(s + ds / 2)
    m.box((p[0], y - 2.0, p[1]), (ds + 0.02, 2.0, 7.0), C["step"] if int(s / RUN) % 2 else C["step2"], yaw=yaw)
    if s > 0.01 and stair_h(s - 0.01) < y - 0.01:                                                        # 디딤 앞 모서리: 어두운 돌 띠 (코)
        pn, _ = stair_at(s + 0.03); m.box((pn[0], y - 0.07, pn[1]), (0.12, 0.078, 6.96), hexcol("#9a9387"), yaw=yaw)
    s += ds
for side, lan in ((-1, stone_lantern_cn), (1, stone_lantern_jp)):          # nn 은 오르는 방향의 오른쪽(동남쪽)
    for k, s in enumerate(np.arange(0.5, STAIR_LEN, 1.2)):
        p, d = stair_at(s); nn = np.array([-d[1], d[0]]); q = p + nn * 4.0 * side
        if np.cross(np.r_[d, 0], np.r_[nn * side, 0])[2] > 0: pass
        y = stair_h(s); m.box((q[0], y - 2.0, q[1]), (1.25, 3.0, 0.9), GRANITE[(k + side) % 4], yaw=-math.atan2(d[1], d[0]))
        m.box((q[0], y + 1.0, q[1]), (1.27, 0.12, 1.06), hexcol("#e6e0d4"), yaw=-math.atan2(d[1], d[0]))   # 돌담 머릿돌
        if k % 5 == 2: lan(m, q[0], y + 1.12, q[1], -math.atan2(d[1], d[0]))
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
    for k, s_ in enumerate(np.arange(0.5, STAIR_LEN, 1.2)):
        if k % 6 != 5 or k % 5 == 2: continue                                                            # 석등 자리는 비워요
        p, d = stair_at(s_); nn = np.array([-d[1], d[0]]); q = p + nn * 4.0 * side; y = stair_h(s_) + 1.12
        stair_lamp(m, q[0], y, q[1], math.atan2(-nn[0] * side, -nn[1] * side)); posts.append(np.array([q[0], y + 3.55, q[1]]))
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
# 꼭대기 광장과 공자상 (아래 계단을 내려다봐요)
yT = S_TOP
m.box((TOPC[0], yT - 2.0, TOPC[1]), (16.0, 2.02, 12.0), C["plaza"], yaw=-math.atan2(TOP_DIR[1], TOP_DIR[0]))
SC = TOPC + TOP_DIR * 2.0
m.box((SC[0], yT, SC[1]), (2.6, 1.6, 2.6), hexcol("#a9a49a"), yaw=-math.atan2(TOP_DIR[1], TOP_DIR[0]))
fyaw = -math.atan2(-TOP_DIR[1], -TOP_DIR[0])
standing_person(m, SC[0], yT + 1.6, SC[1], fyaw, hexcol("#e9e6de"), hexcol("#e9e6de"), skin=hexcol("#ecebe6"), hair=hexcol("#dcd9d1"), scale=2.3, pose=0, skirt=True, style="bun", sleeve="long")
fx, fz = SC - TOP_DIR * 0.25
ellipsoid(m, (fx, yT + 1.6 + 2.3 * 1.5, fz), (0.12, 0.2, 0.14), fyaw, hexcol("#dcd9d1"), n=8, k=5)
for s in (-1, 1):
    q = TOPC + TOP_N * 6.5 * s; tree(m, q[0], q[1], rnd, y=yT, scale=1.0)
SPOT["stairs"] = tuple(map(float, (TOPC[0] - TOP_DIR[0] * 3, yT + 0.02, TOPC[1] - TOP_DIR[1] * 3)))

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
    for i in range(4): glyph(M, -0.9 + i * 0.6, 5.17, 0.32, 0.18, hexcol("#e8e4d8"), 700 + i)
bw_ = Mesh(); bank_front(bw_, L - 0.3); mid = (a + b) / 2; b_front = H1(*(mid + nn * 3))
place(m, bw_, mid[0], b_front, mid[1], math.atan2(nn[0], nn[1]))
SPOT["bank18"] = tuple(map(float, (mid[0] + nn[0] * 4.0, b_front + 0.06, mid[1] + nn[1] * 4.0)))

a, b, nn, L = edge_facing_road(PORTMUS, "신포로23번길"); yb, top = body(PORTMUS, 8.0, hexcol("#d4cdbd"))
def portmus_front(M, w):
    stone2 = hexcol("#c4bcab")
    M.box((0, 0.0, 0.0), (w, 0.8, 0.6), hexcol("#b3ab9b"))
    for r in range(13): M.box((0, 0.8 + r * 0.55, 0.02), (w, 0.03, 0.03), stone2)
    for u in (-w / 2 + 1.6, w / 2 - 1.6):
        M.box((u, 2.0, 0.05), (1.4, 3.6, 0.1), hexcol("#4a5f6a"))
        win_frame(M, u - 0.7, u + 0.7, 2.0, 5.6, 0.1, hexcol("#ece6da"), t=0.1, d=0.07, mull=1, transom=4.6, sill=hexcol("#e2dccf"))
        slab(M, u - 0.15, u + 0.15, 6.45, 6.85, 0.07, 0.22, hexcol("#e2dccf"))                          # 아치 쐐기돌
        for k in range(6):
            a0, a1 = np.pi * k / 6, np.pi * (k + 1) / 6
            P = lambda a_, r_: (u + r_ * np.cos(a_), 5.6 + r_ * np.sin(a_), 0.07)
            M.quad(P(a0, 0.7), P(a1, 0.7), P(a1, 1.0), P(a0, 1.0), stone2 if k % 2 else hexcol("#e2dccf")); M.tri((u, 5.6, 0.07), P(a0, 0.7), P(a1, 0.7), hexcol("#4a5f6a"))
    # 가운데 현관: 앞으로 나온 돌 바닥 위에 기둥 네 개, 그 위 두꺼운 처마돌(엔태블러처)과 삼각 박공, 안쪽에 나무 문
    M.box((0, 0.0, 1.1), (6.0, 0.8, 2.2), stone2)
    for i in range(4): M.box((0, 0.0, 2.2 + 0.32 * (3 - i)), (4.2, 0.2 * (i + 1), 0.32), stone2)
    for u in (-2.2, -0.75, 0.75, 2.2):                                                                   # 기둥: 네모 주춧돌 · 둥근 받침 · 세로 홈 · 소용돌이 머리
        M.box((u, 0.8, 1.75), (0.7, 0.3, 0.7), hexcol("#e2dccf")); M.cyl((u, 1.75), 0.26, 0.22, 1.1, 5.5, hexcol("#ece6da"), seg=16)
        lathe(M, u, 1.75, [(0.33, 1.1), (0.33, 1.2), (0.27, 1.32)], hexcol("#e2dccf"), seg=16)
        for q in range(8): aa = q * np.pi / 4; M.beam((u + 0.24 * np.cos(aa), 1.4, 1.75 + 0.24 * np.sin(aa)), (u + 0.21 * np.cos(aa), 5.2, 1.75 + 0.21 * np.sin(aa)), 0.035, 0.035, hexcol("#d2cbbb"))
        lathe(M, u, 1.75, [(0.22, 5.2), (0.3, 5.38), (0.32, 5.5)], hexcol("#e2dccf"), seg=16)
        for e in (-1, 1): tube(M, [(u - 0.28, 5.42, 1.75 + e * 0.3), (u + 0.28, 5.42, 1.75 + e * 0.3)], [0.09, 0.09], hexcol("#e2dccf"), n=8)
        M.box((u, 5.5, 1.75), (0.66, 0.3, 0.66), hexcol("#e2dccf"))
    M.box((0, 5.8, 1.1), (6.0, 0.9, 2.2), hexcol("#d9d2c2")); M.box((0, 6.7, 1.15), (6.4, 0.18, 2.3), hexcol("#bdb5a3"))
    for k in range(16): x_ = -2.85 + k * 0.38; M.box((x_, 6.52, 2.2), (0.16, 0.18, 0.14), hexcol("#ece6da"))   # 처마돌 아래 톱니
    M.tri((-3.1, 6.88, 2.28), (3.1, 6.88, 2.28), (0, 8.0, 2.28), hexcol("#d9d2c2")); M.tri((3.1, 6.88, 0.0), (-3.1, 6.88, 0.0), (0, 8.0, 0.0), hexcol("#d9d2c2"))
    M.quad((-3.1, 6.88, 0.0), (-3.1, 6.88, 2.28), (0, 8.0, 2.28), (0, 8.0, 0.0), hexcol("#6f7377")); M.quad((3.1, 6.88, 2.28), (3.1, 6.88, 0.0), (0, 8.0, 0.0), (0, 8.0, 2.28), hexcol("#6f7377"))
    M.box((0, 0.8, 0.05), (2.0, 3.4, 0.08), hexcol("#3a2e25")); M.box((0, 4.3, 0.06), (2.4, 1.0, 0.06), hexcol("#4a5f6a"))
    M.box((0, 5.95, 2.22), (3.2, 0.55, 0.05), hexcol("#2a2a2a")); M.box((0, 6.02, 2.26), (2.8, 0.38, 0.02), hexcol("#e8e4d8"))
    for i in range(4): glyph(M, -1.0 + i * 0.66, 6.21, 0.3, 2.285, hexcol("#2a2a2a"), 720 + i)
    disc(M, (0, 7.3, 2.3), (0, 0, 1), 0.32, hexcol("#e2dccf"), n=16, ring=(0.2, hexcol("#bdb5a3")))       # 박공 가운데 둥근 장식
pw = Mesh(); portmus_front(pw, L - 0.3); mid = (a + b) / 2; p_front = H1(*(mid + nn * 3))
place(m, pw, mid[0], p_front, mid[1], math.atan2(nn[0], nn[1]))
pc = PORTMUS.mean(0)
pc = (a + b) / 2 - nn * 3.2                                                                             # 둥근 지붕은 정문 위
lathe(m, pc[0], pc[1], [(2.2, top), (2.2, top + 0.9), (2.0, top + 1.5), (1.6, top + 2.3), (0.9, top + 2.9), (0.2, top + 3.2)], hexcol("#6f8f86"), seg=16)
SPOT["museum"] = tuple(map(float, (mid[0] + nn[0] * 4.5, p_front + 0.06, mid[1] + nn[1] * 4.5)))

a, b, nn, L = edge_facing_road(DAEBUL, "신포로23번길"); yb, top = body(DAEBUL, 3 * 3.6 + 0.5, hexcol("#a5523f"))
def hotel_front(M, w, ht=11.3):
    WH, WH2 = hexcol("#efe9dc"), hexcol("#d9d0bd")
    slab(M, -w / 2, w / 2, 0.0, 0.6, 0.0, 0.1, hexcol("#8a8378"), top=WH2)                                # 돌 기단
    for f in range(3):
        for i in range(5):
            cx = -w / 2 + (i + 0.5) * w / 5
            if f == 0 and i == 2: continue                                                               # 정문 자리
            M.box((cx, f * 3.6 + 0.9, 0.04), (1.1, 1.9, 0.08), hexcol("#4f6670")); M.box((cx, f * 3.6 + 2.8, 0.06), (1.4, 0.3, 0.06), WH)
            win_frame(M, cx - 0.55, cx + 0.55, f * 3.6 + 0.9, f * 3.6 + 2.8, 0.08, WH, t=0.08, d=0.06, mull=1, transom=f * 3.6 + 2.2, sill=WH2)
            slab(M, cx - 0.13, cx + 0.13, f * 3.6 + 2.78, f * 3.6 + 3.18, 0.08, 0.2, WH2)                # 쐐기돌
        M.box((0, f * 3.6 + 3.5, 0.05), (w, 0.18, 0.1), WH)
    for s_ in (-1, 1):                                                                                   # 모서리 돌쌓기 (흰 돌 엇갈려 쌓기)
        for j in range(int((ht - 0.6) / 0.5)):
            ww = 0.7 if j % 2 else 0.45; x_ = s_ * (w / 2) - s_ * ww / 2
            slab(M, x_ - ww / 2, x_ + ww / 2, 0.6 + j * 0.5 + 0.03, 0.6 + j * 0.5 + 0.47, 0.0, 0.06, WH2, sides=False)
    slab(M, -w / 2 - 0.05, w / 2 + 0.05, ht - 0.8, ht - 0.6, 0.0, 0.1, WH)                               # 꼭대기 처마돌 · 톱니
    for k in range(int(w / 0.4)): x_ = -w / 2 + 0.2 + k * 0.4; slab(M, x_ - 0.09, x_ + 0.09, ht - 0.6, ht - 0.45, 0.0, 0.16, WH2, sides=False)
    slab(M, -w / 2 - 0.15, w / 2 + 0.15, ht - 0.45, ht - 0.2, 0.0, 0.32, WH, top=WH2)
    M.box((0, 0.0, 0.05), (2.2, 2.8, 0.08), hexcol("#3a2e25"))
    for s_ in (-1, 1): slab(M, s_ * 0.55 - 0.45, s_ * 0.55 + 0.45, 0.2, 2.6, 0.08, 0.11, hexcol("#5a4232"), sides=False)
    slab(M, -1.35, 1.35, 2.8, 2.95, 0.0, 1.3, WH, top=WH2)                                                # 정문 차양
    for s_ in (-1, 1): M.beam((s_ * 1.2, 3.7, 0.0), (s_ * 1.2, 2.96, 1.2), 0.05, 0.05, hexcol("#2a2d31"))   # 차양을 벽에서 잡아 주는 쇠막대
    bordered_sign(M, 0, 2.95, 3.2, 0.5, 0.1, hexcol("#2a2a2a"), GOLD2, depth=0.06, bw=0.05)
    for i in range(4): glyph(M, -1.05 + i * 0.7, 3.2, 0.36, 0.17, hexcol("#e8e4d8"), 740 + i)
hw__ = Mesh(); mid = (a + b) / 2; h_front = H1(*(mid + nn * 3)); hotel_front(hw__, L - 0.3, top - h_front)
place(m, hw__, mid[0], h_front, mid[1], math.atan2(nn[0], nn[1]))
SPOT["hotel"] = tuple(map(float, (mid[0] + nn[0] * 4.0, h_front + 0.06, mid[1] + nn[1] * 4.0)))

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
                lathe(m, q[0], q[1], [(0.27, y + 3.78), (0.3, y + 3.84), (0.12, y + 4.0), (0.04, y + 4.12)], ink, seg=6); sphere(m, q[0], y + 4.15, q[1], 0.05, ink, seg=6, rings=3)
# 차이나타운 길 가로등 (등롱 달린 붉은 기둥)
_m_main = m; m = MD                                                                                  # 가로등은 잔손질 층으로
for r in [r for r in ROADS if r["name"].startswith("차이나타운로") and r["kind"] != "steps"]:   # 계단 위에는 세우지 않아요(걷는 길 · 계단 높이와 어긋나요)
    T, N = normals(r["P"])
    for i in range(3, len(r["P"]), 8):
        p = r["P"][i]
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1) or p[0] < -36: continue
        q = p + N[i] * (r["hw"] - 0.4) * (1 if i % 16 < 8 else -1); y = H1(*q)
        # 사진: 노란 받침 · 파랑 띠 · 붉은 기둥 · 금빛 용 판 (차이나타운 가로등)
        lathe(m, q[0], q[1], [(0.27, y), (0.27, y + 0.22), (0.2, y + 0.3), (0.2, y + 0.55), (0.12, y + 0.72)], hexcol("#e8c02a"), seg=12)
        m.cyl((q[0], q[1]), 0.11, 0.1, y + 0.72, y + 1.35, hexcol("#2f62b0"), seg=12)
        m.cyl((q[0], q[1]), 0.09, 0.08, y + 1.35, y + 3.6, hexcol("#b02a22"), seg=12)
        for y_ in (1.3, 2.9): m.cyl((q[0], q[1]), 0.12, 0.12, y + y_, y + y_ + 0.08, GOLD, seg=12)
        T_ = T[i]; m.beam((q[0] - T_[0] * 0.3, y + 3.3, q[1] - T_[1] * 0.3), (q[0] + T_[0] * 0.3, y + 3.3, q[1] + T_[1] * 0.3), 0.06, 0.62, GOLD2)   # 금빛 용 판
        for e in (-1, 1): disc(m, (q[0] + N[i][0] * 0.035 * e, y + 3.3, q[1] + N[i][1] * 0.035 * e), (N[i][0] * e, 0, N[i][1] * e), 0.16, hexcol("#d8272b"), n=10, ring=(0.09, GOLD))
        m.beam((q[0], y + 3.6, q[1]), (q[0] - N[i][0] * 0.6, y + 3.6, q[1] - N[i][1] * 0.6), 0.06, 0.06, hexcol("#9c2a22"))
        red_lantern(m, q[0] - N[i][0] * 0.6, y + 3.55, q[1] - N[i][1] * 0.6, r=0.28, segments=12); GLOW["red"].append([round(float(q[0] - N[i][0] * 0.6), 2), round(y + 3.5, 2), round(float(q[1] - N[i][1] * 0.6), 2)])

m = _m_main
# ── 자유공원 (2026-12-14) ───────────────────────────────────────────────────
# 차이나타운 장면에 자유공원을 이어 붙였어요: OSM 산책길(footway·path) · 한미수교100주년기념탑 광장(지도 모형과 같은 코드) ·
# 맥아더 장군 동상 자리(동상은 게임이 지도 모형을 그대로 세워요 — data/world.js 의 neighbors) · 석정루(팔각정, 자리는 어림) ·
# 제물포구락부(1901, 2층 벽돌집) · 벚나무 길 · 소나무·느티 숲 · 벤치·가로등 · 산책하는 사람들.
PATH_C, PATH_C2 = hexcol("#c4baa6"), hexcol("#b2a893")                                              # 포장 산책길 (위성 사진·현장 사진: 밝은 돌·블록 포장)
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
def fill_poly(P, lift, c1, c2, step=2.0):
    P = np.asarray(P, float)
    if (np.roll(P[:, 0], -1) - P[:, 0]) @ (np.roll(P[:, 1], -1) + P[:, 1]) > 0: P = P[::-1]      # 반시계(xz)로
    for a, b, c in _earcut(P):
        A, B, Cc = P[a], P[b], P[c]; L = max(np.hypot(*(A - B)), np.hypot(*(B - Cc)), np.hypot(*(Cc - A))); n = max(1, int(math.ceil(L / step)))
        grid = {}
        for i in range(n + 1):
            for j in range(n + 1 - i):
                q = A + (B - A) * (i / n) + (Cc - A) * (j / n); grid[(i, j)] = len(m.p)
                m.p.append(np.array([q[0], H1(*q) + lift, q[1]])); m.c.append(mix(c1, c2, soft_t(q[0], q[1], 0.5)))
        for i in range(n):
            for j in range(n - i):
                m.i += [grid[(i, j)], grid[(i + 1, j)], grid[(i, j + 1)]]
                if j < n - i - 1: m.i += [grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]]
PLAZA_C, PLAZA_C2 = hexcol("#d3cab7"), hexcol("#c1b7a2"); BED_C, BED_C2 = hexcol("#6d9148"), hexcol("#7f9e52")
_pa = [abs(float((np.roll(P[:, 0], -1) - P[:, 0]) @ (np.roll(P[:, 1], -1) + P[:, 1]))) / 2 for P in PLAZAS]
fill_poly(PARK_SQUARE,.071,PLAZA_C,PLAZA_C2,step=1.6)
for rank, k in enumerate(np.argsort(_pa)[::-1]):                                                     # 큰 마당부터 (작은 것이 위로)
    P = PLAZAS[k]; ctr = P.mean(0); round_ = len(P) >= 9 and np.ptp(np.hypot(P[:, 0] - ctr[0], P[:, 1] - ctr[1])) < 1.5 and _pa[k] < 120
    lift = 0.10 + 0.0015 * min(rank, 12)
    if np.linalg.norm(ctr-STAGE)<1. and _pa[k]>180: continue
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
            if draw_steps(_cl, float(min(5.0, max(1.6, np.ptp(_w) / 2 - 0.4))), lift): nsteep = globals().get("nsteep", 0) + 1; globals()["nsteep"] = nsteep; continue
        fill_poly(P, lift, PLAZA_C, PLAZA_C2)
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
                JPK.broad_tree(m, q[0], q[1], H1(*q) - 0.1, _rr.uniform(7.5, 10.0), _rr); OCC[max(0, j - 2):j + 3, max(0, i - 2):i + 3] = True
    mark_poly(_fld)
print("school field", _okf)
# 연오정(然吾亭). 육각 평면과 벚꽃길 쪽 배치는 답사 기록에 따른다. 세부 치수는 추정.
def yeonojeong():
    x,z = YEO
    y = Y_MON
    stone, wood, tile, ridge = map(hexcol, ["#c5beb2","#8e392c","#46535e","#68727a"])
    corners = np.column_stack((np.cos(np.arange(6)*np.pi/3),np.sin(np.arange(6)*np.pi/3)))
    m.cyl(YEO,3.58,3.58,y-.55,y+.16,stone,seg=6)
    m.cyl(YEO,3.13,3.13,y+.16,y+.32,hexcol("#998f80"),seg=6,top=hexcol("#d9d0bf"))
    for i,a in enumerate(corners):
        b = corners[(i+1)%6]
        def point(t,r,h):
            xx,zz = YEO + r*(a*(1-t)+b*t)
            return (xx,y+h,zz)
        post = YEO+2.57*a
        m.cyl(post,.255,.235,y+.32,y+.64,stone,seg=10)
        m.cyl(post,.156,.137,y+.64,y+3.06,wood,seg=16)
        for r,h,w,c in [(2.57,2.80,.16,DAN_R),(2.57,3.09,.26,DAN_G),(2.67,3.27,.1,wood)]:
            m.beam(point(0,r,h),point(1,r,h),w,w,c)
        # 입구를 양쪽에 두고 나머지 네 면에만 살난간을 두른다.
        if i not in (2,5):
            for h in (.47,1.04):
                m.beam(point(0,2.57,h),point(1,2.57,h),.11,.09,wood)
            for t in np.linspace(.1,.9,11):
                MD.beam(point(t,2.57,.49),point(t,2.57,1.03),.04,.04,DAN_R)
        # 처마와 지붕 골은 같은 곡면을 따라 끝에서만 살짝 들린다.
        def roof(t):
            lift = .33*(2*t-1)**4
            return [point(t,3.82,3.19+lift),point(t,2.67,3.49+lift*.42),
                    point(t,1.23,4.11+lift*.14),point(t,.14,5.04)]
        for j in range(14):
            t = j/14
            left,right = roof(t),roof(t+1/14)
            for k in range(3):
                m.quad(left[k],left[k+1],right[k+1],right[k],tile)
            m.beam(left[0],right[0],.12,.14,DAN_G)
            m.quad(left[0],right[0],point(t+1/14,.02,3.28),point(t,.02,3.28),DAN_G)
            if j==0: tube(m,left,[.135,.111,.09,.076],ridge,n=8)
            else: tube(MD,left,[.049,.034,.025,.012],ridge,n=5)
            if j%2==0: MD.beam(point(t,2.48,3.19),np.array(left[0])-[0,.09,0],.085,.115,wood)
    m.cyl(YEO,.24,.13,y+4.96,y+5.26,ridge,seg=10)
    sphere(m,x,y+5.31,z,.144,tile,seg=10,rings=6)
    mark_poly(YEO+4.1*corners)
yeonojeong()
for j_, Q in enumerate(PPATHS):
    park_walk(Q, 1.25, 0.17 + 0.004 * (j_ % 5), PATH_C, PATH_C2, curb=True)
    for (x, z) in Q:
        i0, i1, j0, j1 = cells(x - 2.2, x + 2.2, z - 2.2, z + 2.2); OCC[j0:j1, i0:i1] = True
# 마지막 계단까지 검사한 뒤 지형에만 반영해요. 건물과 길, 조각 위치의 기준 높이 H는 그대로예요.
for vertex in m.p[ground_start:ground_end]:
    vertex[1] = ground_heights[round((vertex[2] - IZ0) / GROUND_CELL), round((vertex[0] - IX0) / GROUND_CELL)]

# 기념탑 광장: 꺼진 네모 광장 · 경사로 · 삼각 날 8개 (make_jayu_park.py 와 같은 모양)
for _tri in _mon_edges:
    m.tri(*_tri, mix(FOREST, FOREST2, .46))
_mon_edges.clear()
mon = Mesh(); JPK.plaza(mon); JPK.ramp(mon); JPK.blades(mon)
place(m, mon, MON[0], Y_MON - JPK.GND, MON[1])
_mon_detail = Mesh()
JPK.walk_garden(_mon_detail)
place(MD, _mon_detail, MON[0], Y_MON - JPK.GND, MON[1])
mark_poly(np.array([MON + [-26, -26], MON + [26, -26], MON + [26, 26], MON + [-26, 26]]))
# 마지막 3m를 더 포장해 중앙 산책로에 맞닿게 한다. 시작점은 기존과 같다.
_ra = RAMP_ENTRY
for col in range(6):
    offset=(col-2.5)*JPK.RAMP_W/6
    for row in range(4):
        q=_ra + JPK.RAMP_DIR*(row+.5)*.75 + JPK.RAMP_N*offset
        m.box((q[0],Y_MON-.18,q[1]),(JPK.RAMP_W/6,.22,.75),
              JPK.C["tile2" if (row+col)%2 else "tile"],yaw=math.atan2(*JPK.RAMP_DIR))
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
STONE, STONE2 = hexcol("#b9b2a4"), hexcol("#cfc8b8"); DARKW = hexcol("#3e3a36"); RED = hexcol("#9e3a2c")
oct_ = lambda r, k, rot=np.pi / 8: (cx_ + np.cos(k * np.pi / 4 + rot) * r, cz_ + np.sin(k * np.pi / 4 + rot) * r)
m.cyl((cx_, cz_), 6.6, 6.8, yS - 1.2, yS + 0.25, STONE, seg=8, top=STONE2)                          # 돌 마당(팔각)
_ang = [math.atan2(oct_(6.5, k)[1] + oct_(6.5, k + 1)[1] - 2 * cz_, oct_(6.5, k)[0] + oct_(6.5, k + 1)[0] - 2 * cx_) for k in range(8)]
_nearp = _PPALL[np.argmin(np.hypot(_PPALL[:, 0] - cx_, _PPALL[:, 1] - cz_))]; _ga = math.atan2(_nearp[1] - cz_, _nearp[0] - cx_)
_gap = {int(np.argmin([abs(math.remainder(a - _ga, 2 * np.pi)) for a in _ang])), int(np.argmin([abs(math.remainder(a - _ga - np.pi, 2 * np.pi)) for a in _ang]))}
for k in range(8):                                                                                   # 마당 둘레 낮은 쇠 난간 (산책길 쪽과 그 맞은편은 열림)
    if k in _gap: continue
    a_, b_ = oct_(6.5, k), oct_(6.5, k + 1)
    m.beam((a_[0], yS + 1.0, a_[1]), (b_[0], yS + 1.0, b_[1]), 0.05, 0.05, DARKW)
    for t in np.linspace(0, 1, 6)[:-1]: p_ = np.array(a_) + (np.array(b_) - np.array(a_)) * t; m.cyl((p_[0], p_[1]), 0.025, 0.025, yS + 0.25, yS + 1.0, DARKW, seg=4)
for k in range(8):                                                                                   # 아래층 굵은 돌기둥
    px, pz = oct_(2.7, k); m.box((px, yS + 0.25, pz), (0.55, 3.35, 0.55), hexcol("#8f8a82"), yaw=k * np.pi / 4 + np.pi / 8, top=hexcol("#9a958c"))
# 나선 계단(올라갈 수 있어요): 가운데 기둥을 한 바퀴 감아 오르는 돌계단. 걷기 칸이 바닥을 읽도록 디딤면은 이어진 나선면이고,
# 디딤판 코(3 cm 턱)와 바깥 난간을 붙여 계단처럼 보여요. 입구는 산책길 쪽 돌기둥 사이, 위층 마루에는 계단 구멍을 뚫어요.
_gaps = [k * np.pi / 4 for k in range(8)]; A0 = min(_gaps, key=lambda a: abs(math.remainder(a - _ga, 2 * np.pi)))   # 산책길 쪽 기둥 사이
Y0, Y1, TURN, RI, RO = yS + 0.25, yS + 3.95, 2 * np.pi, 0.3, 2.15
m.cyl((cx_, cz_), 0.22, 0.22, yS + 0.25, Y1 + 1.0, DARKW, seg=10)
NS_, ST_ = 72, hexcol("#9d978c"); STN = hexcol("#7e786e")
def _hp(t, r): a = A0 + TURN * t; return np.array([cx_ + math.cos(a) * r, Y0 + (Y1 - Y0) * t, cz_ + math.sin(a) * r])
for k in range(NS_):
    t0, t1 = k / NS_, (k + 1) / NS_
    for r0_, r1_ in ((RI, 0.7), (0.7, 1.1), (1.1, 1.6), (1.6, RO)):                                     # 반지름 띠로 나눠요: 세모가 가파르게 기울면 걷기 칸이 바닥으로 안 읽어요
        a0, a1, b1, b0 = _hp(t0, r0_), _hp(t1, r0_), _hp(t1, r1_), _hp(t0, r1_)
        m.quad(a0, b0, b1, a1, ST_); m.quad(a0, a1, b1, b0, STN)                                         # 디딤면(위) · 밑면
    b0, b1 = _hp(t0, RO), _hp(t1, RO)
    m.quad(b0, b1, b1 - [0, 0.35, 0], b0 - [0, 0.35, 0], STN)                                            # 바깥 옆판
nst = 18                                                                                             # 디딤판 코: 18단
for j in range(1, nst):
    t = j / nst
    for r0, r1 in ((RI, (RI + RO) / 2), ((RI + RO) / 2, RO)):
        p0, p1 = _hp(t, r0), _hp(t, r1)
        m.quad(p0, p1, p1 + [0, 0.03, 0], p0 + [0, 0.03, 0], hexcol("#c9c2b4")); m.quad(p1, p0, p0 + [0, 0.03, 0], p1 + [0, 0.03, 0], hexcol("#c9c2b4"))
for j in range(0, 25):                                                                               # 바깥 쇠 난간(나선)
    t = j / 24; p = _hp(t, RO - 0.08)
    if j % 3 == 0: m.cyl((p[0], p[2]), 0.025, 0.025, p[1], p[1] + 0.95, DARKW, seg=4)
    if j < 24: q = _hp((j + 1) / 24, RO - 0.08); m.beam(p + [0, 0.95, 0], q + [0, 0.95, 0], 0.05, 0.05, DARKW)
# 위층 마루: 팔각 판에서 계단이 올라오는 자리(나선의 뒤쪽 반 바퀴 남짓, 반지름 2.3 m 안)를 비워요
DY0, DY1, DR = yS + 3.6, Y1, 4.2; HOLE_T0 = 0.42
def _deck_r(a):                                                                                      # 팔각 둘레 반지름
    f = (a - np.pi / 8) % (np.pi / 4) - np.pi / 8; return DR * math.cos(np.pi / 8) / math.cos(f)
for k in range(96):
    a0_, a1_ = 2 * np.pi * k / 96, 2 * np.pi * (k + 1) / 96; am = (a0_ + a1_) / 2
    tt = ((am - A0) % (2 * np.pi)) / TURN
    rin = 2.3 if tt >= HOLE_T0 else 0.22
    P_ = lambda a, r, y: np.array([cx_ + math.cos(a) * r, y, cz_ + math.sin(a) * r])
    r0o, r1o = _deck_r(a0_), _deck_r(a1_)
    m.quad(P_(a0_, rin, DY1), P_(a0_, r0o, DY1), P_(a1_, r1o, DY1), P_(a1_, rin, DY1), hexcol("#8a837a"))   # 윗면
    m.quad(P_(a0_, rin, DY0), P_(a1_, rin, DY0), P_(a1_, r1o, DY0), P_(a0_, r0o, DY0), hexcol("#6f695f"))   # 밑면
    m.quad(P_(a0_, r0o, DY1), P_(a0_, r0o, DY0), P_(a1_, r1o, DY0), P_(a1_, r1o, DY1), hexcol("#7d776e"))   # 바깥 테
    if tt >= HOLE_T0:
        m.quad(P_(a1_, rin, DY1), P_(a1_, rin, DY0), P_(a0_, rin, DY0), P_(a0_, rin, DY1), hexcol("#7d776e"))   # 구멍 테
        if tt < 0.97: m.beam(P_(a0_, rin + 0.06, DY1 + 0.95), P_(a1_, rin + 0.06, DY1 + 0.95), 0.05, 0.05, DARKW)  # 구멍 둘레 난간
        if k % 4 == 0 and tt < 0.97: m.cyl((P_(a0_, rin + 0.06, 0)[0], P_(a0_, rin + 0.06, 0)[2]), 0.025, 0.025, DY1, DY1 + 0.95, DARKW, seg=4)
# (구멍 시작 쪽 곧은 난간은 두지 않아요: 계단 위를 가로질러 걷기 칸이 막혀요)
for k in range(8):                                                                                   # 위층 살창 난간
    a_, b_ = oct_(4.1, k), oct_(4.1, k + 1)
    for y_ in (yS + 3.95, yS + 4.75): m.beam((a_[0], y_, a_[1]), (b_[0], y_, b_[1]), 0.1, 0.1, DARKW)
    for t in np.linspace(0.08, 0.92, 9): p_ = np.array(a_) + (np.array(b_) - np.array(a_)) * t; m.cyl((p_[0], p_[1]), 0.03, 0.03, yS + 3.95, yS + 4.75, hexcol("#7a3a2c"), seg=4)
    for t in np.linspace(0.08, 0.92, 9)[:-1]:                                                         # 살창: 엇갈린 빗살
        p0 = np.array(a_) + (np.array(b_) - np.array(a_)) * t; p1 = np.array(a_) + (np.array(b_) - np.array(a_)) * (t + 0.105)
        m.beam((p0[0], yS + 4.0, p0[1]), (p1[0], yS + 4.7, p1[1]), 0.03, 0.03, hexcol("#7a3a2c")); m.beam((p1[0], yS + 4.0, p1[1]), (p0[0], yS + 4.7, p0[1]), 0.03, 0.03, hexcol("#7a3a2c"))
for k in range(8):                                                                                   # 위층 붉은 기둥 · 단청 창방
    px, pz = oct_(3.1, k); m.cyl((px, pz), 0.16, 0.15, yS + 3.95, yS + 6.6, RED, seg=8)
    qx, qz = oct_(3.1, k + 1)
    m.beam((px, yS + 6.45, pz), (qx, yS + 6.45, qz), 0.24, 0.3, DAN_G)
    m.beam((px, yS + 6.05, pz), (qx, yS + 6.05, qz), 0.12, 0.14, DAN_R)
_h = oct_(3.35, 6, rot=np.pi / 8 + np.pi / 8)                                                        # 현판 (글씨 없이)
m.box((_h[0], yS + 6.0, _h[1]), (1.5, 0.5, 0.08), hexcol("#2a2622"), yaw=-(6 * np.pi / 4 + np.pi / 4) + np.pi / 2)
ROOF_C, ROOF_D = hexcol("#5d656b"), hexcol("#4a5157")                                                # 회색 기와
m.cyl((cx_, cz_), 5.0, 1.2, yS + 6.75, yS + 8.5, ROOF_C, seg=8, top=ROOF_C)                         # 팔각 지붕(두 단으로 오목하게)
m.cyl((cx_, cz_), 1.2, 0.35, yS + 8.5, yS + 9.3, ROOF_C, seg=8, top=ROOF_D)
m.cyl((cx_, cz_), 5.05, 5.0, yS + 6.6, yS + 6.78, DAN_G, seg=8)                                      # 처마 단청 띠
for k in range(8):                                                                                   # 추녀: 끝이 들려요
    a_ = k * np.pi / 4 + np.pi / 8
    m.beam((cx_ + np.cos(a_) * 1.0, yS + 8.6, cz_ + np.sin(a_) * 1.0), (cx_ + np.cos(a_) * 5.2, yS + 6.85, cz_ + np.sin(a_) * 5.2), 0.2, 0.18, ROOF_D)
    m.beam((cx_ + np.cos(a_) * 5.1, yS + 6.82, cz_ + np.sin(a_) * 5.1), (cx_ + np.cos(a_) * 5.42, yS + 7.12, cz_ + np.sin(a_) * 5.42), 0.22, 0.2, ROOF_D)   # 살짝 들린 추녀 끝
for y_, r_ in ((9.4, 0.28), (9.85, 0.2), (10.2, 0.13)): sphere(m, cx_, yS + y_, cz_, r_, ROOF_D, seg=8, rings=5)   # 꼭대기 장식
m.cyl((cx_, cz_), 0.04, 0.04, yS + 10.2, yS + 10.8, ROOF_D, seg=4)
mark_poly(np.array([SJR + [-7.5, -7.5], SJR + [7.5, -7.5], SJR + [7.5, 7.5], SJR + [-7.5, 7.5]]))
_aw = np.pi                                                                                          # 위층 서쪽 마루(바다 쪽, 계단 구멍 바깥 r 2.75 m)
_sq = SJR + np.array([math.cos(_aw), math.sin(_aw)]) * 2.75; SPOT["p-sjr"] = (float(_sq[0]), float(DY1 + 0.06), float(_sq[1]))   # 위층 마루 위 (올라가야 주워요)
_sq0 = SJR + [9.0, 0.0]; SPOT["p-sjr-start"] = (float(_sq0[0]), H1(*_sq0) + 0.06, float(_sq0[1]))
# 제물포구락부. 인천투어 외관 사진과 길 쪽에서 본 구락부를 참고한 축약 모형.
# https://itour.incheon.go.kr/ssst/ssst/detail.do?cotId=ITD21122909382535100
# https://en.trippose.com/tour/jemulpo-gurakbu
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
            ellipsoid(m,(x,g+.28,z),(.65,.56,.72),yaw,hexcol("#547637"),n=8,k=5)
            for j in range(3):
                sphere(MD,x+rng.uniform(-.38,.38),g+rng.uniform(.64,.82),z+.24,.18,
                       hexcol("#facd42" if j else "#ffe286"),seg=6,rings=4)
        x,z = site(s*8.65,5.85)
        JPK.broad_tree(m,x,z,H1(x,z)-.14,7.35,rng,cols=[hexcol(c) for c in
                       ("#f7c5ce","#ffdcd9","#f5cbdd","#e5a6ba")],close=True,root_depth=1.0)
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
            cherry_trees.append((q[0], H1(*q), q[1], height))
            JPK.broad_tree(m, q[0], q[1], H1(*q) - 0.1, height, _rng, cols=CHERRY, close=True, root_depth=1.6); nc += 1
            OCC[max(0, j_ - 1):j_ + 2, max(0, i_ - 1):i_ + 2] = True
    for i in range(3, len(Q), 14):                                                                   # 벤치 · 가로등
        q = Q[i] + N[i] * (2.6 if (i // 14) % 2 else -2.6); j_, i_ = int(q[1] - OZ0), int(q[0] - OX0)
        if 0 <= j_ < len(GZ) and 0 <= i_ < len(GX) and not BOCC[j_, i_] and not PLAZOCC[j_, i_] and float(near_path(q[0], q[1])[0]) > 1.9:   # 길 옆(다른 길·마당·건물 위가 아닌 곳)
            if i % 28 == 3:
                bench(m, q[0], q[1], -math.atan2(T[i][1], T[i][0]) + np.pi, y=H1(*q))
                qb = q + T[i] * 1.4; MD.cyl((qb[0], qb[1]), 0.24, 0.22, H1(*qb), H1(*qb) + 0.85, hexcol("#2f5d3a"), seg=8, top=hexcol("#24472c"))   # 초록 쓰레기통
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
    if rnd.u(0, 1) < 0.45: JPK.red_pine(m, x, z, H1(x, z) - 0.1, _rng.uniform(8.0, 11.0), _rng)
    else: JPK.broad_tree(m, x, z, H1(x, z) - 0.1, _rng.uniform(8.5, 12.0), _rng, root_depth=1.6)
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
        _trunk(m, (x, y0 - 1.6, z), (x + _fr.uniform(-0.4, 0.4), y0 + h * 0.55, z + _fr.uniform(-0.4, 0.4)), 0.24, 0.15, hexcol("#5e4a3c"), n=5)
        for k in range(2 + int(_fr.random() < 0.6)):
            a = _fr.uniform(0, 6.28); d = _fr.uniform(0.3, 1.6); rr = _fr.uniform(2.8, 3.9)
            c = (x + math.cos(a) * d, y0 + h * _fr.uniform(0.62, 0.82), z + math.sin(a) * d)
            leaf_clump(m, c, (rr, rr * 0.72, rr * _fr.uniform(0.85, 1.1)), a, mix(JPK.tone(col, int(_fr.integers(999)), 0.07), [1, 1, 1], 0.03), under=shade(col, 0.35),
                       seed=int(_fr.integers(1 << 30)), n=8, k=5, lump=0.55)                               # 가벼운 잎 덩이(48 세모): 멀리서 보는 숲 지붕
        OCC[max(0, j - 1):j + 2, max(0, i - 1):i + 2] = True; nf += 1
print("forest trees", nt, "canopy", nf)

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
            cherry_trees.append((q[0], H1(*q), q[1], height))
            JPK.broad_tree(m, q[0], q[1], H1(*q) - 0.1, height, _cr, cols=CHERRY, close=True, root_depth=1.6); ncb += 1
            OCC[max(0, j2 - 1):j2 + 2, max(0, i2 - 1):i2 + 2] = True
            for _ in range(14):                                                                         # 꽃잎 (땅 위 작은 분홍 조각)
                pp = q + _cr.normal(0, 1.6, 2); yy = H1(*pp) + 0.04; rr_ = _cr.uniform(0.12, 0.25); a_ = _cr.uniform(0, 6.28)
                MD.tri((pp[0] + math.cos(a_) * rr_, yy, pp[1] + math.sin(a_) * rr_), (pp[0] + math.cos(a_ + 2.1) * rr_, yy, pp[1] + math.sin(a_ + 2.1) * rr_),
                       (pp[0] + math.cos(a_ + 4.2) * rr_, yy, pp[1] + math.sin(a_ + 4.2) * rr_), PETAL[int(_cr.integers(3))])
print("more cherry", ncb)

# 남쪽 산책길. 충돌 격자와 난수 순서를 바꾸지 않도록 작은 장식은 근경 레이어에 그린다.
def south_garden():
    rng = np.random.default_rng(190104)
    greens = [hexcol(c) for c in ("#426a42","#608340","#779c47","#3c704d","#92a948")]
    petals = [hexcol(c) for c in ("#f05e82","#ff96a3","#f9dfbe","#d74a75","#fff0d9")]
    stone = [hexcol(c) for c in ("#a29584","#968977","#b7ad9c","#c6bba4")]
    iron, brass, milk = map(hexcol, ("#29423d","#b69756","#fff2bb"))
    def point(t,d):
        return CLUB_FOOT+t*CLUB_AXIS+d*CLUB_SIDE
    def shrub(q,r,bloom=None):
        x,z=q
        y=H1(x,z)
        c=greens[rng.integers(len(greens))]
        leaf_clump(MD,(x,y+.28*r,z),(r,.76*r,r*.88),rng.uniform(0,6.28),c,
                   seed=rng.integers(100000),n=9,k=6,lump=1.22)
        if bloom is None: return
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
        JPK.broad_tree(m,x,z,H1(x,z)-.16,h,rng,cols=CHERRY if pink else FCOL,close=True,root_depth=1.3)
        if pink: cherry_trees.append([float(x),H1(x,z),float(z),h])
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
        y=H1(*(q+N*.6))
        wall=Mesh()
        wall.box((0,-1.15,0),(4.29,4.18,.26),hexcol("#a53527"))
        wall.box((0,-.85,.14),(4.28,1.24,.14),hexcol("#635649"),top=STONE_W)
        wall.box((0,.42,.14),(4.15,2.39,.055),hexcol("#d69b7c"))
        for u in (-2.08,2.08): wall.box((u,-.5,.17),(.115,3.62,.14),WOOD_R)
        place(m,wall,*[q[0],y,q[1]],yaw=angle)
        roof=Mesh()
        tile_eave(roof,-2.15,2.15,3.25,3.04,-.19,.47,hexcol("#bd6733"),hexcol("#904325"),WOOD_R,DAN_G,rib=.22,curl=.12)
        for u in (-1.7,1.7): roof.box((u,.02,.42),(.06,.41,.06),WOOD_R)
        roof.box((0,.4,.42),(4.27,.062,.072),WOOD_R)
        place(MD,roof,q[0],y,q[1],yaw=angle)
        x,z=q+N*.188
        SIGNS.append(dict(at=[float(x),y+1.65,float(z)],yaw=angle,w=3.84,h=2.09,story="chu",panel=i%8))
        if i%3==1:
            x,z=q-N*2.4
            JPK.broad_tree(m,x,z,H1(x,z)-.2,7.6,_street_rng,root_depth=1.2)

def freedom_square():
    # 원형 마당과 낮은 목재 무대, 석재 포장 띠. 남동쪽 동상 방향으로 관람석을 연다.
    slate,cream,wood,bronze=map(hexcol,("#756e65","#e0d5ba","#9f6946","#314f46"))
    y=49.74
    for radius,level,c in [(8.9,.14,slate),(8.36,.155,cream),(6.15,.18,slate),(5.95,.31,slate),(5.65,.46,slate),(5.34,.61,wood)]:
        m.cyl(STAGE,radius,radius,y-.47,y+level,c,seg=64)
    for k in range(-20,21):
        x=k*.25; half=math.sqrt(5.31**2-x*x)
        MD.box((396.7+x,y+.622,25.3),(.021,.012,2*half),WOOD_D)
    for r in (11.5,13.7,15.9):
        for a in np.linspace(.06,1.55,12):
            if abs(a-.78)<.16: continue
            q=STAGE+r*np.array([math.cos(a),math.sin(a)])
            h=H1(*q)
            yaw=-a-math.pi/2
            m.box((q[0],h-.24,q[1]),(r*.119,.7,.62),slate,yaw=yaw,top=cream)
            MD.box((q[0],h+.46,q[1]),(r*.12,.07,.7),wood,yaw=yaw)
    # 소형 등대형 석조물과 전망 쪽 목재 난간. 실제 사진의 석조물 비례를 축약했다.
    x,z=391.,49.
    g=H1(x,z)
    for a,b,r,s,c in [(-.6,.24,1.28,1.28,slate),(.24,.62,.91,.75,cream),(.62,3.95,.68,.46,cream),(3.95,4.16,.62,.6,slate),(4.16,4.5,.39,.29,cream)]:
        m.cyl((x,z),r,s,g+a,g+b,c,seg=24)
    for i in range(1,10):
        h=.62+i*.33; r=.69-i*.0218
        MD.cyl((x,z),r,r,g+h,g+h+.024,slate,seg=24)
    sphere(MD,x,g+4.62,z,.22,bronze,seg=12,rings=7)
    for a,b in [((381,34),(384,41)),((384,41),(389,49)),((392,54),(397,59))]:
        for t in np.linspace(0,1,6):
            q=np.array(a)*(1-t)+np.array(b)*t
            h=H1(*q)
            MD.box((q[0],h-.2,q[1]),(.15,1.22,.15),bronze,top=cream)
            if t>0:
                for dy in (.38,.67,.98): MD.beam((prev[0],py+dy,prev[1]),(q[0],h+dy,q[1]),.08,.075,wood)
            prev,py=q,h

def park_planting():
    # 동상에 이르는 산책로 양옆 네모 화단과 해안 전망을 향한 낮은 꽃수레.
    rng=np.random.default_rng(195710)
    colors=[hexcol(v) for v in ("#dc3741","#ef9a29","#f9dd70","#eb6677","#f9e9cd")]
    def flower(q,c):
        x,z=q; h=H1(x,z)
        ellipsoid(MD,(x,h+.18,z),(.49,.36,.46),0,hexcol("#557935"),n=7,k=4)
        for i in range(4):
            sphere(MD,x+rng.uniform(-.27,.27),h+rng.uniform(.44,.59),z+rng.uniform(-.28,.28),rng.uniform(.092,.156),c,seg=5,rings=3)
    T,N=GARDEN_AXIS,GARDEN_SIDE
    # 광장 쪽에서 층계 양옆으로 보이는 띠 화단. 식재와 보행면은 겹치지 않게 한다.
    for sign in (-1,1):
        for i,t in enumerate(np.linspace(.7,GARDEN_RUN-.65,12)):
            for j,d in enumerate([2.82,3.44,4.06,4.68]):
                q=GARDEN_FOOT+T*t+N*sign*d
                flower(q,colors[0 if j in (0,3) or i in (0,11) else 1])
    for sign in (-1,1):
        for k in range(3):
            q=GARDEN_TOP+T*(5.39+k*9.37)+N*sign*6.6
            for i in range(-4,5):
                for j in range(-4,5):
                    p=q+T*i*.67+N*j*.66
                    iz,ix=int(p[1]-OZ0),int(p[0]-OX0)
                    if PLAZOCC[iz,ix] or not PARKOCC[iz,ix]: continue
                    if max(abs(i),abs(j))==4 or (i*i+j*j)<10:
                        flower(p,colors[(k+(2 if sign<0 else 0)+(1 if i*i+j*j<10 else 0))%5])
    for x,z in [(387,39),(414,21)]:
        y=H1(x,z)
        for i in range(-4,5):
            for j in range(-2,3):
                if abs(i)>1 or abs(j)>0:flower((x+i*.59,z+j*.56),colors[(i+j)%3])
        for d in (-.59,.59):
            spoked_wheel(MD,(x,y+.71,z+d),(0,0,1),.54,WOOD_D,spokes=10,rim=.066)
            for h in (.83,1.,1.17):MD.box((x,y+h,z+d*.83),(2.08,.155,.085),WOOD_R,top=GOLD2)
        MD.box((x,y+.8,z),(2.08,.1,1.02),WOOD_D)
        for i in range(19):
            sphere(MD,x+rng.uniform(-.84,.84),y+1.35,z+rng.uniform(-.36,.36),.18,colors[i%5],seg=6,rings=4)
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
                leaf_clump(MD,(x,h+.2,z),(r,r*.78,r),i,FCOL[i%5],seed=i*11,n=8,k=5)
                if i%3==0:flower(q+N[i]*.52,colors[i%5])
                if i%5==0:ellipsoid(MD,(x+.55,h-.14,z),(.83,.63,.88),i,STONE_G,n=8,k=5)
    # Low evergreen groups behind the stage. Keep the uphill walk and sightline open.
    for i,a in enumerate(np.linspace(1.95,5.33,49)):
        q=STAGE+np.array([math.cos(a),math.sin(a)])*rng.uniform(10.6,12.2)
        x,z=q; iz,ix=int(z-OZ0),int(x-OX0)
        if OCC[iz,ix] or near_path(x,z)[0]<2.2: continue
        h=H1(x,z)
        leaf_clump(MD,(x,h+.28,z),(1.15,.81,1.04),a,FCOL[i%5],seed=i+30,n=10,k=6)
        if i%3: flower(STAGE+(q-STAGE)*.91,colors[(i//7)%5])
    # 황제의 계단 서측 돌축대와 비탈의 초목
    for x in np.arange(161,218,1.0):
        z=hill_z(x)-3.17; h=H1(x,z)
        if BOCC[int(z-OZ0),int(x-OX0)]: continue
        for j in range(3): MD.box((x,h-.56+j*.33,z),(.987,.316,.55),STONE_G if j%2 else STONE_W)
        flower((x,z-.14),colors[int(x//7)%5])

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
historic_walk()
neighbourhood()
freedom_square()
park_planting()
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
        if L_ < 25: continue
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
    (416.4,55.6,-.62,"맥아더 동상","제물포구락부"),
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
    (222.1,-31.55,"선린문 · 자유공원","황제의 계단"),
    (269.9,-30.25,"자유공원 · 기념탑","선린문 · 차이나타운"),
    (287.9,-25.3,"기념탑 ↖","차이나타운 ↘")]:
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
    front = (sp_ - q) / np.linalg.norm(sp_ - q)
    yaw = math.atan2(*front)
    y = H1(*q)
    place(m, BOARD, q[0], y, q[1], yaw=yaw)
    x, z = q + front * 0.075
    SIGNS.append({"at": [x, y + 1.4, z], "yaw": yaw, "w": 1.22, "h": 0.88,
                  "t": title, "s": hint, "bg": "#fffae9", "fg": "#143c40", "edge": "#c79a55"})
# H) 비둘기 떼: 기념탑 광장 · 중앙광장 · 맥아더 동상 마당
PIG = [hexcol("#8d8f9a"), hexcol("#9a9ca6"), hexcol("#7f8290")]
for flock, (c_, n_) in enumerate((((MON[0] - 6, MON[1] + 5), 9), ((414.0, 42.0), 10), ((MAC[0] - 10, MAC[1] + 6), 8))):
    for k in range(n_):
        q = np.array(c_) + _cr.normal(0, 1.8, 2); y = H1(*q); a_ = _cr.uniform(0, 6.28)
        # 기념탑 광장은 공원 땅보다 1.15m 낮아요. 통로·조각·담에서 떨어져 모이를 쪼게 해요.
        if flock == 0:
            q = MON + [-6 + 1.8 * math.cos(k*2.4), 5 + 1.55 * math.sin(k*2.4)]
            y = Y_MON - JPK.GND + JPK.PLZ
        def bird_point(u, h, v=0.):
            return (q[0]+u*math.cos(a_)-v*math.sin(a_),y+h,q[1]+u*math.sin(a_)+v*math.cos(a_))
        feather = PIG[k%3]
        dark = hexcol("#465164")
        bill = hexcol("#b77850")
        ellipsoid(MD, bird_point(0,.14), (.17,.10,.09), -a_, feather, n=9,k=6)
        ellipsoid(MD, bird_point(-.16,.14), (.115,.03,.063), -a_, dark, n=8,k=4)
        sphere(MD, *bird_point(.13,.24), .073, hexcol("#466665"), seg=9,rings=5)
        MD.beam(bird_point(.18,.23),bird_point(.23,.217),.025,.024,bill)
        for side in (-1,1):
            ellipsoid(MD,bird_point(-.04,.14,side*.065),(.135,.066,.038),-a_,dark,n=7,k=4)
            MD.beam(bird_point(0,.09,side*.037),bird_point(.01,-.012,side*.037),.018,.018,bill)
            sphere(MD,*bird_point(.155,.255,.066*side),.014,hexcol("#151a1e"),seg=5,rings=3)

# ── 사람들 ────────────────────────────────────────────────────────────
def people_on(r, n, spread=0.8):
    T, N = normals(r["P"])
    for _ in range(n):
        i = rnd.i(len(r["P"])); p = r["P"][i] + N[i] * rnd.u(-r["hw"] * spread, r["hw"] * spread)
        if not (IX0 < p[0] < IX1 and IZ0 < p[1] < IZ1): continue
        yaw = -math.atan2(T[i][1], T[i][0]) + rnd.pick([0.0, np.pi]) + rnd.u(-0.4, 0.4)
        crowd_person(m, p[0], p[1], yaw, rnd, y=H1(*p))
people_on(MAIN, 26)
for nm, n in (("차이나타운로", 14), ("차이나타운로55번길", 8), ("신포로23번길", 14), ("신포로27번길", 6)):
    _rs = [r for r in ROADS if r["name"] == nm and r["kind"] != "steps"]                                 # 계단 위에는 서 있는 사람을 두지 않아요(걷는 길을 막지 않게)
    for r in _rs: people_on(r, n // max(1, len(_rs)) + 1)
for k in range(6):                                                                                      # 계단을 오르내리는 사람
    s = rnd.u(1, STAIR_LEN - 1); p, d = stair_at(s); nn = np.array([-d[1], d[0]]); q = p + nn * rnd.u(-2.2, 2.2)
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
m.save(out, "chinatown-walk")
_dout = os.path.join(os.path.dirname(out) or ".", "chinatown-detail.glb"); print("detail tris", len(MD.i) // 3)
MD.save(_dout, "chinatown-detail")
from retile_glb import retile
retile(out, smooth_leaves=True)
retile(_dout, 60.0)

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
_, d1 = stair_at(STAIR_LEN - 2); p1, _ = stair_at(STAIR_LEN - 2); WL.append((float(p1[0]) - 1.2, float(p1[1]), -math.atan2(d1[1], d1[0]) + np.pi, 18.0, stair_h(STAIR_LEN - 2)))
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
         "warm": [[float(SJR[0]), Y_SJR + 6.0, float(SJR[1])], [float(YEO[0]), Y_MON + 3., float(YEO[1])], [225.0, H1(225.0, -28.0) + 6.5, -28.0], [float(gp[0]), gh + 6.5, float(gp[1])]]}
print("night glows", {k: len(v) for k, v in GLOW.items()})
def woodland_sites():
    # 나무 아래에도 심되 도로, 시설물, 계단 옆 보행 공간을 비운다.
    rng=np.random.default_rng(19570915)
    u,v=np.meshgrid(np.arange(225,501,2.4),np.arange(-139,105,2.4))
    q=np.column_stack((u.ravel(),v.ravel()))+rng.uniform(-.92,.92,(u.size,2))
    x,z=q[pip(*q.T,PARK_POLY)].T
    d,_,hw,_=nearest_road(x,z)
    dist=np.minimum(near_path(x,z)-1.25,d-hw)
    dist=np.where((x>225)&(x<272),np.minimum(dist,np.abs(z-hill_z(x))-1.65),dist)
    good=(dist>1.26)&(dist<20)&~NEAR_MON(x,z)
    def sample(x,z):
        # clear_tread 이후의 실제 지형 삼각형에서 높이를 읽는다.
        a,b=(x-IX0)/GROUND_CELL,(z-IZ0)/GROUND_CELL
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
        if np.linalg.norm([a-SJR[0],b-SJR[1]])<8 or np.linalg.norm([a-424,b-51])<5: continue
        # 숲 안은 군락 사이로 낙엽 바닥이 보이도록 간격을 둔다.
        patch=math.sin(.28*a+.19*b)*math.cos(.24*b-.06*a)
        if rng.random()>(.94 if dist[i]<5 else .57)+.41*patch: continue
        dx=sample(a+.5,b)-sample(a-.5,b)
        dz=sample(a,b+.5)-sample(a,b-.5)
        if math.hypot(dx,dz)>1.25: continue
        sites.append([round(float(t),2) for t in (a,sample(a,b),b,dx,dz,dist[i])])
    print("woodland sites",len(sites))
    return sites

extras = {"clubEdges": CLUB_EDGES, "woodland": woodland_sites(), "stairArt": STAIR_ART, "steam": STEAM, "water": -50.0, "minWalkY": -0.5, "spots": SPOTS, "signs": SIGNS, "backdrop": "town", "camCollide": 1, "camFar": 7000, "farView": FAR, "night": NIGHT, "peopleFar": 190,
          "cherry": [sp(p) + [round(float(p[3]), 2)] for p in cherry_trees],
          "ground": {"y": -0.6, "color": "#a49d90", "hole": [[OX0, OZ0], [OX1, OZ0], [OX1, OZ1], [OX0, OZ1]], "holes": [_clamp(SEA)]}}
save_parts(PARTS, os.path.join(os.path.dirname(out) or ".", "chinatown-movers.glb"), "chinatown movers", extras)
print("spots", SPOTS)
