// INCHEON GO! — 아트홀 함께 보기 연결 (2026-12-07)
// 여러 학생이 같은 콘서트홀에 들어와 서로의 캐릭터·자리·반응을 보고, 선생님이 고른 영상·그림을 함께 봐요.
//  - 선생님이 Firebase 를 연결했으면(gallery-config.js 에 databaseURL 까지): Firebase Realtime Database 로 여러 기기가 함께해요.
//  - 아직 연결 전이면 '연습 모드': 같은 컴퓨터·같은 브라우저의 다른 창끼리만 함께해요(BroadcastChannel). 시험해 보기 좋아요.
// 올라가는 것: 별명(12자까지), 캐릭터 색 번호, 홀 안 위치·방향·앉은 자리 번호, 이모지 반응 번호. 실제 이름·사진·글은 없어요.
// 함께 걷기(👥): 걸어 보기 장면에서도 같은 학급 코드 친구들이 캐릭터로 보여요(joinWalk, walks/{코드}/{장소}). 선생님이 고른 배경 음악은 walks/{코드}/music,
//   선생님이 바꾼 하늘(밤·불꽃놀이)은 walks/{코드}/sky/{장소}.
// 선생님 방송(🎙)을 켜면 선생님 목소리가 0.2초씩 잘게 올라갔다가 곧 덮어써져요(마지막 16묶음, 약 3초만 남아요).
// 보안 규칙: database.rules.json, 안내: docs/HALL_SETUP.md
const SDK = "https://www.gstatic.com/firebasejs/13.4.0";
const CONFIG = () => window.INCHEON_GO_FIREBASE;

export const hallMode = () => (CONFIG()?.databaseURL ? "firebase" : "local");
// 🔗 초대 방: 선생님이 단추 한 번으로 여는 손님용 방. 학급 코드와 따로라서 학생들 방과 섞이지 않고, 선생님이 폭파하면 모두 나가고 그 링크도 끝나요.
const ROOM_ABC = "ABCDEFGHJKMNPQRSTVWXYZ23456789";
export const isInvite = (code) => /^ROOM-[A-Z0-9]{8,14}$/.test(String(code || ""));
export function newInviteCode() { const b = new Uint8Array(12); crypto.getRandomValues(b); return "ROOM-" + [...b].map((v) => ROOM_ABC[v % ROOM_ABC.length]).join(""); }
export const cleanCode = (s) => String(s || "").trim().toUpperCase().replace(/[^A-Z0-9-]/g, "").slice(0, 24);

// ── 탐험대원(프로필)마다 따로 쓰는 Firebase 익명 계정 ─────────────────────────────
// 태블릿 한 대를 여러 학생이 나눠 쓰면 대원마다 다른 익명 계정을 써요. 그래야 '내 사진', 우리 반 기록, 홀 자리가 섞이지 않아요.
// 첫 대원(p1)은 예전처럼 기본 앱을 그대로 써서, 이미 올린 사진과 기록이 계속 이어져요. (gallery.js 도 이 이름을 함께 써요)
const DEFAULT_APP = "[DEFAULT]";
export const explorerId = () => { const id = window.incheonGo?.getProfileId?.(); return typeof id === "string" && id ? id : "p1"; };
export const appName = () => { const id = explorerId(); return id === "p1" ? DEFAULT_APP : `incheongo-${id.replace(/[^A-Za-z0-9_-]/g, "").slice(0, 40)}`; };
export function firebaseApp(appM, name = appName()) {   // name: 불러오기 전에 정한 이름 (그사이 대원을 바꿔도 섞이지 않게)
  return appM.getApps().find((a) => a.name === name) || (name === DEFAULT_APP ? appM.initializeApp(CONFIG()) : appM.initializeApp(CONFIG(), name));
}

