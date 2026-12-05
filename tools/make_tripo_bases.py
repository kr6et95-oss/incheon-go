"""AI(Tripo)로 만든 랜드마크 아래에 까는 '받침'(잔디 섬·마당·길·나무)을 코드로 만듭니다. (AI 생성 아님, 2026-12-05)

코드로 만든 랜드마크들은 잔디 섬 위에 서 있는데, Tripo 모델은 맨땅에 떠 있어 어울리지 않았어요.
건물은 Tripo 모델을 그대로 쓰고, 그 둘레만 코드로 만들어 assets/<id>/<id>-base.glb 로 저장합니다.
landmarks-3d.js 가 data/world.js 의 model.base 를 보고 건물과 함께 불러와요.

좌표는 미터, x = 동쪽, y = 위, z = 남쪽. 원점은 지도 위 건물 가운데이고, 방향은 실제 지도 방향(건물 회전과 무관)입니다.
FOOT 는 지도에 놓인 Tripo 건물이 차지하는 범위(x0, z0, x1, z1)로, 이 안에는 아무것도 놓지 않아요.
사용: python tools/make_tripo_bases.py            → 4곳 모두
      python tools/make_tripo_bases.py dapdong    → 한 곳만
"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glbkit import Mesh, save_small, hexcol, ground, blob, tree, ribbon, smooth_path, mix
from hanok import H, V, fort_wall, big_tree, bench, flowers, lantern

C = {k: hexcol(v) for k, v in dict(grass="#7fae58", grass2="#6c9c4b", edge="#8d9a6a", yard="#cfbc96", yard2="#c3ae88", path="#d7cdb6",
    pave="#c9c2b2", pave2="#b9b2a2", sand="#d8c9a0", sand2="#cbb98c", water="#5f9fbf", gravel="#c8bfae").items()}
SHRUB = ["#4f8f4a", "#5ea64c", "#6aa84f"]

FOOT = {"dapdong": (-24.5, -12.6, 25.4, 10.9), "jeondeungsa": (-11, -10.1, 10.9, 10.3),
        "gwangseongbo": (-6.6, -8.6, 6.6, 8.6), "jemulpo-club": (-13, -13.7, 9.8, 11.9)}


def ellipse(a, b, wob=1.2, seed=0):
    return lambda th: a * b / np.sqrt((b * np.cos(th)) ** 2 + (a * np.sin(th)) ** 2) + wob * np.sin(3 * th + seed) + wob * 0.6 * np.sin(5 * th + 1 + seed)


def island(m, rfun, paint=None, seed=0):
    """둥근 잔디 섬. paint(x, z) 가 색을 돌려주면 그 색(마당·모래 등)으로 칠합니다."""
    def col(x, z, t):
        c = mix(C["grass"], C["grass2"], 0.5 + 0.5 * np.sin(x * 0.31 + z * 0.37 + seed))
        if paint:
            p = paint(x, z)
            if p is not None: c = p
        return mix(c, C["edge"], max(0, t - 0.84) / 0.16)
    ground(m, rfun, C["grass"], C["edge"], rings=9, seg=64, colfun=col, drop=0.5)


def inside(foot, x, z, pad=1.5):
    x0, z0, x1, z1 = foot
    return x0 - pad < x < x1 + pad and z0 - pad < z < z1 + pad


def pavers(m, x0, z0, x1, z1, rng, step=1.4, y=0.03, skip=lambda x, z: False):
    for x in np.arange(x0, x1 - 0.1, step):
        for z in np.arange(z0, z1 - 0.1, step):
            if skip(x + step / 2, z + step / 2): continue
            c = mix(C["pave"], C["pave2"], rng.uniform(0, 1)); g = 0.08
            xa, xb, za, zb = x + g, min(x + step, x1) - g, z + g, min(z + step, z1) - g
            m.quad(V(xa, y, zb), V(xb, y, zb), V(xb, y, za), V(xa, y, za), c)


def shrubs(m, rng, n, rfun, rmin, rmax, avoid):
    for _ in range(n * 3):
        if n <= 0: break
        a = rng.uniform(0, 2 * np.pi); r = rfun(a) * rng.uniform(rmin, rmax); x, z = r * np.cos(a), r * np.sin(a)
        if avoid(x, z): continue
        blob(m, x, 0.35, z, rng.uniform(0.6, 1.1), hexcol(SHRUB[rng.integers(0, 3)]), seg=6); n -= 1


# ── 답동성당: 언덕 위 성당, 종탑(서쪽) 앞 광장과 둘레 정원 ─────────────────
def dapdong(m, rng):
    foot = FOOT["dapdong"]; R = ellipse(44, 27, seed=1)
    island(m, R, paint=lambda x, z: mix(C["yard"], C["yard2"], 0.5 + 0.5 * np.sin(x * 0.5)) if x < -24 and abs(z) < 13 else None, seed=1)
    pavers(m, -38, -9, -25, 9, rng)                                                       # 종탑 앞 광장
    ribbon(m, smooth_path([(-38, 0), (-46, 2)], n=4), 5.0, 0.03, C["path"])
    ribbon(m, smooth_path([(-25, 11.5), (0, 13.2), (25, 12.2)], n=10), 2.0, 0.03, C["path"])  # 성당 옆 산책길
    for x in (-34, -29): bench(m, x, -10.5, 0.0); bench(m, x, 10.5, np.pi)
    for x, z, r, h in [(-35, -15, 3.6, 10), (-35, 15, 3.4, 9.5), (33, -14, 4.2, 11), (34, 13, 4.0, 11), (8, -20, 3.2, 9), (-10, 19, 3.0, 9)]:
        big_tree(m, x, z, rng, r=r, h=h)
    for x, z in [(-20, -19), (20, -20), (20, 19), (-24, 18), (40, 0), (0, 21)]:
        tree(m, x, z, rng, kind="round", h=rng.uniform(5.5, 7))
    for x, z in [(-30, -6), (-30, 6)]: flowers(m, x, z, rng, n=10, spread=1.0)
    shrubs(m, rng, 14, R, 0.6, 0.92, lambda x, z: inside(foot, x, z, 3) or (x < -24 and abs(z) < 11))


# ── 전등사 대웅보전: 숲속 절 마당, 큰 나무와 소나무 ───────────────────────
def jeondeungsa(m, rng):
    foot = FOOT["jeondeungsa"]; R = ellipse(27, 27, wob=1.6, seed=2)
    yard = lambda x, z: mix(C["yard"], C["yard2"], 0.5 + 0.5 * np.sin(x * 0.7 + z * 0.2)) if abs(x) < 17 and 8 < z < 22 else None
    island(m, R, paint=yard, seed=2)
    for k in range(3):                                                                    # 대웅보전 앞 돌계단
        m.box((0, 0.0, 11.0 + 0.55 * k), (4.2, 0.36 - 0.12 * k, 0.55), H["stone3"] if k % 2 else H["stone"])
    ribbon(m, smooth_path([(0, 13), (0, 22), (-4, 30)], n=8), 3.0, 0.035, C["path"])
    gold = (H["gold"], H["gold2"], H["gold3"])
    big_tree(m, -16, 14, rng, r=3.8, h=12, cols=gold)                                     # 마당가 큰 은행나무
    big_tree(m, 17, 12, rng, r=3.6, h=11.5)
    for x, z in [(-19, -6), (-13, -17), (0, -21), (13, -18), (20, -5), (-22, 4), (22, 3)]:
        tree(m, x, z, rng, kind="korpine", h=rng.uniform(7, 9))
    for x, z in [(-7, -22), (7, -23), (-20, -14), (19, -14)]:
        tree(m, x, z, rng, kind="dark", h=rng.uniform(6, 8))
    for x in (-4.5, 4.5): lantern(m, x, 17, h=1.9)
    shrubs(m, rng, 12, R, 0.55, 0.92, lambda x, z: inside(foot, x, z, 2) or (abs(x) < 17 and 8 < z < 22))


# ── 광성보 안해루: 남북으로 이어지는 돌 성벽, 문을 지나는 길, 동쪽 바닷가 ─────
def gwangseongbo(m, rng):
    foot = FOOT["gwangseongbo"]; R = ellipse(30, 34, wob=1.4, seed=3)
    def paint(x, z):
        if x > 17: return mix(C["sand"], C["sand2"], 0.5 + 0.5 * np.sin(z * 0.6))       # 동쪽 갯가
        return None
    island(m, R, paint=paint, seed=3)
    fort_wall(m, [(0, -8.4), (0.8, -18), (3.5, -29)], Hw=4.0, T=2.4, rng=rng)              # 북쪽 성벽
    fort_wall(m, [(0, 8.4), (1.2, 19), (4.5, 30)], Hw=4.0, T=2.4, rng=rng)                 # 남쪽 성벽
    ribbon(m, smooth_path([(-29, 3), (-16, 1), (-6.6, 0)], n=8), 3.2, 0.035, C["gravel"])  # 문으로 가는 길
    ribbon(m, smooth_path([(6.6, 0), (14, 0.5), (24, 3)], n=8), 3.2, 0.035, C["gravel"])
    for x, z in [(-12, -12), (-20, -6), (-14, 11), (-22, 14), (-7, -22), (-9, 23), (10, -12), (12, 13), (-24, -16)]:
        tree(m, x, z, rng, kind="korpine", h=rng.uniform(6.5, 8.5))
    for x, z in [(21, -12), (22, 10), (20, 18)]:
        blob(m, x, 0.3, z, rng.uniform(0.9, 1.5), H["stone4"], seg=6)                     # 바닷가 바위
    shrubs(m, rng, 10, R, 0.55, 0.9, lambda x, z: inside(foot, x, z, 2) or abs(z) < 3 or x > 15 or abs(x - 1.5) < 3.5)


# ── 제물포구락부: 자유공원 비탈의 서양식 사교 클럽, 잔디 정원 ──────────────────
def jemulpo_club(m, rng):
    foot = FOOT["jemulpo-club"]; R = ellipse(25, 24, wob=1.3, seed=4)
    island(m, R, seed=4)
    ribbon(m, smooth_path([(-1, 12.5), (-1, 18), (-6, 26)], n=8), 2.6, 0.035, C["path"])
    pavers(m, -4.5, 12.2, 2.5, 16.4, rng, step=1.15)
    for x, z in [(-17, 15), (14, 16), (16, -15), (-18, -14), (18, 2), (-19, 1)]:
        tree(m, x, z, rng, kind="round", h=rng.uniform(6, 8))
    big_tree(m, 1, -20, rng, r=3.6, h=11)
    for x, z in [(-9, 18), (6, 18)]: flowers(m, x, z, rng, n=12, spread=1.4)
    for x in (-6.5, 4.5): bench(m, x, 21, np.pi)
    shrubs(m, rng, 12, R, 0.6, 0.92, lambda x, z: inside(foot, x, z, 2) or (abs(x + 1) < 3 and z > 11))


MODELS = {"dapdong": dapdong, "jeondeungsa": jeondeungsa, "gwangseongbo": gwangseongbo, "jemulpo-club": jemulpo_club}

if __name__ == "__main__":
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    for k, (lid, fn) in enumerate(MODELS.items()):
        if len(sys.argv) > 1 and lid not in sys.argv[1:]: continue
        m = Mesh(); fn(m, np.random.default_rng(300 + k))
        save_small(m, os.path.join(root, lid, f"{lid}-base.glb"), f"{lid} base")
