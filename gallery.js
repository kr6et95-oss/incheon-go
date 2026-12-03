// 현장 사진 갤러리 (Firebase Firestore)
// - 학생: 학급 코드 + 별명으로 사진을 올립니다. 올린 사진은 선생님이 승인해야 모두에게 보입니다.
// - 선생님: 구글 계정으로 로그인해 학급 코드를 만들고, 사진을 승인하거나 지웁니다.
// - 사진은 휴대폰에서 작게 줄여(위치 정보 EXIF 도 함께 사라짐) Firestore 에 글자(base64)로 저장합니다.
//   그래서 Cloud Storage 없이 무료(Spark) 요금제로 쓸 수 있어요.
// 설정: gallery-config.js, 보안 규칙: firestore.rules, 안내: docs/GALLERY_SETUP.md

const SDK = "https://www.gstatic.com/firebasejs/13.4.0";
const CONFIG = window.INCHEON_GO_FIREBASE;
const PROFILE_KEY = "incheonGo.galleryProfile";
const world = window.INCHEON_GO_WORLD;
const landmarkById = new Map(world.landmarks.map((l) => [l.id, l]));
const chapterName = new Map(world.chapters.map((c) => [c.id, c.name]));

const $ = (s, root = document) => root.querySelector(s);
const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safeImg = (src) => (typeof src === "string" && src.startsWith("data:image/jpeg;base64,") ? src : "");

const modal = $("#gallery-modal");
const body = $("#gallery-body");
const summary = $("#gallery-summary");
const openButton = $("#gallery-button");

let fb = null;          // Firebase 함수 모음
let posts = [];         // 공개된 게시물
let isTeacher = false;
let view = "list";
const filters = { grade: "", classNum: "", landmark: "" };

function loadProfile() {
  try { return JSON.parse(localStorage.getItem(PROFILE_KEY)) || null; } catch { return null; }
}
function saveProfile(profile) {
  try { localStorage.setItem(PROFILE_KEY, JSON.stringify(profile)); } catch { /* 저장이 안 돼도 이번 접속에서는 쓸 수 있어요 */ }
}

async function ensureFirebase() {
  if (fb) return fb;
  const [app, auth, store] = await Promise.all([
    import(`${SDK}/firebase-app.js`),
    import(`${SDK}/firebase-auth.js`),
    import(`${SDK}/firebase-firestore.js`),
  ]);
  const firebaseApp = app.initializeApp(CONFIG);
  fb = { ...auth, ...store, auth: auth.getAuth(firebaseApp), db: store.getFirestore(firebaseApp) };
  await new Promise((resolve) => { const stop = fb.onAuthStateChanged(fb.auth, () => { stop(); resolve(); }); });
  return fb;
}

async function ensureStudentAuth() {
  await ensureFirebase();
  if (!fb.auth.currentUser) await fb.signInAnonymously(fb.auth);
  return fb.auth.currentUser;
}

function setBusy(text) {
  body.innerHTML = `<p class="gallery-empty">${esc(text)}</p>`;
}

function friendlyError(error) {
  const code = error?.code || "";
  if (code.includes("failed-precondition")) return "선생님: Firestore 색인을 만들어야 해요. (안내서 6단계)";
  if (code.includes("permission-denied")) return "권한이 없어요. 학급 코드가 닫혔거나 선생님 계정이 등록되지 않았을 수 있어요.";
  if (code.includes("unavailable") || code.includes("network")) return "인터넷 연결을 확인해 주세요.";
  if (code.includes("popup")) return "로그인 창이 닫혔어요. 다시 시도해 주세요.";
  if (code.includes("operation-not-allowed")) return "Firebase 콘솔에서 로그인 방법(익명, Google)을 켜 주세요.";
  return "문제가 생겼어요. 잠시 뒤 다시 시도해 주세요.";
}

// ── 열기 ────────────────────────────────────────────────────────────────
async function openGallery() {
  modal.hidden = false;
  if (!CONFIG) {
    summary.textContent = "아직 선생님이 갤러리를 연결하지 않았어요.";
    body.innerHTML = `<p class="gallery-empty">현장 사진 갤러리는 선생님이 Firebase 를 연결하면 열려요.<br />(선생님용 안내: docs/GALLERY_SETUP.md)</p>`;
    return;
  }
  await showList();
}

function closeGallery() {
  modal.hidden = true;
}

