"""트라이볼 AI 모델(Rodin)의 '세 그릇이 만나는 가운데 밑' 천장을 둥근 천장(볼트)처럼 들어 올립니다. (2026-12-06)

왜: AI 모델은 그릇 사이 천장이 물 위 2 m 쯤에 납작하게 깔려 있어 밑으로 들어갈 수 없었어요.
실제 트라이볼은 그릇 사이 아치 밑이 높게 트여 있고, 가운데에 천장에서 내려오는 콘크리트 원뿔 기둥이 서 있어요
(그 기둥은 tools/make_central_park.py 가 따로 만들어요).

어떻게: 꼭짓점을 걸어 보기 장면 좌표(미터)로 옮겨 계산하고, 위아래로만 움직여요(모양 이어짐·텍스처 좌표는 그대로).
  들어 올리는 양 = LIFT × J(가운데에서 거리) × G(높이)
  - J: 가운데 9 m 안은 1, 19 m 까지 천천히 0. 한 기둥(같은 x, z) 안에서는 위아래 순서가 그대로라 면이 겹치지 않고,
    옆으로도 완만해서 가파른 벽이 거의 뒤집히지 않아요. 그릇 밑동 벽은 0.6 m 아래가 그대로라 땅에 붙은 채 위로 늘어나요.
  - G(y): 0.4 m 아래(땅·물 밑에 묻힌 받침)는 그대로, 2.4~3.2 m(지금 천장 둘레)는 다 올리고, 11 m 위(그릇 몸통·지붕)는 그대로.
    오르내리는 폭(2 m, 7.8 m)이 넉넉해서 면이 겹치지 않아요. 가느다란 조각 몇 개만 뒤집히는데, 넓이 0.02 m² 이상 면만 고쳐요.
  - 움직인 꼭짓점의 법선은 둘레 삼각형으로 다시 계산해요(같은 자리 꼭짓점끼리 묶어서).

사용: python tools/tribowl_vault.py <압축 전 원본.glb> <지금 웹용.glb(텍스처를 가져옴)> <출력.glb>
  압축 전 원본: git show 30031c7^:assets/tribowl-tripo/tribowl-rodin-v2.glb > tribowl_orig.glb
  출력은 meshopt 로 압축해 저장해요. 지도·걸어 보기 둘 다 이 파일을 써요.
"""
import json, struct, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshopt_enc import compress_file

# 걸어 보기에서 잰 이 모델의 놓임 (mesh.matrixWorld: 90° 돌림, 가로 45배·세로 25.9배, sink 1.8 포함)
MX, MY, MZ = 386.0733381029414, 7.28, -38.21118000033508
SH, SV = 45.0, 25.903320229040254
CORE = (387.5, -35.5)          # 세 그릇이 만나는 가운데 (make_central_park.py TB_CORE)
LIFT = 3.9                     # 가운데 천장 2.1 m → 약 6 m
R_IN, R_OUT = 8.0, 20.0        # 가운데에서 8 m 안은 다 올리고 20 m 까지 아주 천천히 줄여요 (가파른 벽이 뒤집히지 않게)


