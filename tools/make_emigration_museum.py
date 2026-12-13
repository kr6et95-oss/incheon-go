"""한국이민사박물관(인천 제물포구 옛 중구 월미로 329, 월미산 기슭, 2008년 개관)을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

만든 것 (실제 미터, 지도 방향 그대로):
  - 전시동: 지름 약 34 m 의 원통(드럼) 몸채. 짙은 회색 금속 판 외벽에 촘촘한 가로 줄눈(약 0.5 m 마다),
    앞쪽 곡면 위쪽의 흰 세로 날개(핀) 아홉 개, 평지붕(흰 바닥, 동쪽 절반은 한 단 높은 초록 지붕 덩어리, 서쪽엔 큰 천창과 통신 안테나).
    왼쪽(서남서) 끝에 지붕선보다 1.8 m 솟은 녹슨 주황(코르텐강) 판 기둥.
    입구: 곡면을 따라 휜 얇고 긴 흰 평판 차양(오른쪽 끝을 흰 원기둥 하나가 받침, 밑면 등), 유리 자동문 두 쌍과 옆 유리,
    문 위 회색 간판 판(글자 없이 비움), 안내 입간판.
  - 앞마당: 화강석 넓은 계단 10단(폭 15.5 m)과 스테인리스 난간 두 줄, 계단 왼쪽 비스듬한 돌 옆벽,
    계단 오른쪽 낮은 회색 돌 이름 담(글자 없이), 연회색 보도블록 광장(줄눈 무늬), 손질한 소나무, 잔디 둔덕과 회양목 덤불, 큰 바위 둘.
  - 오른쪽 뒤: 3층 유리 커튼월 사무동(OSM 동쪽 날개, 층마다 흰 띠·세로 멀리언), 옥상 설비, 깃대 넷.
  - 왼쪽(서쪽): 땅에 반쯤 묻힌 낮은 초승달 모양 동(지붕 둥근 천창 셋·유리 천창 띠), 드럼을 둘러싼 낮은 띠 지붕(풀 지붕).
  - 남동쪽 둥근 화단과 낮은 전시관(어두운 유리), 남서쪽 주차장 일부.
  - 땅: 월미산 기슭이라 북쪽·서쪽으로 완만하게 오르는 비탈(숲 나무), 가장자리는 낮아지며 지도 바탕색으로 스며듦.

참고 자료 (치수·색은 사진·위성 사진을 보고 잡은 어림값):
  - 건물 바닥 모양: OpenStreetMap way 733386323(한국이민사박물관, building:levels=2), 주차장 way 1312257382,
    월미로 way 445166993, 둘레 길 — © OpenStreetMap 기여자, ODbL. tools/ref/emigration-museum-osm.json
    (OSM API 0.6 map 으로 받아 overpass 'out geom' 꼴로 바꿔 저장).
  - 드럼 크기·지붕 덩어리·천창·초승달 동·둥근 화단 자리: Esri World Imagery 위성 사진(눈으로만 참고, 모델에 넣지 않음).
  - 생김새(모양 참고만, 모델에 넣지 않음): 위키미디어 공용 "Museum of Korea Emigration History in 2016.JPG"(Garam, 저작자 표시),
    "한국이민사박물관.jpg"(인천 중구청, 공공누리 제1유형) — 곡면 벽·가로 줄눈·흰 핀·주황 판 기둥·흰 차양과 원기둥·계단·이름 담·소나무.
  - 높이: 유리문(약 2.6 m)을 잣대로 — 입구 바닥(광장 + 1.6 m)에서 드럼 꼭대기까지 약 10.2 m, 판 기둥은 그보다 1.8 m 높음.
좌표: 미터, x = 동쪽, y = 위, z = 남쪽. 원점 = data/world.js center [126.600236, 37.470162] (OSM 건물 윤곽 가운데).
  경위도 → 미터: x = (lon - 126.600236) × 111320·cos(37.470162°), z = -(lat - 37.470162) × 110540.
  드럼 중심은 원점에서 동쪽 4.5 m, 남쪽 0.5 m. 입구는 드럼 중심에서 거의 정남(95°)을 봐요. 광장 바닥 높이 = 0.
사용: python tools/make_emigration_museum.py assets/emigration-museum/emigration-museum.glb
      (CROP="x,z,r" 를 주면 그 둘레만 잘라 저장 — 가까이 보는 렌더 확인용)
"""
import math, os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, blob, _soft
from make_baedari import GridMesh, presplit, earclip
from make_changyeong_school import pad, cloud_pine, leafy_tree

H = hexcol
LAT0, LON0 = 37.470162, 126.600236
KX = 111320 * math.cos(math.radians(LAT0))
DC = np.array([4.5, 0.5])                      # 드럼 중심 (x, z)
R = 17.0                                       # 드럼 반지름
E0 = 1.6                                       # 입구 바닥(계단 위) 높이
HDR = 10.2                                     # 드럼 높이 (입구 바닥에서)
TDR = E0 + HDR                                 # 드럼 꼭대기
TH_DOOR = math.radians(95)                     # 입구 방향 (x = cos, z = sin; 90° = 정남)
TH_PIL = math.radians(122)                     # 주황 판 기둥
TH_CAN = (math.radians(57), math.radians(121)) # 차양 범위
R_CAN = 20.7                                   # 차양 앞 끝 반지름
Y_CAN = E0 + 4.05
STEP_X = (-9.6, 6.0); STEP_Z = (21.0, 27.0)    # 계단 범위 (위 끝 z = 21)
NSTEP = 10

C = {k: H(v) for k, v in dict(
    panel="#868b8f", panel2="#7e8387", panel3="#8d9295", joint="#5d6266", cap="#8a8f92", roofw="#d9dad5", roofw2="#cfd0cb",
    roofg="#6c8a70", roofg2="#5f7c63", skyl="#b7cdd4", skyf="#d3d6d6",
    fin="#eeeeea", fin2="#d8d8d3", corten="#a4542c", corten2="#8c4423", corten3="#ab5a30",
    canopy="#f1f1ed", canopy2="#d6d7d2", col="#f0f0ec", glass="#6f97a8", glass2="#5c8496", glass3="#86aab8", mull="#b8bcbe",
    sign="#7b8084", sign2="#6a6f73", kiosk="#2f6fb5", kioskw="#f2f2ee",
    step="#c9c6bf", step2="#b7b4ad", riser="#a9a69f", rail="#d4d8da", stone="#8d8f8f", stone2="#7c7e7e", stone3="#9fa1a0",
    namewall="#6e7173", namewall2="#5f6264",
    plaza="#c8c6c0", plaza2="#bdbbb4", joint2="#aeaca5", terr="#bfbdb6",
    lawn="#7aa154", lawn2="#6b9449", lawn3="#88ad5f", soil="#7a6a52", forest="#6f7a4c", forest2="#5f6b42", dirt="#a08c6c",
    asph="#7d8084", asph2="#74777b", pline="#efefe8",
    office="#eef0ee", office2="#dfe2e0", ogl="#7fa6a4", ogl2="#6b9492", ogl3="#93b7b4", ospan="#e6e9e7", ounit="#a7acaf",
    flagp="#d9dcde", flag1="#f4f4f0", flag2="#2a5fb0", flag3="#e07a2c",
    ringroof="#58705a", ringroof2="#4d644f", cres="#b9bab5", cres2="#aaaba6", dome="#9fc0cc", crwall="#8b8d8c",
    rock="#9a968c", rock2="#868278", box="#4c7f3c", box2="#3f7034", flower="#d9a54a",
    pav="#6a6e70", pav2="#e9e8e3", antenna="#c9ccce", antenna2="#9ea3a6",
).items()}
MAPBG = H("#fff5e7")


def V(x, y, z): return np.array([x, y, z], float)
def Hh(*a):
    h = 2166136261
    for v in a: h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
    h ^= h >> 13; h = (h * 0x5bd1e995) & 0xffffffff; h ^= h >> 15
    return h / 0xffffffff
