"""브라우저에서 받아 온 지도(OpenStreetMap) 묶음 글을 장면별 json 으로 풀어요. 좌표는 원점에서 동쪽·남쪽 미터.
사용: python tools/osm_text.py <글 파일> <장면=이름 …>   → tools/data/<이름>_osm.json (roads·buildings·areas·lines)"""
import json, re, sys, os
A = {c: i for i, c in enumerate("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")}
H = dict(M="motorway", T="trunk", p="primary", s="secondary", t="tertiary", u="unclassified", r="residential", l="living_street", v="service", f="footway", d="pedestrian", e="steps", c="cycleway", k="track", m="trunk_link", P="primary_link", S="secondary_link", Q="tertiary_link")
B = dict(a="apartments", s="school", c="church", i="industrial", h="house", m="commercial", o="office", r="residential", k="temple", t="train_station", f="roof", y="yes")
def pts(s):
    v, i = [], 0
    while i < len(s):
        if s[i] == "~": v.append(A[s[i + 1]] * 62 + A[s[i + 2]] - 1922); i += 3
        elif s[i] == "^": v.append(A[s[i + 1]] * 3844 + A[s[i + 2]] * 62 + A[s[i + 3]] - 119000); i += 4
        else: v.append(A[s[i]] - 30); i += 1
    P, x, y = [], 0, 0
    for a, b in zip(v[::2], v[1::2]): x += a; y += b; P.append([x / 2, y / 2])
    return P
if __name__ == "__main__":
    t = open(sys.argv[1], encoding="utf-8").read()
    if t.lstrip().startswith("["): t = "".join(q.get("text", "") for q in json.loads(t))
    want = dict(a.split("=") for a in sys.argv[2:]); HERE = os.path.dirname(os.path.abspath(__file__)); cur = None; D = {}
    for ln in t.split("\n"):
        ln = ln.strip()
        if ln.startswith("@@"):
            q = ln[2:].split()
            if q[0] == "END": cur = None; print("END seen"); continue
            cur = D.setdefault(q[0], dict(origin=[float(v) for v in q[1].split(",")][:2], roads=[], buildings=[], areas=[], lines=[])); continue
        if cur is None or "|" not in ln: continue
        h, c = ln.split("|", 1)
        try: P = pts(c)
        except (KeyError, IndexError): print("bad", ln[:60]); continue
        if h[0] == "R": m = re.match(r"R(.)(\d)(\d)(.)(.*)", h); g = {}; m[2] == "1" and g.update(oneway="yes"); m[3] != "0" and g.update(lanes=m[3]); m[4] == "b" and g.update(bridge="yes"); m[5] and g.update(name=m[5]); cur["roads"].append([H[m[1]], P, g])
        elif h[0] == "B": cur["buildings"].append([B[h[1]], "", "", h[2:], P])
        else: k = h[1:]; cur["lines" if k.startswith(("rail_", "ww_", "coastline", "citywall")) else "areas"].append([k, P])
    for k, n in want.items():
        d = D[k]; json.dump(d, open(os.path.join(HERE, "data", f"{n}_osm.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print(k, n, {q: len(d[q]) for q in ("roads", "buildings", "areas", "lines")})
