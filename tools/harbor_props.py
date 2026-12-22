"""인천항 내항의 배와 부두 크레인을 코드로 만듭니다. (AI 생성 아님)

월미도 걸어 보기 장면(전망대·갑문·테마파크)이 같이 써요. 내항 물 모양은 OpenStreetMap(© OpenStreetMap contributors, ODbL,
tools/ref/wolmi-water-osm.json)에서, 배·크레인 모양은 인천 내항 사진(자동차 운반선, 벌크선, 컨테이너선, 레벨 러핑 크레인)을
보고 큰 짜임을 따랐어요. 배를 대는 자리와 크기는 어림값이에요.
좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 바다열차 장면과 같은 원점(월미공원역).
"""
import math
import numpy as np
from glbkit import Mesh, hexcol
from shapely.geometry import Point, LineString

H = hexcol
WL = -0.75                                            # 물 높이 (장면 바다와 같음)
CC = [H(c) for c in ("#c8463a", "#2f6fb3", "#3f9a4a", "#e0a33a", "#6b6f73", "#e0783a", "#e9e4da", "#1f4f8f")]

class Local:
    """조각 안 좌표(x = 배 앞쪽, z = 오른쪽)로 그린 뒤 자리·방향(yaw)으로 옮겨 붙여요."""
    def __init__(self, out, x, z, yaw, y=0.0):
        self.out, self.o, self.c, self.s, self.y = out, np.array([x, y, z]), math.cos(yaw), math.sin(yaw), y
    def P(self, p):
        p = np.asarray(p, float); return np.array([self.o[0] + p[0] * self.c + p[2] * self.s, self.o[1] + p[1], self.o[2] - p[0] * self.s + p[2] * self.c])
    def tri(self, a, b, c, col): self.out.tri(self.P(a), self.P(b), self.P(c), col)
    def quad(self, a, b, c, d, col): self.out.quad(self.P(a), self.P(b), self.P(c), self.P(d), col)
    def box(self, cx, y0, cz, w, h, d, col, top=None):
        """가운데 (cx, cz), 바닥 y0, 크기 w(x)·h(y)·d(z)."""
        k = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        lo = [(cx + u, y0, cz + v) for u, v in k]; hi = [(cx + u, y0 + h, cz + v) for u, v in k]
        for j in range(4): self.quad(lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j], col)
        self.quad(*hi, top or col); self.quad(*lo, col)
    def beam(self, a, b, w, h, col): self.out.beam(self.P(a), self.P(b), w, h, col)
    def prism(self, ring, y0, y1, col, top=None):
        lo = [(x, y0, z) for x, z in ring]; hi = [(x, y1, z) for x, z in ring]; n = len(ring)
        for j in range(n): self.quad(lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j], col)
        c = np.mean(np.array(hi), axis=0)
        for j in range(n): self.tri(c, hi[j], hi[(j + 1) % n], top or col)

def hull_ring(L, B, bow=0.16, stern=0.04, n=7):
    """배 윤곽(위에서 본 모양): 뒤는 네모에 가깝고 앞은 뾰족해져요. x = -L/2(뒤) … +L/2(앞)."""
    xb = L / 2 - L * bow; pts = [(-L / 2, -B / 2 * 0.86), (-L / 2 + L * stern, -B / 2), (xb, -B / 2)]
    for k in range(1, n): t = k / n; pts.append((xb + (L / 2 - xb) * t, -B / 2 * math.cos(t * math.pi / 2) ** 0.8))
    pts.append((L / 2, 0.0))
    return pts + [(x, -z) for x, z in reversed(pts[1:-1])] + [(-L / 2, B / 2 * 0.86)]

def hull(S, L, B, fb, body, deck, band=H("#a8322c")):
    S.prism(hull_ring(L, B), WL - 1.2, WL + 1.0, band, top=body)                                    # 물 닿는 곳 빨간 띠
    S.prism(hull_ring(L, B * 1.004), WL + 1.0, fb, body, top=deck)
    S.prism(hull_ring(L * 0.99, B * 0.98), fb, fb + 1.1, body, top=deck)                             # 뱃전(난간 벽)
    S.box(L / 2 - 8, fb + 1.1, 0, 7, 0.9, B * 0.35, deck)                                          # 앞 갑판(선수루)

