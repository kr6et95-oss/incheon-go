"""개항로 북쪽 집들(애관극장 빼고): 스완빌리지 경동2차 · 3S DESIGN · 경동빌딩 · 이우야헤어 · 흰 2층 · 어빌리지 커피. 높이와 폭은 거리사진 세 자리에서 쟀어요(샛길 어귀에서 본 정면이 가장 또렷해요)."""
from cnkit import *
from paeru_jayu1 import fence_
from baedari_book import Pg
import dapdong_ae1_geo as G1
from dapdong_ae1_geo import X, D_, N_
from dapdong_ae1 import Fa, disc
def houses(h): swan2(h); design(h); tower(h); iuya(h); white2(h); village(h); sajin(h)
def mid(a, b, o=.6): return X((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + o)

def swan2(h):
    """스완빌리지 경동2차: 회색 돌판 6층, 밑은 뚫린 주차장, 금빛 글씨"""
    st = ("#a5a6a3", "panel"); a = Fa(h, G1.SW2, 20.2, st, X(-28.7, -5.1), 14.6, side=("#b3b2ac", "stucco"), roof="#5f9072"); jn = "#85867f"; wf = "#e9ebea"
    a.joints(.0, 20.0, 2.05, .72, jn)
    a.bx(.0, 14.5, 6.0, 6.12, .0, .05, ("#9a9b97", "stone"))
    # 주차장 입구 둘과 사이 기둥, 안쪽 어둠
    for u0, u1, y1 in ((5.1, 9.2, 2.25), (10.15, 12.1, 2.1)): a.bx(u0, u1, -.05, y1, .0, .03, "#15181a"); a.bx(u0, u1, y1, y1 + .18, .0, .06, st); [a.bx(u, u + .04, .0, y1, .03, .05, "#26292b") for u in (u0, u1 - .04)]
    a.bx(5.3, 9.0, 1.15, 1.95, .03, .035, "#3c3a30", skip="b"); a.bx(5.7, 7.1, .1, .95, .035, .05, "#4a4f52"); a.bx(7.7, 8.9, .1, .9, .035, .05, "#5a6064"); a.bx(7.0, 7.8, 2.08, 2.24, .05, .09, "#d9b21f", skip="b"); a.bx(7.06, 7.74, 2.12, 2.2, .09, .095, "#3a3214", big=False, skip="b")
    a.bx(9.36, 9.62, 1.72, 1.9, .0, .03, "#2a4f9a"); a.txt(9.49, 1.81, .24, .17, "63", "#2a4f9a", "#ffffff", .035); a.bx(9.66, 10.08, 1.68, 1.92, .0, .03, "#e9ebe6"); a.bx(4.2, 4.95, 1.1, 1.55, .0, .03, "#d9b21f"); a.bx(4.4, 4.8, 1.62, 2.0, .0, .03, "#d9b21f")
    for s_ in (.55, .85): [a.bx(4.7 + .02, 5.05, .12 * k, .12 * k + .1, s_ - .12, s_ + .12, "#1f2124" if k % 2 else "#e2a81e", big=False, skip="") for k in range(-3, 7)]; fence_(h, a.at(4.8, .38), a.at(4.8, 1.0), a.g - 1, a.g + 1.5)
    a.bx(2.0, 2.9, -.05, 2.4, .0, .03, "#1b1e20"); a.bx(1.94, 2.96, 2.4, 2.48, .0, .06, "#7d7f7b")                 # 서쪽 작은 문
    # 금빛 글씨
    for i, c in enumerate("스완빌리지경동2차"): a.txt(6.07 + .285 * i + (.13 if i > 4 else 0), 2.84, .62, .64, c, st[0], "#b8963a", .03)
    # 창
    for k in range(6):
        y = 4.0 + 2.72 * k
        for u0, u1 in ((1.95, 3.6), (5.05, 6.65), (7.8, 9.3), (10.65, 12.2)): a.win(u0, u1, y - (.15 if u0 > 7 else 0), y + 1.3, 2, wf, gl="#7fa3b0", mid=.42, low=2, bar=.07)
        k and a.ac(9.75, y - .35, w=.75, hh=.55, z=.05)
    [a.bx(u - .08, u + .08, 5.55, 5.7, .0, .12, "#2b2e30") for u in (1.1, 4.6, 7.0)]
    for u in (-.02, 14.5): a.pipe(u, .1, 19.6, "#b9bab4")
    # 노란 울타리 마당: 쇠 탁자와 의자 넷
    D, G = h.W.D, h.W.G; ye, bk = PL("#e2b21e"), PL("#23252a"); pts = [X(-26.85, -5.5), X(-26.7, -4.45), X(-25.0, -4.45)], [X(-23.6, -4.45), X(-22.5, -4.45)], [X(-26.85, -5.5), X(-24.6, -5.5)]
    for L in pts:
        for p, q in zip(L, L[1:]): g0, g1 = h.gy(*p), h.gy(*q); [D.beam(V(p[0], g0 + y, p[1]), V(q[0], g1 + y, q[1]), .09, .07, ye) for y in (.42, .8)]; fence_(h, p, q, g0 - .4, g0 + 1.1)
        for p in L: g = h.gy(*p); cone_(D, p[0], p[1], g, .07, .07, .95, ye, n=4); cone_(D, p[0], p[1], g + .95, .075, .05, .1, bk, n=4); cone_(D, p[0], p[1], g + .02, .075, .075, .22, bk, n=4)
    x, z = X(-25.75, -5.0); g = h.gy(x, z); cone_(D, x, z, g + .68, .38, .38, .03, PL("#8d9396"), n=12); cone_(D, x, z, g, .2, .03, .68, PL("#6b7073"), n=8); h.W.fences.append([round(float(x), 2), round(float(z), 2), .42, round(g - .3, 2), round(g + 1.2, 2)])
    for k in range(4): t = k * 1.57 + .5; p, q = x + .62 * math.cos(t), z + .36 * math.sin(t); cone_(D, p, q, g + .42, .2, .2, .03, PL("#c3c8ca"), n=8); [D.beam(V(p + .15 * i, g, q + .15 * j), V(p + .14 * i, g + .42, q + .14 * j), .025, .025, PL("#a9aeb0")) for i in (-1, 1) for j in (-1, 1)]; D.beam(V(p + .2 * math.cos(t) - .15 * math.sin(t), g + .78, q + .2 * math.sin(t) + .15 * math.cos(t)), V(p + .2 * math.cos(t) + .15 * math.sin(t), g + .78, q + .2 * math.sin(t) - .15 * math.cos(t)), .03, .12, PL("#c3c8ca"))

def design(h):
    """3S DESIGN: 흰 2층(위는 비스듬히 높아지는 벽), 노란 글씨와 노란 차양, 1층 커피집과 2층 가는 계단"""
    wt = ("#e6e9ee", "stucco"); a = Fa(h, G1.S3, 7.6, wt, X(-17.0, -4.1), 8.8, side=("#d5dbe6", "stucco"), roof="#b9b7ae"); wf = "#eef0f0"; ye = "#e4bf1e"
    v = [(a.x(.0), a.g + 7.6, .0), (a.x(8.8), a.g + 7.6, .0), (a.x(8.8), a.g + 9.3, .0), (a.x(2.2), a.g + 7.9, .0), (a.x(.0), a.g + 7.75, .0)]; a.f.quad(a.G, [v[0], v[1], v[2], v[3]], a.c(wt)); a.f.quad(a.G, [v[3], v[2], v[1], v[0]], a.c(wt))
    for i, c in enumerate("3SDESIGN"): u = 1.15 + i * .78 + (.32 if i > 1 else 0); [a.txt(u + .04 * k, 6.65 + .03 * i - .03 * k, 1.5, 1.5, c, "#e6e9ee", col, .03 + .03 * k) for k, col in ((0, "#3a3420"), (1, "#e0b81e"))]
    for u0, u1, y0, y1, n in ((.45, 2.2, 4.25, 5.55, 1), (3.0, 6.1, 4.35, 5.75, 1), (7.05, 8.25, 4.6, 5.55, 2)): a.win(u0, u1, y0, y1, n, wf, gl="#7f9fa8")
    for u0, u1 in ((.45, 2.2), (3.0, 6.1)): a.win(u0, u1, 3.85, 4.2, 3, wf, gl="#8aa4aa")
    a.awn(.1, 5.5, 3.05, 3.75, .55, "#e6ddd0", lip=.05); a.bx(.0, 5.7, 2.62, 3.0, .0, .06, ye); a.bx(4.3, 5.35, 2.7, 2.94, .06, .1, "#caa01a"); a.txt(4.82, 2.82, .9, .2, "COFFEE", "#caa01a", "#3a2f14", .105)
    a.awn(.05, 5.2, 2.18, 2.66, 1.35, ye, lip=.12); a.awn(5.35, 8.55, 2.05, 2.55, 1.35, ye, lip=.12)
    a.bx(.0, .45, .0, 2.65, .0, .12, "#c9c7bf"); a.bx(.5, 5.1, .0, 2.3, .0, .03, "#d9b428"); a.shop(.75, 2.3, .25, 2.2, 1, "silver", "#4a3f2c", 5, seed=81, z=.05); a.door(2.5, 3.4, .1, 2.2, "silver", "#33302a", z=.05); a.shop(3.6, 4.9, .6, 2.2, 1, "silver", "#3f4a30", 5, seed=83, z=.05)
    for u, y, c, t in ((.55, 1.75, "#e4bf1e", "1,900"), (3.45, 1.7, "#e4bf1e", "1,900")): a.bx(u - .2, u + .22, y - .28, y + .28, .06, .09, c, skip="b"); a.txt(u, y, .4, .22, t, c, "#2a2312", .095)
    # 계단 문과 검은 간판(글 줄은 읽히는 것만)
    a.bx(5.6, 8.35, 2.6, 5.35, .03, .2, "#1d1e21", skip=""); a.bx(5.62, 8.33, 2.95, 3.5, .2, .21, "#1d1e21"); a.txt(6.97, 3.24, 2.6, .62, "3S DESIGN", "#1d1e21", "#e0b81e", .215); a.txt(6.97, 2.82, 2.2, .2, "Speed  Safety  Strong", "#1d1e21", "#e9e6da", .215); [a.txt(6.6, 5.05 - .29 * i, 1.7, .25, t, "#1d1e21", "#e9e6da", .215) for i, t in enumerate(("관공서, 학교", "기업체", "상업공간", "주거공간", "설계, 시공", "인테리어"))]
    a.bx(5.55, 7.75, .0, 2.55, .0, .03, "#1b1a1b"); [a.bx(5.7, 7.6, .17 * k, .17 * k + .03, .03, .05, "#4a4642", skip="b") for k in range(1, 12)]; a.bx(5.5, 5.62, .0, 2.55, .0, .1, wt); a.bx(7.75, 8.8, .0, 2.55, .0, .05, wt); a.bx(5.5, 7.8, -.1, .14, .0, .3, ("#b9b6ac", "stone"))
    e = a.at(8.8, -.0); [a.W.sign(Fr(np.array(a.at(8.83, -2.2)), np.array(a.at(8.83, -4.)) - np.array(a.at(8.83, -2.2)) if False else -a.f.n, a.f.t), .0, a.g + 5.0 - .55 * i, .03, 1.7, .34, t, ("#d5dbe6", "#7d8698"), bare=True) for i, t in enumerate(("관공서·학교", "기업체", "상업공간", "주거공간", "설계·시공"))]
    # 노란 긴 걸상 둘, 세운 메뉴판
    D = h.W.D
    for u, z in ((1.9, .75), (4.2, .5)): a.bx(u - .6, u + .6, .38, .44, z - .18, z + .18, "#e4bf1e", big=False, skip=""); [a.bx(u + d - .03, u + d + .03, .0, .38, z - .15, z + .15, "#caa01a", big=False, skip="") for d in (-.5, .5)]; fence_(h, a.at(u - .6, z), a.at(u + .6, z), a.g - .5, a.g + .9)
    for s, o, c, t in ((-19.0, -2.95, "#e4bf1e", "1,900원"), (-12.6, -3.6, "#e4bf1e", "커피"), (-22.3, -3.75, "#6a3a22", "3,500")):
        x, z = X(s, o); g = h.gy(x, z); f = Fr((x, z), -N_, D_) if s < -13 else Fr((x, z), D_, N_); f.box(D, -.3, .3, g + .05, g + 1.55, -.03, .03, PL(c), skip=""); f.box(D, -.24, .24, g + 1.0, g + 1.45, .03, .035, PL("#f2ead0"), skip="b"); h.W.sign(f, 0, g + .75, .04, .5, .3, t, (c, "#2a2312" if c == "#e4bf1e" else "#f2ead0"), bare=True); f.box(D, -.3, .3, g + .05, g + 1.5, -.034, -.03, PL(c), skip=""); fence_(h, f.uv(-.3, 0), f.uv(.3, 0), g - .5, g + 1.8)
    a.glow(2.6); a.glow(6.6); a.pipe(8.72, .1, 7.4, "#e9ebee", r=.06)

def tower(h):
    """경동빌딩: 회색 돌판 6층, 가운데 옥색 유리 띠, 1층은 흰 벽의 가게 셋"""
    st = ("#b4b3b0", "panel"); a = Fa(h, G1.KB, 20.3, st, X(16.0, -4.0), 12.0, side=("#d9d8d2", "stucco"), roof="#a9aaa6"); jn = "#918f8b"; gl = "#3f8f96"; wt = ("#eceded", "stucco")
    a.joints(5.0, 20.2, 1.5, .78, jn); W = h.W
    for i in range(3): a.W.F.quad(a.f.uv(a.x(3.64 + 1.83 * i), .02), a.f.uv(a.x(3.64 + 1.83 * (i + 1)), .02), a.g + 6.5, a.g + 18.3, M(gl, "plain"), "glass", n=3, ch=.74, seed=61 + i, sash="silver")
    [a.bx(u - .035, u + .035, 6.5, 18.3, .02, .09, "#234a50", big=False, skip="b") for u in np.arange(3.64, 9.2, .915)]
    [a.bx(3.64, 9.12, y - .03, y + .03, .0, .07, "#234a50", big=False, skip="b") for y in np.arange(6.5, 18.4, .74)]
    for y in (7.3, 10.3, 13.3, 16.3): [(a.bx(u0, u1, y - .55, y + .75, .0, .02, "#22272b"), a.bx(u0, u1, y - .6, y - .52, .0, .06, "#8d8b87")) for u0, u1 in ((2.82, 3.6), (9.16, 9.95))]
    # 꼭대기: 누런 처마와 난간
    a.bx(-.1, 12.1, 19.6, 20.5, -.3, .25, ("#c9b78f", "stucco"), skip=""); a.bx(.4, 11.6, 18.6, 19.55, .0, .03, "#8a9aa0")
    for i, c in enumerate("국제평생교육개발원"): a.bx(2.0 + .74 * i, 2.62 + .74 * i, 10.0, 10.7, .07, .16, "#eef0ee", skip="b"); a.txt(2.31 + .74 * i, 10.35, 1.2, 1.2, c, "#eef0ee", ("#1f6fb8" if i < 4 else "#e0662a"), .17)
    for i, c in enumerate("국제유니버시티평생교육원"): a.bx(2.0 + .69 * i, 2.58 + .69 * i, 7.1, 7.76, .07, .16, "#eef0ee", skip="b"); a.txt(2.29 + .69 * i, 7.43, 1.12, 1.12, c, "#eef0ee", ("#1f6fb8" if 2 <= i < 7 else "#e0662a"), .17)
    a.bx(3.3, 9.55, 5.05, 6.15, .0, .03, "#aab0b1"); [a.bx(u, u + .28, 5.0, 6.3, .0, .3, st) for u in (3.1, 5.15, 7.3, 9.4)]; a.bx(3.1, 9.7, 6.1, 6.4, .0, .32, st)
    # 1층
    a.bx(-.05, 12.05, 3.15, 5.0, .0, .22, wt, skip=""); [a.bx(u0, u1, -.3, 3.2, .0, .22, wt, skip="") for u0, u1 in ((-.05, 1.3), (4.2, 5.0), (6.95, 7.95), (9.55, 12.05))]
    a.bx(1.3, 4.2, -.1, 3.15, .0, .03, "#15181a"); a.shop(1.35, 2.15, .15, 3.1, 1, "black", "#2a2e30", 13, seed=71, z=.05); a.door(2.2, 3.4, .1, 3.1, "black", "#23282b", z=.05); a.shop(3.45, 4.15, .15, 3.1, 1, "black", "#9aa09a", 13, seed=73, z=.05)
    for u0, u1, sd in ((5.0, 6.95, 75), (7.95, 9.55, 77)): a.bx(u0, u1, -.05, 3.1, .0, .03, "#5d6a62"); a.shop(u0 + .05, u1 - .05, .2, 3.05, 1, "silver", "#9fb0a2", 13, seed=sd, z=.04)
    a.bx(1.5, 3.3, 3.75, 4.4, .22, .3, "#15171b", skip="b"); a.bx(1.62, 3.18, 3.88, 4.27, .3, .306, "#2b2e35", skip="b"); a.txt(2.4, 4.08, 1.6, .6, "ginosko", "#15171b", "#c9ccd0", .31)
    a.bx(.35, .75, 1.95, 2.15, .22, .25, "#2a4f9a"); a.txt(.55, 2.05, .36, .2, "65", "#2a4f9a", "#ffffff", .255)
    # 동쪽 끝의 세로 간판 둘과 둥근 이우야헤어 판
    f = Fr(np.array(a.at(11.9, .62)), -a.f.n, a.f.t * -1 if False else a.f.t); g = a.g
    for side in (1, -1):
        q = Fr(np.array(a.at(11.55, .68)), a.f.n * side * -1, a.f.t * -side * -1 if False else a.f.t * (-1 if side > 0 else 1)); q.n = np.array([-q.t[1], q.t[0]])
        for y0, y1, bg, fg, t in ((6.6, 11.6, "#1f78c0", "#f2ea5a", "국제레크리에이션협회"), (4.3, 6.5, "#c2203a", "#f6f2ee", "색소폰"), (12.0, 15.2, "#eef0ee", "#2a5fa0", "대한기독교교육")):
            q.box(h.W.D, -.45, .45, g + y0, g + y1, .05, .1, PL(bg), skip=""); h.W.sign(q, 0, g + (y0 + y1) / 2, .105, .8, (y1 - y0) * .96, t, (bg, fg), vertical=True, bare=True) if y0 != 12.0 else None
    x, z = X(21.75, -3.15); f = Fr((x, z), N_, -D_); disc(h.W.D, f, 0, a.g + 3.45, .55, .05, "#1b1c1f", 22); disc(h.W.D, f, 0, a.g + 3.45, .5, .055, "#f2f2ee", 22); [h.W.sign(f, 0, a.g + 3.45 + d, .06, .85, .42, t, ("#f2f2ee", "#1b1c1f"), bare=True) for d, t in ((.2, "이우야"), (-.2, "헤어"))]
    # 서쪽 모깎기 면의 창, 환기통
    r = Fr((np.array(G1.KB[0]) + G1.KB[1]) / 2, (np.array(G1.KB[1]) - G1.KB[0]) / math.dist(G1.KB[0], G1.KB[1])); [(r.box(h.W.D, -1.0, .9, a.g + y, a.g + y + 1.5, .0, .03, PL("#1f2629"), skip="b"), h.W.F.quad(r.uv(-.62, .04), r.uv(.52, .04), a.g + y + .08, a.g + y + 1.42, M("#3f8f8a", "plain"), "glass", n=2, ch=1.34, seed=int(y), sash="silver"), [r.box(h.W.D, u - .03, u + .03, a.g + y, a.g + y + 1.5, .03, .08, PL("#2f5f62"), skip="b") for u in (-.64, .54)]) for y in (6.3, 9.3, 12.3, 15.3)]; r.box(h.W.G, -1.35, 1.35, a.g - .4, a.g + 5.0, .0, .2, M(*wt), skip="")
    r.box(h.W.D, -1.05, .95, a.g + 1.0, a.g + 2.75, .2, .22, PL("#1b2022"), skip="b"); shopglass(h, r, -.98, .88, a.g + 1.15, 1.55, kd=5, n=1, sash="black", back="#3a4446", z=.235, seed=79); r.box(h.W.D, -1.1, 1.0, a.g + .95, a.g + 1.08, .2, .32, PL("#d9a82a"), skip="")
    cone_(h.W.D, *r.uv(-.9, .45), a.g + 3.1, .13, .13, 2.2, PL("#b9bec2"), n=10); a.glow(2.6); a.glow(6.0); a.glow(8.7)

def iuya(h):
    """이우야헤어(67-1): 회색 벽돌 2층, 짙은 세로띠 둘, 검은 아치 문 둘과 줄무늬 차양"""
    bk = ("#c3c1c0", "brick"); a = Fa(h, G1.IU, 6.95, bk, X(24.0, -3.4), 4.5, side=("#c3c1c0", "brick"), roof="#a9a59b"); dk = "#22242a"
    a.bx(-.1, 4.6, 6.85, 7.05, -.3, .35, "#2b2a2c", skip=""); [a.bx(u, u + .14, 6.75, 6.87, .2, .5, "#e6e4dc", big=False, skip="") for u in (.5, 1.8, 3.2, 4.1)]; [a.bx(u0, u1, 3.3, 6.85, .0, .07, dk) for u0, u1 in ((.84, 1.25), (3.0, 3.45))]
    for c, u, y in (("이", 1.68, 3.78), ("우", 2.12, 3.72), ("야", 2.56, 3.8), ("헤", 1.85, 3.12), ("어", 2.42, 3.12)): a.txt(u, y, .95, 1.0, c, "#c3c1c0", "#15161a", .05)
    def arch(u0, u1, top, shopy):
        m = (u0 + u1) / 2; r = (u1 - u0) / 2; n = 12; [a.bx(u - .11, u + .11, .0, top - r * .55, .0, .2, dk) for u in (u0, u1)]; [a.bx(u - .17, u + .17, y, y + .1, .0, .26, dk) for u in (u0, u1) for y in (.0, top - r * .55 - .12)]; A = [(m + r * math.cos(t), top - r * .55 + r * .62 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
        for (x0, y0), (x1, y1) in zip(A, A[1:]): a.D.beam(a.f.p(a.x(x0), a.g + y0, .12), a.f.p(a.x(x1), a.g + y1, .12), .2, .2, PL(dk))
        a.bx(u0 + .1, u1 - .1, .1, top - .1, .0, .03, "#14161a")
    arch(.18, 1.42, 3.0, 0); arch(2.72, 4.1, 3.1, 0); a.bx(.32, 1.28, .15, .95, .03, .06, "#dfe0dd"); a.win(.32, 1.28, 1.0, 2.3, 1, dk, gl="#3a4448", z=.03); a.bx(.5, .95, 1.55, 2.0, .05, .07, "#c9c04a", skip="b"); a.door(2.85, 3.98, .12, 2.35, "black", "#23282b", z=.04); [a.txt(3.42, y, .8, .34, t, "#23282b", "#dfe3e6", .1) for y, t in ((1.75, "이우야"), (1.4, "헤어"))]
    a.awn(2.55, 4.25, 2.38, 2.72, .55, "#26282c", lip=.1, stripe=("#d9d7ce", .16)); a.bx(4.3, 4.5, 1.9, 2.1, .0, .03, "#2a4f9a"); a.txt(4.4, 2.0, .3, .16, "67-1", "#2a4f9a", "#ffffff", .035); a.bx(-.05, 4.55, -.2, .2, .0, .08, ("#8d8a86", "stone")); a.bx(2.0, 2.25, 5.2, 5.55, .0, .1, "#d9d6cc"); a.glow(2.3)
    rg = np.random.default_rng(4); [bush_mark(a.D, *(lambda q: (q[0], a.g + .05, q[1]))(a.at(u, .2)), rg.uniform(.1, .18), "grass", 1.) for u in np.arange(-1.5, 4.4, .4)]

def white2(h):
    """흰 2층: 위쪽 빈 간판과 작은 등 다섯, 옆으로 긴 창, 1층은 짙은 유리(빈 가게)"""
    wt = ("#e4e5e2", "stucco"); a = Fa(h, G1.WH, 9.25, wt, X(29.6, -3.0), 7.0, side=("#d9d8d2", "stucco"), roof="#a9a8a2"); dk = "#1f2326"
    a.bx(.85, 6.4, 5.85, 9.2, .0, .14, ("#eff0ee", "stucco"), skip=""); [a.bx(.85, 6.4, y, y + .05, .14, .16, "#c9cac6", big=False) for y in (5.87, 9.12)]; [(a.D.beam(a.f.p(a.x(u), a.g + 9.25, .1), a.f.p(a.x(u), a.g + 9.5, .55), .03, .03, PL("#8d9294")), a.bx(u - .1, u + .1, 9.45, 9.55, .48, .64, "#c3c6c6", big=False, skip="")) for u in (1.2, 2.4, 3.6, 4.8, 6.0)]
    a.bx(.95, 6.12, 3.5, 5.5, .0, .06, "#eff0ee"); a.win(1.05, 1.75, 3.58, 5.42, 1, "#eff0ee", gl="#26303a", z=.05); a.win(1.85, 5.15, 3.58, 5.42, 1, "#eff0ee", gl="#1f262c", z=.05); a.win(5.25, 6.05, 3.58, 5.42, 1, "#eff0ee", gl="#26303a", z=.05); [a.bx(1.9, 5.1, y, y + .14, .07, .1, "#a9b0b2", big=False, skip="b") for y in (4.25, 4.62)]
    a.bx(.0, 7.0, 2.68, 2.78, .0, .05, "#c9c6bd"); a.bx(.05, 1.35, -.1, 2.6, .0, .12, wt); a.bx(1.4, 4.65, -.05, 2.62, .0, .03, dk); a.shop(1.45, 3.5, .2, 2.56, 1, "silver", "#2a2e30", 13, seed=91, z=.04); a.door(3.56, 4.6, .1, 2.5, "black", "#1f2427", z=.04); a.bx(4.7, 6.95, -.1, 2.62, .0, .05, ("#ecece8", "stucco")); a.bx(4.95, 5.95, 1.15, 1.75, .05, .08, "#14181a"); a.bx(.1, 6.9, -.35, .15, .1, .42, ("#5f5650", "stone"), skip="")
    [a.bx(6.72, 6.95, y, y + .3, .02, .14, c, big=False) for y, c in ((1.55, "#c9ccca"), (1.95, "#d9dbd8"), (2.35, "#2b2d2f"))]; a.D.beam(a.f.p(a.x(.9), a.g + 9.2, .05), a.f.p(a.x(.82), a.g + 5.9, .05), .03, .01, PL("#b9a68a"))

def village(h):
    """어빌리지 커피: 옥색 유리 5층, 위쪽 회색 골판 띠, 남색 띠 밑의 커피집"""
    st = ("#70757a", "stucco"); a = Fa(h, G1.AV, 15.5, st, X(40.0, -2.4), 14.1, side=("#a5a8a8", "rib"), roof="#8f9496"); nv = "#1f2560"; mu = "#2d5a62"
    for i in range(4): a.W.F.quad(a.f.uv(a.x(1.0 + 3.1 * i), .02), a.f.uv(a.x(1.0 + 3.1 * (i + 1)), .02), a.g + 3.75, a.g + 13.35, M(("#3f8f9e", "#4799a8", "#3a8898", "#4293a2")[i], "plain"), "glass", n=2, ch=.96, seed=101 + i, sash="silver")
    [a.bx(u - .04, u + .04, 3.75, 13.35, .02, .1, mu, big=False, skip="b") for u in np.arange(1.0, 13.5, 1.55)]
    [a.bx(1.0, 13.4, y - .03, y + .03, .0, .08, mu, big=False, skip="b") for y in np.arange(3.75, 13.4, .96)]; a.bx(.0, .95, 3.7, 13.4, .0, .12, st); a.bx(13.45, 14.1, 3.7, 13.4, .0, .12, st)
    a.bx(-.05, 14.15, 13.35, 15.6, -.2, .2, ("#9a9fa2", "rib"), skip=""); a.bx(11.3, 11.95, 14.1, 14.75, .2, .24, "#eef0f0"); a.txt(12.6, 14.4, 1.3, .8, "nel", "#9a9fa2", "#eef0f0", .22)
    a.bx(-.05, 14.15, 2.85, 3.75, .0, .32, nv, skip=""); a.txt(8.1, 3.3, 1.6, .36, "BARISTA ACADEMY", nv, "#d9dcea", .33) if False else None; [a.txt(u, 3.22, w, .22, t, nv, "#d5d8e6", .33) for u, w, t in ((1.2, .8, "본점"), (8.0, 1.5, "BARISTA"), (9.9, 1.5, "ACADEMY"), (11.7, 1.5, "BAKERY"))]
    def houseicon(u, y, s_, c, z): [a.D.beam(a.f.p(a.x(p), a.g + y + q, z), a.f.p(a.x(p1), a.g + y + q1, z), .06 * s_, .015, PL(c)) for (p, q), (p1, q1) in zip([(u - 1.7 * s_, .0), (u - 1.2 * s_, .95 * s_), (u + 1.3 * s_, .95 * s_), (u + 1.75 * s_, .0)], [(u - 1.2 * s_, .95 * s_), (u + 1.3 * s_, .95 * s_), (u + 1.75 * s_, .0), (u - 1.7 * s_, .0)])]
    houseicon(8.75, 5.45, 1.0, "#eef2f2", .1); [a.txt(8.75, y, 3.1, .75, t, "#3a98a8", "#f2f6f6", .1) for y, t in ((6.0, "VILLAGE"), (5.55, "COFFEE"))]; a.bx(5.7, 6.9, 2.95, 3.7, .32, .35, "#262c70", big=False); houseicon(6.3, 3.42, .22, "#d9dcea", .36); [a.txt(6.3, y, .95, .17, t, "#262c70", "#e6e8f2", .36) for y, t in ((3.25, "VILLAGE"), (3.07, "COFFEE"))]
    for y, t, bg in ((8.6, "A VILLAGE COFFEE", "#33413f"), (5.9 + .8, "", None)): bg and (a.bx(3.5, 6.0, y, y + .36, .09, .16, bg, big=False), a.txt(4.75, y + .18, 2.4, .3, t, bg, "#dfe6e6", .165))
    # 서쪽 끝 세로 간판
    for sd in (1, -1):
        q = Fr(np.array(a.at(.45, .75)), a.f.n * -sd, None); q.n = np.array([-q.t[1], q.t[0]])
        for y0, y1, bg, fg, t in ((4.1, 7.4, "#1f4f96", "#eef2f6", "A VILLAGE COFFEE"), (7.5, 10.6, "#e2c81e", "#2a2c2e", "트레이닝 센터"), (10.7, 12.6, "#e6e8ea", "#4a4f58", "")): q.box(h.W.D, -.5, .5, a.g + y0, a.g + y1, .04, .1, PL(bg), skip=""); t and h.W.sign(q, 0, a.g + (y0 + y1) / 2, .105, .85, (y1 - y0) * .95, t, (bg, fg), vertical=True, bare=True)
    # 1층: 큰 유리 둘과 사이 회색 기둥, 커튼과 화분
    a.bx(.0, .28, -.3, 2.85, .0, .14, st); a.bx(5.75, 6.7, -.3, 2.85, .0, .14, st); a.bx(12.3, 14.1, -.3, 2.85, .0, .14, st)
    a.shop(.3, 4.2, .25, 2.82, 2, "black", "#3a4446", 5, seed=111); a.door(4.26, 5.7, .12, 2.82, "silver", "#20272b"); a.shop(6.75, 10.6, .25, 2.82, 2, "silver", "#7f9a90", 5, seed=113); a.door(10.66, 12.25, .12, 2.82, "silver", "#2a3236"); a.bx(4.55, 5.05, 1.2, 1.9, .1, .12, "#3a9ad0", big=False, skip="b")
    for u0, u1 in ((.35, .75), (3.55, 4.15), (6.8, 7.15)): a.bx(u0, u1, .3, 2.78, .05, .06, "#e6ebe6", big=False, skip="b")
    a.bx(-.05, 12.3, -.7, .22, .0, .3, ("#4d5054", "stone"), skip=""); [a.p.pot(u * 100, z=.45, r=.13, col="#e9e9e4", plant=.22) if False else None for u in (1.5, 2.6)]
    for u in (2.5, 8.6, 11.4): a.glow(u)

def sajin(h):
    """경동사진관 쪽 흰 옆벽(구역 서쪽 끝, 꽃밭 뒤)"""
    a, b = X(-39.6, -8.2), X(-36.7, -8.2); c = (np.array(a) + b) / 2; L = math.dist(a, b); g = h.hf(*c); f = Fr(c, (np.array(b) - a) / L, N_); f.box(h.W.G, -L / 2, L / 2, g - .5, g + 4.2, -.2, .0, M("#dcdad2", "stucco"), skip=""); fence_(h, a, b, g - .5, g + 3)