def tone(col, k, amt=0.05):
    f = 1 + amt * (Hh(k, 99) - 0.5) * 2; return [min(1.0, c * f) for c in col]
def dk(col, f): return [c * f for c in col]
def polar(th, r, c=DC): return (c[0] + r * math.cos(th), c[1] + r * math.sin(th))


def osm_way(way_id):
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "emigration-museum-osm.json"), encoding="utf-8"))
    for e in d["elements"]:
        if e["type"] == "way" and e["id"] == way_id:
            return [((g["lon"] - LON0) * KX, -(g["lat"] - LAT0) * 110540) for g in e["geometry"]]
    raise KeyError(way_id)


# ── 땅 높이 ──────────────────────────────────────────────────────────────────
GC = np.array([6.0, 6.0]); GR = 66.0             # 땅판 가운데·반지름
def ground_r(th):
    return GR * (1 + 0.06 * math.sin(3 * th + 0.7) + 0.04 * math.sin(5 * th + 2.1))


def hill(x, z):
    """월미산 기슭: 남쪽 광장(0) → 건물 둘레(입구 바닥) → 북·서로 완만히 오름."""
    d = math.hypot(x - DC[0], z - DC[1])
    up = max(0.0, (-(z - 8.0)) * 0.11) + max(0.0, (-(x + 14.0)) * 0.10)     # 북쪽·서쪽 오르막
    up = min(up, 6.5)
    near = float(np.clip((30.0 - d) / 8.0, 0, 1))                          # 건물 가까이는 입구 바닥 높이
    south = float(np.clip((z - 18.0) / 6.0, 0, 1)) * float(np.clip((x + 54) / 10, 0, 1))    # 앞 광장·남서 주차장은 평평 (0)
    base = E0 * (1 - south)
    return base + up * (1 - near * 0.85) * (1 - south)


def lawn_bump(x, z):
    """앞 오른쪽 잔디 둔덕들."""
    b = 0.0
    for (cx, cz, r, h) in ((35.0, 23.5, 7.0, 1.1), (40.0, 31.0, 8.0, 1.0), (14.0, 21.5, 5.5, 0.6), (14.0, 34.0, 5.5, 0.7)):
        q = math.hypot(x - cx, z - cz) / r
        if q < 1: b += h * (1 - q * q) ** 2
    return b


def in_lawn(x, z):
    return (x > 7.0 and z > 18.5 and z < 47 and x < 46 and not (z > 24.0 and x < 9.0)) and not in_pav(x, z, 0.6)


def edge_t(x, z):
    """땅판 가장자리까지 비율 (0 = 가운데, 1 = 가장자리)."""
    th = math.atan2(z - GC[1], x - GC[0]); return math.hypot(x - GC[0], z - GC[1]) / ground_r(th)


def gh(x, z):
    """땅 높이 (광장·잔디·비탈 모두). 가장자리 14 m 쯤에서 비탈이 지도 높이(0)로 부드럽게 내려와 판 옆면이 드러나지 않게."""
    h = hill(x, z)
    if in_lawn(x, z): h = max(h, 0.0) + lawn_bump(x, z)
    t = float(np.clip((1.0 - edge_t(x, z)) / 0.22, 0, 1)); t = t * t * (3 - 2 * t)
    return h * t


# ── 드럼 ─────────────────────────────────────────────────────────────────────
NSEG = 72
def drum(m):
    """짙은 회색 가로 줄눈 판 원통 + 뚜껑돌 + 지붕."""
    ths = np.linspace(0, 2 * math.pi, NSEG + 1)
    door0, door1 = TH_DOOR - math.radians(10.5), TH_DOOR + math.radians(10.5)
    rows = np.arange(E0, TDR - 0.3 + 1e-6, 0.5)
    for k in range(NSEG):
        t0, t1 = ths[k], ths[k + 1]; tc = (t0 + t1) / 2
        p0, p1 = polar(t0, R), polar(t1, R)
        ybase = min(gh(*polar(tc, R + 0.5)), E0) - 0.4
        is_door = door0 <= tc <= door1
        for j, y in enumerate(rows):
            y0, y1 = y, min(y + 0.5, TDR - 0.3)
            if is_door and y0 < E0 + 3.25: continue
            col = tone(C["panel"] if j % 2 else C["panel2"], k * 7 + j, 0.025)
            m.quad(V(p0[0], y0, p0[1]), V(p1[0], y0, p1[1]), V(p1[0], y1, p1[1]), V(p0[0], y1, p0[1]), col)
            if not (math.radians(-25) <= tc <= math.radians(205)): continue           # 줄눈 턱 (보이는 앞·옆 쪽만)
            q0, q1 = polar(t0, R + 0.035), polar(t1, R + 0.035)
            m.quad(V(q0[0], y1 - 0.06, q0[1]), V(q1[0], y1 - 0.06, q1[1]), V(q1[0], y1, q1[1]), V(q0[0], y1, q0[1]), C["joint"])
        m.quad(V(p0[0], ybase, p0[1]), V(p1[0], ybase, p1[1]), V(p1[0], E0, p1[1]), V(p0[0], E0, p0[1]), C["stone2"])
        # 꼭대기 뚜껑 띠
        a0, a1 = polar(t0, R + 0.12), polar(t1, R + 0.12); b0, b1 = polar(t0, R - 0.5), polar(t1, R - 0.5)
        m.quad(V(p0[0], TDR - 0.3, p0[1]), V(p1[0], TDR - 0.3, p1[1]), V(a1[0], TDR - 0.3, a1[1]), V(a0[0], TDR - 0.3, a0[1]), C["joint"])
        m.quad(V(a0[0], TDR - 0.3, a0[1]), V(a1[0], TDR - 0.3, a1[1]), V(a1[0], TDR, a1[1]), V(a0[0], TDR, a0[1]), C["cap"])
        m.quad(V(a0[0], TDR, a0[1]), V(a1[0], TDR, a1[1]), V(b1[0], TDR, b1[1]), V(b0[0], TDR, b0[1]), tone(C["cap"], 5, 0.04))
        m.quad(V(b0[0], TDR, b0[1]), V(b1[0], TDR, b1[1]), V(b1[0], TDR - 0.8, b1[1]), V(b0[0], TDR - 0.8, b0[1]), C["roofw2"])
    # 지붕 바닥 (흰) — 둥근 판
    ctr = V(DC[0], TDR - 0.8, DC[1])
    for k in range(NSEG):
        b0, b1 = polar(ths[k], R - 0.5), polar(ths[k + 1], R - 0.5)
        m.tri(ctr, V(b1[0], TDR - 0.8, b1[1]), V(b0[0], TDR - 0.8, b0[1]), C["roofw"])
    # 동쪽 절반: 한 단 높은 초록 지붕 덩어리 (위성 사진)
    x0, x1, z0, z1 = 5.2, 17.8, -14.0, 13.0
    m.box(((x0 + x1) / 2, TDR - 0.8, (z0 + z1) / 2), (x1 - x0, 1.75, z1 - z0), C["roofw2"], top=C["roofg"])
    for k in range(6):
        zz = z0 + 1.5 + k * (z1 - z0 - 3) / 5
        m.box(((x0 + x1) / 2, TDR + 0.95, zz), (x1 - x0 - 1.0, 0.08, 0.3), C["roofg2"])
    m.box(((x0 + x1) / 2, TDR + 0.95, z0 + 0.15), (x1 - x0, 0.25, 0.3), C["cap"]); m.box(((x0 + x1) / 2, TDR + 0.95, z1 - 0.15), (x1 - x0, 0.25, 0.3), C["cap"])
    for x in (x0 + 0.15, x1 - 0.15): m.box((x, TDR + 0.95, (z0 + z1) / 2), (0.3, 0.25, z1 - z0), C["cap"])
    # 서쪽 큰 천창: 밝은 회색 틀 위에 밝은 유리 띠 셋 (위성: 지붕 서쪽의 긴 천창)
    sx0, sx1, sz0, sz1 = -10.0, -1.0, -4.5, 6.5
    m.box(((sx0 + sx1) / 2, TDR - 0.8, (sz0 + sz1) / 2), (sx1 - sx0, 0.55, sz1 - sz0), C["skyf"], top=C["skyf"])
    fw = 0.45; gw = (sx1 - sx0 - 4 * fw) / 3
    for k in range(3):
        xa = sx0 + fw + k * (gw + fw); xb = xa + gw; ya = TDR - 0.25; yc = TDR + 0.05
        for (za, zb) in ((sz0 + fw, sz1 - fw),):
            m.quad(V(xa, ya, za), V(xa, ya, zb), V((xa + xb) / 2, yc, zb), V((xa + xb) / 2, yc, za), C["skyl"])   # 낮은 박공 유리
            m.quad(V((xa + xb) / 2, yc, za), V((xa + xb) / 2, yc, zb), V(xb, ya, zb), V(xb, ya, za), dk(C["skyl"], 0.94))
            m.tri(V(xa, ya, za), V((xa + xb) / 2, yc, za), V(xb, ya, za), C["skyf"]); m.tri(V(xb, ya, zb), V((xa + xb) / 2, yc, zb), V(xa, ya, zb), C["skyf"])
        m.box(((xa + xb) / 2, yc - 0.02, (sz0 + sz1) / 2), (0.08, 0.06, sz1 - sz0 - 2 * fw), C["skyf"])           # 용마루 틀
    # 통신 안테나 (사진: 지붕 왼쪽 가운데)
    for k, (ax, az, h) in enumerate(((-4.0, 9.5, 3.4), (-0.5, 10.5, 4.2), (2.5, 9.0, 3.0), (-6.5, 8.0, 2.6))):
        y0 = TDR - 0.8
        m.box((ax, y0, az), (0.9, 0.3, 0.9), C["antenna2"])
        m.cyl((ax, az), 0.07, 0.06, y0 + 0.3, y0 + h, C["antenna"], seg=6)
        for s in range(3):
            a = s * 2.1 + k
            px, pz = ax + 0.22 * math.cos(a), az + 0.22 * math.sin(a)
            m.box((px, y0 + h - 1.3, pz), (0.28, 1.1, 0.12), C["antenna"], yaw=-a + math.pi / 2)
    m.box((1.0, TDR - 0.8, 12.0), (2.2, 1.2, 1.4), C["antenna2"], top=C["antenna"])          # 장비 함


