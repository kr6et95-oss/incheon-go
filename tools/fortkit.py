"""조선 성곽을 짓는 도구: 이어진 돌 성벽, 진짜로 뚫린 총안이 있는 여장(타), 미석, 포좌, 돈대 돌문, 무지개문. (AI 생성 모형 아님, 2026-12-25)

재질 번호는 dapdong_kit 의 MAT(다듬은 돌·막돌…)를 같이 써요 → 장면의 walk.model.port 를 "dapdong" 으로 두어야 돌 무늬가 보여요.
- 여장: 한 타 약 3.2 m, 타 사이는 좁은 틈(타구). 타마다 총안 셋 — 가운데는 아래로 기운 근총안, 양옆은 곧은 원총안. 위는 지붕처럼 비스듬한 옥개석.
- 미석: 여장 바로 밑에 얇게 내민 돌 한 줄.
- 포좌: 안쪽은 넓고 바깥은 좁은 네모 포문. 위에 긴 이맛돌.
"""
import math
import numpy as np
from hanok_kit import V, C
from dapdong_kit import M, mix, shade

S = dict(wall=M("#b3aa98", "ashlar"), wall2=M("#aaa08d", "ashlar"), fort=M("#a89c84", "rubble"), core=M("#8f8778", "ashlar"), trim=M("#c2bbac", "stone"), trim2=M("#b3ac9c", "stone"), cap=M("#9d978a", "stone"), cap2=M("#8f897c", "stone"),
         walk=M("#b0a998", "slab"), para=M("#b9b1a0", "ashlar"), para2=M("#aea693", "ashlar"), hole=M("#6d675c", "stone"), dirt=M("#bfa276", "stucco"))
STONES = [M(c, "stone") for c in ("#a59c8a", "#b3a994", "#958c7b", "#bdb39d", "#8c8474", "#a99c80")]

def Q(m, a, b, c, d, col, out):
    """바깥쪽(out)을 보게 방향을 맞춘 네모."""
    a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d)); n = np.cross(b - a, c - a) + np.cross(c - a, d - a)
    m.quad(a, b, c, d, col) if np.dot(n, np.asarray(out, float)) >= 0 else m.quad(d, c, b, a, col)
def T3(m, a, b, c, col, out):
    a, b, c = (np.asarray(p, float) for p in (a, b, c)); m.tri(a, b, c, col) if np.dot(np.cross(b - a, c - a), np.asarray(out, float)) >= 0 else m.tri(c, b, a, col)
def P3(p, y): return V(p[0], y, p[1])
def N3(n): return V(n[0], 0, n[1])

def slab(m, a, b, n, o0, o1, y0, y1, col, top=None, ends=True):
    """a→b 를 따라 놓인 곧은 돌: 바깥쪽(n)으로 o0~o1, 높이 y0~y1."""
    a, b, n = (np.asarray(v, float) for v in (a, b, n)); p = [a + n * o0, b + n * o0, b + n * o1, a + n * o1]; t = N3((b - a) / max(np.linalg.norm(b - a), 1e-6))
    for i, o in ((0, -N3(n)), (1, t), (2, N3(n)), (3, -t)):
        if not ends and i in (1, 3): continue
        j = (i + 1) % 4; Q(m, P3(p[i], y0), P3(p[j], y0), P3(p[j], y1), P3(p[i], y1), col, o)
    Q(m, *[P3(q, y1) for q in p], top if top is not None else col, (0, 1, 0)); Q(m, *[P3(q, y0) for q in p], col, (0, -1, 0))