// ── 목록 ────────────────────────────────────────────────────────────────
const PAGE = 48;
let lastDoc = null;
let hasMore = false;

// 최신순으로 48장씩 불러옵니다. (Firestore 복합 색인 posts: status ↑, createdAt ↓ 이 필요해요)
async function fetchApproved(more = false) {
  await ensureFirebase();
  const parts = [fb.collection(fb.db, "posts"), fb.where("status", "==", "approved"), fb.orderBy("createdAt", "desc")];
  if (more && lastDoc) parts.push(fb.startAfter(lastDoc));
  parts.push(fb.limit(PAGE));
  const snap = await fb.getDocs(fb.query(...parts));
  const page = snap.docs.map((d) => ({ id: d.id, ...d.data() }));
  posts = more ? posts.concat(page) : page;
  lastDoc = snap.docs[snap.docs.length - 1] || lastDoc;
  hasMore = snap.docs.length === PAGE;
}

function toolbar() {
  const grades = [...new Set(posts.map((p) => p.grade))].sort((a, b) => a - b);
  const classes = [...new Set(posts.filter((p) => !filters.grade || String(p.grade) === filters.grade).map((p) => p.classNum))].sort((a, b) => a - b);
  const used = [...new Set(posts.map((p) => p.landmark))].filter((id) => landmarkById.has(id));
  const profile = loadProfile();
  return `
    <div class="gallery-toolbar">
      <select data-filter="grade" aria-label="학년"><option value="">전체 학년</option>${grades.map((g) => `<option value="${g}" ${String(g) === filters.grade ? "selected" : ""}>${g}학년</option>`).join("")}</select>
      <select data-filter="classNum" aria-label="반"><option value="">전체 반</option>${classes.map((c) => `<option value="${c}" ${String(c) === filters.classNum ? "selected" : ""}>${c}반</option>`).join("")}</select>
      <select data-filter="landmark" aria-label="장소"><option value="">모든 장소</option>${used.map((id) => `<option value="${id}" ${id === filters.landmark ? "selected" : ""}>${esc(landmarkById.get(id).name)}</option>`).join("")}</select>
      <span class="gallery-spacer"></span>
      <button type="button" class="gallery-btn" data-go="class">🏫 우리 반 목표</button>
      ${profile ? `<button type="button" class="gallery-btn" data-go="mine">내 사진</button>` : ""}
      <button type="button" class="gallery-btn primary" data-go="upload">📷 사진 올리기</button>
      <button type="button" class="gallery-btn ghost" data-go="teacher">${isTeacher ? "선생님 관리" : "선생님"}</button>
    </div>`;
}

async function showList() {
  view = "list";
  setBusy("사진을 불러오는 중…");
  try {
    await fetchApproved();
  } catch (error) {
    body.innerHTML = `<p class="gallery-empty">${esc(friendlyError(error))}</p>`;
    return;
  }
  renderList();
}

function renderList() {
  const shown = posts.filter((p) => (!filters.grade || String(p.grade) === filters.grade)
    && (!filters.classNum || String(p.classNum) === filters.classNum)
    && (!filters.landmark || p.landmark === filters.landmark));
  summary.textContent = `불러온 사진 ${posts.length}장${shown.length !== posts.length ? ` · 지금 보이는 사진 ${shown.length}장` : ""}`;
  body.innerHTML = toolbar() + (shown.length === 0
    ? `<p class="gallery-empty">아직 사진이 없어요. 현장체험학습에서 첫 사진을 올려 보세요!</p>`
    : `<div class="gallery-grid">${shown.map(cardHtml).join("")}</div>`)
    + (hasMore ? `<button type="button" class="gallery-btn" data-go="more">사진 더 보기</button>` : "");
}

function cardHtml(p) {
  const landmark = landmarkById.get(p.landmark);
  return `
    <button type="button" class="gallery-card" data-open="${esc(p.id)}">
      <img src="${safeImg(p.thumb)}" alt="${esc(landmark?.name || "")} 사진" loading="lazy" />
      ${p.verified ? `<span class="gallery-badge">📍 현장 인증</span>` : ""}
      <b>${esc(landmark?.name || p.landmark)}</b>
      <small>${esc(p.grade)}학년 ${esc(p.classNum)}반 · ${esc(p.nickname)}</small>
      ${isTeacher ? `<span class="gallery-del" data-delete="${esc(p.id)}" role="button" aria-label="삭제">×</span>` : ""}
    </button>`;
}

