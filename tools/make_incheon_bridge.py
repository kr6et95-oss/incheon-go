"""인천대교(영종도~송도 바다 위 약 13 km, 가운데 사장교 1,480 m)를 코드로 만들어 GLB 로 저장합니다. (AI 생성 아님)

알려진 수치를 그대로 썼습니다: 주탑 높이 238.5 m, 주탑 사이 800 m, 양옆 260 m + 80 m,
상판 너비 33.4 m, 바다에서 상판까지 약 74 m. 주탑은 거꾸로 선 Y 자 모양입니다.
케이블 수(실제 208가닥)는 지도에서 잘 보이도록 줄이고 굵게 그렸습니다.

위치와 방향은 OpenStreetMap 의 다리 선에 맞췄습니다. 좌표 단위는 미터,
x = 동쪽, y = 위, z = 남쪽이라 게임에서는 회전·크기 조절 없이 그대로 놓습니다.

사용: python3 tools/make_incheon_bridge.py assets/incheon-bridge/incheon-bridge.glb
"""
import sys, json, struct, io
import numpy as np
from PIL import Image

out_path = sys.argv[1] if len(sys.argv) > 1 else 'incheon-bridge.glb'

AXIS = np.array([0.853, -0.522])     # 다리가 뻗은 방향(송도 쪽 → 남동), (동, 북)
SIDE = np.array([0.522, 0.853])      # 다리를 가로지르는 방향
CENTER = np.array([-2.5, -6.0])      # 주경간 한가운데(랜드마크 중심 기준 미터)

HALF, PYLON_S = 740.0, 400.0         # 사장교 절반 길이, 주탑 위치
DECK_W, DECK_T = 33.4, 3.2
TOWER_H = 238.5

def deck_y(s):                       # 상판 윗면 높이(가운데가 살짝 볼록)
    return 74.0 - 7.0 * (s / HALF) ** 2

def W(s, t, y):
    e, n = CENTER + AXIS * s + SIDE * t
    return np.array([e, y, -n])