// ── 별명: 한글·영어·숫자만, 12자까지, 나쁜 말은 막아요 (gallery.js 도 같이 써요) ─────────────
// 그림 문자·보이지 않는 글자·주소 같은 기호는 조용히 지워요. 나쁜 말 목록은 띄어쓰기·숫자·기호를 빼고 비교해요.
const NICK_BAD = [
  "시발", "씨발", "씨빨", "시빨", "씨바", "ㅅㅂ", "ㅆㅂ", "ㅅㅃ", "병신", "븅신", "빙신", "ㅂㅅ", "ㅄ", "개새", "개색", "개섀", "개세끼",
  "새끼", "섀끼", "쌔끼", "새기", "좆", "존나", "졸라", "존내", "ㅈㄴ", "지랄", "ㅈㄹ", "닥쳐", "꺼져", "미친", "ㅁㅊ", "썅", "쌍년",
  "엿먹", "엠창", "느금", "니애미", "니미", "애미", "애비", "걸레", "창녀", "찐따", "애자", "틀딱", "급식충", "일베", "섹스",
  "야동", "보지", "자지", "변태", "똥꼬", "죽어", "뒤져", "디져", "죽여", "fuck", "fuk", "shit", "bitch", "sex", "porn", "dick",
  "ㅅㄲ", "시벌", "씨벌", "씨부랄", "등신", "또라이", "ㅗㅗ", "sibal", "ssibal", "shibal", "tlqkf", "qudtls",
  "pussy", "asshole", "cunt", "nigg", "hitler", "nazi", "stupid", "idiot",
];
// 좋은 낱말 속에 우연히 들어 있는 경우(정보지킴이 → 보지, 새기록 → 새기, 제일베스트 → 일베)는 먼저 빼고 살펴요.
const NICK_OK = ["지킴이", "새기록", "베스트"];
const NICK_LATIN_SHORT = new Set(["sex", "shit", "dick", "fuk"]);   // 영어 짧은 말은 한 낱말 안에서만 (push it, bus ex… 는 괜찮아요)
export const cleanNick = (s) => String(s ?? "").normalize("NFC").replace(/[^가-힣ㄱ-ㅎㅏ-ㅣA-Za-z0-9 _-]/g, "").replace(/\s+/g, " ").trim().slice(0, 12).trim();
export function nickProblem(s) {
  const nick = cleanNick(s);
  if (!nick) return "별명을 한글·영어·숫자로 써 주세요.";
  let low = nick.toLowerCase();
  NICK_OK.forEach((w) => { low = low.split(w).join(" "); });
  const leetOf = (t) => t.replace(/[0134578@$]/g, (c) => ({ 0: "o", 1: "i", 3: "e", 4: "a", 5: "s", 7: "t", 8: "b", "@": "a", $: "s" }[c]));
  const only = (t) => t.replace(/[^가-힣ㄱ-ㅎㅏ-ㅣa-z]/g, "");
  const bare = only(low), leet = only(leetOf(low));
  const noJamo = bare.replace(/[ㄱ-ㅎㅏ-ㅣ]/g, "");   // 시ㅇ발 처럼 낱자를 끼워 넣은 것
  // 영어 짧은 말: 띄어 쓴 낱말마다, 그리고 한 글자씩 띄어 쓴 것(f u c k)은 붙여서 살펴요
  const words = low.split(" ").map((t) => only(leetOf(t))).filter(Boolean);
  if (words.length > 1 && words.every((t) => t.length === 1)) words.push(words.join(""));
  const bad = NICK_BAD.some((w) => (NICK_LATIN_SHORT.has(w)
    ? words.some((t) => t.includes(w))
    : bare.includes(w) || leet.includes(w) || noJamo.includes(w)));
  return bad ? "그 별명은 쓸 수 없어요. 친구가 들어도 기분 좋은 별명을 지어 주세요." : "";
}
const safeMe = (p) => ({ ...p, n: cleanNick(p?.n) || "탐험가" });

export class HallError extends Error {
  constructor(code, message) { super(message || code); this.code = code; }
}

// ── 공통: 듣는 곳 ───────────────────────────────────────────────────────────
class Emitter {
  constructor() { this.handlers = {}; this.early = []; }
  on(ev, fn) { (this.handlers[ev] ||= []).push(fn); if (this.early.length) { const q = this.early.filter((e) => e[0] === ev); this.early = this.early.filter((e) => e[0] !== ev); for (const [, ...a] of q) { try { fn(...a); } catch (e) { console.error(e); } } } return this; }
  emit(ev, ...a) { if (!this.handlers[ev] && (ev === "peer" || ev === "avatar") && this.early.length < 200) { this.early.push([ev, ...a]); return; }   // 듣는 쪽이 준비되기 전에 온 친구 소식은 모아 두었다가 전해요
    for (const fn of this.handlers[ev] || []) { try { fn(...a); } catch (e) { console.error(e); } } }
}

// ── 연습 모드: 같은 브라우저의 다른 창끼리 ──────────────────────────────────────
class LocalRoom extends Emitter {
  constructor(code, me, teacher, ns = "hall") {   // ns: 아트홀은 "hall", 함께 걷기는 "walk:장소"
    super();
    this.mode = "local"; this.code = code || "연습"; this.isTeacher = !!teacher;
    this.uid = "L" + Math.random().toString(36).slice(2, 10);
    this.me = safeMe(me); this.peers = new Map(); this.stateKey = `incheongo.${ns}.local:${this.code}`;
    this.ch = new BroadcastChannel(`incheongo-${ns}:${this.code}`);
    this.ch.onmessage = (e) => this.onMsg(e.data);
    try { this.state = JSON.parse(localStorage.getItem(this.stateKey)) || null; } catch { this.state = null; }
    this.post({ t: "hello", uid: this.uid, p: this.me });
    this.timer = setInterval(() => { this.post({ t: "p", uid: this.uid, p: this.me }); if (this.av) this.post({ t: "av", uid: this.uid, a: this.av }); this.gc(); }, 2000);
    this.bye = () => this.post({ t: "bye", uid: this.uid });
    window.addEventListener("pagehide", this.bye);
    setTimeout(() => { this.emit("open", true); this.emit("state", this.state); this.emit("voiceOn", false); }, 0);
  }
  post(m) { try { this.ch.postMessage(m); } catch { /* 창이 닫히는 중 */ } }
  now() { return Date.now(); }
  onMsg(m) {
    if (!m || m.uid === this.uid) return;
    if (m.t === "hello") { this.peer(m.uid, m.p); this.post({ t: "p", uid: this.uid, p: this.me }); if (this.av) this.post({ t: "av", uid: this.uid, a: this.av }); if (this.onAir) this.post({ t: "von", uid: this.uid, on: true }); if (this.mine) this.post({ t: "more", uid: this.uid, m: this.mine }); }
    else if (m.t === "p") this.peer(m.uid, m.p);
    else if (m.t === "bye") this.drop(m.uid);
    else if (m.t === "state") { this.state = m.s; this.emit("state", m.s); }
    else if (m.t === "react") this.emit("react", m.uid, m.e);
    else if (m.t === "more") this.emit("more", m.uid, m.m);
    else if (m.t === "av") this.emit("avatar", m.uid, typeof m.a === "string" ? m.a : "");
    else if (m.t === "voice") this.emit("voice", m.q, m.at, m.d);
    else if (m.t === "blast") { this.blasted = true; this.emit("open", false); }
    else if (m.t === "von") { this.voiceFrom = m.on ? m.uid : null; this.emit("voiceOn", !!m.on); }
  }
  peer(uid, p) { if (!p) return; const had = this.peers.has(uid); this.peers.set(uid, { p, seen: Date.now() }); this.emit("peer", uid, p, !had); }
  drop(uid) {
    if (this.peers.delete(uid)) this.emit("peer", uid, null);
    if (uid === this.voiceFrom) { this.voiceFrom = null; this.emit("voiceOn", false); }   // 방송하던 창이 닫혔어요
  }
  gc() { const now = Date.now(); for (const [uid, v] of this.peers) if (now - v.seen > 7000) this.drop(uid); }
  send(p) { this.me = safeMe(p); this.post({ t: "p", uid: this.uid, p: this.me }); }
  react(e) { this.post({ t: "react", uid: this.uid, e }); }
  voice(q, at, d) { this.post({ t: "voice", uid: this.uid, q, at, d }); }
  async voiceOn(on) { this.onAir = !!on; this.post({ t: "von", uid: this.uid, on: !!on }); }
  async setState(s) {
    this.state = s; try { localStorage.setItem(this.stateKey, JSON.stringify(s)); } catch { /* 저장 못 해도 계속 */ }
    this.post({ t: "state", uid: this.uid, s }); this.emit("state", s);
  }
  async setOpen() { /* 연습 모드는 늘 열려 있어요 */ }
  async blast() { try { localStorage.setItem(`incheongo.blasted:${this.code}`, "1"); } catch { /* */ } this.post({ t: "blast", uid: this.uid }); }
  async setMusic(m) { return this.setState({ ...(this.state || {}), music: m || null }); }   // 함께 걷기 배경 음악 (연습 모드는 'state' 로 전해요)
  async setSky(s) { return this.setState({ ...(this.state || {}), sky: s || null }); }       // 함께 걷기 하늘(밤·불꽃놀이) — 연습 모드는 장소마다 'state'
  async setCall(c) { return this.setState({ ...(this.state || {}), call: c || null }); }      // 함께 걷기 '모두 모여'
  sendMore(m) { this.mine = { ...m }; this.post({ t: "more", uid: this.uid, m: this.mine }); }   // 함께 걷기 반응·찾은 조각
  setAvatar(a) { this.av = typeof a === "string" ? a : ""; this.post({ t: "av", uid: this.uid, a: this.av }); }   // 내 아바타 글자(avatar.js)
  async leave() {
    if (this.onAir) this.voiceOn(false);
    clearInterval(this.timer); this.bye(); window.removeEventListener("pagehide", this.bye);
    try { this.ch.close(); } catch { /* 이미 닫힘 */ }
  }
}

