// INCHEON GO! — 랜드마크 카드
// ---------------------------------------------------------------------------
// 랜드마크를 해방하면 카드를 한 장 얻습니다. 카드마다 별을 3개까지 모을 수 있습니다.
//   ★ 해방      지도 탐험이나 현장 탐험에서 랜드마크를 해방
//   ★ 한 번에   그 랜드마크의 필수 미션을 모두 첫 시도에 맞힘 (다시 풀어서 얻을 수도 있음)
//   ★ 현장 방문 현장 탐험으로 직접 찾아가 해방
//
// 카드 그림: 기본은 data/card-art.js 의 일러스트입니다(없는 랜드마크는 아래 선 그림 emblems).
// assets/cards/<랜드마크 id>.png 를 넣으면 그 사진·그림이 대신 들어갑니다(가로 4 : 세로 3 권장).
// 예) assets/cards/gtower.png
// ---------------------------------------------------------------------------
window.INCHEON_GO_CARDS = {
  // 지역별 카드 색
  themes: {
    songdo: ["#1f8a8a", "#0d3b4a"],
    port: ["#b5553c", "#4a1f1a"],
    ganghwa: ["#5d8f3a", "#1f3d1c"],
    yeongjong: ["#3f77c9", "#16284f"],
  },

  // viewBox 0 0 100 100, 선으로만 그린 상징
  emblems: {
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
  },

  customImages: {},
  probed: false,
  // 도감을 처음 열 때 한 번만 assets/cards/ 의 그림을 찾아봅니다.
  probeCustomImages(ids, onFound) {
    if (this.probed) return;
    this.probed = true;
    ids.forEach((id) => {
      const image = new Image();
      image.onload = () => {
        this.customImages[id] = image.src;
        onFound?.();
      };
      image.src = `./assets/cards/${id}.png`;
    });
  },

  art(id) {
    if (this.customImages[id]) return `<img src="${this.customImages[id]}" alt="" />`;
    const illustration = window.INCHEON_GO_CARD_ART?.[id];
    if (illustration) return illustration;
    const emblem = this.emblems[id] || '<circle cx="50" cy="50" r="30"/>';
    return `<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${emblem}</svg>`;
  },
};
