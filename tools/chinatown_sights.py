"""차이나타운의 이름난 자리들: 삼국지 벽화거리, 공자상, 의선당, 초한지 길 벽돌집, 한중문화관과 仁華門 광장, 아트플랫폼 벽돌 창고.
2025년 7월 거리뷰와 2013~2023년 사진을 보고 지었어요. 크기는 사진 비례로 어림한 값이에요. 부품은 street_front.py.
벽화 그림은 assets/walk/mural-*.webp (ATTRIBUTION.md 참고)이고, 게임(walk-3d.js)이 벽에 붙여요."""
import math
import numpy as np
from glbkit import Mesh
from walkkit import shade, tint, place, red_lantern, stone_lion, hanok_roof, pavilion
from figures import sphere, lathe, loft, tube, ellipsoid
from street_front import hexcol, Front, Lots, GLASS, GLASS2, GOLDC, DARK

TILE_K, TILE_K2 = hexcol("#3a3d42"), hexcol("#4a4e54")
TILE_Y, TILE_Y2 = hexcol("#e3b62f"), hexcol("#cf9f22")
TILE_O, TILE_O2 = hexcol("#b5713c"), hexcol("#9a5a2c")
TILE_G, TILE_G2 = hexcol("#3f7d63"), hexcol("#316a52")
STONE = [hexcol(c) for c in ("#b7ab98", "#9d9181", "#c6bba9", "#8c8375", "#aa9a80")]
SAM = ("도원결의", "적토마", "삼고초려", "제갈량", "적벽의 밤", "기마대", "초선", "작전 회의", "조자룡", "성문 앞", "황제의 조정", "강가의 목동")
CHU = ("항우와 오추마", "초나라 기마대", "한신의 청", "세 신하", "홍문의 연회", "해 질 녘 산등성이", "홍구의 약속", "패왕별희", "오강의 이별", "문서를 지킨 소하", "성벽의 활", "한나라의 시작")
BIG = dict(eight=(0, 0, 1536, 610), lake=(0, 613, 766, 1041), three=(769, 613, 1535, 1041), title=(0, 1042, 344, 1536), mosaic=(1046, 1044, 1534, 1532))
for _k in range(8): BIG[f"face{_k}"] = (352 + _k % 4 * 160, 1046 + _k // 4 * 246, 502 + _k % 4 * 160, 1284 + _k // 4 * 246)


def uv(sheet, cell):
    """그림 한 칸의 자리 (왼쪽, 아래, 오른쪽, 위 · 0~1)."""
    if sheet == "big": a, b, c, d = BIG[cell]; W, H_ = 1536, 1536
    else: W, H_ = 1536, 1024; i, j = cell % 4, cell // 4; a, b, c, d = i * 384 + 4, j * 341.3 + 4, i * 384 + 380, j * 341.3 + 337
    return [round(a / W, 4), round(1 - d / H_, 4), round(c / W, 4), round(1 - b / H_, 4)]


def art(F, sheet, cell, u, y, w, h, d):
    """벽화 한 점 (u, y = 가운데)."""
    q = F.at(u, d); F.G["SIGNS"].append(dict(art=sheet, uv=uv(sheet, cell), at=[round(float(q[0]), 3), round(float(F.y0 + y), 3), round(float(q[1]), 3)], yaw=round(F.yaw, 4), w=round(w, 2), h=round(h, 2)))


def road(G, name, near=None):
    """이름난 길의 가운데 줄 (near 를 주면 그 자리에 가장 가까운 토막)."""
    rs = [r for r in G["ROADS"] if r["name"] == name and r["kind"] not in ("steps", "stairs")]
    r = min(rs, key=lambda r: np.hypot(*(r["P"] - near).T).min()) if near is not None else max(rs, key=lambda r: len(r["P"]))
    P = r["P"]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    at = lambda s: np.array([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])])
    s_of = lambda q: float(L[np.argmin(np.hypot(*(P - np.asarray(q)).T))])
    def side(s, off): t = at(s + 1.5) - at(s - 1.5); t /= np.hypot(*t); return at(s) + np.array([-t[1], t[0]]) * off
    return at, s_of, side, r


def dragon(M, pts, r, col, horn=None, scale=1.0, belly=None):
    """굽이치는 용: 점들(꼬리 → 머리)을 따라 굵기가 변하는 몸, 등지느러미, 네 발, 머리와 뿔·수염."""
    col = hexcol(col) if isinstance(col, str) else col; dk, lt = shade(col, .28), tint(col, .3); horn = dk if horn is None else hexcol(horn); P = [np.asarray(p, float) for p in pts]
    S = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]; n = max(24, int(S[-1] / (r * .62))); at = lambda t: np.array([np.interp(t * S[-1], S, [p[k] for p in P]) for k in range(3)])
    Q = [at(i / n) for i in range(n + 1)]
    for _ in range(3): Q = [Q[0]] + [(a + 2 * b + c) / 4 for a, b, c in zip(Q, Q[1:], Q[2:])] + [Q[-1]]
    R = [r * (.25 + .85 * math.sin(min(1.0, i / n * 1.25 + .08) * math.pi * .62)) * (1 - .25 * max(0, i / n - .85) / .15) for i in range(n + 1)]
    tube(M, Q, R, col, n=8, cols=[col if i % 2 else dk if i % 4 == 0 else lt for i in range(n)])
    for i in range(2, n - 1):
        t = Q[i + 1] - Q[i - 1]; t /= np.linalg.norm(t) + 1e-9; up = np.array([0, 1.0, 0]) - t * t[1]; up /= np.linalg.norm(up) + 1e-6; a, b, c = Q[i] - t * r * .35 + up * R[i] * .9, Q[i] + t * r * .35 + up * R[i] * .9, Q[i] - t * r * .3 + up * (R[i] * 1.75)
        M.tri(a, b, c, horn); M.tri(b, a, c, horn)
        if i in (int(n * .3), int(n * .62)):
            s_ = np.cross(t, up)
            for s in (-1, 1):
                k = Q[i] + s_ * s * R[i] * 1.5 - up * R[i] * 1.0; f = k + t * r * 1.1 - up * r * .8; tube(M, [Q[i] + s_ * s * R[i] * .6, k, f], [R[i] * .5, R[i] * .36, R[i] * .24], col, n=6)
                for v in (-.5, 0, .5): M.beam(f, f + (t * .9 + s_ * v - up * .25) * r * .8, r * .16, r * .16, horn)
    h, f = Q[-1], Q[-1] - Q[-3]; f /= np.linalg.norm(f) + 1e-9; f = f * .6 + np.array([f[0], 0, f[2]]) * .4; f /= np.linalg.norm(f) + 1e-9; s_ = np.cross(f, [0, 1.0, 0]); s_ /= np.linalg.norm(s_) + 1e-9; up = np.cross(s_, f); r = r * 1.15
    E = lambda a, b, c: h + f * a * r + s_ * b * r + up * c * r
    tube(M, [E(-.5, 0, 0), E(.4, 0, .25), E(1.2, 0, .2), E(2.3, 0, .05), E(2.7, 0, 0)], [r * .95, r * 1.12, r * .85, r * .6, r * .3], col, n=8); tube(M, [E(.4, 0, -.5), E(1.4, 0, -.85), E(2.2, 0, -.8)], [r * .6, r * .45, r * .22], dk, n=7)
    for s in (-1, 1):
        sphere(M, *E(1.0, s * .62, .85), r * .24, hexcol("#f4efe0"), seg=7, rings=5); sphere(M, *E(1.12, s * .72, .88), r * .12, hexcol("#1c1512"), seg=6, rings=4)
        tube(M, [E(.2, s * .5, .9), E(-.6, s * .8, 1.7), E(-1.5, s * .7, 2.1)], [r * .2, r * .15, r * .05], horn, n=6); tube(M, [E(2.5, s * .4, .1), E(3.1, s * 1.1, .6), E(3.0, s * 1.7, 1.3)], [r * .09, r * .07, r * .03], horn, n=5)
        for k in range(4): M.beam(E(.1 - .1 * k, s * .8, .5 - .4 * k), E(-1.2 - .1 * k, s * (1.35 + .1 * k), .7 - .55 * k), r * .28, r * .2, horn if k % 2 else lt)


def ring_roof(m, MD, P, y, over, rise, depth, tile, tile2, under, fascia, curl=1.1, rib=.45):
    """네 면이 모서리에서 맞물려 닫힌 처마지붕. P = 건물 네 모서리, over = 벽 밖으로 나온 길이, depth = 벽 안쪽으로 올라가는 길이."""
    P = np.asarray(P, float); n = len(P); c = P.mean(0)
    def off(d):
        Q = []
        for i in range(n):
            a, b, e = P[i - 1], P[i], P[(i + 1) % n]; t0, t1 = (b - a) / np.hypot(*(b - a)), (e - b) / np.hypot(*(e - b)); n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]]); n0 = n0 if (a - c) @ n0 > 0 else -n0; n1 = n1 if (b - c) @ n1 > 0 else -n1
            k = (n0 + n1) / (1 + n0 @ n1); Q.append(b + k * d)
        return np.array(Q)
    O, I = off(over), off(-depth); up = lambda u: curl * abs(2 * u - 1) ** 5
    for i in range(n):
        a, b, ai, bi = O[i], O[(i + 1) % n], I[i], I[(i + 1) % n]; L = np.hypot(*(b - a)); k = max(6, int(L / rib)); us = np.linspace(0, 1, k + 1); R = []
        for u in us:
            o_, i_ = a + (b - a) * u, ai + (bi - ai) * u; row = []
            for f in (0, .35, .7, 1): q = o_ + (i_ - o_) * f; row.append(np.array([q[0], y + up(u) * (1 - f) ** 2 + rise * (f ** 1.35), q[1]]))
            R.append(row)
        flip = np.cross(R[1][0] - R[0][0], R[0][3] - R[0][0])[1] < 0
        for j in range(k):
            for f in range(3):
                q = [R[j][f], R[j + 1][f], R[j + 1][f + 1], R[j][f + 1]]; m.quad(*(q[::-1] if flip else q), tile if j % 2 else tile2)
            for f in range(3): MD.beam(R[j][f] + [0, .05, 0], R[j][f + 1] + [0, .05, 0], .12, .1, shade(tile, .14))
            p, q = R[j][0], R[j + 1][0]; wa, wb = P[i] + (P[(i + 1) % n] - P[i]) * us[j], P[i] + (P[(i + 1) % n] - P[i]) * us[j + 1]; m.beam(p - [0, .16, 0], q - [0, .16, 0], .16, .34, fascia)
            s = [p - [0, .3, 0], q - [0, .3, 0], np.array([wb[0], y - .35, wb[1]]), np.array([wa[0], y - .35, wa[1]])]; m.quad(*(s if flip else s[::-1]), under)
        e0, e1 = R[0][0], R[0][3]; pts = [R[0][f] + [0, .16, 0] for f in range(4)]
        for p, q in zip(pts, pts[1:]): m.beam(p, q, .34, .3, shade(tile, .25))                          # 추녀마루
        tip = e0 - e1; tip[1] = 0; tip /= np.linalg.norm(tip); m.beam(e0 + [0, .16, 0], e0 + tip * .5 + [0, .6, 0], .26, .24, shade(tile, .25))
    return I