// ── Firebase ───────────────────────────────────────────────────────────────
const fbps = new Map();   // 앱 이름(대원)마다 하나
// 초대 링크로 온 손님은 늘 따로 만든 손님 계정을 써요. 그 컴퓨터에 선생님 구글 계정이 로그인되어 있으면 선생님과 같은 사람이 되어 서로 자리를 덮어쓰거든요
const GUEST_APP = "incheongo-guest";
// 막힌 인터넷에서는 실패도 성공도 오지 않아요. 기다리다 안 되면 까닭을 알려 줘요
const SLOW = "인터넷 연결이 막혀 있거나 아주 느려요. 다른 와이파이나 휴대폰 데이터로 바꿔서 다시 눌러 주세요.";
const within = (p, ms = 15000) => { let t = 0; return Promise.race([p, new Promise((_, no) => { t = setTimeout(() => no(new HallError("slow", SLOW)), ms); })]).finally(() => clearTimeout(t)); };
async function firebase(name = appName()) {
  if (!fbps.has(name)) {
    fbps.set(name, (async () => {
      const [appM, authM, dbM] = await Promise.all([import(`${SDK}/firebase-app.js`), import(`${SDK}/firebase-auth.js`), import(`${SDK}/firebase-database.js`)]);
      const app = firebaseApp(appM, name);
      const auth = authM.getAuth(app);
      await new Promise((resolve) => { const stop = authM.onAuthStateChanged(auth, () => { stop(); resolve(); }); });
      return { ...authM, ...dbM, app, auth, db: dbM.getDatabase(app) };
    })());
  }
  try { return await within(fbps.get(name), 25000); } catch (e) { if (e?.code !== "slow") fbps.delete(name); throw e; }
}

// 선생님: 구글 계정으로 로그인 (선생님 목록은 database.rules.json 이 정해요)
// 로그인 창(팝업)은 '들어가기'를 누른 바로 그 순간에 열어야 브라우저가 막지 않아요.
// 그래서 '선생님으로 들어가기'를 누를 때 warmUp() 으로 Firebase 를 미리 불러 둬요.
export async function warmUp() { if (hallMode() === "firebase") { try { await firebase(); } catch { /* 들어갈 때 다시 해 봐요 */ } } }
export async function teacherSignIn({ switchAccount = false } = {}) {
  const fb = await firebase();
  const u = fb.auth.currentUser;
  if (switchAccount && u) { try { await fb.signOut(fb.auth); } catch { /* 무시 */ } }
  if (switchAccount || !fb.auth.currentUser || fb.auth.currentUser.isAnonymous) {
    const provider = new fb.GoogleAuthProvider();
    provider.setCustomParameters({ prompt: "select_account" });
    try { await fb.signInWithPopup(fb.auth, provider); } catch (e) { throw friendly(e); }
  }
  return fb.auth.currentUser?.email || "";
}
export async function currentEmail() { try { const fb = await firebase(); const u = fb.auth.currentUser; return u && !u.isAnonymous ? u.email || "" : ""; } catch { return ""; } }

