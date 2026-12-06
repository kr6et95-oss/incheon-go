"""AI(Tripo)로 만든 랜드마크 모델의 잡티를 지웁니다. (2026-12-08)

Tripo 모델은 건물 둘레 바닥까지 함께 만들어지는데, 사진에 안 보인 바닥 부분이 검고 흰 얼룩(위아래 면이 겹친 판)으로 남아
지도 위에서 잡티처럼 보였어요. 초지진은 보라색 깃발 조각이 공중에 떠 있었어요.
  - 바닥 정리(ground): 맨 아래 낮은 수평면 + 건물 윤곽 밖의 낮은 조각 + 떨어진 작은 섬을 지워요. 바닥은 지도(또는 코드로 만든 받침)가 대신 보여 줘요.
  - 바닥판 정리(plate): 비탈길이 모델에 붙은 홍예문은 길을 살리고, 맨 아래 바닥판(위·아래 겹친 면)만 지워요.
  - 초지진(chojijin): 깃발과 깃대(성벽 위로 솟은 보라 조각)를 지우고, 안쪽 여장에 번진 보라빛은 그림에서 돌빛으로 바꿔요.
모델의 원래 상자 크기(가장 바깥 꼭짓점)는 남겨 둬서, 게임이 맞추는 크기·위치(data/world.js 의 fit·footprint)가 그대로예요.

사용 (원본 Tripo GLB 로 해야 해요. 이미 정리한 파일에 다시 돌리면 더 지워져요):
  1) node tools/glb_decode.mjs <작업폴더> http://localhost:4173/assets/<id>/<id>.glb ...
  2) python tools/clean_tripo.py <작업폴더> [id ...]       → assets/<id>/<id>.glb 를 덮어써요
"""
import io, json, os, sys, colorsys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshopt_enc as ME

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ── 읽기 ────────────────────────────────────────────────────────────────
def load(src, stem):
    js = json.load(open(os.path.join(src, f"{stem}.glb.json"))); b = open(os.path.join(src, f"{stem}.glb.bin"), "rb").read()
    def acc(i):
        a = js["accessors"][i]; v = js["bufferViews"][a["bufferView"]]
        dt = np.dtype({5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]])
        n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; st = v.get("byteStride", dt.itemsize * n)
        rows = np.frombuffer(b, np.uint8, a["count"] * st, v["byteOffset"]).reshape(a["count"], st)[:, :dt.itemsize * n].copy().view(dt).reshape(a["count"], n)
        return rows if n > 1 else rows[:, 0]
    pr = js["meshes"][0]["primitives"][0]
    I = acc(pr["indices"]).astype(np.int64).reshape(-1, 3)
    P = acc(pr["attributes"]["POSITION"]).astype(np.float64) / 32767.0
    UV = acc(pr["attributes"]["TEXCOORD_0"]).astype(np.float64) / 65535.0
    iv = js["bufferViews"][js["images"][0]["bufferView"]]
    img = np.asarray(Image.open(io.BytesIO(b[iv["byteOffset"]:iv["byteOffset"] + iv["byteLength"]])).convert("RGB"))
    return dict(js=js, b=b, P=P, UV=UV, I=I, img=img)


def tri_colors(m, I=None):
    UV, img = m["UV"], m["img"]; I = m["I"] if I is None else I; H, W = img.shape[:2]; acc = np.zeros((len(I), 3))
    S = ((1 / 3, 1 / 3), (0.6, 0.2), (0.2, 0.6), (0.2, 0.2))
    for a, c in S:
        uv = UV[I[:, 0]] * (1 - a - c) + UV[I[:, 1]] * a + UV[I[:, 2]] * c
        x = np.clip((uv[:, 0] % 1) * W, 0, W - 1).astype(int); y = np.clip((uv[:, 1] % 1) * H, 0, H - 1).astype(int)
        acc += img[y, x]
    return acc / len(S)


def components(P, I, q=1e-4):
    """꼭짓점 위치가 같은 삼각형끼리 이어진 덩어리 번호 (UV 이음매로 갈라진 꼭짓점은 합쳐요)."""
    key = np.round(P / q).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); V = inv.ravel()[I]
    parent = np.arange(V.max() + 1)
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for a, c in ((0, 1), (1, 2)):
        for u, v in zip(V[:, a], V[:, c]):
            ru, rv = find(u), find(v)
            if ru != rv: parent[ru] = rv
    roots = np.array([find(x) for x in range(len(parent))])
    return np.unique(roots[V[:, 0]], return_inverse=True)[1].ravel()


def normals(P, I):
    n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def drop_islands(m, keep, minfrac=0.01):
    sub = np.nonzero(keep)[0]; comp = components(m["P"], m["I"][sub]); cnt = np.bincount(comp)
    keep = keep.copy(); keep[sub[cnt[comp] < minfrac * len(sub)]] = False; return keep