def deckhouse(S, x, B, fb, floors, col=H("#f2f0ea"), w=12.0):
    """선교(배를 모는 집): 층마다 창 띠, 꼭대기 양옆으로 튀어나온 날개."""
    fh = 2.8; d = B * 0.82
    for f in range(floors):
        y = fb + 1.1 + f * fh; S.box(x, y, 0, w, fh, d, col)
        S.box(x + w / 2 + 0.02, y + 1.0, 0, 0.06, 1.1, d * 0.86, H("#33475c"))
    yt = fb + 1.1 + floors * fh
    S.box(x + 1.0, yt, 0, w - 2.0, 2.8, B * 1.02, col, top=H("#d9dcdf"))
    S.box(x + w / 2 - 0.98, yt + 1.2, 0, 0.06, 1.2, B * 0.96, H("#2a3d52"))
    S.box(x - 2, yt + 2.8, 0, 2, 3.5, 2, H("#d9dcdf")); S.beam((x - 1, yt + 6.3, -2.5), (x - 1, yt + 6.3, 2.5), 0.2, 0.2, H("#d9dcdf"))
    return yt + 2.8

def funnel(S, x, y, B, col):
    S.box(x, y, 0, 5.0, 6.5, B * 0.28, col, top=H("#2b2b2b")); S.box(x, y + 4.6, 0, 5.1, 1.2, B * 0.285, H("#2b2b2b"))

def container_ship(out, x, z, yaw, L=170.0, B=27.0, rng=None):
    S = Local(out, x, z, yaw); fb = 7.5
    hull(S, L, B, fb, H("#24364f"), H("#7d8489"))
    xh = -L / 2 + 16; yt = deckhouse(S, xh, B, fb, 5); funnel(S, xh - 9, fb + 1.1, B, H("#c8463a"))
    for i, bx in enumerate(np.arange(xh + 14, L / 2 - 16, 13.4)):
        S.box(bx, fb + 1.1, 0, 12.6, 0.5, B * 0.92, H("#5a6168"))                                    # 덮개
        tiers = 2 + int(rng.integers(0, 4)) if rng is not None else 3
        for j, cz in enumerate(np.arange(-B / 2 + 2.6, B / 2 - 2.0, 2.5)):
            n = max(1, tiers - (1 if abs(cz) > B * 0.38 else 0))
            for k in range(n): S.box(bx, fb + 1.6 + k * 2.6, cz, 12.2, 2.55, 2.42, CC[(i * 5 + j * 3 + k) % len(CC)])
        if i % 3 == 1: S.box(bx - 6.8, fb + 1.1, 0, 0.4, 11, B * 0.96, H("#e0a33a"))                 # 고박 다리(노란 틀)

def bulk_carrier(out, x, z, yaw, L=180.0, B=30.0, rng=None):
    S = Local(out, x, z, yaw); fb = 8.5
    hull(S, L, B, fb, H("#7a2f2a"), H("#8e8a7f"), band=H("#3b2422"))
    xh = -L / 2 + 15; deckhouse(S, xh, B, fb, 4); funnel(S, xh - 8, fb + 1.1, B, H("#1f4f8f"))
    hx = np.linspace(xh + 18, L / 2 - 20, 6)
    for k, bx in enumerate(hx):
        S.box(bx, fb + 1.1, 0, 15, 1.6, B * 0.62, H("#6b7a4a"), top=H("#7d8c58"))                     # 짐칸 뚜껑
        S.beam((bx, fb + 2.7, -B * 0.31), (bx, fb + 2.7, B * 0.31), 0.25, 0.25, H("#5a6640"))
        if k < len(hx) - 1:                                                                         # 배에 달린 크레인
            cx = (bx + hx[k + 1]) / 2; side = (-1) ** k * B * 0.36
            S.box(cx, fb + 1.1, side * 0.2, 2.6, 9.0, 2.6, H("#e7c63a")); S.box(cx, fb + 10.1, side * 0.2, 3.6, 2.4, 3.6, H("#e7c63a"))
            S.beam((cx, fb + 11.0, side * 0.2), (cx + 13, fb + 23, side), 0.8, 0.8, H("#e7c63a"))
            S.beam((cx + 13, fb + 23, side), (cx + 13, fb + 13, side), 0.06, 0.06, H("#333333"))