def fins(m):
    """곡면 위쪽 흰 세로 날개: 차양 위부터 꼭대기 2 m 아래까지, 약 14° 간격."""
    for k in range(9):
        th = math.radians(150 - k * 13.5)
        if abs(th - TH_PIL) < math.radians(4): continue
        y0, y1 = Y_CAN + 0.5, TDR - 1.6
        p = polar(th, R + 0.38)
        m.box((p[0], y0, p[1]), (0.22, y1 - y0, 0.78), C["fin"], yaw=-th + math.pi / 2, top=C["fin2"])


def corten(m):
    """왼쪽 끝 녹슨 주황 판 기둥 (드럼보다 1.8 m 높음)."""
    p = polar(TH_PIL, R + 0.45); yaw = -TH_PIL + math.pi / 2
    y0 = E0 - 0.2; y1 = TDR + 1.8
    m.box((p[0], y0, p[1]), (2.2, y1 - y0, 1.0), C["corten"], yaw=yaw, top=C["corten2"])
    n = int((y1 - y0) / 1.2)
    t = np.array([math.cos(TH_PIL), math.sin(TH_PIL)]); s = np.array([-t[1], t[0]])
    for j in range(1, n + 1):                                                   # 판 이음줄 (가로)
        y = y0 + j * (y1 - y0) / (n + 1)
        q = np.array(p) + t * 0.505
        m.box((q[0], y, q[1]), (2.2, 0.05, 0.02), C["corten2"], yaw=yaw)
    for j in range(n + 1):                                                      # 판마다 조금 다른 녹색
        ya = y0 + j * (y1 - y0) / (n + 1); yb = ya + (y1 - y0) / (n + 1) - 0.05
        q = np.array(p) + t * 0.503
        for i, off in enumerate((-0.55, 0.55)):
            c = q + s * off
            m.box((c[0], ya + 0.03, c[1]), (1.05, yb - ya - 0.03, 0.01), tone(C["corten3"] if (i + j) % 2 else C["corten"], j * 3 + i, 0.03), yaw=yaw)


def entrance(m):
    """유리 자동문 두 쌍 + 옆 유리, 문 위 회색 간판(빈 판), 곡면 차양과 흰 원기둥, 입간판."""
    t0, t1 = TH_DOOR - math.radians(10.5), TH_DOOR + math.radians(10.5)
    n = 12; ths = np.linspace(t0, t1, n + 1)
    yt = E0 + 3.25
    for k in range(n):
        a, b = polar(ths[k], R - 0.35), polar(ths[k + 1], R - 0.35)
        m.quad(V(a[0], E0, a[1]), V(b[0], E0, b[1]), V(b[0], yt, b[1]), V(a[0], yt, a[1]), C["glass"] if k % 3 else C["glass2"])
        a2, b2 = polar(ths[k], R), polar(ths[k + 1], R)
        m.quad(V(a2[0], yt, a2[1]), V(b2[0], yt, b2[1]), V(b[0], yt, b[1]), V(a[0], yt, a[1]), C["joint"])
    for k in range(n + 1):                                                       # 멀리언
        p = polar(ths[k], R - 0.3); w = 0.12 if k in (0, n, 3, 6, 9) else 0.06
        m.box((p[0], E0, p[1]), (w, yt - E0, 0.14), C["mull"], yaw=-ths[k] + math.pi / 2)
    for frac in (0.0, 0.3):
        y = E0 + 2.55 + frac
        for k in range(n):
            a, b = polar(ths[k], R - 0.28), polar(ths[k + 1], R - 0.28)
            m.beam(V(a[0], y, a[1]), V(b[0], y, b[1]), 0.1, 0.08, C["mull"])
    for side in (t0, t1):                                                        # 문 옆 두께
        a, b = polar(side, R), polar(side, R - 0.35)
        m.quad(V(a[0], E0, a[1]), V(b[0], E0, b[1]), V(b[0], yt, b[1]), V(a[0], yt, a[1]), C["panel2"])
    # 간판 판 (곡면, 글자 없이)
    ths2 = np.linspace(TH_DOOR - math.radians(9.5), TH_DOOR + math.radians(9.5), 9)
    for k in range(8):
        a, b = polar(ths2[k], R + 0.18), polar(ths2[k + 1], R + 0.18)
        m.quad(V(a[0], yt + 0.08, a[1]), V(b[0], yt + 0.08, b[1]), V(b[0], yt + 0.72, b[1]), V(a[0], yt + 0.72, a[1]), C["sign"])
        c, d = polar(ths2[k + 1], R), polar(ths2[k], R)
        m.quad(V(a[0], yt + 0.72, a[1]), V(b[0], yt + 0.72, b[1]), V(c[0], yt + 0.72, c[1]), V(d[0], yt + 0.72, d[1]), C["sign2"])
        m.quad(V(a[0], yt + 0.08, a[1]), V(b[0], yt + 0.08, b[1]), V(c[0], yt + 0.08, c[1]), V(d[0], yt + 0.08, d[1]), C["sign2"])
    # 차양: 곡면 평판 (밑면 등), 앞 끝 테
    n = 24; ths3 = np.linspace(TH_CAN[0], TH_CAN[1], n + 1)
    for k in range(n):
        a0, a1 = polar(ths3[k], R + 0.05), polar(ths3[k + 1], R + 0.05)
        b0, b1 = polar(ths3[k], R_CAN), polar(ths3[k + 1], R_CAN)
        for y, col in ((Y_CAN + 0.42, C["canopy"]), (Y_CAN, C["canopy2"])):
            m.quad(V(a0[0], y, a0[1]), V(a1[0], y, a1[1]), V(b1[0], y, b1[1]), V(b0[0], y, b0[1]), col)
        m.quad(V(b0[0], Y_CAN, b0[1]), V(b1[0], Y_CAN, b1[1]), V(b1[0], Y_CAN + 0.42, b1[1]), V(b0[0], Y_CAN + 0.42, b0[1]), C["canopy"])
        if k % 3 == 1:                                                          # 밑면 등
            q = polar((ths3[k] + ths3[k + 1]) / 2, (R + R_CAN) / 2)
            m.cyl(q, 0.12, 0.12, Y_CAN - 0.03, Y_CAN, H("#fff6d8"), seg=6)
    for th in TH_CAN:                                                            # 차양 양 끝 면
        a, b = polar(th, R + 0.05), polar(th, R_CAN)
        m.quad(V(a[0], Y_CAN, a[1]), V(b[0], Y_CAN, b[1]), V(b[0], Y_CAN + 0.42, b[1]), V(a[0], Y_CAN + 0.42, a[1]), C["canopy"])
    cp = polar(TH_CAN[0] + math.radians(2.2), R_CAN - 0.55)                      # 흰 원기둥
    m.cyl(cp, 0.3, 0.3, gh(*cp) - 0.2, Y_CAN, C["col"], seg=16)
    m.cyl(cp, 0.38, 0.38, Y_CAN - 0.12, Y_CAN, C["canopy2"], seg=16)
    # 안내 입간판 (파랑·흰)
    kp = polar(TH_DOOR + math.radians(20), R + 0.9)
    m.box((kp[0], E0, kp[1]), (0.8, 2.0, 0.25), C["kiosk"], yaw=-(TH_DOOR + math.radians(20)) + math.pi / 2)
    kq = polar(TH_DOOR + math.radians(20), R + 1.03)
    m.box((kq[0], E0 + 0.3, kq[1]), (0.62, 1.5, 0.02), C["kioskw"], yaw=-(TH_DOOR + math.radians(20)) + math.pi / 2)


