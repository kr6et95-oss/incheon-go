"""코드로 만드는 사람·배·분수 모양 도구. (AI 생성 아님, 2026-12-06)

make_central_park.py 가 씁니다. 좌표는 미터, x = 동쪽, y = 위, z = 남쪽.
'앞(u)·옆(v)' 좌표는 yaw 로 돌린 몸 기준입니다: 앞 = +x 를 yaw 만큼 돌린 쪽 (glbkit.Mesh.box 와 같은 방향).
배 모양은 송도 센트럴파크 사진(수상택시·투명 카약·문보트·패밀리보트)을 보고 맞췄어요.
"""
import math
import numpy as np
from glbkit import hexcol, mix, tagged

SKIN = [tagged(hexcol(c), 116) for c in ("#f1c9a5", "#e8b88f", "#d9a27a")]
HAIR = [tagged(hexcol(c), 116) for c in ("#2a221d", "#3d2b20", "#55382a", "#1c1c22")]
EYE = hexcol("#2a2a30")
LIP = hexcol("#c9786a")
SHOE = hexcol("#3a3a40")
HAIR_STYLES = ("short", "short", "long", "pony", "bun")


def _people_mark(kind):
    """사람 그리기에 덧씌워요: 그린 꼭짓점 범위와 옷차림을 m.people 에 적어 둬요(glbkit.split_people 이 떼어 내요).
    자리 표시 점 3개(발 가운데·앞·위)를 삼각형 없이 덧붙여, 뒤에 모형을 옮기거나 돌려도 자리·방향·크기를 다시 읽어요.
    조각상(사람 피부색이 아님)·노 젓는 팔·다리 없는 사람은 굽힌 모양 그대로 둬요. 앞치마·장화·구명조끼는 색을 적어 게임이 같이 입혀요."""
    import inspect, functools
    def deco(fn):
        sig = inspect.signature(fn)
        @functools.wraps(fn)
        def wrap(m, *a, **kw):
            v0 = len(m.p); out = fn(m, *a, **kw)
            rec = getattr(m, "people", None)
            if rec is None: return out
            A = sig.bind(m, *a, **kw); A.apply_defaults(); A = dict(A.arguments)
            skin = SKIN[0] if A.get("skin") is None else A["skin"]
            if not any(np.allclose(skin, q) for q in SKIN): return out
            if kind == "sit" and (A.get("arms") != "lap" or A.get("legs") is not True): return out
            v1 = len(m.p); x, y, z, yaw, k = A["x"], A["y"], A["z"], A["yaw"], A["scale"]
            c, s_ = np.cos(yaw), np.sin(yaw)
            m.p += [np.array([x, y, z], float), np.array([x + 0.25 * k * c, y, z - 0.25 * k * s_], float), np.array([x, y + 0.5 * k, z], float)]
            m.c += [list(SHOE)] * 3
            A["skin"] = skin; A["hair"] = HAIR[0] if A.get("hair") is None else A["hair"]
            rec.append({"kind": kind, "v0": v0, "v1": v1, "a": v1, "attrs": {q: A.get(q) for q in ("shirt", "pants", "hair", "skin", "style", "sleeve", "skirt", "bag", "cap", "pose", "apron", "boots", "vest")}})
            return out
        return wrap
    return deco