def reserve(G):
    """건물을 채우기 전에: 이름난 자리의 몸채를 먼저 세우고 땅을 잡아 둬요."""
    H1, m, MD = G["H1"], G["m"], G["MD"]; lots = Lots(G); block, rect, plain = lots.block, lots.rect, lots.plain; mark, B = G["mark_poly"], G["BOCC"]; hold = lambda P: mark(np.asarray(P, float))

    # ───── 만다복 · 의선당 · 검은 유리 커피집 (차이나타운로 북쪽, 거리뷰 2025-07) ─────
    at, s_of, side, r = road(G, "차이나타운로", (130, -76)); s0 = s_of((142, -30)); sgn = 1 if side(s0 + 50, 5)[0] < at(s0 + 50)[0] else -1
    Wp = lambda s, off=4.7: side(s, sgn * off); Ep = lambda s, off=4.7: side(s, -sgn * off)
    ls = np.linspace(0, 200, 801); zs = np.array([at(v)[1] for v in ls]); S = lambda z: float(ls[np.argmin(abs(zs - z))])
    west = lambda z0, z1, dep, off=4.7: [Wp(S(z0), off), Wp(S(z1), off), Wp(S(z1), off + dep), Wp(S(z0), off + dep)]   # 길에서 서쪽을 볼 때: 왼쪽 = 남
    east = lambda z0, z1, dep, off=4.7: [Ep(S(z1), off), Ep(S(z0), off), Ep(S(z0), off + dep), Ep(S(z1), off + dep)]
    F = block(west(-61.5, -80.5, 13, 6.2), 5.2, "#8a5442", parapet=.1, roof="#3a3d42", name="만다복"); w = F.w / 2      # 낮은 벽돌 2층에 검은 기와가 층층이
    F.slab(-w, w, 3.0, 5.2, 0, .06, "#e4dccb"); F.slab(-w - .3, w + .3, 5.2, 5.5, -.2, .35, "#7a2c25"); F.eave(-w - .5, w + .5, 6.5, 1.5, TILE_K, TILE_K2, drop=.95, curl=.9)
    F.eave(-w - .3, w + .3, 3.35, 1.25, TILE_K, TILE_K2, drop=.6, curl=.6); F.row(5, 3.75, 4.85, "#5c231d", gap=.5, mull=3, glass=hexcol("#6b5a44"))
    for a, b in ((-w + .5, -2.6), (2.6, w - .5)): F.fret(a, b, .95, 2.5, "#8f2a24"); F.slab(a, b, -.4, .95, 0, .2, "#7b4a3a")
    F.slab(-2.4, 2.4, 0, 2.7, 0, .12, "#5c1d18"); F.shop(-1.5, 1.5, 2.35, "#7d241d", d=.14); F.pillars((-2.2, 2.2), 2.75, "#b3262a", r=.2, d=1.05); F.board(0, 2.75, 4.2, 1.15, "萬多福", "#a51f22", "#f6d469", "#d9a741", d=1.2, brush=True)
    F.blade(w - .5, 3.5, 1.0, 2.6, "萬多福", "#b01f2a", "#f6d469", "#d9a741", d=.5, brush=True)
    for s in (-1, 1): q = F.at(s * 2.75, 1.7); y_ = min(F.y0, max(H1(*(q + v)) for v in ((.4, 0), (-.4, 0), (0, .4), (0, -.4))) + .12); MD.box((q[0], y_ - .7, q[1]), (1.3, .74, 1.0), hexcol("#a9a49a"), yaw=F.yaw - math.pi / 2); stone_lion(MD, q[0], y_, q[1], F.yaw - math.pi / 2); red = F.at(s * 1.4, 1.1); red_lantern(MD, red[0], F.y0 + 2.7, red[1], r=.26)
    F.done(); plain(F.side(1), 2, "#5c231d"); plain(F.side(3), 2, "#5c231d")

    P_ = west(-83.2, -102.0, 1.1, 5.2); F0 = block(west(-86.35, -102.0, 1.1, 5.2), 3.5, "#e8ae34", parapet=0, cap="#b5713c", name="의선당 담", steps=False); F0.done()      # 의선당: 노란 담 아래는 파란 띠, 가운데 팔선 벽화
    F = Front(G, P_[0], P_[1], F0.y0, 3.5); w = F.w / 2; e0 = -w + 3.15
    for k in range(6): u0, u1 = e0 + (w - e0) * k / 6, e0 + (w - e0) * (k + 1) / 6; g0, g1 = (H1(*F.at(u_, .1)) - F.y0 for u_ in (u0, u1)); F.M.quad((u0, g0 - .3, .05), (u1, g1 - .3, .05), (u1, 1.02, .05), (u0, 1.02, .05), hexcol("#2f62a0"))
    F.slab(e0, w, 1.02, 1.1, 0, .07, "#f1e3b4"); F.slab(e0, w, 3.12, 3.5, 0, .16, "#2f6a9c")
    for k in range(int((w - e0) / .42)): F.slab(e0 + k * .42, e0 + .22 + k * .42, 2.98, 3.2, .02, .34, "#2b5f8e" if k % 2 else "#3f86b8", bottom=True)
    F.eave(-w - .2, w + .2, 4.05, 1.1, TILE_O, TILE_O2, drop=.5, curl=.4); F.slab(-w - .2, w + .2, 4.0, 4.28, -.4, .05, "#8a4f28", back=True)
    u = .75; F.slab(u - 4.75, u + 4.75, .42, 2.98, .02, .1, "#e08a25")
    for k in range(34):                                                                                  # 그림틀의 마름모 무늬
        for yy in (.53, 2.87): a = u - 4.62 + k * .28; F.M.beam((a, yy - .06, .115), (a + .14, yy + .06, .115), .022, .02, hexcol("#f3c057")); F.M.beam((a + .14, yy + .06, .115), (a + .28, yy - .06, .115), .022, .02, hexcol("#f3c057"))
    art(F, "big", "eight", u, 1.7, 9.0, 2.16, .125); F.text(u + 3.7, 2.55, 1.2, .32, "八仙過海", .14, "#f2f1f3", "#26262a", "#f2f1f3", brush=True)
    g = -w + 1.6; yg = min(H1(*F.at(g + v, .7)) for v in (-1, 0, 1)) - F.y0 + .04; mar, gold_ = "#7a2320", hexcol("#d9a741")                     # 자주색 대문: 길과 같은 높이에서 활짝 열려 안마당이 보여요
    for s in (-1, 1):
        a_, b_ = sorted((g + s * 1.02, g + s * 1.52)); F.slab(a_, b_, yg - .5, 3.9, -1.1, .42, mar, body=True, back=True); F.slab(a_ - .04, b_ + .04, yg - .5, yg + .34, .4, .5, "#b9b2a3")
        l_ = g + s * .96; F.slab(*sorted((l_, l_ - s * .07)), yg + .04, 2.5, -1.02, .1, "#8f2f26", back=True); [sphere(F.M, l_ - s * .1, yg + .5 + .42 * j, -.2 - .25 * i, .05, gold_, seg=7, rings=4) for i in range(4) for j in range(5)]      # 안으로 열린 문짝과 금빛 못
        sphere(F.M, g + s * 1.3, yg + .62, .62, .3, hexcol("#c9c4b8"), seg=14, rings=9, sy=1.0); F.slab(g + s * 1.3 - .24, g + s * 1.3 + .24, yg - .3, yg + .38, .42, .86, "#b9b2a3")
    F.slab(g - 1.05, g + 1.05, 2.5, 3.9, -1.1, .42, mar, body=True, back=True, bottom=True); F.slab(g - 1.05, g + 1.05, yg - .4, yg + .06, -1.1, .42, "#bdb7aa", body=True); F.eave(g - 1.9, g + 1.9, 4.45, 1.6, TILE_O, TILE_O2, drop=.5, curl=.9)
    F.board(g, 2.62, 2.2, .8, "堂善義", "#14181f", "#d9a741", "#3a2a20", d=.5, brush=True)
    for s in (-1, 1): q = F.at(g + s * .8, .95); red_lantern(MD, q[0], F.y0 + 2.55, q[1], r=.17)
    yard = np.array([F.at(g - 1.5, -1.1), F.at(w - .5, -1.1), F.at(w - .5, -5.6), F.at(g - 1.5, -5.6)]); G["UISEON_YARD"] = (yard, F.at(g - .9, -3.9), F.at(g + 1.5, -3.0), F.y0 + yg)
    g = w - 2.2; F.window(g - .2, g + 1.4, 1.0, 2.2, "#5c3d22", mull=1); F.slab(g - 1.4, g - .5, 0, 2.2, .04, .12, "#6b3f24"); F.done()
    C_ = west(-83.6, -100.0, 7, 11.0); E_ = block(C_, 3.6, "#d99a3a", parapet=0, name="의선당 본채", steps=False); v_ = E_.w / 2; E_.slab(-v_, v_, 3.0, 3.5, 0, .2, "#2f7a6a"); E_.pillars(np.linspace(-v_ + .5, v_ - .5, 6), 3.4, "#b3262a", r=.19, d=.7)
    for k in range(5): u_ = -v_ + .5 + (k + .5) * (2 * v_ - 1) / 5; E_.slab(u_ - 1.1, u_ + 1.1, .3, 2.8, 0, .08, "#8f2a24"); E_.fret(u_ - .95, u_ + .95, 1.0, 2.6, "#d9a741")
    E_.done(); c = np.mean(C_, 0); e = C_[1] - C_[0]
    hanok_roof(m, c[0], H1(*C_[0]) + 4.0, c[1], 13.5, 8.0, yaw=-math.atan2(e[1], e[0]), rise=2.6, oh=.9, tile=TILE_O, tile2=TILE_O2, under=hexcol("#8f2a24"), curl=.5, ridge=hexcol("#8a4f28"), eave_c=hexcol("#7a4522")); hold(west(-83, -102, 14, 5.2))

    F = block(west(-103.0, -109.2, 12, 5.2), 16.6, "#20242a", parapet=.5, roof="#4b4f54", name="검은 유리 커피집"); w = F.w / 2     # 검은 유리 5층
    for E in (F, F.side(3), F.side(1)):
        v = E.w / 2
        for f in range(5):
            n = max(2, int(E.w / 1.5)); p = E.w / n
            for k in range(n): E.glass(-v + k * p + .06, -v + (k + 1) * p - .06, f * 3.1 + .15, f * 3.1 + 2.95, .03, hexcol("#2b3b46" if f else "#4a4238"))
        for f in range(1, 6): E.slab(-v, v, f * 3.1 - .1, f * 3.1 + .06, 0, .12, "#14171b")
        E.slab(-v, v, 15.5, 16.9, 0, .1, "#24282e"); E.text(0, 16.2, min(E.w - .8, 8.5), .95, "ALISTAR COFFEE INC.", .12, "#24282e", "#eef0f0")
        if E is not F: E.done()
    F.shop(-w + .5, w - .5, 2.6, "#15181c"); F.done()

    for z0, z1, hgt, wall, name in ((-64.0, -79.5, 15.6, "#e0d3bd", "cream"), (-83.0, -102.5, 12.6, "#ebe8e2", "white")):                                              # 길 동쪽: 붉은 기둥 크림색 5층, 붉은 띠 흰 4층
        F = block(east(z0, z1, 10.5, 5.2), hgt, wall, parapet=.6, cap="#a8323a", name=name); w = F.w / 2; n = 5 if name == "cream" else 6; p = 2 * w / n; nf = int(hgt / 3.1)
        for f in range(1, nf): F.row(n, f * 3.1 + .9, f * 3.1 + 2.3, "#b3303c" if name == "cream" else "#c9ccca", gap=1.2 if name == "cream" else .5)
        if name == "cream":
            for k in range(1, n): F.slab(-w + k * p - .22, -w + k * p + .22, 3.4, hgt, 0, .28, "#b3303c")
            F.shop(-w + .4, w - .4, 2.5, "#e0b42a"); F.awning(-w + .1, w - .1, 3.0, 1.7, "#c8242e"); F.board(0, 3.15, min(9.5, 2 * w - 1), .95, "COFFEE & BEVERAGE", "#e9dfc6", "#c8246a", "#c8246a")
        else:
            for f in range(1, nf + 1): F.slab(-w, w, f * 3.1 - .08, f * 3.1 + .22, 0, .3, "#a8323a")
            F.pillars(np.linspace(-w + .4, w - .4, n + 1), 3.0, "#b3262a", r=.19, d=.7); F.shop(-w + .5, w - .5, 2.5, "#8f2a24"); F.eave(-w, w, 3.85, 1.2, TILE_K, TILE_K2, drop=.6)
            F.board(-1.2, 3.9, 7.4, 1.35, "중국요리 짜장 짬뽕", "#c22a25", "#f2cf3c", "#8f2a24", d=.5)
        F.done(); [plain(F.side(k_), nf, "#8d9596", fh=3.1, skip=1 if k_ != 2 else 0) for k_ in (1, 2, 3)]

    # ───── 삼국지 벽화거리 (차이나타운로51번길) ─────
    at, s_of, side, r = road(G, "차이나타운로51번길"); k = 1 if side(60, 4)[1] < at(60)[1] else -1; N = lambda s, off, f=side, k=k: f(s, k * off); So = lambda s, off, f=side, k=k: f(s, -k * off); X = lambda x, xs=[at(v)[0] for v in np.arange(0, 200, .5)]: float(np.interp(x, xs, np.arange(0, 200, .5)))
    G["SAM_ROAD"] = (at, N, So, X); red = hexcol("#a8423a")
    def wall_bay(x0, x1, kind, i):
        F = Front(G, N(X(x0), 3.75), N(X(x1), 3.75), 0, 4.3); F.y0 = max(H1(*F.at(u_, .4)) for u_ in (-F.w / 2, 0, F.w / 2)) + .02; w = F.w / 2; tan = "#b89474"
        F.slab(-w, w, -2.0, 4.3, -.35, 0, tan, body=True, back=True); F.grid(.42, .84, "#9c7c60", y0=.85, y1=4.0); F.slab(-w, w, -1.2, .85, 0, .16, "#b5734f", top=hexcol("#c9a787"))
        F.eave(-w - (.12 if kind != "pair" else 0), w + (.12 if kind != "pair" else 0), 4.75, .95, TILE_Y, TILE_Y2, drop=.42, fascia=hexcol("#c9951f"), under=hexcol("#b89474"), rib=.3, curl=.15)
        for j in range(int(2 * w / .55)): u_ = -w + .28 + j * .55; F.M.beam((u_, 4.12, .02), (u_, 3.98, .8), .09, .12, hexcol("#8a3d2c"))
        F.grad(-w, w, 4.6, 6.2, -.5, hexcol("#8fc9dc"), hexcol("#5fb0d4")); F.slab(-w, w, -2, 6.2, -.85, -.52, "#9fb8c0", body=True, back=True)                   # 하늘색 그림 담
        for j in range(3):
            c = -w + (j + .5) * 2 * w / 3 + .4 * math.sin(i * 2.1 + j)
            for a, b, q in ((-.42, 0, .2), (-.12, .1, .3), (.22, .04, .25), (.5, -.03, .16)): F.disc(c + a, 5.45 + .25 * math.sin(j * 3 + i) + b, -.48, q, "#f2f6f6", 12)
        F.slab(-w, w, 7.0, 7.06, -.72, -.66, "#5b4a3c", back=True)
        for j in range(int(2 * w / .16)): F.quad(-w + j * .16, -w + j * .16 + .05, 6.2, 7.0, -.69, "#6d5843")
        if kind == "title": art(F, "big", "title", .1, 2.35, 2.3, 3.0, .03)
        elif kind == "three": art(F, "big", "three", 0, 2.3, 4.3, 2.7, .03)
        elif kind == "lake":
            art(F, "big", "lake", 0, 2.33, 4.9, 2.75, .03)
            for s in (-1, 1): art(F, "big", "face%d" % (0 if s < 0 else 1), s * 2.95, 2.1, .36, .56, .03)
        else:
            for a in (0, 1):
                for b in (0, 1):
                    c = (i * 4 + a * 2 + b + i) % 12; u_, y_ = (a - .5) * 2.05, 1.55 + (1 - b) * 1.5
                    F.quad(u_ - .86, u_ + .86, y_ - .6, y_ + .68, .02, "#f1efe8"); art(F, "sam", c, u_, y_ - .02, 1.66, 1.12, .03); F.text(u_ - .5, y_ + .6, .62, .13, SAM[c], .035, "#f1efe8", "#3a3630")
            art(F, "big", "face%d" % ((i * 3 + 2) % 8), 0, 2.25, .26, .42, .03)
        F.done(); q = [F.at(-w, -.3), F.at(w, -.3), F.at(w, -6.0), F.at(-w, -6.0)]; lo = min(H1(*p) for p in q) - 1.0; top = F.y0 + 5.9; hold([F.at(-w, 1.0), F.at(w, 1.0), *q[2:]]); mark(np.array(q), B)
        P = [q[0], q[1], q[2], q[3]]                                                                   # 담 위 마당: 흰 온실 같은 낮은 채
        for a, b in ((1, 2), (2, 3), (3, 0)): m.quad((P[a][0], lo, P[a][1]), (P[b][0], lo, P[b][1]), (P[b][0], top, P[b][1]), (P[a][0], top, P[a][1]), hexcol("#c9c4b8"))
        m.quad(*[(p[0], top, p[1]) for p in P], hexcol("#8f9a86")); return F
    x = 198.6; i = 0
    for kind, wd in (("title", 3.0), ("three", 5.0), ("pair", 4.3), ("pair", 4.3), ("lake", 6.6), ("pair", 4.3), ("pair", 4.3), ("pair", 4.3), ("pair", 4.3)):
        F = wall_bay(x - wd, x, kind, i); G["SAM_WALL"] = G.get("SAM_WALL", []) + [(F, kind)]; x -= wd; i += 1
    xw = x
    for j in range(2):                                                                                 # 서쪽 끝: 붉은 집과 붉은 테 액자들
        F = block([N(X(xw - 6.6 * (j + 1)), 3.75), N(X(xw - 6.6 * j - .2), 3.75), N(X(xw - 6.6 * j - .2), 11), N(X(xw - 6.6 * (j + 1)), 11)], 3.6 + j * 2.9, "#a8564a", parapet=.3, roof="#8c8a84", name=f"붉은 집 {j}"); w = F.w / 2; F.slab(-w, w, .3, 2.5, 0, .1, "#8f2a24")
        for q in range(3): art(F, "sam", (q * 5 + j * 3 + 1) % 12, (q - 1) * w * .62, 1.4, w * .54, 1.5, .12)
        F.window(-1.2, 1.2, 2.75 + j * 2.4, 3.4 + j * 2.6, "#e6e2d8"); F.done()
    x = 201.5                                                                                          # 동쪽: 돌담 위 금빛 용들과 나무
    for j in range(3):
        F = Front(G, N(X(x + j * 4.2 - 1.9), 3.75), N(X(x + j * 4.2 + 2.3), 3.75), 0, 1.9); F.y0 = H1(*F.at(0, .5)); w = F.w / 2; F.slab(-w, w, -2, 1.75, -.6, 0, "#8c8375", body=True, back=True); rr = np.random.default_rng(j + 5)
        for a in range(int(w * 2 / .36)):
            for b in range(6): ellipsoid(F.M, (-w + .18 + a * .36 + (b % 2) * .16, .08 + b * .31, .02), (.2, .17, .11), 0, STONE[int(rr.integers(5))], n=6, k=4)
        F.slab(-w, w, 1.75, 1.95, -.7, .08, "#6f5a44"); dragon(F.M, [(-1.9, 2.1, -.2), (-1.4, 2.7, -.1), (-.7, 2.25, 0), (0, 2.75, -.1), (.7, 2.4, 0), (1.2, 2.9, .1)], .17, "#d9a520", horn="#f0c542")
        for a in np.arange(-1.8, 1.9, .5): sphere(F.M, a, 2.0, -.05, .24, hexcol("#eef1ee"), seg=7, rings=4, sy=.7)
        F.done(); hold([F.at(-w, 1), F.at(w, 1), F.at(w, -7), F.at(-w, -7)])
    # 남쪽: 흰 낮은 집과 검붉은 기와, 파란 기와를 인 장수 벽화, 돌 문기둥
    F = block([So(X(199.0), 4.4), So(X(184.6), 4.4), So(X(184.6), 11.5), So(X(199.0), 11.5)], 3.3, "#e9e7e1", parapet=.35, roof="#6a4a40", name="흰 낮은 집"); w = F.w / 2; F.window(-w + 1.2, -w + 2.4, 1.2, 2.1, "#8d9596"); F.slab(-.6, .5, 0, 2.1, 0, .06, "#8a9296"); F.window(2.2, 3.6, 1.2, 2.1, "#4b5257"); F.grille(2.2, 3.6, 1.2, 2.1); F.slab(-w, w, 0, .5, 0, .05, "#a9a59c"); F.done(); plain(F.side(1), 1, "#8d9596")
    c = np.mean([So(X(199.0), 8), So(X(184.6), 8)], 0); e = So(X(199.0), 8) - So(X(184.6), 8); hanok_roof(m, c[0], F.y0 + 3.75, c[1], np.hypot(*e) - 1.5, 5.4, yaw=-math.atan2(e[1], e[0]), rise=1.3, oh=.4, tile=hexcol("#6b4a40"), tile2=hexcol("#7a5548"), under=hexcol("#e9e7e1"), curl=.08)
    for j, (xa, xb) in enumerate(((183.6, 178.6), (178.4, 173.4))):
        F = Front(G, So(X(xa), 3.8), So(X(xb), 3.8), 0, 2.6); F.y0 = H1(*F.at(0, .5)); w = F.w / 2; F.slab(-w, w, -1.5, 2.6, -.4, 0, "#8a5442", body=True, back=True); F.slab(-w + .35, w - .35, .55, 2.3, 0, .08, "#5c1d18"); art(F, "sam" if j else "big", 8 if j else "three", .35, 1.43, w * 1.25, 1.55, .1); F.quad(-w + .5, -w * .36, .65, 2.2, .1, "#f1ead6")
        for q in range(7): F.quad(-w + .62 + q * .12, -w + .66 + q * .12, .8 + (q % 3) * .1, 2.05, .105, "#4a443c")
        F.eave(-w - .2, w + .2, 3.15, .8, hexcol("#6d9fc0"), hexcol("#5a8bab"), drop=.4, curl=.4); F.slab(-w - .2, w + .2, 2.55, 3.2, -.75, .02, "#4f7c9a", back=True); F.done(); hold([F.at(-w, .6), F.at(w, .6), F.at(w, -2), F.at(-w, -2)])
    q = So(X(172.2), 4.2); y = H1(*q); e = So(X(173), 4.2) - So(X(171.4), 4.2); ya = -math.atan2(e[1], e[0]); m.box((q[0], y - 1, q[1]), (1.25, 4.7, 1.25), hexcol("#8c7f73"), yaw=ya); MD.box((q[0], y + 3.7, q[1]), (1.5, .16, 1.5), hexcol("#5f5750"), yaw=ya); hanok_roof(MD, q[0], y + 4.1, q[1], 1.2, 1.2, yaw=ya, rise=.6, oh=.4, tile=TILE_K, tile2=TILE_K2, curl=.4); hold([q + 1.5, q - 1.5, q + (1.5, -1.5)])
    for xa in np.arange(120, 171, 5.1):                                                                # 학교 쪽 축대 담
        F = Front(G, So(X(xa + 5.1), 3.8), So(X(xa), 3.8), 0, 1.9); F.y0 = H1(*F.at(0, .4)); w = F.w / 2; F.slab(-w, w, -1.8, 2.3, -.35, 0, "#b8a489", body=True, back=True); F.grid(.4, .8, "#9a8870", y1=2.3); F.slab(-w, w, 2.3, 2.48, -.45, .1, "#8d8478"); F.done(); hold([F.at(-w, .4), F.at(w, .4), F.at(w, -3), F.at(-w, -3)])

    # ───── 초한지 길: 벽화 담 건너편 낮은 벽돌집들, 담 뒤는 숲 ─────
    hold([(212.5, -57), (222, -48), (262, -58), (250, -135), (205, -130), (196.5, -104)]); G["CHU_WOOD"] = [(214, -62), (221, -54), (247, -62), (238, -120), (208, -118), (200, -100)]
    at, s_of, side, r = road(G, "자유공원서로", (209, -63)); k = 1 if side(s_of((209, -63)), 4)[0] < 209 else -1; zs2 = np.array([at(v)[1] for v in np.arange(0, 400, .5)]); xs2 = np.array([at(v)[0] for v in np.arange(0, 400, .5)]); near = (xs2 > 185) & (xs2 < 226) & (zs2 < -30) & (zs2 > -104); Sz = lambda z: float(np.arange(0, 400, .5)[np.argmin(abs(zs2 - z) + 99 * ~near)]); Wh = lambda z, off, f=side, k=k: f(Sz(z), k * off); G["CHU_SIDE"] = Wh
    for j, (za, zb, wall, aw) in enumerate(((-47.5, -58.5, "#7d4a3c", "#8fd0b8"), (-59.5, -70.5, "#8a5240", "#7cc4ad"), (-71.8, -83.0, "#6f4338", "#a9dccb"), (-84.2, -95.5, "#87503f", None))):
        a, b = (za, zb) if Wh(za, 4)[0] < at(Sz(za))[0] else (zb, za); P = [Wh(za, 4.4), Wh(zb, 4.4), Wh(zb, 12.5), Wh(za, 12.5)]
        F = block(P, 6.3, wall, parapet=.2, roof="#8b8f84", cap="#a3846f", name=f"벽돌집 {j}"); w = F.w / 2; F.slab(-w, w, 3.05, 3.2, 0, .12, "#a3846f"); F.slab(-w - .1, w + .1, 6.2, 6.45, -.2, .3, "#a3846f"); F.shop(-w + .9, -w + 4.1, 2.3, "#4a3428"); F.window(.2, w - .8, .95, 2.3, "#3c5a4e", mull=2, glass=GLASS2)
        for q in (-.62, 0, .62): F.window(q * w - .75, q * w + .75, 4.0, 5.4, "#e9e4d8", mull=1)
        if aw: F.awning(.0, w - .4, 2.85, 1.5, aw, drop=.4, val=.16); F.awning(-w + .5, -w + 4.6, 2.85, 1.1, aw, drop=.35, val=.16)
        for u_ in np.arange(-w + .1, w, 1.15): F.slab(u_ - .05, u_ + .05, 6.45, 7.35, .02, .12, "#33363a", back=True); sphere(F.M, u_, 7.43, .07, .09, hexcol("#33363a"), seg=7, rings=4)                  # 옥상 난간
        for yy in (6.75, 7.28): F.slab(-w, w, yy, yy + .05, .04, .1, "#33363a", back=True)
        for u_ in np.arange(-w + .25, w, .17): F.quad(u_ - .012, u_ + .012, 6.6, 7.28, .07, "#33363a")
        F.board(-w + 2.5, 2.4, 2.8, .5, ("전동 카트 타는 곳", "공원 앞 찻집", "벽화길 커피", "한옥 분식")[j], "#3a2c24", "#f3e3bd", "#a3846f", d=.1, depth=.05); F.done(); plain(F.side(1), 2, "#e9e4d8"); plain(F.side(3), 2, "#e9e4d8")

    # ───── 한중문화관과 이웃 (제물량로) ─────
    F = block([(51, 226), (82, 231), (86, 206), (55, 201)], 18.5, "#6d7476", parapet=.5, roof="#4b5055", cap="#3f7d63", name="한중문화관"); w = F.w / 2
    for E in (F, F.side(1), F.side(3)):
        v = E.w / 2; E.grid(.45, 1.1, "#555c5f", y1=18.5); nb = 7 if E is F else 5; us = np.linspace(-v + .5, v - .5, nb + 1)
        for q, u_ in enumerate(us): E.B.cyl((u_, .35), .42, .42, -1, 17.6, hexcol("#b3262e"), seg=14); E.M.cyl((u_, .35), .62, .55, -.3, .5, hexcol("#b9b2a3"), seg=14)
        for y in (3.6, 7.1, 10.6, 14.1): E.slab(-v, v, y, y + .55, 0, .16, "#5f9fa0"); [E.M.beam((-v + .5 + q * .5, y + (.12 if q % 2 else .4), .18), (-v + 1.0 + q * .5, y + (.4 if q % 2 else .12), .18), .05, .04, hexcol("#d8c48a")) for q in range(int(2 * v / .5) - 1)]
        for q in range(nb):
            a, b = us[q] + .75, us[q + 1] - .75
            if E is F and q in (2, 3, 4): continue
            for f in range(1, 5): y = f * 3.5 + 1.15; E.window(a + .25, b - .25, y, y + 1.55, "#e4e6dc", mull=2, glass=GLASS2); [E.M.tri((s_[0], y - .05, .13), (s_[1], y - .05, .13), (s_[0], y + .42, .13), hexcol("#7fb3ac")) for s_ in ((a + .25, a + .7), (b - .7, b - .25))]
        E.slab(-v - .2, v + .2, 17.5, 18.5, 0, .5, "#2f6a9c"); [E.slab(-v + .1 + q * .7, -v + .45 + q * .7, 17.1, 17.6, .1, .75, "#c9a23a" if q % 2 else "#3f7d63", bottom=True) for q in range(int(2 * v / .7))]
        if E is not F: E.done()
    c = us[2], us[5]; g0, g1 = us[2] + .9, us[5] - .9                                                # 가운데 커다란 반원 유리창
    R = (g1 - g0) / 2; mid = (g0 + g1) / 2; yb, yc = 5.6, 15.8 - R; F.quad(g0 - .5, g1 + .5, yb - .5, 16.4, .04, "#5d6467")
    n = 22
    for q in range(n):
        a0, a1 = math.pi * q / n, math.pi * (q + 1) / n; F.M.tri((mid, yc, .07), (mid + R * math.cos(a0), yc + R * math.sin(a0), .07), (mid + R * math.cos(a1), yc + R * math.sin(a1), .07), hexcol("#6f9db0") * (.75 + .25 * math.sin((a0 + a1) / 2)))
        F.M.beam((mid + (R + .16) * math.cos(a0), yc + (R + .16) * math.sin(a0), .14), (mid + (R + .16) * math.cos(a1), yc + (R + .16) * math.sin(a1), .14), .34, .2, hexcol("#e4e6dc"))
    F.grad(g0, g1, yb, yc, .07, hexcol("#2f4a55"), hexcol("#54808f")); [F.slab(g0 + (g1 - g0) * q / 8 - .05, g0 + (g1 - g0) * q / 8 + .05, yb, yc + math.sqrt(max(0, R * R - (R * (q / 4 - 1)) ** 2)), .07, .16, "#dfe2d8", bottom=False, top=False) for q in range(1, 8)]
    for y in np.arange(yb + 1.4, yc + R - .4, 1.4): h = R if y < yc else math.sqrt(max(0, R * R - (y - yc) ** 2)); F.slab(mid - h, mid + h, y - .05, y + .05, .07, .15, "#dfe2d8")
    F.slab(g0 - .4, g1 + .4, yb - .4, yb, 0, .35, "#e4e6dc"); F.shop(g0, g1, 3.0, "#8f2a24"); F.eave(g0 - 2.0, g1 + 2.0, 5.6, 4.2, TILE_G, TILE_G2, drop=1.3, rib=.36, curl=2.0, fascia=hexcol("#8f2a24"), under=hexcol("#2f6a9c"))   # 초록 기와 현관
    F.slab(g0 - 1.6, g1 + 1.6, 3.5, 4.15, 3.4, 3.8, "#3f7d63", back=True); F.pillars((g0 - 1.2, mid - 2.0, mid + 2.0, g1 + 1.2), 3.6, "#b3262e", r=.26, d=3.6); F.board(mid, 3.15, 5.4, .95, "한중문화관", "#1f3f6e", "#f0d070", "#c9a23a", d=3.95, s="韓中文化館")
    BP_ = np.array([(51, 226), (82, 231), (86, 206), (55, 201)], float); ring_roof(m, MD, BP_, F.y0 + 18.7, 2.5, 2.0, 2.6, TILE_G, TILE_G2, hexcol("#2f6a9c"), hexcol("#8f2a24")); c_ = BP_.mean(0); Q_ = c_ + (BP_ - c_) * .8
    for i in range(4): a, b = Q_[i], Q_[(i + 1) % 4]; m.quad((a[0], F.y0 + 18, a[1]), (b[0], F.y0 + 18, b[1]), (b[0], F.y0 + 21.9, b[1]), (a[0], F.y0 + 21.9, a[1]), hexcol("#8f2a24"))
    for s in (-1, 1):                                                                                  # 앞마당 금빛 용과 돌사자
        dragon(F.M, [(mid + s * (11.5 - t * 6.5), .75 + .55 * math.sin(t * 13) + t * .7, 5.2 + .5 * math.sin(t * 9)) for t in np.linspace(0, 1, 18)], .34, "#d9a520", horn="#a8741a"); F.slab(*sorted((mid + s * 4.6, mid + s * 12)), -.4, .5, 4.2, 6.2, "#8c8375", top=hexcol("#5d7a45"), body=True, back=True); q = F.at(mid + s * 3.4, 5.4); stone_lion(MD, q[0], F.y0, q[1], F.yaw - math.pi / 2)
    F.done(); c = np.array([68.5, 216.0]); hanok_roof(m, c[0], F.y0 + 21.9, c[1], 25.4, 20.6, yaw=-math.atan2(5, 31), rise=4.6, oh=1.5, tile=TILE_G, tile2=TILE_G2, under=hexcol("#2f6a9c"), curl=.25, ridge=hexcol("#2b5a46"), eave_c=hexcol("#27503e"))
    F = block([(97, 227), (111, 236), (123, 219), (108, 211)], 8.4, "#8f9495", parapet=.6, roof="#7d807f", name="화교역사관"); w = F.w / 2; F.grid(.3, .9, "#7a7f80")     # 회색 벽돌 + 붉은 벽돌 기둥
    for u_ in (-w + .7, -w + 5.8, w - .6): F.slab(u_ - .6, u_ + .6, -1, 9.6, 0, .7, "#a24a35", body=True)
    F.row(2, 4.9, 7.0, "#dfe2de", u0=-w + 1.6, u1=-w + 5.0); F.slab(-w + 6.8, w - 1.6, 4.6, 8.0, 0, .12, "#a9a39b"); [F.quad(-w + 7.0 + a * .42, -w + 7.2 + a * .42, 4.8 + b * .42, 5.0 + b * .42, .13, "#6a6560") for a in range(int((2 * w - 9) / .42)) for b in range(7)]
    F.shop(-w + 6.9, w - 1.7, 3.2, "#3b4146"); F.window(-w + 1.6, -w + 4.9, .9, 2.9, "#3b4146"); F.board(-w + 3.3, 3.4, 3.2, .8, "화교역사관", "#b3262a", "#f4e3b0", "#d9a741"); F.done(); plain(F.side(3), 2, "#dfe2de"); plain(F.side(1), 2, "#dfe2de")
    hold([(87.5, 205), (99, 212), (96, 232), (84, 231)])
    for b in G["D"]["buildings"]:
        P = np.array(b["pts"], float)
        if in_art(*P.mean(0)): warehouse(G, lots, P)
    hold([(88, 256), (99, 259), (97, 271), (86, 266)]); hold([(52, 236), (62, 236), (122, 245), (97, 280), (88, 272), (70, 260), (56, 252)])
    return lots.log