function friendly(e) {
  if (e instanceof HallError) return e;
  const c = String(e?.code || e?.message || "");
  if (/PERMISSION_DENIED|permission/i.test(c)) return new HallError("permission", "권한이 없어요.");
  if (/popup-blocked/i.test(c)) return new HallError("popup-blocked", "브라우저가 구글 로그인 창을 막았어요. 주소창 오른쪽의 '팝업 차단' 아이콘을 눌러 이 사이트의 팝업을 허용한 뒤 다시 눌러 주세요.");
  if (/popup|cancelled/i.test(c)) return new HallError("popup", "구글 로그인 창이 닫혔어요. 다시 눌러 로그인해 주세요.");
  if (/unauthorized-domain/i.test(c)) return new HallError("domain", "이 주소는 Firebase 로그인 허용 목록에 없어요. Firebase 콘솔 > Authentication > 설정 > 승인된 도메인에 이 주소를 추가해 주세요.");
  if (/operation-not-allowed/i.test(c)) return new HallError("auth", "Firebase 콘솔에서 로그인 방법(익명, Google)을 켜 주세요.");
  if (/network|unavailable/i.test(c)) return new HallError("network", "인터넷 연결을 확인해 주세요.");
  return new HallError("unknown", "연결하지 못했어요. 잠시 뒤 다시 해 보세요.");
}

