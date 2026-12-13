"""대불호텔 전시관(인천 제물포구 옛 중구 신포로23번길 101, 2018년 옛 자리에 다시 지은 재현 건물)을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

1880년대 말 호리 히사타로가 지은 우리나라 첫 서양식 호텔을 본떠 2018년에 같은 자리에 다시 지은 3층 붉은 벽돌 건물이에요.
만든 것 (실제 미터, 지도 방향 그대로):
  - 붉은 벽돌 3층 몸채(정면 12.0 m × 깊이 16.1 m). 정면은 북동쪽 신포로23번길(주소 길)을 봐요.
    회색 받침돌, 2·3층 사이 회색 돌띠, 처마 밑 회색 띠·톱니(덴틸)·돌림띠(코니스), 앞 모서리 선홈통.
  - 정면 5칸: 3층 = 흰 루버 덧문(블라인드형 겉창)을 닫은 긴 창 다섯 개(회색 창틀·창머리·창턱).
    2층 = 덧문 창 넷 + 가운데 반원 채광창이 달린 아치 문(발코니로 나가는 문), 그 양옆 회색 붙임기둥(필라스터)과
    돌띠 위 작은 삼각 박공(페디먼트, 글자 없이 비움).
    1층 = 흰 베란다(흰 네모 기둥 여섯 개, 굵은 흰 띠보, 그 위 2층 발코니와 흰 난간 — 동자 기둥 100여 개),
    베란다 바깥칸 사이 흰 낮은 난간, 반원 채광창 아치 유리문(사진처럼 가운데에서 오른쪽으로 1.3 m 비킴, 흰 문틀·격자 유리)과 양옆 흰 덧문,
    덧문 창 넷(문 왼쪽 셋, 오른쪽 하나).
  - 옆면·뒷면: 불규칙한 덧문 창(정면과 같은 돌띠·창머리), 뒷문.
  - 낮은 모임지붕(짙은 회색 기와, 기와 줄 무늬, 내림마루), 꼭대기 평평한 옥상 마당과 흰 난간, 작은 회색 옥탑(계단 머리),
    뒤쪽 벽돌 굴뚝, 앞 모서리 꼭대기의 작은 장식 뾰족 끝.
  - 이웃: 왼쪽(남동)에 붙은 검은 외벽 2층 건물(옛 사진 패널 — 그림 없이 색 판, 박공지붕, 붉은 벽돌 굴뚝)과 그 사이 낮은 검은 연결 벽,
    오른쪽(북서) 넓은 회색 포장 공터(사진 안내판 줄, 흰 지붕 쉼터와 벤치), 앞 보행 거리(화강석 포장, 둥근 돌 화분의 둥근 향나무,
    네모 화분, 쌍등 가로등). 길 끝·공터 가장자리는 지도 바탕색으로 스며들어요.

참고 자료 (치수·색은 사진을 보고 잡은 어림값):
  - 바닥 모양·방향: OpenStreetMap way 469382592(대불호텔 전시관 건물, tourism=museum), 이웃 검은 건물 way 1555992697,
    신포로23번길 way 234905638 — © OpenStreetMap 기여자, ODbL. tools/ref/daebul-hotel-osm.json
    (OSM API 0.6 map 으로 받아 overpass 'out geom' 꼴로 바꿔 저장).
  - 생김새(모양 참고만, 모델에 넣지 않음): 위키미디어 공용
    "Daebul Hotel Exhibition Hall 20230430 001.jpg"(정면), "… 003.jpg"(모서리·옆면·검은 이웃 건물·공터) — Mobius6, CC BY-SA 4.0,
    "KakaoTalk 20190617 012231082.jpg"(2019 거리, 옥상 난간·굴뚝·쌍등 가로등·안내판) — 쟝천, CC BY-SA 4.0.
  - 정면 방향: 주소 길(신포로23번길)이 북동쪽 면 앞을 지나고, 검은 이웃(way 1555992697)이 정면과 한 줄로 남동쪽(사진의 왼쪽)에,
    빈 공터가 북서쪽(사진의 오른쪽)에 있어 북동쪽 면을 정면으로 정했어요.
  - 정면 너비: OSM 윤곽은 북동쪽 변이 16.1 m 인데, 사진(1층 문을 잣대로 정면 약 12 m, 정면 5칸·옆면 창 여섯)과 맞지 않아
    윤곽을 가운데 기준으로 90° 돌려 정면 12.0 m, 깊이 16.1 m 로 놓았어요(넓이·가운데는 OSM 과 같음).
  - 높이: 문(약 2.2 m)과 3층 창을 잣대로 어림 — 처마 돌림띠 12.0 m, 옥상 마당 약 12.7 m(지붕 물매 13°), 굴뚝 꼭대기 약 15.0 m.
좌표: 미터, x = 동쪽, y = 위, z = 남쪽. 원점 = data/world.js center [126.620574, 37.473273] (OSM 건물 가운데).
  경위도 → 미터: x = (lon - 126.620574) × 111320·cos(37.473273°), z = -(lat - 37.473273) × 110540.
  건물은 '건물 좌표'(u = 정면에서 볼 때 오른쪽, w = 정면 바깥쪽)로 만든 뒤 마지막에 지도 방향으로 돌려요(정면이 북동 33.6°).
사용: python tools/make_daebul_hotel.py assets/daebul-hotel/daebul-hotel.glb
      (CROP="u,w,r" 를 주면 그 둘레만 잘라 저장 — 가까이 보는 렌더 확인용, 건물 좌표)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, blob, _soft
from make_baedari import GridMesh, presplit

H = hexcol
# ── 건물 좌표 (OSM way 469382592 의 네 모서리) ────────────────────────────────
O = np.array([-0.025, 0.05])                    # 네 모서리 가운데 (지도 x, z)
DR = np.array([-0.8330, -0.5533])               # 정면에서 볼 때 오른쪽 (u) → 북서
NF = np.array([0.5533, -0.8330])                # 정면 바깥 (w) → 북동 (신포로23번길)
def to_world(u, w): return O + DR * u + NF * w
def to_local(x, z): d = np.array([x, z], float) - O; return float(d @ DR), float(d @ NF)

W, D = 12.0, 16.1                               # 정면 너비, 깊이 (OSM 윤곽 12.0 × 16.1 m — 정면은 짧은 변 길이, 아래 설명)
HW, HD = W / 2, D / 2
Y_PL = 0.4                                      # 받침돌
Y_F2 = 4.65                                     # 2층 바닥 = 발코니 바닥
Y_SC = (8.3, 8.6)                               # 2·3층 사이 돌띠
Y_W1, Y_W2, Y_W3 = (1.1, 3.2), (5.45, 7.55), (9.25, 10.9)   # 층마다 창 아래·위
Y_FZ = (11.2, 11.42)                            # 처마 밑 띠
EAVE = 12.0                                     # 처마 돌림띠 위
OVH = 0.5                                       # 지붕 내밀기
PITCH = math.radians(13)                       # 낮은 물매 (정면 사진에서 지붕이 거의 안 보임)
INSET = 3.2                                     # 옥상 마당까지 (지붕 가장자리에서)
TOP = EAVE + INSET * math.tan(PITCH)            # 옥상 마당 높이
BAYS = [-4.35, -2.3, 0.0, 2.3, 4.35]
G_WIN = [-4.95, -3.2, -1.3, 4.3]                 # 1층 창 (사진: 문 왼쪽 셋, 오른쪽 하나)
G_DOOR = 1.3                                    # 1층 아치 문 가운데 (오른쪽으로 비킴)
VER = 2.5                                       # 베란다 깊이
POSTS = [-5.9, -4.0, -2.05, -0.15, 2.75, 5.9]   # 베란다 기둥 (가운데 넓은 칸이 문 앞)
STREET_W = 14.2                                 # 신포로23번길 가운데 (w, OSM 길 중심선 13.5 m — 보행 거리 포장 가운데)

C = {k: H(v) for k, v in dict(
    white="#f2f1ec", white2="#e3e2dc", white3="#d2d1ca", louv="#f5f4ef", louv2="#c9c8c1",
    grey="#8f918f", grey2="#a3a5a2", grey3="#7a7c7a", stone="#9b9c98", plinth="#7f807c",
    reveal="#7c3c30", rev2="#6a3329", glass="#5d7480", glass2="#4f6470", fan="#6a8492",
    roof="#62686c", roof2="#5a6064", roof3="#6a7074", ridge="#4a4e51", deck="#9a9b97", deck2="#8d8e8a",
    pipe="#3e4246", cop="#b9bab4", tarp="#34506e", tarp2="#2b425c",
    black="#3e4043", black2="#46484b", black3="#54575a", bframe="#2b2c2e", photo1="#cfc8b4", photo2="#b8ae98", photo3="#9d9481",
    broof="#4a4d50", broof2="#53565a", chim="#9b4a38",
    pave="#b9b6ae", pave2="#a9a69e", pave3="#c7c4bc", lot="#a5a6a2", lot2="#979894", gran="#c4c0b6", gran2="#b2aea4", curb="#8e8c86",
    planter="#a9a59b", planter2="#959187", soil="#5b4433", leaf="#3f7a3c", leaf2="#4f8f47", leaf3="#356b34",
    box="#a5603a", box2="#8f5131", lamp="#26292c", lampg="#f3ecd2", board="#4a3526", board2="#3a2a1e", boardf="#e6e1d3",
    pergola="#6b4c34", pergr="#ecebe5", bench="#8a6a4a", cone="#e8692c",
).items()}
BRICKS = [H(c) for c in ("#a85e4d", "#9f5646", "#b16855", "#975044", "#ad6450", "#a35a4a")]   # 햇빛 받은 옆면 사진 색(#a16b61 둘레)에 맞춤
BRW = [0.26, 0.22, 0.18, 0.14, 0.1, 0.1]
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


class Face:
    """벽 한 면: o = 밖에서 볼 때 왼쪽 아래(높이 0), r = 오른쪽, n = 바깥. 면 위 좌표 (a, y, 깊이 d)."""
    def __init__(s, o, n):
        s.o = np.array(o, float); s.n = np.array(n, float); s.r = np.cross([0, 1.0, 0], s.n)
    def P(s, a, y, d=0.0): return s.o + s.r * a + np.array([0.0, y, 0.0]) + s.n * d
    def quad(s, m, a0, a1, y0, y1, d, col):
        m.quad(s.P(a0, y0, d), s.P(a1, y0, d), s.P(a1, y1, d), s.P(a0, y1, d), col)
    def slab(s, m, a0, a1, y0, y1, d0, d1, col, top=None, ends=True, bottom=True):
        """면에 붙은 네모 덩어리 (돌띠·창턱·기둥)."""
        m.quad(s.P(a0, y0, d1), s.P(a1, y0, d1), s.P(a1, y1, d1), s.P(a0, y1, d1), col)
        m.quad(s.P(a0, y1, d0), s.P(a1, y1, d0), s.P(a1, y1, d1), s.P(a0, y1, d1), top or tone(col, 3, 0.05))
        if bottom: m.quad(s.P(a0, y0, d0), s.P(a1, y0, d0), s.P(a1, y0, d1), s.P(a0, y0, d1), dk(col, 0.8))
        if ends:
            for a in (a0, a1): m.quad(s.P(a, y0, d0), s.P(a, y1, d0), s.P(a, y1, d1), s.P(a, y0, d1), dk(col, 0.9))


FRONT = Face((-HW, 0, HD), (0, 0, 1)); RIGHT = Face((HW, 0, HD), (1, 0, 0))
BACK = Face((HW, 0, -HD), (0, 0, -1)); LEFT = Face((-HW, 0, -HD), (-1, 0, 0))


# ── 벽돌 ─────────────────────────────────────────────────────────────────────
RH, CW = 0.3, 1.15
def brick_col(j, ci, seed):
    h = Hh(j, ci, seed); acc = 0.0; base = BRICKS[0]
    for col, w in zip(BRICKS, BRW):
        acc += w
        if h <= acc: base = col; break
    row = 1 + 0.06 * (Hh(j, seed, 7) - 0.5)
    return [min(1.0, c * row) for c in base]


def bricks(m, F, a0, a1, y0, y1, cuts=(), seed=0, d=0.0):
    """면 F 의 a0~a1, y0~y1 을 벽돌 칸(줄마다 엇갈림)으로 채워요. cuts = [(a0, a1, y0, y1)] 은 비워요."""
    j0, j1 = int(math.floor(y0 / RH + 1e-6)), int(math.ceil(y1 / RH - 1e-6))
    for j in range(j0, j1):
        yb, yt = max(y0, j * RH), min(y1, (j + 1) * RH)
        if yt - yb < 1e-4: continue
        rc = [c for c in cuts if c[2] < yt - 1e-4 and c[3] > yb + 1e-4 and c[0] < a1 and c[1] > a0]
        off = (j % 2) * CW * 0.5 + (j % 5) * 0.07
        k0, k1 = int(math.floor((a0 + off) / CW)), int(math.ceil((a1 + off) / CW))
        xs = sorted(set([min(max(k * CW - off, a0), a1) for k in range(k0, k1 + 1)] + [a0, a1]
                        + [v for c in rc for v in (c[0], c[1]) if a0 + 1e-4 < v < a1 - 1e-4]))
        for i in range(len(xs) - 1):
            xa, xb = xs[i], xs[i + 1]
            if xb - xa < 1e-4: continue
            ac = (xa + xb) / 2; col = brick_col(j, int(math.floor((ac + off) / CW)), seed)
            cc = [c for c in rc if c[0] < xb - 1e-4 and c[1] > xa + 1e-4]
            ys = sorted(set([yb, yt] + [v for c in cc for v in (c[2], c[3]) if yb + 1e-4 < v < yt - 1e-4]))
            for q in range(len(ys) - 1):
                yc = (ys[q] + ys[q + 1]) / 2
                if any(c[0] - 1e-4 <= ac <= c[1] + 1e-4 and c[2] - 1e-4 <= yc <= c[3] + 1e-4 for c in cc): continue
                F.quad(m, xa, xb, ys[q], ys[q + 1], d, col)


def reveal(m, F, a0, a1, y0, y1, dep, col=None, bottom=True):
    col = col or C["reveal"]
    for (sa, ya, sb, yb) in ((a0, y0, a0, y1), (a1, y0, a1, y1), (a0, y1, a1, y1)) + (((a0, y0, a1, y0),) if bottom else ()):
        m.quad(F.P(sa, ya), F.P(sb, yb), F.P(sb, yb, -dep), F.P(sa, ya, -dep), col)


# ── 덧문 창 ───────────────────────────────────────────────────────────────────
def louvres(m, F, a0, a1, y0, y1, d, col=None):
    """닫힌 루버 덧문 한 짝: 뒤판(그늘) + 비스듬한 살 + 틀."""
    col = col or C["louv"]; fw = 0.065
    F.quad(m, a0, a1, y0, y1, d - 0.05, C["louv2"])
    n = max(3, int((y1 - y0 - 2 * fw) / 0.11))
    for k in range(n):
        yt = y1 - fw - (y1 - y0 - 2 * fw) * k / n; yb = yt - (y1 - y0 - 2 * fw) / n * 0.8
        m.quad(F.P(a0 + fw, yb, d - 0.045), F.P(a1 - fw, yb, d - 0.045), F.P(a1 - fw, yt, d), F.P(a0 + fw, yt, d), col)
    ym = (y0 + y1) / 2
    for (b0, b1) in ((y0, y0 + fw * 1.3), (y1 - fw, y1), (ym - fw / 2, ym + fw / 2)): F.slab(m, a0, a1, b0, b1, d - 0.05, d + 0.015, col, ends=False)
    for (b0, b1) in ((a0, a0 + fw), (a1 - fw, a1)): F.slab(m, b0, b1, y0, y1, d - 0.05, d + 0.015, col, bottom=False)


def head(m, F, a0, a1, y1, big=False):
    """회색 창머리: 납작한 띠 + 위 돌림 덮개."""
    e = 0.2 if big else 0.14
    F.slab(m, a0 - e, a1 + e, y1, y1 + 0.2, 0.0, 0.09, C["grey"])
    F.slab(m, a0 - e - 0.08, a1 + e + 0.08, y1 + 0.2, y1 + 0.32, 0.0, 0.17, C["grey2"], top=C["cop"])


def shutter_window(m, F, cuts, ac, y0, y1, w, seed=0, sill=True, hd=True, big=False):
    """닫힌 흰 루버 덧문 창: 벽 구멍(옆 두께), 회색 둘레 틀, 덧문 두 짝, 창턱, 창머리."""
    a0, a1 = ac - w / 2, ac + w / 2; cuts.append((a0, a1, y0, y1)); dep = 0.2
    reveal(m, F, a0, a1, y0, y1, dep)
    F.quad(m, a0, a1, y0, y1, -dep, C["glass2"])
    louvres(m, F, a0 + 0.04, ac - 0.005, y0 + 0.04, y1 - 0.03, -0.1)
    louvres(m, F, ac + 0.005, a1 - 0.04, y0 + 0.04, y1 - 0.03, -0.1)
    t = 0.11                                                               # 회색 둘레 틀
    F.slab(m, a0 - t, a0, y0, y1, 0.0, 0.05, C["grey"], bottom=False); F.slab(m, a1, a1 + t, y0, y1, 0.0, 0.05, C["grey"], bottom=False)
    F.slab(m, a0 - t, a1 + t, y1, y1 + 0.001, 0.0, 0.05, C["grey"], ends=False)
    if sill: F.slab(m, a0 - 0.18, a1 + 0.18, y0 - 0.12, y0, 0.0, 0.13, C["grey2"], top=C["cop"])
    if hd: head(m, F, a0, a1, y1, big)


def arc_pts(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]


def arched_opening(m, F, cuts, ac, y0, spr, r, dep=0.24, nseg=10, ring=0.24, ringcol=None, seed=0, d=0.0):
    """반원 아치 구멍: 네모 구멍(위 끝 = spr + r)을 벽돌에서 비우고, 아치 밖 모서리(스팬드럴)를 벽돌색으로 채우고,
    아치 둘레에 벽돌 아치 테(조금 진한 색)와 안쪽 옆 두께 면을 붙여요."""
    a0, a1 = ac - r, ac + r; ytop = spr + r; cuts.append((a0, a1, y0, ytop))
    arc = arc_pts(ac, spr, r, math.pi, 0, nseg)
    for (cx_, sgn) in ((a0, 1), (a1, -1)):                                 # 스팬드럴
        corner = (cx_, ytop); pts = arc[:nseg // 2 + 1] if sgn > 0 else arc[nseg // 2:]
        for p, q in zip(pts, pts[1:]):
            m.tri(F.P(corner[0], corner[1], d), F.P(p[0], p[1], d), F.P(q[0], q[1], d), brick_col(int(p[1] / RH), int(p[0]), seed))
    ringc = ringcol or dk(BRICKS[0], 0.88)
    out = arc_pts(ac, spr, r + ring, math.pi, 0, nseg)
    for k in range(nseg):                                                   # 아치 테 (쐐기 벽돌)
        col = tone(ringc, k + seed, 0.08)
        m.quad(F.P(*arc[k], d + 0.025), F.P(*arc[k + 1], d + 0.025), F.P(*out[k + 1], d + 0.025), F.P(*out[k], d + 0.025), col)
    for k in range(nseg):                                                   # 아치 안쪽 두께
        p, q = arc[k], arc[k + 1]
        m.quad(F.P(p[0], p[1], d), F.P(q[0], q[1], d), F.P(q[0], q[1], d - dep), F.P(p[0], p[1], d - dep), C["reveal"])
    for a in (a0, a1): m.quad(F.P(a, y0, d), F.P(a, spr, d), F.P(a, spr, d - dep), F.P(a, y0, d - dep), C["reveal"])
    return arc


def fanlight(m, F, ac, spr, r, d, nseg=10, bars=5):
    """반원 채광창: 유리 + 흰 둘레 틀 + 부챗살."""
    arc = arc_pts(ac, spr, r, math.pi, 0, nseg); ctr = F.P(ac, spr, d)
    for p, q in zip(arc, arc[1:]): m.tri(ctr, F.P(p[0], p[1], d), F.P(q[0], q[1], d), C["fan"])
    inner = arc_pts(ac, spr, r - 0.09, math.pi, 0, nseg)
    for k in range(nseg):
        m.quad(F.P(*arc[k], d + 0.03), F.P(*arc[k + 1], d + 0.03), F.P(*inner[k + 1], d + 0.03), F.P(*inner[k], d + 0.03), C["white"])
    hub = arc_pts(ac, spr, r * 0.28, math.pi, 0, nseg)
    for k in range(nseg):
        m.quad(F.P(*hub[k], d + 0.035), F.P(*hub[k + 1], d + 0.035), F.P(*arc_pts(ac, spr, r * 0.2, math.pi, 0, nseg)[k + 1], d + 0.035),
               F.P(*arc_pts(ac, spr, r * 0.2, math.pi, 0, nseg)[k], d + 0.035), C["white"])
    for k in range(1, bars + 1):
        t = math.pi * k / (bars + 1); p0 = (ac + r * 0.25 * math.cos(t), spr + r * 0.25 * math.sin(t)); p1 = (ac + (r - 0.05) * math.cos(t), spr + (r - 0.05) * math.sin(t))
        m.beam(F.P(p0[0], p0[1], d + 0.03), F.P(p1[0], p1[1], d + 0.03), 0.045, 0.04, C["white"])
    F.slab(m, ac - r, ac + r, spr - 0.07, spr + 0.02, d, d + 0.06, C["white"])          # 가로 문틀


def glazed_leaves(m, F, a0, a1, y0, y1, d, cols=3, rows=4, kick=0.55):
    """흰 문틀 격자 유리문 두 짝."""
    am = (a0 + a1) / 2
    for b0, b1 in ((a0, am), (am, a1)):
        F.quad(m, b0, b1, y0, y1, d, C["white2"])
        g0, g1, h0, h1 = b0 + 0.1, b1 - 0.1, y0 + kick, y1 - 0.1
        F.quad(m, g0, g1, h0, h1, d + 0.005, C["glass"])
        for k in range(1, cols): a = g0 + (g1 - g0) * k / cols; F.slab(m, a - 0.025, a + 0.025, h0, h1, d, d + 0.035, C["white"], bottom=False)
        for k in range(1, rows): y = h0 + (h1 - h0) * k / rows; F.slab(m, g0, g1, y - 0.025, y + 0.025, d, d + 0.035, C["white"], ends=False)
        F.quad(m, g0, g1, y0 + 0.1, h0 - 0.08, d + 0.01, C["white"])
        for (q0, q1) in ((b0, g0), (g1, b1)): F.slab(m, q0, q1, y0, y1, d, d + 0.05, C["white"], bottom=False)
        F.slab(m, b0, b1, h1, y1, d, d + 0.05, C["white"], ends=False); F.slab(m, b0, b1, y0, y0 + 0.1, d, d + 0.05, C["white"], ends=False)
        F.slab(m, b0, b1, h0 - 0.08, h0, d, d + 0.05, C["white"], ends=False)
    F.slab(m, am - 0.03, am + 0.03, y0, y1, d, d + 0.07, C["white"], bottom=False)


def open_shutter(m, F, a0, a1, y0, y1):
    """활짝 열어 벽에 붙인 흰 루버 덧문 한 짝."""
    louvres(m, F, a0, a1, y0, y1, 0.1)


# ── 몸채 ─────────────────────────────────────────────────────────────────────
def front_face(m):
    F = FRONT; cuts = []; a = lambda u: u + HW                        # 정면 u → 면 좌표 a
    # 3층 창 다섯 (가운데 창 아래는 박공 꼭대기라 창턱 없음)
    for k, u in enumerate(BAYS): shutter_window(m, F, cuts, a(u), Y_W3[0], Y_W3[1], 1.0, seed=k, big=True, sill=(u != 0))
    # 2층: 덧문 창 넷 + 가운데 아치 문(발코니로)
    for k, u in enumerate(BAYS):
        if u == 0: continue
        shutter_window(m, F, cuts, a(u), Y_W2[0], Y_W2[1], 1.0, seed=10 + k, sill=False)
    r2 = 0.74; spr2 = 6.75
    arched_opening(m, F, cuts, a(0), Y_F2, spr2, r2, seed=3)
    F.quad(m, a(0) - r2, a(0) + r2, Y_F2, spr2, -0.2, C["glass2"])
    fanlight(m, F, a(0), spr2, r2 - 0.04, -0.16)
    glazed_leaves(m, F, a(0) - r2 + 0.04, a(0) + r2 - 0.04, Y_F2, spr2 - 0.07, -0.18, rows=4, kick=0.7)
    # 1층: 덧문 창 넷(문 왼쪽 셋, 오른쪽 하나) + 가운데에서 오른쪽으로 비킨 아치 유리문 (사진 그대로)
    for k, u in enumerate(G_WIN): shutter_window(m, F, cuts, a(u), Y_W1[0], Y_W1[1], 1.05, seed=20 + k)
    r1 = 0.82; spr1 = 2.45; dc = a(G_DOOR)
    arched_opening(m, F, cuts, dc, 0.0, spr1, r1, seed=5)
    F.quad(m, dc - r1, dc + r1, 0, spr1, -0.22, C["glass2"])
    fanlight(m, F, dc, spr1, r1 - 0.05, -0.17, bars=5)
    glazed_leaves(m, F, dc - r1 + 0.05, dc + r1 - 0.05, 0.0, spr1 - 0.07, -0.19, rows=4)
    F.slab(m, dc - 0.95, dc + 0.95, 0.0, 0.14, -0.22, 0.45, C["stone"])                           # 문턱 디딤돌
    for s in (-1, 1):                                                        # 문 양옆 열린 덧문
        b0 = dc + s * (r1 + 0.1); b1 = b0 + s * 0.78
        open_shutter(m, F, min(b0, b1), max(b0, b1), 0.05, spr1 + 0.2)
    # 벽돌 (받침돌 위 ~ 돌띠, 돌띠 위 ~ 처마 밑 띠)
    bricks(m, F, 0, W, Y_PL, Y_SC[0], cuts, seed=1); bricks(m, F, 0, W, Y_SC[1], Y_FZ[0], cuts, seed=2)
    # 붙임기둥 + 박공
    for s in (-1, 1):
        p = a(0) + s * 1.12
        F.slab(m, p - 0.2, p + 0.2, Y_F2 + 0.2, Y_SC[0] - 0.32, 0.0, 0.15, C["grey2"])
        F.slab(m, p - 0.26, p + 0.26, Y_F2, Y_F2 + 0.2, 0.0, 0.21, C["grey"])                 # 받침
        F.slab(m, p - 0.28, p + 0.28, Y_SC[0] - 0.32, Y_SC[0] - 0.2, 0.0, 0.23, C["grey"])    # 머리
        F.slab(m, p - 0.24, p + 0.24, Y_SC[0] - 0.2, Y_SC[0], 0.0, 0.19, C["grey3"])
    pw, ph = 1.55, Y_W3[0] - Y_SC[1] - 0.16; yb = Y_SC[1]; ac = a(0)
    F.slab(m, ac - pw, ac + pw, yb - 0.02, yb + 0.16, 0.0, 0.26, C["grey2"], top=C["cop"])    # 박공 밑 띠
    tri = [(ac - pw + 0.12, yb + 0.16), (ac + pw - 0.12, yb + 0.16), (ac, yb + 0.16 + ph)]
    m.tri(F.P(*tri[0], 0.12), F.P(*tri[1], 0.12), F.P(*tri[2], 0.12), C["grey2"])          # 박공 안판 (글자 없이)
    for (p, q) in ((tri[0], tri[2]), (tri[2], tri[1])):                                      # 박공 테 (빗돌림)
        dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
        if nx * (ac - p[0]) + ny * (yb + 0.3 - p[1]) > 0: nx, ny = -nx, -ny
        P0, P1 = (p[0] + nx * 0.14, p[1] + ny * 0.14), (q[0] + nx * 0.14, q[1] + ny * 0.14)
        m.quad(F.P(*p, 0.26), F.P(*q, 0.26), F.P(*P1, 0.26), F.P(*P0, 0.26), C["grey"])
        m.quad(F.P(*P0, 0.0), F.P(*P1, 0.0), F.P(*P1, 0.26), F.P(*P0, 0.26), C["cop"])
        m.quad(F.P(*p, 0.12), F.P(*q, 0.12), F.P(*q, 0.26), F.P(*p, 0.26), C["grey3"])
    return cuts


def side_face(m, F, wins3, wins2, wins1, seed, door=None):
    """옆면·뒷면: 층마다 덧문 창 (면 좌표 a)."""
    cuts = []
    for k, (ac, w) in enumerate(wins3): shutter_window(m, F, cuts, ac, Y_W3[0] + 0.05, Y_W3[1], w, seed=seed + k)
    for k, (ac, w) in enumerate(wins2): shutter_window(m, F, cuts, ac, Y_W2[0] + 0.1, Y_W2[1], w, seed=seed + 10 + k)
    for k, (ac, w) in enumerate(wins1): shutter_window(m, F, cuts, ac, Y_W1[0] + 0.3, Y_W1[1], w, seed=seed + 20 + k)
    if door is not None:
        ac = door; cuts.append((ac - 0.55, ac + 0.55, Y_PL, 2.6)); reveal(m, F, ac - 0.55, ac + 0.55, Y_PL, 2.6, 0.2, bottom=False)
        F.quad(m, ac - 0.55, ac + 0.55, Y_PL, 2.6, -0.2, C["white2"])
        for b in (ac - 0.5, ac + 0.02): F.quad(m, b, b + 0.48, Y_PL + 0.9, 2.45, -0.19, C["glass"])
        head(m, F, ac - 0.55, ac + 0.55, 2.6)
        F.slab(m, ac - 0.8, ac + 0.8, 0.0, Y_PL, 0.0, 0.6, C["stone"])                          # 문 앞 디딤돌
    bricks(m, F, 0, F_len(F), Y_PL, Y_SC[0], cuts, seed=seed); bricks(m, F, 0, F_len(F), Y_SC[1], Y_FZ[0], cuts, seed=seed + 1)


def F_len(F): return W if abs(F.n[2]) > 0.5 else D


def bands(m):
    """받침돌·돌띠·처마 밑 띠·덴틸·돌림띠를 네 면에 (모서리에서 맞물리게)."""
    for F in (FRONT, RIGHT, BACK, LEFT):
        L = F_len(F)
        for (p0, p1) in (((-0.08, HW + G_DOOR - 0.95), (HW + G_DOOR + 0.95, L + 0.08)) if F is FRONT else ((-0.08, L + 0.08),)):
            F.slab(m, p0, p1, 0.0, Y_PL, 0.0, 0.08, C["plinth"], top=C["stone"])
        F.slab(m, -0.13, L + 0.13, Y_SC[0], Y_SC[1], 0.0, 0.13, C["grey2"], top=C["cop"])
        F.slab(m, -0.02, L + 0.02, Y_FZ[0], Y_FZ[1], 0.0, 0.03, C["grey"])
        n = int(L / 0.32)
        for k in range(n + 1):                                                # 덴틸
            a = (L * k / n) if n else 0
            F.slab(m, a - 0.07, a + 0.07, Y_FZ[1], Y_FZ[1] + 0.16, 0.0, 0.14, C["grey2"], top=C["grey2"])
        F.slab(m, -0.1, L + 0.1, Y_FZ[1], Y_FZ[1] + 0.06, 0.0, 0.08, C["grey3"], ends=False)
        F.slab(m, -0.2, L + 0.2, Y_FZ[1] + 0.16, Y_FZ[1] + 0.3, 0.0, 0.24, C["grey"], top=C["grey2"])
        F.slab(m, -0.35, L + 0.35, Y_FZ[1] + 0.3, EAVE, 0.0, 0.42, C["grey2"], top=C["cop"])
    for F, a in ((FRONT, 0.12), (FRONT, W - 0.12)):                          # 앞 모서리 선홈통
        F.slab(m, a - 0.06, a + 0.06, 0.15, Y_FZ[0], 0.08, 0.2, C["pipe"], bottom=False)
        F.slab(m, a - 0.1, a + 0.1, Y_FZ[0] - 0.4, Y_FZ[0], 0.06, 0.24, C["pipe"])
    for F, a in ((BACK, 0.3), (BACK, W - 0.3)):
        F.slab(m, a - 0.06, a + 0.06, 0.15, Y_FZ[0], 0.08, 0.2, C["pipe"], bottom=False)


def body(m):
    front_face(m)
    # 오른쪽(북서, 공터 쪽): 면 a = 0(앞) → 16.1(뒤). 3층 창 여섯(앞쪽 둘은 붙어 있어요), 2층 넷, 1층 작은 창 둘 + 옆문
    side_face(m, RIGHT, [(1.35, 0.95), (3.05, 0.95), (5.6, 0.95), (8.3, 0.95), (11.0, 0.95), (13.8, 0.95)],
              [(3.0, 0.9), (5.6, 0.9), (9.6, 0.9), (13.4, 0.9)], [(4.2, 0.8), (13.6, 0.9)], seed=40, door=10.4)
    # 뒤(남서): a = 0 (북서 끝) → 12
    side_face(m, BACK, [(1.9, 0.95), (4.6, 0.95), (7.4, 0.95), (10.1, 0.95)], [(2.4, 0.9), (6.0, 0.9), (9.6, 0.9)],
              [(9.4, 0.9)], seed=60, door=3.4)
    # 왼쪽(남동, 검은 이웃 쪽): a = 0(뒤) → 16.1(앞)
    side_face(m, LEFT, [(2.3, 0.95), (5.6, 0.95), (9.0, 0.95), (12.6, 0.95)], [(3.6, 0.9), (8.2, 0.9), (12.9, 0.9)], [], seed=80)
    bands(m)
    # 안쪽 바닥(아치 문으로 보이는 곳)
    m.quad(V(-HW, 0.02, HD), V(HW, 0.02, HD), V(HW, 0.02, -HD), V(-HW, 0.02, -HD), C["deck2"])


# ── 지붕 ─────────────────────────────────────────────────────────────────────
def roof(m):
    """낮은 모임지붕 + 옥상 마당. 기와 줄(처마와 나란한 띠)과 내림마루."""
    x0, x1, z0, z1 = -HW - OVH, HW + OVH, -HD - OVH, HD + OVH
    tx0, tx1, tz0, tz1 = x0 + INSET, x1 - INSET, z0 + INSET, z1 - INSET
    y0, y1 = EAVE, TOP
    out = [V(x0, y0, z1), V(x1, y0, z1), V(x1, y0, z0), V(x0, y0, z0)]
    inn = [V(tx0, y1, tz1), V(tx1, y1, tz1), V(tx1, y1, tz0), V(tx0, y1, tz0)]
    nb = 4
    for i in range(4):
        a, b, c, d = out[i], out[(i + 1) % 4], inn[(i + 1) % 4], inn[i]
        for k in range(nb):
            t0, t1 = k / nb, (k + 1) / nb
            p0, p1 = a + (d - a) * t0, b + (c - b) * t0; q0, q1 = a + (d - a) * t1, b + (c - b) * t1
            col = mix(C["roof"], C["roof2"], 0.5)
            m.quad(p0, p1, q1, q0, tone(col, i * 13 + k, 0.03))
            m.quad(q0 + V(0, 0.03, 0), q1 + V(0, 0.03, 0), q1 + V(0, 0.0, 0), q0, dk(col, 0.92))      # 기와 줄 턱 (흐리게)
        m.beam(a + V(0, 0.06, 0), d + V(0, 0.06, 0), 0.2, 0.14, C["ridge"])                             # 내림마루
    # 처마 끝 물받이 + 처마 밑면
    for i in range(4):
        a, b = out[i], out[(i + 1) % 4]; m.beam(a - V(0, 0.05, 0), b - V(0, 0.05, 0), 0.12, 0.14, C["grey3"])
    m.quad(V(x0, y0 - 0.01, z1), V(x1, y0 - 0.01, z1), V(x1, y0 - 0.01, z0), V(x0, y0 - 0.01, z0), C["grey3"])
    # 옥상 마당 바닥 + 흰 난간
    m.quad(inn[0] + V(0, 0.02, 0), inn[1] + V(0, 0.02, 0), inn[2] + V(0, 0.02, 0), inn[3] + V(0, 0.02, 0), C["deck"])
    for i in range(4):
        a, b = inn[i] + V(0, 0.02, 0), inn[(i + 1) % 4] + V(0, 0.02, 0)
        m.beam(a + V(0, 0.08, 0), b + V(0, 0.08, 0), 0.24, 0.16, C["cop"])                             # 턱돌
        L = np.linalg.norm(b - a); n = int(L / 0.24)
        dvec = (b - a) / L; inward = np.array([-dvec[2], 0, dvec[0]]) * 0.0
        for k in range(n + 1):
            p = a + (b - a) * k / n
            w = 0.09 if k % 5 == 0 else 0.04
            m.box((p[0], p[1] + 0.16, p[2]), (w, 0.88 if k % 5 else 0.95, w), C["white"])
        m.beam(a + V(0, 1.05, 0), b + V(0, 1.05, 0), 0.08, 0.06, C["white"]); m.beam(a + V(0, 0.3, 0), b + V(0, 0.3, 0), 0.06, 0.05, C["white"])
    # 작은 회색 옥탑 (앞 왼쪽 — 옥상 마당으로 나가는 계단 머리)
    cx, cz = tx0 + 1.2, tz1 - 1.1
    m.box((cx, y1, cz), (1.7, 2.1, 1.5), C["grey2"], top=C["cop"])
    m.box((cx, y1 + 2.1, cz), (1.9, 0.12, 1.7), C["grey3"])
    m.box((cx + 0.86, y1 + 0.05, cz), (0.02, 1.85, 0.8), C["grey3"])                  # 문 (안쪽 면)
    # 벽돌 굴뚝 (뒤 오른쪽, 지붕면에서 솟음)
    gx, gz = HW - 1.9, -HD + 2.2
    yb = EAVE + min(gz - 0.45 - z0, x1 - gx - 0.55) * math.tan(PITCH) - 0.05
    for j in range(int((TOP + 1.7 - yb) / 0.3) + 1):
        y = yb + j * 0.3; h = min(0.3, TOP + 1.7 - y)
        if h <= 0.01: break
        m.box((gx, y, gz), (1.05, h, 0.85), brick_col(j, 3, 77), top=brick_col(j, 4, 78))
    yt = TOP + 1.7
    m.box((gx, yt, gz), (1.25, 0.16, 1.05), C["grey2"], top=C["cop"]); m.box((gx, yt + 0.16, gz), (1.0, 0.12, 0.8), C["grey3"])
    for s in (-0.2, 0.2): m.cyl((gx + s, gz), 0.12, 0.12, yt + 0.28, yt + 0.55, C["grey3"], seg=8)
    # 작은 장식 뾰족 끝 (앞 오른쪽 내림마루 꼭대기)
    fx, fz = tx1, tz1
    m.cyl((fx, fz), 0.16, 0.12, y1, y1 + 0.25, C["ridge"], seg=8); m.cyl((fx, fz), 0.12, 0.0, y1 + 0.25, y1 + 0.95, C["ridge"], seg=8)
    m.cyl((fx, fz), 0.03, 0.03, y1 + 0.95, y1 + 1.3, C["ridge"], seg=4)


# ── 베란다·발코니 ─────────────────────────────────────────────────────────────
def baluster(m, x, y, z, h):
    """둥글게 깎은 동자 기둥 (아래 받침, 불룩한 몸, 목)."""
    c = C["white"]
    m.cyl((x, z), 0.045, 0.07, y, y + h * 0.35, c, seg=6, cap=False)
    m.cyl((x, z), 0.07, 0.035, y + h * 0.35, y + h * 0.8, c, seg=6, cap=False)
    m.cyl((x, z), 0.035, 0.05, y + h * 0.8, y + h, c, seg=6, cap=False)


def balustrade(m, a, b, y, h=1.0, step=0.22, rail=0.16, newel=True):
    """흰 난간: 아래 턱 + 동자 기둥 + 손잡이 (a, b = (x, z))."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(2, int(L / step))
    m.beam(V(a[0], y + 0.06, a[1]), V(b[0], y + 0.06, b[1]), 0.18, 0.12, C["white2"])
    for k in range(1, n):
        p = a + (b - a) * k / n; baluster(m, p[0], y + 0.12, p[1], h - 0.24)
    m.beam(V(a[0], y + h - 0.06, a[1]), V(b[0], y + h - 0.06, b[1]), rail, 0.12, C["white"])
    if newel:
        for p in (a, b): m.box((p[0], y, p[1]), (0.22, h + 0.08, 0.22), C["white"], top=C["white2"])


