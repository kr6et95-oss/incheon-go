"""강화평화전망대(강화군 양사면 철산리, 제적봉 꼭대기, 2008년 개관)를 코드로 만듭니다. (AI 생성 아님)

흰색·밝은 회색 돌 타일로 마감한 현대식 건물(지하 1층, 지상 4층)이 언덕 꼭대기 잔디밭 위에 있어요. 세 덩어리로 되어 있어요:
  ① 가운데 가장 높은 각진 탑: 층층이 물러나는 네모 탑, 세로로 긴 파란 유리 띠창, 작은 네모 창, 꼭대기 옥탑·난간·안테나
  ② 북동쪽 원통형 전망 타워: 필로티 기둥 위에 파란 유리 띠창 두 단, 사이사이 흰 띠, 옥상 전망 난간 — 바다(북한) 쪽 북쪽을 봐요
  ③ 서쪽 계단식 테라스 날개: 2층 본관 지붕(3층 야외 전망대)과 북쪽의 낮은 1층 테라스, 흰 난간, 서쪽 바깥 계단,
     위에 기둥으로 받친 얇은 평지붕 캔틸레버 슬래브(끝이 둥근, 하늘색 테두리 + 녹색 루버)와 높은 네모 굴뚝 기둥
서쪽 면 남쪽 끝에는 반원형 차양(흰 띠, 둥근 기둥)과 둥근 유리 입구가 있고, 그 안에서 높은 네모 기둥이 지붕 슬래브 위로 솟아요. 옆에 깃대 셋(무늬 없는 깃발).
앞(남쪽)에는 화단을 둔 둥근 회차로와 언덕을 내려가는 진입로, 마당에는 망배단 표석과 청동 조형물(꼬인 날개 고리),
거북 받침 비석 셋(편강렬 의사 추모비·연성대첩비 자리), 작은 잔디 둔덕 위 '制敵峰' 표석(줄 울타리), 망원경, 북쪽 끝 초록 철망 울타리,
둘레 소나무가 있어요. 글자(간판·비문·표석 글씨)는 모두 비워 두었어요.

참고 자료 (치수·배치는 어림값):
  - 자리: OpenStreetMap node 3781758474 (tourism=museum, ODbL). 건물 윤곽은 OSM 에 없어서 사진으로 어림했어요.
  - 생김새(모양 참고만, 모델에 넣지 않음):
    강화군청 문화관광 사진(가볼래터 장소 1815 페이지 https://xn--ok0b236bp0a.com/place/1815 에 실린 건물 정면·옆면,
    망배단, 제적봉 표석 사진 — scratchpad refs_new/peace-observatory/sources.txt 에 주소),
    위키미디어 공용 "평화전망대_편강렬의사_추모비.jpg", "임진왜란_승전비와_함께있는_편강렬의사_추모비_오른쪽은_적을_제압한다는_제적봉.jpg"
    (Darkholi, CC BY-SA 4.0) — 거북 받침 비석과 표석.
  - 크기: 사진 속 사람(1.7 m)·층 높이로 어림 — 마당 바닥에서 본관 2층 8.4 m, 슬래브 약 13.9 m, 네모 기둥 18.6 m, 가운데 탑 약 21 m(안테나 끝 약 27 m),
    원통 타워 지름 약 15 m·높이 약 15 m, 건물 전체 약 42 × 30 m.
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.432923, 37.826370] (지도 높이 0).
언덕 꼭대기 마당은 높이 4 m 의 넓은 평지(반지름 약 36 m)이고, 가장자리로 가며 완만하게 내려가요. 판 테두리는 들쭉날쭉(반지름 약 56~70 m)하고,
테두리 안쪽 7 m 는 지도 높이에서 잔디색이 지도 바탕색(#fff5e7)으로 스며요. 진입로도 판 끝에서 같이 스며요.
사용: python tools/make_peace_observatory.py assets/peace-observatory/peace-observatory.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("GLB_BAKE_LMAX", "1000")          # 그늘 굽기에서 삼각형을 나누지 않아 파일을 가볍게
from glbkit import Mesh, hexcol, mix, leaf_clump, _trunk, _soft, shade_, blob, ground as glb_ground, ribbon, smooth_path, tree
from figures import standing_person, HAIR, SKIN
from make_art_platform import GMesh, Face, faces, slab, bar, plane, Hh, tone, dark, save_sunward

H = 4.0                                                   # 언덕 꼭대기 마당 높이
MAPBG = hexcol("#fff5e7")                                 # 판 가장자리가 스며드는 지도 바탕색 (make_baedari.py 와 같아요)
R0, R1 = 36.0, 62.0                                       # 평지 반지름, 지도 높이와 만나는 반지름

C = {k: hexcol(v) for k, v in dict(
    tile="#e9eae6", tile2="#e5e6e2", tile3="#dfe1dd", joint="#d0d3d0", trim="#d0d4d3", trim2="#bfc4c4", shade="#b8bcbb",
    glass="#4a8fcc", glass2="#3d7cb8", glass3="#5b9bd2", gstrip="#3a74ad", frame="#5d6670", dframe="#46505a",
    slabedge="#a9dbe8", slabtop="#dfe7e7", slabunder="#d7e4e3", louver="#4f9a78", louver2="#62ab88",
    rail="#d9dcdc", steel="#9aa1a6", grey="#8d9396", grey2="#7b8185", door="#5b636a",
    pave="#cfcac0", pave2="#c4bfb4", pave3="#d8d3c9", brickpave="#b86a52", brickpave2="#a85f49", curb="#e0ddd5",
    asph="#6f7377", asph2="#7a7e82", yline="#e6bd2c", wline="#f2f2ee",
    lawn="#8dbd62", lawn2="#9cc66d", lawn3="#b4c886", soil="#9a8a66", edge="#a9c27f",
    flower="#e46fa0", flower2="#f29bc0", flower3="#d94f7d", shrub="#4f8a3f",
    granite="#bdbab3", granite2="#a9a69f", granite3="#cfccc4", black="#2c2f33", black2="#3a3e43", plaque="#5f8f7b",
    bronze="#8c5a2b", bronze2="#a8703a", fence="#4fae4f", fence2="#3f9440", chain="#c7ccce",
    flagw="#f4f4f0", flagb="#2f5fae", pole="#d8dcde", scope="#3f6fb5", scope2="#2c3e50", kiosk="#9da3a6").items()}
TILES = [C["tile"], C["tile2"], C["tile3"]]


def V(x, y, z): return np.array([x, y, z], float)
UP = V(0, 1, 0)


# ── 흰 돌 타일 벽 ────────────────────────────────────────────────────────────
def tiles(m, F, a0, a1, y0, y1, cuts=(), seed=0, pw=1.2, ph=0.9, d=0.0, cols=None):
    """돌 타일 벽: 가로 pw × 세로 ph 판, 줄마다 아주 조금 다른 색. cuts 는 비워요."""
    cols = cols or TILES
    aa = list(np.arange(a0, a1, pw * 2)) + [a1]; tt = list(np.arange(y0, y1, ph)) + [y1]
    for h in cuts: aa += [h[0], h[1]]; tt += [h[2], h[3]]
    aa = np.unique(np.round(np.clip(aa, a0, a1), 4)); tt = np.unique(np.round(np.clip(tt, y0, y1), 4))
    for i in range(len(aa) - 1):
        for j in range(len(tt) - 1):
            ac, tc = (aa[i] + aa[i + 1]) / 2, (tt[j] + tt[j + 1]) / 2
            if any(h[0] - 1e-4 <= ac <= h[1] + 1e-4 and h[2] - 1e-4 <= tc <= h[3] + 1e-4 for h in cuts): continue
            col = tone(cols[int(Hh(i, j, seed) * len(cols)) % len(cols)], i * 13 + j + seed, 0.006)
            Mesh.quad(m, F.P(aa[i], tt[j], d), F.P(aa[i + 1], tt[j], d), F.P(aa[i + 1], tt[j + 1], d), F.P(aa[i], tt[j + 1], d), col)
    for y in np.arange(y0 + ph * 2, y1 - 0.1, ph * 2):                                     # 타일 줄눈 (두 줄마다 살짝 진하게)
        segs = [(a0, a1)]
        for h in cuts:
            if h[2] - 0.01 <= y <= h[3] + 0.01:
                segs = [s2 for s in segs for s2 in ((s[0], min(s[1], h[0])), (max(s[0], h[1]), s[1])) if s2[1] - s2[0] > 0.05]
        for s0, s1 in segs: Mesh.quad(m, F.P(s0, y - 0.025, d + 0.004), F.P(s1, y - 0.025, d + 0.004), F.P(s1, y + 0.025, d + 0.004), F.P(s0, y + 0.025, d + 0.004), C["joint"])


def window(m, F, a0, a1, y0, y1, kind="win", D=0.18, seed=0):
    """창 구멍: 벽 두께 면 + 유리 + 틀. kind: win(짙은 틀 2짝 창) · strip(세로 파란 유리 띠) · door(유리문) · sdoor(철문)."""
    for q in ((F.P(a0, y0, 0), F.P(a0, y0, -D), F.P(a0, y1, -D), F.P(a0, y1, 0)), (F.P(a1, y0, -D), F.P(a1, y0, 0), F.P(a1, y1, 0), F.P(a1, y1, -D)),
              (F.P(a0, y1, 0), F.P(a0, y1, -D), F.P(a1, y1, -D), F.P(a1, y1, 0)), (F.P(a0, y0, -D), F.P(a0, y0, 0), F.P(a1, y0, 0), F.P(a1, y0, -D))):
        Mesh.quad(m, *q, C["shade"])
    d = -D
    if kind == "sdoor":
        bar(m, F, a0, a1, y0, y1, d, C["door"]); bar(m, F, (a0 + a1) / 2 - 0.02, (a0 + a1) / 2 + 0.02, y0, y1, d + 0.01, C["dframe"]); return
    g = C["gstrip"] if kind == "strip" else (C["glass2"] if kind == "door" else C["glass"])
    bar(m, F, a0, a1, y0, y1, d, g)
    fr = C["dframe"]; dd = d + 0.015
    for q in ((a0, a0 + 0.06, y0, y1), (a1 - 0.06, a1, y0, y1), (a0, a1, y0, y0 + 0.08), (a0, a1, y1 - 0.06, y1)): bar(m, F, *q, dd, fr)
    if kind == "win":
        am = (a0 + a1) / 2; bar(m, F, am - 0.03, am + 0.03, y0, y1, dd + 0.004, fr)
    elif kind == "strip":
        for y in np.arange(y0 + 1.6, y1 - 0.4, 1.6): bar(m, F, a0, a1, y - 0.03, y + 0.03, dd + 0.004, fr)
    elif kind == "door":
        am = (a0 + a1) / 2; bar(m, F, am - 0.035, am + 0.035, y0, y1, dd + 0.004, fr)
        yt = y0 + 2.3; bar(m, F, a0, a1, yt - 0.04, yt + 0.04, dd + 0.004, fr)


def wall(m, F, a0, a1, y0, y1, specs=(), seed=0):
    """창 목록 [(kind, a 가운데, y 밑, 너비, 높이)] 을 뚫은 타일 벽."""
    cuts = [(a - w / 2, a + w / 2, y, y + h) for _, a, y, w, h in specs]
    tiles(m, F, a0, a1, y0, y1, cuts, seed)
    for k, (kind, a, y, w, h) in enumerate(specs): window(m, F, a - w / 2, a + w / 2, y, y + h, kind, seed=seed + k)


def coping(m, x0, x1, z0, z1, y, w=0.35, h=0.25, col=None):
    """지붕 가장자리 갓돌 (밝은 회색 띠)."""
    for k, f in faces(x0, x1, z0, z1).items():
        slab(m, f, -0.06, f.L + 0.06, y, y + h, -w, 0.06, col or C["trim"], top=C["trim"])


def rail(m, pts, h=1.1, col=None, post=1.6, mid=True, glass=False):
    """흰 철제 난간: 윗대 + 가운데 대 + 기둥."""
    col = col or C["rail"]; pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts[:-1], pts[1:]):
        m.beam(a + V(0, h, 0), b + V(0, h, 0), 0.07, 0.07, col)
        if mid: m.beam(a + V(0, h * 0.5, 0), b + V(0, h * 0.5, 0), 0.04, 0.04, col)
        L = np.linalg.norm(b - a); n = max(1, int(round(L / post)))
        for k in range(n): q = a + (b - a) * k / n; m.beam(q, q + V(0, h, 0), 0.05, 0.05, col)
    m.beam(pts[-1], pts[-1] + V(0, h, 0), 0.05, 0.05, col)


def roof_top(m, x0, x1, z0, z1, y, col=None):
    m.quad(V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1), col or C["pave2"])


def box_block(m, x0, x1, z0, z1, y0, y1, specs, seed, roof=True, par=0.9, skip=()):
    """흰 타일 네모 덩어리. specs[면] = 창 목록. 지붕은 마당 바닥 + 낮은 난간벽(par) + 갓돌."""
    F = faces(x0, x1, z0, z1)
    for k, f in F.items():
        if k in skip: continue
        sp = [(kind, a, y + y0, w, h) for kind, a, y, w, h in specs.get(k, [])]
        wall(m, f, 0, f.L, y0, y1 + par, sp, seed + ord(k))
        slab(m, f, -0.04, f.L + 0.04, y0, y0 + 0.35, 0.0, 0.05, C["trim2"], ends=False)            # 밑동 띠
    if roof:
        roof_top(m, x0 + 0.25, x1 - 0.25, z0 + 0.25, z1 - 0.25, y1 + 0.02)
        for k, f in F.items():                                                                     # 난간벽 안쪽
            if k in skip: continue
            Mesh.quad(m, f.P(0, y1, -0.25), f.P(f.L, y1, -0.25), f.P(f.L, y1 + par, -0.25), f.P(0, y1 + par, -0.25), C["tile3"])
        coping(m, x0, x1, z0, z1, y1 + par, w=0.3, h=0.18)


# ── 건물 ─────────────────────────────────────────────────────────────────────
MAIN = (-16.0, 12.0, -6.0, 9.0)          # 2층 본관 (x0, x1, z0, z1)
Y2 = 8.4                                 # 본관 지붕(3층 야외 전망대) 높이
NWING = (-16.0, 2.0, -14.0, -6.0)        # 북쪽 1층 테라스 날개
Y1 = 4.4
TOWER = (-3.0, 8.0, -9.5, 2.0)         # 가운데 각진 탑
CYL = (15.5, -5.5, 7.6)                  # 원통 타워 (x, z, 반지름)


def main_block(m):
    x0, x1, z0, z1 = MAIN
    sp = {"S": [("sdoor", 22.5, 0.0, 1.6, 2.4), ("win", 25.2, 1.0, 1.8, 1.5), ("win", 25.2, 5.0, 1.8, 1.5), ("win", 15.8, 5.2, 2.4, 1.6)],
          "W": [("win", a, 1.0, 2.0, 1.5) for a in (6.5, 9.5)] + [("win", 6.5, 5.0, 2.0, 1.5)],
          "E": [("win", a, 1.0, 2.0, 1.5) for a in (3.0, 6.0, 9.0, 12.0)],
          "N": [("win", a, 1.0, 2.0, 1.5) for a in (3.0, 6.0)]}
    box_block(m, x0, x1, z0, z1, 0.0, Y2, sp, 10, par=1.0)
    # 정면 간판 판 (글자 없이 밝은 회색 틀만)
    f = faces(x0, x1, z0, z1)["S"]
    slab(m, f, 8.5, 19.5, 4.4, 7.6, 0.0, 0.08, C["trim"])
    slab(m, f, 8.7, 19.3, 4.6, 7.4, 0.08, 0.1, C["tile"])
    # 층 사이 가는 띠
    for k, f in faces(x0, x1, z0, z1).items(): slab(m, f, -0.05, f.L + 0.05, 4.15, 4.35, 0.0, 0.12, C["trim"], ends=False)
    # 지붕 위 흰 난간 (난간벽 위)
    rail(m, [V(x0 + 0.1, Y2 + 1.18, z1 - 0.1), V(x0 + 0.1, Y2 + 1.18, z0 + 0.1)], h=0.6, mid=False)


def north_wing(m):
    """북쪽 낮은 1층 날개: 지붕이 바다 쪽 계단식 테라스(흰 난간), 본관 지붕과 계단으로 이어져요."""
    x0, x1, z0, z1 = NWING
    sp = {"N": [("win", a, 1.0, 2.2, 1.7) for a in (2.5, 6.0, 9.5, 13.0, 16.0)]}
    box_block(m, x0, x1, z0, z1, 0.0, Y1, sp, 30, roof=False, skip=("S",))
    roof_top(m, x0 + 0.05, x1 - 0.05, z0 + 0.05, z1, Y1 + 0.02, C["pave"])
    coping(m, x0, x1, z0, z1, Y1, w=0.25, h=0.15)
    for y in np.arange(Y1 + 0.03, Y1 + 0.05, 1): pass
    for x in np.arange(x0 + 0.4, x1, 1.6):                                                  # 테라스 바닥 줄
        m.quad(V(x, Y1 + 0.03, z0 + 0.2), V(x + 0.06, Y1 + 0.03, z0 + 0.2), V(x + 0.06, Y1 + 0.03, z1), V(x, Y1 + 0.03, z1), C["pave2"])
    rail(m, [V(x0 + 0.15, Y1 + 0.17, z1 - 0.2), V(x0 + 0.15, Y1 + 0.17, z0 + 0.15), V(x1 - 0.15, Y1 + 0.17, z0 + 0.15), V(x1 - 0.15, Y1 + 0.17, z1 - 0.2)])
    # 테라스 → 본관 지붕 계단 (동쪽 끝, 남쪽으로 올라감)
    n = 14; run = 0.28
    for k in range(n):
        y = Y1 + (k + 1) * (Y2 - Y1 + 1.0) / (n + 1) * 0.92
        m.box((x1 - 1.4, Y1, z1 - 0.2 - (n - k) * run), (1.8, y - Y1, run), C["tile2"], top=C["pave2"])
    rail(m, [V(x1 - 2.35, Y1, z1 - 0.2 - n * run), V(x1 - 2.35, Y2 + 0.8, z1 - 0.2)], h=1.0)
    # 망원경 (북쪽 테라스 가장자리)
    for x in (x0 + 3.0, x0 + 7.0, x0 + 11.0): telescope(m, x, z0 + 0.9, math.pi / 2, y=Y1 + 0.03)


def telescope(mm, x, z, yaw, y=0.0):
    """동전 망원경: 기둥 + 몸통 + 쌍안 대롱 (yaw = 바라보는 쪽, π/2 = 북쪽)."""
    fx, fz = math.cos(yaw), -math.sin(yaw)
    mm.cyl((x, z), 0.09, 0.09, y, y + 1.05, C["steel"], seg=6)
    mm.box((x, y + 1.05, z), (0.36, 0.36, 0.36), C["scope"], yaw=yaw)
    for s in (-0.09, 0.09):
        a = np.array([x - fz * s, y + 1.24, z + fx * s]); mm.beam(a - np.array([fx, 0, fz]) * 0.25, a + np.array([fx, 0.15, fz]) * 0.45, 0.11, 0.11, C["scope2"])


def tower(m):
    """가운데 각진 탑: 아래 덩어리(→ 16.5 m), 물러난 위 덩어리(→ 20.8 m), 옥탑(→ 23 m), 안테나. 남·서쪽 면에 긴 파란 유리 띠창."""
    x0, x1, z0, z1 = TOWER
    sp = {"S": [("strip", 3.0, Y2 + 1.2, 0.9, 6.4), ("win", 8.0, Y2 + 2.0, 0.9, 0.9), ("win", 8.0, Y2 + 5.0, 0.9, 0.9)],
          "W": [("strip", 5.2, Y2 + 1.4, 0.9, 6.2), ("win", 9.0, Y2 + 2.0, 0.9, 0.9)],
          "N": [("strip", 5.5, 9.0, 1.0, 6.8), ("win", 2.0, 5.0, 1.0, 1.0)], "E": [("win", 3.0, Y2 + 2.0, 0.9, 0.9), ("win", 6.0, Y2 + 2.0, 0.9, 0.9)]}
    F = faces(x0, x1, z0, z1)
    for k, f in F.items():
        y0 = Y2 + 1.0 if k in ("S", "E") else (0.0 if k == "N" else Y2 + 1.0)
        if k == "W": y0 = Y2 + 1.0
        wall(m, f, 0, f.L, y0, 16.5, [s for s in sp.get(k, []) if s[2] >= y0], 40 + ord(k))
    coping(m, x0, x1, z0, z1, 16.5, w=0.3, h=0.2)
    roof_top(m, x0 + 0.2, x1 - 0.2, z0 + 0.2, z1 - 0.2, 16.52)
    # 위 덩어리 (북동쪽으로 치우쳐 물러남)
    u0, u1, w0, w1 = x0 + 1.6, x1 - 0.4, z0 + 0.5, z1 - 2.8
    sp2 = {"S": [("strip", 2.0, 0.6, 0.8, 3.0), ("win", 5.5, 1.6, 0.8, 0.8)], "W": [("win", 2.5, 1.6, 0.8, 0.8), ("win", 5.5, 1.6, 0.8, 0.8)],
           "N": [("strip", 4.5, 0.4, 0.8, 3.2)], "E": [("win", 4.0, 1.6, 0.8, 0.8)]}
    box_block(m, u0, u1, w0, w1, 16.5, 20.8, sp2, 50, par=0.4)
    rail(m, [V(u0 + 0.2, 21.4, w1 - 0.2), V(u0 + 0.2, 21.4, w0 + 0.2), V(u1 - 0.2, 21.4, w0 + 0.2), V(u1 - 0.2, 21.4, w1 - 0.2), V(u0 + 0.2, 21.4, w1 - 0.2)], h=0.9, mid=False, post=1.4)
    # 옥탑 + 안테나 + 작은 장비
    m.box((u0 + 3.5, 20.8, w0 + 3.0), (2.6, 2.2, 2.4), C["tile2"], top=C["trim"])
    m.box((u0 + 3.5, 23.0, w0 + 3.0), (2.9, 0.15, 2.7), C["trim"])
    m.cyl((u0 + 3.5, w0 + 3.0), 0.08, 0.04, 23.1, 27.4, C["steel"], seg=6)
    for dy in (24.6, 25.8): m.beam(V(u0 + 3.1, dy, w0 + 3.0), V(u0 + 3.9, dy, w0 + 3.0), 0.04, 0.04, C["steel"])
    for (dx, dz) in ((-1.6, 2.2), (1.6, 2.4)): m.cyl((u0 + 3.5 + dx, w0 + 3.0 + dz), 0.35, 0.35, 20.8, 21.6, C["steel"], seg=8)
    # 탑 북쪽 아래(본관보다 북쪽으로 나온 부분): 지면부터
    f = F["N"]


def cylinder(m):
    """원통 전망 타워: 필로티(둥근 기둥) 위 1단 파란 유리 띠(5.0~8.3 m) → 흰 띠 → 2단 유리(9.5~12.6 m) → 흰 난간벽 → 옥상 전망대."""
    cx, cz, R = CYL; n = 40
    ang = np.linspace(0, 2 * math.pi, n + 1)
    P = lambda r, a, y: V(cx + r * math.cos(a), y, cz + r * math.sin(a))
    def ring(r0, r1, y, col, a0=0, a1=n, down=False):
        for i in range(a0, a1):
            q = (P(r0, ang[i], y), P(r1, ang[i], y), P(r1, ang[i + 1], y), P(r0, ang[i + 1], y))
            Mesh.quad(m, *(q[::-1] if down else q), col)
    def band(r, y0, y1, colf, a0=0, a1=n):
        for i in range(a0, a1): Mesh.quad(m, P(r, ang[i], y0), P(r, ang[i + 1], y0), P(r, ang[i + 1], y1), P(r, ang[i], y1), colf(i))
    def solid(i):                                                                    # 탑·본관 쪽(남서)은 유리 대신 흰 벽
        a = (ang[i] + ang[i + 1]) / 2; return math.cos(a - math.radians(160)) > 0.55
    # 필로티: 둥근 기둥 8개 + 가운데 심(엘리베이터·계단 덩어리)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2; p = P(R - 1.2, a, 0); m.cyl((p[0], p[2]), 0.42, 0.42, 0.0, 4.6, C["tile2"], seg=10, cap=False)
    m.cyl((cx - 1.2, cz + 1.0), 2.6, 2.6, 0.0, 4.6, C["tile3"], seg=16, cap=False)
    for i in range(16):                                                                # 심 벽의 유리문
        pass
    # 1단 바닥판 (아래에서 보이는 둥근 판)
    m.cyl((cx, cz), R + 0.5, R + 0.5, 4.4, 5.0, C["trim"], seg=n, cap=False)
    ring(0, R + 0.5, 4.4, C["slabunder"], down=True)
    # 1단 유리 띠
    band(R, 5.0, 8.3, lambda i: C["tile2"] if solid(i) else (C["glass"] if i % 2 else C["glass3"]))
    for i in range(n):
        if not solid(i): m.beam(P(R + 0.04, ang[i], 5.0), P(R + 0.04, ang[i], 8.3), 0.08, 0.08, C["frame"])
    band(R + 0.03, 6.62, 6.7, lambda i: C["frame"] if not solid(i) else C["tile2"])
    # 가운데 흰 띠 (조금 튀어나옴)
    m.cyl((cx, cz), R + 0.35, R + 0.35, 8.3, 9.5, C["tile"], seg=n, cap=False)
    ring(R, R + 0.35, 8.3, C["trim2"], down=True); ring(R - 0.2, R + 0.35, 9.5, C["trim"])
    # 2단 유리 띠 (살짝 안쪽)
    R2 = R - 0.2
    band(R2, 9.5, 12.6, lambda i: C["tile2"] if solid(i) else (C["glass3"] if i % 2 else C["glass"]))
    for i in range(n):
        if not solid(i): m.beam(P(R2 + 0.04, ang[i], 9.5), P(R2 + 0.04, ang[i], 12.6), 0.08, 0.08, C["frame"])
    # 꼭대기 흰 난간벽 + 옥상 바닥 + 흰 난간
    m.cyl((cx, cz), R2 + 0.15, R2 + 0.15, 12.6, 14.0, C["tile"], seg=n, cap=False)
    m.cyl((cx, cz), R2 - 0.15, R2 - 0.15, 13.0, 14.0, C["tile3"], seg=n, cap=False)
    ring(R2 - 0.15, R2 + 0.2, 14.0, C["trim"])
    ring(0, R2 - 0.15, 13.0, C["pave"])
    pts = [P(R2, a, 14.05) for a in np.linspace(0, 2 * math.pi, 29)]
    rail(m, pts, h=0.9, mid=True, post=2.0)
    # 옥상의 작은 계단실·망원경
    m.box((cx - 3.0, 13.0, cz + 2.5), (2.6, 2.6, 2.4), C["tile2"], top=C["trim"])
    for a in (math.radians(-120), math.radians(-90), math.radians(-60), math.radians(-20)):
        p = P(R2 - 1.2, a, 13.0); telescope(m, p[0], p[2], -a, y=13.0)


def roof_slab(m):
    """서쪽 위 얇은 캔틸레버 평지붕: 끝이 둥근 판(하늘색 테두리, 아래 녹색 루버), 가는 네모 기둥 넷 + 높은 굴뚝 기둥."""
    y0, th = 13.6, 0.32
    # 판 모양: 동쪽 끝은 탑에 붙고, 서쪽 끝은 반원 (가운데 (-17, 2.5), 반지름 5.6)
    ex, cz, r = -17.0, 2.5, 5.6
    pts = [(-3.0, cz - r), (-3.0, cz + r)]
    for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 17): pts.append((ex + r * math.cos(a), cz + r * math.sin(a)))
    poly = pts[1:] + pts[:1]                                                         # 남쪽 위 → 둥근 끝 → 북쪽 위 → 동쪽 위
    P = [V(x, y0 + th, z) for x, z in poly]; Pb = [V(x, y0, z) for x, z in poly]
    cen = V(np.mean([p[0] for p in poly]), y0 + th, cz)
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        m.tri(cen, P[i], P[j], C["slabtop"])
        m.tri(cen - V(0, th, 0), Pb[j], Pb[i], C["slabunder"])
        Mesh.quad(m, Pb[i], Pb[j], P[j], P[i], C["slabedge"])
    # 녹색 루버 (판 아래, 남북 방향)
    for x in np.arange(-22.4, -4.0, 1.0):
        half = math.sqrt(max(0.0, r * r - (x - ex) ** 2)) if x < ex else r
        if half < 1.0: continue
        m.box((x, y0 - 0.45, cz), (0.18, 0.4, 2 * half - 1.0), C["louver"] if int(x) % 2 else C["louver2"])
    # 기둥: 본관 지붕 위 가는 기둥 넷 + 남서쪽 높은 굴뚝 기둥(땅부터)
    for (x, z) in ((-13.5, -3.5), (-13.5, 6.5), (-7.5, -3.5), (-7.5, 6.5)):
        m.box((x, Y2, z), (0.75, y0 - Y2, 0.75), C["tile2"], top=C["trim"])
    for k, f in faces(-17.6, -14.4, 2.4, 5.6).items():
        tiles(m, f, 0, f.L, 0.0, 18.6, seed=60 + ord(k))
    m.box((-16.0, 18.6, 4.0), (3.5, 0.25, 3.5), C["trim"])
    for k, f in faces(-17.6, -14.4, 2.4, 5.6).items(): slab(m, f, -0.04, f.L + 0.04, 0.0, 0.35, 0.0, 0.05, C["trim2"], ends=False)


def entrance(m):
    """서쪽 면 남쪽 끝의 반원형 차양 입구: 흰 띠(글자 없음), 둥근 기둥 둘, 둥근 유리 벽(안에서 높은 네모 기둥이 솟아요)."""
    cx, cz, r = -16.0, 4.0, 4.2; n = 16
    ang = np.linspace(math.pi / 2, 3 * math.pi / 2, n + 1)                          # 서쪽으로 볼록한 반원
    P = lambda rr, a, y: V(cx + rr * math.cos(a), y, cz + rr * math.sin(a))
    for i in range(n):
        a0, a1 = ang[i], ang[i + 1]
        Mesh.quad(m, P(r, a0, 3.3), P(r, a1, 3.3), P(r, a1, 4.7), P(r, a0, 4.7), C["tile"])            # 띠
        Mesh.quad(m, P(r, a0, 4.7), P(r, a1, 4.7), P(0, a1, 4.7), P(0, a0, 4.7), C["trim"])
        Mesh.quad(m, P(0, a0, 3.3), P(0, a1, 3.3), P(r, a1, 3.3), P(r, a0, 3.3), C["slabunder"])
        Mesh.quad(m, P(2.9, a0, 0.0), P(2.9, a1, 0.0), P(2.9, a1, 3.3), P(2.9, a0, 3.3), C["glass2"])   # 둥근 유리 벽
        m.beam(P(2.92, a0, 0.0), P(2.92, a0, 3.3), 0.08, 0.08, C["dframe"])
    for a in ang[:-1]:
        m.beam(P(2.95, a, 2.4), P(2.95, a + math.pi / n, 2.4), 0.07, 0.07, C["dframe"])
    for a in (math.pi / 2 + 0.45, 3 * math.pi / 2 - 0.45):
        p = P(r - 0.5, a, 0); m.cyl((p[0], p[2]), 0.28, 0.28, 0.0, 3.3, C["tile"], seg=10, cap=False)
    # 깃대 셋 (무늬 없는 깃발)
    for k, (x, z) in enumerate(((-21.0, 8.8), (-21.6, 10.4), (-22.2, 12.0))):
        m.cyl((x, z), 0.06, 0.04, 0.0, 9.5 - k * 0.4, C["pole"], seg=6)
        m.cyl((x, z), 0.12, 0.12, 9.5 - k * 0.4, 9.65 - k * 0.4, C["pole"], seg=6)
        col = [C["flagb"], C["flagw"], C["flagw"]][k]; yt = 9.3 - k * 0.4
        m.quad(V(x, yt - 1.2, z), V(x + 1.8, yt - 1.25, z + 0.1), V(x + 1.8, yt - 0.05, z + 0.1), V(x, yt, z), col)


def west_stairs(m):
    """서쪽 바깥 계단: 북쪽 땅에서 남쪽으로 올라가 계단참(4.4 m)에 닿고, 바깥쪽은 비스듬한 흰 벽 난간이 막아요."""
    x0, x1 = -19.4, -16.0
    zs, ze = -13.5, -2.0                                                            # 북쪽 아래 → 남쪽 위
    n = 22; run = (ze - zs) / n; L = ze - zs
    for k in range(n):
        m.box(((x0 + x1) / 2, 0.0, zs + (k + 0.5) * run), (x1 - x0 - 0.3, (k + 1) * Y1 / n, run), C["tile3"], top=C["pave"])
    F = Face((x0, 0, ze), (0, 0, -1), (-1, 0, 0), L)                                # a = 0 이 위(남쪽), a = L 이 아래(북쪽)
    for k in range(n):
        a0, a1 = k * run, (k + 1) * run; yb0, yb1 = Y1 * (1 - a0 / L), Y1 * (1 - a1 / L)
        Mesh.quad(m, F.P(a0, 0.0), F.P(a1, 0.0), F.P(a1, yb1 + 1.0), F.P(a0, yb0 + 1.0), C["tile"] if k % 2 else C["tile2"])
        Mesh.quad(m, F.P(a0, yb0 + 1.0), F.P(a1, yb1 + 1.0), F.P(a1, yb1 + 1.0, 0.25), F.P(a0, yb0 + 1.0, 0.25), C["trim"])
    m.box((x0 + 0.12, 0.0, ze + 1.2), (0.25, Y1 + 1.0, 2.4), C["tile"])                 # 계단참 옆벽
    m.box(((x0 + x1) / 2, 0.0, ze + 1.2), (x1 - x0, Y1, 2.4), C["tile2"], top=C["pave"])
    m.box(((x0 + x1) / 2, Y1, ze + 2.35), (x1 - x0, 1.0, 0.25), C["tile"])
    rail(m, [V(x1 - 0.1, 0.0, zs), V(x1 - 0.1, Y1, ze)], h=0.95, mid=False, post=3.0)


def kiosk(m):
    """남서쪽 작은 회색 판넬 상자(관리용)."""
    x, z = -21.5, 15.0
    m.box((x, 0.0, z), (3.4, 2.7, 3.0), C["kiosk"], top=C["grey2"])
    f = faces(x - 1.7, x + 1.7, z - 1.5, z + 1.5)["S"]
    bar(m, f, 0.4, 2.0, 1.0, 2.1, 0.01, C["glass2"]); bar(m, f, 2.3, 3.0, 0.0, 2.2, 0.01, C["door"])
    for a in np.arange(0.85, 3.4, 0.85): bar(m, f, a - 0.02, a + 0.02, 0.0, 2.7, 0.012, C["grey2"])


# ── 기념물 ───────────────────────────────────────────────────────────────────
def turtle_stele(m, x, z, yaw, h=3.4, seed=0):
    """거북 받침 비석: 화강석 거북(몸통·등딱지·머리), 검은 몸돌(글자 없음), 구름·용 무늬 머릿돌."""
    co, si = math.cos(yaw), math.sin(yaw)
    def L(u, v, y): return V(x + u * co + v * si, y, z - u * si + v * co)
    m.box((x, 0.0, z), (2.6, 0.25, 1.9), C["granite2"], yaw=yaw, top=C["granite"])
    # 몸통: 낮은 타원체 등딱지 (고리 셋)
    for k, (y0, y1, ru0, rv0, ru1, rv1) in enumerate(((0.25, 0.55, 1.05, 0.8, 1.1, 0.85), (0.55, 0.85, 1.1, 0.85, 0.85, 0.65), (0.85, 1.0, 0.85, 0.65, 0.5, 0.4))):
        nseg = 14
        for i in range(nseg):
            t0, t1 = 2 * math.pi * i / nseg, 2 * math.pi * (i + 1) / nseg
            Mesh.quad(m, L(ru0 * math.cos(t0), rv0 * math.sin(t0), y0), L(ru0 * math.cos(t1), rv0 * math.sin(t1), y0),
                      L(ru1 * math.cos(t1), rv1 * math.sin(t1), y1), L(ru1 * math.cos(t0), rv1 * math.sin(t0), y1),
                      C["granite"] if (i + k) % 2 else C["granite3"])
    m.box((x, 1.0, z), (1.1, 0.18, 0.75), C["granite3"], yaw=yaw)
    # 머리 (앞으로 내민 목 + 머리)
    m.beam(L(0.95, 0, 0.55), L(1.5, 0, 0.75), 0.42, 0.38, C["granite"])
    m.box(tuple(L(1.6, 0, 0.55)), (0.55, 0.45, 0.5), C["granite3"], yaw=yaw)
    for v in (-0.6, 0.6):                                                               # 다리
        for u in (-0.6, 0.6): m.box(tuple(L(u, v * 1.25, 0.25)), (0.4, 0.3, 0.35), C["granite2"], yaw=yaw)
    # 몸돌 + 받침 + 머릿돌
    m.box(tuple(L(0, 0, 1.18)), (0.95, 0.15, 0.55), C["granite"], yaw=yaw)
    m.box(tuple(L(0, 0, 1.33)), (0.72, h, 0.36), C["black"], yaw=yaw, top=C["black2"])
    m.box(tuple(L(0, 0, 1.33 + h)), (1.05, 0.75, 0.6), C["granite"], yaw=yaw, top=C["granite3"])
    m.box(tuple(L(0, 0, 1.33 + h + 0.75)), (0.85, 0.22, 0.48), C["granite3"], yaw=yaw)
    for s in (-1, 1): m.box(tuple(L(0, s * 0.31, 1.45 + h)), (0.9, 0.5, 0.05), C["granite2"], yaw=yaw)   # 구름 무늬 띠 (옆)


def jejeokbong_marker(m, x, z):
    """잔디 둔덕 위 '制敵峰' 표석: 뾰족한 화강석 기둥(글자 없음), 돌계단, 스테인리스 기둥 줄 울타리."""
    r, h = 3.6, 1.1
    for k in range(5):                                                                  # 둔덕 (계단식 원뿔대)
        r0, r1 = r * (1 - k * 0.17), r * (1 - (k + 1) * 0.17)
        m.cyl((x, z), r0, max(r1, 0.9), h * k / 5, h * (k + 1) / 5, C["lawn"] if k % 2 else C["lawn2"], seg=20, cap=(k == 4))
    m.box((x, h, z), (1.6, 0.25, 1.6), C["granite2"], top=C["granite"])
    m.box((x, h + 0.25, z), (0.62, 2.0, 0.62), C["granite"], top=C["granite3"])
    for i in range(4):
        a = [V(x - 0.31, h + 2.25, z - 0.31), V(x + 0.31, h + 2.25, z - 0.31), V(x + 0.31, h + 2.25, z + 0.31), V(x - 0.31, h + 2.25, z + 0.31)]
        m.tri(a[i], a[(i + 1) % 4], V(x, h + 2.75, z), C["granite3"])
    for k in range(4):                                                                  # 남쪽 돌계단
        m.box((x, 0.0, z + r - 0.3 - k * 0.42), (1.4, (k + 1) * h / 4, 0.42), C["granite2"], top=C["granite"])
    pts = []
    for a in np.linspace(math.radians(110), math.radians(430), 9):                      # 줄 울타리 (계단 쪽은 열림)
        p = V(x + (r - 0.6) * math.cos(a), 0.0, z + (r - 0.6) * math.sin(a))
        p[1] = h * max(0.0, 1 - (r - 0.6) / r) + 0.25; pts.append(p)
        m.cyl((p[0], p[2]), 0.05, 0.05, p[1] - 0.3, p[1] + 0.85, C["chain"], seg=6)
    for a, b in zip(pts[:-1], pts[1:]):
        mid = (a + b) / 2 + V(0, 0.55, 0); m.beam(a + V(0, 0.75, 0), mid, 0.03, 0.03, C["chain"]); m.beam(mid, b + V(0, 0.75, 0), 0.03, 0.03, C["chain"])


def mangbaedan(m, x, z):
    """망배단: 비스듬한 윗면의 화강석 단(동판 자리는 글자 없는 판), 둥근 받침 위 청동 꼬인 날개 조형물, 옆 표석."""
    m.box((x, 0.0, z), (6.0, 0.15, 4.4), C["granite3"])
    # 앞이 낮고 뒤가 높은 비스듬한 단
    a, b, c, d = V(x - 2.6, 0.7, z + 1.9), V(x + 2.6, 0.7, z + 1.9), V(x + 2.6, 1.2, z - 1.9), V(x - 2.6, 1.2, z - 1.9)
    m.quad(a, b, c, d, C["granite"])
    for p, q in ((a, b), (b, c), (c, d), (d, a)):
        m.quad(V(p[0], 0.15, p[2]), V(q[0], 0.15, q[2]), q, p, C["granite2"])
    for (u0, u1, col) in ((-2.2, -0.9, C["black"]), (-0.8, 0.8, C["plaque"]), (0.9, 2.2, C["black"])):   # 글자 없는 판
        t0, t1 = 0.2, 0.85
        q = lambda u, t: a + (b - a) * ((u + 2.6) / 5.2) + (d - a) * t + V(0, 0.01, 0)
        m.quad(q(u0, t0), q(u1, t0), q(u1, t1), q(u0, t1), col)
    # 둥근 받침 + 청동 조형물 (꼬인 고리 + 위로 뻗은 두 날개 끝)
    m.cyl((x + 0.9, z - 1.2), 1.0, 1.0, 1.0, 1.75, C["granite"], seg=16, top=C["granite3"])
    base = V(x + 0.9, 1.75, z - 1.2)
    def curve(t):                                                                       # 8 자로 꼬인 고리 (0~1)
        a_ = 2 * math.pi * t
        return base + V(0.55 * math.sin(a_), 0.1 + 1.6 * (1 - math.cos(a_)) * 0.5 + 0.9 * (1 - math.cos(a_)) * 0.25, 0.32 * math.sin(2 * a_))
    pts = [curve(t) for t in np.linspace(0, 1, 19)]
    for p, q in zip(pts[:-1], pts[1:]): m.beam(p, q, 0.22, 0.12, C["bronze"])
    top = curve(0.5)
    for s in (-1, 1):                                                                   # 두 날개: 꼭대기에서 양쪽 위로 휘어 가늘어짐
        prev = top
        for k in range(1, 7):
            t = k / 6; q = top + V(s * (0.4 + 1.6 * t), 0.25 + 1.3 * t - 0.6 * t * t + (0.5 * t * t if s > 0 else 0), -0.2 * t)
            m.beam(prev, q, 0.24 * (1 - t) + 0.05, 0.08, C["bronze2"] if s > 0 else C["bronze"]); prev = q
    # 망배단 표석 (왼쪽, 검은 판에 글자 없음)
    m.box((x - 4.2, 0.0, z - 0.6), (1.4, 0.5, 1.0), C["granite2"], top=C["granite"])
    m.box((x - 4.2, 0.5, z - 0.6), (0.85, 2.3, 0.5), C["granite"], top=C["granite3"])
    m.box((x - 4.2, 0.9, z - 0.6 + 0.26), (0.35, 1.5, 0.02), C["black"])


def fence_north(m):
    """북쪽 마당 끝 초록 철망 울타리 (바다 쪽): 마당 가장자리를 따라 0.6 m 안쪽, 가는 위·아래 대 + 촘촘한 세로살 — 속이 비쳐 보여요."""
    poly = plaza_poly(); cx, cz = (PLAZA[0] + PLAZA[1]) / 2, (PLAZA[2] + PLAZA[3]) / 2
    pts = []
    for x, z in [(PLAZA[0], -6.0)] + [p for p in poly if p[1] < -15.9 and (p[0] < cx or True)][::1] + [(PLAZA[1], -6.0)]:
        pts.append((x, z))
    # plaza_poly 는 북서 → 북동 순서로 이어져요 (z 가 작은 점들)
    nw = [p for p in poly[14:21]]; ne = [p for p in poly[21:28]]
    pts = [(PLAZA[0], -6.0)] + nw + ne + [(PLAZA[1], -6.0)]
    P = []
    for x, z in pts:
        d = np.array([cx - x, cz - z]); d /= np.linalg.norm(d); P.append(V(x + d[0] * 0.6, H, z + d[1] * 0.6))
    hgt = 1.5
    for a, b in zip(P[:-1], P[1:]):
        if np.linalg.norm(b - a) < 0.05: continue
        m.box(tuple(a), (0.09, hgt + 0.05, 0.09), C["fence2"])
        m.beam(a + V(0, hgt, 0), b + V(0, hgt, 0), 0.05, 0.05, C["fence2"])
        m.beam(a + V(0, 0.12, 0), b + V(0, 0.12, 0), 0.04, 0.04, C["fence2"])
        n = max(1, int(np.linalg.norm(b - a) / 0.55))
        for k in range(1, n):
            q = a + (b - a) * k / n; m.beam(q + V(0, 0.12, 0), q + V(0, hgt, 0), 0.025, 0.025, C["fence"])
    m.box(tuple(P[-1]), (0.09, hgt + 0.05, 0.09), C["fence2"])


# ── 땅 ───────────────────────────────────────────────────────────────────────
def edge_r(th):
    """판 바깥 테두리 반지름 (각도마다 다른 들쭉날쭉한 모양)."""
    return 63.0 + 3.6 * math.sin(2 * th + 0.7) + 2.2 * math.sin(5 * th + 1.9) + 1.1 * math.sin(9 * th + 0.4)


FADE = 7.0                                                # 테두리 안쪽 이만큼은 평평한 지도 높이 + 색이 지도 바탕으로 스며요


def hfun(x, z):
    """언덕 높이: 반지름 R0 까지 평평(H), 테두리보다 FADE m 안쪽에서 0 (부드럽게)."""
    r = math.hypot(x, z); th = math.atan2(z, x)
    if r <= R0: return H
    t = min(1.0, (r - R0) / max(4.0, edge_r(th) - FADE - R0)); t = t * t * (3 - 2 * t)
    return H * (1 - t)


def fade_t(x, z):
    """0 = 판 안쪽, 1 = 테두리 (지도 바탕색)."""
    r = math.hypot(x, z); e = edge_r(math.atan2(z, x))
    t = min(1.0, max(0.0, (r - (e - FADE)) / FADE)); return t * t * (3 - 2 * t)


PLAZA = (-27.0, 31.0, -24.0, 17.5)        # 포장 마당 (둥근 모서리 네모)
LOOP = (-1.0, 23.5, 8.8, 4.0)             # 회차로 가운데·바깥·안 반지름


def in_plaza(x, z, pad=0.0):
    x0, x1, z0, z1 = PLAZA; rr = 8.0
    cx, cz = min(max(x, x0 + rr), x1 - rr), min(max(z, z0 + rr), z1 - rr)
    return math.hypot(x - cx, z - cz) <= rr + pad


def plaza_poly():
    x0, x1, z0, z1 = PLAZA; rr = 8.0; pts = []
    for (cx, cz, a0) in ((x1 - rr, z1 - rr, 0), (x0 + rr, z1 - rr, 90), (x0 + rr, z0 + rr, 180), (x1 - rr, z0 + rr, 270)):
        for a in np.linspace(math.radians(a0), math.radians(a0 + 90), 7): pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    return pts


def clip_convex(poly, clip):
    """볼록 다각형 poly 를 볼록 다각형 clip(반시계) 안쪽으로 잘라요."""
    out = list(poly)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        inp, out = out, []
        for j in range(len(inp)):
            p, q = inp[j], inp[(j + 1) % len(inp)]; sp, sq = side(p), side(q)
            if sp >= 0: out.append(p)
            if (sp >= 0) != (sq >= 0):
                t = sp / (sp - sq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        if len(out) < 3: return []
    return out


def plaza(m):
    """돌 포장 마당 (판석 줄무늬) + 건물 앞 붉은 벽돌 보도 + 회차로·진입로 아스팔트."""
    x0, x1, z0, z1 = PLAZA; step = 2.0; clip = plaza_poly()
    xs = np.arange(x0, x1 + 1e-6, step); zs = np.arange(z0, z1 + 1e-6, step)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cs = clip_convex([(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])], clip)
            if not cs: continue
            xc, zc = np.mean([c[0] for c in cs]), np.mean([c[1] for c in cs])
            if math.hypot(xc - LOOP[0], zc - LOOP[1]) < LOOP[2] + 0.5: continue
            col = tone(C["pave"], i * 7 + j, 0.01)                                   # 수수한 판석 (색 차이 아주 작게)
            if 10.5 < zc < 14.5 and xc > -10: col = tone(C["brickpave"], i * 5 + j, 0.02)
            elif (xc > 23.5 and -21.0 < zc < 7.5) or (xc > 17.0 and -21.0 < zc < -13.5):         # 비석·표석 둘레 잔디
                col = mix(C["lawn"], C["lawn2"], Hh(i, j, 5))
            pts = [V(c[0], H + 0.04, c[1]) for c in cs]
            for k in range(1, len(pts) - 1): Mesh.tri(m, pts[0], pts[k], pts[k + 1], col)
    for i in range(len(clip)):                                                          # 마당 가장자리 경계석
        a, b = clip[i], clip[(i + 1) % len(clip)]
        Mesh.quad(m, V(a[0], H - 0.15, a[1]), V(b[0], H - 0.15, b[1]), V(b[0], H + 0.1, b[1]), V(a[0], H + 0.1, a[1]), C["curb"])
    # 회차로 (고리) + 가운데 화단
    lx, lz, ro, ri = LOOP; n = 28; ang = np.linspace(0, 2 * math.pi, n + 1)
    for k in range(n):
        a0, a1 = ang[k], ang[k + 1]
        q = [V(lx + r * math.cos(a), H + 0.06, lz + r * math.sin(a)) for r, a in ((ri, a0), (ro, a0), (ro, a1), (ri, a1))]
        Mesh.quad(m, *q, C["asph"] if k % 2 else C["asph2"])
        rm = (ro + ri) / 2 + 0.1
        if k % 2 == 0: Mesh.quad(m, V(lx + (rm - 0.08) * math.cos(a0), H + 0.07, lz + (rm - 0.08) * math.sin(a0)), V(lx + (rm + 0.08) * math.cos(a0), H + 0.07, lz + (rm + 0.08) * math.sin(a0)),
                                 V(lx + (rm + 0.08) * math.cos(a1), H + 0.07, lz + (rm + 0.08) * math.sin(a1)), V(lx + (rm - 0.08) * math.cos(a1), H + 0.07, lz + (rm - 0.08) * math.sin(a1)), C["yline"])
    m.cyl((lx, lz), ri, ri, H, H + 0.3, C["curb"], seg=n, top=C["soil"])
    m.cyl((lx, lz), ro + 0.25, ro + 0.25, H - 0.1, H + 0.12, C["curb"], seg=n, cap=False)
    rng = np.random.default_rng(5)
    for k in range(14):                                                                  # 분홍 꽃 (화단)
        a = 2 * math.pi * k / 14; rr = ri - 0.9 - 0.8 * (k % 2)
        col = [C["flower"], C["flower2"], C["flower3"]][k % 3]
        leaf_clump(m, (lx + rr * math.cos(a), H + 0.45, lz + rr * math.sin(a)), (0.75, 0.3, 0.75), a, col, under=shade_(col, 0.3), seed=900 + k, n=7, k=4)
    korpine(m, lx, lz, 3.8, 77, y0=H + 0.3)


ROAD = [(LOOP[0] + 3.0, LOOP[1] + 7.0), (6.0, 38.0), (13.0, 48.0), (22.0, 57.0), (29.0, 64.5)]


def strip(m, pts, w, lift, col):
    """끊김 없는 띠 (모서리마다 양쪽 점을 나눠 써요). 땅 높이를 따라가고, 판 테두리 쪽은 지도 바탕색으로 스며요."""
    P = np.array(pts, float); n = len(P)
    L = []
    for k in range(n):
        d = P[min(k + 1, n - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d); nn = np.array([-d[1], d[0]])
        L.append((P[k] - nn * w / 2, P[k] + nn * w / 2))
    for k in range(n - 1):
        (a0, a1), (b0, b1) = L[k], L[k + 1]
        cs = [col(k) if callable(col) else col for _ in range(4)]
        q = [V(a0[0], hfun(*a0) + lift, a0[1]), V(b0[0], hfun(*b0) + lift, b0[1]), V(b1[0], hfun(*b1) + lift, b1[1]), V(a1[0], hfun(*a1) + lift, a1[1])]
        i0 = len(m.p); m.p += q; m.c += [mix(c, MAPBG, fade_t(p[0], p[2])) for c, p in zip(cs, q)]
        m.i += [i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3]


def road_pts():
    """진입로 가운데 선: 판 테두리 1 m 안쪽에서 끊어요."""
    out = []
    for p in smooth_path(ROAD, n=40):
        if math.hypot(*p) > edge_r(math.atan2(p[1], p[0])) - 1.0: break
        out.append(p)
    return out


def road(m):
    """회차로에서 언덕을 내려가는 진입로 (남동쪽): 아스팔트, 노란 가운데 줄, 흰 가장자리 줄. 판 끝에서 지도 바탕색으로 스며요."""
    pts = road_pts()
    strip(m, pts, 6.4, 0.1, lambda k: C["asph"] if k % 3 else C["asph2"])
    strip(m, pts, 0.18, 0.13, C["yline"])
    for off in (-2.9, 2.9):
        P = np.array(pts, float); out = []
        for k in range(len(P)):
            d = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d); out.append(P[k] + np.array([-d[1], d[0]]) * off)
        strip(m, out, 0.14, 0.13, C["wline"])
    lx, lz, ro, ri = LOOP                                                                # 회차로와 진입로 이음 (평지 위)
    m.quad(V(lx - 0.6, H + 0.055, lz + ro - 1.2), V(lx + 5.6, H + 0.055, lz + ro - 1.2), V(lx + 6.2, H + 0.055, lz + ro + 3.6), V(lx + 0.0, H + 0.055, lz + ro + 3.6), C["asph"])


def mound(m):
    """언덕: 꼭대기 잔디(군데군데 연한 빛), 비탈 잔디. 테두리는 들쭉날쭉하고, 바깥 FADE m 는 지도 바탕색으로 스며요. 꼭짓점마다 색을 섞어 매끈하게."""
    def col(x, z):
        r = math.hypot(x, z)
        base = mix(C["lawn"], C["lawn2"], _soft(x, z, 0.7))
        if r < R0 + 2: base = mix(base, C["lawn3"], 0.3 * _soft(x * 1.7 + 40, z * 1.7, 0.35))
        base = mix(base, C["edge"], min(1.0, max(0.0, (r - R0 - 6) / 14)))
        return mix(base, MAPBG, fade_t(x, z))
    fr = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.56, 0.62, 0.68, 0.74, 0.8, 0.85, 0.89, 0.93, 0.965, 1.0]
    seg = 72; th = np.linspace(0, 2 * math.pi, seg + 1)
    RP = np.array(road_pts(), float)
    def pt(i, j):
        e = edge_r(th[j]); r = fr[i] * e
        x, z = r * math.cos(th[j]), r * math.sin(th[j])
        y = hfun(x, z) - 0.02 - (0.04 if i == len(fr) - 1 else 0.0)
        if in_plaza(x, z, 1.5): y = min(y, H - 0.2)                                      # 마당 밑으로 숨겨 잔디가 비치지 않게
        d = np.hypot(RP[:, 0] - x, RP[:, 1] - z).min()
        if d < 6.0: y -= 0.3 * (1 - d / 6.0)                                              # 진입로 밑도 살짝 낮춰요
        return V(x, y, z)
    G = [[pt(i, j) for j in range(seg + 1)] for i in range(len(fr))]
    for i in range(len(fr) - 1):
        for j in range(seg):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]
            if i == 0: q = [q[0], q[2], q[3]]
            if all(in_plaza(p[0], p[2], -0.6) for p in q): continue                    # 마당 밑은 비워요
            i0 = len(m.p); m.p += q; m.c += [col(p[0], p[2]) for p in q]
            m.i += [i0, i0 + 1, i0 + 2] + ([i0, i0 + 2, i0 + 3] if len(q) == 4 else [])


def korpine(m, x, z, h, seed, y0=0.0):
    """우리 소나무(적송): 아래는 회갈색, 위로 갈수록 붉은 줄기가 비스듬히 굽어 오르고,
    가지 끝마다 납작하고 넓은 짙은 청록 잎 덩이가 층층이 얹혀요 (위가 평평한 우산 모양 수관)."""
    g = np.random.default_rng(seed)
    lean = g.uniform(0, 2 * math.pi); bend = g.uniform(0.07, 0.13)
    p0 = V(x, y0 - 0.1, z)
    p1 = V(x + math.cos(lean) * h * bend * 0.6, y0 + h * 0.45, z + math.sin(lean) * h * bend * 0.6)
    p2 = V(x + math.cos(lean + 0.5) * h * bend * 1.3, y0 + h * 0.8, z + math.sin(lean + 0.5) * h * bend * 1.3)
    _trunk(m, p0, p1, 0.24, 0.16, hexcol("#7a5a45"))
    _trunk(m, p1, p2, 0.16, 0.08, hexcol("#a5543a"))
    cols = [hexcol(c) for c in ("#2e5b3a", "#386a40", "#2a5236", "#3f7244")]
    tips = [(0.58, 2.1, 0.0), (0.66, 1.9, 2.3), (0.72, 1.7, 4.4), (0.8, 1.5, 1.2), (0.88, 1.2, 3.5), (0.97, 0.9, 0.0)]
    for k, (fy, rr, ang) in enumerate(tips):
        t = (fy - 0.45) / 0.35
        c = p1 + (p2 - p1) * min(1.0, max(0.0, t)); c = V(c[0], y0 + h * fy, c[2])
        a = ang + g.uniform(-0.4, 0.4); off = 0.0 if k == len(tips) - 1 else rr * g.uniform(0.75, 1.0)
        tip = c + V(math.cos(a) * off, 0.0, math.sin(a) * off)
        if off > 0: m.beam(c - V(0, 0.35, 0), tip - V(0, 0.15, 0), 0.07, 0.05, hexcol("#8a4a33"))
        col = cols[k % 4]; r = rr * g.uniform(0.9, 1.1)
        leaf_clump(m, (tip[0], tip[1], tip[2]), (r, r * 0.36, r * 0.85), a, col, under=shade_(col, 0.4), top=mix(col, hexcol("#9fbf7a"), 0.2),
                   seed=seed * 5 + k, n=9, k=5)


def trees(m, rng):
    """둘레 소나무 (우리 소나무·원뿔 소나무)와 활엽수 몇 그루. 진입로와 북쪽 전망 쪽은 비워요."""
    spots = []
    tries = 0
    while len(spots) < 30 and tries < 4000:
        tries += 1
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(33.0, edge_r(a) - FADE - 3.0)
        x, z = r * math.cos(a), r * math.sin(a)
        if -z > 0 and abs(math.atan2(-z, x) - math.pi / 2) < 1.0 and r < 50: continue   # 북쪽(바다 쪽) 전망은 트여요
        if in_plaza(x, z, 2.0): continue
        if any(math.hypot(x - p, z - q) < 5.0 for p, q in spots): continue
        d_road = min(math.hypot(x - px, z - pz) for px, pz in road_pts())
        if d_road < 6.0: continue
        spots.append((x, z))
    for k, (x, z) in enumerate(spots):
        kind = ["korpine", "korpine", "pine", "korpine", "korpine", "round"][k % 6]
        if kind == "korpine": korpine(m, x, z, rng.uniform(6.5, 9.0), 700 + k, y0=hfun(x, z) - 0.05)
        else: tree(m, x, z, rng, kind=kind, h=rng.uniform(6.0, 9.0), y0=hfun(x, z) - 0.1)


def people(m):
    spots = [(-6.0, 13.5, 1.6, 2), (4.0, 14.2, 1.5, 0), (-6.0, -21.0, 1.57, 0), (20.0, 15.0, 3.0, 2)]
    shirts = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f"]
    for k, (x, z, yaw, pose) in enumerate(spots):
        standing_person(m, x, H + 0.04, z, yaw, hexcol(shirts[k]), hexcol(["#2e3440", "#3a3f4b", "#2f3a45", "#4a4e69"][k]),
                        skin=SKIN[k % 3], hair=HAIR[k % 4], pose=pose, style=("short", "long", "pony", "short")[k])


def build():
    b = GMesh(); rng = np.random.default_rng(2008)
    main_block(b); north_wing(b); tower(b); cylinder(b); roof_slab(b); entrance(b); west_stairs(b); kiosk(b)
    turtle_stele(b, 24.0, 12.5, math.radians(90), h=3.4); turtle_stele(b, 27.5, 12.5, math.radians(90), h=3.0)
    turtle_stele(b, 21.0, -17.0, math.radians(110), h=2.8)
    jejeokbong_marker(b, 27.0, -10.5)
    mangbaedan(b, -6.0, -18.5)
    b.p = [np.asarray(p, float) + V(0, H, 0) for p in b.p]                         # 마당 높이로 올려요
    m = b
    plaza(m); road(m); mound(m); fence_north(m); trees(m, rng)
    people(m)
    foc = os.environ.get("PO_FOCUS")                        # 확인용: "x,z,r" 둘레만 남겨 가까이 찍어요
    if foc:
        fx, fz, fr = map(float, foc.split(",")); P = np.array(m.p); I = np.array(m.i).reshape(-1, 3)
        keep = (np.hypot(P[I][:, :, 0] - fx, P[I][:, :, 2] - fz) < fr).all(1); m.people = []; m.i = I[keep].ravel().tolist()
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "peace-observatory", "peace-observatory.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    m = build()
    print("tris", len(m.i) // 3)
    save_sunward(m, out, "peace-observatory")
