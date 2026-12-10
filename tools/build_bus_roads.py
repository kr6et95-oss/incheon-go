# 버스 길을 실제 찻길 모양에 맞추기: 정류장 순서(인천시 자료) + 찻길 그물(OpenStreetMap) → data/bus.js
#   정류장마다 가까운 찻길 후보를 몇 개 잡고, 앞뒤 정류장과 실제 길로 가장 자연스럽게 이어지는 후보를 골라요(비터비).
#   정류장 사이 길 조각(segs)은 노선끼리 함께 쓰고, 그 길의 터널·다리 구간, 신호등 자리, 차로 수를 같이 적어요.
# 쓰는 법: python tools/build_bus_roads.py <정류장만 있는 bus.js (build_bus_gov.py 결과)> <찻길 그물 폴더(roadnet/*.json)> [노선번호,...]
import json, sys, os, math, heapq, glob, time
from collections import defaultdict
SRC, NET = sys.argv[1], sys.argv[2]; ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
K = math.cos(math.radians(37.5)); X0, Y0 = 126.6, 37.45
def xy(lon, lat): return ((lon - X0) * K * 111320, (lat - Y0) * 111320)
T0 = time.time()
def log(*a): print("%5.0fs" % (time.time() - T0), *a, file=sys.stderr, flush=True)

# ── 찻길 그물 읽기 ──
nxy, nll, ways, signals = {}, {}, {}, set()
for fn in sorted(glob.glob(os.path.join(NET, "*.json"))):
    for e in json.load(open(fn, encoding="utf-8"))["elements"]:
        if e["type"] == "node":
            if "lat" in e: nll[e["id"]] = (e["lon"], e["lat"])
            else: signals.add(e["id"])
        elif e["type"] == "way": ways[e["id"]] = e