def verandah(m):
    z0, z1 = HD, HD + VER; yb = 0.15
    # 바닥 (돌판) + 디딤돌
    m.box((0, 0, (z0 + z1) / 2 + 0.05), (W + 0.5, yb, VER + 0.1), C["stone"], top=C["pave3"])
    m.box((0, 0, z1 + 0.35), (3.6, 0.08, 0.6), C["stone"], top=C["pave3"])
    # 기둥
    for k, u in enumerate(POSTS):
        zc = z1 - 0.3
        m.box((u, yb, zc), (0.58, 0.32, 0.58), C["white2"], top=C["white"])
        m.box((u, yb + 0.32, zc), (0.42, 3.1, 0.42), C["white"])
        m.box((u, yb + 3.42, zc), (0.56, 0.1, 0.56), C["white2"]); m.box((u, yb + 3.52, zc), (0.64, 0.1, 0.64), C["white"])
    # 띠보(엔태블러처) — 앞과 양옆
    ytop = Y_F2 - 0.12
    m.box((0, 3.77, z1 - 0.3), (W + 0.45, ytop - 3.77, 0.62), C["white"], top=C["white"])
    for u in (-HW - 0.05, HW + 0.05):
        m.box((u, 3.77, (z0 + z1) / 2 - 0.15), (0.5, ytop - 3.77, VER - 0.3), C["white"])
    m.box((0, 3.77 + 0.05, z1 + 0.01), (W + 0.5, 0.06, 0.04), C["white3"])                          # 띠보 아래 선
    m.box((0, ytop - 0.18, z1 + 0.01), (W + 0.5, 0.06, 0.04), C["white3"])
    # 발코니 바닥판 (앞으로 조금 내민 처마 테)
    m.box((0, ytop, (z0 + z1) / 2 + 0.08), (W + 0.7, 0.14, VER + 0.16), C["white2"], top=C["deck"])
    m.box((0, ytop + 0.14, z1 + 0.08), (W + 0.7, 0.07, 0.16), C["white"])
    # 베란다 천장과 들보
    m.quad(V(-HW, 3.77, z0), V(HW, 3.77, z0), V(HW, 3.77, z1 - 0.3), V(-HW, 3.77, z1 - 0.3), C["white3"])
    for u in POSTS[1:-1]: m.box((u, 3.6, (z0 + z1) / 2 - 0.15), (0.26, 0.18, VER - 0.3), C["white2"])
    m.cyl((G_DOOR, z0 + 1.2), 0.18, 0.1, 3.55, 3.77, C["lamp"], seg=8)                                   # 천장 등
    # 발코니 난간 (앞 + 양옆)
    yr = Y_F2
    xa, xb, zf = -HW - 0.25, HW + 0.25, z1 + 0.05
    balustrade(m, (xa, zf), (xb, zf), yr)
    balustrade(m, (xa, z0 + 0.05), (xa, zf), yr); balustrade(m, (xb, z0 + 0.05), (xb, zf), yr)
    for u in POSTS[1:-1]: m.box((u, yr, zf), (0.22, 1.08, 0.22), C["white"], top=C["white2"])
    # 1층 낮은 난간 (바깥칸 사이, 가운데 칸은 드나드는 곳)
    zr = z1 - 0.3
    for i in (0, 1, 2, 4):
        balustrade(m, (POSTS[i] + 0.21, zr), (POSTS[i + 1] - 0.21, zr), yb, h=0.9, newel=False)
    for u in (POSTS[0], POSTS[-1]): balustrade(m, (u, z0 + 0.1), (u, zr - 0.21), yb, h=0.9, newel=False)


