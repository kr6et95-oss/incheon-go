"""월미바다열차(2019년 10월 8일 개통)를 코드로 만듭니다. (AI 생성 아님)

월미도를 한 바퀴 도는 6.1 km 고가 철길과 역 네 곳(월미바다역·월미공원역·월미문화의거리역·박물관역),
두 칸짜리 작은 열차 세 대를 나타내요. 월미바다역(인천역 옆)에서 월미공원역까지 약 1.2 km 는
가는 길·오는 길 두 줄이 나란히 가고, 나머지는 한 방향으로 섬을 도는 한 줄이에요.

생김새 (사진 참고):
  - 철길: 파란 강철 상자 보 위에 회색 바닥판(대피 통로)과 양쪽 난간, 가운데 레일 세 줄. 크림색 둥근 기둥(약 30 m 마다).
  - 열차: 두 칸 한 편성, 길이 15.3 m · 폭 2.39 m · 높이 3.54 m (인천교통공사). 흰 차체에 주황 테두리,
    아랫부분은 하늘색, 짙은 큰 창, 가운데 두 짝 미닫이문, 지붕 위 주황 상자. 전기선 없이 배터리로 달려요.
  - 월미바다역: 베이지색 판을 두른 건물 + 유리 탑. 다른 역은 철길 높이에 승강장이 있는 2~3층 역사(어림 모양).
참고 자료 (치수·높이는 어림값):
  - 철길 선: OpenStreetMap way 513111177 (railway=monorail, 월미바다열차, ODbL). tools/ref/wolmi-osm.json
    역 자리: node 7868287706(박물관)·7868287707(월미문화의거리)·9528946050(월미공원), way 555922673(월미바다역)
  - 높이: 땅에서 7~18 m (인천시·언론 보도). 구간별 높이는 어림이에요.
  - 차량 크기: 인천교통공사 월미바다열차 시설 안내.
  - 모양 참고 사진(모델에 넣지 않음): 위키미디어 공용 "Wolmi Sea Train Car.jpg"(CC BY-SA 4.0),
    "Wolmi Sea Train.jpg"(공공누리 1유형), "월미바다역 Wolmibada Station.jpg"(CC BY-SA 4.0),
    "Walmido promenade.jpg"(CC BY-SA 4.0), "Wolmi Eunha Rail 1.jpg"(CC BY-SA 3.0).
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center (월미공원역).
사용: python tools/make_wolmi_sea_train.py assets/wolmi-sea-train/wolmi-sea-train.glb
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix, save_tiles
from figures import flat, superellipse

HERE = os.path.dirname(os.path.abspath(__file__))
LON0, LAT0 = 126.6061084, 37.4763533                      # 월미공원역
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110540
def P(lon, lat): return np.array([(lon - LON0) * KX, -(lat - LAT0) * KY])

E = {e["id"]: e for e in json.load(open(os.path.join(HERE, "ref", "wolmi-osm.json"), encoding="utf-8"))["elements"]}
RAW = np.array([P(q["lon"], q["lat"]) for q in E[513111177]["geometry"]])

C = {k: hexcol(v) for k, v in dict(
    girder="#2f7fd0", girder2="#2669b3", girder3="#3d8fe0", deck="#9aa1a6", deck2="#868d93", rail="#6d7378", rail2="#c4c9cc",
    hand="#c9ced2", pier="#e8dfc6", pier2="#d6cbae", cap="#ddd2b6", foot="#b8b2a4",
    white="#f4f5f3", white2="#e3e6e6", orange="#ff7a1e", orange2="#e8641a", sky="#5cc3f0", sky2="#47b2e6",
    win="#1d2a33", win2="#2a3944", frame="#d9dddd", under="#5a6066", lamp="#fff2c4", red="#d8402f", yellow="#ffd23a",
    beige="#d9c6a8", beige2="#c8b291", beige3="#e7d9c0", glass="#5d8fa6", glass2="#4b7c94", mull="#e9ecec",
    station="#ebe6dc", station2="#d6d0c4", roof="#f1f2f0", green="#6e9e4f", green2="#88b562", brown="#8a6a4e", brown2="#a5825f",
    sign="#1e4fa0", signw="#f6f7f8", dark="#3a4046", plat="#b9b4aa")
.items()}

# ── 철길 선: 2 m 마다 다시 찍고 부드럽게 ─────────────────────────────────
def resample(pts, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s = np.arange(0, d[-1], step); s = np.r_[s, d[-1]]
    return np.c_[np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])]
def smooth(pts, k=4, it=3):
    q = pts.copy()
    for _ in range(it):
        r = q.copy()
        for i in range(k, len(q) - k): r[i] = q[i - k:i + k + 1].mean(0)
        q = r
    return q
T = smooth(resample(RAW, 2.0))
S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; LEN = S[-1]
TAN = np.gradient(T, axis=0); TAN /= np.linalg.norm(TAN, axis=1)[:, None]
SIDE = np.c_[-TAN[:, 1], TAN[:, 0]]                           # 왼쪽(진행 방향 기준)
def at(s):
    i = int(np.clip(np.searchsorted(S, s), 1, len(S) - 1)); f = (s - S[i - 1]) / max(S[i] - S[i - 1], 1e-6)
    p = T[i - 1] * (1 - f) + T[i] * f; t = TAN[i - 1] * (1 - f) + TAN[i] * f; t /= np.linalg.norm(t)
    return p, t, np.array([-t[1], t[0]])

ST = {"bada": 26.0, "park": 1195.0, "culture": 1999.0, "museum": 2955.0, "park2": 4887.0}
RET = 4860.0                                                  # 이 뒤로는 오는 길(가는 길과 나란히)

# 높이(땅에서 레일 바닥판까지): 7~18 m 사이 어림. 역에서는 승강장 높이로 맞춰요.
HCTRL = [(0, 12.5), (180, 12.5), (420, 14.5), (800, 15.5), (1080, 12.5), (1300, 12.5), (1520, 16.5), (1760, 13.5), (1999, 11.0),
         (2250, 9.0), (2600, 8.5), (2860, 10.5), (3050, 10.5), (3350, 8.5), (3800, 9.5), (4300, 11.0), (4700, 12.5), (RET, 12.5)]
def h_out(s): return float(np.interp(s, [a for a, _ in HCTRL], [b for _, b in HCTRL]))
OUT_IDX = np.nonzero(S < RET - 20)[0]
def height(s):
    if s < RET: return h_out(s)
    p, _, _ = at(s); j = OUT_IDX[np.argmin(np.linalg.norm(T[OUT_IDX] - p, axis=1))]
    w = float(np.clip((s - RET) / 60, 0, 1)); return h_out(RET) * (1 - w) + h_out(S[j]) * w
H = np.array([height(s) for s in S])
for _ in range(6): H[1:-1] = (H[:-2] + H[1:-1] * 2 + H[2:]) / 4    # 오르내림을 부드럽게
def h_at(s): return float(np.interp(s, S, H))

m = Mesh()                     # 철길·기둥·역 (멀리까지 보여요)
mt = Mesh()                    # 열차

# ── 철길: 파란 상자 보 + 회색 바닥판 + 레일 + 난간 ─────────────────────────
GW, GT, GB = 1.5, -0.28, -1.65              # 보 폭, 보 위(바닥판 아래), 보 밑
DW = 3.5                                    # 바닥판 폭
def secpt(p, sd, lat, y): return np.array([p[0] + sd[0] * lat, y, p[1] + sd[1] * lat])
def ring_quads(mm, A, B, cols):
    n = len(A)
    for j in range(n):
        c = cols[j] if isinstance(cols, list) else cols
        if c is None: continue
        mm.quad(A[j], B[j], B[(j + 1) % n], A[(j + 1) % n], c)
STATIONS_S = [(ST["bada"] - 30, ST["bada"] + 60), (ST["park"] - 32, ST["park"] + 32), (ST["culture"] - 28, ST["culture"] + 28),
              (ST["museum"] - 30, ST["museum"] + 30), (ST["park2"] - 32, ST["park2"] + 32), (LEN - 60, LEN + 5)]
def in_station(s, pad=0): return any(a - pad <= s <= b + pad for a, b in STATIONS_S)

STEP = 3.0
ss = np.arange(0, LEN, STEP); ss = np.r_[ss, LEN]
prev = None
for k, s in enumerate(ss):
    p, t, sd = at(s); h = h_at(s)
    sec = {
        "g": [secpt(p, sd, -GW / 2, h + GB), secpt(p, sd, GW / 2, h + GB), secpt(p, sd, GW / 2, h + GT), secpt(p, sd, -GW / 2, h + GT)],
        "d": [secpt(p, sd, -DW / 2, h - 0.28), secpt(p, sd, DW / 2, h - 0.28), secpt(p, sd, DW / 2, h), secpt(p, sd, -DW / 2, h)],
        "r": [[secpt(p, sd, l - 0.09, h), secpt(p, sd, l + 0.09, h), secpt(p, sd, l + 0.09, h + hh), secpt(p, sd, l - 0.09, h + hh)]
              for l, hh in ((-0.78, 0.16), (0.0, 0.32), (0.78, 0.16))],
        "h": [[secpt(p, sd, sg * (DW / 2 - 0.06), h + y) for y in (0.55, 0.6, 1.05, 1.12)] for sg in (-1, 1)],
    }
    if prev is not None:
        a = prev
        ring_quads(m, a["g"], sec["g"], [C["girder2"], C["girder"], None, C["girder"]])          # 보: 밑면 짙게, 옆면 파랗게
        ring_quads(m, a["d"], sec["d"], [C["deck2"], C["deck2"], C["deck"], C["deck2"]])         # 바닥판
        for ra, rb in zip(a["r"], sec["r"]):
            ring_quads(m, ra, rb, [None, C["rail"], C["rail2"], C["rail"]])
        if not in_station(s):
            for ha, hb in zip(a["h"], sec["h"]):                                                      # 난간 가로대 두 줄
                m.quad(ha[0], hb[0], hb[1], ha[1], C["hand"]); m.quad(ha[2], hb[2], hb[3], ha[3], C["hand"])
    if k % 2 == 0 and not in_station(s):                                                              # 난간 기둥 6 m 마다
        for sg in (-1, 1):
            a = secpt(p, sd, sg * (DW / 2 - 0.06), h); m.beam(a, a + [0, 1.12, 0], 0.06, 0.06, C["hand"])
    if k % 4 == 0:                                                                                    # 바닥판 받침 까치발
        for sg in (-1, 1):
            m.beam(secpt(p, sd, sg * GW / 2, h + GT - 0.5), secpt(p, sd, sg * (DW / 2 - 0.15), h - 0.3), 0.12, 0.12, C["girder3"])
    # (다듬기) 사진처럼 바닥판 가장자리에 파란 턱(바깥 면) + 흰 갓돌, 보 밑 날개판, 난간 아래 걸레받이, 6 m 마다 보 옆 보강살
    sec["e"] = [[secpt(p, sd, sg * (DW / 2 + 0.03), h - 0.62), secpt(p, sd, sg * (DW / 2 + 0.03), h + 0.16), secpt(p, sd, sg * (DW / 2 - 0.1), h + 0.16)] for sg in (-1, 1)]
    sec["f"] = [[secpt(p, sd, sg * (GW / 2 + 0.13), h + GB), secpt(p, sd, sg * (GW / 2 + 0.13), h + GB + 0.07), secpt(p, sd, sg * GW / 2, h + GB + 0.07)] for sg in (-1, 1)]
    sec["k"] = [[secpt(p, sd, sg * (DW / 2 - 0.08), h + 0.16), secpt(p, sd, sg * (DW / 2 - 0.08), h + 0.3)] for sg in (-1, 1)]
    if prev is not None:
        for ea, eb in zip(prev["e"], sec["e"]):
            m.quad(ea[0], eb[0], eb[1], ea[1], C["girder"]); m.quad(ea[1], eb[1], eb[2], ea[2], C["white"])
        for fa, fb in zip(prev["f"], sec["f"]):
            m.quad(fa[0], fb[0], fb[1], fa[1], C["girder2"]); m.quad(fa[1], fb[1], fb[2], fa[2], C["girder2"])
        if not in_station(s):
            for ka, kb in zip(prev["k"], sec["k"]): m.quad(ka[0], kb[0], kb[1], ka[1], C["white2"])
    if k % 2 == 1:
        for sg in (-1, 1):
            for dl in (-0.07, 0.07):
                a0 = secpt(p, sd, sg * (GW / 2 + 0.06), h + GB + 0.07) + np.r_[t[0], 0, t[1]] * dl; a1 = a0 + [0, GT - GB - 0.07, 0]
                m.quad(a0, a1, a1 - np.r_[sd[0], 0, sd[1]] * sg * 0.06, a0 - np.r_[sd[0], 0, sd[1]] * sg * 0.06, C["girder2"])
            a0 = secpt(p, sd, sg * (GW / 2 + 0.06), h + GB + 0.07); a1 = a0 + [0, GT - GB - 0.07, 0]
            m.quad(a0 - np.r_[t[0], 0, t[1]] * 0.07, a0 + np.r_[t[0], 0, t[1]] * 0.07, a1 + np.r_[t[0], 0, t[1]] * 0.07, a1 - np.r_[t[0], 0, t[1]] * 0.07, C["girder3"])
    prev = sec

# ── 기둥: 크림색 둥근 기둥 약 30 m 마다 (가는 길·오는 길이 나란한 곳은 한 기둥에 두 줄) ─────
PIERXY = []                                                                                # 기둥 자리: 둘레 동네(make_town.py)가 차도 안에 섬을 두어 비켜 가게
def pier(p, h, sd, width=0.0):
    """(다듬기) 모 죽인 받침 + 기둥 + 위 띠 + 망치머리(사다리꼴) 기둥머리 + 받침 패드 두 개."""
    top = h + GB; PIERXY.append((float(p[0]), float(p[1])))
    m.cyl((p[0], p[1]), 1.15, 1.15, -0.2, 0.12, C["foot"], seg=16); m.cyl((p[0], p[1]), 1.15, 0.86, 0.12, 0.3, C["foot"], seg=16, cap=False)
    m.cyl((p[0], p[1]), 0.78, 0.7, 0.25, top - 0.9, C["pier"], seg=16, cap=False)
    m.cyl((p[0], p[1]), 0.74, 0.74, top - 1.15, top - 0.95, C["pier2"], seg=16, cap=False)      # 위 띠
    m.cyl((p[0], p[1]), 0.7, 0.7, top - 0.95, top - 0.9, C["pier2"], seg=16, cap=False)
    yaw = math.atan2(-sd[1], sd[0]); c_, s_ = math.cos(yaw), math.sin(yaw)
    def Pp(u, v, y): return np.array([p[0] + u * c_ + v * s_, y, p[1] - u * s_ + v * c_])
    hw = (2.1 + width) / 2; y0, y1 = top - 0.95, top - 0.38                                             # 망치머리: 아래 좁고 위 넓게
    lo_ = [Pp(-0.72, -0.72, y0), Pp(0.72, -0.72, y0), Pp(0.72, 0.72, y0), Pp(-0.72, 0.72, y0)]
    hi_ = [Pp(-hw, -0.85, y1), Pp(hw, -0.85, y1), Pp(hw, 0.85, y1), Pp(-hw, 0.85, y1)]
    for j in range(4): m.quad(lo_[j], lo_[(j + 1) % 4], hi_[(j + 1) % 4], hi_[j], C["cap"])
    m.quad(*lo_, C["pier2"])
    m.box((p[0], y1, p[1]), (2 * hw + 0.08, 0.18, 1.78), C["pier2"], yaw=yaw)
    for ub in ((-width / 2, width / 2) if width > 0 else (0.0,)):
        for vb in (-0.45, 0.45): m.box(tuple(Pp(ub, vb, 0)[[0, 1, 2]] * [1, 0, 1] + [0, y1 + 0.18, 0]), (0.5, top - y1 - 0.18, 0.35), C["dark"], yaw=yaw)
pier_s = []
s = 14.0
while s < LEN - 10:
    if not in_station(s, 6): pier_s.append(s)
    s += 30.0 if h_at(s) > 11 else 26.0
for s in pier_s:
    p, t, sd = at(s); h = h_at(s)
    if s > RET + 40:                                          # 오는 길은 가는 길 기둥을 같이 써요 (아래에서 가로보로 이어요)
        continue
    if s < 1160:
        # 오는 길이 옆에 나란히 있는지 찾아 가운데에 기둥 하나 + 넓은 가로보
        ret_idx = np.nonzero(S > RET + 30)[0]
        d = np.linalg.norm(T[ret_idx] - p, axis=1); j = ret_idx[np.argmin(d)]
        if d.min() < 9:
            q = T[j]; mid = (p + q) / 2; w = float(np.linalg.norm(q - p)); hh = min(h, H[j])
            pier(mid, hh, sd, width=w); continue
    pier(p, h, sd)

# ── 역 ───────────────────────────────────────────────────────────────
def frame_at(s, lat=0.0):
    p, t, sd = at(s)
    def W(u, v, y): return np.array([p[0] + t[0] * u + sd[0] * (v + lat), y, p[1] + t[1] * u + sd[1] * (v + lat)])
    return W, t, sd, p
# (다듬기) 역 이름 글자: walkkit.hangul_text 와 같은 획 방식, 이 파일 안에만 둔 글자 모양 (x0, y0, x1, y1) · ("o", cx, cy, r)
NAME_KO = {"park": "월미공원역", "culture": "월미문화의거리역", "museum": "월미박물관역"}
_ST_GLYPHS = {
    "월": [("o", 0.3, 0.84, 0.13), (0.05, 0.62, 0.58, 0.62), (0.32, 0.62, 0.32, 0.5), (0.86, 0.99, 0.86, 0.42), (0.68, 0.76, 0.86, 0.76),
           (0.12, 0.36, 0.82, 0.36), (0.82, 0.36, 0.82, 0.2), (0.12, 0.2, 0.82, 0.2), (0.12, 0.2, 0.12, 0.03), (0.12, 0.03, 0.86, 0.03)],
    "미": [(0.1, 0.85, 0.55, 0.85), (0.1, 0.85, 0.1, 0.15), (0.1, 0.15, 0.55, 0.15), (0.55, 0.85, 0.55, 0.15), (0.82, 0.98, 0.82, 0.02)],
    "공": [(0.15, 0.95, 0.8, 0.95), (0.8, 0.95, 0.8, 0.7), (0.5, 0.6, 0.5, 0.46), (0.05, 0.46, 0.95, 0.46), ("o", 0.5, 0.19, 0.15)],
    "원": [("o", 0.3, 0.84, 0.13), (0.05, 0.62, 0.58, 0.62), (0.32, 0.62, 0.32, 0.5), (0.86, 0.99, 0.86, 0.38), (0.68, 0.76, 0.86, 0.76),
           (0.15, 0.32, 0.15, 0.05), (0.15, 0.05, 0.86, 0.05)],
    "문": [(0.2, 0.96, 0.8, 0.96), (0.2, 0.96, 0.2, 0.72), (0.2, 0.72, 0.8, 0.72), (0.8, 0.96, 0.8, 0.72), (0.05, 0.56, 0.95, 0.56),
           (0.5, 0.56, 0.5, 0.4), (0.18, 0.3, 0.18, 0.05), (0.18, 0.05, 0.86, 0.05)],
    "화": [(0.22, 0.98, 0.42, 0.98), (0.08, 0.86, 0.56, 0.86), ("o", 0.32, 0.6, 0.14), (0.32, 0.42, 0.32, 0.28), (0.04, 0.22, 0.6, 0.22),
           (0.78, 0.98, 0.78, 0.02), (0.78, 0.52, 0.96, 0.52)],
    "의": [("o", 0.38, 0.66, 0.2), (0.04, 0.25, 0.66, 0.25), (0.85, 0.98, 0.85, 0.02)],
    "거": [(0.08, 0.85, 0.55, 0.85), (0.55, 0.85, 0.4, 0.12), (0.62, 0.52, 0.82, 0.52), (0.82, 0.98, 0.82, 0.02)],
    "리": [(0.08, 0.88, 0.6, 0.88), (0.6, 0.88, 0.6, 0.52), (0.08, 0.52, 0.6, 0.52), (0.08, 0.52, 0.08, 0.14), (0.08, 0.14, 0.62, 0.14), (0.82, 0.98, 0.82, 0.02)],
    "박": [(0.1, 0.96, 0.1, 0.5), (0.5, 0.96, 0.5, 0.5), (0.1, 0.72, 0.5, 0.72), (0.1, 0.5, 0.5, 0.5), (0.75, 0.99, 0.75, 0.42), (0.75, 0.72, 0.92, 0.72),
           (0.12, 0.3, 0.85, 0.3), (0.85, 0.3, 0.85, 0.02)],
    "물": [(0.2, 0.97, 0.8, 0.97), (0.2, 0.97, 0.2, 0.76), (0.2, 0.76, 0.8, 0.76), (0.8, 0.97, 0.8, 0.76), (0.05, 0.63, 0.95, 0.63), (0.5, 0.63, 0.5, 0.5),
           (0.15, 0.4, 0.82, 0.4), (0.82, 0.4, 0.82, 0.22), (0.15, 0.22, 0.82, 0.22), (0.15, 0.22, 0.15, 0.04), (0.15, 0.04, 0.86, 0.04)],
    "관": [(0.08, 0.95, 0.42, 0.95), (0.42, 0.95, 0.42, 0.72), (0.27, 0.64, 0.27, 0.52), (0.04, 0.5, 0.56, 0.5), (0.75, 0.99, 0.75, 0.4), (0.75, 0.72, 0.92, 0.72),
           (0.15, 0.32, 0.15, 0.05), (0.15, 0.05, 0.88, 0.05)],
    "바": [(0.1, 0.92, 0.1, 0.12), (0.5, 0.92, 0.5, 0.12), (0.1, 0.55, 0.5, 0.55), (0.1, 0.12, 0.5, 0.12), (0.76, 0.98, 0.76, 0.02), (0.76, 0.52, 0.96, 0.52)],
    "다": [(0.1, 0.86, 0.56, 0.86), (0.1, 0.86, 0.1, 0.14), (0.1, 0.14, 0.58, 0.14), (0.78, 0.98, 0.78, 0.02), (0.78, 0.52, 0.96, 0.52)],
    "역": [("o", 0.32, 0.72, 0.2), (0.82, 0.98, 0.82, 0.4), (0.6, 0.82, 0.82, 0.82), (0.6, 0.62, 0.82, 0.62), (0.12, 0.3, 0.85, 0.3), (0.85, 0.3, 0.85, 0.02)],
}
def sign_text(mm, Wf, text, uc, vv, o, y0, size, col, stroke=0.12, depth=0.04, gap=0.18):
    """벽(v = vv, 바깥 = o 쪽)에 붙인 글자 줄. 바깥에서 볼 때 왼쪽→오른쪽으로 읽히게 u 방향을 골라요."""
    up = np.array([0.0, 1.0, 0.0]); n_ = (Wf(0, 1, 0) - Wf(0, 0, 0)) * o; du = Wf(1, 0, 0) - Wf(0, 0, 0)
    sg = 1.0 if np.dot(np.cross(-n_, up), du) > 0 else -1.0
    wt = len(text) * size * (1 + gap) - gap * size; w = stroke * size
    def P(x, y, z): return Wf(uc + sg * (x - wt / 2), vv + o * (0.1 + z), y0 + y)
    def seg(x0, y0_, x1, y1_):
        a, b = np.array([x0, y0_]), np.array([x1, y1_]); d = b - a; L = np.linalg.norm(d); d = d / L; nn = np.array([-d[1], d[0]]) * w / 2
        a = a - d * w / 2; b = b + d * w / 2
        A = [a - nn, b - nn, b + nn, a + nn]
        F = [P(q[0], q[1], depth / 2) for q in A]; B = [P(q[0], q[1], -depth / 2) for q in A]
        if sg * o < 0: F = F[::-1]; B = B[::-1]
        mm.quad(*F, col)
        for j in range(4): mm.quad(F[j], B[j], B[(j + 1) % 4], F[(j + 1) % 4], col)
    for k, ch in enumerate(text):
        ox = k * size * (1 + gap)
        for s_ in _ST_GLYPHS[ch]:
            if s_[0] == "o":
                _, cx, cy, r = s_
                for j in range(12):
                    a0, a1 = 2 * np.pi * j / 12, 2 * np.pi * (j + 1) / 12
                    seg(ox + (cx + r * np.cos(a0)) * size, (cy + r * np.sin(a0)) * size, ox + (cx + r * np.cos(a1)) * size, (cy + r * np.sin(a1)) * size)
            else:
                x0, y0_, x1, y1_ = s_; seg(ox + x0 * size, y0_ * size, ox + x1 * size, y1_ * size)

def oriented_box(mm, W, u0, u1, v0, v1, y0, y1, col, top=None, sides=None):
    A = [W(u0, v0, y0), W(u1, v0, y0), W(u1, v1, y0), W(u0, v1, y0)]; B = [W(u0, v0, y1), W(u1, v0, y1), W(u1, v1, y1), W(u0, v1, y1)]
    for j in range(4):
        mm.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], sides[j] if sides else col)
    mm.quad(*B, top or col); mm.quad(*A, col)

def window_grid(mm, W, u0, u1, v, y0, y1, nu, nv, col, frame_col, out=1):
    """벽(v 일정) 위에 창 격자. frame_col 을 주면 (다듬기) 창틀·가운데 살·창턱을 붙여요."""
    du = (u1 - u0) / nu; dy = (y1 - y0) / nv
    for i in range(nu):
        for j in range(nv):
            a, b = u0 + i * du + 0.18, u0 + (i + 1) * du - 0.18; c, d = y0 + j * dy + 0.35, y0 + (j + 1) * dy - 0.3
            mm.quad(W(a, v + out * 0.02, c), W(b, v + out * 0.02, c), W(b, v + out * 0.02, d), W(a, v + out * 0.02, d), col)
            if frame_col is None: continue
            vo, vi = v + out * 0.09, v + out * 0.02
            oriented_box(mm, W, a - 0.08, b + 0.08, min(v, v + out * 0.16), max(v, v + out * 0.16), c - 0.12, c, frame_col)   # 창턱
            for (ua, ub_, ya, yb) in ((a - 0.06, b + 0.06, d, d + 0.08), (a - 0.06, a, c, d), (b, b + 0.06, c, d), ((a + b) / 2 - 0.03, (a + b) / 2 + 0.03, c, d)):
                oriented_box(mm, W, ua, ub_, min(vi, vo), max(vi, vo), ya, yb, frame_col)

def platform_station(name, s, L, Wd, off, floors, wall, wall2, roof_green=False, deck=False, lighthouse=False, v2=None, mm=None, pw=4.6, roof_h=4.7):
    """철길 높이에 승강장이 있는 역: 아래는 역 건물, 위는 유리 벽과 흰 지붕을 씌운 승강장.
    mm: 그릴 메시(기본은 지도 모형 m), pw: 철길 가운데에서 승강장 바깥 유리 벽까지 거리(걸어 보기 모형은 넓게)."""
    m = mm if mm is not None else globals()["m"]
    h = h_at(s); W, t, sd, p = frame_at(s)
    v0, v1 = off - Wd / 2, off + Wd / 2; yb = h - 1.7                            # 건물 지붕 = 보 아래
    oriented_box(m, W, -L / 2, L / 2, v0, v1, 0, yb - 0.35, wall)
    fh = yb / floors
    for f in range(floors):                                                        # 층 띠와 창 (맨 위 띠가 지붕)
        y = f * fh
        oriented_box(m, W, -L / 2 - 0.05, L / 2 + 0.05, v0 - 0.05, v1 + 0.05, y + fh - 0.35, y + fh, wall2, top=C["station2"] if f == floors - 1 else None)
        for v, o in ((v0, -1), (v1, 1)):
            window_grid(m, W, -L / 2 + 1.0, L / 2 - 1.0, v, y + 0.2, y + fh - 0.4, max(3, int(L / 3.2)), 1, C["glass"], C["mull"], out=o)
    oriented_box(m, W, -3.0, 3.0, v1 + 0.02, v1 + 0.05, 0.0, 3.0, C["glass2"])      # 출입구 유리문
    oriented_box(m, W, -3.6, 3.6, v1, v1 + 2.0, 3.0, 3.3, C["white2"])            # 출입구 차양
    # (다듬기) 건물 굽도리, 출입문 틀·가운데 문살, 차양 기둥·앞 띠·역 이름판, 모서리 기둥 띠
    oriented_box(m, W, -L / 2 - 0.1, L / 2 + 0.1, v0 - 0.1, v1 + 0.1, 0.0, 0.55, C["dark"], top=C["station2"])
    for (ua, ub_, ya, yb2) in ((-3.15, -3.0, 0, 3.0), (3.0, 3.15, 0, 3.0), (-0.05, 0.05, 0, 3.0), (-3.0, 3.0, 2.2, 2.3)):
        oriented_box(m, W, ua, ub_, v1 + 0.02, v1 + 0.1, ya, yb2, C["mull"])
    for u in (-3.3, 3.3):
        a_ = W(u, v1 + 1.75, 0.0); m.cyl((a_[0], a_[2]), 0.11, 0.11, 0.0, 3.0, C["mull"], seg=12, cap=False)
    oriented_box(m, W, -3.65, 3.65, v1 + 1.95, v1 + 2.05, 3.0, 3.55, C["sign"])
    oriented_box(m, W, -3.4, 3.4, v1 + 2.05, v1 + 2.08, 3.12, 3.43, C["signw"])
    oriented_box(m, W, -3.65, 3.65, v1 + 1.95, v1 + 2.08, 2.95, 3.0, C["orange"])
    for su in (-1, 1):
        for sv_, vv in ((-1, v0), (1, v1)):
            oriented_box(m, W, su * L / 2 - 0.25, su * L / 2 + 0.25, vv - 0.25, vv + 0.25, 0.55, yb - 0.35, wall2)
    # 승강장: 철길(한 줄 또는 두 줄) 바깥쪽 바닥 + 두 줄 사이 섬 승강장 + 안전문 + 유리 벽 + 흰 지붕
    tv = sorted([0.0] + ([v2] if v2 is not None else []))
    pv0, pv1 = tv[0] - pw, tv[-1] + pw; mid = (pv0 + pv1) / 2; half = (pv1 - pv0) / 2
    slabs = [(pv0, tv[0] - 1.75), (tv[-1] + 1.75, pv1)]
    if len(tv) == 2 and tv[1] - tv[0] > 3.9: slabs.append((tv[0] + 1.75, tv[1] - 1.75))
    for a, b in slabs:
        oriented_box(m, W, -L / 2, L / 2, a, b, h - 1.35, h + 0.75, C["station2"], top=C["plat"])
        for e, dv in ((a, 0.3), (b, -0.3)):                                          # 철길 쪽 가장자리 노란 선
            if any(abs(abs(e - t_) - 1.75) < 0.01 for t_ in tv):
                m.quad(W(-L / 2 + 0.5, e, h + 0.77), W(L / 2 - 0.5, e, h + 0.77), W(L / 2 - 0.5, e + dv, h + 0.77), W(-L / 2 + 0.5, e + dv, h + 0.77), C["yellow"])
    doors = [tv[0] - 1.85, tv[-1] + 1.85] + ([tv[0] + 1.85, tv[1] - 1.85] if len(slabs) == 3 else [])
    for v in doors:
        for u in np.arange(-L / 2 + 1, L / 2 - 1, 2.0):                               # 승강장 안전문(유리 칸)
            m.quad(W(u + 0.05, v, h + 0.8), W(u + 1.95, v, h + 0.8), W(u + 1.95, v, h + 2.4), W(u + 0.05, v, h + 2.4), C["glass"])
            m.beam(W(u, v, h + 0.8), W(u, v, h + 2.45), 0.08, 0.08, C["frame"])
        m.beam(W(-L / 2 + 1, v, h + 2.45), W(L / 2 - 1, v, h + 2.45), 0.12, 0.12, C["frame"])
    for vv in (pv0, pv1):                                                              # 바깥 유리 벽
        m.quad(W(-L / 2, vv, h + 0.75), W(L / 2, vv, h + 0.75), W(L / 2, vv, h + roof_h - 0.1), W(-L / 2, vv, h + roof_h - 0.1), C["glass2"])
        for u in np.linspace(-L / 2, L / 2, int(L / 3) + 1):
            m.beam(W(u, vv, h + 0.75), W(u, vv, h + roof_h), 0.12, 0.12, C["mull"])
        o_ = 1 if vv > mid else -1                                                         # (다듬기) 걸레받이 판·가운데 가로살·위 보, 승강장 판 옆 주황 띠
        oriented_box(m, W, -L / 2, L / 2, min(vv + o_ * 0.02, vv + o_ * 0.10), max(vv + o_ * 0.02, vv + o_ * 0.10), h + 0.75, h + 1.15, C["station2"], top=C["mull"])
        m.beam(W(-L / 2, vv + o_ * 0.03, h + 2.3), W(L / 2, vv + o_ * 0.03, h + 2.3), 0.07, 0.07, C["mull"])
        oriented_box(m, W, -L / 2 - 0.1, L / 2 + 0.1, min(vv, vv + o_ * 0.2), max(vv, vv + o_ * 0.2), h + roof_h - 0.12, h + roof_h + 0.12, C["white2"])
        m.quad(W(-L / 2, vv + o_ * 0.02, h - 0.2), W(L / 2, vv + o_ * 0.02, h - 0.2), W(L / 2, vv + o_ * 0.02, h + 0.2), W(-L / 2, vv + o_ * 0.02, h + 0.2), C["orange"])
    # 둥근 흰 지붕 (가운데가 볼록)
    n = 9; R = half + 0.8; vs = mid + np.linspace(-R, R, n); ys = h + roof_h + 0.9 * (1 - ((vs - mid) / R) ** 2)
    for i in range(n - 1):
        ua, ub = -L / 2 - 0.8, L / 2 + 0.8
        m.quad(W(ua, vs[i], ys[i]), W(ub, vs[i], ys[i]), W(ub, vs[i + 1], ys[i + 1]), W(ua, vs[i + 1], ys[i + 1]), C["roof"])
    for u in (-L / 2 - 0.8, L / 2 + 0.8):
        m.quad(W(u, vs[0], ys[0] - 0.3), W(u, vs[-1], ys[-1] - 0.3), W(u, vs[-1], ys[-1]), W(u, vs[0], ys[0]), C["orange2"])
        for i in range(n - 1):
            m.tri(W(u, vs[i], ys[i]), W(u, vs[i + 1], ys[i + 1]), W(u, mid, h + roof_h), C["white2"])
    # (다듬기) 지붕 끝 주황 테를 곡면 따라, 긴 처마 물받이, 4 m 마다 지붕 갈빗대, 가운데 채광 띠
    for u in (-L / 2 - 0.8, L / 2 + 0.8):
        for i in range(n - 1): m.beam(W(u, vs[i], ys[i] + 0.04), W(u, vs[i + 1], ys[i + 1] + 0.04), 0.12, 0.14, C["orange"])
    for i in (0, n - 1):
        m.beam(W(-L / 2 - 0.8, vs[i], ys[i] - 0.06), W(L / 2 + 0.8, vs[i], ys[i] - 0.06), 0.16, 0.16, C["white2"])
    for u in np.arange(-L / 2 + 2.0, L / 2 - 1.0, 4.0):
        for i in range(n - 1): m.beam(W(u, vs[i], ys[i] + 0.04), W(u, vs[i + 1], ys[i + 1] + 0.04), 0.08, 0.06, C["white2"])
    k_ = n // 2 - 1
    m.quad(W(-L / 2 + 1.5, vs[k_], ys[k_] + 0.015), W(L / 2 - 1.5, vs[k_], ys[k_] + 0.015), W(L / 2 - 1.5, vs[k_ + 1], ys[k_ + 1] + 0.015), W(-L / 2 + 1.5, vs[k_ + 1], ys[k_ + 1] + 0.015), C["glass"])
    # 역 이름판 (파란 판)
    for vv, o in ((pv0, -1), (pv1, 1)):
        m.quad(W(-4, vv + o * 0.05, h + 3.4), W(4, vv + o * 0.05, h + 3.4), W(4, vv + o * 0.05, h + 4.3), W(-4, vv + o * 0.05, h + 4.3), C["sign"])
        sign_text(m, W, NAME_KO.get(name, "월미공원역"), 0.3, vv, o, h + 3.68, 0.46, C["signw"])              # (다듬기) 흰 줄 대신 역 이름 글자
        # (다듬기) 이름판 흰 테·주황 줄·두께, 왼쪽 열차 그림(흰 차체 + 주황 앞)
        a_, b_ = sorted((vv + o * 0.03, vv + o * 0.14))                                # 유리벽 면과 겹치지 않게 살짝 띄워요
        for (ua, ub_, ya, yb_) in ((-4.1, 4.1, 4.3, 4.4), (-4.1, 4.1, 3.3, 3.4), (-4.1, -4.0, 3.4, 4.3), (4.0, 4.1, 3.4, 4.3)):
            oriented_box(m, W, ua, ub_, a_, b_, h + ya, h + yb_, C["white"])
        m.quad(W(-3.4, vv + o * 0.085, h + 3.55), W(3.4, vv + o * 0.085, h + 3.55), W(3.4, vv + o * 0.085, h + 3.62), W(-3.4, vv + o * 0.085, h + 3.62), C["orange"])
        m.quad(W(-3.9, vv + o * 0.09, h + 3.75), W(-3.5, vv + o * 0.09, h + 3.75), W(-3.48, vv + o * 0.09, h + 4.05), W(-3.9, vv + o * 0.09, h + 4.05), C["orange"])
    # 계단·승강기 탑
    oriented_box(m, W, L / 2 - 6, L / 2 - 1, v1, v1 + 4.5, 0, h + 3.0, wall2, top=C["roof"])
    window_grid(m, W, L / 2 - 6, L / 2 - 1, v1 + 4.5, 0.5, h + 2.5, 1, 4, C["glass"], C["mull"])
    oriented_box(m, W, L / 2 - 6.12, L / 2 - 0.88, v1 - 0.12, v1 + 4.62, h + 2.85, h + 3.15, C["mull"], top=C["roof"])   # (다듬기) 탑 머리 돌림띠
    oriented_box(m, W, L / 2 - 6.08, L / 2 - 0.92, v1 - 0.08, v1 + 4.58, 0.0, 0.5, C["dark"])
    for uu, o in ((L / 2 - 6, -1), (L / 2 - 1, 1)):                                    # (다듬기) 탑 옆면에도 세로 긴 유리 + 틀, 꼭대기 주황 띠
        a0, b0 = v1 + 1.0, v1 + 3.5
        m.quad(W(uu + o * 0.02, a0, 0.6), W(uu + o * 0.02, b0, 0.6), W(uu + o * 0.02, b0, h + 2.4), W(uu + o * 0.02, a0, h + 2.4), C["glass"])
        for (va, vb, ya, yb2) in ((a0 - 0.1, a0, 0.6, h + 2.4), (b0, b0 + 0.1, 0.6, h + 2.4), (a0 - 0.1, b0 + 0.1, h + 2.4, h + 2.5)):
            lo_, hi_ = sorted((uu, uu + o * 0.08)); oriented_box(m, W, lo_, hi_, va, vb, ya, yb2, C["mull"])
        for yy in np.arange(3.2, h + 2.0, 3.2):
            lo_, hi_ = sorted((uu, uu + o * 0.06)); oriented_box(m, W, lo_, hi_, a0, b0, yy, yy + 0.08, C["mull"])
    oriented_box(m, W, L / 2 - 6.13, L / 2 - 0.87, v1 - 0.13, v1 + 4.63, h + 2.55, h + 2.78, C["orange"])
    # 역 건물 지붕 둘레 낮은 난간벽 + 실외기 상자 + 양 끝 벽 창
    for (u0_, u1_, va, vb) in ((-L / 2, L / 2, v0, v0 + 0.2), (-L / 2, L / 2, v1 - 0.2, v1), (-L / 2, -L / 2 + 0.2, v0, v1), (L / 2 - 0.2, L / 2, v0, v1)):
        oriented_box(m, W, u0_, u1_, va, vb, yb, yb + 0.55, wall2, top=C["mull"])
    for k_, uu in enumerate(np.arange(-L / 2 + 3.0, -L / 2 + 3.0 + 2.6 * 3, 2.6)):
        vv = v1 - (4.6 if roof_green else 2.2)
        if pv0 - 0.8 < vv < pv1 + 0.8: continue                                        # 승강장 바로 밑이면 놓지 않아요
        oriented_box(m, W, uu, uu + 1.8, vv - 0.6, vv + 0.6, yb, yb + 0.9, C["white2"], top=C["frame"])
    for su in (-1, 1):
        uu = su * L / 2
        for f in range(floors):
            y = f * fh; nwin = max(2, int(Wd / 4.0))
            for k_ in range(nwin):
                va = v0 + 1.2 + (Wd - 2.4) * k_ / nwin + 0.3; vb = v0 + 1.2 + (Wd - 2.4) * (k_ + 1) / nwin - 0.3
                m.quad(W(uu + su * 0.02, va, y + 0.55), W(uu + su * 0.02, vb, y + 0.55), W(uu + su * 0.02, vb, y + fh - 0.7), W(uu + su * 0.02, va, y + fh - 0.7), C["glass"])
                lo_, hi_ = sorted((uu, uu + su * 0.14)); oriented_box(m, W, lo_, hi_, va - 0.06, vb + 0.06, y + 0.45, y + 0.55, C["mull"])
    if roof_green:                                                                       # 옥상 정원
        for u in np.arange(-L / 2 + 2, L / 2 - 2, 4.0):
            for v in (v0 + 2.2, v1 - 2.2):
                if pv0 - 1.5 < v < pv1 + 1.5: continue
                m.cyl(tuple(W(u, v, 0)[[0, 2]]), 1.3, 1.1, yb, yb + 0.7, C["green" if int(u) % 8 else "green2"], seg=8)
    if deck:                                                                             # 노을 전망 데크(바다 쪽)
        oriented_box(m, W, -L / 2 + 3, L / 2 - 3, v0 - 5, v0, yb - 0.3, yb, C["brown2"], top=C["brown2"])
        for u in np.arange(-L / 2 + 3, L / 2 - 2.9, 1.5):
            m.beam(W(u, v0 - 5, yb), W(u, v0 - 5, yb + 1.1), 0.06, 0.06, C["hand"])
        m.beam(W(-L / 2 + 3, v0 - 5, yb + 1.1), W(L / 2 - 3, v0 - 5, yb + 1.1), 0.08, 0.08, C["hand"])
    if lighthouse:                                                                       # 소월미도 등대 모형(작게)
        c = W(-L / 2 + 4, v1 + 4, 0)
        m.cyl((c[0], c[2]), 1.4, 1.4, 0, 0.6, C["foot"], seg=12); m.cyl((c[0], c[2]), 0.9, 0.7, 0.6, 6.5, C["white"], seg=12)
        m.cyl((c[0], c[2]), 0.75, 0.75, 6.5, 7.4, C["glass"], seg=10); m.cyl((c[0], c[2]), 0.85, 0.1, 7.4, 8.3, C["red"], seg=10)
        for y in (2.0, 4.0): m.cyl((c[0], c[2]), 0.86, 0.82, y, y + 0.5, C["red"], seg=12, cap=False)

def ret_offset(s):
    p, t, sd = at(s); idx = np.nonzero(S > RET)[0]; j = idx[np.argmin(np.linalg.norm(T[idx] - p, axis=1))]
    return float((T[j] - p) @ sd)
N_TRACK = len(m.i)                                            # 여기까지 철길·기둥 (걸어 보기 모형이 나눠 써요)
V2 = ret_offset(ST["park"]); print("park station: return track offset", round(V2, 2))
platform_station("park", ST["park"], 40, 24, -14.5 if V2 > 0 else 14.5, 3, C["station"], C["station2"], roof_green=True, v2=V2)
for nm, s_ in ST.items(): print("station", nm, at(s_)[0].round(1), round(h_at(s_), 1))
platform_station("culture", ST["culture"], 32, 15, 9.5, 2, C["beige3"], C["beige"], deck=True)
platform_station("museum", ST["museum"], 34, 18, 11.0, 3, C["brown2"], C["brown"], lighthouse=True)

N_STATIONS = len(m.i)                                         # 여기까지 승강장 역 세 곳
# 월미바다역: OSM 건물 모양(서쪽 베이지 판 건물 + 동쪽 유리 탑). 철길이 서쪽 벽으로 들어와 3층 승강장에서 끝나요.
bring = np.array([P(q["lon"], q["lat"]) for q in E[555922673]["geometry"][:-1]])
ax = bring[1] - bring[0]; ax /= np.linalg.norm(ax); nz = np.array([-ax[1], ax[0]])
uu = (bring - bring[0]) @ ax; vv = (bring - bring[0]) @ nz
U0, U1, V0, V1 = uu.min(), uu.max(), vv.min(), vv.max()
def BW(u, v, y): q = bring[0] + ax * u + nz * v; return np.array([q[0], y, q[1]])
oriented_box(m, BW, U0, U0 + 30, V0, V1, 0, 21.0, C["beige"], top=C["beige2"])
for y in np.arange(3.2, 21, 3.6):                                                       # 판 줄눈과 띠
    oriented_box(m, BW, U0 - 0.03, U0 + 30.03, V0 - 0.03, V1 + 0.03, y, y + 0.12, C["beige2"])
for u in np.arange(U0 + 2, U0 + 28, 6.5):                                               # 세로 긴 창
    for v, o in ((V0, -1), (V1, 1)):
        m.quad(BW(u, v + o * 0.03, 6.0), BW(u + 2.2, v + o * 0.03, 6.0), BW(u + 2.2, v + o * 0.03, 18.5), BW(u, v + o * 0.03, 18.5), C["glass"])
for v, o in ((V0, -1), (V1, 1)):                                                        # 파란 역 이름판
    m.quad(BW(U0 + 6, v + o * 0.05, 18.8), BW(U0 + 22, v + o * 0.05, 18.8), BW(U0 + 22, v + o * 0.05, 20.4), BW(U0 + 6, v + o * 0.05, 20.4), C["sign"])
    sign_text(m, BW, "월미바다역", U0 + 14.0, v, o, 19.12, 1.0, C["signw"])                # (다듬기) 흰 줄 대신 역 이름 글자
oriented_box(m, BW, U0 + 30, U1, V0 - 0.5, V1 + 0.5, 0, 27.0, C["glass2"], top=C["dark"])  # 유리 탑
for y in np.arange(0, 27.1, 3.6):
    oriented_box(m, BW, U0 + 29.9, U1 + 0.1, V0 - 0.6, V1 + 0.6, y, y + 0.25, C["mull"])
for u in np.linspace(U0 + 30, U1, 7):
    for v in (V0 - 0.55, V1 + 0.55):
        m.beam(BW(u, v, 0), BW(u, v, 27), 0.12, 0.12, C["mull"])
oriented_box(m, BW, U0 + 33, U1 - 3, V1 + 0.5, V1 + 2.5, 3.2, 3.5, C["sign"])          # 1층 입구 차양
oriented_box(m, BW, U0 + 34, U1 - 4, V1 + 0.52, V1 + 0.6, 0, 3.2, C["dark"])
# (다듬기) 베이지 건물 위 갓돌·아래 굽도리, 긴 창 틀, 유리 탑 꼭대기 테, 탑 앞면 개통 홍보 그림판(하늘색 + 열차), 입구 차양 기둥
oriented_box(m, BW, U0 - 0.25, U0 + 30.1, V0 - 0.25, V1 + 0.25, 21.0, 21.45, C["beige3"], top=C["beige2"])
oriented_box(m, BW, U0 - 0.12, U0 + 30.0, V0 - 0.12, V1 + 0.12, 0.0, 0.9, C["beige2"])
for u in np.arange(U0 + 2, U0 + 28, 6.5):
    for v, o in ((V0, -1), (V1, 1)):
        a_, b_ = sorted((v, v + o * 0.12))
        for (ua, ub_, ya, yb_) in ((u - 0.12, u, 6.0, 18.5), (u + 2.2, u + 2.32, 6.0, 18.5), (u - 0.12, u + 2.32, 5.85, 6.0), (u - 0.12, u + 2.32, 18.5, 18.65), (u + 1.05, u + 1.15, 6.0, 18.5)):
            oriented_box(m, BW, ua, ub_, a_, b_, ya, yb_, C["mull"])
oriented_box(m, BW, U0 + 29.8, U1 + 0.2, V0 - 0.7, V1 + 0.7, 27.0, 27.6, C["mull"], top=C["dark"])
PO = [(13.0, 25.8, C["sky"]), (8.0, 13.0, C["white"])]
for y0_, y1_, cc in PO:
    m.quad(BW(U0 + 31.5, V1 + 0.62, y0_), BW(U1 - 1.5, V1 + 0.62, y0_), BW(U1 - 1.5, V1 + 0.62, y1_), BW(U0 + 31.5, V1 + 0.62, y1_), cc)
uc_ = (U0 + 31.5 + U1 - 1.5) / 2
for k_, du in enumerate((-2.2, 0.4)):                                                    # 그림 속 두 칸 열차
    m.quad(BW(uc_ + du - 1.2, V1 + 0.64, 15.0), BW(uc_ + du + 1.2, V1 + 0.64, 15.0), BW(uc_ + du + 1.2, V1 + 0.64, 17.2), BW(uc_ + du - 1.2, V1 + 0.64, 17.2), C["white"])
    m.quad(BW(uc_ + du - 1.0, V1 + 0.66, 16.1), BW(uc_ + du + 1.0, V1 + 0.66, 16.1), BW(uc_ + du + 1.0, V1 + 0.66, 16.9), BW(uc_ + du - 1.0, V1 + 0.66, 16.9), C["win"])
    m.quad(BW(uc_ + du - 1.2, V1 + 0.66, 15.0), BW(uc_ + du + 1.2, V1 + 0.66, 15.0), BW(uc_ + du + 1.2, V1 + 0.66, 15.7), BW(uc_ + du - 1.2, V1 + 0.66, 15.7), C["sky2"])
m.quad(BW(uc_ + 1.6, V1 + 0.665, 15.0), BW(uc_ + 1.75, V1 + 0.665, 15.0), BW(uc_ + 1.75, V1 + 0.665, 17.2), BW(uc_ + 1.6, V1 + 0.665, 17.2), C["orange"])
m.quad(BW(U0 + 31.5, V1 + 0.64, 14.2), BW(U1 - 1.5, V1 + 0.64, 14.2), BW(U1 - 1.5, V1 + 0.64, 14.6), BW(U0 + 31.5, V1 + 0.64, 14.6), C["girder"])
m.quad(BW(U0 + 32.5, V1 + 0.64, 19.5), BW(U1 - 2.5, V1 + 0.64, 19.5), BW(U1 - 2.5, V1 + 0.64, 21.0), BW(U0 + 32.5, V1 + 0.64, 21.0), C["sign"])
for u in (U0 + 33.3, U1 - 3.3):
    a_ = BW(u, V1 + 2.2, 0.0); m.cyl((a_[0], a_[2]), 0.12, 0.12, 0.0, 3.2, C["mull"], seg=12, cap=False)

# ── 열차: 두 칸 한 편성 (길이 15.3 m) ─────────────────────────────────
CAR_L, CAR_W, GAP = 7.5, 2.39, 0.3
def car_mesh(mm, W, front, back):
    """한 칸. W(u, v, y) = 레일 위 기준 지역 좌표 → 월드. front/back: 그 끝이 열차 맨 앞/뒤(둥근 얼굴)인지."""
    L = CAR_L; xs, ys, ph = superellipse(CAR_W / 2, 1.45, n=28, p=5.0); y_c = 1.95
    us = np.r_[np.linspace(-L / 2, L / 2, 31)]
    def scl(u):
        k = 1.0
        for end, on in ((L / 2, front), (-L / 2, back)):
            d = abs(end - u)
            if on and d < 1.0: k = min(k, 0.80 + 0.20 * math.sqrt(max(0.0, 1 - ((1.0 - d) / 1.0) ** 2)))
        return k
    rings = []
    for u in us:
        k = scl(u); rings.append([(u, xs[j] * k, y_c + ys[j] * (0.9 + 0.1 * k)) for j in range(len(xs))])
    def col(u, v, y, j):
        su = abs(u); side = abs(math.cos(ph[j])) > 0.55
        if y > 3.2: return C["white"]
        if y < 0.62: return C["under"]
        end_band = L / 2 - 0.55 < su < L / 2 - 0.25 or su > L / 2 - 0.12
        if end_band and side: return C["orange"]
        if not side: return C["white"] if y > 1.0 else C["under"]
        if abs(u) < 0.7 and y < 3.0: return C["win2"] if abs(u) > 0.05 else C["frame"]   # 가운데 문
        if 1.75 < y < 3.0 and 0.85 < su < L / 2 - 0.65: return C["win"]
        if y < 1.7: return C["sky"] if (int((u + 10) / 0.9) % 5) else C["sky2"]
        return C["white"]
    for a in range(len(rings) - 1):
        A, B = rings[a], rings[a + 1]; n = len(A)
        for j in range(n):
            j2 = (j + 1) % n
            cu = (A[j][0] + B[j][0]) / 2; cy = (A[j][2] + A[j2][2]) / 2
            mm.quad(W(*A[j]), W(*B[j]), W(*B[j2]), W(*A[j2]), col(cu, A[j][1], cy, j))
    for end, on, sg in ((L / 2, front, 1), (-L / 2, back, -1)):
        R = rings[-1] if sg > 0 else rings[0]
        flat(mm, [W(*q) for q in R], C["white"])
        if on:                                                                        # 얼굴: 주황 테두리 + 큰 앞유리 + 전조등
            for kk, cc, du, y0, y1, half in ((1.0, C["orange"], 0.02, 1.55, 3.15, 0.98), (1.0, C["win"], 0.04, 1.75, 3.0, 0.8)):
                pts = []
                for q in np.linspace(0, 2 * math.pi, 18, endpoint=False):
                    cx, cy = half * math.copysign(abs(math.cos(q)) ** 0.5, math.cos(q)), (y0 + y1) / 2 + (y1 - y0) / 2 * math.copysign(abs(math.sin(q)) ** 0.5, math.sin(q))
                    pts.append(W(end + sg * du, cx, cy))
                flat(mm, pts, cc)
            for v in (-0.75, 0.75):
                c0 = W(end + sg * 0.03, v, 1.3)
                mm.box((c0[0], 1.2 + c0[1] - 1.3, c0[2]), (0.28, 0.2, 0.28), C["lamp"])
            mm.quad(W(end + sg * 0.03, -0.9, 0.7), W(end + sg * 0.03, 0.9, 0.7), W(end + sg * 0.03, 0.9, 1.05), W(end + sg * 0.03, -0.9, 1.05), C["frame"])
    # 지붕 위 주황 상자 두 개, 아래 바퀴 덮개
    for u0 in (-L / 4 - 0.6, L / 4 - 0.6):
        A = [W(u0, -0.62, 3.32), W(u0 + 1.4, -0.62, 3.32), W(u0 + 1.4, 0.62, 3.32), W(u0, 0.62, 3.32)]
        B = [W(u0, -0.62, 3.62), W(u0 + 1.4, -0.62, 3.62), W(u0 + 1.4, 0.62, 3.62), W(u0, 0.62, 3.62)]
        for j in range(4): mm.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], C["orange2"])
        mm.quad(*B, C["orange"])
    for u0 in (-L / 2 + 1.0, L / 2 - 2.6):
        A = [W(u0, -1.0, 0.12), W(u0 + 1.6, -1.0, 0.12), W(u0 + 1.6, 1.0, 0.12), W(u0, 1.0, 0.12)]
        B = [W(u0, -1.0, 0.62), W(u0 + 1.6, -1.0, 0.62), W(u0 + 1.6, 1.0, 0.62), W(u0, 1.0, 0.62)]
        for j in range(4): mm.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], C["dark"])

def train(s_mid):
    for k, du in ((0, CAR_L / 2 + GAP / 2), (1, -(CAR_L / 2 + GAP / 2))):
        s = s_mid + du; h = h_at(s); p, t, sd = at(s)
        def W(u, v, y, p=p, t=t, sd=sd, h=h): return np.array([p[0] + t[0] * u + sd[0] * v, h + 0.16 + y, p[1] + t[1] * u + sd[1] * v])
        car_mesh(mt, W, front=(k == 0), back=(k == 1))
    s = s_mid; h = h_at(s); p, t, sd = at(s)
    def W(u, v, y): return np.array([p[0] + t[0] * u + sd[0] * v, h + 0.16 + y, p[1] + t[1] * u + sd[1] * v])
    A = [W(-GAP / 2 - 0.05, -0.95, 0.7), W(GAP / 2 + 0.05, -0.95, 0.7), W(GAP / 2 + 0.05, 0.95, 0.7), W(-GAP / 2 - 0.05, 0.95, 0.7)]
    B = [W(-GAP / 2 - 0.05, -0.95, 3.1), W(GAP / 2 + 0.05, -0.95, 3.1), W(GAP / 2 + 0.05, 0.95, 3.1), W(-GAP / 2 - 0.05, 0.95, 3.1)]
    for j in range(4): mt.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], C["dark"])

if __name__ == "__main__":
  for s in (ST["park"] - 1.0, 470.0, 2330.0, ST["museum"] + 1.0, 5300.0):
    train(s); print("train", round(s), at(s)[0].round(1), round(h_at(s), 1))

  out = sys.argv[1] if len(sys.argv) > 1 else "wolmi-sea-train.glb"
  n0 = len(m.p); m.p += mt.p; m.c += mt.c; m.i += [i + n0 for i in mt.i]
  print("track length", round(LEN), "piers", len(pier_s), "tris", len(m.i) // 3)
  save_tiles(m, out, "wolmi-sea-train", tile=200.0)