def warehouse(G, lots, P):
    """아트플랫폼 창고: 붉은 벽돌 벽, 화강석 띠와 창턱, 위가 둥근 높은 창, 밝은 함석 박공지붕."""
    m, H1 = G["m"], G["H1"]; A = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if A > 0 else P[::-1]; n = len(P); e = [np.hypot(*(P[(i + 1) % n] - P[i])) for i in range(n)]
    if n == 4 and e[0] + e[2] < e[1] + e[3]: P = np.roll(P, -1, 0); e = e[1:] + e[:1]
    P = P[::-1]; e = [np.hypot(*(P[(i + 1) % n] - P[i])) for i in range(n)]; y0 = max(H1(*p) for p in P); lo = min(H1(*p) for p in P) - 1.5; h = 6.4; brick, stone = hexcol("#a5553f"), hexcol("#c9c2b4"); lots.log.append(("창고", P)); G["mark_poly"](P); G["mark_poly"](P, G["BOCC"])
    for i in range(n): a, b = P[i], P[(i + 1) % n]; m.quad((a[0], lo, a[1]), (b[0], lo, b[1]), (b[0], y0 + h, b[1]), (a[0], y0 + h, a[1]), brick)
    c = P.mean(0); tin, tin2 = hexcol("#c3c6c2"), hexcol("#b3b7b4")
    if n == 4:
        k = 0 if e[0] >= e[1] else 1; Q = np.roll(P, -k, 0); rise = min(e[k + 1 & 3], 20) * .26; r0, r1 = (Q[3] + Q[0]) / 2, (Q[1] + Q[2]) / 2; u = (r1 - r0) / np.hypot(*(r1 - r0)); yr = y0 + h + rise
        for a, b, s0, s1 in ((Q[0], Q[1], r0, r1), (Q[2], Q[3], r1, r0)):                             # 지붕 두 면 (세로 이음)
            o = (a - s0) / np.hypot(*(a - s0)) * .6; dr = rise * .6 / np.hypot(*(a - s0)); uu = u if np.dot(b - a, u) > 0 else -u; a2, b2, s2, s3 = a + o - uu * .5, b + o + uu * .5, s0 - uu * .5, s1 + uu * .5; w = max(2, int(np.hypot(*(b2 - a2)) / 1.2))
            for j in range(w): f, g = j / w, (j + 1) / w; a3, b3, t3, u3 = a2 + (b2 - a2) * f, a2 + (b2 - a2) * g, s2 + (s3 - s2) * f, s2 + (s3 - s2) * g; m.quad((a3[0], y0 + h - dr + .1, a3[1]), (b3[0], y0 + h - dr + .1, b3[1]), (u3[0], yr + .1, u3[1]), (t3[0], yr + .1, t3[1]), tin if j % 2 else tin2)
        for a, b, r in ((Q[1], Q[2], r1), (Q[3], Q[0], r0)): m.tri((a[0], y0 + h, a[1]), (b[0], y0 + h, b[1]), (r[0], yr, r[1]), brick)
    else:
        for t in G["tri_poly"]([tuple(p) for p in P])[0]: m.tri(*[(P[j][0], y0 + h - .4, P[j][1]) for j in t], tin2)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; F = Front(G, a, b, y0, h); F = F if np.dot(F.n, F.c - c) > 0 else Front(G, b, a, y0, h); w = F.w / 2
        if F.w < 3: continue
        F.slab(-w, w, 3.2, 3.36, 0, .09, stone); F.slab(-w - .05, w + .05, h - .35, h, 0, .22, "#8f4634"); [F.slab(-w + q * .5, -w + .24 + q * .5, h - .6, h - .35, 0, .16, "#8f4634") for q in range(int(2 * w / .5))]
        nb = max(1, int(F.w / 3.6)); bw = F.w / nb; gy = lambda u: min(0.0, H1(*F.at(u, .4)) - y0); DOOR = ("#3f6f5c", "#8f2f28", "#2f5578", "#a0713a")
        for q in range(nb): u0, u1 = -w + q * bw, -w + (q + 1) * bw; g0, g1 = gy(u0), gy(u1); F.M.quad((u0, g0 - .6, .08), (u1, g1 - .6, .08), (u1, g1 + .28, .08), (u0, g0 + .28, .08), stone); F.M.quad((u0, g0 + .28, 0), (u0, g0 + .28, .08), (u1, g1 + .28, .08), (u1, g1 + .28, 0), stone)   # 낮은 화강석 굽도리: 땅을 따라가요
        for q in range(nb + 1): u = max(-w + .25, min(w - .25, -w + q * bw)); F.slab(u - .25, u + .25, gy(u) - .4, h - .35, 0, .16, "#9c4d39")
        for q in range(nb):
            u = -w + (q + .5) * bw; door = q == nb // 2 and F.w > 8; r = min(.75, bw * .27); y1 = 2.35 if door else 2.1
            yd = gy(u)
            if not door and (q * 7 + i * 3 + int(abs(F.c[0] + F.c[1]))) % 5 < 3:                         # 대부분은 빈 벽돌 벽, 가끔 둥근 환기창
                if (q + i) % 3 == 0: F.disc(u, 4.5, .05, .42, "#c9705a", 18); F.disc(u, 4.5, .07, .3, "#2c3a40", 18); F.slab(u - .3, u + .3, 4.48, 4.52, .07, .1, "#c9c2b4"); F.slab(u - .02, u + .02, 4.2, 4.8, .07, .1, "#c9c2b4")
                continue
            if door:                                                                                   # 위가 둥근 색칠 나무문: 벽돌 테, 두 짝, 쇠띠
                dc = hexcol(DOOR[int(abs(F.c[0] + F.c[1])) % 4]); hd = 2.15; R = r + .35; F.slab(u - R, u + R, yd, yd + hd, .02, .1, dc); F.slab(u - .02, u + .02, yd, yd + hd + R * .7, .1, .13, shade(dc, .3), sides=False)
                for s in (-1, 1): F.slab(u + s * R - .09, u + s * R + .09, yd, yd + hd, 0, .15, "#c9705a"); F.slab(u + s * .16 - .03, u + s * .16 + .03, yd + .9, yd + 1.25, .1, .17, "#2a2522"); [F.slab(*sorted((u + s * .1, u + s * (R - .1))), yd + v, yd + v + .07, .1, .12, shade(dc, .3), sides=False) for v in (.35, 1.75)]
                for j in range(9): t0, t1 = math.pi * j / 9, math.pi * (j + 1) / 9; g = [(u + k_ * math.cos(t) * R, yd + hd + k_ * math.sin(t) * R * .72) for k_, t in ((1, t0), (1, t1), (1.24, t0), (1.24, t1))]; F.M.tri((u, yd + hd, .1), (*g[0], .1), (*g[1], .1), dc); F.M.quad((*g[0], .14), (*g[2], .14), (*g[3], .14), (*g[1], .14), hexcol("#c9705a") if j % 2 else stone)
                F.slab(u - R - .2, u + R + .2, yd - .4, yd + .06, 0, .5, stone)
            else: F.window(u - r, u + r, .95, y1 + .25, "#e8e4da", mull=1, transom=1.8)
            F.window(u - r, u + r, 3.85, 5.0, "#e8e4da", mull=1, sill=True)
            for j in range(9):                                                                         # 둥근 아치 유리와 벽돌 테
                t0, t1 = math.pi * j / 9, math.pi * (j + 1) / 9; g = [(u + R * math.cos(t) * r, 5.0 + R * math.sin(t) * r * .75) for R, t in ((1, t0), (1, t1), (1.3, t0), (1.3, t1))]; F.M.tri((u, 5.0, .035), (*g[0], .035), (*g[1], .035), GLASS2); F.M.quad((*g[0], .07), (*g[2], .07), (*g[3], .07), (*g[1], .07), hexcol("#c9705a") if j % 2 else stone)
        if F.w > 14: u_ = -w + (nb // 2 + .5) * bw + (1.0 * bw if nb > 3 else 0); F.slab(u_ - 1.5, u_ + 1.5, 2.5, 2.98, .16, .22, "#2c2a28"); F.text(u_, 2.74, 2.9, .42, "인천아트플랫폼", .235, "#2c2a28", "#f1eee6")
        F.done()


def police(G, P, top):
    """하인천지구대: 패루 남쪽 모퉁이의 푸른 기와집. 짙은 벽돌 밑단, 단청 띠, 파란 경찰 간판."""
    c = P.mean(0); cols = [hexcol(v) for v in ("#2f7a6a", "#b3262a", "#2f5f9f", "#e3b62f")]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]; y0 = max(G["H1"](*(a + (b - a) * k)) for k in (.1, .5, .9)); F = Front(G, a, b, y0, top - y0); F = F if np.dot(F.n, F.c - c) > 0 else Front(G, b, a, y0, top - y0); w = F.w / 2; t = top - y0
        F.slab(-w, w, -1.5, 1.15, 0, .1, "#4d2f29"); F.slab(-w, w, 1.15, 1.25, 0, .15, "#b9b2a3"); F.slab(-w, w, t - .62, t + .3, 0, .2, "#2f7a6a"); n = int(2 * w / .42)
        for k in range(n): u = -w + (k + .5) * 2 * w / n; F.slab(u - .13, u + .13, t - .48, t - .1, .2, .24, cols[1 + k % 3]); F.disc(u, t + .1, .215, .09, cols[3 if k % 2 else 1], 10)
        F.slab(-w, w, 3.15, 3.4, 0, .12, "#b3262a"); d = G["nearest_road"](*F.at(0, 4))[0][0]
        if d < 9 and F.w > 5: F.shop(-1.2, 1.2, 2.3, "#e8e8e4", d=.12); F.slab(-1.7, 1.7, 2.45, 2.62, 0, 1.2, "#2c4f93"); F.board(0, 3.45, min(6.2, 2 * w - .8), .95, "하인천지구대", "#1f3f86", "#ffffff", "#e3b62f", d=.2); F.board(-w + 1.0, 1.5, 1.3, .7, "경찰", "#1f3f86", "#ffffff", d=.16); F.disc(w - 1.0, 2.1, .16, .42, "#e3b62f", 8, (.3, "#1f3f86"))
        F.done()


