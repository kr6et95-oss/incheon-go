"""제물량로 둘레의 옛 땅(위성 높이 자료, 30 m 눈금)을 손으로 지은 구역들의 높이에 맞춰 천천히 들어 올려요: python3 -B tools/hand/paeru_lift.py <옛 모형 폴더> <나갈 폴더> (2027-01-02)

왜: 232번길 아래(구역 C7)와 218번길 아래(구역 C9)는 거리사진에서 잰 비탈을 위에서부터 이어 내려와, 옛 땅보다 1 m · 2 m 높았어요. 그래서 인천아트플랫폼 안길과 제물량로가 낭떠러지로 끊겨 있었어요.
어떻게: 길을 따라간 자리 u(남동쪽 +)와 길 쪽으로 나온 거리 v 로 올릴 높이를 정하고, 땅·집·나무·간판·가로등을 함께 올려요. 기울기는 어디서나 3 % 아래라 집이 기울어 보이지 않아요."""
import sys, os, json, struct, gzip, shutil, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
O, T, N = np.array((157.47, 314.33)), np.array((.83246, .55409)), np.array((-.55409, .83246))      # 인천아트플랫폼 B동 길 쪽 벽: u = 벽을 따라 남동쪽, v = 길 쪽
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
ROAD = [(-125, 0), (-110, .1), (-95, .5), (-80, .85), (-66, 1.0), (-60, 1.05), (-40, .97), (-20, .92), (0, .9), (20, 1.05), (40, 1.25), (60, 1.52), (75, 1.6), (90, 1.35), (110, .8), (130, .35), (150, .1), (165, 0)]      # 제물량로와 그 남쪽
SIDE = [(-100, 0), (-80, .25), (-70, .5), (-62, .8)]                                 # 한중문화관 앞 보도(보도 턱 안쪽)
LANE = [(-64, 0), (-50, 0), (-25, .15), (-10, .38), (0, .52), (10, .72), (20, .95), (33, 1.25), (47, 1.6), (60, 1.95), (75, 2.05), (90, 1.85), (110, 1.3), (130, .7), (150, .25), (170, 0)]      # 아트플랫폼 안길
itp = lambda L, u: np.interp(u, [p[0] for p in L], [p[1] for p in L])
def lift(x, z):
    d = np.stack([np.asarray(x, float) - O[0], np.asarray(z, float) - O[1]], -1); u, v = d @ T, d @ N; a = itp(ROAD, u); a = np.where(u < -62, itp(SIDE, u) + (a - itp(SIDE, u)) * ss(3, 9, v), a); m = ss(-24, -2, v)
    return ((1 - m) * itp(LANE, u) + m * a) * (1 - ss(55, 130, v)) * (1 - ss(45, 110, -v))
D = 2.; X0, Z0, NX, NZ = -80., 120., 260, 240
def grid(): X, Z = np.meshgrid(X0 + np.arange(NX) * D, Z0 + np.arange(NZ) * D); return dict(x0=X0, z0=Z0, d=D, nx=NX, nz=NZ, h=[round(float(v), 4) for v in lift(X, Z).ravel()])
up = lambda q, i, x, z: q.__setitem__(i, round(float(q[i]) + float(lift(q[x], q[z])), 3))
def extras(path):
    """간판·울타리·세워 둔 차·나무·불빛·사람의 높이"""
    from glbread import raw
    b = raw(path); n = struct.unpack("<I", b[12:16])[0]; js = json.loads(b[20:20 + n]); rest = b[20 + n:]; e = js["scenes"][0].get("extras") or {}
    for q in e.get("signs") or []: up(q["at"], 1, 0, 2)
    for q in e.get("fences") or []:
        w = float(lift((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)) if len(q) in (4, 6) else float(lift(q[0], q[1]))
        if len(q) >= 5: q[-2] = round(q[-2] + w, 2); q[-1] = round(q[-1] + w, 2)
    for k in ("parked", "woodland", "steam", "cherry"): [up(q, 1, 0, 2) for q in e.get(k) or []]
    for v in (e.get("foliage") or {}).values(): [up(q, 1, 0, 2) for q in v if isinstance(q, list)] if isinstance(v, list) else 0
    for v in ((e.get("night") or {}).get("glow") or {}).values(): [up(q, 1, 0, 2) for q in v]
    for q in (e.get("spots") or {}).values(): up(q, 1, 0, 2)
    if isinstance(e.get("people"), list): [up(q, 2, 1, 3) for q in e["people"]]
    j = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode(); j += b" " * ((4 - len(j) % 4) % 4); open(path, "wb").write(gzip.compress(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(rest)) + struct.pack("<I4s", len(j), b"JSON") + j + rest, 6))
def edges(src, dst):
    """바닥 경계 줄과 덮개"""
    J = json.load(open(src)); o = 0; p = []
    for i, n in enumerate(J["n"]):
        a = np.array(J["p"][o * 4:(o + n) * 4]).reshape(-1, 4).cumsum(0); o += n; w = lift(a[:, 0] * .01, a[:, 1] * .01); a[:, 2:] += np.round(w / .002).astype(int)[:, None]; p += np.r_[a[:1], np.diff(a, axis=0)].ravel().astype(int).tolist()
    J["p"] = p; q2 = []
    for q in J["q"]: t = np.array(q[4:]).reshape(-1, 3).cumsum(0); t[:, 1] += np.round(lift(t[:, 0] * .01, t[:, 2] * .01) / .002).astype(int); q2.append([*q[:4], *t[0].tolist(), *np.diff(t, axis=0).ravel().tolist()])
    J["q"] = q2
    for q in J["w"]: w = round(float(lift((q[0] + q[2]) / 200, (q[1] + q[3]) / 200)) * 100); q[4] += w; q[5] += w
    json.dump(J, open(dst, "w"), separators=(",", ":"))
def main(src, dst):
    os.makedirs(dst, exist_ok=True); json.dump({"warp": grid()}, open("/tmp/paeru-warp.json", "w"))
    for f in sorted(os.listdir(src)):
        a, b = os.path.join(src, f), os.path.join(dst, f)
        if f == "edges.json": edges(a, b); continue
        shutil.copy(a, b)
        if f.endswith(".glb"): r = subprocess.run(["node", os.path.join(HERE, "..", "mend_glb.mjs"), b, "/tmp/paeru-warp.json"], capture_output=True, text=True, env={**os.environ, "MO": os.environ.get("MO", "/home/claude/mo/package.json")}); print(f, (r.stdout or r.stderr).strip()[-700:]); extras(b)
if __name__ == "__main__": main(*sys.argv[1:3])