# ── 입구 마당 (계단 위 바닥) ─────────────────────────────────────────────────
def terrace_poly():
    """입구 바닥 테두리 (x, z): 드럼 앞 곡선 + 계단 위 끝 줄 + 차양 오른쪽 아래."""
    pts = []
    for th in np.linspace(math.radians(140), math.radians(40), 26): pts.append(polar(th, R - 0.05))
    pts += [polar(math.radians(40), R + 4.2), polar(math.radians(52), R + 5.0), (STEP_X[1] + 2.5, STEP_Z[0] + 0.6),
            (STEP_X[1], STEP_Z[0]), (STEP_X[0], STEP_Z[0]), (STEP_X[0] - 1.6, STEP_Z[0] - 0.8), polar(math.radians(140), R + 3.0)]
    return pts


def terrace(m):
    poly = terrace_poly()
    for a, b, c in earclip(poly):
        pa, pb, pc = poly[a], poly[b], poly[c]
        col = tone(mix(C["terr"], C["plaza2"], 0.4 * _soft(pa[0] * 3, pa[1] * 3, 0.6)), a * 3 + b, 0.02)
        m.tri(V(pa[0], E0, pa[1]), V(pb[0], E0, pb[1]), V(pc[0], E0, pc[1]), col)
    # 바닥 줄눈 (드럼과 나란한 고리)
    for r in np.arange(R + 1.2, R + 5.0, 1.2):
        ths = np.linspace(math.radians(52), math.radians(128), 30)
        for k in range(len(ths) - 1):
            a, b = polar(ths[k], r), polar(ths[k + 1], r)
            if max(a[1], b[1]) > STEP_Z[0] - 0.05 and STEP_X[0] < a[0] < STEP_X[1]: continue
            m.beam(V(a[0], E0 + 0.012, a[1]), V(b[0], E0 + 0.012, b[1]), 0.05, 0.01, C["joint2"])
    # 테두리 옹벽 (땅보다 높은 곳만)
    for k in range(26, len(poly)):
        p, q = poly[k], poly[(k + 1) % len(poly)]
        if p == (STEP_X[1], STEP_Z[0]) and q == (STEP_X[0], STEP_Z[0]): continue
        L = math.hypot(q[0] - p[0], q[1] - p[1]); n = max(1, int(L / 1.5))
        for i in range(n):
            a = (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n); b = (p[0] + (q[0] - p[0]) * (i + 1) / n, p[1] + (q[1] - p[1]) * (i + 1) / n)
            ya, yb = min(gh(*a), E0) - 0.3, min(gh(*b), E0) - 0.3
            m.quad(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], E0 + 0.25, b[1]), V(a[0], E0 + 0.25, a[1]), tone(C["stone"], i + k, 0.04))
            m.quad(V(a[0], E0 + 0.25, a[1]), V(b[0], E0 + 0.25, b[1]), V(b[0], E0 + 0.25, b[1]) + V(0, 0, 0), V(a[0], E0 + 0.25, a[1]), C["stone3"])


def steps(m):
    """화강석 계단 10단 + 스테인리스 난간 두 줄 + 왼쪽 비스듬한 돌 옆벽."""
    x0, x1 = STEP_X; z0, z1 = STEP_Z; tr = (z1 - z0) / NSTEP; rs = E0 / NSTEP
    for k in range(NSTEP):
        za = z1 - k * tr; zb = za - tr; y = rs * (k + 1)
        m.quad(V(x0, y, za), V(x1, y, za), V(x1, y, zb), V(x0, y, zb), tone(C["step"], k, 0.03))
        m.quad(V(x0, y - rs, za), V(x1, y - rs, za), V(x1, y, za), V(x0, y, za), C["riser"])
        m.box(((x0 + x1) / 2, y - 0.02, za - 0.03), (x1 - x0, 0.03, 0.06), C["step2"])
    for x in (x0, x1):
        m.quad(V(x, 0, z1), V(x, 0, z0), V(x, E0, z0), V(x, rs, z1), C["stone2"])
    # 난간 (기둥 + 손잡이 + 가운데 줄)
    for x in (-3.3, -1.9):
        pts = []
        for k in range(NSTEP + 1):
            z = z1 - k * tr - 0.05; y = rs * min(k + 0.5, NSTEP)
            pts.append((z, y))
        for k in range(0, NSTEP + 1, 3):
            z, y = pts[k]; m.cyl((x, z), 0.035, 0.035, y, y + 0.95, C["rail"], seg=6)
        m.beam(V(x, 0.95 + rs * 0.5, z1 - 0.05), V(x, E0 + 0.95, z0 - 0.05), 0.06, 0.06, C["rail"])
        m.beam(V(x, 0.5 + rs * 0.5, z1 - 0.05), V(x, E0 + 0.5, z0 - 0.05), 0.04, 0.04, C["rail"])
        m.beam(V(x, E0 + 0.95, z0 - 0.05), V(x, E0 + 0.95, z0 - 1.2), 0.06, 0.06, C["rail"])
        m.cyl((x, z0 - 1.2), 0.035, 0.035, E0, E0 + 0.95, C["rail"], seg=6)
    # 왼쪽 옆벽: 계단 위에서 아래로 비스듬히 내려오는 돌벽 + 왼쪽으로 이어지는 낮은 옹벽(초승달 동 앞)
    xa = x0 - 0.8
    top0, top1 = E0 + 0.95, 0.95
    m.quad(V(xa, 0, z1), V(xa, 0, z0 - 0.8), V(xa, top0, z0 - 0.8), V(xa, top1, z1), C["stone"])
    m.quad(V(x0, top1, z1), V(x0, top0, z0 - 0.8), V(xa, top0, z0 - 0.8), V(xa, top1, z1), C["stone3"])
    m.quad(V(x0, 0, z1), V(xa, 0, z1), V(xa, top1, z1), V(x0, top1, z1), C["stone2"])
    m.quad(V(x0, top1, z1), V(x0, top0, z0 - 0.8), V(x0, E0, z0 - 0.8), V(x0, rs, z1), C["stone2"])


