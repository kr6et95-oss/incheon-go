"""자유공원의 실제 모습: 벚꽃길(붉은 벽돌 + 노란 유도 블록 + 엇결 축대), 석정루 오르막 바둑판 길과 마당 울타리, 색칠한 산책로,
안내판, 화장실, 배드민턴장, 철쭉 비탈의 병 조형물. 2023-04-30 사진(위키미디어 공용)과 2025년 거리뷰를 보고 지었어요. 세부 치수는 어림이에요."""
import math
import numpy as np
from glbkit import Mesh
from walkkit import shade, tint, place
from figures import sphere, lathe, tube, ellipsoid
from street_front import hexcol
import park_plaza as PLAZA_
from park_plaza import bench as seat

PINK, GREY, BRICK, BRICK2, GRAN = (hexcol(c) for c in ("#bea5a0", "#b8b1aa", "#c07f68", "#b4745d", "#c2beb4"))
HUES = ("#d8447f", "#e2557a", "#f4eef0", "#cf3350", "#e8662e", "#a83a9a")


def arc(P):
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    at = lambda s: np.array([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])])
    def n(s, h=1.5): t = at(min(L[-1], s + h)) - at(max(0, s - h)); t /= np.hypot(*t) + 1e-9; return np.array([-t[1], t[0]])
    return at, n, float(L[-1])


def way(JP, tail):
    P = np.array(next(w["p"] for w in JP["ways"] if str(w["id"]).endswith(tail)), float)
    if tail == "5622":                                                                                 # 장면 동쪽 끝(x = 560)을 넘어 공중에 뜨지 않게
        k = int(np.flatnonzero(P[:, 0] > 553)[0]); a, b = P[k - 1], P[k]; P = np.r_[P[:k], [a + (b - a) * (553 - a[0]) / (b[0] - a[0])]]
    return P


def corridors(JP, y_sjr, y_fork, y_mon):
    """길을 따라 정해 둔 높이: 실제로는 계단 없이 완만한 길이라, 지형이 출렁여도 고르게 오르내려요. (촘촘한 점, 높이, 평평한 반폭, 이어지는 반폭)"""
    def one(P, knots, w0, w1):
        at, n, L = arc(P); s = np.linspace(0, L, int(L / .6) + 2); Q = np.array([at(v) for v in s]); ks = [float(s[np.argmin(np.hypot(*(Q - k[:2]).T))]) for k in knots]
        return Q, np.interp(s, ks, [k[2] for k in knots]), w0, w1
    return [one(way(JP, "0407"), [(235, 78, 29.4), (291, 0, 48.6), (320, -13, 50.6), (351, -6, 51.2), (374, 1, 50.8), (396, 7, 49.68), (410, 12, 49.61)], 3.7, 11.0),
            one(way(JP, "5622"), [(410, 12, 49.61), (428, 20.5, 49.5), (446, 29, 47.5), (468, 40, 46.9), (490, 50, 47.1), (578, 55, 47.1)], 3.7, 8.0),
            one(way(JP, "4665"), [(240, 38, y_sjr), (285.3, -23.7, y_fork), (294, -36, y_mon)], 2.7, 6.5),
            one(way(JP, "4704"), [(270, -28, 51.0), (278, -26, 52.6), (285.3, -23.7, y_fork), (293, -22, 54.2), (300.4, -17.8, 53.0), (305.1, -11.2, 49.6), (306.6, -5, 49.5)], 2.0, 4.6)]


def lattice_wall(G, A, B, y0, y1, h, o, caps=True):
    """엇결(마름모)로 쌓은 화강석 축대 한 칸. A, B = 앞면 두 끝, o = 뒤로 가는 방향(길이 1)."""
    m, MD = G["m"], G["MD"]; wall, cap, line, o = hexcol("#a9a59b"), hexcol("#c6c1b5"), hexcol("#77726a"), np.asarray(o, float) * .45; V = lambda q, y: (float(q[0]), float(y), float(q[1]))
    m.quad(V(A, y0 - .6), V(B, y1 - .6), V(B, y1 + h), V(A, y0 + h), wall); m.quad(V(A, y0 + h), V(B, y1 + h), V(B + o, y1 + h), V(A + o, y0 + h), cap); m.quad(V(B + o, y1 - .6), V(A + o, y0 - .6), V(A + o, y0 + h), V(B + o, y1 + h), wall); MD.beam(V(A, y0 + h - .1), V(B, y1 + h - .1), .16, .2, cap)
    for E_, ye in ((A, y0), (B, y1)) if caps else (): [m.quad(*q_, wall) for q_ in ((V(E_, ye - .6), V(E_ + o, ye - .6), V(E_ + o, ye + h), V(E_, ye + h)), (V(E_ + o, ye - .6), V(E_, ye - .6), V(E_, ye + h), V(E_ + o, ye + h)))]
    f = -o / .45 * .015; L = float(np.hypot(*(B - A))); W = lambda u, v, d=1.0: np.array(V(A + (B - A) * u + f * d, y0 + (y1 - y0) * u + v)); cell = .46; k1 = int((L + h) / cell) + 1
    def seg(u0, v0, u1, v1):
        c0, c1 = np.clip([u0, u1], 0, 1)
        if abs(c1 - c0) < .02: return None
        return c0, v0 + (v1 - v0) * (c0 - u0) / (u1 - u0), c1, v0 + (v1 - v0) * (c1 - u0) / (u1 - u0)
    for k in range(-k1, k1 + 1):                                                                       # 빗금 줄눈 두 방향
        for d in (1, -1):
            u0, u1 = k * cell / L, (k * cell + h) / L; u0, u1 = (u0, u1) if d > 0 else (1 - u0, 1 - u1); s = seg(u0, 0, u1, h)
            if s: p, q = W(s[0], s[1]), W(s[2], s[3]); MD.quad(p - [0, .018, 0], q - [0, .018, 0], q + [0, .018, 0], p + [0, .018, 0], line)
    rr = np.random.default_rng(int(abs(A[0] * 31 + A[1] * 17)) + 1)
    for i in range(int(L / cell) + 1):                                                                 # 돌마다 밝기가 조금씩 다른 마름모 앞면
        for j in range(int(h / cell) + 1):
            if rr.random() < .45: continue
            cu, cv, r = (i * cell + (.5 * cell if j % 2 else 0)) , j * cell * .5 + cell * .25, cell * .43
            if cu - r < 0 or cu + r > L or cv - r < 0 or cv + r > h: continue
            P = [W((cu + a * r) / L, cv + b * r, .5) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))]; MD.quad(*P, shade(wall, rr.uniform(0, .16)) if rr.random() < .6 else tint(wall, rr.uniform(0, .22)))