def merlon(m, a, b, n, y, h=.95, t=.62, holes=3, k=0, dip=.24):
    """여장 한 타: a→b(바깥 면이 지나는 줄), n = 바깥. 총안은 앞뒤로 뚫려 있어요."""
    a, b, n = (np.asarray(v, float) for v in (a, b, n)); L = np.linalg.norm(b - a); d = (b - a) / L; col = S["para"] if k % 2 else S["para2"]; w, hh, sill = .28, .32, h * .40
    F = lambda s, yy, o: P3(a + d * s - n * o, yy); cs = [L * f for f in {0: (), 1: (.5,), 2: (.3, .7), 3: (.18, .5, .82)}[holes if L > 1.9 else (1 if holes and L > 1.0 else 0)]]
    for o, out, dy in ((0.0, N3(n), 1), (t, -N3(n), 0)):
        s0 = 0.0
        for i, c in enumerate(cs):
            lo = y + sill - (dip if dy and i == len(cs) // 2 and len(cs) != 2 else 0); Q(m, F(s0, y, o), F(c - w / 2, y, o), F(c - w / 2, y + h, o), F(s0, y + h, o), col, out)
            Q(m, F(c - w / 2, y, o), F(c + w / 2, y, o), F(c + w / 2, lo, o), F(c - w / 2, lo, o), col, out); Q(m, F(c - w / 2, lo + hh, o), F(c + w / 2, lo + hh, o), F(c + w / 2, y + h, o), F(c - w / 2, y + h, o), col, out); s0 = c + w / 2
        Q(m, F(s0, y, o), F(L, y, o), F(L, y + h, o), F(s0, y + h, o), col, out)
    for s, out in ((0, -N3(d)), (L, N3(d))): Q(m, F(s, y, 0), F(s, y, t), F(s, y + h, t), F(s, y + h, 0), col, out)
    for i, c in enumerate(cs):                                                                       # 총안 속: 가운데 것은 바깥으로 갈수록 낮아져요
        lo = y + sill; lf = lo - (dip if i == len(cs) // 2 and len(cs) != 2 else 0); A, B = c - w / 2, c + w / 2
        Q(m, F(A, lf, 0), F(B, lf, 0), F(B, lo, t), F(A, lo, t), S["hole"], (0, 1, 0)); Q(m, F(A, lf + hh, 0), F(B, lf + hh, 0), F(B, lo + hh, t), F(A, lo + hh, t), S["hole"], (0, -1, 0))
        Q(m, F(A, lf, 0), F(A, lf + hh, 0), F(A, lo + hh, t), F(A, lo, t), S["hole"], N3(d)); Q(m, F(B, lf, 0), F(B, lf + hh, 0), F(B, lo + hh, t), F(B, lo, t), S["hole"], -N3(d))
    e, r, hc = .07, .15, .09; cc = S["cap"] if k % 3 else S["cap2"]                                     # 옥개석: 앞뒤로 비스듬한 지붕돌
    G = lambda s, yy, o: F(s, yy, o); y1 = y + h; s0, s1 = -.01, L + .01
    for o, oo, out in ((-e, t / 2, N3(n)), (t + e, t / 2, -N3(n))):
        Q(m, G(s0, y1, o), G(s1, y1, o), G(s1, y1 + hc, o), G(s0, y1 + hc, o), cc, out); Q(m, G(s0, y1 + hc, o), G(s1, y1 + hc, o), G(s1, y1 + hc + r, oo), G(s0, y1 + hc + r, oo), cc, out + V(0, 1, 0))
        Q(m, G(s0, y1, o), G(s1, y1, o), G(s1, y1, 0 if o < 0 else t), G(s0, y1, 0 if o < 0 else t), cc, (0, -1, 0))
    for s, out in ((s0, -N3(d)), (s1, N3(d))): Q(m, G(s, y1, -e), G(s, y1, t + e), G(s, y1 + hc, t + e), G(s, y1 + hc, -e), cc, out); T3(m, G(s, y1 + hc, -e), G(s, y1 + hc, t + e), G(s, y1 + hc + r, t / 2), cc, out)

def offset(P, closed=False):
    """줄의 점마다 바깥(진행 방향 오른쪽) 법선. 꺾인 곳은 이웃 토막의 가운데 방향, 벌어진 만큼 늘려요."""
    P = np.asarray(P, float); n = len(P); D = [(P[(i + 1) % n] - P[i]) for i in range(n if closed else n - 1)]; D = [d / np.linalg.norm(d) for d in D]; R = [np.array([-d[1], d[0]]) for d in D]; O = []
    for i in range(n):
        r0 = R[i - 1] if i > 0 or closed else R[0]; r1 = R[i] if i < len(R) else R[-1]; v = r0 + r1; v /= np.linalg.norm(v); O.append(v / max(.6, float(v @ r1)))
    return P, np.array(O)

def wall(m, P, base, top, t=1.8, para=.95, pt=.62, batter=.09, closed=False, unit=3.2, inner=True, holes=3, side=1, body=None, ibody=None, para_on=True, ibase=None, walk=None, misuk=True, ends=(True, True)):
    """이어진 성벽. P = 바깥 면 위 끝이 지나는 줄(평면), side = 1 이면 진행 방향의 오른쪽(+n)이 바깥. base(x, z) 바깥 땅, ibase 안쪽 땅, top(x, z) = 몸체 윗면 높이.
    여장은 토막마다 평평하게 얹혀 비탈에서는 계단처럼 층이 져요."""
    P, O = offset(P if side > 0 else P[::-1], closed); body = body or S["wall"]; ibody = ibody or body; ibase = ibase or base; n = len(P); K = n if closed else n - 1; Y = [float(top(*p)) for p in P]
    B = [float(min(base(*(P[i] + O[i] * .6)), base(*P[i]))) - .8 for i in range(n)]; I = [P[i] - O[i] * t for i in range(n)]; IB = [float(ibase(*I[i])) - .6 for i in range(n)]; ob = [P[i] + O[i] * batter * max(0, Y[i] - B[i]) for i in range(n)]
    for i in range(K):
        j = (i + 1) % n; nn = O[i] + O[j]; nn /= np.linalg.norm(nn); d = P[j] - P[i]; L = np.linalg.norm(d); d = d / L
        Q(m, P3(ob[i], B[i]), P3(ob[j], B[j]), P3(P[j], Y[j]), P3(P[i], Y[i]), body, N3(nn))
        if inner: Q(m, P3(I[i], IB[i]), P3(I[j], IB[j]), P3(I[j], Y[j]), P3(I[i], Y[i]), ibody, -N3(nn))
        Q(m, P3(P[i], Y[i]), P3(P[j], Y[j]), P3(I[j], Y[j]), P3(I[i], Y[i]), walk or S["walk"], (0, 1, 0))
        if misuk:                                                                                    # 미석
            a, b, a2, b2 = P[i] + O[i] * .09, P[j] + O[j] * .09, P[i], P[j]
            Q(m, P3(a, Y[i] - .16), P3(b, Y[j] - .16), P3(b, Y[j] + .02), P3(a, Y[i] + .02), S["trim"], N3(nn)); Q(m, P3(a, Y[i] + .02), P3(b, Y[j] + .02), P3(b2, Y[j] + .02), P3(a2, Y[i] + .02), S["trim"], (0, 1, 0)); Q(m, P3(a, Y[i] - .16), P3(b, Y[j] - .16), P3(b2, Y[j] - .16), P3(a2, Y[i] - .16), S["trim2"], (0, -1, 0))
        if para_on:
            q = max(1, int(round(L / unit)))
            for k in range(q):
                a, b = P[i] + d * (L * k / q + .035), P[i] + d * (L * (k + 1) / q - .035); y0, y1 = (Y[i] + (Y[j] - Y[i]) * f for f in (k / q, (k + 1) / q)); lo, hi = min(y0, y1), max(y0, y1); nd = np.array([-d[1], d[0]])
                if hi - lo > .02: slab(m, a, b, nd, -pt, 0, lo - .05, hi + .001, S["para2"])
                merlon(m, a, b, nd, hi, para, pt, holes, k=i * 7 + k)
    if not closed:
        for i, s, on in ((0, -1, ends[0]), (n - 1, 1, ends[1])):
            if not on: continue
            d = (P[1] - P[0] if i == 0 else P[-1] - P[-2]); d = d / np.linalg.norm(d) * s; Q(m, P3(ob[i], B[i]), P3(I[i], min(IB[i], B[i])), P3(I[i], Y[i]), P3(P[i], Y[i]), body, N3(d))

def arch_block(m, W_, D, y0, H, w, hs, col, ring, u0=None, u1=None, ringw=.42, n=16, vault=None, top=None):
    """무지개문이 뚫린 돌 몸체. 자기 좌표: 가운데 u = 0, 앞뒤 v = ±D/2, 문 폭 w, 반원이 시작하는 높이 hs, 전체 높이 H."""
    u0 = -W_ / 2 if u0 is None else u0; u1 = W_ / 2 if u1 is None else u1; r = w / 2; A = [math.pi * k / n for k in range(n + 1)]; vault = vault or col
    for s in (1, -1):
        v = s * D / 2; o = (0, 0, s); vo = v + s * .05; k_ = 13
        Q(m, V(u0, y0, v), V(-r, y0, v), V(-r, H, v), V(u0, H, v), col, o); Q(m, V(r, y0, v), V(u1, y0, v), V(u1, H, v), V(r, H, v), col, o)
        for a, b in zip(A, A[1:]): p, q = (r * math.cos(a), hs + r * math.sin(a)), (r * math.cos(b), hs + r * math.sin(b)); Q(m, V(p[0], p[1], v), V(q[0], q[1], v), V(q[0], H, v), V(p[0], H, v), col, o)
        for i in range(k_):                                                                          # 홍예석: 부챗살로 짠 돌(가운데 이맛돌은 조금 크게)
            a, b = math.pi * (i + .02) / k_, math.pi * (i + .98) / k_; pt = lambda a_, R_: V(R_ * math.cos(a_), hs + R_ * math.sin(a_), vo); c = ring[i % len(ring)]; e = r + ringw * (1.22 if i == k_ // 2 else 1 + .08 * (i % 2)); sd = V(0, 0, s * .06)
            Q(m, pt(a, r - .01), pt(b, r - .01), pt(b, e), pt(a, e), c, o); [Q(m, pt(a_, r - .01), pt(a_, e), pt(a_, e) - sd, pt(a_, r - .01) - sd, c, (math.sin(a_) * g_, -math.cos(a_) * g_, 0)) for a_, g_ in ((a, 1), (b, -1))]; Q(m, pt(a, e), pt(b, e), pt(b, e) - sd, pt(a, e) - sd, c, (math.cos(a), math.sin(a), 0)); Q(m, pt(a, r - .01), pt(b, r - .01), pt(b, r - .01) - sd, pt(a, r - .01) - sd, c, (-math.cos(a), -math.sin(a), 0))
        for sg in (-1, 1):
            for i in range(4):
                ya = y0 + (hs - y0) * i / 4; yb = y0 + (hs - y0) * (i + 1) / 4 - .02; e = ringw * (1 + .14 * (i % 2)); a, b = sorted((sg * (r - .01), sg * (r + e))); c = ring[(i * 2 + (sg > 0)) % len(ring)]
                Q(m, V(a, ya, vo), V(b, ya, vo), V(b, yb, vo), V(a, yb, vo), c, o); Q(m, V(sg * (r + e), ya, vo), V(sg * (r + e), yb, vo), V(sg * (r + e), yb, vo - s * .06), V(sg * (r + e), ya, vo - s * .06), c, (sg, 0, 0)); Q(m, V(sg * (r - .01), ya, vo), V(sg * (r - .01), yb, vo), V(sg * (r - .01), yb, vo - s * .06), V(sg * (r - .01), ya, vo - s * .06), c, (-sg, 0, 0)); Q(m, V(a, yb, vo), V(b, yb, vo), V(b, yb, vo - s * .06), V(a, yb, vo - s * .06), c, (0, 1, 0))
    for sg in (-1, 1): Q(m, V(sg * r, y0, -D / 2), V(sg * r, y0, D / 2), V(sg * r, hs, D / 2), V(sg * r, hs, -D / 2), vault, (-sg, 0, 0))
    for a, b in zip(A, A[1:]): p, q = (r * math.cos(a), hs + r * math.sin(a)), (r * math.cos(b), hs + r * math.sin(b)); Q(m, V(p[0], p[1], -D / 2), V(p[0], p[1], D / 2), V(q[0], q[1], D / 2), V(q[0], q[1], -D / 2), vault, (-math.cos((a + b) / 2), -math.sin((a + b) / 2), 0))
    for u, sg in ((u0, -1), (u1, 1)): Q(m, V(u, y0, -D / 2), V(u, y0, D / 2), V(u, H, D / 2), V(u, H, -D / 2), col, (sg, 0, 0))
    Q(m, V(u0, H, -D / 2), V(u1, H, -D / 2), V(u1, H, D / 2), V(u0, H, D / 2), top or S["walk"], (0, 1, 0))

def dondae(m, c, R, base, floor, t=2.8, h=2.55, para=.95, gates=(), ports=(), seg=2.0, gw=2.5, gh=2.2, pw=(2.0, 1.0), ph=(1.55, .95), sill=.62, body=None, stair=None, rf=None):
    """둥근 돈대. 바깥 반지름 R, 담 두께 t, 안마당 높이 floor, 담 높이 h. gates = 돌문 각도, ports = 포좌 각도(라디안). stair = 안쪽 계단이 시작하는 각도(시계 반대).
    rf(a) = 가운데에서 a 쪽 바깥 벽까지 거리: 둥글지 않은 돈대(실제 터 모양)일 때. 없으면 반지름 R 인 동그라미예요.
    돌려주는 값: 담 위 높이."""
    body = body or S["wall"]; top = floor + h; dr = (lambda a: rf(a) - R) if rf else (lambda a: 0.0); kf = (lambda a: R / rf(a)) if rf else (lambda a: 1.0); ri = R - t
    pt = lambda a, r, y: V(c[0] + (r + dr(a)) * math.cos(a), y, c[1] + (r + dr(a)) * math.sin(a))
    def tw(a):
        d = pt(a + .02, R, 0) - pt(a - .02, R, 0); return d / np.linalg.norm(d)
    out = lambda a: (lambda d: V(d[2], 0, -d[0]))(tw(a))
    cut = sorted([(a % (2 * math.pi), gw / 2 / (R - t * .5) * kf(a), "gate") for a in gates] + [(a % (2 * math.pi), (pw[0] / 2 + .02) / ri * kf(a), "port") for a in ports]); A = []
    for i, (a, w, k) in enumerate(cut):
        A.append((a - w, a + w, k)); nx = cut[(i + 1) % len(cut)]; e = nx[0] - nx[1] + (2 * math.pi if i == len(cut) - 1 else 0); n = max(1, int(round((e - a - w) * R / kf(a + w + (e - a - w) / 2) / seg)))
        A += [(a + w + (e - a - w) * k_ / n, a + w + (e - a - w) * (k_ + 1) / n, "wall") for k_ in range(n)]
    bo = lambda a: float(min(base(*(pt(a, R + .7, 0)[[0, 2]])), floor)) - .8
    for i, (a0, a1, k) in enumerate(A):
        am = (a0 + a1) / 2; O = out(am); kk = kf(am); b0, b1 = bo(a0), bo(a1); bt = lambda b: .07 * (top - b)
        Q(m, pt(a0, R, top), pt(a1, R, top), pt(a1, ri, top), pt(a0, ri, top), S["walk"], (0, 1, 0))
        for (ra, ya, yb, cc) in ((R + .09, top - .16, top + .02, S["trim"]),):
            Q(m, pt(a0, ra, ya), pt(a1, ra, ya), pt(a1, ra, yb), pt(a0, ra, yb), cc, O); Q(m, pt(a0, ra, yb), pt(a1, ra, yb), pt(a1, R, yb), pt(a0, R, yb), cc, (0, 1, 0)); Q(m, pt(a0, ra, ya), pt(a1, ra, ya), pt(a1, R, ya), pt(a0, R, ya), S["trim2"], (0, -1, 0))
        Q(m, pt(a0, ri - .06, top - .15), pt(a1, ri - .06, top - .15), pt(a1, ri - .06, top + .02), pt(a0, ri - .06, top + .02), S["trim2"], -O); Q(m, pt(a0, ri - .06, top + .02), pt(a1, ri - .06, top + .02), pt(a1, ri + .3, top + .02), pt(a0, ri + .3, top + .02), S["trim"], (0, 1, 0)); Q(m, pt(a0, ri - .06, top - .15), pt(a1, ri - .06, top - .15), pt(a1, ri, top - .15), pt(a0, ri, top - .15), S["trim2"], (0, -1, 0))
        if k == "wall":
            Q(m, pt(a0, R + bt(b0), b0), pt(a1, R + bt(b1), b1), pt(a1, R, top), pt(a0, R, top), body, O); Q(m, pt(a0, ri, floor - .3), pt(a1, ri, floor - .3), pt(a1, ri, top), pt(a0, ri, top), body, -O)
        elif k == "gate":                                                                            # 돌문: 네모 문틀과 긴 이맛돌
            y1 = floor + gh; Q(m, pt(a0, R, y1), pt(a1, R, y1), pt(a1, R, top), pt(a0, R, top), body, O); Q(m, pt(a0, ri, y1), pt(a1, ri, y1), pt(a1, ri, top), pt(a0, ri, top), body, -O); Q(m, pt(a0, R, y1), pt(a1, R, y1), pt(a1, ri, y1), pt(a0, ri, y1), S["trim2"], (0, -1, 0))
            for a, s in ((a0, 1), (a1, -1)):
                Q(m, pt(a, R + bt(bo(a)), bo(a)), pt(a, ri, floor - .3), pt(a, ri, y1), pt(a, R, y1), S["wall2"], tw(a) * s)
                for ra, rb, o in ((R - .02, R + .10, 1), (ri - .10, ri + .02, -1)): w = .42 / ra * -s * kk; aa = [a + s * .06 / ra * kk, a + w]; lo = floor - .25 if o < 0 else bo(a); [Q(m, pt(aa[0], rr, lo), pt(aa[1], rr, lo), pt(aa[1], rr, y1), pt(aa[0], rr, y1), S["trim"], O * o) for rr in ((rb,) if o > 0 else (ra,))]; [Q(m, pt(q, ra, lo), pt(q, rb, lo), pt(q, rb, y1), pt(q, ra, y1), S["trim2"], tw(a) * s * g) for q, g in ((aa[0], 1), (aa[1], -1))]
            for rr, o in ((R, 1), (ri, -1)):
                w = .62 / rr * kk; e0, e1, r1 = a0 - w, a1 + w, rr + .13 * o; N_ = 3                              # 이맛돌
                for q in range(N_): p0, p1 = e0 + (e1 - e0) * q / N_, e0 + (e1 - e0) * (q + 1) / N_; Q(m, pt(p0, r1, y1 - .06), pt(p1, r1, y1 - .06), pt(p1, r1, y1 + .32), pt(p0, r1, y1 + .32), S["trim"], O * o); Q(m, pt(p0, r1, y1 + .32), pt(p1, r1, y1 + .32), pt(p1, rr, y1 + .32), pt(p0, rr, y1 + .32), S["trim"], (0, 1, 0)); Q(m, pt(p0, r1, y1 - .06), pt(p1, r1, y1 - .06), pt(p1, rr, y1 - .06), pt(p0, rr, y1 - .06), S["trim2"], (0, -1, 0))
                for e, s in ((e0, -1), (e1, 1)): Q(m, pt(e, r1, y1 - .06), pt(e, r1, y1 + .32), pt(e, rr, y1 + .32), pt(e, rr, y1 - .06), S["trim"], tw(e) * s)
        else:                                                                                        # 포좌: 안은 넓고 밖은 좁은 네모 포문
            yi0, yi1 = floor + .02, floor + ph[0]; yo0 = floor + sill; yo1 = yo0 + ph[1]; h2 = pw[1] / 2 / R * kk; o0, o1 = am - h2, am + h2
            Q(m, pt(a0, ri, yi1), pt(a1, ri, yi1), pt(a1, ri, top), pt(a0, ri, top), body, -O)
            Q(m, pt(a0, R + bt(b0), b0), pt(a1, R + bt(b1), b1), pt(a1, R + .07 * (top - yo0), yo0), pt(a0, R + .07 * (top - yo0), yo0), body, O); Q(m, pt(a0, R + .07 * (top - yo1), yo1), pt(a1, R + .07 * (top - yo1), yo1), pt(a1, R, top), pt(a0, R, top), body, O)
            for p0, p1 in ((a0, o0), (o1, a1)): Q(m, pt(p0, R + .07 * (top - yo0), yo0), pt(p1, R + .07 * (top - yo0), yo0), pt(p1, R + .07 * (top - yo1), yo1), pt(p0, R + .07 * (top - yo1), yo1), body, O)
            rm = R - .9; m0, m1 = am - pw[1] / 2 / rm * kk, am + pw[1] / 2 / rm * kk                                  # 안방 → 좁은 포문
            Q(m, pt(a0, ri, yi0), pt(a1, ri, yi0), pt(m1, rm, yi0), pt(m0, rm, yi0), S["walk"], (0, 1, 0)); Q(m, pt(a0, ri, yi1), pt(a1, ri, yi1), pt(m1, rm, yi1), pt(m0, rm, yi1), S["trim2"], (0, -1, 0))
            for p, q, s in ((a0, m0, 1), (a1, m1, -1)): Q(m, pt(p, ri, yi0), pt(q, rm, yi0), pt(q, rm, yi1), pt(p, ri, yi1), S["wall2"], tw(am) * s)
            Q(m, pt(m0, rm, yi0), pt(m1, rm, yi0), pt(m1, rm, yo0), pt(m0, rm, yo0), S["wall2"], -O); Q(m, pt(m0, rm, yo0), pt(m1, rm, yo0), pt(o1, R + .1, yo0), pt(o0, R + .1, yo0), S["trim"], (0, 1, 0)); Q(m, pt(m0, rm, yi1), pt(m1, rm, yi1), pt(o1, R + .05, yo1), pt(o0, R + .05, yo1), S["trim2"], (0, -1, 0))
            for p, q, s in ((m0, o0, 1), (m1, o1, -1)): Q(m, pt(p, rm, yo0), pt(q, R + .1, yo0), pt(q, R + .05, yo1), pt(p, rm, yi1), S["wall2"], tw(am) * s)
            w = .34 / ri * kk; r1 = ri - .10                                                                    # 안쪽 이맛돌
            Q(m, pt(a0 - w, r1, yi1 - .02), pt(a1 + w, r1, yi1 - .02), pt(a1 + w, r1, yi1 + .36), pt(a0 - w, r1, yi1 + .36), S["trim"], -O); Q(m, pt(a0 - w, r1, yi1 + .36), pt(a1 + w, r1, yi1 + .36), pt(a1 + w, ri, yi1 + .36), pt(a0 - w, ri, yi1 + .36), S["trim"], (0, 1, 0)); Q(m, pt(a0 - w, r1, yi1 - .02), pt(a1 + w, r1, yi1 - .02), pt(a1 + w, ri, yi1 - .02), pt(a0 - w, ri, yi1 - .02), S["trim2"], (0, -1, 0))
            for e, s in ((a0 - w, -1), (a1 + w, 1)): Q(m, pt(e, r1, yi1 - .02), pt(e, r1, yi1 + .36), pt(e, ri, yi1 + .36), pt(e, ri, yi1 - .02), S["trim"], tw(e) * s)
        p0, p1 = pt(a0, R, 0)[[0, 2]], pt(a1, R, 0)[[0, 2]]; d = p1 - p0; L = np.linalg.norm(d); d = d / L; nd = np.array([d[1], -d[0]]); nd = nd if nd @ out(am)[[0, 2]] > 0 else -nd       # 여장
        merlon(m, p0 + d * .03, p1 - d * .03, nd, top + .02, para, .62, 3 if L > 1.9 else 1, k=i)
    if stair is not None:                                                                            # 안쪽 돌계단: 담을 따라 올라가요
        n = int(math.ceil(h / .2)); rs = h / n; w = 1.25; a = stair; st = .30 / (ri - .3) * kf(a + .2)
        for k in range(n):
            a0, a1 = a + st * k, a + st * (k + 1); y = floor + rs * (k + 1); r0 = ri - w; c_ = STONES[k % 2 * 3]
            Q(m, pt(a0, ri, y), pt(a1, ri, y), pt(a1, r0, y), pt(a0, r0, y), S["trim"], (0, 1, 0)); Q(m, pt(a0, ri, floor + rs * k), pt(a0, r0, floor + rs * k), pt(a0, r0, y), pt(a0, ri, y), S["trim2"], -tw(a0)); Q(m, pt(a0, r0, floor - .3), pt(a1, r0, floor - .3), pt(a1, r0, y), pt(a0, r0, y), S["wall2"], -out(a0))
        e0, e1 = a + st * n, a + st * n + 1.3 / ri * kf(a); Q(m, pt(e0, ri + .02, top + .02), pt(e1, ri + .02, top + .02), pt(e1, ri - w, top + .02), pt(e0, ri - w, top + .02), S["trim"], (0, 1, 0)); Q(m, pt(e0, ri - w, floor - .3), pt(e1, ri - w, floor - .3), pt(e1, ri - w, top + .02), pt(e0, ri - w, top + .02), S["wall2"], -out(e0)); Q(m, pt(e1, ri, floor - .3), pt(e1, ri - w, floor - .3), pt(e1, ri - w, top + .02), pt(e1, ri, top + .02), S["wall2"], tw(e1))
    return top

def ring_loft(m, rings, col, cap=True, cap_col=None):
    """같은 점 수의 고리들을 아래에서 위로 이어요(고리 = [(x, y, z)…], 바깥에서 볼 때 어느 방향이든 바깥을 보게 맞춰요)."""
    ce = np.mean(np.array(rings[0], float), axis=0)
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n):
            j = (i + 1) % n; q = (np.asarray(a[i], float) + np.asarray(a[j], float)) / 2 - ce; o = V(q[0], .2, q[2]); Q(m, a[i], a[j], b[j], b[i], col(i) if callable(col) else col, o)
    if cap:
        t = [np.asarray(p, float) for p in rings[-1]]; c = np.mean(t, axis=0)
        for i in range(len(t)): T3(m, c, t[i], t[(i + 1) % len(t)], cap_col or (col(0) if callable(col) else col), (0, 1, 0))

def bi(m, x, y, z, yaw, h=1.9, w=.8, t=.26, body=None, roof=True):
    """비석: 두 단 받침(위 모를 접은 네모), 몸돌, 추녀가 살짝 들린 지붕돌. yaw = 글이 있는 앞면이 보는 쪽(0 = +z)."""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda u, yy, v: V(x + u * c + v * s, y + yy, z - u * s + v * c); body = body or M("#74716c", "stone"); st = M("#a9a396", "stone"); R4 = lambda a, b, yy: [P(-a, yy, -b), P(a, yy, -b), P(a, yy, b), P(-a, yy, b)]
    ring_loft(m, [R4(w / 2 + .34, t / 2 + .34, -.3), R4(w / 2 + .34, t / 2 + .34, .16)], st); ring_loft(m, [R4(w / 2 + .22, t / 2 + .22, .16), R4(w / 2 + .22, t / 2 + .22, .38), R4(w / 2 + .12, t / 2 + .12, .46)], M("#9c9689", "stone"))
    ring_loft(m, [R4(w / 2, t / 2, .46), R4(w / 2, t / 2, .46 + h)], body, cap=not roof)
    if roof:
        y0 = .46 + h; E8 = lambda a, b, yy, up: [P(-a, yy + up, -b), P(0, yy, -b), P(a, yy + up, -b), P(a, yy, 0), P(a, yy + up, b), P(0, yy, b), P(-a, yy + up, b), P(-a, yy, 0)]
        A, B = w / 2 + .24, t / 2 + .24; ring_loft(m, [E8(w / 2 + .02, t / 2 + .02, y0, 0), E8(A, B, y0 + .03, .05), E8(A + .01, B + .01, y0 + .13, .06), E8(A * .72, B * .62, y0 + .25, .02), E8(A * .56, .10, y0 + .40, 0), E8(A * .56, .07, y0 + .47, .02)], st)
    return P

def mangju(m, x, y, z, h=1.35):
    """망주석: 여덟모 기둥과 연꽃 봉오리."""
    O = lambda r, yy: [V(x + r * math.cos(a), y + yy, z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8]; c = M("#aaa498", "stone")
    ring_loft(m, [O(.30, -.2), O(.30, .12)], c); ring_loft(m, [O(.17, .12), O(.15, h), O(.19, h + .03), O(.19, h + .10), O(.11, h + .15), O(.15, h + .26), O(.09, h + .38), O(.02, h + .46)], c)

def mound(m, x, y, z, r, h, col=None, seg=22):
    """봉분: 둥근 잔디 무덤과 밑을 두른 낮은 돌."""
    c = col or M("#7f9148", "turf"); k = 7; O = lambda rr, yy: [V(x + rr * math.cos(a), y + yy, z + rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, seg + 1)[:-1]]
    ring_loft(m, [O(r * 1.02, -.2), O(r * 1.02, .16)], S["trim2"]); ring_loft(m, [O(r * math.cos(t) + .001, .14 + h * math.sin(t)) for t in np.linspace(.02, math.pi / 2 - .02, k)], c)
