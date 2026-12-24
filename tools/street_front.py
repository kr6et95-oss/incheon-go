"""가게 앞면을 짓는 부품 모음 (차이나타운 실제 건물용). chinatown_street.py 가 써요.
앞면 좌표: u = 보는 사람의 오른쪽, y = 위, d = 길 쪽으로 나온 거리(미터)."""
import math
import numpy as np
from glbkit import Mesh, hexcol as _hex
from walkkit import shade, tint, place
from figures import sphere

hexcol = lambda c: np.asarray(_hex(c), float)
GOLDC, DARK = hexcol("#d9a741"), hexcol("#26292d")
GLASS, GLASS2, WHITE, STEEL = (hexcol(c) for c in ("#2f4a55", "#456a73", "#eeebe3", "#9ba3a8"))
col_ = lambda c: hexcol(c) if isinstance(c, str) else np.asarray(c, float)


class Front:
    """건물 한 면. 몸채는 m(걷기 계산에 쓰는 판), 잔손질은 MD(가까이에서만 그리는 판)에 넣어요."""

    def __init__(self, G, a, b, y0, height):
        self.G, self.a, self.b = G, np.asarray(a, float), np.asarray(b, float)
        self.w = float(np.hypot(*(self.b - self.a))); self.t = (self.b - self.a) / self.w
        self.n = np.array([-self.t[1], self.t[0]]); self.c = (self.a + self.b) / 2
        self.y0, self.h, self.yaw = y0, height, math.atan2(self.n[0], self.n[1])
        self.M, self.B = Mesh(), Mesh(); self.top = None                                               # top: 벽 꼭대기(지붕 턱까지). 처마가 그 위에 뜨지 않게

    def done(self):
        for layer, part in ((self.G["MD"], self.M), (self.G["m"], self.B)):
            if part.p: place(layer, part, self.c[0], self.y0, self.c[1], self.yaw)

    def at(self, u, d): return self.c + self.t * u + self.n * d

    def slab(self, u0, u1, y0, y1, d0, d1, col, body=False, **k):
        if self.top is not None and y1 > self.top and u1 - u0 > self.w * .5: self.top = y1
        self.G["slab"](self.B if body else self.M, u0, u1, y0, y1, d0, d1, col_(col), **k)

    def quad(self, u0, u1, y0, y1, d, col): self.M.quad((u0, y0, d), (u1, y0, d), (u1, y1, d), (u0, y1, d), col_(col))

    def grad(self, u0, u1, y0, y1, d, lo, hi, skew=0.0):
        """위아래 색이 이어지는 판 (유리에 비친 하늘, 가게 안 불빛)."""
        M = self.M; n = len(M.p); M.p += [(u0, y0, d), (u1, y0, d), (u1 - skew, y1, d), (u0 - skew, y1, d)]; M.c += [col_(lo), col_(lo), col_(hi), col_(hi)]; M.i += [n, n + 1, n + 2, n, n + 2, n + 3]

    def glass(self, u0, u1, y0, y1, d, base):
        """유리 한 장: 아래는 어둡고 위는 하늘이 비쳐 밝아요. 자리마다 커튼이나 블라인드가 있기도 해요."""
        ym = y0 + (y1 - y0) * .45; sky = base * .45 + hexcol("#a9c3cb") * .55
        self.grad(u0, u1, y0, ym, d, base * .8, base * 1.15); self.grad(u0, u1, ym, y1, d, base * 1.15, sky); k = int(abs(math.sin((self.c[0] + u0) * 3.7 + (self.y0 + y0) * 5.1 + self.c[1])) * 1000) % 7
        if k == 1: self.quad(u0, u1, y1 - (y1 - y0) * .42, y1, d + .008, "#cfc9ba")
        elif k == 3 and u1 - u0 > .5: q = (u1 - u0) * .24; self.quad(u0, u0 + q, y0, y1, d + .008, "#d6cdb9"); self.quad(u1 - q, u1, y0, y1, d + .008, "#d6cdb9")
        elif u1 - u0 > .55 and y1 - y0 > .9: q = (u1 - u0) * .16; e = (u1 - u0) * .3; self.grad(u1 - q * 1.6, u1 - q * .6, y0 + .02, y1 - .02, d + .006, base * 1.25, sky * 1.12, skew=e)

    def disc(self, u, y, d, r, col, n=20, ring=None): self.G["disc"](self.M, (u, y, d), (0, 0, 1), r, col_(col), n, (ring[0], col_(ring[1])) if ring else None)

    def _sign(self, q, y, yaw, w, h, t, bg, fg, edge, **k):
        self.G["SIGNS"].append(dict(at=[round(float(q[0]), 3), round(float(self.y0 + y), 3), round(float(q[1]), 3)], yaw=round(yaw, 4),
                                    w=round(w, 2), h=round(h, 2), t=t, bg=bg, fg=fg, edge=edge or bg, atlas=True, **k))

    def text(self, u, y, w, h, t, d, bg, fg, edge=None, **k):
        """간판 글씨판 (u, y = 가운데). 여러 간판을 한 장에 모아 그려요(atlas)."""
        self._sign(self.at(u, d), y, self.yaw, w, h, t, bg, fg, edge, **k)

    def board(self, u, y, w, h, t, bg, fg, edge=None, d=.12, depth=.14, **k):
        """벽 간판: 두께 있는 판 + 글씨. y = 아래 높이."""
        self.slab(u - w / 2, u + w / 2, y, y + h, d - .12, d + depth, edge or bg)
        self.text(u, y + h / 2, w - .06, h - .06, t, d + depth + .015, bg, fg, edge, **k)

    def blade(self, u, y, w, h, t, bg, fg, edge=None, d=.25, **k):
        """길 쪽으로 튀어나온 세로 간판. 양면에 글씨가 있어요."""
        self.slab(u - .09, u + .09, y, y + h, d, d + w, edge or bg, back=True)
        for yy in (y + h * .18, y + h * .82): self.slab(u - .03, u + .03, yy, yy + .07, 0, d, STEEL)
        for s in (-1, 1): self._sign(self.at(u + s * .105, d + w / 2), y + h / 2, self.yaw + s * math.pi / 2, w - .05, h - .05, t, bg, fg, edge, vertical=True, **k)

    def window(self, u0, u1, y0, y1, frame, mull=1, glass=None, transom=None, d=.03, sill=True):
        f = col_(frame); g = GLASS if glass is None else glass; p = (u1 - u0) / (mull + 1)
        for i in range(mull + 1): self.glass(u0 + i * p, u0 + (i + 1) * p, y0, y1, d, g)
        self.G["win_frame"](self.M, u0, u1, y0, y1, d, f, t=.07, d=.09, mull=mull, transom=transom)
        if sill: self.slab(u0 - .1, u1 + .1, y0 - .17, y0 - .08, 0, .16, tint(f, .25))

    def row(self, n, y0, y1, frame, gap=.5, mull=1, u0=None, u1=None, **k):
        """같은 창 n개를 한 줄로."""
        a = -self.w / 2 + .5 if u0 is None else u0; b = self.w / 2 - .5 if u1 is None else u1; p = (b - a) / n
        for i in range(n): self.window(a + i * p + gap / 2, a + (i + 1) * p - gap / 2, y0, y1, frame, mull, **k)

    def shop(self, u0, u1, h, frame, glass=None, d=.03):
        """1층 유리문: 문짝 사이 살, 손잡이, 유리 안으로 비치는 선반과 물건."""
        f = col_(frame); n = max(1, round((u1 - u0) / 1.15)); p = (u1 - u0) / n; mid = n // 2; g = hexcol("#39454a") if glass is None else glass
        self.grad(u0, u1, 0, .95, d, g * .6, g * .9 + hexcol("#7a5a38") * .18); self.grad(u0, u1, .95, 1.9, d, g * .9 + hexcol("#7a5a38") * .18, g + hexcol("#b98a55") * .4); self.grad(u0, u1, 1.9, h, d, g + hexcol("#b98a55") * .4, g * .8 + hexcol("#9db6bd") * .3)
        rr = np.random.default_rng(int(abs(self.c[0] * 71 + self.c[1] * 13 + u0 * 7)) + 3)                        # 유리 안 진열장: 선반 두 줄과 작은 상자·병, 천장 등
        for i in range(n):
            if mid - 1 <= i <= mid and n > 2: continue                                                 # 문짝 안은 비워요
            a, b = u0 + i * p + .12, u0 + (i + 1) * p - .12
            for y in (.78, 1.28):
                self.quad(a, b, y - .03, y, d + .008, "#6d4c33"); u = a + .03
                while u < b - .09:
                    q, t = .07 + .09 * rr.random(), .12 + .2 * rr.random(); self.quad(u, min(b, u + q), y, y + t, d + .01, ("#b98d5c", "#8f3a32", "#d8c9a6", "#5d6f5a", "#7a5138", "#c9a24a")[int(rr.integers(0, 6))]); u += q + .03 + .05 * rr.random()
            self.disc((a + b) / 2, h - .32, d + .01, .07, "#ffe3a6", 8)
            self.grad(a + p * .42, a + p * .56, .18, h - .1, d + .014, g * 1.05, g * .75 + hexcol("#a9c3cb") * .45, skew=p * .26)
        for i in range(n + 1): self.slab(u0 + i * p - .04, u0 + i * p + .04, 0, h, d, d + .1, f, bottom=False)
        self.slab(u0, u1, h - .08, h + .04, d, d + .12, f); self.slab(u0, u1, 0, .16, d, d + .08, f)
        if 0 < mid < n:
            for s in (-.13, .13): self.slab(u0 + mid * p + s - .02, u0 + mid * p + s + .02, .85, 1.3, d + .1, d + .15, STEEL)

    def awning(self, u0, u1, y, depth, col, drop=.45, val=.24, stripe=None, text=None, fg="#ffffff"):
        """천 차양: 경사면 + 앞에 늘어진 단 + 양옆 세모 + 받침 팔."""
        c = hexcol(col); c2 = hexcol(stripe) if stripe else shade(c, .05); n = max(2, round((u1 - u0) / .45)); p = (u1 - u0) / n; M = self.M
        for i in range(n):
            a, b, cc = u0 + i * p, u0 + (i + 1) * p, c if i % 2 else c2
            M.quad((a, y, .05), (b, y, .05), (b, y - drop, depth), (a, y - drop, depth), cc)
            M.quad((a, y - drop, depth), (b, y - drop, depth), (b, y - drop - val, depth + .01), (a, y - drop - val, depth + .01), cc)
        M.quad((u0, y - .05, .05), (u1, y - .05, .05), (u1, y - drop - .04, depth - .02), (u0, y - drop - .04, depth - .02), shade(c, .35))
        for u in (u0, u1):
            M.tri((u, y, .05), (u, y - drop, depth), (u, y - drop, .05), shade(c, .12))
            M.beam((u, y - drop - .25, .08), (u, y - drop, depth - .05), .035, .035, STEEL)
        if text: self.text((u0 + u1) / 2, y - drop - val / 2, min(u1 - u0 - .3, .3 * len(text) + .6), val - .02, text, depth + .03, col, fg)

    def eave(self, u0, u1, y, depth, t1, t2, drop=.4, fascia=None, under=None, rib=.3, curl=.4):
        if self.top is not None: y = min(y, self.top + .05)
        self.G["tile_eave"](self.M, u0, u1, y, y - drop, .02, depth, t1, t2, shade(t1, .35) if fascia is None else fascia,
                            shade(t1, .5) if under is None else under, rib=rib, ends=False, curl=curl)

    def pillars(self, us, h, col, r=.17, d=.3, base=True):
        for u in us:
            g = min(0.0, self.G["H1"](*self.at(u, d)) - self.y0)                                       # 비탈: 기둥과 주춧돌은 그 자리 땅에 앉아요
            self.B.cyl((u, d), r, r, g - .6, h, col_(col), seg=12)
            if base: self.M.cyl((u, d), r * 1.5, r * 1.3, g - .3, g + .22, hexcol("#b9b2a3"), seg=12)

    def band(self, y0, y1, d, col, u0=None, u1=None): self.slab(-self.w / 2 if u0 is None else u0, self.w / 2 if u1 is None else u1, y0, y1, 0, d, col)

    def grid(self, dy, du, col, y0=0, y1=None, d=.015):
        """타일 줄눈 (가는 줄)."""
        y1 = self.h if y1 is None else y1; w = self.w / 2; t = min(.011, dy * .04 + .002)
        for y in np.arange(y0 + dy, y1, dy): self.quad(-w, w, y - t, y + t, d, col)
        for u in np.arange(-w + du, w, du): self.quad(u - t, u + t, y0, y1, d, col)

    def slats(self, step, col, y0, y1, u0=None, u1=None, depth=.07):
        """세로 나무 살."""
        a, b = (-self.w / 2 if u0 is None else u0), (self.w / 2 if u1 is None else u1); cs = [hexcol(col), shade(hexcol(col), .18), tint(hexcol(col), .1)]
        for i in range(int((b - a) / step)):
            u = a + (i + .5) * step; self.slab(u - step * .31, u + step * .31, y0, y1, 0, depth, cs[(i * 7) % 3], bottom=False, top=False)

    def fret(self, u0, u1, y0, y1, col, d=.06, seal=None):
        """붉은 중국식 창살: 바깥 테 + 어긋난 回 무늬 + 가운데 둥근 글자판."""
        c = hexcol(col); self.quad(u0, u1, y0, y1, d - .045, "#2b2625"); q = .05
        def bar(a, b, e, f): self.slab(a, b, e, f, d - .04, d, c, bottom=False, top=False, sides=False)
        for r in ((u0, u1, y0, y0 + .1), (u0, u1, y1 - .1, y1), (u0, u0 + .1, y0, y1), (u1 - .1, u1, y0, y1)): bar(*r)
        nx, ny = max(2, round((u1 - u0) / .62)), max(1, round((y1 - y0) / .62)); px, py = (u1 - u0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                a, e = u0 + i * px, y0 + j * py
                if (i + j) % 2:
                    bar(a, a + px, e + py / 2 - q / 2, e + py / 2 + q / 2); bar(a + px * .25, a + px * .25 + q, e, e + py / 2); bar(a + px * .75, a + px * .75 + q, e + py / 2, e + py)
                else:
                    bar(a + px / 2 - q / 2, a + px / 2 + q / 2, e, e + py); bar(a, a + px / 2, e + py * .25, e + py * .25 + q); bar(a + px / 2, a + px, e + py * .75, e + py * .75 + q)
        if seal:
            r = min(u1 - u0, y1 - y0) * .27; u, y = (u0 + u1) / 2, (y0 + y1) / 2; self.disc(u, y, d + .015, r, c, 24, (r * .88, "#8f2a24"))
            self.text(u, y, r * 1.15, r * 1.15, seal, d + .04, "#8f2a24", "#f0d9b0", brush=True)

    def posters(self, u0, u1, y0, y1, cols=("#c62f2a", "#f0c23a", "#f4efe2"), d=.04):
        """가게 앞 메뉴 사진판: 바탕색 위에 접시와 글줄."""
        n = max(1, round((u1 - u0) / .85)); p = (u1 - u0) / n
        for i in range(n):
            a, b = u0 + i * p + .05, u0 + (i + 1) * p - .05; c = cols[i % len(cols)]; r = min((b - a) * .36, (y1 - y0) * .2)
            self.slab(a, b, y0, y1, d - .03, d + .05, c); self.disc((a + b) / 2, y0 + (y1 - y0) * .36, d + .06, r, "#f6f1e6", 14, (r * .76, ("#5a2f1c", "#c8662a", "#e2b25a")[i % 3]))
            for k in range(3): self.quad(a + .08, b - .08 - .1 * (k % 2), y1 - .16 - k * .13, y1 - .1 - k * .13, d + .06, "#a3261f" if c == "#f4efe2" else "#fff3c8")

    def stall(self, u0, u1, col, top="#e9dcc0", goods="#e8b866", h=.95, depth=.75):
        """가게 앞 판매대와 그 위 빵."""
        self.slab(u0, u1, -.35, h, .25, .25 + depth, col, body=True); self.slab(u0 - .04, u1 + .04, h, h + .05, .22, .28 + depth, top)
        for i in range(int((u1 - u0 - .1) / .3)):
            for j in range(2): sphere(self.M, u0 + .2 + i * .3, h + .12, .45 + j * .3, .125, hexcol(goods), seg=7, rings=4, sy=.72)
        self.slab(u0, u1, h + .05, h + .2, .25 + depth - .02, .25 + depth, GLASS2, sides=False, bottom=False, top=False)

    def ac(self, u, y):
        self.slab(u - .4, u + .4, y, y + .6, .05, .38, "#dcdcd6"); self.disc(u - .08, y + .3, .39, .22, "#8f9494", 12)

    def grille(self, u0, u1, y0, y1, col="#4c5356", canopy=None):
        """아파트 방범창: 세로 살, 있으면 초록 차양."""
        for y in (y0, (y0 + y1) / 2, y1): self.slab(u0 - .08, u1 + .08, y - .02, y + .02, .25, .29, col, sides=False)
        for i in range(int((u1 - u0) / .17) + 1): u = u0 + i * .17; self.quad(u - .012, u + .012, y0, y1, .28, col)
        if canopy:
            c = hexcol(canopy); self.M.quad((u0 - .15, y1 + .38, .03), (u1 + .15, y1 + .38, .03), (u1 + .15, y1 + .1, .55), (u0 - .15, y1 + .1, .55), c)
            self.quad(u0 - .15, u1 + .15, y1, y1 + .1, .55, shade(c, .2))


class Lots:
    """건물 몸채를 세우고 차지한 땅을 표시해요."""

    def __init__(self, G): self.G = G; self.log = []

    def block(self, pts, height, wall, roof="#8c8a84", parapet=.5, cap=None, sunk=2.2, y0=None, name="", steps=True):
        """네 꼭짓점: 앞 왼쪽 → 앞 오른쪽 → 뒤 오른쪽 → 뒤 왼쪽 (건물을 바라볼 때)."""
        G, m, H1 = self.G, self.G["m"], self.G["H1"]; P = np.asarray(pts, float); wall = hexcol(wall)
        y = max(H1(*(P[0] + (P[1] - P[0]) * k)) for k in (.06, .5, .94)) - .04 if y0 is None else y0
        lo, hi, c = min(H1(*p) for p in P) - sunk, y + height, P.mean(0); cc = hexcol(cap) if cap else tint(wall, .3)
        for i in range(4):
            a, b = P[i], P[(i + 1) % 4]; ia, ib = (q + (c - q) * min(.2, .28 / np.hypot(*(c - q))) for q in (a, b)); top = hi + parapet
            m.quad((a[0], lo, a[1]), (b[0], lo, b[1]), (b[0], top, b[1]), (a[0], top, a[1]), wall)
            m.quad((a[0], top, a[1]), (b[0], top, b[1]), (ib[0], top, ib[1]), (ia[0], top, ia[1]), cc)
            m.quad((ib[0], hi, ib[1]), (ia[0], hi, ia[1]), (ia[0], top, ia[1]), (ib[0], top, ib[1]), shade(wall, .15))
        m.quad(*[(p[0], hi, p[1]) for p in P], hexcol(roof)); G["mark_poly"](P); G["mark_poly"](P, G["BOCC"]); self.log.append((name or f"{P[0].round(0)}", P))
        F = Front(G, P[0], P[1], y, height); F.top = height + parapet; low = min(0.0, min(H1(*F.at(u, .3)) for u in (-F.w / 2, 0, F.w / 2)) - y); F.slab(-F.w / 2, F.w / 2, low - .6, .0, 0, .14, "#a8a297", body=True)
        low = min(0.0, H1(*F.at(0, .4)) - y)
        if steps and low < -.35:                                                                                # 낮은 쪽: 문턱까지 오르는 짧은 돌계단
            ul = 0.0; n_ = max(2, round(-low / .17)); n_ = min(n_, 5)
            for k in range(n_): F.slab(ul - 1.1, ul + 1.1, low - .4, -k * (-low) / n_ - .02, .14, .14 + .26 * (k + 1), "#b7b0a3")
        def side(k): E = Front(G, P[k], P[(k + 1) % 4], y, height); E.top = height + parapet; return E
        F.side = side; return F

    @staticmethod
    def plain(F, floors, frame, y=1.2, fh=3.2, h=1.3, skip=0, every=3.4):
        """옆·뒷벽의 보통 창."""
        n = max(1, int(F.w / every))
        for f in range(skip, floors):
            for i in range(n): u = -F.w / 2 + (i + .5) * F.w / n; v = min(f * fh + y, F.h - h - .3); F.window(u - .6, u + .6, v, v + h, frame)          # 창이 지붕 위로 삐져나오지 않게
        F.done()

    @staticmethod
    def rect(a, b, depth):
        a, b = np.asarray(a, float), np.asarray(b, float); t = (b - a) / np.hypot(*(b - a)); n = np.array([-t[1], t[0]]); return [a, b, b - n * depth, a - n * depth]