async function showDetail(id, list = posts) {
  const p = list.find((x) => x.id === id);
  if (!p) return;
  const landmark = landmarkById.get(p.landmark);
  const date = p.createdAt?.toDate?.();
  body.innerHTML = `
    <div class="gallery-detail">
      <button type="button" class="gallery-btn ghost" data-go="${view === "teacher-detail" ? "teacher" : "back"}">← ${view === "teacher-detail" ? "승인 목록으로" : "목록으로"}</button>
      <div class="gallery-photo"><img src="${safeImg(p.thumb)}" alt="" /></div>
      <h3>${esc(landmark?.name || p.landmark)} ${p.verified ? `<span class="gallery-badge inline">📍 현장 인증</span>` : ""}</h3>
      <p class="gallery-meta">${esc(chapterName.get(landmark?.chapter) || "")} · ${esc(p.grade)}학년 ${esc(p.classNum)}반 · ${esc(p.nickname)}${date ? ` · ${date.toLocaleDateString("ko-KR")}` : ""}</p>
      ${p.caption ? `<p class="gallery-caption">${esc(p.caption)}</p>` : ""}
    </div>`;
  try {
    const photo = await fb.getDoc(fb.doc(fb.db, "photos", id));
    const src = safeImg(photo.data()?.image);
    if (src && view !== "list-gone") $(".gallery-photo img", body)?.setAttribute("src", src);
  } catch { /* 큰 사진을 못 불러오면 작은 사진을 그대로 보여 줍니다 */ }
}

// ── 학급 참여 ───────────────────────────────────────────────────────────
function showJoin() {
  view = "join";
  summary.textContent = "처음 한 번만 학급 코드와 별명을 정해요.";
  body.innerHTML = `
    <form class="gallery-form" data-form="join">
      <button type="button" class="gallery-btn ghost" data-go="back">← 목록으로</button>
      <label>학급 코드 <small>선생님이 알려 준 코드</small><input name="code" required maxlength="20" autocomplete="off" placeholder="예: 6-3-K4PZ" /></label>
      <label>별명 <small>실제 이름 대신 별명을 써 주세요 (12자까지)</small><input name="nickname" required maxlength="12" autocomplete="off" placeholder="예: 갯벌탐험대" /></label>
      <p class="gallery-error" aria-live="polite"></p>
      <button type="submit" class="gallery-btn primary">들어가기</button>
    </form>`;
}

async function submitJoin(form) {
  const err = $(".gallery-error", form);
  const code = form.code.value.trim().toUpperCase();
  const nickname = form.nickname.value.trim();
  if (!code || !nickname) { err.textContent = "학급 코드와 별명을 모두 써 주세요."; return; }
  err.textContent = "확인하는 중…";
  try {
    await ensureFirebase();
    const snap = await fb.getDoc(fb.doc(fb.db, "classes", code));
    if (!snap.exists()) { err.textContent = "없는 학급 코드예요. 선생님께 다시 확인해 주세요."; return; }
    const c = snap.data();
    if (c.active !== true) { err.textContent = "지금은 이 학급의 사진 올리기가 닫혀 있어요."; return; }
    saveProfile({ code, grade: c.grade, classNum: c.classNum, label: c.label || "", nickname });
    syncProgress();
    showUpload();
  } catch (error) {
    err.textContent = friendlyError(error);
  }
}

// ── 사진 올리기 ─────────────────────────────────────────────────────────
function nearestLandmark() {
  const status = window.incheonGo?.getFieldStatus?.();
  if (!status?.position) return null;
  let best = null;
  world.landmarks.forEach((l) => {
    const center = l.checkin?.center || l.center;
    const d = window.incheonGo.distanceMeters(status.position.center, center);
    if (!best || d < best.d) best = { id: l.id, d, radius: (l.checkin?.radiusM ?? 150) + Math.min(status.position.accuracy || 0, 50) };
  });
  return best;
}

function isVerifiedAt(landmarkId) {
  const status = window.incheonGo?.getFieldStatus?.();
  if (status?.mode !== "field" || !status.position) return false;
  const l = landmarkById.get(landmarkId);
  const center = l.checkin?.center || l.center;
  return window.incheonGo.distanceMeters(status.position.center, center) <= (l.checkin?.radiusM ?? 150) + Math.min(status.position.accuracy || 0, 50);
}

