# 인천 버스 노선 자료 만들기: OpenStreetMap(Overpass) 내려받은 JSON 여러 개 → data/bus.js
# 쓰는 법: python tools/build_bus.py <폴더(안에 *.json)>
import json, math, sys, glob, os, re
K = math.cos(math.radians(37.5))
def dist(a, b): return math.hypot((a[0] - b[0]) * K, a[1] - b[1]) * 111320
def simplify(pts, tol):
    keep = [False] * len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts) - 1)]
    while stack:
        i0, i1 = stack.pop()
        if i1 - i0 < 2: continue
        ax, ay, bx, by = pts[i0][0] * K, pts[i0][1], pts[i1][0] * K, pts[i1][1]; L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-18; best, bi = 0, 0
        for i in range(i0 + 1, i1):
            px, py = pts[i][0] * K, pts[i][1]; t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2))
            dd = math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)) * 111320
            if dd > best: best, bi = dd, i
        if best > tol: keep[bi] = True; stack += [(i0, bi), (bi, i1)]
    return [p for p, k in zip(pts, keep) if k]
def chains(ways):
    out, cur = [], []
    for w in ways:
        s = [(p["lon"], p["lat"]) for p in w.get("geometry") or []]
        if len(s) < 2: continue
        if not cur: cur = s; continue
        d = [dist(cur[-1], s[0]), dist(cur[-1], s[-1]), dist(cur[0], s[0]), dist(cur[0], s[-1])]; k = d.index(min(d))
        if d[k] > 60: out.append(cur); cur = s; continue
        if k == 1: s = s[::-1]
        elif k == 2: cur = cur[::-1]
        elif k == 3: cur = cur[::-1]; s = s[::-1]
        cur += s[1:]
    if cur: out.append(cur)
    return out
def kind(ref, net):
    if "광역급행" in net or re.match(r"^(M\d|9\d{3}|1[0-9]{3}$|G\d)", ref): return "red"
    if ref.startswith("급행"): return "purple"
    if "e음" in ref or "순환" in ref or re.match(r"^(계양|중구|연대)", ref): return "lime"
    if re.match(r"^5\d\d", ref): return "green"
    return "blue"
best = {}
for fn in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    d = json.load(open(fn, encoding="utf-8")); nodes = {e["id"]: e for e in d["elements"] if e["type"] == "node"}
    for r in d["elements"]:
        if r["type"] != "relation": continue
        t = r["tags"]; ref = t.get("ref", "").replace("인천 버스 ", "").strip()
        if not ref or ref in ("?", "SHUTTLE"): continue
        ways = [m for m in r["members"] if m["type"] == "way" and not m["role"].startswith("platform")]
        if not ways or (ref in best and best[ref][0] >= len(ways)): continue
        st, seen = [], set()
        for want in ("stop", "platform", "bus_stop", ""):
            for m in r["members"]:
                if m["type"] != "node" or not (m["role"].startswith(want) if want else m["role"] == ""): continue
                n = nodes.get(m["ref"]); nm = (n or {}).get("tags", {}).get("name")
                if not nm or (st and st[-1][0] == nm): continue
                st.append([nm, round(n["lon"], 5), round(n["lat"], 5)])
            if len(st) >= 5: break
            st = []
        paths = [[[round(x, 5), round(y, 5)] for x, y in simplify(c, 14)] for c in chains(ways)]
        paths = [p for p in paths if len(p) > 1]
        if sum(dist(a, b) for p in paths for a, b in zip(p, p[1:])) < 3000: continue   # 지도에 조금만 그려진(3 km 안 되는) 노선은 빼요
        best[ref] = (len(ways), {"ref": ref, "kind": kind(ref, t.get("network", "")), "from": t.get("from", ""), "to": t.get("to", ""), "stops": st, "paths": paths})
def key(ref):
    m = re.match(r"^(\D*)(\d+)", ref); return (0 if ref[0].isdigit() else 1, int(m.group(2)) if m else 0, ref)
out = [best[k][1] for k in sorted(best, key=key)]
js = "// INCHEON GO! — 인천 버스 노선 자료 (노선도 화면의 '버스' — 처음 열 때만 불러와요)\n// 자료: © OpenStreetMap contributors (ODbL). tools/build_bus.py 로 만들어요 — 손으로 고치지 마세요.\n// OpenStreetMap 에 올라와 있는 노선만 있어요(모든 노선이 아니에요). stops: [정류장 이름, 경도, 위도] · paths: 길을 따라가는 선 조각들\nwindow.INCHEON_GO_BUS = { routes: [\n"
for o in out: js += json.dumps(o, ensure_ascii=False, separators=(",", ":")) + ",\n"
js += "] };\n"
open("data/bus.js", "w", encoding="utf-8").write(js)
print(len(out), "노선", sum(1 for o in out if o["stops"]), "정류장 있는 노선", len(js.encode()), "bytes", file=sys.stderr)
