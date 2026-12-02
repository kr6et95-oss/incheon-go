"""Tripo GLB 를 웹용으로 줄입니다: 꼭짓점 묶기(vertex clustering) + 텍스처 축소.
사용: python3 shrink_glb.py in.glb out.glb [목표 삼각형 수] [텍스처 크기] [normal]"""
import sys, json, struct, io
import numpy as np
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
target = int(sys.argv[3]) if len(sys.argv) > 3 else 80000
tex_size = int(sys.argv[4]) if len(sys.argv) > 4 else 1024
# 다섯 번째 인자로 normal 을 주면 노멀맵도 넣습니다. 기본은 뺍니다(이음매 줄무늬가 생기기 쉽고 용량도 큼).
keep_normal = len(sys.argv) > 5 and sys.argv[5] == 'normal'

with open(src, 'rb') as f:
    f.read(12)
    clen, _ = struct.unpack('<II', f.read(8)); js = json.loads(f.read(clen))
    blen, _ = struct.unpack('<II', f.read(8)); bin_ = f.read(blen)

def view(i):
    bv = js['bufferViews'][i]; o = bv.get('byteOffset', 0)
    return bin_[o:o + bv['byteLength']]
def acc(i, dtype, comps):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.frombuffer(bin_, dtype=dtype, count=a['count'] * comps, offset=o).reshape(-1, comps) if comps > 1 else np.frombuffer(bin_, dtype=dtype, count=a['count'], offset=o)

prim = js['meshes'][0]['primitives'][0]
P = acc(prim['attributes']['POSITION'], np.float32, 3).astype(np.float64)
UV = acc(prim['attributes']['TEXCOORD_0'], np.float32, 2).astype(np.float64)
ia = js['accessors'][prim['indices']]
idt = {5125: np.uint32, 5123: np.uint16}[ia['componentType']]
I = acc(prim['indices'], idt, 1).astype(np.int64).reshape(-1, 3)
import os
if os.environ.get('SHRINK_MASK'):
    I = I[np.load(os.environ['SHRINK_MASK'])]
    _u = np.unique(I); _r = -np.ones(len(P), np.int64); _r[_u] = np.arange(len(_u))
    P, UV, I = P[_u], UV[_u], _r[I]
print('in  verts', len(P), 'tris', len(I))

lo, hi = P.min(0), P.max(0); diag = np.linalg.norm(hi - lo)
# UV 섬(차트)이 다른 꼭짓점끼리는 합치지 않습니다. 이음매에서는 꼭짓점이 따로 저장되므로,
# 삼각형으로 이어진 꼭짓점 묶음(연결 요소) 하나가 곧 UV 섬 하나입니다.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]]])
ncomp, comp = connected_components(coo_matrix((np.ones(len(_e), np.int8), (_e[:, 0], _e[:, 1])), shape=(len(P), len(P))), directed=False)
comp = comp.astype(np.int64)
print('uv islands', ncomp)

def cluster(h):
    cell = np.floor((P - lo) / h).astype(np.int64)
    ckey = (cell[:, 0] * 4096 + cell[:, 1]) * 4096 + cell[:, 2]
    key = ckey * ncomp + comp
    uniq, inv = np.unique(key, return_inverse=True)
    cluster.ckey = ckey
    T = inv[I]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    return len(uniq), inv, T[ok]

# 목표 삼각형 수에 맞는 격자 크기를 이분법으로 찾습니다.
a, b = diag / 4000, diag / 20
for _ in range(18):
    h = (a * b) ** 0.5
    n, inv, T = cluster(h)
    if len(T) > target: a = h
    else: b = h