function showUpload() {
  const profile = loadProfile();
  if (!profile) { showJoin(); return; }
  view = "upload";
  const near = nearestLandmark();
  const preselect = near && near.d <= near.radius ? near.id : "";
  summary.textContent = `${profile.grade}학년 ${profile.classNum}반 · ${profile.nickname}`;
  const options = world.chapters.map((c) => `<optgroup label="${esc(c.name)}">${world.landmarks.filter((l) => l.chapter === c.id)
    .map((l) => `<option value="${l.id}" ${l.id === preselect ? "selected" : ""}>${esc(l.name)}</option>`).join("")}</optgroup>`).join("");
  body.innerHTML = `
    <form class="gallery-form" data-form="upload">
      <button type="button" class="gallery-btn ghost" data-go="back">← 목록으로</button>
      <label>어디에서 찍었나요?<select name="landmark" required><option value="">장소 고르기</option>${options}</select></label>
      <p class="gallery-hint" data-verify-hint></p>
      <label>사진<input name="photo" type="file" accept="image/*" required /></label>
      <div class="gallery-preview" hidden><img alt="미리 보기" /></div>
      <label>한 줄 소감 <small>120자까지</small><textarea name="caption" maxlength="120" rows="2" placeholder="예: 등대가 생각보다 훨씬 작고 귀여웠어요"></textarea></label>
      <label class="gallery-check"><input type="checkbox" name="safe" /> 사람 얼굴이나 이름표가 나오지 않게 찍었어요</label>
      <p class="gallery-hint">올린 사진은 선생님이 확인한 뒤에 친구들에게 보여요. 사진의 위치 정보는 지워서 올려요.</p>
      <p class="gallery-error" aria-live="polite"></p>
      <button type="submit" class="gallery-btn primary">올리기</button>
      <button type="button" class="gallery-btn ghost small" data-go="rejoin">학급 코드·별명 바꾸기</button>
    </form>`;
  updateVerifyHint($("form", body));
}

function updateVerifyHint(form) {
  const hint = $("[data-verify-hint]", form);
  const id = form.landmark.value;
  if (!id) { hint.textContent = ""; return; }
  hint.textContent = isVerifiedAt(id)
    ? "📍 지금 이 장소 가까이에 있어요. '현장 인증' 표시가 붙어요."
    : "현장 탐험 모드에서 이 장소 가까이 가면 '현장 인증' 표시가 붙어요.";
}

function loadImage(file) {
  return new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => { URL.revokeObjectURL(url); resolve(img); };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error("image")); };
    img.src = url;
  });
}

// 캔버스로 다시 그리면 EXIF(위치 정보 포함)가 사라집니다.
function shrink(img, maxSide, maxChars, quality = 0.78) {
  let side = maxSide;
  for (let i = 0; i < 8; i += 1) {
    const scale = Math.min(1, side / Math.max(img.naturalWidth, img.naturalHeight));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(img.naturalWidth * scale);
    canvas.height = Math.round(img.naturalHeight * scale);
    canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
    const data = canvas.toDataURL("image/jpeg", quality);
    if (data.length < maxChars) return data;
    quality = Math.max(0.45, quality - 0.08);
    side = Math.round(side * 0.85);
  }
  throw new Error("too-big");
}

async function submitUpload(form) {
  const err = $(".gallery-error", form);
  const submit = $("button[type=submit]", form);
  const profile = loadProfile();
  const file = form.photo.files?.[0];
  if (!form.landmark.value) { err.textContent = "사진을 찍은 장소를 골라 주세요."; return; }
  if (!file) { err.textContent = "올릴 사진을 골라 주세요."; return; }
  if (!form.safe.checked) { err.textContent = "얼굴이나 이름표가 나오지 않았는지 확인하고 체크해 주세요."; return; }
  submit.disabled = true;
  err.textContent = "사진을 줄이는 중…";
  try {
    const img = await loadImage(file);
    const image = shrink(img, 1280, 440000);
    const thumb = shrink(img, 360, 45000, 0.68);
    err.textContent = "올리는 중…";
    const user = await ensureStudentAuth();
    const postRef = fb.doc(fb.collection(fb.db, "posts"));
    const batch = fb.writeBatch(fb.db);
    batch.set(postRef, {
      uid: user.uid,
      classCode: profile.code,
      grade: profile.grade,
      classNum: profile.classNum,
      nickname: profile.nickname.slice(0, 12),
      landmark: form.landmark.value,
      caption: form.caption.value.trim().slice(0, 120),
      verified: isVerifiedAt(form.landmark.value),
      status: "pending",
      createdAt: fb.serverTimestamp(),
      thumb,
    });
    batch.set(fb.doc(fb.db, "photos", postRef.id), { uid: user.uid, image });
    await batch.commit();
    summary.textContent = "올렸어요! 선생님이 확인하면 갤러리에 보여요.";
    await showMine();
  } catch (error) {
    submit.disabled = false;
    err.textContent = error?.message === "too-big" ? "사진이 너무 커요. 다른 사진으로 해 보세요."
      : error?.message === "image" ? "사진을 열 수 없어요. 다른 사진으로 해 보세요." : friendlyError(error);
  }
}

