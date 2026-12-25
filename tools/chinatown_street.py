"""차이나타운 큰길과 붉은 길의 실제 건물들. 2025년 7월 거리뷰와 2023년 사진을 보고 건물마다 벽·창·차양·간판을 따로 지었어요.
크기는 사진 비례로 어림한 값이에요. 부품은 street_front.py."""
import math
import numpy as np
from walkkit import red_lantern, stone_lion
from figures import sphere
from street_front import hexcol, Front, Lots, GLASS, GLASS2, GOLDC, DARK
from realnames import RealNames, Looks
LOOKS_ = Looks("harbor"); LOOK = [None]; RNAMES = RealNames("harbor")                                                                       # 실제 가게 이름(상가정보). 자료가 있으면 지어낸 이름은 쓰지 않아요

TILE_K, TILE_K2 = hexcol("#3a3d42"), hexcol("#4a4e54")
TILE_O, TILE_O2 = hexcol("#c07a35"), hexcol("#a96627")
TILE_Y, TILE_Y2 = hexcol("#e8c21e"), hexcol("#d4ac12")


def build(G):
    H1, m = G["H1"], G["m"]; lots = Lots(G); block, rect, plain = lots.block, lots.rect, lots.plain; road = {}
    for r in G["ROADS"]: road.setdefault(r["name"], []).append(r)
    diag = next(r for r in road["차이나타운로"] if abs(r["P"][0][0] - 134) < 1 and r["P"][-1][1] > 100)["P"]
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(diag, axis=0).T))]; s0 = float(L[np.argmin(np.hypot(*(diag - (125, 8.9)).T))])

    def D(t, side, off=5.1):
        """사거리에서 남서쪽으로 t m 간 곳의 길가 점. side = 1 동쪽, -1 서쪽."""
        at = lambda s: np.array([np.interp(s, L, diag[:, k]) for k in (0, 1)]); s = s0 + t; q = at(s + 1.5) - at(s - 1.5); q /= np.hypot(*q)
        return at(s) + np.array([q[1], -q[0]]) * off * side
    W = lambda t0, t1, dep, off=5.1: rect(D(t1, -1, off), D(t0, -1, off), dep)
    Q = lambda t0, t1, dep, off=5.1: rect(D(t0, 1, off), D(t1, 1, off), dep)

    # ───── 큰길(차이나타운로44번길) 북쪽, 서쪽부터 ─────
    F = block(rect((.4, -21.3), (9.2, -20.8), 14), 12.8, "#b9b6ae", name="오락실")                        # 회색 타일 4층 오락실·PC방 모퉁이
    for E in (F, F.side(3)):
        w = E.w / 2; E.grid(.8, 1.6, "#98958d"); E.shop(-w + .4, w - .4, 2.5, "#3b4146"); E.awning(-w + .1, w - .1, 3.0, 1.3, "#1d56a6")
        E.board(0, 3.15, min(7.4, 2 * w - .5), 1.1, "짱 게임랜드", "#f3cf1f", "#c8242a", "#e8e2d0"); E.board(0, 4.5, min(7.8, 2 * w - .4), 1.25, "K-STAR PC CAFE", "#e9e6ee", "#5b3f95", "#7a5cb0")
        for f in (2, 3): E.row(3 if w < 5 else 5, f * 3.2 + .5, f * 3.2 + 2.1, "#33383c", gap=.9)
        if E is not F: E.done()
    F.board(-2.2, 5.85, 2.6, .75, "K-STAR", "#27305f", "#f4d35a"); F.blade(F.w / 2 - .4, 4.4, .9, 4.6, "짱오락실", "#ffffff", "#d22b2b", "#d22b2b"); F.done(); plain(F.side(1), 4, "#4b5257", skip=1)

    F = block(rect((12.2, -18.8), (23.6, -18.2), 12), 6.6, "#b3ada3", parapet=.9, cap="#8a3b3f", name="유성부동산")
    F.grid(.2, 90, "#989287"); F.band(3.3, 3.55, .1, "#b78a3a"); F.slab(5.1, 5.7, 0, 7.4, 0, .22, "#a65a5e"); F.shop(-5.2, -.7, 2.4, "#4b3a2c"); F.awning(-5.4, -.5, 2.95, 1.5, "#4d3a86")
    for a in (-4.0, 1.6): F.window(a, a + 2, 4.3, 5.5, "#9c2430")
    F.shop(.3, 3.4, 2.1, "#8a9196"); F.board(2.3, 2.3, 5.2, 1.0, "유성부동산 중개사무소", "#2c86c4", "#ffffff", "#1f6ea6", s="차이나타운 투자 상담")
    F.board(4.4, .2, .6, 2.0, "부동산", "#3b97d0", "#ffffff", vertical=True, d=.04, depth=.05); F.done(); plain(F.side(3), 2, "#6a3a34"); plain(F.side(1), 2, "#6a3a34")

    F = block(rect((26.6, -18.4), (38.8, -17.8), 15), 13.2, "#bdb8ae", name="중화원")                    # 회색 타일 4층, 흰 담에 둥근 문
    F.grid(.8, 1.4, "#a29d93", y0=3.3)
    for f in range(1, 4): F.row(3, f * 3.3 + .45, f * 3.3 + 2.3, "#8b3a3c", gap=.35, mull=3, glass=GLASS2)
    F.slab(-6.0, 1.6, -1.2, 3.0, .1, .55, "#f2efe8", body=True); F.slab(-6.0, 1.6, 0, .4, .55, .62, "#6f6a66"); F.eave(-6.2, 1.8, 3.45, 1.0, hexcol("#4d8f74"), hexcol("#3e7c63"), drop=.35)
    F.disc(-3.9, 1.75, .57, .82, "#1e1c1b", 28, (.74, "#2f4a55")); F.disc(-.6, 1.45, .63, 1.42, "#1e1c1b", 32, (1.33, "#35463f"))
    for k in range(-3, 4): F.quad(-3.9 + k * .2 - .02, -3.9 + k * .2 + .02, 1.75 - math.sqrt(.55 - (k * .2) ** 2), 1.75 + math.sqrt(.55 - (k * .2) ** 2), .60, "#1e1c1b")
    F.shop(2.1, 5.7, 2.4, "#1f5a38"); F.board(3.9, 2.75, 3.5, 1.2, "中華苑", "#a81f27", "#f5d469", "#d9a741", brush=True); F.blade(5.9, 3.0, .95, 3.2, "中華苑", "#b01f2a", "#f5d469", "#d9a741", brush=True)
    F.done(); plain(F.side(3), 4, "#8b3a3c", skip=1); plain(F.side(1), 4, "#8b3a3c", skip=1)

    F = block(rect((39.8, -16.5), (46.7, -15.9), 9), 3.4, "#c62f66", parapet=.2, name="스티커사진")       # 분홍 스티커 사진관
    F.slab(-3.4, 3.4, 2.9, 6.1, -.4, .75, "#b92a63", body=True, back=True); F.text(0, 4.5, 6.6, 3.0, "PHOTOS", .77, "#c93a74", "#ffffff", "#e58fb2", s="STICKER PHOTO SHOP"); F.slab(-3.45, 3.45, 2.72, 2.95, 0, .95, "#2f62b0"); F.shop(-2.8, 2.8, 2.5, "#1d1f22", glass=hexcol("#34414a"))
    for u in np.arange(-3.3, 3.4, .28): sphere(F.M, u, 2.68, .92, .06, hexcol("#f4f1e4"), seg=5, rings=3)
    for s in (-1, 1): F.slab(s * 3.15 - .3, s * 3.15 + .3, 0, 2.72, 0, .3, "#cf2f6a"); F.text(s * 3.15, 1.4, .5, 2.3, "사진관", .32, "#cf2f6a", "#ffffff", vertical=True)
    F.done()

    F = block(rect((47.3, -15.3), (52.9, -14.9), 14), 7.4, "#b5533c", parapet=.35, name="쥬라카페")       # 붉은 벽돌 2층, 초록 아래층
    F.slab(-2.8, 2.8, 3.4, 5.9, 0, .25, "#cfcbc2"); F.slab(-2.8, 2.8, 5.9, 6.15, 0, .42, "#3d4046")
    for k in (-1, 0, 1): F.disc(k * 1.75, 4.85, .27, .78, "#8f3f30", 20, (.66, "#2f4a55"))
    F.text(0, 3.75, 5.2, .6, "자유공원 PC방", .29, "#cfcbc2", "#75716a"); F.shop(-2.2, 2.2, 2.1, "#1d7a55"); F.pillars((-2.6, -1.2, 2.6), 2.6, "#1c9061", r=.2, d=.35, base=False); F.board(.2, 2.3, 4.6, 1.0, "쥬라옵티크", "#188a5c", "#f4edc2", "#0f6d47", d=.3)
    F.window(-2.4, .4, 6.3, 7.2, "#3b3b3c"); F.done(); plain(F.side(1), 2, "#4a4a4a"); plain(F.side(3), 2, "#4a4a4a", skip=1)

    F = block(rect((62.6, -9.4), (74.0, -8.8), 9), 6.4, "#eae7df", parapet=.1, roof="#3a3d42", name="커피")     # 흰 벽돌 2층 커피집
    F.grid(.22, 90, "#d3cfc6", y0=3.2); F.eave(-5.9, 5.9, 7.15, .9, TILE_K, TILE_K2, drop=.55); F.eave(-5.8, 5.8, 3.55, .55, TILE_K, TILE_K2, drop=.25); F.awning(-5.7, 5.7, 3.15, 1.75, "#1c62b4", drop=.6, val=.3)
    for a, b in ((-4.8, -1.8), (1.6, 4.6)): F.window(a, b, 4.65, 5.9, "#f7f6f2", mull=2, glass=GLASS2)
    F.text(-.1, 4.05, 4.8, .6, "CUP OF COFFEE", .06, "#eae7df", "#3a3330"); F.shop(-5.2, 5.2, 2.2, "#6b3d2a")
    for a, b in ((-5.4, -1.4), (1.4, 5.4)): F.slab(a, b, -.2, .95, .3, .42, "#7a3f2c", body=True)
    F.posters(-1.2, -.4, .3, 1.7, ("#2c2a28",), d=.2); F.done(); plain(F.side(3), 2, "#8d9596"); plain(F.side(1), 2, "#8d9596", skip=1)

    for a, b, mark in (((75.4, -9.4), (83.6, -8.6), "계명빌라 C"), ((85.0, -8.6), (92.8, -7.8), "계명빌라 B")):       # 분홍빛 빌라 두 동과 꽃 그림 담
        F = block(rect(a, b, 20), 12.2, "#cfa596", name=mark); w = F.w / 2
        for f in range(4):
            F.band(f * 3 + 2.75, f * 3 + 3.0, .07, "#9c5555")
            for s in (-1, 1): F.window(s * w / 2 - 1.2, s * w / 2 + 1.2, f * 3 + 1.0, f * 3 + 2.3, "#c9ccca", mull=2); F.grille(s * w / 2 - 1.25, s * w / 2 + 1.25, f * 3 + .95, f * 3 + 2.1, canopy="#2f8a6b" if (f + s) % 3 == 0 else None)
        F.text(0, 8.85, 3.0, .5, mark, .085, "#9c5555", "#f7f2ea"); F.slab(-w, w, -1.2, 1.15, .5, .8, "#79b7ae", body=True)
        for i in range(9):
            u = -w + .6 + i * (2 * w - 1) / 8; y_ = .35 + .16 * (i % 3); F.quad(u - .03, u + .03, -.3, y_, .81, "#4f8a4a"); F.disc(u, y_ + .15, .815, .27, ("#f2c230", "#e88aa4", "#f4efe0", "#e8803a")[i % 4], 9, (.1, "#8a5a2a"))
        F.ac(w - .9, 4.4); F.done(); plain(F.side(1), 4, "#c9ccca", fh=3); plain(F.side(3), 4, "#c9ccca", fh=3)

    F = block(rect((94.4, -8.6), (105.0, -7.6), 13), 15.5, "#cdbfa4", y0=H1(99, -6.5) + 1.6, sunk=4, name="축대 아파트"); w = F.w / 2
    F.slab(-w, -w + 2.6, 0, 16, 0, .1, "#c98f80")
    for f in range(5):
        for k in range(3): u = -w + 3.9 + k * 2.6; F.window(u - .95, u + .95, f * 3.05 + .9, f * 3.05 + 2.2, "#d7d8d2", mull=2); F.grille(u - 1, u + 1, f * 3.05 + .85, f * 3.05 + 1.6, "#3f5f57", "#3d8a72" if (f + k) % 2 else None)
    F.ac(w - 1, 3.5); F.done(); plain(F.side(1), 5, "#d7d8d2", fh=3.05); plain(F.side(3), 5, "#d7d8d2", fh=3.05)
    Y = H1(99, -6.5) + 2.3; a, b = np.array([94.0, -6.9]), np.array([105.4, -5.9]); t = (b - a) / np.hypot(*(b - a)); n = np.array([-t[1], t[0]])
    m.quad(*[(p[0], Y, p[1]) for p in (a, b, b - n * 2, a - n * 2)], hexcol("#a39a86")); E = Front(G, a, b, Y - 4.4, 4.4); E.slab(-E.w / 2, E.w / 2, 0, 4.4, -2.0, 0, "#6c6453", body=True, back=True); E.slab(-E.w / 2 - .06, E.w / 2 + .06, 4.36, 4.6, -.42, .16, "#b3a78c", back=True)   # 두께 있는 갓돌
    for s_ in (-1, 1): [E.slab(*sorted((s_ * E.w / 2, s_ * (E.w / 2 + .05))), j * .34 + .02, j * .34 + .32, -k_ * .62 - .6, -k_ * .62 - .02, ("#a89c80", "#968b72", "#b7ab8f")[(j + k_) % 3]) for j in range(13) for k_ in range(3)]
    for j in range(13):                                                                                 # 축대: 네모로 다듬은 누런 화강석
        u = -E.w / 2 - (.35 if j % 2 else 0)
        while u < E.w / 2 - .1:
            k_ = .42 + .3 * (((j * 13 + int(u * 7)) % 5) / 4); E.slab(max(u, -E.w / 2) + .02, min(u + k_, E.w / 2) - .02, j * .34 + .02, j * .34 + .32, 0, .05 + .03 * ((j + int(u * 3)) % 3), ("#a89c80", "#b7ab8f", "#968b72", "#c0b59a", "#8d846f")[(j * 3 + int(u * 5)) % 5]); u += k_
    E.board(-2.9, 2.5, .62, 1.75, "북성동경로당", "#1f1e1d", "#f2eee2", vertical=True, d=.18, depth=.06); E.done(); G["mark_poly"](np.array([a, b, b - n * 2, a - n * 2]))

    F = block(rect((107.4, -7.9), (120.2, -6.5), 13), 10.6, "#8f2a30", cap="#3a3d42", name="향래객"); w = F.w / 2         # 붉은 3층 중국집
    F.eave(-w - .3, w + .3, 11.3, .8, TILE_K, TILE_K2, drop=.4)
    for f, (y0, y1) in enumerate(((2.95, 5.0), (7.3, 9.9))):
        for k in range(4):
            u0, u1 = -w + .53 + k * (2 * w - .7) / 4, -w + .17 + (k + 1) * (2 * w - .7) / 4; F.window(u0, u1, y0, y1, "#8e2028" if f else "#b9bdbd", glass=GLASS2 if f else hexcol("#3c4c50"), sill=False)
            if f: continue
            for q0, q1 in ((.22, .0), (.5, .28)):                                                       # 금빛 겹네모 창 무늬
                A, B, C_, D_ = u0 + q0, u1 - q0, y0 + .5 + q1, y1 - .22 - q1
                for r in ((A, B, C_, C_ + .05), (A, B, D_ - .05, D_), (A, A + .05, C_, D_), (B - .05, B, C_, D_)): F.quad(*r, .075, "#c9a24a")
            F.quad(u0, u1, y0, y0 + .42, .07, "#b3202c")
    F.board(0, 5.25, 2 * w - .9, 1.75, "香來客", "#b01c26", "#f4f3ee", "#d9a741", brush=True, s="향래객 · 중화요리"); F.shop(-w + .8, -1.0, 2.1, "#8e2028"); F.shop(.2, w - .6, 2.1, "#6f767a"); F.awning(-w + .5, -.4, 2.75, 1.5, "#dc7f86", drop=.35); F.awning(.1, w - .4, 2.75, 1.1, "#a7adb0", drop=.3)
    F.pillars((-w + .2, -.2, w - .2), 10.4, "#a3202a", r=.2, d=.2); F.blade(-w + .3, 3.3, .9, 4.4, "북성슈퍼", "#f4f1ea", "#c8242a", "#c8242a"); F.blade(-w + .3, 8.0, .9, 2.5, "향래객", "#b01c26", "#f6dd7c", "#d9a741")
    for i in range(8): F.slab(.5 + i * .58, .95 + i * .58, .1, .8, .35, .75, ("#d8c23a", "#c8352f")[i % 2]); F.slab(.53 + i * .58, .92 + i * .58, .82, 1.2, .38, .72, "#b9cdd0")      # 뽑기 기계
    F.done(); E = F.side(1); E.row(4, 7.3, 9.9, "#8e2028", gap=.4, glass=GLASS2); E.row(4, 2.75, 5.0, "#8e2028", gap=.4); E.eave(-E.w / 2, E.w / 2, 5.9, .7, TILE_K, TILE_K2)
    for k in range(4): red_lantern(E.M, -4.5 + k * 3, 5.0, .6, r=.22, segments=10)
    E.done(); plain(F.side(3), 3, "#8e2028", skip=1)

    # ───── 사거리 북쪽·동쪽 ─────
    F = block([(132.6, -16.2), (133.4, -28.0), (124.4, -28.0), (124.0, -15.6)], 7.0, "#4a3a2e", parapet=.1, name="향래객 별관"); w = F.w / 2      # 검은 나무 2층, 붉은 난간
    F.slats(.28, "#5a4636", 3.0, 6.2); F.eave(-w - .3, w + .3, 6.9, 1.2, TILE_K, TILE_K2, drop=.55, under=hexcol("#8f2a24")); F.row(4, 3.9, 5.5, "#9c2a28", gap=.6, d=.09); F.shop(-5.4, 5.4, 2.5, "#4b2c20")
    G["lattice_rail"](F.M, -5.7, 5.7, 2.85, .8, .62, hexcol("#8e2028"), step=1.1); F.slab(-5.7, 5.7, 2.7, 2.85, 0, .7, "#3b2a20"); F.done()
    E = F.side(3); E.slats(.28, "#5a4636", .0, 6.2); E.eave(-E.w / 2, E.w / 2, 3.4, .8, TILE_K, TILE_K2); E.eave(-E.w / 2, E.w / 2, 6.9, .9, TILE_K, TILE_K2); E.board(1.5, .4, 2.0, 2.3, "香來客", "#b01c26", "#f5d469", "#7a1820", brush=True); E.window(-2.8, -1.2, 4.0, 5.2, "#2a2420"); E.done()

    F = block([(146.4, -8.8), (145.1, 2.4), (157.4, 3.6), (158.2, -8.4)], 13.6, "#a8a59c", parapet=.3, name="청관"); w = F.w / 2             # 회색 돌 4층에 붉은 기둥
    F.grid(.7, 1.2, "#8f8c84", y0=3.4); F.pillars((-w + .25, -1.7, 1.7, w - .25), 13.2, "#a3202a", r=.26, d=.35)
    for f in range(1, 4): F.row(3, f * 3.4 + .55, f * 3.4 + 2.4, "#8e2028", gap=.75, mull=2, glass=GLASS2)
    F.shop(-w + .5, w - .5, 2.7, "#5a1418"); F.slab(-w, w, 3.05, 3.35, 0, .5, "#8e2028"); F.board(0, 6.2, 4.6, .95, "清館", "#9c1f28", "#e9c45c", "#5a1418", d=.62, brush=True); F.board(-w + 1.7, 3.35, 2.8, .85, "청관", "#2a2624", "#e6cf9a", "#8e2028", d=.62)
    F.slab(-2.3, 2.3, 10.3, 14.4, -.4, .7, "#8e2028", body=True, back=True); F.text(0, 12.4, 3.8, 3.2, "清館", .72, "#c8382f", "#fbf3e4", "#f0c9b8", brush=True); F.eave(-3.0, 3.0, 15.1, 1.3, hexcol("#8e2a2e"), hexcol("#a2343a"), drop=.55, curl=.7)
    for s in (-1, 1): F.eave(s * 4.3 - 1.4, s * 4.3 + 1.4, 14.2, 1.0, hexcol("#8e2a2e"), hexcol("#a2343a"), drop=.45, curl=.6)
    F.done(); plain(F.side(3), 4, "#8e2028", skip=1, fh=3.4); plain(F.side(1), 4, "#8e2028", skip=1, fh=3.4)

    # ───── 큰길 남쪽, 서쪽부터 ─────
    F = block(rect((-5.0, -4.6), (-19.2, -5.6), 6.5), 5.8, "#b0613f", parapet=.5, cap="#c98a68", name="주황 벽돌")     # 붉은 창틀
    F.band(2.95, 3.35, .1, "#c58a6a"); F.band(5.3, 5.85, .14, "#c58a6a")
    for a, b in ((-5.6, -3.9), (-1.6, .9), (3.2, 5.8)): F.window(a, b, 3.7, 4.9, "#b3202c")
    F.window(1.6, 6.5, .55, 2.5, "#b3202c", mull=2, glass=hexcol("#5d7f7a")); F.shop(-3.6, .2, 2.3, "#b3202c"); F.slab(-5.6, -4.6, 0, 2.2, 0, .08, "#a3202a"); F.done(); plain(F.side(1), 2, "#b3202c", fh=2.7, every=2.5); plain(F.side(3), 2, "#b3202c", fh=2.7, every=2.5)

    F = block(rect((2.4, -3.9), (-4.2, -4.5), 12), 6.2, "#8f8f88", parapet=1.0, cap="#d9cf8a", name="짱사격장"); w = F.w / 2
    F.slab(-w, w, 0, 3.2, 0, .2, "#1d4f94"); F.shop(-w + .5, w - .5, 2.4, "#17396c", d=.22); F.board(0, 2.95, 2 * w - .2, 1.5, "짱 사격장", "#f2cf20", "#c8242a", "#1d4f94", d=.2); F.row(4, 4.8, 6.0, "#6f7472", gap=.15, mull=0); F.awning(-w + .1, w - .1, 2.85, .9, "#1f5dad", drop=.25); F.slab(-w, w, 6.3, 7.2, 0, .12, "#d5cc92"); F.done()

    F = block(rect((9.0, -3.2), (2.8, -3.7), 12), 6.6, "#b9b6b0", parapet=.5, name="아치 커피"); w = F.w / 2
    for k in (-1, 1): F.disc(k * 1.5, 5.2, .05, 1.0, "#dcd9d2", 24, (.85, "#2f4a55")); F.slab(k * 1.5 - 1, k * 1.5 + 1, 4.0, 5.2, 0, .05, "#dcd9d2", top=False); F.quad(k * 1.5 - .85, k * 1.5 + .85, 4.1, 5.2, .075, GLASS); F.slab(k * 1.5 - 1, k * 1.5 + 1, 3.8, 4.0, 0, .2, "#dcd9d2")
    F.shop(-w + .4, w - .4, 2.4, "#1d1f22"); F.awning(-w + .1, w - .1, 2.95, .8, "#2b2d30", drop=.3); F.board(0, 2.97, 4.2, .72, "BLACK COFFEE", "#20272d", "#f0ece2"); F.blade(-w + .4, 4.2, .8, 2.2, "커피", "#24303a", "#f4f1ea"); F.done(); plain(F.side(3), 2, "#3a3f42", skip=1)

    F = block(rect((20.8, -2.3), (10.0, -3.2), 10), 3.4, "#a82a30", parapet=.35, cap="#7c1f26", name="아방성"); w = F.w / 2        # 낮은 붉은 중국집
    F.slab(-w, w, 3.3, 5.1, -.3, .5, "#8a1f26", body=True, back=True); F.text(.5, 4.2, 2 * w - 1.6, 1.65, "아방성 정통중국요리", .52, "#f2c81f", "#c01f28", "#a82a30", s="예약문의 환영"); F.posters(-w + .15, -w + 1.15, 3.45, 5.0, ("#c8662a",), d=.5); F.shop(-.6, 4.6, 2.3, "#6a6f70")
    F.posters(-4.6, -1.0, .9, 2.4); F.disc(3.1, 2.95, .12, .42, "#8a1f26", 20, (.33, "#c79a6a")); F.done()

    F = block(rect((33.6, -1.1), (22.0, -2.2), 13), 18.6, "#8a6c5e", parapet=.5, name="갈색 6층"); w = F.w / 2                     # 모퉁이 유리 기둥
    F.grid(.6, 1.2, "#74594d", y0=3.2); F.window(-w + 2.8, w - 3.6, 3.75, 5.3, "#7c2a30", mull=3)
    for f in range(2, 6): F.row(2, f * 3.1 + .7, f * 3.1 + 2.1, "#7c2a30", u0=-w + 2.8, u1=w - 1.0, gap=2.4)
    F.B.cyl((-w + 1.0, -.3), 1.25, 1.25, 3.2, 19.0, GLASS2, seg=14, top=hexcol("#6b6e70"))
    for f in range(0, 11): F.M.cyl((-w + 1.0, -.3), 1.29, 1.29, 3.2 + f * 1.45, 3.28 + f * 1.45, hexcol("#8a4a48"), seg=14, cap=False)
    F.shop(-w + .5, w - 1.3, 2.5, "#4c4a48"); F.awning(-w + .1, w - 2.4, 3.1, 1.6, "#b79a6a", drop=.45); F.board(1.6, 3.2, 3.4, 1.05, "전품목 3,900", "#f4efe4", "#c8242a", "#c8242a", d=.16); F.board(-w + 3.9, 3.2, 2.2, .8, "부티크", "#d98aa6", "#ffffff", d=.16)
    F.board(w - .65, .3, 1.0, 2.6, "3900 SALE", "#c8242a", "#ffffff", "#8a1a20", vertical=True, d=.12, depth=.06); F.done(); plain(F.side(1), 6, "#7c2a30", skip=2, fh=3.1); plain(F.side(3), 6, "#7c2a30", skip=3, fh=3.1)

    F = block([(46.8, .1), (35.4, -1.0), (34.8, 7.4), (40.6, 8.4)], 13.6, "#1f2124", parapet=.5, cap="#34373b", name="검은 유리"); w = F.w / 2      # 4층, 톱니바퀴 장식
    for E, a, b in ((F, -w + .3, w - 3.8), (F.side(3), None, None)):
        if a is None: a, b = -E.w / 2 + .4, E.w / 2 - .4
        for f in range(4): E.window(a, b, f * 3.4 + (.15 if f == 0 else .5), f * 3.4 + 3.1, "#2c2f33", mull=4, glass=GLASS2 if f % 2 else GLASS, sill=False)
        if E is not F: E.done()
    BR = hexcol("#a88a4c")
    for u, y_, r in ((w - 2.6, 9.0, 1.1), (w - 1.15, 10.7, .85), (w - 1.0, 7.9, .7), (w - 2.6, 12.1, .65)):
        F.disc(u, y_, .2, r, "#a88a4c", 24, (r * .62, "#26292d")); F.disc(u, y_, .25, r * .2, "#c9ab66", 10)
        for k in range(14): a_ = k * math.pi / 7; F.M.beam((u + math.cos(a_) * r * .95, y_ + math.sin(a_) * r * .95, .15), (u + math.cos(a_) * r * 1.14, y_ + math.sin(a_) * r * 1.14, .15), .13, .1, BR)
        for k in range(5): a_ = k * math.pi / 2.5; F.M.beam((u, y_, .24), (u + math.cos(a_) * r * .7, y_ + math.sin(a_) * r * .7, .24), .09, .05, BR)
    F.slab(w - 3.4, w - .4, 0, 2.5, 0, .1, "#2a6a64"); F.slab(w - 3.4, w - .4, 2.6, 3.1, 0, .16, "#34373b"); F.slab(-w, w, -.6, .03, .1, 1.5, "#3f7a3c"); F.done(); plain(F.side(1), 4, "#5a6064", fh=3.4, every=3); plain(F.side(2), 4, "#5a6064", fh=3.4, every=3)

    F = block([(79.0, 17.2), (60.5, 15.6), (59.8, 25.5), (78.2, 27.0)], 10.0, "#a9573c", parapet=.3, name="행정복지센터"); w = F.w / 2       # 마당 안쪽의 붉은 벽돌과 둥근 유리
    F.B.cyl((-1.8, -1.2), 4.6, 4.6, 0, 10.6, GLASS2, seg=28, top=hexcol("#5b6a66")); ring = [(-1.8 + 4.64 * math.cos(math.pi * k / 18), -1.2 + 4.64 * math.sin(math.pi * k / 18)) for k in range(19)]
    for x_, z_ in ring: F.M.beam((x_, 0, z_), (x_, 10.4, z_), .08, .08, hexcol("#6d8a84"))
    for y_ in (3.3, 6.6): F.M.cyl((-1.8, -1.2), 4.7, 4.7, y_, y_ + .35, hexcol("#3f6f66"), seg=28, cap=False)
    F.M.cyl((-1.8, -1.2), 5.3, 4.5, 10.3, 11.1, hexcol("#3f7a62"), seg=28, top=hexcol("#356a55"))
    for a, b in ((-w + .3, -6.8), (3.4, w - .3)):
        for f in range(3): F.row(max(1, round((b - a) / 2.6)), f * 3.3 + .8, f * 3.3 + 2.4, "#8e2028", u0=a, u1=b, gap=.4, mull=2, glass=GLASS2)
        F.eave(a - .3, b + .3, 10.8, 1.1, hexcol("#3f7a62"), hexcol("#356a55"), drop=.5)
    F.pillars((3.2, w - .4), 10, "#8e2028", r=.28, d=.3); F.slab(-5.0, 1.4, 4.5, 5.5, 3.2, 3.6, "#2c4a72"); F.text(-1.8, 5.0, 6.2, .8, "개항동 행정복지센터", 3.62, "#2c4a72", "#ffffff"); F.done()
    for k in (1, 2, 3): plain(F.side(k), 3, "#8e2028")

    F = block(rect((93.0, 3.2), (76.0, 2.2), 10), 6.9, "#ddd0ae", parapet=.3, name="경성의상실"); w = F.w / 2                          # 크림색 벽, 주황 기와, 붉은 기둥
    for a, b, y, dep, dr in ((-w - .6, w + .6, 8.0, 1.5, .7), (-w + 5.2, w + .4, 4.1, 1.9, .8), (-w - .2, -w + 4.4, 4.5, 1.6, .8)): F.eave(a, b, y, dep, TILE_O, TILE_O2, drop=dr, fascia=hexcol("#8e2028"), under=hexcol("#7a2a22"), curl=.9)
    F.pillars((-w + .3, -w + 4.0, -w + 5.6, -.4, 3.4, w - .3), 3.3, "#8e2028", r=.19, d=1.1)
    for u in (-w + 5.0, .8, w - .25): F.slab(u - .2, u + .2, 3.9, 7.2, 0, .18, "#8e2028")
    for a, b in ((-w + .7, -w + 4.4), (-w + 5.6, .3), (1.4, w - .8)): F.window(a, b, 4.85, 6.5, "#7c2a2a", mull=2, glass=GLASS2)
    F.shop(-w + .6, -w + 3.8, 2.7, "#5c1a20"); F.board(-w + 2.1, 2.85, 3.0, .75, "경성의상실", "#8e2028", "#f2d27a", "#c58a3a", d=1.3); F.shop(-w + 6.0, -.8, 2.6, "#4a3a30"); F.window(3.8, w - .6, .7, 2.6, "#4a3a30", mull=3); F.board(1.6, 2.55, 5.6, .5, "경성의상실 · 경성흑백사진관", "#5a4028", "#f2e2b8", d=1.4)
    for i in range(9): F.slab(3.9 + i * .48, 4.25 + i * .48, 1.0 + .75 * (i % 2), 1.6 + .75 * (i % 2), .05, .1, ("#e9e6dc", "#cfcac0", "#dcd2c0")[i % 3])
    F.blade(w - .2, 2.2, 1.15, 5.2, "흑백사진관", "#7c1f26", "#f6f1e6", "#5c151b"); F.done(); plain(F.side(1), 2, "#7c2a2a"); plain(F.side(2), 2, "#7c2a2a")

    F = block(rect((97.6, 3.9), (93.3, 3.5), 9), 9.6, "#7d4a3c", parapet=.5, name="향만성"); F.window(-1.4, 1.4, 5.0, 6.6, "#3c3432"); F.board(0, 7.4, 2.9, 1.9, "香滿城", "#b01f2a", "#f3ece0", brush=True); F.shop(-1.6, 1.6, 2.4, "#5a5450"); F.board(0, 2.7, 3.6, .8, "향만성", "#b01f2a", "#f5d469"); F.done(); plain(F.side(3), 3, "#3c3432", skip=2); plain(F.side(1), 3, "#3c3432", skip=2)
    F = block(rect((103.0, 4.5), (97.9, 4.1), 5), 4.2, "#d8d2c2", parapet=.2, name="공갈빵 문"); w = F.w / 2                       # 흰 패루 모양 앞면
    F.pillars((-w + .35, w - .35), 4.6, "#d8d2c2", r=.28, d=.4, base=False); F.slab(-w, w, 4.4, 5.3, -.2, .8, "#e4decf", body=True, back=True); F.eave(-w - .5, w + .5, 5.9, 1.2, hexcol("#d8cfae"), hexcol("#c9bf9c"), drop=.5, curl=1)
    F.board(0, 2.6, 3.2, 1.6, "공갈빵", "#b01f2a", "#f5e6b8", "#e4decf", s="수제 중국과자"); F.shop(-1.6, 1.6, 2.3, "#7b7d7a"); F.done()

    F = block([(114.4, 5.5), (103.2, 4.6), (103.0, 12.6), (108.2, 13.6)], 9.2, "#5a4234", parapet=.4, name="화덕만두"); w = F.w / 2       # 모퉁이 나무 살 건물과 노란 기와 화덕만두
    for E in (F, F.side(3)): E.slats(.26, "#7a5644", 3.9, 9.5, depth=.1)
    E.row(2, 5.2, 7.2, "#2d2623", gap=1.0, d=.12); E.shop(-E.w / 2 + .5, E.w / 2 - .5, 2.5, "#4a3628"); E.done()
    F.window(-.6, 3.2, 5.0, 7.4, "#3b3f3c", mull=2, d=.12); F.disc(-2.9, 8.2, .2, .62, GOLDC, 8, (.42, "#f2dfa0")); F.shop(-w + 3.4, w - .3, 2.2, "#e6b52c"); F.slab(-w + 3.4, w - .1, -.3, .85, .3, 1.5, "#d9c64a", body=True); F.slab(-w + 3.4, w - .1, .85, .92, .28, 1.55, "#e9dcc0")
    for k in range(3):
        a = -w + 3.4 + k * 2.55; F.eave(a, a + 2.45, 3.6, 1.9, TILE_Y, TILE_Y2, drop=.6, rib=.36, curl=.3); F.awning(a, a + 2.45, 2.75, 1.7, "#b0584a", drop=.3); F.text(a + 1.2, .42, 2.2, .6, ("화덕만두", "공갈빵", "월병")[k], 1.515, "#e8ddc0", "#8a2018")
        for i in range(6): sphere(F.M, a + .35 + i * .34, 1.0, 1.2, .13, hexcol("#e8b866"), seg=8, rings=5, sy=.75)
    F.done(); C = Front(G, (115.6, 7.1), (113.6, 4.1), F.y0, 4); C.slab(-2.9, 2.9, 2.6, 3.8, -.6, -.1, "#1d4a9a", body=True, back=True); C.text(0, 3.2, 5.7, 1.1, "공갈빵 · 월병 · 화덕만두", -.08, "#1b4fa8", "#f7dd3c", "#f7dd3c"); C.awning(-2.7, 2.7, 2.6, 1.1, "#1d6f5c", drop=.4); C.done()

    # ───── 남서쪽 길(붉은 포장) 서쪽 줄 ─────
    F = block(W(13.0, 18.8, 5.6), 6.4, "#6b5140", parapet=.4, name="수제월병"); w = F.w / 2                                               # 나무 벽 2층
    F.slats(.3, "#7c604c", 3.3, 6.6); F.row(2, 4.4, 5.7, "#2d2623", gap=1.6, d=.09); F.shop(-w + .4, w - .4, 2.4, "#3a2f28"); F.awning(-w + .1, w - .1, 3.1, 1.4, "#2d8c86", drop=.4); F.board(0, 3.15, 5.0, .8, "수제 월병 · 군만두", "#2d2623", "#f2d27a"); F.stall(.4, 2.4, "#7c3a2c"); F.posters(-w + .4, -w + 2.1, .1, 1.7, d=.18); F.done(); plain(F.side(1), 2, "#2d2623", skip=1)
    F = block(W(19.0, 31.6, 10), 7.6, "#7a2f38", parapet=.2, name="자금성"); w = F.w / 2                                              # 자주색 타일 2층
    F.grid(.3, .3, "#612530", y0=3.9, y1=7.6); F.slab(-w - .3, w + .3, 7.5, 7.75, 0, .9, "#2a6fb0"); F.window(-5.3, -3.4, 4.5, 6.0, "#c23a44"); F.window(3.6, 5.5, 4.5, 6.0, "#c23a44"); F.board(.1, 4.9, 5.4, 1.3, "자금성", "#eab92a", "#5c1a20", "#c9962e"); F.eave(-w, w, 3.95, .9, TILE_K, TILE_K2, drop=.45); F.awning(-w + 1.5, w, 3.1, 1.6, "#1f8a98", drop=.4)
    F.board(1.2, 3.05, 5.4, .75, "수제 밀크티", "#2b3436", "#f04a3e", d=1.05); F.blade(w - .5, 4.1, 1.1, 3.0, "수제밀크티", "#1b7f8c", "#f6d23c", "#a8202a"); F.shop(-w + 1.4, w - .4, 2.3, "#2f3437"); F.slab(-w, -w + 1.3, 0, 3.4, 0, .16, "#e6c331"); F.posters(-w + 1.5, -w + 4.6, .05, 1.7, ("#1f1f1f", "#f0c23a", "#f4efe2"), d=.18); F.done(); plain(F.side(1), 2, "#c23a44", skip=1); plain(F.side(3), 2, "#c23a44", skip=1)
    F = block(W(32.0, 42.6, 9), 5.6, "#8e8e8a", parapet=.15, name="럭키차이나 서"); w = F.w / 2                                          # 회색 세로 살, 붉은 차양
    F.slats(.16, "#9a9a95", 3.1, 5.6, depth=.05); F.eave(-w - .3, w + .3, 6.3, 1.0, hexcol("#b98078"), hexcol("#a66e66"), drop=.5); F.awning(-w + 1.2, w, 3.1, 2.0, "#a51f2b", drop=.65, val=.3); F.shop(-w + 1.3, w - .4, 2.4, "#d8d6cf"); F.slab(1.0, w, -.3, .04, .2, 2.2, "#7c2430")
    for k in range(4): a_ = k * math.pi / 2 + .785; F.disc(2.9 + .36 * math.cos(a_), 4.5 + .36 * math.sin(a_), .12 + k * .006, .34, "#c8242e", 12)
    F.blade(-w + .65, 3.2, 1.45, 4.3, "럭키차이나", "#553a5a", "#ee6f96", "#4c3550", d=.2); F.done(); plain(F.side(3), 2, "#d8d6cf", skip=1, h=1.0)
    F = block(W(43.0, 50.6, 9), 6.6, "#dcdad2", parapet=.5, name="원보만두"); w = F.w / 2
    F.row(2, 4.3, 5.7, "#8a8f90", gap=1.2, mull=2); F.awning(-w, w, 3.2, 1.9, "#b3222c", drop=.6, val=.36, text="원보만두", fg="#f7e3a0"); F.shop(-w + .3, w - .3, 2.5, "#8a8f90"); F.stall(-w + .3, 2.2, "#9c2430", goods="#f3ead2"); F.blade(-w + .4, 3.5, 1.25, 4.0, "원보만두", "#d9714c", "#1f1a18", "#a9a69c"); F.ac(.1, 6.0)
    for u in (-2.6, -1.5): F.M.cyl((u, .65), .42, .42, 1.0, 1.5, hexcol("#c99a58"), seg=14, top=hexcol("#ecd9b0"))                                                                        # 만두 찜통
    F.done(); plain(F.side(3), 2, "#8a8f90", skip=1)
    F = block(W(51.0, 59.4, 9), 6.8, "#b7babb", parapet=.6, name="모던부티크"); w = F.w / 2
    F.slab(-w, w, 2.7, 4.3, 0, .35, "#1f3d36"); F.text(0, 3.5, 2 * w - .6, 1.35, "모던부티크", .37, "#1f3d36", "#ece7d6", "#34564d", s="흑백사진관 & 의상대여점"); F.shop(-w + .4, w - .4, 2.6, "#b59a5c")
    for a in (-2.6, 1.2): F.window(a, a + 1.4, 4.9, 6.4, "#f0efea", transom=5.8)
    F.slab(-w, w, -.4, .05, .1, 1.0, "#8a7f70"); F.done(); plain(F.side(1), 2, "#f0efea", skip=1)
    F = block(W(59.8, 65.2, 9), 6.4, "#c9c8c2", parapet=.4, name="초희"); w = F.w / 2
    F.grid(.3, .3, "#aeada6", y0=4.2); F.row(1, 4.6, 5.9, "#9aa0a0", mull=3); F.slab(-w, w, 0, 4.2, 0, .18, "#1f4a38"); F.board(0, 3.2, 4.4, .85, "초희", "#1a3f30", "#f0ead8", d=.2); F.awning(-w, w, 3.1, 1.6, "#2c6f52", drop=.5); F.shop(-w + .5, w - .5, 2.3, "#16352a", d=.2); F.done()
    a, b = D(65.6, -1), D(76.6, -1); n = D(70, -1, 6.1) - D(70, -1); F = block([b, a, a + n * 10, b + n * 9.0 + (a - b) * .28], 9.8, "#8b877f", parapet=.5, cap="#4a4643", name="서양식 벽돌")      # 회색 벽돌 서양식 3층
    for E in (F, F.side(3)):
        e = E.w / 2; E.grid(.16, 90, "#77736b")
        for y_ in (3.3, 6.6, 9.7): E.slab(-e, e, y_, y_ + .3, 0, .28, "#cbbfa8"); E.slab(-e, e, y_ - .14, y_, 0, .16, "#b8ac95")
        for u in (-e + .25, 0, e - .25): E.slab(u - .25, u + .25, 0, 9.7, 0, .16, "#cbbfa8")
        for f in range(3):
            for s in (-1, 1): E.window(s * e / 2 - .6, s * e / 2 + .6, f * 3.3 + .7, f * 3.3 + 2.75, "#2a2624", transom=f * 3.3 + 2.1); E.slab(s * e / 2 - .9, s * e / 2 + .9, f * 3.3 + 2.85, f * 3.3 + 3.0, 0, .2, "#7b5a44")
        G["lattice_rail"](E.M, -e + .5, e - .5, 3.6, .75, .5, hexcol("#201d1b"), step=.5); E.slab(-e + .4, e - .4, 3.5, 3.62, 0, .6, "#3a3532")
        if E is not F: stone_lion(E.M, e * .72, 0, .9, 0); stone_lion(E.M, -e * .72, 0, .9, 0); E.done()
    F.awning(-2.6, 4.4, 3.1, 1.2, "#c23f6a", drop=.4); F.done()

    # ───── 남서쪽 길 동쪽 줄 ─────
    F = block(Q(6.5, 19.2, 9), 6.8, "#ebe8e0", parapet=.9, cap="#f6f4ee", name="흰 과자점"); w = F.w / 2
    F.slab(-w, w, 6.6, 7.7, 0, .35, "#f3f1ea"); F.slab(-w, w, 3.3, 3.6, 0, .25, "#f6f4ee"); F.board(-w + 2.8, 4.1, 3.4, 1.4, "공갈빵", "#1d5aa8", "#f7dd3c", "#f6f4ee", s="수제 전문점"); F.board(-w + .65, 3.9, .75, 2.0, "월병", "#14305c", "#f2c93a", "#b79a4a", vertical=True)
    for a, b in ((-.9, 2.2), (2.8, w - .5)): F.window(a, b, 4.1, 5.7, "#8d9596", mull=2, glass=GLASS2)
    F.text(.6, 7.15, 2.6, .7, "元 寶", .37, "#f3f1ea", "#a9832e", brush=True); p = (2 * w - .6) / 3
    for k in range(3):
        a = -w + .4 + k * p; F.awning(a, a + p - .25, 3.15, 1.5, "#1f52a8", drop=.45); F.shop(a + .1, a + p - .35, 2.3, "#3a3f44"); F.stall(a + .2, a + p - .5, ("#16407f", "#e9e4d6", "#16407f")[k]); F.text(a + p / 2 - .15, .45, 2.2, .55, ("무료 시식", "월병", "공갈빵")[k], 1.02, ("#16407f", "#e9e4d6", "#16407f")[k], ("#f7dd3c", "#16407f", "#f7dd3c")[k])
    F.done(); plain(F.side(1), 2, "#8d9596", skip=1); plain(F.side(3), 2, "#8d9596", skip=1)
    F = block(Q(19.6, 32.2, 9), 6.4, "#a08e76", parapet=.3, cap="#5a4a3a", name="나무 널벽"); w = F.w / 2                                  # 빛바랜 나무, 노란 기와 처마
    F.slats(.3, "#a8967e", 3.6, 6.6, depth=.05); F.window(-4.6, -3.0, 4.5, 5.7, "#3a2f28", d=.07); F.window(1.8, 3.8, 4.5, 5.7, "#8e3a4a", d=.07); F.eave(-w - .1, w + .1, 4.15, 1.5, TILE_Y, TILE_Y2, drop=.75, rib=.34, fascia=hexcol("#b89410"), under=hexcol("#1d1a18")); F.pillars((-w + .3, 1.2, w - .3), 3.3, "#a3202a", r=.23, d=.9)
    F.window(-w + .7, .7, 1.1, 2.7, "#2d2a28", mull=5, sill=False); F.fret(-w + .7, .7, .1, 1.0, "#8a6f52", d=.14); F.shop(1.7, w - .6, 2.7, "#5a8f88", glass=hexcol("#2c4a47")); F.board(w - .35, .5, .42, 2.0, "歡迎光臨", "#c8242a", "#f5d469", vertical=True, d=.12, depth=.03)
    for u in (-3.6, -.8): red_lantern(F.M, u, 3.1, 1.15, r=.3, segments=12)
    F.done(); plain(F.side(1), 2, "#3a2f28", skip=1)
    F = block(Q(32.6, 46.2, 9), 7.6, "#efece5", parapet=.4, cap="#4a4643", name="福 창살집"); w = F.w / 2                                  # 흰 벽에 붉은 큰 창살, 주황 아래층
    for u in (-w + .35, -w / 3, w / 3, w - .35): F.slab(u - .35, u + .35, 0, 7.9, 0, .3, "#f4f2ec"); F.slab(u - .45, u + .45, 7.5, 7.9, 0, .42, "#f4f2ec")
    for k in range(3):
        c = (k - 1) * 2 * w / 3; h_ = w / 3 - .45; F.fret(c - h_, c + h_, 4.5, 7.3, "#a3262c", seal="福"); F.fret(c - h_, c + h_, 3.7, 4.4, "#a3262c"); F.awning(c - 1.9, c + 1.9, 2.85, 1.8, "#d98a4a", drop=.5)
        F.stall(c - 1.5, c + 1.2, ("#e58f1c", "#b3222c", "#e58f1c")[k], goods=("#c9452e", "#e8b866", "#f1d6a4")[k])
    F.slab(-w + .7, w - .7, 2.85, 3.6, 0, .4, "#e58f1c"); F.text(0, 3.22, 5.5, .6, "탕후루 · 화덕만두 · 공갈빵", .42, "#e58f1c", "#fff6df"); F.shop(-w + .8, w - .8, 2.5, "#e07f1c"); F.done(); plain(F.side(1), 2, "#8d9596", skip=1); plain(F.side(3), 2, "#8d9596", skip=1)
    F = block(Q(46.6, 56.2, 9), 7.0, "#bdbab2", parapet=.4, name="럭키차이나"); w = F.w / 2                                                # 회색 타일, 만두 인형
    F.grid(.3, .6, "#a29f97", y0=4.6); F.slab(-w, -w + 1.2, 0, 7.6, 0, .35, "#8a4a34"); F.board(.7, 3.6, 7.6, 1.15, "럭키차이나", "#f2f0ea", "#d4272f", "#d9d6cd", s="China Restaurant"); F.row(2, 5.2, 6.5, "#8fa7a8", u0=-2.4, gap=1.0); F.eave(-w + 1.2, w, 3.55, .9, hexcol("#c99a86"), hexcol("#b98672"), drop=.4); F.awning(-w + 1.3, w, 3.0, 1.6, "#d0622f", drop=.4)
    F.shop(-w + 1.5, w - .3, 2.2, "#7c1f26"); F.posters(-w + 1.5, 1.2, .2, 1.9, ("#b01f2a", "#b01f2a", "#f4efe2"), d=.2); F.blade(w - .2, 3.4, 1.0, 3.4, "럭키차이나", "#f4f1ea", "#d4272f", "#d4272f"); X, Z = w - 1.4, 1.5
    for y_, r, sy, c in ((.5, .34, 1.0, "#e7b93a"), (1.12, .46, .74, "#f3ead6"), (1.44, .2, .8, "#f3ead6")): sphere(F.M, X, y_, Z, r, hexcol(c), seg=16, rings=10, sy=sy)      # 만두 얼굴 인형
    for s in (-1, 1):
        sphere(F.M, X + s * .15, 1.17, Z + .43, .045, DARK, seg=6, rings=4)
        for x_, y_, r, c in ((.34, .56, .12, "#f3ead6"), (.17, .1, .13, "#8a5a3c")): sphere(F.M, X + s * x_, y_, Z + .08, r, hexcol(c), seg=8, rings=6)
    F.done(); plain(F.side(1), 2, "#8fa7a8", skip=1)
    F = block(Q(56.6, 67.6, 7), 7.2, "#6f767a", parapet=.3, name="유리 2층"); w = F.w / 2                                              # 유리와 철골, 끝은 회색 돌벽
    F.window(-w + .4, w - .7, 4.2, 6.8, "#2c3034", mull=6, glass=GLASS2, sill=False); F.eave(-w, w, 4.0, .9, TILE_K, TILE_K2, drop=.4); F.shop(-w + .4, w - .7, 2.7, "#2c3034"); F.slab(w - .5, w, 0, 7.4, 0, .2, "#9b968d"); F.done()
    E = F.side(1); E.slab(-E.w / 2, E.w / 2, -.5, 7.4, 0, .04, "#a09a8f"); E.grid(.28, .42, "#857f75", d=.055); E.disc(0, 5.2, .07, .42, "#3a7f86", 18, (.33, "#2f4a55")); E.done()

    # ───── 남서쪽 갈림길 둘레 ─────
    F = block(Q(91.5, 103.5, 11), 9.6, "#cbb899", parapet=.6, cap="#8d7f68", name="중국성"); w = F.w / 2                                # 베이지 돌판 3층
    for E in (F, F.side(3)):
        e = E.w / 2; E.grid(1.1, 1.5, "#b3a184"); E.row(2, 4.9, 6.5, "#8fa7a4", gap=1.1, mull=2, glass=GLASS2); E.row(2, 7.7, 9.0, "#8fa7a4", gap=1.1, mull=2)
        if E is not F: E.board(0, 2.5, 3.4, 1.0, "中國城", "#f2f0ea", "#c8242a", brush=True); E.shop(-e + .6, e - .6, 2.4, "#7c1f26"); E.done()
    F.eave(-3.4, 3.4, 4.5, 1.5, TILE_K, TILE_K2, drop=.6); F.slab(-2.2, 2.2, 0, 2.9, 0, .3, "#a3202a"); F.shop(-1.4, 1.4, 2.4, "#7c1f26", d=.32); F.blade(-w + .5, 4.0, 1.3, 5.0, "中國城", "#b3202c", "#fbf7ee", "#e9e4d8", brush=True); F.posters(-w + .5, -2.4, .3, 2.3, ("#c8242a",)); F.posters(2.5, w - .4, .3, 2.3, ("#c8242a", "#f4efe2")); F.done(); plain(F.side(1), 3, "#8fa7a4")
    F = block(W(91.5, 104.0, 8), 6.8, "#8a8a86", parapet=.1, roof="#3a3d42", name="회색 벽돌 마루집"); w = F.w / 2                                # 붉은 기둥과 초록 난간의 2층 마루
    F.grid(.16, 90, "#767671"); F.slab(-w, w, 3.2, 3.45, 0, 1.5, "#5c7f72", body=True); F.pillars((-w + .2, -w / 3, w / 3, w - .2), 6.6, "#a3202a", r=.17, d=1.3); G["lattice_rail"](F.M, -w + .2, w - .2, 3.45, .85, 1.42, hexcol("#5f9080"), step=1.0); F.eave(-w - .4, w + .4, 7.4, 2.1, TILE_K, TILE_K2, drop=.7, under=hexcol("#5f9080"))
    F.row(3, 4.1, 5.8, "#5f9080", gap=1.2); F.shop(-w + .5, w - .5, 2.5, "#5f9080"); F.stall(-w + .6, -1.0, "#a3202a", goods="#c8352f"); F.board(2.2, .2, .8, 2.1, "탕후루", "#b3202c", "#fff3d0", vertical=True, d=.2, depth=.05); F.done(); plain(F.side(1), 2, "#5f9080"); plain(F.side(3), 2, "#5f9080")
    # 짜장면박물관 맞은편 언덕길의 파스텔 건물들
    r52 = max(road["차이나타운로52번길"], key=lambda r: len(r["P"]))["P"]; r52 = r52[np.argsort(r52[:, 0])]; P52 = lambda x: np.array([x, np.interp(x, r52[:, 0], r52[:, 1]) - 4.0])
    for x0, x1, wall, sign, bg, aw, hh in PASTEL if np.ptp(r52[:, 0]) > 20 else ():
        F = block(rect(P52(x0), P52(x1), 7.5), hh, wall, parapet=1.1, cap="#3a3d42", name=sign); w = F.w / 2; F.slab(-w, w, hh - .1, hh + 1.1, 0, .25, "#3a4044"); F.row(2, 4.1, 5.6, "#2f3336", gap=.9, mull=2); F.board(0, 2.75, 2 * w - .8, .95, sign, bg, "#2b2b2b" if bg == "#f2f2ee" else "#ffffff"); F.awning(-w + .1, w - .1, 2.75, 1.1, aw, drop=.35); F.shop(-w + .5, w - .5, 2.2, "#3a3f42"); F.done()
    return lots.log


