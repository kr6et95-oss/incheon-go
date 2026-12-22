// INCHEON GO! — 랜드마크 사이의 나무: 지도 자료(OpenStreetMap)의 숲·공원·큰길을 따라 나무 자리를 골라요
// 숲은 빽빽하게, 공원과 풀밭은 듬성듬성, 큰길에는 가로수를 두 줄로. 건물과 찻길, 이미 세운 랜드마크 터는 비켜요.
// 자리는 경위도 격자에서 셈해서 지도를 움직여도 같은 나무가 같은 자리에 서요. (landmarks-3d.js 가 써요)
const K = 111320, hash = (a, b) => { let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const HALF = { motorway: 13, trunk: 12, primary: 11, secondary: 9, tertiary: 6.5, minor: 4, service: 2.6, path: 1.6, track: 2, busway: 5, rail: 4, transit: 4 }, LINED = { trunk: 1, primary: 1, secondary: 1, tertiary: 1 };
const WOODS = [0, 0, 7, 10, 10, 2, 7, 1], PARK = [0, 2, 3, 10, 0, 7, 0, 10], STREET = { trunk: 7, primary: 0, secondary: 9, tertiary: 3 };   // walk-foliage.js 의 나무 종류 번호

/** map 의 source 에서 origin 둘레 R m 안의 나무 자리 [[x, y, z, 키, 종류]] 를 골라요. skip(x, z) 가 참이면 비워 둬요 */
export async function collectTrees(map, source, [lng0, lat0], R, { cap = 1500, gap = 9, skip = () => false } = {}) {
  const kx = K * Math.cos(lat0 * Math.PI / 180), C = 3, taken = new Set(), key = (x, z) => (Math.round(x / C) + 4096) * 8192 + Math.round(z / C) + 4096, seen = new Set(), out = [];
  let t0 = performance.now(); const breathe = async () => { if (performance.now() - t0 > 7) { await new Promise((r) => setTimeout(r)); t0 = performance.now(); } };   // 화면이 멈칫하지 않게 조금씩 나눠 셈해요
  const local = (ring) => ring.map(([a, b]) => [(a - lng0) * kx, (lat0 - b) * K]), grab = (layer) => { try { return map.querySourceFeatures(source, { sourceLayer: layer }); } catch { return []; } };
  const boxOf = (r) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [x, z] of r) { if (x < a) a = x; if (x > c) c = x; if (z < b) b = z; if (z > d) d = z; } return [a, b, c, d]; };
  const inRing = (r, x, z) => { let on = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, zi] = r[i], [xj, zj] = r[j]; if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) on = !on; } return on; };
  const polys = (f) => (f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.type === "MultiPolygon" ? f.geometry.coordinates : []), lines = (f) => (f.geometry.type === "LineString" ? [f.geometry.coordinates] : f.geometry.type === "MultiLineString" ? f.geometry.coordinates : []);
  const area = (ringSets, step, fn, grow = 0) => { for (const rings of ringSets) { const L = rings.map(local), b = boxOf(L[0]); if (b[0] > R || b[1] > R || b[2] < -R || b[3] < -R) continue; const x0 = Math.max(-R, b[0] - grow), x1 = Math.min(R, b[2] + grow), z0 = Math.max(-R, b[1] - grow), z1 = Math.min(R, b[3] + grow); fn(L, x0, z0, x1, z1, step); } };
  await breathe(); for (const f of grab("building")) { await breathe(); area(polys(f), C, (L, x0, z0, x1, z1) => { for (let x = Math.floor(x0 / C) * C; x <= x1; x += C) for (let z = Math.floor(z0 / C) * C; z <= z1; z += C) if (inRing(L[0], x, z) || inRing(L[0], x + 2, z) || inRing(L[0], x - 2, z) || inRing(L[0], x, z + 2) || inRing(L[0], x, z - 2)) taken.add(key(x, z)); }, C); }
  await breathe(); for (const f of grab("water")) { await breathe(); area(polys(f), C * 2, (L, x0, z0, x1, z1) => { if ((x1 - x0) * (z1 - z0) > 4e5) return; for (let x = x0; x <= x1; x += C) for (let z = z0; z <= z1; z += C) if (inRing(L[0], x, z) && !L.slice(1).some((h) => inRing(h, x, z))) taken.add(key(x, z)); }); }
  const roads = []; await breathe(); for (const f of grab("transportation")) { const k = f.properties.class; if (f.properties.brunnel === "tunnel" || /ferry|pier|aerialway/.test(k)) continue; for (const l of lines(f)) roads.push([k, local(l), f.properties.brunnel === "bridge"]); }
  const along = (P, step, fn) => { let rest = 0; for (let i = 1; i < P.length; i++) { const [ax, az] = P[i - 1], [bx, bz] = P[i], L = Math.hypot(bx - ax, bz - az); if (L < .01) continue; const ux = (bx - ax) / L, uz = (bz - az) / L; let t = rest; for (; t < L; t += step) { const x = ax + ux * t, z = az + uz * t; if (Math.abs(x) < R && Math.abs(z) < R) fn(x, z, ux, uz); } rest = t - L; } };
  for (const [k, P] of roads) { await breathe(); const h = (HALF[k] || 3) + .6; along(P, C, (x, z, ux, uz) => { for (let s = -h; s <= h; s += C * .8) taken.add(key(x - uz * s, z + ux * s)); }); }
  const put = (x, z, h, kind, wide) => { const k = key(x, z); if (x * x + z * z > R * R || taken.has(k) || skip(x, z)) return; const q = (Math.round(x / wide) + 4096) * 8192 + Math.round(z / wide) + 4096; if (seen.has(q)) return; seen.add(q); out.push([x, 0, z, h, kind]); };
  // 가로수
  for (const [k, P, bridge] of roads) if (LINED[k] && !bridge) along(P, 12, (x, z, ux, uz) => { for (const s of [-1, 1]) { const d = HALF[k] + 2.6; put(x - uz * d * s, z + ux * d * s, 6.2 + 2 * hash(x, z), STREET[k], 9); } });
  const lined = out.length;
  // 숲과 공원: 경위도에 붙은 격자(칸마다 조금씩 흩어요)
  const gx = Math.round((lng0 * kx) / gap), gz = Math.round((-lat0 * K) / gap), ox = gx * gap - lng0 * kx, oz = gz * gap + lat0 * K;
  await breathe(); for (const f of grab("landcover")) { await breathe(); const c = f.properties.class, s = f.properties.subclass || "", wood = c === "wood" || /wood|forest/.test(s), park = !wood && c === "grass" && !/land|golf|farm|meadow|heath|grassland/.test(s); if (!wood && !park) continue;
    area(polys(f), gap, (L, x0, z0, x1, z1) => { for (let i = Math.floor((x0 - ox) / gap); i * gap + ox <= x1; i++) for (let j = Math.floor((z0 - oz) / gap); j * gap + oz <= z1; j++) {
      const a = gx + i, b = gz + j, h = hash(a, b); if (park && h > .26) continue; const x = i * gap + ox + (hash(a, b + 7) - .5) * gap * .8, z = j * gap + oz + (hash(a + 7, b) - .5) * gap * .8; if (!inRing(L[0], x, z) || L.slice(1).some((r) => inRing(r, x, z))) continue;
      put(x, z, wood ? (7.5 + 5 * hash(a + 3, b)) * Math.min(1.5, Math.max(1, gap / 9.5)) : 5.5 + 3.5 * hash(a + 3, b), (wood ? WOODS : PARK)[Math.floor(hash(a, b + 3) * 8)], gap * .72); } }); }
  if (out.length > cap) {   // 너무 많으면 숲을 고르게 솎고 남은 나무를 조금 키워요(가로수는 되도록 그대로)
    const row = out.slice(0, lined), wood = out.slice(lined); if (row.length > cap * .5) { row.sort((p, q) => (p[0] * p[0] + p[2] * p[2]) - (q[0] * q[0] + q[2] * q[2])); row.length = Math.round(cap * .5); }
    const keep = (cap - row.length) / Math.max(1, wood.length), grow = Math.min(1.5, (1 / Math.min(1, keep)) ** .42); return row.concat(wood.filter((o) => hash(o[0] * 13, o[2] * 13) < keep).map((o) => { o[3] *= grow; return o; }));
  }
  return out;
}
