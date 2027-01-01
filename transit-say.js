// INCHEON GO! — 열차·버스 안내 방송 (여러 나라 말)
// ---------------------------------------------------------------------------
// 실제 안내 방송이 말하는 차례와 틀을 따랐어요(2027년 1월 1일에 확인: 나무위키 '안내방송/열차/도시철도').
//   · 한국철도공사 구간(1호선·수인분당선): 한국어 → 영어. 영어는 역 번호까지 말해요. 중국어·일본어는 서울역·용산역·김포공항역에서만 나와서, 인천 안에서는 나오지 않아요.
//   · 인천 1·2호선: 한국어 → 영어. 갈아타는 역 가운데 일부(인천 1호선은 인천시청역을 뺀 환승역, 인천 2호선은 검암역)는 중국어·일본어까지
//   · 7호선: 한국어 → 영어  · 공항철도: 모든 역에서 한국어 → 영어 → 중국어 → 일본어
//   · 월미바다열차·자기부상열차·버스: 외국어 방송을 확인하지 못해서 한국어만
// 영어 역 이름과 역 번호는 위키백과의 노선 문서, 일본어 한자 이름은 일본어 위키백과 '仁川国際空港鉄道', 중국어 공항·검암역 이름은 인천시 중국어 누리집에서 확인했어요.
// 환승역의 음악은 실제 곡(얼씨구야 등)을 쓰지 않고 우리가 지은 짧은 가락이에요(transit-sound.js).
// ---------------------------------------------------------------------------
// 역: [영어 이름, 영어 음성이 읽기 좋게 적은 소리]
const EN = {
  인천: ["Incheon", "In-chun"], 동인천: ["Dongincheon", "Dong In-chun"], 도원: ["Dowon", "Doh-won"], 제물포: ["Jemulpo", "Jeh-mool-po"], 도화: ["Dohwa", "Doh-hwa"], 주안: ["Juan", "Joo-ahn"], 간석: ["Ganseok", "Gahn-suk"], 동암: ["Dongam", "Dong-ahm"], 백운: ["Baegun", "Baeg-oon"], 부평: ["Bupyeong", "Boo-pyung"], 부개: ["Bugae", "Boo-geh"], 송내: ["Songnae", "Song-neh"],
  송도달빛축제공원: ["Songdo Moonlight Festival Park"], 국제업무지구: ["International Business District"], 센트럴파크: ["Central Park"], 인천대입구: ["Incheon National University", "In-chun National University"], 지식정보단지: ["BIT Zone", "B I T Zone"], 테크노파크: ["Technopark", "Techno park"], 캠퍼스타운: ["Campus Town"], 동막: ["Dongmak", "Dong-mahk"], 동춘: ["Dongchun", "Dong-choon"], 원인재: ["Woninjae", "Won-in-jeh"], 신연수: ["Sinyeonsu", "Shin-yun-soo"], 선학: ["Seonhak", "Sun-hahk"], 문학경기장: ["Munhak Sports Complex", "Moon-hahk Sports Complex"], 인천터미널: ["Incheon Bus Terminal", "In-chun Bus Terminal"], 예술회관: ["Culture and Arts Center"], 인천시청: ["Incheon City Hall", "In-chun City Hall"], 간석오거리: ["Ganseogogeori", "Gahn-suk Oh-guh-ree"], 부평삼거리: ["Bupyeongsamgeori", "Boo-pyung Sahm-guh-ree"], 동수: ["Dongsu", "Dong-soo"], 부평시장: ["Bupyeong Market", "Boo-pyung Market"], 부평구청: ["Bupyeong-gu Office", "Boo-pyung-goo Office"], 갈산: ["Galsan", "Gahl-sahn"], 작전: ["Jakjeon", "Jahk-jun"], 경인교대입구: ["Gyeongin National University of Education", "Gyung-in National University of Education"], 계산: ["Gyesan", "Geh-sahn"], 임학: ["Imhak", "Im-hahk"], 박촌: ["Bakchon", "Bahk-chon"], 귤현: ["Gyulhyeon", "Gyool-hyun"], 계양: ["Gyeyang", "Geh-yahng"], 아라: ["Ara", "Ah-rah"], 신검단중앙: ["Singeomdanjungang", "Shin-gum-dahn Joong-ahng"], 검단호수공원: ["Geomdan Lake Park", "Gum-dahn Lake Park"],
  운연: ["Unyeon", "Oon-yun"], 인천대공원: ["Incheon Grand Park", "In-chun Grand Park"], 남동구청: ["Namdong-gu Office", "Nahm-dong-goo Office"], 만수: ["Mansu", "Mahn-soo"], 모래내시장: ["Moraenae Market", "Mo-reh-neh Market"], 석천사거리: ["Seokcheon Sageori", "Suk-chun Sah-guh-ree"], 석바위시장: ["Seokbawi Market", "Suk-bah-wee Market"], 시민공원: ["Citizens Park"], 주안국가산단: ["Juan National Industrial Complex", "Joo-ahn National Industrial Complex"], 가재울: ["Gajaeul", "Gah-jeh-ool"], 인천가좌: ["Incheon Gajwa", "In-chun Gah-jwah"], 서부여성회관: ["West Woman's Community Center"], 석남: ["Seongnam", "Sung-nahm"], 가정중앙시장: ["Gajeong Jungang Market", "Gah-jung Joong-ahng Market"], 가정: ["Gajeong", "Gah-jung"], 서해구청: ["Seohae-gu Office", "Suh-heh-goo Office"], 아시아드경기장: ["Asiad Stadium"], 검바위: ["Geombawi", "Gum-bah-wee"], 검암: ["Geomam", "Gum-ahm"], 독정: ["Dokjeong", "Dok-jung"], 완정: ["Wanjeong", "Wahn-jung"], 마전: ["Majeon", "Mah-jun"], 검단사거리: ["Geomdan Sageori", "Gum-dahn Sah-guh-ree"], 왕길: ["Wanggil", "Wahng-gil"], 검단오류: ["Geomdan Oryu", "Gum-dahn Oh-ryoo"],
  신포: ["Sinpo", "Shin-po"], 숭의: ["Sungui", "Soong-wee"], 인하대: ["Inha University", "In-hah University"], 송도: ["Songdo", "Song-doh"], 연수: ["Yeonsu", "Yun-soo"], 남동인더스파크: ["Namdong Induspark", "Nahm-dong Indus-park"], 호구포: ["Hogupo", "Ho-goo-po"], 인천논현: ["Incheon Nonhyeon", "In-chun Non-hyun"], 소래포구: ["Soraepogu", "So-reh-po-goo"], 월곶: ["Wolgot", "Wol-got"],
  산곡: ["Sangok", "Sahn-gok"], 굴포천: ["Gulpocheon", "Gool-po-chun"], 삼산체육관: ["Samsan Gymnasium", "Sahm-sahn Gymnasium"], 상동: ["Sang-dong", "Sahng-dong"],
  인천공항2터미널: ["Incheon International Airport Terminal 2", "In-chun International Airport Terminal 2"], 인천공항1터미널: ["Incheon International Airport Terminal 1", "In-chun International Airport Terminal 1"], 공항화물청사: ["Incheon International Airport Cargo Terminal", "In-chun International Airport Cargo Terminal"], 운서: ["Unseo", "Oon-suh"], 영종: ["Yeongjong", "Yung-jong"], 청라국제도시: ["Cheongna International City", "Chung-nah International City"],
};
// 역 번호: 한국철도공사 구간은 영어 방송에서 번호를 말해요 (경인선은 인천 161 부터 하나씩 줄고, 수인선은 인천 K272 부터)
const NO = { line1: { 인천: "161", 동인천: "160", 도원: "159", 제물포: "158", 도화: "157", 주안: "156", 간석: "155", 동암: "154", 백운: "153", 부평: "152", 부개: "151", 송내: "150" }, suin: { 인천: "K272", 신포: "K271", 숭의: "K270", 인하대: "K269", 송도: "K267", 연수: "K266", 원인재: "K265", 남동인더스파크: "K264", 호구포: "K263", 인천논현: "K262", 소래포구: "K261", 월곶: "K260" } };
// 중국어·일본어가 나오는 역: [중국어 이름(확인하지 못했으면 빈칸 → 중국어는 쉬어요), 일본어 이름, 일본어 음성이 읽을 소리]
const CJ = {
  arex: { 인천공항2터미널: ["仁川国际机场2号航站楼", "仁川国際空港第2ターミナル", "インチョンこくさいくうこう、だいにターミナル"], 인천공항1터미널: ["仁川国际机场1号航站楼", "仁川国際空港第1ターミナル", "インチョンこくさいくうこう、だいいちターミナル"], 공항화물청사: ["", "空港貨物ターミナル", "くうこうかもつターミナル"], 운서: ["云西", "雲西", "ウンソ"], 영종: ["永宗", "永宗", "ヨンジョン"], 청라국제도시: ["", "青羅国際都市", "チョンナこくさいとし"], 검암: ["黔岩", "黔岩", "コマム"], 계양: ["桂阳", "桂陽", "ケヤン"] },
  incheon1: { 계양: ["桂阳", "桂陽", "ケヤン"], 부평구청: ["富平区厅", "富平区庁", "プピョンくちょう"], 부평: ["富平", "富平", "プピョン"], 원인재: ["源仁斋", "源仁斎", "ウォニンジェ"] },
  incheon2: { 검암: ["黔岩", "黔岩", "コマム"] },
};
const LINE = {   // [방송에서 부르는 이름, 영어]
  line1: ["1호선", "Line number 1"], incheon1: ["인천 1호선", "Incheon Line number 1"], incheon2: ["인천 2호선", "Incheon Line number 2"], suin: ["수인분당선", "Suin-Bundang Line"], line7: ["7호선", "Line number 7"], arex: ["공항철도", "Airport Railroad"],
};
const KORAIL = new Set(["line1", "suin"]), FOREIGN = new Set(["line1", "suin", "incheon1", "incheon2", "line7", "arex"]);
const listKo = (a) => { const w = a.at(-1); return `${a.join("이나 ").replace(/(1호선|2호선|7호선|분당선)이나/g, "$1이나").replace("공항철도이나", "공항철도나")}${/도$/.test(w) ? "로" : "으로"}`; };
const spellNo = (s) => s.split("").join(" ");