def car_carrier(out, x, z, yaw, L=180.0, B=31.0, rng=None):
    """자동차 운반선: 상자처럼 높은 몸통, 선교가 앞쪽 꼭대기에 있어요 (인천 내항은 자동차를 많이 실어 날라요)."""
    S = Local(out, x, z, yaw); fb = 6.0; top = 31.0
    hull(S, L, B, fb, H("#21344d"), H("#21344d"))
    S.prism(hull_ring(L * .97, B * .97), WL - 1.0, fb + .6, H("#1a2a40"))                                 # 속판: 이음매 틈으로 하늘이 비치지 않게
    ring = hull_ring(L * 0.985, B, bow=0.12)
    ring = [(min(px, L * 0.47), pz) for px, pz in ring]
    S.prism(ring, fb, top, H("#f1efe8"), top=H("#d9dcdf"))
    S.prism([(px * 1.004, pz * 1.008) for px, pz in ring], fb - .4, fb + 6.0, H("#21344d"))
    S.prism([(px * 1.006, pz * 1.012) for px, pz in ring], fb + 5.7, fb + 6.1, H("#f1efe8"))                 # 남색과 흰색 사이 띠
    for sz in (-1, 1): S.box(L * .445, fb + 2.6, sz * B * .30, 1.6, 1.9, .5, H("#11161c"))                 # 닻 구멍
    for y in np.arange(fb + 8, top - 6.0, 4.4):                                                     # 층 줄무늬(통풍구): 회사 띠 아래까지만
        for sz in (-1, 1): S.box(-10, y, sz * (B / 2 + 0.03), L * 0.7, 0.35, 0.06, H("#cfd3d2"))
    for sz in (-1, 1): S.box(-6, top - 4.5, sz * (B / 2 + 0.05), L * 0.78, 1.6, 0.08, H("#1f4f8f"))       # 회사 띠
    for sz in (-1, 1):                                                                              # 구명정
        S.box(-L / 2 + 26, top - 9.0, sz * (B / 2 + 1.4), 9, 2.6, 2.6, H("#e0783a"), top=H("#f1efe8"))
    S.box(L * 0.0, fb + 0.8, B / 2 + 0.06, 14, 9, 0.08, H("#8a8f93"))                                 # 옆 경사판(닫힘)
    for x in np.arange(-L / 2 + 34, L * 0.3, 16.0):                                                    # 지붕 통풍구·노란 길
        for sz in (-1, 1): S.box(x, top, sz * (B / 2 - 6.5), 3.2, 1.6, 2.2, H("#e6e4dc"), top=H("#9aa0a4"))
    S.box(0, top + 0.01, 0, L * 0.75, 0.02, 0.8, H("#e0b43a"))
    S.beam((L * 0.25, top, 0), (L * 0.25, top + 9, 0), 0.4, 0.4, H("#e6e4dc")); S.beam((L * 0.25, top + 7, -3), (L * 0.25, top + 7, 3), 0.2, 0.2, H("#e6e4dc"))
    xb = L * 0.36; S.box(xb, top, 0, 9, 3.0, B * 0.9, H("#f1efe8"))
    S.box(xb + 4.52, top + 0.9, 0, 0.06, 1.3, B * 0.86, H("#2a3d52"))
    funnel(S, -L / 2 + 14, top, B, H("#1f4f8f"))
    S.quad((-L / 2 - 0.05, fb + 1, -7), (-L / 2 - 0.05, fb + 1, 7), (-L / 2 - 0.05, fb + 12, 7), (-L / 2 - 0.05, fb + 12, -7), H("#8a8f93"))   # 뒤쪽 경사판

def tug(out, x, z, yaw):
    S = Local(out, x, z, yaw)
    S.prism(hull_ring(28, 10, bow=0.3, n=5), WL - 0.8, 2.2, H("#c8463a"), top=H("#6b6f73"))
    S.box(1.0, 2.2, 0, 8, 2.6, 6.5, H("#f2f0ea")); S.box(1.5, 4.8, 0, 5.5, 2.2, 7.0, H("#f2f0ea"), top=H("#c8463a"))
    S.box(2.0, 5.6, 0, 5.4, 0.9, 7.04, H("#2a3d52")); S.box(-2.5, 4.8, 0, 1.4, 3.5, 1.4, H("#2b2b2b"))

def quay_crane(out, x, z, yaw, col=H("#e0783a"), rng=None, luff=0.0):
    """레벨 러핑 크레인: 레일 위 문 모양 다리 + 도는 기계실 + 물 쪽으로 뻗은 붐(앞 = 물 쪽)."""
    S = Local(out, x, z, yaw); g = 10.5; sp = 8.0; wcol = H("#f2f0ea")
    for sx in (-1, 1):
        for sz in (-1, 1): S.beam((sx * sp / 2, 0, sz * sp / 2), (sx * sp / 2 * 0.55, g, sz * sp / 2 * 0.55), 0.9, 0.9, col)
        S.box(sx * sp / 2, 0, 0, 1.6, 1.0, sp + 2.0, H("#3d4448"))                                    # 바퀴 상자
        S.beam((sx * sp / 2 * 0.75, g * 0.5, -sp / 2 * 0.78), (sx * sp / 2 * 0.75, g * 0.5, sp / 2 * 0.78), 0.5, 0.5, col)
    S.box(0, g, 0, 6.0, 1.2, 6.0, col)                                                                 # 도는 받침
    S.box(-1.5, g + 1.2, 0, 8.5, 5.0, 5.2, wcol, top=H("#cfd3d2"))                                    # 기계실
    S.box(2.9, g + 2.2, 2.0, 2.2, 2.4, 1.8, H("#2a3d52"))                                              # 운전실 창
    S.box(-6.4, g + 1.2, 0, 2.6, 3.4, 4.4, H("#9aa0a4"))                                              # 무게추
    S.beam((-1.0, g + 6.2, -1.6), (0.6, g + 17.0, 0), 0.6, 0.6, col); S.beam((-1.0, g + 6.2, 1.6), (0.6, g + 17.0, 0), 0.6, 0.6, col)   # A 틀
    a = math.radians(38 + luff); root = np.array([2.5, g + 4.0, 0.0]); tip = root + np.array([36 * math.cos(a), 36 * math.sin(a), 0])
    for sz in (-0.9, 0.9): S.beam(root + [0, 0, sz], tip + [0, 0, sz * 0.4], 0.55, 0.7, col)
    for t in np.linspace(0.1, 0.9, 6): S.beam(root + (tip - root) * t + [0, 0, -0.8], root + (tip - root) * t + [0, 0, 0.8], 0.2, 0.2, col)
    jt = tip + np.array([9.0, -4.5, 0]); S.beam(tip, jt, 0.6, 0.6, col)                                # 앞쪽 짧은 팔
    S.beam((0.6, g + 17.0, 0), tip + [0, 0.3, 0], 0.12, 0.12, H("#333333")); S.beam((0.6, g + 17.0, 0), (-6.0, g + 4.6, 0), 0.12, 0.12, H("#333333"))
    S.beam(jt, jt - [0, max(4.0, jt[1] - 8.0), 0], 0.06, 0.06, H("#333333")); S.box(jt[0], jt[1] - max(4.0, jt[1] - 8.0) - 1.2, 0, 1.2, 1.2, 1.2, H("#e0a33a"))

