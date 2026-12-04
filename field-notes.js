// INCHEON GO! — 현장 관찰 미션 (사진 + 한 줄 생각)
// ---------------------------------------------------------------------------
// 현장 탐험으로 랜드마크에 도착하면, 카드 도감의 그 카드에서 '현장 관찰 미션'을 할 수 있어요.
//   1) 무엇을 찾아볼지 읽고  2) 사진을 한 장 찍고  3) 생각을 한 줄 적어요.
// 사진은 작게 줄여 이 기기의 IndexedDB 에만 저장합니다(위치 정보도 사라져요). 어디로도 보내지 않아요.
// 관찰 미션 수는 모둠 대결 결과 코드에 '숫자만' 들어갑니다.
// 문제 데이터: data/field-quests.js
// ---------------------------------------------------------------------------
(() => {
  const QUESTS = window.INCHEON_GO_FIELD_QUESTS || {};
  const world = window.INCHEON_GO_WORLD;
  const landmarkById = new Map(world.landmarks.map((l) => [l.id, l]));
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const api = () => window.incheonGo || {};
  const profileId = () => api().getProfileId?.() || "p1";
  const notesKey = () => `incheonGo.fieldNotes:${profileId()}`;

  // ── 글(기록) ── localStorage: { [랜드마크 id]: { note, at, photo: true } }
  function loadNotes() { try { return JSON.parse(localStorage.getItem(notesKey())) || {}; } catch { return {}; } }
  function saveNotes(notes) { try { localStorage.setItem(notesKey(), JSON.stringify(notes)); } catch { /* 저장 공간이 부족해요 */ } }

  // ── 사진 ── IndexedDB
  let dbPromise = null;
  function db() {
    if (dbPromise) return dbPromise;
    dbPromise = new Promise((resolve, reject) => {
      const req = indexedDB.open("incheonGoPhotos", 1);
      req.onupgradeneeded = () => req.result.createObjectStore("photos");
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
    return dbPromise;
  }
  async function putPhoto(id, blob) {
    const d = await db();
    await new Promise((res, rej) => { const tx = d.transaction("photos", "readwrite"); tx.objectStore("photos").put(blob, `${profileId()}:${id}`); tx.oncomplete = res; tx.onerror = () => rej(tx.error); });
  }
  async function getPhoto(id) {
    try {
      const d = await db();
      return await new Promise((res) => { const r = d.transaction("photos").objectStore("photos").get(`${profileId()}:${id}`); r.onsuccess = () => res(r.result || null); r.onerror = () => res(null); });
    } catch { return null; }
  }
  const urlCache = new Map();
  async function photoUrl(id) {
    const key = `${profileId()}:${id}`;
    if (urlCache.has(key)) return urlCache.get(key);
    const blob = await getPhoto(id);
    const url = blob ? URL.createObjectURL(blob) : "";
    if (url) urlCache.set(key, url);
    return url;
  }

  // 사진 줄이기: 긴 변 900px, JPEG. 캔버스로 다시 그리면 사진 속 위치 정보(EXIF)도 사라져요.
  async function shrink(file) {
    const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" }).catch(() => createImageBitmap(file));
    const s = Math.min(1, 900 / Math.max(bitmap.width, bitmap.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bitmap.width * s); canvas.height = Math.round(bitmap.height * s);
    canvas.getContext("2d").drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    return new Promise((res) => canvas.toBlob(res, "image/jpeg", 0.78));
  }

  const isHere = (id) => (api().landmarksHere?.() || []).includes(id);
  const count = () => Object.values(loadNotes()).filter((n) => n && n.photo).length;

  // ── 카드 상세 화면에 넣는 칸 ──────────────────────────────────────────
  async function renderSlot(id) {
    const slot = document.querySelector(`[data-field-note="${CSS.escape(id)}"]`);
    const quest = QUESTS[id];
    if (!slot || !quest) return;
    const note = loadNotes()[id];
    const here = isHere(id);
    const url = note?.photo ? await photoUrl(id) : "";
    if (note?.photo && !slot.dataset.editing) {
      slot.innerHTML = `<section class="field-note done">
        <h4>📸 현장 관찰 미션 <small>완료</small></h4>
        ${url ? `<img src="${url}" alt="내가 찍은 ${esc(landmarkById.get(id)?.name || "")} 사진" />` : ""}
        <p class="field-note-q">${esc(quest.think)}</p>
        ${note.note ? `<blockquote>${esc(note.note)}</blockquote>` : ""}
        <small>${new Date(note.at).toLocaleDateString("ko-KR")} 현장에서 · 이 기기에만 저장돼요</small>
        ${here ? `<button type="button" class="journal-mini" data-field-redo="${esc(id)}">다시 찍기</button>` : ""}
      </section>`;
      return;
    }
    if (!here) {
      slot.innerHTML = `<section class="field-note locked">
        <h4>📸 현장 관찰 미션 <small>현장에서 열려요</small></h4>
        <p><b>찾아볼 것</b> ${esc(quest.look)}</p>
        <p class="field-note-help">'현장 탐험'으로 이곳에 도착하면 사진을 찍고 생각을 남길 수 있어요.</p>
      </section>`;
      return;
    }
    slot.innerHTML = `<section class="field-note open">
      <h4>📸 현장 관찰 미션 <small>지금 이곳에 있어요!</small></h4>
      <ol>
        <li><b>찾아보기</b> ${esc(quest.look)}</li>
        <li><b>사진 찍기</b> ${esc(quest.photo)}</li>
        <li><b>생각 남기기</b> ${esc(quest.think)}</li>
      </ol>
      <form data-field-form="${esc(id)}">
        <label class="field-photo-pick"><input type="file" accept="image/*" capture="environment" name="photo" hidden /><span>📷 사진 찍기 / 고르기</span></label>
        <img class="field-preview" alt="" hidden />
        <textarea name="note" maxlength="120" rows="2" placeholder="내 생각을 한 줄로 적어요 (선택)">${esc(note?.note || "")}</textarea>
        <p class="gallery-error" aria-live="polite"></p>
        <button type="submit" class="journal-mini primary">관찰 기록 남기기</button>
        <small class="field-note-help">다른 사람 얼굴이 크게 나오지 않게 찍어 주세요. 사진은 이 기기에만 저장돼요.</small>
      </form>
    </section>`;
  }

  // 카드 뒷면: 내가 찍은 사진
  async function renderBackPhoto(id) {
    const slot = document.querySelector(`[data-field-photo="${CSS.escape(id)}"]`);
    if (!slot) return;
    const note = loadNotes()[id];
    const url = note?.photo ? await photoUrl(id) : "";
    slot.innerHTML = url ? `<h5>📸 내가 찍은 현장</h5><img class="back-photo" src="${url}" alt="" />${note.note ? `<p class="back-photo-note">“${esc(note.note)}”</p>` : ""}` : "";
  }

  window.addEventListener("incheon-go:card-detail", (e) => {
    const id = e.detail?.id; if (!id) return;
    renderSlot(id); renderBackPhoto(id);
  });

  const pendingBlob = new Map();
  document.addEventListener("change", async (e) => {
    const input = e.target.closest?.("[data-field-form] input[type=file]");
    if (!input || !input.files?.[0]) return;
    const form = input.closest("form");
    const err = form.querySelector(".gallery-error");
    err.textContent = "사진을 줄이는 중이에요…";
    try {
      const blob = await shrink(input.files[0]);
      pendingBlob.set(form.dataset.fieldForm, blob);
      const img = form.querySelector(".field-preview");
      img.src = URL.createObjectURL(blob); img.hidden = false;
      form.querySelector(".field-photo-pick span").textContent = "📷 다른 사진으로 바꾸기";
      err.textContent = "";
    } catch { err.textContent = "이 사진은 열 수 없어요. 다른 사진을 골라 주세요."; }
  });
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest?.("[data-field-form]");
    if (!form) return;
    e.preventDefault();
    const id = form.dataset.fieldForm;
    const err = form.querySelector(".gallery-error");
    const blob = pendingBlob.get(id);
    if (!blob) { err.textContent = "먼저 사진을 한 장 찍어 주세요."; return; }
    if (!isHere(id)) { err.textContent = "현장을 벗어났어요. 이곳 가까이에서 다시 해 주세요."; return; }
    try {
      await putPhoto(id, blob);
      urlCache.delete(`${profileId()}:${id}`);
      const notes = loadNotes();
      const first = !notes[id]?.photo;
      notes[id] = { note: form.note.value.trim().slice(0, 120), at: Date.now(), photo: true };
      saveNotes(notes);
      pendingBlob.delete(id);
      const slot = form.closest("[data-field-note]"); if (slot) delete slot.dataset.editing;
      window.IncheonSound?.play("stamp");
      renderSlot(id); renderBackPhoto(id);
      window.dispatchEvent(new CustomEvent("incheon-go:field-note-saved", { detail: { id, first, count: count() } }));
    } catch { err.textContent = "저장하지 못했어요. 기기 저장 공간을 확인해 주세요."; }
  });
  document.addEventListener("click", (e) => {
    const redo = e.target.closest?.("[data-field-redo]");
    if (!redo) return;
    const id = redo.dataset.fieldRedo;
    const slot = document.querySelector(`[data-field-note="${CSS.escape(id)}"]`);
    if (slot) { slot.dataset.editing = "1"; renderSlot(id); }
  });

  // ── 현장 탐험 화면: 도착한 랜드마크에 관찰 미션이 있으면 바로 가기 버튼 ─────
  const hud = $("#field-hud");
  const hudBtn = document.createElement("button");
  hudBtn.type = "button";
  hudBtn.className = "field-observe";
  hudBtn.hidden = true;
  hud?.append(hudBtn);
  function updateHud() {
    const here = (api().landmarksHere?.() || []).filter((id) => QUESTS[id]);
    const todo = here.filter((id) => !loadNotes()[id]?.photo);
    const target = todo[0] || here[0];
    hudBtn.hidden = !target || hud?.hidden;
    if (!target) return;
    hudBtn.dataset.id = target;
    hudBtn.textContent = todo.length ? `📸 ${landmarkById.get(target)?.name} 관찰 미션` : `📸 관찰 기록 보기`;
  }
  hudBtn.addEventListener("click", () => { const id = hudBtn.dataset.id; if (id) api().openCard?.(id); });
  window.addEventListener("incheon-go:field-update", updateHud);

  window.IncheonFieldNotes = { count, loadNotes, photoUrl, quests: QUESTS };
})();
