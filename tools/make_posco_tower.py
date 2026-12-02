"""포스코타워-송도(높이 305 m)를 코드로 만들어 GLB 로 저장합니다. (AI 생성 아님)

모양: 바닥은 사다리꼴에 가까운 사각형, 꼭대기는 삼각형입니다.
공원 쪽(북서) 긴 변이 위로 갈수록 좁아져 꼭대기에서 한 점으로 모이고,
나머지 세 면이 그 점을 향해 기울어집니다. 지붕은 그 점이 가장 높은 경사 지붕입니다.

바닥 윤곽은 OpenStreetMap 건물 외곽선에서 가져왔습니다. 좌표 단위는 미터이고
x = 동쪽, y = 위, z = 남쪽이라 게임에서는 회전·크기 조절 없이 그대로 놓습니다.

사용: python3 tools/make_posco_tower.py assets/posco-tower/posco-tower.glb
"""
import sys, json, struct, io
import numpy as np
from PIL import Image

out_path = sys.argv[1] if len(sys.argv) > 1 else 'posco-tower.glb'
H = 305.0
FLOORS = 68

# OSM 외곽선(랜드마크 중심 기준, 동쪽·북쪽 미터)
V1, V2, V3, V4, V5, V6 = [np.array(p, float) for p in
                          [(-2.6, 22.8), (11.1, 18.5), (33.9, -24.5), (10.2, -52.0), (-32.1, -30.7), (-35.4, -17.4)]]

def intersect(p, d, q, e):
    t = np.linalg.solve(np.array([d, -e]).T, q - p)[0]
    return p + d * t

# 모서리가 깎인 두 곳(북·서)을 원래 꼭짓점으로 되돌려 사각형 바닥을 만듭니다.
N = intersect(V6, V1 - V6, V3, V2 - V3)
W = intersect(V1, V6 - V1, V4, V5 - V4)
E, S = V3, V4
centroid = (N + E + S + W) / 4

def toward_center(p, k):
    return p + (centroid - p) * k

P2 = toward_center((W + N) / 2, 0.10)   # 꼭대기의 뾰족한 점(공원 쪽)
E2 = toward_center(E, 0.07)
S2 = toward_center(S, 0.07)
H_PEAK, H_BACK = H, H - 20.0

def v3(p, h):
    """(동, 북) + 높이 → glTF 좌표 (x 동, y 위, z 남)"""
    return np.array([p[0], h, -p[1]])

TILE = 12.0  # 텍스처 한 장이 덮는 가로 길이(m)
pos, nrm, uv, idx = [], [], [], []

def add_face(b0, b1, t0, t1, h0, h1, rows=34, cols=8):
    """바닥 모서리 b0→b1 과 꼭대기 모서리 t0→t1 사이를 잇는 면. 바깥에서 볼 때 b0 가 왼쪽입니다."""
    base = len(pos)
    grid = np.zeros((rows + 1, cols + 1, 3))
    for r in range(rows + 1):
        t = r / rows
        left = v3(b0 + (t0 - b0) * t, h0 * t)
        right = v3(b1 + (t1 - b1) * t, h1 * t)
        width = np.linalg.norm(right - left)
        for c in range(cols + 1):
            s = c / cols
            p = left + (right - left) * s
            grid[r, c] = p
            pos.append(p)
            uv.append(((s - 0.5) * width / TILE, 1.0 - p[1] / H))
    # 법선: 격자 이웃으로 계산
    for r in range(rows + 1):
        for c in range(cols + 1):
            du = grid[r, min(c + 1, cols)] - grid[r, max(c - 1, 0)]
            dv = grid[min(r + 1, rows), c] - grid[max(r - 1, 0), c]
            n = np.cross(du, dv)
            ln = np.linalg.norm(n)
            if ln < 1e-9:  # 한 점으로 모이는 꼭대기 줄
                du = grid[r - 1, cols] - grid[r - 1, 0]
                n = np.cross(du, dv); ln = np.linalg.norm(n)
            nrm.append(n / ln)
    for r in range(rows):
        for c in range(cols):
            a = base + r * (cols + 1) + c
            b = a + 1
            d = a + cols + 1
            e = d + 1
            idx.extend([a, b, e, a, e, d])