# ── 이웃 ─────────────────────────────────────────────────────────────────────
def osm_ring(way_id):
    import json
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref", "daebul-hotel-osm.json"), encoding="utf-8"))
    lat0, lon0 = 37.473273, 126.620574; k = 111320 * math.cos(math.radians(lat0))
    for e in d["elements"]:
        if e["type"] == "way" and e["id"] == way_id:
            return [to_local((g["lon"] - lon0) * k, -(g["lat"] - lat0) * 110540) for g in e["geometry"]][:-1]
    raise KeyError(way_id)


def black_building(m, rng):
    """왼쪽 검은 외벽 2층 이웃(way 1555992697): 세로 판 외벽, 옛 사진 패널(색 판), 유리문, 박공지붕, 붉은 벽돌 굴뚝."""
    ring = osm_ring(1555992697)
    us = [p[0] for p in ring]; ws = [p[1] for p in ring]
    u0, u1, w0, w1 = min(us), max(us), min(ws), max(ws)               # 약 -20.6 ~ -11.5, -10.6 ~ 6.5
    Hb = 7.2
    m.box(((u0 + u1) / 2, 0, (w0 + w1) / 2), (u1 - u0, Hb, w1 - w0), C["black2"], top=C["broof"])
    # 세로 판자 줄 (앞·오른쪽 옆면)
    Fb = Face((u0, 0, w1), (0, 0, 1)); L = u1 - u0
    for k in range(int(L / 1.5)):
        a = 0.75 + k * 1.5; Fb.quad(m, a - 0.03, a + 0.03, 0.3, Hb - 0.2, 0.012, C["black3"])
    Fs = Face((u1, 0, w1), (1, 0, 0))
    for k in range(int((w1 - w0) / 1.5)):
        a = 0.75 + k * 1.5; Fs.quad(m, a - 0.03, a + 0.03, 0.3, Hb - 0.2, 0.012, C["black3"])
    # 서쪽 옆면·뒷면: 짙은 회색 판(판마다 조금 다른 색), 창, 문 — 구멍처럼 보이지 않게
    Fw = Face((u0, 0, w0), (-1, 0, 0)); Fk = Face((u1, 0, w0), (0, 0, -1))
    for F, LL, wins in ((Fw, w1 - w0, ((2.0, 3.3), (6.5, 7.8), (11.0, 12.3), (14.6, 15.9))), (Fk, u1 - u0, ((1.5, 2.8), (5.2, 6.5)))):
        npn = max(2, int(LL / 3.0))
        for k in range(npn):
            a0, a1 = LL * k / npn + 0.05, LL * (k + 1) / npn - 0.05
            F.quad(m, a0, a1, 0.35, Hb - 0.25, 0.01, tone(C["black2"] if k % 2 else C["black3"], k * 5 + int(LL), 0.08))
        F.slab(m, 0.0, LL, Hb - 0.25, Hb, 0.0, 0.1, C["bframe"])                                          # 처마 띠
        F.slab(m, 0.0, LL, 0.0, 0.35, 0.0, 0.06, C["curb"])                                               # 받침
        for (a0, a1) in wins:                                                                          # 2층 창
            if a1 > LL - 0.4: continue
            F.slab(m, a0 - 0.08, a1 + 0.08, 4.25, 5.75, 0.0, 0.05, C["bframe"])
            F.quad(m, a0, a1, 4.35, 5.65, 0.055, C["glass2"])
        a0 = wins[0][0]
        F.quad(m, a0, a0 + 1.0, 0.35, 2.4, 0.02, C["bframe"]); F.quad(m, a0 + 0.08, a0 + 0.92, 0.4, 2.32, 0.03, C["black3"])   # 1층 문
    # 1층 유리문 + 2층 사진 패널 (앞)
    Fb.slab(m, 0.6, L - 0.6, 3.3, 3.55, 0.0, 0.5, C["bframe"])                                          # 1층 위 차양 띠
    for k, (a0, a1) in enumerate(((0.9, 3.0), (3.6, 5.6), (6.2, 8.4))):
        Fb.quad(m, a0, a1, 0.1, 2.9, 0.01, C["glass2"] if k != 1 else C["glass"])
        Fb.slab(m, a0 - 0.06, a1 + 0.06, 2.9, 3.0, 0.0, 0.06, C["bframe"]); Fb.slab(m, (a0 + a1) / 2 - 0.03, (a0 + a1) / 2 + 0.03, 0.1, 2.9, 0.0, 0.06, C["bframe"])
    for k, (a0, a1) in enumerate(((0.8, 2.9), (3.4, 5.6), (6.1, 8.3))):                                  # 사진 패널 (그림 없이 바랜 색 판)
        Fb.slab(m, a0 - 0.1, a1 + 0.1, 3.95, 6.55, 0.0, 0.08, C["bframe"])
        tones = [C["photo1"], C["photo2"], C["photo3"]]
        for i in range(3):
            for j in range(2):
                Fb.quad(m, a0 + (a1 - a0) * i / 3, a0 + (a1 - a0) * (i + 1) / 3, 4.05 + 2.4 * j / 2, 4.05 + 2.4 * (j + 1) / 2, 0.085,
                        tone(tones[(i + j + k) % 3], k * 7 + i * 3 + j, 0.06))
    for k, (a0, a1) in enumerate(((1.5, 4.0), (7.0, 9.5), (12.0, 14.5))):                                  # 옆면 패널
        Fs.slab(m, a0 - 0.1, a1 + 0.1, 4.6, 6.7, 0.0, 0.08, C["bframe"])
        Fs.quad(m, a0, a1, 4.7, 6.6, 0.085, tone(C["photo2"], k, 0.08))
        Fs.quad(m, a0, (a0 + a1) / 2, 4.7, 5.6, 0.09, tone(C["photo3"], k + 9, 0.08))
    # 박공지붕 (용마루는 길과 나란히 u 방향)
    wm = (w0 + w1) / 2; rise = 2.0; o = 0.35
    for s in (-1, 1):
        wa, wb = (w1 + o, wm) if s > 0 else (w0 - o, wm)
        ya, yb_ = Hb - 0.15, Hb - 0.15 + rise                                                         # 줄무늬 없는 한 장 (가물거림 방지)
        m.quad(V(u0 - o, ya, wa), V(u1 + o, ya, wa), V(u1 + o, yb_, wb), V(u0 - o, yb_, wb), C["broof"] if s > 0 else C["broof2"])
    for u in (u0, u1):
        m.tri(V(u, Hb, w1), V(u, Hb, w0), V(u, Hb + rise - 0.1, wm), C["black2"])
    m.beam(V(u0 - o, Hb + rise - 0.1, wm), V(u1 + o, Hb + rise - 0.1, wm), 0.25, 0.16, C["ridge"])
    for j in range(8):                                                                                  # 붉은 벽돌 굴뚝
        m.box((u1 - 1.2, Hb + 0.6 + j * 0.3, wm + 1.2), (0.8, 0.3, 0.8), brick_col(j, 9, 5))
    m.box((u1 - 1.2, Hb + 3.0, wm + 1.2), (0.95, 0.12, 0.95), C["grey"])
    # 호텔과 사이 낮은 검은 연결 벽(문)
    m.box(((u1 + -HW) / 2, 0, 3.0), (-HW - u1, 4.2, 6.6), C["black2"], top=C["broof"])
    Fl = Face((u1, 0, 6.3), (0, 0, 1))
    Fl.quad(m, 0.6, -HW - u1 - 0.6, 0.05, 2.6, 0.01, C["glass2"]); Fl.slab(m, 0.4, -HW - u1 - 0.4, 2.6, 2.75, 0.0, 0.08, C["bframe"])
    return (u0, u1, w0, w1)


