"""송도 G타워를 코드로 만듭니다. (AI 생성 아님, 2026-12-10)

예전 모형(3D Warehouse 에서 받은 582 꼭짓점짜리 어두운 상자)을 바꾸려고, 사진과 설계 도면을 보고 새로 지었습니다.
참고: 해안건축(HAEAHN) G-Tower 작품 소개(Arch2O)의 사진·입면도·단면도·평면도, 그리고 여러 각도의 현장 사진.

G타워의 생김새 (도면·사진에서 읽은 것)
- 탑: 한 변 약 40 m 의 정사각형 평면, 33층, 벽이 그대로 올라가 평평한 지붕 145.8 m (갓·받침 없음, 날카로운 흰 테두리).
- 겉면: 층마다 은빛 루버 세 줄(굵은 줄 + 길이가 제각각으로 끊긴 얇은 줄 두 개, '바코드')과 회청색 유리. 벽마다 접힘 선이 지그재그로 지나가요.
  접힘 선 양쪽은 띠의 높이가 어긋나고, 덩어리마다 0~1.6 m 씩 앞뒤로 나와 모서리 선이 접힘 높이에서 들쭉날쭉해요.
  모서리에선 띠가 45°로 맞물려요.
  모서리 높이: 남쪽·북쪽 모서리 0·47·94·141 m, 동쪽·서쪽 모서리 25.6·72.6·119.7 m (입면도에서 잼).
- 접힘 선과 층 바닥선 사이의 삼각형 몇 개는 띠 없이 밝은 유리로 된 아트리움(최대 6층 높이)이에요.
- 맨 위 남쪽 모서리: 지붕에서 28층 전망대까지 비스듬히 파인 하늘정원(역경사, 깊이 약 25 m). 바닥은 나무 데크와 난간.
- 아래 동쪽 모서리: 접힘 선 아래는 들어간 유리 로비이고 굵은 V 기둥이 받쳐요.
- 맨 위 덩어리(하늘정원 천장 위)가 가장 많이 튀어나와, 기운 유리 천장이 그 덩어리의 밑면이에요.
- 저층: 북서쪽 문화동(56×34 m), 남서쪽 공공업무동(77×32 m) — 긴 벽은 흰 역삼각형 판(살짝 기욺, 작은 창 줄)과
  줄무늬 삼각형이 번갈아, 끝 벽은 흰 판 + 대각선 줄무늬 삼각형. 두 동 사이는 낮은 유리벽 위로 비스듬히 올라가는 유리 피라미드 콘코스(사진 10).
좌표: world.js 의 gtower center 기준 미터 (x = 동, z = 남). 바닥 윤곽은 world.js footprintMask(OSM)와 같아요.
사용: python tools/make_g_tower.py assets/g-tower/g-tower.glb
"""
import sys, numpy as np
from glbkit import Mesh, hexcol, mix, tree

m = Mesh(); rng = np.random.default_rng(11)
C = {k: hexcol(v) for k, v in dict(
    band="#d6d9d8", band2="#c4c9ca", band_lo="#b7bcbe", glass="#40525f", glass2="#3c4e5c",
    atrium="#96bfdf", atrium2="#a9cce6", mull="#d6dadb", frame="#e6e8e6", lobby="#8fb6d2",
    slab="#5b6670", roof="#a7abad", roof2="#95999c", deck="#a7835f", rail="#e9ecec", steel="#eef0ef",
    panel="#eceeec", panel2="#d6dada", slot="#3e4a56", railg="#9fb4c0", soffit="#34424e", planter="#9a9f9f", hedge="#5b8a45", solar="#7d8fa3", wroof="#c3c5c2",
    pyr="#9cc3dc", pyr2="#b3d2e6", pave="#cfcbc2", pave2="#bdb8ae", lawn="#86b45c", canopy="#f3f4f2").items()}

def P3(e, n, y): return np.array([e, y, -n], float)            # (동, 북, 높이) → 모형 좌표


# ── 볼록 다각형 자르기 ────────────────────────────────────────────────
def clip2(poly, a, b, c):
    """2D 다각형에서 a*u + b*y <= c 인 쪽만 남깁니다."""
    out = []; n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 1e-9: out.append(p)
        if (fp < -1e-9 and fq > 1e-9) or (fp > 1e-9 and fq < -1e-9):
            t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out

def clip_by(poly, conv):
    """poly 를 볼록 다각형 conv(반시계) 안쪽으로 자릅니다."""
    n = len(conv)
    for i in range(n):
        p, q = conv[i], conv[(i + 1) % n]
        # 반시계 다각형의 안쪽 = 변의 왼쪽. 바깥쪽(오른쪽)을 잘라냅니다.
        a, b = (q[1] - p[1]), -(q[0] - p[0])
        poly = clip2(poly, a, b, a * p[0] + b * p[1])
        if len(poly) < 3: return []
    return poly

def ccw(poly):
    s = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
    return poly if s > 0 else poly[::-1]

