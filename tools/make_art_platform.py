"""인천아트플랫폼(제물포구 해안동, 옛 창고·사무소를 고친 예술 창작 공간)을 코드로 만듭니다. (AI 생성 아님)

단지는 북서–남동으로 긴 네모(약 125 × 72 m)이고, 가운데를 큰길(보행로)이 길게 지나가요.
큰길 남서쪽 줄(북서 → 남동): C동 공연장(1948 대한통운 창고, ㄱ자, 연회색 금속 박공지붕, 노란 2짝 철문,
  안마당 쪽 벽을 따라 도는 회색 철골 2층 데크와 계단, 목재 데크 바닥) · 작은 단층 부속동 ·
  B동 전시장(1948 창고, 쌍박공 지붕, 짙은 유리 세로 창, 노란 철문) · 유리 지붕 철골 홀 ·
  A동(1902 2층 붉은 벽돌 점포, 일식 기와 우진각 지붕, 회색 돌띠)과 회색 2층 신관.
큰길 북동쪽 줄(북서 → 남동): D동(1888 일본우선 인천지점 사무소 — 노르스름한 타일 벽, 붉은 시멘트 기와 우진각 지붕,
  돌 기단과 돌계단, 박공 현관, 2중 오르내리창, 앞 화단) · 4층 레지던시 신관 · 3층 스튜디오(철골 유리 계단실) ·
  작은 창고 · F동(2층 박공 창고) · E동(ㄱ자 창고) · G동(단층 박공 창고) · 유리 라운지 · H동(1943 2층 점포 주택, 흰 난간 발코니).
큰길에는 인조잔디 띠, 양옆 은행나무 줄, 주황 배너 기둥(글자 없는 배너), 검은 쌍등 가로등, 화분, 볼라드,
남동쪽에는 큰길을 건너는 회색 철골 구름다리(글자 없는 배너), 북서 입구에는 시계탑이 있어요.
바로 옆 15층 하버파크호텔은 넣지 않았어요. 글자는 어디에도 넣지 않았어요.

참고 자료 (치수·배치는 어림값):
  - 건물 바닥 모양: OpenStreetMap (ODbL) — 단지 경계 way 469324512, 건물 13채 way 472877367~472877379,
    큰길 way 936373157. tools/ref/art-platform-osm.json 에 저장해 두었어요.
  - 생김새(모양 참고만, 모델에 넣지 않음): 위키미디어 공용
    "인천아트플랫폼_중앙길_Incheon_Art_Platform,_Central_way.jpg"(이강철, CC BY-SA 3.0),
    "인천아트플랫폼_남동입구_..._SE_Entrance_20191124.jpg"(이강철, CC BY-SA 4.0),
    "Incheon_Art_Flatform_191124001.jpg"(Jjw, CC BY-SA 4.0),
    "인천아트플랫폼_북서입구_..._NW_Entrance.jpg"(이강철, CC BY-SA 3.0),
    인천아트플랫폼 공식 누리집 공간 소개(https://inartplatform.kr/intro/space)의 동별 사진과 배치 그림.
  - 동 이름(A~H)과 OSM 건물의 짝은 공식 배치 그림과 사진 방향으로 어림했어요.
  - 높이는 사진 속 문(약 3.4 m)·사람으로 어림: 창고 처마 5~7 m, 용마루 7~10 m, 2층 건물 8~10 m, 4층 신관 약 14.5 m.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.619999, 37.472922].
경도·위도 → 미터: x = (경도 - 126.619999) × 111320·cos(37.472922°), z = -(위도 - 37.472922) × 110540.
단지 축이 동쪽에서 시계 방향으로 약 33.8° 기울어 있어서, 먼저 단지 축 좌표(X = 큰길 따라 남동쪽, Z = 남서쪽)로 만든 뒤
마지막에 돌려 지도 방향에 맞춰요. 게임에서는 돌리거나 크기를 바꾸지 않고 그대로 놓습니다.
사용: python tools/make_art_platform.py assets/art-platform/art-platform.glb
"""
import math, os, sys
import numpy as np
os.environ.setdefault("GLB_BAKE_LMAX", "1000")          # 그늘 굽기에서 삼각형을 조금만 나눠 파일을 가볍게
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, leaf_clump, _trunk, _soft, shade_, blob
from figures import standing_person, seated_person, HAIR, SKIN

PHI = math.radians(33.8)                       # 단지 축 (OSM 건물 변들의 평균)
CP, SP = math.cos(PHI), math.sin(PHI)
def to_world(X, Z): return (CP * X - SP * Z, SP * X + CP * Z)
def to_local(x, z): return (CP * x + SP * z, -SP * x + CP * z)

C = {k: hexcol(v) for k, v in dict(
    mortar="#8a6a5c", reveal="#6e3b30", lintel="#7a3a2e", plinth="#8f8c86", plinth2="#7c7a75", sill="#b9b5ac",
    metal="#b7bcc0", metal2="#a9aeb3", metalrib="#cdd1d4", soffit="#8b8f93", fascia="#9ea3a8",
    tile="#4b5056", tile2="#585d63", tilecap="#62676d", ridge="#3c4045",
    rtile="#97553f", rtile2="#8a4c39", rtilecap="#a96449", rridge="#6e3a2c",
    steel="#7f878e", steel2="#6b7279", steeld="#545b62", rail="#8d949a",
    yellow="#e9b526", yellow2="#d6a11c", yrib="#f2c544", ydark="#9c7414",
    glass="#5d7d8e", glass2="#6b8b9a", glass3="#4f6e80", dglass="#3a4650", frame="#3f454b", wframe="#6b4126", white="#eeeeea",
    green="#3f5a4c", dsteel="#4d5357",
    dwall="#b8a777", dwall2="#ad9b6c", dwall3="#c2b183", dband="#8e846b", dband2="#a19679",
    stucco="#a3a6a8", stucco2="#b2b5b6", stucco3="#929597", coping="#c9c7c1",
    pave="#b5b1a9", pave2="#aca8a0", pave3="#bcb8b0", paveline="#8f8b84", yline="#e2b62f",
    conc="#b3b0a9", conc2="#a6a39c", asph="#8a8986",
    turf="#557f3c", turf2="#5b8742", curb="#c9c5bc",
    deck="#8c867c", deck2="#7b756c", deck3="#9a9388",
    orange="#e2621f", banner="#2f3f92", banner2="#efefe9", banner3="#5664b5",
    lamp="#26292c", lampglass="#f4ecd0", planter="#a8693f", planter2="#8f5734", soil="#5e4a36",
    flower="#e2652a", flower2="#f0b33a", flower3="#d8402f", shrub="#4f8a3f", shrub2="#3f7434",
    bark="#6a5643", bench="#9b7a57", stone="#a19d95", stone2="#8c8881",
    clock="#4a4844", clockface="#f3f1e8", hand="#1f1f1f",
    roofm="#8e938f", roofm2="#a3a6a1", ac="#e3e4e2", ac2="#c8cac8", bronze="#6b5a43").items()}
BRICK = [hexcol(c) for c in ("#93493a", "#984c3c", "#8e4637", "#9d513f", "#924a3b", "#8a4435", "#964e40", "#8f4a3b")]
BRW = [0.2, 0.18, 0.16, 0.12, 0.12, 0.08, 0.08, 0.06]
DBRICK = [hexcol(c) for c in ("#b9a878", "#ae9c6d", "#c3b285", "#a69467", "#b5a273", "#9e8d61")]
GINKGO = [hexcol(c) for c in ("#6f9a3e", "#7ea645", "#86ab4a", "#719f45", "#8fb24f")]            # 은행잎 초록
GINKGO_L = [hexcol(c) for c in ("#a7b94f", "#b5c05a", "#9bb34c", "#c2c35e", "#93ad48")]          # 노랗게 물들기 시작한 연한 초록


class GMesh(Mesh):
    """glbkit.Mesh 와 같지만 큰 네모·세모는 대각선 2.1 m 안쪽 칸으로 나눠 그려요(그늘 굽기가 고르게, 파일은 작게)."""
    DMAX = 8.0
    def quad(self, a, b, c, d, col):
        a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d))
        Lu = max(np.linalg.norm(b - a), np.linalg.norm(c - d)); Lv = max(np.linalg.norm(d - a), np.linalg.norm(c - b))
        if max(np.linalg.norm(c - a), np.linalg.norm(d - b)) <= self.DMAX or min(Lu, Lv) < 1.5: return Mesh.quad(self, a, b, c, d, col)
        nu = max(1, int(math.ceil(Lu / 1.6))); nv = max(1, int(math.ceil(Lv / 1.6)))
        def Q(u, v): return (1 - u) * (1 - v) * a + u * (1 - v) * b + u * v * c + (1 - u) * v * d
        for i in range(nu):
            for j in range(nv):
                Mesh.quad(self, Q(i / nu, j / nv), Q((i + 1) / nu, j / nv), Q((i + 1) / nu, (j + 1) / nv), Q(i / nu, (j + 1) / nv), col)
    def tri(self, a, b, c, col):
        a, b, c = (np.asarray(q, float) for q in (a, b, c))
        L = max(np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c))
        n = max(1, int(math.ceil(L / self.DMAX - 1e-6)))
        if n == 1 or np.linalg.norm(np.cross(b - a, c - a)) / L < 1.5: return Mesh.tri(self, a, b, c, col)
        def Q(i, j): return a + (b - a) * (i / n) + (c - a) * (j / n)
        for i in range(n):
            for j in range(n - i):
                Mesh.tri(self, Q(i, j), Q(i + 1, j), Q(i, j + 1), col)
                if i + j < n - 1: Mesh.tri(self, Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1), col)


def V(x, y, z): return np.array([x, y, z], float)
UP = V(0, 1, 0)
def Hh(*a):
    h = 2166136261
    for v in a: h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    h ^= h >> 13; h = (h * 0x5bd1e995) & 0xffffffff; h ^= h >> 15
    return h / 0xffffffff
def tone(col, k, amt=0.05):
    f = 1 + amt * (Hh(k, 99) - 0.5) * 2; return [min(1.0, c * f) for c in col]
def dark(col, f): return [c * f for c in col]


# ── 벽 한 면 ─────────────────────────────────────────────────────────────────
class Face:
    """o = 밖에서 볼 때 왼쪽 끝 바닥, r = 오른쪽, n = 바깥. 면 위 좌표 (a, y, 깊이 d)."""
    def __init__(self, o, r, n, L):
        self.o, self.r, self.n, self.L = np.array(o, float), np.array(r, float), np.array(n, float), L
    def P(self, a, y, d=0.0): return self.o + self.r * a + np.array([0.0, y, 0.0]) + self.n * d


def faces(x0, x1, z0, z1):
    """네모 건물의 네 면. N(z0 쪽, 북동) S(z1 쪽, 남서) E(x1, 남동) W(x0, 북서)."""
    return {"N": Face((x1, 0, z0), (-1, 0, 0), (0, 0, -1), x1 - x0), "S": Face((x0, 0, z1), (1, 0, 0), (0, 0, 1), x1 - x0),
            "E": Face((x1, 0, z1), (0, 0, -1), (1, 0, 0), z1 - z0), "W": Face((x0, 0, z0), (0, 0, 1), (-1, 0, 0), z1 - z0)}


def pal_col(pal, w, j, i, seed, f=1.0):
    h = Hh(j, i, seed); acc = 0.0; base = pal[0]
    for col, ww in zip(pal, w):
        acc += ww
        if h <= acc: base = col; break
    row = 1 + 0.04 * (Hh(j, seed, 7) - 0.5)
    return [min(1.0, c * row * f) for c in base]