# ── 땅·거리 소품 ─────────────────────────────────────────────────────────────
GU0, GU1, GW0, GW1 = -26.0, 30.0, -17.0, 20.5                            # 땅판 범위 (건물 좌표)
def rim_t(u, w):
    """가장자리 스며듦 0(안) → 1(가장자리)."""
    du = max(GU0 + 6 - u, u - (GU1 - 6), 0) / 6; dw = max(GW0 + 5 - w, w - (GW1 - 5), 0) / 5
    return float(np.clip(max(du, dw), 0, 1))


def ground_col(u, w):
    on_street = STREET_W - 3.4 < w < STREET_W + 3.4
    if on_street:
        base = mix(C["gran"], C["gran2"], 0.5 * _soft(u * 2.3, w * 2.3, 0.7))
    elif u > HW + 1.0 or w < -HD - 1.0:                                   # 북서 공터 · 뒤
        base = mix(C["lot"], C["lot2"], 0.55 * _soft(u * 2, w * 2, 0.6))
    else:
        base = mix(C["pave"], C["pave2"], 0.5 * _soft(u * 2, w * 2, 0.6))
    t = rim_t(u, w)
    return mix(base, MAPBG, t ** 1.5 * 0.85)


def ground(m):
    st = 1.6
    us = np.arange(GU0, GU1 + 1e-6, st); ws = np.arange(GW0, GW1 + 1e-6, st)
    def y(u, w): return 0.03 - 0.25 * rim_t(u, w) ** 2
    for i in range(len(us) - 1):
        for j in range(len(ws) - 1):
            ua, ub, wa, wb = us[i], us[i + 1], ws[j], ws[j + 1]
            uc, wc = (ua + ub) / 2, (wa + wb) / 2
            if -HW - 0.2 < uc < HW + 0.2 and -HD - 0.2 < wc < HD + 0.2: continue
            n0 = len(m.p)
            lotq = (uc > HW + 1.0 or wc < -HD - 1.0) and not (STREET_W - 3.4 < wc < STREET_W + 3.4)
            f = 1.0 + (0.015 if (int(math.floor(uc / 4.8)) + int(math.floor(wc / 4.8))) % 2 else -0.015) if lotq else 1.0
            for (u, w) in ((ua, wa), (ub, wa), (ub, wb), (ua, wb)):
                m.p.append(V(u, y(u, w), w)); m.c.append([min(1.0, c * f) for c in ground_col(u, w)])
            m.i += [n0, n0 + 1, n0 + 2, n0, n0 + 2, n0 + 3]
    # 거리 가운데 배수 줄 + 포장 띠 무늬
    m.beam(V(GU0 + 6, 0.04, STREET_W), V(GU1 - 6, 0.04, STREET_W), 0.35, 0.03, C["curb"])          # 거리 가운데 배수 줄 (이어진 띠)
    for wv in (STREET_W - 3.4, STREET_W + 3.4):
        m.beam(V(GU0 + 5, 0.045, wv), V(GU1 - 5, 0.045, wv), 0.25, 0.04, C["pave3"])
    # 공터 포장 무늬는 선 대신 땅 색(4.8 m 큰 네모마다 아주 조금 다른 색)으로 — 멀리서 가물거리지 않게