def name_wall(m):
    """계단 오른쪽 낮은 회색 돌 이름 담 (글자 없이) — 앞에 회양목 덤불."""
    x0, x1, z = 7.6, 20.6, 25.0; h = 2.55
    m.box(((x0 + x1) / 2, -0.3, z), (x1 - x0, h + 0.3, 0.9), C["namewall"], top=C["stone3"])
    for k in range(int((x1 - x0) / 1.3)):                                        # 돌판 이음줄
        x = x0 + (k + 1) * 1.3
        m.box((x, 0.0, z + 0.455), (0.025, h - 0.05, 0.01), C["namewall2"])
    m.box(((x0 + x1) / 2, 0.85, z + 0.46), (x1 - x0 - 0.02, 0.025, 0.01), C["namewall2"])
    m.box((x0 + 6.8, 1.15, z + 0.47), (8.5, 0.95, 0.02), C["namewall2"])          # 빈 이름판 자리 (조금 진한 돌)


# ── 사무동 (유리 커튼월 3층) ───────────────────────────────────────────────────
def office(m):
    ring = osm_way(733386323)
    A = np.array([13.2, -15.0]); B = np.array([48.4, -8.2]); Cc = np.array([49.8, 1.3]); Dd = np.array([16.4, -2.5])
    ax = (B - A + Cc - Dd) / 2; L = np.linalg.norm(ax); ax /= L; nrm = np.array([-ax[1], ax[0]])   # nrm → 남쪽(앞)
    if nrm[1] < 0: nrm = -nrm
    w0 = float((A - Dd) @ nrm); mid = (A + Dd) / 2                              # 폭
    e0 = mid + ax * 3.5; e1 = (B + Cc) / 2                                       # 드럼 안에서 시작
    Lw = float(np.linalg.norm(e1 - e0)); Wd = abs(w0); yaw = math.atan2(-ax[1], ax[0])
    cen = (e0 + e1) / 2; y0 = E0 - 0.3; fl = 3.6; Ht = 3 * fl + 1.1
    m.box((cen[0], y0, cen[1]), (Lw, Ht + 0.3, Wd), C["office2"], yaw=yaw, top=C["roofw"])
    def F(s, o): q = e0 + ax * s + nrm * o; return q
    fo = Wd / 2 + 0.02
    # 남쪽(앞) 커튼월: 층마다 흰 띠 + 유리 + 세로 멀리언
    for fi in range(3):
        yb = E0 + fi * fl
        a, b = F(0, fo), F(Lw, fo)
        m.quad(V(a[0], yb + 0.9, a[1]), V(b[0], yb + 0.9, b[1]), V(b[0], yb + fl, b[1]), V(a[0], yb + fl, a[1]), C["ogl"] if fi % 2 else C["ogl2"])
        m.quad(V(a[0], yb, a[1]), V(b[0], yb, b[1]), V(b[0], yb + 0.9, b[1]), V(a[0], yb + 0.9, a[1]), C["ospan"])
        c0, c1 = F(0, fo + 0.18), F(Lw, fo + 0.18)
        m.beam(V(c0[0], yb + 0.9, c0[1]), V(c1[0], yb + 0.9, c1[1]), 0.36, 0.12, C["office"])
    n = int(Lw / 1.5)
    for k in range(n + 1):
        p = F(Lw * k / n, fo + 0.06)
        m.box((p[0], E0, p[1]), (0.08, 3 * fl, 0.14), C["mull"], yaw=yaw)
    a, b = F(-0.2, fo + 0.25), F(Lw + 0.2, fo + 0.25)
    m.beam(V(a[0], E0 + 3 * fl + 0.55, a[1]), V(b[0], E0 + 3 * fl + 0.55, b[1]), 0.5, 1.1, C["office"])     # 위 흰 테
    # 북쪽·동쪽 면: 띠창
    for fi in range(3):
        yb = E0 + fi * fl + 1.0
        a, b = F(0, -fo), F(Lw, -fo)
        m.quad(V(a[0], yb, a[1]), V(b[0], yb, b[1]), V(b[0], yb + 1.5, b[1]), V(a[0], yb + 1.5, a[1]), C["ogl2"])
        a, b = F(Lw + 0.02, -Wd / 2 + 0.8), F(Lw + 0.02, Wd / 2 - 0.8)
        m.quad(V(a[0], yb - 0.6, a[1]), V(b[0], yb - 0.6, b[1]), V(b[0], yb + 2.2, b[1]), V(a[0], yb + 2.2, a[1]), C["ogl"])
    # 옥상 설비
    for k, (s, o, w, d, h) in enumerate(((Lw * 0.55, -1.5, 4.0, 2.4, 1.4), (Lw * 0.72, 1.2, 2.5, 2.0, 1.1), (Lw * 0.86, -0.8, 3.0, 2.6, 1.6))):
        p = F(s, o); m.box((p[0], y0 + Ht + 0.3, p[1]), (w, h, d), C["ounit"], yaw=yaw, top=tone(C["ounit"], k, 0.08))
    # 동쪽 끝 초록 지붕(위성) + 남쪽 작은 흰 현관 덩어리
    p = F(Lw - 4.5, 0); m.box((p[0], y0 + Ht + 0.3, p[1]), (8.5, 0.12, Wd - 0.6), C["roofg"], yaw=yaw)
    p = F(Lw * 0.6, fo + 4.0); m.box((p[0], gh(*p) - 0.3, p[1]), (7.5, 3.9 - gh(*p) + 0.3 + E0 * 0, 8.0), C["office"], yaw=yaw, top=C["roofw"])
    q = F(Lw * 0.6, fo + 8.02); m.box((q[0], gh(*p), q[1]), (5.0, 2.6, 0.05), C["ogl"], yaw=yaw)
    # 드럼과 사무동 사이 연결 덩어리 (OSM 남동쪽 쐐기)
    m.box((17.8, E0 - 0.3, 5.0), (6.0, 7.6, 9.0), C["office2"], top=C["roofw2"])
    for k in range(2):
        m.box((20.82, E0 + 0.6 + k * 3.6, 5.0), (0.05, 2.0, 6.5), C["ogl2"])
    return yaw


def flagpoles(m):
    for k in range(4):
        x, z = 22.8 + k * 2.3, 11.6 + k * 0.4; y0 = gh(x, z)
        m.cyl((x, z), 0.22, 0.22, y0, y0 + 0.4, C["stone3"], seg=8)
        m.cyl((x, z), 0.07, 0.05, y0 + 0.4, y0 + 12.0, C["flagp"], seg=6)
        m.cyl((x, z), 0.09, 0.09, y0 + 12.0, y0 + 12.15, C["flagp"], seg=6)
        col = [C["flag1"], C["flag2"], C["flag1"], C["flag3"]][k]
        for i in range(4):                                                          # 살짝 휘날리는 깃발
            xa = x + 0.05 + i * 0.4; xb = xa + 0.4; wa = 0.12 * math.sin(i * 1.3); wb = 0.12 * math.sin((i + 1) * 1.3)
            m.quad(V(xa, y0 + 10.7, z + wa), V(xb, y0 + 10.75, z + wb), V(xb, y0 + 11.95, z + wb), V(xa, y0 + 11.9, z + wa), col)