def build(G):
    H1, m, MD, SIGNS, plant, bush, JP, near_path = (G[k] for k in ("H1", "m", "MD", "SIGNS", "plant", "bush", "JP", "near_path")); rr = np.random.default_rng(1888); OCC, OX0, OZ0 = G["OCC"], G["OX0"], G["OZ0"]
    occ = lambda q, r=1: OCC.__setitem__((slice(int(q[1] - OZ0) - r, int(q[1] - OZ0) + r + 1), slice(int(q[0] - OX0) - r, int(q[0] - OX0) + r + 1)), True)
    plaz = lambda q: bool(G["PLAZOCC"][int(q[1] - OZ0), int(q[0] - OX0)]); V = lambda q, y: (float(q[0]), float(y), float(q[1]))
    free = lambda q, d=2.0: float(near_path(*q)[0]) > d and not plaz(q)

    YARDS = (G["PALE_YARD"], G["ROAD_YARD"], G["PARK_SQUARE"]); in_e = lambda q: any(bool(G["pip"](np.array([q[0]]), np.array([q[1]]), Z)[0]) for Z in YARDS)

    def clip(poly, a, b, keep):
        """(x, z, y) 다각형을 선 a→b 의 왼쪽(keep>0)이나 오른쪽만 남겨 잘라요."""
        s = lambda p: keep * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])); out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            sp, sq_ = s(p), s(q)
            if sp >= 0: out.append(p)
            if sp * sq_ < 0: t = sp / (sp - sq_); out.append(tuple(p[k] + (q[k] - p[k]) * t for k in range(3)))
        return out
    def outside(poly):
        """마당(YARDS) 밖에 남는 조각들."""
        todo = [list(poly)]
        for Z in YARDS:
            Z = np.asarray(Z, float); area = float((np.roll(Z[:, 0], -1) - Z[:, 0]) @ (np.roll(Z[:, 1], -1) + Z[:, 1])); inn = -1 if area > 0 else 1; nxt = []
            for pl in todo:
                c = np.array([p[:2] for p in pl]); rad = max(np.hypot(*(p - c.mean(0))) for p in c) + .05; near = []
                for a, b in zip(Z, np.roll(Z, -1, 0)):
                    e = b - a; t = min(1, max(0, (c.mean(0) - a) @ e / (e @ e)))
                    if np.hypot(*(a + e * t - c.mean(0))) < rad: near.append((a, b))
                if not near: nxt += [] if G["pip"](np.array([c.mean(0)[0]]), np.array([c.mean(0)[1]]), Z)[0] else [pl]; continue
                rest = pl
                for a, b in near:
                    o = clip(rest, a, b, -inn); len(o) > 2 and nxt.append(o); rest = clip(rest, a, b, inn)
                    if len(rest) < 3: break
            todo = nxt
        return todo
    def fan(poly, col):
        p = [np.array([q[0], q[2], q[1]], float) for q in poly]; nn = np.cross(p[1] - p[0], p[2] - p[0]); p = p if nn[1] >= 0 else p[::-1]
        for k in range(1, len(p) - 1): m.tri(p[0], p[k], p[k + 1], col)

    def tiles(P, hw, step, cols, lift, colour):
        """길을 따라 네모칸으로 깐 바닥."""
        at, n, L = arc(P); k = max(1, int(L / step)); ss = np.linspace(0, L, k + 1); us = np.linspace(-hw, hw, cols + 1)
        for i, (a, b) in enumerate(zip(ss, ss[1:])):
            A, B, na, nb = at(a), at(b), n(a), n(b); ya, yb = H1(*A) + lift, H1(*B) + lift; G["clear_tread"](A - na * hw, A + na * hw, ya); G["clear_tread"](B - nb * hw, B + nb * hw, yb); [G["clear_tread"](A + na * u_, B + nb * u_, min(ya, yb)) for u_ in (-hw, 0, hw)]
            for j in range(cols):
                q = [(*(A + na * us[j]), ya), (*(B + nb * us[j]), yb), (*(B + nb * us[j + 1]), yb), (*(A + na * us[j + 1]), ya)]
                for piece in outside(q): fan(piece, colour(i, j))                                      # 광장 어귀 마당과 겹치는 조각은 마당 변에서 잘라요
        for s in (-1, 1):                                                                            # 화강석 가장자리 턱
            for a, b in zip(ss, ss[1:]): A, B = at(a) + n(a) * s * (hw + .1), at(b) + n(b) * s * (hw + .1); yA, yB = H1(*at(a)) + lift - .12, H1(*at(b)) + lift - .12; pc = [(u, v) for u, v in zip(np.linspace(0, 1, 11), np.linspace(0, 1, 11)[1:]) if not in_e(A + (B - A) * (u + v) / 2)]; pc and m.beam(V(A + (B - A) * pc[0][0], yA + (yB - yA) * pc[0][0]), V(A + (B - A) * pc[-1][1], yA + (yB - yA) * pc[-1][1]), .2, .3, GRAN)
        return at, n, L

    def petals(q, k=9):
        for _ in range(k):
            p = q + rr.normal(0, 1.1, 2); a, r, y = rr.uniform(0, 6.28), rr.uniform(.025, .05), H1(*p) + .175; MD.tri(*[(p[0] + r * math.cos(a + v), y, p[1] + r * math.sin(a + v)) for v in (0, 2.1, 4.2)], hexcol(("#f7d5de", "#f3c1cf", "#fbe4ea")[int(rr.integers(3))]))

    # ───── 벚꽃길: 넓고 평평한 붉은 벽돌 길, 노란 유도 블록, 네모 화단에 선 벚나무, 북쪽 엇결 축대, 남쪽 흰 고리 울타리 ─────
    for tail, s0 in (("0407", 4.0), ("5622", 0.0)):
        P = way(JP, tail); at, n, L = tiles(P, 3.2, 1.5, 4, .15, lambda i, j: BRICK if (i + j) % 2 else BRICK2); yel = hexcol("#d9b873"); k_ = max(1, int(L / 1.5)); ss_ = np.linspace(0, L, k_ + 1)
        for a, b in zip(ss_, ss_[1:]):                                                                # 노란 유도 블록은 광장 어귀 둘레에만 (사진 035 / 사진 046 구간에는 없어요)
            A, B, na, nb = at(a), at(b), n(a) * .15, n(b) * .15; y0, y1 = H1(*A) + .168, H1(*B) + .168
            if np.hypot(*((A + B) / 2 - (410, 12))) < 62 and not in_e((A + B) / 2): MD.quad(V(A - na, y0), V(B - nb, y1), V(B + nb, y1), V(A + na, y0), yel)
        for i, a in enumerate(np.arange(s0 + 3, L - 3, 4.6)):
            s = -1 if i % 2 else 1; q = at(a) + n(a) * s * 2.45
            if np.hypot(*(q - (409, 11)).T) < 11 or not 8 < a < L - 5 or in_e(q) or any(near_path(*(q + d))[0] < 2.2 for d in ((0, 0), (1, 0), (0, 1))): continue
            y = H1(*at(a)) + .14; yaw = -math.atan2(-n(a)[0], n(a)[1]); t_ = np.array([n(a)[1], -n(a)[0]]); m.cyl((q[0], q[1]), .62, .5, y - .1, y + .26, hexcol("#5b4a36"), seg=10)
            for k in range(8):                                                                        # 타원으로 다듬은 산울타리 화단 (사진 035): 가운데 붉은 꽃
                v = k * math.pi / 4 + .39; b = q + t_ * 1.05 * math.cos(v) + n(a) * .62 * math.sin(v); bush("hedge", b[0], b[1], y - .04, .42, .95, yaw=yaw + (0 if abs(math.cos(v)) < .7 else math.pi / 2))
            for u in (-.42, .42): b = q + t_ * u; bush("bed", b[0], b[1], y + .24, .36, .8, "#cf2f2c" if i % 4 else "#e86a3a")
            plant("cherry", q[0], q[1], y, 7.4 + rr.random()); petals(q, 16); occ(q, 2)
        for a in np.arange(3, L - 3, .35):                                                             # 턱을 따라 쌓인 꽃잎
            for s in (-1, 1): q = at(a) + n(a) * s * (2.95 - abs(rr.normal(0, .25))); w = rr.uniform(0, 6.28); r = rr.uniform(.03, .055); in_e(q) or MD.tri(*[(q[0] + r * math.cos(w + v), H1(*at(a)) + .172, q[1] + r * math.sin(w + v)) for v in (0, 2.1, 4.2)], hexcol(("#f7d5de", "#f3c1cf", "#fbe4ea")[int(rr.integers(3))]))
        if tail == "5622":                                                                            # 장면 끝: 산울타리와 차 막이 말뚝으로 길을 맺어요
            e, t_ = at(L), np.array([n(L)[1], -n(L)[0]]); t_ = t_ if t_[0] > 0 else -t_
            for u in np.linspace(-2.7, 2.7, 5): q = e - t_ * .7 + n(L) * u; lathe(m, q[0], q[1], [(.13, H1(*q) - .2), (.13, H1(*q) + .75), (.16, H1(*q) + .8), (.05, H1(*q) + .95)], GRAN, seg=10)
            for u in np.arange(-4.6, 4.7, .75): q = e + t_ * .6 + n(L) * u; bush("hedge", q[0], q[1], H1(*q), .72, 1.35, yaw=-math.atan2(n(L)[1], n(L)[0]))
            for u in (-3.6, 0, 3.6): q = e + t_ * 3.2 + n(L) * u; plant("zelkova", q[0], q[1], H1(*q) - .1, 8.0); occ(q, 2)
        if tail == "5622": continue
        last = -9; cols_ = [hexcol(v) for v in ("#d8342c", "#3d9a58", "#e8a02c", "#ec7f9c", "#3f74b8", "#e6cf3c", "#e2603a")]; kk = 0
        tie = [at(a) + n(a) * (3.1 if j % 2 else -3.1) for j, a in enumerate(np.arange(60, L - 24, 9.2))]      # 벚나무 사이에 건 색등 줄 (사진 046)
        for A, B in zip(tie, tie[1:]):
            ya, yb = H1(*A) + 4.1, H1(*B) + 4.1; S_ = [(A + (B - A) * t, ya + (yb - ya) * t - 2.2 * t * (1 - t)) for t in np.linspace(0, 1, 9)]
            for (p, yp), (q, yq) in zip(S_, S_[1:]): MD.beam(V(p, yp), V(q, yq), .014, .014, hexcol("#d9d6cd"))
            for p, yp in S_[1:-1:2] + [S_[4]]: sphere(MD, p[0], yp - .26, p[1], .2, cols_[kk % 7], seg=9, rings=6, sy=.86); G["LANTERNS"].append((np.array(p, float), float(yp - .26), .2, cols_[kk % 7])); MD.cyl((p[0], p[1]), .05, .05, yp - .1, yp - .03, hexcol("#3a3430"), seg=6); kk += 1
        for a in np.arange(58, L - 22, 1.1):                                                           # 축대: 마름모로 엇갈려 쌓은 돌
            A, B = at(a) - n(a) * 3.65, at(a + 1.1) - n(a + 1.1) * 3.65; mid = (A + B) / 2; up = H1(*(mid - n(a) * 4.5)) - H1(*at(a))
            if up < .9: continue
            if not free(mid, 2.15) or not free(mid - n(a) * 1.0, 1.95):                                # 계단과 만나는 자리는 짧은 토막으로 계단 옆벽까지 바짝 붙여요
                for j in range(4):
                    u, v = A + (B - A) * j / 4, A + (B - A) * (j + 1) / 4; c = (u + v) / 2
                    if all(free(c - n(a) * k_, 1.72) for k_ in (0, .5)): lattice_wall(G, u, v, H1(*at(a)) + .1, H1(*at(a + 1.1)) + .1, min(1.9, .9 + up * .35), -n(a))
                continue
            h = min(1.9, .9 + up * .35); o = -n(a) * .45; y0, y1 = H1(*at(a)) + .1, H1(*at(a + 1.1)) + .1
            lattice_wall(G, A, B, y0, y1, h, -n(a)); last = a; G["ART_WALL"].append((A + n(a) * .105, B + n(a) * .105, y0, y1, h, float(a)))
            fa, fb = A + n(a) * .3, B + n(a) * .3; tt = (fb - fa) / np.hypot(*(fb - fa)); lw = hexcol("#d3dbe2"); ya_, yb_ = y0 - .02, y1 - .02                                              # 담 발치의 낮은 고리 울타리(야경 사진)
            MD.beam(V(fa, ya_ + .40), V(fb, yb_ + .40), .03, .035, lw); MD.beam(V(fa, ya_ + .06), V(fb, yb_ + .06), .03, .03, lw); MD.cyl((fa[0], fa[1]), .03, .03, ya_ - .1, ya_ + .5, lw, seg=6)
            for k in range(4):
                cc, yc = fa + (fb - fa) * (k + .5) / 4, ya_ + (yb_ - ya_) * (k + .5) / 4 + .12; arc_ = [(r * math.cos(v), r * math.sin(v)) for v in np.linspace(0, math.pi, 7) for r in (.115, .15)]
                for j in range(6): MD.quad(*[(cc[0] + tt[0] * u, yc + v * 1.5, cc[1] + tt[1] * u) for u, v in (arc_[j * 2], arc_[j * 2 + 1], arc_[j * 2 + 3], arc_[j * 2 + 2])], lw)
            for k in (int(a / 1.1 + .5) % 2,): q = mid - n(a) * (1.1 + k * 1.3) + (B - A) * (rr.random() - .5) * .6; y = max(H1(*q) - .1, y0 + h - .35); free(q, 2.4) and (bush("azalea" if (int(a / 2.2) + k) % 3 else "shrub", q[0], q[1], y, 1.0 + .3 * k, .85, HUES[int(a / 7) % 6] if (int(a / 2.2) + k) % 3 else None), occ(q))
        wh = hexcol("#dedfdb")
        for a in np.arange(70, L - 26, 1.8):                                                           # 흰 고리 울타리
            A, B = at(a) + n(a) * 3.75, at(a + 1.8) + n(a + 1.8) * 3.75
            if not free(A, 2.4) or not free(B, 2.4): continue
            y0, y1 = H1(*at(a)) + .1, H1(*at(a + 1.8)) + .1; G["RING_FENCE"].append((A, B, y0, y1)); m.beam(V(A, y0 + .74), V(B, y1 + .74), .04, .05, wh); MD.beam(V(A, y0 + .1), V(B, y1 + .1), .04, .04, wh); MD.cyl((A[0], A[1]), .035, .035, y0 - .3, y0 + .84, wh, seg=6); sphere(MD, A[0], y0 + .87, A[1], .06, wh, seg=6, rings=4)
            for k in range(5):
                c = A + (B - A) * (k + .5) / 5; y = y0 + (y1 - y0) * (k + .5) / 5 + .42; t = (B - A) / np.hypot(*(B - A))
                for j in range(8): e = [(r * math.cos(v), r * math.sin(v)) for v in (j * math.pi / 4, (j + 1) * math.pi / 4) for r in (.13, .17)]; MD.quad(*[(c[0] + t[0] * u, y + v * 1.6, c[1] + t[1] * u) for u, v in (e[0], e[1], e[3], e[2])], wh)
            if int(a / 1.8) % 2: q = at(a) + n(a) * 4.7; free(q, 2.2) and (bush("hedge", q[0], q[1], H1(*q), .7, .9, yaw=-math.atan2(-n(a)[0], n(a)[1])), occ(q))

    # ───── 석정루로 오르내리는 길: 분홍·회색 바둑판, 화강석 턱, 다듬은 산울타리, 긴 의자 ─────
    P = way(JP, "4665"); _c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Lf = float(_c[3]); MIX = [hexcol(c) for c in ("#b8705f", "#bd8f6c", "#b0664f", "#b98a70", "#b97563", "#a48d7c", "#b36b58", "#ad6a58")]
    at, n, L = tiles(P, 2.15, .525, 8, .2, lambda i, j: (PINK if (i // 4 + j // 2) % 2 else GREY) if i * .525 < Lf + 1 else MIX[int(abs(math.sin(i * 3.7 + j * 12.9)) * 977) % 8])            # 갈림길 위쪽은 붉은·누런 벽돌이 섞인 길 (사진 004)
    st_ = [hexcol(v) for v in ("#9a9488", "#8b867c", "#aaa498", "#7f7a72")]
    for k, a in enumerate(np.arange(Lf + 2.6, L - 4.5, .78)):                                         # 길 양옆에 늘어선 자연석
        for s in (-1, 1):
            q = at(a) + n(a) * s * (2.78 + rr.uniform(0, .25)); h = rr.uniform(.3, .62)
            if free(q, 2.5): ellipsoid(m, V(q, H1(*q) + h * .3), (rr.uniform(.34, .58), h, rr.uniform(.26, .4)), rr.uniform(0, 3), st_[(k + (s > 0)) % 4], n=7, k=5); occ(q)
            b = at(a) + n(a) * s * rr.uniform(3.6, 5.0)
            if k % 2 and free(b, 2.9): bush("shrub" if k % 4 == 1 else "azalea", b[0], b[1], H1(*b) - .05, 1.0, .8, None if k % 4 == 1 else "#c9282c"); occ(b)
    s = Lf + 8.2; R_ = n(s); R_ = R_ if R_[0] > 0 else -R_; q = at(s) + R_ * 4.9; y = H1(*q); ya = math.atan2(-R_[0], -R_[1]); gr, blk = hexcol("#bdb9ae"), hexcol("#1d2023"); B = Mesh()        # 敬天愛人 받침 위의 검은 빗돌
    B.box((0, -.6, 0), (2.1, 1.05, 1.25), gr, top=tint(gr, .12)); B.box((0, .45, 0), (1.7, .5, .95), shade(gr, .04), top=tint(gr, .12)); B.box((0, .95, 0), (1.3, .98, .4), blk, top=hexcol("#34383c"))
    for k in range(2): lathe_ = [(.5 * math.cos(v) * (1, .55)[k], .7 + .13 * math.sin(v) * (1, .6)[k], .485) for v in np.linspace(0, 2 * math.pi, 17)]; [B.beam(u, v, .03, .02, hexcol("#8f8b81")) for u, v in zip(lathe_, lathe_[1:])]
    for k in range(9): B.box((-.5 + k * .125, 1.08, .2), (.018, .72 - .05 * (k % 3), .008), hexcol("#8d9499"))
    for k, (u, w, h) in enumerate(((-.75, .62, .62), (.1, .42, .4), (.85, .6, .46), (1.6, .5, .55), (-1.6, .5, .42), (.45, .34, .25))): ellipsoid(B, (u, h * .25, 1.25 + .12 * (k % 2)), (w * .8, h, w * .6), k * .7, st_[k % 4], n=8, k=6)
    place(m, B, q[0], y, q[1], ya); f_ = -R_ * .64; SIGNS.append(dict(at=[float(q[0] + f_[0]), y + .26, float(q[1] + f_[1])], yaw=ya, w=1.5, h=.34, t="敬天愛人", bg="#bdb9ae", fg="#3a3833", edge="#bdb9ae", brush=True)); occ(q, 2)
    for x in np.arange(288, 316, 1.9):                                                                 # 돌계단 양옆 비탈의 덤불
        for z in np.arange(-34, -10, 1.9):
            q = np.array([x, z]) + rr.uniform(-.7, .7, 2)
            if free(q, 2.35) and not any(math.hypot(b[0] - q[0], b[2] - q[1]) < 1.5 for b in G["FOLIAGE"]["bushes"]) and not G["NEAR_MON"](*q): bush("shrub" if rr.random() < .72 else "azalea", q[0], q[1], H1(*q) - .08, rr.uniform(.8, 1.25), .8, HUES[int(rr.integers(6))])
    for a in np.arange(3, min(L - 9, Lf), 1.25):
        for s in (-1, 1):
            q = at(a) + n(a) * s * 2.95
            if free(q, 2.45): bush("hedge", q[0], q[1], H1(*q), .72, .95, yaw=-math.atan2(-n(a)[0], n(a)[1])); occ(q)
            if int(a) % 9 == 4 and rr.random() < .7: b = at(a) + n(a) * s * 4.4; free(b, 3.2) and (bush("azalea", b[0], b[1], H1(*b), 1.2, .85, HUES[int(a) % 6]), occ(b))
    for a, s in ((14, 1), (26, -1), (38, 1), (60, -1)): q = at(a) + n(a) * s * 1.72; seat(m, MD, q, -n(a) * s, H1(*at(a)) + .2)                # 등받이는 산울타리, 앉으면 길을 봐요

    # 석정루 마당 둘레: 위가 활처럼 굽은 갈색 쇠 울타리, 네 갈래 은빛 등
    P = way(JP, "4685"); P = P[:-1] if np.hypot(*(P[0] - P[-1])) < .5 else P; steel = hexcol("#8d8478"); c = P.mean(0); open_ = np.array([[240.0, 38.2], [239.0, 55.0]])
    for a, b in zip(P, np.roll(P, -1, 0)):
        k = max(1, round(np.hypot(*(b - a)) / 2.0))
        for i in range(k):
            p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; p, q = p + (c - p) * .03, q + (c - q) * .03; mid = (p + q) / 2
            if np.hypot(*(open_ - mid).T).min() < 3.4: continue
            y = H1(*mid) + .1; m.box((p[0], y - .3, p[1]), (.09, 1.45, .09), steel); m.beam(V(p, y + .2), V(q, y + .2), .05, .06, steel); X = [(p + (q - p) * u, y + .88 + .24 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 7)]
            for (u, yu), (v, yv) in zip(X, X[1:]): m.beam(V(u, yu), V(v, yv), .05, .06, steel)
            for u in np.linspace(.08, .92, 11): w = p + (q - p) * u; MD.beam(V(w, y + .2), V(w, y + .88 + .24 * math.sin(math.pi * u)), .022, .022, steel)
    for a, b in zip(P, np.roll(P, -1, 0)):                                                             # 마당 둘레 돌 테와 묻힌 옆면, 바깥 비탈의 덤불
        k = max(1, int(np.hypot(*(b - a)) / 1.3)); t = (b - a) / np.hypot(*(b - a)); o = np.array([-t[1], t[0]]); o = o if (a - c) @ o > 0 else -o
        for i in range(k):
            p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; mid = (p + q) / 2; yp, yq = H1(*p) + .15, H1(*q) + .15
            if np.hypot(*(open_ - mid).T).min() < 2.2: continue
            if min(p[0], q[0]) > 239.4 and max(p[1], q[1]) > 53.2 and min(p[1], q[1]) < 53.2:                    # 벚꽃길로 내려가는 계단 위로 테가 튀어나오지 않게 계단 옆에서 끊어요
                f_ = (53.2 - p[1]) / (q[1] - p[1]); r_ = p + (q - p) * f_; p, q = (p, r_) if p[1] < 53.2 else (r_, q)
                if np.hypot(*(q - p)) < .9: continue                                                       # 짧은 토막은 덩그러니 남으니 두지 않아요
                yp, yq = H1(*p) + .15, H1(*q) + .15
            elif min(p[0], q[0]) > 239.2 and min(p[1], q[1]) >= 53.2 and max(p[1], q[1]) < 57: continue
            v = [V(p - o * .1, yp), V(q - o * .1, yq), V(q + o * .3, yq), V(p + o * .3, yp)]; nn_ = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0])); m.quad(*(v if nn_[1] > 0 else v[::-1]), GRAN); lattice_wall(G, *((p + o * .3, q + o * .3, yp - 1.05, yq - 1.05)), 1.05, -o, caps=False)
            for d in (1.5, 3.0):
                w = mid + o * (d + rr.uniform(-.3, .3)) + t * rr.uniform(-.4, .4)
                if free(w, 2.4) and not G["BOCC"][int(w[1] - OZ0), int(w[0] - OX0)]: bush("azalea" if rr.random() < .5 else "shrub", w[0], w[1], H1(*w) - .05, rr.uniform(.8, 1.15), .75, HUES[int(rr.integers(6))]); occ(w)
    def globe_lamp(q):
        y, si = H1(*q), hexcol("#c3c8ca"); lathe(m, q[0], q[1], [(.15, y - .2), (.15, y + .3), (.07, y + .4), (.055, y + 3.9)], si, seg=10); [MD.cyl((q[0], q[1]), .08, .08, y + v, y + v + .09, hexcol("#2f9ac0"), seg=10) for v in (3.2, 3.4, 3.95)]
        for k in range(4): a = k * math.pi / 2 + .4; d = np.array([math.cos(a), math.sin(a)]); tube(MD, [V(q, y + 3.6), V(q + d * .35, y + 3.95), V(q + d * .62, y + 3.85), V(q + d * .62, y + 3.7)], [.03, .028, .025, .025], si, n=6); MD.cyl(tuple(q + d * .62), .17, .17, y + 3.6, y + 3.68, si, seg=10); sphere(MD, q[0] + d[0] * .62, y + 3.5, q[1] + d[1] * .62, .17, hexcol("#f6f1df"), seg=10, rings=7); G["GLOW"]["lamp"].append([float(q[0] + d[0] * .62), y + 3.5, float(q[1] + d[1] * .62)]) if k < 1 else None
        occ(q)
    for q in ((243.6, 40.4), (236.5, 60.0), (266.5, 13.5), (425.9, 48.4), (422.0, 57.6)): globe_lamp(np.array(q))

    # ───── 색칠한 산책로: 회색 조각돌 위 초록·하늘 물결, 북쪽 낮은 돌담과 철쭉, 남쪽 긴 의자 ─────
    P = way(JP, "4692"); north = P[:int(np.argmin(np.hypot(*(P - (400, -3)).T))) + 1]; south = P[int(np.argmin(np.hypot(*(P - (396, 2)).T))):]; atn, nn, Ln = arc(north); ats, ns, Ls = arc(south[::-1])
    cen = lambda u: (atn(u * Ln) + ats(u * Ls)) / 2; half = lambda u: np.hypot(*(atn(u * Ln) - ats(u * Ls))) / 2; us = np.linspace(.04, .985, 100)
    for ph, w, col, off in ((0, .55, "#8fae86", -.35), (2.2, .42, "#8db4c2", .3), (4.1, .3, "#a9c49a", .05)):
        for u, v in zip(us, us[1:]):
            q = []
            for x in (u, v): cc, e = cen(x), (ats(x * Ls) - atn(x * Ln)); e = e / (np.hypot(*e) + 1e-6); h = half(x); o = h * (off + .42 * math.sin(x * 34 + ph)); ww = w * (.6 + .5 * math.sin(x * 21 + ph * 2)); q += [np.clip(o - ww, -h + .12, h - .12), np.clip(o + ww, -h + .12, h - .12), cc, e]
            pts = [q[2] + q[3] * q[0], q[2] + q[3] * q[1], q[6] + q[7] * q[5], q[6] + q[7] * q[4]]
            if max(abs(q[0] - q[1]), abs(q[4] - q[5])) > .05: MD.quad(*[V(p, H1(*p) + .135) for p in pts], hexcol(col))
    for a in np.arange(20, Ln - 4, 1.5):
        A, B = atn(a) - 0, atn(a + 1.5); t = (B - A) / np.hypot(*(B - A)); o = np.array([t[1], -t[0]]); o = o if (atn(a) - cen(a / Ln)) @ o > 0 else -o; A, B, mid = A + o * .3, B + o * .3, (A + B) / 2 + o * .3
        if near_path(*mid)[0] < 2.4 or np.hypot(*(mid - G["RAMP_ENTRY"])) < 5.5 or G["NEAR_MON"](*mid): continue
        y0, y1 = H1(*A), H1(*B); m.quad(V(A, y0 - .3), V(B, y1 - .3), V(B, y1 + .58), V(A, y0 + .58), hexcol("#a9a294")); m.quad(V(A, y0 + .58), V(B, y1 + .58), V(B + o * .4, y1 + .58), V(A + o * .4, y0 + .58), hexcol("#c5bfb2")); MD.beam(V((A + B) / 2 - o * .02, (y0 + y1) / 2 + .02), V((A + B) / 2 - o * .02, (y0 + y1) / 2 + .5), .02, .03, hexcol("#7d776b")); MD.beam(V(A - o * .01, y0 + .27), V(B - o * .01, y1 + .27), .03, .02, hexcol("#7d776b"))
        q = mid + o * .85; bush("azalea" if int(a / 1.5) % 3 else "shrub", q[0], q[1], H1(*q) + .25, .85, .9, ("#f4eef0", "#f4eef0", "#e2557a", "#d8447f")[int(a / 6) % 4] if int(a / 1.5) % 3 else None); occ(q)
    for i, a in enumerate(np.arange(16, Ls - 8, 8.5)):
        t = ats(a + 1) - ats(a - 1); t /= np.hypot(*t); o = np.array([t[1], -t[0]]); o = o if (ats(a) - cen(a / Ls)) @ o > 0 else -o; q = ats(a) + o * .75
        if near_path(*q)[0] > 2 and not G["NEAR_MON"](*q): seat(m, MD, q, -o, H1(*q) + .05)
        q = ats(a + 4) + o * 2.2
        if near_path(*q)[0] > 2.4 and not plaz(q): plant("plane", q[0], q[1], H1(*q) - .1, 10.5); occ(q, 2)

    # ───── 안내판 · 화장실 · 비석 · 배드민턴장 ─────
    wood = hexcol("#7a4a33"); L_ = Mesh()
    for s in (-1, 1): L_.box((s * 1.75, -.4, 0), (.2, 3.2, .2), wood)
    L_.box((0, .55, 0), (3.4, 1.95, .1), hexcol("#8a5a40")); L_.box((0, 2.5, 0), (3.9, .14, .34), wood); L_.box((-.6, .72, .06), (1.95, 1.5, .03), hexcol("#e6eedb")); L_.box((1.05, .72, .06), (1.1, 1.5, .03), hexcol("#2f7f86"))
    for x, y, w, h, c_ in ((-.9, 1.3, .9, .6, "#a9cf8d"), (-.2, 1.5, .5, .5, "#bcd9a0"), (-.5, .95, 1.1, .25, "#cfe0b8"), (-.7, 1.35, 1.5, .05, "#f4f2ea"), (-.35, 1.2, .05, .9, "#f4f2ea"), (-1.1, 1.75, .4, .25, "#9cc3d6")): L_.box((x, y - h / 2, .085), (w, h, .02), hexcol(c_))
    def flat_(P, z, c_):                                                                              # 지도 위 납작한 조각
        for k in range(1, len(P) - 1): L_.tri((*P[0], z), (*P[k], z), (*P[k + 1], z), hexcol(c_))
    for c_, r, z in (("#b7d699", .62, .097), ("#9cc57d", .44, .1), ("#82b267", .26, .103)): flat_([(-.62 + r * 1.15 * (1 + .12 * math.sin(3 * a)) * math.cos(a), 1.46 + r * (1 + .1 * math.cos(2 * a + 1)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 19)[:-1]], z, c_)
    for P, c_, w_ in (([(-1.5, 1.0), (-1.15, 1.12), (-.85, 1.02), (-.4, 1.08), (.1, .95), (.32, 1.2)], "#f7f4ea", .04), ([(-1.15, 1.12), (-1.0, 1.45), (-.7, 1.62), (-.35, 1.55), (-.1, 1.75), (.2, 2.05)], "#f7f4ea", .035), ([(-.7, 1.62), (-.8, 1.9), (-.55, 2.1)], "#e6c789", .03), ([(-.4, 1.08), (-.3, 1.35), (-.35, 1.55)], "#e6c789", .03)):
        for p, q in zip(P, P[1:]): L_.beam((*p, .108), (*q, .108), w_, .008, hexcol(c_))
    for k, (x, y) in enumerate(((-1.12, 1.16), (-.72, 1.64), (-.36, 1.5), (-.1, 1.78), (-.56, 2.08), (.1, 1.0), (-.85, 1.35))): flat_([(x + .06 * math.cos(a), y + .06 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], .118, ("#d8402f", "#2f6db3", "#e08a1e")[k % 3])
    for k in range(6): L_.box((.62, .885 + k * .185, .09), (.1, .1, .02), hexcol(("#d8402f", "#2f6db3", "#e08a1e")[k % 3]))
    q = np.array([401.2, -7.4]); y = H1(*q); place(m, L_, q[0], y, q[1], .12); SIGNS.append(dict(at=[float(q[0] + .02), y + 2.84, float(q[1] + .1)], yaw=.12, w=2.5, h=.46, t="자유공원 안내도", bg="#eeeee6", fg="#2f8a4c", edge="#d8d8cf", atlas=True))
    for k, t_ in enumerate(("맥아더 장군 동상", "석정루", "연오정", "100주년 기념탑", "제물포구락부", "중앙광장", "학도의용대 호국기념탑")[:6]):
        c_, s_ = math.cos(.12), math.sin(.12); u_, z_ = 1.14, .1; SIGNS.append(dict(at=[float(q[0] + u_ * c_ + z_ * s_), y + .935 + k * .185, float(q[1] - u_ * s_ + z_ * c_)], yaw=.12, w=.86, h=.14, t=t_, bg="#2f7f86", fg="#f4f2ea", edge="#2f7f86", atlas=True))
    occ(q, 2); occ(q, 2)
    for x, z, r in ((398.4, -8.2, .9), (404.2, -8.6, .8), (399.8, -9.6, 1.1), (402.6, -9.8, 1.0)): bush("shrub", x, z, H1(x, z), r, 1.0)
    plant("redmaple", 398.0, -12.5, H1(398, -12.5) - .1, 6.2)
    T = Mesh(); T.box((0, -.8, 0), (5.2, 3.5, 2.9), hexcol("#b9b5ac")); T.box((0, 2.7, 0), (5.7, .22, 3.4), hexcol("#56595c")); T.box((0, 2.92, 0), (5.2, .14, 2.9), hexcol("#6d7173"))     # 화장실
    for u, t_ in ((-1.25, "#3b6fae"), (1.25, "#c24a5c")): T.box((u, 0, -1.46), (.95, 2.1, .06), hexcol("#4a4f53")); T.box((u + .72, 1.45, -1.47), (.3, .42, .05), hexcol(t_)); T.box((u, 2.16, -1.47), (1.6, .3, .04), hexcol("#8d9596"))
    for k in range(10): T.box((-2.5 + k * .555, .0, -1.452), (.02, 2.6, .02), hexcol("#a19d94"))
    at, n, L = arc(way(JP, "0407")); s = next(v for v in np.arange(0, L, .5) if at(v)[0] > 366.5); sg_ = 1 if (at(s) + n(s))[1] > at(s)[1] else -1; q = at(s) + n(s) * sg_ * 5.8; y = H1(*q); ya = math.atan2(*(n(s) * sg_))
    for u in (-1.25, 1.25): T.box((u, 1.98, -1.66), (1.7, .07, .5), hexcol("#6d7173")); T.box((u - .38, .95, -1.5), (.04, .34, .05), hexcol("#d9dcd8"))
    for s_ in (-1, 1): T.box((s_ * 2.61, 1.75, 0), (.05, .5, 1.6), hexcol("#7f97a0"))
    for k in range(12): T.box((-4.6 + k * .18, -.2, -1.2), (.05, 1.5, .05), hexcol("#3d8a5a"))            # 옆 초록 울타리
    for y_ in (.1, 1.15): T.box((-3.6, y_, -1.2), (2.1, .07, .06), hexcol("#3d8a5a"))
    place(m, T, q[0], y, q[1], ya); occ(q, 3)
    p_ = q + np.array([-math.sin(ya), -math.cos(ya)]) * 1.74; SIGNS.append(dict(at=[float(p_[0]), y + 2.81, float(p_[1])], yaw=ya + math.pi, w=1.5, h=.24, t="화장실", bg="#56595c", fg="#f4f2ea", edge="#56595c", atlas=True)); C_ = Mesh()
    for k in range(8): a0, a1 = math.pi * k / 8, math.pi * (k + 1) / 8; C_.quad(*[(x, 2.0 + .9 * math.sin(a), z) for a, x, z in ((a0, -1.2 * math.cos(a0), -2), (a1, -1.2 * math.cos(a1), -2), (a1, -1.2 * math.cos(a1), 2), (a0, -1.2 * math.cos(a0), 2))], hexcol("#2f9c94"))
    for x in (-1.2, 1.2): [C_.box((x, -.3, z), (.07, 2.35, .07), hexcol("#dfe2de")) for z in (-1.9, 1.9)]
    for z in (-1.9, 0, 1.9): [C_.beam((-1.2 * math.cos(a), 1.99 + .9 * math.sin(a), z), (-1.2 * math.cos(a + math.pi / 8), 1.99 + .9 * math.sin(a + math.pi / 8), z), .06, .06, hexcol("#dfe2de")) for a in np.arange(8) * math.pi / 8]
    C_.box((0, -.3, 0), (2.7, .38, 4.2), hexcol("#b7b1a4")); C_.box((.7, .5, 0), (.42, .07, 3.0), hexcol("#8b5f3f")); [C_.box((.7, .05, z), (.36, .45, .07), hexcol("#4a4743")) for z in (-1.2, 1.2)]
    q = at(s + 5.6) + n(s + 5.6) * sg_ * 5.9; place(MD, C_, q[0], H1(*q), q[1], ya); occ(q, 2)

    def apron(Q, l, w, up):
        """코트 둘레 흙빛 바닥과 낮은 자연석 담 (up = 비탈 위쪽 방향 ±1)."""
        G["fill_poly"](np.array([Q(x, z) for x, z in ((-l / 2 - 1.9, -w / 2 - 1.6), (l / 2 + 1.9, -w / 2 - 1.6), (l / 2 + 1.9, w / 2 + 1.6), (-l / 2 - 1.9, w / 2 + 1.6))]), .13, hexcol("#b8ab95"), hexcol("#a99c86"), step=1.4); st = [hexcol(v) for v in ("#9a9488", "#aaa498", "#87817a", "#b3ac9d")]
        for k in range(int((l + 3) / .62)):
            for r in range(2): p = Q(-l / 2 - 1.4 + k * .62 + r * .3, up * (w / 2 + 2.0 + .12 * r)); ellipsoid(m, V(p, H1(*Q(0, 0)) + .2 + r * .3), (.36, .2, .3), math.atan2(*(Q(1, 0) - Q(0, 0))[::-1]), st[(k * 3 + r) % 4], n=7, k=4)
            if k % 3 == 0: p = Q(-l / 2 - 1.2 + k * .62, up * (w / 2 + 3.1)); bush("azalea" if k % 2 else "shrub", p[0], p[1], max(H1(*p), H1(*Q(0, 0)) + .3), .8, .8, HUES[k % 6] if k % 2 else None); occ(p)
        p = Q(-l / 2 - 1.2, -up * (w / 2 + 1.1)); seat(m, MD, p, Q(0, up) - Q(0, 0), H1(*p) + .13)
    for c_, a, w, l in (((273.5, -72.0), math.radians(80), 6.1, 13.4), ((299.0, -91.0), math.radians(22), 6.1, 13.4)):
        c_ = np.array(c_); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); Q = lambda x, z: c_ + u * x + v * z; wl = hexcol("#eef0ea"); apron(Q, l, w, max((-1, 1), key=lambda s: H1(*Q(0, s * 11)))) if c_[0] < 280 else None
        G["fill_poly"](np.array([Q(x, z) for x, z in ((-l / 2 - .9, -w / 2 - .7), (l / 2 + .9, -w / 2 - .7), (l / 2 + .9, w / 2 + .7), (-l / 2 - .9, w / 2 + .7))]), .17, hexcol("#4f8a66"), hexcol("#478060"), step=2.0)
        def ln(x0, z0, x1, z1, t=.05):
            k = max(1, int(np.hypot(x1 - x0, z1 - z0) / 2)); d = np.array([x1 - x0, z1 - z0]) / np.hypot(x1 - x0, z1 - z0); e = np.array([-d[1], d[0]]) * t
            for i in range(k): p0, p1 = np.array([x0, z0]) + (np.array([x1 - x0, z1 - z0])) * i / k, np.array([x0, z0]) + (np.array([x1 - x0, z1 - z0])) * (i + 1) / k; MD.quad(*[V(Q(*p), H1(*Q(*p)) + .19) for p in (p0 - e, p1 - e, p1 + e, p0 + e)], wl)
        for x in (-l / 2, -l / 2 + .76, -1.98, 1.98, l / 2 - .76, l / 2): ln(x, -w / 2, x, w / 2)
        for z in (-w / 2, -w / 2 + .46, w / 2 - .46, w / 2): ln(-l / 2, z, l / 2, z)
        ln(-l / 2, 0, -1.98, 0); ln(1.98, 0, l / 2, 0); y = H1(*c_) + .15
        for z in (-w / 2, w / 2): p = Q(0, z); m.cyl((p[0], p[1]), .05, .05, y - .2, y + 1.55, hexcol("#3a5f8a"), seg=8); m.cyl((p[0], p[1]), .22, .2, y - .1, y + .12, hexcol("#3a5f8a"), seg=10)
        p0, p1 = Q(0, -w / 2), Q(0, w / 2); MD.beam(V(p0, y + 1.5), V(p1, y + 1.5), .03, .07, wl); [MD.beam(V(p0, y + h), V(p1, y + h), .008, .012, hexcol("#2c3a33")) for h in (.8, .95, 1.1, 1.25, 1.4)]
        for k in range(1, 40): p = p0 + (p1 - p0) * k / 40; MD.beam(V(p, y + .78), V(p, y + 1.5), .008, .008, hexcol("#2c3a33"))

    # ───── 철쭉 비탈과 병 조형물 (중앙광장 서남쪽 아래) ─────
    P = way(JP, "4673"); at, n, L = arc(P); sq = G["PARK_SQUARE"]; gap = G["square_gap"]
    for k in range(9):
        for a in np.arange(18, 62, 1.65 if k < 5 else 1.9):
            o = n(a); o = o if gap(*(at(a) + o * 6)) < gap(*(at(a) - o * 6)) else -o; q = at(a) + o * (4.4 + k * 1.75) + rr.normal(0, .18, 2)
            if float(gap(*q)) < 1.6 or not free(q, 3.2) or G["BOCC"][int(q[1] - OZ0), int(q[0] - OX0)]: continue
            red_ = (int(a / 6.6) + (k + 1) // 2) % 3 == 0 and (k * 7 + int(a)) % 5; bush("azalea" if red_ else "shrub", q[0], q[1], H1(*q) - .05, 1.15, .62, HUES[(int(a / 6.6) * 2 + k // 3) % 6] if red_ else None); occ(q)   # 둥글게 다듬은 초록 관목이 대부분이고 철쭉은 무더기로(항공사진)
    O_ = PLAZA_.spline(PLAZA_.OUT, 16); foot_ = G["CLUB_FOOT"] + G["CLUB_AXIS"] * G["CLUB_LEN"]; wall_ = [np.array([398.9, 57.1]), foot_, sq[11]]; cc = np.array([396.7, 25.3]); kk_ = 0   # 선체와 화강석 벽 바로 밑: 다듬은 초록·적갈색 관목이 대부분이고 붉은 철쭉 무더기는 군데군데(사진 047~049, 항공사진)
    for E, rows_ in ((O_, (1.6, 2.8, 4.1)), (wall_, (.9, 2.1, 3.3))):
        for A, B in zip(E, E[1:]):
            t = (B - A) / np.hypot(*(B - A)); o = np.array([-t[1], t[0]]); o = o if (A - cc) @ o > 0 else -o; L_w = np.hypot(*(B - A))
            for r_, d_ in enumerate(rows_):
                for s_ in np.arange(.4 + .3 * r_, L_w - .2, 1.15):
                    q = A + t * s_ + o * d_; rel = q - G["CLUB_FOOT"]; kk_ += 1
                    if abs(float(rel @ G["CLUB_SIDE"])) < 3.3 and -2 < float(rel @ G["CLUB_AXIS"]) < G["CLUB_LEN"] + 2 or not free(q, 2.6) or float(gap(*q)) < .5: continue
                    fl_ = r_ == 2 and (kk_ // 9) % 4 == 0; bush("azalea" if fl_ else "shrub", q[0], q[1], H1(*q) - .14, 1.1, .62, HUES[(kk_ // 36) % 2] if fl_ else ("#7f8a4c", "#8a8350", "#77904a", "#94804f")[(kk_ * 5 + r_) % 4]); occ(q)
    hv = np.array([392.0, 50.0]); gw = np.random.default_rng(2023)                                     # 전망 앞 비탈: 검붉은 단풍, 연둣빛 단풍, 크게 다듬은 철쭉(사진 020·022·023)
    for k in range(60):
        a_ = math.radians(gw.uniform(212, 262)); d_ = gw.uniform(11, 34); q = hv + d_ * np.array([math.sin(a_), -math.cos(a_)]); dr_, _, hw_, _ = G["nearest_road"](q[0], q[1])
        if not free(q, 2.8) or dr_[0] < hw_[0] + 1.6 or G["OCC"][int(q[1] - OZ0), int(q[0] - OX0)] or G["BOCC"][int(q[1] - OZ0), int(q[0] - OX0)]: continue
        if d_ > 17 and k % 2: plant(("redmaple", "maple", "redmaple", "maple", "zelkova")[k // 2 % 5], q[0], q[1], H1(*q) - .1, (4.6, 5.2, 4.2)[k % 3]); occ(q, 2)
        else: bush("azalea", q[0], q[1], H1(*q) - .2, 1.5 + .7 * gw.random(), .5, HUES[k % 6]); occ(q, 1)
    a = 34.0; o = n(a); o = o if gap(*(at(a) + o * 6)) < gap(*(at(a) - o * 6)) else -o; t = np.array([o[1], -o[0]]); c_ = at(a) + o * 3.1
    for k in range(64):
        q = c_ + t * rr.uniform(-3.6, 3.6) + o * rr.uniform(-.8, .8); y = H1(*q); h = rr.uniform(1.7, 2.9); e = q + rr.normal(0, .12, 2); MD.beam(V(q, y - .2), V(e, y + h), .022, .022, hexcol("#b9bfc2")); MD.cyl((e[0], e[1]), .055, .055, y + h - .05, y + h + .2, hexcol("#dfe9ea"), seg=7); MD.cyl((e[0], e[1]), .05, .02, y + h + .2, y + h + .29, hexcol("#c5d3d6"), seg=7)
    for k in range(13): q = c_ - o * 1.2 + t * (-4.2 + k * .7) + rr.normal(0, .12, 2); ellipsoid(m, V(q, H1(*q) + .12), (.45 + .2 * rr.random(), .32 + .14 * rr.random(), .36), rr.uniform(0, 3), hexcol(("#8c857a", "#a0998c", "#777168")[k % 3]), n=7, k=4)

    st = np.array([[305, -3], [341, 43]], float); d_ = (st[1] - st[0]) / np.hypot(*(st[1] - st[0]))                  # 숲속 돌계단 위로 나온 덤불은 걷어 내요
    def on_stair(x, z): q = np.array([x, z]) - st[0]; return -2 < q @ d_ < np.hypot(*(st[1] - st[0])) + 2 and abs(q[0] * d_[1] - q[1] * d_[0]) < 3.0
    entry = lambda x, z: in_e((x, z))
    for E_ in YARDS[:2]: G["mark_poly"](E_); G["mark_poly"](E_, G["PLAZOCC"])
    def on_yard(x, z):                                                                                # 연오정 앞 벽돌 마당 위의 풀
        for a, b, w in G["YARD_Y"]: t = (b - a) / np.hypot(*(b - a)); q = np.array([x, z]) - a; return -1 < q @ t < np.hypot(*(b - a)) + .5 and abs(q[0] * t[1] - q[1] * t[0]) < w
    G["FOLIAGE"]["bushes"][:] = [b for b in G["FOLIAGE"]["bushes"] if not on_stair(b[0], b[2]) and not entry(b[0], b[2]) and not on_yard(b[0], b[2])]