def round_planter(m, u, w, rng, r=0.85):
    m.cyl((u, w), r, r, 0.0, 0.45, C["planter"], seg=16, top=C["soil"])
    m.cyl((u, w), r + 0.06, r + 0.06, 0.4, 0.5, C["planter2"], seg=16, cap=False)
    m.cyl((u, w), r - 0.05, r - 0.05, 0.42, 0.47, C["soil"], seg=16)
    m.cyl((u, w), 0.08, 0.06, 0.45, 1.1, H("#6b4f37"), seg=6)
    blob(m, u, 1.6, w, 0.62, tone(C["leaf"], int(u * 10), 0.06)); blob(m, u, 2.25, w, 0.45, tone(C["leaf2"], int(w * 10), 0.06))


def box_planter(m, u, w, rng):
    m.box((u, 0, w), (1.0, 0.55, 1.0), C["box"], top=C["soil"]); m.box((u, 0.5, w), (1.1, 0.08, 1.1), C["box2"])
    blob(m, u, 0.95, w, 0.45, tone(C["leaf3"], int(u * 7), 0.06))


def twin_lamp(m, u, w):
    """검은 쌍등 가로등: 받침 + 기둥 + 두 팔 + 등 두 개 + 꼭대기 장식."""
    c = C["lamp"]
    m.cyl((u, w), 0.22, 0.18, 0.0, 0.6, c, seg=10); m.cyl((u, w), 0.08, 0.07, 0.6, 4.4, c, seg=8)
    for s in (-1, 1):
        a = V(u, 4.0, w); b = V(u + s * 0.7, 4.25, w)
        m.beam(a, b, 0.06, 0.06, c); m.beam(b, b + V(0, -0.12, 0), 0.05, 0.05, c)
        m.cyl((b[0], w), 0.07, 0.2, 3.75, 3.85, c, seg=8)
        m.cyl((b[0], w), 0.17, 0.17, 3.85, 4.15, C["lampg"], seg=8, cap=False)
        m.cyl((b[0], w), 0.2, 0.05, 4.15, 4.35, c, seg=8)
    m.cyl((u, w), 0.18, 0.18, 4.4, 4.75, C["lampg"], seg=8, cap=False); m.cyl((u, w), 0.22, 0.03, 4.75, 5.05, c, seg=8)


