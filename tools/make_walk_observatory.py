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
from glbkit import Mesh, hexcol, blob, tree as _tree
from figures import standing_person, SKIN, HAIR, HAIR_STYLES

PX, PZ = (float(v) for v in E.PEAK)
BY = float(E.LY + E.HM + 0.15)                        # 전망대 광장 바닥 높이 (산꼭대기 마당보다 살짝 위)
def moved(mesh, dx, dy, dz):
    out = Mesh(); out.p = [np.asarray(p, float) + np.array([dx, dy, dz]) for p in mesh.p]; out.c = list(mesh.c); out.i = list(mesh.i); return out
def sp(x, y, z): return [round(float(x + PX), 2), round(float(y + BY), 2), round(float(z + PZ), 2)]

# ── 전망대 + 광장 ─────────────────────────────────────────────────────────
W, V, G = Mesh(), Mesh(), Mesh()
OB.tower(W, V, G); OB.plaza(W, V, r_out=17.0)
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
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(9.0, 15.5); person(V, r * math.cos(a), r * math.sin(a), PCOL[k % 8])
for k, a in enumerate(np.radians([60, 140, 230, 300])):                                  # 옥상에서 바다를 보는 사람들
    person(V, 6.55 * math.cos(a), 6.55 * math.sin(a), PCOL[(k + 3) % 8], y=OB.Y2)
for k, a in enumerate(np.radians([200, 310])):                                         # 가운데층 창가
    person(V, 5.4 * math.cos(a), 5.4 * math.sin(a), PCOL[(k + 5) % 8], y=OB.Y1)
# 안내판 (광장 입구)
V.beam((10.5, 0.0, -2.0), (10.5, 1.5, -2.0), 0.1, 0.1, H("#5a6066")); V.box((10.5, 1.2, -2.0), (0.06, 0.9, 1.4), H("#2f7fbf"), yaw=0.0)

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
extras["seats"] = SEATS
extras["viewFar"] = 1.5                             # 산꼭대기라 멀리까지 보여요 (망원경으로 확대하면 더 멀리)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "observatory.glb"
    E.tick("parts"); print("tris: walk", len(walk.i) // 3, "view", len(view.i) // 3, "glass", len(G.i) // 3)
    E.save_scene(out, "observatory", [(walk, "walk", 200.0), (view, "nowalk-tower", 200.0)] + E.ENV_GROUPS + E.ENV_VIEW_STATIONS, PARTS, extras,
                 bake={"nowalk-tower": ("1", "600000")})
    print("spots", SPOTS)