# ── 서쪽 초승달 동 · 드럼 둘레 낮은 띠 ─────────────────────────────────────────
def west_wing(m):
    """드럼을 둘러싼 낮은 띠 지붕(풀 지붕) + 서쪽 초승달 동(땅에 반쯤 묻힘, 천창)."""
    # 둘레 띠 (북·서): 반지름 R ~ R + 4.8, 140° ~ 330°
    t0, t1 = math.radians(132), math.radians(338); n = 44; ths = np.linspace(t0, t1, n + 1)
    yr = E0 + 0.9
    for k in range(n):
        a0, a1 = polar(ths[k], R), polar(ths[k + 1], R); b0, b1 = polar(ths[k], R + 4.8), polar(ths[k + 1], R + 4.8)
        m.quad(V(a0[0], yr, a0[1]), V(a1[0], yr, a1[1]), V(b1[0], yr, b1[1]), V(b0[0], yr, b0[1]), tone(C["ringroof"] if k % 2 else C["ringroof2"], k, 0.05))
        c0, c1 = polar(ths[k], R + 5.0), polar(ths[k + 1], R + 5.0)
        ya, yb = min(gh(*c0), yr) - 0.5, min(gh(*c1), yr) - 0.5
        m.quad(V(b0[0], ya, b0[1]), V(b1[0], yb, b1[1]), V(b1[0], yr + 0.35, b1[1]), V(b0[0], yr + 0.35, b0[1]), C["crwall"])
        m.quad(V(b0[0], yr + 0.35, b0[1]), V(b1[0], yr + 0.35, b1[1]), V(c1[0], yr + 0.35, c1[1]), V(c0[0], yr + 0.35, c0[1]), C["stone3"])
    # 초승달 동: 반지름 R + 5 ~ R + 17.5, 126° ~ 202°
    t0, t1 = math.radians(126), math.radians(201); n = 30; ths = np.linspace(t0, t1, n + 1)
    r0, r1 = R + 5.0, R + 17.6; yr = E0 + 0.55
    for k in range(n):
        a0, a1 = polar(ths[k], r0), polar(ths[k + 1], r0); b0, b1 = polar(ths[k], r1), polar(ths[k + 1], r1)
        for j in range(4):
            f0, f1 = j / 4, (j + 1) / 4
            p0 = (a0[0] + (b0[0] - a0[0]) * f0, a0[1] + (b0[1] - a0[1]) * f0); p1 = (a1[0] + (b1[0] - a1[0]) * f0, a1[1] + (b1[1] - a1[1]) * f0)
            q0 = (a0[0] + (b0[0] - a0[0]) * f1, a0[1] + (b0[1] - a0[1]) * f1); q1 = (a1[0] + (b1[0] - a1[0]) * f1, a1[1] + (b1[1] - a1[1]) * f1)
            col = C["cres"] if (j + k) % 2 else C["cres2"]
            if j == 2 and 6 <= k <= 22: col = C["skyl"]                             # 유리 천창 띠
            m.quad(V(p0[0], yr, p0[1]), V(p1[0], yr, p1[1]), V(q1[0], yr, q1[1]), V(q0[0], yr, q0[1]), tone(col, k * 5 + j, 0.03))
        # 바깥 벽(비탈에 묻힘) + 안쪽 벽(띠 지붕 쪽)
        ya, yb = gh(*b0) - 0.4, gh(*b1) - 0.4
        m.quad(V(b0[0], ya, b0[1]), V(b1[0], yb, b1[1]), V(b1[0], yr + 0.45, b1[1]), V(b0[0], yr + 0.45, b0[1]), C["crwall"])
        e0, e1 = polar(ths[k], r1 + 0.3), polar(ths[k + 1], r1 + 0.3)
        m.quad(V(b0[0], yr + 0.45, b0[1]), V(b1[0], yr + 0.45, b1[1]), V(e1[0], yr + 0.45, e1[1]), V(e0[0], yr + 0.45, e0[1]), C["stone3"])
    for th in (t0, t1):                                                          # 끝 벽 (남쪽 끝은 광장을 보는 돌벽)
        a, b = polar(th, r0), polar(th, r1 + 0.3)
        ya = min(gh(*a), 0.0 if th == t0 else gh(*a)) - 0.5; yb = min(gh(*b), 0.0 if th == t0 else gh(*b)) - 0.5
        m.quad(V(a[0], ya, a[1]), V(b[0], yb, b[1]), V(b[0], yr + 0.45, b[1]), V(a[0], yr + 0.45, a[1]), C["stone"])
    for k, f in enumerate((0.25, 0.42, 0.59)):                                   # 둥근 천창 셋
        th = t0 + (t1 - t0) * (0.55 + f * 0.6); p = polar(th, r0 + 9.0)
        m.cyl(p, 0.95, 0.95, yr, yr + 0.3, C["cap"], seg=14)
        m.cyl(p, 0.9, 0.0, yr + 0.3, yr + 0.85, C["dome"], seg=14)
    # 초승달 동 남쪽 끝에서 계단까지 낮은 옹벽 (사진 왼쪽 낮은 돌담 위 화단)
    a = polar(t0, r1 + 0.3); b = (STEP_X[0] - 0.8, STEP_Z[1])
    n = 8
    for i in range(n):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
        m.quad(V(p[0], -0.3, p[1]), V(q[0], -0.3, q[1]), V(q[0], 1.5, q[1]), V(p[0], 1.5, p[1]), tone(C["stone"], i, 0.04))
        m.quad(V(p[0], 1.5, p[1]), V(q[0], 1.5, q[1]), V(q[0], 1.5, q[1] - 0.5), V(p[0], 1.5, p[1] - 0.5), C["stone3"])


PAV_C = np.array([25.2, 29.3]); PAV_L = np.array([0.461, 0.889]); PAV_W = np.array([0.889, -0.461]); PAV_HL, PAV_HW = 7.7, 4.9


def in_pav(x, z, pad_=0.0):
    d = np.array([x, z]) - PAV_C
    return abs(d @ PAV_L) < PAV_HL + pad_ and abs(d @ PAV_W) < PAV_HW + pad_


def pavilion(m):
    """남동쪽 낮은 전시관 (위성: 비스듬히 놓인 10 x 15.4 m, 어두운 지붕 + 남쪽 끝 흰 지붕)."""
    ht = 2.7
    def P(l, w, y): q = PAV_C + PAV_L * l + PAV_W * w; return V(q[0], y, q[1])
    hl, hw = PAV_HL, PAV_HW
    corners = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
    for k in range(4):                                                         # 벽: 아래 띠 + 유리 + 위 띠
        (la, wa), (lb, wb) = corners[k], corners[(k + 1) % 4]
        L = math.hypot(lb - la, wb - wa); n = max(2, int(L / 1.6))
        m.quad(P(la, wa, -0.3), P(lb, wb, -0.3), P(lb, wb, 0.25), P(la, wa, 0.25), C["pav2"])
        m.quad(P(la, wa, 0.25), P(lb, wb, 0.25), P(lb, wb, ht - 0.5), P(la, wa, ht - 0.5), C["glass2"])
        m.quad(P(la, wa, ht - 0.5), P(lb, wb, ht - 0.5), P(lb, wb, ht), P(la, wa, ht), C["pav2"])
        nl, nw = (wb - wa) / L, -(lb - la) / L                                  # 바깥 방향 (l, w)
        for i in range(1, n):
            f = i / n; l = la + (lb - la) * f + nl * 0.05; w = wa + (wb - wa) * f + nw * 0.05
            a, b = P(l, w, 0.25), P(l, w, ht - 0.5)
            m.beam(a, b, 0.09, 0.09, C["mull"])
    m.quad(P(-hl, -hw, ht), P(-hl, hw, ht), P(hl - 4.0, hw, ht), P(hl - 4.0, -hw, ht), C["pav"])           # 어두운 지붕
    m.quad(P(hl - 4.0, -hw, ht), P(hl - 4.0, hw, ht), P(hl, hw, ht), P(hl, -hw, ht), C["pav2"])            # 남쪽 끝 흰 지붕
    m.beam(P(-hl + 1.5, 0.0, ht + 0.12), P(hl - 5.5, 0.0, ht + 0.12), 1.4, 0.24, C["skyl"])     # 가운데 긴 유리 천창 하나
    m.beam(P(-hl + 1.5, 0.0, ht + 0.05), P(hl - 5.5, 0.0, ht + 0.05), 1.7, 0.12, C["skyf"])
    for (l, w) in corners:                                                     # 지붕 테
        pass
    for k in range(4):
        (la, wa), (lb, wb) = corners[k], corners[(k + 1) % 4]
        m.beam(P(la, wa, ht + 0.1), P(lb, wb, ht + 0.1), 0.25, 0.25, C["pav2"])