/** 이번 역 방송. o: { xfer: [갈아탈 노선 id], side: +1 오른쪽 · -1 왼쪽 · 0 모름, last: 진짜 종점 } → [{ lang, say, show }] */
export function stationCall(line, name, o = {}) {
  const x = (o.xfer || []).filter((id) => LINE[id] && id !== line), ko = [], out = [], sideK = o.side ? `내리실 문은 ${o.side > 0 ? "오른쪽" : "왼쪽"}입니다.` : "", en = EN[name];
  ko.push(o.last ? `이번 역은 우리 열차의 마지막 역인 ${name}, ${name}역입니다.` : `이번 역은 ${name}, ${name}역입니다.`); if (sideK) ko.push(sideK);
  if (x.length) ko.push(`${listKo(x.map((id) => LINE[id][0]))} 갈아타실 고객께서는 이번 역에서 내리시기 바랍니다.`);
  out.push({ lang: "ko", say: ko.join(" "), show: ko.join(" ") }); if (!FOREIGN.has(line) || !en) return out;
  const E = (nm, no) => [`This stop is ${nm}, ${nm}.`, no ? `The station number is ${no}.` : "", o.side ? `The doors are on your ${o.side > 0 ? "right" : "left"}.` : "", x.length ? `You can transfer to the ${x.map((id) => LINE[id][1]).join(" or the ")}.` : "", o.last ? "This is the last stop." : ""].filter(Boolean).join(" ");
  const no = KORAIL.has(line) ? NO[line]?.[name] : ""; out.push({ lang: "en", say: E(en[1] || en[0], no && spellNo(no)), show: E(en[0], no) });
  const cj = CJ[line]?.[name]; if (cj) { if (cj[0]) out.push({ lang: "zh", say: `前方到站是，${cj[0]}，${cj[0]}站。`, show: `前方到站是 ${cj[0]}站。` }); out.push({ lang: "ja", say: `まもなく、${cj[2]}、${cj[2]}えきです。`, show: `まもなく、${cj[1]}駅です。` }); }
  return out;
}
/** 떠난 뒤 첫 방송(한국철도공사 구간): 어디로 가는 열차인지 */
const FAR = { 용산: ["Yongsan", "Yong-sahn"] };
export function boundCall(line, dest) {
  if (!KORAIL.has(line)) return null; const en = EN[dest] || FAR[dest], out = [{ lang: "ko", say: `우리 열차는 ${dest}, ${dest} 가는 열차입니다.`, show: `우리 열차는 ${dest}, ${dest} 가는 열차입니다.` }];
  if (en) out.push({ lang: "en", say: `This train is bound for ${en[1]}, ${en[1]}. Thank you.`, show: `This train is bound for ${en[0]}, ${en[0]}. Thank you.` }); return out;
}
export const closeCall = (line) => [{ lang: "ko", say: line === "arex" ? "열차가 곧 출발합니다. 출입문 닫습니다." : "출입문 닫습니다.", show: line === "arex" ? "열차가 곧 출발합니다. 출입문 닫습니다." : "출입문 닫습니다." }];
/** 버스: 이번 정류소와 다음 정류소 */
export function busCall(name, next) { const t = `이번 정류소는 ${name}입니다.${next ? ` 다음 정류소는 ${next}입니다.` : ""}`; return [{ lang: "ko", say: t, show: t }]; }
export const NAMES = EN;