def area2(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2

def clip3(poly, nrm, c):
    """3D 다각형에서 nrm·p <= c 쪽만."""
    out = []; n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]; fp, fq = nrm @ p - c, nrm @ q - c
        if fp <= 1e-9: out.append(p)
        if (fp < -1e-9 and fq > 1e-9) or (fp > 1e-9 and fq < -1e-9):
            out.append(p + (q - p) * (fp / (fp - fq)))
    return out

def fan(pts, col):
    for k in range(1, len(pts) - 1): m.tri(pts[0], pts[k], pts[k + 1], col)


# ── 탑의 네 벽 ────────────────────────────────────────────────────────
S = 39.7; TH = np.radians(21.4); CEN = np.array([1.3, 6.55])
T = np.array([np.cos(TH), np.sin(TH)]); NO = np.array([np.sin(TH), -np.cos(TH)])      # 남쪽 벽을 따라가는 방향, 남쪽 벽 바깥 방향
CD = CEN - T * S / 2 + NO * S / 2; CC = CEN + T * S / 2 + NO * S / 2                # 남쪽(D)·동쪽(C) 모서리
CB = CEN + T * S / 2 - NO * S / 2; CA = CEN - T * S / 2 - NO * S / 2                # 북쪽(B)·서쪽(A) 모서리
H_ROOF = 141.0; H_TOP = 145.8; NFL = 33; FH = H_ROOF / NFL
HA = [0.0, 47.0, 94.0, 141.0]            # 남쪽(D)·북쪽(B) 모서리의 접힘 높이
HB = [25.6, 72.6, 119.7]                 # 동쪽(C)·서쪽(A) 모서리의 접힘 높이
DECK = HB[2]
Q_SKY = 25.0                             # 하늘정원이 서쪽 벽을 따라 파고드는 길이
# 접힘 선 사이 덩어리(칸)마다 바깥으로 나온 깊이(m). 사진에서 모서리 선이 접힘 높이마다 1~2 m 씩 들쭉날쭉해요.
# 맨 위 덩어리(하늘정원 천장 위)가 가장 많이 튀어나와 남쪽 모서리 위가 '얹힌 역삼각뿔'처럼 보여요.
OFF = [0.0, 0.2, 0.9, 1.1, 0.0, 0.0, 1.6]
LOBBY = {"S", "E"}                       # 동쪽 모서리 아래 들어간 유리 로비 (서쪽 모서리 아래는 유리 로비동이 붙어요)

class Face:
    def __init__(self, pl, pr):
        self.pl, self.pr = pl, pr; self.t = (pr - pl) / np.linalg.norm(pr - pl); self.o = np.array([self.t[1], -self.t[0]])
    def P(self, u, y, d=0.0):
        e = self.pl + self.t * u + self.o * d; return P3(e[0], e[1], y)

def Pm(f, u, y, d):
    """탑 벽의 점. 모서리(u = 0 또는 S)에 있는 점은 깊이만큼 옆으로 늘려 옆 벽과 45°로 딱 맞물리게 해요."""
    if u <= 1e-6: u -= d
    elif u >= S - 1e-6: u += d
    return f.P(u, y, d)

def zig_regions(left_is_a):
    """벽 하나의 지그재그 접힘 선이 나누는 칸들. 각 삼각형을 꼭짓점 높이에서 가로로 잘라 (아래, 위) 조각을 돌려줘요.
    돌려주는 값: [(k, 'lo'|'hi', 다각형[(u, y)])], k = 아래에서 몇 번째 칸(= 덩어리 번호)."""
    W = S; pts = []
    for i in range(4):
        pts.append((0.0 if left_is_a else W, HA[i]))
        if i < 3: pts.append((W if left_is_a else 0.0, HB[i]))
    out = []
    b0 = pts[1]
    out.append((0, "lo", ccw([(0.0, 0.0), (W, 0.0), b0])))
    for k in range(1, len(pts) - 1):
        p0, p1, p2 = pts[k - 1], pts[k], pts[k + 1]
        y = p1[1]; uo = p0[0]
        out.append((k, "lo", ccw([p0, p1, (uo, y)])))
        out.append((k, "hi", ccw([(uo, y), p1, p2])))
    pl, pz = pts[-2], pts[-1]                             # 맨 위: 마지막 접힘 선 위 ~ 지붕 끝(145.8 m)
    out.append((len(pts) - 1, "lo", ccw([pl, pz, (pz[0], H_TOP), (pl[0], H_TOP)])))
    return out, pts

FACES = [  # (왼쪽 모서리, 오른쪽 모서리, 왼쪽이 A 모서리?, 아트리움 칸들, 이름)
    (CD, CC, True, {(1, "hi"), (2, "hi")}, "S"),
    (CC, CB, False, {(1, "hi"), (3, "hi")}, "E"),
    (CB, CA, True, {(3, "hi"), (4, "hi")}, "N"),
    (CA, CD, False, {(2, "hi"), (4, "lo")}, "W"),
]