def brick_row(m, F, a0, a1, yb, yt, j, cuts, seed, pal, w, CW, d):
    rc = [c for c in cuts if c[2] < yt - 1e-4 and c[3] > yb + 1e-4 and c[0] < a1 and c[1] > a0]
    off = (j % 2) * CW * 0.5 + (j % 5) * 0.11
    k0, k1 = int(math.floor((a0 + off) / CW)), int(math.ceil((a1 + off) / CW))
    xs = sorted(set([min(max(k * CW - off, a0), a1) for k in range(k0, k1 + 1)] + [a0, a1]
                    + [v for c in rc for v in (c[0], c[1]) if a0 + 1e-4 < v < a1 - 1e-4]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        if xb - xa < 1e-4: continue
        ac = (xa + xb) / 2; col = pal_col(pal, w, j, int(math.floor((ac + off) / CW)), seed)
        cc = [c for c in rc if c[0] < xb - 1e-4 and c[1] > xa + 1e-4]
        ys = sorted(set([yb, yt] + [v for c in cc for v in (c[2], c[3]) if yb + 1e-4 < v < yt - 1e-4]))
        for q in range(len(ys) - 1):
            yc = (ys[q] + ys[q + 1]) / 2
            if any(c[0] - 1e-4 <= ac <= c[1] + 1e-4 and c[2] - 1e-4 <= yc <= c[3] + 1e-4 for c in cc): continue
            Mesh.quad(m, F.P(xa, ys[q], d), F.P(xb, ys[q], d), F.P(xb, ys[q + 1], d), F.P(xa, ys[q + 1], d), col)


def bricks(m, F, a0, a1, y0, y1, cuts=(), seed=0, pal=None, w=None, size=(1.2, 4.2), d=0.0):
    """벽돌 벽: 켜마다 엇갈린 벽돌 칸(벽돌 여러 장 묶음)을 조금씩 다른 색으로. cuts = [(a0, a1, y0, y1)] 은 비워요."""
    pal = pal or BRICK; w = w or BRW; RH, CW = size
    for j in range(int(math.floor(y0 / RH + 1e-6)), int(math.ceil(y1 / RH - 1e-6))):
        yb, yt = max(y0, j * RH), min(y1, (j + 1) * RH)
        if yt - yb > 1e-4: brick_row(m, F, a0, a1, yb, yt, j, cuts, seed, pal, w, CW, d)


def brick_gable(m, F, a0, a1, ye, yr, cuts=(), seed=0, pal=None, w=None, size=(1.2, 4.2), d=0.0):
    """박공 세모 벽 (ye 처마 높이 → yr 꼭대기)."""
    pal = pal or BRICK; w = w or BRW; RH, CW = size
    ac, hw = (a0 + a1) / 2, (a1 - a0) / 2
    wd = lambda y: max(0.0, hw * (1 - (y - ye) / (yr - ye)))
    j0, j1 = int(math.floor(ye / RH + 1e-6)), int(math.ceil(yr / RH - 1e-6))
    for j in range(j0, j1):
        yb, yt = max(ye, j * RH), min(yr, (j + 1) * RH)
        if yt - yb < 1e-4: continue
        wb, wt = wd(yb), wd(yt); col = pal_col(pal, w, j, -7, seed)
        if wt < 1e-3:
            Mesh.tri(m, F.P(ac - wb, yb, d), F.P(ac + wb, yb, d), F.P(ac, yr, d), col); continue
        brick_row(m, F, ac - wt, ac + wt, yb, yt, j, cuts, seed, pal, w, CW, d)
        Mesh.tri(m, F.P(ac - wb, yb, d), F.P(ac - wt, yb, d), F.P(ac - wt, yt, d), col)
        Mesh.tri(m, F.P(ac + wt, yb, d), F.P(ac + wb, yb, d), F.P(ac + wt, yt, d), col)


def plaster(m, F, a0, a1, y0, y1, cuts=(), cols=None, pw=2.4, ph=1.8, seed=0, d=0.0):
    """미장·판 벽 (칸마다 아주 조금 다른 색). cuts 는 비워요."""
    cols = cols or [C["stucco"]]
    aa = list(np.arange(a0, a1, pw)) + [a1]; tt = list(np.arange(y0, y1, ph)) + [y1]
    for h in cuts: aa += [h[0], h[1]]; tt += [h[2], h[3]]
    aa = np.unique(np.round(np.clip(aa, a0, a1), 4)); tt = np.unique(np.round(np.clip(tt, y0, y1), 4))
    for i in range(len(aa) - 1):
        for j in range(len(tt) - 1):
            ac, tc = (aa[i] + aa[i + 1]) / 2, (tt[j] + tt[j + 1]) / 2
            if any(h[0] <= ac <= h[1] and h[2] <= tc <= h[3] for h in cuts): continue
            col = tone(cols[int(Hh(i // 3, j, seed) * len(cols)) % len(cols)], int(ac / pw) * 7 + int(tc / ph) + seed, 0.025)
            Mesh.quad(m, F.P(aa[i], tt[j], d), F.P(aa[i + 1], tt[j], d), F.P(aa[i + 1], tt[j + 1], d), F.P(aa[i], tt[j + 1], d), col)


def slab(m, F, a0, a1, y0, y1, d0, d1, col, top=None, ends=True):
    """면에 붙은 네모 덩어리 (돌띠·창턱·처마 띠)."""
    Mesh.quad(m, F.P(a0, y0, d1), F.P(a1, y0, d1), F.P(a1, y1, d1), F.P(a0, y1, d1), col)
    Mesh.quad(m, F.P(a0, y1, d0), F.P(a1, y1, d0), F.P(a1, y1, d1), F.P(a0, y1, d1), top or tone(col, 3, 0.06))
    Mesh.quad(m, F.P(a0, y0, d0), F.P(a1, y0, d0), F.P(a1, y0, d1), F.P(a0, y0, d1), dark(col, 0.8))
    if ends:
        for a in (a0, a1): Mesh.quad(m, F.P(a, y0, d0), F.P(a, y1, d0), F.P(a, y1, d1), F.P(a, y0, d1), dark(col, 0.9))


def bar(m, F, a0, a1, y0, y1, d, col):
    m.quad(F.P(a0, y0, d), F.P(a1, y0, d), F.P(a1, y1, d), F.P(a0, y1, d), col)


# ── 창·문 ────────────────────────────────────────────────────────────────────
def opening(m, F, a0, a1, y0, y1, kind, seed=0, D=0.22, rev=None, frame=None, sill=True, lintel=None):
    """벽 구멍에 창·문을 끼워요. kind: win(오르내리창) · steel(철제 창) · ywin(노란 철 덧창) · ydoor(노란 2짝 철문)
    · ddoor(짙은 철문) · gdoor(유리문) · shop(큰 유리 진열창) · dglass(짙은 유리 판) · louver(환기창)."""
    rv = rev or C["reveal"]; fr = frame or C["frame"]; w, h = a1 - a0, y1 - y0
    if not lane_side(F): D = -0.02; sill = sill and kind in ("win",)                     # 뒤쪽 면: 벽에 붙인 납작한 창 (삼각형 아끼기)
    else:
        Mesh.quad(m, F.P(a0, y0, 0), F.P(a0, y0, -D), F.P(a0, y1, -D), F.P(a0, y1, 0), dark(rv, 0.95))
        Mesh.quad(m, F.P(a1, y0, -D), F.P(a1, y0, 0), F.P(a1, y1, 0), F.P(a1, y1, -D), dark(rv, 0.95))
        Mesh.quad(m, F.P(a0, y1, 0), F.P(a0, y1, -D), F.P(a1, y1, -D), F.P(a1, y1, 0), dark(rv, 0.75))
        Mesh.quad(m, F.P(a0, y0, -D), F.P(a0, y0, 0), F.P(a1, y0, 0), F.P(a1, y0, -D), rv)
    d = -D
    g = [C["glass"], C["glass2"], C["glass3"]][int(Hh(seed, 11) * 3) % 3]
    if kind in ("win", "steel", "shop", "gdoor"):
        bar(m, F, a0, a1, y0, y1, d, g if kind != "gdoor" else C["glass3"])
        fw = 0.07 if kind == "win" else 0.05; dd = d + 0.015
        bar(m, F, a0, a0 + fw, y0, y1, dd, fr); bar(m, F, a1 - fw, a1, y0, y1, dd, fr)
        bar(m, F, a0, a1, y0, y0 + fw * 1.3, dd, fr); bar(m, F, a0, a1, y1 - fw, y1, dd, fr)
        if kind == "win":                                       # 오르내리창: 가운데 만남살 + 세로살 + 가로살
            ym = (y0 + y1) / 2; bar(m, F, a0, a1, ym - 0.045, ym + 0.045, dd + 0.004, fr)
            a = (a0 + a1) / 2; bar(m, F, a - 0.02, a + 0.02, y0, y1, dd + 0.006, fr)
        elif kind == "steel":                                   # 철제 창: 격자
            nc = max(2, int(round(w / 0.9))); nr = 2
            for k in range(1, nc): a = a0 + w * k / nc; bar(m, F, a - 0.018, a + 0.018, y0, y1, dd + 0.004, fr)
            for k in range(1, nr): yy = y0 + h * k / nr; bar(m, F, a0, a1, yy - 0.018, yy + 0.018, dd + 0.004, fr)
        elif kind == "shop":                                    # 진열창: 가로 띠 + 세로 기둥
            yy = y0 + h * 0.78; bar(m, F, a0, a1, yy - 0.04, yy + 0.04, dd + 0.004, fr)
            nc = max(1, int(round(w / 1.3)))
            for k in range(1, nc): a = a0 + w * k / nc; bar(m, F, a - 0.035, a + 0.035, y0, y1, dd + 0.004, fr)
        else:                                                   # 유리문: 두 짝 + 윗창
            yy = y0 + min(2.25, h * 0.8); bar(m, F, a0, a1, yy - 0.05, yy + 0.05, dd + 0.004, fr)
            am = (a0 + a1) / 2; bar(m, F, am - 0.04, am + 0.04, y0, yy, dd + 0.004, fr)
            for s in (-1, 1): bar(m, F, am + s * 0.12 - 0.015, am + s * 0.12 + 0.015, y0 + 0.9, y0 + 1.2, dd + 0.02, C["steel"])
    elif kind in ("ydoor", "ddoor", "ywin"):
        base = C["yellow"] if kind in ("ydoor", "ywin") else C["dsteel"]
        rib = C["yrib"] if kind in ("ydoor", "ywin") else tone(C["dsteel"], 5, 0.2)
        bar(m, F, a0, a1, y0, y1, d, base)
        am = (a0 + a1) / 2; dd = d + 0.02
        bar(m, F, am - 0.025, am + 0.025, y0, y1, dd, dark(base, 0.62))                  # 두 짝 사이
        for a in (a0, a1 - 0.08): bar(m, F, a, a + 0.08, y0, y1, dd, dark(base, 0.85))       # 문틀
        bar(m, F, a0, a1, y1 - 0.08, y1, dd, dark(base, 0.85))
        nr = max(2, int(h / 0.55)) if kind != "ywin" else 2
        for k in range(1, nr):
            yy = y0 + h * k / nr; bar(m, F, a0 + 0.08, a1 - 0.08, yy - 0.025, yy + 0.025, dd, rib)
        if kind != "ywin":
            for s in (-1, 1): bar(m, F, am + s * 0.18 - 0.03, am + s * 0.18 + 0.03, y0 + 1.0, y0 + 1.35, dd + 0.02, C["steeld"])
    elif kind == "dglass":
        bar(m, F, a0, a1, y0, y1, d, C["dglass"])
        for k in range(1, max(2, int(h / 1.2))):
            yy = y0 + h * k / max(2, int(h / 1.2)); bar(m, F, a0, a1, yy - 0.025, yy + 0.025, d + 0.01, C["frame"])
    elif kind == "louver":
        bar(m, F, a0, a1, y0, y1, d, C["steeld"])
        for k in range(1, max(2, int(h / 0.12))):
            yy = y0 + h * k / max(2, int(h / 0.12)); bar(m, F, a0, a1, yy - 0.02, yy + 0.02, d + 0.01, C["steel"])
    if sill and kind in ("win", "steel", "ywin", "louver"):
        slab(m, F, a0 - 0.08, a1 + 0.08, y0 - 0.09, y0, 0.0, 0.1, C["sill"], ends=False)
    if lintel is not None:
        bar(m, F, a0 - 0.12, a1 + 0.12, y1, y1 + 0.24, 0.012, lintel)


def lane_side(F):
    """이 벽이 큰길(Z ≈ -0.4)이나 두 입구 마당(X 끝) 쪽을 보는지."""
    if abs(F.n[2]) > 0.5: return (F.n[2] > 0) == (F.o[2] < -0.4) and abs(F.o[2]) < 20
    return abs(F.o[0]) > 38


def openings(m, F, specs, seed, **kw):
    """specs = [(kind, a 가운데, y 밑, 너비, 높이)] → (구멍 목록). 벽돌을 채우기 전에 구멍을 받고, 뒤에 창을 끼워요."""
    cuts = [(a - w / 2, a + w / 2, y, y + h) for _, a, y, w, h in specs]
    def fill():
        for k, (kind, a, y, w, h) in enumerate(specs):
            opening(m, F, a - w / 2, a + w / 2, y, y + h, kind, seed * 31 + k, **kw)
    return cuts, fill


# ── 지붕 ─────────────────────────────────────────────────────────────────────
def clip_poly(poly, lo, hi):
    def cut(pts, val, ge):
        out = []; n = len(pts)
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            pin = p[0] >= val - 1e-9 if ge else p[0] <= val + 1e-9
            qin = q[0] >= val - 1e-9 if ge else q[0] <= val + 1e-9
            if pin: out.append(p)
            if pin != qin:
                t = (val - p[0]) / (q[0] - p[0]); out.append((val, p[1] + t * (q[1] - p[1])))
        return out
    pts = cut(poly, lo, True)
    if len(pts) < 3: return []
    pts = cut(pts, hi, False)
    return pts if len(pts) >= 3 else []


def plane(m, O, A, B, poly, colf, sw=None):
    """평면 위 볼록 다각형 poly[(a, b)] 를 그려요. sw 를 주면 a 방향 띠(골판·기와 줄)로 나눠 colf(k, 너비 안 위치) 색."""
    O, A, B = (np.asarray(v, float) for v in (O, A, B))
    P = lambda q: O + A * q[0] + B * q[1]
    def fan(pts, col):
        for i in range(1, len(pts) - 1): Mesh.tri(m, P(pts[0]), P(pts[i]), P(pts[i + 1]), col)
    if sw is None: fan(poly, colf(0, 0)); return
    amin, amax = min(p[0] for p in poly), max(p[0] for p in poly)
    k = 0; a = amin
    for k in range(int(math.ceil((amax - amin) / sw[-1] - 1e-6))):
        base = amin + k * sw[-1]; prev = 0.0
        for q, edge in enumerate(sw):
            pc = clip_poly(poly, base + prev, min(base + edge, amax)); prev = edge
            if pc: fan(pc, colf(k, q))


def roof_cols(kind, seed):
    if kind == "metal":
        return (0.82, 0.92), lambda k, q: C["metalrib"] if q == 1 else tone(C["metal"] if Hh(k // 3, seed) < 0.6 else C["metal2"], k + seed, 0.025)
    if kind == "tile":
        return (0.38, 0.58), lambda k, q: tone(C["tilecap"], k + seed, 0.05) if q == 1 else tone(C["tile"] if Hh(k, seed) < 0.55 else C["tile2"], k * 3 + seed, 0.05)
    if kind == "rtile":
        return (0.38, 0.58), lambda k, q: tone(C["rtilecap"], k + seed, 0.05) if q == 1 else tone(C["rtile"] if Hh(k, seed) < 0.55 else C["rtile2"], k * 3 + seed, 0.05)
    if kind == "glass":
        return None, lambda k, q: C["glass2"]
    return None, lambda k, q: C["metal"]


def roof_surface(m, O, A, B, poly, kind, seed, th=0.2, soffit=None, courses=True):
    """지붕면 하나: 윗면(띠 무늬) + 아랫면(처마 밑) + 두께."""
    sw, cf = roof_cols(kind, seed)
    O, A, B = (np.asarray(v, float) for v in (O, A, B))
    n = np.cross(A, B); n /= np.linalg.norm(n)
    if n[1] < 0: n = -n
    plane(m, O, A, B, poly, cf, sw)
    if kind in ("tile", "rtile") and courses:                                      # 기와 켜: 가로 그늘 줄
        bmax = max(p[1] for p in poly); amin = min(p[0] for p in poly); amax = max(p[0] for p in poly)
        ln = C["ridge"] if kind == "tile" else C["rridge"]
        for bb in np.arange(1.0, bmax - 0.3, 1.0):
            seg = clip_poly([(p[1], p[0]) for p in poly], bb - 0.05, bb + 0.05)   # b 축으로 잘라 그 줄의 a 범위
            if not seg: continue
            a_lo, a_hi = min(p[1] for p in seg), max(p[1] for p in seg)
            q0, q1 = O + A * a_lo + B * bb + n * 0.012, O + A * a_hi + B * bb + n * 0.012
            Mesh.quad(m, q0, q1, q1 + B * 0.07, q0 + B * 0.07, ln)
    Ou = O - n * th
    plane(m, Ou, A, B, poly, lambda k, q: soffit or C["soffit"])
    for i in range(len(poly)):                                                       # 가장자리 두께
        p, q = poly[i], poly[(i + 1) % len(poly)]
        a, b = O + A * p[0] + B * p[1], O + A * q[0] + B * q[1]
        Mesh.quad(m, a, b, b - n * th, a - n * th, C["fascia"] if kind == "metal" else dark(cf(0, 0), 0.8))


def gable_roof(m, x0, x1, z0, z1, along, ye, pitch, kind, seed, ov=0.45, ovv=0.35, th=0.2, ridge=True):
    """박공지붕. along='x' 면 용마루가 X 방향. 돌려주는 값: 용마루 높이."""
    p = math.radians(pitch); tp = math.tan(p)
    if along == "x": L, hw, s0, c = x1 - x0, (z1 - z0) / 2, x0, (z0 + z1) / 2; W = lambda s, t, y: V(s, y, c + t)
    else: L, hw, s0, c = z1 - z0, (x1 - x0) / 2, z0, (x0 + x1) / 2; W = lambda s, t, y: V(c + t, y, s)
    yr = ye + hw * tp; ylo = ye - ov * tp; Bl = (hw + ov) / math.cos(p)
    for sg in (1, -1):
        O = W(s0 - ovv, sg * (hw + ov), ylo)
        A = W(s0 - ovv + 1, sg * (hw + ov), ylo) - O
        B = W(s0 - ovv, sg * (hw + ov) - sg * math.cos(p), ylo + math.sin(p)) - O
        roof_surface(m, O, A, B, [(0, 0), (L + 2 * ovv, 0), (L + 2 * ovv, Bl), (0, Bl)], kind, seed + (sg > 0), th)
        if kind == "metal":                                                         # 물받이
            g0, g1 = W(s0 - ovv, sg * (hw + ov + 0.08), ylo - 0.12), W(s0 + L + ovv, sg * (hw + ov + 0.08), ylo - 0.12)
            m.beam(g0, g1, 0.16, 0.14, C["steel"])
    if ridge:
        rc = C["ridge"] if kind == "tile" else (C["rridge"] if kind == "rtile" else C["fascia"])
        m.beam(W(s0 - ovv - 0.05, 0, yr + 0.06), W(s0 + L + ovv + 0.05, 0, yr + 0.06), 0.34 if kind != "metal" else 0.26, 0.2 if kind != "metal" else 0.1, rc)
    return yr


def hip_roof(m, x0, x1, z0, z1, ye, pitch, kind, seed, ov=0.5, th=0.22):
    """우진각 지붕 (네 면이 모두 기울어짐). 돌려주는 값: 용마루 높이."""
    p = math.radians(pitch); tp = math.tan(p); cp = math.cos(p)
    X0, X1, Z0, Z1 = x0 - ov, x1 + ov, z0 - ov, z1 + ov; y = ye - ov * tp
    Lx, Lz = X1 - X0, Z1 - Z0; w = min(Lx, Lz) / 2; yr = y + w * tp; bm = w / cp
    corners = [V(X0, y, Z1), V(X1, y, Z1), V(X1, y, Z0), V(X0, y, Z0)]               # 남서쪽 변부터 반시계
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]; L = np.linalg.norm(b - a); A = (b - a) / L
        inward = np.cross(UP, A); B = inward * cp + UP * math.sin(p)                     # 안쪽으로 올라가는 방향
        if np.dot(inward, V((X0 + X1) / 2, 0, (Z0 + Z1) / 2) - a) < 0: inward = -inward; B = inward * cp + UP * math.sin(p)
        poly = [(0, 0), (L, 0), (L - w, bm), (w, bm)] if L - 2 * w > 1e-3 else [(0, 0), (L, 0), (L / 2, bm)]
        roof_surface(m, a, A, B, poly, kind, seed + i, th)
    rc = C["ridge"] if kind == "tile" else C["rridge"]
    if Lx >= Lz: r0, r1 = V(X0 + w, yr + 0.06, (Z0 + Z1) / 2), V(X1 - w, yr + 0.06, (Z0 + Z1) / 2)
    else: r0, r1 = V((X0 + X1) / 2, yr + 0.06, Z0 + w), V((X0 + X1) / 2, yr + 0.06, Z1 - w)
    if np.linalg.norm(r1 - r0) > 0.05: m.beam(r0, r1, 0.34, 0.2, rc)
    for c0 in corners:                                                                  # 내림마루
        tgt = r0 if np.linalg.norm(c0 - r0) < np.linalg.norm(c0 - r1) else r1
        m.beam(c0 + V(0, 0.08, 0), tgt, 0.22, 0.14, rc)
    return yr


def flat_roof(m, x0, x1, z0, z1, h, seed, par=0.7, wallcol=None, coping=None, brick=True):
    """평지붕: 지붕 바닥(방수 회색) + 난간벽(파라펫) + 갓돌."""
    F = faces(x0, x1, z0, z1)
    for k, f in F.items():
        if brick: bricks(m, f, 0, f.L, h, h + par, seed=seed + 5)
        else: plaster(m, f, 0, f.L, h, h + par, cols=wallcol, seed=seed)
        slab(m, f, -0.06, f.L + 0.06, h + par, h + par + 0.12, -0.32, 0.06, coping or C["coping"])
        Mesh.quad(m, f.P(0, h + 0.05, -0.3), f.P(f.L, h + 0.05, -0.3), f.P(f.L, h + par, -0.3), f.P(0, h + par, -0.3), tone(C["conc2"], seed, 0.03))
    # 방수 시트: 긴 쪽으로 띠마다 조금씩 다른 회색 + 이음 줄
    along_x = (x1 - x0) >= (z1 - z0); a0, a1 = (z0, z1) if along_x else (x0, x1); cuts = np.linspace(a0 + 0.3, a1 - 0.3, max(2, int((a1 - a0) / 2.4)) + 1)
    for i in range(len(cuts) - 1):
        col = mix(tone(C["roofm"], seed + i, 0.03), C["roofm2"], 0.5 * Hh(seed, i, 9))
        u0, u1 = cuts[i], cuts[i + 1]
        q = [V(x0 + 0.3, h + 0.05, u0), V(x1 - 0.3, h + 0.05, u0), V(x1 - 0.3, h + 0.05, u1), V(x0 + 0.3, h + 0.05, u1)] if along_x else \
            [V(u0, h + 0.05, z0 + 0.3), V(u1, h + 0.05, z0 + 0.3), V(u1, h + 0.05, z1 - 0.3), V(u0, h + 0.05, z1 - 0.3)]
        m.quad(*q, col)
    # 옥상 출입 상자와 환기구 (넓은 지붕만)
    if (x1 - x0) * (z1 - z0) > 70:
        hx, hz = x0 + 0.3 + 1.6 + (x1 - x0 - 3.8) * Hh(seed, 1), z0 + 0.3 + 1.3 + (z1 - z0 - 3.2) * Hh(seed, 2)
        m.box((hx, h + 0.05, hz), (2.6, 2.1, 2.0), C["conc2"], top=C["roofm2"])
        m.box((hx, h + 2.15, hz), (2.8, 0.1, 2.2), C["coping"])
        for k in range(2):
            vx, vz = x0 + 1.2 + (x1 - x0 - 2.4) * Hh(seed, k, 4), z0 + 1.2 + (z1 - z0 - 2.4) * Hh(seed, k, 5)
            if abs(vx - hx) < 2.2 and abs(vz - hz) < 2.0: continue
            m.cyl((vx, vz), 0.12, 0.12, h + 0.05, h + 0.9, C["steel"], seg=6); m.cyl((vx, vz), 0.22, 0.22, h + 0.9, h + 1.0, C["steel"], seg=6)


def plinth(m, F, h=0.45, col=None):
    slab(m, F, -0.05, F.L + 0.05, 0.0, h, -0.02, 0.06, col or C["plinth"], ends=False)


def pilasters(m, F, every, y1, seed, w=0.55, d=0.14, start=None):
    n = max(1, int(round(F.L / every))); step = F.L / n
    for k in range(n + 1):
        a = k * step
        a0, a1 = max(0.0, a - w / 2), min(F.L, a + w / 2)
        slab(m, F, a0, a1, 0.45, y1, 0.0, d, tone(BRICK[int(Hh(seed, k) * 4)], seed + k, 0.05), top=dark(BRICK[0], 0.8), ends=True)


def downpipe(m, F, a, y1, d=0.12):
    p0, p1 = F.P(a, 0.1, d), F.P(a, y1, d); m.beam(p0, p1, 0.11, 0.11, C["steel"])
    m.beam(F.P(a, y1, d), F.P(a, y1, d + 0.25), 0.12, 0.12, C["steel"])


# ── 건물 ─────────────────────────────────────────────────────────────────────
def brick_shed(m, x0, x1, z0, z1, ye, pitch, along, kind, seed, specs, gable_specs=None, pil=None, pipes=True, ov=0.45):
    """붉은 벽돌 박공 건물. specs[면] = [(kind, a, y, w, h)], gable_specs[면] = 박공 세모 안의 작은 창."""
    F = faces(x0, x1, z0, z1)
    gab = ("E", "W") if along == "x" else ("N", "S")
    hw = ((z1 - z0) if along == "x" else (x1 - x0)) / 2
    yr = ye + hw * math.tan(math.radians(pitch))
    gable_specs = gable_specs or {}
    for k, f in F.items():
        cuts, fill = openings(m, f, specs.get(k, []), seed + ord(k))
        gc, gfill = openings(m, f, gable_specs.get(k, []), seed + ord(k) + 50)
        bricks(m, f, 0.0, f.L, 0.45, ye, cuts=cuts, seed=seed + ord(k))
        if k in gab: brick_gable(m, f, 0.0, f.L, ye, yr, cuts=gc, seed=seed + ord(k))
        fill(); gfill(); plinth(m, f)
        if pil and k not in gab: pilasters(m, f, pil, ye - 0.05, seed + ord(k))
        if pipes and k not in gab and kind == "metal":
            for a in (0.6, f.L - 0.6): downpipe(m, f, a, ye - 0.3)
    gable_roof(m, x0, x1, z0, z1, along, ye, pitch, kind, seed, ov=ov)
    return yr


def block_C(m):
    """C동 공연장: 큰길 쪽 긴 창고(36 × 12 m) + 북서 끝에서 남서로 꺾인 날개(11.5 × 10.5 m). 연회색 금속 지붕."""
    ye = 6.8
    sp = {"N": [("ydoor", 6.0, 0.0, 3.0, 3.5), ("ywin", 6.0, 4.6, 0.9, 1.0), ("ywin", 12.0, 4.6, 0.9, 1.0), ("steel", 17.5, 1.2, 1.8, 1.6),
                ("ywin", 17.5, 4.6, 0.9, 1.0), ("ydoor", 24.0, 0.0, 3.0, 3.5), ("ywin", 24.0, 4.6, 0.9, 1.0), ("ywin", 30.0, 4.6, 0.9, 1.0), ("gdoor", 31.5, 0.0, 2.2, 2.8)],
          "S": [("ydoor", 5.0, 0.0, 2.8, 3.3), ("gdoor", 11.0, 0.0, 2.2, 2.8), ("ywin", 11.0, 4.7, 0.9, 1.0), ("ydoor", 17.5, 0.0, 2.8, 3.3), ("ywin", 23.0, 4.7, 0.9, 1.0)],
          "E": [("gdoor", 6.0, 0.0, 2.4, 2.9)], "W": [("steel", 6.0, 1.3, 1.6, 1.5)]}
    gsp = {"E": [("ywin", 5.9, 7.6, 1.1, 1.3)], "W": [("ywin", 5.9, 7.6, 1.1, 1.3)]}
    brick_shed(m, -59.8, -24.0, 7.0, 18.8, ye, 27, "x", "metal", 11, sp, gsp, pil=4.5)
    # 날개: 용마루 Z 방향, 남서쪽 박공
    spw = {"E": [("ydoor", 3.2, 0.0, 2.8, 3.3), ("ydoor", 8.2, 0.0, 2.8, 3.3), ("ywin", 3.2, 4.7, 0.9, 1.0), ("ywin", 8.2, 4.7, 0.9, 1.0)],
           "W": [("steel", 5.0, 1.3, 1.6, 1.5)], "S": [("ydoor", 5.75, 0.0, 3.0, 3.4)]}
    gw = {"S": [("ywin", 5.75, 7.5, 1.1, 1.3)]}
    brick_shed(m, -59.9, -48.4, 18.8, 29.3, ye, 27, "z", "metal", 23, spw, gw, pil=None)
    # 굴뚝 (사진 3: 박공 옆 벽돌 굴뚝)
    F = Face((-50.4, 0, 18.6), (1, 0, 0), (0, 0, 1), 1.2)
    for k, f in faces(-50.6, -49.2, 18.2, 19.4).items(): bricks(m, f, 0, f.L, 6.0, 10.6, seed=70 + ord(k), size=(0.9, 1.4))
    m.box((-49.9, 10.6, 18.8), (1.6, 0.18, 1.4), C["plinth"])
    deck_C(m)


def rail(m, pts, h=1.1, post=1.5, col=None, mids=(0.35, 0.7)):
    col = col or C["rail"]; pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        m.beam(a + V(0, h, 0), b + V(0, h, 0), 0.07, 0.07, col)
        for t in mids: m.beam(a + V(0, h * t, 0), b + V(0, h * t, 0), 0.035, 0.035, col)
        L = np.linalg.norm(b - a); n = max(1, int(round(L / post)))
        for k in range(n): q = a + (b - a) * k / n; m.beam(q, q + V(0, h, 0), 0.06, 0.06, col)
    m.beam(pts[-1], pts[-1] + V(0, h, 0), 0.06, 0.06, col)


def deck_C(m):
    """C동 안마당 쪽 회색 철골 2층 데크 (사진 3): 날개 동쪽 벽 + 긴 창고 남쪽 벽을 따라 ㄱ자로, 바깥 기둥·난간·계단."""
    y = 3.7; W = 2.6
    segs = [((-48.4, 18.8 + W), (-48.4 + W, 29.3), "z"), ((-48.4, 18.8), (-24.6, 18.8 + W), "x")]
    for (xa, za), (xb, zb), ax in segs:
        m.box(((xa + xb) / 2, y - 0.38, (za + zb) / 2), (xb - xa, 0.38, zb - za), C["steel2"], top=C["steel"])
        # 바닥 줄무늬 (철판 이음)
        if ax == "z":
            for z in np.arange(za + 1.2, zb, 1.2): m.box(((xa + xb) / 2, y, z), (xb - xa, 0.012, 0.05), C["steeld"])
        else:
            for x in np.arange(xa + 1.2, xb, 1.2): m.box((x, y, (za + zb) / 2), (0.05, 0.012, zb - za), C["steeld"])
    # 바깥 가장자리 들보·기둥·난간
    out = [V(-48.4 + W, 0, 29.3), V(-48.4 + W, 0, 18.8 + W), V(-24.6, 0, 18.8 + W)]
    for a, b in zip(out[:-1], out[1:]):
        m.beam(a + V(0, y - 0.25, 0), b + V(0, y - 0.25, 0), 0.22, 0.5, C["steel"])
        L = np.linalg.norm(b - a); n = max(1, int(round(L / 4.2)))
        for k in range(n + 1):
            q = a + (b - a) * k / n; m.box((q[0], 0.0, q[2]), (0.24, y - 0.4, 0.24), C["steel"])
    rail(m, [p + V(0, y, 0) for p in out], h=1.1, post=1.4)
    rail(m, [V(-24.6, y, 18.8), V(-24.6, y, 18.8 + W)], h=1.1, post=1.3)
    # 계단: 날개 데크 남서쪽 끝에서 내려가요
    n = 18; run = 0.28
    for k in range(n):
        yy = y - (k + 1) * y / (n + 1); z = 29.3 + k * run
        m.box((-48.4 + W / 2 + 0.2, yy, z + run / 2), (W - 0.6, 0.08, run), C["steel"], top=C["steel2"])
    for xs in (-48.4 + 0.35, -48.4 + W - 0.15):
        m.beam(V(xs, y - 0.1, 29.3), V(xs, 0.0, 29.3 + n * run), 0.08, 0.3, C["steel2"])
        m.beam(V(xs, y + 1.0, 29.3), V(xs, 1.0, 29.3 + n * run), 0.06, 0.06, C["rail"])


def block_70(m):
    """C동과 B동 사이의 단층 부속동: 평지붕, 붉은 벽돌."""
    x0, x1, z0, z1, h = -16.4, -1.8, 8.3, 18.8, 4.6
    F = faces(x0, x1, z0, z1)
    sp = {"N": [("gdoor", 3.0, 0.0, 2.2, 2.7), ("steel", 7.5, 1.0, 2.2, 1.8), ("steel", 11.6, 1.0, 2.2, 1.8)],
          "E": [("steel", 5.2, 1.0, 2.0, 1.8)], "W": [("steel", 5.2, 1.0, 2.0, 1.8)], "S": [("ddoor", 4.0, 0.0, 1.6, 2.4)]}
    for k, f in F.items():
        cuts, fill = openings(m, f, sp.get(k, []), 70 + ord(k), lintel=C["lintel"])
        bricks(m, f, 0, f.L, 0.45, h, cuts=cuts, seed=70 + ord(k)); fill(); plinth(m, f)
    flat_roof(m, x0, x1, z0, z1, h, 71, par=0.6)
    m.box((-6.5, h + 0.05, 14.0), (2.2, 1.1, 1.2), C["ac"], top=C["ac2"])


def block_B(m):
    """B동 전시장: 쌍박공(용마루 둘, Z 방향), 큰길 쪽에 박공 둘. 짙은 유리 세로 창·유리문·노란 철문."""
    x0, x1, z0, z1, ye, pitch = -0.5, 19.7, 7.2, 35.0, 7.0, 30
    xm = (x0 + x1) / 2; hw = (xm - x0) / 2; yr = ye + hw * math.tan(math.radians(pitch))
    for i, (a0, a1) in enumerate(((x0, xm), (xm, x1))):
        F = faces(a0, a1, z0, z1)
        if i == 0:
            spN = [("dglass", 7.0, 1.2, 2.4, 6.6), ("gdoor", 2.8, 0.0, 2.2, 2.8), ("steel", 2.8, 4.3, 1.4, 1.6)]
            spS = [("ddoor", 5.0, 0.0, 2.6, 3.2)]
        else:
            spN = [("ydoor", 5.05, 0.0, 3.0, 3.6), ("ywin", 5.05, 4.7, 0.9, 1.0)]
            spS = [("steel", 5.0, 1.5, 1.8, 1.6)]
        for k in ("N", "S"):
            f = F[k]; cuts, fill = openings(m, f, spN if k == "N" else spS, 90 + i * 7 + ord(k), lintel=C["lintel"])
            bricks(m, f, 0, f.L, 0.45, ye, cuts=cuts, seed=90 + i * 7 + ord(k))
            gc, gf = openings(m, f, [("louver", f.L / 2, ye + 0.6, 0.8, 0.9)], 95 + i)
            brick_gable(m, f, 0, f.L, ye, yr, cuts=gc, seed=91 + i * 7 + ord(k)); fill(); gf(); plinth(m, f)
        gable_roof(m, a0, a1, z0, z1, "z", ye, pitch, "metal", 93 + i, ov=0.35 if i == 0 else 0.35)
    F = faces(x0, x1, z0, z1)
    for k in ("E", "W"):
        f = F[k]; sp = [("steel", a, 4.6, 1.3, 1.4) for a in np.arange(3.5, f.L - 2, 5.6)]
        cuts, fill = openings(m, f, sp, 98 + ord(k), lintel=C["lintel"])
        bricks(m, f, 0, f.L, 0.45, ye, cuts=cuts, seed=98 + ord(k)); fill(); plinth(m, f)
        pilasters(m, f, 5.6, ye - 0.05, 99 + ord(k))
        for a in (0.5, f.L - 0.5): downpipe(m, f, a, ye - 0.3)
    m.beam(V(xm, ye - 0.05, z0 - 0.3), V(xm, ye - 0.05, z1 + 0.3), 0.5, 0.25, C["steel"])       # 골 물받이
    # 유리문 위 철 차양
    F = faces(x0, xm, z0, z1)["N"]
    slab(m, F, 1.4, 4.2, 2.85, 3.0, 0.0, 1.1, C["steel"])
    # 큰길 쪽 앞 벤치·작은 화단
    m.box((xm + 2.0, 0.08, z0 - 1.0), (4.0, 0.45, 0.6), C["plinth"], top=C["bench"])


def block_A(m):
    """A동: 2층 붉은 벽돌 점포(1902), 회색 돌띠, 일식 기와 우진각 지붕 + 남동쪽 회색 2층 신관."""
    x0, x1, z0, z1, ye = 31.3, 47.0, 6.7, 35.0, 8.4
    F = faces(x0, x1, z0, z1)
    for k, f in F.items():
        sp = []
        n = max(2, int(round(f.L / 3.6))); step = f.L / n
        for i in range(n):
            a = step * (i + 0.5)
            if k == "N": sp.append(("shop" if i % 2 == 0 else "gdoor", a, 0.0 if i % 2 else 0.5, 2.4 if i % 2 == 0 else 2.0, 3.0 if i % 2 == 0 else 3.0))
            else: sp.append(("win", a, 1.1, 1.2, 1.8))
            sp.append(("win", a, 4.9, 1.2, 2.3))
        cuts, fill = openings(m, f, sp, 120 + ord(k), frame=C["white"], lintel=C["lintel"])
        bricks(m, f, 0, f.L, 0.45, ye, cuts=cuts, seed=120 + ord(k)); fill(); plinth(m, f)
        slab(m, f, -0.08, f.L + 0.08, 4.1, 4.45, 0.0, 0.12, C["stucco2"])                   # 층 사이 회색 돌띠
        slab(m, f, -0.12, f.L + 0.12, ye - 0.35, ye, 0.0, 0.2, C["stucco2"])                 # 처마 돌띠
        for a in (0.0, f.L): slab(m, f, a - 0.3, a + 0.3, 0.45, ye - 0.35, 0.0, 0.1, C["lintel"])
    hip_roof(m, x0, x1, z0, z1, ye, 27, "tile", 125, ov=0.55)
    # 회색 신관
    gx0, gx1, gz0, gz1, h = 47.0, 58.7, 12.3, 35.0, 8.2
    G = faces(gx0, gx1, gz0, gz1)
    for k, f in G.items():
        if k == "W": continue
        sp = [("dglass", f.L / 2, 4.8, min(f.L - 2.5, 7.0), 2.0)]
        if k in ("N", "E"): sp += [("gdoor", 1.8 if k == "N" else 3.0, 0.0, 2.0, 2.7), ("shop", f.L / 2 + 1.5, 0.5, min(f.L - 6, 5.0), 2.4)]
        cuts, fill = openings(m, f, sp, 140 + ord(k), D=0.3, rev=C["stucco3"])
        plaster(m, f, 0, f.L, 0.0, h, cuts=cuts, cols=[C["stucco"], C["stucco2"]], seed=140 + ord(k)); fill()
        slab(m, f, -0.1, f.L + 0.1, 3.9, 4.2, 0.0, 0.35, C["stucco2"])
        slab(m, f, -0.1, f.L + 0.1, 6.95, 7.25, 0.0, 0.3, C["stucco2"])
        if k == "N":
            slab(m, f, 3.0, f.L - 2.0, 4.6, 7.0, 0.0, 0.5, C["stucco3"])                     # 2층 돌출 창틀
            bar(m, f, 3.3, f.L - 2.3, 4.85, 6.75, 0.505, C["dglass"])
            for a in np.linspace(3.3, f.L - 2.3, 5)[1:-1]: bar(m, f, a - 0.04, a + 0.04, 4.85, 6.75, 0.51, C["frame"])
    flat_roof(m, gx0, gx1, gz0, gz1, h, 145, par=0.5, wallcol=[C["stucco2"]], brick=False)
    m.box((53.0, h + 0.05, 28.0), (2.4, 1.2, 1.4), C["ac"], top=C["ac2"])


def glass_hall(m):
    """A동과 B동 사이의 철골 유리 지붕 홀 (구름다리 남서쪽 끝이 닿아요)."""
    x0, x1, z0, z1, ye, pitch = 20.0, 31.1, 7.4, 19.0, 6.6, 22
    xs = np.linspace(x0, x1, 4); zs = np.linspace(z0, z1, 4)
    for x in xs:
        for z in (z0, z1): m.box((x, 0.0, z), (0.22, ye, 0.22), C["steel"])
    for z in zs:
        for x in (x0, x1): m.box((x, 0.0, z), (0.22, ye, 0.22), C["steel"])
    for x in (x0, x1): m.beam(V(x, ye, z0), V(x, ye, z1), 0.22, 0.3, C["steel"])
    for z in (z0, z1): m.beam(V(x0, ye, z), V(x1, ye, z), 0.22, 0.3, C["steel"])
    # 유리 벽 (아래 문 자리는 비움)
    for (a, b) in ((V(x0, 0, z0), V(x1, 0, z0)), (V(x0, 0, z1), V(x1, 0, z1))):
        L = np.linalg.norm(b - a); d = (b - a) / L
        for k in range(int(L / 1.85)):
            p, q = a + d * (k * L / int(L / 1.85)), a + d * ((k + 1) * L / int(L / 1.85))
            y0 = 2.6 if k in (2, 3) else 0.0
            m.quad(p + V(0, y0, 0), q + V(0, y0, 0), q + V(0, ye, 0), p + V(0, ye, 0), C["glass2"])
            m.beam(q, q + V(0, ye, 0), 0.06, 0.06, C["steeld"])
        m.beam(a + V(0, 2.6, 0), b + V(0, 2.6, 0), 0.06, 0.06, C["steeld"])
    hw = (x1 - x0) / 2; yr = ye + hw * math.tan(math.radians(pitch)); xc = (x0 + x1) / 2
    for sg in (-1, 1):                                                                       # 유리 박공지붕 + 서까래
        e = x0 if sg < 0 else x1
        m.quad(V(e, ye, z0), V(e, ye, z1), V(xc, yr, z1), V(xc, yr, z0), C["glass"])
        for z in np.linspace(z0, z1, 7): m.beam(V(e, ye, z), V(xc, yr, z), 0.1, 0.14, C["steel"])
    for z in (z0, z1): m.tri(V(x0, ye, z), V(x1, ye, z), V(xc, yr, z), C["glass2"])
    m.beam(V(xc, yr + 0.05, z0 - 0.2), V(xc, yr + 0.05, z1 + 0.2), 0.2, 0.18, C["steel2"])
    # 안쪽 구름다리 받침 마당 + 계단
    m.box((29.3, 4.85, 10.8), (3.0, 0.35, 6.8), C["steel2"], top=C["steel"])
    for x in (27.9, 30.7):
        for z in (8.0, 13.8): m.box((x, 0.0, z), (0.2, 4.85, 0.2), C["steel"])
    n = 17
    for k in range(n):
        yy = 5.2 - (k + 1) * 5.2 / (n + 1); z = 14.2 + k * 0.28
        m.box((29.3, yy, z), (1.6, 0.08, 0.28), C["steel"], top=C["steel2"])
    for x in (28.45, 30.15): m.beam(V(x, 6.2, 14.2), V(x, 1.0, 14.2 + n * 0.28), 0.06, 0.06, C["rail"])


def footbridge(m):
    """큰길을 건너는 회색 철골 구름다리 (사진 2). 바닥 5.2 m, 양쪽 상자 들보와 난간, 글자 없는 배너."""
    x0, x1, z0, z1, y = 27.8, 30.8, -10.0, 8.2, 5.2
    m.box(((x0 + x1) / 2, y - 0.25, (z0 + z1) / 2), (x1 - x0, 0.25, z1 - z0), C["steel2"], top=C["steel"])
    for x in (x0, x1):
        m.box((x, y - 0.65, (z0 + z1) / 2), (0.3, 0.95, z1 - z0), C["steel"], top=C["steel2"])
    for x in (x0 + 0.1, x1 - 0.1): rail(m, [V(x, y + 0.3, z0), V(x, y + 0.3, z1)], h=1.0, post=1.5)
    for x, s in ((x1 + 0.17, 1), (x0 - 0.17, -1)):                                          # 배너 (양쪽 겉면, 글자 없음)
        za, zb = -6.0, 5.0
        m.quad(V(x, y + 0.45, za), V(x, y + 0.45, zb), V(x, y + 1.25, zb), V(x, y + 1.25, za), C["banner"])
        m.quad(V(x + 0.01 * s, y + 0.55, za + 0.2), V(x + 0.01 * s, y + 0.55, za + 2.6), V(x + 0.01 * s, y + 1.15, za + 2.6), V(x + 0.01 * s, y + 1.15, za + 0.2), C["banner3"])
        m.quad(V(x + 0.01 * s, y - 0.62, -7.0), V(x + 0.01 * s, y - 0.62, 6.0), V(x + 0.01 * s, y - 0.5, 6.0), V(x + 0.01 * s, y - 0.5, -7.0), C["steeld"])
    # 북동쪽 끝: 철골 계단 받침
    m.box(((x0 + x1) / 2, y - 0.3, -11.2), (3.6, 0.3, 2.6), C["steel2"], top=C["steel"])
    for x in (x0 - 0.2, x1 + 0.2):
        for z in (-12.3, -8.4): m.box((x, 0.0, z), (0.22, y - 0.3, 0.22), C["steel"])
    n = 18
    for k in range(n):
        yy = y - (k + 1) * y / (n + 1); z = -12.5 - k * 0.28
        m.box(((x0 + x1) / 2, yy, z), (1.7, 0.08, 0.28), C["steel"], top=C["steel2"])
    for x in (28.4, 30.2):
        m.beam(V(x, y - 0.2, -12.5), V(x, 0.0, -12.5 - n * 0.28), 0.08, 0.3, C["steel2"])
        m.beam(V(x, y + 1.0, -12.5), V(x, 1.0, -12.5 - n * 0.28), 0.06, 0.06, C["rail"])
    rail(m, [V(x0 - 0.3, y, -12.5), V(x0 - 0.3, y, -9.9)], h=1.0); rail(m, [V(x1 + 0.3, y, -12.5), V(x1 + 0.3, y, -9.9)], h=1.0)


def block_D(m, rng):
    """D동 (1888 일본우선 인천지점 사무소, 국가등록문화유산): 노르스름한 타일 벽, 돌 기단, 붉은 시멘트 기와 우진각 지붕,
    큰길 쪽 박공 현관(네모 기둥 둘)과 돌계단, 2중 오르내리창(갈색 나무 틀 + 아래 쇠 장식), 앞 화단."""
    x0, x1, z0, z1, B, ye = -58.0, -40.2, -25.3, -13.1, 1.1, 7.0
    F = faces(x0, x1, z0, z1)
    ip = dict(pal=DBRICK, w=[0.25, 0.2, 0.15, 0.15, 0.15, 0.1], size=(0.6, 2.0))
    porch_a = (x1 - 43.6)                                                                 # 남쪽 면 a (현관 가운데, X ≈ -43.6)
    for k, f in F.items():
        n = {"S": 4, "N": 4, "E": 3, "W": 3}[k]; step = f.L / n
        sp = []
        for i in range(n):
            a = step * (i + 0.5)
            if k == "S" and abs((x0 + a) - (-43.6)) < 2.2: sp.append(("gdoor", a, B, 1.5, 2.9)); continue
            sp.append(("win", a, B + 1.1, 1.15, 2.6))
        cuts, fill = openings(m, f, sp, 160 + ord(k), D=0.3, rev=C["dband2"], frame=C["wframe"])
        bricks(m, f, 0, f.L, B, ye, cuts=cuts, seed=160 + ord(k), **ip); fill()
        slab(m, f, -0.12, f.L + 0.12, 0.0, B, 0.0, 0.14, C["stone"], top=C["stone2"])          # 돌 기단
        slab(m, f, -0.1, f.L + 0.1, B + 0.95, B + 1.1, 0.0, 0.1, C["dband"])                   # 창턱 띠
        slab(m, f, -0.18, f.L + 0.18, ye - 0.55, ye, 0.0, 0.28, C["dband"], top=C["dband2"])   # 처마 돌림띠
        slab(m, f, -0.1, f.L + 0.1, ye - 0.85, ye - 0.72, 0.0, 0.14, C["dband2"])
        for a in (0.0, f.L): slab(m, f, a - 0.35, a + 0.35, B, ye - 0.55, 0.0, 0.12, C["dwall3"])   # 모서리 기둥
        for i in range(n):                                                                       # 창 위 돌 띠·창 아래 쇠 장식
            a = step * (i + 0.5)
            if k == "S" and abs((x0 + a) - (-43.6)) < 2.2: continue
            slab(m, f, a - 0.75, a + 0.75, B + 3.7, B + 3.95, 0.0, 0.12, C["dband"])
            for q in np.linspace(a - 0.5, a + 0.5, 7): bar(m, f, q - 0.02, q + 0.02, B + 1.12, B + 1.62, 0.1, C["dsteel"])
            bar(m, f, a - 0.55, a + 0.55, B + 1.58, B + 1.65, 0.11, C["dsteel"]); bar(m, f, a - 0.55, a + 0.55, B + 1.34, B + 1.39, 0.11, C["dsteel"])
    hip_roof(m, x0, x1, z0, z1, ye, 31, "rtile", 165, ov=0.55)
    for (cx, cz) in ((-54.0, -19.0), (-44.5, -21.5)):                                          # 굴뚝
        for k, f in faces(cx - 0.45, cx + 0.45, cz - 0.45, cz + 0.45).items(): bricks(m, f, 0, f.L, 8.0, 11.2, seed=170 + ord(k), size=(0.6, 0.9), pal=DBRICK, w=[0.3, 0.2, 0.2, 0.1, 0.1, 0.1])
        m.box((cx, 11.2, cz), (1.15, 0.2, 1.15), C["dband"])
    # 뒤쪽 낮은 부속 (우진각)
    rx0, rx1, rz0, rz1 = -58.2, -46.1, -29.3, -25.3
    for k, f in faces(rx0, rx1, rz0, rz1).items():
        if k == "S": continue
        sp = [("win", a, B + 0.9, 1.0, 1.9) for a in ((f.L / 2,) if f.L < 6 else (f.L * 0.25, f.L * 0.75))]
        cuts, fill = openings(m, f, sp, 175 + ord(k), D=0.25, rev=C["dband2"], frame=C["wframe"])
        bricks(m, f, 0, f.L, B, 5.4, cuts=cuts, seed=175 + ord(k), **ip); fill()
        slab(m, f, -0.1, f.L + 0.1, 0.0, B, 0.0, 0.12, C["stone"], top=C["stone2"])
        slab(m, f, -0.12, f.L + 0.12, 5.0, 5.4, 0.0, 0.22, C["dband"])
    hip_roof(m, rx0, rx1, rz0, rz1 + 0.6, 5.4, 30, "rtile", 176, ov=0.45)
    # 박공 현관: 남쪽(큰길 쪽)으로 2.8 m, 네모 회색 기둥 둘 + 벽 쪽 기둥 둘, 박공 지붕, 돌계단
    px0, px1, pz0, pz1 = -45.6, -41.6, z1, z1 + 2.8
    m.box(((px0 + px1) / 2, 0.0, (pz0 + pz1) / 2), (px1 - px0, B, pz1 - pz0), C["stone"], top=C["stone2"])
    for x in (px0 + 0.3, px1 - 0.3):
        for z in (pz0 + 0.25, pz1 - 0.3):
            m.box((x, B, z), (0.48, 3.5, 0.48), C["stucco2"], top=C["stucco"])
            m.box((x, B, z), (0.62, 0.3, 0.62), C["stone2"]); m.box((x, B + 3.2, z), (0.6, 0.3, 0.6), C["stucco"])
    m.box(((px0 + px1) / 2, B + 3.5, (pz0 + pz1) / 2), (px1 - px0 + 0.3, 0.45, pz1 - pz0 + 0.3), C["stucco2"])
    yp = B + 3.95; ra = math.radians(28); hwp = (px1 - px0) / 2 + 0.35
    gable_roof(m, px0 - 0.0, px1, pz0 - 0.6, pz1 + 0.1, "z", yp, 28, "rtile", 178, ov=0.3, ovv=0.15, th=0.16)
    Fp = Face((px0, 0, pz1 + 0.1), (1, 0, 0), (0, 0, 1), px1 - px0)
    Mesh.tri(m, Fp.P(0, yp, 0), Fp.P(px1 - px0, yp, 0), Fp.P((px1 - px0) / 2, yp + (px1 - px0) / 2 * math.tan(ra), 0), C["dwall3"])
    for s in (0, 1):                                                                         # 박공 테두리
        a0_, a1_ = (0, (px1 - px0) / 2) if s == 0 else ((px1 - px0) / 2, px1 - px0)
        y0_, y1_ = (yp, yp + (px1 - px0) / 2 * math.tan(ra)) if s == 0 else (yp + (px1 - px0) / 2 * math.tan(ra), yp)
        m.beam(Fp.P(a0_, y0_, 0.08), Fp.P(a1_, y1_, 0.08), 0.18, 0.18, C["stucco"])
    m.beam(Fp.P(0, yp, 0.08), Fp.P(px1 - px0, yp, 0.08), 0.2, 0.2, C["stucco"])
    for k in range(5):                                                                         # 돌계단 (현관 앞)
        h = B - k * B / 5
        m.box(((px0 + px1) / 2, 0.0, pz1 + 0.17 + k * 0.32), (px1 - px0 - 0.2, h, 0.34), C["stone2"], top=C["stone"])
    for x in (px0 + 0.15, px1 - 0.15):
        m.beam(V(x, B + 0.95, pz1), V(x, 0.95, pz1 + 1.6), 0.05, 0.05, C["dsteel"])
        m.box((x, 0.0, pz1 + 1.6), (0.06, 0.95, 0.06), C["dsteel"])
    # 앞 화단: 붉은 벽돌 옹벽 + 떨기나무
    for (bx0, bx1) in ((x0 + 0.5, px0 - 0.3), (px1 + 0.3, x1 - 0.2)):
        z0b, z1b = z1 + 0.3, z1 + 2.4
        for k, f in faces(bx0, bx1, z0b, z1b).items(): bricks(m, f, 0, f.L, 0.0, 0.75, seed=185 + ord(k), size=(0.375, 1.0))
        m.box(((bx0 + bx1) / 2, 0.75, (z0b + z1b) / 2), (bx1 - bx0, 0.1, z1b - z0b), C["stone2"], top=C["soil"])
        for x in np.arange(bx0 + 0.7, bx1 - 0.3, 1.25):
            blob(m, x + rng.uniform(-0.2, 0.2), 1.3, (z0b + z1b) / 2 + rng.uniform(-0.3, 0.3), rng.uniform(0.55, 0.75), [C["shrub"], C["shrub2"]][int(rng.uniform() < 0.5)], seg=7)
    for x in (x0 + 2.0, x1 - 2.0): tree_round(m, x, z1 + 1.4, rng, 5.2, y0=0.8)


def clock_tower(m, x, z):
    """북서 입구 시계탑: 돌 받침 + 짙은 네모 기둥 + 네 면 시계(글자 없이 바늘만) + 뾰족 지붕."""
    m.box((x, 0.0, z), (1.3, 1.0, 1.3), C["stone"], top=C["stone2"])
    m.box((x, 1.0, z), (0.85, 4.3, 0.85), C["clock"])
    for k in range(4):                                                                         # 세로 홈
        a = k * math.pi / 2; dx, dz = math.cos(a), math.sin(a)
        m.box((x + dx * 0.43, 1.4, z + dz * 0.43), (0.08 if abs(dz) > 0.5 else 0.02, 3.5, 0.02 if abs(dz) > 0.5 else 0.08), C["bronze"])
    m.box((x, 5.3, z), (1.25, 1.25, 1.25), C["clock"], top=C["bronze"])
    for k in range(4):
        a = k * math.pi / 2; nx, nz = math.cos(a), math.sin(a); tx, tz = -nz, nx
        c = V(x + nx * 0.64, 5.92, z + nz * 0.64); ang = np.linspace(0, 2 * math.pi, 17)
        for i in range(16):
            p = c + V(tx, 0, tz) * 0.48 * math.cos(ang[i]) + UP * 0.48 * math.sin(ang[i])
            q = c + V(tx, 0, tz) * 0.48 * math.cos(ang[i + 1]) + UP * 0.48 * math.sin(ang[i + 1])
            m.tri(c, p, q, C["clockface"])
        c2 = c + V(nx, 0, nz) * 0.02
        m.beam(c2, c2 + UP * 0.36, 0.04, 0.02, C["hand"]); m.beam(c2, c2 + V(tx, 0, tz) * 0.26 + UP * 0.1, 0.05, 0.02, C["hand"])
    for i in range(4):
        a, b = [V(x - 0.7, 6.55, z - 0.7), V(x + 0.7, 6.55, z - 0.7), V(x + 0.7, 6.55, z + 0.7), V(x - 0.7, 6.55, z + 0.7)][i], [V(x + 0.7, 6.55, z - 0.7), V(x + 0.7, 6.55, z + 0.7), V(x - 0.7, 6.55, z + 0.7), V(x - 0.7, 6.55, z - 0.7)][i]
        m.tri(a, b, V(x, 7.3, z), C["bronze"])
    m.cyl((x, z), 0.05, 0.02, 7.3, 7.8, C["bronze"], seg=6)


def block_flatbrick(m, x0, x1, z0, z1, h, floors, seed, front="S", stair=None, ac=2):
    """벽돌 평지붕 신관 (3~4층): 층마다 창, 층 사이 줄눈 띠, 옥상 실외기."""
    F = faces(x0, x1, z0, z1); fh = h / floors
    for k, f in F.items():
        n = max(1, int(f.L / (3.4 if lane_side(f) else 4.2))); step = f.L / n; sp = []
        for fl in range(floors):
            for i in range(n):
                a = step * (i + 0.5)
                if k == front and fl == 0 and i == n // 2: sp.append(("gdoor", a, 0.0, 2.2, 2.8)); continue
                sp.append(("steel" if fl else "win", a, fl * fh + 1.0, 1.5 if fl else 1.4, 1.7))
        if stair and k == stair[0]: sp = [s for s in sp if not (stair[1] - 0.5 < s[1] < stair[2] + 0.5)]
        cuts, fill = openings(m, f, sp, seed + ord(k), lintel=C["lintel"])
        bricks(m, f, 0, f.L, 0.45, h, cuts=cuts, seed=seed + ord(k)); fill(); plinth(m, f)
        for fl in range(1, floors): slab(m, f, -0.05, f.L + 0.05, fl * fh - 0.15, fl * fh + 0.05, 0.0, 0.06, C["plinth"])
    flat_roof(m, x0, x1, z0, z1, h, seed + 3, par=0.8)
    rng = np.random.default_rng(seed)
    for i in range(ac):
        cx, cz = rng.uniform(x0 + 2, x1 - 2), rng.uniform(z0 + 2, z1 - 2)
        m.box((cx, h + 0.05, cz), (1.8, 1.1, 1.0), C["ac"], top=C["ac2"])
        m.cyl((cx, cz), 0.35, 0.35, h + 1.15, h + 1.17, C["steeld"], seg=10)
    if stair:                                                                                  # 철골 유리 계단실 (큰길 쪽)
        k, a0, a1 = stair; f = F[k]; dep = 2.0
        for a in np.linspace(a0, a1, 4):
            m.beam(f.P(a, 0.0, dep), f.P(a, h + 0.6, dep), 0.22, 0.22, C["steel"])
            m.beam(f.P(a, 0.0, 0.1), f.P(a, h + 0.6, 0.1), 0.16, 0.16, C["steel"])
        for y in np.arange(0, h + 0.7, fh):
            m.beam(f.P(a0, y, dep), f.P(a1, y, dep), 0.2, 0.22, C["steel"])
            for a in (a0, a1): m.beam(f.P(a, y, 0.1), f.P(a, y, dep), 0.16, 0.2, C["steel"])
        bar(m, f, a0, a1, 0.0, h + 0.6, dep - 0.05, C["glass2"])
        for a in (a0, a1): m.quad(f.P(a, 0, 0.05), f.P(a, 0, dep - 0.05), f.P(a, h + 0.6, dep - 0.05), f.P(a, h + 0.6, 0.05), C["glass"])
        m.quad(f.P(a0, h + 0.6, 0.05), f.P(a1, h + 0.6, 0.05), f.P(a1, h + 0.6, dep), f.P(a0, h + 0.6, dep), C["steel2"])
        for y in np.arange(fh * 0.5, h, fh):                                                  # 계단참 (유리 너머로 보여요)
            m.quad(f.P(a0 + 0.2, y, 0.3), f.P(a1 - 0.2, y, 0.3), f.P(a1 - 0.2, y, dep - 0.3), f.P(a0 + 0.2, y, dep - 0.3), C["conc"])
        bricks(m, f, a0, a1, 0.45, h, seed=seed + 77)


def block_74(m):
    """H동 옆 유리 라운지: 2층 평지붕, 큰길 쪽 전면 유리(짙은 틀), 나머지는 벽돌."""
    x0, x1, z0, z1, h = 31.7, 44.05, -19.0, -7.5, 8.0
    F = faces(x0, x1, z0, z1)
    for k, f in F.items():
        if k == "S":
            for y0, y1 in ((0.0, 3.9), (4.2, 7.6)):
                bar(m, f, 0.3, f.L - 0.3, y0, y1, -0.15, C["glass2"])
                for a in np.linspace(0.3, f.L - 0.3, 7): m.beam(f.P(a, y0, -0.1), f.P(a, y1, -0.1), 0.1, 0.1, C["frame"])
                for y in (y0, y1, (y0 + y1) / 2 + 0.6): m.beam(f.P(0.3, y, -0.1), f.P(f.L - 0.3, y, -0.1), 0.1, 0.1, C["frame"])
            slab(m, f, 0.0, f.L, 3.9, 4.2, -0.2, 0.25, C["frame"])
            slab(m, f, 0.0, f.L, 7.6, h, -0.2, 0.2, C["frame"])
            for a in (0.0, f.L): slab(m, f, a - 0.15, a + 0.15, 0.0, h, -0.2, 0.15, C["frame"])
            # 유리 너머 책장 (사진의 노란 그림 대신 노란 책장 몇 칸)
            for a in np.arange(1.5, f.L - 1.0, 2.6): bar(m, f, a, a + 1.6, 0.3, 2.6, -1.2, C["yellow2"])
            continue
        sp = [("steel", a, 4.6, 1.4, 1.6) for a in np.arange(2.0, f.L - 1.0, 3.5)]
        cuts, fill = openings(m, f, sp, 200 + ord(k), lintel=C["lintel"])
        bricks(m, f, 0, f.L, 0.45, h, cuts=cuts, seed=200 + ord(k)); fill(); plinth(m, f)
    flat_roof(m, x0, x1, z0, z1, h, 205, par=0.5)


def block_H(m):
    """H동 (1943 점포 주택): 2층, 큰길 쪽 박공, 왼쪽 낮은 칸 2층에 흰 난간 발코니, 짙은 기와, 벽돌 버팀벽."""
    x0, xm, x1, z0, z1 = 45.1, 50.4, 59.0, -28.0, -8.7
    # 큰 칸 (박공이 큰길 쪽)
    sp = {"S": [("gdoor", 4.3, 0.0, 1.9, 2.7), ("win", 1.6, 1.0, 1.3, 1.7), ("win", 7.0, 1.0, 1.3, 1.7), ("win", 2.4, 4.4, 1.2, 1.7), ("win", 6.2, 4.4, 1.2, 1.7)],
          "E": [("win", a, y, 1.2, 1.6) for a in (3.0, 8.0, 13.0, 17.0) for y in (1.0, 4.4)],
          "N": [("win", 4.3, 4.4, 1.2, 1.6), ("ddoor", 4.3, 0.0, 1.3, 2.3)]}
    gs = {"S": [("win", 4.3, 7.75, 0.8, 0.9)]}
    brick_shed(m, xm, x1, z0, z1, 7.1, 33, "z", "tile", 220, {k: v for k, v in sp.items()}, gs, pipes=False, ov=0.5)
    F = faces(xm, x1, z0, z1)
    for a in np.arange(2.0, F["E"].L, 4.5): slab(m, F["E"], a - 0.3, a + 0.3, 0.45, 6.9, 0.0, 0.35, BRICK[5])     # 벽돌 버팀벽
    slab(m, F["S"], -0.05, F["S"].L + 0.05, 3.45, 3.65, 0.0, 0.08, C["plinth"])
    # 낮은 칸 + 발코니
    sp2 = {"S": [("shop", 2.65, 0.4, 3.6, 2.4), ("gdoor", 2.65, 3.6, 1.6, 2.3)], "W": [("win", a, y, 1.2, 1.6) for a in (3.0, 8.0, 13.0, 17.0) for y in (1.0, 4.2)],
           "N": [("win", 2.65, 4.2, 1.2, 1.6)]}
    brick_shed(m, x0, xm, z0, z1, 6.5, 30, "z", "tile", 230, sp2, {}, pipes=False, ov=0.45)
    F2 = faces(x0, xm, z0, z1)["S"]
    m.box(((x0 + xm) / 2, 3.35, z1 + 0.6), (xm - x0 + 0.2, 0.22, 1.25), C["white"])          # 발코니 바닥
    for a in np.arange(0.15, F2.L, 0.2):                                                     # 흰 난간 동자
        p = F2.P(a, 3.57, 1.1); m.cyl((p[0], p[2]), 0.05, 0.05, 3.57, 4.4, C["white"], seg=6, cap=False)
    m.beam(F2.P(-0.1, 4.45, 1.12), F2.P(F2.L + 0.1, 4.45, 1.12), 0.14, 0.12, C["white"])
    for a in (-0.05, F2.L + 0.05): m.beam(F2.P(a, 4.45, 1.12), F2.P(a, 4.45, 0.0), 0.12, 0.12, C["white"])
    for a in (0.1, F2.L - 0.1): m.box((F2.P(a, 0, 1.1)[0], 0.0, F2.P(a, 0, 1.1)[2]), (0.18, 3.35, 0.18), C["white"])


def block_small_sheds(m):
    """북동쪽 줄 안쪽의 창고들: F동(2층 박공), E동(ㄱ자 박공), G동(단층 박공), 작은 창고."""
    # F동 (way 472877371): 좁고 긴 2층, 큰길 쪽 박공
    spF = {"S": [("ddoor", 4.5, 0.0, 2.2, 3.0), ("steel", 2.0, 4.2, 1.1, 1.5), ("steel", 7.0, 4.2, 1.1, 1.5)],
           "E": [("steel", a, y, 1.1, 1.4) for a in np.arange(2.5, 25, 4.2) for y in (1.2, 4.3)],
           "W": [("steel", a, y, 1.1, 1.4) for a in np.arange(2.5, 25, 4.2) for y in (1.2, 4.3)]}
    brick_shed(m, 0.3, 9.3, -34.0, -8.6, 7.2, 32, "z", "tile", 240, spF, {"S": [("louver", 4.5, 7.9, 0.9, 0.9)]}, pil=None)
    # E동 (472877372)
    spE = {"S": [("ydoor", 5.0, 0.0, 2.6, 3.0), ("steel", 10.0, 1.3, 1.6, 1.4), ("ydoor", 15.0, 0.0, 2.6, 3.0)],
           "N": [("steel", a, 2.8, 1.4, 1.3) for a in (4.0, 10.0, 16.0)], "E": [("ddoor", 3.75, 0.0, 1.6, 2.4)]}
    brick_shed(m, 9.7, 29.85, -34.7, -27.2, 5.9, 28, "x", "tile", 250, spE, {"E": [("louver", 3.75, 6.5, 0.8, 0.7)], "W": [("louver", 3.75, 6.5, 0.8, 0.7)]}, pil=5.0)
    x0, x1, z0, z1, h = 9.7, 20.65, -27.2, -23.0, 3.8
    for k, f in faces(x0, x1, z0, z1).items():
        if k == "N": continue
        sp = [("gdoor", 3.0, 0.0, 1.8, 2.6), ("steel", 7.5, 1.0, 2.0, 1.4)] if k == "S" else []
        cuts, fill = openings(m, f, sp, 255 + ord(k), lintel=C["lintel"])
        bricks(m, f, 0, f.L, 0.45, h, cuts=cuts, seed=255 + ord(k)); fill(); plinth(m, f)
    flat_roof(m, x0, x1, z0, z1, h, 256, par=0.45)
    # G동 (472877373): 단층, 큰길 쪽 긴 벽
    spG = {"S": [("ddoor", 3.6, 0.0, 2.4, 3.0), ("steel", 7.6, 1.4, 1.6, 1.4), ("ddoor", 11.6, 0.0, 2.4, 3.0)],
           "N": [("steel", a, 1.6, 1.4, 1.3) for a in (3.8, 7.6, 11.4)], "E": [("steel", 4.6, 1.4, 1.4, 1.4)], "W": [("gdoor", 4.6, 0.0, 1.8, 2.6)]}
    brick_shed(m, 12.25, 27.45, -17.3, -8.0, 4.9, 27, "x", "tile", 260, spG, {"E": [("louver", 4.65, 5.5, 0.8, 0.7)], "W": [("louver", 4.65, 5.5, 0.8, 0.7)]}, pil=3.8)
    # 작은 창고 (472877379)
    spS = {"S": [("ddoor", 4.0, 0.0, 1.8, 2.4)], "E": [("steel", 4.5, 1.2, 1.2, 1.2)]}
    brick_shed(m, -9.0, -0.8, -33.1, -24.0, 4.0, 25, "x", "metal", 270, spS, {}, pipes=False, ov=0.35)


# ── 큰길: 땅·잔디·나무·소품 ──────────────────────────────────────────────────
BUILDINGS = [(-59.8, -24.0, 7.0, 18.8), (-59.9, -48.4, 18.8, 29.3), (-16.4, -1.8, 8.3, 18.8), (-0.5, 19.7, 7.2, 35.0),
             (31.3, 47.0, 6.7, 35.0), (47.0, 58.7, 12.3, 35.0), (-58.0, -40.2, -25.3, -13.1), (-58.2, -46.1, -29.3, -25.3),
             (-36.3, -18.3, -33.1, -7.8), (-17.3, -3.1, -18.3, -10.1), (-17.4, -9.75, -33.1, -18.3), (-9.0, -0.8, -33.1, -24.0),
             (0.3, 9.3, -34.0, -8.6), (9.7, 29.85, -34.7, -27.2), (9.7, 20.65, -27.2, -23.0), (12.25, 27.45, -17.3, -8.0),
             (31.7, 44.05, -19.0, -7.5), (45.1, 59.0, -28.0, -8.7)]
GX, GZ = 65.0, 38.6           # 땅판 반 크기 (단지 경계 ±62.5, ±36 + 가장자리)
LANE = (-7.8, 7.0)            # 큰길 (건물 앞면 사이)
TURF = (-38.0, 24.0, -3.6, 2.8)
DECK = (-48.4, -24.0, 18.8, 34.5)


def inside_bldg(x, z, pad=0.0):
    return any(b[0] - pad <= x <= b[1] + pad and b[2] - pad <= z <= b[3] + pad for b in BUILDINGS)


def ground(m):
    """얇은 땅판: 큰길 화강석 포장(엇갈린 판석), 뒷마당 콘크리트, C동 안마당 목재 데크, 가장자리는 지도 높이로 낮아져요."""
    def edge_y(x, z):
        ex = max(0.0, (abs(x) - 62.5) / (GX - 62.5)); ez = max(0.0, (abs(z) - 36.0) / (GZ - 36.0))
        return 0.03 - 0.33 * min(1.0, max(ex, ez)) ** 1.3
    step = 3.25
    xs = np.arange(-GX, GX + 1e-6, step); zs = np.arange(-GZ, GZ + 1e-6, (2 * GZ) / round(2 * GZ / step))
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            xa, xb, za, zb = xs[i], xs[i + 1], zs[j], zs[j + 1]
            if all(inside_bldg(x, z) for x in (xa, xb) for z in (za, zb)): continue
            xc, zc = (xa + xb) / 2, (za + zb) / 2
            if LANE[0] + 0.2 < za and zb < LANE[1] - 0.2 and -62 < xa and xb < 62: continue      # 큰길은 판석으로 따로
            if DECK[0] < xa and xb < DECK[1] and DECK[2] < za and zb < DECK[3]: continue
            t = max(0.0, max((abs(xc) - 62.5) / 2.5, (abs(zc) - 36.0) / 2.6))
            cf = lambda x, z: mix(mix(C["conc"], C["conc2"], 0.6 * _soft(x, z, 0.8)), C["asph"], min(1, max(0.0, max((abs(x) - 62.5) / 2.5, (abs(z) - 36.0) / 2.6))) * 0.6)
            i0 = len(m.p); m.p += [V(xa, edge_y(xa, za), za), V(xb, edge_y(xb, za), za), V(xb, edge_y(xb, zb), zb), V(xa, edge_y(xa, zb), zb)]
            m.c += [cf(xa, za), cf(xb, za), cf(xb, zb), cf(xa, zb)]; m.i += [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3]
    # 큰길 판석: X 방향 1.8 m × Z 방향 0.9 m, 줄마다 엇갈림
    z_edges = np.linspace(LANE[0], LANE[1], 9)
    for j in range(len(z_edges) - 1):
        za, zb = z_edges[j], z_edges[j + 1]; zc = (za + zb) / 2
        off = (j % 2) * 0.9
        xe = sorted(set([-62.5, 62.5] + [x for x in np.arange(-62.5 - off * 1.3, 62.6, 2.4) if -62.5 < x < 62.5]))
        for i in range(len(xe) - 1):
            xa, xb = xe[i], xe[i + 1]; xc = (xa + xb) / 2
            if TURF[0] < xc < TURF[1] and TURF[2] - 0.2 < zc < TURF[3] + 0.2: continue
            base = mix(C["pave"], C["pave2"] if Hh(i, j, 5) < 0.5 else C["pave3"], 0.5)
            if j in (0, len(z_edges) - 2): base = C["paveline"]                                # 건물 앞 배수 줄
            Mesh.quad(m, V(xa, 0.06, za), V(xb, 0.06, za), V(xb, 0.06, zb), V(xa, 0.06, zb), tone(base, i * 7 + j, 0.015))
    # 노란 점자 안내 띠
    m.quad(V(-62.0, 0.082, 5.0), V(62.0, 0.082, 5.0), V(62.0, 0.082, 5.3), V(-62.0, 0.082, 5.3), C["yline"])   # 판석과 겹쳐 깜빡이지 않게 2 cm 위
    # 목재 데크 (C동 안마당, 사진 3)
    for k, x in enumerate(np.arange(DECK[0], DECK[1] - 1e-6, 0.55)):
        xb = min(x + 0.55, DECK[1]); col = [C["deck"], C["deck2"], C["deck3"]][int(Hh(k, 3) * 3)]
        m.quad(V(x, 0.1, DECK[2] + 2.6 if x < -45.8 else DECK[2]), V(xb, 0.1, DECK[2] + 2.6 if x < -45.8 else DECK[2]), V(xb, 0.1, DECK[3]), V(x, 0.1, DECK[3]), tone(col, k, 0.04))
    for k, f in faces(*DECK).items():
        if k in ("N", "W"): continue
        m.quad(f.P(0, 0.0, 0), f.P(f.L, 0.0, 0), f.P(f.L, 0.1, 0), f.P(0, 0.1, 0), C["deck2"])
    # 인조잔디 띠 + 경계석
    x0, x1, z0, z1 = TURF
    for k, x in enumerate(np.arange(x0, x1 - 1e-6, 2.0)):
        m.quad(V(x, 0.13, z0), V(x + 2.0, 0.13, z0), V(x + 2.0, 0.13, z1), V(x, 0.13, z1), C["turf"] if k % 2 else C["turf2"])
    for k, f in faces(x0, x1, z0, z1).items():
        slab(m, f, -0.2, f.L + 0.2, 0.0, 0.16, -0.05, 0.2, C["curb"])


def ginkgo(m, x, z, h, seed, y0=0.06):
    """은행나무: 곧은 줄기(아래 2.5 m 쯤은 줄기만 보여요) 위에 폭보다 2.5~3배 높은 좁은 기둥·원뿔꼴 수관.
    아래 큰 잎 덩이 + 위로 가늘어지는 꼭대기 덩이 + 옆으로 살짝 삐져나온 작은 덩이 하나로 실루엣을 들쭉날쭉하게.
    잎은 대개 초록, 몇 그루는 연한 노란 초록(사진 1: 늦가을 중앙길)."""
    g = np.random.default_rng(seed)
    s = h / 9.5
    _trunk(m, (x, y0 - 0.1, z), (x, y0 + h * 0.9, z), 0.2 * s, 0.06, C["bark"])
    base = GINKGO_L if g.uniform() < 0.3 else GINKGO
    c1, c2 = base[int(g.uniform(0, len(base)))], base[int(g.uniform(0, len(base)))]
    und = lambda c: mix(shade_(c, 0.22), hexcol("#5a6b34"), 0.15)
    w = s * g.uniform(1.2, 1.4)                                                                   # 수관 반폭
    leaf_clump(m, (x, y0 + h * 0.52, z), (w, s * 2.45, w * g.uniform(0.88, 1.0)), g.uniform(0, 6), c1, under=und(c1), seed=seed * 11, n=9, k=7)
    dx, dz = g.uniform(-0.15, 0.15) * s, g.uniform(-0.15, 0.15) * s
    leaf_clump(m, (x + dx, y0 + h * 0.8, z + dz), (w * 0.66, s * 1.9, w * 0.6), g.uniform(0, 6), c2, under=und(c2), seed=seed * 11 + 1, n=8, k=6)
    a = g.uniform(0, 2 * math.pi); off = w * 0.75
    leaf_clump(m, (x + math.cos(a) * off, y0 + h * g.uniform(0.42, 0.62), z + math.sin(a) * off), (w * 0.55, s * 0.95, w * 0.5), a, c2,
               under=und(c2), seed=seed * 11 + 2, n=6, k=4)


def tree_round(m, x, z, rng, h, y0=0.06):
    sd = int(rng.uniform(0, 1e6))
    _trunk(m, (x, y0 - 0.1, z), (x, y0 + h * 0.6, z), 0.16, 0.08, C["bark"])
    col = hexcol("#4f8a3f")
    leaf_clump(m, (x, y0 + h * 0.72, z), (1.5, 1.25, 1.5), 0.3, col, under=shade_(col, 0.32), seed=sd, n=12, k=7)


def banner_pole(m, x, z, face, seed):
    """주황 배너 기둥 (사진 1): 둥근 주황 기둥, 팔 두 개, 글자 없는 세로 배너(파랑·흰색)."""
    m.cyl((x, z), 0.14, 0.11, 0.06, 6.2, C["orange"], seg=10)
    m.cyl((x, z), 0.18, 0.18, 0.06, 0.25, C["orange"], seg=10)
    m.cyl((x, z), 0.13, 0.02, 6.2, 6.45, C["orange"], seg=10)
    for y in (5.8, 3.3): m.beam(V(x, y, z), V(x, y, z + face * 1.05), 0.06, 0.06, C["orange"])
    c1 = C["banner"] if Hh(seed, 2) < 0.6 else C["banner3"]
    m.quad(V(x, 3.3, z + face * 0.15), V(x, 3.3, z + face * 1.05), V(x, 5.8, z + face * 1.05), V(x, 5.8, z + face * 0.15), c1)
    m.quad(V(x + 0.01, 3.6, z + face * 0.25), V(x + 0.01, 3.6, z + face * 0.95), V(x + 0.01, 4.3, z + face * 0.95), V(x + 0.01, 4.3, z + face * 0.25), C["banner2"])


def lamp(m, x, z):
    """검은 쌍등 가로등 (사진 5)."""
    m.cyl((x, z), 0.16, 0.08, 0.06, 4.6, C["lamp"], seg=5, cap=False)
    m.beam(V(x - 0.55, 4.5, z), V(x + 0.55, 4.5, z), 0.06, 0.06, C["lamp"])
    for s in (-1, 1):
        cx = x + s * 0.55
        m.cyl((cx, z), 0.13, 0.17, 4.0, 4.25, C["lampglass"], seg=6, cap=False)
        m.cyl((cx, z), 0.2, 0.04, 4.25, 4.45, C["lamp"], seg=6)


def planter(m, x, z, rng, yaw=0.0):
    m.box((x, 0.06, z), (1.5, 0.62, 0.7), C["planter"], yaw=yaw, top=C["soil"])
    m.box((x, 0.06, z), (1.6, 0.1, 0.8), C["planter2"], yaw=yaw)
    for k in range(2):
        u = -0.33 + k * 0.66; px, pz = x + u * math.cos(yaw), z - u * math.sin(yaw)
        col = [C["flower"], C["flower2"], C["flower3"]][int(rng.uniform(0, 3))]
        leaf_clump(m, (px, 0.78, pz), (0.42, 0.24, 0.34), yaw, col, under=shade_(col, 0.35), seed=int(rng.uniform(0, 1e6)), n=6, k=4)


def bollard(m, x, z):
    m.cyl((x, z), 0.24, 0.22, 0.06, 0.35, C["stone2"], seg=8, cap=False)
    m.cyl((x, z), 0.22, 0.02, 0.35, 0.58, C["stone2"], seg=8)


def bench(m, x, z, yaw=0.0):
    m.box((x, 0.06, z), (1.8, 0.4, 0.5), C["stone"], yaw=yaw, top=C["bench"])


def street(m, rng):
    # 은행나무 두 줄 (잔디 띠 양옆) + 남동·북서 입구 쪽 나무
    zt = (TURF[2] - 1.0, TURF[3] + 1.0)
    xs = np.arange(-37.0, 24.0, 7.4)
    for side, z in enumerate(zt):
        for k, x in enumerate(xs):
            ginkgo(m, x + (side * 2.0 - 1.0) * 0.6, z, 9.0 + 1.5 * Hh(k, side, 3), 300 + side * 40 + k)
            m.box((x + (side * 2.0 - 1.0) * 0.6, 0.06, z), (1.3, 0.05, 1.3), C["dsteel"], top=C["soil"])
    for (x, z, h) in ((38.5, -5.6, 10.5), (52.5, -5.8, 9.5), (-47.0, 5.2, 9.0), (36.0, 5.4, 9.5)):
        ginkgo(m, x, z, h, int(abs(x * 10 + z)) + 1000); m.box((x, 0.06, z), (1.3, 0.05, 1.3), C["dsteel"], top=C["soil"])
    # 주황 배너 기둥 (나무 사이)
    for side, z in enumerate(zt):
        for k, x in enumerate(xs[:-1]):
            if (k + side) % 2: continue
            banner_pole(m, x + 3.7, z, -1 if side == 0 else 1, k + side * 10)
    # 가로등
    for (x, z) in ((-60.0, -6.6), (-60.0, 5.8), (-42.0, 6.0), (-20.0, -6.8), (0.5, 6.0), (24.5, -6.8), (44.0, 6.0), (60.0, -6.8), (60.0, 5.8)):
        lamp(m, x, z)
    # 시계탑 (북서 입구, D동 앞)
    clock_tower(m, -52.5, -9.6)
    # 화분 줄 (두 입구, 사진 2·5) + 볼라드
    for x in (-56.0, -51.0):
        for z in (-4.0, 0.0, 4.0): planter(m, x, z, rng)
    for z in (-5.5, -2.0, 2.0, 5.5): bollard(m, -61.6, z)
    for (x, z) in ((51.0, -5.2), (51.0, -2.0), (55.5, 4.6), (58.0, 4.6), (47.5, 5.0)): planter(m, x, z, rng)
    for z in (-5.5, -2.0, 1.5, 5.0): bollard(m, 61.6, z)
    # 잔디 띠 둘레 벤치
    for x in (-30.0, -14.0, 6.0, 18.0): bench(m, x, TURF[3] + 2.1); bench(m, x - 4, TURF[2] - 2.1)


SUN = np.array([-90.0, 130.0, 95.0]) / np.linalg.norm([-90.0, 130.0, 95.0])   # landmarks-3d.js 의 SUN_DIRECTION 과 같은 값


def save_sunward(m, path, name):
    """make_incheon_station.py 와 같은 방법: 굽기 뒤 삼각형 감은 방향을 해 쪽으로 맞춰 넓은 면의 그림자 빗금을 막아요."""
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


def people(m):
    """큰길을 걷는 사람 몇 명 (지도 방향 좌표로 바로 그려요)."""
    spots = [(-44.0, -2.0, 0.2, 2), (-8.0, -5.2, 0.1, 2)]
    shirts = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703", "#457b9d", "#c8553d", "#588157", "#9d4edd"]
    pants = ["#2e3440", "#3a3f4b", "#2f3a45", "#4a4e69", "#2b2d42", "#264653"]
    for k, (X, Z, yaw, pose) in enumerate(spots):
        x, z = to_world(X, Z); y = 0.06 if not (DECK[0] < X < DECK[1] and DECK[2] < Z < DECK[3]) else 0.1
        standing_person(m, x, y, z, yaw - PHI, hexcol(shirts[k]), hexcol(pants[k % len(pants)]), skin=SKIN[k % 3], hair=HAIR[k % 4],
                        pose=pose, style=("short", "long", "pony", "short", "bun", "long")[k % 6], bag=hexcol("#7a5b3e") if k in (1, 6) else None)
    for k, (X, Z) in enumerate(()):
        x, z = to_world(X, Z)
        seated_person(m, x, 0.46, z, -math.pi / 2 - PHI, hexcol(shirts[k + 3]), hexcol(pants[k]), skin=SKIN[k], hair=HAIR[k])


def build():
    m = GMesh(); rng = np.random.default_rng(2009)
    block_C(m); block_70(m); block_B(m); block_A(m); glass_hall(m); footbridge(m)
    block_D(m, rng)
    block_flatbrick(m, -36.3, -18.3, -33.1, -7.8, 14.4, 4, 280, front="S", ac=3)
    block_flatbrick(m, -17.3, -3.1, -18.3, -10.1, 11.0, 3, 290, front="S", stair=("S", 4.0, 10.5), ac=1)
    block_flatbrick(m, -17.4, -9.75, -33.1, -18.3, 11.0, 3, 295, front="W", ac=1)
    block_small_sheds(m); block_74(m); block_H(m)
    ground(m); street(m, rng)
    P = np.array(m.p, float); x = CP * P[:, 0] - SP * P[:, 2]; z = SP * P[:, 0] + CP * P[:, 2]
    P[:, 0], P[:, 2] = x, z; m.p = [p for p in P]
    people(m)
    foc = os.environ.get("AP_FOCUS")                        # 확인용: "x,z,r" 둘레만 남겨 가까이 찍어요
    if foc:
        fx, fz, fr = map(float, foc.split(",")); P = np.array(m.p); I = np.array(m.i).reshape(-1, 3); cen = P[I].mean(1)
        keep = (np.hypot(P[I][:, :, 0] - fx, P[I][:, :, 2] - fz) < fr).all(1); m.people = []; m.i = I[keep].ravel().tolist()
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "art-platform", "art-platform.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    m = build()
    print("tris", len(m.i) // 3)
    save_sunward(m, out, "art-platform")