PASTEL = ((24.6, 31.2, "#8b9092", "해비치주얼리공방", "#f2f2ee", "#eec12e", 6.8), (31.6, 37.8, "#d59ab4", "보이명차", "#7c4f8f", "#b7487a", 7.2), (38.2, 43.6, "#a9c4cc", "고문진보", "#f2f2ee", "#3a5f86", 6.6))


def gonghwa(G, poly, a, b, nn):
    """공화춘(共和春): 4층, 청록 큰 유리와 주홍 기둥, 층 사이 단청 띠, 검은 기와 처마, 붉은 세로 간판."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = (b - a) / np.hypot(*(b - a))
    if np.dot([-t[1], t[0]], nn) < 0: a, b = b, a
    P = np.asarray(poly, float); i = int(np.argmin(np.hypot(*(P - a).T))); Pv = [P[(i + s * k) % 4] for s in [1 if np.allclose(P[(i + 1) % 4], b) else -1] for k in range(4)]
    lots = Lots(G); F = lots.block(Pv, 14.4, "#a5362c", parapet=.35, cap="#3a3d42", name="공화춘"); w = F.w / 2; O, TEAL = "#cf4a2b", hexcol("#3d8586")
    for E, full in ((F, 1), (F.side(1), 0), (F.side(3), 0)):
        e = E.w / 2; n = 5 if full else 4; us = [-e + .3 + k * (2 * e - .6) / n for k in range(n + 1)]
        for k in range(n):
            u0, u1 = us[k] + .3, us[k + 1] - .3
            for f in range(1, 4):
                E.window(u0, u1, f * 3.55 + .75, f * 3.55 + 2.95, "#a32a22", mull=2, glass=TEAL, transom=f * 3.55 + 2.35, sill=False)
                if full: G["lattice_rail"](E.M, u0, u1, f * 3.55 + .3, .55, .2, hexcol("#c8382a"), step=.8, cap=GOLDC)
        E.pillars(us, 14.2, O, r=.27, d=.22)
        for f in range(1, 5):                                                                              # 단청 띠: 초록·파랑·노랑 무늬가 이어져요
            y = f * 3.55 - .42 if f < 4 else 13.65; E.band(y, y + .62, .34, "#1f6f58"); E.band(y + .56, y + .66, .42, "#d9a741"); E.band(y - .05, y + .04, .42, "#d9a741"); k_ = int(2 * e / .52)
            for k in range(k_):
                u = -e + (k + .5) * 2 * e / k_; c = ("#e8c23a", "#2b62b0", "#e9e2cc", "#c8382a")[k % 4]; E.quad(u - .2, u + .2, y + .12, y + .5, .355, c); E.disc(u, y + .31, .37, .11, ("#c8382a", "#e9e2cc", "#2b62b0", "#e8c23a")[k % 4], 8)
        E.eave(-e - .5, e + .5, 15.1, 1.3, TILE_K, TILE_K2, drop=.7, under=hexcol("#1f6f58"), fascia=hexcol("#a32a22"), curl=.8)
        if full:
            for k in range(n): (E.shop(us[k] + .35, us[k + 1] - .35, 2.6, "#6e1f1a", glass=hexcol("#2a4a4c")))
            E.eave(-e - .2, e + .2, 4.0, 1.5, TILE_K, TILE_K2, drop=.6, under=hexcol("#1f6f58"), fascia=hexcol("#a32a22"), curl=.5); H1 = G["H1"]; _lo = min(H1(*E.at(u, v)) for u in np.linspace(-e, e, 9) for v in (.1, 1.5)) - E.y0 - .5; E.slab(-e + .05, e - .05, _lo, .05, -.1, 1.5, "#b9b2a3", body=True); E.slab(-e, e, -.1, .07, 1.36, 1.58, "#cfc9bb")
            for k in range(int(2 * e / 1.1)):                                                       # 기단이 높아지는 쪽: 돌 이음매와 붉은 난간
                u = -e + .3 + k * 1.1; gl_ = H1(*E.at(u, 1.6)) - E.y0
                if gl_ < -.45: E.slab(u - .05, u + .05, .05, 1.0, 1.36, 1.46, "#a32a22"); k and H1(*E.at(u - 1.1, 1.6)) - E.y0 < -.45 and (E.slab(u - 1.1, u, .9, .98, 1.38, 1.44, "#c8382a"), E.slab(u - 1.1, u, .45, .51, 1.38, 1.44, "#c8382a"))
                if gl_ < -.2: E.slab(u - .012, u + .012, _lo, -.1, 1.5, 1.508, "#8f897c")
            E.slab(-1.35, 1.35, 4.5, 12.9, .3, .75, "#b8463c"); E.text(0, 8.7, 2.5, 8.2, "共和春", .77, "#b8463c", "#f8f3ea", "#e9c7b8", vertical=True, brush=True)
            for s in (-1, 1): E.board(s * (e - 2.4), 2.62, 3.6, .78, "共和春" if s < 0 else "공화춘", "#6b1418", "#efc85a", "#c9962e", d=1.4, brush=s < 0)
            E.slab(-3.3, 3.3, 15.4, 17.5, -.6, -.25, "#6b1418", back=True); E.text(0, 16.45, 6.4, 1.9, "共和春", -.235, "#6b1418", "#efc85a", "#c9962e", brush=True)
            for u in (-2.6, 2.6): E.slab(u - .08, u + .08, 14.4, 15.5, -.5, -.38, "#4a4643", back=True)
            for s in (-1, 1): stone_lion(E.M, s * 1.9, .05, 1.1, 0)
            for u in us[1:-1]: red_lantern(E.M, u, 3.15, 1.2, r=.26, segments=12)
        else:
            for k in range(n): E.window(us[k] + .5, us[k + 1] - .5, .9, 2.6, "#6e1f1a", mull=2)
        E.done()
    return (a + b) / 2, F.n, F.y0


# ───── 이름난 건물 사이의 보통 가게 ─────
NAMES = {"cn": ("양꼬치", "마라탕", "왕만두", "중화요리", "월병 선물", "기념품", "차와 다기", "카페 홍등", "꽈배기", "수타 짜장", "치파오 대여", "도장 새김"),
         "kr": ("미용실", "세탁소", "분식", "꽃집", "편의점", "철물점", "약국", "문구", "커피", "사진관", "한식", "빵집"),
         "jp": ("개항장 커피", "공방", "책방", "찻집", "갤러리", "도자기", "소품 가게", "양과자", "목공방", "사진 전시")}
TONES = {"cn": (("#b0553c", 1), ("#8c4a3a", 1), ("#d9cdb6", 0), ("#a9a49a", 2), ("#6f5140", 3), ("#e6e0d2", 2), ("#9a6a50", 1), ("#c3a988", 0)),
         "kr": (("#d8d0c0", 0), ("#a7614a", 1), ("#c4bfb5", 2), ("#e3ded3", 2), ("#b9a58e", 0), ("#9aa3a3", 2), ("#8f5f4c", 1), ("#cdb9a2", 0)),
         "jp": (("#6a4c38", 3), ("#d6cdbb", 0), ("#7a5a44", 3), ("#8d4b3b", 1), ("#c8bda8", 0), ("#5c4434", 3))}
ACCENT = {"cn": ("#9c2430", "#1f6f58", "#a8342a", "#7c2430", "#2b5f9a"), "kr": ("#2f5f8f", "#3d7a5a", "#8f2436", "#4b5257", "#b57a34", "#5a4a7a"), "jp": ("#3a2c24", "#2f4a44", "#5a2f2a", "#3a3f44")}


def tone(style, x, z):
    """자리마다 정해지는 벽 색과 재질 번호 (0 미장, 1 벽돌, 2 타일, 3 나무 살)."""
    T = TONES[style]; return T[int(abs(math.sin(x * 1.31 + z * 2.17)) * 997) % len(T)]


def terrace(F, names, awn):
    """차이나타운 초입에 마주 선 2층 마루집: 짙은 벽돌 벽, 붉은 기둥, 옥색 난간의 긴 마루, 기와 처마 (거리 사진에서 본 짜임)"""
    w = F.w / 2; F.grid(.16, 90, "#5a5552"); F.slab(-w, w, 3.2, 3.42, 0, 1.4, "#8fb8a6", body=True); n = max(2, round(F.w / 4.2)); F.pillars([-w + .2 + (F.w - .4) * k / n for k in range(n + 1)], 6.4, "#a3202a", r=.16, d=1.2); F.G["lattice_rail"](F.M, -w + .2, w - .2, 3.42, .85, 1.32, hexcol("#8fb8a6"), step=.8)
    F.eave(-w - .3, w + .3, 6.9, 1.9, TILE_K, TILE_K2, drop=.6, under=hexcol("#5f9080")); F.row(max(2, round(F.w / 2.6)), 4.0, 5.8, "#e6e0d2", gap=.8, mull=1); F.shop(-w + .3, w - .3, 2.45, "#5f9080"); F.awning(-w + .15, w - .15, 2.95, 1.7, awn or "#127f86", drop=.45)
    if names: F.board(0, 2.5, min(F.w - .8, .62 * len(names[0]) + 1), .62, names[0], *(LOOKS_.sign(LOOK[0], names[0]) or ("#b3202c", "#fff3d0")), d=.2, depth=.06)
def cnglass(F, floors, names, fh=3.2):
    """붉은 기둥 사이를 통유리로 두르고 층마다 단청 띠를 댄 중국음식점(거리 사진에서 본 짜임)"""
    w = F.w / 2; F.slab(-w, w, -1.5, .12, 0, .1, "#a09a8f"); sq = ("#2f7a5a", "#c8312c", "#2a6a9a", "#e0b04a")
    for f in range(floors):
        y1 = min(F.h - .1, (f + 1) * fh + .15); F.window(-w + .22, w - .22, f * fh + (.18 if f == 0 else .45), y1 - .28, "#8e1f26", mull=max(2, round(F.w / 1.5)), d=.07); F.slab(-w, w, y1 - .28, y1 + .22, 0, .2, "#25628f")
        for k in range(max(2, int(F.w / 1.1))): u = -w + (k + .5) * F.w / max(2, int(F.w / 1.1)); F.slab(u - .2, u + .2, y1 - .16, y1 + .1, .2, .225, sq[(k + f) % 4])
    n = max(1, round(F.w / 3.8)); F.pillars([-w + .16 + (F.w - .32) * k / n for k in range(n + 1)], F.h - .05, "#b3202c", r=.16, d=.18)
    if names: F.board(0, 3.0, min(F.w - .8, .62 * len(names[0]) + 1), .66, names[0], *(LOOKS_.sign(LOOK[0], names[0]) or ("#b3202c", "#ffe9a8")), d=.3, depth=.06)
def generic(F, style, mat, wall, floors, fh=3.2):
    """보통 가게 앞면: 벽 재질·창·차양·간판 짜임이 자리마다 달라요."""
    if LOOK[0] and LOOK[0].get("st") == "terrace" and F.w > 3.6 and F.h > 5.5: _h = RNAMES.near(*F.c[:2], 13.0) if RNAMES.ok else None; return terrace(F, [_h[0]] if _h else list(LOOK[0].get("signs", {}))[:1], LOOK[0].get("awn"))
    r = np.random.default_rng(int(abs(F.c[0] * 131 + F.c[1] * 977)) + 7); pick = lambda xs: xs[int(r.integers(0, len(xs)))]; w = F.w / 2; ac = pick(ACCENT[style]); wc = "#%02x%02x%02x" % tuple(int(v) for v in np.clip(np.asarray(wall) * 255, 0, 255))
    F.slab(-w, w, -1.5, .12, 0, .1, "#a09a8f"); up = 3.35
    if mat == 1: F.band(up, up + .22, .09, wall * .78)
    if mat == 2: F.grid(.6, 1.2, wall * .82, y0=up)
    if mat == 3: F.slats(.34, wc, up, min(F.h, floors * fh + .3), depth=.06)
    n = max(1, round(F.w / 3.1)); fr = {"cn": ("#8b2a2c", "#efe6d2", "#3b3230"), "kr": ("#d7dadc", "#4b5257", "#efece4"), "jp": ("#2e241d", "#f0ebe0", "#4a3a2e")}[style]; fc = pick(fr)
    for f in range(1, floors):
        kind = int(r.integers(0, 3)); y = f * fh + (.95 if kind else .75)
        lw_ = LOOK[0].get("win") if LOOK[0] else None; kind = {"strip": 2, "curtain": 3, "punched": 0 if kind == 0 else 1, "few": 4}.get(lw_, kind); fc = {"white": "#e9ebea", "silver": "#c6cbce", "dark": "#33383c", "brown": "#5a3f2e", "black": "#26292c", "green": "#3f7a62"}.get(LOOK[0].get("sash"), fc) if LOOK[0] else fc
        if kind == 4: F.row(1, y, y + 1.2, fc, gap=max(1.1, F.w * .36), mull=1, d=.08); continue
        if kind == 3: F.window(-w + .3, w - .3, f * fh + .4, min(F.h - .25, (f + 1) * fh + .1), fc, mull=max(2, n * 2), d=.08); continue
        if kind == 2 and F.w > 5: F.window(-w + .8, w - .8, y, y + 1.35, fc, mull=max(2, n * 2 - 1), d=.08)
        else: F.row(n, y, y + (1.7 if kind == 0 else 1.35), fc, gap=1.1, mull=1 + (mat == 2), d=.08)
        if style == "cn" and f == 1 and r.random() < .45: F.G["lattice_rail"](F.M, -w + .4, w - .4, f * fh + .3, .6, .42, hexcol("#a32a22"), step=.9); F.slab(-w + .4, w - .4, f * fh + .18, f * fh + .3, 0, .5, "#4a3a30")
    bays = 1 if F.w < 7 or r.random() < .3 else 2; cut = [-w + .25, w - .25] if bays == 1 else [-w + .25, (r.random() - .5) * w * .5, w - .25]
    for k in range(bays):
        a, b = cut[k] + .12, cut[k + 1] - .12; c = (a + b) / 2; W_ = b - a; ac = pick(ACCENT[style]); name = pick(NAMES[style]); _hit = RNAMES.near(*(F.c + F.t * c)[:2], 13.0) if RNAMES.ok else None; name = _hit[0] if _hit else "" if RNAMES.ok else name; light = r.random() < .45; bg, fg = (("#f2eee2", ac) if light else (ac, "#f6efdc")); bg, fg = LOOKS_.sign(LOOK[0], name) or (bg, fg)
        if style == "jp":
            F.shop(a + .15, b - .15, 2.35, "#4a3626"); F.eave(a - .1, b + .1, 3.25, 1.0, TILE_K, TILE_K2, drop=.42); name and F.board(c, 3.3, min(W_ - .4, .55 * len(name) + .9), .62, name, "#e9dfc8" if light else "#33271f", "#33271f" if light else "#ecdcb4", d=.1)
        else:
            F.shop(a + .15, b - .15, 2.45, pick(("#3b4146", "#5e4030", "#8a9196", ac))); (F.board if name else lambda *a_, **k_: F.slab(a, b, 2.72, 2.9, 0, .12, ac))(c, 2.72, W_ - .1, .82, name, bg, fg, ac if light else None, d=.14, depth=.16)
            if (r.random() < .7) if not LOOK[0] else bool(LOOK[0].get("awn")): F.awning(a, b, 2.72, .9 + r.random() * .5, pick(ACCENT[style]) if not LOOK[0] else LOOK[0]["awn"], drop=.36, stripe=pick((None, "#efe9dc")))
            elif style == "cn": F.eave(a - .1, b + .1, 4.1, .8, TILE_K, TILE_K2, drop=.4)
        if style != "jp" and r.random() < .4 and F.h > 6.2 and name and len(name) < 9: F.blade(b - .25, 3.8, .75, min(2.4, .6 * len(name) + .5), name.replace(" ", ""), bg, fg, ac)
        if r.random() < .5: F.posters(a + .2, a + 1.0, .35, 1.75, (pick(("#b01f2a", "#f0c23a", "#f4efe2", "#2c2a28")),), d=.18)
        if r.random() < .35: F.M.cyl((b - .55, .55), .2, .27, -.05, .42, hexcol("#8a5440"), seg=10); sphere(F.M, b - .55, .72, .55, .34, hexcol("#4f7a45"), seg=9, rings=6)
    if r.random() < .4 and floors > 1: F.ac(w - .9, fh + .25)
    F.band(F.h - .22, F.h, .16, wall * .85 + .05)