def round_garden(m, rng):
    cx, cz, r = 39.0, 17.5, 5.0; y0 = gh(cx, cz)
    m.cyl((cx, cz), r, r, y0 - 0.2, y0 + 0.45, C["stone3"], seg=28, top=C["soil"])
    m.cyl((cx, cz), r - 0.25, r - 0.25, y0 + 0.45, y0 + 0.5, C["soil"], seg=28)
    for k in range(14):
        a = k * 2 * math.pi / 14; rr = r - 1.0
        pad(m, cx + rr * math.cos(a), y0 + 0.75, cz + rr * math.sin(a), 0.7, 0.45, mix(C["box"], C["flower"], 0.35 if k % 3 == 0 else 0), rng)
    korean_pine(m, cx, cz, y0 + 0.5, 4.4, rng)


# ── 땅·나무·주차장 ────────────────────────────────────────────────────────────
def in_plaza(x, z):
    return z > STEP_Z[1] - 0.05 and -28 < x < 9.0 or (z > 47 and -12 < x < 40) or (STEP_X[1] < x < 9.0 and z > 21.0)


def parking_poly():
    try: return [tuple(p) for p in osm_way(1312257382)]
    except KeyError: return []


FADE0 = 0.895                                    # 여기부터 가장자리까지(약 7 m) 지도 바탕색으로 스며듦


def plaza_poly():
    from shapely.geometry import box as sbox
    from shapely.ops import unary_union
    return unary_union([sbox(-28.0, STEP_Z[1], 9.0, 47.0), sbox(-12.0, 47.0, 40.0, 80.0), sbox(STEP_X[1], 21.0, 9.0, STEP_Z[1] + 0.01)])


def plate_inner(f):
    from shapely.geometry import Polygon
    return Polygon([(GC[0] + f * ground_r(t) * math.cos(t), GC[1] + f * ground_r(t) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)])


def surface(m, geom, lift, colf, cell=3.0):
    """도형(shapely)을 3 m 칸으로 잘라 땅 높이를 따라 깔아요 — 가장자리가 또렷한 포장면."""
    from shapely.geometry import box as sbox, Polygon
    x0, z0, x1, z1 = geom.bounds
    for i in range(int((x1 - x0) / cell) + 1):
        for j in range(int((z1 - z0) / cell) + 1):
            c = sbox(x0 + i * cell, z0 + j * cell, x0 + (i + 1) * cell, z0 + (j + 1) * cell).intersection(geom)
            for p in (c.geoms if hasattr(c, "geoms") else [c]):
                if p.is_empty or p.geom_type != "Polygon" or p.area < 0.01: continue
                pts = list(Polygon(p.exterior).simplify(0.02).exterior.coords)[:-1]
                if len(pts) < 3: continue
                for t in earclip(pts):
                    if len(t) != 3: continue
                    a, b, cc = (pts[k] for k in t)
                    q = [V(a[0], gh(*a) + lift, a[1]), V(b[0], gh(*b) + lift, b[1]), V(cc[0], gh(*cc) + lift, cc[1])]
                    if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0: q = [q[0], q[2], q[1]]
                    m.tri(*q, colf((a[0] + b[0] + cc[0]) / 3, (a[1] + b[1] + cc[1]) / 3))


def ground(m):
    from shapely.geometry import Polygon
    pk = parking_poly()
    inner = plate_inner(FADE0 - 0.01)
    def col(x, z, t):
        if in_plaza(x, z): base = mix(C["plaza"], C["plaza2"], 0.5 * _soft(x * 2.5, z * 2.5, 0.6))
        elif in_lawn(x, z): base = mix(C["lawn"], C["lawn3"], 0.5 * _soft(x * 1.5, z * 1.5, 0.7))
        else:
            h = hill(x, z)
            base = mix(C["forest"], C["forest2"], _soft(x, z, 0.8)) if h > E0 + 0.8 or x < -24 else mix(C["lawn2"], C["dirt"], 0.35 * _soft(x * 2, z * 2, 0.7))
        return mix(base, MAPBG, float(np.clip((t - FADE0) / (1 - FADE0), 0, 1)) ** 1.2 * 0.95)
    th = np.linspace(0, 2 * math.pi, 97)
    rs = np.concatenate([np.linspace(0, FADE0, 19), [0.93, 0.965, 1.0]])
    def P(i, j):
        r = ground_r(th[j]) * rs[i]; x, z = GC[0] + r * math.cos(th[j]), GC[1] + r * math.sin(th[j])
        y = gh(x, z) - (0.3 * ((rs[i] - 0.93) / 0.07) if rs[i] > 0.93 else 0)       # 가장자리만 살짝 낮춤 (옆벽 없음)
        return V(x, y + 0.02, z), rs[i]
    def inside_bldg(x, z):
        return math.hypot(x - DC[0], z - DC[1]) < R - 0.5
    from shapely.geometry import Point, Polygon as _Poly
    paved = plaza_poly().intersection(inner)
    if pk: paved = paved.union(_Poly(pk).buffer(0).intersection(inner))
    paved_in = paved.buffer(-0.05)
    for i in range(len(rs) - 1):
        for j in range(len(th) - 1):
            q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]
            cx = sum(p[0][0] for p in q) / 4; cz = sum(p[0][2] for p in q) / 4
            if inside_bldg(cx, cz): continue
            if all(paved_in.contains(Point(p[0][0], p[0][2])) for p in q): continue   # 포장면 밑 땅은 빼요 (그림자 얼룩 방지)
            n0 = len(m.p)
            for p, t in q:
                m.p.append(p); m.c.append(col(p[0], p[2], t))
            if i == 0: m.i += [n0, n0 + 2, n0 + 3]
            else: m.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]
    # 앞 광장: 가장자리가 또렷한 연회색 블록 포장면 + 줄눈 (2.4 m)
    pz = plaza_poly().intersection(inner)
    surface(m, pz, 0.05, lambda x, z: mix(C["plaza"], C["plaza2"], 0.45 * _soft(x * 2.5, z * 2.5, 0.6)))
    for k in range(-11, 4):
        x = k * 2.4
        m.beam(V(x, 0.065, STEP_Z[1] + 0.3), V(x, 0.065, 46.8), 0.05, 0.012, C["joint2"])
    for k in range(8):
        z = STEP_Z[1] + 2.4 * (k + 1)
        m.beam(V(-27.0, 0.065, z), V(8.6, 0.065, z), 0.05, 0.012, C["joint2"])
    m.beam(V(8.8, 0.1, 25.5), V(8.8, 0.1, 47.0), 0.25, 0.16, C["stone3"])            # 광장 가장자리 연석 (잔디 쪽)
    m.beam(V(-12.0, 0.1, 47.0), V(-28.0, 0.1, 47.0), 0.25, 0.14, C["stone3"])
    # 주차장: 따로 깐 아스팔트 면 (가장자리 또렷) + 연석 + 주차 칸 선
    if pk:
        pp = Polygon(pk).buffer(0).intersection(inner).difference(plaza_poly())
        surface(m, pp, 0.09, lambda x, z: mix(C["asph"], C["asph2"], 0.5 * _soft(x * 2, z * 2, 0.6)))
        for g in (pp.geoms if hasattr(pp, "geoms") else [pp]):
            if g.is_empty or g.geom_type != "Polygon": continue
            ring = list(g.exterior.coords)
            for a, b in zip(ring, ring[1:]):
                if math.dist(a, b) < 0.3 or edge_t(*a) > FADE0 - 0.02: continue
                m.beam(V(a[0], gh(*a) + 0.1, a[1]), V(b[0], gh(*b) + 0.1, b[1]), 0.2, 0.12, C["stone3"])
        bx0, bz0, bx1, bz1 = pp.bounds
        from shapely.geometry import Point
        for k in range(16):
            x = bx0 + 2 + k * 2.6
            if x > bx1 - 1: break
            for zc in (bz0 + 3.2, bz0 + 12.0):
                if pp.contains(Point(x, zc - 2.4)) and pp.contains(Point(x, zc + 2.4)):
                    m.beam(V(x, gh(x, zc) + 0.075, zc - 2.4), V(x, gh(x, zc) + 0.075, zc + 2.4), 0.1, 0.01, C["pline"])