# ── 고르기 ──────────────────────────────────────────────────────────────
def ground(m, frac=0.05, grid=200, dil=2):
    P, I = m["P"], m["I"]; C = P[I].mean(1); N = normals(P, I); y0 = P[:, 1].min(); h = P[:, 1].max() - y0
    kill = (C[:, 1] < y0 + frac * h) & (np.abs(N[:, 1]) > 0.75)                       # 낮은 수평면
    lowband = P[I][:, :, 1].max(1) < y0 + frac * h * 1.6
    hi = C[:, 1] > y0 + 0.12 * h                                                       # 건물 윤곽 = 높은 삼각형이 덮는 칸
    lo = P[:, [0, 2]].min(0); span = (P[:, [0, 2]].max(0) - lo).max()
    cell = lambda xz: np.clip(((xz - lo) / span * (grid - 1)).astype(int), 0, grid - 1)
    occ = np.zeros((grid, grid), bool)
    for pts in (P[I[hi]][:, 0, [0, 2]], P[I[hi]][:, 1, [0, 2]], P[I[hi]][:, 2, [0, 2]], C[hi][:, [0, 2]]):
        c = cell(pts); occ[c[:, 0], c[:, 1]] = True
    for _ in range(dil):
        o = occ.copy(); o[1:] |= occ[:-1]; o[:-1] |= occ[1:]; o[:, 1:] |= occ[:, :-1]; o[:, :-1] |= occ[:, 1:]; occ = o
    out = np.zeros_like(occ); q = deque()                                              # 안쪽 구멍은 메워요
    for i in range(grid):
        for a, c in ((i, 0), (i, grid - 1), (0, i), (grid - 1, i)):
            if not occ[a, c] and not out[a, c]: out[a, c] = True; q.append((a, c))
    while q:
        a, c = q.popleft()
        for da, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = a + da, c + dc
            if 0 <= x < grid and 0 <= y < grid and not occ[x, y] and not out[x, y]: out[x, y] = True; q.append((x, y))
    c = cell(C[:, [0, 2]]); kill |= lowband & out[c[:, 0], c[:, 1]]
    return drop_islands(m, ~kill), None


def plate(m, frac=0.01):
    P, I = m["P"], m["I"]; C = P[I].mean(1); N = normals(P, I); y0 = P[:, 1].min(); h = P[:, 1].max() - y0
    return ~((np.abs(N[:, 1]) > 0.6) & (C[:, 1] < y0 + frac * h)), None