# 바깥에서 봤을 때 왼쪽→오른쪽 순서(위에서 보면 시계 반대 방향으로 도는 순서: N→W→S→E)
add_face(N, W, P2, P2, H_PEAK, H_PEAK)        # 북서면: 위로 갈수록 좁아지는 삼각형
add_face(W, S, P2, S2, H_PEAK, H_BACK)        # 남서면
add_face(S, E, S2, E2, H_BACK, H_BACK)        # 남동면
add_face(E, N, E2, P2, H_BACK, H_PEAK)        # 북동면

glass_count = len(pos)
glass_idx = list(idx)

# 지붕(경사 삼각형)과 모서리 흰 띠는 무늬 없는 두 번째 재질로 만듭니다.
pos2, nrm2, idx2 = [], [], []
roof = [v3(P2, H_PEAK), v3(S2, H_BACK), v3(E2, H_BACK)]
rn = np.cross(roof[1] - roof[0], roof[2] - roof[0]); rn /= np.linalg.norm(rn)
if rn[1] < 0:
    roof = [roof[0], roof[2], roof[1]]; rn = -rn
b = len(pos2); pos2.extend(roof); nrm2.extend([rn] * 3); idx2.extend([b, b + 1, b + 2])

center3 = np.array([centroid[0], 0, -centroid[1]])
def add_fin(p_bottom, p_top, width=1.1):
    """모서리를 따라 올라가는 밝은 띠(실제 건물의 모서리 마감)."""
    axis = p_top - p_bottom; axis /= np.linalg.norm(axis)
    mid = (p_bottom + p_top) / 2
    out = mid - center3; out[1] = 0; out -= axis * np.dot(out, axis); out /= np.linalg.norm(out)
    side = np.cross(axis, out); side /= np.linalg.norm(side)
    off = out * 0.25
    q = [p_bottom - side * width / 2 + off, p_bottom + side * width / 2 + off,
         p_top + side * width / 2 + off, p_top - side * width / 2 + off]
    b = len(pos2); pos2.extend(q); nrm2.extend([out] * 4)
    idx2.extend([b, b + 1, b + 2, b, b + 2, b + 3, b, b + 2, b + 1, b, b + 3, b + 2])

for bottom, top, h in [(N, P2, H_PEAK), (W, P2, H_PEAK), (S, S2, H_BACK), (E, E2, H_BACK)]:
    add_fin(v3(bottom, 0), v3(top, h))
# 꼭대기 테두리
for a, ha, c, hc in [(P2, H_PEAK, S2, H_BACK), (S2, H_BACK, E2, H_BACK), (E2, H_BACK, P2, H_PEAK)]:
    add_fin(v3(a, ha) - np.array([0, 0.6, 0]), v3(c, hc) - np.array([0, 0.6, 0]), width=1.4)

# ---- 유리 외벽 텍스처 (가로로 이어 붙는 무늬, 세로는 건물 전체 높이) ----
TW, TH = 512, 2048
rng = np.random.default_rng(7)
ys = np.linspace(0, 1, TH)[:, None]            # 0 = 꼭대기
top_col = np.array([150, 186, 222.0]); bottom_col = np.array([46, 78, 112.0])
img = top_col * (1 - ys) ** 1.3 + bottom_col * (1 - (1 - ys) ** 1.3)
img = np.repeat(img[:, None, :], TW, axis=1)
floor_h = TH / (FLOORS + 2.0)                   # 꼭대기 2층 높이는 옥상 띠
panes = 8
pane_w = TW // panes
for f in range(FLOORS + 2):
    y0 = int(f * floor_h); y1 = int((f + 1) * floor_h)
    shade = rng.uniform(0.92, 1.08, panes)
    for k in range(panes):
        img[y0:y1, k * pane_w:(k + 1) * pane_w] *= shade[k]
    img[y0:y0 + 3] = img[y0:y0 + 3] * 0.35 + np.array([214, 226, 236.0]) * 0.65   # 층 사이 밝은 띠
    img[y0 + 3:y0 + 5] *= 0.8