def photo_boards(m, u0, w0, n=5):
    """공터의 옛 사진 안내판 줄 (짙은 갈색 틀 + 그림 대신 밝은 판). 북서 벽과 나란히 서서 공터 쪽(+u)을 봐요."""
    for k in range(n):
        w = w0 - k * 1.55
        for s in (-0.68, 0.68): m.box((u0, 0, w + s), (0.1, 2.5, 0.1), C["board"])
        m.box((u0, 0.35, w), (0.08, 2.0, 1.45), C["board2"])
        for j in range(3): m.box((u0 + 0.05, 0.5 + j * 0.62, w), (0.01, 0.5, 1.15), tone(C["boardf"], k * 3 + j, 0.07))
        m.box((u0, 2.35, w), (0.16, 0.12, 1.55), C["board"])


def shelter(m, u, w):
    """흰 납작 지붕 쉼터(퍼걸러)와 긴 의자."""
    for du in (-2.2, 2.2):
        for dw in (-1.2, 1.2): m.box((u + du, 0, w + dw), (0.16, 2.6, 0.16), C["pergola"])
    m.box((u, 2.6, w), (5.2, 0.14, 3.2), C["pergr"], top=C["pergr"])
    for k in range(7): m.box((u - 2.4 + k * 0.8, 2.48, w), (0.08, 0.12, 2.9), C["pergola"])
    for dw in (-0.7, 0.7):
        m.box((u, 0.0, w + dw), (3.6, 0.45, 0.42), C["bench"], top=tone(C["bench"], 3, 0.1))


