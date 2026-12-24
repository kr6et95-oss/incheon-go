"""월미전망대 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님)

걸어 보기(walk-3d.js)에서 월미산 꼭대기 광장 → 바깥 계단 → 유리 전망대 안 나선 계단 → 옥상 전망 마당까지 올라가요.
  - 전망대 모양은 지도 모형과 같은 tools/make_wolmi_observatory.py 의 tower() (사진 보고 어림한 치수)
  - 유리(원뿔 몸통·난간·카페)는 비치는 유리 조각으로 따로 넣어, 안에서 바깥 바다·항구가 보여요
  - 옥상 망원경 3대(extras.seats 의 at·zoom): 다가가 누르면 그 자리에서 확대해서 봐요(항구·갑문·서해)
  - 둘레(월미도 섬·월미산·건물·바다열차 철길)는 tools/make_walk_seatrain.py 와 같은 자료·같은 좌표 (보기만)
좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 원점은 바다열차 장면과 같은 월미공원역이에요(전망대는 남쪽 약 750 m, 산꼭대기 약 98 m).
사용: python tools/make_walk_observatory.py assets/walk/observatory.glb   (움직이는 조각은 같은 폴더의 observatory-movers.glb)
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
import make_walk_seatrain as E                        # 월미도 섬(땅·산·건물·철길)과 바다열차
import make_wolmi_observatory as OB                    # 전망대 모양 (지도 모형과 같음)
sys.argv = _argv
from glbkit import Mesh, hexcol, blob, foliage_on, bush_mark, tree as _tree
from walkkit import Rand, tuft, crowd_person
from figures import standing_person, SKIN, HAIR, HAIR_STYLES

PX, PZ = (float(v) for v in E.PEAK)
BY = float(E.LY + E.HM + 0.15)                        # 전망대 광장 바닥 높이 (산꼭대기 마당보다 살짝 위)
def moved(mesh, dx, dy, dz):
    out = Mesh(); out.p = [np.asarray(p, float) + np.array([dx, dy, dz]) for p in mesh.p]; out.c = list(mesh.c); out.i = list(mesh.i); out.people = mesh.people; return out   # 사람 기록은 점 번호가 그대로라 같이 옮겨요
def sp(x, y, z): return [round(float(x + PX), 2), round(float(y + BY), 2), round(float(z + PZ), 2)]

# ── 전망대 + 광장 ─────────────────────────────────────────────────────────
W, V, G = Mesh(), Mesh(), Mesh()
# 걸어 보기는 가까이서 보니까 쇠판·칠 색을 살짝 푸르게(돌담·보도블록 결이 그려지지 않게), 가운데 기둥은 사진처럼 밝은 금속 판으로
OB.K.update({k: hexcol(v) for k, v in dict(white="#dcebf2", steel="#d8e6ec", steel2="#bccdd6", stair="#d2e0e7", tread="#8a9fac", core="#c3d0d6", core2="#26313b").items()})
GAP = (math.radians(341.5), math.radians(354.5))                                                               # 전망대길(동쪽 산책로)로 나가는 어귀
OB.tower(W, V, G); OB.plaza(W, V, r_out=17.0, gap=GAP)
OB.annulus(W, 17.0, 19.2, -.03, 0, 2 * math.pi, 64, lambda i: hexcol("#c9c1ad")); OB.annulus(W, 19.2, 21.6, -.06, 0, 2 * math.pi, 64, lambda i: hexcol("#b9ae95")); OB.band(W, 21.6, -4.5, 21.6, -.06, 64, hexcol("#8f8570"))      # 담 밖 둥근 흙길: 걸을 수 있고, 옆면은 비탈 속까지 내려요
for t_ in GAP:                                                                                                    # 어귀 양쪽 돌기둥
    q_ = OB.P(17.18, t_, 0); V.box((q_[0], -.3, q_[2]), (.62, 1.75, .62), hexcol("#9c958a"), yaw=-t_, top=hexcol("#b5aea2")); V.box((q_[0], 1.45, q_[2]), (.78, .14, .78), hexcol("#8d867a"), yaw=-t_)
def core_detail():
    """가운데 기둥: 금속 판 이음매, 위아래로 이어진 검은 유리 띠(승강기), 문, 테 두른 안내판, 발치 화강석 단."""
    R = OB.R_CORE; H_ = hexcol; P = OB.P
    for i in range(12): a = 2 * math.pi * i / 12 + .1; V.beam(P(R + .012, a, 0.25), P(R + .012, a, OB.CB - .35), .03, .03, H_("#7d8f9c"))
    for y in np.arange(1.35, OB.CB - .5, 1.25): OB.band(V, R + .012, y, R + .012, y + .035, 24, H_("#7d8f9c"))
    OB.band(V, R + .16, 0.0, R + .16, .30, 24, H_("#8d8a82")); OB.annulus(V, R, R + .16, .30, 0, 2 * math.pi, 24, lambda i: H_("#a5a29a"))
    for c_ in (2.2, 5.0):                                                                                     # 유리 띠 두 줄
        OB.band(V, R + .03, 2.45, R + .03, OB.CB - .4, 6, H_("#1f3a4c"), c_ - .30, c_ + .30)
        for a in (c_ - .31, c_, c_ + .31): V.beam(P(R + .05, a, 2.4), P(R + .05, a, OB.CB - .4), .06, .06, H_("#d5e5ee"))
        for y in np.arange(2.4, OB.CB - .3, 1.05): OB.band(V, R + .05, y, R + .05, y + .06, 6, H_("#d5e5ee"), c_ - .31, c_ + .31)
    c = 2.2; x, z = (R + .10) * math.cos(c), (R + .10) * math.sin(c); yaw = -c + math.pi / 2                   # 승강기 문: 은빛 두 짝과 표시등
    V.box((x, .30, z), (1.5, 2.15, .10), H_("#26313b"), yaw=yaw)
    for s in (-1, 1): V.box((x + s * .34 * math.cos(yaw) + .06 * math.cos(c), .30, z - s * .34 * math.sin(yaw) + .06 * math.sin(c)), (.64, 2.0, .06), H_("#c2d2dd"), yaw=yaw)
    V.box((x + .06 * math.cos(c), 2.52, z + .06 * math.sin(c)), (.5, .2, .05), H_("#ff9a3a"), yaw=yaw)
core_detail()
rng = np.random.default_rng(7)
H = hexcol
# 광장: 둥근 화단(나무), 벤치, 가로등, 사람
for a in np.radians([20, 95, 200, 255, 330]):
    x, z = 13.2 * math.cos(a), 13.2 * math.sin(a)
    V.cyl((x, z), 1.5, 1.5, 0.0, 0.45, H("#b9b1a0"), seg=16, top=H("#6f8f4a"))
    _tree(V, x, z, rng, kind=rng.choice(["korpine", "round", "cherry"]), y0=0.45)
for a in np.radians([55, 130, 165, 235, 295, 360]):
    x, z = 14.6 * math.cos(a), 14.6 * math.sin(a); yaw = -a + math.pi / 2
    V.box((x, 0.42, z), (1.8, 0.08, 0.5), H("#a07a55"), yaw=yaw); V.box((x, 0.0, z), (1.6, 0.42, 0.35), H("#3b4148"), yaw=yaw)
for a in np.radians(np.arange(0, 360, 45) + 22):
    x, z = 16.2 * math.cos(a), 16.2 * math.sin(a)
    V.cyl((x, z), 0.08, 0.06, 0.0, 4.2, H("#5a6066"), seg=8); blob(V, x, 4.35, z, 0.28, H("#fff3c8"), seg=6)
PCOL = ["#3f6fb5", "#e07a5f", "#81b29a", "#f2cc8f", "#6d597a", "#e63946", "#2a9d8f", "#ffb703"]
def person(mm, x, z, col, y=0.0):
    """구경하는 사람 (figures.standing_person): 바다 쪽(둘레 바깥)을 보고 서 있어요. 옷·머리·키는 자리마다 달라요."""
    k = int(abs(x * 7.3 + z * 3.1)) % 9
    face = math.atan2(-z, x) if (x or z) else 0.0                       # 가운데에서 바깥쪽(바다)을 봐요 (앞 = +x 를 yaw 만큼 돌린 쪽)
    standing_person(mm, x, y, z, face + (k - 4) * 0.12, H(col), H(["#2f3b4c", "#4a5568", "#6b4f3a", "#2b4a6b", "#c9b79c"][k % 5]),
                    skin=SKIN[k % 3], hair=HAIR[k % 4], scale=0.72 if k == 2 else 1.0, pose=1 if k == 5 else 0,
                    style=HAIR_STYLES[k % len(HAIR_STYLES)], sleeve="long" if k % 2 else "short", skirt=k in (3, 7))
for k in range(9):
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(9.0, 10.8); person(V, r * math.cos(a), r * math.sin(a), PCOL[k % 8])
for k, a in enumerate(np.radians([60, 140, 230, 300])):                                  # 옥상에서 바다를 보는 사람들
    person(V, 6.55 * math.cos(a), 6.55 * math.sin(a), PCOL[(k + 3) % 8], y=OB.Y2)
for k, a in enumerate(np.radians([200, 310])):                                         # 가운데층 창가
    person(V, 5.4 * math.cos(a), 5.4 * math.sin(a), PCOL[(k + 5) % 8], y=OB.Y1)
# 안내판 (광장 입구)

# ── 옥상 망원경 3대: 바라보는 쪽(땅 위 방향) ──
def unit(dx, dz): l = math.hypot(dx, dz); return dx / l, dz / l
LOCK = (-352.2 - PX, 1184.7 - PZ)
SCOPES = [("harbor", "🔭 망원경으로 항구 보기", unit(0.89, 0.45)), ("lock", "🔭 망원경으로 갑문 보기", unit(*LOCK)), ("sea", "🔭 망원경으로 서해 보기", unit(-0.97, -0.26))]
SCOPE_AT = {}
for sid, _lab, (dx, dz) in SCOPES:
    x, z = 6.55 * dx, 6.55 * dz
    OB.telescope(V, x, z, math.atan2(-dz, dx), y=OB.Y2)
    SCOPE_AT[sid] = (x + dx * 0.25, z + dz * 0.25)          # 눈이 대롱 바로 뒤에 오게 (확대한 화면에 망원경이 걸리지 않게)

# 유리 원뿔 아래쪽 줄의 문(바깥 계단 마당 쪽): 판 하나를 빼고 문틀을 세워요
door_a = OB.EXT["end"] + math.radians(7)
f_door = int((door_a % (2 * math.pi)) / (2 * math.pi / OB.NF))
def drop_door(g):
    """G 에서 문 자리(아래 줄, f_door 면) 유리 삼각형을 빼요."""
    out = Mesh(); a0, a1 = 2 * math.pi * f_door / OB.NF, 2 * math.pi * (f_door + 1) / OB.NF
    for t in range(0, len(g.i), 3):
        q = [g.p[g.i[t + j]] for j in range(3)]; c = sum(q) / 3; a = math.atan2(c[2], c[0]) % (2 * math.pi); r = math.hypot(c[0], c[2])
        if a0 < a < a1 and OB.CB - 0.01 < c[1] < 10.3 and abs(r - OB.rc(c[1])) < 0.3: continue
        n = len(out.p); out.p += q; out.c += [g.c[g.i[t + j]] for j in range(3)]; out.i += [n, n + 1, n + 2]
    return out
G = drop_door(G)
for a in (2 * math.pi * f_door / OB.NF + 0.06, 2 * math.pi * (f_door + 1) / OB.NF - 0.06):
    V.beam(OB.P(OB.rc(OB.Y0), a, OB.Y0), OB.P(OB.rc(OB.Y0 + 2.4), a, OB.Y0 + 2.4), 0.14, 0.14, H("#cfd8dc"))

walk = moved(W, PX, BY, PZ); view = moved(V, PX, BY, PZ)
PARTS = list(E.PARTS)
PARTS.append(("obs-glass", "obs-glass", G, (PX, BY, PZ), 0.0, {"kind": "glass"}))

# ── 자리: 시작·기억 조각·망원경 ────────────────────────────────────────────
def at(r, deg, y): a = math.radians(deg); return sp(r * math.cos(a), y, r * math.sin(a))
rw = Rand(41)
SIGNS = []
def sign(r, deg, y, w, h, t, s, face=None, bg="#f4efe2", fg="#2b2a28", edge="#8a6a48", post=True):
    a = math.radians(deg); x, z = r * math.cos(a), r * math.sin(a); yaw = (math.pi / 2 - a + math.pi) if face is None else math.radians(face)          # 앞면은 가운데(전망대)를 봐요
    c, s_ = math.cos(yaw), math.sin(yaw)
    if post:
        for q in (-w / 2 - .06, w / 2 + .06): V.box((x + q * c, 0, z - q * s_), (.12, y + h / 2 + .18, .12), H("#74502f"), yaw=yaw)
        V.box((x, y + h / 2 + .16, z), (w + .5, .08, .36), H("#5b3f27"), yaw=yaw)
    V.box((x, y - h / 2, z), (w + .1, h + .06, .07), H("#8a6a48"), yaw=yaw)
    SIGNS.append({"t": t, "s": s, "at": [round(float(PX + x + s_ * .045), 3), round(BY + y, 3), round(float(PZ + z + c * .045), 3)], "yaw": round(float(yaw), 3), "w": w, "h": h, "bg": bg, "fg": fg, "edge": edge})
sign(11.6, 78, 1.35, 2.3, 1.15, "월미공원 안내", "전망대 · 전통 정원 · 둘레길")
sign(12.4, 333, 1.35, 1.9, 1.0, "월미전망대", "계단으로 옥상까지 · 망원경 세 대", bg="#eaf3f8", fg="#1f3f58", edge="#2f7fbf")
sign(14.6, 339, 1.35, 1.5, .8, "전망대길", "월미공원 산책로로 이어져요", bg="#f4efe2")
sign(12.4, 215, 1.35, 1.9, 1.0, "월미산 정상", "해발 108 m · 달의 꼬리 섬")
sign(12.0, 318, 1.35, 2.1, 1.05, "저 배는 어디로 갈까?", "인천항에는 하루에도 여러 나라 배가 드나들어요")
for a, t_, s_ in ((0.3, "월미전망대", "계단으로 꼭대기까지"), (3.6, "달빛 쉼터", "천천히 쉬어 가세요")):                              # 기둥 안내판 글씨
    q = OB.P(OB.R_CORE + .11, a, 1.45); SIGNS.append({"t": t_, "s": s_, "at": [round(float(PX + q[0]), 3), round(BY + 1.45, 3), round(float(PZ + q[2]), 3)], "yaw": round(math.pi / 2 - a, 3), "w": .8, "h": 1.5, "bg": "#eaf3f8", "fg": "#1f3f58", "edge": "#2f7fbf"})
# 마당 가장자리: 낮은 산울타리와 철쭉 꽃밭, 정상 표지석, 음료 자판기, 새 모이터 옆 비둘기 대신 화분
HG, HG2 = H("#4f7a36"), H("#3f6a2c"); FL = [H(c) for c in ("#e85f93", "#f39ab8", "#f6f0f2", "#d8407a")]
for deg0, deg1 in ((28, 70), (100, 138), (184, 232), (262, 300), (356, 364)):
    for a in np.radians(np.arange(deg0, deg1, 2.6)):
        x, z = 15.55 * math.cos(a), 15.55 * math.sin(a); yaw = -a + math.pi / 2
        V.box((x, 0, z), (.78, rw.u(.52, .62), .52), rw.pick([HG, HG2]), yaw=yaw, top=H("#6c9a48"))
        for q_ in range(3):
            r_ = rw.u(14.72, 15.12); b = a + rw.u(-.02, .02); yb_, rb_, cb_ = rw.u(.14, .24), rw.u(.13, .20), rw.pick(FL)
            if not foliage_on(): blob(V, r_ * math.cos(b), yb_, r_ * math.sin(b), rb_, cb_, seg=6)
            elif q_ == 0: bush_mark(V, 14.92 * math.cos(b), .1, 14.92 * math.sin(b), .3 + rb_, "azalea")      # 동글동글한 공 대신 진짜 잎이 달린 철쭉
def stone(r, deg):
    a = math.radians(deg); x, z = r * math.cos(a), r * math.sin(a); yaw = math.pi / 2 - a + math.pi; c, s = math.cos(yaw), math.sin(yaw)
    V.box((x, 0, z), (2.2, .28, 1.2), H("#8d8a82"), yaw=yaw); n = 9; pr = [(-.75, 0), (-.82, .7), (-.6, 1.45), (-.2, 1.95), (.25, 1.9), (.62, 1.5), (.8, .8), (.74, 0)]
    f = [np.array([x + u * c + .26 * s, .28 + v, z - u * s + .26 * c]) for u, v in pr]; k = [np.array([x + u * c - .26 * s, .28 + v, z - u * s - .26 * c]) for u, v in pr]
    for q, col in ((f, H("#9c958a")), (k[::-1], H("#857f75"))):
        for j in range(1, len(q) - 1): V.tri(q[0], q[j], q[j + 1], col)
    for j in range(len(pr) - 1): V.quad(f[j + 1], f[j], k[j], k[j + 1], H("#a9a297"))
    SIGNS.append({"t": "월미산", "s": "月尾山", "at": [round(float(PX + x + .275 * s), 3), round(BY + 1.15, 3), round(float(PZ + z + .275 * c), 3)], "yaw": round(yaw, 3), "w": 1.05, "h": .8, "bg": "#8f897e", "fg": "#201c18", "edge": "#7b756b"})
stone(12.6, 152)
def vending(r, deg, col):
    a = math.radians(deg); x, z = r * math.cos(a), r * math.sin(a); yaw = math.pi / 2 - a + math.pi; c, s = math.cos(yaw), math.sin(yaw)
    V.box((x, 0, z), (1.0, 1.85, .75), H(col), yaw=yaw); V.box((x + .38 * s - .12 * c, .75, z + .38 * c + .12 * s), (.66, .95, .03), H("#dfeef6"), yaw=yaw)
    for i in range(4):
        for j in range(3): u = -.38 + i * .17; V.box((x + .40 * s + u * c, .82 + j * .30, z + .40 * c - u * s), (.10, .2, .03), rw.pick([H("#e2413b"), H("#2f7fe0"), H("#ffb02e"), H("#39a86b")]), yaw=yaw)
vending(12.3, 246, "#c23b33"); vending(12.3, 251.5, "#2b63a8")
for k in range(10):                                                                                                    # 산책 나온 사람들
    a, r_ = rw.u(0, 6.28), rw.u(9.0, 13.2); crowd_person(V, r_ * math.cos(a), r_ * math.sin(a), rw.u(0, 6.28), rw, y=0.0)
for k in range(260):                                                                                                   # 마당 밖 산꼭대기의 풀과 들꽃
    a, r_ = rw.u(0, 6.28), rw.u(18.0, 24.0); tuft(V, r_ * math.cos(a), .02 - max(0, r_ - 19) * .5, r_ * math.sin(a), rw, rw.pick([H("#7f9a4a"), H("#8fa852"), H("#6d8a3e")]), h=rw.u(.2, .4), n=4)
walk = moved(W, PX, BY, PZ); view = moved(V, PX, BY, PZ)
SPOTS = {
    "start": at(13.0, 122, 0.0),
    "f-peak": at(8.6, 118, 0.0),
    "f-island": at(14.0, 175, 0.0),
    "f-moon": at(4.0, 250, OB.Y0),
    "f-harbor": at(4.9, math.degrees(math.atan2(0.45, 0.89)) + 25, OB.Y1),
    "f-tide": at(5.6, 330, OB.Y2),
    "f-horizon": at(5.6, 245, OB.Y2),
}
for sid, (x, z) in SCOPE_AT.items(): SPOTS[f"scope-{sid}"] = sp(x, OB.Y2, z)
SEATS = [{"id": f"scope-{sid}", "label": lab, "board": f"scope-{sid}", "at": f"scope-{sid}", "near": 2.6, "look": [round(dx, 3), 0.0, round(dz, 3)],
          "zoom": 3.2, "dur": 22, "tilt": {"harbor": -0.085, "lock": -0.2, "sea": -0.035}[sid], "hint": {"harbor": "망원경으로 항구를 봐! 커다란 배와 크레인이 보여. 화면을 끌면 둘러볼 수 있어.",
                                          "lock": "망원경으로 인천항 갑문을 봐! 배가 물 엘리베이터를 지나가는지 찾아 봐.",
                                          "sea": "망원경으로 서해를 봐! 바다 건너 큰 섬이 영종도야."}[sid],
          "done": "망원경 시간이 다 됐어! 다른 쪽도 보러 가자."} for sid, lab, (dx, dz) in SCOPES]
extras = E.base_extras(SPOTS, boardable=False)
extras["seats"] = SEATS; extras["signs"] = SIGNS
extras["twoDeck"] = [[round(float(PX), 2), round(float(PZ), 2), 9.0]]   # 바깥 계단 받침(아래)과 옥상 사람·난간(위)이 한 벽으로 묶여 계단 중간이 막히지 않게
extras["viewFar"] = 2.0                             # 산꼭대기라 멀리까지 보여요 (망원경으로 확대하면 더 멀리)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "observatory.glb"
    E.tick("parts"); print("tris: walk", len(walk.i) // 3, "view", len(view.i) // 3, "glass", len(G.i) // 3)
    E.save_scene(out, "observatory", [(walk, "walk", 200.0), (view, "nowalk-tower", 200.0)] + E.ENV_GROUPS + E.ENV_VIEW_STATIONS, PARTS, extras,
                 bake={"nowalk-tower": ("1", "600000")})
    print("spots", SPOTS)