def chojijin(m):
    P, I, UV, img = m["P"], m["I"], m["UV"], m["img"]; C = P[I].mean(1)
    col = tri_colors(m); r, g, bb = col.T
    purple = (bb > g + 20) & (r > g + 5)
    lilac = (bb > g + 12) & (r > g + 2)                                                # 깃발 자리 안에서는 옅은 보라도 지워요
    # 깃발 네 개의 자리(모델 좌표 x0, x1, z0, z1): 그 안에서 둘레 성벽 꼭대기보다 높은 것(깃발·깃대)과 보라 조각을 지워요
    flags = [(-0.786, -0.717, -0.163, 0.111), (0.121, 0.166, -0.36, -0.092), (0.644, 0.756, -0.622, -0.554), (0.671, 0.716, -0.423, -0.281)]
    kill = np.zeros(len(I), bool)
    for x0, x1, z0, z1 in flags:
        inb = (C[:, 0] > x0 - 0.02) & (C[:, 0] < x1 + 0.02) & (C[:, 2] > z0 - 0.02) & (C[:, 2] < z1 + 0.02)
        ring = (C[:, 0] > x0 - 0.09) & (C[:, 0] < x1 + 0.09) & (C[:, 2] > z0 - 0.09) & (C[:, 2] < z1 + 0.09) & ~inb & ~purple
        top = np.percentile(C[ring, 1], 97)
        kill |= inb & ((C[:, 1] > top + 0.004) | lilac)
    comp = components(P, I); kill |= np.bincount(comp)[comp] < 300                     # 떨어진 깃발 조각
    keep = ~kill
    # 안쪽 여장(둥근 담)의 보라빛 → 따뜻한 돌빛. 그 삼각형들이 쓰는 그림 자리만 칠해요.
    hsv = np.array([colorsys.rgb_to_hsv(*(c / 255)) for c in col]); H = hsv[:, 0] * 360
    sat = (col.max(1) - col.min(1)) / np.maximum(col.max(1), 1)
    reg = (C[:, 0] > -0.6) & (C[:, 0] < 0.12) & (C[:, 2] > -0.5) & (C[:, 2] < 0.4) & (C[:, 1] > -0.03)
    sel = keep & (((H >= 210) & (H <= 350) & (sat > 0.05) & reg) | ((H >= 230) & (H <= 310) & (sat > 0.2)))
    Hh, W = img.shape[:2]; mask = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(mask)
    for t in I[sel]: d.polygon([(UV[k, 0] * W, UV[k, 1] * Hh) for k in t], fill=255)
    mk = np.asarray(mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
    a = np.asarray(Image.fromarray(img).convert("HSV")).astype(float)
    new = np.asarray(Image.fromarray(np.stack([np.where(mk > 0, 21, a[..., 0]), a[..., 1] * (1 - mk * 0.85), a[..., 2] * (1 - mk * 0.1)], -1)
                                     .astype(np.uint8), "HSV").convert("RGB")).astype(float)
    out = Image.fromarray((img * (1 - mk[..., None]) + new * mk[..., None]).clip(0, 255).astype(np.uint8))
    bio = io.BytesIO(); out.save(bio, "JPEG", quality=86)
    return keep, bio.getvalue()


RECIPES = {"chojijin": chojijin, "jemulpo-club": ground, "jajang-museum": ground, "open-port-museum": ground,
           "ganghwa-anglican": ground, "hongyemun": plate}


# ── 쓰기 ────────────────────────────────────────────────────────────────
def write(m, keep, path, image=None):
    """남길 삼각형만 쓰고 meshopt 로 다시 압축해요. 가장 바깥 꼭짓점 6개는 남겨 상자 크기를 지켜요. 그림은 압축 없이 그대로."""
    js, b = json.loads(json.dumps(m["js"])), m["b"]
    pr = js["meshes"][0]["primitives"][0]; acc = js["accessors"]; views = js["bufferViews"]
    I = m["I"][keep]; P = m["P"]
    used = np.unique(np.concatenate([I.ravel(), P.argmin(0), P.argmax(0)]))
    remap = -np.ones(len(P), np.int64); remap[used] = np.arange(len(used)); I = remap[I]; nv = len(used)
    parts, nviews = [], []
    def put(raw, **kw):
        off = sum(len(p) for p in parts); raw = bytes(raw); parts.append(raw + bytes((4 - len(raw) % 4) % 4))
        nviews.append({"buffer": 0, "byteOffset": off, "byteLength": len(raw), **kw}); return len(nviews) - 1
    for name, ai in pr["attributes"].items():
        a = acc[ai]; v = views[a["bufferView"]]; st = v["byteStride"]
        rows = np.frombuffer(b, np.uint8, a["count"] * st, v["byteOffset"]).reshape(a["count"], st)[used]
        a["bufferView"] = put(rows.tobytes(), byteStride=st, target=34962); a["count"] = nv; a["byteOffset"] = 0
    ia = acc[pr["indices"]]; ia["componentType"] = 5123 if nv < 65536 else 5125; ia["count"] = I.size; ia["byteOffset"] = 0
    ia["bufferView"] = put(I.astype(np.uint16 if nv < 65536 else np.uint32).tobytes(), target=34963)
    imgs = []
    for k, im in enumerate(js.get("images", [])):
        v = views[im["bufferView"]]; imgs.append((k, image if image is not None else b[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])); im["bufferView"] = -1
    js["bufferViews"] = nviews; bb = b"".join(parts); js["buffers"] = [{"byteLength": len(bb)}]
    ME._write_glb(path, js, bb); ME.compress_file(path, quiet=True)                   # 메시만 압축돼요
    js, bb = ME._read_glb(path); bb = bytearray(bb)
    for k, raw in imgs:                                                                 # 그림은 압축본 뒤에 그대로 붙여요
        bb += bytes((4 - len(bb) % 4) % 4); off = len(bb); bb += raw
        js["bufferViews"].append({"buffer": 0, "byteOffset": off, "byteLength": len(raw)}); js["images"][k]["bufferView"] = len(js["bufferViews"]) - 1
    js["buffers"][0]["byteLength"] = len(bb)
    js["asset"]["generator"] = js["asset"].get("generator", "") + " + clean_tripo.py"
    ME._write_glb(path, js, bytes(bb))
    return len(I), nv


if __name__ == "__main__":
    src = sys.argv[1]; ids = sys.argv[2:] or list(RECIPES)
    for stem in ids:
        m = load(src, stem); keep, image = RECIPES[stem](m)
        path = os.path.join(ROOT, "assets", stem, f"{stem}.glb"); before = os.path.getsize(path)
        tris, nv = write(m, keep, path, image)
        print(f"{stem}: 삼각형 {len(m['I'])} → {tris}, 파일 {before} → {os.path.getsize(path)} B")