// 내 아바타: avatars/{학급 코드}/{uid} = 아바타 글자 (아트홀·함께 걷기가 같이 써요). 규칙이 아직 없으면 조용히 건너뛰어요.
const AV_RE = /^1[0-9a-z]{16}$/;   // avatar.js 의 글자 모양과 같아요
function watchAvatars(room) {
  const fb = room.fb, all = fb.ref(fb.db, `avatars/${room.code}`);
  const on = (s) => { if (s.key !== room.uid) room.emit("avatar", s.key, AV_RE.test(String(s.val() || "")) ? s.val() : ""); };
  room.unsubs.push(fb.onChildAdded(all, on, () => {}), fb.onChildChanged(all, on, () => {}),
    fb.onChildRemoved(all, (s) => { if (s.key !== room.uid) room.emit("avatar", s.key, ""); else if (room.av) keepMine(room, () => { room.avOD = false; putAvatar(room); }, "tAv"); }, () => {}));
}
// 와이파이가 잠깐 끊겼다 이어지면, 서버는 '옛 연결이 끊겼다'는 것을 한참 뒤에야 알고 그때 내 자리를 지워요(이미 새 연결로 들어와 있어도).
// 가만히 서 있으면 자리를 다시 보내지 않아서 친구들 화면에서 사라진 채로 남았어요 → 내 자리가 지워졌는데 나는 나간 적이 없으면 곧바로 다시 올려요
function keepMine(room, put, slot) {
  if (room.left || room.shut) return; room.backs = (room.backs || 0) + 1; const wait = Math.min(600 * 1.6 ** Math.min(room.backs - 1, 6), 8000) + Math.random() * 300;
  clearTimeout(room[slot]); room[slot] = setTimeout(() => { if (!room.left && !room.shut) put(); }, wait); clearTimeout(room.backT); room.backT = setTimeout(() => { room.backs = 0; }, 30000);
}
function putAvatar(room) {
  if (room.left || !room.fb) return;
  const r = room.fb.ref(room.fb.db, `avatars/${room.code}/${room.uid}`), a = AV_RE.test(room.av || "") ? room.av : null;
  room.fb.set(r, a).then(() => { if (a && !room.avOD) { room.avOD = true; room.fb.onDisconnect(r).remove(); } }).catch(() => { /* 규칙이 아직 없으면 건너뛰어요 */ });
}
class FirebaseRoom extends Emitter {
  constructor(fb, code, me, teacher) {
    super();
    this.fb = fb; this.mode = "firebase"; this.code = code; this.isTeacher = !!teacher;
    this.uid = fb.auth.currentUser.uid; this.me = safeMe(me); this.offset = 0; this.unsubs = []; this.joinedAt = Date.now();
    this.base = `halls/${code}`;
  }
  r(path) { return this.fb.ref(this.fb.db, `${this.base}/${path}`); }
  now() { return Date.now() + this.offset; }
  async start() {
    const fb = this.fb;
    if (this.isTeacher) {
      try { await fb.set(this.r("open"), true); } catch (e) { const em = fb.auth.currentUser?.email || ""; throw new HallError("not-teacher", `${em ? `지금 로그인한 구글 계정(${em})은` : "이 계정은"} 선생님 계정으로 등록되어 있지 않아요. 아래 '다른 구글 계정으로 로그인'을 눌러 선생님 계정을 골라 주세요.`); }
    } else {
      let open = null;
      try { open = (await fb.get(this.r("open"))).val(); } catch (e) { throw friendly(e); }
      if (open !== true) throw new HallError("closed", "선생님이 아직 아트홀을 열지 않았어요. 학급 코드를 확인하거나 잠시 뒤 다시 들어와 주세요.");
    }
    const meRef = this.r(`players/${this.uid}`), reactRef = this.r(`reacts/${this.uid}`);
    this.meRef = meRef; this.reactRef = reactRef;
    try { await fb.set(meRef, this.me); } catch (e) { throw friendly(e); }
    await fb.onDisconnect(meRef).remove(); await fb.onDisconnect(reactRef).remove();
    const u = this.unsubs;
    u.push(fb.onValue(fb.ref(fb.db, ".info/serverTimeOffset"), (s) => { this.offset = Number(s.val()) || 0; }));
    u.push(fb.onValue(fb.ref(fb.db, ".info/connected"), (s) => {
      if (s.val() !== true || this.left) return;
      // 다시 이어지면 내 자리를 다시 올리고, 끊길 때 지울 약속도 다시 해요.
      fb.onDisconnect(meRef).remove(); fb.onDisconnect(reactRef).remove();
      fb.set(meRef, this.me).catch(() => {});
      if (this.onAir) { fb.set(this.r("voice/on"), true).catch(() => {}); fb.onDisconnect(this.r("voice")).remove(); }
      if (this.av) { this.avOD = false; putAvatar(this); }
    }));
    watchAvatars(this);
    const players = this.r("players");
    u.push(fb.onChildAdded(players, (s) => { if (s.key !== this.uid) this.emit("peer", s.key, s.val(), true); }));
    u.push(fb.onChildChanged(players, (s) => { if (s.key !== this.uid) this.emit("peer", s.key, s.val(), false); }));
    u.push(fb.onChildRemoved(players, (s) => { if (s.key !== this.uid) this.emit("peer", s.key, null); else keepMine(this, () => { fb.onDisconnect(meRef).remove(); fb.set(meRef, this.me).catch(() => {}); }, "tMe"); }));
    u.push(fb.onValue(this.r("state"), (s) => this.emit("state", s.val())));
    u.push(fb.onValue(this.r("open"), (s) => { this.shut = s.val() !== true; this.emit("open", s.val() === true); }));
    const onReact = (s) => { const v = s.val(); if (s.key !== this.uid && v && Number(v.t) > this.joinedAt - 3000 + this.offset) this.emit("react", s.key, v.e); };
    u.push(fb.onChildAdded(this.r("reacts"), onReact)); u.push(fb.onChildChanged(this.r("reacts"), onReact));
    // 선생님 방송: 켜짐/꺼짐과 목소리 묶음(16자리를 돌려 가며 덮어써요). 선생님은 자기 목소리를 받지 않아요.
    u.push(fb.onValue(this.r("voice/on"), (s) => this.emit("voiceOn", s.val() === true)));
    if (!this.isTeacher) {
      const onVoice = (s) => { const v = s.val(); if (/^s\d+$/.test(s.key) && v && typeof v.d === "string") this.emit("voice", Number(v.q), Number(v.t), v.d); };
      u.push(fb.onChildAdded(this.r("voice"), onVoice)); u.push(fb.onChildChanged(this.r("voice"), onVoice));
    }
    return this;
  }
  send(p) {
    this.me = safeMe(p);
    if (this.left) return;
    this.fb.set(this.meRef, this.me).catch((e) => this.emit("error", friendly(e)));
  }
  react(e) { this.fb.set(this.reactRef, { e, t: this.fb.serverTimestamp() }).catch(() => {}); }
  setAvatar(a) { this.av = typeof a === "string" ? a : ""; putAvatar(this); }
  voice(q, at, d) { if (!this.left) this.fb.set(this.r(`voice/s${q % 16}`), { q, t: at, d }).catch(() => {}); }
  async voiceOn(on) {
    this.onAir = !!on;
    try {
      if (on) { await this.fb.set(this.r("voice"), { on: true }); await this.fb.onDisconnect(this.r("voice")).remove(); }   // 선생님 연결이 끊기면 방송도 꺼져요
      else { await this.fb.set(this.r("voice"), null); await this.fb.onDisconnect(this.r("voice")).cancel(); }
    } catch (e) { throw friendly(e); }
  }
  async setState(s) { try { await this.fb.set(this.r("state"), s ?? null); } catch (e) { throw friendly(e); } }
  async setOpen(open) {
    try {
      await this.fb.set(this.r("open"), !!open);
      if (!open) {
        await this.fb.set(this.r("state"), null); await this.fb.set(this.r("players"), null); await this.fb.set(this.r("voice"), null);
        await this.fb.set(this.fb.ref(this.fb.db, `walks/${this.code}`), null).catch(() => {});   // 같은 학급 코드로 함께 걷던 자리도 비워요
        await this.fb.set(this.fb.ref(this.fb.db, `avatars/${this.code}`), null).catch(() => {});
      }
    } catch (e) { throw friendly(e); }
  }
  async leave() {
    if (this.onAir) await this.voiceOn(false).catch(() => {});
    this.left = true;
    for (const f of this.unsubs) { try { f(); } catch { /* 이미 끊김 */ } }
    try { await this.fb.remove(this.meRef); await this.fb.remove(this.reactRef); } catch { /* 닫힌 홀 */ }
    if (this.avOD) { try { await this.fb.remove(this.fb.ref(this.fb.db, `avatars/${this.code}/${this.uid}`)); } catch { /* 규칙 없음 */ } }
  }
}

// 아트홀에 들어가요. me = { n: 별명, c: 색 번호, x, y, z, r, s, w }
export async function joinHall({ code, me, teacher = false }) {
  code = cleanCode(code);
  const bad = nickProblem(me?.n); if (bad) throw new HallError("nick", bad);
  if (hallMode() === "local") return new LocalRoom("연습", me, teacher);   // 연습 모드는 한 방뿐이에요
  if (code.length < 3) throw new HallError("code", "학급 코드를 써 주세요.");
  let fb;
  try { fb = await firebase(); } catch (e) { throw friendly(e); }
  try {
    if (teacher) await teacherSignIn();
    else if (!fb.auth.currentUser) await fb.signInAnonymously(fb.auth);
  } catch (e) { throw friendly(e); }
  return new FirebaseRoom(fb, code, me, teacher).start();
}