// ── 내 사진 ─────────────────────────────────────────────────────────────
let minePosts = [];
async function showMine() {
  view = "mine";
  setBusy("내 사진을 불러오는 중…");
  try {
    const user = await ensureStudentAuth();
    const snap = await fb.getDocs(fb.query(fb.collection(fb.db, "posts"), fb.where("uid", "==", user.uid), fb.limit(100)));
    minePosts = snap.docs.map((d) => ({ id: d.id, ...d.data() }))
      .sort((a, b) => (b.createdAt?.toMillis?.() || 0) - (a.createdAt?.toMillis?.() || 0));
  } catch (error) {
    body.innerHTML = `<p class="gallery-empty">${esc(friendlyError(error))}</p>`;
    return;
  }
  const label = { pending: "승인 기다리는 중", approved: "공개됨", hidden: "선생님이 숨김" };
  body.innerHTML = `
    <div class="gallery-toolbar"><button type="button" class="gallery-btn ghost" data-go="back">← 목록으로</button><span class="gallery-spacer"></span><button type="button" class="gallery-btn primary" data-go="upload">📷 또 올리기</button></div>
    ${minePosts.length === 0 ? `<p class="gallery-empty">아직 올린 사진이 없어요.</p>` : `<div class="gallery-grid">${minePosts.map((p) => `
      <div class="gallery-card mine">
        <img src="${safeImg(p.thumb)}" alt="" loading="lazy" />
        <span class="gallery-status ${esc(p.status)}">${esc(label[p.status] || p.status)}</span>
        <b>${esc(landmarkById.get(p.landmark)?.name || p.landmark)}</b>
        <button type="button" class="gallery-btn ghost small" data-delete-mine="${esc(p.id)}">지우기</button>
      </div>`).join("")}</div>`}`;
}

async function deletePost(id) {
  const batch = fb.writeBatch(fb.db);
  batch.delete(fb.doc(fb.db, "photos", id));
  batch.delete(fb.doc(fb.db, "posts", id));
  await batch.commit();
}

// ── 우리 반 협동 목표 ─────────────────────────────────────────────────────
// 학생마다 classes/{코드}/members/{uid} 에 '푼 미션 수, 카드 수, 불씨 수'만 올립니다.
// 반 전체가 푼 미션 수를 더해 선생님이 정한 목표(goal)를 향해 함께 채워요. 순위는 보여 주지 않아요.
const DEFAULT_GOAL = 300;
let syncTimer = null;

async function syncProgress() {
  const profile = loadProfile();
  if (!CONFIG || !profile) return;
  const summary = window.incheonGo?.getProgressSummary?.();
  if (!summary) return;
  try {
    const user = await ensureStudentAuth();
    await fb.setDoc(fb.doc(fb.db, "classes", profile.code, "members", user.uid), {
      nickname: profile.nickname.slice(0, 12),
      missions: Math.min(500, summary.missions | 0),
      cards: Math.min(100, summary.cards | 0),
      gold: Math.min(100, summary.gold | 0),
      embers: Math.min(6, summary.embers | 0),
      updatedAt: fb.serverTimestamp(),
    });
  } catch { /* 연결이 안 되면 다음에 다시 올려요 */ }
}
window.addEventListener("incheon-go:progress", () => {
  clearTimeout(syncTimer);
  syncTimer = setTimeout(syncProgress, 4000);
});