def read_glb(p):
    b = open(p, "rb").read(); L = struct.unpack("<I", b[12:16])[0]
    js = json.loads(b[20:20 + L]); bl = struct.unpack("<I", b[20 + L:24 + L])[0]
    return js, b[28 + L:28 + L + bl]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def main(src, tex_src, dst):
    js, bin_ = read_glb(src)
    pr = js["meshes"][0]["primitives"][0]
    # 꼭짓점 (가지런한 20바이트 줄: 위치 int16×3 | 법선 int16×3 | uv uint16×2)
    a = js["accessors"][pr["attributes"]["POSITION"]]; bv = js["bufferViews"][a["bufferView"]]; st = bv["byteStride"]; nv = a["count"]
    base = bv.get("byteOffset", 0)
    raw = np.frombuffer(bin_, np.uint8, nv * st, base).reshape(nv, st).copy()
    def field(acc_i, n, dt):
        off = js["accessors"][acc_i].get("byteOffset", 0)
        return raw[:, off:off + n].copy().view(dt).reshape(nv, -1)
    Q = field(pr["attributes"]["POSITION"], 6, np.int16).astype(np.float64)
    N = field(pr["attributes"]["NORMAL"], 6, np.int16).astype(np.float64)
    UV = field(pr["attributes"]["TEXCOORD_0"], 4, np.uint16)
    ia = js["accessors"][pr["indices"]]; ibv = js["bufferViews"][ia["bufferView"]]
    I = np.frombuffer(bin_, np.uint32, ia["count"], ibv.get("byteOffset", 0) + ia.get("byteOffset", 0)).reshape(-1, 3).astype(np.int64)

    q = Q / 32767; X = q[:, 2] * SH + MX; Y = q[:, 1] * SV + MY; Z = -q[:, 0] * SH + MZ
    G = smooth(0.4, 2.4, Y) * (1 - smooth(3.2, 11.0, Y))
    rc = np.hypot(X - CORE[0], Z - CORE[1]); J = 1 - smooth(R_IN, R_OUT, rc)
    dy = LIFT * J * G
    # 같은 자리 꼭짓점(텍스처 이음매)은 같은 양만큼. 가파른 면(아치 둘레 벽)이 뒤집히면 그 삼각형 세 꼭짓점을
    # 셋 중 가장 작게 올린 값에 맞춰요 → 뒤집힌 면이 없을 때까지 되풀이 (들쭉날쭉한 찢김 없이 매끈하게)
    key = np.round(np.stack([X, Y, Z], 1) * 1000).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True); weld = weld.reshape(-1); nw = weld.max() + 1
    Tw = weld[I]; Pw = np.zeros((nw, 3)); Pw[weld] = np.stack([X, Y, Z], 1)
    d = np.zeros(nw); np.maximum.at(d, weld, dy)
    TA = Tw[(d[Tw] > 1e-4).any(1)]
    n1 = np.cross(Pw[TA[:, 1]] - Pw[TA[:, 0]], Pw[TA[:, 2]] - Pw[TA[:, 0]])
    big = np.linalg.norm(n1, axis=1) / 2 > 0.02; TA, n1 = TA[big], n1[big]                # 눈에 보이는 면만
    for it in range(400):
        P2 = Pw.copy(); P2[:, 1] += d
        f = np.sum(n1 * np.cross(P2[TA[:, 1]] - P2[TA[:, 0]], P2[TA[:, 2]] - P2[TA[:, 0]]), 1) <= 0
        if not f.any(): break
        Fv = TA[f]; mn = d[Fv].min(1)
        for k in range(3): np.minimum.at(d, Fv[:, k], mn)
    assert not f.any(), "뒤집힌 면이 남았어요"
    cut = d[weld] < dy - 1e-3
    print(f"뒤집힘 고치기 {it} 번, 덜 올린 꼭짓점 {cut.sum()} 개", np.round(np.stack([X, Y, Z], 1)[cut][::max(1, cut.sum() // 12)], 1).tolist())
    dy = d[weld]
    moved = dy > 1e-4
    print(f"꼭짓점 {nv} 개 중 {moved.sum()} 개를 올려요 (최대 {dy.max():.2f} m)")
    Y2 = Y + dy
    # 법선 다시: 같은 자리 꼭짓점을 묶어 면 법선(넓이 가중)을 더해요 — 움직인 꼭짓점과 그 이웃 면만
    P2 = np.stack([X, Y2, Z], 1)
    touch = moved[I].any(1)
    T = I[touch]; fn = np.cross(P2[T[:, 1]] - P2[T[:, 0]], P2[T[:, 2]] - P2[T[:, 0]])
    acc_n = np.zeros((weld.max() + 1, 3))
    for k in range(3): np.add.at(acc_n, weld[T[:, k]], fn)
    nn = acc_n[weld[moved]]; ln = np.linalg.norm(nn, axis=1, keepdims=True); ok = ln[:, 0] > 1e-12
    # 장면 법선 → 모델 안 법선: 놓임 행렬 A 의 전치를 곱해요 (A: qx→-z·45, qy→y·25.9, qz→x·45)
    nm = np.zeros_like(nn); nm[:, 0] = -nn[:, 2] * SH; nm[:, 1] = nn[:, 1] * SV; nm[:, 2] = nn[:, 0] * SH
    nm = nm[ok] / np.linalg.norm(nm[ok], axis=1, keepdims=True)
    # 원래 법선이 바깥을 보던 쪽을 따라요 (AI 모델 면 방향이 고르지 않을 수 있어서)
    idx = np.nonzero(moved)[0][ok]; old = N[idx] / 32767
    nm *= np.sign(np.sum(nm * old, 1) + 1e-9)[:, None]
    N[idx] = np.round(nm * 32767)
    # 장면 y → 모델 y
    Qy = np.round((Y2 - MY) / SV * 32767); assert Qy.max() <= 32767 and Qy.min() >= -32767
    Q[:, 1] = Qy

    # 새 GLB: 위치·법선·uv 를 따로 담고(8·8·4 바이트 줄), 텍스처는 지금 웹용 파일에서 가져와요
    tjs, tbin = read_glb(tex_src)
    out, views = bytearray(), []
    def add(data, **kw):
        off = len(out); out.extend(data); out.extend(bytes((4 - len(data) % 4) % 4))
        views.append(dict(buffer=0, byteOffset=off, byteLength=len(data), **kw)); return len(views) - 1
    imgs = []
    for im in tjs["images"]:
        tv = tjs["bufferViews"][im["bufferView"]]
        imgs.append(dict(mimeType=im["mimeType"], bufferView=add(tbin[tv.get("byteOffset", 0):tv.get("byteOffset", 0) + tv["byteLength"]])))
    pad = lambda A: np.concatenate([A.astype(np.int16), np.zeros((nv, 1), np.int16)], 1).tobytes()
    vp = add(pad(Q), byteStride=8, target=34962); vn = add(pad(N), byteStride=8, target=34962)
    vu = add(np.ascontiguousarray(UV, np.uint16).tobytes(), byteStride=4, target=34962)
    vi = add(I.astype(np.uint32).tobytes(), target=34963)
    pa = dict(js["accessors"][pr["attributes"]["POSITION"]]); pa.update(bufferView=vp, byteOffset=0)
    na = dict(js["accessors"][pr["attributes"]["NORMAL"]]); na.update(bufferView=vn, byteOffset=0)
    ua = dict(js["accessors"][pr["attributes"]["TEXCOORD_0"]]); ua.update(bufferView=vu, byteOffset=0)
    xa = dict(ia); xa.update(bufferView=vi, byteOffset=0)
    js2 = dict(asset={"version": "2.0", "generator": "tribowl_vault.py"}, scene=0, scenes=js["scenes"], nodes=js["nodes"],
               meshes=[{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": pr.get("material", 0)}]}],
               accessors=[pa, na, ua, xa], bufferViews=views, buffers=[{"byteLength": len(out)}],
               materials=tjs["materials"], textures=tjs["textures"], samplers=tjs.get("samplers", []), images=imgs,
               extensionsUsed=[e for e in tjs.get("extensionsUsed", []) if e != "EXT_meshopt_compression"])
    if "KHR_mesh_quantization" in js2["extensionsUsed"]: js2["extensionsRequired"] = ["KHR_mesh_quantization"]
    jb = json.dumps(js2, separators=(",", ":"), ensure_ascii=False).encode(); jb += b" " * ((4 - len(jb) % 4) % 4)
    bb = bytes(out)
    with open(dst, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(jb) + len(bb)))
        f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
        f.write(struct.pack("<I4s", len(bb), b"BIN\x00")); f.write(bb)
    compress_file(dst)


if __name__ == "__main__":
    main(*sys.argv[1:4])