// ── 함께 걷기: 걸어 보기 장면(센트럴파크 등)에서 같은 학급 코드 친구들의 캐릭터를 봐요 ──────────
// 선생님이 학급 코드를 열어 두었을 때만(아트홀에서 열었거나, 걸어 보기에서 '선생님으로 열기') 들어올 수 있어요.
// 올라가는 것: 별명, 색 번호, 장면 안 위치·방향·걷는 중인지. 자리: walks/{학급 코드}/{장소}/{uid}
class FirebaseWalk extends Emitter {
  constructor(fb, code, place, me, teacher) {
    super();
    this.fb = fb; this.mode = "firebase"; this.code = code; this.place = place; this.isTeacher = !!teacher;
    this.uid = fb.auth.currentUser.uid; this.me = safeMe(me); this.offset = 0; this.unsubs = [];
  }
  now() { return Date.now() + this.offset; }
  async start() {
    const fb = this.fb, openRef = fb.ref(fb.db, `halls/${this.code}/open`);
    if (this.isTeacher) {
      try { await fb.set(openRef, true); } catch (e) { const em = fb.auth.currentUser?.email || ""; throw new HallError("not-teacher", `${em ? `지금 로그인한 구글 계정(${em})은` : "이 계정은"} 선생님 계정으로 등록되어 있지 않아요. 아래 '다른 구글 계정으로 로그인'을 눌러 선생님 계정을 골라 주세요.`); }
    } else {
      let open = null;
      try { open = (await within(fb.get(openRef))).val(); } catch (e) { throw friendly(e); }
      if (open !== true) throw new HallError("closed", isInvite(this.code) ? INVITE_OVER : "선생님이 아직 이 학급 코드를 열지 않았어요. 코드를 확인하거나 잠시 뒤 다시 해 보세요.");
    }
    const all = fb.ref(fb.db, `walks/${this.code}/${this.place}`);
    this.meRef = fb.ref(fb.db, `walks/${this.code}/${this.place}/${this.uid}`);
    try { await within(fb.set(this.meRef, this.me)); } catch (e) { throw friendly(e); }
    // 초대 방의 선생님 자리는 연결이 끊겨도 남겨 둬요: 휴대폰에서 링크를 보내러 다른 앱으로 가면 연결이 끊기는데, 그때 온 손님도 선생님을 찾아올 수 있게
    const stay = isInvite(this.code) && this.isTeacher, bye = () => (stay ? fb.onDisconnect(fb.ref(fb.db, `walks/${this.code}/${this.place}/${this.uid}/w`)).set(0) : fb.onDisconnect(this.meRef).remove());
    this.stay = stay; if (stay) await this.clearOld();
    await bye();
    const u = this.unsubs;
    u.push(fb.onValue(fb.ref(fb.db, ".info/connected"), (s) => {
      if (s.val() !== true || this.left) return;
      bye(); fb.set(this.meRef, this.me).catch(() => {});
      if (this.mine && this.moreRef) { fb.onDisconnect(this.moreRef).remove(); fb.set(this.moreRef, this.mine).catch(() => {}); }
      if (this.onAir) { const v = fb.ref(fb.db, `walks/${this.code}/voice`); fb.set(fb.ref(fb.db, `walks/${this.code}/voice/on`), true).catch(() => {}); fb.onDisconnect(v).remove(); }
      if (this.av) { this.avOD = false; putAvatar(this); }
    }));
    watchAvatars(this);
    u.push(fb.onChildAdded(all, (s) => { if (s.key !== this.uid) this.emit("peer", s.key, s.val(), true); }));
    u.push(fb.onChildChanged(all, (s) => { if (s.key !== this.uid) this.emit("peer", s.key, s.val(), false); }));
    u.push(fb.onChildRemoved(all, (s) => { if (s.key !== this.uid) this.emit("peer", s.key, null); else keepMine(this, () => { bye(); fb.set(this.meRef, this.me).catch(() => {}); }, "tMe"); }));
    u.push(fb.onValue(openRef, (s) => { this.shut = s.val() !== true; this.emit("open", s.val() === true); }));
    u.push(fb.onValue(fb.ref(fb.db, ".info/serverTimeOffset"), (s) => { this.offset = Number(s.val()) || 0; }));
    // 배경 음악: 선생님이 고른 유튜브 음악 하나를 학급 코드 전체(모든 장소)가 같이 들어요 (walks/{코드}/music = { id, at })
    u.push(fb.onValue(fb.ref(fb.db, `walks/${this.code}/music`), (s) => { this.music = s.val() || null; this.emit("music", this.music); }, () => this.emit("music", null)));
    // 하늘: 선생님이 바꾼 밤·낮과 불꽃놀이를 이 장소를 함께 걷는 모두가 같이 봐요 (walks/{코드}/sky/{장소} = { n, f, x, z, t })
    u.push(fb.onValue(fb.ref(fb.db, `walks/${this.code}/sky/${this.place}`), (s) => { this.sky = s.val() || null; this.emit("sky", this.sky); }, () => this.emit("sky", null)));
    // 반응·찾은 조각: walks/{코드}/more/{장소}/{uid} = { f, e, k } (규칙이 아직 없으면 조용히 건너뛰어요)
    const moreAll = fb.ref(fb.db, `walks/${this.code}/more/${this.place}`);
    this.moreRef = fb.ref(fb.db, `walks/${this.code}/more/${this.place}/${this.uid}`);
    const onMore = (s) => { if (s.key !== this.uid) this.emit("more", s.key, unpackMore(s.val())); };
    u.push(fb.onChildAdded(moreAll, onMore, () => {})); u.push(fb.onChildChanged(moreAll, onMore, () => {}));
    u.push(fb.onChildRemoved(moreAll, (s) => { if (s.key !== this.uid) this.emit("more", s.key, null); else if (this.mine) keepMine(this, () => { this.moreOD = false; this.sendMore(this.mine); }, "tMore"); }, () => {}));
    // 모두 모여: walks/{코드}/call/{장소} = { x, y, z, t } (선생님 자리)
    u.push(fb.onValue(fb.ref(fb.db, `walks/${this.code}/call/${this.place}`), (s) => this.emit("call", s.val()), () => {}));
    // 선생님 방송: walks/{코드}/voice (아트홀 방송과 같은 방식, 학급 코드 전체). 선생님은 자기 목소리를 받지 않아요.
    const vref = fb.ref(fb.db, `walks/${this.code}/voice`);
    u.push(fb.onValue(fb.ref(fb.db, `walks/${this.code}/voice/on`), (s) => this.emit("voiceOn", s.val() === true), () => this.emit("voiceOn", false)));
    if (!this.isTeacher) {
      const onVoice = (s) => { const v = s.val(); if (/^s\d+$/.test(s.key) && v && typeof v.d === "string") this.emit("voice", Number(v.q), Number(v.t), v.d); };
      u.push(fb.onChildAdded(vref, onVoice, () => {})); u.push(fb.onChildChanged(vref, onVoice, () => {}));
    }
    return this;
  }
  /** 앞서 다른 장소에 남겨 둔 내 자리를 지워요(손님이 옛 자리로 찾아가지 않게) */
  async clearOld() {
    const fb = this.fb; try {
      const all = (await within(fb.get(fb.ref(fb.db, `walks/${this.code}`)), 8000)).val() || {};
      for (const [place, who] of Object.entries(all)) if (place !== this.place && !EXTRA.has(place) && who?.[this.uid]) fb.remove(fb.ref(fb.db, `walks/${this.code}/${place}/${this.uid}`)).catch(() => {});
    } catch { /* 못 지워도 계속 */ }
  }
  async setMusic(m) { try { await this.fb.set(this.fb.ref(this.fb.db, `walks/${this.code}/music`), m || null); } catch (e) { throw friendly(e); } }
  async setSky(s) { try { await this.fb.set(this.fb.ref(this.fb.db, `walks/${this.code}/sky/${this.place}`), s || null); } catch (e) { throw friendly(e); } }
  async setCall(c) { try { await this.fb.set(this.fb.ref(this.fb.db, `walks/${this.code}/call/${this.place}`), c || null); } catch (e) { throw friendly(e); } }
  sendMore(m) {
    this.mine = { ...m }; if (this.left || !this.moreRef) return;
    this.fb.set(this.moreRef, packMore(this.mine)).then(() => { if (!this.moreOD) { this.moreOD = true; this.fb.onDisconnect(this.moreRef).remove(); } }).catch(() => { /* 규칙이 아직 없으면 건너뛰어요 */ });
  }
  voice(q, at, d) { if (!this.left) this.fb.set(this.fb.ref(this.fb.db, `walks/${this.code}/voice/s${q % 16}`), { q, t: at, d }).catch(() => {}); }
  async voiceOn(on) {
    this.onAir = !!on; const r = this.fb.ref(this.fb.db, `walks/${this.code}/voice`);
    try {
      if (on) { await this.fb.set(r, { on: true }); await this.fb.onDisconnect(r).remove(); }   // 선생님 연결이 끊기면 방송도 꺼져요
      else { await this.fb.set(r, null); await this.fb.onDisconnect(r).cancel(); }
    } catch (e) { throw friendly(e); }
  }
  send(p) { this.me = safeMe(p); if (!this.left) this.fb.set(this.meRef, this.me).catch((e) => this.emit("error", friendly(e))); }
  setAvatar(a) { this.av = typeof a === "string" ? a : ""; putAvatar(this); }
  async blast() { await closeRoom(this.fb, this.code); }
  async leave() {
    if (this.onAir) await this.voiceOn(false).catch(() => {});
    this.left = true;
    for (const f of this.unsubs) { try { f(); } catch { /* 이미 끊김 */ } }
    if (this.stay) this.fb.onDisconnect(this.fb.ref(this.fb.db, `walks/${this.code}/${this.place}/${this.uid}/w`)).cancel().catch(() => {});
    try { await this.fb.remove(this.meRef); } catch { /* 닫힌 코드 */ }
    if (this.moreOD) { try { await this.fb.remove(this.moreRef); } catch { /* 규칙 없음 */ } }
    if (this.avOD) { try { await this.fb.remove(this.fb.ref(this.fb.db, `avatars/${this.code}/${this.uid}`)); } catch { /* 규칙 없음 */ } }
  }
}
const EXTRA = new Set(["music", "sky", "more", "call", "voice"]);   // walks/{코드} 아래에서 장소가 아닌 것
const INVITE_OVER = "이 초대 방은 끝났어요. 선생님께 새 링크를 받아 주세요.";
// 💥 폭파: 문을 닫으면(open=false) 들어와 있던 사람은 모두 바로 나가고, 자리·아바타 기록도 지워요
async function closeRoom(fb, code) {
  try { await fb.set(fb.ref(fb.db, `halls/${code}/open`), false); } catch (e) { throw friendly(e); }
  for (const p of [`walks/${code}`, `avatars/${code}`]) await fb.set(fb.ref(fb.db, p), null).catch(() => {});
}
/** 아까 열어 둔 초대 방을 밖에서 폭파해요(선생님 로그인) */
export async function blastRoom(code) {
  if (!isInvite(code)) return;
  if (hallMode() === "local") { try { localStorage.setItem(`incheongo.blasted:${code}`, "1"); } catch { /* */ } return; }
  await teacherSignIn(); await closeRoom(await firebase(), code);
}
/** 초대 방 살펴보기: 열려 있는지, 선생님이 지금 어느 장소에 있는지 → { open, place, name } */
export async function peekInvite(code) {
  code = cleanCode(code); if (!isInvite(code)) return { open: false };
  if (hallMode() === "local") { let at = {}; try { at = JSON.parse(localStorage.getItem(`incheongo.inviteAt:${code}`)) || {}; } catch { /* */ } return { open: !localStorage.getItem(`incheongo.blasted:${code}`), ...at }; }
  let fb; try { fb = await firebase(GUEST_APP); if (!fb.auth.currentUser) await within(fb.signInAnonymously(fb.auth)); } catch (e) { throw friendly(e); }
  try { if ((await within(fb.get(fb.ref(fb.db, `halls/${code}/open`)))).val() !== true) return { open: false }; } catch (e) { throw friendly(e); }
  try {
    const all = (await within(fb.get(fb.ref(fb.db, `walks/${code}`)))).val() || {};
    for (const [place, people] of Object.entries(all)) if (!EXTRA.has(place)) for (const p of Object.values(people || {})) if (p && p.c === 8) return { open: true, place, name: String(p.n || "선생님").slice(0, 12) };
  } catch (e) { console.warn(e); }   // 자리를 못 읽어도 링크에 적힌 장소로 들어갈 수 있어요
  return { open: true };
}
// 함께 걷기에 들어가요. place = 랜드마크 id, me = { n, c, x, y, z, r, w }
export async function joinWalk({ code, place, me, teacher = false }) {
  code = cleanCode(code); place = String(place || "").toLowerCase().replace(/[^a-z0-9-]/g, "").slice(0, 40) || "park";
  const bad = nickProblem(me?.n); if (bad) throw new HallError("nick", bad);
  if (hallMode() === "local") {
    if (isInvite(code) && localStorage.getItem(`incheongo.blasted:${code}`)) throw new HallError("closed", INVITE_OVER);
    if (isInvite(code) && teacher) { try { localStorage.setItem(`incheongo.inviteAt:${code}`, JSON.stringify({ place, name: cleanNick(me?.n) })); } catch { /* */ } }
    return new LocalRoom(isInvite(code) ? code : "연습", me, teacher, `walk:${place}`);
  }
  if (code.length < 3) throw new HallError("code", "학급 코드를 써 주세요.");
  let fb;
  try { fb = await firebase(isInvite(code) && !teacher ? GUEST_APP : undefined); } catch (e) { throw friendly(e); }
  try {
    if (teacher) await teacherSignIn();
    else if (!fb.auth.currentUser) await within(fb.signInAnonymously(fb.auth));
  } catch (e) { throw friendly(e); }
  return new FirebaseWalk(fb, code, place, me, teacher).start();
}