def frame(x, z, yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    return lambda u, v: (x + u * c + v * s, z - u * s + v * c)


def sphere(m, x, y, z, r, col, seg=10, rings=6, sy=1.0):
    """고리 여러 개로 만든 둥근 공 (blob 보다 매끈). sy 로 위아래로 늘이거나 줄여요."""
    th = np.linspace(-np.pi / 2, np.pi / 2, rings + 1)
    for k in range(rings):
        r0, r1 = r * np.cos(th[k]) + 1e-3, r * np.cos(th[k + 1]) + 1e-3
        m.cyl((x, z), r0, r1, y + r * sy * np.sin(th[k]), y + r * sy * np.sin(th[k + 1]), col, seg=seg, cap=False)


def lathe(m, x, z, prof, col, seg=16, cols=None):
    """prof = [(반지름, 높이), ...] 를 세로축으로 돌린 모양. cols 를 주면 띠마다 색을 바꿔요."""
    for k in range(len(prof) - 1):
        (r0, y0), (r1, y1) = prof[k], prof[k + 1]
        m.cyl((x, z), r0 + 1e-3, r1 + 1e-3, y0, y1, cols[k] if cols else col, seg=seg, cap=False)
    r, y = prof[-1]                                                                                    # 맨 위가 열려 속이 들여다보이지 않게 덮어요
    if r > .012 and y >= prof[0][1]:
        c = cols[-1] if cols else col; P = [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in (2 * math.pi * k / seg for k in range(seg))]
        for k in range(seg): m.tri((x, y, z), P[(k + 1) % seg], P[k], c)


def loft(m, rings, col_of, closed=True):
    """같은 점 개수의 단면(rings: (n,3) 배열 목록)을 차례로 이어 겉면을 만들어요. col_of(단면 번호, 점 번호) → 색."""
    n = len(rings[0])
    for a in range(len(rings) - 1):
        A, B = rings[a], rings[a + 1]
        for j in range(n if closed else n - 1):
            j2 = (j + 1) % n
            m.quad(A[j], B[j], B[j2], A[j2], col_of(a, j))


def superellipse(a, b, n=12, p=4.0):
    """네모에 가까운 둥근 단면 점 (a = 가로 반지름, b = 세로 반지름)."""
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(ph), np.sin(ph)
    return a * np.sign(c) * np.abs(c) ** (2 / p), b * np.sign(s) * np.abs(s) ** (2 / p), ph


def flat(m, pts, col):
    """평평한 판 (점들이 한 평면 위에 있을 때, 부채꼴로 채움)."""
    P = [np.asarray(p, float) for p in pts]; c = sum(P) / len(P)
    for a, b in zip(P, P[1:] + P[:1]):
        m.tri(c, a, b, col)


# ── 사람 ─────────────────────────────────────────────────────────
# 2026-12-12: 아바타(avatar.js)와 어울리게 다듬음 — 둥근 팔다리(가늘어지는 원기둥), 둥근 신발,
# 매끈한 머리에 반짝이는 큰 눈·눈썹·볼터치·작은 입. 장면 모형은 면마다 음영이 져서(flat) 면을 잘게 나눠 매끈해 보이게 해요.
WHITE3 = np.array([1.0, 1.0, 1.0])
BLUSH = hexcol("#f08f86")


def _basis(yaw):
    """몸 기준 (앞 u, 위, 옆 v) 축."""
    c, s = np.cos(yaw), np.sin(yaw)
    return np.array([c, 0.0, -s]), np.array([0.0, 1.0, 0.0]), np.array([s, 0.0, c])


def ellip(m, c, ru, ry, rv, yaw, col, seg=10, rings=6):
    """몸 방향(yaw)에 맞춘 타원체. c = 가운데, ru = 앞뒤, ry = 위아래, rv = 옆 반지름."""
    U, Y, V = _basis(yaw); c = np.asarray(c, float)
    th = np.linspace(-np.pi / 2, np.pi / 2, rings + 1); ph = np.linspace(0, 2 * np.pi, seg + 1)
    def P(t, f): return c + U * ru * np.cos(t) * np.cos(f) + V * rv * np.cos(t) * np.sin(f) + Y * ry * np.sin(t)
    for a in range(rings):
        for j in range(seg):
            p00, p01, p10, p11 = P(th[a], ph[j]), P(th[a], ph[j + 1]), P(th[a + 1], ph[j]), P(th[a + 1], ph[j + 1])
            if a == 0: m.tri(p00, p11, p10, col)
            elif a == rings - 1: m.tri(p00, p01, p10, col)
            else: m.quad(p00, p01, p11, p10, col)


def rod(m, a, b, r0, r1, col, seg=8):
    """a→b 를 잇는 둥근 막대 (굵기 r0 → r1 로 가늘어짐, 끝은 관절 공이 덮어요)."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d)
    if L < 1e-6: return
    d /= L; up = np.array([0, 1.0, 0]) if abs(d[1]) < 0.95 else np.array([1.0, 0, 0])
    s_ = np.cross(d, up); s_ /= np.linalg.norm(s_); u_ = np.cross(s_, d)
    ang = np.linspace(0, 2 * np.pi, seg + 1)
    A = [a + (s_ * np.cos(t) + u_ * np.sin(t)) * r0 for t in ang]; B = [b + (s_ * np.cos(t) + u_ * np.sin(t)) * r1 for t in ang]
    for j in range(seg):
        m.quad(A[j], A[j + 1], B[j + 1], B[j], col)


def head(m, x, y, z, yaw, skin, hair, r=0.12, cap=None, style="short"):
    """머리: 얼굴(큰 눈·눈썹·볼터치·작은 코와 입), 귀, 머리카락(짧은·긴·묶은·올린 머리) 또는 모자. (x, y, z) = 머리 가운데."""
    y += r * 0.72; r *= 2.0                                                                     # 게임 속 아바타(NPC)처럼 머리를 크게 — 목에 맞춰 가운데를 조금 올려요
    R = frame(x, z, yaw)
    def Q(u, v, h): px, pz = R(u, v); return np.array([px, y + h, pz])
    ellip(m, (x, y, z), r, r * 1.06, r, yaw, skin, seg=14, rings=8)
    for v in (-1, 1):                                                                          # 귀
        ellip(m, Q(-0.05 * r, v * 0.95 * r, -0.08 * r), 0.12 * r, 0.22 * r, 0.1 * r, yaw, skin, seg=6, rings=4)
    ellip(m, Q(0.97 * r, 0, -0.26 * r), 0.07 * r, 0.07 * r, 0.08 * r, yaw, mix(skin, LIP, 0.18), seg=6, rings=3)   # 코
    ellip(m, Q(0.9 * r, 0, -0.52 * r), 0.05 * r, 0.05 * r, 0.15 * r, yaw, LIP, seg=6, rings=3)                  # 입
    for v in (-1, 1):
        vv = v * 0.38 * r
        ellip(m, Q(0.9 * r, vv, 0.0), 0.08 * r, 0.2 * r, 0.13 * r, yaw, EYE, seg=8, rings=5)                    # 눈
        ellip(m, Q(0.97 * r, vv + v * 0.03 * r, 0.07 * r), 0.03 * r, 0.06 * r, 0.05 * r, yaw, WHITE3, seg=5, rings=3)   # 눈빛
        ellip(m, Q(0.85 * r, vv, 0.32 * r), 0.04 * r, 0.035 * r, 0.16 * r, yaw, hair if cap is None else EYE, seg=6, rings=3)   # 눈썹
        ellip(m, Q(0.82 * r, v * 0.6 * r, -0.3 * r), 0.06 * r, 0.09 * r, 0.14 * r, yaw, mix(skin, BLUSH, 0.55), seg=6, rings=3)   # 볼
    top = cap if cap is not None else hair
    hx, hz = R(-0.04 * r, 0)                                                                   # 정수리를 덮는 머리(또는 모자)
    lathe(m, hx, hz, [(r * 1.07, y + r * 0.2), (r * 1.04, y + r * 0.42), (r * 0.96, y + r * 0.64), (r * 0.8, y + r * 0.86),
                      (r * 0.55, y + r * 1.02), (r * 0.26, y + r * 1.12), (0.005, y + r * 1.15)], top, seg=14)
    ellip(m, Q(-0.3 * r, 0, 0.02 * r), r * 0.86, r * 0.98, r * 0.98, yaw, hair, seg=12, rings=6)              # 뒤통수
    for v in (-1, 1):                                                                          # 옆머리(귀 위)
        ellip(m, Q(-0.08 * r, v * 0.74 * r, 0.3 * r), r * 0.5, r * 0.36, r * 0.36, yaw, hair, seg=8, rings=4)
    if cap is not None:                                                                         # 모자 챙
        ellip(m, Q(r * 0.92, 0, r * 0.3), r * 0.55, 0.012 + r * 0.03, r * 0.78, yaw, cap, seg=14, rings=4)
    if style == "long":                                                                         # 어깨까지 내려오는 머리
        ellip(m, Q(-0.42 * r, 0, -0.85 * r), r * 0.5, r * 1.05, r * 0.95, yaw, hair, seg=12, rings=8)
        for v in (-1, 1):
            ellip(m, Q(-0.02 * r, v * 0.86 * r, -0.75 * r), r * 0.38, r * 0.85, r * 0.17, yaw, hair, seg=10, rings=6)
    elif style == "pony":                                                                       # 하나로 묶은 머리
        ellip(m, Q(-1.05 * r, 0, -0.25 * r), 0.3 * r, 0.6 * r, 0.3 * r, yaw, hair, seg=10, rings=7)
        ellip(m, Q(-0.95 * r, 0, 0.2 * r), 0.15 * r, 0.15 * r, 0.15 * r, yaw, hexcol("#d94a62"), seg=8, rings=5)
    elif style == "bun":                                                                        # 올림 머리
        ellip(m, Q(-0.5 * r, 0, 0.92 * r), 0.4 * r, 0.36 * r, 0.4 * r, yaw, hair, seg=12, rings=7)


def limb(m, a, b, w, col, joint=None):
    """팔·다리 한 마디 (둥근 막대, 끝으로 살짝 가늘어짐) + 마디 끝 둥근 관절. w = 굵기."""
    rod(m, a, b, w * 0.52, w * 0.47, col)
    if joint is not None:
        sphere(m, b[0], b[1], b[2], w * 0.47, joint, seg=8, rings=4)


def arm(m, sh, el, ha, k, shirt, skin, sleeve="short"):
    """어깨→팔꿈치→손. sleeve: 'short'(반소매) | 'long'(긴소매)."""
    sphere(m, sh[0], sh[1], sh[2], 0.05 * k, shirt, seg=8, rings=4)                           # 둥근 어깨
    if sleeve == "long":
        limb(m, sh, el, 0.09 * k, shirt, joint=shirt); limb(m, el, ha, 0.078 * k, shirt)
    else:
        mid = sh + (el - sh) * 0.55
        rod(m, sh, mid, 0.05 * k, 0.047 * k, shirt); rod(m, mid - (el - sh) * 0.06, el, 0.037 * k, 0.034 * k, skin)
        sphere(m, el[0], el[1], el[2], 0.035 * k, skin, seg=6, rings=3); rod(m, el, ha, 0.034 * k, 0.03 * k, skin)
    sphere(m, ha[0], ha[1], ha[2], 0.045 * k, skin, seg=8, rings=4, sy=1.15)                   # 손


def shoe(m, x, y, z, yaw, k, col, sole=None):
    """둥근 운동화(앞코가 둥글고 도톰함) + 흰 밑창. (x, y, z) = 신발 바닥 가운데."""
    ellip(m, (x, y + 0.028 * k, z), 0.135 * k, 0.022 * k, 0.062 * k, yaw, hexcol("#f2f2f2") if sole is None else sole, seg=10, rings=3)
    ellip(m, (x, y + 0.045 * k, z), 0.125 * k, 0.05 * k, 0.056 * k, yaw, col, seg=10, rings=5)


def torso(m, x, z, y, k, shirt, pants, collar=None):
    lathe(m, x, z, [(0.12 * k, y - 0.1 * k), (0.155 * k, y - 0.06 * k), (0.173 * k, y), (0.178 * k, y + 0.12 * k)], pants, seg=20)   # 엉덩이
    lathe(m, x, z, [(0.17 * k, y + 0.1 * k), (0.172 * k, y + 0.2 * k), (0.182 * k, y + 0.32 * k), (0.195 * k, y + 0.42 * k),
                    (0.19 * k, y + 0.48 * k), (0.16 * k, y + 0.55 * k), (0.11 * k, y + 0.6 * k), (0.06 * k, y + 0.615 * k)], shirt, seg=20)   # 몸통·둥근 어깨
    m.cyl((x, z), 0.176 * k, 0.176 * k, y + 0.1 * k, y + 0.125 * k, hexcol("#3a3530"), seg=20, cap=False)  # 허리띠
    if collar is not None:
        m.cyl((x, z), 0.112 * k, 0.08 * k, y + 0.59 * k, y + 0.63 * k, collar, seg=14, cap=False)


@_people_mark("sit")
def seated_person(m, x, y, z, yaw, shirt, pants, skin=None, hair=None, vest=None, cap=None, scale=1.0,
                  arms="lap", legs=True, style="short", sleeve="short"):
    """앉은 사람. (x, y, z) = 엉덩이가 닿는 의자 높이.
    arms: 'lap'(무릎 위) | None(노 젓는 팔은 따로). legs: True(의자에 앉아 무릎을 굽힘) | 'out'(앞으로 쭉) | 'up'(무릎을 세움) | False."""
    skin = SKIN[0] if skin is None else skin; hair = HAIR[0] if hair is None else hair
    k = scale; R = frame(x, z, yaw)
    def P(u, v, h):
        px, pz = R(u * k, v * k); return np.array([px, y + h * k, pz])
    torso(m, x, z, y, k, shirt, pants)
    if vest is not None:                                                                                 # 구명조끼 (앞 버클 줄)
        lathe(m, x, z, [(0.2 * k, y + 0.16 * k), (0.22 * k, y + 0.3 * k), (0.225 * k, y + 0.46 * k),
                        (0.16 * k, y + 0.57 * k)], vest, seg=18)
        for h in (0.24, 0.38):
            bx, bz = R(0.215 * k, 0); m.box((bx, y + h * k, bz), (0.03 * k, 0.035 * k, 0.3 * k), hexcol("#1d1f22"), yaw=yaw)
    lathe(m, x, z, [(0.055 * k, y + 0.56 * k), (0.052 * k, y + 0.66 * k)], skin, seg=12)                # 목
    head(m, x, y + 0.77 * k, z, yaw, skin, hair, r=0.12 * k, cap=cap, style=style)
    if legs:
        for v in (-0.09, 0.09):
            if legs == "out":
                hip, knee, foot = P(0.02, v, 0.08), P(0.42, v * 1.1, 0.13), P(0.82, v * 1.15, 0.05)
            elif legs == "up":
                hip, knee, foot = P(0.02, v, 0.08), P(0.32, v * 1.2, 0.36), P(0.55, v * 1.2, 0.08)
            else:
                hip, knee, foot = P(0.02, v, 0.08), P(0.42, v * 1.1, 0.1), P(0.47, v * 1.1, -0.34)
            limb(m, hip, knee, 0.13 * k, pants, joint=pants)
            limb(m, knee, foot, 0.11 * k, pants)
            sphere(m, foot[0], foot[1], foot[2], 0.055 * k, pants, seg=8, rings=4)              # 발목
            if legs == "out":                                                                    # 발끝이 위로
                ellip(m, (foot[0], foot[1] + 0.03 * k, foot[2]), 0.05 * k, 0.11 * k, 0.055 * k, yaw, SHOE, seg=12, rings=6)
            else:
                fx, fz = R((0.04 + (0.55 if legs == "up" else 0.5)) * k, v * 1.15 * k)
                shoe(m, fx, foot[1] - 0.075 * k, fz, yaw, k, SHOE)
    if arms == "lap":
        for v in (-1, 1):
            sh, el, ha = P(0.0, 0.22 * v, 0.5), P(0.08, 0.25 * v, 0.27), P(0.34, 0.13 * v, 0.2)
            arm(m, sh, el, ha, k, shirt, skin, sleeve)


@_people_mark("stand")
def standing_person(m, x, y, z, yaw, shirt, pants, skin=None, hair=None, scale=1.0, pose=0, skirt=False,
                    style="short", sleeve="short", bag=None, apron=None, boots=None, cap=None):
    """서 있는 사람. (x, y, z) = 발바닥 가운데. pose: 0 차렷, 1 한 손 흔들기, 2 걷는 자세."""
    skin = SKIN[0] if skin is None else skin; hair = HAIR[0] if hair is None else hair
    k = scale; R = frame(x, z, yaw)
    def P(u, v, h):
        px, pz = R(u * k, v * k); return np.array([px, y + h * k, pz])
    step = 0.14 if pose == 2 else 0.0
    for v, s in ((-0.09, 1), (0.09, -1)):                                                    # 다리·신발
        hip, knee, foot = P(0, v, 0.86), P(s * step * 0.5, v, 0.46), P(s * step, v, 0.08)
        leg_col = pants if not skirt else skin                                               # 치마 아래는 맨다리
        limb(m, hip, knee, 0.13 * k, leg_col, joint=leg_col)
        limb(m, knee, foot, 0.11 * k, boots if boots is not None else leg_col)
        fx, fz = R((s * step + 0.05) * k, v * k)
        sphere(m, foot[0], foot[1], foot[2], 0.05 * k, boots if boots is not None else (pants if not skirt else skin), seg=8, rings=4)   # 발목
        shoe(m, fx, y, fz, yaw, k, boots if boots is not None else SHOE, sole=boots if boots is not None else None)
        if boots is not None:                                                                 # 장화 목
            sphere(m, knee[0], knee[1] - 0.05 * k, knee[2], 0.08 * k, boots, seg=10, rings=5)
    if skirt:
        lathe(m, x, z, [(0.27 * k, y + 0.5 * k), (0.255 * k, y + 0.56 * k), (0.2 * k, y + 0.92 * k)], shirt, seg=24)
    torso(m, x, z, y + 0.86 * k, k, shirt, pants, collar=mix(shirt, np.array([1.0, 1.0, 1.0]), 0.5))
    lathe(m, x, z, [(0.055 * k, y + 1.45 * k), (0.052 * k, y + 1.53 * k)], skin, seg=12)         # 목
    head(m, x, y + 1.65 * k, z, yaw, skin, hair, r=0.12 * k, style=style, cap=cap)
    if apron is not None:                                                                     # 앞치마 (어시장 상인)
        ax, az = R(0.17 * k, 0); m.box((ax, y + 0.62 * k, az), (0.05 * k, 0.78 * k, 0.4 * k), apron, yaw=yaw)
        for v in (-1, 1):
            m.beam(P(0.17, 0.17 * v, 1.38), P(0.05, 0.12 * v, 1.47), 0.025 * k, 0.025 * k, apron)
    for v in (-1, 1):                                                                         # 팔
        sh = P(0, 0.21 * v, 1.39)
        if pose == 1 and v == 1:
            el, ha = P(0.05, 0.36, 1.57), P(0.08, 0.34, 1.84)
        elif pose == 2:
            sw = 0.16 * v
            el, ha = P(sw * 0.6, 0.25 * v, 1.14), P(sw * 1.2, 0.24 * v, 0.92)
        else:
            el, ha = P(0.0, 0.26 * v, 1.14), P(0.05, 0.25 * v, 0.9)
        arm(m, sh, el, ha, k, shirt, skin, sleeve)
    if bag is not None:                                                                       # 어깨에 멘 가방
        a, b = P(0.02, 0.2, 1.4), P(-0.02, -0.2, 0.98); m.beam(a, b, 0.03 * k, 0.03 * k, bag)
        bx, bz = R(0.0, -0.24 * k); m.box((bx, y + 0.92 * k, bz), (0.26 * k, 0.22 * k, 0.08 * k), bag, yaw=yaw)


# ── 노 ──────────────────────────────────────────────────────────
PADDLE_SHAFT = hexcol("#2a2d31")
def paddle_arms(m, shirt, skin, blade, sleeve="short"):
    """카약 노와 노를 쥔 두 팔. 제자리(가슴 가운데 = 원점), 앞 = +x. 노 젓기는 게임이 이 조각을 돌려서 해요."""
    for v in (-1, 1):
        sh, el, ha = np.array([0.0, 0.07, 0.21 * v]), np.array([0.2, -0.1, 0.3 * v]), np.array([0.38, -0.06, 0.32 * v])
        arm(m, sh, el, ha, 1.0, shirt, skin, sleeve)
    m.beam((0.38, -0.06, -1.1), (0.38, -0.06, 1.1), 0.038, 0.038, PADDLE_SHAFT)               # 노 자루
    for v in (-1, 1):                                                                          # 노 날: 끝이 넓은 숟가락 모양
        z0 = v * 1.04
        out = [(0.0, 0.025), (0.1, 0.07), (0.3, 0.1), (0.46, 0.09), (0.5, 0.04)]
        pts = [(0.38, -0.06 + w, z0 + v * a) for a, w in out] + [(0.38, -0.06 - w, z0 + v * a) for a, w in reversed(out)]
        flat(m, pts, blade)
        m.beam((0.38, -0.06, z0), (0.38, -0.06, z0 + v * 0.42), 0.02, 0.05, mix(blade, np.zeros(3), 0.25))  # 날 가운데 등뼈


# ── 카약 ────────────────────────────────────────────────────────
def kayak_hull(m, col, deck=None, y0=0.0, L=3.4, W=0.62, cockpit=0.0):
    """앞뒤가 뾰족하고 살짝 들린 1인 카약(덮개 있음). 앞 = +x, (0, y0, 0) = 물높이 가운데. cockpit = 앉는 구멍 위치(u)."""
    deck = deck or mix(col, np.array([1.0, 1.0, 1.0]), 0.18)
    us = np.linspace(-L / 2, L / 2, 19)
    secs = []
    for u in us:
        t = abs(u) / (L / 2); w = W / 2 * max(0.0, 1 - t ** 2.2) ** 0.75; rk = 0.12 * t ** 3
        secs.append(np.array([(u, y0 - 0.1 + rk * 0.8, 0.0), (u, y0 - 0.06 + rk, w * 0.7), (u, y0 + 0.02 + rk, w),
                              (u, y0 + 0.17 + rk, w * 0.96), (u, y0 + 0.25 + rk, 0.0), (u, y0 + 0.17 + rk, -w * 0.96),
                              (u, y0 + 0.02 + rk, -w), (u, y0 - 0.06 + rk, -w * 0.7)]))
    cols = [col, col, col, deck, deck, col, col, col]
    loft(m, secs, lambda a, j: cols[j])
    for v in (-1, 1):                                                                           # 갑판 고무줄
        for u in (0.7, 1.0, -0.85):
            w = W / 2 * max(0.0, 1 - (abs(u) / (L / 2)) ** 2.2) ** 0.75 * 0.75
            m.beam((u, y0 + 0.23, -w), (u + 0.15, y0 + 0.23, w), 0.012, 0.012, hexcol("#202225"))
    ring = [(cockpit + 0.42 * np.cos(t), 0.23 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 19)[:-1]]
    m.prism(ring, y0 + 0.2, y0 + 0.29, hexcol("#2b2f33"), top=hexcol("#16191c"))


def canoe_shell(m, col, y0, L=3.7, W=0.86, D=0.42):
    """투명 카약의 몸통 (위가 열린 U자 껍질). 앞 = +x, y0 = 물높이."""
    us = np.linspace(-L / 2, L / 2, 21); ph = np.linspace(-np.pi / 2, np.pi / 2, 9)
    rings = []
    for u in us:
        t = abs(u) / (L / 2); w = W / 2 * max(0.0, 1 - t ** 2.4) ** 0.6 + 0.004
        yb = y0 - 0.13 + 0.14 * t ** 2.5; yt = y0 - 0.13 + D + 0.12 * t ** 3
        rings.append(np.array([(u, yb + (yt - yb) * (1 - np.cos(p)) ** 1.4, w * np.sin(p)) for p in ph]))
    loft(m, rings, lambda a, j: col, closed=False)


def canoe_trim(m, rim, seat, y0, L=3.7, W=0.86, D=0.42, seats=(-0.8, 0.55)):
    """투명 카약의 테두리(뱃전), 좌석, 앞뒤 손잡이. canoe_shell 과 같은 크기로 맞춰요."""
    us = np.linspace(-L / 2, L / 2, 21)
    for v in (-1, 1):
        pts = []
        for u in us:
            t = abs(u) / (L / 2); w = W / 2 * max(0.0, 1 - t ** 2.4) ** 0.6
            pts.append(np.array([u, y0 - 0.13 + D + 0.12 * t ** 3 + 0.012, v * w]))
        for a, b in zip(pts[:-1], pts[1:]):
            m.beam(a, b, 0.045, 0.035, rim)
    for u in (-L / 2 + 0.05, L / 2 - 0.05):                                                     # 앞뒤 손잡이
        m.beam((u, y0 + D + 0.03, -0.04), (u, y0 + D + 0.03, 0.04), 0.03, 0.03, rim)
    for u in seats:                                                                            # 좌석 + 등받이
        m.box((u, y0 - 0.03, 0), (0.38, 0.06, 0.52), seat)
        m.beam((u - 0.2, y0 + 0.02, 0), (u - 0.27, y0 + 0.28, 0), 0.4, 0.05, seat)


# ── 문보트 (초승달 배) ─────────────────────────────────────────────
def moon_boat(m, y0, outer, inner, base):
    """송도 센트럴파크 문보트: 물 위 받침배 위에 초승달이 누운 모양. 뒤쪽 끝이 높이 솟고, 사람은 초승달 안쪽 오목한 곳에 앉아요.
    앞 = +x, y0 = 물높이. 돌려주는 값 = 사람이 앉는 높이."""
    Rc, tb, tf = 1.25, -2.35, 1.5
    a_mid = 0.03 + 0.3
    CY = y0 + 0.05 + Rc + a_mid
    rings, phs = [], None
    for t in np.linspace(tb, tf, 30):
        q = (t - tb) / (tf - tb); s = max(np.sin(np.pi * q), 0.0)
        a = 0.025 + 0.3 * s ** 0.8; b = 0.07 + 0.68 * s ** 0.45
        cx, cy = Rc * np.sin(t), CY - Rc * np.cos(t); nx, ny = np.sin(t), -np.cos(t)
        uu, ww, phs = superellipse(a, b, 16)
        rings.append(np.stack([cx + uu * nx, cy + uu * ny, ww], 1))
    mid = phs + np.pi / 16
    loft(m, rings, lambda a, j: outer if np.cos(mid[j]) > -0.25 else inner)
    # 받침배: 둥근 네모 배와 고무 범퍼
    uu, ww, _ = superellipse(1.3, 0.82, 24, p=3.0)
    m.prism(list(zip(uu, ww)), y0 - 0.16, y0 + 0.12, base, top=mix(base, np.array([1.0, 1.0, 1.0]), 0.55))
    uu, ww, _ = superellipse(1.36, 0.88, 24, p=3.0)
    m.prism(list(zip(uu, ww)), y0 + 0.0, y0 + 0.08, hexcol("#2b2e33"))
    return CY - Rc + a_mid


# ── 수상택시 ─────────────────────────────────────────────────────
TAXI_NAVY, TAXI_WHITE, TAXI_DECK = hexcol("#1f3f6e"), hexcol("#f6f6f3"), hexcol("#d9d4ca")
TAXI_STRIPE, TAXI_GLASS = hexcol("#4aa3d8"), hexcol("#86b9cf")
ORANGE = hexcol("#f0672a")
TAXI_L, TAXI_W = 8.6, 2.5


def taxi_halfwidth(u):
    L, W = TAXI_L, TAXI_W
    if u > 0.6:
        t = (u - 0.6) / (L / 2 - 0.6); return W / 2 * max(0.0, 1 - t ** 1.8) ** 0.7 + 0.01
    if u < -L / 2 + 0.5:
        return W / 2 * (0.9 + 0.1 * (u + L / 2) / 0.5)
    return W / 2


def life_ring(m, c, axis_u, axis_v, r=0.27, tube=0.07):
    """주황·흰 띠 구명튜브. c = 가운데, axis_u·axis_v = 고리가 놓인 평면의 두 방향."""
    c, au, av = np.asarray(c, float), np.asarray(axis_u, float), np.asarray(axis_v, float)
    n = 12
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        p0 = c + r * (np.cos(a0) * au + np.sin(a0) * av); p1 = c + r * (np.cos(a1) * au + np.sin(a1) * av)
        m.beam(p0, p1, tube * 1.6, tube * 1.6, ORANGE if (k // 3) % 2 == 0 else TAXI_WHITE)


def water_taxi(m, y0, people=()):
    """송도 수상택시 (사진 참고): 흰 배, 아래는 남색, 하늘색 띠, 큰 창문이 달린 객실, 뒤쪽 열린 갑판과 난간, 주황 구명튜브.
    창문 유리는 water_taxi_glass 로 따로 만들어요(걸어 보기에서 비치게). 앞 = +x. people = [(u, v, 옷색, 머리색, 머리모양)]."""
    L = TAXI_L; yb, yd = y0 - 0.38, y0 + 0.55
    us = np.linspace(-L / 2, L / 2, 22)
    rings = []
    for u in us:
        w = taxi_halfwidth(u); t = max(0.0, (u - 0.6) / (L / 2 - 0.6)); d = yd + 0.28 * t ** 2
        rings.append(np.array([(u, yb + 0.12 * t, 0.0), (u, yb + 0.1, w * 0.8), (u, y0 + 0.08, w), (u, y0 + 0.2, w), (u, d, w),
                               (u, d, -w), (u, y0 + 0.2, -w), (u, y0 + 0.08, -w), (u, yb + 0.1, -w * 0.8)]))
    cols = [TAXI_NAVY, TAXI_NAVY, TAXI_STRIPE, TAXI_WHITE, TAXI_DECK, TAXI_WHITE, TAXI_STRIPE, TAXI_NAVY, TAXI_NAVY]
    loft(m, rings, lambda a, j: cols[j])
    flat(m, list(rings[0]), TAXI_WHITE)                                                        # 배 뒷면
    # 뱃전 테두리
    for v in (-1, 1):
        pts = [np.array([u, yd + 0.28 * max(0.0, (u - 0.6) / (L / 2 - 0.6)) ** 2 + 0.03, v * taxi_halfwidth(u)]) for u in us]
        for a, b in zip(pts[:-1], pts[1:]):
            m.beam(a, b, 0.07, 0.06, TAXI_WHITE)
    # 객실: 아래 벽(흰색), 창문 기둥, 위 띠, 지붕
    cab = taxi_cabin_outline()
    ring = cab + cab[:1]
    for (u0, v0), (u1, v1) in zip(ring[:-1], ring[1:]):
        A, B = np.array([u0, 0, v0]), np.array([u1, 0, v1])
        for ya, yb_, col in ((yd, yd + 0.5, TAXI_WHITE), (yd + 1.32, yd + 1.5, TAXI_WHITE)):
            m.quad(A + [0, ya, 0], B + [0, ya, 0], B + [0, yb_, 0], A + [0, yb_, 0], col)
        m.quad(A + [0, yd + 0.5, 0], B + [0, yd + 0.5, 0], B + [0, yd + 0.53, 0], A + [0, yd + 0.53, 0], TAXI_NAVY)
        n = max(1, int(round(np.hypot(u1 - u0, v1 - v0) / 0.95)))
        for k in range(n):                                                                     # 창문 기둥
            p = A + (B - A) * (k / n)
            m.box((p[0], yd + 0.5, p[2]), (0.1, 0.82, 0.1), TAXI_WHITE)
    big = [(u * 1.04 + (0.08 if u > 0 else -0.05), v * 1.1) for u, v in cab]
    m.prism(big, yd + 1.5, yd + 1.62, TAXI_WHITE, top=hexcol("#ecebe6"))                      # 지붕
    m.prism([(u * 0.6 - 0.3, v * 0.5) for u, v in cab], yd + 1.62, yd + 1.72, hexcol("#dcdcd8"))  # 지붕 위 덮개
    m.cyl((-1.9, 0), 0.03, 0.03, yd + 1.72, yd + 1.98, hexcol("#5b6670"), seg=6)               # 안테나·등 (다리 밑을 지나도록 짧게)
    sphere(m, -1.9, yd + 2.01, 0, 0.06, hexcol("#ffe9a0"), seg=6, rings=3)
    # 객실 바닥과 좌석(창문으로 보여요)
    m.prism(cab, yd - 0.02, yd + 0.02, hexcol("#8d7f6e"))
    for u in np.arange(-2.2, 1.0, 0.75):
        for v in (-0.62, 0.62):
            m.box((u, yd + 0.42, v), (0.45, 0.08, 0.86), hexcol("#2f5f99"))
            m.box((u - 0.22, yd + 0.5, v), (0.08, 0.55, 0.86), hexcol("#2f5f99"))
            m.box((u, yd, v), (0.3, 0.42, 0.6), hexcol("#5f6670"))
    for u, v, shirt, hair, style in people:
        seated_person(m, u + 0.02, yd + 0.5, v, 0.0, shirt, hexcol("#33404f"), hair=hair, style=style)
    # 선장 (앞 창문 뒤)
    seated_person(m, 1.55, yd + 0.5, 0.0, 0.0, TAXI_WHITE, TAXI_NAVY, hair=HAIR[3], cap=TAXI_NAVY, arms=None)
    m.box((2.0, yd + 0.5, 0), (0.25, 0.45, 0.6), hexcol("#30343a"))
    m.box((1.55, yd, 0), (0.4, 0.5, 0.5), hexcol("#5f6670"))                         # 조종대
    # 뒤쪽 열린 갑판: 난간 + 구명튜브
    ua, ub = -L / 2 + 0.15, -2.75
    rail_y = yd + 0.95
    posts = []
    for v in (-1, 1):
        for u in np.linspace(ua, ub, 5):
            w = taxi_halfwidth(u) - 0.08; posts.append((u, v * w))
    for u, v in posts:
        m.beam((u, yd, v), (u, rail_y, v), 0.04, 0.04, hexcol("#c9cdd2"))
    for v in (-1, 1):
        a, b = np.array([ua, rail_y, v * (taxi_halfwidth(ua) - 0.08)]), np.array([ub, rail_y, v * (taxi_halfwidth(ub) - 0.08)])
        m.beam(a, b, 0.05, 0.05, hexcol("#c9cdd2")); m.beam(a - [0, 0.45, 0], b - [0, 0.45, 0], 0.03, 0.03, hexcol("#c9cdd2"))
    sw = taxi_halfwidth(ua) - 0.08
    m.beam((ua, rail_y, -sw), (ua, rail_y, sw), 0.05, 0.05, hexcol("#c9cdd2"))
    for v in (-1, 1):
        life_ring(m, (ua + 0.75, yd + 0.6, v * (taxi_halfwidth(ua + 0.75) - 0.04)), (1, 0, 0), (0, 1, 0))
    for u in (-3.2, -2.85):                                                                     # 갑판 의자
        m.box((u - 0.3, yd, 0), (0.36, 0.42, 1.3), hexcol("#a07a55"))
    # (배 뒤 물결은 걸어 보기에서 움직이는 물결로 그려요 — walk-3d.js updateWakes)


def taxi_cabin_outline():
    """객실 윤곽 (앞쪽은 둥근 유선형)."""
    pts = [(-2.75, -1.02), (1.3, -1.02)]
    for a in np.linspace(-np.pi / 2, np.pi / 2, 7)[1:-1]:
        pts.append((1.3 + 1.0 * np.cos(a), 1.02 * np.sin(a)))
    pts += [(1.3, 1.02), (-2.75, 1.02)]
    return pts


def water_taxi_glass(m, y0):
    """수상택시 창문 유리 (걸어 보기에서는 비치는 유리)."""
    yd = y0 + 0.55
    cab = taxi_cabin_outline(); ring = cab + cab[:1]
    for (u0, v0), (u1, v1) in zip(ring[:-1], ring[1:]):
        A, B = np.array([u0, 0, v0]), np.array([u1, 0, v1])
        m.quad(A + [0, yd + 0.53, 0], B + [0, yd + 0.53, 0], B + [0, yd + 1.32, 0], A + [0, yd + 1.32, 0], TAXI_GLASS)


# ── 패밀리보트 (흰 지붕이 달린 페달 보트) ─────────────────────────────
def family_boat(m, y0, body, people):
    """흰 배에 흰 지붕(차양), 앞뒤 의자. 앞 = +x. people = [(u, v, 옷색, 크기, 머리색, 머리모양)]."""
    L, W = 2.9, 1.55
    us = np.linspace(-L / 2, L / 2, 15)
    rings = []
    for u in us:
        t = abs(u) / (L / 2); w = W / 2 * max(0.0, 1 - t ** 3.2) ** 0.5 + 0.01
        d = y0 + 0.42 + 0.08 * t ** 2
        rings.append(np.array([(u, y0 - 0.18, 0.0), (u, y0 - 0.12, w * 0.85), (u, y0 + 0.1, w), (u, d, w),
                               (u, d, -w), (u, y0 + 0.1, -w), (u, y0 - 0.12, -w * 0.85)]))
    cols = [body, body, TAXI_STRIPE, TAXI_WHITE, TAXI_WHITE, TAXI_STRIPE, body]
    loft(m, rings, lambda a, j: cols[j])
    m.prism([(L / 2 * 0.8 * np.cos(a), W / 2 * 0.85 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 21)[:-1]],
            y0 + 0.43, y0 + 0.46, hexcol("#d2cfc8"))                                               # 바닥
    for u in (-0.45, 0.35):                                                                     # 의자
        m.box((u, y0 + 0.6, 0), (0.42, 0.1, 1.2), hexcol("#3f87c6"))
        m.box((u - 0.22, y0 + 0.7, 0), (0.08, 0.45, 1.2), hexcol("#3f87c6"))
        m.box((u, y0 + 0.45, 0), (0.3, 0.15, 1.0), hexcol("#d9dcdf"))
    for u, v in ((-0.9, -0.62), (-0.9, 0.62), (0.75, -0.62), (0.75, 0.62)):                      # 지붕 기둥
        m.cyl((u, v), 0.03, 0.03, y0 + 0.45, y0 + 1.85, hexcol("#d9dcdf"), seg=6)
    m.box((-0.05, y0 + 1.86, 0), (2.1, 0.06, 1.55), TAXI_WHITE)                                 # 차양
    m.box((-0.05, y0 + 1.8, 0), (2.14, 0.08, 1.59), hexcol("#e3e3df"))
    m.box((0.9, y0 + 0.46, 0), (0.12, 0.5, 0.5), hexcol("#5b6670"))                             # 핸들
    for u, v, shirt, sc, hair, style in people:
        seated_person(m, u, y0 + 0.7, v, 0.0, shirt, hexcol("#33404f"), hair=hair, scale=sc, style=style,
                      arms="lap")


# ── 분수 ────────────────────────────────────────────────────────
def fountain_jet(m, h, R):
    """분수 한 줄기: 물을 뿜는 노즐, 가운데 물기둥, 꼭대기에서 사방으로 휘어 떨어지는 물줄기, 물 위 거품.
    (0, 0, 0) = 물 높이 가운데. h = 물기둥 높이, R = 물줄기가 떨어지는 거리."""
    W1, W2, W3 = hexcol("#f4fbfe"), hexcol("#dff1f8"), hexcol("#c9e6f2")
    lathe(m, 0, 0, [(0.32, -0.06), (0.3, 0.08), (0.2, 0.14)], hexcol("#56626c"), seg=12)        # 노즐 받침
    lathe(m, 0, 0, [(0.15, 0.1), (0.1, h * 0.5), (0.07, h * 0.92), (0.11, h), (0.04, h + 0.18)], W1, seg=8)
    for a in (0.0, 2.1, 4.2):                                                                  # 곁 물줄기
        ox, oz = 0.12 * np.cos(a), 0.12 * np.sin(a)
        lathe(m, ox, oz, [(0.05, 0.1), (0.03, h * 0.8), (0.005, h * 0.88)], W2, seg=6)
    n = 16
    for k in range(n):                                                                          # 휘어 떨어지는 물줄기
        th = 2 * np.pi * k / n + 0.1 * np.sin(k * 3.1); rr = R * (0.85 + 0.15 * np.sin(k * 1.7))
        c, s = np.cos(th), np.sin(th); pts = []
        for q in np.linspace(0, 1, 9):
            pts.append(np.array([c * rr * q, h * (1 - q * q) + 0.5 * q * (1 - q), s * rr * q]))
        for j in range(len(pts) - 1):
            w = 0.11 * (1 - j / len(pts)) + 0.045
            m.beam(pts[j], pts[j + 1], w, w * 1.3, W1 if j < 4 else W2)
        sx, sz = c * rr, s * rr                                                                 # 떨어진 자리의 하얀 물거품
        sphere(m, sx, 0.0, sz, 0.2, W1, seg=7, rings=3, sy=0.7)
    sphere(m, 0, h + 0.05, 0, 0.22, W1, seg=8, rings=4, sy=0.8)                                 # 꼭대기 물 뭉치
    m.cyl((0, 0), R * 1.15, 0.3, 0.025, 0.025, W3, seg=24, cap=False)                          # 거품 고리
    m.cyl((0, 0), R * 0.75, 0.3, 0.03, 0.03, W2, seg=24, cap=False)


# ── 동물 (사슴 농장 꽃사슴, 토끼섬 토끼) ─────────────────────────────
def tube(m, pts, radii, col, n=8, cols=None):
    """점들을 따라 굵기가 바뀌는 둥근 관 (다리·목·뿔·꼬리). cols 를 주면 마디마다 색을 바꿔요."""
    P = [np.asarray(p, float) for p in pts]; rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); t /= np.linalg.norm(t) + 1e-9
        up = np.array([0, 1.0, 0]) if abs(t[1]) < 0.9 else np.array([1.0, 0, 0])
        a = np.cross(t, up); a /= np.linalg.norm(a); b = np.cross(a, t)
        ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
        rings.append(np.array([p + radii[i] * (np.cos(q) * a + np.sin(q) * b) for q in ph]))
    loft(m, rings, lambda s, j: cols[s] if cols else col)
    flat(m, list(rings[0]), cols[0] if cols else col); flat(m, list(rings[-1]), cols[-1] if cols else col)


def ellipsoid(m, c, rad, yaw, col, n=10, k=7, under=None):
    """앞뒤(u)·위아래(y)·옆(v) 반지름이 다른 둥근 몸통. under 를 주면 배 쪽 색을 바꿔요."""
    R = frame(c[0], c[2], yaw); rings = []
    for q in np.linspace(-np.pi / 2, np.pi / 2, k):
        u = rad[0] * np.sin(q); w = np.cos(q) + 1e-3
        ring = []
        for ph in np.linspace(0, 2 * np.pi, n, endpoint=False):
            v, h = rad[2] * w * np.cos(ph), rad[1] * w * np.sin(ph)
            px, pz = R(u, v); ring.append(np.array([px, c[1] + h, pz]))
        rings.append(np.array(ring))
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n
    loft(m, rings, lambda s, j: under if (under is not None and np.sin(ph[j]) < -0.45) else col)


SIKA, SIKA_DARK, BELLY, HOOF = hexcol("#a8693c"), hexcol("#7a4a2a"), hexcol("#efe3cf"), hexcol("#2e2622")


def deer(m, x, y, z, yaw, scale=1.0, antlers=False, graze=False, col=None):
    """꽃사슴: 갈색 몸에 흰 점, 하얀 배와 엉덩이, 가는 다리, 큰 귀. 수컷은 가지 뿔. graze=True 면 고개 숙여 풀 먹기."""
    col = SIKA if col is None else col; k = scale; R = frame(x, z, yaw)
    def P(u, v, h):
        px, pz = R(u * k, v * k); return np.array([px, y + h * k, pz])
    bx, bz = R(0.02 * k, 0)
    ellipsoid(m, (bx, y + 1.0 * k, bz), (0.62 * k, 0.27 * k, 0.24 * k), yaw, col, n=12, k=9, under=BELLY)   # 몸통
    rx, rz = R(-0.58 * k, 0); sphere(m, rx, y + 1.02 * k, rz, 0.13 * k, BELLY, seg=8, rings=4)                # 흰 엉덩이
    tx, tz = R(-0.64 * k, 0); ellipsoid(m, (tx, y + 1.1 * k, tz), (0.06 * k, 0.1 * k, 0.05 * k), yaw, SIKA_DARK, n=6, k=4)  # 꼬리
    for u, v, h in ((0.3, 0.17, 1.12), (0.05, 0.2, 1.08), (-0.2, 0.18, 1.12), (0.15, 0.1, 1.24), (-0.35, 0.12, 1.2),
                    (0.4, 0.08, 1.2), (-0.05, 0.06, 1.25)):                                                # 흰 점
        for sgn in (-1, 1):
            sx, sz = R(u * k, sgn * v * k); sphere(m, sx, y + h * k, sz, 0.035 * k, BELLY, seg=5, rings=2)
    for u, v, back in ((0.42, 0.11, False), (0.42, -0.11, False), (-0.42, 0.11, True), (-0.42, -0.11, True)):  # 다리
        if back:
            pts = [P(u, v, 1.0), P(u - 0.05, v, 0.75), P(u - 0.14, v, 0.45), P(u - 0.06, v, 0.12), P(u - 0.05, v, 0.04)]
            rr = [0.11 * k, 0.08 * k, 0.045 * k, 0.04 * k, 0.045 * k]
        else:
            pts = [P(u, v, 0.98), P(u + 0.02, v, 0.7), P(u, v, 0.45), P(u + 0.01, v, 0.12), P(u + 0.02, v, 0.04)]
            rr = [0.09 * k, 0.065 * k, 0.045 * k, 0.038 * k, 0.045 * k]
        tube(m, pts, rr, col, n=7, cols=[col, col, col, SIKA_DARK, HOOF])
        hx, hz = R((pts[-1][0] - x) * 0 + 0, 0)
        m.box((pts[-1][0], y, pts[-1][2]), (0.1 * k, 0.05 * k, 0.07 * k), HOOF, yaw=yaw)
    neck0 = P(0.5, 0, 1.12)
    if graze:
        head_c, snout = P(0.95, 0, 0.32), P(1.12, 0, 0.12)
        neck = [neck0, P(0.68, 0, 0.95), P(0.85, 0, 0.6), P(0.93, 0, 0.4)]
    else:
        head_c, snout = P(0.78, 0, 1.68), P(1.02, 0, 1.6)
        neck = [neck0, P(0.6, 0, 1.3), P(0.7, 0, 1.5), P(0.76, 0, 1.62)]
    tube(m, neck, [0.15 * k, 0.12 * k, 0.1 * k, 0.09 * k], col, n=8)                                  # 목
    tube(m, [head_c - (snout - head_c) * 0.25, head_c, snout], [0.09 * k, 0.1 * k, 0.05 * k], col, n=8)  # 머리
    sphere(m, snout[0], snout[1], snout[2], 0.035 * k, HOOF, seg=6, rings=3)                         # 코
    fwd = (snout - head_c) / np.linalg.norm(snout - head_c)
    side = np.array([np.sin(yaw), 0, np.cos(yaw)])                                                  # 옆(v) 방향
    for sgn in (-1, 1):
        e = head_c + fwd * 0.03 * k + side * sgn * 0.085 * k + np.array([0, 0.03 * k, 0])
        sphere(m, e[0], e[1], e[2], 0.022 * k, HOOF, seg=5, rings=2)                                  # 눈
        base = head_c - fwd * 0.05 * k + side * sgn * 0.07 * k + np.array([0, 0.08 * k, 0])
        tip = base + side * sgn * 0.17 * k + np.array([0, 0.1 * k, 0]) - fwd * 0.04 * k
        w = np.cross(tip - base, side); w = w / (np.linalg.norm(w) + 1e-9) * 0.06 * k
        mid = (base + tip) / 2
        flat(m, [base, mid + w, tip, mid - w], col)                                                   # 귀
        flat(m, [base + side * sgn * 0.004, mid + w * 0.6 + side * sgn * 0.004, tip + side * sgn * 0.004,
                 mid - w * 0.6 + side * sgn * 0.004], hexcol("#e9b9a4"))
        if antlers:                                                                                    # 가지 뿔
            a0 = head_c - fwd * 0.02 * k + side * sgn * 0.04 * k + np.array([0, 0.09 * k, 0])
            a1 = a0 + np.array([0, 0.2 * k, 0]) + side * sgn * 0.08 * k - fwd * 0.05 * k
            a2 = a1 + np.array([0, 0.22 * k, 0]) + side * sgn * 0.04 * k - fwd * 0.1 * k
            tube(m, [a0, a1, a2], [0.025 * k, 0.02 * k, 0.008 * k], hexcol("#d8c7a6"), n=5)
            tube(m, [a1, a1 + fwd * 0.14 * k + np.array([0, 0.08 * k, 0])], [0.016 * k, 0.006 * k], hexcol("#d8c7a6"), n=5)
            mid2 = (a1 + a2) / 2
            tube(m, [mid2, mid2 - fwd * 0.12 * k + np.array([0, 0.1 * k, 0])], [0.014 * k, 0.005 * k], hexcol("#d8c7a6"), n=5)


def rabbit(m, x, y, z, yaw, col, scale=1.0, sit=True):
    """토끼: 동그란 몸, 머리, 긴 귀(안쪽 분홍), 솜뭉치 꼬리, 앞발·뒷발."""
    k = scale; R = frame(x, z, yaw)
    def P(u, v, h):
        px, pz = R(u * k, v * k); return np.array([px, y + h * k, pz])
    c = P(-0.02, 0, 0.2)
    ellipsoid(m, c, (0.24 * k, 0.2 * k, 0.17 * k), yaw - (0.0 if sit else 0), col, n=10, k=7)     # 몸
    hx = P(0.2, 0, 0.36); sphere(m, hx[0], hx[1], hx[2], 0.115 * k, col, seg=10, rings=5, sy=0.95)   # 머리
    for sgn in (-1, 1):
        ft = P(-0.12, sgn * 0.12, 0.0); ellipsoid(m, (ft[0], ft[1] + 0.04 * k, ft[2]), (0.13 * k, 0.045 * k, 0.05 * k), yaw, col, n=6, k=4)  # 뒷발
        fp = P(0.18, sgn * 0.06, 0.0); ellipsoid(m, (fp[0], fp[1] + 0.03 * k, fp[2]), (0.06 * k, 0.035 * k, 0.035 * k), yaw, col, n=6, k=4)  # 앞발
        e = P(0.3, sgn * 0.06, 0.39); sphere(m, e[0], e[1], e[2], 0.02 * k, EYE, seg=5, rings=2)             # 눈
        a, b = P(0.17, sgn * 0.05, 0.44), P(0.12, sgn * 0.1, 0.72)                                           # 귀
        tube(m, [a, (a + b) / 2 + np.array([0, 0.02 * k, 0]), b], [0.035 * k, 0.045 * k, 0.012 * k], col, n=6)
        inner = P(0.03, 0, 0) - P(0, 0, 0)
        tube(m, [a + inner * 0.8, (a + b) / 2 + inner * 1.2 + np.array([0, 0.02 * k, 0]), b + inner * 0.3],
             [0.018 * k, 0.026 * k, 0.006 * k], hexcol("#f0b4bd"), n=5)
    n_ = P(0.315, 0, 0.35); sphere(m, n_[0], n_[1], n_[2], 0.018 * k, hexcol("#e58a9a"), seg=5, rings=2)   # 코
    t_ = P(-0.26, 0, 0.24); sphere(m, t_[0], t_[1], t_[2], 0.06 * k, hexcol("#fbfbf8"), seg=6, rings=3)    # 꼬리
