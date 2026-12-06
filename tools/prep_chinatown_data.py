"""차이나타운 '걸어 보기' 장면에 쓸 지도 자료를 만듭니다. (2026-12-07)

- 길·건물 모양: OpenStreetMap (© OpenStreetMap 기여자, ODbL) — api.openstreetmap.org 에서 받은 osm.xml
- 땅 높이: SRTM 30m (opentopodata.org) 를 20m 칸으로 받은 elev.json (건물·나무 높이가 조금 섞인 값이에요)
좌표: 원점 = 위도 37.4755, 경도 126.6180. x = 동쪽, z = 남쪽 (미터).
사용: python prep_chinatown_data.py osm.xml elev.json data/chinatown_osm.json
"""
import sys, json, math
import xml.etree.ElementTree as ET
osm, elev, out = sys.argv[1:4]
LAT0, LON0 = 37.4755, 126.6180
def xy(lat, lon): return (round((lon - LON0) * 111320 * math.cos(math.radians(LAT0)), 2), round(-(lat - LAT0) * 110540, 2))
X0, X1, Z0, Z1 = -160, 480, -160, 380
r = ET.parse(osm).getroot()
N = {n.get('id'): xy(float(n.get('lat')), float(n.get('lon'))) for n in r.findall('node')}
inside = lambda p: X0 - 40 < p[0] < X1 + 40 and Z0 - 40 < p[1] < Z1 + 40
roads, buildings, areas = [], [], []
for w in r.findall('way'):
    t = {x.get('k'): x.get('v') for x in w.findall('tag')}
    pts = [N[nd.get('ref')] for nd in w.findall('nd') if nd.get('ref') in N]
    if len(pts) < 2 or not any(inside(p) for p in pts): continue
    if 'highway' in t and t['highway'] not in ('footway', 'path', 'cycleway', 'corridor', 'elevator', 'platform', 'construction', 'proposed'):
        roads.append({'name': t.get('name', ''), 'kind': t['highway'], 'pts': pts, 'oneway': t.get('oneway', '')})
    elif 'building' in t and len(pts) >= 4:
        buildings.append({'name': t.get('name', ''), 'levels': t.get('building:levels', ''), 'kind': t['building'], 'pts': pts[:-1] if pts[0] == pts[-1] else pts})
    elif t.get('leisure') == 'park' or t.get('landuse') in ('grass', 'forest') or t.get('natural') == 'wood':
        areas.append({'kind': 'park', 'name': t.get('name', ''), 'pts': pts})
    elif t.get('railway') == 'rail':
        roads.append({'name': '', 'kind': 'rail', 'pts': pts, 'oneway': ''})
E = json.load(open(elev))
xs = list(range(-160, 481, 20)); zs = list(range(-160, 381, 20))
grid = [[E.get(f"{x},{z}") or 0 for x in xs] for z in zs]
json.dump({'origin': [LAT0, LON0], 'source': 'OpenStreetMap contributors (ODbL), SRTM 30m via opentopodata',
           'elev': {'x0': -160, 'z0': -160, 'step': 20, 'nx': len(xs), 'nz': len(zs), 'h': grid},
           'roads': roads, 'buildings': buildings, 'areas': areas}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(roads), 'roads', len(buildings), 'buildings', len(areas), 'areas')