n, inv, T = cluster(b)
# 같은 삼각형 중복 제거
Ts = np.sort(T, axis=1)
_, first = np.unique(Ts, axis=0, return_index=True)
T = T[np.sort(first)]
cnt = np.bincount(inv, minlength=n).astype(np.float64)
# 위치는 UV 섬과 상관없이 격자 칸마다 하나로 정합니다. 섬 경계의 꼭짓점들이 같은 자리에 놓여야 틈이 생기지 않습니다.
_, cinv = np.unique(cluster.ckey, return_inverse=True)
ccnt = np.bincount(cinv).astype(np.float64)
CP = np.stack([np.bincount(cinv, weights=P[:, k]) / ccnt for k in range(3)], 1)
first_of_cluster = np.zeros(n, np.int64); first_of_cluster[inv] = np.arange(len(inv))
NP = CP[cinv[first_of_cluster]]
# UV 는 평균 내지 않고, 묶음의 중심에 가장 가까운 원래 꼭짓점의 값을 그대로 씁니다(이음매 번짐 방지).
d2 = ((P - NP[inv]) ** 2).sum(1)
order = np.lexsort((d2, inv)); firsts = order[np.r_[True, inv[order][1:] != inv[order][:-1]]]
NUV = UV[firsts]
# 쓰이지 않는 꼭짓점 정리
used = np.unique(T); remap = -np.ones(n, np.int64); remap[used] = np.arange(len(used))
NP, NUV, T = NP[used], NUV[used], remap[T]
# 면적 가중 법선. 같은 위치(UV 이음매)의 꼭짓점끼리는 법선을 공유해 이음매가 보이지 않게 합니다.
fn = np.cross(NP[T[:, 1]] - NP[T[:, 0]], NP[T[:, 2]] - NP[T[:, 0]])
pk = np.round((NP - lo) / (b * 0.25)).astype(np.int64)
pkey = (pk[:, 0] * 65536 + pk[:, 1]) * 65536 + pk[:, 2]
_, pinv = np.unique(pkey, return_inverse=True)
acc_n = np.zeros((pinv.max() + 1, 3))
for k in range(3): np.add.at(acc_n, pinv[T[:, k]], fn)
NN = acc_n[pinv]; NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)
print('out verts', len(NP), 'tris', len(T), 'cell', b)

def shrink_image(i, quality=86, mode='RGB'):
    im = Image.open(io.BytesIO(view(js['images'][i]['bufferView']))).convert(mode)
    im = im.resize((tex_size, tex_size), Image.LANCZOS)
    out = io.BytesIO(); im.save(out, 'JPEG', quality=quality, optimize=True); return out.getvalue()

mat = js['materials'][0]; pbr = mat['pbrMetallicRoughness']
base = shrink_image(js['textures'][pbr['baseColorTexture']['index']]['source'])
normal = shrink_image(js['textures'][mat['normalTexture']['index']]['source'], quality=88) if keep_normal and 'normalTexture' in mat else None

chunks = []; views = []
def add(data, target=None):
    off = sum(len(c) for c in chunks)
    pad = (-len(data)) % 4
    chunks.append(data + b'\x00' * pad)
    v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: v['target'] = target
    views.append(v); return len(views) - 1

p32 = NP.astype(np.float32); n32 = NN.astype(np.float32); uv32 = NUV.astype(np.float32); i32 = T.astype(np.uint32)
vp = add(p32.tobytes(), 34962); vn = add(n32.tobytes(), 34962); vt = add(uv32.tobytes(), 34962); vi = add(i32.tobytes(), 34963)
images = [{'bufferView': add(base), 'mimeType': 'image/jpeg', 'name': 'basecolor'}]
textures = [{'source': 0, 'sampler': 0}]
material = {'name': mat.get('name', 'material'), 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 0.92}}
if normal:
    images.append({'bufferView': add(normal), 'mimeType': 'image/jpeg', 'name': 'normal'})
    textures.append({'source': 1, 'sampler': 0}); material['normalTexture'] = {'index': 1}
out = {
    'asset': {'version': '2.0', 'generator': 'INCHEON GO shrink.py (from Tripo export)'},
    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': js['nodes'][0].get('name', 'model'), 'mesh': 0}],
    'meshes': [{'primitives': [{'mode': 4, 'material': 0, 'indices': 3, 'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}}]}],
    'accessors': [
        {'bufferView': vp, 'componentType': 5126, 'count': len(p32), 'type': 'VEC3', 'min': p32.min(0).tolist(), 'max': p32.max(0).tolist()},
        {'bufferView': vn, 'componentType': 5126, 'count': len(n32), 'type': 'VEC3'},
        {'bufferView': vt, 'componentType': 5126, 'count': len(uv32), 'type': 'VEC2'},
        {'bufferView': vi, 'componentType': 5125, 'count': int(i32.size), 'type': 'SCALAR'},
    ],
    'materials': [material], 'textures': textures, 'images': images,
    'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}],
    'bufferViews': views, 'buffers': [{'byteLength': sum(len(c) for c in chunks)}],
}
jb = json.dumps(out, separators=(',', ':')).encode(); jb += b' ' * ((-len(jb)) % 4)
bb = b''.join(chunks)
with open(dst, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(jb) + 8 + len(bb)))
    f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
    f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
print('size MB', round((28 + len(jb) + len(bb)) / 1e6, 2), 'bbox', (hi - lo).round(3).tolist())
