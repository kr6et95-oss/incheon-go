// INCHEON GO! — 랜드마크 카드
// ---------------------------------------------------------------------------
// 랜드마크를 해방하면 카드를 한 장 얻습니다. 카드마다 별을 3개까지 모을 수 있습니다.
//   ★ 해방      지도 탐험이나 현장 탐험에서 랜드마크를 해방
//   ★ 한 번에   그 랜드마크의 필수 미션을 모두 첫 시도에 맞힘 (다시 풀어서 얻을 수도 있음)
//   ★ 현장 방문 현장 탐험으로 직접 찾아가 해방
//
// 카드 그림: 기본은 data/card-art.js 의 일러스트입니다(없는 랜드마크는 아래 선 그림 emblems).
// assets/cards/<랜드마크 id>.jpg 를 넣으면 그 사진·그림이 대신 들어갑니다(가로 4 : 세로 3 권장, 480×360).
// 예) assets/cards/gtower.jpg
// ---------------------------------------------------------------------------
window.INCHEON_GO_CARDS = {
  // 지역별 카드 색
  themes: {
    songdo: ["#1f8a8a", "#0d3b4a"],
    port: ["#b5553c", "#4a1f1a"],
    ganghwa: ["#5d8f3a", "#1f3d1c"],
    yeongjong: ["#3f77c9", "#16284f"],
    bupyeong: ["#c98a2b", "#4a3312"],
  },

  // viewBox 0 0 100 100, 선으로만 그린 상징
  emblems: {
    "neungheodae": '<path d="M14 52l36-18 36 18z"/><path d="M24 52v24M76 52v24M20 76h60"/><path d="M8 88q20-8 42 0t42 0"/>',
    "central-park": '<path d="M6 70q22-10 44 0t44 0"/><path d="M34 62h32l-4 8H38z"/><path d="M42 62v-8h16v8"/><path d="M12 54V24h10v30M78 54V18h10v36"/>',
    "city-museum": '<path d="M10 82V46h80v36z"/><path d="M6 46l44-14 44 14z"/><path d="M24 82V58h12v24M44 58h32v14H44z"/>',   // 접힌 평지붕(2026-12 새 모델)
    "songdo-tidalflat": '<path d="M6 70q22-8 44 0t44 0M6 82q22-8 44 0t44 0"/><path d="M58 52q6-14 14-10l8-6M66 46v12M62 58l-4 10M70 58l4 10"/><path d="M12 40h12v-20h6v20h8v-28h6v28"/>',
    "munhaksan": '<path d="M4 88l30-44 14 14 18-30 30 60z"/><path d="M50 28h28v-8H50zM56 20v-8M64 20v-10M72 20v-8"/><path d="M30 62h40"/>',
    "gapgotdon": '<path d="M10 86V50h80v36z"/><path d="M10 50v-8h8v8h8v-8h8v8h8v-8h8v8h8v-8h8v8h8v-8h8v8"/><path d="M42 86V68a8 8 0 0 1 16 0v18M66 62h18M78 58l10-4"/>',
    "palmido-lighthouse": '<path d="M14 90l14-20h44l14 20z"/><path d="M30 70V50h12v20M36 50v-8M32 42h8"/><path d="M58 70V14h12v56M56 14h16M64 14V6"/>',
    "camp-market": '<path d="M8 88V56h44v32zM8 56l22-14 22 14"/><path d="M60 88V20h10v68"/><path d="M76 88V66h16M76 66l14-8"/>',
    "gyeyang-fortress": '<path d="M4 70l18-10 14 6 16-12 16 8 14-6 14 8"/><path d="M14 66v-8h6v6M34 64v-8h6v6M58 60v-8h6v6M80 62v-8h6v6"/><path d="M20 90V78h60v12zM44 90V82h12v8"/>',
    "bupyeong-dohobu": '<path d="M8 46q20-6 42-20 22 14 42 20-8 4-16 3H24q-8 1-16-3z"/><path d="M24 50v30M76 50v30M16 80h68M42 80V62h16v18"/><circle cx="86" cy="30" r="10"/><path d="M86 40v40"/>',
    "mitsubishi-houses": '<path d="M6 50l14-12h60l14 12zM10 50v34h80V50"/><path d="M18 84V66h8v18M38 84V66h8v18M58 84V66h8v18M78 84V66h8v18M30 50v34M50 50v34M70 50v34"/>',
    "bupyeong-tunnel": '<path d="M4 60q20-30 46-36t46 36"/><path d="M34 86V64a16 16 0 0 1 32 0v22"/><path d="M30 86V62h4M66 62h4v24M30 62h40M6 86h88"/>',
    "dongincheon-station": '<path d="M10 86V46h80v40zM36 46V26h34v20M40 32h26M40 38h26"/><path d="M20 56h60M22 86V66h14v20M44 86V66h14v20M66 86V66h14v20"/>',
    "naedong-anglican": '<path d="M36 90V44l14-10 14 10v46zM40 34V18h20v16M50 18V6M45 10h10"/><path d="M46 52v26M54 52v26M14 90V64l22-8M86 90V64l-22-8M8 90h84"/>',
    hwadojin: '<path d="M8 46q20-4 30-18h24q10 14 30 18-8 5-16 3H24q-8 2-16-3z"/><path d="M28 50v36M72 50v36M28 60h44M18 86h64"/>',
    baedari: '<path d="M14 86V34l36-12 36 12v52z"/><path d="M24 86V56h14v30M46 56h30v18H46zM52 56v18M58 56v18M64 56v18M70 56v18M30 42h40"/>',
    "changyeong-school": '<path d="M8 86V40h84v46zM8 40l42-22 42 22"/><path d="M18 50h10v12H18zM36 50h10v12H36zM54 50h10v12H54zM72 50h10v12H72zM44 86V70h12v16M50 18V8h10l-4 4 4 4H50"/>',
    "sinheung-school": '<path d="M8 84V42h84v42zM8 42h84M8 56h84M8 70h84"/><path d="M22 42v42M36 42v42M64 42v42M78 42v42M44 84V70h12v14M50 42V14h14l-4 5 4 5H50"/><circle cx="20" cy="24" r="9"/><path d="M14 17q6 7 0 14M26 17q-6 7 0 14"/>',
    "sudoguksan-museum": '<path d="M6 88l16-18h14l8-12h14l8-14h28v44z"/><path d="M26 76h8v8h-8zM44 64h8v8h-8zM62 52h8v8h-8zM76 62h8v8h-8z"/><circle cx="24" cy="26" r="12"/><path d="M30 20a12 12 0 0 1-12 14"/>',
    paeru: '<path d="M14 90V44M34 90V44M66 90V44M86 90V44M8 44h84M10 36h80"/><path d="M4 30q14-2 16-12h60q2 10 16 12zM30 18q10-2 12-10h16q2 8 12 10"/>',
    "incheon-station": '<path d="M8 86V40h84v46zM8 58h84"/><path d="M18 46v8M30 46v8M42 46v8M54 46v8M66 46v8M78 46v8M40 86V68h20v18M30 30h40M36 22h28v8"/>',
    "wolmi-observatory": '<path d="M34 86V40h32v46zM26 40h48l6-10H20zM30 30q20-16 40 0M50 14v-8"/><path d="M34 74q20 8 40-6M34 58q20 8 40-6M22 86h56"/>',
    "wolmi-sea-train": '<path d="M4 58h92M4 64h92M24 64v26M76 64v26M20 90h8M72 90h8"/><path d="M18 56V30q0-8 8-8h48q8 0 8 8v26z"/><path d="M24 30h20v12H24zM56 30h20v12H56zM50 22v34M14 50h4M82 50h4"/>',
    "wolmi-theme-park": '<circle cx="50" cy="42" r="30"/><circle cx="50" cy="42" r="4"/><path d="M50 12v60M20 42h60M29 21l42 42M71 21L29 63M46 46L32 90M54 46l14 44M26 90h48"/><path d="M46 8h8v6h-8zM76 38h8v6h-8zM16 38h8v6h-8zM46 70h8v6h-8z"/>',
    "yeongjong-bridge": '<path d="M4 60h92M4 70h92M28 86V18M72 86V18"/><path d="M4 58q16-6 24-40q22 44 44 0q8 34 24 40M40 44v16M50 50v10M60 44v16"/>',
    chamseongdan: '<path d="M14 86q0-18 36-18t36 18zM28 68V40h44v28M44 40V30h12v10"/><path d="M6 86h88M34 52h32"/>',
    "ganghwa-anglican": '<path d="M6 54q22-4 44-20 22 16 44 20-10 5-18 3H24q-8 2-18-3zM30 32q10-2 20-12 10 10 20 12"/><path d="M50 20V6M44 11h12M24 58v28M76 58v28M16 86h68M42 86V68h16v18"/>',
    "bupyeong-museum": '<path d="M10 86V34h34v52zM44 86V46h46v40zM44 46l46-10"/><path d="M18 44h18M18 54h18M18 64h18M54 58h8v12h-8zM70 58h8v12h-8zM6 86h88"/>',
    gtower: '<path d="M38 88V30l12-18 12 18v58z"/><path d="M38 50h24M38 68h24M22 88h56"/>',
    tribowl: '<path d="M12 46h30q-2 24-15 24T12 46zM58 46h30q-2 24-15 24T58 46zM34 26h32q-2 26-16 26T34 26z"/><path d="M8 84q10-6 20 0t20 0 20 0 20 0"/>',
    "posco-tower": '<path d="M34 90V26l20-16 12 20v60z"/><path d="M34 44l32 6M34 62l32 6M20 90h60"/>',
    "writing-museum": '<path d="M16 62q14-34 34-18t34-14v34q-14 14-34 2T16 72z"/><path d="M30 58q10-10 20-2M56 52q8 6 18-2"/>',
    "art-center": '<path d="M12 74q16-46 40-42t36 42z"/><path d="M40 52v16M40 52l12-4v14"/><circle cx="37" cy="69" r="3.5"/><circle cx="49" cy="63" r="3.5"/>',
    dapdong: '<path d="M40 88V34l10-20 10 20v54z"/><path d="M50 14V4M45 8h10M18 88V58l8-10 8 10v30M66 88V58l8-10 8 10v30M10 88h80"/><circle cx="50" cy="48" r="5"/>',
    "open-port-museum": '<path d="M12 86V50h76v36zM8 50h84M36 50a14 14 0 0 1 28 0"/><path d="M42 86V68a8 8 0 0 1 16 0v18M22 60v16M32 60v16M68 60v16M78 60v16"/>',
    hongyemun: '<path d="M8 20l24 12h36l24-12v68H8z"/><path d="M36 88V62a14 14 0 0 1 28 0v26"/><path d="M32 32v20M68 32v20"/>',
    "macarthur-statue": '<path d="M36 90V50h28v40zM28 90h44"/><circle cx="50" cy="16" r="6"/><path d="M42 50V30q8-8 16 0v20M44 12h14"/>',
    jeondeungsa: '<path d="M6 44q22-4 44-24 22 20 44 24-10 6-18 4H24q-8 2-18-4z"/><path d="M24 48v36M76 48v36M16 84h68M42 84V62h16v22"/>',
    chojijin: '<path d="M8 86V42q42-14 84 0v44z"/><path d="M8 42v-8h10v6M30 36v-8h10v7M60 35v-7h10v8M82 40v-6h10v8M42 86V68a8 8 0 0 1 16 0v18"/>',
    goryeogung: '<path d="M10 46q20-6 40-22 20 16 40 22-8 4-14 3H24q-6 1-14-3z"/><path d="M26 50v30M74 50v30M18 80h64M40 80V58h20v22M44 64h12M44 70h12"/>',
    "jemulpo-club": '<path d="M16 86V46l34-22 34 22v40z"/><path d="M30 86V64a8 8 0 0 1 16 0v22M54 86V64a8 8 0 0 1 16 0v22"/>',
    "jajang-museum": '<path d="M16 50h68q-4 34-34 34T16 50z"/><path d="M30 44q6-10 0-18M50 44q6-10 0-18M70 44q6-10 0-18"/>',
    dolmen: '<path d="M12 40l10-12h58l8 12z"/><path d="M26 40v44h10V40M64 40v44h10V40M8 84h84"/>',
    gwangseongbo: '<path d="M10 86V44h12v10h12V44h12v10h12V44h12v10h10v32z"/><path d="M40 86V72a10 10 0 0 1 20 0v14"/>',
    "incheon-bridge": '<path d="M30 88V14M70 88V14M4 66h92"/><path d="M30 18L8 66M30 18l16 48M70 18l22 48M70 18L54 66"/>',
    "icn-terminal": '<path d="M50 10q6 6 6 18v14l32 20v8L56 60v16l10 8v6l-16-5-16 5v-6l10-8V60L12 70v-8l32-20V28q0-12 6-18z"/>',
    // 새 랜드마크 11곳 (2026-12-05)
    "incheon-dohobu": '<path d="M4 40l20-18 16 12 14-16 22 22"/><path d="M14 58q36-18 72 0"/><path d="M22 58v26h56V58"/><path d="M42 84V68h16v16"/>',
    "incheon-hyanggyo": '<path d="M16 30h68M16 38h68"/><path d="M22 30v56M78 30v56"/><path d="M32 38V24M42 38V24M52 38V24M62 38V24M72 38V24"/><path d="M8 88h84"/>',
    woninjae: '<path d="M10 56q30-16 60 0"/><path d="M18 56v28h44V56"/><path d="M36 84V68h10v16"/><path d="M84 84V40M76 52l8-14 8 14M74 64l10-14 10 14"/>',
    gulpocheon: '<path d="M6 62q22-10 44 0t44 0M6 76q22-10 44 0t44 0"/><path d="M28 48l20-26M42 18l12 8"/><path d="M62 30l6 8 6-8 6 8 6-8"/>',
    "bupyeong-hyanggyo": '<path d="M10 46q40-20 80 0"/><path d="M20 46v30h60V46"/><path d="M34 58h32v12H34zM50 58v12"/><path d="M8 84h84"/>',
    yeongjongjin: '<path d="M10 84V54h80v30z"/><path d="M10 54v-8h8v8h8v-8h8v8h8v-8h8v8h8v-8h8v8h8v-8h8v8"/><path d="M34 46V34h32v12M30 34l20-12 20 12"/><path d="M6 92q22-6 44 0t44 0"/>',
    yonggungsa: '<path d="M38 60q12-8 24 0"/><path d="M42 60v22h16V60"/><path d="M8 84h84"/><path d="M20 84V44M12 52q8-20 16 0M80 84V44M72 52q8-20 16 0"/>',
    mulchido: '<path d="M10 66q20-30 40-30t40 30z"/><path d="M28 52l4-8 4 8M48 44l4-8 4 8M66 52l4-8 4 8"/><path d="M4 76q24-8 46 0t46 0"/><path d="M84 40v-14M82 26h4"/>',
    yeonmudang: '<path d="M38 84V34q12-14 24 0v50z"/><path d="M30 84h40"/><path d="M45 44h10M45 54h10M45 64h10"/><path d="M8 90h84"/>',
    deokjinjin: '<path d="M12 84V50h76v34z"/><path d="M40 84V68a10 10 0 0 1 20 0v16"/><path d="M26 50l24-16 24 16"/><path d="M6 92q22-6 44 0t44 0"/>',
    "munhak-stadium": '<path d="M8 74q42 22 84 0V60q-42 22-84 0z"/><path d="M8 60q42-22 84 0"/><path d="M20 52V22M40 46V18M60 46V18M80 52V22"/><path d="M20 22l20 22M40 18l20 26M60 18l20 30"/>',
    "incheon-city-hall": '<path d="M18 84V34h64v50"/><path d="M18 46h64M18 58h64M18 70h64"/><path d="M40 84V72h20v12"/><path d="M8 88h84"/><path d="M90 88V60M90 60l-8 4 8 4"/>',
    "incheon-grand-park": '<path d="M4 50l18-20 14 12 16-22 22 26 22-14"/><path d="M14 74q36-14 72 0q-36 14-72 0z"/><path d="M50 74V58M44 62q6-10 12 0"/><path d="M20 86h60"/>',
    "sorae-port": '<path d="M12 70h44l-8 12H20z"/><path d="M34 70V44l14 22"/><path d="M60 50h36M64 50v24M74 50v24M84 50v24"/><path d="M4 88q22-6 46 0t46 0"/><path d="M76 34a6 6 0 1 0 12 0a6 6 0 1 0-12 0M74 30l-4-4M90 30l4-4"/>',
    "incheon-lock": '<path d="M10 30v54M90 30v54"/><path d="M10 84h80"/><path d="M10 54q20-6 40 0t40 0"/><path d="M28 54l6-12h32l6 12"/><path d="M44 42V32h12v10"/><path d="M4 30h12M84 30h12"/>',
    "ara-waterway": '<path d="M34 70a20 26 0 1 1 32 0a20 6 0 0 1-32 0z"/><path d="M42 50a8 10 0 1 0 16 0a8 10 0 1 0-16 0"/><path d="M80 80V20h10v60"/><path d="M4 88q22-6 46 0t46 0"/>',
    yongheunggung: '<path d="M8 50q42-24 84 0"/><path d="M18 50v34h64V50"/><path d="M42 84V64h16v20"/><path d="M26 58h10v10H26zM64 58h10v10H64z"/><path d="M8 88h84"/>',
    // 새 랜드마크 (2026-12-13)
    "emigration-museum": '<path d="M12 88V40q38-14 76 0v48z"/><path d="M8 88V22h10v66"/><path d="M28 62h52M40 62v26M68 62v26"/><path d="M30 34q20 10 40 0l-6 10H36z"/><path d="M50 34V20"/>',
    "landing-memorial": '<path d="M6 88l34-34v34zM94 88L60 54v34z"/><path d="M14 80h18M14 72h12M68 80h18M74 72h12"/><path d="M46 88V58h8v30M47 58V14h6v44"/><path d="M42 88h16"/>',
    "jayu-park": '<path d="M8 88L40 18l4 70M92 88L60 18l-4 70"/><path d="M20 88L46 28M80 88L54 28"/><path d="M6 88h88"/><circle cx="50" cy="78" r="6"/>',
    "daebul-hotel": '<path d="M14 88V34h72v54z"/><path d="M10 34l40-14 40 14"/><path d="M22 42h10v12H22zM45 42h10v12H45zM68 42h10v12H68z"/><path d="M14 64h72M20 64v24M38 64v24M62 64v24M80 64v24"/><path d="M44 88V74a6 6 0 0 1 12 0v14"/>',
    "sinpo-market": '<path d="M8 88V50q42-34 84 0v38"/><path d="M20 88V58M40 88V48M60 88V48M80 88V58"/><path d="M26 74h28v14M62 70h14v18"/><circle cx="30" cy="70" r="4"/><circle cx="40" cy="68" r="4"/>',
    "art-platform": '<path d="M8 86V44l20-12 20 12v42zM52 86V44l20-12 20 12v42z"/><path d="M16 86V62h24v24M60 86V62h24v24M28 62v24M72 62v24"/><path d="M40 54h20M40 50v8M60 50v8"/>',
    "peace-observatory": '<path d="M14 88V48h22v40M36 88V30h24v58M60 88V56h26v32"/><path d="M40 38h16M40 46h16M40 54h16M64 64h18"/><path d="M48 30V18M42 18h12"/><path d="M4 92q22-6 46 0t46 0"/>',
    "asiad-stadium": '<ellipse cx="50" cy="60" rx="40" ry="22"/><ellipse cx="50" cy="60" rx="24" ry="11"/><path d="M10 56q10-30 50-34 20 0 28 10M90 64q-10 20-40 22"/><path d="M50 49v22"/>',
    // 새 랜드마크 (2026-12-13)
    "daeryong-market": '<path d="M6 88V50l14-10 14 10v38M34 88V46l16-10 16 10v42M66 88V52l14-10 14 10v36"/><path d="M12 62h16v10H12zM40 58h20v10H40zM72 64h16v10H72z"/><path d="M20 40V14M80 42V14M20 20q30 10 60 0"/>',
    "muuido-walkway": '<path d="M4 64h92M4 70h92"/><path d="M14 70v20M34 70v20M54 70v20M74 70v20M14 64V54M34 64V54M54 64V54M74 64V54M10 54h70"/><path d="M60 50V30l10-14 10 8 10 26z"/><circle cx="88" cy="60" r="5"/>',
  },

  // 카드 그림: assets/cards/<id>.jpg (480×360). 그림을 바꾸면 imageVersion 을 올려 주세요(폰이 옛 그림을 기억하지 않게).
  // 그림은 화면에 보일 때만 받아요(loading="lazy") — 예전처럼 시작하자마자 72장을 미리 받지 않아요.
  imageVersion: "20261213b",
  imageUrl(id) {
    return `./assets/cards/${String(id).replace(/[^a-z0-9-]/g, "")}.jpg?v=${this.imageVersion}`;
  },
  customImages: {},          // 예전 코드와 맞추려고 남겨 둔 빈 자리
  probeCustomImages() {},    // 더 이상 미리 찾지 않아요

  art(id) {
    const safe = String(id).replace(/[^a-z0-9-]/g, "");
    return `<img src="${this.imageUrl(safe)}" alt="" loading="lazy" decoding="async" onerror="this.outerHTML=window.INCHEON_GO_CARDS.fallbackArt('${safe}')" />`;
  },

  // 카드 그림 파일이 없을 때 쓰는 그림: data/card-art.js 의 일러스트, 없으면 간단한 상징
  fallbackArt(id) {
    const illustration = window.INCHEON_GO_CARD_ART?.[id];
    if (illustration) return illustration;
    const emblem = this.emblems[id] || '<circle cx="50" cy="50" r="30"/>';
    return `<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${emblem}</svg>`;
  },
};
