"""인천상륙작전기념관(연수구 옥련동, 청량산 중턱, 1984년 9월 15일 개관)을 코드로 만듭니다. (AI 생성 아님, 2026-12-13)

김수근이 설계한 화강석 건물이에요. 생김새 (사진은 모양만 보고 모델에 넣지 않았어요):
  - 가운데 넓은 곧은 계단(중간에 참)을 사이에 두고 거울처럼 마주 선 두 화강석 쐐기 덩어리(왼쪽 영상관, 오른쪽 전시관).
    덩어리는 앞(광장 쪽) 낮은 동과 뒤쪽 높은 동 두 개씩이고, 계단 쪽으로 갈수록 낮아지는 직각삼각형 단면이에요.
    윗부분은 얇은 수평 돌단이 층층이 물러나며(위로 갈수록 단이 얇아져요), 맨 아래 1층 높이는 수직 벽(굵은 돌 줄눈, 처마 띠)이고
    계단 양옆 벽에는 밝은 돌테를 두른 검은 비석(글자 없이), 그 위 벽등, 앞에는 낮은 화단이 있어요.
  - 계단 끝 테라스에 반원형 낮은 부조 벽(앞에 계단 몇 단)과 높이 18 m 자유수호의 탑:
    통짜 화강석 네모 탑신(계단 쪽 앞면에만 빽빽한 청동 돋을새김), 화강석 기단 위 청동 군인상 넷(앞 셋, 뒤 하나 — 차렷 자세).
  - 남서쪽 정문: 길 위를 넓게 가로지르는 화강석 활꼴 아치(속면 돌 격자·홈 띠), 그 너머 계단을 올라 화강석 판석 광장.
    광장 앞 난간벽을 따라 깃대 한 줄(깃발은 단순한 색 면 — 나라 문양 없이), 계단 양옆 얕은 연못.
  - 야외 전시물(박물관 전시품처럼 가만히 놓인 모습): LVT 상륙장갑차(얼룩무늬), 호크 유도탄 발사대, 팔미도 등대 모형(광장),
    M-47 전차(정문 옆 주차장), LCVP 상륙정(남동쪽 잔디 소공원). 둘레에 낮은 줄 울타리와 안내판(글자 없이).
  - 청량산 비탈: 뒤(북동)로 올라가는 얕은 언덕 받침과 우리 소나무(적송)·활엽수. 가장자리는 매끈한 곡선으로 잘라 지도 바탕 높이로 낮추고,
    마지막 약 7 m 는 지도 바탕색(#fff5e7)으로 스며들어요. 돌 색은 사진처럼 따뜻한 중간 회색.

참고 자료 (치수·배치는 어림값):
  - 건물 바닥 모양: OpenStreetMap way 488599868 '전시관', way 488599867 '영상관' (ODbL, tools/ref/landing-memorial-osm.json).
    두 외곽선을 축 방위 57°(남서→북동)로 돌려 보면 각각 앞 동(축 방향 약 9 m × 폭 약 32 m)과 뒤 동(약 13 m × 약 25 m)으로 나뉘어요.
    두 동 사이 틈(약 13 m)의 가운데를 계단 축으로 삼았어요. 축 위 보행로 way 488599869~488599873(정문→계단→광장),
    광장 앞 계단 way 488599871, 테라스 길 way 488599885·488599886, 기념관 POI node 368635620.
  - 생김새: 위키미디어 공용 사진 (모양 참고용으로만 보고, 사진은 모델에 넣지 않았어요)
    "Incheon (14).jpg"(Bryan Dorrough, CC BY 2.0) — LVT 와 쐐기 덩어리의 가로 돌단,
    "Incheon Newcomers Tour (8801829).jpg"(미 육군, 퍼블릭 도메인) — 탑 아래·군인상·반원 부조 벽·앞 계단,
    "인천상륙작전기념관 입구2 2024.jpg", "인천상륙작전기념관 기념물 2024.jpg"(Narubaru7, CC BY-SA 4.0) — 정문 아치, 광장·깃대·호크.
    공식 누리집(landing915.com)의 정면 사진과 시설배치도는 라이선스를 알 수 없어 모양 확인용으로 보기만 했어요.
  - 높이: 자유수호의 탑 18 m(유엔평화기념관 국내기념시설 DB). 쐐기 꼭대기는 광장에서 약 11~14 m(사진 속 1층 벽 높이로 어림).
    M-47 전차 길이 8.5 × 폭 3.51 × 높이 2.95 m, LCVP 길이 12 × 폭 3 m (공식 야외전시장 설명).
좌표는 미터, x = 동쪽, y = 위, z = 남쪽, 원점은 data/world.js 의 center [126.653850, 37.419703] (OSM node 368635620).
경도·위도 → 미터: x = (경도 - 126.653850) × 111320·cos(37.419703°), z = -(위도 - 37.419703) × 110540.
먼저 계단 축에 맞춘 좌표(u = 축 따라 북동쪽 탑 쪽, v = 축의 오른쪽 = 남동쪽, 원점 = 계단 축 위 테라스 앞)로 만든 뒤
마지막에 지도 방향으로 돌려요(축 방위 57°). 그래서 게임에서는 돌리거나 크기를 바꾸지 않고 그대로 놓습니다.
사용: python tools/make_landing_memorial.py assets/landing-memorial/landing-memorial.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, mix, tree, blob, ground, ribbon, smooth_path, _soft, leaf_clump, shade_, _trunk
from figures import standing_person, rod, ellip, sphere, tube, flat

# ── 축과 지도 방향 ─────────────────────────────────────────────
BEARING = math.radians(57.0)                       # 계단 축 방위 (남서 → 북동)
AX = (math.sin(BEARING), -math.cos(BEARING))        # 축 앞(u) 방향의 (x, z)
RX = (math.cos(BEARING), math.sin(BEARING))         # 축 오른쪽(v) 방향의 (x, z)
O = (34.4 - 2.8 * RX[0], -17.2 - 2.8 * RX[1])       # 축 원점: OSM 보행로 꺾임점(테라스 앞)에서 두 동 틈 가운데로 옮긴 자리


def to_world(u, v): return (O[0] + u * AX[0] + v * RX[0], O[1] + u * AX[1] + v * RX[1])


C = {k: hexcol(v) for k, v in dict(
    gran="#aca79e", gran2="#a29d94", gran3="#958f86", tread="#bcb7ad", joint="#76716a", cornice="#c2bdb3", rough="#9e988f",
    pave="#bab5ab", pave2="#aea99f", pave3="#c4bfb5", axis="#a39e95", black="#25282a", frame="#d3cfc6", lamp="#2e3134",
    glass="#5d7d8c", glass2="#4e6c7a", mull="#3a3f42", water="#4a7f9e", soil="#6b5a45", shrub="#4f7a3c", shrub2="#8a4538",
    shrub3="#5f8a44", grass="#7aa653", grass2="#6a9a4b", forest="#5c8a45", forest2="#4f7d3f", pole="#e8e8e4", poleb="#9a9a96",
    bronze="#555b4c", bronze2="#68705d", bronze3="#454b3f", relief="#d4d1c9", relief2="#c5c1b8",
    olive="#5b6340", olive2="#4d5536", olive3="#6b744d", track="#2c2c2a", wheel="#3a3b37", tan="#b79a6a", camo_g="#7d8f5c",
    camo_d="#5d6b44", stripe="#e9e6da", navy="#8a9397", navy2="#737c80", navy3="#5f676a", white="#f4f4ef", white2="#dfe0da",
    hawkblue="#2f6fc0", frame2="#cfd3d4", red="#c4473b", gold="#c9a54a", sign="#24466e", asphalt="#6f7073", line="#ecebe4",
    bench="#9d7a55", bench2="#3b4148", path="#cfc5ae").items()}


def tone(col, seed, k=0.035):
    """돌마다 아주 조금씩 다른 색 (같은 seed 면 같은 색)."""
    t = (math.sin(seed * 12.9898) * 43758.5453) % 1.0
    return mix(col, np.zeros(3) if t < 0.5 else np.ones(3), k * abs(t - 0.5) * 2)


# ── 땅 높이 ────────────────────────────────────────────────────
PLZ = 3.6          # 광장 높이 (정문 길보다)
LAND = 6.8         # 계단 참
TER = 10.4         # 탑 테라스
PLAT = 11.15       # 탑 기단 마당 (부조 벽 안쪽)
GC = (-15.0, 0.0)  # 땅 받침 가운데 (u, v)
GA, GB = 74.0, 72.0


def _smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)


def rho(u, v):
    return ((abs(u - GC[0]) / GA) ** 4 + (abs(v - GC[1]) / GB) ** 4) ** 0.25


def H_raw(u, v):
    T = float(np.interp(u, [-95, -62, -50, -44, -25, -2, 18, 35, 60], [0, 0, 0.8, 2.2, 3.3, 8.8, 10.5, 15.0, 17.5]))
    T += 0.6 * math.sin(u * 0.11 + 0.7) * math.sin(v * 0.09 + 0.3) * _smooth(-30, 10, u)
    T *= 1.0 - (1.0 - _smooth(9.0, 20.0, abs(v))) * (1.0 - _smooth(-46.0, -40.0, u))          # 정문 길은 평평하게
    T *= 1.0 - (1.0 - _smooth(-80.0, -56.0, u)) * _smooth(-14.0, -22.0, v)                    # 왼쪽 앞 주차장(M-47 전차)
    return T * (1.0 - _smooth(0.55, 0.9, rho(u, v)))


def level_cap(u, v):
    """기념관 둘레에서는 땅이 광장·계단·테라스보다 조금 낮게 (돌 벽이 땅을 받쳐요)."""
    if not (-66.0 < u < 20.5 and abs(v) < 52.0): return 1e9
    if u < -53.0: return 0.0
    if abs(v) < 17.0 or u < -24.0:
        return float(np.interp(u, [-53, -44, -24.5, -16, -13, -2.5], [0.0, PLZ, PLZ, LAND, LAND, TER])) - 0.3
    return 1e9


def H(u, v):
    """땅 높이 (u, v). 뒤(북동)로 갈수록 청량산 비탈처럼 올라가고, 가장자리는 지도 바탕(0)으로 내려가요."""
    return min(H_raw(u, v), level_cap(u, v))


# ── 기본 도형 (축 좌표: x = u, z = v) ───────────────────────────
def abox(m, u0, u1, y0, y1, v0, v1, col, top=None):
    m.box(((u0 + u1) / 2, y0, (v0 + v1) / 2), (u1 - u0, y1 - y0, v1 - v0), col, top=top)


def P3(u, y, v): return np.array([u, y, v], float)


def sbox(m, s, u0, u1, y0, y1, a0, a1, col, top=None):
    """오른쪽(s=1) 또는 왼쪽(s=-1) — |v| 범위 a0~a1 로 거울처럼."""
    v0, v1 = sorted((s * a0, s * a1)); abox(m, u0, u1, y0, y1, v0, v1, col, top=top)


def slope_solid(m, u0, u1, ya, yb, v0, v1, h, col, top=None, y_floor=None):
    """u0 → u1 로 윗면이 ya → yb 로 오르는 덩어리 (계단 옆벽). h = 윗면 아래 두께 (y_floor 가 있으면 바닥까지)."""
    lo0 = ya - h if y_floor is None else y_floor; lo1 = yb - h if y_floor is None else y_floor
    A = [P3(u0, lo0, v0), P3(u1, lo1, v0), P3(u1, lo1, v1), P3(u0, lo0, v1)]
    B = [P3(u0, ya, v0), P3(u1, yb, v0), P3(u1, yb, v1), P3(u0, ya, v1)]
    for j in range(4): m.quad(A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j], col)
    m.quad(*B, top or col); m.quad(*A, col)


def slab_sides(m, u0, u1, y0, y1, v0, v1, col):
    """윗면 없는 받침 옆면 넷 (윗면은 paving 이 한 겹으로 깔아요 — 겹친 두 면이 깜빡이지 않게)."""
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for j in range(4):
        (a0, b0), (a1, b1) = c[j], c[(j + 1) % 4]
        m.quad(P3(a0, y0, b0), P3(a1, y0, b1), P3(a1, y1, b1), P3(a0, y1, b0), col)


def paving(m, u0, u1, v0, v1, y, step, colf, jcol=None, jw=0.09):
    """판석 바닥: 칸마다 돌 면 + 오른쪽·아래 줄눈 띠를 같은 높이에 서로 겹치지 않게 깔아요. colf(i, j, u, v) → 색."""
    jcol = mix(C["pave2"], C["joint"], 0.45) if jcol is None else jcol
    us = list(np.arange(u0, u1 - 0.3, step)) + [u1]; vs = list(np.arange(v0, v1 - 0.3, step)) + [v1]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            a0, a1, b0, b1 = us[i], us[i + 1], vs[j], vs[j + 1]
            ja = a1 - jw if i < len(us) - 2 else a1; jb = b1 - jw if j < len(vs) - 2 else b1
            m.quad(P3(a0, y, b0), P3(ja, y, b0), P3(ja, y, jb), P3(a0, y, jb), colf(i, j, (a0 + a1) / 2, (b0 + b1) / 2))
            if ja < a1: m.quad(P3(ja, y, b0), P3(a1, y, b0), P3(a1, y, b1), P3(ja, y, b1), jcol)
            if jb < b1: m.quad(P3(a0, y, jb), P3(ja, y, jb), P3(ja, y, b1), P3(a0, y, b1), jcol)


def joint_u(m, u, y0, y1, v0, v1, col, w=0.05, off=-0.02):
    """u = 일정한 면(앞면 등)에 가로 줄눈: y0 높이의 가는 띠."""
    m.quad(P3(u + off, y0 - w / 2, v0), P3(u + off, y0 - w / 2, v1), P3(u + off, y0 + w / 2, v1), P3(u + off, y0 + w / 2, v0), col)


def joint_v(m, v, y0, u0, u1, col, w=0.05, off=0.02):
    m.quad(P3(u0, y0 - w / 2, v + off), P3(u1, y0 - w / 2, v + off), P3(u1, y0 + w / 2, v + off), P3(u0, y0 + w / 2, v + off), col)


def vjoint_u(m, u, v, y0, y1, col, w=0.045, off=-0.02):
    m.quad(P3(u + off, y0, v - w / 2), P3(u + off, y0, v + w / 2), P3(u + off, y1, v + w / 2), P3(u + off, y1, v - w / 2), col)


# ── 쐐기 덩어리 ────────────────────────────────────────────────
def stepped_wedge(m, s, u0, u1, a_in, a_top, a_out, y_low, y_high, n, seed, sb=0.14, front_face=True):
    """계단 쪽(|v| = a_in)이 가장 높고 바깥(|v| = a_out)으로 갈수록 층층이 낮아지는 직각삼각형 단면 덩어리 (y_low 위에 얹어요).
    n 개의 얇은 수평 돌단이 바깥 끝에서부터 쌓이며 한 단씩 안쪽으로 물러나고(위로 갈수록 단이 얇아져요),
    맨 윗단은 a_in~a_top. 계단 쪽 면은 단마다 sb 만큼 살짝 물러나 계단처럼 꺾여 보여요."""
    rises = np.linspace(1.3, 0.7, n); rises *= (y_high - y_low) / rises.sum()
    y = y_low
    for k in range(n):
        ai = a_in + sb * k; ao = a_out - (a_out - a_top) * k / max(1, n - 1)
        col = tone(C["gran"], seed + k * 7.1, 0.06)
        y1 = y + rises[k]
        sbox(m, s, u0, u1, y, y1, ai, ao, col, top=tone(C["tread"], seed + k, 0.035))
        jc = mix(col, C["joint"], 0.6)
        for uu, off in ((u0, -0.025), (u1, 0.025)):                                    # 단 아래 줄눈 (앞·뒤 면)
            m.quad(P3(uu + off, y - 0.02, s * ai), P3(uu + off, y - 0.02, s * ao), P3(uu + off, y + 0.05, s * ao), P3(uu + off, y + 0.05, s * ai), C["joint"])
        vo = s * (ao + 0.025)                                                           # 바깥 끝 디딤 모서리 그늘 줄
        m.quad(P3(u0, y1 - 0.06, vo), P3(u1, y1 - 0.06, vo), P3(u1, y1 - 0.005, vo), P3(u0, y1 - 0.005, vo), jc)
        vi = s * (ai - 0.025)
        m.quad(P3(u0, y - 0.02, vi), P3(u1, y - 0.02, vi), P3(u1, y + 0.05, vi), P3(u0, y + 0.05, vi), C["joint"])
        if front_face:                                                                  # 앞면 세로 줄눈 (돌 한 장 약 1.7 m, 줄마다 엇갈림)
            L = 1.7; st = ai + (L / 2 if k % 2 else 0.0) + L * 0.6
            for vq in np.arange(st, ao - 0.4, L):
                m.quad(P3(u0 - 0.025, y + 0.04, s * vq - 0.025), P3(u0 - 0.025, y + 0.04, s * vq + 0.025),
                       P3(u0 - 0.025, y1, s * vq + 0.025), P3(u0 - 0.025, y1, s * vq - 0.025), C["joint"])
        y = y1
    return y


def podium_wall(m, s, u0, u1, a_in, a_out, y0, y1, seed):
    """맨 아래 1층 높이 수직 벽: 굵은 돌 줄(약 0.85 m), 엇갈린 세로 줄눈, 위에 튀어나온 처마 띠."""
    sbox(m, s, u0, u1, 0.0, y1, a_in, a_out, C["gran2"], top=C["tread"])
    n = max(1, int(round((y1 - y0) / 0.86))); hs = (y1 - y0) / n
    for k in range(n):
        y = y0 + k * hs
        m.quad(P3(u0 - 0.02, y - 0.025, s * a_in), P3(u0 - 0.02, y - 0.025, s * a_out), P3(u0 - 0.02, y + 0.025, s * a_out), P3(u0 - 0.02, y + 0.025, s * a_in), C["joint"])
        vo = s * (a_out + 0.02)
        m.quad(P3(u0, y - 0.025, vo), P3(u1, y - 0.025, vo), P3(u1, y + 0.025, vo), P3(u0, y + 0.025, vo), C["joint"])
        L = 2.1; st = a_in + (L / 2 if k % 2 else 0.25)
        for vq in np.arange(st, a_out - 0.3, L):
            vjoint_u(m, u0, s * vq, y, y + hs, C["joint"])
    # 처마 띠 (앞으로 살짝 나옴)
    sbox(m, s, u0 - 0.35, u1, y1 - 0.55, y1, a_in - 0.0, a_out + 0.35, C["cornice"], top=C["cornice"])
    m.quad(P3(u0 - 0.37, y1 - 0.58, s * a_in), P3(u0 - 0.37, y1 - 0.58, s * (a_out + 0.35)), P3(u0 - 0.37, y1 - 0.52, s * (a_out + 0.35)), P3(u0 - 0.37, y1 - 0.52, s * a_in), C["joint"])


def plaque(m, s, u, a_mid, y0, w=5.8, h=2.3):
    """밝은 돌테를 두른 검은 비석 (글자 없이) — 벽 앞에 붙여 세워요."""
    sbox(m, s, u - 0.45, u, y0 - 0.45, y0 + h + 0.25, a_mid - w / 2 - 0.3, a_mid + w / 2 + 0.3, C["frame"], top=C["cornice"])
    sbox(m, s, u - 0.5, u - 0.4, y0 - 0.15, y0 + h - 0.05, a_mid - w / 2, a_mid + w / 2, C["black"])
    for q in range(5):                                                         # 새김 글줄 자리 (읽을 수 없는 옅은 줄)
        yy = y0 + h - 0.45 - q * 0.33
        sbox(m, s, u - 0.52, u - 0.5, yy, yy + 0.05, a_mid - w / 2 + 0.35, a_mid + w / 2 - 0.35 - (1.2 if q == 4 else 0), mix(C["black"], C["frame"], 0.22))


def wall_lamp(m, s, u, a, y):
    sbox(m, s, u - 0.25, u, y, y + 0.08, a - 0.08, a + 0.08, C["lamp"])
    m.cyl((u - 0.3, s * a), 0.13, 0.16, y - 0.05, y + 0.3, C["lamp"], seg=8)
    m.cyl((u - 0.3, s * a), 0.1, 0.1, y + 0.3, y + 0.34, hexcol("#f4ecd0"), seg=8)


def window_band(m, s, a_face, u0, u1, y0, y1, n):
    """덩어리 바깥 끝면(|v| = a_face)의 유리창: 짙은 틀 + 유리 + 세로 창살."""
    vv = s * (a_face + 0.04)
    m.quad(P3(u0, y0, vv), P3(u1, y0, vv), P3(u1, y1, vv), P3(u0, y1, vv), C["glass"])
    v2 = s * (a_face + 0.08)
    for k in range(n + 1):
        uu = u0 + (u1 - u0) * k / n
        m.quad(P3(uu - 0.06, y0, v2), P3(uu + 0.06, y0, v2), P3(uu + 0.06, y1, v2), P3(uu - 0.06, y1, v2), C["mull"])
    for yy in (y0, (y0 + y1) / 2 + 0.3, y1):
        m.quad(P3(u0, yy - 0.06, v2), P3(u1, yy - 0.06, v2), P3(u1, yy + 0.06, v2), P3(u0, yy + 0.06, v2), C["mull"])
    sbox(m, s, u0 - 0.2, u1 + 0.2, y1, y1 + 0.18, a_face, a_face + 0.5, C["cornice"])          # 창 위 차양


# 동 치수 (축 좌표, OSM 외곽선 평균, 좌우 대칭)
A_U0, A_U1, A_IN, A_OUT = -24.5, -15.5, 6.6, 44.5        # 앞 동
B_U0, B_U1, B_IN, B_OUT = -15.5, -2.5, 6.0, 33.0         # 뒤 동
POD = PLZ + 5.2                                           # 1층 벽 꼭대기(처마 띠 위)


def memorial_halls(m):
    for s in (-1, 1):
        seed = 3 if s < 0 else 11
        # 뒤 동(영상관·전시관 뒤쪽): 계단 쪽이 가장 높고(광장보다 약 15 m) 바깥으로 층층이 낮아지는 쐐기
        sbox(m, s, B_U0, B_U1, 0.0, TER + 1.0, B_IN, B_OUT, C["gran2"], top=C["tread"])
        for k in range(1, 9):                                                            # 몸통 바깥 끝면 줄눈
            y = PLZ + k * 0.95
            m.quad(P3(B_U0, y - 0.025, s * (B_OUT + 0.02)), P3(B_U1, y - 0.025, s * (B_OUT + 0.02)), P3(B_U1, y + 0.025, s * (B_OUT + 0.02)), P3(B_U0, y + 0.025, s * (B_OUT + 0.02)), C["joint"])
        stepped_wedge(m, s, B_U0, B_U1, B_IN, B_IN + 3.0, B_OUT, TER + 1.0, PLZ + 15.0, 18, seed)
        window_band(m, s, B_OUT, B_U0 + 2.5, B_U1 - 2.5, PLZ + 1.4, PLZ + 3.6, 5)
        # 앞 동(사무실·전시관 앞쪽): 1층 수직 벽(처마 띠) 위에 같은 모양의 낮은 쐐기
        podium_wall(m, s, A_U0, A_U1, A_IN, A_OUT, PLZ, POD, seed)
        stepped_wedge(m, s, A_U0 + 0.25, A_U1, A_IN, A_IN + 3.5, A_OUT - 0.4, POD, PLZ + 11.2, 15, seed + 50)
        window_band(m, s, A_OUT + 0.35, A_U0 + 1.5, A_U1 - 1.5, PLZ + 1.2, PLZ + 3.4, 4)
        # 앞면: 검은 비석 · 벽등 · 작은 창 · 출입문(바깥쪽, 창 띠)
        plaque(m, s, A_U0, 12.6, PLZ + 0.95)
        for a in (10.2, 15.0): wall_lamp(m, s, A_U0, a, PLZ + 3.85)
        sbox(m, s, A_U0 - 0.06, A_U0 + 0.05, PLZ + 1.0, PLZ + 3.0, 7.6, 8.4, C["glass2"])
        sbox(m, s, A_U0 - 0.1, A_U0 + 0.05, PLZ + 0.9, PLZ + 1.0, 7.5, 8.5, C["cornice"])
        a_d = 31.0                                                                       # 출입문 (유리문, 위 차양)
        sbox(m, s, A_U0 - 0.06, A_U0 + 0.05, PLZ, PLZ + 2.7, a_d - 2.2, a_d + 2.2, C["glass2"])
        for k in range(5): sbox(m, s, A_U0 - 0.12, A_U0, PLZ, PLZ + 2.7, a_d - 2.2 + k * 1.1 - 0.05, a_d - 2.2 + k * 1.1 + 0.05, C["mull"])
        sbox(m, s, A_U0 - 1.4, A_U0, PLZ + 2.8, PLZ + 3.05, a_d - 2.8, a_d + 2.8, C["cornice"])
        for a0 in (36.0, 40.0):                                                          # 바깥쪽 창 (사무실·휴게실)
            sbox(m, s, A_U0 - 0.06, A_U0 + 0.05, PLZ + 0.9, PLZ + 3.0, a0, a0 + 3.0, C["glass"])
            for q in range(4): sbox(m, s, A_U0 - 0.1, A_U0, PLZ + 0.9, PLZ + 3.0, a0 + q * 1.0 - 0.05, a0 + q * 1.0 + 0.05, C["mull"])
        # 화단 (비석 앞 낮은 돌테 + 붉은빛·초록 관목)
        sbox(m, s, A_U0 - 1.6, A_U0 - 0.5, PLZ, PLZ + 0.45, 6.8, 24.5, C["gran3"], top=C["soil"])
        rr = np.random.default_rng(seed)
        for k, a in enumerate(np.arange(8.9, 24.0, 3.2)):                                # 화단: 붉은 잎·초록 잎이 이어진 낮은 덤불 띠
            col = tone(C["shrub2"] if k % 2 == 0 else C["shrub"], k + seed, 0.08)
            leaf_clump(m, (A_U0 - 1.05, PLZ + 0.55, s * a), (0.55, 0.38, 1.85), 0.0, col, under=shade_(col, 0.35), seed=seed * 10 + k, n=9, k=5)


# ── 가운데 계단 ────────────────────────────────────────────────
def stair_flight(m, u0, u1, y0, y1, half, n, cheek=True):
    run = (u1 - u0) / n; rise = (y1 - y0) / n
    for k in range(n):
        ua = u0 + k * run; top = y0 + (k + 1) * rise
        abox(m, ua, u1 if k == n - 1 else ua + run + 0.02, 0.0, top, -half, half, C["gran2"], top=tone(C["tread"], k * 3.3, 0.03))
        m.quad(P3(ua - 0.01, top - 0.04, -half), P3(ua - 0.01, top - 0.04, half), P3(ua - 0.01, top, half), P3(ua - 0.01, top, -half), C["gran3"])
    if cheek:
        for s in (-1, 1):
            v0, v1 = sorted((s * half, s * (half + 0.7)))
            slope_solid(m, u0 - 0.3, u1, y0 + 0.75, y1 + 0.75, v0, v1, 0, C["gran"], top=C["cornice"], y_floor=0.0)


def central_stairs(m):
    stair_flight(m, A_U0, -16.0, PLZ, LAND, 4.0, 20)
    abox(m, -16.0, -13.0, 0.0, LAND, -6.0, 6.0, C["gran2"], top=C["pave3"])                  # 참
    for s in (-1, 1):                                                                          # 참 옆 낮은 화단·등
        sbox(m, s, -16.0, -13.0, LAND, LAND + 0.5, 4.3, 6.0, C["gran"], top=C["soil"])
        for u in (-15.4, -14.5, -13.6): blob(m, u, LAND + 0.75, s * 5.1, 0.45, C["shrub"], seg=6)
        m.cyl((-13.4, s * 4.6), 0.07, 0.07, LAND, LAND + 3.2, C["lamp"], seg=6)
        sphere(m, -13.4, LAND + 3.35, s * 4.6, 0.2, hexcol("#f1ead6"), seg=8, rings=5)
    stair_flight(m, -13.0, B_U1, LAND, TER, 4.0, 22)
    for s in (-1, 1):                                                                          # 계단 옆벽과 쐐기 사이: 아래는 낮은 돌, 위 계단 옆은 물길(배치도의 파란 띠)
        sbox(m, s, A_U0, A_U1, 0.0, LAND + 0.9, 4.7, A_IN, C["gran2"], top=C["tread"])
        slope_solid(m, -13.0, B_U1, LAND + 0.2, TER + 0.2, *sorted((s * 4.7, s * B_IN)), 0, C["gran2"], top=C["water"], y_floor=0.0)
        for k in range(6):
            uu = -13.0 + (B_U1 + 13.0) * (k + 0.5) / 6; yy = LAND + 0.2 + (TER - LAND) * (k + 0.5) / 6
            sbox(m, s, uu - 0.06, uu + 0.06, yy - 0.05, yy + 0.12, 4.75, B_IN - 0.05, hexcol("#e8f2f4"))


# ── 테라스 · 부조 벽 · 자유수호의 탑 ────────────────────────────
TOWER = (8.0, 0.0)
WALL_C, WALL_R = (2.5, 0.0), 10.6


def soldier(m, x, y, z, yaw, k=1.0, rifle=0, col=None):
    """청동 군인상 (차렷·총을 세워 든 자세). (x, y, z) = 발 가운데, k = 크기(1 = 키 2.4 m)."""
    col = C["bronze"] if col is None else col; hi = C["bronze2"]
    c, s_ = math.cos(yaw), math.sin(yaw)
    def P(f, h, sd): return np.array([x + (f * c + sd * s_) * k, y + h * k, z + (-f * s_ + sd * c) * k])
    for sd in (-0.13, 0.13):                                                                     # 다리·군화
        rod(m, P(0, 1.25, sd), P(0.02, 0.6, sd * 1.05), 0.12 * k, 0.1 * k, col, seg=6)
        rod(m, P(0.02, 0.6, sd * 1.05), P(0.0, 0.12, sd * 1.1), 0.1 * k, 0.085 * k, col, seg=6)
        ellip(m, P(0.06, 0.07, sd * 1.1), 0.17 * k, 0.08 * k, 0.08 * k, yaw, C["bronze3"], seg=8, rings=4)
    ellip(m, P(0, 1.35, 0), 0.2 * k, 0.22 * k, 0.26 * k, yaw, col, seg=8, rings=5)              # 엉덩이·허리
    ellip(m, P(0.01, 1.68, 0), 0.2 * k, 0.33 * k, 0.29 * k, yaw, hi, seg=8, rings=5)            # 가슴(배낭 끈)
    ellip(m, P(-0.2, 1.72, 0), 0.1 * k, 0.22 * k, 0.2 * k, yaw, C["bronze3"], seg=8, rings=5)    # 등짐
    rod(m, P(0, 1.98, 0), P(0, 2.08, 0), 0.07 * k, 0.07 * k, col, seg=6)                        # 목
    sphere(m, *P(0.02, 2.17, 0), 0.12 * k, col, seg=8, rings=5)                                  # 머리
    ellip(m, P(0.0, 2.24, 0), 0.19 * k, 0.11 * k, 0.18 * k, yaw, hi, seg=8, rings=4)            # 철모
    ellip(m, P(0.0, 2.18, 0), 0.21 * k, 0.025 * k, 0.2 * k, yaw, col, seg=8, rings=3)           # 철모 테
    for sd in (-1, 1):                                                                             # 팔
        sh = P(0, 1.9, sd * 0.3)
        if rifle and sd == 1:
            el, ha = P(0.12, 1.55, sd * 0.33), P(0.22, 1.62, sd * 0.12)
        else:
            el, ha = P(0.02, 1.52, sd * 0.34), P(0.08, 1.18, sd * 0.32)
        rod(m, sh, el, 0.075 * k, 0.065 * k, col, seg=5); rod(m, el, ha, 0.065 * k, 0.055 * k, col, seg=5)
        sphere(m, *ha, 0.06 * k, col, seg=6, rings=4)
    if rifle:                                                                                       # 가슴 앞에 비스듬히 세워 든 소총
        m.beam(P(0.25, 1.0, 0.25), P(0.25, 2.2, -0.05), 0.07 * k, 0.09 * k, C["bronze3"])
    else:                                                                                           # 발 옆에 세운 소총
        m.beam(P(0.12, 0.1, 0.42), P(0.1, 1.35, 0.4), 0.06 * k, 0.08 * k, C["bronze3"])


def tower_area(m):
    # 테라스 (판석 무늬)
    slab_sides(m, B_U1, 20.0, 0.0, TER, -16.0, 16.0, C["gran2"])
    paving(m, B_U1, 20.0, -16.0, 16.0, TER, 2.5, lambda i, j, u, v: tone(C["pave"] if (i + j) % 2 else C["pave2"], i * 7 + j, 0.04))
    # 기단 마당: 반원(뒤) + 앞 계단 4단
    for k in range(4):
        abox(m, WALL_C[0] - 1.6 + 0.4 * k, WALL_C[0] + 0.02, 0.0, TER + 0.15 * (k + 1), -WALL_R, WALL_R, C["gran2"], top=tone(C["tread"], k, 0.03))
    ring = [(WALL_C[0] + WALL_R * math.cos(t), WALL_R * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 33)]
    m.prism(ring, 0.0, PLAT, C["gran2"], top=C["pave3"])
    # 반원 부조 벽 (높이 2.4 m, 안쪽 면에 사람·배 모양의 낮은 부조)
    th = np.linspace(-math.pi / 2 - 0.08, math.pi / 2 + 0.08, 41)
    rng = np.random.default_rng(15)
    for t0, t1 in zip(th[:-1], th[1:]):
        for r0, r1, y0, y1, col in ((WALL_R - 0.6, WALL_R, PLAT, PLAT + 2.4, C["relief2"]), (WALL_R - 0.7, WALL_R + 0.1, PLAT + 2.4, PLAT + 2.6, C["cornice"])):
            q = [P3(WALL_C[0] + r * math.cos(t), y, r * math.sin(t)) for r, t, y in ((r0, t0, y0), (r0, t1, y0), (r0, t1, y1), (r0, t0, y1))]
            m.quad(*q, col)
            q = [P3(WALL_C[0] + r1 * math.cos(t), y, r1 * math.sin(t)) for t, y in ((t0, y0), (t1, y0), (t1, y1), (t0, y1))]
            m.quad(*q, col)
            m.quad(P3(WALL_C[0] + r0 * math.cos(t0), y1, r0 * math.sin(t0)), P3(WALL_C[0] + r0 * math.cos(t1), y1, r0 * math.sin(t1)),
                   P3(WALL_C[0] + r1 * math.cos(t1), y1, r1 * math.sin(t1)), P3(WALL_C[0] + r1 * math.cos(t0), y1, r1 * math.sin(t0)), col)
        tm = (t0 + t1) / 2                                                                         # 부조: 벽 높이만 한 사람들(군인·피란민)의 낮은 돋을새김
        if abs(tm) > 0.3:
            r = WALL_R - 0.64; nrm_ = np.array([-math.cos(tm), 0, -math.sin(tm)]); tg = np.array([-math.sin(tm), 0, math.cos(tm)])
            c = P3(WALL_C[0] + r * math.cos(tm), PLAT + 0.15, r * math.sin(tm))
            hh = rng.uniform(1.45, 1.85); lean = rng.uniform(-0.25, 0.25)
            col = C["relief"] if rng.random() < 0.6 else mix(C["relief"], C["joint"], 0.25)
            m.beam(c + tg * 0.0 + [0, 0.0, 0], c + tg * lean + [0, hh, 0], 0.42, 0.14, col)                       # 몸
            m.box(tuple(c + tg * lean * 1.1 + [0, hh, 0]), (0.2, 0.3, 0.26), col, yaw=-tm)                         # 머리
            m.beam(c + tg * lean * 0.8 + [0, hh * 0.8, 0], c + tg * (lean + rng.choice([-0.5, 0.5])) + [0, hh * rng.uniform(0.55, 1.05), 0], 0.12, 0.1, col)   # 팔
    for e in (-1, 1):                                                                              # 벽 끝 기둥
        t = e * (math.pi / 2 + 0.08); c = (WALL_C[0] + (WALL_R - 0.3) * math.cos(t), (WALL_R - 0.3) * math.sin(t))
        abox(m, c[0] - 0.5, c[0] + 0.5, PLAT, PLAT + 2.9, c[1] - 0.5, c[1] + 0.5, C["gran"], top=C["cornice"])
    # 탑 기단 (화강석 두 단) 과 청동 군인상
    tu, tv = TOWER
    abox(m, tu - 2.9, tu + 2.6, PLAT, PLAT + 0.35, tv - 3.0, tv + 3.0, C["gran3"], top=C["tread"])
    abox(m, tu - 2.5, tu + 2.3, PLAT + 0.35, PLAT + 1.6, tv - 2.6, tv + 2.6, C["gran"], top=C["tread"])
    abox(m, tu - 2.56, tu - 2.5, PLAT + 0.6, PLAT + 1.35, tv - 1.6, tv + 1.6, mix(C["gran"], C["joint"], 0.3))     # 이름판 자리(글자 없이)
    yb = PLAT + 1.6
    for sv, rf, du in ((-1.35, 0, -1.2), (0.0, 1, -1.6), (1.35, 0, -1.2)):
        soldier(m, tu + du, yb, tv + sv, math.pi, k=1.25, rifle=rf)
    soldier(m, tu - 0.3, yb + 0.25, tv + 0.55, math.pi, k=1.2, rifle=1)
    abox(m, tu - 0.75, tu + 0.15, yb, yb + 0.25, tv + 0.1, tv + 1.0, C["bronze3"])
    # 탑신: 통짜 화강석 네모 기둥, 계단 쪽 앞면에만 청동 부조 (사진: 군인·총·깃발이 위아래로 빽빽이 엉킨 돋을새김, 옆면은 민돌)
    S0 = 0.95; top = PLAT + 18.0; cu = tu + 0.7
    abox(m, cu - S0, cu + S0, yb, top - 0.75, tv - S0, tv + S0, C["gran"], top=C["cornice"])
    fu = cu - S0; y_lo, y_hi, half = yb + 0.9, top - 1.7, 0.72
    m.quad(P3(fu - 0.04, y_lo, tv - half), P3(fu - 0.04, y_lo, tv + half), P3(fu - 0.04, y_hi, tv + half), P3(fu - 0.04, y_hi, tv - half), C["bronze3"])
    rr = np.random.default_rng(77)
    for _ in range(95):                                                                    # 사람·총 모양 돋을새김 (줄 세우지 않고 흩어 겹치게)
        hgt = rr.uniform(0.6, 1.5); y0_ = rr.uniform(y_lo + 0.1, y_hi - hgt - 0.05)
        lean = rr.uniform(-0.35, 0.35); wd = rr.uniform(0.16, 0.34); dep = rr.uniform(0.08, 0.2)
        w0 = rr.uniform(-half + wd / 2 + 0.05 + max(0, -lean), half - wd / 2 - 0.05 - max(0, lean))
        col = tone([C["bronze"], C["bronze2"], C["bronze3"]][rr.integers(3)], int(rr.integers(999)), 0.08)
        m.beam(P3(fu - 0.04 - dep / 2, y0_, tv + w0), P3(fu - 0.04 - dep / 2, y0_ + hgt, tv + w0 + lean), wd, dep, col)
    for e in (-1, 1):                                                                       # 부조 둘레 밝은 돌테 (앞면 양 가장자리)
        m.quad(P3(fu - 0.02, yb + 0.6, tv + e * half), P3(fu - 0.02, yb + 0.6, tv + e * (half + 0.12)), P3(fu - 0.02, top - 1.4, tv + e * (half + 0.12)), P3(fu - 0.02, top - 1.4, tv + e * half), C["cornice"])
    abox(m, cu - S0 - 0.14, cu + S0 + 0.14, top - 0.75, top - 0.4, tv - S0 - 0.14, tv + S0 + 0.14, C["cornice"])
    pts = [(cu - S0, tv - S0), (cu + S0, tv - S0), (cu + S0, tv + S0), (cu - S0, tv + S0)]
    apex = P3(cu, top, tv)
    for a, b in zip(pts, pts[1:] + pts[:1]): m.tri(P3(a[0], top - 0.4, a[1]), P3(b[0], top - 0.4, b[1]), apex, C["gran"])
    # 테라스 가장자리 낮은 담 · 등 · 의자
    for s in (-1, 1):
        sbox(m, s, B_U1, 20.0, TER, TER + 0.6, 15.6, 16.0, C["gran"], top=C["cornice"])
        for u in (0.0, 14.0):
            m.cyl((u, s * 14.5), 0.07, 0.07, TER, TER + 3.4, C["lamp"], seg=6)
            sphere(m, u, TER + 3.55, s * 14.5, 0.2, hexcol("#f1ead6"), seg=8, rings=5)
        for u in (5.0, 10.0):
            sbox(m, s, u - 0.9, u + 0.9, TER + 0.42, TER + 0.5, 13.8, 14.3, C["bench"])
            sbox(m, s, u - 0.8, u + 0.8, TER, TER + 0.42, 13.9, 14.2, C["bench2"])


# ── 광장 · 정문 아치 다리 ───────────────────────────────────────
PL_U0, PL_U1, PL_W = -44.0, A_U0, 50.0
FRONT_U0, FRONT_U1 = -53.0, PL_U0      # 광장 앞 계단
ARCH_U0, ARCH_U1, ARCH_R = -64.0, -58.5, 7.0


def plaza(m, rng):
    slab_sides(m, PL_U0, PL_U1, 0.0, PLZ, -PL_W, PL_W, C["gran2"])
    # 판석: 큰 정사각 돌(2.5 m) 엇갈린 색 + 축을 따라 짙은 띠 (한 겹)
    def pc(i, j, u, v):
        if abs(v) < 4.5: return tone(C["axis"], i * 5 + j, 0.04)
        return tone([C["pave"], C["pave2"], C["pave3"]][(i * 3 + j * 2) % 3], i * 13 + j, 0.05)
    paving(m, PL_U0, PL_U1, -PL_W, PL_W, PLZ, 2.5, pc)
    # 앞 난간벽(광장 앞 가장자리) + 옆 난간벽
    for s in (-1, 1):
        sbox(m, s, PL_U0, PL_U0 + 0.6, PLZ, PLZ + 1.0, 6.3, PL_W, C["gran"], top=C["cornice"])
        sbox(m, s, PL_U0 + 0.6, PL_U0 + 0.64, PLZ + 0.25, PLZ + 0.85, 16.0, 44.0, C["sign"])                # 난간벽 안쪽 사진 띠(그림 없이)
        sbox(m, s, PL_U0, PL_U1, PLZ, PLZ + 1.0, PL_W - 0.6, PL_W, C["gran"], top=C["cornice"])
        # 앞 축대(정문 쪽에서 보이는 광장 앞 벽): 돌 줄눈
        for y in np.arange(0.6, PLZ, 0.6):
            m.quad(P3(PL_U0 - 0.02, y - 0.02, s * 6.3), P3(PL_U0 - 0.02, y - 0.02, s * PL_W), P3(PL_U0 - 0.02, y + 0.02, s * PL_W), P3(PL_U0 - 0.02, y + 0.02, s * 6.3), C["joint"])
        # 계단 양옆 얕은 연못 (돌테 + 물)
        pu0, pu1, pa0, pa1, rw = PL_U0 + 0.6, -36.5, 6.3, 15.5, 0.4                       # 돌테 네 변 + 안쪽에 낮게 고인 물
        sbox(m, s, pu0, pu1, PLZ, PLZ + 0.55, pa0, pa0 + rw, C["gran"], top=C["cornice"])
        sbox(m, s, pu0, pu1, PLZ, PLZ + 0.55, pa1 - rw, pa1, C["gran"], top=C["cornice"])
        sbox(m, s, pu0, pu0 + rw, PLZ, PLZ + 0.55, pa0 + rw, pa1 - rw, C["gran"], top=C["cornice"])
        sbox(m, s, pu1 - rw, pu1, PLZ, PLZ + 0.55, pa0 + rw, pa1 - rw, C["gran"], top=C["cornice"])
        a, b = sorted((s * (pa0 + rw), s * (pa1 - rw))); wy = PLZ + 0.28
        m.quad(P3(pu0 + rw, wy, a), P3(pu1 - rw, wy, a), P3(pu1 - rw, wy, b), P3(pu0 + rw, wy, b), C["water"])
        for k in range(3): m.cyl((-40.3, s * (8.5 + k * 2.5)), 0.12, 0.05, wy, PLZ + 1.1, hexcol("#dfeef4"), seg=6)
    # 깃대 한 줄 (앞 난간벽 안쪽, 단순한 색 면 깃발)
    PAL = [["#d23b33", "#f4f1e8", "#2f5aa8"], ["#2e8b57", "#f4f1e8", "#d23b33"], ["#f2c230", "#2f5aa8"], ["#1f3f7a", "#f4f1e8"],
           ["#d23b33", "#f2c230"], ["#3b8fd1", "#f4f1e8", "#3b8fd1"], ["#f4f1e8", "#d23b33"], ["#2e8b57", "#f2c230", "#d23b33"],
           ["#7a2e3a", "#f4f1e8"], ["#f28c28", "#f4f1e8", "#2e8b57"], ["#2f5aa8", "#f2c230", "#2f5aa8"], ["#111111", "#f2c230", "#d23b33"]]
    k = 0
    for s in (-1, 1):
        for a in np.arange(17.0, 47.0, 2.4):
            u = PL_U0 + 1.3; v = s * a
            abox(m, u - 0.3, u + 0.3, PLZ, PLZ + 0.25, v - 0.3, v + 0.3, C["gran3"])
            m.cyl((u, v), 0.07, 0.045, PLZ, PLZ + 9.0, C["pole"], seg=6)
            m.cyl((u, v), 0.09, 0.02, PLZ + 9.0, PLZ + 9.15, C["gold"], seg=5)
            cols = [hexcol(c) for c in PAL[k % len(PAL)]]; k += 1
            vert = (k % 3 != 0); fw, fh = 1.9, 1.25; y1 = PLZ + 8.85
            for q, col in enumerate(cols):                                                            # 깃발: 바람에 살짝 휜 두 칸
                f0, f1 = (q / len(cols), (q + 1) / len(cols)) if vert else (0.0, 1.0)
                h0, h1 = (0.0, 1.0) if vert else (q / len(cols), (q + 1) / len(cols))
                def FP(f, h): return P3(u + 0.08 + f * fw, y1 - h * fh, v + 0.22 * math.sin(f * 2.6) * (1 if s > 0 else -1))
                fm = (f0 + f1) / 2
                m.quad(FP(f0, h0), FP(fm, h0), FP(fm, h1), FP(f0, h1), col)
                m.quad(FP(fm, h0), FP(f1, h0), FP(f1, h1), FP(fm, h1), col)
    # 광장 가로등 · 의자
    for s in (-1, 1):
        for u in (-40.0, -29.0):
            m.cyl((u, s * 5.8), 0.08, 0.07, PLZ, PLZ + 4.2, C["lamp"], seg=6)
            m.beam(P3(u, PLZ + 4.1, s * 5.8), P3(u, PLZ + 4.1, s * 5.0), 0.06, 0.06, C["lamp"])
            m.box((u, PLZ + 3.85, s * 5.0), (0.5, 0.25, 0.3), hexcol("#f1ead6"))
        for u in (-34.0, -28.0):
            sbox(m, s, u - 1.0, u + 1.0, PLZ + 0.42, PLZ + 0.5, 47.6, 48.2, C["bench"])
            sbox(m, s, u - 0.9, u + 0.9, PLZ, PLZ + 0.42, 47.7, 48.1, C["bench2"])


def front_steps(m):
    stair_flight(m, FRONT_U0, FRONT_U1, 0.05, PLZ, 6.0, 22, cheek=False)
    for s in (-1, 1):
        slope_solid(m, FRONT_U0 - 0.3, FRONT_U1, 0.9, PLZ + 1.0, *sorted((s * 6.0, s * 6.6)), 0, C["gran"], top=C["cornice"], y_floor=0.0)


def arch_bridge(m):
    """정문: 길 위를 넓게 가로지르는 화강석 활꼴 아치 (사진 "입구2": 낮고 넓은 아치, 속면은 큰 돌 격자, 속면 가장자리에 홈 띠).
    등(위쪽 면)도 아치를 따라 둥글게 휘어 위에서 내려다봐도 아치로 읽히고, 두 발은 낮은 받침돌에 내려앉아요."""
    S, RISE, Y0, T = 12.5, 7.4, 0.9, 1.3
    R = (S * S + RISE * RISE) / (2 * RISE); yc = Y0 + RISE - R; th0 = math.asin(S / R)
    n = 26; ths = np.linspace(-th0, th0, n + 1)
    def Pt(t, r, u): return P3(u, yc + r * math.cos(t), r * math.sin(t))
    us = np.linspace(ARCH_U0, ARCH_U1, 4)
    for k in range(n):
        t0, t1 = ths[k], ths[k + 1]
        for u_face, off in ((ARCH_U0, -0.03), (ARCH_U1, 0.03)):                   # 앞·뒤 면: 고리돌 (돌마다 조금 다른 색) + 방사 줄눈
            m.quad(Pt(t0, R, u_face), Pt(t1, R, u_face), Pt(t1, R + T, u_face), Pt(t0, R + T, u_face), tone(C["gran"], k * 5 + (u_face > -60), 0.07))
            a, b = Pt(t0, R, u_face + off), Pt(t0, R + T, u_face + off); dj = b - a
            nn = np.array([0, -dj[2], dj[1]]); nn = nn / (np.linalg.norm(nn) + 1e-9) * 0.035
            if k: m.quad(a - nn, b - nn, b + nn, a + nn, C["joint"])
        for q in range(3):                                                         # 속면: 큰 돌 격자
            col = tone(C["gran2"], k * 3 + q, 0.07)
            m.quad(Pt(t0, R, us[q]), Pt(t0, R, us[q + 1]), Pt(t1, R, us[q + 1]), Pt(t1, R, us[q]), col)
        for ue in (ARCH_U0 + 0.35, ARCH_U1 - 0.35):                                 # 속면 가장자리 홈 띠
            m.quad(Pt(t0, R - 0.02, ue - 0.07), Pt(t0, R - 0.02, ue + 0.07), Pt(t1, R - 0.02, ue + 0.07), Pt(t1, R - 0.02, ue - 0.07), C["joint"])
        col = tone(C["cornice"], k * 7, 0.05) if k % 2 else tone(C["gran"], k * 7, 0.05)  # 등: 아치 따라 휜 돌 띠 (위에서 보이는 면)
        m.quad(Pt(t0, R + T, ARCH_U0), Pt(t0, R + T, ARCH_U1), Pt(t1, R + T, ARCH_U1), Pt(t1, R + T, ARCH_U0), col)
    for e in (-1, 1):                                                              # 두 발: 받침돌 + 갓돌
        t = e * th0; vi = R * math.sin(t); vo = (R + T) * math.sin(t); yo = yc + (R + T) * math.cos(t)
        v0, v1 = sorted((vi - e * 0.4, vo + e * 1.6))
        abox(m, ARCH_U0 - 0.5, ARCH_U1 + 0.5, 0.0, yo + 0.35, v0, v1, C["gran2"], top=C["cornice"])
        for y in np.arange(0.55, yo + 0.3, 0.55):
            for uf, of in ((ARCH_U0 - 0.5, -0.02), (ARCH_U1 + 0.5, 0.02)):
                m.quad(P3(uf + of, y - 0.025, v0), P3(uf + of, y - 0.025, v1), P3(uf + of, y + 0.025, v1), P3(uf + of, y + 0.025, v0), C["joint"])
        for uu in (ARCH_U0 - 2.2, ARCH_U1 + 2.2):                                     # 아치 발치 낮은 화단
            abox(m, uu - 1.0, uu + 1.0, 0.0, 0.45, v0, v1, C["gran3"], top=C["soil"])
            for vv in np.linspace(v0 + 0.6, v1 - 0.6, 3):
                leaf_clump(m, (uu, 0.75, vv), (0.75, 0.42, 0.7), vv, C["shrub3"], seed=int(abs(uu * 31 + vv * 7)), n=8, k=5)
    # 아치 밑 · 정문 길 판석 (한 겹)
    slab_sides(m, -88.0, FRONT_U0 + 0.1, -0.2, 0.06, -7.0, 7.0, C["pave2"])
    paving(m, -88.0, FRONT_U0 + 0.1, -7.0, 7.0, 0.06, 2.0, lambda i, j, u, v: tone(C["pave"] if (i + j) % 2 else C["pave3"], i * 9 + j, 0.05))


# ── 야외 전시물 (축 좌표로 만든 작은 모형을 놓기) ─────────────────
def place(m, sub, u, y, v, yaw):
    c, s_ = math.cos(yaw), math.sin(yaw); n = len(m.p)
    for p in sub.p:
        x, yy, z = p; m.p.append(np.array([u + x * c + z * s_, y + yy, v - x * s_ + z * c]))
    m.c += sub.c; m.i += [i + n for i in sub.i]


def sliced_side(m, xs, ytop, ybot, z, colf, flip=False):
    for k in range(len(xs) - 1):
        x0, x1 = xs[k], xs[k + 1]
        q = [P3(x0, ybot(x0), z), P3(x1, ybot(x1), z), P3(x1, ytop(x1), z), P3(x0, ytop(x0), z)]
        m.quad(*(q[::-1] if flip else q), colf((x0 + x1) / 2))


def lvt():
    """LVT 상륙장갑차: 뾰족한 뱃머리, 양옆 궤도(옆판이 위를 덮음), 얼룩무늬(갈색·풀색·짙은 풀색, 흰 테두리)."""
    m = Mesh(); L0, L1, W = -3.9, 4.3, 1.62
    def camo(x, y=1.5):
        t = ((x + (y - 1.5) * 0.9) * 0.62 + 0.3) % 3.0                                  # 비스듬한 얼룩 띠 (사진처럼 흰 테두리)
        if 0.0 <= t % 1.0 < 0.09: return C["stripe"]
        return [C["tan"], C["camo_g"], C["camo_d"]][int(t)]
    ytop = lambda x: 2.35 if x < 2.6 else 2.35 - (x - 2.6) * 0.25
    ybot = lambda x: 0.75 if x < 2.2 else 0.75 + (x - 2.2) * 0.55
    xs = np.linspace(L0, L1, 34)
    for z in (-W, W):
        for k in range(len(xs) - 1):
            x0, x1 = xs[k], xs[k + 1]
            for f0, f1 in ((0.0, 0.34), (0.34, 0.67), (0.67, 1.0)):
                y00, y01 = ybot(x0) + (ytop(x0) - ybot(x0)) * f0, ybot(x1) + (ytop(x1) - ybot(x1)) * f0
                y10, y11 = ybot(x0) + (ytop(x0) - ybot(x0)) * f1, ybot(x1) + (ytop(x1) - ybot(x1)) * f1
                q = [P3(x0, y00, z), P3(x1, y01, z), P3(x1, y11, z), P3(x0, y10, z)]
                m.quad(*(q[::-1] if z < 0 else q), camo((x0 + x1) / 2, (y00 + y11) / 2))
    for k in range(len(xs) - 1):                                                       # 윗면·밑면
        x0, x1 = xs[k], xs[k + 1]
        m.quad(P3(x0, ytop(x0), -W), P3(x1, ytop(x1), -W), P3(x1, ytop(x1), W), P3(x0, ytop(x0), W), camo((x0 + x1) / 2 + 0.7))
        m.quad(P3(x0, ybot(x0), -W), P3(x1, ybot(x1), -W), P3(x1, ybot(x1), W), P3(x0, ybot(x0), W), C["camo_d"])
    m.quad(P3(L0, ybot(L0), -W), P3(L0, ybot(L0), W), P3(L0, ytop(L0), W), P3(L0, ytop(L0), -W), C["camo_g"])
    m.quad(P3(L1, ybot(L1), -W), P3(L1, ybot(L1), W), P3(L1, ytop(L1), W), P3(L1, ytop(L1), -W), C["tan"])
    # 윗몸(운전석·화물칸) + 작은 포탑, 환기창
    m.box((-0.6, 2.35, 0.0), (5.6, 0.55, 2.6), C["camo_g"], top=C["tan"])
    m.box((2.2, 2.35, 0.0), (1.0, 0.4, 2.4), C["camo_d"])
    m.box((-2.6, 2.9, 0.0), (1.4, 0.12, 2.2), C["olive2"])
    for k in range(5): m.box((-3.2 + k * 0.28, 2.91, 0.0), (0.1, 0.1, 2.0), C["track"])
    m.cyl((0.6, -0.6), 0.55, 0.5, 2.9, 3.3, C["tan"], seg=12)
    m.beam(P3(0.9, 3.15, -0.6), P3(1.9, 3.45, -0.6), 0.09, 0.09, C["track"])
    m.box((2.6, 2.2, 1.0), (0.4, 0.4, 0.3), C["camo_d"])
    # 궤도 (옆판 아래로 보이는 고리 + 앞쪽 큰 바퀴)
    for z in (-W - 0.25, W + 0.25):
        m.box((0.0, 0.0, z), (7.2, 0.9, 0.5), C["track"])
        for x in np.arange(-3.5, 3.6, 0.32): m.box((x, -0.01, z), (0.12, 0.92, 0.56), hexcol("#1f1f1d"))
        m.beam(P3(3.6, 0.45, z), P3(4.3, 1.5, z), 0.5, 0.55, C["track"])
        sb = P3(3.9, 1.05, z + (0.28 if z > 0 else -0.28)); dz = np.array([0, 0, 0.1])
        tube(m, [sb - dz, sb + dz], [0.45, 0.45], C["wheel"], n=10)
    # 받침 돌판
    m.box((0.2, -0.2, 0.0), (9.0, 0.2, 4.6), C["gran3"], top=C["gran"])
    m.p = [np.asarray(p_, float) + np.array([0, 0.2, 0]) for p_ in m.p]
    return m


def m47():
    """M-47 전차: 비스듬한 앞판, 양옆 궤도와 바퀴 6쌍, 둥근 포탑과 긴 포신(박물관 전시처럼 앞을 보고 가만히)."""
    m = Mesh(); W = 1.25
    def ytop(x): return 1.85 if x < 2.0 else 1.85 - (x - 2.0) * 0.55
    def ybot(x): return 0.55 if x < 2.6 else 0.55 + (x - 2.6) * 0.6
    xs = np.linspace(-3.2, 3.4, 12)
    for z in (-W, W): sliced_side(m, xs, ytop, ybot, z, lambda x: C["olive"], flip=z < 0)
    for k in range(len(xs) - 1):
        x0, x1 = xs[k], xs[k + 1]
        m.quad(P3(x0, ytop(x0), -W), P3(x1, ytop(x1), -W), P3(x1, ytop(x1), W), P3(x0, ytop(x0), W), C["olive3"] if x0 > 1.9 else C["olive"])
        m.quad(P3(x0, ybot(x0), -W), P3(x1, ybot(x1), -W), P3(x1, ybot(x1), W), P3(x0, ybot(x0), W), C["olive2"])
    m.quad(P3(-3.2, 0.55, -W), P3(-3.2, 0.55, W), P3(-3.2, 1.85, W), P3(-3.2, 1.85, -W), C["olive2"])
    m.quad(P3(3.4, ybot(3.4), -W), P3(3.4, ybot(3.4), W), P3(3.4, ytop(3.4), W), P3(3.4, ytop(3.4), -W), C["olive2"])
    for z in (-1.52, 1.52):                                                                # 궤도·바퀴·흙받이
        m.box((0.0, 0.0, z), (6.9, 1.05, 0.56), C["track"])
        for x in np.arange(-3.3, 3.35, 0.3): m.box((x, -0.01, z), (0.1, 1.07, 0.6), hexcol("#1f1f1d"))
        for x in np.linspace(-2.5, 2.4, 6):
            zz = z + (0.3 if z > 0 else -0.3)
            c0 = P3(x, 0.42, zz); dz = np.array([0, 0, 0.12 if z > 0 else -0.12])
            tube(m, [c0 - dz, c0 + dz], [0.36, 0.36], C["wheel"], n=10)
        m.box((0.2, 1.05, z), (7.0, 0.08, 0.7), C["olive2"])
    m.box((-2.6, 1.85, 0.0), (1.2, 0.12, 2.2), C["olive2"])                                 # 엔진 덮개
    ellip(m, (0.1, 2.4, 0.0), 1.55, 0.62, 1.35, 0.0, C["olive3"], seg=14, rings=6)          # 둥근 포탑
    m.box((0.1, 1.85, 0.0), (2.9, 0.3, 2.5), C["olive"])
    m.cyl((-0.3, 0.6), 0.32, 0.3, 2.85, 3.1, C["olive2"], seg=10)                           # 지휘관 해치
    m.box((-1.45, 2.05, 0.0), (0.6, 0.55, 2.0), C["olive2"])                                 # 포탑 뒤 바구니
    tube(m, [(1.5, 2.45, 0.0), (3.0, 2.48, 0.0), (4.2, 2.5, 0.0), (4.3, 2.5, 0.0), (5.0, 2.52, 0.0), (6.4, 2.55, 0.0), (6.5, 2.55, 0.0)],
         [0.2, 0.11, 0.1, 0.15, 0.1, 0.1, 0.13], C["olive2"], n=10)                         # 포신 (가운데 불룩한 배기기)
    m.box((0.2, -0.15, 0.0), (8.6, 0.15, 4.2), C["gran3"], top=hexcol("#a9a397"))
    m.p = [np.asarray(p_, float) + np.array([0, 0.15, 0]) for p_ in m.p]
    return m


def lcvp():
    """LCVP 상륙정: 네모난 배 몸통, 앞쪽 내리는 문(앞판), 뒤쪽 조종석, 회색 배 색. 잔디 위 받침대에 올려 둠."""
    m = Mesh(); L0, L1, W = -5.4, 5.4, 1.6
    def ytop(x): return 1.95
    def ybot(x): return 0.55 if -4.0 < x < 4.2 else (0.55 + (x - 4.2) * 0.45 if x >= 4.2 else 0.55 + (-4.0 - x) * 0.3)
    xs = np.linspace(L0, L1, 22)
    for z in (-W, W): sliced_side(m, xs, ytop, ybot, z, lambda x: C["navy"], flip=z < 0)
    for k in range(len(xs) - 1):
        x0, x1 = xs[k], xs[k + 1]
        m.quad(P3(x0, ybot(x0), -W), P3(x1, ybot(x1), -W), P3(x1, ybot(x1), W), P3(x0, ybot(x0), W), C["navy3"])
        m.quad(P3(x0, 1.05, -W + 0.12), P3(x1, 1.05, -W + 0.12), P3(x1, 1.05, W - 0.12), P3(x0, 1.05, W - 0.12), C["navy2"])   # 바닥(안)
    for z in (-W, W):                                                                      # 뱃전 테
        m.box((0.0, 1.95, z), (L1 - L0, 0.12, 0.18), C["navy2"])
    m.quad(P3(L0, ybot(L0), -W), P3(L0, ybot(L0), W), P3(L0, 1.95, W), P3(L0, 1.95, -W), C["navy2"])
    m.box((L1 - 0.05, ybot(L1) - 0.2, 0.0), (0.18, 2.2, 3.25), C["navy2"])                     # 앞 문(경사판)
    for k in range(4): m.box((L1 + 0.05, ybot(L1) + 0.2 + k * 0.45, 0.0), (0.06, 0.1, 3.0), C["navy3"])
    m.box((-4.3, 1.95, 0.0), (1.3, 0.75, 1.8), C["navy2"], top=C["navy3"])                     # 뒤 조종석
    m.box((-3.0, 1.2, -0.9), (0.6, 1.0, 0.6), C["navy3"])                                       # 기관총 자리 (덮개만)
    for x in (-3.0, 0.0, 3.0): m.box((x, 0.0, 0.0), (0.6, 0.62, 2.4), C["bench2"])              # 받침대
    return m


def hawk():
    """호크 유도탄 발사대: 밝은 회색 받침틀 위에 흰 유도탄 셋 (파란 날개)."""
    m = Mesh(); tilt = math.radians(12)
    m.box((0.0, 0.0, 0.0), (2.6, 0.25, 2.2), C["frame2"])
    for x in (-1.0, 1.0):
        for z in (-0.9, 0.9): m.beam(P3(x, 0.25, z), P3(x * 0.5, 1.7, z * 0.4), 0.12, 0.12, C["frame2"])
    m.box((0.0, 1.6, 0.0), (1.4, 0.25, 1.2), C["frame2"])
    for dz, dy in ((-0.62, 2.05), (0.62, 2.05), (0.0, 2.55)):
        a = P3(-2.4, dy - 2.4 * math.sin(tilt), dz); b = P3(2.6, dy + 2.6 * math.sin(tilt), dz)
        d = (b - a) / np.linalg.norm(b - a)
        tube(m, [a, a + d * 4.4, b], [0.18, 0.18, 0.02], C["white"], n=10)
        for side in (-1, 1):                                                                # 큰 삼각 날개 (파랑)
            r0 = a + d * 0.6; r1 = a + d * 2.6
            m.tri(r0, r1, r0 + d * 0.1 + np.array([0, 0, side * 0.62]), C["hawkblue"])
            m.tri(r0, r1, r0 + d * 0.1 + np.array([0, side * 0.62, 0]), C["hawkblue"])
    return m


def palmido_model():
    """팔미도 등대 모형(광장): 둥근 돌 받침 + 흰 팔각 탑 + 등롱(유리) + 빨간 지붕."""
    m = Mesh()
    m.cyl((0, 0), 2.0, 2.0, 0.0, 0.35, C["gran3"], seg=20, top=C["gran"])
    m.cyl((0, 0), 1.0, 1.0, 0.35, 0.8, C["gran2"], seg=8)
    m.cyl((0, 0), 0.75, 0.6, 0.8, 4.2, C["white"], seg=8)
    m.cyl((0, 0), 0.95, 0.95, 4.2, 4.38, C["white2"], seg=16)
    for k in range(10):
        a = k / 10 * 2 * math.pi; m.beam(P3(0.9 * math.cos(a), 4.38, 0.9 * math.sin(a)), P3(0.9 * math.cos(a), 4.8, 0.9 * math.sin(a)), 0.04, 0.04, C["mull"])
    m.cyl((0, 0), 0.9, 0.9, 4.78, 4.82, C["mull"], seg=16, cap=False)
    m.cyl((0, 0), 0.5, 0.5, 4.38, 5.2, C["glass"], seg=8)
    m.cyl((0, 0), 0.62, 0.1, 5.2, 5.75, C["red"], seg=10); m.cyl((0, 0), 0.05, 0.02, 5.75, 6.0, C["mull"], seg=5)
    m.box((0.0, 0.8, 0.62), (0.4, 0.9, 0.06), C["mull"])
    for y in (1.9, 3.1): m.box((0.0, y, 0.68), (0.25, 0.4, 0.05), C["glass2"])
    return m


def rope_fence(m, cu, cv, hu, hv, y):
    """전시물 둘레 낮은 기둥(금빛 머리) + 줄."""
    pts = [(cu - hu, cv - hv), (cu + hu, cv - hv), (cu + hu, cv + hv), (cu - hu, cv + hv)]
    for (u0, v0), (u1, v1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(round(math.hypot(u1 - u0, v1 - v0) / 2.2)))
        for k in range(n):
            a = P3(u0 + (u1 - u0) * k / n, y, v0 + (v1 - v0) * k / n); b = P3(u0 + (u1 - u0) * (k + 1) / n, y, v0 + (v1 - v0) * (k + 1) / n)
            m.box((a[0], y, a[2]), (0.1, 0.85, 0.1), C["lamp"]); m.box((a[0], y + 0.85, a[2]), (0.15, 0.1, 0.15), C["gold"])
            m.beam(a + [0, 0.7, 0], b + [0, 0.7, 0], 0.03, 0.03, hexcol("#d8d8d2"))


def info_sign(m, u, y, v, yaw):
    c, s_ = math.cos(yaw), math.sin(yaw)
    for d in (-0.45, 0.45): m.cyl((u + d * s_, v + d * c), 0.04, 0.04, y, y + 0.9, C["lamp"], seg=5)
    m.box((u, y + 0.8, v), (0.08, 0.6, 1.1), C["sign"], yaw=yaw)


def exhibits(m):
    place(m, lvt(), -33.5, PLZ, -24.0, -math.pi / 2 + 0.12)
    rope_fence(m, -33.5, -24.0, 3.2, 5.6, PLZ); info_sign(m, -37.8, PLZ, -18.2, 0.0)
    place(m, hawk(), -39.0, PLZ, -38.0, -0.5)
    rope_fence(m, -39.0, -38.0, 3.0, 3.2, PLZ)
    place(m, palmido_model(), -33.0, PLZ, 30.0, 0.0)
    info_sign(m, -36.0, PLZ, 26.5, 0.3)
    # M-47 전차 (정문 왼쪽 주차장 옆 잔디밭) · LCVP (남동쪽 소공원 잔디)
    place(m, m47(), -72.0, 0.0, -33.0, math.radians(200))
    info_sign(m, -67.0, 0.0, -27.5, 0.4)
    gu, gv = -58.0, 50.0
    place(m, lcvp(), gu, H(gu, gv) + 0.05, gv, math.radians(-25))
    info_sign(m, gu - 4.0, H(gu - 4.0, gv - 5.0), gv - 5.0, 0.0)


# ── 땅 · 나무 · 길 · 주차장 ─────────────────────────────────────
MAPBG = hexcol("#fff5e7")      # 게임 지도 바탕색 (make_baedari.py 와 같은 값): 땅 받침 가장자리가 이 색으로 스며들어요
FADE0 = 0.9                    # rho 0.9 → 1.0 (약 7 m) 동안 지도 바탕색으로


def clip_cell(u0, u1, v0, v1, f):
    """네모 칸을 f(u, v) <= 0 인 쪽만 남기고 잘라요 (가장자리가 계단처럼 깨지지 않고 매끈한 곡선이 되게)."""
    cs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; fs = [f(*c) for c in cs]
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


def site(m, rng):
    """땅: 축 좌표 격자(3 m). 광장·테라스·건물 밑은 건너뛰고, 바깥 테두리는 매끈한 곡선으로 잘라요(가장자리 색은 edge_fade)."""
    du = 3.0; us = np.arange(-92.0, 62.0 + du, du); vs = np.arange(-75.0, 75.0 + du, du)
    def hidden(u0, u1, v0, v1):
        inside = lambda a0, a1, b0, b1: u0 >= a0 and u1 <= a1 and v0 >= b0 and v1 <= b1
        return (inside(PL_U0, PL_U1, -PL_W, PL_W) or inside(B_U1, 20.0, -16.0, 16.0) or inside(A_U0, A_U1, -A_OUT, A_OUT)
                or inside(B_U0, B_U1, -B_OUT, B_OUT))
    def gy(u, v):
        y = H(u, v) - 0.04
        if u < FRONT_U0 + 0.5 and abs(v) < 7.5: y = min(y, -0.2)                  # 정문 길 판석 밑
        return y
    def gc(u, v):
        g = _soft(u, v, 1.6)
        base = mix(C["forest2"], C["forest"], g) if u > -4 else mix(C["grass2"], C["grass"], g)
        if abs(v) < 12 and u < -44: base = mix(base, hexcol("#8f9c78"), 0.3)
        return base
    f = lambda u, v: rho(u, v) - 1.0
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            u0, u1, v0, v1 = us[i], us[i + 1], vs[j], vs[j + 1]
            if hidden(u0, u1, v0, v1): continue
            poly = clip_cell(u0, u1, v0, v1, f)
            if len(poly) < 3: continue
            i0 = len(m.p)
            for (u, v) in poly: m.p.append(P3(u, gy(u, v), v)); m.c.append(gc(u, v))
            for k in range(1, len(poly) - 1): m.i += [i0, i0 + k, i0 + k + 1]


def edge_fade(m):
    """땅 높이 가까이 있는 점(땅·길·주차장)은 가장자리 약 7 m 동안 지도 바탕색으로 바꿔, 지도 위에 띠가 남지 않게 해요."""
    for k, p in enumerate(m.p):
        r = rho(p[0], p[2])
        if r < FADE0 or p[1] > H(p[0], p[2]) + 0.8: continue
        m.c[k] = mix(m.c[k], MAPBG, _smooth(FADE0, 1.0, r))


def shift(sub, du, dv):
    for p in sub.p: p[0] += du; p[2] += dv


PINE_LEAF = [hexcol(c) for c in ("#2e5634", "#386340", "#2b4f33", "#41703f")]
BROAD_LEAF = [hexcol(c) for c in ("#4f8a3f", "#5e9649", "#467c3b", "#6a9e50")]


def red_pine(m, x, z, y0, h, rng):
    """우리 소나무(적송): 붉은 줄기가 한쪽으로 비스듬히 굽어 오르고, 위쪽에만 크기가 다른 납작한 잎 뭉치가 불규칙하게 몰린 머리.
    (층층 접시나 원뿔이 아니라, 가지 끝마다 뭉친 구름 같은 잎 덩이)"""
    ang = rng.uniform(0, 2 * math.pi); lean = rng.uniform(0.3, 1.5)
    dx, dz = math.cos(ang) * lean, math.sin(ang) * lean; wob = rng.uniform(0, 6.28)
    def tr(t): return np.array([x + dx * t ** 1.4 + 0.3 * t * math.sin(t * 4 + wob), y0 + h * 0.8 * t, z + dz * t ** 1.4 + 0.2 * t * math.cos(t * 3 + wob)])
    lo, hi = hexcol("#6e5446"), hexcol("#a9583a")
    ts = (0.0, 0.55, 1.0)
    for a, b in zip(ts, ts[1:]):
        _trunk(m, tr(a) - np.array([0, 0.15 if a == 0 else 0, 0]), tr(b), 0.27 * (1 - 0.5 * a), 0.27 * (1 - 0.5 * b), mix(lo, hi, (a + b) / 2), n=6)
    col0 = PINE_LEAF[int(rng.integers(4))]; top = tr(1.0); W = h * 0.3
    nc = int(rng.integers(3, 6))
    for k in range(nc):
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


def broad_tree(m, x, z, y0, h, rng, cols=None):
    """활엽수(느티·벚 등): 줄기 + 두세 갈래 가지 + 크기 다른 잎 덩이 서넛 (가벼운 판)."""
    cols = BROAD_LEAF if cols is None else cols
    fork = np.array([x + rng.uniform(-0.3, 0.3), y0 + h * 0.42, z + rng.uniform(-0.3, 0.3)])
    _trunk(m, (x, y0 - 0.15, z), fork, 0.26, 0.17, hexcol("#6b5442"), n=6)
    ang0 = rng.uniform(0, 6.28)
    for k in range(3 + int(rng.random() < 0.5)):
        a = ang0 + k * 2.1 + rng.uniform(-0.4, 0.4); d = h * rng.uniform(0.12, 0.24)
        c = np.array([fork[0] + math.cos(a) * d, y0 + h * rng.uniform(0.62, 0.8), fork[2] + math.sin(a) * d])
        if k < 3: m.beam(fork, c - np.array([0, 0.6, 0]), 0.14, 0.14, hexcol("#6b5442"))
        r = h * rng.uniform(0.19, 0.25); col = tone(cols[int(rng.integers(len(cols)))], int(rng.integers(999)), 0.08)
        leaf_clump(m, c, (r, r * 0.78, r * rng.uniform(0.85, 1.1)), a, mix(col, [1, 1, 1], 0.05), under=shade_(col, 0.34),
                   seed=int(rng.integers(1 << 30)), n=10, k=6)


def canopy(m, x, z, y0, rng):
    """숲 지붕: 나무 사이를 메우는 짙은 잎 덩이 둘셋 (줄기는 안 보여요)."""
    for k in range(2 + int(rng.random() < 0.5)):
        c = (x + rng.uniform(-2.0, 2.0), y0 + rng.uniform(5.0, 7.5), z + rng.uniform(-2.0, 2.0)); r = rng.uniform(2.0, 3.0)
        col = tone([PINE_LEAF[1], PINE_LEAF[3], BROAD_LEAF[2]][int(rng.integers(3))], int(rng.integers(999)), 0.1)
        leaf_clump(m, c, (r * 1.2, r * 0.6, r), rng.uniform(0, 6.28), col, under=shade_(col, 0.4), seed=int(rng.integers(1 << 30)), n=9, k=5, lump=1.3)


def trees(m, rng):
    def blocked(u, v):
        if PL_U0 - 2 < u < 20.5 and abs(v) < PL_W + 1.5 and u < A_U0 + 0.5: return True         # 광장
        if A_U0 - 1 < u < 20.5 and abs(v) < 17.5: return True                                  # 계단·테라스
        if A_U0 - 1 < u < A_U1 + 1 and abs(v) < A_OUT + 2.5: return True
        if B_U0 - 1 < u < B_U1 + 1 and abs(v) < B_OUT + 2.5: return True
        if u < PL_U0 and abs(v) < 12: return True                                               # 정문 길
        if ARCH_U0 - 5 < u < ARCH_U1 + 5 and abs(v) < 26: return True
        if -82 < u < -60 and -44 < v < -20: return True                                       # 전차 자리
        if math.hypot(u + 58, v - 50) < 9: return True                                         # LCVP 자리
        if math.hypot(u - WALL_C[0], v) < WALL_R + 2.5: return True
        return rho(u, v) > 0.87
    pts = []; tries = 0
    while len(pts) < 42 and tries < 20000:
        tries += 1
        u = rng.uniform(-90, 62); v = rng.uniform(-72, 72)
        if blocked(u, v): continue
        if rng.random() > (1.0 if u > -5 else 0.45): continue
        if any((u - a) ** 2 + (v - b) ** 2 < 4.6 ** 2 for a, b in pts): continue
        pts.append((u, v))
    for u, v in pts:
        # 청량산 비탈은 소나무 숲 (앞쪽 잔디에는 활엽수도 조금)
        if u > -10 or abs(v) > 55 or rng.random() < 0.55: red_pine(m, u, v, H(u, v), rng.uniform(8.0, 11.5), rng)
        else: broad_tree(m, u, v, H(u, v), rng.uniform(6.5, 8.5), rng)
    nb = 0
    for _ in range(600):
        if nb >= 18: break
        u = rng.uniform(-8, 60); v = rng.uniform(-72, 72)
        if blocked(u, v) or rho(u, v) > 0.84 or rng.random() < 0.5: continue
        if any((u - a) ** 2 + (v - b) ** 2 < 3.0 ** 2 for a, b in pts): continue
        pts.append((u, v)); nb += 1; canopy(m, u, v, H(u, v), rng)
    # 낮고 넓은 덤불 (길가·숲 가장자리)
    for _ in range(14):
        u = rng.uniform(-60, 55); v = rng.uniform(-70, 70)
        if blocked(u, v): continue
        col = tone([C["shrub"], C["shrub3"], C["forest"]][int(rng.integers(3))], int(rng.integers(99)), 0.08)
        L = rng.uniform(1.6, 2.6)
        leaf_clump(m, (u, H(u, v) + 0.35, v), (L, 0.62, L * 0.55), rng.uniform(0, 3.14), col, under=shade_(col, 0.35), seed=int(rng.integers(1 << 30)), n=9, k=5)


def paths_and_parking(m):
    # 테라스 옆에서 남동쪽 소공원으로 내려가는 산책길 (OSM way 488599886 쪽)
    pts = smooth_path([(6.0, 16.5), (8.0, 30.0), (-4.0, 44.0), (-22.0, 50.0), (-40.0, 54.0), (-56.0, 58.0), (-70.0, 52.0)], n=40)
    ribbon(m, pts, 2.2, 0.08, C["path"], hfun=H)
    pts = smooth_path([(6.0, -16.5), (10.0, -30.0), (0.0, -44.0), (-14.0, -56.0), (-20.0, -66.0)], n=30)
    ribbon(m, pts, 2.0, 0.08, C["path"], hfun=H)
    # 정문 왼쪽 주차장 (M-47 전차 옆) — 아스팔트 + 흰 줄
    abox(m, -80.0, -62.0, -0.1, 0.05, -42.0, -16.0, C["asphalt"])
    for u in np.arange(-78.5, -64.0, 2.6):
        abox(m, u, u + 0.12, 0.05, 0.08, -42.0, -37.0, C["line"])
    abox(m, -78.0, -66.0, 0.05, 0.1, -38.5, -27.5, hexcol("#9ea08f"))                               # 전차 자리 잔디 대신 자갈 마당


def visitors(m, rng):
    SH = [hexcol(c) for c in ("#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703", "#f4f1de")]
    PT = [hexcol(c) for c in ("#2b2d42", "#3d405b", "#5c4d3c", "#1d3557")]
    spots = [(-36.0, PLZ, -10.0), (5.0, TER, -6.0)]
    for k, (u, y, v) in enumerate(spots):
        yaw = rng.uniform(0, 2 * math.pi) if k % 3 else 0.0
        standing_person(m, u, y, v, yaw, SH[k % len(SH)], PT[k % len(PT)], pose=2 if k % 4 == 1 else 0, style=["short", "long", "pony", "short"][k % 4])


SUN = np.array([-90.0, 130.0, 95.0]) / np.linalg.norm([-90.0, 130.0, 95.0])   # landmarks-3d.js 의 SUN_DIRECTION 과 같은 값


def save_sunward(m, path, name):
    """save_small 로 저장하되, 굽기가 끝난 뒤 삼각형 감은 방향을 해 쪽으로 맞춰요(넓은 광장·지붕의 그림자 빗금 막기).
    make_incheon_station.py 와 같은 방법이에요(glbkit.py 는 고치지 않고 여기서만 잠깐 감싸요)."""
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
    rng = np.random.default_rng(1984)
    m = Mesh()
    site(m, rng)
    memorial_halls(m); central_stairs(m); tower_area(m)
    plaza(m, rng); front_steps(m); arch_bridge(m); exhibits(m)
    paths_and_parking(m); trees(m, rng); visitors(m, rng)
    edge_fade(m)
    # 축 좌표 → 지도 좌표 (x 동, z 남)
    P = np.array(m.p, float); u, v = P[:, 0].copy(), P[:, 2].copy()
    P[:, 0] = O[0] + u * AX[0] + v * RX[0]; P[:, 2] = O[1] + u * AX[1] + v * RX[1]
    people = m.people; m.p = [p for p in P]; m.people = people                             # 사람 기록은 점 번호가 같아서 그대로 둬요
    return m


def debug_part(path, which):
    """확인용: 한 부분만 따로 저장 (예: LM_DEBUG=tower)."""
    m = Mesh(); rng = np.random.default_rng(1)
    if which == "tower": tower_area(m)
    elif which == "front": plaza(m, rng); front_steps(m); arch_bridge(m); exhibits(m); memorial_halls(m)
    elif which == "exh":
        for k, f_ in enumerate((lvt, palmido_model)): place(m, f_(), 0.0, 0.0, k * 7.0, 0.0)
    os.environ["GLB_BAKE"] = "0"; save_small(m, path, "debug")


if __name__ == "__main__":
    if os.environ.get("LM_DEBUG"):
        debug_part(sys.argv[1], os.environ["LM_DEBUG"]); sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "assets", "landing-memorial", "landing-memorial.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    os.environ.setdefault("GLB_BAKE_LMAX", "14")        # 그늘 굽기에서 큰 면을 덜 잘게 나눠 파일을 가볍게
    m = build()
    print("tris", len(m.i) // 3)
    save_sunward(m, out, "landing-memorial")
