"""인천역(1호선) 안: 역 광장 → 유리문 셋 → 맞이방 → 개찰구 일곱 줄 → 유리문 둘 → 승강장. (AI 생성 아님, 2027-01-02)
    python3 -B tools/incheon_hall.py            # assets/walk/incheon-hall.glb
겉모습과 놓인 차례: 2021년 여름에 걸으며 찍은 영상을 눈으로 보고 적은 기록대로 지었고, 광고·회사 표시·글이 안 읽히는 안내문은 빈 판으로 두었어요.
크기: 본채 앞면(카카오맵 거리사진)·깊이 8.6 m(위성사진)·문 자리를 붙박이로 두고, 그 사이는 영상의 원근에서 셈했어요.
어림한 것: 천장 높이와 등(영상에 안 보여요), 가게 안, 개찰구 줄 간격(±.05 m), 벽 자리(±.4 m).
틀 f: x = 본채 앞면을 따라 남 → 북, z = 바깥(동, 광장) 쪽이 +, 안쪽이 −. 높이 YH 는 광장과 같아요(턱 없음)"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "hand")]
import numpy as np
from glbkit import Mesh, tagged, _write_packed
from townkit import V, M, Fr, PL, shade, cone_, Sky, pack_mesh
from bd_rooms import Room
A_, E_ = np.array([-85.4, -29.3]), np.array([-82.1, -54.4]); L_ = float(np.linalg.norm(E_ - A_)); T_ = (E_ - A_) / L_; FI = Fr(A_, T_, np.array([-T_[1], T_[0]]))
YH = .15                                                                              # 맞이방 바닥
BAYS = [(8.1, 9.5), (10.0, 11.4), (11.9, 13.3)]; HEAD = 2.6                            # 광장 쪽 유리문 세 칸
ZF, ZB, ZK, ZO = -.35, -6.2, -8.25, -8.6                                              # 앞벽 안쪽 · 표 기계 벽과 걸상 벽 · 뒷벽 안쪽 · 뒷벽 바깥쪽
GL, CX1, TW0, TW1, BX, NX = 7.75, 8.35, 8.45, 12.9, 16.4, 23.6                        # 가게 유리벽 · 짙은 기둥 · 표 기계 벽 · 걸상 벽의 끝 · 북쪽 벽
DOORS = [(17.0, 19.2), (20.3, 22.5)]                                                  # 승강장 쪽 유리문 두 칸
GZ0, GZ1, GZ = -6.95, -5.05, -6.0; CAB = [round(18.2 + .85 * i, 3) for i in range(7)]  # 개찰구 기계 일곱 대(101~107)
CE, GT = 6.3, 2.9                                                                     # 천장 · 화강석 벽의 윗선
CW0, CW1, CEND, CH = -5.25, -3.05, 34.0, 2.62                                          # 북쪽(수인분당선) 통로
LIT = lambda c: tagged(PL(c), 89)                                                     # 늘 켜진 불
def hall():
    r = Room(None); f = FI; S, D, C = r.S, r.D, r.C; r.P = Mesh(); r.shutS, r.shutP, r.openS, r.openP = Mesh(), Mesh(), Mesh(), Mesh(); r.spots = {}
    gran, gfl, white, cream = M("#a3a5a2", "fgran"), M("#8b918c", "fgran"), M("#eeeee8", "stucco"), M("#e6e0c6", "panel"); jn, jf = PL("#8b8c88"), PL("#757a75")
    sil, sil2, dkg, dk, blk, blu, org = PL("#c3c8cb"), PL("#8f9598"), M("#565962", "plain"), PL("#3b3e44"), PL("#201f1d"), PL("#3c6fb0"), PL("#d79a2e"); SKY = ("#3b7fc4", "#ffffff")
    gls = tagged(PL("#cfe0e2"), 60); sign0 = r.sign
    def bare(*a, **k): sign0(*a, **k); r.signs[-1]["bare"] = 1                        # 바탕판은 모형으로 만들고 글자만
    def bar(p, q, w=.05, col=sil): D.beam(np.array(p, float), np.array(q, float), w, w, col)
    def gz_(x0, x1, y0, y1, z, face, col=gran, j=True):                                # z 가 같은 화강석 벽(1.2 × .6 판)
        r.rect(S, f, x0, x1, y0, y1, z, col, face); e = .004 * face
        if not j: return
        for y in np.arange(YH + .6, y1 - .05, .6):
            if y > y0 + .05: f.box(D, x0, x1, y - .004, y + .004, *sorted((z, z + e)), jn, skip="lr")
        for k, x in enumerate(np.arange(x0 + .6, x1 - .15, 1.2)): f.box(D, x - .004, x + .004, y0, y1, *sorted((z, z + e)), jn, skip="")
    def gx_(x, z0, z1, y0, y1, face, col=gran, j=True):                                # x 가 같은 화강석 벽
        r.side(S, f, x, y0, y1, z0, z1, col, face); e = .004 * face
        if not j: return
        for y in np.arange(YH + .6, y1 - .05, .6):
            if y > y0 + .05: f.box(D, *sorted((x, x + e)), y - .004, y + .004, z0, z1, jn, skip="")
        for z in np.arange(z0 + .6, z1 - .15, 1.2): f.box(D, *sorted((x, x + e)), y0, y1, z - .004, z + .004, jn, skip="")
    def lamp(x, y, z, a=.3, b=.3): f.box(C, x - a, x + a, y - .03, y + .01, z - b, z + b, LIT("#fbfcf6"), skip="t"); f.box(C, x - a - .03, x + a + .03, y - .015, y + .012, z - b - .03, z + b + .03, PL("#d9dcd8"), skip="t")
    def disc(m, c, ax, rad, col, n=24, r0=0.):                                         # 벽에 붙은 동그라미. ax: "z+" 처럼 보는 쪽
        x, y, z = c; s_ = 1 if ax[1] == "+" else -1
        P = lambda a, q: (x + q * math.cos(a), y + q * math.sin(a), z) if ax[0] == "z" else (x, y + q * math.sin(a), z + q * math.cos(a)); flip = (s_ > 0) == (ax[0] == "z")
        for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = [P(a, r0), P(a, rad), P(b, rad), P(b, r0)]; f.quad(m, q if flip else q[::-1], col)
    def board(x0, x1, y0, y1, z, bg, rim="#c9cdcf", d=.03): f.box(D, x0 - .03, x1 + .03, y0 - .03, y1 + .03, z, z + d * .7, PL(rim), skip="b"); f.box(D, x0, x1, y0, y1, z + d * .7, z + d, PL(bg), skip="b")
    def lines(x0, x1, y0, y1, z, n, col="#8a97a6", gap=()):                            # 읽히지 않는 잔글씨 줄
        for i in range(n): y = y1 - (i + .5) * (y1 - y0) / n; [f.box(D, a, b, y - (y1 - y0) / n * .22, y + (y1 - y0) / n * .22, z, z + .002, PL(col), skip="") for a, b in (gap or ((x0, x1),))]
    # ── 바닥 ──
    r.floor(S, f, GL, NX, ZF, 0.0, YH, gfl); r.floor(S, f, GL, NX, ZB, ZF, YH, gfl); r.floor(S, f, BX, NX, ZK, ZB, YH, gfl); r.floor(S, f, NX, CEND, CW0, CW1, YH, gfl)
    for a, b in DOORS: r.floor(S, f, a, b, ZO - .05, ZK, YH, M("#9ea19e", "fgran"))
    G_ = [(GL, NX, ZB, ZF), (BX, NX, ZK, ZB), (NX, CEND, CW0, CW1)]
    for x0, x1, z0, z1 in G_:
        [r.floor(D, f, x - .004, x + .004, z0, z1, YH + .004, jf) for x in np.arange(math.ceil((x0 - GL) / .6) * .6 + GL, x1 - .02, .6) if x > x0 + .02]; [r.floor(D, f, x0, x1, z - .004, z + .004, YH + .004, jf) for z in np.arange(ZF - .6 * 14, z1 - .02, .6) if z > z0 + .02]
    # 문 앞의 회색 화강석 바닥과 어두운 깔개
    r.floor(D, f, 6.6, 14.2, .02, 1.25, YH + .006, M("#8b8d8b", "slab")); [r.floor(D, f, x - .004, x + .004, .02, 1.25, YH + .010, jf) for x in np.arange(7.2, 14.1, .6)]; r.floor(D, f, 6.6, 14.2, .62, .628, YH + .010, jf)
    for a, b in BAYS: r.floor(D, f, a + .15, b - .15, .12, .95, YH + .014, PL("#3f4442"))
    # ── 앞벽(안쪽)과 문틀 ──
    for a, b in ((GL, 8.1), (9.5, 10.0), (11.4, 11.9), (13.3, NX)): gz_(a, b, YH, HEAD, ZF, -1, j=b - a > 1)
    gz_(GL, NX, HEAD, GT, ZF, -1, j=False); r.rect(S, f, GL, NX, GT, CE, ZF, white, -1)
    for a, b in BAYS:
        for x, s_ in ((a, 1), (b, -1)): r.side(S, f, x, YH, HEAD, ZF, .0, M("#dcddd8", "stucco"), s_)
        r.floor(C, f, a, b, ZF, .0, HEAD, PL("#cfd2cf"), up=False); f.box(D, a, b, HEAD - .34, HEAD, -.14, -.06, sil, skip=""); [f.box(D, x - .03, x + .03, YH, HEAD, -.14, -.06, sil, skip="") for x in (a + .03, b - .03)]
    for a, b in ((9.5, 10.0), (11.4, 11.9)): f.box(S, a, b, YH, HEAD, -.02, .05, M("#eceae4", "stucco"), skip="b")
    for x in (8.05, 13.38): q = f.uv(x, .12); cone_(D, *q, YH, .045, .045, 3.1, sil, n=10)                       # 은색 홈통
    def leaf(mS, mP, x, z, dx, dz, h=2.24, y0=YH):                                      # 유리문 한 짝: 은색 테, 긴 손잡이
        x1, z1 = x + dx, z + dz; q = [f.p(x, y0 + .05, z), f.p(x1, y0 + .05, z1), f.p(x1, y0 + h, z1), f.p(x, y0 + h, z)]; mP.quad(*q, gls); e = .018
        for a, b in ((.0, .07), (h - .06, h)): f.box(mS, min(x, x1) - e, max(x, x1) + e, y0 + a + .01, y0 + b, min(z, z1) - e, max(z, z1) + e, sil, skip="")
        for u_, v_ in ((x, z), (x1, z1)): f.box(mS, u_ - .02, u_ + .02, y0 + .01, y0 + h, v_ - .02, v_ + .02, sil, skip="")
        k = .86; hx, hz = x + dx * k, z + dz * k; ox, oz = (0, .055) if abs(dx) > abs(dz) else (.055, 0)
        for s_ in (-1, 1): f.box(mS, hx + ox * s_ - .016, hx + ox * s_ + .016, y0 + .78, y0 + 1.5, hz + oz * s_ - .016, hz + oz * s_ + .016, PL("#b9a274"), skip="")
    for a, b in BAYS:
        w = (b - a) / 2 - .07
        leaf(r.shutS, r.shutP, a + .06, -.1, w, 0); leaf(r.shutS, r.shutP, b - .06, -.1, -w, 0); leaf(r.openS, r.openP, a + .07, -.04, .03, w); leaf(r.openS, r.openP, b - .07, -.04, -.03, w)
    # ── 가게 쪽: 유리벽 · 짙은 회색 기둥과 띠 ──
    r.side(S, f, GL, GT + .1, CE, ZB, ZF, white, 1); f.box(S, GL - .05, CX1, 2.5, 3.05, ZB, ZF, dkg, skip="b"); f.box(S, GL - .05, CX1, YH, 2.5, -5.4, -4.1, dkg, skip="dt"); f.box(D, GL - .06, CX1 + .01, YH, YH + .1, -5.41, -4.09, sil2, skip="d")
    for a, b in ((-4.1, -3.0), (-3.0, -1.7), (-1.7, ZF)): r.P.quad(f.p(GL, YH + .1, b), f.p(GL, YH + .1, a), f.p(GL, 2.42, a), f.p(GL, 2.42, b), gls); [f.box(S, GL - .035, GL + .035, YH, 2.5, z - .03, z + .03, sil, skip="") for z in (a, b)]; f.box(S, GL - .035, GL + .035, YH, YH + .1, a, b, sil, skip=""); f.box(D, GL - .03, GL + .03, 2.42, 2.5, a, b, sil, skip="")
    r.floor(S, f, 4.9, GL, -4.6, ZF, YH, M("#c9c7bd", "slab")); r.rect(S, f, 4.9, GL, YH, 2.9, -4.6, M("#e9e6dc", "plain"), 1); r.side(S, f, 4.9, YH, 2.9, -4.6, ZF, M("#e4e1d8", "plain"), 1); r.rect(S, f, 4.9, GL, YH, 2.9, ZF, M("#dfdcd2", "plain"), -1); r.floor(C, f, 4.9, GL, -4.6, ZF, 2.9, PL("#eceae4"), up=False); [lamp(x, 2.89, z, .15, .6) for x in (5.7, 6.9) for z in (-1.5, -3.3)]
    R = np.random.default_rng(7); GOODS = ("#c8322a", "#e2b32a", "#3f8f4a", "#2f6fb0", "#e9e6dc", "#d9782a", "#7a4a9a", "#f0c8a0")
    for z0, z1, x0, x1 in ((-4.55, -4.2, 5.0, 7.5), (-4.3, -.6, 4.95, 5.25)):           # 벽 선반
        for k in range(5):
            y = YH + .25 + k * .42; f.box(D, x0, x1, y, y + .025, z0, z1, PL("#f4f3ee"), skip=""); n = max(x1 - x0, z1 - z0) / .24
            for i in range(int(n)):
                c = PL(GOODS[int(R.integers(len(GOODS)))]); h = R.uniform(.14, .3)
                if x1 - x0 > z1 - z0: f.box(D, x0 + .03 + i * .24, x0 + .24 + i * .24, y + .025, y + .025 + h, z0 + .06, z1 - .03, c, skip="db")
                else: f.box(D, x0 + .04, x1 - .03, y + .025, y + .025 + h, z0 + .03 + i * .24, z0 + .24 + i * .24, c, skip="d")
    f.box(D, 5.9, 6.9, YH, YH + 1.25, -3.1, -2.2, PL("#f0efe9"), skip="d"); [f.box(D, 5.95 + .24 * i, 6.14 + .24 * i, YH + 1.25, YH + 1.25 + R.uniform(.1, .22), -3.0, -2.3, PL(GOODS[i * 3 % 8]), skip="d") for i in range(4)]; f.box(D, 5.3, 7.6, 2.3, 2.62, -4.56, -4.5, PL("#e08a2a"), skip="b"); r.sign(f, 6.5, 2.46, -4.495, 1.6, .24, "FAST FOOD", "#e08a2a", "#ffffff")
    # 기둥 뒤 어두운 통로와 소화기
    r.rect(S, f, 6.4, TW0, YH, 2.5, ZB + .02, dkg, 1); r.side(S, f, 6.4, YH, 2.5, ZB, -5.4, dkg, 1); r.floor(C, f, 6.4, CX1, ZB, -5.4, 2.5, dk, up=False); r.floor(S, f, 6.4, GL, ZB, -5.4, YH, gfl); q = f.uv(7.95, ZB + .22); cone_(D, *q, YH + .03, .075, .075, .42, PL("#c02a22"), n=12); cone_(D, *q, YH + .45, .03, .02, .1, blk, n=8); f.box(D, 7.84, 8.06, YH, YH + .03, ZB + .11, ZB + .33, PL("#a82a22"), skip="d")
    r.rect(S, f, GL, TW0, 2.5, CE, ZB - .005, white, 1)
    # ── 표 기계 벽 ──
    z = ZB; r.rect(S, f, TW0, TW1, YH, 2.0, z, cream, 1); [f.box(D, x - .006, x + .006, YH + .08, 2.0, z, z + .006, PL("#bdb89f"), skip="") for x in (9.44, 10.44, 11.44, 12.38)]; [f.box(D, TW0, TW1, y - .005, y + .005, z, z + .006, PL("#bdb89f"), skip="lr") for y in (YH + .33, 1.72)]; f.box(D, TW0, TW1, YH, YH + .07, z, z + .03, sil2, skip="lrb"); f.box(D, TW0, TW1, 1.985, 2.01, z, z + .03, PL("#8d99a2"), skip="b"); r.rect(S, f, TW0, TW1, 2.0, CE, z - .005, white, 1); f.box(S, TW0 - .1, TW0, YH, 2.5, z - .3, z + .04, M("#dcd6bd", "panel"), skip="db")
    for k, x in enumerate((8.98, 9.92, 10.98, 11.92)):
        b = x - .45; a = x + .45; y0, y1 = YH + .33, 1.62 + .1; hd = "#a4649f" if k == 3 else "#2f55a4"; zf = z + .10
        f.box(S, b, a, y0, y1, z, zf, PL("#868d92"), top=PL("#9da3a7"), skip="b"); f.box(D, b + .02, a - .02, y1 - .12, y1 - .01, zf, zf + .02, PL(hd), skip="b"); r.sign(f, x, y1 - .065, zf + .024, .8, .09, "1회용 발매 · 교통카드 충전", hd, "#ffffff")
        f.box(D, b + .03, a - .03, y0 + .72, y1 - .13, zf, zf + .012, PL("#aeb4b8"), skip="b"); f.box(D, x - .16, x + .24, y1 - .46, y1 - .17, zf + .012, zf + .022, PL("#4b5258"), skip="b"); f.box(D, x - .13, x + .21, y1 - .44, y1 - .19, zf + .022, zf + .026, LIT("#c9dde2"), skip="b"); [f.box(D, b + .06, x - .19, y1 - .22 - .075 * i, y1 - .17 - .075 * i, zf + .012, zf + .016, PL(("#f0e7a8", "#f3f0e4", "#f0e7a8", "#dfe6ea")[i]), skip="b") for i in range(4)]
        f.box(D, b + .03, a - .03, y0 + .26, y0 + .70, zf, zf + .012, PL("#6c7379"), skip="b"); [f.box(D, x + u0, x + u1, y0 + v0, y0 + v1, zf + .012, zf + .035, PL(c), skip="b") for u0, u1, v0, v1, c in ((-.37, -.14, .5, .66, "#a92733"), (-.33, -.18, .55, .61, "#3a1316"), (-.1, .1, .5, .66, "#dd8a26"), (-.06, .06, .54, .62, "#3c2a12"), (.15, .36, .58, .67, "#33383d"), (.15, .36, .42, .5, "#33383d"), (-.16, .1, .3, .42, "#2b2f34"))]
        f.box(D, b + .01, a - .01, y0 - .0, y0 + .12, zf, zf + .05, PL("#b9a0bd") if k == 3 else PL("#a9afb3"), skip="b")
    f.box(D, 12.47, 12.60, 1.32, 1.62, z, z + .01, PL("#eef1f4"), skip="b"); f.box(D, 12.62, 12.84, 1.24, 1.60, z, z + .07, PL("#b8281f"), skip="b"); f.box(D, 12.66, 12.80, 1.40, 1.55, z + .07, z + .075, PL("#e7e3d6"), skip="b"); f.box(D, 12.86, 12.92, 1.28, 1.58, z + .02, z + .09, PL("#eceeee"), skip="b"); [f.box(D, 12.5, 12.84, y, y + .1, z, z + .008, PL("#7fb4d6"), skip="b") for y in (1.08, .95)]
    # 노선도 판(양 끝은 '표 사는 곳' 손 그림)
    y0, y1 = 2.02, 2.97; f.box(D, TW0, TW1, y0, y1, z, z + .05, PL("#f2f4f4"), skip="b"); zz = z + .052
    for x0, x1 in ((TW0, TW0 + .95), (TW1 - .95, TW1)):
        f.box(D, x0, x1, y0, y1, z + .05, zz + .004, PL("#2f7db3"), skip="b"); cx, cy, e = (x0 + x1) / 2, (y0 + y1) / 2, zz + .006; wt = PL("#f6f8f8")
        for a, b, c, d in ((-.38, .38, .36, .385), (-.38, .38, -.385, -.36), (-.385, -.36, -.385, .385), (.36, .385, -.385, .385)): f.box(D, cx + a, cx + b, cy + c, cy + d, e, e + .003, wt, skip="b")
        R_ = lambda px, py, a: (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a), e + .003)
        for px0, px1, py0, py1, an in ((-.13, .09, -.2, .05, .0), (-.13, -.085, .05, .22, .0), (-.072, -.027, .05, .25, .0), (-.014, .031, .05, .24, .0), (.044, .089, .05, .19, .0), (.05, .22, -.1, -.04, .75), (-.26, .05, -.10, .02, .32)): f.quad(D, [R_(px0, py0, an), R_(px1, py0, an), R_(px1, py1, an), R_(px0, py1, an)], wt)
        for u0, v0, u1, v1 in ((-.24, -.17, .03, -.08), (.03, -.08, -.0, .03), (-.0, .03, -.27, -.06), (-.27, -.06, -.24, -.17)): a, b = np.array([cx + u0, cy + v0]), np.array([cx + u1, cy + v1]); n_ = np.array([-(b - a)[1], (b - a)[0]]); n_ = n_ / np.linalg.norm(n_) * .007; q = [a - n_, b - n_, b + n_, a + n_]; f.quad(D, [(u, v, e + .0045) for u, v in q], PL("#2f7db3"))
    mx0, mx1 = TW0 + 1.0, TW1 - 1.0; LC = ("#24539c", "#3cb44a", "#ef7c1c", "#00a5de", "#996cac", "#cd7c2f", "#747f00", "#e6186c", "#f5a200", "#77c4a3"); R = np.random.default_rng(3)
    f.box(D, mx0, mx0 + .42, y0 + .05, y1 - .05, zz, zz + .002, PL("#e6ecf0"), skip="b"); lines(mx0 + .05, mx0 + .38, y0 + .3, y1 - .15, zz + .002, 11, "#93a2b0", ((mx0 + .05, mx0 + .1), (mx0 + .13, mx0 + .36)))
    def route(P, c):                                                                   # 노선도의 선 하나: 가로·세로·비스듬한 마디와 역 점
        for a, b in zip(P, P[1:]):
            a, b = np.array(a), np.array(b); d = b - a; l = np.linalg.norm(d); n_ = np.array([-d[1], d[0]]) / l * .0045; q = [a - n_, b - n_, b + n_, a + n_]; f.quad(D, [(u, v, zz + .003) for u, v in q], PL(c)); [f.box(D, *(lambda p: (p[0] - .007, p[0] + .007, p[1] - .007, p[1] + .007))(a + d * (i + .5) / max(1, int(l / .05))), zz + .003, zz + .005, PL("#ffffff"), skip="b") for i in range(int(l / .05))]
    W_, H_ = mx1 - mx0 - .55, y1 - y0 - .14; mp = lambda u, v: (mx0 + .5 + u * W_, y0 + .07 + v * H_)
    for k, P in enumerate((((.02, .25), (.3, .25), (.42, .5), (.52, .5), (.7, .9), (.98, .9)), ((.42, .5), (.42, .72), (.62, .72), (.62, .42), (.48, .42), (.42, .5)), ((.3, .92), (.44, .64), (.6, .5), (.74, .5), (.86, .3)), ((.56, .97), (.56, .5), (.5, .3), (.5, .04)), ((.1, .62), (.4, .62), (.6, .62), (.9, .62)), ((.3, .76), (.46, .76), (.64, .66), (.72, .66)), ((.5, .97), (.66, .78), (.66, .46), (.36, .36), (.22, .36)), ((.7, .6), (.7, .12), (.9, .12)), ((.16, .5), (.38, .5), (.44, .38), (.7, .38), (.8, .44)), ((.06, .14), (.3, .14), (.5, .2), (.8, .2), (.95, .32)))): route([mp(*q) for q in P], LC[k])
    for v in (.06, .2, .8, .94): route([mp(.02, v), mp(.16, v)], "#9aa7b2"); route([mp(.84, v), mp(.98, v)], "#9aa7b2")
    # ── 걸상 벽: 화강석, 알림판 넷, 비상벨, 긴 나무 걸상 ──
    gz_(TW1, BX, YH, GT, z + .02, 1); f.box(D, TW1, TW1 + .03, YH, GT, z, z + .04, jn, skip="b"); r.rect(S, f, TW1, BX, GT, CE, z + .01, white, 1); f.box(D, TW1, BX, GT, GT + .03, z, z + .035, PL("#c9cac5"), skip="b")
    zz = z + .024
    for k, x in enumerate((13.2, 13.84, 14.48, 15.12)):
        y0, y1 = 1.34, 2.2; board(x, x + .58, y0, y1, zz, ("#f2f5f7", "#51489a", "#e9edf1", "#eeeae2")[k]); e = zz + .031
        if k == 0: f.box(D, x, x + .58, y1 - .15, y1, e, e + .003, PL("#2f5fae"), skip="b"); lines(x + .04, x + .54, y0 + .12, y1 - .2, e, 15, "#8d9bb0", ((x + .04, x + .27), (x + .31, x + .54)))
        elif k == 1: f.box(D, x, x + .58, y0, y0 + .28, e, e + .003, PL("#63b04a"), skip="b"); disc(D, (x + .17, y0 + .5, e + .003), "z+", .1, PL("#e9e4f4"), 18); disc(D, (x + .41, y0 + .5, e + .003), "z+", .1, PL("#e9e4f4"), 18); f.box(D, x + .08, x + .5, y1 - .2, y1 - .1, e, e + .003, PL("#e9e4f4"), skip="b")
        elif k == 2: [(f.box(D, x + u - .075, x + u + .075, y0 + .08, y0 + .36, e, e + .003, PL(c), skip="b"), disc(D, (x + u, y0 + .43, e + .003), "z+", .055, PL("#e3b893"), 16)) for u, c in ((.2, "#2c3c5e"), (.38, "#5b86b4"))]; lines(x + .06, x + .44, y1 - .24, y1 - .06, e, 3, "#b0567a")
        else: [f.box(D, x + .09 + .22 * i, x + .24 + .22 * i, y0 + .42, y0 + .62, e, e + .003, PL("#8a8377"), skip="b") for i in range(2)]; [disc(D, (x + .13 + .16 * i, y0 + .2, e + .003), "z+", .045, PL("#8f8a80"), 14) for i in range(3)]; lines(x + .08, x + .5, y1 - .2, y1 - .07, e, 3, "#a9a498")
    f.box(D, 13.05, 13.5, 1.08, 1.28, zz, zz + .008, PL("#eef4f8"), skip="b"); f.box(D, 13.05, 13.5, 1.2, 1.28, zz + .008, zz + .01, PL("#3b7fc4"), skip="b"); f.quad(D, [(13.12, 1.135, zz + .011), (13.19, 1.11, zz + .011), (13.19, 1.16, zz + .011), (13.12, 1.135, zz + .011)], PL("#d8483c")); f.box(D, 13.19, 13.42, 1.125, 1.145, zz + .008, zz + .011, PL("#d8483c"), skip="b")
    f.box(D, 15.9, 16.1, 1.3, 1.9, zz, zz + .05, PL("#9ba1a4"), skip="b"); [disc(D, (16.0, y, zz + .056), "z+", q_, LIT("#e2382c"), 18) for y, q_ in ((1.8, .05), (1.44, .065))]; disc(D, (16.0, 1.44, zz + .054), "z+", .085, PL("#5e6468"), 18); f.box(D, 15.93, 16.06, 2.08, 2.22, zz, zz + .05, PL("#b8281f"), skip="b")
    wd = M("#8a4a26", "hwood"); f.box(S, 12.75, 17.0, YH + .41, YH + .49, ZB + .12, ZB + .58, wd, skip="")
    for x in (12.98, 14.6, 14.92, 16.75): f.box(S, x - .03, x + .03, YH, YH + .41, ZB + .15, ZB + .55, sil, skip="dt")
    for x in (13.7, 14.1, 15.65, 16.1, 16.55): [f.box(D, x - .016, x + .016, YH + .49, YH + .58, zc - .016, zc + .016, sil, skip="d") for zc in (ZB + .17, ZB + .5)]; f.box(D, x - .02, x + .02, YH + .57, YH + .6, ZB + .15, ZB + .52, sil, skip="")
    # ── 개찰구 안쪽: 모퉁이 벽 · 뒷벽과 유리문 둘 · 파란 띠 표지 · 높은 창 ──
    gx_(BX, ZK, ZB + .02, YH, GT, 1); r.side(S, f, BX, GT, CE, ZK, ZB + .01, white, 1)
    X = [BX, *[v for d in DOORS for v in d], NX]
    for a, b in zip(X[::2], X[1::2]): gz_(a, b, YH, 2.47, ZK, 1)
    gz_(BX, NX, 2.47, GT, ZK, 1, j=False); WN = (17.7, 20.0, 22.3); wy0, wy1 = 3.85, 5.55
    xs = [BX]; [xs.extend((c - .5, c + .5)) for c in WN]; xs.append(NX)
    for a, b in zip(xs[::2], xs[1::2]): r.rect(S, f, a, b, wy0, wy1, ZK, white, 1)
    r.rect(S, f, BX, NX, GT, wy0, ZK, white, 1); r.rect(S, f, BX, NX, wy1, CE, ZK, white, 1)
    for c in WN:
        f.box(S, c - .5, c + .5, wy0 - .03, wy0, ZK - .02, ZK + .06, PL("#e3e2da"), skip="b"); f.box(D, c - .06, c + .06, wy0, wy1, ZK - .12, ZK + .0, white, skip="b")
        for s_ in (-1, 1): a, b = sorted((c + s_ * .06, c + s_ * .5)); r.rect(D, f, a, b, wy0, wy1, ZK - .12, LIT("#dfeaf0"), 1); [f.box(D, u0, u1, v0, v1, ZK - .12, ZK - .08, PL("#9c8f78"), skip="b") for u0, u1, v0, v1 in ((a, a + .035, wy0, wy1), (b - .035, b, wy0, wy1), (a, b, wy0, wy0 + .035), (a, b, wy1 - .035, wy1), (a, b, wy0 + .6, wy0 + .63))]
    for c in (18.85, 21.15): f.box(S, c - .16, c + .16, GT, CE, ZK, ZK + .14, white, skip="bdt")                                       # 벽에서 조금 나온 기둥
    for a, b in DOORS:
        for x, s_ in ((a, 1), (b, -1)): r.side(S, f, x, YH, 2.47, ZO - .05, ZK, M("#a8aaa7", "fgran"), s_)
        r.floor(C, f, a, b, ZO - .05, ZK, 2.47, PL("#55585c"), up=False); f.box(S, a, b, 2.16, 2.47, ZK - .24, ZK - .1, dk, skip=""); [f.box(D, x - .035, x + .035, YH, 2.2, ZK - .24, ZK - .12, sil, skip="") for x in (a + .035, b - .035)]; f.box(D, a, b, 2.1, 2.17, ZK - .25, ZK - .1, sil, skip="")
        f.box(D, a, b, YH + .001, YH + .012, ZK - .26, ZK - .08, sil2, skip="d")
        for m, mp_ in ((r.openS, r.openP),): leaf(m, mp_, a + .08, ZK - .2, .05, -.96, 1.98); leaf(m, mp_, b - .08, ZK - .2, -.05, -.96, 1.98)
        for m, mp_ in ((r.shutS, r.shutP),): w = (b - a) / 2 - .09; leaf(m, mp_, a + .08, ZK - .18, w, 0, 1.98); leaf(m, mp_, b - .08, ZK - .18, -w, 0, 1.98)
    f.box(S, BX + .05, NX - .1, 2.45, 2.97, ZK, ZK + .13, PL(SKY[0]), skip="b"); [f.box(D, BX + .05, NX - .1, y, y + .03, ZK, ZK + .14, PL("#c9d3da"), skip="b") for y in (2.44, 2.95)]; zs = ZK + .134
    bare(f, 17.05, 2.71, zs, .5, .44, "↑", *SKY); disc(D, (17.55, 2.71, zs + .003), "z+", .2, PL("#1d3566"), 28); bare(f, 17.55, 2.71, zs + .006, .24, .3, "1", "#1d3566", "#ffffff"); bare(f, 18.35, 2.71, zs, 1.1, .42, "구로  서울역", *SKY, sub="방화역  소요산".replace("방화역", "청량리")); bare(f, 20.0, 2.71, zs, 1.5, .44, "타는 곳", *SKY, sub="Tracks"); bare(f, 22.0, 2.71, zs, 1.1, .42, "수원  원인재", *SKY, sub="왕십리  오이도"); disc(D, (22.72, 2.71, zs + .003), "z+", .18, PL("#f0b81e"), 28); bare(f, 22.72, 2.71, zs + .006, .3, .22, "수인·분당선", "#f0b81e", "#2a2410"); bare(f, 23.15, 2.71, zs, .42, .4, "→", *SKY)
    cx, cy = 19.75, 2.1; disc(D, (cx, cy, ZK + .05), "z+", .2, PL("#8e4327"), 30); disc(D, (cx, cy, ZK + .054), "z+", .165, PL("#f3efe2"), 30); [f.box(D, cx + .14 * math.sin(a) - .006, cx + .14 * math.sin(a) + .006, cy + .14 * math.cos(a) - .012, cy + .14 * math.cos(a) + .012, ZK + .054, ZK + .057, blk, skip="b") for a in [math.pi * i / 6 for i in range(12)]]; f.box(D, cx - .2, cx + .2, cy - .2, cy + .2, ZK, ZK + .002, PL("#8e4327"), skip="") if False else None
    for a, l, w in ((.9, .085, .009), (0.0, .125, .006)): u = np.array([math.sin(a), math.cos(a)]); n_ = np.array([-u[1], u[0]]) * w; c_ = np.array([cx, cy]); f.quad(D, [(*(c_ - u * .02 + n_), ZK + .059), (*(c_ - u * .02 - n_), ZK + .059), (*(c_ + u * l - n_), ZK + .059), (*(c_ + u * l + n_), ZK + .059)], blk)
    f.box(D, 19.55, 19.95, 1.5, 1.76, ZK + .004, ZK + .012, PL("#8cc3dd"), skip="b"); f.box(D, 19.55, 19.95, 1.72, 1.76, ZK + .012, ZK + .014, PL("#3b7fc4"), skip="b"); [disc(D, (19.63 + .12 * i, 1.61, ZK + .015), "z+", .04, PL("#f3e2d2"), 14) for i in range(3)]
    for x, y0, y1, c, t in ((22.62, .95, 1.62, "#e07a2c", "#4aa0c4"), (22.62, 1.72, 1.92, "#dfe9ef", "#3b7fc4")): f.box(D, x, x + .44, y0, y1, ZK + .004, ZK + .012, PL(c), skip="b"); f.box(D, x, x + .44, y1 - .07, y1, ZK + .012, ZK + .014, PL(t), skip="b"); lines(x + .05, x + .39, y0 + .05, y1 - .1, ZK + .012, 6 if y1 - y0 > .3 else 2, "#f7ead8" if y1 - y0 > .3 else "#9fb4c2")
    q = [(22.98, YH + .02, ZK + .5), (23.46, YH + .02, ZK + .32), (23.44, YH + 1.72, ZK + .12), (22.96, YH + 1.72, ZK + .3)]; f.quad(D, q, PL("#7fb53c")); f.quad(D, q[::-1], PL("#6a9a30"))                 # 구석에 세운 연두색 판
    # ── 북쪽 벽: 시각표 둘, 배관 상자 · 통로 어귀 ──
    gx_(NX, ZK, CW0, YH, GT, -1); r.side(S, f, NX, GT, CE, ZK, ZF, white, -1); gx_(NX, CW0, CW1, CH, GT, -1, j=False); gx_(NX, CW1, ZF, YH, GT, -1); [f.box(D, NX - .03, NX, GT, GT + .03, a, b, PL("#c9cac5"), skip="") for a, b in ((ZK, ZF),)]
    def nb(z0, z1, y0, y1, bg, rim="#c2c6c8"): f.box(D, NX - .025, NX, y0 - .03, y1 + .03, z0 - .03, z1 + .03, PL(rim), skip=""); f.box(D, NX - .032, NX - .025, y0, y1, z0, z1, PL(bg), skip="")
    nb(-6.75, -6.2, 1.3, 2.12, "#dfe3e4"); nb(-6.05, -5.42, 1.22, 2.2, "#eef3f7"); e = NX - .034
    for y in (1.92, 1.55): f.box(D, e, e + .002, y - .03, y + .05, -6.7, -6.25, PL("#3a3f46"), skip="")
    [f.box(D, e, e + .002, y, y + .025, -6.66, -6.25, PL("#aab2b8"), skip="") for y in np.arange(1.34, 1.9, .045)]; [f.box(D, e - .001, e + .002, y, y + .1, -6.74, -6.68, PL(c), skip="") for y, c in ((1.75, "#2f5fae"), (1.62, "#e0902c"), (1.42, "#2f5fae"))]
    f.box(D, e, e + .002, 2.06, 2.2, -6.05, -5.42, PL("#2f5fae"), skip=""); [f.box(D, e, e + .002, y, y + .018, a, b, PL("#93a3b8"), skip="") for y in np.arange(1.26, 2.02, .04) for a, b in ((-6.01, -5.76), (-5.72, -5.46))]
    f.box(S, NX - .2, NX, 3.05, 3.5, -7.85, -7.45, PL("#a9aca6"), skip=""); [bar(f.p(NX - .06, 3.5, zc), f.p(NX - .06, CE, zc), .045, PL("#8f938e")) for zc in (-7.75, -7.62)]; f.box(D, NX - .34, NX - .2, 3.3, 3.4, -7.55, -7.45, PL("#d9dcda"), skip="")
    gW = Fr(f.uv(0, 0), -f.n, f.t)                                                     # gW: 남쪽을 보는 판(북쪽 벽에 걸린 표지) — x = −z, 바깥 = −x
    gS = Fr(f.uv(0, 0), f.n, -f.t); f.box(D, NX - .14, NX, 2.5, 2.98, -3.05, -.75, PL(SKY[0]), skip=""); [f.box(D, NX - .15, NX, y, y + .03, -3.07, -.73, PL("#c9d3da"), skip="") for y in (2.49, 2.96)]
    bare(gS, -2.72, 2.74, -(NX - .145) + .0, .42, .4, "←", *SKY); disc(D, (NX - .147, 2.74, -2.25), "x-", .18, PL("#1d3566"), 26); bare(gS, -2.25, 2.74, -(NX - .15), .22, .28, "1", "#1d3566", "#ffffff"); bare(gS, -1.4, 2.74, -(NX - .145), 1.15, .4, "구로  서울역", *SKY, sub="청량리  소요산")
    # 통로: 골진 은색 천장과 네모난 형광등, 수인분당선 쪽 개찰구
    gx = lambda x, a, b, s_: gx_(x, a, b, YH, CH, s_); r.rect(S, f, NX, CEND, YH, CH, CW0, M("#9b9e9b", "fgran"), 1); r.rect(S, f, NX, CEND, YH, CH, CW1, M("#a3a5a2", "fgran"), -1); r.floor(C, f, NX, CEND, CW0, CW1, CH, M("#c5c9c9", "rib"), up=False)
    f.box(C, NX + .3, CEND, CH - .05, CH + .01, (CW0 + CW1) / 2 - .32, (CW0 + CW1) / 2 + .32, PL("#a8adae"), skip="t"); [f.box(C, x, x + .1, CH - .075, CH - .05, (CW0 + CW1) / 2 - .28, (CW0 + CW1) / 2 + .28, PL("#8c9294"), skip="t") for x in np.arange(NX + .4, CEND - .2, .26)]
    for x in np.arange(NX + .9, CEND - .5, 2.1): [lamp(x, CH, zc, .5, .16) for zc in (CW0 + .42, CW1 - .42)]
    f.box(S, NX + 1.5, NX + 2.5, YH, YH + 2.1, CW0, CW0 + .03, PL("#8d9294"), skip="b"); f.box(D, NX + 1.46, NX + 2.54, YH + 2.1, YH + 2.16, CW0, CW0 + .05, sil, skip="b"); f.box(S, NX + 2.9, NX + 4.1, YH + 1.1, YH + 2.1, CW0, CW0 + .02, PL("#5d6a70"), skip="b")
    f.box(D, 26.2, 26.24, .95, 1.75, CW1 - .6, CW1 - .1, PL("#e07a2c"), skip=""); f.box(S, 26.24, 26.3, YH, CH, CW1 - .62, CW1, M("#a3a5a2", "fgran"), skip="d")
    xg = 30.0; f.box(S, xg - .75, xg + .75, YH, YH + .95, CW1 - .72, CW1 - .5, sil, skip="d"); f.box(D, xg - .77, xg + .77, YH + .95, YH + 1.02, CW1 - .73, CW1 - .49, blu, skip=""); f.box(D, xg - .79, xg - .75, YH + .05, YH + .98, CW1 - .72, CW1 - .5, blu, skip=""); f.box(D, xg - .8, xg - .79, YH + .62, YH + .76, CW1 - .66, CW1 - .56, LIT("#39c46a"), skip=""); f.box(D, xg - .05, xg + .05, YH + .62, YH + .82, CW1 - 1.3, CW1 - .72, blk, skip="")
    for zc in (CW0 + .25, CW1 - .08): q = f.uv(xg - .4, zc); cone_(D, *q, YH, .035, .035, 1.1, sil, n=10)
    f.box(S, xg - .1, xg + .1, YH, YH + 1.3, CW0 + 1.0, CW0 + 1.14, PL("#c9ccc4"), skip="d"); f.box(D, xg - .104, xg - .1, YH + .95, YH + 1.2, CW0 + 1.02, CW0 + 1.12, PL("#c2402c"), skip=""); [f.box(D, xg - .02, xg + .02, YH + y, YH + y + .035, CW0 + .3, CW0 + 1.0, sil, skip="") for y in (.3, .6, .9)]; [f.box(D, xg - .015, xg + .015, YH + .3, YH + .93, zc, zc + .025, sil, skip="") for zc in np.arange(CW0 + .3, CW0 + 1.0, .17)]; f.box(D, xg - .03, xg - .02, YH + .6, YH + .95, CW0 + .35, CW0 + .95, PL("#3b7fc4"), skip="")
    f.box(D, xg + .6, xg + 1.9, CH - .42, CH - .12, CW1 - 1.3, CW1 - .25, PL(SKY[0]), skip="") if False else None
    r.side(D, f, CEND, YH, CH, CW0, CW1, LIT("#eef4f2"), -1); [f.box(D, CEND - .05, CEND, YH, CH, zc - .03, zc + .03, sil, skip="") for zc in (CW0 + .05, (CW0 + CW1) / 2, CW1 - .05)]; f.box(D, CEND - .05, CEND, 2.2, 2.26, CW0, CW1, sil, skip="")
    f.box(S, CEND - .08, CEND - .05, YH, 2.2, CW0, CW1, tagged(PL("#dfe9e6"), 89), skip="") if False else None
    # ── 개찰구: 파란 손잡이 기계 일곱 대, 넓은 칸의 파란 기둥 ──
    def cab(x, n):
        b = .13; f.box(S, x - b, x + b, YH, YH + .88, GZ0 + .06, GZ1 - .06, PL("#7f8385"), skip="dt"); f.box(S, x - b - .012, x + b + .012, YH + .88, YH + .96, GZ0 + .32, GZ1 - .32, blu, skip="d")
        for s_, e_ in ((1, GZ1), (-1, GZ0)):                                            # 양 끝: 은색 둥근 기둥 앞판과 비스듬한 파란 윗판
            zi = e_ - s_ * .32; f.box(S, x - b - .012, x + b + .012, YH, YH + .8, *sorted((e_, e_ - s_ * .08)), sil, skip="d"); q = [(x - b - .012, YH + .96, zi), (x + b + .012, YH + .96, zi), (x + b + .012, YH + .84, e_), (x - b - .012, YH + .84, e_)]; f.quad(D, q[::-1] if s_ > 0 else q, blu); [f.quad(D, (lambda t: t if (d > 0) == (s_ > 0) else t[::-1])([(x + d * (b + .012), YH + .78, zi), (x + d * (b + .012), YH + .78, e_), (x + d * (b + .012), YH + .84, e_), (x + d * (b + .012), YH + .96, zi)]), blu) for d in (-1, 1)]; f.box(D, x - b - .012, x + b + .012, YH + .78, YH + .84, *sorted((e_, e_ + s_ * .004)), blu, skip="")
            y = lambda t: YH + .96 - .12 * t + .006; zt = lambda t: zi + s_ * .32 * t; q = [(x - .09, y(.1), zt(.1)), (x + .09, y(.1), zt(.1)), (x + .09, y(.85), zt(.85)), (x - .09, y(.85), zt(.85))]; f.quad(D, q[::-1] if s_ > 0 else q, PL("#39424c")); q = [(x - .05, y(.5) + .004, zt(.5)), (x + .07, y(.5) + .004, zt(.5)), (x + .07, y(.8) + .004, zt(.8)), (x - .05, y(.8) + .004, zt(.8))]; f.quad(D, q[::-1] if s_ > 0 else q, PL("#c9d6d4")); q = [(x - .03, y(.86) + .004, zt(.86)), (x + .05, y(.86) + .004, zt(.86)), (x + .05, y(.92) + .004, zt(.92)), (x - .03, y(.92) + .004, zt(.92))]; f.quad(D, q[::-1] if s_ > 0 else q, LIT("#3fe07a"))
            f.box(D, x - .045, x + .045, YH + .3, YH + .5, *sorted((e_, e_ + s_ * .006)), blk, skip=""); f.box(D, x - .07, x + .07, YH + .56, YH + .72, *sorted((e_, e_ + s_ * .006)), PL("#2a5396"), skip=""); r.sign(f, x, YH + .64, e_ + s_ * .009, .13, .11, str(n), "#2a5396", "#ffffff", back=s_ < 0)
            q = [(x - .025, YH + .36, e_ + s_ * .008), (x + .025, YH + .36, e_ + s_ * .008), (x, YH + .44, e_ + s_ * .008), (x, YH + .44, e_ + s_ * .008)]; f.quad(D, q if s_ > 0 else q[::-1], LIT("#3fe07a" if s_ > 0 else "#e2482c"))
        for d in (-1, 1): f.box(D, *sorted((x + d * b, x + d * (b + .012))), YH + .28, YH + .72, GZ - .3, GZ + .3, PL("#2b2e31"), skip=""); f.box(D, *sorted((x + d * b, x + d * (b + .004))), YH + .2, YH + .206, GZ0 + .1, GZ1 - .1, PL("#6f7578"), skip=""); [f.box(D, *sorted((x + d * b, x + d * (b + .004))), YH, YH + .88, zc, zc + .006, PL("#6f7578"), skip="") for zc in (GZ - .52, GZ + .52)]
        za, zb_, yt = GZ0 + .36, GZ1 - .44, YH + 1.34                                   # 파란 손잡이 아치
        for zc in (za, zb_): f.box(S, x - .035, x + .035, YH + .95, yt - .06, zc - .03, zc + .03, blu, skip="dt")
        f.box(S, x - .035, x + .035, yt - .05, yt + .02, za + .03, zb_ - .03, blu, skip=""); [f.quad(D, q, blu) for s_, zc in ((1, zb_), (-1, za)) for q in ([(x + .035, yt - .06, zc + s_ * .03), (x + .035, yt + .02, zc - s_ * .03), (x - .035, yt + .02, zc - s_ * .03), (x - .035, yt - .06, zc + s_ * .03)][::-s_],)]; [f.quad(D, q if d > 0 else q[::-1], blu) for d in (-1, 1) for s_, zc in ((1, zb_), (-1, za)) for q in ([(x + d * .035, yt - .06, zc + s_ * .03), (x + d * .035, yt - .06, zc - s_ * .03), (x + d * .035, yt + .02, zc - s_ * .03)][::s_] + [(x + d * .035, yt + .02, zc - s_ * .03)] if False else [(x + d * .035, yt - .06, zc + .03), (x + d * .035, yt - .06, zc - .03), (x + d * .035, yt + .02 - (0 if s_ > 0 else .08), zc - .03), (x + d * .035, yt + .02 - (.08 if s_ > 0 else 0), zc + .03)],)]
        [f.box(D, *sorted((x + d * .035, x + d * .039)), yt - .045, yt + .005, za + .1, zb_ - .1, PL("#22262a"), skip="") for d in (-1, 1)]; f.box(D, x - .05, x + .05, yt + .02, yt + .05, za + .3, za + .5, PL("#eceeec"), skip="d")
    for i, x in enumerate(CAB): cab(x, 101 + i)
    px = 16.98; f.box(S, px - .09, px + .09, YH, YH + 1.38, GZ1 - .22, GZ1 - .02, PL("#b4babb"), skip="d"); f.box(D, px - .07, px + .07, YH + .78, YH + 1.24, GZ1 - .02, GZ1 - .012, PL("#c7392c"), skip="b"); f.box(D, px - .04, px + .04, YH + 1.08, YH + 1.16, GZ1 - .012, GZ1 - .008, PL("#2b2e31"), skip="b"); disc(D, (px, YH + .86, GZ1 - .006), "z+", .03, LIT("#3fe07a"), 14); [f.box(D, px - .07 + .09 * i, px - .01 + .09 * i, YH + 1.28, YH + 1.34, GZ1 - .02, GZ1 - .014, LIT("#8fd84a"), skip="b") for i in range(2)]
    bx = px + .22; f.box(S, bx - .1, bx + .1, YH, YH + 1.0, GZ1 - .5, GZ1 + .05, blu, skip="d"); f.box(S, bx - .1, bx + .1, YH + 1.0, YH + 1.04, GZ1 - .45, GZ1, blu, skip="d")      # 노약자·장애인 칸을 알리는 파란 상자
    for i in range(4):
        y = YH + .16 + i * .21; f.box(D, bx - .07, bx + .07, y, y + .15, GZ1 + .05, GZ1 + .053, PL("#f2f6fa"), skip="b"); f.box(D, bx - .06, bx + .06, y + .01, y + .14, GZ1 + .053, GZ1 + .055, blu, skip="b"); wt = PL("#f2f6fa"); disc(D, (bx + (.0, -.01, .0, .015)[i], y + .115, GZ1 + .057), "z+", .012, wt, 10); f.box(D, bx - .016, bx + .012, y + .05, y + .1, GZ1 + .055, GZ1 + .057, wt, skip="b")
        if i == 3: disc(D, (bx, y + .045, GZ1 + .057), "z+", .032, wt, 16, .022)
        else: f.box(D, bx - .014, bx - .004, y + .02, y + .05, GZ1 + .055, GZ1 + .057, wt, skip="b"); f.box(D, bx + .004, bx + .014, y + .02, y + .05, GZ1 + .055, GZ1 + .057, wt, skip="b"); i == 1 and f.box(D, bx + .028, bx + .034, y + .02, y + .08, GZ1 + .055, GZ1 + .057, wt, skip="b")
    def rail_(P, h=1.08, w=.05): [bar(f.p(a[0], YH + y, a[1]), f.p(b[0], YH + y, b[1]), w if y > .9 else .035) for a, b in zip(P, P[1:]) for y in (h, h * .62, .14)]; [bar(f.p(x, YH, z), f.p(x, YH + h, z), w) for x, z in P]
    rail_([(BX + .1, GZ1 - .2), (px - .12, GZ1 - .2)]); rail_([(BX + .1, GZ1 - .2), (BX + .1, GZ0 + .1)])
    f.box(S, px - .05, px + .05, YH, YH + .92, GZ0 + .2, GZ1 - .3, PL("#7f8385"), skip="d"); f.box(D, px + .05, CAB[0] - .13, YH + .3, YH + .86, GZ - .03, GZ + .03, tagged(PL("#bcd0d4"), 60), skip="") if False else None
    for y in (.35, .6, .85): f.box(D, px + .05, CAB[0] - .14, YH + y, YH + y + .03, GZ - .015, GZ + .015, sil, skip="")                       # 넓은 칸을 막은 여닫이 살
    f.box(S, CAB[-1] + .13, NX, YH, YH + .9, GZ - .04, GZ + .04, PL("#8b9194"), skip="d")
    # ── 점자블록 ──
    yel = PL("#c58f2c"); dots = lambda x0, x1, z0, z1, y=YH + .010: (r.floor(D, f, x0, x1, z0, z1, y, yel), [f.box(D, a, b, y, y + .004, c, d, PL("#b27f22"), skip="d") for a, b, c, d in ([(x0 + .03, x1 - .03, z_, z_ + .03) for z_ in np.arange(z0 + .03, z1 - .03, .075)] if x1 - x0 > z1 - z0 else [(x_, x_ + .03, z0 + .03, z1 - .03) for x_ in np.arange(x0 + .03, x1 - .03, .075)])])
    dots(12.45, 12.75, -5.75, -2.75); dots(12.0, 12.45, -5.75, -5.45); dots(10.55, 20.1, -2.75, -2.45); dots(10.55, 10.85, -2.45, -.45); dots(19.8, 20.1, -4.1, -2.75); r.floor(D, f, 19.65, 20.25, -4.7, -4.1, YH + .010, yel); [f.box(D, 19.7 + .09 * i, 19.74 + .09 * i, YH + .010, YH + .016, -4.66 + .09 * j, -4.62 + .09 * j, PL("#b27f22"), skip="d") for i in range(6) for j in range(6)]; dots(20.1, 23.6, -3.9, -3.6) if False else None
    # ── 천장과 등 ──
    r.floor(C, f, GL, NX, ZB, ZF, CE, white, up=False); r.floor(C, f, BX, NX, ZK, ZB, CE, white, up=False); [lamp(x, CE, z_) for x in np.arange(9.4, 23.0, 2.3) for z_ in (-1.9, -4.3)]; [lamp(x, CE, -6.9) for x in (18.0, 20.0, 22.0)]
    # 앞벽 위쪽 긴 창(바깥의 창 띠와 같은 자리)
    for x in np.arange(GL + .35, 21.4, 1.425): r.rect(D, f, x, x + 1.1, 4.4, CE - .1, ZF - .012, LIT("#dbe6ec"), -1); [f.box(D, a, b, c, d, ZF - .05, ZF - .01, PL("#d8d9d4"), skip="") for a, b, c, d in ((x - .04, x, 4.36, CE - .06), (x + 1.1, x + 1.14, 4.36, CE - .06), (x, x + 1.1, 4.36, 4.4), (x + .53, x + .57, 4.4, CE - .1), (x, x + 1.1, 5.2, 5.23))]
    # 앞벽 안쪽 안내판(검은 테의 파란 판)과 쓰레기통
    f.box(S, 21.2, 22.0, YH + .35, YH + 1.95, ZF - .16, ZF - .04, blk, skip="b"); r.rect(D, f, 21.27, 21.93, YH + .45, YH + 1.88, ZF - .164, LIT("#4b93c4"), -1); r.rect(D, f, 21.33, 21.87, YH + .6, YH + 1.55, ZF - .168, LIT("#e4eef3"), -1); f.box(S, 21.15, 22.05, YH, YH + .35, ZF - .3, ZF - .04, blk, skip="d")
    for x, c in ((14.1, "#4f86c0"), (14.62, "#8a9094")): f.box(S, x - .22, x + .22, YH, YH + .82, ZF - .44, ZF - .04, PL(c), skip="d"); f.box(D, x - .23, x + .23, YH + .82, YH + .88, ZF - .45, ZF - .03, PL("#6c7276"), skip="d"); f.box(D, x - .12, x + .12, YH + .62, YH + .72, ZF - .445, ZF - .44, blk, skip="")
    for n, x, zc in (("ic-front", 10.7, 1.9), ("ic-hall", 12.5, -3.4), ("ic-gate", 20.1, -4.2), ("ic-in", 19.8, -7.6)): r.spots[n] = [round(float(v), 2) for v in f.p(x, YH + .05, zc)]
    return r
def box_(u0, u1, v0, v1, y0, y1, **k): return dict(at=[round(float(v), 2) for v in FI.uv((u0 + u1) / 2, (v0 + v1) / 2)], dir=[round(float(v), 5) for v in T_], half=[round((u1 - u0) / 2, 2), round((v1 - v0) / 2, 2)], y=[round(y0, 2), y1], o=[round(float(v), 3) for v in A_], cam=[u0, u1, v0, v1], **k)
BOX = [box_(4.9, CEND, ZK - .02, ZF + .02, YH - .1, CE + .05, day=.10, indoor=1, rooms=[[GL, NX, ZB, 2.5, -9], [BX, NX, ZK - .2, ZB + .1, -9], [NX - .2, CEND, CW0, CW1, -9]])]
def carve():
    """지금 모형에서 비워 낼 자리 [원점, x 쪽, 상자(x0, x1, y0, y1, z0, z1)]: 광장 쪽 문 · 승강장 쪽 문 둘 · 북쪽 통로가 지나는 벽"""
    e = .02; L = [(8.1, 13.3, YH - .02, HEAD, -.5, .24), *[(a, b, YH - .02, 2.47, ZO - .25, ZK - .0) for a, b in DOORS], (NX - .1, CEND + .2, YH - .02, CH + .1, CW0 - .05, CW1 + .06)]
    return [[round(float(v), 4) for v in q] for q in L]
if __name__ == "__main__":
    import incheon_platform as IP
    r = hall(); pG, pD = Mesh(), Mesh(); trees = IP.platform(pG, pD); sky = Sky(*[v for v in (-110., -75., -70., -15.)], .6) if False else Sky(-110, -75, -70, -15, .6); sky.ground(lambda x, z: np.zeros_like(np.asarray(x, float)) - 5.); packs, nodes = [], []
    n = {k: pack_mesh(m, sky, 75 if k[:4] == "plat" else 400, name, packs, nodes) for k, (m, name) in dict(S=(r.S, "town-solid-room"), D=(r.D, "town-nowalk-room-detail"), C=(r.C, "town-nowalk-room-ceil"), P=(r.P, "town-room-pane"), shutS=(r.shutS, "town-shut-incheon"), shutP=(r.shutP, "town-shut-incheon-pane"), openS=(r.openS, "town-nowalk-open-incheon"), openP=(r.openP, "town-nowalk-open-incheon-pane"), platS=(pG, "town-nowalk-far-icp"), platD=(pD, "town-nowalk-fine-icp")).items()}
    def man(x, z, y, face, shirt, pants, hair, skin, style, k=1.0, skirt=0, cap=None, seat=0): q = FI.p(x, y, z); d = FI.n * face; return [seat, *[round(float(v), 2) for v in q], round(math.atan2(-d[1], d[0]), 3), k, "0_0", shirt, pants, hair, skin, style, 1, skirt, None, cap, 0, None, None, None]
    SEAT = YH + .49; people = [man(13.24, ZB + .34, SEAT, 1, "#35506b", "#2c2e34", "#1f1c1a", "#e8b88f", "short", seat=1), man(14.88, ZB + .34, SEAT, 1, "#b0574a", "#4a4f58", "#5a544e", "#e2b08a", "bun", seat=1), man(10.0, ZB + .78, YH, -1, "#d9c27a", "#39485c", "#241f1c", "#e8b88f", "long"), man(19.1, -1.5, YH, -1, "#6a8f7a", "#33363c", "#1f1c1a", "#dfae86", "short")]      # 걸상에 앉은 둘, 표 기계 앞, 표지를 보는 사람
    ex = {"people": people, "signs": r.signs, "spots": r.spots, "hall": BOX, "carve": [{"o": [float(v) for v in A_], "t": [round(float(v), 6) for v in T_], "box": carve(), "wipe": [round(v, 3) for v in (4.9, CEND, ZK, ZF, NX)]}, {"o": [round(float(v), 4) for v in IP.P0], "t": [round(float(v), 6) for v in IP.U_], "box": [list(q) for q in IP.CARVE], "all": 1}], "foliage": {"trees": trees, "bushes": []}, "openFence": [[*[round(float(v), 2) for v in FI.uv(29.1, CW0)], *[round(float(v), 2) for v in FI.uv(29.1, CW1)], YH - .2, YH + 1.1]], "shutFence": [[*[round(float(v), 2) for v in FI.uv(a, -.1)], *[round(float(v), 2) for v in FI.uv(b, -.1)], YH - .2, YH + 7.5] for a, b in ((7.7, 13.6),)]}
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "walk", "incheon-hall.glb"); _write_packed(out, "incheon hall", packs, nodes, list(range(len(nodes))), ex); print("저장", os.path.getsize(out) // 1024, "KB", n, "간판", len(r.signs))