class Mesh:
    def __init__(self): self.p, self.n, self.t, self.i = [], [], [], []
    def quad(self, a, b, c, d, away_from=None, uvs=None):
        nrm = np.cross(b - a, c - a); ln = np.linalg.norm(nrm)
        if ln < 1e-9: nrm = np.cross(c - a, d - a); ln = np.linalg.norm(nrm)
        nrm = nrm / ln
        if away_from is not None and np.dot(nrm, (a + b + c + d) / 4 - away_from) < 0:
            a, b, c, d = a, d, c, b; nrm = -nrm
            if uvs: uvs = [uvs[0], uvs[3], uvs[2], uvs[1]]
        k = len(self.p)
        self.p += [a, b, c, d]; self.n += [nrm] * 4; self.t += uvs if uvs else [(0, 0)] * 4
        self.i += [k, k + 1, k + 2, k, k + 2, k + 3]
    def hull(self, bottom, top):
        """네 점짜리 아래 테두리와 위 테두리를 잇는 기둥(위·아래 뚜껑 포함)."""
        c = (sum(bottom) + sum(top)) / 8
        for k in range(4):
            j = (k + 1) % 4
            self.quad(bottom[k], bottom[j], top[j], top[k], away_from=c)
        self.quad(*bottom, away_from=c); self.quad(*top, away_from=c)
    def beam(self, a, b, r):
        """a 에서 b 로 가는 세모 막대(케이블용)."""
        ax = b - a; ax /= np.linalg.norm(ax)
        u = np.cross(ax, [0, 1.0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u)
        ring = [u * r, (-0.5 * u + 0.866 * v) * r, (-0.5 * u - 0.866 * v) * r]
        mid = (a + b) / 2
        for k in range(3):
            j = (k + 1) % 3
            self.quad(a + ring[k], a + ring[j], b + ring[j], b + ring[k], away_from=mid)

concrete, cable, road, cap = Mesh(), Mesh(), Mesh(), Mesh()

def rect(s, t, y, ds, dt):
    """(s, t, y) 를 중심으로 한 가로 사각형 네 점. ds: 다리 방향 길이, dt: 가로 방향 길이."""
    return [W(s - ds / 2, t - dt / 2, y), W(s + ds / 2, t - dt / 2, y), W(s + ds / 2, t + dt / 2, y), W(s - ds / 2, t + dt / 2, y)]

# ---- 상판 ----
SEG = 74
edges = np.linspace(-HALF, HALF, SEG + 1)
for s0, s1 in zip(edges[:-1], edges[1:]):
    y0, y1 = deck_y(s0), deck_y(s1)
    h = DECK_W / 2
    top = [W(s0, -h, y0), W(s1, -h, y1), W(s1, h, y1), W(s0, h, y0)]
    bot = [W(s0, -h + 5, y0 - DECK_T), W(s1, -h + 5, y1 - DECK_T), W(s1, h - 5, y1 - DECK_T), W(s0, h - 5, y0 - DECK_T)]
    mid = (sum(top) + sum(bot)) / 8
    road.quad(*top, away_from=mid, uvs=[(0, s0 / 40), (0, s1 / 40), (1, s1 / 40), (1, s0 / 40)])
    concrete.quad(*bot, away_from=mid)
    concrete.quad(top[0], top[1], bot[1], bot[0], away_from=mid)
    concrete.quad(top[3], top[2], bot[2], bot[3], away_from=mid)
for s in (-HALF, HALF):                                             # 양 끝 막음
    y = deck_y(s); h = DECK_W / 2
    concrete.quad(W(s, -h, y), W(s, h, y), W(s, h - 5, y - DECK_T), W(s, -h + 5, y - DECK_T), away_from=W(0, 0, 60))

# ---- 주탑(거꾸로 선 Y 자) ----
LEG_BASE, LEG_WIDE, WIDE_Y, JOIN_Y = 13.0, 21.5, 64.0, 168.0
for ps in (-PYLON_S, PYLON_S):
    cap.hull(rect(ps, 0, 0.0, 30, 62), rect(ps, 0, 5.0, 26, 56))            # 바다 위 기초
    for sign in (-1, 1):
        # 기초 → 상판 아래(바깥으로 벌어짐) → 합쳐지는 곳(안으로 모임)
        concrete.hull(rect(ps, sign * LEG_BASE, 5.0, 9.0, 7.5), rect(ps, sign * LEG_WIDE, WIDE_Y, 8.0, 6.5))
        concrete.hull(rect(ps, sign * LEG_WIDE, WIDE_Y, 8.0, 6.5), rect(ps, sign * 3.2, JOIN_Y, 6.5, 5.5))
    concrete.hull(rect(ps, 0, WIDE_Y - 7, 7.0, 2 * LEG_WIDE), rect(ps, 0, WIDE_Y - 1, 7.0, 2 * LEG_WIDE))   # 상판 받침 가로보
    concrete.hull(rect(ps, 0, JOIN_Y - 6, 6.5, 12.0), rect(ps, 0, JOIN_Y + 4, 6.3, 9.0))                   # 두 다리가 만나는 곳
    concrete.hull(rect(ps, 0, JOIN_Y + 4, 6.3, 9.0), rect(ps, 0, TOWER_H, 4.6, 5.0))                       # 꼭대기 기둥

    # ---- 케이블: 주탑 위쪽에서 상판 양 가장자리로 부채꼴 ----
    N = 13
    for direction in (1, -1):
        toward_center = -np.sign(ps)                                   # 주경간 쪽이 간격이 넓습니다
        gap = 27.5 if direction == toward_center else 24.5
        for k in range(1, N + 1):
            s = ps + direction * (20 + gap * k)
            y_top = 176.0 + (k - 1) * 4.4
            for sign in (-1, 1):
                cable.beam(W(s, sign * (DECK_W / 2 - 1.2), deck_y(s) + 0.4), W(ps + direction * 1.5, sign * 1.6, y_top), 0.9)

# ---- 옆 경간 교각 ----
for s in (-HALF + 2, -HALF + 82, HALF - 82, HALF - 2):
    y = deck_y(s) - DECK_T
    for sign in (-1, 1):
        concrete.hull(rect(s, sign * 8.5, 0.0, 5.0, 6.0), rect(s, sign * 8.5, y, 4.0, 5.0))
    concrete.hull(rect(s, 0, y - 4, 4.5, 24.0), rect(s, 0, y, 4.5, 26.0))

# ---- 접속교: 영종도에서 송도까지 바다 위를 달리는 나머지 구간 ----
# OpenStreetMap 의 다리 선을 따라갑니다(랜드마크 중심 기준 동·북 미터). 사장교에서 멀어질수록 낮아집니다.
OFFSET = np.array([3.0, 6.5])        # 두 차로 선의 가운데로 옮기는 값
WEST = [(-4676, 6091), (-4295, 5493), (-2760, 3033), (-1766, 1422), (-1667, 1284), (-1561, 1148), (-1381, 944), (-1273, 836),
        (-1170, 745), (-948, 573), (-840, 499)]
EAST = [(928, -577), (1247, -722), (1391, -777), (1573, -839), (1778, -898), (1977, -940), (2195, -970), (2474, -993), (2615, -998),
        (2732, -1000), (2994, -987), (3102, -976), (3362, -936), (3816, -836), (5258, -522)]
APPROACH_W, APPROACH_T, LOW_Y, END_Y = 31.0, 2.6, 22.0, 12.0

def resample(points, step=60.0):
    pts = np.array(points, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); dist = np.concatenate([[0], np.cumsum(seg)])
    d = np.linspace(0, dist[-1], max(2, int(dist[-1] / step) + 1))
    # 꺾인 곳을 부드럽게: 두 번 평균 내어 둥글립니다(양 끝은 고정).
    xy = np.stack([np.interp(d, dist, pts[:, 0]), np.interp(d, dist, pts[:, 1])], 1)
    for _ in range(3):
        xy[1:-1] = (xy[:-2] + 2 * xy[1:-1] + xy[2:]) / 4
    return xy

def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def approach(points):
    """points[0] 이 사장교와 만나는 끝입니다."""
    xy = resample(points)
    seg = np.linalg.norm(np.diff(xy, axis=0), axis=1); dist = np.concatenate([[0], np.cumsum(seg)]); total = dist[-1]
    join_y = deck_y(HALF)
    y = LOW_Y + (join_y - LOW_Y) * (1 - smooth(dist / 1900.0))
    y = y - (LOW_Y - END_Y) * smooth((dist - (total - 1500.0)) / 1500.0)       # 육지에 닿으며 더 낮아짐
    tan = np.gradient(xy, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    def pt(i, side, h): e, n = xy[i] + nor[i] * side; return np.array([e, h, -n])
    hw = APPROACH_W / 2
    for i in range(len(xy) - 1):
        j = i + 1
        top = [pt(i, -hw, y[i]), pt(j, -hw, y[j]), pt(j, hw, y[j]), pt(i, hw, y[i])]
        bot = [pt(i, -hw + 5, y[i] - APPROACH_T), pt(j, -hw + 5, y[j] - APPROACH_T), pt(j, hw - 5, y[j] - APPROACH_T), pt(i, hw - 5, y[i] - APPROACH_T)]
        mid = (sum(top) + sum(bot)) / 8
        road.quad(*top, away_from=mid, uvs=[(0, dist[i] / 40), (0, dist[j] / 40), (1, dist[j] / 40), (1, dist[i] / 40)])
        concrete.quad(*bot, away_from=mid)
        concrete.quad(top[0], top[1], bot[1], bot[0], away_from=mid)
        concrete.quad(top[3], top[2], bot[2], bot[3], away_from=mid)
    for i in range(2, len(xy) - 1, 3):                                         # 약 180 m 마다 교각
        base = y[i] - APPROACH_T
        for side in (-7.5, 7.5):
            c0 = xy[i] + nor[i] * side
            def ring(h, half):
                return [np.array([c0[0] - half, h, -c0[1] - half]), np.array([c0[0] + half, h, -c0[1] - half]),
                        np.array([c0[0] + half, h, -c0[1] + half]), np.array([c0[0] - half, h, -c0[1] + half])]
            concrete.hull(ring(0.0, 3.0), ring(base, 2.4))

approach([tuple(CENTER + AXIS * -HALF)] + [tuple(np.array(q) + OFFSET) for q in WEST[::-1]])
approach([tuple(CENTER + AXIS * HALF)] + [tuple(np.array(q) + OFFSET) for q in EAST])

# ---- 도로 무늬(직접 그림): 가로 = 다리 너비, 세로 = 40 m 마다 반복 ----
TW, TH = 128, 256
img = np.zeros((TH, TW, 3)) + np.array([62, 64, 68.0])
img += (np.random.default_rng(3).random((TH, TW, 1)) - 0.5) * 10
def stripe(x0, x1, color, rows=slice(None)): img[rows, x0:x1] = color
stripe(0, 5, (176, 178, 176)); stripe(TW - 5, TW, (176, 178, 176))          # 양쪽 난간
stripe(61, 67, (186, 188, 186))                                            # 가운데 분리대
for x in (8, 57, 70, 119): stripe(x, x + 2, (232, 232, 226))                # 실선
for x in (24, 41, 86, 103): stripe(x, x + 1, (232, 232, 226), slice(0, 100))  # 점선
tex = io.BytesIO(); Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(tex, 'JPEG', quality=90); tex = tex.getvalue()

# ---- GLB 쓰기 ----
chunks, views, acc = [], [], []
def add(data, target=None):
    off = sum(len(c) for c in chunks)
    chunks.append(data + b'\x00' * ((-len(data)) % 4))
    v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: v['target'] = target
    views.append(v); return len(views) - 1
def accessor(arr, ctype, typ, target, minmax=False):
    a = {'bufferView': add(arr.tobytes(), target), 'componentType': ctype, 'count': int(len(arr) if arr.ndim > 1 else arr.size), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    acc.append(a); return len(acc) - 1
prims = []
for k, (mesh, with_uv) in enumerate(((concrete, False), (cable, False), (road, True), (cap, False))):
    attrs = {'POSITION': accessor(np.array(mesh.p, np.float32), 5126, 'VEC3', 34962, True),
             'NORMAL': accessor(np.array(mesh.n, np.float32), 5126, 'VEC3', 34962)}
    if with_uv: attrs['TEXCOORD_0'] = accessor(np.array(mesh.t, np.float32), 5126, 'VEC2', 34962)
    prims.append({'mode': 4, 'material': k, 'indices': accessor(np.array(mesh.i, np.uint32), 5125, 'SCALAR', 34963), 'attributes': attrs})
img_view = add(tex)
gltf = {
    'asset': {'version': '2.0', 'generator': 'INCHEON GO make_incheon_bridge.py'},
    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'incheon-bridge', 'mesh': 0}],
    'meshes': [{'primitives': prims}],
    'materials': [
        {'name': 'concrete', 'pbrMetallicRoughness': {'baseColorFactor': [0.62, 0.63, 0.65, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.9}},
        {'name': 'cable', 'pbrMetallicRoughness': {'baseColorFactor': [0.8, 0.82, 0.84, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.6}},
        {'name': 'road', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0.0, 'roughnessFactor': 1.0}},
        {'name': 'foundation', 'pbrMetallicRoughness': {'baseColorFactor': [0.38, 0.42, 0.48, 1], 'metallicFactor': 0.0, 'roughnessFactor': 0.9}},
    ],
    'textures': [{'source': 0, 'sampler': 0}],
    'images': [{'bufferView': img_view, 'mimeType': 'image/jpeg', 'name': 'road'}],
    'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 10497}],
    'accessors': acc, 'bufferViews': views, 'buffers': [{'byteLength': sum(len(c) for c in chunks)}],
}
jb = json.dumps(gltf, separators=(',', ':')).encode(); jb += b' ' * ((-len(jb)) % 4)
bb = b''.join(chunks)
with open(out_path, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(jb) + 8 + len(bb)))
    f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb)
    f.write(struct.pack('<II', len(bb), 0x004E4942)); f.write(bb)
print('saved', out_path, round((28 + len(jb) + len(bb)) / 1024), 'KB', 'tris', sum(len(m.i) for m in (concrete, cable, road, cap)) // 3)