# 한 층(4.27 m) 안의 은빛 루버 세 줄: (아래, 위, 튀어나온 깊이, 색, 끊김(조각 길이 최소·최대, 틈 최소·최대)).
# 사진: 은색이 더 많고, 루버가 길이가 제각각인 조각으로 끊겨 '바코드'처럼 보여요.
LOUVERS = [(0.0, 1.55, 0.55, "band", None),
           (2.2, 2.8, 0.3, "band2", (14.0, 26.0, 1.5, 3.0)),
           (3.25, 3.85, 0.3, "band", (16.0, 30.0, 1.2, 2.5))]

def dashes(seed, spec):
    if spec is None: return [(-1.0, S + 1.0)]
    lo, hi, glo, ghi = spec; r = np.random.default_rng(seed); out = []; u = -1.0 - r.uniform(0, hi * 0.5)
    while u < S + 1:
        L = r.uniform(lo, hi); g = r.uniform(glo, ghi)
        if u + L < 3.0 or u + L + g > S - 3.0: out.append((u, S + 1.0)); break   # 모서리 3 m 안에는 틈을 두지 않아요
        out.append((u, u + L)); u += L + g
    return [(max(a, -1.0), b) for a, b in out if b > 0]

def extrude(face, poly, d0, d1, col_front, col_side, front=True):
    """벽면 위 (u, y) 다각형을 깊이 d0 → d1 상자로 세웁니다. 모서리 쪽 끝은 45°로 잘려 옆 벽과 맞물려요."""
    if front: fan([Pm(face, u, y, d1) for u, y in poly], col_front)
    for i in range(len(poly)):
        (u0, y0), (u1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if abs(u1 - u0) < 1e-6 and abs(y1 - y0) < 1e-6: continue
        cs = C["band_lo"] if (u1 > u0 + 1e-6 and abs(y1 - y0) < 1e-6) else col_side
        m.quad(Pm(face, u0, y0, d0), Pm(face, u1, y1, d0), Pm(face, u1, y1, d1), Pm(face, u0, y0, d1), cs)

def frame_edges(face, poly, d, w=0.85, h=1.0):
    for i in range(len(poly)):
        (u0, y0), (u1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if abs(u0 - u1) < 1e-6 and (u0 < 1e-6 or u0 > S - 1e-6): continue   # 모서리 세로변은 옆 벽이 덮어요
        m.beam(Pm(face, u0, y0, d), Pm(face, u1, y1, d), w, h, C["frame"])

def grid_lines(face, poly, d, du, dy, col, w=0.16, depth=0.12):
    """다각형 안에 가는 세로·가로 멀리언."""
    us = [p[0] for p in poly]; ys = [p[1] for p in poly]
    for u in np.arange(np.ceil(min(us) / du) * du, max(us), du):
        piece = clip_by([(u - w / 2, min(ys) - 1), (u + w / 2, min(ys) - 1), (u + w / 2, max(ys) + 1), (u - w / 2, max(ys) + 1)], poly)
        if len(piece) >= 3: fan([face.P(u, y, d + depth) for u, y in piece], col)
    for y in np.arange(np.ceil(min(ys) / dy) * dy, max(ys), dy):
        piece = clip_by([(min(us) - 1, y - w / 2), (max(us) + 1, y - w / 2), (max(us) + 1, y + w / 2), (min(us) - 1, y + w / 2)], poly)
        if len(piece) >= 3: fan([Pm(face, u, y, d + depth) for u, y in piece], col)

# 하늘정원(남쪽 모서리 D 위쪽을 파낸 사면체): 남쪽 벽에선 (D 119.7, C 119.7, D 141), 서쪽 벽에선 (D-25 m 119.7, D 119.7, D 141)
def sky_void_cut(face_name, poly):
    if face_name == "S":
        hole = ccw([(0.0, DECK), (S, DECK), (0.0, H_ROOF)])
    elif face_name == "W":
        hole = ccw([(S - Q_SKY, DECK), (S, DECK), (S, H_ROOF)])
    else:
        return [poly]
    if area2(clip_by(poly, hole)) < 1e-3: return [poly]
    out = []; inside = poly
    for i in range(len(hole)):
        p, q = hole[i], hole[(i + 1) % len(hole)]; a, b = (q[1] - p[1]), -(q[0] - p[0]); c = a * p[0] + b * p[1]
        outside = clip2(inside, -a, -b, -c)
        if len(outside) >= 3 and area2(outside) > 1e-3: out.append(outside)
        inside = clip2(inside, a, b, c)
        if len(inside) < 3: break
    return out

for fi, (pl, pr, left_a, atria, name) in enumerate(FACES):
    f = Face(pl, pr)
    regions, zz = zig_regions(left_a)
    for k, part, poly in regions:
        kind = k % 2; o = OFF[k]; off = 0.0 if kind == 0 else FH * 0.5
        if k == 0 and name in LOBBY:                                    # 로비: 들어간 유리 + 굵은 V 기둥
            hi = max(poly, key=lambda p: p[1]); other = max([p for p in poly if p[1] < 1e-6], key=lambda p: abs(p[0] - hi[0]))
            ui = S - 1.8 if hi[0] > 1 else 1.8
            gl = ccw([(other[0], 0.0), (ui, 0.0), (ui, hi[1] - 1.8 * hi[1] / S)])
            fan([f.P(u, y, -1.8) for u, y in gl], C["lobby"])
            grid_lines(f, gl, -1.8, 3.0, FH, C["mull"], w=0.18)
            m.quad(f.P(other[0], 0.0, -1.8), f.P(ui, hi[1] - 1.8 * hi[1] / S, -1.8), Pm(f, hi[0], hi[1], OFF[1] + 0.55), f.P(other[0], 0.0, OFF[1] + 0.55), C["band_lo"])
            m.beam(f.P(hi[0], 0.0, 0.0), f.P(hi[0], hi[1], 0.0), 1.5, 1.5, C["steel"])     # 모서리 기둥
            for uf in (0.38, 0.7):                                      # V 기둥 (굵게)
                u_top = other[0] + (hi[0] - other[0]) * uf; y_top = hi[1] * uf
                for du in (-3.6, 3.6):
                    m.beam(f.P(u_top + du, 0.0, 0.2), f.P(u_top, y_top - 0.6, 0.2), 1.0, 1.0, C["steel"])
            continue
        for piece in sky_void_cut(name, poly):
            if (k, part) in atria and area2(piece) > 1:                    # 아트리움: 밝은 유리 + 멀리언 + 흰 테두리
                fan([Pm(f, u, y, o - 0.45) for u, y in piece], C["atrium"])
                grid_lines(f, piece, o - 0.45, 2.95, FH, C["mull"], w=0.16)
                extrude(f, piece, o - 0.45, o, C["band2"], C["band2"], front=False)
                frame_edges(f, piece, o + 0.35)
                continue
            fan([Pm(f, u, y, o) for u, y in piece], C["glass"] if kind == 0 else C["glass2"])
            ys = [p[1] for p in piece]
            for fl in range(-1, NFL + 3):
                for li, (b0, b1, dep, cn, spec) in enumerate(LOUVERS):
                    y0, y1 = fl * FH + b0 + off, min(fl * FH + b1 + off, H_TOP)
                    if y1 <= y0 or y1 < min(ys) or y0 > max(ys): continue
                    for a, b in dashes(fi * 100000 + (fl + 5) * 100 + li * 10 + kind, spec):
                        seg = clip_by([(a, y0), (b, y0), (b, y1), (a, y1)], piece)
                        if len(seg) < 3 or area2(seg) < 0.02: continue
                        if dep > 0.45:
                            extrude(f, seg, o, o + dep, C[cn], mix(C[cn], C["band_lo"], 0.3))
                        else:                                       # 얇은 루버: 앞면만 (삼각형 아끼기)
                            fan([Pm(f, u, y, o + dep) for u, y in seg], C[cn])
    # 접힘 선: 덩어리 사이 턱(깊이 차이)과 흰 테두리
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        lo, hi = OFF[i], OFF[i + 1]
        if not (i == 0 and name in LOBBY) and abs(hi - lo) > 0.05:
            m.quad(Pm(f, *a, lo), Pm(f, *b, lo), Pm(f, *b, hi), Pm(f, *a, hi), C["frame"])
        dm = max(lo, hi) + 0.3
        m.beam(Pm(f, *a, dm), Pm(f, *b, dm), 0.6, 0.55, C["frame"])

# 지붕: 벽과 같은 높이에서 끝나는 평평한 지붕(갓·받침 없음), 날카로운 흰 테두리
fS = Face(CD, CC); fN = Face(CB, CA); o6 = OFF[6]
rf = [Pm(fS, 0, H_TOP - 0.3, o6), Pm(fS, S, H_TOP - 0.3, o6), Pm(fN, 0, H_TOP - 0.3, o6), Pm(fN, S, H_TOP - 0.3, o6)]
m.quad(*rf, C["roof"])
for pl, pr, *_ in FACES:
    f = Face(pl, pr); dc = o6 + 0.55 - 0.6
    m.beam(Pm(f, 0, H_TOP - 0.3, dc), Pm(f, S, H_TOP - 0.3, dc), 1.2, 0.6, C["frame"])
in_r = [P3(*(CEN + (p - CEN) * 0.7), 0) for p in (CD, CC, CB, CA)]      # 지붕 가운데 살짝 어두운 판(옥상 바닥 마감)
fan([np.array([p[0], H_TOP - 0.25, p[2]]) for p in in_r], C["roof2"])

# 하늘정원 안쪽: 데크 바닥, 비스듬한 유리 천장(가로 루버), 유리 난간, 낮은 화단
f_s = Face(CD, CC); f_w = Face(CA, CD)
D_deck = f_s.P(0, DECK); C_deck = f_s.P(S, DECK); Q_deck = f_w.P(S - Q_SKY, DECK); D_top = f_s.P(0, H_ROOF)
m.tri(D_deck, C_deck, Q_deck, C["deck"])
for k in range(1, 12):
    t = k / 12; a = D_deck + (C_deck - D_deck) * t; b = D_deck + (Q_deck - D_deck) * t
    m.beam(a + [0, 0.03, 0], b + [0, 0.03, 0], 0.12, 0.05, hexcol("#8c6b4c"))
m.tri(C_deck, Q_deck, D_top, C["soffit"])
nrm = np.cross(Q_deck - C_deck, D_top - C_deck); nrm /= np.linalg.norm(nrm)
if nrm[1] > 0: nrm = -nrm
for k in range(1, 12):
    y = DECK + (H_ROOF - DECK) * k / 12
    t = (y - DECK) / (H_ROOF - DECK)
    a = C_deck + (D_top - C_deck) * t; b = Q_deck + (D_top - Q_deck) * t
    m.beam(a + nrm * 0.15, b + nrm * 0.15, 0.25, 0.12, C["band2"])
for a, b in ((D_deck, C_deck), (D_deck, Q_deck), (D_deck, D_top)):            # 파인 자리 둘레 가는 흰 테두리
    m.beam(a, b, 0.45, 0.45, C["frame"])
m.beam(Q_deck + nrm * 0.3, D_top + nrm * 0.3, 0.9, 1.0, C["frame"])
cen_deck = (D_deck + C_deck + Q_deck) / 3
for a, b in ((D_deck, C_deck), (D_deck, Q_deck)):                         # 유리 난간 + 난간 안쪽 낮은 화단 (사진 8)
    L = np.linalg.norm(b - a); dr = (b - a) / L
    inw0 = cen_deck - (a + b) / 2; inw0[1] = 0; inw0 /= np.linalg.norm(inw0); ar, br = a + inw0 * 0.5, b + inw0 * 0.5
    m.quad(ar, br, br + [0, 1.0, 0], ar + [0, 1.0, 0], C["railg"])
    m.beam(ar + [0, 1.0, 0], br + [0, 1.0, 0], 0.08, 0.08, C["rail"])
    for s in np.arange(0, L + 0.01, 3.0): m.beam(ar + dr * s, ar + dr * s + [0, 1.0, 0], 0.07, 0.07, C["rail"])
    inw = cen_deck - (a + b) / 2; inw[1] = 0; inw -= dr * (inw @ dr); inw /= np.linalg.norm(inw)
    p0, p1 = a + dr * L * 0.08 + inw * 1.0, a + dr * L * 0.86 + inw * 1.0
    m.beam(p0 + [0, 0.35, 0], p1 + [0, 0.35, 0], 0.9, 0.7, C["planter"])
    m.beam(p0 + [0, 0.8, 0], p1 + [0, 0.8, 0], 0.75, 0.3, C["hedge"])


# ── 저층 두 동: 흰 접힌 판(역삼각형, 살짝 바깥으로 기욺)과 줄무늬 삼각형이 번갈아 ─────────────
# 사진: 긴 벽은 커다란 흰 역삼각형 판(윗부분에 작은 창 줄)과, 그 사이 은빛 띠·유리 줄무늬의 바로 선 삼각형이 번갈아 있어요.
# 끝 벽은 흰 판에 작은 창 줄이 있고, 한쪽 아래가 대각선으로 잘린 줄무늬 삼각형이에요.
WH = 19.5; WFH = WH / 4; LEAN = 0.8
WING_LOUVERS = [(0.0, 1.6, 0.45, "band"), (2.3, 2.75, 0.25, "band2"), (3.45, 3.9, 0.25, "band")]

def wall_bands(face, piece, L):
    fan([face.P(u, y, 0.0) for u, y in piece], C["glass"])
    ys = [p[1] for p in piece]
    for fl in range(0, int(WH / WFH) + 1):
        for b0, b1, dep, cn in WING_LOUVERS:
            y0, y1 = fl * WFH + b0, min(fl * WFH + b1, WH)
            if y1 <= y0 or y1 < min(ys) or y0 > max(ys): continue
            seg = clip_by([(-1, y0), (L + 1, y0), (L + 1, y1), (-1, y1)], piece)
            if len(seg) < 3 or area2(seg) < 0.02: continue
            q = [(u - dep if u <= 1e-6 else (u + dep if u >= L - 1e-6 else u), y) for u, y in seg]
            if dep > 0.4:
                fan([face.P(u, y, dep) for u, y in q], C[cn])
                for i in range(len(q)):
                    (u0, yy0), (u1, yy1) = q[i], q[(i + 1) % len(q)]
                    cs = C["band_lo"] if (u1 > u0 + 1e-6 and abs(yy1 - yy0) < 1e-6) else mix(C[cn], C["band_lo"], 0.3)
                    m.quad(face.P(u0, yy0, 0), face.P(u1, yy1, 0), face.P(u1, yy1, dep), face.P(u0, yy0, dep), cs)
            else:
                fan([face.P(u, y, dep) for u, y in q], C[cn])

def flat_windows(face, poly, d, rows, w=2.0, h=0.9, step=4.4, margin=1.0):
    """평평한 흰 벽에 작은 창 줄. 다각형 안에 다 들어가는 창만."""
    us = [p[0] for p in poly]
    for yr in rows:
        for u in np.arange(min(us) + margin, max(us) - w - margin + 0.01, step):
            r = [(u - margin, yr - margin), (u + w + margin, yr - margin), (u + w + margin, yr + h + margin), (u - margin, yr + h + margin)]
            if abs(area2(clip_by(r, poly)) - area2(r)) > 1e-3: continue
            fan([face.P(uu, yy, d) for uu, yy in [(u, yr), (u + w, yr), (u + w, yr + h), (u, yr + h)]], C["slot"])

def panel_windows(pa, o0, o1, nn, rows, w=1.8, h=0.9, step=3.4):
    """기운 흰 역삼각형 판의 윗부분 창 줄."""
    hz = (o1 - o0) / np.linalg.norm(o1 - o0); mid = (o0 + o1) / 2
    half = np.linalg.norm(o1 - o0) * (min(rows) / WH) / 2 - 2.5                # 두 줄 모두 아래(좁은) 줄 개수에 맞춰 위아래 가지런히
    n = int((2 * half - w) // step) + 1
    if n <= 0: return
    s0 = -((n - 1) * step + w) / 2
    for yr in rows:
        c0 = pa + (mid - pa) * (yr / WH)
        for j in range(n):
            s = s0 + j * step; cA = pa + (mid - pa) * ((yr + h) / WH)
            q = [c0 + hz * s, c0 + hz * (s + w), cA + hz * (s + w), cA + hz * s]
            fan([p + nn * 0.06 for p in q], C["slot"])

def wing(base, n_white, diag):
    """base: 바닥 꼭짓점 (동, 북) 반시계. n_white: {긴 벽 번호: 흰 역삼각형 개수}. diag: {끝 벽 번호: +1/-1 줄무늬 삼각형 방향}."""
    n = len(base); roof = []
    for i in range(n):
        f = Face(np.array(base[i], float), np.array(base[(i + 1) % n], float)); L = np.linalg.norm(f.pr - f.pl)
        roof.append(f.P(0, WH))
        out3 = np.array([f.o[0], 0, -f.o[1]])
        if i in n_white:
            k = n_white[i]; w = L / k; mids = [w * (j + 0.5) for j in range(k)]
            stripes = [[(0, 0), (mids[0], 0), (0, WH)]] + [[(mids[j], 0), (mids[j + 1], 0), (w * (j + 1), WH)] for j in range(k - 1)] \
                + [[(mids[-1], 0), (L, 0), (L, WH)]]
            for p in stripes: wall_bands(f, ccw(p), L)
            for j in range(k):
                pa = f.P(mids[j], 0.0, 0.1); t0, t1 = f.P(w * j, WH, 0.0), f.P(w * (j + 1), WH, 0.0)
                o0, o1 = f.P(w * j, WH, LEAN), f.P(w * (j + 1), WH, LEAN)
                m.tri(pa, o1, o0, C["panel"])                                   # 기운 흰 판
                m.tri(pa, t0, o0, C["panel"]); m.tri(pa, o1, t1, C["panel"])  # 판과 벽 사이 좁은 옆면
                nn = np.cross(o1 - pa, o0 - pa); nn /= np.linalg.norm(nn)
                if nn @ out3 < 0: nn = -nn
                panel_windows(pa, o0, o1, nn, (WH - 4.6, WH - 7.6))
                m.quad(t0, t1, o1, o0, C["wroof"])
                m.beam(o0 + [0, 0.2, 0], o1 + [0, 0.2, 0], 0.45, 0.4, C["frame"])
        else:
            sa = 0.2 * L
            if diag.get(i, 1) > 0:
                white = ccw([(0, 0), (sa, 0), (L, WH), (0, WH)]); st = ccw([(sa, 0), (L, 0), (L, WH)])
            else:
                white = ccw([(L - sa, 0), (L, 0), (L, WH), (0, WH)]); st = ccw([(0, 0), (L - sa, 0), (0, WH)])
            fan([f.P(u, y, 0.25) for u, y in white], C["panel"])
            wall_bands(f, st, L)
            flat_windows(f, white, 0.31, (6.0, 9.8, 13.6, 16.6))
    fan(roof, C["wroof"])
    for i in range(n):
        m.beam(roof[i] + [0, 0.3, 0], roof[(i + 1) % n] + [0, 0.3, 0], 0.45, 0.6, C["frame"])
    # 옥상 태양광 판 줄 (위성 사진): 첫 벽 방향으로 길게, 성기게
    t0 = np.array(base[1], float) - np.array(base[0], float); t0 /= np.linalg.norm(t0); n0 = np.array([-t0[1], t0[0]])
    org = np.array(base[0], float)
    loc = ccw([((np.array(p) - org) @ t0, (np.array(p) - org) @ n0) for p in base])
    cu = np.mean([p[0] for p in loc]); cv = np.mean([p[1] for p in loc])
    inset = [(cu + (u - cu) * 0.74, cv + (v - cv) * 0.7) for u, v in loc]
    vs = [p[1] for p in inset]
    def W2(u, vv, y):
        e = org + t0 * u + n0 * vv; return P3(e[0], e[1], y)
    for v in np.arange(min(vs) + 1.5, max(vs) - 1.5, 5.0):
        seg = clip_by([(-500, v), (500, v), (500, v + 2.1), (-500, v + 2.1)], ccw(inset))
        if len(seg) < 3: continue
        u0, u1 = min(p[0] for p in seg) + 0.6, max(p[0] for p in seg) - 0.6
        if u1 - u0 < 3: continue
        for ua in np.arange(u0, u1 - 1.0, 9.0):
            ub = min(ua + 8.6, u1)
            m.quad(W2(ua, v, WH + 0.4), W2(ub, v, WH + 0.4), W2(ub, v + 1.8, WH + 1.0), W2(ua, v + 1.8, WH + 1.0), C["solar"])

# 문화동 (북서쪽, 56×34 m) — 반시계: 남동 긴 변 → 북동 끝 → 북서 긴 변 → 남서 끝
NE = [(-22.4, 28.0), (14.1, 70.7), (-12.0, 93.0), (-48.0, 50.3)]
wing(NE, {0: 2, 2: 2}, {1: 1, 3: -1})
# 공공업무동 (남서쪽, 77×32 m) — 반시계: 동쪽 긴 변 → 북쪽 끝 → 서쪽 긴 변 → 남쪽 끝
SW = [(-12.0, -59.7), (-41.4, 11.9), (-71.3, -0.4), (-42.4, -72.1)]
wing(SW, {0: 3, 2: 3}, {1: -1, 3: 1})


# ── 유리 피라미드 로비(메인 콘코스): 두 동과 탑 사이 ─────────────────────────────
# 사진 10: 앞쪽은 낮은 유리벽(약 4 m)과 납작한 입구 차양, 그 위로 큰 유리면들이 탑·동 쪽으로 비스듬히 올라가는
# 낮은 수정 모양 피라미드. 면 사이 접힘 선이 하나 있고, 유리는 가로·경사 방향 격자예요. 앞에 가는 깃대 줄.
F0, F1, F2, F3, F4 = np.array([-41.4, 11.9]), np.array([-36.2, 39.8]), np.array([-22.4, 28.0]), CA.copy(), np.array([-30.5, 6.0])
fd = (F1 - F0) / np.linalg.norm(F1 - F0); ow = np.array([-fd[1], fd[0]])          # 앞면 방향, 바깥(서쪽)
EAVE = 4.0
R1, R2 = P3(-27.6, 18.6, 17.5), P3(-29.6, 30.4, 15.0)                              # 탑 쪽, 문화동 쪽 꼭짓점
def E(p, h=EAVE): return P3(*p, h)

def low_wall(p, q):
    """피라미드 아래 둘레의 낮은 유리벽: 세로 멀리언 + 위 테두리."""
    A0, B0, B1, A1_ = P3(*p, 0), P3(*q, 0), E(q), E(p)
    m.quad(A0, B0, B1, A1_, C["pyr"])
    nn = np.cross(B0 - A0, A1_ - A0); nn /= np.linalg.norm(nn); L = np.linalg.norm(q - p)
    for t in np.arange(1.8, L, 1.8) / L:
        x = A0 + (B0 - A0) * t; m.quad(x - (B0 - A0) / L * 0.07 + nn * 0.06, x + (B0 - A0) / L * 0.07 + nn * 0.06,
                                         x + (B0 - A0) / L * 0.07 + nn * 0.06 + [0, EAVE, 0], x - (B0 - A0) / L * 0.07 + nn * 0.06 + [0, EAVE, 0], C["mull"])
    m.beam(A1_, B1, 0.45, 0.45, C["steel"])

def roof_facet(a, b, c):
    """기운 유리면: 가로줄(높이마다) + 경사 방향 줄, 굵은 철골 테두리."""
    m.tri(a, b, c, C["pyr2"])
    nn = np.cross(b - a, c - a); nn /= np.linalg.norm(nn)
    if nn[1] < 0: nn = -nn
    pl = []
    cen = (a + b + c) / 3
    for p, q in ((a, b), (b, c), (c, a)):
        inward = np.cross(nn, q - p); inward /= np.linalg.norm(inward)
        if inward @ (cen - p) < 0: inward = -inward
        pl.append((-inward, -(inward @ p)))
    def strip(poly):
        for nv, cv in pl:
            poly = clip3(poly, nv, cv)
            if len(poly) < 3: return
        fan([v + nn * 0.07 for v in poly], C["mull"])
    ys = [a[1], b[1], c[1]]
    for y in np.arange(np.ceil(min(ys) / 1.9) * 1.9, max(ys), 1.9):             # 가로줄
        hz = np.cross(nn, [0, 1.0, 0]); hz /= np.linalg.norm(hz); g = np.cross(hz, nn)
        o = cen + g * ((y - cen[1]) / g[1]) if abs(g[1]) > 1e-3 else cen
        strip([o - hz * 80 - g * 0.09, o + hz * 80 - g * 0.09, o + hz * 80 + g * 0.09, o - hz * 80 + g * 0.09])
    hz = np.cross(nn, [0, 1.0, 0]); hz /= np.linalg.norm(hz); g = np.cross(hz, nn)
    ss = [hz @ v for v in (a, b, c)]
    for sv in np.arange(np.ceil(min(ss) / 2.4) * 2.4, max(ss), 2.4):            # 경사 방향 줄
        o = cen + hz * (sv - hz @ cen)
        strip([o - hz * 0.08 - g * 80, o + hz * 0.08 - g * 80, o + hz * 0.08 + g * 80, o - hz * 0.08 + g * 80])
    for p, q in ((a, b), (b, c), (c, a)): m.beam(p, q, 0.5, 0.5, C["steel"])

for p, q in ((F4, F0), (F0, F1), (F2, F3), (F3, F4)): low_wall(p, q)
for tri_ in ((E(F0), E(F1), R2), (E(F0), R2, R1), (E(F4), E(F0), R1), (E(F1), E(F2), R2), (E(F2), R1, R2),
             (E(F2), E(F3), R1), (E(F3), E(F4), R1)):
    roof_facet(*tri_)
# 입구: 앞면 가운데 납작한 상자 차양과 기둥
Am = F0 + (F1 - F0) * 0.5; yaw = np.arctan2(fd[1], fd[0])
m.box(tuple(P3(*(Am + ow * 2.2), 3.7)), (11.0, 0.7, 4.4), C["frame"], yaw=yaw)
for kk in (-1, 1): m.beam(P3(*(Am + ow * 4.0 + fd * kk * 4.8), 0.0), P3(*(Am + ow * 4.0 + fd * kk * 4.8), 3.7), 0.3, 0.3, C["steel"])
# 깃대: 유리벽에서 떨어진 앞마당에 한 줄
for kk, t in enumerate(np.linspace(0.1, 0.9, 7)):
    q = F0 + (F1 - F0) * t + ow * (14.0 + 1.5 * (kk % 2))
    m.beam(P3(*q, 0.0), P3(*q, 12.0), 0.16, 0.16, C["steel"])
    if kk in (2, 3, 4): m.quad(P3(*q, 11.6), P3(*(q + fd * 1.6), 11.6), P3(*(q + fd * 1.6), 10.4), P3(*q, 10.4), hexcol(["#2f6fb5", "#e9c33a", "#3c8ed0"][kk - 2]))
PB = [tuple(F4), tuple(F0), tuple(F1), tuple(F2), tuple(F3)]

# ── 마당: 건물 둘레 돌 포장, 흰 물결 그늘막, 소나무 ─────────────────────────
def ring(base, d, y, col):
    c = np.mean(base, axis=0); pts = [np.array(p) + (np.array(p) - c) / np.linalg.norm(np.array(p) - c) * d for p in base]
    fan([P3(*p, y) for p in pts], col)
ring(NE, 5.0, 0.07, C["pave"]); ring(SW, 5.0, 0.08, C["pave"])
ring([tuple(CD), tuple(CC), tuple(CB), tuple(CA)], 9.0, 0.06, C["pave"])
ring(PB, 9.0, 0.09, C["pave2"])
sp = [CEN + NO * (S / 2 + 8) - T * 24, CEN + NO * (S / 2 + 8) + T * 26, CEN + NO * (S / 2 + 34) + T * 26, CEN + NO * (S / 2 + 34) - T * 24]
fan([P3(*p, 0.05) for p in sp], C["pave2"])
# 남쪽 앞마당의 흰 물결 그늘막 (사진의 하얀 파도 모양 쉼터)
for row in range(2):                                                     # 흰 물결 그늘막: 줄마다 이어진 띠 하나가 비틀리며 물결쳐요(옆에서 보면 렌즈 사슬)
    base = CEN + NO * (S / 2 + 15 + row * 9.0) - T * 20 + T * row * 4
    us = np.linspace(0, 34, 69); per = 8.5
    def edge(u, sgn):
        th = 2 * np.pi * u / per; q = base + T * u
        return P3(*(q + NO * sgn * 1.3 * np.sin(th)), 4.0 + sgn * 0.9 * np.cos(th))
    for u0, u1 in zip(us[:-1], us[1:]):
        m.quad(edge(u0, -1), edge(u1, -1), edge(u1, 1), edge(u0, 1), C["canopy"])
    for u in np.arange(per / 4, 34, per / 2):
        q = base + T * u
        m.beam(P3(*q, 0.0), P3(*q, 4.0), 0.18, 0.18, C["steel"])
for k in range(9):                                                       # 소나무 줄
    p = CEN + NO * (S / 2 + 10) + T * (S / 2 + 6 + (k % 3) * 5.5) + NO * (k // 3) * 6
    tree(m, p[0], -p[1], rng, kind="korpine", h=rng.uniform(6, 8))
for k in range(6):
    p = CEN - NO * (S / 2 + 8) + T * (-10 + k * 8)
    tree(m, p[0], -p[1], rng, kind="round", h=rng.uniform(6, 7.5))

m.p = [np.array([p[0], max(p[1], 0.0), p[2]], float) for p in m.p]                                       # 비스듬한 기둥 끝이 땅 밑으로 내려가지 않게
m.save(sys.argv[1] if len(sys.argv) > 1 else "g-tower.glb", "g-tower")