async function showClassGoal() {
  const profile = loadProfile();
  if (!profile) { showJoin(); return; }
  view = "class";
  setBusy("우리 반 목표를 불러오는 중…");
  await syncProgress();
  try {
    await ensureFirebase();
    const [classSnap, memberSnap] = await Promise.all([
      fb.getDoc(fb.doc(fb.db, "classes", profile.code)),
      fb.getDocs(fb.collection(fb.db, "classes", profile.code, "members")),
    ]);
    const cls = classSnap.data() || {};
    const goal = Number(cls.goal) > 0 ? Number(cls.goal) : DEFAULT_GOAL;
    const members = memberSnap.docs.map((d) => d.data()).sort((a, b) => String(a.nickname).localeCompare(String(b.nickname), "ko"));
    const total = members.reduce((sum, m) => sum + (m.missions || 0), 0);
    const cards = members.reduce((sum, m) => sum + (m.cards || 0), 0);
    const embers = members.reduce((sum, m) => sum + (m.embers || 0), 0);
    const pct = Math.min(100, Math.round((total / goal) * 100));
    const steps = [25, 50, 75, 100];
    summary.textContent = `${profile.grade}학년 ${profile.classNum}반 · 함께 모은 기억`;
    body.innerHTML = `
      <div class="gallery-toolbar"><button type="button" class="gallery-btn ghost" data-go="back">← 갤러리</button></div>
      <section class="class-goal">
        <h3>🏫 우리 반이 함께 되찾은 기억</h3>
        <p class="class-goal-num"><b>${total}</b> / ${goal} 미션</p>
        <div class="class-goal-bar"><i style="width:${pct}%"></i>${steps.map((st) => `<span class="${pct >= st ? "on" : ""}" style="left:${st}%">${st === 100 ? "🏮" : "✦"}</span>`).join("")}</div>
        <p class="class-goal-msg">${pct >= 100 ? "목표 달성! 우리 반 모두가 인천의 등불지기예요. 🎉" : pct >= 75 ? "거의 다 왔어요! 조금만 더 힘내요." : pct >= 50 ? "절반을 넘었어요! 서로 도와 가며 계속 가 봐요." : pct >= 25 ? "좋은 출발이에요! 친구들과 함께 기억을 모아요." : "우리 반의 첫 기억들을 모아 볼까요?"}</p>
        <div class="class-goal-stats"><span>함께한 친구 <b>${members.length}</b>명</span><span>모은 카드 <b>${cards}</b>장</span><span>되찾은 불씨 <b>${embers}</b>개</span></div>
      </section>
      <h4 class="gallery-h">함께한 등불지기</h4>
      <div class="class-members">${members.map((m) => `<span class="class-member"><i>🏮</i>${esc(m.nickname)}<small>${m.missions || 0}</small></span>`).join("") || '<p class="gallery-empty small">아직 함께한 친구가 없어요.</p>'}</div>
      <p class="gallery-hint">미션을 풀면 몇 초 뒤 자동으로 우리 반 기록에 더해져요. 올라가는 것은 별명과 숫자(미션·카드·불씨 수)뿐이에요.</p>`;
  } catch (error) {
    body.innerHTML = `<div class="gallery-toolbar"><button type="button" class="gallery-btn ghost" data-go="back">← 갤러리</button></div><p class="gallery-empty">${esc(friendlyError(error))}</p>`;
  }
}

// ── 선생님 ──────────────────────────────────────────────────────────────
async function teacherLogin() {
  await ensureFirebase();
  const user = fb.auth.currentUser;
  if (!user || user.isAnonymous) {
    await fb.signInWithPopup(fb.auth, new fb.GoogleAuthProvider());
  }
  // 선생님 목록에 있는지는 보안 규칙이 정합니다. 학급 목록을 읽을 수 있으면 선생님이에요.
  try {
    await fb.getDocs(fb.query(fb.collection(fb.db, "classes"), fb.limit(1)));
    isTeacher = true;
  } catch {
    isTeacher = false;
  }
}