for i, (lo, la) in nll.items(): nxy[i] = xy(lo, la)
log(len(nll), "점", len(ways), "길", len(signals), "신호등")
DEF_LANES = {"motorway": 3, "trunk": 3, "primary": 3, "secondary": 2, "tertiary": 1}
eu, ev, el, ew, etw, edir = [], [], [], [], [], []   # 방향 있는 길 토막: 시작 점, 끝 점, 길이(m), 길 정보 번호, 반대 방향 토막
winfo = []                                 # 길 정보: (터널?, 다리?, 한쪽 차로 수)
out = defaultdict(list)
for w in ways.values():
    t = w.get("tags", {}); h = t.get("highway", "")
    if t.get("access") in ("private", "no") and t.get("bus") not in ("yes", "designated") and t.get("psv") not in ("yes", "designated"): continue
    if t.get("area") == "yes": continue
    ow = t.get("oneway"); fwd = True; back = True
    if ow in ("yes", "1", "true") or h in ("motorway", "motorway_link") or t.get("junction") in ("roundabout", "circular"): back = False
    if ow == "-1": fwd, back = False, True
    if ow == "no": fwd = back = True
    try: ln = int(float(t.get("lanes", "").split(";")[0]))
    except ValueError: ln = 0
    base = h.replace("_link", "")
    lanes = (ln if not (fwd and back) else max(1, ln // 2)) if ln else (1 if h.endswith("_link") else DEF_LANES.get(base, 1))
    winfo.append((t.get("tunnel", "no") not in ("no", "building_passage"), t.get("bridge", "no") != "no", max(1, min(4, lanes)))); wi = len(winfo) - 1
    nd = [n for n in w["nodes"] if n in nxy]
    for a, b in zip(nd, nd[1:]):
        if a == b: continue
        L = math.hypot(nxy[a][0] - nxy[b][0], nxy[a][1] - nxy[b][1]) or 0.01; f = r = -1
        if fwd: f = len(eu); eu.append(a); ev.append(b); el.append(L); ew.append(wi); etw.append(-1); edir.append(0); out[a].append(f)
        if back: r = len(eu); eu.append(b); ev.append(a); el.append(L); ew.append(wi); etw.append(-1); edir.append(1); out[b].append(r)
        if f >= 0 and r >= 0: etw[f] = r; etw[r] = f
ways = None
CELL = 80.0; grid = defaultdict(list)
for e in range(len(eu)):
    a, b = nxy[eu[e]], nxy[ev[e]]
    for cx in range(int(min(a[0], b[0]) // CELL), int(max(a[0], b[0]) // CELL) + 1):
        for cy in range(int(min(a[1], b[1]) // CELL), int(max(a[1], b[1]) // CELL) + 1): grid[(cx, cy)].append(e)
# 길잡이 띠: 인천시 자료의 굵은 길(교차로 점을 이은 선)에서 70 m 안쪽 칸. 이 띠를 벗어난 길은 두 배 멀게 쳐서, 엉뚱한 옆길로 새지 않게 해요.
GC = 40.0; ecell = [(int((nxy[eu[e]][0] + nxy[ev[e]][0]) / 2 // GC), int((nxy[eu[e]][1] + nxy[ev[e]][1]) / 2 // GC)) for e in range(len(eu))]
def corridor(paths):
    cells = set()
    for g in paths:
        P = [xy(*p) for p in g]
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) // 20))
            for i in range(n + 1):
                x = a[0] + (b[0] - a[0]) * i / n; y = a[1] + (b[1] - a[1]) * i / n; cx, cy = int(x // GC), int(y // GC)
                for dx in (-2, -1, 0, 1, 2):
                    for dy in (-2, -1, 0, 1, 2): cells.add((cx + dx, cy + dy))
    return cells
log(len(eu), "토막")

# ── 정류장 → 찻길 후보 ──
REACH, NC, SIDE, W_EMIT = 80.0, 6, 18.0, 3.0   # 후보를 찾는 거리, 후보 수, 길 왼쪽에 있는 정류장에 주는 벌점(m), 정류장-길 거리의 무게
def cands(p):
    px, py = p; best = {}
    for cx in range(int((px - REACH) // CELL), int((px + REACH) // CELL) + 1):
        for cy in range(int((py - REACH) // CELL), int((py + REACH) // CELL) + 1):
            for e in grid.get((cx, cy), ()):
                ax, ay = nxy[eu[e]]; bx, by = nxy[ev[e]]; dx, dy = bx - ax, by - ay; t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
                d = math.hypot(px - ax - t * dx, py - ay - t * dy)
                if d > REACH: continue
                right = dx * (py - ay) - dy * (px - ax) < 0   # 우리나라는 오른쪽으로 다니니까, 정류장은 가는 방향의 오른쪽에 있어요
                c = d + (0 if right else SIDE); k = (ew[e], edir[e])   # 같은 길·같은 방향이면 가장 가까운 토막 하나만
                if k not in best or c < best[k][0]: best[k] = (c, e, t)
    return sorted(best.values())[:NC]

def search(e0, t0, targets, bound, cor):   # e0 의 t0 자리에서 떠나 targets{토막: [(후보 번호, t)]} 까지 가장 짧은 길. 제자리 돌기(바로 되돌아가기)는 막다른 길에서만.
    if not targets: return {}
    res = {}; dist = {e0: (1 - t0) * el[e0]}; pred = {e0: -1}; pq = [(dist[e0], e0)]; left = set(j for v in targets.values() for j, _ in v)
    for j, t in targets.get(e0, ()):
        if t >= t0: res[j] = ((t - t0) * el[e0], e0); left.discard(j)
    while pq:
        c, e = heapq.heappop(pq)
        if c > dist.get(e, 1e18): continue
        if c > bound or (not left and c > max(v[0] for v in res.values()) + 300): break
        if e != e0:
            for j, t in targets.get(e, ()):
                cj = c - (1 - t) * el[e]
                if j not in res or cj < res[j][0]: res[j] = (cj, e); left.discard(j)
        nxt = out[ev[e]]
        for f in nxt:
            pen = (250.0 if len(nxt) > 1 else 60.0) if f == etw[e] else 0.0   # 길 한가운데서 되돌아가기는 웬만하면 안 해요
            nc = c + el[f] * (1.0 if (not cor or ecell[f] in cor) else 2.0) + pen
            if f != e0 and nc < dist.get(f, 1e18): dist[f] = nc; pred[f] = e; heapq.heappush(pq, (nc, f))
    paths = {}
    for j, (c, f) in res.items():
        p = [f]
        while pred.get(p[-1], -1) != -1: p.append(pred[p[-1]])
        paths[j] = (c, p[::-1])
    return paths

# ── 노선 읽기 ──
txt = open(SRC, encoding="utf-8").read(); head = txt[: txt.index("window.")]
routes = [json.loads(l.rstrip(",")) for l in txt.splitlines() if l.startswith('{"ref"')]
if ONLY: routes = [r for r in routes if r["ref"] in ONLY]
stop_id, stop_tab = {}, []
def sid(s):
    k = (s[0], s[1], s[2])
    if k not in stop_id: stop_id[k] = len(stop_tab); stop_tab.append(s)
    return stop_id[k]
cand_cache, pair_cache, cor_now = {}, {}, None
def get_cands(i):
    if i not in cand_cache: cand_cache[i] = cands(xy(stop_tab[i][1], stop_tab[i][2]))
    return cand_cache[i]
def pair(a, b):   # 정류장 a 의 후보마다 정류장 b 의 후보들까지의 길
    if (a, b) not in pair_cache:
        ca, cb = get_cands(a), get_cands(b); pa, pb = xy(*stop_tab[a][1:]), xy(*stop_tab[b][1:]); straight = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
        tg = defaultdict(list)
        for j, (_, e, t) in enumerate(cb): tg[e].append((j, t))
        pair_cache[(a, b)] = ([search(e, t, tg, straight * 4 + 900, cor_now) for _, e, t in ca], straight)
    return pair_cache[(a, b)]

# ── 길 조각 만들기 ──
def simplify(pts, tol):
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        i0, i1 = st.pop()
        if i1 - i0 < 2: continue
        ax, ay = pts[i0]; bx, by = pts[i1]; L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-9; best, bi = 0, 0
        for i in range(i0 + 1, i1):
            px, py = pts[i]; t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2)); dd = math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay))
            if dd > best: best, bi = dd, i
        if best > tol: keep[bi] = True; st += [(i0, bi), (bi, i1)]
    return [i for i, k in enumerate(keep) if k]
def encode(ll):   # 구글 폴리라인 방식(소수 5자리 = 약 1 m)
    o, pl, pa = [], 0, 0
    for lo, la in ll:
        for v, p in ((round(la * 1e5), pa), (round(lo * 1e5), pl)):
            d = (v - p) << 1
            if v - p < 0: d = ~d
            while d >= 0x20: o.append(chr((0x20 | (d & 0x1F)) + 63)); d >>= 5
            o.append(chr(d + 63))
        pl, pa = round(lo * 1e5), round(la * 1e5)
    return "".join(o)
def ll_of(p): return (p[0] / (K * 111320) + X0, p[1] / 111320 + Y0)
def lerp(e, t): a, b = nxy[eu[e]], nxy[ev[e]]; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def spans_add(sp, a, b):
    if b - a < 0.5: return
    if sp and a - sp[-1][1] < 6: sp[-1][1] = b
    else: sp.append([a, b])
def make_seg(edges, t0, t1):
    pts = [lerp(edges[0], t0)]; s = 0.0; tun, bri, sig, lanes = [], [], [], defaultdict(float)
    for k, e in enumerate(edges):
        a = t0 if k == 0 else 0.0; b = t1 if k == len(edges) - 1 else 1.0; L = el[e] * (b - a)
        if L < 0: L = 0
        tu, br, ln = winfo[ew[e]]
        if tu: spans_add(tun, s, s + L)
        elif br: spans_add(bri, s, s + L)
        lanes[ln] += L; s += L; pts.append(lerp(e, b))
        if k < len(edges) - 1 and ev[e] in signals: sig.append(round(s))
    keep = simplify(pts, 1.2); ll = [ll_of(pts[i]) for i in keep]
    seg = [encode(ll), max(lanes, key=lanes.get) if lanes else 1, sig, [round(v) for sp in tun for v in sp if sp[1] - sp[0] >= 12], [round(v) for sp in bri for v in sp if sp[1] - sp[0] >= 12]]
    while seg and seg[-1] == []: seg.pop()
    return seg, s, len(ll)

seg_id, seg_tab, stat, bad = {}, [], defaultdict(float), []
for ri, r in enumerate(routes):
    ids = [sid(s) for s in r["stops"]]; n = len(ids); C = [get_cands(i) for i in ids]; pair_cache = {}; cor_now = corridor(r.get("paths", []))
    # 비터비: 후보가 없는 정류장(찻길에서 먼 차고지 따위)은 '길 밖' 한 가지로 두고 곧게 이어요
    INF = 1e15; score = [[W_EMIT * c[0] for c in C[0]] or [0.0]]; back = []
    for k in range(1, n):
        P, straight = pair(ids[k - 1], ids[k]); cur, bk = [], []
        miss = straight * 3 + 1500
        for j in range(max(1, len(C[k]))):
            em = W_EMIT * C[k][j][0] if C[k] else 0.0; best, bi = INF, 0
            for i in range(len(score[-1])):
                tr = P[i][j][0] if (C[k - 1] and C[k] and j in P[i]) else miss
                if score[-1][i] + tr < best: best, bi = score[-1][i] + tr, i
            cur.append(best + em); bk.append(bi)
        score.append(cur); back.append(bk)
    j = min(range(len(score[-1])), key=score[-1].__getitem__); pick = [j]
    for k in range(n - 1, 0, -1): j = back[k - 1][j]; pick.append(j)
    pick.reverse(); segs = []
    for k in range(1, n):
        a, b, i, j = ids[k - 1], ids[k], pick[k - 1], pick[k]; P, straight = pair(a, b); stat["gaps"] += 1; stat["straight"] += straight
        if not (C[k - 1] and C[k] and j in P[i]): segs.append(-1); stat["broken"] += 1; stat["nocand"] += not (C[k - 1] and C[k]); bad.append((r["ref"], stop_tab[a][0], stop_tab[b][0], round(straight), len(C[k - 1]), len(C[k]))); continue
        key = (a, b, tuple(P[i][j][1]), C[k - 1][i][2], C[k][j][2])
        if key not in seg_id:
            c, edges = P[i][j]; seg, L, npt = make_seg(edges, C[k - 1][i][2], C[k][j][2]); seg_id[key] = len(seg_tab); seg_tab.append(seg); stat["pts"] += npt; stat["seglen"] += L
        stat["len"] += P[i][j][0]
        if P[i][j][0] > straight * 2 + 300: stat["detour"] += 1
        segs.append(seg_id[key])
    r["st"] = ids; r["seg"] = segs; del r["stops"]; r.pop("paths", None)
    if ri % 20 == 0: log(ri, r["ref"], "조각", len(seg_tab), "쌍", len(pair_cache))
log(dict(stat))
json.dump(bad, open("tools/ref/_scratch/bus-broken.json", "w", encoding="utf-8"), ensure_ascii=False)
if ONLY: json.dump({"stops": stop_tab, "segs": seg_tab, "routes": routes}, open("tools/ref/_scratch/bus-test.json", "w", encoding="utf-8"), ensure_ascii=False); sys.exit()
src = head.split("\n")
js = "// INCHEON GO! — 인천 버스 노선 자료 (노선도 화면의 '버스' — 처음 열 때만 불러와요)\n// 자료: 인천광역시(공공데이터포털) 버스노선별 정류장 현황 · 버스정보관리시스템 노드현황 / 길 모양·터널·다리·신호등·차로: © OpenStreetMap contributors (ODbL)\n// tools/build_bus_gov.py → tools/build_bus_roads.py 로 만들어요 — 손으로 고치지 마세요.\n// stops: [이름, 경도, 위도] · segs: [길 모양(폴리라인 5자리), 한쪽 차로 수, 신호등 자리(m), 터널 구간(m, 시작·끝 쌍), 다리 구간] · routes[].st: 정류장 번호들 · routes[].seg: 정류장 사이 길 조각 번호(-1 = 길을 못 찾아 곧게)\n"
js += "window.INCHEON_GO_BUS = { source: \"인천광역시 · OpenStreetMap\",\nstops: " + json.dumps(stop_tab, ensure_ascii=False, separators=(",", ":")) + ",\nsegs: [\n" + ",\n".join(json.dumps(s, ensure_ascii=False, separators=(",", ":")) for s in seg_tab) + "\n],\nroutes: [\n"
for r in routes: js += json.dumps(r, ensure_ascii=False, separators=(",", ":")) + ",\n"
js += "] };\n"
open("data/bus.js", "w", encoding="utf-8").write(js); log(len(routes), "노선", len(stop_tab), "정류장", len(seg_tab), "길 조각", len(js.encode()), "bytes")