def street_props(m, rng):
    # 정면 앞 둥근 돌 화분 둘 + 네모 화분
    round_planter(m, 3.3, HD + VER + 1.7, rng); round_planter(m, 5.4, HD + VER + 1.9, rng, r=0.8)
    box_planter(m, -3.2, HD + VER + 1.1, rng); box_planter(m, -5.0, HD + VER + 1.2, rng)
    # 거리 가운데 둥근 화분 (2019 사진: 길 따라 줄)
    for u in (-17.0, 12.0, 23.0): round_planter(m, u, STREET_W + 0.4, rng, r=0.75)
    # 쌍등 가로등
    for (u, w) in ((-9.6, HD + VER + 1.0), (10.8, HD + 1.0), (21.0, 3.0)): twin_lamp(m, u, w)
    photo_boards(m, HW + 4.2, 3.2)
    shelter(m, HW + 4.6, -8.6)
    for (u, w) in ((-1.7, HD + VER + 0.9), (7.0, HD + VER + 1.6)):                                          # 라바콘 몇 개
        m.cyl((u, w), 0.22, 0.04, 0.0, 0.7, C["cone"], seg=8); m.box((u, 0, w), (0.42, 0.04, 0.42), C["cone"])
    # 공터 둘레 나무 (2019 사진 오른쪽 가로수)
    for (u, w) in ((HW + 12.0, 3.2), (HW + 18.5, -12.0)):
        m.cyl((u, w), 0.16, 0.12, 0.0, 3.6, H("#6b4f37"), seg=7)
        blob(m, u, 4.6, w, 1.7, tone(C["leaf2"], int(u), 0.05)); blob(m, u + 0.8, 4.0, w + 0.5, 1.2, C["leaf"])


# ── 만들기 ───────────────────────────────────────────────────────────────────
def build():
    m = GridMesh(); rng = np.random.default_rng(1888)
    body(m); roof(m); verandah(m)
    black_building(m, rng); ground(m); street_props(m, rng)
    crop = os.environ.get("CROP")
    if crop:
        cu, cw, cr = map(float, crop.split(","))
        P = np.array(m.p, float); I = np.array(m.i).reshape(-1, 3); cen = P[I].mean(1)
        keep = np.hypot(cen[:, 0] - cu, cen[:, 2] - cw) < cr; m.i = I[keep].ravel().tolist()
    P = np.array(m.p, float)
    x = O[0] + P[:, 0] * DR[0] + P[:, 2] * NF[0]; z = O[1] + P[:, 0] * DR[1] + P[:, 2] * NF[1]
    m.p = [np.array([a, b, c]) for a, b, c in zip(x, P[:, 1], z)]
    return m


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "daebul-hotel", "daebul-hotel.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    m = build()
    print("tris", len(m.i) // 3)
    presplit(m)
    print("presplit tris", len(m.i) // 3)
    save_small(m, out, "daebul-hotel")