def rock(m, x, z, r, rng):
    y0 = gh(x, z); n = 7; ph = rng.uniform(0, 6.28)
    rings = []
    for yy, rr in ((-0.2, 0.85), (0.25, 1.0), (0.65, 0.78), (0.95, 0.35)):
        rings.append([V(x + r * rr * rng.uniform(0.85, 1.12) * math.cos(ph + 2 * math.pi * k / n), y0 + r * 0.8 * yy,
                        z + r * rr * 0.8 * rng.uniform(0.85, 1.12) * math.sin(ph + 2 * math.pi * k / n)) for k in range(n)])
    for b in range(3):
        for k in range(n):
            k2 = (k + 1) % n; m.quad(rings[b][k], rings[b][k2], rings[b + 1][k2], rings[b + 1][k], tone(C["rock"] if b < 2 else C["rock2"], k + b * 7, 0.06))
    top = V(x, y0 + r * 0.82, z)
    for k in range(n): m.tri(rings[3][k], rings[3][(k + 1) % n], top, C["rock"])


def korean_pine(m, x, z, y0, h, rng):
    """손질한 우리 소나무 (가벼운 판): 굽은 붉은 줄기 + 층층 잎 방석 일곱 개."""
    lean = rng.uniform(-0.8, 0.8, 2); bark = H("#7d5a3e") if rng.random() < 0.5 else H("#6a4b35")
    def tr(t): return V(x + lean[0] * t ** 1.5 + 0.3 * math.sin(t * 4), y0 + h * 0.82 * t, z + lean[1] * t ** 1.5)
    ts = (0.0, 0.35, 0.7, 1.0)
    for a, b in zip(ts, ts[1:]): m.beam(tr(a), tr(b), 0.4 - 0.2 * a, 0.4 - 0.2 * a, bark)
    cols = [H(c) for c in ("#2c5730", "#36663a", "#2a4f2c", "#3f7440")]
    for li, (fy, npad, fr) in enumerate(((0.45, 3, 0.9), (0.66, 2, 0.6), (0.86, 1, 0.0))):
        a0 = rng.uniform(0, 2 * math.pi)
        for k in range(npad):
            ang = a0 + 2 * math.pi * k / npad; base = tr(fy - 0.08); rr = h * 0.36 * fr
            tip = V(base[0] + math.cos(ang) * rr, y0 + h * fy, base[2] + math.sin(ang) * rr)
            if rr > 0: m.beam(base, tip - V(0, 0.15, 0), 0.14, 0.14, bark)
            pr = h * (0.2 if li < 2 else 0.17)
            pad(m, tip[0], tip[1], tip[2], pr, pr * 0.6, tone(cols[(li + k) % 4], int(rng.integers(999)), 0.06), rng, seg=6)


def forest_tree(m, x, z, y0, h, rng):
    """비탈 숲 나무 (가벼운 판): 줄기 + 둥근 잎 방석 둘."""
    leaf = [H(c) for c in ("#4f7f3a", "#5d8c44", "#46733a", "#6a9650")]
    m.beam(V(x, y0 - 0.2, z), V(x, y0 + h * 0.55, z), 0.32, 0.32, H("#6a4b35"))
    r = h * 0.27; c = tone(leaf[int(rng.integers(4))], int(rng.integers(999)), 0.06)
    blob(m, x, y0 + h * 0.62, z, r, c, seg=6)
    blob(m, x + rng.uniform(-0.7, 0.7), y0 + h * 0.86, z + rng.uniform(-0.7, 0.7), r * 0.72, tone(c, 7, 0.08), seg=6)


def plants(m, rng):
    # 손질한 소나무: 사진 왼쪽 무리, 이름 담 뒤 잔디, 오른쪽 둔덕
    pines = [(-24.0, 24.0, 6.5), (-29.0, 19.0, 7.0), (-21.0, 29.5, 5.6), (-33.0, 27.0, 6.2), (-15.5, 23.0, 5.0),
             (11.5, 21.8, 7.2), (15.5, 20.0, 6.8), (19.0, 22.0, 7.6), (24.0, 19.5, 6.5), (31.0, 21.5, 7.0),
             (35.5, 26.0, 6.4), (37.0, 31.5, 6.0), (42.0, 26.0, 6.8), (13.5, 33.5, 5.5), (40.5, 37.5, 6.0), (17.0, 40.0, 5.4)]
    for (x, z, h) in pines:
        korean_pine(m, x, z, gh(x, z), h, rng)
    # 회양목 덤불 (이름 담 앞, 둔덕 위)
    for k in range(9):
        x = 9.5 + k * 1.3; z = 26.2 + 0.25 * math.sin(k)
        pad(m, x, gh(x, z) + 0.35, z, 0.85, 0.55, tone(C["box"], k, 0.08), rng)
    for (x, z) in ((14.5, 27.5), (17.0, 34.5), (35.5, 34.0), (21.5, 20.0), (44.0, 33.5), (33.0, 23.5), (12.0, 30.5)):
        pad(m, x, gh(x, z) + 0.4, z, 1.2, 0.7, tone(C["box2"], int(x), 0.08), rng)
    rock(m, 15.0, 28.6, 1.2, rng); rock(m, 17.6, 31.0, 1.5, rng)                 # 사진: 이름 담 오른쪽 잔디 위 바위 둘
    # 비탈 숲 (북·서) — 가장자리 쪽 나무
    for k in range(48):
        a = rng.uniform(math.radians(150), math.radians(360 + 25)); rr = rng.uniform(0.5, 0.84) * ground_r(a)
        x, z = GC[0] + rr * math.cos(a), GC[1] + rr * math.sin(a)
        if math.hypot(x - DC[0], z - DC[1]) < R + 19 or in_plaza(x, z) or in_lawn(x, z): continue
        if 12 < x < 55 and -20 < z < 6: continue                                   # 사무동 자리
        if rng.random() < 0.25: korean_pine(m, x, z, gh(x, z), rng.uniform(6.5, 9.0), rng)
        else: forest_tree(m, x, z, gh(x, z), rng.uniform(7.0, 10.0), rng)


def build():
    m = GridMesh(); rng = np.random.default_rng(2008)
    drum(m); fins(m); corten(m); entrance(m)
    terrace(m); steps(m); name_wall(m)
    office(m); flagpoles(m); west_wing(m); pavilion(m); round_garden(m, rng)
    plants(m, rng)
    presplit(m)
    g = Mesh(); ground(g)                                  # 땅은 잘게 나누지 않고 (굽기 단계가 필요한 만큼 나눠요)
    n0 = len(m.p); m.p = list(m.p) + list(g.p); m.c = list(m.c) + list(g.c); m.i = list(m.i) + [n0 + i for i in g.i]
    crop = os.environ.get("CROP")
    if crop:
        cx, cz, cr = map(float, crop.split(","))
        P = np.array(m.p, float); I = np.array(m.i).reshape(-1, 3); cen = P[I].mean(1)
        keep = np.hypot(cen[:, 0] - cx, cen[:, 2] - cz) < cr; m.i = I[keep].ravel().tolist()
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "emigration-museum", "emigration-museum.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    m = build()
    print("tris", len(m.i) // 3)
    os.environ.setdefault("GLB_BAKE_LMAX", "3.2")          # 넓은 땅판을 굽기 단계가 너무 잘게 나누지 않게 (파일 크기)
    save_small(m, out, "emigration-museum")