// ── 현장 사진 갤러리(선생님이 승인한 사진)를 홀 화면에 띄울 때 ─────────────────────────
const fsps = new Map();   // 앱 이름(대원)마다 하나
async function firestore() {
  const name = appName();
  if (!fsps.has(name)) fsps.set(name, (async () => { const fb = await firebase(); const fs = await import(`${SDK}/firebase-firestore.js`); return { fb, fs, db: fs.getFirestore(fb.app) }; })());
  try { return await fsps.get(name); } catch (e) { fsps.delete(name); throw e; }
}
// 승인된 사진 목록(작은 그림 포함, 최신 48장)
export async function galleryList() {
  const { fs, db } = await firestore();
  const q = fs.query(fs.collection(db, "posts"), fs.where("status", "==", "approved"), fs.orderBy("createdAt", "desc"), fs.limit(48));
  const snap = await fs.getDocs(q);
  return snap.docs.map((d) => ({ id: d.id, thumb: d.data().thumb, cap: `${d.data().nickname || ""} · ${d.data().caption || ""}`.slice(0, 60) }));
}
// 사진 한 장(큰 그림). 못 읽으면 작은 그림.
const photoCache = new Map();
export async function galleryImage(id) {
  if (photoCache.has(id)) return photoCache.get(id);
  const p = (async () => {
    const { fb, fs, db } = await firestore();
    if (!fb.auth.currentUser) await fb.signInAnonymously(fb.auth);
    const ok = (s) => typeof s === "string" && s.startsWith("data:image/jpeg;base64,");
    try { const d = await fs.getDoc(fs.doc(db, "photos", id)); if (ok(d.data()?.image)) return d.data().image; } catch { /* 작은 그림으로 */ }
    const d = await fs.getDoc(fs.doc(db, "posts", id)); return ok(d.data()?.thumb) ? d.data().thumb : "";
  })();
  photoCache.set(id, p); return p;
}

// 데이터베이스 규칙은 f(찾은 조각 0~29), e(반응 0~9), k(반응 시각)만 받아요. 다른 칸이 섞이면 통째로 거절해서 친구에게 아무것도 안 갔어요.
// 조각이 서른 개가 넘는 곳의 나머지(g)는 e 의 소수 자리에 담아 보내고, 받는 쪽에서 다시 나눠요.
const G_MAX = 2 ** 30;
export function packMore(m) { const o = { f: Number(m?.f) || 0, e: Number(m?.e) || 0, k: Number(m?.k) || 0 }, g = Number(m?.g) || 0; if (g > 0) o.e = ((o.e * G_MAX + g) / G_MAX) * 0.9; return o; }
export function unpackMore(m) { if (!m || typeof m !== "object") return m; const e = Number(m.e) || 0; if (Number.isInteger(e)) return m; const n = Math.round((e / 0.9) * G_MAX), i = Math.floor(n / G_MAX); return { ...m, e: i, g: n - i * G_MAX }; }