for k in range(panes):                           # 세로 창틀
    img[:, k * pane_w:k * pane_w + 2] *= 0.78
for f in (0, 1):                                 # 옥상 띠
    img[int(f * floor_h):int((f + 1) * floor_h)] = img[int(f * floor_h):int((f + 1) * floor_h)] * 0.4 + np.array([196, 206, 216.0]) * 0.6
for f in (18, 36, 53):                           # 기계실 층(어두운 띠)
    img[int(f * floor_h) + 3:int((f + 1) * floor_h)] *= 0.72
lobby = int((FLOORS + 2 - 3) * floor_h)          # 아래 3층 로비
img[lobby:] = img[lobby:] * 0.75 + np.array([20, 30, 40.0]) * 0.25
tex = io.BytesIO()
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(tex, 'JPEG', quality=88, optimize=True)
tex = tex.getvalue()

# ---- GLB 쓰기 ----
chunks, views = [], []
def add(data, target=None):
    off = sum(len(c) for c in chunks)
    chunks.append(data + b'\x00' * ((-len(data)) % 4))
    v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: v['target'] = target
    views.append(v); return len(views) - 1

p1 = np.array(pos, np.float32); n1 = np.array(nrm, np.float32); t1 = np.array(uv, np.float32); i1 = np.array(glass_idx, np.uint32)
p2 = np.array(pos2, np.float32); n2 = np.array(nrm2, np.float32); i2 = np.array(idx2, np.uint32)
acc = []
def accessor(view, ctype, count, typ, arr=None):
    a = {'bufferView': view, 'componentType': ctype, 'count': int(count), 'type': typ}
    if arr is not None: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    acc.append(a); return len(acc) - 1
a_p1 = accessor(add(p1.tobytes(), 34962), 5126, len(p1), 'VEC3', p1)
a_n1 = accessor(add(n1.tobytes(), 34962), 5126, len(n1), 'VEC3')
a_t1 = accessor(add(t1.tobytes(), 34962), 5126, len(t1), 'VEC2')
a_i1 = accessor(add(i1.tobytes(), 34963), 5125, i1.size, 'SCALAR')
a_p2 = accessor(add(p2.tobytes(), 34962), 5126, len(p2), 'VEC3', p2)
a_n2 = accessor(add(n2.tobytes(), 34962), 5126, len(n2), 'VEC3')
a_i2 = accessor(add(i2.tobytes(), 34963), 5125, i2.size, 'SCALAR')
img_view = add(tex)
gltf = {
    'asset': {'version': '2.0', 'generator': 'INCHEON GO make_posco_tower.py'},
    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'posco-tower', 'mesh': 0}],
    'meshes': [{'primitives': [
        {'mode': 4, 'material': 0, 'indices': a_i1, 'attributes': {'POSITION': a_p1, 'NORMAL': a_n1, 'TEXCOORD_0': a_t1}},
        {'mode': 4, 'material': 1, 'indices': a_i2, 'attributes': {'POSITION': a_p2, 'NORMAL': a_n2}},
    ]}],
    'materials': [
        {'name': 'glass', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 0.45}},
        {'name': 'trim', 'pbrMetallicRoughness': {'baseColorFactor': [0.86, 0.9, 0.94, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.6}},
    ],
    'textures': [{'source': 0, 'sampler': 0}],
    'images': [{'bufferView': img_view, 'mimeType': 'image/jpeg', 'name': 'curtain-wall'}],
    'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 33071}],
    'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': sum(len(c) for c in chunks)}],
}
jb = json.dumps(gltf, separators=(',', ':')).encode(); jb += b' ' * ((-len(jb)) % 4)
bb = b''.join(chunks)
with open(out_path, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(jb) + 8 + len(bb)))
    f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
    f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
print('saved', out_path, round((28 + len(jb) + len(bb)) / 1024), 'KB', 'tris', (i1.size + i2.size) // 3,
      'N', N.round(1), 'W', W.round(1), 'P', P2.round(1))