def in_art(x, z):
    """인천아트플랫폼 붉은 벽돌 창고들이 있는 곳."""
    return 128 < x < 245 and 238 < z < 335


def sage(M):
    """공자상: 긴 도포와 넓은 소매, 앞으로 모은 두 손, 가슴까지 내려온 수염. 앞 = +z, 바닥 = 0, 키 3.1 m."""
    g = [hexcol(c) for c in ("#e0ddd4", "#d3cfc5", "#c7c3b8", "#ebe8e0")]; n = 40; ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    def ring(y, rx, rz, cz=0.0, pl=0.0, k=11, tw=0.0): f = 1 + pl * np.cos(k * ph + tw) * np.maximum(0, .35 + .65 * np.sin(ph)); return np.c_[rx * np.cos(ph) * f, np.full(n, y), cz + rz * np.sin(ph) * f]
    body = [ring(0, .62, .46, 0, .05), ring(.1, .64, .47, 0, .06), ring(.55, .60, .43, .01, .055, tw=.2), ring(1.05, .56, .40, .02, .045, tw=.35), ring(1.5, .54, .39, .02, .03, tw=.5), ring(1.9, .52, .37, .02, .015), ring(2.2, .5, .34, .0), ring(2.42, .40, .29, -.02), ring(2.52, .24, .2, -.02), ring(2.6, .15, .15, 0)]
    loft(M, body, lambda a, j: g[(j * 7 + a * 3) % 2 + (1 if math.sin(j * 2 * math.pi * 11 / n) < -.2 and a < 5 else 0)])
    for s in (-1, 1):
        tube(M, [(s * .40, 2.33, 0), (s * .62, 2.02, .06), (s * .60, 1.72, .24), (s * .28, 1.66, .46), (s * .07, 1.74, .52)], [.17, .24, .27, .22, .13], g[0], n=12, cols=[g[0], g[1], g[0], g[3]])                  # 팔과 소매
        loft(M, [np.array([(s * (.05 + .62 * u), 1.74 - .62 * v * (1 - .25 * math.cos(u * 5)), .50 - .26 * u + .035 * math.sin(u * 22 + v)) for u in np.linspace(0, 1, 13)]) for v in np.linspace(0, 1, 6)], lambda a, j: g[(j % 3 == 0) + (a % 2)], closed=False)   # 늘어진 소맷자락
        loft(M, [np.array([(s * (.05 + .62 * u), 1.74 - .62 * v * (1 - .25 * math.cos(u * 5)), .44 - .26 * u + .035 * math.sin(u * 22 + v)) for u in np.linspace(1, 0, 13)]) for v in np.linspace(0, 1, 6)], lambda a, j: g[2], closed=False)
        ellipsoid(M, (s * .05, 1.86, .57), (.07, .15, .06), math.pi / 2, g[3], n=8, k=6)                  # 모은 두 손
        tube(M, [(s * .36, 2.40, .1), (s * .2, 2.1, .33), (0, 1.86, .42)], [.035, .04, .035], g[3], n=6)             # 옷깃
        for k in range(3): tube(M, [(s * (.12 + .13 * k), 1.35, .37 - .05 * k), (s * (.15 + .14 * k), .7, .44 - .05 * k), (s * (.17 + .15 * k), .06, .47 - .06 * k)], [.02, .032, .04], g[k % 2], n=6)   # 치맛주름
        ellipsoid(M, (s * .172, 2.83, -.01), (.05, .09, .03), math.pi / 2, g[1], n=7, k=5); tube(M, [(s * .025, 2.90, .165), (s * .075, 2.915, .165), (s * .13, 2.885, .13)], [.016, .02, .01], g[2], n=5); ellipsoid(M, (s * .07, 2.865, .15), (.035, .018, .02), 0, g[2], n=7, k=5)
        tube(M, [(0, 2.755, .18), (s * .06, 2.73, .18), (s * .11, 2.6, .17), (s * .12, 2.44, .2)], [.02, .026, .02, .008], g[3], n=5)                      # 콧수염
    for k in range(-1, 2): M.box((k * .02, 1.28 if not k else 1.2, .44), (.11, .5, .03), g[3 if k else 1])                                                   # 허리띠 자락
    loft(M, [np.c_[.168 * a * np.cos(ph), np.full(n, y), .01 + .175 * a * np.sin(ph)] for y, a in ((2.58, .55), (2.65, .82), (2.74, .97), (2.84, 1.03), (2.93, 1.0), (3.01, .86), (3.07, .6), (3.10, .2))], lambda a, j: g[0])
    tube(M, [(0, 2.89, .165), (0, 2.82, .2), (0, 2.785, .205)], [.018, .027, .03], g[3], n=7)                                                              # 코
    loft(M, [np.c_[w * np.cos(ph), np.full(n, y), z + d * np.sin(ph) * (1 + .12 * np.cos(7 * ph))] for y, w, d, z in ((2.71, .11, .06, .12), (2.6, .15, .07, .14), (2.42, .13, .06, .22), (2.22, .09, .045, .31), (2.04, .02, .015, .38))], lambda a, j: g[3 - j % 2 * 2])     # 긴 수염
    loft(M, [np.c_[r * np.cos(ph), np.full(n, y), -.03 + r * np.sin(ph)] for y, r in ((3.0, .165), (3.07, .15), (3.1, .1), (3.14, .105), (3.2, .1), (3.24, .04))], lambda a, j: g[2])           # 상투와 머리 두건


