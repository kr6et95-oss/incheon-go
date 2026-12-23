"""개항장 거리(신포로23번길)와 인천아트플랫폼, 인천역을 실제 자리·실제 크기로 짓습니다. (AI 생성 아님, 2026-12-23)

make_walk_chinatown.py 가 불러 써요. 지도 모형과 같은 코드(make_daebul_hotel · make_art_platform · make_incheon_station)를
실제 자리에 그대로 세워, 지도에서 본 모습과 걸어서 보는 모습이 같아요.
  - 인천개항박물관(신포로23번길 89): OSM way 469382592 (앞 16.0 m × 깊이 12 m). 구글 지도 표시와 6 m 안에서 맞아요.
    생김새: 인천투어 · 한국박물관협회 사진(모양 참고만) — 낮은 화강석 단층, 가운데 현관채의 무지개문(주황빛 나무 문짝),
    위로 구멍 뚫린 난간벽, 가운데 큰 돔과 양옆 작은 돔.
  - 대불호텔 전시관(신포로23번길 101) · 제물포구 생활사 전시관: 구글 지도 표시(37.473663, 126.619891). 길 모퉁이의 빈 마당 옆이에요.
    생활사 전시관은 검은 쇠틀 사이에 벽돌 벽과 옛 사진 판(그림 없이 색 판)이 번갈아 있는 2층 건물 (제물포문화재단 · 인천투어 사진 참고만).
  - 인천아트플랫폼: OSM 건물 13채 자리 그대로 (tools/ref/art-platform-osm.json).
  - 땅: 원래 높이 자료(SRTM 30 m)에는 창고 지붕이 섞여 골목이 3 m 넘게 솟아 있었어요. 바닷가를 메운 평지라서 고르게 폈어요.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, hexcol, mix
from figures import standing_person, lathe, sphere, tube, SKIN, HAIR
import make_daebul_hotel as HOTEL
import make_art_platform as ART
import make_incheon_station as STA

# ── 거리 좌표: s = 신포로23번길을 따라 남동쪽, t = 길에서 남서쪽(바다 쪽)으로 ──────────────────
O = np.array([161.0, 185.0]); S = np.array([.8296, .5584]); T = np.array([-.5584, .8296])
def st(x, z): x, z = np.asarray(x, float) - O[0], np.asarray(z, float) - O[1]; return x * S[0] + z * S[1], x * T[0] + z * T[1]
def xz(s, t): return O + S * s + T * t
def _ss(a, b, v): v = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1); return v * v * (3 - 2 * v)

ART_C = np.array([(126.619999 - 126.618) * 88340, (37.4755 - 37.472922) * 110980])      # 지도 모형의 가운데
Y_ART = .34                                                                              # 단지 마당 높이
WALL_T = 40.3                                                                            # 뒷길(제물량로232번안길) 가장자리의 축대
Y23 = ([-12, 0, 60, 100, 142], [8.45, 8.25, 7.95, 7.25, 6.55]); YL = ([-6, 60, 131, 148], [3.2, 2.8, 2.05, 1.9])
MESH = False   # 땅 그물(2.5 m 칸)을 만드는 동안만 True: 축대 높낮이를 축대 안쪽으로 물려, 그물 비탈이 축대 앞으로 불룩 나오지 않게
def level(h, x, z):
    """개항장 거리 둘레의 땅을 고르게 펴요 (h = 원래 높이)."""
    s, t = st(x, z); k = np.flatnonzero((s > -14) & (s < 152) & (t > -12) & (t < 124))
    if not len(k): return h
    s, t = s[k], t[k]; y23, yl = np.interp(s, *Y23), np.interp(s, *YL)
    q = 3.4 * (s < 37.2) if MESH else 0.0; y = y23 + (yl - y23) * _ss(24.9 - q, 33.0 - q, t); q = 3.0 if MESH else 0.0; y = y + (Y_ART - y) * _ss(WALL_T + .1 + q, WALL_T + 1.0 + q, t)
    w = _ss(10.6, 13.0, s) if MESH else _ss(8.2, 9.0, s); yw = np.interp(t, [-20, 0, 16, 37, 60, 76, 112], [10.4, 8.25, 6.5, 3.2, 1.2, .34, .1]); y = yw + (y - yw) * w      # 서쪽 비탈길(제물량로232번길)
    a = _ss(-13, -6, s) * (1 - _ss(136, 150, s)) * _ss(-11, -4, t) * (1 - _ss(111.5, 122, t))
    h = h.copy(); h[k] += (y - h[k]) * a
    return h

# ── 자리 ─────────────────────────────────────────────────────────
HOTEL_C = (15.6, 14.3)                                                                   # 호텔 가운데 (s, t): 앞벽이 길 가운데에서 6.3 m
def _rect(s0, s1, t0, t1): return np.array([xz(s0, t0), xz(s1, t0), xz(s1, t1), xz(s0, t1)])
HOTEL_LOT = _rect(6.8, 21.9, 3.4, 24.0)
LIFE = (22.7, 36.2, 5.9, 19.5)                                                           # 생활사 전시관 (s0, s1, t0, t1)
LIFE_LOT = _rect(22.0, 36.8, 3.6, 21.0)
ART_LOT = _rect(ART_C @ S - O @ S - 62.8, ART_C @ S - O @ S + 62.8, WALL_T, ART_C @ T - O @ T + 36.6)
def art_xz(X, Z): return ART_C + np.array(ART.to_world(X, Z))
def art_boxes(pad=0.0): return [np.array([art_xz(x, z) for x, z in ((x0 - pad, z0 - pad), (x1 + pad, z0 - pad), (x1 + pad, z1 + pad), (x0 - pad, z1 + pad))]) for x0, x1, z0, z1 in ART.BUILDINGS]
STA_C = np.array([(126.61698 - 126.618) * 88340, (37.4755 - 37.47586) * 110980])
def sta_xz(u, w): return STA_C + np.array(STA.to_world(u, w))
def reserve(G):
    """길가 집을 채우기 전에 땅을 잡아 둬요."""
    for P in (HOTEL_LOT, LIFE_LOT, ART_LOT, np.array([sta_xz(*p) for p in ((STA.WW, STA.NN), (STA.EF, STA.NN), (STA.EF, STA.SS), (STA.WW, STA.SS))])): G["mark_poly"](P)

def lots(G):
    """이름난 건물 자리 (멀리서 상자로 보일 때와 이웃집이 겹치지 않게 할 때 써요)."""
    L = [("대불호텔", _rect(9.6, 21.6, 6.2, 22.4)), ("생활사전시관", _rect(LIFE[0], LIFE[1], LIFE[2], LIFE[3])), ("인천역", np.array([sta_xz(*p) for p in ((STA.WW, STA.CN), (STA.EF, STA.CN), (STA.EF, STA.CS), (STA.WW, STA.CS))]))] + [("아트플랫폼", P) for P in art_boxes()]
    for _, P in L: G["mark_poly"](P, G["BOCC"])
    return L
def _join(dst, src, c, y):
    """지도 방향(x 동 · z 남) 그대로인 조각을 땅 자리로 옮겨 붙여요."""
    n = len(dst.p); P = np.asarray(src.p, float) + np.array([c[0], y, c[1]]); dst.p += list(P); dst.c += list(src.c); dst.i += [n + int(k) for k in src.i]
def _turn(M, c, s):
    P = np.array(M.p, float); x = c * P[:, 0] - s * P[:, 2]; z = s * P[:, 0] + c * P[:, 2]; P[:, 0], P[:, 2] = x, z; M.p = list(P)

# ── 인천개항박물관 ─────────────────────────────────────────────────
def museum(G, P):
    m, MD, slab, H1, SIGNS, SPOT = (G[k] for k in ("m", "MD", "slab", "H1", "SIGNS", "SPOT")); place = G["place"]
    a, b, nn, L = G["edge_facing_road"](P, "신포로23번길"); mid = (a + b) / 2; y0 = H1(*(mid + nn * 2.2)); yaw = math.atan2(nn[0], nn[1]); w, h = L / 2, 5.0
    c0, c1, c2, c3 = (hexcol(v) for v in ("#b8aa94", "#ac9e88", "#c2b5a0", "#a4967f")); BL, trim, trim2, joint = (c0, c1, c2, c3, c0, c1), hexcol("#c9beab"), hexcol("#b5a994"), hexcol("#8b7f6c")
    dark, slate, slate2, dome, dome2 = (hexcol(v) for v in ("#2b2a28", "#4b4f50", "#565a5b", "#4d5752", "#5d6862")); wood, wood2 = hexcol("#b4532a"), hexcol("#8c3d1f")
    lo = min(H1(*p) for p in P) - 1.0 - y0; hh = lambda *k: abs(math.sin(k[0] * 12.9898 + k[1] * 78.233 + (k[2] if len(k) > 2 else 0) * 37.7)) % 1
    def ashlar(M, u0, u1, z, cuts, seed, y1=h, bottom=0.0):
        """돌쌓기 벽: 줄마다 어긋난 큰 돌, 줄눈은 살짝 들어가 어두워요."""
        rh = .50
        for r in range(int(math.floor(bottom / rh)), int(math.ceil(y1 / rh))):
            ya, yb = max(bottom, r * rh), min(y1, (r + 1) * rh); u = u0 - (.55 if r % 2 else 0) - .2 * hh(r, seed)
            if yb - ya < .05: continue
            while u < u1:
                v = u + .95 + .5 * hh(r, round(u, 2), seed); xs = [max(u, u0) + .012, min(v, u1) - .012]; u = v
                if xs[1] - xs[0] < .05: continue
                segs = [xs]
                for ca, cb, cy0, cy1 in cuts:
                    if cy0 < yb - .01 and cy1 > ya + .01: segs = [q for sg in segs for q in ([sg[0], min(sg[1], ca)], [max(sg[0], cb), sg[1]]) if q[1] - q[0] > .04]
                col = BL[int(hh(r, round(v, 2), seed + 3) * 5.99)]
                for sg in segs: M.quad((sg[0], ya + .012, z), (sg[1], ya + .012, z), (sg[1], yb - .012, z), (sg[0], yb - .012, z), mix(col, trim, .25 * hh(r, round(v, 2), seed + 7)))
    # 몸채: 네 벽 속살(줄눈 색)과 돌
    poly = [np.asarray(p, float) for p in P]; ctr = P.mean(0)
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]; d = (q - p) / np.hypot(*(q - p)); n_ = np.array([-d[1], d[0]])
        if n_ @ ((p + q) / 2 - ctr) < 0: p, q, n_ = q, p, -n_
        front = abs(n_ @ nn - 1) < .02; lw = np.hypot(*(q - p)) / 2; F = Mesh()
        slab(F, -lw, lw, lo, h + 1.0, -.45, 0, joint, top=trim2, back=True)
        wins = [s_ * u for s_ in (-1, 1) for u in (3.45, 5.15, 6.85)] if front else [(-lw + 2 * lw * (k + .5) / max(2, int(lw / 1.4))) for k in range(max(2, int(lw / 1.4)))]
        cuts = [(u - .62, u + .62, 1.35, 3.85) for u in wins] + ([(-2.3, 2.3, -1, 9)] if front else [])
        ashlar(F, -lw, lw, .03, cuts, i * 5 + 1, bottom=.0); slab(F, -lw - .06, lw + .06, lo, .62, 0, .12, trim2, top=trim)
        for u in wins:                                                                                # 좁고 긴 창: 돌 테 · 쇠창살 · 돌 창턱
            for a0, a1, b0, b1, d_ in ((u - .62, u - .46, 1.35, 3.6, .09), (u + .46, u + .62, 1.35, 3.6, .09), (u - .68, u + .68, 3.6, 3.86, .13), (u - .72, u + .72, 1.17, 1.35, .17)): slab(F, a0, a1, b0, b1, 0, d_, trim)
            slab(F, u - .46, u + .46, 1.35, 3.6, 0, .012, hexcol("#33424a"), sides=False, top=False, bottom=False)
            for k in range(7): x_ = u - .4 + k * .8 / 6; F.beam((x_, 1.35, .06), (x_, 3.6, .06), .022, .022, dark)
            for y_ in (1.75, 2.5, 3.25): F.beam((u - .46, y_, .062), (u + .46, y_, .062), .03, .02, dark)
            if front: slab(F, u - .3, u + .3, .12, .42, .12, .13, dark, sides=False, top=False, bottom=False)   # 마루 밑 바람구멍
        for y_, dd, t_ in ((4.12, .1, .12), (4.72, .2, .16), (4.88, .34, .16)): slab(F, -lw - dd, lw + dd, y_, y_ + t_, 0, dd, trim if t_ < .15 else trim2, top=trim)
        for k in range(int(2 * lw / .3)): u = -lw + .15 + k * .3; slab(F, u - .07, u + .07, 4.58, 4.72, 0, .14, trim, top=False)            # 처마 톱니
        slab(F, -lw, lw, 5.04, 5.2, -.1, .1, trim); slab(F, -lw - .05, lw + .05, 5.86, 6.02, -.4, .16, trim2, top=trim)      # 난간벽: 동그란 구멍이 줄지어 뚫려 있어요
        nh = max(3, int(2 * lw / .62))
        for k in range(nh):
            u = -lw + 2 * lw * (k + .5) / nh
            if front and abs(u) < 2.2: continue
            G["disc"](F, (u, 5.53, .035), (0, 0, 1), .235, trim, n=14); G["disc"](F, (u, 5.53, .05), (0, 0, 1), .16, dark, n=12)
        for s_ in (-1, 1): slab(F, s_ * (lw - .32) - .34, s_ * (lw - .32) + .34, 5.04, 6.2, -.5, .14, trim2, top=trim, back=True)            # 모서리 돌기둥 머리
        c_ = (p + q) / 2; place(m, F, c_[0], y0, c_[1], math.atan2(n_[0], n_[1]))
    # 검은 기와 지붕(모임지붕)과 돔
    R = Mesh(); dp = 12.0; e = .5; w2 = w - e; zf, zb = -e, -dp + e; yr = 7.35; rx = w2 - 4.0; zm = (zf + zb) / 2
    for a_, b_, c_, d_, k in (((-w2, 5.3, zf), (w2, 5.3, zf), (rx, yr, zm), (-rx, yr, zm), 0), ((w2, 5.3, zb), (-w2, 5.3, zb), (-rx, yr, zm), (rx, yr, zm), 1)):
        a_, b_, c_, d_ = (np.array(v, float) for v in (a_, b_, c_, d_)); N_ = 22
        for j in range(N_): f, g = j / N_, (j + 1) / N_; R.quad(a_ + (b_ - a_) * f, a_ + (b_ - a_) * g, d_ + (c_ - d_) * g, d_ + (c_ - d_) * f, slate if j % 2 else slate2)
    for s_ in (-1, 1):
        q0, q1 = (s_ * w2, 5.3, zf), (s_ * w2, 5.3, zb); R.tri(q1 if s_ < 0 else q0, q0 if s_ < 0 else q1, (s_ * rx, yr, zm), slate)
    R.beam((-rx, yr + .06, zm), (rx, yr + .06, zm), .22, .16, hexcol("#3a3d3e"))
    def cupola(x, z, r, y, ht, seg=24):
        """납빛 돔: 둥근 받침, 골이 진 양파꼴 지붕, 뾰족한 꼭지."""
        lathe(R, x, z, [(r * 1.12, y - 2.4), (r * 1.12, y - .1), (r * 1.2, y - .06), (r * 1.2, y + .1), (r * 1.04, y + .14)], trim2, seg=seg)
        lathe(R, x, z, [(r * 1.04, y + .12), (r * 1.06, y + ht * .14), (r * .99, y + ht * .34), (r * .82, y + ht * .52), (r * .56, y + ht * .68), (r * .28, y + ht * .79), (r * .1, y + ht * .86)], dome, seg=seg)
        prof = [(1.075, .13), (1.01, .34), (.84, .525), (.58, .69), (.3, .80)]
        for k in range(8):
            a_ = k * math.pi / 4 + math.pi / 8; pts = [np.array([x + math.cos(a_) * r * q, y + ht * v + .02, z + math.sin(a_) * r * q]) for q, v in prof]
            for p_, q_ in zip(pts, pts[1:]): R.beam(p_, q_, .07 * r, .07 * r, dome2)
        lathe(R, x, z, [(r * .1, y + ht * .84), (r * .14, y + ht * .88), (r * .05, y + ht * .93), (r * .02, y + ht * 1.1)], dome2, seg=10); sphere(R, x, y + ht * .9, z, r * .1, dome2, seg=8, rings=5)
    cupola(0, -2.3, 1.62, 7.05, 2.5); [cupola(s_ * 3.15, -1.15, .62, 6.25, 1.15, 16) for s_ in (-1, 1)]
    # 가운데 현관채: 앞으로 나온 돌벽, 무지개문, 두꺼운 처마, 층진 머릿돌
    D = .62; r0, sp = 1.02, 2.38
    slab(R, -2.3, 2.3, lo, 6.35, 0, D - .03, joint, top=trim)
    ashlar(R, -2.3, 2.3, D, [(-r0 - .36, r0 + .36, -1, sp + r0 + .36)], 91, y1=4.75)
    for s_ in (-1, 1):
        M_ = Mesh(); ashlar(M_, 0, D, 0, [], 95 + s_, y1=4.75); place(R, M_, s_ * 2.315, 0, D if s_ > 0 else 0, s_ * math.pi / 2)
        slab(R, *sorted((s_ * 1.62, s_ * 2.36)), .62, 4.7, D, D + .1, trim); slab(R, *sorted((s_ * 1.56, s_ * 2.42)), 4.45, 4.75, D, D + .17, trim2, top=trim); slab(R, *sorted((s_ * 1.5, s_ * 2.44)), lo, .62, D, D + .18, trim2, top=trim)
        slab(R, *sorted((s_ * r0, s_ * (r0 + .34))), 0, sp, D - .4, D + .09, trim, back=True)
    n_ = 13                                                                                          # 무지개 돌
    for k in range(n_):
        a0, a1 = math.pi * k / n_, math.pi * (k + 1) / n_; q = lambda a_, r_, z_: (r_ * math.cos(a_), sp + r_ * math.sin(a_), z_); key = k == n_ // 2; ro = r0 + (.52 if key else .34); zo = D + (.17 if key else .09)
        R.quad(q(a0, r0, zo), q(a0, ro, zo), q(a1, ro, zo), q(a1, r0, zo), trim if k % 2 or key else trim2); R.quad(q(a0, ro, D - .1), q(a1, ro, D - .1), q(a1, ro, zo), q(a0, ro, zo), trim2); R.quad(q(a1, r0, D - .4), q(a0, r0, D - .4), q(a0, r0, zo), q(a1, r0, zo), trim2)
        R.tri((0, sp, D - .22), q(a0, r0, D - .22), q(a1, r0, D - .22), hexcol("#3a4a50"))
        if k % 2 == 0: R.beam((0, sp, D - .18), q((a0 + a1) / 2, r0 - .04, D - .18), .05, .05, wood)
    for r_ in (.42, .98): [R.beam(*(np.array([r_ * math.cos(math.pi * j / 12), sp + r_ * math.sin(math.pi * j / 12), D - .17]) for j in (k, k + 1)), .06, .06, wood) for k in range(12)]
    for k in range(n_):                                                                              # 아치 위쪽 벽 모서리를 메워요
        a0, a1 = math.pi * k / n_, math.pi * (k + 1) / n_; e_ = lambda a_: (max(-r0 - .36, min(r0 + .36, 9 * math.cos(a_))), sp + r0 + .36) if math.sin(a_) > .7 else ((r0 + .36) * (1 if math.cos(a_) > 0 else -1), sp + (r0 + .36) * min(1, abs(math.tan(a_))))
        p_, q_ = e_(a0), e_(a1); ro = r0 + .3; R.quad((ro * math.cos(a0), sp + ro * math.sin(a0), D), (*p_, D), (*q_, D), (ro * math.cos(a1), sp + ro * math.sin(a1), D), c0)
    slab(R, -r0, r0, sp - .09, sp + .05, D - .3, D - .1, wood); slab(R, -r0, r0, 0, sp, D - .62, D - .6, hexcol("#3a261a"), sides=False)      # 열린 문 안쪽: 어두운 나무 중문
    slab(R, -.98, .98, .1, 2.2, D - .6, D - .54, hexcol("#6a3a22")); slab(R, -.03, .03, .1, 2.2, D - .54, D - .52, dark, sides=False)
    for s_ in (-1, 1): slab(R, *sorted((s_ * .16, s_ * .82)), .95, 2.0, D - .54, D - .53, hexcol("#c9b48a"), sides=False)
    for s_ in (-1, 1):                                                                               # 활짝 열어 둔 주황빛 나무 문짝
        L_ = Mesh(); slab(L_, 0, 1.0, .06, 2.36, -.04, .04, wood, back=True)
        for z_, bk in ((.045, False), (-.045, True)):
            for y_a, y_b in ((.2, .95), (1.1, 2.2)): q_ = [(.12, y_a, z_), (.88, y_a, z_), (.88, y_b, z_), (.12, y_b, z_)]; L_.quad(*(q_[::-1] if bk else q_), wood2 if y_a < 1 else hexcol("#6d8490"))
            for x_ in (.37, .63): L_.beam((x_, 1.1, z_), (x_, 2.2, z_), .035, .03, wood)
            L_.beam((.12, 1.65, z_), (.88, 1.65, z_), .035, .03, wood)
        place(R, L_, s_ * r0, 0, D + .02, -s_ * math.radians(74) + (0 if s_ > 0 else math.pi))
    for y_, dd, t_, c_ in ((4.75, .16, .14, trim2), (4.89, .1, .5, trim), (5.39, .22, .13, trim2), (5.52, .38, .17, trim)): slab(R, -2.3 - dd, 2.3 + dd, y_, y_ + t_, 0, D + dd, c_, top=trim)
    for k in range(15): u = -2.17 + k * .31; slab(R, u - .075, u + .075, 5.24, 5.39, D + .1, D + .2, trim2, top=False)
    slab(R, -2.25, 2.25, 5.69, 6.3, -.6, D - .02, trim, top=trim2, back=True); slab(R, -1.35, 1.35, 6.3, 6.82, -.55, D - .08, trim2, top=trim, back=True); slab(R, -1.5, 1.5, 6.82, 6.96, -.62, D, trim, back=True)
    for s_ in (-1, 1):
        lathe(R, s_ * 1.88, D - .42, [(.3, 6.3), (.3, 6.42), (.16, 6.5), (.27, 6.72), (.25, 6.95), (.1, 7.08), (.04, 7.2)], trim, seg=14)                      # 돌 항아리 장식
        for k in range(5): a_ = k / 4; R.box((s_ * (1.4 + .42 * a_), 6.3, D - .2), (.13, .5 * (1 - a_) + .06, .2), trim2)
    G["disc"](R, (0, 6.55, D - .07), (0, 0, 1), .19, trim, n=14, ring=(.12, joint))
    slab(R, -1.5, 1.5, lo, .1, D - .5, D + .55, trim2, top=trim)
    place(m, R, mid[0], y0, mid[1], yaw)
    # 앞마당: 흰 돌 이름돌 · 안내판 둘 · 둥근 돌 볼라드 · 긴 의자
    X = lambda u, d: mid + np.array([nn[1], -nn[0]]) * u + nn * d; F = Mesh()
    slab(F, -4.7, -2.95, -.2, .82, .75, 1.35, hexcol("#d8d3c8"), back=True); slab(F, -4.8, -2.85, -.2, .14, .68, 1.42, trim2, back=True)
    for u, col in ((-2.62, "#efece4"), (2.62, "#2d3a44")): slab(F, u - .33, u + .33, .05, 1.95, D + .3, D + .36, hexcol(col), back=True); F.beam((u, 0, D + .28), (u, 1.95, D + .28), .05, .05, dark)
    for u in (-5.2, -1.9, 1.9, 5.2): lathe(F, u, 2.7, [(.26, -.1), (.28, .12), (.22, .3), (.1, .4), (.02, .42)], hexcol("#4a4844"), seg=14)
    for u in (4.6, 6.4): slab(F, u - .75, u + .75, .38, .46, .75, 1.2, hexcol("#8a5f3a"), back=True); [slab(F, u + k * .6 - .05, u + k * .6 + .05, -.1, .38, .8, 1.15, dark, back=True) for k in (-1, 1)]
    place(m, F, mid[0], y0, mid[1], yaw)
    def text(u, y, d, w_, h_, t, bg, fg): q = X(u, d); SIGNS.append(dict(at=[float(q[0]), y0 + y, float(q[1])], yaw=yaw, w=w_, h=h_, t=t, bg=bg, fg=fg, edge=bg))
    text(-3.82, .48, 1.365, 1.6, .3, "인천개항박물관", "#d8d3c8", "#3a3630"); text(2.62, 1.62, D + .375, .6, .2, "인천개항박물관", "#2d3a44", "#f1eee6"); text(-2.62, 1.6, D + .375, .6, .2, "옛 제1은행", "#efece4", "#2f2a26")
    q = X(0, 4.6); SPOT["museum"] = (float(q[0]), H1(*q) + .06, float(q[1]))
    for k, (u, d) in {"m-start": (3.2, 7.4), "m-dome": (-5.4, 3.7), "m-win": (6.0, 3.4), "m-door": (0.2, 2.6)}.items(): q = X(u, d); SPOT[k] = (float(q[0]), H1(*q) + .06, float(q[1]))

# ── 대불호텔 · 생활사 전시관 ─────────────────────────────────────────
def hotel(G):
    m, MD, slab, H1, SIGNS, SPOT, place, win_frame = (G[k] for k in ("m", "MD", "slab", "H1", "SIGNS", "SPOT", "place", "win_frame"))
    yaw = math.atan2(-T[0], -T[1]); c = xz(*HOTEL_C); y0 = float(H1(*xz(HOTEL_C[0], 5.0))) + .1; at = lambda u, w: c - S * u - T * w      # u = 정면에서 볼 때 오른쪽(북서), w = 길 쪽
    M = HOTEL.GridMesh(); rng = np.random.default_rng(1888); old = HOTEL.bricks.__defaults__; row = HOTEL.brick_col
    HOTEL.body(M); HOTEL.roof(M); HOTEL.verandah(M); place(m, M, c[0], y0, c[1], yaw)
    F = Mesh(); HW, HD, V = HOTEL.HW, HOTEL.HD, HOTEL.VER; gran, gran2 = hexcol("#c4c0b6"), hexcol("#a9a69e")
    slab(F, -HW - .3, HW + .3, -3.6, .02, -HD - .3, HD + V + .25, gran2, top=gran, back=True)                        # 돌 기단(비탈 쪽은 축대가 돼요)
    HOTEL.round_planter(F, 3.3, HD + V + 1.2, rng); HOTEL.box_planter(F, -3.2, HD + V + .9, rng); HOTEL.box_planter(F, -5.0, HD + V + .9, rng); HOTEL.photo_boards(F, HW + 1.1, 5.6, n=5)
    place(m, F, c[0], y0 - .08, c[1], yaw)
    q = at(0, HD + V + .06); SIGNS.append(dict(at=[float(q[0]), y0 + 4.08, float(q[1])], yaw=yaw, w=3.3, h=.34, t="대불호텔 전시관", bg="#eceae4", fg="#2f2c2a", edge="#c9c5ba"))
    # 호텔 둘레 마당: 네모 판석 (땅 그물이 축대 안쪽에서 낮아지는 자리를 덮어요)
    for a0, a1, b0, b1 in ((8.1, 9.4, 5.6, 25.0), (9.4, 37.0, 22.5, 25.0), (21.8, 37.0, 19.4, 22.5), (21.8, 22.8, 5.8, 19.4), (36.1, 37.0, 5.8, 19.4)):
        ni, nj = max(1, round((a1 - a0) / 1.2)), max(1, round((b1 - b0) / 1.2))
        for i in range(ni):
            for j in range(nj):
                k = [xz(a0 + (a1 - a0) * u / ni, b0 + (b1 - b0) * v / nj) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                m.quad(*[(float(p_[0]), y0 - .07, float(p_[1])) for p_ in k][::-1], mix(gran, gran2, .15 + .5 * ((i * 7 + j * 13) % 5) / 5))
    # 북서쪽 빈 마당 끝의 축대와 난간 (길이 내리막이라 마당이 높아져요)
    wall, rail = hexcol("#9c968a"), hexcol("#2b2d30")
    for p, q in ((xz(8.1, 6.4), xz(8.1, 25.0)), (xz(8.1, 25.0), xz(37.0, 25.0))):
        L = np.hypot(*(q - p)); d = (q - p) / L; n = int(L / 1.6)
        for k in range(n):
            a_, b_ = p + (q - p) * k / n, p + (q - p) * (k + 1) / n; ya, yb = y0 - .1, y0 - .1; lo = min(H1(*(a_ + T * 1.5)), H1(*(b_ + T * 1.5)), H1(*(a_ - S * 1.5)), H1(*(b_ - S * 1.5))) - .6
            q_ = (a_ + b_) / 2; m.box((q_[0], lo, q_[1]), (L / n + .01, ya + .28 - lo, .46), mix(wall, hexcol("#b3ad9f"), .5 * (k % 3) / 2), yaw=-math.atan2(d[1], d[0]), top=hexcol("#c2bdb0"))
            m.beam((a_[0], ya + 1.2, a_[1]), (b_[0], yb + 1.2, b_[1]), .05, .05, rail); m.beam((a_[0], ya + .75, a_[1]), (b_[0], yb + .75, b_[1]), .03, .03, rail); m.beam((a_[0], ya + .2, a_[1]), (a_[0], ya + 1.2, a_[1]), .05, .05, rail)
    # 생활사 전시관: 검은 쇠틀 사이에 붉은 벽돌 벽과 옛 사진 판, 가운데 나무 문
    s0, s1, t0, t1 = LIFE; w = (s1 - s0) / 2; dep = t1 - t0; q = xz((s0 + s1) / 2, t0); yb = float(H1(*(q - T * 1.4))); B = Mesh(); blk, blk2, plate = hexcol("#26282b"), hexcol("#34373b"), hexcol("#d6d3ca"); br = [hexcol(v) for v in ("#9a5a45", "#a8654d", "#8c4e3c", "#b27257", "#7f4738", "#c08a6a")]
    ht = 6.5; slab(B, -w, w, -3.6, ht, -dep, 0, blk2, top=hexcol("#4a4d50"), back=True); slab(B, -w - .1, w + .1, ht - .3, ht + .12, -dep - .1, .16, blk, top=blk2, back=True)
    for k in range(6): slab(B, -w + 2 * w * k / 5 - .13, -w + 2 * w * k / 5 + .13, -.4, ht, 0, .2, blk)
    slab(B, -w, w, 3.2, 3.55, 0, .16, blk)
    for k in range(5):
        u0, u1 = -w + 2 * w * k / 5 + .13, -w + 2 * w * (k + 1) / 5 - .13; uc = (u0 + u1) / 2
        def bricks(ya, yb_):
            for r in range(int((yb_ - ya) / .16)):
                u = u0 - (.2 if r % 2 else 0)
                while u < u1: a_, b_ = max(u, u0), min(u + .4, u1); u += .4; (b_ - a_ > .03) and B.quad((a_ + .008, ya + r * .16 + .008, .03), (b_ - .008, ya + r * .16 + .008, .03), (b_ - .008, ya + (r + 1) * .16 - .008, .03), (a_ + .008, ya + (r + 1) * .16 - .008, .03), br[int(abs(math.sin(r * 7.1 + u * 13.7 + k)) * 5.99)])
            B.quad((u0, ya, .015), (u1, ya, .015), (u1, yb_, .015), (u0, yb_, .015), hexcol("#b7aa9a"))
        def photo(ya, yb_, seed):
            """옛 거리 사진 느낌의 흑백 판 (진짜 사진이 아니라 색 면으로만: 하늘 · 산 · 지붕 · 길)."""
            g = np.random.default_rng(seed); H_, W_ = yb_ - ya, u1 - u0; slab(B, u0 + .05, u1 - .05, ya, yb_, 0, .07, blk); q_ = lambda a, b, c_, d, col, z=.08: B.quad((u0 + .12 + (W_ - .24) * a, ya + .08 + (H_ - .16) * c_, z), (u0 + .12 + (W_ - .24) * b, ya + .08 + (H_ - .16) * c_, z), (u0 + .12 + (W_ - .24) * b, ya + .08 + (H_ - .16) * d, z), (u0 + .12 + (W_ - .24) * a, ya + .08 + (H_ - .16) * d, z), hexcol(col))
            q_(0, 1, .55, 1, "#c9ccc9"); q_(0, 1, 0, .55, "#8d908d"); q_(0, 1, 0, .16, "#a9aba6", .082)
            x = 0.0
            while x < 1: dx = g.uniform(.09, .2); q_(x, min(1, x + dx * .94), .16, g.uniform(.38, .66), ("#5c605f", "#777b79", "#494d4d", "#6a6e6c")[int(g.integers(4))], .085); x += dx
        if k in (0, 4): photo(.25, 3.2, 3 + k); photo(3.62, ht - .36, 11 + k)
        elif k in (1, 3): bricks(.05, 3.2); photo(3.62, ht - .36, 21 + k)
        else:
            slab(B, u0, u1, 3.62, ht - .36, 0, .1, plate); slab(B, u0 + .1, u1 - .1, .0, 2.75, 0, .08, hexcol("#3a2318"))
            for s_ in (-1, 1): slab(B, *sorted((uc + s_ * .04, uc + s_ * .9)), .05, 2.6, .08, .13, hexcol("#5a3626")); slab(B, *sorted((uc + s_ * .16, uc + s_ * .78)), 1.0, 2.4, .13, .135, hexcol("#3f5058"), sides=False); [B.beam((uc + s_ * x_, 1.0, .15), (uc + s_ * x_, 2.4, .15), .03, .03, hexcol("#5a3626")) for x_ in (.32, .47, .62)]; B.beam((uc + s_ * .1, 1.15, .18), (uc + s_ * .1, 1.6, .18), .04, .04, hexcol("#c9a45a"))
            slab(B, u0, u1, 2.75, 3.2, 0, .1, blk)
        if k in (1, 3): B.box((uc, 0, .7), (1.7, .5, .55), hexcol("#8f5131"), top=hexcol("#5b4433"))
    for s_, z0_, z1_ in ((-1, -dep, 0), (1, -dep, 0)):                                                 # 옆벽: 판 이음매
        for k in range(int(dep / 1.5)): z_ = z0_ + .75 + k * 1.5; B.beam((s_ * (w + .012), -.2, z_), (s_ * (w + .012), ht - .3, z_), .03, .03, blk)
    place(m, B, q[0], yb, q[1], yaw); p = q - T * .14; SIGNS.append(dict(at=[float(p[0]), yb + 5.15, float(p[1])], yaw=yaw, w=2.0, h=.8, t="생활사 전시관", bg="#d6d3ca", fg="#2b2622", edge="#d6d3ca", brush=True))
    for k in (1, 3): u = -w + 2 * w * (k + .5) / 5; b_ = xz((s0 + s1) / 2, t0) - S * u - T * .7; [G["bush"]("shrub", b_[0] + S[0] * o, b_[1] + S[1] * o, yb + .45, .42, 1.0) for o in (-.5, .1, .6)]
    for u, w_ in ((3.3, HD + V + 1.2),): b_ = at(u, w_)
    X = lambda u, d: at(u, HD + d); g = lambda p: (float(p[0]), float(H1(*p)) + .06, float(p[1]))
    SPOT["hotel"] = g(X(.8, V + 2.4)); SPOT["h-start"] = g(X(3.6, V + 5.4)); SPOT["h-life"] = g(xz((s0 + s1) / 2 + 1.6, t0 - 2.6)); SPOT["h-board"] = g(at(HW + 2.9, 2.4)); SPOT["h-side"] = g(xz(11.0, 1.2))
    return y0

# ── 인천아트플랫폼 ────────────────────────────────────────────────
def art(G):
    m, MD, slab, H1, SIGNS, SPOT, place, plant = (G[k] for k in ("m", "MD", "slab", "H1", "SIGNS", "SPOT", "place", "plant")); A = ART; A.GMesh.DMAX = 60.0
    M, Dm = A.GMesh(), A.GMesh(); rng = np.random.default_rng(2009); old = A.bricks.__defaults__, A.brick_gable.__defaults__
    fine = lambda d: tuple((.34, 1.15) if v == (1.2, 4.2) else v for v in d); A.bricks.__defaults__, A.brick_gable.__defaults__ = fine(old[0]), fine(old[1])          # 가까이서 보니까 벽돌 묶음을 잘게
    A.block_C(M); A.block_70(M); A.block_B(M); A.block_A(M); A.glass_hall(M); A.footbridge(M); A.block_D(M, rng)
    A.block_flatbrick(M, -36.3, -18.3, -33.1, -7.8, 14.4, 4, 280, front="S", ac=3); A.block_flatbrick(M, -17.3, -3.1, -18.3, -10.1, 11.0, 3, 290, front="S", stair=("S", 4.0, 10.5), ac=1)
    A.block_flatbrick(M, -17.4, -9.75, -33.1, -18.3, 11.0, 3, 295, front="W", ac=1); A.block_small_sheds(M); A.block_74(M); A.block_H(M)
    A.bricks.__defaults__, A.brick_gable.__defaults__ = old
    A.ground(M); trees = []; keep = A.ginkgo; A.ginkgo = lambda _m, x, z, h, seed, y0=.06: trees.append((x, z, h))
    try: A.street(Dm, rng)
    finally: A.ginkgo = keep
    # 잔디 위 그늘막 (사진: 검은 천과 베이지 천이 기둥 사이에 비스듬히)
    pole, cl = hexcol("#4a4e52"), (hexcol("#2e3033"), hexcol("#d9cdb6"), hexcol("#3a3d41"), hexcol("#cdbf9f"))
    for k, x in enumerate((-33.5, -25.8, -18.1, 10.5, 18.0)):
        for dx, dz, hh in ((-3.4, -3.0, 5.2), (3.4, -3.0, 4.4), (0, 2.4, 5.6)): M.cyl((x + dx, dz), .07, .06, .06, hh, pole, seg=8)
        a, b, c = np.array([x - 3.4, 5.15, -3.0]), np.array([x + 3.4, 4.35, -3.0]), np.array([x, 5.55, 2.4]); g = (a + b + c) / 3 - np.array([0, .42, 0]); N = 5
        def P(i, j): u, v = i / N, j / N; q = a + (b - a) * u + (c - a) * v; s_ = 27 * u * v * max(0, 1 - u - v); return q - np.array([0, .45 * s_ + .25 * (u * (1 - u) + v * (1 - v) + (u + v) * (1 - u - v)), 0]) + (g - q) * .0
        for i in range(N):
            for j in range(N - i):
                for tr in ([P(i, j), P(i + 1, j), P(i, j + 1)],) + (([P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)],) if i + j < N - 1 else ()): Mesh.tri(M, *tr, cl[k % 4]); Mesh.tri(M, *tr[::-1], cl[k % 4])
    # 두 입구의 검은 이름 기둥, 게시판
    for X, Z, s_ in ((-57.6, 5.4, -1), (57.2, 5.2, 1)): M.box((X, .06, Z), (.36, 5.2, 1.35), hexcol("#33302f")); M.box((X, .06, Z), (.5, .16, 1.5), hexcol("#8f8c86"))
    for X in (-31.0, 2.5): Dm.box((X, .06, -6.4), (1.9, 1.9, .14), hexcol("#3f454b")); Dm.box((X, .5, -6.3), (1.66, 1.3, .04), hexcol("#e9e5da"))
    # 큰길 쪽 벽돌담과 뒷길 축대: 단지 마당은 평평하고 뒷길이 높아요
    c, s = A.CP, A.SP; _turn(M, c, s); _turn(Dm, c, s); _join(m, M, ART_C, Y_ART); _join(MD, Dm, ART_C, Y_ART)
    bk = [hexcol(v) for v in ("#93493a", "#9d513f", "#8a4435", "#984c3c")]; s0, s1 = 8.6, 131.8; n = int((s1 - s0) / 1.5)
    for k in range(n):
        a, b = xz(s0 + (s1 - s0) * k / n, WALL_T), xz(s0 + (s1 - s0) * (k + 1) / n, WALL_T); q = (a + b) / 2; y1 = max(H1(*(a - T * .9)), H1(*(b - T * .9))) + .92
        m.box((q[0], Y_ART - .6, q[1]), ((s1 - s0) / n + .01, y1 - Y_ART + .6, .42), bk[k % 4], yaw=-math.atan2(S[1], S[0]), top=hexcol("#b9b5ac")); m.box((q[0], y1, q[1]), ((s1 - s0) / n + .02, .12, .56), hexcol("#b9b5ac"), yaw=-math.atan2(S[1], S[0]))
    for k, (x, z, h) in enumerate(trees): q = art_xz(x, z); plant("ginkgo", q[0], q[1], Y_ART + .02, h * .86)
    yr = math.atan2(S[1], S[0])
    def sign(X, Z, y, d, w_, h_, t, bg, fg, yaw, **kw): q = art_xz(X, Z) + np.array([math.sin(yaw), math.cos(yaw)]) * d; SIGNS.append(dict(at=[float(q[0]), Y_ART + y, float(q[1])], yaw=yaw, w=w_, h=h_, t=t, bg=bg, fg=fg, edge=bg, **kw))
    fr, bk_ = math.atan2(-T[0], -T[1]), math.atan2(T[0], T[1]); west, east = math.atan2(-S[0], -S[1]), math.atan2(S[0], S[1])
    for X, Z, yw in ((-57.6, 5.4, west), (57.2, 5.2, east)): sign(X, Z, 3.6, .19, 1.1, .42, "인천", "#33302f", "#f1eee6", yw); sign(X, Z, 3.1, .19, 1.15, .36, "아트플랫폼", "#33302f", "#f1eee6", yw); sign(X, Z, 2.62, .19, 1.15, .2, "INCHEON ART PLATFORM", "#33302f", "#c9c4b8", yw)
    for X, Z, y, t, yw, d in ((-34.0, 7.0, 4.7, "C", fr, .14), (9.5, 7.2, 4.4, "B", fr, .14), (39.0, 6.7, 4.9, "A", fr, .14), (-49.1, -13.1, 3.9, "D", bk_, .14), (4.8, -8.6, 5.3, "F", bk_, .14), (19.8, -8.0, 3.9, "G", bk_, .14)): sign(X, Z, y, d, .7, .7, t, "#f1eee6", "#33302f", yw)
    # 거리를 구경하는 사람들
    for k, (X, Z, a_, pose) in enumerate(((-44.0, -2.0, .3, 2), (-22.0, -5.6, 2.2, 0), (-21.2, -5.2, -1.0, 1), (-8.0, 5.0, .1, 2), (14.0, 4.6, 1.7, 0), (29.0, -2.6, 3.0, 2), (43.0, 2.6, .2, 2), (44.1, 2.2, .2, 2))):
        q = art_xz(X, Z); standing_person(m, q[0], Y_ART + .06, q[1], a_ - A.PHI, hexcol(("#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#c9514a", "#2a9d8f", "#ffb703")[k]), hexcol(("#2e3440", "#3a3f4b", "#4a4e69", "#264653")[k % 4]), skin=SKIN[k % 3], hair=HAIR[k % 4], pose=pose, style=("short", "long", "pony", "bun")[k % 4], bag=hexcol("#7a5b3e") if k in (1, 5) else None)
    for k, (X, Z) in {"a-start": (-57.0, 1.6), "a-dhouse": (-49.2, -11.4 + 3.4), "a-shed": (-30.6, 5.2), "a-lawn": (-13.6, -5.4), "a-bridge": (27.6, -3.8), "a-house": (39.0, 4.9)}.items(): q = art_xz(X, Z); SPOT[k] = (float(q[0]), Y_ART + .08, float(q[1]))

# ── 인천역 ───────────────────────────────────────────────────────
def station(G):
    m, MD, SPOT, plant, GLOW = (G[k] for k in ("m", "MD", "SPOT", "plant", "GLOW")); A = STA; M, Dm = Mesh(), Mesh(); rng = np.random.default_rng(1899)
    A.central_block(M); A.station_sign(M); A.wings(M); A.platforms(M, rng); A.platform_roof(M); A.catenary(M); A.train(M); A.locomotive(Dm, rng); trees = []; keep = A.wtree
    A.wtree = lambda _m, x, z, rng_, **kw: trees.append((x, z, kw.get("h", 7.0)))
    try: A.plaza(M, rng)
    finally: A.wtree = keep
    _turn(M, A.CA, A.SA); _turn(Dm, A.CA, A.SA); _join(m, M, STA_C, .02); _join(MD, Dm, STA_C, .02)
    for k, (x, z, h) in enumerate(trees): plant("zelkova" if k % 2 == 0 else "plane", STA_C[0] + x, STA_C[1] + z, .08, h)
    for x, z in ((19.5, -21.0), (20.0, 5.5), (13.5, 27.0), (19.0, -34.5)): GLOW["lamp"].append([float(STA_C[0] + x - 1.0), 7.1, float(STA_C[1] + z)])
    for k, (u, w) in {"s-start": (19.4, 1.8), "s-loco": (14.6, -8.6), "s-door": (9.6, -3.6), "s-name": (15.6, -3.45), "s-stop": (18.4, -15.5)}.items(): q = sta_xz(u, w); SPOT[k] = (float(q[0]), .09, float(q[1]))
    for k, (u, w, a_, pose) in enumerate(((9.0, 2.4, 3.0, 2), (12.6, 4.6, .2, 2), (13.0, -14.6, 2.6, 0), (21.0, -11.0, .1, 0))): q = sta_xz(u, w); standing_person(m, q[0], .08, q[1], a_, hexcol(("#457b9d", "#e63946", "#588157", "#c8553d")[k]), hexcol(("#2b2d42", "#3a3f4b")[k % 2]), skin=SKIN[k % 3], hair=HAIR[k % 4], pose=pose, style=("short", "long", "bun", "short")[k], bag=hexcol("#5b3a2e") if k == 1 else None)

def open_ground(G):
    """아트플랫폼 단지 안의 땅 그물을 도려내요 (단지에는 따로 깐 판석이 있어요). 뒷길 높이의 땅이 축대까지 반듯하게 와서 끝나요."""
    m = G["m"]; I = np.asarray(m.i, np.int64).reshape(-1, 3); v0, v1 = G["ground_start"], G["ground_end"]; q0, q1 = G["SOIL_V"]
    own = ((I >= v0) & (I < v1) | (I >= q0) & (I < q1)).all(1); P = np.asarray([m.p[k] for k in np.unique(I[own])], float); idx = np.unique(I[own]); at = np.searchsorted(idx, I[own]); T_ = P[at][:, :, [0, 2]]
    s, t = st(T_[..., 0], T_[..., 1]); sa, ta = st(ART_LOT[:, 0], ART_LOT[:, 1]); s0, s1, t0, t1 = sa.min(), sa.max(), WALL_T, ta.max()
    near = (s.max(1) > s0) & (s.min(1) < s1) & (t.max(1) > t0) & (t.min(1) < t1); hit = np.flatnonzero(own)[near]
    if not len(hit): return
    M = Mesh(); M.p = [m.p[k] for tr in I[hit] for k in tr]; M.c = [m.c[k] for tr in I[hit] for k in tr]; M.i = list(range(len(M.p)))
    G["cut_out"](M, [_rect(s0, s1, t0, t1)], 0, side=0); keep = np.ones(len(I), bool); keep[hit] = False; n = len(m.p)
    m.p += [np.asarray(v, float) for v in M.p]; m.c += list(M.c); m.i = I[keep].ravel().tolist() + [n + int(k) for k in M.i]; print("art ground cut", len(hit), "->", len(M.i) // 3)
