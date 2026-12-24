"""인천항 갑문 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님)

걸어 보기(walk-3d.js)에서 갑문 둘레 콘크리트 마당을 걷고, 큰 배가 '물 엘리베이터'를 지나는 모습을 보거나 직접 타 봐요.
  - 배치: OpenStreetMap(© OpenStreetMap contributors, ODbL) 갑문 선분 8개(way 124095639~124095648)와 관제타워 자리.
    큰 갑거(폭 약 36 m)는 관제타워 남쪽, 작은 갑거(폭 약 17 m)는 북쪽, 갑거마다 바다 쪽·항구 쪽에 문이 두 겹씩 있어요.
  - 모양: 사진(위키미디어 공용 'USS Pinckney … pulls into a lock gate'(미 해군, 퍼블릭 도메인)·'인천항 갑문.jpg')을 보고 따랐어요 —
    젖은 아랫부분이 짙은 갑거 벽, 검은 방충재, 계선주, 섬 가운데 흰 관제타워(위가 넓은 여러 층 관제실), 옆으로 미끄러져 벽 속 문집으로 들어가는
    롤링 게이트(미닫이 문), 문 기계실(초록 지붕), 옅은 초록 울타리.
  - 물 높이: 안쪽 항구(내항)는 늘 높게, 바깥 바다는 썰물이라 낮게(약 5.75 m 차이). 갑거 물이 오르내리며 배를 올리고 내려요.
  - 둘레(월미도 섬·월미산·건물·바다열차·내항의 배와 크레인)는 tools/make_walk_seatrain.py 와 같은 자료·같은 좌표 (보기만).
    갑문 마당 안의 지도 땅·건물은 이 장면이 새로 그려요. 바깥 바닷가에는 썰물 갯벌을 깔았어요.
치수(문 두께·벽 높이·배 크기)와 갑문 한 바퀴 시간표는 어림값이에요.
좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 원점은 바다열차 장면과 같은 월미공원역.
사용: python tools/make_walk_lock.py assets/walk/lock.glb   (움직이는 조각은 같은 폴더의 lock-movers.glb)
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import make_walk_seatrain as E
sys.argv = _argv
from glbkit import Mesh, hexcol, blob, tree as _tree
from harbor_props import Local, car_carrier, tug
from walkkit import Rand, crowd_person, bench, tuft, place, car as car_mesh, cloth_flag, taegukgi, shade, tint
from figures import standing_person, SKIN, HAIR
import harbor_props as HP
from shapely.geometry import Polygon, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep

H = hexcol
TH = math.radians(12.7)                                   # 갑거 방향: 동쪽에서 남쪽으로 약 13°
CT, ST = math.cos(TH), math.sin(TH)
OX, OZ = (float(v) for v in E.W.P(126.602122, 37.465636))  # 관제타워 (OSM)
def L(u, v): return (OX + u * CT - v * ST, OZ + u * ST + v * CT)
def Lp(u0, v0, u1, v1): return Polygon([L(u0, v0), L(u1, v0), L(u1, v1), L(u0, v1)])
TOP, IN, OUT, FLOOR = 1.2, -0.75, -6.5, -13.0             # 갑문 마당 · 내항 물 · 바깥 바다(썰물) · 갑거 바닥
BIG = dict(v0=5.5, v1=41.5, gates=(-138.2, -109.3, 169.4, 235.9), dirn=1)     # 큰 갑거: 문은 남쪽 문집으로
SMALL = dict(v0=-34.0, v1=-17.0, gates=(-135.5, -109.4, 71.6, 123.9), dirn=-1)  # 작은 갑거: 문은 북쪽 문집으로
GT = 6.0                                                  # 문 두께
for C_ in (BIG, SMALL):
    C_["w"] = C_["v1"] - C_["v0"]; C_["vc"] = (C_["v0"] + C_["v1"]) / 2; C_["gl"] = C_["w"] + 4.0
    C_["pit"] = [(g - GT / 2 - 1.0, g + GT / 2 + 1.0) for g in C_["gates"]]
    C_["pv"] = (C_["v1"], C_["v1"] + C_["gl"] + 2.0) if C_["dirn"] > 0 else (C_["v0"] - C_["gl"] - 2.0, C_["v0"])
ZONE = Lp(-190, -80, 290, 150)
K = {k: H(v) for k, v in dict(con="#9e9c94", con2="#8f8d85", con3="#aeaca3", wet="#5d655b", wet2="#3e4741", line="#e8c33a", white="#f4f3ee",
     fence="#9cc8b6", steel="#41474d", steel2="#5b6167", grate="#72777b", fender="#26282a", bollard="#3d4448", green="#4f9a6a",
     house="#e7e2d6", glass="#2f4f5f", water="#3f7f8e", mud="#6e6656", mud2="#5b5547", red="#c8463a").items()}

# ── 둘레: 갑문 마당 안의 지도 땅·건물은 빼요 ────────────────────────────────
def cut(mesh, poly):
    pp = prep(poly); out = Mesh()
    for t in range(0, len(mesh.i), 3):
        q = [np.asarray(mesh.p[mesh.i[t + j]], float) for j in range(3)]; c = (q[0] + q[1] + q[2]) / 3
        if pp.contains(Point(float(c[0]), float(c[2]))): continue
        n = len(out.p); out.p += q; out.c += [mesh.c[mesh.i[t + j]] for j in range(3)]; out.i += [n, n + 1, n + 2]
    return out
land_cut = cut(E.land, ZONE); sc_cut = cut(E.sc, ZONE)
E.tick("cut env")

# ── 갑문 마당(걷는 곳) ─────────────────────────────────────────────────────
strips = [Lp(-185, -17, 252, 5.5), Lp(-185, 41.5, 252, 60), Lp(-185, -60, 140, -34)]
holes = [Lp(-400, BIG["v0"], 400, BIG["v1"]), Lp(-400, SMALL["v0"], 400, SMALL["v1"])]
for C_ in (BIG, SMALL):
    for a, b in C_["pit"]: holes.append(Lp(a, C_["pv"][0], b, C_["pv"][1]))
DECK = unary_union([E.LAND.intersection(ZONE)] + strips).difference(unary_union(holes)).buffer(0)
DECK = unary_union([g for g in getattr(DECK, "geoms", [DECK]) if g.area > 400])
W, V = Mesh(), Mesh()
def deck_col(x, z, y):
    n = 0.5 + 0.5 * math.sin(x * 0.21 + z * 0.17) * math.sin(x * 0.05 - z * 0.08)
    return HP_mix(K["con"], K["con3"], n)
def HP_mix(a, b, t): return tuple(float(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))
E.fill(W, DECK, 12.0, lambda x, z: TOP, deck_col)
# 벽: 마당 가장자리마다 갑거 바닥까지 (위는 마른 콘크리트, 물이 오르내리는 곳은 젖어 짙고, 아래는 더 짙게)
BANDS = [(TOP, IN + 0.4, K["con2"]), (IN + 0.4, OUT - 0.2, K["wet"]), (OUT - 0.2, FLOOR, K["wet2"])]
EDGES = []
for pg in getattr(DECK, "geoms", [DECK]):
    for ring in [pg.exterior] + list(pg.interiors):
        cs = list(ring.coords)
        for (x0, z0), (x1, z1) in zip(cs[:-1], cs[1:]):
            if math.hypot(x1 - x0, z1 - z0) < 0.05: continue
            EDGES.append(((x0, z0), (x1, z1)))
            for ya, yb, col in BANDS:
                V.quad(np.array([x0, ya, z0]), np.array([x1, ya, z1]), np.array([x1, yb, z1]), np.array([x0, yb, z0]), col)
            V.beam((x0, TOP - 0.05, z0), (x1, TOP - 0.05, z1), 0.35, 0.12, K["con3"])          # 갓돌
V.quad(np.array([*L(-200, -90)][:1] + [FLOOR] + [L(-200, -90)[1]]), np.array([L(300, -90)[0], FLOOR, L(300, -90)[1]]),
       np.array([L(300, 160)[0], FLOOR, L(300, 160)[1]]), np.array([L(-200, 160)[0], FLOOR, L(-200, 160)[1]]), K["wet2"])
E.tick("deck")

S = Local(V, OX, OZ, -TH)                                  # 갑문 좌표(u = 갑거 방향, v = 가로)로 그려요
SW = Local(W, OX, OZ, -TH)                                 # 걷는 쪽(부딪히는 벽)
# 갑거 가장자리: 방충재·계선주·난간·사다리
def chamber_edge(v, sgn, u0, u1, skip):
    for u in np.arange(u0 + 6, u1 - 4, 11.0):
        if any(a - 2 < u < b + 2 for a, b in skip): continue
        c = (u, v + sgn * 0.45)
        for k in range(3): S.box(u, TOP - 3.4 + k * 1.05, v + sgn * 0.45, 0.9, 0.95, 0.8, K["fender"])          # 고무 방충재
    for u in np.arange(u0 + 10, u1 - 6, 24.0):
        if any(a - 3 < u < b + 3 for a, b in skip): continue
        S.box(u, TOP, v - sgn * 1.4, 0.7, 0.55, 0.7, K["bollard"]); S.box(u, TOP + 0.55, v - sgn * 1.4, 1.0, 0.2, 1.0, K["bollard"])   # 계선주
    posts = [u for u in np.arange(u0 + 2, u1 - 1, 3.0) if not any(a - 1.5 < u < b + 1.5 for a, b in skip)]
    for u in posts: S.box(u, TOP, v - sgn * 0.7, 0.09, 1.05, 0.09, K["line"])
    for a, b in zip(posts[:-1], posts[1:]):
        if b - a > 3.5: continue
        for y in (0.55, 1.05): S.beam((a, TOP + y, v - sgn * 0.7), (b, TOP + y, v - sgn * 0.7), 0.05, 0.05, K["line"])
    for u in np.arange(u0 + 30, u1 - 10, 45.0):                                                   # 사다리
        if any(a - 3 < u < b + 3 for a, b in skip): continue
        for du in (-0.3, 0.3): S.beam((u + du, TOP, v + sgn * 0.05), (u + du, FLOOR + 2, v + sgn * 0.05), 0.07, 0.07, K["line"])
    S.box((u0 + u1) / 2, TOP + 0.005, v - sgn * 1.0, u1 - u0 - 4, 0.01, 0.18, K["line"])               # 노란 안전선
for C_, ue in ((BIG, 252.0), (SMALL, 252.0)):
    for v, sgn in ((C_["v0"], -1), (C_["v1"], 1)):
        on_pit = (C_["dirn"] > 0 and v == C_["v1"]) or (C_["dirn"] < 0 and v == C_["v0"])
        u_end = 140.0 if (C_ is SMALL and v == SMALL["v0"]) else ue
        chamber_edge(v, -sgn, -185.0, u_end, C_["pit"] if on_pit else [])                                # sgn: 물 쪽(+v 또는 -v)
# 갑문 바다 쪽 끝: 마당이 바다와 만나는 세 자리에도 난간
for va, vb in ((-59.2, -35.0), (-16.0, 4.6), (42.4, 59.2)):
    ps = [va + (vb - va) * k / round((vb - va) / 2.6) for k in range(round((vb - va) / 2.6) + 1)]
    for v in ps: S.box(-184.2, TOP, v, .09, 1.05, .09, K["line"])
    for y in (.55, 1.05): S.beam((-184.2, TOP + y, va), (-184.2, TOP + y, vb), .05, .05, K["line"])
# 항구 쪽 끝과 그 밖에 물과 만나는 마당 가장자리: 난간(갑거 벽·문집·바깥 울타리가 맡지 않는 자리)
_pits = unary_union([Lp(a - 1, C_["pv"][0] - 1, b + 1, C_["pv"][1] + 1) for C_ in (BIG, SMALL) for a, b in C_["pit"]])
for (x0, z0), (x1, z1) in EDGES:
    e0, e1 = np.array([x0, z0]), np.array([x1, z1]); Le = float(np.linalg.norm(e1 - e0)); mm = (e0 + e1) / 2; du, dz_ = mm[0] - OX, mm[1] - OZ; um, vm = du * CT + dz_ * ST, -du * ST + dz_ * CT
    if Le < 1.2 or ZONE.exterior.distance(Point(*mm)) < 1.5 or _pits.contains(Point(*mm)) or um < -183 or any(abs(vm - q) < .8 and um < (140 if q == SMALL["v0"] else 252) - 2 for q in (BIG["v0"], BIG["v1"], SMALL["v0"], SMALL["v1"])): continue
    nn = np.array([-(e1 - e0)[1], (e1 - e0)[0]]) / Le; nn = nn if DECK.contains(Point(*(mm + nn * .8))) else -nn; a0, a1 = e0 + nn * .6, e1 + nn * .6; q = max(1, int(round(Le / 2.6)))
    for k in range(q + 1): p = a0 + (a1 - a0) * k / q; V.box((p[0], TOP, p[1]), (.09, 1.05, .09), K["line"], yaw=-TH)
    for y in (.55, 1.05): V.beam((a0[0], TOP + y, a0[1]), (a1[0], TOP + y, a1[1]), .05, .05, K["line"])
# 문집(구덩이) 둘레 난간
for C_ in (BIG, SMALL):
    for a, b in C_["pit"]:
        v0, v1 = C_["pv"]; far = v1 if C_["dirn"] > 0 else v0
        for (ua, va), (ub, vb) in (((a - 0.6, v0), (a - 0.6, v1)), ((b + 0.6, v0), (b + 0.6, v1)), ((a - 0.6, far + 0.6 * C_["dirn"]), (b + 0.6, far + 0.6 * C_["dirn"]))):
            n = max(1, int(math.hypot(ub - ua, vb - va) / 2.5))
            for k in range(n + 1):
                p = (ua + (ub - ua) * k / n, vb * 0 + va + (vb - va) * k / n); S.box(p[0], TOP, p[1], 0.09, 1.1, 0.09, K["line"])
            for y in (0.55, 1.1): S.beam((ua, TOP + y, va), (ub, TOP + y, vb), 0.05, 0.05, K["line"])
        for k in range(int(C_["gl"] / 2)):                                                     # 문 레일
            vv = v0 + 1 + k * 2
            for uu in (a + 0.8, b - 0.8): S.box(uu, FLOOR + 0.2, vv, 0.4, 0.3, 1.8, K["steel2"])
# 물 높이 눈금판 (섬 벽, 큰 갑거 쪽): 1 m 마다 흰·검, 5 m 마다 빨강
for k, y in enumerate(np.arange(FLOOR + 1, TOP, 1.0)):
    S.box(32.0, y, BIG["v0"] + 0.06, 1.2, 1.0, 0.1, K["red"] if k % 5 == 4 else (K["white"] if k % 2 else K["fender"]))
for k, y in enumerate(np.arange(FLOOR + 1, TOP, 1.0)):                                                    # 같은 눈금을 건너편 벽에도 크게: 섬에서 마주 보고 세어 봐요
    S.box(28.0, y, BIG["v1"] - 0.08, 3.0, 1.0, 0.12, K["red"] if k % 5 == 4 else (K["white"] if k % 2 else K["fender"]))
E.tick("edges")

# ── 관제타워(섬 가운데)·사무동·문 기계실 ───────────────────────────────────
def octa(ss, cx, cz, r, y0, y1, col, top=None, n=8):
    ring = [(cx + r * math.cos(2 * math.pi * (k + 0.5) / n), cz + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]
    ss.prism(ring, y0, y1, col, top=top)
def octa_band(ss, cx, cz, r0, y0, r1, y1, col, n=8):
    for k in range(n):
        a0, a1 = 2 * math.pi * (k + 0.5) / n, 2 * math.pi * (k + 1.5) / n
        ss.quad((cx + r0 * math.cos(a0), y0, cz + r0 * math.sin(a0)), (cx + r0 * math.cos(a1), y0, cz + r0 * math.sin(a1)),
                (cx + r1 * math.cos(a1), y1, cz + r1 * math.sin(a1)), (cx + r1 * math.cos(a0), y1, cz + r1 * math.sin(a0)), col)
TX, TV = 0.0, -5.75
SIGNS = []
def usign(u, v, y, w, h, t_, s_="", yaw=0.0, bg="#f4efe2", fg="#22303c", edge="#2f6fa8", off=0.05):
    """갑문 좌표 (u, v)에 붙이는 글자판. yaw(도): 0 = +v(남쪽) 을 봄, 90 = +u(항구 쪽)."""
    a = math.radians(yaw) - TH; x, z = L(u, v); SIGNS.append({"t": t_, "s": s_, "at": [round(x + math.sin(a) * off, 3), round(y, 3), round(z + math.cos(a) * off, 3)], "yaw": round(a, 4), "w": w, "h": h, "bg": bg, "fg": fg, "edge": edge})
WT, WT2 = H("#eceee9"), H("#d5dad7")
def frustum(ss, cx, cz, a0, y0, a1, y1, col, cut0=0.22, cut1=0.22):
    """모서리를 깎은 네모가 위로 갈수록 넓어지는 몸통."""
    def ring(a, cut): c = a * cut; return [(cx - a + c, cz - a), (cx + a - c, cz - a), (cx + a, cz - a + c), (cx + a, cz + a - c), (cx + a - c, cz + a), (cx - a + c, cz + a), (cx - a, cz + a - c), (cx - a, cz - a + c)]
    r0, r1 = ring(a0, cut0), ring(a1, cut1)
    for k in range(8): q = (k + 1) % 8; ss.quad((r0[k][0], y0, r0[k][1]), (r0[q][0], y0, r0[q][1]), (r1[q][0], y1, r1[q][1]), (r1[k][0], y1, r1[k][1]), col if k % 2 == 0 else shade(col, .06))
    return r1
SW.box(TX, TOP, TV, 6.6, 12.0, 6.6, WT)                                                                 # 기둥 아래
S.box(TX, TOP, TV, 7.6, 1.0, 7.6, H("#8d8a82"))
for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                                        # 기둥 창과 문
    for k in range(4): S.box(TX + sx * 3.32, TOP + 2.6 + k * 2.4, TV + sz * 3.32, .07 if sx else .9, 1.5, .9 if sx else .07, H("#2a4356"))
S.box(TX + 3.34, TOP + 1.0, TV - 1.6, .08, 2.3, 1.3, H("#5b6d78"))
frustum(S, TX, TV, 3.3, TOP + 12.0, 6.1, TOP + 21.5, WT); r_ = frustum(S, TX, TV, 6.1, TOP + 21.5, 6.3, TOP + 23.4, WT)
for k, f in enumerate((.20, .42, .64, .86)):                                                             # 넓어지는 몸통의 작은 창 줄
    a = 3.3 + 2.8 * f; y = TOP + 12.0 + 9.5 * f
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for q in np.arange(-a * .55, a * .56, a * .55): S.box(TX + sx * (a + .04) + (0 if sx else q), y - .5, TV + sz * (a + .04) + (0 if sz else q), .10 if sx else .8, 1.0, .8 if sx else .10, H("#2a4356"))
MUR = [H(c) for c in ("#e98aa0", "#f3c14b", "#6fb7d6", "#7fbf7a", "#b79ad6", "#f08a4b")]; mr = Rand(9)      # 벽에 그린 꽃·물결 그림(어림)
for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    for k in range(26):
        f = mr.u(.02, .96); a = 3.3 + 2.8 * f; q = mr.u(-a * .8, a * .8); y = TOP + 12.0 + 9.5 * f; r = mr.u(.18, .46); col = mr.pick(MUR)
        if min(abs(f - g_) for g_ in (.20, .42, .64, .86)) < .07: continue
        for j in range(6):
            a0, a1 = 2 * math.pi * j / 6, 2 * math.pi * (j + 1) / 6; e = a + .05; pt = lambda an, rr: (TX + sx * (e + math.sin(an) * rr * .29) + (0 if sx else q + math.cos(an) * rr), y + math.sin(an) * rr, TV + sz * (e + math.sin(an) * rr * .29) + (0 if sz else q + math.cos(an) * rr))
            S.tri(pt(0, 0), pt(a0, r), pt(a1, r), col)
S.box(TX, TOP + 23.4, TV, 13.4, .35, 13.4, WT2)
octa_band(S, TX, TV, 6.0, TOP + 23.75, 6.8, TOP + 26.6, H("#27414f"))                                     # 비스듬한 유리 관제실
for k in range(24):
    a = 2 * math.pi * k / 24; S.beam((TX + 6.0 * .97 * math.cos(a), TOP + 23.75, TV + 6.0 * .97 * math.sin(a)), (TX + 6.8 * .985 * math.cos(a), TOP + 26.6, TV + 6.8 * .985 * math.sin(a)), .14, .14, WT)
S.box(TX, TOP + 26.6, TV, 14.0, 1.7, 14.0, H("#1f56a0"), top=WT2)                                       # 'PORT OF INCHEON' 파란 띠
for yw, du, dv in ((0, 0, 7.0), (90, 7.0, 0), (180, 0, -7.0), (270, -7.0, 0)): usign(TX + du, TV + dv, TOP + 27.45, 12.6, 1.35, "PORT OF INCHEON", "", yw, "#1f56a0", "#ffffff", "#1f56a0")
S.box(TX, TOP + 28.3, TV, 6.0, 1.6, 6.0, WT)
for (a, b) in zip([(-6.6, -6.6), (6.6, -6.6), (6.6, 6.6), (-6.6, 6.6)], [(6.6, -6.6), (6.6, 6.6), (-6.6, 6.6), (-6.6, -6.6)]):
    for y in (.55, 1.05): S.beam((TX + a[0], TOP + 28.3 + y, TV + a[1]), (TX + b[0], TOP + 28.3 + y, TV + b[1]), .06, .06, H("#9fb2be"))
    for f in np.linspace(0, .9, 7): S.beam((TX + a[0] + (b[0] - a[0]) * f, TOP + 28.3, TV + a[1] + (b[1] - a[1]) * f), (TX + a[0] + (b[0] - a[0]) * f, TOP + 29.35, TV + a[1] + (b[1] - a[1]) * f), .06, .06, H("#9fb2be"))
S.beam((TX, TOP + 29.9, TV), (TX, TOP + 38.0, TV), 0.2, 0.2, H("#8fa3b0"))
for y, w_ in ((TOP + 32.5, 2.6), (TOP + 35.0, 1.6)): S.beam((TX - w_, y, TV), (TX + w_, y, TV), .1, .1, H("#8fa3b0")); S.beam((TX, y, TV - w_), (TX, y, TV + w_), .1, .1, H("#8fa3b0"))
S.box(TX + 1.8, TOP + 29.9, TV + 1.4, 1.6, .5, .4, WT); S.box(TX + 1.6, TOP + 29.9, TV - 1.4, .5, 1.1, .5, K["red"])                                        # 레이더와 경고등
SW.box(TX - 14.0, TOP, TV, 18.0, 7.0, 12.0, K["house"], top=K["con2"])                               # 사무동
for f in range(2): S.box(TX - 14.0, TOP + 1.2 + f * 3.3, TV - 6.03, 16.0, 1.4, 0.06, K["glass"])
for f in range(2):                                                                                    # 사무동: 나머지 세 면에도 창 (밋밋한 상자처럼 보이지 않게)
    S.box(TX - 14.0, TOP + 1.2 + f * 3.3, TV + 6.03, 16.0, 1.4, 0.06, K["glass"])
    S.box(TX - 23.03, TOP + 1.2 + f * 3.3, TV, 0.06, 1.4, 9.6, K["glass"])
S.box(TX - 14.0, TOP + 3.05, TV + 6.05, 18.1, 0.25, 0.1, K["con2"]); S.box(TX - 23.05, TOP + 3.05, TV, 0.1, 0.25, 12.1, K["con2"])   # 층 사이 띠
for f in range(2):                                                                                    # 사무동 창틀: 칸마다 흰 살과 창턱
    for sg in (-1, 1):
        for k in range(9): S.box(TX - 22.0 + k * 2.0, TOP + 1.2 + f * 3.3, TV + sg * 6.07, .10, 1.4, .10, K["white"])
        for q in (0, 1.4): S.box(TX - 14.0, TOP + 1.16 + f * 3.3 + q, TV + sg * 6.07, 16.1, .08, .12, K["white"])
        S.box(TX - 14.0, TOP + 1.02 + f * 3.3, TV + sg * 6.12, 16.4, .10, .26, K["con3"])
    for k in range(6): S.box(TX - 23.07, TOP + 1.2 + f * 3.3, TV - 4.8 + k * 1.92, .10, 1.4, .10, K["white"])
    for q in (0, 1.4): S.box(TX - 23.07, TOP + 1.16 + f * 3.3 + q, TV, .12, .08, 9.7, K["white"])
S.box(TX - 14.0, TOP + 7.0, TV, 18.3, .55, 12.3, K["con3"]); S.box(TX - 14.0, TOP + 7.02, TV, 17.6, .56, 11.6, K["con2"])
S.box(TX - 20.0, TOP, TV + 6.04, 1.3, 2.2, 0.08, K["steel2"])                                          # 출입문
def win(u, v, w, h, y, sg, ax):
    """벽에 붙은 창: 흰 틀, 가운데 살, 튀어나온 창턱. ax 0 = v 쪽을 보는 벽, 1 = u 쪽을 보는 벽"""
    def b(du, dy, bw, bh, o, d, c): S.box(u + (du if ax == 0 else sg * o), y + dy, v + (sg * o if ax == 0 else du), bw if ax == 0 else d, bh, d if ax == 0 else bw, c)
    b(0, 0, w, h, .02, .06, K["glass"])
    for e in (-w / 2, 0, w / 2): b(e, 0, .08, h, .04, .10, K["white"])
    for q in (0, h * .62, h): b(0, q - .04, w + .08, .08, .04, .10, K["white"])
    b(0, -.12, w + .3, .10, .08, .22, K["con3"])
def gate_house(u, v):
    SW.box(u, TOP, v, 12.0, 4.6, 7.0, K["house"], top=K["con2"])
    for f in range(3):                                                                               # 창: 틀·창살·창턱이 있는 창을 앞뒤로, 옆에는 문과 작은 창
        for sg in (-1, 1): win(u - 3.9 + f * 3.9, v + sg * 3.5, 2.2, 1.4, TOP + 1.6, sg, 0)
    for sg in (-1, 1): win(u + sg * 6.0, v + 1.6, 1.4, 1.2, TOP + 1.7, sg, 1)
    S.box(u - 6.05, TOP, v - 1.4, .10, 2.3, 1.3, H("#4b6b78")); S.box(u - 6.05, TOP + 2.3, v - 1.4, .22, .12, 1.6, K["con3"]); S.box(u + 6.05, TOP, v - 1.4, .10, 2.3, 1.3, H("#4b6b78")); S.box(u + 6.05, TOP + 2.3, v - 1.4, .22, .12, 1.6, K["con3"])
    S.box(u, TOP + 4.35, v, 12.5, .28, 7.5, K["con3"]); S.box(u, TOP, v, 12.12, .55, 7.12, K["con2"])
    S.prism([(u - 2.6, v - 1.8), (u + 2.6, v - 1.8), (u + 2.6, v + 1.8), (u - 2.6, v + 1.8)], TOP + 4.6, TOP + 4.7, K["green"])
    for (a, b) in (((u - 2.6, v - 1.8), (u + 2.6, v - 1.8)), ((u + 2.6, v - 1.8), (u + 2.6, v + 1.8)), ((u + 2.6, v + 1.8), (u - 2.6, v + 1.8)), ((u - 2.6, v + 1.8), (u - 2.6, v - 1.8))):
        S.tri((a[0], TOP + 4.7, a[1]), (b[0], TOP + 4.7, b[1]), (u, TOP + 6.2, v), K["green"])            # 초록 피라미드 채광창
for C_ in (BIG, SMALL):
    for g in (C_["gates"][1], C_["gates"][2]):
        gate_house((C_["gates"][0] + g) / 2 if C_ is SMALL and g < 0 else g + 12.0,      # 작은 갑거 서쪽: 홍보관 문 앞을 막지 않게 두 문집 사이에
                   C_["v1"] + 9.0 if C_["dirn"] > 0 else C_["v0"] - 9.0)
# 울타리: 갑문 마당이 둘레 땅과 만나는 곳 (옅은 초록 철망 울타리)
ZB = ZONE.exterior
for (x0, z0), (x1, z1) in EDGES:
    mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    if ZB.distance(Point(mx, mz)) > 1.5: continue
    n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.5))
    for k in range(n + 1):
        x, z = x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n
        W.beam((x, TOP, z), (x, TOP + (2.2 if k % 5 == 0 else 2.0), z), 0.06 if k % 5 else 0.12, 0.06 if k % 5 else 0.12, K["fence"])
    for y in (0.3, 1.9): W.beam((x0, TOP + y, z0), (x1, TOP + y, z1), 0.06, 0.06, K["fence"])
# 가로등·나무·자동차·일하는 사람
def lamp(u, v):
    S.beam((u, TOP, v), (u, TOP + 9, v), 0.18, 0.18, K["steel2"]); S.beam((u, TOP + 9, v), (u + 1.6, TOP + 9.2, v), 0.12, 0.12, K["steel2"])
    S.box(u + 1.6, TOP + 8.85, v, 0.8, 0.3, 0.4, H("#fff3c8"))
for u in np.arange(-170, 250, 32.0):
    lamp(u, -12.5)
    if u < 240: lamp(u, 50.0)
rng = np.random.default_rng(11)
for u in np.arange(-160, 240, 21.0):
    if abs(u - TX) < 26: continue
    x, z = L(u + rng.uniform(-3, 3), 1.2 + rng.uniform(-0.8, 0.8)); _tree(V, x, z, rng, kind=rng.choice(["round", "korpine"]), h=rng.uniform(5, 7.5), y0=TOP)
for k in range(9):
    u, v = -60 + k * 6.5, -50.0
    S.box(u, TOP + 0.3, v, 4.3, 1.0, 1.8, H(["#e9e9e9", "#2b2f33", "#9aa3ab", "#7a1f1f", "#1f4f8f"][k % 5])); S.box(u - 0.3, TOP + 1.3, v, 2.4, 0.7, 1.6, H("#3d5566"))
rk = Rand(23)
def worker(u, v, vest="#ff7a1f"):
    """안전모와 형광 조끼를 입은 갑문 직원."""
    x, z = L(u, v); yw = rk.u(0, 6.28); standing_person(V, x, TOP, z, yw, H("#33475c"), H("#2b3542"), skin=SKIN[rk.i(3)], hair=HAIR[0], pose=rk.pick([0, 1, 2]), sleeve="long", apron=H(vest), cap=H("#f4c430"))
for u, v in ((-100, -13.4), (-95, 47), (60.5, 1.5), (178, 47), (180, -14), (-60, -40), (20, -14), (120, -38)): worker(u, v)
# ── 갑문 마당 꾸미기 (사진을 눈으로 보고 어림): 잔디 화단, 1974 기념 조형물, 닻·프로펠러 전시, 안내판, 전망 데크, 홍보관, 주차장, 구경 온 사람들 ──
GR, GR2, CURB = H("#7fa050"), H("#6b9043"), H("#c9c5ba")
def lawn(u0, v0, u1, v1, step=6.0):
    n = max(1, int(round((u1 - u0) / step)))
    for k in range(n): a, b = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n; S.quad((a, TOP + .05, v0), (a, TOP + .05, v1), (b, TOP + .05, v1), (b, TOP + .05, v0), GR if (k + int(v0)) % 2 else GR2)
    for va in (v0, v1): S.box((u0 + u1) / 2, TOP, va, u1 - u0, .14, .16, CURB)
    for ua in (u0, u1): S.box(ua, TOP, (v0 + v1) / 2, .16, .14, abs(v1 - v0), CURB)
    for _ in range(int((u1 - u0) * abs(v1 - v0) / 9)): x, z = L(rk.u(u0 + .4, u1 - .4), rk.u(min(v0, v1) + .4, max(v0, v1) - .4)); tuft(V, x, TOP + .05, z, rk, rk.pick([H("#8fae58"), H("#7a9a46"), H("#a3b566")]), h=rk.u(.14, .26), n=4)
for a, b in ((-168, -146), (-127, -101), (-98, -34), (26, 58), (62, 104), (108, 160), (178, 222)): lawn(a, -.9, b, 3.3)
def pave_band(u0, u1, v, w, c1, c2, seg=12.0):
    n = int((u1 - u0) / seg)
    for k in range(n): a = u0 + (u1 - u0) * k / n; b = u0 + (u1 - u0) * (k + 1) / n; S.quad((a, TOP + .012, v - w / 2), (a, TOP + .012, v + w / 2), (b, TOP + .012, v + w / 2), (b, TOP + .012, v - w / 2), c1 if k % 2 else c2)
pave_band(-180, 246, -8.6, 2.2, H("#bd6e52"), H("#be7054"))                                                 # 걷는 길: 붉은 띠
pave_band(-180, 246, -14.4, .22, H("#e8c33a"), H("#e8c33a")); pave_band(-180, 246, 4.05, .22, H("#e8c33a"), H("#e8c33a"))
for C_ in (BIG, SMALL):                                                                                      # 문이 지나는 자리: 노랑·검정 빗금
    for a, b in C_["pit"]:
        vv = C_["v0"] - 1.1 if C_["dirn"] > 0 else C_["v1"] + 1.1
        for k in range(16): u = a - 2 + k * (b - a + 4) / 16; S.quad((u, TOP + .02, vv - .5), (u - .35, TOP + .02, vv + .5), (u + .15, TOP + .02, vv + .5), (u + .5, TOP + .02, vv - .5), K["line"] if k % 2 else H("#222426"))
# 1974 기념 조형물: 흰 숫자와 돌판
SEG = {"1": "bc", "9": "abcfgd", "7": "abc", "4": "fgbc"}
def digit(u, v, y, ch, w=1.0, h=2.0, th=.26, d=.5, col=H("#f4f5f1")):
    pos = {"a": (0, h - th, w, th), "g": (0, h / 2 - th / 2, w, th), "d": (0, 0, w, th), "f": (-w / 2 + th / 2, h / 2, th, h / 2), "b": (w / 2 - th / 2, h / 2, th, h / 2), "e": (-w / 2 + th / 2, 0, th, h / 2), "c": (w / 2 - th / 2, 0, th, h / 2)}
    for s_ in SEG[ch]: du, dy, ww, hh = pos[s_]; S.box(u + du, y + dy, v, ww, hh, d, col)
S.box(-32.0, TOP, -14.9, 9.0, .35, 2.2, H("#8d8a82")); S.box(-32.0, TOP + .35, -14.9, 8.4, .2, 1.8, H("#a9a59b"))
for k, ch in enumerate("1974"): digit(-35.4 + k * 1.35, -14.9, TOP + .55, ch)
S.box(-29.2, TOP + .55, -14.9, 2.4, 1.5, .5, H("#2b3a4a")); usign(-29.2, -14.65, TOP + 1.32, 2.2, 1.25, "인천항 갑문", "1974. 5. 10. 완공", 0, "#2b3a4a", "#f3f1ea", "#8fa3b0", .03)
# 닻과 프로펠러
def anchor(u, v, k=1.0):
    c = H("#2f353b"); S.box(u, TOP, v, 3.4 * k, .4, 2.0 * k, H("#9a968c")); y = TOP + .4
    S.beam((u, y + .3 * k, v), (u, y + 3.0 * k, v), .26 * k, .26 * k, c); S.beam((u - .9 * k, y + 2.6 * k, v), (u + .9 * k, y + 2.6 * k, v), .18 * k, .18 * k, c)
    for s in (-1, 1): S.beam((u, y + .3 * k, v), (u + s * 1.0 * k, y + .75 * k, v), .26 * k, .24 * k, c); S.beam((u + s * 1.0 * k, y + .75 * k, v), (u + s * 1.25 * k, y + 1.45 * k, v), .22 * k, .4 * k, c)
    for j in range(10): a0, a1 = 2 * math.pi * j / 10, 2 * math.pi * (j + 1) / 10; S.beam((u + .3 * k * math.cos(a0), y + 3.25 * k + .3 * k * math.sin(a0), v), (u + .3 * k * math.cos(a1), y + 3.25 * k + .3 * k * math.sin(a1), v), .1 * k, .1 * k, c)
def propeller(u, v, r=1.7):
    c, c2 = H("#b98a3e"), H("#9c7230"); S.box(u, TOP, v, 2.4, .5, 1.6, H("#9a968c")); y = TOP + .7 + r
    S.box(u, TOP + .5, v, .4, r, .5, H("#5b6167")); S.box(u, y - .32, v, .64, .64, .9, c)
    for j in range(4):
        a = math.pi / 4 + j * math.pi / 2; q = lambda rr, w, dz: (u + rr * math.cos(a) - w * math.sin(a), y + rr * math.sin(a) + w * math.cos(a), v + dz)
        for sg in (0, .07): S.quad(q(.25, -.18, -.12 + sg), q(.9 * r, -.52, -.28 + sg), q(r, .10, .02 + sg), q(.30, .2, .14 + sg), c if sg else c2); S.tri(q(.9 * r, -.52, -.28 + sg), q(r * .98, .10, .02 + sg), q(.62 * r, .52, .22 + sg), c if sg else c2); S.tri(q(.30, .2, .14 + sg), q(r * .98, .10, .02 + sg), q(.62 * r, .52, .22 + sg), c if sg else c2)
anchor(16.0, -13.6, .95); propeller(24.0, -13.8)
usign(16.0, -12.55, TOP + .22, 1.6, .34, "배를 붙드는 닻", "", 0, "#5b574f", "#f3f1ea", "#5b574f"); usign(24.0, -12.98, TOP + .27, 1.7, .36, "배를 미는 프로펠러", "", 0, "#5b574f", "#f3f1ea", "#5b574f")
def info(u, v, yaw, t_, s_, w=2.3, h=1.2, bg="#eef4f7"):
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a)
    for q in (-w / 2, w / 2): S.box(u + q * c, TOP, v - q * s, .12, 2.15, .12, H("#5b6d78"))
    S.box(u, TOP + 2.15, v, (w + .6) if abs(c) > .5 else .5, .1, .5 if abs(c) > .5 else (w + .6), H("#33475c")); S.box(u, TOP + .82, v, (w + .1) if abs(c) > .5 else .08, h + .1, .08 if abs(c) > .5 else (w + .1), H("#33475c"))
    usign(u, v, TOP + .87 + h / 2, w, h, t_, s_, yaw, bg)
for q in ((44.0, -13.9, 0, "갑문은 물 엘리베이터", "문을 닫고 → 물 높이를 맞추고 → 문을 열어요"), (-56.0, -13.9, 0, "인천항 갑문 안내", "큰 갑거 5만 t급 · 작은 갑거 1만 t급"), (112.0, -13.9, 0, "인천항에 오는 배", "자동차 운반선 · 벌크선 · 컨테이너선 · 여객선"),
          (-134.0, -13.9, 0, "왜 갑문이 필요할까?", "인천 바다는 밀물과 썰물 차이가 9 m를 넘기도 해요"), (190.0, -13.9, 0, "내항으로 가는 문", "문을 지나면 늘 물이 가득한 항구예요")): info(*q)
# 유리 난간을 두른 나무 전망 데크: 큰 갑거 쪽으로 내다보는 자리
DECKS_ = []
for u0 in (34.0, 130.0):
    SW.box(u0 + 4.75, TOP - .05, 3.2, 10.0, .19, 3.4, H("#6b4a30")); DECKS_.append((u0 - .25, u0 + 9.75, 1.5, 4.9))                       # 밟고 서는 바닥(발이 묻히지 않게)
    for k in range(20): S.box(u0 + k * .5, TOP + .10, 3.2, .46, .062, 3.4, tint(H("#9a6b45"), .05 * (k % 3)))
    for k in range(6): S.box(u0 - .2 + k * 2.0, TOP + .16, 4.75, .07, 1.05, .07, H("#9fb2be"))
    S.beam((u0 - .2, TOP + 1.2, 4.75), (u0 + 9.8, TOP + 1.2, 4.75), .08, .08, H("#d8e6ec"))
    for q in (2.0, 7.4): S.box(u0 + q, TOP + .16, 4.2, .16, 1.0, .16, H("#33475c")); S.box(u0 + q, TOP + 1.16, 4.35, .30, .26, .62, H("#3f6fb5"))
def ubench(u, v, yaw): x, z = L(u, v); bench(V, x, z, math.radians(yaw) - TH, TOP)
for u in np.arange(-160, 236, 22.0):
    if abs(u + 12) > 26: ubench(u + 5, -1.9, 180)
def ring_buoy(u, v, sgn):                                                                                    # 난간에 건 구명 튜브
    for j in range(12):
        a0, a1 = 2 * math.pi * j / 12, 2 * math.pi * (j + 1) / 12; S.beam((u + .32 * math.cos(a0), TOP + .62 + .32 * math.sin(a0), v + sgn * .1), (u + .32 * math.cos(a1), TOP + .62 + .32 * math.sin(a1), v + sgn * .1), .12, .12, H("#e8452c") if j % 3 else H("#f6f6f2"))
for u in np.arange(-170, 246, 37.0): ring_buoy(u, 5.5 - .7, -1); ring_buoy(min(u + 14, 243.0), -17 + .7, 1)
# 구경 온 사람들: 섬 마당 산책로와 전망 데크, 기념 조형물 앞
def visitor(u, v, yw=None): x, z = L(u, v); crowd_person(V, x, z, rk.u(0, 6.28) if yw is None else math.radians(yw) - TH, rk, y=TOP + (.16 if any(a < u < b and c < v < d for a, b, c, d in DECKS_) else 0))
for _ in range(34):
    u = rk.u(-172, 236)
    if -26 < u < -2: continue
    visitor(u, rk.u(-10.3, -3.0))
for u, v in ((36.4, 3.0), (39.0, 3.3), (41.6, 2.8), (132.8, 3.2), (136.4, 3.0), (-33.0, -12.4), (-31.6, -12.2), (-28.6, -12.6), (17.0, -11.4), (45.0, -12.4), (43.2, -12.3), (-55.0, -12.2)): visitor(u, v)
# 갑문 홍보관과 북쪽 마당: 이층 유리 건물, 깃대, 잔디, 나무, 주차장
HX, HV = -84.0, -53.0
SW.box(HX, TOP, HV, 30.0, 8.4, 11.0, H("#eef0ec"), top=H("#8fb0a0")); S.box(HX, TOP + 8.4, HV, 31.4, .5, 12.4, H("#cfd8da")); S.box(HX - 11, TOP + 8.9, HV, 6, 2.2, 7, H("#e3e7e6"))
for f in range(2):
    S.box(HX + 2.0, TOP + .9 + f * 3.9, HV + 5.55, 24.0, 2.6, .10, H("#2f5468"))
    for k in range(13): S.box(HX - 10.0 + k * 2.0, TOP + .9 + f * 3.9, HV + 5.63, .12, 2.6, .10, H("#d8e6ec"))
    for sx in (-1, 1): S.box(HX + sx * 15.05, TOP + 1.2 + f * 3.9, HV, .1, 2.0, 7.5, H("#2f5468"))
S.box(HX - 11.5, TOP, HV + 6.6, 5.0, .3, 2.6, H("#b9b4a8")); S.box(HX - 11.5, TOP + 3.4, HV + 6.8, 6.4, .28, 3.2, H("#1f56a0")); S.box(HX - 11.5, TOP + .3, HV + 5.62, 2.6, 2.7, .14, H("#3f6f84"))
usign(HX + 2.0, HV + 5.6, TOP + 4.15, 9.0, .95, "인천항 갑문 홍보관", "", 0, "#eef0ec", "#1f56a0", "#eef0ec", .12)
for k in range(3): S.beam((HX + 20 + k * 2.2, TOP, HV + 7), (HX + 20 + k * 2.2, TOP + 9, HV + 7), .12, .12, H("#d8e6ec")); fg = Mesh(); (taegukgi(fg, 2.25, 0, -1.45) if k == 1 else cloth_flag(fg, 2.2, 1.4, [H("#1f56a0"), H("#2f9e6f")])); x, z = L(HX + 20 + k * 2.2, HV + 7); place(V, fg, x, TOP + 8.9, z, yaw=-TH)
CC_ = ["#e9e9e9", "#2b2f33", "#9aa3ab", "#7a1f1f", "#1f4f8f", "#c9ccd0"]
def pcar(u, v, yaw=0): cm = Mesh(); car_mesh(cm, rk.pick(["sedan", "suv", "sedan"]), H(rk.pick(CC_))); x, z = L(u, v); place(V, cm, x, TOP, z, yaw=math.radians(yaw) - TH)
for k in range(12):
    if rk.chance(.8): pcar(-52 + k * 2.9, -54.5, 90)
    S.box(-53.45 + k * 2.9, TOP + .006, -54.5, .1, .01, 5.0, H("#f0f0ea"))
for a, b, c, d in ((-180, -58.5, -104, -44.5), (-12, -58.5, 40, -46), (46, -58.5, 132, -46)): lawn(a, b, c, d, 8.0)
for u in np.arange(-172, 130, 11.0):
    if -106 < u < -14: continue
    x, z = L(u + rk.u(-2, 2), rk.u(-57, -51)); _tree(V, x, z, rng, kind=rng.choice(["round", "korpine", "cherry", "round"]), h=rk.u(6.5, 9.5), y0=TOP + .05)
# 남쪽 마당: 정비동·창고(초록·붉은 지붕), 잔디와 나무, 줄지어 선 수출 자동차
BLK, CARS2 = [], []
DYAW = round(-math.degrees(TH), 1)
def ublock(u, v, w, d, h, ty, sd, col): x, z = L(u, v); BLK.append([round(x, 1), round(z, 1), w, d, h, ty, sd, col, DYAW, round(TOP - .1, 2)]); SW.box(u, TOP, v, w - .3, min(h, 4.0) - .3, d - .3, H("#8f9a9e"))
DP = prep(DECK.buffer(-2.0))
def on_deck(u, v, w, d): return DP.contains(Lp(u - w / 2, v - d / 2, u + w / 2, v + d / 2))
for q in ((-150, 86, 34, 16, 9.5, 5, 40, "e6e2d8"), (-96, 90, 26, 14, 7.5, 5, 90, "e9e4d8"), (-50, 88, 30, 15, 8.5, 5, 45, "dfe0da"), (-118, 112, 40, 14, 8.0, 5, 92, "e6ddcc"), (6, 92, 24, 13, 7.0, 2, 44, "e2d8c4")):
    if on_deck(*q[:4]): ublock(*q)
for v in np.arange(70, 146, 5.6):
    for u0 in np.arange(34, 236, 46):
        if on_deck(u0 + 19, v, 40, 5): x, z = L(u0, v); CARS2.append([round(x, 1), round(z, 1), DYAW, 15, rk.pick([0, 0, 0, 1, 1, 2, 3, 6, 5]), TOP]); SW.box(u0 + 17.8, TOP, v, 37.6, .22, 1.4, H("#3a3d40"))
for u in np.arange(-180, 24, 10.5):
    x, z = L(u + rk.u(-2, 2), rk.u(66, 74))
    if on_deck(u, 70, 6, 10): _tree(V, x, z, rng, kind=rng.choice(["round", "korpine", "cherry"]), h=rk.u(6.5, 9.0), y0=TOP)
if on_deck(-80, 69.5, 190, 9): lawn(-178, 64.5, 20, 75.5, 9.0)
# 흰 등대(갑문 바다 쪽 끝)와 내항에 묶인 예인선
def lighthouse(u, v, h=9.0):
    x, z = L(u, v); V.cyl((x, z), 2.6, 2.4, TOP, TOP + .8, H("#a9a59b"), seg=16, top=H("#b9b4a8")); W.cyl((x, z), 1.35, .95, TOP + .8, TOP + h, H("#f4f5f1"), seg=16)
    V.cyl((x, z), 1.55, 1.55, TOP + h, TOP + h + .25, H("#e3e7e6"), seg=16, top=H("#cfd3d2")); V.cyl((x, z), .75, .75, TOP + h + .25, TOP + h + 1.75, H("#35586a"), seg=12); V.cyl((x, z), .95, .15, TOP + h + 1.75, TOP + h + 2.5, H("#f4f5f1"), seg=14)
    for k in range(14): a = 2 * math.pi * k / 14; V.beam((x + 1.45 * math.cos(a), TOP + h + .25, z + 1.45 * math.sin(a)), (x + 1.45 * math.cos(a), TOP + h + 1.05, z + 1.45 * math.sin(a)), .05, .05, H("#9fb2be"))
lighthouse(-181.0, -56.0)
E.tick("buildings")

# ── 물: 내항(늘 높게)·썰물 갯벌 ────────────────────────────────────────────
inner = max(E.water.geoms, key=lambda g: g.area)
INNER_W = unary_union([inner.difference(Lp(-600, -200, 239.5, 260)), Lp(127.2, SMALL["v0"], 250, SMALL["v1"]), inner.intersection(Lp(139.0, -200, 250, SMALL["v0"] + .5))]).difference(DECK).buffer(0)      # 작은 갑거는 마지막 문(u 124)부터 항구 쪽이 늘 가득한 내항 물이에요
WATER = Mesh(); E.fill(WATER, INNER_W, 60.0, lambda x, z: IN, lambda x, z, y: H("#4f8fa6"))
near = Point(OX, OZ).buffer(2600)
FLAT = E.LAND.buffer(85).difference(E.LAND).difference(inner.buffer(4)).difference(ZONE).intersection(near).buffer(0)
_lb = E.LAND.boundary.intersection(near.buffer(200)); _fc = {}
def flat_y(x, z):
    k = (round(x, 1), round(z, 1))
    if k not in _fc: _fc[k] = -2.2 - min(6.0, _lb.distance(Point(x, z)) / 85.0 * 6.0)
    return _fc[k]
def gully(x, z):
    """갯골: 구불구불한 물길 자리(0~1)."""
    w = 7.5 * math.sin(x * .021 + 1.7 * math.sin(z * .017)) + 5.0 * math.sin(z * .043 + x * .013); a = abs(math.sin((x + w) * .046 + z * .019)); b = abs(math.sin((z + w) * .058 - x * .011 + 1.1))
    return max(0.0, 1 - a / .11) + .7 * max(0.0, 1 - b / .08)
def flat_col(x, z, y):
    k = min(1.0, (-2.2 - y) / 4.3); n = .5 + .5 * math.sin(x * .11 + 2 * math.sin(z * .07)) * math.sin(z * .13 + 1.4 * math.sin(x * .05)); c = HP_mix(HP_mix(K["mud"], K["mud2"], k), H("#857a62"), .42 * n)
    return HP_mix(c, H("#4c5552"), min(1.0, gully(x, z)) * .85)
_fy = flat_y
LANE = Lp(-2600, -62, -150, 74)                                                             # 갑문으로 드나드는 뱃길: 썰물에도 깊어 배가 다녀요
def flat_y(x, z): d_ = LANE.distance(Point(x, z)); return min(_fy(x, z) - .28 * min(1.0, gully(x, z)), -11.5 + d_ * .22)
MUD = Mesh(); E.fill(MUD, FLAT, 7.0, flat_y, flat_col)
E.tick("water · mudflat")

# ── 움직이는 조각: 문 8개, 갑거 물 2개, 큰 배(자동차 운반선), 작은 배(예인선) ────────
PARTS = list(E.PARTS)
T = 150.0
def wpos(u, v, y=0.0): x, z = L(u, v); return [round(x, 2), round(y, 2), round(z, 2)]
def gate_mesh(C_):
    g = Mesh(); s = Local(g, 0, 0, -TH); hl = C_["gl"] / 2; yt = TOP - 0.25
    s.box(0, FLOOR + 0.3, 0, GT, yt - FLOOR - 0.3, C_["gl"], K["steel"], top=K["grate"])
    for y in np.arange(FLOOR + 2.0, yt - 0.5, 2.2):                                                     # 가로 뼈대
        for su in (-1, 1): s.box(su * (GT / 2 + 0.08), y, 0, 0.16, 0.35, C_["gl"] - 0.6, K["steel2"])
    for su in (-1, 1): s.box(su * (GT / 2 + 0.05), yt - 1.0, 0, 0.1, 0.5, C_["gl"], K["red"])          # 빨간 띠
    for su in (-1, 1):
        for k in range(int(C_["gl"] / 2.0) + 1): s.box(su * (GT / 2 - 0.3), yt, -hl + k * 2.0, 0.07, 1.05, 0.07, K["line"])
        for y in (0.5, 1.05): s.box(su * (GT / 2 - 0.3), yt + y, 0, 0.05, 0.05, C_["gl"], K["line"])
    s.box(0, yt, C_["dirn"] * (hl - 1.5), 3.0, 2.4, 2.4, K["house"])                                       # 문 끝 기계함
    return g
def keys_gate(C_, g, plan):
    vc, open_v = C_["vc"], C_["vc"] + C_["dirn"] * C_["gl"]
    return [[t, *wpos(g, vc if st == "c" else open_v)] for t, st in plan]
BIGW = [(0, "c"), (72, "c"), (79, "o"), (110, "o"), (117, "c"), (150, "c")]
BIGE = [(0, "o"), (35, "o"), (42, "c"), (135, "c"), (142, "o"), (150, "o")]
SMW = [(0, "o"), (30, "o"), (37, "c"), (137, "c"), (144, "o"), (150, "o")]
SME = [(0, "c"), (67, "c"), (74, "o"), (100, "o"), (107, "c"), (150, "c")]
for C_, nm, plans in ((BIG, "big", (BIGW, BIGW, BIGE, BIGE)), (SMALL, "small", (SMW, SMW, SME, SME))):
    gm = gate_mesh(C_)
    for k, (g, plan) in enumerate(zip(C_["gates"], plans)):
        ks = keys_gate(C_, g, plan); p0 = ks[0][1:]
        PARTS.append((f"lk-gate-{nm}{k}", f"lk-gate-{nm}{k}", gm, tuple(p0), 0.0, {"kind": "keys", "T": T, "keys": ks}))
def chamber_water(C_):
    m = Mesh(); s = Local(m, 0, 0, -TH); a, b = C_["gates"][0] + GT / 2, C_["gates"][3] - GT / 2
    um = (a + b) / 2; s.quad((a - um, 0, C_["v0"] - C_["vc"]), (b - um, 0, C_["v0"] - C_["vc"]), (b - um, 0, C_["v1"] - C_["vc"]), (a - um, 0, C_["v1"] - C_["vc"]), K["water"])
    for pa, pb in C_["pit"]:
        v0, v1 = C_["pv"]; s.quad((pa - um, 0, v0 - C_["vc"]), (pb - um, 0, v0 - C_["vc"]), (pb - um, 0, v1 - C_["vc"]), (pa - um, 0, v1 - C_["vc"]), K["water"])
    return m, um
LO = OUT + 0.03                                           # 바깥 바다 판과 겹쳐 깜빡이지 않게 살짝 위
for C_, nm, lv in ((BIG, "big", [(0, IN), (42, IN), (72, LO), (117, LO), (135, IN), (150, IN)]),
                   (SMALL, "small", [(0, LO), (37, LO), (67, IN), (107, IN), (137, LO), (150, LO)])):
    m, um = chamber_water(C_)
    ks = [[t, *wpos(um, C_["vc"], y)] for t, y in lv]
    PARTS.append((f"lk-water-{nm}", f"lk-water-{nm}", m, tuple(ks[0][1:]), 0.0, {"kind": "keys", "T": T, "keys": ks, "water": True}))
# 큰 배: 내항에서 기다렸다가(0~10초) 들어와 물이 빠지는 동안 내려가고, 바다로 나가요. 멀리 나가면 내항 쪽에서 다시 와요
ship = Mesh(); car_carrier(ship, 0.0, 0.0, math.pi - TH, L=172.0, B=30.0, rng=rng)
DY = OUT - IN
SHIP_KEYS = [[0, 300, 0], [10, 300, 0], [35, 30, 0], [42, 30, 0], [72, 30, DY], [79, 30, DY], [110, -480, DY], [110.02, 900, 0], [140, 300, 0], [150, 300, 0]]
ks = [[t, *wpos(u, BIG["vc"], y)] for t, u, y in SHIP_KEYS]
PARTS.append(("lk-ship", "lk-ship", ship, tuple(ks[0][1:]), 0.0, {"kind": "keys", "T": T, "keys": ks}))
boat = Mesh(); tug(boat, 0.0, 0.0, -TH)
BOAT_KEYS = [[0, -260, DY], [8, -260, DY], [30, -20, DY], [37, -20, DY], [67, -20, 0], [74, -20, 0], [100, 400, 0], [100.02, -700, DY], [137, -260, DY], [150, -260, DY]]
ks = [[t, *wpos(u, SMALL["vc"], y)] for t, u, y in BOAT_KEYS]
PARTS.append(("lk-boat", "lk-boat", boat, tuple(ks[0][1:]), 0.0, {"kind": "keys", "T": T, "keys": ks}))

# ── 자리·기억 조각·배 타기 ──────────────────────────────────────────────────
def sp(u, v, y=TOP): x, z = L(u, v); return [round(x, 2), round(y, 2), round(z, 2)]
SPOTS = {
    "start": sp(-40.0, -9.0),
    "f-elevator": sp(40.0, -4.0),
    "f-tide": sp(28.0, 2.5),
    "f-gate": [-449.9, TOP, 1165.0],
    "f-1974": sp(-24.0, -14.0),
    "f-1918": [-509.8, TOP, 1134.8],
    "f-mud": sp(-178.0, -6.0),
    "board-ship": sp(246.0, 0.0),
    "ship-off": sp(-170.0, -7.0),                                                 # 내린 뒤에도 처음 자리까지 걸어서 돌아올 수 있는 쪽 벽 위
}
SEATS = [{"id": "lockship", "label": "🚢 배 타고 갑문 지나기", "board": "board-ship", "parts": ["lk-ship"],
          # 지붕 가장자리(관제탑 쪽)에 앉아 앞쪽 아래로 갑거 벽과 물을 내려다봐요
          "local": [round(-38 * CT + 13.6 * ST, 3), 31.0, round(-38 * ST - 13.6 * CT, 3)],
          "look": [round(-CT * 0.82 + ST * 0.57, 3), 0.0, round(-ST * 0.82 - CT * 0.57, 3)], "tilt": -0.32,
          "T": T, "window": [138, 160], "offAt": 90, "off": "ship-off", "waitText": "배가 내항에서 들어오고 있어!",
          "hint": "자동차 운반선 꼭대기에 탔어! 곧 갑거로 들어가. 물이 빠지면 배가 얼마나 내려가는지 봐!",
          "says": [[36, "뒤쪽(항구 쪽) 문이 미끄러져 닫혀요. 이제 갑거 물을 바다 쪽으로 빼요."], [48, "물이 빠지고 있어… 배가 천천히 내려가! 벽의 젖은 자국을 봐."],
                   [70, "바깥 바다 높이까지 다 내려왔어! 이제 바다 쪽 문이 열려요."], [80, "출발! 넓은 바다로 나가자."]],
          "done": "갑문을 다 지났어! 배는 바다로 나가고, 나는 벽 위로 폴짝!", "near": 18}]
extras = E.base_extras(SPOTS, boardable=False)
extras.update({"water": IN, "water2": OUT, "seats": SEATS})
extras["sea"] = dict(extras["sea"], y=OUT); extras["signs"] = SIGNS; extras["blocks"] = extras["blocks"] + BLK; extras["cars"] = extras["cars"] + CARS2

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "lock.glb"
    E.tick("parts"); print("tris: walk", len(W.i) // 3, "view", len(V.i) // 3, "water", len(WATER.i) // 3, "mud", len(MUD.i) // 3)
    E.save_scene(out, "lock", [(W, "walk", 200.0), (V, "nowalk-lock", 200.0), (WATER, "nowalk-water", 700.0), (MUD, "nowalk-mud", 500.0),
                               (E.rl, "nowalk-rail", 300.0), (E.hill, "nowalk-hill", 400.0), (sc_cut, "nowalk-city", 400.0), (land_cut, "nowalk-land", 700.0),
                               (E.harbor_m, "nowalk-harbor", 500.0)] + E.ENV_VIEW_STATIONS, PARTS, extras,
                 bake={"nowalk-lock": ("1", "700000"), "nowalk-water": ("0", None), "nowalk-mud": ("0", None)})
    print("spots", SPOTS)