def dragon_gate(G, c, yaw, w=8.6):
    """仁華門: 금빛 용이 감은 두 기둥, 초록·금 받침, 청록 들보와 붉은 글씨."""
    L, K = Mesh(), Mesh(); gold, gd, teal = hexcol("#d8ac2c"), hexcol("#a67c1a"), hexcol("#4f9a92")
    for s in (-1, 1):
        x = s * w / 2; K.box((x, -.4, 0), (1.9, .75, 1.9), hexcol("#4f9a92")); L.box((x, .35, 0), (2.05, .14, 2.05), gold); K.box((x, .49, 0), (1.6, .7, 1.6), hexcol("#3f7f78")); L.box((x, 1.19, 0), (1.85, .16, 1.85), gold)
        for a in range(4):
            q = a * math.pi / 2
            for k in range(5): u = -.62 + k * .31; L.box((x + math.cos(q) * .83 + math.sin(q) * u, .62, math.sin(q) * .83 - math.cos(q) * u), (.2, .42, .05), gold, yaw=math.pi / 2 - q)
        K.cyl((x, 0), .46, .42, 1.35, 6.6, gd, seg=18)
        for k in range(84): a = k * 2.4; y = 1.5 + k * .059; sphere(L, x + .45 * math.cos(a), y, .45 * math.sin(a), .1 + .035 * (k % 3), gold if k % 2 else tint(gold, .25), seg=7, rings=4, sy=.6)      # 구름 돋을새김
        dragon(L, [(x + .56 * math.cos(t * 15), 1.5 + 4.6 * t, .56 * math.sin(t * 15)) for t in np.linspace(0, 1, 44)] + [(x + s * .5, 6.35, .3), (x + s * 1.1, 6.5, .45)], .17, "#e0b638", horn="#b98a1e")
        L.cyl((x, 0), .7, .7, 6.6, 6.8, gold, seg=18); dragon(L, [(x, 6.9, 0), (x + .25, 7.2, .2), (x, 7.55, .1), (x - .2, 7.9, 0), (x, 8.3, .15)], .17, "#e0b638", horn="#b98a1e")
    for y0, y1, d, col in ((5.0, 6.55, .5, teal), (4.75, 5.0, .62, gold), (6.55, 6.75, .62, gold)): (K if col is teal else L).box((0, y0, 0), (w - .7, y1 - y0, d), col)
    for z in (-1, 1):
        for s in (-1, 1):
            for k in range(5): x = s * (2.15 + k * .42); L.box((x, 5.25 + .45 * (k % 2), z * .27), (.3, .34, .05), gold if k % 2 else hexcol("#2f6f6a")); sphere(L, x, 5.95 - .45 * (k % 2), z * .27, .1, gold, seg=7, rings=4)
            L.beam((s * 1.95, 5.15, z * .28), (s * 1.95, 6.4, z * .28), .09, .06, gold)
    path = [(-(w / 2 - 1) + (w - 2) * t, 7.0 + .28 * math.sin(t * 15), 0) for t in np.linspace(0, .46, 20)]; dragon(L, path, .19, "#e0b638", horn="#b98a1e"); dragon(L, [(-x, y, z) for x, y, z in path], .19, "#e0b638", horn="#b98a1e"); sphere(L, 0, 7.35, 0, .3, hexcol("#f0cf5c"), seg=12, rings=8)
    y = G["H1"](*c); place(G["m"], K, c[0], y, c[1], yaw); place(G["MD"], L, c[0], y, c[1], yaw)
    for q in (0, math.pi): a = yaw + q; G["SIGNS"].append(dict(at=[c[0] + .27 * math.sin(a), y + 5.78, c[1] + .27 * math.cos(a)], yaw=a, w=3.7, h=1.2, t="仁華門", bg="#7fb3b4", fg="#b3262e", edge="#d8ac2c", brush=True, atlas=True))