def shed(out, x, z, yaw, L, D, rng):
    S = Local(out, x, z, yaw); h = 9.0 + rng.uniform(-1, 2)
    S.box(0, 0, 0, L, h, D, H(rng.choice(["#e3ded3", "#d6d1c6", "#c9c4b8"])), top=H(rng.choice(["#3f78a8", "#6b8f5a", "#8a8f93"])))
    for k in np.arange(-L / 2 + 8, L / 2 - 4, 14): S.box(k, 0, -D / 2 - 0.03, 5.5, 6.0, 0.06, H("#8a8f93"))

def harbor(water_poly, land_poly, rng, avoid=(), skip_r=260.0, max_ships=12):
    """내항 둘레 긴 부두마다 배·크레인·창고를 놓아요. avoid=[(x, z)] 둘레 skip_r 안(갑문 등)은 비워요.
    돌려 줌: (Mesh, berths[(x, z, yaw, L)])"""
    out = Mesh(); berths = []
    edges = []
    poly = water_poly.simplify(6.0)
    for ring in [poly.exterior]:
        cs = list(ring.coords)
        for a, b in zip(cs[:-1], cs[1:]):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a)
            if L >= 150: edges.append((a, b, L))
    edges.sort(key=lambda e: -e[2])
    ships = [car_carrier, bulk_carrier, container_ship, car_carrier, bulk_carrier]
    n_ship = 0
    for a, b, L in edges:
        t = (b - a) / L; nrm = np.array([t[1], -t[0]])
        mid = (a + b) / 2
        if not water_poly.contains(Point(*(mid + nrm * 25))): nrm = -nrm                      # nrm = 물 쪽
        if not water_poly.contains(Point(*(mid + nrm * 25))) or not land_poly.buffer(3).contains(Point(*(mid - nrm * 15))): continue
        yaw_ship = math.atan2(-t[1], t[0])                                                    # 배 앞 = 선분 방향
        yaw_crane = math.atan2(-nrm[1], nrm[0])                                               # 크레인 앞 = 물 쪽
        s = 30.0
        while s + 120 < L - 20 and n_ship < max_ships:
            Ls = float(rng.choice([150.0, 170.0, 185.0]))
            c = a + t * (s + Ls / 2)
            if any(math.hypot(c[0] - p, c[1] - q) < skip_r for p, q in avoid): s += Ls + 40; continue
            if rng.random() < 0.75:
                B = 28.0 + rng.uniform(-2, 3); sc = c + nrm * (B / 2 + 3.0)
                fn = ships[n_ship % len(ships)]; fn(out, sc[0], sc[1], yaw_ship, L=Ls, B=B, rng=rng)
                berths.append((float(sc[0]), float(sc[1]), yaw_ship, Ls)); n_ship += 1
                for k in (-0.25, 0.2):
                    cc = c + t * (Ls * k) - nrm * 9.0
                    quay_crane(out, cc[0], cc[1], yaw_crane, col=H("#e0783a") if n_ship % 2 else H("#c8463a"), luff=float(rng.uniform(-10, 14)))
                if rng.random() < 0.5:
                    tc = c + t * (Ls / 2 + 25) + nrm * 22; tug(out, tc[0], tc[1], yaw_ship + math.pi * (rng.random() < 0.5))
            s += Ls + 35
    return out, berths
