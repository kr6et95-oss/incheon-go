"""월미테마파크 '걸어 보기' 장면을 코드로 만듭니다. (AI 생성 아님)

걸어 보기(walk-3d.js)에서 놀이공원과 바다 산책로를 걷고, 대관람차·디스코팡팡을 타 봐요.
  - 걷는 곳: 놀이공원 바닥·바다를 마주한 산책로·월미문화로 거리 (지도 모형 tools/make_wolmi_theme_park.py 와 같은 모양)
  - 움직이는 조각: 도는 대관람차(곤돌라 28개는 늘 똑바로), 기울어진 채 돌며 튀는 디스코팡팡 그릇, 흔들리는 바이킹,
    도는 회전목마, 오르내리는 드롭 타워 좌석 고리, 지나가는 바다열차(타지는 못해요)와 갈매기
  - 보기만 하는 곳: 월미도 섬 땅·월미산·건물·바다열차 철길 (tools/make_walk_seatrain.py 와 같은 자료·같은 좌표)
  - extras.seats: 미추가 타는 자리(대관람차 곤돌라, 디스코팡팡 의자) — 게임이 태우고 내려 줘요.
좌표는 미터(x = 동쪽, y = 위, z = 남쪽), 원점은 바다열차 장면과 같은 월미공원역이에요(놀이공원은 서남쪽 약 1 km).
사용: python tools/make_walk_themepark.py assets/walk/themepark.glb   (움직이는 조각은 같은 폴더의 themepark-movers.glb)
"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = [sys.argv[0]]
os.environ["WALK_SCENE"] = "1"
import make_walk_seatrain as E                        # 월미도 섬(땅·산·건물·철길)과 바다열차
import make_wolmi_theme_park as TP                     # 놀이공원·산책로 모양 (지도 모형과 같음)
sys.argv = _argv
from glbkit import Mesh, hexcol
from figures import flat

OX, OZ = (float(v) for v in E.W.P(TP.LON0, TP.LAT0))   # 놀이공원 원점 (바다열차 장면 좌표)
def moved(mesh, dx, dy, dz):
    out = Mesh(); out.p = [np.asarray(p, float) + np.array([dx, dy, dz]) for p in mesh.p]; out.c = list(mesh.c); out.i = list(mesh.i); out.people = mesh.people; return out
def sp(x, y, z): return [round(float(x + OX), 2), round(float(y), 2), round(float(z + OZ), 2)]

# ── 놀이공원 모형에서 움직이는 부분을 떼어 내요 ───────────────────────────────
M = TP.m
cuts = [(TP.N_WHEEL0, TP.N_WHEEL1), (TP.GONDS[0][0], TP.GONDS[-1][1]), (TP.N_BOWL0, TP.N_BOWL1), (TP.N_SHIP0, TP.N_SHIP1), (TP.N_CARO0, TP.N_CARO1)]
cuts += [(a, b) for (a, b, *_r) in TP.DROPS]
cuts.sort()
walk = Mesh(); walk.p, walk.c, walk.people = M.p, M.c, M.people; k0 = 0                          # 점 번호를 그대로 두어 사람 기록(people)이 맞게: 사람은 사람으로 그려져요
for a, b in cuts:
    walk.i += M.i[k0:a]; k0 = b
walk.i += M.i[k0:]
walk = moved(walk, OX, 0.0, OZ)
# 놀이공원 둘레의 바다열차 철길·기둥은 걷는 곳에 넣어 미추가 기둥을 뚫고 지나가지 않게 해요(멀리 있는 철길은 보기만)
near, far = Mesh(), Mesh()
for t in range(0, len(E.rl.i), 3):
    q = [E.rl.p[E.rl.i[t + j]] for j in range(3)]; c = (q[0] + q[1] + q[2]) / 3
    dst = near if (abs(c[0] - OX) < 260 and abs(c[2] - OZ) < 330) else far
    n = len(dst.p); dst.p += q; dst.c += [E.rl.c[E.rl.i[t + j]] for j in range(3)]; dst.i += [n, n + 1, n + 2]
print("rail near tris", len(near.i) // 3, "far", len(far.i) // 3)

PARTS = list(E.PARTS)
def part(name, mesh, pos, extras, yaw=0.0):
    PARTS.append((name, name, mesh, (float(pos[0]), float(pos[1]), float(pos[2])), yaw, extras))

# 대관람차 바퀴: 축(동서 x)을 중심으로 천천히 돌아요 (한 바퀴 60초)
WC = np.array([TP.WX, TP.HUB, TP.WZ])
part("tp-wheel", moved(E.sub(M, TP.N_WHEEL0, TP.N_WHEEL1), *(-WC)), (WC[0] + OX, WC[1], WC[2] + OZ), {"kind": "spin", "speed": round(2 * math.pi / 60, 5)})
# 곤돌라: 지도용과 같은 모양이지만 창 유리를 따로 떼어(투명 유리) 안에서 밖이 보이게 해요. 매단 점이 원점.
C = TP.C
def gondola_parts(wall, roof):
    g, gl = Mesh(), Mesh(); w, d, h = 1.5, 1.35, 1.45; x = y = z = 0.0
    g.box((x, y - h, z), (w, h * 0.42, d), wall)
    g.box((x, y - h + h * 0.42, z), (w, 0.08, d), C["white"])
    for sx in (-1, 1):
        for sz in (-1, 1): g.beam((x + sx * (w / 2 - 0.06), y - h * 0.58, z + sz * (d / 2 - 0.06)), (x + sx * (w / 2 - 0.06), y - 0.12, z + sz * (d / 2 - 0.06)), 0.1, 0.1, wall)
    gl.box((x, y - h * 0.58, z), (w - 0.14, h * 0.46, d - 0.14), hexcol("#7fb6cf"))
    g.box((x, y - 0.14, z), (w + 0.1, 0.1, d + 0.1), C["white"])
    g.box((x, y - h + 0.02, z), (w - 0.2, 0.04, d - 0.2), hexcol("#c9b38f"))                          # 안쪽 바닥
    for sz in (-1, 1): g.box((x, y - h + 0.02, z + sz * (d / 2 - 0.3)), (w - 0.3, 0.42, 0.34), hexcol("#f2efe6"))   # 마주 보는 의자
    for sx in (-1, 1):
        g.quad(np.array([x - (w / 2 + 0.12), y - 0.05, z + sx * (d / 2 + 0.15)]), np.array([x + (w / 2 + 0.12), y - 0.05, z + sx * (d / 2 + 0.15)]),
               np.array([x + (w / 2 + 0.12), y + 0.6, z]), np.array([x - (w / 2 + 0.12), y + 0.6, z]), roof)
        g.tri(np.array([x + sx * (w / 2 + 0.12), y - 0.05, z - (d / 2 + 0.15)]), np.array([x + sx * (w / 2 + 0.12), y - 0.05, z + (d / 2 + 0.15)]), np.array([x + sx * (w / 2 + 0.12), y + 0.6, z]), wall)
    g.beam((x, y + 0.6, z), (x, y + 1.1, z), 0.12, 0.12, C["steel2"])
    # (다듬기) 용마루 관·처마 테, 창 가운데 살, 아랫벽 흰 띠, 처마 네 귀 전구
    TP.tube(g, (x - (w / 2 + 0.16), y + 0.6, z), (x + (w / 2 + 0.16), y + 0.6, z), 0.055, C["white"], seg=8)
    for sz in (-1, 1): g.beam((x - (w / 2 + 0.14), y - 0.05, z + sz * (d / 2 + 0.15)), (x + (w / 2 + 0.14), y - 0.05, z + sz * (d / 2 + 0.15)), 0.06, 0.06, C["white"])
    for sz in (-1, 1): g.beam((x, y - h * 0.58, z + sz * (d / 2 - 0.05)), (x, y - 0.12, z + sz * (d / 2 - 0.05)), 0.05, 0.05, wall)
    for sx in (-1, 1): g.beam((x + sx * (w / 2 - 0.05), y - h * 0.58, z), (x + sx * (w / 2 - 0.05), y - 0.12, z), 0.05, 0.05, wall)
    g.box((x, y - h + 0.22, z), (w + 0.03, 0.07, d + 0.03), C["white"])
    for sx in (-1, 1):
        for sz in (-1, 1): TP.bulb(g, (x + sx * (w / 2 + 0.14), y - 0.1, z + sz * (d / 2 + 0.15)), 0.06, TP.BULB[(sx + sz + 2) // 2 % 4])
    return g, gl
GNAMES = []
for i, (_a, _b, p) in enumerate(TP.GONDS):
    wall, roof = TP.GCOL[i % len(TP.GCOL)]; g, gl = gondola_parts(C[wall], C[roof])
    hang = p + np.array([0, -1.05, 0]); loc = hang - WC
    nm = f"tp-gond{i}"; GNAMES.append(nm)
    part(nm, g, (hang[0] + OX, hang[1], hang[2] + OZ), {"kind": "upright", "boat": "tp-wheel", "pivot": [round(float(v), 3) for v in loc]})
    part(nm + "g", gl, (hang[0] + OX, hang[1], hang[2] + OZ), {"kind": "glass", "boat": nm, "pivot": [0, 0, 0]})
# 디스코팡팡 그릇: 기울어진 채 돌고, 가끔 쿵쿵 튀어 올라요
BOWL_Y = TP.BT + 0.42
part("tp-bowl", TP.bw, (TP.BX + OX, BOWL_Y, TP.BZ + OZ), {"kind": "tagada", "tilt": TP.TILT})
# 바이킹 배: 지도용은 한쪽으로 들린 모습(sw)이라 되돌려 똑바로 세운 뒤, 축(남북 z)을 중심으로 흔들어요
ship = E.sub(M, TP.N_SHIP0, TP.N_SHIP1); c_, s_ = math.cos(TP.sw), math.sin(TP.sw)
ship.p = [np.array([(p[0] - TP.VX) * c_ + (p[1] - TP.VH) * s_, -(p[0] - TP.VX) * s_ + (p[1] - TP.VH) * c_, p[2] - TP.VZ]) for p in ship.p]
part("tp-ship", ship, (TP.VX + OX, TP.VH, TP.VZ + OZ), {"kind": "swing", "amp": 0.95, "period": 7.0})
# 회전목마
caro = moved(E.sub(M, TP.N_CARO0, TP.N_CARO1), -TP.KX_, 0.0, -TP.KZ_)
part("tp-carousel", caro, (TP.KX_ + OX, 0.0, TP.KZ_ + OZ), {"kind": "turn", "speed": 0.45})
# 드롭 타워 좌석 고리: 천천히 올라가 잠깐 멈췄다가 쿵 떨어져요
for k, (a, b, x, z, seat_y, Ht) in enumerate(TP.DROPS):
    part(f"tp-drop{k}", moved(E.sub(M, a, b), -x, -seat_y, -z), (x + OX, seat_y, z + OZ), {"kind": "drop", "lo": 1.2, "hi": round(Ht - 6.0, 2), "phase": k * 0.43})

# ── 자리: 시작·타는 곳·기억 조각 ───────────────────────────────────────────
i_mid = len(TP.CO) // 2; pm = TP.ptin(i_mid, 0.45)
SPOTS = {
    "start": sp(10.0, 0.12, 24.0),
    "board-wheel": sp(TP.WX, 0.72, TP.WZ + TP.R + 2.6),
    "board-disco": sp(TP.BX - 6.05, TP.BT, TP.BZ),
    "f-myland": sp(11.0, 0.12, 19.0),
    "f-wheel": sp(TP.WX - 7.0, 0.12, TP.WZ - 12.0),
    "f-wheel-top": sp(TP.WX, TP.HUB + TP.R + 0.25 - 1.05 - 1.45 - 0.6, TP.WZ),
    "f-disco": sp(TP.BX - 9.6, 0.12, TP.BZ + 3.5),
    "f-viking": sp(TP.VX, 0.12, TP.VZ + 6.5),
    "f-drop": sp(-13.6, 0.12, -29.6),
    "f-sea": sp(pm[0], TP.DY, pm[1]),
}
# 타는 자리 (extras.seats): local = 조각 안 자리(미추 발밑), look = 조각 안에서 바라보는 쪽
t_seat = 2 * math.pi * 20.5 / 48                                                     # 비어 있는 의자(사람은 홀수 칸에만 앉아 있어요)
SEATS = [
    {"id": "wheel", "label": "🎡 대관람차 타기", "board": "board-wheel", "parts": GNAMES, "local": [0.0, -1.45 - 0.8, 0.0], "look": [-1.0, 0.0, 0.0],
     "lap": "tp-wheel", "hint": "대관람차에 탔어! 천천히 꼭대기까지 올라가. 화면을 끌면 둘러볼 수 있어. 꼭대기에서 빛 구슬을 찾아 봐!",
     "done": "한 바퀴 다 돌았어! 꼭대기에서 바다가 정말 넓게 보였지?"},
    {"id": "disco", "label": "🪩 디스코팡팡 타기", "board": "board-disco", "parts": ["tp-bowl"],
     "local": [round(4.0 * math.cos(t_seat), 3), 1.45 - 0.6, round(4.0 * math.sin(t_seat), 3)], "look": [round(-math.cos(t_seat), 3), 0.0, round(-math.sin(t_seat), 3)],
     "dur": 42, "dj": True, "hint": "디스코팡팡에 앉았어! 손잡이 꽉 잡아!", "done": "휴~ 어지러워! 그래도 재밌었다!"},
]
extras = E.base_extras(SPOTS, boardable=False)
extras["seats"] = SEATS
for g_ in TP.SIGNS: g_["at"] = [round(g_["at"][0] + OX, 3), g_["at"][1], round(g_["at"][2] + OZ, 3)]
extras["signs"] = list(extras.get("signs") or []) + TP.SIGNS                          # 정문·매표소·바이킹 간판 글자
walk_props = Mesh()
if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "themepark.glb"
    E.tick("parts"); print("tris: walk", len(walk.i) // 3, "parts", len(PARTS))
    E.save_scene(out, "themepark", [(walk, "walk", 200.0), (near, "walk-rail", 300.0), (far, "nowalk-rail", 300.0), (E.hill, "nowalk-hill", 400.0),
                                    (E.sc, "nowalk-city", 400.0), (E.land, "nowalk-land", 700.0), (E.harbor_m, "nowalk-harbor", 500.0)] + E.ENV_VIEW_STATIONS, PARTS, extras,
                 bake={"walk-rail": ("1", "350000")})
    print("spots", SPOTS)