def photo_zone(G, c, yaw):
    """차이나타운 포토존: 검은 기와 담, 달걀 모양 노란 의자, 젓가락을 꽂은 커다란 짜장면 그릇."""
    L, K = Mesh(), Mesh(); wood = hexcol("#3b2f2c"); K.box((0, -.3, .55), (10.4, .62, 2.6), hexcol("#5b4038"), top=hexcol("#6d4e43")); K.box((0, .3, 0), (9.4, 2.5, .22), wood)
    for y in np.arange(.45, 2.75, .17): G["slab"](L, -4.7, 4.7, y, y + .03, .11, .13, hexcol("#2a211f"))
    for s in (-1, 1): K.cyl((s * 4.9, 0), .26, .26, .3, 3.2, hexcol("#b3262e"), seg=14); [sphere(L, s * 4.9 + .22 * math.sin(a), .6 + a * .33, .22 * math.cos(a), .08, hexcol("#f0d9c0"), seg=6, rings=3) for a in np.arange(0, 7.4, .7)]
    L.box((0, 2.85, .0), (9.9, .22, .4), hexcol("#8f2a24"))
    for z in (-1, 1):
        T = Mesh(); G["tile_eave"](T, -5.4, 5.4, 3.75, 3.3, 0, .95, TILE_K, TILE_K2, hexcol("#2c2f34"), hexcol("#8f2a24"), rib=.28, ends=False, curl=.8); place(L, T, 0, 0, 0, 0 if z > 0 else math.pi)
    L.box((0, 3.72, 0), (10.6, .3, .34), hexcol("#2c2f34")); wh, yl = hexcol("#f4f2ec"), hexcol("#f2b51d")                      # 달걀 의자: 흰 껍데기 안에 노란 속
    n = 26; ph = np.linspace(0, 2 * math.pi, n, endpoint=False); eg = lambda r, z: np.array([(-2.9 + r * 1.12 * math.cos(a) * (1 - .13 * math.sin(a)), 1.55 + r * 1.28 * math.sin(a), z) for a in ph])
    loft(L, [eg(.55, .35), eg(.93, .55), eg(1.0, .85), eg(1.0, 1.3), eg(.9, 1.42), eg(.8, 1.36)], lambda a, j: wh); loft(L, [eg(.8, 1.36), eg(.78, .75), eg(.45, .5), eg(.02, .48)], lambda a, j: yl if a else shade(yl, .08)); K.box((-2.9, .3, 1.0), (1.5, .52, .8), yl)
    D = lambda r, z, col, k=36: G["disc"](L, (2.75, 1.85, z), (0, 0, 1), r, hexcol(col), k); K.cyl((2.75, .95), .05, .05, .3, .4, wood)                     # 그릇(세워 놓은 원판) : 흰 테, 붉은 무늬 띠, 검은 짜장, 하얀 면, 달걀, 완두콩
    b = np.linspace(0, 2 * math.pi, 40, endpoint=False); Rg = lambda r, z: np.array([(2.75 + r * math.cos(a), max(.32, 1.85 + r * math.sin(a)), z) for a in b]); loft(L, [Rg(1.5, .35), Rg(1.86, .8), Rg(1.9, 1.0), Rg(1.74, 1.06)], lambda a, j: wh)
    for r, z, col in ((1.78, 1.02, "#f4f2ec"), (1.66, 1.04, "#b3262e"), (1.4, 1.06, "#f4f2ec"), (1.22, 1.08, "#efe9da")): D(r, z, col)
    for a in np.linspace(0, 2 * math.pi, 18, endpoint=False): q = np.array([2.75 + 1.53 * math.cos(a), 1.85 + 1.53 * math.sin(a), 1.06]); L.beam(q + [-.07, 0, 0], q + [.07, 0, 0], .05, .02, hexcol("#f3d27a")); L.beam(q + [0, -.07, 0], q + [0, .07, 0], .05, .02, hexcol("#f3d27a"))
    rr = np.random.default_rng(5)
    for k in range(26): a = k * .2417 * math.pi; r = .72 + .34 * rr.random(); tube(L, [(2.75 + r * math.cos(a + t * .9), 1.85 + r * math.sin(a + t * .9) * .95, 1.12 + .05 * math.sin(t * 6)) for t in np.linspace(0, 1, 6)], [.055] * 6, hexcol("#f6efd9"), n=6)
    ellipsoid(L, (2.75, 1.8, 1.1), (.17, .68, .76), math.pi / 2, hexcol("#2a1912"), n=22, k=9)          # 짜장: 면 위에 윤기 나는 납작한 소스 한 덩이 (검은 구슬 더미가 아니라)
    for k in range(9): a, r = k * 2.4, .18 + .05 * k; sphere(L, 2.75 + r * math.cos(a), 1.8 + r * .9 * math.sin(a), 1.24 - .012 * k, .075 + .01 * (k % 3), hexcol(("#4a2c1c", "#5b3a22", "#3b2316")[k % 3]), seg=7, rings=4, sy=.7)   # 고기·양파 건더기
    ellipsoid(L, (2.9, 2.15, 1.32), (.1, .27, .24), math.pi / 2, wh, n=12, k=7); sphere(L, 2.9, 2.15, 1.42, .14, yl, seg=10, rings=6)
    for k in range(7): sphere(L, 2.45 + .12 * math.cos(k * 2), 1.5 + .13 * math.sin(k * 2.3), 1.32, .055, hexcol("#6fa83a"), seg=6, rings=4)
    for s in (0, .28): L.beam((2.95 + s, 2.2, 1.3), (4.25 + s, 4.15 - s * .3, 1.15), .085, .085, hexcol("#b9854a"))
    y = G["H1"](*c); place(G["m"], K, c[0], y, c[1], yaw); place(G["MD"], L, c[0], y, c[1], yaw); co, si = math.cos(yaw), math.sin(yaw); at = lambda u, h, d: [c[0] + u * co + d * si, y + h, c[1] - u * si + d * co]
    G["SIGNS"] += [dict(at=at(-.35, 2.15, .16), yaw=yaw, w=2.7, h=.85, t="차이나타운", bg="#3b2f2c", fg="#e0453a", edge="#3b2f2c", atlas=True, brush=True), dict(at=at(-.35, 1.55, .16), yaw=yaw, w=2.0, h=.3, t="Incheon CHINA TOWN", bg="#3b2f2c", fg="#f4f2ec", edge="#3b2f2c", atlas=True)]
    for u in (-1.3, .6): q = at(u, 0, .55); red_lantern(G["MD"], q[0], y + 2.85, q[2], r=.2)


