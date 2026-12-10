# 인천 철도 노선 자료 만들기: OpenStreetMap(Overpass) 내려받은 JSON → data/transit.js
# 쓰는 법: python tools/build_transit.py <overpass.json> [<ways-tags.json>]   (둘째 파일: 선로 조각의 tunnel/bridge 꼬리표 — 지하 구간을 알아내요)
import json, math, sys
src = sys.argv[1]
d = json.load(open(src, encoding="utf-8"))
nodes = {e["id"]: e for e in d["elements"] if e["type"] == "node"}
rels = {e["id"]: e for e in d["elements"] if e["type"] == "relation"}
WT = {e["id"]: e.get("tags", {}) for e in json.load(open(sys.argv[2], encoding="utf-8"))["elements"]} if len(sys.argv) > 2 else {}
def is_under(w): t = WT.get(w["ref"], {}); return t.get("tunnel", "no") != "no" or t.get("covered") == "yes" or str(t.get("layer", "0")).startswith("-")
# (관계 id, id, 이름, 색, 마지막으로 그릴 역, 그 너머 방면)
LINES = [
    (10776760, "line1", "수도권 1호선(경인선)", "#0052A4", "송내", "서울·의정부 방면"),
    (19425646, "incheon1", "인천 1호선", "#759CCE", None, None),
    (7527497, "incheon2", "인천 2호선", "#F5A251", None, None),
    (8016134, "suin", "수인·분당선", "#F5A200", "월곶", "수원·서울 방면"),
    (12746498, "line7", "서울 7호선", "#747F00", "상동", "서울 방면"),
    (2911378, "arex", "공항철도", "#0090D2", "계양", "서울역 방면"),
    (7701183, "maglev", "인천공항 자기부상철도", "#E8B800", None, None),
    (14074976, "wolmi", "월미바다열차", "#00A6A6", None, None),
]
def dist(a, b):
    k = math.cos(math.radians(37.5)); return math.hypot((a[0] - b[0]) * k, a[1] - b[1]) * 111320
def stitch(ways):
    segs = [[(p["lon"], p["lat"], is_under(w)) for p in w["geometry"]] for w in ways if w.get("geometry")]
    path = list(segs[0])
    if len(segs) > 1:   # 첫 조각의 방향: 다음 조각과 닿는 끝이 뒤로 가게
        n = segs[1]
        if min(dist(path[0], n[0]), dist(path[0], n[-1])) < min(dist(path[-1], n[0]), dist(path[-1], n[-1])): path.reverse()
    for s in segs[1:]:
        if dist(path[-1], s[-1]) < dist(path[-1], s[0]): s = s[::-1]
        if dist(path[-1], s[0]) > 400: print("  gap", round(dist(path[-1], s[0])), file=sys.stderr)
        path += s[1:] if dist(path[-1], s[0]) < 1 else s
    return path
def simplify(pts, tol):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]; k = math.cos(math.radians(37.5)); best, bi = 0, 0
    ax, ay, bx, by = a[0] * k, a[1], b[0] * k, b[1]; L = math.hypot(bx - ax, by - ay) or 1e-12
    for i in range(1, len(pts) - 1):
        px, py = pts[i][0] * k, pts[i][1]
        t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / (L * L)))
        dd = math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)) * 111320
        if dd > best: best, bi = dd, i
    if best <= tol: return [a, b]
    return simplify(pts[: bi + 1], tol)[:-1] + simplify(pts[bi:], tol)
out = []
for rid, lid, name, color, last, toward in LINES:
    r = rels[rid]; ways = [m for m in r["members"] if m["type"] == "way" and m["role"] in ("", "forward", "backward")]
    path = stitch(ways)
    st = []
    for m in r["members"]:
        if m["type"] == "node" and m["role"].startswith("stop"):
            n = nodes.get(m["ref"]); nm = (n or {}).get("tags", {}).get("name")
            if not n or not nm or any(s[0] == nm for s in st): continue
            st.append((nm, (n["lon"], n["lat"])))
    idx = lambda p: min(range(len(path)), key=lambda i: dist(path[i], p))
    if idx(st[0][1]) > idx(st[-1][1]): path.reverse()
    if last:
        k = [s[0] for s in st].index(last); st = st[: k + 1]; path = path[: idx(st[-1][1]) + 1]
    if lid != "wolmi": path = path[idx(st[0][1]):]
    # 지하 구간: 처음부터 잰 거리(m) [시작, 끝] 들 — 짧게 끊긴 틈(60 m 안)은 이어요
    cum, under = 0.0, []
    for k in range(1, len(path)):
        seg = dist(path[k - 1], path[k])
        if path[k - 1][2] and path[k][2]:
            if under and cum - under[-1][1] < 60: under[-1][1] = cum + seg
            else: under.append([cum, cum + seg])
        cum += seg
    under = [[round(a), round(b)] for a, b in under if b - a > 80]
    path = simplify([(x, y) for x, y, _ in path], 6)
    o = {"id": lid, "name": name, "color": color, "stations": [[n, round(p[0], 5), round(p[1], 5)] for n, p in st], "path": [[round(x, 5), round(y, 5)] for x, y in path], "under": under}
    if toward: o["toward"] = toward
    out.append(o); print(lid, len(st), "역", len(path), "점", "지하", round(sum(b - a for a, b in under) / 1000, 1), "/", round(cum / 1000, 1), "km", file=sys.stderr)
js = "// INCHEON GO! — 인천 철도 노선 자료 (지도 위 노선 · 노선도 화면)\n// 자료: © OpenStreetMap contributors (ODbL). tools/build_transit.py 로 만들어요 — 손으로 고치지 마세요.\n// stations: [역 이름, 경도, 위도] · path: 선로를 따라가는 점들 · under: 지하 구간(path 처음부터 잰 거리 m) · toward: 인천 밖으로 이어지는 방면\nwindow.INCHEON_GO_TRANSIT = {\n  lines: [\n"
for o in out: js += "    " + json.dumps(o, ensure_ascii=False, separators=(",", ":")) + ",\n"
js += "  ],\n};\n"
open("data/transit.js", "w", encoding="utf-8").write(js)