async function showTeacher() {
  view = "teacher";
  setBusy("선생님 계정을 확인하는 중…");
  try {
    await teacherLogin();
  } catch (error) {
    body.innerHTML = `<div class="gallery-toolbar"><button type="button" class="gallery-btn ghost" data-go="back">← 목록으로</button></div><p class="gallery-empty">${esc(friendlyError(error))}</p>`;
    return;
  }
  if (!isTeacher) {
    body.innerHTML = `<div class="gallery-toolbar"><button type="button" class="gallery-btn ghost" data-go="back">← 목록으로</button><span class="gallery-spacer"></span><button type="button" class="gallery-btn ghost" data-go="logout">로그아웃</button></div>
      <p class="gallery-empty">${esc(fb.auth.currentUser?.email || "이 계정")}은(는) 선생님 목록에 없어요.<br />firestore.rules 의 선생님 이메일 목록을 확인해 주세요.</p>`;
    return;
  }
  const [pendingSnap, classSnap] = await Promise.all([
    fb.getDocs(fb.query(fb.collection(fb.db, "posts"), fb.where("status", "==", "pending"), fb.limit(200))),
    fb.getDocs(fb.collection(fb.db, "classes")),
  ]);
  const pending = pendingSnap.docs.map((d) => ({ id: d.id, ...d.data() }))
    .sort((a, b) => (a.createdAt?.toMillis?.() || 0) - (b.createdAt?.toMillis?.() || 0));
  minePosts = pending;
  const classes = classSnap.docs.map((d) => ({ code: d.id, ...d.data() })).sort((a, b) => a.grade - b.grade || a.classNum - b.classNum);
  summary.textContent = `선생님 · ${fb.auth.currentUser.email}`;
  body.innerHTML = `
    <div class="gallery-toolbar"><button type="button" class="gallery-btn ghost" data-go="back">← 갤러리 보기</button><span class="gallery-spacer"></span><button type="button" class="gallery-btn ghost" data-go="logout">로그아웃</button></div>
    <h3 class="gallery-h">승인 기다리는 사진 ${pending.length}장</h3>
    ${pending.length === 0 ? `<p class="gallery-empty small">기다리는 사진이 없어요.</p>` : `<div class="gallery-grid">${pending.map((p) => `
      <div class="gallery-card review">
        <img src="${safeImg(p.thumb)}" alt="" data-zoom="${esc(p.id)}" />
        ${p.verified ? `<span class="gallery-badge">📍 현장 인증</span>` : ""}
        <b>${esc(landmarkById.get(p.landmark)?.name || p.landmark)}</b>
        <small>${esc(p.grade)}학년 ${esc(p.classNum)}반 · ${esc(p.nickname)}</small>
        ${p.caption ? `<small class="gallery-cap">“${esc(p.caption)}”</small>` : ""}
        <div class="gallery-actions">
          <button type="button" class="gallery-btn primary small" data-approve="${esc(p.id)}">공개</button>
          <button type="button" class="gallery-btn ghost small" data-hide="${esc(p.id)}">숨김</button>
          <button type="button" class="gallery-btn danger small" data-delete="${esc(p.id)}">삭제</button>
        </div>
      </div>`).join("")}</div>`}
    <h3 class="gallery-h">학급 코드</h3>
    <form class="gallery-form inline" data-form="class">
      <label>학년<input name="grade" type="number" min="1" max="6" required /></label>
      <label>반<input name="classNum" type="number" min="1" max="20" required /></label>
      <label>메모 <small>선택</small><input name="label" maxlength="20" placeholder="예: 2026 현장체험학습" /></label>
      <button type="submit" class="gallery-btn primary">코드 만들기</button>
      <p class="gallery-error" aria-live="polite"></p>
    </form>
    <div class="gallery-classes">${classes.length === 0 ? `<p class="gallery-empty small">아직 만든 학급 코드가 없어요.</p>` : classes.map((c) => `
      <div class="gallery-class">
        <b>${esc(c.grade)}학년 ${esc(c.classNum)}반</b> <code>${esc(c.code)}</code> <small>${esc(c.label || "")}</small>
        <span class="gallery-spacer"></span>
        <label class="goal-input">목표 <input type="number" min="10" max="5000" value="${Number(c.goal) > 0 ? Number(c.goal) : DEFAULT_GOAL}" data-goal="${esc(c.code)}" /> 미션</label>
        <button type="button" class="gallery-btn ${c.active ? "ghost" : "primary"} small" data-toggle-class="${esc(c.code)}" data-active="${c.active ? 1 : 0}">${c.active ? "올리기 닫기" : "올리기 열기"}</button>
      </div>`).join("")}</div>`;
}

function randomCode(grade, classNum) {
  const letters = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";
  let tail = "";
  const bytes = crypto.getRandomValues(new Uint8Array(4));
  bytes.forEach((b) => { tail += letters[b % letters.length]; });
  return `${grade}-${classNum}-${tail}`;
}

