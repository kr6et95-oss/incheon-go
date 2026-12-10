# 인천 찻길 자료 만들기: OpenStreetMap(Overpass) → data/roads.js  (타 보기에서 진짜 신호등·터널·다리 자리에 맞춰요)
#   signals: 신호등 자리 [경도, 위도] · tunnels: 터널·지하차도 길 조각 · bridges: 다리·고가 길 조각 (조각 = [경도, 위도] 점들)
# 쓰는 법: python tools/build_roads.py <overpass.json>
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); sig, tun, bri = set(), [], []
for e in d["elements"]:
    t = e.get("tags", {})
    if e["type"] == "node": sig.add((round(e["lon"], 5), round(e["lat"], 5)))
    elif e["type"] == "way" and e.get("geometry"):
        pts = [[round(p["lon"], 5), round(p["lat"], 5)] for p in e["geometry"]]
        if t.get("tunnel", "no") != "no": tun.append(pts)
        elif t.get("bridge", "no") != "no": bri.append(pts)
js = "// INCHEON GO! — 인천 찻길 자료 (타 보기: 진짜 신호등·터널·다리 자리)\n// 자료: © OpenStreetMap contributors (ODbL). tools/build_roads.py 로 만들어요 — 손으로 고치지 마세요.\nwindow.INCHEON_GO_ROADS = " + json.dumps({"signals": sorted(map(list, sig)), "tunnels": tun, "bridges": bri}, separators=(",", ":")) + ";\n"
open("data/roads.js", "w", encoding="utf-8").write(js)
print(len(sig), "신호등", len(tun), "터널 조각", len(bri), "다리 조각", len(js), "bytes", file=sys.stderr)