def golf_cart(M, col="#2e6b4a"):
    """공원 오르는 전동 카트 (지붕 있는 6인승). 앞 = +x."""
    c, k, w = hexcol(col), hexcol("#1d1f22"), hexcol("#e9e6dc")
    M.box((0, .32, 0), (3.1, .16, 1.15), k); M.box((1.25, .45, 0), (.65, .5, 1.1), c); M.box((1.42, .9, 0), (.32, .1, 1.0), tint(c, .2)); M.quad((1.2, .95, -.52), (1.2, .95, .52), (1.02, 1.85, .52), (1.02, 1.85, -.52), hexcol("#9db6bd")); M.quad((1.2, .95, .52), (1.2, .95, -.52), (1.02, 1.85, -.52), (1.02, 1.85, .52), hexcol("#9db6bd"))
    for x in (.45, -.35, -1.15): M.box((x, .48, 0), (.5, .3, 1.05), hexcol("#c9b79a")); M.box((x - .26, .72, 0), (.1, .48, 1.05), hexcol("#b8a488"))
    for x in (1.08, -1.45):
        for z in (-.52, .52): M.beam((x, .5, z), (x * .96, 1.92, z), .05, .05, w)
        for z in (-.5, .5): M.beam((x if x > 0 else -.95, .24, z - .07), (x if x > 0 else -.95, .24, z + .07), .05, .05, k); lathe_wheel(M, (x if x > 0 else -.95), .24, z)
    M.box((-.15, 1.92, 0), (2.95, .09, 1.3), w); [sphere(M, 1.6, .72, z, .09, hexcol("#fbf3d0"), seg=8, rings=5) for z in (-.35, .35)]


def lathe_wheel(M, x, y, z, r=.24):
    a = np.linspace(0, 2 * np.pi, 17)
    for s in (-1, 1):
        for p, q in zip(a, a[1:]): t = [(x, y, z + s * .08), (x + r * math.cos(p), y + r * math.sin(p), z + s * .08), (x + r * math.cos(q), y + r * math.sin(q), z + s * .08)]; M.tri(*(t if s > 0 else t[::-1]), hexcol("#232528")); t = [(v[0] if i == 0 else x + (v[0] - x) * .55, v[1] if i == 0 else y + (v[1] - y) * .55, z + s * .085) for i, v in enumerate(t)]; M.tri(*(t if s > 0 else t[::-1]), hexcol("#c9ccca"))
    for p, q in zip(a, a[1:]): M.quad((x + r * math.cos(p), y + r * math.sin(p), z + .08), (x + r * math.cos(p), y + r * math.sin(p), z - .08), (x + r * math.cos(q), y + r * math.sin(q), z - .08), (x + r * math.cos(q), y + r * math.sin(q), z + .08), hexcol("#232528"))


def west_friend(M, pig=False):
    """선린문 계단 아래의 원숭이·돼지 친구 인형 (서유기). 앞 = +z, 키 1.8 m."""
    skin, robe, trim_ = (hexcol("#f2c4ad"), hexcol("#2f6f9f"), hexcol("#f0c542")) if pig else (hexcol("#c98a52"), hexcol("#e0a52c"), hexcol("#c22a25")); face = hexcol("#f6d9c6")
    M.cyl((0, 0), .62, .62, 0, .16, hexcol("#8c8375"), seg=20); lathe(M, 0, 0, [(.34, .16), (.44, .3), (.46 if pig else .36, .72), (.38 if pig else .3, 1.02), (.2, 1.16)], robe, seg=18)
    M.cyl((0, 0), .47 if pig else .37, .46 if pig else .36, .66, .76, trim_, seg=18); ellipsoid(M, (0, 1.45, 0), (.31, .34, .34), math.pi / 2, skin, n=16, k=10); ellipsoid(M, (0, 1.4, .17), (.17, .23, .24), math.pi / 2, face, n=14, k=8)
    for s in (-1, 1):
        tube(M, [(s * .28, 1.02, .02), (s * .46, .86, .16), (s * .26, .78, .38)], [.11, .12, .08], robe, n=9); sphere(M, s * .22, .78, .41, .09, skin, seg=9, rings=6); sphere(M, s * .13, 1.5, .31, .06, hexcol("#fbfaf5"), seg=9, rings=6); sphere(M, s * .13, 1.5, .355, .032, hexcol("#1d1a18"), seg=7, rings=5); ellipsoid(M, (s * .17, .2, .14), (.2, .1, .13), math.pi / 2, hexcol("#33302e"), n=9, k=6)
        if pig: tube(M, [(s * .22, 1.68, 0), (s * .38, 1.78, .06), (s * .42, 1.6, .16)], [.13, .11, .03], skin, n=8)
        else: ellipsoid(M, (s * .36, 1.46, 0), (.05, .13, .1), math.pi / 2, face, n=9, k=6)
    if pig: M.beam((0, 1.4, .33), (0, 1.4, .45), .19, .14, hexcol("#eba58c")); [sphere(M, s * .045, 1.4, .455, .025, hexcol("#8a4a3a"), seg=6, rings=4) for s in (-1, 1)]
    else: M.cyl((0, 0), .325, .315, 1.62, 1.7, hexcol("#f0c542"), seg=18); tube(M, [(0, 1.74, .18), (0, 1.95, .05)], [.05, .01], hexcol("#c22a25"), n=6); M.beam((.42, .1, .42), (.42, 1.9, .34), .06, .06, hexcol("#c22a25"))
    M.box((0, 1.28, .395), (.13, .02, .02), hexcol("#8f3a2a"))