async function submitClass(form) {
  const err = $(".gallery-error", form);
  const grade = Number(form.grade.value);
  const classNum = Number(form.classNum.value);
  if (!(grade >= 1 && grade <= 6) || !(classNum >= 1 && classNum <= 20)) { err.textContent = "학년(1~6)과 반을 확인해 주세요."; return; }
  try {
    const code = randomCode(grade, classNum);
    await fb.setDoc(fb.doc(fb.db, "classes", code), { grade, classNum, label: form.label.value.trim().slice(0, 20), active: true, createdAt: fb.serverTimestamp() });
    await showTeacher();
  } catch (error) {
    err.textContent = friendlyError(error);
  }
}

// ── 이벤트 ──────────────────────────────────────────────────────────────
openButton.addEventListener("click", openGallery);
$("#gallery-close").addEventListener("click", closeGallery);
modal.addEventListener("click", (event) => { if (event.target === modal) closeGallery(); });
document.addEventListener("keydown", (event) => { if (event.key === "Escape" && !modal.hidden) closeGallery(); });

body.addEventListener("change", (event) => {
  const select = event.target.closest("[data-filter]");
  if (select) {
    filters[select.dataset.filter] = select.value;
    if (select.dataset.filter === "grade") filters.classNum = "";
    renderList();
    return;
  }
  const form = event.target.closest("form[data-form=upload]");
  if (!form) return;
  if (event.target.name === "landmark") updateVerifyHint(form);
  if (event.target.name === "photo" && event.target.files?.[0]) {
    const preview = $(".gallery-preview", form);
    const url = URL.createObjectURL(event.target.files[0]);
    $("img", preview).src = url;
    preview.hidden = false;
  }
});

body.addEventListener("change", async (event) => {
  const input = event.target.closest("[data-goal]");
  if (!input || !isTeacher) return;
  const goal = Math.max(10, Math.min(5000, Number(input.value) || DEFAULT_GOAL));
  try {
    await fb.updateDoc(fb.doc(fb.db, "classes", input.dataset.goal), { goal });
    summary.textContent = `${input.dataset.goal} 학급 목표를 ${goal} 미션으로 정했어요.`;
  } catch (error) { summary.textContent = friendlyError(error); }
});

body.addEventListener("submit", (event) => {
  event.preventDefault();
  const form = event.target;
  if (form.dataset.form === "join") submitJoin(form);
  else if (form.dataset.form === "upload") submitUpload(form);
  else if (form.dataset.form === "class") submitClass(form);
});

body.addEventListener("click", async (event) => {
  const t = event.target.closest("[data-go],[data-open],[data-delete],[data-delete-mine],[data-approve],[data-hide],[data-toggle-class],[data-zoom]");
  if (!t) return;
  try {
    if (t.dataset.delete !== undefined) {
      event.stopPropagation();
      if (!window.confirm("이 사진을 지울까요? 되돌릴 수 없어요.")) return;
      await deletePost(t.dataset.delete);
      if (view === "teacher") await showTeacher(); else await showList();
      return;
    }
    if (t.dataset.go === "back") return void showList();
    if (t.dataset.go === "more") { await fetchApproved(true); return void renderList(); }
    if (t.dataset.go === "upload") return void showUpload();
    if (t.dataset.go === "rejoin") return void showJoin();
    if (t.dataset.go === "mine") return void showMine();
    if (t.dataset.go === "class") return void showClassGoal();
    if (t.dataset.go === "teacher") return void showTeacher();
    if (t.dataset.go === "logout") { await fb.signOut(fb.auth); isTeacher = false; return void showList(); }
    if (t.dataset.open) return void showDetail(t.dataset.open);
    if (t.dataset.zoom) { view = "teacher-detail"; return void showDetail(t.dataset.zoom, minePosts); }
    if (t.dataset.deleteMine) {
      if (!window.confirm("내 사진을 지울까요?")) return;
      await deletePost(t.dataset.deleteMine);
      return void showMine();
    }
    if (t.dataset.approve || t.dataset.hide) {
      await fb.updateDoc(fb.doc(fb.db, "posts", t.dataset.approve || t.dataset.hide), { status: t.dataset.approve ? "approved" : "hidden" });
      return void showTeacher();
    }
    if (t.dataset.toggleClass) {
      await fb.updateDoc(fb.doc(fb.db, "classes", t.dataset.toggleClass), { active: t.dataset.active !== "1" });
      return void showTeacher();
    }
  } catch (error) {
    summary.textContent = friendlyError(error);
  }
});
