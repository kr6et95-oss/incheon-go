"""답동성당 Tripo 모델의 짧은 본당(신랑)을 실제 길이에 맞게 늘립니다.

AI 가 만든 모델은 정면(종탑)은 좋지만 본당이 창 4칸뿐이라 실제(약 49m)보다 짧습니다.
모델 자신의 '창 한 칸'(버팀벽~버팀벽, 주기 PERIOD)을 잘라 N_EXTRA 번 복사해 끼워 넣고,
뒤쪽 끝벽을 그만큼 뒤로 밉니다. 같은 모델의 형태·텍스처를 그대로 쓰므로 이음매가 티 나지 않습니다.

사용법: python3 tools/extend_dapdong.py 원본.glb 결과.glb
"""
import sys, json, struct
import numpy as np

CUT = -0.162      # 자르는 위치(창 한가운데), 모델 좌표 z
PERIOD = 0.1227   # 버팀벽 간격
N_EXTRA = 5       # 끼워 넣을 칸 수

src, dst = sys.argv[1], sys.argv[2]
with open(src, "rb") as f:
    f.read(12)
    clen, _ = struct.unpack("<II", f.read(8)); js = json.loads(f.read(clen))
    blen, _ = struct.unpack("<II", f.read(8)); b = f.read(blen)

def acc(i, dt, c):
    a = js["accessors"][i]; bv = js["bufferViews"][a["bufferView"]]
    return np.frombuffer(b, dtype=dt, count=a["count"] * c, offset=bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)

pr = js["meshes"][0]["primitives"][0]
P = acc(pr["attributes"]["POSITION"], np.float32, 3).copy()
N = acc(pr["attributes"]["NORMAL"], np.float32, 3)
UV = acc(pr["attributes"]["TEXCOORD_0"], np.float32, 2)
I = acc(pr["indices"], np.uint32, 1).reshape(-1, 3).astype(np.int64)
ibv = js["bufferViews"][js["images"][0]["bufferView"]]
img = b[ibv["byteOffset"]: ibv["byteOffset"] + ibv["byteLength"]]

tz = P[I, 2]; zmin, zmax = tz.min(1), tz.max(1)
front = I[zmax >= CUT]                         # 종탑 + 앞쪽 칸 (그대로)
rear = I[zmin < CUT]                           # 뒤쪽 칸 + 끝벽 (뒤로 밀기)
bay = I[(zmax >= CUT) & (zmin < CUT + PERIOD)] # 복사할 한 칸 (경계 삼각형은 겹치게 포함)

parts = [(front, 0.0), (rear, -N_EXTRA * PERIOD)] + [(bay, -k * PERIOD) for k in range(1, N_EXTRA + 1)]
Ps, Ns, UVs, Is, base = [], [], [], [], 0
for tris, dz in parts:
    used, inv = np.unique(tris, return_inverse=True)
    p = P[used].copy(); p[:, 2] += dz
    Ps.append(p); Ns.append(N[used]); UVs.append(UV[used]); Is.append(inv.reshape(-1, 3) + base); base += len(used)
P2 = np.concatenate(Ps).astype(np.float32); N2 = np.concatenate(Ns).astype(np.float32)
UV2 = np.concatenate(UVs).astype(np.float32); I2 = np.concatenate(Is).astype(np.uint32)

def pad(x):
    return x + b"\x00" * ((4 - len(x) % 4) % 4)
chunks = [pad(P2.tobytes()), pad(N2.tobytes()), pad(UV2.tobytes()), pad(I2.tobytes()), pad(img)]
offs = np.cumsum([0] + [len(c) for c in chunks])
out = {
    "asset": {"version": "2.0", "generator": "extend_dapdong.py"},
    "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "dapdong", "mesh": 0}],
    "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}],
    "materials": js["materials"], "textures": js["textures"], "samplers": js.get("samplers", [{}]),
    "images": [{"bufferView": 4, "mimeType": js["images"][0]["mimeType"]}],
    "accessors": [
        {"bufferView": 0, "componentType": 5126, "count": len(P2), "type": "VEC3", "min": P2.min(0).tolist(), "max": P2.max(0).tolist()},
        {"bufferView": 1, "componentType": 5126, "count": len(N2), "type": "VEC3"},
        {"bufferView": 2, "componentType": 5126, "count": len(UV2), "type": "VEC2"},
        {"bufferView": 3, "componentType": 5125, "count": I2.size, "type": "SCALAR"},
    ],
    "bufferViews": [
        {"buffer": 0, "byteOffset": int(offs[0]), "byteLength": P2.nbytes, "target": 34962},
        {"buffer": 0, "byteOffset": int(offs[1]), "byteLength": N2.nbytes, "target": 34962},
        {"buffer": 0, "byteOffset": int(offs[2]), "byteLength": UV2.nbytes, "target": 34962},
        {"buffer": 0, "byteOffset": int(offs[3]), "byteLength": I2.nbytes, "target": 34963},
        {"buffer": 0, "byteOffset": int(offs[4]), "byteLength": len(img)},
    ],
    "buffers": [{"byteLength": int(offs[5])}],
}
jb = json.dumps(out, separators=(",", ":")).encode(); jb += b" " * ((4 - len(jb) % 4) % 4)
bb = b"".join(chunks)
with open(dst, "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + 8 + len(bb)))
    f.write(struct.pack("<I4s", len(jb), b"JSON")); f.write(jb)
    f.write(struct.pack("<I4s", len(bb), b"BIN\x00")); f.write(bb)
print("tris", len(I2), "size", P2.max(0) - P2.min(0), "bytes", 28 + len(jb) + len(bb))