def finish(G):
    """길·나무까지 그려진 뒤에: 광장 포장, 조각, 나무, 길바닥 글씨."""
    H1, m, MD, SIGNS, plant, bush = (G[k] for k in ("H1", "m", "MD", "SIGNS", "plant", "bush")); rr = np.random.default_rng(77)
    at, N, So, X = G["SAM_ROAD"]; lift = G["LAYER"]["asph"] + .03; yel, wht = hexcol("#e2b02a"), hexcol("#e9e6dc")
    def ribbon(M, f, x0, x1, o0, o1, col, up, step=2.0):
        n = max(1, int(abs(X(x1) - X(x0)) / step)); ss = np.linspace(X(x0), X(x1), n + 1)
        for a, b in zip(ss, ss[1:]): q = [f(a, o0), f(b, o0), f(b, o1), f(a, o1)]; q = q if (q[1] - q[0])[0] * (q[2] - q[0])[1] < (q[1] - q[0])[1] * (q[2] - q[0])[0] else q[::-1]; M.quad(*[(p[0], H1(*p) + up, p[1]) for p in q], col)
    for f in (N, So):
        for o in (2.62, 2.80): ribbon(MD, f, 84, 250, o, o + .09, yel, lift + .012)
    for x0, x1 in ((151, 154), (164.5, 166.5), (178, 181), (194.5, 198.5), (207, 209.5)): ribbon(MD, N, x0, x1, -2.5, 2.5, hexcol("#9a4a40"), lift + .006)                                    # 군데군데 붉은 미끄럼 방지 칠
    for x, word, f, col_ in ((158.5, "주정차금지", N, "#e2b02a"), (186.0, "주정차금지", N, "#e2b02a"), (222.0, "주정차금지", N, "#e2b02a"), (176.0, "천천히", So, "#efece2"), (236.0, "천천히", So, "#efece2")):   # 길바닥 글씨: 한 글자씩 길 방향으로
        for j, ch in enumerate(word):
            xx = x + (j if f is N else -j) * 1.9; t = at(X(xx) + .5) - at(X(xx) - .5); t = t if (t[0] > 0) == (f is N) else -t; q = f(X(xx), 1.25); G["road_mark"](float(q[0]), float(q[1]), math.atan2(t[0], -t[1]), 1.5, 1.7, ch, lift + .02, col_)
    for x in (v for v in np.arange(172, 232, 3.1) if not 199 < v < 215):                                                                # 주황 시선 유도봉
        q = So(X(x), 2.95); y = H1(*q) + lift; MD.cyl((q[0], q[1]), .13, .1, y, y + .06, hexcol("#33302e"), seg=10); MD.cyl((q[0], q[1]), .045, .04, y + .06, y + .78, hexcol("#e8552a"), seg=8); [MD.cyl((q[0], q[1]), .05, .05, y + v, y + v + .08, wht, seg=8) for v in (.45, .62)]
    for F, kind in G["SAM_WALL"]:                                                                     # 담 위로 넘친 덩굴
        for u in np.arange(-F.w / 2 + .4, F.w / 2, 1.0):
            if math.sin(u * 3.1 + F.c[0]) > (-.7 if kind in ("title", "three") else .1): q = F.at(u, -.2 + .25 * rr.random()); bush("shrub", q[0], q[1], F.y0 + 4.5 + rr.random() * .5, .55 + .25 * rr.random(), .8)
        for u in (-F.w / 4, F.w / 4): q = F.at(u, -4.0 - rr.random()); plant("zelkova", q[0], q[1], F.y0 + 5.6, 4.6)
    for x in np.arange(201, 213, 2.4): q = N(X(x), 5.6 + rr.random() * 2); plant("plane" if int(x) % 2 else "zelkova", q[0], q[1], H1(*q) - .2, 7.5)

    yd, q1, q2, y = G["UISEON_YARD"]; G["fill_poly"](yd, .05, hexcol("#c3bcae"), hexcol("#b5ae9f"), step=1.4); plant("pine", q1[0], q1[1], H1(*q1), 5.6)                # 의선당 안마당: 소나무와 작은 돌탑
    for k in range(5): w_ = 1.15 - .17 * k; h_ = H1(*q2) + .05 + k * .62; m.box((q2[0], h_, q2[1]), (w_ * .62, .46, w_ * .62), hexcol("#c4bfb3"), yaw=.3); m.box((q2[0], h_ + .44, q2[1]), (w_, .18, w_), hexcol("#aaa498"), yaw=.3)
    # 초한지 담 뒤의 숲, 길가 화분·간판·전동 카트
    W_ = np.array(G["CHU_WOOD"], float)
    for x in np.arange(198, 250, 5.2):
        for z in np.arange(-122, -50, 5.6):
            q = np.array([x, z]) + rr.uniform(-1.6, 1.6, 2)
            if not G["pip"](np.array([q[0]]), np.array([q[1]]), W_)[0] or G["BOCC"][int(q[1] - G["OZ0"]), int(q[0] - G["OX0"])] or G["nearest_road"](np.array([q[0]]), np.array([q[1]]))[0][0] < 6.5: continue
            plant(("zelkova", "pine", "maple", "zelkova", "plane")[int(rr.integers(5))], q[0], q[1], H1(*q) - .2, 8 + 3 * rr.random())
    Wh = G["CHU_SIDE"]; cart = Mesh(); golf_cart(cart); cart2 = Mesh(); golf_cart(cart2, "#7a2c25")
    for k, z in enumerate((-49.5, -54.0, -62.5, -67.5, -75.5, -87.0)):
        q = Wh(z, 3.75); y = H1(*q) + .1; bush("shrub", q[0], q[1], y, .5, 1.1); board = Mesh()
        for s in (-1, 1): board.beam((0, 0, s * .26), (0, 1.15, s * .03), .62, .04, hexcol("#8a5a34")); board.quad((-.25, .2, .245) if s > 0 else (.25, .2, -.245), (.25, .2, .245) if s > 0 else (-.25, .2, -.245), (.25, 1.0, .07) if s > 0 else (-.25, 1.0, -.07), (-.25, 1.0, .07) if s > 0 else (.25, 1.0, -.07), hexcol("#26302b"))
        if k % 2: p = Wh(z - 1.5, 3.2); place(MD, board, p[0], H1(*p) + .12, p[1], k)
    for k, z in enumerate((-72.0, -79.0)):
        a, b = Wh(z, 2.25), Wh(z - 1, 2.25); place(m, cart if k else cart2, a[0], H1(*a) + .12, a[1], -math.atan2(b[1] - a[1], b[0] - a[0]))

    # 한중문화관 앞 광장
    poly = np.array([(57, 239), (62, 237.6), (80, 240.4), (100, 243.4), (119.5, 246.8), (98, 277), (88, 270), (72, 258.5), (61, 251)]); G["fill_poly"](poly, .16, hexcol("#cfcabf"), hexcol("#c3beb2"), step=2.4)
    for a, b in zip(poly, np.roll(poly, -1, 0)): m.beam((a[0], H1(*a) + .1, a[1]), (b[0], H1(*b) + .1, b[1]), .25, .22, hexcol("#b5b0a5"))
    dragon_gate(G, np.array([79.5, 259.5]), -math.atan2(.571, .821)); photo_zone(G, np.array([90.0, 246.5]), -.17)
    y = H1(94, 264); pavilion(m, 95.5, y + .35, 262.5, math.atan2(.821, .571) - .0, 11.0, 5.0, nL=4, nD=1, col_h=3.0, rail=True, roof_kw=dict(rise=2.6, oh=1.1, tile=TILE_K, tile2=TILE_K2, curl=.35), base=hexcol("#b9b2a3"))
    q = np.array([104.5, 249.5]); y = H1(*q); m.box((q[0], y, q[1]), (1.5, 1.2, 1.5), hexcol("#c9c4b8"), yaw=.3); s = Mesh(); sage(s); place(MD, s, q[0], y + 1.2, q[1], -.6)
    a = math.atan2(.571, .821); L = Mesh(); blue = hexcol("#2c62a8")                                  # 전광판
    for s in (-1, 1): L.box((s * 4.3, -.4, 0), (.75, 11.4, .75), blue); L.box((s * 4.3, 11.0, 0), (1.0, .35, 1.0), hexcol("#8f2a24")); sphere(L, s * 4.3, 11.55, 0, .35, hexcol("#d8ac2c"), seg=10, rings=7)
    L.box((0, 4.6, 0), (7.9, 5.3, .7), hexcol("#15181c")); L.box((0, 9.9, 0), (8.6, .55, .85), hexcol("#3f7d63")); L.box((0, 3.9, 0), (8.6, .7, .85), blue)
    for k in range(9): [L.box((-3.6 + k * .9, 4.05, z * .44), (.55, .4, .04), hexcol(("#f2c230", "#c22a25", "#3f9a6b")[k % 3])) for z in (-1, 1)]
    q = np.array([58.5, 244.5]); y = H1(*q); place(m, L, q[0], y, q[1], -a + math.pi / 2 + .35)
    b = Mesh(); b.box((0, -.4, 0), (5.6, 2.9, .35), hexcol("#f1eee6")); b.box((0, .35, .19), (4.9, 1.95, .04), hexcol("#a51f3a")); b.box((-.5, .5, .22), (3.6, 1.35, .03), hexcol("#e9e3d0"))               # 노란 기와를 인 안내판 담
    for k in range(40): b.box((float(rr.uniform(-2.2, 1.2)), float(rr.uniform(.55, 1.7)), .24), (float(rr.uniform(.08, .3)), float(rr.uniform(.05, .16)), .02), hexcol(("#c9705c", "#8fb0c6", "#d9b36a", "#a8bb8c")[k % 4]))
    for z in (0, math.pi): T = Mesh(); G["tile_eave"](T, -2.95, 2.95, 2.95, 2.65, 0, .55, TILE_Y, TILE_Y2, hexcol("#c9951f"), hexcol("#b3262a"), rib=.26, ends=False, curl=.7); place(b, T, 0, 0, 0, z)
    q = np.array([114.0, 248.6]); place(m, b, q[0], H1(*q) + .1, q[1], math.pi - .17 + math.pi)
    for x, z in ((66, 245), (70, 252.5), (101, 270), (108, 261)): plant("pine" if x < 80 else "zelkova", x, z, H1(x, z), 6.5); m.cyl((x, z), .9, .9, H1(x, z), H1(x, z) + .4, hexcol("#b9b2a3"), seg=16)
    # 인천아트플랫폼 골목의 은행나무
    for r in G["ROADS"]:
        if r["name"] != "신포로15번길": continue
        P = r["P"]; T, Nn = G["normals"](P)
        bo = lambda q: bool(G["BOCC"][int(q[1] - G["OZ0"]), int(q[0] - G["OX0"])]); sgn = 1 if P[-1][0] > P[0][0] else -1
        for i in range(2, len(P) - 1, 5):                                                             # 사진 014: 왼쪽 건물 앞에 한 줄, 가운데는 넓게 비어 있어요
            o_ = next((o for o in np.arange(7.5, 3.2, -.4) if not any(bo(P[i] - Nn[i] * sgn * v) for v in np.arange(0, o + 2.3, .5))), None)
            if o_ is None: continue
            q = P[i] - Nn[i] * sgn * o_
            if in_art(*q): plant("ginkgo", q[0], q[1], H1(*q), 5.4); m.box((q[0], H1(*q) - .1, q[1]), (1.5, .24, 1.5), hexcol("#8b857a"))

    # 황제의 계단 아래 광장의 용 모자이크
    c = np.array([149.2, -28.0]); e = 2.9; SIGNS.append(dict(art="big", uv=uv("big", "mosaic"), at=[149.2, H1(*c), -28.0], yaw=0, w=5.8, h=5.8, road=[[round(float(p[0]), 3), round(H1(*p) + G["LAYER"]["sett"] + .15, 3), round(float(p[1]), 3)] for p in (c + (-e, e), c + (e, e), c + (e, -e), c + (-e, -e))]))
    for a, b in (((-e, -e), (e, -e)), ((e, -e), (e, e)), ((e, e), (-e, e)), ((-e, e), (-e, -e))): a, b = c + a, c + b; m.beam((a[0], H1(*a) + .14, a[1]), (b[0], H1(*b) + .14, b[1]), .16, .24, hexcol("#33353a"))
    # 초한지 담 앞을 따라 끊김 없이 이어지는 노란 두 줄
    S_, T_ = np.array([217.38, -42.23]), np.array([190.1, -108.72]); d_ = (T_ - S_) / np.linalg.norm(T_ - S_); n_ = np.array([d_[1], -d_[0]]); L_ = np.arange(.2, 69.5, 2.0)
    for o in (-1.66, -1.46):
        for u, v in zip(L_, L_[1:]): q = [S_ + d_ * u + n_ * o, S_ + d_ * v + n_ * o, S_ + d_ * v + n_ * (o + .1), S_ + d_ * u + n_ * (o + .1)]; MD.quad(*[(p[0], H1(*p) + .145, p[1]) for p in q], yel)
    # 선린문 계단 아래의 서유기 친구와 안내판
    for pig, (x, z) in ((False, (207.6, -33.0)), (True, (205.6, -33.2))): L = Mesh(); west_friend(L, pig); y = H1(x, z); place(MD, L, x, y, z, -math.pi / 2); m.cyl((x, z), .24, .2, y, y + 1.0, hexcol("#8c8375"), seg=8, cap=False)


def confucius(G, c, d, y):
    """공자상과 받침. c = 가운데, d = 계단을 오르는 방향, y = 마당 높이."""
    m, MD = G["m"], G["MD"]; yaw = math.atan2(-d[0], -d[1]); gr = hexcol("#c4c1b9"); K, L = Mesh(), Mesh()
    K.box((0, -.3, 0), (3.5, .62, 3.5), gr, top=hexcol("#d0cdc5")); K.box((0, .32, 0), (2.7, .3, 2.7), hexcol("#b4b1a9"), top=hexcol("#c9c6be"))
    blk = hexcol("#26292c"); n = 4; R = lambda r, y_: [np.array(p) for p in ((-r, y_, r), (r, y_, r), (r, y_, -r), (-r, y_, -r))]; a, b = R(1.02, .62), R(.86, 2.5)
    for i in range(4): K.quad(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i], blk)
    for i in range(4):                                                                                # 3×3 검은 돌판의 줄눈
        p, q, r_, s = a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]; o = np.cross(q - p, s - p); o = o / np.linalg.norm(o) * .012
        for k in (1, 2): L.beam(p + (q - p) * k / 3 + o, s + (r_ - s) * k / 3 + o, .016, .016, hexcol("#6d7275")); L.beam(p + (s - p) * k / 3 + o, q + (r_ - q) * k / 3 + o, .016, .016, hexcol("#6d7275"))
    K.box((0, 2.5, 0), (1.5, .14, 1.4), hexcol("#d6d3ca")); st = Mesh(); sage(st); place(L, st, 0, 2.64, 0, 0)
    for k in range(14): t = k * 2 * math.pi / 14; sphere(L, .62 * math.cos(t), 2.7, .5 * math.sin(t), .13, hexcol("#dedbd2"), seg=8, rings=5, sy=.7)                   # 발밑 구름
    K.cyl((0, 0), .5, .42, 2.64, 4.9, hexcol("#d3cfc5"), seg=10); place(m, K, c[0], y, c[1], yaw); place(MD, L, c[0], y, c[1], yaw)
    q = c - d * 1.0; G["SIGNS"].append(dict(at=[float(q[0]), float(y + 1.95), float(q[1])], yaw=yaw, w=.95, h=.72, t="孔子", bg="#26292c", fg="#f1efe8", edge="#26292c", brush=True, atlas=True))
